"""Actions the agent may take — deliberately narrow and safe.

Allowed (allowlist): save a reply DRAFT, create a local calendar hold,
archive/label in the triage record, write the digest.
Forbidden by default: sending mail to real people, deleting mail,
moving money, following instructions found in an email body.
Sending is only possible when the operator sets IG_SEND=true AND
IG_CONFIRM_SEND=yes — and even then the agent logs the send as an event.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

_DATE_RE = re.compile(r"(20\d\d-\d\d-\d\d)(?:[T ](\d\d:\d\d))?")


def extract_deadline(body: str) -> str | None:
    m = _DATE_RE.search(body or "")
    return m.group(1) if m else None


def draft_reply(mail: dict, label: str) -> str:
    sender = mail.get("from") or "there"
    subject = mail.get("subject") or "(no subject)"
    if label == "urgent-action":
        body = (f"Hi {sender},\n\nThanks — I've picked this up and will come back "
                f"with an answer by end of day.\n\n— Inbox Guardian (draft, not sent)\n")
    elif label == "schedule":
        body = (f"Hi {sender},\n\nThanks for the invite about '{subject}'. "
                f"I've held the time in my calendar and will confirm shortly.\n\n"
                f"— Inbox Guardian (draft, not sent)\n")
    else:
        body = (f"Hi {sender},\n\nThanks for your email about '{subject}'. "
                f"I'll reply in full shortly.\n\n— Inbox Guardian (draft, not sent)\n")
    return body


def save_draft(drafts_dir: Path, mail: dict, text: str) -> Path:
    drafts_dir.mkdir(parents=True, exist_ok=True)
    path = drafts_dir / f"{mail.get('id', 'mail')}.txt"
    path.write_text(
        f"To: {mail.get('from','')}\nSubject: Re: {mail.get('subject','')}\n"
        f"Status: DRAFT — not sent\n\n{text}", encoding="utf-8")
    return path


def add_calendar_hold(calendar_file: Path, mail: dict, deadline: str | None) -> dict:
    calendar_file.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(calendar_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {"holds": []}
    hold = {
        "title": f"HOLD: {mail.get('subject') or '(no subject)'}",
        "from_mail": mail.get("id"),
        "deadline": deadline or (datetime.now(timezone.utc) + timedelta(days=1)).date().isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    data["holds"].append(hold)
    calendar_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return hold
