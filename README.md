# M&A Due Diligence AI Assistant — Starter Code

A minimal, runnable skeleton. Uses **local embeddings** (sentence-transformers) so you only
need ONE API key (**Google Gemini**, free tier) to get started. Free vector store (Chroma),
runs on your laptop.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Get a free key at https://aistudio.google.com/apikey
export GOOGLE_API_KEY=...           # Windows: set GOOGLE_API_KEY=...
```

The LLM is Gemini (`gemini-2.0-flash` by default — free & fast). Change the model in
`src/config.py` if you like.

## Run

```bash
python -m src.ingest      # Phase 1: build the vector store from data_room/
python -m src.agent       # Phases 2-5: run diligence, write output/diligence_memo.md
```

## What each file is

| File            | Phase | Role                                                    |
|-----------------|-------|---------------------------------------------------------|
| `config.py`     | 0     | settings: model, paths, chunk size                      |
| `ingest.py`     | 1     | load docs -> chunk -> embed -> store in Chroma          |
| `rag.py`        | 1     | retrieve relevant chunks for a question (with sources)  |
| `checklist.py`  | 2     | standard DD checklist + gap scan                        |
| `tools.py`      | 3-4   | the agent's tools (inventory, analyze, red flags)       |
| `agent.py`      | 5     | orchestration loop -- entry point                       |
| `memo.py`       | 4     | assemble the findings memo                              |

Start simple: run `ingest.py`, then read `rag.py` and try a manual query. Build up from there.
The `agent.py` here runs the steps in a fixed order (easy to follow). Phase 5 in the guide
shows how to hand control to the LLM via tool-calling once you understand the pieces.
