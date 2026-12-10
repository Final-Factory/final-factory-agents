# unity-ui: Tour clips, frame times and captures

Moved whole from unity-ui SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **Tour traps from w4120.** (1) A `record` clip's frames (`<out>/clip-<name>/NNNNN.jpg`, where `<name>` is the step's name with each run of characters outside `A-Za-z0-9_-` turned into one `_`, so a path `a/b.c` gives `clip-a_b_c`: `DeckTour.Record`, `Safe`) are stored upside down: `ui_check.py
  flicker` reads them as they are, but a reviewable mp4 needs `ffmpeg -framerate 60 -i <clip>/%05d.jpg -vf vflip ...`,
  and you look at one frame before you publish (w4120 published two flipped mp4s first). (2) The player's seeded world
  (`-ffAutomationSeed`) is not an editor New Game: a placement that builds in the editor can sit on an asteroid in the
  player (seed w881: a station 12 tiles east never built its Spawner Chest, so `spawnerpower` failed; 14 tiles west
  built). Read each leg's `tour.log` for a failed setup before you read its stills. (3) A list fit that counts each row
  as one line overshoots its room when names wrap (`StationGridTable.FitHeight`): measure the gap from the last row (Net)
  to the window frame in the census, before and after, and compare it with the reference panel's. **Don't blame the
  list before you read the fit (w4487).** The French Station Grid's Net cut at 1280x720 classic 0.8 had no wrapped name
  (every row `lines` 1): a HUD piece's drawn rect sat 0.01 units inside the window's side, `SelectionColumn.GrowDown`'s
  strict `Keep` test took it as a floor, the window stopped at 559 instead of 599, and `WindowFit` scrolled the 1.7 units
  its parts could not give. When one language's window is shorter, compare its placed rect and height with English first,
  then run the leg with `-ffPanelTrace` and read the `[w4289 trace] grow down` and `[w4487 trace] fit` lines (max, want,
  parts, scrolls) before you change a row count.
- **A tour that ran `ffauto:console.run` has the dev console open over the bottom-left HUD (w1064).** A `record` clip then shows the console, not the
  queue or panel. Take a `shot` first (it closes the console); the frames of a tour clip at 1920x1080 ran at about 75 fps, so check
  `frames.txt` before calling a clip real-rate. `make_tour.py --clip` in the same folder does it.
- **Two `ffauto:console.run|debug.hang <s>` setup steps do not make two long frames in a row (w4311).** With a
  `{"wait":0.01}` step between them, the Quantum console's own opening frames fall between the two hangs, so a frame-time
  detector (the stalled-vSync switch) never sees a back-to-back pair: neither build 47 nor the fix tripped it (measured).
  Feed measured frame times into an EditMode test instead, or use a real heavy action: a 10k-structure blueprint pickup made
  two 3.1 s frames on a loaded machine, but only about 0.85 s on an idle one.
- **Clips at real rate.** `{"record": "<name>", "seconds": 4}` saves every frame as JPGs in
  `clip-<name>/` (with `frames.txt` for ffmpeg). Record each screen idle and while hovering and
  selecting. Never stitch the stills into a 1 fps "clip".
  **`record` runs beside the steps after it** (the game repo's `DeckTour.cs`, the `record` branch: "Runs beside the
  steps that follow it"), so follow it with `{"wait": <seconds + 1>}`, or the next step lands in the clip (w2505: a
  `ui.close|inventory` right after a 4 s `record` made all six clips show the bare world, and every clip leg ran again).
  Look at one frame of each clip before you encode the set.
  **Encode with the game repo's `scripts/deck_audit/clip_video.py <clip dir> <out.mp4> "<label>" --flip`**: it turns
  the frames upright and keeps each frame's real duration from `frames.txt`. A hand `ffmpeg -framerate <average>` call
  skips both (w4116: six mp4s came out upside down, the w819 trap again, found only on looking at a frame of the video).
  The frames come out **upside down** (w819: every `clip-*/NNNNN.jpg` is flipped vertically; the
  `shot` PNGs are not), so crop and `ui_check.py flicker --rect` in flipped coordinates, and make
  the video with `cd clip-<name> && ffmpeg -f concat -safe 0 -i frames.txt -vf vflip -c:v libx264
  -pix_fmt yuv420p out.mp4`; if `frames.txt` holds per-frame `duration` lines, it must start with
  `ffconcat version 1.0` and give each entry `option framerate 1000`, or the clip keeps about 25 of
  every 60 frames (w1491; project-memory `beast-clip-capture-and-slot-launch-traps` item 15).
  On a Linux PC without ffmpeg or pip (biscuit, w1684), `uv run --no-project --with pillow --with imageio-ffmpeg python`
  gives Pillow and a static ffmpeg (`imageio_ffmpeg.get_ffmpeg_exe()`; pass it as `FFMPEG` to `clip_video.py`). `ui_check.py
  flicker` holds every frame as full-size float32 even with `--rect` (its crop is a view), so about 600 frames at 1920x1080
  were killed for memory (exit 137): crop the frames into a new folder first (Pillow), and centre the crop and the
  `at` hover points on the window from a full frame of the clip, not from a guess at where it docks.
  `pr_evidence.py` only accepts a `Clips:` line that names `.mp4` files
  (with where the event is, "0 to 3 s"), so encode the before and after clips and publish them.
- **A tour clip's frame times are no timing evidence, and a list scrolled 0 px was never scrolled (w1908).** A tour holds
  no bench ticket, so its clips run beside other workers' timed runs: on beast the after leg's idle open clip had a median
  frame of 46.7 ms against 17.8 ms before, for the same screen, and its scroll clip half the frames. Time a scroll or an
  open in a bench player under an exclusive ticket (the game repo's `ContentShaderBench`), not from `frames.txt`. Read
  the tour log's `touch <name>: ... the list moved N px` line after every `touchDrag`: a positive `dy` drags the content
  up, toward the list's end; w1908's eight legs used `-3000`, logged "moved 0 px ... ended at 0", and their end-of-list
  stills showed the top of the list.
- **Capturing on a shared Windows PC (w803).** Several sandboxes' players run at once, so: (1) the title menu and New Game > Custom come from a Deck tour (`click` steps on `text:New Game`, `text:Custom`; the w764 `menus` part already does it): the agent channel refuses commands at the menu (`state_not_playable`) and posted mouse messages are ignored while the window has no focus, so do not hand-click the title screen. (2) `scripts/agent/peer.py` keys the players by role, so with other sandboxes' players up its `client` is often someone else's: read your own `AgentControl/session-<pid>.json` (port, token) and call the channel yourself. (3) `record_clip.py` fails there (it picks nvenc, which an Intel GPU lacks, and ddagrab grabs the whole desktop with other players' windows over yours): record with the tour's `record` step instead. (4) The channel serves 2 screenshots a second (HTTP 429 beyond), so a screenshot sequence is at most a 2 fps timelapse, never a clip for `pr_evidence.py`; say its fps.
- **Three capture traps of a two-peer notice check (w1432, FinalFactory #1915).** (1) A still taken from a player started with `-ffFeelFrames` (the frame dump behind a 60 fps clip) carries the dump's downscaled readback drawn upside down in the top-left of the frame: the v2 host still at 1920x1080 had a 1280x720 flipped copy over the top bar, and the critic rated it BROKEN; the same leg without the flag was clean. Take review stills from a run without `-ffFeelFrames` and the clip from a separate run with it. (2) `ui_look.py pack --brief <file>` mis-extracted a quote holding an apostrophe: Ben's "i'm ok with chat overlaying on the station controls, since its temporary" reached `b/words.md` as the heading "Ben, 2026-10-18:", so the critic graded an overlap Ben had accepted as BROKEN. Pass each quote with `--words "<quote>"` and read the pack's `b/words.md` before starting the critic. (3) In the editor, `UI.Structured.StructuredLayout.Forced = false` after a docked pass does not switch back while the layout is held (`_holds > 0` keeps the cached `IsOn`): call the private static `Refresh()` by reflection, which raises `Changed`, and confirm the layout from `ui_layout.py pins`' label (`1920x1080 undocked`) before taking a classic census. A before and an after from two editor sessions also differ in window places, which a critic reads as moves: take each pair in one session.
