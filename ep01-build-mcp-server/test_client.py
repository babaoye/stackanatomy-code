import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server = StdioServerParameters(command="python", args=["server.py"])


async def main():
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            for amount, category, note in [
                (12.50, "food", "lunch"),
                (3.20, "transport", "bus"),
                (45.00, "food", "groceries"),
            ]:
                result = await session.call_tool(
                    "add_expense",
                    {"amount": amount, "category": category, "note": note},
                )
                print(result.content[0].text)

            summary = await session.call_tool("spending_summary", {})
            print("Summary:", summary.content[0].text)


asyncio.run(main())
