"""Outline service: 核心大纲生成与存储逻辑（已接入SQLite/SQLAlchemy）。

增强：
- apply_prompt：将“提示软修改”即时写入大纲（仅作用于未创作的后续章节），以保证后续章节逐步应用更改且不破坏已发布章节的连贯性。
"""

from __future__ import annotations

from typing import Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel

from models.outline import OutlineCreate
from optimization import token_usage
from database.connection import async_session
from repositories import outline_repo, inspiration_repo, chapter_repo
from services import ai_service
from realtime import events


async def create_outline(payload: OutlineCreate) -> Dict:
    outline_id = uuid4()

    inspiration_text = None
    async with async_session() as s:
        insp = await inspiration_repo.get(s, payload.inspiration_id)
        if insp:
            inspiration_text = f"{insp.get('title','')}：{insp.get('description','')}"

    if inspiration_text:
        ai_outline = await ai_service.generate_outline(inspiration_text, payload.target_chapters)
    else:
        ai_outline = await ai_service.generate_outline(payload.inspiration_id, payload.target_chapters)

    chapters: List[Dict] = []
    for i, item in enumerate(ai_outline, start=1):
        chapters.append(
            {
                "chapter_number": i,
                "title": item.get("title") or f"第{i}章 标题",
                "summary": item.get("summary") or f"第{i}章的概要描述",
                "key_events": item.get("key_events") or [f"关键事件{i}-1", f"关键事件{i}-2"],
                "character_development": [f"角色发展{i}-1"],
                "plot_points": [f"情节节点{i}-1"],
            }
        )

    record = {
        "id": outline_id,
        "inspiration_id": payload.inspiration_id,
        "target_chapters": payload.target_chapters,
        "complexity": payload.complexity,
        "pacing": payload.pacing,
        "chapters": chapters,
        "additional_instructions": payload.additional_instructions,
    }

    token_usage.record_usage("outline-model", completion_text="\n".join(c["summary"] for c in chapters))

    async with async_session() as session:
        return await outline_repo.create(session, record)


async def list_outlines() -> List[Dict]:
    async with async_session() as session:
        return await outline_repo.list_all(session)


async def get_outline(outline_id: UUID) -> Optional[Dict]:
    async with async_session() as session:
        return await outline_repo.get(session, str(outline_id))


async def get_outlines_by_inspiration(inspiration_id: str) -> List[Dict]:
    async with async_session() as session:
        return await outline_repo.by_inspiration(session, inspiration_id)


async def delete_outline(outline_id: UUID) -> bool:
    async with async_session() as session:
        return await outline_repo.delete_by_id(session, str(outline_id))


class _Batch:
    inspiration_id: str
    start_chapter: int
    count: int


async def create_outline_batch(payload: "_Batch") -> Dict:
    """按批次生成大纲（例如 1-10、11-20），章节号从 start_chapter 起。"""
    outline_id = uuid4()

    inspiration_text = None
    async with async_session() as s:
        insp = await inspiration_repo.get(s, payload.inspiration_id)
        if insp:
            inspiration_text = f"{insp.get('title','')}：{insp.get('description','')}"

    ai_outline = await ai_service.generate_outline(inspiration_text or payload.inspiration_id, payload.count)

    chapters: List[Dict] = []
    base = payload.start_chapter
    for i, item in enumerate(ai_outline, start=0):
        num = base + i
        chapters.append(
            {
                "chapter_number": num,
                "title": item.get("title") or f"第{num}章 标题",
                "summary": item.get("summary") or f"第{num}章的概要描述",
                "key_events": item.get("key_events") or [f"关键事件{num}-1", f"关键事件{num}-2"],
                "character_development": [f"角色发展{num}-1"],
                "plot_points": [f"情节节点{num}-1"],
            }
        )

    record = {
        "id": outline_id,
        "inspiration_id": payload.inspiration_id,
        "target_chapters": payload.count,
        "complexity": "medium",
        "pacing": "balanced",
        "chapters": chapters,
        "additional_instructions": f"batch {payload.start_chapter}-{payload.start_chapter+payload.count-1}",
    }

    token_usage.record_usage("outline-batch", completion_text="\n".join(c["summary"] for c in chapters))

    async with async_session() as session:
        return await outline_repo.create(session, record)


class OutlinePrompt(BaseModel):
    prompt: str
    apply_scope: str = "future"  # future | all


async def apply_prompt(novel_id: str, payload: OutlinePrompt) -> Optional[Dict]:
    """将提示写入最近的一个大纲记录：
    - 默认仅修改“尚未创作”的章节（future），把提示要点并入其 summary；
    - 追加到 additional_instructions，便于持久化追踪；
    - 修改完成后广播 outline.update 事件。
    """
    async with async_session() as s:
        outlines = await outline_repo.by_inspiration(s, novel_id)
        if not outlines:
            return None
        outlines_sorted = sorted(outlines, key=lambda o: o.get("updated_at") or 0, reverse=True)
        outline = outlines_sorted[0]

    async with async_session() as s:
        written = await chapter_repo.list_by_novel(s, novel_id)
    next_no = (len(written) + 1) if written else 1

    chapters: List[Dict] = list(outline.get("chapters") or [])
    new_chapters: List[Dict] = []
    for ch in chapters:
        if payload.apply_scope == "future" and (ch.get("chapter_number") or 0) < next_no:
            new_chapters.append(ch)
            continue
        summary = ch.get("summary") or ""
        merged = summary + ("\n" if summary else "") + f"【提示整合】{payload.prompt.strip()}"
        ch2 = dict(ch)
        ch2["summary"] = merged
        new_chapters.append(ch2)

    ai_text = outline.get("additional_instructions") or ""
    if ai_text:
        ai_text = ai_text + "\n"
    ai_text += f"soft-prompt@{next_no}+ : {payload.prompt.strip()}"

    async with async_session() as s:
        updated = await outline_repo.update_by_id(
            s, str(outline["id"]), {"chapters": new_chapters, "additional_instructions": ai_text}
        )
    if updated:
        await events.publish(novel_id, {"type": "outline.update", "data": updated})
    return updated
