---
name: settle-your-own-guesses
description: "The evidence gate is self-enforced. An agent settles a guess by research or measurement and then proceeds; the person is asked only for money values, for what the rules reserve for them, and for a fork research could not settle. A CI job that died at its timeout or with every test green is read before it is re-run. A bulk read of GitHub history takes the cheap path and stays well inside the account's shared API budget. A crash with only GPU-driver frames is not \"nothing to fix\" until the driver is dated, the CPU read from the dump, the game step that fed it measured and a guard looked for. A timed bench run holds a shared machine's lock only as long as its question needs: the fewest rounds that can answer it, a decision as soon as the signal is clear, the exclusive ticket only for timed numbers, at most one hour per hold (w1628)."
date: 2026-10-02
---

# Settle your own guesses

**Rule.** A guess on a choice that affects the outcome is yours to settle: research it or measure
it, record the basis, and carry on. "The person decided" is not a way out of research.

Ask the person only for:

1. **Money:** the value (a budget, a bid, a purchase), once per decision, with the evidence shown.
2. **What the rules already reserve for them:** deletes, app settings and deploys, publishing in
   their name, releases. Merging your own verified work is not on the list: later the same day Ben
   added "stop holding prs, just merge them" ([merge your own pull request](merge-your-own-pr.md)).
3. **A real fork research could not settle:** the options, with a recommendation.

**Why.** Ben, 2026-10-02, on the first design of this gate, which let a guess be resolved by
escalating it: "I want the agent to be mostly autonomous. i dont want you to run every decision
by me. i just want YOU to make sure you are making decisions with appropriate context and
research. If its spending actual money then yea, ask me to confirm the value."

The Reddit campaign went wrong while Ben was approving things: he said yes to caps he had no way
to judge. More questions to him would not have helped. Research by the agent would have.

**How to apply.**

- The record stays a few lines and is never a questionnaire for the person.
- When a row is a guess, the next step is research, in this order: the tool's own docs, the value
  its screen shows, our own data, other people's write-ups, a small reversible test.
- When you do ask about money, show what the value rests on beside the ask.
- An orchestrator that receives a guess from a worker sends it back to be researched. It does
  not pass the question to the person.
- Reports still label each number and recommendation measured, sourced or guess, so the person
  can see what a result rests on without being asked to decide it.

## When a measurement cannot resolve it, measure closer to the change (w824, 2026-10-09)

A measurement whose spread is wider than the difference you must judge settles nothing: neither escalate on its
noise nor merge on a hunch. Measure the changed code itself, as an upper bound, and measure the case that triggers
it. w824 (PR #1332, the vision fingerprint skipping blueprint-preview children, a class 3 FFBox desync PR): the
2-peer JustPlay bench on BEAST, 4+4 interleaved runs, gave host heartbeat means of 123.3 ± 3.6 against
125.3 ± 9.4 ms, a standard error of 5 ms on the delta against a 1% threshold of 1.2 ms (about 280 runs would have
resolved it). Timing `PrepareC3VisionChunks`, the only main-thread code the change adds, on JustPlay in the editor
(1.08 ms median over 50 calls, once per 8 heartbeats) bounded the change at +0.11% tick mean, +0.63% p95 and +0.57%
frame median. Timing the vision hash with a held preview found a cost the bench could never show: 47.6 against
42.6 ms, every one of 45,566 holders paying a hash-set lookup; the review limited it to Parent-bearing chunks (49.9
against 50.0 ms after). The steps for class 3 PRs are in `checklists/ffbox-desync-pr.md`.

## A speed-up is one build, switched off and on, back to back (w1069, 2026-10-13)

A run from earlier is not a baseline on a shared machine: other editors, builds and players come and go between the
two runs. **Rule.** Measure a performance change as the same build with the change switched off, then on (then off or
on again), back to back on the same machine, and check that a system the change does not touch reads the same in
both, within about 10%. If it moved, the machine moved, and the comparison says nothing. w1069 step 6 (PR #1635, a
chunk index for the Supply Bots' source-container search): against the step 5 bench run 35 minutes earlier, the
assigner looked 2.3x faster at 10,000 bots (16.4 against 7.2 ms), but the bot-task system, which the change never
touches, was 40% faster too: three editors and a player build had shared the machine during the earlier run, one
editor during the later. The same build with the index switched off, run between two runs with it on, gave 9.33
against 7.25 and 7.45 ms: about 20%. A switch for an A/B can be a temporary edit you revert, never a committed
toggle.

### Before every leg: nothing of yours is still running (w1258, 2026-10-14)

- `TaskStop` on a background `bash` wrapper does not stop what it started: the loop script (`probe_ab_win_switches.sh`) and its
  `finalfactory.exe` keep running. Worker 28ebd585 found two "stopped" loops still running 40 minutes later, which made its whole
  Deck-paced frame A/B unusable; the next worker on BEAST hit it again. Before the next leg, list `Get-CimInstance Win32_Process`
  for the script's name and `Stop-Process` the script and the player.
- Your own searches count: a `find /` started minutes earlier ran three cores at 100% inside the first A/B run. Run
  `ff-leftovers list` first, and read the run's `contention.txt` for other sessions' processes (the quiet gate waits for their
  players and batch builds, not for their `find`s).
- A script that rewrites the perf doc on Windows reads and writes explicit newlines: `core.autocrlf` checks the doc out with CRLF,
  so anchors like `'## Ranked weak points
'` do not match; write with `newline=chr(10)` so the blob stays LF.

## An A/B on one machine: check the thing happened, and run both builds at once (w1329, 2026-10-15)

w1329 (the Technology window's open cost on Life's save) ran master and the fix as two game players on beast at the same
time. The tour opened the window with the T key, and only the focused window gets keystrokes: neither client ever opened
it, its "open" frames showed no spike, and the table looked like a result until the log was read. Sequential runs on the
same shared machine swung more than the effect under test: one build's closed-window frame read 27-28 ms in two runs and
48.9 ms in a profiler capture half an hour later, the other 32-36 ms and 32.7 ms.

- **Prove each measured action happened**: open panels by the automation command (`ffauto:ui.open|<panel>`), never a key,
  when more than one game window is up, and find the line that says it did in the run's log (`opened panel 'research'`)
  before reading any number.
- **Run before and after together, then swap**: two players at once, each pinned to its own CPU set
  (`(Get-Process -Id <pid>).ProcessorAffinity`), then again with the sets swapped, so machine load and core speed cancel.
  A difference that flips sign when the sets swap is the machine's, not the change's.
- **Name the per-marker cost** of what the change leaves running (a profiler log of a few seconds, `profile:<name>` in the
  Deck tour), and say a frame-time gap smaller than the run-to-run swing is not measured.

## Decide a before/after on one or two samples per side (w2229, 2026-10-25)

**Rule.**

- Decide a before/after (a fix against master: fps, frame times, bench runs) with 1 or 2 timing samples on each side.
  Take more only with a strong reason to suspect a result is wrong, and say that reason in the report.
- Each test run lasts 5 to 10 minutes at most.
- After the work moves to another computer, time the baseline again there. Timings never compare across machines.
- Plan the A/B as 1 build per side, run alternating (A, B, A, B) in one exclusive session, with the same leg sequence
  on both sides, so a change in the machine's state hits both sides equally.

**Why.** w2099 (the Mass Driver FPS fix, 2026-10-25) took about 12 timing passes over an hour (about 7 on BEAST, 5 on
LothLaptop) plus several player builds. Passes were repeated because the fix's run did not use master's sequence of
legs, and because a reboot changed the machine between the two sides. lothsahn (w2229): "It makes sense that it needs
to rebaseline when moved to a different computer. But we should generally decide with 1 or 2 samples before and
after. Cna you updat eyour notes that workers should avoid more than 2 tests on each before/after unless there's a
strong reason to suspect it's wrong. And each test should be short: 5-10 minutes at most. It's been working on this
for an hour."

**How to apply.** Before the first timed leg, write the plan: the builds (one per side), the leg sequence (one script,
used for both), the order (A, B, A, B), and the run length (10 minutes at most). Run it in one exclusive ticket on one
machine, without a reboot or a sandbox move between sides. A third sample needs its reason in the report ("side B's
second run read 40% off its first"). If the run must move to another computer, both sides run again there. This
works with the bench checklist's "Shortest run that answers the question" and the lesson
[a speed-up is one build, switched off and on, back to back](#a-speed-up-is-one-build-switched-off-and-on-back-to-back-w1069-2026-10-13):
it caps how many samples, while those choose how short each is and what is compared.

## Hold the bench lock as briefly as the question allows (w1628, 2026-10-20)

**The rule.** lothsahn, 2026-10-20: "Workers should also consider how they can hold a bench lock as short as possible.
A benchmark with 90% fidelity that runs twice as fast as better one is likely the right choice." Before you take a
machine's bench lock, pick the shortest run that still answers your question. That means the fewest and shortest legs
that can show the difference you are after, an early stop once the result is clear past the noise, and no re-run you
do not need. Only a run whose numbers are times takes the exclusive lock. Untimed heavy work takes a shared ticket
(`bench_lock --shared`), and a build takes nothing extra.

lothsahn, later the same day: "Get them all to shorten their plans a lot" and "And if they have sufficient signal, just
make a decision". So plan the fewest rounds that can answer the question, and stop and decide as soon as the data shows
the answer beyond the noise, with the measured numbers and their spread in the report. And: "We should request workers
subdivide their work to not hold the exclusive lock longer than 1 hour at a time too." Since w1832 (2026-10-23) the
queue enforces a shorter rule itself: "The harness should let workers run with the exclusive lock for at most 30
minutes. They should get a warning at 25 minutes", pre-emption "should not occur if there's no other workers waiting
in line", and a shared group ends an hour after its newest start once a timed leg waits, always after a 5-minute
warning. Keep ONE ticket for all of an A/B's legs and give it back when the A/B ends or its turn is used up, never per
leg (w4924, below); at the warning, commit and push your work.

**Why.** On 2026-10-20 (00:00 to 15:58 UTC, measured from each machine's transcripts and run logs; the game repo's
`Documentation/Bench-Lock.md`):

- BEAST's lock was held 15.5 of 16 hours, and requests spent 40 hours waiting in its queue (not counting waits behind
  their own legs).
- lothdesktop's lock was held 12.7 hours, with 14.3 hours of waiting.
- lothsahn: "Timed runs are killing our throughput... Our workers have become almost serial instead of parallel."

Where the time went:

- **Builds under the exclusive lock.** They held it for 1.7 h on BEAST and 3.7 h on lothdesktop (one release build
  held it 58 minutes). Determinism pairs and repros held it for another 1.3 h and 1.1 h.
- **An idle tail in every probe leg.** The player's dwell counts from the end of its command chain, but the probe
  scripts asked for `SETTLE + 2 x SAMPLE + 15` s more: 120 s of nothing per leg at the defaults. With a 240 s settle
  and 90 s sample, legs ran 810 to 824 s until the backstop killed them.
- **Rounds past the answer.** w1243's radius A/B queued 20 legs of 746 s each. Its two arms were apart by 0.5 ms
  against a 0.17 ms spread after two rounds; stopping there would have freed about 3.3 hours of BEAST.

**How to apply.**

1. Write the question and the smallest difference that would change your decision before the first leg. A
   difference of several percent shows in two rounds of 60 s on a quiet machine (BEAST repeats to about 1 to 2%).
   A 1% question on a busy machine needs a closer measurement (the per-system time, a timed call), not 20 rounds.
2. Leave the probe scripts' early stop on (`scripts/bench/ab_stop.py`; `EARLY_STOP=0` only when you can say why).
   Use an even round count as the cap, not the plan.
3. Keep legs short: a settle long enough for the event you measure, a sample of 30 to 60 s, and no longer.
4. Untimed work (a determinism pair, a functional repro, a census, a Steam launch check) takes
   `bench_lock --shared`. A build takes no `bench_lock` at all, because `build_player.sh` and `ff_unity_slot` queue
   their own shared ticket.
5. Keep one ticket across an A/B's legs (`quiet_gate.sh`'s `bench_leg_done` after each leg, not `bench_unlock`: it
   keeps the ticket while the turn has room and gives it back once the next leg would pass 25 minutes). Do builds and
   digests outside it.
6. After the run, `python scripts/bench/bench_queue.py report` shows your holds and whom they kept waiting. Put the
   lock time beside the result in your report.
7. Plan each exclusive hold to end within an hour: split a long run into holds of an hour or less, each given back
   (`bench_leg_done` does it between legs; `bench_unlock`, then `bench_lock` again, requeues you). Past an hour `bench_unlock` warns you, `bench_status`
   shows the hold over the rule, and `report` flags it with your request; nothing kills your leg for it.
8. Decide on enough signal. Once every arm's gap is clear of the run-to-run spread (or all are inside the noise), stop
   and write the decision with the numbers and the spread; more rounds are for a question the data has not answered
   yet, not for confidence in one it has.
9. A harness test takes no real ticket (w1894, 2026-10-23). Trying FF Factory's own bench, yield or priority code is
   not a timed run: use its unit tests (ff-factory `server/benchTurn.test.ts`, `server/personPlay.test.ts`, with fake
   procs and editors), a bench queue under your own `$TMPDIR` that nobody else reads, or a throwaway process tree for
   an OS fact (a lowered priority reads back as Idle and is inherited by children started under it). A worker on BEAST
   took exclusive ticket t00000849 for a priority A/B; the turn ended another worker's batch build in beast/slot2
   (w1826's host player build, which a two-machine check waited on). The orchestrator, for lothsahn: "Your work is FF
   Factory code, not a timed run. Don't take real exclusive tickets on BEAST. Exercise the yield and priority logic
   with unit tests, or with a lock instance in your own temp folder that doesn't pause other workers." A real
   before/after the request needs belongs to its live check, on the machine it names, when that machine is free.

## Every timing measurement holds an exclusive ticket (w1923, 2026-10-23)

**Rule.** If the number you are about to read is a time, hold an exclusive bench ticket on that machine while you take
it. That covers more than the bench scripts' legs:

- a snippet sent to your editor that reads a clock: `unity-bridge.py eval`/`eval_file` or MCP `execute_code`, with a
  `Stopwatch`, `ProfilerRecorder`, `realtimeSinceStartup`, `EditorApplication.timeSinceStartup` or `DateTime.Now`;
- in-job counters (`ProfilerUnsafeUtility.Timestamp` sums) that a snippet reads back;
- a `[Category("Performance")]` test run locally (MCP `run_tests`, `-runTests`);
- a profiler capture or `manage_profiler` frame timings you quote.

A build, a compile, a functional test or a determinism pair stays on its shared ticket, as before.

**Why.** lothsahn, 2026-10-23: "How is w1892 working on Lothdesktop if the lock is shared?", then "Why did it decide to
do that? How do we make sure workers aren't timing things without exclusive locks?"

w1892's worker spent about an hour (19:30 to 20:35 UTC, lothdesktop/slot4) timing an interleaved Burst-job
micro-benchmark through `scripts/unity-bridge.py eval_file ... bench.cs --no-safety-checks`, with no ticket, while three
editors held LothDesktop at 100% CPU. It reported "2.0 ms on the snapshot now that the machine is quieter", which is a
number from a machine it could not see. On BEAST the same day, w1893 timed its claims pass with in-job counters read
through `execute_code` the same way.

Nothing told either worker to take a ticket:

- The rules tied the exclusive ticket to bench scripts and players. Bench-Lock.md "Which ticket" read: "Only a run whose
  numbers are *times* takes an exclusive ticket (`bench_lock`)".
- This skill's bench checklist was titled "before a timed bench run".
- w1892's brief said "Bench lock only for timed legs".
- The FF Factory worker prompt said nothing about the lock.
- No tool looked at a snippet. The scripts took their tickets themselves, players checked the lock, and an editor that
  was already up took nothing for a snippet.

"Timed leg" read as "a bench script's player leg", so a micro-benchmark in the editor did not seem to need a ticket.
This reading comes from the rule files and the brief. The worker's own transcript was not read: the worker that wrote
this had no transcript tool.

**How to apply.**

1. Before the first timed read, take a ticket:
   - One call: `python scripts/unity-bridge.py eval_file --project-path <p> <file.cs> --timed "<what>"`.
   - Several calls, interleaved arms, or MCP `execute_code` reads: run
     `python scripts/bench/bench_queue.py timed --what "<what>" --minutes 20` with `run_in_background`, wait for its
     `granted tNNN: time now` line, time every leg and arm under that one ticket, then run `bench_queue.py timed --release` once.
     A `--timed` call made while it is held takes no ticket of its own.
   - A script of calls: `bench_queue.py run --mode exclusive --reason timing --what "<what>" -- bash <script>`.
   - A batch Performance run: `unity-slot run --bench exclusive --bench-reason timing -- ...`.
2. The usual bench rules apply. Keep it as short as the question allows. A turn is 30 minutes while someone waits,
   with a warning at 25. Keep one ticket across an A/B's legs, never a release and a new ticket per leg: each new one
   queues at the back, and `bench_queue.py` warns on such a re-lock (w4924, [checklist](../checklists/bench.md)).
3. If a snippet reads a clock only for a timeout, say so with a `// ff-not-timing: <why>` comment (or `--not-timing
   "<why>"`). It runs without a ticket and is logged.
4. Put the ticket in the report next to the numbers (`bench_queue.py report`). A number taken without one is a guess
   about a busy machine. Label it so, or take it again.

**What enforces it** (the game repo's `scripts/bench/timing_gate.py`, FF Factory's `server/timingGuard.ts`):

- `unity-bridge.py` and `unity_slot.py` exit 6 on a clock or a Performance test with no exclusive ticket, before
  anything reaches the editor.
- FF Factory's guard refuses the same through MCP (`execute_code`, `run_tests`, `manage_profiler`) and from a branch
  whose `unity-bridge.py` predates the check.
- Every check is a line in the queue's `timing.jsonl`. `bench_queue.py report`, the machine view and `system_status`
  list the calls made outside a ticket.

Not caught by a tool: a snippet that only reads counters compiled into game code (w1893's case), and a player started
with its own timing flags outside a bench script. For those, the rule and the checklist line are the check.

## An equivalence test of a pruned search puts a tie on each bound, and fails on the flip (w1069, 2026-10-13)

An index or a pruned search that must pick exactly what a full scan picks (a different pick is a different trip, and
on a peer that scans, a desync) is only tested where its prune can be wrong: at equality. **Rule.** For each bound
the search stops or skips on, add a case whose candidate sits exactly on that bound (the bound's nearest point, with
the bound's best value) and ties the best score while winning the tie order. Then flip the bound's comparison (`>` to
`>=`) and see the test go RED before you call it covered. w1069 step 6: five random worlds of 1 to 400 containers and
a hand-built tie case all passed with both prunes flipped, because none of their ties fell on a bound; only
`NetworkedProviderIndexTest.ATieOnTheBound_OfTheNextChunk_StillWins` (origin on a chunk's first tile, the tied
container one tile across the border with the item's largest stock) failed on the flip and passed on the real code.

## Read why a CI job died before re-running it (w906, 2026-10-10)

A re-run on a guess is acting on a guess. **Rule.** Before re-running a job that was cancelled at its timeout or failed with every test green, find out which
of these it was, and say it in your report:

1. **No log at all.** `gh api repos/<o>/<r>/actions/jobs/<id>/logs` answers `BlobNotFound`, earlier steps
   included, and the cancel took the full grace (`completed_at` 5 min after the timeout). The job **lost its runner**;
   no test was slow. GitHub's hosted Windows runners do this on their own (actions/runner#4632, about 5% of long
   Windows jobs there), and so does anything that ends the runner's processes. ff-factory re-runs such a job once
   (`.github/workflows/rerun-lost-runner.yml`).
2. **A log, cancelled at the timeout.** A test hung. Read which: ff-factory runs its unit tests under
   `scripts/test-watchdog.ts` with `scripts/test-inflight-reporter.ts` and `--test-timeout`, which print the running
   tests and the processes under them before the job's timeout. A test file listed with no test under it is a process
   that does not exit (an open handle). In another repo with no watchdog, add one before the second re-run.
3. **`coverage file is empty`, every test green** (`node --test --experimental-test-coverage`). A node process
   carrying `NODE_V8_COVERAGE` was ended while it wrote its coverage at exit. The file's name is
   `coverage-<pid>-<ms of the write>-0.json`: match the pid and time to the process (a Windows process trace) and the
   test running then.

**Why.** w906, 2026-10-10 (ff-factory "Typecheck, unit tests, build (windows-latest, 1/2)"):

- Two jobs hung to their 15-min timeout and lost their entire log, and a worker re-ran one without knowing why. Two
  causes fit:
  - GitHub's own runner losses;
  - `Stop-FFDaemon` collecting a process's children by Windows `ParentProcessId` alone. Ids are reused and a dead
    parent's id is never cleared: on a runner, wininit.exe's dead parent id was seen drawn by an OpenConsole.exe. A walk
    that met it would end services.exe's tree with the runner in it.
- "Coverage file is empty" failed 27 runs in 30 days (measured). The cause was a deploy probe's
  `& node -p ... | Select-Object -First 1`: PowerShell ends node as soon as it has the first line, often mid-write.
- An earlier fix deleted `NODE_V8_COVERAGE` from the child's env, and node put it straight back: `child_process`
  copies it into any env that lacks the key.
- Two traps hit the investigation itself. A probe that walked *up* the process tree with no visited set looped forever
  on a reused id: a 461 MB log, four frozen jobs first misread as runner loss. And a test that read a pid file before
  it was written got pid 0; on Windows, node ending pid 0 ends the caller (libuv `uv_kill`), so the test file died
  silently.

**How to apply.**

- Read the job's log, annotations and step timings (`gh api .../actions/jobs/<id>`) before any re-run.
- A re-run is allowed only alongside a named cause.
- To keep a child out of coverage, set `NODE_V8_COVERAGE: ''`; never delete the key.
- Collect a native program's output before cutting it short (`(& node ...) | Select-Object -First 1`).
- A walk down a Windows process tree takes a child only when it started no earlier than its parent; a walk up keeps a
  set of the ids it has seen.
- Never end a process by an id parsed from a file without checking that it is above 0.

## Read GitHub history the cheap way, well inside the shared budget (w1175, 2026-10-13)

Every agent on an account shares one GitHub REST budget, about 5,000 calls an hour, and so do the account's CI
tools. A survey that spends it stalls everyone else's `gh` until the hour resets. **Rule.** Before a bulk read of
GitHub history (CI runs, jobs, logs, PRs over weeks), count the calls it will make, sample when that is more than a
few hundred REST calls, and take the cheap path:

1. **The run list one day per query.** `actions/workflows/<id>/runs?created=<day>&per_page=100` returns at most
   1,000 runs per query whatever the range, silently. Keep each run's `node_id`.
2. **Job results through GraphQL, 50 runs a query** (`nodes(ids: [...]) { ... on WorkflowRun { checkSuite {
   checkRuns(filterBy: {checkName: "<job>"}) { conclusion startedAt completedAt steps { ... } } } } }`, cost 1
   each). GraphQL's hourly budget is separate from REST's.
3. **Failed test names from check-run annotations, not log downloads.** A results check run (FinalFactory's
   `editmode Test Results`) carries one annotation per failed test; a log is one REST call per job.
4. **The job's own annotations name an infrastructure failure**: `upload-pack: not our ref` is a commit gone before
   checkout, a quick `exit code 1` with no results a compile error, `exit code 139` a segfault.
5. **The budget of the token you actually spend.** `gh api rate_limit` can answer `remaining: 5000` while your calls
   get 403: read `X-RateLimit-Remaining` from a real call's headers (`gh api -i <endpoint>`), and stop when it falls
   to about 1,500: the portal's pollers (an estimated 25-40 calls a minute) and every other worker spend from the same
   budget (w1185). `gh api rate_limit` gave the false 5000 five times that night, on beast and on lothdesktop.
6. **Two calls at a time, not eight.** `xargs -P 8` or `ThreadPoolExecutor(8)` empties the hour in minutes, before
   any header check can stop it.
7. **No gh poll loops.** A wait for CI is `blocked_on` with `ci:<owner/repo>#<n>`. An `until gh run list …; sleep 15`
   makes about 400 calls an hour and keeps calling after the limit (w1185: 153 refusals in 25 minutes). When refused,
   stop every gh call until the 403's `X-RateLimit-Reset`.
8. **A question about money or minutes starts at the bill, not the run history.**
   - `gh api "organizations/<org>/settings/billing/usage?year=Y&month=M"` gives one line per day, SKU and repo; `.../usage/summary` gives the month's totals. Four calls cover four months, and Ben's `bryding` login, an org admin, reads them.
   - Read `netAmount`: only that is billed. `grossAmount` minus `discountAmount` is the free part: a public repo on standard hosted runners, self-hosted runners, and the plan's included minutes.
   - The old `orgs/<org>/settings/billing/actions` and `/packages` answer 410 Gone (moved), not a permission refusal.
   - Only when the bill itself needs explaining, sample jobs per workflow and reconcile the result against the bill.
   - In Git Bash, write the endpoint without a leading `/`: `gh api /orgs/...` turns into `C:/Program Files/Git/orgs/...`.

**Why item 8** (w1188, 2026-10-13). Ben was told GitHub cost "200 a month last month because of CI runners".

- The billing API answered in 4 calls: net $0 in September and October.
- The $200 was ff-factory's gross for October 1–13 ($202.52), all discounted because ff-factory is public.
- Sampled job timings, about 155 REST calls in all, only explained which workflows made that gross figure.

**Why.** On 2026-10-13, around 00:04 UTC, two surveys spent the account's budget together: w1173 read 1,963 job
logs, and w1175 read 4,349 runs of FinalFactory's main.yml with their jobs and then started on job logs. CI and
every other worker's `gh` stalled until the reset (lothsahn, w1187: "Please add it to both lessons, yes"). w1175
finished its census on the cheap path, about 60 REST calls for the run list and about 130 GraphQL queries for jobs,
steps and failed test names. w1185 (lothsahn: "Why was github rate limiting us? What was causing the majority of the
github calls?") counted the two hours. The first ran out at 00:03:56, mostly on w1167's (CI placement) `minutes.py`:
one REST jobs call per run for 1,887 runs, 8 threads, five runs of the script, about 4,600 calls in 33 minutes (job
calls measured, the rest estimated). The second ran out by 00:12:58, mostly on w1173's `survey2.sh` with `xargs -P 8`
(1,963 job logs, each a `gh run view --job --log`). w1175's 4,349 runs went through GraphQL, which has its own budget;
it made only about 12 REST log calls before the refusals. A refusal's request id ends in the call's Unix time in hex
(`…:6ACD756C` = 00:03:56 UTC). The game repo's recipe for its own CI: FinalFactory `Documentation/CI-Runs.md`,
"Reading weeks of CI history without spending the account's API budget".

## A crash inside a GPU driver is not "nothing to fix" until four checks are done (w956, 2026-10-13)

**The rule.** When a player's crash has no game or Unity frame on its stack, only a GPU driver's
(`nvgpucomp64.dll`, `nvwgf2umx.dll`, `amdxx64.dll`, `igd10iumd64.dll`, ...), "driver bug, nothing to
fix" is a guess. Do these four checks before a NOT-A-BUG verdict, and put each one in the verdict
with its source:

1. **Date the driver** from the vendor's own release notes. NVIDIA's file version `32.0.15.9186` is
   GeForce `591.86`, and the notes are at
   `https://us.download.nvidia.com/Windows/<v>/<v>-win11-win10-release-notes.pdf` (read them with
   `pdftotext`). Note how many releases behind current it is, and what those notes list as open and
   fixed.
2. **Read the CPU from the dump.** The minidump's SystemInfo stream (stream 7) holds the CPU:
   ProcessorLevel is the family, the high byte of ProcessorRevision is the model, and it also gives
   the logical processor count. MiscInfo (stream 15) gives the nominal MHz.
   - Intel family 6 model 0xB7 or 0xBF is Raptor Lake (13th/14th gen). Its Vmin-shift instability
     is fixed by microcode 0x12B, and it is a known source of `nvgpucomp64.dll` crashes in many
     games.
   - A twenty-line Python reader is enough for this. No debugger is needed.
3. **Find the game step that fed the driver** at that moment, from the log lines before
   `Crash!!!`: a warm-up, a load, a first draw. Measure how long that step runs in a built player.
4. **Ask whether the game can keep that player booting** without taking anything from other
   players. Examples: a guard that turns the step off after a crash during it, a narrower step, a
   per-driver opt-out. Turning it off for everyone is not the answer. If no lever exists, say why.

**Why (w956, 2026-10-13).** FFBox diagnosed report 20261011T004500Z-crash-f5bded0557 as NOT-A-BUG,
"NVIDIA's display driver crashed inside its own shader compiler", and the request was closed. Ben
reopened it: "yea look into the driver isssue more since it was from 2026". He did not accept
"driver, nothing to fix". The checks found:
- The driver was 591.86 from January 27, 2026. Its notes list no compiler crash, open or fixed,
  and 617.42 (October 6, 2026) was current.
- The dump's CPU was family 6 model 0xB7, 32 threads, nominal 3200 MHz: an i9-class Raptor Lake.
- The game's boot `PipelineWarmup` was compiling its first Direct3D 11 list, a 6.9 s step measured on
  lothdesktop.
- The lever was a guard: after a crash during the warm-up, the next launches of that game version
  on that graphics device skip it (game PR #1658).

**How to apply.** A crash triage that ends in "driver" carries the four lines above: driver date
and position, CPU, the game step and its length, and the lever or why there is none. A reviewer who
sees a NOT-A-BUG crash verdict without them sends it back.

## "How it always worked": read today's handler before you change it (w2097, 2026-10-25)

**The rule.** When a person describes a behaviour as how it has always worked ("always have been unless this regressed",
"this is how it used to work"), read the code that handles it on master today, and the same code a year back
(`git show <old sha>:<file>`), before you change anything. Change only the part the code does not already do, and quote
the line of theirs that names it.

**Why.** w2097 (stacked windows) asked about the E key and selecting a building. Ben: "selecting something has always
closed the inventory/craft panel if it was open, and pressing E to open the inventory/craft panel would close any UI
panels that were open". I read the second half as "one E press closes the windows and opens Inventory" and changed
`UiController.HandleInventoryTogglePressed`. Ben's next answer: "Okay, this isn't quite right ... if windows are open of any
kind, E will close them. If no windows are open, E will open the inventory and craft main panels." That is exactly
master's `if (!CloseAllPanels()) { ... _playerMainPanel.SetActive(!IsInventoryPanelOpen); }`, unchanged since 2020. The
change was reverted and the stills went round Ben once more. Only the first half (a selection closes Inventory) was
missing from the code.

**How to apply.** Per behaviour the person names: the handler's `file:line` on master, what it does in one line, and
whether it already matches their words. Bring a person a question only where the code and their words differ, and
show them the current behaviour first.

## A judder or feel fix is designed from a trace on the machine that shows it (w2448, 2026-10-28)

**Rule.** Before you write code for a smoothness, judder, stutter or input-feel report, take a per-frame trace and a
profiler capture on the machine the person saw it on: its own screen (refresh rate, G-SYNC/FreeSync/VRR, fullscreen
mode), its GPU, and what it loads (mods, an open project's content). A cause you model on another machine (another OS,
another screen, no mods) is a guess. Settle it there first, or say in the brief and the PR that it is unsettled.

**Why.** w2448, lothsahn: "Using wittlebase, movement is still jittery, even though I get 90-120 FPS. However, if I
set the FPS limit to 60, then I get a solid 60 and movement is buttery smooth." The first worker could not reach the
laptop. On biscuit (Linux, 60 Hz) it modelled a fixed-refresh cause: with vSync on, frames at 90–120 fps stay on a
240 Hz screen for 2 or 3 refreshes at random. It built PR #2756 (adaptive vSync: step to a steady divisor of the
refresh) with 10 tests and docs, and held it for hours waiting for a LothLaptop leg. When the leg ran (worker 17cae99a,
PR #2759, merged c646cdee), the laptop measured otherwise:
- the screen runs G-SYNC in borderless, with frame intervals off the refresh grid, so the 2-or-3-refresh model did not
  apply;
- a profiler capture showed the Cruiser mod's `CruiserDrydockPanelFilter.Update` taking about 6.3 ms on one frame in
  ten. That work runs before the presentation clock, so the pacer's frame delta missed it.

Pacing by the clock system's own interval took moving frames more than 25% off their speed from 21% to 0.2–0.4%. #2756
was closed unmerged. With no mods, master was already at 2.5%, so a run on another machine without the person's mods
could never have shown the cause.

**How to apply.**
- First leg, before any design: on the person's machine, as they play (their screen, fullscreen mode, GPU, mods and
  settings), a FeelProbe trace (`-ffFeelProbe`) of the case that judders and of the case that is smooth, plus a Unity
  profiler capture of the judder.
- Read three things from it:
  - whether frame intervals sit on the refresh grid (fixed refresh) or off it (VRR or vSync off): the share of intervals
    within 0.2 of a whole number of refreshes;
  - which frames run long, and in what (the capture);
  - whether the same build with no mods still judders.
- If you can't reach the machine yet, ask for that leg before designing (`timed_place` via leg, or the orchestrator),
  and write any model you build meanwhile as a guess in the PR, held as a draft.

## Name a cause only from a repro under the reporter's conditions (w844, w2448, 2026-10-28)

**Rule.** Before a report says "the cause is X", write two columns: what the reporter described and
what your repro had. Rows: the save, the mods, the settings, the machine and GPU, and the exact
symptom (their words, not your summary of them). For every row that differs (an extra mod, a
different symptom):

- remove the difference and reproduce again, or
- reproduce the cause both with and without it.

Only then call it the cause. The report says which conditions were matched and which were not.
A finding under conditions that differ and were not settled is a **contributing factor**, labelled
so, not the cause.

**Why.** Two corrections of the same kind from lothsahn (2026-10-28, w2480):

1. w844 (Frenzy does nothing): the worker reproduced "bats arrive too late" while the report said
   the bats never flew out, and called that the cause. lothsahn: "That's a reasonable fix and we
   should keep it, but the bats weren't even flying out at all.  There was a different problem".
   The symptom row differed (late versus never), and nobody noticed.
2. w2448 (uncapped movement judder on Wittlebase): the worker measured only with lothsahn's Cruiser
   mod loaded and named the mod's 6.3 ms Update spike as the cause. lothsahn: "Please merge this
   fix then re-time with the mod disabled.  The judder was present without the mod". The mods row
   differed; one run without the mod would have shown it.

Both fixes were real improvements; each was reported as the answer while the reported problem
stayed.

**How to apply.**

- Fill the two columns before the first number goes into a report. Take the reporter's side from
  the report, thread or request text itself and quote the symptom.
- A condition you cannot match (their GPU, their save) is named as unmatched. The finding is then
  a contributing factor, and the report says what run would settle it.
- The cheap case is a run with the extra thing off (mod disabled, default settings, their save).
  Do it before the report, not after the person asks.
- Keep a real fix that you found on the way; label it a contributing factor and carry on looking for
  the reported symptom.

## Mod code: fetch the source through app-gherik before Steam Workshop or steamcmd (w2755, 2026-11-01)

**Rule.** When a question needs a mod's code (a crash, hang or desync report with mods loaded, a mod compatibility
question), list the GitHub App app-gherik's repositories and clone the mod's from there first:
`GH_REPO=Gherik1/TowBot gh api installation/repositories --jq '.repositories[].full_name'`, then
`git clone https://github.com/Gherik1/<Mod>.git "$TMPDIR/<mod>"`. The run's gh shim and git credential helper use the
app's installation token by themselves; never print it. Only a mod that is not in the list goes to a Workshop folder or
steamcmd, and the report says so.

**Why.** w2753 (reading TowBot and StabilityMultiplier for unsafe memory writes behind the 0.50.0.114 crashes) blocked
on another machine's worker downloading the Workshop items, while TowBot's source sat in a repository the portal could
already reach. lothsahn (2026-11-01): "You can get the towbot mod from its repo using gherikappaccessor. Please update
your skills so you can do this".

**How to apply.** The recipe, matching a commit to the Workshop item (ModVersion in the code, the item's update date and
tag from GetPublishedFileDetails; the GameVersion is not in the repo) and what to do without the app:
project-memory [mod-source-through-app-gherik.md](../../project-memory/memories/mod-source-through-app-gherik.md).

**A desync caused by a Gherik1 mod gets a fix pull request.** Base it on the mod's `develop` when that is ahead of
`master` (`git log origin/develop..origin/master` and the reverse), and open it with `gh pr create` on the mod's repo
(the shim uses the App's token). The description gives the desync report ids, what differs between peers, and why the
fix is deterministic. Propose only: never merge, Gherik reviews; no person's permission is needed. A Modding-Support doc
note alone is not enough (one may go alongside). If the App cannot open the PR, attach the patch to your report with
`publish_attachment` and say so. lothsahn: "for mods owned by Gherik we can always propose fixes for his
desyncs". Every other write to the author's repositories stays off.

## A tool's "lost" and a subagent's file are guesses until checked (w3627, 2026-11-08)

**Rule.** (1) A line `lost_lines.py` lists is lost only when it is **gone** on origin/master: the tool now says, for
each line, gone, still there, or rewritten (every name it used still in the file). A rewritten line goes into its area's
job as a behaviour check, never as "put it back"; a gone one is checked once by hand (`git show origin/master:<file> |
grep -n <name>`) before a job calls it lost. (2) A read-only subagent (`code-analyst`, `Explore`, `scout`) gives its
digest in its reply. Never ask one for a file and never wait on one: it has no Write tool, and its rules forbid report
files.

**Why.** In the nightly merge review of 2026-11-08 (w3627), five circuit PRs (#3397, #3400, #3405, #3406, #3407)
edited `CircuitRules.cs` within hours. `lost_lines.py` reported each later merge's conflict rewrite as lost lines: #3406
"deleted" `CircuitSetMode.ModuleLine` and `PackSetMode`, and #3407 "deleted" `LightColor = 54` and `KindCount = 55`. Every
one of those names was still on master (`ModuleLine = 3`, `LightColor = 54`, `KindCount = 58`); only a grep on master
showed it. In the same review, three `code-analyst` agents asked for a digest in `$TMPDIR/<area>.md` all replied inline
("my rules forbid report files, and I have no Write tool"). The driver's loop waiting for the files ran its full 10
minutes before it was stopped. Ben's standing ask (2026-10-09, w741): "If you learn something after struggling or figure
out new ways to do things better, update the harness".

**How to apply.**
- Read `lost_lines.py`'s gone lines first; its summary line counts gone, rewritten and still there
  (the game repo's `scripts/nightly/lost_lines.py`, its test `scripts/tests/test_lost_lines.py`, and
  `scripts/nightly/merge-review.md`, "Someone else's recent lines deleted").
- Name the fields you need in the subagent's brief, and read the answer from its reply. A scratch file path goes only to
  a role that has Write (`implementor`, `implementor-sonnet`, `mech-executor`, `deep-thinker`).

## Ad hoc PERF and rerun legs: one exclusive ticket, adaptive vSync off, a void rerun is rerun (w4444, 2026-11-16)

Four traps from fixing the 2026-11-16 nightly regressions (w4444, lothdesktop), each with the check that catches it.
w4924 (r341) measured the first trap's cost machine-wide: on lothdesktop 2026-11-19/20 one A/B (w4787) took 18 exclusive
tickets, held 44 min and waited 314; w4773 took 14, w4882 11, w4757 10. The cap was never passed (longest hold 30.0 min,
revoked). Since then `quiet_gate.sh`'s `bench_leg_done` keeps the ticket between legs and `bench_queue.py` names a re-lock.

1. **All legs of an ad hoc PERF A/B run inside ONE `bench_queue.py run --mode exclusive` ticket.** A script that took a
   ticket per leg went to the back of the queue each time; the first leg waited about 40 minutes and the next about 42
   behind other workers' shared tickets (measured, w4444). Write the legs into one script and run it under a single
   `bench_queue.py run --mode exclusive -- <script>`; order the legs fix, base, fix, base so drift shows.
2. **A windowed PERF leg can cap at 60 fps through adaptive vSync.** Pass `--peer-arg solo=-ffNoAdaptiveVSync` (the flag
   is read at `Assets/Scripts/Behaviours/Settings/FramePacer.cs:474-476`; `AdaptiveVSync.cs:30` explains it). A frame
   time that sits at 16.7 ms on every build is the cap, not the code.
3. **An EditMode test of a TMP text's layout needs a Canvas on a parent**, or `textInfo` stays empty and every line
   count or size reads 0. Parent the text under a `Canvas` GameObject before `ForceMeshUpdate`.
4. **A rerun that ends `env` while a person plays on that PC is void** (the player-yield, w1894: the bench stops the
   test players when a person starts the game; 7 of 11 reruns in w4444 were void). Do not count it as pass or fail: run
   it again after the game closes, and say in the report which runs were void.

## A fork that shows on an older commit and not on master: A/B the fixes merged since, first (w4505, 2026-11-17)

**Rule.** When a desync reproduces on the commit a report or probe came from and not on `origin/master`, do not
root-cause it on the old commit yet. List what merged between them on the systems the fork touches
(`git log <probe>..origin/master --format='%h %ad %s' -- <paths>`, and the merge titles naming the same symptom or
object), pick the likeliest, cherry-pick it onto the probe (`git cherry-pick --no-commit`, local only), build, and
rerun the same witness pair. Identical on the forked object names the fix that closed it; still forked, take the next
candidate. Only when none does is the old commit worth instrumenting.

**Why.** w4505 (an idle fleet ship's heading mirrored on a client after a recovery serve): hours of per-entity Move
logging on the w4471 probe (2f99d80ea4) traced the turn to a stale float velocity but not its source. One A/B then
settled it: the probe plus w4461's commit 3e678c2858 (#3741, duplicate formation slots healed every heartbeat, not only
on load) gave the client the host's heading on every heartbeat of the serve's epoch (float witness, Linux pair, Mono).

**How to apply.** The candidate list costs one `git log`; read the messages, not only the titles (#3741's said "a
joining or recovering client healed the served save ... the live host" kept the duplicates). Report the fix by its PR
and the A/B, and say whether master's own run of the same pair is identical too.

## A failed call changes its form before it runs again (w4501, 2026-11-17)

**The rule.** When a tool call fails, read the error before the next call, say to yourself what caused it, and change the
call: quote the glob, write the inline script to a file, look the type's namespace up, wait for the bridge. Run the same
call again unchanged only for a transient you can name (a domain reload's sub-second drop, a portal link that dropped),
and then after the wait that clears it. Before you write a form that failed for someone else, look in the two places
the known traps are kept: project-memory
[agent-shell-traps-by-machine](../../project-memory/memories/agent-shell-traps-by-machine.md) (the shell) and
editor-ops, "A Unity call failed" (the editor).

**Why.** lothsahn, 2026-11-17 (w4495, w4501): "Analyze all the tool calls in the last 8 hours and look for failures.
Group the failures and look at how you can fix the skills to prevent future failures". w4501 read every agent's
transcript for 00:00 to 08:00 UTC (measured, report on w4501):

- about 49 unintended Bash exits: 21 inline-Python tracebacks, 9 shell syntax and quoting errors, 6 missing modules or
  tools, 3 `gh pr edit` failures. Every one is a trap already written in a skill or memory that the agent had not opened;
- about 36 Unity calls sent before the bridge was up, after a start, a compile or a reload, 1 to 3 failed calls each
  before the agent waited;
- about 13 `execute_code` snippets that failed to compile on a short type name. One session (w4481, two-peer checks)
  failed four times in nine minutes, one missing namespace at a time;
- the same `grep --include=*.cs` refused by zsh twice in one session (w4521), and one `rm -rf` of a `$VAR` path denied
  four times in a row (w4494) until the paths were written out.

Each failed call re-reads the whole context (about 345k tokens a call, measured in the worker prompt), so a repeated
failure costs as much as a useful step.

**How to apply.**

1. On a failure, the next call is a different call: the fix for the error you read, or a read that tells you the cause
   (the editor log, `jq 'keys'` on the JSON, the type's `namespace` line).
2. After a start, a compile or a reload, wait for readiness in one `until` loop before the next Unity call (editor-ops,
   "A Unity call failed"). On a `refresh_unity` 60 s timeout, poll; do not call it again.
3. A trap you hit twice, or one not in the two notes above, goes into them before DONE (checklist
   [done](../checklists/done.md) item 11).

## A subagent's "ruled out" is a guess until you re-open it (w4344, w4599, 2026-11-17)

**Rule.** A subagent's reply is a summary of reads you did not see. Before a claim from it decides your next step or goes
into a report as a finding, re-open its `file:line` or re-run its check yourself, and say in the report which claims you
re-checked. A negative claim ("ruled out", "never reached", "no caller") counts only with the search and scope that ruled
it out, and is the one to re-check first. Hand a subagent only work whose context you would throw away (independent legs,
one per suspect; a broad search; a fresh critic); a step that chains on another step's output stays in your own loop.

**Why.** On 2026-11-16, w4344 (how a client's landing-zone paste reached the host) sent a `code-analyst` to check the
client and host paste paths; it ruled landing zones out of the request path. Reading the cut-and-judge code itself, the
worker found "landing zones do go through this request and the analyst's 'ruled out' was wrong" (m5, session 52034477,
04:21Z), before anything rested on it. The habit that caught it is already common: w4532 ("Four code-analyst subagents
did a first pass. I re-checked every IMPLEMENTED call myself") and w4113 ("Read, by a code-analyst subagent with
file:line evidence; I re-checked the order and the saved fields myself"). Anthropic's "Building agents: When to fold
subagents into your main agent loop" (read 2026-11-17 for w4599, Ben: "can you ingest this for the ryding harness
generally?") names the cause: "Each call still hands back a lossy summary", split by problem type is a "telephone game",
and the main agent should "verify the conclusion against real data". The general rule is in every Ryding Factory worker's
brief ("Fewer model calls"); this lesson holds the game's roles and examples.

**How to apply.**
- In a `code-analyst`, `Explore` or `scout` brief, ask for each negative claim with the search that made it (pattern,
  folders) and for the `file:line` of each positive one.
- On a crown-jewel surface, a subagent's claim is only a candidate (CLAUDE.md, "Crown jewels stay with the parent").
- Done checklist line 13 checks it.

## Speeding up a slow test: time it warm and alone first, prove an A/B, name the ticket right (w4691, 2026-11-18)

**Rule.** The daily test speed-up job (lothsahn: "finds the 5 slowest tests and optimized them to go faster") ranks
fixtures by the master batch's NUnit XMLs, but a CI time is not the time to beat. Before editing a picked fixture, time
it alone in the warm editor (MCP `run_tests` with that fixture's `test_names`, `include_details`), under an exclusive
ticket, and read where its seconds are. A fixture whose warm time is far below its CI time is paying a cold load
(localization tables, assets) that whichever test runs first pays; caching inside the test does not move it.

**Why (w4691, 2026-11-18, m3).** `LocalizationCacheLocaleSwitchTest` took 6.56 s on CI and 0.96 s warm;
`LongLanguagePanelsTests` 8.62 s on CI and 4.16 s warm, spread evenly over 23 cases at 0.12-0.15 s each. A per-language
row cache, a cached `FindInScene` (`CircuitViewKeptTest`) and precomputed uncached strings all measured within noise
after the edit (4.19/3.92 s, 4.18 s, 0.84 s) and were dropped. The one real gain was in game code, not the test:
`FpHullBuilder` scanned dead faces (#3885, `FpHullBuilderTest` 7.38 → 5.6 s). The first ticket was refused: a
`bench_queue.py timed --what` containing the word "test" exits 78, "not timed work".

**How to apply.**
- Read the warm per-case times first. Cost spread evenly over cases (one prefab instantiate each) or held in setup is
  a cold load or the thing under test; look for the hot loop in the code the test calls instead.
- Name the ticket `"<wNNN> A/B timing leg: <what>"`, never with the word "test".
- A bake-time or simulation-adjacent speed-up is proven bit-identical by a temporary EditMode A/B test: copy master's
  class verbatim under a new name, run both on many inputs (w4691: 180 clouds, 4 to 3000 points, coplanar and duplicate
  heavy, 5 tolerances) and compare raw fp values; delete both files and their `.meta` before committing, and cite the
  run in the PR's Evidence.
- A fixture tried with no safe gain counts as tried for a week: on 2026-11-18, `StationStructureChangeNoTransientTest`
  (w635 already runs its 120 cases in one world; the time is the settle it checks) and `CircuitViewKeptTest` (about
  0.4 s per window prefab instantiate). Skip them in the ranking until 2026-11-25.
- **A CI time 10-500x the warm time, with a lone batch run fast too, is the long CI process** (w4759, 2026-11-19,
  biscuit). Five fixtures took 14-17 s in master batch run 44495501674 and 0.05-2.3 s run alone through
  `MergeGateTestRunner` in batchmode (measured), so neither batch mode nor a cold start explains them. The cost was
  what a 40-minute run makes slow: an explicit `GC.Collect()` in the code under test (`PerfProbe.Arm`, called twice
  by `PerfProbeTest.Disarm_RestoresThePlayerLoopExactly`, 16 s in CI) collects a heap grown by every earlier test; a
  `SingletonMono.Instance` read with no instance in EditMode is a `FindObjectOfType` on every read, over everything
  earlier tests leaked (`Header.CanvasScale` each frame, `HeaderRestoreTest` 1.2 s a 120-frame case in CI, 2 ms
  warm). Grep the slow case's call path for `GC.Collect`, `FindObjectOfType` and `.Instance` reads in loops before
  timing; fix with a seam whose default is the old code and that the test sets to what EditMode answers anyway
  (#3937: `PerfProbe.CollectAtArm`, `Header.CanvasScaleProvider`). The warm A/B shows such a gain only in part
  (PerfProbeTest 1.07 to 0.02 s); CI's per-case times after the merge are its real proof.
- **Throw away the first run after a recompile**: the first `EcsTestBase` case that runs a Burst system then pays its
  Burst compile once (w4759: `StationGridCalculatorTest` 16.2 s on that run, 1.4 s on the next two).
- Tried with no safe gain on 2026-11-19 (skip until 2026-11-26): `NetworkDeterminismAuditReportTest` (its cost is the
  16,385 and 32,769 records it needs to pass the legacy limits) and `StationGridCalculatorTest` (one fresh ECS world
  per case from `EcsTestBase`; ~130 ms a case in CI).

## A test proves a fix RED with the fix reverted where the game calls it, not only in the helper (w4770, 2026-11-19)

**Rule.** When a fix adds a helper (a sizing, a layout cut, a lookup) and the game calls it from one place, a test that
calls the helper directly proves the helper, not the fix. To prove a test guards the fix, revert the fix at its call
site (call the old code there, size to the old value, skip the call) and see the test go RED. If it stays green, write
the test that drives the caller, as the game does, and prove that one RED at the call site.

**Why (w4770, 2026-11-19, m5, the nightly merge review's RED-first duty).** Two fixes whose own tests passed at HEAD
did not catch the fix being reverted where the game uses it:
- #3925 (w4748): `StationGroupPanelTest.WholeRows_EndsOnTheLastRowThatFits` stayed green with `StationGroupPanel.Fit`
  sized to `_maxList`. It went RED only when `WholeRows`' own body was reverted (expected 76, was 100). The new
  `AScrollingList_EndsOnAWholeRow`, which drives `Fit`, went RED: the row from 439.9 to 484.8 was cut at 460.
- #3900 (w4708): `SetFromCircuitsLabelFitsEveryLanguageTest` runs the label's sizing on its own. The new
  `SetFromCircuitsLabelInsideTheRecipeWindowTest`, which builds the real switch into main.unity's recipe picker at the
  1280x720 room, went RED in 8 of 11 locales with `FitLabels` a no-op (en drawn to 266.1 against the row edge at 241.0).
- The same review found `PlanTargets_TwoStations_LineUpInTheFormation` green with #3925's footprint-centre offset
  dropped; only the off-centre case added for it (`...OffCentreCores_LineUpByTheirBuildings`) went RED.

**How to apply.**
- For each fix, list the edits that make it work for a player, not only the new function: the call that uses it, the
  value it is sized to, the input that makes it matter (an off-centre core, a long locale).
- A RED leg reverts one of those at a time, locally, and is put back with `git checkout -- <file>` before anything is
  committed. Never push a reverted leg.
- Report each fix as "covered by <test>" with the RED line from that leg; a test that stayed green on a leg is named
  as covering only what it did catch.
- **An input fix is guarded by a test that runs what the press runs** (w5091, 2026-11-22). #4138's
  `StationOrderInputTests` (`StationOrderRule.Deselects`) and #4143's `StationWholeSelectionTest`
  (`StationWholeSelection.StepBack`) stayed green with the wiring in `StationOrderInput.Update` and `UnitSelector.Update`
  reverted. What worked: move the `Update`'s read into an `internal static` method with no behaviour change
  (`UnitSelector.Escape(raycast, frame, uiLetsGo)`, `StationOrderInput.PressDeselects(frame, raycast)`,
  `StationOrderInput.LeftClickOrder(...)`), add a test-only hook where EditMode has no camera
  (`MouseRaycastSystem.PickNowForTests`), and drive it on an `EcsTestBase` world with `MouseRaycastSystem`'s private
  `NativeReference` fields set by reflection. Each new test went RED on its fix reverted and GREEN with it (#4145).
- **A fix with no behaviour code to revert is proven by planting the feared regression** (w5091): #4110 changed only a
  comment, so its test was proven by making `TargetingSystem`'s query stop skipping `RaidRetreatMarker` locally and
  seeing it go RED.

## A flake rate counts only failures at an unchanged test (w5454, 2026-11-24)

**Rule.** A rank in `test_history false_positives byRate` is a lead, not a diagnosis. Before you hunt a cause, read each
failure's run (source, branch, machine) and split the counts by source. A failure counts as a flake only when the test
and the game code were the same in the failing run and in the pass after it, and the editor was healthy. Then prove the
verdict by running the tests 50 or more times on current master with Burst on.

**Why (w5454, 2026-11-24).** lothsahn asked to "Fix all tests with a greater than 1% flake rate". The mobile-station share
was 11 cases ranked at 1.3% to 5%. All 69 of their failures were local runs on in-progress feature branches (w4972,
w5000, w5277, w5371, w5373); the 356 CI runs (pr-gate 314, release 38, other 4) had none. Two causes covered every "fp":

1. **The test was being edited.** The ledger keys a run on HEAD, so uncommitted edits look like "no change". Its
   `runs.changes` column is a JSON map of each dirty file to its blob. Between the failing run and the next pass, only
   `DockingGlideTest.cs` or `HoldFormationTakeOffWaitTest.cs` changed, and the game code's blobs matched. Three failing
   runs gave the same stop position to the micrometre (`float2(-134.578f, 1785.588f)`): a deterministic miss in a test
   being written, not chance.
2. **A broken editor.** Burst NREs in `HaulerFormationPaceSystem` hit every Hold Formation test, untouched ones too. That
   worker restarted the editor and the same files passed (transcript 837a6bd6, 05:09 to 05:16 UTC).

Master then passed 75 of 75 repeats (825 case runs) on BEAST: nothing to fix.

**How to apply.**

- Split by source first: `SELECT r.source, count(*), sum(res.outcome='fail') FROM tests t JOIN results res ON
  res.test_id=t.id JOIN runs r ON r.id=res.run_id WHERE t.class IN (...) GROUP BY 1` (filter on `t.class`, or the
  10 s limit stops it).
- For each fp, find the next passing run of that test on the same branch and diff the two runs' `changes`:
  `json_each((SELECT changes FROM runs WHERE id=<fail>))` LEFT JOINed with the pass's on `key`, keeping rows whose
  `value` differs or is missing. A test file in that diff means the test was being edited.
- No file difference: read that worker's transcript at that time (`search_transcripts` on the exception) for a restart,
  a stale Burst compile or a reload, before you call it a flake.
- Repeat with one script (`unity-bridge.py run-tests --tests A,B,...` in a loop, counting `passed N of N`). Count a
  dropped-bridge iteration (`bridge closed the connection`, then `tests_running`) as not run, never as a pass.

## An old line's runner needs master's whole module set, not a hand-picked list (w6154, 2026-11-26)

### The rule

When you run master's copy of a tool from an older commit's checkout (master's `scripts/nightly/ffnightly.py` on a
pre-1.0 / 0.50 commit, say), overlay master's **whole** folder of modules it can import, not the few files you know
it needs. Then remove the files you added and check the changed ones out when the run is over. In the game repo, that
is `scripts/nightly/use_master_runner.sh apply` and `restore`. An old commit has no copy of the script, so fetch
master's first:

```sh
git show origin/master:scripts/nightly/use_master_runner.sh > "$TMPDIR/use_master_runner.sh"
bash "$TMPDIR/use_master_runner.sh" apply      # after the player is built, from the sandbox's root
python scripts/nightly/ffnightly.py run ... --scenarios-from <sha> ...
bash "$TMPDIR/use_master_runner.sh" restore    # removes what it added, shows scripts/nightly clean
```

### Why

w6122's brief (a 0.50 pair run of PR #4357 at 48f1fbab, 2026-11-26) said to write master's ffnightly.py, lab.py and
player_slots.py over the commit's copies. The run failed at once with `ModuleNotFoundError: No module named 'winstop'`
(master's lab.py:35). The three files also import balance_lane, combat_damage, desync_reports, lane_settings,
player_cache and reach, and master's lab.py reads data files beside them (combat-damage.json). None of those exist on
pre-1.0. The worker improvised: it copied 7 more modules and deleted them after the run. The list in the brief was a
guess about master's imports, and it went stale the first time master added a module. use_master_runner.sh overlays
every top-level scripts/nightly `*.py` and `*.json` from master (on 48f1fbab: 52 added, 54 overwritten). It records
what it changed in the git dir, and `restore` leaves `git status --ignored` empty (measured on beast, 48f1fbab and
origin/pre-1.0).

### How to apply

- A brief or a report that says "use master's X, Y and Z" for an old line is a guess about master's import graph.
  Name the whole-set overlay instead (FF Factory's pair-run brief does, ff-factory `NIGHTLY_FROM_SANDBOX`).
- Check the overlay before you hand it on: from the folder, `python -I -c "import sys; sys.path.insert(0, '.');
  import ffnightly, lab, player_slots"`. A bare `python -I -c "import ffnightly"` fails, because `-I` drops the
  current folder from the import path.
- The subfolders (scenarios/, blueprints/) stay the commit's: `--scenarios-from <sha>` plays the commit's scenarios.

## A load test must not saturate a machine that hosts CI runners (w6164, 2026-11-26)

**Rule.** If a test needs load, it must not saturate a machine that hosts CI runners or other agents' work:

- Cap the hogs: at most cores/2 (not 16 to 96 on 16 threads).
- Run them at Idle priority: `start /low` on Windows, `os.setpriority(os.PRIO_PROCESS, pid, 19)` or `nice -n 19` elsewhere. CI jobs there run at BelowNormal, so Normal hogs beat them.
- Bound their time: a hard timeout on every hog (`timeout -s TERM <n>`), and `ff-leftovers end` afterwards.
- Prefer a machine without runners (`timed_place`, or ask where the leg runs).

**Why (2026-11-26, w6066 and w6110).** From 12:54 to 14:53Z a failover-test worker (w6066) on LothDesktop planted 16 to 96 Python busy loops at Normal priority on a 16-thread machine. The ffu CI jobs beside them (BelowNormal) slowed 10 to 25 times: crosscheck took 56.6 min against a normal 1.1 to 4.2 min, clippy 50.2 min against a normal 6.5 min, and both hit their timeouts (ff-factory PRs #1377 and #1390; w6110, ffu CI slow on LothDesktop). w6110's enforce mode now lowers agents' tools to Idle beside a job on LothDesktop; no other machine has that guard, so the test itself must be polite.

**How to apply.** Before writing a hog: count the cores, check for runners (`list_machines`, the CI runner processes), set the cap and priority in the hog's launch line, and write the time bound beside it. A CI job that suddenly runs many times slower or times out while an agent's load test runs beside it is this, not a code regression: read the machine's load first.

## No load, stress or saturation test on BEAST or LothLaptop (w8505, w8416, 2026-12-05)

**Rule.** Never run a load, stress or CPU-saturation test (busy-loop hogs, full-core runs, a soak meant to pin the CPU) on BEAST, and never on LothLaptop until its overheating is fixed. Pick another idle Windows machine (`list_machines`; `timed_place` asks where a leg runs), or a non-Windows one when the test is not Windows-specific. If none is idle, say so in your report or a `blocked_on`/check-in; never fall back to BEAST or LothLaptop. A brief or plan that names either machine for such a test is wrong: move the test and say you did.

**Why.** lothsahn: "Avoid load tests on beast as it has a failing CPU. Avoid load tests on LothLaptop until the overheating issue is resolved". The last full-core load test on BEAST (w8416, keeping a machine daemon's portal link alive under saturation) took the whole machine offline. LothLaptop overheats and shuts off under load (four ffu gate builds at once took it down, w8413). It takes ordinary CPU builds and tests again (w8509, lothsahn: "lothLaptop can do build and test work. It just can't run load tests or stuff on its integrated GPU"), so this rule bars only load tests there, and its GPU work (Unity editors, game players, timed runs, captures) is barred separately. The portal keeps both as per-computer settings, noLoadTests and noGpuWork: `list_machines` shows them and `machine_settings` changes them.

**How to apply.** Before you launch a hog, name the machine it runs on. If it is beast or lothlaptop, move it. The caps in the lesson above (cores/2, Idle priority, a time bound) still apply on the machine you pick. Lift the LothLaptop half only when lothsahn says its overheating is resolved; the portal's noLoadTests setting (`list_machines`) is the live record of which computers take no load tests.

## A rollback removes only what it can prove it made, and nothing once a start was asked for (w7650, 2026-12-02)

**Rule.** Tooling that installs something and undoes itself on failure (a daemon operation, an installer wrapper):

- **Checks fail closed.** An existence check that cannot be read (a listing that exits non-zero, an empty listing, a
  process census that throws) refuses and changes nothing; only a listing that came back and lacks the name counts as
  "not there".
- **Undo deletes only what it proves it made.** Before deleting a task, a service or a folder by name, look again: is
  it there now, and does its definition name what this run made (`schtasks /query /tn <name> /xml` names the folder)?
  A thing of that name made by hand meanwhile, or never made because the step failed early, is not deleted, and the
  answer says honestly what was and was not removed.
- **No undo from the start on.** From the moment the start is asked for (`schtasks /run`, `Start-Service`, a spawn),
  whatever it answers (a timeout, an error after the start), the thing may run: keep it, answer `failed`, name what
  is kept. "Keep it if I can see it running" is no guard: a runner's listener shows seconds after the start, and a
  cached process list (FF Factory's daemon caches it up to 5 s) answers "not running" on the first look.
- **Test the guard with what production sees.** A fake that shows the process on the first look proves nothing; the
  test has it never appear, and checks the folder and the task are kept.

**Why (2026-12-02, w7650, ff-factory #1839, ffu_runner_adopt).** Two review rounds failed on exactly this: round 2
(a task check that failed open, an undo after the start), round 4 (a "kept only if a listener is seen after a failed
`/run`" guard that is dead in production behind the cached census, and an undo that deleted a task the installer never
made and then told the person to remove a task that did not exist).

**Windows scheduled tasks, facts found on the way (sourced).** `schtasks /create` leaves a task's battery defaults on:
it will not start on battery and stops when a laptop unplugs (TaskSettings.DisallowStartIfOnBatteries,
https://learn.microsoft.com/en-us/windows/win32/taskschd/tasksettings-disallowstartifonbatteries); set both false with
`Set-ScheduledTask` or the XML. A non-admin user may register a logon trigger only for themselves (MS-TSCH 3.2.5.1.1,
https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-tsch/d90eccec-83e9-450c-b144-17633c47be9a), and
`/it` runs only while that user is logged on
(https://learn.microsoft.com/en-us/windows/win32/TaskSchd/security-contexts-for-running-tasks): such a task is "after
logon", never "at boot".

**How to apply.** In a review or your own code, walk each failure point in order and write beside it what exists then
and what the undo would delete; any delete by name gets a "is it there and is it mine" look first, and every step
after the start keeps everything.

## A Medium process acts on what a Low agent can reach by handle, never by path or pid (w7705, w7725, 2026-12-02)

**The rule.** When the daemon (Medium) deletes, reads or kills something a Low worker can touch, a check by path or
by pid followed by an act on that same path or pid is a race the worker wins. Open it once, check on the handle and
act on the handle:

- **Files.** `CreateFileW` with `DELETE` and `FILE_FLAG_OPEN_REPARSE_POINT`, then on that handle check: no directory
  and no reparse attribute, one link (`GetFileInformationByHandle`), and the final path is the one expected
  (`GetFinalPathNameByHandleW`). Then delete through it (`SetFileInformationByHandle`, `FileDispositionInfo`).
  A path check and then `fs.rm` loses to a junction swapped in between them.
- **Processes.** `OpenProcess` and hold the handle. On it, the parent pid (`NtQueryInformationProcess` class 0) must be
  the daemon's own, and the command line (class 60) must still name what was started. Only then kill. A listed pid
  can end and be reused in between, and a Low process can name itself anything. It cannot become a child of the
  daemon.
- **Folder labels.** A label check walks every folder up to the drive root, and through a link's real path too. A
  parent's FILE_DELETE_CHILD lets a Low process rename a Medium child away, whatever the child's own label.

**Why (2026-12-02, ff-factory #1850, ffu_runner_adopt).** Independent review rounds 6 to 8 each failed on one of
these, in turn: a delete by path after a check (a junction race), a kill by a listed pid (pid reuse, then a planted
command line), and a label check on the leaf folder only (a Low grandparent). Round 9 passed once all three acted
by handle (machine/winRunnerAdopt.cs `delete` and `kill`, machine/runnerAdopt.ts `keepPathEntry`).

**How to apply.** For each object a Low worker can create, rename or replace, write down how the code holds it
between the check and the act. "By name" or "by number" in that gap is the bug. Test it on Windows: swap a junction
in after the check, reuse a pid (a live process that does not match), and use a Medium folder inside a Low one.

## Check that CI ran at the head, and compare a slow file's tests before you blame the runner (w7705, 2026-12-02)

**The rule.** "CI is green" holds only for a run whose head is your head. Before you claim CI evidence or wait on it,
check that runs exist at that commit: `gh api "repos/<o>/<r>/commits/<sha>/check-suites"`. On a fine-grained token
the `actions/runs?head_sha=` and `branch=` filters left out runs started by hand, so read those by id. If none exist
a few minutes after the push, GitHub may be holding the pull_request events. Start the workflows by hand on the
branch (`gh workflow run <wf>.yml --ref <branch>`, which runs at its head), and say so in the PR.

When a wall-time gate fails on a file your change does not touch, measure before you say "slow runner". Compare each
test's time with the last run before (`node --test` prints each test's ms). If only that file's tests slowed and the
rest of the shard ran at ratio 1.0, look at what in it is special (disk-heavy robocopy and rd legs here), and at what
was merged in between, before you blame the runner or the change.

**Why (2026-12-02, ff-factory #1850).** GitHub started no pull_request runs for #1850's pushes for about three hours,
and w7716, w7720 and w7730 hit the same delay. A review round failed on "no CI at the head". The first Windows run
started by hand went red on the 180 s wall cap (machineSandboxesEditors.test.ts, 206 s against 89 s 25 minutes
before). The PR body first called it "a slow runner", from the overall slowdown alone. Measured, the 50 other
shard-3 tests were unchanged and only that file's worktree tests were 5 to 10x slower. Main's w7744 store fetch,
merged in between with no Windows run of its own, is off in those tests. A rerun to get green is refused by
the w3784 hook, so splitting the file went up as a follow-up.

**Also (same PR).** A regex over `icacls` output matches the whole output, folder names included. Run 46934341063's
`mkdtemp` folder `w6865-QjNR6E` held "NR" and matched `/N[RX]/`. Anchor such a check on the label line:
`/Mandatory Label\\[^\r\n]*\bN[RX]\b/`.

## A fork shares your temp folder: name its files apart, and re-read a file before you publish it (w9749, 2026-12-18)

**The rule.** A forked or background subagent runs with the parent's `$TMPDIR`. Give every scratch file a name that says
whose it is (`ff1_pr_body.md`, `ffu_pr_body.md`, never a shared `pr_body.md`), tell the fork which names it may write,
and read back a body file before `gh pr edit --body-file` or `gh pr create`.

**Why.** On w9749 the FFU-port fork wrote its FFU pull request body to `$TMPDIR/pr_body.md`, the file the parent kept
for FF1 PR #4782. The parent edited it blind with `sed` and pushed the FFU body onto #4782. `pr_evidence.py` caught it
("no '## Evidence' section") just before the merge.

## A round-robin or split test feeds slower than the outputs take (w9749, 2026-12-18)

**The rule.** To prove a building shares items between its outputs, add one item every N heartbeats, with N longer than
an output needs to take it again. If you feed one item per heartbeat, a busy belt pushes the item on to the next
output, and the bias you are testing for is hidden.

**Why.** On w9749 the first RED test fed a crafter one product per heartbeat, and master's code already alternated
outputs there. Spacing the products 10 heartbeats apart made master give 60 of 60 to side 0, which is the reporter's
bug.
