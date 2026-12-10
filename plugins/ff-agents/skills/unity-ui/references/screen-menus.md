# unity-ui: Traps by screen: title screen, menus, hub, chat, prompts

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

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
- **Four traps of a hub (M menu) tour and its evidence (w2934, FinalFactory #3081, Windows development player, BEAST).**
  (1) `-ffAutomationRole solo` on a new-game tour ends the session with its automation dwell: the stills showed the
  loading screen. Leave it off. (2) `waitFor text:<label>` passes on a hidden prefab's text before the HUD is up: follow
  it with a fixed `wait` (120 s for a new game) and a second `waitFor`. (3) A real-key step (`key M`) was dropped in 1 of 3
  identical runs, and Escape then opened the pause menu: check each shot's `texts` count in `tour.log` against a good run
  before using the stills. (4) `pr_evidence.py` reads field lines (`Moved:`, `Clips:`, `Overlaps:` ...) only at the
  start of a line (a `- Moved:` bullet counts as missing) and wants a video file on `Clips:`. A `record` step writes
  upside-down jpg frames: `ffmpeg -framerate 60 -start_number 0 -i clip-<name>/%05d.jpg -vf vflip -c:v libx264
  -pix_fmt yuv420p out.mp4`, then publish_review it.
- **The Mods menu and the multiplayer host flow in a Deck tour (w1314, Windows development player).** After `waitFor text:Mods`, `click text:Continue` (the Early Access notice; without it the click fails "covered ... PreAlphaMask"). Host: `click text:Multiplayer`, `click text:Host new game`, `click text:Continue` (the New Game panel), then `click text:Play` (lobby settings), which is where a dialog before hosting appears. A Mods-menu row's status icon (its tooltip) is `name:StatusIconDisplay#N`, N counted from the top; rows are matched by their plain text, rich-text badges included (`text:MP?  Old API Mod (w1314 fixture)`, two spaces). Test mods go in a folder of their own given with `-ffModsPath <dir>`; a mod DLL for a test compiles in seconds with the editor's own csc (`<Editor/Data>/NetCoreRuntime/dotnet.exe <Editor/Data>/DotNetSdkRoslyn/csc.dll -noconfig -nostdlib -target:library` against `MonoBleedingEdge/lib/mono/4.8-api` mscorlib, `Facades/netstandard.dll` and the player's `Managed/FFCore.dll`).
- **A join refusal's panel and its host chat notice, three traps (w1555, Windows development players, game PR #2046).** (1) An automation client (`-ffAutomationRole Client`) joins without the Multiplayer window open, so a refused join shows no Connection Failed panel, and the agent channel answers "commands need a running game; the game is 'menu'" on the title screen. Take the joiner's panel in editor play mode joining a built host: `MainMenuPanel.HandleMultiplayerPressed()`, then `NetworkedGameManager.Instance.JoinLocalMultiplayerGame(host, port)`, both by reflection through `execute_code`; feed the panel's `ShowConnectionFailure(<reason>)` for the before (a `Version|...` refusal) and each variant, and take each census with the private static `DeckTour+Runner.WriteCensus(path)`. (2) Never click a player window with `SendInput`/`mouse_event` from a background shell on a shared desktop: Windows refused the foreground change and the clicks went to whatever window was on top there (another sandbox's, perhaps). `PostMessage` clicks reach only that window, but the Input System ignores them. (3) A tour's `record` step writes its frames upside down (the GPU readback): `vflip` when encoding the mp4 and when cropping frames; `ui_check.py flicker` over whole frames is unaffected (`--unity-y` for a rect). (4) A new chat notice must be one line. At 1280x800 docked with a Cargo Hold selected, the chat column's rows reach the Player Inventory's bottom-left corner from the second line on (a four-line row at y 510-597, `MiniInventory` bottom at y 567.8), and a fresh critic rated a four-line notice UGLY. The bottom row over the Station controls strip's title is Ben's accepted overlap (w1432); `pr_evidence.py` takes it on the `Window overlaps:` line as `intended (Ben): "i'm ok with chat overlaying on the station controls, since its temporary"`, after the tool's own counts line. (5) A tour cannot raise a multiplayer notice in a solo world: add a dev-only ffauto lever that calls the same post (w1555: `ffauto:chat.jobsnotice|host|peer`), then one station-selected tour per layout shoots the before still, census and clip, posts the line, and shoots the after set in the same session (the game repo's `specs/w1555-burst-off-host/make_chat_tour.py`, from w1064's station tour). An automation host prints no `[MP pacing] role=host` until a client connects: wait on `v1/snapshot/chat` instead.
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
