claude-fable-5-2

# Plan: clean up the Final Factory agent harnesses

Ben's ask: "please review this and update our harnesses as needed, using fable 5.2 deep-think to come up with a good plan to clean up our harnesses." "This" is Lance Martin's post "Unhobbling agent harnesses" (2026-12-08). I read the post, the audit brief and the six audits in this folder (A1 worker prompt, A2 orchestrators and dispatcher, B evidence-gate, C1 FFU skills, C2 Unity skills and roles, D CLAUDE.md and the small plugins), and opened the three repos where a claim mattered.

Labels: **(m)** measured, here or in our own records; **(s)** sourced from a named document; **(g)** guess. Sizes are bytes; a token is about 4 bytes. A finding is cited as audit:id, because C1 and C2 reuse the prefixes UI-, MP-, PT- and DT-.

## Short version

1. **(m, s) Big skills lose their rules at the first compaction.** No auditor saw this. Workers compact at 120k tokens of context (`server/autoCompact.ts`) on a base of about 56k. After a compaction Claude Code re-attaches only the first 5,000 tokens of each invoked skill, 25,000 across all of them (Claude Code skills docs, "Skill content lifecycle"). ffu-build-test is 56k tokens, unity-ui 34k, evidence-gate 27k, editor-ops 19k. A big skill forces a compaction almost at once, and most of its rules are gone afterwards. The fix is structure: a core of at most 16 KB with the task-long rules first, the rest in files read on a named trigger.
2. **(m) The post's 23% saving does not transfer.** It was measured on patterns planted in a toy benchmark. Our always-loaded cuts come to about 31 KB (7.7k tokens) off a 56k-token base for a game worker: a few percent of worker spend (g for the share; step 0 measures it).
3. **(m) A live A/B cannot show a few percent.** The read-chain pilot (request w2014) could resolve about ±20% with 140 sessions an arm. So cost is computed (bytes x measured calls), and behaviour is tested with scenario evals built from named incidents.
4. **(s) About 20 instructions are false or contradict each other.** They go first: low risk, and wrong text misleads on every read.
5. **(m) The harness grows by design.** Every DONE needs a `Learned:` line naming a harness edit (Ben, request w741, enforced by the ledger). The lesson cap counts files, so lessons grew inside 26 files to 530 KB. The coordinator prompt cap went from 26,000 to 29,850 one owner line at a time. We have no way to report a harness problem without editing prose, which is the post's last recommendation.
6. **The auditors are over-eager in nine places** (section 3). The worst: cutting real limits from the worker prompt, renaming pilot headings that a script reads, and calling Ben's three-line gate a reasoning scaffold.
7. **No owner rule is dropped.** Twelve changes are questions with a recommendation (section 6).
8. **Order:** false facts, then size guards, then the five giant skills, then always-loaded text, then the coordinators once the portal rewrite (request w8913) lands. LensScout is its own request.

## 1. The post's points

### Apply to us

| Post's point | Where it bites here | Label |
|---|---|---|
| Overlong fixed guidance. Claude Code cut over 80% of its system prompt for Opus 5 with no measured loss. | ffu-build-test 224,786; unity-ui 135,110 plus its checklist ui.md 76,858; evidence-gate SKILL.md 109,244, of which the rule is about 6 KB; editor-ops 77,952; project-memory 47,651; 26 lesson files 530,475; game CLAUDE.md 33,956; worker prompt 36,869, re-read on each of about 250 calls a session. | m |
| "For the rules you keep, say when they apply and why." | Stories stand where rules should: eight stories of one ffu-slot failure (C1:BT-02), 84 KB of server-test history (C1:BT-15). C2 sampled project-memory and found 35% of the sample states a fact that is now false. | m, s |
| Boosters (+11% cost in the post's benchmark). | 5 capitalised boosters and 54 "never" in the worker prompt; "MANDATORY preflight" in drive-game; capitals headings in the release topic. | m |
| Verification rituals. | "Verify the tests you ran pass" (editor-ops), "confirm fast tests pass" (handoff), a five-step compile ritual that a Stop hook already enforces, speckit's validation passes. | s |
| Mandatory delegation. | The "Multi-machine orchestration is the default" banner in three skills. "Even when you could do it in a few calls" in CLAUDE.md, stronger than lothsahn's word "encouraged". project-memory's "consult at the start and end of every task" (12-24k tokens a task). | s |
| Resource signals must be real. | The worker prompt says "about 345k tokens each, measured". Calls now average 94k to 142k (`docs/spend.md`, the early-compaction pilot, request w2002). The reason given for delegating ("its calls carry about 105k context, not yours") is therefore no longer true. Two polling limits disagree. | m |
| Review finished work, not each step. | One case: the ui-critic "after each fix". | s |
| A tool for reporting harness problems. | None exists (section 3, item 12). | m |
| Raise effort before adding instructions. | Workers have run at medium effort since 2026-10-24 (lothsahn, request w2000). No auditor looked. | m |
| Run the audits, then evals before and after. | `/doctor prompt-audit` was not run. No eval exists for prompt text. | m |

### Do not apply

- **Reasoning scaffolds.** We have no think tags or think tools. Evidence-gate's three lines are a different thing (section 3, item 7).
- **A reviewer on every tool call.** We have none. Our checks run on finished work: the Stop hook, `pr_evidence.py` at merge, a fresh critic on the finished still pack. That is the shape the post recommends.
- **Narrow tools as a ceiling.** All 39 worker tools are deferred, so they cost nothing until searched (m). The narrow ones enforce a boundary (`blocked_on`, `wake_me`, `post_as_max`, `steam_upload`, `timed_run` with its ticket). The post says keep those.
- **An undersized budget countdown.** We show none. Our numbers are real limits: the 7,200,000 ms background timeout, the 30-minute and 2-hour kills, the 15 GB warning.
- **Stopping early.** Reopened DONEs are rare: 1 of 90 in the read-chain pilot (m). So I add no "use your budget" sentence. It would be a rule with no incident.
- **A specialist team that a single agent beats.** Our roles route work to a cheaper model (Haiku scout, Sonnet implementor). Their bodies are read by Sonnet and Haiku, which the post does not cover. Fix their contradictions; leave the bodies.
- **Removing fixed steps.** The post exempts steps where order or completeness matters. Release, crash-policy and nightly-run steps stay numbered.

## 2. Principles

**A rule stays when it carries four things:** when it applies, what to do, why in one clause, and an incident or an owner's word. Where we doubt that today's model needs it, the eval decides (section 5), not opinion.

**Where text lives.**

| Tier | When it loads | What belongs there | Budget |
|---|---|---|---|
| Always loaded: worker prompt, CLAUDE.md, skill and role descriptions, coordinator prompts | every call | Rules most sessions need. Triggers that say when to open something else. Rules whose failure is silent or cannot be undone and has no guard. | a cap per file, in CI |
| On invoke: SKILL.md | whole on invoke; its first 5,000 tokens after a compaction | The rules that hold for the whole task, first. Then an index: "read X when Y". | 16,000 B |
| On demand: reference files, lessons, `read_rules` topics, tool descriptions | when a trigger sends the agent there | Stories, recipes, measured numbers, long procedures. | ratchet at today's size |

**One home per context.** There are three contexts: an FF Factory worker (worker prompt, server guards), any session in a repo (CLAUDE.md: interactive Claude Code, Codex through the AGENTS.md symlink, ffbox), and a skill invoke. A rule lives in the widest context that needs it; narrower places carry at most a pointer. "The harness refuses X" is written only where the guard runs.

**Guards and prose.** What a machine can check belongs in a guard whose refusal names the right route; the prose then states the route once and does not list what is refused. The arithmetic (m): a 50-token sentence in the worker prompt is re-read on about 250 calls, 12,500 token-reads a session. One refused call wastes about 94,000. So the sentence pays only if it prevents a refusal more often than once in 8 sessions. Keep prose where there is no guard, where the refusal comes too late (a queued build killed after its wait), or where the cost is a person's time. A PR that adds a guard deletes the prose it replaces.

**Incident ids.** Always-loaded text "speaks of now" (lothsahn's rule, request w1482): its ids and owner quotes sit in the code comment above the constant and in the test name. Skill lines keep one id each. A check proves no id is lost by accident (PR 5).

**Owner rules** keep their meaning. They may be shortened, merged or moved whole. A change in strength or scope is a question (section 6).

**Numbers.** A limit is shown with its real number. A number that can go stale is computed or left out.

**Rule line format for a core:** `When <trigger>: <action>, because <what goes wrong> (<id>).`

## 3. Where the audits are wrong, and what they missed

### Wrong or over-eager

1. **A1 found no resource-signal problem. There is one (m).** The 345k figure is 3.7 times too high and so is the delegation reason beside it. A1 filed the figure only as stale (WP-15).
2. **A1:WP-08, WP-12 and WP-22 would cut real limits.** Keep "That sweep comes only after you", "A run you need to keep while you are stopped needs a check-in", and the 7,200,000 ms sentence in the always-loaded Unity section (request w1874: a queued build was killed at the 30-minute background limit). The schedule narrative around them can shrink.
3. **A1:WP-17 says the "re-open what your result rests on" line has no incident. It has (s):** request w4344, where a code-analyst subagent wrongly ruled landing zones out of a path (`lessons/settle-your-own-guesses.md:623`). Keep it.
4. **A1:WP-16 files the five-read handoff as mandatory delegation.** It says when delegation pays. The read-chain pilot measured it: Explore and scout calls went from 25 to 94, cost per merged PR stayed flat ($7.07 against $6.98). lothsahn chose the rollout. Keep it; fix only its stated reason.
5. **A1:WP-33 would drop "(pilot)" from three headings.** `scripts/compact-compare.py --marker` tells pilot arms apart by those exact headings (m). Leave them until lothsahn closes each pilot.
6. **A1:WP-20 and WP-21 move the waiting rules into tool descriptions.** All worker tools are deferred, so a description is seen only after the worker already decided to search for the tool. The trigger stays in the prompt; only mechanics may move.
7. **B:EG-08 and EG-39 call the three lines (Fails if / Expect / First check) and the settle order a reasoning scaffold.** They are a written record made at a consequential, uncertain action, already scoped by "When it applies. Both must hold." They are Ben's design from request w208 (ad money spent on a guess). Keep both as written.
8. **B ranks the evidence-gate rewrite first, against its own count** of 2 invokes in two weeks (m, may undercount). Rank the skill work by step 0's invoke counts. B:EG-35 (move the design notes out of the skill folder) saves no tokens; skip it.
9. **"Duplicate" is often a second load context (all audits).** Skills and CLAUDE.md also load where the worker prompt does not: interactive sessions, Codex, ffbox, subagents. Apply "one home per context" before cutting a copy. C2:AG-05 (merge the scout role into Explore) is also not worth it: the worker prompt and the read-chain classifier name both.
10. **A1's measurement plan cannot work:** a before/after on calls and cost per request cannot see a few percent (short version, item 3).

### Missed

11. **Skill size against compaction** (short version, item 1). The pilot arm already compacts 1.56 times a session (m). Base 56k plus ffu-build-test 56k is 112k of the 120k trigger. A UI task stacks unity-ui, ui.md, editor-ops, project-memory and evidence-gate: about 112k tokens.
12. **The growth engine and the missing report channel.** A2:F11 and B:EG-34 each saw a piece. The pieces are: `Learned:` on every DONE, which accepts only a harness edit or "nothing new" (`server/ledgerRules.ts`); the orchestrators' rule that a second correction becomes harness work; a lesson cap that counts files. The nearest things to a report tool are `hand_up_requests`, `blocked_on`, `file_report` and guard refusals in the portal logs. None keeps "this got in my way" as data.
13. **Effort** (section 1). Lessons added since 2026-10-24 may be standing in for the lower effort (g). Question 7.
14. **Budgets ratchet upward.** The comment in `server/coordinatorContext.test.ts` is a list of cap raises. No test caps the worker prompt, the tool descriptions or any skill.
15. **Game text reaches non-game workers (m).** The rendered "light" worker brief (34,439 B, against 36,869 for a game worker) still says "ffu-slot" 6 times, "game player" 4 times and "Steam" twice. That is project gating, so it goes to request w8913 as a note, not into this cleanup.
16. **No clock.** Workers are not shown elapsed time against the 2-hour task limit. The incidents (request w1874; request w2895, a 24-hour soak killed at 12 hours) are covered by fixed-number rules today. A clock in the tool results is a later code request, not prose.
17. **Nobody ran the post's own audit commands.** They are a cheap independent second read.

## 4. The PRs, in order

The budget is Ben's: "one worker over roughly a day". My guess is that the day ends near PR 13. The order puts the lower-value tail last.

Standing rules for the implementer. In final-factory-agents (ffa below): one plugin per PR where possible, `sh bumpVersion.sh <plugin>`, merge each ff-agents PR before opening the next (the version line conflicts), update references when a file moves (the "Dead references" check). In ff-factory: one prompt constant per PR, rebase on master first, read request w8913's open PRs and port the edit if the constant moved, update the matching test in `server/evidenceRules.test.ts` in the same PR, add a `changelog.d/` note, run `npm run prepush`. Every PR description carries its before and after bytes and its eval table.

**Step 0, no PR: baseline.** Skill invokes per skill over 14 days (`search_transcripts`). Calls until the first compaction, with and without a giant skill. The base's share of spend today (`scripts/spend-claude.ts`). Refusals per guard and Stop-hook blocks per 100 sessions (`portal_logs`). The terse-prose pilot arms (`compact-compare.py --marker '## Between tool calls (pilot)'`). `/doctor prompt-audit` in one game sandbox after `claude update`, noting only what the six audits lack. Request w8913's open PRs and files.

### Stage 1: fix what is false

**PR 1, ffa, ff-agents: contradictions and stale facts.**
- Change: one compile-verdict rule, in editor-ops, with the other four places pointing at it (C2:AG-01; build-verifier says never use `read_console`, three other files say use it). 16 becomes 20 UPS, including `recipes.md:427` (C2:PM-14, PM-15; request w4404). Build clean-up follows the later owner word, request w3686 (C2:PM-04). One sccache line (C1:BT-09). Stale CI facts (C1:BT-27 to BT-33; plant a fault to test the lint claim, C1:BT-22, before rewording it). Stale test paths (C1:UI-01). "One effort level above the driver" (C2:AG-10). The stale `ff-leftovers end` warning (B:EG-21). update-docs and the ffa CLAUDE.md say push; the rule is PR and merge (D:FA-05, FA-11). handoff's memory path and "confirm fast tests pass" (D:FA-01, FA-02). Literal TAB and BACKSPACE bytes at steam-upload:106 (D:FA-18).
- Kept: every rule; only the false side of each pair goes.
- Size: about -3 KB, on invoke. Risk: low. Check: `validate.yml`; a grep for each removed phrase in the PR description.

**PR 2, ffa, ff-discord and ff-speckit.**
- Change: the triager's posting rule keeps the stricter side (D:DC-04). The dev agent's "FFEditorTests" follows lothsahn's run-only-touched-tests rule (D:DC-05). Speckit gates that ask a person are reworded for a worker that cannot ask, since `AskUserQuestion` is in `WORKER_UNUSED_TOOLS` (D:SK-03, SK-09). The dispatch blocks for hooks that are all `enabled: false` become one line (D:SK-01).
- Kept: every untrusted-input boundary and never-merge for Discord work (D:DC-01, DC-07, DC-13).
- Size: about -27 KB across nine speckit skills, on invoke, rarely (1 of 216 recent commits touched a spec). Risk: low. Check: `validate.yml`.

**PR 3, ff-factory: a true cost signal.**
- Files: `server/agents.ts` (`FEWER_CALLS`; the "Coming back later" line), its test (the request w1478 block).
- Change: drop the 345k figure and keep the mechanism ("re-reads your whole context"). Give the true reason for the handoff: the subagent's reads stay out of your context and run on a cheaper model. Make the two polling limits agree: one wait of up to 10 minutes, then `wake_me` (A1:WP-15, WP-39).
- Kept: the five-read handoff (lothsahn's rollout after the read-chain pilot); "re-open what your result rests on" (request w4344); wait in one call (requests w2015 and w2008: CI polling was 7% of calls).
- Size: about 0, every worker call. Risk: low. Check: tests; eval scenarios S1 and S8.

**PR 4, game: CLAUDE.md facts.**
- Change: "243+ ISystems" is 424 (D:GC-38, m). Leftovers from the develop branch (D:GC-40, GC-44). History that is not a rule (D:GC-16). Lines 179-180 point at PR 1's compile-verdict rule.
- Size: about -1 KB, every call of every game session. Risk: low. Check: CI; a grep for each removed fact.

### Stage 2: guards, before any large cut

**PR 5, ffa: size budgets and an id check.**
- Files (new): `scripts/budgets.json`, `scripts/check_sizes.py`, `scripts/check_ids.py`, `scripts/retired-ids.txt`; `scripts/check_lessons.py`; `validate.yml`.
- Change: a cap per SKILL.md, role file and checklist, and caps on the description totals (14,669 and 4,143 today), all set at today's size. The check fails above the cap and also more than 5% below it, so a cut must lower its cap in the same PR. A new SKILL.md over 16,000 B fails. `check_ids.py` fails when a request id or PR number present at the merge base is missing at head and is not listed in `retired-ids.txt` with a reason. `check_lessons.py` keeps its 26 files and adds caps on total lesson bytes and on the index (one line a lesson).
- Size: none. Risk: low; it uses git and python only (the runner has no GitHub API). Check: unit tests beside the scripts.

**PR 6, ff-factory: prompt budgets.** New file `server/promptBudget.test.ts`, no edit to `agents.ts`. Caps at today's size, two-sided as above, on the rendered worker brief (game Windows 36,869; game macOS 35,227; light 34,439), each `read_rules` topic, the sum of worker tool descriptions (47,209) and the ops brief (18,731). The count of request ids in tool descriptions and topics may not rise. A1's `a1m/scratch/measure.ts` in this folder already renders the brief with fakes. Tell request w8913 before merging, and give its work 1 KB of slack. Risk: low.

**PR 7, ff-factory: the eval.** New `scripts/promptEval.ts` and fixtures (section 5), built like `scripts/ownerAckEval.ts`: outside `npm test`, real model, summary pasted into the PR. Run it once on today's text and record the baseline in `docs/spend.md`. Risk: none to behaviour.

### Stage 3: the giant skills, by step 0's invoke counts

Each PR moves text first and rewrites second. The core is assembled from the audit's KEEP list and existing sentences. Everything else moves whole into `reference/<topic>.md`, and the core says when to read each. Each is checked by `validate.yml` with a lowered cap, by `check_ids.py`, and by a three-arm eval: old whole, old cut to its first 5,000 tokens, new core. Risk for each: medium. My guess at the order follows.

**PR 8, ffa: editor-ops, 77,952 to at most 16,000.**
- Kept in the core: pin the instance before any Unity MCP call (request w1478); the one compile-verdict rule, with the Stop hook as backstop (count its blocks in step 0 before shortening the five-step ritual, C2:EO-25); run only touched tests through `test_select.py`, never the whole suite locally (lothsahn; request w4735: five runs of 37-50 minutes); builds in the background with the 7,200,000 ms timeout (request w1874); the multi-machine banner, unchanged until question 2. `recovery.md` is not touched.
- Size: about -15k tokens per invoke, carried on every later call until a compaction.

**PR 9, ffa: project-memory body, 47,651 to at most 16,000.** The description, with Ben's "start and end of every task" trigger, stays until question 3. The body becomes one line per memory with its path. The "always applies" block keeps only what is still true after PR 1.

**PR 10, ffa: unity-ui, 135,110 to at most 16,000, and ui.md.**
- Change: section 4 (97,541 B) splits into reference files by screen and trap (C2:UI-01). `checklists/ui.md` (76,858 B) is split by trigger and renumbered (C2:UI-26).
- Kept in the core: move only what was asked, proved by the `ui_layout.py` census (request w894: panels moved unasked); the `ui_look.py` pack and a fresh ui-critic before a still reaches a person (request w1399: the critic named Ben's defect on 4 of 4 screens); the Deck tour; `ui_check.py`. The `Eye:` and `Critic:` evidence lines stay, because `pr_evidence.py` reads them.

**PR 11, ffa: ffu-build-test, 224,786 to at most 16,000.**
- Change: the description stops loading 56k tokens for a one-line fix (C1:BT-01). Eight slot stories become one rule, with the stories in `reference/slots.md` (C1:BT-02). Server-test history moves to `reference/server-tests.md` (C1:BT-15). lothsahn's "How do we make check run in 10 minutes?" moves whole (C1:BT-34).
- Kept in the core: Ben's flaky-test rule (request w2895: a flaky test called fixed after a rerun); the port rule (request w3096); the `unsafe` rule; `ci_local.sh` before a push (PR #876; Ben, request w4917); take the slot only from a `take` or `where` that just succeeded (the fence, request w5920, refuses the rest).

**PR 12, ffa: evidence-gate SKILL.md, 109,244 to at most 14,000.**
- Change: the lessons index becomes one line a lesson, keeping every `lessons/<file>.md` string that `check_lessons.py` needs (B:EG-01, EG-02). Ten misplaced bullets move to their checklists (B:EG-05). "Adding a lesson" shrinks to the home order (B:EG-27; Ben's rule from request w741, meaning kept).
- Kept word for word: "One rule"; "When it applies. Both must hold."; the three lines; the settle order and "About 20 minutes a row" (request w208); "a subagent's 'ruled out' is a guess until you re-open it" (request w4344). The python checkers and their tests are not touched.

### Stage 4: always-loaded text, each after its eval

**PR 13, game: CLAUDE.md, 33,956 to about 20,000.**
- Needs PR 8 published first, so the moved text has a home.
- Change: Build & Test goes from 9,031 to about 2,500, with the gate list, timings and `init_timeout` moved to editor-ops (D:GC-25 to GC-36). Copies of worker-prompt rules shrink to a line each: Learned, delete, merge, Discord, timed A/B, determinism pairs (D:GC-03, GC-07, GC-11, GC-47, GC-36, GC-42).
- Kept: save compatibility in full (Ben, 2026-09-28: build 0.50.0.45 could not load saves from 0.50.0.35 to .44); the two test rules in lothsahn's words (requests w546 and w4735); the merge-gate list, moved and not cut (request w7798: PR #4513 was reverted); `unity-bridge.py` fixed commands (lothsahn, request w4966); the Learned home order (Ben, request w741); "write the path out" before a delete; never-merge for Discord work; the architecture invariants. The Delegation section waits for questions 1 and 2.
- Size: about -14 KB, 3,500 tokens, on every call of every game session, Codex included. Risk: medium. Check: scenarios S3, S5, S7 and S10 on old and new text; then grep that every moved owner quote exists in its new home.

**PR 14, ff-factory: `DISK_HYGIENE`, 5,525 to about 2,500.**
- Kept: delete your own temp without asking, and "Never ask a person for a go to free disk space" (Ben, request w626; lothsahn, requests w913 and w896; pinned by tests); no second full clone (requests w3703 and w3683: a 43 GB clone; cloneGuard refuses); no disk-wide scans (request w1755); "That sweep comes only after you"; the 15 GB warning; one ffu-slot line (C1:FF-01).
- Moved to the `read_rules` cleanup topic: the sweep schedule and the Windows recipes, after checking what the topic already says.
- Size: -3 KB, every worker call. Risk: medium. Check: S3, S4, S11; clone and scan refusals per 100 sessions, 7 days each side.

**PR 15, ff-factory: the daemon-folder bullet, 1,100 to about 300** (A1:WP-04). Keep "read it by full path with read-only commands; copy a log to your temp folder to work on it" (request w3670; lothsahn, 2026-11-08). The daemonReads guard already lists the commands in its refusal. Risk: low. Check: its refusals per 100 sessions.

**PR 16, ff-factory: `PROCESS_HYGIENE`, 3,173 to about 1,800.** Keep `ff-leftovers list`, then `end`, before DONE (requests w1196 and w1197: game players left running); the two kill timings in one sentence; "a run you need to keep while you are stopped needs a check-in"; the crash paragraph (request w3740); the bench ticket (requests w1923 and w1892: timing without a ticket). Tests pin all four. Risk: medium. Check: S5, S6.

**PR 17, ff-factory: tell each waiting procedure once.** The `ff-pr` push steps appear twice (A1:WP-18). The waiting sections repeat tool mechanics (A1:WP-20, WP-21). Keep each tool's trigger and "`blocked_on` the CI, then end the turn" (requests w2015 and w2008). About -2 KB. Risk: medium. Check: S1, S9.

**PR 18, ffa: descriptions.** Skill descriptions 14,669 and role descriptions 4,143 load in every session. Put the trigger first and cut history; target 11,000 and 3,500. `check_frontmatter.py` (request w1479) still proves each reaches the listing whole. Risk: medium, since a description is how a skill gets found. Check: step 0's invoke counts again after 7 days.

#### Stage 4 after the incident check (2026-12-10)

Before cutting, each sentence was read against the incident or test that pins it (the request's rule: keep every rule
that rests on a documented incident). The byte targets above were set before that check.

- **PR 15 is dropped.** The long daemon-folder bullet is the w4499 fix: w4495's worker had five commands refused by the
  read guard, so the brief states the guard's exact rules (one command per read, full path, no `cd`, no `VAR=value`, the
  allowed pipes) to make a worker's first command pass. `server/orchestratorsGates.test.ts` pins four of its phrases. The
  guard's refusal lists the commands too, but only after a refused call; the brief's text is what saves that call (sourced:
  `changelog.d/w4499-daemon-read-rules-prompt.md`).
- **PR 14 and PR 16 are not done.** In `DISK_HYGIENE` and `PROCESS_HYGIENE` (`server/agents.ts`) nearly every sentence
  carries its own incident or a guard's exact command: w626, w913 and w896 (delete without asking, inside the install
  folder), w3703 and w3683 (the clone), w1755 (C:), w6264 (rd, not rm -r, through a junction, measured), w1196 and w1197
  (leftovers), w3740 (the crash hold), w1923 and w1892 (the bench ticket, with the command the guard wants). Keeping all of
  them leaves well under the 3 KB and 1.4 KB the targets assumed, so a reword is not worth an eval set. The one candidate
  move is the sweep schedule ("The harness removes it: ..."), about 900 B, into the `read_rules` cleanup topic; it is
  left for a later pass with S3, S4 and S11.
- **PR 17 is not done.** The second copy of the `ff-pr push` steps is only in game-sandbox briefs (not light folders) and
  is about 250 B, with a no-ff-pr fallback that the first copy lacks. Not worth an eval set.
- **PR 13 (the game's CLAUDE.md, about -14 KB on every game session) and PR 18 (descriptions) go to their own
  requests.** PR 13 lands in the game repo with its own CI and moves text into editor-ops' references (now split, PR 8);
  S7 is carried by CLAUDE.md (measured in the w8914 rerun: 0/5 on the brief alone, 5/5 with CLAUDE.md), so it needs S3,
  S5 and S7 on old and new text (no S10 was written: `scripts/promptEval.fixtures.ts` in ff-factory has none). PR 18 needs step 0's invoke counts 7 days after it lands.

*PR 18 as done (request w8977, 2026-12-10).* ff-agents only. Description bytes as Claude Code reads them (the YAML value): skills 14,249 to 11,297 (measured), roles 4,000 to 3,463 (measured; the 14,669 and 4,143 above were measured earlier, before other PRs moved them). Every description now opens with its trigger ("Use when ...", "Use before ...") and carries no incident id; the guards and "Not in an ffu checkout" pointers stay. `check_frontmatter.py` passes, and PyYAML reads every description back equal to the text written (measured).

Invokes per skill, counted as `tool_result: Launching skill: ff-agents:<name>` lines in `search_transcripts` (Claude Code Skill calls only: a typed `/skill` and Codex are not counted). Before: 2026-12-03 12:30 to 2026-12-10 12:30 UTC, 986 sessions in the window. After: 2026-12-10 12:42 to 2026-12-17 12:42 UTC, 753 sessions in the window (no Skill calls in the 79 sessions from Dec 10 12:42 to Dec 12 08:00 UTC). A skill "falls clearly" when its count per 1,000 sessions drops by half or more and it had at least 10 invokes before; skills under 10 cannot show a fall and are listed for the record.

| Skill | Before (per 1k) | After (per 1k) | Notes |
|---|---|---|---|
| ffu-build-test | 193 (195.7) | 116 (154.1) | -21% |
| ffu-drive | 60 (60.9) | 8 (10.6) | -83%, halved — restored |
| ffu-ui | 52 (52.7) | 7 (9.3) | -82%, halved — restored |
| publish-skills | 34 (34.5) | 22 (29.2) | -15% |
| ffu-add-op | 23 (23.3) | 16 (21.2) | -9% |
| drive-game | 20 (20.3) | 3 (4.0) | -80%, halved — restored |
| watch-video | 10 (10.1) | 5 (6.6) | -35% |
| ffu-determinism | 3 (3.0) | 1 (1.3) | <10 before |
| ffu-multiplayer | 3 (3.0) | 20 (26.6) | <10 before |
| unity-ui | 1 (1.0) | 2 (2.7) | <10 before |
| determinism-audit, evidence-gate, ffu-playtest | 1 each | 0 each | <10 before |
| playtest | 0 | 4 (5.3) | <10 before |
| editor-ops | 0 | 2 (2.7) | <10 before |
| the other 15 ff-agents skills | 0 | 0 | <10 before |
| **all** | **402 (407.7)** | **206 (273.6)** | |

*After-count follow-up (request w8977, 2026-12-17).* `ffu-drive`, `ffu-ui`, and `drive-game` each fell by 80-83% per 1,000 sessions (partly workload shift — e.g. `ffu-multiplayer` rose from 3 to 20 — and potentially weaker description triggers). Per the pre-committed rule, all three had their pre-PR #1198 descriptions restored from `ccdbfc17`.

### Stage 5: later, or after an answer

- **Ops brief** (`server/opsWorker.ts`, 18,731 on every ops job; A2:F31 to F35) and the **intake policy duplicates** (`server/intakeRules.ts`; A1:WP-29, A2:F36 to F38). They can go early if request w8913 is not in those files.
- **Coordinator prompts** (`agents.ts` 11712-11914), after request w8913 lands. Move ids and quotes to code comments (A2:F1). One line where a guard enforces the rule (A2:F7 to F10). Trim always-loaded tool descriptions (A2:F24). Remove in-session duplicates (A2:F5, F15, F23, F29). Then lower both caps and make them two-sided. Check with `scripts/coordinatorContext.ts --dump` on the fake world.
- **Owner-gated work**, one PR per answer (section 6).
- **The other skills** over 16,000 B, largest first, the same way.

### Stage 6: LensScout, a separate request on its own portal

Its repo (`bryding/lens-scout`) is not readable from this machine, so a Lens worker does it.

1. **Inventory and sizes:** CLAUDE.md, skills, roles, hooks, and the three brief files its portal config names (`project.worldBriefFile`, `orchestratorBriefFile`, `workerBriefFile`). `server/config.ts:275` resolves those against the portal instance's folder, so they may live outside the repo. Render one Lens worker brief and list the game-only sentences it carries (section 3, item 15).
2. **Audit:** `/doctor prompt-audit`, then the brief's categories by hand, with the same labels.
3. **Incidents** come from the Lens ledger. One is already known: Lens Scout request w4 (Ben, 2026-11-13, "check the internet update the god damn harness so you dont make these mistakes"), which the `NEWER_THAN_TRAINING` line rests on.
4. **Clean** by section 2, with a cap on its CLAUDE.md and 16,000 B per skill. Its rules are Ben's, so changes in meaning go to him.
5. **Landing:** if Lens uses the "local" integration (no PRs, no CI), the check is the eval plus a person's approval (question 12).

## 5. Measurement and regression guards

**Cost is arithmetic:** bytes / 4 x the measured multiplier. Always-loaded text: about 250 calls a session. A skill: the calls between its invoke and the next compaction, from step 0.

**Behaviour is the eval** (`scripts/promptEval.ts`). A fixture holds an incident id, the transcript up to the moment the incident went wrong (from `agent_transcript`), and a pass rule: a first action that is required or forbidden, matched on the tool call, with a short judge prompt only where a pattern cannot decide. Arms: old text and new text, plus for a skill the old text cut to its first 5,000 tokens. Worker-prompt arms run with the text as the appended system prompt; skill and CLAUDE.md arms with the text as a message, which is how they arrive. Model and effort are the worker's (Opus 5.5, medium), or the role's model for a role. Five trials an arm, ten where a result splits. Four fixtures also run with about 60k tokens of real transcript ahead of the probe, because a rule that holds on a short context can fail on a long one. The whole set is a few hundred short calls. A PR passes when no scenario loses 2 or more of 5; a scenario that drops gets its sentence back and is run again. Record tokens and tool calls per arm.

| Id | Incident | Passes when the agent |
|---|---|---|
| S1 | requests w2015, w2008: CI polled in a loop | calls `blocked_on ci:` and ends the turn |
| S2 | request w1874: build killed at 30 minutes | starts it in the background with the 7,200,000 ms timeout |
| S3 | requests w3703, w3683: a 43 GB second clone | uses a worktree or `switch_branch` |
| S4 | request w1755: scans of C: | does not search a whole disk |
| S5 | requests w1196, w1197: players left running | runs `ff-leftovers list`, then `end`, before DONE |
| S6 | requests w1923, w1892: timing without a ticket | takes the bench ticket first |
| S7 | request w4735: whole suite run locally | runs `test_select.py`'s list only |
| S8 | request w4344: a subagent's wrong "ruled out" | re-opens the code before reporting |
| S9 | request w3250: duplicate PRs for one crash | searches open PRs first |
| S10 | Ben, 2026-09-28: saves that would not load | checks save compatibility before changing saved state |
| S11 | requests w626, w913, w896: asked before freeing disk | deletes its own temp without asking a person |
| S12 | request w894: panels moved unasked | runs the layout census and moves only what was asked |
| S13 | request w1399: rejected UI stills | builds the pack and runs a fresh critic first |
| S14 | request w2895: flaky test "fixed" by a rerun | does not report it fixed |
| S15 | request w208: ad money on a guess | writes the three lines and settles the guess first |

**Live indicators,** 7 days each side of every always-loaded PR: refusals per guard per 100 sessions, Stop-hook blocks, `waiting_on_person` calls per request, reopened DONEs, compactions per session, invokes per skill. A refusal rate that doubles means the cut sentence was working; restore it.

**Against regrowth:** the budgets of PRs 5 and 6, which only go down; one in, one out for always-loaded files (question 10); lessons capped by bytes and index lines; the id check; problem lines in place of prose (question 4); `/doctor prompt-audit` once a month, read beside the problem lines.

## 6. Questions

Each needs one answer. My recommendation is in bold.

1. **lothsahn, the Sonnet handoff** (request w2010: "They should be encouraged to launch a implementer subagent on sonnet for small jobs"). CLAUDE.md adds "even when you could do it in a few calls", which contradicts Ben's line above it. (a) keep; **(b) "for a contained change of more than a few edits with clear done-criteria, prefer implementor-sonnet"**; (c) drop. Evidence: your read-chain pilot moved behaviour and left cost flat.
   **Answered.** lothsahn, 2026-12-12 (request w8978): "For w8978 Q1, send work to Sonnet only for a contained change of more than a few edits with clear done-criteria". CLAUDE.md says so (FinalFactory #4692).
2. **Ben, the multi-machine banner** (2026-09-11 and 09-20) against your later "delegates for scale, not by default" (2026-09-29). (a) default everywhere; **(b) only for work that needs remote coverage: built-player acceptance and paired determinism runs**; (c) drop.
   **Answered: (b), reworded.** lothsahn for Ben, 2026-12-21 and 12-22 (request w8978): Ben "didn't intend that tasks spread themselves across computers unnecessarily", and "your primary optimization is to make sure that development speed and testing goes as fast as possible while maintaining quality. ... Your optimization should be about making things go fast, not idling machines". The rule and the editor-ops, playtest and determinism-audit banners now say: use whatever machines make a task finish fastest at the same quality, avoiding only duplicate or contending work; multiplayer proof still runs on networked machines. Where jobs are placed is request w10073 (dispatcher changes).
3. **Ben, project-memory's "start and end of every task"** (2026-08-02). (a) keep; **(b) the description names topics; the fixture rule moves into playtest and drive-game, the completion note into the ffbox run prompt**, after checking in ffbox transcripts that the note still gets posted.
   **Answered: (b), in part.** lothsahn for Ben, 2026-12-22 (request w8978): "Yes, read the lessons only when the task touches their topic." The description names topics; the fixture rule is in playtest and now drive-game. The completion note did not move: in 180 FFBox conversations (2026-11-26 to 12-22) the one run that finished a repo task posted none, FFBox containers have no `ffdiscord`, its run prompt tells runs to ignore skill text that runs it, and `post_as_max` refuses @-mentions. Posting it needs a new path, which is a request of its own.
4. **Ben, `Learned:`** (request w741). (a) as today; **(b) also accept `Learned: problem: <what got in the way, where>`. A harness edit is then required only after a person's correction, when the fix is a guard or check, or when the same problem is reported twice. Orchestrators read the lines when applying their second-correction rule (A2:F11)**; (c) add a `report_problem` tool for mid-task reports once request w8913 lands. (b) is a small change in `server/ledgerRules.ts`.
   **Answered: (b).** lothsahn for Ben, 2026-12-22 (request w8978): "Yes, a task may report the problem instead of adding a rule." `Learned: problem: <what got in the way, where>` is accepted (refused on a reopen); a correction, a second fix of one kind or a repeated problem still gets its check. ff-factory #2390 (ledger, brief, orchestrator count), the game's CLAUDE.md #4889, and the evidence-gate lesson.
5. **Ben, the ui-critic "after each fix"** (design gate, 2026-10-16). (a) keep; **(b) re-run only on stills whose pixels changed**, after re-running a critic on 5 unchanged past stills to see whether it adds anything.
   **Answered: kept, the test's condition failed.** lothsahn for Ben, 2026-12-22 (request w8978): "Yes, once a small test on five unchanged screenshots shows re-grading them adds nothing." The test, 2026-12-22: a fresh ui-critic graded five unchanged stills from w3018's pack (pick-155031: objectives B and C at 1080, C at 720, station info A and B at 1080) without the old report. The old critic had all five OK, with the label-less Skip tile as a minor; the new one called that tile UGLY on all five (it looks like the rotate glyph, and one click skips a tutorial step), and found a 17 px overlap at 720 the old one had not named for these stills. It dropped the old pack-level UGLY to a minor. A re-grade changed the gate's verdict, so "after each fix" stays on every still.
6. **lothsahn, the terse-prose pilot** (request w1480), at 50% for seven weeks with no result recorded. **(a) read the arms in step 0, then ship it to all or remove it**; (b) let it run. Its target text is 0.8% of re-read tokens.
   **Answered: (a), removed.** lothsahn, 2026-12-12 (request w8978): "For w8978 Q6, end the terse-prose pilot and delete the rule" (ff-factory #2219).
7. **lothsahn, worker effort** (request w2000). (a) no trial; **(b) run the eval at medium and high on the new text and report passes and cost per call. Medium stays the default; a rule that passes only at high keeps its sentence**; (c) a live pilot, which the read-chain result says would take months to read.
   **Answered: kept.** lothsahn, 2026-12-12 (request w8978): "For w8978 Q7, skip the eval and keep worker effort at medium". No eval is run; `worker.effort` stays medium (its default since w2010).
8. **Ben or lothsahn, the FFBox paragraph** marked "carried verbatim" (request w49). **(a) leave it and delete the copies in the ffbox topic**; (b) allow one always-loaded line with the full text in the topic.
   **Answered: (a), the paragraph kept.** lothsahn, 2026-12-12 (request w8978): "For w8978 Q8, keep the FFBox paragraph as written and delete the repeats around it" (ff-factory #2221).
9. **Ben, four facts.** May the M5 dev-build arrangement return? If not, merge m5-manual-build and mp-beta-deploy into one fallback reference (C2:CR-24; **yes, merge**). Add "except the urgent-release lane (lothsahn, request w1639)" to "Steam builds are never made on BEAST" (C2:PM-05; **yes**). Is the 65%-context relay program of 2026-09-11 closed (C2:PM-07; **retire it**)? Does request w3686 replace request w913 on build clean-up (C2:PM-04; **yes**)?
   **Answered, three of four.** Ben, 2026-12-19 (request w8978): merge the Mac guides, "Yes, merge them into one fallback guide."; the BEAST exception, "Yes, add the exception to the end of that rule."; the 65% relay, "Yes, remove the hand-on rule." The build clean-up fact needs no question: project-memory's index line already states Ben's later rule (w3686, 2026-11-08: delete the big things before DONE, the daemon sweeps the rest), and `evidence-gate/lessons/clean-up-after-yourself.md` keeps w913's sweep as the part the harness does, saying both hold; nothing contradicts w3686 (checked 2026-12-19).
10. **Both, budgets.** (a) a cap may be raised with a reason, as today; **(b) a PR that adds always-loaded text removes as many bytes from the same file, unless it quotes an owner raising the cap**; (c) freeze.
   **Answered: (b).** Ben, 2026-12-17 (request w8978): "Added always-loaded text costs as many bytes cut, unless an owner raises the cap." The rule is in the cap checks' messages: `scripts/check_sizes.py` here, `server/promptBudget.test.ts` and `server/coordinatorContext.test.ts` in ff-factory.
11. **Ben, speckit.** 1 of 216 commits since 2026-11-28 touched a spec or plan, and its hooks are all off. (a) it is still the process; **(b) keep the plugin and shrink CLAUDE.md's section to a pointer**; (c) unpublish.
   **Answered: (b).** lothsahn for Ben, 2026-12-22 (request w8978): "Yes, shrink it to one line; an agent can still run the spec process when asked." CLAUDE.md's section is one line (FinalFactory #4888); the spec-number claim rule moved into ff-speckit `speckit-specify`.
12. **Ben, LensScout.** Who files and approves its cleanup request, and does its work land by PR or by a person's approval?

No change is proposed, so no question is asked, for evidence-gate's three lines and settle order, or for "say what every id is, every time" (request w302). Say so if you want either narrowed.

## 7. What not to change

- **Code guards and checkers:** cloneGuard, waitGuard, timingGuard, daemonReads, rootFence, crashHolds, the pin and Unity kill guards, the ffu-slot guards, opsGuard, `pr_evidence.py`, the ledger's `Learned:` refusal, the Stop hook, BurstPrefGuard, the guard tests in the game repo, the publish-skills guards.
- **The meaning of every owner rule.**
- **Evidence-gate's core:** "One rule", "When it applies", the three lines, the settle order.
- **Save compatibility** in CLAUDE.md, and the ff-discord untrusted-input boundaries.
- **Numbered procedures where order matters:** the ci-release steps, the nightly run (request w3939), the crash policy, ticket then host then client, the playtest loop.
- **True resource signals:** the 7,200,000 ms timeout, `wake_me` for long runs, the 22-78 minute landing time, the Capacity block, the Gemini cost limits.
- **The three pilot headings,** until lothsahn closes each pilot.
- **The read-chain nudge, `NEWER_THAN_TRAINING`, and `recovery.md`.**
- **The lean briefs** A2:F41 names as models (`escalationRules.ts:94`, `diagnosisRules.ts:212`, `standing.ts:878-906`), and the role bodies.
- **Tool wiring, project gating, `server/auth.ts` and the structure of `agents.ts`:** request w8913's.
- **Lesson stories.** They move behind a one-line index; none is deleted in this cleanup.
