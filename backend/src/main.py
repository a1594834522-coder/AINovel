"""
FastAPI应用入口点
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 创建FastAPI应用
app = FastAPI(
    title="AI Novel Creator API",
    description="AI自动小说创作平台后端API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 前端开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """根端点"""
    return {
        "message": "AI Novel Creator API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


# 导入路由模块
try:
    from monitoring.logger import setup_logging, get_logger

    setup_logging()
    _log = get_logger(__name__)
    _log.info("Logging initialized")
except Exception:  # pragma: no cover - 日志初始化失败不影响服务
    _log = None

from api import inspiration, outline, chapter, global_lines

# 注册路由
app.include_router(inspiration.router)
app.include_router(outline.router)
app.include_router(chapter.router)
app.include_router(global_lines.router)


# 数据库初始化（启动时创建表）
try:
    from database.connection import get_engine
    from database.models import Base

    @app.on_event("startup")
    async def _init_db() -> None:  # pragma: no cover - 启动生命周期钩子
        import os
        # 跳过数据库初始化（用于Docker环境调试）
        if os.environ.get("SKIP_DATABASE_INIT") == "1":
            return
        engine = get_engine()
        async with engine.begin() as conn:
            if os.environ.get("RESET_DB_ON_STARTUP", "1") == "1":
                await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
        if _log:
            _log.info("Database initialized")
except Exception as _e:  # pragma: no cover
    if _log:
        _log.warning(f"DB init hook not installed: {_e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
