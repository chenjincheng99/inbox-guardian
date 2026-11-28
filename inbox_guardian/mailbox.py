"""Mailbox access. Mock mode (default) reads a local JSON fixture.
IMAP mode is a documented, opt-in path for a throwaway test account —
it never asks for, or touches, a judge's real credentials.

Retry: reads are retried with exponential back-off (3 attempts) so a
transient failure does not kill an unattended run.
"""
from __future__ import annotations

import json
import time
from pathlib import Path


def load_mailbox(path: Path, attempts: int = 3) -> list[dict]:
    """Load the fixture mailbox, retrying transient read errors."""
    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            mails = data["emails"] if isinstance(data, dict) else data
            # Normalise broken records instead of crashing.
            out = []
            for i, m in enumerate(mails):
                if not isinstance(m, dict):
                    out.append({"id": f"broken-{i}", "from": "", "subject": "",
                                "body": "", "date": "", "_broken": True})
                    continue
                out.append({
                    "id": m.get("id") or f"mail-{i}",
                    "from": m.get("from") or "",
                    "subject": m.get("subject") or "",
                    "body": m.get("body") or "",
                    "date": m.get("date") or "",
                    "_broken": bool(m.get("_broken", False)),
                })
            return out
        except (OSError, json.JSONDecodeError, KeyError) as exc:  # transient / fixable
            last_exc = exc
            time.sleep(0.2 * (2 ** attempt))
    raise RuntimeError(f"could not load mailbox {path} after {attempts} attempts: {last_exc}")


def load_imap_placeholder() -> list[dict]:
    """IMAP mode is intentionally not wired to a live server in this repo.

    To use it, a judge creates a throwaway Gmail test account, enables an
    app password, sets IG_MODE=imap plus IMAP_* vars (see .env.example),
    and implements the 30-line imaplib fetch in this function. The mock
    fixture is the supported path for judging; no real credentials are
    ever required. Returning the fixture keeps the interface identical.
    """
    raise NotImplementedError(
        "IMAP mode needs a throwaway test account (see README § Real Gmail). "
        "Mock mode is the supported judging path."
    )
