"""
关系数据模型
用于管理和跟踪角色之间的关系、发展轨迹和情感变化
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum


class RelationshipType(str, Enum):
    """关系类型枚举"""
    FAMILY = "family"                    # 家庭关系
    ROMANTIC = "romantic"               # 恋爱关系
    FRIENDSHIP = "friendship"           # 友谊关系
    RIVALRY = "rivalry"                 # 竞争关系
    ENMITY = "enmity"                   # 敌对关系
    MENTORSHIP = "mentorship"           # 师徒关系
    COLLEAGUE = "colleague"             # 同事关系
    ALLIANCE = "alliance"               # 同盟关系
    NEUTRAL = "neutral"                 # 中立关系
    COMPLEX = "complex"                 # 复杂关系


class RelationshipStatus(str, Enum):
    """关系状态枚举"""
    FORMING = "forming"         # 形成中
    STABLE = "stable"           # 稳定
    STRAINED = "strained"       # 紧张
    DETERIORATING = "deteriorating"  # 恶化中
    IMPROVING = "improving"     # 改善中
    SEVERED = "severed"         # 断裂
    RECONCILED = "reconciled"   # 和解
    UNKNOWN = "unknown"         # 未知


class RelationshipCreate(BaseModel):
    """关系创建请求模型"""
    novel_id: str = Field(..., min_length=1, description="所属小说ID")
    character1_id: str = Field(..., min_length=1, description="角色1 ID")
    character2_id: str = Field(..., min_length=1, description="角色2 ID")
    relationship_type: RelationshipType = Field(..., description="关系类型")
    relationship_status: RelationshipStatus = Field(default=RelationshipStatus.FORMING, description="关系状态")
    description: str = Field(..., min_length=10, max_length=1000, description="关系详细描述")
    origin_story: Optional[str] = Field(default=None, max_length=2000, description="关系起源故事")
    emotional_tone: Optional[str] = Field(default=None, max_length=200, description="情感基调")
    intensity_level: int = Field(default=5, ge=1, le=10, description="强烈程度 1-10")
    importance_level: int = Field(default=5, ge=1, le=10, description="重要程度 1-10")
    public_perception: Optional[str] = Field(default=None, max_length=500, description="公众认知")
    secret_aspects: Optional[List[str]] = Field(default=[], description="秘密方面列表")
    key_moments: Optional[List[str]] = Field(default=[], description="关键时刻列表")
    shared_history: Optional[List[str]] = Field(default=[], description="共同历史列表")
    conflicts: Optional[List[str]] = Field(default=[], description="冲突列表")
    resolutions: Optional[List[str]] = Field(default=[], description="解决方案列表")
    mutual_benefits: Optional[List[str]] = Field(default=[], description="共同利益列表")
    mutual_obstacles: Optional[List[str]] = Field(default=[], description="共同障碍列表")
    influence_on_plot: Optional[str] = Field(default=None, max_length=500, description="对情节的影响")
    development_potential: Optional[str] = Field(default=None, max_length=500, description="发展潜力")


class RelationshipResponse(BaseModel):
    """关系响应模型"""
    id: UUID
    novel_id: str
    character1_id: str
    character2_id: str
    relationship_type: RelationshipType
    relationship_status: RelationshipStatus
    description: str
    origin_story: Optional[str]
    emotional_tone: Optional[str]
    intensity_level: int
    importance_level: int
    public_perception: Optional[str]
    secret_aspects: List[str]
    key_moments: List[str]
    shared_history: List[str]
    conflicts: List[str]
    resolutions: List[str]
    mutual_benefits: List[str]
    mutual_obstacles: List[str]
    influence_on_plot: Optional[str]
    development_potential: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RelationshipInDB(BaseModel):
    """数据库中的关系模型"""
    id: UUID
    novel_id: str
    character1_id: str
    character2_id: str
    relationship_type: RelationshipType
    relationship_status: RelationshipStatus
    description: str
    origin_story: Optional[str]
    emotional_tone: Optional[str]
    intensity_level: int
    importance_level: int
    public_perception: Optional[str]
    secret_aspects: List[str]
    key_moments: List[str]
    shared_history: List[str]
    conflicts: List[str]
    resolutions: List[str]
    mutual_benefits: List[str]
    mutual_obstacles: List[str]
    influence_on_plot: Optional[str]
    development_potential: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RelationshipUpdate(BaseModel):
    """关系更新请求模型"""
    relationship_type: Optional[RelationshipType] = Field(default=None, description="关系类型")
    relationship_status: Optional[RelationshipStatus] = Field(default=None, description="关系状态")
    description: Optional[str] = Field(default=None, min_length=10, max_length=1000, description="关系详细描述")
    origin_story: Optional[str] = Field(default=None, max_length=2000, description="关系起源故事")
    emotional_tone: Optional[str] = Field(default=None, max_length=200, description="情感基调")
    intensity_level: Optional[int] = Field(default=None, ge=1, le=10, description="强烈程度 1-10")
    importance_level: Optional[int] = Field(default=None, ge=1, le=10, description="重要程度 1-10")
    public_perception: Optional[str] = Field(default=None, max_length=500, description="公众认知")
    secret_aspects: Optional[List[str]] = Field(default=None, description="秘密方面列表")
    key_moments: Optional[List[str]] = Field(default=None, description="关键时刻列表")
    shared_history: Optional[List[str]] = Field(default=None, description="共同历史列表")
    conflicts: Optional[List[str]] = Field(default=None, description="冲突列表")
    resolutions: Optional[List[str]] = Field(default=None, description="解决方案列表")
    mutual_benefits: Optional[List[str]] = Field(default=None, description="共同利益列表")
    mutual_obstacles: Optional[List[str]] = Field(default=None, description="共同障碍列表")
    influence_on_plot: Optional[str] = Field(default=None, max_length=500, description="对情节的影响")
    development_potential: Optional[str] = Field(default=None, max_length=500, description="发展潜力")


class RelationshipMilestone(BaseModel):
    """关系里程碑模型"""
    milestone_id: UUID
    relationship_id: UUID
    milestone_name: str = Field(..., max_length=200, description="里程碑名称")
    description: str = Field(..., max_length=1000, description="里程碑描述")
    chapter_occurrence: Optional[str] = Field(default=None, max_length=100, description="发生章节")
    impact_on_relationship: str = Field(..., max_length=500, description="对关系的影响")
    emotional_changes: List[str] = Field(default=[], description="情感变化列表")
    consequence_seeds: List[str] = Field(default=[], description="后果种子列表")
    timeline_position: Optional[str] = Field(default=None, max_length=100, description="时间线位置")


class RelationshipEvolution(BaseModel):
    """关系进化模型"""
    relationship_id: UUID
    evolution_stages: List[RelationshipMilestone] = Field(default=[], description="进化阶段")
    overall_narrative_function: Optional[str] = Field(default=None, max_length=500, description="整体叙事功能")
    character_growth_influence: Optional[str] = Field(default=None, max_length=500, description="角色成长影响")
    thematic_relevance: Optional[str] = Field(default=None, max_length=500, description="主题相关性")
    audience_emotional_impact: Optional[str] = Field(default=None, max_length=300, description="观众情感影响")


class RelationshipNetwork(BaseModel):
    """关系网络模型"""
    novel_id: str
    character_relationships: Dict[str, List[RelationshipResponse]] = Field(default={}, description="角色关系映射")
    relationship_summary: Dict[str, Dict[str, Any]] = Field(default={}, description="关系总结统计")
    network_complexity_score: float = Field(default=0.0, ge=0.0, le=10.0, description="网络复杂度评分")
    most_central_characters: List[str] = Field(default=[], description="最中心角色列表")
    relationship_clusters: List[Dict[str, Any]] = Field(default=[], description="关系集群列表")


class RelationshipDynamics(BaseModel):
    """关系动态分析模型"""
    relationship_id: UUID
    power_dynamics: Dict[str, Any] = Field(default={}, description="权力动态")
    emotional_dynamics: Dict[str, Any] = Field(default={}, description="情感动态")
    communication_patterns: List[str] = Field(default=[], description="沟通模式列表")
    conflict_resolution_style: Optional[str] = Field(default=None, max_length=200, description="冲突解决风格")
    trust_level: float = Field(default=5.0, ge=0.0, le=10.0, description="信任程度")
    dependency_level: float = Field(default=5.0, ge=0.0, le=10.0, description="依赖程度")
    stability_prediction: str = Field(..., max_length=500, description="稳定性预测")
    change_triggers: List[str] = Field(default=[], description="变化触发因素列表")


class RelationshipFilter(BaseModel):
    """关系过滤模型"""
    novel_id: Optional[str] = Field(default=None, description="小说ID过滤")
    character_ids: Optional[List[str]] = Field(default=None, description="角色ID过滤")
    relationship_types: Optional[List[RelationshipType]] = Field(default=None, description="关系类型过滤")
    status_list: Optional[List[RelationshipStatus]] = Field(default=None, description="状态过滤")
    intensity_range: Optional[Dict[str, int]] = Field(default=None, description="强烈程度范围过滤")
    importance_range: Optional[Dict[str, int]] = Field(default=None, description="重要程度范围过滤")
    search_query: Optional[str] = Field(default=None, max_length=200, description="搜索关键词")


class RelationshipCompatibility(BaseModel):
    """关系兼容性分析模型"""
    character1_id: str
    character2_id: str
    compatibility_score: float = Field(..., ge=0.0, le=10.0, description="兼容性评分")
    strength_compatibility: Dict[str, float] = Field(default={}, description="优势兼容性")
    weakness_compatibility: Dict[str, float] = Field(default={}, description="劣势兼容性")
    personality_compatibility: float = Field(..., ge=0.0, le=10.0, description="个性兼容性")
    goal_alignment: float = Field(..., ge=0.0, le=10.0, description="目标一致性")
    conflict_potential: float = Field(..., ge=0.0, le=10.0, description="冲突潜力")
    synergy_potential: float = Field(..., ge=0.0, le=10.0, description="协同潜力")
    recommended_relationship_types: List[RelationshipType] = Field(default=[], description="推荐关系类型")
    relationship_development_suggestions: List[str] = Field(default=[], description="关系发展建议")


class RelationshipImpactAnalysis(BaseModel):
    """关系影响分析模型"""
    relationship_id: UUID
    plot_impact_score: float = Field(..., ge=0.0, le=10.0, description="情节影响评分")
    character_development_impact: Dict[str, float] = Field(default={}, description="角色发展影响评分")
    thematic_contribution: float = Field(..., ge=0.0, le=10.0, description="主题贡献度")
    audience_engagement_potential: float = Field(..., ge=0.0, le=10.0, description="观众参与潜力")
    narrative_necessity: float = Field(..., ge=0.0, le=10.0, description="叙事必要性")
    alternative_relationships: List[Dict[str, Any]] = Field(default=[], description="替代关系选项")
    optimization_suggestions: List[str] = Field(default=[], description="优化建议")


class RelationshipTimeline(BaseModel):
    """关系时间线模型"""
    relationship_id: UUID
    chronological_events: List[RelationshipMilestone] = Field(default=[], description="按时间排序的事件")
    relationship_phases: List[Dict[str, Any]] = Field(default=[], description="关系阶段列表")
    critical_turning_points: List[str] = Field(default=[], description="关键转折点列表")
    seasonal_patterns: Optional[Dict[str, str]] = Field(default=None, description="季节性模式")
    long_term_trends: List[str] = Field(default=[], description="长期趋势列表")
    future_projections: List[Dict[str, Any]] = Field(default=[], description="未来预测列表")