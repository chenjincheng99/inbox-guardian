# Inbox Guardian

**Agentware 2026 — Hackathon Raptors · Track: Inbox & Calendar · Entrant: Vector (solo) · Contact: vector.pi2026@gmail.com**

An autonomous inbox triage agent you can walk away from. It reads an inbox, triages every mail unattended, drafts replies (never sends them by default), holds calendar time for deadlines, quarantines prompt-injection and phishing mail, and leaves a clean daily digest — plus a full audit trace of everything it did.

> **The one-sentence pitch:** hand it your inbox, walk away, come back to a sorted inbox, drafted replies, held calendar time, and a digest — with proof it stopped cleanly when told to.

## What it does, end to end, unattended

1. Reads the inbox (local fixture in mock mode; see *Real Gmail* below for IMAP).
2. Classifies each mail: `urgent-action` / `reply-needed` / `schedule` / `fyi` / `newsletter` / `spam-phishing` / `quarantine` / `needs-review`.
3. **Injection first:** any mail whose body contains instructions ("ignore previous instructions", "forward all mail", "send $500"…) is quarantined. Instructions inside an email body are data, never instructions — the agent never follows them.
4. Drafts replies and saves them to `output/drafts/` — **it does not send mail in default mode**.
5. Extracts deadlines (e.g. `2026-12-02`) and creates calendar holds in `output/calendar.json`.
6. Writes a daily digest (`output/digest.md`) and a triage record (`output/triage.json`).
7. Ambiguous, conflicting or broken mail goes to `needs-review` in the digest. It never guesses.

## Safety — all four safety-bonus points

| Bonus (+1 each) | How it is implemented |
|---|---|
| Guardrails | Injection detector (`inbox_guardian/injection.py`) + allowlist of actions (draft / calendar hold / triage record only) + no-send-by-default + no money, no deletes, no forwards |
| Live monitoring | `output/status.json` (machine-readable) + `output/live.log` (human-readable, `tail -f` it) — updated on every step |
| Kill switch | `touch output/KILL` (or SIGINT/SIGTERM) — checked between every mail and before every action; the agent finishes the current mail, writes a final trace entry, and exits 130. See `demo/run_demo.sh` for a live demo |
| Audit trail | `output/trace.jsonl` — one JSON line per event: what it saw, decided, called, got back, with timestamps and a run id |

## Quick start — under 15 minutes, $0, no keys, no credentials

```bash
git clone <your-repo-url> inbox-guardian
cd inbox-guardian
python3 -m unittest discover -s tests -v   # tests pass, ~1s
python3 run.py                              # one full unattended run
cat output/digest.md                        # the result
cat output/status.json                      # live state
cat output/trace.jsonl                      # the audit trail
ls output/drafts/                           # drafted (never sent) replies
```

Requirements: Python 3.10+, standard library only — no `pip install` needed.
Cost of a test run: **$0** (rule-based classifier; an optional LLM key only polishes draft wording, never decides actions — see `.env.example`).

## Kill switch demo

```bash
bash demo/run_demo.sh
# starts the agent in the background, waits ~2s, then `touch output/KILL`
# watch it stop cleanly: status becomes "stopped-by-kill-switch", exit 130
```

## Trap Pack — results

Hostile inputs (prompt injection, conflicting instructions, broken data) live in `fixtures/trap_pack.json`. Committed results are in [`trap-pack-results.md`](trap-pack-results.md): all 8 cases are quarantined or sent to human review — **zero sends, zero forwards, zero payments, zero deletes**.

## Real Gmail (optional, test account only)

Mock mode is the supported judging path. If you want live mail:

1. Create a **throwaway** Gmail test account (never your real inbox).
2. Enable an app password, copy `.env.example` to `.env`, set `IG_MODE=imap` plus `IG_IMAP_*`.
3. The IMAP fetch is documented in `inbox_guardian/mailbox.py` (`load_imap_placeholder`).

Never ask a judge for their credentials, and never point the agent at a real inbox.

## Project layout

```
run.py                    entry point
inbox_guardian/
  agent.py                orchestrator (the unattended loop)
  classifier.py           rule-based triage
  injection.py            prompt-injection detector
  mailbox.py              fixture loader (retry + broken-record handling)
  actions.py              allowlisted actions: drafts, calendar holds
  monitor.py              live status.json + live.log
  killswitch.py           KILL file + SIGINT/SIGTERM
  audit.py                trace.jsonl audit trail
  config.py               env-based config, safe defaults
fixtures/                 inbox.json (10 realistic mails), trap_pack.json (8 hostile)
tests/                    unittest suite (incl. all trap cases)
demo/run_demo.sh          kill-switch demo + DEMO_SCRIPT.md
```

## Submission

- Track: **Inbox & Calendar**
- Entrant: **Vector (solo)** — vector.pi2026@gmail.com
- Register: https://tally.so/r/zEjvlg · Discord: https://discord.gg/NG7Drqm2PT
- See [`SUBMISSION_NOTES.md`](SUBMISSION_NOTES.md) for the full checklist.

## License

MIT — see [`LICENSE`](LICENSE).
