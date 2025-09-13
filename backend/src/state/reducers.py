"""
创作状态 Reducer 函数实现
处理状态转换、数据合并、质量管理和错误恢复等核心逻辑。
说明：当前项目未集成 LangGraph，本模块为内部状态管理实现。
"""

from typing import Dict, List, Optional, Any, Union, Callable
from typing_extensions import TypedDict
from datetime import datetime
import logging
from functools import wraps
import asyncio
from uuid import uuid4

from .novel_creation import (
    NovelCreationState, 
    CreationStage, 
    TaskStatus, 
    QualityMetric, 
    TaskResult,
    StateValidationResult,
    StateTransition,
    AIServiceConfig
)

# 配置日志
logger = logging.getLogger(__name__)


class ReducerContext(TypedDict):
    """Reducer执行上下文"""
    timestamp: datetime
    execution_id: str
    previous_state: Optional[NovelCreationState]
    current_state: NovelCreationState
    metadata: Dict[str, Any]


class ReducerResult(TypedDict):
    """Reducer执行结果"""
    success: bool
    state: NovelCreationState
    changes: List[Dict[str, Any]]
    errors: List[str]
    warnings: List[str]
    execution_time: float


class ReducerError(Exception):
    """Reducer基础异常"""
    def __init__(self, message: str, error_type: str = "REDUCER_ERROR"):
        self.message = message
        self.error_type = error_type
        super().__init__(message)


class StateValidationError(ReducerError):
    """状态验证错误"""
    def __init__(self, message: str):
        super().__init__(message, "STATE_VALIDATION_ERROR")


class DataConsistencyError(ReducerError):
    """数据一致性错误"""
    def __init__(self, message: str):
        super().__init__(message, "DATA_CONSISTENCY_ERROR")


class WorkflowError(ReducerError):
    """工作流错误"""
    def __init__(self, message: str):
        super().__init__(message, "WORKFLOW_ERROR")


def with_reducer_logging(func_name: str):
    """Reducer日志装饰器"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(state: NovelCreationState, context: ReducerContext, **kwargs) -> ReducerResult:
            start_time = datetime.now()
            logger.info(f"Reducer {func_name} started for novel {state['novel_id']}")
            
            try:
                result = await func(state, context, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                logger.info(
                    f"Reducer {func_name} completed for novel {state['novel_id']} "
                    f"in {execution_time:.3f}s - Success: {result['success']}"
                )
                
                return result
                
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                logger.error(
                    f"Reducer {func_name} failed for novel {state['novel_id']} "
                    f"in {execution_time:.3f}s - Error: {str(e)}"
                )
                raise
        
        @wraps(func)
        def sync_wrapper(state: NovelCreationState, context: ReducerContext, **kwargs) -> ReducerResult:
            start_time = datetime.now()
            logger.info(f"Reducer {func_name} started for novel {state['novel_id']}")
            
            try:
                result = func(state, context, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                logger.info(
                    f"Reducer {func_name} completed for novel {state['novel_id']} "
                    f"in {execution_time:.3f}s - Success: {result['success']}"
                )
                
                return result
                
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                logger.error(
                    f"Reducer {func_name} failed for novel {state['novel_id']} "
                    f"in {execution_time:.3f}s - Error: {str(e)}"
                )
                raise
        
        # 根据函数类型返回适当的包装器
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class NovelCreationReducers:
    """小说创作状态Reducer集合"""
    
    @staticmethod
    @with_reducer_logging("update_inspiration")
    def update_inspiration(
        state: NovelCreationState, 
        context: ReducerContext, 
        inspiration_data: Dict[str, Any]
    ) -> ReducerResult:
        """更新灵感数据"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from ..models.inspiration import InspirationInDB
            
            # 验证灵感数据
            if not inspiration_data.get("title"):
                errors.append("灵感标题不能为空")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 创建或更新灵感数据
            if not state["inspiration_data"]:
                # 新灵感
                new_inspiration = InspirationInDB(**inspiration_data)
                state["inspiration_data"] = new_inspiration.dict()
                changes.append({"type": "create_inspiration", "data": {"title": inspiration_data["title"]}})
                
                # 更新创作阶段
                if state["current_stage"] == CreationStage.IDLE:
                    state["current_stage"] = CreationStage.INSPIRATION_COLLECTING
                    changes.append({
                        "type": "stage_transition", 
                        "from": "idle", 
                        "to": "inspiration_collecting"
                    })
            else:
                # 更新现有灵感
                old_title = state["inspiration_data"]["title"]
                state["inspiration_data"].update(inspiration_data)
                changes.append({
                    "type": "update_inspiration", 
                    "data": {"old_title": old_title, "new_title": inspiration_data.get("title", old_title)}
                })
            
            # 标记脏数据
            state["dirty_flags"]["inspiration"] = True
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"更新灵感数据时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("update_outline")
    def update_outline(
        state: NovelCreationState, 
        context: ReducerContext, 
        outline_data: Dict[str, Any]
    ) -> ReducerResult:
        """更新大纲数据"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from ..models.outline import OutlineInDB, ChapterOutline
            
            # 验证大纲数据
            if not outline_data.get("inspiration_id"):
                errors.append("大纲必须关联到灵感")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 验证与现有灵感的一致性
            if (state["inspiration_data"] and 
                outline_data["inspiration_id"] != str(state["inspiration_data"]["id"])):
                errors.append("大纲的inspiration_id与当前灵感不匹配")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 更新大纲数据
            if not state["outline_data"]:
                # 新大纲
                new_outline = OutlineInDB(**outline_data)
                state["outline_data"] = new_outline.dict()
                changes.append({"type": "create_outline", "data": {"chapters_count": len(outline_data.get("chapters", []))}})
                
                # 更新创作阶段
                state["current_stage"] = CreationStage.OUTLINE_GENERATING
                changes.append({
                    "type": "stage_transition", 
                    "from": state["previous_stage"].value if state["previous_stage"] else "unknown",
                    "to": "outline_generating"
                })
            else:
                # 更新现有大纲
                old_chapters_count = len(state["outline_data"].get("chapters", []))
                state["outline_data"].update(outline_data)
                new_chapters_count = len(outline_data.get("chapters", []))
                changes.append({
                    "type": "update_outline", 
                    "data": {
                        "old_chapters_count": old_chapters_count,
                        "new_chapters_count": new_chapters_count
                    }
                })
            
            # 更新章节大纲列表
            if "chapters" in outline_data:
                state["chapter_outlines"] = [
                    ChapterOutline(**chapter) for chapter in outline_data["chapters"]
                ]
            
            # 标记脏数据
            state["dirty_flags"]["outline"] = True
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"更新大纲数据时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("add_character")
    def add_character(
        state: NovelCreationState, 
        context: ReducerContext, 
        character_data: Dict[str, Any]
    ) -> ReducerResult:
        """添加角色"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from ..models.character import CharacterInDB, CharacterRole
            
            # 验证角色数据
            if not character_data.get("name"):
                errors.append("角色名称不能为空")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 检查角色名称是否已存在
            existing_names = [char["name"] for char in state["characters"]]
            if character_data["name"] in existing_names:
                warnings.append(f"角色名称 '{character_data['name']}' 已存在")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 创建新角色
            new_character = CharacterInDB(**character_data)
            state["characters"].append(new_character.dict())
            
            changes.append({
                "type": "add_character", 
                "data": {
                    "name": character_data["name"],
                    "role": character_data.get("role", "supporting")
                }
            })
            
            # 更新创作阶段
            if state["current_stage"] not in [CreationStage.CHARACTER_DEVELOPMENT, CreationStage.RELATIONSHIP_MAPPING]:
                state["previous_stage"] = state["current_stage"]
                state["current_stage"] = CreationStage.CHARACTER_DEVELOPMENT
                changes.append({
                    "type": "stage_transition", 
                    "from": state["previous_stage"].value,
                    "to": "character_development"
                })
            
            # 标记脏数据
            state["dirty_flags"]["characters"] = True
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"添加角色时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("update_global_lines")
    def update_global_lines(
        state: NovelCreationState, 
        context: ReducerContext, 
        global_lines_data: Dict[str, Any]
    ) -> ReducerResult:
        """更新全局线索"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from ..models.global_lines import GlobalLinesInDB
            
            # 验证全局线索数据
            if "worldline" not in global_lines_data:
                errors.append("全局线索必须包含worldline")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 更新全局线索数据
            state["global_lines"] = global_lines_data
            changes.append({
                "type": "update_global_lines", 
                "data": {
                    "has_characterline": "characterline" in global_lines_data,
                    "has_relationshipline": "relationshipline" in global_lines_data
                }
            })
            
            # 更新创作阶段
            if state["current_stage"] != CreationStage.GLOBAL_LINES_INTEGRATING:
                state["previous_stage"] = state["current_stage"]
                state["current_stage"] = CreationStage.GLOBAL_LINES_INTEGRATING
                changes.append({
                    "type": "stage_transition", 
                    "from": state["previous_stage"].value,
                    "to": "global_lines_integrating"
                })
            
            # 标记脏数据
            state["dirty_flags"]["global_lines"] = True
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"更新全局线索时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("add_chapter")
    def add_chapter(
        state: NovelCreationState, 
        context: ReducerContext, 
        chapter_data: Dict[str, Any]
    ) -> ReducerResult:
        """添加章节"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from ..models.chapter import ChapterInDB
            
            # 验证章节数据
            if not chapter_data.get("title"):
                errors.append("章节标题不能为空")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 创建新章节
            new_chapter = ChapterInDB(**chapter_data)
            state["written_chapters"].append(new_chapter.dict())
            
            changes.append({
                "type": "add_chapter", 
                "data": {
                    "title": chapter_data["title"],
                    "word_count": chapter_data.get("word_count", 0),
                    "chapter_number": chapter_data.get("chapter_number", len(state["written_chapters"]))
                }
            })
            
            # 更新创作阶段
            if state["current_stage"] not in [CreationStage.CHAPTER_WRITING, CreationStage.CHAPTER_EDITING]:
                state["previous_stage"] = state["current_stage"]
                state["current_stage"] = CreationStage.CHAPTER_WRITING
                changes.append({
                    "type": "stage_transition", 
                    "from": state["previous_stage"].value,
                    "to": "chapter_writing"
                })
            
            # 标记脏数据
            state["dirty_flags"]["chapters"] = True
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"添加章节时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("update_task_status")
    def update_task_status(
        state: NovelCreationState, 
        context: ReducerContext, 
        task_id: str,
        status: TaskStatus,
        result_data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> ReducerResult:
        """更新任务状态"""
        changes = []
        errors = []
        warnings = []
        
        try:
            now = datetime.now()
            
            if task_id in state["active_tasks"]:
                # 更新现有任务
                task = state["active_tasks"][task_id]
                old_status = task["status"]
                
                task["status"] = status
                task["updated_at"] = now
                
                if result_data:
                    task["result"] = result_data
                
                if error_message:
                    task["error_message"] = error_message
                    state["metadata"]["error_count"] += 1
                
                changes.append({
                    "type": "update_task_status",
                    "data": {
                        "task_id": task_id,
                        "old_status": old_status.value,
                        "new_status": status.value,
                        "has_error": error_message is not None
                    }
                })
                
                # 如果任务完成或失败，从活跃任务中移除
                if status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
                    completed_task = state["active_tasks"].pop(task_id)
                    state["completed_tasks"].append(completed_task)
                    changes.append({
                        "type": "move_task_to_completed",
                        "data": {"task_id": task_id, "final_status": status.value}
                    })
                    
                    # 如果失败，加入重试队列
                    if status == TaskStatus.FAILED:
                        retry_count = len([t for t in state["completed_tasks"] if t["task_id"] == task_id])
                        if retry_count < 3:  # 最多重试3次
                            state["retry_queue"].append(task_id)
                            changes.append({
                                "type": "add_to_retry_queue",
                                "data": {"task_id": task_id, "retry_attempt": retry_count + 1}
                            })
            
            else:
                # 创建新任务
                new_task: TaskResult = {
                    "task_id": task_id,
                    "status": status,
                    "result_type": "unknown",
                    "data": result_data or {},
                    "error_message": error_message,
                    "execution_time": 0.0,
                    "created_at": now,
                    "updated_at": now
                }
                
                if status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
                    state["active_tasks"][task_id] = new_task
                
                changes.append({
                    "type": "create_task",
                    "data": {"task_id": task_id, "status": status.value}
                })
            
            # 更新元数据
            state["metadata"]["updated_at"] = now
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"更新任务状态时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("add_quality_score")
    def add_quality_score(
        state: NovelCreationState, 
        context: ReducerContext, 
        metric: QualityMetric,
        score: float,
        confidence: float = 1.0,
        feedback: Optional[str] = None,
        suggestions: Optional[List[str]] = None
    ) -> ReducerResult:
        """添加质量评分"""
        changes = []
        errors = []
        warnings = []
        
        try:
            from .novel_creation import QualityScore
            
            # 验证评分数据
            if not (0.0 <= score <= 10.0):
                errors.append("质量评分必须在0.0到10.0之间")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            if not (0.0 <= confidence <= 1.0):
                errors.append("置信度必须在0.0到1.0之间")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 创建质量评分
            quality_score: QualityScore = {
                "metric": metric,
                "score": score,
                "confidence": confidence,
                "feedback": feedback,
                "suggestions": suggestions or []
            }
            
            state["quality_scores"].append(quality_score)
            
            # 检查是否低于阈值
            threshold = state["quality_thresholds"].get(metric, 7.0)
            if score < threshold:
                state["quality_issues"].append({
                    "metric": metric.value,
                    "score": score,
                    "threshold": threshold,
                    "timestamp": datetime.now()
                })
                
                if suggestions:
                    state["improvement_suggestions"].extend(suggestions)
            
            changes.append({
                "type": "add_quality_score",
                "data": {
                    "metric": metric.value,
                    "score": score,
                    "confidence": confidence,
                    "below_threshold": score < threshold
                }
            })
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"添加质量评分时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    @with_reducer_logging("transition_stage")
    def transition_stage(
        state: NovelCreationState, 
        context: ReducerContext, 
        new_stage: CreationStage,
        force: bool = False
    ) -> ReducerResult:
        """转换创作阶段"""
        changes = []
        errors = []
        warnings = []
        
        try:
            current_stage = state["current_stage"]
            
            # 验证阶段转换是否有效
            if not force and not NovelCreationReducers._is_valid_transition(current_stage, new_stage):
                errors.append(f"无效的阶段转换: {current_stage.value} -> {new_stage.value}")
                return ReducerResult(
                    success=False,
                    state=state,
                    changes=changes,
                    errors=errors,
                    warnings=warnings,
                    execution_time=0.0
                )
            
            # 执行阶段转换
            state["previous_stage"] = current_stage
            state["current_stage"] = new_stage
            
            # 记录阶段历史
            transition_record: StateTransition = {
                "from_stage": current_stage,
                "to_stage": new_stage,
                "trigger": context.get("trigger", "manual"),
                "conditions": context.get("conditions", []),
                "data_transformations": context.get("data_transformations", []),
                "timestamp": datetime.now()
            }
            
            state["stage_history"].append(transition_record)
            
            changes.append({
                "type": "stage_transition",
                "data": {
                    "from": current_stage.value,
                    "to": new_stage.value,
                    "trigger": transition_record["trigger"]
                }
            })
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=True,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            errors.append(f"转换创作阶段时发生错误: {str(e)}")
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.0
            )
    
    @staticmethod
    def _is_valid_transition(from_stage: CreationStage, to_stage: CreationStage) -> bool:
        """验证阶段转换是否有效"""
        valid_transitions = {
            CreationStage.IDLE: [
                CreationStage.INSPIRATION_COLLECTING,
            ],
            CreationStage.INSPIRATION_COLLECTING: [
                CreationStage.INSPIRATION_ANALYZING,
                CreationStage.OUTLINE_GENERATING,
            ],
            CreationStage.INSPIRATION_ANALYZING: [
                CreationStage.OUTLINE_GENERATING,
            ],
            CreationStage.OUTLINE_GENERATING: [
                CreationStage.OUTLINE_REFINING,
                CreationStage.WORLD_BUILDING,
                CreationStage.CHARACTER_DEVELOPMENT,
            ],
            CreationStage.OUTLINE_REFINING: [
                CreationStage.WORLD_BUILDING,
                CreationStage.CHARACTER_DEVELOPMENT,
            ],
            CreationStage.WORLD_BUILDING: [
                CreationStage.CHARACTER_DEVELOPMENT,
                CreationStage.CHAPTER_WRITING,
            ],
            CreationStage.CHARACTER_DEVELOPMENT: [
                CreationStage.RELATIONSHIP_MAPPING,
                CreationStage.CHAPTER_WRITING,
            ],
            CreationStage.RELATIONSHIP_MAPPING: [
                CreationStage.CHAPTER_WRITING,
                CreationStage.GLOBAL_LINES_INTEGRATING,
            ],
            CreationStage.CHAPTER_WRITING: [
                CreationStage.CHAPTER_EDITING,
                CreationStage.GLOBAL_LINES_INTEGRATING,
            ],
            CreationStage.CHAPTER_EDITING: [
                CreationStage.GLOBAL_LINES_INTEGRATING,
                CreationStage.REVIEW_AND_REFINE,
            ],
            CreationStage.GLOBAL_LINES_INTEGRATING: [
                CreationStage.REVIEW_AND_REFINE,
                CreationStage.CHAPTER_WRITING,
            ],
            CreationStage.REVIEW_AND_REFINE: [
                CreationStage.COMPLETED,
                CreationStage.OUTLINE_REFINING,
                CreationStage.CHAPTER_WRITING,
            ],
            CreationStage.COMPLETED: [
                CreationStage.CHAPTER_WRITING,  # 可以继续添加章节
            ],
            CreationStage.ERROR: [
                CreationStage.IDLE,
                CreationStage.INSPIRATION_COLLECTING,
            ]
        }
        
        return to_stage in valid_transitions.get(from_stage, [])
    
    @staticmethod
    @with_reducer_logging("handle_error")
    def handle_error(
        state: NovelCreationState, 
        context: ReducerContext, 
        error_message: str,
        error_type: str = "GENERAL_ERROR",
        severity: str = "error",
        recovery_action: Optional[Dict[str, Any]] = None
    ) -> ReducerResult:
        """处理错误"""
        changes = []
        errors = [error_message]  # 返回给调用者的错误
        warnings = []
        
        try:
            # 记录错误日志
            error_record = {
                "error_message": error_message,
                "error_type": error_type,
                "severity": severity,
                "timestamp": datetime.now(),
                "context": context,
                "stage": state["current_stage"].value,
                "novel_id": state["novel_id"]
            }
            
            state["error_log"].append(error_record)
            
            # 更新错误计数
            state["metadata"]["error_count"] += 1
            
            # 如果严重错误，转换为错误阶段
            if severity == "critical":
                original_stage = state["current_stage"]
                state["previous_stage"] = original_stage
                state["current_stage"] = CreationStage.ERROR
                
                changes.append({
                    "type": "error_stage_transition",
                    "data": {
                        "from": original_stage.value,
                        "to": "error",
                        "reason": error_message
                    }
                })
            
            # 执行恢复操作
            if recovery_action:
                state["recovery_actions"].append({
                    "action": recovery_action,
                    "timestamp": datetime.now(),
                    "error_context": error_record
                })
                changes.append({
                    "type": "recovery_action_initiated",
                    "data": {"action_type": recovery_action.get("type", "unknown")}
                })
            
            changes.append({
                "type": "error_logged",
                "data": {
                    "error_type": error_type,
                    "severity": severity,
                    "total_errors": state["metadata"]["error_count"]
                }
            })
            
            # 更新元数据
            state["metadata"]["updated_at"] = datetime.now()
            
            return ReducerResult(
                success=False,  # 错误处理总是返回失败
                state=state,
                changes=changes,
                errors=errors,
                warnings=warnings,
                execution_time=0.001
            )
            
        except Exception as e:
            # 如果错误处理本身出错，记录但不抛出异常
            critical_error = f"错误处理失败: {str(e)} - 原错误: {error_message}"
            logger.critical(critical_error)
            
            return ReducerResult(
                success=False,
                state=state,
                changes=changes,
                errors=[critical_error],
                warnings=warnings,
                execution_time=0.0
            )


# 便捷函数
def create_reducer_context(
    previous_state: Optional[NovelCreationState] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> ReducerContext:
    """创建Reducer上下文"""
    return ReducerContext(
        timestamp=datetime.now(),
        execution_id=str(uuid4()),
        previous_state=previous_state,
        current_state=previous_state or {},  # 这里会在具体调用时被覆盖
        metadata=metadata or {}
    )


def get_reducer_result(
    success: bool,
    state: NovelCreationState,
    changes: Optional[List[Dict[str, Any]]] = None,
    errors: Optional[List[str]] = None,
    warnings: Optional[List[str]] = None,
    execution_time: float = 0.0
) -> ReducerResult:
    """创建Reducer结果"""
    return ReducerResult(
        success=success,
        state=state,
        changes=changes or [],
        errors=errors or [],
        warnings=warnings or [],
        execution_time=execution_time
    )
