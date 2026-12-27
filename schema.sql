CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS fragmentos (
    fragmento_id TEXT PRIMARY KEY,
    documento_id TEXT NOT NULL,
    fuente TEXT NOT NULL,
    texto TEXT NOT NULL,
    embedding VECTOR(768) NOT NULL
);

CREATE INDEX IF NOT EXISTS fragmentos_embedding_hnsw
ON fragmentos
USING hnsw (embedding vector_cosine_ops);