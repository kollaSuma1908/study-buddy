# Study Buddy

A small project for learning **A2A** (agent-to-agent) and **MCP** (model-to-tools) in Python.

You type a deep learning topic. A **Tutor agent** asks a **Paper agent** to find an
arXiv paper, then explains it simply and writes a short quiz. You can also ask it to
save a note about the paper.

## How it works

```mermaid
flowchart LR
    U[You: tutor_cli.py] --> T[Tutor agent<br/>LangGraph]
    T -- A2A --> P[Paper agent<br/>Google ADK]
    P -- MCP over stdio --> M[MCP server<br/>arXiv + notes]
    M --> A[(arXiv API)]
    M --> N[(notes/ folder)]
    T --> G[Gemini]
    P --> G
```

| Piece | Framework | Job |
|---|---|---|
| `tutor_agent/` | LangGraph | Graph: `fetch_paper` → `explain` → `quiz` |
| `paper_agent/` | Google ADK | Finds papers and saves notes, using MCP tools |
| `mcp_server/` | MCP Python SDK | Tools: `search_arxiv`, `get_paper_abstract`, `save_note` |
| `tutor_cli.py` | plain Python | Menu: study a topic, save notes, quit |

### MCP vs A2A in this project

- **MCP** connects an agent to **tools**. The Paper agent calls the MCP server to search
  arXiv and save files. The server runs as a child process over stdio.
- **A2A** connects an agent to **another agent**. The Tutor sends a plain-language request
  to the Paper agent over HTTP and gets a Task back. It does not know which tools the
  Paper agent uses.

## Setup

Requires Python 3.11 or newer and a free Google AI Studio API key.

```bash
python3.11 -m venv sb-venv
sb-venv/bin/pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```
GOOGLE_API_KEY=your-key
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GEMINI_MODEL=gemini-3.5-flash-lite
```

Model names change over time. If the model is unavailable, change `GEMINI_MODEL`
(for example to `gemini-3.5-flash`).

> If your shell aliases `python`, call the venv tools by full path as below
> (`sb-venv/bin/python`) so the right environment is used.

## Run

Use two terminals, both from the project root.

**Terminal 1: Paper agent (A2A server on port 8001)**

```bash
sb-venv/bin/uvicorn paper_agent.agent:a2a_app --host localhost --port 8001
```

The agent card is at <http://localhost:8001/.well-known/agent-card.json>.

**Terminal 2: Tutor CLI**

```bash
sb-venv/bin/python tutor_cli.py
```

Choose `1` to study a topic or `2` to save notes for the last paper. Notes are
written to `notes/`.

## Useful extras

- Paper agent in a web UI: `sb-venv/bin/adk web`
- MCP server in the Inspector:
  `npx @modelcontextprotocol/inspector sb-venv/bin/python mcp_server/server.py`

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `Cannot reach the Paper agent` | Terminal 1 is not running. Start it. |
| `503 UNAVAILABLE` in the Paper agent log | Gemini is overloaded. Retries are set in `paper_agent/agent.py`. Try again later or switch `GEMINI_MODEL`. |
| arXiv `429` or slow responses | The public arXiv API rate-limits. Wait and retry. |
| Tool calls time out at 5 s | The MCP stdio timeout is set to 60 s in `paper_agent/agent.py`. |
| Wrong packages used | The shell `python` alias points to another Python. Use `sb-venv/bin/...`. |
| MCP stdio errors after adding `print()` | stdout carries the MCP protocol. Log to stderr instead. |

## Project layout

```
mcp_server/server.py    MCP server (arXiv search, abstract, save note)
paper_agent/agent.py    ADK agent + MCP toolset + A2A app
tutor_agent/graph.py    LangGraph graph
tutor_agent/a2a_client.py   A2A client helper
tutor_cli.py            command-line menu
notes/                  saved notes
```