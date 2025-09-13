"""
SQLAlchemy ORM 模型与元数据定义。

包含最小可用的四张表：Inspiration、Outline、Chapter、GlobalLines。
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Inspiration(Base):
    __tablename__ = "inspirations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    target_chapters: Mapped[int] = mapped_column(Integer)
    genre: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    style: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    theme: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))


class Outline(Base):
    __tablename__ = "outlines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    inspiration_id: Mapped[str] = mapped_column(String(36), index=True)
    target_chapters: Mapped[int] = mapped_column(Integer)
    complexity: Mapped[str] = mapped_column(String(20))
    pacing: Mapped[str] = mapped_column(String(20))
    chapters: Mapped[List[Dict[str, Any]]] = mapped_column(JSON)
    additional_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))


class Chapter(Base):
    __tablename__ = "chapters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    novel_id: Mapped[str] = mapped_column(String(36), index=True)
    outline_id: Mapped[str] = mapped_column(String(36), index=True)
    chapter_number: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    word_count: Mapped[int] = mapped_column(Integer)
    writing_style: Mapped[str] = mapped_column(String(50))
    include_global_lines: Mapped[bool] = mapped_column(Boolean, default=True)
    additional_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))


class GlobalLines(Base):
    __tablename__ = "global_lines"

    novel_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    worldline: Mapped[Dict[str, Any]] = mapped_column(JSON)
    characterline: Mapped[Dict[str, Any]] = mapped_column(JSON)
    relationshipline: Mapped[Dict[str, Any]] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))


class EntityCandidate(Base):
    __tablename__ = "entity_candidates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    novel_id: Mapped[str] = mapped_column(String(36), index=True)
    type: Mapped[str] = mapped_column(String(20))  # 'character' | 'relationship'
    payload: Mapped[Dict[str, Any]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|approved|rejected
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=False), nullable=True)


class StoryMemory(Base):
    __tablename__ = "story_memory"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    novel_id: Mapped[str] = mapped_column(String(36), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)  # 每10章一个chunk，例如第10章=>1，第20章=>2
    summary_json: Mapped[Dict[str, Any]] = mapped_column(JSON)
    summary_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False))
