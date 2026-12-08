---
name: editor-ops
description: "Final Factory Unity editor operations via the MCP bridge: pinning the right instance, compile verification (stale-assembly and .meta traps), the EditMode suites, recovering a hung editor or bridge, the Unity CLI channel, long-run monitoring. Use BEFORE any task that needs the live editor: tests, a compile check, play mode, a stuck editor or bridge, a long build or audit. Not for an ffu checkout (FFU, the Rust engine), where ffu-build-test replaces it."
---


**Multi-machine orchestration is the default:** read and apply
[Ben's all-machines requirement](../project-memory/memories/feedback-prove-over-live-networked-machines.md).
Assign the available fleet real work, run live built-player acceptance across those machines,
and collect each job's result. Local tests and local subagents do not substitute for remote coverage.
# Editor operations (MCP bridge, verification, recovery)

**Standing authorization:** Ben has authorized launching, driving, screenshotting, testing, and recovering Final Factory on his machines during development. Do not ask again for app use or routine playtest steps. Use existing project-specific tools, bounded calls, and autonomous recovery; platform permissions remain independently enforced. Read [the authorization and uninterrupted-run rule](../project-memory/memories/drive-interactive-verification.md) before handing any routine step back to Ben.


This is the full operational detail behind the game repo CLAUDE.md's Build & Test kernel, kept
here so it loads on demand. The rules below are binding, not advisory.

**From a shell, drive the editor only with `scripts/unity-bridge.py`'s fixed commands** (lothsahn, w4966):
`wait-ready`, `reload-and-wait`, `play`, `stop-play`, `pause`/`unpause`, `ffauto "<cmd>" ...`,
`run-tests --tests A,B | --selected`, `wait-for --match <text>`, `eval-file -` (a heredoc). Never build a
`for`/`until`/`sleep` loop around `status`, `call` or `eval`. The table of what each replaces:
[`references/recovery.md`](references/recovery.md), "From a shell: the fixed commands".

## Runtime translation

The workflows in this shared skill apply to both Claude Code and Codex. Use the native tools
that the current runtime exposes; do not invoke one agent runtime's CLI from the other.

- **Claude Code roles keep their declared Claude models.** In particular, `game-driver` and the
  other plugin roles remain Claude roles; do not rewrite them to use Codex models.
- **Codex routing:** the main driver is Astra; designed implementation goes to Sol at medium
  effort; focused lookups go to scout on Luna at low effort; broad exploration goes to Explore
  on Terra at low effort; mechanical edits go to mech-executor on Terra at medium effort; review
  angles go to reviewer on Terra at high effort. These are runtime adapters, not changes to the
  Claude role definitions. For the live topology and worker CLI recipe, read
  [`references/codex-fleet.md`](references/codex-fleet.md).
- **Unity MCP works in both runtimes.** Inspect the current tool and resource inventory for the
  Unity MCP server, read `mcpforunity://instances`, match the instance by its absolute project
  path, and pin it before any editor action. A different tool prefix or an initially hidden tool
  does not mean Codex lacks Unity MCP; discover the available tools before declaring the bridge
  unavailable.

The standalone `unity` CLI is for a remote editor, targeted recovery, or a runtime where the
Unity MCP tools truly are unavailable after discovery. State which of those reasons applies.
When MCP returns, re-pin the matching project and verify any CLI result through MCP before using
it as the final compile, test, or play-mode verdict.

## The MCP bridge is the primary editor-control channel

All normal editor interaction — entering/exiting play mode, injecting input, loading saves,
querying editor/scene state, compile verification, running tests, capturing screenshots — goes
through the Unity MCP bridge tools (see `Documentation/Unity-MCP-Setup.md` and the
`drive-game` skill). **Do not substitute file-based evidence channels** (trigger files,
editor-log tailing, DLL-mtime watching) on your own initiative: they are slow and error-prone
in many edge cases (e.g. a compile failure never updates the assembly file, so a file-watcher
hangs forever). If the bridge is down or stale, recover the exact editor/bridge yourself using
the workflow below, then return to MCP for authoritative work. The file-trigger flows
documented elsewhere (memory snapshots, the determinism harness) remain limited to their
explicit workflows.

**Visual changes are verified on video, not stills** (Ben, 2026-09-29). Any change to VFX, shaders,
animations, particles, camera feel or other visual presentation gets 60 fps clips, before and after,
from gameplay angles, covering the effect's whole lifetime (`record_clip`). Review them with
`watch_video --mode vfx` against a written description of the intended look, and step through the
frames. The PR links the clips and the review report. Once Ben has approved a look, compare
against that approved clip. Screenshots alone don't count. Recipe: `ff-agents:watch-video`.

## Mechanized preflight — run the script, don't recall the prose

**`scripts/editor-preflight.sh <project-path>`** (game repo) is the executable form of this
skill's recurring editor-readiness traps. Run it BEFORE any task that needs the live editor;
each failure message carries its own diagnosis and fix:

- exit 1 — no editor process owns the project (launch via `scripts/launch-editor.sh`);
- exit 2 — process alive but loopback silent = the NATIVE MODAL class; the message gives the
  `sample`-based diagnosis recipe;
- exit 3 — not idle (compiling / play mode — where compiles are silently ignored);
- exit 5 — Burst disabled or still draining (codegen asymmetry forks the sim, 062).

`scripts/editor-preflight.sh --await-zero <project-path>` is the zero-poll gate before any
relaunch (the `open -n` double-instance trap). The prose sections below remain the
explanation of WHAT the failures mean; the script is how you check.

## Resolve and pin the target instance FIRST

For ANY task that needs the live editor (compile/test confirmation, play mode, screenshots,
scene/state queries), the *very first* action is: read `mcpforunity://instances`, find the
instance whose `path` is under THIS project's working directory, and `set_active_instance` to
pin it. In an FF Factory sandbox the brief names the instance (`slotN@<hash>`, the hash being the
first 8 hex of sha1 of `<worktree>/Assets`): pin it in one call and skip the read, which cost 339
calls in 81 beast worker sessions (w1478); read the resource only when that pin is refused. If the
resource is empty, stale, or has no matching path, enter the recovery workflow below. A stray running `Unity.exe` is NOT proof this project's editor is live (Unity Hub,
another copy, a batchmode build, or a stale process all show up too); only the pinned MCP
instance's `path` counts.

Multiple Unity editors are routinely connected at once (e.g. FinalFactory, FinalFactory2,
FinalFactory2_clone_0, FinalFactory3, FinalFactory4, …). Do NOT hardcode a project name — the
matching instance differs per working copy. An unpinned run can execute against — and report
results from — the *wrong* project. Alternatively pass `unity_instance` per call.

### A Unity call failed: match the message, take its one next step (w4501)

In w4501's pass over every agent's transcript (2026-11-17 00:00 to 08:00 UTC, measured), about 36 of
some 75 Unity failures were calls made before the bridge was up: just after a start, a compile or a
reload. Agents spent one to three failed calls each before they waited. Do the step on the right
first, not a second identical call:

| The message | What it means | The next step |
|---|---|---|
| `No Unity instances are currently connected` / `No Unity Editor instances found`, right after `unity` start or restart | the editor process is up, the project is still loading | poll `mcp__machine__unity` status until it says `running` (its description: "the MCP bridge follows once the project has loaded"), or wait for `StdioBridgeHost started on port` in the editor log, in one `until` loop; then pin |
| the same, mid-session, after a compile or a test run | a reload's sub-second drop, cached 5 s | the section below: wait 2 s, then re-pin by port |
| `refresh_unity` `timed out after 60s waiting for editor readiness` | a slow compile and reload (10 to 31 s reloads on lothdesktop, measured); the compile still runs | don't call it again: wait for `Domain Reload Profiling` in the editor log or the status to go idle, then `read_console` for `error CS` |
| `unity-bridge.py`: `bridge closed the connection` / `Connection refused` mid-script | the bridge dropped for a reload | `python scripts/unity-bridge.py wait-ready` (one bounded call, w4966), then retry the call once |
| `unity-bridge.py eval`: `bridge closed the connection` after about 30 s with no reload | the editor gave up waiting on a long eval, which **keeps running** in the editor (a second send logs "Suppressed duplicate command"); its return value is lost (measured 2026-11-19, w4801, biscuit: a timing eval of 3 runs and a probe lost their output twice) | keep each eval under about 20 s (one timed run per call, a loop of calls in a script), or have it write its result to a static field or file and read that in a second call; do not resend it while it runs |
| `Command TCS timed out` / `Timeout receiving Unity response` three times running | the main thread is starved or hung (b0e2d247 on biscuit: 52 in a row, then the editor crashed) | stop sending calls; read the editor log; if it is hung, `mcp__machine__unity` restart (force for a frozen one) |
| `No such tool available: mcp__UnityMCP__<tool>`, the server connected | the server is mid-reload or does not offer that tool | wait for the reload; for a console read, grep the editor log for `error CS` meanwhile |
| `UnityMCP (ECONNREFUSED)` at session start on biscuit (Linux) | no MCP-for-Unity stdio server there | go straight to `scripts/unity-bridge.py` |
| `Compilation failed` / `CS0246` from `execute_code` | a short game type name: snippets take no `using` | the game repo's `Documentation/Execute-Code-Snippets.md` (the full names; ~13 such failures in that window) |

### "No Unity Editor instances found" mid-session — transient, re-pin by PORT

Discovery drops a perfectly healthy editor for a fraction of a second around domain reloads and
test-run boundaries, and the failure then sticks for up to 5 s. Measured on Windows /
FinalFactory2, 2026-09-12, mcpforunityserver 10.0.0 + com.coplaydev.unity-mcp v10.0.0.

Recovery, in this order:

1. Wait ~2 s and retry the same call. Every drop window measured was sub-second; the error
   outlives it only because the empty result is cached (`unity_connection.py:487`, 5 s TTL).
2. Still failing → `set_active_instance` with the editor's PORT NUMBER (usually 6400; confirm
   with `Get-NetTCPConnection -State Listen -OwningProcess <unity pid>`). The port form calls
   `discover_all_instances(force_refresh=True)`, which busts that cache. That is why re-pinning
   works — it is NOT bypassing a staleness filter.
3. Expect to repeat step 2 after EVERY domain reload and test run in a long session.

Why: discovery requires `~/.unity-mcp/unity-mcp-status-<sha1(dataPath)[:8]>.json`
(`port_discovery.py:237`) — a port file alone never registers an instance. Three transient
windows make that file or its socket unusable, and in each the resolver hard-fails on the empty
list (`unity_connection.py:544`) BEFORE it looks at your pinned instance, so a pin cannot save
the call:

| Window | Measured | Covered by the 60 s `reloading` grace? |
|---|---|---|
| `Stop()` deletes the status file; the `reloading` heartbeat is written after | 6 ms | No — no file left to grace |
| Listener aborts connections while tearing down, before `reloading` is set | one isolated sample, <500 ms | No — `reloading` still false |
| Listener down during the reload itself | ~8 s | **Yes** — this one works correctly |

**Do NOT chase `PortDiscovery.CONNECT_TIMEOUT`** (`port_discovery.py:32`, 0.3 s). It looks like
the culprit and is not. Across 809 samples spanning a full `FFEditorTests` run and two reloads,
every probe while the listener was up answered in **1–26 ms, p50 2 ms** — the ping is served
inline on the listener's async path (`StdioBridgeHost.cs:584-591`), never queued to the main
thread, so a saturated editor does not slow it. Every failure was a REFUSED or ABORTED
connection, which no timeout value can fix. Nor is there a knob: that timeout, the 60 s grace,
the 5 s cache and the 0.5 s heartbeat cadence are all hardcoded literals — no env var (30
`UNITY_MCP_*` checked), no config file, no EditorPrefs key (63 checked) — and upstream `beta`
10.0.1-beta.3 is byte-identical. A real fix means patching the Unity C# package, which is not
ours to modify.

Two things that look like this bug and are not:

- `Timeout receiving Unity response` / `Command TCS timed out` in Editor.log is main-thread
  starvation. Real commands queue and drain only in `ProcessCommands` on
  `EditorApplication.update` (`StdioBridgeHost.cs:357`), so a busy editor stops servicing them
  while still answering pings. Wait for idle; re-pinning changes nothing.
- A long `execute_code` call itself answers `Timeout receiving Unity response` (seen past about 10 s) but **keeps
  running** in the editor, and the bridge's resend may run it **again** (w4016, 2026-11-12: a timed-out 15-iteration
  chunk advanced its counter by 30). For a loop (a timing run, a sweep), send chunks of a few seconds each, keep the
  state across calls in `AppDomain.CurrentDomain.SetData/GetData` with a done-counter (a doubled chunk then only adds
  iterations), repeat with `execute_code` `replay <index>`, and after a timeout read the counter before the next chunk.
- `editor/state` reporting `blocking_reasons: ["stale_status"]` under load is NORMAL. The
  heartbeat writer sits on that same update tick and went **56.5 s** stale during one EditMode
  suite. Harmless while the port answers — but that is only 3.5 s from the 60 s cliff above, so
  a slower suite can turn a clean reload into a real drop.

At session start, `instance_count: 0` usually means the editor is still BOOTING, not that the
bridge is broken: the host does not start until project load completes, and no status file
exists before that (`Stop()` deletes it on clean quit, so between sessions there is none).
FinalFactory2 measured a 208 s boot — 191 s of it AssetDatabase refresh — after a large merge.
Confirm the process and whether it is listening before starting any recovery.

## Cross-machine runs and implementor legs contend for the same pinned editor

A cross-machine determinism run and an `implementor`/`build-verifier` leg on the same machine
fight over the ONE pinned editor: a leg's `refresh_unity` during a paired play session breaks
the run, and a run's preflight fails on an editor that is mid-compile from a leg's edit.
Sequence them — run first, leg after, or the reverse — never overlap, and put the "wait until
`play_mode.is_playing` is false" rule in every leg brief so a delegated agent doesn't step on a
live run it can't see.

A Windows GUI player started through SSH can run in Session 0 and stall at DX11 window setup even
though its process exists. Before recovery, identify the exact executable, PID, Windows session,
and owned log. Preserve that attempt, stop only the positively identified player, and launch the
task-owned executable in the already logged-in desktop session through a uniquely named scoped
task. Clean up only that task, its automation config, and its player. Never stop Steam, a user's
game, Unity Hub, or another checkout's editor. The full cross-machine evidence gate is in
[project memory](../project-memory/memories/cross-machine-built-player-gameplay-acceptance.md).

Also relevant when a leg runs from a worktree: `EnterWorktree` branches from `origin/MASTER` in
this repo, which since w1137 (develop retired) is the right base (see
[project memory](../project-memory/memories/enterworktree-cuts-from-master.md)), and
a worktree has no `Library/`, so compile verification still happens in the MAIN editor after an
ff-merge, not in the worktree.

## Editor readiness and recovery are the agent's job

**Unity crashes and freezes constantly, and agents have full authority to restart their own
editor whenever it's hung, crashed, frozen, stuck in a bad state (domain-reload loop,
unresponsive bridge, wedged play mode, stuck compile), or otherwise misbehaving — no need to
ask Ben first** (Ben, 2026-09-24, emphatic;
[[feedback-restart-unity-on-your-own-authority]] carries the full rule, the startup-dialog
quick reference, and the ~5-minute-unresponsive heuristic). In an ffsb sandbox, restart via the
sandbox's own `mcp__sandbox__unity` tool (`restart`, `force` if needed) rather than killing
processes by hand. Never ask the user to babysit imports, compiles, bridge recovery, or editor
restarts. Verify, recover, and monitor readiness yourself:

1. **Bridge up?** Read `mcpforunity://instances`. Non-empty → pin the instance and go.
2. **Editor busy importing/compiling?** Watch through the bridge, don't ask: poll the
   `mcpforunity://editor/state` resource (`activity.phase`, `compilation.is_compiling`,
   `assets.is_updating`) at a modest cadence until idle. Note the state snapshot can go
   stale while the main thread is saturated (`staleness.is_stale`) — pair it with a
   process-CPU check to distinguish "working hard" from "hung" before declaring either.
3. **Bridge down, stale, or editor hung? Recover it.** Keep the user informed, but do not hand
   them the recovery work. First resolve the exact checkout through `--project-path`, the MCP
   instance descriptor, or a validated Unity process command line. Use the targeted `unity` CLI
   status/editor-status probes and the `[UnityMcpStdioAutoStart]` startup diagnostic to classify
   the failure. Clear stuck MCP/test state or restore stdio transport when possible. If the exact
   editor remains nonresponsive, stop and restart only that validated project-owned Unity process,
   using the Unity version in `ProjectSettings/ProjectVersion.txt`; never kill by a broad Unity
   name/pattern and never touch Unity Hub or another checkout. Poll `mcpforunity://instances`, pin
   the restored matching path, wait for idle, and resume the interrupted work. Escalate to Ben only
   after targeted recovery has genuinely failed or an external prerequisite (licensing, OS dialog,
   missing installation) requires human action.

**An editor open on a project you must change is yours to close, whoever opened it** (Ben, 2026-10-10, w935, after w934
told him to close Unity on his m5 main clone: "Dude, why are you telling me to close Unity? You can close Unity. There's
tons of instructions on how to manage Unity instances. I can't believe I'm still having to tell you this."). It holds for
a sandbox's editor and for a machine's main clone, a person's own project folder:

1. Find the editor by its project path (`ps -axo pid,command | grep "[M]acOS/Unity -projectPath <path>"`; on Windows the
   Unity process whose command line holds the path). A path-verified process is yours to stop; Unity Hub and other
   checkouts' editors are not.
2. Save it first: `EditorSceneManager.SaveOpenScenes()` through the bridge (`scripts/unity-bridge.py eval`, or
   `execute_code`). With the bridge down, copy the open scene files and any other unsaved edits to a backup folder and
   say where in your report.
3. Quit it cleanly (`mcp__machine__unity stop` in a sandbox; elsewhere `EditorApplication.Exit(0)` through the bridge, or
   `osascript -e 'tell application "Unity" to quit'`), then poll until the process count reads zero
   ([recovery.md](references/recovery.md), "open -n double-instance"). Force it only after a clean quit has failed.
4. Do the git work, file copies or installer run. If a person was using the editor, relaunch it on the same project
   path (`scripts/launch-editor.sh`, or the sandbox tool's `start`) and say so in the report; if it was closed, leave it
   closed.
5. A machine's main clone is protected by the guard unless your request carries the grant (w936, deployed 2026-10-10: a
   field `mainCloneAccess` on the request, set by its person's orchestrator in the person's own turn with `update_work
   main_clone: "<machine>"`; your brief then has a paragraph listing the allowed forms, always `git -C <clone> ...`: the
   bridge save-and-quit, stash/branch/patch backup, fetch, checkout/switch, ff-only merge, reopen Unity). No grant and the
   request asks for work in the clone: say so to your orchestrator, who sets it. If the guard refuses any other step (stopping Unity by hand), say which
   tool refused what and hand the step to the requester's orchestrator for the ops worker (a worker's ssh is refused, w7344). Never write "What Ben
   needs to do", and never hand a person Unity, git, copy or installer steps: a person is asked only for what the rules
   reserve to them (approvals, design decisions, spending, publishing, admin acts that need their own words;
   [evidence-gate lesson](../evidence-gate/lessons/a-person-wait-is-declared-not-polled.md)).

Known traps, with signature, diagnosis and recovery, in [references/recovery.md](references/recovery.md)
(a batch build's "Scripts have compiler errors." with no `error CS` line is a stale `Library/Bee`, not the code).
Open it when the editor or bridge misbehaves:

- `busy: compiling` forever = the editor is stuck in PLAY MODE
- NUnit `TestCaseSource` is enumerated at DISCOVERY, not at run
- A hung BOOT is usually a native modal — relaunching reproduces it
- A compile error present at BOOT stops the editor on the "Enter Safe Mode?" prompt (test assemblies too). The daemon's watch presses Ignore, or closes an unanswered editor and reports its errors (w1495). After a revert, delete or rename with the editor stopped, `git grep` the removed names and compile-check offline with the editor's rsp before a start or restart
- A stalled RUNNING editor (Windows): system + editor modals, and FindWindow lies
- The scene-modified modal on macOS: signature, recovery, and the prevention that beats both
- A long-uptime Steam client can wedge play-mode entry (~26h uptime)
- A fresh editor boot with no scene looks wedged, not hung
- A failed batch build leaves `Temp/UnityLockfile`: the next build says the project is open
- A real `error CS0246` for a type that is in the tree: a stale `Library/Bee` rsp, not the code
- An ffsb sandbox shared by two sessions: `switch_branch` refuses, and a commit without switching
- The branch-switch hook also refuses `git checkout <branch>` in a temp clone
- A pull while the editor starts rewrites `.meta` files: the boot fails and a new game throws missing singletons
- Editing a file inside a native plugin `.bundle` with the editor open strands the bridge on `port_busy` (restore it, restart)

## Running tests

Run tests through the MCP bridge with the instance pinned: start a run with `run_tests` and
read the result with `get_test_job` with `wait_timeout` 60 (it returns as soon as the run ends, so
one call usually covers a selected run). **After a change, run the tests it touches, not the whole fast
suite** (lothsahn, 2026-10-06, w546): `python scripts/test_select.py` in the game repo reads the
branch's diff against `origin/master` (plus uncommitted files) and prints the `run_tests`
arguments: `assembly_names ["FFEditorTests"]` and `test_names`, the exact test class names.
The pull request's `Test in editmode` runs the same selection plus the guard tests, and the whole suite runs after the merge in the master batch (w1180,
`Documentation/Merge-Queue.md`), so anything the selection leaves out is caught there and bisected
to its pull request. For #1137's change the selection ran in 75 s against 376 s for the full fast suite
(measured, lothdesktop).

- **Do not change the editor's scene or locale from `execute_code` between test runs** (w813): `NewScene(EmptyScene)` and
  `LocalizationSettings.SelectedLocale = ...` left 11 unrelated UI tests failing with an NRE in
  `LocalizationHelper.ApplyLocalizedFont` (the tests need the open scene's `LocalizationHelper`), even after
  `manage_scene load main` and a domain reload; only a `unity restart` cleared it. Probe layouts in a built player's
  Deck tour (`layout.json` per shot) instead, or restart the editor before the next run.
- **A test that asserts on timing is a Performance test** (lothsahn, w1690): it carries `[Category("Performance")]`
  (and `[Explicit]`) and checks nothing functional; a functional test never carries the tag. No CI lane runs the category,
  so run one by name, master then your branch on the same machine, and compare the two, never the ceiling. A mis-tagged or
  mixed test you run into, you fix ([evidence-gate](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-timing-test-is-tagged-performance-and-checks-nothing-else-w1690-2026-10-21)).
- **A whole-assembly run executes `[Explicit]` tests** (measured 2026-10-16, w1409, lothdesktop slot2): `run_tests` with
  `assembly_names` only ran `LandingTimingTest.CaptureOldLandingStates`, an `[Explicit]` fixture writer, and it rewrote its
  fixture from the wrong code (4 of 8 states; the replay then failed and the bad file was committed). A test that writes files
  guards itself on a runtime condition (the code it captures from, an environment variable) and `Assert.Ignore`s otherwise.
- **`test_names` takes the namespace-qualified class name, and a run of 0 tests is not a pass** (measured 2026-10-19,
  w1499, BEAST slot4): `test_names ["CombatMoverFingerprintTest"]` ran `total 0` and answered `resultState Passed`;
  `Tests.Multiplayer.CombatMoverFingerprintTest` ran 22. Copy the names `test_select.py` prints, and read `summary.total`:
  0, or fewer than the class holds, means the filter matched nothing.
- **An empty `test_names` runs the whole suite** (measured 2026-11-19, w4790, biscuit slot3): a timing script whose name
  list came out empty (a heredoc that never ran) called `run_tests` with `test_names []` and started all 21,289
  FFEditorTests cases, holding the machine's only Unity slot until a forced restart. A script that calls `run_tests`
  refuses an empty name list before it calls.
- **An `[Explicit]` test named by its class is skipped** (measured 2026-11-13, w4081, m3 slot1): `test_names
  ["TestsSlow.Circuits.CircuitCalculationBenchmark"]` answered `resultState Passed` with `skipped 1, passed 0` and logged
  nothing; the method's full name (`...CircuitCalculationBenchmark.AThousandLines_CostPerHeartbeat`) ran it. Name the
  method of an `[Explicit]` test, and read `summary.passed`.
- **`unity-bridge.py run-tests` prints no assert message** (w5256, 2026-11-23, lothdesktop slot5): a failure answers
  only `FAILED 1 of 1 ... <test name>`, and names must be namespace-qualified (`Tests.PersonalLogistics.<Class>.<Method>`).
  To read a failing test's numbers from a shell, `UnityEngine.Debug.Log(message)` just before the assert and grep the
  editor's own log: `echo 'return UnityEngine.Application.consoleLogPath;' | python scripts/unity-bridge.py eval-file -`
  answers it (`Logs/sandbox-editor.log` in an FF Factory sandbox).
- **An `[Explicit]` recorder runs by its exact name from the shell, with no source edit** (w5308, PR #4238, measured
  2026-11-23, BEAST slot2): `python scripts/unity-bridge.py run-tests --tests
  Tests.PersonalLogistics.PersonalLogisticsBotTests.RecordArrivalAtAMovingPlayer` ran all 13 cases; one case runs by
  its name as NUnit writes it, floats with `.0f`: `'...RecordArrivalAtAMovingPlayer("Circle",140.0f,100.0f)'` (`140f`
  matched nothing). Before #4238 it was skipped: the bridge's default `!^Performance$` category is an NUnit
  `NotFilter`, which never counts as an explicit match (forced back on: `passed 0 of 13, 13 skipped`). The bridge now
  leaves the category off when every name is one test or case; a class name, or a class in the same list, keeps it and
  skips Explicit tests. Never lift the `[Explicit]` line to run a recorder; in a raw `run_tests` call, send no
  `category_names` beside its exact name.
- Pass `test_names`, never regex `group_names`. One class through a regex took the job 16.6 s
  against 4.0 s by exact name, and regex runs held the main thread for minutes (measured).
- Give `run_tests` an `init_timeout` of 120000. A call that answers "Timeout receiving Unity
  response" may still have queued the run: poll `get_test_job`, or wait for the editor log's
  "Restored Interaction Mode after test run", before asking again, or the runs stack up.
- **A job that "failed to initialize (tests did not start within timeout)" has wedged the runner: restart the
  editor, never retry** (w4740, r290: w4628 on biscuit, 2026-11-17 16:28-16:43, lost 15 min to three in a row, at
  `init_timeout` 120000, 400000 and 200000). The plugin's `TestRunnerService.RunTestsAsync` keeps its `_operationLock`
  until that run's task ends, which a run that never started never does, so every later job waits on the lock and
  fails the same way, whatever its timeout. `mcp__machine__unity restart` (`force: true` if it hangs), re-pin, run
  again; the full list then passed in 128 s. The game repo's `test-job-wedge-warn.sh` hook says so on the answer.
- **Never run the whole fast suite locally because the selector printed FULL SUITE** (lothsahn, w4735; report r290:
  five local whole-suite runs of 37-50 min each on lothdesktop took about 2.7 h of w4488's build day, and four of the
  five failed on unrelated timing or environment tests). On FULL SUITE (the test framework, asmdefs, `Packages/`,
  `ProjectSettings/`, or a selection above 60% of the suite's time) `test_select.py` prints the merge gate's list,
  the same as `python .github/scripts/merge-gate-tests.py --base origin/master --local --names-out "$TMPDIR/gate.txt"`; run those `test_names`. The pull request's
  `Test in editmode` and master-batch's whole-suite run after the merge (which bisects and reverts a red batch) cover
  the rest. Run all of `FFEditorTests` only when a person asks for it. Pass both
  `FFEditorTests` and `FFEditorTestsSlow` (or all EditMode assemblies) only when all tests are
  explicitly requested; run slow tests only if asked.
- **Never run the suite in an editor that has been in play mode since it started.** A play session
  leaves state the EditMode tests trip on, and the failures look like a regression: w169 (2026-10-01)
  got three `SelectedLocale is null` failures, w918 (2026-10-13, lothdesktop) 31 NullReferenceExceptions
  across eight UI test classes (blueprint drag, station strip, exit-game, tutorial toggle), all 59/59 green
  after `mcp__machine__unity restart`. Run the suite before driving the game, or restart the editor first,
  and rerun any failure cluster on a fresh editor before calling it real
  (project-memory `play-mode-before-the-fast-suite-breaks-locale-tests`).
- **Edit nothing under `Assets/` while a run is going in that editor.** Finish or stop the run
  first. A run that sees half an edit reports failures that are not real. In w1009 (2026-10-11,
  lothdesktop) an objective asset was deleted and a fixture JSON edited during a full
  `FFEditorTests` run. It reported 2 false failures:
  - `ControlHighlightTests` hit an NRE because `AssetDatabase.FindAssets` still returned the
    deleted asset's GUID;
  - `PreTutorialReworkSaveLoadTest` built its cases from the fixture before the edit.

  After `refresh_unity` the rerun passed 549 of 549. If you did edit mid-run, `refresh_unity` and
  rerun the affected tests before you read any failure as real.

Verify the tests you ran pass before considering work complete. **Confirm Burst is enabled and
idle before starting any run** — see the next subsection.

**Check which `run_tests` implementation the current route exposes before calling a suite
"fast."** Use MCP `run_tests` with `assembly_names: ["FFEditorTests"]` (MCPForUnity passes that
exact array to `Filter.assemblyNames`). For a remote editor without MCP tools, run
`scripts/unity-bridge.py eval_file` to call public `MCPForUnity.Editor.Tools.RunTests.HandleCommand`
with `mode: "EditMode"`, `assemblyNames: new JArray("FFEditorTests")` and a suitable
`initTimeout`, then poll `GetTestJob.HandleCommand` by `job_id` with `includeFailedTests: true`.
(The old Unity Pipeline route, which ignored `assembly_names` and matched `FFEditorTestsSlow` too,
was removed with `com.unity.pipeline` in w533.)

- **Editor tests** (fast): `Assets/Tests/` — FFEditorTests
- **Editor tests** (slow): `Assets/TestsSlow/` — FFEditorTestsSlow
- **Play mode tests**: `Assets/Scripts/PlayModeTests/` — FFPlayModeTests

### Every run is recorded: the per-test history (w4922)

lothsahn, w4922: "This should be built as a query able database so that we can look at which tests false positive the
most and fix them. And we can look at which tests never catch real bugs to consider removing tests that don't provide any
real coverage."

**Recording is not your step** (lothsahn, w4922: "the actual test executions should be ingested deterministically with
every work order"). The game repo's `Assets/Editor/TestHistoryRecorder.cs` writes every Unity test run on an FF Factory
machine (`run_tests`, the Test Runner, a batch `-runTests` with or without `-testResults`, `MergeGateTestRunner`, in your
sandbox or a temp worktree) to the machine's spool, `$FF_WORKER_ROOT/test-history/`, from the run's start. Your machine's
daemon sends it to the portal, which tags it with your request: by the session in the record (a batch run from your
shell carries `FF_SESSION_ID`), else by the sandbox's worker, else marks it untagged. A run cut short (a crash, a kill, a
hung editor you restarted) is kept as `incomplete` after two hours. CI runs reach the portal from their artifacts: the PR
gate, the master batch with its bisect verdict, and the release push. Not recorded: Python `scripts/tests`, FF Factory's
`npm test`, ffu's `cargo test`, the nightly e2e, and a person's own editor outside FF Factory. The full route table: the
game repo's `Documentation/Test-History.md`.

**Labels.** The portal labels each failure by itself, and no automatic label replaces one set by hand.

- `fp`: the test passed again with nothing changed (a re-run at the same commit, the batch's confirm run, or a local
  re-run with the same files), or after only tests or files outside the game changed.
- `detect`: the master batch's bisect named the merge that broke it, or the test passed again after only game code
  changed.
- `unknown`: both changed, the batch could not pin it, the local base moved, or the test did not pass again within 7 days.

**Label by hand only what you established** (lothsahn: "I realize some notes and classifications may come workers"):
`{query:"set_label", failureId:<id from failures>, label:"fp"|"detect"|"unknown", reason:"<what showed it>"}`. The
portal records it as `worker:<your session>` (an orchestrator's as `person:<name> ...`); a worker never replaces a
person's label.

**Query it with the `test_history` tool** (orchestrators and workers; every query reads only, `set_label` aside):

- `{query:"slowest"}`;
- `{query:"false_positives", byRate:true, minRuns:5}`;
- `{query:"detections"}`;
- `{query:"never_caught", days:30}`;
- `{query:"failures", label:"pending"}`;
- `{query:"test", test:"<ClassName>"}`;
- `{query:"local_runs", request:"wNNN"}`: one request's local runs and how each was tagged; `untagged:true` for runs
  with no request;
- `{query:"sql", sql:"SELECT ..."}`: SELECT only, at most 200 rows.

The tables and example SQL: FF Factory `docs/test-history.md`.

**Before you call a red test flaky,** look at its history with `{query:"test", test:"<ClassName>"}`: a record of `fp`
labels is evidence, and a first failure is not. `never_caught` and the false-positive ranking only suggest: removing,
loosening or re-tagging a test is a person's decision.

### Before ANY test run: Burst must be ENABLED, and finished compiling

Burst compilation is an editor setting that can be off, and it does not announce itself. Check
it, turn it on if it is off, then wait for its background queue to drain before starting the
run. Both halves are load-bearing:

- **Correctness — the reason this is a rule.** Code that compiles fine as C#/IL can still FAIL
  Burst (`BC1054`, "Unable to resolve type", internal compiler errors). With Burst off, every
  job silently runs managed, so a green suite proves nothing about whether the Burst-compiled
  code builds at all. Same false-green family as the stale-assembly and missing-`.meta` traps
  below, and it hides the exact class of error the shipped build would hit.
- **Runtime.** Managed job execution is roughly an order of magnitude slower. `FFPerformanceTests`
  measures ~13x, uniformly across production `KnnSystem` and benchmark jobs alike (476 s with
  Burst off against ~45–60 s with it on), which blows the test framework's default 180 s
  per-test watchdog (`UnityWorkItem.k_DefaultTimeout`) and reports a timeout failure that has
  nothing to do with the code under test.

Check and enable through `execute_code`:

```csharp
var o = Unity.Burst.BurstCompiler.Options;
var was = o.EnableBurstCompilation;
if (!was) o.EnableBurstCompilation = true;   // == Jobs > Burst > Enable Compilation
return new { was, now = o.EnableBurstCompilation };
```

Enabling it queues a full background compile, and **Burst is asynchronous** — `refresh_unity`
returning, `ready_for_tools`, and `compilation.is_compiling: false` all say nothing about it.
Poll `Unity.Burst.Editor.BurstLoader.BurstProgressId` until the queue is empty, then scan for
`BC`/`error CS` entries; the polling recipe, the `EnableBurstCompileSynchronously` variant for
when a verdict must be airtight, and the `read_console` filter caveat are all in the
`stale-burst-after-merge` project memory. A run started mid-queue measures the managed fallback
and lets Burst errors hide behind it.

If you turned Burst on, say so in your report — it is a persistent editor setting, and the user
may have switched it off deliberately.

**Never set it to `false`** (w5270): the option IS the user-wide EditorPref `BurstCompilation`, so "off for this
session" turns Burst off for every editor of that user on the machine (BEAST's sandbox tests ran managed for ~12 h).
A run that needs managed jobs starts its own editor with `--burst-disable-compilation`. Since FinalFactory#4225 the
game's `BurstPrefGuard` turns it back on at editor load and logs `[BurstPrefGuard] Burst compilation was off ...`;
quote that line in your report if you see it.

**A NEW `[BurstCompile]` entry point needs a forced synchronous compile, not just a green fast
suite.** The editor compiles Burst lazily — an entry point that no test happens to schedule
during a fast-suite run can sit un-compiled indefinitely, so "fast suite green" is not evidence
it Burst-compiles at all. After adding one, force
`Unity.Burst.BurstCompiler.Options.EnableBurstCompileSynchronously = true`, trigger the code
path, and re-grep `Editor.log`/`read_console` for `BC`/Burst errors before trusting it. Note
player BUILDS compile every entry point unconditionally (the editor does not) — a `BC1016` class
error can pass every editor-side check and only surface on an actual build machine.

**Never read `…/AppData/LocalLow/Never Games/finalfactory/TestResults.xml`** (or
`PerformanceTestResults.json`). The Unity Performance Testing package
(`com.unity.test-framework.performance`, a transitive dependency of `com.unity.entities` /
`com.unity.collections` — it cannot be removed) writes that file on *every* test run to a
path derived from `companyName`/`productName`, which is **shared by all FinalFactory
copies**. Whichever copy ran last clobbers it, so it will silently report another project's
results. The MCP job result is the only authoritative source. Trust ONLY the
`run_tests` / `get_test_job` result for the pinned instance.

### ⚠️ Long single-NUnit-test PlayMode jobs: two bridge defects

Jobs shaped like `PlayModeTests.Runner.DeterminismTestRunner.RunDeterminismGate` — ONE NUnit
test that internally loops many scenarios — emit no sub-test `TestStarted`/`TestFinished`
events, and the bridge's test tracking mis-handles that two ways (evidence:
`specs/049-determinism-gate-coverage/plan.md`, legs 1–2):

1. **False stall flag.** `get_test_job` reports `stuck_suspected: true, blocked_reason:
   "editor_unfocused"` for the entire run and never clears it. Not a stop signal for this job
   shape — ground truth is the on-disk `Editor.log` (real heartbeat/testcase advancement).
2. **Destructive premature teardown.** The bridge's `TestRunnerNoThrottle` can conclude the
   run finished and execute end-of-run teardown ("Restored Interaction Mode after test run" +
   `TestResults.xml` write) while the test is still executing — observed mid-corpus,
   destroying Netcode + the DOTS world under the running test; everything downstream NREs
   (`Ecs.GetCachedSingletonQuery`). Signature: `[TestRunnerNoThrottle] Restored Interaction
   Mode` at a non-boundary, then `[Netcode] ShutdownInternal`. Mitigations: keep the editor
   frontmost for the duration (`osascript -e 'tell application "Unity" to activate'`), treat a
   mid-run teardown as the bridge's failure and retry once, and capture verdicts from the
   Editor.log rather than the job result alone (the job result also loses per-scenario detail).

**Probe hygiene while a bridge is attached:** never clear an `EditorApplication.update` probe
with `EditorApplication.update = null` — that wipes the ENTIRE multicast delegate including
the bridge's own polling, silently killing `editor_state`/`execute_code` (a leg had to
recover the editor to get the bridge back). Subscribe with `+=`, keep the reference, remove
with `-=` — or avoid subscribing and diff `editor_state` sequence/time across calls instead.

### ⚠️ EditMode SUITE runs are also focus-throttled — different failure signature

The single-long-test defects above are not the only focus-dependent bridge failure. An
ordinary EditMode SUITE run (many small tests, not one long NUnit test) is also throttled by
an unfocused editor — observed ~2.4s/test unfocused vs ~64s total for the whole suite
focused — and the bridge then **aborts the job with a false `Test job failed to initialize
(tests did not start within timeout)`**, even though the Editor.log shows the tests
demonstrably still completing. The false-init-timeout error text is the TELL for this class — do
not read it as a real initialization/startup problem; it means the run was too slow to finish
inside the bridge's timeout, not that it never started, and it aborts the whole ~15-minute run.
Mitigation: extend the same tool used above — call
`osascript -e 'tell application "Unity" to activate'` before `run_tests`, AND again every ~2
minutes while polling `get_test_job`, not just once at the start.

## Compile verification — a PASSED result does NOT prove your code compiled

The editor will NOT recompile while it is in **play mode** (compilation blocks during play),
and if compilation **fails** it keeps the **last good assembly**. In either case the test run
executes against **stale code** and still reports `PASSED`. So after EVERY code change you
MUST positively confirm the change actually recompiled and is live — do not trust `PASSED`
alone. **Verify through the MCP bridge, not by watching files**:

1. **Ensure the editor is idle in Edit mode first** (no active/auto-started play session —
   e.g. a determinism-audit run). Recompile triggered during play is silently ignored. Check
   the `mcpforunity://editor/state` resource: `play_mode.is_playing` false, `activity.phase`
   idle.
2. **Trigger and await the compile**: call `refresh_unity` with `compile: "request"` (its
   `wait_for_ready`, on by default, returns once the editor is ready for tools), then read
   `editor/state` once: `compilation.is_compiling` false and `last_domain_reload_after_unix_ms`
   NEWER than your edit. Poll it again only if not; a poll loop of short calls is what costs
   (w1478: 7.7% of worker calls were waits back in under 30 s). (A "Connection closed" error from `refresh_unity` usually IS the domain reload —
   poll state, don't retry blindly.)
3. **The compile verdict (the one rule; the roles and CLAUDE.md point here).** Compiled means
   BOTH: a domain reload newer than your edit (step 2's `last_domain_reload_after_unix_ms`, or a
   fresh `Reloading assemblies after finishing script compilation` line in `Editor.log` after
   the offset you recorded), AND no `error CS|Compilation failed|PostProcessing failed|Will not
   reload` since then (grep `Editor.log` from that offset, or `read_console` with
   `filterText: "error CS"`; it reads from the start of its buffer, see the caveat below). A
   failed compile reloads nothing, so no errors WITHOUT a fresh reload is not a verdict: report
   it as a stale-assembly risk. On failure the entry gives the exact file and line.
4. Where a **behavioral signal** is available (a new log line, a changed test count, a changed
   result), prefer confirming it too. Identical-as-before behavior after a "fix" usually means
   the old assembly is still running.
5. **Prove the new code path EXECUTES, not just that it compiled.** A fix shipped behind a
   never-matching gate — an ECS query missing a component the live data doesn't have, a
   `RequireForUpdate`, a feature flag — "lands" cleanly (compiles, suite green, review passes)
   while never executing once, and the dead gate also hides downstream bugs (an unassigned
   lookup, a bad job field) until the gate opens. Probe the live world for the fix's EFFECT
   (state it should have changed, a counter, an instrumented sample), and prove the probe can
   go positive before believing its negative. The worked example this rule comes from: a beam
   re-anchor system's query required `WeaponOwner`, which no live beam owner carried, so two
   shipped "fixes" in it had never run — and a second bug, a never-assigned `ComponentLookup`
   that threw on first scheduling, only surfaced once the query was corrected.

**Without MCP, never wait on a log line alone** (w4350, 2026-11-15): with UnityMCP down, a wait that grepped
`Editor.log` for a reload marker matched an EARLIER reload, missed a `CS0246` in a new test file, and the next start
stopped at "Enter Safe Mode?". Through `scripts/unity-bridge.py`, wait until `Library/ScriptAssemblies/<asm>.dll` is
newer than the edited source, then grep `error CS` only in the log lines after the reload that produced it.

**Restored assets need a forced refresh** (w4350): after a RED check (`git stash apply`, `git checkout -- <asset>`)
puts `.asset` files back while the editor runs, `refresh_unity` with `mode: "force"` before the next test run. Without
it, 4 of 8 tests failed in a merge-gate run against the pre-restore assets; all passed after the forced refresh.

**New `.cs` files**: an unimported script is not compiled at all — 0 errors + fresh domain
reload + green tests can all be true while your new file is absent from the build. Confirm the
`.meta` appeared next to it after refresh.

**Burst disabled**: `error CS` clean + green suite covers the C#/IL compile only. If Burst
compilation is off, no `BC` error can even be produced, so nothing here says the Burst path
builds. Enable Burst and let its queue drain before the run — see "Before ANY test run" above.

**Why not file-based checks**: they're slow and error-prone in a lot of edge cases (e.g. a
compile failure in the editor may never update the watched file, hanging the watcher forever).
Recover MCP first. If the runtime truly has no Unity MCP tools, use the explicitly reported CLI
fallback above and verify the result through MCP when a later session exposes it. If neither
channel can produce evidence, report exactly which compile/test proof remains unavailable.

**Deterministic hooks back this ritual** — the game repo's `.claude/settings.json` +
`scripts/hooks/`, with state under `Library/ClaudeHookState/`. What each signal means and how
to clear it:

- **Stop block listing `.cs` files** = those files were edited with no `refresh_unity` since.
  Clear it by running the ritual above (refresh → fresh domain reload → `error CS` check →
  the tests the change touches if behavior changed), or state explicitly why verification isn't needed, then
  finish. It reminds **once per edit** (game repo, w500): a new edit of a file re-arms it.
  Verified another way (a batchmode `-logFile` compile or a player build log with no
  `error CS`, or a green CI run at a commit holding the edits)? Record it once and the files
  clear: `python scripts/hooks/cs-verified.py --how "<what>" --log <log>` or
  `--ci-run <run id> --commit <sha>`. The script checks the evidence and refuses what does not
  hold; never record a check you did not run.
- **Missing-`.meta` warning after a refresh** = the named new `.cs` files were NEVER imported —
  the false-green trap above is live for them; force a reimport / `scope=all` refresh and
  confirm the `.meta` before trusting any result.
- **Crown-jewel warning on an Edit/Write** = the target matches a glob in
  `Documentation/Crown-Jewel-Surfaces.md` — determinism-critical, driver-only edit territory;
  non-blocking, but re-read the tier rules before proceeding.
- Hooks **fail open** (a broken hook exits silently rather than bricking the session), so hook
  silence is a missing signal, not proof of a clean state — the ritual itself stays binding.

**Bridge console caveat** (Windows box): `read_console` reliably returns warnings/errors/
exceptions but generally NOT plain `Debug.Log` entries — never treat "0 log entries" as proof
a log-line marker didn't fire. It also returns from the START of its buffer rather than the
tail, so pass `filterText` to find recent lines instead of asking for the last N. For Log-level
markers, use a state probe via `execute_code` instead; it compiles via Roslyn on Windows as
well as macOS.

This applies to BOTH editors in a paired run — the clone (`../<project root>_clone_0`) has the
same stale-assembly trap (see the `determinism-audit` skill).

## Unity slots: every Unity launch takes one

**Every Unity process on a machine counts toward its editor limit** (`max_unity`), whoever
started it: sandbox editors, the owner's own, `-batchmode` builds and test runs, the clone editor
of a paired run, editors scripts start. AssetImportWorkers, bcl.exe and built players do not
(w469, Lothsahn on 2026-10-05, after LothDesktop hit 63 of 64 GB with one editor and three
batch builds while its limit of 3 counted one; FF Factory `docs/unity-lifecycle.md`, "Unity
slots").

- Your own editor goes through FF Factory's `unity start` (the `unity` tool). It is refused while
  the machine is full, over 85% RAM, or while launches wait ahead of it; the refusal names who
  holds the slots. `wake_me` and try again, or stop an editor you no longer need. Never kill
  another process's Unity to make room.
- **A PlayMode load of a big save grows an editor to 10 to 13 GB** (w1448, biscuit, 26 GB of RAM, 2026-10-18).
  `SaveCompatibilityLiveLoadTest` with a second editor up: the kernel ended 8 editors for memory between 04:16 and 05:11
  local, both sandboxes' (`journalctl -k`, the "Out of memory" lines, anon-rss 6.6 to 12.9 GB). On a small machine, run
  such a leg as a `-batchmode -runTests -testPlatform playmode` launch under `unity-slot run`, with your own editor
  stopped, and clear what an ended run left first (references/recovery.md, the Linux hang).
- **Loading many saves one after another in one editor gets it killed for memory, and a save census needs live loads**
  (w5728, biscuit, 26 GB of RAM, 2026-11-25; the landing-zone save census, game PR #4341). The kernel ended the editor at
  15:29:18 (11.5 GB) and again at 16:49:55 (17.8 GB, on the 21 MB `Just_Play_1.0.0.22` save) (`journalctl -k`).
  Restart it after about 5 loads (`mcp__machine__unity` restart), and drive the loop from a batch script that skips every
  save already in its results file, so a restart or a kill resumes instead of starting over. Count from live loads
  only: the offline save reader's landing-zone counts were unreliable in w5728 (a census of what the game does with a
  save is the game loading it).
- **`main.unity` alone takes an editor to 9 to 13 GB** (w2472, biscuit, 2026-10-28). An EditMode test that opened
  `Assets/Scenes/main.unity` additively (`EditorSceneManager.OpenScene`) grew the sandbox editor to 9.6 GB and the kernel
  ended it (04:23:10); the restarted editor reopened `main.unity` by itself (`Library/LastSceneManagerSetup.txt` lists
  it) and was ended at 13.4 GB (04:52:39) before any test ran. A test that needs one serialized value of the scene reads
  it as YAML text (`File.ReadAllText`, follow the `fileID`: `Tests.UI.JoinSpinnerCanvasTest`) instead of opening it.
  On a small machine run the EditMode classes as `unity-slot run -- <Unity> -batchmode -nographics -projectPath <worktree>
  -runTests -testPlatform EditMode -assemblyNames FFEditorTests -testFilter "<A;B>" -testResults <xml> -logFile <log>`
  with your own editor stopped: batchmode does not reopen the last scene (about 5 minutes a leg, measured). On Linux,
  take `Tests.Objectives.ControlHighlightTests` out of the filter: under `-nographics` it reads a key's display name through
  GDK and the editor dies in `gdk_x11_get_default_xdisplay` with no results XML (w2559: test_select.py's 532 classes;
  the game repo's `Documentation/Linux-Native-Build.md`, "Batch EditMode tests on Linux"). CI runs it.
- **`unity-slot run --help` is not a help flag** (w5653, beast): it queues a real run of the command `--help` and waits for a Unity slot. Read its usage in `read_rules unity`; if you started one, stop the task and end its waiter with `ff-leftovers end`.
- **A Linux player build is ended for memory at its Burst step** (w3041, biscuit, 27 GB of RAM, 2026-11-04). `Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev` under `unity-slot run`, own editor stopped: three builds of three were ended by the kernel at `GenerateNativePluginsForAssemblies` (Burst AOT; `journalctl -k`: "Out of memory: Killed process ... (Unity)", anon-rss 12.5 to 13.7 GB). The run exits 128 and leaves a partial player with its `finalfactory.x86_64`, so judge a build by its exit code and its log (`Tundra build interrupted`, `BeeDriver connection terminated`), never by the binary. For a UI tour player, set `"EnableBurstCompilation": false` in `ProjectSettings/BurstAotSettings_StandaloneLinux64.json` before the build and `git checkout -- ProjectSettings` after it: both w3041 players then built with exit 0 and no kill. Never for a timing, determinism or release build, and say it in the PR's evidence.
- **A Linux player build needs `ulimit -n 65536` and no `MONO_GC_PARAMS` nursery** (w4412, biscuit, Unity 6000.3.19f1, 2026-11-16/17). `Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev` in batchmode under `unity-slot run`: without a raised file limit Mono asserts "Requested file descriptor exceeds maximum number of files" and the build dies, so run `ulimit -n 65536` first in the shell that then starts `unity-slot run` (the editor inherits the limit). FFBox's Burst speed-up `MONO_GC_PARAMS=nursery-size=1g` (ci-release/m5-manual-build.md) got the editor killed by the kernel OOM killer there (`journalctl -k`); with the variable unset the build passed. Leave it unset on Linux.
- **A Linux player on a locked desktop runs in a private headless desktop: `scripts/private_desktop.sh`** (w5285,
  beside this file). `start "$TMPDIR/<leg>/pd"`, `. pd/env`, launch the player, `stop pd` (or `ff-leftovers end`). It
  keeps `XDG_RUNTIME_DIR` at `/run/user/<uid>` and runs the bus without gvfs or portals. Never set `XDG_RUNTIME_DIR`
  to a temp folder for a desktop session (FF Factory's guard refuses it): w994's gvfsd-fuse and document portal mounted
  inside its temp folder and the dead mounts blocked its clean-up for six weeks (w5276). Recipe and frame times: the
  project-memory `linux-headless-player-screen-check`.
- **Every other launch waits for its slot.** Use `unity-slot run [--count N] [--label "<what>"] --
  <command>` (on the PATH of every agent an FF Factory daemon runs) or the game repo's `python
  scripts/unity_slot.py run [--count N] -- <command>`. Each waits in the machine's queue, runs the
  command and frees the slot when it ends. `unity-slot status` (or `python scripts/unity_slot.py
  status`) shows who holds and who waits.
- **A run that needs several editors asks for all of them at once** (`--count 2` for a host plus
  clone pair). Never take them one at a time: two runs each holding one would wait for each
  other. The queue refuses a run that would deadlock; when that happens, release what you hold and
  ask again for everything at once.
- The repo's own scripts take their slot themselves: `build_player.sh` (both passes under one),
  the build passes of the build audits, `run_agent_channel_smoke.sh --build`,
  `bench/capture_raw.sh` (game repo `Documentation/Audit-Script-Index.md`, "Unity slots").
  Launches nested inside a run pass straight through.
- **`build_player.sh <sandbox> <sha> <mac|win|linux>` with no cache root uses the machine's shared player cache**
  (w4549, `scripts/nightly/player_cache.py`): a commit already built there prints `cached: ... build skipped` (logged
  in `<cache>/cache.log`) before any checkout check, so build a player for a pair, a rerun or a repeat diagnostic run
  this way and never into `$TMPDIR`; never delete an entry (it evicts least recently used past 24 GB / 8 entries).
  Commit a diagnostic patch so it gets its own cached sha; a flag or scenario needs no build.
  A pre-1.0 (0.50) commit's script requires the cache root as a 4th argument and builds `mac|win` only:
  `"$FF_WORKER_ROOT/player-cache"`; its player cannot run on a fenced worker (determinism-audit gotchas, w5965).
- **`build_player.sh` builds the checkout at its commit and reverts uncommitted tracked edits** (w1155: a probe change,
  a doc section and a report fix made while a build ran were gone after it). Commit before you start a build, and
  edit nothing in that tree until it ends; to build another commit (master for a before census), switch the sandbox
  to a branch at it first (`mcp__machine__switch_branch`, create_from) and back after. **The same holds for any
  `-batchmode` build of the tree** (`Editor.ShaderBenchBuild.BuildWindows` and the like): it compiles whatever is on disk
  when its compile step runs, so an edit made mid-build lands half-done (w1431: a `KnnSystem.cs` edit that called a
  package method not yet in the tree failed the build with CS1061 and cost an 8-minute bench build). Stage the next
  change outside the tree (`$TMPDIR`) and copy it in after the build ends, or once its log shows the player assemblies
  built (`PlayerScriptAssemblies/FFSpaghetti.dll`).
  It refuses to start unless HEAD is the sha it builds (exit 65) and the tracked tree is clean (exit 66), and keeps what it
  reverted as `restored.patch` beside the build (w4488).
- **After you stop your editor, `git status` before you wait or end the turn, and `git checkout -- <path>` every asset
  it rewrote on its own.** An editor that runs or quits rewrites tracked assets nobody asked it to (seen: `Assets/Localization/
  LocalizationMasterTable Shared Data.asset`, `Assets/UI/Fonts/NotoSansKR-VariableFont_wght SDF.asset`). When your sandbox is
  released (`blocked_on` CI, a long `wake_me`), FF Factory commits and pushes whatever is uncommitted (w656), so those files land in
  your pull request. w1370 (PR #1794, 2026-10-15): commit 302b276a24 carried the editor's stale localization table, which dropped
  rows master had added, and 7 `Tests.Localization.*TableRowsTest` cases failed the PR's CI. `git diff origin/master --stat` should
  list only the files you meant to change. The same two files are what `build_player.sh` means by "refused: tracked changes" (exit 66) when you start
  a build right after stopping the editor (w1403, beast slot4, 2026-10-16, twice): check `git diff --stat`, and when it is only
  their re-serialization (the localization table's long `m_Key` lines re-wrapped), `git checkout --` them and start again.
  A sandbox's editor also rewrites five `.mat` files just by loading the project (`DysonBotMapMaterial`, `DysonBotPanel`,
  `LanceDark`, `LancePink`, `LanceViolet`; w3125, BEAST slot1, 2026-11-05): `git checkout --` them before the build, never commit them.
- An editor you open by hand beside your own (the clone editor of a paired run, via
  `launch-editor.sh`) needs a held slot: `unity-slot acquire --count 1 --label "clone editor"
  --project <clone path>`, then `unity-slot release <id>` once it is closed (`--ttl`, default 120
  min). Without that, the daemon still counts the editor and nothing else starts while the machine
  is over.
- With no slot arbiter on the machine (a daemon from before w469, a machine without FF Factory)
  both commands run at once and say so.

## Art and VFX work: a Live view session (w1498)

New art or VFX for a person is iterated in a Live view session, not by build-and-clip rounds: after the 2 or 3 concept
stills, offer a session on the picked concept in its real scene, then make whatever change the person describes
(shader, material, VFX Graph, mesh, a new layer) with the editor you already hold. A shader or material edit is a
file save plus `refresh_unity` and shows in seconds with the stream up; a C# change in play mode is held by Unity until
play stops, so it costs leaving play, a compile and reload, re-entering play and reloading the save (minutes): say
which lane a change is in before you start it. Measured numbers, what updates without a reload and the final-values
hand-off (normal PR flow, a smooth built-game clip, then stop the view with `live_view stop` and the editor with
`mcp__machine__unity` stop): project-memory
[live-view-asset-iteration](../project-memory/memories/live-view-asset-iteration.md) and the game repo's
`Documentation/Live-View-Knobs.md`. The editor holds its Unity slot while the view is up, so stop both when done.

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
See [the observed false-success build](../project-memory/memories/build-report-success-with-errors.md).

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
`$TMPDIR` ([lesson](../evidence-gate/lessons/clean-up-after-yourself.md#a-listener-binds-127001-or-runs-from-a-stable-path-never-from-tmpdir-w1742)).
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

## Capturing editor memory

Use the MCP bridge — call `execute_code` to run a resident-memory breakdown that sums
`Profiler.GetRuntimeMemorySizeLong` per loaded-object category (Textures/Meshes/AudioClips/…)
plus engine totals (GfxDriver, Mono heap); `manage_profiler` covers profiler-marker captures.
(`Assets/Editor/MemorySnapshotTrigger.cs` still implements exactly this breakdown — mirror
its logic in the `execute_code` snippet.) It measures *editor-resident* memory (includes
editor-only objects), so it is for **relative before/after comparison in the same editor
state**, not absolute player numbers. This lets Claude measure memory changes itself instead
of asking the user to capture snapshots.

## Hunting native leaks and heap corruption in the editor (w3116)

Unity's `-diag-*` switches are reachable in the editor through its diagnostic switches, set from `execute_code`
by reflection:

- `UnityEngine.Debug.GetDiagnosticSwitch(name)` (non-public static) returns the switch. Set its non-public
  `persistentValue` property, not `value`: a runtime `value` does nothing. Then `mcp__machine__unity` restart.
  Set it back to `false` and restart again once you are done.
- `JobTempMemoryLeakValidation` (the editor's `-diag-job-temp-memory-leak-validation`): the "JobTempAlloc has
  allocations that are more than the maximum lifespan of 4 frames old" warning then lists each allocation with
  `state=OK/EXPIRED` and a stack. Group them by the first game (non-`UnityEngine.`/`Unity.Entities.`) Mono JIT frame.
  At the title screen there are Unity-internal ones (BatchRendererGroup, CullScene, AllocateDrawCommandsJob) from the
  editor's Step pumping: not game code. w3116 found `NetworkedReservedItemsRebuildSystem`'s undisposed TempJob array.
- `ForceDebugAllocator` with `DebugAllocatorMode` 1 decommits freed memory, so a use-after-free or an overrun faults
  at the write instead of corrupting the heap for a later free. Expect about twice the memory and a slower load.

A test that pins a native leak: run the system once to warm its query caches, then `NativeLeakDetection.Mode =
NativeLeakDetectionMode.Enabled`, `UnsafeUtility.ForgiveLeaks()`, run it again, `UnsafeUtility.CheckForLeaks()` must be
0; forgive and restore the mode in `finally` (game repo
`Assets/Tests/ConstructionBots/NetworkedReservedItemsRebuildLeakTest.cs`).
