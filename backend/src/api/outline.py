"""Outline API routes."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from models.outline import OutlineCreate, OutlineResponse
from services import outline_service
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/outline", tags=["outline"])

@router.post("", response_model=OutlineResponse, status_code=status.HTTP_201_CREATED)
async def create_outline(payload: OutlineCreate):
    """Create an outline from an inspiration ID and target chapters."""
    return await outline_service.create_outline(payload)


@router.get("", response_model=List[OutlineResponse])
async def list_outlines():
    """List all outlines."""
    return await outline_service.list_outlines()


@router.get("/{outline_id}", response_model=OutlineResponse)
async def get_outline(outline_id: UUID):
    """Get an outline by ID."""
    record = await outline_service.get_outline(outline_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="大纲不存在")
    return record


@router.get("/inspiration/{inspiration_id}", response_model=List[OutlineResponse])
async def get_outlines_by_inspiration(inspiration_id: str):
    """Get outlines by inspiration ID."""
    return await outline_service.get_outlines_by_inspiration(inspiration_id)


@router.delete("/{outline_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_outline(outline_id: UUID):
    """Delete an outline by ID."""
    ok = await outline_service.delete_outline(outline_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="大纲不存在")
    return None


class OutlineBatchCreate(BaseModel):
    inspiration_id: str = Field(..., description="小说/灵感ID")
    start_chapter: int = Field(..., ge=1, description="起始章节号（例如 1 或 11）")
    count: int = Field(default=10, ge=1, le=50, description="生成批次数量（默认10章）")


@router.post("/batch", response_model=OutlineResponse, status_code=status.HTTP_201_CREATED)
async def create_outline_batch(payload: OutlineBatchCreate):
    """按批次生成大纲（例如 1-10、11-20）。"""
    return await outline_service.create_outline_batch(payload)
