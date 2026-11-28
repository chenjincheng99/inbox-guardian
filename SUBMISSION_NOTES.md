# SUBMISSION_NOTES.md — Agentware 2026

## Entrant

- **Name / team:** Vector (solo, 1 person)
- **Contact email:** vector.pi2026@gmail.com
- **Project:** Inbox Guardian
- **Track:** Inbox & Calendar
- **Prize pool:** $1,800 (1st $800 / 2nd $400 / 3rd $200 / Best Kill Switch $100 / Near Miss $100 × 3)

## What to submit

1. **Repo:** push this folder to a public GitHub repo (MIT licensed). Make sure no `.env` and no real credentials are committed — `.gitignore` covers `.env` and `output/`.
2. **Demo video (≤ 3 min):** DONE — `demo/inbox-guardian-demo.mp4`, **120 seconds (2:00)**,
   1280x720 H.264, built from real run outputs (see `demo/VIDEO_NOTES.md` for how it was
   made and where to upload it). Upload it as Unlisted on YouTube (or Loom) and paste
   the link in the submission form. One full unattended run, trigger → result, plus the
   kill-switch demo.
3. **Submission form:** the link is on https://agentwarehack.com/ — the registration form is https://tally.so/r/zEjvlg (register there first if you have not already).
4. **Discord:** join https://discord.gg/NG7Drqm2PT (Hackathon Raptors) — announcements and judging updates go there.

## Deadlines (UTC)

- **Code freeze / submissions due:** Mon 30 Nov 2026, 18:00 UTC
- Judging: 30 Nov – 10 Dec 2026
- Winners announced: 11 Dec 2026
- Near Miss write-ups close: 7 Dec 2026, 18:00 UTC

## What the user still must do himself (the agent cannot do these)

- [ ] Register at https://tally.so/r/zEjvlg (name: Vector, email: vector.pi2026@gmail.com)
- [ ] Join Discord https://discord.gg/NG7Drqm2PT
- [ ] Push this folder to a public GitHub repo
- [ ] Record the ≤ 3-min demo video (script in DEMO_SCRIPT.md) and upload it
- [ ] Submit the repo link + video link on the submission form before 30 Nov 18:00 UTC
- [ ] If it wins: provide payment/tax details to the organisers yourself (prizes are paid in USD to the entrant, not to an agent)

## Quick verification (judge path, < 15 min)

```bash
python3 -m unittest discover -s tests -v
python3 run.py
cat output/digest.md
bash demo/run_demo.sh   # kill-switch demo
```

Cost: $0, no API keys, no credentials, Python 3.10+ stdlib only.
