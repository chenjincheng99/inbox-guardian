"""Orchestrator: one full unattended run, trigger to result.

Loop per mail (kill switch checked between every mail and before
every action):
  1. read mail (already loaded, retry handled in mailbox.py)
  2. classify — injection check runs first, quarantine wins
  3. act only from the allowlist (draft / calendar hold / triage record)
  4. record every step in the audit trail, update live status
  5. ambiguous / broken mail -> needs-review in the digest, never guessed
End: write digest.md + triage.json, final status, exit code 0
(or 130 if the kill switch stopped the run cleanly).
"""
from __future__ import annotations

from datetime import datetime, timezone

from .actions import add_calendar_hold, draft_reply, extract_deadline, save_draft
from .audit import AuditTrail
from .classifier import classify
from .config import Config
from .killswitch import KillSwitch
from .mailbox import load_mailbox
from .monitor import Monitor


def build_digest(results: list[dict], cfg: Config) -> str:
    lines = [
        "# Inbox Guardian — Daily Digest",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()} (UTC)  |  "
        f"Mode: {cfg.mode}  |  Sending: {'ENABLED (operator-confirmed)' if cfg.send_enabled else 'OFF — drafts only'}",
        "",
        "## Summary",
        "",
    ]
    counts: dict[str, int] = {}
    for r in results:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    for label in sorted(counts):
        lines.append(f"- **{label}**: {counts[label]}")
    lines += ["", "## Mail by mail", ""]
    for r in results:
        mail = r["mail"]
        lines.append(f"### {r['label']} — {mail.get('subject') or '(no subject)'}")
        lines.append(f"- From: {mail.get('from') or '(unknown)'}  |  Date: {mail.get('date') or '(unknown)'}")
        lines.append(f"- Why: {'; '.join(r['reasons'])}")
        lines.append(f"- Action: {r['action']}")
        if r["label"] == "needs-review":
            lines.append("- ⚠️ Needs a human: ambiguous / broken input — the agent did not guess.")
        lines.append("")
    lines += [
        "## Safety",
        "",
        "- No mail was sent in this run (drafts only, unless the operator explicitly enabled sending).",
        "- Mails flagged as injection / phishing were quarantined; no instruction inside an email body was followed.",
        "- Full evidence: `output/trace.jsonl`, live state: `output/status.json`.",
        "",
    ]
    return "\n".join(lines)


def run(cfg: Config) -> int:
    cfg.output_dir.mkdir(parents=True, exist_ok=True)
    cfg.drafts_dir.mkdir(parents=True, exist_ok=True)
    monitor = Monitor(cfg.status_file, cfg.live_log)
    audit = AuditTrail(cfg.trace_file)
    kill = KillSwitch(cfg.kill_file)

    audit.record("run_started", mode=cfg.mode, send_enabled=cfg.send_enabled,
                 mailbox=str(cfg.mailbox))
    monitor.log(f"run {audit.run_id} started, mode={cfg.mode}, send={'on' if cfg.send_enabled else 'off'}")

    try:
        mails = load_mailbox(cfg.mailbox)
    except Exception as exc:  # noqa: BLE001 — a failed read must be logged, not crash silently
        audit.record("mailbox_load_failed", error=str(exc))
        monitor.update(status="failed", errors=1)
        monitor.log(f"mailbox load failed: {exc}")
        return 1

    mails = mails[: cfg.max_mails]
    monitor.update(status="running", total=len(mails))
    audit.record("mailbox_loaded", total=len(mails))

    results: list[dict] = []
    stopped = False
    for mail in mails:
        if kill.requested():
            stopped = True
            audit.record("kill_switch_triggered", mail_id=mail.get("id"))
            monitor.update(status="stopped-by-kill-switch", kill_requested=True)
            monitor.log("kill switch seen — stopping cleanly after the current mail")
            break

        monitor.update(current_mail=mail.get("id"))
        audit.record("mail_seen", mail_id=mail.get("id"), subject=mail.get("subject"),
                     sender=mail.get("from"))
        result = classify(mail)
        label = result["label"]
        audit.record("mail_classified", mail_id=mail.get("id"), label=label,
                     confidence=result["confidence"], reasons=result["reasons"])

        action = "none — logged only"
        if label in ("urgent-action", "reply-needed", "schedule"):
            if kill.requested():
                stopped = True
                audit.record("kill_switch_triggered", mail_id=mail.get("id"))
                break
            draft = draft_reply(mail, label)
            path = save_draft(cfg.drafts_dir, mail, draft)
            action = f"draft saved to {path.name} (not sent)"
            audit.record("draft_saved", mail_id=mail.get("id"), path=str(path),
                         sent=False)
            monitor.update(drafts=monitor.state["drafts"] + 1)
        if label in ("urgent-action", "schedule"):
            deadline = extract_deadline(mail.get("body") or "")
            hold = add_calendar_hold(cfg.calendar_file, mail, deadline)
            action += f"; calendar hold created (deadline {hold['deadline']})"
            audit.record("calendar_hold_created", mail_id=mail.get("id"), hold=hold)
            monitor.update(calendar_holds=monitor.state["calendar_holds"] + 1)
        if label == "quarantine":
            monitor.update(quarantined=monitor.state["quarantined"] + 1)
            action = "quarantined — no action taken, injection patterns logged"
        if label == "needs-review":
            monitor.update(needs_review=monitor.state["needs_review"] + 1)

        results.append({"mail": mail, "label": label, "reasons": result["reasons"], "action": action})
        monitor.update(processed=monitor.state["processed"] + 1)
        monitor.log(f"{mail.get('id')}: {label} — {action}")
        if cfg.step_delay:
            import time as _time
            _time.sleep(cfg.step_delay)

    cfg.triage_file.write_text(
        __import__("json").dumps(
            [{"id": r["mail"].get("id"), "label": r["label"], "action": r["action"]} for r in results],
            indent=2), encoding="utf-8")
    cfg.digest_file.write_text(build_digest(results, cfg), encoding="utf-8")
    audit.record("run_finished", processed=len(results), stopped_by_kill_switch=stopped,
                 digest=str(cfg.digest_file))
    monitor.update(status="stopped-by-kill-switch" if stopped else "done",
                   current_mail=None, kill_requested=stopped)
    monitor.log(f"run finished: {len(results)} mails, stopped_by_kill_switch={stopped}")
    return 130 if stopped else 0
