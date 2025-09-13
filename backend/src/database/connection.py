"""SQLite 数据库集成 (T039)

提供可选的异步 SQLAlchemy 连接与 Session 工厂。
当前代码未强制依赖数据库；服务层仍以内存实现为主，
待 T039+ 完成后可逐步将数据持久化迁移至 SQLite。
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


def _database_url() -> str:
    # 默认使用本地文件数据库，可通过环境变量覆盖
    return os.environ.get("DATABASE_URL", "sqlite+aiosqlite:///./ainovel.db")


_ENGINE: AsyncEngine | None = None
_SESSION_FACTORY: sessionmaker | None = None


def get_engine() -> AsyncEngine:
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = create_async_engine(_database_url(), echo=False, future=True)
    return _ENGINE


def get_session_factory() -> sessionmaker:
    global _SESSION_FACTORY
    if _SESSION_FACTORY is None:
        _SESSION_FACTORY = sessionmaker(
            bind=get_engine(), class_=AsyncSession, expire_on_commit=False
        )
    return _SESSION_FACTORY


@asynccontextmanager
async def async_session() -> AsyncIterator[AsyncSession]:
    """异步 Session 上下文管理器。"""
    factory = get_session_factory()
    async with factory() as session:  # type: ignore[arg-type]
        yield session

