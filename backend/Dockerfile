FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

RUN useradd --create-home --uid 10001 clouddeck

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.11.33 /uv /uvx /bin/
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend/open_cloud_deck ./open_cloud_deck

USER clouddeck

EXPOSE 8000

CMD ["uvicorn", "open_cloud_deck.main:app", "--host", "0.0.0.0", "--port", "8000"]
