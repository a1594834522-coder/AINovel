FROM python:3.11-slim AS runtime

ARG PIP_INDEX_URL=""
ARG PIP_EXTRA_INDEX_URL=""

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DEFAULT_TIMEOUT=120

WORKDIR /app

# Optional: switch Debian mirrors for faster apt downloads inside China
RUN set -eux; \
    codename="$(. /etc/os-release && echo "$VERSION_CODENAME")"; \
    { \
      echo "deb https://mirrors.aliyun.com/debian ${codename} main contrib non-free non-free-firmware"; \
      echo "deb https://mirrors.aliyun.com/debian ${codename}-updates main contrib non-free non-free-firmware"; \
      echo "deb https://mirrors.aliyun.com/debian ${codename}-backports main contrib non-free non-free-firmware"; \
      echo "deb https://mirrors.aliyun.com/debian-security ${codename}-security main contrib non-free non-free-firmware"; \
    } > /etc/apt/sources.list; \
    rm -f /etc/apt/sources.list.d/debian.sources

# Install build tools only when native extensions are needed
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential curl \
 && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt ./
RUN set -eux; \
    if [ -n "$PIP_INDEX_URL" ]; then pip config set global.index-url "$PIP_INDEX_URL"; fi; \
    if [ -n "$PIP_EXTRA_INDEX_URL" ]; then pip config set global.extra-index-url "$PIP_EXTRA_INDEX_URL"; fi; \
    pip install --no-cache-dir -r requirements.txt

# Copy project source
COPY . /app

# Create runtime user and writable data directory
RUN adduser --disabled-password --gecos "" ainovel \
 && mkdir -p /app/data \
 && chown -R ainovel:ainovel /app

USER ainovel
ENV PYTHONPATH=/app/src
WORKDIR /app/src

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
