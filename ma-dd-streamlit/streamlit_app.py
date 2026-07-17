"""Streamlit UI for the M&A Due Diligence AI Assistant.

Run locally:   streamlit run streamlit_app.py
Deploy:        push to GitHub, then deploy on share.streamlit.io (see DEPLOY.md)
"""
# --- Chroma/sqlite fix for Streamlit Cloud (older system sqlite3) ---
# Safe no-op locally if pysqlite3 isn't installed.
try:
    __import__("pysqlite3")
    import sys
    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except Exception:
    pass

import os
import shutil
from pathlib import Path

import streamlit as st

from src import config
from src import ingest
from src.checklist import gap_scan
from src.tools import inventory_dataroom, analyze_workstream, flag_red_flags, self_check
from src.memo import build_memo

WORKSTREAMS = ["Financial", "Commercial", "Legal", "HR"]
ROOT = Path(__file__).resolve().parent
UPLOAD_DIR = ROOT / "uploaded_room"

st.set_page_config(page_title="M&A Due Diligence AI Assistant", page_icon="📄", layout="wide")

st.title("📄 M&A Due Diligence AI Assistant")
st.caption("RAG + Generative AI + Agent — reads a data room and writes a findings memo with citations.")

# ---------------- Sidebar: settings ----------------
with st.sidebar:
    st.header("Settings")

    # API key: from Streamlit secrets, else a password box.
    default_key = ""
    try:
        default_key = st.secrets.get("GOOGLE_API_KEY", "")
    except Exception:
        default_key = os.environ.get("GOOGLE_API_KEY", "")
    api_key = st.text_input("Google API Key", value=default_key, type="password",
                            help="Get a free key at aistudio.google.com/apikey")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
        config.GOOGLE_API_KEY = api_key

    model = st.selectbox("Gemini model (use a FLASH model — free tier)",
                         ["gemini-2.5-flash", "gemini-3.5-flash", "gemini-flash-latest"], index=0)
    config.LLM_MODEL = model

    st.divider()
    source = st.radio("Data room",
                      ["Sample: Company 1 (Northwind)",
                       "Sample: Company 2 (Riverstone)",
                       "Upload my own documents"])

# ---------------- Resolve the data room ----------------
uploaded_files = None
if source.startswith("Sample: Company 1"):
    config.DATA_ROOM = ROOT / "data_room"
elif source.startswith("Sample: Company 2"):
    config.DATA_ROOM = ROOT / "data_room_2"
else:
    uploaded_files = st.file_uploader(
        "Upload .txt or .pdf documents for the data room",
        type=["txt", "pdf"], accept_multiple_files=True)
    config.DATA_ROOM = UPLOAD_DIR

# Show what's in the room
docs_preview = []
if config.DATA_ROOM.exists():
    docs_preview = sorted(p.name for p in config.DATA_ROOM.glob("*") if p.is_file())
if docs_preview:
    st.info("Documents in the data room: " + ", ".join(docs_preview))

run = st.button("▶ Run diligence review", type="primary")

# ---------------- Run the pipeline ----------------
if run:
    if not config.GOOGLE_API_KEY:
        st.error("Please enter your Google API key in the sidebar.")
        st.stop()

    # If uploading, save files into the upload folder first.
    if uploaded_files is not None:
        if not uploaded_files:
            st.error("Please upload at least one document.")
            st.stop()
        if UPLOAD_DIR.exists():
            shutil.rmtree(UPLOAD_DIR)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        for uf in uploaded_files:
            (UPLOAD_DIR / uf.name).write_bytes(uf.getbuffer())

    try:
        with st.status("Running diligence review…", expanded=True) as status:
            st.write("1/5 · Ingesting documents (chunk → embed → store)…")
            ingest.main()

            st.write("2/5 · Inventorying the data room…")
            inventory = inventory_dataroom()

            st.write("3/5 · Running checklist gap scan…")
            gaps = gap_scan()

            st.write("4/5 · Analyzing workstreams…")
            findings_by_ws = {ws: analyze_workstream(ws) for ws in WORKSTREAMS}

            st.write("5/5 · Flagging risks and self-checking…")
            red_flags = flag_red_flags(findings_by_ws)
            review = self_check(findings_by_ws)

            out_path = build_memo(inventory, gaps, findings_by_ws, red_flags, review)
            status.update(label="Done — memo ready", state="complete", expanded=False)

        memo_md = Path(out_path).read_text(encoding="utf-8")

        st.download_button("⬇ Download memo (Markdown)", memo_md,
                           file_name="diligence_memo.md", mime="text/markdown")

        tab1, tab2 = st.tabs(["📃 Findings Memo", "🔎 Checklist"])
        with tab1:
            st.markdown(memo_md)
        with tab2:
            for g in gaps:
                mark = "✅" if g["present"] else "❌"
                st.markdown(f"{mark} **{g['item']}** ({g['workstream']}) — {g['note']}")

    except Exception as e:
        st.error(f"Something went wrong: {e}")
        st.caption("Common causes: wrong/empty API key, a Pro model (no free quota), "
                   "or a temporary 503. Try a Flash model and re-run.")
else:
    st.write("Configure the sidebar, then click **Run diligence review**.")
