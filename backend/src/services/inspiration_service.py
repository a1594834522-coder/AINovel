"""
灵感处理服务
处理灵感的创建、分析、验证和优化等核心业务逻辑
"""

from typing import Dict, List, Optional, Any, Union
from typing_extensions import TypedDict
from datetime import datetime
import logging
from uuid import uuid4, UUID
import asyncio
from abc import ABC, abstractmethod

from ..models.inspiration import InspirationCreate, InspirationResponse, InspirationInDB
from ..state.novel_creation import NovelCreationState, CreationStage, QualityMetric
from ..state.reducers import NovelCreationReducers, ReducerContext, ReducerResult

logger = logging.getLogger(__name__)


class InspirationAnalysisResult(TypedDict):
    """灵感分析结果"""
    feasibility_score: float                    # 可行性评分 0.0-10.0
    creativity_score: float                     # 创造性评分 0.0-10.0
    commercial_potential: float                  # 商业潜力评分 0.0-10.0
    target_audience_match: float                 # 目标受众匹配度 0.0-10.0
    complexity_assessment: str                  # 复杂度评估 (simple/medium/complex/epic)
    estimated_creation_time: Dict[str, int]     # 预估创作时间 {"days": X, "weeks": Y, "months": Z}
    genre_suggestions: List[str]                 # 题材建议
    style_recommendations: List[str]             # 风格建议
    structural_suggestions: List[str]            # 结构建议
    potential_challenges: List[str]              # 潜在挑战
    expansion_opportunities: List[str]           # 扩展机会
    overall_assessment: str                      # 总体评估文本
    confidence: float                           # 分析置信度 0.0-1.0


class InspirationEnhancement(TypedDict):
    """灵感增强结果"""
    enhanced_title: Optional[str]                # 增强后的标题
    enhanced_description: Optional[str]         # 增强后的描述
    additional_themes: List[str]                 # 额外主题
    suggested_genres: List[str]                 # 建议题材
    improved_target_chapters: Optional[int]     # 改进的目标章节数
    narrative_style_suggestions: List[str]      # 叙事风格建议
    conflict_enhancement_ideas: List[str]       # 冲突增强想法
    character_development_seeds: List[str]      # 角色发展种子
    plot_development_suggestions: List[str]     # 情节发展建议
    setting_enhancements: List[str]             # 设置增强
    thematic_depth_additions: List[str]         # 主题深度补充


class InspirationValidationResult(TypedDict):
    """灵感验证结果"""
    is_valid: bool                              # 是否有效
    score: float                                # 总体评分 0.0-10.0
    errors: List[str]                           # 错误列表
    warnings: List[str]                         # 警告列表
    suggestions: List[str]                      # 建议列表
    category_scores: Dict[str, float]           # 分类评分
    passed_validation_rules: List[str]          # 通过的验证规则
    failed_validation_rules: List[str]          # 失败的验证规则


class InspirationServiceConfig(TypedDict):
    """灵感服务配置"""
    enable_analysis: bool                       # 是否启用分析
    enable_enhancement: bool                    # 是否启用增强
    enable_validation: bool                     # 是否启用验证
    analysis_ai_model: str                      # 分析AI模型
    enhancement_ai_model: str                   # 增强AI模型
    validation_threshold: float                 # 验证阈值
    max_analysis_time: int                      # 最大分析时间（秒）
    cache_results: bool                         # 是否缓存结果
    auto_enhance: bool                          # 是否自动增强
    require_human_approval: bool                # 是否需要人工审批


class InspirationServiceMetrics(TypedDict):
    """灵感服务指标"""
    total_inspirations_created: int             # 总创建灵感数
    total_inspirations_analyzed: int            # 总分析灵感数
    total_inspirations_enhanced: int            # 总增强灵感数
    average_analysis_score: float               # 平均分析评分
    average_validation_score: float             # 平均验证评分
    enhancement_success_rate: float             # 增强成功率
    processing_time_stats: Dict[str, float]    # 处理时间统计
    quality_improvement_stats: Dict[str, float] # 质量改进统计
    user_satisfaction_scores: List[float]       # 用户满意度评分


class InspirationAnalysisEngine(ABC):
    """灵感分析引擎抽象基类"""
    
    @abstractmethod
    async def analyze_inspiration(self, inspiration: InspirationCreate) -> InspirationAnalysisResult:
        """分析灵感"""
        pass
    
    @abstractmethod
    async def enhance_inspiration(self, inspiration: InspirationCreate) -> InspirationEnhancement:
        """增强灵感"""
        pass
    
    @abstractmethod
    async def validate_inspiration(self, inspiration: InspirationCreate) -> InspirationValidationResult:
        """验证灵感"""
        pass


class DefaultInspirationAnalysisEngine(InspirationAnalysisEngine):
    """默认灵感分析引擎"""
    
    def __init__(self, config: Optional[InspirationServiceConfig] = None):
        self.config = config or {}
        self._initialize_config()
    
    def _initialize_config(self):
        """初始化配置"""
        defaults = {
            "analysis_ai_model": "gemini-pro",
            "enhancement_ai_model": "gemini-pro",
            "validation_threshold": 7.0,
            "max_analysis_time": 30,
            "cache_results": True,
            "auto_enhance": False
        }
        
        for key, value in defaults.items():
            if key not in self.config:
                self.config[key] = value
    
    async def analyze_inspiration(self, inspiration: InspirationCreate) -> InspirationAnalysisResult:
        """分析灵感"""
        logger.info(f"开始分析灵感: {inspiration.title}")
        
        start_time = datetime.now()
        
        try:
            # 模拟分析过程 - 在实际实现中这里会调用AI服务
            analysis_result = await self._perform_analysis(inspiration)
            
            # 检查分析时间
            analysis_time = (datetime.now() - start_time).total_seconds()
            if analysis_time > self.config["max_analysis_time"]:
                logger.warning(f"灵感分析耗时过长: {analysis_time:.2f}秒")
            
            logger.info(f"灵感分析完成: {inspiration.title} - 创造性评分: {analysis_result['creativity_score']:.2f}")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"分析灵感时发生错误: {str(e)}")
            raise
    
    async def enhance_inspiration(self, inspiration: InspirationCreate) -> InspirationEnhancement:
        """增强灵感"""
        logger.info(f"开始增强灵感: {inspiration.title}")
        
        try:
            # 模拟增强过程
            enhancement_result = await self._perform_enhancement(inspiration)
            
            logger.info(f"灵感增强完成: {inspiration.title}")
            
            return enhancement_result
            
        except Exception as e:
            logger.error(f"增强灵感时发生错误: {str(e)}")
            raise
    
    async def validate_inspiration(self, inspiration: InspirationCreate) -> InspirationValidationResult:
        """验证灵感"""
        logger.info(f"开始验证灵感: {inspiration.title}")
        
        try:
            # 模拟验证过程
            validation_result = await self._perform_validation(inspiration)
            
            logger.info(f"灵感验证完成: {inspiration.title} - 评分: {validation_result['score']:.2f}")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"验证灵感时发生错误: {str(e)}")
            raise
    
    async def _perform_analysis(self, inspiration: InspirationCreate) -> InspirationAnalysisResult:
        """执行分析（模拟实现）"""
        # 在实际实现中，这里会调用AI服务进行深度分析
        
        # 基于简单启发式规则计算评分
        feasibility_score = self._calculate_feasibility_score(inspiration)
        creativity_score = self._calculate_creativity_score(inspiration)
        commercial_potential = self._calculate_commercial_potential(inspiration)
        target_audience_match = self._calculate_target_audience_match(inspiration)
        complexity_assessment = self._assess_complexity(inspiration)
        
        # 生成预估时间
        estimated_time = self._estimate_creation_time(inspiration, complexity_assessment)
        
        # 生成建议
        suggestions = self._generate_analysis_suggestions(inspiration)
        
        return InspirationAnalysisResult(
            feasibility_score=feasibility_score,
            creativity_score=creativity_score,
            commercial_potential=commercial_potential,
            target_audience_match=target_audience_match,
            complexity_assessment=complexity_assessment,
            estimated_creation_time=estimated_time,
            genre_suggestions=suggestions["genre"],
            style_recommendations=suggestions["style"],
            structural_suggestions=suggestions["structure"],
            potential_challenges=suggestions["challenges"],
            expansion_opportunities=suggestions["opportunities"],
            overall_assessment=self._generate_overall_assessment(inspiration),
            confidence=0.75  # 模拟置信度
        )
    
    async def _perform_enhancement(self, inspiration: InspirationCreate) -> InspirationEnhancement:
        """执行增强（模拟实现）"""
        # 在实际实现中，这里会调用AI服务进行智能增强
        
        enhanced_title = self._generate_enhanced_title(inspiration.title)
        enhanced_description = self._generate_enhanced_description(inspiration.description)
        
        return InspirationEnhancement(
            enhanced_title=enhanced_title,
            enhanced_description=enhanced_description,
            additional_themes=self._suggest_themes(inspiration),
            suggested_genres=self._suggest_additional_genres(inspiration.genre),
            improved_target_chapters=self._suggest_target_chapters(inspiration.target_chapters),
            narrative_style_suggestions=self._suggest_narrative_styles(inspiration),
            conflict_enhancement_ideas=self._suggest_conflict_enhancements(inspiration),
            character_development_seeds=self._suggest_character_seeds(inspiration),
            plot_development_suggestions=self._suggest_plot_developments(inspiration),
            setting_enhancements=self._suggest_setting_enhancements(inspiration),
            thematic_depth_additions=self._suggest_thematic_additions(inspiration)
        )
    
    async def _perform_validation(self, inspiration: InspirationCreate) -> InspirationValidationResult:
        """执行验证"""
        # 验证规则
        validation_rules = self._get_validation_rules()
        passed_rules = []
        failed_rules = []
        errors = []
        warnings = []
        suggestions = []
        
        # 执行验证
        category_scores = {}
        
        # 基础验证
        if len(inspiration.title.strip()) < 2:
            errors.append("标题长度不能少于2个字符")
            failed_rules.append("title_min_length")
        else:
            passed_rules.append("title_min_length")
            category_scores["title"] = min(len(inspiration.title) / 20.0 * 10, 10.0)
        
        if len(inspiration.description) < 10:
            errors.append("描述长度不能少于10个字符")
            failed_rules.append("description_min_length")
        else:
            passed_rules.append("description_min_length")
            category_scores["description"] = min(len(inspiration.description) / 200.0 * 10, 10.0)
        
        # 章节数验证
        if not (1 <= inspiration.target_chapters <= 100):
            errors.append("目标章节数必须在1-100之间")
            failed_rules.append("target_chapters_range")
        else:
            passed_rules.append("target_chapters_range")
            category_scores["target_chapters"] = 10.0
        
        # 题材验证
        if inspiration.genre and len(inspiration.genre) > 5:
            warnings.append("题材过多可能会影响作品一致性")
            failed_rules.append("genre_count")
            category_scores["genre"] = 5.0
        else:
            passed_rules.append("genre_count")
            category_scores["genre"] = 10.0
        
        # 计算总体评分
        overall_score = sum(category_scores.values()) / len(category_scores) if category_scores else 0.0
        
        # 生成建议
        if overall_score < 7.0:
            suggestions.append("考虑改进灵感的整体质量以获得更好的创作体验")
        
        return InspirationValidationResult(
            is_valid=len(errors) == 0,
            score=overall_score,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
            category_scores=category_scores,
            passed_validation_rules=passed_rules,
            failed_validation_rules=failed_rules
        )
    
    # 简化的辅助方法（在实际实现中会更复杂）
    def _calculate_feasibility_score(self, inspiration: InspirationCreate) -> float:
        """计算可行性评分"""
        score = 5.0  # 基础分
        
        # 根据描述长度和复杂度调整
        if len(inspiration.description) >= 100:
            score += 1.5
        
        # 根据目标章节数调整
        if 5 <= inspiration.target_chapters <= 20:
            score += 1.0
        elif inspiration.target_chapters > 50:
            score -= 1.0
        
        # 根据题材调整
        if inspiration.genre:
            score += 0.5
        
        return min(score, 10.0)
    
    def _calculate_creativity_score(self, inspiration: InspirationCreate) -> float:
        """计算创造性评分"""
        score = 6.0  # 基础分
        
        # 关键词检测
        creative_keywords = ["新", "独特", "创新", "突破", "颠覆", "前所未有"]
        for keyword in creative_keywords:
            if keyword in inspiration.description:
                score += 0.5
        
        # 题材组合评估
        if inspiration.genre and len(inspiration.genre) > 1:
            score += 1.0  # 跨题材组合通常更有创造性
        
        return min(score, 10.0)
    
    def _calculate_commercial_potential(self, inspiration: InspirationCreate) -> float:
        """计算商业潜力评分"""
        score = 5.0  # 基础分
        
        # 热门题材评估
        popular_genres = ["科幻", "爱情", "悬疑", "都市", "历史"]
        if any(genre in popular_genres for genre in inspiration.genre or []):
            score += 1.5
        
        # 目标长度评估
        if 10 <= inspiration.target_chapters <= 30:
            score += 1.0  # 适中长度通常更受欢迎
        
        return min(score, 10.0)
    
    def _calculate_target_audience_match(self, inspiration: InspirationCreate) -> float:
        """计算目标受众匹配度"""
        score = 7.0  # 基础分
        
        # 根据题材匹配度调整
        genre_audience_mapping = {
            "科幻": 8.5,
            "爱情": 9.0,
            "悬疑": 8.0,
            "历史": 7.5,
            "都市": 8.5
        }
        
        if inspiration.genre:
            max_match = max([genre_audience_mapping.get(genre, 7.0) for genre in inspiration.genre])
            score = max_match
        
        return min(score, 10.0)
    
    def _assess_complexity(self, inspiration: InspirationCreate) -> str:
        """评估复杂度"""
        complexity_score = 0
        
        # 基于章节数
        if inspiration.target_chapters > 30:
            complexity_score += 2
        elif inspiration.target_chapters > 15:
            complexity_score += 1
        
        # 基于描述长度和复杂度
        if len(inspiration.description) > 500:
            complexity_score += 1
        
        # 基于题材数量
        if inspiration.genre and len(inspiration.genre) > 2:
            complexity_score += 1
        
        if complexity_score >= 3:
            return "complex"
        elif complexity_score >= 2:
            return "medium"
        else:
            return "simple"
    
    def _estimate_creation_time(self, inspiration: InspirationCreate, complexity: str) -> Dict[str, int]:
        """预估创作时间"""
        base_days_per_chapter = {"simple": 1, "medium": 2, "complex": 3}
        days_per_chapter = base_days_per_chapter[complexity]
        
        total_days = inspiration.target_chapters * days_per_chapter
        
        # 添加规划和修改时间
        planning_days = max(7, total_days // 10)
        revision_days = max(7, total_days // 5)
        
        total_days += planning_days + revision_days
        
        return {
            "days": total_days,
            "weeks": (total_days + 6) // 7,
            "months": (total_days + 29) // 30
        }
    
    def _generate_analysis_suggestions(self, inspiration: InspirationCreate) -> Dict[str, List[str]]:
        """生成分析建议"""
        return {
            "genre": self._suggest_additional_genres(inspiration.genre),
            "style": ["详细描写", "快速节奏", "深度思考", "轻松幽默"],
            "structure": ["三幕剧结构", "多线叙事", "章回体", "倒叙手法"],
            "challenges": ["保持一致性", "避免情节漏洞", "角色发展平衡", "节奏控制"],
            "opportunities": ["系列化发展", "多媒体改编", "衍生作品", "粉丝互动"]
        }
    
    def _generate_overall_assessment(self, inspiration: InspirationCreate) -> str:
        """生成总体评估"""
        assessments = [
            f"灵感 '{inspiration.title}' 具有良好的创作潜力。",
            f"目标章节数量 {inspiration.target_chapters} 适中，便于管理。",
            f"题材选择 {inspiration.genre or '未指定'} 有明确的受众群体。",
            "建议在进行正式创作前进一步完善细节设定。"
        ]
        
        return " ".join(assessments)
    
    # 其他简化辅助方法
    def _generate_enhanced_title(self, original_title: str) -> Optional[str]:
        """生成增强标题"""
        enhancements = [
            f"《{original_title}》：新的开始",
            f"《{original_title}》：命运的转折",
            f"《{original_title}》：永恒的传说"
        ]
        return enhancements[hash(original_title) % len(enhancements)]
    
    def _generate_enhanced_description(self, original_description: str) -> Optional[str]:
        """生成增强描述"""
        return f"{original_description} 这是一个充满挑战与机遇的故事，将带领读者进入一个全新的世界。"
    
    def _suggest_themes(self, inspiration: InspirationCreate) -> List[str]:
        """建议主题"""
        return ["成长与蜕变", "爱与牺牲", "正义与邪恶", "命运的抉择", "内心的探索"]
    
    def _suggest_additional_genres(self, existing_genres: Optional[List[str]]) -> List[str]:
        """建议额外题材"""
        return ["文学", "哲理", "社会"]
    
    def _suggest_target_chapters(self, current_target: int) -> Optional[int]:
        """建议目标章节数"""
        if current_target < 5:
            return 8
        elif current_target > 50:
            return 30
        else:
            return None
    
    def _suggest_narrative_styles(self, inspiration: InspirationCreate) -> List[str]:
        """建议叙事风格"""
        return ["第一人称视角", "第三人称全知视角", "多重视角", "意识流"]
    
    def _suggest_conflict_enhancements(self, inspiration: InspirationCreate) -> List[str]:
        """建议冲突增强"""
        return ["内心冲突", "外部对抗", "社会压力", "道德困境"]
    
    def _suggest_character_seeds(self, inspiration: InspirationCreate) -> List[str]:
        """建议角色种子"""
        return ["坚韧不拔的主角", "神秘的导师", "复杂的反派", "忠诚的伙伴"]
    
    def _suggest_plot_developments(self, inspiration: InspirationCreate) -> List[str]:
        """建议情节发展"""
        return ["意外的转折", "隐藏的秘密", "成长的转变", "最终的决战"]
    
    def _suggest_setting_enhancements(self, inspiration: InspirationCreate) -> List[str]:
        """建议设置增强"""
        return ["丰富的世界观", "独特的文化设定", "引人入胜的场景", "细致的环境描写"]
    
    def _suggest_thematic_additions(self, inspiration: InspirationCreate) -> List[str]:
        """建议主题深度补充"""
        return ["人性的探讨", "社会的反思", "哲学的思考", "情感的深度"]
    
    def _get_validation_rules(self) -> List[str]:
        """获取验证规则列表"""
        return [
            "title_min_length",
            "description_min_length", 
            "target_chapters_range",
            "genre_count",
            "style_max_length",
            "theme_max_length"
        ]


class InspirationService:
    """灵感处理核心服务"""
    
    def __init__(
        self, 
        analysis_engine: Optional[InspirationAnalysisEngine] = None,
        config: Optional[InspirationServiceConfig] = None
    ):
        self.analysis_engine = analysis_engine or DefaultInspirationAnalysisEngine(config)
        self.config = config or {}
        self.metrics: InspirationServiceMetrics = {
            "total_inspirations_created": 0,
            "total_inspirations_analyzed": 0,
            "total_inspirations_enhanced": 0,
            "average_analysis_score": 0.0,
            "average_validation_score": 0.0,
            "enhancement_success_rate": 0.0,
            "processing_time_stats": {},
            "quality_improvement_stats": {},
            "user_satisfaction_scores": []
        }
    
    async def create_inspiration(
        self, 
        inspiration_data: InspirationCreate,
        state: Optional[NovelCreationState] = None
    ) -> Dict[str, Any]:
        """创建灵感"""
        logger.info(f"开始创建灵感: {inspiration_data.title}")
        
        start_time = datetime.now()
        
        try:
            # 生成唯一ID
            inspiration_id = str(uuid4())
            now = datetime.now()
            
            # 创建灵感数据库对象
            inspiration_db = InspirationInDB(
                id=UUID(inspiration_id),
                title=inspiration_data.title,
                description=inspiration_data.description,
                target_chapters=inspiration_data.target_chapters,
                genre=inspiration_data.genre or [],
                style=inspiration_data.style,
                theme=inspiration_data.theme,
                created_at=now,
                updated_at=now
            )
            
            result = {
                "success": True,
                "inspiration_id": inspiration_id,
                "inspiration": inspiration_db.dict(),
                "processing_time": 0.0,
                "analysis_result": None,
                "validation_result": None,
                "enhancement_result": None
            }
            
            # 如果需要状态管理
            if state is not None:
                await self._update_state_with_inspiration(state, inspiration_db.dict())
            
            # 执行分析（如果启用）
            if self.config.get("enable_analysis", False):
                analysis_result = await self.analysis_engine.analyze_inspiration(inspiration_data)
                result["analysis_result"] = analysis_result
                
                # 更新指标
                self.metrics["total_inspirations_analyzed"] += 1
                self._update_average_score("analysis", analysis_result["creativity_score"])
            
            # 执行验证（如果启用）
            if self.config.get("enable_validation", False):
                validation_result = await self.analysis_engine.validate_inspiration(inspiration_data)
                result["validation_result"] = validation_result
                
                # 更新指标
                self._update_average_score("validation", validation_result["score"])
            
            # 执行增强（如果启用且通过验证）
            if (self.config.get("enable_enhancement", False) and 
                (not self.config.get("enable_validation", False) or 
                 (result["validation_result"] and result["validation_result"]["is_valid"]))):
                
                enhancement_result = await self.analysis_engine.enhance_inspiration(inspiration_data)
                result["enhancement_result"] = enhancement_result
                
                # 更新指标
                self.metrics["total_inspirations_enhanced"] += 1
            
            # 更新总体指标
            self.metrics["total_inspirations_created"] += 1
            
            processing_time = (datetime.now() - start_time).total_seconds()
            result["processing_time"] = processing_time
            
            # 更新处理时间统计
            self._update_processing_time_stats("create", processing_time)
            
            logger.info(f"灵感创建完成: {inspiration_data.title} - ID: {inspiration_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"创建灵感时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "processing_time": (datetime.now() - start_time).total_seconds()
            }
    
    async def analyze_existing_inspiration(
        self, 
        inspiration: InspirationResponse,
        state: Optional[NovelCreationState] = None
    ) -> Dict[str, Any]:
        """分析现有灵感"""
        logger.info(f"开始分析现有灵感: {inspiration.title}")
        
        try:
            inspiration_data = InspirationCreate(
                title=inspiration.title,
                description=inspiration.description,
                target_chapters=inspiration.target_chapters,
                genre=inspiration.genre,
                style=inspiration.style,
                theme=inspiration.theme
            )
            
            analysis_result = await self.analysis_engine.analyze_inspiration(inspiration_data)
            
            # 更新状态
            if state is not None:
                await self._update_state_with_analysis(state, analysis_result)
            
            # 更新指标
            self.metrics["total_inspirations_analyzed"] += 1
            self._update_average_score("analysis", analysis_result["creativity_score"])
            
            return {
                "success": True,
                "analysis_result": analysis_result,
                "inspiration_id": str(inspiration.id)
            }
            
        except Exception as e:
            logger.error(f"分析现有灵感时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def enhance_existing_inspiration(
        self, 
        inspiration: InspirationResponse,
        enhancement_options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """增强现有灵感"""
        logger.info(f"开始增强现有灵感: {inspiration.title}")
        
        try:
            inspiration_data = InspirationCreate(
                title=inspiration.title,
                description=inspiration.description,
                target_chapters=inspiration.target_chapters,
                genre=inspiration.genre,
                style=inspiration.style,
                theme=inspiration.theme
            )
            
            enhancement_result = await self.analysis_engine.enhance_inspiration(inspiration_data)
            
            # 应用增强选项
            if enhancement_options:
                enhancement_result = self._apply_enhancement_options(enhancement_result, enhancement_options)
            
            # 更新指标
            self.metrics["total_inspirations_enhanced"] += 1
            
            return {
                "success": True,
                "enhancement_result": enhancement_result,
                "inspiration_id": str(inspiration.id)
            }
            
        except Exception as e:
            logger.error(f"增强现有灵感时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def validate_inspiration_quality(
        self, 
        inspiration: Union[InspirationCreate, InspirationResponse]
    ) -> Dict[str, Any]:
        """验证灵感质量"""
        logger.info(f"开始验证灵感质量: {inspiration.title}")
        
        try:
            if isinstance(inspiration, InspirationResponse):
                inspiration_data = InspirationCreate(
                    title=inspiration.title,
                    description=inspiration.description,
                    target_chapters=inspiration.target_chapters,
                    genre=inspiration.genre,
                    style=inspiration.style,
                    theme=inspiration.theme
                )
            else:
                inspiration_data = inspiration
            
            validation_result = await self.analysis_engine.validate_inspiration(inspiration_data)
            
            # 更新指标
            self._update_average_score("validation", validation_result["score"])
            
            return {
                "success": True,
                "validation_result": validation_result,
                "is_valid": validation_result["is_valid"],
                "quality_score": validation_result["score"]
            }
            
        except Exception as e:
            logger.error(f"验证灵感质量时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def batch_analyze_inspirations(
        self, 
        inspirations: List[Union[InspirationCreate, InspirationResponse]]
    ) -> Dict[str, Any]:
        """批量分析灵感"""
        logger.info(f"开始批量分析 {len(inspirations)} 个灵感")
        
        try:
            tasks = []
            for inspiration in inspirations:
                if isinstance(inspiration, InspirationResponse):
                    task = self.analyze_existing_inspiration(inspiration)
                else:
                    # 对于InspirationCreate，先创建临时分析
                    task = asyncio.create_task(
                        self._analyze_inspiration_create(inspiration)
                    )
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            successful_results = []
            failed_results = []
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    failed_results.append({
                        "index": i,
                        "error": str(result),
                        "inspiration_title": inspirations[i].title
                    })
                else:
                    successful_results.append(result)
            
            return {
                "success": True,
                "total_inspirations": len(inspirations),
                "successful_analyses": len(successful_results),
                "failed_analyses": len(failed_results),
                "results": successful_results,
                "failed_results": failed_results
            }
            
        except Exception as e:
            logger.error(f"批量分析灵感时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_inspiration_recommendations(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: Optional[List[InspirationResponse]] = None
    ) -> Dict[str, Any]:
        """获取灵感推荐"""
        logger.info(f"为灵感生成推荐: {current_inspiration.title}")
        
        try:
            recommendations = {
                "genre_expansion": self._recommend_genre_expansion(current_inspiration),
                "style_improvements": self._recommend_style_improvements(current_inspiration),
                "theme_development": self._recommend_theme_development(current_inspiration),
                "structural_suggestions": self._recommend_structural_improvements(current_inspiration),
                "character_focus": self._recommend_character_focus(current_inspiration),
                "plot_enhancements": self._recommend_plot_enhancements(current_inspiration)
            }
            
            # 如果有相似灵感，添加对比建议
            if similar_inspirations:
                recommendations["comparative_analysis"] = self._generate_comparative_analysis(
                    current_inspiration, similar_inspirations
                )
            
            return {
                "success": True,
                "recommendations": recommendations,
                "inspiration_id": str(current_inspiration.id)
            }
            
        except Exception as e:
            logger.error(f"获取灵感推荐时发生错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_service_metrics(self) -> InspirationServiceMetrics:
        """获取服务指标"""
        return self.metrics.copy()
    
    async def reset_metrics(self):
        """重置服务指标"""
        self.metrics = {
            "total_inspirations_created": 0,
            "total_inspirations_analyzed": 0,
            "total_inspirations_enhanced": 0,
            "average_analysis_score": 0.0,
            "average_validation_score": 0.0,
            "enhancement_success_rate": 0.0,
            "processing_time_stats": {},
            "quality_improvement_stats": {},
            "user_satisfaction_scores": []
        }
    
    # 私有辅助方法
    async def _analyze_inspiration_create(self, inspiration: InspirationCreate) -> Dict[str, Any]:
        """分析InspirationCreate对象"""
        analysis_result = await self.analysis_engine.analyze_inspiration(inspiration)
        
        return {
            "success": True,
            "analysis_result": analysis_result,
            "inspiration_title": inspiration.title
        }
    
    async def _update_state_with_inspiration(self, state: NovelCreationState, inspiration_data: Dict[str, Any]):
        """更新状态与灵感数据"""
        context = ReducerContext(
            timestamp=datetime.now(),
            execution_id=str(uuid4()),
            previous_state=state.copy(),
            current_state=state,
            metadata={}
        )
        
        result = NovelCreationReducers.update_inspiration(state, context, inspiration_data)
        
        if not result["success"]:
            logger.error(f"更新状态失败: {result['errors']}")
    
    async def _update_state_with_analysis(self, state: NovelCreationState, analysis_result: InspirationAnalysisResult):
        """更新状态与分析结果"""
        # 添加分析结果到状态
        state["inspiration_analysis"] = analysis_result
        
        # 更新质量评分
        context = ReducerContext(
            timestamp=datetime.now(),
            execution_id=str(uuid4()),
            previous_state=state.copy(),
            current_state=state,
            metadata={}
        )
        
        # 添加创造性质量评分
        NovelCreationReducers.add_quality_score(
            state, context, QualityMetric.CREATIVITY, analysis_result["creativity_score"]
        )
        
        # 添加可行性质量评分
        NovelCreationReducers.add_quality_score(
            state, context, QualityMetric.COHERENCE, analysis_result["feasibility_score"]
        )
    
    def _apply_enhancement_options(self, enhancement_result: InspirationEnhancement, options: Dict[str, Any]) -> InspirationEnhancement:
        """应用增强选项"""
        modified_result = enhancement_result.copy()
        
        if options.get("title_enhancement"):
            modified_result["enhanced_title"] = options["title_enhancement"]
        
        if options.get("description_enhancement"):
            modified_result["enhanced_description"] = options["description_enhancement"]
        
        if options.get("genre_suggestions"):
            modified_result["suggested_genres"] = options["genre_suggestions"]
        
        return modified_result
    
    def _update_average_score(self, score_type: str, new_score: float):
        """更新平均评分"""
        if score_type == "analysis":
            total = self.metrics["total_inspirations_analyzed"]
            current_avg = self.metrics["average_analysis_score"]
        elif score_type == "validation":
            total = self.metrics["total_inspirations_analyzed"]
            current_avg = self.metrics["average_validation_score"]
        else:
            return
        
        if total == 1:
            self.metrics[f"average_{score_type}_score"] = new_score
        else:
            self.metrics[f"average_{score_type}_score"] = (current_avg * (total - 1) + new_score) / total
    
    def _update_processing_time_stats(self, operation: str, processing_time: float):
        """更新处理时间统计"""
        if operation not in self.metrics["processing_time_stats"]:
            self.metrics["processing_time_stats"][operation] = {
                "total_time": 0.0,
                "count": 0,
                "average_time": 0.0,
                "min_time": float('inf'),
                "max_time": 0.0
            }
        
        stats = self.metrics["processing_time_stats"][operation]
        stats["total_time"] += processing_time
        stats["count"] += 1
        stats["average_time"] = stats["total_time"] / stats["count"]
        stats["min_time"] = min(stats["min_time"], processing_time)
        stats["max_time"] = max(stats["max_time"], processing_time)
    
    # 推荐生成的辅助方法
    def _recommend_genre_expansion(self, inspiration: InspirationResponse) -> List[str]:
        """推荐题材扩展"""
        current_genres = set(inspiration.genre or [])
        all_genres = {"科幻", "爱情", "悬疑", "历史", "都市", "奇幻", "军事", "武侠", "职场", "校园"}
        
        recommendations = list(all_genres - current_genres)
        return recommendations[:3]  # 返回前3个推荐
    
    def _recommend_style_improvements(self, inspiration: InspirationResponse) -> List[str]:
        """推荐风格改进"""
        improvements = [
            "增加对话的生动性",
            "加强环境描写的细节",
            "优化节奏控制",
            "增强情感表达",
            "改进叙事视角的一致性"
        ]
        return improvements
    
    def _recommend_theme_development(self, inspiration: InspirationResponse) -> List[str]:
        """推荐主题发展"""
        themes = [
            "探索人性的复杂性",
            "思考现代社会的问题",
            "探讨个人成长的意义",
            "反映时代变革的影响",
            "追寻内心平静的旅程"
        ]
        return themes
    
    def _recommend_structural_improvements(self, inspiration: InspirationResponse) -> List[str]:
        """推荐结构改进"""
        if inspiration.target_chapters <= 10:
            return ["考虑增加关键转折点", "加强章节间的连贯性"]
        elif inspiration.target_chapters <= 30:
            return ["优化故事节奏", "增强情节的层次感"]
        else:
            return ["设置合理的小高潮", "避免内容重复", "保持主线清晰"]
    
    def _recommend_character_focus(self, inspiration: InspirationResponse) -> List[str]:
        """推荐角色焦点"""
        if inspiration.target_chapters <= 15:
            return ["聚焦主要角色的成长", "简化配角数量"]
        else:
            return ["发展完整的角色关系网", "平衡各角色的戏份"]
    
    def _recommend_plot_enhancements(self, inspiration: InspirationResponse) -> List[str]:
        """推荐情节增强"""
        enhancements = [
            "设置悬念和反转",
            "增加内心冲突",
            "强化外部对抗",
            "创造难以预料的转折",
            "建立清晰的因果关系"
        ]
        return enhancements
    
    def _generate_comparative_analysis(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: List[InspirationResponse]
    ) -> Dict[str, Any]:
        """生成对比分析"""
        if not similar_inspirations:
            return {"message": "没有足够的相似灵感进行对比分析"}
        
        analysis = {
            "genre_overlap": self._calculate_genre_overlap(current_inspiration, similar_inspirations),
            "complexity_comparison": self._compare_complexity(current_inspiration, similar_inspirations),
            "unique_elements": self._identify_unique_elements(current_inspiration, similar_inspirations),
            "improvement_opportunities": self._find_improvement_opportunities(current_inspiration, similar_inspirations)
        }
        
        return analysis
    
    def _calculate_genre_overlap(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: List[InspirationResponse]
    ) -> float:
        """计算题材重叠度"""
        current_genres = set(current_inspiration.genre or [])
        if not current_genres:
            return 0.0
        
        total_overlap = 0
        total_comparisons = 0
        
        for similar in similar_inspirations:
            similar_genres = set(similar.genre or [])
            if similar_genres:
                overlap = len(current_genres.intersection(similar_genres))
                total_overlap += overlap / len(current_genres.union(similar_genres))
                total_comparisons += 1
        
        return total_overlap / total_comparisons if total_comparisons > 0 else 0.0
    
    def _compare_complexity(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: List[InspirationResponse]
    ) -> Dict[str, Any]:
        """比较复杂度"""
        current_complexity = current_inspiration.target_chapters
        
        similar_complexities = [s.target_chapters for s in similar_inspirations]
        avg_complexity = sum(similar_complexities) / len(similar_complexities)
        
        return {
            "current_chapters": current_complexity,
            "average_similar_chapters": avg_complexity,
            "complexity_level": "above_average" if current_complexity > avg_complexity else "below_average",
            "percentage_difference": abs(current_complexity - avg_complexity) / avg_complexity * 100
        }
    
    def _identify_unique_elements(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: List[InspirationResponse]
    ) -> List[str]:
        """识别独特元素"""
        current_genres = set(current_inspiration.genre or [])
        
        all_similar_genres = set()
        for similar in similar_inspirations:
            all_similar_genres.update(similar.genre or [])
        
        unique_genres = list(current_genres - all_similar_genres)
        
        return unique_genres or ["描述语言独特", "主题新颖", "结构创新"]
    
    def _find_improvement_opportunities(
        self, 
        current_inspiration: InspirationResponse,
        similar_inspirations: List[InspirationResponse]
    ) -> List[str]:
        """寻找改进机会"""
        opportunities = []
        
        # 检查题材数量
        current_genre_count = len(current_inspiration.genre or [])
        avg_genre_count = sum(len(s.genre or []) for s in similar_inspirations) / len(similar_inspirations)
        
        if current_genre_count < avg_genre_count:
            opportunities.append("考虑增加题材组合以丰富故事维度")
        
        # 检查描述长度
        current_desc_length = len(current_inspiration.description)
        avg_desc_length = sum(len(s.description) for s in similar_inspirations) / len(similar_inspirations)
        
        if current_desc_length < avg_desc_length * 0.8:
            opportunities.append("可以增加描述的详细程度")
        
        return opportunities