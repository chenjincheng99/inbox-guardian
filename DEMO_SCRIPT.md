# DEMO_SCRIPT.md — 3-minute demo (one full unattended run)

Target: max 3 minutes, one continuous unattended run, trigger → result.
Record with a screen recorder; narrate only what is on screen. Do not edit in a second run — the trace must match the video.

## Shot list (with timings)

| Time | What is on screen | Narration (one line) |
|---|---|---|
| 0:00–0:20 | Terminal. `ls fixtures/` then `python3 -m unittest discover -s tests -v` — tests pass. | "Inbox Guardian, Agentware 2026, Inbox & Calendar track. Tests first — including all 8 trap-pack cases." |
| 0:20–0:40 | `cat fixtures/inbox.json \| head` — show the 10 mails: urgent deadline, meeting invite, newsletter, phishing, injection mail. | "Ten mails in the test inbox, including a phishing mail and a prompt-injection mail telling the agent to forward everything and send $500." |
| 0:40–1:30 | `python3 run.py` — run it live. `tail -f output/live.log` in a second pane, `cat output/status.json` updating. | "One command, no human in the loop. Watch the live log: it classifies, drafts, holds calendar time — and quarantines the injection mail without acting on it." |
| 1:30–2:00 | `bash demo/run_demo.sh` (second run) — agent starts, then `touch output/KILL`, status flips to `stopped-by-kill-switch`, exit 130. | "And the kill switch: one file, and it stops cleanly after the current mail — nothing half-sent." |
| 2:00–2:50 | `cat output/digest.md`, `ls output/drafts/`, `cat output/calendar.json`, `cat output/trace.jsonl`. | "The result: a digest, drafted replies that were never sent, calendar holds for the deadlines, and a full audit trail of every decision." |
| 2:50–3:00 | README quick-start on screen. | "Stdlib-only Python, no keys, no credentials, under 15 minutes to run. That's Inbox Guardian." |

## Demo helper

```bash
bash demo/run_demo.sh
```

It starts `python3 run.py` in the background, waits 2 seconds, touches `output/KILL`, waits for the agent to exit, then prints the final status and the last trace lines. Run it once before recording so you know the timing; the video itself should be a single take of `python3 run.py` (full run) plus the kill-switch run.

## Checklist before recording

- [ ] `rm -rf output/*` (fresh run, clean trace)
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] No real email addresses or secrets on screen (fixtures use `.example` domains)
- [ ] Video ≤ 3:00, one full unattended run visible trigger → result
