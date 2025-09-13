from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import StoryMemory as StoryMemoryORM


async def create(session: AsyncSession, novel_id: str, chunk_index: int, summary_json: Dict, summary_text: str) -> Dict:
    obj = StoryMemoryORM(
        id=str(uuid4()),
        novel_id=novel_id,
        chunk_index=chunk_index,
        summary_json=summary_json,
        summary_text=summary_text,
        created_at=datetime.now(),
    )
    session.add(obj)
    await session.commit()
    return row_to_dict(obj)


async def latest(session: AsyncSession, novel_id: str, limit: int = 3) -> List[Dict]:
    res = await session.execute(
        select(StoryMemoryORM).where(StoryMemoryORM.novel_id == novel_id).order_by(StoryMemoryORM.chunk_index.desc())
    )
    rows = res.scalars().all()
    out = [row_to_dict(x) for x in rows[:limit]]
    return out


def row_to_dict(obj: StoryMemoryORM) -> Dict:
    return {
        "id": obj.id,
        "novel_id": obj.novel_id,
        "chunk_index": obj.chunk_index,
        "summary_json": obj.summary_json,
        "summary_text": obj.summary_text,
        "created_at": obj.created_at,
    }

