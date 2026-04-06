-- Extensões necessárias para o Chatwoot OSS
-- Executado automaticamente na criação do banco

-- pgvector: busca semântica por embeddings
CREATE EXTENSION IF NOT EXISTS vector;

-- pg_trgm: busca fuzzy por texto (nome de contato, assunto)
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- unaccent: busca sem acento (ex: "jose" encontra "José")
CREATE EXTENSION IF NOT EXISTS unaccent;

-- uuid-ossp: geração de UUIDs (alternativa ao gen_random_uuid do pg14+)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
