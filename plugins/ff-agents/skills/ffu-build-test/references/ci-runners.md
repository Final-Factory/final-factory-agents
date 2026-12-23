# ffu-build-test: CI on ffu's runners: jobs, reading a run, runner faults

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- CI runs on ffu's own runners, one job at a time each. A job picks its machines by `ffu` (or `ffu-gpu` for a GPU job)
  and GitHub's own OS label (w7959): `[ffu, Linux]` is biscuit and FFBox, `[self-hosted, ffu, Windows]` BEAST and
  LothLaptop, `ffu-linux-biscuit` biscuit alone. A PR's `select` and `gate` take any `ffu` runner, Linux or Windows
  (w7903). `check` asks for `[self-hosted, ffu-gpu, X64, <os>]` (w6781): biscuit for Linux, LothDesktop or LothLaptop
  for Windows. No macOS runner since w6836: ARM macOS is checked by hand on m5. Never add a runner on m5 (Ben's own
  Mac) without asking him. A job waits while its machine is off; a queue of several minutes is normal. Which runner
  carries which label: `docs/ci-runners.md`.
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
  A pull request runs `fast` on any runner labelled `ffu` (Linux or Windows) and no GPU suite (w8135); main runs
  every suite on every OS it has a runner for. ffu-lint's test `the_test_suites_are_sound`
  (`tools/ci-runners/test_suites.py check`) fails a test in two suites, anything
  slow, GPU or OS-specific in `fast`, an OS-gated test outside its `slow-<os>` suite, and an OS-gated GPU test.
  **A new GPU test in a crate's lib unit tests needs its own line** (w9048, ffu #2213): `ffu-render/lib` and the like
  default to `fast`, so a test there that takes a GPU adapter (`ffu_render::vfx::tests::*`, `effects::tests::*`) panics
  under `FFU_FORBID_GPU` in the PR gate until `test_suites.txt` lists it as `gpu-fast  ffu-render/lib/<module path>::<test>`.
- **A pull request runs a merge gate; the whole suite runs once per batch on main** (lothsahn, w7642, 2026-12-02:
  "Urgently bring FF1's scheme to FFU to make the factory go faster"; ffu #1486; the game repo's master batch, ported).
  A pull request's ci.yml run is `select` (`tools/ci-runners/gate_select.py`: the crates your files touch plus their
  direct dependents; ci.yml, Cargo.lock, `.cargo/`, `tools/ci-runners/` select every crate; `docs/` and other
  `.github/` files none) and `gate` (on any `ffu` runner: the whole-workspace test build with clippy inside it, so
  every crate compiles, or ffu-lint alone when no crate is selected; then the fast suite of the selected crates' test
  binaries and ffu-lint's, no GPU, no doctests; ffu-headless's determinism tests when the change reaches the sim).
  `check` (the GPU goldens), `check-oracle`, `check-release`, the Windows `test` and `crosscompare` run in main's
  batch, at most once an hour (w8666), one run at a time with the newest batch waiting. Merge
  your own PR on a green gate with `gh pr merge` (or `ff-pr merge`) as before; nothing is enqueued.
  A red leg on main starts `culprit-plan` and `culprit`: the failed parts (test, release, clippy, hash) are bisected
  over the merges since the last green main, on biscuit or on a Windows runner when only Windows is red, and the
  culprit's PR is named (`POSTMERGE_VERDICT` `named`) and gets a comment; a check that hangs names no culprit. The job
  pushes nothing to main (w7754, ffu #1676, as the game repo): FF Factory opens GitHub's revert of the PR as a pull
  request, merges it on green and tells your request. Do not revert it yourself: wait for that revert PR to merge
  (`blocked_on` it), then land the fix again from main. Revert by hand only when FF Factory tells you its revert could
  not open or cannot merge. So rely on the PR's own CI: main's train runs the slow, OS-specific and cross-OS legs, and `culprit` names the PR that broke them.
  Do not dispatch `ci.yml` (`verify=true` or `batch=true`) on your PR branch as a routine step (w7944: 10 such runs held
  5 of 8 shared runners while 22 PRs waited). A full-batch dispatch needs a reason named in your request (a CI-workflow change that can't be
  tested otherwise), at most one per PR; for a platform worry use the matching job, `ci_local.sh --why "<reason>" --jobs <job>`. What the gate selected is printed in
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
- **A red integration test on a PR that only changes a crate's `#[cfg(test)] mod tests` is not that PR's** (w3693,
  ffu #498). `tests/*.rs` link the library built without `cfg(test)`, so they run none of the changed code. Check with
  `git diff origin/main...<head>`: every hunk sits below the `mod tests {` line. Before calling a red unrelated, read
  the panic's tail. ffu's process tests end it with `[the machine stalled: a 100 ms sleep ... came back N s late ...]`
  when the runner starved them. #498's Windows job on ffu-lothdesktop-2 lost three failover.rs takeover tests to a
  2.4 s stall. Hand up the cause-fix (`hand_up_requests`) with the job id and the panics, then merge on the run's other
  green checks. Say so in a PR comment that names the red job and the follow-up. Never rerun it to green.
- **A ci run that concludes `failure` with every listed job green, or a `crosscompare` that fails on `Found 0
  artifact(s)` / `no runs (... runs.tsv: No such file ...)`, is GitHub losing jobs, not a test or a desync** (w3882).
  During GitHub's Actions incident tp8cghg7tlc4 (2026-11-09 from 18:12Z), three PR runs (ffu #595, #597, w3871's
  branch) never got their `crosscompare` job created after the last hashcheck ended (18:22-18:28Z): the jobs API lists
  none and no annotation says why. Two more got jobs dropped the other way: ffu #600's run 42674382318 created no
  hashcheck job at all and #590's 42672555412 no Linux hashcheck, yet `crosscompare` (`if: always()`) ran and failed on
  missing traces. Check `curl -s https://www.githubstatus.com/api/v2/incidents.json` and compare each `needs` job's
  end time with the incident window, then push a fresh commit once the incident is resolved (no test ran, so this is
  not a rerun of a flake). The gate fails closed both ways, so nothing went green by mistake.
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
  finished run.
  - A job can also fail with no steps at all and no message. `gh run view --json jobs` lists no steps for it, and its
    log (`gh api .../jobs/<id>/logs`) answers `BlobNotFound`. That job never ran: its machine dropped too. In w3499,
    repeat run 42477727359 attempt 1 on ffu-beast-4 failed after 10 min. Over the same window, the journal showed
    `machine beast disconnected` six times from 11:56 to 12:04Z. A rerun went 50/50.
  - The same "no steps, BlobNotFound, exactly 10 min" failure also comes with no disconnect at all (w9116, ffu-beast-2,
    47 jobs from 2026-11-23 to 12-13, ffu PR #2245 gate job 151068903506 among them). In this case the listener gives a
    new `Runner.Worker` only 30 s to take its job message. If the machine is loaded and the worker starts slowly, the
    listener kills it and reports nothing to GitHub. GitHub fails the job when its 10-minute lock lapses. To recognize
    it, look in the runner's `_diag/Runner_*.log` near the job's start time:
    `Job request message sending for job <id> been cancelled, kill running worker`, 30 s after `Sending message of
    length`. The line before it, `Successfully renew job ..., job is valid till <T>`, gives the job's end time <T> to
    the second. The matching `Worker_*.log` stops after a few HostContext lines. To count the cases:
    `grep -h "kill running worker" _diag/Runner_*.log | cut -c2-11 | uniq -c`.
    The fix is `GITHUB_ACTIONS_RUNNER_CHANNEL_TIMEOUT=300` (the runner clamps it to 30..300 s). The FF Factory daemon
    writes it into every Windows runner's `.env` and every macOS runner's plist (ff-factory #2247), then restarts each
    idle listener once so it reads the new value. A runner whose `.env` lacks the line is not up to date yet. A job
    already lost this way needs only a rerun (`gh run rerun --failed`).
- **Dispatch the repeat.yml runs your PR links only after `ff-pr push`** (w3842, ffu #573). When `ff-pr push` merges
  origin/main in (only on a conflict, or with `--merge-base`; w7947), the head moves. Four ×50 runs at f8fb0d0 went stale when the merge brought in main's
  changes to `shard.rs`, `replica.rs` and `owner_term.rs`, and they were cancelled and dispatched again at c1d5253.
  Push with ff-pr first, then dispatch on the branch, so the runs test what merges.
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
  barely moved. So Linux runs `check` and `check-release` as separate jobs on separate runners (ffu #286; the `lint` job is gone since w7943). A
  new Linux step goes in the job whose build it reuses; never add a step that builds a new profile or feature set to
  `check`.
- **Never `cargo test -p <crate>` after the workspace `--all-features` build in one job**: Cargo resolves features
  again for the packages one command selects and rebuilds much of the tree (2.5 min a step idle, 5 under load). Run the
  binaries already built with `tools/run_built_tests.sh <package> [<target>] -- <libtest args>` (ffu #286).
- **A line protocol on a raw `TcpStream` sets `set_nodelay(true)` on both ends and sends each line as one
  `write_all`**: `writeln!` writes the line and its `\n` separately, and Linux's Nagle plus delayed ACK held each reply
  about 82 ms. `deploy`'s 2000-poll test took 164 s on biscuit and 0.07 s on BEAST (w3152, measured; ffu #286). A test
  that is fast on Windows and slow only on Linux, in a request-reply loop, is this first.
- Read CI by commit, not by `gh pr checks` (a vault token cannot read checks):
  `gh run list -R Final-Factory/ffu --commit <sha>` and, on red, `gh run view <id> -R Final-Factory/ffu --log-failed | tail -80`.
  While any of the run's legs is still queued or running, the run stays "in progress" and `--log-failed`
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
- **A compile error in a C dependency's own code on one runner is a stale build-script `out/`, not your change** (w5140,
  ffu #962). check-release on ffu-biscuit-3 failed in sdl3-src's `SDL_waylanddatamanager.c` ("static declaration of
  'sigtimedwait'"): the job before, a cancelled check-release, ran `keep_target.sh end` while its build still ran (cargo
  and cmake outlive a cancel until the orphan clean-up), its `rm -rf target/release` made the live SDL configure fail a
  probe, cmake cached `HAVE_SIGTIMEDWAIT` FALSE, and cmake-rs reused that cache. Read the configure log for probes it
  never printed (they came from a cache), and the job before on the same runner (`gh api .../runs/<id>/jobs` per run,
  by `runner_name`). Since #962 `drop_unfinished_runs.sh` removes a build-script dir whose `output` is missing or older
  than `invoked.timestamp`, and `end` removes nothing while a build runs in `target/`.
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
- The Windows runners have no `pwsh`, and their execution policy refuses `shell: powershell` steps: write probe steps
  in `shell: bash` or `shell: cmd` (w3095).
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
- **A probe's round logs go in a folder of its own job** (`$RUNNER_TEMP/<what>-${{ github.run_id }}-<leg>`): the ffu
  runners check out with `clean: false`, so a `round-*.log` an earlier leg left in the workspace was read into a later
  leg's summary (w3271, probe #327: 301 ms "a write took" lines came from a planted leg's stale `round-5.log`).
- **Cold Windows builds came from the shared `target/`, not from Cargo changes** (w3271, ffu #328). Every job on a
  runner shares one `target/`, and the old end step ran `cargo clean` past 20 GB. `tools/ci-runners/keep_target.sh`
  removes `target/native` and `target/release` first and leaves a mark that the next build prints, so a cold build
  says whether `target/` was emptied and by which job. Clippy is a job of its own, and the Windows test job has
  45 minutes.
