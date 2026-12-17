# Recording clips on BEAST: no desktop frames, and two slot-pool launch traps

**Learned:** 2026-09-30, w139, recording before/after clips of built players on BEAST from a sandbox agent.

1. **`record_clip` (ddagrab) can hang with a 0-byte file.** Desktop duplication delivered no frames at all that
   night (a plain `ffmpeg -filter_complex ddagrab=... -t 2` wrote nothing in 25 s; the display was most likely
   asleep). Another agent's fullscreen borderless player was also on the one display. Do not fight it: record
   the game's own frames instead. Launch the player with
   `-ffFeelProbe <csv> -ffFeelFrames <dir> -ffFeelFramesAt 0+50 -ffFeelFramesWidth 1280 -ffFeelVsync 0
   -ffFeelFps 60` (`Diagnostics/FeelFrameCapture.cs`), fire the effect over the agent channel, and assemble the
   JPGs into a constant 60 fps MP4 with ffmpeg's concat demuxer using the frame times in `frames/frames.csv`.
   `watch_video --mode vfx --onset <s>` reviews it like any other clip. Capture costs frame rate (about 45 fps at
   1280 wide), and a concurrent player build dropped a two-player run to 18 fps: record when the machine is quiet.
2. **`-ffSoloNewGame <seed>` starts a single-player game** (wait for `solo-ready` in the log). For two players use
   the automation Host/Client roles; add `-ffFeelKeysWaitPeer` so the client's capture clock starts at the join.
   The dash has one charge at the start in multiplayer: a second `ability.afterburner` 8 s later is rejected.
3. **A remote ship's dash leaves the client's screen.** The dash covers about 325 units (725 px at default zoom).
   Fly the other player to the far side first and dash it back across the view.
4. **Never pass a slot's own folder to `player_slots.py launch`.** The fingerprint of a slot's own `player` folder (`<slot root>\slotK\player`; on LothDesktop now
   `D:\work\ffw\players\slotK-P\player`)
   differs from the slot's marker, so the pool copies the build into another slot (minutes, 2 GB). Pass the
   original build folder, or accept the copy and keep passing the SAME path so later launches reuse it.
5. **`launch --detach ... | tail` does not return.** The detached player inherits the pipe. Redirect stdout and
   stderr to files and stdin from `/dev/null`, then read the JSON.
6. **A cold `build_player.sh` took 46 minutes on BEAST** (Burst's `bcl.exe` alone ran about 30), and it needs the
   sandbox editor stopped and a clean tree. Start it as soon as the fix is committed.
7. **`/v1/screenshot` of a multiplayer client came back upside down in one run.** Use the frame capture for
   anything you will show.
8. **A Windows Firewall prompt dims every desktop recording** (w157, 2026-10-01). "Do you want to allow public
   and private networks to access this app?" for some `finalfactory.exe` sat on the desktop for over an hour.
   Windows dims everything behind it, so every `record_clip` (ddagrab) clip came out dark, and the prompt itself
   covered part of a window placed mid-screen. It does not show in a window enumeration. Grab the desktop once
   (`ffmpeg -init_hw_device d3d11va -filter_complex "ddagrab=output_idx=0,hwdownload,format=bgra" -frames:v 1`)
   when a clip looks dark. Do not click it: tell Ben. `/v1/screenshot` is the game's own frame and is not dimmed;
   move player windows clear of the screen centre with `SetWindowPos`.
9. **Gemini cannot read a HUD panel or see a few-pixel ship on the full 1280x720 frame.** Blind, it reported the
   count unchanged on a clip where it dropped, and quoted error texts the game does not contain. Review crops
   instead: a 2x crop of the panel for text and counts, a 3x crop of the world for a small ship (`ffmpeg -vf
   "crop=...,scale=..."`, pass `--onset`), and say in the brief which ship is the acting one (in a client's view
   the labelled ship is the OTHER player). Keep the raw clips as the evidence and say what the crops are.
10. **A warm player build from the running sandbox editor takes 3 to 5 minutes**: schedule
   `BuildPipeline.BuildPlayer` (StandaloneWindows64, Development) on `EditorApplication.update` from
   `execute_code` and write the `BuildReport` summary to a marker file. No second Unity, no stopped editor,
   against item 6's 46 minutes cold.
11. **A clip WITH sound: automation sessions are muted, and the desktop mix is everybody's** (w160, 2026-10-01).
   `-ffAutomationRole` and `-ffSoloNewGame` mute FMOD for the whole session (`AudioController.SetAutomationMuted`,
   log line `[ffauto] audio muted for automation`): a capture of such a player is digital silence. For a clip
   with sound use a real single-player load: build the fixture world in an automation session, save it over the
   agent channel (`ffauto:game.save|<name>`), then relaunch with `-ffFeelProbe <csv> -ffFeelLoad <name>
   -ffFeelFrames <dir> -ffFeelFramesAt 0+200 -ffFeelFramesWidth 960 -ffFeelVsync 0 -ffFeelFps 60 -ffAgentControl
   true -ffAgentControlDev true` (no automation role, so not muted; the channel still drives it; delete the save
   after). Record THAT process's audio alone with WASAPI process loopback: `uv run --with proc-tap --with
   soundfile`, `ProcessAudioCapture(pid, on_data=cb).start()` gives 48 kHz stereo float32 and keeps delivering
   through silence, so sample count is time. A machine-wide loopback (`soundcard`) also records every other
   agent's game. Both clocks are QueryPerformanceCounter (`frames.csv` `t_ns` is Stopwatch; Python
   `time.perf_counter_ns()` is the same counter), so stamp the first audio chunk and each `ffauto` fire with
   `perf_counter_ns()`, cut frames and samples by the same marks, and mux. The music stays on (PlayerPrefs are
   shared by every checkout on the machine: do not change volumes), so take sound onsets from the review, not
   from a loudness envelope.
12. **The same on lothdesktop, and the game's own frames at a real 60 fps** (w1065, 2026-10-12). Desktop duplication
   gave no frames there either (a one-frame `ddagrab` grab timed out on both monitors), `record_clip` picked NVENC
   because ffmpeg lists it although the PC has an Intel Arc GPU (it now test-encodes first, `encoder_works`), and a
   1920x1080 window's client area does not fit a 1920x1080 monitor (it now refuses that with a message). So use the
   frame capture: `-ffFeelProbe <csv> -ffFeelFrames <dir> -ffFeelFramesAt <start>+<s> -ffFeelFramesWidth 1280
   -ffFeelVsync 0 -ffFeelFps 60` on a 1920x1080 window. Before the game's commit 331ed49cc the JPG encode ran on the
   main thread and held the player to about 36 fps (26 ms a frame); since then it encodes on worker threads and ran
   at 60 fps (median 16.7 ms, p95 20.5 ms over 1259 frames, measured). Rows of `frames.csv` can now come out of
   order: sort by `frame`. **Assemble the JPGs as a plain 60 fps sequence** (or a concat list on a 1 ms time base, item 15) (`ffmpeg -r 60 -f concat -i list.txt -r 60
   ...`, one `file` line per frame). A concat list with per-frame `duration` lines plus an `fps=60` filter repeated
   58% of the frames and `watch_video` flagged STUTTER on clips whose every source frame differed. Hide the
   development build's Debug Info panel with `ffauto:console.run|toggleDebugPanel` then `ffauto:console.close`;
   `ui.hide|true` does not reach it. The camera follows the player: put the ship between the subjects
   (`player.setposition`), and switch `camera.zoom` mid-capture when `frames.csv` spans the time you want
   (each switch is a jump cut that `watch_video` flags as JUMPS/SNAP: expected).
13. **Below 60 fps, keep every frame at its own time, and check the count** (w1136, BEAST, 2026-10-12). Item 12's async
   encode (331ed49cc) is NOT on develop (only on `w1065-inserter-art`): a develop player still encodes the JPGs on the
   main thread, which held it to about 39 fps at 1920x1080 and 51 fps at 1280x800 (measured, `frames.csv` medians 22-25
   ms). A plain `-r 60` sequence of those frames plays 1.5x fast, so use the frames' own times: a concat list with
   per-frame `duration` lines and `-fps_mode passthrough -enc_time_base 1/10000 -video_track_timescale 10000`. With
   `-fps_mode vfr` and the default time base the MP4 kept 337 of 560 frames: the encoder's 1/25 s base dropped every
   frame closer than 40 ms to the last, silently. Compare the MP4's `ffprobe -count_frames` `nb_read_frames` with the
   captured count every time, and pass the same three flags to any later cut (a crop, a side-by-side) or it falls back
   to 25 fps. Two more: `-ffFeelFramesAt -100000+<s>` captures from launch (the key clock is -1 until the local
   player exists), so a new-game clip can start on the title screen before the start click and end `<s>` seconds after
   the world is ready; and `time.perf_counter_ns()` taken when a polled (10 ms) player log first shows `status
   starting-new-game` or `Game setup complete` lands on the same clock as `frames.csv` `t_ns`. Scripts:
   the w1136 worker's `w1136_intro_frames.py` and `assemble.py` (PR #1566's description).
13. **Four traps of a hover clip through `ffnightly.py`** (w1418, 2026-10-17, beast, a red marker shown while a flying
   station is hovered):
   - `--peer-arg` takes ONE value. Repeat it per argument: `--peer-arg solo=-ffFeelFrames --peer-arg solo=<dir>`.
     Several values after one flag fail with "unrecognized arguments".
   - A scenario `screenshot` taken while `-ffFeelFrames` dumps frames comes out upside down; the dumped JPGs are
     upright. Flip the still (`PIL.Image.transpose(FLIP_TOP_BOTTOM)`) or cut it from the frames.
   - Park the synthetic pointer on empty space first (`ffauto:pointer.moveto|300|700|screen`). After the previous
     run's `pointer.clear` the real OS mouse resumes, and it was resting on the station: the "before hover" frames of
     the first final clip already showed the hover.
   - A building's hover card puts its "Warning! Low power" box beside the pointer, and that box covered the marker
     under it. `ui.hide` does not hide it. Point at another part of the station so the box falls elsewhere, then
     check the marker's spot in a 3x crop: a red marker on a Comet Catcher's red glow was found only that way.

15. **The cause behind items 12 and 13: a concat list of images sits on a 25 fps grid** (w1491, 2026-10-18, BEAST,
   game PR #1947). ffmpeg's concat demuxer opens each image with the image demuxer at its default 25 fps, so with
   per-frame `duration` lines a 60 fps capture reaches the clip as about 25 distinct frames a second, each repeated 2
   or 3 times (27 of 60 synthetic frames survived, measured). Every "60 fps" review clip built that way judged
   motion at 25: a fine ray wiggle Ben saw in the Live view could not be judged in them. Fix: start the list with
   `ffconcat version 1.0` and give each entry `option framerate 1000` (60 of 60 frames survive; real-speed length
   holds at 60, 47 and 3 fps captures). In the game repo write lists with `scripts/feel/clip_timing.py`
   `concat_header()` and `concat_entry(path, seconds)`; `scripts/tests/test_feel_clip_timing.py` fails any script
   under `scripts/` that writes a plain list. Count distinct frames in a finished clip (consecutive-frame diff), not
   `nb_read_frames`: repeats count as frames.
16. **A UI window's first frame, and timing a key press in a frame capture** (w7922, 2026-12-03, BEAST, game PR #4617).
   - To see whether a window draws a frame at a wrong place when it opens, look at the game's own frames one by one
     around the key press: `wopen`-style mean change in the window's region per frame, then a 1:1 strip of 6
     consecutive frames. Both #4599's Players window (240 px) and a placement fix on top of it (550 px) drew one frame
     at the old place before `LateUpdate` moved it; a blind clip review missed it. The fix was to lay out and place the
     window in `Open` (`Canvas.ForceUpdateCanvases()`, then the placement).
   - Time the key press from the first JPG on disk, not from a player-log line. The log line reached disk about 26 s
     late once, and the F2 fired 26 s into the wrong part of the clip.
   - `player_slots.py mine` lists nothing until the daemon has finished copying the player into the slot. Poll it; an
     empty answer straight after a launch is not a failed launch.
   - `ff-leftovers end` inside a leg script also ends your own foreground wait loops on that leg (they return exit 1
     with no output). Read the leg's log afterwards instead of trusting the loop's exit code.
   - An injected key can come back "accepted" and never reach the game (w7922, 2026-12-08, measured twice:
     `input.keys|F2:3` accepted, the Players window never opened, `ui.read|players` said closed). Open a panel in a
     capture leg with `ui.open|<panel>`, which calls the same toggle the key does, and confirm it with `ui.read|<panel>`
     before you trust the frames.
   - The players broker's first copy of a fresh cache entry into a slot can fail ("the copy held a link or a file with a
     second name; removed again") and the launch exits 3 with no player log; the next launch copied it fine (w7922,
     2026-12-17). Rerun that leg instead of debugging the tour.
