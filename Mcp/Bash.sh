uv run python -c '
import asyncio, json, subprocess, sys, tempfile
from pathlib import Path
from cli_bridge_mcp import AuditLog

async def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        log_path = Path(td) / "audit.jsonl"
        log = AuditLog(log_path)
        await log.record({"kind": "tool", "tool": "git", "rc": 0})
        await log.record({"kind": "resource", "path": "a.txt", "bytes": 12})

        ok = subprocess.run(["python", "verify_audit_log.py", str(log_path), "--json"], capture_output=True, text=True, check=True)
        assert json.loads(ok.stdout)["ok"] is True

        # Tamper with line 1 payload
        lines = log_path.read_text(encoding="utf-8").splitlines()
        obj = json.loads(lines[0])
        obj["rc"] = 1
        lines[0] = json.dumps(obj)
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        tampered = subprocess.run(["python", "verify_audit_log.py", str(log_path)], capture_output=True, text=True)
        assert tampered.returncode == 1 and "E_HASH_MISMATCH" in tampered.stderr
        print("PASS")

asyncio.run(main())
'
# All features with file-based allowlist
fastly-mcp --http --sanitize --encrypt-tokens --allowed-commands-file custom.txt

# All features with inline allowlist
fastly-mcp --http --sanitize --encrypt-tokens --allowed-commands service,stats,version

# HTTP with encryption and merged allowlists
fastly-mcp --http :9000 --encrypt-tokens --allowed-commands-file base.txt --allowed-commands whoami

# Testing with sanitization and inline commands
fastly-mcp --sanitize --allowed-commands service execute '{"command":"service","args":["list"]}'
# Default port 8080
fastly-mcp.exe --http

# Custom port
fastly-mcp.exe --http :9000

# With Server-Sent Events
fastly-mcp.exe --http --sse
# All features with file-based allowlist
fastly-mcp.exe --http --sanitize --encrypt-tokens --allowed-commands-file custom.txt

# All features with inline allowlist
fastly-mcp.exe --http --sanitize --encrypt-tokens --allowed-commands service,stats,version

# HTTP with encryption and merged allowlists
fastly-mcp.exe --http :9000 --encrypt-tokens --allowed-commands-file base.txt --allowed-commands whoami

# Testing with sanitization and inline commands (note escaped quotes)
fastly-mcp.exe --sanitize --allowed-commands service execute '{\"command\":\"service\",\"args\":[\"list\"]}'
uv add "mcp[cli]" pydantic
MCP_SANDBOX_ROOTS="/workspace/repo" uv run python -c '
import asyncio
from pathlib import Path
from cli_bridge_mcp import CliRunRequest, run_cli

async def main() -> None:
    res = await run_cli(CliRunRequest(tool="git", subcommand="rev-parse", args=["--is-inside-work-tree"], cwd="."))
    assert res.ok and res.stdout.strip() == "true"
    try:
        await run_cli(CliRunRequest(tool="git", subcommand="status", cwd="/etc"))
        raise AssertionError("Sandbox escape was not blocked")
    except PermissionError:
        pass
    print("PASS")

asyncio.run(main())
'
uv add "mcp[cli]" pydantic

# 1. Local cli_bridge_mcp sandbox check (interpreter-pinned)
MCP_SANDBOX_ROOTS="/workspace/repo" uv run python -c '
import asyncio, sys
from cli_bridge_mcp import CliRunRequest, run_cli

async def main() -> None:
    res = await run_cli(
        CliRunRequest(tool="git", subcommand="rev-parse", args=["--is-inside-work-tree"], cwd=".")
    )
    assert res.ok and res.stdout.strip() == "true"
    try:
        await run_cli(CliRunRequest(tool="git", subcommand="status", cwd="/etc"))
        raise AssertionError("Sandbox escape was not blocked")
    except PermissionError:
        pass
    print(f"PASS ({sys.executable})")

asyncio.run(main())
'

# 2. Hash-chain tamper test (interpreter-pinned)
uv run python -c '
import asyncio, json, subprocess, sys, tempfile
from pathlib import Path
from cli_bridge_mcp import AuditLog

async def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        log_path = Path(td) / "audit.jsonl"
        log = AuditLog(log_path)
        await log.record({"kind": "tool", "tool": "git", "rc": 0})
        await log.record({"kind": "resource", "path": "a.txt", "bytes": 12})

        ok = subprocess.run(
            [sys.executable, "verify_audit_log.py", str(log_path), "--json"],
            capture_output=True, text=True, check=True,
        )
        assert json.loads(ok.stdout)["ok"] is True

        lines = log_path.read_text(encoding="utf-8").splitlines()
        obj = json.loads(lines[0])
        obj["rc"] = 1
        lines[0] = json.dumps(obj)
        log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        tampered = subprocess.run(
            [sys.executable, "verify_audit_log.py", str(log_path)],
            capture_output=True, text=True,
        )
        assert tampered.returncode == 1 and "E_HASH_MISMATCH" in tampered.stderr
        print("PASS")

asyncio.run(main())
'
