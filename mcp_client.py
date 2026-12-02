import asyncio
from fastmcp import Client

MCP_URL = "http://127.0.0.1:8000/mcp"


async def main() -> None:
    async with Client(MCP_URL) as client:
        tools = await client.list_tools()
        print("Connected MCP Tools:", [t.name for t in tools])

        for rid in ["NKR-1001", "NKR-1012"]:
            response = await client.call_tool("lookup_application_status", {"record_id": rid})
            print(f"\n--- MCP Response for {rid} ---")
            print(response)


if __name__ == "__main__":
    asyncio.run(main())