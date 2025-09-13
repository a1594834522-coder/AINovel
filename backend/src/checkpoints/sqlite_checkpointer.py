"""LangGraph 检查点存储器 (T041)

简化的 SQLite 检查点实现：将任意 JSON 状态按 novel_id 存储。
当前未在运行路径强制调用，供后续 LangGraph 集成使用。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import text

from database.connection import async_session, get_engine


DDL = """
CREATE TABLE IF NOT EXISTS checkpoints (
  novel_id TEXT PRIMARY KEY,
  state_json TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
"""


async def _ensure_table() -> None:
    async with get_engine().begin() as conn:
        await conn.execute(text(DDL))


@dataclass
class SqliteCheckpointer:
    async def save(self, novel_id: str, state: dict[str, Any]) -> None:
        await _ensure_table()
        payload = json.dumps(state, ensure_ascii=False)
        now = datetime.utcnow().isoformat()
        async with async_session() as session:
            await session.execute(
                text(
                    "REPLACE INTO checkpoints (novel_id, state_json, updated_at)"
                    " VALUES (:id, :state, :ts)"
                ),
                {"id": novel_id, "state": payload, "ts": now},
            )
            await session.commit()

    async def load(self, novel_id: str) -> Optional[dict[str, Any]]:
        await _ensure_table()
        async with async_session() as session:
            res = await session.execute(
                text("SELECT state_json FROM checkpoints WHERE novel_id=:id"),
                {"id": novel_id},
            )
            row = res.first()
            if not row:
                return None
            return json.loads(row[0])
"""检查点存储（占位，T041）

简化的 SQLite 检查点实现：将任意 JSON 状态按 novel_id 存储。
说明：当前未在运行路径强制调用，供后续可能的工作流编排集成使用。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import text

from database.connection import async_session, get_engine


DDL = """
CREATE TABLE IF NOT EXISTS checkpoints (
  novel_id TEXT PRIMARY KEY,
  state_json TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
"""


async def _ensure_table() -> None:
    async with get_engine().begin() as conn:
        await conn.execute(text(DDL))


@dataclass
class SqliteCheckpointer:
    async def save(self, novel_id: str, state: dict[str, Any]) -> None:
        await _ensure_table()
        payload = json.dumps(state, ensure_ascii=False)
        now = datetime.utcnow().isoformat()
        async with async_session() as session:
            await session.execute(
                text(
                    "REPLACE INTO checkpoints (novel_id, state_json, updated_at)"
                    " VALUES (:id, :state, :ts)"
                ),
                {"id": novel_id, "state": payload, "ts": now},
            )
            await session.commit()

    async def load(self, novel_id: str) -> Optional[dict[str, Any]]:
        await _ensure_table()
        async with async_session() as session:
            res = await session.execute(
                text("SELECT state_json FROM checkpoints WHERE novel_id=:id"),
                {"id": novel_id},
            )
            row = res.first()
            if not row:
                return None
            return json.loads(row[0])
