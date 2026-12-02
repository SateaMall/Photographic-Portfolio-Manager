"""Indexer: embeds the knowledge base and stores the vectors in pgvector (the ragdb container).
Only the documents that changed since the last run are embedded again.

Run it whenever the docs change, from the repository root:
    docker compose run --rm --build rag-ingest
"""
import hashlib
import json
import os
import time
from collections import defaultdict

from langchain_core.documents import Document
from langchain_postgres import Column, PGEngine, PGVectorStore
from sqlalchemy import create_engine, text

from app.kb import EMBEDDING_MODEL, METADATA_COLUMNS, SCHEMA, TABLE, VECTOR_SIZE, embeddings, load_chunks

DB_URL = os.environ["RAG_DB_URL"]  # the rag_indexer account: may create tables in schema "rag" and write to them
BATCH_SIZE = 8                     # chunks per request to Ollama


def doc_version(doc_chunks):
    """A short fingerprint that changes when the doc's text, its chunking, or the embedding model changes."""
    content = [EMBEDDING_MODEL, [[chunk.page_content, chunk.metadata] for chunk in doc_chunks]]
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()[:16]


def build_rows(chunks):
    """One row per chunk: (row id, Document). The row id contains the doc's version,
    so "this id is already stored" means "this exact content is already embedded"."""
    chunks_by_doc = defaultdict(list)
    for chunk in chunks:
        chunks_by_doc[chunk.metadata["id"]].append(chunk)

    rows = []
    for doc_id, doc_chunks in chunks_by_doc.items():
        version = doc_version(doc_chunks)
        for number, chunk in enumerate(doc_chunks):
            metadata = {"doc_id": doc_id, "doc_hash": version, "source": chunk.metadata["source"],
                        "route": chunk.metadata.get("route"), "title": chunk.metadata.get("title"),
                        "section": chunk.metadata.get("section")}
            rows.append((f"{doc_id}#{version}#{number}", Document(page_content=chunk.page_content, metadata=metadata)))
    return rows


def main():
    start = time.perf_counter()
    rows = build_rows(load_chunks())
    engine = PGEngine.from_connection_string(url=DB_URL)  # LangChain's connection, for the vector store
    sql = create_engine(DB_URL)                           # a plain SQL connection, for what LangChain doesn't offer

    # 1. Create the table on the first run
    with sql.connect() as conn:
        table_exists = conn.execute(text("SELECT to_regclass(:name)"), {"name": f"{SCHEMA}.{TABLE}"}).scalar()
    if not table_exists:
        engine.init_vectorstore_table(table_name=TABLE, schema_name=SCHEMA, vector_size=VECTOR_SIZE,
                                      id_column=Column("id", "TEXT"),
                                      metadata_columns=[Column(name, "TEXT") for name in METADATA_COLUMNS])
        print(f"Created table {SCHEMA}.{TABLE}", flush=True)
    store = PGVectorStore.create_sync(engine=engine, table_name=TABLE, schema_name=SCHEMA,
                                      embedding_service=embeddings, id_column="id",
                                      metadata_columns=METADATA_COLUMNS)

    # 2. Compare what should be stored with what is stored (row ids include each doc's version)
    with sql.connect() as conn:
        stored = dict(conn.execute(text(f"SELECT id, doc_id FROM {SCHEMA}.{TABLE}")).all())
    wanted_ids = {row_id for row_id, _ in rows}
    new_rows = [(row_id, doc) for row_id, doc in rows if row_id not in stored]
    outdated_ids = [row_id for row_id in stored if row_id not in wanted_ids]

    docs = {doc.metadata["doc_id"] for _, doc in rows}
    changed = {doc.metadata["doc_id"] for _, doc in new_rows}
    removed = set(stored.values()) - docs
    print(f"{len(docs)} docs: {len(docs) - len(changed)} unchanged, {len(changed)} to embed, "
          f"{len(removed)} removed", flush=True)

    # 3. Add the new versions first (embedding them is the slow part), in small batches
    for i in range(0, len(new_rows), BATCH_SIZE):
        batch = new_rows[i:i + BATCH_SIZE]
        store.add_documents([doc for _, doc in batch], ids=[row_id for row_id, _ in batch])
        print(f"Embedded {i + len(batch)}/{len(new_rows)} chunks ({time.perf_counter() - start:.0f} s)", flush=True)

    # 4. Then delete the old versions: a doc is never missing, at worst it is there twice for a moment
    if outdated_ids:
        store.delete(ids=outdated_ids)
    print(f"Done in {time.perf_counter() - start:.1f} s: {len(new_rows)} chunks added, "
          f"{len(outdated_ids)} removed, {len(rows)} in the index", flush=True)


if __name__ == "__main__":
    main()