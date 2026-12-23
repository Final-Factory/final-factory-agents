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
- **No free slot: wait for one; never build ffu anywhere else** (w5885, lothsahn: "Update instructions so workers block
  on those slots instead of doing builds in temp directories to workaround and causing space issues"). When `take`
  says every slot is held or the drive is short (exit 4 since ff-factory w5885; exit 3 before, whose message still said
  "Build in your temp folder this time": ignore that), run `ffu-slot take --wait 9 --branch <yours>` (it looks every
  30 s; keep it under the Bash tool's 10 min), or set a `wake_me` check-in (15 min) and end your turn, then take
  again. Never a `$TMPDIR/ffu-target`, a clone or a worktree of your own with a cargo build in it: on LothDesktop on
  2026-11-25 five workers built in their temp folders while one Unity worker held a slot all day, and one such target
  held 15.4 GB (w3330). A stale holder's slot frees itself: on no open request at once, stopped or waiting after 30 min
  unused, any holder after 2 h unused, its work saved first on branch `rescue/ffu-slot/<slot>-<holder>-<sha8>`
  (ff-factory docs/ffu-sandboxes.md). A light clone in `$TMPDIR` with no cargo build (to read code, or a `git merge`
  only) is fine: it holds no target. No `ffu-slot` command at all (a machine without w3764) is the one case for a
  clone of your own in `$TMPDIR`.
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

**Before a push, check only what your change touches; the PR gate runs the rest** (lothsahn, w10331, 2026-12-23: "reducing
development wall time"; it replaces w4917's full `ci_local.sh` run before every push). Merge `origin/main` in only on a
conflict (section 4). In your slot, before the first push and again before a push that fixes something:

```sh
cargo fmt --all --check
cargo clippy -p <each crate you changed> --all-targets --all-features --locked -- -D warnings
cargo test -p ffu-lint --test it repo::                          # the repo rules: lists in order, no new compile-time path, ...
cargo test -p <crate> --all-features --locked <the test or module your change is about>   # new tests, and those that cover the code
PY=python3; $PY -c '' 2>/dev/null || PY=python                   # Windows: python3 may be the Store stub
$PY tools/ci-runners/gate_select.py --base origin/main           # what the PR gate will run, extra_tests included: do not run it here too
```

1. **Then push and open the PR at once.** Run rule 2's slow tests, if any, while CI runs, then release the slot
   (`ffu-slot release`, all work pushed) and wait for CI without it. The gate
   builds the whole workspace with clippy and runs the fast tests of every crate that depends on yours, on a clean
   machine. Take a slot again only to fix a red.
2. **A slow or GPU test that covers your code and is not in the gate's list runs once before the merge, by name, here.**
   The gate runs no slow or GPU test except the ones `extra_tests` names. Find yours with
   `grep -E '^(slow|gpu)' tools/ci-runners/test_suites.txt | grep <crate or feature>` and the table in
   [references/checks.md](references/checks.md), "Slow tests by the code you change". Run them before you release the slot
   and before you merge, and name them with their result in the PR body. Do not skip this: w10214's change to station
   moves broke `directory`, a slow test the gate does not run.
3. **A sim change** still follows section 3 and ffu-determinism. The gate runs the crosscheck at one thread; when you change
   threading, job order or partitions, run it at 1, 4 and 16 here too.
4. **The full `ci_local.sh` run is for these only, with the reason written in the PR body** (`Full local run: <why>`): a change to
   `ci.yml`, `tools/ci-runners/` or the test runner; a toolchain or build-setup change; a thread-count or determinism
   change no named test covers; or a request that asks for full runs as its proof (w10305). "To be safe" is no reason:
   of 75 full local runs in two days 56 failed, mostly for the machine, a flake or a red main (measured, w10331).

A full run already going when you read this: if none of those reasons holds, do not wait for it. Do steps 1 and 2 and push.
Stop that run first (`ff-leftovers list` shows it; `ff-leftovers end` ends everything you started, so not while you need
another run of yours), and read nothing into the tests it was in the middle of.

The rest of this section (jobs, its 1 h run, output, the steps by hand, GPU rows, the lint block, crosscheck,
goldens, fuzzing): [references/checks.md](references/checks.md).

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
  landed on main; never to refresh CI or before merging** (w7947, lothsahn, 2026-12-03: "merge main only on conflict,
  no up-to-date rule, the main batch catches the rest"). A pull_request run already tests your branch merged with main
  as main is when the run starts, and ffu `main` requires no up-to-date branch, so a merge only to stay current buys
  nothing and restarts your PR's whole CI: 66 of ffu's 85 PR runs in 3 hours were such merges (w7942). `ff-pr push`
  merges main in only on a conflict (`--merge-base` when you need main's new code). A semantic clash that slips past
  your PR's run is caught by main's batch and its `culprit` ([lesson](../evidence-gate/lessons/merge-your-own-pr.md#merge-main-into-your-pr-branch-only-on-a-conflict-w7947-2026-12-03)).
- Before a push, run section 2's checks for what you changed, not the whole of CI (w10331), and the row checks by hand when
  you touch a row (`row_numbers.py check`, `check_row_docs.py check --base origin/main --body-file B`, section 2): CI runs
  them in the gate job.
- Merge on green: `gh pr merge <n> -R Final-Factory/ffu --merge --match-head-commit <sha>`. "Not mergeable" means
  another PR touched the same lines (now mostly code lists: `Kind` arms, op encode/decode, `SECTIONS`): `git merge origin/main`, keep both sides, push, wait for CI
  again. Never force-push or rebase a pushed branch.
- A flaky test is fixed at its cause, never by a rerun, a retry or a longer timeout (Ben, w2895). In `ffu-server`'s
  tests a server running free (`--tps 0` to an `--until-tick`) can finish its whole run while the test thread is held
  up: on BEAST one 2.17 s progress read let the peers run from tick 2490 to the end with events still unsent, so
  `peers.rs` saw 93 of 100 (measured, ffu #209). Pace such a server from the test (the peers test's `Gate` lets the
  relays the test owns forward only while it is watching). Prove the fix with a planted stall that fails before and
  passes after, plus a loop of 50.
  The mechanisms (pacing, stalls, a full disk, BEAST's freezes) and how each was proven:
  [references/flaky-tests.md](references/flaky-tests.md) and [references/server-tests.md](references/server-tests.md).
- **A test never picks a port and then drops it for a child process to bind later** (Ben, w3096). The process binds
  `:0` itself and reports its address (its JSON start line: `listen`, `peer_listen`, `standby_listen`, `control`), or
  it is handed a listener that is already bound. A port that has been let go can be taken by any `bind(0)` or
  `connect()` on the machine before the child binds it. `directory.rs`'s `free_port()` failed this way on BEAST
  (`bind 127.0.0.1:62923 ... (os error 10048)`, then `replica 1 did not start`, CI run 41885835149) and on
  lothdesktop. Peers whose address is not known yet get `127.0.0.1:0` (never dialled), and the test tells them the
  address afterwards on stdin (`peer ID ADDR`, `replica ADDR`; ffu #225). A restarted process takes a new port.
  Proof: a planted holder that binds the port between the pick and the child's bind fails before and passes after
  (#225 holds every restarted replica's old port), plus the loop of 50 on Windows. A general holder: a hook in the
  test's spawn that binds every `127.0.0.1:N` (N not 0) in the child's arguments that nothing holds yet. An address a
  live process holds fails to bind and is skipped, so it takes only a picked-and-dropped port (w3102: it held 5 and
  failed all 3 of main's failover tests, held none on the port-0 version). A standby reports its held peer port as
  `peer_listen` in its start line (ffu #233), so `--peer-listen 127.0.0.1:0` works there too.
- Check before a test PR merges: `grep -rn 'bind("127.0.0.1:0")' crates/*/tests crates/*/src` and read each hit. A
  listener dropped before its port goes into another process's arguments is the race above. A listener the test
  keeps, or a dead address that is meant to refuse, is fine.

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
| [server-tests.md](references/server-tests.md) | Writing or debugging an `ffu-server` or other multi-process test: wall-clock waits and stalls, BEAST freezing, pacing (`--paced`, `--tps`, `--sync every`), kept connections and TIME_WAIT, `tempfile`, wire decoders, `ffu-server follow`, loose shards, failover chains, kill-on-close jobs and the `unsafe` files |
