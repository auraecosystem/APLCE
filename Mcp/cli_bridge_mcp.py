from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import unquote

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field, field_validator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("cli-bridge-mcp")

SAFE_ARG_RE = re.compile(r"^[A-Za-z0-9._/@:=-]+$")
SAFE_ENV_KEYS = ("PATH", "HOME", "LANG", "LC_ALL", "TERM")
RESOURCE_MAX_BYTES = 131_072


@dataclass(frozen=True)
class CliSpec:
    binary: str
    resolved_path: str
    subcommands: frozenset[str]
    max_args: int = 16
    timeout_sec: float = 30.0
    max_output_bytes: int = 256_000
    concurrency: int = 4


class AuditLog:
    """Append-only JSONL audit writer guarded by an asyncio lock."""

    def __init__(self, path: Path) -> None:
        self.path = path.resolve(strict=False)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = asyncio.Lock()

    async def record(self, event: dict[str, object]) -> None:
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            **event,
        }
        line = (json.dumps(payload, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        async with self._lock:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                view = memoryview(line)
                written = 0
                while written < len(view):
                    written += os.write(fd, view[written:])
            finally:
                os.close(fd)


class SandboxPolicy:
    def __init__(
        self,
        roots: list[Path],
        cli_specs: dict[str, CliSpec],
        audit_log: AuditLog,
    ) -> None:
        if not roots:
            raise ValueError("At least one sandbox root directory is required")
        self.roots: tuple[Path, ...] = tuple(r.resolve(strict=True) for r in roots)
        self.cli_specs = cli_specs
        self.audit_log = audit_log
        self._semaphores: dict[str, asyncio.Semaphore] = {
            name: asyncio.Semaphore(spec.concurrency) for name, spec in cli_specs.items()
        }

    def semaphore_for(self, key: str, default_limit: int = 4) -> asyncio.Semaphore:
        sem = self._semaphores.get(key)
        if sem is None:
            sem = asyncio.Semaphore(default_limit)
            self._semaphores[key] = sem
        return sem

    def resolve_path(self, raw_path: str, *, require_existing: bool = True) -> Path:
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = self.roots[0] / candidate
        resolved = candidate.resolve(strict=require_existing)
        if not any(resolved.is_relative_to(root) for root in self.roots):
            raise PermissionError(f"Path escapes sandbox roots: {resolved}")
        return resolved

    def clean_env(self) -> dict[str, str]:
        return {k: os.environ[k] for k in SAFE_ENV_KEYS if k in os.environ}


def build_policy() -> SandboxPolicy:
    raw_roots = os.environ.get("MCP_SANDBOX_ROOTS", "")
    roots = [Path(p) for p in raw_roots.split(os.pathsep) if p.strip()] or [Path.cwd()]

    audit_raw = os.environ.get("MCP_AUDIT_LOG", "")
    audit_path = Path(audit_raw) if audit_raw.strip() else (roots[0] / ".mcp-audit.jsonl")

    specs: dict[str, CliSpec] = {}
    for name, subcmds, limit in (
        ("git", frozenset({"status", "diff", "log", "rev-parse"}), 4),
        ("rg", frozenset(), 4),
        ("xlsl-validate", frozenset(), 2),
        ("xlog-validate", frozenset(), 2),
    ):
        found = shutil.which(name)
        if found:
            specs[name] = CliSpec(binary=name, resolved_path=found, subcommands=subcmds, concurrency=limit)
    return SandboxPolicy(roots=roots, cli_specs=specs, audit_log=AuditLog(audit_path))


POLICY = build_policy()

mcp = MCPServer(
    "cli-bridge",
    instructions=(
        "Execute allowlisted local CLI tools, .xlsl/.xlog validators, and read sandbox:// resources "
        "inside sandboxed directories."
    ),
)


class CliRunRequest(BaseModel):
    tool: Literal["git", "rg", "xlsl-validate", "xlog-validate"]
    subcommand: str | None = None
    args: list[Annotated[str, Field(min_length=1, max_length=256)]] = Field(default_factory=list, max_length=16)
    cwd: str = "."
    target_paths: list[str] = Field(default_factory=list, max_length=16)
    timeout_sec: float = Field(default=15.0, ge=0.5, le=60.0)

    @field_validator("args")
    @classmethod
    def validate_args(cls, values: list[str]) -> list[str]:
        for token in values:
            if token.startswith("-") and "=" in token:
                key, val = token.split("=", 1)
                if not SAFE_ARG_RE.match(key) or not SAFE_ARG_RE.match(val):
                    raise ValueError(f"Unsafe flag token rejected: {token!r}")
            elif not SAFE_ARG_RE.match(token):
                raise ValueError(f"Unsafe argument token rejected: {token!r}")
        return values


class CliRunResult(BaseModel):
    ok: bool
    exit_code: int | None
    cwd: str
    stdout: str
    stderr: str
    truncated: bool


class ArtifactValidationRequest(BaseModel):
    path: str = Field(description="Path to .xlsl or .xlog file inside sandbox")
    strict: bool = Field(default=True, description="Enforce schema and ordering invariants")
    timeout_sec: float = Field(default=10.0, ge=0.5, le=60.0)


class ArtifactValidationResult(BaseModel):
    ok: bool
    format: Literal["xlsl", "xlog"]
    error_code: Literal[
        "OK",
        "E_PATH_ESCAPE",
        "E_NOT_FOUND",
        "E_EXTENSION",
        "E_SCHEMA",
        "E_TIMEOUT",
        "E_TOOL_EXIT",
    ]
    sha256: str | None = None
    details: str
    exit_code: int | None = None


def _read_bounded(data: bytes, limit: int) -> tuple[str, bool]:
    if len(data) <= limit:
        return data.decode("utf-8", errors="replace"), False
    return data[:limit].decode("utf-8", errors="replace"), True


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


async def _exec_bounded(
    *,
    tool_key: str,
    argv: list[str],
    cwd: Path,
    timeout_sec: float,
    max_output_bytes: int,
    default_concurrency: int = 4,
) -> tuple[int | None, str, str, bool]:
    sem = POLICY.semaphore_for(tool_key, default_limit=default_concurrency)
    async with sem:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=str(cwd),
            env=POLICY.clean_env(),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )
        try:
            stdout_raw, stderr_raw = await asyncio.wait_for(proc.communicate(), timeout=timeout_sec)
        except TimeoutError:
            proc.kill()
            await proc.wait()
            raise
        stdout, out_trunc = _read_bounded(stdout_raw, max_output_bytes)
        stderr, err_trunc = _read_bounded(stderr_raw, max_output_bytes)
        return proc.returncode, stdout, stderr, (out_trunc or err_trunc)


@mcp.tool(
    title="Run Sandboxed CLI",
    annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False),
)
async def run_cli(req: CliRunRequest) -> CliRunResult:
    """Execute an allowlisted CLI binary with argv-only execution, concurrency limit, and audit log."""
    spec = POLICY.cli_specs.get(req.tool)
    if spec is None:
        await POLICY.audit_log.record({"kind": "tool", "tool": req.tool, "status": "rejected_missing"})
        raise ValueError(f"CLI binary not available or not allowlisted: {req.tool}")

    cwd_path = POLICY.resolve_path(req.cwd, require_existing=True)
    if not cwd_path.is_dir():
        raise NotADirectoryError(f"cwd is not a directory: {cwd_path}")

    argv: list[str] = [spec.resolved_path]
    if spec.subcommands:
        if req.subcommand not in spec.subcommands:
            raise ValueError(f"Subcommand {req.subcommand!r} is not allowlisted for {req.tool}")
        argv.append(req.subcommand)
    elif req.subcommand:
        raise ValueError(f"CLI {req.tool} does not accept subcommands")

    if len(req.args) > spec.max_args:
        raise ValueError(f"Too many arguments (max {spec.max_args})")
    argv.extend(req.args)

    targets = [str(POLICY.resolve_path(t, require_existing=True)) for t in req.target_paths]
    argv.extend(targets)

    try:
        rc, stdout, stderr, truncated = await _exec_bounded(
            tool_key=req.tool,
            argv=argv,
            cwd=cwd_path,
            timeout_sec=min(req.timeout_sec, spec.timeout_sec),
            max_output_bytes=spec.max_output_bytes,
            default_concurrency=spec.concurrency,
        )
    except TimeoutError:
        await POLICY.audit_log.record({"kind": "tool", "tool": req.tool, "cwd": str(cwd_path), "status": "timeout"})
        raise TimeoutError(f"{req.tool} timed out and was terminated")

    await POLICY.audit_log.record(
        {
            "kind": "tool",
            "tool": req.tool,
            "cwd": str(cwd_path),
            "rc": rc,
            "truncated": truncated,
            "targets": targets,
        }
    )
    return CliRunResult(ok=(rc == 0), exit_code=rc, cwd=str(cwd_path), stdout=stdout, stderr=stderr, truncated=truncated)


async def _validate_artifact(req: ArtifactValidationRequest, expected_ext: Literal[".xlsl", ".xlog"]) -> ArtifactValidationResult:
    fmt: Literal["xlsl", "xlog"] = "xlsl" if expected_ext == ".xlsl" else "xlog"
    try:
        target = POLICY.resolve_path(req.path, require_existing=True)
    except PermissionError as exc:
        await POLICY.audit_log.record({"kind": "validate", "format": fmt, "code": "E_PATH_ESCAPE"})
        return ArtifactValidationResult(ok=False, format=fmt, error_code="E_PATH_ESCAPE", details=str(exc))
    except FileNotFoundError as exc:
        await POLICY.audit_log.record({"kind": "validate", "format": fmt, "code": "E_NOT_FOUND"})
        return ArtifactValidationResult(ok=False, format=fmt, error_code="E_NOT_FOUND", details=str(exc))

    if target.suffix.lower() != expected_ext:
        return ArtifactValidationResult(
            ok=False,
            format=fmt,
            error_code="E_EXTENSION",
            details=f"Expected {expected_ext}, got {target.suffix or '<none>'}",
        )

    digest = _sha256_file(target)
    spec_name = "xlsl-validate" if fmt == "xlsl" else "xlog-validate"
    spec = POLICY.cli_specs.get(spec_name)

    if spec is not None:
        argv = [spec.resolved_path, *(["--strict"] if req.strict else []), str(target)]
        try:
            rc, stdout, stderr, _ = await _exec_bounded(
                tool_key=spec_name,
                argv=argv,
                cwd=target.parent,
                timeout_sec=req.timeout_sec,
                max_output_bytes=64_000,
                default_concurrency=spec.concurrency,
            )
        except TimeoutError:
            await POLICY.audit_log.record({"kind": "validate", "format": fmt, "sha256": digest, "code": "E_TIMEOUT"})
            return ArtifactValidationResult(ok=False, format=fmt, error_code="E_TIMEOUT", sha256=digest, details="Validator timed out")
        ok = rc == 0
        code: Literal["OK", "E_TOOL_EXIT"] = "OK" if ok else "E_TOOL_EXIT"
        await POLICY.audit_log.record({"kind": "validate", "format": fmt, "sha256": digest, "code": code, "rc": rc})
        return ArtifactValidationResult(
            ok=ok,
            format=fmt,
            error_code=code,
            sha256=digest,
            details=(stdout or stderr).strip() or f"exit_code={rc}",
            exit_code=rc,
        )

    # Deterministic fallback structural check when external validator binary is absent.
    try:
        raw = target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details=f"UTF-8 error: {exc}")

    if fmt == "xlsl":
        try:
            doc = json.loads(raw)
        except json.JSONDecodeError as exc:
            return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details=f"Invalid JSON: {exc}")
        if not isinstance(doc, dict) or not isinstance(doc.get("sheets"), list):
            return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details="Missing 'sheets' array")
    else:
        lines = [ln for ln in raw.splitlines() if ln.strip()]
        if not lines:
            return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details="Empty .xlog")
        for idx, ln in enumerate(lines, start=1):
            try:
                entry = json.loads(ln)
            except json.JSONDecodeError as exc:
                return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details=f"Line {idx}: {exc}")
            if req.strict and not (isinstance(entry, dict) and "ts" in entry and "event" in entry):
                return ArtifactValidationResult(ok=False, format=fmt, error_code="E_SCHEMA", sha256=digest, details=f"Line {idx} missing ts/event")

    await POLICY.audit_log.record({"kind": "validate", "format": fmt, "sha256": digest, "code": "OK", "mode": "fallback"})
    return ArtifactValidationResult(ok=True, format=fmt, error_code="OK", sha256=digest, details="Fallback schema check passed")


@mcp.tool(
    title="Validate .xlsl Workbook",
    annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
)
async def validate_xlsl(req: ArtifactValidationRequest) -> ArtifactValidationResult:
    """Validate an .xlsl workbook with deterministic error codes."""
    return await _validate_artifact(req, ".xlsl")


@mcp.tool(
    title="Validate .xlog Stream",
    annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
)
async def validate_xlog(req: ArtifactValidationRequest) -> ArtifactValidationResult:
    """Validate an .xlog JSONL stream with deterministic error codes."""
    return await _validate_artifact(req, ".xlog")


@mcp.resource("sandbox://{rel_path}")
async def read_sandbox_file(rel_path: str) -> str:
    """Read a UTF-8 file inside MCP_SANDBOX_ROOTS up to RESOURCE_MAX_BYTES."""
    decoded = unquote(rel_path)
    if decoded.startswith("/"):
        raise PermissionError("Absolute resource paths are forbidden")
    target = POLICY.resolve_path(decoded, require_existing=True)
    if not target.is_file():
        raise FileNotFoundError(f"Not a regular file: {target}")
    size = target.stat().st_size
    if size > RESOURCE_MAX_BYTES:
        raise ValueError(f"Resource exceeds {RESOURCE_MAX_BYTES} bytes ({size})")
    content = target.read_text(encoding="utf-8")
    await POLICY.audit_log.record({"kind": "resource", "path": str(target), "bytes": size})
    return content


if __name__ == "__main__":
    mcp.run()
