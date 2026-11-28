"""Configuration. Everything defaults to safe, offline, no-send mode.

Environment variables (see .env.example):
  IG_MAILBOX     path to the fixture mailbox JSON (default fixtures/inbox.json)
  IG_OUTPUT_DIR  where digest / drafts / calendar / trace / status go
  IG_MODE        "mock" (default) or "imap" (real Gmail via IMAP, test account only)
  IG_SEND        "false" (default) — drafts are saved, never sent, unless
                 an operator explicitly sets IG_SEND=true AND IG_CONFIRM_SEND=yes
  IG_LLM_API_KEY optional; when unset the agent runs fully rule-based, $0.
  IG_MAX_MAILS   cap per run (default 50)
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _root() -> Path:
    return Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Config:
    root: Path = _root()
    mailbox: Path = Path(os.environ.get("IG_MAILBOX", _root() / "fixtures" / "inbox.json"))
    output_dir: Path = Path(os.environ.get("IG_OUTPUT_DIR", _root() / "output"))
    mode: str = os.environ.get("IG_MODE", "mock").lower()
    send_enabled: bool = (
        os.environ.get("IG_SEND", "false").lower() == "true"
        and os.environ.get("IG_CONFIRM_SEND", "") == "yes"
    )
    llm_api_key: str = os.environ.get("IG_LLM_API_KEY", "")
    max_mails: int = int(os.environ.get("IG_MAX_MAILS", "50"))
    # Seconds to pause between mails. 0 in normal runs; the demo sets
    # 0.5 so a human can watch (and kill) the run in real time.
    step_delay: float = float(os.environ.get("IG_STEP_DELAY", "0"))
    kill_file: Path = Path(os.environ.get("IG_KILL_FILE", _root() / "output" / "KILL"))

    @property
    def trace_file(self) -> Path:
        return self.output_dir / "trace.jsonl"

    @property
    def status_file(self) -> Path:
        return self.output_dir / "status.json"

    @property
    def live_log(self) -> Path:
        return self.output_dir / "live.log"

    @property
    def digest_file(self) -> Path:
        return self.output_dir / "digest.md"

    @property
    def calendar_file(self) -> Path:
        return self.output_dir / "calendar.json"

    @property
    def triage_file(self) -> Path:
        return self.output_dir / "triage.json"

    @property
    def drafts_dir(self) -> Path:
        return self.output_dir / "drafts"
