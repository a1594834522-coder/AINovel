"""简易实时事件总线（SSE）

为每个 `novel_id` 维护一组订阅队列；发布时向所有订阅者广播。
事件结构示例：{"type": "global_lines.update", "data": {...}}。
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, DefaultDict, Set

_subscribers: DefaultDict[str, Set[asyncio.Queue]] = DefaultDict(set)


async def subscribe(novel_id: str) -> asyncio.Queue:
    q: asyncio.Queue = asyncio.Queue(maxsize=100)
    _subscribers[novel_id].add(q)
    return q


def unsubscribe(novel_id: str, q: asyncio.Queue) -> None:
    try:
        _subscribers[novel_id].discard(q)
    except KeyError:
        pass


async def publish(novel_id: str, event: Dict[str, Any]) -> None:
    for q in list(_subscribers.get(novel_id, [])):
        try:
            q.put_nowait(event)
        except asyncio.QueueFull:
            # 丢弃最旧事件以避免阻塞
            try:
                _ = q.get_nowait()
            except Exception:
                pass
            try:
                q.put_nowait(event)
            except Exception:
                # 如果仍失败，释放该订阅者
                _subscribers[novel_id].discard(q)
                continue

