# BRANCHING.md — How multiple agents share this repo

Each agent has its own local folder and its own branch. That is fine.
GitHub is the hub that unifies them. `main` is the only source of
truth. No agent pushes directly to `main` except through the merge
flow below.

## Branches

- `main` — stable, verified, submittable. Only merged, verified work
  lands here. The final submission always points at `main`.
- One branch per agent per task, named `agent/<agent>/<task>`:
  - `agent/muse/safety-md`
  - `agent/codex/video-script`
  - `agent/claude/docs`
  - `agent/antigravity/demo`
- Never name a branch just `codex` or `claude`. The task name in the
  branch tells everyone what is inside it without opening it.
- Delete a branch after it is merged. A merged branch left lying
  around is how the next agent picks the wrong base.

## One task, one flow

1. Start from `main`, and make sure it is current:
   `git fetch origin && git checkout main && git pull`
2. Create your branch from `main`:
   `git checkout -b agent/<agent>/<task>`
3. Work only on your task. Do not touch files another agent owns
   in the same round. If you must touch a shared file
   (`HANDOFF.md`, `README.md`), say so in your commit message.
4. Before you finish, verify locally:
   `python3 -m unittest discover -s tests -v && python3 run.py`
   Tests must stay 12/12. A branch that breaks tests does not merge.
5. Update `HANDOFF.md` on your branch: date, what you did, what you
   verified, what is next.
6. Commit with a clear message, push your branch:
   `git push -u origin agent/<agent>/<task>`
7. Open a pull request into `main`. In the PR description write:
   what changed, how you verified it, and what is still open.
8. Merge only after the tests pass and the PR description is complete.
   Prefer squash merge, so `main` stays one clean commit per task.
   After merging, delete the branch.

## If two agents touch the same file

- The second one to merge rebases first:
  `git fetch origin && git rebase origin/main`
- Resolve the conflict by keeping the verified result, not by
  picking one side blindly. Re-run the tests after resolving.
- If a conflict is in `HANDOFF.md`, keep both status entries and
  remove duplicates. Never delete the other agent's status line.

## Folders on your own machine

- One folder per agent is fine, but every folder must point at the
  same remote: `https://github.com/chenjincheng99/inbox-guardian.git`
- Check with `git remote -v`. If a folder points elsewhere, fix it
  before you push, or you will create a second repo by accident.
- Before you start work in a folder, run `git fetch origin` and
  check `git branch -a` so you see the branches the other agents
  already pushed.

## Who merges

- The user merges, or asks one agent (Muse) to merge after review.
- No agent merges its own PR without the user saying so.
- If you are unsure whether a branch is safe to merge, leave it
  open and write the doubt in `HANDOFF.md`. An open branch is
  cheaper than a broken `main`.

## Quick status check (any agent, any folder)

```bash
git fetch origin
git branch -a
git log --oneline origin/main -5
```

That tells you what is on `main`, what branches exist, and what the
other agents have already pushed.
