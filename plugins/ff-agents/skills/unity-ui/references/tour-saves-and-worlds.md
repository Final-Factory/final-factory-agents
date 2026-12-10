# unity-ui: Tour saves, worlds and setups

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
- **Four traps of a window regression tour on a big save (w2383, FinalFactory #2703).** (1) Selecting a station with storage on a big save is not enough for the `Player Inventory` pin: the MiniInventory opens only in reach ("Too far away to use this building" otherwise; the Station Core and the Power Station gave none). Stand the ship beside the buildings with `{"setup": "ffauto:player.setposition|<x>|<z>"}`, Escape, then select a building with storage (the Exploration Center did it; tiles from `ffauto:observe.state|nearby|<x>|<z>|25`). (2) In a built player too, an open structured window holds the layout it opened in (`StructuredLayout.Hold`): the 1920 "classic" legs drew docked when one Escape after the select burst missed. Close the window (two Escapes, then `ffauto:ui.menu|close`) before `{"layout": ...}`, and re-take a before census that was taken from a held layout: a held one showed a StructuredStation move that was not there. (3) A table's widest row is the longest name in German at a three- and four-digit count, not the English save: #2571 cut "×208" and "×220" in its Count cell, overflowed at ×1000 and broke one-word German names mid-word, and none of it showed in English. Tour `--lang de` and grade the names' wraps and the counts. (4) A tour leg that a bench turn (w1832) kills at launch ends with 0 png and no error worth the name: count each leg's stills before grading and re-run an empty leg in a new folder.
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
- **`blueprint.place` and `blueprint.placewaiting` leave the blueprint in hand (w4075).** The next right press only
  clears the hand, by design, so a tour that tests right clicks after them sees its first click "lost" (w4063). Send
  `{"setup": "ffauto:blueprint.drop"}` after the last one; the census shows a held blueprint as the hint text "hide
  ranges" (`HotControlsParent.UpdateHeldBlueprintHint`).
- **Flying the ship in a tour (w1059).** The tour's `{"stick": "x,y", "seconds": N}` step does not fly the ship in a built Windows development player: 5 s of stick left it at 0,-45 (the minimap's coordinates, before and after). Use `{"setup": "ffauto:movement.hold|<x>|<z>|<seconds>"}` and a `wait` of the seconds plus 0.5, and `ffauto:camera.zoom|<distance>` (50 to 300) for zoomed-in and zoomed-out shots. A world marker's tour flies the ship until its target is on screen, then away so it is off screen, and records the flight back (the game repo's `specs/w1059-objective-marker/make_tour.py`). Park the pointer (`{"at": ...}`) on empty space first: over an asteroid it brings up the hover card and brackets.
