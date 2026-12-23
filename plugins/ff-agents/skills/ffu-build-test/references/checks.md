# ffu-build-test: The checks, in CI's order, and running them locally

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 2. The checks, in CI's order

**`cargo test` that ends "could not execute process `.../node.exe .../.cargo/ffu-test-runner.ts ...` (never
executed) ... Access is denied. (os error 5)" ran no test** (w7620): the slot's test runner (w7904's
`.cargo/config.toml` `runner`) is out of that sandbox's reach. It is not a test failure, and not a pass. Build the
test binaries with `cargo test <spec> --no-run --message-format=json`, take each `"executable"`, and run it from
`crates/<crate>` (cargo's working folder for a test), reading its `test result:` line.

**What to run before a push is in SKILL.md section 2** (w10331): fmt, clippy and ffu-lint, the tests your change is about, and the
slow or GPU tests below that the gate leaves out. Then push, and the PR gate runs the rest. The full `ci_local.sh` run is only
for a reason written in the PR body: a change to `ci.yml`, `tools/ci-runners/` or the test runner; a toolchain or build-setup
change; a thread-count or determinism change no named test covers; or a request that asks for full runs as its proof (w10305).
"To be safe" is no reason: of 75 full local runs in two days 56 failed, mostly for the machine, a flake or a red main (measured,
w10331). To stop a full run already going, find it with `ff-leftovers list`; `ff-leftovers end` ends everything you started, so
not while you need another run of yours. Read nothing into the tests it was in the middle of. Find a slow test by name with
`grep -E '^(slow|gpu)' tools/ci-runners/test_suites.txt | grep <crate or feature>`.

### Slow tests by the code you change (w10331)

The PR gate runs the fast suite, plus the slow tests `gate_select.py` prints as `extra_tests` for your files (raids and
camps, FF1 import, mining, the `ui_drive` window scripts), the one-thread crosscheck for a sim change, and the panels' UI
gate when ffu-ui is selected. Everything else marked `slow` or `gpu-*` in `tools/ci-runners/test_suites.txt` runs only on
main after the merge. So run the ones that cover your code once, by name, before the merge:

| You change | Run |
|---|---|
| Station moves, trips, landing, `world/directory.rs`, `cells/shifted.rs` | `cargo test -p ffu-sim --all-features --test it directory::` |
| Links, cargo between stations | `... -p ffu-sim ... --test it links_conserve::` |
| Building sites, yards, supply across stations | `... -p ffu-sim ... --test it site_reaches::`, then `site_unbuild_across::` |
| Cells battles, how they split or run in parallel | `... -p ffu-headless ... --test it world_cells_`, `... -p ffu-sim ... --test it battle_handover::` |
| Threads, job order, rate mode | `cargo run --release -p ffu-headless -- crosscheck --threads 1,4,16 --golden golden/crosscheck`, `... -p ffu-headless ... --test it rate_` |
| Snapshots, saves, loading | `... -p ffu-server ... --test it saves::` |
| Shards, owners, standbys, gateways, deploys | the `ffu-server` file of that name (`peers::`, `failover::`, `gateway_`, `station_move::` in `it`; `--test owner_term`, `--test rolling_deploy`, `--test sim_switch`) |
| Drawing (ffu-render, the client's effects, captures) | that effect's own `gpu-*` tests by name; the gate has no graphics card |
| Sound | `... -p ffu-audio ...` with the test's name |

One failure among them is worth one rerun alone, to tell your change from a loaded machine; a second failure is yours
until main fails it too. This table comes from what the tests cover; the first row is the one real defect that only a slow
test caught in the 75 full local runs of 2026-12-21 to 12-23 (w10214, measured), the others are read from the suite list.

### The full run

It was the rule before every push from w4917 to w10331 (ffu PR #876 went red on a CI step its worker had not run; in w4889 running
every step caught a failing `ffu-client` test before the push). Now the PR gate runs those tests.

`ci_local.sh` (beside SKILL.md) reads `.github/workflows/ci.yml` at your HEAD and runs every step of the jobs
main's batch runs on your OS, as written there, so a job or step CI adds runs here with no change to the script:

```sh
bash "$FF_SKILLS/ffu-build-test/ci_local.sh" --why "<reason>" [PR] [BODY_FILE]   # Codex/no FF_SKILLS: the plugin's skills/ffu-build-test/
#   PR / BODY_FILE: run as on that pull request (or, BODY_FILE alone, a new one) instead of a push to main.
#   The row checks are not among the steps it runs (they are in the gate job): run them by hand, below.
#   --list prints the plan (no reason needed); --jobs check-oracle runs named jobs only (comma-separated)
#   Without --why it runs only the quick checks of the changed crates (w10331); --jobs without --why exits 2.
```
- **Which jobs** (w8415): by default every job whose `if:` holds for a push to main, that has no `needs:` and that
  lists your OS in its `runs-on` or matrix. On ffu main 041f7d86 that is `check`, `check-oracle` and `check-release` on
  Linux, `check` and `test` on Windows. macOS has no ffu job (no runner since w6836), so a Mac runs the Linux jobs,
  with `--suites ... slow-linux` (or `slow-windows`) rewritten to `slow-macos`; a step CI runs only on Linux
  (`if: runner.os == 'Linux'`: the lavapipe goldens) is `NOT RUN` there and counted, not passed. The chosen jobs print
  on stderr first; a job of this OS whose `if:` cannot be read is a `NOT RUN` row (`<job>-00-job`).
  ci.yml has no `lint` job since w7943 (its checks are tests in the suites); `--jobs` with a job ci.yml lacks exits 2.

- It prints one `PASS`, `FAIL` or `SKIP` line per step, writes each step's log to `<run folder>/step-<job>-<NN>-<name>.log`
  (the run folder, `$TMPDIR/ci-local-<date>-<time>`, prints on stderr at the start; before w10271 the logs were in `$TMPDIR` itself),
  and prints the last 30 lines of every failed step. Every step runs after a failure too, so one run names every red.
  Exit 0 no step failed (only the last line `every step passed` means none was SKIPPED or NOT RUN either), 1 a step
  failed, 2 no plan (or TMPDIR unset or `/tmp`), 3 refused beside a live run (nothing ran; next item). On ffu main c919026a on lothdesktop it planned 30 steps, ran 15 and
  all passed in about 25 min with a warm slot target: clippy 26 s, the test build 269 s, `cargo test --workspace` 994 s,
  the lavapipe step 189 s (measured, w4917).
- **Two runs at once** (w10271: two runs started in the same second shared a run folder, and the one for `check` and
  `check-oracle` ran `check-release`'s steps and printed only PASS). Each run now has its own run folder (plan, scripts,
  logs) and its own runner temp folder (`rt`, or `rt2` to `rt9` while others are held). What two runs in **one checkout**
  still share decides, whatever `TMPDIR` each has (read from ci.yml and its scripts on ffu main, 2026-12-22):

  | Jobs | Share | Side by side in one checkout |
  |---|---|---|
  | `check-release` beside `check`, `check-oracle` or `test` | nothing they write (`target/release`, `target/compat-base`, `deploy-base`, `sim-switch-b` against `target/debug`) | yes |
  | any two of `check`, `check-oracle`, `test`, or one of them twice | `target/debug`, `ffu-test-times.json` and `ffu-test-mem.json` beside it, `crosscheck-out/` (emptied by a run's step, moved away at a run's end), the capture folders | refused, exit 3 |
  | `check-release` twice | `target/release/ffu`, rebuilt with and without `agent-api` while the other run probes it | refused, exit 3 |
  | any other job (`gate`, `release`, ...) | not worked out, so it counts as both | refused beside any run |

  To run `check` and `check-oracle`, name both in one run (`--why "<reason>" --jobs check,check-oracle`): it runs them in turn, each with
  its own results. The default run has all of main's batch, so nothing runs beside it. Runs in different checkouts (two
  ffu slots, each with its own target) never refuse each other. `--list` takes no lock. The locks are
  `ci-local-debug.lock` and `ci-local-release.lock` in the checkout's git dir and `$TMPDIR/rt<N>.lock`; a killed run's
  are taken over by the next run once its process is gone (its cargo may outlive it: end that first).
- It skips only runner upkeep, each with its reason on the `SKIP` line: PATH setup and non-bash temp setup (a bash
  step that writes `TMPDIR` to `$GITHUB_ENV` runs, harmlessly, as the key is kept out), `actions/*`, `rustup
  toolchain install`, `keep_target.sh`, `runner_health.sh`; and on Windows and macOS `sweep_target_test.sh` (`--all`
  runs it). It puts cargo (`CARGO_HOME`, `~/.cargo`, else `$FF_WORKER_ROOT/tools/cargo`) and on Windows cmake on PATH
  itself, and a `python3` shim over the Store stub.
- Every step runs with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` (unless the workflow sets them), as CI's Linux
  Python writes UTF-8. Without them Windows Python writes stdout in cp1252, and the row-doc step's
  `print(...body...)` died on the robot emoji of the PR body's "Generated with Claude Code" line
  (`UnicodeEncodeError: 'charmap' codec can't encode character '\U0001f916'`; w4987, measured on lothdesktop).
- No step hangs the run: one past its `timeout-minutes`, else `CI_LOCAL_STEP_MINUTES` (default 60), is ended and prints
  `TIMEOUT` with its log's tail, and counts as a failure. On macOS that needs `gtimeout` (Homebrew coreutils); without
  it the script says so and runs untimed.
- **The Windows build gate's objects are labelled Low; a Low worker's gated steps run** (w5460 found it, w5498 fixed it,
  ffu #1090 and #1095, 2026-11-25). FF Factory workers run at Low integrity and the CI runners at Medium, as the same
  user, so an unlabelled `Local\ffu-build-claims` map that a runner made refused a worker's gate read-write
  (no-write-up: "Access to the path is denied" from `CreateOrOpen`, and lint's clippy and check's `--no-run` step
  failed in 2 to 4 s). `build_gate.ps1` now creates each mutex and the map with the DACL only, then lowers the label with
  `SetSecurityInfo(SE_KERNEL_OBJECT, LABEL_SECURITY_INFORMATION)`. A gate that finds an older gate's unlabelled map
  opens it read-only and still takes its slot. If you still see "could not be labelled" or a denial, that is the gate,
  not your change: report it (and, to get on, run the step's cargo command directly with `CARGO_BUILD_JOBS=8`).
  - **Verified at Low on lothdesktop** (w5623, 2026-11-25, ffu at 07fd1336): the gate around clippy and around
    `cargo test --workspace --all-features --locked --no-run` printed `build gate: slot k of 2` and exited 0. A Low
    PowerShell opened `Local\ffu-build-claims` read-write while a Medium runner's gate on main held it (the `play`
    zip job). `build gate: the claims map was made without the Low label (an older gate holds it); reading it only`
    is not a failure: a CI job whose code predates #1095 holds the map (a run created before 08:58Z that day, or a PR
    run whose merge commit was made before then). The gate still holds its slot and only skips writing its claim.
  - **The gate prints `all N build slots busy for S s; waiting` only after each 60 s wait** (`build_gate.ps1`, the
    `WaitAny(..., 60000)` loop). A shorter wait shows only as `slot k of N after M s`: to see the wait line in a
    two-gate test, hold the first gate for more than 60 s.
  - **A label in the create call's own security descriptor is refused at Medium** ("A required privilege is not held by
    the client", every Windows runner, runs 45536839733 and 45544315316), while a Low creator may set it: so a shared
    named object (mutex, mapping, event) between Low workers and Medium processes is created first and labelled after.
    Test such a change at both levels, and check that the green run reached the create (its log line), not only an open
    of objects something else made: #1090 went green while every runner fell back to unlabelled objects.
- **`if:` and `${{ }}` are evaluated as GitHub does** (w8415): `||`, `&&` (each returns an operand), `!`, comparisons,
  parentheses, `always()`, `success()`, `cancelled()`, `startsWith`, `endsWith`, `contains`, `format`, over
  github, matrix, runner, inputs (workflow_dispatch defaults), env and strategy; comparisons coerce types as GitHub
  does (`'1' == 1`, strings case-blind). `failure()` depends on the steps before it, which a plan made ahead cannot
  know, so its step is NOT RUN; `&&` and `||` skip the side they do not need, as GitHub does. check-release's
  previous build (`github.event.before`, or on a PR `pull_request.base.sha`) is `git merge-base origin/<base> HEAD` on
  a branch and empty on main, where the steps take HEAD~1; with no `origin/<base>` it warns. A step that needs what a local run has
  no value for (`steps.*`, `needs.*`, `job.status`) or syntax it cannot read prints `SKIP ... (NOT RUN: <why>)`, and the
  summary counts them (`N step(s) NOT RUN, not checked here`). Read each one: it was
  not checked. Teach `ci_local.py` the form (and its test) if it is a check you need.
- **Drift stops it**: a step key it does not expect, or a job `--jobs` names that ci.yml lacks, ends the plan with
  exit 2 naming it. A shell other than bash is a `NOT RUN` skip, and on Windows a step with no `shell:` (job or
  workflow `defaults` included) runs in pwsh on GitHub, so it is one too.
- **Temp folder** (w8415): every step's `TMPDIR` (and on Windows `TMP`/`TEMP`) is `$TMPDIR/rt` (`rt2` to `rt9` beside live runs), as CI points them at
  `runner.temp`. It is short on purpose: the crash monitor's socket path must fit in 100 bytes (`ffu-crash`
  `SOCKET_PATH_ROOM`) and falls back to `/tmp` otherwise, which a Mac worker's sandbox refuses ("crash monitor:
  Operation not permitted", every crash-monitor test, w8364). The script warns on macOS when `$TMPDIR/rt` passes 41
  bytes; then export a shorter `TMPDIR` under your worker root before running it. `RUNNER_TOOL_CACHE` is
  `$TMPDIR/tool-cache` unless set, shared by all runs (`pg_cluster.sh` moves its unpacked copy into place whole). A run
  empties its own `rt` at its start (an unset `TMPDIR` or `/tmp` exits 2): `pg_cluster.sh` unpacks PostgreSQL there once, not into the step's temp folder,
  where `check_temp_leaks.sh` failed check's Postgres step for the leftover `ffu-ci` folder (w8415, m3).
- Local differences, each kept small on purpose: `git fetch --depth=1` runs without `--depth` (it would make the shared
  clone behind an ffu slot shallow); `--target-dir target` becomes your `CARGO_TARGET_DIR`; the workflow's
  `CARGO_INCREMENTAL` and `CARGO_PROFILE_DEV_DEBUG` are left out so your warm target is reused (`--ci-cargo-env` keeps
  them); a bash step's writes to `$GITHUB_ENV` reach the job's later steps (temp-folder and cargo keys excepted), and a
  skipped setup step's literal `KEY=VALUE` writes (Windows `FFU_TEST_JOBS=2`) are passed on too; CI's hand-off of a
  red to `culprit_early.py` is skipped; the output folders steps make in your tree (`lavapipe-captures/`, `warp-captures/`, `crosscheck-out/`) move into the run folder after it, so `ffu-slot release` is not refused for them (w8434).
- It does not run `select`, `gate`, `green-mark`, `crosscompare`, `culprit-early` or `release` (pull-request, `needs:`
  or release jobs), nor another OS's jobs; hashcheck and crosscheck by hand, below, when your change touches the sim.
  Since w7642 a pull request's own CI runs only the merge gate (section 4), and main runs the whole
  set after the merge.

**Heavy tests by hand go through the machine's memory gate** (w10514). On 2026-12-23 whole-save import tests (`ff1_import_*`)
run on biscuit straight from the test binary grew to 15 GB and more, and the pull request step CI's gate had already admitted was
OOM-killed. Your own memory cap does not prevent that: it is 90% of the machine. So:

- Build with `tools/ci-runners/build_gate.sh cargo test --release ... --no-run`, then run
  `tools/ci-runners/build_gate.sh --need <its peak in GB> <test binary> <filter>`, one such run at a time. Its last line
  (`held at most 5.4 of 6.0 GB claimed`) gives the next claim. This holds for any test, bench or tool over 2 GB, run from a script too.
- A test that reads a player's save (`FFU_FF1_*`, `FFU_WITTLEBASE3`) refuses to run without a claim that covers it, and names the
  command. Never set `FFU_GATE_NEED_GB` yourself. Peaks per test: ffu's docs/ci-runners.md, "Heavy tests by hand". Some pass 18 GB,
  which biscuit cannot admit: run those on a machine with more memory.
- After `going on` or `running ungated` there is no claim: run it again later. Never cut test threads to fit (lothsahn, w7990).

The same steps by hand, for reading or running one:

```sh
PY=python3; $PY -c '' 2>/dev/null || PY=python      # Windows: python3 is the Store stub (exit 49), python is real
# the checks of CI's former lint job (tests in the suites since w7943), step by step:
cargo fmt --all --check && cargo fmt --manifest-path fuzz/Cargo.toml --check
./tools/check_sim_rules.sh
$PY tools/test_row_numbers.py && $PY tools/row_numbers.py check --base origin/main --prs
$PY tools/test_check_row_docs.py && $PY tools/check_row_docs.py check --base "$(git merge-base origin/main HEAD)" --body-file <your PR body file>
$PY tools/test_keep_sorted.py && $PY tools/keep_sorted.py
$PY tools/test_step_probe.py && $PY tools/test_stallprobe.py && $PY tools/test_overload_audit.py
cargo clippy --workspace --all-targets --all-features --locked -- -D warnings
cargo check --manifest-path fuzz/seeds/Cargo.toml --locked --target-dir target
cargo check --manifest-path fuzz/Cargo.toml --bins --locked --target-dir target
bash tools/ci-runners/runner_health_test.sh          # sweep_target_test.sh too, on Linux only (below)
# then the check and test jobs:
cargo test --workspace --all-features
cargo run --release -p ffu-headless -- hashcheck --golden golden/hashcheck.txt
cargo run --release -p ffu-headless -- crosscheck --threads 1,4,16 --golden golden/crosscheck
```

- **`check_row_docs.py check` needs `--base`** (w9151): without it, it dies on a TypeError in `pr_base(None)`.
- **Run the row checks, `check_row_docs.py` included, before a push that touches a row** (w4510; `ci_local.sh` does
  not run `row_numbers.py check` or `check_row_docs.py check`, which CI runs in the gate job). It needs only python and git on
  Windows, macOS and Linux; no CI-only tool. It enforces docs/PLAN.md "Taking a row": a row's status or new row goes in
  `docs/rows/<Id>.md` and its FF1 notes in `docs/oracle/<Id>.md`, never an added PLAN.md table line or ff1-oracle.md
  line, unless the PR body has a line `Plan-edit: <why>`. CI reads that body from the PR event, so pass the same file
  you give `ff-pr push --body-file` (an open PR's: `gh pr view <n> --json body --jq .body > "$TMPDIR/body.txt"`), and use
  the merge-base, not `origin/main`, for `--base` on a branch older than main. ffu #867 (w4493) and #869 (w4492) each
  went red twice on this step before a fix; run locally, it exits 1 on #869's 9fc831b839 and 0 on its fix ec25332e25,
  and on #867's 97e0d3fbb2 exits 1 with an empty body and 0 with its `Plan-edit:` line (measured, lothdesktop, w4510).
  A body edit alone does not turn a red run green: re-running a job reuses the old event, so push again after it (#867
  pushed b616ee6e6c for that).
- `sweep_target_test.sh` fails on Windows (NTFS reads do not move access times) and skips on macOS (no GNU find);
  CI runs it on Linux. Run it there, or leave it to CI, unless you changed `tools/ci-runners/` (measured, w4510).
- **On a sandboxed, screen-locked Mac (m5, macOS arm64) two `ci_local.sh` steps print SKIP, not PASS, in code your PR
  did not touch** (w5683 on ffu #1172; ben's requests w5992, w5994; step numbers of that day's ci.yml): check-07
  `run_tests_parallel`, whose
  `ffu-client` crash_upload, `ffu-crash-receiver` route and `ffu-crash` monitor tests cannot start the crash monitor
  inside the worker sandbox (`crash monitor: Operation not permitted (os error 1)`, 9 tests), and check-08 renderer
  golden images on lavapipe (`no GPU adapter`, 42 of 87 in `ffu_render`; the step stops there, so its `ffu-client`
  packs, capture_check and `ffu-ui` gate commands do not run). `ci_local.py classify` reads a failed step's log and
  turns it to `SKIP ... (not passed: N test(s) need ...)` only when every failed test in every failed binary shows one
  of the `LACKS` messages; any other failure keeps the step FAIL, and the summary says `N step(s) SKIPPED for what this
  machine lacks, not passed`. Say so in the PR evidence and rely on CI's runners for them. Today's ci.yml runs the
  lavapipe goldens only `if: runner.os == 'Linux'`, so on a Mac that step is `NOT RUN` and never starts.
  `runner_health_test.sh` (`date: illegal option -- d`) passes on macOS since ffu #1174 (BSD `date -j -f`).
  **Since the short `$TMPDIR/rt` (w8415) one crash-monitor test is left**: on m3 (ffu main 041f7d86, measured
  2026-12-05) check-oracle-12 printed `SKIP (not passed: 1 test(s) need the crash monitor)` for `ffu-crash`'s
  `long-temp-folder-minidump`, which uses an over-long temp folder on purpose and so always falls back to `/tmp`; the
  other crash-monitor tests passed. Every other step of check, check-oracle and check-release that ran passed (about
  30 min); the lavapipe goldens did not run there (Linux only).
  On LothDesktop (a Low-integrity worker, V: Dev Drive, ffu cc78fbc17, w8434) the same test failed with `crash monitor:
  An attempt was made to access a socket in a way forbidden by its access permissions. (os error 10013)` while ffu's
  own Windows runner passed it (run 47532263662); that message is a `LACKS` entry too. Every other step of check and
  test passed there, the WARP goldens included (about 1 h 38 min).
- Run what your change touches locally; CI runs all of them on Linux and clippy, tests and hashcheck on Windows (no
  macOS runner since w6836).
- **Run one test file as `cargo test --workspace --all-features --locked --test <file> [<name>]`, not `-p <crate> --test <file>`**
  (w5816). The warm build every slot and CI keep is `--workspace --all-features`, where ffu-sim has its
  `fault-injection` feature; `-p` resolves features for the packages it names only (`cargo tree -i ffu-sim -e
  features`: `-p ffu-sim`, `-p ffu-server` and `-p ffu-headless` give ffu-sim only `default`), so it builds a second
  copy of ffu-sim, third-party crates with other features and everything above them, and the next workspace build
  relinks again ("the list of features changed"). On LothDesktop ffu slot4, warm target, `--no-run` (measured,
  2026-11-25): `--workspace --all-features --test peers` compiled nothing in 11 s; `-p ffu-server --test peers`
  compiled 83 units in 147 s and added 119 MB; the workspace form run again after it relinked ffu-server in 35 s.
  LothDesktop's slots held up to 29 copies of ffu_headless and 3-8.6 GB of superseded test binaries each, mostly such
  feature variants (w5796). `--test <file>` with `--workspace` runs every crate's test of that name (`world_cells` is
  in two crates; add `<name>` or accept both). A crate's lib or bin unit tests have no `--test` target: run them from
  the warm build with `tools/run_built_tests.sh <package>` (below), or with `-p` and accept the rebuild.
- **Run `keep_sorted.py` too** (w4039, ffu #724; since w7943 ffu-lint's fast test
  `the_kind_op_and_section_lists_are_in_name_order` runs it in every pull request's gate). Kind, op and section lists sit
  between `// keep-sorted start` and `// keep-sorted end` (w3864). A match arm with an `if` guard inside such a block
  fails it ("a guarded arm goes outside the sorted list", run 43371893957): put the guarded arm above the
  `keep-sorted start` line, where it still matches first. The other five checks passed locally and missed it.
  `--fix` sorts arms but never splits an arm that matches two variants (`Op::A { .. } | Op::B { .. } => ...`):
  split it by hand into one arm per variant, a shared body moved into a small helper fn (w9034, ffu #2912: the
  `Op::Place | Op::PlaceZone` arm in `sector/rate.rs` became two arms calling `wake_placed`).
- `hashcheck` ends with `"golden_match":true`. A change that moves the hash on purpose updates
  `golden/hashcheck.txt` in the same PR and says why; re-pin a crosscheck trace with
  `ffu-headless crosscheck --golden golden/crosscheck --write-golden` only for a change meant to move it.
- **Count crosscheck's rows that are not a match; never trust `| tail` or `$?`** (w2895 M1.54, ffu #716). A run piped
  into `| tail -5` showed only the last scenarios' matches, and `echo $?` printed tail's 0. The `factory-rate` drift
  at tick 64 went unseen until a later run. `crosscheck ... | grep -vc '"golden":"match"'` must print 0; if not, read
  those rows (`::error title=crosscheck drift::` names the tick and the parts).
  - A rate-mode policy change (when a held island dozes, anchors or releases) moves `golden/crosscheck/factory-rate.csv`
    (meta and the held parts) while `tests/rate_mode.rs` stays green. Re-pin it with `--write-golden`, then `git
    checkout --` the other scenarios' files it rewrote (line endings only), and say why in the PR.
  - A new state the rate step can reach must also pass `install_held`'s load checks. M1.54's re-anchor saved
    `since == tick`, which the loader refused with `BadParam`. The reload-every-tick tests (`kept_hashes_equal_a_rebuild_and_a_reload_every_tick...`,
    `tests/heavy.rs`) caught it; `tests/rate_mode.rs` did not. Run the whole workspace with `--no-fail-fast` before you time anything.
- **Before a push, run `cargo test --workspace --all-features --no-fail-fast`.** A plain workspace `cargo test` stops at
  the first crate that fails and never runs the rest. In w3459 (ffu #427), fixing the failures in `ffu-agent` revealed
  another in `ffu-ui`'s `names.rs`, which the first run had not reached.
  Run it in debug, as CI does: under `--release` three ffu-sim tests named `..._is_caught_in_a_debug_build` fail by
  design, since they assert a `debug_assert!` fires (w4105, measured on the m5).
- **`python3` on lothdesktop is the WindowsApps Store stub**, so `./tools/check_sim_rules.sh` stops with "Python was not
  found". Putting `/c/Python313` on PATH does not help, because that folder has no `python3.exe`. The fix is a folder
  (`$TMPDIR/pybin`) whose `python3` is a two-line script, `#!/bin/sh` then `exec /c/Python313/python "$@"`, put first
  on PATH. With it the script printed "sim rules ok" (w3459, measured).
- **A bare `bash` from Python on Windows can be WSL's, and it can hang** (w4987). `subprocess.run(["bash", ...])`
  goes to CreateProcess, which searches Python's folder, the current folder and System32 before PATH, so on BEAST
  (where `C:\Windows\System32\bash.exe` is WSL's launcher) it starts WSL whatever Git Bash's PATH says. ffu's
  `tools/test_postmerge_culprit.py` (lint-13) hung there for 20 to 40 min with no output in three workers' runs
  (w4973, w4974, w4979) and passed in 22 s on lothdesktop, which has no System32 bash; ffu #935 made
  `postmerge_culprit.py` run `shutil.which("bash")`. In tooling Python that shells out, resolve `bash` with
  `shutil.which` (or Git Bash's full path), never the bare name; on Linux and macOS that is the same bash.
- Build a player with `-p ffu-client`, never `--workspace`: `ffu-mcp` turns `agent-api` on and Cargo unifies features
  across one command's packages. `tools/check_compiled_out.sh` (CI) fails a player build that holds the agent API.
- A golden image test that fails after a change: before re-blessing, render with `FFU_FALLBACK_ADAPTER=1
  FFU_CAPTURE_DIR=<dir>` and group the pixels that differ from the golden into blobs. Re-bless (`FFU_BLESS=1`, on the
  adapter the golden was blessed on) only when every blob is a change you meant to make; any other blob means the code
  is wrong (w2895 M2.17b: two 15 px discs on the two crafters, nothing else, so the golden was out of date).
  A golden re-blessed on another adapter moves models your change never touched (w5134, ffu #997):
  `golden/ff1_gallery.png` was blessed on a GPU, and a plain `FFU_BLESS=1` on biscuit's lavapipe also changed the
  robot, the V-ship and the heat exchanger. A clean main build there renders that same drift and still passes
  (`lit_match`'s slack), and the first ui-critic marked the golden BROKEN for it. Capture main and your branch with
  `FFU_CAPTURE_DIR`, diff them column by column, and splice only your change's columns into the old golden.
- **Re-bake one model of a pack and keep the others' bytes with `ffu-bake with OUT.ffpack IN.ffpack IN.gltf...`**
  (w5134, ffu #997). A fresh FF1 export can move an art colour the person wants kept: since w5117 the exporter decodes
  sRGB masks as FF1's GPU does, which moved the Overdriver's grey paint from 121,111,113 to 110,109,109. When the art
  colour must stay, put back the old albedo and surface texels, then check texel 0 of each and that the other models
  are byte-identical.
- **A `.ffpack` conflict is re-baked, never resolved by hand** (w5653, ffu #1164). When main bakes into the same
  pack while your PR waits (w5636 put the Requester Cargo Hold into `art/ff1/buildings.ffpack`), take main's pack,
  `packs.rs` and `art/ff1/README.md`, run `ffu-bake with` again on main's pack with your glTFs, re-apply your edits, and
  re-measure the README's byte count (11,777,520 -> 12,034,312 there, not the 12,027,245 measured before the merge).
- **`ffu-render`'s GPU tests share one device; never create a device per test** (w6184, ffu #1208; Ben, 2026-11-26).
  A device per test set off an NVIDIA Vulkan driver race: `ffu-render --lib` died with 0xc0000005 on loaded Windows
  runners. With the shared device it crashed 0 times in 80 parallel runs (measured, w6184). Do not merge past that crash
  by naming a request: it is fixed.
- A test that opens a GPU device holds its crate's one-device lock (`ffu-render`'s `tests::gpu`, `ffu-client`'s
  `packs::tests::gpu` / `one_gpu_at_a_time`; a new crate with GPU tests adds one). Several devices made at once crash
  Mesa's Vulkan loader: a SIGSEGV with no Rust panic, in 25 of 200 parallel runs of `ffu-client`'s tests on biscuit
  without the lock and 0 of 200 with it (measured, w2895 M2.17b, probe ffu #226).
  The lock goes in each test binary that renders, not each crate: `ffu-ui`'s `tests/bounds.rs` had none and died with
  signal 11 on biscuit once FP.19 lengthened one of its three rendered tests (CI job 130956215311). Its `gpu()` now
  returns the guard with the device; a new rendered test binds both, `let Some((_one, g)) = gpu()` (w2895, ffu #653).
- **The fuzz seeds and fuzz targets are compile-checked** by CI (w3552; since w7943 ffu-lint's slow-linux test
  `the_fuzz_seeds_and_targets_compile` in main's batch, before it the Linux `lint` job's step):
  `cargo check --manifest-path fuzz/seeds/Cargo.toml` and
  `--manifest-path fuzz/Cargo.toml --bins`, on stable 1.94, into `target/fuzz-check`. Only running them needs nightly
  (libfuzzer-sys builds on stable). A struct change that leaves `fuzz/` unbuildable goes red there, not in the nightly
  fuzz job (P0.12c's `slots` did, ffu #434). After changing a struct `fuzz/` sets, run both locally (ffu #441).
  The same step runs `--locked`: a new dependency of a crate `fuzz/` builds (FP.19 gave `ffu-agent` `ffu-ui`) must
  land in `fuzz/Cargo.lock` too, or the gate's step "fuzz/Cargo.lock follows the crates' manifests" goes red (w8686). `cargo metadata --manifest-path fuzz/Cargo.toml` updates it;
  never revert the lock change `tools/fuzz.sh` makes (w2895, ffu #653).
- `ffu-client` has no library target: `cargo test -p ffu-client --lib` fails with "no library targets found", and a
  `grep "test result"` of it prints nothing, which reads as a pass (w2895 FP.22). Its unit tests run with `--bins`.
  One test by name: `cargo test -p ffu-client --bin ffu -- <filter>`; an `FFU_BLESS=1` run with `--lib` blesses
  nothing (w5134).
- Fuzzing needs nightly and cargo-fuzz (`tools/fuzz.sh [seconds] [target ...]`); BEAST and lothdesktop have neither, and there the script stops before fuzzing yet reports "crashes" with no artifacts: check `cargo fuzz --version` first and write "not run" in the PR (w2895). Run new targets on
  FFBox (fuzz.yml runs only there since w4076, runner group `FFBox-ffu`) by dispatching the nightly job on your branch: `gh workflow run fuzz.yml -R Final-Factory/ffu --ref <branch>
  -f seconds=600 -f targets="a b"`. Each target's result is its `stat::number_of_executed_units` line in
  `gh run view <id> --log` (w2895 P0.14c, run 42208794602: four targets in about 45 minutes with the build). A new
  target adds a `[[bin]]` in `fuzz/Cargo.toml`, a name in each of `tools/fuzz.sh`'s target lists, and a check that each of
  fuzz.yml's halves (`FUZZ_SHARD` 1/2 and 2/2, every other target of the list) still ends well inside FFBox's 240-minute
  job watchdog: about 10 min per target there, 13 to 30 for a few (agent_line, replica_file, world), plus a 16 to 21
  min cold build (w4076, run 43584973167). Past it, add a third half rather than raise `timeout-minutes`.
- **A storm of 0xc0000142 on Windows means the run's console closed: the programs never ran, so count none as failed** (w10264).
  Stopping a background Bash task (TaskStop) or its time limit can end the shell and console while the test runner lives on;
  every program it starts after that exits 0xc0000142 (measured on beast: a stopped task's runner went from 4 processes on its console
  to 0 and every later child failed; run 23344 lost 368 of 481 programs in its last minute at 2 workers and 70 of 128 GB). Start
  `ci_local.sh` with `run_in_background` and `timeout: 7200000` (the longest allowed), never stop it while you still want its
  result, and run the lost programs again after such a storm. On a busy beast the whole run took over 2 h and hit that limit
  (w10264): there, run `--why "<reason>" --jobs check` in one background task and the same with `--jobs test` in a second one after it. An ffu checkout with w10264 ends the run by itself, prints `ENVIRONMENT FAULT` and exits 3; that is
  neither a failed test nor a pass (ffu `docs/testing.md`).
- **Test exes missing after a storm ("never executed", os error 2): rerun those packages** (w4284, ffu #817). On lothdesktop a
  full `cargo test --workspace --all-features --no-fail-fast` lost 98 targets to 0xc0000142; `-j 4 -- --test-threads 6`
  ran without them (whether that run's console had closed was not checked), but six targets of untouched crates were then missing, and
  `cargo test -p <those packages>` passed. Say so in the PR evidence.
- **ffu-server's `peers::a_loose_shard_killed_on_a_slow_disk_rewinds_its_clients_and_conserves_cargo` fails under a
  long Windows TMP** (w5187, ffu #981): "crash monitor: specified path is too long" from a worker's
  `V:/ffw/tmp/ffa-<session>` temp folder, not your change. Rerun it alone with a short TMP (`TMP=V:/ffw/tmp/p<N>
  TEMP=V:/ffw/tmp/p<N> cargo test --workspace --all-features --locked --test peers <name>`): it passed, and say so in the PR evidence.
  `tools/test_postmerge_culprit.py` (then the lint job's step, before w7943) fails the same way on BEAST (w5488, ffu #1088): 6 of 11
  errors, `RuntimeError: git ('init', '-q', '--bare', ...)` with an empty stderr, under `F:\ffw\tmp\ffa-<session>`;
  with `TMP=TEMP='F:\ffw\tmp\p<N>'` it passed 11 of 11 (297 s, measured). Run `ci_local.sh` with a short TMP and TEMP.
- **On LothDesktop's WARP (`FFU_FALLBACK_ADAPTER=1`) `combat::tests::the_fight_capture_matches_its_golden_image`
  fails on main's own code** (w5259, ffu #1034): Diff over 1039, max 226, while main's CI passes it on all three
  runners. Before you re-bless a golden for this one, put main's copies of your changed files back (`git show
  origin/main:<file> > <file>`) and rerun it: an identical diff is the adapter, not your change. Say so in the PR evidence.
- **Run the whole workspace in debug, or with `--no-fail-fast`: a release run fails 3 tests on purpose** (w4418, ffu
  #853). `cargo test --release --workspace` fails ffu-sim's `*_is_caught_in_a_debug_build` tests (they need
  `debug_assertions`), and cargo then stops before the later crates, so most of the suite never runs (110 of 178
  targets ran on biscuit). Add `--no-fail-fast` and count those 3 as expected, or run in debug as CI does.

## ci_local's run time, and what only it catches (w9145, lothdesktop, measured)

- Start it with `run_in_background` and `timeout` 7200000: the test job took 23 min and its WARP goldens 37 min more,
  and the default 30 min background limit killed the first run mid-test. A killed run prints no `exit`; rerun the
  unfinished job alone (`--jobs test`).
- A new test that takes a GPU adapter passes a plain `cargo test` and fails the parallel run under `FFU_FORBID_GPU`
  (its rerun alone too) until `tools/ci-runners/test_suites.txt` lists it in `gpu-fast`; then run
  `python3 tools/ci-runners/test_suites.py check` (w9048 and w9145 both hit it; references/ci-runners.md). A failed
  step's whole log is `<run folder>/step-<step>.log`: grep it for `panicked`.
- `ci_local.sh` leaves `git status --short` as it found it (w9992): an output folder git tracks (`warp-captures/`) has its
  rewritten tracked files restored and the untracked files the run added removed afterwards, the run's copies kept in
  `<run folder>/<dir>`; files that were already modified or untracked before the run stay. Before this fix a run left
  ~225 modified `gate-*.png` in the slot, and `git add -A` would have committed them.
