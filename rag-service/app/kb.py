"""The knowledge base: where the docs are, how they are cut into chunks, the embedding model,
and where their vectors are stored. Shared by the indexer (ingest.py) and the API (main.py)."""
import os
from pathlib import Path

import frontmatter
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
KB_DIR = Path(os.getenv("KB_DIR", Path(__file__).resolve().parents[2] / "knowledge-base"))

EMBEDDING_MODEL = "qwen3-embedding:0.6b"
embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_URL, client_kwargs={"timeout": 120})

# Where the vectors live in pgvector (the ragdb container)
SCHEMA = "rag"
TABLE = "chunks"
VECTOR_SIZE = 1024  # qwen3-embedding:0.6b turns every text into 1024 numbers
METADATA_COLUMNS = ["doc_id", "doc_hash", "source", "route", "title", "section"]


def load_chunks():
    """Cut every published doc into chunks, one per heading."""
    splitter = MarkdownHeaderTextSplitter([("#", "title"), ("##", "section")], strip_headers=False)
    chunks = []
    for path in KB_DIR.rglob("*.md"):
        if any(part.startswith("_") for part in path.relative_to(KB_DIR).parts):
            continue  # skip _guide/ and _eval/
        post = frontmatter.load(path)
        if post.get("status") != "published":
            continue
        for chunk in splitter.split_text(post.content):
            chunk.page_content = f"{post.get('title', path.stem)}\n{chunk.page_content}"
            chunk.metadata |= {"id": post.get("id"), "source": path.name, "route": post.get("route")}
            chunks.append(chunk)
    return chunks