# editor-ops: Running tests, test history, Burst before tests, throttled runs

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

The game repo CLAUDE.md's Build & Test section, whole and word for word (the merge-gate list, timings, `init_timeout`, hooks, CI): [game-build-and-test.md](game-build-and-test.md) (moved w8976).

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
  mixed test you run into, you fix ([evidence-gate](../../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-timing-test-is-tagged-performance-and-checks-nothing-else-w1690-2026-10-21)).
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
  Each name is fully qualified (`Tests.Multiplayer.Settings.ResearchQueueOpTests`): a short class name
  (`ResearchQueueOpTests`) matched 0 tests (w9184, beast, 2026-12-14).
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
