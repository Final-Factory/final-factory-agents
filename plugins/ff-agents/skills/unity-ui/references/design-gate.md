# unity-ui: Judge the design before anyone sees it (w1399)

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 5a. Judge the design before anyone sees it (w1399)

Every check above compares one thing with another. None asks whether the screen looks good, so Ben's corrections of
2026-10-16 ("you make bad UI mistakes constantly") went past three workers that had all written "Looked: yes". Before a
still or a mock goes to anyone:

1. **Build from what the game draws.** The game repo's `docs/UI-Style.md` lists the components with the colours they come
   out as on screen, the states, the spacing and the reference panels.
   **UI alpha blends in linear space here** (measured, w1399): a see-through colour draws much stronger than in an sRGB
   mock, so give controls opaque fills, show a selected row's state on an edge or its number, and read colours off the
   built pixels.
2. **Grade every still yourself** with [design-rubric.md](../design-rubric.md), nine PASS/FAIL questions with where. That is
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
4. **A fresh critic, never you.** [critic.md](../critic.md) is the recipe:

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
