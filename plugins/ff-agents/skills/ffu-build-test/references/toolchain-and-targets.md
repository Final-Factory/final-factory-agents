# ffu-build-test: The toolchain and cargo targets

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
  # CARGO_TARGET_DIR is your slot's (ffu-slot where); no slot free: wait asleep for one (SKILL.md, section 1), never "$TMPDIR/ffu-target"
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
  such a target (cap 0). With no slot free, wait asleep for one (SKILL.md, section 1); `$TMPDIR/ffu-target` is only for a machine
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
- **Never delete an ffu slot's checkout or target, and run `ffu-slot release`, as its own command, once your work is pushed** (w3764): the target
  is the next worker's warm build; FF Factory's clean-up caps it at 16 GB (incremental first) and drops a slot's target
  after 7 days unheld (rule `ffu-slot-target`, ff-factory docs/ffu-sandboxes.md). When a held slot is
  freed, and where its unpushed work goes: [slots.md](slots.md). sccache: biscuit slots use it (w8705, above); BEAST slots do not (0 Rust cache hits, measured, w3764).
- **Delete your temp-folder targets and clones before DONE** (Ben, 2026-11-08, w3686: "Please address this problem with a harness
  update so you're cleaning up after yourself"). On 2026-11-08, cargo targets were 19% of the 102.6 GB in V:\ffw\tmp
  (measured). Once your PR is merged, or before a long wait you will not build through, run
  `rm -rf "$TMPDIR/ffu-target" "$TMPDIR/ffu-target-main" "$TMPDIR/ffu"` with every path written out, so it asks nobody.
  Delete each leg's output folder the same way. Before that, publish anything your report links.
  ([lesson](../../evidence-gate/lessons/clean-up-after-yourself.md))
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
