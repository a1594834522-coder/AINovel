"""Inspiration API routes (DB-backed)."""

from datetime import datetime
from typing import List
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, status

from models.inspiration import InspirationCreate, InspirationResponse
from database.connection import async_session
from repositories import inspiration_repo
from services import global_lines_service

router = APIRouter(prefix="/api/inspiration", tags=["inspiration"])


@router.post("", response_model=InspirationResponse, status_code=status.HTTP_201_CREATED)
async def create_inspiration(inspiration: InspirationCreate):
    """Create a new inspiration (persisted)."""
    record = {
        "id": uuid4(),
        "title": inspiration.title,
        "description": inspiration.description,
        "target_chapters": inspiration.target_chapters,
        "genre": inspiration.genre or [],
        "style": inspiration.style,
        "theme": inspiration.theme,
    }
    async with async_session() as session:
        created = await inspiration_repo.create(session, record)
    # 初始化三条全局线，使其成为“全局变量”立即可见
    try:
        await global_lines_service.initialize_with_seeds(str(created["id"]), inspiration.seeds or None)
    except Exception:
        pass
    return created


@router.get("", response_model=List[InspirationResponse])
async def list_inspirations():
    """List inspirations."""
    async with async_session() as session:
        return await inspiration_repo.list_all(session)


@router.get("/{inspiration_id}", response_model=InspirationResponse)
async def get_inspiration(inspiration_id: UUID):
    """Get inspiration by ID."""
    async with async_session() as session:
        record = await inspiration_repo.get(session, str(inspiration_id))
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="灵感不存在")
    return record


@router.delete("/{inspiration_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_inspiration(inspiration_id: UUID):
    """Delete an inspiration by ID."""
    async with async_session() as session:
        ok = await inspiration_repo.delete_by_id(session, str(inspiration_id))
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="灵感不存在")
    return None
