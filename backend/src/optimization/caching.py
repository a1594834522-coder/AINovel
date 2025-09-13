"""本地缓存策略 (T044)

提供简单的内存缓存装饰器与显式缓存 API（带 TTL）。"""

from __future__ import annotations

import time
from functools import wraps
from typing import Any, Callable, Dict, Hashable, Tuple


_CACHE: Dict[Tuple[str, Tuple[Hashable, ...]], Tuple[float, Any]] = {}


def _make_key(name: str, args: Tuple[Hashable, ...]) -> Tuple[str, Tuple[Hashable, ...]]:
    return (name, args)


def cache_result(ttl_seconds: int = 60) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        name = fn.__module__ + ":" + fn.__name__

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if kwargs:
                # 简化起见，仅对纯位置参数做缓存
                return fn(*args, **kwargs)
            key = _make_key(name, tuple(args))
            now = time.time()
            item = _CACHE.get(key)
            if item and (now - item[0]) <= ttl_seconds:
                return item[1]
            result = fn(*args, **kwargs)
            _CACHE[key] = (now, result)
            return result

        return wrapper

    return decorator


def clear_cache() -> None:
    _CACHE.clear()

