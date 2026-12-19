---
name: ffu-drive
description: Run and look at Final Factory Universe (FFU), the Rust engine in Final-Factory/ffu - bounded headless runs, the `ffu` window, offscreen stills, clips and frame stats, the agent state API (`ffu-headless serve`, JSON-RPC - query, get, set as ops, step, watch, capture), the `ffu-mcp` sidecar that survives the engine's crash, and the hot-reload edit-to-running loop. Use when asked to run, inspect, screenshot or drive FFU, or to answer "why is this stalled" in an FFU sector; it replaces drive-game there (a goal-directed playtest is ffu-playtest, a server and clients ffu-multiplayer, a panel ffu-ui).
---

# Driving FFU

Every command here is an ffu binary or a cargo build in an ffu checkout (`/ff-agents:ffu-build-test` sets up the
toolchain and `$CARGO_TARGET_DIR`). Build the tools once, then call the binaries directly; `cargo run` rebuilds on
every call:

```sh
cargo build --release -p ffu-headless --features agent-api,fault-injection
cargo build --release -p ffu-mcp
cargo build --release -p ffu-client --features agent-api      # the `ffu` binary, with the agent API for captures
B="$CARGO_TARGET_DIR/release"                                 # or target/release
```

A sector starts from `--start factory:N[:seed]` (a generated factory of about N buildings), `combat:N[:seed[:turrets]]`
(Stingers flying at Gatling Turrets) or a `file.snap` a run saved. Every `ffu-headless` command ends with one JSON line
on stdout: read that line, not stderr, unless it fails.

`combat:N`'s Stingers stay round their camps (spawners 4 tiles in from each edge and corner); they do not fly to the
centre, whatever `scenario.rs`'s doc says. A turret at the centre never fires; one 8 tiles from a spawner fights
(measured, w2895 FP.22: combat:8 seed 3, a turret at (64,12) from tick 136 had 51 kills by tick 2403).

## Headless: run, inspect, measure

```sh
$B/ffu-headless run --start factory:20000:1 --ticks 256 --timings t.csv      # mean/worst tick ms, final_hash
$B/ffu-headless run --start factory:2000:1 --ticks 600 --save end.snap       # a snapshot to start from later
$B/ffu-headless inspect --start factory:2000:1 --ticks 200 --stalled 3       # stalled buildings and why
$B/ffu-headless inspect --start end.snap --at 64,2                            # one building
$B/ffu-headless phases --start combat:400:1 --ticks 600                      # µs per tick phase
```

`--threads N` runs the parallel phases on N threads (no thread count changes a hash). `--rate-mode [--doze-at T0]
[--redoze R]` and `--churn N` exercise rate mode. A timing you report needs the bench ticket
(`/ff-agents:ffu-build-test`, "Timing claims").

## The agent state API (JSON-RPC 2.0, one request per line)

`$B/ffu-headless serve --start factory:2000:1` reads requests on stdin and answers on stdout; `--port N` serves
127.0.0.1:N instead. Pipe a scripted session through it, one line each:

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"stats"}' \
  '{"jsonrpc":"2.0","id":2,"method":"query","params":{"stalled":true,"limit":5}}' \
  '{"jsonrpc":"2.0","id":3,"method":"get","params":{"x":64,"y":2}}' \
  '{"jsonrpc":"2.0","id":4,"method":"set","params":{"op":"remove","x":64,"y":2}}' \
  '{"jsonrpc":"2.0","id":5,"method":"step","params":{"n":16}}' \
  | $B/ffu-headless serve --start factory:2000:1
```

- Methods: `discover` (each method's params as JSON Schema; call it first), `schema`, `stats`, `get {x,y}`,
  `query {kind?, stalled?, rect?, limit?}`, `set {op: place|remove|set_recipe|insert, x, y, kind?, dir?, param?,
  item?, count?}`,
  `watch {x,y}`, `unwatch {id}`, `step {n?}`, `save {path}`, `capture {path, width?, height?, view?}`, `ui_tree`.
- **Whose ops `set` sends** (w6493, ffu #1265): sender 2 by default, the first player's connection, so the player
  gates apply (build costs, ownership, the server's own ops refused). `--sender 1` (the seed's) skips them: pass it
  only when the run needs the server's rights, and say so in its report. serve prints which on stderr before its first
  answer (`ffu-agent: set sends as sender 2, a player: the player gates apply`, or a `WARNING` line for a non-player
  sender), and every `set` answer carries `"sender"`. Before #1265 the default was 1, so an older build or a run that
  read "sender": 1 played with server rights. `ffu-mcp --sender` follows the same default. Dev tools still go out as
  the dev sender from a player's session (w6259).
- "Why is this stalled": `query {"stalled": true}` gives `stall_reasons` counts and each building's `stalled` text;
  `get` on one gives its `stalled` and the tile it `faces`, with the building there.
- `set` never writes the sector: it submits an op for the next tick through `Sector::submit` and answers the op and
  `would_apply`. `step` runs the tick that applies it; `get` then shows the result (measured, w2895: a `remove` at
  (64, 2), then `step`, then `get` answers "no building at (64, 2)").
- `capture` needs a renderer: serve from the client, `$B/ffu --headless serve --start ...`. Plain `ffu-headless serve`
  answers -32002. `ui_tree {index | x,y, width?, height?}` answers a building's inspector as a tree of nodes with
  bounds and focus (`/ff-agents:ffu-ui`). `insert` puts `count` of `item` into a Cargo Hold, all or nothing.

## The MCP sidecar

`$B/ffu-mcp --start factory:2000:1 --state-dir "$TMPDIR/ffu-state"` is an MCP server on stdio. Each method is a tool
`ffu_<method>` (`ffu_query`, `ffu_get`, `ffu_set`, `ffu_step`, ...), plus `ffu_engine`: the engine's pid, restarts,
snapshot tick and last crash. The engine is a child saved to `<state-dir>/last.snap` after every `set` and `step`; if
it dies mid-call, that call answers `isError: true` with the exit status and the engine comes back from the snapshot
(later ticks and all watches lost, submitted ops kept). `--engine $B/ffu` makes `ffu_capture` draw (measured, w2895: a
640x360 PNG on lothdesktop's Arc B580). To give a Claude Code session these tools:
`{"mcpServers":{"ffu":{"command":"<path>/ffu-mcp","args":["--start","factory:2000:1"]}}}` with `--mcp-config`.

## Looking at it: window, stills, clips, frame stats

```sh
$B/ffu --start factory:20000:1 --seconds 30                                    # a window; ends by itself
$B/ffu --start factory:20000:1 --warm 480 --still out.png [--view x,y,zoom]   # offscreen PNG, no window
$B/ffu --start factory:20000:1 --warm 480 --clip out.mp4 --seconds 10         # needs ffmpeg
$B/ffu --start factory:250000:1 --frames 600 --stats frames.json              # frame times
```

`--warm 480` first runs 480 ticks so smelters have output. In the window: WASD or arrows pan, wheel or +/- zoom, drag,
space pauses, `[` and `]` slow and speed the clock, F12 saves `ffu-shot-N.png` in the working folder, 1 to 5 pick
belt, miner, crafter, sink and remove (Tab the next), R rotates, a left click places and a right click removes.
`--pack DIR` draws each kind that has a baked model in DIR's `*.ffpack` (`ffu-bake` writes them). Always give a window `--seconds N` so nothing you start outlives your work.
**A still or clip for a person is drawn as Ben plays** (w4431, Ben on flat stills: "but why is it 2d ugly sprites?"):
`--look looks/ffu.look` (its 52 degree 3D camera, ffu #698/#723) and `--pack DIR` with models, never the bare flat
path (no look, no pack: top-down coloured quads). FFU ships no building models yet; the approved look was tuned on the
throwaway blockout pack, `python tools/mock-w4008/blockout_gen.py` from branch `w4008-ffu-3d-mock` (34 kinds; no
landing_zone, crafter or assembler), plus a sky pack. A kind with no model in the pack still draws as a flat tile on
z=0 under the meshes: say so beside the still, and never invent a model for it (FF1's exported models, PLAN M2.21).
**A still of the game as a player sees it** (w7597, ffu #1487; lothsahn: "The screenshots looked great. But the in game
stuff looks terrible"): `ffu --new-game N --still out.png --seconds 4 --size 1600x900` (or `--continue`, or
`--connect ADDR`). Since #1487 a player's route draws `looks/ffu.look` built into the binary with no `--look`, and its
`--still` is the window's frame: the ship's camera, the ship, the HUD and the minimap (measured on lothdesktop: the
still matched a PrintWindow grab of the real window). Before #1487 the player's window had no look at all (flat 8-bit
path; the launchers, the zip and `cargo build --release` never pass `--look`) and `--new-game --still` framed the whole
sector with no ship, so every agent still looked better than the game. Never show a `--start` scenario still with
`--look` as "the game"; `--look none` is the flat path.
A still of a live window on Windows (a `--connect` client, a launcher check): run `window_shot.ps1 -Out shot.png`
(beside this file) while the window runs. Never use a desktop grab: on BEAST other sandboxes' editors sit on top, and in
w3321 the grab showed slot2's Unity and none of the client. The script uses PrintWindow on the window itself, which drew
the client while it was covered (measured). It calls `SetProcessDPIAware` since w7597: without it, on a scaled screen
it grabbed only the top-left part (w3754's "half-size" 640x360 of a 1280x720 window; on lothdesktop at 200 % the
top-left quarter, 800x450 of 1600x900, measured w7597).
That held on BEAST, not everywhere. On lothdesktop (Intel Arc B580, Vulkan), w7621 found these routes failed for an
`ffu --new-game` window: `window_shot.ps1`'s PrintWindow and a GDI grab came back black, and the window's F12 offscreen
copy left out the ship (all measured). What worked was a dxcam full-screen grab cropped to the client rect, in this order:
1. `SetProcessDpiAwareness(2)`.
2. Find the window by its own exe name, then take its client rect and `ClientToScreen`.
3. `SetWindowPos(h, HWND_TOPMOST, 0,0,0,0, SWP_NOSIZE|SWP_NOMOVE|SWP_NOACTIVATE)` and wait 1 s.
4. Take the full `cam.grab()` and crop it. A region grab gave no frame. Run it under `uv run --with dxcam --with
   opencv-python-headless`.
5. Check that `GetAncestor(WindowFromPoint(centre), GA_ROOT)` is ours. Without topmost, other sandboxes' windows covered it.
6. Wake the display first (w7810, BEAST): with the monitor asleep, `cam.grab()` returned None every time ("no frame")
   while the window drew 60 fps. Call `SetThreadExecutionState(ES_DISPLAY_REQUIRED|ES_CONTINUOUS)` and nudge the mouse
   one pixel (`mouse_event` MOVE +1, then -1), wait about 3 s, then grab; that gave the full 1920x1080 client (measured).
7. Grab after 30 s, not before (w8362, ffu #1808, lothdesktop): a `--new-game` window's client came back black in every
   dxcam grab for the first 20 to 30 s after launch, then drew; keys sent at 34 s landed and the grabs showed them.
   `--still` and the F12 offscreen shot leave out the narrator's subtitle, so a subtitle check needs this live grab
   (all measured).

**Report a Bug in a script** (w9907, ffu #2816, lothdesktop, measured):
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

**Windowed fps A/B, a ground shadow, an own world from a snap:** [references/window-checks.md](references/window-checks.md).
A `window_shot.ps1` call takes about 5 s, so a dozen stills need about a minute of window. Copy `ffu.exe` to a name of your own (`ffu-wNNN.exe`) and pass
`-ProcessName ffu-wNNN`, so the grab never picks another sandbox's `ffu` window. Stills of `ffu --world --window` need
a zoomed-out view (`--view x,y,8`): a world:N:2:3 station keeps its buildings in a strip at one corner, so the default
zoom 24 at a station's centre shows empty floor (w3754: three blank stills). `--autopilot --fly-speed 10` flies
world:16's 534-tile tour in about 53 s.
**Filming a station order (Move, Land, route Go, Ctrl+Z) in the window with a `.ffs` script** (w8786, BEAST, ffu main
f1baf2d43, measured unless said): a fresh `ffu-server --start world:ride --listen 127.0.0.1:P` per take, then
`ffu-wNNN --connect 127.0.0.1:P --station 1 --hauler 1 --route --look looks/ffu.look --size 1920x1080 --seconds N
--ui-script take.ffs`, filmed with `record_clip`'s gdigrab route by the window's pid. Script lines that worked: `key l`,
`hover @screen:50%,60%`, `click @screen:58%,62%`, `wait 2s`, `dump`. `wait 500ms` hung the script: give waits in whole
seconds. The client has no `--help`; its flags are in `crates/ffu-client/src/main.rs`.
- The keys are Shift+L for Station Move Mode and L for Station Land Mode, in FFU (`keymap.rs`, `docs/play.md`) and in
  FF1 (its station order input code). A brief that says the reverse is wrong: check before you film.
- Land makes an order only when the click is on free tiles of ANOTHER station's grid (`docs/oracle/w8484.md`). From the
  hauler's own view (`--station 1`) the click made no order and drew no notice. Film it with `--station 2` and click a
  free tile there.
- Keep clicks off the Trip Preview panel, or they land on the panel and no order is made.
- In world:ride the station's body is never seen travelling: a Move or Land order shows as its marks, dashed line,
  chevrons and the route panel's rows only, and the status reads "Waiting at ..." throughout. Say so beside the clip.
- The FF1 side, in a built player that has no focus: an injected L or Ctrl+Z does not reach it. Press the HUD's Land
  button with a pointer click and send undo as the game's own station-group undo command (drive-game), and say both in the report. A route row's Go
  does nothing on the current stop, so film Go with two stops.
- `watch_video.py` on BEAST needs `uv run -q --no-project --with numpy --with pillow --with imageio-ffmpeg --with
  opencv-python-headless python`; a bare `python` stops with "No module named 'numpy'". Its vfx flags on a padded
  side-by-side clip (STUTTER, POP_OUT) come from the held last frame, not the game.
- Other sandboxes' windows covered takes twice though the window was filmed alone: look at a contact sheet of every
  take before you pair it.
**Riding a mobile station in `ffu --world --window --ship`** (w8772, BEAST, ffu main f6c0897ad, all measured):
`ffu-server --start world:ride`, then the window with `--view 2,1,40 --size 1280x720`. X boards hauler 1 when it is
within reach of the ship (the exit line's `"ride":{"riding":1,"rides":1,"drives":N}` proves it; the route is on, so the
hauler leaves the base and comes back: a `rides:0` run is a miss, start again on a fresh server). Riding, WASD or the
arrows drive and E/Q turn (`keymap.rs` maps both to `Key::Left`..; `ride.rs`). Send keys with `keybd_event` only while
the window is foreground. Three traps: `--look` lost the GPU device at start ("GPU device lost", 5 frames in 150 s,
thousands `skipped`), so the window showed stale frames, and a 1920x1080 window did the same: run it flat at 1280x720
(60 fps, `skipped` 0) and read `frames`/`skipped` in the exit line before you trust a still. On BEAST's scaled screen
(3840x2160 at 175 %) a dxcam grab cropped to the client rect was offset (the view's centre sat at the crop's bottom
edge): PrintWindow (`window_shot.ps1`, or `PrintWindow(h, dc, 3)`) gave the true picture. A ship an earlier client left
on the server stays drawn (the octagon marker): start a fresh server per leg.
**Timing a live window's picture against its sound on Windows** (w6369, subtitles against the narrator's voice):
`av_capture.py` beside this file. It grabs the window's client rect by Desktop Duplication (dxcam) on a 60 Hz grid,
records the speakers' loopback (soundcard), and puts both on one `perf_counter` clock. FFU draws through Vulkan, so
PrintWindow and gdigrab give no frames at 60 fps.
- Set `sys.coinit_flags = 0` before the imports, or soundcard's COM init clashes with dxcam's.
- Call `SetProcessDpiAwareness(2)`. lothdesktop's 4K screen at 200 % put the 1920x1080 client at physical (960,492).
- The client drew 28-32 fps there (measured), so the 60 fps file repeats frames. Time against the `new` frames in
  cap.json.
- To reach a later tutorial beat, set `AUTO_T`. It presses Skip only after 1.2 s with no subtitle. Faster skips let a
  Story clip (story_tutorial_end) cut the queue and drop beats.
- The loopback tap comes before the device's output latency, which this route does not measure.
`ffu --headless <cmd>` is `ffu-headless <cmd>`. Judge motion from a clip, not a still (`/ff-agents:watch-video`'s
viewing rules hold; its recorder is for Unity players).
**A clip of the `ffu` window itself (vsync, HUD, the real present path) uses `record_clip.py --pid`** (w8305, BEAST,
2026-12-04): `ffu.exe` runs as two processes and only one has a window, so take the pid whose `MainWindowHandle` is
not 0 (`(Get-Process ffu | Where-Object { $_.MainWindowHandle -ne 0 }).Id`, from a `.ps1` file: Bash expands `$_` in
double quotes). The newest one by `StartTime` is the windowless one ("no visible window for pid"). On BEAST `ddagrab`
gave no frame and the old ffmpeg has no `gfxcapture`, so `FF_CLIP_GRAB=gdigrab` with the window pinned on top gave a
clean 60 fps 1920x1080 clip (as watch-video's w5282 note says).
**Fleet ability clips** (w8740, BEAST, 2026-12-06, ffu main f1baf2d43; all measured):
- A `record_clip.py --pid` clip has no sound track (all ten of w8740's had 0 audio streams): say sound was not judged.
  A speaker loopback on a shared computer mixes in other sandboxes' games.
- `--start fleet` has one charge per ship kind, and aggressive ships fly off at the Stingers: one fresh launch per
  take, cast within about 10 s. A spent or absent fleet answers "No ships ready for this ability".
- `--start fleet:krillos` opened with 3 Krillos (fleet panel 3/10), one short of a charge (`ready_ships`,
  `crates/ffu-sim/src/sector/abilities.rs`), so Obliterator Disk never armed. `--start fleet:knights,krillos` has 4;
  press F (Passive stance) right after launch, or they die at the Stingers before the cast.
- Real input (`keybd_event`, `mouse_event`) reaches the window only while it is in front: pin it topmost first.
**Filming a death and its "Where you died" waypoint, or a pause-menu load, with a `.ffs` script** (w8849, BEAST,
2026-12-07, ffu main 233d2d1a5; all measured):
- Die more than 10 tiles from where the ship respawns. A private marker of ours is removed once our ship is within
  `ARRIVAL_TILES` (10) of it (`crates/ffu-client/src/waypoints.rs`, FF1's arrival radius), and the respawn point is the
  sector's middle, where a start puts the ship. Dying there, the waypoint was made at the death and gone before the map
  opened: six takes read as a missing-waypoint bug until a debug build showed the marker added and then removed. Fly
  off first (`key d hold 3s`), then die.
- An empty ship leaves no wreck and so no waypoint: loot something first (`click @wreck`, `click #wreck.take_all`).
- `#respawn.now` does nothing until its countdown ends (`expect #respawn.now timeout 40s`, then wait about 12 s), and
  the map (`key M`) does not open under the respawn card: respawn first, then open the map.
- `--saves` is refused together with `--connect`. A click on `#load.row.N` loads that save at once.
- End the clip before `--seconds` closes the window: a clip that outlasts it ends on whatever window was behind.
A connected clip (`--connect ... --clip`) draws the builder's notice, as the window does: a refusal, or FP.20's
"2 tiles taken" (ffu #654, w2895). Before that PR a clip drew panels but no notice, so no still could show one.
`--autodrag N` drags an N-tile belt line east from the free tile nearest the view's centre, then releases it.

## A live window for a person on their Mac desktop

When a person asks to see FFU on their own Mac (w6208, Ben on m5, 2026-11-26: "can youi open ffu on my m5 just so i
can check it out with my eyeballs"), this route worked, measured on m5:

1. **No ssh.** A worker shell on the Mac is already in the person's GUI session: `launchctl managername` prints
   `Aqua`. Neither ssh nor `launchctl asuser` is needed; a window you start opens on their screen.
2. **Build in a slot, then copy out.** `cargo build --release -p ffu-client` in your ffu slot (1 min 10 s warm on m5).
   Copy `$CARGO_TARGET_DIR/release/ffu` (to a name of your own, `ffu-wNNN`) and `looks/ffu.look` out of the slot into
   your temp folder, and launch the copy. The slot and its target go to the next worker once you release it, and its
   next build or clean replaces that `ffu`. The art packs are built into the binary, so the copy runs on its own.
   (A plain release build has no hot reload: that is the `hot-reload` feature, off by default.)
3. **Launch so it survives you.** Write a wrapper and start it with `ff-leftovers launch /bin/sh <wrapper.sh>`:

   ```sh
   #!/bin/sh
   cd <D>
   exec <D>/ffu-wNNN --connect 100.98.100.42:7778 --name <Name> --look <D>/ffu.look > <D>/client.log 2>&1
   ```

   7778 on biscuit is the shared FF1 world (7777 is the engine's test world); join as a client only, never restart
   it. Started this way neither the sweep nor `ff-leftovers end` ends it, and `ffu-slot release` left it running
   (checked with `pgrep -fl ffu-wNNN` after the release). Check the join in `client.log`: "following ...:7778 from
   tick N as client K". Your temp folder is deleted after your request closes; the running client keeps its binary
   open and goes on, but a relaunch needs a new build.
4. **A still of that window only.** Find its CGWindow number by the client's pid with a three-line Swift script, then
   grab just that window (works while other windows cover it):

   ```swift
   import CoreGraphics
   let l = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as! [[String: Any]]
   for w in l { if let p = w["kCGWindowOwnerPID"] as? Int, p == Int(CommandLine.arguments[1])! { print(w["kCGWindowNumber"]!, w["kCGWindowName"] ?? "", w["kCGWindowBounds"]!) } }
   ```

   `swift wid.swift <pid>`, then `screencapture -x -o -l <id> out.png`.

Tell the person the controls from the client's own key bindings (crates/ffu-platform/src/keymap.rs, docs/play.md):
WASD or arrows fly, M the full map, Esc the pause menu, whose Quit Game quits; closing the window quits too.

## Art previews

New or recreated art (a model, texture, material or effect under `art/`) follows the evidence-gate visual checklist,
items 5c (the art language: two solid main colours plus one bright, bloomy HDR accent) and 5o (w2895). Before a fresh
critic grades it or Ben sees it: a capture of the FF1 original as the built FF1 game draws it (its lighting, bloom,
camera, placement; if the built game never shows it, it is not rebuilt), and an `ffu` still of ours at the same zoom
beside it. Give the critic both, Ben's art-language words and 5o's four questions; never only the texture or model
file or the source pack. A flaw that comes back round after round goes to Ben as 2 or 3 different takes, not one more
near-match. The PR's `## Evidence` carries `Reference capture:` and `Art language:`, and
`python3 <evidence-gate>/pr_evidence.py --repo Final-Factory/ffu --pr <n>` passes before you ask Ben or merge.

- **FF1 stills come from a cached FF1 player, not an editor** (w7865, lothsahn: FF1 reference stills should "stop
  queueing for hours behind LothDesktop's game sandboxes"): brief them to the FF1 route in drive-game ("FF1 reference
  stills") and the evidence-gate visual checklist 5p: library first, else one batch for every queued request, from a
  cached master player at High with fps per still, in any free game sandbox on an unlocked screen, no editor.
- **Re-shoot every still after a main merge that touched the renderer, before the critic grades** (w4965, ffu #957):
  w5099 (FF1's lights and reflection probe in `mesh.wgsl` and `looks/ffu.look`) landed while the PR was open, and the
  merge moved every pair (mean change 5-20 levels a channel). The first critic had graded stills from the old shader.
  Build `ffu` from the merged tree, shoot after (built-in packs) and before (`--pack <dir of main's old packs>`) with
  that one binary, then run a fresh critic. A `--pack` folder must hold every built-in pack, `station_beam.ffpack`
  included, or the load fails.
- **Check a pack change with one binary and two `--pack` folders, and a model no scene places in `--gallery`**
  (w5193, ffu #976). Two commits' builds also differ by every other merge between them: 7bac4660 against main moved
  two trailer spots, from #970's assembler animation, while main's binary with the old and the new `buildings.ffpack`
  (each folder from `git archive <rev> art/ff1`) was pixel-identical at all six. A model the scene does not place
  (the FF1 trailer has no Dyson Segment): `ffu --pack <folder with only that pack> --gallery --view x,y,zoom`. Model i
  sits at x = 1 + the sum of (width + 1) of the models before it + its width / 2, y = 1 + the tallest model's height / 2
  (`packs::gallery`), so a change in one model's bounds moves every model after it and the row's y. The flat top-down
  view (no `--tilt`) ignores height: parts FF1 parks about 1000 tiles up drew flattened over the Battery, the
  printers, the bays and the Dyson Segment there, and never under `--tilt`. Shoot both.
- **FF1's glass is URP's specular setup, and its transparent blend is a plain alpha blend** (w4965): GlassDome has
  `_WorkflowMode` 0 with a teal `_SpecColor`, and `_BlendModePreserveSpecular` 0, so Unity blends the whole colour at
  the base alpha (0.141), as FFU's alpha blend does. The exporter writes `_SpecColor` as `KHR_materials_specular`; read
  a material's `_WorkflowMode` and `_BlendModePreserveSpecular` before you match a transparent one.

## Tuning a look file (`--look`)

`ffu --look looks/X.look` reads light, material, fog, sky, post-grade, camera and `ui.*` keys and reloads them live;
`looks/ff1.look` is FF1's own values, the reference to measure against. Learned in w4040 (ffu #729, 7 critic rounds):

- **Compare an effect with FF1 in FF1's view**: `--look looks/ff1.look --camera-angle ff1` (w9048: flat clips got CLOSE, this SAME).
- **Measure colour against FF1's stills, not by eye.** Render both looks at the same `--view x,y,zoom` (24, 48, 96)
  and compare the same pixels, classified on FF1's still: the grey tops' mean Lab a*/b* (pink = a* up, warm = b* up),
  the share of lit pixels with hue 290-355° (pink), the blue paint's Lab chroma and hue angle, and the orange strip
  against the top under it (WCAG ratio). Each round's critic named a fault the eye had passed (pink tops, teal paint).
- **Split toning moves more than it looks.** It is URP's soft light toward each tint, weighted by luma plus balance.
  A highlight tint with green at blue's level turned the grey tops pink (round 5); a cream one at balance 0.35 turned
  the blue paint teal (round 4). An amber sun alone washed the blue paint 20-40 % toward teal and grey (round 6); a
  bluer shadow tint (the paint is a mid-tone) and saturation 1.3 to 1.4 brought back FF1's chroma within its hue
  (measured). Warmer tops and cobalt paint trade against each other: find the balance point by a sweep (w4040 tried 46
  variants), and name it in the file's comment.
- **A glow about 2.5x FF1's is `ff1.look`'s old `light.glow`, not the pack** (w5188, ffu #1008). FF1's packs carry
  FF1's emission raw in linear HDR, so both looks draw it at `light.glow = 1` (ffu.look since w5115, ff1.look since
  #1008; w4008 had set 2.5). The Ancient Guardian's red strips read 80 linear before bloom against FF1's 31, and
  showed as a wide halo and fat seams. Before you blame a bake or the bloom, read `light.glow` in the look the still
  was taken with, and render once with bloom off (`post.bloom = 0`) to split glow from spill.
- **Glow over about 3 blooms the trim strips into red halos** on a dark frame (round 5): count red pixels where FF1's
  still is black.
- **Compare glows at FF1's own camera, and split the pixel before you tune it** (w5158, report r370). At FFU's tilted
  trailer camera (pitch 52, fov 40) the sun's highlight on parts that do not glow reads as cream glow flares; at FF1's
  camera (pitch 81.47, fov 60) they are gone. Read FF1's linear HDR before bloom at the pixel (a RenderTexture
  readback in the FF1 editor) with its sun shadows on and off, and split it into emission and lit terms: the
  generator core's emission matched (FF1 0, 0.49, 6.79 against FFU 0.01, 0.61, 8.38), and the gap was FF1's sun shadow
  over the recessed core (lit FF1 0.57, 0.44, 0.53 against FFU 1.06, 0.72, 0.70). A knob taking the sun off glowing
  texels fixed that core but flattened the fusion reactors' ring lines, which FF1's sun does light: only shadow maps
  tell a recessed glow from an exposed one (w5162).
- **A still of a building a player cannot place yet comes from a free-build snapshot shot with `--continue`** (w8688,
  ffu #2029, the Circuit Module). The build menu lists only items with no feature toggle and a new game charges for
  buildings, so `--new-game` cannot show it. Place it through the agent API: `ffu --headless serve --start
  new:<seed>:free_build` with `set {op: place, kind, param, x, y, dir}`, `step`, then `save` to
  `<saves>/world-<seed>/snap-<tick as 20 digits>.bin`; shoot on the player's route with `ffu --continue --name <x>
  --saves <saves> --size 1920x1080 --seconds 4 [--view x,y,zoom] --still out.png` (the player's camera, ship and HUD).
  Say beside the still that it was placed this way.
- **Before you bake an FF1 building, read its prefab for `GreenChannelEmissionPropertyAuthoring`** (w8688): it bakes
  the material's `_EmissionAG` glow black, so bake with `tools/ff1_state.py <model>.gltf --dark <material>` unless an
  FF1 system lights it. Lit, the Circuit Module drew a washed-out mint block beside FF1's blue chip.
- **Check a critic's colour or shape finding on an imported model against the export before you re-bake** (w8688):
  print the mesh's up-facing triangles with their palette UVs and the palette's texels. The critic's "blue plate
  missing beside the port" was FF1's hard shadow on a face the mesh has in grey, and its "traces paler" were the same
  texel as port bars that matched FF1. A finding the pack does not hold (shadow softness) is the renderer's: hand it up.
- **Stills or timings that come out byte-identical mean the change never reached the frame: print its inputs first**
  (w5162, ffu #971; w5170, ffu #973). A shadow-reach change gave identical stills because three imported trailer models
  report about 1000 tiles of height (`model.max[2]`), which widened the map 8x (texel 0.209 tiles against URP's 0.0265);
  fixed by `RECEIVER_TOP` in `shadow.rs`. And `ffu --frames --stats` ignored `--look` before #973, so a shadows on/off
  A/B timed one frame twice. Before you grade or time a look, debug-print the values it feeds (the fit's `top`, texel,
  the light's shadow strength) once per side. FF1 refits its shadow distance every frame from the camera's height
  (`SceneLightingController.FitShadowDistance`, min(camY x 1.4 + 60, 1400)), so the URP asset's distance is not it.
- **Time a gallery or a tilted camera with `--clip`'s `render_and_readback_ms`, not `--frames`** (w5314). `ffu --frames`
  (`frame_bench`, `crates/ffu-client/src/bench.rs`) ignores `--gallery` (art/ff1 gave `buildings 0, meshed_last 0`)
  and `--tilt` (its camera is `--view` or `scene.fit`), so a sampler or mesh change times as no change. Use
  `ffu --pack art/ff1 --gallery --look looks/ff1.look --view 60,6,60 --tilt 18,0 --size 1920x1080 --clip c.mp4
  --seconds 5`: its last JSON line (`"mode":"clip"`) has `render_and_readback_ms` p50, mean and p99 over 300 frames
  (`--fps` is refused without `--connect`). Check one still of the framing first: the default gallery view at a low
  tilt is a thin line of models (lothdesktop Arc B580, measured).
- **A `--clip` frame-time A/B needs `--warm 0` on a snapshot with a queued op, and no encoder beside it** (w8680,
  ffu #1998, lothdesktop Arc B580). `--warm` defaults to 64 ticks for a still or a clip: a snapshot whose op is queued
  about 3 s on (w8556's `portal_fold.snap`, the pickup on tick 66) had already played it, and every frame showed empty
  sky with `"buildings":0`. Check one frame of each leg before you time. With the real ffmpeg the per-frame
  `render_and_readback_ms` ran 13 ms for the first dozen frames, then 24 to 39 ms at the median once x264 took the
  cores, with run-to-run swings of 5 ms. A stand-in `ffmpeg.exe` first on PATH that only reads stdin to the end (ten
  lines of Rust, `rustc -O`) gave 11.5 ms with p95 12.7 (measured). Even so, on a busy xlarge computer under the
  exclusive ticket, the median over 12 interleaved rounds carried about 0.3 ms of noise (builds that draw the same
  frame differed by up to 0.36 ms), so this route cannot settle a 0.2 ms question there. The summary line covers the
  whole clip: for a time window, print each frame's time yourself (one `eprintln!` after `render.push` in
  `stills.rs`, the same line on every build).
- **Time motion (a spin rate, a period) from the offscreen clip, not a connected one** (w8020). A connected clip
  (`--connect`/`--continue ... --clip`) schedules frames on wall time: on a busy machine it falls behind (its end
  line's `late`: 531 of 900 on BEAST), then draws late frames back to back to catch up, so motion in the video looks
  slow in spells while the game's frame clock is fine (a first critic called the woken obelisk's spin "different from
  FF1" for this). `ffu --start <snap> --clip out.mp4 --seconds 30 --view x,y,zoom` steps a fixed 60 fps clock: the
  woken obelisk measured 15°/s there, frames matching every 24.0 s, as FF1's.
- **Colours are numbers, not hex**: `#` starts a comment in a look file.

## The edit-to-running loop (hot reload)

```sh
cargo run --release -p ffu-client --features hot-reload -- --start factory:20000:1
# edit crates/ffu-sim, then in another shell:
cargo build --release -p ffu-client --features hot-reload
```

When the rebuilt `ffu` has sat unchanged for 0.5 s, the window saves its sector and restarts as the new build from
it, with the same camera and no warm-up. On Windows the window runs from a copy in `target/<profile>/hot-reload/`,
since cargo cannot replace a running `ffu.exe`. An edit that changes the snapshot layout follows the snapshot rule
(version bump, old decoder kept). `tools/measure_edit_loop.sh [ROUNDS] [OUT_DIR]` times the loop under a bench ticket
and writes `rounds.csv`; it needs a display.

## When it crashes

Every ffu binary writes a crash report on a panic, and a monitor process writes a minidump on a native fault, to
`FFU_CRASH_DIR` when set, else the platform's folder (`%LOCALAPPDATA%\FinalFactoryUniverse\crashes` on Windows,
`~/Library/Logs/FinalFactoryUniverse/crashes` on macOS, `$XDG_STATE_HOME/ffu/crashes` on Linux), named
`crash-<app>-<ms>-<pid>.txt` or `.dmp`. Set `FFU_CRASH_DIR="$OUT/crashes"` for a run you start, so its reports stay
in your folder.

```sh
cargo build --release -p ffu-crash --features symbolicate --bin ffu-minidump
$B/ffu-minidump "$OUT/crashes/crash-ffu-<ms>-<pid>.dmp" $B/ffu        # the crashing stack with file:line
./tools/check_crash_report.sh $B/ffu-headless "$OUT/crash-check" $B/ffu-minidump   # plants a panic, segv and abort
```

The symbols come from the binary's own debug info (the release profile keeps it), so symbolicate with the exact
binary that crashed.
