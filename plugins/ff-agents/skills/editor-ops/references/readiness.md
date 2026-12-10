# editor-ops: Editor readiness and recovery

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
   ([recovery.md](recovery.md), "open -n double-instance"). Force it only after a clean quit has failed.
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
   [evidence-gate lesson](../../evidence-gate/lessons/a-person-wait-is-declared-not-polled.md)).

Known traps, with signature, diagnosis and recovery, in [references/recovery.md](recovery.md)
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
