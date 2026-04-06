# Deploy no Coolify

## Arquitetura de Domínios

| Subdomínio | Serviço | Porta | Descrição |
|---|---|---|---|
| `chat.8g.com.br` | nginx | 80 | App principal (frontend + API + WebSocket) |
| `storage.8g.com.br` | minio | 9000 | Arquivos e mídia (S3 API) |
| `minio.8g.com.br` | minio | 9001 | Console admin do MinIO (opcional) |
| `flower.8g.com.br` | flower | 5555 | Monitoramento Celery (opcional) |

> **WAHA** (se usar): deploy separado em `waha.8g.com.br` — veja seção no final.

---

## Pré-requisitos

1. **Servidor** com Coolify instalado (Ubuntu 22.04+ recomendado, mínimo 4GB RAM)
2. **DNS** apontando para o IP do servidor:
   - `chat.8g.com.br` → IP do servidor
   - `storage.8g.com.br` → IP do servidor
   - (Opcionais) `minio.8g.com.br`, `flower.8g.com.br` → IP do servidor
3. **Repositório Git** com o código (GitHub, GitLab, etc.)

---

## Passo a Passo no Coolify

### 1. Criar o recurso

1. No Coolify, vá em **Projects** → **New Resource**
2. Selecione **Docker Compose**
3. Conecte ao repositório Git
4. Em **Docker Compose File**, altere para: `docker-compose.coolify.yml`

### 2. Configurar variáveis de ambiente

Vá em **Environment Variables** e adicione todas as variáveis do arquivo `.env.production`.

**IMPORTANTE**: Gere senhas fortes para produção:

```bash
# Gerar DJANGO_SECRET_KEY:
python3 -c "import secrets; print(secrets.token_urlsafe(50))"

# Gerar senhas aleatórias:
openssl rand -base64 32
```

Variáveis obrigatórias:
- `DOMAIN=chat.8g.com.br`
- `STORAGE_DOMAIN=storage.8g.com.br`
- `POSTGRES_PASSWORD=<senha-forte>`
- `REDIS_PASSWORD=<senha-forte>`
- `DJANGO_SECRET_KEY=<chave-gerada>`
- `MINIO_ROOT_USER=<usuario>`
- `MINIO_ROOT_PASSWORD=<senha-forte>`

### 3. Configurar domínios nos serviços

Na aba **Services** de cada serviço, configure o domínio:

#### nginx (obrigatório)
- **Domain**: `chat.8g.com.br`
- **Port**: `80`
- **HTTPS**: ativado (Let's Encrypt automático)

#### minio (obrigatório para upload de arquivos)
- **Domains**: precisa de **2 domínios** no mesmo container:
  - `storage.8g.com.br` → porta `9000` (S3 API)
  - `minio.8g.com.br` → porta `9001` (Console admin)
- **HTTPS**: ativado

#### flower (opcional — monitoramento)
- **Domain**: `flower.8g.com.br`
- **Port**: `5555`
- **HTTPS**: ativado

> Os demais serviços (db, redis, backend, frontend, celery-*) **não precisam** de domínio — são internos.

### 4. Deploy

Clique em **Deploy**. O Coolify irá:
1. Clonar o repositório
2. Buildar as imagens (backend production + frontend production)
3. Subir todos os serviços
4. Configurar SSL via Let's Encrypt
5. Rotear o tráfego via Traefik

### 5. Criar superusuário

Após o deploy, acesse o terminal do container `backend` pelo Coolify:

```bash
python manage.py createsuperuser
```

Ou pelo terminal SSH do servidor:

```bash
docker exec -it <container-backend> python manage.py createsuperuser
```

---

## Verificação pós-deploy

```bash
# Frontend carrega:
curl -I https://chat.8g.com.br

# API responde:
curl https://chat.8g.com.br/api/v1/auth/login/ -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"sua-senha"}'

# MinIO acessível:
curl -I https://storage.8g.com.br/minio/health/live

# WebSocket:
# Abra o chat no navegador e verifique conexão WS no DevTools → Network → WS
```

---

## Fluxo de tráfego

```
Browser → https://chat.8g.com.br
   ↓
Traefik (SSL termination + Let's Encrypt)
   ↓
nginx:80

   /api/*          → backend:8000  (Django REST API)
   /ws/*           → backend:8000  (WebSocket / Django Channels)
   /django-admin/* → backend:8000  (Admin Django)
   /static/*       → backend:8000  (Whitenoise)
   /*              → frontend:3000 (Nuxt SSR)
```

```
Browser → https://storage.8g.com.br
   ↓
Traefik → minio:9000 (S3 / arquivos)
```

---

## WAHA (WhatsApp via WAHA)

Se quiser usar WAHA para WhatsApp, faça deploy separado no Coolify:

### 1. Novo recurso Docker no Coolify

```yaml
# docker-compose.waha.yml (recurso separado)
services:
  waha:
    image: devlikeapro/waha-plus:latest
    # Ou imagem gratuita: devlikeapro/waha:latest
    restart: always
    environment:
      - WHATSAPP_DEFAULT_ENGINE=WEBJS
      - WAHA_DASHBOARD_ENABLED=true
      - WAHA_DASHBOARD_USERNAME=admin
      - WAHA_DASHBOARD_PASSWORD=TROCAR_SENHA_WAHA
      # API Key para autenticação
      - WHATSAPP_API_KEY=TROCAR_API_KEY_WAHA
    volumes:
      - waha_data:/app/.sessions
      - waha_media:/app/.media

volumes:
  waha_data:
  waha_media:
```

### 2. Domínio WAHA no Coolify

- **Domain**: `waha.8g.com.br`
- **Port**: `3000`
- **HTTPS**: ativado

### 3. Configurar canal na interface

1. Acesse `https://chat.8g.com.br` → **Canais** → **Novo Canal**
2. Tipo: **WhatsApp**, Provider: **WAHA**
3. Preencha:
   - **WAHA URL**: `https://waha.8g.com.br`
   - **API Key**: a mesma `WHATSAPP_API_KEY` do WAHA
   - **Session**: `default`
   - **Número**: seu número WhatsApp com DDI

### 4. Webhook no WAHA

No dashboard do WAHA (`https://waha.8g.com.br/dashboard`), configure o webhook:
- **URL**: `https://chat.8g.com.br/api/v1/channels/webhooks/waha/<TOKEN>/`
  (O `<TOKEN>` aparece na página de configuração do canal)
- **Events**: `message`, `message.any`

---

## Troubleshooting

| Problema | Solução |
|---|---|
| 502 Bad Gateway | Verifique se backend e frontend estão UP nos logs do Coolify |
| Redirect loop infinito | Verifique que `X-Forwarded-Proto` está sendo passado (coolify.conf) |
| CORS bloqueado | Confirme `CORS_ALLOWED_ORIGINS=https://chat.8g.com.br` |
| Arquivos não carregam | Verifique DNS de `storage.8g.com.br` e se MinIO está saudável |
| WebSocket não conecta | Verifique a rota `/ws/` no nginx e que Traefik suporta WebSocket |
| Migration falha | Acesse terminal do backend: `python manage.py migrate --noinput` |

---

## Recursos do Servidor (recomendação)

| Plano | vCPU | RAM | Disco | Uso |
|---|---|---|---|---|
| Mínimo | 2 | 4 GB | 40 GB | Teste / poucos usuários |
| Recomendado | 4 | 8 GB | 80 GB | Produção até 50 agentes |
| Alto volume | 8+ | 16 GB+ | 160 GB+ | +50 agentes, muitas conversas |

---

## Atualizações

Para atualizar após push no repositório:

1. No Coolify, clique **Redeploy** no recurso
2. Ou configure **Auto Deploy** (webhook do Git) para deploy automático a cada push
