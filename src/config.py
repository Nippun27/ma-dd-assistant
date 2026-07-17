"""Central settings. Change models/paths here."""
import os
from pathlib import Path

# --- Paths ---
ROOT = Path(__file__).resolve().parent.parent
# Which sample company to analyze. Change to "data_room_2" to test the second
# company (Riverstone Logistics), then re-run: python -m src.ingest && python -m src.agent
DATA_ROOM_NAME = "data_room"
DATA_ROOM = ROOT / DATA_ROOM_NAME       # input documents
OUTPUT_DIR = ROOT / "output"            # generated memo lands here
VECTOR_DIR = ROOT / ".chroma"           # local vector store (auto-created)

# --- Models ---
# LLM (writing + reasoning). Google Gemini free tier.
# Use a FLASH model (free tier). PRO models have no free quota (limit: 0).
# gemini-2.5-flash is reliable; gemini-3.5-flash also works but can be busier (503s).
# (gemini-1.5-flash and gemini-2.0-flash have both been shut down.)
LLM_MODEL = "gemini-2.5-flash"
# Embedding model runs locally & free (no API key needed for embeddings).
EMBED_MODEL = "all-MiniLM-L6-v2"

# --- RAG settings ---
CHUNK_SIZE = 500        # characters per chunk (simple char-based splitter)
CHUNK_OVERLAP = 80
TOP_K = 4               # how many chunks to retrieve per query

# Get a free key at https://aistudio.google.com/apikey
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
