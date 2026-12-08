# A1: the worker prompt (FF Factory, worker side)

Repo audited: `V:\ffw\sandboxes\agent-work\agent9\ff-factory` at HEAD b291b7fc (2026-12-08), read-only. The measurements come from a `git archive` copy at `V:\ffw\tmp\ffa-b3e9a141\a1m`. The scripts are in `scratch/` and the rendered prompts in `out/`. This file audits text only. It says nothing about the portal architecture, which w8913 is changing.

## How the prompt is assembled

- **The function:** `Agents.machineSandboxSpec` (server/agents.ts:7628) builds the worker's system-prompt append:
  `branded(withReadChainMark(withEarlyCompactMark(withTerseProse(machineSandboxBrief(...)))))`
- **`machineSandboxBrief`** (agents.ts:7409) puts the sections together in this order:
  1. The header, plus a per-machine line (noBuild, noGpu or noLoadTests).
  2. About 7 KB of bullets: sandbox, worktree, title, account, GitHub token, the protected clone, the daemon folder, "Machine steps are yours", and the Tools line.
  3. `## Unity` (game sandbox only).
  4. The waiting sections: `## Waiting on a person`, `## Waiting on other requests or pull requests`, `## Follow-up requests`, `## Waiting on CI` and `## Coming back later`.
  5. `## The ledger and the portal's logs`, `## Git` and `## Attachments`.
  6. `DISCORD_RULES` and `EVIDENCE_RULES` (which include `NEWER_THAN_TRAINING` and `MERGE_RULES`).
  7. `diskHygiene(platform)`, `PROCESS_HYGIENE`, `SHELL_STEPS` and `FEWER_CALLS`.
  8. `## Reporting` (which includes `REPORT_LABELS`).
- **The pilot sections** are added after that:
  - `## Between tool calls (pilot)` goes to 50% of sessions (terseProse.ts:13).
  - `## Compaction (pilot)` goes to 100% (autoCompact.ts:127).
  - `## Read chains (pilot)` goes to 100% (readChain.ts:12).
- **`workerRules`** (intakeRules.ts:870) is not in the system prompt. It is added to the first user message of an intake request: a Discord report, FFBox, or a nightly run.
- **The tool descriptions:** all 39 worker MCP tools are deferred, because no worker tool is marked `always` in toolManifest.ts. A description loads only when the model calls ToolSearch.
- **The read_rules topics** (`cleanup`, `saves` and `unity`) live in server/workerRules.ts:16/26/33.
- **Scope notes:**
  - `cleanupRules` in cleanup.ts is the daemon's code allowlist, not prompt text.
  - `PAIR_RULES` (agents.ts:497) is the dispatcher's read_rules topic, not the worker's.
  - workerFence.ts is a macOS kernel fence and has no prompt text.

## 1. Sizes (measured; ~tokens = bytes/4)

| Piece | Bytes | ~Tokens | When loaded |
|---|---|---|---|
| Worker system prompt, game sandbox, Windows (beast: noLoadTests line, one grant line), no pilots | 36,869 | 9.2k | every session, re-read on every model call |
| The same, with all 3 pilot sections | 37,545 | 9.4k | every session |
| Worker system prompt, game sandbox, Mac | 35,227 | 8.8k | every session |
| Worker system prompt, light folder, Windows, no pilots | 34,439 | 8.6k | every session |
| The same, with all 3 pilot sections | 35,165 | 8.8k | every session |
| Head bullets (header to Tools line) | ~7,000 | 1.75k | every session |
| `## Disk space` (DISK_HYGIENE, Windows variant) | 5,459 | 1.4k | every session |
| `## Processes you start` (PROCESS_HYGIENE) | 3,175 | 0.8k | every session |
| `## Shell steps that never wait for a person` (SHELL_STEPS) | 2,328 | 0.6k | every session |
| `## Unity` (game sandbox only) | 2,216 | 0.55k | every session |
| `## Reporting` (with REPORT_LABELS) | 2,165 | 0.54k | every session |
| `## Evidence before you act` (with NEWER_THAN_TRAINING) | 2,062 | 0.52k | every session |
| `## Waiting on CI` | 1,910 | 0.48k | every session (pull-request projects) |
| `## Waiting on other requests or pull requests` | 1,827 | 0.46k | every session |
| `## Waiting on a person` | 1,795 | 0.45k | every session |
| `## Git` | 1,626 | 0.4k | every session |
| `## Discord` | 1,347 | 0.34k | every session |
| `## Fewer model calls` | 1,298 | 0.32k | every session |
| `## Attachments` | 1,064 | 0.27k | every session |
| Coming back later, Follow-up, Ledger, Your pull requests | 725 + 636 + 488 + 272 | 0.5k | every session |
| Pilots: Between tool calls / Compaction / Read chains | 471 / ~120 / ~95 | 0.17k | per pilot percentage |
| read_rules `cleanup` / `saves` / `unity` | 5,783 / 2,832 / 3,823 | 1.4k / 0.7k / 1.0k | on demand (a read_rules call) |
| The 39 worker tool descriptions (description field only, schemas not counted) | 47,209 | 11.8k | on demand (ToolSearch), per tool |
| Largest descriptions: request_pair, timed_place, portal_logs, test_history, post_as_max | 3,380 / 3,310 / 2,665 / 2,528 / 2,033 | | on demand |
| workerRules: discord-bug (FFBox-owned / other), discord-request, ffbox-dev, ffbox-branch | 2,370 / 3,334 / 1,623 / 2,087 / 2,360 | | first user message of that request kind |
| workerRules: ffbox-diagnosis desync / crash, nightly, nightly-run, nightly-review | 6,521 / 6,374 / 2,499 / 4,267 / 2,139 | | first user message of that request kind |

Context:
- **The prompt next to a session's calls (measured, from FEWER_CALLS' own source):** about 249 main-thread calls per worker session, so the ~9.2k-token prompt is re-read about 249 times, about 2.3M (mostly cached) input tokens per session.
- **How the prompt's sentences read (measured, over the game brief):**
  - 54 "never"s.
  - 5 capitalised boosters: ALWAYS, NOT ×2, ANY, READ.
  - 16 sentences that re-state a guard's refusal ("the harness refuses …", "Refused …").
- **A test pins the brief's wording, but not its size (sourced):** evidence-rules tests pin many phrases (evidenceRules.test.ts), so any rewrite must update those tests too. No test caps the brief's size (the coordinators' briefs have a budget test; the worker's has none).

## 2. Findings

These findings use the brief's category codes and its measured / sourced / guess labels.

Columns:
- **file:line:** the place in the code (agents.ts unless another file is named).
- **Code:** the category (see the legend after the table).
- **Incident:** what the rule rests on: an incident id, a date or a measurement.
- **Owner:** OWNER-RULE marks a rule an owner (lothsahn or Ben) set by name.
- **Label:** whether the finding is measured, sourced or a guess.

| id | file:line | quote (20 words or fewer) | Code | Action | Incident | Owner | Label | Risk (how to measure first) |
|---|---|---|---|---|---|---|---|---|
| WP-01 | 7464; tool desc 7651 | "To change branches, ALWAYS call `mcp__machine__switch_branch`, never `git switch`" | B1, D1 | REWRITE: drop the caps and keep the rule once. "Change branches with switch_branch: git switch would leave the editor and slot state wrong." The tool description says "ALWAYS use this instead…" too. | none found in comment | no | measured | low |
| WP-02 | 7448, 7457 | "Do NOT poll for it with `wake_me`…"; "Plain `sleep` … do NOT bring you back" | B1 | REWRITE without the caps. The reasons are already given in the same sentences. | w2015/w2008: 56 `gh pr checks` calls, ~110 sleep loops, 7% of calls spent polling CI (waitGuard) | lothsahn (w2015), rule kept | sourced | low |
| WP-03 | 7442 | "before ANY Unity MCP call, `set_active_instance` … The harness refuses Unity MCP calls until you pin" | B1, D1 (the guard) | SIMPLIFY to "Pin `<instance>` with set_active_instance first (the harness refuses calls until you do)". Drop ANY. | the pin guard | no | measured | low |
| WP-04 | 7437 | "The daemon's folder … you may READ, by full path, with read-only commands" (1.1 KB with the command list) | D1 (daemonReads refusal), O1 | SIMPLIFY to one line: "You may read the daemon's folder with read-only commands; daemonReads refuses the rest and says how to copy a log." The refusal already lists the allowed commands and the `tail > $TMPDIR` recipe. | w3670; lothsahn 2026-11-08: "Please give workers read only access to the logs" | OWNER-RULE (rewording only) | sourced | low |
| WP-05 | 536-550 (DISK_WINDOWS 526) | "Never a full clone of the game repo there … the harness refuses the rest" | D1 (cloneGuard) | SIMPLIFY to one line and cite the guard. cloneGuard's own comment says a lesson alone did not stop the next worker and the guard does. | w3703/w3683: a 43 GB clone on V:, 48 GB on F: (cloneGuard.ts) | lothsahn ("It should not be doing this") | sourced | low |
| WP-06 | 536-550 | the ffu-slot paragraph ("ffu-slot take --wait …") | D1 (ffuSlotBuildGuard, ffuTargetGuard) | SIMPLIFY: "Build ffu only in an ffu slot; the harness refuses a cargo build outside one." The refusal names the `take --wait` command. | w5920, w4258 (LothDesktop 2026-11-15: a 4.9 GB private target) | OWNER-RULE (lothsahn w5920/w4258): reword, do not cut | sourced | low |
| WP-07 | 536-550 vs workerRules.ts:16 | the C:/AppData sentences, near-verbatim in read_rules `cleanup` | D1 | MERGE into read_rules cleanup. Keep one line in the brief: "On Windows, read, measure and delete only on the install folder's drive; never C: (the harness refuses scans there)". | w1755; lothsahn 2026-10-22: "Stop messing with my c:" | OWNER-RULE (keep the rule, move the detail) | sourced | med: grep transcripts for C: scans before and after (the guard is the backstop) |
| WP-08 | 536-550 | "That sweep comes only after you…" (the harness's own sweep timings) | O1, P1 | CUT the schedule narrative. Keep "your temp folder is yours; FF Factory removes it after you". A worker cannot change the schedule, so the timings are not a decision input. | w626 (Ben 2026-10-07: "CLEAN UP AFTER YOURSELF"), w913 | Ben (w626): the clean-up duty stays | guess (that it is unused) | low |
| WP-09 | 536-550 and workerRules.ts:16 | "Never ask a person for a go to free disk space" (in both) | D1 | Keep it in one place, the brief. | w913; lothsahn 2026-10-10: "Random clean up commands take a lot of approvals" | lothsahn | measured (the duplication) | low |
| WP-10 | 536-550 | install-folder-only deletes, `rd /s /q` instead of `rm -rf` through a junction | none | KEEP, one line each. | w896 (lothsahn 2026-10-10), w6264 (measured on BEAST w6252 and LothDesktop) | OWNER-RULE | sourced | n/a |
| WP-11 | 553 | "Before you report DONE … run `ff-leftovers list`, then `ff-leftovers end`" | V1, P1 | SIMPLIFY to the goal: "Nothing you start outlives your work: before DONE, `ff-leftovers end` and say what it ended." Drop the separate `list` step; `end` already reports. | w1196/w1197, Biscuit 2026-10-13: players ran 27 h and 34 h on ~6 cores | no | sourced | low |
| WP-12 | 553 | "FF Factory ends the rest by itself: … 2 minutes … 10 minutes … plus 10 minutes" | O1, C1 (with WP-11) | CUT the timings. They are the harness's business, and they make the ritual in WP-11 look optional and mandatory at once. | as WP-11 | no | guess | low |
| WP-13 | 553 (crash paragraph) | "One crash of a person's machine ends your runs there" | none (crashHolds.ts enforces it) | KEEP the rule, shorten the symptom list by about half. | w3740; Ben: "you really need to stop crashin git" | OWNER-RULE (Ben) | sourced | low |
| WP-14 | 555 | "Every timing measurement holds an exclusive bench ticket … Without one the harness refuses the call" | D1 (timingGuard), O1 | SIMPLIFY to the rule plus the one command. The guard's refusal can carry the list of what counts as timing (Stopwatch, ProfilerRecorder, …). Keep "an A/B's legs share one ticket" (the guard cannot judge it). | w1923/w1892: an hour at 100% CPU on LothDesktop with no ticket | OWNER-RULE (lothsahn 2026-10-23) | sourced | low |
| WP-15 | 583 | "about 345k tokens each, measured" | L1, C1 | REWRITE. This is October's number from before early compaction. The same prompt's `## Compaction` now compacts at 120k/150k, so the two contradict each other. Say "every call re-reads your context" without a number, or state the current measurement. | w1478: 81 beast sessions (Oct 2026); EARLY_COMPACT_DEFAULTS 120k/150k | lothsahn's question only, not a rule | measured | low |
| WP-16 | 585; readChain.ts | "A search you expect to take five or more reads … goes to one `ff-agents:Explore` or `ff-agents:scout` subagent" | M1 | REWRITE as judgement: "When you only need the conclusion of a wide search, a subagent keeps the reading out of your context." Make the read-chain note advisory, as it is now. The post measured mandated delegation at +55% cost. | w1478 (11.8% of calls in runs of five or more reads), w2014 pilot result | no | sourced | med: compare the w2014 metric (calls per session, cost) for one week before and after the rewording |
| WP-17 | 586 | "Its reply is a summary: re-open or re-run what your result rests on before you act" | V1 | REWRITE more narrowly: "check the line a subagent cites before a consequential action rests on it". | w4599 (Anthropic article), no failure id | no | sourced | low |
| WP-18 | 7453-7454 vs 7462-7466 | the ff-pr push procedure (merge base only on conflict, push, open, check landed) told twice | D1, P1 | MERGE: tell the procedure once in Git. Waiting on CI keeps the goal: "push with ff-pr, then blocked_on ci:<repo>#<n> and end the turn; ff-pr merge on green". The internal steps of `ff-pr push` are its own (`--help`). | w2015 (CI polling at 7% of calls); merge-tree rule pinned by evidenceRules.test.ts | MERGE_RULES: owner 2026-10-02 "stop holding prs, just merge them" | measured | low (update the test regexes) |
| WP-19 | 7454 | "do not poll it with `wake_me` or `gh pr checks`" | D1 (waitGuard) | SIMPLIFY. waitGuard refuses `gh pr checks`; keep only "wait with blocked_on ci:" | w2015/w2008 | lothsahn | sourced | low |
| WP-20 | 7445 vs waiting_on_person tool desc (1,883 B) | "Never ask a person for a computer … waiting_on_person refuses a question whose only ask is…" | D1 (tool desc and the tool's refusal) | SIMPLIFY the section to its when-to-use line and the still-open line. Card format, the computer ask and locked screens are refused by the tool and explained in its description. | none named in the brief; the tool refuses it | no | sourced | low |
| WP-21 | 7448 vs blocked_on tool desc (1,914 B) | deploys ["portal"], reports, cancel_wake, a hold lifted while a gate is open | D1, O1 | SIMPLIFY to the when (a wait on something you cannot move) and the line to end with. Leave the argument detail to the tool description. | none found | no | guess (that the description carries all of it; check while editing) | low |
| WP-22 | 7442 vs workerRules.ts:33 | unity-slot run, `run_in_background` + `timeout` 7200000, `--detach`, the urgent release | D1 | MERGE: keep in the brief "restart your editor with the unity tool; other Unity launches go through unity-slot: `read_rules unity` first". The brief already says to read the topic before the first launch. | w1874, w1628 (lothsahn 2026-10-20), w1656 | OWNER-RULE for w1628 (player builds need no plan) | measured (the duplication) | med: a queued build killed at 30 min was the reason (w1874 area). Check that batch builds still carry the timeout after the change (grep transcripts for `unity-slot run` without 7200000). |
| WP-23 | 7442 | "Use the tool, never taskkill or kill … the harness refuses killing Unity by hand" | D1 (guard) | SIMPLIFY to the clause about the tool only. | the guard | no | sourced | low |
| WP-24 | 7466 | "Never force-push anywhere." (also in the CLAUDE.md trunk rules it cites) | D1 | KEEP once; the test pins it. | CLAUDE.md trunk rule | owner (CLAUDE.md) | sourced | n/a |
| WP-25 | 628 | "Say what every id is, every time: … on every appearance" | P1, O1 | SIMPLIFY the scope to "in text a person reads, the first time an id appears". The rule is aimed at reports, but "every time" makes the model pad internal reasoning. | lessons/say-what-an-id-is.md (no wNNN found) | no | guess (the padding effect) | low |
| WP-26 | 623-648 | spend money: ask first; NEWER_THAN_TRAINING; merge your own PR | none | KEEP. | w208 (ad campaign, Ben: "If its spending actual money then yea, ask me"); Lens Scout w4 2026-11-13 (Ben); owner 2026-10-02 | OWNER-RULE (Ben) | sourced | n/a |
| WP-27 | 489; intakeRules.ts:623, :696+ | "Report: <report id>" line in DISCORD_RULES, END_RULES and CRASH_FIX_POLICY step 6 | D1 | Say it once per prompt. A crash-diagnosis worker gets END_RULES and CRASH_FIX_POLICY in one message. | FFBox's report linking | lothsahn (FFBox owns #bug-reports, docs/intake.md 2026-09-30) | measured | low |
| WP-28 | 489 | `## Discord`: FFBox's channels, the CLI refuses agents' posts there | D1 (ffdiscord refusal, CLAUDE.md, workerRules discord-bug) | SIMPLIFY to the brief's pointer to CLAUDE.md plus one line. evidenceRules.test.ts already forbids restating "belong to FFBox: read their threads". | lothsahn 2026-09-30 | OWNER-RULE (keep the rule) | sourced | low |
| WP-29 | intakeRules.ts:648 and :696 | step 0, the duplicate check (w3250 list of PRs), verbatim in both policies | D1 (source only) | MERGE into one constant. A worker sees only one of the two (triage.class is desync or crash), so the prompt is not duplicated, only the source. | w3250: PRs #2164-#2168, #2541, #3248, #3249, #3254 duplicated an open PR | OWNER-RULE (both policies: lothsahn w358, w1827) | measured | low |
| WP-30 | intakeRules.ts:646-702 | the class 1/2/3 steps and steps 0-7 of the crash policy | P1 | KEEP. The owner set the order and its approval effect; rewording only. | w358 (lothsahn 2026-10-04), w1827 (lothsahn 2026-10-23) | OWNER-RULE | sourced | n/a |
| WP-31 | intakeRules.ts (nightly-run) | numbered steps 1-4, with check-ins every 25 minutes | P1 | KEEP the 25-minute cadence (it is tied to the idle reaper); let the worker judge the rest. | w3939 (beast's worker waited 3 h for a fixture) | no | sourced | med: watch nightly-run completion and reaper kills for a week |
| WP-32 | terseProse.ts:13/16 | `## Between tool calls (pilot)` at 50% | L1 | Decide the pilot. No result is recorded in the code, and its own baseline measured the target text at only 0.8% of what later calls re-read (2.8% of output). Either ship it at 100% with the "(pilot)" mark dropped, or cut it. | w1480 (lothsahn 2026-10-18: "pilot caveman") | lothsahn asked for the pilot (OWNER-RULE for removal) | measured | low: compare the 50/50 arms' output tokens, which the pilot already logs |
| WP-33 | autoCompact.ts:127/140; readChain.ts:12/15 | "## Compaction (pilot)", "## Read chains (pilot)" at 100% | L1 | REWRITE the headings without "(pilot)". Read chains: CUT the sentence. The hook's note explains itself when it fires, so the prompt line costs every session for no decision. | w2002, w2014 (7-day result) | no | measured | low |
| WP-34 | 7484 vs FILE_REPORT_TOOL | "ask them all together on one card … never one at a time or in chat" | D1 | MERGE into the file_report or waiting_on_person description. The brief keeps "a report only when asked or for a design/cost review". | none found | no | guess | low |
| WP-35 | 7438 | "a 'what you need to do' list for a person is a miss" | none | KEEP. It is short, and a guard cannot express it. | none found in comment | no | guess | n/a |
| WP-36 | tool descs, e.g. 367 TIMED_PLACE_TOOL | "(w1969, lothsahn: 'every time a worker needs an exclusive lock…')" | L1, O1 | REWRITE the tool descriptions and read_rules topics to "speak of now", as w1482 already requires of the brief: no wNNN, no dated quotes. The test checks only the brief, so 47 KB of descriptions and 12 KB of topics carry provenance the model cannot use. | w1482 (the brief's rule and test) | no | measured | low |
| WP-37 | workerRules.ts:26 (saves) | the old-root and pre-2026-10-11 layout fallbacks | L1 | CUT once no live branch predates game PR #4237 (2026-11-23). | w5557, w5306 | OWNER-RULE (lothsahn w5557: Steam Cloud) for the Steam part only | guess (branch ages not checked) | low: `git branch -r --contains` the PR's base |
| WP-38 | 564 (SHELL_STEPS), bashNudge.ts PREFER_TOOLS | "No other route" and prefer the tools; scripts in $TMPDIR; Python in a script file | none | KEEP. It rests on the approval prompts that block a worker. routeBrief (bashNudge.ts:157) is a ~1 KB brief for the route-building worker and fine as it is. | w1097 (lothsahn 2026-10-12), w5914 | OWNER-RULE (lothsahn w5914: "Make this part of the FF harness") | sourced | n/a |
| WP-39 | 7457 vs 585-588 | "Do not poll in the foreground for more than a few minutes" vs "Wait in one call … timeout of up to 600000" | C1 | REWRITE to one number: 10 minutes in one call, longer through wake_me. | w1478 | no | measured | low |
| WP-40 | 5 (noLoadTests line) | "(noLoadTests, w8509: lothsahn (w8509): 'Avoid load tests…')" | O1, L1 | REWRITE to the rule without the provenance; the id is printed twice. | w8509: beast's failing CPU | OWNER-RULE | measured | low |

Legend for the Code column: V1 verification rituals, P1 fixed process steps, R1 reasoning scaffolds, M1 mandated delegation, B1 boosters, D1 duplication, C1 contradiction, L1 stale lesson pile-up, O1 overlong text, T1 narrow overlapping tools, S1 hidden resource signals.

No R1, T1 or S1 findings on the worker side:
- **R1 (reasoning scaffolds):** none found in the worker prompt.
- **T1 (tools):** the narrow tools (switch_branch, unity, blocked_on) each enforce a boundary.
- **S1 (resource signals):** the prompt states the real limits: 30-minute background, 2 h task, timeouts, the 120k/150k compaction thresholds, and 249 calls per session.

## 3. Top 10 by expected value

The savings are estimates (guess) from the measured section sizes. Together they cut about 13-15 KB (~3.5k tokens, ~35-40%) from the 36.9 KB game-sandbox prompt. Every session pays that, on each of its ~249 calls.

1. **Disk space (WP-05..09, WP-07):** move the C:/AppData detail into read_rules cleanup, cut the sweep timetable, and reduce the guard re-explanations to one line each. 5.5 KB to about 2 KB. Owner rules are kept as rules.
2. **Waiting sections (WP-20, WP-21, WP-18, WP-19):** reduce `Waiting on a person`, `Waiting on other requests`, `Waiting on CI` and the ff-pr text in Git to their when-to-use line and end-of-turn line, and let the tool descriptions carry the arguments. About 7.1 KB to about 2.5 KB.
3. **Fewer model calls (WP-15, WP-16, WP-17):** fix the stale 345k figure, which contradicts the 120k/150k Compaction section; turn the five-read delegation mandate into judgement; narrow "re-run what your result rests on". These carry the largest per-call cost effects in the post: delegation +55%, verification +23%.
4. **Processes you start (WP-11, WP-12, WP-14):** keep the goal and the `ff-leftovers end` step, cut the sweep timings, and reduce the bench-ticket paragraph to the rule plus the guard. About 3.2 KB to about 1.6 KB.
5. **Unity (WP-22, WP-23, WP-03):** reduce `## Unity` to editor control, the pin and "read_rules unity before other launches". About 2.2 KB to about 0.8 KB. Measure the 7200000-timeout use first.
6. **Daemon-folder bullet (WP-04):** reduce it to one line; daemonReads' refusal already lists the commands. About 1.1 KB to about 0.2 KB.
7. **Pilot sections (WP-32, WP-33):** close the terse pilot at 50%, which still has no recorded result. Drop "(pilot)" from the two sections at 100% and cut the read-chain sentence.
8. **Provenance in tool descriptions and topics (WP-36, WP-40):** apply w1482's "speak of now" rule there and extend its test. This affects on-demand text: 47 KB of tool descriptions, which matter most on ToolSearch-heavy sessions.
9. **Boosters (WP-01..03):** remove the 5 capitalised boosters and the switch_branch duplicate. A tiny change in bytes, but the post measured boosters at about +11%, and the change is free.
10. **Discord and "Report:" duplication (WP-27, WP-28, WP-25):** say each once per prompt, and scope "say what every id is" to the first appearance in text a person reads.

**Before any of this ships:**
- evidenceRules.test.ts pins many exact phrases, so update it along with the text.
- No size test exists for the worker brief. Add a byte budget like the coordinators' one, so the brief does not grow back.
- Run the before/after on the w2014 metrics the read-chain pilot already logs (calls per session, cost per request).
