"""Phase 1: retrieval. Ask a question, get back grounded context + sources.

Try it manually:
    python -c "from src.rag import retrieve; print(retrieve('what are the payment terms?'))"
"""
from . import config
from .ingest import get_collection


def retrieve(question: str, top_k: int = None):
    """Return (context_text, sources). Context is fed to the LLM; sources cite it."""
    top_k = top_k or config.TOP_K
    collection = get_collection()
    res = collection.query(query_texts=[question], n_results=top_k)

    docs = res["documents"][0]
    metas = res["metadatas"][0]

    blocks, sources = [], []
    for text, meta in zip(docs, metas):
        src = meta.get("source", "unknown")
        blocks.append(f"[Source: {src}]\n{text}")
        if src not in sources:
            sources.append(src)
    return "\n\n---\n\n".join(blocks), sources
