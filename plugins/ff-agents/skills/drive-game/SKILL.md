---
name: drive-game
description: Drive the running Final Factory game in the Unity editor via the MCP bridge — enter play mode, press or hold keys, open the in-game menu, load saves, and take screenshots (the canonical capture recipe other skills point at; gameplay recipes in recipes.md). Use when asked to run, interact with, or screenshot the live game. Not for an ffu checkout (FFU, the Rust engine), where ffu-drive replaces it.
---

# Driving the Final Factory game from an agent runtime

**Scripts** (w2012): this skill's scripts are in `$FF_SKILLS/drive-game/` (`python "$FF_SKILLS/drive-game/check_steam_event.py"`; PowerShell `$env:FF_SKILLS`). FF Factory sets `FF_SKILLS` for its workers to the `skills` folder of the ff-agents plugin the session loaded; without it, the folder is the "Base directory for this skill" Claude Code printed above this text. Never search a disk for them: `find / -name ui_look.py` walked all of lothsahn's C: ("Stop messing with my c:"), and FF Factory's guard refuses a search of `/`, a drive or a home folder.

## ⛔ MANDATORY preflight — run BOTH checks, every time

Run these **before you start driving the game** AND **before you conclude the bridge or editor is
wedged**. No exceptions: every driving failure recorded in this project has been one of these two
checks being skipped, and each takes about ten seconds.

### Check 1 — is a scene actually open?

Read `mcpforunity://editor/state` and look at `editor.active_scene`.

| `active_scene` | Meaning | What to do |
|---|---|---|
| `name: "main"`, `path: "Assets/Scenes/main.unity"` | Correct. | Proceed. |
| `name: ""`, `path: null` | **NO SCENE IS OPEN.** | Load it before anything else (below). Do not press play, and do not diagnose anything else first. |
| any other scene | Wrong scene. | Load `main` before play. |

Pressing play with no scene (or the wrong one) **deadlocks the boot forever**: it freezes in
`playmode_transition` with `is_changing: true`, stalls right after `ConfigInitializerSystem created`,
never builds the `ItemConfig` singleton, and leaves only `Default World` + `LoadingWorld*` with no
game world. `assets.is_updating` stays `false` throughout, so it is a true deadlock — waiting longer
and pumping `Step()` will NOT fix it, no matter how many frames you pump.

```
manage_scene(action="load", path="Assets/Scenes/main.unity")
```
(Equivalent to double-clicking the scene in the Project view. Requires **Edit mode** — stop play mode
first. Re-read `editor/state` afterwards and confirm `active_scene.name == "main"`.)

⚠️ **The scene can vanish out from under you.** It is not enough to have checked once at session
start: an editor that reported `active_scene: main` earlier can later be found with `path: null` in
Edit mode, and a play session launched from that state produces the deadlock above. Re-check it at
the start of every driving attempt.

### Check 2 — are frames actually advancing?

Two `Time.frameCount` reads. Nothing else diagnoses a "frozen" game.

```csharp
return UnityEngine.Time.frameCount;   // call twice, a few seconds apart
```

| frameCount between two probes | What it means | What to do |
|---|---|---|
| **Unchanged** | Editor is occluded (backgrounded). The player loop is FROZEN, not throttled. | Pump it yourself: `EditorApplication.Step()` — see below. |
| **Advancing on its own** | Editor is visible/free-running. Healthy. | **NEVER `Step()`** — it silently pauses the editor. |
| **Advances only when you `Step()`** | Confirms the occlusion freeze. | Keep pumping; this is normal and fine. |

`play_mode.is_changing: true` for a long time on an unfocused editor is the **expected** signature of
the occlusion freeze — not a wedge. The bridge, `EditorApplication.update`, and `execute_code` all
keep answering normally while the player loop is frozen, so "the bridge responds" proves nothing
about the game. This holds on macOS and Windows alike: a transition can sit at `is_changing: true`
for half an hour purely because the window is behind others, while 300 `Step()` calls advance
`frameCount` by exactly 300.

### Never report "wedged" without both

A missing scene and an occluded editor produce nearly identical symptoms — and neither is a wedge.
State what the two checks returned when you report a problem. "The editor is stuck" with no
`active_scene` value and no frameCount pair is not a diagnosis. If a bridge call errors with
`instance not found`, re-read `mcpforunity://instances` before escalating: a domain reload drops the
session briefly and it returns on its own.

## The three "editor looks stuck" traps — tell them apart

They share symptoms. The two preflight checks separate them; guessing does not. **None of these is a
wedged editor.**

| | **No scene open** | **Occlusion freeze** | **Compile blocked on a play-mode exit** |
|---|---|---|---|
| Symptom | `is_changing: true`, boot never progresses | `is_changing: true`, boot never progresses | `activity.phase: compiling` that never ends, state `sequence` frozen |
| Tell | `active_scene.path: null` / `name: ""`; only `Default World` + `LoadingWorld*` | `is_playing: true`, editor **unfocused**, frameCount frozen | `is_playing: true` **and** `is_changing: true` while compiling |
| Cause | Play pressed with no/wrong scene loaded | OS backgrounded the editor | A `refresh_unity(compile)` was issued mid play-mode transition |
| Fix | `stop` → `manage_scene` load `main` → `play` | `Step()` pump, or the user focuses the window | `manage_editor(action=stop)` — clears it instantly |
| Do NOT | pump `Step()` — frames advance and it still never boots | stop play mode; it's not broken | conclude "hung" from a frozen `sequence` alone |

The first two are the easiest pair to confuse, because **`Step()` "works" in both** — frames advance
either way. Only `active_scene` distinguishes them, which is why Check 1 is mandatory before Check 2.
Nine hundred pumped frames will read as "boot still in progress" when the real cause is
`active_scene: null`; the world list — `Default World` + `LoadingWorld0..3` — is the confirming tell.

**Compile-blocked recovery order — do this BEFORE reporting a wedge or notifying the user:**
1. `manage_editor(action=stop)` — re-issue it even if an earlier `stop` already returned
   `"Exited play mode."`, because that success is reported optimistically and the transition can
   still be pending.
2. Re-read `editor/state`: `is_playing`/`is_changing` should both be `false`, and
   `last_domain_reload_after_unix_ms` should be NEWER than your edit.
3. Only if that does not clear it, `stop` → `play` → `stop` to force the transition through, then
   re-issue `refresh_unity`.

High process CPU does not rule out any of them — Unity keeps burning cores (Burst) while blocked.
A six-minute "compile" that clears instantly on `stop`, with the domain reload finishing seconds
later, is the compile-wedge signature.

## Sidestep all of this: attach to a BUILT PLAYER (feature 068)

Everything below — the occlusion freeze, the `Step()` pump and its caps, the bridge-timeout traps,
the focus rules around screenshots — is the price of driving an EDITOR. A windowed built player has
none of it: measured **141 fps fully occluded** (against the editor's ~2), so frames just run.

Launch it through the player slot pool, never from its build folder (a new exe path raises the
Windows Firewall prompt): `python scripts/nightly/player_slots.py launch --detach <build> -- …`.
Enforced since w4167 (lothsahn, 2026-11-14: "They should only be using sandboxes and player slots. They're triggering firewall warnings"): FF Factory's shell guard refuses a player started outside a slot, and a bash/python/PowerShell script handed one (a `$TMPDIR/builds/<sha>-win` path) unless that script starts its players through `player_slots.py launch` or `FF_LAUNCH`; `launch` refuses (exit 3) a slot whose exe has no firewall allow rule instead of starting it. Hand a tour script the build folder and let it launch through the slot.
**Not beside another worker's timed run** (w1750, lothsahn: "Why is the game player running if the worker has an exclusive lock on beast?"): while another worker holds the machine's bench lock for a timed run, `player_slots.py launch` (every launch path), `record_clip` and FF Factory's shell guard refuse a player or a clip there, with `bench lock held by worker <id> (...), until HH:MMZ`. Move the work to another machine, or wait: `--bench-wait <s>` (or `FF_BENCH_WAIT_S`) waits up to that long and starts when the hold ends. Your own timed run's players pass. `python scripts/bench/bench_queue.py status` shows the queue; the game repo's `Documentation/Bench-Lock.md`, "No players or clips beside a timed run". A refused launch exits 5.
Give it a quit timer (`-ffSoloQuitAfterSeconds <n>`), and before DONE end what `ff-leftovers list` shows and say in the report
what it ended; `ff-leftovers end` ends them (w1196: two leftover players ran 27 h and 34 h on biscuit; evidence-gate `checklists/done.md` item 4).
On a worker-root install (LothDesktop since w576) each sandbox slotK has its own two player folders, `players/slotK-0` and `slotK-1`: `launch` picks them from the sandbox it runs in, and `--peer 1` puts a same-build client in `slotK-1` (project-memory `feedback-built-players-run-from-the-slot-pool`).
Launch it with `-ffAgentControl true` and it publishes `session-{pid}.json` (port + bearer token)
under `<data root>/AgentControl/` (the data root is your sandbox's own folder on a worker install: drive-game `recipes.md`, loading saves; **wait for one written after your launch**: the folder keeps hundreds of
dead players' files, Windows reuses pids, and a stale one names a port that refuses every connection; w1232 lost 2 of
4 clip runs on beast to it, so check the file's mtime against your launch time). **Bind to YOUR player by its pid,
never the newest file there** (w1856: a worker on BEAST took the newest session file and drove another worker's player;
every player on the computer writes into that one folder): keep the pid `launch --detach` printed (its JSON also names
`agent_session`, that pid's own file), pass it on (`ff-agent --pid`, `record_clip --pid`), and if you lost it,
`python scripts/nightly/player_slots.py mine --one` prints your player and its session file from your session's leases
(evidence-gate `lessons/research-the-route-before-you-say-cant.md`, "Drive only the player you launched"); from there an outside process drives the same bounded
`ffauto` vocabulary over loopback HTTP — `POST /v1/command` instead of `execute_code`, a blocking
`GET /v1/chain/{id}?timeoutMs=…` (`ff-agent … --wait`) instead of pump-and-poll, `GET
/v1/snapshot/<scope>` instead of `observe.state`, and `GET /v1/screenshot` for a real game frame
with the overlay UI in it. **127.0.0.1, never `localhost`** — Mono's `HttpListener` answers a
`localhost` Host header with 400.

The recipe, the tier difference (a shipped player is `player-safe`; dev fixtures answer
`capability_denied`) and the cleanup rules live in the **playtest** skill, "Attach to a BUILT
PLAYER". A player launched with only plain `-ffAgentControl` counts as a person playing, so its
desync reports upload to ffintake: never hunt desyncs that way (project-memory
`feedback-no-desync-hunts-on-plain-agent-control`). Come back here when the question genuinely needs editor internals — inspecting ECS state
that no `ffauto` scope exposes, driving uGUI by reflection, or reproducing something that only
happens in the editor.

### The mouse cursor in a built player (w980)

No game capture contains the OS cursor: `/v1/screenshot`, `record_clip` and `manage_camera` show the frame without it,
and a GDI `CopyFromScreen` of the game window comes back black. A change to what `Cursor.SetCursor` shows (a tool's
cursor, the map-marker reticle) is read from Windows instead, with `read_os_cursor.ps1` beside this file
(`-PlayerPid <pid> -OutPng <icon.png>`): it moves the real mouse over the player window, reads `GetCursorInfo`, says
whether the handle is the system arrow, saves the icon alone (`DrawIconEx` into a 96x96 bitmap) and puts the mouse back.
What it needed (lothdesktop, 2026-10-13, PR #1659): `SetProcessDPIAware` first (unaware, a 1280x800 window read
640x400 and the point missed the window), and `ShowWindow(SW_RESTORE)` plus an Alt `keybd_event` before
`SetForegroundWindow` (alone, Windows refused it and the window under the mouse was File Explorer). Same handle and
byte-identical icon PNGs = the same cursor; take one control reading after cancelling the tool, whose handle must change,
so the reading is shown to follow the cursor. It refuses when `GetLastInputInfo` says the desktop was used within
`-MinIdleSeconds` (a person's mouse), but its own Alt and mouse moves reset that timer: gate the first read of a leg and
pass `-MinIdleSeconds 0` to the rest. Pair the icons with the game's screenshot of the same moment. In the PR's
Evidence, a cursor-only change is `Kind: other` with a claim row "No visible change to the rendered game frame: ...
no capture contains the OS cursor", and the cursor readings as their own MEASURED rows.

## Play faster: game speed (w931)

Ben (2026-10-10): "turn up the timescale and play the game faster because you're a computer, not a human". **Default
for agent play in single player: 4x** (`-ffGameSpeed 4` on a built player, `ffauto:game.speed|4` (dev tier) or the
console's `setGameSpeed 4` in a running game; `ffauto:game.speed` with no argument reads it). It produces the same
heartbeats k times as often, so the simulation is unchanged, only faster; `SetTimeScale` and `-ffSoloUps` do NOT do
this (the heartbeat clock is a Stopwatch, and UPS changes each step's Dt). Full reference, limits and numbers:
`Documentation/Game-Speed.md` in the game repo.

- **Stay at 1x** for: video of how it looks or feels (flicker, animation, VFX, camera, a clip for Ben); voice lines,
  subtitles, narration and tutorial card timing (FMOD and `Time.unscaledTime` do not speed up); fps, UPS, pacing or
  performance numbers; `movement.hold`, `mobilestation.drive`, `mobilestation.panelrotate` (wall-second holds).
- **Multiplayer is always 1x**: the game drops a session to 1x from the frame a client connects. A lone host with
  nobody connected speeds up like single player.
- **It needs frames**: one heartbeat per frame, so k needs 16·k fps. A windowed 60 Hz editor or player reaches 3.75x at
  most; the game lowers `Time.timeScale` to what the frame rate reaches, so it never runs ahead of the simulation.
- `ffauto:wait|N` and `movement.goto` are game time (scaled), so they still cover N game seconds.
- **Set the state a check needs; never wait for it in game time** (lothsahn, w5282, 2026-11-23: "It's silly that
  the worker is waiting an hour for the battery to fill instead of just running a command to fill it"). A full
  Battery, a stocked storage, a finished research: write it through the editor bridge (`eval-file -`) or a temporary
  editor-only script you do not commit, then save the game and load that save in the built player you film. A
  worker fill command is filed as w5338.

## Control channels

**From a shell** (no MCP tools, a script, a remote editor) use `scripts/unity-bridge.py`'s fixed commands, never a
hand-built loop (lothsahn, w4966): `play`, `stop-play`, `pause`/`unpause`, `ffauto "pointer.clear" "ui.open|X"`
(or `ffauto -` with one command per line), `wait-for --match <text> --ffauto "<cmd>"`, `eval-file -` for a
snippet, `wait-ready` after a restart. Each is one bounded call with a one-line answer; the table is editor-ops
`references/recovery.md`, "From a shell: the fixed commands".

1. **`execute_code` — the primary surface.** Compiles via Roslyn on macOS AND Windows
   (`"compiler":"roslyn"`). Use it to inspect/mutate live ECS state, drive uGUI menus by reflection,
   call `SaveGameManager`, and pump frames. It is also the RIGHT way to check Log-level progress
   markers, because `read_console` generally does not surface plain `Debug.Log` (only warnings and
   errors) — poll game state instead of grepping for log lines.
   **Caveat:** code is wrapped as a *method body* — no `using` directives, use fully-qualified names.
   Look a type's full name up before the call (`git grep -n -w -E "(class|struct|enum) <Name>" -- Assets/Scripts`,
   then its file's `namespace` line), never guess it: about 13 calls failed to compile on a short name in w4501's
   8-hour pass (2026-11-17, measured), one session four times in nine minutes. The game repo's
   `Documentation/Execute-Code-Snippets.md` has the wrapper's `using` lines and the names that failed.
2. **Trigger-file channel — keyboard input only** (`execute_code` cannot synthesize input).
   Write one command into `dev_command.trigger` at the project root with the Write tool.
   `DevCommandWatcher` (`Assets/Editor/DevCommandWatcher.cs`, `[InitializeOnLoad]`) polls it on
   `EditorApplication.update`, is readiness-gated on `InputHelper.Instance` (so you can write it any
   time without racing boot), then deletes it and injects via `InputHelper.InjectKey`.

   | Command | Effect |
   |---|---|
   | `escape` or `menu` | Inject Escape — opens/closes the in-game menu |
   | `key:<KeyCode>` | Single-frame press, e.g. `key:Tab` |
   | `key:<KeyCode>:<frames>` | Hold N frames, e.g. `key:LeftShift:30` (`GetKeyDown` once, `GetKey` for N, `GetKeyUp` at end) |

   **Reach is limited.** Injection only reaches legacy-input consumers
   (`GetKeyDown`/`GetKey`/`GetKeyUp`): Escape, discrete hotkeys, held modifiers. WASD movement and
   E/T/V/C/Space use the new Input System (`FFInput` `PlayerController` InputActions) and are
   **unreachable** — `key:W:60` will not move the player. Every panel those keys open has a
   HUD-button or `execute_code` path instead (see recipes.md).

   **Escape through ffauto** (w5059, 2026-11-22, measured in the slot2 editor):
   - `pointer.holdkey|Escape|2` reached `InputHelper.GetKeyDown` and the selection's Escape.
   - `input.keys|Escape:2` did not reach `UnitSelector`'s Escape.
   - An Escape with nothing selected opens the main menu, which pauses the game (timeScale 0). Every later leg then
     reads a frozen world, so check that the menu is closed before the next leg.
   - One Escape press has two readers: `UnitSelector`, and `UiController`'s panel-close fall-through, which deselects
     a building whose window is open. A leg that tests an Escape step must read the selection after the whole frame.
   - `pointer.moveto|x|y|screen` takes bottom-up screen coordinates (y = 0 is the bottom).
   - In an unfocused editor game view (1 fps), `ScreenCapture` rendered the world white while the overlay UI drew
     correctly, and `manage_camera` captures leave the overlay UI out. Take stills a person will see in a built player.
   **New Input System keys in an unfocused editor** (w5353, 2026-11-23, measured in the slot1 editor):
   - Keys pressed through ffauto (`input.keys`, `pointer.holdkey`) never reached `InputSystem` readers such as
     `StationOrderInput`'s L / Shift+L; its key frame stayed -1. The editor's Input System drops device input while the
     Game view has no focus.
   - Fix: in an `eval-file` snippet, set `InputSystem.settings.editorInputBehaviorInPlayMode =
     AllDeviceInputAlwaysGoesToGameView` and `backgroundBehavior = IgnoreFocus`, press the key, wait about 1.5 s, then
     put both settings back. Leaving it on broke the pointer clicks of later legs. Never save the InputSettings asset;
     check that `git status` shows it unchanged.
3. **Mouse is not injectable.** Read directly via `Input.GetMouseButton*`/`Input.mousePosition` in
   ~38 sites across ~23 files (no chokepoint); uGUI clicks go through the EventSystem. UI clicks via
   EventSystem, and Input System state from `execute_code` (w9907): recipes.md.

## `Step()` rules

```csharp
for (int i = 0; i < 300; i++) UnityEditor.EditorApplication.Step();  // one frame each, rendering included
return "frame=" + UnityEngine.Time.frameCount;                       // ALWAYS verify it advanced
```

- **Only on an occluded/frozen editor.** On a free-running editor a 300–500 Step batch advances
  frameCount by ZERO and leaves the editor **paused** — silently freezing it. In a paired MP
  session that wedges the host and times the client's join out as `ClosedByRemote`, so if a peer
  stops responding mid-session, check `EditorApplication.isPaused` FIRST.
- **Cap ~600 Steps per `execute_code` call, counting the SUM across loops in that call.** A 2800-step
  batch — and separately a loop totalling 3000 — blocked the editor main thread past the bridge
  timeout; every later call times out for minutes. A timed-out call may still have fully executed:
  re-sync with a light `frameCount` probe once the bridge answers.
- **Wall-clock command windows expire between bridge calls:**
  `ffauto:movement.hold`'s duration is WALL-CLOCK, and on an occluded editor ZERO frames run
  between `execute_code` calls — issue the hold in one call and the `Step()` pump in the next and
  the window can expire before a single frame ticks, while the command still returns success. The
  player never moves and nothing errors; a drive/trace that "did nothing" (velocity never nonzero,
  `moving_frames=0`) is the tell. **Always issue the command AND its Step-pump batch in the SAME
  `execute_code` call.** Assume the same for any other wall-clock-windowed ffauto verb.
- **Pace pumped Steps when capturing motion traces:** `Step()` pins
  `Time.deltaTime` at 20 ms while stepping much faster in real time, which trips the per-frame
  player mover's stall gate (`LocalPlayerMotionSystem`) — a trace comes back mostly `stallGated`
  in its mover-attribution column and is a BROKEN capture, not a clean one. Pace pumps to roughly
  one Step per 20 ms of wall time for motion-trace work.
- **When you finish driving, clear the pause**: `UnityEditor.EditorApplication.isPaused = false`.
  `Step()` leaves the editor paused, so skipping this makes the game look dead the moment the user
  focuses the window.
- **When you finish driving, ALSO clear the pointer**: any leg that issued `ffauto:pointer.*` MUST
  end with `ffauto:pointer.clear` (or `PlayerController.AutomationPointer.Clear()`) — on normal end
  as much as abnormal. The position override is a static (`AutomationPointer._positionOverride`)
  that survives play-mode cycles while domain reload is off, so a skipped clear leaves the user's
  NEXT session reading a frozen mouse position — selection, hover, and ability indicators all
  ignore the real mouse, which presents as a gameplay regression.

## Standard workflow

1. **Pin this project's editor instance** (`mcpforunity://instances` → `set_active_instance`), then
   read `mcpforunity://editor/state` for `ready_for_tools` and `play_mode.is_playing`.
2. **Run the MANDATORY preflight at the top of this file — Check 1 (`active_scene`) and Check 2
   (`frameCount`) — now, before `play`.** Do not skip Check 1 because you checked earlier in the
   session; the scene can be unloaded out from under you. A missing scene also looks identical to a
   wiped-Library subscene hang, so establish it first and you rule out both.
3. **A compile error also silently blocks play mode** — entering play "succeeds" but
   `Application.isPlaying` stays false. Confirm a clean compile before diagnosing a bad boot.
4. **Enter play mode:** `manage_editor` action `play`.
5. **Wait for boot: ~30–40 s of RUNNING frames, i.e. roughly 1800–2400 frames at 60fps.** Budget that
   before calling a boot slow or hung — a few hundred pumped Steps is not a boot. ❗The game boots to
   the **MAIN MENU (TitleScreen), NOT into a game**; to get in-game you must drive New Game / Load
   Game (recipes.md). Progress probes: `ItemConfig` singleton exists ≈ config loaded; a clean boot
   ends with `System Start Controller finished loading...` and no error flood.
6. **Send input:** write to `dev_command.trigger`; confirm via `read_console` filtered for
   `DevCommand` (e.g. `[DevCommand] Injected key: Escape`).
7. **Stop when done:** `manage_editor` action `stop`.

## 📸 Screenshots — THE canonical recipe (all channels)

> **Verifying UI you added or changed?** Shoot the WORST case (longest text, notice mode, all
> co-visible HUD) and fix what you see — Ben's standing rule and the layout traps:
> `project-memory` → `ui-screenshot-worst-case-before-done`.

> **Visual changes are verified on video, not stills** (Ben, 2026-09-29). Any change to VFX, shaders,
> animations, particles, camera feel or other visual presentation gets 60 fps clips, before and after,
> from gameplay angles, covering the effect's whole lifetime (`record_clip`). Review them with
> `watch_video --mode vfx` against a written description of the intended look, and step through the
> frames. The PR links the clips and the review report. Once Ben has approved a look, compare
> against that approved clip. Screenshots alone don't count. Recipe: `ff-agents:watch-video`. **Before you write "matches", hunt for what should not be there** (w895, w1015): per still or frame, list what is visible that the brief did not ask for (ghost or leftover copies, dark silhouettes, stale UI, overlaps, z-order, flicker, clipped text) and explain or fix each ([lesson](../evidence-gate/lessons/visual-fixes-are-verified-by-looking.md#hunt-for-what-should-not-be-there-w895-w1015)).
> A screen, panel or layout also goes through `ff-agents:unity-ui` and the evidence-gate's
> `checklists/ui.md`: a late-game save, every sub-view, its whole content, the classic look side
> by side, a real-rate clip for flicker (w718).

**Where review media goes** (w309, Lothsahn 2026-10-03): publish the stills, clips and review report with FF Factory's `publish_review` tool (`mcp__sandbox__publish_review` in a BEAST sandbox, `mcp__machine__publish_review` on a machine; `topic`, `files`, `note`). It puts them in the review folder on BEAST (`F:\ffsb\_review\<topic>\`) and answers the paths to put in your report and the PR. Never ssh, scp or copy review files across machines. A session without the tool (FF Factory not yet updated) keeps them in its worktree, lists the local paths, and says they are not published.

> **Single source of truth.** The `playtest` skill, `massdriver-visual-e2e`, the `game-driver`
> agent, `recipes.md`, `Documentation/Agent-Playtest-Harness.md` and `docs/UI-Architecture.md` all
> point HERE. Fix this section; don't re-copy it.

**Prerequisite, once per editor session — Free Aspect.** A blank / all-white capture is the #1
screenshot failure and it is almost always this: `ScreenCapture` reads at `Screen.width/height`,
so if the Game view is pinned to a fixed resolution larger than its docked render target the
readback fails (console: `CaptureScreenshot ... requested a region that exceeds the active Render
Target sized [W×H]`). Fix: `execute_menu_item` → `Final Factory/Dev/GameView Free Aspect`
(`Assets/Editor/DevGameView.cs` sets `selectedSizeIndex = 0` by reflection). **EDIT mode only, and
flaky for the first 1-2 calls after a compile — retry 2-3×.** Manual fallback: the Game view
toolbar's aspect dropdown → "Free Aspect". The setting persists.

**A fixed 1920x1080 Game view in PLAY mode** (w944): a docked editor view (1447x744 on BEAST) clips tall panels. For
example, a station's stop list falls below the screen, so its rows cannot be dragged or seen as a player at 1080p
would see them. Reflection works mid-play, and `Screen.width/height` read 1920x1080 on the next call:
```csharp
var asm = typeof(UnityEditor.Editor).Assembly; var gvType = asm.GetType("UnityEditor.GameView");
var sizesType = asm.GetType("UnityEditor.GameViewSizes");
var inst = typeof(UnityEditor.ScriptableSingleton<>).MakeGenericType(sizesType).GetProperty("instance").GetValue(null);
var group = inst.GetType().GetMethod("GetGroup").Invoke(inst, new object[] { (int)UnityEditor.GameViewSizeGroupType.Standalone });
// find the index i whose GetGameViewSize(i) is 1920x1080, else AddCustomSize(new GameViewSize(FixedResolution=1, 1920, 1080, "1080p")) and take the last
var gv = UnityEditor.EditorWindow.GetWindow(gvType, false, null, false);
gvType.GetMethod("SizeSelectionCallback", System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(gv, new object[] { i, null });
```
`ScreenCapture.CaptureScreenshot` then wrote full 1920x1080 stills. Set it back to Free Aspect in edit mode if a later
capture comes back blank.

**Channel A — composited `manage_camera` (DEFAULT: no focus needed, works occluded, includes the
UI overlay).**

- `manage_camera` action `screenshot`, `capture_source: game_view`, `include_image: true`,
  `max_resolution: ~640`, and **do NOT pass `camera`**.
- Why no `camera`: that renders the camera directly, which in this pipeline comes back **BLANK**
  (the game's custom `ManualCameraRenderer`) *and* excludes `ScreenSpaceOverlay` canvases. The
  default **composited** path on THIS setup includes the menu/HUD overlay.
- Occluded editor: the capture lands on the next pumped frame.

**Channel B — `ScreenCapture` + focused GameView (when Channel A returns blank/stale, or you need
a full-resolution PNG).** Writes to disk; then Read the PNG.

```csharp
var gvType = System.Type.GetType("UnityEditor.GameView, UnityEditor");
var gv = UnityEngine.Resources.FindObjectsOfTypeAll(gvType)[0] as UnityEditor.EditorWindow;
gv.Focus(); gv.Repaint();
UnityEngine.ScreenCapture.CaptureScreenshot("<scratchpad>/shot.png"); // absolute path
UnityEditor.EditorApplication.Step(); UnityEditor.EditorApplication.Step(); // capture lands in a stepped frame
```

- PNG stale/missing → no frame ran; pump more steps.
- Degenerate `Screen` dims (e.g. 2560x20) → the GameView wasn't the active target; `gv.Focus()`
  is what fixes that.
- ⚠️ **NEVER `gv.Focus()` while a blueprint is live in hand** — the OS focus click can commit the
  blueprint at whatever world position happens to be hovered. Use Channel A instead.
- This is an in-editor `EditorWindow.Focus()`, which the agent issues itself. **Nothing here requires
  the user to bring the Unity app to the foreground**, and it does not un-occlude the editor —
  the player loop still only advances on `Step()` (see Check 2 above).

**Channel C — the game camera into a RenderTexture (when A and B read back white; world-only, no UI)** (w9901,
2026-12-19, measured in the beast/slot1 editor). After the load dialog of a player's save closed, every composited
capture (A, B and `ScreenCapture`) came back pure white while the game drew fine. Rendering the camera into a texture
of your own worked, and it **includes `Graphics.RenderMesh` draws** (the station hover outlines). A camera-only
`manage_camera` capture leaves those draws out. `Camera.main` was null there, so use `Camera.allCameras[0]`. Two
`execute_code` calls, with frames run in between (`EditorApplication.Step()` or a short wait):
```csharp
// 1: point the camera at a texture
var c = UnityEngine.Camera.allCameras[0];
c.targetTexture = new UnityEngine.RenderTexture(1920, 1080, 24, UnityEngine.RenderTextureFormat.ARGB32);
// 2: read it back, give the camera back to the screen, write the PNG
var c = UnityEngine.Camera.allCameras[0]; var rt = c.targetTexture;
var prev = UnityEngine.RenderTexture.active; UnityEngine.RenderTexture.active = rt;
var tex = new UnityEngine.Texture2D(rt.width, rt.height, UnityEngine.TextureFormat.RGB24, false);
tex.ReadPixels(new UnityEngine.Rect(0, 0, rt.width, rt.height), 0, 0); tex.Apply();
UnityEngine.RenderTexture.active = prev; c.targetTexture = null;
System.IO.File.WriteAllBytes("<scratchpad>/shot.png", tex.EncodeToPNG());
UnityEngine.Object.DestroyImmediate(tex); rt.Release(); UnityEngine.Object.DestroyImmediate(rt);
```
Screen-space overlay UI is not in the still. Stills a person or a PR's Evidence relies on still come from a built
player (on BEAST, which runs no players, through `timed_place` with `via: leg`).

**World-only (no UI) — Channel C above.** Older fallback: The only way to exclude overlay UI would be the
camera-specified render, which is blank here. Nearest fallback:
`manage_camera` `capture_source: scene_view`, which always works but shows world geometry + editor
gizmos rather than the game's HUD.

## Compiling and testing around play mode

- **Recompiling stops play mode, and the editor will NOT recompile while playing.** Any change to
  `InputHelper`/watcher code requires `stop` → `refresh_unity (compile)` → wait ready → `play` →
  re-boot. Changing `InputHelper` rebuilds **FFSpaghetti** (slow).
- **`execute_menu_item` only fires in EDIT mode**, and is flaky for the first 1–2 calls after a
  compile (menu not yet registered) — retry 2–3×.
- **A cancelled/aborted `run_tests` PlayMode job wedges the bridge's test tracking permanently.**
  Every later `run_tests`/`refresh_unity` returns `"tests_running"`/`"busy"`. The state is
  server/plugin-side in memory: neither an editor restart NOR an `/mcp` reconnect clears it. Only
  recovery found (both classes are `internal`, package `com.coplaydev.unity-mcp`):
  ```csharp
  var asm = System.Reflection.Assembly.Load("MCPForUnity.Editor");
  asm.GetType("MCPForUnity.Editor.Services.TestJobManager")
    .GetMethod("ClearStuckJob", System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static)
    .Invoke(null, null);
  asm.GetType("MCPForUnity.Editor.Services.TestRunStatus")
    .GetMethod("MarkFinished", System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static)
    .Invoke(null, null);
  ```
  then `refresh_unity(compile:request, mode:force)` before the next run.
- **Long PlayMode NUnit runs driven by `Step()` on an occluded editor are unreliable** — distinct
  from the plain freeze: the run can WEDGE mid-test with `frameCount` still advancing while the
  test's own async chain (`UniTask.NextFrame()` continuations, `SaveGameManager`'s
  `WaitUntilOrTimeout` polling) stops resuming, so no new log lines ever appear. Passive waiting does
  not help. Recovery: `stop` + the bridge-wedge reset above + a forced `refresh_unity` + restart the
  run. Budget 2–3 attempts, and prefer short single-testcase runs over long corpus sweeps.
- **Don't hammer the bridge in a degraded state.** A long session with a broken boot once hung the
  editor's main thread and required force-quitting Unity.

## Files

- `Assets/Scripts/UI/InputHelper.cs` — `InjectKey(key, holdFrames)` / `InjectKeyDown(key)` plus the
  `GetKeyDown`/`GetKey`/`GetKeyUp` injection plumbing.
- `Assets/Editor/DevCommandWatcher.cs` — the trigger-file command channel.
- `Assets/Editor/DevLoadSave.cs` — load-a-save dev hook (menu `Final Factory/Dev/Load NewGame`).
- `Assets/Editor/DevGameView.cs` — forces the Game view to Free Aspect so screenshots aren't blank.
- `Assets/Editor/UnityMcpStdioAutoStart.cs` — auto-starts the stdio MCP bridge on editor open.

## Recipes

Proven, dated gameplay recipes — driving menus, starting a new game, loading saves, crafting,
abilities, blueprint placement, research, inventory, objectives, and the full tutorial playthrough
notes — live in **`recipes.md`** next to this file. Read it when you need to *play*; this file is
what you need to *drive the editor safely*.

For the **complete `ffauto:` command vocabulary** (every family, args, descriptions), read the
game repo's generated **`docs/ffauto-command-reference.md`** — do not grep
`LocalMultiplayerAutomationCommandRunner.cs`; the doc is generated from its dispatch table and
`python scripts/generate-ffauto-reference.py --check` keeps it honest.

## FF1 reference stills

**FF1 stills come from a cached FF1 player, not an editor** (w7865, lothsahn: FF1 reference stills should "stop
queueing for hours behind LothDesktop's game sandboxes"): the game repo's `scripts/stills/ff1_stills.py`
(docs/FF1-Reference-Stills.md). `find --scene <s> --size WxH` reads its library of published FF1-at-High stills
first; else one `run --batch` takes every queued request's shots from the newest ready master player in the
player cache, at High, in its own data root, with fps per still, under one shared bench ticket. It runs in any
free game sandbox on an unlocked screen (a Windows player needs a game sandbox's slot, w6348; a locked screen
stops it with exit 6, never black frames), with the editor stopped. Only offscreen prefab renders
(`FFUOracle.FF1ReferenceStills.RenderBatch`) need the editor; batch those in one call too.
