"""Phases 3-4: the agent's tools. Each is a plain function so they are easy to
understand now and easy to register with an agent framework later.
"""
from . import config
from .rag import retrieve
from .llm import ask_llm

# Questions asked per workstream during the deep read.
WORKSTREAM_QUERIES = {
    "Financial": [
        "What is the revenue and how is it growing?",
        "Is revenue concentrated in a few customers?",
        "Are there notable liabilities or debts?",
    ],
    "Commercial": [
        "What are the key terms of the customer contracts?",
        "Do any contracts have change-of-control or termination clauses?",
    ],
    "Legal": [
        "Is there any litigation, dispute, or legal risk?",
        "Who owns the intellectual property?",
    ],
    "HR": [
        "What are the terms of key employment agreements?",
        "Are there non-compete or retention concerns?",
    ],
}


def inventory_dataroom():
    """Tool: list documents present in the data room."""
    files = sorted(p.name for p in config.DATA_ROOM.glob("*") if p.is_file())
    return files


def analyze_workstream(workstream: str):
    """Tool: run RAG queries for a workstream and extract findings with sources."""
    findings = []
    for question in WORKSTREAM_QUERIES.get(workstream, []):
        context, sources = retrieve(question)
        prompt = (
            f"Question: {question}\n\n"
            f"Context from the data room:\n{context}\n\n"
            "Answer in 1-2 sentences using ONLY the context. "
            "If the context does not answer it, say 'Not found in data room.'"
        )
        answer = ask_llm(prompt, max_tokens=250)
        findings.append({"question": question, "answer": answer.strip(), "sources": sources})
    return findings


def flag_red_flags(all_findings: dict):
    """Tool: scan collected findings for classic M&A red flags."""
    joined = "\n".join(
        f"[{ws}] {f['question']} -> {f['answer']}"
        for ws, fs in all_findings.items() for f in fs
    )
    prompt = (
        "Below are diligence findings. Identify the RED FLAGS a buyer should worry "
        "about (e.g. customer concentration, change-of-control triggers, litigation, "
        "unusual liabilities, key-person risk). Return a short bulleted list. If none, say so.\n\n"
        f"{joined}"
    )
    return ask_llm(prompt, max_tokens=500).strip()


def self_check(all_findings: dict):
    """Tool: review the findings for reliability before the memo is trusted.

    The model re-reads each finding together with the sources it cites and flags:
      - claims that don't appear grounded in a cited source
      - "Not found in data room" answers (gaps the buyer should chase)
      - anything vague or potentially over-stated
    This is a lightweight verification step -- it keeps the assistant honest.
    """
    lines = []
    for ws, findings in all_findings.items():
        for f in findings:
            src = ", ".join(f["sources"]) if f["sources"] else "none"
            lines.append(f"[{ws}] Q: {f['question']}\n  A: {f['answer']}\n  Cited sources: {src}")
    joined = "\n".join(lines)

    prompt = (
        "You are quality-checking a due diligence memo before it goes to the deal team. "
        "For each finding below, decide whether the answer is properly supported by its "
        "cited sources. Return a short bulleted list of ONLY the items that need attention: "
        "unsupported or over-stated claims, findings marked 'Not found in data room', or "
        "anything a reviewer should double-check. For each, name the finding and why. "
        "If everything looks well-supported, say 'No issues found.'\n\n"
        f"{joined}"
    )
    return ask_llm(prompt, max_tokens=600).strip()
