# The full map: lessons

Read before changing the full map's panels or markers (moved out of SKILL.md for its size cap).

## The full map's panels are solid (w7809, ffu #1593)

- **Since w7619 the full map's canvas is clear and draws over the 3D world**, so the bodies a player sees behind it are
  the world's own stars, planets and Black Holes. Glass (kind 5) over them showed a planet sharp in a filter row; with
  `blur_behind` covering `map_ui` it still showed as a grey glow (ui-critic rounds 2 and 3). The full map's renderer
  takes `Theme::solid()` (panel, card and field at alpha 255); every other panel stays glass. Check any new panel over
  the map with a 4x crop of its rows on a map still, not only its tree.
- **`ffu --map --still` draws the full map through `ui`, not `map_ui`**: in `stills.rs` and `clip.rs`, `map_ui` is the
  minimap, while in the window (`frame_loop.rs`) `map_ui` is the full map. A theme change made on the stills' `map_ui`
  gave a byte-identical still. Diff the before and after still before a critic round.
- **Cut a canvas body out of a panel by the panel's chamfered shape, not its rectangle** (`Node::cuts`, `chamfered()`):
  whole-rectangle cuts left a dark square past each cut corner (critic round 1).
- **A map marker is canvas marks, never a scene quad** (w8963, ffu #2173, 2026-12-10). Zoomed out past `world_shows`
  (`Map::covers`), the full map paints its own canvas (`Under::Blank` or `Under::Rocks`) and no world draws under it, so
  a marker drawn as a world quad (`Quad::skull` in the scene) never showed in a real window. w8963's death skull draws
  as `Mark` rows in `ffu_ui::map::draw` (`death_skull::map_marks`, from a `Scan` field the client fills once a sim
  second). Check a new map marker in a real window both zoomed in and zoomed out past the world.

## Site icons on the maps: FF1's arrangement, its asleep look, its filters (w9151)

- **A portal is lit by `Portal.activated`** (FF1's `ActivatableStructure.Activated`), an obelisk by its terrain
  (`LUMINAE_OBELISK_ACTIVATED`), never by a name: a portal a player named while it slept stays dim.
- **A crowd on the square minimap keeps FF1's arrangement.** The square minimap fits the whole sector, so a base's four
  sites (two portals north of two obelisks) fall into a few pixels. w9151 took four ui-critic rounds: one merged blob
  (BROKEN), one icon per kind (a wake changed its kind), a row of all sites (BROKEN: "loses FF1's arrangement, portals
  above obelisks"). What passed: spread the crowd around its mean centre by the smallest factor that separates every
  pair (`ffu-ui` `minimap::sites`), so north stays north and west stays west. Tile y grows up the map and pixel y down
  (`Fit::to_map`): a test that asserts "above" compares pixel y the other way round.
- **A filter still**: `ffu --start <snap> --map --still out.png --press map.filter.<id>` toggles a map filter before the
  still; `FFU_SETTINGS_FILE` does not reach a map still. FF1's filters hide only the big map's icons, never the minimap's.
