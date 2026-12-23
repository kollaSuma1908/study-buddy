import asyncio

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest

PAPER_AGENT_URL = "http://localhost:8001"


async def ask_paper_agent(question: str) -> str:
    # The agent can take a minute (model + arXiv), so allow a long read timeout.
    async with httpx.AsyncClient(timeout=httpx.Timeout(120.0)) as http:
        # 1. Discovery: read the agent card
        resolver = A2ACardResolver(httpx_client=http, base_url=PAPER_AGENT_URL)
        card = await resolver.get_agent_card()
        print("CARD NAME:", card.name, "| URL:", card.supported_interfaces[0].url
              if card.supported_interfaces else "(see card)")

        # 2. Build a client from the card
        client = await create_client(
            agent=card,
            client_config=ClientConfig(streaming=False, httpx_client=http),
        )

        # 3. Send one user message and read the replies
        request = SendMessageRequest(
            message=new_text_message(question, role=Role.ROLE_USER)
        )
        texts = []
        async for chunk in client.send_message(request):
            print("RAW CHUNK:\n", chunk)
            text = get_stream_response_text(chunk)
            if text:
                texts.append(text)
        await client.close()

    return texts[-1] if texts else ""


if __name__ == "__main__":
    answer = asyncio.run(ask_paper_agent("Find me a paper about scalable RAG"))
    print("\nFINAL ANSWER FROM PAPER AGENT:\n", answer)