import hashlib
import json
import os
import time
from pathlib import Path
from typing import Literal

import frontmatter
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter
from ollama import ResponseError
from pydantic import BaseModel, Field

# --- Settings: environment variables, with defaults that work on your PC ---
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
KB_DIR = Path(os.getenv("KB_DIR", Path(__file__).resolve().parents[2] / "knowledge-base"))
CACHE_DIR = Path(os.getenv("CACHE_DIR", Path(__file__).resolve().parents[1] / ".cache"))
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.3"))
BATCH_SIZE = 8
HISTORY_MESSAGES = 2  
QUERY_PREFIX = ("Instruct: Given a user's question, retrieve the help passage "
                "that answers it\nQuery: ")
FALLBACK_MESSAGE = ("Sorry, I don't have information about that yet. "
                    "I can answer questions about LetMeLens features and its creator.")
UNAVAILABLE_MESSAGE = "The assistant is temporarily unavailable. Please try again in a moment."
SYSTEM_PROMPT = """You are the LetMeLens assistant. LetMeLens is a photography portfolio website.
Answer the visitor's question using ONLY the information below.
If that information does not contain the answer, say you don't know. Never guess.
When explaining how to do something, use the page and button names exactly as written.
Keep answers short: 1-3 sentences, or a short list of steps.
Never mention "the context" or "the documents"; just answer naturally."""


# --- The two models ---
embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b", base_url=OLLAMA_URL,
                              client_kwargs={"timeout": 120})
llm = ChatOllama(model="qwen3.5:2b-q4_K_M", base_url=OLLAMA_URL, reasoning=False,
                 temperature=0.2, num_ctx=4096, num_predict=300)


# --- Ingestion: docs -> chunks ---
def load_chunks():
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


# --- Vector store: embed once, then reuse the cached file ---
def build_store() -> InMemoryVectorStore:
    chunks = load_chunks()
    # The file name changes whenever a doc or the model changes, so the cache is never outdated.
    fingerprint = json.dumps([embeddings.model, [[c.page_content, c.metadata] for c in chunks]],
                             sort_keys=True)
    cache_file = CACHE_DIR / f"vectors-{hashlib.sha256(fingerprint.encode()).hexdigest()[:12]}.json"
    if cache_file.exists():
        print(f"Loaded {len(chunks)} chunks from {cache_file.name}", flush=True)
        return InMemoryVectorStore.load(str(cache_file), embeddings)

    store = InMemoryVectorStore(embeddings)
    start = time.perf_counter()
    for i in range(0, len(chunks), BATCH_SIZE):
        store.add_documents(chunks[i:i + BATCH_SIZE])
        done = min(i + BATCH_SIZE, len(chunks))
        print(f"Embedded {done}/{len(chunks)} chunks ({time.perf_counter() - start:.0f} s)", flush=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    store.dump(str(cache_file))
    return store


store = build_store()

# --- The API ---
app = FastAPI(title="LetMeLens assistant")


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok", "chunks": len(store.store)}


def ndjson(**fields) -> str:
    """One line of the stream: a JSON object, then a newline."""
    return json.dumps(fields) + "\n"


async def stream_answer(question: str, hits):
    if not hits:
        yield ndjson(type="sources", sources=[])
        yield ndjson(type="token", text=FALLBACK_MESSAGE)
        yield ndjson(type="done")
        return

    yield ndjson(type="sources", sources=sorted({doc.metadata["source"] for doc, _ in hits}))
    context = "\n\n".join(doc.page_content for doc, _ in hits)
    messages = [
        ("system", SYSTEM_PROMPT),
        ("human", f"Context:\n{context}\n\nQuestion: {question}"),
    ]
    try:
        async for piece in llm.astream(messages):
            if piece.content:
                yield ndjson(type="token", text=piece.content)
    except Exception as exc:  # noqa: BLE001 - on purpose: any failure must reach the browser
        # The 200 status is already sent, so a 503 is no longer possible: say it in the stream.
        print(f"Ollama error while streaming: {exc!r}", flush=True)
        yield ndjson(type="error", message=UNAVAILABLE_MESSAGE)
        return
    yield ndjson(type="done")


@app.post("/api/chat")
async def chat(req: ChatRequest):
    try:
        results = await store.asimilarity_search_with_score(QUERY_PREFIX + req.question, k=4)
    except (ConnectionError, ResponseError) as exc:
        # Nothing is sent yet, so a normal error status still works.
        print(f"Ollama error: {exc}", flush=True)
        raise HTTPException(status_code=503, detail=UNAVAILABLE_MESSAGE)
    hits = [(doc, score) for doc, score in results if score >= MIN_SCORE]
    # X-Accel-Buffering: no -> Nginx passes each line on at once instead of waiting for the end.
    return StreamingResponse(stream_answer(req.question, hits), media_type="application/x-ndjson",
                             headers={"X-Accel-Buffering": "no"})