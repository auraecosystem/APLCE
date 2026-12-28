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
