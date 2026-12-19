#!/usr/bin/env python3
"""ui_layout: does a UI change leave the rest of the screen as it was? (w733)

Compares two layout censuses (layout-census.md: every visible UI element with its screen rect, colour,
alpha, sprite and drawing order) taken before and after a change, same save, size and open screens:

    ui_layout.py check --before before.json --after after.json [--closed closed.json] [--clusters hud-clusters.json]
                       [--ref InventoryPanel] [--shot after.png --ref-shot before.png] [--block-depth 2]

  Overlaps   always-on HUD blocks (an element's ancestor --block-depth levels under its canvas, 2: GamePanels/X)
             whose visible parts overlap. A pair in `after` that is not in `before` is a new overlap: FAIL. A pair that
             was there before and is still there, between blocks the change moved, is kept: FAIL too. Elements of a
             panel the player opens on purpose and can close (hud-clusters.json `openedPanels`: Blueprints, Inventory,
             the slide-outs, the Station panel, the hub) are not HUD: they may cover it (w742, Ben).
  Window     every open window (hud-clusters.json `openedPanels`: the Player Inventory, a Cargo Hold or Station Core or
  overlaps   Station Grid panel, the Station controls strip, a slide-out) against the other windows and against the HUD
             blocks, each pair named with both elements and the overlap rect. An overlap is allowed only when
             hud-clusters.json `windowOverlaps` lists it with the requester's words (or the dock hosts the window as its
             tab); every other one is NOT ALLOWED. A pair in `after` that is not in `before` is new and one left between
             windows the change moved is kept: FAIL (w981: the Station strip stood 11 px over the Player Inventory in the
             Deck's classic layout and `overlaps` counted 0, because a window is not an always-on HUD block).
  Opened     what an opened panel over the HUD must still do: draw on top of what it covers, take the clicks over
  panels     every raycast target it covers, stay inside the screen, and (with --closed, a census taken after closing
             it) leave the covered HUD exactly where it was. Any failure: FAIL, unless the before census (and
             --closed-before) fails the same way: standing, listed and not counted.
  Alignment  every cluster (an anchor and its members, by object name) measured edge by edge against
             its anchor; a change over --tolerance px (2) between before and after: FAIL.
  Style      every panel (an Image over 2 % of the screen) that is new or changed colour, alpha or
             sprite, and every panel under a --touched fragment, against the reference panel (--ref, a
             path fragment, from --ref-census or the before census): a delta E over 10 (the most common colour, sampled from
             --shot/--ref-shot inside each panel's rect when given, which is what a player sees), an
             alpha off by more than 0.2 on the same art, or different art without screenshots: FAIL.
             Clones that share a path pair by sibling index, then pooled list rows by their name text, then by
             place in their window; a list row the before did not show is not measured (w4412).

  Covered    every text of an opened screen whose DRAWN glyph bounds (the census `textRect`, which can reach past the
  text      text's RectTransform when it wraps or overflows) lie under an opaque element drawn above it (w727: the
             Technology tab's "Excess Research" label ran half under the hub's tab bar and `Opened panels` said 0, because
             the census held only RectTransform boxes). A text covered after and not before: FAIL; one covered in both is
             listed as standing. Texts clipped by a mask are skipped (the census has no mask rect for the glyphs).

  Moved      every element that moved or resized more than --move-px px (4), grouped into the largest object that
             moved as one, and every object that is gone (w826: #1282 moved the Station Info box to the top left and
             w722/#1282 put the objectives card under the Station strip; Ben: "i didnt tell you to move that"). Listed,
             not judged: the pull request marks each one asked (quoting the requester) or not asked, and pr_evidence.py
             fails it while one is unmarked.

  Pinned     every place Ben fixed himself (hud-pins.json: Station Info over the abilities, the building hover card over
             the minimap, the Player Inventory off the left edge), checked in the after census whatever the before one
             showed, so an earlier PR's move never becomes the new normal (w894). A broken pin: FAIL. A pin with a
             'when' applies only where it holds (a feature toggle on or off from the census's "features", a layout, an
             element shown or not): the inventory rail's own places with inventory-rail on (w2651).

It prints the `Overlaps:`, `Window overlaps:`, `Opened panels:`, `Covered text:`, `Alignment:`, `Style:`, `Pinned:` and `Moved:` lines the
pull request carries (pr_evidence.py reads them) and exits 1 when any of the first six fails, 2 on bad input.

    ui_layout.py pins <census.json> [<census.json> ...]   the `Pinned:` line over every census (w894): take them at
                                               1920x1080, 1280x800 undocked and 1280x800 docked, a station selected

    ui_layout.py moves --pair before-1920.json after-1920.json --pair before-1280.json after-1280.json [--move-px 4]
                                               the `Moved:` line and its list over both standard sizes (w826)

    ui_layout.py options --option A master-1280.json a-1280.json [--option A master-1920.json a-1920.json]
                         --option B master-1280.json b-1280.json ... --named <path fragment> [--named ...]
                                               the `Options:` line (w1429): every option or mock still of a round, each
                                               against master's census on the same screen, BEFORE the person sees it. A
                                               moved, resized or gone object that is not under a --named fragment (the
                                               elements the person's words name), or a broken pin (hud-pins.json) whose
                                               element is not named, puts that option OUT: drop it, never offer it. Exits 1
                                               while one is OUT (w1386: options A/B/C each moved the station controls
                                               after Ben said to keep them where they were).

    ui_layout.py covered-text <census.json>    the texts of opened screens drawn under an opaque element (w727); exits 1 on one

    ui_layout.py shape <census.json> [...] [--repo <game repo>]
                                               the `Shape:` line (w1396): one census judged on its own, the way a player
                                               looks at it. STRETCHED: an Image drawn 2x or more off its sprite's own aspect
                                               (Simple or Filled, not preserveAspect, no 9-slice border; the w1386 On/Off
                                               switch, sprite 225x150, drawn 485x23 in the Deck dock). MOSTLY EMPTY: a window
                                               or dialog under 40 % covered by its content with one empty rectangle of 35 % or
                                               more of it (the w1386 Light Structure panel at 1920x1080: 30 % and 37 %).
                                               WALL OF TEXT: a text of 8 or more lines in a box under 40 % of the screen wide
                                               (w1296's "Content removed" dialog). --repo reads sprite sizes from the game's
                                               PNGs for a census without `spriteSize`. Exits 1 on any finding.

    ui_layout.py overlaps <census.json>        the overlapping HUD block pairs of one census, then every window overlap
                                               (allowed ones with their quote, the rest NOT ALLOWED); exits 1 on one of those
    ui_layout.py clusters <census.json|tour.log> [--clusters ...]   cluster edges of one census or a
                                               Deck-tour log's `rect:` lines (built players)

hud-pins.json and hud-clusters.json come from the game checkout (scripts/nightly/ui_layout/, w2998), not from this plugin:
$FF_HUD_DATA (a folder), else $FF_GAME_REPO, else the nearest folder above the working directory that holds them;
--pins and --clusters name a file instead. The copies in tests/fixtures/ are test fixtures only.

Standard library only; Pillow for --shot sampling.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import re
import sys
from pathlib import Path

HUD_DATA_DIR = Path("scripts") / "nightly" / "ui_layout"


def hud_data(name: str) -> Path:
    """hud-pins.json and hud-clusters.json live in the game repo at scripts/nightly/ui_layout/ (w2998), one home for the
    nightly HUD lane and this tool. First hit wins: $FF_HUD_DATA (a folder holding both files), $FF_GAME_REPO (a game
    checkout), then the nearest folder at or above the working directory that holds the file."""
    folders = []
    if os.environ.get("FF_HUD_DATA"):
        folders.append(Path(os.environ["FF_HUD_DATA"]))
    if os.environ.get("FF_GAME_REPO"):
        folders.append(Path(os.environ["FF_GAME_REPO"]) / HUD_DATA_DIR)
    cwd = Path.cwd().resolve()
    folders.extend(d / HUD_DATA_DIR for d in (cwd, *cwd.parents))
    for folder in folders:
        if (folder / name).is_file():
            return folder / name
    raise SystemExit("hud-pins.json (or the clusters file) lives in the game repo at scripts/nightly/ui_layout/ (w2998): "
                     "run inside a FinalFactory checkout, set FF_GAME_REPO, or pass --pins/--clusters")


def default_clusters() -> Path:
    return hud_data("hud-clusters.json")


def default_pins() -> Path:
    return hud_data("hud-pins.json")


TOUR_RECT = re.compile(r"->\s+(?P<path>.+?)\s+active\s+(?P<active>\w+)\s+screen x\s+(?P<x0>-?[\d.]+)\.\.(?P<x1>-?[\d.]+)\s+"
                       r"y\s+(?P<y0>-?[\d.]+)\.\.(?P<y1>-?[\d.]+)\s+of\s+(?P<w>\d+)x(?P<h>\d+)")


# ---------------------------------------------------------------------------------------------------------------
# loading


def screen_size(value, default=None):
    """[w, h] from a census "screen": a [w, h] pair, or the "WxH" string the game's Deck tour census writes (w2799:
    `"screen": "1920x1080"` crashed `ui_look.py colour` and `pack` with "can't multiply sequence by non-int of type
    'str'"). Returns default (a copy) when the value is missing or unreadable."""
    if isinstance(value, str):
        m = re.match(r"\s*(\d+(?:\.\d+)?)\s*[xX×]\s*(\d+(?:\.\d+)?)", value)
        if m:
            return [int(float(g)) if float(g).is_integer() else float(g) for g in m.groups()]
    elif isinstance(value, (list, tuple)) and len(value) >= 2:
        return [value[0], value[1]]
    return list(default) if default is not None else None


def load(path: str | Path) -> dict:
    """A census JSON, or a Deck-tour log whose `rect:` lines become elements (cluster checks only)."""
    p = Path(path)
    text = p.read_text(encoding="utf-8", errors="replace")
    if text.lstrip().startswith("{"):
        data = json.loads(text)
        if "elements" not in data and "cards" in data:
            # w2691: the tour's <screen>.json check report gave a bare "too many values to unpack (expected 2)".
            raise SystemExit(f"ui_layout: {p.name} is a tour check report, not a census: pass the "
                             f"{p.stem}.layout.json beside it")
        data.setdefault("elements", [])
        if "screen" in data:
            data["screen"] = screen_size(data["screen"])
        return data
    elements, screen = [], None
    for m in TOUR_RECT.finditer(text):
        w, h = int(m["w"]), int(m["h"])
        screen = [w, h]
        if m["active"].lower() != "true":
            continue
        x0, x1, y0, y1 = (float(m[k]) for k in ("x0", "x1", "y0", "y1"))
        rect = [x0, h - y1, x1, h - y0]
        elements.append({"path": m["path"].strip(), "kind": "Rect", "rect": rect, "visible": rect, "alpha": 1.0})
    if not elements:
        raise ValueError(f"{p}: neither a census JSON nor a tour log with rect: lines")
    return {"screen": screen, "elements": elements, "source": "tour log"}


def area(r) -> float:
    return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


def inter(a, b):
    return [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]


def union(rects):
    return [min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects)]


# ---------------------------------------------------------------------------------------------------------------
# overlaps


def canvas_index(parts: list[str]) -> int:
    """Where the canvas sits in a path: the first component that names one, else the root."""
    for i, part in enumerate(parts):
        if "canvas" in part.lower():
            return i
    return 0


def block_of(path: str, depth: int) -> str:
    parts = path.split("/")
    start = canvas_index(parts)
    return "/".join(parts[:min(len(parts), start + 1 + depth)])


IGNORE = ("[Graphy]", "DebugInfo", "AgentControlIndicator")  # development overlays, not in a release build
# A Slider's fill and handle (Unity's default children `Fill Area`/`Fill`, `Handle Slide Area`/`Handle`) take their rect
# from the slider's value: two censuses of a live bar (a production progress bar) at different moments differ by its
# value, not by a layout move. `moves` leaves them out (w1627: the Dyson platform's Exotic Matter Generation bar's
# `Fill Area` read as moved 50 to 62 px between matched before/after sessions of the same code path).
SLIDER_VALUE = re.compile(r"/(Fill Area|Handle Slide Area)(/|$)")
# A border, frame or outline sprite is hollow: the census has its rect, not its holes, so it cannot cover a text (the Technology
# tab's selected tile: `SelectionFrame`, sprite `TechDependencyBorder`, orange ring over the tile's own cost text; w727).
HOLLOW = re.compile(r"frame|border|outline|highlight|glow|shadow", re.IGNORECASE)


def solid(e) -> bool:
    """An element a player sees as a thing: a control, a text, or a graphic that is not nearly transparent. A mask
    that does not draw its own graphic (a scroll view's viewport) is not one, nor a development overlay."""
    if e.get("maskOnly") or any(i in e["path"] for i in IGNORE):
        return False
    return e.get("selectable") or "Text" in e.get("kind", "") or e.get("alpha", 1.0) >= 0.25


def strip_clone(name: str) -> str:
    return re.sub(r"\s*\(Clone\)$", "", name)


def opened_prefix(path: str, patterns: list[str]) -> str | None:
    """The part of `path` up to the end of the first match of an `openedPanels` pattern, or None when the element is
    always-on HUD. A pattern is path components (fnmatch globs); it matches a run of components anywhere in the path,
    so "InventoryPanel" does not match "TopInfoPanel/..." and "*EntityPanel" matches every structure panel."""
    parts = [strip_clone(p) for p in path.split("/")]
    best = None
    for pattern in patterns:
        want = pattern.strip("/").split("/")
        for i in range(len(parts) - len(want) + 1):
            if all(fnmatch.fnmatchcase(parts[i + j], want[j]) for j in range(len(want))):
                end = i + len(want)
                best = end if best is None else min(best, end)
                break
    return None if best is None else "/".join(path.split("/")[:best])


def opened_patterns(spec: dict | None) -> list[str]:
    """hud-clusters.json `openedPanels`, then the child popups (popup_patterns): a picker or dialog is a panel the player
    opens and closes too."""
    paths = list(((spec or {}).get("openedPanels") or {}).get("paths", []))
    return paths + [p for p in popup_patterns(spec) if p not in paths]


# Child popups (w4504). A picker, dialog or other popup a window opens for a choice, after which the player returns to that
# window, may cover the window that opened it: by design, never a flaw, never standing (lothsahn, 2026-11-16, of the
# Circuit Module's "Choose an entity" and "Choose an item" pickers over the Circuit Module window at 1280x720). Over any
# other window or the HUD it is graded as any window is. The game opens its pickers and dialogs under the `Modal` object
# (ModalParent, Assets/Scripts/UI/Panels/ModalParent.cs; CircuitView.OpenPicker instantiates the item picker there), so the
# census path does not say which window opened one: hud-clusters.json `childPopups.parents` names a pair, and without one
# the parent is the open window the popup covers most (it opens beside or over its own window, PlaceBeside).
CHILD_POPUP_WORDS = ('lothsahn, 2026-11-16, w4504: "These are popup dialogs from the prior window where the user has to '
                     'make a selection and then returns to the prior window. Never worry about overlap in cases like this."')
DEFAULT_POPUPS = ["Modal/*", "ConfirmationModalParent", "*Dialog", "*Picker", "*PickerPanel", "LogisticsRequestFilterPanel",
                  "CUIColorPicker"]


def popup_patterns(spec: dict | None) -> list[str]:
    """The child-popup patterns: DEFAULT_POPUPS plus hud-clusters.json `childPopups.paths`."""
    extra = list(((spec or {}).get("childPopups") or {}).get("paths", []))
    return DEFAULT_POPUPS + [p for p in extra if p not in DEFAULT_POPUPS]


def is_popup(label: str, spec: dict | None) -> bool:
    """Whether a window label (opened_prefix's) is a child popup's: the popup patterns end exactly where it ends."""
    return opened_prefix(label, popup_patterns(spec)) == label


def popup_parents(rects: dict, spec: dict | None) -> dict:
    """{popup label: the label of the window that opened it} for each popup among `rects` (window labels and their union
    rects): a hud-clusters.json `childPopups.parents` entry ({"popup": pattern, "parents": [patterns]}) whose window is
    open, else the other open window it covers most. A popup that covers no window has no parent here."""
    entries = ((spec or {}).get("childPopups") or {}).get("parents", [])
    out = {}
    for label, r in rects.items():
        if not is_popup(label, spec):
            continue
        others = [o for o in rects if o != label and not o.startswith(label + "/") and not label.startswith(o + "/")]
        named = [o for e in entries if path_has(label, e["popup"]) for o in others
                 if any(path_has(o, p) for p in e["parents"])]
        if named:
            out[label] = named[0]
            continue
        best = max(((area(inter(r, rects[o])), o) for o in others), default=(0.0, None))
        if best[0] > 0:
            out[label] = best[1]
    return out


def backdrop_patterns(spec: dict | None) -> list[str]:
    """hud-clusters.json `backdrops`: full-screen views the HUD is drawn over (the map). Not an HUD block, not a panel the
    player opens over the HUD: what lies on it is not an overlap with it (w959: the Map Controls always lie on the map view,
    and `Map x MapControls` failed every check that moved them)."""
    return list(((spec or {}).get("backdrops") or {}).get("paths", []))


def world_marker_patterns(spec: dict | None) -> list[str]:
    """hud-clusters.json `worldMarkers`: overlays drawn at a spot in the world (the map search's rings on the selected
    result), which follow the map camera and pulse. Their rect changes with the camera and the pulse's phase, not with the
    layout, so `moves` lists them apart and does not count them (w3263: the rings' Pulse caught at another phase read as
    four moves nobody asked for, and the PR gate had no mark for them)."""
    return list(((spec or {}).get("worldMarkers") or {}).get("paths", []))


def animated_patterns(spec: dict | None) -> list[str]:
    """hud-clusters.json `animated`: elements that pulse or fade on the clock (a gauge's glow), so their colour and alpha
    depend on the moment a still was taken, not on the change. `style` lists them as not measured, and pr_evidence.py's
    Style rule does not count a clause naming one (w4288, PR #3665). An element that turns (a spinner) is listed too:
    `moves` does not count its box changing (w6592)."""
    return list(((spec or {}).get("animated") or {}).get("paths", []))


def transient_patterns(spec: dict | None) -> list[str]:
    """hud-clusters.json `transient`: hover cards and tooltips, shown only while the pointer is on something. One may cover
    a panel the same hover does not show (lothsahn, 2026-11-02, w2885: "The user can stop hovering to see the card"); two
    transient elements overlapping each other stay an overlap ("hover panels shouldn't overlap each other or the user
    can't see them")."""
    return list(((spec or {}).get("transient") or {}).get("paths", []))


def _pairs(census: dict, depth: int, min_px: float, same_block: bool):
    """Every two solid elements whose visible rects overlap enough to count: (a, block a, b, block b, px2, rect)."""
    items = [(e, block_of(e["path"], depth)) for e in census["elements"] if solid(e) and area(e.get("visible") or e["rect"]) >= 4]
    for i in range(len(items)):
        a, ba = items[i]
        ra = a.get("visible") or a["rect"]
        for j in range(i + 1, len(items)):
            b, bb = items[j]
            if not same_block and (ba == bb or ba.startswith(bb + "/") or bb.startswith(ba + "/")):
                continue
            rb = b.get("visible") or b["rect"]
            if rb[0] >= ra[2] or rb[2] <= ra[0] or rb[1] >= ra[3] or rb[3] <= ra[1]:
                continue
            both = inter(ra, rb)
            px = area(both)
            if px < max(min_px, 0.05 * min(area(ra), area(rb))):
                continue
            yield a, ba, b, bb, px, both


def overlaps(census: dict, depth: int = 2, min_px: float = 16.0, opened: list[str] | None = None,
             backdrops: list[str] | None = None, transient: list[str] | None = None, spec: dict | None = None) -> dict:
    """{(blockA, blockB): {"px": area, "example": (pathA, pathB), "why": words}} for always-on HUD blocks whose solid
    elements overlap. With `opened` (the openedPanels patterns) an element of a panel the player opens does not count: it
    may cover the HUD (see opened_over_hud, which checks that it does so properly). With `spec`, "why" is the requester's
    words when hud-clusters.json allows every overlapping element pair of the two blocks (block_allowance), else None."""
    pairs: dict[tuple[str, str], dict] = {}
    for a, ba, b, bb, px, _ in _pairs(census, depth, min_px, same_block=False):
        if opened and (opened_prefix(a["path"], opened) or opened_prefix(b["path"], opened)):
            continue
        if backdrops and (opened_prefix(a["path"], backdrops) or opened_prefix(b["path"], backdrops)):
            continue
        if transient and bool(opened_prefix(a["path"], transient)) != bool(opened_prefix(b["path"], transient)):
            continue  # a hover card over a panel its hover does not show
        key = tuple(sorted((ba, bb)))
        why = block_allowance(spec, a["path"], b["path"])
        entry = pairs.setdefault(key, {"px": 0.0, "example": (a["path"], b["path"]), "why": why})
        if entry["why"] and not why:
            entry["why"], entry["example"] = None, (a["path"], b["path"])
        entry["px"] += px
    return pairs


def short(path: str, keep: int = 3) -> str:
    parts = path.split("/")
    return "/".join(parts[-keep:]) if len(parts) > keep else path


def above(a: dict, b: dict) -> bool | None:
    """Whether a is drawn over b (canvas sorting order, then the canvas renderer's absolute depth), None when the
    census did not record the order (a tour log)."""
    if "depth" not in a or "depth" not in b:
        return None
    return (a.get("canvasOrder", 0), a["depth"]) > (b.get("canvasOrder", 0), b["depth"])


def opened_over_hud(census: dict, patterns: list[str], depth: int = 2, min_px: float = 16.0) -> dict:
    """What a panel the player opened does to the HUD it covers (w742, Ben: "Put the slide out back just make it appear
    over the hot bar. The user can then close it to show the hotbar again" and "the blueprint panel showing over
    objectives is fine since its a temporarily opened panel"). Covering the HUD is allowed; the panel must

      under      draw on top of every HUD element it covers (a panel UNDER the HUD shows the HUD through it),
      blocked    take the clicks over every raycast target it covers (a raycasting element of the panel above it),
      cut        stand inside the screen (an element past the edge that no mask clips).

    Returns {"pairs": {(panel, hud block): {...}}, "under": [...], "blocked": [...], "cut": [...], "covered": {path: rect},
    "measured": bool} with one line per problem."""
    out = {"pairs": {}, "under": [], "blocked": [], "cut": [], "covered": {}, "measured": True}
    if not patterns:
        return out
    solids = [e for e in census["elements"] if solid(e) and area(e.get("visible") or e["rect"]) >= 4]
    panel = [(e, opened_prefix(e["path"], patterns)) for e in solids]
    panel = [(e, p) for e, p in panel if p]
    panel_paths = {e["path"] for e, _ in panel}
    for a, ba, b, bb, px, region in _pairs(census, depth, min_px, same_block=True):
        if (a["path"] in panel_paths) == (b["path"] in panel_paths):
            continue
        if a["path"] not in panel_paths:
            a, b = b, a
        label = opened_prefix(a["path"], patterns)
        hud_block = block_of(b["path"], depth)
        entry = out["pairs"].setdefault((label, hud_block), {"px": 0.0, "example": (a["path"], b["path"])})
        entry["px"] += px
        # Every rect per path: siblings can share a name (three ObjectiveItem tips are all TipParent/TipText, w1329).
        rects = out["covered"].setdefault(b["path"], [])
        rect = b.get("visible") or b["rect"]
        if rect not in rects:
            rects.append(rect)
        order = above(a, b)
        if order is None:
            out["measured"] = False
            continue
        if not order:
            out["under"].append(f"{short(label, 2)} under {short(hud_block, 1)}: {short(a['path'], 2)} is drawn below "
                                f"{short(b['path'], 2)} (canvas {a.get('canvasOrder', 0)}/{b.get('canvasOrder', 0)}, depth "
                                f"{a['depth']}/{b['depth']})")
            continue
        if b.get("raycast"):
            catchers = [c for c, _ in panel if c.get("raycast") and above(c, b)
                        and area(inter(c.get("visible") or c["rect"], region)) >= 0.9 * area(region)]
            if not catchers:
                out["blocked"].append(f"{short(hud_block, 1)}: {short(b['path'], 2)} takes clicks under {short(label, 2)}: "
                                      f"no raycast target of the panel covers it")
    w, h = screen_size(census.get("screen"), [0, 0])
    if w and h:
        for e, label in panel:
            r, v = e["rect"], e.get("visible") or e["rect"]
            # A text is cut where its drawn glyphs are, not its box: TMP pads a box past the glyphs (w3846; w3827's
            # stability-count box reached x 1313 on a 1280 screen while the drawn frame ended at x 1276).
            if e.get("textRect"):
                r = e["textRect"]
                v = inter(r, v)
            over = max(-r[0], -r[1], r[2] - w, r[3] - h)
            clipped = [max(r[0], 0), max(r[1], 0), min(r[2], w), min(r[3], h)]
            if over > 2 and max(abs(x - y) for x, y in zip(clipped, v)) <= 1:
                out["cut"].append(f"{short(label, 2)}: {short(e['path'], 2)} reaches {over:.0f} px past the screen edge "
                                  f"(rect {[round(x) for x in r]} on {w}x{h})")
    out["under"] = sorted(set(out["under"]))
    out["blocked"] = sorted(set(out["blocked"]))
    out["cut"] = sorted(set(out["cut"]))
    return out


def window_rects(census: dict, patterns: list[str]) -> dict:
    """{window label: the union rect of its solid elements} for every window open in the census (opened_prefix's labels)."""
    rects: dict[str, list] = {}
    for e in census["elements"]:
        label = opened_prefix(e["path"], patterns)
        if label and solid(e) and area(e.get("visible") or e["rect"]) >= 4:
            r = e.get("visible") or e["rect"]
            rects[label] = union([rects[label], r]) if label in rects else list(r)
    return rects


def covered_text(census: dict, patterns: list[str], min_share: float = 0.2, min_px: float = 16.0,
                 spec: dict | None = None) -> list[dict]:
    """Texts of an opened screen whose drawn glyph bounds (`textRect`) lie under an opaque element drawn above them (w727:
    the Technology tab's "Excess Research 0.0" label wrapped to a second line under the hub's tab bar; every other check
    compared RectTransform boxes, and the label's box was clear of the bar). Returns [{"path", "text", "by", "share", "rect"}].
    A text clipped by a mask is skipped: the census has no mask rect for glyphs that overflow its box. With `spec`, a text
    under a popup the text's own window opened is not covered (w4504: the player makes the choice and returns to it)."""
    parents = popup_parents(window_rects(census, patterns), spec) if spec is not None else {}
    texts = [e for e in census["elements"] if e.get("text") and e.get("textRect") and not any(i in e["path"] for i in IGNORE)
             and opened_prefix(e["path"], patterns) and area(e["textRect"]) >= 4
             and all(abs(a - b) <= 1 for a, b in zip(e.get("visible") or e["rect"], e["rect"]))]
    covers = [e for e in census["elements"] if not e.get("maskOnly") and "Text" not in e.get("kind", "")
              and e.get("alpha", 1.0) >= 0.9 and not any(i in e["path"] for i in IGNORE) and area(e.get("visible") or e["rect"]) >= 4
              and not HOLLOW.search(e["path"].rsplit("/", 1)[-1] + " " + e.get("sprite", ""))]
    found = []
    for t in texts:
        tr = t["textRect"]
        best = None
        for c in covers:
            if above(c, t) is not True:
                continue
            if parents and parents.get(opened_prefix(c["path"], patterns) or "") == opened_prefix(t["path"], patterns):
                continue
            both = inter(tr, c.get("visible") or c["rect"])
            px = area(both) if both[2] > both[0] and both[3] > both[1] else 0.0
            if px >= min_px and px >= min_share * area(tr) and (best is None or px > best[0]):
                best = (px, c, both)
        if best:
            found.append({"path": t["path"], "text": t["text"], "by": best[1]["path"], "share": best[0] / area(tr), "rect": best[2]})
    return found


def covered_key(f: dict):
    return (f["path"], f["text"])


def covered_text_line(f: dict) -> str:
    return (f"{short(f['path'], 3)} \"{f['text']}\": {100 * f['share']:.0f}% of its drawn text is under {short(f['by'], 2)} "
            f"(rect {rect_text(f['rect'])})")


def restored(closed: dict, covered: dict, tolerance: float = 2.0) -> list[str]:
    """The HUD elements an opened panel covered, in the census taken after closing it: each must be there, drawn, at
    the same place (the HUD is back as it was). `covered` maps a path to its rects (or one rect). Siblings that share a
    name are matched by place, not by their order in the census (w1329: three objective tips, all TipParent/TipText,
    listed in another order read as 'not where it was' at the same three places)."""
    now: dict[str, list] = {}
    for e in closed["elements"]:
        if solid(e):
            now.setdefault(e["path"], []).append(e.get("visible") or e["rect"])
    problems = []
    for path, rects in sorted(covered.items()):
        rects = [rects] if rects and not isinstance(rects[0], (list, tuple)) else rects
        there = now.get(path)
        if not there:
            problems.append(f"{short(path, 2)} is gone from the screen after closing the panel")
        elif any(min(max(abs(x - y) for x, y in zip(r, rect)) for r in there) > tolerance for rect in rects):
            problems.append(f"{short(path, 2)} is not where it was after closing the panel")
    return problems


def hidden_hud(before: dict, after: dict, patterns: list[str]) -> dict:
    """HUD elements the opened panel HID rather than covered (w3803): solid in the before census, absent from the after
    census (a docked window at 1280x800 hides the hotbar, minimap, quick buttons and craft queue). They are not in
    opened_over_hud()'s covered set, so without them the restore check compares nothing. Maps a path to its before
    rects, for restored()."""
    now = {e["path"] for e in after["elements"] if solid(e)}
    out: dict[str, list] = {}
    for e in before["elements"]:
        if solid(e) and e["path"] not in now and not opened_prefix(e["path"], patterns):
            out.setdefault(e["path"], []).append(e.get("visible") or e["rect"])
    return out


def moved_blocks(before: dict, after: dict, depth: int = 2, tolerance: float = 2.0) -> set[str]:
    """Blocks with an element (matched by path, present on both sides) whose visible rect moved more than tolerance.
    An overlap the change leaves between blocks it moved is the change's to fix, even if it was there before
    (w733: 7f75224fa moved the slide-out toggles and the hotbar apart and left the Blueprint slide-out over the
    hotbar, 14689 -> 3948 px2)."""
    old, now = keyed_visible(before), keyed_visible(after)
    moved = set()
    for key, r in now.items():
        was = old.get(key)
        if was is not None and max(abs(a - b) for a, b in zip(was, r)) > tolerance:
            moved.add(block_of(key[0], depth))
    return moved


def keyed_visible(census: dict) -> dict:
    """{(path, n): visible rect} for every element but the development overlays, siblings that share a path told apart
    by reading order as in keyed(). Keyed by path alone, the 30 `item-slot(Clone)` slots of the Player Inventory
    collapsed into one, every other slot read as moved 300-400 px, and the window overlaps that stood unchanged on
    develop were called kept between windows the change moved (w1004, game PR #1466: `moves` found 0 moves)."""
    by_path: dict[str, list] = {}
    for e in census["elements"]:
        # w9973: nor mask-only graphics, which draw no colour: the marker clip's stencil quads (`MarkerClipErase/Quad0`,
        # `MarkerClipWrite/Quad0..3`) follow each open window, and `moves` listed 13 of them "gone from the screen".
        if e.get("maskOnly") or any(i in e["path"] for i in IGNORE):
            continue
        by_path.setdefault(e["path"], []).append(e.get("visible") or e["rect"])
    out = {}
    for path, rects in by_path.items():
        for i, r in enumerate(sorted(rects, key=lambda r: (round(r[1]), round(r[0])))):
            out[(path, i)] = r
    return out


# ---------------------------------------------------------------------------------------------------------------
# window overlaps (w981)


def window_spec(spec: dict | None) -> dict:
    return (spec or {}).get("windowOverlaps") or {}


def path_has(path: str, pattern: str) -> bool:
    """Whether `pattern` (path components, fnmatch globs; a run anywhere in the path, '(Clone)' ignored) is in `path`."""
    return opened_prefix(path, [pattern]) is not None


def unit_of(path: str, patterns: list[str], backdrops: list[str], depth: int):
    """('W', window path) for an element of a window the player opens, ('H', block path) for always-on HUD, None for a
    backdrop (the map view)."""
    window = opened_prefix(path, patterns)
    if window:
        return "W", window
    if backdrops and opened_prefix(path, backdrops):
        return None
    return "H", block_of(path, depth)


def unit_name(label: str, spec: dict | None) -> str:
    """A person's name for a window or block, then its path under the canvas: 'Player Inventory (GamePanels/MiniInventory)'."""
    plain = under_canvas(label)
    for pattern, name in (window_spec(spec).get("names") or {}).items():
        if path_has(label, pattern):
            return f"{name} ({plain})"
    return plain


def when_holds(when: dict | None, census: dict, rects: dict, label_a: str) -> bool:
    """An allow-list entry's condition, measured on the census. aStandsAbove: the entry's `a` window stands directly over
    the named element (its bottom edge no lower than that element's top edge, sharing some of its width). The element
    not on screen: the condition does not hold (Ben's w873 words allow the strip over the Player Inventory only while it
    stands above Station Info)."""
    if not when:
        return True
    for key, value in when.items():
        if key != "aStandsAbove":
            raise ValueError(f"hud-clusters.json windowOverlaps: unknown condition {key!r}")
        anchor = find(census, value)
        mine = rects.get(label_a)
        if anchor is None or mine is None:
            return False
        if mine[3] > anchor[1] + 4 or min(mine[2], anchor[2]) - max(mine[0], anchor[0]) <= 0:
            return False
    return True


def allowance(spec: dict | None, census: dict, rects: dict, a: dict, la: str, b: dict, lb: str):
    """('hosting' | 'allowed', the words or source) when hud-clusters.json lists the pair of elements, else None."""
    ws = window_spec(spec)
    for host in ws.get("hosting", []):
        for outer, inner in ((a, b), (b, a)):
            if path_has(outer["path"], host["host"]) and any(path_has(inner["path"], t) for t in host["tenants"]):
                return "hosting", host["source"]
    for entry in ws.get("allowed", []):
        for x, y, lx in ((a, b, la), (b, a, lb)):
            if path_has(x["path"], entry["a"]) and path_has(y["path"], entry["b"]) and when_holds(entry.get("when"), census, rects, lx):
                return "allowed", entry["who"][-1]
    return None


def block_allowance(spec: dict | None, a: str, b: str) -> str | None:
    """The requester's words (the last `who`) when a hud-clusters.json windowOverlaps.allowed entry allows two always-on
    HUD elements (paths) to overlap, else None. Only an entry naming both sides exactly, with no '*' in either and no
    `when`, counts here: a glob or a condition was written for an open window (Ben, w742: "the blueprint panel showing
    over objectives is fine since its a temporarily opened panel"), and keeps its window-only meaning (w2996: the chat
    lines over the Objectives card, Ben: "It can appear over stuff because it's not always showing though")."""
    for entry in window_spec(spec).get("allowed", []):
        if "*" in entry["a"] or "*" in entry["b"] or entry.get("when"):
            continue
        for x, y in ((a, b), (b, a)):
            if path_has(x, entry["a"]) and path_has(y, entry["b"]):
                return entry["who"][-1]
    return None


def window_overlaps(census: dict, spec: dict | None, depth: int = 2, min_px: float = 16.0) -> list[dict]:
    """Every overlap that involves an open window (w981): window x window and window x always-on HUD block, one entry per
    pair of owners and verdict, {"a", "b" (labels), "kind", "px", "rect" (the union of the overlapping parts), "status"
    ('hosting' | 'allowed' | 'child popup' | 'not allowed'), "why" (the quote or source), "example"}. HUD x HUD pairs are
    `overlaps`'; a window the dock hosts as a tab is not an overlap with the dock, and a popup over the window that opened
    it is a 'child popup', by design (w4504, popup_parents)."""
    patterns, backdrops = opened_patterns(spec), backdrop_patterns(spec)
    transient = transient_patterns(spec)
    items = []
    for e in census["elements"]:
        if not solid(e) or area(e.get("visible") or e["rect"]) < 4:
            continue
        unit = unit_of(e["path"], patterns, backdrops, depth)
        if unit:
            items.append((e, unit[0], unit[1]))
    rects: dict[str, list] = {}
    for e, _, label in items:
        r = e.get("visible") or e["rect"]
        rects[label] = union([rects[label], r]) if label in rects else list(r)
    windows = {label for _, kind, label in items if kind == "W"}
    parents = popup_parents({k: v for k, v in rects.items() if k in windows}, spec)
    found: dict[tuple, dict] = {}
    for i in range(len(items)):
        a, ka, la = items[i]
        ra = a.get("visible") or a["rect"]
        for j in range(i + 1, len(items)):
            b, kb, lb = items[j]
            if transient and bool(opened_prefix(a["path"], transient)) != bool(opened_prefix(b["path"], transient)):
                continue
            if (ka == "H" and kb == "H") or la == lb or la.startswith(lb + "/") or lb.startswith(la + "/"):
                continue
            rb = b.get("visible") or b["rect"]
            if rb[0] >= ra[2] or rb[2] <= ra[0] or rb[1] >= ra[3] or rb[3] <= ra[1]:
                continue
            both = inter(ra, rb)
            px = area(both)
            if px < max(min_px, 0.05 * min(area(ra), area(rb))):
                continue
            if parents.get(la) == lb or parents.get(lb) == la:
                verdict = ("child popup", CHILD_POPUP_WORDS)
            else:
                verdict = allowance(spec, census, rects, a, la, b, lb)
            status, why = verdict if verdict else ("not allowed", "")
            first, second = sorted(((la, a), (lb, b)), key=lambda t: t[0])
            key = (first[0], second[0], status)
            entry = found.setdefault(key, {"a": first[0], "b": second[0], "px": 0.0, "rect": list(both), "status": status,
                                           "why": why, "kind": "window x window" if ka == kb == "W" else "window x HUD",
                                           "example": (first[1]["path"], second[1]["path"])})
            entry["px"] += px
            entry["rect"] = union([entry["rect"], both])
    return sorted(found.values(), key=lambda v: (v["status"] != "not allowed", -v["px"]))


def moved_units(before: dict, after: dict, spec: dict | None, depth: int = 2, tolerance: float = 2.0) -> set[str]:
    """The windows and blocks (by unit label) with an element, matched by path, that moved over `tolerance`."""
    patterns, backdrops = opened_patterns(spec), backdrop_patterns(spec)
    old, now = keyed_visible(before), keyed_visible(after)
    out = set()
    for key, r in now.items():
        was = old.get(key)
        if was is not None and max(abs(a - b) for a, b in zip(was, r)) > tolerance:
            unit = unit_of(key[0], patterns, backdrops, depth)
            if unit:
                out.add(unit[1])
    return out


def window_diff(before: dict, after: dict, spec: dict | None, depth: int = 2, tolerance: float = 2.0) -> dict:
    """The not-allowed window overlaps of `after` split into new (not in `before`), kept (in both, between windows the
    change moved, the overlap itself changed: theirs to fix) and standing (in both, neither moved or the overlap rect is
    the same within `tolerance`: noted, not this change's). A row added inside a full-screen window moves its inner parts
    but leaves its overlaps with the HUD pixel for pixel; those were called kept (w1058, game PR #1512: the Technology
    screen's five overlaps with the HUD, identical rects before and after, failed pr_evidence.py)."""
    bad_after = [v for v in window_overlaps(after, spec, depth) if v["status"] == "not allowed"]
    bad_before = {(v["a"], v["b"]): v for v in window_overlaps(before, spec, depth) if v["status"] == "not allowed"}
    moved = moved_units(before, after, spec, depth, tolerance)
    new, kept, standing = [], [], []
    for v in bad_after:
        was = bad_before.get((v["a"], v["b"]))
        if was is None:
            new.append(v)
        elif (v["a"] in moved or v["b"] in moved) and                 max(abs(a - b) for a, b in zip(was["rect"], v["rect"])) > tolerance:
            kept.append(v)
        else:
            standing.append(v)
    return {"new": new, "kept": kept, "standing": standing, "before": len(bad_before), "after": len(bad_after)}


def rect_text(r) -> str:
    return f"{round(r[0])},{round(r[1])} to {round(r[2])},{round(r[3])} ({round(r[2] - r[0])}x{round(r[3] - r[1])} px)"


def window_overlap_text(v: dict, spec: dict | None) -> str:
    """One overlap named with both elements and the overlap rect; an allowed one carries its quote or source."""
    text = f"{unit_name(v['a'], spec)}  x  {unit_name(v['b'], spec)}: {v['px']:.0f} px2, overlap rect {rect_text(v['rect'])}"
    if v["status"] == "not allowed":
        return text
    if v["status"] == "child popup":
        return f"{text}; a popup over the window that opened it, by design: {v['why']}"
    return f"{text}; {'hosted by the dock' if v['status'] == 'hosting' else 'allowed'}: {v['why']}"


# ---------------------------------------------------------------------------------------------------------------
# moves (w826)


def under_canvas(path: str) -> str:
    """The path from the canvas's first child on: what a person reads as the element's name."""
    parts = path.split("/")
    return "/".join(parts[canvas_index(parts) + 1:]) or path


def keyed(census: dict) -> dict:
    """{(path, n): rect} for every element but the development overlays. Elements that share a path (unnamed siblings)
    are told apart by their place in reading order, top to bottom and left to right, on each side."""
    by_path: dict[str, list] = {}
    for e in census["elements"]:
        # w9973: nor mask-only graphics, which draw no colour: the marker clip's stencil quads (`MarkerClipErase/Quad0`,
        # `MarkerClipWrite/Quad0..3`) follow each open window, and `moves` listed 13 of them "gone from the screen".
        if e.get("maskOnly") or any(i in e["path"] for i in IGNORE):
            continue
        by_path.setdefault(e["path"], []).append(e["rect"])
    out = {}
    for path, rects in by_path.items():
        for i, r in enumerate(sorted(rects, key=lambda r: (round(r[1]), round(r[0])))):
            out[(path, i)] = r
    return out


def moves(before: dict, after: dict, move_px: float = 4.0, pins: list | None = None,
          markers: list[str] | None = None, animated: list[str] | None = None) -> dict:
    """What moved between two censuses of the same save, size and open screens (w826).

    Every element whose rect (the RectTransform's, not the clipped part) changed more than move_px on any edge is
    grouped into the highest object in its path whose every element changed by the same amount (within move_px): the
    Station Info box moving as a whole is one part, not its forty texts; an element that changed by a different amount
    from its siblings is its own part (a box that grew). Parts are reported per HUD block (block depth 2: GamePanels/X,
    what a person calls an element), with the block's outer rect. Returns {"moved": [{"path", "delta", "before",
    "after", "elements", "parts"}], "gone": [path], "new": [path], "covered": [(path, why)], "screen": "WxH"}; "gone"
    and "new" are blocks with no element on the other side. A gone block that a pin of `pins` (hud-pins.json) names and
    the game hides by design in the after census (pin_check 'covered', covered_by_window) is in "covered", not "gone"
    (w3196: the hover card under a docked window, w2185, read as gone and asked the requester's words for it). A moved
    block that `markers` (world_marker_patterns) names is in "markers", not "moved" (w3263). An element `animated`
    (hud-clusters.json `animated`) names turns or pulses on the clock, so its box differs from still to still and is not
    counted as a move (w6592: the joining screen's spinner, rotated every frame, read as a 25 x 17 px move)."""
    old, now = keyed(before), keyed(after)
    common = [k for k in now if k in old]
    delta = {k: [now[k][i] - old[k][i] for i in range(4)] for k in common}
    moved = [k for k in common if max(abs(d) for d in delta[k]) > move_px and not SLIDER_VALUE.search(k[0])
             and not any(path_has(k[0], pat) for pat in animated or [])]

    def under(prefix: str):
        return [k for k in common if k[0] == prefix or k[0].startswith(prefix + "/")]

    def same(a, b):
        return max(abs(x - y) for x, y in zip(a, b)) <= move_px

    units: dict[str, dict] = {}
    for k in moved:
        if any((k[0] == p or k[0].startswith(p + "/")) and same(u["delta"], delta[k]) for p, u in units.items()):
            continue
        parts = k[0].split("/")
        start = canvas_index(parts) + 1
        unit = k[0]
        for end in range(min(start + 2, len(parts)), len(parts) + 1):  # never above a block (GamePanels/X)
            prefix = "/".join(parts[:end])
            if all(same(delta[j], delta[k]) for j in under(prefix)):
                unit = prefix
                break
        keys = under(unit)
        units[unit] = {"path": unit, "delta": delta[k], "elements": len(keys),
                       "before": union([old[j] for j in keys]), "after": union([now[j] for j in keys])}
    # One line per HUD block (GamePanels/X: the Station Info box, the Station strip, the hover card), which is what a
    # person calls an element: its outer rect before and after, and the parts that moved inside it.
    blocks: dict[str, dict] = {}
    for unit in units.values():
        block = block_of(unit["path"], 2)
        if block not in blocks:
            keys = under(block)
            b, a = union([old[j] for j in keys]), union([now[j] for j in keys])
            blocks[block] = {"path": block, "delta": [a[i] - b[i] for i in range(4)], "before": b, "after": a,
                             "elements": len(keys), "parts": []}
        blocks[block]["parts"].append(unit)
    for block in blocks.values():
        block["parts"].sort(key=lambda u: -max(abs(d) for d in u["delta"]))
    marked = [b for b in blocks.values() if markers and opened_prefix(b["path"], markers)]
    for b in marked:
        del blocks[b["path"]]
    blocks_old = {block_of(k[0], 2) for k in old}
    blocks_new = {block_of(k[0], 2) for k in now}
    gone, new = sorted(blocks_old - blocks_new), sorted(blocks_new - blocks_old)
    reparented = []
    for block in list(gone):
        target = reparent_target(block, old, now, same)
        if target in new:
            reparented.append((block, target))
            gone.remove(block)
            new.remove(target)
    # A world marker that left the screen with what it follows (a ship's name tag, w7922) is not a gone element either.
    def all_marked(block: str) -> bool:
        paths = [k[0] for k in old if block_of(k[0], 2) == block]
        return bool(markers) and bool(paths) and all(opened_prefix(p, markers) for p in paths)

    marked_gone = [b for b in gone if all_marked(b)]
    gone = [b for b in gone if b not in marked_gone]
    covered = []
    for block in list(gone):
        named = [p for p in pins or [] if under_canvas(block) == f"GamePanels/{p['element']}"]
        why = next((w for v, w in (pin_check(after, p) for p in named) if v == "covered"), None)
        if why:
            covered.append((block, why))
            gone.remove(block)
    w, h = screen_size(after.get("screen") or before.get("screen"), [0, 0])
    biggest = lambda b: -max(max(abs(d) for d in b["delta"]), max(abs(d) for d in b["parts"][0]["delta"]))
    layout = layout_of(after)
    if layout_of(before) != layout:
        raise ValueError(f"the before census is {layout_of(before)} and the after one {layout}: compare the same layout")
    return {"moved": sorted(blocks.values(), key=biggest), "gone": gone, "new": new, "reparented": reparented,
            "covered": covered, "markers": marked, "markers_gone": marked_gone, "screen": f"{int(w)}x{int(h)} {layout}"}


def reparent_target(block: str, old: dict, now: dict, same) -> str | None:
    """The block of the after census that `block` (gone from it) stands in under another parent, in the same place: every
    element of it has one in the after census whose path from the canvas ends in its own (or the reverse) and whose
    rect is the same within the tolerance, all in one block. w1487 put the map's arrow back to the player under
    GamePanels so the windows a player opens draw over it: the same arrow in the same place read as gone from the
    screen, and the PR gate has no mark for that but asked (who)."""
    elements = [(k, r) for k, r in old.items() if k[0] == block or k[0].startswith(block + "/")]
    target = None
    for (path, index), rect in elements:
        tail = under_canvas(path)
        hit = next((k for k in now if k not in old and k[1] == index and same(now[k], rect)
                    and (under_canvas(k[0]).endswith("/" + tail) or tail.endswith("/" + under_canvas(k[0])))), None)
        if hit is None:
            return None
        found = block_of(hit[0], 2)
        if target not in (None, found):
            return None
        target = found
    return target


TITLE_MENU = "PersistentObjects/Canvas/MainMenuPanel(Clone)/"
# w4159: the title screen's own overlays over its menu: the progress bar (the load bar, and the Mods window's Steam
# Workshop upload bar) and the confirmation dialogs. A census of the Mods window with either open is still the title.
TITLE_OVERLAYS = ("PersistentObjects/Canvas/LoadingBars/", "PersistentObjects/Canvas/ConfirmationModalParent(Clone)/")


def title_screen(census: dict) -> bool:
    """w2799: every element is the title menu's (the Mods, Settings or New Game screen before a game): no game runs, so no
    HUD is up and the structured dock does not exist, and the screen has one layout. A menu opened in a game lists the
    HUD's elements beside it, so it is not taken for the title screen. A development player's overlays (IGNORE: the
    Graphy fps counter) are not the game and do not count (w3768: they made a dev player's title census "3 not shown"),
    nor do mask-only graphics, which draw no colour (w4513: w4451's full-screen stencil quad `MarkerClipErase/Quad0`,
    on every screen since, made each title census "undocked", asking for docked and Pinned censuses that cannot exist)."""
    elements = [e for e in census["elements"] if not e.get("maskOnly") and not any(i in e["path"] for i in IGNORE)]
    return (any(e["path"].startswith(TITLE_MENU) for e in elements)
            and all(e["path"].startswith((TITLE_MENU,) + TITLE_OVERLAYS) for e in elements))


def layout_of(census: dict) -> str:
    """'docked' when the structured layout's dock is on screen (w894: the Deck's default with a building selected, where
    Station Info and the hover card were stacked top left and no check looked), 'title' on the title screen (no game, no
    dock, title_screen), else 'undocked'. A census may say it itself with a "layout" key, except on the title screen,
    which has no dock (w3768: the tour's census wrote "docked" there)."""
    if title_screen(census):
        return "title"
    if census.get("layout"):
        return str(census["layout"])
    docked = any("/StructuredDock/" in "/" + e["path"] + "/" or "/StructuredStation/" in "/" + e["path"] + "/"
                 for e in census["elements"])
    return "docked" if docked else "undocked"


def shift(d) -> str:
    dx, dy, dw, dh = (d[0] + d[2]) / 2, (d[1] + d[3]) / 2, d[2] - d[0], d[3] - d[1]
    size = "" if max(abs(dw), abs(dh)) <= 1 else f", size {dw:+.0f} x {dh:+.0f} px"
    return f"x {dx:+.0f}, y {dy:+.0f} px{size}"


def describe_move(block: dict) -> str:
    """The block's outer rect before and after, then what moved inside it (the largest part first)."""
    b, a = block["before"], block["after"]
    outer = "outer rect unchanged" if max(abs(d) for d in block["delta"]) <= 1 else shift(block["delta"])
    text = (f"{outer} (was {round(b[0])},{round(b[1])} {round(b[2] - b[0])}x{round(b[3] - b[1])}, now {round(a[0])},"
            f"{round(a[1])} {round(a[2] - a[0])}x{round(a[3] - a[1])})")
    parts = block.get("parts") or []
    inner = [u for u in parts if u["path"] != block["path"]]
    if len(inner) > 1:
        text += f"; {len(inner)} parts moved inside"
    differs = [u for u in inner if max(abs(x - y) for x, y in zip(u["delta"], block["delta"])) > 1]
    if differs:
        largest = differs[0]
        text += f"{',' if len(inner) > 1 else ';'} largest {largest['path'][len(block['path']) + 1:]} {shift(largest['delta'])}"
    return text


MARK = "mark: ?"


def moved_lines(results: list[dict], move_px: float, how: str) -> list[str]:
    """The `Moved:` line and one list line per move and per gone object, each ending in the mark the PR replaces."""
    sizes = ", ".join(r["screen"] for r in results)
    count = sum(len(r["moved"]) + len(r["gone"]) for r in results)
    lines = [f"Moved: {count} element move(s) over {move_px:.0f} px at {sizes} ({how}, the same save and screens before "
             f"and after); mark each below asked (who): \"their words naming it\", from the brief, or put it back (w894)"]
    for r in results:
        for unit in r["moved"]:
            lines.append(f"- {r['screen']} {under_canvas(unit['path'])}: {describe_move(unit)}: {MARK}")
        for path in r["gone"]:
            lines.append(f"- {r['screen']} {under_canvas(path)}: gone from the screen: {MARK}")
        for path, why in r.get("covered", []):
            lines.append(f"  (covered at {r['screen']}, by design, not counted: {under_canvas(path)}: {why})")
        for unit in r.get("markers", []):
            lines.append(f"  (world marker at {r['screen']}, follows the map camera, not counted: {under_canvas(unit['path'])}: "
                         f"{describe_move(unit)})")
        for path in r.get("markers_gone", []):
            lines.append(f"  (world marker at {r['screen']}, follows its world spot off the screen, not counted: "
                         f"{under_canvas(path)})")
        for old_path, new_path in r.get("reparented", []):
            lines.append(f"  (reparented at {r['screen']}, the same place, not counted: {under_canvas(old_path)} -> "
                         f"{under_canvas(new_path)})")
        if r["new"]:
            lines.append(f"  (new at {r['screen']}, not counted: {', '.join(under_canvas(p) for p in r['new'][:8])})")
    return lines


# ---------------------------------------------------------------------------------------------------------------
# pins (w894)


PIN_CONDITIONS = ("featureOn", "featureOff", "layout", "shown", "notShown")


def pin_applies(census: dict, pin: dict) -> str | None:
    """None when the pin applies to this census, else why not. A pin's `when` is a list of alternatives, any of which
    makes it apply; each is a dict whose conditions all hold: featureOn / featureOff (a feature toggle id in the census's
    "features", the toggles DeckTour's census found on; a census without the key had every toggle off), layout
    ("docked" or "undocked", layout_of), shown / notShown (an element on screen or not). w2651: the inventory rail
    (toggle inventory-rail) has its own places, and the places Ben fixed before it still hold with it off."""
    alternatives = pin.get("when")
    if not alternatives:
        return None
    features = set(census.get("features") or [])
    for alt in alternatives:
        unknown = set(alt) - set(PIN_CONDITIONS)
        if unknown:
            raise ValueError(f"hud-pins.json: {pin['name']}: unknown condition(s) {', '.join(sorted(unknown))}")
        if "featureOn" in alt and alt["featureOn"] not in features:
            continue
        if "featureOff" in alt and alt["featureOff"] in features:
            continue
        if "layout" in alt and layout_of(census) != alt["layout"]:
            continue
        if "shown" in alt and find(census, alt["shown"]) is None:
            continue
        if "notShown" in alt and find(census, alt["notShown"]) is not None:
            continue
        return None
    on = ", ".join(sorted(features)) or "none"
    return f"its 'when' does not hold here ({layout_of(census)}, toggles on: {on})"


# w3069: the tutorial highlight frame hangs 7 to 10 px below StationControls while "Manually move or land any station" is
# up; it is not part of the element Ben fixed, so a pin measures without it. Kept here, not in hud-pins.json (the game
# repo's file): one list for every pin, and a pin file from an older game checkout still reads right.
PIN_LEAVE_OUT = ("RedAlertFrame",)


def pin_find(census: dict, name: str):
    return find(census, name, PIN_LEAVE_OUT)


def pin_check(census: dict, pin: dict) -> tuple[str, str]:
    """('ok' | 'broken' | 'not shown' | 'covered' | 'not applied', what was measured) for one pin of hud-pins.json in one
    census ('covered': hidden by design, covered_by_window; 'not applied': its `when` does not hold, pin_applies).

    above        the element's bottom edge at most maxGap x H above the anchor's top edge, not below it, and over it
                 (sharing some of its width). When the anchor is not on screen (the dock hides the ability row and the
                 minimap), the element stands in the anchor's own region instead (region: minBottom x H for its bottom
                 edge, its centre between centerXMin and centerXMax x W, or its right edge past minRight x W).
                 orBeside: true also passes the element standing right of the anchor, its left edge at most maxGap x H
                 past the anchor's right edge and the two bottom edges level (w2580: the Station Info card moves beside
                 the station controls where standing on them would reach the Objectives panel). orLeftOf: true
                 passes it standing left of the anchor, its bottom level with the anchor's or lower (w2920: the card in
                 the bottom-left corner, the station controls right of it, lifted alone over a hotbar they would cover).
                 Both came from the game repo's nightly copy of this tool (w2998).
    offLeftEdge  the element's left edge at least minLeft x W from the screen's left edge.
    rightRail    a column on the right (w2651): the element's right edge 0 to maxRight x W in from the screen's right
                 edge, and its top edge under the bar `under` (the top bar): 0 to maxBelow x H below that bar's bottom
                 edge. With no such bar on screen, its top edge at most maxTop x H from the screen's top.
    leftOf       the element stands left of the anchor: its right edge no further right than the anchor's left edge
                 (2 px of slack), at most maxGap x W from it. The anchor not on screen: 'not shown'.
    clearOf      the element and the anchor overlap by at most 2 px either way (w2651: Crafting stops above Station
                 Info). The anchor not on screen: ok."""
    w, h = screen_size(census.get("screen"), [0, 0])
    if title_screen(census):
        return "title screen", "no game runs on the title screen, so no HUD element is up"
    skip = pin_applies(census, pin)
    if skip:
        return "not applied", skip
    r = pin_find(census, pin["element"])
    if r is None:
        hidden = covered_by_window(census, pin)
        if hidden:
            return "covered", hidden
        return "not shown", f"{pin['element']} is not on screen"
    at = f"{round(r[0])},{round(r[1])} {round(r[2] - r[0])}x{round(r[3] - r[1])}"
    if pin["rule"] == "offLeftEdge":
        need = pin["minLeft"] * w
        if r[0] < need:
            return "broken", f"left edge at {r[0]:.0f} px, less than {need:.0f} px from the screen's edge ({at})"
        return "ok", f"left edge at {r[0]:.0f} px ({at})"
    if pin["rule"] == "rightRail":
        inset, problems = w - r[2], []
        if inset < -2 or inset > pin["maxRight"] * w:
            problems.append(f"right edge {inset:.0f} px in from the screen's (0 to {pin['maxRight'] * w:.0f})")
        bar = pin_find(census, pin["under"]) if pin.get("under") else None
        if bar is not None:
            below = r[1] - bar[3]
            if below < -2 or below > pin["maxBelow"] * h:
                problems.append(f"top edge {below:.0f} px below {pin['under'].split('/')[-1]}'s bottom edge "
                                f"(0 to {pin['maxBelow'] * h:.0f})")
        elif r[1] > pin["maxTop"] * h:
            problems.append(f"top edge at {r[1]:.0f} px, below {pin['maxTop'] * h:.0f}")
        if problems:
            return "broken", f"{'; '.join(problems)} ({at})"
        return "ok", f"right edge {inset:.0f} px in, top at {r[1]:.0f} px ({at})"
    if pin["rule"] in ("leftOf", "clearOf"):
        anchor = pin_find(census, pin["anchor"])
        name = pin["anchor"].split("/")[-1]
        if anchor is None:
            if pin["rule"] == "clearOf":
                return "ok", f"{name} not on screen ({at})"
            return "not shown", f"{pin['anchor']} is not on screen"
        if pin["rule"] == "clearOf":
            ox = min(r[2], anchor[2]) - max(r[0], anchor[0])
            oy = min(r[3], anchor[3]) - max(r[1], anchor[1])
            if ox > 2 and oy > 2:
                return "broken", f"over {name} by {ox:.0f} x {oy:.0f} px ({at})"
            return "ok", f"clear of {name} ({at})"
        gap = anchor[0] - r[2]
        if gap < -2 or gap > pin["maxGap"] * w:
            return "broken", f"right edge {gap:.0f} px left of {name}'s left edge (0 to {pin['maxGap'] * w:.0f}) ({at})"
        return "ok", f"{gap:.0f} px left of {name} ({at})"
    if pin["rule"] != "above":
        raise ValueError(f"hud-pins.json: unknown rule {pin['rule']!r}")
    anchor = pin_find(census, pin["anchor"])
    if anchor is not None:
        gap = anchor[1] - r[3]
        over = min(r[2], anchor[2]) - max(r[0], anchor[0])
        if gap < -2 or gap > pin["maxGap"] * h or over <= 0:
            beside = r[0] - anchor[2]
            if pin.get("orBeside") and -2 <= beside <= pin["maxGap"] * h and abs(r[3] - anchor[3]) <= 4:
                return "ok", f"beside {pin['anchor'].split('/')[-1]}, {beside:.0f} px right of it, bottoms level ({at})"
            left = anchor[0] - r[2]
            if pin.get("orLeftOf") and -2 <= left <= pin["maxGap"] * h and r[3] >= anchor[3] - 4 and r[1] < anchor[3]:
                level = "bottoms level" if abs(r[3] - anchor[3]) <= 4 else f"its bottom {r[3] - anchor[3]:.0f} px lower"
                return "ok", f"left of {pin['anchor'].split('/')[-1]}, {left:.0f} px from it, {level} ({at})"
            return "broken", (f"bottom edge {gap:.0f} px above {pin['anchor'].split('/')[-1]}'s top edge (0 to "
                              f"{pin['maxGap'] * h:.0f} px), {max(over, 0):.0f} px of its width shared ({at})")
        return "ok", f"{gap:.0f} px above {pin['anchor'].split('/')[-1]} ({at})"
    region = pin["region"]
    problems = []
    if r[3] < region["minBottom"] * h:
        problems.append(f"bottom edge at {r[3]:.0f} px, above {region['minBottom'] * h:.0f}")
    centre = (r[0] + r[2]) / 2
    if "centerXMin" in region and not region["centerXMin"] * w <= centre <= region["centerXMax"] * w:
        problems.append(f"centre at x {centre:.0f}, outside {region['centerXMin'] * w:.0f}..{region['centerXMax'] * w:.0f}")
    if "minRight" in region and r[2] < region["minRight"] * w:
        problems.append(f"right edge at {r[2]:.0f} px, left of {region['minRight'] * w:.0f}")
    where = f"{pin['anchor'].split('/')[-1]} not on screen, so its region"
    if problems:
        return "broken", f"{where}: {'; '.join(problems)} ({at})"
    return "ok", f"{where} ({at})"


def covered_by_window(census: dict, pin: dict) -> str | None:
    """What hides a pin the game itself hides by design (hud-pins.json `coveredBy`), or None. w2185: in the docked layout
    the building hover card is not drawn while a docked window overlaps its place (HoverCardFit.Covered), so a docked
    census with a building selected never shows it; the pin counts as covered when the dock's window reaches into the
    card's place (x from xMin x W, y down to yMax x H). It is measured where it shows: pinned_lines asks for another
    census of the same run that measures it."""
    rules = pin.get("coveredBy") or []
    for rule in rules if isinstance(rules, list) else [rules]:
        hidden = covered_by_rule(census, rule) if layout_of(census) == rule["layout"] else None
        if hidden:
            return hidden
    return None


def covered_by_rule(census: dict, rule: dict) -> str | None:
    """One `coveredBy` rule of a pin (a pin may carry a list, one per layout: w2184)."""
    w, h = screen_size(census.get("screen"), [0, 0])
    if rule.get("beside"):
        return covered_beside(census, rule, w)
    if rule.get("above"):
        return covered_above(census, rule, h)
    window = find(census, rule["window"])
    if window is None or window[2] <= rule["xMin"] * w or window[1] >= rule["yMax"] * h:
        return None
    return (f"under the docked window at {round(window[0])},{round(window[1])} {round(window[2] - window[0])}x"
            f"{round(window[3] - window[1])}, by design: {rule['why']}")


def covered_beside(census: dict, rule: dict, w: float) -> str | None:
    """w2651, the classic layout with the inventory rail up: the card stands just left of the rail (`beside`), in a band
    `width` x W wide, and the game hides it while an open window overlaps it (HoverCardFit.HideUnderAWindow, w1544), so
    a census with Crafting or a building's window beside the rail does not show it. Covered when a window matching one
    of `windows` (openedPanels-style globs, "*EntityPanel" for every structure panel) reaches into that band."""
    rail = find(census, rule["beside"])
    if rail is None:
        return None
    lo, hi = rail[0] - rule["width"] * w, rail[0]
    groups: dict[str, list] = {}
    for e in census["elements"]:
        prefix = opened_prefix(e["path"], rule["windows"])
        r = e.get("visible") or e["rect"]
        if prefix and area(r) > 0:
            groups.setdefault(prefix, []).append(r)
    for prefix, rects in sorted(groups.items()):
        r = union(rects)
        if r[2] > lo + 2 and r[0] < hi - 2:
            return (f"under {prefix.split('/')[-1]} at {round(r[0])},{round(r[1])} {round(r[2] - r[0])}x"
                    f"{round(r[3] - r[1])}, beside {rule['beside'].split('/')[-1]}, by design: {rule['why']}")
    return None


def covered_above(census: dict, rule: dict, h: float) -> str | None:
    """w2184, the classic layout with the rail closed: the card stands just above `above` (the minimap) and the game hides
    it while an open window overlaps it (HoverCardFit.HideUnderAWindow, w1544), so a 1280x800 census with a building's
    window open over the minimap's columns does not show it. Covered when a window matching one of `windows` reaches into
    the anchor's columns and down into the band `reach` x H tall above the anchor's top, the least the card fills."""
    anchor = find(census, rule["above"])
    if anchor is None:
        return None
    top = anchor[1] - rule["reach"] * h
    groups: dict[str, list] = {}
    for e in census["elements"]:
        prefix = opened_prefix(e["path"], rule["windows"])
        r = e.get("visible") or e["rect"]
        if prefix and area(r) > 0:
            groups.setdefault(prefix, []).append(r)
    for prefix, rects in sorted(groups.items()):
        r = union(rects)
        if r[2] > anchor[0] + 2 and r[0] < anchor[2] - 2 and r[3] > top + 2 and r[1] < anchor[1] - 2:
            return (f"under {prefix.split('/')[-1]} at {round(r[0])},{round(r[1])} {round(r[2] - r[0])}x"
                    f"{round(r[3] - r[1])}, over the card's place above {rule['above'].split('/')[-1]}, by design: "
                    f"{rule['why']}")
    return None


def pinned_lines(censuses: list[tuple[str, dict]], spec: dict, how: str) -> tuple[list[str], int]:
    """The `Pinned:` line and one line per broken or missing pin, and the number broken."""
    pins = spec.get("pins", [])
    states = [f"{int((c.get('screen') or [0, 0])[0])}x{int((c.get('screen') or [0, 0])[1])} {layout_of(c)}" for _, c in censuses]
    broken, missing, covered, skipped, title, details = 0, 0, 0, 0, 0, []
    verdicts = [[pin_check(census, pin) for pin in pins] for _, census in censuses]
    measured = {pin["name"] for row in verdicts for pin, (v, _) in zip(pins, row) if v in ("ok", "broken")}
    for (name, census), state, row in zip(censuses, states, verdicts):
        for pin, (verdict, what) in zip(pins, row):
            if verdict == "covered" and pin["name"] not in measured:
                verdict, what = "not shown", f"{what}; and no other census measures it"
            if verdict == "not applied":
                skipped += 1
            if verdict == "title screen":
                title += 1
            if verdict == "covered":
                covered += 1
                details.append(f"  COVERED {state} ({name}): {pin['name']}: {what}")
            if verdict == "broken":
                broken += 1
                details.append(f"  BROKEN {state} ({name}): {pin['name']} (GamePanels/{pin['element']}): {what}; it belongs "
                               f"{pin['where']}. {pin['who'][-1]}")
            elif verdict == "not shown":
                missing += 1
                details.append(f"  NOT SHOWN {state} ({name}): {pin['name']}: take the census with it up"
                               + (f" ({what})" if "no other census" in what else ""))
    hidden = f", {covered} covered by a window by design" if covered else ""
    toggles = sorted({t for _, c in censuses for t in (c.get("features") or [])})
    if skipped:
        hidden += (f", {skipped} not applied (their 'when': the layout, an element up or not, toggles on: "
                   f"{', '.join(toggles) or 'none'})")
    if title:
        hidden += f", {title} on the title screen (no game, so no HUD pin applies)"
    head = (f"Pinned: {len(pins)} pin(s) in {len(censuses)} census(es) ({', '.join(states)}): {broken} broken, {missing} "
            f"not shown{hidden} ({how}, hud-pins.json: {', '.join(p['name'] for p in pins)})")
    return [head] + details, broken


# ---------------------------------------------------------------------------------------------------------------
# options (w1429)


def is_named(path: str, named: list[str]) -> bool:
    """The object is one the person named, or inside one: a --named fragment matches whole path segments
    ("BlueprintActionBar/SaveNewBlueprint" matches ".../BlueprintActionBar/SaveNewBlueprint/Label", not
    ".../BlueprintActionBar"). An ancestor of a named object is not named: when the whole block moved together, its
    siblings moved too."""
    padded = "/" + path.strip("/") + "/"
    return any("/" + n.strip("/") + "/" in padded for n in named if n.strip("/"))


def option_check(base: dict, after: dict, named: list[str], spec: dict | None = None, move_px: float = 4.0) -> dict:
    """One option still's census against master's on the same screen and layout: what moved that the person did not
    name. Returns {"screen", "unnamed": [line text], "named": [line text]}. Every moved part (moves(): the largest object
    that moved as one) and every gone block outside the named fragments is unnamed; so is a pin of hud-pins.json the
    option breaks while master keeps it, unless its element is named."""
    result = moves(base, after, move_px)
    unnamed, ok = [], []
    for block in result["moved"]:
        for part in block["parts"]:
            text = f"{under_canvas(part['path'])}: {shift(part['delta'])}"
            (ok if is_named(part["path"], named) else unnamed).append(text)
    for path in result["gone"]:
        (ok if is_named(path, named) else unnamed).append(f"{under_canvas(path)}: gone from the screen")
    for pin in (spec or {}).get("pins", []):
        if pin_check(after, pin)[0] == "broken" and pin_check(base, pin)[0] != "broken"                 and not any(n.strip("/").split("/")[-1] == pin["element"] or pin["element"] in n for n in named):
            unnamed.append(f"pin {pin['name']} broken: it belongs {pin['where']}")
    return {"screen": result["screen"], "unnamed": unnamed, "named": ok}


def option_lines(options: dict[str, list[dict]], named: list[str], how: str) -> tuple[list[str], int]:
    """The `Options:` line and one line per option and screen, and the number of options OUT."""
    out = [name for name, checks in options.items() if any(c["unnamed"] for c in checks)]
    lines = [f"Options: {len(options)} option(s), {len(options) - len(out)} keep every element the person did not name in "
             f"place, {len(out)} OUT ({', '.join(out) or 'none'}) ({how}, each against master on the same screen; named: "
             f"{', '.join(named) or 'nothing'})"]
    for name, checks in options.items():
        for c in checks:
            if c["unnamed"]:
                for text in c["unnamed"]:
                    lines.append(f"- {name} {c['screen']}: OUT, moves what the person did not name: {text}")
            else:
                moved = f"; named moved: {'; '.join(c['named'])}" if c["named"] else ""
                lines.append(f"- {name} {c['screen']}: keeps every unnamed element in place{moved}")
    if out:
        lines.append("  An option that moves an element the person did not name is never offered (w1429: Ben, \"getting "
                     "extremely worried you guys moved the fucking station controls panel when i told you not to twelve "
                     "times\"). Drop it; when the named change does not fit without moving something, report the conflict "
                     "and offer only options that keep it in place, or ask.")
    return lines, len(out)


# ---------------------------------------------------------------------------------------------------------------
# clusters


def find(census: dict, name: str, leave_out: tuple = ()):
    """The union of the visible rects of everything at or under the object named `name` (a name or a path tail).
    `leave_out`: names of parts that do not count (any element with one of them as a path segment is skipped)."""
    name = name.strip("/")
    hits = [e.get("visible") or e["rect"] for e in census["elements"]
            if (e["path"] == name or e["path"].endswith("/" + name) or ("/" + name + "/") in ("/" + e["path"] + "/"))
            and not (leave_out and set(e["path"].split("/")) & set(leave_out))]
    hits = [r for r in hits if area(r) > 0]
    return union(hits) if hits else None


def cluster_edges(census: dict, spec: dict) -> dict:
    """{cluster: {"anchor": rect, "members": {name: {"left","right","top","bottom","gapLeft","gapAbove"}}}}."""
    out = {}
    for cluster in spec.get("clusters", []):
        anchor = find(census, cluster["anchor"])
        members = {}
        for name in cluster["members"]:
            r = find(census, name)
            if r is None or anchor is None:
                members[name] = None
                continue
            members[name] = {
                "left": r[0] - anchor[0], "right": r[2] - anchor[2], "top": r[1] - anchor[1], "bottom": r[3] - anchor[3],
                "gapLeft": anchor[0] - r[2], "gapAbove": anchor[1] - r[3],
            }
        out[cluster["name"]] = {"anchor": anchor, "members": members,
                                "edges": cluster.get("edges", ["left", "right", "top", "bottom"])}
    return out


def drift(before: dict, after: dict, tolerance: float) -> tuple[float, list[str]]:
    """The largest edge change between two cluster_edges results, and one line per change over tolerance."""
    worst, lines = 0.0, []
    for name, b in before.items():
        a = after.get(name)
        if a is None:
            continue
        if b["anchor"] and a["anchor"]:
            for i, edge in enumerate(("left", "top", "right", "bottom")):
                d = a["anchor"][i] - b["anchor"][i]
                worst = max(worst, abs(d))
                if abs(d) > tolerance:
                    lines.append(f"{name}: the anchor's {edge} edge moved {d:+.0f} px on screen")
        for member, mb in b["members"].items():
            ma = a["members"].get(member)
            if (mb is None) != (ma is None):
                lines.append(f"{name}: {member} {'appeared' if mb is None else 'is gone'}")
                continue
            if mb is None:
                continue
            for edge in b.get("edges", ("left", "right", "top", "bottom")):
                d = ma[edge] - mb[edge]
                worst = max(worst, abs(d))
                if abs(d) > tolerance:
                    lines.append(f"{name}: {member}'s {edge} edge moved {d:+.0f} px against the anchor "
                                 f"(gap left of the anchor {mb['gapLeft']:.0f} -> {ma['gapLeft']:.0f} px)")
    return worst, lines


# ---------------------------------------------------------------------------------------------------------------
# style


def rgba(hex_colour: str):
    h = hex_colour.lstrip("#")
    h = (h + "FF")[:8] if len(h) == 6 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))


def lab(rgb):
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(float(v)) for v in rgb[:3])
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def delta_e(a, b) -> float:
    return math.dist(lab(a), lab(b))


def panels(census: dict, min_share: float = 0.02) -> list[dict]:
    """Every drawn panel at least `min_share` of the screen, in census order. Same-path twins are all kept (w3585: the
    planner's Units and Recipes switches are each two `Pill/Panel`s at one path, one chosen and one not; a dict keyed by
    path kept the last of each, and the two censuses list them in a different order, so the chosen pill on the branch
    was measured against the unchosen one on master: delta E 27.8 for the same pills in the same states)."""
    w, h = screen_size(census.get("screen"), [1, 1])
    out = []
    for e in census["elements"]:
        if e.get("kind") not in ("Image", "RawImage") or e.get("alpha", 0) < 0.1 or e.get("maskOnly")                 or any(i in e["path"] for i in IGNORE):
            continue
        if area(e.get("visible") or e["rect"]) < min_share * w * h:
            continue
        out.append(e)
    return out


def by_path(found: list[dict]) -> dict:
    out: dict[str, list] = {}
    for e in found:
        out.setdefault(e["path"], []).append(e)
    return out


def window_origin(census: dict | None, path: str, cache: dict | None = None) -> tuple[float, float]:
    """The top-left of the window an element sits in: the largest element of its block (block depth 2, GamePanels/X) in
    that census. Clones are placed from it, so a window that moved moves this point with them (w3919)."""
    if census is None:
        return 0.0, 0.0
    block = block_of(path, 2)
    key = (id(census), block)
    if cache is not None and key in cache:
        return cache[key]
    inside = [x for x in census.get("elements", []) if x["path"] == block or x["path"].startswith(block + "/")]
    found = (0.0, 0.0)
    if inside:
        r = max(inside, key=lambda x: area(x.get("visible") or x["rect"]))["rect"]
        found = (r[0], r[1])
    if cache is not None:
        cache[key] = found
    return found


def row_name(e: dict, census: dict | None, cache: dict | None = None) -> str | None:
    """The name text of the pooled list row `e` belongs to, or None. The row is the deepest element at e's own path or
    one of its parents (within its window) that is one of several clones at that path, contains e's centre and holds
    text under it: e itself for a row's background (`Rows/Row`), its parent row for the row's colour strip
    (`Rows/Row/Group`). Its name is the text of a child whose name says `Name`, else its first text in reading order.

    w4412: the Station Grid window grew to show two rows it had scrolled away, and pairing its rows by place met a
    shown-before row with a new one: delta E 33.7/13.8/50.3 on `Rows/Row/Group` for strips whose colour had not
    changed (Heat Exchanger and Radiator #00D8FF, Spawner Chest #2178C6 were the new rows)."""
    if census is None:
        return None
    key = (id(census), e["path"], tuple(e["rect"]))
    if cache is not None and ("row", key) in cache:
        return cache[("row", key)]
    index = cache.get(("paths", id(census))) if cache is not None else None
    if index is None:
        # {path: elements} and the texts, once per census: a tour census holds thousands of elements.
        at: dict[str, list] = {}
        for x in census.get("elements", []):
            at.setdefault(x["path"], []).append(x)
        index = (at, [x for x in census.get("elements", []) if x.get("text")])
        if cache is not None:
            cache[("paths", id(census))] = index
    at, all_texts = index
    r = e.get("visible") or e["rect"]
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2

    def holds(box, x, y):
        return box[0] - 0.5 <= x <= box[2] + 0.5 and box[1] - 0.5 <= y <= box[3] + 0.5
    parts = e["path"].split("/")
    stop = len(block_of(e["path"], 2).split("/"))
    found = None
    for n in range(len(parts), stop, -1):
        q = "/".join(parts[:n])
        clones = at.get(q, [])
        roots = [x for x in clones if holds(x["rect"], cx, cy)]
        if not roots or len(clones) < 2:
            continue
        root = min(roots, key=lambda x: area(x["rect"]))["rect"]
        texts = [x for x in all_texts if x["path"].startswith(q + "/")
                 and holds(root, (x["rect"][0] + x["rect"][2]) / 2, (x["rect"][1] + x["rect"][3]) / 2)]
        if texts:
            named = [x for x in texts if "name" in x["path"].rsplit("/", 1)[-1].lower()]
            found = min(named or texts, key=lambda x: (round(x["rect"][1] / 4), x["rect"][0]))["text"].strip() or None
            break
    if cache is not None:
        cache[("row", key)] = found
    return found


NOT_SHOWN = {"not shown": True}  # twin(): a pooled row whose name the other census does not show


def twin(e: dict, cands: list[dict] | None, mine: list[dict] | None = None, here: dict | None = None,
         there: dict | None = None, cache: dict | None = None):
    """The element of `cands` (the same path in the other census) that is `e`. A unique path pairs by path. Clones that
    share a path (a row of `Pill/Panel`s) pair by their `sibling` index when both censuses carry one, else by their
    rank in reading order inside the window (`mine`: e's own clones in `here`; `cands`' window in `there`), else, when
    the two censuses hold a different number of them, by the largest overlap, then the nearest centre, measured from
    each window's top-left. None when the other census has nothing at that path (a new element); NOT_SHOWN for a
    pooled list row (row_name()) whose name the other census does not show, all names known and unique on both sides.

    w3919: the Connector window moved 204 px left and 52 px down at 1280x800 classic (a row it gained no longer fit its
    column), and pairing by screen overlap met the chosen (teal) pill with an unchosen one: delta E 27.8 for pills
    whose tint was delta E 0.0 on the same art. The census lists clones in no set order (DeckTour.cs collects them with
    FindObjectsSortMode.None, w3585), so the order has to come from where they stand in their window."""
    if not cands:
        return None
    if e.get("sibling") is not None:
        same = [c for c in cands if c.get("sibling") == e["sibling"]]
        if same:
            return same[0]
    if len(cands) == 1 and (mine is None or len(mine) <= 1):
        return cands[0]
    # Pooled list rows pair by their name text when every row on both sides has one and no two share it (w4412): a
    # list that shows more rows than before reorders by place. A name the other side does not show is a row it did not
    # show: no twin, rather than the row that stands in its place.
    name = row_name(e, here, cache)
    if name and mine:
        ours = [row_name(x, here, cache) for x in mine]
        theirs = [row_name(c, there, cache) for c in cands]
        if all(ours) and all(theirs) and len(set(ours)) == len(ours) and len(set(theirs)) == len(theirs):
            same = [c for c, t in zip(cands, theirs) if t == name]
            return same[0] if same else NOT_SHOWN
    ox, oy = window_origin(here, e["path"], cache)
    tx, ty = window_origin(there, e["path"], cache)

    def rel(x, dx, dy):
        r = x.get("visible") or x["rect"]
        return [r[0] - dx, r[1] - dy, r[2] - dx, r[3] - dy]

    def reading(xs, dx, dy):
        # rows 4 px apart or more are rows; within a row, left to right
        return sorted(xs, key=lambda x: (round(rel(x, dx, dy)[1] / 4), rel(x, dx, dy)[0]))
    if mine and len(mine) == len(cands):
        ours = reading(mine, ox, oy)
        at = [i for i, x in enumerate(ours) if x["rect"] == e["rect"]]
        if at:
            return reading(cands, tx, ty)[at[0]]
    rect = rel(e, ox, oy)
    centre = ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2)

    def score(c):
        r = rel(c, tx, ty)
        return (-area(inter(rect, r)), math.dist(centre, ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)))
    return min(cands, key=score)


def changed_panels(before: dict | None, after: dict, touched: list[str] | None = None) -> list[dict]:
    """Panels that are new or changed colour, alpha or art since `before`, plus every panel whose path contains one
    of the `touched` fragments (the windows the change is about), changed or not."""
    pa = panels(after)
    # A panel the change names is measured whatever its size (w3050: the craft queue's slots are each under the 2 %
    # share, so `--touched CraftQueuePanels` printed "no --touched panel is open" with the queue on screen).
    forced = [dict(e, why="touched") for e in panels(after, min_share=0)
              if any(t.lower() in e["path"].lower() for t in touched or [])]
    if before is None:
        return forced
    pb, mine, cache = by_path(panels(before)), by_path(pa), {}
    result = []
    for e in pa:
        old = twin(e, pb.get(e["path"]), mine.get(e["path"]), after, before, cache)
        if old is NOT_SHOWN:
            # A row the list did not show before (w4412): content of a pooled list, nothing on master to measure.
            continue
        if old is None:
            result.append(dict(e, why="new"))
            continue
        if old.get("sprite") != e.get("sprite") or abs(old.get("alpha", 1) - e.get("alpha", 1)) > 0.05 or \
                delta_e(rgba(old["color"]), rgba(e["color"])) > 2:
            result.append(dict(e, why=f"was {old['color']} alpha {old.get('alpha', 1):.2f} sprite '{old.get('sprite', '')}'"))
    seen = {(e["path"], tuple(e["rect"])) for e in result}
    return result + [e for e in forced if (e["path"], tuple(e["rect"])) not in seen]


def reference(census: dict, fragment: str):
    """The largest panel whose path contains the fragment, at any size (w3050: the craft queue's slots are under 0.5 % of
    the screen, so `--ref CraftQueuePanels` found nothing; the largest match is the same whenever a big one exists)."""
    cands = [e for e in panels(census, 0) if fragment.lower() in e["path"].lower()]
    return max(cands, key=lambda e: area(e.get("visible") or e["rect"])) if cands else None


def sample(shot, rect):
    """The panel's most common colour in a screenshot inside a rect (fills()'s first), or None."""
    found = fills(shot, rect)
    return found[0] if found else None


def fills(shot, rect, share: float = 0.6, near: int = 8, seeds: int = 8):
    """The panel's own colours in a screenshot inside a rect (image pixels, top-left origin): the most common colour (the
    mean of the largest bucket of pixels that agree within 8 levels a channel), which is the window's fill wherever its
    rows and text sit, then every other bucket at least `share` of its size, largest first. w1475: the median pixel moved
    with the content, so two new rows in the Station Grid window read delta E 12.1 against its before at 1280x800 while
    its fill was #133754 against #123654 (delta E 0.8). w3237: the Information window has two fills of nearly equal
    area, its panel (44,82,108) and its row cards (18,52,76); one crop had more card pixels and the other more panel
    pixels, so the largest bucket flipped and a window that only moved read delta E 12.6 against its before at 1280x800
    (0.4 and 0.5 fill for fill). style() compares every near-tie fill with the reference's and keeps the closest pair.

    w4223: the Cargo Hold's Auto-Sort switch (25x17 px at 1280x800 classic) read delta E 62.2 against its unchanged self
    (same rect, colour and mean pixel within 3 levels). A 4x downscale left 24 blended pixels, and an 8-level grid
    bucket splits a colour that sits on its edge, so a 2-level shift moved the largest bucket. So a crop is downscaled
    only down to about 4096 pixels, and each of the largest buckets is a seed: its colour is re-centred on every pixel
    within `near` levels a channel of it (wherever the grid edges fall), seeds that land on one colour merge, and the
    colours are ranked by those counts."""
    try:
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        # w807: a bare "ModuleNotFoundError: No module named 'PIL'" cost a turn on a Mac with no Pillow anywhere.
        raise SystemExit("ui_layout.py needs Pillow to sample --shot/--ref-shot: python3 -m venv <your temp dir>/pil && "
                         "<your temp dir>/pil/bin/pip install pillow, then run this script with <your temp dir>/pil/bin/python")
    with Image.open(shot) as image:
        x0, y0, x1, y1 = (int(round(v)) for v in rect)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(image.width, x1), min(image.height, y1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return []
        crop = image.convert("RGB").crop((x0, y0, x1, y1))
        step = max(1, int(((x1 - x0) * (y1 - y0) / 4096) ** 0.5))
        if step > 1:
            crop = crop.resize((max(1, (x1 - x0) // step), max(1, (y1 - y0) // step)))
        pixels = list(crop.getdata())
    buckets: dict[tuple, list] = {}
    for p in pixels:
        buckets.setdefault((p[0] >> 3, p[1] >> 3, p[2] >> 3), []).append(p)

    def mean(xs):
        return tuple(sum(c[i] for c in xs) / len(xs) for i in range(3))
    found: list[tuple[tuple, int]] = []
    for seed in sorted(buckets.values(), key=len, reverse=True)[:seeds]:
        colour, members = mean(seed), seed
        for _ in range(3):
            close = [p for p in pixels if max(abs(p[i] - colour[i]) for i in range(3)) <= near]
            if not close:
                break
            colour, members = mean(close), close
        if not any(max(abs(c[i] - colour[i]) for i in range(3)) <= near for c, _ in found):
            found.append((colour, len(members)))
    found.sort(key=lambda f: -f[1])
    return [tuple(round(v) for v in c) for c, n in found if n >= share * found[0][1]]


def fill_distance(mine: list, theirs: list) -> float:
    """How far two panels' fills (fills(), largest first) are apart: each side's largest fill against its nearest fill
    on the other side, the larger of the two. A near-tie that swapped places still reads 0 (w3237), and a second colour
    both share cannot hide a changed main one (w4223: an on switch, green track and white knob, against an off one, grey
    track and the same knob, read 0 when every pair counted)."""
    if not mine or not theirs:
        return float("nan")
    return max(min(delta_e(mine[0], b) for b in theirs), min(delta_e(a, theirs[0]) for a in mine))


def style(before: dict | None, after: dict, ref_fragment: str, shot=None, ref_shot=None, ref_census: dict | None = None,
          touched_fragments: list[str] | None = None, max_delta: float = 10.0,
          max_alpha: float = 0.2, animated: list[str] | None = None) -> tuple[list[str], list[str]]:
    """(one summary per checked panel, failures). The reference panel comes from ref_census (a census with the
    classic panel open), else before, else after."""
    ref = ref_from = None
    for census in (ref_census, before, after):
        if census is not None and ref is None:
            ref = reference(census, ref_fragment)
            ref_from = census
    touched = changed_panels(before, after, touched_fragments)
    summaries, failures = [], []
    if not touched:
        return ["no panel changed colour, alpha or art" + (" and no --touched panel is open" if touched_fragments else "")], []
    if ref is None:
        return [], [f"no reference panel matching '{ref_fragment}' in the census: open the classic panel too, or pass --ref"]
    base = ref
    # A touched panel that did not change is measured against its own look in the reference census (w3050: with
    # `--ref CraftQueuePanels` every slot image was compared with the queue's largest image, its progress fill,
    # delta E 52.6 for the same art as master).
    own = by_path(panels(ref_from, min_share=0)) if ref_from is not after else {}
    clones, cache = by_path(panels(after, min_share=0)), {}
    # Clones share a path, so a list's item icons differ path for path: art the reference census already draws at that
    # path is content, not a new look.
    drawn = {(x["path"], x.get("sprite") or "") for x in ref_from.get("elements", [])} if own else set()
    for e in touched:
        # w4288: an element in hud-clusters.json `animated` pulses on the clock (the storage gauge's CellGlow1, alpha 0.04
        # to 0.55): two stills catch it at two phases, so its look is not measured (PR #3665: delta E 44.8 for a glow the
        # change never touched).
        if any(path_has(e["path"], pat) for pat in animated or []):
            summaries.append(f"{short(e['path'])}: animated (hud-clusters.json `animated`), not measured")
            continue
        # The reference itself, in the same census: nothing to compare. The same panel taken from the before (or
        # --ref-census) census is its own look on master, which is the reference a spacing or layout change wants
        # (w1418: `--touched Tooltip(Clone) --ref Tooltip(Clone)` printed "Style: nothing checked").
        if e["path"] == base["path"] and ref_from is after:
            continue
        name = short(e["path"])
        ref = base
        if e["why"] == "touched" and own:
            ref = twin(e, own.get(e["path"]), clones.get(e["path"]), after, ref_from, cache)
            if ref is NOT_SHOWN:
                summaries.append(f"{name} (touched): row '{row_name(e, after, cache)}' not shown before, not measured")
                continue
            if ref is None:
                # w3585: the planner's new Table/Graph switch (`View/Pill/Panel`) has no twin on master, and the window's
                # fill is no measure of a pill (delta E 36.7, its chosen mark 79.1): say so rather than fail on it.
                summaries.append(f"{name} (touched): new, no twin before, not measured")
                continue
        da = e.get("alpha", 1) - ref.get("alpha", 1)
        if shot and ref_shot:
            mine, theirs = fills(shot, e.get("visible") or e["rect"]), fills(ref_shot, ref.get("visible") or ref["rect"])
            de = fill_distance(mine, theirs)
            how = "on screen"
        else:
            de = delta_e(rgba(e["color"]), rgba(ref["color"]))
            how = "tint"
        art = "same art" if (e.get("sprite") or "") == (ref.get("sprite") or "") else \
            f"art '{e.get('sprite') or 'flat fill'}' vs '{ref.get('sprite') or 'flat fill'}'"
        summaries.append(f"{name} ({e['why']}) vs {short(ref['path'])}: delta E {de:.1f} ({how}), alpha "
                         f"{e.get('alpha', 1):.2f} vs {ref.get('alpha', 1):.2f}, {art}")
        if de > max_delta:
            failures.append(f"{name}: delta E {de:.1f} against the reference panel (> {max_delta:.0f})")
        if art == "same art" and abs(da) > max_alpha:
            failures.append(f"{name}: alpha {e.get('alpha', 1):.2f} against the reference's {ref.get('alpha', 1):.2f} "
                            f"({'more opaque' if da > 0 else 'more see-through'} than the game's panels)")
        if art != "same art" and ref is not base and (e["path"], e.get("sprite") or "") in drawn:
            summaries[-1] += " (that art is drawn at this path before too: content)"
        elif art != "same art" and not (shot and ref_shot):
            failures.append(f"{name}: {art}: compare the screenshots (--shot/--ref-shot) or reuse the reference's sprite")
    return summaries, failures


# ---------------------------------------------------------------------------------------------------------------
# shape: what a player calls obviously broken (w1396)
#
# Ben, 2026-10-16, on stills two workers and an orchestrator had passed: "the light panel is really messed up obviously"
# (w1386: the Light Structure's On/Off switch drawn as a 485x23 bar in the Deck dock, the 1920 panel mostly empty) and
# "looks terrible. you can do better" (w1296: a narrow "Content removed" dialog holding a dense block of text). Every
# other check compares two censuses; these judge one, the way a player looks at it.

STRETCH_RATIO = 2.0     # drawn aspect over the sprite's own aspect (or its inverse) at which a Simple image reads as stretched
# A small icon reads as squashed well before 2x (Ben, 2026-10-26, w2102: "the overdriver bonus and production icons are
# stretched": the docked Station Grid's square bonus icons drawn 34x20 px, 1.67x, which STRETCH_RATIO passed).
ICON_STRETCH_RATIO = 1.4
ICON_MAX_SIDE = 48      # screen px: an image whose longer side is at most this is judged as an icon
# A window whose content covers under SPARSE_SHARE of it AND leaves one empty rectangle of HOLE_SHARE or more reads as mostly
# empty, its content crammed into a corner. Coverage alone does not tell (w1396, the w1386 tour's 1920x1080 censuses: the Cargo
# Hold, which looks fine, 24 % covered with a 25 % hole; the Light Structure 30 % with a 37 % hole; the broken stacked circuit
# blocks 28 % with 49 %).
SPARSE_SHARE = 0.40
HOLE_SHARE = 0.35
CONTENT_PAD = 4.0       # px of breathing room counted as filled around each piece of content (scaled to 1080 lines)
WALL_LINES = 8          # a text of this many lines or more ...
# What draws pixels: a hit area or other custom Graphic (`HeaderHitArea`) is a raycast target a player never sees.
DRAWN = re.compile(r"^(Image|RawImage|TextMeshProUGUI|TextMeshPro|Text|TMP_SubMeshUI)$")
WALL_WIDTH = 0.40       # ... in a box narrower than this share of the screen reads as a wall of text


def sprite_sizes(repo: str | Path | None) -> dict:
    """{sprite name: (w, h, has 9-slice border)} for every single-sprite PNG under <repo>/Assets, read from the PNG header and
    its .meta (spriteMode 1). For censuses without the `spriteSize` field (Deck tours before w1396)."""
    found: dict[str, tuple[int, int, bool]] = {}
    ambiguous: set[str] = set()
    if not repo:
        return found
    for png in Path(repo, "Assets").rglob("*.png"):
        meta = png.with_name(png.name + ".meta")
        try:
            head = png.open("rb").read(24)
            text = meta.read_text(encoding="utf-8", errors="replace") if meta.exists() else ""
        except OSError:
            continue
        if head[:8] != b"\x89PNG\r\n\x1a\n" or not re.search(r"^\s*spriteMode: 1\s*$", text, re.MULTILINE):
            continue
        border = re.search(r"spriteBorder: \{x: ([\d.]+), y: ([\d.]+), z: ([\d.]+), w: ([\d.]+)\}", text)
        sliced = bool(border) and any(float(v) > 0 for v in border.groups())
        size = (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big"), sliced)
        if found.get(png.stem, size) != size:
            ambiguous.add(png.stem)  # two sprites of one name and different shapes (three arrow.png): which one is drawn is unknown
        found.setdefault(png.stem, size)
    return {k: v for k, v in found.items() if k not in ambiguous}


SPRITE_FILES = (".png", ".psd", ".tga")


def invisible_sprites(repo: str | Path | None, names) -> set[str]:
    """The sprite names among `names` whose image under <repo>/Assets has every pixel fully transparent (alpha 0): a hit
    area that draws nothing (w1468: `Assets/Art/UI/UI2/transparent-block.psd`, 512x512, the tile behind the game's
    TabSettingsButton and MainMenuButton). A name with several files counts only when all of them are transparent. Needs
    Pillow; without it, or without a repo, nothing is skipped."""
    wanted = {n for n in names if n}
    if not repo or not wanted:
        return set()
    try:
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        return set()
    verdict: dict[str, bool] = {}
    for path in Path(repo, "Assets").rglob("*"):
        if path.suffix.lower() not in SPRITE_FILES or path.stem not in wanted:
            continue
        try:
            with Image.open(path) as im:
                clear = im.convert("RGBA").getchannel("A").getextrema()[1] == 0
        except (OSError, ValueError):
            clear = False
        verdict[path.stem] = verdict.get(path.stem, True) and clear
    return {n for n, clear in verdict.items() if clear}


def glyph_box(e: dict):
    """Where a text's glyphs are drawn: the census `textRect`, else an estimate from its string and box (left-aligned, a
    character about 0.35 of the box's height wide and the glyphs 0.75 of it tall: measured on the w1386 1920x1080 still,
    "Light Structure", "On/Off" and "Light colour" drew 0.26-0.42 of their box height per character), flagged as estimated."""
    if e.get("textRect"):
        return e["textRect"], False
    r = e.get("visible") or e["rect"]
    text = (e.get("text") or "").strip()
    if not text:
        return None, True
    lines = max(1, e.get("lines") or 1)
    line_h = (r[3] - r[1]) / lines
    w = min(r[2] - r[0], 0.35 * line_h * max(len(t) for t in text.split("\n")) / (1 if lines == 1 else 1))
    top = r[1] + 0.125 * line_h
    return [r[0], top, r[0] + w, top + 0.75 * line_h * lines], True


def coverage(panel_rect, boxes, pad: float, cell: float = 2.0) -> tuple[float, float]:
    """The share of the panel's area that the padded boxes cover, and the share its largest empty rectangle takes (a grid of
    `cell` px; the rectangle by the histogram method)."""
    x0, y0, x1, y1 = panel_rect
    cols, rows = max(1, int((x1 - x0) / cell)), max(1, int((y1 - y0) / cell))
    hit = [bytearray(cols) for _ in range(rows)]
    for b in boxes:
        c0 = max(0, int((b[0] - pad - x0) / cell))
        c1 = min(cols, int(math.ceil((b[2] + pad - x0) / cell)))
        r0 = max(0, int((b[1] - pad - y0) / cell))
        r1 = min(rows, int(math.ceil((b[3] + pad - y0) / cell)))
        for r in range(r0, r1):
            hit[r][c0:c1] = b"\x01" * max(0, c1 - c0)
    covered = sum(sum(row) for row in hit) / float(cols * rows)
    best, heights = 0, [0] * cols
    for row in hit:
        heights = [0 if row[c] else heights[c] + 1 for c in range(cols)]
        stack: list[int] = []
        for c in range(cols + 1):
            h = heights[c] if c < cols else 0
            while stack and heights[stack[-1]] >= h:
                top = heights[stack.pop()]
                left = stack[-1] + 1 if stack else 0
                best = max(best, top * (c - left))
            stack.append(c)
    return covered, best / float(cols * rows)


DIALOG = re.compile(r"Dialog|Modal|Popup", re.IGNORECASE)


def window_root(path: str, patterns: list[str]) -> bool:
    """Whether an element is the background of a window or dialog the player reads as one: an `openedPanels` window
    (a structure panel, the dock, the hub) or a dialog (a component named *Dialog*, *Modal*, *Popup*), the element itself or
    one level under it (`CargoEntityPanel/MainPanel`). The HUD, hover cards, list rows and scroll viewports are not judged
    for emptiness: their ragged rows read as empty to a coverage count and are not (w1396 calibration)."""
    prefix = opened_prefix(path, patterns)
    if prefix is None:
        parts = path.split("/")
        hits = [i for i, part in enumerate(parts) if DIALOG.search(part)]
        if not hits:
            return False
        prefix = "/".join(parts[:hits[0] + 1])
    rest = path[len(prefix):].strip("/")
    return rest.count("/") == 0 and not re.search(r"viewport|scroll|content|row|item", rest, re.IGNORECASE)


def is_panel(e: dict, screen_px: float) -> bool:
    """A drawn background a player reads as a panel or dialog: an opaque-ish Image over 1.5 % and under 60 % of the screen."""
    if e.get("kind") != "Image" or e.get("maskOnly") or e.get("alpha", 1.0) < 0.3 or any(i in e["path"] for i in IGNORE):
        return False
    a = area(e.get("visible") or e["rect"])
    return 0.015 * screen_px <= a <= 0.6 * screen_px and not HOLLOW.search(e.get("sprite") or "")


def shape(census: dict, sprites: dict | None = None, patterns: list[str] | None = None,
          invisible: set[str] | None = None) -> dict:
    """One census judged on its own: stretched sprites, mostly empty windows and dialogs, walls of text (w1396).
    `invisible`: sprite names whose every pixel is transparent (`invisible_sprites`); they draw nothing, so they are never
    stretched (w1468: the game's `transparent-block`, the hit area of its tab and menu buttons, read 45 STRETCHED)."""
    invisible = invisible or set()
    if patterns is None:
        patterns = opened_patterns(json.loads(default_clusters().read_text(encoding="utf-8")))
    sw, sh = screen_size(census.get("screen"), [1920, 1080])
    screen_px = float(sw) * float(sh)
    sprites = sprites or {}
    out = {"stretched": [], "sparse": [], "walls": [], "unknown_sprites": set(), "estimated": False}
    elements = [e for e in census["elements"] if not any(i in e["path"] for i in IGNORE)]

    for e in elements:
        name = e.get("sprite") or ""
        # The aspect is the element's own rect: a mask clips what shows, not the shape the sprite is drawn at (w1486: the
        # Oracle shop's last row, cut in half by its scroll view, rect 43x43, visible 43x21, read STRETCHED on master too).
        # What shows still has to be big enough to judge.
        r, v = e["rect"], e.get("visible") or e["rect"]
        w, h = r[2] - r[0], r[3] - r[1]
        if (not name or e.get("maskOnly") or e.get("alpha", 1.0) < 0.25 or min(w, h) < 6 or name in invisible
                or min(v[2] - v[0], v[3] - v[1]) < 6):
            continue
        # A Slider's fill takes its rect from the slider's value (SLIDER_VALUE): a live progress bar caught early is a thin
        # sliver of its sprite, not a sprite drawn off its shape (w3099: a craft-queue slot's progress fill, sprite `fill`
        # 256x256 drawn 11x46 px at 1280x800 / 0.9, read STRETCHED on an alert-row change that never touched the queue).
        if SLIDER_VALUE.search(e["path"]):
            continue
        if e.get("preserveAspect") or e.get("imageType") == "Tiled":
            continue
        if e.get("spriteSize"):
            nat_w, nat_h = e["spriteSize"]
            sliced = any(v > 0 for v in e.get("spriteBorder") or [])
        elif name in sprites:
            nat_w, nat_h, sliced = sprites[name]
        else:
            out["unknown_sprites"].add(name)
            continue
        if sliced and e.get("imageType", "Sliced") == "Sliced":
            continue  # a 9-slice panel or pill is meant to stretch along its middle
        if not nat_w or not nat_h:
            continue
        ratio = (w / h) / (nat_w / nat_h)
        ratio = max(ratio, 1 / ratio)
        if ratio >= (ICON_STRETCH_RATIO if max(w, h) <= ICON_MAX_SIDE else STRETCH_RATIO):
            out["stretched"].append({"path": e["path"], "rect": r, "sprite": name, "native": [nat_w, nat_h],
                                     "ratio": ratio, "type": e.get("imageType", "type not in census")})

    panels_found = [e for e in elements if is_panel(e, screen_px) and window_root(e["path"], patterns)]
    pad = CONTENT_PAD * float(sh) / 1080.0
    for p in panels_found:
        pr = p.get("visible") or p["rect"]
        p_area = area(pr)
        boxes = []
        for e in elements:
            if e is p or not solid(e) or e.get("maskOnly") or not DRAWN.search(e.get("kind", "")):
                continue
            if above(e, p) is False:
                continue
            r = e.get("visible") or e["rect"]
            if "Text" in e.get("kind", ""):
                r, est = glyph_box(e)
                if r is None:
                    continue
                out["estimated"] |= est
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            # A frame or inner background as big as the panel is the panel, not what it holds; a picture (a RawImage: the
            # minimap, a preview) is content whatever its size.
            if not (pr[0] <= cx <= pr[2] and pr[1] <= cy <= pr[3]) or (area(r) >= 0.5 * p_area and e.get("kind") != "RawImage"):
                continue
            boxes.append(inter(r, pr))
        if not boxes:
            continue  # a backdrop with nothing on it (a dimmer, a frame), not a panel holding content
        share, hole = coverage(pr, boxes, pad)
        if share < SPARSE_SHARE and hole >= HOLE_SHARE:
            out["sparse"].append({"path": p["path"], "rect": pr, "share": share, "hole": hole, "pieces": len(boxes)})

    for e in elements:
        if "Text" not in e.get("kind", "") or not e.get("text"):
            continue
        lines = e.get("lines")
        if lines is None:
            continue
        r = e.get("textRect") or e.get("visible") or e["rect"]
        if lines >= WALL_LINES and (r[2] - r[0]) < WALL_WIDTH * float(sw):
            out["walls"].append({"path": e["path"], "rect": r, "lines": lines, "font": e.get("fontSize"),
                                 "width_share": (r[2] - r[0]) / float(sw)})
    texts = [e for e in elements if "Text" in e.get("kind", "")]
    out["lines_measured"] = not texts or any("lines" in e for e in texts)
    return out


def nested_sparse(found: list[dict]) -> list[dict]:
    """A sparse panel inside another sparse panel says the same thing twice: keep the outermost."""
    keep = []
    for f in found:
        if not any(g is not f and g["path"] != f["path"] and f["path"].startswith(g["path"] + "/") for g in found):
            keep.append(f)
    return keep


def shape_lines(results: list[tuple[str, dict]]) -> tuple[list[str], int]:
    stretched = sum(len(r["stretched"]) for _, r in results)
    sparse = sum(len(nested_sparse(r["sparse"])) for _, r in results)
    walls = sum(len(r["walls"]) for _, r in results)
    unknown = sorted(set().union(*(r["unknown_sprites"] for _, r in results))) if results else []
    estimated = any(r["estimated"] for _, r in results)
    lines_measured = all(r["lines_measured"] for _, r in results)
    head = (f"Shape: {stretched} stretched, {sparse} mostly empty, {walls} wall(s) of text over {len(results)} census(es) "
            f"(ui_layout.py shape: a sprite drawn {STRETCH_RATIO:g}x off its own aspect, an icon {ICON_STRETCH_RATIO:g}x, a window under "
            f"{SPARSE_SHARE * 100:.0f} % covered with one empty rectangle of {HOLE_SHARE * 100:.0f} % or more, {WALL_LINES}+ lines under {WALL_WIDTH * 100:.0f} % of the screen wide)")
    notes = []
    if estimated:
        notes.append("text glyphs estimated (no textRect in the census)")
    if not lines_measured:
        notes.append("walls of text not measured (no `lines` in the census)")
    if unknown:
        notes.append(f"{len(unknown)} sprite(s) of unknown size (give --repo or take the census with `spriteSize`)")
    if notes:
        head += "; " + "; ".join(notes)
    out = [head]
    for label, r in results:
        for s in r["stretched"]:
            out.append(f"  STRETCHED {label} {short(s['path'], 3)}: sprite {s['sprite']} {s['native'][0]}x{s['native'][1]} drawn "
                       f"{s['rect'][2] - s['rect'][0]:.0f}x{s['rect'][3] - s['rect'][1]:.0f} at {rect_text(s['rect'])}, "
                       f"{s['ratio']:.1f}x off its aspect ({s['type']})")
        for s in nested_sparse(r["sparse"]):
            out.append(f"  MOSTLY EMPTY {label} {short(s['path'], 3)}: {s['share'] * 100:.0f} % covered by {s['pieces']} "
                       f"piece(s), its largest empty rectangle {s['hole'] * 100:.0f} % of it, at {rect_text(s['rect'])}")
        for s in r["walls"]:
            out.append(f"  WALL OF TEXT {label} {short(s['path'], 3)}: {s['lines']} lines"
                       f"{' at ' + str(s['font']) + ' pt' if s['font'] else ''} in a box {s['width_share'] * 100:.0f} % of "
                       f"the screen wide at {rect_text(s['rect'])}")
    return out, stretched + sparse + walls


# ---------------------------------------------------------------------------------------------------------------
# commands


def run_check(args) -> int:
    before, after = load(args.before), load(args.after)
    spec = json.loads(Path(args.clusters or default_clusters()).read_text(encoding="utf-8"))
    patterns = opened_patterns(spec)
    backdrops = backdrop_patterns(spec)
    failed = False

    transient = transient_patterns(spec)
    ob = overlaps(before, args.block_depth, opened=patterns, backdrops=backdrops, transient=transient, spec=spec)
    oa = overlaps(after, args.block_depth, opened=patterns, backdrops=backdrops, transient=transient, spec=spec)
    moved = moved_blocks(before, after, args.block_depth, args.tolerance)
    # a pair hud-clusters.json allows (block_allowance) is neither new nor kept: it prints ALLOWED with the words (w2996)
    allowed_hud = {k: v for k, v in oa.items() if v["why"]}
    new = {k: v for k, v in oa.items() if k not in ob and not v["why"]}
    kept = {k: v for k, v in oa.items() if k in ob and (k[0] in moved or k[1] in moved) and not v["why"]}
    over = opened_over_hud(after, patterns, args.block_depth)
    print(f"Overlaps: {len(ob)} block pairs before, {len(oa)} after, {len(new)} new, {len(kept)} kept between blocks "
          f"the change moved, {len(allowed_hud)} allowed with the requester's words (hud-clusters.json windowOverlaps) "
          f"(ui_layout.py, whole screen, block depth {args.block_depth}); {len(over['pairs'])} "
          f"opened-panel pair(s) over the HUD, not counted here")
    for (a, b), v in sorted(new.items(), key=lambda kv: -kv[1]["px"])[:15]:
        print(f"  NEW: {short(a)}  x  {short(b)}: {v['px']:.0f} px2, e.g. {short(v['example'][0], 2)} under {short(v['example'][1], 2)}")
    for (a, b), v in sorted(kept.items(), key=lambda kv: -kv[1]["px"])[:15]:
        print(f"  KEPT: {short(a)}  x  {short(b)}: {ob[(a, b)]['px']:.0f} -> {v['px']:.0f} px2: the change moved one of "
              f"them and left them overlapping")
    for (a, b), v in sorted(allowed_hud.items(), key=lambda kv: -kv[1]["px"])[:15]:
        print(f"  ALLOWED: {short(a)}  x  {short(b)}: {v['px']:.0f} px2; allowed: {v['why']}")
    failed |= bool(new) or bool(kept)

    wd = window_diff(before, after, spec, args.block_depth, args.tolerance)
    fine = window_overlaps(after, spec, args.block_depth)
    allowed = [v for v in fine if v["status"] in ("allowed", "hosting")]
    popups = [v for v in fine if v["status"] == "child popup"]
    print(f"Window overlaps: {wd['after']} not allowed after, {wd['before']} before, {len(wd['new'])} new, {len(wd['kept'])} kept "
          f"between windows the change moved, {len(wd['standing'])} standing; {len(allowed)} allow-listed with the requester's "
          f"words (hud-clusters.json windowOverlaps); {len(popups)} child popup(s) over the window that opened them, by design "
          f"(w4504) (ui_layout.py, whole screen, open windows against the HUD and each other)")
    for label, rows in (("NEW", wd["new"]), ("KEPT", wd["kept"]), ("STANDING", wd["standing"])):
        for v in rows[:15]:
            print(f"  {label}: {window_overlap_text(v, spec)}")
    for v in allowed[:15]:
        print(f"  ALLOWED: {window_overlap_text(v, spec)}")
    for v in popups[:15]:
        print(f"  CHILD POPUP: {window_overlap_text(v, spec)}")
    failed |= bool(wd["new"]) or bool(wd["kept"])

    # w1475: what the before census fails the same way is standing, listed and not counted, as the window overlaps are
    # (at 1280x800 docked on master, Station Info draws over the docked Station Grid window: 5 UNDER on both sides).
    over_before = opened_over_hud(before, patterns, args.block_depth)

    def key(line: str) -> str:
        return line.split(" (canvas")[0]

    def split(kind: str) -> tuple[list[str], list[str]]:
        had = {key(x) for x in over_before[kind]}
        return [x for x in over[kind] if key(x) not in had], [x for x in over[kind] if key(x) in had]

    (under, under_s), (blocked, blocked_s), (cut, cut_s) = split("under"), split("blocked"), split("cut")
    if args.closed:
        hidden = hidden_hud(before, after, patterns)
        to_check = {**over["covered"], **hidden}
        n_covered = sum(len(r) for r in over["covered"].values())
        n_hidden = sum(len(r) for r in hidden.values())
        gone_all = restored(load(args.closed), to_check, args.tolerance) if to_check else []
        gone_before = set()
        if args.closed_before and over_before["covered"]:
            gone_before = set(restored(load(args.closed_before), over_before["covered"], args.tolerance))
        gone, gone_s = [x for x in gone_all if x not in gone_before], [x for x in gone_all if x in gone_before]
        if not n_covered and not n_hidden:
            back = (f"not checked (0 covered, 0 hidden HUD elements: nothing to compare in {Path(args.closed).name}; "
                    f"take the after census with the panel open over the HUD)")
        else:
            back = (f"{'no' if gone else 'yes'} ({n_covered} covered, {n_hidden} hidden, checked in "
                    f"{Path(args.closed).name}" + (f"; {len(gone_s)} standing" if gone_s else "") + ")")
    else:
        gone, gone_s, back = [], [], "not checked: pass --closed, a census taken after closing the panel"
    problems = under + blocked + cut + gone
    standing = len(under_s) + len(blocked_s) + len(cut_s) + len(gone_s)
    print(f"Opened panels: {len(over['pairs'])} opened panel pair(s) over the HUD (allowed: Ben, w732 and w742), "
          f"{len(under)} under the HUD, {len(blocked)} not clickable, {len(cut)} cut off by the "
          f"screen edge, HUD restored on close: {back}"
          + (f"; standing (on the before census too, not counted): {standing}" if standing else "")
          + ("" if over["measured"] else "; draw order not in the census: on-top and clickable NOT measured"))
    for (a, b), v in sorted(over["pairs"].items(), key=lambda kv: -kv[1]["px"])[:15]:
        print(f"  OPENED OVER HUD: {short(a, 2)}  x  {short(b, 1)}: {v['px']:.0f} px2, e.g. {short(v['example'][0], 2)} over "
              f"{short(v['example'][1], 2)}")
    for kind, lines in (("UNDER", under), ("NOT CLICKABLE", blocked), ("CUT OFF", cut), ("NOT RESTORED", gone),
                        ("STANDING UNDER", under_s), ("STANDING NOT CLICKABLE", blocked_s), ("STANDING CUT OFF", cut_s),
                        ("STANDING NOT RESTORED", gone_s)):
        for line in lines[:15]:
            print(f"  {kind}: {line}")
    failed |= bool(problems)

    cb = {covered_key(f) for f in covered_text(before, patterns, spec=spec)}
    ca = covered_text(after, patterns, spec=spec)
    new_cov = [f for f in ca if covered_key(f) not in cb]
    print(f"Covered text: {len(ca)} text(s) of opened screens under an opaque element after, {len(cb)} before, "
          f"{len(new_cov)} new (ui_layout.py, drawn glyph bounds: needs `textRect` in the census"
          + ("" if any(e.get("textRect") for e in after["elements"]) else "; NOT in this census: not measured") + ")")
    for label, rows in (("NEW", new_cov), ("STANDING", [f for f in ca if covered_key(f) in cb])):
        for f in rows[:15]:
            print(f"  {label}: {covered_text_line(f)}")
    failed |= bool(new_cov)

    worst, lines = drift(cluster_edges(before, spec), cluster_edges(after, spec), args.tolerance)
    names = ", ".join(c["name"] for c in spec.get("clusters", []))
    print(f"Alignment: max drift {worst:.0f} px over the clusters ({names}); tolerance {args.tolerance:.0f} px")
    for line in lines[:20]:
        print(f"  DRIFT: {line}")
    failed |= bool(lines)

    ref_census = load(args.ref_census) if args.ref_census else None
    summaries, failures = style(before, after, args.ref, args.shot, args.ref_shot, ref_census, args.touched,
                                animated=animated_patterns(spec))
    # w5048: a missing --ref panel fails with no summary: say why on this line, not "nothing checked".
    print("Style: " + ("; ".join(summaries) if summaries else "; ".join(failures) if failures else "nothing checked"))
    for f in failures:
        print(f"  STYLE: {f}")
    failed |= bool(failures)

    lines, broken = pinned_lines([(Path(args.after).name, after)], json.loads(Path(args.pins or default_pins()).read_text(encoding="utf-8")),
                                 "ui_layout.py check")
    for line in lines:
        print(line)
    failed |= broken > 0

    pins = json.loads(Path(args.pins or default_pins()).read_text(encoding="utf-8")).get("pins", [])
    markers = world_marker_patterns(spec)
    for line in moved_lines([moves(before, after, args.move_px, pins, markers, animated_patterns(spec))], args.move_px,
                            "ui_layout.py check"):
        print(line)
    return 1 if failed else 0


def run_pins(args) -> int:
    lines, broken = pinned_lines([(Path(c).name, load(c)) for c in args.census],
                                 json.loads(Path(args.pins or default_pins()).read_text(encoding="utf-8")), "ui_layout.py pins")
    for line in lines:
        print(line)
    return 1 if broken else 0


def run_moves(args) -> int:
    pins = json.loads(Path(args.pins or default_pins()).read_text(encoding="utf-8")).get("pins", [])
    spec = json.loads(Path(args.clusters or default_clusters()).read_text(encoding="utf-8"))
    markers = world_marker_patterns(spec)
    results = [moves(load(b), load(a), args.move_px, pins, markers, animated_patterns(spec)) for b, a in args.pair]
    for line in moved_lines(results, args.move_px, "ui_layout.py moves"):
        print(line)
    return 0


def run_options(args) -> int:
    spec = json.loads(Path(args.pins or default_pins()).read_text(encoding="utf-8"))
    options: dict[str, list[dict]] = {}
    for name, base, after in args.option:
        options.setdefault(name, []).append(option_check(load(base), load(after), args.named, spec, args.move_px))
    lines, out = option_lines(options, args.named, "ui_layout.py options")
    for line in lines:
        print(line)
    return 1 if out else 0


def run_overlaps(args) -> int:
    census = load(args.census)
    spec = json.loads(Path(args.clusters or default_clusters()).read_text(encoding="utf-8"))
    pairs = overlaps(census, args.block_depth, opened=opened_patterns(spec), backdrops=backdrop_patterns(spec),
                    transient=transient_patterns(spec), spec=spec)
    print(f"{len(pairs)} overlapping block pairs between always-on HUD blocks (block depth {args.block_depth}), "
          f"{sum(1 for v in pairs.values() if v['why'])} allowed with the requester's words")
    for (a, b), v in sorted(pairs.items(), key=lambda kv: -kv[1]["px"]):
        tail = f"; ALLOWED: {v['why']}" if v["why"] else ""
        print(f"  {short(a)}  x  {short(b)}: {v['px']:.0f} px2, e.g. {short(v['example'][0], 2)} / {short(v['example'][1], 2)}{tail}")
    windows = window_overlaps(census, spec, args.block_depth)
    bad = [v for v in windows if v["status"] == "not allowed"]
    popups = [v for v in windows if v["status"] == "child popup"]
    print(f"{len(bad)} window overlap(s) not allowed, {len(windows) - len(bad) - len(popups)} allow-listed (open windows "
          f"against the HUD blocks and each other, hud-clusters.json windowOverlaps), {len(popups)} child popup(s) over the "
          f"window that opened them, by design (w4504)")
    for v in windows:
        tag = {"not allowed": "NOT ALLOWED", "child popup": "CHILD POPUP"}.get(v["status"], "ALLOWED")
        print(f"  {tag}: {window_overlap_text(v, spec)}")
    return 1 if bad else 0


def run_covered_text(args) -> int:
    spec = json.loads(Path(args.clusters or default_clusters()).read_text(encoding="utf-8"))
    found = covered_text(load(args.census), opened_patterns(spec), spec=spec)
    print(f"{len(found)} text(s) of opened screens drawn under an opaque element above them")
    for f in found:
        print(f"  {covered_text_line(f)}")
    return 1 if found else 0


def run_shape(args) -> int:
    sprites = sprite_sizes(args.repo)
    censuses = [(f"{Path(c).parent.name}/{Path(c).name.split('.')[0]}", load(c)) for c in args.census]
    results = [(label, shape(census, sprites)) for label, census in censuses]
    # w1468: a stretched sprite whose every pixel is transparent draws nothing; with --repo, look and drop it.
    invisible = invisible_sprites(args.repo, {s["sprite"] for _, r in results for s in r["stretched"]})
    if invisible:
        results = [(label, shape(census, sprites, invisible=invisible)) for label, census in censuses]
    lines, flagged = shape_lines(results)
    if invisible:
        lines.append(f"  not judged: {', '.join(sorted(invisible))}: every pixel transparent (a hit area that draws nothing)")
    print("\n".join(lines))
    return 1 if flagged else 0


def run_clusters(args) -> int:
    census = load(args.census)
    spec = json.loads(Path(args.clusters or default_clusters()).read_text(encoding="utf-8"))
    for name, c in cluster_edges(census, spec).items():
        print(f"{name}: anchor {c['anchor']}")
        for member, m in c["members"].items():
            print(f"  {member}: " + ("not on screen" if m is None else
                                    ", ".join(f"{k} {v:+.0f}" for k, v in m.items())))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="before against after: overlaps, alignment, style")
    c.add_argument("--before", required=True)
    c.add_argument("--after", required=True)
    c.add_argument("--closed", help="a census taken after closing the opened panel again: the HUD it covered must be back")
    c.add_argument("--closed-before", help="the before build's census after closing the panel: what it fails too is "
                                           "standing (listed, not counted)")
    c.add_argument("--clusters", default=None)
    c.add_argument("--ref", default="InventoryPanel", help="path fragment of the classic reference panel")
    c.add_argument("--shot", help="a screenshot taken with the after census")
    c.add_argument("--ref-shot", help="a screenshot with the reference panel (usually the before one)")
    c.add_argument("--ref-census", help="a census with the reference panel open (default: the before census)")
    c.add_argument("--touched", action="append", default=[],
                   help="a path fragment of a window the change is about: always style-checked (repeatable)")
    c.add_argument("--tolerance", type=float, default=2.0)
    c.add_argument("--move-px", type=float, default=4.0, help="an element moving more than this is listed on 'Moved:'")
    m = sub.add_parser("moves", help="what moved, over several sizes: the 'Moved:' line and its list (w826)")
    m.add_argument("--pair", nargs=2, action="append", required=True, metavar=("BEFORE", "AFTER"),
                   help="a before and an after census at one size (repeat: 1920x1080, then 1280x800 at 0.8)")
    m.add_argument("--move-px", type=float, default=4.0)
    m.add_argument("--pins", default=None, help="hud-pins.json: a pinned block hidden by design is covered, not gone")
    m.add_argument("--clusters", default=None, help="hud-clusters.json: its `worldMarkers` are listed apart, not counted")
    q = sub.add_parser("pins", help="every census against the places Ben fixed (hud-pins.json): the 'Pinned:' line (w894)")
    q.add_argument("census", nargs="+")
    q.add_argument("--pins", default=None)
    c.add_argument("--pins", default=None)
    w = sub.add_parser("options", help="every option still of a round against master: moves only what the person named (w1429)")
    w.add_argument("--option", nargs=3, action="append", required=True, metavar=("NAME", "MASTER", "OPTION"),
                   help="an option's name, master's census and the option's census on the same screen (repeat per screen)")
    w.add_argument("--named", action="append", default=[],
                   help="a path fragment of an element the person's words name (repeat); everything else stays put")
    w.add_argument("--pins", default=None)
    w.add_argument("--move-px", type=float, default=4.0)
    o = sub.add_parser("overlaps", help="the overlapping block pairs of one census")
    o.add_argument("census")
    o.add_argument("--clusters", default=None)
    t = sub.add_parser("covered-text", help="texts of opened screens drawn under an opaque element (w727)")
    t.add_argument("census")
    t.add_argument("--clusters", default=None)
    s = sub.add_parser("shape", help="stretched sprites, mostly empty panels, walls of text: the 'Shape:' line (w1396)")
    s.add_argument("census", nargs="+")
    s.add_argument("--repo", help="the game repo: sprite sizes for a census without `spriteSize` (Deck tours before w1396)")
    k = sub.add_parser("clusters", help="cluster edges of one census or tour log")
    k.add_argument("census")
    k.add_argument("--clusters", default=None)
    for p in (c, o):
        p.add_argument("--block-depth", type=int, default=2)
    args = ap.parse_args(argv)
    try:
        return {"check": run_check, "overlaps": run_overlaps, "clusters": run_clusters, "covered-text": run_covered_text, "moves": run_moves, "options": run_options, "pins": run_pins, "shape": run_shape}[args.cmd](args)
    except (ValueError, OSError, KeyError) as error:
        print(f"ui_layout: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
