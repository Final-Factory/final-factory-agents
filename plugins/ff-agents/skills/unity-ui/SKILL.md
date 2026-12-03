---
name: unity-ui
description: "Build and verify Final Factory's Unity uGUI screens (panels, windows, HUD, popups, Steam Deck sizing) the way a player sees them: uGUI layout pitfalls, the Deck tour, ui_check.py pixel checks, the ui_layout.py census (overlaps, drift, moves only as asked, hud-pins.json), and the design gate (design-rubric.md, ui_look.py, a fresh ui-critic). Use before changing or reviewing any UI, and before calling a UI change verified. Not for an ffu checkout (FFU, the Rust engine), where ffu-ui replaces it."
---

# Unity UI: build it, then verify it like a player

**Scripts** (w2012): this skill's scripts are in `$FF_SKILLS/unity-ui/` (`python "$FF_SKILLS/unity-ui/ui_look.py"`; PowerShell `$env:FF_SKILLS`). FF Factory sets `FF_SKILLS` for its workers to the `skills` folder of the ff-agents plugin the session loaded; without it, the folder is the "Base directory for this skill" Claude Code printed above this text. Never search a disk for them: `find / -name ui_look.py` walked all of lothsahn's C: ("Stop messing with my c:"), and FF Factory's guard refuses a search of `/`, a drive or a home folder.

The w644 Deck hub (#1251) passed a tour of 28 stills and broke on Ben's Deck: navy instead of the
game's teal-blue, Crafting cut to one row, no tech grid, the Blueprints preview off the bottom with
flickering icons, Factory info in a corner of its pane. Every check had asked "does it open and
fit", none "does it show everything and look like the game" (evidence-gate,
`lessons/verify-ui-with-full-content-like-a-player.md`). This skill is how to avoid that.

## 1. Know the UI you are changing

- Read the game repo's `docs/UI-Architecture.md` first: uGUI only (no UI Toolkit), scene-authored in
  `Assets/Scenes/main.unity`, `UiController` owns the HUD, panels toggle with `SetActive`. Its §3b
  is the structured layout (`Assets/Scripts/UI/Structured/`: `StructuredDock`, `StructuredHub`,
  `StationPanel`, `StructuredTabStrip`) and `UI/Components/WindowFit`, `KeepOnScreen`.
- **Canvas scale is not the screen.** `UiScaler.ScaleFactor` (`Assets/Scripts/UI/UiScaler.cs`)
  sets every HUD canvas's `scaleFactor` from the screen and the UI-scale setting (default 0.90 on
  desktop; 0.80 on a Deck, `InterfaceSettingsController.DeckUiScale`, w727, locked only in the
  structured layout: the classic layout has its slider back, w723). Below 1920x1080 the UI stops
  shrinking with the screen: at 1280x800 the canvas is about 1511x944 layout units at 0.80 and
  1343x839 at 0.90, against 2133x1200 at 1920x1080 at 0.90. Verify a Deck screen at 0.80 and 0.90,
  in both layouts (`specs/w644-deck-release/uiscale.md`: the classic layout holds to about 1.0).
- **Don't lock or hide a setting to make a layout pass.** w644 hid the Deck's UI-scale slider so the
  layout laid out at one scale; Ben gave it back to classic-layout Deck players (w723: "if a steam
  deck user isnt using structured layout then they should be able to use UI scale again").
  A window laid out for desktop gets about 70 % of its height on a Deck. Check sizes in canvas
  units at the real scale factor, never against a desktop Game view.
- **Reuse the existing look.** The classic windows' frame sprite and colours come from the scene's
  panels (`StructuredHub.Panel` copies a window's `Image` sprite, type and colour). A colour typed
  into code (`StructuredHub.Shade`'s `new Color(0.04f, 0.07f, 0.11f, 0.96f)`) is a style change the
  requester never saw. Copy the skin from the classic panel the screen replaces.
- **One owner per size.** Before you set a RectTransform's size or position, find who else does:
  its parent's layout group, a `ContentSizeFitter`, `WindowFit`, `ListGrow`, `KeepOnScreen`,
  `MaxHeightViewport`. Two owners alternate frame by frame, and that is flicker (the hub's own
  comment: "a second fit fighting it made the window jump").

- **One factory for pooled elements (w3208).** A list that pre-makes a pool of buttons and makes more when it runs out
  must create every element, pooled or new, through one method that wires its handlers. Quick Craft wired only its ten
  pre-made buttons, so an 11th looked craftable and did nothing on a click (`QuickCraftPanel.CreateButton`, PR #3245).
  Test it by asking for pool size + 1 and invoking the last element's `onClick`.

The uGUI rules and the pitfalls with their fixes: [ugui-pitfalls.md](ugui-pitfalls.md).

## 2. Write down what "right" means, per screen, before the first shot

One line per screen and sub-view: the requester's words (quoted), and what full content is
("Crafting: every row of the selected category's grid"; "Technology: the tree grid with nodes";
"Blueprints: the list, and a selected blueprint's preview whole on screen"; "Factory info: its
stats filling the pane"; "the colours of the classic Inventory"). Put the words in a file for
`ui_check.py shots --words`. Without this list a still can only be checked against itself.

## 3. Check the layout in the editor while you work

In play mode, with the Game view at the target size (1280x800 for the Deck) and the screen open,
run the rect audit through `execute_code` ([rect-audit.md](rect-audit.md)). It lists, for the open
UI: graphics off screen, content cut by a mask that cannot scroll, grids showing fewer rows than
they hold, scroll views whose content cannot scroll, windows using little of their pane, and big
flat fills with their colour. Fix what it lists before you build a player. It is a quick check, not
the verdict: the verdict is a built player (section 4).

**An editor still and its census must be the same size (w4779).** `PlayModeWindow.SetCustomRenderingResolution(1920,
1080, ...)` makes `ScreenCapture.CaptureScreenshot` write a 1920x1080 PNG, but `Screen.width/height` and the DeckTour
census (`Diagnostics.DeckTour.LayoutCensusForTests()`, internal, by reflection) stay at the Game view window's own size
(1974x980 on m3), so `ui_look.py colour png::census` sampled every text box about 100 px off. Set the custom rendering
resolution to the window's own size, or read `Screen.width/height` first and use that; take the PNG and the census in
the same frame; and check the census's `screen` equals the PNG's size before `colour` or `pack`. Both now refuse a
census of another size (exit 2, naming both sizes). `manage_camera screenshot` without a camera returns a 256x256 world
render with no UI overlay: use `ScreenCapture.CaptureScreenshot` into `$TMPDIR` for a UI still.

**Editor stills of a world card (w6567, m5).** `SetCustomRenderingResolution` drops the MCP bridge like a domain reload:
called before the new game started, the game never started. Call it once in game, then `scripts/unity-bridge.py
wait-ready`; at the Game view's own size (1728x917 on m5) the PNG and census matched. A world hover card shows only after
the tooltip delay: wait about 5 s after moving the pointer (`unity-bridge.py wait-for --match <text that never appears>
--timeout 5`) or the still has no card. The Debug Info panel covers cards and CleanCapture is read only in `Awake`: set
`UI.Panels.DebugInfoPanel._parent` inactive by reflection. After play, EditMode tests can fail on stale play-mode state
(`ControllerPromptsTests`, escape vs b glyph): `unity-bridge.py reload-and-wait` first (34/34 passed after it).

**A Deck tour started by hand in editor play mode (w6793, w6808).** w6808 (FinalFactory #4491) fixed the first two traps
on master. On pre-1.0 (0.50) and older builds, use the workaround for each.
- *`click` steps log "right_trigger on ..." and no button reacts.* The Input System is not the cause:
  `backgroundBehavior` and `editorInputBehaviorInPlayMode` change nothing. A tour click goes `DeckTour.Click` →
  `ScriptedSteamInput` → `SteamInputBridge` → `AutomationPointer` → `AutomationPointerInput`, with no input device.
  Steam is valid in the editor, so `SteamInputBridge` had already latched the real `SteamInputLive` (connected=false)
  before `DeckTour.Start`. The bridge read `SourceOverride` only while `_live == null`. In a player this never happens,
  because `DeckTour.Arm` sets the override before the bridge exists.
  - Fix: a late override replaces the live source (`SteamInputBridge._liveIsOverride`). Test:
    `SteamInputFeedTests.AnOverrideSetAfterSteamInputStartedReplacesIt`.
  - Workaround: set the bridge's `_live` to null by reflection right after `DeckTour.Start` (measured: the next click
    fired). It replaces the old EventSystem.RaycastAll plus ExecuteEvents hook.
- *A second tour does nothing.* `DeckTour.Active` stayed true after a tour ended. w6808 clears it in `Finish`.
  Workaround: set `DeckTour.Active` to false by reflection.
- *The census throws "The variable m_Sprite of Image has not been assigned".* The C# pattern
  `Image { sprite: not null }` lets a destroyed or fake-null sprite through.
  - Master uses Unity's `!= null` (w3181, w3310), tested in `DeckTourShapeFieldsTests`. pre-1.0 still throws.
  - Workaround on pre-1.0: set `Image.m_Sprite` to a real null by reflection. The `sprite` setter does nothing on a
    fake null.
  - Rule for new census code: read Unity objects with `!= null`, never `is`.
- *pre-1.0 only: lobby rows.* No automation hook feeds lobby rows. By reflection, call
  `UpdateState(MultiplayerSetupState.BrowseLobbies)` on `MultiplayerSetupController`, then
  `LobbyBrowser.ShowRows(rows)` (internal) on its `_lobbyBrowserPanel`.
- *pre-1.0 only: KNN package.* In a Low-integrity sandbox the KNN git package cannot resolve. For the editor or a build,
  embed it as `Packages/com.akb.knn` at `375be6b9`, the manifest's pin. Never commit the embed.

## 4. Verify in a built player, with full content

The game repo's Deck tour (`Assets/Scripts/Diagnostics/DeckTour.cs`; `docs/UI-Architecture.md`
§3b; scripts in `specs/w644-deck-release/tour/`, `scripts/deck_audit/`) drives a development player
with a scripted Deck: `-ffDeckTour <steps.json> -ffDeckTourOut <dir> -ffDeckTourSize 1280x800
[-ffDeckTourUiScale <s>] [-ffDeckTourQuit]`, launched from the slot pool
(`python scripts/nightly/player_slots.py launch <build> -- <args>`). Each `shot` saves a PNG and a
census (`<shot>.json`: small, clipped, off-screen and overlapping text, covered controls). Its `"screen"` is a
`"WxH"` string where the layout census has a `[w, h]` pair; the scripts read both through `ui_layout.screen_size` (w2799:
`ui_look.py colour` and `pack` crashed on the string), so a new script reads `"screen"` through it too.

**Not beside another worker's timed run** (w1750, lothsahn: "Why is the game player running if the worker has an exclusive lock on beast?"): while another worker holds the machine's bench lock for a timed run, `player_slots.py launch` (every launch path), `record_clip` and FF Factory's shell guard refuse a player or a clip there, with `bench lock held by worker <id> (...), until HH:MMZ`. Move the work to another machine, or wait: `--bench-wait <s>` (or `FF_BENCH_WAIT_S`) waits up to that long and starts when the hold ends. Your own timed run's players pass. `python scripts/bench/bench_queue.py status` shows the queue; the game repo's `Documentation/Bench-Lock.md`, "No players or clips beside a timed run".

- **Wake a Mac's display first (w1165).** A locked Mac whose display has gone to sleep stalls every built player at start-up
  (under 1 % CPU, `tour.log` ends at `screen WxH Windowed`, the first `waitFor` times out after 10 minutes): run
  `caffeinate -u -d -i -t <seconds>` before the launch (it wakes the display; the lock can stay). Check with
  `ioreg -n Root -d1 -a | grep -A1 IOConsoleLocked` ([project-memory](../project-memory/memories/feel-measurement-traps-2026-09-27.md)).
- **Tours stay at real speed (w931).** Most agent play runs at `-ffGameSpeed 4` (drive-game, "Play faster"), but a
  tour's waits are UI settle times and its checks include a real-rate clip and flicker, which a raised speed would
  change. Add `-ffGameSpeed` only to a tour leg that waits for the game itself to progress, and take its clips at 1x.
- **The tour is not a Deck (w770).** It hands the game a scripted Deck, forces its own window size every second and
  starts from clean prefs, so it cannot show Steam's layout choice, the Proton first-frame resolution, the Steam client
  version or touch. Say "verified on a real Deck" or "not verified on a real Deck"
  ([evidence-gate deck list](../evidence-gate/checklists/deck.md)).
- **A stored size, without forcing one (w771).** `-ffDeckTourSize none -ffDeckTourPrefs '<json>'` starts the tour from
  seeded `ResolutionWidth`, `ResolutionHeight` and `FullscreenMode` and never calls `Screen.SetResolution`; read `screen`
  in `report.json`, not the census ([deck.md](../evidence-gate/checklists/deck.md)).
- **Content.** Tour a late-game world. Load one with `{"setup": "ffauto:ui.loadgame|<save name>"}`
  (the save copied into the saves folder under a name of your own, removed afterwards). To fill a
  new world: `ffauto:cheats.enable`, then `ffauto:player.devunlock` (every technology and a starter
  pack, `LocalMultiplayerAutomationCommandRunner.ExecutePlayerDevUnlock`), `ffauto:inventory.add|
  <item>|<count>` for a full inventory. `devunlock` researches everything, so a tree that is partly
  done (the common late-game case) needs a real save. A tab that is empty in the save is "not
  verified", never PASS.
- **A clean start.** Remembered window positions (`PanelLayout`, PlayerPrefs `PanelPosition.<role>`,
  `PanelLayout.cs:95,123`) make a window "placed by the player", which the layout then skips; a Mac
  player shares PlayerPrefs with the Steam install. Clear them, or say which were set, before a tour
  (GUESS whether any merged still was affected; w741's sweep found the keys, not a bad still).
- **One language per fresh placement, one window per still (w4341).** A tour that switches language mid-session leaves
  each window where the last language put it, so the next language's stills inherit that place. Give each language a
  fresh start (a new config folder per leg, or `game_data.py` snapshot and restore), or close and reopen the window after
  each switch. Shoot the steps a player takes and the windows the game opens for them; open a window by hand only when
  the task is about it. A window short beside one the tour opened, dragged or left in an old place is SETUP; beside one
  the game opened itself it is a finding (w4341's fresh re-shoot of w4304's Station Grid beside the Solar Panel window:
  still "+3 de plus", so real and standing; design-rubric.md "Not a finding";
  evidence-gate `lessons/verify-ui-with-full-content-like-a-player.md#what-the-test-setup-made-is-not-a-ui-finding-and-a-standing-one-is-noted-not-handed-up-w4341-2026-11-15`).
- **Judge a dropped window where it opens again, not where it was dropped (w1217).** While a window is dragged and
  after the drop it sits on the drag canvas (`PersistentObjects/Canvas/PanelShowcase`), above the whole HUD, until it
  is closed. Opened again (the next session, with its saved `PanelPosition`) it is back under `GamePanels`, where the
  Player Inventory (`MiniInventory`) and the structure windows draw before `TopInfoPanel`, the top bar. A still taken
  right after the drop cannot show a header that bar will cover: for any placement claim, run a second player with
  the saved place and measure the header's points against the topmost raycast target in that census (w1217: #1581
  let a top-left drop leave 57 of 57 header points of the Player Inventory under the top bar at 1280x800, so it could
  not be dragged out or closed by its X; the drop's own still looked fine).
- **To test a HUD piece against a window, park the window by its saved place, not by a drag (w1564).** A dragged window sits on the `PanelShowcase` canvas above the whole HUD, so "HUD piece draws over a window" never shows after a drag. Write the window's `PanelPosition.<role>` into `settings.json` `values` (`game_data.py put`; the value is `version;x;y`, e.g. `1;1;1` bottom-right, `1;0.15;1` left; `0.15;1;1` is ignored) and restore the settings before every leg, since a drag persists. The fix for a strip that must go under windows is #1969's `HudUnderWindows.SitUnderFirstWindow` plus `HideWhileCovered` per piece (`specs/w1564-station-row-under-windows`).
- **A tour player that quits writes quit saves into the shared saves folder (w1413).** `-ffDeckTourQuit` leaves through
  the game's quit path, and `QuitAutosave` saves a game that has ticked unless the process carries `-ffAutomationRole`
  (`AutomationSessionArgs.IsAutomationProcess`); `-ffSoloNewGame`, `-ffDeckTour` and `-ffAgentControl` do not set it. So
  every leg writes `_autosave_sp_before_quit_<1-3>[_<source>]` (and its `.jpg`) into the saves folder every player on the
  machine shares: with a save of yours loaded or saved its source is your name's first five characters (yours to remove),
  with an unsaved new game (the station tour, `specs/w1064-craft-queue-grouping/run_station_tour.sh`) it has none and
  overwrites whichever slot came next, another run's included (w1413: two such slots at 08:28 and 08:31). After the legs,
  list `find <saves> -newermt <the run's start>` and remove only the files your legs made. That station script also passes
  no `-logFile`, so its Player.log goes to the shared default; add one when you need to prove what a leg wrote.
  **You can no longer remove them (w2486):** FF Factory's guard refuses any delete in the game's data folder but your own
  `ffa-<session>-*` save copy, so prevent them instead: give every leg `-ffAutomationRole solo` (with `-ffAutomationSave
  <your copy>` or `-ffAutomationSeed <seed>` for a new game; `specs/w2486-map-filter/tour/run_filter_tour.sh:6`). w2486's
  four such legs wrote no quit save; its three `-ffSoloNewGame` station legs wrote `_autosave_sp_before_quit_1..3` (their
  Player.log: `[QuitSave] ApplicationQuit: saving the game as ...`). Check each leg with the game repo's
  `python scripts/deck_audit/quit_save_check.py <leg>/Player.log` (exit 1 on a quit save; w4021, FinalFactory #3556), and
  give every leg `-logFile`. `player_slots.py launch` prints the same FAIL line after a foreground player with `-logFile`.
  A bare `[QuitSave]` grep is wrong: a right leg logs `[QuitSave] ApplicationQuit: not saving (AutomationProcess)`.
  w3919's `run_tour.sh` (`-ffSoloNewGame`, no role) wrote `_autosave_sp_before_quit_1` on every leg until #3556 moved it
  to `-ffAutomationRole solo -ffAutomationSeed w3919 -ffAutomationFlatMap true`. That solo path ignores
  `-ffAutomationFreeBuild` (host new games only), and `ffauto:blueprint.place` constructs a blueprint without it.
  **A loaded game does the same (w4311).** A DeckTour run with `-ffDeckTourQuit` on a loaded game wrote a quit autosave,
  `_autosave_sp_before_quit_<N>_<first characters of the save name>.zip` and `.jpg`, into the shared saves folder
  (`AppData/LocalLow/Never Games/finalfactory/UserData/saves`) that holds a person's own saves, and `game_data.py
  snapshot/restore` does not remove it. List the saves folder before and after the run; the new `_autosave_sp_before_quit_*`
  files are yours (delete only those, where the delete guard above allows it, else prevent them with `-ffAutomationRole`).
- **Development overlays are not the game.** The Debug Info counters, "Agent control ON" and Graphy
  draw in a development player and show up as overlaps and flicker; `ui_layout.py` ignores them,
  `ui_check.py` does not. Hold keys by `seconds`, not frames: a frame count is gone in a blink at
  200 fps (#1258).
- **Tools outside this folder, and two traps before a player build (w3768).** The flicker check is the game repo's
  `scripts/deck_audit/ui_check.py flicker <clip folder>` (not under `$FF_SKILLS`); `ui_layout.py` and `pr_evidence.py`
  find the game repo's hud data through `FF_GAME_REPO` (`export FF_GAME_REPO=<your worktree>`). Quitting the editor
  re-serializes a few `.mat` files (DysonBot, Lance), and `build_player.sh` refuses a tree with tracked changes: restore
  them with `git checkout -- <those files>` before the build. A dev player's title census counts as `title` since w3768
  (its Graphy counter no longer makes pins "not shown").
- **Deck tour traps for a hint or prompt (w5366).** The Deck tour forces `ControllerPrompts.Forced = Deck`, so every
  prompt shows a Deck glyph; launch the player with `-ffButtonPrompts keyboard` too to see the keyboard key ([K]). Its
  `record` frames (`clip-<name>/*.jpg`) are stored upside down: encode them with ffmpeg `-vf vflip` (ui_check flicker
  does not care). `ui_layout.py check --touched` calls an element the change adds "new, no twin before, not measured", so
  `Style:` has no delta E: take a twin on the base build (a notification toast: `ffauto:ui.notify|info|<Messages
  constant>`) and pass `--ref <its path> --ref-census <base census> --ref-shot <base still>` (the toast: delta E 1.0).
  One Escape on a whole-station selection narrows it to its Station Core, still a building; two clear it.
- **Deck tour traps for a keybinding change (w6651).** The tour's `key` steps never complete a composite rebind in a
  built player: clicking the Move row in Settings > Keybindings (`KeyboardShortcut.PerformInteractiveRebinding`) shows
  "Press a key to bind to Move: up" and waits on through every injected key (the w1784 single-key rebind used
  `StartCapture`, which does read them). Cancel it and set the binding with `ffauto:input.rebind|Move|up|<Keyboard>/upArrow`;
  that writes the live `GameInput` but fires no `OnKeybindsChanged`, so click a no-op `Reset` on another row
  (`text:Reset#3`, `UpdateKeybindsFromGameInput`) to fire it as a finished rebind would, and say in the report that the
  keys were set by command. A HUD element hidden under the pause menu (the tutorial card, `ObjectiveItem`) unsubscribes
  in `OnDisable` and misses an event raised while the menu is open: shoot it after the menu closes, then again after a
  forced redraw (`prompts:deck`, then `prompts:keyboardmouse`), which tells a stale draw (w6651: still [W] [A] [S] [D]
  until the redraw, then [Up] [Q] [S] [D]) from wrong labels.
- **Style against a classic panel when the touched element has a twin (w6701).** `ui_layout.py check --touched X`
  compares each touched element that has a twin in the before (or `--ref-census`) census with that twin, never with
  `--ref` (`style()`: `own`/`twin`), and a fragment like `ObjectiveItem` also takes in the tutorial card's animated
  `RedAlertFrame/AlertDash` (delta E 21-36 from the dash's phase). To measure against the classic look, pass `--after` a
  census that holds both the touched panel and the classic one (a station still with `MiniInventory` open), `--before` a
  census without the classic panel, and `--ref MiniInventory --ref-shot <that same still>`: the reference then comes from
  the after census and every touched element is compared with it (w6701: the card's body against the Player Inventory,
  delta E 1.8 at 1920x1080 and 5.4 at 1280x800, alpha 1.00). Read only that run's `Style:` line. For a station still in
  a HandHoldy solo new game, place Cargo Holds: the Assembler is not researched there, so `blueprint.place` drops it
  ("1 part of this blueprint is not researched yet") and Station Info stays "not shown".
- **Fix-pack traps (w3827, fixed or recorded by w3846; checklists/ui.md item 41).** A census from a player built before
  w3846 counts slots in rows a RectMask2D hides (InventoryGridFit's view) as clipped, overlapping and unreachable (w3827's
  core-open at 1280x720: 30, 4 and 4, all masked); the census skips them now (`DeckTourChecks.MaskedOut`). `ui_layout.py
  check`'s "cut off by the screen edge" measures a text's drawn glyphs (`textRect`) since w3846, not its padded box
  (stability-count: box at x 1313 on 1280, frame drawn to x 1276). Commit before `build_player.sh`: it restores tracked
  changes when it ends (w3827 lost a doc edit; the diff waits in `restored.patch` in the build's cache entry). For a fix
  pack, the critic's and `moves`' before is the commit before the regressing merge, not master (against master w3827's
  critic called the restored layout 6 "moves"). `pr_evidence.py` reads a bulleted `- Moved:` line since w3846.
- **Re-run a leg before you call a far window's move real (w4154).** In the w4145 station tour the Player Inventory
  (`MiniInventory`) sat 417 px left at 1280x800 classic in one run of the after build and back in place in the re-run,
  with the same saved `PanelPosition.Inventory` (`1;1;1`) and a different battery charge: run-to-run placement, not
  the change. A move `moves` lists far from what you changed gets one re-run of that leg before it goes in `Moved:`.
  FF Factory's Bash guard also refuses any command whose text holds the player exe's file name, a grep of a build log
  included: wait on a build by its background notice.
- **No `timeout` inside `game_data.py run` on Windows (w5032).** In `python scripts/game_data.py run -- timeout -s TERM
  <n> ...` the command runs through Windows, where `timeout` is `TIMEOUT.EXE` ("Invalid syntax"), so the player never
  starts and the leg makes no stills. End a tour player with `-ffSoloQuitAfterSeconds <n>` (and `-ffDeckTourQuit`)
  instead (`specs/w5032-hub-tab-font/tour/run_tour.sh`).
- **A window with no classic twin in the census** (a new window, w5048: UpgradeTool) leaves `ui_layout.py check`'s
  Style line saying the reference panel is missing (it said "nothing checked" before 1.35.13). Pass
  `--touched <window> --ref <window>`: each touched element is measured against its own look in the before census.
- **A new control copied from a sibling has no twin either (w6563).** `--touched X --ref Y` pairs each touched element
  only with the same path in the ref census, so PR #4440's StorageOnlyToggle/Switch, a copy of
  SortButton/AutoSortCheckbox/Switch, printed "new, no twin before, not measured" whatever `--ref` named. Measure it
  against the control it copies in the same after still with ui_layout's own `fills()` and `fill_distance()` on both
  rects (import `ui_layout` from `$FF_SKILLS/unity-ui`), and write that on the `Style:` line: "X (touched) vs Y: delta E
  0.0 (on screen), alpha 1.00 vs 1.00, same art". pr_evidence accepts it.
- **A foreground launch can be refused while the players broker is on (w6563, LothDesktop 2026-11-28).** With the
  daemon's shared lock on (`FF_PLAYER_BROKER=1`) a foreground `player_slots.py launch <build> -- ...` failed with "the
  slot pool failed: PermissionError(13, 'Permission denied')" and started nothing. `launch --detach` goes through the
  broker and works: read the `pid` from the JSON it prints, wait until that pid is gone (`tasklist //FI "PID eq <pid>"`),
  then read `tour.log`. Name the build's `player` folder (`<cache>/<sha>-win/player`), not the cache entry's name.
- **Tour traps from w4120.** (1) A `record` clip's frames (`<out>/clip-<name>/NNNNN.jpg`, where `<name>` is the step's name with each run of characters outside `A-Za-z0-9_-` turned into one `_`, so a path `a/b.c` gives `clip-a_b_c`: `DeckTour.Record`, `Safe`) are stored upside down: `ui_check.py
  flicker` reads them as they are, but a reviewable mp4 needs `ffmpeg -framerate 60 -i <clip>/%05d.jpg -vf vflip ...`,
  and you look at one frame before you publish (w4120 published two flipped mp4s first). (2) The player's seeded world
  (`-ffAutomationSeed`) is not an editor New Game: a placement that builds in the editor can sit on an asteroid in the
  player (seed w881: a station 12 tiles east never built its Spawner Chest, so `spawnerpower` failed; 14 tiles west
  built). Read each leg's `tour.log` for a failed setup before you read its stills. (3) A list fit that counts each row
  as one line overshoots its room when names wrap (`StationGridTable.FitHeight`): measure the gap from the last row (Net)
  to the window frame in the census, before and after, and compare it with the reference panel's. **Don't blame the
  list before you read the fit (w4487).** The French Station Grid's Net cut at 1280x720 classic 0.8 had no wrapped name
  (every row `lines` 1): a HUD piece's drawn rect sat 0.01 units inside the window's side, `SelectionColumn.GrowDown`'s
  strict `Keep` test took it as a floor, the window stopped at 559 instead of 599, and `WindowFit` scrolled the 1.7 units
  its parts could not give. When one language's window is shorter, compare its placed rect and height with English first,
  then run the leg with `-ffPanelTrace` and read the `[w4289 trace] grow down` and `[w4487 trace] fit` lines (max, want,
  parts, scrolls) before you change a row count.
- **Tour traps from w5828 (stop arrows on the landed stop, lothdesktop, ff-agents 1.37.43/1.37.44).** (1) A Command
  Core's window or a Landing Zone's window does not bring up the Player Inventory (`MiniInventory`; w4207 above);
  `ffauto:ui.open|playerinventory` refuses ("opens with a selected building's panel") and `ui.open|inventory` closes the
  open stop window. Select a Station Core (`ffauto:ui.selecttile|<x>|<y>` on it) and take the `pins` census on that
  shot, or `Pinned:` reports pins "not shown" (the game repo's `specs/w5828-stop-arrows/tour/make_tour.py`, its
  `inventory` shot). (2) `ffauto:hauler.conditions` in the same step batch as `hauler.addstop` is refused by the host (no
  stop 0 yet) while ffauto still reports it requested: wait 2 s after the addstops, then check it took with
  `ffauto:hauler.stops`. (3) `ffauto:station.facingaudit` logs each landing zone's facing: run it before and after a
  click to prove a rotation in a built player. (4) `pr_evidence.py`'s `Moved:` count needs every listed move marked
  asked; a transient hint (`GamePanels/MiddleInstructionText`, "[X] to enter or exit structure") that comes and goes run
  to run shows as "gone from the screen" in one pair: re-take, or use the pair of the same moment where it is present in
  both, and say so in a separate note bullet (a `not asked: reverted` line does not count toward the total). (5)
  `ui_layout.py check --shot` needs Pillow: `uv run -q --no-project --with pillow python "$FF_SKILLS/unity-ui/ui_layout.py" ...`.
  (6) `ff-leftovers end` also ends your own `unity-slot run --detach` build (the job ended with exit 64): never run it
  while a build of yours runs.
- **Keyboard labels on a tour need the Live Deck and a keyboard layout (w4879).** The tour hands the game a scripted
  Deck, so Settings > Keybindings draws controller glyphs (Redo's button is empty), and a `key` step does not switch it.
  Run with `-ffDeckTourLive` and, after the Keybindings tab is open, `{"setup": "steamLayout:community"}` then a wait:
  the list redraws with keyboard labels. The setup before the tab click makes the click fail (FinalFactory #4015).
- **A shot already writes its census; a `census:` step with a relative path lands in the repo (w4935).** Every `shot`
  writes `<shot>.png`, `<shot>.json` (the tour check report) and `<shot>.layout.json` (the layout census) in the
  `-ffDeckTourOut` folder. A `{"census": "<relative path>"}` step resolves against the player's working directory, the
  repo root when you launch from it, and left untracked `panel` and `pins` files there. Drop census steps, or give one an
  absolute path under the out folder. `ui_layout.py` and `ui_look.py ... png::census` take `<shot>.layout.json`; given
  `<shot>.json` they refuse it as a tour check report. On Windows they are Windows python: pass `cygpath -m` paths, not
  Git Bash `/f/...` ones.
- **Tour worlds on one station (w4268).** Structures you place with `ffauto:blueprint.place` join one station only
  when every gap between them holds a Connector facing Right (rotation 1, `blueprint('Connector', 1)` from the game
  repo's `scripts/deck_audit/build_audit_world.py`; it links the tiles left and right, `StationConnectionsSystem.cs`).
  w4268's first two runs left gaps, or Connectors facing Up below the row, and got separate stations, so the power
  stills showed the wrong station. The warning icons over a station (No Power and the rest) blink every 0.75 s: take
  each still twice, `{"wait": 0.8}` apart, and keep the one that shows the icon.
- **Marker, load and profile traps (w4438).** (1) `ffauto:ping.at` is rate-limited: 3 at once, then one per 2 s, and a
  ping lives about 6 s; a tour that drops more gets "You are pinging too fast" in chat and fewer pings, so drop 3, wait
  6.5 s, repeat. (2) A `key`/`press` of escape after `ffauto:ui.loadgame` opens the pause menu over every later still;
  close menus with `ffauto:ui.menu|close`. (3) A `profile:<name>` capture (`<out>/<name>.raw`, 20 s is about 600 MB) is
  read in your sandbox editor with `execute_code`: `ProfilerDriver.LoadProfile`, then per frame
  `GetHierarchyFrameDataView` (`frameTimeMs`, and the `<Class>.LateUpdate() [Invoke]` items summed by name). Four
  captures outrun the MCP reply timeout, so write the digest to a file in `$TMPDIR` and wait for the file. A dev player
  at 60 fps is vsync-bound: compare the markers' ms per frame, not the frame time. (4) On a big computer call
  `timed_place` before `bench_queue.py timed`, and start the ticket as its own `run_in_background` task (a trailing `&`
  is refused, hook w3731); a script that waits for `^granted .*time now` in the ticket's log runs the legs.
- **Regression-check traps (w4561).** (1) A regression check's critic takes its before from the commit before the
  first suspect (`#NNNN^`), so a change another PR in the range made on purpose looks new: w4561's fresh ui-critic called
  the French Station Grid "BROKEN, NEW" for growing 82 px and losing its title glyph, both w4412's own work. Pass each
  in-range PR's ask to `ui_look.py pack` with `--words`, and answer any such flag in the report by naming the PR that
  made the change. (2) A nightly scenario re-sized to a size it has no baseline for (w4561 ran `UI-w1052-deck-layout`'s
  1280x800 legs at 1280x720) ends with `env no baseline`, which is no verdict. Run the same legs on the before player and
  compare them still by still with `ui_layout.py check --before --after`. (3) In a seeded world with no fleet ships,
  Tab never opens the Fleet panel, so a "fleet" still shows only the selection. Mark the Fleet panel not checked, or
  give the world a ship first.
- **Pins need a census beside a window that holds items (w4207).** `ui_layout.py pins` counts a pin as "not shown" in
  every census it is absent from, and `pr_evidence.py` wants 0 not shown. The Player Inventory (`MiniInventory`) shows
  only beside a building window with `_showPlayerInventory` (`EntityPanel.cs:376`: a Cargo Hold, not a Connector);
  `ffauto:ui.open|inventory` opens `InvAndCraft`, not that pin, and selecting a building closes it. So give the tour one
  census with a Cargo Hold (or another item-holding building) selected and the hover card up, at 1920x1080, 1280x800
  undocked and 1280x800 docked (`LAYOUT=docked` leg), run `pins` over those, and check the touched window's own
  censuses for 0 broken separately (w4207's `make_tour.py`, FinalFactory #3628). Two PR traps from the same run: `gh pr
  edit` on FinalFactory fails with a Projects (classic) GraphQL deprecation error, so set the body with `gh api -X PATCH
  repos/<owner>/<repo>/pulls/<n> -F body=@<file>`; and `publish_review` renames a name already in the topic
  (`critic.md` became `critic-2.md`), so the PR's Critic line takes the path it answers.
- **Three traps of a station group window change on a loaded save (w4827, w4829, FinalFactory #4009, Linux development
  player, biscuit).** (1) A flying group gives the pins census no building to select: `ffauto:ui.selectstation` answers
  "no mobile station" and `ui.selecttile` on a flying station "nothing at tile". Place a Cargo Hold in open space below
  the group and select that: `inventory.add|Cargo Hold|1`, `player.setposition|<x>|<z-8>`, `blueprint.place|<blueprint('Cargo
  Hold')>|<x>|<z>` (`build_audit_world.blueprint`), `heartbeats|2`, `blueprint.drop`, wait 20, `ui.selecttile|<x>|<z>`,
  then `pointer.moveto|<x>|<y>|screen` over a station for the hover card and `ui.open|playerinventory`: one shot then holds
  all 8 pins, and in the docked layout it is what puts the dock on screen, so the census counts as docked. Make
  `{"layout": ...}` the tour's first step, and give `ui_layout.py` the `<shot>.layout.json` beside each still, not the
  `<shot>.json` check report. Recipe: the game repo's `specs/w4827-spacing-250/tour/make_census.py`. (2) A clip under 30 fps,
  which `pr_evidence.py` refuses, is not the change until master's build records the same tour slower or no slower minutes
  apart: w4827's spacing view recorded at 9.9 fps on the branch and 10 fps on master 92f8dc7 at load 22-51; a loop that
  waits for the 1-minute load (`/proc/loadavg`) under 16 before each try recorded 83 fps on its second try. (3) In the group
  window's Land mode a left click deselects the group under automation: land with a right-click, `pointer.click|1`.
- **Title-screen tour traps (w4162).** (1) A tour of a title-screen dialog passes no `-ffAutomationRole solo`: that
  role starts a new game, so the title menu is gone ("ui.modmismatch: no title menu"); with no game ticked,
  `quit_save_check.py` still found no quit save on w4162's legs. (2) `hide:` takes a kind selector,
  `hide:name:<GameObject>`; a bare `hide:<name>` matches nothing. (3) A new `ffauto:` harness command goes at the END of
  `NightlyHarnessCommands.Catalog`, with its own `NightlyHarnessCommands.Catalog[N]` line in
  `LocalMultiplayerAutomationCommandRunner.CommandCatalog` and a `CommandTiers` row; then fold `CommandTiersTest`'s golden
  with the game repo's `scripts/ffauto_catalog_hash.py` over the merge tree (w4162 inserted one mid-catalog: the index
  list shifted and dropped `ui.selectstation`). (4) On biscuit (Linux) numpy, Pillow and ffmpeg are not installed: run
  the scripts as `uv run -q --no-project --with numpy --with pillow python3 ...`, ffmpeg from `imageio-ffmpeg`
  (`imageio_ffmpeg.get_ffmpeg_exe()`). (5) A new button beside Back takes Back's skin: `FFButton Variant Action`'s
  red-orange read as destructive or disabled to the critic (run 1).
- **Debug Info in a tour (w3309).** `{"setup": "debuginfo:on"}` keeps the development read-out up in `shot` stills and
  logs `rect debug info` in `tour.log`. Its drawn lines are wider than its own RectTransform (284 against 243 px at
  1280x720): measure the union of its TMP lines' rects, not the panel's. A `record` clip does not show it (absent from all
  481 frames of a 1280x720 clip, present in the same run's stills), so its placement rests on the stills; say so in
  `Clips:`. A change that adds a tour step needs a before build of master plus only that step's commit
  (in your sandbox: `switch_branch` to a new branch created from master, cherry-pick, `build_player.sh` at the new sha): master alone fails every leg
  with "setup debuginfo:on was not run".
- **A before player of your own branch: build it in your sandbox, not a scratch clone (w3447).** For an earlier commit
  of the branch you are on, `switch_branch` to a new branch with `create_from <sha>` (editor stopped, tree clean), run
  `unity-slot run -- build_player.sh` there, tour it, then `switch_branch` back. `scratch_clone.sh` on a loaded
  LothDesktop linked its LFS files at about 11 a minute (hours for the game repo), and its `--library` copy (about
  24 GB) filled V: and held every new agent on the machine until it was deleted. `scratch_clone.sh` is retired and the
  guard refuses a full clone of the game repo (w3703): a before build waits until your editor can stop.
- **The photos' states (w764).** `specs/w764-deck-thread/` in the game repo drives the tours that reproduce a player's
  Deck photos: `make_tour.py` parts `hub`, `docked`, `classic`, `persist` (a window dragged with the `drag` step, then the
  building opened again), `reload` (a save and load, then Info), `menus` (New Game > Custom); worlds `audit` (the saved
  w644 world), `new` (a new game with the objectives card and a Command Core, wait about 75 s for the narration hold) and
  `menu`; `run_matrix.sh` runs them on two builds at 1280x800 / 0.80 and 1920x1080 / 0.90. The census has `midWord` (a word
  cut across two lines) and `shortLists` (a scrolling list that shows under 2.5 rows) beside `clipped`.
- **Every sub-view.** Per tab: select an item, hover one, open its preview or second page, scroll
  the list to the end (`at` + `press right_trigger`, `stick`). A tour that only presses R1 tests the
  tab strip.
- **A title-screen window has no HUD and no dock (w2799).** A census whose elements are all the title menu's (`MainMenuPanel(Clone)`: Mods, Settings, New Game before a game) is layout `title` (so is one with the upload or load bar, `Canvas/LoadingBars`, or a confirmation dialog over the menu, w4159): `ui_layout.py pins` counts its pins "on the title screen", not "not shown", and `pr_evidence.py` takes `1280x800 title` for both 1280x800 layouts. Tour such a window at 1920x1080 / 0.9 and 1280x800 / 0.8; no station selection or docked leg applies.
- **The pins census needs a building with storage selected (w1064).** `pr_evidence.py` has no way out of a `Pinned:` line that reads
  "not shown", and `ui_layout.py pins` shows the Player Inventory only when it is up. With the Atomic Printer selected, `ffauto:ui.open|inventory`
  failed ("toggle ran but the panel stayed closed"), the `I` key opened it in the docked layout only, and selecting a far Assembler selected
  nothing: six tours (before and after, three sizes) went by before a **Cargo Hold selected, an Assembler hovered** gave `0 broken, 0 not
  shown` at 1920x1080, 1280x800 and docked. Start from the game repo's `specs/w1064-craft-queue-grouping/make_station_tour.py`. In the docked layout the game hides the hover card while a docked window overlaps its place (`HoverCardFit.Covered`), so a docked census with a building selected counts it `covered by a docked window by design`, not `not shown`, when an undocked census of the same `pins` run measures it (w2185). `moves` and `check` list a card the window hides so `(covered at ..., by design, not counted: ...)`, not `gone from the screen` with a mark to fill (w3196: a docked window grown under the Station Grid hid it). With the inventory rail up in the classic layout (toggle `inventory-rail`), the card stands left of the rail and hides under Crafting or a building's window beside it: such a census counts it `covered by a window by design` when another census of the run shows it there, a short card under a building's window (w2651).
- **A hub tab is not "docked" to the census (w3237).** `ui_layout.py` calls a census docked only when an element's path
  holds `/StructuredDock/` or `/StructuredStation/` (`layout_of`); the structured hub's tabs (the Info tab opened with
  `ffauto:ui.open|info`) have neither, so a hub still counts as undocked and `pr_evidence.py` still asks for a `Moved:`
  at 1280x800 docked. Take that census from the station tour's docked leg (`run_station_tour.sh`) on both arms.
- **The station tour on a Mac, and a lane that cannot pin (w3050).** `run_station_tour.sh` is Windows-only: it calls `timeout`, which macOS
  lacks. On a Mac run the game repo's `specs/w1064-craft-queue-grouping/run_station_tour_mac.sh <player> [out]`, which wraps each launch in
  `perl -e 'alarm shift; exec @ARGV' 900`. For a new game with no quit save it passes `-ffAutomationRole solo -ffAutomationSeed w881
  -ffSoloObjectives HandHoldy`. `-ffAutomationRole solo` beside `-ffSoloNewGame` hangs on "Generating map", and the tour still says 0
  failures, so check `tour.log` reached its last step. The chat lane (`deck_lane.py UI-w2975-chat-station-info`) has 3 standing broken
  Station Info pins, no Player Inventory and no docked leg, so a UI PR on that lane takes its `Pinned:` line from this tour. A small touched
  piece (one craft-queue slot) is measured by `ui_layout.py check --touched <it> --ref <it>`, against its own look before
  (its twin is the element at the same path standing at the same place in its window: clones that share a path pair by a
  `sibling` index when the census carries one, then pooled list rows by their name text when every row on both sides has a
  distinct one (w4412: the Station Grid list grew by two rows and pairing by place read delta E 33.7/13.8/50.3 on
  `Rows/Row/Group` strips whose colour had not changed; a row not shown before reads `row '<name>' not shown before, not
  measured`), else by reading order inside the window, so a chosen pill meets the chosen one
  even after the window moved, w3585, w3919: matched by screen place, a moved Connector window's chosen pill met the unchosen
  one, delta E 27.8 for the same tint; a touched
  element with no twin before reads `new, no twin before, not measured` and does not fail)
  (evidence-gate, [lesson](../evidence-gate/lessons/verify-ui-with-full-content-like-a-player.md#a-tours-0-failures-is-not-a-census-read-its-log-and-take-the-pins-from-the-station-tour-w3050-2026-11-04)).
- **A tour that ran `ffauto:console.run` has the dev console open over the bottom-left HUD (w1064).** A `record` clip then shows the console, not the
  queue or panel. Take a `shot` first (it closes the console); the frames of a tour clip at 1920x1080 ran at about 75 fps, so check
  `frames.txt` before calling a clip real-rate. `make_tour.py --clip` in the same folder does it.
- **Two `ffauto:console.run|debug.hang <s>` setup steps do not make two long frames in a row (w4311).** With a
  `{"wait":0.01}` step between them, the Quantum console's own opening frames fall between the two hangs, so a frame-time
  detector (the stalled-vSync switch) never sees a back-to-back pair: neither build 47 nor the fix tripped it (measured).
  Feed measured frame times into an EditMode test instead, or use a real heavy action: a 10k-structure blueprint pickup made
  two 3.1 s frames on a loaded machine, but only about 0.85 s on an idle one.
- **A tutorial step is reached by a save, not by a count of skips (w883).** `ffauto:console.run|completeXObjectives 1` once
  per step advances at the heartbeat, not per call: 34 calls landed on the assembler step in one run and on "Open the map"
  in the next, and `completeXObjectives 33` in one call only completes the first. Skip once with a save after each call
  (`ffauto:ui.savegame|<name>-<i>` plus the `observe.state|objectives` line before it), pick the save whose logged step is
  the one you need, name the saves `ffa-<session>-<name>-<i>` (your `$TMPDIR` folder's name in front) so you can `rm -f` the rest from the saves folder with no approval, and load it with `-ffAutomationSave <name> -ffAutomationRole
  solo` for every before/after run (`specs/w819-craft-hint-border/make_tour.py --save-from`, `run_tour.sh` with `SAVE=`).
  A save made by skipping also shows what a player who skipped sees: the research steps leave their techs unlearned.
- **`devunlock` turns the tutorial off for the rest of the game (w2525).** `ffauto:player.devunlock`
  (`DeveloperUnlockNetworkOperation.cs:36`) and the console's `completeAllObjectives` (`QuantumCommandInterface.cs:1920`) call
  `ObjectivesController.DisableObjectives()`, which latches `ObjectivesMode.Off` (`ObjectivesController.cs:710`), so no later
  tutorial step ever shows: w2525's tours ran `learnTech "Mobile Stations"` after `devunlock` and never saw ManualMoveOrLand.
  For a step a technology unlocks, start a tutorial game without cheats in the editor and call
  `FFTechnology.ResearchController.LearnTechnology(new FixedString128Bytes("<tech _name>"))` (the asset's `_name`, e.g.
  "Mobile Stations", not the file name), or use a save made before the step. A still taken in the first second of a new
  objective card catches its open animation with the last line cut (w2525: a fresh ui-critic called it UGLY): wait for it to settle.
- **Wait for content.** `{"waitFor": "text:<something only the filled screen shows>"}` before each
  `shot`, not a fixed `wait`.
- **Clips at real rate.** `{"record": "<name>", "seconds": 4}` saves every frame as JPGs in
  `clip-<name>/` (with `frames.txt` for ffmpeg). Record each screen idle and while hovering and
  selecting. Never stitch the stills into a 1 fps "clip".
  **`record` runs beside the steps after it** (the game repo's `DeckTour.cs`, the `record` branch: "Runs beside the
  steps that follow it"), so follow it with `{"wait": <seconds + 1>}`, or the next step lands in the clip (w2505: a
  `ui.close|inventory` right after a 4 s `record` made all six clips show the bare world, and every clip leg ran again).
  Look at one frame of each clip before you encode the set.
  **Encode with the game repo's `scripts/deck_audit/clip_video.py <clip dir> <out.mp4> "<label>" --flip`**: it turns
  the frames upright and keeps each frame's real duration from `frames.txt`. A hand `ffmpeg -framerate <average>` call
  skips both (w4116: six mp4s came out upside down, the w819 trap again, found only on looking at a frame of the video).
  The frames come out **upside down** (w819: every `clip-*/NNNNN.jpg` is flipped vertically; the
  `shot` PNGs are not), so crop and `ui_check.py flicker --rect` in flipped coordinates, and make
  the video with `cd clip-<name> && ffmpeg -f concat -safe 0 -i frames.txt -vf vflip -c:v libx264
  -pix_fmt yuv420p out.mp4`; if `frames.txt` holds per-frame `duration` lines, it must start with
  `ffconcat version 1.0` and give each entry `option framerate 1000`, or the clip keeps about 25 of
  every 60 frames (w1491; project-memory `beast-clip-capture-and-slot-launch-traps` item 15).
  On a Linux PC without ffmpeg or pip (biscuit, w1684), `uv run --no-project --with pillow --with imageio-ffmpeg python`
  gives Pillow and a static ffmpeg (`imageio_ffmpeg.get_ffmpeg_exe()`; pass it as `FFMPEG` to `clip_video.py`). `ui_check.py
  flicker` holds every frame as full-size float32 even with `--rect` (its crop is a view), so about 600 frames at 1920x1080
  were killed for memory (exit 137): crop the frames into a new folder first (Pillow), and centre the crop and the
  `at` hover points on the window from a full frame of the clip, not from a guess at where it docks.
  `pr_evidence.py` only accepts a `Clips:` line that names `.mp4` files
  (with where the event is, "0 to 3 s"), so encode the before and after clips and publish them.
- **A tour clip's frame times are no timing evidence, and a list scrolled 0 px was never scrolled (w1908).** A tour holds
  no bench ticket, so its clips run beside other workers' timed runs: on beast the after leg's idle open clip had a median
  frame of 46.7 ms against 17.8 ms before, for the same screen, and its scroll clip half the frames. Time a scroll or an
  open in a bench player under an exclusive ticket (the game repo's `ContentShaderBench`), not from `frames.txt`. Read
  the tour log's `touch <name>: ... the list moved N px` line after every `touchDrag`: a positive `dy` drags the content
  up, toward the list's end; w1908's eight legs used `-3000`, logged "moved 0 px ... ended at 0", and their end-of-list
  stills showed the top of the list.
- **Two steps that did not do what they look like (w902, Windows development player).** (1) The title menu's Early Access notice (`PreAlphaNotice`) stayed up after `pressUntil button_menu` and after `key Escape`, and covered New Game; click `name:Continue/FFButton` first. (2) With a station selected in the classic layout, the `T` key did not open the Technology window (`selectTech` then fails: "the technology panel is not open"); hold Esc to deselect, then `{"setup": "ffauto:ui.open|technology"}`, in both layouts. Selecting a building with storage opens the Player Inventory with it, so a `ui.open|inventory` after the selection toggles it shut ("did not open"). The whole-UI tour that uses all three: the game repo's `specs/w902-ui-check/make_tour.py`.
- **Three tour traps of a circuit-condition change (w2028, Windows development player).** (1) Give the before and after
  censuses the same amount of content: a before with one condition against an after with three made the docked dock grow
  two rows and hide the pinned hover card (`HoverDescription`), which `pr_evidence.py` refuses as an unasked pin move; a
  before with three existing conditions showed nothing moved but the verdict line. (2) A language switch
  (`ffauto:ui.locale|<lang>`) re-lays the station controls strip about 20 px and it stays shifted after switching back,
  so a fresh critic called the next stills BROKEN: put language legs last in a tour. (3) The circuit tab opens with
  `name:CircuitButtonIcon` in the classic layout and `text:Circuit` docked. `ui_check.py` (flicker) is the game repo's
  `scripts/deck_audit/ui_check.py`, not in `$FF_SKILLS`; on a Windows PC without numpy run it under
  `uv run --no-project --with pillow --with numpy python`.
- **Power Grid tour traps (w2063, Linux development player).** (1) The Power Grid window's per-item rows rebuild only every
  3 real seconds (`StationGridCalculationSystem.PowerDataUpdateTimer`), so a value derived from two refreshes needs a wait
  of two refreshes (8 s) before the shot, and any staleness cut-off must exceed 3 s (a 2 s one hid every row). (2) The
  Battery is 2x1 and plugs into the grid only at its +Z end (`Step0_50_0_97BatteryPlugsIn.cs`): place it end-on under a
  powered building, and run `ffauto:player.devunlock` first or it stands unpowered. (3) `shield.raid` fails in a new world
  ("no live enemy camp to stand as the raid's source"); for a load spike switch a Spawner Chest's power off
  (`ffauto:setting.spawnerpower|off|x|z`) so storage discharges. (4) A `record` step returns at once: follow it with a
  `wait` as long as the clip. Tour: the game repo's `specs/w2063-storage-power-rows/`.
- **An icon's shape is measured, not judged by eye (w2102).** Ben caught "the overdriver bonus and production icons are
  stretched" after a fresh critic and the Shape line had passed them: the docked Station Grid's square icons drew 34x20 px
  (1.67x, under the old 2x line; `ui_layout.py shape` now judges an image of 48 px or less at 1.4x). Fix a layout-stretched
  icon with a fixed square `LayoutElement` from its scene size plus `preserveAspect`, not its live width. Prove it by the
  drawn pixels: crop each icon's census rect, take the bounding box of its colour, and compare it with the sprite's own
  alpha box (Pillow on the PNG; Tex_skill_63 is 1.24 wide to 1 tall, not square). `scripts/nightly/build_player.sh` builds
  only the sandbox's checked-out HEAD, and the harness sweeps old player builds, so take every before leg while its build
  still exists.
- **Four traps of a hover-card change (w2272, FinalFactory #2625, Mac development player).** (1) No docked 1280x800
  census shows all three hud-pins: selecting any station opens a dock window over the card's zone and
  `HoverCardFit.Covered` (w895) hides the card by design, and with nothing selected the `I` key opens the full-screen hub,
  not the Player Inventory. Take two docked censuses (a station selected; hover only) and say so on the `Pinned:` line;
  `pr_evidence.py` still counts the missing pins as "not shown". (2) A tour player started with `-ffAutomationSave` keeps
  running after "Deck tour done" until `-ffSoloQuitAfterSeconds`: give it about 100 s beyond the tour, not minutes.
  (3) The pointer must sit on the building's tile in the world, not over an open window, or `MouseRaycastSystem` has no
  hovered entity and the card closes: place the player (`ffauto:player.setposition`) so the building is clear of the
  windows, and use `ffauto:observe.state|nearby|x|z|r` to find a real structure before `ui.selecttile`. (4) In a wait
  loop, `pgrep -f "<script name>"` matches the loop's own shell command line and never ends; wait on a marker line in
  the job's output file instead.
- **Four traps of a world-marker check in a tour (w4593, FinalFactory #3836, Mac development player).** (1) `pointer.click`
  does not change the selection in a tour player: select with `ffauto:ui.selecttile|x|z`. For an Inserter Bot or a Cargo
  Barge it matches `Placeable.OriginalTile`, the tile it was placed on, not where it stands now; "nothing at tile" means
  the wrong tile: probe the tiles around the blueprint once and note the ones that answer. (2) Selecting a unit opens its
  panel and the Player Inventory across the top of the screen, and a world marker under them is hidden (the barge's far
  dock was): place the player (`ffauto:player.setposition`) so the subject sits in the lower half of the screen.
  (3) `ffauto:camera.zoom|<n>` (DevOnly, a Development player) sets an absolute zoom; `pointer.wheel` adds up from leg to
  leg. (4) A tour's `record` frames are JPGs stored upside down, with `times.txt` beside them: flip them (`vflip`) when
  you encode, and set the input rate from `times.txt` (it differs per clip), then `fps=60`.
- **Six traps of a tooltip and window regression check (w2290, FinalFactory #2642, Windows development player).**
  (1) A recipe cannot be set on a station-deck crafter from a tour: `ffauto:...setrecipe` with a tile looks up TileY 0,
  and the no-tile form needs exactly one `ShipAssemblerMarker` crafter ("found 0"), so a crafter output slot's recipe
  tooltip is proven by an EditMode test (`RecipeTooltipCountsFromCrafterTest`), and the built player says "not
  verified". (2) A `click` in a crafting grid presses `right_trigger`, which is "craft 1", not "pick this recipe".
  (3) `player_slots.py launch` fails with "no free player slot" while other sandboxes' players hold the pool: retry the
  leg every 60 s, checking the leg's `launch.log` for that line (the game repo's `specs/w2290-shared-windows/`).
- **Three traps of a title-menu panel (w2450, FinalFactory #2757, the Lobby Browser, Windows development player, BEAST).**
  (1) A lobby-browser tour needs games in Steam's list: host them yourself from detached players on the same machine
  (`player_slots.py launch --detach`, a host tour Multiplayer > Host new game). One Steam account hosts and also sees its
  own lobby from a second player. A sandbox has two player slots, so give a browser leg of the same build the host's
  `--sha`: it shares that slot (a different `--sha` is refused, "no free player slot", exit 3). (2) The w1064 station tour
  (the Pinned census) stalls at "Generating map..." with `-ffAutomationRole solo` (added to stop the quit autosave); its
  `waitFor` still passes and the census shows no pins. Leave the role off, drop `-ffDeckTourQuit`, launch `--detach`, wait
  for `Deck tour done` in `tour.log`, then `ff-leftovers end`: no `_autosave_sp_before_quit` file is written. (3) A
  title-menu panel has no pinned HUD, yet `pr_evidence.py` still wants `Pinned: ... 0 not shown`: run that station census
  at 1920x1080, 1280x800 undocked and docked. Every `Style:` line must be the measured one (`ui_layout.py check --touched
  <panel> --ref <panel> --shot/--ref-shot`); a prose `Style:` line anywhere fails the checker. A card that
  only lost rows (w4268's hover card) is not counted as changed under the default `--ref InventoryPanel`; give it as
  `--touched HoverDescription --ref HoverDescription` with `--before` and `--shot/--ref-shot` (evidence-gate
  `checklists/ui.md` item 45).
  (4) A `ui_look.py colour` check of a panel that already had flaws fails on them: pass each still's before with
  `--before <png>::<census>` in the same order, and old flaws count as standing. A solid loud fill of the same colour and size as an unused before fill anywhere on the still is a moved element and standing too (w5119: a new filter row moved the research grid's tiles 30 px down and three tile strips read as new). (5) The `Style:` line of a check of
  one window took the Inventory as its reference (delta E 19.8) until `ui_layout.py check --touched X --ref X
  --ref-census <the before census>` compared it with its own before (0.0). (6) `ui_layout.py check` reported 3
  covered texts "before" even for HEAD against itself: compare the covered-text counts of both censuses, not its
  "before" number. And never run `ff-leftovers end` while a queued leg script runs: it ends the script.
  (7) Darkening a gradient sprite tile until its label passes 4.5:1 needs more than the factor a flat fill needs:
  `ui_look.py` measures the text against the tile's brightest part under it (w4116: the selected-tab sprites at 0.975x,
  the factor that took the flat pill to 4.52:1, measured 4.47:1 under "Production"; 0.955x measured 4.77:1). Measure the
  label in a built player before you call a factor enough.
- **Three evidence traps of a window that got shorter (w3802, FinalFactory #3478, Windows development player, BEAST).**
  (1) `ui_layout.py check --touched <window> --ref <window>` samples a translucent window's pixels, world included: after
  the Station Grid sat 16 px lower, its title icon read delta E 14.3 with the same icon pixels, and at 1280x800 the list
  showed one more row, so row icons differed (26.4, content). Pass the part the change touches (`--touched
  GridData/Production --ref GridData/Production`) and paste that line; crop the flagged element in both stills before you
  call a delta E real. (2) `pr_evidence.py`'s `Moved:` mark needs `asked (who): "..."` of 8+ characters found inside the
  brief's quotation marks; a brief that quotes only "+130 %" has none. Carry the brief's sentence in a PR line `Brief (who):
  "<the sentence>"` (and the person's answer as a second `Brief` line, for the `Picked` words) and quote from it, word for
  word. (3) `HUD restored on close: yes` needs a census after closing the window: one more tour step after the shot,
  `{"key": "escape"}, {"wait": 4}, {"shot": "closed"}` and a census to `closed-layout.json`, passed as `--closed`
  (game repo `specs/w3802-sprawl-colour/make_tour.py --closed`).
- **Four traps of a hub (M menu) tour and its evidence (w2934, FinalFactory #3081, Windows development player, BEAST).**
  (1) `-ffAutomationRole solo` on a new-game tour ends the session with its automation dwell: the stills showed the
  loading screen. Leave it off. (2) `waitFor text:<label>` passes on a hidden prefab's text before the HUD is up: follow
  it with a fixed `wait` (120 s for a new game) and a second `waitFor`. (3) A real-key step (`key M`) was dropped in 1 of 3
  identical runs, and Escape then opened the pause menu: check each shot's `texts` count in `tour.log` against a good run
  before using the stills. (4) `pr_evidence.py` reads field lines (`Moved:`, `Clips:`, `Overlaps:` ...) only at the
  start of a line (a `- Moved:` bullet counts as missing) and wants a video file on `Clips:`. A `record` step writes
  upside-down jpg frames: `ffmpeg -framerate 60 -start_number 0 -i clip-<name>/%05d.jpg -vf vflip -c:v libx264
  -pix_fmt yuv420p out.mp4`, then publish_review it.
- **Capturing on a shared Windows PC (w803).** Several sandboxes' players run at once, so: (1) the title menu and New Game > Custom come from a Deck tour (`click` steps on `text:New Game`, `text:Custom`; the w764 `menus` part already does it): the agent channel refuses commands at the menu (`state_not_playable`) and posted mouse messages are ignored while the window has no focus, so do not hand-click the title screen. (2) `scripts/agent/peer.py` keys the players by role, so with other sandboxes' players up its `client` is often someone else's: read your own `AgentControl/session-<pid>.json` (port, token) and call the channel yourself. (3) `record_clip.py` fails there (it picks nvenc, which an Intel GPU lacks, and ddagrab grabs the whole desktop with other players' windows over yours): record with the tour's `record` step instead. (4) The channel serves 2 screenshots a second (HTTP 429 beyond), so a screenshot sequence is at most a 2 fps timelapse, never a clip for `pr_evidence.py`; say its fps.
- **The Mods menu and the multiplayer host flow in a Deck tour (w1314, Windows development player).** After `waitFor text:Mods`, `click text:Continue` (the Early Access notice; without it the click fails "covered ... PreAlphaMask"). Host: `click text:Multiplayer`, `click text:Host new game`, `click text:Continue` (the New Game panel), then `click text:Play` (lobby settings), which is where a dialog before hosting appears. A Mods-menu row's status icon (its tooltip) is `name:StatusIconDisplay#N`, N counted from the top; rows are matched by their plain text, rich-text badges included (`text:MP?  Old API Mod (w1314 fixture)`, two spaces). Test mods go in a folder of their own given with `-ffModsPath <dir>`; a mod DLL for a test compiles in seconds with the editor's own csc (`<Editor/Data>/NetCoreRuntime/dotnet.exe <Editor/Data>/DotNetSdkRoslyn/csc.dll -noconfig -nostdlib -target:library` against `MonoBleedingEdge/lib/mono/4.8-api` mscorlib, `Facades/netstandard.dll` and the player's `Managed/FFCore.dll`).
- **Three capture traps of a two-peer notice check (w1432, FinalFactory #1915).** (1) A still taken from a player started with `-ffFeelFrames` (the frame dump behind a 60 fps clip) carries the dump's downscaled readback drawn upside down in the top-left of the frame: the v2 host still at 1920x1080 had a 1280x720 flipped copy over the top bar, and the critic rated it BROKEN; the same leg without the flag was clean. Take review stills from a run without `-ffFeelFrames` and the clip from a separate run with it. (2) `ui_look.py pack --brief <file>` mis-extracted a quote holding an apostrophe: Ben's "i'm ok with chat overlaying on the station controls, since its temporary" reached `b/words.md` as the heading "Ben, 2026-10-18:", so the critic graded an overlap Ben had accepted as BROKEN. Pass each quote with `--words "<quote>"` and read the pack's `b/words.md` before starting the critic. (3) In the editor, `UI.Structured.StructuredLayout.Forced = false` after a docked pass does not switch back while the layout is held (`_holds > 0` keeps the cached `IsOn`): call the private static `Refresh()` by reflection, which raises `Changed`, and confirm the layout from `ui_layout.py pins`' label (`1920x1080 undocked`) before taking a classic census. A before and an after from two editor sessions also differ in window places, which a critic reads as moves: take each pair in one session.
- **Three editor census traps (w3049, FinalFactory #3436).** (1) `Diagnostics.DeckTour.Start(steps, outDir, size, false)` in the editor leaves `DeckTour.Active` true after "Deck tour done", so the next `Start` returns silently and writes nothing: set its `<Active>k__BackingField` to false by reflection before each `Start`. (2) `DeckTour.LayoutCensusForTests()` called from `execute_code` writes `"screen"` as the editor window's size (1728x917 on m5), not the game view's fixed 1280x720 or 1280x800: take the census with a tour's `census:` step, which reads the game view. (3) A tour's `ffauto:ui.selecttile` on a tile that already holds a building from an earlier leg selects that one (an Assembler, not the Cargo Hold the pins census needs): place each leg's buildings on fresh tiles. The StructuredLayout trap after a docked tour is (3) of w1432 above.
- **Three more tour and census traps (w1046).** (1) A `scroll` step's sign: negative `notches` scroll a list DOWN (the tour presses `left_bumper`), positive ones up; `"notches": 6` on a list at its top does nothing. (2) The `Player Inventory` pin in `hud-pins.json` is `MiniInventory`, the side panel that opens when a building with storage (a Cargo Hold) is selected; `ffauto:ui.open|inventory` opens the big Inventory and Crafting window (`InvAndCraft`) instead, so a census for `pins` selects a storage building. (3) A window's text box wider than the window (an invisible overflow) counts as a window overlap and catches clicks on the window beside it; a `RectMask2D` on its container clears both without changing any rect (`ui_layout.py moves` compares the unclipped rects, `overlaps` the clipped ones), while resizing the box shows as a move nobody asked for (the Station Grid window's Transmitters header, FinalFactory #1546).
- **Three traps from a station menu fix on a Linux player (w3206, biscuit, FinalFactory #3242).** (1) A tour's `at` step did not land a click on a button of the station controls strip (Land): click it by name with `{"setup": "ffauto:ui.click|station|Land"}`; the strip's panel name for `ui.click` is `station`, not `StationControls`. (2) A before build for `ui_layout.py check`, made by checking out master's copies of the changed UI files, must check out master's copies of the PR's test files too when they call members the PR adds, or the batch compile fails with `error CS` (and leaves `Temp/UnityLockfile`, editor-ops). (3) `scripts/deck_audit/ui_check.py flicker` needs numpy and pillow, which biscuit's system python lacks: `uv run -q --with numpy --with pillow python scripts/deck_audit/ui_check.py flicker ...`. The `Pinned:` line wants the Player Inventory up: `specs/w1064-craft-queue-grouping/make_station_tour.py` runs on Linux too (no `cygpath`; `XDG_CONFIG_HOME=<new folder>`, `DISPLAY` on Xvfb).
- **Four traps of a window regression tour on a big save (w2383, FinalFactory #2703).** (1) Selecting a station with storage on a big save is not enough for the `Player Inventory` pin: the MiniInventory opens only in reach ("Too far away to use this building" otherwise; the Station Core and the Power Station gave none). Stand the ship beside the buildings with `{"setup": "ffauto:player.setposition|<x>|<z>"}`, Escape, then select a building with storage (the Exploration Center did it; tiles from `ffauto:observe.state|nearby|<x>|<z>|25`). (2) In a built player too, an open structured window holds the layout it opened in (`StructuredLayout.Hold`): the 1920 "classic" legs drew docked when one Escape after the select burst missed. Close the window (two Escapes, then `ffauto:ui.menu|close`) before `{"layout": ...}`, and re-take a before census that was taken from a held layout: a held one showed a StructuredStation move that was not there. (3) A table's widest row is the longest name in German at a three- and four-digit count, not the English save: #2571 cut "×208" and "×220" in its Count cell, overflowed at ×1000 and broke one-word German names mid-word, and none of it showed in English. Tour `--lang de` and grade the names' wraps and the counts. (4) A tour leg that a bench turn (w1832) kills at launch ends with 0 png and no error worth the name: count each leg's stills before grading and re-run an empty leg in a new folder.
- **A menu-screen change: the docked census, the pins, and every screen with the same list (w1769, FinalFactory #2236).**
  (1) The pause menu and the title screen hide the structured dock, so a census of a menu panel taken after `{"layout":
  "docked"}` has no `StructuredDock` element and `ui_layout.py` labels it "undocked"; `pr_evidence.py` then says `Moved:`
  does not cover "1280x800 docked". `layout_of` reads a `"layout"` key first: copy the before and after census with
  `"layout": "docked"` added (the tour log's `setup (not player input): docked layout` line is your proof) and say so on the
  `Moved:` line. (2) A menu-only change still needs the pins at all three states and a `Window overlaps:` pair: run
  `specs/w1064-craft-queue-grouping/make_station_tour.py` on the after build (1920x1080 classic 0.9, 1280x800 classic and
  docked 0.8) and on the before build at 1280x800 classic, with the leg's own `-ffSoloNewGame w881 -ffSoloObjectives
  HandHoldy`. (3) "It's not there" about a list screen: open every screen that shows the same list before looking for a
  regression. Ben's playtesters missed the save tabs; every Load path had them in 1.0.0.9, and the in-game Save panel,
  which lists the same saves, had never had them (w1315 left it out). The repro table of every path settled it.
- **Five traps of a new-state UI proof on a Mac player (w2830, FinalFactory #3011).** (1) A state master does not have
  (a refusal the change adds) has no before of its own: compare its census with master's nearest state (take a still of
  the picker waiting, `s2a-picking`, before the click in both tours). Comparing it with master's after-click state gave
  false `Moved:` lines, because master had already accepted the pick and was showing a different screen. (2) `player_slots.py mine` prints `[]` when no
  player runs, so a wait loop that greps for `.` returns at once: grep for `"pid"`. `record_clip.py --player` then finds
  no window for about 8 s after the pid appears; sleep before recording. (3) The w1064 station tour's runner uses
  `cygpath`: on a Mac, call `make_station_tour.py` and `player_slots.py launch ... -ffDeckTour` directly; its output is
  `station-layout.json`, not `census*.json`. (4) `pr_evidence.py` reads the `Moved:` list until the first line that
  starts with neither `- ` nor `(`: a prose line inside the list hides every move below it ("0 list line(s) are asked
  for"), so wrap such a note in parentheses. (5) Build the before player at the PR's base commit early, beside the
  after build, so the before clip and census do not wait on a second build late in the request.
- **An icon-only change still takes the whole UI census (w3266, PR #3328).** A recoloured icon PNG under `Assets/Art/UI`
  (`TierIconSources`) makes `pr_evidence.py` treat the PR as a UI change, and it refuses "n/a, icon art only" on Style,
  Flicker, Overlaps and the rest. What passed the gate first time, on m5 with Mac Development players of the base and the
  head: (1) the station census, `LEGS="1920x1080:0.9:classic 1280x800:0.8:classic 1280x800:0.8:docked" bash
  specs/w1064-craft-queue-grouping/run_station_tour_mac.sh <app>/Contents/MacOS/finalfactory <outdir>` per player, then
  `ui_layout.py check`, `moves` (one `--pair BEFORE AFTER` per size; in zsh a `$P` holding them does not word-split),
  `pins` and `shape`; (2) an inventory census and clip, a DeckTour of `waitFor text:Select Research`,
  `ffauto:inventory.add|<item>|1` per changed item, `ffauto:ui.open|inventory`, `shot`, `census:<json>`, then `fps 60`
  and `record inventory` 6 s with an `at` over one icon, launched through `player_slots.py launch` with
  `-ffAutomationRole solo -ffAutomationSeed w881 -ffSoloObjectives HandHoldy -ffFeatures=release:1.0 -ffDeckTourQuit`;
  `ui_layout.py check --touched InvAndCraft --shot/--ref-shot` gives the Style line, `ui_check.py flicker` on the
  frames the Flicker line. Run both with a python that has numpy and Pillow (m5's system `python3` lacks them). The
  inventory's slot order can differ between builds, so the item-slot Image entry may compare two different items: say
  so. The station census carries no `Pinned:` result for the inventory leg (no station selected): take Pinned from the
  station legs. A new `.mat` that is a re-tinted copy of an existing one counts as new effect art: its `Hero art:` line
  needs the full format (differs: "reuses <X>'s shader, copied with N colours re-tinted"; cost: the `[FramePacer]`
  fps line of the same scene before and after).
- **A row added to a scene-sized panel, and a census that must say "HUD restored: yes" (w1145).** (1) A panel's rows are not always sized by their layout group: the scene gave the Blueprints folder bar a `LayoutElement` of a fixed height, so a second button row drew over the tile grid in the first built player (the editor-free fix: grow that element by the new row in the bar's own `Awake`; HubLayouts must size the new row's buttons too). Look at the first built-player still of the 1920 leg before running the rest. (2) `ffauto:ui.open|blueprints` fails ("panel stayed closed") while a building is selected: take the Blueprints census and the station/pins census as two separate tours. (3) The HandHoldy world has an animated `RedAlertFrame` that `ui_layout.py check --closed` always reports "not where it was" (the base build too), so `pr_evidence.py` never gets "HUD restored on close: yes" from it: take the open/close census in a plain new game (`-ffSoloNewGame <name> --no-tutorial`, no placements). (4) A tile's name label is not the button (`text:Defense` pressed nothing): click `name:FolderTile`, or `at` the tile then `hold`/`wait 0.12`/`unhold` `right_trigger`; a back button with only an icon is `name:Back`, not `text:Back`. (5) A player string naming a key ("Ctrl+V") fails `ControllerGlyphCoverageTests.NoTextInAnyLocaleNamesAKeyWithGlyphsOn`: say "paste". The game repo's `specs/w1145-blueprint-folder-share/` holds the tours.
- **Item tooltips in a Deck tour, and the `#N` selector (w4220).** `name:<GameObject>#N` works as well as `text:...#N`, and N counts from 1, top to bottom then left to right (`DeckTour.FindOne`); `#0` fails "Index out of range". A tour of every inventory slot's tooltip is `at` a free spot, then for each slot `at name:item-slot(Clone)#N`, `wait`, `shot`, `census:<json>`; `ffauto:player.devunlock` filled 66 slots. The frame cap is its own step, `{"fps": 60}` (`DeckTour.cs`, `step["fps"]`); `{"setup": "fps 60"}` is not it. Find which still holds which item from the census (the tooltip's first `Tooltip` text), not from the slot number. The game repo's `specs/w4220-stability-tooltip/make_tour.py` (`--slots`, `--clip <slot>`) builds such a tour.
- **A control placed from a sibling's rect, and four build and tour traps (w1568).** (1) The Mining Station's "Low-ore warning" switch sat outside the window's layout (`LayoutElement.ignoreLayout`), placed right of the ore-rate chip from the chip's rect: the 1920x1080 and 1280x800 classic legs passed, and in the docked layout, where the dock stretches the chip across the row, the switch went off the window (the click: "covered at the cursor by nothing"). Run the docked leg before any still of a placement computed from another element's rect reaches anyone, and fall back inside the sibling when there is no room beside it. (2) `ff-pr push` merges origin/master into the worktree: never run it while `scripts/nightly/build_player.sh` builds that worktree (files changed under the batch build; rebuild). (3) The EditMode run of `SceneLabelsFitInEveryLanguageTest` dirties `Assets/UI/Fonts/NotoSansKR-VariableFont_wght SDF.asset` (dynamic atlas) and `build_player.sh` then refuses "tracked changes": `git checkout` the font first. (4) The tour's `record` step returns at once: to film a click, put it about 2 s after `record`, not after a wait of the clip's length. (5) In a plain `-ffSoloNewGame` world at 1280x800 docked with a station window docked, the census had no `MinimapParent` and no `HoverDescription` (master too, with a Cargo Hold hovered or selected), so `pins` says the hover card is "not shown" there; take the docked pins census with w1064's station tour (why that world differs is not known). The game repo's FinalFactory #2010 holds the change.
- **Census-tour traps of a base-against-develop run (w1124).** (1) `ffauto:ui.menu|close` does not close a panel opened with
  `ffauto:ui.open`: the next `ui.open`'s toggle closes the open one and reports "did not open" (fleet, production and info
  failed in alternation); close each with `ffauto:ui.close|<panel>`. (2) A base build from before the w1097 settings move keeps
  display settings in shared PlayerPrefs: three such players started at once overwrote each other's `-ffDeckTourPrefs`
  resolution and the 1280x800 censuses came out 1920x1080. Run them one at a time and read `"screen"` in every census before
  comparing. (3) `scrollto:SaveLoadPanel/...` matches the multiplayer `P2_SaveLoadPanel` first; write
  `PanelsParent/SaveLoadPanel/...`. (4) The Load list sorts by each save's stored date, so a copied fixture lands mid-list and
  `click text:` fails off screen: scan the list with `scrollto` and a census at 41 places first (the game repo's
  `specs/w1124-hud-regress/make_load_scan.py`). (5) In a seed with enemies near a tour's "far" spot the ship dies there, which
  hides the station strip in one build's census and not the other's; compare in a seed where it lives (w961's).
- **Windows that cover Station Info or the strip, found and measured in a Linux player (w1911/w1966, game PR for Ben's "inventory doesn't hide Station Info or Move and Land").** Ben then ruled the Station Grid and Cargo Hold over Station Info and the Skip button by design (2026-10-25: "Think of it in layers"; PR #2434 closed unmerged; lesson `evidence-gate/lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#ui-overlaps-follow-the-layer-order-higher-over-lower-is-by-design-w2150-2026-10-25`): the traps below still hold for measuring. (1) `ui_layout.py overlaps` made `GamePanels/InvAndCraft` one window, the union of the Crafting and Inventory windows side by side, so a Station Info box standing in the gap between them read as covered, and the Station strip as covered by a window that was not open; `InvAndCraft` is out of `hud-clusters.json` `openedPanels` now, each window is its own (`WindowOverlapTest`). Read the windows' own rects before believing an overlap: the game repo's `specs/w1911-inventory-vs-station-info/win_overlaps.py` lists the Crafting, Inventory, Player Inventory, building and dock windows against Station Info, the strip and the Objectives Skip button. (2) A machine's settings can carry `PanelPosition.Inventory` (biscuit's "1;1;1" put the Inventory window at the bottom right, "placed by the player", which the clearance rightly leaves alone and which hid the whole bug in the first sweep): run every leg of a Linux tour with `XDG_CONFIG_HOME=<new folder>` (the game reads its data under it) for the default placement, and a sweep over sizes and UI scales (3440x1440, 2560x1080, 1920x1200, 1600x900, 1280x800 at 0.8, 0.9, 1.0, 1.2) finds the ones that overlap, where a still at one size finds none. (3) A window that keeps off a HUD piece must not read "is the piece shown" from its alpha: a window over Station Info fades it (`HideWhileCovered`), and the check stopped keeping off the box it stood over. (4) Telling the classic packer about another HUD piece re-packs a crowded cluster: Station Info as one more obstacle moved Station Core, Station Grid and the Player Inventory 150 px at 1920x1080, where nothing had overlapped. Clear the leftovers after the packer and feed the packer the windows where it placed them, then `ui_layout.py moves` before and after at every size lists only the offenders. (5) "Holds still" without `record_clip` (Linux): `ffmpeg -f x11grab -framerate 30 -video_size WxH -i :<display>+0,0` on the tour's Xvfb (ffmpeg from `uvx --from imageio-ffmpeg`), stopped with SIGINT; `select='gt(scene,0.02)',showinfo` lists the frames that changed (the open and the select, nothing between), and `crop=...,signalstats` YAVG per frame over a window's rect is flat while it stands still.
- **A tour's pointer, five traps (w957, w959, w1334, w2937).** (1) `{"at": "x,y"}` counts y from the BOTTOM of the screen (as `drag` does, `docs/UI-Architecture.md`): a marker seen at pixel (1094, 688) from the top is `0.57,0.363`; clicking `0.637` hit empty space and looked like a hit-test bug for four builds. Read a target's pixel from the census/`rect:` line (bottom-origin) and divide. (2) A `press` of fewer than about 3 frames never reaches the game (the Deck bridge polls the held state once a frame, and the clip recorder runs a dev player at 15 fps): click with `hold`, `wait 0.08`, `unhold`; two of those are a 0.3 s double-click at 15 fps. Run a double-click leg alone: three players on one PC run at 9 fps. (3) A scripted pointer cannot pan the map: `WorldMapControlAction.UpdateDragPan` and `UiHelper.IsPointerOverInteractiveUi()` read `Input.mousePosition` (the real mouse), so a `drag` step moves nothing; say "drag-pan not shown" rather than showing a still where nothing moved. A new player-facing pointer reader should use `AutomationPointer.MousePosition`, so a tour can drive it. (4) The pointer
stays where it clicked (w1334): every later still and clip shows the clicked button in the game's hover tint
(`FinalFactoryButton` highlighted 0.53), a dark navy that the orchestrator read as "close to the panel's own fill" and
nearly sent back as a design fault. After each click put the pointer on empty space before the next shot (`{"at":
"0.1,0.15"}`, below a left-docked panel), as the game repo's `specs/w1334-stops-panel/make_tour.py` does. (5) The real OS mouse hovers a built player too (w2937): a tour window at the desktop's own size (1920x1080 on
LothDesktop) lies under the cursor, and a mouse left at the screen centre on an idle desktop hovered the centred Player
Fleet window's Deploy button, so the after still carried a `SimpleTooltip(Clone)` that `ui_layout.py check` counted as a
new window overlap and 4 newly covered texts; the same leg with the cursor parked had none. Before a leg on an idle desktop
(`GetLastInputInfo`, no person using it) park the cursor in a corner outside the window
(`[System.Windows.Forms.Cursor]::Position`, e.g. 2,1078), and a census with a tooltip no step asked for is a stray hover:
re-run the leg, never a finding.
- **A row added to a tab of a content-sized window, and a tour on a late-game save (w1522, Windows development player).** (1) The Station Grid window is as tall as its rows plus its tables, anchored at its top, and stood 3 px above the screen bottom at 1280x800: one more row in the Signal tab pushed it 31 px off screen and put the Dampeners list under the minimap (the tool called nothing new; the built player's stills showed it). Take the window's outer rect (`StationGridEntityPanel/MainPanel` in the census) before and after: it must not change; give the row's height back from the tables (`sizeDelta` of the table columns in the section's `Awake`), not by moving or resizing the window. (2) A save-based tour: `-ffAutomationSave <name> -ffAutomationRole solo` with `-ffDeckTour`, a `{"wait": 30-40}` first (a step before the player is ready fails "PlayersManager.Me to be ready"), then `ffauto:player.setposition|x|z` and `ffauto:ui.selecttile|x|z`; the Signal tab is `{"click": "text:Signal in name:TabBar"}` (`text:Signal#2` hits nothing); the "Technology Unlocked" card on load is `name:DismissButton` and may not be there yet. Selecting a Rocket Adapter or a Command Core opens its own panel, not the grid window: select a Solar Panel or Connector of the same station. `ffauto:ui.open|inventory` with the grid window up closes the window; take the classic Inventory reference in a separate tour. (3) `build_player.sh` restores every tracked file you edit while it builds (a tour-script edit was lost); commit first (again in w2097: "restored 1 tracked file" took an uncommitted `make_tour.py` edit; `git apply` of the `restored.patch` it leaves beside the build brings it back). Take a before and an after build with `build_player.sh` at the base and head commits (`switch_branch` to a branch at the base sha; about 12 min each) and run the tours one player at a time. (4) The newest `pr_evidence.py` is in `~/.claude/plugins/marketplaces/final-factory-agents/plugins/ff-agents/skills/evidence-gate/` when the cache copy is a version behind. (5) `ui_layout.py shape` lists the ability slots' Keybind pill (`AbilitySlot/Keybind/Panel`, a 512x512 circle drawn 58x22) as STRETCHED in every census with `hotbarstyle:bar` and keyboard prompts, so `pr_evidence.py` fails every such UI PR on `Shape:` and on a standing critic finding without a wNNN: file the standing ones before the PR.
- **A HUD piece hidden under a window, and a before/after pair on a shared PC, four traps (w1544, Windows development players, game PR #1969).** (1) Players on one PC share the game's settings file, and with it the windows' remembered places (`PanelPosition.<role>`): a before run and an after run 26 minutes apart started from different files (another sandbox's player wrote it between them), so the Station Grid window opened bottom-right in one and top-centre in the other, and every census read it as moved. Put one start state in before EVERY leg, not once around the run: `game_data.py put <dir>/UserData/settings/settings.json` and `put --local <dir>/LocalSettings/settings.json` (the game repo's `specs/w1544-hud-window-layering/legs.sh`, `PREP=`), and compare the window's outer rect in the two censuses before reading anything else. (2) Something hidden while a window covers it is checked on the window's FIRST drawn frame, in a clip, frame by frame: a check in LateUpdate ran before the window opened that frame, and a check in `Canvas.willRenderCanvases` took its list in a `Canvas.ForceUpdateCanvases` call in the middle of LateUpdate, before `PanelOpenAnimation.ReleaseStill` let the held window go; both left the hover card and the minimap drawn through the window for one frame (94 ms on a late-game save), and every still was clean. Run such a check once a frame at the frame's own draw (after a late `[DefaultExecutionOrder(32767)]` LateUpdate) and call `ReleaseStill()` first (`HudUnderWindows.OnWillRender`). (3) A hotbar slot's own rect reaches well past its frame and key (the hotbar draws its slots at twice their size): judge what covers a piece by its graphics' rects together (`HudUnderWindows.DrawnRect`), or slots 2 px under a window's edge vanish. (4) A window's translucent frame (`background-main`, alpha 233) lets a tenth of what is under it through, which reads in this game's linear blending: putting the HUD under a window in draw order is not enough, the covered pieces must also not be drawn (Ben, w895: "it should just be behind the panels altogether"). The w1522 note "4 sprit…" was its `Shape:` line, "4 stretched", the Keybind pill, which #1969 makes a sliced pill (`FitWidthToText.RoundEnds`).
- **A join refusal's panel and its host chat notice, three traps (w1555, Windows development players, game PR #2046).** (1) An automation client (`-ffAutomationRole Client`) joins without the Multiplayer window open, so a refused join shows no Connection Failed panel, and the agent channel answers "commands need a running game; the game is 'menu'" on the title screen. Take the joiner's panel in editor play mode joining a built host: `MainMenuPanel.HandleMultiplayerPressed()`, then `NetworkedGameManager.Instance.JoinLocalMultiplayerGame(host, port)`, both by reflection through `execute_code`; feed the panel's `ShowConnectionFailure(<reason>)` for the before (a `Version|...` refusal) and each variant, and take each census with the private static `DeckTour+Runner.WriteCensus(path)`. (2) Never click a player window with `SendInput`/`mouse_event` from a background shell on a shared desktop: Windows refused the foreground change and the clicks went to whatever window was on top there (another sandbox's, perhaps). `PostMessage` clicks reach only that window, but the Input System ignores them. (3) A tour's `record` step writes its frames upside down (the GPU readback): `vflip` when encoding the mp4 and when cropping frames; `ui_check.py flicker` over whole frames is unaffected (`--unity-y` for a rect). (4) A new chat notice must be one line. At 1280x800 docked with a Cargo Hold selected, the chat column's rows reach the Player Inventory's bottom-left corner from the second line on (a four-line row at y 510-597, `MiniInventory` bottom at y 567.8), and a fresh critic rated a four-line notice UGLY. The bottom row over the Station controls strip's title is Ben's accepted overlap (w1432); `pr_evidence.py` takes it on the `Window overlaps:` line as `intended (Ben): "i'm ok with chat overlaying on the station controls, since its temporary"`, after the tool's own counts line. (5) A tour cannot raise a multiplayer notice in a solo world: add a dev-only ffauto lever that calls the same post (w1555: `ffauto:chat.jobsnotice|host|peer`), then one station-selected tour per layout shoots the before still, census and clip, posts the line, and shoots the after set in the same session (the game repo's `specs/w1555-burst-off-host/make_chat_tour.py`, from w1064's station tour). An automation host prints no `[MP pacing] role=host` until a client connects: wait on `v1/snapshot/chat` instead.
- **A tour's keys, its coordinates and a timing's content, three traps (w1371).** (1) Before the game repo's w1371 fix
  (`DeckTour.PressRealKey`, 2026-10-15), a `{"key": ...}` step only queued an Input System keyboard state, which the legacy
  readers never see: `UiController` reads Escape through `InputHelper.GetKeyDown` (legacy `Input`, the injection seam,
  Steam's keys), so every `{"key": "escape"}` did nothing (the map, Inventory and Technology stayed open, and no `Escape is
  held by` line was logged). A tour on a build older than the fix sends Escape as `{"press": "button_escape"}` (the Deck's B,
  Steam's path); the fix also injects the key (`InputHelper.InjectKey`). A dead step looks like a game bug: compare it with
  the Deck button before filing one. (2) `ffauto:player.setposition` and `ui.selecttile` take tiles; `LocalToWorld` and
  `LocalTransform` positions are 10 times that, and so is the minimap's readout (`setposition|16|-28` shows `160, -298`). A
  timing aimed at a base by its `LocalToWorld` coordinates measured empty space in both builds. (3) Look at the stills of a
  timing before reading its numbers: the frame times of an empty view agree perfectly and prove nothing. In the editor, a
  key event queued with `InputSystem.QueueStateEvent(Keyboard.current, ...)` did not reach the game's actions (E, T, M) while
  the Game view had no focus: send legacy keys with `dev_command.trigger` and Input System keys from a built-player tour.
- **The tour needs a development player, and its setups do not wait (w1231, biscuit Linux).** (1) `-ffDeckTour` arms only
  when `Debug.isDebugBuild` (`DeckTour.Arm`): a player from `Editor.ReleaseBuild.Build` ignores the flag without a word
  (one 6-minute build wasted). On Linux build the tour player with `-buildTarget StandaloneLinux64 -executeMethod
  Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev -ffVerificationBuildOutput <dir>/player/finalfactory.x86_64`
  (about 6 min warm on biscuit). (2) `{"setup": "ffauto:heartbeats|N"}` does not hold the tour: the next setup runs in the same
  frame, so `hauler.addstop` right after `blueprint.place` was rejected (the station is made only when the placed core comes into
  play) and the stop list came up empty; put `{"wait": 6}` after a placement. (3) `ui.selecttile` finds a station's Command Core
  only while it stands on its tile (a flying core is on no tile): select and name stations while they are parked, then switch
  transit on. The game repo's `specs/w1231-named-waypoints/make_tour.py` does all three.
- **The Command Core stop list in a tour (w1409, Windows development player).** (1) A chip made at runtime is named with `(Clone)`: `name:ConditionJoinChip(Clone)`, not `name:ConditionJoinChip` (nothing matches). (2) `ComparisonButton` and `AddConditionButton` open a selection list (`HaulerConditionSelectionPanel`) that stays open and covers every click after it ("covered at the cursor"): pick its entry by its full text, symbol included (`text:≤  Less than or equal to`, two spaces; `text:Wait for Seconds`). (3) The station's name commits through `name:ChangeIdButton` after a `type` step; `submit` changed nothing. (4) Check each control in the simulation, not the panel: `ffauto:hauler.stops|<x>|<z>` (stops, conditions, joins, headings; game repo #1841) and `station.state` for the name, after each click, after the panel reopens and after a save and load. The game repo's `specs/w1409-mobile-stations-regress/make_tour.py` (part `stops`) does all of it.
- **Requests per click, real keys, and four more tour traps (w1450, biscuit Linux development player).** (1) Count what a click sends with `-ffInputFeelProbe <out>/feel.csv`: one `send` row per request (`LocalRequestTrace.NoteSent` in `CheatCommandDispatch`, which every InventoryTransfer and HaulerCommand request goes through). Put a marker request between clicks (an `ffauto:inventory.add` of one ore; a `hauler.enable|off` on another station when the clicks add items) and count between markers: the game repo's `specs/w1450-ui-input-regress/feel_count.py`. (2) The tour's `key` step never reaches a TMP input field (Enter, Esc in a name field): send a real key through the private Xvfb with xdotool (`apt-get download xdotool libxdo3`, `dpkg -x` into `$TMPDIR`), triggered by a `{"section": "xkey:Return"}` step that `xkeys.sh` beside it watches for in `tour.log`. (3) A `drag` step's `to` is `"x,y"` screen fractions from the bottom-left, not a selector. (4) `ffauto:blueprint.hold` fills the hand but not the clipboard, so Save New Blueprint logs "Could not get blueprint from clipboard" and does nothing: copy a station (`click text:Copy`) to test the button, or on a Mac put the blueprint string on the clipboard yourself. w3359 watched `tour.log` for "holding blueprint", ran `pbcopy < held.bp`, put the old clipboard back after, and clicked `ffauto:ui.click|hud|SaveBlueprint`, because a pointer click while holding a blueprint goes to placement. (5) `-ffDeckTourQuit` and `-ffSoloQuitAfterSeconds` leave through the quit path and write `_autosave_sp_before_quit_N` into the shared saves folder (w1413): `xkeys.sh` kills its own player (`pkill -KILL -f -- "-ffDeckTourOut <out>"`) after "Deck tour done" instead. (6) A check that something hides under windows takes a Command Core selected at 1280x800 classic too: its window is `HaulerPanel`, not `MainPanel`, and #1870's button stood half under it there. List a building panel's windows from its headers (`Header.Window`, as `SelectionColumn.RegisterPlacedWindows` does), never by the name "MainPanel". Also: a mobile station flies only with Mobile Stations researched (`ffauto:player.devunlock`); without it transit stays "Undocking".
- **Four traps of a Mac Deck tour wrapped in `game_data.py` (w1882, M5 Mac development player).** (1) w1450's kill, `pkill -KILL -f -- "-ffDeckTourOut <out>"`, also kills a `python3 scripts/game_data.py run --name <leg> -- python3 scripts/nightly/player_slots.py launch ...` wrapper, whose argv holds the player's args: game_data's restore never runs and the shared settings stay as the tour left them. Match the binary as well (`pkill -KILL -f -- "Contents/MacOS/finalfactory .*-ffDeckTourOut <out>"` on a Mac, the exe's name elsewhere), and run `game_data.py restore --name <leg>` after any leg that was cut off. (2) The pins census (`specs/w1064-craft-queue-grouping/make_station_tour.py`: a Cargo Hold selected, an Assembler hovered) gives `0 not shown` at 1920x1080 with UI 0.9, but at 1280x800 it needs UI 0.8: at 0.9 the Player Inventory covers the hovered Assembler and the hover card is "not shown" in both layouts, master too. (3) The agent's Bash tool on a Mac is zsh: `set -- $leg` and arrays built from unsplit strings do not word-split, so a loop over `"1280x800 docked"`-style legs runs nothing and prints nothing. Put leg loops and multi-file `ui_layout.py` calls in a bash script in `$TMPDIR`. (4) `scripts/deck_audit/clip_video.py` needs Pillow, which the Mac's Homebrew python lacks: `python3 -m venv "$TMPDIR/venv" && "$TMPDIR/venv/bin/pip" install pillow numpy`. A Mac development player's clip frames come out upside down too (`--flip`).
- **Escape with nothing selected opens the pause menu (w3041, biscuit Linux).** A tour that deselects with `{"press": "button_escape"}` before its first `ui.selecttile` opens the pause menu when nothing was selected, the selection lands under it and the shot is the pause menu (w3041's first leg). Follow every such escape with `{"setup": "ffauto:ui.menu|close"}` (the game repo's `specs/w3041-ghost-links-once-built/make_tour.py`, `select`). A blueprint pasted with `ffauto:blueprint.placewaiting|<bp>|x|z` is centred on x,z, so select its structures by their offset from the centre (a 22-tile pair at 0: the sender at about -10), not at the authored tile.
- **`blueprint.place` and `blueprint.placewaiting` leave the blueprint in hand (w4075).** The next right press only
  clears the hand, by design, so a tour that tests right clicks after them sees its first click "lost" (w4063). Send
  `{"setup": "ffauto:blueprint.drop"}` after the last one; the census shows a held blueprint as the hint text "hide
  ranges" (`HotControlsParent.UpdateHeldBlueprintHint`).
- **Two objects share a name, and `name:` takes the wrong one (w3184).** `name:ViewOptions` matched the view slide-out's panel (`GamePanels/QuckControls/OptionsPanels/ViewOptions`) ahead of its opener (`QuckControls/OptionToggles/ViewOptions`): the click hid the cargo barges and the next `point` found nothing. Read the matched path in `tour.log` (`right_trigger on name:X at x,y (<path>)`) after each `click`, and click such an opener by `{"at": "0.8385,0.026"}` then `{"press": "right_trigger"}` (1920x1080, UI 0.9). A text-only HUD change still needs a before player for `Moved:` at 1280x800 undocked and docked: `mcp__machine__switch_branch` to a branch made from the merge base, build, run the station tour, switch back, and run `ui_layout.py moves --pair <before> <after>` three times over.
- **A Deck tour needs a development player (w2344, biscuit Linux).** `DeckTour.Arm` (the game repo's `Assets/Scripts/Diagnostics/DeckTour.cs:83`) returns when `!Debug.isDebugBuild`, so a release bench player (`ShaderBenchBuild.BuildLinuxRelease`, `BuildWindowsRelease`, `BuildMacRelease`) given `-ffDeckTour` takes no shots, writes no `tour.log` and plays on until `-ffSoloQuitAfterSeconds`, with no error. A frame-time PR that also needs before/after stills builds two pairs of the same two commits: release players for `zoom_run.sh`, development players (`ShaderBenchBuild.BuildLinux`) for the tour, both before the bench lock is taken. Base's pair builds in the same worktree with only the changed files checked out from the base commit (`git checkout <base> -- <files>`, then `git checkout HEAD -- <files>`; revert the `ProjectSettings.asset` the build touches).
- **Flying the ship in a tour (w1059).** The tour's `{"stick": "x,y", "seconds": N}` step does not fly the ship in a built Windows development player: 5 s of stick left it at 0,-45 (the minimap's coordinates, before and after). Use `{"setup": "ffauto:movement.hold|<x>|<z>|<seconds>"}` and a `wait` of the seconds plus 0.5, and `ffauto:camera.zoom|<distance>` (50 to 300) for zoomed-in and zoomed-out shots. A world marker's tour flies the ship until its target is on screen, then away so it is off screen, and records the flight back (the game repo's `specs/w1059-objective-marker/make_tour.py`). Park the pointer (`{"at": ...}`) on empty space first: over an asteroid it brings up the hover card and brackets.
- **A bare row over the map has no panel to take a delta E from.** `Style:` then compares the one touched control (its mean colour before and after, from the stills) and quotes the removal as asked; `pr_evidence.py` skips a `Style:` line shorter than 15 characters, so do not write a bare `n/a` to dodge it. The map view is a `backdrops` entry in `hud-clusters.json` (w959): what lies on a full-screen view is not an overlap with it.
- **A marker drawn at a world spot is not a move.** The map search's rings follow the map camera and pulse, so two censuses catch them at another place and size with no layout change; `hud-clusters.json` `worldMarkers` names them and `ui_layout.py moves` lists them as `(world marker ..., not counted)` instead of a move to mark asked (w3263). A marker that left the screen with what it follows (a ship's name tag, `PlayerNameTagController/NameTag*`) is listed the same way, not as gone (w7922). Add only an element placed at a world position each frame, never a panel.
- **A desktop pass from the Deck tour, a frame dump, and a reparented element (w1487, biscuit Linux).** (1) The tour always
  hands the game a scripted Deck (Deck prompts, the wheel hotbar, the docked layout). For desktop stills start with
  `{"layout": "classic"}`, `{"uiScale": 0.9}`, `{"setup": "prompts:keyboardmouse"}` (the game repo's DeckTour, since w1487)
  and `{"setup": "hotbarstyle:bar"}`. (2) On a loaded biscuit the tour's `record` step gave 12 fps at 1920x1080; the frame
  dump `-ffFeelFrames <dir> -ffFeelFramesAt <start>+<seconds> -ffFeelFramesWidth 1920` (it needs `-ffFeelProbe <csv>` too,
  or it logs "needs -ffFeelProbe" and captures nothing) gave 22.6 fps with 7 other players on the PC: say so and ask for a
  Windows capture rather than calling it real-rate. (3) `ui_layout.py moves` matches a block moved under another parent in
  the same place and prints it as "reparented, not counted" (w1487 put the map's arrow under GamePanels so windows draw
  over it; before, it read "gone from the screen", which the PR gate accepts only as asked).
- **An open game window does not make a census docked (w4975, game PR #4082).** `ui_layout.py moves` and `pins` call a
  census `docked` only when an element under `StructuredDock` or `StructuredStation` is on screen (`layout_of`), or the
  census says `"layout"` itself. A tour leg with three stations selected and the Selected Stations window open has no
  building in the dock, so its census reads `undocked` and the gate still misses the docked layout. Take the docked leg
  from the pins census (the station tour, a building selected in the dock), and keep the window's own leg for its
  `Style:` and stills.
- **A merge review's census of every slide-out, four traps (w1737, Windows development players, game PR #2194).** (1) Never
  add `-ffAutomationRole solo` to a `-ffSoloNewGame` tour: the new game gets two `MePlayer` entities and the first ffauto
  step fails "GetSingleton() requires that exactly one entity exists ... there are 2" (stack `PlayersManager.Me`,
  `Hotbar.AssignHotbarToPlayer`). Without the flag the leg leaves unsourced `_autosave_sp_before_quit_<1-3>` files: list
  them with `find <saves> -newermt <start>` and `rm -f` exactly those. (2) `ffauto:ui.close|structure` is refused ("panel
  'structure' is selection-driven"): deselect with `{"press": "button_escape"}`, then open each slide-out with `ui.open` and
  close it with `ui.close` (the game repo's PR #2194 body lists the legs). (3) A change that adds a research asset reorders
  the Technologies grid: `ResearchController.cs:733` sorts by cost with the unstable `List.Sort`, so equal-cost techs
  reshuffle, and `moves` prints `TechnologySelectionPanel` with its frame unchanged and `TechButton(Clone)` parts moved
  inside. That is a content change to report (same order in every screen of one build), not a layout move to put back.
  (4) Read a scene diff by YAML document with the game repo's `python scripts/scene_diff.py <old> <new>`: #1937's
  +6,819/-241 on `main.unity` was 220 documents added, 1 changed (+1 line) and 0 removed; the 241 "removed" lines were git's
  line matching.
- **Both arms.** The "before" is the classic screen with the same content (`{"layout": "classic"}`),
  so style and fill can be compared; the base branch with nothing open compares nothing.

## 5. Check the pixels, then look at every still yourself

`scripts/deck_audit/ui_check.py` in the game repo (numpy + Pillow; rects are image pixels from the
top-left, or pass `--unity-y` for a tour `rect:` log line). Without them installed, run it as
`uv run -q --no-project --with numpy --with pillow python3 scripts/deck_audit/ui_check.py flicker <clip dir> --unity-y` (w4488):

```sh
python scripts/deck_audit/ui_check.py flicker <tour>/clip-hub-blueprints --rect 0,60,1280,800 --out flicker.png
python scripts/deck_audit/ui_check.py fill <tour>/h4-factory-info.png --pane 0,60,1280,790
python scripts/deck_audit/ui_check.py style <tour>/h1-inventory.png --rect 40,80,600,700 \
    --ref <tour>/c1-classic-inventory.png --ref-rect 300,150,860,770
python scripts/deck_audit/ui_check.py shots <tour> --words words.txt     # writes <tour>/shots.md
```

- `flicker`: regions that change and change back within 4 frames, twice or more. 0 is the bar.
- `fill`: the content's span of the pane and the largest empty band; under 60 % or a band over 40 %
  is flagged. It needs an opaque pane (a translucent classic window lets the world count as content).
- `style`: background colour and palette against the classic panel; delta E over 10 is flagged.
- `shots`: one row per still with its census flags. Fill in every row while looking at the still at
  full size: what it shows, whole or not, classic look or not, which of the requester's words it
  meets or breaks. That sheet is "Looked: yes".

Then the evidence-gate's [UI checklist](../evidence-gate/checklists/ui.md) and, in the PR, the
`Content:`, `Full content:`, `Style:`, `Shots:` lines and a flicker result (`pr_evidence.py`
fails a UI change without them). Publish the stills, clips and the sheet with `publish_review`, and
put the stills of every screen in front of the person who asked for the look, unless they already decided its content:
their wording or behaviour as plain text in an existing component, nothing else moved, merges on green with their words
quoted (evidence-gate checklists/ui.md, w2084). The ask that goes with them explains every change in its own section
(Before step by step, After, Fixes, Code with file, method and old -> new value, Unchanged) with a before/after pair
cropped to what differs and ringed: make the pairs with `python "$FF_SKILLS/evidence-gate/approval_ask.py" mark` and
run its `check <ask.md>` before the `waiting_on_person` card (evidence-gate checklists/ui.md item 35).

## 5a. Judge the design before anyone sees it (w1399)

Every check above compares one thing with another. None asks whether the screen looks good, so Ben's corrections of
2026-10-16 ("you make bad UI mistakes constantly") went past three workers that had all written "Looked: yes". Before a
still or a mock goes to anyone:

1. **Build from what the game draws.** The game repo's `docs/UI-Style.md` lists the components with the colours they come
   out as on screen, the states, the spacing and the reference panels.
   **UI alpha blends in linear space here** (measured, w1399): a see-through colour draws much stronger than in an sRGB
   mock, so give controls opaque fills, show a selected row's state on an edge or its number, and read colours off the
   built pixels.
2. **Grade every still yourself** with [design-rubric.md](design-rubric.md), nine PASS/FAIL questions with where. That is
   the `Eye:` line.
3. **Measure the colour against the before:**

   ```sh
   python "$FF_SKILLS/unity-ui/ui_look.py" colour after-1920.png::after-1920-layout.json \
       --before before-1920.png::before-1920-layout.json
   ```

   It prints the `Colour:` line:
   - LOUD FILL: a fill over 0.1 % of the screen at L* 60+ and C* 25+;
   - BLEED: a see-through control in a selected row more than delta E 5 off its twin in a plain row;
   - LOW CONTRAST: text under 3:1.

   Findings the before still also has are STANDING. With no census, pass `--rect` for the panel and `--same A:B` for
   pairs that must match. The pure-Python PNG reader needs no Pillow (Pillow is faster).
   **A popup open over the panel** (a menu, a picker): the tool reads the census texts the popup covers against the
   popup's card (w1334: eleven stop-row texts under the Add stop menu at 1.1:1, none of them drawn), and `pr_evidence.py`
   then fails the `Colour:` line. Check that still outside the popup's own rect, four `--rect` bands around it taken from
   the census (above, below, left, right), check the popup's own labels in the whole-still run, and say both in the line.
3b. **Measure it against the game's other windows** (w1818; Ben on w1761: "the UI needs to be consistent and clean"):

   ```sh
   python "$FF_SKILLS/unity-ui/ui_look.py" family after-1920.png::after-1920-layout.json#CalculationView \
       --ref fleet-1920.png::fleet-1920-layout.json#FleetInfoPanel
   ```

   It prints the `Family:` line: MIXED CORNERS (more distinct corner radii than the reference, read off the pixels),
   NESTED CORNERS (a rounded shape tight inside one of another radius), SMALL HEADER and HEADER TWO LINES (the census's
   font size and line count against the reference's title), CRAMPED TOP/BOTTOM/LEFT/RIGHT (content to edge, under 0.75x
   the reference and 3 px or more less). The reference is a window nobody asked to change (`docs/UI-Style.md`), taken
   with its census at the same size; with no `--ref` it is the other windows open in the same still. The weight and
   style of the header, and whether the corners look unified, stay with the eye and the critic.
4. **A fresh critic, never you.** [critic.md](critic.md) is the recipe:

   ```sh
   python "$FF_SKILLS/unity-ui/ui_look.py" pack --after a-1920.png::a-1920-layout.json --after a-docked.png::a-docked-layout.json \
       --before b-1920.png --before b-docked.png --repo <game repo> --brief brief.txt --out <tmp>/pack-1
   ```

   Pass the person's ask with `--words "<their words>"` whenever the brief states it in prose: `--brief` takes only quoted
   words, and w3099's quoted window names and a rule, so a critic graded the asked-for move of the alert row BROKEN as
   unnamed (4 BROKEN; 0 with `--words`). Without `--words`, pack warns and carries the brief's ask and Done-when lines into
   `b/words.md` under their own heading, labelled as the brief's (w3111). Read `b/words.md` before you start the critic.
   `--words` carries only the requester's own quoted words from the brief, never your design summary or description of the
   change: the pack files them as the person's (w4488: caught and rebuilt before the critic ran).
   **A parity pass that does a list of items needs that list in `b/words.md`** (w7620, FFU's HUD against FF1): the
   person's words named the items only as "the other six HUD items", so the pack carried no list, and the critic
   graded every other difference from the FF1 reference (map panel, key letters, colours) BROKEN as asked. Put the
   items in the brief's ask or Done-when lines (or the person's own list with `--words`), and say that differences
   outside them are out of scope; check `b/words.md` names each item before the critic runs.
   **Write a pack brief's descriptions without quote marks** (w5744): quote only the person, under a `Ben's words:`
   heading or on a line that names who said it (`Ben asked: "..."`). `--brief` files every other quote as context, not
   the person's words, but in w5685 the old hint row's text and the new strings, quoted, reached the critic as Ben's and
   it graded the new wording BROKEN three times as a misquote (0 once `words.md` was fixed). Read `b/words.md` first.
   Stills of several sizes without a census take one `--rect` per `--after` or `--rect <W>x<H>:x0,y0,x1,y1` per size, in
   one pack (w5618 and w5685 each built three packs by hand).
   After a person picks among options, the next round's brief quotes their picks and the findings they accepted by
   picking, and carries every earlier brief's list of what the request adds (new panels, cards, a hotbar). A fresh critic
   knows none of it: w4014's first round on Ben's picked combination gave 3 BROKEN, each a decided item or a new element
   the brief no longer named.
   Then run `Agent` with `subagent_type: "ff-agents:ui-critic"` and the line the pack prints. Fix or answer every broken or
   ugly finding, then run a new critic on a new pack. Publish its `critic.md` with the stills and paste its `Critic:` line.

The evidence-gate's design gate (checklist `ui.md`, at its top, items 27, 28, 30, 31, 33) is the rule; `pr_evidence.py` checks
the four lines.

A new panel, popup or screen meets that gate first as mocks, before any code: a short design, mocks beside the game's
best existing screen of that kind (2 or 3 options where the look is a choice), a fresh critic, and the person's pick
(checklist `ui.md` item 0, evidence-gate `lessons/design-and-mock-player-facing-work-before-code.md`, w2895, w4008).

## 5b. Check the rest of the screen, before and after

A change to one panel can move or cover another: the minimap's side buttons drifted off it and a
slide-out lay over the hotbar while each PR checked its own panel, and #1272's new backdrop turned
the Blueprints window opaque navy (w733). Take the layout census
([layout-census.md](layout-census.md)) on the base commit and on yours, same save and size, with
the whole HUD showing, every slide-out open and your screen on top, plus a screenshot of each, then:

```sh
python "$FF_SKILLS/unity-ui/ui_layout.py" check --before before.json --after after.json \
    --touched <your window> --shot after.png --ref-shot classic.png --ref-census classic.json
```

`hud-pins.json` and `hud-clusters.json` live in the game repo, `scripts/nightly/ui_layout/` (w2998), one home for the
nightly HUD lane and this tool; the tool reads them from the checkout it runs in (or `FF_GAME_REPO`, `FF_HUD_DATA`, `--pins`,
`--clusters`). A new pin, cluster or allowed overlap is added there by a game PR; a new rule in the tool is added here first.
The copies under `tests/fixtures/` are test fixtures only.

It prints the `Overlaps:`, `Window overlaps:`, `Opened panels:`, `Alignment:` and `Style:` lines for the PR and exits 1 on a new overlap
between always-on HUD blocks (a panel the player opens and closes may cover the HUD: Ben, w732 and w742; it
must be on top, clickable, inside the screen and give the HUD back, `--closed`), a cluster (`hud-clusters.json`) drifting more than 2 px, or a
touched panel more than delta E 10 from the classic Inventory on screen, or with different art or
see-through. Measured in the editor at 1280x800, classic layout (w733): #1264 (121b8691b) moved the
quick buttons from 7 to 24 px off the minimap, the toggles 31 px and the hotbar 98 px, and nothing
moved after it; opening the Blueprint slide-out puts it over the hotbar (a new overlap against the
closed HUD); #1272's backdrop is delta E 23.8 from the classic Inventory on screen, where the window
was 2.1 before it.

**A Style line pairs by full path (w4223).** `short()` prints only a path's last three names, so the Cargo Hold's
`SortButton/AutoSortCheckbox/Switch` and the Player Inventory's read alike; the touched element is still compared with the
element at its own full path. Before you blame the pairing for a high on-screen delta E, compare the two elements' full
paths, rects and colours in the censuses and their pixels in the stills. In w4195 the cause was the sampling: a 25x17 px switch
whose stills differed by 2 to 3 levels read delta E 62.2, which `fills()` now reads at under 3.

**Windows count too (w981).** `Overlaps:` is the always-on HUD blocks. Every open window (the Player Inventory, a Cargo Hold,
Station Core or Grid panel, the Station strip, a slide-out) against the other windows and the HUD is the `Window overlaps:`
line, and `ui_layout.py overlaps <census.json>` lists them for one census, each pair named with both elements and the overlap
rect, NOT ALLOWED unless `hud-clusters.json` `windowOverlaps` holds the requester's words for that pair
(Ben, w873: "yes put the station panel controls above station info and it should be over the player inventory", only while the
strip stands above Station Info). Take the census with the windows in reach open (a Cargo Hold or Command Core selected).
A new overlap or one kept between windows you moved fails; never measure rects by hand and call a window overlap clean
(w961's strip stood 11 px over the Player Inventory and the HUD-block count said 0).
**A child popup over its own window is by design (w4504):** a picker, filter, colour picker or confirmation dialog over the
window that opened it prints as `CHILD POPUP` and is counted apart from new, kept and standing, with no note (lothsahn: "Never
worry about overlap in cases like this."). Popups are found by path (`DEFAULT_POPUPS` plus hud-clusters.json
`childPopups.paths`), and the opener is the open window the popup covers most unless `childPopups.parents` names it
(`{"popup": "<pattern>", "parents": ["<pattern>"]}`). Over any other window or the HUD the popup is graded as usual.
**Name both layers first (w2150):** "Before calling an overlap a defect, name both elements' layers; higher-over-lower is by design (Ben)". Lowest first: the game world; HUD info (Station Info, the
Objectives card and the tutorial, its Skip button included); station and structure windows and the panels the player
opens; temporary chat lines may cover a window, and the Objectives card (Ben, 2026-11-03, w2984: "It can appear over stuff because it's not always showing though"; hud-clusters.json allows the pair, and `ui_layout.py check` prints it ALLOWED, w2996), never Station Info (w2975: Loth reported Station Info under the chat as a regression). Chat rows show only for seconds after a line arrives, so a census with no line just posted checked nothing (w2975: w2920's and w2952's tours never posted one and missed Station Info under the chat; post with `ffauto:chat.send|<line>` right before each still, the game repo's `specs/w2975-chat-station-info/make_tour.py`). A higher layer over a lower one is not a finding and not a fix (Ben,
2026-10-25: "Station UI is a higher layer than tutorial or station info. You don't need to fix this"); the tool
allow-lists those pairs by layer. A hover card or tooltip over a window is accepted too, title bar and text included
(Ben, 2026-11-07, w3344, of the Low power card over the open Player Inventory's title bar: "It's fine that the low power hover panel covers text. It's a temporary world space panel that appears on hover."; hud-clusters.json `transient`). Two windows over each other, two pieces one hover shows over each other,
a HUD piece over a window and cut-off text still fail. Lesson: evidence-gate `lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#ui-overlaps-follow-the-layer-order-higher-over-lower-is-by-design-w2150-2026-10-25`.

**Then list what moved, and check the pins, on every screen and layout** (w826, w894). **Move only what the person
asked to move**: never move, re-anchor, restack or regroup an existing panel, HUD element or hover panel unless the brief
quotes the person asking for that exact element to move (Ben, after four corrections: "stop moving panels around that I
don't ask you to move around"). Take the before and after censuses at 1920x1080 (UI 0.9), 1280x800 (UI 0.8) and
1280x800 docked, a station selected so Station Info and the building hover card are up, then:

```sh
python "$FF_SKILLS/unity-ui/ui_layout.py" moves --pair b-1920.json a-1920.json \
    --pair b-1280.json a-1280.json --pair b-docked.json a-docked.json
python "$FF_SKILLS/unity-ui/ui_layout.py" pins a-1920.json a-1280.json a-docked.json
```

`moves` prints the `Moved:` line and one line per HUD block that moved or resized more than 4 px, labelled with its
screen and layout. Mark each `asked (Ben): "his words"` from inside the brief's quotation marks, naming that element on
that screen, or put the element back; there is no "justified". A change whose asked rule closes windows (w5112:
#4164's E closes every open window) keeps those states in the census: each `gone from the screen` line says `closed (the
Gone line below)`, and one `- Gone (why): <element>, <element>: asked (who): "the rule's words"` line names every element
that rule closes, pinned ones included; it covers no move to another place and no element it does not name
(evidence-gate `checklists/ui.md`, item 22). `pins` checks the places Ben fixed himself
(`hud-pins.json`: Station Info just above the abilities, the hover card just above the minimap, the Player
Inventory off the left edge; with `inventory-rail` on, the rail on the right with the hover card and Crafting left of
it, w2651) in every census, whatever the parent looked like. Measured (editor): #1282 moved Station Info
x -312, y -736 px at 1920x1080; on develop 9798f308c the docked layout breaks the Station Info and hover card pins, and
the undocked layouts keep all three.

**The before is the master your branch merged** (w2490). After `git merge origin/master` into a UI branch, build the before again from that same master (`git merge-base HEAD origin/master`): a before from the older master shows master's own UI changes as moves. w2490's after, with master merged in, against a before from the master the branch started on: every leg had one "`GamePanels/SelectionColumnStrip`: gone from the screen" (w2327's station controls column, merged in from master); the before rebuilt at the merged master had 0 moves in all 8 pairs.

**Don't pad a window to keep its height.** When a change removes a row, an empty filler row that keeps the window's old height (so the panel stacked under it stays put) leaves a band of empty panel the critic flags and the person sees (w1530 round 11, the Railgun window: about 20 px under its Ammo slot). Ben, offered both, chose "OK, but shrink the Railgun window to drop the empty band first." (2026-10-21). So let the window shrink, and since the panel under it then moves, ask first: the recommended card answer names that move ("the Player Inventory under the window moves up about 20 px"), which then counts as the person naming it; quote that note in the `moves` mark, since `pr_evidence.py` wants a pinned element's name inside the quoted words.

**The same holds for every option and mock you offer, before the person sees them** (w1429: on w1386 Ben asked only to
move the Save New Blueprint button and had said "keep the station controls where they were"; options A, B and C each moved
the station controls panel. Ben: "getting extremely worried you guys moved the fucking station controls panel when i told
you not to twelve times"). An option may move only the elements the person named. Census each option still and master on
the same screens, then:

```sh
python "$FF_SKILLS/unity-ui/ui_layout.py" options --option A m-1280.json a-1280.json     --option B m-1280.json b-1280.json --option C m-1280.json c-1280.json --named <census path of each named element>
```

It prints the `Options:` line, each option IN or OUT with every unnamed object it moved, resized or hid and every pin it
broke, and exits 1 while one is OUT. Drop every OUT option. When none is left, tell the person the conflict (what the
named change needs, what is in its way) and offer only options that keep every unnamed element in place, or ask which
may move; never offer an option that moves one (evidence-gate `checklists/ui.md` item 32).

**Then judge each after census on its own, and each still by eye** (w1396). Every check above compares two things; a
defect on both sides, or a design that is poor from the start, passes all of them (w1386: the Light Structure's On/Off
switch, a 225x150 sprite, drawn as a 485x23 bar in the dock on master and on the fix, described as "Same both sides";
Ben: "the light panel is really messed up obviously"). Run

```sh
python "$FF_SKILLS/unity-ui/ui_layout.py" shape a-1920.json a-1280.json a-docked.json [--repo <game repo>]
```

for the `Shape:` line: STRETCHED (a sprite drawn 2x or more off its own aspect), MOSTLY EMPTY (a window or dialog under
40 % covered with one empty rectangle of 35 % or more of it), WALL OF TEXT (8 or more lines in a box under 40 % of the
screen wide). `--repo` reads sprite sizes from the game's PNGs for a census without `spriteSize`. Then look at every
still at full size and write the `Eye:` line (evidence-gate `checklists/ui.md` items 27-29). A redesign goes out as 2-3
options built from the game's best dialogs, not nudged spacing, and every option moves only what the person named
(`ui_layout.py options`, item 32). A screen with no census (a web page: an FF Factory portal screen, or a mock drawn into
one) is checked on its stills instead (w4153):

```sh
python "$FF_SKILLS/unity-ui/still_moves.py" before.png option.png --named x0,y0,x1,y1
```

It lists every block of pixels that differs outside the rectangle the person named (`Moves: none outside the named
region`, or a `CHANGED` box per block); take both stills at one size, from one run of the backend, with a fixed clock.

## 5c. A font-size change, and the desktop under a Deck change

A text size change is checked text by text: the census records each text's lines, overflow and ellipsis, and
`text_diff.py` lists every text with the same string that fits before and not after ([layout-census.md](layout-census.md)).
Check fit in the runtime font: a localized text is drawn in `LocalizationHelper.ApplyFont`'s font (Khyay for Latin
locales), not the one its prefab names. A layout or size change made for the Deck is checked on desktop too
(1920x1080 and 2560x1440 at the default 0.90): the I-key windows open where they did, stay put while the pointer
crosses buildings, and a dragged window does not get another laid over it (w761, the evidence-gate UI checklist
items 15 and 16).

## 5d. How a window opens: lag and jumps (w1155)

Ben, 2026-10-12: "they are often either laggy, or the appear then shift to a new position suddenly just after appearing".
A still taken a second after the open cannot show either. Measure the open itself, frame by frame, in a built player:

- **The probe tour.** The game repo's `specs/w1155-panel-open/` (`make_tour.py`, `run_tour.sh`): the Deck tour's `probe`
  step (`PanelOpenProbe`) follows every window an input brings up at the end of every frame, and `panel_open_report.py`
  gives per window the lag (frames and ms from the input to its first drawn frame), the jump (the largest distance any
  edge stood, on a drawn frame, from where it settled) and how far a second open settled from the first; `compare.py`
  the before/after table, `make_review.py` side-by-side clips and time-labelled frame strips. The nightly lane
  `UI-w1155-panel-open` runs it. Before w1155: a Command Core's window 910 px, the Station strip 1104 px, the Player
  Inventory beside a Mass Driver at three places in three frames.
- **A window you add or place gets `PanelOpenAnimation`** (`Ensure`, or a `Header`), and its placer settles it on the
  frame it opens: since #1620 the selection column, the dock and the hub run up to 4 more passes on the open frame
  (lay out, refresh what they keep off, fill rows, refit capped lists, lay windows out from their layout roots, place
  again) until nothing moves, mark a window they place `PlacesItself` and `Unsettled` when the passes did not settle.
  The hold until still is only the net. Something that writes the window's group alpha every frame must leave it to
  the fade while it plays.
- **Hiding a jump by holding the window costs frames: measure the lag too.** #1585 held each window until it stood
  still: 0 px jumps, but a building's windows came 3-4 frames after the click where they had come in 1, Technology 2-3,
  up to 460 ms (Ben noticed; master 80403eb, built players). Report lag frames and ms from the input next to every jump
  table, before and after, and keep the nightly lane's lag budget at 2 frames. The probe counts a click from the
  button's release (the tour holds it 8 frames first); a frame's `unscaledDeltaTime` is the length of the frame before.
- **`Canvas.ForceUpdateCanvases()` only redoes layouts marked dirty**, and it raises `Canvas.willRenderCanvases` in the
  middle of LateUpdate. A pass that measures a window after it gets a stale size (a Command Core's window 419 units,
  393 drawn): lay the window out from its topmost parent with a layout group (`PanelOpenAnimation.LayOut`). A
  once-a-frame check in `willRenderCanvases` acts only after a late (order 32767) LateUpdate has run that frame.
- **A window that jumps a frame late: trace it, then switch parts off.** `-ffPanelTrace` (development player) logs
  where each opening window stands at the start of Update, of LateUpdate, at its end and at the draw, with the placers'
  passes: the stage that moved it names the kind of script. To find which part of a change moves a path-dependent
  window, build ONE player with a command-line switch per part (`-ff<id>Off=a,b`, a diagnostic commit you revert) and
  run the census per switch and per subset (about 70 s each) instead of bisecting commits (25 min a build): w1155 found
  that two open-frame layouts together, not either alone, moved the Player Inventory beside a Cargo Hold 107 px.
- **Do not fix a jump by laying the canvases out before the placers** (`Canvas.ForceUpdateCanvases()` on the open frame):
  w1155 tried it, and the path-dependent classic packer settled the Player Inventory beside a Cargo Hold 107 px lower at
  1280x800, a move nobody asked for (`ui_layout.py moves` caught it; three before censuses agreed, a build without the
  pass put it back). Take the census before and after any change to when or how a placer runs.
- **Look at the lag in ms, not only frames.** The hold costs a frame, and the frame after a selection is often a 100-200
  ms one (the panels' first update): say so, measured, beside the jumps it removes.
- `Canvas.willRenderCanvases` runs more than once a frame in the editor (Game and Scene views): a once-a-frame check in
  it keys on `Time.frameCount`, or two looks in one frame always agree.

## Related notes

- `project-memory` → `ui-screenshot-worst-case-before-done` (Ben, 2026-09-22): longest text,
  longest locale, notice mode, everything co-visible; hidden-sibling row heights and
  `childControlHeight` traps.
- `project-memory` → `editor-ui-screenshots-at-fixed-sizes-and-locales`,
  `ui-built-in-editor-scripts-overrides-churn-tmp-height`,
  `ui-gesture-verification-virtual-mouse-and-topmost-clips`,
  `editor-host-mp-ui-worst-case-screenshots` (UI only other players see).
- `drive-game` (the canonical screenshot recipe), `watch-video` (`record_clip`, `--mode vfx`),
  `playtest`.

## 6. Not verified, said plainly

No real Deck: "Not verified: Deck hardware". No late-game save: say which tabs were empty. Never
turn a gap into a PASS by listing it under "Not verified" while the title says the screen works.
