import asyncio

import httpx

from tutor_agent.a2a_client import PAPER_AGENT_URL, ask_paper_agent
from tutor_agent.graph import build_graph
from a2a.client.errors import AgentCardResolutionError

MENU = """
What would you like to do?
  1) Study a new topic
  2) Save notes for the last paper
  3) Quit
"""


async def main():
    graph = build_graph()
    last = None  # result of the most recent study session

    print("Study Buddy")
    while True:
        print(MENU)
        try:
            choice = input("Choose 1, 2 or 3: ").strip()
            if choice == "1":
                topic = input("Topic: ").strip()
                if not topic:
                    continue
        except (EOFError, KeyboardInterrupt):
            break

        if choice == "3":
            break
        if choice not in ("1", "2"):
            print("Please enter 1, 2 or 3.")
            continue
        if choice == "2" and last is None:
            print("Nothing to save yet. Study a topic first (option 1).")
            continue

        try:
            if choice == "1":
                last = await graph.ainvoke({"topic": topic})
                print("\n=== PAPER ===\n" + last["paper_text"])
                print("\n=== EXPLANATION ===\n" + last["explanation"])
                print("\n=== QUIZ ===\n" + last["quiz"])
            else:
                reply = await ask_paper_agent(
                    "Save a note using the save_note tool. Use the paper title "
                    "as the note title and the text below as the content.\n\n"
                    f"{last['paper_text']}\n\nExplanation:\n{last['explanation']}"
                )
                print("\n" + reply)
        except (httpx.ConnectError, AgentCardResolutionError) as e:
                print(
                f"Cannot reach the Paper agent at {PAPER_AGENT_URL}.\n"
                f"Reason: {e}\n"
                "Start it in another terminal:\n"
                "  sb-venv/bin/uvicorn paper_agent.agent:a2a_app --host localhost --port 8001"
            )


asyncio.run(main())