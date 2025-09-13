"""Global lines (world/character/relationship) API routes.

新增：
- GET /api/novel/{novel_id}/global-lines/events  服务器发送事件（SSE）实时推送
- POST /api/novel/{novel_id}/global-lines/prompt  提示软修改（AI可选，默认记录为notes）
"""

from fastapi import APIRouter, HTTPException, Path, status
from fastapi.responses import StreamingResponse
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from typing import Optional, List
import asyncio
import json

from models.global_lines import GlobalLinesCreate, GlobalLinesResponse
from services import global_lines_service, outline_service
from realtime import events

router = APIRouter(prefix="/api/novel/{novel_id}/global-lines", tags=["global-lines"])

@router.get("", response_model=GlobalLinesResponse)
async def get_global_lines(novel_id: str = Path(..., description="小说ID")):
    """Get global lines for a novel."""
    return await global_lines_service.get(novel_id)


@router.put("", response_model=GlobalLinesResponse)
async def put_global_lines(
    novel_id: str = Path(..., description="小说ID"),
    payload: GlobalLinesCreate = ...,
):
    """Replace global lines for a novel."""
    updated = await global_lines_service.put(novel_id, payload)
    # 广播更新事件
    await events.publish(novel_id, {"type": "global_lines.update", "data": updated})
    return updated


@router.get("/events")
async def global_lines_events(novel_id: str = Path(..., description="小说ID")):
    """SSE 实时事件流：推送 global_lines.update / chapter.created / ping 等。"""
    async def event_generator():
        q = await events.subscribe(novel_id)
        keep_running = True

        async def keepalive():
            while keep_running:
                # 心跳包（避免代理超时）
                yield "event: ping\ndata: {}\n\n"
                await asyncio.sleep(15)

        try:
            # 首先发送当前状态（方便前端初始化）和候选队列
            try:
                current = await global_lines_service.get(novel_id)
                payload = {"type": "global_lines.update", "data": current}
                yield f"data: {json.dumps(jsonable_encoder(payload), ensure_ascii=False)}\n\n"
                cands = await global_lines_service.list_candidates(novel_id, None)
                payload2 = {"type": "candidates.update", "data": cands}
                yield f"data: {json.dumps(jsonable_encoder(payload2), ensure_ascii=False)}\n\n"
            except Exception:
                pass

            # 同时跑心跳和消费队列
            heartbeat = asyncio.create_task(asyncio.sleep(0))
            while True:
                try:
                    evt = await asyncio.wait_for(q.get(), timeout=14)
                    yield f"data: {json.dumps(jsonable_encoder(evt), ensure_ascii=False)}\n\n"
                except asyncio.TimeoutError:
                    # 超时则发心跳
                    yield "event: ping\ndata: {}\n\n"
        finally:
            keep_running = False
            events.unsubscribe(novel_id, q)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


class _PromptPayload(global_lines_service.PromptPayload):
    pass


@router.post("/prompt", response_model=GlobalLinesResponse)
async def prompt_soft_modify(
    novel_id: str = Path(..., description="小说ID"),
    payload: _PromptPayload = ...,  # 包含 prompt 文本与可选策略
):
    """提示软修改：将用户提示融入全局线（AI可选，默认记录为 notes）。"""
    updated = await global_lines_service.apply_prompt(novel_id, payload)
    await events.publish(novel_id, {"type": "global_lines.update", "data": updated})
    # 同步：即时修改大纲（仅作用于未创作章节），保证后续章节逐步应用更改
    try:
        await outline_service.apply_prompt(
            novel_id,
            outline_service.OutlinePrompt(prompt=payload.prompt, apply_scope="future"),
        )
    except Exception:
        pass
    return updated


@router.get("/candidates")
async def list_candidates(novel_id: str = Path(..., description="小说ID"), typ: str | None = None):
    """获取候选审核队列（pending）。"""
    return await global_lines_service.list_candidates(novel_id, typ)


@router.post("/candidates/{candidate_id}/approve", response_model=GlobalLinesResponse)
async def approve_candidate(
    novel_id: str = Path(..., description="小说ID"), candidate_id: str = Path(...)
):
    updated = await global_lines_service.approve_candidate(novel_id, candidate_id)
    if not updated:
        raise HTTPException(status_code=404, detail="候选不存在或状态已变更")
    await events.publish(novel_id, {"type": "global_lines.update", "data": updated})
    cands = await global_lines_service.list_candidates(novel_id, None)
    await events.publish(novel_id, {"type": "candidates.update", "data": cands})
    return updated


class _RejectPayload(BaseModel):
    reason: str | None = None


@router.post("/candidates/{candidate_id}/reject")
async def reject_candidate(
    novel_id: str = Path(..., description="小说ID"), candidate_id: str = Path(...), payload: _RejectPayload = ...
):
    updated = await global_lines_service.reject_candidate(novel_id, candidate_id, payload.reason)
    if updated is None:
        raise HTTPException(status_code=404, detail="候选不存在或状态已变更")
    await events.publish(novel_id, {"type": "candidates.update", "data": updated})
    return {"ok": True}


class CharacterStatsPatch(BaseModel):
    name: str = Field(..., description="角色名称（按名称匹配）")
    wealth_delta: Optional[int] = Field(default=None)
    power_delta: Optional[int] = Field(default=None)
    intelligence_delta: Optional[int] = Field(default=None)
    set_wealth: Optional[int] = Field(default=None)
    set_power: Optional[int] = Field(default=None)
    set_intelligence: Optional[int] = Field(default=None)
    add_items: Optional[List[str]] = Field(default=None)
    remove_items: Optional[List[str]] = Field(default=None)
    description: Optional[str] = Field(default=None)


@router.patch("/character-stats", response_model=GlobalLinesResponse)
async def patch_character_stats(
    novel_id: str = Path(..., description="小说ID"),
    payload: CharacterStatsPatch = ...,
):
    """调整人物的财富/战斗力/智力与物品（立即生效并广播）。"""
    updated = await global_lines_service.update_character_stats(novel_id, payload.model_dump())
    await events.publish(novel_id, {"type": "global_lines.update", "data": updated})
    return updated
