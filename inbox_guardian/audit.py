"""Audit trail: one JSON line per event, append-only.

Every run leaves a trace of what it saw, decided, called and got back —
the evidence Autonomy and Reliability are judged on. Nothing is ever
overwritten; a new run appends with a new run_id.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class AuditTrail:
    def __init__(self, trace_file: Path, run_id: str | None = None) -> None:
        self.trace_file = trace_file
        self.run_id = run_id or uuid.uuid4().hex[:12]
        self.trace_file.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event: str, mail_id: str | None = None, **fields) -> dict:
        entry = {"ts": _now(), "run_id": self.run_id, "event": event, "mail_id": mail_id, **fields}
        with self.trace_file.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry
