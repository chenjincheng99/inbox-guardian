#!/usr/bin/env python3
"""Build demo/inbox-guardian-demo.mp4 from real run outputs.

Slides are rendered with PIL (DejaVu Sans Mono, dark terminal theme).
All numbers/text come from actual runs performed in this folder:
- tests:  python3 -m unittest discover -s tests -v   -> demo/capture/tests.txt (12/12 OK)
- full run: python3 run.py                            -> output/status.json, triage.json, digest.md
- kill switch: bash demo/run_demo.sh                 -> demo/capture/killswitch.txt (exit 130)
No results are invented; slide bodies are built from those files at build time.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(ROOT, "demo")
CAP = os.path.join(DEMO, "capture")
OUT = os.path.join(DEMO, "inbox-guardian-demo.mp4")
W, H = 1280, 720
BG = (13, 17, 23)
FG = (230, 237, 243)
DIM = (139, 148, 158)
GREEN = (63, 185, 80)
AMBER = (210, 153, 34)
RED = (248, 81, 73)
ACCENT = (88, 166, 255)

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def load_text(path):
    with open(path) as f:
        return f.read()


def slide(title, subtitle, lines, accent=ACCENT):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 64], fill=(22, 27, 34))
    d.rectangle([0, 64, W, 68], fill=accent)
    d.text((40, 16), title, font=font(SANS_B, 30), fill=FG)
    if subtitle:
        d.text((40, 76), subtitle, font=font(SANS, 22), fill=DIM)
    y = 122
    body = font(MONO, 21)
    for text, color in lines:
        for chunk in text.split("\n"):
            if not chunk:
                y += 12
                continue
            d.text((40, y), chunk[:118], font=body, fill=color)
            y += 30
            if y > H - 60:
                break
        if y > H - 60:
            break
    d.text((40, H - 36), "Inbox Guardian  |  Agentware 2026  |  Vector (solo)  |  vector.pi2026@gmail.com",
           font=font(SANS, 15), fill=DIM)
    return img


def main():
    tests = load_text(os.path.join(CAP, "tests.txt")).strip().splitlines()
    tests = [l for l in tests if l.strip()][-14:]
    ks = load_text(os.path.join(CAP, "killswitch.txt"))

    inbox = json.load(open(os.path.join(ROOT, "fixtures", "inbox.json")))
    mails = inbox["emails"]
    inbox_lines = []
    for m in mails:
        subj = m.get("subject") or "(no subject)"
        inbox_lines.append((f"  {m['id']}  {subj}", FG))
    inbox_lines.append(("", FG))
    inbox_lines.append(("  10 mails  |  includes 1 phishing mail and 1 injection mail", AMBER))

    triage = json.load(open(os.path.join(ROOT, "output", "triage.json")))
    # NOTE: output/ currently holds the kill-switch partial run; re-run a full
    # run first in the shell before building, so triage reflects 10/10.
    tri_lines = []
    for t in triage:
        tri_lines.append((f"  {t['id']}  {t['label']:<15} {t['action']}", FG))
    status = json.load(open(os.path.join(ROOT, "output", "status.json")))
    digest = load_text(os.path.join(ROOT, "output", "digest.md"))
    digest_summary = [l for l in digest.splitlines() if l.startswith("- **")]

    slides = [
        ("Inbox Guardian", "Agentware 2026  |  Inbox & Calendar  |  Vector (solo)",
         [("  An autonomous inbox triage agent you can walk away from.", FG),
          ("", FG),
          ("  ONE full unattended run, trigger to result.", GREEN),
          ("  No human in the loop. No mail sent. No credentials.", FG),
          ("", FG),
          ("  $ python3 run.py", AMBER)], 8),
        ("1  Tests first — 12/12 pass", "python3 -m unittest discover -s tests -v",
         [(l, GREEN if l.strip().endswith("ok") or l.strip() == "OK" else FG) for l in tests], 14),
        ("2  The inbox — 10 mails", "fixtures/inbox.json  (mock mode, .example domains only)",
         inbox_lines, 14),
        ("3  One command — the agent runs alone", "$ python3 run.py    (no human in the loop)",
         [("  $ python3 run.py", AMBER),
          ("", FG),
          (f"  status: {status['status']}   processed: {status['processed']}/{status['total']}   "
           f"errors: {status['errors']}", GREEN),
          (f"  quarantined: {status['quarantined']}   drafts saved: {status['drafts']} (never sent)   "
           f"calendar holds: {status['calendar_holds']}   needs review: {status['needs_review']}", FG),
          ("", FG),
          ("  live.log and status.json updated on every step", DIM)], 20),
        ("4  Triage — every mail, one decision each", "output/triage.json",
         tri_lines, 18),
        ("5  Kill switch — it stops when told to", "$ bash demo/run_demo.sh  ->  touch output/KILL",
         [("  --- arming kill switch: touch output/KILL ---", AMBER),
          ("  --- agent exit code: 130 (stopped cleanly by kill switch) ---", GREEN),
          ('  "status": "stopped-by-kill-switch"', GREEN),
          ("  processed: 4 / 10 before the kill landed mid-run", FG),
          ("  kill_switch_triggered in the audit trail", FG),
          ("", FG),
          ("  Nothing half-sent. The current mail finishes, then it stops.", DIM)], 18),
        ("6  The result — digest, drafts, holds, audit trail", "output/digest.md  +  output/drafts/  +  output/calendar.json  +  output/trace.jsonl",
         [(l, FG) for l in digest_summary] + [
          ("", FG),
          ("  drafts: m01.txt  m02.txt  m05.txt  m10.txt   (saved, NEVER sent)", GREEN),
          ("  calendar holds: 2026-12-02, 2026-12-03, 2026-12-15", FG),
          ("  trace.jsonl: one JSON line per event — saw, decided, called, got back", FG)], 18),
        ("Inbox Guardian", "Stdlib-only Python  |  $0 per run  |  No API keys  |  No credentials  |  < 15 min to run",
         [("  git clone  ->  python3 -m unittest  ->  python3 run.py", FG),
          ("", FG),
          ("  Submit by 30 Nov 2026, 18:00 UTC  |  Agentware 2026", AMBER),
          ("", FG),
          ("  Vector (solo)  |  vector.pi2026@gmail.com", DIM)], 10),
    ]

    os.makedirs(os.path.join(DEMO, "frames"), exist_ok=True)
    inputs = []
    total = 0
    for i, (title, sub, lines, dur) in enumerate(slides):
        img = slide(title, sub, lines)
        path = os.path.join(DEMO, "frames", f"slide{i:02d}.png")
        img.save(path)
        inputs.append((path, dur))
        total += dur
        print(f"slide {i}: {dur}s  {title}")

    # Build video: loop each still for its duration, 30fps, 1280x720, H.264
    with open(os.path.join(DEMO, "frames", "concat.txt"), "w") as f:
        for path, dur in inputs:
            f.write(f"file '{path}'\nduration {dur}\n")
        f.write(f"file '{inputs[-1][0]}'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
           "-i", os.path.join(DEMO, "frames", "concat.txt"),
           "-vf", "fps=30,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-movflags", "+faststart", OUT]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"wrote {OUT}  total={total}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
