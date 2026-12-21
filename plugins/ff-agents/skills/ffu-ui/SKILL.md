---
name: ffu-ui
description: Build and verify UI in Final Factory Universe (FFU), the Rust engine in Final-Factory/ffu - `ffu-ui`'s retained tree as data (roles, bounds, Tab order, the arrow focus graph, the accesskit tree), the agent API's `ui_tree`, headless stills of a panel at several sizes, its bounds, focus, minimum text size and locale tests, and buttons that submit sim ops. Use before changing or reviewing any FFU panel, inspector or HUD, and before calling a UI change verified; it replaces unity-ui there.
---

# UI in FFU

FFU's UI is data: `crates/ffu-ui` lays out a tree (taffy for layout, parley for text) whose every node has a role,
a name, its text, its bounds, its font size and its place in the focus graph, and draws it through `ffu-render`.
An agent reads the tree as JSON instead of guessing from pixels, and checks a still only for how it looks.
`/ff-agents:ffu-build-test` sets up the toolchain.

## Read the tree

```sh
cargo build --release -p ffu-headless --features agent-api
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"ui_tree","params":{"index":10,"width":1280,"height":800}}' \
  | $B/ffu-headless serve --start factory:2000:1
```

- `ui_tree` takes `width` and `height` (16 to 4096, default 1920x1080) and a building by `{index}` or `{x, y}`, which
  opens its inspector; with neither it answers the bare screen. It never changes the sector.
- The answer holds `width`, `height`, `scale`, `nodes`, `focus_order`, `focus_graph`, `tick` and `open`. Each node
  has `id`, `role` (screen, panel, row, heading, label, value, progress_bar, button), `name` (a stable id such as
  `inspector.remove`), `text`, `bounds`, `font_px`, `text_bounds`, `fill`, `value`, `focus`, `parent` and `children`.
- Ask questions of the JSON: is every button inside its panel at 1280x800, does Tab reach each button once, is any
  `font_px` under 9. That is the census; a still is not.
- Through `ffu-mcp` the same call is the `ffu_ui_tree` tool. `ui_tree` lays out in English: the agent API has no
  locale yet, so other locales are checked by the tests below.

## Look at it

```sh
cargo run --release -p ffu-ui --example inspector -- "$OUT" 1280x800 1920x1080 3840x2160
```

It lays out the first crafter's inspector of `factory:2000:1` after 480 ticks and writes `inspector-<W>x<H>.json` and
`.png` per size, one JSON line each. Measured on lothdesktop (w2895, ffu main 821bcea, Arc B580 on Vulkan): 29 nodes
at 1280x800. `capture` (the agent API) draws the sector, not the UI. Show a person a still only after the tree's
checks pass, and judge it by the evidence-gate's UI checklist (`/ff-agents:evidence-gate`, `checklists/ui.md`): the
design gate, a fresh `ui-critic` agent on the stills, and **move only what the person asked to move**. A new panel or
screen starts before all this, with a design and mocks beside FF1's equivalent window for the person's pick, and no
code until they pick (UI checklist item 0, w2895 and w4008; FP.21's 32 pages of identical buttons were the miss).

- **Check a "FF1 draws no X" claim in FF1's presentation code and a real-game still before you write it** (w5484,
  lothsahn: "Power distributers show a link in FF1 when powered.  Why do you say there's no link?"). The Power
  Distributor aim design said FF1 draws no line between linked distributors, from a search summary; FF1 draws a teal
  beam through `ScalableLaserOwner` only while power flows (traced in ffu's `docs/design/power-distributor-aim.md`,
  "The link FF1 draws"). Grep the presentation side (`ScalableLaser*`, `*LinkSystem`, `*Highlight*`) and the
  building's config for a WeaponConfig or effect prefab, and look at a still of the real game in the state the claim
  is about (powered, unpowered, ghost), before any negative claim about FF1.

- **Draw a new panel's mocks over the person's picked HUD, and list what they drop from FF1, before the pick** (w4299,
  the Hauler route panel). Round 1 sat on a plain background, and ben's orchestrator sent it back: "shoot each mock over
  the real FFU HUD from r197's picked HUD mock", and list every FF1 control the panel drops "with why" and the row that
  adds it. Over the real HUD, measure where the window sits against Objectives, the hotbar and its label, and the
  Station card, at 1920x1080 and 1280x800. Give the fresh ui-critic that HUD still as its reference (`ui_look.py pack
  --ref`). r197's stills are behind the portal's login: ask the orchestrator to attach them.

- **A still of an opened panel from the built client** (w2895, ffu #652): `ffu --start world.snap --still out.png
  --inspect X,Y --press A,B` opens the inspector of the building at X,Y and presses the named nodes in order before
  the still. The FF1 world: `ffu-headless ff1 import tools/world/ff1-trailer-staging-0.50.0.54.zip`.
- **Render every client still with `--look looks/ffu.look`** (w5475, w6204). `ffu --still out.png ...` without it draws
  the panels with `Theme::default()` (`crates/ffu-client/src/main.rs`: `ui_theme` starts at `Theme::default()` and only
  the look file's `ui.*` keys replace it), so the still has no navy, no bevel and a teal-slab focus row. A ui-critic
  round in w5475 graded such a still a lost frame. The same holds for the map still (`ffu --map --still`, named in
  w5475's brief; the `--map` flag is not in the checkout I read, ffu `0b4e64c5`, so check `ffu --help` first).
- **FFU panels keep `looks/ffu.look`'s theme, not FF1's navy fill or green switches** (w10059, lothsahn, 2026-12-21:
  "Keep FFUs look consistent.  All panels keep its current theme for now.  But it should be themeining only and not
  functional differences."). Do not flag FFU's dark glass panel fill, cyan border, or blue switches as a mismatch
  against FF1 reference panels; every control, state, and behaviour must still match FF1.
- **Add a state to the `ffu-ui` crate's examples for every visual change** (`crates/ffu-ui/examples/*.rs`: `crafting`,
  `inspector`, `minimap`, `station_menu`, ...). Each renders headless stills per state, so a changed or new panel state
  gets one there, not only a hand-driven client still.
- **Aim FF1-world stills and clips at its base, not its centre** (w4852, w4853). The centre (1291,1248) is empty space.
  The base is at about `--view 820,1680,10`; at zoom 10 the whole base fits, and at 56 each connector's chevrons can be
  read. `--connect ... --still` takes no pilot, adds no ship ("0 new owners") and fits the whole sector. A clip that
  places on the FF1 world needs a free-build import (`ff1 import <zip> --free-build`): on the charging world a new
  pilot's ship holds nothing, so every place is refused ("the ship holds no connector"). `--autodrag N:FACING` (w4853)
  holds that rotation during the drag.
- **Before each critic round, check every tile in a row has one width in every still**: ui-critic round 4 of FP.21
  graded the hold grid BROKEN for closed slots narrower than open ones.

## The tests a UI change keeps green

A control (a key, a click, a drag) is proven by a real-input script: a `control` section in
`crates/ffu-client/tests/ui/*.ffs`, run by `crates/ffu-client/tests/it/ui_drive.rs` on CI's gpu suites, or by hand
with `ffu --new-game 7 --headless-window --ui-script <file>` (w8338; the language is in `crates/ffu-client/src/ui_drive.rs`).
A new or changed control gets one there.

```sh
cargo test --release -p ffu-ui
```

- `crates/ffu-ui/tests/it/bounds.rs`: `check_tree` (the root is the screen, every node has area and stays inside the screen and its
  parent, text at least 9 px), `check_focus` (only buttons take focus, Tab wraps, arrows reach every node) and
  `check_access` (the accesskit tree matches), at 1280x800, 1920x1080 and 3840x2160 and in every one of FF1's 11
  locales (en, de, es, fr, it, ja, ko, pt-BR, ru, uk, zh); `every_locale_draws_every_character` fails a glyph a
  bundled font lacks. Two tests plant text too wide for its box and text under 9 px, to prove the checks fail.
- `crates/ffu-ui/tests/it/press.rs`: Remove submits a remove and the building is gone the next tick; Rotate turns it, keeping kind and
  parameter; four rotates come back to the start; Close and a click off the buttons submit nothing.
- A new panel gets the same: lay it out with `layout_in(spec, width, height, locale)` for each locale (the
  inspector's spec is `inspector_in`), run `tests/it/bounds.rs`'s `check_tree`, `check_focus` and `check_access` helpers
  on it at the three sizes, and give each button a press test.
- **A disabled control is a Row, not a dimmed Button** (w3968, ffu #656). `tests/it/gate.rs`'s
  `every_panel_passes_the_ui_gate` holds every `Role::Button` to taking focus. A pager arrow at the last page drawn as
  a dimmed, unfocusable Button failed it 66 times ("button hold.prev takes no focus"). Draw it with `role = Role::Row`,
  `focusable = false`, fill `BAR_BACK` and `ink(.., MUTED)` (the shared `wreck::pager`), and make its press return
  `None`.
- **Example stills use real items** (`ffu_sim::content` constants), never made-up ids: the wreck example's ids `100 +
  slot * 5` drew whatever items those ids happen to be, which a critic reads as a wrong panel (w3968).
- **A connected still set needs a fresh `ffu-server` for every shot** (w4866, ffu #903). The client's `--autoloot` loots
  the start wreck once. With one server shared across 14 shots, only the first client opened the Hold, and the later
  shots' edit steps (`--hotbar-edit`) never fired. Their stills looked plausible and showed nothing. Start a server per
  shot on its own port (`47800+n`, each under `timeout`). Check each client log for every step it fired before you
  grade a still. A step clip must also run until its last step has played, not a fixed 2 s after the loot.
- New visible text goes into `crates/ffu-ui/src/locale.rs` with every locale's string. A CJK character outside the
  cut fonts means re-cutting them with `tools/subset_cjk_fonts.py`.

## Buttons are ops

A button never writes the sector. `UiTree::hit(x, y)` finds the focusable node under a click, `press` turns it into
ops and `submit` queues them through `Sector::submit` for the next tick, the same path as every other mutation
(`/ff-agents:ffu-add-op`). Rotate is a remove and a place in one tick. Prove a button by its press test: press, one
step, then the sector shows the change.

- **A still of the HUD's pilot parts (the fleet card, speed) comes from a clip, losslessly** (w4260, ffu #806).
  `ffu --connect ... --still` takes no pilot, so those parts never show; `--connect ... --name pilot --hud --clip
  out.mp4 --seconds 5` flies one, and its last frame is the still. The clip is x264 4:2:0 at crf 18 (`ffmpeg()` in
  `crates/ffu-client/src/main.rs`), which smears 1 px edge detail such as icon specks. For pixel evidence put an
  `ffmpeg` shim first on PATH that swaps `libx264`/`yuv420p`/`-crf N` for `ffv1`/`rgba` and `.mp4` for `.mkv`, then
  take the last frame with `ffmpeg -sseof -0.2 -i x.mkv -frames:v 1 -update 1 x.png`.
- **A before/after pair joins both client binaries to one server at once** (w4260): sequential runs land on different
  ticks (147 against 182), and a critic graded world objects that moved between them BROKEN. Each client's ship
  colour is its player's (`ffu-client/src/ship.rs` `color`, by id), so give each its own `--name` and expect that.
- **Item icons are a premultiplied, padded, mipped atlas** (w4260, `render.rs` `icon_levels`, `ui.wgsl` kind 6). FF1's
  icons carry a pure-white fringe at low alpha (436 of the Bat's 460 edge pixels); filtered as straight alpha at one
  mip level it showed as white specks at 25 px. Keep any new texture with soft edges premultiplied in linear light,
  and judge an icon change at 8x against an area-filtered downscale of its source on the card colour.
- **Icon contrast is lifted in the shader, never in FF1's art** (w7936, ffu #1615). `render.rs` `floor_gamma` reads the
  icon's atlas cell on the CPU and finds the power under 1 that brings its median pixel (by luminance) to 3.3:1 on its
  tile; `ui.wgsl` raises the art's light to it (cached per cell, draw and tile; `Spec::floor` opts a node in). A spent
  ability floored as a whole read as a grey card, and cut down to a ring as a missing sprite (both UGLY): draw it as a
  dark square with the strokes lifted to grey. Give the ui-critic the measure (median by luminance against the tile,
  count text left out): its own per-channel, box-median script read 2.2 where the brief's measure read 3.6.

## A theme's alpha blends in linear light

The `ui.*` keys of a look file (w4040, ffu #729) restyle every panel through `Theme` without moving it. ffu-ui blends
in linear light on an sRGB target, so a theme alpha a shows about as much of what is under it as a CSS alpha of
a^(1/2.2) would in a browser mock: a panel at 235 of 255 still showed the world at about 28 % of its brightness, and at
B's 189 the models crossed the inspector's text (measured). Convert a mock's CSS alphas (an edge line 0.55 is about
0.55^2.2 = 69 of 255), measure the show-through on a still over the world, and keep a button opaque: a focus fill of
accent-over-alpha came out darker than an unfocused button (UI critic round 2).

## The full map: solid panels, canvas markers (map.md)

Before changing the full map's panels or markers, read `map.md` beside this file: its panels take `Theme::solid()`
(w7809), `ffu --map --still` draws it through `ui`, and a map marker is canvas marks, never a scene quad (w8963).

## Focus: an accent outline and corner brackets, in a gap the row leaves

Since w4105 (ffu #776, r197's style B) a shaped control has an outline primitive: the focused button's outline is
`ui.accent` (`Theme::outline`, `Shape::Focus`) and `render.rs`'s `focus_marks` draws four corner brackets
`BRACKET_OUT` (5 px) outside it. Never grow the control or add a second ring on focus: critic round 1 read a 116 px
button that became 126 px with a ring as "grown into its neighbour". Leave the brackets room: the button row has a
10 px gap and 6 px left and right padding, so a bracket stands in the gap and inside the panel's content edge. Tiles
keep their own fill under focus (a closed slot stays dark, FP.21, w2895).

## Reference files (read when triggered)

- [references/screen-case-studies.md](references/screen-case-studies.md): **Read when building or refining HUD panels, research picker screens, dropdown lists, or matching ui-critic mocks** (measured case studies from w4105, w4106, w4107, w4367, w4397).
