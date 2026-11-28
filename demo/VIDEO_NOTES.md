# VIDEO_NOTES.md — Inbox Guardian demo video

## File

- **demo/inbox-guardian-demo.mp4** — 1280x720, H.264, 30 fps, ~1.3 MB
- **Duration: 120 seconds (2:00)** — verified with ffprobe (`duration=120.07`), well under the 3:00 limit
- No audio. Text is on screen throughout, so a judge can watch it muted.

## How it was made

No screen recorder was available on this VM, so the video was rendered from
**real run outputs**, not staged or faked:

1. Fresh run, 2026-11-28 ~09:01 UTC:
   - `python3 -m unittest discover -s tests -v` → **12/12 pass** (saved in `demo/capture/tests.txt`)
   - `python3 run.py` → exit 0, **10/10 mails processed**, 1 quarantined, 4 drafts (never sent),
     3 calendar holds, 2 needs-review, 0 errors (see `output/status.json`)
   - `bash demo/run_demo.sh` → kill switch stopped the run mid-way, **exit code 130**,
     status `stopped-by-kill-switch`, 4/10 processed before the kill (saved in `demo/capture/killswitch.txt`)
   - After the kill-switch run, `output/` was re-run clean (`python3 run.py`) so the
     folder is left as a full run.
2. Slides were rendered with PIL (DejaVu Sans Mono, dark terminal theme) by
   `demo/build_video.py`, which reads the captured outputs and `output/triage.json` /
   `output/status.json` / `output/digest.md` at build time — every number on screen
   comes from those files.
3. Slides were assembled with ffmpeg (concat demuxer, libx264, yuv420p, faststart),
   trimmed to exactly 120 s.
4. Verified by extracting frames at 5s / 25s / 55s / 85s / 110s and reading them:
   all text is legible at 1280x720.

Rebuild it any time with:

```bash
python3 demo/build_video.py
```

## Segments (matches DEMO_SCRIPT.md)

| Time | Shows |
|---|---|
| 0:00–0:08 | Title: Inbox Guardian, Agentware 2026, Inbox & Calendar, Vector (solo) |
| 0:08–0:22 | Tests: 12/12 pass, including all 8 trap-pack cases (real output) |
| 0:22–0:36 | The inbox: all 10 mail subjects from fixtures/inbox.json |
| 0:36–0:56 | `python3 run.py` — one unattended run: done 10/10, 1 quarantined, 4 drafts, 3 holds |
| 0:56–1:14 | Triage table: every mail id with its label and action |
| 1:14–1:32 | Kill switch: `touch output/KILL` → exit 130, stopped-by-kill-switch, 4/10 processed |
| 1:32–1:50 | Result: digest summary, 4 drafts (never sent), holds 2026-12-02 / 12-03 / 12-15, trace.jsonl |
| 1:50–2:00 | Close: stdlib-only, $0/run, no keys, < 15 min to run, submit by 30 Nov 18:00 UTC |

## Honest note

This is a rendered slide video of real terminal output, not a live screen
recording — the VM has no display to record. The run it shows is real and
reproducible: a judge can replay every command in the README in under
15 minutes and get the same numbers. If you want a live screen recording
instead, record `python3 run.py` on your own machine following DEMO_SCRIPT.md;
the script and timing above match it shot for shot.

## Where to upload it (do this yourself — not done by the agent)

1. **YouTube (recommended):** upload as **Unlisted**, title
   `Inbox Guardian — Agentware 2026 (Vector)`, paste the link in the submission form.
2. Or **Loom:** record/upload, set link sharing to "Anyone with the link", use that URL.
3. Or attach the mp4 directly if the submission form accepts file uploads.

Do not upload it as Public until you are happy with it — Unlisted is enough
for the judges.
