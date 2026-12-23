import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.genai import types


load_dotenv()

MCP_SERVER_PATH = Path(__file__).resolve().parent.parent / "mcp_server" / "server.py"

root_agent = LlmAgent(
    name="paper_agent",
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    description="Finds deep learning papers on arXiv, fetches their abstracts, and saves notes.",
    instruction=(
        "You help find deep learning research papers.\n"
        "1. When asked about a topic, call search_arxiv, then pick the single best paper.\n"
        "2. Call get_paper_abstract for that paper.\n"
        "3. Reply with: title, link, authors, and the abstract.\n"
        "4. Only call save_note when the user explicitly asks to save a note.\n"
        "Call tools one at a time. Never invent papers; use only what the tools return."
    ),
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,
                args=[str(MCP_SERVER_PATH)],
            ),
            timeout=60,
            ),
            
            tool_filter=["search_arxiv", "get_paper_abstract", "save_note"],
        )
    ],
    generate_content_config=types.GenerateContentConfig(
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(
                attempts=6, initial_delay=2, max_delay=30
            ),
        ),
    ),
)
a2a_app = to_a2a(root_agent, port=8001)