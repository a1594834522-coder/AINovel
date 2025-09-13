"""Chapter API routes."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path, status

from models.chapter import ChapterCreate, ChapterResponse
from services import chapter_service, global_lines_service
from realtime import events

router = APIRouter(prefix="/api/novel/{novel_id}/chapter", tags=["chapter"])

@router.post("", response_model=ChapterResponse, status_code=status.HTTP_201_CREATED)
async def create_chapter(
    novel_id: str = Path(..., description="小说ID"),
    payload: ChapterCreate = ...,
):
    """Create a chapter for a novel."""
    chapter = await chapter_service.create_chapter(novel_id, payload)
    # 章节落库后，更新全局线并广播两类事件
    try:
        updated_gl = await global_lines_service.update_on_chapter(novel_id, chapter)
        await events.publish(novel_id, {"type": "global_lines.update", "data": updated_gl})
        # 注意：update_on_chapter 内部已尝试 AI 抽取并合并人物/关系；此处再次广播确保前端就绪
        latest = await global_lines_service.get(novel_id)
        await events.publish(novel_id, {"type": "global_lines.update", "data": latest})
    except Exception:
        pass
    try:
        await events.publish(
            novel_id,
            {
                "type": "chapter.created",
                "data": {
                    "id": str(chapter.get("id")),
                    "chapter_number": chapter.get("chapter_number"),
                    "title": chapter.get("title"),
                },
            },
        )
    except Exception:
        pass
    return chapter


@router.get("", response_model=List[ChapterResponse])
async def list_chapters(novel_id: str = Path(..., description="小说ID")):
    """List all chapters for a novel."""
    return await chapter_service.list_chapters(novel_id)


@router.get("/{chapter_id}", response_model=ChapterResponse)
async def get_chapter(
    novel_id: str = Path(..., description="小说ID"),
    chapter_id: UUID = Path(..., description="章节ID"),
):
    """Get a chapter by ID."""
    record = await chapter_service.get_chapter(novel_id, chapter_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章节不存在")
    return record


@router.get("/number/{chapter_number}", response_model=ChapterResponse)
async def get_chapter_by_number(
    novel_id: str = Path(..., description="小说ID"),
    chapter_number: int = Path(..., ge=1, le=100, description="章节编号"),
):
    """Get a chapter by its number within a novel."""
    record = await chapter_service.get_chapter_by_number(novel_id, chapter_number)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章节不存在")
    return record


@router.delete("/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chapter(
    novel_id: str = Path(..., description="小说ID"),
    chapter_id: UUID = Path(..., description="章节ID"),
):
    """Delete a chapter by ID."""
    ok = await chapter_service.delete_chapter(novel_id, chapter_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章节不存在")
    return None
