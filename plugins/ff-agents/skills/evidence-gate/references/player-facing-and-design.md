# evidence-gate: UI changes, player-facing work and design edits

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Move only what the person asked to move

**A hard rule for every UI change** (Ben, w894, after four corrections: "stop moving panels around that I don't ask you
to move around. It's driving me crazy."; [lesson](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#move-only-what-the-person-asked-to-move-the-hard-rule-w894-2026-10-10)).
Never move, re-anchor, restack or regroup an existing panel, HUD element or hover panel unless the brief quotes the
person asking for that exact element to move. Census 1920x1080, 1280x800 and 1280x800 docked; `ui_layout.py moves` and
`pins`; `pr_evidence.py --brief` fails any move not asked for in the brief's own words and any broken pin
([UI checklist](../checklists/ui.md), item 22). Windows the asked change closes on purpose stay in the census: one `- Gone
(why): <element>, <element>: asked (who): "..."` line marks the `gone from the screen` lines of the elements it names,
pinned ones included, and nothing else (w5112, #4164).

**Options and mocks too** (Ben, w1429, the fifth correction: "getting extremely worried you guys moved the fucking station
controls panel when i told you not to twelve times"; [lesson](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#options-and-mocks-move-only-what-the-person-named-w1429-2026-10-17)). An
option or mock may move only the elements the person named. When the named change does not fit, report the conflict and
offer only options that keep every unnamed element in place, or ask; never offer one that moves it. `ui_layout.py
options` against master's census puts each option IN or OUT before the round goes out, and the critic fails an option
with an unnamed move (item 32).

## Player-facing work: design and mocks first, code after the person's review

Ben, 2026-11-12, on FFU's FP.21 picker: "it looks like you're just throwing together a prototype, instead of carefully
designing, mocking, iterating, and reviewing things". Before code for anything a player sees (a panel, the HUD, the
world's look, the camera), write a short design, mock it beside the reference (FF1's equivalent screen), 2 or 3 options
where the look is a choice, run the critic, and get the person's pick. A stand-in look never ships as the product;
"functional" is not the bar, FF1 or better is. A plan or fan-out row that is player-facing starts with that design step
([lesson](../lessons/design-and-mock-player-facing-work-before-code.md); [UI checklist](../checklists/ui.md), item 0).

## No UI still reaches a person before the design gate

Ben, 2026-10-16: "you make bad UI mistakes constantly". The gate, at the top of the [UI checklist](../checklists/ui.md):
1. Build from the game's own components and colours (the game repo's `docs/UI-Style.md`).
2. Grade every still yourself with the unity-ui `design-rubric.md` (`Eye:`).
3. Measure it against the before with `ui_look.py colour` and `ui_layout.py shape` (`Colour:`, `Shape:`), and against a
   reference window of the game's with `ui_look.py family` (`Family:`: corners, header, padding; item 33).
4. Have a **fresh** `ff-agents:ui-critic` grade the pack `ui_look.py pack` builds (`Critic:`), and fix or answer each
   broken or ugly finding. What the test setup made (a window the tour forced open or dragged, a place an earlier
   language left, a live value) is SETUP, not a finding, and a STANDING one is noted (`S standing, noted`), not filed or handed
   up by default ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#what-the-test-setup-made-is-not-a-ui-finding-and-a-standing-one-is-noted-not-handed-up-w4341-2026-11-15), w4341); a coverage gap the critic names that is
   the person's own case gets its stills
   ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-standing-finding-is-filed-with-its-wnnn-or-fixed-and-the-critics-coverage-gap-is-shot-w1546-2026-10-19)).
   A finding names its still's state (open or dragged) and is checked in the censuses before it is fixed or filed
   ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-critics-finding-names-its-stills-state-before-it-is-fixed-or-filed-open-or-dragged-same-steps-both-sides-w1790-w1821-2026-10-23)).
   A tour's "0 failures" counts only once its `tour.log` shows the steps ran, and a lane that cannot show every pin
   takes its `Pinned:` line from the station tour ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-tours-0-failures-is-not-a-census-read-its-log-and-take-the-pins-from-the-station-tour-w3050-2026-11-04)).

"Same both sides", a clean census and "Looked: yes" are not that answer. A redesign goes out as 2-3 clearly different
options built from the game's best existing dialogs (Ben, w1296: "reuse components when you can damnit"). Orchestrators
look first and relay only with the critic's report (FF Factory `read_rules ui`). Items 27-31 and 33;
[lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-fresh-critic-not-the-author-judges-the-design-w1399-2026-10-16).

## Design and model edits: edit the part the person named

Ben, w2195 and w2992: "i want the platform itself taller, not just the top spire thing"; "i was just saying the big
spinning thing under it was spikey". Before a design, concept or model edit, write which part each of the person's
descriptive words refers to and which part the edit changes; a trait said of a neighbour or reference object is not
carried over ([lesson](../lessons/research-the-decision-not-the-topic.md#name-the-part-the-persons-words-describe-then-edit-that-part-w2195-w2992-2026-11-04); [visual checklist](../checklists/visual.md), item 1b).
