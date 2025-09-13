"""LangGraph 持久化配置 (T040)

提供获取检查点器的工厂方法，后续构建 graph 时可直接引用。
"""

from __future__ import annotations

from checkpoints.sqlite_checkpointer import SqliteCheckpointer


_CHECKPOINTER: SqliteCheckpointer | None = None


def get_checkpointer() -> SqliteCheckpointer:
    global _CHECKPOINTER
    if _CHECKPOINTER is None:
        _CHECKPOINTER = SqliteCheckpointer()
    return _CHECKPOINTER
"""检查点持久化配置（占位，T040）

提供获取检查点器的工厂方法，供后续可能的工作流编排集成使用。
说明：当前项目未集成 LangGraph，本模块为内部持久化占位实现的入口。
"""

from __future__ import annotations

from checkpoints.sqlite_checkpointer import SqliteCheckpointer


_CHECKPOINTER: SqliteCheckpointer | None = None


def get_checkpointer() -> SqliteCheckpointer:
    global _CHECKPOINTER
    if _CHECKPOINTER is None:
        _CHECKPOINTER = SqliteCheckpointer()
    return _CHECKPOINTER
