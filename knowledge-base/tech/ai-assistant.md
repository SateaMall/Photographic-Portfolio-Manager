---
id: tech-ai-assistant
title: How does the Let Me Lens AI assistant work?
audience: everyone
category: tech
screen: ""
ui_path: "Chat button at the bottom of the page"
route: ""
requires_login: false
keywords:
  [
    chatbot,
    assistant,
    chat,
    ai,
    llm,
    rag,
    retrieval augmented generation,
    how does the chat work,
    which model,
    qwen,
    ollama,
    langchain,
    fastapi,
    python,
    embeddings,
    pgvector,
    vector search,
    evaluation,
    self-hosted,
  ]
related: [tech-stack-and-architecture, legal-privacy-summary]
status: published
last_updated: 2026-12-22
---

# How does the Let Me Lens AI assistant work?

## What is the Let Me Lens assistant and who built it?

The Let Me Lens assistant is the chatbot of the website. Satea AlMallouhi, the creator of Let Me Lens,
designed and deployed it in November 2026. It answers visitors' questions about Let Me Lens,
using a knowledge base written in Markdown. It is a **RAG** chatbot
(retrieval-augmented generation): it first finds the passages of the knowledge base that match the
question, then a language model writes the answer from those passages only. The assistant is
**self-hosted**: the models run on the Let Me Lens server, with no external AI provider. When no passage
is close enough to the question, the assistant says it does not know instead of guessing.

Also asked as: Who made this chatbot? Is this assistant ChatGPT? What AI is answering me?

## How does the Let Me Lens assistant find its answers?

The Let Me Lens assistant works in two steps:

1. **Search**: the knowledge base is cut into passages along its headings, and each passage is turned
   into a vector by the **Qwen3-Embedding** model. The vectors are stored in **PostgreSQL with pgvector**.
   The question is turned into a vector the same way, and the 4 closest passages are found in about 0.2
   seconds. Passages that are not close enough are ignored.
2. **Answer**: a small **Qwen 2B** language model, run by **Ollama** on a server without a GPU, writes a
   short answer from those passages.

The service is written in **Python with FastAPI and LangChain**. A separate indexing job re-embeds only
the documents that changed, and the chat service only has read access to the vectors. Answers are
streamed word by word to the chat window, a React and TypeScript widget with a **Stop** button.

Also asked as: How does the chatbot work technically? Which language model does Let Me Lens use? What is RAG?

## How was the Let Me Lens assistant tested?

The quality of the Let Me Lens assistant's search is measured with an evaluation set of **92
questions** written the way visitors type them, in English and French: **74 questions** it must
answer, and 18 it must refuse or decline (personal data, attempts to change its instructions, invented
features, off-topic requests). A script runs them against the real index, automatically before each
release of the assistant: if the right passage is among the 4 passages sent to the model for fewer than
**90% of the questions**, the new version is not deployed. The answers are still generated
automatically and can contain mistakes.

Also asked as: Is the chatbot reliable? How was the assistant evaluated? Can the assistant make things up?

## How is the Let Me Lens assistant deployed?

The Let Me Lens assistant runs as **four Docker Compose services** on the Let Me Lens server: the model
server (Ollama), the chat API (FastAPI), the vector database (PostgreSQL with pgvector) and the indexing
job. It sits behind the Nginx web server, which streams the answers without delay and limits the number
of requests. It was released behind a feature flag, so it could be switched on without a new
version of the site, and it works on phones as well as computers. Each push to the main branch starts a
Jenkins pipeline that rebuilds the assistant, re-embeds only the documents that changed, runs the
evaluation as a quality gate, and releases the new version only if it passes.

Also asked as: Where does the chatbot run? Does the assistant use Docker? Is the chatbot available on mobile? How is the assistant updated?
