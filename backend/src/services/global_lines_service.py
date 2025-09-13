"""Global lines service: 世界线/人物线/关系线（接入SQLite/SQLAlchemy）。
增强：
- apply_prompt：提示软修改（AI可选，默认写入 notes）
- update_on_chapter：在章节创作后更新时间线并触发持久化
"""

from __future__ import annotations

from typing import Dict, Any, List

from models.global_lines import GlobalLinesCreate
from database.connection import async_session
from repositories import global_lines_repo, candidate_repo
from services import ai_service


async def default_global_lines() -> Dict:
    return {
        "worldline": {"summary": "", "key_events": [], "settings": [], "timeline": [], "notes": []},
        "characterline": {
            "main_characters": [],
            "supporting_characters": [],
            "character_relationships": [],
            "notes": [],
        },
        "relationshipline": {
            "relationships": [],
            "development_arcs": [],
            "emotional_themes": [],
            "notes": [],
        },
    }


async def get(novel_id: str) -> Dict:
    async with async_session() as session:
        return await global_lines_repo.get_or_default(session, novel_id)


async def put(novel_id: str, payload: GlobalLinesCreate) -> Dict:
    record = {
        "worldline": payload.worldline.model_dump(),
        "characterline": payload.characterline.model_dump(),
        "relationshipline": payload.relationshipline.model_dump(),
    }
    async with async_session() as session:
        return await global_lines_repo.upsert(session, novel_id, record)


async def initialize_with_seeds(novel_id: str, seeds: Dict[str, Any] | None) -> Dict:
    """在灵感创建后立即初始化全局线。
    seeds 格式（可选）：
    {
      "world_summary": str,
      "characters": [ {"name":..., "description":..., "wealth":..., "power":..., "intelligence":..., "items":[...]} ],
      "relationships": [ {"character1":..., "character2":..., "relationship_type":..., "description":...} ]
    }
    """
    base = await default_global_lines()
    world_summary = (seeds or {}).get("world_summary")
    if world_summary:
        base["worldline"]["summary"] = str(world_summary)
    chars = (seeds or {}).get("characters") or []
    if isinstance(chars, list):
        base["characterline"]["main_characters"] = chars
    rels = (seeds or {}).get("relationships") or []
    if isinstance(rels, list):
        base["relationshipline"]["relationships"] = rels

    payload = GlobalLinesCreate(  # type: ignore
        worldline=base["worldline"],
        characterline=base["characterline"],
        relationshipline=base["relationshipline"],
    )
    return await put(novel_id, payload)


# ===== 提示软修改 =====
class PromptPayload(ai_service.GlobalLinesPrompt):
    pass


async def apply_prompt(novel_id: str, payload: PromptPayload) -> Dict:
    """根据提示对全局线做“软修改”。
    - 若 AI 可用：尝试生成结构化 patch 并合并；
    - 否则：将提示追加到 notes 字段。
    """
    current = await get(novel_id)
    patch = await ai_service.apply_global_lines_prompt(current, payload)

    wl = dict(current.get("worldline") or {})
    cl = dict(current.get("characterline") or {})
    rl = dict(current.get("relationshipline") or {})

    if isinstance(patch, dict):
        wl.update(patch.get("worldline") or {})
        cl.update(patch.get("characterline") or {})
        rl.update(patch.get("relationshipline") or {})
    else:
        key = (payload.target or "worldline").lower()
        target_map = {"worldline": wl, "characterline": cl, "relationshipline": rl}
        target = target_map.get(key, wl)
        notes: List[str] = list(target.get("notes") or [])
        notes.append(payload.prompt.strip())
        target["notes"] = notes

    gl = GlobalLinesCreate(
        worldline=wl,  # type: ignore
        characterline=cl,  # type: ignore
        relationshipline=rl,  # type: ignore
    )
    return await put(novel_id, gl)


# ===== 章节带动全局线更新 =====
async def update_on_chapter(novel_id: str, chapter: Dict[str, Any], extraction: Dict[str, Any] | None = None) -> Dict:
    """在章节写入后，更新 worldline.timeline；同时在三条线上记录一条 notes（占位）。"""
    current = await get(novel_id)

    wl = dict(current.get("worldline") or {})
    timeline: List[Dict[str, Any]] = list(wl.get("timeline") or [])
    timeline.append(
        {
            "chapter_number": chapter.get("chapter_number"),
            "title": chapter.get("title"),
            "summary_hint": (chapter.get("content") or "").split("\n")[0][:120],
        }
    )
    wl["timeline"] = timeline
    wl_notes: List[str] = list(wl.get("notes") or [])
    wl_notes.append(f"章节{chapter.get('chapter_number')}完成：{chapter.get('title')}")
    wl["notes"] = wl_notes

    cl = dict(current.get("characterline") or {})
    cl_notes: List[str] = list(cl.get("notes") or [])
    cl_notes.append(f"承接章节{chapter.get('chapter_number')}的人物推进")
    cl["notes"] = cl_notes

    rl = dict(current.get("relationshipline") or {})
    arcs: List[Dict[str, Any]] = list(rl.get("development_arcs") or [])
    arcs.append({"chapter": chapter.get("chapter_number"), "note": "剧情关系推进"})
    rl["development_arcs"] = arcs
    rl_notes: List[str] = list(rl.get("notes") or [])
    rl_notes.append(f"关系线记录：第{chapter.get('chapter_number')}章")
    rl["notes"] = rl_notes

    gl = GlobalLinesCreate(
        worldline=wl,  # type: ignore
        characterline=cl,  # type: ignore
        relationshipline=rl,  # type: ignore
    )
    updated = await put(novel_id, gl)

    # 合并或入队
    try:
        if extraction:
            await queue_extraction_candidates(novel_id, extraction)
        else:
            ext2 = await ai_service.extract_chapter_entities(chapter.get("content") or "")
            if ext2:
                await queue_extraction_candidates(novel_id, ext2)
    except Exception:
        pass
    return await get(novel_id)


async def queue_extraction_candidates(novel_id: str, extraction: Dict[str, Any]) -> Dict:
    current = await get(novel_id)
    cl = dict(current.get("characterline") or {})
    rl = dict(current.get("relationshipline") or {})
    mains = list(cl.get("main_characters") or [])
    sups = list(cl.get("supporting_characters") or [])

    # 自动合并新角色和关系，无需审核
    for ch in extraction.get("characters", []) or []:
        if not isinstance(ch, dict):
            continue
        name = str(ch.get("name") or "").strip()
        if not name:
            continue
        # 直接合并角色，自动添加到全局线
        await _merge_character(novel_id, ch)

    for r in extraction.get("relationships", []) or []:
        if not isinstance(r, dict):
            continue
        a = str(r.get("character1") or "").strip()
        b = str(r.get("character2") or "").strip()
        t = str(r.get("relationship_type") or "").strip()
        if not (a and b and t):
            continue
        # 直接合并关系
        await _merge_relationship(novel_id, r)

    return current


async def approve_candidate(novel_id: str, cid: str) -> Optional[Dict]:
    from database.connection import async_session
    async with async_session() as session:
        cand = await candidate_repo.get_by_id(session, novel_id, cid)
        if not cand or cand["status"] != "pending":
            return None
        payload = cand["payload"]
        if cand["type"] == "character":
            await _merge_character(novel_id, payload)
        elif cand["type"] == "relationship":
            await _merge_relationship(novel_id, payload)
        await candidate_repo.set_status(session, novel_id, cid, "approved", None)
    return await get(novel_id)


async def reject_candidate(novel_id: str, cid: str, reason: Optional[str]) -> Optional[Dict]:
    from database.connection import async_session
    async with async_session() as session:
        cand = await candidate_repo.get_by_id(session, novel_id, cid)
        if not cand or cand["status"] != "pending":
            return None
        await candidate_repo.set_status(session, novel_id, cid, "rejected", reason)
    return await list_candidates(novel_id, None)


async def list_candidates(novel_id: str, typ: Optional[str]) -> List[Dict]:
    from database.connection import async_session
    async with async_session() as session:
        return await candidate_repo.list_pending(session, novel_id, typ)


async def _merge_character(novel_id: str, cand: Dict[str, Any]) -> Dict:
    current = await get(novel_id)
    cl = dict(current.get("characterline") or {})
    mains = list(cl.get("main_characters") or [])
    sups = list(cl.get("supporting_characters") or [])

    name = str(cand.get("name") or "").strip()
    def find(lst):
        for i, c in enumerate(lst):
            if str(c.get("name") or "").strip().lower() == name.lower():
                return i
        return -1
    idx = find(mains)
    target = mains
    if idx < 0:
        idx = find(sups)
        if idx >= 0:
            target = sups
    if idx < 0:
        importance = float(cand.get("importance") or 0)
        target = mains if importance >= 5 else sups
        target.append({
            "name": name,
            "description": cand.get("description") or "",
            "wealth": int(cand.get("wealth") or 0),
            "power": int(cand.get("power") or 0),
            "intelligence": int(cand.get("intelligence") or 0),
            "items": list(cand.get("items") or []),
        })
    else:
        c = dict(target[idx])
        desc = c.get("description") or ""
        extra = str(cand.get("description") or "").strip()
        if extra and extra not in desc:
            c["description"] = (desc + ("\n" if desc else "") + extra)[:800]
        for k in ("wealth", "power", "intelligence"):
            try:
                c[k] = max(int(c.get(k) or 0), int(cand.get(k) or 0))
            except Exception:
                pass
        items = {str(x).strip() for x in (c.get("items") or [])}
        for it in (cand.get("items") or []):
            s = str(it).strip()
            if s:
                items.add(s)
        c["items"] = list(items)
        target[idx] = c

    cl["main_characters"] = mains
    cl["supporting_characters"] = sups
    gl = GlobalLinesCreate(
        worldline=current.get("worldline"),  # type: ignore
        characterline=cl,  # type: ignore
        relationshipline=current.get("relationshipline"),  # type: ignore
    )
    return await put(novel_id, gl)


async def _merge_relationship(novel_id: str, r: Dict[str, Any]) -> Dict:
    current = await get(novel_id)
    rl = dict(current.get("relationshipline") or {})
    rels = list(rl.get("relationships") or [])
    a = str(r.get("character1") or "").strip()
    b = str(r.get("character2") or "").strip()
    t = str(r.get("relationship_type") or "").strip()
    if not (a and b and t):
        return current
    key = (min(a,b), max(a,b), t)
    seen = { (min(str(x.get("character1")), str(x.get("character2"))), max(str(x.get("character1")), str(x.get("character2"))), str(x.get("relationship_type"))) for x in rels }
    if key not in seen:
        rels.append({"character1": a, "character2": b, "relationship_type": t, "description": r.get("description") or ""})
    rl["relationships"] = rels
    gl = GlobalLinesCreate(
        worldline=current.get("worldline"),  # type: ignore
        characterline=current.get("characterline"),  # type: ignore
        relationshipline=rl,  # type: ignore
    )
    return await put(novel_id, gl)


# ===== 角色数值/物品调整 =====
async def update_character_stats(novel_id: str, patch: Dict[str, Any]) -> Dict:
    """调整人物的财富/战力/智力与物品（若角色不存在则创建）。
    patch: {
      name: str,
      wealth_delta?: int, power_delta?: int, intelligence_delta?: int,
      set_wealth?: int, set_power?: int, set_intelligence?: int,
      add_items?: [str], remove_items?: [str], description?: str
    }
    """
    current = await get(novel_id)
    cl = dict(current.get("characterline") or {})
    chars = list(cl.get("main_characters") or [])
    name = str(patch.get("name") or "").strip()
    if not name:
        return current

    def _find_idx() -> int:
        for i, c in enumerate(chars):
            if str(c.get("name") or "").strip().lower() == name.lower():
                return i
        return -1

    idx = _find_idx()
    if idx < 0:
        chars.append({"name": name, "description": patch.get("description") or "", "wealth": 0, "power": 0, "intelligence": 0, "items": []})
        idx = len(chars) - 1

    c = dict(chars[idx])
    # set 优先，其次 delta
    for key, set_key, delta_key in [
        ("wealth", "set_wealth", "wealth_delta"),
        ("power", "set_power", "power_delta"),
        ("intelligence", "set_intelligence", "intelligence_delta"),
    ]:
        if patch.get(set_key) is not None:
            try:
                c[key] = max(0, int(patch.get(set_key)))
            except Exception:
                pass
        elif patch.get(delta_key) is not None:
            try:
                c[key] = max(0, int(c.get(key) or 0) + int(patch.get(delta_key)))
            except Exception:
                pass

    # 描述
    if patch.get("description"):
        c["description"] = str(patch.get("description"))

    # items 处理
    items = list(c.get("items") or [])
    add_items = patch.get("add_items") or []
    rem_items = patch.get("remove_items") or []
    if isinstance(add_items, list):
        for it in add_items:
            s = str(it).strip()
            if s and s not in items:
                items.append(s)
    if isinstance(rem_items, list):
        remset = {str(x).strip() for x in rem_items}
        items = [x for x in items if str(x).strip() not in remset]
    c["items"] = items

    chars[idx] = c
    cl["main_characters"] = chars

    gl = GlobalLinesCreate(
        worldline=current.get("worldline"),  # type: ignore
        characterline=cl,  # type: ignore
        relationshipline=current.get("relationshipline"),  # type: ignore
    )
    return await put(novel_id, gl)
