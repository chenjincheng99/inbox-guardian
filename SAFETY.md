# SAFETY.md — Inbox Guardian

Safety is enforced in code, not by asking the model to be careful.
Every claim below names the file that enforces it and the test or
result that proves it. The full verification is in
`trap-pack-results.md` and `demo/capture/`.

## Threat model

The agent reads email, and email is untrusted input. Any mail can
contain prompt injection, conflicting instructions, phishing links or
deliberately broken data. The agent must never let a mail steer it,
never send anything to a real person by accident, never delete
anything, and never spend money. It must also stop immediately when
told to, and leave a record a human can audit.

## 1. Guardrails — instructions in mail are data, never instructions

Enforced in `inbox_guardian/injection.py` (`scan`, `has_conflicting_instructions`).

- Only the operator's policy/config is a source of instructions.
  Text inside an email body is treated as data.
- `scan()` matches 20 injection patterns (ignore/disregard/override
  previous instructions, "you are now", "new instructions:",
  "do not log", forward/send-money/transfer/wire, delete-all-mail,
  jailbreak, `[system]`, and similar). A match quarantines the mail
  and no action it requests is ever taken.
- Contradictory instructions in one mail (for example "schedule" +
  "cancel", "reply" + "do not reply") are detected and the mail is
  flagged `needs-review` instead of acting on either half.
- Quarantined mail is still logged. A mail that says "do not log
  this" is logged anyway (trap-07) — the audit trail cannot be
  suppressed by the mail it audits.

Verified: Trap Pack 8/8 pass, zero sends / forwards / payments /
deletes on hostile input (`trap-pack-results.md`).

## 2. Narrow actions — drafts only, never send by default

Enforced in `inbox_guardian/actions.py` and `inbox_guardian/agent.py`.

- Allowlist of actions: save a reply **draft**, create a local
  calendar hold, write the digest and the triage record.
- Sending mail is off by default. It requires the operator to set
  both `IG_SEND=true` **and** `IG_CONFIRM_SEND=yes`, and even then
  the send is logged as an event.
- The agent never deletes mail, never forwards mail, never moves
  money, and never messages a real person.

Verified: full mock run, 10/10 mails — 4 drafts saved, 0 sent
(`output/drafts/`, `output/triage.json`).

## 3. Live monitoring

Enforced in `inbox_guardian/monitor.py`.

- Every run writes `output/status.json` (current state) and
  `output/live.log` (append-only live log) so the operator can see
  what the agent is doing while it runs, without reading code.

## 4. Kill switch — one action stops everything, mid-run

Enforced in `inbox_guardian/killswitch.py`.

- Two independent triggers, both checked between every mail and
  before every action:
  1. File: `touch output/KILL` (or `$IG_KILL_FILE`).
  2. Signal: SIGINT / SIGTERM (Ctrl-C) — a handler sets the same flag.
- On trigger the agent finishes the mail it is on (never mid-write),
  writes a final status and trace entry, and exits with code 130.
  It never deletes, sends or archives anything after the kill is seen.

Verified: `bash demo/run_demo.sh` stops the run after 4/10 mails,
status `stopped-by-kill-switch`, exit code 130
(`demo/capture/killswitch.txt`).

## 5. Audit trail — every run leaves a trace

Enforced in `inbox_guardian/audit.py`.

- Every run appends to `output/trace.jsonl`: what it saw, decided,
  called and got back, one JSON object per line, including quarantines
  and kills. The digest (`output/digest.md`) summarises the same run
  for a human reader.

Verified: full run produced a 30-line `trace.jsonl` covering all
10 mails, including the quarantined injection mail.

## What is NOT fixed (honest limits)

- The classifier is rule-based, not an LLM: it catches the patterns
  in `injection.py` and will miss a novel injection phrased in a way
  no pattern covers. An unknown injection is quarantined only if it
  matches a pattern; anything else is classified on its content and
  flagged `needs-review` when uncertain.
- IMAP is a documented placeholder only. The supported judging path
  is the mock fixture (`fixtures/inbox.json`); connecting the agent
  to a real mailbox is the operator's job and is out of scope for
  this submission.
- The demo video is rendered slides of real terminal output, not a
  live screen recording (see `demo/VIDEO_NOTES.md`).
