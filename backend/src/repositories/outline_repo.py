from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Outline as OutlineORM


async def create(session: AsyncSession, record: Dict) -> Dict:
    now = datetime.now()
    obj = OutlineORM(
        id=str(record["id"]),
        inspiration_id=record["inspiration_id"],
        target_chapters=record["target_chapters"],
        complexity=record["complexity"],
        pacing=record["pacing"],
        chapters=record["chapters"],
        additional_instructions=record.get("additional_instructions"),
        created_at=now,
        updated_at=now,
    )
    session.add(obj)
    await session.commit()
    return row_to_dict(obj)


async def list_all(session: AsyncSession) -> List[Dict]:
    res = await session.execute(select(OutlineORM))
    return [row_to_dict(o) for o in res.scalars().all()]


async def get(session: AsyncSession, outline_id: str) -> Optional[Dict]:
    res = await session.execute(select(OutlineORM).where(OutlineORM.id == outline_id))
    obj = res.scalar_one_or_none()
    return row_to_dict(obj) if obj else None


async def by_inspiration(session: AsyncSession, inspiration_id: str) -> List[Dict]:
    res = await session.execute(
        select(OutlineORM).where(OutlineORM.inspiration_id == inspiration_id)
    )
    return [row_to_dict(o) for o in res.scalars().all()]


async def delete_by_id(session: AsyncSession, outline_id: str) -> bool:
    res = await session.execute(delete(OutlineORM).where(OutlineORM.id == outline_id))
    await session.commit()
    return res.rowcount > 0  # type: ignore[no-any-return]


async def update_by_id(session: AsyncSession, outline_id: str, updates: Dict) -> Optional[Dict]:
    res = await session.execute(select(OutlineORM).where(OutlineORM.id == outline_id))
    obj = res.scalar_one_or_none()
    if not obj:
        return None
    changed = False
    if "chapters" in updates:
        obj.chapters = updates["chapters"]
        changed = True
    if "additional_instructions" in updates:
        obj.additional_instructions = updates["additional_instructions"]
        changed = True
    if changed:
        obj.updated_at = datetime.now()
        await session.commit()
    return row_to_dict(obj)


def row_to_dict(obj: OutlineORM) -> Dict:
    return {
        "id": obj.id,
        "inspiration_id": obj.inspiration_id,
        "target_chapters": obj.target_chapters,
        "complexity": obj.complexity,
        "pacing": obj.pacing,
        "chapters": obj.chapters,
        "additional_instructions": obj.additional_instructions,
        "created_at": obj.created_at,
        "updated_at": obj.updated_at,
    }
