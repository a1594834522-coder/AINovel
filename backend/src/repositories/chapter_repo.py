from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Chapter as ChapterORM


async def create(session: AsyncSession, record: Dict) -> Dict:
    now = datetime.now()
    obj = ChapterORM(
        id=str(record["id"]),
        novel_id=record["novel_id"],
        outline_id=record["outline_id"],
        chapter_number=record["chapter_number"],
        title=record["title"],
        content=record["content"],
        word_count=record["word_count"],
        writing_style=record["writing_style"],
        include_global_lines=record["include_global_lines"],
        additional_instructions=record.get("additional_instructions"),
        created_at=now,
        updated_at=now,
    )
    session.add(obj)
    try:
        await session.commit()
        return row_to_dict(obj)
    except IntegrityError:
        await session.rollback()
        # 若存在唯一约束冲突（部分历史版本可能残留唯一索引），返回已存在的记录
        existing = await get_by_number(session, record["novel_id"], record["chapter_number"])
        if existing:
            return existing
        raise


async def list_by_novel(session: AsyncSession, novel_id: str) -> List[Dict]:
    res = await session.execute(select(ChapterORM).where(ChapterORM.novel_id == novel_id))
    return [row_to_dict(c) for c in res.scalars().all()]


async def get_by_id(session: AsyncSession, novel_id: str, chapter_id: str) -> Optional[Dict]:
    res = await session.execute(
        select(ChapterORM).where(ChapterORM.id == chapter_id, ChapterORM.novel_id == novel_id)
    )
    obj = res.scalar_one_or_none()
    return row_to_dict(obj) if obj else None


async def get_by_number(session: AsyncSession, novel_id: str, number: int) -> Optional[Dict]:
    res = await session.execute(
        select(ChapterORM).where(ChapterORM.novel_id == novel_id, ChapterORM.chapter_number == number)
    )
    obj = res.scalar_one_or_none()
    return row_to_dict(obj) if obj else None


async def delete_by_id(session: AsyncSession, novel_id: str, chapter_id: str) -> bool:
    res = await session.execute(
        delete(ChapterORM).where(ChapterORM.id == chapter_id, ChapterORM.novel_id == novel_id)
    )
    await session.commit()
    return res.rowcount > 0  # type: ignore[no-any-return]


def row_to_dict(obj: ChapterORM) -> Dict:
    return {
        "id": obj.id,
        "novel_id": obj.novel_id,
        "outline_id": obj.outline_id,
        "chapter_number": obj.chapter_number,
        "title": obj.title,
        "content": obj.content,
        "word_count": obj.word_count,
        "writing_style": obj.writing_style,
        "include_global_lines": obj.include_global_lines,
        "additional_instructions": obj.additional_instructions,
        "created_at": obj.created_at,
        "updated_at": obj.updated_at,
    }
