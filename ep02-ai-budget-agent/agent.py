import asyncio
import os
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options={"retry_options": {"attempts": 8}},
)
server = StdioServerParameters(command="python", args=["server.py"])
MODEL = "gemini-3.5-flash-lite"

RULES = (
    "You are my budget assistant. Use the tools to save expenses, "
    "set budgets and check them. Keep answers short and friendly."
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


async def main():
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            config = types.GenerateContentConfig(
                system_instruction=RULES,
                tools=to_gemini(tools.tools),
            )
            history = []
            print("Budget agent ready. Type 'quit' to stop.")
            while True:
                text = input("\nYou: ")
                if text.lower() == "quit":
                    break
                history.append(types.UserContent(text))
                print("Agent:", await ask(session, config, history))


asyncio.run(main())
