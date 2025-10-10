# syntax=docker/dockerfile:1.7

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# install system deps for psycopg2 + curl
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        curl && \
    rm -rf /var/lib/apt/lists/*

# install python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy entire project
COPY . .

# ensure /app is importable
ENV PYTHONPATH=/app

# add entrypoint
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]

# 🔊 verbose uvicorn command (single line JSON array — this fixes your error)
CMD ["uvicorn", "inventorybuddy.app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]