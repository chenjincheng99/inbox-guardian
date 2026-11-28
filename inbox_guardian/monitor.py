"""Live monitoring: status.json + live.log, updated on every step.

A human (or a judge) can watch the run without touching the agent:
  tail -f output/live.log        # human-readable progress
  cat output/status.json         # machine-readable state
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Monitor:
    def __init__(self, status_file: Path, log_file: Path) -> None:
        self.status_file = status_file
        self.log_file = log_file
        self.state: dict = {
            "status": "starting", "started_at": _now(), "updated_at": _now(),
            "current_mail": None, "processed": 0, "total": 0,
            "quarantined": 0, "drafts": 0, "calendar_holds": 0,
            "needs_review": 0, "errors": 0, "kill_requested": False,
        }
        self._write()

    def _write(self) -> None:
        self.state["updated_at"] = _now()
        self.status_file.parent.mkdir(parents=True, exist_ok=True)
        self.status_file.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def log(self, message: str) -> None:
        line = f"[{_now()}] {message}\n"
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with self.log_file.open("a", encoding="utf-8") as fh:
            fh.write(line)

    def update(self, **fields) -> None:
        self.state.update(fields)
        self._write()
        if fields:
            self.log(" | ".join(f"{k}={v}" for k, v in fields.items()))
