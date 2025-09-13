# API 文档（v1）

后端基于 FastAPI，默认监听端口 8000。以下为主要端点与示例。

- 基址：`http://localhost:8000`
- 文档：`/docs`（Swagger UI），`/redoc`

## 认证
当前无鉴权（开发阶段）。后续可加入 API Key / OAuth2。

## Content-Type
- 请求：`application/json`
- 响应：`application/json`

---

## 1. 创建灵感
POST `/api/inspiration`

请求体：
```json
{
  "title": "AI 的情感",
  "description": "一个关于人工智能获得情感与自我意识的故事。",
  "target_chapters": 12,
  "genre": ["科幻", "情感"],
  "style": "文学性"
}
```

示例响应（201）：
```json
{
  "id": "c5c2f5d2-...",
  "title": "AI 的情感",
  "description": "一个关于人工智能获得情感与自我意识的故事。",
  "target_chapters": 12,
  "genre": ["科幻", "情感"],
  "style": "文学性",
  "theme": null,
  "created_at": "2025-09-13T14:00:00",
  "updated_at": "2025-09-13T14:00:00"
}
```

错误：参数缺失/不合法 → 422。

---

## 2. 生成大纲
POST `/api/outline`

请求体：
```json
{
  "inspiration_id": "c5c2f5d2-...",
  "target_chapters": 10,
  "complexity": "medium",
  "pacing": "balanced"
}
```

成功（201）：返回 Outline 记录（含 `chapters` 数组，每项包含 `chapter_number/title/summary/...`）。

说明：
- 若设置环境变量 `GEMINI_API_KEY` 且未禁用，则大纲由 Gemini 生成并结构化解析；否则使用确定性占位。

---

## 3. 创作章节
POST `/api/novel/{novel_id}/chapter`

路径参数：`novel_id`（通常为灵感 id）

请求体：
```json
{
  "outline_id": "c9ee...",
  "chapter_number": 1,
  "writing_style": "detailed",
  "include_global_lines": true
}
```

成功（201）：返回章节正文对象（含 `id/title/content/word_count/...`）。

说明：
- 启用 Gemini 时优先由 Gemini 生成正文（允许 JSON 带 `content` 字段的输出）；否则使用占位长文。

---

## 4. 全局线
GET `/api/novel/{novel_id}/global-lines`

成功（200）：
```json
{
  "worldline": {"summary": "...", "key_events": [], "settings": [], "timeline": []},
  "characterline": {"main_characters": [], "supporting_characters": [], "character_relationships": []},
  "relationshipline": {"relationships": [], "development_arcs": [], "emotional_themes": []},
  "updated_at": "2025-09-13T14:00:00"
}
```

PUT `/api/novel/{novel_id}/global-lines`

请求体：同上结构；成功（200）返回更新后的对象。

---

## 健康检查
GET `/health` → `{ "status": "healthy" }`

---

## 环境变量
- `GEMINI_API_KEY`：可选，配置后启用 Gemini。
- `GEMINI_MODEL`：可选，默认 `gemini-2.5-flash`，自动降级。
- `DISABLE_GEMINI=1`：强制禁用 Gemini，使用本地桩实现。
- `DATABASE_URL`：默认 `sqlite+aiosqlite:///./ainovel.db`。
- `RESET_DB_ON_STARTUP`：默认 `1`（启动重建表，开发/CI 方便），生产建议 `0`。

---

## 性能目标（基线）
- 大纲生成 < 60s
- 章节生成 < 30s
- 全局线更新 < 5s

对应测试见 `backend/tests/performance/`。

