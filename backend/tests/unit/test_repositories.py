"""仓储层单元测试（T052）

使用内存SQLite验证基本CRUD。
"""

import os
import asyncio
import pytest

from database.connection import get_engine, get_session_factory
from database.models import Base
from repositories import inspiration_repo, outline_repo, chapter_repo, global_lines_repo


@pytest.fixture(autouse=True)
def _override_db_env(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")


@pytest.fixture
async def _prepare_db():
    engine = get_engine()
    async with engine.begin() as conn:
        # 先清空，保证测试隔离
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest.mark.asyncio
async def test_inspiration_crud(_prepare_db):
    sf = get_session_factory()
    async with sf() as session:
        rec = await inspiration_repo.create(
            session,
            {"id": "iid-1", "title": "t", "description": "desc long enough", "target_chapters": 3},
        )
        assert rec["id"]
        got = await inspiration_repo.get(session, rec["id"])
        assert got and got["title"] == "t"


@pytest.mark.asyncio
async def test_outline_and_chapter_crud(_prepare_db):
    sf = get_session_factory()
    async with sf() as session:
        ol = await outline_repo.create(
            session,
            {
                "id": "ol-1",
                "inspiration_id": "iid-1",
                "target_chapters": 2,
                "complexity": "medium",
                "pacing": "balanced",
                "chapters": [
                    {"chapter_number": 1, "title": "t1", "summary": "s", "key_events": []},
                    {"chapter_number": 2, "title": "t2", "summary": "s", "key_events": []},
                ],
                "additional_instructions": None,
            },
        )
        assert ol["id"] == "ol-1"

        ch = await chapter_repo.create(
            session,
            {
                "id": "c-1",
                "novel_id": "n-1",
                "outline_id": "ol-1",
                "chapter_number": 1,
                "title": "t1",
                "content": "x" * 600,
                "word_count": 600,
                "writing_style": "detailed",
                "include_global_lines": True,
            },
        )
        assert ch["chapter_number"] == 1
        by_num = await chapter_repo.get_by_number(session, "n-1", 1)
        assert by_num and by_num["id"] == "c-1"


@pytest.mark.asyncio
async def test_global_lines_upsert(_prepare_db):
    sf = get_session_factory()
    async with sf() as session:
        got = await global_lines_repo.get_or_default(session, "nov-1")
        assert "worldline" in got
        upd = await global_lines_repo.upsert(
            session,
            "nov-1",
            {
                "worldline": {"summary": "x", "key_events": [], "settings": [], "timeline": []},
                "characterline": {"main_characters": [], "supporting_characters": [], "character_relationships": []},
                "relationshipline": {"relationships": [], "development_arcs": [], "emotional_themes": []},
            },
        )
        assert upd["worldline"]["summary"] == "x"
