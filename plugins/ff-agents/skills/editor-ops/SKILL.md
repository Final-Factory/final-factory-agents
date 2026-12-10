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

This core holds the rules every editor task needs. The full detail moved whole into
`references/` (w8914); read the file the table at the end names when its case comes up.
The rules here and there are binding, not advisory.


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

## The rules every run keeps

Quoted from the reference files, which hold the evidence and the steps.

**Tests** ([tests.md](references/tests.md)).

Run tests through the MCP bridge with the instance pinned: start a run with `run_tests` and
read the result with `get_test_job` with `wait_timeout` 60 (it returns as soon as the run ends, so
one call usually covers a selected run). **After a change, run the tests it touches, not the whole fast
suite** (lothsahn, 2026-10-06, w546): `python scripts/test_select.py` in the game repo reads the
branch's diff against `origin/master` (plus uncommitted files) and prints the `run_tests`
arguments: `assembly_names ["FFEditorTests"]` and `test_names`, the exact test class names.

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
  first. A run that sees half an edit reports failures that are not real (w1009).

**Before you call a red test flaky,** look at its history with `{query:"test", test:"<ClassName>"}`: a record of `fp`
labels is evidence, and a first failure is not. `never_caught` and the false-positive ranking only suggest: removing,
loosening or re-tagging a test is a person's decision.

**Burst must be ENABLED, and finished compiling, before ANY test run** (tests.md, "Before ANY test run"):
code that compiles as C# can still fail Burst, and with Burst off every job runs managed, so a green suite
proves nothing about the Burst build and slow tests time out.
**Never set it to `false`** (w5270): the option IS the user-wide EditorPref `BurstCompilation`, so "off for this
session" turns Burst off for every editor of that user on the machine (BEAST's sandbox tests ran managed for ~12 h).

**Compile verification** ([compile.md](references/compile.md)): a PASSED result does NOT prove your code
compiled; the editor keeps the last good assembly after a failed compile and ignores compiles in play mode.

**The compile verdict (the one rule; the roles and CLAUDE.md point here; compile.md, step 3).** Compiled means
BOTH: a domain reload newer than your edit (step 2's `last_domain_reload_after_unix_ms`, or a
fresh `Reloading assemblies after finishing script compilation` line in `Editor.log` after
the offset you recorded), AND no `error CS|Compilation failed|PostProcessing failed|Will not
reload` since then (grep `Editor.log` from that offset, or `read_console` with
`filterText: "error CS"`; it reads from the start of its buffer, see compile.md's caveat). A
failed compile reloads nothing, so no errors WITHOUT a fresh reload is not a verdict: report
it as a stale-assembly risk. On failure the entry gives the exact file and line.
**Prove the new code path EXECUTES, not just that it compiled** (compile.md, step 5): a fix behind a
never-matching gate (an ECS query, a `RequireForUpdate`, a feature flag) compiles, passes and never runs.

**Unity slots** ([unity-slots.md](references/unity-slots.md)).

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

**Long runs and builds** ([long-runs-and-builds.md](references/long-runs-and-builds.md)).

Keep ownership until every run reaches a terminal state; the user must never have to ask for the
verdict. In Claude Code, arm a Monitor that reports phase changes, periodic progress, and every
terminal state. In Codex, use its native wait tool when the job exposes one; otherwise poll in
the active turn with bounded waits of at most 60 seconds. After each wait, inspect both the phase
and terminal signals (`verdict`, `error`/`Exception`, build failure, process exit), report useful
progress, and wait again until completion or a concrete blocker. Do not end the turn merely
because a background command is still running.

**Start any build or `unity-slot run` in the background with `timeout` 7200000** (w3852, w3845 on biscuit, 2026-11-09).
Claude Code kills a `run_in_background` task at its default 30 minutes, and time spent waiting in the slot queue
counts (w3852 and w4488 each lost a build that way).
**Where the queue may be long** (`unity-slot status` shows others waiting), start it as `unity-slot run --detach` (w4740) and follow it with `unity-slot wait <id>`.

**A successful result label is not sufficient.** Accept a native player build only when
`BuildReport.summary.result == Succeeded` **and** `summary.totalErrors == 0`; inspect the
reported C# and Burst diagnostics as well. A guarded completion marker proves only that the
build method returned. Preserve any rejected artifact and its diagnostics, recover the exact
project editor/JIT using the existing ritual when indicated, and rebuild before live testing.
See [the observed false-success build](../project-memory/memories/build-report-success-with-errors.md).

## When to read which reference

| Read | When |
|---|---|
| [failures.md](references/failures.md) | A Unity call failed ("A Unity call failed": match the message, take its one next step; "Timeout receiving Unity response"); "No Unity Editor instances found" mid-session; a cross-machine run or an implementor leg wants your pinned editor |
| [readiness.md](references/readiness.md) | The editor or bridge is not ready, hung, or needs relaunching (with [recovery.md](references/recovery.md), which has the fixed shell commands) |
| [tests.md](references/tests.md) | Before any test run: selection, FULL SUITE, wedged jobs, the per-test history, Burst, long PlayMode jobs, throttled EditMode suites |
| [compile.md](references/compile.md) | After every code change, before you call it compiled; the stale-assembly and `.meta` traps; no MCP |
| [unity-slots.md](references/unity-slots.md) | Before you launch any Unity process (editor, batchmode build or test run, clone editor) |
| [live-view.md](references/live-view.md) | Art or VFX iteration in a Live view session |
| [long-runs-and-builds.md](references/long-runs-and-builds.md) | A player build, a paired audit, a multi-minute test job, launching a built player |
| [diagnostics.md](references/diagnostics.md) | Capturing editor memory; hunting a native leak or heap corruption |
