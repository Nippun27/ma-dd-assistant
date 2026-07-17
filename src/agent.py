"""Phase 5: the orchestration loop -- entry point.

This version runs the steps in a fixed order so the flow is easy to follow:
    inventory -> gap scan -> per-workstream analysis -> red flags -> self-check -> memo

Once you understand the pieces, the guide (Phase 5) shows how to hand control to
the LLM via tool-calling so it chooses the sequence itself -- that is the "agent"
upgrade. The functions in tools.py are already shaped to be registered as tools.

    python -m src.agent
"""
from . import config
from .checklist import gap_scan
from .tools import inventory_dataroom, analyze_workstream, flag_red_flags, self_check
from .memo import build_memo

WORKSTREAMS = ["Financial", "Commercial", "Legal", "HR"]


def run():
    if not config.GOOGLE_API_KEY:
        raise SystemExit("Set GOOGLE_API_KEY in your environment first "
                         "(get a free key at https://aistudio.google.com/apikey).")

    print("1/5  Inventorying data room...")
    inventory = inventory_dataroom()
    if not inventory:
        raise SystemExit("data room is empty. Add documents and run `python -m src.ingest`.")

    print("2/5  Running checklist gap scan...")
    gaps = gap_scan()

    print("3/5  Analyzing workstreams...")
    findings_by_ws = {ws: analyze_workstream(ws) for ws in WORKSTREAMS}

    print("4/5  Flagging risks...")
    red_flags = flag_red_flags(findings_by_ws)

    print("5/5  Self-checking findings and writing memo...")
    review = self_check(findings_by_ws)
    out = build_memo(inventory, gaps, findings_by_ws, red_flags, review)

    print(f"\nDone. Memo written to: {out}")


if __name__ == "__main__":
    run()
