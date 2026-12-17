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

## Not built yet

A local open video model on BEAST's RTX 4080 as the fallback when there is no Gemini key (e.g.
Qwen2.5-Omni-7B, which takes video and audio). It needs a GPU window when the trailer capture is not
recording, so ask the orchestrator first.

## Source

`watch_video.py` (one file; its dependencies are declared inline for `uv`), `record_clip.py` (standard
library only) and `mac/sckrec.swift`; launchers for both in `bin/`. Thresholds sit at the top of
`watch_video.py`, with the calibration they came from.

## Reference files (read when triggered)

- [references/vfx-clips-and-gemini.md](references/vfx-clips-and-gemini.md): **Read before recording/verifying any VFX or visual-fix clip** (full clip-recording rules, `record_clip.py` workflows, Gemini key/cost/rate limits, and trailer validation notes).
