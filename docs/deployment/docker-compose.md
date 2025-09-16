# Docker 部署指南

> 适用于在阿里云 ECS 等 Linux 服务器上使用 Docker Compose 部署本项目的场景。

## 1. 环境准备
- 安装 Docker Engine 24+ 与 Docker Compose v2 插件。
- 确认服务器出口网络可以访问 `gcr.io`/`registry-1.docker.io`，或为 Docker 配置国内镜像源。
- 建议在防火墙/安全组中开放 TCP 80/443（前端）与需要的 API 端口（默认 8000）。

## 2. 准备配置
1. 在项目根目录复制 `.env.example` 为 `.env`：
   ```bash
   cp .env.example .env
   ```
2. 按需修改以下变量：
   - `GEMINI_API_KEY`：若启用 Gemini 生成能力，请填入密钥；留空则走离线逻辑。
   - `DATABASE_URL`：默认挂载到容器内 `/app/data/ainovel.db`，如需外部数据库可改为其他连接串。
   - `BACKEND_PORT` / `FRONTEND_PORT`：映射到宿主机的端口，默认分别为 8000/3000。
   - `VITE_API_BASE`：前端在构建时写入的 API 前缀，默认 `/api`，对应 Nginx 反向代理到 `backend` 服务。

## 3. 构建与启动
```bash
docker compose build
docker compose up -d
```
- 首次执行会创建卷 `ainovel_backend_data` 用于持久化 SQLite 数据库。
- 如需查看日志：
  ```bash
  docker compose logs -f backend
  docker compose logs -f frontend
  ```

## 4. 运行验证
- 访问 `http://<服务器IP>:3000`，前端页面应能加载。
- API 健康检查：
  ```bash
  curl http://<服务器IP>:8000/health
  ```
  应返回 `{"status":"healthy"}`。

## 5. 常见操作
- **更新代码后重建**：
  ```bash
  git pull
  docker compose build backend frontend
  docker compose up -d
  ```
- **备份数据库**：
  ```bash
  docker run --rm \
    -v ainovel_backend_data:/data \
    -v $(pwd)/backup:/backup \
    busybox cp /data/ainovel.db /backup/ainovel-$(date +%Y%m%d).db
  ```
- **关闭服务**：
  ```bash
  docker compose down
  ```

## 6. 进阶提示
- 若要启用 HTTPS，可在阿里云上使用 SLB/ALB 或在前端前面加一层反向代理（如 Nginx/Caddy）。
- 可以将前端镜像推送至阿里云镜像仓库 `acr.azk8s.cn` 或容器镜像服务以加速后续部署。
- 如需横向扩展，只需在 Compose 外层接入负载均衡，并为 `backend` 服务准备共享数据库（例如 RDS 或 MySQL）。
