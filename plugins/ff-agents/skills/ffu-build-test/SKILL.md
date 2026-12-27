---
name: ffu-build-test
description: "Use before any work in an ffu checkout (Final Factory Universe, the Rust engine in Final-Factory/ffu), to build, test and land a change: the toolchain on FF Factory machines, the checks CI runs (fmt, keep-sorted lint, sim rules, clippy, tests, hashcheck, crosscheck), the snapshot and hash rules a sim change must keep, reading CI on ffu's runners, merging your own PR. Replaces editor-ops there (FFU has no Unity editor)."
---

# Building and testing FFU

FFU is all Rust (Ben, w2757): no Unity editor, no MCP bridge to pin, nothing to refresh. The checks below are the
whole verification. The repo's own `CLAUDE.md` is binding and longer; this skill is the path through it.

This file is the core: the rules every ffu task needs. The detail, each rule with the incident behind it, was moved
whole into `references/`; the table at the end says which file to read when.

## 1. Get a checkout and a toolchain

- **Take an ffu slot: a checkout with a warm cargo target** (w3764, lothsahn: "Can we have ffu sandboxes like final
  factory sandboxes but in a different folder?"): `eval "$(ffu-slot take --branch <your branch>)"` sets `FFU_SLOT`,
  `FFU_DIR` and `CARGO_TARGET_DIR` and cds into `<install>/ffu-sandboxes/slot<N>/ffu`, a worktree of the machine's one
  ffu clone. Its target is the last worker's, kept warm: on BEAST a cold `cargo test --workspace --all-features --no-run`
  took 221 s, warm 0.6 s unchanged, 60 s after an edit, 92 s after a switch 5 commits away (measured, w3764 r176). Run
  `eval "$(ffu-slot where)"` at the top of every later shell call (shell state does not persist); `ffu-slot list` shows
  every slot. A new branch is made from `origin/main`; a branch another slot has comes detached at its tip (push with
  `git push origin HEAD:<branch>`). Branch from `main` (ffu's trunk is `main`, not `master`). Commit as
  `Final Factory <481770+bryding@users.noreply.github.com>`.
- **No free slot (`take` exits 4): wait asleep in line; never build ffu anywhere else** (w5885, w10898). Call
  `mcp__machine__blocked_on` with `ffu_slot: true`, alone (other waits beside it are refused), and end your turn: you
  keep your place while you sleep, where on a timer a freed slot goes to a worker behind you. FF Factory resumes you when
  a slot is set aside for you, for 10 minutes, so your first command then is
  `eval "$(ffu-slot take --wait 9 --branch <your branch>)"`; on exit 4 again, wait the same way. Meanwhile write no ffu
  code and push none that was never compiled (w100098): main moves under it, and a plain error costs a whole CI run. A
  `rescue/` branch of what you already have is fine. No cargo build in `$TMPDIR` or a clone of your own:
  its target fills the disk. A light clone there to read code or for a clean `git merge` is fine. Only a machine with no
  `ffu-slot` command, or exit 5 ([references/slots.md](references/slots.md)), builds in a clone in `$TMPDIR`.
- **Work pushed: run `ffu-slot release` as a command of its own, before any clean-up** (w10898): a refused delete beside
  it stops the release too, and the slot stays held. When an unreleased slot is freed: references/slots.md.
- **Take the slot only from a `take` or `where` that just succeeded; the fence refuses the rest** (w5920; the stories
  behind it, w2895, w3962, w5476, w5656, w5681, w6256, w7626, w7916 and w8372, are in
  [references/slots.md](references/slots.md)). Start every shell call with `eval "$(ffu-slot where)"`, and after any
  wait or resume with `eval "$(ffu-slot take --branch <your branch>)"`, on a line of its own, never piped or
  redirected. Write `cd "${FFU_DIR:?no ffu slot}" || exit 1`, and build every Edit, Write and Read path from
  `$FFU_DIR`, never from a path in a summary, a note or a saved script. Before any git write in a slot,
  `git branch --show-current` must be the branch you took and `git status --short` must hold only your edits. Any "no"
  means stop and touch nothing. A refusal means you are in someone else's checkout: leave it, `take --branch <yours>`,
  and never work around it.
- **Commit in your ffu slot before any wait, as a WIP commit** (lothsahn, w7295): before a `wake_me`, a `blocked_on` or the
  end of a turn, `git add -A && git commit -m "WIP: <what>"` in `$FFU_DIR` (amend or squash it later). On biscuit,
  2026-11-30, a sweep freed w7254's slot3 during its 90 min check-in, and the docs it then wrote there uncommitted were
  moved to `rescue/ffu-slot/slot3-dfb35944-20dbcdf2` and the tree reset to origin/main by its own retake. A commit stays on
  your branch whatever happens to the slot.
- The toolchain, cmake and SDL3, the bench queue and cargo targets:
  [references/toolchain-and-targets.md](references/toolchain-and-targets.md) and
  [references/bench-and-timing.md](references/bench-and-timing.md).

## 2. The checks, in CI's order

**Before a push, check only what your change touches; the PR gate runs the rest** (lothsahn, w10331, replacing w4917):

```sh
bash "$FF_SKILLS/ffu-build-test/ci_local.sh"   # fmt, clippy and lint of the changed crates; then lists the gate's tests and
                                               # the slow tests of those crates the gate leaves out
cargo test -p <crate> --all-features --locked <the tests your change is about>
```

1. **Push and open the PR at once.** Run rule 2's tests while CI runs, then `ffu-slot release`, as its own command.
   First list each new test that takes a GPU adapter in `gpu-fast` (`tools/ci-runners/test_suites.txt`, then
   `python3 tools/ci-runners/test_suites.py check`): unlisted, it passes here and turns the gate red (w9048, w9145).
2. **A slow or GPU test that covers your code and is not in the gate's `extra_tests` runs once, by name, before the merge**
   ("Slow tests by the code you change", [references/checks.md](references/checks.md)); put its result in the PR body.
3. **Threading, job order or partitions changed:** crosscheck at 1, 4 and 16 threads here; the gate runs one.
4. **A full run is `ci_local.sh --why "<reason>"`, the reason also in the PR body** (`Full local run: <why>`; see checks.md).
   One going without a reason: stop it, do 1 and 2.
5. **A run that holds over 2 GB goes through the memory gate** (w10514):
   `tools/ci-runners/build_gate.sh --need <peak GB> <test binary> <filter>` (checks.md, Heavy tests).

The rest (the full run, steps by hand, GPU rows, crosscheck, goldens, fuzzing): [references/checks.md](references/checks.md).

## 3. The rules a sim change keeps

`crates/ffu-sim` holds no floats, unordered maps or sets, interior mutability, clock, files, threads, environment, GPU
or unsafe code, and no panics in the tick (use `get`, `checked_*`, `saturating_*`, `wrapping_*` and say why).
`tools/check_sim_rules.sh` greps comments too, so write a banned type's rule in words. Every change to a sector is an
`Op` through `Sector::submit` (adding one: `/ff-agents:ffu-add-op`). A snapshot layout change bumps
`SNAPSHOT_VERSION`, keeps the old decoder and adds a fixture in `crates/ffu-sim/tests/fixtures`; existing fixtures are
never rewritten (`tools/check_snapshot_compat.sh BASE_REF` holds it in CI). No thread count may change a hash.

- FFU allows `unsafe` only in files `tools/check_sim_rules.sh` names, and a new one needs Ben's or lothsahn's word
  (ffu `CLAUDE.md`): CI's lint went red on #493's first push. Put the Win32 calls a test needs in one test-only
  file and ask before pushing; Ben allowed `tests/support/kernel.rs` (2026-11-08).
  (From the kill-on-close test, w3694, in [references/server-tests.md](references/server-tests.md).)

The lessons of kinds, hash parts, snapshot sections and fixtures: [references/sim-changes.md](references/sim-changes.md).

## 4. Land it: PR, CI with gh, merge your own

- **Merge `origin/main` into your PR branch only when GitHub reports a conflict, or your change needs code that just
  landed on main; never to refresh CI or before merging** (w7947, lothsahn: "merge main only on conflict,
  no up-to-date rule, the main batch catches the rest"). A PR run already tests your branch merged with main, and each
  extra merge restarts the whole CI. `ff-pr push` merges main in only on a conflict (`--merge-base` when you need main's
  new code). FF Factory merges main in by itself when its CI queue or pre-merge check needs it: a head you did not push
  is that, so wait on it ([lesson](../evidence-gate/lessons/merge-your-own-pr.md#merge-main-into-your-pr-branch-only-on-a-conflict-w7947-2026-12-03)).
- **CI red: read the verdict lines first, then fix everything in one push** (w100098). The gate has already rerun each
  failing test alone, on your head and on main's tip, and says whose it is:
  `gh run view <run> -R Final-Factory/ffu --log-failed > "$TMPDIR/red.log"; cut -f3- "$TMPDIR/red.log" | cut -c30- | grep -E '^##\[error\]|^error(\[E[0-9]+\])?:|^test .*FAILED' | sort -u | cut -c1-300 | head -40`
  (a `fp-math ... de13466e` line is a passing test's planted fault).
  - "this pull request breaks it", or a compile or lint error: yours. Fix every failure listed, and what your own
    checks found meanwhile, then push once.
  - Anything else (a timeout, a stall, a test your diff does not touch): before you read any code, look for its fix in
    one step: `test_history` (query `failures`, the test's name), `search_transcripts` for the name, and
    `gh pr list --search`. In flight: `blocked_on` that PR. Nobody on it: landing.md, "A red in a test your PR does not touch".
- Run the row checks by hand when you touch a row (`row_numbers.py check`,
  `check_row_docs.py check --base origin/main --body-file B`).
- Merge on green with `ff-pr merge`. "Not mergeable": another PR touched the same lines; `git merge origin/main`, keep
  both sides, push, wait for CI again (landing.md). Never force-push or rebase a pushed branch.
- A flaky test is fixed at its cause, never by a rerun, a retry or a longer timeout (Ben, w2895). Prove the fix with a
  planted stall that fails before and passes after, plus a loop of 50: [references/flaky-tests.md](references/flaky-tests.md)
  and [references/server-tests.md](references/server-tests.md).
- **A test never picks a port and then drops it for a child process to bind later** (Ben, w3096): the process binds `:0`
  itself and reports its address. Before a test PR merges, `grep -rn 'bind("127.0.0.1:0")' crates/*/tests crates/*/src`
  and read each hit (server-tests.md, "Ports").

## Checking these skills

`python3 check_ffu_skills.py [--ffu <ffu checkout>]` (beside this file) fails when an `ffu-*` skill names a Unity or
FF1 tool, or, given a checkout, a binary, subcommand, flag, agent method or `tools/` script ffu does not have. Run it
with `--ffu` after changing any `ffu-*` skill or after ffu's command line changes.

`skill-map.md` beside it says, for every ff-agents skill, what to use in an ffu checkout: an `ffu-*` skill, the same
skill (shared), or nothing yet (FF1 only, with the reason). The checker fails a skill the map leaves out, a replacement
that does not exist, and an FF1 skill whose description does not name its replacement. A new ff-agents skill needs a
row there.

## When to read which reference

| File | Read it when |
|---|---|
| [slots.md](references/slots.md) | A wait loop for a slot, exit 5 (outside the worker fences), a second branch, a slot given away (`rescue/ffu-slot/...`), `TMPDIR` reset by `ffu-slot where`, or a hook's refusal; the slot stories, among them "Never `cd` into a slot path you remember; take it from `ffu-slot where`" and the checklist before any git write in a slot |
| [toolchain-and-targets.md](references/toolchain-and-targets.md) | `cargo` not on PATH, `rustup` "Access is denied", cmake or SDL3 build failures, a `pgrep -f` or `tasklist` wait loop that never ends, `head` on an ffu command's stdout, a second checkout or worktree beside the slot, a big target, cleaning up targets and clones before DONE |
| [bench-and-timing.md](references/bench-and-timing.md) | Any timing: `bench_queue.py timed` and its ticket, `cargo --timings`, A/B and phase timing (`ffu-headless parts`), pinning a run on Windows, which binary to time; section 5, "Timing claims" |
| [checks.md](references/checks.md) | Running `ci_local.sh` (which jobs, its output, SKIP and NOT RUN, the Windows build gate, a sandboxed Mac), the steps by hand, one test file, `keep_sorted.py`, hashcheck and crosscheck rows, golden images, `.ffpack` re-bakes, GPU tests, fuzzing; a test runner that "ran no test"; a storm of 0xc0000142 on Windows |
| [sim-changes.md](references/sim-changes.md) | A change in `crates/ffu-sim`: the sim-rules words, its clippy, fixture writers, a new FF1 build, snapshot sections and versions, a new `Kind` or `Op`, a new hash part, a per-tick constant, a derived index, the FF1 importer, an incremental hash or sync |
| [landing.md](references/landing.md) | Opening, merging and resolving your PR: merging main (when, and checking it compiles), conflicts (`keep_sorted.py --remerge`, fixed-length arrays, feature-gated lists, wire frame ids and keys), rows and their numbers, "A PR that changes only `docs/` runs no CI", "A player-facing row ... starts with its design", merging over a red in a test your PR does not touch, a push that starts no CI run, main that stops compiling; section 4 |
| [ci-runners.md](references/ci-runners.md) | Reading a CI run with gh (by commit, job logs, `ci:` waits), the merge gate and the batch on main, the seven test suites, runner labels and moving a job, FFBox's watchdog, runner faults (temp leak checks, LNK1171, shutdown signals, artifact uploads, stale build-script `out/`), repeat.yml, art PRs and `pr_evidence.py`; section 4 |
| [check-in-10-minutes.md](references/check-in-10-minutes.md) | Why `check` runs through `tools/run_tests_parallel.py`, why the oracle tests run in `check-oracle`, and where a slow `check` spends its time (lothsahn: "How do we make check run in 10 minutes?") |
| [flaky-tests.md](references/flaky-tests.md) | A test that fails now and then: a full disk first, then the cause; native deaths and minidumps, loose shards as clocks, and each flake fixed at its cause with its plant and loop |
| [server-tests.md](references/server-tests.md) | Writing or debugging an `ffu-server` or other multi-process test: wall-clock waits and stalls, BEAST freezing, pacing (`--paced`, `--tps`, `--sync every`), kept connections and TIME_WAIT, `tempfile`, wire decoders, `ffu-server follow`, loose shards, failover chains, kill-on-close jobs and the `unsafe` files, a port a test picks |
