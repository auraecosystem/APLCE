from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest
from mcp.client.session import ClientSession
from mcp.shared.memory import create_connected_server_memory_streams

import cli_bridge_mcp as bridge


@pytest.fixture
def sandbox_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "workspace"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "secret.txt").write_text("top-secret", encoding="utf-8")
    (root / "valid.xlsl").write_text(json.dumps({"sheets": [{"name": "Library"}]}), encoding="utf-8")
    (root / "valid.xlog").write_text('{"ts":"2026-12-28T00:00:00Z","event":"init"}\n', encoding="utf-8")

    # Symlink escape fixture
    link = root / "escape_link.txt"
    link.symlink_to(outside / "secret.txt")

    audit = AuditLogTestHook(tmp_path / "audit.jsonl")
    policy = bridge.SandboxPolicy(roots=[root], cli_specs={}, audit_log=audit)
    monkeypatch.setattr(bridge, "POLICY", policy)
    return root


class AuditLogTestHook(bridge.AuditLog):
    pass


@pytest.mark.asyncio
async def test_schema_rejects_shell_metacharacters() -> None:
    with pytest.raises(ValueError):
        bridge.CliRunRequest(tool="git", subcommand="status", args=[";rm -rf /"])


@pytest.mark.asyncio
async def test_symlink_escape_blocked_in_resource_and_validator(sandbox_env: Path) -> None:
    async with create_connected_server_memory_streams() as (
        (client_read, server_write),
        (server_read, client_write),
    ):
        server_task = asyncio.create_task(
            bridge.mcp.run(
                server_read,
                server_write,
                bridge.mcp.create_initialization_options(),
            )
        )
        try:
            async with ClientSession(client_read, client_write) as session:
                await session.initialize()

                res_escape = await session.read_resource("sandbox://escape_link.txt")
                assert "top-secret" not in str(res_escape)

                val_res = await session.call_tool(
                    "validate_xlsl",
                    {"req": {"path": "escape_link.txt", "strict": True}},
                )
                assert "E_PATH_ESCAPE" in str(val_res)
        finally:
            server_task.cancel()
            await asyncio.gather(server_task, return_exceptions=True)


@pytest.mark.asyncio
async def test_timeout_kills_process_and_logs_audit(
    sandbox_env: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def slow_exec(*args, **kwargs):
        await asyncio.sleep(5)
        raise AssertionError("Should have timed out")

    monkeypatch.setattr(asyncio, "create_subprocess_exec", slow_exec)
    bridge.POLICY.cli_specs["rg"] = bridge.CliSpec(
        binary="rg",
        resolved_path="/usr/bin/rg",
        subcommands=frozenset(),
        timeout_sec=0.2,
        concurrency=1,
    )
    bridge.POLICY._semaphores["rg"] = asyncio.Semaphore(1)

    with pytest.raises(TimeoutError):
        await bridge.run_cli(
            bridge.CliRunRequest(tool="rg", args=["pattern"], cwd=".", timeout_sec=0.5)
        )

    audit_path = bridge.POLICY.audit_log.path
    lines = [json.loads(ln) for ln in audit_path.read_text(encoding="utf-8").splitlines()]
    assert any(entry.get("status") == "timeout" for entry in lines)
