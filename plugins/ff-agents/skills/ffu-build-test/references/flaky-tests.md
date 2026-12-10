# ffu-build-test: Flaky tests: rule out a full disk, then fix the cause

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
