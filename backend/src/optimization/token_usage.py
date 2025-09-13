"""Token 使用统计 (T046)

提供简化的 token 计数与统计接口。对于占位实现，按字符近似估算。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class TokenStats:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_calls: int = 0


_STATS: Dict[str, TokenStats] = {}


def estimate_tokens_from_text(text: str) -> int:
    # 近似估算：4 字符 ≈ 1 token
    return max(1, len(text) // 4)


def record_usage(model: str, prompt_text: str = "", completion_text: str = "") -> None:
    stats = _STATS.setdefault(model, TokenStats())
    if prompt_text:
        stats.prompt_tokens += estimate_tokens_from_text(prompt_text)
    if completion_text:
        stats.completion_tokens += estimate_tokens_from_text(completion_text)
    stats.total_calls += 1


def get_stats() -> Dict[str, TokenStats]:
    return _STATS


def reset_stats() -> None:
    _STATS.clear()

