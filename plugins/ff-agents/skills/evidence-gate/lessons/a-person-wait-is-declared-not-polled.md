---
name: a-person-wait-is-declared-not-polled
description: "Never hand a person a machine step you or the harness's own tools can do: closing or opening Unity (a person's editor on a main clone included: close it cleanly, do the work, reopen it), git commands, copying files, an installer rerun or a daemon update (the ops worker). A person is asked only for what the rules reserve. A worker that needs a person to act (reboot, log in, decide, approve, hand over a secret) declares it with FF Factory's waiting_on_person tool, names who and what in its report and its 'wNNN: still open:' line, and ends its turn. It never polls for a person with wake_me: a pending check-in makes the ledger show the request Working. A wait on a machine or a job that must outlive the turn is a harness timer (wake_me, blocked_on, set_timer), never a background shell loop, sleep loop, nohup, & or Monitor: the process ends at an idle reap, a sandbox release or a portal deploy, and the loop with it (w1106). An approval ask gives each change its own section (before step by step, after, the problem, the file, method and old and new value, what does not change) and a before/after pair cropped to the difference and ringed, checked by approval_ask.py check."
date: 2026-10-10
---

# A wait on a person is declared, never polled

**First, check that a person is really needed (w855, w935).** Never hand a person a machine step you, the
harness's tools or the ops worker can do. That covers closing or opening Unity, git commands, copying a file or a
save, and an installer rerun. A person is asked only for what the rules reserve to them: approvals, design decisions,
spending, publishing, and admin acts that need their own words (money, deleting, releases, app settings, a secret), or
a physical act (reboot, login). The wider rule, for anything you would call impossible or hand back (w1287: a Claude
Design project "can't" be made while Ben's m5 was signed in to claude.ai): [research the route, then try it or file
it](research-the-route-before-you-say-cant.md).

- **An editor open on a project you must change** (your sandbox's, or a machine's main clone, a person's own project
  folder included): you close it cleanly, do the work, and reopen it if a person was using it. Save its scenes first
  (`EditorSceneManager.SaveOpenScenes()` through the bridge), or copy the unsaved scene files to a backup folder and
  say where. Then quit it (`mcp__machine__unity stop` in a sandbox; elsewhere `EditorApplication.Exit(0)` through the
  bridge, or `osascript -e 'tell application "Unity" to quit'`; editor-ops `references/recovery.md`), poll until its
  process is gone, change the project, and relaunch it on the same project path. An open editor is a step in your list,
  not a stop sign and not a question for the person. The brief's "leave Unity closed, or say if it was open" means:
  close it if it was open, and say it was.
- **Machine steps** (git, copying, installers) go to the tools: the ops worker (`ops_worker machine_update`, or `send`;
  docs/ops-worker.md); a worker's own ssh is refused since w7344. An installer rerun, a daemon update or a reinstall is the ops worker's, not Ben's or
  lothsahn's. "Update the machines" means every machine's daemon through it, installers included.
- **When the harness itself blocks the step** (the guard refuses a path or a tool; a machine's main clone is open to a
  worker only when its request carries the `main_clone` grant its person's orchestrator set, w936, editor-ops): say which tool refused what, and
  hand that step to the requester's orchestrator (a `decide_work` note) for the ops worker. Never write "what Ben
  needs to do" with commands for him to run (w934).

Quotes. lothsahn, 2026-10-10 (from w847, where the dispatcher asked Ben to rerun biscuit's installer): "don't ask ben
to run installers.  Update your instructions.  Stop doing that.  When we say update the machines, do the update,
including installers if necessary". Ben, 2026-10-10 (w935, from w934, where worker b384063a found Unity open on his m5
main clone and stopped with "What Ben needs to do: close Unity... then tell me", git commands included): "Dude, why are
you telling me to close Unity? You can close Unity. There's tons of instructions on how to manage Unity instances. I
can't believe I'm still having to tell you this. The workers are opening and closing and doing whatever they want with
Unity all the time, so I'm sure they can handle it." A tool's refusal ("its sandbox count comes from its installer")
points at the step to send, not at a question. The dispatcher hands the step to the requester's orchestrator in a
`decide_work` note; an orchestrator calls the tool in any turn. Only then declare the wait, below.

**Rule.** When only a person can move you on (they must reboot or log in to a computer, decide,
approve, hand over a secret), call `mcp__machine__waiting_on_person` with `who` and `what`, then end
your turn with a report that names the same person and action and carries a
`wNNN: still open: waiting on <Name> to <do what>` line. The ledger then shows the request
**Waiting on input (on <Name>)**. A `wake_me` check-in is for machines and jobs (CI, a build, an
import); you may set one as a fallback, but never instead of the declaration. Your next message
ends the declaration, so declare again if a person is still needed. A daemon too old to offer the
tool: say it in the still-open line ("(a person)", "waiting for Ben to …"); the ledger reads that
as a backstop.

**Why.** 2026-10-08 (w691, from w665, Ben's Mac GPU page fault): from 01:52 UTC worker d558ba14
needed Ben to reboot and log in to the m3 (FileVault). It set `wake_me` check-ins of 2 h and 6 h and
reported "w665: still open: m3 reboot and login (a person), …". The ledger counts a worker with a
pending check-in as Working, so w665 read Working for about 10 hours while nobody could act and Ben
did not know he was needed. Check-ins are Working on purpose (the worker comes back by itself); a
person does not come back because a timer fired.

**How to apply.**

- Before a `still open:` line that names a person, a computer's physical state or a login, the
  declaration comes first, then the report.
- Waiting on CI, a build, a lock or another request is not this: use the check-in or a
  dispatcher-set blocker (`decide_work block`). The test: would a timer change who must act next?
  If not, it is a person.
- Dispatcher and orchestrators: a worker's report with such a line and no declaration is a worker to
  correct, not a Working request to leave.
- FF Factory side: `docs/orchestrators.md`, "Waiting, Queued, Blocked" (`waiting_on_person`,
  `personWaitIn`).

## Never ask a person what they already answered (w1812)

**Rule.** Before you ask a person anything (a worker's `waiting_on_person`, the dispatcher's `decide_work ask`, an
orchestrator's `ask_person` or relayed `[needs you]`), read the request's notes and log, and those of the other requests
the same worker holds. An answer of theirs given after the question was raised is the answer: use it, pass it on, and do
not ask again. One question that shows on several requests is asked once, and the answer on one is the answer on all.

**Why.** 2026-10-22: worker c28c5061 held w1767 (circuit markers in normal view) and w1768 (the circuit alt mode) and
asked one set of four design questions. They showed as Waiting on input on both. Ben answered on w1767, then was asked
the same four on w1768: "i already answered this why are you asking me in the waiting on input for this still". Earlier,
2026-10-15, w1182 (fog of war): an orchestrator re-asked a stale `[needs you]` from a stopped worker that Ben had already
answered: "i already said it looks good and asked for the fog to be a blueish not just grey".

**How to apply.**

- Before you ask, open the request (`read_work wNNN`, `list_work` with its id) and its worker's other requests. Look
  for a note by that person dated after the question.
- A worker declaring for one of several requests names it (`waiting_on_person` `request`). A question for all of them is
  one declaration with no request, never one per request.
- A `[needs you]` that says "waits on wNNN too" is ONE question: ask it once and record the answer on the request it
  came on.
- FF Factory enforces it since w1812: one `[needs you]` per shared question; an answer on any of those requests answers
  all of them; no `[needs you]` when the answer is already logged; `ask_person` and `decide_work ask` refuse a repeat once,
  with the person's words (ff-factory `docs/orchestrators.md`, "Questions for a person"). A refusal from them is the
  answer: pass it on.
- FF Factory also refuses `waiting_on_person` and `ask_person` when the person's own notes on the request, of any date,
  may settle the question (w2756: "lothsahn's notes may settle question 1 of 1", "their note of <time> may settle it").
  Read the note it names before the first call, not after the refusal. If it answers, act on it. If it leaves something
  open, call again with `decided_override` saying what the note leaves open for each question. Never send the same
  call again. Measured 2026-11-16 20:00 to 2026-11-17 04:00 UTC (w4495, portal journal): six such refusals, two of
  them workers' `waiting_on_person` (w4359, w4431) and four orchestrators' `ask_person` (w4334, w4431, w2895 twice). On
  w4431 the worker and then its orchestrator were refused on the same note of Ben's.

## Never file or propose what a person decided against (w7316)

**Rule.** Before you file work (`request_work`, `hand_up_requests`) or propose it in a report or a question, search the
request's notes and log and those of its predecessors (the requests it names, a parent's dropped follow-ups) for an
earlier decision against it, and read the "Decided against earlier" lines `read_work` shows. An orchestrator that hears
its person decline something in chat ("don't file that", an `ask_person` answer of "don't do X") records it with
`record_decline` (what, the request it came from, open or closed, and their words). `request_work` refuses a filing whose
title matches the person's decline and shows their words and date; file it only when their own words in this turn ask
for it, with `override_decline` quoting them.

**Why.** On 2026-11-30 at about 17:15 UTC lothsahn decided not to file w6780's leftover follow-up ("move one big flying
station's buildings in parallel"). w6780 was closed, so no `file_follow_ups` drop recorded it; seven hours later the
orchestrator filed the same idea as w7302 from a new profile's ranking, and the overlap check named w6780 only as
"related". lothsahn: "I thought we decided not to do w7302. Doesn't that add a lot of complexity?" Earlier, on w6599, a
worker proposed what an earlier decision had settled: "we already said we wanted the saves not to use the default save
location for workers, I thought?"

**How to apply.** A ranking, a profile or a new worker's idea is not a new decision: an idea a person dropped stays
dropped until they say otherwise. When a hold names a decline that is really different work, say how in the title or
ask the person; never pass `override_decline` with your own words. FF Factory records drops, cancels with a note and
declined intake requests by itself (ff-factory #1775, docs/orchestrators.md "Declined work is kept").

## A decided UI change gets no look OK (w2084)

**Rule.** Before you raise any question for Ben (or any person), read every note of theirs on the request and on its
related requests, from the start, not only those after your last question. A new question whose answer follows from
what they already decided is not asked. A UI change whose content they already decided (their wording or behaviour,
added as plain text in an existing component, with nothing else moved) gets no separate look OK: run the UI checks,
quote their decision in the PR, and merge on green. New visuals still need their OK on stills: a new component, a
layout change, art (the [UI checklist](../checklists/ui.md) design gate).

**Why.** 2026-10-24, w1958 (Discord bug sweep), game PR #2395 (the low-ore alert tooltip): Ben decided at 04:59 "Right-click
dismisses for a while; shift+right-click silences for good". The PR added that one line to the existing tooltip. A
fresh session (worker d57b4ea5, started by the "fresh session after a merge" pilot, w2043) took over at 15:52 and asked
"can it merge as it looks?" anyway. Ben: "i already answered this. you keep asking me questions i already answered". The
third time, after w1182 and w1768/w1812 above. The w1812 rule missed it: it reads for an answer given *after* a
question was raised, and this was a new question; FF Factory's repeat check matches the same question, not a decision
that covers a new one. The brief's "New player-visible UI or art needs Ben's OK on stills before merge" and unity-ui's
"put the stills in front of the person who asked" were read as covering a text line he had written himself.

**How to apply.**

- A fresh session reads the request's whole notes and its related requests' notes (`read_work` each) before its first
  `waiting_on_person`; the handover's "Latest" line is not the decisions.
- For a UI question, name the note that decided the content. If it covers the change, the PR's `## Evidence` carries
  `Decided (Ben, <date>): "<his words>"` and the change merges on green with no card.
- Ask only for what the note does not cover, and say in the question what he already decided.
- **A note that says what to change in art or layout is not an OK of the new look** (w2617, 2026-10-31). Ben's note on
  the No recipe tile (game PR #2870) was "Put no recipe in the first row and change the icon to empty/none icon"; the
  round that did it moved the tile and drew a new icon. FF Factory's `waiting_on_person` refused the look-OK card as
  "already decided", the worker took that, wrote `Decided (ben, ...)` into the PR and waited to merge on green, and the
  orchestrator, for ben, corrected it: "Ben's note told you what to change, but it was not an OK of the new look. The
  brief still holds: new UI that players see needs Ben's OK on stills". When the change adds art or moves layout, call
  `waiting_on_person` again with `decided_override` naming the art or layout the note leaves open (the refusal itself
  offers it), and keep the PR held; the `Decided` line is for plain text or behaviour in an existing component only.

## An approval ask explains every change, with a cropped, marked pair

**Rule.** When you ask a person to OK a change (UI, behaviour or look), give each change its own section, in plain
words, with all six parts:

1. **Before:** what the player did and saw, step by step.
2. **After:** what they see now.
3. **Fixes:** the problem it fixes.
4. **Code:** the file, the method, and the value before and after.
5. **Unchanged:** what does not change.
6. **Stills:** a before/after pair cropped to the area that differs, with the difference ringed or arrowed.

A one-line summary per change is not an explanation, and a full-screen still where the change is a small corner shows
nothing.

**Why.** On the stacked-windows change Ben had to send the ask back twice: "You need to explain this change to me
more", then "youre not explaining in detail what youre changing. i dont get it, i've told you like 14 times to explain
it to me better". Both asks gave one line per change and full-screen before/after stills.

**How to apply.**

- Make each pair with `approval_ask.py mark --before <b.png> --after <a.png> --out <dir>` (beside this skill's
  `SKILL.md`): it crops to the pixels that differ (or your `--rect`) and rings them in red.
- Write the ask as a file, one `## Change <n>: <title>` section per change, and run `approval_ask.py check <ask.md>`.
  It fails a missing or one-line part, a Before with no numbered steps, a Code part with no file, method or old -> new
  value, and any still that `mark` did not crop and ring.
- Publish the ask with its pairs (`publish_review`, the ask as the note) and put it in your report. The
  `waiting_on_person` card stays short: one plain question per decision, with the `pair.png` files as its previews.
- A UI ask also gives the fresh ui-critic each `pair.png`: it checks that the ring sits on what differs and that
  nothing outside the crop changed.

## A wait on a machine is a harness timer, never a background loop (w1106)

**Rule.** When something must be checked again after your turn ends (a machine going idle, a build, an import, CI,
another request), hand the wait to FF Factory, which keeps it on the portal:

| Waiting for | Use | Survives a portal restart and a daemon update because |
|---|---|---|
| a time (an import, a build, a reboot to come back) | `wake_me` (one, a person's message cancels an orchestrator's) | kept in `data/wakes.json`, re-armed at the portal's start (`Waker.restore`); one due meanwhile fires at once |
| another request, a PR's merge, CI on your PR, a deploy, files or results another request's worker makes for you | `blocked_on` (`reports: ["wNNN"]` for that worker's next report, w1841) | stored on the request (`WorkItem.blocked`); `BlockerWatch` looks again at every start |
| a standing check ("every 2 h for 3 days, then act") | `set_timer` (orchestrators and the ops worker) | kept in `data/timers.json`; a fire due meanwhile is delivered once, with the missed count |
| a person | `waiting_on_person` (above) | it is the ledger's state, not a timer |

Never a `while`/`until`/`for` loop with `sleep` (or `Start-Sleep`) sent to the background (the Bash tool's
`run_in_background`, `&`, `nohup`, `setsid`), a backgrounded script that loops, or a Monitor, to finish the work after
the turn. A short loop in the foreground, within the turn, is fine.

**Why.** 2026-10-12 (w1106, from w1070: grow LothDesktop's V: once LothDesktop is idle): the ops worker ran its idle poll
as a background Bash loop (`w1070-wait.sh`, every 18 min). The loop lived in the worker's Claude process. That process
is the portal's socket connection, so it ends at every portal deploy and restart, and after a 1-hour idle stop. The
05:33Z deploy killed it after one check, and nothing noticed until lothsahn asked. lothsahn: "Please make sure polls are
done via the timer framework and don't get interrupted by portal updates." A sandbox worker has the same gap. Its
process keeps running across a portal restart and a daemon update (w605), but the reaper stops an idle worker after an
hour, and a sandbox released for other work ends it too. A loop that finds its condition after the turn wakes nobody.

**How to apply.**

- Before you end a turn with something left to check, name the harness tool that brings you back. "A background task
  is watching it" is not one.
- The note of a `wake_me` or a timer stands alone: the exact command, the condition, the action when it is met
  (only what the person already approved for that request), and what to report. A timer's fire may open a fresh
  conversation.
- When the condition is met or the request closes, cancel what you set (`cancel_wake`, `cancel_timer`).
- The ops worker's guard refuses a backgrounded loop or sleep, in the command or in a scratch script it runs
  (ff-factory `pollProblem`, `server/opsWorker.ts`; docs/ops-worker.md, "Polls and waits: timers").
- **Stopping a background task does not stop the script it ran** (w1201, 2026-10-13). TaskStop on a Bash
  `run_in_background` task ended the tool's shell wrapper, and the bench script it had started (`quiet_ab.sh`) kept
  going: it launched LifeSave bench legs and a two-player pair beside the replacement A/B rounds, so four legs ran on
  top of each other and were thrown away. Before a replacement run, list your own processes (PowerShell
  `Get-CimInstance Win32_Process`, `CommandLine` matching your `$TMPDIR` scripts and your player slots) and end the old
  script's tree yourself (`taskkill /T /F /PID <its bash pid>`; never Unity, which goes through `mcp__machine__unity`).
  A timing leg starts only when that list is empty. On Windows, `scripts/bench/quiet_gate.sh` passed at once until
  w1201's #1630 (Git Bash's `ps` has no `-A`), so a gate that returns instantly there is a sign it checked nothing.

## Your own checks are yours: never wait on the orchestrator for them (w1841)

**Rule.** A two-machine or pair check, a determinism check, a player build, a test run and CI on your own pull request
are your own work. Run them yourself. A check that needs two or more computers at once is `mcp__machine__request_pair`
(w1945); ask the dispatcher only for what it alone can give, such as a place on another computer. Never end a turn with `wNNN: still open: waiting on the orchestrator` (or the dispatcher)
to run one of them.

**Why.** 2026-10-23 (w1841, from w1685): worker d582a5da had Ben's go to merge the black-hole swallow (PR #2254). It
ended its turn with "w1685: still open: waiting on the orchestrator to run the two-machine check
`MP-W1685-black-hole-swallow-2p` (black-hole swallow, two peers) on a Windows or Linux pair, then the merge of PR #2254".
No orchestrator runs a worker's check. Nothing set a timer or a gate, so the request showed Stalled in Ben's filter
beside five others that were not stalled either. Ben asked: "why are these stalled?". The request filed for him (w1841): "pair
checks are the worker's own".

**How to apply.**

- Before you write a `still open:` line, name who moves it on. If that is you, do it now. A person is
  `waiting_on_person`. Another request, a pull request or a deploy is `blocked_on`. Files or results another request's
  worker makes for you are `blocked_on` with `reports: ["wNNN"]`, and you are resumed when that worker reports. A time
  is `wake_me`. "The orchestrator" is none of these.
- A two-machine check needs a second machine. Run it from your own sandbox where one computer is enough (the game repo's
  scenario runner and `unity-slot run --count 2`). Where it needs two or more computers at once, call
  `mcp__machine__request_pair` (what, brief, legs, `cross_os` only for w1692's reasons, `timed`): it files one pair request
  whose legs the dispatcher starts together, one free sandbox per computer, and Blocks your request on its report, so your
  sandbox is freed as your turn ends and the host leg's `For wNNN:` line resumes you. The legs talk with `message_pair`.
  Never hold your sandbox waiting for a second machine's worker (w1945, lothsahn: "Can we make the dispatcher smart enough
  so it queues work properly that requires running together across multiple machines and doesn't waste slots?"; w665's
  worker held m3's only sandbox for hours waiting on a Windows pair).
- FF Factory tells a worker that ends its turn this way that the work is its own, once per request
  (ff-factory#554, `Agents.ownWorkNudge`). The ledger's Stalled line says "that is its own work".

## Capacity is never a question (w2147, 2026-10-25)

**The rule.** Workers, dispatchers and orchestrators never ask a person for capacity or a computer. That means no
question to bring a computer online, wake or unpause one, say which computer may run or time the work, allow a computer
the rules already allow, or run an installer or an update on one. Computers come and go: work that no online computer
fits waits **Queued** and starts by itself on the first one that fits, in the timing order (smallest free computer
first, then pre-emption of movable work on a small one, then the queue; a big computer only for high or urgent work, or
when every smaller one is offline). The one exception is a concrete blocker only that person can clear: their own login,
password, FileVault or 2FA code, a reboot of their own machine, an admin prompt. Name that blocker and the smallest step.

lothsahn, 2026-10-25 (w2147, from w1958): "Stop asking to bring computers online. It's a cluster where computers are
sometimes online and sometimes paused. Use and schedule resources based on what you have. Don't ask for permission."

**Why: two cases.**

- **w1958 (2026-10-25).** The worker, on m5 (which takes no timed runs), queued a Windows frame-rate A/B for
  desktop-coosego, which was offline. `timed_place` then answered "no small computer takes w1958's timed leg: ask an
  operator", and the worker put a card in front of lothsahn: "bring desktop-coosego back online, or say which computer
  may time the shield frame-rate A/B". The portal itself suggested the question, so the fix (FF Factory w2147) went into
  the tool as well as the rule: `timed_place` now always files the leg Queued, and `waiting_on_person` and the
  dispatcher's `decide_work ask` refuse a wait whose only ask is a computer.
- **w847 (2026-10-10).** The dispatcher asked Ben to rerun biscuit's installer. lothsahn: "don't ask ben to run
  installers.  Update your instructions.  Stop doing that.  When we say update the machines, do the update, including
  installers if necessary". This lesson treats it as the first correction of the same kind (a machine's state handed
  to a person), so w1958 was the second, and the second gets a tool check
  (the first section above).

**How to apply.**

- **Timed work**: `timed_run` queues for its computer and goes out by itself when that computer is back; `timed_place`
  files the leg Queued even when nothing fitting is online. Never wait for one named computer when another that takes
  timed runs fits. The exclusions stand: m5 takes no timed runs.
- **A check on several computers**: `request_pair`, which waits for them by itself.
- **Anything else that needs a computer that is offline or busy**: commit and push, then end the turn with
  `wNNN: still open: queued for <the computer or kind of computer>`. The dispatcher queues it (`decide_work queue`
  with needs) and it starts when one fits.
- **Installers, daemon updates, reinstalls**: the ops worker (`ops_worker machine_update`), never a person.
- **Before you call `waiting_on_person`**, read each question: if its only ask is a computer's availability or choice,
  it is a capacity wait, not a card. The portal refuses it (`shared/machineAsk.ts`), and the refusal costs you a turn.

## A visual question shows its stills in the card, and a gate reads the field its brief names (w2478, 2026-10-28)

**Rule.** A question for a person about something they look at (a look, a clip, a layout, an effect) carries the
stills or clips in the question or the option they belong to, as `![what it shows](<path>)` under the review folder.
Media in the message above the card, or in a file the report names, is not in the card. A question about nothing
visual on a request that has review media says why with `no_previews: "<why>"`, which is logged on the request.

**Why.** Ben asked three times: 2026-10-19, w1465: "when you ask me about visual things you have to include the
previews"; 2026-10-23, w1797/w1762: "You don't put the clip in this little intake waiting for input box, so I can't see
it"; 2026-10-28, w2186: "i need to see previews. stop asking me questions in the intakes without showing my previews when
applicable". The w1602 gate that should have stopped it read request ids only from the question's words, while the
w1597 brief told orchestrators to keep ids out of the words and in `request`, so it never fired for a well-formed
question. Its "send the same call again" bypass let any refused call through on a retry, and nothing logged it.

**How to apply.**
- FF Factory refuses the bare card now (ff-factory #754, `server/visualAsk.ts`) on `ask_person`, a worker's
  `waiting_on_person` and the dispatcher's `decide_work` ask; the [needs you] relay lists the request's review files,
  newest first. Inline the one that shows what is asked; never a whole folder's iterations.
- When you build a gate: test it with an input written the way the brief tells callers to write it (ids in their field,
  not the words). An escape hatch is an explicit, logged field with a reason, never "call again".
- **A design pick carries each answer's own stills** (w2664): when the answers are alternative looks (mocks, layouts,
  models), each option's `description` inlines its own `![what](<review path>)` stills, up to 4, and `no_previews` is
  never accepted for it. Stills only in the question, or none, are refused ("Not shown: ... picks between designs").
  Publish each option's stills with `publish_review` first and put the answered paths in that option. Measured
  2026-11-16 (w4495, portal journal): worker 6f0a89ea's padlock-chip card was refused twice in one minute, the second
  call with the question reworded and the same gap.

## A wait for a kind of event takes any such event, not one pull request (w3424, 2026-11-08)

**The rule.** A done-when that names a kind of event ("a merge to main that changes ffu-server has the world back within
15 minutes") is met by any event of that kind. Do not pick one pull request you happen to know of, owned by someone else,
and `blocked_on` its merge. First list what already happened:

```sh
gh run list -R <owner/repo> --workflow <wf>.yml -L 20 --json databaseId,event,headSha,conclusion,createdAt
gh api "repos/<owner/repo>/commits?sha=main&since=<when your change landed>" --jq '.[]|[.sha[0:9],.commit.committer.date,(.commit.message|split("\n")[0])]|@tsv'
```

and check each candidate's files (`gh api repos/<owner/repo>/commits/<sha> --jq '[.files[].filename]'`) for the kind.
Measure from the first that qualifies. Block only when none has happened; then block on the earliest that is due, and on
your next resume look again at everything that merged meanwhile, not only the one you named.

**Why (w3424, 2026-11-08).** FP.7's world.yml deploy needed a merge to ffu main that changes ffu-server, measured while
the Linux runners were busy. The worker blocked on Ben's ffu #397 (w3415) merging, at 18:58 on 2026-11-07. #397 then sat
in conflict; between 02:04 and 05:27 on 2026-11-08 ten world.yml push deploys ran, among them ffu #428 (crates/ffu-sim,
crates/ffu-content): merged 05:20:38Z, world job on ffu-biscuit-world at 05:20:44Z, new server's start line 05:21:08Z,
while ffu-biscuit-2 and ffu-biscuit-4 ran repeat jobs. The measurement was there for hours before anyone looked.

**How to apply.** Before every `blocked_on` with `prs` for a measurement (not for a merge your own work depends on), run
the two listings above. In the blocked_on `what`, write the kind ("any merge to main touching crates/ffu-server's
dependencies"), so the person reading the ledger sees it is not that one PR.

## One crash of a person's machine ends the runs there until they say yes (w3740, 2026-11-08)

**The rule.** After a test crashes, hangs or reboots a person's own machine (m3, m5, BEAST, LothDesktop, LothLaptop, or
any machine a person sits at), the worker runs no further crash, repro, player or bench run on that machine in that
request. It collects the evidence (panic, gpuEvent, WindowServer and hang reports, each leg's settings and times),
publishes it, reports what each leg did, and asks the machine's person with `waiting_on_person` before any run there
again. Only that person's own yes, in their words, clears it. A brief that asks for a crash repro on such a machine
states its budget: stop after one crash. Checklist: [crash repro](../checklists/crash-repro.md).

**Why (w3704 for w3133, 2026-11-08).** The brief for w3704 asked for "3 to 6 crash tests" on Ben's m3 to bisect an M3
Pro GPU fault. Every leg ran through `player_slots.py launch` with the guard on (FF_PLAYER_GUARD, game repo PR #3207).
Measured from w3704's evidence (att_qftakpsaglos): the guard killed the player on a "Deny submissions … 2 GPURestarts"
line in legs 1, 2, 3, 5 and 6, and 2 of those 5 faults still panicked the Mac (WindowServer's userspace watchdog, about 2
and a half minutes after the fault, with the player already dead): leg 3 (start 19:46:02Z, panic 19:50:16Z) and leg 6
(start 21:32:42Z, GPU fault 21:34:40Z, panic 21:37:08Z). Each next leg started just after the guard's 15-minute cool-down
ran out (leg 3 15 m 43 s after leg 2's kill, leg 6 about 15 m 21 s after leg 5's fault), so the cool-down only spaced
the faults. Between the crashes the orchestrator told the worker to limit its crash tests; it ran two more legs and the
second took the m3 down. Ben, after the first: "m3 crashed yet again, i just logged in on it again"; after the second:
"m3 crashed again. you really need to stop crashin git. just got it back up again".

**How to apply.**
- A guard that kills the player after a fault is not a safety margin for the next leg: it acts after the GPU restarted,
  and the machine went down on 2 of 5 kills. A cool-down running out is not a yes. Count crashes per machine and per
  request, and the first one stops you.
- Before the first leg, write the budget into your plan and your brief ("stop after one crash of the machine"), and
  look for a route that needs no crash: the evidence of a crash that already happened, a machine nobody sits at, a probe
  that stops at the first stall sign.
- After the crash: publish, report, `waiting_on_person` with the person, the machine, how many legs took it down
  (measured) and what one more leg would answer. End the turn.
- FF Factory holds it too (ff-factory#920): when a machine drops mid-turn, not by the portal's own doing, within 30
  minutes of a worker's game player or exclusive timing ticket there, each open request that worker holds gets a crash
  hold on that machine. The worker's guard refuses its game player launches there (`player_slots.py launch` or the
  binary) and its resume says why. Only the person's own orchestrator clears it, in their turn with their words
  (`clear_crash_hold`); a worker that ran on through the drop (a network blip) loses its hold with its gate. The hold
  does not see a crash that leaves the machine online (a GPU restart it recovered from, a player that hung): that one is
  yours to stop.

## Several questions are a card each, answered one by one (w6925, 2026-11-28)

**Rule.** A `waiting_on_person` (or the dispatcher's `decide_work ask`) with several questions shows on the person's
Waiting tab as one card per question, each with its own buttons and its own "Question n of m on this request" line. Ask
one question per decision, each a whole sentence that stands on its own card: the person may answer card 2 before card 1,
and the next card does not show what the one before said. You resume once the last card is answered, with every answer.

**Why.** lothsahn, on a card that stepped through its questions one at a time: "Those don't appear easily as options. Do
one option per card, for all my cards please".

**How to apply.**
- Orchestrator: an answer from one card arrives as "Answer on wN ... to question n of m"; record it with `update_work`
  (note: their words, `answers_question: n`). Without the number a short answer ("Yes", "No") quotes no answer label of 8
  or more characters, so FF Factory reads it as answering the whole wait. The request stays Waiting on input until the last
  card is answered; a second answer for a card already answered changes nothing and says so.
- The `[needs you]` relay lists them as `Card n of m`, the answered ones marked; never copy a card with `ask_person`
  (w6813 refuses it).

## A card stands on its own: plain, short, no internals (w7369, 2026-12-01; w9137, 2026-12-13)

**Rule.** Every decision card (`ask_person`, `waiting_on_person`, `decide_work ask`, relayed `[needs you]`) carries
only what the person needs to decide, in plain short words:
- one plain question sentence (<=180 chars);
- why it matters in one plain line (`about`, w7369) for someone who has read nothing about it;
- 2–4 short answers in the person's voice, each with its consequence in a line (recommended marked);
- no file names, paths, code identifiers, internal jargon or bare ids (an id is fine with its plain meaning beside it).
  Detail stays on the request.

**Why.** Three corrections: w3596 (2026-11-08: "What am I approving?"), w7355 / PR #1785 (2026-12-01: "What is this
question about?"), and w9137 (2026-12-13: "These cards are still complex. Can you make sure each card gives me only
what you think I need to make a decision and communicate it to you?"). Adding context after w7369 made cards longer and
more technical (Card #228311 named `shell-group TSV records` and `leftovers.ts`; w5616 asked to switch `the per-slot
fence from warn-only to enforcing`).

**How to apply.**
- FF Factory enforces `aboutProblem`, `answersProblem`, and `cardClarityProblem` (`shared/cardContext.ts`) on
  `ask_person`, `waiting_on_person`, and `decide_work ask`: it refuses missing/thin `about`, empty consequences,
  questions >180 chars, consequences >200 chars, file names/paths, code identifiers, curated jargon (`daemon`,
  `per-slot`, `warn-only`, `shell-group`, `TSV`, `ffu-lint`, `PR gate`), and bare ids.
- Read only the card (no chat/ledger): translate internals into user impact first.

## Check the person's other chats before asking (w9232, 2026-12-14)

**Rule.** Before calling `ask_person`, check the person's other orchestrator chats (their All projects / master chat and every per-project cell chat) with `other_chat_asks` for an open card, a recently answered or closed card, or an active standing timer on the same question or request. If another chat already has an answer or a standing timer, relay it instead of asking again.

**Why.** On 2026-12-14, lothsahn's All projects (master) orchestrator twice asked him a card that his Final Factory project orchestrator had already asked or settled:
- **Card #1588** (biscuit kernel-gated fence, w9186): asked about the Linux kernel gap after the Final Factory chat had already settled it (card #142238 / #142621) and watched it with a monthly timer (`t-72003c45`). lothsahn: "I thought I said that all the biscuit stuff that waits on the kernel check is something you check periodically and you never bug me again. Don't you have a timer for that? Why do I have a card?"
- **Card #1765** (2 GB GPU Low quality, w9171): asked whether 2 GB graphics cards should start on Low quality while the Final Factory chat already had an open card on w9171 (#229677) and later asked the same question (#230557). lothsahn: "Answered in another card".

**How to apply.**
- Call `other_chat_asks` (with an optional `query` for the topic or request id) before calling `ask_person`.
- FF Factory enforces this in `ask_person` (`shared/crossChatAsk.ts`, `ff-factory#2271`): it compares the candidate card against the person's open cards, recently answered/closed cards (30-day window), and active standing timers across all of their other chats (local sibling chats + remote project cells) by request id or text similarity, and refuses duplicates naming which chat and card/timer matched so the orchestrator can relay it instead.

## Review cards: one decision, what to look at, and what each choice costs (w9238, 2026-12-15)

**Rule.** Every review/decision card (`ask_person`, `waiting_on_person`, `decide_work ask`) asks ONE decision, captions every published still with what to look at and which side is which, and states what each option changes and costs/saves (with basis, or `"not measured"` / `"no change"`). Prefer the structured fields (`what_changed`, `stills: [{ path, look_at, sides }]`, option `changes` + `cost`) so the portal assembles a short, uniform card instead of free-text prose. Never pass a worker machine path (`F:/...`, `/Users/...`) in a card: publish stills to `/srv/fff/review/...` first with `publish_review`.

**Why.** Fourth correction on card context (after w3602 on 2026-11-08, w7355 on 2026-12-01, and w9137 on 2026-12-13). On 2026-12-15, a review card for w9233 passed w9137's wording check (`cardClarityProblem`) yet still could not be decided from: lothsahn replied *"This is an example of how i can't make a decision from a card. You need to provide me relevant context and only that context. Why does htis keep happening? Please fix it."* The card (#231359) bundled two decisions (2x edge smoothing and 2048 Medium shadows) with a cross-product option (*"Ship smoothing, keep the old shadows"*), never said what to compare or which side was which in its 7 stills, and gave shadow memory (24 MB) while omitting anti-aliasing memory/frame-time cost. An earlier attempt (#231335) also passed `F:/...` paths on LothDesktop so no pictures rendered. Splitting it into two short cards (#231375 and #231377) with clear cues and option costs let lothsahn approve both in seconds.

**How to apply.**
- Fill structured fields (`what_changed`/`about`, `stills: [{ path, look_at, sides }]`, option `changes` + `cost`) on `ask_person`, `waiting_on_person`, and `decide_work ask`.
- FF Factory enforces this in `shared/cardContext.ts` (`cardReviewProblem`: unpublished local media paths, `bundledDecisionProblem`, `visualCueProblem`, `optionCostProblem`), runs a cheap `haiku` reader-critic pass (`server/cardCritic.ts`) before showing the card, renders still captions visibly in `QuestionCard` / `AskCard`, and tracks ask-back rate (`OpenAsk.askedBack` / `RecentAsk.askedBack` / `cardQualityStats`).
- See [checklists/card.md](../checklists/card.md) for the full checklist and before/after example.
