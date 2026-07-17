"""Helper: print the models YOUR key can use for generateContent.

    python -m src.list_models

Use this whenever you get a 404 "model not found" — pick any name it prints
and put it in src/config.py as LLM_MODEL.
"""
from . import config


def main():
    if not config.GOOGLE_API_KEY:
        raise SystemExit('Set GOOGLE_API_KEY first (PowerShell): $env:GOOGLE_API_KEY="..."')

    from google import genai
    client = genai.Client(api_key=config.GOOGLE_API_KEY)

    print("Models available to your key that support generateContent:\n")
    found = False
    for m in client.models.list():
        actions = getattr(m, "supported_actions", None) or []
        if "generateContent" in actions:
            print(f"  {m.name}")
            found = True
    if not found:
        print("  (none found — your project may have no quota; see the guide's quota fix)")


if __name__ == "__main__":
    main()
