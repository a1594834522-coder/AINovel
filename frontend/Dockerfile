# 构建阶段
FROM node:18-alpine AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend /app
# 允许在构建时注入 VITE_API_BASE（默认 /api）
ARG VITE_API_BASE=/api
ENV VITE_API_BASE=${VITE_API_BASE}
RUN npm run build

# 运行阶段（Nginx）
FROM nginx:alpine AS runtime
COPY --from=build /app/dist /usr/share/nginx/html
# 简单代理：将 /api 转发到后端 http://backend:8000
RUN printf 'server {\n  listen 80;\n  server_name _;\n  location /api/ {\n    proxy_pass http://backend:8000/;\n    proxy_set_header Host $host;\n    proxy_set_header X-Real-IP $remote_addr;\n    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n    proxy_set_header X-Forwarded-Proto $scheme;\n  }\n  location / {\n    try_files $uri /index.html;\n  }\n}\n' > /etc/nginx/conf.d/default.conf
EXPOSE 80

