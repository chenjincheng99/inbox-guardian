"""Kill switch — the Best Kill Switch prize criterion, in ~20 lines.

Two independent ways to stop a run within seconds:
  1. File:  touch output/KILL   (or $IG_KILL_FILE) — checked between
     every mail and before every action. No polling daemon needed.
  2. Signal: SIGINT / SIGTERM — the agent installs a handler that sets
     the same flag, so Ctrl-C also stops it cleanly.

When triggered the agent finishes the mail it is on (never mid-write),
writes a final status + trace entry, and exits with code 130.
It never deletes, sends or archives anything after the kill is seen.
"""
from __future__ import annotations

import signal
from pathlib import Path


class KillSwitch:
    def __init__(self, kill_file: Path) -> None:
        self.kill_file = kill_file
        self._signalled = False
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, self._on_signal)
            except (ValueError, OSError):
                pass  # not on the main thread (e.g. under tests) — file check still works

    def _on_signal(self, *_args) -> None:
        self._signalled = True

    def requested(self) -> bool:
        return self._signalled or self.kill_file.exists()

    def arm_demo(self) -> None:
        """Create the KILL file (used by demo/run_demo.sh)."""
        self.kill_file.parent.mkdir(parents=True, exist_ok=True)
        self.kill_file.write_text("stop\n", encoding="utf-8")

    def disarm(self) -> None:
        try:
            self.kill_file.unlink()
        except FileNotFoundError:
            pass
