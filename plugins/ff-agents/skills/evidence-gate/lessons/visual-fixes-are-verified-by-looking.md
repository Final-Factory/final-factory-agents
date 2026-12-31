---
name: visual-fixes-are-verified-by-looking
description: "A visual or feel fix is done only when someone looked at it (FFU work a player sees is done only when a worker has played the Windows player build beside FF1 in a new single-player game, with FF1's own art and FFU-beside-FF1 stills at the same zoom, w7589), and the person looks at it inline: each still and clip as ![name](<absolute path>), never a bare path or folder (w1384) (new art also matches the art language, checked against a reference asset; a new or changed world model is shown in a built game beside its neighbours, w2204; recreated art, FFU's included, is graded against a capture of the reference in the built game and by the art language, never only its file, w2895): a built player, a clip that contains the event, compared with the intended look in the person's own words. Measurements and watch_video support the look; they do not replace it."
date: 2026-10-11
---

# A visual fix is verified by looking

**Rule.** A change a player sees is verified in a built player, with before and after clips that
contain the event, checked frame by frame against the intended look as the person described it.
`watch_video` and its blind model review are a second opinion. A measurement, a pull request
title or a tool verdict is not a look.

**Why.** Three fixes merged on 2026-10-01 and 02 on evidence for a different claim.

- **Two players on one mobile station (#884).** Verified by position numbers: the other rider's
  ship was 0.0 units from its seat. In the 0.50.0.64 build Ben found the rider still drawn with
  engine exhaust. The numbers measured where the ship was, not how it looked.
- **Miner bot death explosions (#886).** The proof was frame sequences from an editor rig; the
  pull request says "No real station was deconstructed". It merged 39 minutes after it opened. In
  the same build Ben found the explosion still huge.
- **Quick craft asking for an item a bot is carrying (#913).** Merged 37 minutes after it opened
  with "The `watch_video` review is pending". Its clips were editor frames at about 12 fps, and
  by the orchestrator's account they did not contain the moment the report was about.

The orchestrator had reported the first two to Ben as fixed. Ben: "did you even visually verify
this", "VISUALLY VERIFY STUFF WITH VIDEO". Its record of that week also says the blind model
review passed clips that did not contain the event, and approved a mistake because the brief
described the mistake as the intended look.

**How to apply.** [The visual checklist](../checklists/visual.md), in short:

- Quote the person's description of what is wrong or what they want. Don't review against your
  own description alone.
- A built player from the slot pool, and the real event reached the way a player reaches it.
- Name the frames where the event is. Step through them yourself, at a zoom where the detail
  shows.
- Report what you looked at. "Fixed" is for what was seen; otherwise say "changed, not yet seen
  in a built game".
- An orchestrator does not report a visual fix as done from a title, a table or a verdict. It
  says what evidence the worker named.

## Hunt for what should not be there (w895, w1015)

**Rule.** A visual check has two questions, asked separately: (1) is each thing the brief asked for
there, and (2) what is on screen that the brief did not ask for? Answer (2) for every still and every
frame of every sheet, as a written list: duplicate or leftover objects, ghost copies, dark or unlit
silhouettes, stale UI, things overlapping or drawn on the wrong layer, flicker, clipped text. Each
item is explained (and the person would call it intended) or fixed before the word "matches".

**Why.** Ben corrected the same miss twice.

- **w895, PR #1406 v2 (2026-10-10).** The worker verified a hover card by a measurement (census
  depth) instead of looking at the still. The card still read on top of the Defense Platform panel.
  Ben: "the hover panel is clearly showing over the defense platform and then also intersecting with,
  like, those sliders and stuff, which is bad, but it should just be behind the panels altogether."
- **w1015, victory cinematic, PR #1487 (2026-10-11).** The worker checked sixteen labelled frames and
  said they "match" Ben's six steps. The clip shows a dark ghost copy of the vessel left behind during
  the pan. Ben: "why is there a black ghost vessel that stays behind, it looks weird".

In both, the evidence was read against the request ("is X there?"), so anything extra was invisible
to the check: nobody was looking for it.

**How to apply.**

1. After the "matches the brief" pass, do a second pass with the brief closed. Per frame write one
   line: what is visible that was not asked for, or "looked for ghosts, leftovers, silhouettes,
   stale UI, overlaps, z-order, flicker, clipped text: none".
2. Zoom on the moving thing's start position, the area behind a camera pan, and every edge where two
   panels or objects meet. Ghosts live where the object was a moment ago.
3. `watch_video --mode vfx` has an "Out of place" section answered without the brief. It is a second
   opinion: read it, then look yourself; its silence clears nothing.
4. Put the list in the report under "Looked for, not asked for". The checklist line is
   [visual.md](../checklists/visual.md) item 5b (Artifact hunt).

## Every "it's gone" is shown close up, against every surface (w1567)

**Rule.** A sentence that says a visual defect is gone ("no z-fight") or that an effect happens ("ships spaghettify",
"pulls in the boss") is a claim with its own proof: a full-resolution (1:1) crop of that exact moment, or a slowed clip
segment of it (0.25x and its seconds). A z-fight or occlusion claim is shown over every surface the effect overlaps
(terrain, structures and hulls, other effects), not one. The fresh critic gets each claim as a question to answer from
those crops, not as a statement to agree with.

**Why.** Ben corrected the same claim twice on w1470, the Singularity Lance's black hole (PR #1921):

- **2026-10-18, v2 clips.** The worker's review and a video review passed them. Ben: "visually it looks like its z
  fighting in the screenshot with the antimatter nexus or something, and its not pulling in the boss".
- **2026-10-19, the A/B/C previews.** The fix depth-tested the hole once at its own front. Its proof (PR #1921 Evidence)
  was one clip, `w1470-lance-nexus-60fps.mp4`, against one occluder: "the ring occludes the hole with a stable edge;
  frame-to-frame flicker over 59 frames had a median of 2.1/255". The spaghettify rested on the worker's own look
  ("the hulls stretch into the core and thin out") with "watch_video's second opinion has not been run yet". The note
  said the z-fight was gone and that ships spaghettify into the core. Ben: "the units dont really spagettify when they
  get pulled in and also theres still weird z fighting where the blakc hole isnt overtop of the terrain".

A z-fight at the hole's edge covers a few pixels; a frame-wide median hides it, and the terrain was never in a check.
A stretch on a ship that is a few dozen pixels long in a 1920x1136 camp shot does not show on a contact sheet. The
close-up crops that existed (`*-closeup.png`) were not tied to a claim, and nobody but the author was asked about one.
(Read from PR #1921's description and its `specs/w1470-singularity-lance/plan.md`; the worker's transcript and the
portal's review folder were not reachable from the w1567 sandbox, so the scale it judged at is inferred, not read.)

**How to apply.**

1. While writing the note, mark each defect-gone or effect-present sentence. For each, cut a 1:1 crop of the moment
   (or a 0.25x segment), name it after the claim, and write `Close-ups: <claim>: <file>; ...`.
2. For an occlusion claim, write `Surfaces:` with every surface the effect's footprint crosses in any shot (look at the
   terrain under it, the buildings beside it, the other VFX in front), and crop the edge over each.
3. Run `pr_evidence.py --note <note.md> --questions q.md` before `publish_review`: it fails a claim without a close-up
   or a surface without its crop, checks the files are in the note's folder, and writes the claims as questions.
4. Hand the fresh critic `q.md` and the crops (a new subagent, or `watch_video --mode vfx --brief q.md`). Its answers
   go in the note; a "no" or "can't tell" sends the claim back. The checklist line is [visual.md](../checklists/visual.md)
   item 5g; the PR's Evidence carries the same `Close-ups:` and `Surfaces:` lines, which `pr_evidence.py` checks.

## A transition is stepped every frame on the object, and "it disappears" is cleared only that way (w1686)

**Rule.** A claim that an object turns into its end state ("stretches into the core", "is swallowed", "dissolves",
"stays lit as itself", "one smooth animation") is shown by **every frame** of the whole transition (every 2nd at 50 fps
or more), cropped on the object, from the frame before it starts to its stated end state, on one numbered sheet beside
the claim. In each frame the object's own model is on screen, a little thinner or smaller than in the one before, until
that end state; a frame where it is gone or swapped for something else before then is a pop, and the claim is false. A
sheet every 0.2 or 0.5 s, a still, or a clip played at 0.25x is not that proof. When a second opinion says the object
"disappears" or "snaps", only that strip, asked of a fresh critic, clears it: never the author's reading of a coarser
sheet.

**Why.** w1470, the Singularity Lance (PR #1921), the Guardian vanishing mid-swallow. Ben corrected the look of the
same swallow four times: 2026-10-18, "its not pulling in the boss"; 2026-10-19, "the units dont really spagettify when
they get pulled in"; 2026-10-19, "right now shit just kind of explodes upon reaching the black hole"; and 2026-10-21,
after the round-4 clips and a swallow preview: "The problem is the guardian especially doesn't really smoothly transition
to the spaghetti state it just kind of disappears. I want one smoth animation for the model getting stretched and sucked
into the black hole." The w1567 close-up rule above (filed 2026-10-19, after the second correction) was on, and missed it
three ways (read from PR #1921's round-4 Evidence; `tests/fixtures/pr-1921-round4-swallow.md` holds those lines):

- **No claim was seen.** Round 4 wrote "the Guardian stretches in about 4.0-5.6 s", "a slower swallow" and "seen as
  itself as it stretches". None matched the w1567 words (`stretch` needed "into" or "out"), so `pr_evidence.py` asked
  for no close-up; the ones listed were voluntary, and a round-3 clip stood in for round 4's stretch.
- **The proof stepped too coarsely.** The swallow's close-up was `w1470-r4-B-guardian-swallow-every-0.2s-3.4-6.2s.png`:
  1 frame in 12 at 60 fps. The 2026-10-21 preview, by the orchestrator's account, was stepped every 0.5 s (1 in 30) and
  reported that ships "stretch" and "stay lit as themselves". A model that goes in about 0.1 s (6 frames) falls between
  two samples, and each sample alone looks right. (The preview's note sits in the portal's review folder, which this
  sandbox cannot read.)
- **The critic saw it and was overruled.** watch_video's second opinion on the Guardian take said "the Guardian
  disappears at once". The author cleared it as "its glowing hull going to the ghost's lit hull at capture (it then
  stretches in over about 1.6 s)", citing the 0.2 s sheet. The swap at capture is the very frame Ben saw.

**How to apply.**

1. Mark each transition sentence in the note. Find the frame before it starts and its stated end state (gone, in the
   core) in the clip, and crop on the object (the w1567 close-up): `python3 "$FF_SKILLS/evidence-gate/transition_strip.py" <clip> --from <s> --to
   <s> --crop W:H:X:Y --claim <name> --object "<the Guardian>" --out <note folder>`. It writes
   `<name>-strip-<from>-<to>s-every1f.png`, every frame numbered, frames whose change from the one before is over 4x the
   window's median framed in red ("POP?"), and prints the `Close-ups:` entry and the critic's question.
2. Look at every frame yourself: the model present, thinning a little each frame, until the end state. A red-framed
   frame is where to look first, not a verdict (a crackle strike spikes too); an unmarked sheet clears nothing.
3. Put the entry on the `Close-ups:` line and hand the sheet and the question to a fresh critic: "is the model on
   screen in every frame until its end state; name the first frame where it is gone or replaced". A "no" sends the
   transition back to the code, not to a rewording.
4. A second opinion that says "disappears", "vanishes", "at once" or SNAP during a claimed transition is answered with
   that strip of the flagged moment, never with an explanation. `pr_evidence.py` (and `--note`) fails a transition claim
   without an every-frame entry with its seconds, names a coarser sheet, and fails a vanish flag beside a transition
   claim with no strip. The checklist line is [visual.md](../checklists/visual.md) item 5h.
5. On the model staying on screen alone the claim is not proven: the same strip, run with `--track X,Y`, also frames a
   one-frame jump in the object's place (orange, JUMP) and a turn to colours that are not its own (magenta, HUE), and
   the critic is asked both (w1685, Ben, after a clip passed "no vanish, pop, swap or jump": "it suddenly jumps to the
   center of the black hole and then also becomes that purple"; [section](#a-transition-keeps-its-place-and-its-colours-w1816),
   checklist 5i, 5j).

## A transition keeps its place and its colours (w1816)

**Rule.** A transition clip (a swallow, a stretch, a pull, a dissolve) is checked for three faults, each frame by
frame on the object, before a person sees it:

1. **A pop**: the object's own model gone or replaced in one frame (w1686, checklist 5h).
2. **A jump**: the object moving further in one frame than its speed in the frames around it, or creeping and then
   lunging (several times its pace in a few frames), e.g. into the hole's centre.
3. **A colour swap**: the object turning colours that were not its own in its first frames (here purple), instead of
   keeping its hull's colours (a heat glow on them is a choice the person named, not a swap).

`transition_strip.py` measures all three and frames them on the sheet (POP red, JUMP and LUNGE orange, HUE magenta; a
green dot is where it tracked the object). The fresh critic gets all three as questions. A clip that a worker, a critic or the
tool passed while one of these is in it goes back, whatever the note says.

**Why.** Two corrections from Ben of the same kind, both on the black-hole swallow:

- w1470, the Singularity Lance, 2026-10-21. The worker's note said ships "stretch" and "stay lit as themselves". Ben:
  "The problem is the guardian especially doesn't really smoothly transition to the spaghetti state it just kind of
  disappears. I want one smoth animation for the model getting stretched and sucked into the black hole."
- w1685, the same swallow on the map's black holes, 2026-10-22. The worker, a fresh critic and `transition_strip.py`
  (final-factory-agents PR #322) all passed the clip: "no vanish, pop, swap or jump". Ben: "i dont like that it
  suddenly jumps to the center of the black hole and then also becomes that purple. it'd be cool if it more smoothly
  swirled into the black hole and used the objects actual colors with perhaps some heat glow effect"

The tool looked only at how much the crop's pixels changed from one frame to the next, so a ship that moves without
vanishing never stood out against the hole's own swirling disk, and a hull that turns purple over a few frames changes
almost nothing per frame. The critic was asked only "is its own model on screen in every frame", and answered that
question, not the two Ben asked.

What the two w1685 clips show, measured with the defaults below (w1816, 2026-10-22; the half-speed take is
`w1685-final-half.mp4`, the normal one `w1685-final-normal.mp4`):

- **Purple.** The ships' first frames are a navy hull, cyan lights and the disk's orange showing at their edges. From
  f114 (1.90 s) to f246 the tracked ship is 97% at most in purple and magenta (median hue 255-275 degrees) at normal
  speed, and from f144 to f235 at half speed: both marked HUE.
- **The jump.** No frame teleports the ship. It creeps along the rim at about 1 px a frame for some 1.5 s, then its
  strand's tail shoots down into the hole while its head stays at the rim (normal speed f190-f219, 3.17-3.65 s,
  stepped by eye): a dive, not a swirl. The tool marks JUMP and LUNGE inside that drop (normal f211, 3.52 s: 24 px in
  one frame against 1.7 around it; half speed f276, 4.60 s: 3.6 px a frame after 1.1), but on the sheet its green
  dot hops there between ships of the two groups, so those marks are not proof it followed the ship Ben watched.
  On footage like this (a swirling disk, ships that merge and part, strands fading into the black) the motion marks
  point the eye and no more; the critic's question ("does it jump in one frame, or creep and then lunge?") and your
  own look at every frame of the drop are what catch it. The tool's motion rules are proven on synthetic clips
  (`TransitionJumpAndPaletteTest`: a jump marked at its frame, a creep-then-lunge where it speeds up, a smooth
  spiral not marked).
- **Controls.** The same clips before the swallow (normal 1.62-1.82 s, half 1.00-1.48 s) mark nothing; the ships
  creeping along the rim (normal 1.62-2.95 s) mark no jump or lunge. A smooth synthetic spiral marks nothing
  (`TransitionJumpAndPaletteTest`). Before this change the half-speed take also showed 14 false pops: it shows every
  frame twice, so half its steps were 0 and every real step looked 4x the median.

**How to apply.**

- Run the strip on one object, with a point on it in the first frame it is in:
  `uv run transition_strip.py <clip> --from <s> --to <s> --crop W:H:X:Y --track X,Y --claim <name> --object "<name>"`.
  A box `--track X,Y,W,H` follows everything in it (a group of ships) and suits the colour check; for the motion
  checks track one ship, since a group's centre moves when one of its ships fades. Check the green dot stays on the
  object in every frame; a move marked "its size changed over 1.8x too" may be the tracker taking a neighbour (ships
  merging or parting): look at that frame and the one before before you call it either way.
- **What is the object** (`--diff 80`): a pixel that differs by over 80/255 from the median of the frames 8-30 away
  on each side (half a second of clip is read beyond each end for that). Measured on w1685: the disk's own change is
  50-79 at the 99th percentile, the ship's 210-230; at 40 the ship merged with the disk.
- **JUMP** (`--jump 4 --jump-min 0.5`): its centre moves over 4 times its median move of the 6 frames each side in one
  frame, and over half its own size. 4x matches the pop check; a size floor, not a share of the crop, so the crop you
  choose does not decide it (a 4% floor missed w1685's drop in a 480 px crop and caught it in a 220 px one).
- **LUNGE** (`--surge 3`): over 6 frames it moves over 3 times faster than its median pace over the 30 frames before,
  and over half its size: the creep-then-drop above, which takes several frames and so is not a one-frame jump.
- **HUE** (`--hue 0.35`): its palette is every colour class (neutral, or a 10-degree hue bin) with 4% or more of its
  pixels in its first 3 frames, widened a bin each side. A frame with 35% or more of the object outside it is marked;
  one where the object is under 15% of its first size is left to the eye (a speck in the hole is mostly the hole). A
  glow the person asked for is not foreign: `--allow-hues heat` (white, red, orange, yellow) for Ben's "perhaps some
  heat glow effect", or name the hues.
- A half-speed take that shows each frame twice is found by itself (35% or more of its frames copies) and its copies
  leave the pop, jump and lunge medians.
- The marks point the eye; they do not judge. Look at every marked frame and the one before it, and ask the fresh
  critic the printed question, which asks all three: is it on screen every frame, does it move about as far each
  frame as in the frames around it (or creep and then lunge), does it keep its first-frame colours.
- Run a control from the same clip before the effect starts: it marks nothing with the same thresholds, or the
  thresholds or the track are wrong, not the effect.

## New art matches Final Factory's art language (w1066, w1241, w1332)

**Rule.** Before a preview of new art (a model, a material, a glow, a highlight) goes to Ben:

1. **Two solid main colours and one bright, bloomy HDR accent.** That is how the existing
   powered buildings and ships are built. A new model or material gets the same three parts: no
   extra palette, no flat all-over tint, no missing accent.
2. **A highlight is the object's own material.** To mark something in the world (a powered
   building, a stronger enemy, a selected thing) drive its emissive/HDR accent so it blooms, or add
   rim light, the way the existing buildings and ships are lit. Do not add a world-space sprite,
   halo, ring, aura or any UI-like indicator drawn around it, unless the brief asks for an
   indicator.
3. **Side by side with a reference, in one still.** Put the new asset next to an existing one that
   is built the right way (the Railgun, other powered buildings, existing enemy ships), same camera,
   same lighting, bloom on. Look at it yourself: do the main colours, the accent and the glow read
   as the same family?
4. **The PR's evidence names the reference asset compared and shows that still.**

**Why.** Ben corrected the same kind of miss twice on 2026-10-13.

- **w1066, assembler makeover, PR #1683.** The new assemblers had no bright accent. Ben: "final
  factory art is characterized by basically two solid main colors, then an HRD color that is
  bright and bloomy. look at any other powered building, including the railgun which you made. you
  didnt add this to the assemblers here".
- **w1241, super enemies, PR #1678.** The super's look was a gold halo around the ship. Ben: "i
  dont like that the glow effect is more like a world space UI indicator, isntead of making the
  ship itself glow more naturally".

Both passed the worker's own check, because that check asked "is the requested look there?" and
never "does it look like the rest of the game?". Neither worker held the new asset up against an
existing one.

- **w1332, comet catch tail, PR #1816 (2026-10-15).** The first pass held the comet's head in two turning
  "containment rings" and ended the landing with a ring running out. Rule 2 above was already written; the worker read
  it only as a review step, after the effect was built and the clips sent. Ben: "again I don't like the unnatural
  circle effect that looks like UI. The vfx should be part of the game world in its appearance. The actual vfx is cool
  tho". The fix kept the tail and the fizzle and dropped both rings; the impact later got its punch from a flash of
  light and debris streaks, not a ring. That was Ben's second correction of this kind, so it is now a tool check:
  `pr_evidence.py` fails a visual PR that changes effect art (a shader, material or VFX file; icons, sprites, UI,
  holograms and fog excepted) without an `Art language:` line naming the reference it was compared with and saying it
  draws no ring, circle, halo or UI-like overlay, or quoting the person asking for one (fixture
  `tests/fixtures/pr-1816-comet-catch-tail.md`).

**How to apply.** Decide it when you design the effect, before you build it: write down which in-world parts carry it
(light, debris, sparks, dust, heat, the object's own material) and check that none of them is a ring, circle, halo or
outline drawn around the object. Then [the visual checklist](../checklists/visual.md) item 5c (Art language), and the
PR's `Art language:` line. For a glow, change the
emissive colour or intensity on the object's own material (a property block or a material
instance), not a new child sprite or mesh that sits around it. Name the reference asset and
attach the side-by-side still in the PR's `## Evidence` (the `Intended look` line or the
`Shots:` line). If you think the brief really wants an indicator, quote where it says so.
New hero art (a model, an end-game or siege weapon's VFX) also has to be creative, detailed and different from the
existing weapons' effects: [hero art is creative and detailed](visual-fixes-are-verified-by-looking.md#hero-art-is-creative-detailed-and-different-w1470-w1466) (w1470, w1466).

### A glow's colour on screen is measured, not read off the HDR value (w1066)

**Rule.** Before you report a glow's colour ("redder", "more like the Guardian's seams"), measure
it where the player sees it: crop the glow in a built-player still and average the lit pixels
(red, green, blue and green over red). Compare that number with the reference and with the last
round. The HDR value you typed is not the colour on screen.

**Why.** On thin, bright emissive lines the hue comes from intensity, not from the HDR ratio: past
a point the red channel clips through bloom and the tonemapper, and the small green share decides
the hue. w1066 measured it in one scene (green over red of the lit pixels): HDR red 4.6 read 0.58,
3.0 read 0.62, 2.0 read 0.50, 1.3 read 0.36. Round 4's (4.4, 0.55, 0.38) was "pink" on paper and
measured warm orange (239, 173, 102) in the built player; three later rounds changed the HDR ratio
and the screen colour hardly moved. Ben said "not red enough" again and again ("the lines arent red
enough, push it more towards what the guardian looks like with its molten effect actually").

**How to apply.** Keep green out of a red glow's HDR colour (any green share reads orange, blue reads pink), and set
the intensity by whether it glows (next section), not by the hue: a lower intensity is redder but stops glowing. Put
the measured mean colour of the lit pixels, before and after, in the report and the PR's evidence.

### A glow is measured against a glowing reference in the same frame (w1323)

**Rule.** Before a glow change goes to the requester, put the thing and a reference glowing structure (a powered
mass driver) in the same built-player frame at normal zoom and measure both with the game repo's
`scripts/feel/glow_compare.py`: the share of each crop's hot pixels in the glow's hue (luma 200+, 45 over their
surround) and their contrast, with the crops side by side at 1:1. The glow reads like the reference's when the share
and contrast are comparable. An impression from stills is not this check.

**Why.** w1323 sent Ben two rounds of red glow lines on the new assemblers that a look at the stills said were there.
He saw none: "you just didn't add any red glow lines. I don't know why you aren't understanding what I'm asking.
Almost all the structures in final factory have these glowy lines". Measured afterwards, the lines had 0.2-0.3 % hot
red against the mass driver's 3-5 % cyan: faces 0.12-0.33 units wide (1-2 px at normal zoom), on the tier paint, at
HDR 1.9-2.2, peaking at the lit body's own brightness (luma about 117 against 235), so they read as red paint. The
w1066 advice to lower the intensity for a redder hue had set them there.

**How to apply.** Copy the method the game's glowing structures use, measured from their meshes: glow inserts 0.5-0.9
units wide seen from above, set against steel or black, at HDR 5-8 and up (mass driver `_EmissionAG` (0, 8, 3.7)), so
the core goes white-hot and the bloom carries the colour; the same white core with a coloured halo is how a red glow
reads too. Under the game's grade a pure red cannot get brighter than about 2.2 without whitening at the core, and
green in the HDR colour turns it orange. Bigger models (the 3x3 tiers) bloom more from the same lines: tune each to the
reference's share, and look for a haze over the body (w1323: 6 hazed the 3x3 bodies, 4 stopped glowing, 5 matched). A
red glow washes a green body to grey (red and green cancel); measure the body colour under the glow too. Take the
stills in a run without `-ffFeelFrames` capture: with it on, the player's screenshot came back with a flipped copy of
the frame drawn into it.

## Hero art is creative, detailed and different (w1470, w1466)

**Rule.** Before a new **model** or a **hero VFX** (an end-game or siege weapon's projectile and impact, a boss, a
signature ship or building) goes to Ben:

1. **2 or 3 clearly different concepts come first, not one.** Different silhouettes or ideas, not three colourings of
   one. Say in a line what each is; Ben picks or redirects.
2. **A literal real-world object is reinterpreted for space and sci-fi.** If the idea is a bow, a disc, a lance, a
   cannon or a shield, build what it would be as a space weapon (an energy-loaded frame, a field, a tether, a rail of
   light): keep the idea, not the object's shape. Test: would a player who did not read the name see "a bow" or "a
   disc" at once? Then it is too literal.
3. **The model's detail is compared with the game's best models of the same class, side by side in one still.** Same
   camera, lighting and bloom, the new ship or building next to the best existing ones of its class (the most
   detailed battleships or siege ships; the Railgun and other detailed powered buildings), named in the evidence.
   Judge panel lines, greebles, mass, silhouette breaks and emissive accents. A model that reads as a flat primitive
   set beside them is not shown.
4. **A new weapon's projectile and impact are compared with the existing weapons' and read clearly different.** Put
   them next to the Railgun's, the Plasma Bolt's and the others' at the same zoom and say what differs in shape,
   colour, motion and duration. **Any reuse of another weapon's effect (its orb, flash, shockwave, spark burst) is
   named as reuse** and justified or replaced; unnamed reuse is a miss.
5. **The gate's verdict says what makes the piece distinctive**, in a sentence a player could repeat ("the Lance is a
   tether of purple light that pulls the target in; the impact folds the hull inward"), not only "passes the
   art-language check". If you cannot write it, the piece is generic: go back to step 1.

This stacks on the art-language rule above: that asks "does it belong to the game"; this asks "is it good enough for
its role".

**Why.** Ben corrected the same kind of miss twice on 2026-10-18, on art the worker had passed and the orchestrator had
let through.

- **w1470, Singularity Lance (PR #1921).** A flat black disc over a purple disc, with the Plasma Bolt orb reused as the
  projectile. Ben: "I don't like that it's just like a black disc sitting on top of the purple accretion disc ... this
  is the end game weapon that needs to look really cool ... be creative with this."
- **w1466, Urso Ballista siege ship (PR #1929).** A ship built as a bow and arrow, with an impact that looked like the
  others. Ben: "i dont like that its so explicitly like a bow and arrow. we are in space, so you can use this concept
  but be more creative and futuristic, and the model itself is not detailed enough. we need high quality models" and
  "can we get more creative on the impact effect? it looks samey with all the other effects, especially the railgun
  effeect".
- **w1475, Station Shield Generator effect (PR #1924), after the rule above was merged (PR #247).** Too heavy and too far
  from the ship. Ben: "i dont like the shield effect so far: make it more subtle and tighter to the ship itself, with
  more translucence, ethereal, sci fi, liquidy, effect. be creative and be more high quality (but performant)". The
  third correction of one kind in a day, so the rule became a tool check (below).

All three passed because the checks asked "is the requested thing there, in the game's colours?" and never "is it the best
idea for it, as detailed as our best, and different from what we already have?". One take was built and polished;
nothing forced a second concept, a reinterpretation, a detail comparison, or a comparison of the impact with the other
weapons'. Two corrections of one kind in a day, so it is now [checklist item 5e](../checklists/visual.md).

**How to apply.** At design time, before building: write the 2 or 3 concepts (one line each: the literal object it
starts from and what it becomes in space) and, for a weapon, list the existing weapons' effects you must differ from.
Show Ben the concepts (a still of each, or a quick block-out) and build the one he picks, or the strongest if he said to
decide. Before the preview: the one detail still against the named reference models, the projectile and impact next to
the Railgun and Plasma Bolt, the reuse list and the distinct-because sentence. The PR's `## Evidence` carries a `Hero
art:` line naming the concepts offered, the detail reference models, the weapons compared and the distinct-because
sentence; a hero asset without them is not shown and not merged.

**Publish the concepts before any build-quality clip (w1497).** The 2 or 3 concept stills go to the person first
(`publish_review`, stills of each concept or a quick block-out) and the build starts after the pick. A polished
built-player clip of one unreviewed take is the miss: the person then reacts to the clip, not to the idea.

**After the pick, offer a Live view session (w1498).** Ben, w1498: "why dont we test out the live editor for some of this
new art and vfx?" and "keep in mind the knobs arent as important as me just being able to iterate conversatoinally with
the agent to improve the art model or vfx". Once he has picked a concept, offer him a Live view session on it in its real
scene with the game's lighting, and in the session make whatever change he describes (shader code, material, VFX Graph,
mesh or model, a new layer), saying roughly how long each takes (a shader edit shows in seconds, a C# change takes
minutes), with preset knobs as optional extras. What updates without a reload is in the game repo's
`Documentation/Live-View-Knobs.md`; the how-to and the measured round trips are in the project-memory page
[live-view-asset-iteration](../../project-memory/memories/live-view-asset-iteration.md). The final values then go through
the normal PR flow with the `Hero art:` line and a smooth built-game clip, and the Live view and the editor are stopped.

**The tool check (w1497).** `pr_evidence.py` fails a game-repo PR that adds a model or effect art without a filled
`Hero art:` line ([merge checklist](../checklists/merge.md) has the format). What counts is decided from the PR's
changed files with their status (`gh pr view --json files`: `changeType`, additions, deletions): a model file
(fbx, obj, blend, glb, gltf, dae) that is added; effect art (the `EFFECT_ART` paths: VFX or Effects folders, `.vfx`,
`.shader`, `.shadergraph`, `.mat`, Particle) that is added or rewritten by 40 or more changed lines. Not counted:
third-party packs (`ExternalAssets`, `GabrielAguiarProductions`, `SineVFX`, `Vefects` and the other asset-pack
folders), scripts, tests, editor code, UI, icons, sprites, textures, holograms, fog and outlines, an edited model (a
re-export) and a small material tweak. The 40-line threshold and the exclusions are guesses, calibrated on the 300 game
PRs merged since 2026-10-01: 8 trigger (the comet tail, the circuit wire, the map arrow, the Urso Cannon, the
Assemblers and similar), and the three corrected PRs (#1921, #1929, #1924) all do. The line must have five parts, each
filled and not a placeholder: `concepts:` (two or more still files and who picked which), `detail:` (what it was
compared with, one still), `differs:` (from the existing weapons' and effects', with "no reuse" or what it reuses),
`distinct:` and `cost:` (a measured number with a unit, not "expected"). `Hero art: n/a (<reason>)` is allowed with a
reason naming a bug fix, tweak, re-tint, icon, re-export or third-party import, and it shows in the verdict as "HERO ART
SKIPPED"; for an added model or effect file only a rename, move, re-export or third-party import is accepted.
A script cannot tell whether the concepts were different or the detail is enough: the reviewer reads the stills against
[checklist 5f](../checklists/visual.md).

## Recreated art is graded on the game's screen and by the art language, not by a file (w2895)

**Rule.** Art that rebuilds or replaces something the game already shows (FFU's rebuild of FF1 content, a stand-in
for a pack asset) is graded, by the worker and by its fresh critic:

1. **Against a capture of the reference as the player sees it in the built game**: its lighting, bloom, camera and
   placement, at gameplay zoom. Never only against its texture or model file, or the pack it came from. With no
   capture, the critic says so and grades nothing as "close"; the worker takes one before the look goes to Ben. A
   thing the built game never shows is no reference and no row.
2. **By the art language first** (two solid main colours plus one bright, bloomy HDR accent, beside the game's own
   structures in one still), and by closeness to the reference second. A measured near-match (mean RGB, luma) is not
   a look.
3. **When the same flaw comes back round after round, stop polishing.** Bring Ben 2 or 3 clearly different takes that
   use the reference as inspiration, each beside the in-game capture, as for hero art's concepts above.

**Why.** Ben turned down two w2895 pieces a fresh critic had passed, both on 2026-11-03.

- **R.M2, the mining-station canister and docking hub (ffu #141).** The worker and the critic graded them against the
  asset pack; FF1 never placed either model. Ben: "what even is this? i dont recognize this as any content we use ...
  for the structures, they need to match my art style. and only bring over assets actually used in the game".
- **R.T5, the Ancient Portal's nebula (ffu #177).** 15 critic rounds matched FF1's texture file by mean colour and
  luma; nobody captured how FF1 draws the portal. Round 15 said ACCEPT-WITH-NITS, still naming the core's colour.
  Ben: "it doenst look right, maybe just make a new one with this as an inspiration. it can be darker, more space,
  less nebula if thats easier".

**How to apply.** [Checklist 5o](../checklists/visual.md) holds the critic's brief. FFU's art PRs (an `art/` folder)
carry `Reference capture:` and `Art language:` in `## Evidence`; `pr_evidence.py` fails one without them, where it
used to pass it as "no game code or assets changed" (fixtures `tests/fixtures/ffu-141-*` and `ffu-177-*`).

## New models are checked at scale, in the game, beside their neighbours (w2204)

**Rule.** Whenever you add or replace a 3D model that is drawn in the game world (an item, a structure, a ship, a
projectile, a pickup), take a still of it **in a built player, at gameplay zoom, beside the existing objects it sits
among**, and compare its size with theirs before the PR:

- an **item**: on a connector and in an inserter hand, next to ordinary items (an Iron Plate, a Circuit), and in a
  bot's cargo where the game draws one;
- a **structure**: beside the structures of its footprint and tier (a 3x3 building beside an Assembler);
- a **ship**: beside the ships of its class in the same fleet;
- a **projectile or pickup**: beside the weapon or the ship that fires or drops it, and an existing one of its kind.

The still names what is beside the model and gives a verdict: its size matches theirs, or the ratio you measured and
why it is meant to be so. A still of the model on its own, a prefab preview, the Scene view or a model viewer does not
count: nothing in them says how big the model looks next to what a player already knows.

The PR's `## Evidence` carries the line:

```
Scale: shots/repair-pack-on-connector.png, shots/repair-pack-inserter-hand.png: the Repair Pack beside Iron Plates and
Circuits on the same connector and in the same inserter hand, at gameplay zoom in the built player; its size matches
theirs (0.9x an Iron Plate's width)
```

or `Scale: n/a (<why: a re-tint, a material or texture only, size unchanged, not drawn in the world>)`, which shows in
the verdict for the reviewer.

**Why.** w1157's Repair Packs (#1596, merged 2026-10-13) added the Repair Pack item with a new mesh
(`Assets/Art/Content/RepairPack/RepairPack.asset`) and its connector prefab
(`Assets/Resources/ConnectorEntities/RepairPackConnectorItem.prefab`). Nobody looked at it beside the items it travels
with. Ben, 2026-10-25 (w2204): "the repair pack connector item is comically large. make sure you test these visually
when you add new models to the game in the future". The fix is w2203. The Hero art check (w1497) did not see #1596:
it counts model files (fbx, blend ...), and this mesh was a Unity `.asset`.

**How to apply.**

1. Before the PR, launch the built player from the slot pool (`ff-agents:editor-ops`), put the model where a player
   meets it among its neighbours (for an item: a connector carrying it between ordinary items, an inserter picking it
   up), and take the still at the game's normal camera zoom, not zoomed in on the model.
2. Look at the still yourself and say what it shows: the neighbours by name and the size verdict. If it looks out of
   scale, fix the mesh or the prefab's scale and take the still again.
3. Put the `Scale:` line in the Evidence ([checklist 5k](../checklists/visual.md), merge.md). `pr_evidence.py` fails a PR whose diff
   adds or changes a model file (fbx, obj, blend, glb, gltf, dae) or a mesh `.asset` under `Assets/Art/{Content,Models,
   ItemArt}/`, or adds a world prefab under `Assets/Resources/{ConnectorEntities,ItemEntities}/` or
   `Assets/Prefabs/EffectsEntities/Projectiles/`, without a filled line; for an item it also needs "connector" and
   "inserter" in it. Icons, sprites, UI, effects and VFX folders, textures and third-party packs do not trigger it.
4. A review note about a model gets the critic's question "Is it in scale with its neighbours?"
   (`pr_evidence.py --note N --questions Q`); the ui-critic asks it of any still that shows world art.

**What the tool cannot see.** An edited prefab is not counted (one map-icon PR, #1987, edited 70 of them; a file list
cannot tell a scale edit from those), so a scale change made only in a prefab's transform is yours to check by this
rule without the tool's prompt. Measured on the game repo's 600 pull requests merged 2026-10-01..25: the check fires on
9, eight of them new models and one a re-tint (#2309) that takes `Scale: n/a`.

## Review media goes inline, never as a bare path (w1384)

**Rule.** When a person has to look at a still, preview image, screenshot, visual comparison, or clip (a look to OK, a
before/after, A vs B, quality/format/UI options, a preview video):

- **Always publish with `publish_review`, NEVER `publish_attachment` (w100450).** Publish preview images, screenshots,
  and visual comparisons with `publish_review` (under `/srv/fff/review/<topic>/<file>.png`), never with
  `publish_attachment` (`att_` downloadable links). Reserve `publish_attachment` for non-visual downloads (logs, saves,
  CSVs, zips) that a person needs to download rather than view inline.
- **Paired frames for visual comparisons (w100450).** For before/after, A vs B, or quality/format/UI option comparisons,
  publish matching paired frames (same camera/view/crop) via `publish_review` with clear filenames and labels so the
  orchestrator can embed them inline (`![caption](/srv/fff/review/...)`) and attach them as scrollable `stills`
  (`{path, look_at, sides}`) in decision cards.
- **Inline markdown per file.** Each file goes into the message the person reads as its own `![name](<absolute path>)`
  line. FF Factory's page shows a PNG, JPG, GIF or WebP inline and an MP4, WebM or MOV as a player (`/api/image`; review
  files are under the review folder, `/srv/fff/review/<topic>/` on the portal). That holds for a worker's report, an
  orchestrator's relay, a `[needs you]` answer, a PR description the person reads in chat, and a dispatcher question.
- **A folder is its files.** `/srv/fff/review/w1182-fog-look-v4/` is one `![..](<..>)` line per clip and still in it,
  newest version first, never the `.preview/` encodes beside them.
- **A bare name is a path.** `clip.mp4` or `![clip](<clip.mp4>)` is its absolute path under the review folder.
- **A wildcard is its matches**, each its own line.
- **Never a path in backticks or plain text as the way to see it.** A path may appear as well (to find the file), but
  only beside the inline line.

**Why** (w1384, w100443 / w100450).
- Ben, 2026-10-13 (w1058 and w1061, preview 2): "you have to inline preview videos in this chat for me to verify them".
  Ben, 2026-10-15, after his orchestrator relayed a `[needs you]` question for w1182 whose only pointer was
  `/srv/fff/review/w1182-fog-look-v4/`: "I need to see the preview video for the fog. Stop giving me paths to videos and
  inline the videos like you should be doing and I've reminded you as such like 100 times".
  The same miss happened twice in one day, two ways:
  - w1182: the dispatcher's question named only the folder. w1378's `[needs you]` builder passed the folder through as
    code, and the orchestrator relayed it.
  - w1241: the digest built its files from a kept report that FF Factory clips in the middle. `glow_800_closeup.jpg`
    became `glow_800_closeup.jp`.
  The rule had been in the orchestrator's brief all along, and it did not hold. So FF Factory now resolves review paths
  on its disk (`server/reviewMedia.ts`): folders become files, bare names become absolute paths, cut-off names become
  their folder's files. It also puts inline what a person's orchestrator names bare (ff-factory PR for w1384,
  docs/orchestrators.md "Review media inline"). That is a backstop: write it inline yourself.
- lothsahn, 2026-12-31 (`w100443`, 1440p HDR format comparison, `Rg11b10Ufloat` vs `Rgba16Float`): the worker published
  6 comparison PNGs via `publish_attachment` (`att_` download chips) instead of `publish_review`, so lothsahn got
  downloadable links instead of inline images.
  - lothsahn (2026-12-31, `w100443`): "Can you represent these as inline images instead of downloadable images?"
  - lothsahn (2026-12-31): "Please make sure that in the future for preview images (especially comparisons) they're built inline and with comparisons I can scroll between and not downloadable links"

**How to apply.**

- Writing a report: publish every preview image, screenshot, visual comparison, or clip with `publish_review` (never
  `publish_attachment`; keep `publish_attachment` for non-visual downloads like logs, saves, CSVs, and zips). Its answer
  gives the `/srv/fff/review/<topic>/<file>` paths. Put each file in as `![what it shows](<path>)`, not the folder.
- Visual comparisons (before/after, A vs B, quality/format/UI options): capture matching paired frames (same
  camera/view/crop) and publish them via `publish_review` with clear filenames and labels so the orchestrator can embed
  them inline (`![caption](/srv/fff/review/...)`) and attach them as scrollable `stills` (`{path, look_at, sides}`) in
  decision cards.
- Relaying (an orchestrator, the dispatcher): copy each `![..](<..>)` line from what you relay, and attach comparison
  pairs as scrollable `stills` (`{path, look_at, sides}`) in decision cards. If you were given a folder or a bare name,
  turn it into the file lines before you send. FF Factory's `[needs you]` already lists them that way.
- Before you send, run the check in [done.md](../checklists/done.md) item "Review media inline": any preview/comparison
  image sent as `publish_attachment` (`att_`), or any review path, folder, wildcard or `.mp4`/`.png`/`.jpg` name in the
  message that is not inside `![..](<..>)`, is a miss.

## A clip with a system dialog over the game is void (w1742)

Before a clip or still is published, open a frame of each (its first, a middle and its last frame, or the contact
sheet) and look for anything that is not the game. A Windows Firewall "allow access" prompt, UAC, a crash or a "not
responding" box drawn over the game voids the capture: re-take it once the dialog is gone. A firewall prompt over a
slot player also goes in the report with `player_slots.py firewall`'s output
([the listener rule](clean-up-after-yourself.md#a-listener-binds-127001-or-runs-from-a-stable-path-never-from-tmpdir-w1742)).
On 2026-10-22 an "allow finalfactory.exe" prompt for BEAST's slot2-0 covered all 12 of w1722's review clips, and they
were published that way.

## A before-and-after of a view that moves with game time is shot at one heartbeat (w2469)

**Rule.** Two legs compared still for still (HEAD against a revert, a flag on against off) are shot at the same game
heartbeat, not at a wall time after launch, whenever the view changes with game time: fog that drifts, ships and
belts that move, a day cycle. Read the heartbeat from any `ffauto:` command's answer (its `heartbeat` field), wait in
each leg until it reaches a set number, then shoot; write the heartbeat beside each still. Set the noise floor the
same way: the same build in two legs, at the same heartbeats.

**Why.** On 2026-10-28 w2469 compared the fog shader's default path with `-ffFogFullPath` in the west view of a save.
The legs started their shot list once a launch poll answered, and that poll hung to its 6-minute watchdog on some
launches and not on others, so the two legs were shot minutes of game time apart: the dark fog had drifted over one
and off the other, a mean absolute difference of 46.7 (0-255) that looked like a regression. Every leg whose poll
answered early gave one sequence and every leg that waited gave the other, whatever its fog path. At the same
heartbeats (6400, 6560, 6720) the two paths differed by 0.35 to 2.12, inside a 0.82 to 2.36 floor: no regression.

**How.** A `waithb <n>` step in the shot list that polls a harmless verb (`ffauto:camera.distance`) until its answer's
heartbeat reaches n; the same list in both legs. Two players launched from one player folder also share its autosave
file and one falls behind on a sharing violation: launch the two legs from two folders.

## A resize brings candidate sizes side by side, not one new size (w3243, w2195, w3316)

**Rule.** When the request is "too big", "too small" or any size or spacing change, the stills for the person show 2 or 3
candidate sizes side by side in one image: for example the current size, a middle size and the other bound. One image per
zoom or resolution the complaint names, from a built game, each candidate labelled with its measured size (px, or a
multiple of the structure it marks). Where a visible reference exists (a neighbouring structure's top, an icon, a sibling
panel), match it and say what you matched; never guess a multiplier.

**Why.** w3243 (violet circuit marks), Ben, 2026-11-06: "the pink circuit overlay is too big when zoomed out, it crowds out
stuff". The worker brought one new size, a 4 px floor. Ben: "It's too small now". The next try was one 5 px size (shown
beside master and the 4 px try, but all three were the same kind of change, a pad size). Ben: "Still too small; make the
lines thicker but keep the pads off the structures." Three rounds, each ending in a bound Ben had to find by rejecting.
The right answer was in another dimension (line thickness, pad placement) that no single-size try could show. w2195
(Shield Generator): a size was guessed as a multiplier; Ben: "i want the spire thing to start at the level of the cargo
hold tops there", a visible reference the worker could have matched.

**How to apply.**
- A complaint that names a direction ("too big") has a bound on each side: master's size is one, the over-correction
  is the other. Show both and a middle, so one reply picks.
- If the mark has several parts (pad, line, glow), vary the part the person named and also offer one candidate that
  varies another part, so a "not that part" answer costs no round.
- Take every zoom or resolution the person named (zoomed out, mid, close; 1920x1080, Deck), side by side in one still
  each; a candidate good at one zoom and bad at another is the usual cause of the next round.
- Label each candidate with the measured size from the build, not the number you set; a floor or clamp can change it.
- The ask card for the person previews that one still per zoom, not separate stills they must compare in their head.
- The `ui-critic` flags a size-change pack that shows a single candidate (its item 7d). That is a role instruction, not a
  script: no tool counts candidates in a still, so the checklist line and the critic are the whole check.

## FFU matches FF1 only when a worker has played both (w7584, w7588, w7589)

**Rule.** FFU work that a player sees or does (a model, a look, an effect, a control, a cursor, an arrival, a screen)
counts as done only when a worker has played the real FFU player build beside FF1: on Windows, in a new single-player
game started the way a player starts it (the title screen, New Game, flying their own ship), and the same moment in
FF1. A code read, a feature list, a gap table, a headless still, an agent-API playtest or a still taken as a watcher
with no ship does not count. Anything FFU draws that FF1 also has takes its look from FF1's own assets (its exported
models, its textures, a faithful port of its shader, its raw sound files); a tinted sprite, a box or a procedural shape
is a stand-in, a gap, never a match. The proof is an FFU still beside an FF1 still of the same thing at the same zoom
(close up, play distance, map view where it shows there) from those two played games, graded by a fresh critic asked
to name every difference. An FFU gap audit lists as gaps every drawn kind not on FF1's art and every difference the
played side-by-side shows.

**Why.** lothsahn's corrections on 2026-12-02, playing FFU single player himself:

- w7584: "The asteroids look like blobs.  You were supposed to use the models from FF1". FFU drew every asteroid as a
  round sprite tinted by its ore (`crates/ffu-client/src/terrain_view.rs`), and its unit test was named
  `an_asteroid_is_tinted_by_its_ore_as_ff1s_prefabs_are`: it checked a tint and called that FF1's look.
- w7588: "and the stars look bad.  Can you make the main sequence stars look the same as FF1?  Not sure what the
  difference is but they're not great". FFU's star shader was written to follow FF1's `Star.shader`, but nobody had
  put the two on screen side by side.
- Later the same night (relayed by his orchestrator into w7589): the ship drew on a white background, there was no
  white-hole arrival, the Luminae Obelisk was ugly, right-click did not mine, and the cursor was a red box. lothsahn:
  "These are *really* basic things.  How did they all get missed?"

Each was visible in the first minutes of a new game. They were missed because nobody had played that game. w7511 (the
FFU vs FF1 single-player gap audit, 2026-12-01) compared the two from code, docs and the plan, and listed "Lights, 16
building models, 7 enemy models" as the art gap: it counted only what FFU's `ff1_name` and `ff1_unit` tables map.
Asteroids, stars, planets and comets are terrain objects outside both tables, so the audit never saw them, and w7528
(M7.37, the models leg it filed) exported only buildings and units. FFU's own checks drive the sim through the agent
API and take offscreen stills from a free camera: they never fly the player's ship, use the mouse or see the cursor.
The precedent was already there for sound (lothsahn, 2026-11-03: "You should just use the raw sound files from FF1
for FFU", [lesson](research-the-decision-not-the-topic.md)), but no rule said the same for what FFU draws, and
checklist 5o fired only on files under `art/`, not on the client code that picked the asteroid's tint.

**How to apply.**

- Before you draw a thing in FFU, find how FF1 draws it (its prefab, mesh, material, shader, textures, and how it picks
  a variant) and export or port that (`art/ff1/README.md`, FinalFactory's `FFUOracle.FFUArtExporter`); an asset-pack
  file follows ffu's `docs/pack-licences.md`. If FF1's art cannot come over yet, call it a stand-in in the PR and the
  ledger and keep the gap listed; never name a stand-in's test after FF1's look.
- Before done, play: the FFU player build on a Windows machine whose screen is unlocked (`timed_place`, or hand the
  leg up saying it draws a window), New Game from the title screen, your own ship, mouse and keys, to the thing you
  changed; then the same in FF1. Take the FFU-beside-FF1 stills there, at the same zoom and moment, and give a fresh
  critic the pair and the person's words. The PR names the build and machine you played on, and its
  `Reference capture:` names the FF1 still (`pr_evidence.py` asks for it on `art/`, the render code and the client
  files that pick a kind's look).
- A gap audit of FFU against FF1 plays both games side by side over the first hour of a new single-player game and
  lists every difference it sees, labelled measured. It also runs ffu's `cargo test -p ffu-client ff1_art --
  --nocapture`, which prints each building, unit and terrain kind drawn without FF1's art and fails when a new one
  appears without a line naming its request.
