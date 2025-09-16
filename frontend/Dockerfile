# syntax=docker/dockerfile:1.5
# Build stage
FROM node:18-alpine AS build
WORKDIR /app

ARG NPM_REGISTRY=""

COPY package.json package-lock.json* ./
RUN if [ -n "$NPM_REGISTRY" ]; then npm config set registry "$NPM_REGISTRY"; fi
RUN npm ci

COPY . ./
ARG VITE_API_BASE=/api
ENV VITE_API_BASE=${VITE_API_BASE}
RUN npm run build

# Runtime stage
FROM nginx:1.27-alpine AS runtime
ENV NODE_ENV=production
RUN rm -f /etc/nginx/conf.d/default.conf /etc/nginx/conf.d/default.conf.template
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
