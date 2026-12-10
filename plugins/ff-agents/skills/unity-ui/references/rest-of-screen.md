# unity-ui: Check the rest of the screen, before and after

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 5b. Check the rest of the screen, before and after

A change to one panel can move or cover another: the minimap's side buttons drifted off it and a
slide-out lay over the hotbar while each PR checked its own panel, and #1272's new backdrop turned
the Blueprints window opaque navy (w733). Take the layout census
([layout-census.md](../layout-census.md)) on the base commit and on yours, same save and size, with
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
