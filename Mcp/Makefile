SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DELETE_ON_ERROR:

.DEFAULT_GOAL := verify

UV ?= uv
PYTHON ?= python3
SANDBOX_ROOT ?= $(CURDIR)
AUDIT_LOG ?= $(CURDIR)/.mcp-audit.jsonl

.PHONY: verify verify-bridge verify-audit

verify: verify-bridge verify-audit

verify-bridge:
	@test -f cli_bridge_mcp.py
	@MCP_SANDBOX_ROOTS="$(SANDBOX_ROOT)" $(UV) run --no-sync $(PYTHON) -c ' \
import asyncio, sys; \
from cli_bridge_mcp import CliRunRequest, run_cli; \
async def main() -> None: \
    res = await run_cli(CliRunRequest(tool="git", subcommand="rev-parse", args=["--is-inside-work-tree"], cwd=".")); \
    if not res.ok or res.stdout.strip() != "true": \
        sys.exit(2); \
    try: \
        await run_cli(CliRunRequest(tool="git", subcommand="status", cwd="/etc")); \
        sys.exit(3); \
    except PermissionError: \
        pass; \
    print(f"BRIDGE_OK exe={sys.executable}"); \
asyncio.run(main())'

verify-audit:
	@test -f verify_audit_log.py
	@MCP_AUDIT_LOG="$(AUDIT_LOG)" $(UV) run --no-sync $(PYTHON) -c ' \
import asyncio, json, subprocess, sys, tempfile; \
from pathlib import Path; \
from cli_bridge_mcp import AuditLog; \
async def main() -> None: \
    with tempfile.TemporaryDirectory() as td: \
        log_path = Path(td) / "audit.jsonl"; \
        log = AuditLog(log_path); \
        await log.record({"kind": "tool", "tool": "git", "rc": 0}); \
        await log.record({"kind": "resource", "path": "a.txt", "bytes": 12}); \
        ok = subprocess.run([sys.executable, "verify_audit_log.py", str(log_path), "--json"], capture_output=True, text=True, check=False); \
        if ok.returncode != 0 or not json.loads(ok.stdout)["ok"]: \
            sys.stderr.write(ok.stderr); \
            sys.exit(ok.returncode or 4); \
        lines = log_path.read_text(encoding="utf-8").splitlines(); \
        obj = json.loads(lines[0]); \
        obj["rc"] = 1; \
        lines[0] = json.dumps(obj); \
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8"); \
        tampered = subprocess.run([sys.executable, "verify_audit_log.py", str(log_path)], capture_output=True, text=True, check=False); \
        if tampered.returncode != 1 or "E_HASH_MISMATCH" not in tampered.stderr: \
            sys.stderr.write(tampered.stderr); \
            sys.exit(5); \
        print("AUDIT_OK"); \
asyncio.run(main())'
