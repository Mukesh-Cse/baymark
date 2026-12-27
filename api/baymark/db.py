"""One deployment per organisation. Snapshots are immutable after commit."""

import os
import time
import uuid

from sqlalchemy import JSON, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


def now():
    return int(time.time())


engine = create_engine(
    os.getenv(
        "DATABASE_URL",
        "sqlite:///preview.db" if os.getenv("BAYMARK_PREVIEW") == "1" else "sqlite:///baymark.db",
    ),
    pool_pre_ping=True,
)


class Base(DeclarativeBase):
    pass


class Batch(Base):
    __tablename__ = "batches"
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: uuid.uuid4().hex)
    created: Mapped[int] = mapped_column(default=now, index=True)
    source: Mapped[str]
    digest: Mapped[str]
    model: Mapped[str]
    size: Mapped[int]
    snapshot: Mapped[dict] = mapped_column(JSON)


class Event(Base):
    __tablename__ = "audit"
    id: Mapped[int] = mapped_column(primary_key=True)
    created: Mapped[int] = mapped_column(default=now, index=True)
    actor: Mapped[str]
    action: Mapped[str]
    detail: Mapped[str]


class Token(Base):
    __tablename__ = "sessions"
    digest: Mapped[str] = mapped_column(primary_key=True)
    role: Mapped[str]
    expires: Mapped[int] = mapped_column(index=True)


class Active(Base):
    __tablename__ = "active"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version: Mapped[str] = mapped_column(String(32))


def session():
    with Session(engine, expire_on_commit=False) as db:
        yield db


def audit(db, actor, action, detail=""):
    db.add(Event(actor=actor, action=action, detail=detail))
