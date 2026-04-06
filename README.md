# Chatwoot OSS — Django 6 + Nuxt 4

Alternativa open-source ao Chatwoot, construída com **Django 6.0** no backend
e **Nuxt 4** no frontend. Plataforma completa de atendimento ao cliente com
suporte a múltiplos canais, automação, relatórios e inteligência artificial.

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Django 6.0.3 + Python 3.13 |
| API | Django REST Framework 3.15 + drf-spectacular (OpenAPI 3.1) |
| WebSocket | Django Channels 4 (ASGI) |
| Frontend | Nuxt 4.4 + Vue 3.5 + Nuxt UI v3 |
| Banco | PostgreSQL 17 + pgvector |
| Cache / Queue | Redis 8 |
| Jobs | Celery 5 + Celery Beat |
| Storage | MinIO (dev) / S3 (prod) |
| IA (obrigatório) | LangChain 0.3 + LiteLLM + pgvector |
| Proxy | Nginx 1.27 |
| Auth | JWT (SimpleJWT — access 60min, refresh 7d) |
| Multi-tenancy | Account-scoped via middleware + mixin |

## Funcionalidades

- **Conversas em tempo real** — WebSocket com Django Channels, typing indicators
- **Omnichannel** — Web Widget, WhatsApp, Email, Telegram, Facebook Messenger, API
- **Contatos / CRM** — Gestão com labels, notas, busca fuzzy (pg_trgm + unaccent)
- **Times e Agentes** — Papéis (owner, admin, agent), disponibilidade, atribuição
- **Automação** — Regras baseadas em eventos (conversa criada, atualizada, mensagem nova)
- **Relatórios** — Métricas diárias, séries temporais, performance por agente
- **IA** — Sugestões de resposta, resumo de conversas, sugestão de labels, base de conhecimento com embeddings
- **Multi-tenancy** — Isolamento completo por Account via middleware + mixin em todos os modelos
- **API REST** — Documentada com OpenAPI 3.1 e Swagger UI

## Estrutura

```
chatwoot-django/
├── backend/
│   ├── config/              # settings, urls, asgi, celery, routing
│   │   └── settings/        # base, development, production
│   ├── apps/
│   │   ├── accounts/        # multi-tenancy, workspaces, middleware, mixins
│   │   ├── agents/          # User (custom), Team, auth (JWT)
│   │   ├── conversations/   # Conversation, Message, WebSocket consumer
│   │   ├── contacts/        # Contact, Label, ContactNote
│   │   ├── channels/        # Channel + providers (WhatsApp, Email, etc.)
│   │   ├── automation/      # AutomationRule, conditions, actions, engine
│   │   ├── reports/         # ReportMetric, services, Celery tasks
│   │   └── ai/              # Embedding, KnowledgeArticle, LangChain services
│   ├── tests/               # pytest test suite
│   ├── requirements/        # base.txt, development.txt, production.txt
│   ├── conftest.py          # shared fixtures
│   ├── pytest.ini
│   └── Dockerfile           # multi-stage (dev + prod)
├── frontend/
│   ├── app/
│   │   ├── pages/           # login, dashboard, conversations, contacts, channels,
│   │   │                    # automation, reports, ai, settings
│   │   ├── composables/     # useApi, useAuth (Pinia), useWebSocket
│   │   ├── layouts/         # default (sidebar), auth (centered)
│   │   └── middleware/      # auth.global.ts (route guard)
│   ├── shared/types/        # TypeScript interfaces
│   ├── tests/               # vitest smoke tests
│   ├── nuxt.config.ts
│   ├── vitest.config.ts
│   └── Dockerfile           # multi-stage (dev + prod)
├── infra/
│   ├── nginx/               # dev.conf, prod.conf (CSP, rate-limit)
│   └── postgres/init.sql    # pgvector, pg_trgm, unaccent, uuid-ossp
├── docker-compose.yml       # 10 services (dev)
├── docker-compose.prod.yml  # production overrides
├── .env.example
├── Makefile
└── .gitignore
```

## Quickstart

```bash
# 1. Clone e configure
cp .env.example .env
# Edite o .env se necessário (chaves de IA, etc.)

# 2. Suba tudo
make up

# 3. Em outro terminal, rode migrações e seed
make migrate
make seed
make createsuperuser

# 4. Acesse
#   Dashboard:    http://localhost
#   API:          http://localhost/api/v1/
#   Swagger UI:   http://localhost/api/schema/swagger-ui/
#   Django Admin:  http://localhost/django-admin/
#   Flower:       http://localhost:5555
#   MinIO:        http://localhost:9001
```

## API Endpoints

### Autenticação
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/v1/auth/login/` | Login (retorna JWT access + refresh) |
| POST | `/api/v1/auth/refresh/` | Refresh do token |
| POST | `/api/v1/auth/register/` | Registro de novo usuário |

### Agentes
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/agents/` | Lista agentes |
| GET | `/api/v1/agents/me/` | Dados do usuário logado |
| PATCH | `/api/v1/agents/{id}/availability/` | Altera disponibilidade |
| CRUD | `/api/v1/teams/` | Times |

### Conversas
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/conversations/` | Conversas |
| GET/POST | `/api/v1/conversations/{id}/messages/` | Mensagens |
| POST | `/api/v1/conversations/{id}/resolve/` | Resolver conversa |
| POST | `/api/v1/conversations/{id}/reopen/` | Reabrir conversa |
| POST | `/api/v1/conversations/{id}/snooze/` | Adiar conversa |
| POST | `/api/v1/conversations/{id}/assign/` | Atribuir agente |
| CRUD | `/api/v1/canned-responses/` | Respostas rápidas |

### Contatos
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/contacts/` | Contatos |
| GET/POST | `/api/v1/contacts/{id}/notes/` | Notas do contato |
| POST | `/api/v1/contacts/{id}/add-label/` | Atribuir label |
| CRUD | `/api/v1/labels/` | Labels |

### Canais
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/channels/` | Canais / Inboxes |

### Automação
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/automation-rules/` | Regras de automação |

### Relatórios
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/v1/reports/overview/?period=7d` | Visão geral |
| GET | `/api/v1/reports/time-series/?period=7d` | Série temporal |
| GET | `/api/v1/reports/agents/?period=7d` | Métricas por agente |

### IA
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/ai/knowledge/` | Base de conhecimento |
| POST | `/api/v1/ai/suggestions/` | Sugestões de resposta |
| POST | `/api/v1/ai/summary/` | Resumo de conversa |
| POST | `/api/v1/ai/label-suggestions/` | Sugestão de labels |

### Accounts (Admin)
| Método | Endpoint | Descrição |
|--------|----------|-----------|
| CRUD | `/api/v1/accounts/` | Contas / Workspaces |
| CRUD | `/api/v1/memberships/` | Membros das contas |

### WebSocket
```
ws://localhost/ws/conversations/{conversation_id}/
```

## Multi-tenancy

Todas as requisições autenticadas incluem um header `X-Account-Id`.
O `TenantMiddleware` resolve a conta do usuário e injeta `request.account`.
Todos os ViewSets com `AccountViewSetMixin` filtram automaticamente por conta.
Modelos com `AccountMixin` possuem FK obrigatória para `Account`.

## Testes

```bash
# Backend (pytest + pytest-django)
make test

# Frontend (vitest)
docker compose exec frontend pnpm test
```

## Comandos Make

```bash
make up               # Sobe todos os serviços (dev)
make up-d             # Sobe em background
make down             # Para e remove containers
make build            # Rebuilda imagens
make logs             # Logs de todos os serviços
make migrate          # Roda migrações Django
make migrations       # Gera novas migrações
make shell            # Django shell
make createsuperuser  # Cria superusuário
make seed             # Popula banco com dados de exemplo
make test             # Roda pytest
make lint             # ruff + mypy
make format           # black + ruff --fix
make db-shell         # psql direto no PostgreSQL
make db-reset         # Apaga e recria o banco (CUIDADO)
```

## Variáveis de Ambiente

Copie `.env.example` e ajuste:

| Variável | Descrição | Default |
|----------|-----------|---------|
| `DJANGO_SECRET_KEY` | Chave secreta do Django | `insecure-dev-key-change-me` |
| `DJANGO_DEBUG` | Modo debug | `False` |
| `DATABASE_URL` | URL do PostgreSQL | `postgresql://chatwoot:chatwoot@db:5432/chatwoot` |
| `REDIS_URL` | URL do Redis | `redis://redis:6379/0` |
| `AI_MODEL` | Modelo LLM principal | `gpt-4o-mini` |
| `AI_EMBEDDING_MODEL` | Modelo de embeddings | `text-embedding-3-small` |
| `LITELLM_API_KEY` | API key do LiteLLM/OpenAI | *(vazio)* |
| `LITELLM_API_BASE` | URL base do LiteLLM | *(vazio)* |
| `AWS_S3_ENDPOINT_URL` | Endpoint do MinIO/S3 | `http://minio:9000` |

## Produção

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

Configurações extras em produção:
- Gunicorn + Uvicorn workers
- Database connection pooling (min=2, max=10)
- Security headers (CSP, HSTS, X-Frame-Options: DENY)
- Nginx rate-limiting para webhooks (100r/s)
- WhiteNoise para arquivos estáticos

## Licença

MIT
