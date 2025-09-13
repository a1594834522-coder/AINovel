"""
全局故事线数据模型
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Worldline(BaseModel):
    """世界线模型"""
    summary: str = Field(..., max_length=1000, description="世界线概要")
    key_events: List[str] = Field(default=[], description="关键事件列表")
    settings: List[Dict[str, Any]] = Field(default=[], description="场景设置列表")
    timeline: Optional[List[Dict[str, Any]]] = Field(default=[], description="时间线事件")
    notes: Optional[List[str]] = Field(default=[], description="用户提示/编辑备注")


class Character(BaseModel):
    """角色模型"""
    name: str = Field(..., max_length=100, description="角色名称")
    description: str = Field(..., max_length=500, description="角色描述")
    personality: List[str] = Field(default=[], description="性格特质")
    background: Optional[str] = Field(default=None, max_length=1000, description="背景故事")
    goals: Optional[List[str]] = Field(default=[], description="目标")
    development: Optional[List[str]] = Field(default=[], description="发展轨迹")
    # 扩展属性（可选）：财富/战斗力/智力与随身物品
    wealth: Optional[int] = Field(default=0, ge=0, description="财富/资产")
    power: Optional[int] = Field(default=0, ge=0, le=9999, description="战斗力")
    intelligence: Optional[int] = Field(default=0, ge=0, le=9999, description="智力")
    items: Optional[List[str]] = Field(default=[], description="武器/法宝/物品列表")


class Characterline(BaseModel):
    """人物线模型"""
    main_characters: List[Character] = Field(default=[], description="主要角色列表")
    supporting_characters: List[Character] = Field(default=[], description="配角列表")
    character_relationships: Optional[List[Dict[str, Any]]] = Field(
        default=[], description="角色关系"
    )
    notes: Optional[List[str]] = Field(default=[], description="用户提示/编辑备注")


class Relationship(BaseModel):
    """关系模型"""
    character1: str = Field(..., description="角色1名称")
    character2: str = Field(..., description="角色2名称")
    relationship_type: str = Field(..., description="关系类型")
    description: str = Field(..., max_length=500, description="关系描述")
    development: Optional[List[str]] = Field(default=[], description="关系发展")


class Relationshipline(BaseModel):
    """感情线模型"""
    relationships: List[Relationship] = Field(default=[], description="关系列表")
    development_arcs: List[Dict[str, Any]] = Field(default=[], description="发展弧线")
    emotional_themes: Optional[List[str]] = Field(default=[], description="情感主题")
    notes: Optional[List[str]] = Field(default=[], description="用户提示/编辑备注")


class GlobalLinesCreate(BaseModel):
    """全局故事线创建/更新请求模型"""
    worldline: Worldline
    characterline: Characterline
    relationshipline: Relationshipline


class GlobalLinesResponse(BaseModel):
    """全局故事线响应模型"""
    worldline: Worldline
    characterline: Characterline
    relationshipline: Relationshipline
    updated_at: datetime

    class Config:
        from_attributes = True


class GlobalLinesInDB(BaseModel):
    """数据库中的全局故事线模型"""
    novel_id: str
    worldline: Dict[str, Any]
    characterline: Dict[str, Any]
    relationshipline: Dict[str, Any]
    updated_at: datetime

    class Config:
        from_attributes = True
