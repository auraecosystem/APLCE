import subprocess
import json

# Start the MCP server
process = subprocess.Popen(
    ['fastly-mcp'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

# Send a command
request = {
    "method": "tools/call",
    "params": {
        "name": "fastly_list_commands"
    }
}
process.stdin.write(json.dumps(request) + '\n')
process.stdin.flush()

# Read response
response = json.loads(process.stdout.readline())
