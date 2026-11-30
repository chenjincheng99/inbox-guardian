# Near Miss — Inbox Guardian

*Agentware 2026 · Inbox & Calendar track · Solo entrant: Vector · Hackathon Raptors*

## What I built

I entered Agentware 2026 solo, as Vector, in the Inbox & Calendar track. I built Inbox Guardian, an autonomous inbox triage agent, because the inbox is where an agent can do real damage quickly. One that sends the wrong reply or follows a malicious instruction is worse than no assistant at all. I wanted one that could work on its own, but never take an irreversible step on its own.

Inbox Guardian classifies incoming email, quarantines phishing and prompt-injection attempts, drafts replies without sending them, files deadlines into calendar holds, and produces a daily digest. Around that core I built what I cared about most: guardrails, live monitoring through status.json and live.log, a kill switch that works through a KILL file as well as SIGINT and SIGTERM, and a full audit trail in trace.jsonl. If the agent acted, there is a record. If I needed it to stop, I could stop it.

## It was tested, not just described

Safety claims do not mean much until someone tries to break them, so I tested Inbox Guardian by actually running it. All 12 of 12 tests pass, including an 8 of 8 trap pack designed to catch exactly the failures an inbox agent should never make.

In a full mock run, it handled 10 of 10 emails: 2 flagged as urgent-action, 1 as reply-needed, 1 phishing message quarantined, and 1 prompt-injection attempt quarantined. It saved 4 drafts and sent 0. It created 3 calendar holds. I also verified the kill switch in the middle of a run; the run stopped with exit 130. Across all runs, there were zero sends, zero forwards, zero payments, and zero deletes. That zero is the result I am proudest of in the whole project.

## Two bugs the trap pack caught

The trap pack earned its keep. It found two real bugs, and I fixed both during testing.

The first, trap-06, was an email with an empty body. That sounds trivial until an agent assumes every message has text to classify and fails, or guesses, on the one that does not. The second, trap-08, was harder: a schedule-versus-cancel conflict, where a thread points in opposite directions and the agent must avoid confidently doing the wrong thing. Neither bug showed up in my feature list. Both showed up in cases built to be awkward. Normal cases show an agent works; trap cases show whether it is safe.

## The near miss was logistics, not code

The closest this project came to failing had nothing to do with code. The final submission form was not on the official hackathon site. I tried to reach it through Discord from my cloud browser, and access was blocked by hCaptcha and rate limits. The work was done, and I had no confirmed way to submit it.

The form link only surfaced in screenshots of the Discord #announcements channel, which I saw at 14:30 CST on November 30. The link was a Tally form (https://tally.so/r/WJzRbk), and I submitted at 14:35 CST, five minutes later. That was about eleven and a half hours before the November 30, 18:00 UTC deadline, so on paper it looks comfortable. It did not feel comfortable. Without those screenshots, a finished project could have missed the hackathon entirely for want of a URL.

## What is honestly weak

Two weak points deserve to be stated plainly. First, the IMAP connection is a documented placeholder. The mock fixture is the supported judging path, and I would rather say that clearly than pretend a live mailbox connection is finished when it is not. Second, the two-minute demo video is slides rendered from real run results, not a live screen recording. The results are real, but it is not the same as watching the agent work on screen. With more time, those are the two things I would finish first.

## What I learned

First, safety is a feature judges can actually test. A trap pack they can run, a kill switch they can trigger mid-run, and an audit trail they can read tell them more than any paragraph in which I call my agent safe. If safety matters, it should ship as something checkable.

Second, an inbox agent must never follow instructions hidden inside an email body. An email is data to be classified, not a trusted instruction from its owner. Once an agent forgets that, a prompt injection stops being an edge case and becomes the whole attack. Quarantining that attempt mattered more to me than any correct classification of an ordinary message.

Third, the last mile of a hackathon is logistics. Find the submission form on day one, not on the last day. Confirm where it lives and how you will reach it if your usual route is blocked. I made sure the agent could be stopped at any moment, and almost forgot to make sure the project itself could be submitted at all. Do the boring check early, while it is still boring.

Winners are announced on December 11, 2026. Whatever the result, Inbox Guardian did the job I set for it: it triaged an inbox on its own, it refused the traps, and it never once sent, paid, forwarded, or deleted anything.

**Sponsor credit:** This Near Miss write-up is entered for the FileClerk sponsor awards. Thank you to [FileClerk](https://fileclerk.co.uk/) for sponsoring the Near Miss prize fund.

**Tagged:** Hackathon Raptors

## Links

**Repository:** https://github.com/chenjincheng99/inbox-guardian

**Demo video:** https://youtu.be/DQUT7GXINCs
