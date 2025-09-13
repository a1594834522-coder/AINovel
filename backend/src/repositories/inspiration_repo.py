from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Inspiration as InspirationORM


async def create(session: AsyncSession, data: Dict) -> Dict:
    now = datetime.now()
    obj = InspirationORM(
        id=str(data["id"]),
        title=data["title"],
        description=data["description"],
        target_chapters=data["target_chapters"],
        genre=data.get("genre") or [],
        style=data.get("style"),
        theme=data.get("theme"),
        created_at=now,
        updated_at=now,
    )
    session.add(obj)
    await session.commit()
    return row_to_dict(obj)


async def list_all(session: AsyncSession) -> List[Dict]:
    res = await session.execute(select(InspirationORM))
    return [row_to_dict(r) for r in res.scalars().all()]


async def get(session: AsyncSession, id_: str) -> Optional[Dict]:
    res = await session.execute(select(InspirationORM).where(InspirationORM.id == id_))
    obj = res.scalar_one_or_none()
    return row_to_dict(obj) if obj else None


async def delete_by_id(session: AsyncSession, id_: str) -> bool:
    res = await session.execute(delete(InspirationORM).where(InspirationORM.id == id_))
    await session.commit()
    return res.rowcount > 0  # type: ignore[no-any-return]


def row_to_dict(obj: InspirationORM) -> Dict:
    return {
        "id": obj.id,
        "title": obj.title,
        "description": obj.description,
        "target_chapters": obj.target_chapters,
        "genre": obj.genre or [],
        "style": obj.style,
        "theme": obj.theme,
        "created_at": obj.created_at,
        "updated_at": obj.updated_at,
    }
