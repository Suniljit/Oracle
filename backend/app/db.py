"""Conversations and their messages, in SQLite."""

import uuid
from datetime import UTC, datetime
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import ForeignKey, create_engine, event
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    sessionmaker,
)

from app.config import BACKEND_DIR, DATA_DIR


class Base(DeclarativeBase):
    pass


def _now() -> datetime:
    return datetime.now(UTC)


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=_now)
    updated_at: Mapped[datetime] = mapped_column(default=_now)
    messages: Mapped[list["Message"]] = relationship(
        order_by="Message.position", cascade="all, delete-orphan"
    )


class Message(Base):
    __tablename__ = "messages"

    position: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id: Mapped[str] = mapped_column(default=lambda: uuid.uuid4().hex, unique=True)
    conversation_id: Mapped[str] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str]  # user or assistant
    content: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=_now)


class Database:
    def __init__(self, path: Path = DATA_DIR / "oracle.db") -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"sqlite:///{path}"
        config = Config()
        config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
        config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
        command.upgrade(config, "head")
        self.engine = create_engine(url)
        event.listen(
            self.engine,
            "connect",
            lambda connection, _: connection.execute("PRAGMA foreign_keys=ON"),
        )
        self.session = sessionmaker(self.engine, expire_on_commit=False)

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        """Starts the conversation, titled after this message, if it is new."""
        with self.session.begin() as session:
            conversation = session.get(Conversation, conversation_id)
            if conversation is None:
                if role != "user":
                    return  # Deleted while its answer was being written.
                title = " ".join(content.split())[:60]
                conversation = Conversation(id=conversation_id, title=title)
                session.add(conversation)
                session.flush()
            conversation.updated_at = _now()
            session.add(
                Message(conversation_id=conversation_id, role=role, content=content)
            )
