from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    warn_limit: Mapped[int] = mapped_column(Integer, default=3)
    default_mute_seconds: Mapped[int] = mapped_column(Integer, default=3600)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    warns: Mapped[list[Warn]] = relationship(back_populates="chat", cascade="all, delete-orphan")
    badwords: Mapped[list[BadWord]] = relationship(back_populates="chat", cascade="all, delete-orphan")


class Warn(Base):
    __tablename__ = "warns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("chats.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    admin_id: Mapped[int] = mapped_column(BigInteger)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    chat: Mapped[Chat] = relationship(back_populates="warns")

    __table_args__ = (
        UniqueConstraint("id", "chat_id"),
    )


class BadWord(Base):
    __tablename__ = "badwords"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("chats.id", ondelete="CASCADE"), index=True)
    word: Mapped[str] = mapped_column(String(128))
    is_regex: Mapped[bool] = mapped_column(Boolean, default=False)

    chat: Mapped[Chat] = relationship(back_populates="badwords")

    __table_args__ = (
        UniqueConstraint("chat_id", "word", name="uq_chat_word"),
    )
