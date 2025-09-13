"""
角色数据模型
用于管理和跟踪小说中的角色信息、发展轨迹和特征
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class CharacterRole(str, Enum):
    """角色角色类型枚举"""
    PROTAGONIST = "protagonist"  # 主角
    ANTAGONIST = "antagonist"    # 反派
    DEUTERAGONIST = "deuteragonist"  # 第二主角
    SUPPORTING = "supporting"   # 配角
    MINOR = "minor"            # 次要角色
    CAMEO = "cameo"           # 客串角色


class CharacterStatus(str, Enum):
    """角色状态枚举"""
    ACTIVE = "active"         # 活跃
    DECEASED = "deceased"     # 已故
    MISSING = "missing"       # 失踪
    RETIRED = "retired"       # 退休/隐退
    UNKNOWN = "unknown"       # 未知


class CharacterCreate(BaseModel):
    """角色创建请求模型"""
    novel_id: str = Field(..., min_length=1, description="所属小说ID")
    name: str = Field(..., min_length=1, max_length=100, description="角色名称")
    role: CharacterRole = Field(default=CharacterRole.SUPPORTING, description="角色类型")
    age: Optional[int] = Field(default=None, ge=0, le=1000, description="年龄")
    gender: Optional[str] = Field(default=None, max_length=50, description="性别")
    occupation: Optional[str] = Field(default=None, max_length=100, description="职业")
    physical_description: Optional[str] = Field(default=None, max_length=1000, description="外貌描述")
    personality_traits: List[str] = Field(default=[], description="性格特质列表")
    background_story: Optional[str] = Field(default=None, max_length=2000, description="背景故事")
    motivations: List[str] = Field(default=[], description="动机列表")
    goals: List[str] = Field(default=[], description="目标列表")
    fears: List[str] = Field(default=[], description="恐惧列表")
    strengths: List[str] = Field(default=[], description="优点列表")
    weaknesses: List[str] = Field(default=[], description="缺点列表")
    internal_conflicts: List[str] = Field(default=[], description="内心冲突列表")
    external_conflicts: List[str] = Field(default=[], description="外部冲突列表")
    character_arc_summary: Optional[str] = Field(default=None, max_length=500, description="角色发展弧线总结")
    relationship_notes: Optional[str] = Field(default=None, max_length=1000, description="关系说明")
    importance_level: int = Field(default=5, ge=1, le=10, description="重要程度 1-10")
    first_appearance: Optional[str] = Field(default=None, max_length=100, description="初次登场章节")
    status: CharacterStatus = Field(default=CharacterStatus.ACTIVE, description="角色状态")


class CharacterResponse(BaseModel):
    """角色响应模型"""
    id: UUID
    novel_id: str
    name: str
    role: CharacterRole
    age: Optional[int]
    gender: Optional[str]
    occupation: Optional[str]
    physical_description: Optional[str]
    personality_traits: List[str]
    background_story: Optional[str]
    motivations: List[str]
    goals: List[str]
    fears: List[str]
    strengths: List[str]
    weaknesses: List[str]
    internal_conflicts: List[str]
    external_conflicts: List[str]
    character_arc_summary: Optional[str]
    relationship_notes: Optional[str]
    importance_level: int
    first_appearance: Optional[str]
    status: CharacterStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CharacterInDB(BaseModel):
    """数据库中的角色模型"""
    id: UUID
    novel_id: str
    name: str
    role: CharacterRole
    age: Optional[int]
    gender: Optional[str]
    occupation: Optional[str]
    physical_description: Optional[str]
    personality_traits: List[str]
    background_story: Optional[str]
    motivations: List[str]
    goals: List[str]
    fears: List[str]
    strengths: List[str]
    weaknesses: List[str]
    internal_conflicts: List[str]
    external_conflicts: List[str]
    character_arc_summary: Optional[str]
    relationship_notes: Optional[str]
    importance_level: int
    first_appearance: Optional[str]
    status: CharacterStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CharacterUpdate(BaseModel):
    """角色更新请求模型"""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100, description="角色名称")
    role: Optional[CharacterRole] = Field(default=None, description="角色类型")
    age: Optional[int] = Field(default=None, ge=0, le=1000, description="年龄")
    gender: Optional[str] = Field(default=None, max_length=50, description="性别")
    occupation: Optional[str] = Field(default=None, max_length=100, description="职业")
    physical_description: Optional[str] = Field(default=None, max_length=1000, description="外貌描述")
    personality_traits: Optional[List[str]] = Field(default=None, description="性格特质列表")
    background_story: Optional[str] = Field(default=None, max_length=2000, description="背景故事")
    motivations: Optional[List[str]] = Field(default=None, description="动机列表")
    goals: Optional[List[str]] = Field(default=None, description="目标列表")
    fears: Optional[List[str]] = Field(default=None, description="恐惧列表")
    strengths: Optional[List[str]] = Field(default=None, description="优点列表")
    weaknesses: Optional[List[str]] = Field(default=None, description="缺点列表")
    internal_conflicts: Optional[List[str]] = Field(default=None, description="内心冲突列表")
    external_conflicts: Optional[List[str]] = Field(default=None, description="外部冲突列表")
    character_arc_summary: Optional[str] = Field(default=None, max_length=500, description="角色发展弧线总结")
    relationship_notes: Optional[str] = Field(default=None, max_length=1000, description="关系说明")
    importance_level: Optional[int] = Field(default=None, ge=1, le=10, description="重要程度 1-10")
    first_appearance: Optional[str] = Field(default=None, max_length=100, description="初次登场章节")
    status: Optional[CharacterStatus] = Field(default=None, description="角色状态")


class CharacterDevelopmentStage(BaseModel):
    """角色发展阶段模型"""
    stage_id: UUID
    character_id: UUID
    stage_name: str = Field(..., max_length=100, description="阶段名称")
    description: str = Field(..., max_length=1000, description="阶段描述")
    chapter_range: Optional[str] = Field(default=None, max_length=50, description="章节范围")
    key_changes: List[str] = Field(default=[], description="关键变化列表")
    learned_lessons: List[str] = Field(default=[], description="学到的教训列表")
    milestones_reached: List[str] = Field(default=[], description="达到的里程碑")
    timeline_position: Optional[str] = Field(default=None, max_length=100, description="时间线位置")


class CharacterRelationship(BaseModel):
    """角色关系简化模型"""
    related_character_id: UUID
    relationship_type: str = Field(..., max_length=50, description="关系类型")
    relationship_description: str = Field(..., max_length=500, description="关系描述")
    relationship_strength: int = Field(default=5, ge=1, le=10, description="关系强度 1-10")
    relationship_status: str = Field(default="active", max_length=50, description="关系状态")


class CharacterProfile(BaseModel):
    """角色详细档案模型"""
    character: CharacterResponse
    development_stages: List[CharacterDevelopmentStage] = Field(default=[], description="发展阶段")
    relationships: List[CharacterRelationship] = Field(default=[], description="关系列表")
    character_evolution_summary: Optional[str] = Field(default=None, max_length=1000, description="角色进化总结")
    psychological_analysis: Optional[str] = Field(default=None, max_length=1000, description="心理分析")
    narrative_function: Optional[str] = Field(default=None, max_length=500, description="叙事功能")


class CharacterFilter(BaseModel):
    """角色过滤模型"""
    novel_id: Optional[str] = Field(default=None, description="小说ID过滤")
    roles: Optional[List[CharacterRole]] = Field(default=None, description="角色类型过滤")
    status_list: Optional[List[CharacterStatus]] = Field(default=None, description="状态过滤")
    importance_range: Optional[Dict[str, int]] = Field(default=None, description="重要程度范围过滤")
    age_range: Optional[Dict[str, int]] = Field(default=None, description="年龄范围过滤")
    occupations: Optional[List[str]] = Field(default=None, description="职业过滤")
    search_query: Optional[str] = Field(default=None, max_length=200, description="搜索关键词")


class CharacterAnalysis(BaseModel):
    """角色分析模型"""
    character_id: UUID
    complexity_score: float = Field(..., ge=0.0, le=10.0, description="复杂度评分")
    development_potential: float = Field(..., ge=0.0, le=10.0, description="发展潜力评分")
    narrative_importance: float = Field(..., ge=0.0, le=10.0, description="叙事重要性评分")
    psychological_depth: float = Field(..., ge=0.0, le=10.0, description="心理深度评分")
    audience_connection_potential: float = Field(..., ge=0.0, le=10.0, description="观众连接潜力评分")
    overall_assessment: str = Field(..., max_length=1000, description="总体评估")
    improvement_suggestions: List[str] = Field(default=[], description="改进建议")


class CharacterComparison(BaseModel):
    """角色对比模型"""
    character1: CharacterResponse
    character2: CharacterResponse
    similarities: List[str] = Field(default=[], description="相似点列表")
    differences: List[str] = Field(default=[], description="差异点列表")
    potential_conflicts: List[str] = Field(default=[], description="潜在冲突列表")
    relationship_dynamics: List[str] = Field(default=[], description="关系动态列表")
    narrative_synergy_potential: float = Field(default=5.0, ge=0.0, le=10.0, description="叙事协同潜力")