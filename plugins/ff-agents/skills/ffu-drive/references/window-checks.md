# Window checks: fps A/B, ground shadows, own worlds, Report a Bug, F12

## Windowed fps A/B

**Windowed fps A/B** (a change only the window draws, such as our ship): run `ffu --size 1920x1080 --seconds 60` with a
fresh `--saves` folder per leg. At exit the window prints one stats line, `{"mode":"window","adapter":...,"fps":...,
"frame_ms":{"mean","p50","p95","p99","max"}}`; grep `^{"mode":"window"` from its log. `--frames N --stats` is offscreen
and draws no ship. Interleave the legs (before, after, after, before) under one exclusive bench ticket. On a busy
xlarge computer the rounds drift: in w7621 both sides lost 10-16 fps from round 1 to round 2 (measured).

The stats line holds other fields between `"fps"` and `"frame_ms"`: grep `"fps":[0-9.]*` and `"frame_ms":{[^}]*}`
separately (w9145: one pattern across both matched nothing in all four legs).

**Per-zoom fps cells** (w9863, lothdesktop Arc B580, ffu main 08781a48, measured): a `--ui-script` closes the window
when its last line ends, before `--seconds` runs out. A script of `wait 3s / scroll @screen:50%,50% -5 / wait 1s` with
`--seconds 25` exited at `"seconds":4.34`, so the exit line timed mostly the default zoom before the scroll. End such a
script with a long `wait` (`wait 20s` gave 23.4 s). The exit line covers the whole run, so time one window per zoom:
no scroll for in, `-5` notches for mid, `-45` for far (the farthest notch, 9.35 px/tile at 1080p against the default
77.94). `--view x,y,zoom` gives the flat top-down camera (no tilt, `frame_loop.rs` camera init), not the player's.

## A sun shadow on the ground needs a mesh to fall on (w9145, measured on lothdesktop)

Flat-quad floors (belts) never sample the shadow map, so a ship's shadow over belts shows nothing before or after a
fix. Lay a Cargo Hold floor with the agent API (`set {op: place, kind: "hold"}`; `cargo_hold` is no kind, `discover`
lists them), as FF1's holds take its ship's shadow.

## An own world from a headless snap (w9145)

To open a floor you built headless in the window: run the places through `ffu --headless serve --sender 1 --start
<fleet snap>` and `save` a snap; copy a fleet save's `save.txt` and `build.txt` into `<dir>/fleet/`, add the snap as
`snap-<tick, 20 digits>.bin`, set `tick=`, `hash=` (from `stats` on that snap) and `from_tick=` to it in both files,
then `ffu --continue --saves <dir>`.

## Report a Bug in a script, and F12

w9907, ffu #2816, lothdesktop, measured:

- **Never press Send** in a `.ffs` script or a test run. It posts to the live `#ffu-bug-reports` Discord webhook,
  which is compiled into every build (`crates/ffu-bugreport/src/lib.rs` `webhook()`, `webhook.hex`). Open the form with
  `key alt+shift+U`, check it, and close it with `key Escape`.
- The form's preview (`#bug.preview.picture`) is drawn at about 15 % of the frame. A 12 px cursor there is 2x3 pixels,
  too small to judge a detail. To check the full shot, add a temporary write of `bug::Shot`
  (`write_png(path, shot.width, shot.height, &shot.rgba)`) at the `frame_loop.rs` sites that make it. Build, run, look,
  then `git checkout -- crates/ffu-client/src/frame_loop.rs` before you commit.
- Give `ffu.exe` Windows paths (`cygpath -w`) in arguments and environment variables. With a Git Bash `/tmp/...` value in an
  env var the file never appeared there; the same run with the `cygpath -w` form wrote it.
- **F12 (`Key::Screenshot`, an offscreen render in `frame_loop.rs`) writes an all-black PNG** (w9907 and w9926,
  lothdesktop, Intel Arc B580 Vulkan, 1280x720, ffu main 7f91258dc's tree, `--new-game 7`): every pixel 0 under
  `--headless-window` and in a real window too, while the `.ffs` `shot` step of the same frame had the full picture.
  For a still of the frame, use the `shot "name.png"` step (or `--still`), not F12. The black F12 is a bug for its own
  request.
