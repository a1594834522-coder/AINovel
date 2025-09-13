"""服务层单元测试（T052）

覆盖 outline_service / chapter_service / global_lines_service 的最小可行用例。
强制禁用 Gemini，使用本地桩与SQLite内存库，确保测试可重复。
"""

import os
import sys
from pathlib import Path
import pytest

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from database.connection import get_engine
from database.models import Base
from repositories import inspiration_repo
from services import outline_service, chapter_service, global_lines_service
from models.outline import OutlineCreate
from models.chapter import ChapterCreate
from models.global_lines import GlobalLinesCreate, Worldline, Characterline, Relationshipline


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("DISABLE_GEMINI", "1")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")


@pytest.fixture(autouse=True)
async def _db_ready():
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest.mark.asyncio
async def test_outline_service_create_and_list():
    # 先插入一条灵感以便 outline 生成时能取到文本
    from database.connection import get_session_factory

    sf = get_session_factory()
    async with sf() as s:
        rec = await inspiration_repo.create(
            s,
            {"id": "iid-svc-1", "title": "题目", "description": "描述文本充足", "target_chapters": 5},
        )
        assert rec["id"] == "iid-svc-1"

    out = await outline_service.create_outline(
        OutlineCreate(inspiration_id="iid-svc-1", target_chapters=4, complexity="medium", pacing="balanced")
    )
    assert out["id"] and len(out["chapters"]) == 4

    lst = await outline_service.list_outlines()
    assert any(o["id"] == out["id"] for o in lst)


@pytest.mark.asyncio
async def test_chapter_service_create_and_get():
    # 先生成大纲
    out = await outline_service.create_outline(
        OutlineCreate(inspiration_id="iid-svc-2", target_chapters=2, complexity="simple", pacing="balanced")
    )
    chap = await chapter_service.create_chapter(
        novel_id="iid-svc-2",
        payload=ChapterCreate(outline_id=str(out["id"]), chapter_number=1, writing_style="detailed"),
    )
    assert chap["chapter_number"] == 1 and len(chap["content"]) > 500

    # 通过 number 再取一次
    fetched = await chapter_service.get_chapter_by_number("iid-svc-2", 1)
    assert fetched and fetched["id"] == chap["id"]


@pytest.mark.asyncio
async def test_global_lines_get_then_put():
    novel_id = "iid-svc-3"
    default_lines = await global_lines_service.get(novel_id)
    assert "worldline" in default_lines and "updated_at" in default_lines

    payload = GlobalLinesCreate(
        worldline=Worldline(summary="设定", key_events=[], settings=[], timeline=[]),
        characterline=Characterline(main_characters=[], supporting_characters=[], character_relationships=[]),
        relationshipline=Relationshipline(relationships=[], development_arcs=[], emotional_themes=[]),
    )
    updated = await global_lines_service.put(novel_id, payload)
    assert updated["worldline"]["summary"] == "设定"
