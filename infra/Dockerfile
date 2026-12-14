FROM node:22-bookworm-slim AS web
WORKDIR /web
COPY apps/web/package*.json ./
RUN npm ci
COPY apps/web/ .
RUN npm run build
FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.9.5 /uv /bin/uv
WORKDIR /opt/earth/services
COPY services/pyproject.toml services/uv.lock ./
RUN uv sync --frozen --no-dev
ENV PATH="/opt/earth/services/.venv/bin:$PATH"
COPY services/ ./
COPY catalog/ ../catalog/
COPY --from=web /web/dist ../apps/web/dist/
EXPOSE 8210
CMD ["sh","-c","alembic upgrade head && exec uvicorn earth.api:app --host 0.0.0.0 --port 8210"]
