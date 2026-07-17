# Deploying the M&A Due Diligence Assistant on Streamlit

## A. Run it locally first

```bash
pip install -r requirements.txt
# PowerShell:
$env:GOOGLE_API_KEY="your_key"
streamlit run streamlit_app.py
```

Your browser opens at http://localhost:8501. Configure the sidebar and click
"Run diligence review". (Locally you can also paste the key into the sidebar box.)

## B. Host it free on Streamlit Community Cloud

Streamlit Community Cloud hosts public apps from a GitHub repo for free.

### 1. Put the project on GitHub
- Create a new GitHub repository (public is fine).
- Push the whole `ma-dd-assistant` folder to it, including:
  `streamlit_app.py`, `src/`, `data_room/`, `data_room_2/`, `requirements.txt`, `.gitignore`.
- The `.gitignore` keeps your key, the vector cache, and uploads out of the repo.

### 2. Deploy
- Go to https://share.streamlit.io and sign in with GitHub.
- Click "New app", pick your repo/branch, and set the main file to `streamlit_app.py`.
- Click "Deploy".

### 3. Add your API key as a secret
- In the app, open Settings (⋮ menu) > "Secrets".
- Paste:
  ```
  GOOGLE_API_KEY = "your_free_gemini_key"
  ```
- Save. The app reads it via `st.secrets` automatically, so users never see it.

### 4. Share
- You get a public URL like `https://your-app.streamlit.app` to share.

## Notes & gotchas
- **Use a FLASH Gemini model** (free). Pro models have no free quota.
- **sqlite/Chroma:** Streamlit Cloud can ship an old system sqlite3 that Chroma
  rejects. The app already includes the standard `pysqlite3` swap at the top and
  `pysqlite3-binary` is in requirements, which fixes this.
- **Cold start / memory:** the first load downloads the local embedding model
  (~90 MB); this is normal and only happens once per container.
- **Uploaded files and the vector cache are per-session and ephemeral** on the
  cloud — that's expected for a demo app.
