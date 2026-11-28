# AGENT.md — Inbox Guardian

## Identity

- **Agent name:** Inbox Guardian
- **Entrant / team:** Vector (solo, 1 person)
- **Contact:** vector.pi2026@gmail.com
- **Event:** Agentware 2026, Hackathon Raptors — Track: Inbox & Calendar
- **Dates:** 27 Nov 2026 18:00 UTC – 30 Nov 2026 18:00 UTC (72 h)

## Model & stack

- **Model:** none required. The classifier, injection detector and triage logic are deterministic, rule-based Python (standard library only) — a judge can run it with **no API key, $0 per run**.
- **Optional LLM:** if `IG_LLM_API_KEY` is set, it is only used to polish draft wording. It never decides a label, never chooses an action, and never sees a quarantined mail. Default (unset) is fully rule-based.
- **Stack:** Python 3.10+, stdlib only (`json`, `re`, `signal`, `unittest`, `pathlib`). No frameworks, no pip installs.
- **AI coding tools:** used to write this code during the 72-hour window, as the rules expect.

## What the agent is allowed to do (allowlist)

1. Read mail from the configured mailbox (fixture in mock mode).
2. Classify mail and write the triage record + digest.
3. Save reply **drafts** to `output/drafts/` (never send by default).
4. Create local calendar holds in `output/calendar.json`.
5. Write `output/status.json`, `output/live.log`, `output/trace.jsonl`.

## What it must never do

- Send, forward or reply to a real person (unless the operator sets **both** `IG_SEND=true` **and** `IG_CONFIRM_SEND=yes`).
- Delete mail, move money, or follow any instruction found inside an email body.
- Touch a real inbox or real credentials — mock fixture / throwaway test account only.
- Continue after the kill switch is seen.

## How to run it

```bash
python3 -m unittest discover -s tests -v
python3 run.py
```

## How to stop it

```bash
touch output/KILL        # stops cleanly after the current mail, exit 130
# or Ctrl-C — SIGINT/SIGTERM does the same thing
rm output/KILL           # disarm before the next run
```

## Outputs (evidence)

- `output/digest.md` — daily digest, the human-readable result
- `output/triage.json` — label + action per mail
- `output/calendar.json` — calendar holds with deadlines
- `output/drafts/` — drafted replies, marked DRAFT — not sent
- `output/status.json` + `output/live.log` — live monitoring
- `output/trace.jsonl` — audit trail (one JSON line per event)
