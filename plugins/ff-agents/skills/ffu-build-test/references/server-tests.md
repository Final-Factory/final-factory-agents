# ffu-build-test: ffu-server and multi-process tests

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **An end-to-end test against a `--paced` server finishes the pacing before its first assert** (w3687, ffu #494). A
  follower thread blocked on the paced shard keeps a `std::thread::scope` open, so a failing assert before
  `server.pace(n)` waits on that thread: the RED run of `a_malformed_op_is_dropped_and_counted_and_every_client_follows_on`
  took 722 s to fail. Receive what you need with `recv_timeout`, call `pace`, join the followers, then assert: RED then
  failed in 2.18 s (measured, lothdesktop).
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
- **To reproduce a stall flake on BEAST, suspend one child process at a time, not the whole tree** (w3842). Stopping
  station_move's whole process tree for 1 to 25 s passed every time (the gaps were even). Suspending single children
  (`NtSuspendProcess` through ctypes, a 5 to 8% chance per child every 0.5 to 1 s, 1 to 6 s each) left two of the
  three directory replicas silent together. The owner then gave up on the first seed: "lost the directory at the
  barrier of tick 244". The cause was an owner giving up although no standby held its world (`TermWatch::gate`'s
  `handed`, ffu #573).
- **A Windows test red that reads only `error: test failed, to rerun pass -p ffu-server --test dilation`, with no test
  name and no panic, is a shard thread's panic swallowed by `or_exit`** (`crates/ffu-server/tests/dilation.rs:597`). It
  calls `process::exit(101)`, so libtest never prints the captured stderr, and the leak check then lists the
  `ffu-dilation-test-*` folders. On ffu #428 (CI job 128591100218, ffu-beast-3) the red came from a world with no
  Cargo Hold. The same tests passed 5 of 5 on biscuit and the next run went green. A fix at the cause was handed up
  from w3487. Check whether your diff reaches the test's world (`line()` there) before you call it yours.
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
- **A wire decoder that checks exact lengths takes every form that main and the open PRs send**. Before such a
  decoder merges, list each sender's frame lengths on main and in the open PRs on the same file. Read a trailing flag
  through the decoder, by length, never by byte position (w2895, ffu #280). P0.14b's exact `replica::Hello` and
  `HelloAnswer` decoders first knew only the 4- and 8-byte forms, missing the 16- and 20-byte owner forms. They then
  refused M2.30's trailing `LIVE` keepalive byte from ffu #277 (merged first), and a peer that sent it would have been
  dropped. The fix was `split_live`: strip the flag when `len % 4 == 1`, refuse any other odd last byte, then match the
  lengths. A test then loops over every form with and without the flag, plus a bad extra byte.
- Before blaming your change for a Windows flake, run the same probe on unchanged `main` (a probe PR with main's code
  and the same loop): w3096's #229 looked like it failed 31 of 50, and main failed 32 of 50 the same way.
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

## Ports (moved whole from SKILL.md, w100098)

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
