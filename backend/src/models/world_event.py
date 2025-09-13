"""
世界事件数据模型
用于跟踪故事世界中的关键事件和发展
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4


class WorldEventCreate(BaseModel):
    """世界事件创建请求模型"""
    novel_id: str = Field(..., min_length=1, description="所属小说ID")
    title: str = Field(..., min_length=1, max_length=200, description="事件标题")
    description: str = Field(..., min_length=10, max_length=2000, description="事件描述")
    event_type: str = Field(
        ..., 
        description="事件类型",
        pattern="^(historical|personal|global|supernatural|technological|political|cultural|environmental)$"
    )
    timeline_position: Optional[str] = Field(default=None, max_length=100, description="时间线位置描述")
    impact_level: str = Field(
        default="medium", 
        description="影响程度",
        pattern="^(low|medium|high|critical)$"
    )
    affectedCharacters: Optional[List[str]] = Field(default=[], description="受影响的角色列表")
    related_events: Optional[List[str]] = Field(default=[], description="相关事件ID列表")
    consequences: Optional[List[str]] = Field(default=[], description="事件后果")
    significance: Optional[str] = Field(default=None, max_length=500, description="事件重要性说明")


class WorldEventResponse(BaseModel):
    """世界事件响应模型"""
    id: UUID
    novel_id: str
    title: str
    description: str
    event_type: str
    timeline_position: Optional[str]
    impact_level: str
    affectedCharacters: List[str]
    related_events: List[str]
    consequences: List[str]
    significance: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorldEventInDB(BaseModel):
    """数据库中的世界事件模型"""
    id: UUID
    novel_id: str
    title: str
    description: str
    event_type: str
    timeline_position: Optional[str]
    impact_level: str
    affectedCharacters: List[str]
    related_events: List[str]
    consequences: List[str]
    significance: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorldEventUpdate(BaseModel):
    """世界事件更新请求模型"""
    title: Optional[str] = Field(default=None, min_length=1, max_length=200, description="事件标题")
    description: Optional[str] = Field(default=None, min_length=10, max_length=2000, description="事件描述")
    event_type: Optional[str] = Field(
        default=None, 
        description="事件类型",
        pattern="^(historical|personal|global|supernatural|technological|political|cultural|environmental)$"
    )
    timeline_position: Optional[str] = Field(default=None, max_length=100, description="时间线位置描述")
    impact_level: Optional[str] = Field(
        default=None, 
        description="影响程度",
        pattern="^(low|medium|high|critical)$"
    )
    affectedCharacters: Optional[List[str]] = Field(default=None, description="受影响的角色列表")
    related_events: Optional[List[str]] = Field(default=None, description="相关事件ID列表")
    consequences: Optional[List[str]] = Field(default=None, description="事件后果")
    significance: Optional[str] = Field(default=None, max_length=500, description="事件重要性说明")


class EventTimeline(BaseModel):
    """事件时间线模型"""
    events: List[WorldEventResponse] = Field(default=[], description="按时间顺序排列的事件")
    total_events: int = Field(default=0, description="总事件数")
    timeline_description: Optional[str] = Field(default=None, description="时间线总体描述")


class EventImpactAnalysis(BaseModel):
    """事件影响分析模型"""
    event_id: UUID
    impact_summary: str = Field(..., description="影响总结")
    affected_plot_elements: List[str] = Field(default=[], description="受影响的情节元素")
    character_development_impacts: Dict[str, str] = Field(default={}, description="角色发展影响")
    future_consequences: List[str] = Field(default=[], description="未来后果预测")
    narrative_importance: str = Field(..., description="叙事重要性评估")


class EventChain(BaseModel):
    """事件链模型"""
    chain_id: UUID
    trigger_event: WorldEventResponse
    subsequent_events: List[WorldEventResponse]
    causal_relationships: List[Dict[str, Any]] = Field(default=[], description="因果关系描述")
    overall_narrative_function: str = Field(..., description="整体叙事功能")


class WorldEventFilter(BaseModel):
    """世界事件过滤模型"""
    novel_id: Optional[str] = Field(default=None, description="小说ID过滤")
    event_types: Optional[List[str]] = Field(default=None, description="事件类型过滤")
    impact_levels: Optional[List[str]] = Field(default=None, description="影响程度过滤")
    timeline_range: Optional[Dict[str, str]] = Field(default=None, description="时间范围过滤")
    characters_involved: Optional[List[str]] = Field(default=None, description="涉及角色过滤")
    search_query: Optional[str] = Field(default=None, max_length=200, description="搜索关键词")