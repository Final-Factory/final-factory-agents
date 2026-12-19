# unity-ui: The Deck tour in a built player

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
  `ioreg -n Root -d1 -a | grep -A1 IOConsoleLocked` ([project-memory](../../project-memory/memories/feel-measurement-traps-2026-09-27.md)).
- **Tours stay at real speed (w931).** Most agent play runs at `-ffGameSpeed 4` (drive-game, "Play faster"), but a
  tour's waits are UI settle times and its checks include a real-rate clip and flicker, which a raised speed would
  change. Add `-ffGameSpeed` only to a tour leg that waits for the game itself to progress, and take its clips at 1x.
- **The tour is not a Deck (w770).** It hands the game a scripted Deck, forces its own window size every second and
  starts from clean prefs, so it cannot show Steam's layout choice, the Proton first-frame resolution, the Steam client
  version or touch. Say "verified on a real Deck" or "not verified on a real Deck"
  ([evidence-gate deck list](../../evidence-gate/checklists/deck.md)).
- **A stored size, without forcing one (w771).** `-ffDeckTourSize none -ffDeckTourPrefs '<json>'` starts the tour from
  seeded `ResolutionWidth`, `ResolutionHeight` and `FullscreenMode` and never calls `Screen.SetResolution`; read `screen`
  in `report.json`, not the census ([deck.md](../../evidence-gate/checklists/deck.md)).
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
- **Development overlays are not the game.** The Debug Info counters, "Agent control ON" and Graphy
  draw in a development player and show up as overlaps and flicker; `ui_layout.py` ignores them,
  `ui_check.py` does not. Hold keys by `seconds`, not frames: a frame count is gone in a blink at
  200 fps (#1258).
- **Tools outside this folder, and two traps before a player build (w3768).** The flicker check is the game repo's
  `scripts/deck_audit/ui_check.py flicker <clip folder>` (not under `$FF_SKILLS`); `ui_layout.py`, `ui_look.py` (it imports `ui_layout`) and `pr_evidence.py`
  find the game repo's hud data through `FF_GAME_REPO` (`export FF_GAME_REPO=<your worktree>`). Quitting the editor
  re-serializes a few `.mat` files (DysonBot, Lance), and `build_player.sh` refuses a tree with tracked changes: restore
  them with `git checkout -- <those files>` before the build. A dev player's title census counts as `title` since w3768
  (its Graphy counter no longer makes pins "not shown").
- **No `timeout` inside `game_data.py run` on Windows (w5032).** In `python scripts/game_data.py run -- timeout -s TERM
  <n> ...` the command runs through Windows, where `timeout` is `TIMEOUT.EXE` ("Invalid syntax"), so the player never
  starts and the leg makes no stills. End a tour player with `-ffSoloQuitAfterSeconds <n>` (and `-ffDeckTourQuit`)
  instead (`specs/w5032-hub-tab-font/tour/run_tour.sh`).
- **A foreground launch can be refused while the players broker is on (w6563, LothDesktop 2026-11-28).** With the
  daemon's shared lock on (`FF_PLAYER_BROKER=1`) a foreground `player_slots.py launch <build> -- ...` failed with "the
  slot pool failed: PermissionError(13, 'Permission denied')" and started nothing. `launch --detach` goes through the
  broker and works: read the `pid` from the JSON it prints, wait until that pid is gone (`tasklist //FI "PID eq <pid>"`),
  then read `tour.log`. Name the build's `player` folder (`<cache>/<sha>-win/player`), not the cache entry's name.
- **A shot already writes its census; a `census:` step with a relative path lands in the repo (w4935).** Every `shot`
  writes `<shot>.png`, `<shot>.json` (the tour check report) and `<shot>.layout.json` (the layout census) in the
  `-ffDeckTourOut` folder. A `{"census": "<relative path>"}` step resolves against the player's working directory, the
  repo root when you launch from it, and left untracked `panel` and `pins` files there. Drop census steps, or give one an
  absolute path under the out folder. `ui_layout.py` and `ui_look.py ... png::census` take `<shot>.layout.json`; given
  `<shot>.json` they refuse it as a tour check report. On Windows they are Windows python: pass `cygpath -m` paths, not
  Git Bash `/f/...` ones.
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
- **A host and a client tour, side by side (w9908, BEAST 2026-12-19, FinalFactory #4853).** Some UI shows only to the
  host or only to a client (w9908: the tool drawer's host-only stop switches). For those, tour both players of one
  game. (1) Launch the pair from the player pool with the game repo's `scripts/nightly/player_launch.sh`
  (`source` it, then `"${FF_LAUNCH[@]}" --peer 0 --detach <exe> -- ...` for the host and `--peer 1 --detach` for the
  client). Give each `-ffAutomationRole Host|Client`, the same `-ffAutomationHost 127.0.0.1 -ffAutomationPort <n>` and
  `-ffAutomationTargetClients 2`, and its own `-ffDeckTour`/`-ffDeckTourOut`. Start the client about 8 s after the
  host. (2) The chat join lines and the host's `PlayersButton` come up on a join timer. A shot taken right after
  `{"waitFor": "name:ToolsButton"}` catches them part way, and `ui_layout.py moves` then reports `ChatPanel/Lines`
  as "gone" and `PlayersButton` as about 40 px of drift: neither is a real move. Put `{"wait": 45}` after the
  `waitFor`, on both arms, before any shot. (3) A multiplayer tour selects no station, so its pins census reads
  "not shown", and `pr_evidence.py` has no way out of that (census-and-pins.md, w1064). Take the `Pinned:` line from
  the single-player station tour (`specs/w1064-craft-queue-grouping/run_station_tour.sh`) on the after player, at
  1920x1080 0.9 and 1280x800 0.8 classic and docked. Take `Moved:`, `Style:` and the overlap lines from the pair.
  w9908 got `0 broken, 0 not shown` this way. (4) Close every heredoc you open in a Bash call. A stray
  `python - <<'EOF'` with no body hung the Windows Bash tool until its 2-minute timeout.
- **The photos' states (w764).** `specs/w764-deck-thread/` in the game repo drives the tours that reproduce a player's
  Deck photos: `make_tour.py` parts `hub`, `docked`, `classic`, `persist` (a window dragged with the `drag` step, then the
  building opened again), `reload` (a save and load, then Info), `menus` (New Game > Custom); worlds `audit` (the saved
  w644 world), `new` (a new game with the objectives card and a Command Core, wait about 75 s for the narration hold) and
  `menu`; `run_matrix.sh` runs them on two builds at 1280x800 / 0.80 and 1920x1080 / 0.90. The census has `midWord` (a word
  cut across two lines) and `shortLists` (a scrolling list that shows under 2.5 rows) beside `clipped`.
- **Every sub-view.** Per tab: select an item, hover one, open its preview or second page, scroll
  the list to the end (`at` + `press right_trigger`, `stick`). A tour that only presses R1 tests the
  tab strip.
- **Wait for content.** `{"waitFor": "text:<something only the filled screen shows>"}` before each
  `shot`, not a fixed `wait`. Two that waited in vain or shot the wrong tab (w9756): in the Deck layout the research
  panel never shows the text "Technologies", so wait for `text:Excess Research`; the crafting panel opens on its
  Logistics tab, so `click` `text:Production` (then `waitFor` a Production item) before you shoot the production list.
- **The tour needs a development player, and its setups do not wait (w1231, biscuit Linux).** (1) `-ffDeckTour` arms only
  when `Debug.isDebugBuild` (`DeckTour.Arm`): a player from `Editor.ReleaseBuild.Build` ignores the flag without a word
  (one 6-minute build wasted). On Linux build the tour player with `-buildTarget StandaloneLinux64 -executeMethod
  Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev -ffVerificationBuildOutput <dir>/player/finalfactory.x86_64`
  (about 6 min warm on biscuit). (2) `{"setup": "ffauto:heartbeats|N"}` does not hold the tour: the next setup runs in the same
  frame, so `hauler.addstop` right after `blueprint.place` was rejected (the station is made only when the placed core comes into
  play) and the stop list came up empty; put `{"wait": 6}` after a placement. (3) `ui.selecttile` finds a station's Command Core
  only while it stands on its tile (a flying core is on no tile): select and name stations while they are parked, then switch
  transit on. The game repo's `specs/w1231-named-waypoints/make_tour.py` does all three.
- **A Deck tour needs a development player (w2344, biscuit Linux).** `DeckTour.Arm` (the game repo's `Assets/Scripts/Diagnostics/DeckTour.cs:83`) returns when `!Debug.isDebugBuild`, so a release bench player (`ShaderBenchBuild.BuildLinuxRelease`, `BuildWindowsRelease`, `BuildMacRelease`) given `-ffDeckTour` takes no shots, writes no `tour.log` and plays on until `-ffSoloQuitAfterSeconds`, with no error. A frame-time PR that also needs before/after stills builds two pairs of the same two commits: release players for `zoom_run.sh`, development players (`ShaderBenchBuild.BuildLinux`) for the tour, both before the bench lock is taken. Base's pair builds in the same worktree with only the changed files checked out from the base commit (`git checkout <base> -- <files>`, then `git checkout HEAD -- <files>`; revert the `ProjectSettings.asset` the build touches).
- **A desktop pass from the Deck tour, a frame dump, and a reparented element (w1487, biscuit Linux).** (1) The tour always
  hands the game a scripted Deck (Deck prompts, the wheel hotbar, the docked layout). For desktop stills start with
  `{"layout": "classic"}`, `{"uiScale": 0.9}`, `{"setup": "prompts:keyboardmouse"}` (the game repo's DeckTour, since w1487)
  and `{"setup": "hotbarstyle:bar"}`. That pass forces the layout, so it never shows a desktop's own default: for that,
  `{"setup": "device:desktop"}` (a PC in Big Picture with the scripted controller, not a Deck) with no `layout`
  step, then `e`, and shoot the open Player Inventory: Inventory at the left edge, Crafting at the right, the middle clear,
  never the hub (w9513, the evidence-gate UI checklist item 15). Required for a change to device detection, a layout or
  style default, or where a UI choice is stored: a choice made for one device is a local GameSettings key, never synced
  (Ben's Deck choice reached his desktop through Steam Cloud). Ben, 2026-12-16: "It looks bad when you're on a regular
  computer screen. That was made for the Steam Deck." (2) On a loaded biscuit the tour's `record` step gave 12 fps at 1920x1080; the frame
  dump `-ffFeelFrames <dir> -ffFeelFramesAt <start>+<seconds> -ffFeelFramesWidth 1920` (it needs `-ffFeelProbe <csv>` too,
  or it logs "needs -ffFeelProbe" and captures nothing) gave 22.6 fps with 7 other players on the PC: say so and ask for a
  Windows capture rather than calling it real-rate. (3) `ui_layout.py moves` matches a block moved under another parent in
  the same place and prints it as "reparented, not counted" (w1487 put the map's arrow under GamePanels so windows draw
  over it; before, it read "gone from the screen", which the PR gate accepts only as asked).
- **Both arms.** The "before" is the classic screen with the same content (`{"layout": "classic"}`),
  so style and fill can be compared; the base branch with nothing open compares nothing.
