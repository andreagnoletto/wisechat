# ─── Base ──────────────────────────────────────────────────────────────────
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Dependências de sistema para psycopg + pgvector + Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libffi-dev \
    libssl-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# ─── Dependencies ──────────────────────────────────────────────────────────
FROM base AS dependencies

COPY requirements/base.txt requirements/base.txt
COPY requirements/development.txt requirements/development.txt
COPY requirements/production.txt requirements/production.txt

# ─── Development ───────────────────────────────────────────────────────────
FROM dependencies AS development

RUN pip install -r requirements/development.txt

COPY . .

EXPOSE 8000

# ─── Production build ──────────────────────────────────────────────────────
FROM dependencies AS production-build

RUN pip install -r requirements/production.txt

COPY . .

# Collects static — usa whitenoise em produção
RUN python manage.py collectstatic --noinput --settings=config.settings.production || true

# ─── Production final (imagem mínima) ──────────────────────────────────────
FROM python:3.13-slim AS production

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copia site-packages e binários do build stage
COPY --from=production-build /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=production-build /usr/local/bin /usr/local/bin
COPY --from=production-build /app /app

# Usuário não-root
RUN addgroup --system django && adduser --system --ingroup django django
RUN chown -R django:django /app
USER django

EXPOSE 8000

CMD ["gunicorn", "config.asgi:application", \
     "-k", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "4"]
