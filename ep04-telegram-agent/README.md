# Your AI Agent in Telegram (Python + Gemini + MCP, free)

Code from the video "Build a FREE AI Telegram Bot in Python". It puts the budget agent from the
"Build a FREE AI Agent in Python" video inside a Telegram bot, so you can log spending from your phone.
`bot.py` is about 90 lines and `server.py` is the same MCP budget server as before.

```bash
pip install google-genai mcp python-telegram-bot
```

1. Free Gemini key from https://aistudio.google.com (use a project with NO billing for the free tier).
2. Bot token: in Telegram, message **@BotFather**, send `/newbot`, pick a name and a username ending in `bot`.
3. Set both, never in your code:

```powershell
$env:GEMINI_API_KEY = "paste-your-key"          # Windows PowerShell
$env:TELEGRAM_BOT_TOKEN = "paste-your-token"
python bot.py
```
```bash
export GEMINI_API_KEY="paste-your-key"          # Mac / Linux
export TELEGRAM_BOT_TOKEN="paste-your-token"
python bot.py
```

4. Message your bot once. It ignores you (it only answers its owner) and prints
   `Ignored message from user id 123456789`. Set that number and restart:

```powershell
$env:TELEGRAM_USER_ID = "123456789"
python bot.py
```

Try: `I spent 12.50 on lunch and 3.20 on the bus`, `Set my food budget to 100`,
`Just bought groceries for 45`, `How am I doing on my budgets?`

- `bot.py`: the Telegram bot and the agent loop
- `server.py`: the MCP server with the budget tools (saves to `expenses.db`)

Notes
- The bot uses polling: it runs on your own computer, with no web server and no open port. It stops when you press Ctrl+C.
- Model: `gemini-3.5-flash-lite` (500 free requests a day; the regular Flash allows only 20).
- If the token is wrong, the error message prints the whole token. Hide it before you share an error.
  If a token leaks, send `/revoke` to @BotFather.
