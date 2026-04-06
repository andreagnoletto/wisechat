# ─── Base ──────────────────────────────────────────────────────────────────
FROM node:22-alpine AS base

WORKDIR /app

ENV PNPM_HOME="/pnpm"
ENV PATH="$PNPM_HOME:$PATH"
RUN corepack enable

# ─── Dependencies ──────────────────────────────────────────────────────────
FROM base AS dependencies

COPY package.json pnpm-lock.yaml* ./
RUN pnpm install

# ─── Development ───────────────────────────────────────────────────────────
FROM dependencies AS development

COPY . .

EXPOSE 3000

CMD ["pnpm", "dev", "--host", "0.0.0.0"]

# ─── Build ─────────────────────────────────────────────────────────────────
FROM dependencies AS builder

COPY . .
RUN pnpm build

# ─── Production ────────────────────────────────────────────────────────────
FROM node:22-alpine AS production

WORKDIR /app

# Usuário não-root
RUN addgroup --system nuxt && adduser --system --ingroup nuxt nuxt

COPY --from=builder --chown=nuxt:nuxt /app/.output /app/.output

USER nuxt

EXPOSE 3000

ENV NITRO_HOST=0.0.0.0
ENV NITRO_PORT=3000
ENV NODE_ENV=production

CMD ["node", ".output/server/index.mjs"]
