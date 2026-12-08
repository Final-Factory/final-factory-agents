# B: evidence-gate skill audit (w8914)

Scope: `final-factory-agents/plugins/ff-agents/skills/evidence-gate/`. That is SKILL.md, the 26 `lessons/*.md`, the 15 `checklists/*.md`, design.md, design-w741.md, replay-2026-10-02.md and the python checkers. I cross-checked it against the game repo's `CLAUDE.md` and against FF Factory's worker-prompt constants in `ff-factory/server/agents.ts`.

All paths below are relative to the skill folder unless they say otherwise. No repo file was edited.

Caveat: the agent9 game clone is partial. It has CLAUDE.md but no `scripts/`, so I could not check whether the game scripts the skill names still exist (unverified).

## 1. Size table

| What | Bytes | ~tokens | When it is loaded |
|---|---:|---:|---|
| SKILL.md (862 lines) | 109,244 | 27,300 | whole, on every skill invoke |
| lessons/ (26 files) | 530,475 | 132,600 | on demand (anchor links from SKILL.md) |
| checklists/ (15 files) | 292,540 | 73,100 | on demand |
| ui.md, merge.md, bench.md, visual.md (largest four) | 199,250 | 49,800 | on demand |
| design.md + design-w741.md + replay-2026-10-02.md | 28,880 | 7,200 | on demand (history; nothing at run time links them) |
| pr_evidence.py | 160,448 | n/a | run by the agent and by FF Factory's merge path; never read |
| test_pr_evidence.py | 132,280 | n/a | CI only |
| Other checkers: transition_strip 34,128; release_notes_check 21,914; copy_check 11,626; approval_ask 10,537; build_claim_check 7,040; quote_check 4,970 | 90,215 | n/a | run by the agent only |
| game `CLAUDE.md` (cross-check) | 33,956 | 8,500 | every session in the game repo |
| agents.ts worker prompt (EVIDENCE_RULES, MERGE_RULES, DISK_*, PROCESS_HYGIENE, SHELL_STEPS, FEWER_CALLS, CRASH_BUDGET, REPORT_LABELS, BRIEF_NOW_ONLY, …) | not separately measured | n/a | every FF Factory worker session |

**How often SKILL.md loads (measured with transcript search, which may undercount):**
- Two `Launching skill: ff-agents:evidence-gate` hits since 2026-11-24: w5450 on 2026-11-24 and w8736 on 2026-12-06, both on beast.
- Dispatcher briefs say "Settle your own guesses by research (/ff-agents:evidence-gate)" on many requests. FFU UI briefs point straight at `checklists/ui.md`.
- So each invoke costs about 27k tokens before the worker does anything. A worker that only follows a brief's pointer loads it too.

**What SKILL.md is made of (measured by script; the parts overlap):**

| Part | Bytes | Share |
|---|---:|---:|
| The rule itself: title, "One rule", When it applies, The record, The gate is yours to pass, After the action (lines 1-78) | ~6,000 | ~6% |
| Reports and briefs (lines 136-353, 57 bullets) | 29,854 | 27% |
| Checklists index (lines 355-416) | 6,699 | 6% |
| Lessons index (lines 418-826, 90 bullets) | 54,548 | 50% |
| Adding a lesson (lines 828-862, which hold 10 stray index bullets) | 6,236 | 6% |
| *Across sections:* markdown link targets (227 links, 161 distinct lesson anchors) | 21,380 | 20% |
| *Across sections:* incident parentheticals (a wNNN, date or #NNN with its story; 257 distinct w-ids) | 24,158 | 22% |
| *Across sections:* quoted person text | 4,929 | 5% |
| *Across sections:* bullets that appear twice within SKILL.md (same lesson anchor) | ~11,000 | ~10% |

**Answer to "narrative vs rule":**
- The rule and when it applies take about 6 KB, about 6% of the file.
- About 45% is link slugs plus incident narrative.
- Most of the rest is the same lesson rules restated in long form, twice in many cases.
- With each lesson rule written as one line, the rule content of SKILL.md is about 8-10 KB (estimate below).

## 2. Findings

Columns: id | file:line | quote (≤ 20 words) | cat | action | incident | OWNER | label | risk (and how to measure first).

### SKILL.md structure

| id | file:line | quote | cat | action | incident | OWNER | label | risk |
|---|---|---|---|---|---|---|---|---|
| EG-01 | SKILL.md:1-862 | (whole file, 109 KB, loaded on every invoke) | O1 | REWRITE to the ~10 KB target in §4 | n/a | n/a | measured | med. Diff the rule list before and after: every incident id in today's file must map to a line in the new SKILL.md, a lesson, or a named code guard. |
| EG-02 | SKILL.md:418-826 | "- [Merge your own pull request](lessons/merge-your-own-pr.md): verified and green means me…" | O1, D1 | SIMPLIFY: one line per rule (rule · when · why wNNN), file name without anchor slug. 54.5 KB → ~4 KB. | each bullet names its own | keep meaning of every owner quote | measured | low. The narratives stay in the lessons. |
| EG-03 | SKILL.md:136-353 | "- **Say what every id is, every time** ([lesson](lessons/say-what-an-id-is.md)). Before yo…" | D1, O1 | MERGE into the same one-line table as EG-02. 26 of its 57 bullets restate an index bullet (EG-04). | as cited | n/a | measured | low |
| EG-04 | SKILL.md pairs: 91/650, 104/601, 147/689, 165/561, 169/564, 178/498, 185/494, 195/773, 202/778, 214/770, 218/785, 235/752, 242/755, 250/758, 257/748, 262/547, 266/545, 271/737, 283/507, 289/558, 327/856, 386/422, 388/423, 432/582, 549/848; three copies at 364/424/724; same content at 64/492, 307/432/577, 142/398/805, 79-95 vs 639-655, 361-364 vs 696-729 | (one rule written twice or three times) | D1 | MERGE: keep one line each | as cited at each line | several are owner rules (EG-09, EG-10, EG-14): merge only, keep the wording | measured (~11 KB) | low |
| EG-05 | SKILL.md:853-862 | "Never run the whole EditMode suite locally; FULL SUITE means the merge gate's list" | L1 + structure bug | MOVE. The 10 index bullets after "Adding a lesson" are misplaced. Most are FF Factory dev or bench one-offs: w7650 rollback; w7705 Medium/Low integrity handles and icacls regexes; w6154 old line's runner; w6164 load test; w4444 PERF legs; w5177 red-leg auto-save. Put them in ff-factory docs, the bench checklist, or project-memory. | w7650, w7705, w6154, w6164, w4444, w5177; lothsahn w4735; lothsahn w8505 (BEAST/LothLaptop) | OWNER-RULE for w4735 and w8505: keep as one line in merge.md and bench.md, don't drop | measured | low |
| EG-06 | SKILL.md:8 | "Never search a disk for them… ('Stop messing with my c:')" | D1, O1 | SIMPLIFY to one line: "Scripts: `$FF_SKILLS/evidence-gate/`; `python3` off Windows. The harness refuses disk-wide searches." FF Factory's root fence (`server/rootFence.ts`) and whole-disk search guard already refuse this. | w2012; the person quote | OWNER-RULE (quoted person): keep the meaning | sourced | low |
| EG-07 | SKILL.md:10-11 | "One rule: every choice or claim behind a consequential action carries a basis that fits it" | (rule) | KEEP verbatim as the skill's first line | w208 (Ben 2026-10-02, the Reddit ads incident; design.md) | OWNER-RULE | sourced | n/a |
| EG-08 | SKILL.md:42-43 | "Then three lines. **Fails if:** the three likeliest ways… **Expect:** … **First check:**" | R1, P1 | REWRITE to one sentence: "Before acting, name how it could fail and what you will check first, and check it." Drop the fixed three-line form and the "three likeliest" count. The post says scripted reasoning forms cost more than they buy on 5.x. | design.md / replay-2026-10-02.md (Ben's 2026-10-02 design) | OWNER-RULE: the form is part of Ben's gate design, so this goes to Ben as a question | guess (not measured whether the fixed form catches more than a sentence) | med. Over ~20 recent DONE reports, count how often a "Fails if" line named the failure that actually happened vs. was boilerplate. |
| EG-09 | SKILL.md:64-69 | "Merging is not on that list. Once the verification is done and CI is green, merge your own" | D1 | KEEP one line in SKILL.md, plus "`ff-pr merge` refuses unless pr_evidence.py exits 0". Also in agents.ts MERGE_RULES (608), game CLAUDE.md:79-82 and :234, SKILL.md:492, lessons/merge-your-own-pr.md. | Ben 2026-10-02 "stop holding prs, just merge them"; w1826, w864, w1337, w1478 | OWNER-RULE: merge, don't cut | sourced | low |
| EG-10 | SKILL.md:79-95 (and 639-655) | "A hard rule for every UI change (Ben, w894…'stop moving panels around that I don't ask you'" | D1, B1 | MERGE the two copies into one line that points at unity-ui's ui_layout.py census. Same rule in game CLAUDE.md:216-219 and the unity-ui skill. Drop "A hard rule" (a booster). | Ben w894, after four corrections | OWNER-RULE: keep the quote's meaning | measured (dup) / sourced | low |
| EG-11 | SKILL.md:97-127 | "No UI still before the design gate" (2.5 KB, 11 incident dates) | D1, O1 | SIMPLIFY to two lines: "Player-facing work: design and mock before code. No UI still goes to a person before unity-ui's design gate (ui_look.py + a fresh ui-critic)." The detail is in unity-ui and checklists/ui.md. | Ben w1296 "reuse components when you can damnit"; w1399, w1546, w1790, w1821, w3050, w4341 | OWNER-RULE (w1296 quote): keep the meaning | sourced | low |
| EG-12 | SKILL.md:129-134 | Design/model edits | O1 | SIMPLIFY to one line | w2195, w2992 | none | sourced | low |

### Rules already in FF Factory's worker prompt, the game's CLAUDE.md, or a code refusal (D1)

Every FF Factory worker gets the worker-prompt copies on every session. The game CLAUDE.md copies load in every game session. The SKILL.md copies add tokens only on invoke, but they also add a second wording that can drift (EG-21 is one that already has).

| id | file:line | quote | cat | action | incident | OWNER | label | risk |
|---|---|---|---|---|---|---|---|---|
| EG-13 | SKILL.md:262-265 / 547 | "Say what every id is, every time" | D1, V1-ish | SIMPLIFY to one line. It is in EVIDENCE_RULES (agents.ts:623). | Ben 2026-10-03 (lessons/say-what-an-id-is.md); w293, w1384, #972 | OWNER-RULE (Ben quote) | sourced | low |
| EG-14 | SKILL.md:178-190 / 494-498 | "What is in a player's build comes from running it"; "Stop putting fixes in .50!" | D1 | KEEP one line each. These are measured misses, the brief's own example. EVIDENCE_RULES has "What players run is checked by running it" with `Ships in:` / `pre-1.0:`. | w6507 (lothsahn 2026-11-27 "Stop putting fixes in .50!"), w4435, w6431, w5020 | OWNER-RULE | sourced | low |
| EG-15 | SKILL.md:202-206 / 778 | "Check the web before you say it doesn't exist" | D1 | SIMPLIFY to one line. It is in NEWER_THAN_TRAINING (agents.ts:618, w4). | lothsahn w5914 | OWNER-RULE | sourced | low |
| EG-16 | SKILL.md:142-146 / 398 / 805 | "A crash-repro brief states its budget: stop after one crash of a person's machine" | D1 | SIMPLIFY to one line pointing at checklists/crash-repro.md. In CRASH_BUDGET (agents.ts:645) and PROCESS_HYGIENE (552). The crash hold is code (`server/crashHolds.ts`). | w3740, w2097 | none | sourced | low |
| EG-17 | SKILL.md:307-312 / 432 / 577 | "Timed tests gate only perf-goal requests; others merge and time after" | D1 | One line: "A timed A/B gates DONE only for a perf goal; the harness refuses a timing call without an exclusive ticket." In PROCESS_HYGIENE and game CLAUDE.md:245-249. The timing-ticket guard is code (w1923). | lothsahn w4924; w4787; w1923 | OWNER-RULE | sourced | low |
| EG-18 | SKILL.md:337-341 | "Never loosen a timing threshold to pass CI (lothsahn, w1690)" | D1, B1 | KEEP the meaning; drop the caps-style "Never"; move to editor-ops, which already has w1690 (EG-30). Also game CLAUDE.md:245. | lothsahn w1690 | OWNER-RULE | sourced | low |
| EG-19 | SKILL.md:533-540, 696-729; checklists/done.md item 4; lessons/clean-up-after-yourself.md | "Delete the big things you made before DONE (Ben, 2026-11-08, w3686: 'Please address…'" | D1, O1 | SIMPLIFY to two lines: "Delete the big things you made before DONE; nothing on C: (the harness refuses C: scans)" and "rd /s /q for junction trees". Already in agents.ts DISK_HYGIENE (536), DISK_WINDOWS (526), DISK_RD_WINDOWS (532) and game CLAUDE.md:47-53. done.md item 4 can be one line pointing at delete.md. | Ben w3686; lothsahn w913; w6252/w6264 (measured `rd` failures); w1097, w194, w63 | OWNER-RULE (both quotes) | sourced | low |
| EG-20 | SKILL.md:364 / 424 / 724 | C: helpers "the installer's: you call them… and never write them" | D1 | MERGE three copies into one line | w6598, w7018, w7916, w1332-w1387 | none | measured | low |
| EG-21 | lessons/clean-up-after-yourself.md:518-526; checklists/done.md:56-57 | "Do not run `ff-leftovers end` until FF Factory's w1222 fix is on your machine" | L1, C1 | CUT. The fix is in `ff-factory/machine/leftovers.ts` on every machine, and PROCESS_HYGIENE (agents.ts:552) tells workers to run `ff-leftovers list` and then `ff-leftovers end`. The skill says the opposite, so a worker that reads both gets two contradicting orders. | w1222 (now fixed) | none | sourced | low |
| EG-22 | SKILL.md:214-217, 536-540 / 770 | "A shell preamble fails closed" | D1 | SIMPLIFY to one line. SHELL_STEPS (agents.ts:564) carries the scripts-in-$TMPDIR rule. | w1097, w1287, w7626, w7916 | none | sourced | low |
| EG-23 | SKILL.md:162-164 | "A subagent's 'ruled out' is a guess until you re-open it" | D1 (V1-looking, but a measured miss) | KEEP one line. It is in FEWER_CALLS (agents.ts:582). | w4344, w4599, w844, w2448 | none | sourced | low |
| EG-24 | SKILL.md:235-256 / 752-760 | "Never ask a person what they already answered"; "Never file or propose what a person decided against" | D1, B1 | One line each, reworded as what the harness does. `waiting_on_person` asks the same question once across requests (w1812, agents.ts:3785). `request_work` holds a declined filing until `override_decline` (w7316, agents.ts:11006, 11222). The capacity-only, no-context, no-stills and notes-may-settle-it refusals are code too (w2147, w7369, w2478, w2756). | Ben w1812; w7316; Ben w2084 / #2395 ("read every note of his") | OWNER-RULE (Ben quotes) | sourced | low |
| EG-25 | SKILL.md:266-270 / 545 | "Review media goes inline, never as a bare path" | D1 | One line: "the orchestrator inlines review media (w1384)". Code: agents.ts:954 and 11445. | Ben 2026-10-15, w1384 | OWNER-RULE | sourced | low |
| EG-26 | SKILL.md:685 | "Max speaks in a bug thread only when asked (lothsahn, w2711: 'Stop'" | D1 | One line. In DISCORD_RULES (agents.ts:489) and game CLAUDE.md:377-388. | lothsahn w2711, w956 | OWNER-RULE | sourced | low |
| EG-27 | SKILL.md:828-849; lessons/lessons-belong-in-the-harness-repo.md | Adding a lesson: before every DONE (6.2 KB) | D1, O1 | SIMPLIFY to ~0.8 KB. "Learned:" is refused by the ledger in code. game CLAUDE.md:17-29 and final-factory-agents CLAUDE.md:86-90 say the same thing. | Ben w741 (design-w741.md) | OWNER-RULE | sourced | low |
| EG-28 | SKILL.md:276-279 | "The Evidence check reads the files, not the topic" | D1 | One line. pr_evidence.py enforces it; game CLAUDE.md:64-77 has it. | w4495, w924, #3741, #3748, #3760 | none | sourced | low |

### Stale or misplaced (L1)

| id | file:line | quote | cat | action | incident | OWNER | label | risk |
|---|---|---|---|---|---|---|---|---|
| EG-29 | SKILL.md:493 and 643 | "post the verdict only from the newest ff-agents (w807)"; "run the released `pr_evidence.py` (w733" | L1 | CUT the version-freshness half. `ff-factory/machine/prFlow.ts:561` now auto-updates a stale local pr_evidence.py before `ff-pr merge`. Keep the w733 point (the check reads the change's files) inside EG-28's line. | w807, w733 | none | sourced | low |
| EG-30 | SKILL.md:326-341 | "A CI test does not gate on the clock"; "A pair run is filed only on a player build…" | L1 (misplaced subsystem rules) | MOVE. Pair-run rules belong in determinism-audit (it already has w4596, w4737, w1692). The CI clock and timing tag belong in editor-ops (it already has w1690). w3436 census diff goes to determinism-audit. Leave a pointer. DETERMINISM_PAIRS (agents.ts:503) and game CLAUDE.md:325 also carry w1692. | w857, w1690, w1692, w2963, w3003, w3436, w3669, w3697, w4572, w4596, w4737, w5454 | OWNER-RULE (lothsahn w1690): moved, not cut | measured (dups found in those skills) | low |
| EG-31 | SKILL.md lessons index (subsystem bullets, measured in the earlier pass) | e.g. "new system runs in a test" (w809); "UI element drawn test" (w4386); "compile-check before the editor" (w1495) | L1, D1 | MOVE. Each already lives in its owning skill: w809 in project-memory and unity-ui; w4386 in unity-ui and game CLAUDE.md:220; w8338 in ffu-ui and ffu-playtest; w1495 in editor-ops and project-memory; w1664 env vars in project-memory and ci-release; w2755 mod code in project-memory; w6507 and w1453 in ci-release. The w3697 Mac MP rule is code (`player_slots.py require_mac_client_ok`), so one line at most. w3850 [Save] buffer → project-memory. | as listed | OWNER-RULE where quoted (w6507): moved, not cut | measured | low |
| EG-32 | lessons/settle-your-own-guesses.md (75,692 B, 28 sections) | grab-bag: bench, CI, GPU, mods, subagents, Windows integrity, rollback | L1, O1 | SPLIT by topic and drop the sections EG-05/30/31 move out. What stays: settle by research, a subagent's ruled-out, repro under the reporter's conditions, GPU driver crash, flake rate (w5454). | as cited per section | keep the quotes | measured | low |
| EG-33 | lessons/clean-up-after-yourself.md (65,676 B, 19 sections) | (19 sections of disk and process clean-up) | O1, D1 | SIMPLIFY. Most of it restates DISK_* and PROCESS_HYGIENE in the worker prompt. Keep the incident record (w3686, w913, w6252, w1097, w6598, w6996, w7777) at a few lines each. | as listed | OWNER-RULE (Ben w3686, lothsahn w913) | measured (size) / guess (the cut share) | low |
| EG-34 | scripts/check_lessons.py:15 | `MAX = 26` | P1 (a rule that drives the wrong behaviour) | REWRITE. The cap counts files, so new lessons were appended as sections. The average lesson is now 20 KB, and there are about 160 anchored sections. Cap something that measures what matters: index lines in SKILL.md, or the bytes of SKILL.md (e.g. ≤ 12 KB). Keep "every lesson names its incident". | none found for the 26 number | none | measured | low |
| EG-35 | design.md, design-w741.md, replay-2026-10-02.md | (history of how the gate was designed) | O1 | MOVE out of the packaged skill folder (e.g. `docs/` in final-factory-agents). They ship to every machine's plugin cache, and nothing at run time links them. | w208, w741 | OWNER-RULE: Ben's design record, so move it, don't delete | sourced | low |

### Verification rituals and fixed process (V1, R1, P1, B1)

| id | file:line | quote | cat | action | incident | OWNER | label | risk |
|---|---|---|---|---|---|---|---|---|
| EG-36 | SKILL.md:70-78 | "Do the first check when you said you would (`wake_me` brings you back…" | V1/P1 | SIMPLIFY to one line. `wake_me` / `set_timer` (w1106) give the means; the rest is scheduling the model judges. | w1106 (tool), no miss cited in the section | none | sourced (no incident in the section, measured by grep) | low |
| EG-37 | SKILL.md:207-213 | "Call a tool by the name your tool list has"; "Edit: copy old_string from a fresh Read" | D1 (looks like V1, but measured) | KEEP only in checklists/tool-calls.md; cut from SKILL.md. agents.ts:383-404 also folds tool-argument aliases in code (w7018). | w7018: 109 failed calls and 47 failed Edits (measured in the lesson) | none | sourced | low |
| EG-38 | SKILL.md:271-275 / 737 | "No human-time estimates" (with "Before you send…" scan) | V1-ish | KEEP one line, no send-scan ritual | Ben 2026-10-06, w545 | OWNER-RULE | sourced | low |
| EG-39 | SKILL.md:47-63 | "A GUESS on a row that affects the outcome blocks the action. Settle it yourself, in this order:" | P1 | SIMPLIFY the fixed order: keep "settle it by research; ask a person only for money, a reserved decision or a real fork". | design.md (w208) | OWNER-RULE (Ben's design) | guess | med. Check whether workers ask people less or more after the change: count `waiting_on_person` calls per request over two weeks before and after. |
| EG-40 | SKILL.md (whole) | bold "**Never**", "hard rule", "every time", "before every DONE" | B1 | REWRITE as plain statements during the EG-01 rewrite. The post says boosters push 5.x into over-applying rules. | n/a | owner quotes keep their own words | guess (not counted; seen throughout) | low |

### Checklists

| id | file:line | quote | cat | action | incident | OWNER | label | risk |
|---|---|---|---|---|---|---|---|---|
| EG-41 | checklists/ui.md (76,858 B), visual.md (30,156 B) | (UI and visual checklists) | D1, O1 | SIMPLIFY. Large overlap with the unity-ui and ffu-ui skills and with the visual lessons. FFU briefs point at ui.md directly, so it is read often. Split per engine (Unity / FFU) so each worker reads half. | as cited per item | keep the quotes | measured (size) / guess (overlap share) | med. Compare item lists against unity-ui and ffu-ui before cutting. |
| EG-42 | checklists/merge.md (52,347 B), bench.md (39,889 B) | (merge and bench checklists) | O1 | SIMPLIFY. Each item is one line plus its incident id; the story stays in the lesson. pr_evidence.py already enforces the merge items it checks. | w3088 (merge boundary), lothsahn w1628 (bench) | OWNER-RULE (w1628 "90% fidelity… twice as fast") | measured (size) | low |

### Python checkers: are they boundaries worth keeping?

| id | file | verdict | incident | label |
|---|---|---|---|---|
| EG-43 | pr_evidence.py (+ test_pr_evidence.py) | **KEEP: a hard boundary.** `ff-factory/machine/evidenceGate.ts`, `machine/prFlow.ts` (`ff-pr merge`), `server/blockerWatch.ts` (merge-on-green) and `server/guard.ts:115` run it and refuse anything but exit 0 for `EVIDENCE_GATED` repos (finalfactory, ffu). The SKILL.md prose about it can shrink to one line. | w3088 | sourced |
| EG-44 | build_claim_check.py | KEEP: a narrow tool with failing-case tests. No FF Factory code calls it (grep). | w1770 | sourced / measured (grep) |
| EG-45 | quote_check.py | KEEP: same as EG-44. | w1399 | sourced / measured |
| EG-46 | approval_ask.py | KEEP: same as EG-44. Backs EG-24's approval-ask line. | the Ben approval-ask quote (SKILL.md:257) | sourced |
| EG-47 | release_notes_check.py | KEEP. ci-release could own it; the release-notes rule is ci-release's. | Builds 101/104, w1190, w1242 | sourced |
| EG-48 | copy_check.py | KEEP as advisory ("never passes anything"; it only flags). | public-copy lesson | sourced |
| EG-49 | transition_strip.py | KEEP as a measurement tool. It belongs beside watch-video and visual work more than the gate. | w1686 | sourced |

## 3. Top 10 changes by expected value

1. **EG-01/02/03, the SKILL.md rewrite to ~10-12 KB.** Saves about 24k tokens on every invoke, and every dispatcher brief points workers at the skill. It also stops 5.x reading 90 long bullets as 90 mandatory rituals.
2. **EG-02, the lessons index as one line per rule with file-name-only links.** 54.5 KB → about 4 KB. This is the biggest single block, and the link slugs alone are 21 KB.
3. **EG-04, merge the internal duplicates.** About 11 KB, no meaning lost, low risk.
4. **EG-24/25/16/17/19/27/28, shrink the prose behind code guards to "the harness refuses X; do Y".** Covers person-wait, review media, crash hold, timing ticket, C: scans, Learned: and merge gate: about 8-10 KB of SKILL.md plus checklist text.
5. **EG-21, cut the stale `ff-leftovers end` warning.** It contradicts the worker prompt's PROCESS_HYGIENE: the skill says don't run `end`, the prompt says run it. A behaviour fix, not just bytes.
6. **EG-13/14/15/22/23/26, cut from SKILL.md the text already in the worker prompt.** Keep one line each in SKILL.md and leave the full wording to the worker prompt, which every worker already pays for.
7. **EG-30/31/05, move the subsystem rules to their owning skills.** Pair runs → determinism-audit; timing tags → editor-ops; UI test → unity-ui; release → ci-release; FF Factory dev one-offs → ff-factory docs. This also fixes the misplaced bullets after "Adding a lesson".
8. **EG-34/32/33, change the check_lessons cap from 26 files to an index-line or SKILL.md-size cap, then split the two grab-bag lessons.** 141 KB between them. The cap is what grew them.
9. **EG-08/39/40, drop the fixed Fails-if/Expect/First-check form, the fixed settle order and the boosters.** These are R1/P1/B1 under the post. They are Ben's design, so they go to Ben as a question, with the measurement noted in EG-08.
10. **EG-29/35, cut the stale "newest pr_evidence" lines and move design.md, design-w741.md and the replay out of the packaged folder.** Small bytes, but it removes rules about a process that is now automated (prFlow.ts:561).

## 4. Target structure for SKILL.md and size estimate

```
---
name / description (as today, 0.6 KB)
---
# Evidence gate
One rule (Ben, w208): every choice or claim behind a consequential action carries a basis that fits it.   ~0.4 KB
When it applies: money, publishing, a live setting, a release, merging a sim or player-visible change,
deleting, reporting done, recommending one of these.                                                ~0.4 KB
The record: list the choices, label each measured / sourced / guess, settle the guesses that decide
the outcome by research, say how it could fail and check that.                                       ~0.8 KB
Ask a person only for: money, a decision they reserved, a real fork. Merge your own PR when verified
and green (Ben 2026-10-02).                                                                          ~0.5 KB
## Standing rules (one line each: rule · why wNNN · lesson file)          ~40 rows × ~90 B ≈ 3.6 KB
   e.g. "What is in a player's build comes from running it · w6507 (lothsahn: 'Stop putting fixes in .50!') · whats-in-a-players-build…md"
## The harness already refuses (one line each)                                                       ~0.7 KB
   C: scans / disk-wide search; a timing call without a ticket; DONE without Learned:; an ask already
   answered or declined; a capacity-only, no-context or no-stills ask; a merge without pr_evidence exit 0;
   a second crash of a person's machine
## Checklists (15 lines: name · when)                                                                ~1.2 KB
## Tools (pr_evidence.py = merge boundary; the other checkers, one line each)                        ~0.7 KB
## Adding a lesson (where, what it must name, the one index line)                                    ~0.8 KB
```

**Estimate:** about 9.5-11 KB, roughly 2.5-2.8k tokens (guess, built from the measured line counts above). Today it is 109 KB, about 27k tokens, so each invoke saves about 24k tokens (about 90%).

**Where the rest goes:**
- Incident narratives stay in lessons/ (on demand) or are dropped where the lesson already tells them.
- Subsystem rules go to their owning skills.
- History goes to a docs folder outside the plugin.

**Lessons after the split (guess):** about 300-350 KB, down from 530 KB, mostly by removing the copies of worker-prompt text and the moved subsystem sections. That saving is on demand, so it is worth much less than the SKILL.md cut.

## 5. Answers to the questions

- **Narrative vs rule:** see the composition table in §1.
- **Duplicates.** Within SKILL.md, 26 pairs plus 5 same-content groups (EG-04). Elsewhere:
  - **Worker prompt (agents.ts):** ids, player build, check the web, merge, disk / C:, crash budget, timing ticket, timed A/B, Max posts, labels, shell steps, subagent claims (EG-13 to EG-26).
  - **game CLAUDE.md:** Learned at 17-29, delete at 47-53, evidence and pr_evidence at 64-77, merge at 79-82 and 234, UI at 216-220, timing at 245-249, determinism pairs at 325, Discord at 377-388.
  - **Checklists:** done.md item 4 vs the clean-up lesson; tool-calls.md vs SKILL.md:207-213; ui.md vs unity-ui and ffu-ui.
  - **Code guards:** EG-24, EG-25, EG-16, EG-17, EG-27, EG-28, EG-43.
- **V1 vs measured miss:** almost no rule is a bare ritual. Nearly every bullet cites a wNNN, and many cite a Ben or lothsahn quote. The examples:
  - **Measured misses to keep (one line each):** player build (w6507), subagent ruled-out (w4344/w4599), tool names / old_string (w7018, 109 and 47 failures), repro under the reporter's conditions (w844/w2448).
  - **Ritual-shaped items:** the fixed Fails-if/Expect/First-check form (EG-08), the fixed settle order (EG-39), the "after the action" scheduling (EG-36), and the "scan before you send" phrasing on ids and time estimates (EG-13, EG-38).
  - **Where the real problem is:** most of the bloat is O1 and D1, not V1.
- **Stale:**
  - the w1222 `ff-leftovers end` warning, which also contradicts the prompt (EG-21);
  - "post the verdict only from the newest ff-agents" (w807) and "run the released pr_evidence.py" (w733), now auto-updated (EG-29);
  - the FF Factory dev one-offs after "Adding a lesson" (EG-05);
  - the 26-file cap that turned lessons into grab-bags (EG-34).
