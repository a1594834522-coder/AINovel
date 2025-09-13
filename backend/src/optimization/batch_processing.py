"""批量处理优化 (T043)

提供同步/异步的简易批处理帮助方法，便于将多次 AI 请求合并。
当前实现为轻量占位，后续可替换为真正的并发批量。"""

from __future__ import annotations

from typing import Callable, Iterable, List, Sequence, TypeVar

T = TypeVar("T")
R = TypeVar("R")


def chunked(seq: Sequence[T], size: int) -> Iterable[Sequence[T]]:
    for i in range(0, len(seq), size):
        yield seq[i : i + size]


def batch_map(fn: Callable[[Sequence[T]], List[R]], items: Sequence[T], *, batch_size: int = 8) -> List[R]:
    """将序列按 `batch_size` 分批，调用 `fn` 并合并结果。"""
    results: List[R] = []
    for part in chunked(items, batch_size):
        results.extend(fn(part))
    return results

