# YDB AI Agency OS — Production Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt-get/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Expose default FastAPI port (overridden dynamically by cloud $PORT if provided)
EXPOSE 8000

# Run idempotent schema migrations then launch canonical FastAPI entrypoint
CMD ["sh", "-c", "python -m database.migrate || echo 'Warning: deferred DB migration'; exec uvicorn backend.app:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1}"]
