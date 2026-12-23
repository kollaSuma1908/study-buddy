import asyncio
import sys

from mcp import Client, StdioServerParameters

server = StdioServerParameters(
    command=sys.executable,                 # the venv's Python, so imports work
    args=["mcp_server/server.py"],
    env={"LOG_LEVEL": "INFO"},
)


async def main() -> None:
    async with Client(server) as client:          # 1. launches the server subprocess
        tools = await client.list_tools()         # 2. discovery: "what can you do?"
        for t in tools.tools:
            print("TOOL:", t.name, "-", t.description)

        result = await client.call_tool(          # 3. call one tool
            "search_arxiv", {"query": "scalable RAG", "max_results": 2}
        )
        print("RESULT:", result.structured_content)
        # r2 = await client.call_tool("get_paper_abstract", {"arxiv_id": "2506.12571v1"})
        # print("ABSTRACT:", r2.content[0].text)

        # r3 = await client.call_tool("save_note", {"title": "My first note", "content": "MCP works"})
        # print("SAVED:", r3.structured_content)


asyncio.run(main())