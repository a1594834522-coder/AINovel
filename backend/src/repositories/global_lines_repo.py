from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import GlobalLines as GlobalLinesORM


async def get_or_default(session: AsyncSession, novel_id: str) -> Dict:
    res = await session.execute(
        select(GlobalLinesORM).where(GlobalLinesORM.novel_id == novel_id)
    )
    obj = res.scalar_one_or_none()
    if obj:
        return row_to_dict(obj)
    # default
    now = datetime.now()
    obj = GlobalLinesORM(
        novel_id=novel_id,
        worldline={"summary": "", "key_events": [], "settings": [], "timeline": []},
        characterline={
            "main_characters": [],
            "supporting_characters": [],
            "character_relationships": [],
        },
        relationshipline={
            "relationships": [],
            "development_arcs": [],
            "emotional_themes": [],
        },
        updated_at=now,
    )
    session.add(obj)
    await session.commit()
    return row_to_dict(obj)


async def upsert(session: AsyncSession, novel_id: str, record: Dict) -> Dict:
    res = await session.execute(
        select(GlobalLinesORM).where(GlobalLinesORM.novel_id == novel_id)
    )
    obj = res.scalar_one_or_none()
    now = datetime.now()
    if obj:
        obj.worldline = record["worldline"]
        obj.characterline = record["characterline"]
        obj.relationshipline = record["relationshipline"]
        obj.updated_at = now
    else:
        obj = GlobalLinesORM(
            novel_id=novel_id,
            worldline=record["worldline"],
            characterline=record["characterline"],
            relationshipline=record["relationshipline"],
            updated_at=now,
        )
        session.add(obj)
    await session.commit()
    return row_to_dict(obj)


def row_to_dict(obj: GlobalLinesORM) -> Dict:
    return {
        "worldline": obj.worldline,
        "characterline": obj.characterline,
        "relationshipline": obj.relationshipline,
        "updated_at": obj.updated_at,
    }
