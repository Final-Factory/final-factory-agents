# C1: FFU skills audit (w8914)

Scope: the seven `ffu-*` skills in `final-factory-agents/plugins/ff-agents/skills/` (repo HEAD 05152f46), plus the FFU text in `ff-factory/server/agents.ts`. No repo file was edited.

Staleness was checked against ffu `main` on 2026-12-08 with two `gh api` calls: `.github/workflows/ci.yml` (84,590 bytes) and the recursive git tree (4,918 paths). Everything else is labelled `sourced` (the skill text says so) or `guess`.

Short names used below:
- BT = ffu-build-test/SKILL.md
- UI = ffu-ui
- DR = ffu-drive
- MP = ffu-multiplayer
- PT = ffu-playtest
- DT = ffu-determinism
- AO = ffu-add-op
- FF = ff-factory/server/agents.ts

## 1. Size table (measured)

| File | Bytes | ~Tokens | When loaded |
|---|---:|---:|---|
| BT | 224,786 | 56,197 | On skill invoke. The description says "Use before any work in an ffu checkout", so in practice every FFU session (guess). |
| UI | 40,627 | 10,157 | On skill invoke |
| DR | 35,846 | 8,962 | On skill invoke |
| MP | 24,947 | 6,237 | On skill invoke |
| DT | 6,330 | 1,583 | On skill invoke |
| PT | 6,024 | 1,506 | On skill invoke |
| AO | 5,675 | 1,419 | On skill invoke |
| **All 7 SKILL.md** | **344,235** | **86,059** | |
| The 7 `description:` lines | 3,780 | 945 | Every session (skill listing) |
| BT folder: `ci_local.py` 38,044, `ci_local.sh` 12,297, `check_ffu_skills.py` 10,178, `skill-map.md` 2,802, `tests/` 40,493 | 103,814 | (25,954) | On demand. They are run, not read. |
| DR folder: `av_capture.py` 8,174, `window_shot.ps1` 1,912 | 10,086 | (2,522) | On demand (run) |
| FF:537 `DISK_HYGIENE`, the ffu-slot sentences | 726 | 182 | Every worker session, including game-repo workers that never touch ffu |
| FF:7431 sandbox-less line, the FFU sentence | ~90 | ~22 | Every sandbox-less worker session |

### BT by section (measured)

| BT lines | Bytes | What | Kind |
|---|---:|---|---|
| 1-118 | 12,462 | Head and ffu-slot rules | About 2 KB durable. The rest is eight incidents of one failure. |
| 119-178 | 5,950 | Toolchain per machine, bench turn, cargo timings | Machine notes |
| 179-309 | 13,640 | 15 sim-change incidents | Log |
| 310-439 | 14,158 | Bench and timing lore | Log |
| 440-601 | 17,049 | Flaky multi-process test lore (ffu-server) | Log |
| 602-653 | 5,711 | Target hygiene | About 1.5 KB durable |
| 654-908 | 26,085 | §2, the checks | About 8 KB durable |
| 909-1051 | 13,201 | §3, sim rules | Durable core at 911-916 (about 1 KB). The rest is incidents. |
| 1052-1180 | 14,338 | §4, landing and CI layout | About 5 KB durable. Several facts are stale. |
| 1180-1459 | 29,899 | §4, reading CI reds and merge mechanics | About 4 KB durable |
| 1460-2099 | 67,402 | ffu-server test-writing and flake lore | Log. A reference for whoever writes server tests. |
| 2100-2136 | 2,871 | §5 timing claims and the skill checker | Durable |

Density in BT (measured):
- 477 wNNN references (260 distinct ids)
- 78 CI run ids
- 329 `#NNN` PR references
- 45 ISO dates
- 551 `**` (about 275 bold lead-ins)
- 0 caps boosters (IMPORTANT/MUST/CRITICAL)
- 123 "never"

Of BT's 225 KB, I count about 40-50 KB as durable how-to. The rest is an incident log in which each rule carries its full story.

## 2. Findings

Columns:
- **Cat**: category code from the brief.
- **Action**: CUT / MERGE / SIMPLIFY / REWRITE / KEEP. "→ ref" means move to a reference file read on demand.
- **Owner**: OWNER means the rule was set by lothsahn or Ben by name. The rule is kept or reworded, never silently cut.
- **Label**: m = measured, s = sourced, g = guess.

### ffu-build-test

| ID | Where | Quote (≤20 words) | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| BT-01 | BT:3 | "Use before any work in an ffu checkout" | O1 | REWRITE the description and split the file (target below). A one-line docs fix loads 56k tokens. | none | | m (size) | low |
| BT-02 | BT:59-111 | "Never `cd` into a slot path you remember; take it from `ffu-slot where`" | L1 O1 | MERGE eight stories of one failure into one rule: "take the slot only from a `take`/`where` that just succeeded; `cd "${FFU_DIR:?}"`; build Edit/Write paths from `$FFU_DIR`; never pipe the eval". The stories go → ref/slots.md. | w2895, w5476, w7916, w7626, w8372, w6256, w5681, w3962, w5656 | | s | med. Measure: `search_transcripts` for wrong-slot incidents for 2 weeks after. |
| BT-03 | BT:112-118 | "The tool now enforces (1) and (2) ... It is live on a machine once its daemon deploys #1354" | T1-guard, L1 | SIMPLIFY to one line: "slot hooks refuse ref moves, pushes and rebases by a non-holder (w6038); a refusal means the wrong checkout: leave it". Keep check (3), `git status --short`, because the hooks cannot stop `reset --hard`. The "once its daemon deploys" clause is stale. | w6038, ff-factory #1354 | | s; stale part g | low |
| BT-04 | BT:22-33 | "No free slot: wait for one; never build ffu anywhere else" | D1 (FF:537), L1 | SIMPLIFY to 2 lines. The code fence refuses a slotless ffu `cargo build` (FF:7693 `ffuSlotFence` 'on', w5920). CUT the "exit 3 before ... ignore that" history. | w5885, w3330 (15.4 GB target) | OWNER (lothsahn w5885). Reword only. | s | low |
| BT-05 | BT:36-39 | "Exit 5 is the other exception" | D1 (FF:537) | MERGE into BT-04's line | w5870 | | s | low |
| BT-06 | BT:40-49 | "A wait loop for a slot tests the exit code, and keeps asking" | KEEP | → ref/slots.md | w8704 | | s | low |
| BT-07 | BT:54-58 | "Commit in your ffu slot before any wait, as a WIP commit" | KEEP | Keep in core, 1 line | w7295, w7254 rescue | OWNER (lothsahn w7295) | s | — |
| BT-08 | BT:119-152 | "SDL3 under Visual Studio 2026's MSBuild can crash in its file tracker" | O1 | → ref/toolchain.md (per-machine paths, MSBuild crash, biscuit PATH). Keep in core: "rust-toolchain.toml pins the toolchain; never install into the person's ~/.rustup". | w7697, w7393, w7464, w3432 | OWNER (lothsahn w5297, rustup) | s | low |
| BT-09 | BT:176 vs BT:647 | 176 "A slot on biscuit sets `RUSTC_WRAPPER` to sccache"; 647 "sccache is not used" | C1 | REWRITE as one line: biscuit slots use sccache (w8705); BEAST does not (w3764) | w8705, w3764 | | s | low |
| BT-10 | BT:155-172, 310-439 | "The 30-minute turn counts from the head-of-queue line, not from `time now`" | O1, D1 (MP:56-57, 142-148) | → ref/timing.md. Keep in core: "time only after `time now`; plan to end 30 min after the head-of-queue line". | w3962, w5170, w4061, w4051, w8705 | | s | low |
| BT-11 | BT:179-309 | "A big new building kind breaks ffu-ui and ffu-client tests that size sectors for every kind" | L1 O1 | → ref/sim-change-pitfalls.md. Fifteen one-off incidents; each stays there with its id. | w5695, w4264, w4376, w4418 and others | | s | low |
| BT-12 | BT:293-296 and 840-844 | "Run the whole workspace in debug, or with `--no-fail-fast`" | D1 | MERGE into one core line | w4418 | | m (text) | low |
| BT-13 | BT:396-405 and 623-630 | "Never build a second ffu worktree into your slot's `CARGO_TARGET_DIR`" | D1 | MERGE → ref/slots.md | w5492, w3480 | | m (text) | low |
| BT-14 | BT:434-436, 506-507, 620, 1169-1179, 1266-1267, 1342-1343 | "The rerun hook reads only a literal job id" | T1-guard | SIMPLIFY each to one line ("the harness refuses X; do Y"). The six guards: w3731 heredoc hook, process-kill hook, #973 temp-target guard, rerunGuard, pr_evidence merge hook. | w3731, w3784, ff-factory #973 | | s | low (the guards stay in code) |
| BT-15 | BT:440-601, 1460-2099 | "A multi-process `ffu-server` test that fails now and then on a shared machine: rule out a full disk first." | O1 L1 | → ref/server-tests.md, condensed 84 KB → ~30 KB (one rule per mechanism: pace from the test, disk first, ports, TIME_WAIT, stall clocks, fsync). Its natural long-term home is ffu's own `docs/testing.md`, beside the tests. | w3374, w3687, w3842, w3499 and many more | Contains owner rules, see BT-16 | s | med. Measure: test_history flake rate of `ffu-server` tests for the 2 weeks before and after. |
| BT-16 | BT:1466, 1917, 1808 | "A flaky test is fixed at its cause, never by a rerun, a retry or a longer timeout (Ben, w2895)" | KEEP | Keep all three in core, 1 line each: flakes fixed at cause; never pick-and-drop a port; `unsafe` needs Ben's or lothsahn's word | w2895, w3096 | OWNER (Ben w2895, Ben w3096, Ben/lothsahn `unsafe`) | s | — |
| BT-17 | BT:534-535, 1240-1242, 1725-1741 | "Yes, merge it now; the failing test is unrelated and its fix is a separate request" | D1 (×3) | MERGE into one core line | Ben 2026-11-07; w3412, w3385 | OWNER (Ben). Merge, do not cut. | m (text) | low |
| BT-18 | BT:603-607 | "Never pipe an ffu command's stdout into `head`" | KEEP | Core, 1 line (Rust `println!` panics on a broken pipe) | w2895 | | s | — |
| BT-19 | BT:607-648 | "Holding a slot, build only in the slot's target, the RED baseline too" | D1 (FF:537), T1-guard | SIMPLIFY to 2 core lines: one target, the slot's (the #973 guard refuses temp targets); never delete a slot's target. The cleanup rule is already in FF:537. Numbers → ref. | w3396, w3617 (22 GB), w4258, w3686 | OWNER (lothsahn w4258; Ben w3686). Reword or merge. | s | low |
| BT-20 | BT:657-661 | "ran no test ... the slot's test runner ... is out of that sandbox's reach" | KEEP | → ref/checks.md | w7620 | | s | low |
| BT-21 | BT:662-668, 775-779, 1061-1069, 1414 | "Before every ffu push, run `ci_local.sh` ... after merging `origin/main` in" | D1 (×3), C1 (light) | KEEP once in core as the single completion check before a push. It has a measured miss (PR #876), so it is not V1. Merge the 3 copies. "After merging origin/main in" should read "after the conflict merge, if any" per w7947 (BT-26). | w4917, w4889, w4510 | OWNER (Ben w4917) | s | low |
| BT-22 | BT:267, 758, 823, 887 | "Run the lint job's `keep_sorted.py` too; it is a separate CI job" | L1 | REWRITE. ci.yml:11 reads "No lint or hashcheck job since w7943: both are tests in the suites". Replace the hand-run lint block with the ffu-lint test command, if `ci_local.sh` covers it. | w7943 | | m (ci.yml) for "no lint job"; g for "ffu-lint covers keep_sorted and row docs" | med. Measure first: plant an unsorted list and a PLAN.md row line, then run `ci_local.sh` and `cargo test -p ffu-lint`. |
| BT-23 | BT:876 | "`ffu-render`'s GPU tests share one device; never create a device per test" | KEEP | → ref/checks.md | w6184 | OWNER (Ben 2026-11-26) | s | — |
| BT-24 | BT:911-916 | "`crates/ffu-sim` holds no floats, unordered maps or sets, interior mutability, clock, files, threads" | KEEP | Core. Also D1 with AO:55, DT:77 and ffu CLAUDE.md; keep links rather than copies. | ffu CLAUDE.md | | s | — |
| BT-25 | BT:179-194/993-1022; 196-209/1047; 224-225/1405-1414; 1155-1163/1375-1382 | "A new `Kind` or `Op` is matched outside `ffu-sim` too." | D1 (four pairs) | MERGE each pair → ref/sim-change-pitfalls.md. Numbering also exists in AO:18 and AO:30-37; make AO the home. | w5695, w4264, w3797, w4271 | | m (text) | low |
| BT-26 | BT:1054-1066 | "merge main only on conflict, no up-to-date rule, the main batch catches the rest" | KEEP | Core | w7947, w7942 (66 of 85 runs) | OWNER (lothsahn w7947) | s | — |
| BT-27 | BT:1252-1255 | "`ff-pr push` merges origin/main into the branch, so the head moves." | C1 with BT:1065 | CUT or REWRITE. BT:1065 says `ff-pr push` merges main only on a conflict. | w3842 (older than w7947) | | m (text vs text) | low |
| BT-28 | BT:1086-1090 | "`ffu-ffbox` (FFBox alone: `lint`, a PR's `gate` ...), `ffu-macos` (the M3)" | L1 | REWRITE to one line: "runner labels: docs/ci-runners.md". ci.yml: no macOS runner since w6836; labels `[ffu, Linux]` and `[self-hosted, ffu, Windows]` since w7959; no lint job since w7943. | w6836, w7959, w7943 | | m (ci.yml) | low |
| BT-29 | BT:1111 | "A pull request runs `fast` ... and `gpu-fast` (`gate-gpu`)" | L1 | REWRITE. ci.yml:9-10: "No GPU job since w8135 (lothsahn's call: PRs run no GPU job)". | w8135 | OWNER (lothsahn w7903 stays; w8135 supersedes this part) | m | low |
| BT-30 | BT:1118-1121, 1130 | "`lint` (as before; it holds the whole-workspace clippy ...)"; "once ffu #1606 is in" | L1 | REWRITE. The PR run is `select` + `gate`. Clippy runs in every test build (ci.yml:2). The batch runs at most hourly (w8666). `inputs.batch` exists, so #1606 is in. | w7943, w8666 | OWNER (lothsahn w7642 merge gate; reword only) | m (ci.yml) | low |
| BT-31 | BT:1145-1154, 1258, 1319-1320, 1360 | "A run whose only jobs left are `ffu-macos` ones, queued for over half an hour, means the M3 is off" | L1 | CUT the macOS-leg handling (force-cancel, "non-macOS leg"). KEEP the line "Never add a runner on m5 (Ben's own Mac) without asking him". | w2895, w3168; superseded by w6836 | OWNER (Ben, m5 runner line kept) | m (ci.yml:21-24) | low |
| BT-32 | BT:1091-1103, 1135-1144 | "Adding or removing a runner label needs repo Administration; a worker cannot do it" | O1 | → ref/landing-and-ci.md. Rare CI-maintenance tasks. | w6781, w6786, w4076 | | s | low |
| BT-33 | BT:1212-1221 | pre-#1067 hand route for docs-only PRs | L1 | CUT the pre-#1067 route | #1067 | | g | low |
| BT-34 | BT:1286 | "How do we make check run in 10 minutes?" | O1 | → ref. This is the history of a CI design, not a rule. | w5321 | OWNER (lothsahn quote; move, do not cut) | s | low |
| BT-35 | BT:1317-1334 | "Read CI by commit, not by `gh pr checks` (a vault token cannot read checks)" | KEEP | Core: 3 lines (run list by commit; `blocked_on ci:`; a `ci:` wait ends at the first red leg). The log-slicing tricks and the biscuit gh 2.46 quirk → ref. | w3272, w3605, w2895, w3552, w3633 | | s | low |
| BT-36 | BT:1336-1343 | "runs the evidence-gate's `pr_evidence.py --repo Final-Factory/ffu --pr <n>`" | D1 (UI:268, 345, 352; DR:270) | MERGE. One home: DR "Art previews", or evidence-gate itself. Each other copy becomes 1 line. | w3097, w2895, w3385 | | m (text) | low |
| BT-37 | BT:1357-1362 | "check ... as soon as the run's last non-macOS leg finishes" | L1 | SIMPLIFY. Drop "non-macOS". Keep "on CONFLICTING, merge main at once". | w3487 | | m | low |
| BT-38 | BT:1390 | "A player-facing row ... starts with a design" | KEEP | Core, 1 line. D1 with UI:41-43 and evidence-gate ui.md item 0. | Ben 2026-11-12 | OWNER (Ben) | s | — |
| BT-39 | BT:2100-2106 | "A number is MEASURED only with its machine, build profile, building count and tick count beside it" | KEEP | Core. The world_range.sh hang (2110-2122) → ref/timing.md. | ffu CLAUDE.md; w6365, w3739 | | s | low |
| BT-40 | BT whole file | 551 `**`, 78 run ids, 45 dates | B1 O1 | SIMPLIFY while moving text. Bold only on the ~10 core rules. One wNNN per rule. Drop run ids and clock times. | — | | m | low |
| BT-41 | BT:2126-2136 | "`python3 check_ffu_skills.py [--ffu <ffu checkout>]`" | KEEP, extend | Keep. Extend it to check crate file paths too; that would have caught UI-01. | — | | s | low |

### ffu-ui (40.6 KB; about 9 KB durable)

| ID | Where | Quote | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| UI-01 | UI:91, 96, 101 | "`tests/bounds.rs`: `check_tree` ..."; "`tests/press.rs`"; "`tests/gate.rs`'s" | L1 | REWRITE the paths to `crates/ffu-ui/tests/it/{bounds,press,gate}.rs`. Measured: the ffu main tree has no `crates/ffu-ui/tests/*.rs`; there are 47 files under `tests/it/`. | — | | m | low |
| UI-02 | UI:39-43 | "a fresh `ui-critic` agent on the stills, and **move only what the person asked to move**" | D1 (evidence-gate checklists/ui.md), M1 | SIMPLIFY to one pointer to the UI checklist. The mandated fresh critic per round is evidence-gate's rule; it belongs to that skill's audit. | w2895, w4008, FP.21 | | s | low |
| UI-03 | UI:45-51 | "Check a 'FF1 draws no X' claim in FF1's presentation code and a real-game still" | KEEP | Trim from 7 lines to 2 | w5484 | OWNER (lothsahn) | s | — |
| UI-04 | UI:63-67 vs DR:105-112 | "Render every client still with `--look looks/ffu.look`" vs "a player's route draws `looks/ffu.look` built into the binary" | C1 | REWRITE as one rule in DR: `--start` stills need `--look`; player routes have it built in since #1487. UI links to it. | w5475, w6204, w7597 | | s | low |
| UI-05 | UI:174-220 | "Tile icon size: the art inside an icon cell has a transparent margin" | L1 O1 | → ref/mock-matching.md. Cut the bullets that only describe a constant now in code (`TILE_ICON`, `fit_px`, `HEADING_FONT`, `INFO_PX`). Keep two: "get the mock pictures attached first" and "measure on the still beside the mock". | w4105, w4201, w4215, w4345 | Ben w1761 quote, see UI-09 | s | med. Measure: ui-critic rounds per HUD PR on the next 5 PRs. |
| UI-06 | UI:221-361 | "The HUD has its own scale" | O1 | → ref/hud.md (21 KB, ~30 bullets). Core keeps 4: Taffy's right/bottom insets resolve against the screen; test with the longest real figures in every locale; count a tab row's width in the longest locale; stills on the FF1 import world. | w4106, w4245, w4196, w4423 | OWNER (lothsahn w4423 "We don't have belts in FF1", kept in core) | s | low |
| UI-07 | UI:251-252 | "Run clippy as CI does, debug, never `--release`" | D1 (BT lint block) | MERGE into BT §2. CI now runs clippy inside every test build (ci.yml:2, w7943). | w4196 | | m (ci.yml) | low |
| UI-08 | UI:268-270, 345-350, 352-356 | "`pr_evidence.py` reads `Reference capture:` and `Art language:` only as plain labels" | D1 (×3 here, plus BT-36) | MERGE into one place (BT-36) | w4264, w4243, w4345, w4302 | | m (text) | low |
| UI-09 | UI:187 and 388 | "differing border-radius values all smashed together" | D1 | MERGE into one "one corner family per window" rule | Ben w1761 | OWNER (Ben) | m (text) | low |
| UI-10 | UI:342-344 and 423-424 | "A stills script builds nothing: build first" | D1 | MERGE | w4243 | | m (text) | low |
| UI-11 | UI:60-62, 123-128, 191-193, 296-308 | "Real-client stills for a HUD: serve a world with `ffu-server --dir <dir> --start <world.snap>`" | D1 (×4, plus DR:105-112) | MERGE into one "client stills" recipe in DR; UI links to it | w2895, w4260, w4241, w4242, w4345 | | m (text) | low |
| UI-12 | UI:284-285 | "run `git merge-file --diff-algorithm=patience` on the `:1:`/`:2:`/`:3:` stages" | L1 | CUT, or move to BT ref. A one-off git trick. | w4246 | | s | low |
| UI-13 | UI:338-341 | "Read the PR's state just before you push a fix onto another worker's branch" | Misplaced | MOVE → BT ref/landing (not UI-specific) | w4317 | | s | low |
| UI-14 | UI:355-356 | "`gh pr edit` exits 1 there on the Projects (classic) deprecation" | L1 | Check, then CUT | w4302 | | g (stale?) | low |
| UI-15 | UI:359-360 | "The Write and Edit tools may refuse to create a file in an ffu slot (w4106, m5)" | L1 / C1 with BT:94-101 | Check; probably CUT. BT treats Edit/Write in a slot as routine. | w4106 | | g | low |
| UI-16 | UI:405-406 | "Use A, the single column with 6 techs a page" | L1 | MOVE to the research screen's design doc in ffu. A one-off design pick. | w4367 | OWNER (Ben). Flag before moving. | s | low |
| UI-17 | UI:101-105 | "A disabled control is a Row, not a dimmed Button" | KEEP, SIMPLIFY | 2 lines. `gate.rs` already fails it, so the test is the guard. | w3968 (66 failures) | | s | low |
| UI-18 | UI:108-112 | "A connected still set needs a fresh `ffu-server` for every shot" | KEEP | Core. D1 with DR:147, 178 and MP:104; merge there. | w4866 | | s | — |
| UI-19 | UI whole | 168 `**` | B1 | SIMPLIFY with UI-05 and UI-06 | — | | m | low |

### ffu-drive (35.8 KB; about 9 KB durable)

| ID | Where | Quote | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| DR-01 | DR:98 | "Always give a window `--seconds N` so nothing you start outlives your work." | B1, D1 (MP:17-19) | REWRITE without "Always" and merge with MP:17. The reason is real. | MP:120-127 (w3469 run outlived its time) | | s | low |
| DR-02 | DR:99-112 | "A still or clip for a person is drawn as Ben plays" | KEEP | Core | w4431; w7597 | OWNER (Ben w4431; lothsahn w7597) | s | — |
| DR-03 | DR:101 vs DR:233, 279 | "FFU ships no building models yet" vs "The art packs are built into the binary" | C1 | REWRITE. 101 looks stale. | w4008, w4965 | | m (text); g (which is current) | low |
| DR-04 | DR:113-135 vs 176-178 | "Never use a desktop grab" ... "What worked was a dxcam full-screen grab" ... "PrintWindow ... gave the true picture" | C1 | REWRITE as a per-machine table (BEAST: PrintWindow; lothdesktop Arc: dxcam topmost plus wake display plus a 30 s delay; BEAST scaled: PrintWindow) → ref/window-capture.md | w3321, w3754, w7597, w7621, w7810, w8362, w8772 | | s | med. One wrong pick wastes a capture leg. Measure: run the table's route once on each machine. |
| DR-05 | DR:136-145 | "Windowed fps A/B ... Interleave the legs (before, after, after, before) under one exclusive bench ticket" | D1 (BT timing) | → ref/timing (shared with BT) | w7621 | | s | low |
| DR-06 | DR:146-222 | "Filming a station order (Move, Land, route Go, Ctrl+Z) in the window with a `.ffs` script" | O1 L1 | → ref/filming.md. Five per-request recipes from 2026-12-04..07. | w8786, w8772, w8740, w8849, w8305 | | s | low |
| DR-07 | DR:223-260 | "When a person asks to see FFU on their own Mac" | O1 | → ref/mac-live-window.md | w6208 | | s | low |
| DR-08 | DR:262-276 | "FF1 stills come from a cached FF1 player, not an editor" | D1 (FF:363 `FF1_STILLS_RULE`, every session) | SIMPLIFY to 1 line, pointing to the prompt rule. Keep pr_evidence as BT-36's home. | w7865 | OWNER (lothsahn w7865). Reword only. | s | low |
| DR-09 | DR:277-372 | "Split toning moves more than it looks." | O1 | → ref/look-and-art.md (about 11 KB of look tuning and art-pack lore) | w4040, w4965, w5188, w5158, w5162, w5314, w8680, w8688, w8020 | | s | low |
| DR-10 | DR:60-66 | "Whose ops `set` sends (w6493, ffu #1265): sender 2 by default" | KEEP | Core. PT:50-54 repeats it; PT links here instead. | w6493 | | s | — |
| DR-11 | DR:23-25 | "`combat:N`'s Stingers stay round their camps ... whatever `scenario.rs`'s doc says" | KEEP | Core (short, measured) | w2895 FP.22 | | s | — |

### ffu-multiplayer (24.9 KB; about 6 KB durable)

| ID | Where | Quote | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| MP-01 | MP:66-69 | "A run longer than your turn needs a `wake_me` pending for its whole length" | KEEP (S1 done right) | Core. It shows the agent a hidden kill. | w2895 (24 h soak killed at 12 h) | | s | — |
| MP-02 | MP:70-79 and 233-248 | "Windows Firewall adds two inbound Block rules named after the exe" | D1 | MERGE into one rule: dry listen first, then check for Block rules, then a remote connect test, all before tickets | w3346 (twice), w3347 | OWNER (Ben "no rerun", w3346) | m (text) | low |
| MP-03 | MP:87-103 and 136-141 | "Check the world commit and probe a join again right before the timed run" | D1 | MERGE (the same w3444 story appears twice) | w3397, w3444, w3469 | | m (text) | low |
| MP-04 | MP:128-148, 56-57 | "Don't agree a fixed wall-clock start before both exclusive tickets are in force." | D1 (BT:155-172) | → ref/pair-runs.md (UTC times, GO handshake, tickets) | w3444, w3397 | | s | low |
| MP-05 | MP:149-175 | "A run 'at N bots' is only at N bots if the server kept them" | O1 | Core keeps 2 lines: read `clients_whole_window` and the write-timeout count; check ffu-runner processes on lothdesktop. The run numbers go → ref. | w4054, w4061, w4087, w4090 | | s | low |
| MP-06 | MP:80-85 | "macOS has no `timeout` command" | D1 (UI:308) | MERGE (once, in MP) | w3923 | | m (text) | low |
| MP-07 | MP:120-127 | "before ffu #469 (w3646), a `--connect ... --clip` run that never joined kept redialling for good" | L1 | SIMPLIFY. Since #469 such a run ends by itself. Keep "record `$!` and end by pid". | w3469, w3646 | | s | low |
| MP-08 | MP:189-209 | "A reimport stops the server before it moves `sector/` aside." | L1 O1 | → ref/world-deploy.md. The #537 fix is in, so the reimport story is history. | #485, #537, run 42557618673 | | s | low |
| MP-09 | MP:249-257 | "A shard's snapshot is copied a share of stations a tick and encoded off the tick" | O1 | MOVE to ffu docs (a design note about ffu code, not how to run it) | w4130 | | s | low |
| MP-10 | MP:104-119 | "Several windowed clients on one server, for stills of what each player sees" | O1 | → ref/pair-runs.md | w8776 | | s | low |

### ffu-playtest, ffu-determinism, ffu-add-op (small; mostly KEEP)

| ID | Where | Quote | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| PT-01 | PT:12-22 | "An agent-API playtest does not make player-facing work done" | KEEP | Core | w7589, w8338 | OWNER (lothsahn ×2) | s | — |
| PT-02 | PT:50-54 | "Never pass `--sender 1` in a playtest that judges what a player can do" | D1 (DR:60-66) | SIMPLIFY to 1 line linking DR | w6493 | | m (text) | low |
| PT-03 | PT:37-39 | "`schema` lists the building kinds (connector, miner, crafter, sink, link, hold, solar)" | L1 | REWRITE as "call `schema`". The FF1 import added many kinds. | — | | g | low |
| DT-01 | DT:31 | "CI runs `crosscheck --out` on Linux (biscuit), Windows (BEAST) and ARM macOS (the M3)" | L1 | REWRITE. ci.yml:958-961: crosscompare is Linux and Windows since w6836; the traces come from check-oracle's and test's slow suite since w7943. ARM macOS is checked by hand on m5. | w6836, w7943 | | m | low |
| DT-02 | DT:27 | "A PR that moves the state hash re-runs the crosscheck after every merge of origin/main" | KEEP | Keep. It is consistent with w7947, which makes such merges rare. | w5686 | | s | — |
| DT-03 | DT:15-25 | "`hashcheck` prints `\"golden_match\":true`" | KEEP | The home for hashcheck and crosscheck. BT §2's copy links here (D1). | — | | s | — |
| AO-01 | AO:18, 30-37 | "After every merge of `origin/main`, check the numbers and your new kinds again" | KEEP, D1 home | Make AO the home for numbering (`row_numbers.py`). BT:224, 1405 and 1414 link here. | w3797, w4866 | | s | — |
| AO-02 | AO:24 | "a fixture writer test there prints hex" | D1 (BT §3 fixture writer) | MERGE (AO home) | w4280 | | s | low |

### FF Factory worker prompt (agents.ts)

| ID | Where | Quote | Cat | Action | Incident | Owner | Label | Risk |
|---|---|---|---|---|---|---|---|---|
| FF-01 | FF:537 (`DISK_HYGIENE`) | "never build ffu in your temp folder or a clone of your own, unless `ffu-slot take` refuses you" | D1 (BT:13-53, 607-648), T1-guard | SIMPLIFY 726 → ~220 bytes: "An ffu checkout is an ffu slot: `eval "$(ffu-slot take --branch <b>)"`; no slot free (exit 4), wait with `--wait 9`; the fence refuses ffu builds elsewhere (exit 5: follow its message); `ffu-slot release` once pushed; ffu-build-test has the rest." This text goes to every worker, game-repo ones included, and the fence (FF:7693, w5920) enforces it. | w5885, w3330, w3764 | OWNER (lothsahn w5885, w3764). Reword only. | m (bytes); s | low-med. Measure: ffu-target GB in `$TMPDIR` from the cleanup logs, 1 week before and after. |
| FF-02 | FF:363 `FF1_STILLS_RULE` | "FF1 reference stills (w7865 ...): brief them to the game repo's `scripts/stills/ff1_stills.py`" | D1 (DR:273-276) | Keep the prompt as the home; DR links in one line | w7865 | OWNER (lothsahn) | s | low |

R1 and S1: no reasoning scaffolds found (1 "think" match in BT, not a scaffold). No resource signal is hidden: the skills surface the bench turn, the 2-minute post-stop kill and Bash timeouts. MP-01 and BT-10 are kept for that reason. Label: m (grep).

## 3. Target structure and sizes after (estimates)

| Skill | Core SKILL.md (on invoke) | Reference files (on demand) | Now → after, on invoke |
|---|---|---|---|
| ffu-build-test | Goal. Slot in 6 lines (BT-02/04/07, the hook line). Toolchain pointer and rustup rule. The check commands: `ci_local.sh`, fmt and ffu-lint, `--workspace --all-features --no-fail-fast` in debug, hashcheck/crosscheck (link DT). Sim rules (911-916) with links to AO. Landing: w7947 merge rule, merge gate and batch (current facts), read CI by commit, `blocked_on ci:`, merge on green, Ben's unrelated-red rule, revert PRs. Owner one-liners (BT-16, BT-26, BT-38, the m5 runner line). Guard one-liners (BT-14). Timing claim rule. ~16 KB | `slots.md` 5 KB; `toolchain.md` 4 KB; `checks.md` 10 KB; `sim-change-pitfalls.md` 14 KB; `landing-and-ci.md` 12 KB; `server-tests.md` 30 KB (or ffu `docs/testing.md`); `timing.md` 10 KB (shared with DR and MP) | 224.8 KB → ~16 KB (−52k tokens per invoke) |
| ffu-ui | Read the tree, look at it, the tests (fixed paths), buttons are ops, design-gate pointer, ~10 rules with incidents (UI-03/06/17/18, `--look` link, rebuild before stills, locale text). ~9 KB | `mock-matching.md` 8 KB; `hud.md` 12 KB; `screens-and-lists.md` 4 KB | 40.6 → ~9 KB (−7.9k tokens) |
| ffu-drive | Build, headless, agent API, MCP sidecar, stills and clips basics, "as Ben plays" (DR-02), the client-stills recipe (UI-11 merged), hot reload, crashes. ~9 KB | `window-capture.md` 5 KB; `filming.md` 6 KB; `look-and-art.md` 10 KB; `mac-live-window.md` 2.5 KB | 35.8 → ~9 KB (−6.7k tokens) |
| ffu-multiplayer | Server and clients, latency and soak commands, shard, 6 rules (MP-01, merged MP-02 and MP-03, MP-05, UTC times, process end). ~6 KB | `pair-runs.md` 6 KB; `fleet-load.md` 3 KB; `world-deploy.md` 2.5 KB | 24.9 → ~6 KB (−4.7k tokens) |
| ffu-playtest | As now, minus PT-02 and PT-03 | — | 6.0 → ~5.3 KB |
| ffu-determinism | As now, with DT-01 fixed | — | 6.3 → ~6.0 KB |
| ffu-add-op | As now. Becomes the numbering home (AO-01). | — | 5.7 → ~5.9 KB |
| **Total** | **~57 KB** (~14k tokens) | ~150 KB on demand (down from ~290 KB of log, after merging duplicates) | **344 KB → ~57 KB on invoke** |

Frequency is a guess: BT is invoked by every FFU worker ("before any work in an ffu checkout"), so its 52k-token cut dominates. Counting invokes in `search_transcripts` before the change would size the saving exactly.

## 4. Top 10 changes by expected value

1. **Split ffu-build-test into a ~16 KB core plus references (BT-01).** It saves ~52k tokens on every FFU session. The narratives (one story per rule) are what the post's O1 and L1 describe.
2. **Move the 84 KB of ffu-server test and flake lore (BT-15) to a reference, or to ffu `docs/testing.md`.** It is the largest single block (~21k tokens). Only a worker writing ffu-server tests needs it. Keep Ben's three test rules as core one-liners (BT-16).
3. **Fix stale CI facts (BT-22, BT-27..31, BT-37, DT-01).** These are behaviour bugs, not only bytes:
   - agents are told to wait on or force-cancel macOS legs that no longer exist;
   - they run "the lint job's" steps separately;
   - they expect `gate-gpu` and Linux `hashcheck` on PRs;
   - they believe `ff-pr push` merges main.

   ci.yml contradicts all of these (w6836, w7943, w8135, w7947).
4. **Collapse the slot rules (BT-02..05, BT-19).** Today they are 11.7 KB plus 5.7 KB of target hygiene. Make them one rule with its incident list, plus one hook line. Shrink the FF:537 duplicate (FF-01), which every worker session pays for, FFU or not. The fence and hooks are in code (w5920, w6038).
5. **Split ffu-ui (UI-05, UI-06): 40.6 → ~9 KB.** Fix the moved test paths (UI-01) and merge its 3+4 internal duplicates (UI-08, UI-11).
6. **Split ffu-drive (DR-04, DR-06, DR-07, DR-09): 35.8 → ~9 KB.** Turn the three contradictory window-capture routes into one per-machine table (DR-04) and fix the "no building models" line (DR-03).
7. **Split ffu-multiplayer: 24.9 → ~6 KB.** Merge the twice-told firewall (MP-02) and world-commit (MP-03) rules; move the fleet-load numbers to a reference (MP-05).
8. **Give each repeated rule one home:**
   - pr_evidence art lines: 5 copies (BT-36, UI-08, DR-08)
   - ci_local and row checks: 3 copies (BT-21)
   - Ben's unrelated-red merge rule: 3 copies (BT-17)
   - the `--sender` default: 2 copies (PT-02)
   - numbering and fixtures (AO-01, AO-02)

   Owner rules are merged, never dropped.
9. **Reduce re-explained code guards to one line each (BT-14, BT-03).** That covers rerunGuard, the kill hook, the w3731 hook, #973, the pr_evidence merge hook and the w6038 slot hooks: about 4 KB, and the boundaries stay in code.
10. **Strip incident payload while moving text:** 78 run ids, 45 dates, ~430 bold pairs across BT, UI and DR (BT-40, UI-19). Keep one wNNN per rule. Also extend `check_ffu_skills.py` to check crate file paths (BT-41), so path drift like UI-01 fails a check instead of misleading a worker.

Rules flagged OWNER-RULE above are only reworded, merged or moved. None is proposed for a cut. UI-16 (Ben's "Use A" pick) and BT-34 (lothsahn's "10 minutes" quote) are proposed moves that should go to Ben as a question.
