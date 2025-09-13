"""
灵感数据模型
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4


class InspirationCreate(BaseModel):
    """灵感创建请求模型"""
    title: str = Field(..., min_length=1, max_length=200, description="灵感标题")
    description: str = Field(..., min_length=10, max_length=2000, description="灵感详细描述")
    target_chapters: int = Field(..., ge=1, le=100, description="目标章节数")
    genre: Optional[List[str]] = Field(default=[], description="题材类型列表")
    style: Optional[str] = Field(default=None, max_length=100, description="写作风格")
    theme: Optional[str] = Field(default=None, max_length=200, description="主题")
    seeds: Optional[Dict[str, Any]] = Field(default=None, description="可选：初始化全局线的种子数据，如世界摘要/人物/关系")


class InspirationResponse(BaseModel):
    """灵感响应模型"""
    id: UUID
    title: str
    description: str
    target_chapters: int
    genre: List[str]
    style: Optional[str]
    theme: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class InspirationInDB(BaseModel):
    """数据库中的灵感模型"""
    id: UUID
    title: str
    description: str
    target_chapters: int
    genre: List[str]
    style: Optional[str]
    theme: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
