"""Thin wrapper around the LLM call so the rest of the code stays clean.

Uses Google Gemini (free tier). Get a key at https://aistudio.google.com/apikey
and set it (PowerShell):  $env:GOOGLE_API_KEY="..."
"""
import time

from . import config

_client = None

# Small pause between calls so we stay under the free-tier per-minute rate limit.
CALL_DELAY_SECONDS = 4
# How many times to retry on a transient error before giving up.
MAX_RETRIES = 5


def _get_client():
    global _client
    if _client is None:
        from google import genai
        _client = genai.Client(api_key=config.GOOGLE_API_KEY)
    return _client


def ask_llm(prompt: str, system: str = "", max_tokens: int = 1200) -> str:
    """Send a prompt to Gemini and return the text. Retries on transient errors."""
    from google.genai import types
    from google.genai import errors

    client = _get_client()
    cfg = types.GenerateContentConfig(
        system_instruction=system or "You are a meticulous M&A due diligence analyst.",
        max_output_tokens=max_tokens,
    )

    # Retry on transient errors: 429 (rate limit) and 5xx (server overloaded).
    RETRYABLE = {429, 500, 502, 503, 504}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = client.models.generate_content(
                model=config.LLM_MODEL, contents=prompt, config=cfg
            )
            time.sleep(CALL_DELAY_SECONDS)  # be polite to the free tier
            return resp.text
        except errors.APIError as e:
            code = getattr(e, "code", None)
            if code in RETRYABLE and attempt < MAX_RETRIES:
                wait = 15 * attempt  # 15s, 30s, 45s, ...
                print(f"    Transient error {code}. Waiting {wait}s, retry {attempt}/{MAX_RETRIES}...")
                time.sleep(wait)
                continue
            raise
