FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_NO_CACHE_DIR=on

WORKDIR /app

# System deps for building wheels & timezones
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential tzdata && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY bot ./bot

# Set a non-root user for better security
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

ENV LOG_LEVEL=INFO

CMD ["python", "-m", "bot.app"]
