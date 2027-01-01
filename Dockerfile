# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:python3.15-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PYTHON=/usr/local/bin/python3

WORKDIR /app

# Install dependencies using the base image's Python (no /root/.local symlink)
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --python-preference only-system

COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project --python-preference only-system


FROM python:3.15-slim-bookworm AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    VIRTUAL_ENV=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app \
    && mkdir -p /app/staticfiles /app/media \
    && mkdir -p /app/data \
    && chown -R app:app /app

COPY --from=builder --chown=app:app /app/.venv /app/.venv
COPY --from=builder --chown=app:app /app /app

# Define the self-contained entrypoint inline
RUN <<'EOF' cat > /usr/local/bin/docker-entrypoint.sh
#!/bin/sh
set -e

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
    python manage.py migrate --noinput
fi

if [ "${COLLECT_STATIC:-false}" = "true" ]; then
    DJANGO_COLLECTSTATIC=1 python manage.py collectstatic --noinput --clear
fi

exec "$@"
EOF
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

RUN DJANGO_COLLECTSTATIC=1 DJANGO_DEBUG=false /app/.venv/bin/python manage.py collectstatic --noinput --clear \
    && chown -R app:app /app/staticfiles

USER app

EXPOSE 8000

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "8", "--timeout", "120", "CLAHub.wsgi:application"]
