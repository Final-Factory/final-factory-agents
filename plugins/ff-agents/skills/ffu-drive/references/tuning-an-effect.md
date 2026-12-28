# Tuning a WGSL effect of ours against FF1

From w11520 (the Hydro Power Radiator's waterfalls, ffu #3914, 2026-12-28, LothLaptop). Measured there unless said.

- **Tune without a rebuild.** A release `ffu` build took 3.5 min; a shader edit needs none. In `crates/ffu-render/src/vfx.rs`
  `source()`, for your shader only, read the WGSL from a file named by an environment variable, build once, then edit the
  file and render `--still` or `--clip` again (seconds). Turn the drawn station with a line in `stills.rs`'s clip loop
  (`scene.set_own_heading(..)`, and the camera's centre through `own_turn().point(..)`). Both are temporary: keep them as a
  patch script in `$TMPDIR`, mark them with one tag, and `grep` for the tag before you push. Say in the report that the
  turn was a capture hook, not a flown station.
- **Run the built `ffu.exe` where it is.** A copy elsewhere failed to start: its DLLs sit beside the built one. Copy them too.
- **What a fresh critic failed at 60 fps, and stills did not show us:** a rim cut by cell noise over the angle reads as a
  cog whose teeth never move. Use smooth noise sampled at the direction vector (it closes round the circle by itself), a soft
  edge, and layers that spread out and fade. Copies that share one seed make neat symmetric shapes where they meet: give
  each copy its own seed, from its index and never from its drawn direction, or the pattern shifts as the station turns.
- **Scrolling noise jumps when its offset wraps** unless the noise repeats over the same whole number of cells. Wrap each
  layer's own offset at that period.
- **A render test that looks for "nothing here" compares with a frame that holds the effect's other parts** (here the pool
  alone), not an empty one: the pool lay under the spot of an absent fall and the test failed on right pixels.
- **FF1's side:** taking off cuts the station's distributor link, so the radiator's output and its falls dropped from 4 to 1.
  Film four falls on the landed station.
