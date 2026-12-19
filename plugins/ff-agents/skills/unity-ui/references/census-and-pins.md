# unity-ui: Census traps, pins and the docked label

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **Judge a dropped window where it opens again, not where it was dropped (w1217).** While a window is dragged and
  after the drop it sits on the drag canvas (`PersistentObjects/Canvas/PanelShowcase`), above the whole HUD, until it
  is closed. Opened again (the next session, with its saved `PanelPosition`) it is back under `GamePanels`, where the
  Player Inventory (`MiniInventory`) and the structure windows draw before `TopInfoPanel`, the top bar. A still taken
  right after the drop cannot show a header that bar will cover: for any placement claim, run a second player with
  the saved place and measure the header's points against the topmost raycast target in that census (w1217: #1581
  let a top-left drop leave 57 of 57 header points of the Player Inventory under the top bar at 1280x800, so it could
  not be dragged out or closed by its X; the drop's own still looked fine).
- **To test a HUD piece against a window, park the window by its saved place, not by a drag (w1564).** A dragged window sits on the `PanelShowcase` canvas above the whole HUD, so "HUD piece draws over a window" never shows after a drag. Write the window's `PanelPosition.<role>` into `settings.json` `values` (`game_data.py put`; the value is `version;x;y`, e.g. `1;1;1` bottom-right, `1;0.15;1` left; `0.15;1;1` is ignored) and restore the settings before every leg, since a drag persists. The fix for a strip that must go under windows is #1969's `HudUnderWindows.SitUnderFirstWindow` plus `HideWhileCovered` per piece (`specs/w1564-station-row-under-windows`).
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
  **Build the Cargo Hold, don't place it (w9886, w9948).** In a new FlatMap game, `ffauto:construction.placeitem|Cargo
  Hold|x|z` only places an unbuilt ghost: there are no construction bots ("You've placed blueprints but have no
  construction bots to build them"). Selecting it brings up the Player Inventory but not Station Info, so `pins` still
  reports Station Info "not shown". What worked: add the Cargo Hold to the tour's `ffauto:blueprint.place` blueprint,
  which builds instantly. Decode the `ffblueprintstart` text (base64 of gzip JSON), copy an existing 1x1 item in
  `Items`, set its `ItemName` to `Cargo Hold` and its `OriginalPlacedTile`/`GridTile` to a tile beside the Station
  Core (relative tiles; w9886's blueprint at 10|10 put relative (3,0,1) at tile 12|10), then re-encode it.
  `ui.selecttile` on it then gives a census with Station Info, the hover card and the Player Inventory all up: 0 broken,
  0 not shown at 1920x1080 / 0.9, 1280x800 / 0.8 undocked, and 1280x800 docked (a `{"layout": "docked"}` step before a
  second `ui.selecttile` and shot in the same run). Game PR FinalFactory #4846 has the resulting `Pinned:` line.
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
  (evidence-gate, [lesson](../../evidence-gate/lessons/verify-ui-with-full-content-like-a-player.md#a-tours-0-failures-is-not-a-census-read-its-log-and-take-the-pins-from-the-station-tour-w3050-2026-11-04)).
- **Three editor census traps (w3049, FinalFactory #3436).** (1) `Diagnostics.DeckTour.Start(steps, outDir, size, false)` in the editor leaves `DeckTour.Active` true after "Deck tour done", so the next `Start` returns silently and writes nothing: set its `<Active>k__BackingField` to false by reflection before each `Start`. (2) `DeckTour.LayoutCensusForTests()` called from `execute_code` writes `"screen"` as the editor window's size (1728x917 on m5), not the game view's fixed 1280x720 or 1280x800: take the census with a tour's `census:` step, which reads the game view. (3) A tour's `ffauto:ui.selecttile` on a tile that already holds a building from an earlier leg selects that one (an Assembler, not the Cargo Hold the pins census needs): place each leg's buildings on fresh tiles. The StructuredLayout trap after a docked tour is (3) of w1432 above.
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
- **Four traps of a Mac Deck tour wrapped in `game_data.py` (w1882, M5 Mac development player).** (1) w1450's kill, `pkill -KILL -f -- "-ffDeckTourOut <out>"`, also kills a `python3 scripts/game_data.py run --name <leg> -- python3 scripts/nightly/player_slots.py launch ...` wrapper, whose argv holds the player's args: game_data's restore never runs and the shared settings stay as the tour left them. Match the binary as well (`pkill -KILL -f -- "Contents/MacOS/finalfactory .*-ffDeckTourOut <out>"` on a Mac, the exe's name elsewhere), and run `game_data.py restore --name <leg>` after any leg that was cut off. (2) The pins census (`specs/w1064-craft-queue-grouping/make_station_tour.py`: a Cargo Hold selected, an Assembler hovered) gives `0 not shown` at 1920x1080 with UI 0.9, but at 1280x800 it needs UI 0.8: at 0.9 the Player Inventory covers the hovered Assembler and the hover card is "not shown" in both layouts, master too. (3) The agent's Bash tool on a Mac is zsh: `set -- $leg` and arrays built from unsplit strings do not word-split, so a loop over `"1280x800 docked"`-style legs runs nothing and prints nothing. Put leg loops and multi-file `ui_layout.py` calls in a bash script in `$TMPDIR`. (4) `scripts/deck_audit/clip_video.py` needs Pillow, which the Mac's Homebrew python lacks: `python3 -m venv "$TMPDIR/venv" && "$TMPDIR/venv/bin/pip" install pillow numpy`. A Mac development player's clip frames come out upside down too (`--flip`).
- **A marker drawn at a world spot is not a move.** The map search's rings follow the map camera and pulse, so two censuses catch them at another place and size with no layout change; `hud-clusters.json` `worldMarkers` names them and `ui_layout.py moves` lists them as `(world marker ..., not counted)` instead of a move to mark asked (w3263). A marker that left the screen with what it follows (a ship's name tag, `PlayerNameTagController/NameTag*`) is listed the same way, not as gone (w7922). Add only an element placed at a world position each frame, never a panel.
- **An open game window does not make a census docked (w4975, game PR #4082).** `ui_layout.py moves` and `pins` call a
  census `docked` only when an element under `StructuredDock` or `StructuredStation` is on screen (`layout_of`), or the
  census says `"layout"` itself. A tour leg with three stations selected and the Selected Stations window open has no
  building in the dock, so its census reads `undocked` and the gate still misses the docked layout. Take the docked leg
  from the pins census (the station tour, a building selected in the dock), and keep the window's own leg for its
  `Style:` and stills.
- **Two traps of an editor-only picker fix (w9909, FinalFactory #4857).** (1) Reach the pins state the way a player does: in an Assembler's Select Recipe picker, click a recipe. That closes the picker and runs `ShowMiniInventoryPanel(true)` (`AssemblerEntityPanel.cs:114-115`), so the Player Inventory, Station Info and the hover card are up. Closing the picker by reflection left the `MiniInventory` at x 0, and `ui_layout.py pins` counted 1 broken pin that a real click does not give (0 broken, 0 not shown). (2) A wrap or fit bug the editor shows may not show in a built player, because the room the panel measures differs. On master the editor drew "Set from Circuits" on three lines at 1920x1080 (room 408.91). w9972's Mac development player of the same commit drew it on one line at every size, so its before and after clips matched. Read the room in the editor first (it was the field `_room` here), and back the fix with an EditMode test over several rooms (RED on master, GREEN with the fix) rather than resting it on a player before/after clip alone. Name in the PR which source shows the change.
