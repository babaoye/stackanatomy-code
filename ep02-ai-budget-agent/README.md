# Free AI Budget Agent (Python + Gemini + MCP)

Code from the video "Build a FREE AI Agent in Python". It builds on the
[episode 1 MCP server](../ep01-build-mcp-server) and adds two tools plus an agent.

```bash
pip install google-genai "mcp[cli]"
# free key from https://aistudio.google.com (use a project with NO billing for the free tier)
$env:GEMINI_API_KEY = "paste-your-key"      # Windows PowerShell
export GEMINI_API_KEY="paste-your-key"      # Mac / Linux
python agent.py
```

Try: `I spent 12.50 on lunch and 3.20 on the bus`, then `Set my food budget to 100`,
then `How am I doing on my budgets?`

- `server.py`: the MCP server: add_expense, list_expenses, spending_summary, set_budget, check_budgets
- `agent.py`: Gemini decides which tool to call, the loop runs it on the MCP server and sends the result back

Model: `gemini-3.5-flash-lite` (free tier: 500 requests/day when recorded; regular Flash was only 20/day).
