from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import EntityCandidate as CandidateORM


async def create_many(session: AsyncSession, novel_id: str, items: List[Dict]) -> List[Dict]:
    out = []
    now = datetime.now()
    for it in items:
        obj = CandidateORM(
            id=str(uuid4()),
            novel_id=novel_id,
            type=it["type"],
            payload=it["payload"],
            status="pending",
            reason=None,
            created_at=now,
            decided_at=None,
        )
        session.add(obj)
        out.append(row_to_dict(obj))
    await session.commit()
    return out


async def list_pending(session: AsyncSession, novel_id: str, typ: Optional[str] = None) -> List[Dict]:
    stmt = select(CandidateORM).where(CandidateORM.novel_id == novel_id, CandidateORM.status == "pending")
    if typ:
        stmt = stmt.where(CandidateORM.type == typ)
    res = await session.execute(stmt)
    return [row_to_dict(x) for x in res.scalars().all()]


async def get_by_id(session: AsyncSession, novel_id: str, cid: str) -> Optional[Dict]:
    res = await session.execute(select(CandidateORM).where(CandidateORM.id == cid, CandidateORM.novel_id == novel_id))
    obj = res.scalar_one_or_none()
    return row_to_dict(obj) if obj else None


async def set_status(session: AsyncSession, novel_id: str, cid: str, status: str, reason: Optional[str]) -> Optional[Dict]:
    res = await session.execute(select(CandidateORM).where(CandidateORM.id == cid, CandidateORM.novel_id == novel_id))
    obj = res.scalar_one_or_none()
    if not obj:
        return None
    obj.status = status
    obj.reason = reason
    obj.decided_at = datetime.now()
    await session.commit()
    return row_to_dict(obj)


def row_to_dict(obj: CandidateORM) -> Dict:
    return {
        "id": obj.id,
        "novel_id": obj.novel_id,
        "type": obj.type,
        "payload": obj.payload,
        "status": obj.status,
        "reason": obj.reason,
        "created_at": obj.created_at,
        "decided_at": obj.decided_at,
    }

