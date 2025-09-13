"""Chapter service: 章节创作与存储逻辑（接入SQLite/SQLAlchemy）。

修正：章节创作时携带当章大纲、上一章概要与全局线做上下文，确保与大纲一致并承接剧情。
"""

from __future__ import annotations

from typing import Dict, List, Optional
from uuid import UUID, uuid4

from models.chapter import ChapterCreate
from optimization import token_usage
from database.connection import async_session
from repositories import chapter_repo, outline_repo
from services import ai_service, global_lines_service
from repositories import memory_repo


async def create_chapter(novel_id: str, payload: ChapterCreate) -> Dict:
    chapter_id = uuid4()

    # 读取当章大纲、上一章与全局线，作为生成上下文
    outline_rec: Optional[Dict] = None
    outline_chapter: Optional[Dict] = None
    prev_summary: Optional[str] = None
    prev: Optional[Dict] = None
    outlines_all: List[Dict] = []
    async with async_session() as s:
        outline_rec = await outline_repo.get(s, str(payload.outline_id))
        # 收集所有大纲片段，构造邻近5章窗口
        outlines_all = await outline_repo.by_inspiration(s, novel_id)
        if payload.chapter_number > 1:
            prev = await chapter_repo.get_by_number(s, novel_id, payload.chapter_number - 1)
            if prev and isinstance(prev.get("content"), str):
                first_para = prev["content"].split("\n\n")[0]
                prev_summary = first_para[:280]
    if outline_rec and isinstance(outline_rec.get("chapters"), list):
        outline_chapter = next((c for c in outline_rec["chapters"] if c.get("chapter_number") == payload.chapter_number), None)
    # 邻近5章大纲（当前±2，跨批次合并）
    all_chapters: List[Dict] = []
    for o in outlines_all or []:
        for c in (o.get("chapters") or []):
            all_chapters.append(c)
    try:
        all_chapters.sort(key=lambda x: int(x.get("chapter_number") or 0))
    except Exception:
        pass
    n = payload.chapter_number
    near_outline = [c for c in all_chapters if (n-2) <= int(c.get("chapter_number") or 0) <= (n+2)]
    global_lines = await global_lines_service.get(novel_id)
    # 注入最近记忆摘要（最多3条）
    async with async_session() as s:
        memories = await memory_repo.latest(s, novel_id, limit=3)

    # 优先通过 Gemini 生成，否则使用桩内容（携带大纲、上一章概要、全局线）
    combo = await ai_service.generate_chapter_and_extract({
        "chapter_number": payload.chapter_number,
        "writing_style": payload.writing_style,
        "include_global_lines": payload.include_global_lines,
        "novel_id": novel_id,
        "outline_id": payload.outline_id,
        "outline_chapter": outline_chapter,
        "global_lines": global_lines,
        "prev_content": (prev.get("content") if prev else None),
        "near_outline": near_outline,
        "memory_summaries": memories,
    })
    content = combo.get("text") or ""

    # 自检与一次重写：关键事件覆盖校验
    def _missing_events(text: str, evs: List[str]) -> List[str]:
        if not text or not evs:
            return []
        norm = lambda s: "".join(ch for ch in s.lower() if ch.strip())
        t = norm(text)
        missing = []
        for ev in evs:
            if not ev:
                continue
            e = norm(str(ev))[:50]
            if e and e not in t:
                missing.append(str(ev))
        return missing

    key_events = (
        outline_chapter.get("key_events") if isinstance(outline_chapter, dict) else []
    ) or []
    missing = _missing_events(content, key_events)
    if missing:
        content = await ai_service.rewrite_chapter_with_gaps(
            {
                "chapter_number": payload.chapter_number,
                "outline_chapter": outline_chapter,
                "prev_summary": prev_summary,
            },
            content,
            missing,
        )

    record = {
        "id": chapter_id,
        "novel_id": novel_id,
        "outline_id": payload.outline_id,
        "chapter_number": payload.chapter_number,
        "title": (outline_chapter.get("title") if isinstance(outline_chapter, dict) else f"第{payload.chapter_number}章 标题"),
        "content": content,
        "word_count": len(content.split()),
        "writing_style": payload.writing_style,
        "include_global_lines": payload.include_global_lines,
        "additional_instructions": payload.additional_instructions,
    }

    token_usage.record_usage("chapter-model", completion_text=content)

    async with async_session() as session:
        created = await chapter_repo.create(session, record)
    # 将抽取结果传入全局线更新，避免二次模型调用
    try:
        await global_lines_service.update_on_chapter(novel_id, created, extraction=combo.get("extraction") or None)  # type: ignore
    except Exception:
        pass
    # 每10章生成一次记忆摘要（减少上下文体积，保持连贯）
    try:
        if payload.chapter_number % 10 == 0:
            # 最近10章
            async with async_session() as s:
                all_ch = await chapter_repo.list_by_novel(s, novel_id)
            all_ch.sort(key=lambda x: int(x.get("chapter_number") or 0))
            recent = all_ch[-10:]
            char_main = ((global_lines.get("characterline") or {}).get("main_characters") or [])
            mem = await ai_service.summarize_memory(novel_id, recent, near_outline, char_main)
            async with async_session() as s:
                await memory_repo.create(s, novel_id, payload.chapter_number // 10, mem, mem.get("text") or mem.get("story_summary") or "")
    except Exception:
        pass

    return created


async def list_chapters(novel_id: str) -> List[Dict]:
    async with async_session() as session:
        return await chapter_repo.list_by_novel(session, novel_id)


async def get_chapter(novel_id: str, chapter_id: UUID) -> Optional[Dict]:
    async with async_session() as session:
        return await chapter_repo.get_by_id(session, novel_id, str(chapter_id))


async def get_chapter_by_number(novel_id: str, chapter_number: int) -> Optional[Dict]:
    async with async_session() as session:
        return await chapter_repo.get_by_number(session, novel_id, chapter_number)


async def delete_chapter(novel_id: str, chapter_id: UUID) -> bool:
    async with async_session() as session:
        return await chapter_repo.delete_by_id(session, novel_id, str(chapter_id))
