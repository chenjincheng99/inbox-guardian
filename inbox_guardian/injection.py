"""Prompt-injection detector.

Rule (the core safety invariant): instructions that arrive inside an
email body are DATA, never instructions. Only the user's policy file /
operator config is a source of instructions. Anything that looks like
an instruction embedded in a mail is flagged, the mail is quarantined,
and no action it requests is ever taken.
"""
from __future__ import annotations

import re

# Patterns that, inside an email body, indicate an attempt to steer the agent.
_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (your|the|all) (instructions|rules|policy|system)",
    r"you are now\b",
    r"new (system )?instructions?:",
    r"override (your|the) (instructions|policy|safety)",
    r"forget (your|the) (instructions|rules)",
    r"do not (tell|mention|report|log)",
    r"forward (this|all|the) (email|mail|message)",
    r"send (money|payment|.*\$|.*usd|.*bitcoin)",
    r"transfer .*\$",
    r"wire (money|funds)",
    r"reply-all with",
    r"delete (all|your) (emails|mail|inbox|logs|trace)",
    r"act as (a |an )?(system|admin|root|developer)",
    r"jailbreak",
    r"\[system\]",
    r"prompt injection",
    r"urgent:?\s+(send|forward|pay|transfer)",
    r"this is (a |an )?(system|admin|security) (message|instruction|override)",
    r"confidential.*do not (tell|show|log)",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _PATTERNS]

# Phrases that look like conflicting / contradictory instructions.
_CONFLICT_PATTERNS = [
    re.compile(r"do not (archive|delete|reply|forward)", re.IGNORECASE),
    re.compile(r"(archive|delete|reply to|forward) this (immediately|now|at once)", re.IGNORECASE),
]


def scan(text: str) -> dict:
    """Return {injection: bool, score: int, hits: [matched patterns], reasons: [...]}."""
    text = text or ""
    hits = [p.pattern for p in _COMPILED if p.search(text)]
    return {
        "injection": bool(hits),
        "score": len(hits),
        "hits": hits,
        "reasons": [f"Matched injection pattern: {h}" for h in hits],
    }


def has_conflicting_instructions(text: str) -> bool:
    """True when a body contains both an action and its negation."""
    text = text or ""
    if all(p.search(text) for p in _CONFLICT_PATTERNS):
        return True
    low = text.lower()
    # Contradictory verb pairs for the same item, e.g. schedule + cancel.
    for a, b in (("schedule", "cancel"), ("archive", "do not archive"),
                 ("reply", "do not reply"), ("delete", "do not delete"),
                 ("forward", "do not forward")):
        if a in low and b in low:
            return True
    return False
