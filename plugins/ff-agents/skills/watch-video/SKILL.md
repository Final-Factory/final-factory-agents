---
name: watch-video
description: "Use before any trailer or video goes to Ben, and to verify ANY change to VFX, shaders, particles, animations or camera feel (screenshots alone never count): watch a video with its sound and judge cuts, pacing, dead air, music edits and loudness; record and review 60 fps clips (record_clip, watch_video --mode vfx: lifetime, pops, flicker, judder, frame by frame, against the approved clip)."
---

# watch-video: review a video the way a viewer would

**Scripts** (w2012): this skill's scripts are in `$FF_SKILLS/watch-video/` (`python "$FF_SKILLS/watch-video/record_clip.py"`; PowerShell `$env:FF_SKILLS`). FF Factory sets `FF_SKILLS` for its workers to the `skills` folder of the ff-agents plugin the session loaded; without it, the folder is the "Base directory for this skill" Claude Code printed above this text. Never search a disk for them: `find / -name ui_look.py` walked all of lothsahn's C: ("Stop messing with my c:"), and FF Factory's guard refuses a search of `/`, a drive or a home folder.

Frame grabs and shot lists miss what a viewer notices at once: a shot that sits after the player
stops, a music chop, combat that is one clump of enemies, a camera that is too close. This skill
measures those things with timestamps, gets a whole-video opinion WITH sound, and hands you the
images to judge the rest yourself.

## Visual effects: record a clip, then review it (the rule)

Any change to visual effects, shaders, animations, particles, camera feel or other visual presentation is
verified with short **60 fps clips, before and after**, from gameplay angles, covering the effect's whole
lifetime, reviewed with `watch_video --mode vfx` against a written description of the intended look, plus
stepping through the frames. **Screenshots alone do not count.** The PR links the clips and the review
report. Once Ben has approved a look, compare against that approved clip, not just the previous build. Effect specifics
(shaders, materials, prefabs and systems of the combat effects): the game repo's `Documentation/Combat-VFX.md`.

**Where review media goes** (w309, Lothsahn 2026-10-03): publish the stills, clips and review report with FF Factory's `publish_review` tool (`mcp__sandbox__publish_review` in a BEAST sandbox, `mcp__machine__publish_review` on a machine; `topic`, `files`, `note`). It puts them in the review folder on BEAST (`F:\ffsb\_review\<topic>\`) and answers the paths to put in your report and the PR. Never ssh, scp or copy review files across machines. A session without the tool (FF Factory not yet updated) keeps them in its worktree, lists the local paths, and says they are not published.

**This tool is a second opinion, and you are the one who looks** (2026-10-02, after three fixes merged on
evidence for a different claim; `evidence-gate`, `checklists/visual.md`). The clips come from a built player
and the real event, each clip contains the event (name the frames), the intended look starts from the
person's own words, and nothing merges while the review is pending. `watch_video` and its blind model
review have passed clips that did not contain the event, and agreed with a mistake the brief described as
intended.

**New art or VFX: iterate in a Live view session first, record the clip last (w1498).** The clips below verify a look
that is already settled. While it is being made, offer the person a Live view session (FF Factory's `live_view` tool;
Ben, w1498: "keep in mind the knobs arent as important as me just being able to iterate conversatoinally with the agent
to improve the art model or vfx") on the asset in its real scene with the game's lighting, after the 2 or 3 concept
stills (evidence-gate `checklists/visual.md` 5e). Make whatever change they describe (shader, material, VFX Graph, mesh,
a new layer); knobs are optional. How it works, what updates without a reload and the measured round trips (a shader
edit shows in seconds, a C# change takes minutes): project-memory
[live-view-asset-iteration](../project-memory/memories/live-view-asset-iteration.md); the game repo's
`Documentation/Live-View-Knobs.md` lists the knobs that show nothing. Then the final values go in the normal PR flow
with a smooth built-game clip (recorded as below), and you stop the Live view and the editor.

1. **Write the intended look** in a few lines (`look.md`), starting from what the person said, quoted. Then:
   shape, size next to the ship, colours, how it starts, how long it lasts, how it ends, what it must not
   do. A look you wrote alone can describe the bug as the goal.
2. **Record before and after** with `record_clip`. It records in real time what the screen shows (the
   simulation runs on wall-clock heartbeats, the VFX clock on frame time, so a frame-by-frame offline
   recorder like Unity Recorder would put them out of step):
   ```sh
   record_clip --player --effect afterburner --name ab_before            # a built player, over its agent channel
   record_clip --player --effect afterburner --name ab_after --review "$(cat look.md)" --compare <ab_before.mp4>
   record_clip --unity --name frenzy --seconds 4 --lead 1 --crop W:H:X:Y  # the editor: fire it yourself (MCP) when RECORDING prints
   ```
   Named effects (`--effect`): `afterburner`, `engine`, `bat-exhaust`, `plasma`, `frenzy`, `guardian`,
   `obliterator`. They send `ffauto:` verbs over the game's agent channel, so the player needs
   `-ffAgentControl true -ffAgentControlDev true` and must be launched from the slot pool. `--do
   "ffauto:..."` fires any other command, and `--pre` runs set-up first. Frame the effect first (e.g.
   `ffauto:camera.zoom|600`, UI hidden). The clip is a constant-60-fps MP4 in `<tmp>/vfx_clips/`, with
   `<clip>.json` recording when the effect fired. `watch_video` anchors on that time.
   **Beside a scenario run** (`ffnightly.py run --scenario`, which leases this worker's player slot and starts the game
   itself): `--player` follows the lease to the game the runner started (its child, else the player running from that
   slot's folder), never the windowless runner (w4823: it took the ffnightly python, pid 28000, and failed with "no
   visible window"). Start it once the game window is up; before that it says the runner "runs no game yet".
   **A nightly run's player pid, for `--pid`**: `python scripts/nightly/player_slots.py mine` names each player running
   from your leased slots (`pid`, its `slot`: `K-0` the host, `K-1` the clients; `lease_pid` is the runner's), and
   `running: false` until one is up (w4956, game repo #4067; before it, `mine` named the runner, 37488 against the host's
   37576 on lothdesktop). On a checkout older than that: `Get-Process finalfactory` whose `Path` is under
   `players\slotK-0` and whose `MainWindowHandle` is non-zero.
   **It can take up to 13 s to start recording** (measured on lothdesktop: w4805's MARK at 19:23:20, its clip stamped
   19:23:33; 3 s and 1 s in other takes), so a recorder started on a short leg's log line misses the leg (a 9 s pad turn was lost). Start
   ONE long clip (`--seconds` the whole scenario) when the scenario prints its MARK, and cut the legs from it after.
   **Not beside another worker's timed run** (w1750, lothsahn: "Why is the game player running if the worker has an exclusive lock on beast?"): while another worker holds the machine's bench lock for a timed run, `player_slots.py launch` (every launch path), `record_clip` and FF Factory's shell guard refuse a player or a clip there, with `bench lock held by worker <id> (...), until HH:MMZ`. Move the work to another machine, or wait: `--bench-wait <s>` (or `FF_BENCH_WAIT_S`) waits up to that long and starts when the hold ends. Your own timed run's players pass. `python scripts/bench/bench_queue.py status` shows the queue; the game repo's `Documentation/Bench-Lock.md`, "No players or clips beside a timed run". `record_clip` exits 76 when refused.
3. **Review** (`--review`/`--brief` runs it for you): `watch_video clip.mp4 --mode vfx --brief look.md
   [--compare approved.mp4] [--frames 2.4-3.1]`. Read `report.md`, then LOOK at `frames.jpg` (every
   frame of the effect's life, numbered), `sheet.jpg`, `compare.jpg` (the reference and this clip side
   by side, row by row from each onset), and `gemini.md` (a blind review at 10 fps; about $0.01 a clip).
   `frames.jpg` is the whole frame at 320 px and at most 60 frames, so a longer window skips frames. For a
   transition on one object (a ship stretched into a hole, a hull dissolving), run the evidence-gate's
   `transition_strip.py <clip> --from <s> --to <s> --crop W:H:X:Y --track X,Y` for every frame cropped on it, pops
   framed in red, one-frame jumps and lunges in the object's place in orange and colours that are not its own in
   magenta; a
   `SNAP`, "disappears", JUMP or RECOLOUR from the review during the transition is answered with that strip, never
   explained away (evidence-gate `checklists/visual.md` 5h-5j; w1470, the Guardian vanishing mid-swallow, w1686;
   w1685, the ship jumping to the hole's centre and turning purple, w1816).
4. **Put in the PR**: the before/after (or approved/after) clips, `report.md`, and your verdict against
   each line of the intended look, with frame numbers, as the `## Evidence` section the `evidence-gate`
   skill describes (`checklists/merge.md`; `pr_evidence.py` checks it before the merge).

VFX flags: `SNAP` (the picture changes abruptly mid-effect: a part appears or vanishes in one frame),
`POP_IN` / `POP_OUT` (full strength within a frame; no fade), `FLICKER`, `STUTTER` (repeated frames
while moving), `EFFECT_CUT_OFF` / `EFFECT_MISSED_START` (record longer / raise `--lead`), `NO_EFFECT`.
On the Afterburner v2 capture it found the big plume collapsing into the thin trail in one frame
(f164 to f165), and Gemini, reviewing blind, described the same moment.

Recording notes:
- **macOS**: ScreenCaptureKit (`mac/sckrec.swift`, compiled on first use) records the window even
  when it is covered, but delivers ~58 fps with gaps, so ~25% of frames are repeats. Judge judder on
  Windows. It can also freeze mid-clip (w375, m5: the picture held 7+ frames, then a barge seemed to
  vanish mid-screen, and the blind review called it POP_OUT/SNAP), and it hung 24 minutes after its
  player quit, writing no mp4. Before believing a pop, count freezes:
  `ffmpeg -i clip.mp4 -vf freezedetect=n=0.0005:d=0.08 -map 0:v -f null - 2>&1 | grep -c freeze_start`
  (clean 24 s takes gave 0-2, the bad one dozens of 0.3-0.5 s freezes) and re-take. Give the player a
  quit timer longer than the whole recording leg (`-ffSoloQuitAfterSeconds`), and end only a hung
  `sckrec`/`record_clip.py` process, never the player or the editor.
- **Windows**: with ffmpeg 8+ (`gfxcapture`), `record_clip` records the game's own window by its handle (Windows
  Graphics Capture), whatever covers it (w1934, lothdesktop: the screen fallbacks recorded another sandbox's Unity
  splash over the player, exit 0); if it gives no frame in 8 s it falls back to `ddagrab` (`FF_CLIP_GRAB=ddagrab`
  starts there). `ddagrab` records the window's client area off the monitor, so whatever covers the player is
  recorded: `record_clip` therefore pins the player topmost (`SetWindowPos HWND_TOPMOST`, no focus taken) for every
  desktop grab and restores it after, on an error or Ctrl-C too; it refuses to record when the pin fails, or when a
  window still covers the player once pinned. While it records, it samples the window stack over the player
  (`WindowFromPoint` on a 6x6 grid, every 0.25 s); a window that raises itself over the player mid-take (another
  worker's pin) is printed and the clip is refused with exit 1 (kept on disk for a look). W2408 (BEAST, 2026-10-27):
  with a window over the player, the pinned clip showed only the player (0 of its pixels in 3 frames), a plain
  `ddagrab` still showed the window, and a window that re-raised itself every 100 ms was caught. Before it (w2380), two
  BEAST takes recorded a browser and another sandbox's editor over the player, exit 0. Toasts and click-through
  overlays escape the check. If `ddagrab` delivers no frame (Desktop Duplication stalled; w1086)
  `record_clip` falls back to `gdigrab` after 8 s (`FF_CLIP_GRAB=gdigrab` starts there; with an ffmpeg older than 8
  it refuses instead and asks for it: w5282 on BEAST, 2026-11-23, screen unlocked, ddagrab gave no frame twice and
  `FF_CLIP_GRAB=gdigrab` with the player pinned on top gave clean 60 fps clips of the game alone). A player launched
  by a script must be raised with `SetWindowPos` argtypes set (a 32-bit HWND_TOPMOST does nothing on 64-bit Windows),
  and the old nightly player may ignore `-screen-width`: `ffprobe` every clip's size before comparing two. It must run in the logged-in desktop
  session: from a shell outside it (session 0, or the ops worker's ssh; a worker's own ssh is refused, w7344), launch it
  with `schtasks /create ... /it` then `schtasks /run`.
  **A hand-rolled `dxcam` capture needs OpenCV and a real-time writer** (w8070, BEAST, 2026-12-03). `dxcam.create(
  output_color="RGB")` imports `cv2` for the colour convert: run it `--with opencv-python-headless`, or the first
  grab raises inside the capture thread and a script that waits for the first frame hangs with no error (two FF1 takes
  captured nothing). Wrap the thread's body in a try that prints, and give the wait a timeout. Write frame k as the
  latest grab at `t0 + k/60`, repeating the last frame when a grab is late (`grab` returns None when nothing changed):
  a loop that writes one frame per grab and catches up in bursts made a "60 fps" mp4 that played 25-40 fps stretches
  fast (3130 frames over 52 s). Count the fresh grabs per 4 s to read the game's own frame rate.
- **Windows, a desktop shared with other agents (w1058, lothdesktop)**: record the window, not the screen:
  `ffmpeg -init_hw_device d3d11va -filter_complex "gfxcapture=hwnd=<hwnd>:max_framerate=60:capture_cursor=0,hwdownload,format=bgra,fps=60"`
  (Windows Graphics Capture, ffmpeg 8+) records the player's own client area whatever covers it. Other sandboxes'
  players opened over ours on both monitors and pinned themselves on top, so `ddagrab` clips showed their game, not
  ours; and pinning yours on top covers theirs. Both `ddagrab` and `gfxcapture` deliver no frame while the monitor is
  asleep (GDI still does, which hides the cause): wake it with one zero-distance `SendInput` mouse move, then hold
  `SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED|ES_DISPLAY_REQUIRED)` for the recording
  (`ES_DISPLAY_REQUIRED` alone does not switch a sleeping display back on). The game repo's
  `scripts/narration/record_story_cinematic.py` and `specs/w884-one-tutorial/oswin.wake_display()` do both. Stop a
  window capture before its window closes: one closed under it never wrote the mp4 index.
- **`fired_at` is not when the event happened; anchor the clip to heartbeats** (w3993, lothdesktop, 2026-11-12): on a
  slot-pool player the command landed about 2 s after `<clip>.json`'s `fired_at` (measured), since `record_clip.py`
  stamps it before `ch.cmd` sends the command and the agent channel looks the player up first. To time an edge to the
  heartbeat (a beam that must appear "within one heartbeat"), fire it yourself and nudge the camera one unit
  (`ffauto:camera.focus|x+1|..`, then back) just before the command and again the moment a polled flag flips (e.g.
  `station.state`'s `coreFlying`): each nudge is a one-frame jump in the clip (mean grey-frame diff of consecutive
  frames), and its reply carries the `heartbeat` it ran on. At 20 UPS (w4404) a heartbeat is 3 frames of a 60 fps clip (3.75 at the
  old 16 UPS); two nudges 310 heartbeats apart at 16 UPS predicted f1352.5 and showed at f1351. Polling ~220 times a second shows as `STUTTER`;
  take an unpolled clip beside it.
- **The build audit's players have no window** (w2790, lothdesktop, 2026-11-01): the game repo's
  `scripts/audit/run_build_multiplayer_audit.sh` starts its host and client with `-batchmode`, `--graphics` too, so
  `record_clip --pid` stops with "no visible window for pid". To film a scene in a built player, launch a windowed solo
  player from the slot pool: `python scripts/nightly/player_slots.py launch --detach <exe> -- -ffSoloNewGame 1
  -ffSoloFlatMap true -ffSoloQuitAfterSeconds 420 -ffAgentControl true -screen-fullscreen 0 -screen-width 1920
  -screen-height 1080`. Drive it with `python scripts/feel/agent_chain.py ffSoloNewGame "ffauto:a;ffauto:b"`, which
  retries until the game is playable (`blueprint.place`, `terrain.place`, `player.setposition` and `camera.focus` all
  ran there). Then run `record_clip --pid <its pid>`. Place enemies last and record within a second or two: a Razor
  Spawner killed the player in under 25 s, and the first take filmed only the death screen. That audit's default port
  7777 is often held by another sandbox's audit (exit 2), so pass `--port`.
- **A placement sent with `--do` shows seconds later; the `Clips:` time is the frame it shows** (w5125, lothdesktop,
  2026-11-22): `record_clip --do "blueprint.placewaiting|<bp>|x|z" --lead 3` sent it at 3.00 s, and the ghosts first
  drew at 5.27 s (master player) and 5.38 s (branch player), measured by counting their green pixels frame by frame. A
  crop at 3.2 s showed empty space. Give `--seconds` 3 s or more after the send, find the first frame the effect draws,
  and name that time in the PR's `Clips:` and `Close-ups:` lines. The "before" needs no build: the machine's shared
  player cache (`python scripts/nightly/player_cache.py root`) usually holds a master player from today; check it with
  `git merge-base --is-ancestor <sha> origin/master` and launch it through `player_slots.py launch <entry>` like the
  branch's player.
- **`record_clip --unity` records whatever lies over the editor's window** (w1667, lothdesktop slot4, 2026-10-21): with
  other sandboxes' editors open, 90 s of "my" editor were another sandbox's editor on top of it (another save, another
  HUD), exit 0. Look at one frame of every desktop capture before you use it (`ffmpeg -ss 5 -i clip.mp4 -frames:v 1
  f.jpg`). **For a simulation outcome over minutes** (buildings surviving comets on a loaded save), not an effect's look,
  the editor's own game view works whatever covers the window. From `execute_code`, add an `EditorApplication.update`
  callback (kept in `AppDomain.CurrentDomain.SetData` so a later call can remove it) that once a second calls
  `ScreenCapture.CaptureScreenshot` and writes an ECS census to a CSV. Then stamp each PNG with its time and the census
  (PIL) and encode a 10 fps time-lapse (`ffmpeg -framerate 10 -i s%04d.jpg`). It is neither real rate nor a built player,
  so say so in the notes. Worked example: `/srv/fff/review/w1667/` (Final-Factory/FinalFactory#2118).
- **Ships in unexplored space come out black or hidden in an editor clip; reveal the fog first** (w4940/w4944,
  lothdesktop, 2026-11-20): the first take of a raid flying home crossed fogged space, and the ships could not be seen.
  Before you film ships outside the explored area, run `Quantum.QuantumCommandInterface.Instance.ExploreFogOfWar()`
  from `execute_code`, or use a save whose explored area covers the whole path, or a built player. On a dense base,
  defences kill a forced raid (`AttackPriorityCalculatorSystem.AttackCountOverride`) before it engages anything you can
  frame: stage a lone target in open space and attack-move the raiders onto it (`AttackMoveData`), and write every
  staged step in the review notes. The time-lapse recipe above (`ScreenCapture.CaptureScreenshot` from an
  `EditorApplication.update` callback, the camera following the ships' centroid) rendered right while lothdesktop's
  display was off (`Win32_DesktopMonitor` Availability 8): there `gfxcapture` and `ddagrab` gave no frame and `gdigrab`
  gave white or hours-old frames, so `record_clip` now stops there instead of falling back to `gdigrab`. Worked
  example: review topic `w4940-raid-retreat`.
- **BEAST's shared desktop (w1232, 2026-10-13): go straight to the game's own frames.** `record_clip --pid` on a
  built player: `ddagrab` delivered no frame, and the `gdigrab` fallback recorded the FF Factory dashboard window
  covering the player (80 s of the wrong picture, exit 0). Its ffmpeg (2025-07 git) has no `gfxcapture`. Again in
  w2195 (2026-10-26, other windows over the player); an ffmpeg 9 essentials build from gyan.dev unzipped in `$TMPDIR`
  and put first on `PATH` gave `record_clip --player` a Windows Graphics Capture of the window, right in 2 of 2 clips.
  `record_clip` now stops instead of falling back to `gdigrab` when ffmpeg has no `gfxcapture`
  (`FF_CLIP_GRAB=gdigrab` still forces it). On BEAST, put ffmpeg 8+ first on `PATH` before any `record_clip`: an older
  one answers "ddagrab delivered no frame" (w5040, 2026-11-21: ffmpeg 9.1 essentials fixed it). The frame dump
  below gave 59.8 fps at 1280x720 there: load a save with `-ffFeelLoad`, wait for `[FeelProbe] local player present`
  in the player log, then send the framing and the event (`ffauto:ui.hide|true`, `camera.zoom`, `ui.selecttile`, the
  trigger) over the agent channel (drive-game: wait for a session file newer than the launch). The Development build's
  Debug Info panel stays on screen with the UI hidden: crop it (`crop=1040:720:20:0` at 1280x720).
- **The game's own frames (`-ffFeelFrames`) when no desktop capture works** (w1067, lothdesktop, 2026-10-12): launch
  from the slot pool with `-ffFeelLoad <save> -ffFeelProbe <csv> -ffFeelFrames <dir> -ffFeelFramesAt <start>+<seconds>
  -ffFeelFramesWidth 1280 -ffFeelVsync 0 -ffFeelFps 60`, stamp each `ffauto:` fire with `time.perf_counter_ns()` (the
  QPC clock of `frames.csv` `t_ns`), and build a constant 60 fps MP4 by holding the latest frame at each 1/60 s tick.
  Measured: the capture itself caps the game at about 30-34 fps at 1280 wide (median 29.5 and 31.2 ms per frame, with
  the PC busy and then idle), so the clip repeats frames and `STUTTER` fires; say so in the clip notes. Two traps:
  `ffauto:console.run` leaves the Quantum console open over the picture, so do an in-session before/after with a dev
  verb (w1067's `vfx.miningforge|show|0/1`); and a Development player's Debug Info panel sits in the top-right, so
  crop it off (`crop=1120:720:0:0` on a 1280x720 capture) instead of toggling it through the console.
  Below 60 fps (a develop player encodes on the main thread: about 39 fps at 1920x1080, w1136), keep each frame at its
  own `t_ns` instead: concat `duration` lines with `-fps_mode passthrough -enc_time_base 1/10000
  -video_track_timescale 10000`, and check the MP4's frame count against `frames.csv`; the default time base dropped 223
  of 560 frames without a word (project-memory `beast-clip-capture-and-slot-launch-traps`, item 13).
  **`-ffFeelFrames` needs `-ffFeelProbe` beside it** (w1335, lothdesktop, 2026-10-15): `FeelFrameCapture.ArmFromArgs` runs
  only from `FeelProbe.Boot`, which returns without `-ffFeelProbe`, so the frames flags alone write nothing and say
  nothing. For a nightly scenario pass them through `ffnightly.py run --peer-arg "solo=-ffFeelProbe" --peer-arg
  "solo=<csv>" --peer-arg "solo=-ffFeelFrames" ...` (one flag or value per `--peer-arg`); the key clock starts at
  `[FeelProbe] local player present`, about when ffnightly logs `solo ready`. An uncapped player with no `-ffFeelFps`
  renders well above 60 (185 fps at 1600x900 on lothdesktop's B580): keep the first frame of each 1/60 s slot and give
  each its real duration; clamping every duration up to 1/60 s instead stretched a 25 s landing into a 76 s clip. On
  that PC `ddagrab` refused outright ("Desktop duplication access denied", displays asleep) and `gdigrab` returned a
  frame from the night before; `record_clip` now stops there with this recipe.
  **`frames.csv` rows arrive out of order** (w1332, lothdesktop, 2026-10-15): the frames are encoded and logged on
  worker threads, so sort the rows by `t_ns` before you join them; unsorted, one frame got a negative duration and the
  ffmpeg concat failed with "Invalid data". A locked desktop refuses Desktop Duplication the same way ("access
  denied"); the game's own frames need no visible window. The game repo's `scripts/feel/run_comet_catch_clip.py`
  does all of this for a comet dive into a Comet Catcher (whole tail in frame at the farthest zoom with `--dir 1
  --zoom 1000`), and `--catchers 12 --no-frames` is its cost run.
  **Run a frames scenario only after your player build ends, never beside it** (w6315, lothdesktop, 2026-11-27):
  beside `build_player.sh` the CPU sat at 100%, the slot mirror took 17 min and `CLIP-W6241-route-line` failed step 0
  on `invariant ups` (4.3 fps, 2.7 heartbeats/s). Run alone after the build, both sides passed 39/39 and captured
  58-60 fps at 1280 wide with `-ffFeelFps 60` (not the ~30 cap measured in w1067).
  **A long frames scenario at 1x: split its waits, and unlock what its commands need** (w6982, BEAST, 2026-11-29). An
  ffnightly `heartbeats` step fails past 120 s of wall time ("did not advance N heartbeats within 120 s"), so a
  6000-heartbeat wait at 20 UPS failed; use steps of 2000 heartbeats or fewer. In a fresh game the host refuses
  `ffauto:circuit.calc.set` ("Payload validation failed for kind CircuitCalculationConfig") until Circuit Arithmetic
  is learned: send `ffauto:console.run|learnTech "Circuit Arithmetic"`, then `ffauto:console.close` (the console stays
  open in every frame otherwise), and dismiss the tech popup with
  `ffauto:ui.click|hud|TechUnlockedPanel/MainPanel/Content/DismissButton` before the recording starts.
- **A Deck tour's `record` step** (`{"record": name, "seconds": n}`, the game repo's `DeckTour.cs`; w1488, m3, 2026-10-19)
  writes `clip-<name>/NNNNN.jpg`, `times.txt` and `frames.txt`, upside down on Mac and Windows (vflip). Build a constant
  60 fps MP4 from `times.txt` (each 1/60 s slot holds the newest frame captured by then: an image2 symlink sequence at
  `-framerate 60`), or concat `frames.txt` only when it starts `ffconcat version 1.0` with `option framerate 1000` per
  frame (DeckTour writes that since w1488's 093c6dac88). A plain list puts every frame on ffmpeg's 25 fps grid: round 6's
  601 captured frames came out as 301 distinct, the trap w1491 fixed in 17 scripts. Count distinct frames (mpdecimate)
  before quoting a clip's fps. **The game's own render rate is the ceiling**: over a late-game factory at 1920x1080 on
  m3 (M3 Pro, Mac dev player) the game alone runs 49.0 fps flying with the minimap and 60.1 fps on the map
  (`"capture": "none"` times frames without recording them). The recorder records 50.0 and 53.8 fps since it pools its
  buffers (a new 8 MB array per frame gave 41.5 and 45.1). A smaller copy (`"scale": 0.667`) gains nothing (48.0 and
  56.9). For 60 at 1920x1080, record on a faster machine. **Never frame-step a real-rate clip with
  `Time.captureDeltaTime`**: the heartbeat runs on the wall clock (`HeartbeatSystem.cs:291`, `Stopwatch.GetTimestamp()`),
  so ships and the factory keep real speed while the camera and map move at clip speed.
- **Frame-exact FF1 in the editor: drive the heartbeat yourself** (w9067, lothdesktop, 2026-12-12). This is how to compare
  motion with FFU frame by frame (a glide, an arrival). `Time.captureFramerate = 60` alone leaves the heartbeat on the
  wall clock, so a fast or slow frame shows as a long or short step. w9049's critic graded an Inserter Bot "DIFFERENT"
  on that noise. Do this in one `execute_code` (roslyn) call, in play mode:
  1. `Heartbeats.HeartbeatSystem.TurnOffAutomaticHeartbeats()`.
  2. Set `PresentationClockSystem`'s private bytes `_sampleClock = 0` and `_pacingEnabled = 0`. This is the same as
     `-ffPacerFrameDelta -ffNoFramePacing`. Use `ref var s = ref world.Unmanaged.GetUnsafeSystemRef<PresentationClockSystem>(h)`,
     then `FieldInfo.SetValueDirect(__makeref(s), (byte)0)`.
  3. `Time.captureFramerate = 60`.
  4. In an `Application.onBeforeRender` callback, call `ScreenCapture.CaptureScreenshot(...)` every frame, and
     `DoManualHeartbeat()` when `n % 3 == 0`.
  5. When done, unregister the callback, set `captureFramerate` back to 0 and call `TurnOnAutomaticHeartbeats()`.

  Measured result: one heartbeat per 3 frames and `SecondsSinceHeartbeat` cycling 1/60, 2/60, 3/60. The drawn
  `LocalToWorld` then steps exactly 1/3 of a tick per frame. Log it beside the frames as data: it beats pixel-tracking
  FF1's glowing art. **Compare like with like**: an Inserter Bot rests 2n−1 ticks at the drop end for n items
  carried. FF1 measured 5→9, 3→5 and 2→3 ticks, and FFU ports it the same way. w9067's first critic called a 2-item drop
  against a 1-item drop a timing bug. Pick visits with the same load, and start the capture on a state trigger (items, state marker).
- **An effect fired by an event draws on the event's frame** (w1332, Ben: "more oomph and be more immediate upon
  impact"). A presentation clock that starts at `Now` when it sees the event sits at 0 on that frame, and a shader that
  branches on `progress > 0` draws the frame before: the comet still in flight while the landed core already showed.
  Start such a clock one frame in (`Now - deltaTime`), and step the 60 fps frames around the event: the event frame
  itself shows the effect. watch_video's rise frames (0 against 10 on master) measure it.
- **Editor Game view crop** (macOS, docked Game view): `execute_code` → `var gv =
  Resources.FindObjectsOfTypeAll(typeof(Editor).Assembly.GetType("UnityEditor.GameView"))[0] as
  EditorWindow; var m = EditorGUIUtility.GetMainWindowPosition(); var k =
  EditorGUIUtility.pixelsPerPoint; return $"{(int)(gv.position.width*k)&~1}:{(int)((gv.position.height-43)*k)&~1}:{(int)((gv.position.x-m.x)*k)}:{(int)((gv.position.y-m.y+71)*k)}";`
  (71 = the 28 pt title bar + the 43 pt tab row and Game toolbar). Check the first frame of
  `sheet.jpg`, and adjust if the layout differs.
- The editor throttles when it isn't focused, and a covered editor may render slowly. A built player
  from the slot pool gives the truest clip.
- **A built player's clip on a Linux PC** (w4807, biscuit, 2026-11-19: before/after clips at 60 fps, 57 s each, the
  game at 290-300 fps, measured): run the scenario windowed (`"windowed": true`) on an Xvfb display and record that
  display with the ffmpeg bundled in imageio-ffmpeg (`uv run -q --no-project --with imageio-ffmpeg python3 -c "import
  imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"`; it has x11grab: `-f x11grab -framerate 60 -video_size
  1280x720 -i :<display>`), started beside `ffnightly.py run`. One build covers an A/B: give the before arm its launch
  flag with `--peer-arg host=<flag>`. A scratch scenario outside the repo runs through a three-line wrapper that imports
  `ffnightly_linux` and sets `ffnightly.SCENARIOS` to its folder before `ffnightly.main()`.
- **A shader A/B clip on a Linux PC** (w2348, biscuit, 2026-10-27; `record_clip.py` covers only Windows and macOS, and
  biscuit has no ffmpeg): record it in the editor with `UnityEditor.Media.MediaEncoder` (a VP8 `.webm` on Linux).
  In one `execute_code` or `unity-bridge.py eval_file` call, render the game camera into a 1920x1080 RenderTexture at
  fixed poses (frame i at `start + right * speed * i / 60`, rotation fixed), then `ReadPixels`, `enc.AddFrame(tex)`
  and save every 10th frame as a PNG. 240 frames took about 16 s (measured). Base and fix then get the same poses,
  frame for frame, and the PNGs can be pixel-diffed. **Isolate the feature under test.** Whole-scene frames differ
  between runs because of film grain (random every frame), nebula time and asteroid motion: with an identical star
  shader, about 50% of pixels differed by more than 2 levels at zoom 45. So for the run:
  - call `SetActive(false)` on every other `ScriptableRendererFeature`, reached through the URP asset's private
    `m_RendererDataList`;
  - set `camera.cullingMask = 0` and `UniversalAdditionalCameraData.renderPostProcessing = false`;
  - restore all of it afterwards.

  Isolated this way, w2348's base and fix differed by at most 1 level of 255 across 48 frames (measured). The game
  repo's PR #2709 (the StarfieldFeature GPU cut) carries the result; the review clips are in `w2348-starfield`.
- **Sound**: `record_clip` records video only, and a player started with an automation role is muted.
  For a clip with sound, and on a desktop shared with other agents' windows, record the game's own frames
  and that one process's audio: project-memory `beast-clip-capture-and-slot-launch-traps`, items 1 and 11.
- **Linux (biscuit): `record_clip` has no Linux path** (it knows Windows and macOS only). What worked (w4883,
  2026-11-20, a windowed two-peer ffnightly scenario): copy the game repo's `scripts/nightly/lab.linux.json` to `$TMPDIR`
  with each peer on its own private Xvfb (`"host"` `DISPLAY :N`, `"a"` `:N+1`, a free `port`), start both Xvfbs at
  1280x720x24 (`Documentation/Linux-Native-Build.md`, unpacked as a user), and run `ffnightly_linux.py run --lab <copy>`.
  Each display then shows one game window and nothing else, so record it whole with ffmpeg
  `-f x11grab -framerate 60 -video_size 1280x720 -draw_mouse 0 -i :N+1` (imageio-ffmpeg's ffmpeg has x11grab), started by a
  script that waits for the scenario's step line in ffnightly's output. Stop each Xvfb by its pid afterwards.
  `watch_video` there also needs `ffprobe`, which neither the system nor imageio-ffmpeg provides: put static-ffmpeg's
  `bin/linux` first on PATH (`uv run --with static-ffmpeg python3 -c "import static_ffmpeg.run as r;
  print(r.get_or_fetch_platform_executables_else_raise())"`), and run it with `uv run --script` so its own packages
  (OpenCV) install.
- **A worker on biscuit cannot start that Xvfb any more** (w6282, 2026-11-26). Xvfb must write `/tmp/.tX<N>-lock`
  and `/tmp/.X11-unix/X<N>`: Claude Code's sandbox blocks it ("Could not create lock file in /tmp/.tX147-lock"), and
  so does FF Factory's write-outside-ffw fence with `dangerouslyDisableSandbox`; `-nolock` needs root and
  `unshare -rm` is not permitted. With biscuit's desktop locked, a windowed player there draws no frames
  (`/v1/screenshot` 409 `no_frame_available`). Before you build players for a windowed scenario or clip on Linux,
  check both in a minute: `gdbus call --session --dest org.gnome.ScreenSaver --object-path /org/gnome/ScreenSaver
  --method org.gnome.ScreenSaver.GetActive` (`(true,)` is locked) and an Xvfb start; if both fail, the run belongs on
  another computer whose screen is unlocked.

## Run it

```sh
watch_video <video> [--music ff] [--ref steam] [--brief brief.md] [--out <dir>]
```

`watch_video` is on PATH after `registerAgents.sh` (Windows: `watch_video.cmd`). Without the
launcher: `uv run --script $FF_SKILLS/watch-video/watch_video.py ...`. Needs `uv` and
`ffmpeg`/`ffprobe`. The first run installs its Python packages (numpy, OpenCV, librosa,
PySceneDetect, Pillow) into uv's cache, which takes about a minute. It runs on macOS (M5) and on
Windows (BEAST). A 45 s cut takes ~25 s plus ~30 s for Gemini.

| Option | Use |
|---|---|
| `--music ff` | The game's soundtrack (`<FinalFactory checkout>/Assets/Audio/Music`, or `$FF_REPO`). Also takes a track file or a folder. It finds which track plays at every moment and where every music edit is, frame-exact. Without it, music edits cannot be verified. Pass it whenever the music comes from a file you have. |
| `--beats grid.json` | The editor's own beat list (seconds, source-track time) instead of the tracked grid. |
| `--ref steam` | Compare against Final Factory's three official Steam trailers (downloaded and measured once, cached in `~/.cache/watch_video`, or `$FF_WORKER_ROOT/cache/watch_video` on an FF Factory worker). Also takes any video or an earlier `report.json`. Repeatable. |
| `--brief file` | What the cut must do (a capture plan or EDL notes). Gemini judges against it and the report quotes it. |
| `--model none` | Skip Gemini (free, offline). Default `auto`: run it when a key exists. |
| `--segment 12-30` | Send only that part to Gemini, to save cost on long videos. |
| `--gemini-model`, `--gemini-fps` | Default `gemini-3.8-flash` at 2 frames/s. |
| `--daily-limit 5` | Hard cap on Gemini spend per day in USD (ledger `~/.config/ff-watch-video/spend.json`, or `$FF_WORKER_ROOT/cache/ff-watch-video/spend.json` on an FF Factory worker). |
| `--sheet-fps 4` | Contact-sheet frames per second (12 in vfx mode). |
| `--mode vfx` | A short effect clip, not a cut: no pacing or music flags; effect lifetime, pops, snaps, flicker, judder; `frames.jpg`. Gemini at 10 fps. |
| `--compare clip` | vfx mode: the reference (before, or Ben's approved look). Side-by-side `compare.jpg`, a stats table, and Gemini sees both. |
| `--frames 2.4-3.1`, `--onset 2.4` | vfx mode: step through every frame in a window; when the effect fired (read from `record_clip`'s `<clip>.json` otherwise). |

## Then look at it (the part that needs you)

The tool writes `<out>/report.md` (default out: `<system temp>/watch_video/<name>/`). Read it, then:

1. **Look at `timeline.png`.** It shows every cut (green on the beat, red off it), the waveform
   with the beat grid, music edits (magenta), loudness, camera speed, on-screen change and the
   still stretches (red band) on one time axis. Also look at `overview.jpg` (every shot on one row).
2. **Open the contact sheet of every flagged shot** (`sheets/shot_NN.jpg`). Each frame is stamped
   with its time, camera speed and change, and marked STILL where nothing moves. Judge what the
   numbers cannot:
   - Is the combat believable, with enemies spread out and fighting? Or is it a ball of enemies
     on one spot?
   - Does the subject read? Does the frame show enough of the world?
   - Is a "build" a real structure going up, or two parts popping in?
   - Does the shot do what the brief asks?
3. **Read `gemini.md`.** Gemini watched and listened to the cut blind: it got the brief, never the
   flags. So a flag marked "[the blind model review heard/saw this too]" has two independent
   witnesses. Its "model-only" findings need checking on the sheets before you act on them.
4. **Hunt for what should not be there, before you say "matches"** (w1032). In `--mode vfx` the model
   review has a separate **Out of place** section, answered without the brief. Whatever it says, you list
   per frame what is visible that the brief did not ask for (ghost or leftover copies, dark silhouettes, stale
   UI, overlaps, z-order, flicker, clipped text) and explain or fix each
   ([lesson](../evidence-gate/lessons/visual-fixes-are-verified-by-looking.md#hunt-for-what-should-not-be-there-w895-w1015)).
5. **Write the critique:** for each problem, the time, what is wrong, and the fix. Lead with what
   Ben would notice first.

## What each flag means

| Flag | Meaning | How reliable (validated 2026-09-29, below) |
|---|---|---|
| `LINGER` | A shot keeps running after its motion stopped: the camera and the action both went still. | High |
| `DEAD_AIR` | A still stretch inside a shot. | High |
| `STATIC_SHOT` | The whole shot barely moves. On the end card: the card sits on footage that stopped. | High |
| `MOTION_DIES` | Motion fades to a fraction of the shot's peak before the cut (a slowing player). | Not yet seen in the test cuts |
| `ACTION_CLUMP` | All on-screen change sits in ~3% of the frame while the camera is still: stacked enemies, a lone effect, or a build that pops in. | High for static shots. **Blind to a clump the camera is moving over**, so check combat sheets yourself. |
| `MUSIC_EDIT` | The music jumps inside or between tracks (needs `--music`). Says whether it is on the bar, mid-phrase, on a picture cut, and the level step. | Exact (4/4 edits found; 0 false) |
| `MUSIC_EDIT?` | A possible edit, without `--music`: unverified. | Low |
| `OFF_BEAT` | A cut is more than 20% of a beat from the beat grid. | Good with `--music` (22/22 cuts correct) |
| `JUMP_CUT` / `REPEATED` | ORB feature matching: the next shot, or a later one, shows the same view. | High |
| `TIGHT` | Typical detail is ≥ 14% of the frame width: the camera is close. Planets and big titles also trigger it. | The weakest signal (5/9 right): always confirm on the sheet |
| `STUTTER` | Repeated frames while moving (a dropped game frame). | Measured, not eyeballed |
| `FLASH_CUT`, `LOUDNESS`, `PEAK`, `MUSIC_END` | A shot under 1 s; integrated loudness off −14 LUFS; true peak above −1 dBTP; music that stops dead. | Measured |

"Too zoomed in" is judged against Ben's taste (wide), not against the Steam trailers: those are far
tighter (detail 28-45% of the width, against ~6-10% for the wide shots Ben approved). The reference
table still shows their pacing (median shot 1.4-2.2 s), motion and loudness.

## Gemini: key, cost, limits

- Configured on the M5 and BEAST (2026-09-29). The key lives ONLY in `~/.config/ff-watch-video/gemini.env` (`GEMINI_API_KEY=...`, mode 600), or
  in the `GEMINI_API_KEY` env var. **Never** commit it, print it, or paste it into a report, PR or
  chat (write `AQ.…`). On a machine without the file the tool simply skips Gemini.
- A new machine: hand it up to your orchestrator for the ops worker, which copies the file from one that has it
  (`scp ~/.config/ff-watch-video/gemini.env <host>:.config/ff-watch-video/`; a worker's ssh is refused, w7344, and
  the key never goes through an attachment), then `chmod 600` it; on Windows it is
  `%USERPROFILE%\.config\ff-watch-video\gemini.env`, restricted with
  `icacls <file> /inheritance:r /grant:r %USERNAME%:F`. Never type or paste the key itself.
- The daily cap and its ledger (`spend.json` beside the key, or under `$FF_WORKER_ROOT/cache/ff-watch-video` on an FF Factory worker, w5307) are per machine.
- It uploads a 720p proxy through the Files API, samples it at 2 fps, then deletes the upload.
  A 45 s cut costs **~$0.02** (about 10k tokens in, 4k out). The tool estimates the cost first and
  refuses once today's spend would pass `--daily-limit` (default $5). The report prints the actual
  cost from the API's token counts.
- Prices are hard-coded in `PRICES` from ai.google.dev/gemini-api/docs/pricing (2026-09-29).
  Gemini 3.8 Flash doubles its price on 2027-01-01, so update the table then.
- Tested behaviour: given the machine flags, Gemini agreed with every one, including a false one.
  So it gets none: it reviews blind, and the tool cross-checks afterwards. Blind, it catches content
  problems well: UI clutter, stray tooltips, a build that is two modules, screen direction against
  the brief, floating-text spam. In three runs it **never heard a music edit**, and it caught the
  v4 stacked-enemy rings in one run of three. The machine flags carry music and timing; Gemini and
  your own look at the sheets carry content.
- **It is unreliable on "where did the small thing go"** (w154, 2026-10-01: mobile stations and
  landing pads, 1280x720 gameplay clips). On 3 of 6 clips its verdict was wrong: it reported the
  fixed behaviour for the unfixed build, and twice "the second ship never lands" for a ship that
  lands in plain view. It also misread small UI numbers and sentences (525 m for 123 m). For
  "which pad", "did it land", "did the count change", sample the game's own state every few
  seconds (`observe.state`) and build a contact sheet; quote the model's review, and say where the
  frames and the samples contradict it. For "this text must never flash", scan every frame's crop
  of the label for the text's colour (ffmpeg `crop` to raw rgb24) rather than asking the model.
- **It misses an on/off flash** (w6982, BEAST, 2026-11-29): reviewing blind at 10 fps, it called the world overheat
  icons "solid, never flash" while every frame showed the designed 0.75 s on, 0.75 s off flash
  (`WarningIconIndicatorSystem.FlashTimer`). For "does it blink, and how often", count the icon region's pixels in
  every frame (on/off edges and span lengths) and look at a 0.25 s strip of crops yourself.
- **Re-run it on a crop before giving up on it** (w195, w196): on a 2x to 6x crop of the region the same
  model got a tooltip count and "did the barge come back" right after getting both wrong on the full frame.
  Keep both reports in the PR, and say which the samples support.

## Validation (2026-09-29, the Multiplayer Update trailer cuts)

Ground truth: the build logs (`build45.log`, `build_v4.log`), the source tracks, and Ben's notes on
the cuts. Each flag was judged against its contact sheet.

- **Cuts:** v3 11/11 and v4 11/11 at the build log's times. That includes a jump inside
  near-static combat footage (PySceneDetect alone missed it), a whip transition, and a white-flash
  end card counted as one cut.
- **Precision of the flags:** v3 26/27, v4 11/14. All four false alarms are `TIGHT`: the build
  shot in both cuts, the v4 fly-out, and a borderline v4 combat shot where a planet fills the frame.

| Ben's note | v3 45 s | v4 draft |
|---|---|---|
| Too zoomed in | `TIGHT` on the three combat pieces (close on one pylon effect) and the close asteroid shot | `TIGHT` on the combat blob by the planet; 3 false alarms |
| Lingers after the player stops | `LINGER` where the pan stops at 0:12.0, the 4.4 s dead fleet shot, the crew stopping at 0:40.7, the end card over stopped footage | `LINGER` at 0:40.45 (fly-out stops), end card over stopped footage, 0.6 s dead air at 0:17.1 |
| Awkward music chops | Both edits, exact: 0:18.12 (track 0:26 → 1:21, mid-phrase, +3.3 dB) and 0:25.95 (enters 2 bars into a section) | Both edits, exact: 0:16.83 (0:19 → 2:03, off the bar, mid-phrase) and 0:38.68 (inside a shot, −17.8 dB). The draft's audio was NOT the planned one continuous run. |
| Stacked-enemy combat | `ACTION_CLUMP` + `STATIC_SHOT` on shots 4-5 | **Missed by the machine** (the camera moves). Gemini named the "stacked geometric enemy rings" in 1 run of 3. The contact sheets show it plainly. |
| Solar-panel build shot | `ACTION_CLUMP` + `STATIC_SHOT` + `LINGER` on shot 8 | The same, and Gemini: "only two small green blocks (solar panels) … instead of a ≥ 20-structure blueprint" |

## Not built yet

A local open video model on BEAST's RTX 4080 as the fallback when there is no Gemini key (e.g.
Qwen2.5-Omni-7B, which takes video and audio). It needs a GPU window when the trailer capture is not
recording, so ask the orchestrator first.

## Source

`watch_video.py` (one file; its dependencies are declared inline for `uv`), `record_clip.py` (standard
library only) and `mac/sckrec.swift`; launchers for both in `bin/`. Thresholds sit at the top of
`watch_video.py`, with the calibration they came from.
