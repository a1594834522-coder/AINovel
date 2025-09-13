"""AI integration service (Gemini with safe fallback).

原则：
- 每章尽量一次模型调用完成『写作+抽取』，减少频繁调用；
- 上下文统一：临近大纲±2、上一章全文、人物简表、（可选）记忆摘要；
"""

from __future__ import annotations

import os
import asyncio
from typing import Dict, List, Optional, Any
import json
import re
from pydantic import BaseModel, Field, ValidationError

from optimization import token_usage


_PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]


def _ai_enabled() -> bool:
    if os.environ.get("DISABLE_GEMINI") == "1":
        return False
    return bool(os.environ.get("GEMINI_API_KEY"))


# ================== 大纲生成 ==================

async def generate_outline(inspiration_text: str, total_chapters: int) -> List[Dict]:
    if not _ai_enabled():
        return _stub_outline(inspiration_text, total_chapters)
    text = ""  # 初始化变量，避免作用域问题
    try:
        # 始终只生成10章左右的大纲，但传递总章数作为上下文
        outline_chapters = min(10, total_chapters)  # 最多生成10章
        text = await _gemini_generate_outline_text(inspiration_text, outline_chapters, total_chapters)
        parsed = _parse_outline_json(text, expected_chapters=outline_chapters)
        if not parsed:
            return _stub_outline(inspiration_text, outline_chapters)
        token_usage.record_usage("gemini-outline", prompt_text=inspiration_text, completion_text=text)
        return parsed
    except Exception as e:
        # 添加错误日志以便调试
        print(f"大纲生成错误: {e}")
        print(f"AI返回文本: {text}")
        return _stub_outline(inspiration_text, min(10, total_chapters))


def _stub_outline(inspiration_text: str, chapters: int) -> List[Dict]:
    return [
        {
            "chapter_number": i,
            "title": f"第{i}章 标题",
            "summary": f"第{i}章的概要描述",
            "key_events": [f"关键事件{i}-1", f"关键事件{i}-2"],
        }
        for i in range(1, chapters + 1)
    ]


async def _gemini_generate_outline_text(inspiration_text: str, outline_chapters: int, total_chapters: int) -> str:
    model = _get_gemini_model()
    if model is None:
        return ""
    schema_hint = {
        "type": "object",
        "properties": {
            "chapters": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "chapter_number": {"type": "integer"},
                        "title": {"type": "string"},
                        "summary": {"type": "string"},
                        "key_events": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["chapter_number", "title", "summary"],
                },
            }
        },
        "required": ["chapters"],
    }
    prompt = (
        "你是小说策划编辑。请依据灵感生成结构化大纲，合理控制故事发展节奏。\n"
        f"灵感：{inspiration_text}\n"
        f"小说总章数：{total_chapters}章\n"
        f"本次生成：{outline_chapters}章大纲（前期章节）\n\n"
        "重要要求：\n"
        f"- 这是一个总共{total_chapters}章的长篇小说，要合理控制节奏，避免前期发展过快\n"
        f"- 本次只生成前{outline_chapters}章，但要有整体规划感\n"
        "- 主要用于世界观建立、人物铺垫、核心矛盾引入\n"
        "- 不要在初期章节就出现高潮剧情，要为后续发展留足空间\n"
        "输出严格 JSON，不要额外文本或代码块。Schema 如下：\n"
        f"{json.dumps(schema_hint, ensure_ascii=False)}\n"
        "示例：{\"chapters\":[{\"chapter_number\":1,\"title\":\"...\",\"summary\":\"...\",\"key_events\":[\"...\"]]}"
    )
    
    # 添加重试机制处理超时
    max_retries = 2
    for attempt in range(max_retries):
        try:
            # 设置超时时间
            resp = await asyncio.wait_for(
                asyncio.to_thread(model.generate_content, prompt),
                timeout=30.0  # 30秒超时
            )
            return getattr(resp, "text", "") or ""
        except asyncio.TimeoutError:
            print(f"AI API超时，第{attempt + 1}次重试...")
            if attempt == max_retries - 1:
                print("AI API重试失败，返回空结果")
                return ""
            continue
        except Exception as e:
            print(f"AI API调用失败: {e}")
            if attempt == max_retries - 1:
                return ""
            continue
    
    return ""


# ================== 章节生成 ==================

async def generate_chapter(context: Dict) -> str:
    if not _ai_enabled():
        return _stub_chapter(context)
    try:
        text = await _gemini_generate_chapter_text(context)
        token_usage.record_usage("gemini-chapter", prompt_text=str(context), completion_text=text)
        return text or _stub_chapter(context)
    except Exception:
        return _stub_chapter(context)


async def generate_chapter_and_extract(context: Dict) -> Dict[str, Any]:
    """单次调用完成『写作+抽取』，减少调用次数。"""
    if not _ai_enabled():
        text = _stub_chapter(context)
        extraction = _stub_extract(context, text)
        return {"text": text, "extraction": extraction}
    try:
        model = _get_gemini_model()
        if model is None:
            text = _stub_chapter(context)
            extraction = _stub_extract(context, text)
            return {"text": text, "extraction": extraction}

        num = context.get("chapter_number", 1)
        style = context.get("writing_style", "detailed")
        include_gl = bool(context.get("include_global_lines", True))
        oc = context.get("outline_chapter") or {}
        gl = context.get("global_lines") or {}
        near = context.get("near_outline") or []
        prev_content = context.get("prev_content") or ""

        title = oc.get("title") or f"第{num}章 标题"
        summary = oc.get("summary") or ""
        key_events = oc.get("key_events") or []
        world_summary = (gl.get("worldline") or {}).get("summary") or ""
        world_events = (gl.get("worldline") or {}).get("key_events") or []
        char_main = ((gl.get("characterline") or {}).get("main_characters") or [])
        char_brief = []
        for c in char_main[:6]:
            if isinstance(c, dict):
                name = c.get("name") or ""
                char_brief.append(
                    f"{name}｜战力{int(c.get('power') or 0)} 智力{int(c.get('intelligence') or 0)} 财富{int(c.get('wealth') or 0)}"
                )
        notes = []
        for k in ("worldline", "characterline", "relationshipline"):
            n = (gl.get(k) or {}).get("notes") or []
            if isinstance(n, list):
                notes.extend(n)
        notes_text = "；".join(notes[:5])

        outline_block = (
            f"[当前章节大纲]\n标题：{title}\n概要：{summary}\n关键事件：" + ("；".join(key_events[:6]) or "无")
        )
        near_block = "\n".join([
            f"第{int(x.get('chapter_number') or 0)}章：{x.get('title','')}｜{(x.get('summary','') or '')[:60]}"
            for x in near
            if isinstance(x, dict)
        ])
        gl_block = (
            f"[全局线] 世界线概要：{world_summary}\n世界关键事件：" + ("；".join(world_events[:6]) or "无") +
            (f"\n主要角色：{ '；'.join(char_brief) }" if char_brief else "") +
            (f"\n编辑备注：{notes_text}" if notes_text else "")
        )

        mem_list = context.get("memory_summaries") or []
        mem_text = "\n\n".join([str(m.get("summary_text") or "")[:800] for m in mem_list])

        schema = {
            "type": "object",
            "properties": {"characters": {"type": "array"}, "relationships": {"type": "array"}},
            "required": ["characters", "relationships"],
        }

        parts: List[str] = []
        parts.append("你是一名专业小说写作者。请严格依据大纲与上下文，写出该章节的中文正文。\n")
        parts.append(
            f"目标章节：第{num}章；写作风格：{style}；" + ("请结合全局线元素（世界/人物/关系）" if include_gl else "无需强制结合全局线") + "。\n"
        )
        parts.append(f"{outline_block}\n[临近章节概览]（覆盖当前±2章）\n{near_block}\n")
        parts.append(f"[上一章摘要]（若有）：\n{(prev_content or '')[:1200]}\n")
        if mem_text:
            parts.append(f"[故事记忆摘要]（保留长期连贯性）：\n{mem_text}\n")
        if include_gl:
            parts.append(f"{gl_block}\n")
        parts.append(
            "写作要求：\n- 语言自然流畅，段落清晰；\n- 必须覆盖大纲的关键事件（允许合理扩展）；\n- 字数约1200-2000字；\n- 禁止输出任何 JSON、解释或代码块标记；只输出正文。\n\n"
        )
        parts.append("现在请在一次输出中完成两部分：先输出正文，然后输出抽取JSON：\n")
        parts.append("<CHAPTER>正文……</CHAPTER>\n<EXTRACTION>")
        parts.append(json.dumps(schema, ensure_ascii=False))
        parts.append("</EXTRACTION>\n")
        prompt = "".join(parts)

        resp = await asyncio.to_thread(model.generate_content, prompt)
        raw = getattr(resp, "text", "") or ""
        text, extraction = _parse_combined_output(raw)
        if not text:
            text = _stub_chapter(context)
        if not extraction:
            extraction = await extract_chapter_entities(text) or _stub_extract(context, text)
        token_usage.record_usage("gemini-chapter+extract", prompt_text=str(context)[:2000], completion_text=raw[:2000])
        return {"text": text, "extraction": extraction}
    except Exception:
        text = _stub_chapter(context)
        extraction = _stub_extract(context, text)
        return {"text": text, "extraction": extraction}


async def _gemini_generate_chapter_text(context: Dict) -> str:
    model = _get_gemini_model()
    if model is None:
        return ""
    return (await generate_chapter_and_extract(context)).get("text") or ""


def _stub_chapter(context: Dict) -> str:
    num = context.get("chapter_number", 1)
    oc = context.get("outline_chapter") or {}
    title = oc.get("title") or f"第{num}章 标题"
    summary = oc.get("summary") or f"第{num}章的概要描述"
    key_events = oc.get("key_events") or []
    parts = [
        f"【标题】{title}",
        f"【大纲摘要】{summary}",
        f"【关键事件】" + "；".join(key_events[:4]),
        "",
        "正文：这是一段基于大纲和人物信息生成的占位内容（无 AI 时）。",
    ]
    return "\n".join(parts)[:1400]


# ================== 抽取与摘要 ==================

async def extract_chapter_entities(content: str) -> Optional[Dict[str, Any]]:
    if not content or not _ai_enabled():
        return None
    try:
        model = _get_gemini_model()
        if model is None:
            return None
        schema = {
            "type": "object",
            "properties": {
                "characters": {"type": "array"},
                "relationships": {"type": "array"}
            },
            "required": []
        }
        prompt = (
            "请从以下章节正文中抽取‘重要人物’与‘人物关系’，仅输出 JSON：\n"
            f"schema：{json.dumps(schema, ensure_ascii=False)}\n\n"
            f"正文：\n{content}\n"
        )
        resp = await asyncio.to_thread(model.generate_content, prompt)
        text = getattr(resp, "text", "") or ""
        try:
            data = json.loads(text)
        except Exception:
            raw = _extract_json_text(text)
            data = json.loads(raw) if raw else None
        if isinstance(data, dict):
            data.setdefault("characters", [])
            data.setdefault("relationships", [])
            return data
        return None
    except Exception:
        return None


def _parse_combined_output(raw: str) -> (str, Optional[Dict[str, Any]]):
    try:
        m1 = re.search(r"<CHAPTER>([\s\S]*?)</CHAPTER>", raw, re.IGNORECASE)
        m2 = re.search(r"<EXTRACTION>([\s\S]*?)</EXTRACTION>", raw, re.IGNORECASE)
        chapter = m1.group(1).strip() if m1 else raw.strip()
        extraction = None
        if m2:
            s = m2.group(1).strip()
            try:
                extraction = json.loads(s)
            except Exception:
                j = _extract_json_text(s)
                extraction = json.loads(j) if j else None
        return chapter, extraction
    except Exception:
        return raw, None


def _extract_json_text(raw: str) -> Optional[str]:
    if not raw:
        return None
    raw = raw.strip()
    if raw.startswith("{") and raw.endswith("}"):
        return raw
    m = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", raw, re.IGNORECASE)
    if m:
        return m.group(1)
    l = raw.find("{")
    r = raw.rfind("}")
    if 0 <= l < r:
        return raw[l : r + 1]
    return None


def _stub_extract(context: Dict, text: str) -> Dict[str, Any]:
    gl = context.get("global_lines") or {}
    mains = ((gl.get("characterline") or {}).get("main_characters") or [])
    name = None
    if mains:
        name = (mains[0] or {}).get("name")
    if not name:
        name = "主角"
    return {"characters": [{"name": name, "description": "经历本章后心态与经验有所增长", "wealth": 1, "power": 1, "intelligence": 1, "items": []}], "relationships": []}


# ================== 软修改（全局线补丁） ==================

class GlobalLinesPrompt(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=2000)
    target: Optional[str] = Field(default="worldline")  # worldline|characterline|relationshipline


async def apply_global_lines_prompt(current: Dict, payload: GlobalLinesPrompt) -> Optional[Dict[str, Any]]:
    if not _ai_enabled():
        return None
    try:
        model = _get_gemini_model()
        if model is None:
            return None
        schema = {
            "type": "object",
            "properties": {
                "worldline": {"type": "object"},
                "characterline": {"type": "object"},
                "relationshipline": {"type": "object"}
            }
        }
        instruction = (
            "你是编辑助手，请将以下提示转为对小说全局线(世界线/人物线/关系线)的结构化补丁。\n"
            "仅输出 JSON，不要额外文本；允许包含 worldline/characterline/relationshipline 中的任意字段。\n"
            f"提示：{payload.prompt}\n目标：{payload.target or 'worldline'}\n"
            f"schema：{json.dumps(schema, ensure_ascii=False)}\n"
        )
        resp = await asyncio.to_thread(model.generate_content, instruction)
        text = getattr(resp, "text", "") or ""
        try:
            data = json.loads(text)
        except Exception:
            j = _extract_json_text(text)
            data = json.loads(j) if j else None
        if isinstance(data, dict):
            patch = {k: v for k, v in data.items() if k in {"worldline", "characterline", "relationshipline"} and isinstance(v, dict)}
            return patch or None
        return None
    except Exception:
        return None


async def summarize_memory(novel_id: str, recent_chapters: List[Dict], near_outline: List[Dict], characters: List[Dict]) -> Dict[str, Any]:
    try:
        if not _ai_enabled():
            text = "最近剧情：" + "；".join([f"第{c.get('chapter_number')}章" for c in recent_chapters])
            return {"story_summary": text, "open_threads": [], "character_shifts": [], "style_notes": ["中文叙述；每章小钩子；节奏舒缓"], "text": text}
        model = _get_gemini_model()
        if model is None:
            raise RuntimeError("no model")
        rc = "\n\n".join([f"第{c.get('chapter_number')}章《{c.get('title','')}》：{(c.get('content') or '')[:600]}" for c in recent_chapters])
        ol = "\n".join([f"第{int(x.get('chapter_number') or 0)}章：{x.get('title','')}｜{(x.get('summary','') or '')[:80]}" for x in near_outline])
        chars = "；".join([f"{(d.get('name') or '')}｜战{int(d.get('power') or 0)} 智{int(d.get('intelligence') or 0)} 财{int(d.get('wealth') or 0)}" for d in characters[:8]])
        schema = {"type": "object", "properties": {"story_summary": {"type": "string"}, "open_threads": {"type": "array"}, "character_shifts": {"type": "array"}, "style_notes": {"type": "array"}}, "required": ["story_summary", "open_threads", "character_shifts", "style_notes"]}
        prompt = (
            "请根据以下最近章节片段、邻近大纲与人物概况，输出用于长期连贯性的记忆摘要，"
            "仅输出 JSON，遵循 schema：" + json.dumps(schema, ensure_ascii=False) + "。\n"
            "要求总字数 ≤ 800 字；专注于长期伏笔、未了悬念、人物心境与关系变化，以及风格要点。\n\n"
            f"[最近章节片段]\n{rc}\n\n[邻近大纲]\n{ol}\n\n[人物概况]\n{chars}\n"
        )
        resp = await asyncio.to_thread(model.generate_content, prompt)
        text = getattr(resp, "text", "") or ""
        try:
            data = json.loads(text)
        except Exception:
            data = None
        if not isinstance(data, dict):
            data = {"story_summary": text[:800], "open_threads": [], "character_shifts": [], "style_notes": []}
        data["text"] = data.get("story_summary") or text[:800]
        return data
    except Exception:
        text = "最近剧情摘要（简）：" + "；".join([f"第{c.get('chapter_number')}章" for c in recent_chapters])
        return {"story_summary": text, "open_threads": [], "character_shifts": [], "style_notes": [], "text": text}


# ================== 工具 ==================

_MODEL_INSTANCE: Optional[Any] = None


def _get_gemini_model() -> Optional[object]:
    global _MODEL_INSTANCE
    if _MODEL_INSTANCE is not None:
        return _MODEL_INSTANCE
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        import google.generativeai as genai  # type: ignore

        genai.configure(api_key=api_key)
        model_name = os.environ.get("GEMINI_MODEL") or _PREFERRED_MODELS[0]
        for name in [model_name, *_PREFERRED_MODELS]:
            try:
                _MODEL_INSTANCE = genai.GenerativeModel(name)
                break
            except Exception:
                _MODEL_INSTANCE = None
        return _MODEL_INSTANCE
    except Exception:
        return None


# ---------- 结构化解析工具 ----------

class _OutlineItem(BaseModel):
    chapter_number: int = Field(ge=1)
    title: str
    summary: str
    key_events: List[str] = Field(default_factory=list)


class _OutlinePayload(BaseModel):
    chapters: List[_OutlineItem]


def _parse_outline_json(raw: str, expected_chapters: int) -> Optional[List[Dict[str, Any]]]:
    try:
        raw = raw or ""
        raw = raw.strip()
        if not raw:
            print("警告：AI返回空文本")
            return None
        if not (raw.startswith("{") and raw.endswith("}")):
            inner = _extract_json_text(raw)
            if inner:
                raw = inner
            else:
                print(f"警告：无法从文本中提取JSON: {raw[:200]}...")
                return None
        data = json.loads(raw)
        payload = _OutlinePayload.model_validate(data)
        items = payload.chapters
        items_sorted = sorted(items, key=lambda x: x.chapter_number)
        normalized: List[Dict[str, Any]] = []
        for i in range(1, expected_chapters + 1):
            found = next((it for it in items_sorted if it.chapter_number == i), None)
            if not found:
                normalized.append({"chapter_number": i, "title": f"第{i}章 标题", "summary": f"第{i}章的概要描述", "key_events": [f"关键事件{i}-1", f"关键事件{i}-2"]})
            else:
                normalized.append({"chapter_number": i, "title": found.title, "summary": found.summary, "key_events": found.key_events or [f"关键事件{i}-1"]})
        return normalized
    except Exception as e:
        print(f"JSON解析错误: {e}")
        print(f"原始文本: {raw[:300]}...")
        return None


# ================== 轻量重写：缺口补写 ==================

async def rewrite_chapter_with_gaps(context: Dict, current_text: str, missing_key_events: List[str]) -> str:
    """在不破坏已有叙事、不删除段落的前提下，补齐缺失关键事件（一次重写）。"""
    if not missing_key_events:
        return current_text
    if not _ai_enabled():
        addon = "\n\n" + "\n\n".join([f"【补写】{ev}：……" for ev in missing_key_events])
        return (current_text + addon)[:2000]
    try:
        model = _get_gemini_model()
        if model is None:
            return current_text
        num = context.get("chapter_number", 1)
        prev_summary = context.get("prev_summary") or ""
        outline = context.get("outline_chapter") or {}
        prompt = (
            "你是资深小说编辑。请在不破坏已有叙事、不删除已有段落的前提下，对当前章节做一次轻量修订，补齐缺失的大纲关键事件。\n"
            f"章节：第{num}章\n"
            f"上一章摘要：{prev_summary}\n"
            f"大纲标题：{outline.get('title','')}\n大纲概要：{outline.get('summary','')}\n"
            f"缺失关键事件列表：{json.dumps(missing_key_events, ensure_ascii=False)}\n"
            "要求：\n- 只输出修订后的全文；\n- 保留原有内容结构与语气；\n- 合理插入或扩写，补齐缺失事件；\n- 禁止返回 JSON 或解释。\n\n"
            f"原文：\n{current_text}\n"
        )
        resp = await asyncio.to_thread(model.generate_content, prompt)
        text = getattr(resp, "text", "") or current_text
        token_usage.record_usage("gemini-chapter-rewrite", prompt_text=str(missing_key_events), completion_text=text)
        return text
    except Exception:
        return current_text
