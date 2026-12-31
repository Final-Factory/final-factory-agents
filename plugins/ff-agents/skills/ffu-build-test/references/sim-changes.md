# ffu-build-test: The rules a sim change keeps, and lessons from kinds, hash parts and snapshot sections

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 3. The rules a sim change keeps

- **The sim-rules words are banned as whole words anywhere in `crates/ffu-sim/src`, names included; keep FF1 oracle
  data out of `tests/fixtures`** (w5585, ffu #1109). A loot struct named `Cell` and a comment "round(f32 x 2^32)"
  failed `check_sim_rules.sh` (it bans `Cell`, `f32`, `HashMap` ... by `\b` word), after every test had passed: name
  types around the list (`EnergyCell`) and run the script before you push. On a Mac rename with
  `perl -pi -e 's/\bCell\b/EnergyCell/g' <files>`: BSD sed has no `\b` and silently changes nothing. An oracle CSV in
  `crates/ffu-sim/tests/fixtures/` failed `golden_snapshot`'s `every_version_has_a_fixture_that_loads`, which allows only
  `v<N>_*.snap` there; put recordings in `crates/ffu-sim/tests/oracle/`. Recording an FF1 boss for an oracle: hold its
  Swarmers off (`FleetCommander.MaxFleetSize` = `CurrentFleetSize` each editor update, as ffu's `tools/ff1_guardian/` README says),
  or their Stingers do most of the player's damage and hide the boss's own weapons.
- **ffu-sim's clippy denies plain `+`, `-` and `*` on integers** (`clippy::arithmetic_side_effects`), and neither
  `check_sim_rules.sh` nor `cargo test` catches it: only the workspace clippy step does. Write `saturating_*` or
  `checked_*` from the start, even in a read-only helper whose values cannot overflow, and say in a comment why it
  cannot saturate (w3728, ffu #507: four errors on the new `Sector::spawn_point`, found only after the tests passed).
- **Run a fixture writer by its exact name**: `FFU_WRITE_FIXTURE=1 cargo test --workspace --all-features --locked
  --test golden_snapshot <writer> -- --ignored --exact`. A bare `--ignored` runs every writer and rewrites the old fixtures, which
  `check_snapshot_compat.sh` then refuses (w3489). A new `include_bytes!` fixture needs an empty placeholder file before
  its writer can compile.
- **A new FF1 build can move every item id** (w3489, ffu #436: FF1 1.0.0.41 added ids 9, 10, 11 and 15, so 1.0.0.30's
  12 to 220 moved up 4). After re-running the exporter, compare both exports' names before anything else.
  - A hardcoded id then breaks silently: write `ffu_sim::content::IRON_ORE`, never `110` or `ITEM_NAMES[32]`.
  - Every stored format bumps its version and remaps old ids as it reads them, before any restore check (snapshot, op
    log, world messages; `content::from_1_0_0_30`). A server WAL refuses an old segment instead, because it appends.
  - Oracle replays keep the recording's build ids. They map puts in through `layout::from_build` and fingerprints out
    through `layout::in_build`, with `replay::absent_items`; a connector fingerprint is rebuilt from `connector_groups()`.
  - Expect re-pins of the hashes that hold ids: `golden_snapshot.rs`, `golden_world.rs`, `layout_is_pinned`,
    `golden/hashcheck.txt`, and the factory and world crosscheck CSVs (`--write-golden`). Give each a reason line, and
    check that every other scenario still matches.
  - **A PR that reads a generated table and a PR that re-exports FF1 can each pass CI and break main together**
    (w3579, ffu #452). w3487 (#428) added `content::stack_limit` over `ff1.rs`'s `ITEM_STACKS` on 1.0.0.30's ids, and
    w3489 (#436) renumbered the items. Main then read the wrong item's stack: 2 ffu-sim tests and 8 of 13
    `ff1_belts_live` replays went red. After merging `origin/main` into either kind of PR, run
    `cargo run -p ffu-content -- gen > crates/ffu-sim/src/content/ff1.rs` and `git diff` it. Any diff means the table
    is stale; never hand-edit the file.
    - Check a value that moved against FF1's own item config at the build's version commit: in the FF1 game repo,
      find the commit that set `FFVersion` to that build (`git log -S` on its version line), then read the item's
      config asset's `StackSizeLimit` at that commit with `git show`. In #452 that showed Gatling Rounds at 6000,
      not 300 (FF1's w3205).
    - To tell an id move from a value move in a pinned hash, put the old value back in the generated file, run the
      test, and compare. In #452 the v11 hold fixture's hash was the same at 300 and at 6000, so only the ids moved it.
    - CI's `cargo test --workspace` stops at the first crate that fails, and ffu-server comes before ffu-sim. An
      ffu-server flake therefore hides ffu-sim's tests. Run the targets your change needs with
      `gh workflow run repeat.yml -f package=ffu-sim -f target=<file> -f count=1 -f os=ffu-linux` (and `ffu-windows`).
  - **Two PRs that change one shared test helper can also each pass CI and break main together** (w3672, ffu #490).
    In `owner_term.rs`, w3666 (#474) added a second gate, `b_gate`, at a time when a new `Gate` started open. Then
    w3633 (#454) made every `Gate` start held until the first `Run::reach`, which attended and opened only `gate`.
    Main at 8516d1c then failed `after_a_takeover_a_fenced_owner_kept_alive_...` in 1 of 1 runs, with "read Welcome
    ... (os error 10060)". The fix was for `reach` to attend and open `b_gate` as well, and for the early client to
    connect inside `b_gate.attending` (63ac741, w3725). After merging `origin/main`, list what main changed in your
    own test files with `git log ORIG_HEAD..origin/main -- <your test files>`. If it names any commit, run those test
    targets locally before you push.

- **A snapshot section that is not empty for older saves breaks the old fixtures' length checks.** The golden tests
  assert that re-encoding an older fixture adds only empty sections. In w3459 (ffu #427, v12), the new power section
  holds the rebuilt power state of any powered sector, so those asserts failed. Compute the section's exact length
  rather than hard-coding a new number: `let mut w = ffu_sim::codec::Writer::new(); s.power().encode_state(&mut w);`
  gives its bytes. Assert those bytes, and the zeros after them, then cut the section out before comparing with the
  old file (`without_power` in `golden_snapshot.rs`, `power_sections` in `golden_world.rs`).
- **When another PR takes your snapshot version while yours is open, renumber yours** (w3463, ffu #437: w3486 merged
  v13 first). Take the next version and rename your own new fixture. Regenerate it: it was never on main, so it is not
  an old fixture. Re-encode the older fixtures through one helper, `assert_reencodes_at_the_current_version` in
  `golden_snapshot.rs`. It checks the header and body equal, then only your version's empty sections. The merged
  PR's own fixture goes through that helper too.
- **A change that holds state across ticks gets a reload-every-tick test**: save and load at every tick, and compare
  with the straight run. In M1.21 (w3463) it found three pieces of state the snapshot did not hold:
  - a pending rotate's old power direction;
  - grid own-sums flags after a regrid;
  - per-structure satisfaction between a rejoin and phase 5.

  `assert_heavy_matches_over` in `ff1_belts_live.rs` reloads over a window of ticks.
- **A derived index's equivalence test must fail with each invalidation path planted out** (w3979, ffu #669). The
  barge dock index (`Lanes`, rebuilt when `lanes_dirty`) had a random test comparing it with the old scan through
  random places and removes. With the remove path's dirty flag planted out, it still passed: random removes mostly hit
  empty tiles, so the index was never stale where the test looked. Remove-only rounds that pick standing buildings
  (every third round) made it fail at round 2 planted and pass with the flag in. Plant out each path that marks the
  index dirty (place, remove, load, restore) one at a time and see the test go red before you trust it.
- **A new `Kind` or `Op` is matched outside `ffu-sim` too.** `cargo check --workspace --all-features --all-targets`
  finds the non-exhaustive matches:
  - `ffu-agent`'s `building_json`;
  - `ffu-headless`'s `op_name`, for a new `Op`;
  - `ffu-client`'s `packs.rs` `model_name` and `view.rs` colours;
  - `ffu-ui`'s inspector `kind_word`.

  Only the tests find the expected lists:
  - `ffu-agent`'s `schema_names_what_set_accepts`, which lists `Kind::ALL` names;
  - `ffu-agent`'s `ui_tree_returns_the_build_menu_as_data`;
  - `ffu-ui`'s gate test `every_building` and its kind count;
  - `names.rs`'s Japanese build-menu list.

  (w3459.)

  A new build-menu entry (a working passive such as M6.8's Construction Tower, w5473, ffu #1080) moves five pinned
  lists: `ffu-agent`'s ui_tree list, `ffu-ui/tests/names.rs`, the pin test in `ffu-ui/src/build_menu.rs`,
  `ffu-ui/tests/build_menu.rs`'s list and its `its_own` map. It can also give the crafting panel's Stations tab
  another page: a 4th pager dot put ja and uk's page line 1 px past its row at 1280x800 ("craft.page leaves its
  parent" in the UI gate), fixed with 1 px of right padding on the dots row in `frame::pager`. Run
  `cargo test -p ffu-agent -p ffu-ui --test gate --test names --test build_menu` (and ffu-agent's lib tests) before
  you push.

  A new passive or crafter kind needs its FF1-import alias in `crates/ffu-oracle/src/ff1import.rs` too (w5587, ffu
  #1120): the six stations M6.7c added (four crafters, the Light Structure and High Density Station Core passives)
  had none, and `ff1_import::passive_and_crafter_aliases_name_their_own_entries` failed ("Light Structure: left None")
  on CI's ffu-windows leg after the ffu-ui and ffu-sim tests had passed. Nothing in ffu-ui or ffu-sim catches it: add
  the alias with the kind and run `cargo test -p ffu-oracle` before you push. A passive's index is the id an imported
  FF1 save points at, so on a clash with main (M6.9's Requester Cargo Hold took 21) main's index stays and yours moves,
  in `ff1power::PASSIVES` and the alias both.
- **`tools/tick_census` skips a `#[cfg(test)]` module only when each attribute after it fits on one line** (w5473, ffu
  #1080). rustfmt wrapped a long `#[allow(clippy::indexing_slicing, ...)]` onto several lines, and the census then
  counted a new sim file's tests as sim readers. Put the allow inside the module as `#![allow(...)]`.
- **A test-only file under `crates/ffu-sim/src` (a `#[cfg(test)] mod x;` in its own file) is scanned whole, so a helper
  there that calls `s.tick()` is a station tick reader** (w9925, ffu #2823). `every_station_tick_reader_is_classified`
  (`crates/ffu-sim/tests/it/tick_census.rs`) went red on CI's `gate` job (run 50481716539) for
  `sector/blueprint_circuits/paste_tests.rs`'s `run` helper. Give it an entry in that file's list, e.g.
  `("sector/blueprint_circuits/paste_tests.rs", "run", vec![Query("...: its ops' stamp, the next tick")])`, and run
  `cargo test -p ffu-sim --test it tick_census` after adding such a file, before you push.

- **After merging `origin/main`, a red test you did not touch is main's until a run shows otherwise** (w3797, ffu #551).
  A PR merged while its CI was still queued can leave main red, and a new test can miss what another PR made live.
  #524 broke `the_trailer_save_powers_every_mass_driver` and #557 fixed it; #557's new
  `the_trailer_save_draws_ff1s_crafting_need` did not list #546's 70 Advanced Mining Stations, and #564 fixed that.
  Run that one test on main in your slot (`git checkout --detach origin/main`,
  `cargo test --release -p <crate> --test <file> <name>`, then `git checkout <your branch>`), and look for a fix in flight
  (`gh pr list -R Final-Factory/ffu`) before editing the test yourself, which would conflict with it. Then wait on that
  PR with `blocked_on`, not on your own CI.
- **A new saved field must not change the world fixtures' starts** (w4197, ffu #805). Naming stations in
  `World::add_station` changed the world scenarios against their fixtures
  (`crosscheck::tests::the_world_scenarios_end_on_their_fixtures_worlds`), and fixtures are never rewritten. Set
  such a field only where no fixture is built (`scenario::factory`, `ff1import`), and run
  `tools/check_snapshot_compat.sh origin/main` and that crosscheck test before pushing.
- **A change to what the FF1 importer restores moves world-ff1 from its first traced tick, so run the crosscheck
  before pushing** (w8714, ffu #2033). #1976 (w8620: `ff1import.rs` restoring Advanced Mining Stations' saved bonus
  progress) moved `golden/crosscheck/world-ff1.csv` from tick 3 and #1977 (w8619: the per-station ore-rate window, a
  sim change) from tick 5; neither re-pinned it, both merged on a green gate, and main's batch went red at bfd27a767.
  The importer builds world-ff1's start, so anything it restores differently is in the first hashes. After a change
  under `crates/ffu-oracle/src` or `crates/ffu-sim/src`, run
  `cargo run --release -p ffu-headless -- crosscheck --threads 1 --golden golden/crosscheck`, count the rows that are
  not `"golden":"match"`, and re-pin a trace you meant to move with its cause proof (the w5489 rule in section 1).
  Since ffu #2033 the gate runs that crosscheck itself for such a change (`gate_select.py`'s `crosscheck` output, the
  `the_gate_crosscheck` test with `FFU_GATE_CROSSCHECK=1`), so an unpinned move is red before the merge, about a
  minute into the tests: run it first and save the round trip.
- **A big new building kind breaks ffu-ui and ffu-client tests that size sectors for every kind** (w5695, ffu #1177).
  Adding the 21 by 43 Dark Star Gate failed six tests outside ffu-sim, found only by `ci_local.sh`:
  - ffu-client `place.rs`, the pick test, which places every tool in a 128 by 160 grid. The gate covered the Dyson
    Segment's spot, so it was sorted last and the sector grown to 180.
  - ffu-client `place.rs`, the click, keyboard and gamepad place test. The 96 by 44 factory has no room for the gate,
    so the test skips it.
  - ffu-ui `tests/names.rs`, which needs the kind's Japanese name in its list.
  - ffu-ui `tests/gate.rs`, which needs some sector holding every kind. The gate was added to `dyson_sky`.
  - ffu-ui `tests/released_stations.rs`, which fails on a kind still named in `docs/delta-ledger.md`, and on a sector
    too small for the kind (`OffGrid`).
  - lint-12, the match arms' name order (fixed with `tools/keep_sorted.py --fix <files>`).

  - ffu-agent `src/tests.rs`, `schema_names_what_set_accepts` (every kind's name) and
    `ui_tree_returns_the_build_menu_as_data` (every menu tile): w6245 (ffu #1239, the Dyson power links) failed both.

  Right after you add a `Kind`, run `cargo test -p ffu-ui -p ffu-client -p ffu-agent` and `tools/keep_sorted.py --fix`
  on the new arms.
- **A new hash part kept out of the hash while empty still moves the combat fixtures' pins** (w4264, ffu #810). A part
  is added only when it has content, but the `golden_snapshot.rs` v3, v5 and v8 fixtures fight for 64 ticks and fill
  it, so their pinned hashes failed, while the crate's own tests and hashcheck stayed green. Run the whole workspace
  suite before you push. Then prove the part is the only cause: switch it off (`if false && ...`), run
  `cargo test --workspace --all-features --locked --test golden_snapshot` against the old pins, and look for a pass. Then re-pin with a "wNNN
  moved it from ..." comment. ffu-sim's clippy denies `indexing_slicing`: a `windows(2).all(|w| w[0] <= w[1])` fails
  it, so use `is_sorted_by_key`.
- **A new hash part moves crosscheck goldens too: read every drift line, then re-pin with a cause proof** (w5489, ffu
  #1087). The cells' new near-chunk part moved three `golden_world_cells.rs` pins and also four crosscheck traces
  (`world-cells`, `world-refine`, `fleet-cells`, `fleet-casts`), all first differing at tick 8. A `head` of the
  crosscheck log showed only two of them, so the first re-pin missed the fleet pair. Read every line of
  `grep drift <log>`. Then switch the part off (`if true || ...`): all rows must match the old goldens. Re-write the
  drifting traces with `crosscheck --scenario a,b --threads 1 --golden golden/crosscheck --write-golden`, rerun
  `--threads 1,4,16` until it shows N of N matches, and put the proof in the PR evidence.
- **A new snapshot section takes `tag: hashed("<its name>")`, never a number; a passive is `ff1power::passive("<name>")`,
  never an index** (w5923, ffu PR `w5923-stable-numbers`). Hand-picked numbers clashed between parallel rows with no
  text conflict: #1136 (Incinerator) went green, then moved its tech-table section from 74 to 78 and its passive from 23
  to 27 because #1097, #1105 and #1114 took them first; w5656 (#1159) took 76 that #1155 held; w5489 moved from 62 to
  64. Now:
  - `tools/row_numbers.py next section "<name>" --prs` prints the line (`--skippable` for state no tick reads, from
    0xc000). The build fails on two sections with one tag (rename yours a little), a hashed tag that is not its own
    name's, or 0xffff. The numbered tags 1 to 78 and 0x8000 stay as they are: old snapshots carry them. A hashed section
    is read after every numbered one, so it may rely on their state, never on another hashed section's.
  - `PASSIVES` is append-only (its index is saved). The build fails on a duplicate or unknown name, and CI's
    `row_numbers.py check --base origin/main --prs` fails an insert, a reorder, or a hand-written index in
    ff1import.rs, build_menu.rs or storage.rs. Two rows that each append one conflict only at the list's end: keep
    main's entries first.
  - A list rows add to is `&[T]`, never `[T; N]`: its length line conflicts on every addition (packs.rs `UNBAKED`).
  - Kinds and op tags are still numbered: `row_numbers.py next kind --prs` / `next op --prs`, and open a draft PR as
    soon as you take one.
- **A note that rides an existing message kind is seen by every test that filters on that kind** (w5489). The cells'
  `NEAR_CHUNK` note was sent as a `Damage` message marked `back`. `world_cells_cadence.rs` counted it as a cell step
  and failed, because the notes come every 8th tick and broke its every-3rd-tick cadence. Before you reuse a kind,
  run `grep -rn "kind == MsgKind::<Kind>" crates/*/tests crates/*/src`, and filter the note out (or give it its own
  kind) in the same PR.
- **A change to a sim rate or per-tick constant: check every main merge, saved per-tick fields and the planted-rule
  scripts** (w4405, ffu #861, the sector moved from 16 to 20 UPS). Three things went wrong:
  - While the PR was open, three of main's merges added new hard-coded 16s: w4400's bot step, w4302's landing linger,
    and w4376's `GRACE_TICKS = 48` with repair tests that expected 0.3 a pass. Before each push, grep the diff of every
    `origin/main` merge for `16`, `1<<28`, `/16` and per-tick constants.
  - A per-tick value saved in a snapshot (a yard site's bot `step`) loads at the rate it was saved at. Re-sync it in
    `decode_with` (`sync_bot_step`), and test that a 16-UPS step loads at the sector's rate.
  - `tools/sim_switch.sh` (check-release, M2.9b) and `tools/measure_edit_loop.sh` find the rule they plant by the exact
    line `pub const MINER_PERIOD: u16 = ...;`. Changing that line fails `check-release` with "no longer has ...; plant
    another sim change here". That job runs only in CI, after the local checks are green. Move both scripts' anchors in
    the same PR.
- **A measured count in a test goes stale when another PR's rule lands beside it: rerun the scenario after main moves**
  (w5510, ffu #1099). #1087 (M6.3d, spawners fall asleep with no friendly chunk near) and #1089 (w5490, the FF1 world
  with its cells on, `world_ff1` expecting 24 spawns, measured with every camp awake) were each green alone and merged
  together. Main then went red on `world_ff1` (0 spawns) and on the `world-ff1` crosscheck from tick 7, and every open
  PR that merged main in (#1096's `hashcheck (ffu-linux)`) inherited the red. Before you merge on an old green, merge
  `origin/main` in when it touched the rules your scenario reads, and rerun its test and crosscheck row. When main is
  red on a measured count, probe the state the rule reads per tick (here: 0 asleep before tick 7, 907 of 921 after),
  decide from FF1's code whether the count or the sim is wrong, and fix that one.
- **ffu-agent's discover schema is one `json!` call: two rows that each add an op can push it past the macro
  recursion limit with no text conflict** (w6705, ffu #1285). M6.12f added `portal_pickup` and `portal_place`, and
  M6.12b added `oracle` to the same op enum. Each row was green alone. After main was merged in, ffu-agent stopped
  compiling with `error: recursion limit reached while expanding $crate::json_internal!` at `lib.rs`'s schema, which
  failed lint, check, check-oracle and check-release. The fix is `#![recursion_limit = "256"]` at the top of
  `crates/ffu-agent/src/lib.rs`. After a main merge that brings in new agent ops, build ffu-agent before you push.
- **A `Decode(BadValue { what: "snapshot section", value: N })` from a fixture: turn N back into its section name**
  (w6705, ffu #1254 and #1302). A hashed tag is `0x4000 | fold14(fnv1a32(name))`, where
  `fold14(h) = (h ^ (h >> 16)) & 0x3fff`. List every `hashed("...")` name at the fixture's commit and at HEAD
  (`git grep -h -o 'hashed("[^"]*")' <rev> -- crates/ffu-sim/src`), and see which one hashes to N. That names the
  section a revert removed. Here, 19076 (0x4a84) was "turret power", which #1254 removed, so
  `station_doze_barges`'s fixture stopped decoding. Then check main's own CI: when it is red the same way, wait on
  the fix request (`blocked_on`) instead of re-pinning in your PR.
- **Check an incremental sync against the whole one across the whole workspace suite** (w4051, ffu #756). A partial
  sync of the crafters' power needs passed every ffu-sim test, then failed 21 bot and oracle tests (`mix_ff1`,
  `ff1_import`) on its debug assert against the whole sync. `Op::CrafterProgress` raised an Assembler's need without
  telling its grid, and only the next whole sync had carried it there. Keep a `#[cfg(debug_assertions)]` compare with
  the whole path and run `cargo test --workspace --all-features --no-fail-fast` before claiming the two are equal.
- **Plant the removal of each dirty mark of an incremental hash and see a test fail; time it on a world that fills
  it** (w5674, ffu cells hash). The debug compare against the whole hash caught a missing mark on the combats
  (`Slot::change`) in 4 ffu-sim tests. A missing mark on `Targets::of_station_mut`, where a flying station moves its
  targets, failed no test until a new test flew a station that had a target. A harness that called
  `World::step_units` without `World::route` timed cells with 0 targets and 0 combats, so the hash looked free. Import
  the FF1 raid world (`ffu-headless ff1 import tools/world/ff1-trailer-staging-0.50.0.54.zip --world --out
  start.world`, about 53 cells and 5,400 targets) and call `route` every tick. A `#[cfg(test)]` read method on the new
  wrapper broke the build when main merged code that called it (w5649), so leave read methods un-gated.
- **A test about where a station stands needs one split off the start station, whose grid is 3921 by 3643 tiles**
  (w10178, ffu #3927). A ship built beside the start station and split off keeps that station's grid. `landed.rs` cut the
  sides down to `u8` for `landing_tile_at`, so a Landing Zone's outline was drawn about 1,830 tiles away. Every test used
  a small grid and passed, and the fault showed only in the first new game played in the window. Never narrow a sector's
  `width()` or `height()` below `u16`; the scene to copy is `a_ship_split_off_the_start_station_shows_before_it_ever_lands`
  in `crates/ffu-client/src/zone_ghosts/tests.rs`.
