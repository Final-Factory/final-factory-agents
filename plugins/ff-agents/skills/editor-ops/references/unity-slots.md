# editor-ops: Unity slots

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
- **A Linux player build needs `ulimit -n 65536` and no `MONO_GC_PARAMS` nursery** (w4412, biscuit, Unity 6000.3.19f1, 2026-11-16/17). `Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev` in batchmode under `unity-slot run`: without a raised file limit Mono asserts "Requested file descriptor exceeds maximum number of files" and the build dies, so run `ulimit -n 65536` first in the shell that then starts `unity-slot run` (the editor inherits the limit). FFBox's Burst speed-up `MONO_GC_PARAMS=nursery-size=1g` (ci-release/references/manual-build.md) got the editor killed by the kernel OOM killer there (`journalctl -k`); with the variable unset the build passed. Leave it unset on Linux.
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
