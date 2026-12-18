# One site: landing page, dashboard, API and agent gateway on one origin.
FROM node:22-slim AS web
WORKDIR /web
RUN corepack enable
COPY frontend/app/package.json frontend/app/pnpm-*.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/app ./
RUN pnpm build

FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 \
    FRONTEND_DIST=/srv/dist \
    SITE_DIR=/srv/site \
    PORT=8000
WORKDIR /srv
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
 && useradd --system --uid 10001 --no-create-home app
COPY backend/alembic.ini ./
COPY backend/migrations ./migrations
COPY backend/app ./app
COPY site ./site
COPY --from=web /web/dist ./dist
# Served files must be readable by the unprivileged user, whatever their mode was on disk.
RUN chmod -R a+rX /srv/site /srv/dist
USER app
EXPOSE 8000
# Migrate, then serve. Railway terminates TLS, so trust its forwarded headers.
CMD ["sh", "-c", "alembic upgrade head && cd app && exec uvicorn main:app --host 0.0.0.0 --port \"$PORT\" --proxy-headers --forwarded-allow-ips='*'"]
