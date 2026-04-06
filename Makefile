.PHONY: help up down build logs shell migrate createsuperuser test lint format seed

# ─────────────────────────────────────────────────────────────────────────────
help: ## Mostra este menu
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}'

# ─── Docker ───────────────────────────────────────────────────────────────────
up: ## Sobe todos os serviços (dev)
	docker compose up

up-d: ## Sobe em background
	docker compose up -d

down: ## Para e remove containers
	docker compose down

build: ## Rebuilda as imagens
	docker compose build --no-cache

logs: ## Acompanha logs (todos)
	docker compose logs -f

logs-backend: ## Logs do Django
	docker compose logs -f backend

logs-celery: ## Logs do Celery worker
	docker compose logs -f celery-worker

# ─── Django ───────────────────────────────────────────────────────────────────
migrate: ## Roda migrações
	docker compose exec backend python manage.py migrate

migrations: ## Gera novas migrações
	docker compose exec backend python manage.py makemigrations

shell: ## Shell do Django (iPython + imports automáticos DJ6)
	docker compose exec backend python manage.py shell

createsuperuser: ## Cria superusuário
	docker compose exec backend python manage.py createsuperuser

collectstatic: ## Coleta arquivos estáticos
	docker compose exec backend python manage.py collectstatic --noinput

seed: ## Popula banco com dados de exemplo
	docker compose exec backend python manage.py seed_data

# ─── Testes ───────────────────────────────────────────────────────────────────
test: ## Roda todos os testes
	docker compose exec backend pytest -v

test-watch: ## Testes em modo watch
	docker compose exec backend pytest-watch

# ─── Qualidade de código ──────────────────────────────────────────────────────
lint: ## Roda ruff + mypy
	docker compose exec backend ruff check .
	docker compose exec backend mypy .

format: ## Formata com black + ruff
	docker compose exec backend black .
	docker compose exec backend ruff check --fix .

# ─── Banco de dados ───────────────────────────────────────────────────────────
db-shell: ## psql direto no PostgreSQL
	docker compose exec db psql -U chatwoot -d chatwoot

db-reset: ## CUIDADO: apaga e recria o banco
	docker compose down -v
	docker compose up -d db redis
	sleep 5
	docker compose up -d backend

# ─── Nuxt ─────────────────────────────────────────────────────────────────────
frontend-install: ## Instala dependências do frontend
	docker compose exec frontend pnpm install

frontend-build: ## Build do Nuxt
	docker compose exec frontend pnpm build

frontend-lint: ## ESLint no frontend
	docker compose exec frontend pnpm lint

frontend-test: ## Roda testes do frontend (vitest)
	docker compose exec frontend pnpm test

# ─── Setup inicial ────────────────────────────────────────────────────────────
setup: ## Primeira vez: cria .env, builda e sobe
	cp -n .env.example .env || true
	docker compose build
	docker compose up -d db redis
	sleep 8
	docker compose up -d
	sleep 5
	$(MAKE) migrate
	$(MAKE) seed
	@echo "\n✅ Pronto! Acesse http://localhost\n"
