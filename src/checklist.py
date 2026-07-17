"""Phase 2: the standard DD checklist + a gap scan.

Each item maps to a workstream and a retrieval query used to check presence.
"""
from .rag import retrieve
from .llm import ask_llm

CHECKLIST = [
    {"item": "Financial statements",      "workstream": "Financial",  "query": "revenue, profit, financial statements, balance sheet"},
    {"item": "Capitalization table",      "workstream": "Financial",  "query": "cap table, shareholders, equity ownership, shares outstanding"},
    {"item": "Material customer contracts","workstream": "Commercial", "query": "customer contract, terms, termination, change of control"},
    {"item": "Intellectual property",     "workstream": "Legal",      "query": "patents, trademarks, intellectual property, IP ownership"},
    {"item": "Litigation / disputes",     "workstream": "Legal",      "query": "litigation, lawsuit, legal dispute, claims"},
    {"item": "Employment agreements",     "workstream": "HR",         "query": "employment agreement, key employees, compensation, non-compete"},
]


def gap_scan():
    """For each checklist item, ask the LLM whether the retrieved context covers it.

    Returns list of dicts: {item, workstream, present (bool), note}.
    """
    results = []
    for entry in CHECKLIST:
        context, sources = retrieve(entry["query"])
        prompt = (
            f"Due diligence checklist item: '{entry['item']}'.\n\n"
            f"Retrieved from the data room:\n{context}\n\n"
            "Does the data room appear to contain information for this item? "
            "Answer strictly as: YES or NO, then a one-sentence reason."
        )
        answer = ask_llm(prompt, max_tokens=120)
        present = answer.strip().upper().startswith("YES")
        results.append({
            "item": entry["item"],
            "workstream": entry["workstream"],
            "present": present,
            "note": answer.strip(),
            "sources": sources,
        })
    return results
