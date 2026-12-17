# UI changes: verified the way a player sees them

For any change to a panel, window, tab, HUD element, menu, popup or layout (docking, tabs, scaling,
the structured layout, Steam Deck sizing). The [visual checklist](visual.md) applies too; this list
adds what a screen needs. The recipe (the Deck tour, the pixel checks, uGUI pitfalls) is the
`unity-ui` skill.

**A change that only alters what a panel prints (a number, a unit, a value) is still a UI change** (w2999, the station
shield readout's +X/s): `pr_evidence.py` counts every changed file under `/UI/` as UI, and asks for the whole set at once.
That is Intended look, Built player, Looked, Content, Full content, Overlaps, Window overlaps, Covered text, Alignment,
Style, Moved, Pinned, Shape, Colour, Eye, Shots, Clips with the event's seconds and a flicker result, Critic and Real Deck.
Plan the run from the start: build the base commit and yours, run the same Deck tour on both on a save that shows the value
(1920x1080, 1280x800 classic and docked), then take a fresh ui-critic on the pack. When no classic reference panel is open,
run Style as `ui_layout.py check --touched <panel> --ref <panel>`: it compares the panel against its own before. w2999 added
these lines one checker round at a time and needed four rounds.

0. **Design and mocks before code, reviewed by the person (w2895, w4008, 2026-11-12).** New player-facing work (a new
   panel, picker, HUD element, screen, world look or camera) gets no code until: a short design (what the player sees at
   full content, which reference screen it answers to); mocks beside that reference (FF1's equivalent screen for FFU,
   the game's best existing screen of that kind for FF1), 2 or 3 options where the look is a choice; a fresh critic on
   them (the gate below); and the person's pick, quoted as `Picked:` in the PR. A stand-in look (flat tiles, a default
   button grid) is never shipped or polished as the product, and "it works and two clients agree" is not the bar: FF1's
   own screen or better is. Ben, 2026-11-12, on FP.21's picker: "this is supposed to be a professional level game,
   surpassing ff1" ([lesson](../lessons/design-and-mock-player-facing-work-before-code.md)).

**The design gate: no UI still or mock reaches a person until it has passed** (w1399; Ben, 2026-10-16: "you make bad UI
mistakes constantly", after three screens their workers and their orchestrator had passed). In order:
1. Build from the game's own components and colours (the game repo's `docs/UI-Style.md`). A see-through colour draws much
   stronger here than in a mock (linear blending, measured), so give controls opaque fills and show state on an edge or
   a number.
2. Grade every still yourself with the unity-ui `design-rubric.md`: the `Eye:` line (item 27).
3. Measure every after still against its before: `ui_look.py colour` and `ui_layout.py shape` (items 28 and 31), and
   against a reference window of the game's: `ui_look.py family` (corners, header, padding; item 33).
4. A fresh `ff-agents:ui-critic` on the pack `ui_look.py pack` builds, never you; fix or answer each broken or ugly
   finding, then a new critic (item 30).

The orchestrator relaying the stills checks the same before Ben sees them (FF Factory `read_rules ui`).

**No look OK for content the person decided** (w2084): before any question for Ben, read every note of his on the request
and its related requests. His wording or behaviour, added as plain text in an existing component with nothing else moved,
runs the checks above and merges on green with `Decided (Ben, <date>): "<his words>"` in `## Evidence`, no card. A new
component, a layout change or art still goes to him on stills ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#a-decided-ui-change-gets-no-look-ok-w2084)).

Not a screen: a world-space mark drawn as a mesh or line (w1181, the station route arrow's chevron speed, game PR
#1604: no canvas, panel or HUD element) keeps the [visual checklist](visual.md) and skips this one with a
`Not UI: <what draws it, and that no canvas, panel or HUD element changes>` line in `## Evidence`. `pr_evidence.py`
accepts it only when every UI-path file the PR touches is a script under `UI/World/`.

**Hard rule: move only what the person asked to move** (w894, Ben's fourth correction of the same kind, 2026-10-10: "stop
moving panels around that I don't ask you to move around. It's driving me crazy. Please update the harness to not fucking
move panels around unless I tell you to."). Never move, re-anchor, restack or regroup an existing panel, HUD element or
hover panel (Station Info, the building hover card) unless the brief quotes the person asking for that exact element to
move. A layout change touches only what was asked; whatever else its code would push aside stays where it was, and a
conflict you cannot solve without moving something goes back to the person as a question before the PR. Item 22 is how it
is checked; the places Ben fixed himself are pinned in `hud-pins.json` (the game repo, `scripts/nightly/ui_layout/`; a game PR adds a pin).

**The same rule holds for every option and mock you offer** (w1429, Ben's fifth correction, 2026-10-17: "getting extremely
worried you guys moved the fucking station controls panel when i told you not to twelve times"). An option or mock may
move only the elements the person named. When the named change does not fit without moving something else, report the
conflict and offer only options that keep every unnamed element in place, or ask; never offer an option that moves one,
not even as one choice of three. Item 32 is how it is checked, before the person sees the round.

**The line that would have caught w644's hub** (#1251, Ben's Deck, Build 89):
every screen and sub-view, in a late-game save, at the target size and UI scale in a built player,
shows its whole content (grid, list, tree, preview) on the classic panels' colours and art, holds
still in a real-rate clip, and each still is described against the requester's words before
anyone says done.

1. **The requester's words, per screen.** Before the first shot, write one line per screen: what
   the person said it must show or do (quote them), and what "full content" means for it
   ("Crafting: every row of the selected category's recipe grid", "Technology: the tech tree grid
   with its nodes", "Blueprints: the list, and a selected blueprint's preview whole on screen",
   "Factory info: its stats filling the pane"). This list is what each still is checked against.
   **Only the person's words are targets.** A brief's reading of them ("top and bottom edges
   aligned with the minimap frame") is a guess until the person says it; build only what the words
   say, and where the person says "like before" or "as it was", the target is the *before* still:
   measure it (gap, pitch, edge offsets) and pin those numbers in the test, so the fix restores them
   and invents no new alignment. w732: Ben said "hugging the minimap nicely (with a little padding)";
   the brief said "top and bottom edges aligned", the fix stretched both button columns over the frame's
   height (toggle gaps 5 -> 32 units), and Ben: "I don't want the minimal icons to fill the vertical
   space. I want them to stack with a little padding like before."
2. **Realistic, full content.** A late-game world: many recipes and techs unlocked, a tech tree
   partly researched, 10 or more blueprints, a fleet, objectives in progress, a full inventory,
   long names. A new game, a test save with empty tabs, or a dev-built world of one-off buildings
   is not enough: it cannot show a grid that overflows or a list that is too long. Name the save in
   the PR (`Content:`). Where a tab is empty in that save, it is "not verified", not PASS.
3. **Every sub-view a player reaches.** Each tab, and inside it the selected item, hover card,
   preview, popup, the second page, the list scrolled to its end. A tour that only switches tabs
   tests the tab strip.
4. **Wait for the content, not for a time.** Shoot after a `waitFor` on something that appears only
   once the screen is filled (a tree node, a recipe in the last row, the preview image), not after
   a fixed `wait` of a second or two.
5. **Full content, per still.** The panel shows its whole grid, list or tree, or scrolls to it.
   Nothing cut off, off screen or under another panel; no grid reduced to one row; no tab whose
   content uses a corner of its pane (`ui_check.py fill` reads under 60 %). A census flag
   ("clipped", "off screen") is a finding until you have looked and written why it is not one.
6. **Style parity with the classic panel.** Put the new screen and the classic one side by side,
   same save, same size. Colours (`ui_check.py style`: background delta E 10 or more flags it),
   frame art, fonts, icon sizes; item 13 measures it per touched panel. Reuse the classic skin; a colour typed into code is a finding
   unless the requester asked for it, quoted; an approved mock is not an approved skin (#1251 built
   the hub from the round-3 mocks; Ben: "you made the inventory panel hub thing dark blue, why did you
   change that? it should show the right colors"). "Before" is the classic screen with the same content,
   not master with nothing open.
7. **No flicker: a real-rate clip.** Each screen idle for 3 s or more, and while hovering,
   selecting and scrolling, recorded at 30 fps or more (the Deck tour's `record` step, or
   `record_clip`). `ui_check.py flicker` reports 0 regions. A 1 fps slideshow of the stills is not
   a clip, and "layout change, no animation" is not a reason to skip it: a layout that fights
   itself flickers.
8. **The target, as the player has it.** A built player, the target resolution and UI scale
   (Deck: 1280x800 at 0.80, its default since w727, and 0.90, in both layouts; desktop: 1920x1080
   at the default 0.90), the player's input (the
   Deck tour's scripted Deck), both layouts where both exist, as a multiplayer client too where the
   screen differs there. A real Deck when one can be reached; otherwise "Not verified: Deck
   hardware".
9. **One line per still, written while looking.** What it shows, whether the content is whole,
   whether it matches the classic look, which of the requester's words it meets or breaks
   (`ui_check.py shots` writes the sheet). That sheet is "Looked: yes". A contact sheet is for
   finding problems, never for passing them.
10. **Show the person.** When the person asked for the look, the PR and the report put the stills
    of every screen in front of them (`publish_review`), so they see the hub before a player does.

**The rest of the screen** (w733: the minimap's side buttons drifted off it and a slide-out covered
the hotbar, while each PR checked its own panel; #1272 turned the Blueprints window opaque navy).
The census recipe and `ui_layout.py` are in the `unity-ui` skill, `layout-census.md`.

**A before of a toggle-gated change, taken on a development build, starts with the toggle off** (w4628). A toggle that
is on by default in development builds (the `FeatureToggle`'s last argument: `station-multiselect`, `circuits`) is on
there, so the before already shows the feature. Start the before player with `-ffFeatures=-<id>` to show what players
have, and confirm the `[FeatureToggles]` line in Player.log (w4628: the first Keybindings before already listed "Undo
Station Order").

11. **No new overlap between always-on HUD, and opened panels done properly.** A layout census
    before and after, same save and size, with the whole HUD showing (hotbar and ability row,
    minimap and its side buttons, every slide-out opened, top bar, objectives, a selected building
    and the Station strip) and your screen open on top. **Chat lines and the map are part of that HUD** (w2976: Station
    Info moved under chat in #2995 and two verifiers passed it, since chat lines draw only about 10 s after a line
    arrives and no census held one): post lines first (`ffauto:chat.send|/help` works in a solo game), take a still with
    the world map open too, and take them at 1920x1080, 1280x800 and 1280x720; the game repo's `UI-w2976-hud-with-chat`
    lane does all three. A toggle the change touches is shot on and off
    ([lesson](../lessons/measure-against-what-the-player-sees.md#a-check-proves-the-outcome-in-every-state-on-the-claimed-path-w2976-2026-11-03)). `ui_layout.py check` lists overlapping
    always-on HUD blocks; a pair that was not there before fails, and so does one left between
    blocks your change moved (`0 new, 0 kept`). **A panel the player opens on purpose and can close
    may cover the HUD** (Ben, w732: "Put the slide out back just make it appear over the hot bar.
    The user can then close it to show the hotbar again"; w742: "the blueprint panel showing over
    objectives is fine since its a temporarily opened panel"): Blueprints, Inventory, the slide-out
    flyouts, the Station panel, the hub. It is not an overlap failure, but the `Opened panels:` line
    must show it on top (0 under the HUD), clickable (0 not clickable: nothing under it catches the
    clicks), inside the screen (0 cut off) and the HUD back after closing (`--closed`, "HUD restored
    on close: yes"). A tour census of the same screen with the panel shut serves as `--closed` (w2691: the `held` census
    beside `heldstation`, with `--closed-before` the before tour's; say which census it was). What still fails: overlaps between always-on HUD blocks (hotbar and minimap
    buttons, ability row and hotbar, Objectives and minimap), a panel drawn under the HUD or cut off
    by the screen edge, drift (item 12) and colour (item 13). What counts as opened is
    `hud-clusters.json` `openedPanels` (the game repo, `scripts/nightly/ui_layout/`): add a window only when the player opens and closes it, never
    to make a check pass. Restore what your change displaced rather than moving other blocks.
    **Windows are measured too (item 24, w981):** the `Window overlaps:` line, windows against each other and the HUD,
    not allowed unless `hud-clusters.json` `windowOverlaps` holds the requester's words for that pair.
    Re-take the census on the merged result when another UI PR landed in between (#1280 checked
    its merges by compile and tests only).
12. **No drift.** Every anchored cluster (`hud-clusters.json`: the minimap with the quick buttons,
    the slide-out toggles and the hotbar; the top bar with the objectives) keeps its edges and gaps
    against its anchor within 2 px. Changing a cluster on purpose: say so, and update the file.
13. **Every touched panel looks like the game's.** `--touched <window>` checks each panel you
    changed, and every panel the census sees change, against a classic reference panel
    (`--ref`, the Inventory by default) on screen (`--shot`/`--ref-shot`): delta E 10 or less, the
    same art, the same see-through. A sentence ("keeps its translucent look") is not a check.
    **A window with no classic twin in the census** (w5048, UpgradeTool): pass `--touched <window> --ref <window>` to
    `ui_layout.py check`; without it Style names the missing reference panel and `pr_evidence.py` has no Style line to accept.
    **A translucent panel whose art the change does not touch** (title-menu panels: Mods, lobby settings): its on-screen
    delta E against another panel measures the animated background behind both (w1314: master's own unchanged Mods panel
    read 8.9 at 1920x1080 and 21.3 at 1280x800 against `P3_LobbySettings`), and `--ref` naming the touched panel itself is
    skipped ("Style: nothing checked"). Compare it with itself in the before player, same screen and rect:
    `scripts/deck_audit/ui_check.py style after.png --rect R --ref before.png --ref-rect R` (w1314: delta E 0.0), beside
    `ui_layout.py check`'s "no panel changed colour, alpha or art"; paste both and the other-panel numbers with their cause.
    **A see-through dialog that gains a control** reads its new content as colour: w1386's map marker edit dialog, the same
    panel and art, read delta E 6.1 against itself on master at 1280x800 because the new switch's white label sits inside its
    rect. Mask the new control's strip and measure the rest (w1386: 0.0 to 0.2 with the strip masked, 0.9 to 1.1 whole, a
    plain mean Lab over the rect from the census `rect`), and paste both numbers with the cause.
    **A text-only element** (a HUD banner line with no fill: `--touched` finds no panel, "no --touched panel is open"):
    compare its census `color`, `alpha` and `fontSize` before and after, and against the banner it sits among, and write
    them as delta E and alpha (w2691: `#FFD37CFF` both, delta E 0.0, alpha 1.00 vs 1.00). The on-screen sampler reads the
    world behind such text, not the text. `ui_layout.py check` also misses text growing over other HUD text inside an
    unchanged element rect (w2691: a second line reached into Station Info's header): look at the stills' glyphs there.
14. **The released checks.** A session loads its plugins when it starts. Before you merge, run the
    released `pr_evidence.py`; its verdict names its version and fails when GitHub has a newer
    one. Re-register and restart when it does. Post its verdict on the PR (`--comment`) before
    you merge: no CI job runs it yet.

**The line that would have caught both w733 misses:** a whole-screen layout census before and after,
with the whole HUD showing and every slide-out open, shows no new overlap between HUD blocks, no
anchored cluster moved more than 2 px, and every touched panel within delta E 10 and the same
see-through as a classic panel, checked by the released `pr_evidence.py`.

**A change made for the Deck reaches the desktop too** (w761: #1282, "classic Deck layout", raised about 300 texts
from 14 to 15/16 pt on every screen and made the classic packer place the I-key Inventory and Crafting windows on every
screen; on desktop three labels stopped fitting, the two windows left their default spots, swapped sides at
2560x1440 and jumped when the mouse crossed a building; Ben's rule: the desktop default does not change unless asked).

15. **Desktop before and after, even for a Deck change.** 1920x1080 and 2560x1440, the desktop's default UI scale,
    the classic layout: the I-key Inventory and Crafting, a building with its windows, the Blueprints, Technology
    and Mods windows. Each window's rect matches the base commit's unless the requester asked for the move (quote
    them). With a window open, move the pointer over two buildings so the hover card shows (it reserves room, and a
    packer that keeps off it moves windows while they are open), and drag one window and reopen the others.
    **Plus one desktop pass with the layout NOT forced** (w9513): every pass above starts with `{"layout": "classic"}`,
    so it shows the classic code and never which layout a desktop player gets by default. Start a pass with
    `{"setup": "device:desktop"}` (the game repo's DeckTour: a PC in Big Picture with the scripted controller, not a
    Deck), no `layout` step, press `e` and shoot the open Player Inventory: it must be the two windows, Inventory at the
    left edge and Crafting at the right, the middle clear, never the Deck hub. Required for any change to device
    detection, a layout or style default, or where a UI choice is stored (a choice made for one device is a local
    GameSettings key, never synced: Ben's Deck choice reached his desktop through Steam Cloud). Ben, 2026-12-16: "It
    looks bad when you're on a regular computer screen. That was made for the Steam Deck."
16. **A font-size change: every text compared.** Census before and after on every screen you can reach, then
    `text_diff.py` (unity-ui `layout-census.md`); look at each flagged text at full size. A label's fit is checked in
    the font it shows at runtime (`LocalizationHelper.ApplyFont`: Khyay for every Latin locale), not the font its
    prefab names.

17. **A player's photos, state for state (w764).** When the report is photos of a real device, each one is laid beside
    your still of the same screen in the same state before the first fix, and the state is set up in the built player
    (the objectives card up while a Command Core opens, Info after a real save and load, the pointer over a station with
    the inventory open, a long research queue, the Custom screen scrolled). A problem the photo shows that the tour's census
    does not count ("Count" cut to "Coun" / "t", a tile list showing 2.4 rows, a window under another) gets its count in
    the same change (`DeckTourChecks`: `midWord`, `shortLists`; the failing case is the test fixture). `ui_check.py shots`
    lists both beside `clipped`; each one is a finding until you have looked.
18. **Hidden means gone, and stays gone.** A fade or hide is checked 3 s after it was applied, not 0.3 s (the objectives
    card's own fade-in brought it back over a Command Core's column in half a second), and what is hidden takes no room
    (a faded card still held 330 units, so the window sat under nothing and was cut to three rows). A window the player
    placed is HUD to the windows the layout places: they keep off it.

20. **Every state the player can toggle, after a re-open, in the structured layout (w792).** A panel's toggles and tabs are
    switched on and off in the built player in each layout, and the docked pass closes and re-selects the building first: the
    dock changes a window's layout components when it docks (fitters off), and a row first laid out before the dock looks right
    while one docked first does not. Ben's Build 92 photo: the Ship Yard's Max buttons over the Requested field after exactly
    that order, which every earlier still (opened with the toggle already on) missed. The tour's `rowOverlaps` is 0 in every
    state.

21. **Layers are sibling order, and the test starts the object where the game creates it (w813).** In `GamePanels` a later
    sibling draws over an earlier one; a frame or panel built at run time is a last sibling, so it covers every window
    until something moves it. A test of that move starts the object last (the first w813 `PlaceAbove` test started the
    frame first, passed, and shipped a dock frame that hid and blocked every docked window; an adversarial review found
    it). Ben, w813: "objectives are on their own layer and game Ui panels should just show over top of them", so a
    window never keeps off the objectives card and the strip over it is the intended overlap (`openedPanels` lists
    `SelectionColumnStrip`).

22. **Nothing moves that the brief did not ask to move (w826, w894). Checked, no way out.** Take the census before and
    after on every standard screen and layout: 1920x1080 at UI 0.9, 1280x800 at UI 0.8, and 1280x800 docked (the Deck's
    default with a building selected), with a station selected so Station Info and the building hover card are up.
    The before census is a build of **current master** (the branch's merge base), rebuilt when you merge master in: a
    "before" build from earlier in the request predates master's own UI changes since, and its census blames them on
    you (w1155: the old before build put the Player Inventory beside a Cargo Hold 107 px from #1620's place; master's
    own build showed the same 107 px was #1620's, and two other differences were master's w1154 and w1151). Then:
    - `ui_layout.py moves --pair b-1920.json a-1920.json --pair b-1280.json a-1280.json --pair b-docked.json
      a-docked.json` lists every HUD block, window and hover panel that moved or resized more than 4 px, one per line,
      labelled with its screen and layout. Paste its `Moved:` line and every list line as printed.
    - Mark each line `asked (Ben): "his words"`, words from inside the brief's quotation marks that ask for **that element
      to move on that screen**. Anything else goes back where it was and the after census is taken again. There is no
      "justified": #1397 marked Station Info and the hover card "not asked: justified" in the dock and passed, and Ben
      saw them at the top left.
    - **A change that closes windows on purpose marks them as a group** (w5112: #4164, E closes every open window again,
      passed only by leaving states 11 and 64 out of its census, whose 27 `gone from the screen` lines were all windows
      the asked rule closes). Keep the state in the census, mark each of its gone lines `closed (the Gone line below)`,
      and add one line per rule: `- Gone (closed by the asked rule, <state>): GamePanels/BuildInfoPanel,
      GamePanels/InvAndCraft, Quad0: asked (ben): "With a building's windows open, E closes them (and the selection)."`,
      each element as `moves` prints it. It covers only the `gone from the screen` lines of the elements it names,
      pinned ones included (a pin says where a panel stands while it is up); a moved element, an element it does not
      name, an unmarked pinned gone line, a quote not in the brief and a name with no gone line all still fail.
    - `ui_layout.py pins a-1920.json a-1280.json a-docked.json` checks the places Ben fixed himself
      (`hud-pins.json`: Station Info just above the abilities, the building hover card just above the minimap,
      the Player Inventory off the left edge) in every after census, whatever the parent looked like: the dock had stacked
      Station Info and the hover card top left since w772, so every before/after diff after it saw them "unmoved". Paste
      its `Pinned:` line; a broken pin is put back. A pin changes only when the person asks, in a harness PR with their
      words.
    - A lane that cannot show every pin (`UI-w2975-chat-station-info`: 3 standing broken Station Info pins, no Player
      Inventory, no docked leg) does not give the `Pinned:` line: run the station tour on both builds too
      (`specs/w1064-craft-queue-grouping/run_station_tour_mac.sh` on a Mac), and before you read its 0 failures, check
      `tour.log` reached its last step ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-tours-0-failures-is-not-a-census-read-its-log-and-take-the-pins-from-the-station-tour-w3050-2026-11-04)).
    - Give `pr_evidence.py` the brief: `--brief <read_work's text saved to a file>`, or `Brief (Ben): "..."` lines in the
      PR with the person's words. It fails a quote that is not in the brief's quotations (#1392 quoted "Station Grid
      Information on the left of center", which nobody said), a Deck quote on a desktop line, a pinned element whose quote
      does not name it, a line that folds several elements together, and a `Moved:` or `Pinned:` line that leaves out a
      screen or the docked layout. A census counts as docked only with a building's window in the dock: one with a game
      window open instead (w4975: the Selected Stations window) reads `undocked`, so the docked leg comes from the pins
      census (unity-ui, "An open game window does not make a census docked").
    - `ff-pr merge` and the merge-on-green pilot run `pr_evidence.py --repo --pr` with no `--brief`, so a PASS with
      `--brief` alone is not the gate: the PR's `Brief (Ben): "..."` line must hold every quote its `Moved:` and
      `Window overlaps:` lines use, and the last check before you push runs without `--brief` (w3258: #3283 passed with
      `--brief` and the pilot refused it on green CI, its Brief line quoting half of Ben's sentence).
    - A critic finding that stands on master too is written `N standing, noted` on the `'Critic:'` line; it is not
      filed or handed up by default (w4341, lothsahn: "Are you flagging non-differences as problems?"). Only one a
      player hits in normal play goes in your report as "worth a fix?", and the person's orchestrator decides; a wNNN
      goes on the line only when a person asked for it filed (w3280's orchestrator: "handed up; Ben decides whether to
      file it").
    - A pinned element that only got taller or shorter is resized, not moved: its left and right edges within 1 px and
      its anchored edge (the bottom, over the abilities or the minimap) within 5 px (the census's 4 px plus the printed
      rounding). Its line still carries the requester's words from the brief that approved the change, but they need not
      name the panel: never ask a person again about something their answer already covered (w1824: Ben's "a few pixels
      shorter in those languages is fine" covered the hover card and Station Info on #2269). Any other change to a pinned
      element (a shift, a new width, a bottom edge that left its anchor) still needs their words naming it.

    The four corrections: "you did more with the overall layout than i wanted. like the station controls are not being
    put above objectives" (w722/w723); "why is station info at the top left? i didnt tell you to move that" (#1282); "it
    seems like you keep moving it to the top on the deck. I don't want that. I want it to just be in its normal position
    over the abilities ... Don't put it in formation with the other panels" (w894); "you put it up in the fucking, you
    know, array of panels up on the top left. Don't do that, put it back over the minimap, stop moving panels around that
    I don't ask you to move around" (w895). MEASURED (w894, editor censuses of develop 9798f308c): `ui_layout.py pins`
    breaks Station Info and the hover card at 1280x800 docked and passes 1920x1080 and 1280x800 undocked.

22. **A layout change lists every HUD element it moved (w813).** Measure the base build (the commit before the first PR
    of the layout work) and yours with the same tour, and put a table in the PR: each element whose place differs, with the
    person's quote or "not asked". w722 / w723 moved the Station Info box to the top-left corner as a side effect of
    packing windows around the strip; nobody asked, and it shipped until Ben, 2026-10-10: "why is station info at the top
    left? i didnt tell you to move that". The evidence for a moved element is a still of it before and after, not the
    tests of the layout around it. The base build is the pull request's merge-base with master (`git merge-base`),
    built by `build_player.sh`, not an older build that happens to be in the cache: w1227's first "before" was a
    master build from before another pull request, and `ui_layout.py moves` listed that pull request's hover tooltip
    as a move. w1329 did the same with a master build from before Lothsahn's w1299 (which widened the research queue
    heading in the scene): `moves` listed it and an objectives tip as moves until the merge-base build replaced it. Read a
    "NOT RESTORED" or a move of siblings that share a name (three objective tips are all `TipParent/TipText`) by their
    rects: since w1329 `ui_layout.py` matches them by place, not by census order. For a change that touches only a title-menu screen, the in-game census (`pins`, `moves`) is still
    required by `pr_evidence.py`: take it with the w1145 station tour (`specs/w1145-blueprint-folder-share/`) on both builds.
    **A timed element is not a move (w1386):** the opening voice-over puts `Subtitles/Text (TMP)` on screen at a moment that
    differs run to run, and `moves` read it as "gone from the screen" on a map still the change never touched (it showed in
    the before run of one layout and the after run of the other). Check it in the census files of both runs; if it is the
    subtitle (or another timed line), leave that still out of the pairs and say so in `Moved:`, never mark it asked.
23. **A tour that switches layouts is not a classic still (w813).** In the built player the structured dock stays open
    when the tour switches back to classic with a building selected, so a "classic" still shot after a docked pass was the
    dock (the census names it: `StructuredDock`, `StructuredStation`). Run one layout per player launch, and read the census
    names of the first still before trusting a set of them.
24. **Window overlaps measured by the tool, not by eye (w981).** Every open window (the Player Inventory, a Cargo Hold,
    Station Core or Station Grid panel, the Station strip, a slide-out) against the other windows and the HUD blocks is
    `ui_layout.py check`'s `Window overlaps:` line, and `ui_layout.py overlaps <census.json>` lists them for one census:
    both elements named, the overlap rect, NOT ALLOWED or allow-listed with the requester's words. Take the census with the
    windows in reach open: a Cargo Hold or Command Core selected and the Player Inventory up, at 1280x800 UI 0.8 classic,
    1920x1080 and docked. A new one, or one left between windows the change moved, fails (`pr_evidence.py`); one both
    censuses show and nothing moved is STANDING, which the report names. A popup over the window that opened it (a
    picker, a dialog) is a `CHILD POPUP`, by design and never counted (item 34, w4504). **Never measure a window overlap from the rects
    by hand and call it clean, and never accept "overlaps: 0" from the HUD-block count as covering windows**: w961's strip
    stood 11 px over the Player Inventory and w978's worker measured it by hand because `overlaps` said 0 for a window
    (Ben: "UI should be clean and flowy"). The allow-list is `hud-clusters.json` `windowOverlaps`, one entry per pair
    the requester asked for, their words in it and the situation they set (a window over a lower layer, item 34, is
    allow-listed by layer: a structure window over Station Info, any window over the Objectives card; Ben, w873: "yes put the station panel
    controls above station info and it should be over the player inventory" allows the strip over the Inventory only
    while the strip stands above Station Info); add one only in a harness PR with their words, never to pass a check.
    **A fix that clears one overlap runs `unity-ui/window_changes.py` on every before/after pair (w1911, 2026-10-24):** a NEW COVER
    of a window that was clear, or a RESIZED window nobody named, is a bug in the placement; when no way avoids it, put the
    options to the person with a still of each (lesson `a-ui-change-leaves-the-rest-of-the-screen-as-it-was`).
25. **A structure-selection window may cover the game world (w1019, w961).** The windows that selecting a structure
    opens (a building's window, Station Core, Cargo Hold, Player Inventory and the like) may cover the game world,
    the selected structure included: not an overlap defect, so do not flag it and do not move or resize a window to
    clear it (Ben, 2026-10-11, about w961's Station Core window over the selected core: "That's fine the ui elements
    that come from selecting structures can block the game world since they are closed and can be moved too"). Window
    over window, window over a HUD block and window over the station controls still count (items 11 and 24), except
    where the layer order puts the window higher (item 34: Station Info, the Objectives card and the tutorial; Ben,
    2026-10-24, w1911: "it doesnt matter if ui panels are overlapping structures in the game world. i never told you
    that was a requirement. its fine as it is. the player is interacting with the UI. if they want to see the station
    core they can move the window").
26. **Text is covered by drawn bounds, not by box (w727).** `ui_layout.py check` prints a `Covered text:` line and
    `ui_layout.py covered-text <census.json>` lists, for one census, every text of an opened screen (a hub tab, a window)
    whose DRAWN glyphs (`textRect` in the census) lie under an opaque element drawn above it. A new one fails; one both
    censuses show is STANDING, which the report names. Every other check compares RectTransform boxes, and a label that
    wraps or overflows its box reaches past it: the Technology tab's "Excess Research 0.0" was half under the hub's tab
    bar while `Opened panels` read 0 and the label's box was clear (found by looking at the still, not by the census).
    Take the census with the tool's current snippet or the Deck tour's `setup:census:` step so `textRect` is in it; a
    census without it prints "not measured", which is not "clean". Look at every still of a hub tab at full size as well.

**The line that would have caught w1386's light panel and w1296's dialog** (Ben, 2026-10-16: "the light panel is really
messed up obviously"; "looks terrible. you can do better"): every still is looked at on its own, at full size, and judged
the way a player would see it, one line each, before anyone else sees it; the census's `Shape:` line has no stretched
control, and a redesign goes out as 2 or 3 clearly different options built from the game's best existing dialogs
([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#judge-every-still-by-eye-before-the-person-sees-it-w1386-w1296-2026-10-16)).

27. **Eye check, per still, apart from every comparison (w1386, w1296).** Open each still at full size, grade it with the
    unity-ui `design-rubric.md` (nine questions, each PASS or FAIL with where) and write one line: is anything stretched or squashed out of its shape, is a window mostly empty or crammed into one corner, do
    labels run into each other or the title, is a dialog a dense block of text with no hierarchy, would a player call
    any of it broken or ugly? "Same both sides" answers another question: w1386's docked On/Off switch was a 485x23 bar
    on both sides and passed. A still that looks broken or poor is fixed before it goes to anyone; one standing on
    master is filed (wNNN) and named in the report's first lines. The PR carries `Eye: N stills looked at full size, M
    look broken or poor (<where the lines are>)`. An orchestrator relaying stills looks at them first, the same way.
28. **Shape, measured (w1396).** `ui_layout.py shape <every after census> [--repo <game repo>]` (unity-ui) prints the
    `Shape:` line: STRETCHED (a sprite drawn 2x or more off its own aspect: the w1386 switch, 225x150 drawn 485x23, is
    14.1x), MOSTLY EMPTY (a window or dialog under 40 % covered with one empty rectangle of 35 % or more: the w1386
    Light Structure panel at 1920x1080, 30 % and 37 %; the Cargo Hold, 24 % and 25 %, passes), WALL OF TEXT (8 or more
    lines in a box under 40 % of the screen wide). Fix a stretched control with its own size in the layout (a
    `LayoutElement`, `preserveAspect`, a fixed-size slot, as the game's other panels hold a switch); it passes only with
    the requester's words (`intended (who): "..."`). A mostly empty window or a wall of text is fixed or explained on the
    line (`looked: ...`). A census without `spriteSize` or `lines` (Deck tours before w1396) needs `--repo` for the
    sprites and cannot count lines: the line says "not measured", and the eye check covers it. Give `--repo` always: a
    sprite whose every pixel is transparent (the game's `transparent-block`, the hit area behind its tab and menu buttons)
    draws nothing, and only with the repo can the tool look at its pixels and leave it out (w1468: 45 STRETCHED without it,
    0 with it, and a `not judged:` line naming the sprite).
29. **A redesign is 2 or 3 options, built from the game's best dialogs (w1296).** When the work is a new dialog or panel,
    or the person said the look is wrong, list the game's best existing screens of that kind first (for a dialog: the
    mod-mismatch dialog, the research and unlock popups, the save and load panel) and build 2 or 3 clearly different
    layouts from their components: title row, list rows, buttons, spacing, fonts. Show each as built-game stills at
    1920x1080 and 1280x800 with the long content, and let the person pick. Ben (w1296): "reuse components when you can
    damnit". A round that only nudges spacing after the person said it looks wrong is the w1296 miss. Every option is
    different only in what the person named: each one keeps everything else where master has it (item 32).
30. **A fresh critic, not the author, before any person sees a still (w1399).** The worker sees what it meant: all three
    screens Ben rejected on 2026-10-16 had "Looked: yes" in their PRs (#1744, #1813, #1817), and models favour their own
    work and the framing they are given (w1399 research). `ui_look.py pack --after <still>::<census> ... --before <still>
    --repo <game repo> --brief <brief file> --out <dir>` builds the critic's whole input: each still, each window at its own
    pixels (and 2x), the game's reference panels (`docs/ui-style/ref/ref-*.png`) and the person's quoted words, held back
    until the critic has judged the stills alone. Run a fresh `ff-agents:ui-critic` on it (Codex: a direct `reviewer`
    child given the pack's `prompt.md`); never brief it with what you changed or meant. Before it starts, read the pack's
    `b/words.md`: the element your change moves must be named there, by the person's words (`--words "<their ask>"`) or
    the brief's ask heading pack adds without `--words`. A list of window names and rules alone grades the asked-for move
    BROKEN (w3111: w3099's critic, 4 BROKEN, then 0 with the ask passed). Write the brief's own descriptions (old UI
    text, new strings) without quote marks, and the person's words under a `Ben's words:` heading or after their name:
    `b/words.md` must list no UI text as the person's (w5744: w5685's critic graded the new hint BROKEN three times as a
    misquote of the old row's text, 0 once fixed). A style the brief names counts as an ask too: quote its own tokens (title font and tracking, accent, corners) from its source report into `--words`, or the critic grades the style's own type UGLY on every still (w4147: style B, Ben's pick in r197, Khyay caps titles; 11 of 11 mock stills UGLY for the title alone, three passes). A mock's backdrop is a whole game frame with the new window where the game opens the one it replaces, never a cropped panel on black (w4147). Its `critic.md` goes in the review
    folder with the stills. Fix every NEW broken or ugly finding or answer it with the person's words asking for exactly
    that; note the STANDING ones (`S standing, noted`; not filed or handed up by default, w4341; a small fix on a screen
    you already shoot is made here, w1546); before a finding is fixed, filed or handed up, name its still's setup: which
    windows were open, where each was opened (fresh, or where an earlier language or step left it) and the screen size;
    re-shoot it in a fresh session with a player's steps before you call it setup or a finding: a window short beside
    one the tour opened, dragged or left in an old place is SETUP; beside one the game opened itself it is a finding
    (w4341's fresh re-shoot of w4304's two-window "+3 de plus" at 1280x800 showed the game opens both: real, standing,
    [lesson](../lessons/verify-ui-with-full-content-like-a-player.md#what-the-test-setup-made-is-not-a-ui-finding-and-a-standing-one-is-noted-not-handed-up-w4341-2026-11-15)); shoot any coverage gap the critic names that is the person's own case; then pack the new stills for a new critic. Before fixing or filing a finding, name the census its still came from (as the windows open, or after a leg dragged one) and check it there; the before and after stills come from the same steps on both builds (w1790, w1821). NEW: this change made it, or the
    person's words ask for its kind of fix (w1386: "fix the ones that are clearly bugs", and the panel it fixed showed its
    On/Off switch stretched 14x, as on master). STANDING: the before still shows it too and no words ask for it. After
    three rounds with one still open, the person gets the options and the critic's report. The PR carries `Critic: <critic.md> (pack <id>, run R): N stills, M
    broken or ugly found (S standing, noted), F fixed, 0 open, K minor, A setup`. The unity-ui skill's `critic.md` is the recipe.
31. **Colour, measured against the before (w1399).** `ui_look.py colour <after.png>::<census.json> --before
    <before.png>::<census.json>` (unity-ui) prints the `Colour:` line, judging the pixels a player sees:
    - LOUD FILL: a flat fill over 0.1 % of the screen at CIELAB L* 60 or more and C* 25 or more. w1334's "+ Add stop" was
      #57B2D0, L* 68 ("the add stop bright blue is also painful on the eyes"). Master's own buttons are L* 49 to 56, and a
      progress or met-condition fill is exempt.
    - BLEED: a see-through control in a selected row more than delta E 5 off the same control in a plain row. w1334
      round 2's chips were at 13.6, round 1's opaque chips at 0.0 ("the active stop color is bleeding into a bunch of the
      panel's elements").
    - LOW CONTRAST: text under 3:1 against what is drawn behind it. w1334's "+ Add stop" label was 2.0:1.

    What the before still also shows is STANDING, listed and not counted. A finding passes only with the requester's
    words asking for it (`intended (who): "..."`). The fix is the game's quiet fill for a secondary action, opaque
    controls with the state on an edge or the number, and text that stands clear. No census: `--rect` the panel and
    `--same A:B` for each control in a selected row against its twin.

32. **Every option and mock moves only what the person named (w1429). Checked before the person sees the round.** On
    w1386 Ben asked only to move the Save New Blueprint button ("move the save new blueprint button up so that the
    warning buttons show underneath... and move it so slightly to the right") and had said "keep the station controls
    where they were"; the round-3 options A, B and C for 1280 each moved the station controls panel, and Ben: "getting
    extremely worried you guys moved the fucking station controls panel when i told you not to twelve times". Item 22
    and the hard rule checked the pull request; the options came before it, so nothing looked. Before a round goes out:
    - Take a census with every option still (a mock without a census: a still of master at the same size beside it),
      and master's census on the same screens and layouts (1920x1080, 1280x800, 1280x800 docked where the round covers
      them).
    - `ui_layout.py options --option A m-1280.json a-1280.json --option B m-1280.json b-1280.json ... --named <path
      fragment of each element the person's words name>` (unity-ui) prints the `Options:` line: each option IN, or OUT
      with every object it moved, resized or hid that is not named, and every pin it breaks. Exit 1 while one is OUT.
      `--named` takes only what the person's own quoted words name, by the census path of that object ("the save new
      blueprint button" is the button's own object, read off the census, not its window and not the strip beside it).
    - An OUT option is dropped, never offered and never "the one with a trade-off". When no option fits without moving
      an unnamed element, tell the person that conflict in plain words (what the named change needs, what is in its
      way) and offer only options that keep every unnamed element where it is (a smaller step, another place for the
      named element itself), or ask which element may move.
    - The fresh critic gets master's still as each option's `--before`; it fails every option with an unnamed move
      (`Unnamed moves:` in its report, item 30).
    - The report that offers the options pastes the `Options:` line. An orchestrator relaying the round checks it first.
    - **A screen with no census (a web page: an FF Factory portal screen, or a mock drawn into one; w4153):** the pixels
      are the census. Take the before and every option's still at the same size, from one run of the backend and with a
      fixed clock, and run `still_moves.py before.png option.png --named x0,y0,x1,y1` (unity-ui) with the rectangle the
      person's words name: it prints `Moves: none outside the named region`, or one `CHANGED` box per block that differs
      elsewhere. Every box is answered before the critic sees the round: it is the page's own state (the current row's
      mark on another route), or it is put back, or the move goes to the person as a question in words, with no still.
      w4153 sent two rounds to the critic with the sidebar's block grown (the list under it 74 px lower) and an unnamed
      panel cut from 787 to 590 px
      ([lesson](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#a-screen-with-no-census-compare-the-stills-w4153-2026-11-14)).

33. **The window matches the game's other windows: corners, header, padding (w1818). Measured, then looked at side by
    side.** A panel judged on its own passed twice with defects a player sees only beside another window. w1296's
    mods-per-save dialog (#1744): "the header for Content removed from this save looks bad since it's on too lines. The
    header should say something shorter that fits on one line so its not pushing up against the top of the panel".
    w1761's Calculations window, after a fresh critic "found nothing broken or ugly": "i dont like the differing
    border-radius values all smashed together. theres a circle around each letter, which is right next to the rounded
    border of the item, and the add calculation button has another separate radius. this needs to look cleaner and more
    unified, also the header font seems smaller than other headers. the UI needs to be consistent and clean", and "make
    the bottom padding a few more pixels too it feels crammed". Before any person sees the stills:
    - **A reference window, always.** Take a still and census of a window nobody asked to change (`docs/UI-Style.md`:
      Player Fleet, Select Recipe, Blueprints) at the same size and UI scale, or open one beside the new window. The
      critic's pack carries it (`ui_look.py pack` refuses to build without a reference), and every comparison names it.
    - **`ui_look.py family <after.png>::<census>#<window> --ref <ref.png>::<census>#<window>`** (unity-ui) prints the
      `Family:` line. MIXED CORNERS: more distinct corner radii than the reference uses (2 at least), or one no
      reference uses, read off the pixels of each drawn shape (icons are not shapes; a circle, a switch or a dot,
      counts only for NESTED). NESTED CORNERS: a circle, or a shape rounder than its rounded parent, within 4 px (or the parent's radius) of the parent's edge. SMALL HEADER: the
      header's font under 0.9x the reference title's. HEADER TWO LINES: it wraps. CRAMPED <EDGE>: content to the top or a
      side under 0.75x the reference's and 3 px or more less; to the bottom, the same against the window's own sides. Paste the line in `## Evidence`; a finding is fixed, or passes only with the requester's words
      asking for it (`intended (who): "..."`).
    - **Left to the eye and the critic** (rubric item 9): whether the corners read as one family when the tool cannot
      read a corner (a shape too close in colour to what is behind it), the header's weight and style, and how the room
      feels. Say which you looked at.
    - One corner radius for the window's rows, buttons and fields; a shape inside a rounded one takes the parent's radius
      less the gap, or gets room around it; the header at the other windows' title size and weight, on one line, with
      the same room above; the same padding at each edge as the reference, nothing against the top or the bottom.
34. **Name both layers before you call an overlap a defect (w2150).** "Before calling an overlap a defect, name both elements' layers; higher-over-lower is by design (Ben)". Layers, lowest first: the game
    world; HUD info (Station Info, the Objectives card and the tutorial, its Skip button included); station and
    structure UI windows and the panels the player opens. A higher layer over a lower one is not a finding and not a
    fix (Ben, 2026-10-25, w1911/w1966: "It doest matter. Station UI panels can show over other stuff like tutorial.
    Think of it in layers. Station UI is a higher layer than tutorial or station info. You don't need to fix this";
    a worker had spent two requests on a fix, PR #2434, closed unmerged). Temporary chat lines may cover a window too
    (Ben, w1432: "i'm ok with chat overlaying on the station controls, since its temporary"). Still findings: two
    elements of one layer over each other, a HUD piece over a window (a hover card or tooltip over a window is accepted: Ben, 2026-11-07, w3344, of the Low power card over the open Player Inventory's title bar: "It's fine that the low power hover panel covers text. It's a temporary world space panel that appears on hover."),
    and text cut off. The Inventory/Crafting window and a structure's window are mutually exclusive (Ben,
    2026-10-24): both open at once is a regression to report, and a forced-open still of them is not graded.
    **A child popup over the window that opened it is never a finding** (w4504): before you report, note, or hand up an
    overlap, ask who opened the thing on top. A picker, filter, colour picker or confirmation dialog a window opened for a
    choice that returns to it covers that window by design, and is left out of Flaws, STANDING and every count, with no
    "standing, noted" line (lothsahn, 2026-11-16: "These are popup dialogs from the prior window where the user has to
    make a selection and then returns to the prior window. Never worry about overlap in cases like this."). The same popup
    over another window or the HUD is graded as above. `ui_layout.py check` prints it as `CHILD POPUP`, apart from new,
    kept and standing; a check line from before ff-agents 1.34.330 counted it, so re-run it.
    Lesson: [a child popup over its own window is by design](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#a-child-popup-over-its-own-window-is-by-design-w4504-2026-11-16).
    Lesson: [UI overlaps follow the layer order](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#ui-overlaps-follow-the-layer-order-higher-over-lower-is-by-design-w2150-2026-10-25).
35. **An approval ask explains every change, with a cropped, marked pair.** Before you ask a person to OK a change, each
    change has its own `## Change <n>` section, in plain words: Before (what the player did and saw, step by step), After
    (what they see now), Fixes (the problem), Code (the file, the method, the value before and after), Unchanged (what
    does not change), and Stills (the before/after pair from `approval_ask.py mark`, cropped to the area that differs
    and ringed). `approval_ask.py check <ask.md>` passes before the `waiting_on_person` card goes out: a one-line
    summary, or a full-screen or unmarked still, fails it. A card that asks the person to pick between designs puts each
    option's own published stills in that option's description (w2664; FF Factory refuses it otherwise, twice on
    2026-11-16 per w4495). The fresh critic also gets each `pair.png` (item 30). Lesson:
    [an approval ask explains every change](../lessons/a-person-wait-is-declared-not-polled.md#an-approval-ask-explains-every-change-with-a-cropped-marked-pair).
36. **Open every still you cite at full size, and name what in it shows the claim (w2162).** That applies to a DONE, a
    PR or a report, and to another worker's still too. Its file name, its caption, a census line or a tool verdict is not
    a look. Write one line per still: what it proves, which pixels show it, and that nothing covers them (no hover card,
    banner or window in front). lothsahn reopened w2162 on 2026-10-25: "The w2174 still c-built-assembler.png ... does
    not prove the recipe survives construction. Its Assembler panel reads "Current Production / Click to change", which
    looks like the empty state, and the Atomic Printer hover card covers the panel." The Assembler panel's Current
    Production text is static: its recipe shows only as the icon beside it and in the Outputs slot (census: the
    `ProductionIcon` sprite), so crop and ring those.

37. **Build the mock the person saw, named by its still (w2580, w2669).** A pick from a card of mocks is a letter and a
    label until you name its still and what is visible in it (where on screen, which panel it sits against). Before
    building, read the person's words against it: Ben picked "C, the Tiles" with "i'm worried it might get cut off by
    the objectives panel", which pointed at the bottom-left card mock, not mock C's bottom-centre tiles; his C and D
    stills had not rendered (w2664). Ben: "That's not the hover panel mock I chose. I wanted the tile on the left above
    the controls panel". When the words and the still disagree, ask one question with both stills before building. The
    brief's `Picked (<who>): still: ...; shows: ...; words: "..."; matches: ...` line passes `pr_evidence.py --pick`
    before you start, and the PR's carries `beside:` a still of the build beside the picked mock
    ([lesson](../lessons/research-the-decision-not-the-topic.md#build-the-pick-the-person-saw-its-still-checked-against-their-words-w1323-w2580-2026-10-31)).

38. **A hover card or tooltip may cover a panel its hover does not show (w2885).** A hover card or tooltip (shown only while the pointer is on something) covering a persistent panel is not an overlap defect, not a reason to hold a PR and not a question for a person; `ui_layout.py` leaves that pair out (hud-clusters.json `transient`). Panels one hover shows (a hover card and its own tooltip or side panel) must not overlap each other, and that still counts. Persistent HUD panels and every other non-hover element keep items 11, 24 and 34 as they are (lothsahn, 2026-11-02, w2849: "No need to stop the overlap between those cards. The user can stop hovering to see the card", then "A hover covering another panel that isn't also triggered from the same hover is fine. But hover panels shouldn't overlap each other or the user can't see them").
39. **Tour the before build again after a merge that moves a neighbour, and check the edge of a scroll area (w2929).** w2920 (moving Station Info) merged in the middle of w2929, which was making the Command Core window fit at 1280x720. Its stills, taken before the merge, showed a clean window. After the merge, a fresh ui-critic found the window covering the station controls players see (BROKEN). Build `origin/master` at the merge, tour it as the new before, and tour your branch again; the Window overlaps line then reads 1 before, 0 after. A window must stop above the controls players see, not only above the strip that draws over the windows (`SelectionColumn`: `AboveDrawnStrip` with `StationPanel.Column`). The critic flagged the scroll area too. Its edge cut a stop through its text, and a cut row sat flush on the button under it (UGLY, twice). The fix: end the viewport at the top of a row it would cut (`WindowFitRows`), and keep a gap above a footer pinned under it (`WindowFit.FooterGap`). Look at the row at the bottom edge of every scrolling still before the critic does.
40. **Tour a HUD strip that grows at runtime at its fullest, against its neighbours, at every UI scale (w2952).** #3074 (w2923) let the alert row (`AttackWarnings`, inside the hotbar's `ActionBarParent`) widen left as alert kinds came up. Its tour showed one alert, so it passed; the nightly merge review toured every alert kind up at UI 0.9, 1.0 and 1.25 and at 1280x720, 1280x800, 1920x1080 and 2560x1440, and the last tile covered the Space badge in 16 of 30 stills (every 1920 and 2560 one) and ran under the station controls or Station Info in 9 at 1280 wide. For a strip whose width comes from content (alerts, a queue, a tab row, chips), tour it full: every kind or the most items the game can show, at those three scales and four sizes, and measure it against each neighbour, not only against the screen edge. The fix places the row from its neighbours' rects (`AttackWarningPanel.Place`: stop short of the ability row, start right of the controls and Station Info, wrap to two rows, else stand above). **A piece nested inside another block turns that block's standing overlaps into "kept":** `ui_layout.py check` counts every overlap of `ActionBarParent` with its neighbours as "kept between blocks the change moved" once `AttackWarnings` moves inside it, though none of them is new. Compare each kept pair's area with the before build's and say on the `Overlaps:` line that each is the same or smaller (w2952: Station Info 124,613 to 54,725 px², the controls 204,114 to 204,114); a kept pair that grew is this change's.

41. **Five census and build traps of one fix pack (w3827, recorded and fixed by w3846).** w3827 restored the UI that the
    11-07..09 merges broke (the Player Inventory's height at 1280x720), and five of its checks misled it:
    - **A row a RectMask2D hides is not a finding.** The fix's core-open at 1280x720 counted clipped 30, overlaps 4,
      unreachable 4: every one an inventory slot in a row scrolled out of InventoryGridFit's view, a RectMask2D with no
      ScrollRect, and the still showed nothing there. The Deck tour census (`DeckTour.IsVisible`, which `ui_check.py shots`
      reads) now skips anything whose centre an enclosing RectMask2D or Mask hides (`DeckTourChecks.MaskedOut`). A player
      built before that change still counts them: check a flagged path against the still before you chase it.
    - **"Cut off by the screen edge" is where the glyphs are.** `ui_layout.py check` called Station Core cut off 33 px:
      stability-count's padded TMP box reached x 1313 on a 1280 screen, while the drawn frame ended at x 1276. It now
      measures a text's `textRect` (drawn glyph bounds) where the census has one.
    - **Commit before you build, and edit nothing tracked while it runs.** `build_player.sh` restores every tracked file it
      finds changed when the build ends, so w3827's uncommitted doc edit was reverted; the diff is kept as
      `restored.patch` in the build's cache entry beside the player. `git apply` it from there if it happens.
    - **A fix pack's before is the commit before the regressing merge, not master.** Give ui-critic (and `ui_layout.py
      moves`) the true before: w3827's run 2 against master flagged the restored layout as 6 "moves", each the fix itself
      (the inventory's title back on top, equal to the true before 36616e3c54). Name the before's commit in `Critic:` and
      `Moved:`. Item 22's "current master" holds for a change; for a restore, master is the broken state.
    - **`pr_evidence.py` reads a bulleted `Moved:` line.** It read `Moved:` only as a bare line, unlike every other field
      (`field()`, w3050), so `- Moved: 0 element move(s) ...` read as no Moved line at all; it accepts `- ` and `* ` now.

42. **Before calling an input lost, check what the tour's own setup left in hand (w4075).** w4063 reported "the first
    still right click on the open map is lost" (3 of 3 runs). Its setup ended with `ffauto:blueprint.placewaiting`, and
    `blueprint.place` and `blueprint.placewaiting` both leave the placed blueprint held (`HoldsActiveBlueprint`; the
    census of a still after each had the held-blueprint hint "Hold L3 to hide ranges", 2 matches, and 0 after
    `ffauto:blueprint.drop`; measured on 9763bc2e26). A right press with a blueprint in hand only clears the hand, by
    design (`AltActionPressLatch`), so that first click did what it should; with a `blueprint.drop` before
    `ui.map|open`, the first click removed its ghost like the other 17. Drop the hand after the last place, and before a
    claim that an input was dropped, compare the still before it with the still after for state the input changed
    (the hint, the hand, a selection), not only the target. The same tour's Assembler legs ran behind the pause menu
    (an Escape with nothing to cancel, unity-ui's w3041 note): look at every still a verdict rests on.
43. **Four traps of one hover-card column fit (w4126).**
    - **A live value is not a move.** `ui_layout.py moves` counted the Battery card's charge row as moved 5 px. The
      battery's live charge read "6 % (1.33kWh)" before and "3 % (725Wh)" after, and the row's word beside it follows the
      value's width. Pair stills whose live text is as wide (measured: the after run's English still after the switch
      back read 1186.7 against master's 1186.7, and showed no move), or hold the value. Say on `Moved:` which still was
      paired and why.
    - **Check the critic's "what changed" against the census.** A fresh ui-critic called the change a no-op. The census
      had Russian "Вверх" at x 1182 before and 1201 after. A critic finding of no change or a move is a claim; measure
      it before you act on it.
    - **A fit that lines things up keeps what already lined up.** A column set at the longest label plus the gap pulled
      English's values 19 px left. On master they had stood in line with the charge row's word above them, and nobody
      asked to move them. Keep the scene's own column as the floor, and run `moves` on the language that already passed.
    - **Merge `origin/master` before the evidence round, not at push time.** w4163 shortened the very Russian label the
      fit was for ("Цена стабильности" for "Стоимость стабильности", 152 against 195 units). Two rounds of stills and a
      critic run, of a card that grew for a label master no longer had, went stale.
44. **Publish the evidence, censuses included, before a turn ends with the UI PR open (w4216).** w4216 moved to biscuit
    for its merge after FF Factory's Evidence check refused PR #3637. The earlier workers' before and after
    `*-layout.json` censuses stayed on their own machines, so none of the `ui_layout.py` and `ui_look.py` lines could be
    run again. Answering the checker took two new Linux player builds and eight tour legs (about 2 hours, measured).
    Before you end a turn with a UI PR still open (a wait on CI, a handover, a refused merge), use `publish_review` on
    the stills and clips, plus one zip of the before and after censuses, the tour script, the tool output lines
    (`check`, `moves`, `pins`, `shape`, `colour`) and critic.md. A worker on any machine can then run the checks again
    without rebuilding.
    - **Read a clip's frame rate before you use it.** On a loaded machine (biscuit, load average 30 to 48 on 16 cores)
      the same `record` step came out at 8 fps on two legs and 65 fps on another. `tour.log` prints `recorded <name>: N
      frames in S s (F fps)`. Record again any leg under 30 fps, at a quieter time if you can; `pr_evidence.py` refuses
      1 to 9 fps.
45. **A card that only loses rows still needs a measured Style line, and a tour still needs a held icon (w4268).**
    - `ui_layout.py check` with the default `--ref InventoryPanel` prints `no panel changed colour, alpha or art` for a
      hover card whose rows were removed (only its size changed, no Inventory open), and `pr_evidence.py` refuses that
      line: it has no delta E and alpha. Compare the card with its own before: `--before <before census> --after <after
      census> --touched HoverDescription --ref HoverDescription --shot <after png> --ref-shot <before png>`. The card is
      see-through, so take delta E from the stills (`--shot/--ref-shot`), not the census colours; w4268 measured 5.6.
      Any panel nobody recoloured works the same way: `--touched <it> --ref <it>`.
    - Structures placed for a tour form one station only when every gap between them holds a Connector facing Right
      (rotation 1, which links the tiles left and right). Before you read a power or warning still, check in the census
      or the still that they share one station. The station's warning icons blink (every 0.75 s), so take each still
      twice about 0.8 s apart and keep the one that shows the icon ([unity-ui](../../unity-ui/SKILL.md), "Tour worlds
      on one station").

46. **A UI element built in code has a test that it draws, and is looked at in the editor too (w4386).** The Technology
    window's tree lost every connector line in the editor for 40 days: `TechTreePanel` made "Connectors" with only a
    RectTransform, uGUI 2.0's `Graphic` adds its CanvasRenderer lazily behind a `ReferenceEquals` null check, and the
    editor's fake-null `GetComponent` defeats it (a built player drew the lines). Create such a GameObject with
    `typeof(CanvasRenderer)`, give a Graphic class of ours `[RequireComponent(typeof(CanvasRenderer))]` (the game repo's
    `GraphicCanvasRendererGuardTest` fails without it), name the test that asserts the element has a live renderer and a
    non-empty mesh, and look at it in the editor as well as the player
    ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-ui-element-built-in-code-has-a-test-that-it-draws-and-is-looked-at-in-the-editor-too-w4386-2026-11-16)).

47. **A change whose effect is in the world is shown in the world (w4383).** When the panel only words a change and its
    effect is where a ship lands or which way something faces, shoot that effect in a setup where before and after differ
    (a landing zone turned away from Up), in both builds; a save where both act the same earns the critic's "the ask is
    not shown". Recipe: `rotate.at|x|z|cw|4`, `hauler.waittime`, a `landingzone.zonedump` poll for `inStation`
    ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-change-whose-effect-is-in-the-world-is-shown-in-the-world-with-a-setup-where-before-and-after-differ-w4383-2026-11-15)).

48. **Ask about a kept window overlap before you leave a PR to merge on green (w4222).** An overlap that was already on
    master turns "kept" once the change moves either element: on PR #3644 a parent set 150 tiles away moved the Inserter
    Bot's world marker (`IconImage(Clone)`), which drew over the bot's window before and after. `pr_evidence.py` then
    passes the `Window overlaps:` line only with `intended (who): "words"` whose words are in a `Brief (who): "..."` line
    of the PR, and a note about the feature itself does not cover it. The merge-on-green attempt failed on this check, and
    the request stood a day. Ask the requester with `waiting_on_person` as soon as the census shows a KEPT pair (use
    `decided_override` when their note settles only the feature), add their card answer as a
    `Brief (who, date): "..."` line, and quote it on the `Window overlaps:` line.

49. **An FFU UI or play-through claim names the real-input run that proves it (w8338).** It gives the `--ui-script`
    file, the number of controls, and the number failed or `known`. A run driven by ops, the agent API or `ffu-mcp`
    tools verifies no control: an op-driven tutorial win missed a dead hotbar click (w8330)
    ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#ffu-ui-checks-and-play-throughs-go-through-real-mouse-and-keyboard-input-never-ops-w8338-2026-12-05)).

19. **The Deck tour is a stand-in (w770).** It forces its own window size and a scripted Deck, so it cannot show Steam's
    layout choice, the Proton first-frame resolution, the Steam client version or touch. A Deck UI change says "verified on
    a real Deck" or "not verified on a real Deck" ([deck.md](deck.md)). For a stored bad size use `-ffDeckTourSize none
    -ffDeckTourPrefs` (w771): more coverage, still not a Deck.

In the pull request (`## Evidence`, [merge.md](merge.md)) a UI change adds:

```markdown
Content: late-game audit save w718-lategame.zip (212 techs, 140 recipes, 24 blueprints, 9 fleets, 6 objectives)
Full content: every tab's grid/list/tree whole or scrolling, fill 78-96 % (ui_check fill); Info lists 6 objectives
Style: BlueprintPanelChild (touched) vs InvAndCraft/InventoryPanel: delta E 2.1 (on screen), alpha 1.00 vs 1.00, same art
Overlaps: 4 block pairs before, 4 after, 0 new, 0 kept between blocks the change moved (ui_layout.py, whole screen, block depth 2); 1 opened-panel pair(s) over the HUD, not counted here
Window overlaps: 0 not allowed after, 0 before, 0 new, 0 kept between windows the change moved, 0 standing; 1 allow-listed with the requester's words (hud-clusters.json windowOverlaps) (ui_layout.py, whole screen, open windows against the HUD and each other)
Opened panels: 1 opened panel pair(s) over the HUD (allowed: Ben, w732 and w742), 0 under the HUD, 0 not clickable, 0 cut off by the screen edge, HUD restored on close: yes (3 covered, 0 hidden, checked in closed.json)
Alignment: max drift 0 px over the clusters (bottom-right HUD, top-left HUD); tolerance 2 px
Moved: 1 element move(s) over 4 px at 1920x1080 undocked, 1280x800 undocked, 1280x800 docked (ui_layout.py moves, the same save and screens before and after); ...
- 1280x800 undocked GamePanels/BlueprintPanelChild: x +0, y +40 px (was 392,68 458x376, now 392,108 458x376): asked (Ben): "move the blueprint window down so it clears the top bar on the deck"
Pinned: 3 pin(s) in 3 census(es) (1920x1080 undocked, 1280x800 undocked, 1280x800 docked): 0 broken, 0 not shown (ui_layout.py pins, hud-pins.json: Station Info, building hover card, Player Inventory)
Brief (Ben): "move the blueprint window down so it clears the top bar on the deck"
Shape: 0 stretched, 0 mostly empty, 0 wall(s) of text over 3 census(es) (ui_layout.py shape: ...)
Eye: 18 stills looked at full size, 0 look broken or poor (/srv/fff/review/wNNN/shots.md, the Eye column)
Colour: 0 loud fill(s), 0 state tint(s) bleeding into controls, 0 low-contrast text(s) over 6 still(s) (ui_look.py colour ...); standing (on the before still too, not counted): 0 loud, 0 bleeding, 2 low-contrast
Critic: /srv/fff/review/wNNN/critic.md (pack 3f2a91ab, run 2): 6 stills, 2 broken or ugly found, 2 fixed, 0 open, 3 minor
Shots: /srv/fff/review/wNNN/shots.md (one line per still against Ben's words)
Clips: after-1280.mp4, 60 fps; idle and hover per tab at 0-4 s, 4-8 s ...; ui_check flicker: 0 regions
```

`pr_evidence.py` fails a UI change without these lines, with a clip of 1 to 9 fps, with a new
overlap (between HUD blocks, or a new or kept `Window overlaps:`), an opened panel under the HUD, not clickable, cut off or leaving the HUD unrestored (the
`Opened panels:` line, required when the `Overlaps:` line counts an opened-panel pair), a drift over 2 px, a `Style:` line without a measured delta E and alpha, or a delta E over
10, a `Moved:` or `Pinned:` line missing a screen or the docked layout, a move not asked for in the brief's own words, a
broken pin (item 22), no `Shape:` line or a stretched sprite on it, a mostly empty window or wall of text not explained
on it (item 28), no `Eye:` line, or one with a still that looks broken or poor and no filed request (item 27), no
`Critic:` line, one with no pack id, or one with a broken or ugly finding open and neither filed nor answered with the
person's words (item 30), or no `Colour:` line, or one with a new finding (item 31). A difference the requester asked for passes with their words on its line:
`intended (Ben): "..."`. A scene file (`Assets/Scenes/*.unity`) counts as UI.

**A drag, drop or press-and-hold gesture** is shown with the real input module, not `ffauto:ui.drag` or `pointer.*` alone (those
dispatch the events themselves and never reach `InputSystemUIInputModule`): use `ui.drag ...|real` or a pointer-event test, with the app
focused. A gesture that "does nothing" in a background window is not a finding (w875;
[pointer input needs OS focus](../../project-memory/memories/ui-pointer-input-needs-os-focus-and-ui-drag-bypasses-the-module.md)).

**A size or spacing change shows candidates, not one size (w3316; w3243, w2195).** When the request is "too big", "too small" or any size or spacing change, the stills for the person show 2 or 3 candidate sizes side by side in one image (for example the current size, a middle size and the other bound), covering each zoom or resolution the person named, from a built game, with each candidate's measured size labelled. Where a visible reference exists, match it rather than guess a multiplier. Ben: "Still too small; make the lines thicker but keep the pads off the structures." ([lesson](../lessons/visual-fixes-are-verified-by-looking.md#a-resize-brings-candidate-sizes-side-by-side-not-one-new-size-w3243-w2195-w3316)).

Lessons behind this list:
[a resize brings candidate sizes side by side](../lessons/visual-fixes-are-verified-by-looking.md#a-resize-brings-candidate-sizes-side-by-side-not-one-new-size-w3243-w2195-w3316),
[verify UI with full content, like a player](../lessons/verify-ui-with-full-content-like-a-player.md),
[a UI change leaves the rest of the screen as it was](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md),
[judge every UI still by eye](../lessons/verify-ui-with-full-content-like-a-player.md#judge-every-still-by-eye-before-the-person-sees-it-w1386-w1296-2026-10-16),
[a fresh critic judges the design, not its author](../lessons/verify-ui-with-full-content-like-a-player.md#a-fresh-critic-not-the-author-judges-the-design-w1399-2026-10-16).
