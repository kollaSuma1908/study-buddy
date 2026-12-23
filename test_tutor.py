import asyncio
import sys

from tutor_agent.graph import build_graph


async def main():
    topic = sys.argv[1] if len(sys.argv) > 1 else "scalable RAG"
    result = await build_graph().ainvoke({"topic": topic})
    print("=== PAPER ===\n", result["paper_text"])
    print("\n=== EXPLANATION ===\n", result["explanation"])
    print("\n=== QUIZ ===\n", result["quiz"])


asyncio.run(main())