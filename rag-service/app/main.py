import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from langchain_ollama import ChatOllama
from langchain_postgres import PGEngine, PGVectorStore
from ollama import ResponseError
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.kb import METADATA_COLUMNS, OLLAMA_URL, SCHEMA, TABLE, embeddings
from app.language import language_rule
from fastapi.middleware.cors import CORSMiddleware


# --- Settings: environment variables, with defaults that work on your PC ---
DB_URL = os.environ["RAG_DB_URL"]  # the rag_reader account: can only read the vectors written by ingest.py
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.3"))
TOP_K = 4  # chunks sent to the chat model (eval_retrieval.py measures the same number)
BATCH_SIZE = 8
QUERY_PREFIX = ("Instruct: Given a user's question, retrieve the help passage "
                "that answers it\nQuery: ")
FALLBACK_MESSAGE = ("Sorry, I don't have information about that yet. "
                    "I can only answer questions about LetMeLens.")
UNAVAILABLE_MESSAGE = "The assistant is temporarily unavailable. Please try again in a moment."
SYSTEM_PROMPT = """You are the LetMeLens assistant. LetMeLens is a photography portfolio website.
You only answer questions about LetMeLens. For questions about the career, studies, skills or projects of its creator,
Satea AlMallouhi, say that you only cover LetMeLens and give the link to Satea's portfolio: sateamall.github.io.
Answer the visitor's question using ONLY the information below.
If that information does not contain the answer, say you don't know. Never guess.
Always answer in the same language as the visitor's question, even though the information below is in English.
When explaining how to do something, use the page and button names exactly as written.
Keep answers short: 1-4 sentences, or a short list of steps.
Never mention "the context" or "the documents"; just answer naturally."""

# --- The chat model (the embedding model and the docs are in kb.py) ---
llm = ChatOllama(model="qwen3.5:2b-q4_K_M", base_url=OLLAMA_URL, reasoning=False,
                 temperature=0.2, num_ctx=4096, num_predict=300)

# --- Vector store: pgvector (the ragdb container), filled by ingest.py, only read here ---
# pool_pre_ping: test each pooled connection before using it, so a ragdb restart never reaches a visitor
engine = PGEngine.from_connection_string(url=DB_URL, pool_pre_ping=True)  # LangChain's connection, for the searches
sql = create_engine(DB_URL, pool_pre_ping=True)                           # plain SQL, for the health check
store = PGVectorStore.create_sync(engine=engine, table_name=TABLE, schema_name=SCHEMA,
                                  embedding_service=embeddings, id_column="id",
                                  metadata_columns=METADATA_COLUMNS)


async def search(question: str, k: int = TOP_K):
    """The k closest chunks and their similarity (1 = same meaning).
    pgvector returns a cosine DISTANCE (0 = same meaning), so similarity = 1 - distance."""
    results = await store.asimilarity_search_with_score(QUERY_PREFIX + question, k=k)
    return [(doc, 1 - distance) for doc, distance in results]

# --- The API ---
app = FastAPI(title="LetMeLens assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://sateamall.github.io", "http://localhost:4321"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    with sql.connect() as conn:
        chunks = conn.execute(text(f"SELECT count(*) FROM {SCHEMA}.{TABLE}")).scalar()
    return {"status": "ok", "chunks": chunks}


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
        ("human", f"Context:\n{context}\n\nQuestion: {question}\n\n{language_rule(question)}"),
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
        results = await search(req.question)
    except (ConnectionError, ResponseError, SQLAlchemyError) as exc:
        # Ollama or the vector database is unreachable. Nothing is sent yet, so a normal error status still works.
        print(f"Search error: {exc!r}", flush=True)
        raise HTTPException(status_code=503, detail=UNAVAILABLE_MESSAGE)
    hits = [(doc, score) for doc, score in results if score >= MIN_SCORE]
    # X-Accel-Buffering: no -> Nginx passes each line on at once instead of waiting for the end.
    return StreamingResponse(stream_answer(req.question, hits), media_type="application/x-ndjson",
                             headers={"X-Accel-Buffering": "no"})