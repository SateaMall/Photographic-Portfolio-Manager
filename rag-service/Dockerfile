FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1

WORKDIR /app/rag-service

# 1. Dependencies first. Docker reuses this layer until pyproject.toml or uv.lock change,
#    so a code or doc change rebuilds in seconds.
COPY rag-service/pyproject.toml rag-service/uv.lock ./
RUN uv sync --frozen --no-dev

# 2. The code, and the docs it answers from (main.py looks for ../../knowledge-base)
COPY rag-service/app ./app
COPY knowledge-base /app/knowledge-base
# The retrieval eval ships with the service, so it can run on the real vectors: docker compose run rag python eval_retrieval.py
COPY rag-service/eval_retrieval.py ./

# 3. Run as a normal user, not root.
RUN useradd --create-home appuser
USER appuser
ENV PATH="/app/rag-service/.venv/bin:$PATH"
EXPOSE 8000

# Healthy = /health answers, which also checks the vector database. The API no longer embeds at startup.
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]

# 0.0.0.0 = listen on the container's network. docker compose only publishes it on the server's 127.0.0.1.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]