# Expense Tracker MCP Server (Python)

Code from the video "Build Your Own MCP Server in Python".

```bash
pip install "mcp[cli]"      # MCP Python SDK v2
python test_client.py       # starts the server, adds 3 expenses, prints a summary
```

Use it in Claude Desktop: copy `claude_desktop_config.json` into
`%APPDATA%\Claude\claude_desktop_config.json` and set the path to your `server.py`.

Use it in Claude Code: `claude mcp add expense-tracker -- python /full/path/to/server.py`
