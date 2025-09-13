"""
大纲数据模型
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class OutlineCreate(BaseModel):
    """大纲创建请求模型"""
    inspiration_id: str = Field(..., min_length=1, description="灵感ID")
    target_chapters: int = Field(..., ge=1, le=100, description="目标章节数")
    complexity: Optional[str] = Field(
        default="medium", 
        description="复杂度", 
        pattern="^(simple|medium|complex)$"
    )
    pacing: Optional[str] = Field(
        default="balanced", 
        description="节奏", 
        pattern="^(slow|balanced|fast)$"
    )
    additional_instructions: Optional[str] = Field(
        default=None, 
        max_length=1000, 
        description="额外指令"
    )


class ChapterOutline(BaseModel):
    """章节大纲模型"""
    chapter_number: int
    title: str
    summary: str
    key_events: List[str]
    character_development: Optional[List[str]]
    plot_points: Optional[List[str]]


class OutlineResponse(BaseModel):
    """大纲响应模型"""
    id: UUID
    inspiration_id: str
    target_chapters: int
    complexity: str
    pacing: str
    chapters: List[ChapterOutline]
    additional_instructions: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OutlineInDB(BaseModel):
    """数据库中的大纲模型"""
    id: UUID
    inspiration_id: str
    target_chapters: int
    complexity: str
    pacing: str
    chapters: List[Dict[str, Any]]
    additional_instructions: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True