# ffu-build-test: Bench tickets and timing claims

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **Never bypass a refused bench lock or run uncapped/GPU/load work on a `noLoadTests`/`noGpuWork` machine** (w9771,
  2026-12-18: in w9761 worker `8de15579` on LothLaptop stripped `bench_queue.py` out of `timed1.sh` after its exclusive
  ticket was refused and ran four uncapped FFU client runs anyway; LothLaptop went offline ~5 min later). A refused
  bench lock is a hard stop, never advisory, and `sandboxGuard` blocks game/FFU/uncapped/load runs on `noGpuWork`/
  `noLoadTests` machines or after a refusal — even when the brief names that machine. Measure on a permitted timing
  machine (`mcp__machine__timed_place` or hand back to your orchestrator) and scale the numbers, labeling scaled
  numbers as estimates.
- **Idle at most 60 s before a leg, then run whatever the temperature is** (w100053, lothsahn: "Give it 1m max of idle to
  cool on all computers"; [lesson](../../evidence-gate/lessons/settle-your-own-guesses.md#idle-at-most-60-s-before-a-leg-never-wait-for-a-temperature-w100053-2026-12-27)).
  Never wait for a temperature or a quiet CPU past that. Alternate the sides, log temperature and clock per leg (Windows:
  `\Thermal Zone Information(*)\Temperature` and `% Passive Limit`; GPU: `nvidia-smi
  --query-gpu=temperature.gpu,clocks.gr,clocks_throttle_reasons.active --format=csv`) and mark throttled legs.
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
  sets `RUSTC_WRAPPER` to sccache 0.20.1 and `CARGO_INCREMENTAL=0` (BEAST slots do not use sccache, w3764), so a timed edit needs text never built before: one counter across all legs, or sccache answers a repeat from
  its cache. `-Ztime-passes` output comes through sccache unchanged.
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
- **A lean of a few percent can be code layout: control for it before calling it added work** (w9967, after w9902).
  On biscuit, world-ff1 crosscheck at 1 thread, 400 ticks, 24 flipped pairs per row, `final` equal in every pair
  (MEASURED, tickets t00000648-652): ffu#2803 (08781a480 -> 88fa04765) was +3.7% slower at the default release
  profile, but **1.7% faster** with `CARGO_PROFILE_RELEASE_LTO=fat CARGO_PROFILE_RELEASE_CODEGEN_UNITS=1` on both
  sides; the same branch with only one constant changed (`INDEX_MIN_LEN = usize::MAX`) was +0.24% at the default
  profile and +2.1% under fat LTO. Same source, same work, and the sign flips with the build profile: that size of
  gap is layout. Step 7 (30faf7c74 -> e027d5a61) stayed +2.4% under fat LTO (+3.4% default), within the swing layout
  alone produced here, so it is not proven to be work either. The control: build both sides again under fat LTO +
  codegen-units 1, and one output-identical variant of B (a constant or a no-op edit); a lean that flips or moves by
  its own size across them is layout. Build every side in the same checkout path (the ffu slot), so embedded paths
  match.
- **Profiling ffu on biscuit without `perf`** (w9982, 2026-12-19). `perf record` and `perf stat` give nothing there:
  `kernel.perf_event_paranoid` is 4 and a worker has no sudo ("no new privileges"), so there are no hardware counters
  (cycles, icache misses, frontend stalls); only a person's admin act lowers it. Two routes need no root:
  - Self and inclusive time: an `LD_PRELOAD` SIGPROF sampler (`setitimer(ITIMER_PROF)` at ~1 ms, record RIP plus glibc
    `backtrace()`, the `/proc/self/maps` lines once), symbolized with `addr2line -f -i -C` (inline chains) and `nm -C -S`
    (out-of-line names; DWARF outer names differ between builds). Write one file per pid: `crosscheck` forks a
    crash-monitor child that otherwise overwrites the sim's samples. It adds about 1.5% to a run. w9982's sampler,
    symbolizer and hot-loop scripts are in attachment att_7g48kyhpkrt6 (`scripts/`).
  - Instruction counts: valgrind's callgrind unpacked from the apt package (`apt-get download valgrind`,
    `dpkg-deb -x <deb> <root>`, `VALGRIND_LIB=<root>/usr/libexec/valgrind <root>/usr/bin/valgrind --tool=callgrind
    --cache-sim=yes --branch-sim=yes`). Ir is exact; its I1 misses and mispredicts are a simple model, label them
    SIMULATED. world-ff1 at 1 thread, 400 ticks took ~40 min per build; run it under a shared bench ticket, since counts
    are not times.
  - Check Ir before blaming a code change. Step 7 (30faf7c74 -> e027d5a61) was +4.1% slower with `sync_cell`'s
    instructions and Ir identical (77,380,761,121 both, MEASURED); ffu#2803 was +3.4% with whole-run Ir +0.09%. In
    both slow builds the hot `targets_seen`/`within_box` loop inlined in `sync_cell` starts at byte 0 of a 64-byte
    line and its back-edge `ja` straddles the next line, and that loop alone took ~75% of the gap. Equal Ir plus a
    moved hot loop is layout (the line-crossing cause is a guess without counters).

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
