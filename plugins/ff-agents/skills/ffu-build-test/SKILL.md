---
name: ffu-build-test
description: Build, test and land a change in Final Factory Universe (FFU), the Rust engine in the private Final-Factory/ffu repo - the toolchain on FF Factory machines, the checks CI runs (fmt, keep-sorted lint, sim rules, clippy, tests, hashcheck, crosscheck), the snapshot and hash rules a sim change must keep, reading CI on ffu's own runners with gh, and merging your own PR. Use before any work in an ffu checkout; it replaces editor-ops there, since FFU has no Unity editor.
---

# Building and testing FFU

FFU is all Rust (Ben, w2757): no Unity editor, no MCP bridge to pin, nothing to refresh. The checks below are the
whole verification. The repo's own `CLAUDE.md` is binding and longer; this skill is the path through it.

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
- **A second branch takes a second slot** (`ffu-slot take --branch <b>` again with the other branch; two per worker at
  most, each with its own checkout and target; `ffu-slot --help`, w6204). Never two checkouts in one target.
- **Exit 5 is the other exception** (w5870, ff-factory #1315): `ffu-slot take` or `where` refused you because you run
  outside the worker fences. Clone ffu into your own temp folder (`git clone https://github.com/Final-Factory/ffu.git
  "$TMPDIR/ffu"`, `CARGO_TARGET_DIR="$TMPDIR/ffu-target"`, inside ffw) and build there, as the refusal message says. Exit 4
  still means wait for a free slot.
- **A wait loop for a slot tests the exit code, and keeps asking** (w8704, 2026-12-06, lothdesktop). `ffu-slot where`
  and a failed `ffu-slot take` print `false` on stdout, so `[ -n "$(ffu-slot take ...)" ]` or `[ -n "$(ffu-slot where)" ]`
  says "taken" with no slot held (it did twice). Write `ffu-slot take --wait 9 --branch <b> >/dev/null 2>&1; if ffu-slot
  where >/dev/null 2>&1; then ...`. Your place in the line holds only while you ask: during a 15 min `wake_me` check-in
  the freed slot went to the worker behind (ffbcb182). With several waiters, loop `take --wait 9` in one background
  command (`timeout` 7200000) and read the slot with `ffu-slot where` when it ends.
- **Other slots' cargo builds run beside your exclusive bench ticket** (w8704): 3 cargo and 6 to 9 rustc processes were
  sampled during its ffu-sim-only rounds, and one of five equal rounds took 550 s against 295 to 367 s. In a cargo
  timing leg, sample `tasklist` (cargo, rustc, players) every 15 s per round, run an extra round, and report the counts.
  After leg edits in a dev build, a release "no-op" run first rebuilds the edited crates: run it twice.
- **Your slot may be given away while you wait** (w5885): stopped or waiting past 30 min unused, it goes to the next
  worker that needs one. Your work is never lost: your next `take` says `your slot slotN went to another worker ...;
  your work there is on branch rescue/ffu-slot/...` (pushed to origin). Take a slot again and merge that branch, or
  check it out. Release your slot with `ffu-slot release` as soon as your work is pushed and you wait on CI.
- **Commit in your ffu slot before any wait, as a WIP commit** (lothsahn, w7295): before a `wake_me`, a `blocked_on` or the
  end of a turn, `git add -A && git commit -m "WIP: <what>"` in `$FFU_DIR` (amend or squash it later). On biscuit,
  2026-11-30, a sweep freed w7254's slot3 during its 90 min check-in, and the docs it then wrote there uncommitted were
  moved to `rescue/ffu-slot/slot3-dfb35944-20dbcdf2` and the tree reset to origin/main by its own retake. A commit stays on
  your branch whatever happens to the slot.
- **`eval "$(ffu-slot where)"` resets `TMPDIR` to `/tmp` in Git Bash** (w5259): re-export your own temp folder after it
  (`export TMPDIR=/v/ffw/tmp/ffa-<session>`), or stills, logs and scratch land in `/tmp`, which is not yours.
- **Never `cd` into a slot path you remember; take it from `ffu-slot where`** (w2895, 2026-11-25): after a context
  compaction, a planner took `F:/ffw/ffu-sandboxes/slot1/ffu` from its summary while it held slot3, ran `git checkout
  --detach origin/main` there and moved running worker 5d9746da (w5484) off `design/w5484-pd-beam` with its uncommitted
  edits for 20 minutes (restored by `git cherry-pick -n` and a matching `git patch-id`). Start every shell call with
  `eval "$(ffu-slot where)"` and use `$FFU_DIR`; before any checkout or switch, `git branch --show-current` must be the
  branch you took and `git status --short` must hold only your edits. Uncommitted files you did not write mean the wrong
  checkout: stop, put back what you moved (`git reflog`), and touch nothing else.
  Write it `cd "${FFU_DIR:?no ffu slot}" || exit 1` (w5476, w7916): after a wait on another PR the worker's slot had
  been released and retaken, `ffu-slot where` printed nothing, the bare `cd` failed and the call's `git fetch` and
  `git merge origin/main` ran in the game sandbox instead (no harm: `origin/main` does not exist there). Then
  `ffu-slot take --branch <yours>` again. A plain `cd "$FFU_DIR"` is not enough: with `FFU_DIR` empty, `cd ""` succeeds
  and stays where it is; `${FFU_DIR:?…}` makes an empty or unset value an error.
  A `take` output saved to a file (`out=$(ffu-slot take ...) && printf '%s\n' "$out" > slot.env`) is a remembered
  path too (w8372, 2026-12-05): after `ffu-slot release`, a later `take --wait 5` timed out, the `&&` kept the old
  file, and its `cd` plus a `sed -i` ran in slot3, which worker 54f1fc77 then held on w8390 (only line endings moved;
  restored with `git checkout -- <file>` after `git diff` showed no change). Delete the file on release, and use only a
  `take` or `where` that just succeeded. A one-line fix to a branch you already pushed needs no slot: a sparse
  `git clone --filter=blob:none --sparse --branch <yours>` in `$TMPDIR`, commit, push, delete it.
- **Never pipe or redirect the `eval "$(ffu-slot take|where ...)"` line** (w7916, after w7626): `eval "$(ffu-slot take
  --branch <b>)" 2>&1 | tail -2` runs the eval in a pipeline subshell, so `FFU_DIR` and `CARGO_TARGET_DIR` never reach
  your shell. In w7626 the next `cd "$FFU_DIR"` was `cd ""`, which succeeded, and `ff-pr push` ran in the game sandbox:
  it merged origin/master into the empty `sandbox/slot2-w7626` and pushed it. To quiet it, put the redirect inside the
  `$(...)`: `eval "$(ffu-slot take --branch <b> 2>/dev/null)"`, on a line of its own.
  `ff-pr merge` and `ff-pr status` act on the branch checked out where they run (w5656, ffu #1159): resumed after CI,
  w5656 ran `ff-pr merge` in its remembered slot2, by then w5472's `w5472-turrets-shields`, and only a refused
  `gh pr merge` stopped it merging that PR. On resume, run `eval "$(ffu-slot take --branch <yours>)"` first, or read and
  merge by number from `$TMPDIR` (`gh pr view <n> --json headRefOid,mergeable`, `gh run list --commit <head>`).
- **Check the slot is still yours before every commit** (w3962): run `ffu-slot where` and `git branch --show-current`.
  While w3962 waited for a bench ticket, w3965's session held slot3 and switched it to `w3965-churn-local`. `ffu-slot
  where` printed nothing, and w3962's three commits and a main merge landed on w3965's unpushed branch. If the slot is
  gone, take one again (`eval "$(ffu-slot take --wait 9 --branch <your branch>)"`, w5885) and cherry-pick your commits
  onto `git checkout -B <your branch> origin/main` there. Then put the other branch back with `git reset
  --keep <its last own commit>` (from its reflog), but only while its tree is clean.
- **The Edit, Write and Read tools take a remembered slot path too: build file paths from `$FFU_DIR`** (w6256,
  2026-11-26, m5). After a compaction the worker held slot3, but its summary named `.../ffu-sandboxes/slot2/ffu`, and
  an Edit inserted 226 test lines into slot2's `laser.rs`. Slot2 was the checkout of running worker c00f7597 (w6255).
  A test run in slot3 that did not list the new tests caught it. The block was cut out of slot2 by an exact-marker
  script, leaving slot2's diff with only w6255's own files, and was then applied in slot3. Before the first
  Edit/Write of a turn after a compaction or resume, run `ffu-slot where` and take every file path from its
  `FFU_DIR`. A test run that does not list the tests you just wrote means you edited another checkout: stop, and
  undo exactly your lines there.
- **Never save a slot path in a file either: a `$TMPDIR` env script is a remembered path** (w5681, 2026-11-26): a worker
  took slot1 for `w5681-m61c-ffone-export`, wrote its path into a `$TMPDIR` env script, then waited hours on another
  PR (blocked_on). By the resume, slot1 was w5475's on `w5475-m6-14-bug-report`; the script cd'd there and `git merge
  origin/main` made a local merge commit on that branch. `git branch --show-current` caught it and `git reset --keep
  b1ba4f7c` (that branch's pushed head) undid it; nothing was pushed. After ANY wait or resume, get the slot from
  `eval "$(ffu-slot take --branch <your branch>)"` (or `ffu-slot where --branch <b>`), never from a script, a summary
  or a note.
  **Checklist, before any git write in a slot** (merge, commit, rebase, reset, push, `ff-pr`): (1) did this turn start
  after a wait or resume? Then re-run `take --branch <yours>` first; (2) `git branch --show-current` equals your
  branch; (3) `git status --short` holds only your edits. Any "no" means stop and touch nothing.
  **The tool now enforces (1) and (2)** (w6038, ff-factory #1354): `ffu-slot take` points every slot at hooks
  (reference-transaction, pre-push, pre-rebase) that refuse a ref update, push or rebase by a session that does not
  hold the slot, or on a branch other than the one ffu-slot recorded, and `ff-pr push`/`merge` refuse the same; the
  message names the slot, its holder session and the holder's branch. It is live on a machine once its daemon deploys
  #1354, on each slot's next take. It cannot stop `git reset --hard` or `git checkout -- <path>` rewriting files before
  the refused ref move, nor a merge's merged files (run `git merge --abort`), so keep the checklist. A refusal means
  you are in someone else's checkout: leave it, `take --branch <yours>`, and never work around it.
- `rust-toolchain.toml` pins Rust 1.94.0 with clippy and rustfmt; `cargo` picks it up by itself.
- Under worker isolation (`FF_WORKER_ISOLATION` has `home`) `RUSTUP_HOME` is the installer's pinned Rust in the root
  (`<root>\tools\rust\rustup`, or `<root>/daemon/rust-1.94.0/rustup`), which workers can read but not write (w7393). So
  `rustup run nightly`, `rustup target add`, `rustup component add rust-src` or a `+toolchain` fails at once with
  "Access is denied" on Windows, "Permission denied" or "Operation not permitted" on a Mac or Linux (or "could not
  create temp root ...\rustup\tmp"). For an install, `unset RUSTUP_HOME`: rustup then uses your own worker home in the
  root (`<root>\home\workers\<you>\.rustup`, measured on LothDesktop, w7464) and downloads what it needs there.
  Never point it at the person's `~/.rustup` (`$FF_RUSTUP_HOME_BEFORE`) to install: that writes outside the root
  (lothsahn's rule, w5297), and a Low-integrity Windows worker is refused there anyway.
- When `cargo` is not on PATH, look for the machine's shared toolchain before installing one. On lothdesktop it is
  under `V:/ffw/tools` (measured, w2895):

  ```sh
  export RUSTUP_HOME=V:/ffw/tools/rustup CARGO_HOME=V:/ffw/tools/cargo
  export PATH=/v/ffw/tools/cargo/bin:/v/ffw/tools/cmake-4.4.5-windows-x86_64/bin:$PATH
  # CARGO_TARGET_DIR is your slot's (ffu-slot where); no slot free: wait for one (above), never "$TMPDIR/ffu-target"
  ```

  `ffu-client` (the `ffu` binary) builds SDL3 from source and needs cmake on PATH: without it the build stops with
  "build script failed". A cold release build of `ffu-client` took 1 min 40 s there, `ffu-headless` 31 s (measured).
  On BEAST `cargo` is on PATH (`~/.cargo/bin`) and cmake is Visual Studio's:
  `export PATH="/c/Program Files/Microsoft Visual Studio/2022/Community/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin:$PATH"`
  (measured, w2895 M2.17b).
  **SDL3 under Visual Studio 2026's MSBuild can crash in its file tracker**: `error MSB4018: The "GetOutOfDateItems"
  task failed unexpectedly ... System.IndexOutOfRangeException ... FileTracker.FileIsUnderNormalizedPath` (or the
  "CL" task), on `SDL3_test.vcxproj` and `SDL_uclibc.vcxproj`, then "build script failed" for `sdl3-sys`. Build with
  `TrackFileAccess=false cargo build ...` after deleting that crate's CMake folder
  (`cmd //c "rd /s /q <target>\\release\\build\\sdl3-sys-<hash>\\out\\build"`, the hash from the error line): with
  the old `.tlog` files left in place the flag alone still failed, and a clean folder without the flag failed too
  (lothdesktop slot3, 2026-12-02, w7697; w7663 and w7694 hit it the same day). Pointing TMP/TEMP elsewhere did not help.
  On biscuit (Linux) a worker shell has neither `cargo` nor `python` on PATH: `export PATH=$HOME/.cargo/bin:$PATH`
  and call `python3` (the bench queue script too). A backgrounded `nohup cargo build` or
  `nohup python ...` then dies with exit 127 and leaves an empty log: w3432 lost 10 min believing a bench ticket was
  queued. Check the first lines of a background job's log within seconds of starting it.
- A wait loop `until ! pgrep -f "<pattern>"` matches its own shell's command line and never ends (w3432); bracket a
  letter (`pgrep -f "[e]cho-biscuit"`) or wait on a pid file.
- **Time only after `time now`** (w3962, w5170): `bench_queue.py timed` first prints `tNNN: at the head of the queue
  (exclusive)` (before w5179: `tNNN: granted (exclusive)`). It may then wait up to 20 min for CI jobs on the machine
  ("2 CI job(s) run here"), and only `granted <ticket>: time now` starts your turn. A loop on `grep granted` began
  timing beside two CI jobs on a branch older than w5179. Wait with `until grep -qiE "^granted .*time now|refused" "$log"`.
  The 30-minute turn counts from the head-of-queue line, not from `time now`: the CI wait is inside it, and the
  "held until" time printed with `time now` is too late (w4061, t00007073 on beast: granted about 11:32Z, 606 s of CI
  drain, `time now` said "held until 12:12Z", revoked at 12:02:14Z with a worker waiting, so the third of three
  back-to-back runs, planned to end at 12:07Z, lost its timing after 12:02). Plan every leg to end 30 min after the
  head-of-queue line (CI wait included).
  End that wait when the ticket holder exits too, and count a log without `time now` as refused (w4051, ffu #756): on
  BEAST the queue turned the ticket away with a note to call `mcp__machine__timed_place` first (w1969), a note without
  the word "refused", and the loop waited 14 min on an exited holder. Use `until grep -qiE "time now|refused" "$log" ||
  ! ps -p $TPID > /dev/null`, and on a big computer call `timed_place` before the script takes its ticket.
  Start the holder (`bench_queue.py timed`) in the background with `timeout` 7200000 (w8705, biscuit, 2026-12-06): its
  task clock runs through the CI drain too. A holder given 40 min waited 19 min for CI and was stopped 21 min into its
  30 min turn; the ticket freed with no message, and the next rounds ran beside 16 other rustc (`cargo build -p ffu-sim
  --release` 197.6 s against 44.2 s, a `-Ztime-passes` dev build 89.8 s against 42.5 s). Print `bench_queue.py status`
  and `pgrep -c -x rustc` before every round, so a round without the ticket shows in its own row.
- **Reading `cargo --timings`, and sccache on a slot** (w8705, cargo 1.94): the HTML's `UNIT_DATA` has no `rmeta_time`
  (fields: i, name, version, mode, target, features, start, duration, unblocked_units, unblocked_rmeta_units,
  sections); take a unit's rmeta-ready time as the earliest start among its `unblocked_rmeta_units`. A slot on biscuit
  sets `RUSTC_WRAPPER` to sccache 0.20.1 and `CARGO_INCREMENTAL=0` (the note below that sccache is not used was BEAST,
  w3764), so a timed edit needs text never built before: one counter across all legs, or sccache answers a repeat from
  its cache. `-Ztime-passes` output comes through sccache unchanged.
- **A big new building kind breaks ffu-ui and ffu-client tests that size sectors for every kind** (w5695, ffu #1177).
  Adding the 21 by 43 Dark Star Gate failed six tests outside ffu-sim, found only by `ci_local.sh`:
  - ffu-client `place.rs`, the pick test, which places every tool in a 128 by 160 grid. The gate covered the Dyson
    Segment's spot, so it was sorted last and the sector grown to 180.
  - ffu-client `place.rs`, the click, keyboard and gamepad place test. The 96 by 44 factory has no room for the gate,
    so the test skips it.
  - ffu-ui `tests/names.rs`, which needs the kind's Japanese name in its list.
  - ffu-ui `tests/gate.rs`, which needs some sector holding every kind. The gate was added to `dyson_sky`.
  - ffu-ui `tests/released_stations.rs`, which fails on a kind still named in `docs/delta-ledger.md`, and on a sector
    too small for the kind (`OffGrid`).
  - lint-12, the match arms' name order (fixed with `tools/keep_sorted.py --fix <files>`).

  - ffu-agent `src/tests.rs`, `schema_names_what_set_accepts` (every kind's name) and
    `ui_tree_returns_the_build_menu_as_data` (every menu tile): w6245 (ffu #1239, the Dyson power links) failed both.

  Right after you add a `Kind`, run `cargo test -p ffu-ui -p ffu-client -p ffu-agent` and `tools/keep_sorted.py --fix`
  on the new arms.
- **A new hash part kept out of the hash while empty still moves the combat fixtures' pins** (w4264, ffu #810). A part
  is added only when it has content, but the `golden_snapshot.rs` v3, v5 and v8 fixtures fight for 64 ticks and fill
  it, so their pinned hashes failed, while the crate's own tests and hashcheck stayed green. Run the whole workspace
  suite before you push. Then prove the part is the only cause: switch it off (`if false && ...`), run
  `cargo test --workspace --all-features --locked --test golden_snapshot` against the old pins, and look for a pass. Then re-pin with a "wNNN
  moved it from ..." comment. ffu-sim's clippy denies `indexing_slicing`: a `windows(2).all(|w| w[0] <= w[1])` fails
  it, so use `is_sorted_by_key`.
- **A new hash part moves crosscheck goldens too: read every drift line, then re-pin with a cause proof** (w5489, ffu
  #1087). The cells' new near-chunk part moved three `golden_world_cells.rs` pins and also four crosscheck traces
  (`world-cells`, `world-refine`, `fleet-cells`, `fleet-casts`), all first differing at tick 8. A `head` of the
  crosscheck log showed only two of them, so the first re-pin missed the fleet pair. Read every line of
  `grep drift <log>`. Then switch the part off (`if true || ...`): all rows must match the old goldens. Re-write the
  drifting traces with `crosscheck --scenario a,b --threads 1 --golden golden/crosscheck --write-golden`, rerun
  `--threads 1,4,16` until it shows N of N matches, and put the proof in the PR evidence.
- **A new snapshot section takes `tag: hashed("<its name>")`, never a number; a passive is `ff1power::passive("<name>")`,
  never an index** (w5923, ffu PR `w5923-stable-numbers`). Hand-picked numbers clashed between parallel rows with no
  text conflict: #1136 (Incinerator) went green, then moved its tech-table section from 74 to 78 and its passive from 23
  to 27 because #1097, #1105 and #1114 took them first; w5656 (#1159) took 76 that #1155 held; w5489 moved from 62 to
  64. Now:
  - `tools/row_numbers.py next section "<name>" --prs` prints the line (`--skippable` for state no tick reads, from
    0xc000). The build fails on two sections with one tag (rename yours a little), a hashed tag that is not its own
    name's, or 0xffff. The numbered tags 1 to 78 and 0x8000 stay as they are: old snapshots carry them. A hashed section
    is read after every numbered one, so it may rely on their state, never on another hashed section's.
  - `PASSIVES` is append-only (its index is saved). The build fails on a duplicate or unknown name, and CI's
    `row_numbers.py check --base origin/main --prs` fails an insert, a reorder, or a hand-written index in
    ff1import.rs, build_menu.rs or storage.rs. Two rows that each append one conflict only at the list's end: keep
    main's entries first.
  - A list rows add to is `&[T]`, never `[T; N]`: its length line conflicts on every addition (packs.rs `UNBAKED`).
  - Kinds and op tags are still numbered: `row_numbers.py next kind --prs` / `next op --prs`, and open a draft PR as
    soon as you take one.
- **A note that rides an existing message kind is seen by every test that filters on that kind** (w5489). The cells'
  `NEAR_CHUNK` note was sent as a `Damage` message marked `back`. `world_cells_cadence.rs` counted it as a cell step
  and failed, because the notes come every 8th tick and broke its every-3rd-tick cadence. Before you reuse a kind,
  run `grep -rn "kind == MsgKind::<Kind>" crates/*/tests crates/*/src`, and filter the note out (or give it its own
  kind) in the same PR.
- **A change to a sim rate or per-tick constant: check every main merge, saved per-tick fields and the planted-rule
  scripts** (w4405, ffu #861, the sector moved from 16 to 20 UPS). Three things went wrong:
  - While the PR was open, three of main's merges added new hard-coded 16s: w4400's bot step, w4302's landing linger,
    and w4376's `GRACE_TICKS = 48` with repair tests that expected 0.3 a pass. Before each push, grep the diff of every
    `origin/main` merge for `16`, `1<<28`, `/16` and per-tick constants.
  - A per-tick value saved in a snapshot (a yard site's bot `step`) loads at the rate it was saved at. Re-sync it in
    `decode_with` (`sync_bot_step`), and test that a 16-UPS step loads at the sector's rate.
  - `tools/sim_switch.sh` (check-release, M2.9b) and `tools/measure_edit_loop.sh` find the rule they plant by the exact
    line `pub const MINER_PERIOD: u16 = ...;`. Changing that line fails `check-release` with "no longer has ...; plant
    another sim change here". That job runs only in CI, after the local checks are green. Move both scripts' anchors in
    the same PR.
- **A measured count in a test goes stale when another PR's rule lands beside it: rerun the scenario after main moves**
  (w5510, ffu #1099). #1087 (M6.3d, spawners fall asleep with no friendly chunk near) and #1089 (w5490, the FF1 world
  with its cells on, `world_ff1` expecting 24 spawns, measured with every camp awake) were each green alone and merged
  together. Main then went red on `world_ff1` (0 spawns) and on the `world-ff1` crosscheck from tick 7, and every open
  PR that merged main in (#1096's `hashcheck (ffu-linux)`) inherited the red. Before you merge on an old green, merge
  `origin/main` in when it touched the rules your scenario reads, and rerun its test and crosscheck row. When main is
  red on a measured count, probe the state the rule reads per tick (here: 0 asleep before tick 7, 907 of 921 after),
  decide from FF1's code whether the count or the sim is wrong, and fix that one.
- **A push that starts no CI run may be a PR with an empty diff: another PR already landed its code** (w5618, ffu
  #1137). Follow-up #1142 (w5685) had merged w5618's branch and reached main first. #1137 then changed 0 files, so
  ci.yml's `paths-ignore: ['docs/**']` left nothing to run. No run ever started at 454533e or ddb7b33, merge-on-green
  waited for a run that never came, and two workers re-merged main and re-ran the whole local suite (about 40 min)
  for nothing. When a push gets no run, check `gh pr view <n> --json changedFiles` and `git diff --name-only
  origin/main...HEAD` first. If they are empty, land only what is left (here, the row note) and run `ff-pr merge`:
  with no workflow left to run it merges on the head check.
- **A storm of 0xc0000142 or missing test exes on Windows is load, not your change: rerun narrower before you count
  it** (w4284, ffu #817). On lothdesktop a full `cargo test --workspace --all-features --no-fail-fast` at default
  parallelism failed 98 test targets with STATUS_DLL_INIT_FAILED (0xc0000142), none of them real. `-j 4 --
  --test-threads 6` cleared it, but six targets of untouched crates (ffu-crash, ffu-platform, ffu-render, ffu-testdir)
  were then "never executed" (os error 2, the exe missing); `cargo test -p <those packages>` passed. Run the workspace
  at `-j 4 -- --test-threads 6` there, rerun any missing or DLL-init target per package, and say so in the PR evidence.
- **ffu-server's `peers::a_loose_shard_killed_on_a_slow_disk_rewinds_its_clients_and_conserves_cargo` fails under a
  long Windows TMP** (w5187, ffu #981): "crash monitor: specified path is too long" from a worker's
  `V:/ffw/tmp/ffa-<session>` temp folder, not your change. Rerun it alone with a short TMP (`TMP=V:/ffw/tmp/p<N>
  TEMP=V:/ffw/tmp/p<N> cargo test --workspace --all-features --locked --test peers <name>`): it passed, and say so in the PR evidence.
  `tools/test_postmerge_culprit.py` (then the lint job's step, before w7943) fails the same way on BEAST (w5488, ffu #1088): 6 of 11
  errors, `RuntimeError: git ('init', '-q', '--bare', ...)` with an empty stderr, under `F:\ffw\tmp\ffa-<session>`;
  with `TMP=TEMP='F:\ffw\tmp\p<N>'` it passed 11 of 11 (297 s, measured). Run `ci_local.sh` with a short TMP and TEMP.
- **Main can stop compiling with no conflict anywhere: look for its open fix PR and wait on it** (w5488, ffu #1088).
  #1109 (w5585) added `Weapon::GuardianCannon` and #1145 (w5661) added a sound `match` on `Weapon` without it. Each was
  green alone, and together they broke `ffu-client` (E0004), so every PR that merged main failed clippy and tests
  outside its own files. When a local check fails in a crate your diff does not touch, build `origin/main` alone. If it
  fails there, find the fix (`gh pr list -R Final-Factory/ffu --search "<symbol>"`), apply its diff locally to check
  your own work (uncommitted, then `git checkout --` it), and `blocked_on` that PR instead of pushing a red merge.
- **ffu-agent's discover schema is one `json!` call: two rows that each add an op can push it past the macro
  recursion limit with no text conflict** (w6705, ffu #1285). M6.12f added `portal_pickup` and `portal_place`, and
  M6.12b added `oracle` to the same op enum. Each row was green alone. After main was merged in, ffu-agent stopped
  compiling with `error: recursion limit reached while expanding $crate::json_internal!` at `lib.rs`'s schema, which
  failed lint, check, check-oracle and check-release. The fix is `#![recursion_limit = "256"]` at the top of
  `crates/ffu-agent/src/lib.rs`. After a main merge that brings in new agent ops, build ffu-agent before you push.
- **A `Decode(BadValue { what: "snapshot section", value: N })` from a fixture: turn N back into its section name**
  (w6705, ffu #1254 and #1302). A hashed tag is `0x4000 | fold14(fnv1a32(name))`, where
  `fold14(h) = (h ^ (h >> 16)) & 0x3fff`. List every `hashed("...")` name at the fixture's commit and at HEAD
  (`git grep -h -o 'hashed("[^"]*")' <rev> -- crates/ffu-sim/src`), and see which one hashes to N. That names the
  section a revert removed. Here, 19076 (0x4a84) was "turret power", which #1254 removed, so
  `station_doze_barges`'s fixture stopped decoding. Then check main's own CI: when it is red the same way, wait on
  the fix request (`blocked_on`) instead of re-pinning in your PR.
- **On LothDesktop's WARP (`FFU_FALLBACK_ADAPTER=1`) `combat::tests::the_fight_capture_matches_its_golden_image`
  fails on main's own code** (w5259, ffu #1034): Diff over 1039, max 226, while main's CI passes it on all three
  runners. Before you re-bless a golden for this one, put main's copies of your changed files back (`git show
  origin/main:<file> > <file>`) and rerun it: an identical diff is the adapter, not your change. Say so in the PR evidence.
- **Run the whole workspace in debug, or with `--no-fail-fast`: a release run fails 3 tests on purpose** (w4418, ffu
  #853). `cargo test --release --workspace` fails ffu-sim's `*_is_caught_in_a_debug_build` tests (they need
  `debug_assertions`), and cargo then stops before the later crates, so most of the suite never runs (110 of 178
  targets ran on biscuit). Add `--no-fail-fast` and count those 3 as expected, or run in debug as CI does.
- **Check an incremental sync against the whole one across the whole workspace suite** (w4051, ffu #756). A partial
  sync of the crafters' power needs passed every ffu-sim test, then failed 21 bot and oracle tests (`mix_ff1`,
  `ff1_import`) on its debug assert against the whole sync. `Op::CrafterProgress` raised an Assembler's need without
  telling its grid, and only the next whole sync had carried it there. Keep a `#[cfg(debug_assertions)]` compare with
  the whole path and run `cargo test --workspace --all-features --no-fail-fast` before claiming the two are equal.
- **Plant the removal of each dirty mark of an incremental hash and see a test fail; time it on a world that fills
  it** (w5674, ffu cells hash). The debug compare against the whole hash caught a missing mark on the combats
  (`Slot::change`) in 4 ffu-sim tests. A missing mark on `Targets::of_station_mut`, where a flying station moves its
  targets, failed no test until a new test flew a station that had a target. A harness that called
  `World::step_units` without `World::route` timed cells with 0 targets and 0 combats, so the hash looked free. Import
  the FF1 raid world (`ffu-headless ff1 import tools/world/ff1-trailer-staging-0.50.0.54.zip --world --out
  start.world`, about 53 cells and 5,400 targets) and call `route` every tick. A `#[cfg(test)]` read method on the new
  wrapper broke the build when main merged code that called it (w5649), so leave read methods un-gated.
- **Stopping a background task leaves its children running: `ff-leftovers list` before the next bench ticket** (w3963,
  ffu #655). A bench wrapper stopped with TaskStop left its `tools/bench/p4.sh` loop going. That loop timed beside the
  next ticketed leg and appended to the same `runs.jsonl` and log. It was still running after that ticket was released.
  The report then showed spreads up to 128 points and a half-finished variant set, so the whole leg was rerun. After
  any stop, run `ff-leftovers list` and `ff-leftovers end` until it prints nothing. Give each leg a fresh output
  folder, since `p4.sh time` appends to `runs.jsonl`. On Windows `ff-leftovers` finds such a loop by the temp folder
  its command line names and by its Git Bash parents since ff-factory #942 (w4000; w3980 had to count by command line).
- **A bare `wait` in a timed script also waits on the ticket holder** (w4015). The script started `bench_queue.py
  timed ... &` itself, so its `wait` after an affinity check waited for the holder to exit. The script hung after its
  first leg for about 10 min of ticket t00006942. Stopping the task then released the ticket while its next legs ran
  unticketed. Wait on named pids (`aff & P=$!; leg ...; wait $P`), and before each leg check the holder still runs
  (`ps -p $TPID > /dev/null || exit 4`). The rerun under t00006945 did 12 runs in 80 s.
- **A queued ticket can outlive the background task that waits for it: start a long-queued A/B detached** (w4837, ffu
  #898). The queue serves strict priority (`Documentation/Bench-Lock.md`, w4620), so on lothdesktop two
  normal-priority tickets (t00008631, t00008640) waited about 3 h 20 min behind another sandbox's high-priority editor
  tickets. Both background tasks running `bench_queue.py timed` were killed at Claude Code's task limit while still
  queued, so the wait was lost both times. When `bench_queue.py status` shows a queue, start the script
  detached instead. On Windows, use PowerShell `Start-Process` of Git Bash's `bash.exe` on a wrapper that redirects its
  own output (`setsid` is not in Git Bash, and PowerShell commands must use `V:/ffw/...` paths, not `/v/ffw`). Then
  `wake_me`. Once the log says `granted`, keep a background task watching for the script's last marker line: a held
  ticket with no turn or task of yours running is revoked (w3715 warns first).
  **Name Git Bash by its full path, and keep python out of the detached script** (w5218, ffu #1052). In PowerShell,
  `Get-Command bash.exe` finds WSL's `...\WindowsApps\bash.exe`, which runs nothing on a `V:/` path and exits
  silently. Use `Start-Process -FilePath "C:\Program Files\Git\usr\bin\bash.exe" -ArgumentList "-l","V:/.../wrap.sh"`.
  Even under `-l`, `python` in that detached shell was the Microsoft Store alias ("Python was not found"), so
  `world_bench.sh report` failed after the legs (the per-run JSON lines in its stdout were still enough). Run report
  steps afterwards from your own shell, or call python by its full path. To move an already queued script into a
  detached one, stop its task first (TaskStop, then `ff-leftovers list`), which drops its ticket, and take a new one.
  On lothdesktop the new ticket (t00009964) still reached `time now` 50 min later.
- **Fit each lock's legs into its 30-minute turn, CI wait included** (w3980, ffu #668). Once a worker waits behind you,
  the wait for CI jobs (up to 20 min) counts in your turn, and the queue then lets timing start beside the CI jobs.
  w3980 planned 6 trailer runs (about 4.5 min each) and 6 FF1 tiled 5x8 runs (2 ticks, about 150 s each) for one lock.
  The trailer runs used it all up. A second lock lost 15 min to CI and timed 4 tiled runs beside it, and T=16 needed a
  third. Time one run of each leg first, put in each lock what fits with a margin, the legs you need most first, and
  stop the rest before the warning's end time. Record which ticket timed beside CI, and do not claim its whole-tick
  difference.
- **Judge a cost cut by the whole tick, not only the stub share** (w3963). M1.6c kept each building's hash and copied
  and compared every whole building each tick to find what changed. The hash share fell from 25.8 % to 5.4 %, but the
  tick only went from 2670 to 2634 us (MEASURED, 250k, 1 thread): the compare cost what the hashes saved. With
  `update_local` returning whether it changed anything, the tick fell 16 % (2594 to 2168 us) at 1 thread and 21 %
  (2517 to 1987 us) at 2 (ticket t00006861). Report the main-variant tick before and after beside every share.
- **Split a sub-100 µs step into parts by doing each part twice, not with in-loop timers** (w4036, ffu #727). In
  rate mode's 250k step, `Instant` and rdtsc probes around each phase raised `step_held` from about 61 to 84+ µs, so
  their split was the probes' cost. Build one variant per suspect that runs that part a second time under
  `core::hint::black_box`, and A/B each variant against the plain build, untimed, over 3 rounds. The added time is
  that part's price: the held map lookup was 6.4 µs, `transfer_from` 4.5 µs and the anchor compare 4.7 µs. Those
  prices picked the cuts. Then confirm the whole-tick change under a ticket.
- **Quote a rate-mode share only with its start seed, redoze and affinity, and compare shares only like for like**
  (w4037, report r200). M1.7c's 3.2 % used `factory:N:7`, the default redoze 256 and `/affinity 4`; M1.54's 6.8 % used
  `factory:N:1`, `--redoze 1024` and `/affinity 14`. On one binary (561e0f3e, 20k churn 42) that setup alone moved
  the share from 5.3 % to 6.8 % (MEASURED, ticket t00007015). The rest was M1.6c: the rate tick rose 34 % while the
  full sim fell 26 %, so the share doubled with no regression on main. Before you bisect a share, read both
  bench scripts' legs (from the workers' transcripts), rerun each side's setup on each endpoint, and give the rate
  and full us beside the share.
- **Subtract the marks probe's own cost before you call a rest "unsplit"** (w4073, ffu #754). An in-loop marks build
  pays about 0.021 µs a mark on BEAST (MEASURED: doubling every mark added 0.014-0.028 µs a mark). M1.54e's rest of
  2.48 µs, with 0.67 µs "unsplit", came from its marks build's 6.46 µs tick against 5.23 µs plain; 25 small segments
  held only about 0.07 µs of real work, and the real rest was about 1.75 µs at 20k (derived two ways). Time the marks
  build and the plain build in one ticket, and quote a part's share of the plain tick, never of the marks tick.
- **A rate-mode cut can slow the full sim: time the full tick in every rate-mode A/B** (w4073, ffu #754). An
  awake-buildings list for phase_merge and phase_local cut the 20k rate tick 5.28 -> 5.00 µs, but the full tick rose
  168.38 -> 183.78 µs at 20k and 2,722 -> 2,889 µs at 250k (MEASURED, median of 3, BEAST /affinity 14), in scan code
  the change did not touch, and moving its code into `#[inline(never)]` functions did not help. The share fell only
  through the bigger denominator, so quote a share against main's full tick, and keep such a change a probe.
  **The cause was lost inlining, not layout** (w4094, ffu #774). The new paths gave `update_local` and
  `transfer_from` a second caller, so LLVM stopped inlining them into the full scans. `#[inline(always)]` on both put
  the full tick back in main's spread (167.73 against 166.77 µs at 20k, t00007150) and kept the rate cut (5.00 -> 4.67
  µs). None of `codegen-units=1`, boxing the fields, `-align-loops=64` or const-generic copies of the phases helped
  (each 182-187 µs against main's 166-174). The probe that found it kept the field and removed only the new calls:
  the loss went with the calls. Then force-inline the helpers that both paths now call, and time main with the same
  attributes too (166.31 µs: no change).
- **Pin a run on Windows through a one-line `.cmd` file** (w3962, ffu `tools/bench/p4.sh`). With `MSYS_NO_PATHCONV=1`,
  `cmd //c "start "" /wait /b /affinity 4 ..."` keeps `//c`. cmd then opens an interactive shell, runs nothing and
  exits 0, so the log holds only cmd's banner. Instead, `printf 'start "" /wait /b /affinity %s "%s" %s\r\n' ... >
  run.cmd`, then `cmd //c "$(cygpath -w run.cmd)"`; the child's stdout comes through. **Give that path absolute**
  (`cygpath -w "$PWD/run.cmd"`, w4003): on BEAST cmd does not look in the current folder, so a relative `run.cmd`
  ran another `run.cmd` found on PATH (a PowerShell `Start-Process` under `C:\Users\corey\...`) and none of the legs.
  Smoke one short leg and check its output files exist before taking a bench ticket.
- **Time the binary you just built, from `target/release/deps/`** (w4003): after an ffu-sim edit, `cargo build --release
  -p ffu-headless` rebuilt `deps/ffu_headless.exe` (09:12), while `target/release/ffu-headless.exe` stayed the
  17:47 build of the day before (a different size). A hashcheck and crosscheck run on it passed against the old code.
  Run or copy `$CARGO_TARGET_DIR/release/deps/ffu_headless.exe`, and check that the binary knows your change (a new JSON
  field such as `hash_every`, or a changed hash) before you count a check. On macOS and Linux there is no plain
  `deps/ffu_headless`, only `deps/ffu_headless-<hash>` (w4988: a brief's `release/deps/ffu_headless` failed on the m3
  and biscuit): run `$CARGO_TARGET_DIR/release/ffu-headless` once its mtime is newer than the build, or the newest
  `ls -t "$CARGO_TARGET_DIR"/release/deps/ffu_headless-* | grep -v '\.d$' | head -1`.
- **Never build a second ffu worktree into your slot's `CARGO_TARGET_DIR`** (w5492, ffu #1092). A release build of an
  `origin/main` worktree in `$TMPDIR`, made to compare a crosscheck, used the slot's target. Path crates share artifact
  names, so the slot's next build linked main's newer `ffu-sim` as fresh: `ffu-headless` failed with "no variant named
  `TowerFleet`", and a `crosscheck --write-golden` in between ran main's binary over the branch's golden files. Give a
  comparison worktree its own `CARGO_TARGET_DIR="$TMPDIR/<name>-target"`; if it already happened, run `cargo clean
  --release -p ffu-sim -p ffu-oracle -p ffu-headless -p ffu-agent` before you trust the slot's build again.
  The same stale reuse hit w5587 (ffu #1120), whose work moved between two slots' checkouts on one machine: the
  build kept linking old code for files the branch had changed until those files were touched (a newer mtime). After
  you move a branch into another checkout that shares a target, `touch` the files your branch changes (or `cargo clean
  -p` their crates) before you trust a test run.
  To find which part of a world scenario drifted, a throwaway test printing `Sector::section_hashes()` each tick on
  both builds named it in one run (w5492: only `towers` differed through tick 34).
- **Timing builds** (w3764): a build time is shared work, `bench_queue.py run --what "<what>" -- <cmd>`; `timed` refuses a
  name with "build" in it, and a loop `until grep -q '^granted .*time now'` on its log then waits forever (w3764 lost 10 min). Stop a
  wait loop on `refused` too. Git Bash on Windows has no `bc`: subtract times with `awk "BEGIN{print $t1 - $t0}"`
  (w3764's first run printed 0.0 for every leg).
  `timed` refuses "test" in the name too (exit 78, w4001): call a leg "<what> timing leg" or "A/B timing".
- **Time a RED test before you write that it "would time out"** (w4001, ffu #693). The many-open-sites `step_sites`
  test was meant to hang on the quadratic path; at 20k sites the old code passed it in 1.8 s (release). Size it until
  the old path is plainly slow in a debug build, as CI runs it: 60k sites took 82.1 s on main against 0.31 s fixed
  (ticket t00006933), and the test comment says exactly that.
- **Find a tick's slow part with `ffu-headless parts --start <snap> --ticks N`** (w4001): it prints each tick's time
  per step (step_sites, step_power, ...) and the slowest ticks' top three. A tiled or scaled start (5x8) shows the
  per-change full rebuilds the plain start hides: there each finished site's full power regrid cost ~390 ms.
  Report a part's median tick beside its slow-tick value (w4023): w4002 wrote step_comets "62-66 ms on every slow
  tick", and the next request was briefed as "62-66 ms every tick". Its median was 2.3 ms; the 62-69 ms came only on
  the ticks a cached list was made again (after a load or a placement). Say which ticks pay a cost and why.
- **A phase that runs only on a change never shows in a quiet run: time it with a remove and a re-place** (w4026, ffu
  #711). `rebuild_connectors` runs only on the tick a building comes or goes, and a 60-tick `parts` run of the tiled
  5x8 start had none. ffu's `crates/ffu-headless/tests/rebuild_timing.rs` (ignored) steps a snapshot
  (`FFU_REBUILD_SNAP`, a Windows path) to tick 20, then removes and re-places the middle Connector
  `FFU_REBUILD_REPS` times, timing each tick and printing the hash after. Build it twice (main's and your file) and run
  the test exes pinned under one ticket: a rebuild took 4.0 s on main and 1.1 s fixed, against 0.37 s quiet
  (t00006992). The same hash after on both sides is the state check.
- **Fix a probe's anchor before you take the ticket, and give `FFU_PROBE_OUT` a Windows path** (w2895 M1.46). The
  first locked `step_probe.py` run of M1.46 timed nothing, because its anchor no longer matched `step_marked` (w4025
  fixed it, ffu #708). A Git Bash path in `FFU_PROBE_OUT` is not opened by the Windows exe: pass
  `"$(cygpath -w "$OUT/probe.csv")"`. Smoke one untimed leg and check its CSV exists first.
- **Write a bench script with the Write tool, not a heredoc** (w4026). The w3731 hook refuses any Bash command whose
  text holds `bench_queue.py timed ... &`, including a heredoc that only writes the script to a file. Write it with
  the Write tool, then run `bash "$TMPDIR/rb.sh" <out>` with `run_in_background`.
- **A wait loop on "no `cargo.exe` left" (`tasklist`) on a shared Windows machine never ends either** (w3687): other
  workers' cargo and clippy runs match it. Wait on your own job's output (a marker line your script prints last, or
  the background task's notice), never on a process name.
- **An end-to-end test against a `--paced` server finishes the pacing before its first assert** (w3687, ffu #494). A
  follower thread blocked on the paced shard keeps a `std::thread::scope` open, so a failing assert before
  `server.pace(n)` waits on that thread: the RED run of `a_malformed_op_is_dropped_and_counted_and_every_client_follows_on`
  took 722 s to fail. Receive what you need with `recv_timeout`, call `pace`, join the followers, then assert: RED then
  failed in 2.18 s (measured, lothdesktop).
- **A compile error in a C dependency's own code on one runner is a stale build-script `out/`, not your change** (w5140,
  ffu #962). check-release on ffu-biscuit-3 failed in sdl3-src's `SDL_waylanddatamanager.c` ("static declaration of
  'sigtimedwait'"): the job before, a cancelled check-release, ran `keep_target.sh end` while its build still ran (cargo
  and cmake outlive a cancel until the orphan clean-up), its `rm -rf target/release` made the live SDL configure fail a
  probe, cmake cached `HAVE_SIGTIMEDWAIT` FALSE, and cmake-rs reused that cache. Read the configure log for probes it
  never printed (they came from a cache), and the job before on the same runner (`gh api .../runs/<id>/jobs` per run,
  by `runner_name`). Since #962 `drop_unfinished_runs.sh` removes a build-script dir whose `output` is missing or older
  than `invoked.timestamp`, and `end` removes nothing while a build runs in `target/`.
- **A served-shard test that moves something by wall time and then counts ticks fails on a loaded runner** (w3755,
  ffu #530). A loaded CI runner (biscuit, swap 100 % full) runs the shard under 16 ticks a second, so a ship flight
  paced by `Instant` crossed in 26 ticks of both stations' logs where the test asked for 32 (run 42550917935). Pace a
  move by the ticks the follower saw (advance per followed tick), and prove it by running the test with the shard's
  `tps` set low: it passed at 6.
  - **A functional test never asserts that a network join beat the clock** (w3753, ffu #533). near.rs's flight test
    asserted that no station reached the screen before its Welcome. On a Linux runner whose CPU lavapipe's renderer
    tests share, one join took 3,120 ms against a p50 of 16 ms. The near-set's lead adapts to the slowest join seen so
    far (`lead_tiles` 187.2 = 30 x 3.12 x 2, read from the failure's JSON), so it could not foresee that first slow
    join (run 42551634569). Assert the logic instead (the load was asked for in time: `entered_unrequested`), report
    the latency as a measure, and check it in a timed flight. A CPU hog of 48 busy loops raised the max join from tens
    of ms to 1.8-2.6 s locally (measured, lothdesktop): use one to see a test's timing dependence before CI does.
  - **The stall-free clock (`stall::awake()`) sees only the test process's own stalls, not a child's** (w3798, ffu
    #550). follow.rs's restart test judged "following 3 s after the server was up" on it and still failed: the server
    child's own sleeps came back 374, 1117 and 2381 ms late while the test process saw one 2.5 s stall (repeat run
    42565510541 run 28, ffu-lothdesktop-1). Time on the awake clock only the step this process sees of the code under
    test (the follower's dial reaching the test's front, `Front::relayed`), and wait for the child's answer as an event
    bounded by `stall::ALIVE`. Plant a child-only stall with `NtSuspendProcess` on the child's new pid: wait for a pid
    that was not there before, since its log file appears before the spawn and a pid read then is another process.
  - **A child's disk-write stall is invisible to the test too: a lockstep shard's tick waits for its op log's write**
    (w5594, ffu #1129). lookahead's late-peer test failed on biscuit under `load=workspace` (`skipped` 1) while the
    test's stall watch saw nothing. One shard's tick waited 3,994 ms in `log.wait_durable`, because a lockstep tick's
    batches leave only after its records are on disk (w4035), even with `--sync none`. Its peer then waited 4,028 ms
    for the batch and gave a tick up (repeat run 45596647621). To find such a stall, probe each tick with `step`,
    `peer_wait` and `disk_wait` lines:
    - inherit the child's stderr, since the test sets it to `Stdio::null()`;
    - print only the lines over a threshold, since repeat.yml shows only a failed run's last 60 lines.

    The done line now carries `clock_tick` and `disk_wait_max_ms`. Assert a promise by tick count (`clock_tick == 1`).
    Judge a wall-clock outcome only when `disk_wait_max_ms` and `stall::worst()` are under a bound; otherwise print
    "not judged" with the numbers.
  - **Before a test ends a process that is the only route of state to another, wait until the state arrived** (w3798,
    ffu #561). failover.rs's chain killed an early taker right after opening its valve; a standby that a loaded runner
    had stopped held no world yet, and a standby with no world never takes over (`Standby::follow`), so it sat silent
    for 180 s ("standby 4 did not take over: \"\""). Wait for `holds_world` before the kill, bounded by the run's
    `Deadline`; plant `FFU_FAILOVER_CHAIN_PAUSE_WORLD_MS`: RED in 191 s on main, GREEN in 27 s.
  - **A test that ends an unpaced shard and reads its files runs it `--paced`** (w4231, ffu #795). An unpaced shard
    sends ticks its log has not written yet (up to `wal::MAX_LAG` = 160 behind). On a loaded Linux runner
    `snapshot_mid_interval`'s log thread was about 60 ticks behind when the test ended it at tick 92, so the files
    recovered to snapshot 32 with no tick to replay (run 43661543745). A paced shard sends a tick's frames only once
    its records are on disk (`shard.rs`, `wait_durable`). See it RED with `FFU_WAL_PLANT_SYNC_MS=2000`: a 200-500 ms
    plant is hidden by group commits, which sync every pending tick at once.
  - **A gateway_standby gap whose re-subscribe "from tick" is far past the kill's tick means the owner outlived the
    kill, not slow detection** (w4231, ffu #795, report r235). In run 43358632615 (ffu-windows) a kill at tick 508
    "took" 20002 ms, but the gateway re-subscribed from tick 5352: the owner ran about 19.4 s past the test's kill
    timestamp, then the clients stepped through 4844 queued ticks in the 0.6 s takeover, past the gateway's `MAX_HELD`
    (4096), which dropped 749 ops. The gateway now waits instead of dropping, and the test prints "the kill took N ms":
    read it before you blame detection.
  - **A test of a standby must expect one that lost its bid to be gone** (w3681, ffu #500). With no directory leader for
    its give-up time while the group elected, a new owner gives the shard up, its standbys bid at once, and the loser
    exits before the test tells it the restarted replica's port. A failed tell asserts the standby exited; the next
    round reads it gone. repeat.yml passes `FFU_OWNER_TERM_LOGS` (a native path on Windows) so a failed run keeps every
    child's stderr (run 42546772832 kept none).
  - A worker's process-kill hook refuses any Bash command whose text holds the word "kill", a commit message included:
    write the message to a file and `git commit -F` it (w3798).
  - **A raw-socket test of a peer link reads past the receiver's ACKs** (w3792, ffu #542). The inbox's `keep_alive`
    writes `ACK(held)` every `IDLE` (100 ms) into every link it has answered, so on a loaded ffu-windows runner an ack
    came before `BUILD_REFUSED` and the test, which read one frame, got `(35, Some(0))`. Read frames in a loop past
    the ACKs, then assert the reply. Plant a sender wait longer than `IDLE` so that order comes on every run.
  - **A test plant holds an order by waiting for the event, never for a fixed time** (w3792). A 300 ms pause after
    the unmute was meant to keep B from acking before A's new link came back. A loaded runner dialled back later; the
    hello answer then named the newer `held`, and the planted repeat never came (`resent: 2, batch_repeats: 0`, repeat
    run 42559845478). Wait until the link is answered (`Inbox::hold_unmute_until_relinked`), with a cap that only
    turns a hang into a failed assert. For RED, delay the other side deterministically: an inbox that slept 600 ms
    before answering each hello while unmuted failed the old plant 5 of 5. A redial delay alone did not (5 of 5
    passed), because dials that landed during the mute were closed and retried.
  - **A test thread that follows a server ends at its last tick, never on a stop flag** (w3809, ffu #560; w3761).
    station_move set a stop flag the moment the shards exited, and a follower a few ticks behind still had its last
    ticks in the gateway: CI stopped one at tick 895 of 900 (m3, 66166f2). Each follower now reads until `until` or a
    failed read (read timeout `stall::ALIVE`), and the test waits for every follower, the late ones included, under
    its `Deadline`. A 48-loop hog did NOT reproduce it (main 12 of 12 green, lothdesktop); a planted 5 s lag 5 ticks
    short of the end (`FFU_STATION_MOVE_PLANT_LAG_MS`) failed main 3 of 3 with CI's message. Before you push a flake
    fix, run `git log origin/main -- <test file>` again: w3761 fixed the same race in parallel while #560 waited on CI.
  - **A "no tick skipped" guarantee never rests on a wall-clock wait** (w3833, ffu #572). In `rolling_deploy` the
    restarted shard waited its 5 s `--handoff-wait-ms`, printed "0 of 2 clients back within 5s; running on", and a
    gateway that came back after tick 603 got its Welcome there: the client went 602 -> 604 (CI job 129126409173, a
    loaded Windows runner). The fix is in the product, not the timeout. The shard keeps each station as it was at the
    handoff tick, plus every frame since (`Backlog`, at most `OUT_QUEUE / 2` = 512 ticks), and gives a late Hello that
    Welcome and those frames. Plant the lateness where the test controls it: `FFU_DEPLOY_PLANT_LATE_ROUTE_MS=7000`
    tells the gateway shard 2's address late. Main failed with CI's own assert (left 735, right 607) and the fix passed;
    repeat.yml x50 was then green on ffu-windows and ffu-linux. When your PR's CI then fails in an unrelated test
    (there: `station_move`, the directory group re-electing), Ben's 2026-11-07 rule below applies: hand up a request to
    fix its cause, name the red run and that request in the PR, and merge on the other green checks without a rerun.
  - **Run the whole lib in the Windows loop, not only your test** (w3792): `gh workflow run repeat.yml -f
    package=ffu-server -f target=ffu_server -f count=50 -f os=ffu-windows`. A filtered loop passed 50 of 50. The
    whole-lib loop found a second flake in a neighbouring test at run 10. The loop stops at its first failure.
  - **A loop of a test that skips itself proves nothing: read each run's seconds before you count it** (w3839).
    connect.rs's clip test returns early without ffmpeg, and biscuit has none: repeat run 42616832946 on ffu-linux
    "passed" 50 of 50 in 0.6 s a run. With `-f ffmpeg=true` (a static ffmpeg on PATH, Linux only; ffu #575) run
    42622969036 really ran it, 4.1 to 5.7 s a run. ffu-windows (beast) has ffmpeg.
  - **A run that ends on a frame or tick count must not end with work still waiting on another thread** (w3839, ffu
    #571). The connected clip paced its autoplace clicks by wall time but stopped after seconds x 30 frames. On a
    starved Windows runner (119 of 120 frames late) the last click's answer came after the last frame: "2 shown, 0
    refused, 3 clicked". Draw on while answers are pending, capped by a limit the run already has. Plant RED by
    holding the other thread's output past the end.
  - **The test ends a served run, never a clock: hold the test thread at each step to find the races** (w3975, ffu
    #660; w3976, ffu #662, #664, #667). Processes that end on a clock fail when a loaded runner holds the test thread
    before its next step. The clock can be `--until-tick`, a client's `--seconds`, or an in-process server's
    `ticks: Some(n)`. That step then meets one of three things:
    - an exited process (os error 10061, 10054 or 10053; station_move, CI run 43132881003);
    - a shard already past the asked tick ("switch-at: the shard is at tick 996, past 600");
    - a standby that took over at its owner's end.

    Find the sites with `tests/support/plant.rs`: `FFU_PLANT_HOLD=<site>:<ms>` holds the test thread at a named step.
    w3976 proved 16 sites this way on main and dropped two with minutes of slack. Fix them by letting the test end the
    run, never by a longer clock:
    - `--until-tick 1_000_000` plus `--exit-on-stdin-close`, with the test closing stdin;
    - followers that read until a shared `AtomicU64` end that the test sets;
    - `ticks: None` for in-process servers;
    - a gate that holds the peers while the test is not attending (owner_term's `Run::reach` used to open it for good);
    - a `Valve` (`tests/support/valve.rs`) that holds the replica link at the kill tick;
    - `ffu --world --end-on-stdin` (fly until `end T` on stdin and every station is followed to T).

    A switch at T is itself a clock: after `link`, sim_switch's A shards ran to T=600 (about 9.4 s at 64 tps) and
    exited, while the test still bound the gateway, started ten clients and polled `status` (w5481, ffu #1073, CI run
    45473948011: "a control answer: ... os error 10054" at sim_switch.rs:231; ten Windows process starts on a loaded
    runner took longer). Do every step that must come before the end (gateway, client and sender spawns, the switch's
    announcement) before the run starts, send no control request after it, and plant a hold right after the start
    (`FFU_PLANT_HOLD=ss-switch:12000` failed all three switch tests on the old order and passes on the new).

    Ask a `switch-at` before peered shards are linked: they cannot tick until then. Never `stop-at` a shard whose log
    the test's hash check reads, because stop-at prunes the log through its snapshot. A test that skips on any child
    failure hides the race: connect.rs's still test "passed" as "skipped, no renderer here: ffu: connect: connection
    timed out". Skip only on the specific message ("no GPU"), and count a silent skip under a plant as a failure.
  - **Random process suspends find failover flakes that a CPU hog or one planted pause miss** (w3872, ffu #601).
    failover.rs's loose mid-tick test read "kill 1: the run ended before tick 870" on ffu-beast-3 (w3774). A loaded
    repeat (`load=4`) passed 50 of 50, and 12 owner-pause plants all passed. A PowerShell loop failed it 5 of 18 on
    lothdesktop (measured). The loop calls `NtSuspendProcess` on a random `ffu-server` child of the test's pid, or 1
    time in 4 on every child plus the test, for 0.3-4 s, then waits up to 1.5 s and goes again. Run the test exe
    directly, not under `timeout`, so the pid you suspend is the test's own. Read each failure's
    `FFU_FAILOVER_LOGS`: there the machine had stopped the *middle* standby, and the standby after it took A over (as
    standby.rs's "A second failure" designs). The test read only `machines[k+1]`. Fix: follow the takeover to any
    later standby. A deterministic plant then pinned it: `FFU_FAILOVER_PAUSE_STANDBY_KILL/_MS` failed 3 of 3 before
    the fix and passed 30 of 30 after; the chaos loop passed 18 of 18. ffu's CI test step has run `--no-fail-fast`
    since #598, so one red test no longer hides the rest of its crate.
  - **A follower or bot must not give up sooner than a player's client** (w3869, ffu #600). A plain `ffu-server follow`
    of the shared world failed with os error 10060 after 5 s with no tick, while the client waits 30 s
    (`client::READ_TIMEOUT`). The world was alive but silent. Its tick thread fdatasyncs every tick (`Sync::EveryTick`,
    the default `--sync`), and on biscuit's ext4 that waits for the jbd2 journal commit behind CI's dirty pages. A
    30-minute probe next to the world measured this (run 42664700007): 5 tick gaps of 1.03-1.87 s, each with the
    server's threads in D state at `jbd2_log_wait_commit`; the 2026-11-08 silences ran 5 s or more. Name the wait
    before changing any number. Put a probe beside the server that logs tick arrivals, runs its own 16 Hz
    200-byte fdatasync and samples `/proc/<pid>/task/*/stat` and `wchan` at 20 Hz. `FOLLOW_READ` is now the client's
    constant, and `follow` prints `max_gap_ms`. The server-side stall was handed up as its own request.
  - **A red `crosscompare` that says `<os>: no runs (... runs.tsv: No such file)` and `"runs":0` compared nothing**
    (w3869). List the run's jobs (`gh api "repos/Final-Factory/ffu/actions/runs/<id>/jobs?filter=all"`). If the
    hashcheck, test and clippy jobs do not exist at all, nothing was tested. On 2026-11-09, during GitHub incident
    tp8cghg7tlc4, run 42674382318 created 2 of its 12 jobs. Push an empty commit for a fresh `pull_request` run. The
    harness refuses `gh run rerun` of it, and a `workflow_dispatch` run on the same commit is not the PR's run.
- Put those exports in `$TMPDIR/rust.sh` and source it in every shell call: shell state does not persist.
- **Never pipe an ffu command's stdout into `head`** (w2895). `ffu-headless ff1 import ... | head -c 400` panicked
  when `head` closed the pipe: Rust's `println!` panics on a broken pipe. The panic wrote a crash report under the
  user's AppData `FinalFactoryUniverse\crashes` folder, which a worker may not delete. The snapshot was still
  written. Redirect the output to a file in `$TMPDIR` and read that file.
- **Keep one target per worker; never share a `CARGO_TARGET_DIR` across parallel workers** (w3396). Two builds on one
  target wait on cargo's build-directory lock ("Blocking waiting for file lock"): one rebuild alone took 44 s, two at
  once 48 s and 71 s (measured, BEAST). A shared target is also never idle, so FF Factory's clean-up can never prune it.
- **Use the one target (your slot's) for every leg; never a new target per leg** (w3617). One
  worker on biscuit made a target per leg (`ffu-target`, `ffu-target-m13`, `ffu-target-g10`, ...): 12 of them held 22 GB
  together (measured, 2026-11-08), each a cold build's worth of deps. A leg on the same checkout reuses the target and
  builds in seconds; a new target rebuilds everything. There is no second target: a RED run checks main out in the slot itself (below). FF Factory's clean-up caps the sum of one worker's targets (8 GB): the oldest idle ones lose their
  `debug/incremental` first, then whole idle targets go, oldest first.
- **Holding a slot, build only in the slot's target, the RED baseline too** (w4258, lothsahn: "A worker that holds an
  ffu slot builds in that slot's target and never in a private $TMPDIR/ffu-target"). LothDesktop's clean-up log of
  2026-11-15 showed a worker's own 4.9 GB `ffu-target` beside its warm slot. For a RED run, commit or stash your work in
  the slot, `git checkout <main sha>` there, build and run, then check your branch out again: one checkout, one target,
  both builds stay warm, and the slot's stale-unit sweep keeps both while either is recent. Since ff-factory #973 the
  guard refuses `CARGO_TARGET_DIR`/`--target-dir` into your temp folder while you hold a slot, and the clean-up takes
  such a target (cap 0). With no slot free, wait for one (w5885, above); `$TMPDIR/ffu-target` is only for a machine
  with no `ffu-slot` command at all.
- **On a machine with no `ffu-slot` command, give a second checkout its own target** (w3480): a `main` worktree for the RED run and your branch
  must not share one `CARGO_TARGET_DIR`. After building main's tests there, `cargo test` on the branch ran main's stale
  test binaries and reported main's failures: the new `ship_flies_over_buildings` failed until its sources were touched
  and rebuilt, then passed 3/3 (measured, BEAST). Use `CARGO_TARGET_DIR="$TMPDIR/ffu-target-main"` for that checkout.
  The reverse bites too, with a slot (w5157, ffu #975): a second worktree of origin/main built with the slot's target
  linked the branch's `ffu-sim` lib, so the ignored writer meant to save a version 3 world fixture wrote version 4.
  Write an old-version fixture from the slot itself checked out at main (the bullet above), and read the version bytes
  of the file it wrote (a world's bytes 8..12) before you commit it.
- **Reading cargo's fingerprints yourself: the u64s are bare JSON numbers past 2^53** (w4258). Each
  `.fingerprint/<pkg>-<hash>/<kind>.json` lists `deps: [[id, name, public, fingerprint]]`, and `JSON.parse` (or any
  double-based parser) rounds the fingerprint, so no link matches: a first dry run of ff-factory's sweep marked 98 live
  paths stale on m5. Quote runs of 16+ digits before parsing (ff-factory `server/cargoGraphSweep.ts`, its test uses
  fingerprints above 2^53); the unit's own `<kind>` file holds the u64's little-endian bytes in hex.
- **A big target is usually stale artifacts, not debug info** (w3396). Since ffu #381 (`[profile.dev] debug =
  "line-tables-only"`, dependencies `debug = 0`) a clean `cargo test --workspace --all-features --no-run` target is
  5.5 GB, down from 14.1 GB (measured, BEAST). Cargo never deletes what an older build left: a worker that rebuilt all
  day held 23.6 GB, with 13.8 GB in `debug/deps` (34 hashed copies of `ffu_server`) and 5.9 GB in `debug/incremental`,
  while fresh targets were 3.3 to 3.6 GB (measured 2026-11-07). Count the copies with
  `ls target/debug/deps | sed -E 's/-[0-9a-f]{16}.*//' | sort | uniq -c | sort -rn | head`; when no cargo of yours
  runs, `rm -rf "$TMPDIR/ffu-target/debug/incremental"` is rebuildable and frees most of it.
- **Never delete an ffu slot's checkout or target, and `ffu-slot release` once your work is pushed** (w3764): the target
  is the next worker's warm build; FF Factory's clean-up caps it at 16 GB (incremental first) and drops a slot's target
  after 7 days unheld (rule `ffu-slot-target`, ff-factory docs/ffu-sandboxes.md). A slot with uncommitted or unpushed
  work stays yours while you are stopped. sccache is not used: it got 0 Rust cache hits (measured, BEAST, w3764).
- **Delete your temp-folder targets and clones before DONE** (Ben, 2026-11-08, w3686: "Please address this problem with a harness
  update so you're cleaning up after yourself"). On 2026-11-08, cargo targets were 19% of the 102.6 GB in V:\ffw\tmp
  (measured). Once your PR is merged, or before a long wait you will not build through, run
  `rm -rf "$TMPDIR/ffu-target" "$TMPDIR/ffu-target-main" "$TMPDIR/ffu"` with every path written out, so it asks nobody.
  Delete each leg's output folder the same way. Before that, publish anything your report links.
  ([lesson](../evidence-gate/lessons/clean-up-after-yourself.md))

## 2. The checks, in CI's order

**`cargo test` that ends "could not execute process `.../node.exe .../.cargo/ffu-test-runner.ts ...` (never
executed) ... Access is denied. (os error 5)" ran no test** (w7620): the slot's test runner (w7904's
`.cargo/config.toml` `runner`) is out of that sandbox's reach. It is not a test failure, and not a pass. Build the
test binaries with `cargo test <spec> --no-run --message-format=json`, take each `"executable"`, and run it from
`crates/<crate>` (cargo's working folder for a test), reading its `test result:` line.

**Before every ffu push, run `ci_local.sh` (beside this file) in your checkout, after merging `origin/main` in** (ben,
w4917: ffu PR #876 went red on a CI step its worker had not run; in w4889 running every step caught a failing
`ffu-client` test before the push). It reads `.github/workflows/ci.yml` at your HEAD and runs every step of the jobs
main's batch runs on your OS, as written there, so a job or step CI adds runs here with no change to the script:

```sh
bash "$FF_SKILLS/ffu-build-test/ci_local.sh" [PR] [BODY_FILE]   # Codex/no FF_SKILLS: the plugin's skills/ffu-build-test/
#   PR / BODY_FILE: run as on that pull request (or, BODY_FILE alone, a new one) instead of a push to main.
#   The row checks are not among the steps it runs (they are in the gate job): run them by hand, below.
#   --list prints the plan; --jobs check-oracle runs named jobs only (comma-separated)
```

- **Which jobs** (w8415): by default every job whose `if:` holds for a push to main, that has no `needs:` and that
  lists your OS in its `runs-on` or matrix. On ffu main 041f7d86 that is `check`, `check-oracle` and `check-release` on
  Linux, `check` and `test` on Windows. macOS has no ffu job (no runner since w6836), so a Mac runs the Linux jobs,
  with `--suites ... slow-linux` (or `slow-windows`) rewritten to `slow-macos`; a step CI runs only on Linux
  (`if: runner.os == 'Linux'`: the lavapipe goldens) is `NOT RUN` there and counted, not passed. The chosen jobs print
  on stderr first; a job of this OS whose `if:` cannot be read is a `NOT RUN` row (`<job>-00-job`).
  ci.yml has no `lint` job since w7943 (its checks are tests in the suites); `--jobs` with a job ci.yml lacks exits 2.

- It prints one `PASS`, `FAIL` or `SKIP` line per step, writes each step's log to `$TMPDIR/step-<job>-<NN>-<name>.log`,
  and prints the last 30 lines of every failed step. Every step runs after a failure too, so one run names every red.
  Exit 0 no step failed (only the last line `every step passed` means none was SKIPPED or NOT RUN either), 1 a step
  failed, 2 no plan (or TMPDIR unset or `/tmp`). On ffu main c919026a on lothdesktop it planned 30 steps, ran 15 and
  all passed in about 25 min with a warm slot target: clippy 26 s, the test build 269 s, `cargo test --workspace` 994 s,
  the lavapipe step 189 s (measured, w4917).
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
- **Temp folder** (w8415): every step's `TMPDIR` (and on Windows `TMP`/`TEMP`) is `$TMPDIR/rt`, as CI points them at
  `runner.temp`. It is short on purpose: the crash monitor's socket path must fit in 100 bytes (`ffu-crash`
  `SOCKET_PATH_ROOM`) and falls back to `/tmp` otherwise, which a Mac worker's sandbox refuses ("crash monitor:
  Operation not permitted", every crash-monitor test, w8364). The script warns on macOS when `$TMPDIR/rt` passes 41
  bytes; then export a shorter `TMPDIR` under your worker root before running it. `RUNNER_TOOL_CACHE` is
  `$TMPDIR/tool-cache` unless set (`$TMPDIR/rt` is emptied at the start of each run, so run one `ci_local.sh` at a
  time per `TMPDIR`; an unset `TMPDIR` or `/tmp` exits 2): `pg_cluster.sh` unpacks PostgreSQL there once, not into the step's temp folder,
  where `check_temp_leaks.sh` failed check's Postgres step for the leftover `ffu-ci` folder (w8415, m3).
- Local differences, each kept small on purpose: `git fetch --depth=1` runs without `--depth` (it would make the shared
  clone behind an ffu slot shallow); `--target-dir target` becomes your `CARGO_TARGET_DIR`; the workflow's
  `CARGO_INCREMENTAL` and `CARGO_PROFILE_DEV_DEBUG` are left out so your warm target is reused (`--ci-cargo-env` keeps
  them); a bash step's writes to `$GITHUB_ENV` reach the job's later steps (temp-folder and cargo keys excepted), and a
  skipped setup step's literal `KEY=VALUE` writes (Windows `FFU_TEST_JOBS=2`) are passed on too; CI's hand-off of a
  red to `culprit_early.py` is skipped; the output folders steps make in your tree (`lavapipe-captures/`, `warp-captures/`, `crosscheck-out/`) move into the run folder after it, so `ffu-slot release` is not refused for them (w8434).
- It does not run `select`, `gate`, `green-mark`, `crosscompare`, `culprit-early` or `release` (pull-request, `needs:`
  or release jobs), nor another OS's jobs; hashcheck and crosscheck by hand, below, when your change touches the sim.
  Since w7642 a pull request's own CI runs only the merge gate (section 4), so `ci_local.sh` is the whole-workspace
  test run before merge.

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

- **Run the whole lint block before every push, `check_row_docs.py` included** (w4510; `ci_local.sh` runs the rest,
  not `row_numbers.py check` or `check_row_docs.py check`, which CI runs in the gate job). It needs only python and git on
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
- **Run the lint job's `keep_sorted.py` too; it is a separate CI job** (w4039, ffu #724). Kind, op and section lists sit
  between `// keep-sorted start` and `// keep-sorted end` (w3864). A match arm with an `if` guard inside such a block
  fails it ("a guarded arm goes outside the sorted list", run 43371893957): put the guarded arm above the
  `keep-sorted start` line, where it still matches first. The other five checks passed locally and missed it.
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
- **The fuzz seeds and fuzz targets are compile-checked** by CI (the Linux `lint` job's step "the fuzz seeds and the
  fuzz targets compile (w3552)" until w7943 folded lint into the jobs and suites; `grep -n fuzz .github/workflows/ci.yml`
  for where now): `cargo check --manifest-path fuzz/seeds/Cargo.toml` and
  `--manifest-path fuzz/Cargo.toml --bins`, on stable 1.94 with lint's `target/`. Only running them needs nightly
  (libfuzzer-sys builds on stable). A struct change that leaves `fuzz/` unbuildable goes red there, not in the nightly
  fuzz job (P0.12c's `slots` did, ffu #434). After changing a struct `fuzz/` sets, run both locally (ffu #441).
  The same step runs `--locked`: a new dependency of a crate `fuzz/` builds (FP.19 gave `ffu-agent` `ffu-ui`) must
  land in `fuzz/Cargo.lock` too, or lint goes red. `cargo metadata --manifest-path fuzz/Cargo.toml` updates it;
  never revert the lock change `tools/fuzz.sh` makes (w2895, ffu #653).
- `ffu-client` has no library target: `cargo test -p ffu-client --lib` fails with "no library targets found", and a
  `grep "test result"` of it prints nothing, which reads as a pass (w2895 FP.22). Its unit tests run with `--bins`.
  One test by name: `cargo test -p ffu-client --bin ffu -- <filter>`; an `FFU_BLESS=1` run with `--lib` blesses
  nothing (w5134).
- Fuzzing needs nightly and cargo-fuzz (`tools/fuzz.sh [seconds] [target ...]`); BEAST and lothdesktop have neither, and there the script stops before fuzzing yet reports "crashes" with no artifacts: check `cargo fuzz --version` first and write "not run" in the PR (w2895). Run new targets on
  FFBox (fuzz.yml runs only there since w4076, `ffu-ffbox`) by dispatching the nightly job on your branch: `gh workflow run fuzz.yml -R Final-Factory/ffu --ref <branch>
  -f seconds=600 -f targets="a b"`. Each target's result is its `stat::number_of_executed_units` line in
  `gh run view <id> --log` (w2895 P0.14c, run 42208794602: four targets in about 45 minutes with the build). A new
  target adds a `[[bin]]` in `fuzz/Cargo.toml`, a name in each of `tools/fuzz.sh`'s target lists, and a check that each of
  fuzz.yml's halves (`FUZZ_SHARD` 1/2 and 2/2, every other target of the list) still ends well inside FFBox's 240-minute
  job watchdog: about 10 min per target there, 13 to 30 for a few (agent_line, replica_file, world), plus a 16 to 21
  min cold build (w4076, run 43584973167). Past it, add a third half rather than raise `timeout-minutes`.

## 3. The rules a sim change keeps

`crates/ffu-sim` holds no floats, unordered maps or sets, interior mutability, clock, files, threads, environment, GPU
or unsafe code, and no panics in the tick (use `get`, `checked_*`, `saturating_*`, `wrapping_*` and say why).
`tools/check_sim_rules.sh` greps comments too, so write a banned type's rule in words. Every change to a sector is an
`Op` through `Sector::submit` (adding one: `/ff-agents:ffu-add-op`). A snapshot layout change bumps
`SNAPSHOT_VERSION`, keeps the old decoder and adds a fixture in `crates/ffu-sim/tests/fixtures`; existing fixtures are
never rewritten (`tools/check_snapshot_compat.sh BASE_REF` holds it in CI). No thread count may change a hash.

- **The sim-rules words are banned as whole words anywhere in `crates/ffu-sim/src`, names included; keep FF1 oracle
  data out of `tests/fixtures`** (w5585, ffu #1109). A loot struct named `Cell` and a comment "round(f32 x 2^32)"
  failed `check_sim_rules.sh` (it bans `Cell`, `f32`, `HashMap` ... by `\b` word), after every test had passed: name
  types around the list (`EnergyCell`) and run the script before you push. On a Mac rename with
  `perl -pi -e 's/\bCell\b/EnergyCell/g' <files>`: BSD sed has no `\b` and silently changes nothing. An oracle CSV in
  `crates/ffu-sim/tests/fixtures/` failed `golden_snapshot`'s `every_version_has_a_fixture_that_loads`, which allows only
  `v<N>_*.snap` there; put recordings in `crates/ffu-sim/tests/oracle/`. Recording an FF1 boss for an oracle: hold its
  Swarmers off (`FleetCommander.MaxFleetSize` = `CurrentFleetSize` each editor update, as ffu's `tools/ff1_guardian/` README says),
  or their Stingers do most of the player's damage and hide the boss's own weapons.
- **ffu-sim's clippy denies plain `+`, `-` and `*` on integers** (`clippy::arithmetic_side_effects`), and neither
  `check_sim_rules.sh` nor `cargo test` catches it: only the workspace clippy step does. Write `saturating_*` or
  `checked_*` from the start, even in a read-only helper whose values cannot overflow, and say in a comment why it
  cannot saturate (w3728, ffu #507: four errors on the new `Sector::spawn_point`, found only after the tests passed).
- **Run a fixture writer by its exact name**: `FFU_WRITE_FIXTURE=1 cargo test --workspace --all-features --locked
  --test golden_snapshot <writer> -- --ignored --exact`. A bare `--ignored` runs every writer and rewrites the old fixtures, which
  `check_snapshot_compat.sh` then refuses (w3489). A new `include_bytes!` fixture needs an empty placeholder file before
  its writer can compile.
- **A new FF1 build can move every item id** (w3489, ffu #436: FF1 1.0.0.41 added ids 9, 10, 11 and 15, so 1.0.0.30's
  12 to 220 moved up 4). After re-running the exporter, compare both exports' names before anything else.
  - A hardcoded id then breaks silently: write `ffu_sim::content::IRON_ORE`, never `110` or `ITEM_NAMES[32]`.
  - Every stored format bumps its version and remaps old ids as it reads them, before any restore check (snapshot, op
    log, world messages; `content::from_1_0_0_30`). A server WAL refuses an old segment instead, because it appends.
  - Oracle replays keep the recording's build ids. They map puts in through `layout::from_build` and fingerprints out
    through `layout::in_build`, with `replay::absent_items`; a belt fingerprint is rebuilt from `connector_groups()`.
  - Expect re-pins of the hashes that hold ids: `golden_snapshot.rs`, `golden_world.rs`, `layout_is_pinned`,
    `golden/hashcheck.txt`, and the factory and world crosscheck CSVs (`--write-golden`). Give each a reason line, and
    check that every other scenario still matches.
  - **A PR that reads a generated table and a PR that re-exports FF1 can each pass CI and break main together**
    (w3579, ffu #452). w3487 (#428) added `content::stack_limit` over `ff1.rs`'s `ITEM_STACKS` on 1.0.0.30's ids, and
    w3489 (#436) renumbered the items. Main then read the wrong item's stack: 2 ffu-sim tests and 8 of 13
    `ff1_belts_live` replays went red. After merging `origin/main` into either kind of PR, run
    `cargo run -p ffu-content -- gen > crates/ffu-sim/src/content/ff1.rs` and `git diff` it. Any diff means the table
    is stale; never hand-edit the file.
    - Check a value that moved against FF1's own item config at the build's version commit: in the FF1 game repo,
      find the commit that set `FFVersion` to that build (`git log -S` on its version line), then read the item's
      config asset's `StackSizeLimit` at that commit with `git show`. In #452 that showed Gatling Rounds at 6000,
      not 300 (FF1's w3205).
    - To tell an id move from a value move in a pinned hash, put the old value back in the generated file, run the
      test, and compare. In #452 the v11 hold fixture's hash was the same at 300 and at 6000, so only the ids moved it.
    - CI's `cargo test --workspace` stops at the first crate that fails, and ffu-server comes before ffu-sim. An
      ffu-server flake therefore hides ffu-sim's tests. Run the targets your change needs with
      `gh workflow run repeat.yml -f package=ffu-sim -f target=<file> -f count=1 -f os=ffu-linux` (and `ffu-windows`).
  - **Two PRs that change one shared test helper can also each pass CI and break main together** (w3672, ffu #490).
    In `owner_term.rs`, w3666 (#474) added a second gate, `b_gate`, at a time when a new `Gate` started open. Then
    w3633 (#454) made every `Gate` start held until the first `Run::reach`, which attended and opened only `gate`.
    Main at 8516d1c then failed `after_a_takeover_a_fenced_owner_kept_alive_...` in 1 of 1 runs, with "read Welcome
    ... (os error 10060)". The fix was for `reach` to attend and open `b_gate` as well, and for the early client to
    connect inside `b_gate.attending` (63ac741, w3725). After merging `origin/main`, list what main changed in your
    own test files with `git log ORIG_HEAD..origin/main -- <your test files>`. If it names any commit, run those test
    targets locally before you push.

- **A snapshot section that is not empty for older saves breaks the old fixtures' length checks.** The golden tests
  assert that re-encoding an older fixture adds only empty sections. In w3459 (ffu #427, v12), the new power section
  holds the rebuilt power state of any powered sector, so those asserts failed. Compute the section's exact length
  rather than hard-coding a new number: `let mut w = ffu_sim::codec::Writer::new(); s.power().encode_state(&mut w);`
  gives its bytes. Assert those bytes, and the zeros after them, then cut the section out before comparing with the
  old file (`without_power` in `golden_snapshot.rs`, `power_sections` in `golden_world.rs`).
- **When another PR takes your snapshot version while yours is open, renumber yours** (w3463, ffu #437: w3486 merged
  v13 first). Take the next version and rename your own new fixture. Regenerate it: it was never on main, so it is not
  an old fixture. Re-encode the older fixtures through one helper, `assert_reencodes_at_the_current_version` in
  `golden_snapshot.rs`. It checks the header and body equal, then only your version's empty sections. The merged
  PR's own fixture goes through that helper too.
- **A change that holds state across ticks gets a reload-every-tick test**: save and load at every tick, and compare
  with the straight run. In M1.21 (w3463) it found three pieces of state the snapshot did not hold:
  - a pending rotate's old power direction;
  - grid own-sums flags after a regrid;
  - per-structure satisfaction between a rejoin and phase 5.

  `assert_heavy_matches_over` in `ff1_belts_live.rs` reloads over a window of ticks.
- **A derived index's equivalence test must fail with each invalidation path planted out** (w3979, ffu #669). The
  barge dock index (`Lanes`, rebuilt when `lanes_dirty`) had a random test comparing it with the old scan through
  random places and removes. With the remove path's dirty flag planted out, it still passed: random removes mostly hit
  empty tiles, so the index was never stale where the test looked. Remove-only rounds that pick standing buildings
  (every third round) made it fail at round 2 planted and pass with the flag in. Plant out each path that marks the
  index dirty (place, remove, load, restore) one at a time and see the test go red before you trust it.
- **A new `Kind` or `Op` is matched outside `ffu-sim` too.** `cargo check --workspace --all-features --all-targets`
  finds the non-exhaustive matches:
  - `ffu-agent`'s `building_json`;
  - `ffu-headless`'s `op_name`, for a new `Op`;
  - `ffu-client`'s `packs.rs` `model_name` and `view.rs` colours;
  - `ffu-ui`'s inspector `kind_word`.

  Only the tests find the expected lists:
  - `ffu-agent`'s `schema_names_what_set_accepts`, which lists `Kind::ALL` names;
  - `ffu-agent`'s `ui_tree_returns_the_build_menu_as_data`;
  - `ffu-ui`'s gate test `every_building` and its kind count;
  - `names.rs`'s Japanese build-menu list.

  (w3459.)

  A new build-menu entry (a working passive such as M6.8's Construction Tower, w5473, ffu #1080) moves five pinned
  lists: `ffu-agent`'s ui_tree list, `ffu-ui/tests/names.rs`, the pin test in `ffu-ui/src/build_menu.rs`,
  `ffu-ui/tests/build_menu.rs`'s list and its `its_own` map. It can also give the crafting panel's Stations tab
  another page: a 4th pager dot put ja and uk's page line 1 px past its row at 1280x800 ("craft.page leaves its
  parent" in the UI gate), fixed with 1 px of right padding on the dots row in `frame::pager`. Run
  `cargo test -p ffu-agent -p ffu-ui --test gate --test names --test build_menu` (and ffu-agent's lib tests) before
  you push.

  A new passive or crafter kind needs its FF1-import alias in `crates/ffu-oracle/src/ff1import.rs` too (w5587, ffu
  #1120): the six stations M6.7c added (four crafters, the Light Structure and High Density Station Core passives)
  had none, and `ff1_import::passive_and_crafter_aliases_name_their_own_entries` failed ("Light Structure: left None")
  on CI's ffu-windows leg after the ffu-ui and ffu-sim tests had passed. Nothing in ffu-ui or ffu-sim catches it: add
  the alias with the kind and run `cargo test -p ffu-oracle` before you push. A passive's index is the id an imported
  FF1 save points at, so on a clash with main (M6.9's Requester Cargo Hold took 21) main's index stays and yours moves,
  in `ff1power::PASSIVES` and the alias both.
- **`tools/tick_census` skips a `#[cfg(test)]` module only when each attribute after it fits on one line** (w5473, ffu
  #1080). rustfmt wrapped a long `#[allow(clippy::indexing_slicing, ...)]` onto several lines, and the census then
  counted a new sim file's tests as sim readers. Put the allow inside the module as `#![allow(...)]`.

- **After merging `origin/main`, a red test you did not touch is main's until a run shows otherwise** (w3797, ffu #551).
  A PR merged while its CI was still queued can leave main red, and a new test can miss what another PR made live.
  #524 broke `the_trailer_save_powers_every_mass_driver` and #557 fixed it; #557's new
  `the_trailer_save_draws_ff1s_crafting_need` did not list #546's 70 Advanced Mining Stations, and #564 fixed that.
  Run that one test on main in your slot (`git checkout --detach origin/main`,
  `cargo test --release -p <crate> --test <file> <name>`, then `git checkout <your branch>`), and look for a fix in flight
  (`gh pr list -R Final-Factory/ffu`) before editing the test yourself, which would conflict with it. Then wait on that
  PR with `blocked_on`, not on your own CI.
- **A new saved field must not change the world fixtures' starts** (w4197, ffu #805). Naming stations in
  `World::add_station` changed the world scenarios against their fixtures
  (`crosscheck::tests::the_world_scenarios_end_on_their_fixtures_worlds`), and fixtures are never rewritten. Set
  such a field only where no fixture is built (`scenario::factory`, `ff1import`), and run
  `tools/check_snapshot_compat.sh origin/main` and that crosscheck test before pushing.
- **A change to what the FF1 importer restores moves world-ff1 from its first traced tick, so run the crosscheck
  before pushing** (w8714, ffu #2033). #1976 (w8620: `ff1import.rs` restoring Advanced Mining Stations' saved bonus
  progress) moved `golden/crosscheck/world-ff1.csv` from tick 3 and #1977 (w8619: the per-station ore-rate window, a
  sim change) from tick 5; neither re-pinned it, both merged on a green gate, and main's batch went red at bfd27a767.
  The importer builds world-ff1's start, so anything it restores differently is in the first hashes. After a change
  under `crates/ffu-oracle/src` or `crates/ffu-sim/src`, run
  `cargo run --release -p ffu-headless -- crosscheck --threads 1 --golden golden/crosscheck`, count the rows that are
  not `"golden":"match"`, and re-pin a trace you meant to move with its cause proof (the w5489 rule in section 1).
  Since ffu #2033 the gate runs that crosscheck itself for such a change (`gate_select.py`'s `crosscheck` output, the
  `the_gate_crosscheck` test with `FFU_GATE_CROSSCHECK=1`), so an unpinned move is red before the merge, about a
  minute into the tests: run it first and save the round trip.

## 4. Land it: PR, CI with gh, merge your own

- **Merge `origin/main` into your PR branch only when GitHub reports a conflict, or your change needs code that just
  landed on main; never to refresh CI or before merging** (w7947, lothsahn, 2026-12-03: "merge main only on conflict,
  no up-to-date rule, the main batch catches the rest"). A pull_request run already tests your branch merged with main
  as main is when the run starts, and ffu `main` requires no up-to-date branch, so a merge only to stay current buys
  nothing and restarts your PR's whole CI: 66 of ffu's 85 PR runs in 3 hours were such merges (w7942). `ff-pr push`
  merges main in only on a conflict (`--merge-base` when you need main's new code). A semantic clash that slips past
  your PR's run is caught by main's batch and its `culprit` ([lesson](../evidence-gate/lessons/merge-your-own-pr.md#merge-main-into-your-pr-branch-only-on-a-conflict-w7947-2026-12-03)).
- Before every push, run `ci_local.sh` (section 2) until it prints no `FAIL` (w4917), and the row checks by hand
  (`row_numbers.py check`, `check_row_docs.py check --body-file <body file>`, section 2's lint block): CI runs those in
  the gate job, which `ci_local.sh` does not.
- **Resolve a merge conflict in your ffu slot, not in a partial clone** (w7809): a `--filter=blob:none` clone in
  `$TMPDIR` cannot be fetched from ("lazy fetching disabled ... could not fetch ... from promisor remote"), so its
  merge commit never reaches the slot. Take the slot (`ffu-slot take --wait 9`), merge there, check, `ff-pr push`.
  Where no slot is free and you merge in a partial clone anyway, check `git log -1` and `git diff --stat origin/main`
  before the push (w7936): a promisor fetch error ("not our ref") left the merge undone, and the push sent the old head.
- **A PR run cancelled in `select` with every other job skipped may have been cancelled on purpose** (w7809,
  2026-12-03: lothsahn had queued feature-PR runs cancelled so the CI queue fixes ffu #1605 to #1607 got runners
  first). Check `read_work` or ask your orchestrator before a `gh run rerun`; a rerun takes a runner back.
- **When `ff-pr push` merged `origin/main` in (a conflict, or `--merge-base`), run the workspace clippy on the head it
  pushed before you wait on CI** (w5187, ffu #981). main had changed unit ids to a u64 `Id`; the merge had no text conflict,
  the PR's `Option<(Fp, u32)>` no longer type-checked, and CI went red after a 20-minute wait. `git log -1` after
  `ff-pr push` says whether it merged; then `cargo clippy --workspace --all-targets --all-features -- -D warnings`.
- **Before `ff-pr merge`, compile the PR against today's main when main moved since its CI ran** (w5189, ffu #994).
  #994 added a field to `ffu_bake::Emissive` and went green; before it merged, w5238 put a new `Emissive { .. }` literal
  on main (material.rs:315). The merge had no text conflict, main stopped compiling (E0063) on every post-merge leg,
  and the culprit job reverted #994 (33f5e6df). A PR that adds a struct field, an enum variant or a trait method is
  exposed: `git fetch origin && git log --oneline HEAD..origin/main | head`; when it lists commits,
  `git merge --no-commit --no-ff origin/main` in the slot, run `cargo check --workspace --all-targets --all-features`
  (about 2 min warm), then `git merge --abort` and merge the PR when it passes: a local check, not a push (w7947). On
  an error, commit the merge with your fix, push and wait on CI again.
- Push your branch, `gh pr create -R Final-Factory/ffu --base main --title ... --body-file ...`, with
  `Request: wNNN` (or `Part of: wNNN`) in the body.
- CI runs on ffu's own runners, one job at a time each: `ffu-linux` (biscuit's four and FFBox's ffu containers),
  `ffu-linux-biscuit` (biscuit alone), `ffu-gpu` (any machine with a real GPU: `check` asks for `[self-hosted, ffu-gpu,
  X64]` since ffu #1290, w6781, so it runs on biscuit, LothDesktop or BEAST, whichever is free), `ffu-ffbox` (FFBox
  alone: `lint`, a PR's `gate`, `check-oracle`, the fuzz nightly), `ffu-windows` (BEAST, LothDesktop), `ffu-macos` (the M3). A job waits while its machine is
  off; a queue of several minutes is normal. Which runner carries which label: `docs/ci-runners.md`.
- **Moving an ffu CI job to a new OS or runner: run each step's exact command line from ci.yml there, wrappers
  included** (w6781, ffu #1290). w6781 measured `check`'s tests, goldens and Postgres ledger on LothDesktop (Windows)
  as bare commands, without the step's `tools/ci-runners/build_gate.sh --need 6` prefix. The first CI run on BEAST then
  failed within a second: on Windows `build_gate.sh` handed the command to `build_gate.ps1`, whose `Process.Start` runs
  only Windows executables ("not a valid application for this OS platform" on `./tools/check_temp_leaks.sh`). Copy the
  `run:` line whole, with the step's `env:`, into Git Bash (or the target shell) before you call a leg measured.
- **Adding or removing a runner label needs repo Administration; a worker cannot do it** (w6781/w6786). The vault's
  fine-grained GitHub token gets HTTP 403 on `POST repos/Final-Factory/ffu/actions/runners/<id>/labels`, and with
  `GH_TOKEN` unset the worker's gh is not logged in (the machine's own login is not visible to it). Hand the exact
  `gh api -X POST ... -f 'labels[]=<label>'` lines, the check (`gh api repos/Final-Factory/ffu/actions/runners --jq
  '.runners[]|"\(.id) \(.name) \([.labels[].name]|join(","))"'`) and the undo (`-X DELETE .../labels/<label>`) to a
  person with Administration (lothsahn did it for w6786), and keep the PR that needs the label from merging until the
  list shows it.
- **Writing tests: every test is in exactly one of seven suites** (lothsahn, w7903, 2026-12-03; ffu #1588; the rules,
  the measured budget and the commands are in ffu's `docs/testing.md`, the list in `tools/ci-runners/test_suites.txt`).
  `fast` (the default) and `slow` run on any OS. `slow-windows`, `slow-macos` and `slow-linux` are only for a test about
  that OS, which is rare: a test that only does a step differently per OS (a kill, a chmod) is written to run everywhere,
  not gated. `gpu-fast` (the default in ffu-render, ffu-client, ffu-ui, ffu-platform) and `gpu-slow` run on `ffu-gpu`
  runners, and no GPU test may be OS-gated. A test leaves its default suite by one line in `test_suites.txt` (a binary,
  or `<binary>::<test>`); one that takes more than a few seconds alone goes in `slow`; none asserts on wall-clock time.
  A pull request runs `fast` on any runner labelled `ffu` (Linux or Windows) and `gpu-fast` (`gate-gpu`); main runs
  every suite on every OS. Lint's `python3 tools/ci-runners/test_suites.py check` fails a test in two suites, anything
  slow, GPU or OS-specific in `fast`, an OS-gated test outside its `slow-<os>` suite, and an OS-gated GPU test.
- **A pull request runs a merge gate; the whole suite runs once per batch on main** (lothsahn, w7642, 2026-12-02:
  "Urgently bring FF1's scheme to FFU to make the factory go faster"; ffu #1486; the game repo's master batch, ported).
  A pull request's ci.yml run is `select` (`tools/ci-runners/gate_select.py`: the crates your files touch plus their
  direct dependents; ci.yml, Cargo.lock, `.cargo/`, `tools/ci-runners/` select every crate; `docs/` and other
  `.github/` files none), `lint` (as before; it holds the whole-workspace clippy, so every crate compiles), `gate` (on
  FFBox, the selected crates' test binaries, no GPU, no doctests) and the Linux `hashcheck` only when the change reaches
  ffu-headless's crates or `golden/`. `check` (the GPU goldens), `check-oracle`, `check-release`, the Windows `test`,
  `clippy` and `hashcheck`, and `crosscompare` run on main, one run at a time with the newest push waiting. Merge
  your own PR on a green gate with `gh pr merge` (or `ff-pr merge`) as before; nothing is enqueued.
  A red leg on main starts `culprit-plan` and `culprit`: the failed parts (test, release, clippy, hash) are bisected
  over the merges since the last green main, on biscuit or on a Windows runner when only Windows is red, and the
  culprit's PR is named (`POSTMERGE_VERDICT` `named`) and gets a comment; a check that hangs names no culprit. The job
  pushes nothing to main (w7754, ffu #1676, as the game repo): FF Factory opens GitHub's revert of the PR as a pull
  request, merges it on green and tells your request. Do not revert it yourself: wait for that revert PR to merge
  (`blocked_on` it), then land the fix again from main. Revert by hand only when FF Factory tells you its revert could
  not open or cannot merge. So rely on the PR's own CI: main's train runs the slow, OS-specific and cross-OS legs, and `culprit` names the PR that broke them.
  Do not dispatch `ci.yml` (`verify=true`, or `batch=true` once ffu #1606 is in) on your PR branch as a routine step (w7944: 10 such runs held
  5 of 8 shared runners while 22 PRs waited). A full-batch dispatch needs a reason named in your request (a CI-workflow change that can't be
  tested otherwise), at most one per PR; for a platform worry use the matching `ci_local.sh` job. What the gate selected is printed in
  the `select` job's log. Before w7642 every PR ran the full set: 198 job-minutes per merged PR (measured,
  2026-11-29..12-02, docs/ci-runners.md "The merge gate and the batch on main").
- **Before moving an ffu job onto FFBox, set its length against FFBox's own job watchdog** (w4076): the host ends any
  job 240 minutes after it starts (ffbox `config.md` `watchdog_minutes`, `runners/lib/config.sh`), whatever the job's
  `timeout-minutes` says, and the log shows only "The runner has received a shutdown signal" and a cancelled step. The
  fuzz nightly (23 targets at 600 s, about 5 h there) was cut 18 targets in (run 43584973167) and now runs as two
  matrix halves (ffu #790). Also on FFBox: a change to its ffu image or labels reaches only containers minted after it,
  so the idle one runs the old image until it takes a job or retires (w4076: a dispatch landed on a pre-clang
  container); and when one job is red on FFBox and green on biscuit, print the toolchain, CPU and C compiler first
  (fuzz.yml's step does): FFBox's Ubuntu 22.04 gcc 11.4 ASan reported a false stack-use-after-scope in zstd's
  zstd_opt.c:899 that biscuit's gcc 15.2 and clang 14 do not (runs 43456030183, 43456036792; tools/fuzz.sh builds C
  with clang there).
- **A run whose only jobs left are `ffu-macos` ones, queued for over half an hour, means the M3 is off**: check
  `gh api repos/Final-Factory/ffu/actions/runners` (ffu-m3, ffu-m3-2 `offline`) and the portal journal (grep `m3`)
  before you wait on it. ffu's main has no branch protection. A PR that touches no `crates/ffu-sim` and no platform
  `cfg` merges on green Linux and Windows legs, and says so: "the macOS legs never ran" (w2895, 2026-11-05: M3 offline
  from 11:57Z, ffu #222 queued 5 h). Never add a runner on m5 (Ben's own Mac) without asking him.
  - While the M3 is off, a push to the same PR can make no run start. The earlier run, still queued on its `ffu-macos`
    legs, holds the `ci-<ref>` concurrency group, and the new run sits `pending` with no jobs. FF Factory then reports
    "no CI run exists". `gh run cancel` leaves the earlier run queued.
    `gh api -X POST repos/Final-Factory/ffu/actions/runs/<old id>/force-cancel` ends it, and the new run is queued
    within a minute (w3168, ffu #302, measured).
- **Two PRs that each add a row to a fixed-size table merge clean and break main together; the fix PR is red on
  snapshot compat by construction** (w4271). #798 (w4241, `Hull`) and #808 (w4247, `Enemy`) each added a `Word` and a
  row to ffu-ui's `WORDS: [[&str; 11]; 115]`. Git merged both, and main stopped compiling at 41a68c5b (E0308, "expected
  an array with a size of 115, found one with a size of 116"). If a build fails on main right after a fresh checkout,
  look at main's own run first (`gh run list -R Final-Factory/ffu --branch main --limit 3`). Send the fix as its own
  small PR so every branch can merge it. That PR's `check-release` step "the previous build's snapshots load (M1.12)"
  fails whatever it holds, because `tools/check_snapshot_compat.sh` builds ffu-headless at the base, which is the
  broken main. Merge it when every other job is green, and say in its description why that step is red (ffu #811,
  run 43684186320). The next PR's compat step passed.
  - **Never rerun a job of an older run once a newer one exists on the PR** (`gh run rerun <old> --failed` or
    `--job`). The rerun re-enters the `ci-<ref>` group with `cancel-in-progress` and cancels the newer run's queued
    and running jobs. In w3543 (ffu #442), a rerun of old run 42442283959's Windows hashcheck at 05:51:08Z cancelled
    run 42450726658's Windows `test` and `clippy` in that same second, before they had a runner (measured from the
    job times). The newer run then reads red as "cancelled". Rerun or wait on the newest run only.
  - **The rerun hook reads only a literal job id** (w3784, `server/rerunGuard.ts`): it takes the id from `--job <id>`,
    `--job=<id>`, `-j<id>` or a bare run id in the command text, so write `gh run rerun --job 12345` with the number
    itself. An id held in a shell variable (`--job "$J"`) is not a number the hook can read, so it cannot check that
    rerun against the rule below; do not route around the guard that way.
  - **FF Factory's guard refuses a rerun of a job that failed in a step, except one rerun of an out-of-resource runner
    fault** (w3784, w3836; ff-factory `server/rerunGuard.ts`). It reads the failed job's log. When the log shows the runner
    ran out of a resource (os error 1453 "Insufficient quota", 1455 or "The paging file is too small", LNK1171 with
    1455, os error 112 or 28 "no space", out of memory) and no rustc `error[E....]`, failed test or panic, the rerun
    passes at attempt 1 only. The machine failed, not the code: ffu run 42608839428's `clippy (ffu-windows)` on
    ffu-beast-3 died writing an .rmeta with os error 1453, while the same code passed clippy on macOS and the Windows
    test job beside it. A second fault in a row is the machine's to fix (BEAST's commit memory: w3421), not to rerun.
- **A red integration test on a PR that only changes a crate's `#[cfg(test)] mod tests` is not that PR's** (w3693,
  ffu #498). `tests/*.rs` link the library built without `cfg(test)`, so they run none of the changed code. Check with
  `git diff origin/main...<head>`: every hunk sits below the `mod tests {` line. Before calling a red unrelated, read
  the panic's tail. ffu's process tests end it with `[the machine stalled: a 100 ms sleep ... came back N s late ...]`
  when the runner starved them. #498's Windows job on ffu-lothdesktop-2 lost three failover.rs takeover tests to a
  2.4 s stall. Hand up the cause-fix (`hand_up_requests`) with the job id and the panics, then merge on the run's other
  green checks. Say so in a PR comment that names the red job and the follow-up. Never rerun it to green.
- **A panicking ffu-server thread leaves the process alive and deaf, and says so only in its crash report** (w3787,
  ffu #545). `ffu_crash::install` writes the report to `FFU_CRASH_DIR` (default `%LOCALAPPDATA%\FinalFactoryUniverse\
  crashes`, the runner account's), and the panic ends only that thread. `std::thread::spawn` panics when a loaded
  runner has no room for a thread: in `replica.rs`'s `accept_loop` that left a shard deaf to every peer that dialled
  after it, and the peers test ran out of time with "A at 929, B at 930" (one shard a tick ahead of the other).
  - Start a server's threads with `std::thread::Builder::spawn` and handle its `Err`, dropping only that connection
    (`spawn_link` in `replica.rs`, the client accept loop in `net.rs`).
  - A test that runs ffu-server children gives each its own stderr file and `FFU_CRASH_DIR`, and prints their status,
    stderr tail and crash reports when it fails (`Proc::state` in `tests/peers.rs`). With `Stdio::null` a child's
    panic is invisible.
  - CI failure-report lines arriving about 5 s apart mean a stalled runner.
  - A flake that never shows locally (324 runs of peers.rs did not) is proved by a plant that forces its cause:
    `FFU_PLANT_SPAWN_FAIL=<first>:<count>` fails link threads `first..first+count-1` of each process. RED with the
    old panic put back (out of time in 63 s, "A at 1, B at 0", B's crash report present), GREEN with the fix.
- **A ci run that concludes `failure` with every listed job green, or a `crosscompare` that fails on `Found 0
  artifact(s)` / `no runs (... runs.tsv: No such file ...)`, is GitHub losing jobs, not a test or a desync** (w3882).
  During GitHub's Actions incident tp8cghg7tlc4 (2026-11-09 from 18:12Z), three PR runs (ffu #595, #597, w3871's
  branch) never got their `crosscompare` job created after the last hashcheck ended (18:22-18:28Z): the jobs API lists
  none and no annotation says why. Two more got jobs dropped the other way: ffu #600's run 42674382318 created no
  hashcheck job at all and #590's 42672555412 no Linux hashcheck, yet `crosscompare` (`if: always()`) ran and failed on
  missing traces. Check `curl -s https://www.githubstatus.com/api/v2/incidents.json` and compare each `needs` job's
  end time with the incident window, then push a fresh commit once the incident is resolved (no test ran, so this is
  not a rerun of a flake). The gate fails closed both ways, so nothing went green by mistake.
- **`gh pr edit --body-file` fails on ffu with "Projects (classic) is being deprecated"** (w3751): set the body with
  `gh api -X PATCH repos/Final-Factory/ffu/pulls/<n> -F body=@<file>`.
- **A PR that changes only `docs/` runs no CI: merge it with `ff-pr merge` straight after `ff-pr push`, with no
  `blocked_on` wait** (w5017). `ci.yml` has `pull_request: paths-ignore: ['docs/**']` (ffu #297), and a `ci:` wait on
  such a PR ends after 10 min with "no CI run exists" (w3382: ffu #395). Since ff-factory #1067, ff-pr reads the
  workflows at the PR's base when the head has no run: `ff-pr push` prints `CI: none will run: every changed file (N) is
  filtered out: ci.yml pull_request paths-ignore [docs/**] ...` and `next: ff-pr merge (no CI to wait for)`, and
  `ff-pr merge` merges with `--match-head-commit`. A PR that also changes one file outside `docs/` still waits for its
  CI (`CI is expected: ci.yml runs: <file> is outside ...`), and a red run is still red: never merge around those.
  Only an ff-pr older than #1067 (its merge says `no workflow run on this head yet` with no `CI is expected:`) needs the
  hand route: `gh pr view <n> -R Final-Factory/ffu --json files --jq '.files[].path'` lists only `docs/` paths, then
  `gh pr merge <n> -R Final-Factory/ffu --merge --match-head-commit <head>` (w4073 ffu #754, w4973 ffu #938).
- **A Windows test job red with every test passed and `temp leak check: ... MSBuildTemp`** was the build, not a test:
  SDL3's `-sys` crates build through cmake and MSBuild when a runner rebuilds its target. The test jobs build with
  `cargo test ... --no-run` before `check_temp_leaks.sh` since ffu #249 (w2895); keep any new checked step that way.
- **A test job red with `temp leak check` naming your own test's folders is a test that leaves its scratch behind**
  (w3726, ffu #513: `ffu-near-fly-*` and `ffu-near-linked-*` from `near.rs`'s `shard()` failed run 42535840123 on Linux
  and Windows). Make every scratch folder with `ffu_testdir::tempdir("<prefix>-")`, a `tempfile::TempDir`, and keep it
  in the fixture as a field declared after (so dropped after) anything that still writes there, such as a server thread
  joined in `Drop`. Never make one by hand under `std::env::temp_dir()`. Check locally that the temp folder is empty
  after the test.
- **A repeat run red with every run passed and `left ... ffu-crash-<pid>-<ms>.sock` in its temp folder** was the
  crash monitor, not the test (w3871, ffu #594: run 23 of repeat run 42663520008, Linux). Every ffu binary starts a
  monitor that binds that socket, and on Unix it sees its app gone only within 50 ms (`watch_app`), while repeat.yml
  lists the folder the moment the test binary exits. Since #594 the app removes the path once connected
  (`try_attach`); `crates/ffu-crash/tests/monitor.rs`'s `no-socket-file-once-attached` holds it. Seen again: look for
  another path a child makes in the temp folder before blaming the test.
- **A Windows test job red with `LNK1171: unable to load mspdbcore.dll (error code: 1455)`, then "required to be
  available in rlib format" errors, ran no test**: error 1455 is "the paging file is too small", so BEAST ran out
  of commit memory while linking (w3385, ffu #373, CI run 42394339327 on ffu-beast-3). That is the machine, not the
  code. Ben's rule (2026-11-07, 15:38 UTC: "Yes, merge it now; the failing test is unrelated and its fix is a separate
  request") applies: no rerun. Merge on the run's other green Linux and Windows checks once a cause-fix request is
  handed up (`hand_up_requests`), and name the red and that request in the PR.
- **A job red with "The runner has received a shutdown signal" or "lost communication with the server", and no step
  failed, is the runner's machine, not a test** (w3152, ffu #286: biscuit dropped its portal link three times at
  07:34-07:39Z on 2026-11-06; lothdesktop at 100% CPU lost ffu-lothdesktop-2). Check `portal_logs` (journal, grep the
  machine), then re-run the failed jobs and say why: that is not a flaky-test rerun. `gh run rerun --failed` needs a
  finished run; one held open by queued macOS legs needs `gh run cancel`, then `force-cancel` (above).
  - A job can also fail with no steps at all and no message. `gh run view --json jobs` lists no steps for it, and its
    log (`gh api .../jobs/<id>/logs`) answers `BlobNotFound`. That job never ran: its machine dropped too. In w3499,
    repeat run 42477727359 attempt 1 on ffu-beast-4 failed after 10 min. Over the same window, the journal showed
    `machine beast disconnected` six times from 11:56 to 12:04Z. A rerun went 50/50.
- **Dispatch the repeat.yml runs your PR links only after `ff-pr push`** (w3842, ffu #573). `ff-pr push` merges
  origin/main into the branch, so the head moves. Four ×50 runs at f8fb0d0 went stale when the merge brought in main's
  changes to `shard.rs`, `replica.rs` and `owner_term.rs`, and they were cancelled and dispatched again at c1d5253.
  Push with ff-pr first, then dispatch on the branch, so the runs test what merges.
- **To reproduce a stall flake on BEAST, suspend one child process at a time, not the whole tree** (w3842). Stopping
  station_move's whole process tree for 1 to 25 s passed every time (the gaps were even). Suspending single children
  (`NtSuspendProcess` through ctypes, a 5 to 8% chance per child every 0.5 to 1 s, 1 to 6 s each) left two of the
  three directory replicas silent together. The owner then gave up on the first seed: "lost the directory at the
  barrier of tick 244". The cause was an owner giving up although no standby held its world (`TermWatch::gate`'s
  `handed`, ffu #573).
- **repeat.yml keeps nothing from a run that hangs**. A cancel at the job's timeout is not `failure()`, so no artifact
  is uploaded and the job prints no run line. In w3499, run 1 of repeat run 42462948168 on ffu-lothdesktop-2 hung for
  93 min, and nothing named the test. To name a hung test, dispatch repeat from a probe branch whose pass runs
  `timeout -s KILL 300 "$exe" $FILTER`. A hung run then fails the step and prints its last 60 lines, including libtest's
  "has been running for over 60 seconds" (probe/w3499-hang, bdd613e). The harness's process-kill guard refuses a Bash
  command holding `-s KILL`, so make that edit from a script that builds the word in pieces.
  - repeat.yml on main now does this itself: every pass runs under `timeout -k 30 "${RUN_MINUTES}m"` (repeat.yml:92), so
    set `-f run_minutes=<n>` instead of making a probe branch (w3658 made one before it saw this).
- **An artifact upload or download that fails on the network is biscuit's Wi-Fi, not ffu** (w3427, ffu #389's
  `getaddrinfo EAI_AGAIN productionresultssa17.blob.core.windows.net` after `Request timeout: ... CreateArtifact`).
  Biscuit is on Wi-Fi (`wlp194s0`, -66 dBm). A read-only probe leg measured 4% loss in 200 pings to its router, and 4 of
  60 artifact-store lookups took over 5 s (2026-11-07). Since ffu #400 the diagnostic uploads (lavapipe-captures,
  crosscheck-*, fuzz-artifacts) carry `continue-on-error: true`, so the check step is the job's verdict. A missing
  crosscheck trace still fails `crosscompare`, which names the machine. To plant an upload network failure in a probe,
  set the step's `https_proxy` to a host that can't resolve. The runner overrides a step's `ACTIONS_RESULTS_URL`: run
  42399250233 uploaded anyway. Put probe workflows on a `probe/*` branch triggered on push, so `ci.yml` doesn't run.
  Delete the probe branch yourself when it is done (`git push origin --delete probe/<name>`; feature branches may be
  deleted from a sandbox since w6815, master, main and release branches never).
- **CI time on biscuit is compiling, not testing** (w3152, measured): the old single Linux `check` job took 11.8 min
  alone and 32.3 min with 4 copies at once, because every compile step slowed about 4x on the 16 cores while the tests
  barely moved. So Linux runs `lint`, `check` and `check-release` as separate jobs on separate runners (ffu #286). A
  new Linux step goes in the job whose build it reuses; never add a step that builds a new profile or feature set to
  `check`.
- **`check`'s tests run through `tools/run_tests_parallel.py`, and the oracle tests run in `check-oracle` on FFBox**
  (w5321, ffu #1031, #1035, #1039; lothsahn: "How do we make check run in 10 minutes?"). Before the change `check`
  took 18.7-36.8 min. Over the 10 pull request runs after #1039 its median was 6.8 min (4.0-12.7), and
  `check-oracle`'s was 6.6 min over 8 runs (measured).
  - **How the runner schedules binaries:** it runs every built test binary in a pool of CPUs/4 workers (`FFU_TEST_JOBS`),
    the slowest first, by `target/ffu-test-times.json`.
    - The GPU crates' binaries (ffu-render, ffu-client, ffu-ui, ffu-platform) run one at a time in a lane beside the
      pool.
    - At most 2 of ffu-server's binaries run at once (`FFU_PACED_JOBS`). Their shard processes keep wall-clock time
      and give a tick up when a second behind. When failover, lookahead and gateway_standby started together on a
      loaded biscuit, lookahead's late-peer test got `"skipped":1` (run 45298584346). The guard refused a rerun, so the
      cap fixed the cause.
  - **Splitting jobs:** `--only P,Q` and `--skip P,Q` split the packages between jobs, and both fail when a named
    package has no built binary. `--no-doc` leaves the doctests to the other job.
  - **Why the oracle moved:** the test step is CPU-bound, and its wall time follows the summed binary time divided by
    the workers. Four checks at once on biscuit double every binary. ffu-oracle and ffu-bots (no GPU) were about half
    the summed time, so they run in `check-oracle` on `ffu-ffbox`. That job keeps a warm workspace cache scope of its
    own, which rebuild-caches.yml refills from main.
  - **Where the remaining time goes:** the test step is now about 190-200 s. The outliers come from the build: a cold
    runner compiled all 372 crates in 13 min, and a partial rebuild took 6.4 min. Read a slow run's step times first:
    `gh api repos/Final-Factory/ffu/actions/jobs/<id> -q '.steps[]|"\(.name) \(.started_at) \(.completed_at)"'`. Its
    log's last line `run_tests_parallel: N binaries in Xs wall, Ys summed; slowest: ...` names the slow binaries.
  - **When a debug-built test spends a minute on the same setup in each test, share that setup:** the trailer import
    took 67 s in a debug build, and ff1_import.rs did it in 15 tests. A `OnceLock` plus a `.clone()` per test fixed it
    (#1035). Check the cloned type holds no shared mutable state.
- **Never `cargo test -p <crate>` after the workspace `--all-features` build in one job**: Cargo resolves features
  again for the packages one command selects and rebuilds much of the tree (2.5 min a step idle, 5 under load). Run the
  binaries already built with `tools/run_built_tests.sh <package> [<target>] -- <libtest args>` (ffu #286).
- **A line protocol on a raw `TcpStream` sets `set_nodelay(true)` on both ends and sends each line as one
  `write_all`**: `writeln!` writes the line and its `\n` separately, and Linux's Nagle plus delayed ACK held each reply
  about 82 ms. `deploy`'s 2000-poll test took 164 s on biscuit and 0.07 s on BEAST (w3152, measured; ffu #286). A test
  that is fast on Windows and slow only on Linux, in a request-reply loop, is this first.
- Read CI by commit, not by `gh pr checks` (a vault token cannot read checks):
  `gh run list -R Final-Factory/ffu --commit <sha>` and, on red, `gh run view <id> -R Final-Factory/ffu --log-failed | tail -80`.
  While the run's `ffu-macos` legs sit queued (m3 runners offline) the run stays "in progress" and `--log-failed`
  (or `--job <id> --log`) answers "logs will be available when it is complete". Read a finished job anyway:
  `gh run view <id> -R Final-Factory/ffu --json jobs --jq '.jobs[]|"\(.databaseId) \(.name) \(.conclusion)"'`, then
  `gh api repos/Final-Factory/ffu/actions/jobs/<job id>/logs --allow-escape-sequences | sed 's/\x1b\[[0-9;]*m//g' > "$TMPDIR/job.log"`
  (without the flag gh refuses the colour codes and writes nothing; w2895 leg D, ffu #257, 2026-11-06). Biscuit's
  gh 2.46.0 has no such flag ("unknown flag"); there the same command without it writes the whole log (w3552).
  Its lines can be megabytes long (a panic's process dump): never `grep -o '.{0,6000}'` on it, which ran for minutes
  twice in w3633. Slice it with a few lines of Python (`t.find(...)`, then `t[i:i+12000]`) from a script in `$TMPDIR`.
  To wait, use `blocked_on` with `ci:Final-Factory/ffu#<n>` and the head, never a poll loop.
  - **A `ci:` wait ends as soon as one leg fails** (w3272), even while the other legs are still queued. When that
    red is a test your PR doesn't touch, and you will merge over it (below), a second `ci:` wait on the same head
    resumes you at once. In w3459 it resumed twice, with all four biscuit runners busy and the Linux legs queued.
    Hand up the fix for the cause, then set `wake_me` for the legs still to run. Read them by job:
    `gh run view <id> --json jobs`.
  - **A `ci:` wake can come while every run is still queued** (w3605, ffu #488 on FF Factory d24c7e7, 2026-11-09:
    three wakes saying "cleared (3 of 3 workflow runs ... still running)"). Read the runs by id before acting; when
    they are still queued or running, set one `wake_me` for about the time they need rather than a fourth `ci:` wait.
- A PR that adds or changes art (`art/`), or the code that draws the image (`crates/ffu-bake/src`, `crates/ffu-render/src`
  and `effects/`, `crates/ffu-client/src/fx.rs`, any `.wgsl`; w3097, ffu #222's baked sky), runs the evidence-gate's `pr_evidence.py --repo Final-Factory/ffu --pr <n>`
  before Ben is asked and before it merges: it wants `Reference capture:` and `Art language:` in `## Evidence`
  (ffu-drive, "Art previews"; w2895).
  A decoder-only change in those paths that draws nothing (w3385: `ktx.rs` refusing malformed files) still trips
  it; it passes with `Reference capture: n/a: <why, 25+ characters>` and an `Art language:` line saying no colours,
  no HDR accent and no bloom change. Run the newest `pr_evidence.py` (`sort -V` over the plugin cache): the merge hook
  refuses an older copy.
- Merge on green: `gh pr merge <n> -R Final-Factory/ffu --merge --match-head-commit <sha>`. "Not mergeable" means
  another PR touched the same lines (now mostly code lists: `Kind` arms, op encode/decode, `SECTIONS`): `git merge origin/main`, keep both sides, push, wait for CI
  again. Never force-push or rebase a pushed branch.
  - **Several rows landing at once outrun a green PR** (w2895 FP.22, ffu #659): it went "not mergeable" after each of two
    green runs (about 40 min each) and took three main merges. Merge the moment you are resumed on green; if refused,
    merge main in and push at once, then read the jobs while the new run goes.
  - **Two open PRs that claim the same row id: the one that reaches main second renumbers its row in the main merge**
    (w6181; w5695's #1177 and #1181). Rename its `docs/rows/<Id>.md` and `docs/oracle/<Id>.md`, change the id in its code
    comments and its PR title, and leave main's files for that id untouched. #1181 landed as M6.11c while #1177 (the Dark
    Star Gate, also M6.11c) was open; #1177 became M6.11d in merge commit 09772ea7.
  - **Check a "keep both" resolution compiles before you commit it** (w2895, #659): two tests appended at one file's end
    shared their closing braces, git kept them once, and the committed merge did not parse. Run `cargo fmt --all
    --check` before `git commit` on a merge.
  - **A PR whose CI queues for an hour behind busy runners goes stale while it waits** (w3487, ffu #428). #428 turned
    CONFLICTING twice after its legs went green: main took snapshot version 13 (#425), then the agent API's new `set`
    ops (#434). Each conflict cost a whole new CI run. Check `gh pr view <n> --json mergeable` (retry while `UNKNOWN`)
    as soon as the run's last non-macOS leg finishes, not only before the merge. When it is `CONFLICTING`, merge
    `origin/main` straight away, rerun the local checks and push. Then force-cancel the old run (above): its remaining
    legs no longer count.
  - When your PR renames or removes a constant (`HOLD_CAP` became `HOLD_MAX`), grep the code main just brought in for
    the old name. Take main's side of the conflict hunk, then substitute the new name.
- **A Windows test red that reads only `error: test failed, to rerun pass -p ffu-server --test dilation`, with no test
  name and no panic, is a shard thread's panic swallowed by `or_exit`** (`crates/ffu-server/tests/dilation.rs:597`). It
  calls `process::exit(101)`, so libtest never prints the captured stderr, and the leak check then lists the
  `ffu-dilation-test-*` folders. On ffu #428 (CI job 128591100218, ffu-beast-3) the red came from a world with no
  Cargo Hold. The same tests passed 5 of 5 on biscuit and the next run went green. A fix at the cause was handed up
  from w3487. Check whether your diff reaches the test's world (`line()` there) before you call it yours.
- A conflict in a feature-gated list (`mod` lines under `#[cfg(feature = ...)]`, as in `ffu-bake/src/lib.rs`) keeps
  each side's `#[cfg]` line, and the check after it builds the crate without the feature too (`cargo check -p <crate>`):
  `--all-features` passes locally while CI's featureless build fails (w2895: ffu #149's merge dropped the `bake` gate on
  `surfaces`, and CI went red with E0433 on `png`).
- **Two PRs that each add a row to a fixed-length array can each pass CI and still break main together** (w3384).
  - ffu-ui's `locale.rs` `WORDS: [[&str; 11]; N]` is such an array. #377 and #379 each added one word and each set N
    from 46 to 47.
  - Git merged them without a conflict, and each PR's CI ran before the other merged.
  - Main then held 48 rows under a 47, and `ffu-ui` failed with E0308 until ffu #382.
  - Before merging a PR that changes such a length, check `git log HEAD..origin/main -- <file>`. If main touched the
    file since your CI ran, check the merge locally first (`git merge --no-commit --no-ff origin/main`,
    `cargo check -p <crate>`, `git merge --abort`); push the merge only with a fix it needed (w7947).
- **A `#[path]` on a `mod` declared inside an inline `mod tests {}` builds on Windows and fails on Linux** (w3384, ffu
  #377).
  - Its path is resolved from a folder named after the inline module (`src/follow/tests/`), which does not exist.
  - Windows resolves `..` from the text alone, so the path works there. Linux needs every folder on the path to exist,
    so CI's Linux `lint` and `check` went red at 7bef972.
  - Declare the module at the file's top level under `#[cfg(test)]`, where the path is relative to the file's own
    folder, and reach it from the tests through `use super::*`.
- **A player-facing row (an FP row, or any row whose output a player sees: a panel, the HUD, the world's look, the
  camera) starts with its design, not its code** (Ben, 2026-11-12, w2895 and w4008: "this is supposed to be a 3d game
  engine"; on FP.21's 32-page picker: "this is supposed to be a professional level game, surpassing ff1"). Its first
  PR is the design: a short `docs/rows/<Id>.md` design, mocks beside FF1's equivalent screen (2 or 3 options where
  the look is a choice), a fresh `ui-critic` report; then `waiting_on_person` for the pick. Code starts after the pick
  and names it (`Picked:`). A fan-out runs only that design step in parallel. Never build or polish on a stand-in look
  (flat tiles, a default button grid) as the product; green CI and two clients that agree are not the bar, FF1 or better
  is (evidence-gate `lessons/design-and-mock-player-facing-work-before-code.md`, UI checklist item 0).
- **A row writes only files of its own, never a `docs/PLAN.md` table line or `docs/ff1-oracle.md`** (w3844, ffu #574).
  Take a row by merging `docs/rows/<Id>.md` holding `in progress: <session> (wNNN)` in a docs-only PR before you start
  (a row PLAN.md does not list: its table line `| <Id> | Task | Passes when | Runs | Stream |` first); finish it by
  replacing that line with `Done (wNNN, ffu #N): ...`, numbers labelled. FF1 notes go in `docs/oracle/<Id>.md`. CI's
  lint (`tools/check_row_docs.py`) fails a PR that adds a PLAN.md table line or any ff1-oracle.md line unless its body
  says `Plan-edit: <why>`. Re-running the main merges of the 91 PRs after ffu #470: 85 conflicted, PLAN.md in 18 and
  ff1-oracle.md in 5, from rows writing "Done" into their table lines and appending notes at one spot (measured).
  - **Open a draft PR the moment you take a kind, op tag or section number** (`tools/row_numbers.py next ... --prs`): a
    number held only in a branch is no claim. ffu #567 committed op tags at 06:40Z and opened at 09:47Z; ffu #566,
    opened at 09:14Z, kept them and #567 had to renumber (w3844).
    w5488 (ffu #1088) did it again: it took section 62 at the start and opened its PR only when the code was done, by
    which time #1082 and #1086 held 61 and 62, and #1085 and #1087 held 63 and 64, so it moved to 65. Open the draft
    at your first commit. Then run `row_numbers.py check --base origin/main --prs --pr <your PR>`: without `--pr` it
    treats the branch as a new PR and names your own section as clashing with any PR opened after yours (#1089 on
    65), which is no clash. `check_row_docs.py check --pr <n>` reads the pushed PR's files, so a fix you have only
    committed locally (a new row's table line moved from docs/PLAN.md into the first line of `docs/rows/<Id>.md`)
    fails until you push it. (`ci_local.sh` no longer runs either: CI runs them in the gate job.)
  - **Run `tools/row_numbers.py check --base origin/main --prs` again right before you merge, not only when you
    claim** (w4272). ffu #810 (alarms, w4264) and #812 (ship hits, w4271) both took snapshot section 28 and merged two
    minutes apart. Each section lives in its own `snapshot/<name>.rs` and `SECTIONS` is sorted at compile time, so git
    merged both clean and main failed three tests (`sections_are_in_tag_order`, a Decode Truncated, a fixture
    BadParam) until #821 moved alarms to 30. A message kind on a stale branch collides the same way: #801's `Fleet`
    took kind 8 while w4272's `ShipHull` waited on a branch; that one showed as a git conflict, a section does not.
  - **A row adds a kind, an op or a snapshot section at its name, never at a list's end** (w3864, ffu #602, #607). The
    shared code lists sit between `// keep-sorted start` and `// keep-sorted end` markers in name order. One variant
    per arm, catch-alls after the end marker. `Kind::ALL` and `SECTIONS` are sorted by number at compile time, so
    hashes and snapshot bytes do not move. A new section gets its own `snapshot/<name>.rs`. The lint
    (`tools/keep_sorted.py`) fails an unsorted list; `--fix` sorts it. Re-running the main merges of the 91 PRs after
    ffu #470: 215 of 487 conflict hunks were two inserts at one spot (measured, w3844).
  - **Merge main with conflicted .rs files by `python3 tools/keep_sorted.py --remerge <files>`**, then
    `cargo fmt --all` and `python3 tools/keep_sorted.py`. It redoes the merge from git's stages, merging each marked
    list by entry name, and keeps both rows' items appended at one end of a file (two tests after the last test of
    the agent `tests.rs`). Two synthetic rows each adding a kind conflicted in 13 hunks; `--remerge` left 0. Four
    real main merges into #602 left 0 each (measured). A hunk it leaves is a real edit-edit conflict: resolve it by hand.
  - **Check every file `--remerge` touched against the PR's own diff; it can merge a file wrongly with no marker
    left** (w3800, ffu #568, reopened by Ben). On a 2-day-old row it doubled `match` arms in `sector.rs` and left a
    `let` at item level and a duplicate const in `ff1import.rs` and `ff1save.rs`. Compare
    `git diff --numstat MERGE_HEAD -- <file>` (the merge against main) with
    `git diff --numstat $(git merge-base HEAD MERGE_HEAD) HEAD -- <file>` (the PR's own); a file whose counts differ is
    rebuilt from `git show MERGE_HEAD:<file>` plus the PR's hunks. Then renumber: `row_numbers.py check --prs` found
    the PR's op tags 30 and 31 given to two other ops on main.
  - **After a merge of main, check the wire frame ids and the keys by hand: neither conflicts in git** (w7683, ffu
    #1531). A branch and main that each add a frame in `crates/ffu-server/src/net.rs` (`pub const X: u8 = N;`) take the
    same next number with no conflict marker, and no build or test failed on it: LEDGER_ASK/LEDGER_VIEW (M7.10) sat on
    CHAT_TO/MARKET_BOOK's 12 and 33, then after a second merge on DRAGON/PING's 43 and 44. Run
    `grep -nE 'pub const [A-Z_]+: u8 = [0-9]+;' crates/ffu-server/src/net.rs | sort -t= -k2 -n` and renumber the branch's
    past main's highest. Keys: re-read `key()` in `crates/ffu-platform/src/lib.rs` (main took U and Shift-U meanwhile),
    and never give a Shift-letter to a letter in `Keymap::default` (`keymap.rs`): the rebindable table takes it with or
    without Shift, so the Shift binding never fires (`the_default_keymap_gives_the_fixed_table` fails on it).
  - **After each merge of main run the PR's own unit tests and the trailer import suite, not only clippy**: rows that
    landed meanwhile move what its tests assume. M1.33 made passive params 0 and 1 their own kinds, so the PR's
    tests' plain passive at param 0 was refused (`NoBuilding` at the second building); newer main asserts (not-live
    list, placed and passive counts) counted the PR's kind as missing. Update a count only by the row's own measured
    delta (5394 + 8 = 5402) and say so in the PR.
  - `git merge ... | tail -2 && git push` pushes after a conflicted merge: the pipe's exit is `tail`'s. Write merge
    output to a file and test `git merge`'s own exit (w3800).
  - **Find the next free row in one call**: `python tools/gate_status.py docs/PLAN.md --prs --free` reads the open and
    merged PRs and prints `free rows: ...` or `free rows: none` (w3560). Without `--prs` it listed M1.24 and M2.16 as
    free on main 8d4444c, though M1.24's live part was open as ffu #429 and M2.16 was held; hand-parsing PLAN.md's long
    rows first cost w3560 about 12 calls (measured). It covers only rows a gate clause names (FP, G1, G2, G5): check an
    R, M0 or P0 row by its own Task cell and `gh pr list --state all --search "<id>"`, since marks go stale (on that
    commit M0.12c, M0.12d and FP.11 still read "in progress" after ffu #413, #414 and #418 merged).
- **A multi-process `ffu-server` test that fails now and then on a shared machine: rule out a full disk first.**
  Grep every child's stderr (`FFU_FAILOVER_LOGS=<dir>`) for `os error 112` (Windows: disk full; Linux `ENOSPC`, "No
  space left on device"), and read the portal journal (`portal_logs`, grep the machine, `disk`) for that time. A child
  that hits it dies, so its peer sees a link that closes right after its hello, or a run that never reaches its end.
  w3374 (ffu #380): two loose chain-takeover failures on lothdesktop came while V: filled to 0. With 19 GB free the
  same test passed 34 of 34 (measured). Only then chase a race.
- A flaky test is fixed at its cause, never by a rerun, a retry or a longer timeout (Ben, w2895). In `ffu-server`'s
  tests a server running free (`--tps 0` to an `--until-tick`) can finish its whole run while the test thread is held
  up: on BEAST one 2.17 s progress read let the peers run from tick 2490 to the end with events still unsent, so
  `peers.rs` saw 93 of 100 (measured, ffu #209). Pace such a server from the test (the peers test's `Gate` lets the
  relays the test owns forward only while it is watching). Prove the fix with a planted stall that fails before and
  passes after, plus a loop of 50.
  - **A native death CI hit once (a segfault or hang with no `ffu: <error>` line): loop it under load, then read its
    minidump** (w5500, ffu `ffu --audio`). On biscuit 1100 unloaded runs of `ffu --audio CancelClick` all passed.
    32 at a time beside 24 busy loops (`timeout 600 sh -c 'while :; do :; done' &`) and a `dd oflag=dsync` writer,
    each run under `timeout -s TERM 30`, failed 5 of 600: 2 SIGSEGV and 3 hangs. Set `FFU_CRASH_DIR` per loop. Build
    the reader with `cargo build -p ffu-crash --features symbolicate --bin ffu-minidump`, then run
    `ffu-minidump <dmp> <binary>`, which names the thread and the frames with file:line. The cause was a
    use-after-free in sdl3 0.20's callback drop, fixed by a pause first (`crates/ffu-platform/src/audio.rs`,
    `impl Drop for AudioOut`). Count the fix by the same loaded loop (0 of 1200), not by an unloaded one. Before
    w5500 a temp path over 107 bytes (`check_temp_leaks.sh` on CI) stopped the crash monitor ("the socket name is
    invalid") and left no dump. Linux now uses an abstract socket name (ffu-crash `native.rs`, `Socket`).
  - **A loose peered shard is a clock too: the test ends it, starts its peer first, and reads its client on a thread**
    (w5234, ffu #998). `peers.rs`'s loose crash test ran A to `--until-tick 500`; a test thread held about 1.5 s
    before the Welcome let A finish and close the client ("tick 500: read tick: failed to fill whole buffer", CI run
    45132750360), or exit before the connect ("actively refused", main 4 of 40 under workspace load). The fix: loose
    shards run `--exit-on-stdin-close` and the test ends them; B starts before the client connects, since a loose A
    alone stops `shard::LOOSE_LEAD` (1024) ticks past B and its disk catches up (`pc-b:5000` then gave "restart is at
    tick 1024, client saw 305"); the client is followed on its own thread, because on Windows a killed server's RST
    throws away the frames the client had not read. Find each window with a test-thread hold per step
    (`tests/support/plant.rs`, `FFU_PLANT_HOLD=<site>:<ms>`), then alternate main's and the fix's test exe under a
    looping workspace suite. Build the workspace tests first (`--no-run`): the runs keep `target/debug/ffu-server.exe`
    open, a build beside them fails with "failed to remove file ... Access is denied", and the "load" ran none (w5234's
    first loaded loop).
  - **A planted stuck disk is a clock too: aim past what its files hold, not a fixed count past the Welcome** (w5220,
    ffu #1026). With `FFU_WAL_PLANT_SYNC_MS=3600000`, `oplog_crash.rs` keeps only the log thread's first batch of
    ticks. On a loaded biscuit runner that batch came at tick 121, after the client's target of Welcome + 30 (tick
    100), so the crash lost nothing ("the restart is at tick 121, the client saw 100: nothing was lost, so nothing is
    tested", CI run 45239538900). The PR it failed on touched no ffu-server code, and the rerun hook (w3784) refused
    `gh run rerun --failed`. So the flake was fixed in the same PR. The fix, `settled_files`, copies the files until two
    copies in a row recover the same tick past the start. The test then follows 10 ticks past that tick, within
    `wal::MAX_LAG`. The RED took two local-only plants together: the `ffu-oplog` thread's first turn 1.5 s late, and
    the test thread held 1.5 s after the Welcome. Then the old test failed the same way: the files held 75 and the
    client followed to 21. A 2.5 s logger delay alone passed, because nothing was written before the kill.
  - **The loop of 50 on a CI runner is `.github/workflows/repeat.yml`** (w3402, ffu #383). It builds once, then runs
    one test target N times in a row and stops at the first failure. Dispatch it with package, target, filter, count
    and os (`gh workflow run repeat.yml -R Final-Factory/ffu -f target=owner_term ...`). A PR that changes repeat.yml
    runs it with its defaults. Keep the filter empty so the whole file repeats: ffu #383's first whole-file pass found
    a second flake, at run 24, that a filter on the fixed tests would have hidden.
    - **A lib unit test (`src/*.rs`'s `mod tests`) repeats with `-f target=ffu_server`**, the lib's crate name with an
      underscore, plus `-f filter=<test name>` (w3751, ffu #522: runs 42541128753 and 42541131259, 50/50 each, `1 passed;
      73 filtered out` per run). Check one run's line says `1 passed`.
    - **`filter` matches test names, never the target's name** (w3681): `-f target=owner_term -f filter=owner_term`
      ran 0 tests per run and passed 50/50. Since ffu #500 repeat.yml fails a run that ran no test; on an older branch
      read the `N passed` yourself.
    - **ffu-lothdesktop-1 and ffu-lothdesktop-2 are one PC, Loth2800** (w3681). Before you read a repeat failure there,
      list what ran on the other runner over the same minutes (`gh run list -R Final-Factory/ffu -L 30 --json
      databaseId,createdAt,updatedAt` and each job's `runnerName`). Run 14 of repeat run 42575114685 failed on
      lothdesktop-2 while repeat run 42573213571 ran `load: 32` copies of owner_term on lothdesktop-1 (07:01-07:26Z,
      2026-11-09; that load itself failed 25 times); the job's passes went from 26-30 s to 82-161 s. A sibling's LOAD
      makes it a loaded result, not an idle one. Since ffu #500 the job prints `copies of <test exe> running on <host>`
      before its runs and on a failure.
    - **That `copies of` line counts only its own build's binary** (w3713): another branch's repeat or a workspace
      `cargo test` job on the same PC reads 0. Repeat run 42607148149 failed (a 2.7 s stall, a 25 s start) with the line
      at 0 while ci job 42607299553 ran the whole workspace test on the sibling runner. List every job on that host's
      runners over the failure's minutes: `gh api "repos/Final-Factory/ffu/actions/runs?created=>$T"` and each run's
      jobs (`runner_name`, `started_at`, `completed_at`).
    - **Before you blame your change for a repeat failure, look for the same assertion in another branch's repeat that
      lacks your commits** (w3713): twenty-kills' "both standbys answer within 60s: [None, None]" failed on ffu #502's
      head and also in repeat run 42614241738 at 07b66a5, which held none of #502's commits (`git merge-base
      --is-ancestor <commit> <sha>` for each of yours), so it came from main's code and got its own request.
  - **A peered-shard stat is counted on one side and its cause on the other: assert across the pair** (w3751, ffu
    #522). `batch_repeats` is counted by the shard that receives a batch, `resent` by the shard that sends it. A
    replica silent past `STUCK_AFTER` (1 s) makes `barrier()` mute the inbox and drop the link. The other shard
    reconnects and resends from the hello's `held`. Between `mute(false)` and `ack_peers()` a batch the muted shard took
    but had not acked then arrives again as a repeat. The per-shard `batch_repeats <= resent` failed on correct runs
    with `[{resent: 1, reconnects: 7}, {batch_repeats: 1, resent: 0}]`; the fix asserts `a.batch_repeats <= b.resent
    && b.batch_repeats <= a.resent`. The plant is two `cfg(test)` hooks: `Replica::hold_acks(shard, key, hold)` and
    `Inbox::pause_after_unmute(d)`. With the old assertion it passed 0/10, with the fix 20/20.
    - **Load the resource the stall comes from.** 16 CPU busy loops on biscuit never tripped it (old assertion 40/40).
      Four `dd if=/dev/zero of=$TMPDIR/burn-N.bin bs=1M count=64 oflag=dsync` loops beside them did (5/30 red, the fix
      0/30 red), because the replica fsyncs every record. Bound each burner with `timeout`, run it under the bench
      ticket, and delete the `burn-N.bin` files after.
  - **A loop that must run on lothdesktop runs locally, with a watchdog** (w3453, ffu #408). repeat.yml cannot pick
    lothdesktop alone (`ffu-windows` covers BEAST's runners too), and on 2026-11-07 two lothdesktop runner loops
    (42410183429, 42410188310) passed every run they reached (9 and 12), then one run each sat silent until
    repeat.yml's 150-minute job timeout cancelled the job; the runner's temp folder was gone, so the cause stayed
    unknown. Build the test exe in your sandbox (`cargo test -p ffu-server --test sim_switch --no-run`) and run it N
    times from a script, each run with its own TMP/TEMP/TMPDIR, stopping a run past 600 s after saving its process
    list and temp folder. It passed 50/50 in a row there, 30-67 s a run (measured).
  - **On biscuit, a test server's plain disk write can stall its tick for 3 s** (w3583, ffu #466). The test was
    `follow.rs`'s `a_follower_rides_out_five_server_restarts`, which waits 3 s for the follower to follow again.
    - The server writes each tick's sector-log (WAL) record on the tick thread with a plain `write_all` (no sync).
      On ext4 (`/dev/nvme0n1p2`), while the kernel throttled a disk full of other jobs' dirty pages (0.1 to 1.7 GB
      dirty, I/O pressure avg10 up to 85%), that write took up to 3024 ms. The Welcome and the ticks after it waited
      with it (measured, probe run 42481375473).
    - The fix puts the test's dirs in `/dev/shm` on Linux (`restart_dir()`). tmpfs pages are never throttled, and a
      killed server still loses nothing it wrote. The 3 s wait is unchanged. Under the same load, the restart test's
      servers then had 0 slow writes in 20 legs against 0 to 6 per leg for other tests on ext4. The test passed 20 of
      20 (runs 42483627761, 42486863162).
    - A probe that writes the test's `--nocapture` output to an ext4 file stalls the test process the same way: one
      leg failed only because of that. Write a probe's output to `/dev/shm` too.
    - How it was found: a `probe/*` branch whose workflow runs the test 20 times beside 6 cold `cargo build`s as load.
      Each leg printed the kernel's TCP drop counters (they never moved, so it was not the network), `Dirty` and
      `Writeback` from `/proc/meminfo`, `/proc/pressure/*`, and millisecond stamps from the server (Hello handled,
      Welcome encoded, any tick or WAL write of 100 ms or more) and from the follower's dial.
    - Before you blame a client for a Linux-only stall under load, stamp the server's tick and its disk writes.
  - **An in-process `Server` in a client test, run free with `ticks: Some(N)`, can end before the test sends** (w3658,
    ffu #472). `follow.rs`'s `build_tests` ran theirs at `tps: 200, ticks: Some(600)`, about 3 s. Under load on biscuit
    the test thread took longer than that between A's Welcome and A's send, so the server had closed, A's follower was
    redialling, and `Follower::send` answered `Err "reconnecting"` (10 of 20 legs of run 42486863162).
    - Fix: `server.set_pace(pace)` right after `Server::open`, store the next pace only once the ops are sent, and raise
      it to the end in a guard's `Drop` so a panicking test thread still lets the server finish and the panic shows.
      A read that waits on the test's own paced server is a liveness wait (`stall::ALIVE`), not a product timeout.
    - Proof: a plant (`FFU_FP11_HOLD_MS`) that holds the test thread before its send. Main failed with CI's exact error
      at 4000 ms; the fix passed at 4000 and 12000 ms, then repeat.yml x50 on ffu-linux and ffu-windows.
  - **`repeat.yml --ref <branch>` tests the branch as pushed, not merged with main** (w3658). Its Linux x50 at the fix's
    first head failed at run 45 on another test's flake (`a_follower_rides_out_five_server_restarts`) that #466 had
    already fixed on main. When a flake fix for a test in the same binary has just landed, merge `origin/main` into your
    branch and push before you dispatch the repeat.
  - **"Every test's servers ended at once" is read from the children's stderr before anyone blames FF Factory or the
    machine** (w3805). `gh run view <run> --log --job <job> | grep -o 'stderr ".\{0,900\}'` prints what each child
    said. Repeat run 42561563725 run 37 (ffu-lothdesktop-1, all four owner_term tests red) looked like a kill; the
    children had exited status 2 with "lost the directory ... ()" beside the test's own "[the machine stalled: a 100 ms
    sleep came back 2.6 s late]", and the other runner's 2 s test took 84 s and 106 s in the same minutes: a machine
    stall meeting a head (259d00b) that lacked #488. FF Factory's daemon.log logs every process it ends or suspends
    ("leftovers: ended", "ci load gate: ... suspended"); no line, no kill. Check the head holds main's newest flake
    fix: `gh api repos/Final-Factory/ffu/compare/<fix merge sha>...<head> -q .behind_by` (non-zero, `diverged`: no).
  - **repeat.yml's `run_minutes` ends a hung run and prints its output** (`timeout -k 30`). The exe pick takes only a
    test build (`"test":true`): run 42454469723 picked ffu-client's `ffu` game binary and ran it for 2.5 h (w3583).
  - **A lone shard takes `--paced` too** (w3437, ffu #405): the plain server's stdin `until T` lines, for a shard with
    no peers and no standby (a standby or a peered shard still refuses it). `gateway_failover` keeps each owner one
    tick ahead of the client (`Proc::pace`). Free at `--tps 200`, a 1 s hold of the test thread let the owner run
    about 200 ticks ahead, so the ticks "after" a kill had been made before it (0 re-subscriptions), or the restarted
    owner's next 150 ticks ran before any op reached it ("own ops ... 0 after").
    - Raise a restarted owner's pace only once the gateway holds its Welcome (`gw.stats().resubscribes != 0`, within
      `stall::ALIVE`). Raised earlier, the owner ticks once before the gateway's subscribe arrives, its Welcome is one
      tick past the client's, and the client waits for a tick the test never allows (10060; seen once locally).
    - A repeat run's RED on BEAST may not reproduce a local plant: main with both 1 s holds failed locally and passed
      10 of 10 on ffu-windows (run 42405135217). Keep the local RED as the proof, and say in the PR which it was.
    - **Senders have a fixed layout in `ffu_sim::ops`, and a tick applies its ops by (sender, seq)** (w3649, ffu #473):
      `EXCHANGE_SENDER` 0, `SEED_SENDER` 1 (`world::demo`'s layout ops at tick 1), `FIRST_CONNECTION_SENDER` 2 (net.rs
      `connection_id`), and `RESERVED_SENDERS` 0xFFFF_FF00 and up (headless's rate and churn senders). The shard
      stamps only `is_connection_sender` ids. Before #473 the first connection was sender 1 too, so its second op at
      tick 1 repeated a seed op's key and the shard ended with `submit: duplicate op` (w3574's flake, 40% of paced
      runs). A server-made op that must apply before players' ops needs a sender below `FIRST_CONNECTION_SENDER`: a
      first try with the seed at 0xFFFF_FF00 sorted it after the clients' tick-1 ops, and
      `world::tests::a_coalesced_burst_equals_its_sum` caught it (796 coalesced, not 800). w3574's pace-to-tick-1
      step in `Followers::run_to` is gone; a test may send ops while a paced `world:` shard is at tick 0.
    - **Commit the fix before a RED run that edits the same files** (w3649). Planting the old value with `sed` and
      restoring with `git checkout -- <file>` also throws away every uncommitted fix edit in that file.
  - **A failover test must not assume an owner stays owner until the test stops it** (w3417). A loaded runner
    can stop a process past the link timeout plus the takeover wait (1 s + 500 ms). Its standby then takes over
    legitimately, and a tell to the standby that lost hits a closed pipe. Check that round as you check a kill
    (fenced old owner, one term, every message once) and plant it with SIGSTOP on the owner
    (`FFU_OWNER_TERM_PAUSE_OWNER_MS`). On failure, quote the child's start line, exit status and stderr tail
    (`Proc::state` in owner_term.rs): CI's temp folder is gone by the time anyone reads the log.
    - **A takeover can come before the test's cut, too** (w3810, ffu #558). In
      `a_standby_cut_off_from_the_directory_majority_never_takes_over` a starved owner was fenced at tick 168, before the
      test cut the standby off at 304, and `run.reach` ended "the run ended before tick 304 (at 167)" (repeat run
      42573210238). Reach the cut with `reach_or_gone`; on an early takeover assert the old owner's exit says fenced and
      check the new owner as usual, and keep "answered while cut off" for a group that still names the old owner. RED:
      `FFU_OWNER_TERM_CUTOFF_STOP_OWNER_MS=6000`, 0 of 3 on the old test.
      The fenced-owner test failed the same way two days later (w3856, ffu #586: repeat run 42647313116, run 42,
      "fenced: ... written nothing to its replica for 7674 ms" at tick 65). Read "written nothing for N s" with both
      standbys' logs: when both bid in the same second and both stay alive, the owner's process was starved. Each link
      has its own keepalive thread, and the test's `stall::note()` cannot see one starved child. **Any owner_term test
      with standbys that calls `run.reach` before its cut has this flake**: reach the cut with `reach_or_gone` from the
      start, and plant it with `suspend_for` before the reach (`FFU_OWNER_TERM_FENCED_STOP_OWNER_MS=3000`, 0 of 3 on
      the old test, 3 of 3 fixed, BEAST).
      Since w3871 (ffu #594) `Run::reach(owner, standbys, target, deadline)` takes the standbys itself, returns `Option`
      and is `#[must_use]`: a test with standbys handles a None as a takeover, and only a test with none (`&mut []`)
      panics there. RED for the last such test: `FFU_OWNER_TERM_CUT_OWNER_STOP_MS=3000`, 0 of 3, 3 of 3 fixed.
  - **The directory's simulated `Group` seeds its rng with `seed | 1`**, so seeds `2k` and `2k+1` are one run (w3849,
    ffu #577). Sweep odd seeds (`(1..600).step_by(2)` is 300 distinct runs). A sim sweep with `set_delay` reproduced in
    seconds an election stall (1,489 ticks at delay 25) that about 30 local process legs did not.
  - **An `Outbox` that must refuse a stale owner wants its term before its first dial** (w3810, ffu #558). The probe
    called `want_term(took)` after `start_as`; the link thread read the fenced owner's hello answer `Holds{held}` first
    and set `acked = held` (B's durable ticks, 304), so `probe.acked() == 0` failed with `stale 1` though nothing reached
    the fenced owner (repeat run 42571646271). Use `Outbox::start_wanting(addr, hello, shard, owner, term)`. RED:
    `FFU_OWNER_TERM_PROBE_LATE_MS=300` between start and `want_term`, 0 of 3.
  - **A link test counts reconnects and hellos from the link it checks, not from the start** (w3629, ffu #482). A
    starved receiver can answer the first hello past `LINK_TIMEOUT` (1 s); the sender then rightly takes it as a far
    end gone and dials again, before tick 1 and before the idle period the test checks. Under 24 busy threads on
    lothdesktop the link-cut test failed 2 of 30 runs so ("out: answer read TimedOut after 1.0162944s"). Take
    `(out.stats().1, inbox.hellos(shard))` once the link that carried tick 1 is up and assert no change after it. A late
    answer is not a silence, so `freeze::silences` does not excuse it.
    - A deterministic RED needs no load: plant a 1.2 s sleep before the first answer's `write_all` in `replica.rs`, or
      `FFU_PLANT_STARVE=<ms>:<ms>:0`. The test-only `freeze::ended` / `freeze::link_ends` record (`#[cfg(test)]`; it
      takes a closure, so other builds make no string) says which end of a link gave up and how; print it in asserts.
    - A test that needs a clock bound only to show "this does not wait" can use a hook instead: `freeze::hold_dials`
      holds every dial of a shard inside `dial()`, and the drop test checks the drops return while all are held.
    - Load leg on lothdesktop: 24 busy-loop threads, frozen test exes (copy the server exe too: integration tests
      start it), under the bench ticket; then `repeat.yml` count 50 on `ffu-windows` for the whole lib and the target.
  - **A test's link `Gate` starts held, not open** (w3633, ffu #454). owner_term's `Gate` began open, so on a loaded
    runner a held test thread let A and B run all 1,200 ticks before `Run::reach` looked: three tests failed within
    65 ms of each other with "the run ended before tick 304 (at 1200)" (CI run 42490882408, Windows). Hold it from the
    start and open it for good only once the owner reached its tick. RED: `FFU_OWNER_TERM_LATE_REACH_MS=8000` (a sleep
    in `Run::reach`) with the gate open failed 3 of 3; with it held, 4 of 4 passed (measured, BEAST).
    - **A new `Gate::new()` holds too.** ffu #474 (w3666) added `b_gate = Gate::new()` and expected it to start open.
      Each PR passed CI alone, but with both on main, B's replica relay was held from the start. The fenced-owner test
      then failed 3 of 3 on m5 ("read Welcome: Resource temporarily unavailable"). ffu #502 (w3713) opens it. Open
      every new gate you don't hold on purpose.
  - **When a PR's head passes and its merge commit fails, two PRs broke main together** (w3713). Bisect with a
    `$TMPDIR` script. For each first-parent main merge between the PR's merge base and its merge, check out that merge,
    merge the PR head into it, and run the one test (about 1 min a step with an incremental build). The first merge
    that fails names the other PR. Then read both diffs for a shared helper whose default one of them changed.
  - **m5 (macOS) has no `timeout`**. A loop script that wraps runs in `timeout` fails every run at once, and that can
    read as a reproduction (w3713 nearly reported a hang in 60 of 60 runs). Use
    `perl -e 'alarm shift; exec @ARGV or die "exec: $!\n"' 300 <cmd>` there. Without `or die`, perl exits 0 when the
    exe path is wrong, and the loop reports passes: w3775 counted 10 "passes" against a mangled path (measured on m5:
    exit 0 without it, exit 2 with it). Check that each run took as long as the test does. CI's macOS runners lack
    `timeout` and `gtimeout` too, and BSD `du` has no `-b`. In a workflow use ffu's
    `tools/ci-runners/run_limited.sh <minutes> <cmd>` (timeout, else gtimeout, else perl; exit 124 on time-out) and
    `du -sk`. repeat.yml died at run 1 with exit 64 on `ffu-macos` until ffu #531.
  - **A fenced owner answers peer links only for its first second** (w3775, ffu #531). After `replica::STUCK_AFTER`
    (1 s) its barrier calls `Inbox::mute`. From then on, a link ends after its hello with no answer, so a probe's
    `stale()` never rises and the probe only redials (`stats().1`). The owner_term probe waited for `stale` alone. It
    passed on m5, where the probe came 0.68 s after the cut, and ran out of budget on the M3. It now accepts a muted
    owner (a reconnect, plus the owner's "peers are turned away" stderr line) and still asserts nothing was acked.
    RED: `FFU_OWNER_TERM_STALL_MS=1500`. A test that waits for a fenced owner's answer must accept both. Main got
    the same wait from w3605's a1f5d0e7 (#488) while #531 was open: merge `origin/main` into a flaky-test fix before
    its proof runs, and read a red repeat against main's newest fixes first (#531's run 37 was #488's cause 8).
    - **Second case, failover.rs `chain_run`** (w3633, ffu #565): at announce step 0 the valve drops the taker's first
      body, the taker mutes after 1 s, and the test waited for `taps[o + 1].answered() > 0`, which a muted taker never
      gives once B's dial comes later than that. CI run 42579387597 hung to the 420 s budget ("2 connections, 0
      answered"; the taker's stderr "acknowledged nothing for 1046 ms; peers are turned away until it does"). It now
      ends on `answered() > 0 || taker.said(TURNED_AWAY)`. RED: `FFU_FAILOVER_CHAIN_SILENCE_TAKER_MS=3000` (the tap
      holds B's dials unanswered from the takeover). The check before you merge a peer-link test: `grep -n
      'answered()\|stale()' crates/ffu-server/tests/*.rs`, and each wait that can meet a muted owner also ends on its
      "peers are turned away" line.
  - **Prove a "fails under load" flake with repeat.yml's `load` input** (w3793, ffu #531): `-f load=workspace` loops
    the workspace tests beside the runs, `-f load=N` loops N copies of the test binary. At the end the job prints
    the load's passes and failures, and each panic with its message. On biscuit, workspace and 8 copies were too
    light: main's old owner_term wait passed 10 of 10 at an unchanged 8.8 s. 32 copies (`-f count=20 -f
    run_minutes=10`) hung it 480 s at run 12 (run 42569590700), and the fix passed 20 of 20 on biscuit and Loth2800
    (measured). Read the load copies' own failures too: they are the same binary under the same load.
  - **owner_term names every child when it runs out of time** (w3713, ffu #502). `Deadline::left`'s panic lists each
    process the test started: its start line, whether its stdout is open, and its last 6 stderr lines. Without
    `FFU_OWNER_TERM_LOGS` the children's stderr goes to a scratch folder. `FFU_OWNER_TERM_LOGS=<dir>` keeps it, and
    repeat.yml sets it only from ffu #502, which names the file per process; never set it for a whole-file run before that (w3775: repeat run 42551313809 failed at `owner_term.rs:1713`, two tests truncating one `owner-stderr.txt`). A file the test reads gets a name per process and test: a shared `owner-stderr.txt` made 8 of
    8 runs of the whole file fail under LOGS.
  - **An owner starved past `TermWatch`'s give-up (3 s) exits "lost the directory at the barrier"**. That is a
    takeover, not a failure: accept it where the test accepts "fenced" (w3681, ffu #500). For a RED,
    `FFU_OWNER_TERM_PAUSE_DIRECTORY_MS` SIGSTOPs the directory group (Unix).
  - **`TermWatch` gives up only on a failed lookup, never on time alone** (w3605, ffu #488). An owner on a stalled
    machine exited "lost the directory ... for 8.05 s ()" with the directory healthy (repeat run 42556327951 run 28,
    ffu-beast-5, "a 100 ms sleep came back 2.6 s late"). The `()` means no lookup of the watch's own had failed: its
    lookup was simply held (a shared `DirClient` lock, a starved thread), and the clock since the last word ran past
    `give_up`. The gate now errs only when a lookup *sent* `give_up` after the last confirmation has failed
    (`WatchState::failed`). Plant: `a_term_watch_whose_lookup_is_held_past_its_give_up_keeps_the_term` in
    `tests/directory.rs` holds `d.watch` past `give_up + lease`; age the bid past the lease or the plant passes
    against the old code. A deadline in a watcher counts from a failed attempt, not from the last success.
  - **A process's last word on a peer link must reach the peer before the process exits** (w3713, ffu #502).
    `Inbox::ack` writes only to the connection open at that moment. A shard acks its peer's last batch and then exits,
    so after a barrier's mute or a reconnect the peer waited in `wait_acked` forever. `Peer::finish` now waits on
    `Inbox::wait_told` until each peer has been written what this shard holds from it. The unit plant is
    `a_shard_that_finishes_leaves_its_last_ack_with_its_peer_even_over_a_closed_link`: 5 of 5 runs failed without the
    wait and 20 of 20 passed with it. A new last message before an exit needs the same delivery check.
  - **An owner stuck past `LINK_TIMEOUT` must go quiet to its peers** (w3418, ffu #454's `Inbox::mute`). A stopped or
    starved owner's link threads kept sending keepalives, so peer shard B stayed linked to it and never took the
    taker's messages ("A took no message from B after its last takeover", failover.rs chain tests). Past `STUCK_AFTER`
    the owner closes its peer links, refuses hellos and sends no keepalives until the replica acks again. Plant it with
    `FFU_FAILOVER_CHAIN_PAUSE_STANDBY_MS`; a local RED may not reproduce on every seed, so keep the repeat.yml x50
    on `ffu-windows` as the proof and say in the PR which it was.
- **A red in a test your PR does not touch is not rerun and does not hold the PR** (w3412, ffu #262). Ben, on ffu #370's
  failover red: "Yes, merge it now; the failing test is unrelated and its fix is a separate request." Name the exact
  failing test and line from the red run, hand up its cause fix (or name the one in flight), and merge on every other
  Linux and Windows check green, with the test and that request named in the PR. First read every job of that attempt
  (`gh api repos/<o>/<r>/actions/runs/<id>/attempts/1/jobs`): a `gh run cancel` also cancels jobs still queued, and
  #262's Linux `hashcheck`, queued 22 min behind busy biscuit runners, was cancelled that way without running: not
  green. Re-run that run's unfinished legs instead (`gh run rerun <id> --failed`), never a merge of main to restart
  it (w7947), and wait for that leg however long it queues.
  - **A leg still queued or running is not green: never merge over the red with one left** (w3790, ffu #546). After the
    first-failure `ci:` wake, #546 merged with Linux `check` and `hashcheck (ffu-linux)` still queued behind biscuit, and
    Ben's orchestrator sent it back to read both legs. Right before `gh pr merge`, list the legs not yet finished and
    merge only when it prints nothing; otherwise set `wake_me` for them:
    `gh run view <id> -R Final-Factory/ffu --json jobs --jq '.jobs[]|select(.status!="completed")|.name'`.
  - **That red stops the workspace `cargo test` step, so your own crate's tests never ran in CI** (w3574, ffu #455).
    In run 42455976949, ffu-content's stale `ff1.rs` test failed on main as well, and CI never reached `ffu-server`.
    The CI evidence for your test is then repeat.yml on its target, 50 runs each on `ffu-windows` and `ffu-linux`. Link
    both runs in the PR, then merge over the unrelated red.
- **`LNK1171 ... (error code: 1455)`, "required to be available in rlib format" or "The paging file is too small" on
  BEAST is the whole machine out of commit (RAM plus page file), not a broken `target/`** (w3421, ffu #396).
  - Each warm workspace build at cargo's default 32 jobs added 14 to 23 GB of commit (32 rustc at 0.7 to 0.9 GB);
    `link.exe` took only 0.3 GB. Unity, Burst and agents held about 61 GB, and the system-managed page file moved the
    limit between 77 and 111 GB within minutes (measured, 2026-11-07, CI run 42394339327).
  - The rlibs it named were whole and the next job built on, so no clean-up follows such a red.
  - Every Windows build step runs through `tools/ci-runners/build_gate.sh` (2 machine-wide named-mutex slots,
    `CARGO_BUILD_JOBS=8`); a new build step goes through it too. Its log line shows the slot wait and the machine's
    commit.
  - Measure commit per runner by sampling `Win32_Process` `PrivatePageCount` and walking each rustc's parents to its
    runner folder (cargo's `@argfile` hides the path in rustc's own command line). Never kill a process to test the
    gate: the harness refuses killing PowerShell; a child that takes the mutex and exits without releasing proves the
    abandoned-slot path.
- **A wall-clock test that counts outcomes breaks on a stall, not on the code** (w3780, ffu #535). Examples of such
  outcomes: stations loaded, drawn or dropped, or entered unloaded. near.rs's camera flight failed three ways on
  BEAST and CI with nothing wrong in the client:
  - frame gaps of 2.5 s and 2.7 s;
  - Welcomes of up to 9.4 s with 0 failed dials;
  - servers at 6.4 UPS, and one 18 s suite run took 441 s.

  A longer timeout does not help, because the outcome depends on how far the clock moved between frames. The fix:
  - **Record the stall in the test's own output:** the longest frame gap, failed dials, the slowest join.
  - **Judge those outcomes only within the code's promise.** Here that is slowest Welcome + longest frame gap <=
    `LEAD_FACTOR * JOIN_FLOOR`. Outside it, print "not judged" with the numbers.
  - **Put the unconditional check in a twin test that steps its own clock:**
    `a_camera_flying_across_world_16_drops_the_stations_it_left_behind`.
  - **Print the numbers in every assert message** (the fleet's JSON). An output filter lost the first failure's
    message, and main's `drops > 0` assert had none.
  - **Look on origin/main for a parallel fix of the same test before you merge.** w3753 landed `MAX_FRAME_STEP` while
    #535 was open. Keep both. The cap stops a stall jumping the camera past stations, but it also shortens the flight,
    so coverage stays a wall-clock measure.
- **BEAST can freeze as a whole machine for 20 to 100 s, and a test's wall-clock wait then runs out with nothing wrong in
  the code** (w3341, ffu #357 probe, ffu #358 fix).
  - It happens when other work on BEAST runs it short of memory and it pages: soaks, extra Unity editors, every
    sandbox busy.
  - On 2026-11-07 four ffu-beast runners stalled for the same 22-23 s at 09:14:47Z. Counters: CPU 100 %, run queue up
    to 65, 6.4 GB free, up to 37,000 pages/s (measured).
  - A new owner's start line took 103 s (CI run 42349485056). BEAST's daemon lost its portal link for about a minute,
    six times, with no ffu job running.
  - The signs:
    - reds in unrelated multi-process tests on several BEAST runners within seconds of each other;
    - an empty start line after `recv_timeout`;
    - 10060 or 10054 on a connection that was healthy.
  - Measure it with `tools/probe_stall.sh <minutes> <dir>` (branch w3341-probe-stall, never merged). It runs a 200 ms
    sleep clock that prints `STALL` for a gap of 1.5 s or more, typeperf every 2 s, and a read of the System, Defender
    and Application logs. Run it as a `shell: cmd` step calling `"%ProgramFiles%\Git\bin\bash.exe"` in 5 matrix copies.
    The same stall time on every copy means the whole machine froze.
  - A wait that only checks that a process is alive (a start line, a client read, `resubscribe_within`, a standby's
    `hold`) uses `stall::ALIVE` (180 s) from `crates/ffu-server/tests/support/stall.rs`. Every wait's panic appends
    `stall::note()`. That is a longer timeout with the measured stall as its evidence, not a loosened claim; never
    lengthen a latency or ordering check this way.
  - Prove it with a planted slow start: an env var makes the Nth child of a kind sleep 40 s before `main`. ffu #358:
    main failed 9 of 9, the fix passed 9 of 9, and then 30 of 30 rounds in 10 copies on BEAST.
  - **A test that a killed parent's children are gone within N s measures the guard, not Windows' exit** (w3694, ffu
    #493). A Job object's kill-on-close end is asynchronous: a process stays listed (Toolhelp, sysinfo) until its last
    thread leaves the kernel, seconds on a stalled machine. `child_dies_with_test` failed once on LothDesktop at 100%
    CPU with the server's own pid still listed 5 s after the kill, though the server was in the job. Check within N s
    that each child is gone or marked `IsProcessDeleting` (`NtQueryInformationProcess(ProcessBasicInformation)` into
    `PROCESS_EXTENDED_BASIC_INFORMATION`, Flags bit 2; `support/kernel.rs` `gone_or_ending`), then wait `stall::ALIVE`
    for the exit itself.
    - Plant a slow exit with a debugger: `DebugActiveProcess`, `DebugSetProcessKillOnExit(0)`, then sleep on
      `EXIT_PROCESS_DEBUG_EVENT` before `ContinueDebugEvent` (`FFU_CHILD_TEST_PLANT_SLOW_REAP_MS`). Main's check failed
      with CI's exact line; the fix passed and still failed a planted missing guard (`FFU_CHILD_TEST_PLANT_NO_JOB`).
    - Put the test process itself in its kill-on-close job before its first child (win32job's safe
      `assign_current_process`, once): every child is then in the job from creation. Assigning each child after
      `CreateProcess` let ffu-server's first act, spawning its crash monitor, start outside the job.
    - FFU allows `unsafe` only in files `tools/check_sim_rules.sh` names, and a new one needs Ben's or lothsahn's word
      (ffu `CLAUDE.md`): CI's lint went red on #493's first push. Put the Win32 calls a test needs in one test-only
      file and ask before pushing; Ben allowed `tests/support/kernel.rs` (2026-11-08).
    - On Unix pass the parent's pid in `FFU_EXIT_WITH_PARENT`: a parent dead before the child read `parent_id()` left it
      watching its new parent for good.
    - A test whose panics append `stall::note()` must call `stall::start()` first, or the note never names a stall.
  - **Give `stall::ALIVE` to every liveness read in the file you touch, and sweep the others** (w3416, ffu #393).
    w3341 changed only the tests that had failed, and the next freeze broke the ones it left. At 16:41-16:45Z on
    2026-11-07, three BEAST runners went red on client reads with 10060:
    - shard.rs's 10,000-tick follower, on the client's default 30 s from `client.rs:128`;
    - `gateway_standby.rs:224`;
    - `sim_switch`.

    Sweep with `grep -rn 'connect_station\|connect_gateway\|Client::connect\|set_timeout' crates/ffu-server/tests`.
  - **A test gateway's own search for an owner is a liveness wait too** (w3526, ffu #439). `Options::default()` gives
    `resubscribe_within` 30 s (`ffu-gateway/src/lib.rs`), counted from the owner's kill. It also covers the test's own
    restart of that owner, a Windows process start with no bound. `gateway_failover`'s kill -9 test failed on BEAST with
    `no owner answered within 30s: connect 127.0.0.1:N: connection timed out` and no `stall::note()`. The port is the
    **dead** owner's: Windows refuses a loopback port with no listener only after about 2 s, and `CONNECT_TIMEOUT` is
    2 s. So the lease had not moved yet, because the test was still starting the new owner. Give the gateway
    `Options { resubscribe_within: stall::ALIVE, ..Options::default() }` and plant a sleep between the kill and the
    restart (`FFU_GATEWAY_FAILOVER_RESTART_MS=40000`). Measured: RED failed in 224 s with CI's exact line, GREEN passed
    in 46 s, and `repeat.yml` ran 50 of 50 on ffu-beast.
    That grep misses a liveness wait set as a literal in a struct's Options: sim_switch's two gateways kept
    `resubscribe_within: Duration::from_secs(60)`, and a 52 s BEAST freeze broke run 43 of a 50-run loop (w3446,
    ffu #406). Also grep `Duration::from_secs` in the Options of every test file you touch.
  - **A `refused == 0` assert that fails while every client of the test followed to the end: count strangers**
    (w3446, ffu #406). On biscuit, run 29 of a 50-run loop of `sim_switch` saw `refused` 11. No client of the test can
    be refused and still pass, because a follower dials once and never retries (`client.rs:132`). So the 11 were
    connections from outside the test, most likely another program still dialling a port the gateway was given
    later (a guess; not proven).
    - Since #406, `ffu-gateway` counts a connection whose first frame is not a gateway Hello, or a Hello that does
      not decode, as `StatsNow::strangers`. `refused` counts real clients only.
    - Plant it with `FFU_SWITCH_PLANT_STRANGERS=<n>` (sim_switch.rs). Without the fix, 11 strangers reproduced CI's
      `left: 11, right: 0` exactly. With it, the test passed (measured, lothdesktop).
    - The gateway logs each refusal's reason (`ffu-gateway: refused ...: <why>`). Since ffu #444 (w3529) a failed
      repeat.yml run prints `grep -nE "refused|ended:|panicked|fenced"` over its whole output (first 80 hits),
      then its last 60 lines, so no probe branch is needed. Before #444 only the `tail -60` was printed, and it cut
      those lines off.
  - **A Windows `.cmd` plant run from Git Bash: call `C:\Windows\System32\findstr.exe` by its full path.** A bare
    `find` there resolves to Git's Unix `find`, so the plant's check never matched (w3446).
  - **Tell a freeze from a code stall before you fix anything.** Read the portal journal (`portal_logs`, journal,
    grep `beast`) for `machine beast: no answer for N s` near the failure. Its times are in -07:00. Then list the
    BEAST jobs of other runs in the same minutes and look for 10060 reds in tests that do not share code (w3416:
    the daemon was off its link from 16:42:25 to 16:45:21Z, around the test's 30 s silence).
  - **Plant the freeze in the server thread**, on a probe branch only. A one-off
    `if step.tick == 3000 { sleep(40 s) }` in `ShardServer::run`'s tick loop reproduced the CI panic exactly:
    shard.rs:383, 10060, 31.5 s on ffu-beast-5. It also catches an in-process server, which an env var on a child
    cannot reach.
  - `gh workflow run repeat --ref <probe branch>` works before repeat.yml is on main, once the probe branch carries
    it: dispatch RED, GREEN and the fix alone in parallel (runs 42394090019, 42394092744, 42394095691).
  - **A GREEN plant leg on repeat.yml shows nothing unless you ask** (w3504, ffu #433). repeat.yml hides a passing
    run's output, so "3 of 3 passed" cannot tell a plant that fired from one that never did. The plant-only branch
    sets the plant's env var in repeat.yml and greps its lines from each run (`grep "deploy_ops: froze\|took the
    shard over outside"`), and the dispatch passes `-f filter=--nocapture` (`$FILTER` reaches the test binary
    unquoted). The RED branch is the same plant with the fix's exception disabled. Neither branch merges.
  - **On Windows a stall that freezes one ffu-server owner looks like a takeover; a freeze of every process does
    not** (measured on BEAST, w3504). Suspending only shard 0's owner for 2.5 s let its standby fence it (`LINK_TIMEOUT`
    1 s plus `--takeover-after-ms` 1000), and the deploy_ops test then saw 10054 from the owner it still asked.
    Suspending every process together for 3 s fenced nobody. So a 10054 after a stall, with "fenced: a standby took
    this shard over" in the owner's stderr, is the failover working. The test must name it, not hide it under a
    longer timeout. Plant it with NtSuspendProcess (Windows) or `kill -STOP` (Unix), in deploy_ops.rs's
    `FFU_DEPLOY_OPS_FREEZE_MS`.
  - The product's own timers (gateway `WRITE_TIMEOUT` 10 s, a 1 s `--takeover-after-ms`, the follower's 5 s read)
    still lose to a longer freeze. The real fix is BEAST's load, which needs Ben.
- **A count a test reads once the far end has the bytes is counted before the write, never after** (w3167, ffu #300).
  `proxy.rs`'s `pipe` did `write_all` and then `fetch_add`: the test's client read its last 4-byte echo and the test
  read `stats()` while the down thread sat between the two, so it saw `(160, 156)` on ffu-biscuit-3. A count that is
  exactly one chunk short, with every byte delivered in order, is this. Plant a sleep right after the write for RED
  (0 of 10 on Windows and Linux, measured); GREEN 10 of 10 and the fix alone 50 of 50 on both. Any counter, flag or
  log line a test checks after the other side saw the data follows the same rule.
- **A gateway or proxy that closes a stream while the peer still has unread data from it loses that data** (w3404, ffu #389).
  - What happened: when a client left, `ffu-gateway`'s `client_reader` called `shutdown(Both)` on the owner's stream, and the session closed it again at once.
  - The shard's reader thread had not yet read the client's last `OP_TAGGED` frames.
    - On Windows its read then failed with os error 10053 and the buffered ops were gone.
    - On Linux the gateway saw "Broken pipe" and the shard "client N dropped: its socket failed".
  - `sim_switch`'s in-flight ops test then saw the last ~5-25 ops never stamped (ops_forwarded 17043, ops_acked 17038).
  - The fix:
    - shut down `Write` only, so the far end reads everything sent and then sees EOF;
    - then read the far end's acks until none is outstanding, it closes, or a cap passes (`drain`, 10 s);
    - only then close the stream.
  - Each half alone still failed 3 of 3.
  - For RED, plant a one-shot stall in the receiving reader near the run's end: from tick T, each reader sleeps once for `ms`. Use `FFU_PLANT_SLOW_OPS=1120:500` at 64 tps, where the senders stop at 1136 and the run ends at 1200. The held ops then wait in the socket while the client leaves, and the reader resumes before the run's end, so a lost op was lost to the close.
  - Measured: main failed 3 of 3 on Windows and 5 of 5 on biscuit; the fix passed 3 of 3 and 5 of 5 planted, then 50 of 50 unplanted in a row on ffu-biscuit-3.
  - A test that loses exactly the last ops a client sent before it hung up is this first.
- A plain `ffu-server` (no shard) at a fixed `--tps` keeps ticking between the test's last read and its kill or check:
  `server.rs`'s kill -9 test ran on past its next `--snapshot-every` snapshot when the test thread was held up 125 ms,
  and recovery replayed none of the client's ticks (ffu-lothdesktop-1, CI run 41921083432; w3109). Start it with
  `--paced` and write `until T` lines to its stdin, one tick ahead of the client, so it is parked at a known tick when
  the test acts (ffu #242; RED with `FFU_KILL9_STALL_MS=300`, GREEN at 300 ms and 2 s, 50 of 50 on Windows).
- **A `--tps 0` server's pace is its disk's**: with `--sync every` (the default) each tick waits on `sync_data`, about
  80 ticks a second on BEAST and 2 on ffu-lothdesktop-1 (measured, w3095, ffu #227). The same test crawls out of time
  on one runner and outruns the test thread on another. Run test shards at a fixed `--tps` with `--sync none` (the
  replica takes `--sync` too since ffu #223), and assert the run had not passed its end when the test acted.
  `failover.rs` does so (`FFU_FAILOVER_TPS`, `FFU_FAILOVER_SYNC`); plant a slow disk (a sleep after `sync_data`) and a
  fast one (no sync plus a held test thread) for RED. `FFU_FAILOVER_LOGS=<dir>` keeps every child's stderr.
- **A `--sync every` shard at a fixed `--tps` can go silent for over 30 s on a loaded Windows disk** (w3168, ffu #302).
  Its tick runs 16 `sync_data` calls, and `ShardServer::run` answers hellos only between ticks. A shard that is alive
  and ticking then leaves a client's Welcome read to time out: `read Welcome: ... (os error 10060)` (shard.rs's kill -9
  test, CI run 42181965847, ffu-beast-2). On BEAST's F: drive, one tick's 16 fsyncs took a median of 5.2 ms when the
  disk was idle and up to 23.5 s with 4 buffered writers loading it (measured). A 10060 means the shard is alive; a
  dead one gives 10054 or EOF.
  - Every test shard runs `--sync none`. Since #302 that flag also skips the snapshots' `sync_all`.
  - A kill of the process loses nothing written through `write()`, so `--sync none` keeps a kill -9 test's claim.
  - For RED, plant a sleep after each synced append past the restart's first tick; it then hits only the restarted
    shard.
  - `tests/shard.rs` writes each child's stderr to `<dir>.stderr-N.log` and prints that log when the test panics.
- The Windows runners have no `pwsh`, and their execution policy refuses `shell: powershell` steps: write probe steps
  in `shell: bash` or `shell: cmd` (w3095).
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
- **A test polls a process on one kept connection, never a new connection per poll** (w3096). Every closed
  connection holds its client port in TIME_WAIT for minutes, and the runners on one machine share its ephemeral ports:
  status polls every 5-20 ms ran BEAST out, so `connect` failed with `os error 10048` (`--connect 127.0.0.1:N: Only one
  usage of each socket address`). Main's `rolling_deploy` and `sim_switch` passed 18 of 50 Windows runs (probe ffu
  #230); with `deploy::ControlConn` (one connection per shard; the control port answers every line on it) BEAST passed
  40 of 40 (ffu #229, measured). A 10048 on a `connect`, not a `bind`, is this. Check: `grep -rn 'deploy::request'
  crates/*/tests` finds none inside a loop. One old `deploy_ops` run left 2280 TIME_WAIT sockets on its 3 control
  ports in 30 s, and 0 with `ControlConn` (w3101, measured by diffing `netstat -an | grep TIME_WAIT` before and after
  a run, grouped by remote address). `deploy::tests::a_poll_holds_one_connection_however_many_requests_it_sends`
  asserts one accepted connection (`Control::connections()`) for 2000 polls (ffu #235).
- **A test's scratch folder or file comes from `tempfile`**, held until the test ends
  (`let guard = tempfile::Builder::new().prefix("ffu-<what>-").tempdir().unwrap(); let dir = guard.path();`; a helper
  returns the `TempDir`, not its path), never a hand-made `std::env::temp_dir().join(...)`: those were never removed and
  left about 18,500 `ffu-*` folders (11.3 GB) in biscuit's `/tmp`, which turned every biscuit job red (w3118, w3119).
  `tools/check_temp_leaks.sh <command>` runs every `cargo test` step in CI on an empty temp folder and fails on anything
  left there; run your test through it locally too (`tools/check_temp_leaks.sh cargo test -p <crate>`; ffu #248).
- **Build a RED variant from a committed fix** (w3526). Commit the fix, then make the temporary RED edit, build it, and
  undo it with `git checkout -- <file>`. On a fix that is not committed yet, that checkout also reverts the fix itself.
- Before writing an ffu fix, list the open PRs on the same files (`gh pr list -R Final-Factory/ffu --state open
  --json number,title,files`): w3096 and w3101 each wrote the same kept-connection helper at the same time, and the
  second had to rebuild on the first (ffu #229, #235).
- **A wire decoder that checks exact lengths takes every form that main and the open PRs send**. Before such a
  decoder merges, list each sender's frame lengths on main and in the open PRs on the same file. Read a trailing flag
  through the decoder, by length, never by byte position (w2895, ffu #280). P0.14b's exact `replica::Hello` and
  `HelloAnswer` decoders first knew only the 4- and 8-byte forms, missing the 16- and 20-byte owner forms. They then
  refused M2.30's trailing `LIVE` keepalive byte from ffu #277 (merged first), and a peer that sent it would have been
  dropped. The fix was `split_live`: strip the flag when `len % 4 == 1`, refuse any other odd last byte, then match the
  lengths. A test then loops over every form with and without the flag, plus a bad extra byte.
- Before blaming your change for a Windows flake, run the same probe on unchanged `main` (a probe PR with main's code
  and the same loop): w3096's #229 looked like it failed 31 of 50, and main failed 32 of 50 the same way.
- `tools/sim_switch.sh` builds sim build A from the working tree, but its planted build B from a `git worktree` of
  `HEAD` (`sim_switch.sh:49`). An uncommitted merge or edit therefore reaches A and not B, so commit before you run it
  (c11bb9a1, w3086).
- To loop one test on the Windows runners, open a draft probe PR whose `ci.yml` runs only that test
  (`cargo test -p <crate> --test <file>`) in N matrix copies: they spread over `ffu-beast*` and `ffu-lothdesktop-*`.
  Set `timeout-minutes: 40`, because a lothdesktop runner took over 25 minutes for 10 peers rounds (w2895, #210).
  Close the probe PR without merging it.
  - The same probe loops on Linux (`runs-on: [self-hosted, ffu-linux]`). Give each matrix leg its own branch through
    `actions/checkout` `ref:`, so RED (main + the plant), GREEN (the fix + the plant) and the fix alone run in one
    probe PR (w3167, ffu #299). Delete the probe branches yourself once it closes
    (`git push origin --delete <branch>`, w6815).
  - The lothdesktop runners carry the same labels as BEAST's (`self-hosted, Windows, X64, ffu-windows`), so 20 copies
    can all land on BEAST's five runners. Use 40 copies to get lothdesktop runs (w3104: 40 copies gave lothdesktop 2 or
    3 of them per round).
  - A loop of runs inside one step under bash `-e` ends at the first failing `cargo test` or `grep` and prints
    nothing about it: put `|| true` after both.
  - Failures on several BEAST runners at the same wall-clock millisecond are a stall of the whole machine, not the
    test. Check `portal_logs` (journal, grep `beast`) for a daemon update or a leftover-process kill at that time
    (w3104: three runs' A shards were released at the same moment).
- **A read timeout on a live owner is a stall, not a move** (w3136, ffu #264). BEAST's four shards once went quiet for
  10.6 s (CI run 42137090708), past `ffu-gateway`'s 10 s `upstream_timeout`. `relay` re-subscribed all 8 stations to
  the same shard and epoch at tick 97 and lost the frame in flight, so `rolling_deploy` saw "left 98 right 97". You
  can tell this case from the log: every station's "re-subscribed from shard N (epoch E, ...) to shard N (epoch E,
  ...)" line names the same shard and epoch on both sides, all at once. The fix keeps the stream unless the route
  moved, and keeps a frame the timeout cut (`read_up`, `Up::pending`). Any follower that reads with a timeout keeps
  this rule. Proof: `an_owner_silent_past_the_upstream_timeout_with_its_lease_unchanged_is_kept` (RED on main),
  then 80 of 80 `rolling_deploy` and 120 of 120 stall-test runs on Windows (probe #265). So a timed-out recv leaves
  a Windows socket readable (measured).
- `ffu-server follow` reads with a **5 s** timeout (`tools.rs`, `follow`), not the 30 s `client.rs` sets at connect. A
  test with followers fails on any client silence over 5 s, and the timeout is never the fix. Find the step that
  makes the silence (w3104, ffu #244):
  - A connect to a refused loopback port holds about 2 s on Windows. So code that dials an address it looked up keeps
    looking the route up while it dials, and drops the dial once the route moves (`ffu-gateway` `open_watching`).
  - A test acting as the operator starts the shards at once, not one after another, while clients wait
    (`sim_switch.rs` `start_all`). Four starts one after another took 4.5 s on a loaded lothdesktop runner.
  - Plant a slow start by setting `FFU_SWITCH_TO` to a `.cmd` wrapper (`@echo off`, `ping -n 3 127.0.0.1 >nul`, then
    `"<ffu-server.exe>" %*`).
  - **A Windows process start can itself take 14 to 17 s** (w3173). `sim_switch`'s four-shard test failed 1 in 50 on
    BEAST with every follower at 10060 because the test's `Command::spawn` of the first next-build shard, right after
    the A shards exited, blocked 13.8 s and 17.1 s inside CreateProcess (2 of 100 probed runs). Every other start in
    those runs took 48 ms or less, 40,598 bare starts in 20 min took 0.44 s at worst, and 7,717 starts right after
    writing fresh 2 MB files took 74 ms at worst (measured, BEAST, debug build). The gateway's own threads ran on time
    throughout, so no ffu code was in the stall. Before blaming ffu code for a switch timeout, probe the test's spawn
    and the gateway's subscribe loop with probes that stamp their own time
    (`eprintln!("@{} PROBE ..", SystemTime::now()...as_millis() % 10_000_000)`), never a timestamper reading the pipe:
    that reader can be starved exactly when the machine stalls.
  - **The stall is Defender's real-time scan queue** (w3182, trace on BEAST 2026-11-06 15:22Z). Defender scans a new
    file when it is closed and an exe when it starts, synchronously in the caller's thread. When other sandboxes
    flood it (cp of a Unity `Library/BurstCache`, a cold cargo build), every scan on the machine waits 9 to 24 s. In
    `sim_switch` three shards closed their tick-256 `snap-*.bin.tmp`, waited 11.0 s, then 1.6 s more, and stopped
    ticking, so the followers hit their 5 s timeout (measured). Trace it without admin: BEAST's
    `Performance Log Users` holds `NT AUTHORITY\INTERACTIVE`, so `xperf -start <name> -on <guids> -f x.etl -FileMode
    Circular -MaxFile 2048` with user-mode providers works (Antimalware-Engine `0A002690-…`, -RTP `8E92DEEF-…`,
    -AMFilter `CFEB0608-…`); `wpr -start CPU` (the kernel logger) is refused. Stop the trace as soon as a run fails,
    because 2 GB holds only a few minutes. `tracerpt x.etl -of CSV`, then pair each Engine `Start`/`Stop` by its scan
    id: an AMFilter `OnClose` event raised in the ffu process itself means that thread is waiting on the scan.
  - **Not every slow start is Defender** (w3182, 2026-11-08). After Ben excluded the runner, player and Temp folders,
    `sim_switch` still failed 3 of 140 on BEAST. A traced 3.35 s start had no Defender event until its
    `BmProcessCreate` (the kernel's create notification), with Defender's scan queue empty and 60 other processes
    starting meanwhile: the hold came before the kernel created the process. Without admin a trace holds no kernel
    events, so it cannot say what that thread waited on. Prove an exclusion took with a probe-file check (200 new exe
    files in the folder; Defender's AMFilter events mark each excluded) against a folder that is not excluded, and read
    what was added from the Defender Operational log's event 5007, which needs no admin. For a kernel trace, send the
    person one admin line that starts `wpr` in memory and stops it when a file appears, and drop that file from a
    watcher on the test's spawn probes (`wpr -start CPU -start FileIO`, a `Test-Path` loop, `wpr -stop`).
  - After BEAST's reboot with a 64 GB fixed page file (w3421), 288 of 288 runs passed with the worst start 1.3 s,
    against 4 starts over 3 s in 140 runs before it (measured, 2026-11-10, debug build), so the admin trace caught
    nothing. A reboot can clear this stall: compare a loop right after one before calling a fix proven.
- **A BEAST-only flake whose runs take 2.5 times their normal time means a loaded machine** (w3173). w3167's three
  `sim_switch` failures ran 54 s against a normal 21 s while w3168's disk-hog writers ran in another sandbox. Check the
  other sandboxes' transcripts (`~/.claude/projects/F--ffw-sandboxes-slot*/*.jsonl`, the tool calls at the failure's
  UTC time) for planted load: hog writers, busy loops, Unity batch builds. A whole-machine freeze shows as many
  processes waking in the same millisecond (four A shards "exited" at one stamp, 11 to 21 s late). A leg that plants
  CPU or disk load breaks other sandboxes' tests, so it holds an exclusive bench ticket
  (`bench_queue.py timed`) like a timing leg.
- **Never create, close and rename a file inside a loop that answers peers** (w3271, ffu #328). The directory
  replica wrote `replica.bin.tmp`, closed it and renamed it inside its election loop. On ffu-lothdesktop-2 one write
  took 0.25 to 2.1 s with `--sync none` (the close is where Defender scans), past the 120 ms election floor. No leader
  settled, and clients read 10060 at directory.rs:277. The fix appends a checksummed record to one file kept open
  (`StateFile`): RED 0 of 40, GREEN 40 of 40, fix alone 96 of 96 on Windows (probe #327). A slow close or rename is
  the first suspect for any Windows stall in a loop that writes state.
- **A loose shard's taken batches are due on its next tick** (w3271, w2895; ffu #329). A test that holds one shard
  until a peer catches up must leave ticks after the hold, or keep the peer at its pace all through. The dilation
  test held A before its last tick, so the credits A took then were due on a tick that never ran ("B's sink took
  nothing", job 128216280042).
- **A loose shard's ack trails what it took by a disk sync: a harness that paces on `taken()` sends its held acks
  first** (w4886, ffu #913, CI run 44696540306). Since w4035 a shard acknowledges a batch only once its inbound body is
  on disk, and only from a later tick (`Peer::catch_up`), while a loose peer at its floor waits for the *ack*. The
  dilation test's B waited on what it had *taken*, so with a slow sync A sat at its floor one short of B's ack and B
  waited for A's tick ("B: its pace: past the deadline", then "shard A has not ended 180s later"). `s.send_held()`
  before every pace wait fixed it. Reproduce such a hang in seconds with `FFU_WAL_PLANT_SYNC_MS=5` (main: 2 of 2 hung;
  fixed: 50/50), not by load: on idle BEAST main passed 200/200. In a load leg, keep each copy's output and cap each
  run (`timeout 150 ... --nocapture > hN-run.log`): w4886's first leg sent its copies to /dev/null, three of them hung
  once, and nobody could say which test it was (a second leg of 2572 kept runs never showed it again).
- **A probe's round logs go in a folder of its own job** (`$RUNNER_TEMP/<what>-${{ github.run_id }}-<leg>`): the ffu
  runners check out with `clean: false`, so a `round-*.log` an earlier leg left in the workspace was read into a later
  leg's summary (w3271, probe #327: 301 ms "a write took" lines came from a planted leg's stale `round-5.log`).
- **Cold Windows builds came from the shared `target/`, not from Cargo changes** (w3271, ffu #328). Every job on a
  runner shares one `target/`, and the old end step ran `cargo clean` past 20 GB. `tools/ci-runners/keep_target.sh`
  removes `target/native` and `target/release` first and leaves a mark that the next build prints, so a cold build
  says whether `target/` was emptied and by which job. Clippy is a job of its own, and the Windows test job has
  45 minutes.
- **LothDesktop under its agents' load runs ffu's multi-process tests up to 24 times slower than BEAST** (w3271,
  measured, job 128193001946: lookahead 228 s against 9 s, peers 137 s against 15 s, at 98-100% CPU with 6 to 8 of
  its 10 agents mid-turn). Every test passed. A slow or timed-out job on ffu-lothdesktop-* is the machine first:
  check `portal_logs` (journal, grep `lothdesktop`) for its CPU and busy agents at that time before you read the
  tests. Ben picked load-gated runners for it (w3271 follow-up).

- **A failover chain test treats the machine's takeover as the kill, for the new owner too** (w3420, ffu #397). Under
  load a standby legitimately fences its owner before the test's kill, and it can fence a new owner before that owner
  logs its first tick (repeat run 42427619319 run 2: "the new owner of A made no progress past tick 171", that owner
  fenced). The progress wait ends when the new owner stops, and a fenced one with a standby after it is read as taken.
  Plant it by pausing the process past the link timeout: SIGSTOP on Unix, NtSuspendProcess and NtResumeProcess on
  Windows (failover.rs's `pause()`, ffu #448, w3564; `FFU_FAILOVER_CHAIN_PAUSE_OWNER_STEP` picks the step). A sleep plant inside one process must stay under
  `LINK_TIMEOUT` (1 s), or it plants a takeover rather than the race you meant.
- **A test relay that dropped a body forwards nothing more on that connection** (ffu #397's `Valve`): passing a later
  body over a gap delivers a stream the product never sends, and the test then chases a bug of its own.
- **A no-progress or out-of-budget panic names every process's tick and state** (w3418, ffu #397, 703a016): B, B's
  replica and each owner of A, not only the one that stalled. `FFU_FAILOVER_LOGS` does not answer this: a passing
  `ffu-server` writes nothing to stderr, so a repeat artifact holds each child's argv line and nothing else, and cannot
  tell a crawl from a hang (repeat run 42450805948 run 6: loose test out of its 420 s budget at "valve passed 580",
  with BEAST at 7 of its 6 agents and its daemon silent 54 s; unexplained). Put the state in the panic.
- **A 50-run loop on biscuit is a regression guard, not proof for BEAST** (w3418): ffu #397 passed 50 of 50 on biscuit
  and on ffu-linux, then failed run 3 of the Windows repeat (42436123492) and run 6 of the next (42450805948).
- **A server's done line `"tick"` already counts a tick it was stopped in; `"ticks_run"` counts only finished ones**
  (w3567, ffu #449). A loose shard logs a tick's inbound in its own files, then waits for its replica in `barrier`,
  which returns at once on stop: its files then hold tick T and its replica only `records_key(T)`. CI read that as
  "B's replica holds 6336 keys, B ended at 3168" (run 42444253430). Check a stopped server's files and replica
  against `ticks_run`, which allows both endings; `tick` failed the fix 6 of 6.
- **A plant that sets a `Valve`'s limit computes it from the valve's own `passed`, under its lock** (w3567). Computed
  from the progress file, the limit raced the running shard and the chain test once passed through it; from `passed` it fired
  6 of 6 (`hold_b_in_its_barrier` in failover.rs, `FFU_FAILOVER_B_STOP_IN_BARRIER=1`).
- **`ff-pr merge` counts a dispatched `repeat` run as the PR's CI** and answers "CI: red" when only that repeat failed
  (ffu #397). When the request's merge rule is the `ci` workflow green on Linux and Windows, check that workflow's jobs
  (`gh run view <ci run> --json jobs`) and merge with `gh pr merge <n> -R Final-Factory/ffu --merge
  --match-head-commit <sha>`; the repeat's result is the request's own done-criterion, reported as such.

## 5. Timing claims

A number is MEASURED only with its machine, build profile, building count and tick count beside it, and under the
bench ticket on FF Factory machines (ffu `CLAUDE.md`, "Timing claims"). `ffu-headless run ... --timings t.csv`,
`ffu-headless phases --start ... --ticks N` and `ffu-headless fpbench` are the timing commands.

- **Time a phase A/B with `ffu-headless parts`, never `crosscheck`** (w6365, ffu #1254). Crosscheck's `ms` is the
  whole run's wall time, with world setup and the FF1 save import included, so ms divided by ticks is not a per-tick
  timing. On biscuit at load 40-72, 20 interleaved crosscheck repeats gave B/A medians from 0.72 to 1.40, with
  min-max spreads of 5-10x (measured). `ffu-headless parts --start ff1:tools/world/ff1-trailer-staging-0.50.0.54.zip
  --ticks 2000 --threads <t> --out <csv>`, run on A and B interleaved with the order flipped every repeat, gave
  step_power 90 µs against 148 µs, with no overlap in 8 repeats (measured). Take each run's median tick per column,
  then the median over runs.

- **`tools/world_range.sh` hangs on a world the shard refuses** (w3739, ffu 551fa2e). `world:N:2:3` makes a sector
  2N+10 tall, and `MAX_SIDE` is 4096 (`crates/ffu-sim/src/sector.rs:80`), so N above 2043 exits at once with
  `world:2048: bad sector size 24x4106` in `n<N>/server.err`. The script's `first_line` then waits forever on the empty
  `server.out`, and the step takes the whole 5 min cap. Check `n<N>/server.err` a few seconds into each step, and pick
  the top N within the cap (2043, not 2048).
  - **Shard or client: read the shard's own tick rate from its snapshot files.** The shard writes
    `world/shard-<tick>.bin` every 256 ticks; 256 divided by the gap between two files' mtimes is its tps. On BEAST the
    shard ran 15.97 tps at N=1280 and 15.00 at N=1408, the same as the client's `slowest_ups`, so the shard was the
    limit, not the client (measured).
  - Run each N as its own tool call or give the background task a total timeout over all steps: a Bash
    `run_in_background` timeout of 600000 is 10 min for the whole leg, and it stopped w3739's five-N run mid-way.

## Checking these skills

`python3 check_ffu_skills.py [--ffu <ffu checkout>]` (beside this file) fails when an `ffu-*` skill names a Unity or
FF1 tool, or, given a checkout, a binary, subcommand, flag, agent method or `tools/` script ffu does not have. Run it
with `--ffu` after changing any `ffu-*` skill or after ffu's command line changes.

`skill-map.md` beside it says, for every ff-agents skill, what to use in an ffu checkout: an `ffu-*` skill, the same
skill (shared), or nothing yet (FF1 only, with the reason). The checker fails a skill the map leaves out, a replacement
that does not exist, and an FF1 skill whose description does not name its replacement. A new ff-agents skill needs a
row there.
