# editor-ops: the game repo CLAUDE.md's Build & Test, whole

Moved whole and word for word from the game repo's CLAUDE.md (Final-Factory/FinalFactory, w8976), whose Build & Test
now keeps a short kernel and points here. The rules here bind as they did there. The merge-gate list (which classes the
pull request gate runs, the gate's exact command, the moved-out guards of w7798), the timings and `init_timeout` are in
"Tests" below; [tests.md](tests.md) has the same rules in this skill's words.

## Build & Test

The full procedure (pinning, compile verification, editor recovery, `scripts/unity-bridge.py` for
shell scripts, long-run monitoring) is the **`ff-agents:editor-ops`** skill. The kernel:

- **The Unity MCP bridge is the editor-control channel** for all normal editor work (play mode,
  input, saves, state queries, compiles, tests, screenshots). Don't substitute file-based evidence
  (trigger files, log tailing, DLL-mtime watching) on your own initiative. A down, stale or hung
  bridge is yours to recover, per the skill.
- **From a shell, drive the editor only with `scripts/unity-bridge.py`'s fixed commands** (lothsahn, w4966: "Claude
  keeps trying to run bash commands ... That way it doesn't accidentally damage the install somehow?"): `wait-ready`,
  `reload-and-wait`, `play`, `stop-play`, `pause`/`unpause`, `ffauto "<cmd>" ...`, `run-tests --tests A,B|--selected`,
  `wait-for --match <text>`, `eval-file -` (a heredoc). Each has its own bounded wait and a one-line answer; never
  build a `for`/`until`/`sleep` loop around `status`, `call` or `eval` (`bridge-chain-warn.sh` says which to use).
- **Pin the instance first**: read `mcpforunity://instances`, pick the one whose `path` is under
  this working directory, `set_active_instance`. Several editors are usually connected, and an
  unpinned run can report from the wrong project.
- **A `PASSED` test result does not prove your code compiled**: play mode blocks compiles, a failed
  compile keeps the last good assembly, and a new `.cs` without a `.meta` was never imported. After
  every code change: `refresh_unity`, then the `editor-ops` skill's compile verdict (a domain reload
  newer than the edit and no `error CS` or `Compilation failed` in Editor.log since it), and confirm
  new files' `.meta`.
- **Hooks** (`.claude/settings.json`; Codex `.codex/hooks.json` via `scripts/hooks/codex-hook.py`;
  see `scripts/hooks/README.md`): a Stop block listing `.cs` files means they were edited with no
  `refresh_unity` since, so run the ritual or say why it isn't needed. It fires once per edit; if you
  verified another way (a batchmode compile or player build log with no `error CS`, or a green CI run
  at a commit holding the edits), record it once with `python scripts/hooks/cs-verified.py` and those
  files clear (w500). A missing-`.meta` warning
  after refresh means those files were never imported; a crown-jewel warning on Edit/Write marks
  driver territory. Shell edits bypass the edit hooks, and hooks fail open: their silence proves
  nothing.
- **Tests** run through the bridge (`run_tests`, poll `get_test_job`) on the pinned instance.
  **Locally, run only the tests your change touches** (lothsahn, 2026-10-06, w546):
  `python scripts/test_select.py` prints the `run_tests` arguments (`assembly_names` `FFEditorTests`
  plus `test_names`, exact class names) for this branch's diff against `origin/master`. **Never run the whole
  suite locally** (lothsahn, w4735; r290: five local runs of 37-50 min cost one feature 2.7 h, four red on unrelated
  timing tests): on FULL SUITE the selector prints the merge gate's list (`merge-gate-tests.py --local`) to run
  instead, and the PR's `Test in editmode` and master-batch run the rest. The pull request gate runs that selection plus every
  repo-wide `*Guard*`/`*Census*`/`*TableRows*`/`*Lifecycle*` class and the Localization tests, which the selection
  leaves out: before you push a new test, run the gate's exact list, `python .github/scripts/merge-gate-tests.py
  --base origin/master --names-out "$TMPDIR/gate.txt"` (w4065: `PerformanceTestCensusTest` failed CI on a new test's
  timed bound after a green local selection; w4437: without `--base` it diffs `HEAD^1`, which after you merge
  `origin/master` in is master's changes, not yours, and left out all four changed test classes). That list leaves out
  the classes in `.github/scripts/merge-gate-moved-out.json`, source-scan guards among them: after a code change also
  run its `*Guard*`/`*Census*` classes locally (w7798: #4513's `GetComponent<..>() ?? AddComponent` passed the gate and
  turned the master batch red on `NoGetComponentNullCoalesceGuardTest`, and was reverted); the whole suite runs after the merge. For #1137's change the selection ran in 75 s
  against 376 s for the full fast suite (measured, lothdesktop). Pass `test_names`, never regex
  `group_names` (16.6 s against 4.0 s for one class, measured), and give `init_timeout` 120000; a
  `run_tests` call that times out may still start, so check `get_test_job` before asking again.
  The full fast suite `FFEditorTests` (`Assets/Tests/`) only when a person asks for it;
  `FFEditorTestsSlow` (`Assets/TestsSlow/`) only when asked; play-mode `FFPlayModeTests`
  (`Assets/Scripts/PlayModeTests/`). The MCP job result is authoritative; never read the shared
  `…/LocalLow/Never Games/finalfactory/TestResults.xml`.
- **Visual changes are verified on 60 fps video, not stills** (Ben, 2026-09-29): before changing or reviewing VFX,
  shaders, animations, particles or camera feel, load `/ff-agents:watch-video` and the evidence-gate `checklists/visual.md`.
- **Check who uses a shader or material before you change it** (w438): `scripts/asset_usage.py` and a `## Used by`
  PR section, per the evidence-gate `lessons/check-who-uses-a-shared-asset.md`.
- **UI work** (a panel, the HUD, a popup, a layout): load `/ff-agents:unity-ui` and the evidence-gate `checklists/ui.md`
  first. They hold the design gate before any still reaches a person (w1399), verification in a built player as a
  player sees it (w718), and the hard rule **move only what the person asked to move** (Ben, w894: "stop moving panels
  around that I don't ask you to move around").
- **A UI element built in code has a test that it draws, and is looked at in the editor too** (lothsahn, 2026-11-16,
  w4386: "ensure a test backfills this so it never happens again"; the tech tree's lines drew in players and not in the
  editor, untested, from w646 on). A Graphic class of ours carries `[RequireComponent(typeof(CanvasRenderer))]`
  (`GraphicCanvasRendererGuardTest`), and a new or changed one gets an EditMode test that its mesh has vertices.
  Details: `docs/UI-Architecture.md`, "A Graphic built in code needs its CanvasRenderer".
- **Long background runs** (builds, paired audits): own them to a verdict, per `ff-agents:editor-ops`, "Long background runs".
- **A built player runs from the slot pool, never a sandbox or `builds/` path** (Ben, 2026-09-29: a new exe path raises
  the Windows Firewall prompt): `python scripts/nightly/player_slots.py launch`, per `ff-agents:editor-ops`, "Run a build
  from the player slot pool".
- **A branch gets CI only through a pull request** (Lothsahn, 2026-10-02). Pushing a branch starts
  nothing; open a PR, a draft is enough, to get the `Test in editmode` run. A new push cancels that
  PR's run in progress, so don't push again while you wait for a verdict. Master takes changes only
  through a PR, and a push to master is tested only when it is a release (the PR already ran the
  suite). Details: `Documentation/CI-Runs.md`.
- **A pull request merges on a fast gate; the whole suite runs after the merge** (w1180, 2026-10-13; Ben:
  "we'll just do the recommendation for the queue"). On a pull request, `Test in editmode`, master's one required
  check, compiles and runs only the EditMode classes the change touches (`scripts/test_select.py`, by exact name).
  `master-batch.yml` runs the whole EditMode suite and the smoke PlayMode test (title menu, new game, a big save, no
  error; off the gate since w1533) on master once per batch of merges and bisects a red batch to the pull request that
  broke it; that request reverts
  its merge first, then re-lands a fix. A version bump waits for no batch (w1658, lothsahn: "bumps stop waiting on the
  train, and the train skips release commits"): its own push run tests the whole suite and gates the upload, and the
  batch skips that commit. Only a batch that finished red naming a culprit holds the bump, until the culprit's revert or
  fix is merged. Off switch: `gh variable set FF_MERGE_QUEUE --body off`.
  Manual: `Documentation/Merge-Queue.md`.
- **A test that checks timing is a Performance test** (`[Category("Performance")]`, `[Explicit]`, nothing functional,
  never in CI; w1687, w1690): `ff-agents:editor-ops`, "A test that asserts on timing".
- **Every timing measurement holds an exclusive bench ticket** (w1923), one ticket for all of an A/B's legs (w4924): the
  evidence-gate `checklists/bench.md` and `Documentation/Bench-Lock.md`.
- **A timed A/B gates DONE only when the request's goal is a performance number** (lothsahn, w4924: "Timed tests gate
  only perf-goal requests; others merge and time after"). Any other change that may move performance merges on green CI;
  hand up its after-merge timing (`hand_up_requests`), reverted if it regresses.
- **Releases** (a build for players, a quick or urgent one, a pre-1.0 hotfix): `/ff-agents:ci-release`, only when Ben
  or Lothsahn asks. Never build, upload or move a Steam branch by hand.
