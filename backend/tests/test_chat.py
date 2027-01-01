import json

import pytest
from fastapi.testclient import TestClient
from pydantic_ai.models.function import FunctionModel

from app.db import Database
from app.main import create_app


@pytest.fixture
def seen():
    """The messages the model was given, one list for each answer."""
    return []


@pytest.fixture
def client(tmp_path, seen):
    async def reply(messages, info):
        seen.append(messages)
        question = messages[-1].parts[-1].content
        if question == "fail":
            raise RuntimeError("boom")
        yield "You asked: "
        yield question

    app = create_app(
        db=Database(tmp_path / "test.db"),
        model=lambda: FunctionModel(stream_function=reply),
    )
    with TestClient(app, base_url="http://localhost") as client:
        yield client


def ask(client, text, conversation="one"):
    message = {"id": "m", "role": "user", "parts": [{"type": "text", "text": text}]}
    body = {"trigger": "submit-message", "id": conversation, "messages": [message]}
    return client.post("/api/chat", json=body)


def texts(client, conversation="one"):
    messages = client.get(f"/api/conversations/{conversation}").json()
    return [(m["role"], m["parts"][0]["text"]) for m in messages]


def test_answers_are_streamed_and_saved(client):
    response = ask(client, "What is MLX?")

    assert response.headers["x-vercel-ai-ui-message-stream"] == "v1"
    events = [
        json.loads(line.removeprefix("data: "))
        for line in response.text.splitlines()
        if line.startswith("data: {")
    ]
    deltas = [e["delta"] for e in events if e["type"] == "text-delta"]
    assert "".join(deltas) == "You asked: What is MLX?"
    assert texts(client) == [
        ("user", "What is MLX?"),
        ("assistant", "You asked: What is MLX?"),
    ]
    assert client.get("/api/conversations").json() == [
        {"id": "one", "title": "What is MLX?"}
    ]


def test_the_model_sees_earlier_turns_from_the_database(client, seen):
    ask(client, "first")
    ask(client, "second")

    said = [part.content for message in seen[-1] for part in message.parts]
    assert said == ["first", "You asked: first", "second"]


def test_a_question_that_got_no_answer_is_left_out_of_history(client, seen):
    assert '"type":"error"' in ask(client, "fail").text
    ask(client, "again")

    said = [part.content for message in seen[-1] for part in message.parts]
    assert said == ["again"]


def test_blank_messages_are_refused(client):
    assert ask(client, "  ").status_code == 422
    assert client.get("/api/conversations").json() == []


def test_deleting_a_conversation_removes_its_messages(client):
    ask(client, "hello")

    assert client.delete("/api/conversations/one").status_code == 204
    assert client.get("/api/conversations/one").status_code == 404
    # Reusing the id must not bring old messages back.
    ask(client, "new")
    assert texts(client)[0] == ("user", "new")


def test_only_local_host_names_are_served(client):
    response = client.get("/api/conversations", headers={"host": "evil.example"})
    assert response.status_code == 400
