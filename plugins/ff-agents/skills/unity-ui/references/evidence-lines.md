# unity-ui: The PR's Style:, Moved: and other evidence lines

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **An icon-only change is `Kind: other` (w9756).** One texture swapped under the same GUID, with no panel, prefab or
  layout touched, passes `pr_evidence.py` as `Kind: other`; `Kind: ui` fails it for want of the HUD-tour lines. Keep
  `Colour:`, `Shape:`, `Critic:` and the before/after stills: [item-icons.md](item-icons.md).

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
- **A window with no classic twin in the census** (a new window, w5048: UpgradeTool) leaves `ui_layout.py check`'s
  Style line saying the reference panel is missing (it said "nothing checked" before 1.35.13). Pass
  `--touched <window> --ref <window>`: each touched element is measured against its own look in the before census.
- **A new control copied from a sibling has no twin either (w6563).** `--touched X --ref Y` pairs each touched element
  only with the same path in the ref census, so PR #4440's StorageOnlyToggle/Switch, a copy of
  SortButton/AutoSortCheckbox/Switch, printed "new, no twin before, not measured" whatever `--ref` named. Measure it
  against the control it copies in the same after still with ui_layout's own `fills()` and `fill_distance()` on both
  rects (import `ui_layout` from `$FF_SKILLS/unity-ui`), and write that on the `Style:` line: "X (touched) vs Y: delta E
  0.0 (on screen), alpha 1.00 vs 1.00, same art". pr_evidence accepts it.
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
- **An icon's shape is measured, not judged by eye (w2102).** Ben caught "the overdriver bonus and production icons are
  stretched" after a fresh critic and the Shape line had passed them: the docked Station Grid's square icons drew 34x20 px
  (1.67x, under the old 2x line; `ui_layout.py shape` now judges an image of 48 px or less at 1.4x). Fix a layout-stretched
  icon with a fixed square `LayoutElement` from its scene size plus `preserveAspect`, not its live width. Prove it by the
  drawn pixels: crop each icon's census rect, take the bounding box of its colour, and compare it with the sprite's own
  alpha box (Pillow on the PNG; Tex_skill_63 is 1.24 wide to 1 tall, not square). `scripts/nightly/build_player.sh` builds
  only the sandbox's checked-out HEAD, and the harness sweeps old player builds, so take every before leg while its build
  still exists.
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
- **A bare row over the map has no panel to take a delta E from.** `Style:` then compares the one touched control (its mean colour before and after, from the stills) and quotes the removal as asked; `pr_evidence.py` skips a `Style:` line shorter than 15 characters, so do not write a bare `n/a` to dodge it. The map view is a `backdrops` entry in `hud-clusters.json` (w959): what lies on a full-screen view is not an overlap with it.
