# evidence-gate: merge, bench and FF Factory dev lessons

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## From the lessons index, for checklists/merge.md

These index lines sat after "Adding a lesson" (B:EG-05). merge.md is at its size cap, so they are kept here.

- [Never run the whole EditMode suite locally; FULL SUITE means the merge gate's list](../lessons/merge-your-own-pr.md#full-suite-means-the-merge-gates-list-never-a-local-whole-suite-run-w4735-2026-11-19) (lothsahn, w4735, 2026-11-19): five local whole-suite runs cost w4488 about 2.7 h; `test_select.py` now prints the gate's list on FULL SUITE, and the PR's gate and master-batch run the rest.
- [A red leg that swaps files can be auto-saved as a commit that undoes the fix](../lessons/merge-your-own-pr.md#a-red-leg-that-swaps-files-in-the-sandbox-can-be-auto-saved-as-a-commit-that-undoes-the-fix-w5177-2026-11-23) (w5177, 2026-11-23): restore in a `trap`; on a non-fast-forward push read `git log HEAD..origin/<branch>` first, drop a fix-reverting auto-save with `git merge -s ours`.
- [Check that CI ran at the head, and compare a slow file's tests before you blame the runner](../lessons/settle-your-own-guesses.md#check-that-ci-ran-at-the-head-and-compare-a-slow-files-tests-before-you-blame-the-runner-w7705-2026-12-02) (w7705, 2026-12-02): read the head's check-suites; GitHub held pull_request events for about three hours, so start the workflows with `gh workflow run --ref <branch>`; a wall-gate red is compared test by test with the last run first; anchor icacls regexes on the label line.

## From the lessons index, for checklists/bench.md

bench.md is at its size cap, so these are kept here.

- [Ad hoc PERF legs: one exclusive ticket, no adaptive vSync, void reruns, TMP tests need a Canvas](../lessons/settle-your-own-guesses.md#ad-hoc-perf-and-rerun-legs-one-exclusive-ticket-adaptive-vsync-off-a-void-rerun-is-rerun-w4444-2026-11-16) (w4444, 2026-11-16): one `bench_queue.py run --mode exclusive` for all legs (a ticket per leg waited ~42 min each); `--peer-arg solo=-ffNoAdaptiveVSync`; a rerun voided by a person playing is run again; an EditMode TMP layout test needs a parent Canvas.
- [A flake rate counts only failures at an unchanged test](../lessons/settle-your-own-guesses.md#a-flake-rate-counts-only-failures-at-an-unchanged-test-w5454-2026-11-24) (lothsahn's flake list, w5454, 2026-11-24): every "fp" of 11 mobile-station cases was a local run while the test was being edited or the editor was broken; diff `runs.changes` between the failure and the next pass.
- [An old line's runner needs master's whole module set, not a hand-picked list](../lessons/settle-your-own-guesses.md#an-old-lines-runner-needs-masters-whole-module-set-not-a-hand-picked-list-w6154-2026-11-26) (lothsahn, w6154, 2026-11-26): master's ffnightly.py, lab.py and player_slots.py on pre-1.0 48f1fbab failed on `import winstop`; overlay with `scripts/nightly/use_master_runner.sh apply`, and `restore` after the run.
- [A load test must not saturate a machine that hosts CI runners](../lessons/settle-your-own-guesses.md#a-load-test-must-not-saturate-a-machine-that-hosts-ci-runners-w6164-2026-11-26) (w6164, w6066, w6110, 2026-11-26): 16 to 96 Normal-priority busy loops on a 16-thread LothDesktop slowed ffu CI (BelowNormal) 10 to 25 times, to timeouts; cap hogs at cores/2, run them Idle (`start /low`, nice 19), bound their time, prefer a machine without runners ([bench checklist](../checklists/bench.md)).
- [No load, stress or saturation test on BEAST or LothLaptop](../lessons/settle-your-own-guesses.md#no-load-stress-or-saturation-test-on-beast-or-lothlaptop-w8505-w8416-2026-12-05) (w8505, w8416, lothsahn): BEAST has a failing CPU (w8416's full-core test took it offline), LothLaptop overheats; run load tests on another idle machine, or say none is idle ([bench checklist](../checklists/bench.md)).

## From the lessons index: FF Factory dev one-offs

- [A rollback removes only what it can prove it made, and nothing once a start was asked for](../lessons/settle-your-own-guesses.md#a-rollback-removes-only-what-it-can-prove-it-made-and-nothing-once-a-start-was-asked-for-w7650-2026-12-02) (w7650, ff-factory #1839, 2026-12-02): checks fail closed; undo deletes a task or folder only if it is there and names what this run made; from `schtasks /run` on keep everything (a cached process list cannot prove "not running"); `schtasks /create` tasks keep the AC-only battery defaults.
- [A Medium process acts on what a Low agent can reach by handle, never by path or pid](../lessons/settle-your-own-guesses.md#a-medium-process-acts-on-what-a-low-agent-can-reach-by-handle-never-by-path-or-pid-w7705-w7725-2026-12-02) (w7705, w7725, ff-factory #1850, 2026-12-02): delete by handle after checking its final path and link count, kill on a held handle after checking parent pid and command line, and walk label checks to the drive root; review rounds 6 to 8 failed on each.
