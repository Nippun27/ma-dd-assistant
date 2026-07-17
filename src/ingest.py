"""Phase 1: load documents -> chunk -> embed -> store in Chroma.

Run once (or whenever data_room/ changes):
    python -m src.ingest
"""
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

from . import config


def read_documents(folder: Path):
    """Return list of (filename, text). Handles .txt and .pdf."""
    docs = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() == ".txt":
            docs.append((path.name, path.read_text(encoding="utf-8", errors="ignore")))
        elif path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
            docs.append((path.name, text))
    return docs


def chunk_text(text: str, size: int, overlap: int):
    """Simple character-based splitter. Good enough to start."""
    chunks, start = [], 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]


def get_collection():
    """Return a Chroma collection using a local (free) embedding model."""
    client = chromadb.PersistentClient(path=str(config.VECTOR_DIR))
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=config.EMBED_MODEL
    )
    return client.get_or_create_collection(name="data_room", embedding_function=embed_fn)


def main():
    docs = read_documents(config.DATA_ROOM)
    if not docs:
        print(f"No documents found in {config.DATA_ROOM}. Add some .txt/.pdf files first.")
        return

    collection = get_collection()
    # Reset so re-runs don't duplicate.
    try:
        collection.delete(where={"_all": {"$ne": "__none__"}})
    except Exception:
        pass

    ids, texts, metadatas = [], [], []
    for fname, text in docs:
        for i, chunk in enumerate(chunk_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)):
            ids.append(f"{fname}::chunk{i}")
            texts.append(chunk)
            metadatas.append({"source": fname, "chunk": i})

    collection.add(ids=ids, documents=texts, metadatas=metadatas)
    print(f"Ingested {len(docs)} documents -> {len(ids)} chunks into {config.VECTOR_DIR}")


if __name__ == "__main__":
    main()
