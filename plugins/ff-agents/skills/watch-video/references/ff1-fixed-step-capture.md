# Frame-exact FF1 capture in the editor (w9067)

**Frame-exact FF1 in the editor: drive the heartbeat yourself** (w9067, lothdesktop, 2026-12-12). This is how to compare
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

## The same capture in a built player, by a throwaway mod (w100225, lothdesktop, 2026-12-28)

Use this when the editor cannot run (memory, the slot limit) or a player films in real time below 60 fps. A real-time take of a
black hole at 1080p reached 8 to 35 fps with the CPU full. The fixed-step take of the same scene saved every frame, all distinct.
1. Copy `ff1-fixed-step-film-mod.cs` (beside this file). Change its start trigger: it films once a flying building is
   within `trigger` units of (600, 0), and stops 330 frames after the last one is marked swallowed.
2. Compile it with the Roslyn `csc` against every DLL in the player's `finalfactory_Data/Managed` (`-nostdlib+`, a `.rsp` file with
   each `-r:"<path>"` quoted: some paths hold spaces). Put the DLL and a `manifest.properties` (`ID`, `FullName`, `ModVersion`,
   `GameVersion`, ...) in `mods/<ID>/`.
3. Start the cached player with `-ffModsPath <mods> -ffPacerFrameDelta -ffNoFramePacing`. `Player.log` must say "FixedStepFilm armed";
   without the DLL the run goes on and films nothing.
4. Set the scene through the drive console, then write `<out dir>|<trigger>|<max frames>` to `GO.txt` beside the mods folder. The mod
   deletes the file, films, and writes `DONE` and `log.csv` (heartbeat, position and swallowed mark per building and frame).
5. Check that all PNG hashes differ, then encode at 60 fps. Say in the note that 3 frames are one heartbeat, so clip time
   is game time, and that it was not filmed in real time.
