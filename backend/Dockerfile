FROM python:3.11-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

# Install build tools only when native extensions are needed
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential curl \
 && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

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
