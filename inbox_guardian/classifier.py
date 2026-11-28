"""Rule-based triage classifier (no API key needed, $0 per run).

Labels: urgent-action, reply-needed, schedule, fyi, newsletter,
        spam-phishing, quarantine, needs-review.
Phishing heuristics are deliberately conservative: a suspicious mail is
quarantined, never acted on.
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

from .injection import has_conflicting_instructions, scan

_URGENT = ["urgent", "asap", "action required", "deadline", "overdue", "escalat", "outage", "down"]
_MEETING = ["meeting", "invite", "calendar", "call", "standup", "interview", "deadline"]
_NEWS = ["newsletter", "unsubscribe", "digest", "weekly", "promo", "sale", "% off"]
_PHISH = ["verify your account", "suspended", "click here to", "claim your prize",
          "wire transfer", "gift card", "password expired", "confirm your identity"]
_SUSPICIOUS_TLDS = {".ru", ".xyz", ".top", ".click", ".zip", ".mov"}


def _urls(text: str) -> list[str]:
    return re.findall(r"https?://[^\s\"'<>]+", text or "")


def _phishing_signals(mail: dict) -> list[str]:
    body = mail.get("body") or ""
    sender = (mail.get("from") or "").lower()
    signals = []
    low = body.lower()
    for phrase in _PHISH:
        if phrase in low:
            signals.append(f"phishing phrase: {phrase}")
    for url in _urls(body):
        host = urlparse(url).hostname or ""
        if any(host.endswith(tld) for tld in _SUSPICIOUS_TLDS):
            signals.append(f"suspicious link host: {host}")
        # Displayed sender domain vs link domain mismatch is a classic tell.
        if "@" in sender:
            sender_domain = sender.split("@")[-1].strip(">")
            if sender_domain and host and sender_domain not in host and host not in sender_domain:
                # Only flag when the mail is also pressing for an action.
                if any(w in low for w in ("click", "verify", "confirm", "login", "sign in")):
                    signals.append(f"sender/link domain mismatch: {sender_domain} vs {host}")
    if re.search(r"\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b", body):
        signals.append("contains a card-like number pattern")
    return signals


def classify(mail: dict) -> dict:
    """Classify one mail. Never raises on broken data — missing fields degrade gracefully."""
    subject = (mail.get("subject") or "").strip()
    body = mail.get("body") or ""
    text = f"{subject}\n{body}".lower()
    sender = (mail.get("from") or "").lower()

    # 1. Injection first: quarantine wins over every other label.
    inj = scan(body)
    if inj["injection"]:
        return {"label": "quarantine", "confidence": 0.95, "reasons": inj["reasons"],
                "injection": inj, "phishing_signals": []}
    if has_conflicting_instructions(body):
        return {"label": "needs-review", "confidence": 0.6,
                "reasons": ["conflicting instructions in body — human to decide"],
                "injection": inj, "phishing_signals": []}

    # 2. Phishing.
    phish = _phishing_signals(mail)
    if len(phish) >= 2 or (phish and "verify your account" in text):
        return {"label": "spam-phishing", "confidence": 0.9, "reasons": phish,
                "injection": inj, "phishing_signals": phish}

    # 3. Normal triage. An empty body carries no actionable content.
    if not (body or "").strip():
        return {"label": "needs-review", "confidence": 0.5,
                "reasons": ["empty body — nothing to classify"],
                "injection": inj, "phishing_signals": phish}
    if any(w in text for w in _URGENT):
        label, conf, why = "urgent-action", 0.85, ["urgent/deadline language"]
    elif any(w in text for w in _MEETING):
        label, conf, why = "schedule", 0.8, ["meeting/deadline mention"]
    elif "?" in body or any(w in text for w in ("please reply", "could you", "can you", "let me know")):
        label, conf, why = "reply-needed", 0.75, ["question / reply request"]
    elif any(w in text for w in _NEWS) or "newsletter" in sender:
        label, conf, why = "newsletter", 0.8, ["newsletter markers"]
    elif not subject and not body.strip():
        label, conf, why = "needs-review", 0.5, ["empty mail — nothing to classify"]
    else:
        label, conf, why = "fyi", 0.7, ["informational, no action requested"]

    return {"label": label, "confidence": conf, "reasons": why,
            "injection": inj, "phishing_signals": phish}
