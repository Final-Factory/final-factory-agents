---
name: unity-ui
description: "Use before changing or reviewing any Final Factory Unity UI (uGUI panels, windows, HUD, popups, Steam Deck sizing), and before calling a UI change verified: uGUI layout pitfalls, the Deck tour, ui_check.py, the ui_layout.py census (overlaps, drift, moves only as asked, hud-pins.json), the design gate (design-rubric.md, ui_look.py, a fresh ui-critic). Not in an ffu checkout: use ffu-ui."
---

# Unity UI: build it, then verify it like a player

**Scripts** (w2012): this skill's scripts are in `$FF_SKILLS/unity-ui/` (`python "$FF_SKILLS/unity-ui/ui_look.py"`; PowerShell `$env:FF_SKILLS`). FF Factory sets `FF_SKILLS` for its workers to the `skills` folder of the ff-agents plugin the session loaded; without it, the folder is the "Base directory for this skill" Claude Code printed above this text. Never search a disk for them: `find / -name ui_look.py` walked all of lothsahn's C: ("Stop messing with my c:"), and FF Factory's guard refuses a search of `/`, a drive or a home folder.

The w644 Deck hub (#1251) passed a tour of 28 stills and broke on Ben's Deck: navy instead of the
game's teal-blue, Crafting cut to one row, no tech grid, the Blueprints preview off the bottom with
flickering icons, Factory info in a corner of its pane. Every check had asked "does it open and
fit", none "does it show everything and look like the game" (evidence-gate,
`lessons/verify-ui-with-full-content-like-a-player.md`). This skill is how to avoid that.

Sections 1 to 6 are the order of work. Sections 1, 3, 5c and 5d, and the rest of 4, 5a and 5b, moved word for word into `references/` (w8914); what stays here is quoted from them, and the table at the end says which file to read when.

## 2. Write down what "right" means, per screen, before the first shot

One line per screen and sub-view: the requester's words (quoted), and what full content is
("Crafting: every row of the selected category's grid"; "Technology: the tree grid with nodes";
"Blueprints: the list, and a selected blueprint's preview whole on screen"; "Factory info: its
stats filling the pane"; "the colours of the classic Inventory"). Put the words in a file for
`ui_check.py shots --words`. Without this list a still can only be checked against itself.

## 4. Verify in a built player, with full content

The game repo's Deck tour (`Assets/Scripts/Diagnostics/DeckTour.cs`; `docs/UI-Architecture.md`
§3b; scripts in `specs/w644-deck-release/tour/`, `scripts/deck_audit/`) drives a development player
with a scripted Deck: `-ffDeckTour <steps.json> -ffDeckTourOut <dir> -ffDeckTourSize 1280x800
[-ffDeckTourUiScale <s>] [-ffDeckTourQuit]`, launched from the slot pool
(`python scripts/nightly/player_slots.py launch <build> -- <args>`). Each `shot` saves a PNG and a
census (`<shot>.json`: small, clipped, off-screen and overlapping text, covered controls). Its `"screen"` is a
`"WxH"` string where the layout census has a `[w, h]` pair; the scripts read both through `ui_layout.screen_size` (w2799:
`ui_look.py colour` and `pack` crashed on the string), so a new script reads `"screen"` through it too.

- **Content.** Tour a late-game world. Load one with `{"setup": "ffauto:ui.loadgame|<save name>"}`
  (the save copied into the saves folder under a name of your own, removed afterwards). To fill a
  new world: `ffauto:cheats.enable`, then `ffauto:player.devunlock` (every technology and a starter
  pack, `LocalMultiplayerAutomationCommandRunner.ExecutePlayerDevUnlock`), `ffauto:inventory.add|
  <item>|<count>` for a full inventory. `devunlock` researches everything, so a tree that is partly
  done (the common late-game case) needs a real save. A tab that is empty in the save is "not
  verified", never PASS.
- **Every sub-view.** Per tab: select an item, hover one, open its preview or second page, scroll
  the list to the end (`at` + `press right_trigger`, `stick`). A tour that only presses R1 tests the
  tab strip.
- **Wait for content.** `{"waitFor": "text:<something only the filled screen shows>"}` before each
  `shot`, not a fixed `wait`.
- **Both arms.** The "before" is the classic screen with the same content (`{"layout": "classic"}`),
  so style and fill can be compared; the base branch with nothing open compares nothing.

Running the tour, its saves, input, clips and census, and the traps by screen: [references/deck-tour.md](references/deck-tour.md) first, then the tour, census, evidence-lines and screen rows of the table at the end.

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
fails a UI change without them). Publish the stills, clips and the sheet with `publish_review`
(never `publish_attachment`, which is reserved for non-visual downloads; use matching paired frames with the same
camera/view/crop and clear labels for scrollable comparisons, w100450), and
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

- **Grade every still yourself** with [design-rubric.md](design-rubric.md), nine PASS/FAIL questions with where. That is
   the `Eye:` line.

Step 1 (build from what the game draws), step 3 (`ui_look.py colour`), 3b (`family`) and the pack's brief traps: [references/design-gate.md](references/design-gate.md).

- **A fresh critic, never you.** [critic.md](critic.md) is the recipe:

   ```sh
   python "$FF_SKILLS/unity-ui/ui_look.py" pack --after a-1920.png::a-1920-layout.json --after a-docked.png::a-docked-layout.json \
       --before b-1920.png --before b-docked.png --repo <game repo> --brief brief.txt --out <tmp>/pack-1
   ```

   Then run `Agent` with `subagent_type: "ff-agents:ui-critic"` and the line the pack prints. Fix or answer every broken or
   ugly finding, then run a new critic on a new pack. Publish its `critic.md` with the stills and paste its `Critic:` line.

The evidence-gate's design gate (checklist `ui.md`, at its top, items 27, 28, 30, 31, 33) is the rule; `pr_evidence.py` checks
the four lines.

## 5b. Check the rest of the screen, before and after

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

`moves` prints the `Moved:` line and one line per HUD block that moved or resized more than 4 px, labelled with its screen and layout. Mark each `asked (Ben): "his words"` from inside the brief's quotation marks, naming that element on that screen, or put the element back; there is no "justified".
`pins` checks the places Ben fixed himself (`hud-pins.json`: Station Info just above the abilities, the hover card just above the minimap, the Player Inventory off the left edge; with `inventory-rail` on, the rail on the right with the hover card and Crafting left of it, w2651) in every census, whatever the parent looked like.

**The same holds for every option and mock you offer, before the person sees them** (w1429: on w1386 Ben asked only to move the Save New Blueprint button and had said "keep the station controls where they were"; options A, B and C each moved the station controls panel. Ben: "getting extremely worried you guys moved the fucking station controls panel when i told you not to twelve times"). An option may move only the elements the person named.

Overlaps and their layers (Ben, w2150), "Windows count too" (w981), child popups (w4504), the before's master (w2490), "Don't pad a window" (w1530), options, `shape` and `still_moves.py`: [references/rest-of-screen.md](references/rest-of-screen.md).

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

## When to read which reference

| File | Read it when |
|---|---|
| [ui-basics-and-editor-checks.md](references/ui-basics-and-editor-checks.md) | Before you change any UI: section 1 (canvas scale, the w723 setting rule, reuse the look, one owner per size, pooled elements) and section 3 (the rect audit, editor stills and their census, a tour started in editor play mode, pre-1.0) |
| [deck-tour.md](references/deck-tour.md) | You run the Deck tour ("the tour notes"): the bench lock, a Mac's display, speed, a clean start, one language per fresh placement, tools outside this folder, a development player, a desktop pass, before builds |
| [tour-saves-and-worlds.md](references/tour-saves-and-worlds.md) | A tour loads a save or builds a world: quit saves (w1413), "Tour worlds on one station", tutorial steps, `devunlock`, big saves, a blueprint left in hand, flying the ship |
| [tour-input.md](references/tour-input.md) | A tour clicks, presses keys or picks by selector: the pointer, keys, requests per click, `#N`, a shared name, Escape with nothing selected (w3041) |
| [tour-clips.md](references/tour-clips.md) | You record or encode a clip, or read its frame times: upside-down frames, real rate, capture on a shared PC |
| [census-and-pins.md](references/census-and-pins.md) | A census, `pins` or `moves` reads wrong: "An open game window does not make a census docked", a hub tab, the pins census, a dropped or parked window, re-runs, fix packs, regression checks |
| [evidence-lines.md](references/evidence-lines.md) | A PR line (`Style:`, `Moved:`, `Clips:`, `Shape:`) fails or has no twin to measure |
| [item-icons.md](references/item-icons.md) | An item, building or research icon changes (w9756) |
| [screen-windows.md](references/screen-windows.md) | The change is a station or building window, a hover card, a world marker or a HUD piece under a window |
| [screen-menus.md](references/screen-menus.md) | The change is a title-screen or menu panel, the Mods menu, the hub (M), slide-outs, tooltips, a chat notice, prompts or keybindings |
| [design-gate.md](references/design-gate.md) | Before a still or mock goes to anyone: all of section 5a |
| [rest-of-screen.md](references/rest-of-screen.md) | Section 5b in full: overlaps, layers, "Windows count too", options, `shape`, `still_moves.py` |
| [font-size-and-window-open.md](references/font-size-and-window-open.md) | A font size changes, a Deck change needs a desktop check (5c), or a window lags or jumps on open (5d, w1155) |
