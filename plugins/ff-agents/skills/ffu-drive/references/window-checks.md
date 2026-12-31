# Window checks: fps A/B, ground shadows, own worlds, Report a Bug, F12

## Windowed fps A/B

**Windowed fps A/B** (a change only the window draws, such as our ship): run `ffu --size 1920x1080 --seconds 60` with a
fresh `--saves` folder per leg. At exit the window prints one stats line, `{"mode":"window","adapter":...,"fps":...,
"frame_ms":{"mean","p50","p95","p99","max"}}`; grep `^{"mode":"window"` from its log. `--frames N --stats` is offscreen
and draws no ship. Interleave the legs (before, after, after, before) under one exclusive bench ticket. On a busy
xlarge computer the rounds drift: in w7621 both sides lost 10-16 fps from round 1 to round 2 (measured).

The stats line holds other fields between `"fps"` and `"frame_ms"`: grep `"fps":[0-9.]*` and `"frame_ms":{[^}]*}`
separately (w9145: one pattern across both matched nothing in all four legs).

**An inspector-open leg on `factory:N`: find the crafter by scanning ticks, not one query** (w9989, lothdesktop,
ffu main ff24de36, measured). `factory:20000:1`'s crafters craft in bursts of their 5-10 tick recipe and then wait for
input, so `query {kind: crafter}` at tick 480 (or 1500, 4000) found 0 of 1078 with progress > 0. Step one tick at a
time from 470 for 600 ticks and count each crafter's ticks with progress > 0: 1069 worked at some point; the
robotic_parts crafters (index 20 at 20,0, 453 at 20,4, ...) worked 135 of 600. Then `--view 20,4,24` and the script
`wait 3s / hover @tile:20,4 / wait 1s / key I / expect #inspector.progress timeout 10s / dump / wait 35s` opened
"CRAFTER #453" in every run (the dump is on stderr, with the `{"ui_script":"pass"}` line; the fps line is on stdout).

**Per-zoom fps cells** (w9863, lothdesktop Arc B580, ffu main 08781a48, measured): a `--ui-script` closes the window
when its last line ends, before `--seconds` runs out. A script of `wait 3s / scroll @screen:50%,50% -5 / wait 1s` with
`--seconds 25` exited at `"seconds":4.34`, so the exit line timed mostly the default zoom before the scroll. End such a
script with a long `wait` (`wait 20s` gave 23.4 s). The exit line covers the whole run, so time one window per zoom:
no scroll for in, `-5` notches for mid, `-45` for far (the farthest notch, 9.35 px/tile at 1080p against the default
77.94). `--view x,y,zoom` gives the flat top-down camera (no tilt, `frame_loop.rs` camera init), not the player's.

**Stills from a ui-script, and diffing them** (w9887, lothdesktop Arc B580, ffu 13f7d75a vs 7214797c, measured):
- From Git Bash on Windows, `shot "path"` needs a Windows path (`V:/ffw/tmp/ffa-x/far.png`). A `/tmp/...` path fails
  with "The system cannot find the path specified (os error 3)".
- A before/after pixel diff of window stills needs same-binary controls. The fog wall and the star twinkle drift with
  time, and the sim tick reached at one script moment varies between runs. One after run reached tick 949 while the
  others reached 459-552, and that pair differed in 51.9 % of pixels (>2/255) from drift alone. At similar ticks the
  pairs differed as follows: before vs before 8.5 %, after vs after 0.23 %, before vs after 2.0-2.3 %. Every one of
  those diffs was in the fog and the stars. Take at least two stills per side, and call a before/after diff a change
  only when it falls outside the same-binary spread or lands somewhere other than the fog and the stars.

## A sun shadow on the ground needs a mesh to fall on (w9145, measured on lothdesktop)

Flat-quad floors (connectors) never sample the shadow map, so a ship's shadow over connectors shows nothing before or after a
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
- **F12 (`Key::Screenshot`) writes the presented frame** since ffu #2824 (w9928): `ffu-shot-N.png` is read back
  from the swapchain as the bug form's shot is, HUD and subtitle included. Before it, F12 redrew the world offscreen
  on fresh renderers with no sight discs, so the fog was 1 everywhere and every pixel was 0, in a real window and under
  `--headless-window` (w9907, w9926). Checked on lothdesktop (Arc B580 Vulkan, 1280x720, `--new-game 7`): `shot
  "frame.png"`, then `key F12`, compared, mean diff 0.39 a channel in a window and 4.5 headless. A surface without
  `COPY_SRC` still takes the offscreen copy (`Scene::offscreen_copy`). That copy must be given every per-frame upload
  the window's renderers get (sight, fog field, floor, light), or it draws black again; `scene.rs`'s
  `the_offscreen_copy_draws_what_the_frame_drew` fails on a missing sight.

## Filming an ffu window on LothDesktop (w9880)

**LothDesktop's worker sandboxes cannot capture an `ffu` window off the desktop** (a client's own `--clip` works: below) (w9880, 2026-12-19, all measured). `gfxcapture` was
refused with 0x80070005 because the worker is fenced at Low integrity. `ddagrab` answered "Desktop duplication access
denied" while the monitor slept (Win32_DesktopMonitor Availability 8), and `SetThreadExecutionState` plus a mouse
nudge did not wake it. `gdigrab` recorded 112 s of black. The game cannot film a scripted run itself either:
ffu-client refuses `--clip` with `--ui-script` outside `--world` (`crates/ffu-client/src/args.rs:1002` at fb46b111).
Record a 3 s `record_clip.py --pid` test of any window BEFORE you build. If it gives no real frames, hand the filming
to m5, which allows non-timing work. w9986 filmed it there and read the bar's fill from its pixels on every frame,
because `watch_video` locked onto a cinematic's flash and not the bar.

### What does film there: a client that renders its own clip, and a second one that clicks (w10237, 2026-12-24)

Only capturing the desktop fails. `ffu --connect` with `--world --clip` renders and encodes the frames itself, so a
worker on LothDesktop filmed a scripted change at 60 fps (measured). `--clip` refuses `--ui-script` outside `--world`,
so split the job over one server:

1. `ffu-server --dir <new folder> --start world:ride --listen 127.0.0.1:<port>`
2. The camera: `ffu --connect 127.0.0.1:<port> --world --clip out.mp4 --fps 60 --seconds 40 --view 56,6,14 --size 1920x1080`
3. The hands: `ffu --connect 127.0.0.1:<port> --station 1 --hauler 1 --route --headless-window --ui-script take.ffs`

Start the script with `expect #route.status text~"In transit to Salt Flat" timeout 60s`, so a before and an after act at
the same moment. Film while no cargo build runs: takes made during one played unevenly, in flights nobody touched
too, and the takes after it ended were even (measured; the load as cause is a guess).

A `window_shot.ps1` call takes about 5 s, so a dozen stills need about a minute of window. `--autopilot
--fly-speed 10` flies world:16's 534-tile tour in about 53 s.
