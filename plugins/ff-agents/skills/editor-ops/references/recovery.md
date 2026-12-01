# Editor recovery traps

Part of the `editor-ops` skill: the recovery procedures behind its "Editor readiness and
recovery" section. Open the one whose signature matches what you see.

### `busy: compiling` forever = the editor is stuck in PLAY MODE

`run_tests` returning `{"error":"busy","reason":"compiling"}` on every retry — while
`~/.unity-mcp/unity-mcp-status-<hash>.json` says `"reason":"ready"` with a fresh heartbeat and
`refresh_unity` times out waiting for readiness — means the editor is in play mode, which blocks
script compilation indefinitely. It is permanently "about to compile" and never will be.

Diagnose and clear it in two calls — do not restart the editor for this:

```csharp
// 1. execute_code — the MCP status file will NOT tell you this
return "isPlaying=" + UnityEditor.EditorApplication.isPlaying
     + " isCompiling=" + UnityEditor.EditorApplication.isCompiling;
// 2. execute_code
UnityEditor.EditorApplication.isPlaying = false;
```

`isPlaying=True isCompiling=True` that never resolves is the signature. Note `execute_code` keeps
working while play mode blocks compiles, so the bridge looks healthy. A stray
`.ff-local-automation.json` is a common cause but not the only one, so clearing play mode is the
fix even when there is no config file to blame.

### NUnit `TestCaseSource` is enumerated at DISCOVERY, not at run

A parameterized test whose source reads the filesystem (a saves folder, an artifact directory)
builds its case list when the assembly is discovered. Changing those files mid-session does not
change the case list — the next run replays the stale cases. **Force a domain reload
(`UnityEditor.EditorUtility.RequestScriptReload()`) after changing anything a `TestCaseSource`
reads**, or you will "verify" against the previous state and believe the result.

Corollary: **`[Explicit]` does not stop such a test from running.** Invoking
`run_tests(assembly_names: [...])` executes explicit tests. If a test is expensive enough that
firing it unintentionally hurts — a corpus sweep can block the editor for ~18 minutes — gate it
on something real, an environment variable checked *before* it touches the filesystem. Treat
`[Explicit]` as a label, not a guard.

### A hung BOOT is usually a native modal — relaunching reproduces it

An editor that never finishes booting is more often blocked on a modal dialog than crashed or
stuck importing. Symptom triad — all three together:

- `Editor.log` frozen at ~2 KB, last line `[Licensing::Module] Licensing Background thread has
  ended` (nothing after the licensing handshake);
- the process at **0% CPU**, state `SN`, **RSS stuck near 150 MB** (a real booting FinalFactory
  editor climbs past 1 GB within seconds);
- `mcpforunity://instances` reports `instance_count: 0` while `ps` shows a live Unity with the
  correct `-projectPath`.

**Diagnose it with `sample`, not the log** — the log will never say anything, because the modal
blocks before the next write:

```sh
sample <pid> 2 -f /tmp/unity_sample.txt && grep -A 40 "Call graph" /tmp/unity_sample.txt
```

A main-thread graph ending in `Application::InitializeProject() ->
Application::HandleDanglingSceneBackups() -> GetDialogResponse ->
EditorDialog::DisplayDecisionDialogNative -> ShowAlertDialog -> [NSAlert runModal]` means Unity
is waiting on the **"recover backed-up scene?"** decision dialog. An earlier editor CRASH left
`Temp/__Backupscenes/0.backup` behind, and EVERY subsequent launch re-pops it — so the standard
kill-and-relaunch recovery *reproduces* the hang instead of fixing it.

Fix: kill the editor (precondition-check its `-projectPath` first), delete
`Temp/__Backupscenes` and any stale `Temp/UnityLockfile`, then relaunch. Boot proceeds normally
and the bridge registers.

**Not only after a crash** (w1140, m5/slot1, 2026-10-12): `mcp__machine__unity stop` reported "quit gracefully"
right after a play-mode session in which `main.unity` had been loaded through `manage_scene load` and lifeSave played,
yet `Temp/__Backupscenes/0.backup` survived, and the next two starts (one a `restart` with `force`) both hung at this
dialog. Before stopping a sandbox editor you used in play mode, exit play mode and let the scene settle; when a start
then shows the triad above, look in `Temp/` before restarting again.

**On Linux the hang looks different, and an out-of-memory kill arms it too** (w1448, biscuit, 2026-10-18). The kernel
ended a sandbox editor for memory in the middle of a PlayMode run (`journalctl -k`, the "Out of memory" lines). The next
two starts hung, one of them a `restart` with `force`. Each log stopped at about 44 lines, ending `Successfully changed
project path to: <project>` with no `[UnityMemory] Configuration Parameters` line after it. The process was asleep in
`poll_schedule_timeout` (`cat /proc/<pid>/wchan`), and no `~/.unity-mcp` status file came for it.
`mcp__machine__unity stop` removes the stale `Temp/UnityLockfile` but not `Temp/__Backupscenes`. Stop the editor, move
`Temp/__Backupscenes` and the `Assets/InitTestScene*.unity` (+ `.meta`) files the ended PlayMode run left into
`$TMPDIR`, then start it: the editor was ready in 28 s.

**A licensing alert can block an editor that already booted** (w2293, m5/slot1, 2026-10-26). The log said
`Stdio MCP bridge is running` (or `started on attempt 2`), then every MCP call failed `Timeout receiving Unity
response`, the log filled with `MCP-FOR-UNITY: Command TCS timed out (N consecutive)`, `scripts/unity-bridge.py status`
said `bridge closed the connection`, the editor sat at 0.1 % CPU, and `screencapture` showed only black (no session
on screen, so the alert is invisible). `sample <pid> 1 | grep -B3 GetDialogResponse` named it:
`Licensing::Module::OnApplicationTick -> EnsureConnected -> GetDialogResponse -> [NSAlert runModal]`. One
`mcp__machine__unity restart` with `force` cleared it; the next editor answered `pong` and ran tests. Any responsive-
looking but silent editor at 0 % CPU: `sample` it for `runModal` and read the caller before restarting.

**After a crash the bridge's port may belong to another editor (w719).** The crashed editor's
`~/.unity-mcp/unity-mcp-status-<hash>.json` keeps its old port (e.g. 6401). If another sandbox's editor
has bound that port since, `scripts/unity-bridge.py status --project-path <yours>` connects to it and
answers for THAT project (read `projectPath` in the reply before sending anything), and
`mcpforunity://instances` stays empty until your new editor writes `reason: port_busy`, then binds
another port (6400) and turns `ready`. Wait for `ready` with your project path; never act on the old port.

**PREVENTION IS MANDATORY (Ben's call: on macOS, launch automation editors ONLY through the
game repo's `scripts/launch-editor.sh`).** Before launching it clears all three boot-wedge
hazards —
`Temp/__Backupscenes`, stale `Temp/UnityLockfile`, `Library/LastSceneManagerSetup.txt` (the
no-auto-scene guard) — resolves the editor version from `ProjectSettings/ProjectVersion.txt`,
and refuses to double-launch onto a project that already has a live editor (the `open -n`
trap). Any unclean editor death (crash, SIGKILL) re-arms the modal for the NEXT boot, and the
modal is native and pre-boot — no MCP bridge exists yet to dismiss it — so ad-hoc
`nohup Unity -projectPath …` launches WILL eventually wedge. After the script launches, open
the boot scene explicitly via MCP `execute_code` as usual. Automation editors never hold deliberate
unsaved scene work, so discarding the backups is always correct on this path.

⚠️ Deleting that backup discards unsaved SCENE edits from the crashed session — check
`git status -- '*.unity'` first. After an agent-driven play session there is normally nothing
of value there. Note `osascript`/System Events cannot enumerate the dialog (no assistive
access), so `sample` is the tool that works headlessly.

### A compile error present at BOOT stops the editor on the "Enter Safe Mode?" prompt

A compile error already on disk when the editor launches trips Unity's native **"Enter Safe Mode?"**
dialog (Ignore / Quit / Enter Safe Mode). The MCP bridge (and so `scripts/unity-bridge.py`) starts
only after the project finishes loading, so from your side the editor looks hung.
`scripts/launch-editor.sh` clears the scene-backup modal (above) but not this one.

What answers it on a sandbox editor (w1495, measured on 6000.3.19f1, Windows): FF Factory's daemon
dialog watch presses **Ignore** on its next look, every 30 s (`unity status` then shows
`auto-answered … "Enter Safe Mode?" -> Ignore`). The editor opens with the errors, and `read_console`
shows them once the bridge is up. A Mac's watch pauses while the screen is locked or the display
asleep, and Linux has none. There, a daemon with ff-factory #436 closes an editor that has sat on the
prompt for 90 s and sends you its `error CS` lines (a `[unity]` message, and `unity status`). Fix them,
then start the editor again. No launch argument avoids the prompt: `-ignoreCompilerErrors` is
batch-mode only (measured: the prompt still came), and the "Show Enter Safe Mode Dialog" preference
only enters Safe Mode, where no package code, the bridge included, runs. **Prevention: never start or
restart the editor with a compile error on disk.** Change code with the editor running, or check
first (below; project-memory `compile-check-before-you-start-the-editor`).

Recovery once a human has clicked **Enter Safe Mode**:

1. Fix the error on disk.
2. Safe Mode does **not** reliably auto-recompile on the change, and no bridge is up yet to
   ask it to.
3. What works is forcing a Refresh via a scripted keystroke:
   ```sh
   osascript -e 'tell application "Unity" to activate' -e 'delay 1' \
     -e 'tell application "System Events" to keystroke "r" using command down'
   ```
4. A clean compile exits Safe Mode and the bridge starts (~30 s). The test framework may
   **resume a persisted test run on its own** — if `run_tests` answers `tests_running`, read
   `mcpforunity://editor/state` → `tests.current_job_id` and poll that job instead of starting a
   new one.

The commonest cause is a `CS0052`/`CS0050` "inconsistent accessibility" pair — a helper struct
declared `internal` while a `public` job struct holds it as a field — left on disk across a
relaunch.

**Any assembly counts, the test assemblies too** (w1157, biscuit, 2026-10-12): a compile error left
only in `FFEditorTests` (a missing `using Tests.Framework;`) put the editor on the Safe Mode prompt
at boot just like one in `FFSystems`. The signature on a headless Linux host, where nobody sees the
dialog: `scripts/unity-bridge.py` refuses (exit 3), the editor idles at ~0% CPU and looks hung, and
`Logs/sandbox-editor*.log` ends at `AssetDatabase: script compilation time`. w1157 restarted into it
three times before checking the code offline.

**Check the code compiles before you (re)start an editor after code edits**, with Unity's own
compiler and the response file the editor last used for that assembly; no editor needed:

```sh
U=<Editor>/Data            # e.g. ~/Unity/Hub/Editor/6000.3.19f1/Editor/Data
A=FFCore; DIR=Assets/Scripts/FFCore   # one run per assembly you touched, and its asmdef folder
RSP=$(ls -t Library/Bee/artifacts/*E.dag/$A.rsp | head -1)   # newest EDITOR dag; *P.dag are player builds
OUT="$TMPDIR/csc-$A-$(date +%H%M%S)"; mkdir -p "$OUT"
sed -e "s#^-out:.*#-out:\"$OUT/$A.dll\"#" -e "s#^-refout:.*#-refout:\"$OUT/$A.ref.dll\"#" \
    -e '/^-doc:/d' -e "s#^-generatedfilesout:.*#-generatedfilesout:\"$OUT/gen\"#" "$RSP" > "$OUT/$A.rsp"
# the rsp lists only the files the editor last compiled: append the ones added since
echo >> "$OUT/$A.rsp"     # the rsp has no final newline
git ls-files "$DIR/*.cs" | while read -r f; do grep -qF "\"$f\"" "$RSP" || echo "\"$f\""; done >> "$OUT/$A.rsp"
"$U/NetCoreRuntime/dotnet" exec "$U/DotNetSdkRoslyn/csc.dll" /nostdlib /noconfig /shared "@$OUT/$A.rsp" \
  | grep -E 'error CS' | sort -u
```

No `error CS` = it compiles, against the last good reference DLLs of the assemblies it depends on,
so check the lower assemblies first (FFCore, FFComponents, FFSystems, then FFSpaghetti, then the
tests). An `error CS0103`/`CS0246` naming a type that does exist means a file is missing from the
rsp: the append line covers files in `git ls-files`; add an untracked new one by hand, and skip a
nested asmdef's folder (`find "$DIR" -name '*.asmdef'`). It never writes into `Library/`. Codegen
(ILPP) and Burst are not checked. Measured on biscuit/slot3 (w1157): the newest FFCore rsp lacked 5
files merged since; without the append it reported 3 false errors, with it none.

### A stalled RUNNING editor (Windows): system + editor modals, and FindWindow lies

Same symptom family as the boot modal but on ALREADY-RUNNING editors: process
`Responding=True` at ~0% CPU, the editor
log fills with MCP `Command TCS timed out (N consecutive)`, a requested script compilation
never starts, and `run-tests-fast.trigger` is never picked up — the editor UPDATE LOOP is
stalled, not the process. Two modal classes confirmed live, STACKED (dismissing the first
revealed the second):

1. **Windows Security firewall prompt** for a launched player build (mode-2 gate runs spawn
   one per run's fresh build path). It is a UWP window — `user32 FindWindow(null, "Windows
   Security")` returns NOTHING while it is on screen, so "no dialog found" proves nothing.
   Only a screenshot shows it. Dismiss with a DPI-aware click on **Cancel** (= keep the
   default block; localhost pairing is unaffected — whole corpus runs pass with it blocked).
2. **Unity "open scene(s) have been modified externally — Reload/Ignore"** — appears when a
   `git pull` changes an open scene on disk under a running editor (clones sharing `Assets`
   by symlink get it too). **Reload** is correct unless the editor holds deliberate unsaved
   scene work.

Recovery recipe: DPI-aware screenshot FIRST (`SetProcessDPIAware` before `CopyFromScreen`,
and capture+click in ONE process — the DPI trap is per-process and bidirectional), click the
top modal, screenshot again — modals stack, so repeat until the desktop is clean. The editor
loop resumes instantly; re-trigger whatever was queued. Both editors on a box can be stalled
by ONE system modal at the same time.

### The scene-modified modal on macOS: signature, recovery, and the prevention that beats both

This one routinely masquerades as a "slow compile". The macOS signature of a RUNNING editor blocked
by the **"open scene(s) have been modified externally — Reload/Ignore"** dialog: process alive
at ~0% CPU in state `SN`, `Editor.log` still receiving worker-thread writes — specifically the
bridge logging main-thread timeouts on every request — and the MCP bridge (`execute_code`,
`scripts/unity-bridge.py`) timing out. (Before w533 the `com.unity.pipeline` server logged
`Main thread operation timed out after 60000ms` here; that package is gone.) When things
"take a long time", suspect this FIRST, before diagnosing compiles: look at the window (Orca
computer-use, where accessibility has been granted) and click **Reload** (correct unless the
editor holds deliberate unsaved scene work). If UI automation is unavailable, kill the
path-verified editor process and use the prevention recipe below on relaunch.

**Prevention — the standard harness bring-up, which makes the dialog structurally impossible:**

1. Quit editors BEFORE any git operation that changes `.unity` files (merge, checkout, rebase).
   Clean quit from inside: `EditorApplication.delayCall += () => EditorApplication.Exit(0)` via
   `execute_code` (needs `safety_checks=false`) or `scripts/unity-bridge.py eval`.
2. Delete `Library/LastSceneManagerSetup.txt` before relaunching — the editor then auto-opens
   NO scene, so no open scene exists for a disk change to invalidate.
3. After the editor reports ready, open the boot scene explicitly from current disk state:
   `EditorSceneManager.OpenScene("Assets/Scenes/main.unity")` via `execute_code`.

Two adjacent traps:

- **`open -n` double-instance:** launching with `open -n … -projectPath X` while an
  editor already runs on X silently spawns a SECOND instance that wedges on the
  "project already open" / "another Unity instance is running" dialog and poisons probes for
  both. The race that keeps causing it: relaunching right after QUEUEING a quit (delayCall
  Exit or SIGTERM) without waiting for the old process to die. HARD RULE: after any quit/kill,
  POLL `ps -axo pid,command | grep -c "[M]acOS/Unity -projectPath <path>$"` until it reads
  ZERO, and only then launch — a fixed sleep is not a substitute. (And path-verify EVERY remote
  kill — `MacOS/Unity` also matches the licensing client.)
- **A hand-rolled "is it already running" guard must not anchor on end-of-string.** An editor
  launched with trailing args (e.g. `-logFile <path>`, used for a clone or a second checkout)
  has a cmdline that CONTINUES past the project path, so `-projectPath ${PROJECT}$` never
  matches and a second editor launches on the same project. `scripts/launch-editor.sh` matches
  `-projectPath ${PROJECT}( |$)` (trailing space OR end-of-string); use the same pattern in any
  `pgrep -f -projectPath` guard of your own.
- **Post-checkout stale assemblies look "ready":** after a `git checkout <older-rev>` under an
  editor whose Library was built at tip, `editor_status` reports ready and types shared by both
  revisions resolve — proving nothing. Verify the loaded assemblies with a symbol that exists
  in ONLY one of the two revisions (e.g. a type the newer rev added must be ABSENT after an
  older-rev checkout), then force `recompile` if wrong.

### From a shell: the fixed commands, never a hand-built chain (w4966)

lothsahn, 2026-11-21 (w4966): "Claude keeps trying to run bash commands ... Can we update its instructions so that's no
longer necessary, possibly by either putting that in a hardcoded shell script or something? That way it doesn't
accidentally damage the install somehow?" When a shell drives the editor (no MCP tools, a script, a remote editor), use
`scripts/unity-bridge.py`'s fixed commands. Each is one call with its own bounded wait (`--timeout` bounds the whole
command), prints one line, and exits 0 ok, 2 usage, 3 no bridge, 4 timed out, 5 editor error or failure, 6 timing
refused. `--project-path` defaults to the checkout the script sits in.

| Instead of | Run |
|---|---|
| a `for`/`until` loop of `status` and `sleep` until "ready" | `python scripts/unity-bridge.py wait-ready` |
| `call refresh_unity` then a wait loop; a snippet calling `RequestScriptReload` | `python scripts/unity-bridge.py reload-and-wait` (leaves play mode first; waits for a FRESH domain reload; on a failed compile exits 5 with the `error CS` lines; clears the `.cs` dirty-state hook and names a new file's missing `.meta`) |
| `eval 'EditorApplication.isPlaying = true/false;'` and a wait | `play` / `stop-play` |
| `eval 'EditorApplication.isPaused = ...'` | `pause` / `unpause` |
| an eval or heredoc around `LocalMultiplayerAutomationCommandRunner.TryExecute("ffauto:...")` | `ffauto "pointer.clear" "ui.open\|Research"`, or `ffauto -` with one command per line on stdin: stops at the first failed command (exit 5), waits each command's completion delay |
| `call run_tests` then a `get_test_job` poll loop | `run-tests --tests Tests.UI.FooTest,Tests.X.BarTest` (`--tests-file <file>`, or `--selected` for `scripts/test_select.py`'s pick; Performance excluded): prints `passed N of N`, exit 5 on a failure **or when no test matched** |
| a `for` loop re-running an eval until it prints READY | `wait-for --match READY <file.cs \| - \| --ffauto "<cmd>">` |
| `cat > file.cs <<EOF` then `eval_file file.cs` | `eval-file - <<'EOF' ... EOF` (reads stdin; no file to write or delete) |

A raw test job that matched nothing answers `total 0` and `resultState "Passed"`: a bare class name
(`GraphicCanvasRendererGuardTest`) did that on slot2 (measured, w4966); `run-tests` calls it a failure, names must be
namespace-qualified (`Tests.UI.GraphicCanvasRendererGuardTest`). The game repo's `bridge-chain-warn.sh` hook warns, and
names the command, when a Bash call builds one of the chains on the left; the fixed commands (not `eval-file`/`wait-for`,
which run arbitrary C#) are on its `.claude/settings.json` allowlist. Branches older than w4966's merge have only
`ping | status | eval | eval_file | call`.

### Shell access to the editor: `scripts/unity-bridge.py`, not a second channel

The game repo removed `com.unity.pipeline` and its loopback HTTP server (w533, PR #1154, merged
to develop 2026-10-07 as 746582e59): it started on every domain reload. `scripts/unity-cli.sh`
is now a stub that exits with a message, and the `unity` CLI, `Library/Pipeline/` and ports
7800-7849 are gone. Scripts that need the editor without an MCP client session use
`python scripts/unity-bridge.py <ping|status|eval|eval_file> --project-path <abs>`, which talks to
the same MCP for Unity bridge (`StdioBridgeHost`) the MCP tools use, found through
`~/.unity-mcp/unity-mcp-status-<hash>.json`. `status` prints the JSON shape the old
`editor_status` had; `eval '<C# body with return ...;>'` and `eval_file <file.cs>` run code in
that project. Every call times out (default 45 s) and exits non-zero with a reason: 3 = no
bridge registered for that project, 4 = no answer, 5 = the editor answered with an error
(a snippet that does not compile).

There is **no second channel any more**: when the MCP bridge is down, the main thread is stuck,
or a native modal is up, `unity-bridge.py` is down too. Recovery is therefore the editor's own
lifecycle: identify the modal (the sections above), then restart the path-verified editor (in an
FF Factory sandbox, the machine `unity` tool's `restart`, `force: true` for a frozen one), wait
for the bridge, re-pin. Use `unity-bridge.py` from a shell script that has no MCP tools, run on the editor's own machine (a
worker's ssh to another machine is refused since w7344: use `mcp__machine__timed_run` or hand it up
for the ops worker), always with `--project-path <abs>` (it hard-fails rather than guessing when the
project has no bridge). Verified on a real editor 2026-10-07 (lothdesktop/slot4): `ping` →
pong, `status` → ready, `eval` returned the value; a wrong project path exited 3 in 0.07 s.

### A long-uptime Steam client can wedge play-mode entry (~26h uptime)

A Steam client left running ~26 hours can wedge `SteamAPI_Init` (symptom: "fatal stalled
cross-thread pipe") and kill the host editor right at play-mode entry — this reads like an
editor crash but the editor itself is fine. Restart the Steam client (not the editor) first if
play mode dies at entry after a long-lived session; only chase editor/bridge recovery if a
Steam restart doesn't clear it.

### A fresh editor boot with no scene looks wedged, not hung

`launch-editor.sh` deliberately deletes `Library/LastSceneManagerSetup.txt` so the editor boots
with NO scene open (a boot-modal guard — see the `open -n`/scene-modified traps above). Entering
play mode on that empty project is NOT a hang: it produces a real, running ~26-entity empty
world that looks wedged under `EditorApplication.Step()` because nothing in it ever changes.
Open the boot scene (`main.unity`) explicitly before entering play mode — full detail and the
matching symptom in the project-memory `playmode-needs-main-scene` entry.

### A failed batch build leaves `Temp/UnityLockfile`: the next build says the project is open

`run_build_multiplayer_audit.sh` (and every audit wrapper that builds) refuses with "the project
is open in the editor (Temp/UnityLockfile present)" when the previous batchmode pass died in its
prepare step, e.g. on a compile error. With the sandbox editor stopped (`mcp__sandbox__unity`
status), delete `Temp/UnityLockfile` and rerun. Do it in its own shell call: the sandbox hook
refuses any command line that combines `taskkill` with the words `Unity` or `PowerShell`, so find
a built player's PID in one call (PowerShell tool, `Get-CimInstance Win32_Process` filtered on
your `-ffAutomationLabel`) and `taskkill /PID <n> /F` in another.

### "Scripts have compiler errors." with no `error CS` line: a stale `Library`, not the code

A batchmode build or prepare step that ends `Scripts have compiler errors.` is a code error only
when its `-logFile` holds an `error CS` line. Grep for it before blaming a commit. With none, look
for a Bee or ILPP exception that names a path outside `-projectPath`: the checkout was moved or
copied to another root, and `Library/Bee/*.dag*` still holds absolute paths to the old one.
Measured 2026-10-12 (w1114, the nightly lab's w1113): the nightly build of develop 3596c18db
failed in 80 s. Its prepare.log had 0 `error CS` lines and
`DirectoryNotFoundException: ... "D:/work/ffw/nightly/FinalFactory/Library/Bee/artifacts/1900b0aEDbg.dag/FFCore.dll.mvfrm"`
(backslashes in the log) while the project was `V:/ffw/nightly/FinalFactory`, and the `.dag` files dated from the last
run at the old root. CI's editor compile was green on pull requests containing that commit.
Recovery: delete that checkout's `Library/Bee` (the editor stopped, its slot free) and build
again; nothing in the code changes.

### A real `error CS0246` for a type that is in the tree: a stale `Library/Bee` rsp, not the code

The editor's boot and a batch player build can both fail with a real `error CS` line naming a type whose file and
`.meta` are in the checkout. The cause is an old compile response file under `Library/Bee` (one from before a branch
switch or a pull) that lists only the files of its day. The build reuses it under `--defer-dag-verification`, so the
files added since are never compiled. Measured 2026-11-16 (w4411, biscuit/slot2): after a branch switch,
`error CS0246: The type or namespace name 'JoinerLiveness' could not be found`
(`Assets/Scripts/FFCore/Network/PeerCatchUpTracker.cs:268,475`) stopped the editor at "Enter Safe Mode?" and failed
the batch build, while `JoinerLiveness.cs` was on master and in the tree. `Library/Bee/artifacts/2400b0aE.dag/FFCore.rsp`
predated the switch and left out 6 FFCore files. Deleting `Library/SourceAssetDB` did not help.
Check: `grep -c JoinerLiveness.cs Library/Bee/artifacts/*E.dag/FFCore.rsp` printed 0 while `git ls-files` listed
the file. Recovery: with the editor stopped and no batch run of yours in flight, `rm -rf Library/Bee` and build
again (w4411: 0 errors on the next build). Before that, run `git status` and `git log -1` to rule out a checkout that
really lacks the file.

### An ffsb sandbox shared by two sessions: `switch_branch` refuses, and a commit without switching

`mcp__sandbox__switch_branch` refuses while another session is mid-turn in the same sandbox, even
when that session never touches the worktree (its background agents keep it mid-turn after it
says it stopped). Ask it first (`ListAgents`, then `SendMessage`): what it reads, writes and
runs there. If the switch still refuses and the peer does not use the tree, a commit can go onto
master without moving `HEAD`:

```sh
git fetch origin && git merge origin/master           # the checked-out branch is now master + its own work
git diff --stat HEAD origin/master -- <your files>    # must be empty: their base equals master
export GIT_INDEX_FILE="$(git rev-parse --git-dir)/tmp.index"
git read-tree origin/master
git update-index --add <changed and new files>         # runs the same filters as git add (LFS, line endings)
git update-index --force-remove <deleted files>
commit=$(git commit-tree "$(git write-tree)" -p origin/master -F message.txt)
git update-ref refs/heads/<new-branch> "$commit"; unset GIT_INDEX_FILE
git push origin <new-branch>
```

Then put the working tree back (`git checkout -- <files>`, delete the new files). The runs were
made on master plus the checked-out branch plus the change, so say so in the PR; CI runs the
suite on the branch as pushed.

### The branch-switch hook also refuses `git checkout <branch>` in a temp clone

In an FF Factory sandbox whose Unity editor runs, the PreToolUse hook refuses any Bash command
holding `git checkout <branch>` or `git checkout -b`, even inside a one-off clone of another repo
under `$TMPDIR`, and refuses the whole command line, so nothing before it runs either (w787, the
m3: checking out a `final-factory-agents` PR branch in a temp clone was refused with "blocked
while this sandbox's Unity editor is running"). `switch_branch` only moves the sandbox's own
worktree. The game repo at another commit (to build it or time an A/B arm) is never a clone: build it in the sandbox,
one commit at a time (`switch_branch` with create_from, or `git checkout --detach <sha>` with the editor stopped). The
guard refuses a full `git clone` of the game repo and the retired `scratch_clone.sh` (w3703: such clones reached 43 GB
on V: and 48 GB on F:); a scripts-only clone is `--sparse` with `GIT_LFS_SKIP_SMUDGE=1` (project-memory
`delegated-implementors-on-ff-sandboxes.md`). In a temp clone of another repo, start on the branch with
`git clone -b <branch> <url> <dir>`, bring
a pushed branch up to date with `git merge origin/<base>` (never a rebase), and open a new branch
by pushing a refspec from wherever you are: `git push origin HEAD:refs/heads/<new-branch>`.
The hook reads the command text, so those words inside a `-m` message or a `gh pr create --body`
trip it too: write the message to a file and pass `-F <file>` / `--body-file <file>`.

### A pull while the editor starts rewrites `.meta` files: the boot fails and a new game throws missing singletons

**Signature** (w966, 2026-10-10, Ben's m5 clone on develop 6846a8bfc): a new game in the editor throws
`MapGenerationData not found` (`FogOfWarPlane.cs:103`) and `GetSingleton<FFCore.Objectives.ObjectivesTracker>()
... there are none` (`ObjectivesTrackingSystem.ResetObjectives`, called from `TitleScreenManager.StartNewGameImpl`).
Neither is the bug. The first error of the session, earlier in `Editor.log`, is the boot failure `Something went
wrong with game initialization in the Start Controller` (`StartController.cs:541`), here caused by `No sprite found
for item Battery` (`InventoryItem.cs:208`, raised from `ConfigLoadingUtil.SetupItemConfigArrays` when an item
config's `IconSprite` is null). The title screen still comes up after a failed boot, so New Game runs on a world
whose config singletons were never made.

**Cause**: Unity was opened while `git pull` was still writing files (`Editor.log` `Date:` 02:11:37Z, `git reflog`
pull 11 s later). Its startup scan logged `A meta data file (.meta) exists but its asset
'Assets/Resources/Icons/Battery.png' can't be found` for each file the pull had unlinked and not yet rewritten.
When the file came back, Unity wrote a fresh `.meta` with default importer settings: the icon turned from a
Sprite (`textureType: 8`) into a Default texture with no sprite, and two connector models
(`advanced-ship-assembler-connector-item.fbx`/`.blend`) got NEW GUIDs, breaking the three ship-assembler
connector prefabs that point at the old ones. The committed files were fine; develop and built players were not
affected, and other machines at the same commit booted clean.

**Diagnose**: `git status` lists `.meta` files nobody edited (`git diff` shows `textureType`/`spriteMode` reset or a
changed `guid:`), and `grep "meta data file (.meta) exists but its asset" Editor.log` names them. Always find the
first error of the session before chasing a downstream singleton error.

**Fix**: `git checkout -- <each rewritten .meta>` and let Unity reimport (focus the editor or refresh). Never
"fix" it by re-saving the importer in the editor, and don't commit the rewritten `.meta`. **Prevent**: close the
editor before a pull, or let the pull finish before opening it. Reproduced in m5/slot2 by applying the rewritten
`.meta` (boot fails with the same exception) and cleared by restoring it (new game with the Normal tutorial and
with it off, and a save load, all clean).

### Editing a file inside a native plugin bundle with the editor open strands the bridge on `port_busy`

**Signature** (macOS, MCP for Unity v10.3.0): after you write a file inside a `.bundle` under `Assets/` (w1277 put CRLF
in `Assets/Plugins/FMOD/platforms/mac/lib/resonanceaudio.bundle/Contents/Info.plist` as a negative control), the next
MCP call answers "Unity is reloading; please retry". The log shows "Reloading assemblies after forced synchronous
recompile.", then "MCP-FOR-UNITY: Port 6404 not released yet after reload; retrying same port." again and again, and
`~/.unity-mcp/unity-mcp-status-<hash>.json` stays at `"reason":"port_busy"` although `lsof -nP -iTCP:6404` shows
nobody on the port. It never recovers by itself: still stuck five minutes later, and the same both times it happened
(m5/slot3, 2026-10-14).

**Fix**: `git checkout -- <the bundle file>`, then `mcp__machine__unity` restart; the bridge comes back `ready` on the
fresh boot. **Prevent**: never edit a native bundle's files in a running editor's `Assets/`. Make a negative-control edit
on a copy outside `Assets/` (e.g. `rsync -a --exclude='*.meta'` the bundle to `$TMPDIR`), or stop the editor first.
