#!/bin/bash
# Runs ONCE, on the first start of the ragdb container (when its data volume is empty).
# Creates the vector extension, a "rag" schema, and two accounts:
#   rag_indexer: owns the schema, creates and fills the tables (used by ingest.py)
#   rag_reader:  can only read them (used by the API)

: "${RAG_INDEXER_PASSWORD:?is missing in .env (repository root)}"
: "${RAG_READER_PASSWORD:?is missing in .env (repository root)}"

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v indexer_password="$RAG_INDEXER_PASSWORD" \
     -v reader_password="$RAG_READER_PASSWORD" <<'SQL'
CREATE EXTENSION IF NOT EXISTS vector;

CREATE ROLE rag_indexer LOGIN PASSWORD :'indexer_password';
CREATE ROLE rag_reader  LOGIN PASSWORD :'reader_password';

-- The indexer owns the "rag" schema: it can create tables there and write to them.
CREATE SCHEMA rag AUTHORIZATION rag_indexer;

-- The reader can enter the schema and read every table the indexer creates in it. Nothing more.
GRANT USAGE ON SCHEMA rag TO rag_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE rag_indexer IN SCHEMA rag GRANT SELECT ON TABLES TO rag_reader;
SQL