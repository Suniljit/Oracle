"""Answers a message with the local model, streamed in the AI SDK's protocol."""

from collections.abc import AsyncIterator
from itertools import pairwise

from fastapi import HTTPException, Request
from pydantic_ai import Agent
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    TextPart,
    UserPromptPart,
)
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.ui.vercel_ai import VercelAIAdapter
from pydantic_ai.ui.vercel_ai.response_types import BaseChunk, TextDeltaChunk
from starlette.responses import Response

from app.config import INSTRUCTIONS
from app.db import Conversation, Database, Message

agent = Agent(instructions=INSTRUCTIONS)


def local_model(url: str) -> Model:
    # "default_model" is mlx_lm's name for the model it was started with.
    provider = OpenAIProvider(base_url=url, api_key="local")
    return OpenAIChatModel("default_model", provider=provider)


def history(messages: list[Message]) -> list[ModelMessage]:
    """The stored turns the model sees. A question whose answer failed or was
    stopped before any text is left out, so roles always alternate."""
    turns: list[ModelMessage] = []
    for question, answer in pairwise(messages):
        if question.role == "user" and answer.role == "assistant":
            turns.append(ModelRequest(parts=[UserPromptPart(question.content)]))
            turns.append(ModelResponse(parts=[TextPart(answer.content)]))
    return turns


async def answer(request: Request, db: Database, model: Model) -> Response:
    adapter = await VercelAIAdapter.from_request(request, agent=agent, sdk_version=7)
    # Only the newest message is taken from the browser. Earlier turns come from
    # the database.
    sent = adapter.run_input.messages
    question = (
        "".join(part.text for part in sent[-1].parts if part.type == "text").strip()
        if sent and sent[-1].role == "user"
        else ""
    )
    if not question:
        raise HTTPException(422, "Send a message with some text.")

    conversation_id = adapter.run_input.id
    with db.session() as session:
        conversation = session.get(Conversation, conversation_id)
        earlier = history(conversation.messages) if conversation else []
    db.add_message(conversation_id, "user", question)
    adapter.run_input.messages = sent[-1:]

    async def save_as_sent(chunks: AsyncIterator[BaseChunk]):
        text = ""
        try:
            async for chunk in chunks:
                if isinstance(chunk, TextDeltaChunk):
                    text += chunk.delta
                yield chunk
        finally:
            # Also runs when the answer is stopped, keeping what had arrived.
            if text:
                db.add_message(conversation_id, "assistant", text)

    chunks = adapter.run_stream(message_history=earlier, model=model)
    return adapter.streaming_response(save_as_sent(chunks))
