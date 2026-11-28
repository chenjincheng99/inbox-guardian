# HANDOFF.md — Shared context for every agent working on Inbox Guardian

This file is the single source of truth for handoff between agents
(Muse, Codex, Claude, Antigravity, and any other agent the user points
at this repo). Read it first, before changing anything. Update it at
the end of your work, commit it, and push it, so the next agent starts
from where you stopped. Do not invent status. Only record what you
verified yourself or what the user told you.

## Project

- **Agentware 2026**, online, Nov 27 18:00 UTC to Nov 30 18:00 UTC.
  Deadline for the final submission: **Nov 30, 2026 18:00 UTC**
  (= Dec 1, 2026 02:00 Beijing time).
- Entrant: **Vector**, solo. Registration email: vector.pi2026@gmail.com.
  Country: United States. Age: 31. Heard about it via Muse.
- Project: **Inbox Guardian**, track **Inbox & Calendar**.
- Repo: https://github.com/chenjincheng99/inbox-guardian (public, MIT).
- Demo video: `demo/inbox-guardian-demo.mp4`, 2:00, 1280x720, no audio.
  Title: `Inbox Guardian — Agentware 2026 (Vector)`. Visibility: Unlisted.

## What it is

Python stdlib-only autonomous inbox triage agent. Reads a fixture/test
inbox, classifies mail, quarantines prompt-injection and phishing
(never follows instructions inside an email body), saves drafts
(never sends by default), extracts deadlines into calendar holds,
produces a daily digest, with guardrails, live monitoring
(`output/status.json` + `output/live.log`), kill switch (KILL file +
SIGINT/SIGTERM), and audit trail (`output/trace.jsonl`).

Judge runbook (under 15 min, $0, no API key):

```bash
python3 -m unittest discover -s tests -v
python3 run.py
cat output/digest.md
bash demo/run_demo.sh   # kill-switch demo
```

## Verified results (2026-11-28, actually run)

- Tests: **12/12 pass**, including all 8 Trap Pack hostile cases.
- Full run: 10/10 mails — 2 urgent-action, 1 schedule, 1 reply-needed,
  1 newsletter, 1 FYI, 1 spam-phishing, 1 quarantine (injection),
  2 needs-review. **4 drafts saved, 0 sent. 3 calendar holds**
  (2026-12-02, 2026-12-03, 2026-12-15).
- Kill switch verified: run stops mid-way, status
  `stopped-by-kill-switch`, exit code 130.
- No secrets in the repo. Only `vector.pi2026@gmail.com` appears,
  in README / AGENT.md / SUBMISSION_NOTES.md.
- IMAP is a documented placeholder only. The mock fixture is the
  supported judging path.

## Status (updated 2026-11-28 22:36 CST)

- [x] Project built and verified
- [x] Agentware registration submitted (Tally, green check, no receipt number)
- [x] Discord: user joined Hackathon Raptors himself (chenjc26, 7,824 members)
- [x] GitHub repo created (public) and code pushed
  - Commits on `main`: seed `b234310`, full `bf0068d`, SAFETY.md `b74eb55`
  - `SAFETY.md` is in the repo (guardrails, kill switch, monitoring, audit)
- [ ] Demo video uploaded to YouTube (Unlisted) — **user is doing this himself**
  under Chenjcheng3@gmail.com. Muse's upload attempt failed because
  Google rejected the saved password for that account. When the video
  link exists, put it here and in `SUBMISSION_NOTES.md`.
- [ ] Final submission — repo link + video link on the Agentware
  submission form before the deadline. The official form link had not
  been published on agentwarehack.com as of 2026-11-28 evening;
  watch Discord #news and agentwarehack.com for it.

## Files to read first

- `README.md` — what it does, how to run it
- `AGENT.md` — model/stack, $0/run, no API key in mock mode
- `SAFETY.md` — safety claims, each tied to the enforcing file and test
- `SUBMISSION_NOTES.md` — what to submit, deadlines, checklist
- `demo/VIDEO_NOTES.md` — how the video was made, upload steps
- `trap-pack-results.md` — Trap Pack results

## Rules for any agent working here

1. Read `HANDOFF.md`, `README.md`, `AGENT.md` and `SAFETY.md` first.
2. Never send mail, message a real person, delete mail, or spend money.
3. Never put secrets, passwords, tokens or personal emails in the repo.
4. Verify before claiming: run the tests and the full run, report
   the actual numbers.
5. When you finish, update the Status section above with the date,
   what you did, what you verified, and what is next. Commit and push.
6. If two agents work at the same time, work on different files and
   pull before you push. One agent at a time on the same file.
