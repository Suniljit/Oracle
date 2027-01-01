from collections.abc import Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from pydantic_ai.models import Model
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import chat
from app.config import MODEL
from app.db import Conversation, Database
from app.model_server import ModelServer


def create_app(
    db: Database | None = None, model: Callable[[], Model] | None = None
) -> FastAPI:
    """Tests pass their own database and a stand-in model. Without one, the local
    model server starts with the app."""
    server = None if model else ModelServer()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.db = db or Database()
        if server:
            server.start()
        try:
            yield
        finally:
            if server:
                server.stop()

    app = FastAPI(lifespan=lifespan)
    # Only answer to local names, so that another site can't reach the API by
    # pointing its own domain at this machine.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

    @app.get("/api/status")
    def status():
        if server:
            server.check()
        return {
            "model": MODEL,
            "state": server.state if server else "ready",
            "error": server.error if server else None,
        }

    @app.post("/api/chat")
    async def post_chat(request: Request):
        if server and server.state != "ready":
            raise HTTPException(503, server.error or "The model is still loading.")
        current = model() if model else chat.local_model(server.url)
        return await chat.answer(request, app.state.db, current)

    @app.get("/api/conversations")
    def conversations():
        with app.state.db.session() as session:
            rows = session.query(Conversation).order_by(Conversation.updated_at.desc())
            return [{"id": row.id, "title": row.title} for row in rows]

    @app.get("/api/conversations/{conversation_id}")
    def conversation(conversation_id: str):
        with app.state.db.session() as session:
            row = session.get(Conversation, conversation_id)
            if row is None:
                raise HTTPException(404, "No such conversation.")
            # In the shape the AI SDK keeps messages in.
            return [
                {
                    "id": message.id,
                    "role": message.role,
                    "parts": [{"type": "text", "text": message.content}],
                }
                for message in row.messages
            ]

    @app.delete("/api/conversations/{conversation_id}", status_code=204)
    def delete_conversation(conversation_id: str):
        with app.state.db.session.begin() as session:
            row = session.get(Conversation, conversation_id)
            if row:
                session.delete(row)

    return app


app = create_app()
