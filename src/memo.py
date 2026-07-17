"""Phase 4: assemble the findings memo into output/diligence_memo.md."""
from datetime import date

from . import config


def build_memo(inventory, gaps, findings_by_ws, red_flags, review=None):
    lines = []
    lines.append("# M&A Due Diligence — Findings Memo")
    lines.append(f"_Generated {date.today().isoformat()}_\n")

    lines.append("## Data Room Inventory")
    for f in inventory:
        lines.append(f"- {f}")
    lines.append("")

    lines.append("## Checklist Gap Scan")
    for g in gaps:
        mark = "PRESENT" if g["present"] else "MISSING"
        lines.append(f"- [{mark}] **{g['item']}** ({g['workstream']}) — {g['note']}")
    lines.append("")

    lines.append("## Findings by Workstream")
    for ws, findings in findings_by_ws.items():
        lines.append(f"### {ws}")
        for f in findings:
            src = ", ".join(f["sources"]) if f["sources"] else "n/a"
            lines.append(f"- **{f['question']}**")
            lines.append(f"  - {f['answer']}  _[Source: {src}]_")
        lines.append("")

    lines.append("## Red Flags")
    lines.append(red_flags)
    lines.append("")

    if review:
        lines.append("## Self-Check (reviewer notes)")
        lines.append("_Automated review of the findings above — items to verify or chase._\n")
        lines.append(review)
        lines.append("")

    config.OUTPUT_DIR.mkdir(exist_ok=True)
    out = config.OUTPUT_DIR / "diligence_memo.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
