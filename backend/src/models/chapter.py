"""
章节数据模型
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class ChapterCreate(BaseModel):
    """章节创建请求模型"""
    outline_id: str = Field(..., min_length=1, description="大纲ID")
    chapter_number: int = Field(..., ge=1, le=100, description="章节编号")
    writing_style: Optional[str] = Field(
        default="detailed", 
        description="写作风格", 
        pattern="^(concise|detailed|literary|conversational)$"
    )
    include_global_lines: Optional[bool] = Field(
        default=True, 
        description="是否包含全局故事线"
    )
    additional_instructions: Optional[str] = Field(
        default=None, 
        max_length=1000, 
        description="额外指令"
    )


class ChapterResponse(BaseModel):
    """章节响应模型"""
    id: UUID
    novel_id: str
    outline_id: str
    chapter_number: int
    title: str
    content: str
    word_count: int
    writing_style: str
    include_global_lines: bool
    additional_instructions: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChapterInDB(BaseModel):
    """数据库中的章节模型"""
    id: UUID
    novel_id: str
    outline_id: str
    chapter_number: int
    title: str
    content: str
    word_count: int
    writing_style: str
    include_global_lines: bool
    additional_instructions: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True