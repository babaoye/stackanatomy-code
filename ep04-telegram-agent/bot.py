import asyncio
import os
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options={"retry_options": {"attempts": 8}},
)
server = StdioServerParameters(command="python", args=["server.py"])
MODEL = "gemini-3.5-flash-lite"
OWNER = int(os.environ.get("TELEGRAM_USER_ID", "0"))

RULES = (
    "You are my budget assistant on Telegram. Use the tools to save expenses, "
    "set budgets and check them. Keep answers short, plain text, no markdown."
)


def to_gemini(mcp_tools):
    return [types.Tool(function_declarations=[
        types.FunctionDeclaration(
            name=t.name,
            description=t.description,
            parameters_json_schema=t.input_schema,
        )
        for t in mcp_tools
    ])]


async def ask(session, config, history):
    while True:
        reply = await client.aio.models.generate_content(
            model=MODEL, contents=history, config=config
        )
        history.append(reply.candidates[0].content)
        if not reply.function_calls:
            return reply.text

        results = []
        for call in reply.function_calls:
            print(f"  -> {call.name}({call.args})")
            result = await session.call_tool(call.name, call.args)
            text = "\n".join(c.text for c in result.content)
            results.append(types.Part.from_function_response(
                name=call.name, response={"result": text}
            ))
        history.append(types.Content(role="user", parts=results))


def make_handlers(session, config):
    histories = {}

    async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user.id != OWNER:
            print(f"Ignored message from user id {user.id}")
            return
        print(f"You: {update.message.text}")
        await update.message.chat.send_action("typing")
        history = histories.setdefault(update.effective_chat.id, [])
        history.append(types.UserContent(update.message.text))
        answer = await ask(session, config, history)
        print(f"Agent: {answer}")
        await update.message.reply_text(answer)

    return on_message


async def main():
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            config = types.GenerateContentConfig(
                system_instruction=RULES,
                tools=to_gemini(tools.tools),
            )
            app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
            app.add_handler(MessageHandler(
                filters.TEXT & ~filters.COMMAND, make_handlers(session, config)
            ))
            async with app:
                await app.updater.start_polling()
                await app.start()
                print("Bot is running. Message it on Telegram.")
                await asyncio.Event().wait()


asyncio.run(main())
