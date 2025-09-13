# 用户指南

本指南帮助你运行与体验“AI 自动小说创作平台”。

## 一、运行方式

- 方式 A：本地运行（适合开发）
- 方式 B：Docker Compose（适合快速体验/部署）

### 方式 A：本地运行

1) 环境
- 后端：Python 3.11+、SQLite3
- 前端：Node.js 18+

2) 后端
```bash
python -m venv venv
# Windows
./venv/Scripts/activate
# macOS/Linux
source venv/bin/activate

pip install -r backend/requirements.txt
# 可选：设置环境变量
# setx GEMINI_API_KEY "<你的密钥>"   # Windows（需重开终端）
# export GEMINI_API_KEY="<你的密钥>"   # macOS/Linux

cd backend
uvicorn src.main:app --reload --port 8000
```

3) 前端
```bash
cd frontend
npm install
# 开发模式（Vite）
npm run dev
# 默认 API 基址： http://localhost:8000
```

### 方式 B：Docker Compose

1) 准备 `.env`（可复制 `.env.example` 并按需修改）
- `GEMINI_API_KEY`：可选，留空则使用本地占位模型
- `RESET_DB_ON_STARTUP=0`：生产建议禁用重建表

2) 一键启动
```bash
# 项目根目录
docker compose up --build -d
```
- 前端：`http://localhost:3000`
- 后端：`http://localhost:8000`

3) 关闭
```bash
docker compose down
```

## 二、基本流程

1) 创建灵感：在首页填写“标题/描述/目标章节数” → 创建
2) 生成大纲：点击“生成大纲” → 查看章节要点
3) 生成章节：逐章生成正文（可多次）
4) 全局线：在“全局线编辑器”中调整世界观/人物/关系，观察后续章节生成的影响

> 已接入 Gemini（可选）：
> - 设置 `GEMINI_API_KEY` 后，大纲与章节将优先由 Gemini 生成；
> - 若调用失败或未配置密钥，将自动回退为本地占位实现。

## 三、API 速览

- Swagger：`http://localhost:8000/docs`
- ReDoc：`http://localhost:8000/redoc`
- 详见：`backend/docs/api.md`

## 四、环境变量

后端：
- `GEMINI_API_KEY`：可选，启用 Gemini
- `GEMINI_MODEL`：默认 `gemini-2.5-flash`
- `DISABLE_GEMINI=1`：强制禁用 Gemini
- `DATABASE_URL`：默认 `sqlite+aiosqlite:///./ainovel.db`
- `RESET_DB_ON_STARTUP`：默认 `1`，生产建议 `0`

前端：
- `VITE_API_BASE`：构建期注入，默认 `http://localhost:8000`；
  - 使用 docker-compose 时，已通过 Nginx 代理，将其固定为 `/api`。

## 五、性能与测试

- 大纲 < 60s、章节 < 30s、全局线更新 < 5s（基线）
- 后端测试：
```bash
./venv/Scripts/python -m pytest backend/tests -q
```
- 前端测试：
```bash
cd frontend && npm test
```

## 六、常见问题

- 前端无法访问后端
  - 检查 CORS 或 `VITE_API_BASE` 是否正确；
  - docker-compose 模式下由 Nginx 代理 `/api` → 后端。
- Gemini 失败或超时
  - 检查密钥/配额/网络；可设置 `DISABLE_GEMINI=1` 回退本地生成。
- SQLite 权限
  - 若挂载目录不可写，请调整卷目录或容器用户权限。

## 七、结构化解析说明

- 大纲：Gemini 输出严格 JSON 并按 Schema 解析，不规范输出将自动回退；
- 章节：支持输出 `{ "content": "..." }` 的 JSON，或直接返回纯文本。

