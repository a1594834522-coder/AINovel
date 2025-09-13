# 后端进度摘要（2025-09-13）

本日完成：

- 服务持久化：新增 SQLAlchemy ORM 与仓储层（`backend/src/database/models.py`，`backend/src/repositories/*`），`inspiration/outline/chapter/global-lines` 服务均改为使用 SQLite（异步会话）。
- API 调整：端点协程化（`async`/`await`），保持合约不变。
- 启动初始化：应用启动时创建表；通过环境变量 `RESET_DB_ON_STARTUP`（默认 1）控制是否在启动时重建表（测试环境便利）。
- 依赖升级：兼容 Python 3.13（`pydantic>=2.9.2`，`sqlalchemy>=2.0.36`，`typing-extensions>=4.12.2`）。
- 单元测试：新增模型/仓储/工具测试（`backend/tests/unit/`）。
- 测试结果：后端全部测试 54 通过 / 0 失败。

运行与环境：

- `DATABASE_URL`：默认 `sqlite+aiosqlite:///./ainovel.db`
- `RESET_DB_ON_STARTUP`：`1`=每次启动重建表（测试默认），`0`=保留数据（建议开发/生产）。
- 启动：`uvicorn src.main:app --reload --port 8000`

后续计划：

- 接入 Gemini（超时/重试/限流/缓存/Token 统计齐备）。
- 性能测试（T056–T058）。
- 部署与文档（T059–T061）。

