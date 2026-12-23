import os
import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest

PAPER_AGENT_URL = os.getenv("PAPER_AGENT_URL", "http://localhost:8001")


async def ask_paper_agent(text: str) -> str:
    """Send one message to the Paper agent over A2A and return its answer text."""
    async with httpx.AsyncClient(timeout=120) as http:  # arXiv can be slow
        card = await A2ACardResolver(
            httpx_client=http, base_url=PAPER_AGENT_URL
        ).get_agent_card()
        client = await create_client(
            agent=card,
            client_config=ClientConfig(streaming=False, httpx_client=http),
        )
        request = SendMessageRequest(
            message=new_text_message(text, role=Role.ROLE_USER)
        )
        answer = ""
        async for chunk in client.send_message(request):
            part = get_stream_response_text(chunk, delimiter="")
            if part:
                answer = part
        return answer