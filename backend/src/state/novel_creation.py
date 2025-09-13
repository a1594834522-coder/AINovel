"""
鐘舵€佺鐞嗭細灏忚鍒涗綔鐘舵€佸畾涔?瀹氫箟AI灏忚鍒涗綔杩囩▼涓墍鏈夎妭鐐圭殑鐘舵€佺粨鏋勫拰鏁版嵁娴?"""

from typing import Dict, List, Optional, Any, Union
from typing_extensions import TypedDict, NotRequired
from datetime import datetime
from uuid import UUID
from enum import Enum

from ..models.inspiration import InspirationInDB, InspirationCreate
from ..models.outline import OutlineInDB, OutlineCreate, ChapterOutline
from ..models.chapter import ChapterInDB, ChapterCreate
from ..models.global_lines import GlobalLinesInDB, GlobalLinesCreate
from ..models.world_event import WorldEventInDB, WorldEventCreate
from ..models.character import CharacterInDB, CharacterCreate
from ..models.relationship import RelationshipInDB, RelationshipCreate


class CreationStage(str, Enum):
    """鍒涗綔闃舵鏋氫妇"""
    IDLE = "idle"                           # 绌洪棽鐘舵€?    INSPIRATION_COLLECTING = "inspiration_collecting"  # 鐏垫劅鏀堕泦涓?    INSPIRATION_ANALYZING = "inspiration_analyzing"    # 鐏垫劅鍒嗘瀽涓?    OUTLINE_GENERATING = "outline_generating"          # 澶х翰鐢熸垚涓?    OUTLINE_REFINING = "outline_refining"              # 澶х翰浼樺寲涓?    WORLD_BUILDING = "world_building"                  # 涓栫晫鏋勫缓涓?    CHARACTER_DEVELOPMENT = "character_development"    # 瑙掕壊寮€鍙戜腑
    RELATIONSHIP_MAPPING = "relationship_mapping"      # 鍏崇郴鏄犲皠涓?    CHAPTER_WRITING = "chapter_writing"                # 绔犺妭鍐欎綔涓?    CHAPTER_EDITING = "chapter_editing"                # 绔犺妭缂栬緫涓?    GLOBAL_LINES_INTEGRATING = "global_lines_integrating"  # 鍏ㄥ眬绾跨储鏁村悎涓?    REVIEW_AND_REFINE = "review_and_refine"            # 瀹℃煡鍜屼紭鍖栦腑
    COMPLETED = "completed"                            # 宸插畬鎴?    ERROR = "error"                                    # 閿欒鐘舵€?

class TaskStatus(str, Enum):
    """浠诲姟鐘舵€佹灇涓?""
    PENDING = "pending"           # 绛夊緟涓?    IN_PROGRESS = "in_progress"   # 杩涜涓?    COMPLETED = "completed"       # 宸插畬鎴?    FAILED = "failed"            # 澶辫触
    CANCELLED = "cancelled"      # 宸插彇娑?    RETRYING = "retrying"        # 閲嶈瘯涓?

class QualityMetric(str, Enum):
    """璐ㄩ噺鎸囨爣鏋氫妇"""
    COHERENCE = "coherence"           # 杩炶疮鎬?    CREATIVITY = "creativity"         # 鍒涢€犳€?    CHARACTER_DEPTH = "character_depth"  # 瑙掕壊娣卞害
    PLOT_ENGAGEMENT = "plot_engagement"  # 鎯呰妭鍚稿紩鍔?    WRITING_QUALITY = "writing_quality"  # 鍐欎綔璐ㄩ噺
    PACING = "pacing"               # 鑺傚
    ORIGINALITY = "originality"     # 鍘熷垱鎬?    EMOTIONAL_IMPACT = "emotional_impact"  # 鎯呮劅褰卞搷鍔?

class TaskResult(TypedDict):
    """浠诲姟缁撴灉鍩虹缁撴瀯"""
    task_id: str
    status: TaskStatus
    result_type: str
    data: Optional[Dict[str, Any]]
    error_message: Optional[str]
    execution_time: float
    created_at: datetime
    updated_at: datetime


class QualityScore(TypedDict):
    """璐ㄩ噺璇勫垎缁撴瀯"""
    metric: QualityMetric
    score: float  # 0.0 - 10.0
    confidence: float  # 0.0 - 1.0
    feedback: Optional[str]
    suggestions: List[str]


class AIServiceConfig(TypedDict):
    """AI鏈嶅姟閰嶇疆"""
    provider: str  # "gemini", "openai", etc.
    model: str
    max_tokens: int
    temperature: float
    top_p: float
    top_k: Optional[int]
    timeout: int
    retry_attempts: int


class CreationMetadata(TypedDict):
    """鍒涗綔鍏冩暟鎹?""
    total_tokens_used: int
    total_api_calls: int
    total_execution_time: float
    error_count: int
    retry_count: int
    last_checkpoint_time: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class NovelCreationState(TypedDict):
    """灏忚鍒涗綔涓荤姸鎬?- 鎵€鏈塋angGraph鑺傜偣鐨勬牳蹇冪姸鎬佺粨鏋?""
    
    # === 鍩虹鏍囪瘑淇℃伅 ===
    novel_id: str                            # 灏忚鍞竴鏍囪瘑绗?    session_id: str                          # 浼氳瘽鍞竴鏍囪瘑绗?    user_id: Optional[str]                   # 鐢ㄦ埛ID锛堝彲閫夛級
    
    # === 鍒涙剰杈撳叆灞?===
    inspiration_create: Optional[InspirationCreate]    # 鐏垫劅鍒涘缓璇锋眰鏁版嵁
    inspiration_data: Optional[InspirationInDB]        # 宸插瓨鍌ㄧ殑鐏垫劅鏁版嵁
    inspiration_analysis: Optional[Dict[str, Any]]     # 鐏垫劅鍒嗘瀽缁撴灉
    
    # === 缁撴瀯瑙勫垝灞?===
    outline_create: Optional[OutlineCreate]            # 澶х翰鍒涘缓璇锋眰鏁版嵁
    outline_data: Optional[OutlineInDB]                # 宸插瓨鍌ㄧ殑澶х翰鏁版嵁
    chapter_outlines: List[ChapterOutline]             # 绔犺妭澶х翰鍒楄〃
    
    # === 涓栫晫鏋勫缓灞?===
    world_events: List[WorldEventInDB]                 # 涓栫晫浜嬩欢鍒楄〃
    world_event_queue: List[WorldEventCreate]          # 寰呭鐞嗙殑涓栫晫浜嬩欢闃熷垪
    world_consistency_score: Optional[float]           # 涓栫晫涓€鑷存€ц瘎鍒?    
    # === 瑙掕壊浣撶郴灞?===
    characters: List[CharacterInDB]                    # 瑙掕壊鍒楄〃
    character_queue: List[CharacterCreate]             # 寰呭鐞嗙殑瑙掕壊闃熷垪
    character_relationships: List[RelationshipInDB]   # 瑙掕壊鍏崇郴鍒楄〃
    character_development_plan: Optional[Dict[str, Any]]  # 瑙掕壊鍙戝睍璁″垝
    
    # === 鍐呭鍒涗綔灞?===
    global_lines: Optional[GlobalLinesInDB]           # 鍏ㄥ眬绾跨储鏁版嵁
    chapter_queue: List[ChapterCreate]                 # 寰呭鐞嗙殑绔犺妭闃熷垪
    written_chapters: List[ChapterInDB]                # 宸插畬鎴愮殑绔犺妭鍒楄〃
    current_chapter_draft: Optional[Dict[str, Any]]    # 褰撳墠绔犺妭鑽夌
    
    # === 娴佺▼鎺у埗 ===
    current_stage: CreationStage                       # 褰撳墠鍒涗綔闃舵
    previous_stage: Optional[CreationStage]            # 涓婁竴闃舵
    next_stage: Optional[CreationStage]                # 涓嬩竴闃舵
    stage_history: List[Dict[str, Any]]               # 闃舵鍘嗗彶璁板綍
    
    # === 浠诲姟绠＄悊 ===
    active_tasks: Dict[str, TaskResult]               # 娲昏穬浠诲姟瀛楀吀
    completed_tasks: List[TaskResult]                 # 宸插畬鎴愪换鍔″垪琛?    task_dependencies: Dict[str, List[str]]           # 浠诲姟渚濊禆鍏崇郴
    retry_queue: List[str]                            # 閲嶈瘯浠诲姟闃熷垪
    
    # === 璐ㄩ噺绠＄悊 ===
    quality_scores: List[QualityScore]                # 璐ㄩ噺璇勫垎鍒楄〃
    quality_thresholds: Dict[QualityMetric, float]     # 璐ㄩ噺闃堝€奸厤缃?    quality_issues: List[Dict[str, Any]]              # 璐ㄩ噺闂鍒楄〃
    improvement_suggestions: List[str]                # 鏀硅繘寤鸿鍒楄〃
    
    # === AI鏈嶅姟閰嶇疆 ===
    ai_config: AIServiceConfig                        # AI鏈嶅姟閰嶇疆
    model_performance: Dict[str, Dict[str, float]]    # 妯″瀷鎬ц兘缁熻
    
    # === 閿欒澶勭悊 ===
    error_log: List[Dict[str, Any]]                   # 閿欒鏃ュ織
    recovery_actions: List[Dict[str, Any]]            # 鎭㈠鎿嶄綔璁板綍
    fallback_strategies: Dict[str, Any]               # 鍚庡绛栫暐閰嶇疆
    
    # === 鎸佷箙鍖栧拰妫€鏌ョ偣 ===
    checkpoint_data: Optional[Dict[str, Any]]         # 妫€鏌ョ偣鏁版嵁
    dirty_flags: Dict[str, bool]                      # 鑴忔爣璁帮紙鐢ㄤ簬浼樺寲鎸佷箙鍖栵級
    persistence_config: Dict[str, Any]                # 鎸佷箙鍖栭厤缃?    
    # === 鍏冩暟鎹拰鐩戞帶 ===
    metadata: CreationMetadata                        # 鍒涗綔鍏冩暟鎹?    performance_metrics: Dict[str, float]             # 鎬ц兘鎸囨爣
    user_preferences: Optional[Dict[str, Any]]        # 鐢ㄦ埛鍋忓ソ璁剧疆
    
    # === 鍗忎綔鍔熻兘 ===
    collaboration_mode: bool                          # 鍗忎綔妯″紡鏍囧織
    collaborators: List[Dict[str, Any]]              # 鍗忎綔鑰呭垪琛?    user_modifications: List[Dict[str, Any]]         # 鐢ㄦ埛淇敼璁板綍
    
    # === 杈撳嚭閰嶇疆 ===
    output_format: Dict[str, Any]                     # 杈撳嚭鏍煎紡閰嶇疆
    export_settings: Dict[str, Any]                  # 瀵煎嚭璁剧疆
    publication_targets: List[str]                   # 鍙戝竷鐩爣鍒楄〃


class StateTransition(TypedDict):
    """鐘舵€佽浆鎹㈢粨鏋?""
    from_stage: CreationStage
    to_stage: CreationStage
    trigger: str
    conditions: List[Dict[str, Any]]
    data_transformations: List[Dict[str, Any]]
    timestamp: datetime


class StateValidationResult(TypedDict):
    """鐘舵€侀獙璇佺粨鏋?""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    suggestions: List[str]
    severity: str  # "info", "warning", "error", "critical"


class StateSnapshot(TypedDict):
    """鐘舵€佸揩鐓х粨鏋?""
    state_id: str
    novel_id: str
    timestamp: datetime
    stage: CreationStage
    summary: Dict[str, Any]
    key_metrics: Dict[str, float]
    size_bytes: int


class StateFilter(TypedDict):
    """鐘舵€佽繃婊ゆ潯浠?""
    novel_id: Optional[str]
    user_id: Optional[str]
    stage: Optional[CreationStage]
    date_range: Optional[Dict[str, datetime]]
    quality_threshold: Optional[float]
    has_errors: Optional[bool]


class StateMachineConfig(TypedDict):
    """鐘舵€佹満閰嶇疆"""
    max_active_tasks: int                     # 鏈€澶ф椿璺冧换鍔℃暟
    task_timeout_seconds: int                 # 浠诲姟瓒呮椂鏃堕棿
    max_retry_attempts: int                   # 鏈€澶ч噸璇曟鏁?    checkpoint_interval_seconds: int          # 妫€鏌ョ偣闂撮殧
    quality_check_interval: int               # 璐ㄩ噺妫€鏌ラ棿闅?    auto_recovery_enabled: bool               # 鑷姩鎭㈠寮€鍏?    parallel_processing_enabled: bool          # 骞惰澶勭悊寮€鍏?    logging_level: str                        # 鏃ュ織绾у埆


class StateMigration(TypedDict):
    """鐘舵€佽縼绉荤粨鏋?""
    migration_id: str
    from_version: str
    to_version: str
    migration_script: str
    rollback_script: str
    dependencies: List[str]
    created_at: datetime


# === 杈呭姪绫诲瀷鍜屽父閲?===

class StateConstants:
    """鐘舵€佺浉鍏冲父閲?""
    DEFAULT_QUALITY_THRESHOLDS = {
        QualityMetric.COHERENCE: 7.0,
        QualityMetric.CREATIVITY: 6.5,
        QualityMetric.CHARACTER_DEPTH: 7.0,
        QualityMetric.PLOT_ENGAGEMENT: 7.5,
        QualityMetric.WRITING_QUALITY: 7.0,
        QualityMetric.PACING: 6.5,
        QualityMetric.ORIGINALITY: 7.0,
        QualityMetric.EMOTIONAL_IMPACT: 7.0
    }
    
    DEFAULT_AI_CONFIG = {
        "provider": "gemini",
        "model": "gemini-pro",
        "max_tokens": 2048,
        "temperature": 0.7,
        "top_p": 0.9,
        "top_k": 40,
        "timeout": 30,
        "retry_attempts": 3
    }
    
    DEFAULT_STATE_MACHINE_CONFIG = {
        "max_active_tasks": 5,
        "task_timeout_seconds": 300,
        "max_retry_attempts": 3,
        "checkpoint_interval_seconds": 60,
        "quality_check_interval": 10,
        "auto_recovery_enabled": True,
        "parallel_processing_enabled": True,
        "logging_level": "INFO"
    }


class StateUtilities:
    """鐘舵€佸伐鍏风被"""
    
    @staticmethod
    def create_initial_state(novel_id: str, user_id: Optional[str] = None) -> NovelCreationState:
        """鍒涘缓鍒濆鐘舵€?""
        now = datetime.now()
        
        return NovelCreationState(
            # 鍩虹鏍囪瘑
            novel_id=novel_id,
            session_id=f"session_{novel_id}_{int(now.timestamp())}",
            user_id=user_id,
            
            # 鍒涙剰杈撳叆灞?            inspiration_create=None,
            inspiration_data=None,
            inspiration_analysis=None,
            
            # 缁撴瀯瑙勫垝灞?            outline_create=None,
            outline_data=None,
            chapter_outlines=[],
            
            # 涓栫晫鏋勫缓灞?            world_events=[],
            world_event_queue=[],
            world_consistency_score=None,
            
            # 瑙掕壊浣撶郴灞?            characters=[],
            character_queue=[],
            character_relationships=[],
            character_development_plan=None,
            
            # 鍐呭鍒涗綔灞?            global_lines=None,
            chapter_queue=[],
            written_chapters=[],
            current_chapter_draft=None,
            
            # 娴佺▼鎺у埗
            current_stage=CreationStage.IDLE,
            previous_stage=None,
            next_stage=None,
            stage_history=[],
            
            # 浠诲姟绠＄悊
            active_tasks={},
            completed_tasks=[],
            task_dependencies={},
            retry_queue=[],
            
            # 璐ㄩ噺绠＄悊
            quality_scores=[],
            quality_thresholds=StateConstants.DEFAULT_QUALITY_THRESHOLDS.copy(),
            quality_issues=[],
            improvement_suggestions=[],
            
            # AI鏈嶅姟閰嶇疆
            ai_config=StateConstants.DEFAULT_AI_CONFIG,  # type: ignore
            model_performance={},
            
            # 閿欒澶勭悊
            error_log=[],
            recovery_actions=[],
            fallback_strategies={},
            
            # 鎸佷箙鍖栧拰妫€鏌ョ偣
            checkpoint_data=None,
            dirty_flags={},
            persistence_config={},
            
            # 鍏冩暟鎹拰鐩戞帶
            metadata=CreationMetadata(
                total_tokens_used=0,
                total_api_calls=0,
                total_execution_time=0.0,
                error_count=0,
                retry_count=0,
                last_checkpoint_time=None,
                created_at=now,
                updated_at=now
            ),
            performance_metrics={},
            user_preferences=None,
            
            # 鍗忎綔鍔熻兘
            collaboration_mode=False,
            collaborators=[],
            user_modifications=[],
            
            # 杈撳嚭閰嶇疆
            output_format={},
            export_settings={},
            publication_targets=[]
        )
    
    @staticmethod
    def validate_state(state: NovelCreationState) -> StateValidationResult:
        """楠岃瘉鐘舵€佸畬鏁存€?""
        errors: List[str] = []
        warnings: List[str] = []
        suggestions: List[str] = []
        
        # 鍩虹楠岃瘉
        if not state.novel_id:
            errors.append("novel_id 涓嶈兘涓虹┖")
        
        if not state.session_id:
            errors.append("session_id 涓嶈兘涓虹┖")
        
        # 闃舵涓€鑷存€ч獙璇?        if state.current_stage == CreationStage.COMPLETED:
            if not state.written_chapters:
                warnings.append("鐘舵€佷负宸插畬鎴愪絾娌℃湁浠讳綍绔犺妭")
            
            if not state.inspiration_data:
                warnings.append("鐘舵€佷负宸插畬鎴愪絾娌℃湁鐏垫劅鏁版嵁")
        
        # 鏁版嵁涓€鑷存€ч獙璇?        if state.inspiration_data and state.outline_data:
            if state.outline_data.inspiration_id != str(state.inspiration_data.id):
                errors.append("澶х翰鐨刬nspiration_id涓庣伒鎰熸暟鎹笉鍖归厤")
        
        # 璐ㄩ噺楠岃瘉
        if state.quality_scores:
            low_scores = [qs for qs in state.quality_scores if qs.score < 5.0]
            if low_scores:
                warnings.append(f"鍙戠幇 {len(low_scores)} 涓綆璐ㄩ噺璇勫垎")
                suggestions.append("鑰冭檻鏀硅繘浣庤川閲忚瘎鍒嗙殑鍐呭")
        
        severity = "critical" if errors else "warning" if warnings else "info"
        
        return StateValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
            severity=severity
        )
    
    @staticmethod
    def create_state_snapshot(state: NovelCreationState) -> StateSnapshot:
        """鍒涘缓鐘舵€佸揩鐓?""
        import json
        
        return StateSnapshot(
            state_id=f"snapshot_{state.novel_id}_{int(datetime.now().timestamp())}",
            novel_id=state.novel_id,
            timestamp=datetime.now(),
            stage=state.current_stage,
            summary={
                "total_chapters": len(state.written_chapters),
                "total_characters": len(state.characters),
                "total_events": len(state.world_events),
                "current_stage": state.current_stage.value,
                "quality_avg": sum(qs.score for qs in state.quality_scores) / len(state.quality_scores) if state.quality_scores else 0.0
            },
            key_metrics=state.performance_metrics,
            size_bytes=len(json.dumps(state, default=str).encode('utf-8'))
        )


def get_empty_novel_creation_state() -> NovelCreationState:
    """鑾峰彇绌虹殑灏忚鍒涗綔鐘舵€?(鐢ㄤ簬绫诲瀷妫€鏌?"""
    # 杩欎釜鍑芥暟浠呯敤浜庣被鍨嬫鏌ュ拰IDE鎻愮ず
    raise NotImplementedError("浣跨敤 StateUtilities.create_initial_state() 鍒涘缓鐘舵€?)

