"""条件执行逻辑 (T045)

用于在满足特定条件时才执行昂贵操作（例如调用大模型）。"""

from __future__ import annotations

from typing import Any, Callable


def conditional_call(condition: bool, fn: Callable[[], Any], fallback: Callable[[], Any] | None = None) -> Any:
    if condition:
        return fn()
    if fallback:
        return fallback()
    return None


def should_call_ai(existing_text: str | None, min_length: int = 1) -> bool:
    """简单规则：若已有内容长度满足最低需求，则跳过昂贵调用。"""
    return not existing_text or len(existing_text) < min_length

