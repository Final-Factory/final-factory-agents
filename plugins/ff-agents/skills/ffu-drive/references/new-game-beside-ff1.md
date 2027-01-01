# A new game from the title screen beside FF1 (w10869, lothlaptop, RTX 4070, 2026-12-27)

All measured in play with the release player at ffu main 99dc4330d2 and FF1 master 57f9fc5a4f, unless said.

## Before you start a client

- **Always `--no-steam`, a private `--saves` folder and a private `FFU_BLUEPRINT_DIR`.** Without `--no-steam` the client
  signs in as the computer's Steam account: one did during a live Steam test on another computer that shares the
  account. `--saves` keeps saves and settings from the game's own cloud calls only, not blueprints
  (`crates/ffu-client/src/steam.rs`), and never stops Steam's own sync on exit.
  Check that the log has no "connected to Steam" line (why: ffu-drive's SKILL.md, "Steam stays off"). A copied player still needs `steam_api64.dll` beside it.
- **Run `bench_queue.py status` first (ffu-build-test, bench-and-timing.md).** `record_clip` refuses beside another worker's
  timed run, but a copied exe started from your own script is not stopped: w10869's was open 4 minutes inside one.
- The window takes no input for its first 40 to 50 s. With no saves on the title, New Game sits one row lower than you
  expect: the top row is a grey Continue. Look at a still before you click.

## Setting up a scene

- Console: backquote; `EnableCheatCommands` twice; `spawnShips bat 12`, `AddLumenOrbs 9999999`, `addItem Connector 10`,
  `spawnShips constructionbot 3` (placed parts stay ghosts until Bots build them), `DealDamage x y hp`,
  `OracleBuy PlasmaBoltDamage`, `FillBatteries`. Say in the report which were used.
- `addItem` says "Added" with a full hold and adds nothing: empty some slots first.
- A `.ffbp` dropped in the blueprint folder shows up at once. Click its card to pick it up. Build a hot rig as one blueprint.
- Overheating: a Hyper Assembler on a slow recipe gains 6 C/s from -270 C, so it glows (70 C) after about a minute and
  starts to take damage at 100 C. In FF1 an Overdriver gains only 0.2 C/s, and `station.heat` reads Overdrivers alone.
- An Incinerator's ember comes and goes with each item, and a brown-out still burns: check a "burning" still is lit.
- Esc with nothing in hand pauses the game; with a panel open it closes the panel first. A click needs about 0.15 s down.

## Filming ability casts

- C (Plasma Bolt) and V (Bat Frenzy) arm, a left click casts, and it stays armed. Press the same key again before you
  film, or a critic reads the aim arrow as part of the effect. Bats stay docked until a cast lands; a cast flies 4.
- Cast in a fresh game whose station has never divided. Until the w10869 follow-up lands, casts away from the buildings
  of a divided home station are refused with no notice.
- On lothlaptop `FF_CLIP_GRAB=ddagrab` works and ffmpeg's `drawtext` crashes (no font config): label stills with Pillow.

## Comparing with FF1

- **Step both games' clips frame by frame for heading and motion, not only for the effect.** FFU's ships snapped between
  four headings; two looks and a first critic at the glow missed it, and the second critic saw it in the clip.
- Judge an additive glow's colour over like skies, with a radial profile (mean colour per ring, beside the sky's own). FF1's
  Frenzy glow also goes dusty pink-mauve over a blue nebula. FF1's sky is fixed to the screen: shift `camera.focus`
  (`-3|20|90`) to put ships over the bright band, and match the zoom.
- Step the frames round a comparison still for a second, overlapping effect: FF1's "longer" bolt was two bolts.
- Compare an overlay glow on the same building at the same angle. A stock FF1 building glows only through
  `RenderMeshChildrenConverter._overheatingRenderer`: what is outside it, or a prefab without one, never glows.
  `GameObjectEntityConverter`'s runtime glow is for modded buildings alone.
- In FFU, crafters, Repair Centers and Antimatter Stations hold their own health, outside `structure_entries`.
- FFU's 52 degree camera draws things near the top of the screen at about 0.7 size (calculated): cast at like places.
- FF1 on lothlaptop takes the NVIDIA card with `-- -force-device-index 0`. `ff1_stills.py do shot:` needs an absolute
  path; park the pointer at `5|5|screen`.
- A GPU test that fails after your change: run it several times on both builds before you blame the change.
