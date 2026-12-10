# editor-ops: Long background runs and building

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Long background runs (player builds, paired audits, multi-minute test jobs)

Keep ownership until every run reaches a terminal state; the user must never have to ask for the
verdict. In Claude Code, arm a Monitor that reports phase changes, periodic progress, and every
terminal state. In Codex, use its native wait tool when the job exposes one; otherwise poll in
the active turn with bounded waits of at most 60 seconds. After each wait, inspect both the phase
and terminal signals (`verdict`, `error`/`Exception`, build failure, process exit), report useful
progress, and wait again until completion or a concrete blocker. Do not end the turn merely
because a background command is still running.

A completion notification alone is insufficient for long silent phases. A single phase can take
20 minutes, so provide a progress heartbeat about every three minutes with the current phase and
the underlying log's last meaningful line. Silence must not be able to mean that the process
crashed.

**Start any build or `unity-slot run` in the background with `timeout` 7200000** (w3852, w3845 on biscuit, 2026-11-09).
Claude Code kills a `run_in_background` Bash task at its default 30 minutes, and the time spent waiting in the slot
queue counts: `run_build_multiplayer_audit.sh --build-only` queued 24 min for biscuit's single Unity slot and was killed
just after the grant, costing ~30 min and leaving a stale `Temp/UnityLockfile` to delete before the retry.
No task runs past 2 h (7200000 is the most it takes), and the queue still counts: w4488's player build on LothDesktop
queued 1 h 50 min and was killed 10 min into the build (2026-11-17, r290). **Where the queue may be long** (`unity-slot
status` shows others waiting), start it as `unity-slot run --detach [--log <file>] ... -- <command>` (w4740,
ff-factory#1035): the wait and the run go on in a process of their own and it prints a job id at once; then
`unity-slot wait <id>` in a background task follows the log and exits with the command's code, and is simply run again
if that task is cut off. The job keeps your session, so `ff-leftovers end` still ends it.

**A build that dies with broken pipes was stopped for a bench turn, not flaky** (w7251, LothDesktop, 2026-11-30). A
`build_player.sh` run whose shared ticket had ended went on without one. When another worker's exclusive timed run
took the machine, FF Factory killed the build (w1860). Its log then read like a crash:
`Unexpected transport error from import worker ... code=10054`, `Backend did not emit BuildFinishedMessage`,
`Pipe is broken`, `Verification player build failed`, `build-failed`. I called it an infrastructure flake before the
orchestrator's `[bench turn]` message said otherwise. Read that message and `python scripts/bench/bench_queue.py
status` before you call a build flaky. Delete the leftover `Temp/UnityLockfile` once `mcp__machine__unity status` shows
no editor on the project, then run the build again under `unity-slot`.
**A visual PR's `pr_evidence` needs clips from a built player, so start the player build of the PR head as soon as it is
committed.** On w7251 the bench queue held that build about 3 h behind a timed run, after CI was already green.

**Stopping a background task does not stop what it started** (w3198, lothdesktop 2026-11-06). Claude Code's
`TaskStop` on a `run_in_background` Bash task that runs a looping script (a sweep launching one player per leg under
`timeout ... player_slots.py launch`) left the loop and its players running: after two restarts three sweeps drove one
pool slot, and the data was void (`fleet.mark` answered 30, `fleet.survivors` later 60 marked). `ff-leftovers list`
did not show the orphaned players, whose launcher had died; `player_slots.py mine` did. So:
- give a looping script its own stop (a stop file it checks each leg) or let it finish; never restart one over itself;
- after any `TaskStop`, read `player_slots.py mine` and the command lines naming your script
  (`Get-CimInstance Win32_Process`), and end what is yours (PowerShell `Stop-Process` on your own pids; the Bash hook
  refuses `Stop-Process`);
- a script that picks "my player's pid" refuses when `player_slots.py mine` lists more than one, never takes the first.
- a `run_in_background` task stopped at its own time limit (the "killed" notice) is the same case (w3777, BEAST
  2026-11-08): its `bash run.sh` load-and-dump loop ran on, the restarted loop shared one editor and one
  `dev_loadsave.trigger` with it, and two different saves dumped to one identical file (flajoBig20 and justinAuto both
  `grids=726`). Before restarting, look for the old loop (`ps -ef | grep <script>`) and end it; give a multi-save editor
  loop a `timeout` of 3600000 or more from the start (the 600000 default stops it mid-run).

**A timed-out synchronous `execute_code` build may still be running.** A long call that times out
has been seen to leave the build running and produce repeated invocations and completion markers.
Do not assume the timeout cancelled the work. Schedule the build once from an
`EditorApplication.update` callback instead. The callback must remove its own delegate before
starting the build, and task-owned persistent `scheduled` and `started` guards must make a second
submission a no-op. After a timeout, inspect those guards, the existing job state, and the build
output or result marker before deciding what happened.

## Building

**A successful result label is not sufficient.** Accept a native player build only when
`BuildReport.summary.result == Succeeded` **and** `summary.totalErrors == 0`; inspect the
reported C# and Burst diagnostics as well. A guarded completion marker proves only that the
build method returned. Preserve any rejected artifact and its diagnostics, recover the exact
project editor/JIT using the existing ritual when indicated, and rebuild before live testing.
See [the observed false-success build](../../project-memory/memories/build-report-success-with-errors.md).

Before transferring or launching a build, also check that its
`StreamingAssets/EntityScenes/` contains the main SubScene's `.entityheader` and
`.0.entities` files (resolve the GUID from `Assets/Scenes/main/EntitySubScene.unity.meta`).
`scene_info.bin` alone is an incomplete package, even with zero build errors and
`CleanBuildCache`. Preserve it; force-reimport the SubScene through the pinned editor and
rebuild into a fresh output, then repeat the file check and a real startup. Never repair a
new player by copying baked scene data from an older build. Give every startup retry a fresh
audit identity, including retries that never loaded a world.

**Run a build from the player slot pool, never where it was built.** Windows Firewall keys its
rules on the exe path, so a player started from a new folder (a sandbox's `Builds/pilot`, a temp
output) stops at the "allow finalfactory.exe?" prompt. `python scripts/nightly/player_slots.py
launch [--detach] <exe|folder|.app> -- <player args>` mirrors it into an allowed slot path and runs
it there (On a worker-root install (LothDesktop since w576) each sandbox slotK has its own two player folders, `players/slotK-0` and `slotK-1`: `launch` picks them from the sandbox it runs in, and `--peer 1` puts a same-build client in `slotK-1` (project-memory `feedback-built-players-run-from-the-slot-pool`).); bash scripts source `scripts/nightly/player_launch.sh` and use
`"${FF_LAUNCH[@]}" "$PLAYER" -- …`. The audit, feel and bench scripts and `ffnightly.py` already
do (project-memory `feedback-built-players-run-from-the-slot-pool`).
Each slot path is allowed once per machine by the worker install's firewall step: `player_slots.py firewall` checks
them, and a launch warns on a path no rule names. Any listener you start (w1742, lothsahn: "nodejs is triggering the
windows firewall") binds 127.0.0.1, and node runs from PATH (the root's `tools\node`), never a copy unpacked into
`$TMPDIR` ([lesson](../../evidence-gate/lessons/clean-up-after-yourself.md#a-listener-binds-127001-or-runs-from-a-stable-path-never-from-tmpdir-w1742)).
More: the game repo's `specs/075-nightly-e2e-regression/quickstart.md`.
With the players broker on (`FF_PLAYER_BROKER=1`, shared lock warn or on), the daemon starts the player, so `kill -0 <pid>`
from a fenced worker fails at once and a wait loop on it ends as if the player had quit (w5615, biscuit, 2026-11-28).
Wait on `/proc/<pid>` on Linux (`until [ ! -d /proc/<pid> ]; do sleep 5; done`), or the lease in the daemon's `players/status`.
**On a branch cut before the players broker** (w6699; w7175, lothsahn, lothdesktop/slot1, 2026-11-30: a repro branch on
1641631948), that branch's `player_slots.py` ignores `FF_PLAYER_BROKER=1`, and a fenced (Low integrity) worker's `launch`
fails with "the slot pool failed: PermissionError(13, 'Permission denied')" (w7162, w6875, w6535, w6645, w6690). Run
origin/master's copy from your temp folder, in that layout, because it imports `../bench/daemon_rpc`:
```sh
mkdir -p "$TMPDIR/ps/nightly" "$TMPDIR/ps/bench"
git show origin/master:scripts/nightly/player_slots.py > "$TMPDIR/ps/nightly/player_slots.py"
git show origin/master:scripts/bench/daemon_rpc.py > "$TMPDIR/ps/bench/daemon_rpc.py"
python "$TMPDIR/ps/nightly/player_slots.py" launch --detach --sha <label> <build folder> -- <args>
```
The daemon then copies the build into your slot (slotK-0). FF Factory's player refusals say the same (ff-factory#1739).
A wait loop that greps player.log for `Crash` also matches the normal `[CrashReport]` line every player writes at
startup, so it stops at once: match the crash itself (a stack trace, `Crash!!!`, the player's exit), not that word.

**`ffnightly.py` records no clip** (w4975, 2026-11-21): its scenario steps are `assert`, `do`, `launch`, `sleep`,
`heartbeats`, `snapshot`, `screenshot`, `waitPlaying`, `mark`, `agree`, `poll`, `skipUntil`, `place`, `relaunch`,
`restart`, `tutorialPlay` and `copySave` (`scripts/nightly/ffnightly.py`, the step dispatch), stills only. For a clip of
a built player, launch it from the slot pool and record it with `record_clip.py --player` (`/ff-agents:watch-video`).

**Never leave a stdin-reading command in a Bash call** (w4975, 2026-11-21: a stray `cat` with no file at the start of a
command waited on stdin, and neither the PR body edit nor `ff-pr` after it ran for 20 minutes). The Bash tool's stdin
stays open, so a bare `cat`, `read` or a tool that reads stdin when given no file hangs silently until the call's
timeout. Give such a command its input, or pass `</dev/null`.

**Not beside another worker's timed run** (w1750, lothsahn: "Why is the game player running if the worker has an exclusive lock on beast?"): while another worker holds the machine's bench lock for a timed run, `player_slots.py launch` (every launch path), `record_clip` and FF Factory's shell guard refuse a player or a clip there, with `bench lock held by worker <id> (...), until HH:MMZ`. Move the work to another machine, or wait: `--bench-wait <s>` (or `FF_BENCH_WAIT_S`) waits up to that long and starts when the hold ends. Your own timed run's players pass. `python scripts/bench/bench_queue.py status` shows the queue; the game repo's `Documentation/Bench-Lock.md`, "No players or clips beside a timed run".

**A player build from a live editor can wait on a modal for good.** The first Addressables content build of a
project in a non-batch editor asks "Addressables Build Report ... Would you like to turn it on?" (Addressables
`BuildScriptBase.NotifyUserAboutBuildReport`); nobody answers it in a sandbox, the editor sits at 0% CPU and the
bridge times out (w780: 20 minutes, a fresh sandbox, `ShaderBenchBuild` through `execute_code`). The game repo's
`Editor.ShaderBenchBuild` now pre-answers it; for any other in-editor build, list the editor's windows first:
`osascript -e 'tell application "System Events" to tell (first process whose unix id is <editor pid>) to get {name, role description} of every window'`
and read a `dialog`'s text with `get value of every static text of window 1`.

Release builds and Steam uploads are NOT made from an editor: they go through CI on the ffbox build
server, via the `ci-release` skill. Never make a release with `Build > Build and Upload All` or
steamcmd. ffbox sets a master version bump live on `development` (since w1137, 2026-10-12);
a pre-1.0 (0.50.x) bump on `pre-release` (w6522); nothing sets the default branch; `mp-beta-deploy` is the last-resort M5 fallback, only when ffbox CI is actually down and only with
Ben's OK.
