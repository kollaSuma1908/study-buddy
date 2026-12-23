import os
from typing import TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph

from tutor_agent.a2a_client import ask_paper_agent

load_dotenv()

llm = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))


class TutorState(TypedDict, total=False):
    topic: str
    paper_text: str
    explanation: str
    quiz: str


async def fetch_paper(state: TutorState) -> dict:
    text = await ask_paper_agent(f"Find me a paper about {state['topic']}")
    return {"paper_text": text}


async def explain(state: TutorState) -> dict:
    msg = await llm.ainvoke([
        ("system", "You are a friendly tutor. Explain this paper to a beginner "
                   "in under 150 words, using plain language and one analogy."),
        ("human", state["paper_text"]),
    ])
    return {"explanation": msg.text}


async def quiz(state: TutorState) -> dict:
    msg = await llm.ainvoke([
        ("system", "Write 3 short quiz questions (no answers) that test "
                   "understanding of this paper."),
        ("human", f"Paper:\n{state['paper_text']}\n\nExplanation:\n{state['explanation']}"),
    ])
    return {"quiz": msg.text}


def build_graph():
    g = StateGraph(TutorState)
    g.add_node("fetch_paper", fetch_paper)
    g.add_node("explain", explain)
    g.add_node("quiz", quiz)
    g.add_edge(START, "fetch_paper")
    g.add_edge("fetch_paper", "explain")
    g.add_edge("explain", "quiz")
    g.add_edge("quiz", END)
    return g.compile()