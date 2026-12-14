---
name: playtest
description: "Use when asked to playtest or watch the game, pursue a gameplay goal, verify a feature by playing, judge motion or pacing, or hunt gameplay bugs in Final Factory (the 020 harness): boot or attach a session, drive with ffauto commands, observe by state snapshots, screenshots and visual episodes, wait on predicates, judge outcomes, write reproducible bug reports. Not in an ffu checkout: use ffu-playtest."
---


**Multi-machine orchestration is the default:** read and apply
[Ben's all-machines requirement](../project-memory/memories/feedback-prove-over-live-networked-machines.md).
Assign the available fleet real work, run live built-player acceptance across those machines,
and collect each job's result. Local tests and local subagents do not substitute for remote coverage.
# Agent playtest sessions (feature 020)

**Verify action prerequisites and outcomes:** read
[health, arrival and construction gates](../project-memory/memories/playtest-arrival-and-alive-gates.md).
A completed movement chain is not proof of arrival; assert authoritative proximity before
dependent actions and inspect health/bots plus the actual constructed result.

**Standing authorization:** Ben has authorized launching, driving, screenshotting, testing, and recovering Final Factory on his machines during development. Do not ask again for app use or routine playtest steps. Use existing project-specific tools, bounded calls, and autonomous recovery; platform permissions remain independently enforced. Read [the authorization and uninterrupted-run rule](../project-memory/memories/drive-interactive-verification.md) before handing any routine step back to Ben.


You drive the REAL game — real input paths, real validation, real UI raycasts. The engine
provides fidelity + memory (the session journal); **judgment stays with you**: decide whether
what you observed is correct, and write up what isn't. The full command vocabulary is
**`docs/ffauto-command-reference.md`** (generated from the runner's dispatch table —
regenerate with `python scripts/generate-ffauto-reference.py`, never grep the runner);
`ffauto:help` is its runtime mirror (FR-009). Anything in neither place is not drivable yet,
and that gap is worth noting, not working around silently.

Prerequisites: the MCP bridge is up and pinned to THIS project's instance (CLAUDE.md 🔌 rule).
The `drive-game` skill documents boot mechanics (menus, saves, Step()-pumping, screenshots) —
this skill layers the 020 session/observe/wait surface on top. Prefer `ffauto:` commands over
ad-hoc `execute_code` mutations: commands journal automatically and are REPLAYABLE (FR-007);
a bespoke snippet is neither. `execute_code` stays legitimate for read-only probes and for
surfaces the vocabulary doesn't cover yet.

## The execution model (F2) — read this first

The editor is usually OCCLUDED, so the player loop is FROZEN except when you pump it:

- Issue commands via `execute_code`:
  `Behaviours.Multiplayer.LocalMultiplayerAutomationCommandRunner.TryExecute("ffauto:...", out var r); return r;`
  From a shell, `python scripts/unity-bridge.py ffauto "<cmd>" ...` (or `ffauto -`, one command per line) does it in
  one call and stops at the first failed command; never wrap `TryExecute` in an eval or heredoc chain (w4966).
- Pump frames in ≤600 `UnityEditor.EditorApplication.Step()` calls **per execute_code call,
  cumulative across loops in the call** (a 3000-step total wedges the bridge past its timeout).
- `waituntil` NEVER blocks interactively: it returns `wait-N registered ...` immediately.
  The loop is: `waituntil` → pump ~300–600 steps → `ffauto:wait.status|N` → repeat until
  `satisfied`/`timeout`. Timeouts count GAME time (frames that actually ran), so a frozen
  loop never spuriously expires a wait — but it also never progresses one: **no pumping, no
  progress**.
- In `.ff-local-automation.json` chains / `.playtest` SetupCommands the game ticks on its own
  and the chain awaits each `waituntil` inline — same command text, both modes (that's what
  makes a journaled chain replayable as a repro).

## Booting a session

⛔ **Run the drive-game MANDATORY preflight before every boot** — `active_scene` must be
`Assets/Scenes/main.unity` (a null/empty scene deadlocks the boot forever), and two
`Time.frameCount` reads to tell an occluded-frozen editor from a free-running one. Run it again
before ever reporting the editor or bridge as wedged. See `drive-game/SKILL.md`, top section.

**Choose the fixture by the hypothesis.** Default to Wittle Base, FlatMap plus a targeted
blueprint, or the smallest focused save that contains the behavior under test. Reserve MeltCPU for
an explicitly stated worst-case population/performance/load question; its extreme scale and low
frame rate obscure ordinary behavior, visual-continuity, and feel judgments. A focused scenario at the
game's rate (20 UPS since w4404) plus a visual episode is the normal motion-acceptance path.

**Interactive attach (F8 — the normal playtest flow):** boot the game via the drive-game
recipes (New Game or Load Game), then `ffauto:session.start|<label>`. The session records the
loaded save in `session.json`. Play, and save forward under NEW `claude_playtest_*` names
(never overwrite a dev save — D8; every save-as is journaled + added to the header).
`ffauto:session.stop` when done.

**Config bootstrap (scripted/replay):** write `.ff-local-automation.json` at the project root
with `Enabled:true, AutoStartInEditor:true, Role:"Host", TargetClientCount:1, Label:<label>`,
plus `Seed` or `SaveName` (a COPY of any dev save, or a `claude_*` save) and optionally
`PostReadyCommand` (a `;`-chain — this is how a recorded repro replays). The editor poller
auto-enters play and the session starts/stops itself. **Delete the config file when done — a
leftover auto-plays on the next editor boot.**

## On the ffbox build server — `ffplaytest`, or a live bridge when the run has one

A Discord `fix`/`dev` turn runs in a container. It MAY have a live editor on the MCP bridge
(`ffmcp`, off by default per agent class, and the prompt says whether it is up) — in which case
the pump-and-poll flow above applies as it does anywhere else, through
`mcp__UnityMCP__execute_code`. Without it there is no editor and no bridge, and none of that flow
applies. What it has is `ffplaytest --chain 'ffauto:...;ffauto:...'`
on its PATH: one host session, the chain run as `PreConnectCommand` (a solo host never reaches the
post-join chain — it clamps `TargetClientCount` to 1 and then waits 900s for a peer), the journal
reported as JSON, and the automation config deleted on every exit path. Two limits: the automation
harness was on **develop, not master** until w1137 (2026-10-12, master the one trunk), so a run on a workspace cut from the old master gets exit 3 and a message saying so;
and there is **no GPU** in that container (software GL under Xvfb), so functional repro is sound
and frame timings are meaningless. `unity-editor` is also directly runnable there — the allow list
is bare `Bash` — but prefer the wrapper, which owns the cleanup, the licence seat and the
per-invocation paths. See `ffbox/README.md` in the [Final-Factory/ffbox](https://github.com/Final-Factory/ffbox) repo.

## Attach to a BUILT PLAYER instead — no pumping at all (feature 068)

**Prefer this whenever the hypothesis does not need editor internals.** The occlusion tax above is
an EDITOR problem: an occluded editor runs ~2 fps and its player loop is frozen between `Step()`
calls, which is why the pump-and-poll loop exists. A windowed built player measured **141 fps
fully occluded** on the same machine, so attached play has no pump, no `Step()` cap, no
bridge-timeout risk, and no "did the frame actually run" doubt. It is also the SHIPPING target:
what you observe is what a player gets.

Boot one with the channel on (the solo bootstrap gives it a world — the v1 vocabulary has no
menu verbs, so the channel cannot start a game itself):

```sh
python scripts/nightly/player_slots.py launch --detach "<build>/finalfactory.exe" -- \
  -ffAgentControl true -ffAgentControlDev true -screen-fullscreen 0 \
  -ffSoloNewGame my-seed -ffSoloFlatMap true -ffSoloQuitAfterSeconds 3600 -logFile <tmp>/player.log
```

Then wait until the world is loaded before the first command: `GET /v1/snapshot/minimap` answers 200 without
"unavailable". `/v1/snapshot/player` (and `observe.state|player`) answer 200 while a `-ffSoloNewGame` player still
sits at the title menu: w9184 (beast, 2026-12-14) waited on that, and its first chain drove the title menu (setup
refused, the leg void).
`-ffSoloLoad <save>` loads a save instead (`NightlySoloBootstrap`; the game repo's
`specs/w884-one-tutorial/play_normal_tutorial.py` and `ffd.py` drive a player this way).

⚠️ **Not `-ffAutomationRole host -ffAutomationTargetClients 1` for one player** (w1146, lothdesktop, 2026-10-12): that
host waits for its client, and the develop nightly 3596c18d sat at the title menu for over 5 minutes, every command
answering `state_not_playable` ("the game is 'menu'"). The automation roles are for a host and client pair
(`scripts/audit/run_build_multiplayer_audit.sh`).

**Not beside another worker's timed run** (w1750, lothsahn: "Why is the game player running if the worker has an exclusive lock on beast?"): while another worker holds the machine's bench lock for a timed run, `player_slots.py launch` (every launch path), `record_clip` and FF Factory's shell guard refuse a player or a clip there, with `bench lock held by worker <id> (...), until HH:MMZ`. Move the work to another machine, or wait: `--bench-wait <s>` (or `FF_BENCH_WAIT_S`) waits up to that long and starts when the hold ends. Your own timed run's players pass. `python scripts/bench/bench_queue.py status` shows the queue; the game repo's `Documentation/Bench-Lock.md`, "No players or clips beside a timed run". A refused launch exits 5.

⚠️ **Never run a built player from its build folder** (a sandbox's `Builds/…`, `builds/<sha>-win`,
a temp dir): every new exe path raises the Windows Firewall "allow finalfactory.exe?" prompt and
stalls the run. `player_slots.py launch` (game repo, `scripts/nightly/`) runs it from a player slot,
a firewall-allowed path (On a worker-root install (LothDesktop since w576) each sandbox slotK has its own two player folders, `players/slotK-0` and `slotK-1`: `launch` picks them from the sandbox it runs in, and `--peer 1` puts a same-build client in `slotK-1` (project-memory `feedback-built-players-run-from-the-slot-pool`).), and and takes `finalfactory.exe`, its folder, a `.app` or the binary
inside one. `--detach` prints `{"pid", "player", "slot"}` and returns; without it the launcher waits
and returns the player's exit code. Stop the player by that pid; `-ffSoloQuitAfterSeconds <n>` ends it by itself,
and before DONE end what `ff-leftovers list` shows of your session and say what (`ff-leftovers end` ends them; evidence-gate
`checklists/done.md` item 4, w1196: two leftover players ran 27 h and 34 h on biscuit). Mark it by its `-ffAutomationLabel`
or `-logFile`, not its build path (the command line names the slot). Bash scripts: source
`scripts/nightly/player_launch.sh` and start `"${FF_LAUNCH[@]}" "$PLAYER" -- <args> &`.
Enforced since w4167 (lothsahn, 2026-11-14: "They should only be using sandboxes and player slots. They're triggering firewall warnings"): FF Factory's shell guard refuses a player started outside a slot, and a bash/python/PowerShell script handed one (a `$TMPDIR/builds/<sha>-win` path) unless that script starts its players through `player_slots.py launch` or `FF_LAUNCH`; `launch` refuses (exit 3) a slot whose exe has no firewall allow rule instead of starting it. Hand a tour script the build folder and let it launch through the slot.

⚠️ `-ffAutomationDeterminismAudit false` REQUIRES `-ffAutomationWriteReport false`, or the session
dies on "Determinism report publication failed". ⚠️ Windowed, never `-batchmode`: a headless player
renders no frames, so `/v1/screenshot` answers 409 `no_frame_available`.

The game publishes `session-{pid}.json` (port + bearer token) under
`<data root>/AgentControl/` (`python scripts/game_data.py where`; on a worker install your sandbox's own folder, w5557), **one folder for every player of that root**: bind to the pid
your `launch --detach` printed (its JSON names that pid's `agent_session` file) or ask
`python scripts/nightly/player_slots.py mine --one` (your session's own players, each with its own file), and pass
`--pid` to `ff-agent`; never take the newest file there (w1856: a worker drove another worker's player that way; evidence-gate
`lessons/research-the-route-before-you-say-cant.md`, "Drive only the player you launched"). Drive it with `ff-agent` if the kit is on the machine
(`Tools/AgentKit/<platform>/ff-agent`), otherwise `curl` — same HTTP surface, and
`contracts/agent-channel-http.md` in the 068 spec is the contract either way. **127.0.0.1, never
`localhost`**: Mono's `HttpListener` answers a `localhost` Host header with 400.
⚠️ **On a worker install, go straight to the HTTP call** (w6520, lothdesktop, 2026-11-27, the 1.0.0.67 game repo kit):
`ff-agent --pid <pid> cmd ...` and `ff-agent --session <file> cmd ...` both answered `unknown command "--pid"`, and
`ff-agent cmd ... --pid <pid>` answered "no running game with pid N has agent control on" while the player's log said
`[AgentControl] Listening` and its `session-<pid>.json` sat in `<data root>/AgentControl`. A `POST
http://127.0.0.1:<port>/v1/command` with `Authorization: Bearer <token>` from that file's `port` and `token`, body
`{"actor":"local-player","chain":["ffauto:..."]}`, worked at once (a ten-line Python `urllib` script).

| editor path | built-player path |
|---|---|
| `execute_code` → `TryExecute("ffauto:…")` | `POST /v1/command` `{"actor":"local-player","chain":["ffauto:…"]}` |
| pump ≤600 `Step()` calls, then `ffauto:wait.status\|N`, repeat | `ff-agent … --wait`, i.e. `GET /v1/chain/{id}?timeoutMs=30000` — the game blocks server-side and answers when the chain settles |
| `observe.state\|<scope>` via `execute_code` | `GET /v1/snapshot/<scope>` (10/s, then 429 + `Retry-After`) |
| `manage_camera` game-view capture, focus traps | `GET /v1/screenshot` (2/s) — a real game frame, overlay UI included |
| `read_console` for errors | `GET /v1/journal` — the same session journal, already structured |

**The tier is narrower than the editor's.** A shipped player grants `player-safe`: the dev
fixtures (`inventory.add`, `spawn.*`, `desync.inject`, `visualepisode.*`) come back `rejected` with
`"reason":"capability_denied"`. `GET /v1/help` lists exactly what this actor may run — trust it
over memory. Pass `-ffAgentControlDev true` for the full set when a playtest genuinely needs a
fixture.

**Desyncs upload from a plain `-ffAgentControl` session.** Without `-ffAutomationRole` (the recipe
above has it), `-ffAgentControlDev` or `-ffHonestPlay`, the game treats the session as a player and
sends its desync and crash reports to ffintake. Never hunt desyncs that way; see project-memory
`feedback-no-desync-hunts-on-plain-agent-control`.

**Cleanup (SC-006) is different too, and simpler**: `DELETE /v1/session` detaches without ending
the game (the player keeps playing; other peers see the agent-driven marker clear), and stopping
the player removes its discovery file. There is no `.ff-local-automation.json` to delete unless you
wrote one, no play mode to exit, and no `isPaused` to undo.

### Play at 4x unless the check needs real time (w931)

Ben (2026-10-10): "turn up the timescale and play the game faster because you're a computer, not a human". Add
`-ffGameSpeed 4` to a single-player or lone-host player's launch (or send `ffauto:game.speed|4`, dev tier). It plays the
same heartbeats four times as fast; multiplayer stays 1x by itself once a client connects. Keep 1x for anything judged
in real time: motion and feel episodes, flicker, VFX and clips for Ben, voice lines, subtitles and tutorial narration,
fps/UPS/perf numbers, and wall-second holds (`movement.hold`, `mobilestation.drive`, `mobilestation.panelrotate`). The
drive-game skill ("Play faster: game speed") and `Documentation/Game-Speed.md` have the limits.

### The Esc menu strands an attached single player; never use OS input (w1012)

The agent channel refuses every command while single player is paused behind the Esc menu (`409 state_not_playable`),
`ui.menu|close` included, so `ui.menu|open` strands the session until the player is restarted. Reach the Esc menu only
through verbs that close it again: `ui.savegame|<name>|resume` and `ui.loadgame|<name>`. Its Settings panel (and the
title screen) cannot be driven over the channel: say so in the report as a gap, do not work around it.

**Never send OS mouse or keyboard input** (`SetCursorPos`, `mouse_event`, `keybd_event`, PowerShell click helpers) to a
built player on a shared machine. On beast (2026-10-11) another sandbox's `finalfactory` window lay over w1012's at the
click point (`WindowFromPoint` named the other pid), so both clicks landed in another worker's game. `PrintWindow`
captures an occluded window fine, so a still of it is safe; input is not.

### Key chords, relaunch ports and state reads in a built player (w1122)

- **`input.action` chords do not reach legacy-keyboard guards.** It presses the action's binding on a virtual Input
  System keyboard (`ExecuteInputAction` in `LocalMultiplayerAutomationCommandRunner.cs`). A guard that reads the real
  keyboard (`InputHelper.IsAnyModifierKeyHeld` -> `RealKeyHeld = Input.GetKey`, plus Steam keys) never sees its Ctrl or
  Alt. So `input.action|Cut` (Ctrl+X) while riding also fires Toggle Ride Vehicle (plain X, guarded at
  `VehicleRideAction.cs:32`) and the player gets out, which a real Ctrl+X does not do (w1122, lothdesktop, 0.50.0.99).
  When a plain-key action shares the chord's key, enter the tool with `player.mode|copy|cut|deconstruct` (the panel's
  path) and say which path you drove.
- **Relaunch a killed automation host on a new port.** Its `-ffAutomationPort` can stay bound for minutes: the next
  player on that port stops at the title menu (`/v1/hello` says `state menu`) with "Unable to start localhost host on
  port N" in its log.
- **State reads:** `ui.modal` returns `controllerState` (`Default`, `Copy`, `Cut`, `Deconstruct`, `BlueprintPlacement`,
  `VehicleRideState`, `AddMoveCommandState`...); read it before pressing Escape, since an Escape that opens the Esc
  menu strands the session (above). `perf.sample|<seconds>` writes `[PerfProbe] PerfSummary` and `PerfSystems` lines
  (per-system main-thread ms) to the player log. Saves load by name from `<data root>/UserData/saves/`
  (drive-game `recipes.md`), not the older `saves/` folder beside it.

### What the agent channel cannot reach in a built player (w2470)

Measured on lothdesktop, 2026-10-28, a built player of FinalFactory f7901a742d:
- **`input.type` with no focused field types into the game.** It answers `typing '<text>' ... into no focused field`, and
  each letter goes out as a hotkey ("Gatling" opened the Info tab). Focus the field first with `pointer.moveto` and
  `pointer.click` (the click takes no coordinates). Before you trust what follows, check that the answer names the field.
- **An injected Escape never reaches a focused TMP field.** `pointer.holdkey|Escape` goes through `InputHelper.InjectKey`,
  which the game's key readers see but a TMP input field does not. The field stays focused, so InputHelper rightly
  blocks game keys and later Escapes do nothing either. Whether Esc leaves a text field cannot be checked over the
  channel; say so, and rest that case on `TextFieldOwnsInputTests` in the editor.
- **`pointer.holdkey|W` does not move the ship**, because the Input System never sees it. Use
  `movement.hold|<x>|<z>|<seconds>` (`play_normal_tutorial.py` does).
- **`pointer.wheel` over the Technology window pans the tech tree, not the list's ScrollRect.** A check that the list's
  scroll is kept needs another route: the code, or a list a wheel reaches.

### Station selection in a built-player tour (w5087)

On beast, 2026-11-22, w5087 (the nightly review of FinalFactory #4143, #4138 and #4140: station input, Escape and
selection) compared built players of master 15f9b1c02d, its base 5d428ee033 and a fix, shot for shot.
- **A tour's reset must never click the ground with a whole station selected.** Since #4074 a plain click on open space
  with a whole station in Move flies it there, so the next leg starts with the station somewhere else. Reset with Q,
  Escape steps or `ui.modal` reads, not a ground click.
- **A station box over the channel must cover the station's Command Core** (corrected by w5093, measured in a built
  player of 1e9743adbc). `StationSelectInput.CollectCovered` takes only the stations whose
  `Hauler.MoveableStructureReference` lies inside the box, so w5087's box over the station's other buildings selected
  nothing, on base and fix alike. Over the core, a plain `pointer.drag` in the world, a Ctrl drag
  (`pointer.holdkey|LeftControl|240` first: the box reads `InputHelper.GetKey`, which counts an injected key held) and a
  drag on the open map each selected the station whole. The group key is `stationgroup.savegroup|N` and
  `stationgroup.group|N`. One station goes to the ordinary selection, so `stationgroup.state` reads `selected 0/50`:
  judge Move and Land from the shot. The ffauto reference's `pointer.drag` row says the same.
- **`blueprint.ghosts` reads only the held blueprint,** not a station's Move or Land preview: judge those from the shot.
- **Compare builds only on the same tour file.** A fix run on a newer tour (a changed reset) differed from HEAD in shots
  the fix never touched; rerun the base on the same file before you call a difference.
- **Swap keybinds files with `game_data.py snapshot`, `put`, the leg and `restore --name`.** `game_data.py run` with a
  `bash -c` command hung before the player started.
- **`python scripts/unity-bridge.py run-tests --tests A,B` runs the merge gate's list** when MCP `run_tests` answers busy.

### Clipboard chords and boxes on a client (w5135)

Measured on LothDesktop, 2026-11-22, a host and client of FinalFactory 4de4777b81 (PR #4183, waypoint cut, copy and
paste) under ffnightly.py:
- **Chords that are Input System actions go through `input.keys`; Ctrl+V does not.** `ffauto:input.keys|LeftCtrl@0:20,X@5:5`
  (and `C`, `Z`, `LeftCtrl@0:20,LeftShift@0:20,Z@5:5` for redo) performed Cut, Copy, Undo and Redo. Paste reads
  `InputHelper` (`PasteAction.PasteChordPressed`), so send `pointer.holdkey|LeftControl|20` then `pointer.holdkey|V|2`,
  then `pointer.click|0` to place.
- **Move the client's camera before a box.** The client's camera follows its own player, so walk it there first
  (`movement.goto|<x>|<z>|...` in world units, tile*10+5; ffnightly.py refuses a client `player.setposition` after the join). A box that
  starts under the hotbar selects nothing; the client's log shows `[InjectedClick] ... overUi=True`.

### Input timing bugs: sweep the click length at a pinned frame rate (w3988)

On beast, 2026-11-12, w3988 (the nightly review of FinalFactory #3543, panning the open map with a right drag) checked
built players of master f234b31697, of a first half-fix and of the full fix.
- **A unit test of an input latch can share the bug's model.** The controller runs every action's `PerformActionUpdate`
  before `CheckStateChange` (`PlayerController.cs`). So a hold decided on frame F changes the state at the end of F, and
  its action first runs with the button down on frame F+1. On master, a still right click on the open map whose last held
  frame came just before or on that decision acted neither as a hold nor as a quick click: the ghost under it stayed. The
  half-fix passed its own test because the test assumed the hold acted on F. A built player still kept 2 of 3 ghosts
  under 5-frame clicks. Model the frame on which the state change takes effect, and check the fix in a built player.
- **Reproduce frame-boundary bugs this way.** Launch the player with `-ffFeelFps 20 -ffFeelVsync 0` to pin it to 20 fps.
  Then sweep `pointer.click|1|N` (N held frames) over N around the threshold, one target per N, and read each target back
  (`snap structure?x=&z=`). At 20 fps master kept 8 of 8 ghosts at N=4 and N=5, and removed every ghost at the other
  lengths. The fix removed 36 of 36.
- **`ui.mapfocus` takes world units (tile × 10).** On a flat map, waiting ghosts beyond the arena (rows from about z 60)
  cannot be clicked from the open map, at any click length: keep the swept targets near the origin.

### Testing the DEMO build (w1012)

The release lane's demo edition is the main build with one flag flipped: `Editor.ReleaseBuild.Build -ffEdition demo` ->
`BuildCommand2.SetDemoMode` sets `DemoController._isDemo` in `Assets/Scenes/main.unity`; no define, no other asset. For a
drivable demo player commit `_isDemo: 1` (the `_isDemo: 0` line in main.unity) on a throwaway branch that is never
merged, and run `scripts/nightly/build_player.sh <project> <that sha> win|mac <cache>` (a Development multiplayer
player, ~15 min on beast). `MP-tutorial-e2e-loth` and `tutorial_check.py` run on it unchanged. What the demo gates, to
look at: `MainMenuPanel` (Buy Now button, DEMO BUILD label), `TechnologyButton.SetTechStateBackground` and
`TechnologySelectionPanel` ("Not available in the demo" + Buy Now on a `DisableForDemo` tech),
`ResearchQueueClientRequest.IsLockedBehindDemo` (host refusal), and `TutorialCompleteForDemo` ->
`DemoController.ShowDemoReminder` (the "Enjoying the demo?" panel when the tutorial's last step completes). The
first run found a demo-only NullReferenceException each time research ended (FinalFactory #1473): run the demo, the
main build's tests never take the `IsDemo` branch.

`ffnightly.py run` takes the machine's lab lock in `FF_NIGHTLY_ROOT` (`<worker root>/nightly/lab.lock`), shared by every
sandbox on the machine: on a busy machine it answers "the lab is locked by another run" at once. Retry it in a
background loop (every 30 s); never point `FF_NIGHTLY_ROOT` elsewhere to dodge the lock, which keeps windowed runs from
loading the machine together.

**A "the button says yes but the click does nothing" bug needs a real-click lane (w3208).** `ffauto:ui.click` drives the
real EventSystem raycast at the control's centre and returns before the effect lands (a Quick Craft craft landed about 17
heartbeats later), so `poll` the outcome (the button's `data.interactable`, an inventory total) with a `timeoutS`, never a
snapshot right after the click. Before you trust a click, `ui.read|hud|<path>` the button and the HUD block next to it and
compare their `screenRect`s: at 1280x720 Quick Craft's buttons 7-10 sat under `ActionBarParent/Hotbars`, so a click there
hit the hotbar. Run the lane on master's build (RED) and on the fix (GREEN), and assert the anti-vacuity first (the button
is shown and interactable). Example: the game repo's `scripts/nightly/scenarios/REG-w3208-quickcraft-click.json`.

## Multiplayer gameplay fixes need two real built players

Finalize, copy, and compare both peers' baseline reports **before** injecting a disconnect,
reconnect, recovery, or load. Those transitions can destroy the client bootstrap and prevent
its report from being published. Keep lifecycle results separate from the already preserved
baseline; runtime absence of desyncs cannot replace a lost paired report. See
[the mining/reconnect evidence lesson](../project-memory/memories/live-baseline-before-lifecycle.md).
For final shutdown, release both peers' owned gates and wait for BOTH automatic bootstraps to
reach `report-written` before stopping either process. Preserved manual checkpoints alone do
not satisfy this shutdown barrier.
A timing-valid visual episode also needs the intended subject in frame: inspect that framing
before using the episode to assess motion.

**Visual changes are verified on video, not stills** (Ben, 2026-09-29). Any change to VFX, shaders,
animations, particles, camera feel or other visual presentation gets 60 fps clips, before and after,
from gameplay angles, covering the effect's whole lifetime (`record_clip`). Review them with
`watch_video --mode vfx` against a written description of the intended look, and step through the
frames. The PR links the clips and the review report. Once Ben has approved a look, compare
against that approved clip. Screenshots alone don't count. Recipe: `ff-agents:watch-video`. **Before you write "matches", hunt for what should not be there** (w895, w1015): per still or frame, list what is visible that the brief did not ask for (ghost or leftover copies, dark silhouettes, stale UI, overlaps, z-order, flicker, clipped text) and explain or fix each ([lesson](../evidence-gate/lessons/visual-fixes-are-verified-by-looking.md#hunt-for-what-should-not-be-there-w895-w1015)).
A screen, panel or layout also goes through `ff-agents:unity-ui` and the evidence-gate's
`checklists/ui.md` (w718).

**Where review media goes** (w309, Lothsahn 2026-10-03): publish the stills, clips and review report with FF Factory's `publish_review` tool (`mcp__sandbox__publish_review` in a BEAST sandbox, `mcp__machine__publish_review` on a machine; `topic`, `files`, `note`). It puts them in the review folder on BEAST (`F:\ffsb\_review\<topic>\`) and answers the paths to put in your report and the PR. Never ssh, scp or copy review files across machines. A session without the tool (FF Factory not yet updated) keeps them in its worktree, lists the local paths, and says they are not published.


For a multiplayer gameplay defect or fix, the acceptance playtest runs matching current builds on
two physical machines, on whatever OS is free. Add a cross-OS pair (a Mac host) only when the change can differ by
platform ([when](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-determinism-pair-is-any-two-free-machines-a-cross-os-pair-only-when-the-change-can-differ-by-platform-w1692-2026-10-21)).
Drive the other peer with a direct child or another explicitly coordinated agent, and replay the
reported sequence through real inputs on both players. Start a fresh-join case with no actions, then
add movement, the developer-console step when the report used one, miners, and recovery/rejoin when
relevant. Keep the phases distinct so the evidence identifies when divergence begins.

Capture both peers at matching milestones and open every image with `view_image` or the runtime's
equivalent before recording a visual verdict. Use a visual episode for motion; still images do not
prove movement, timing, or continuity. Record source/build identity, platform, transport, roles,
scenario, inputs, heartbeat window, duration, lifecycle/desync/crash outcome, artifact paths, and
gaps. The determinism skill owns the unweakened all-field comparison. See
[cross-machine built-player gameplay acceptance](../project-memory/memories/cross-machine-built-player-gameplay-acceptance.md)
for the full gate and Windows interactive-launch cleanup rules.

**Built-player screenshot pixels are not native pointer coordinates.** `GET /v1/screenshot`
defaults to a 1280-pixel maximum edge and downscales larger views; `X-FF-Width` and
`X-FF-Height` describe that returned PNG. `ffauto:pointer.moveto|x|y|screen` instead takes raw
bottom-left-origin pixels in the live `Screen.width` × `Screen.height` view. Scale between them:
a 2560×1289 view returns a 1280×644 PNG, so PNG slot `(752,50)` from the bottom-left is roughly
native `(1504,100)`. Read [the coordinate-scale lesson](../project-memory/memories/built-player-screenshot-coordinate-scale.md)
before driving built-player UI.

Do not infer the live view from launch `-screen-width`/`-screen-height` or saved display prefs:
saved display settings can override launch dimensions, and the prefs can still differ from the
current view. Prefer read-only native screen metadata when the harness exposes it. The existing
`ffauto:pointer.moveto|999999|999999|screen` bounds diagnostic reports the actual view, but it
also moves the pointer; move it back to the intended point before any click.

## The drive → observe → judge loop

1. **Drive** with the real-input commands: `pointer.*` (world clicks; placement needs
   press → ~25 pumped frames → release; CLOSE open panels first — they occlude world clicks,
   which is correct behavior), `ui.open/close/click/set/read` (content selectors:
   `CraftButton[item=Bat]`, `ListItem[text=save_name]`; `ui.open|<panel>` is not a toggle: a second call answers
   "already open (no-op)", and right after another panel a first call can fail `bad_arguments`, so retry until the reply
   says "opened", w4871), `movement.goto|x|z` (closed-loop —
   don't hand-compute flight legs), `mining.until|<ore>|<count>`, plus the networked verbs
   (`construction.*`, `research.*`, `setting.*`). `construction.place` takes a BLUEPRINT
   string, not an item name — place structures via the real UI instead.
2. **Wait** on the outcome you expect: `waituntil|structureBuilt|x|z|60` (F4: a placed frame
   is NOT built; `frame` mode exists for the intermediate check),
   `waituntil|itemCount|Iron Ore|50|120`, `waituntil|notification|<substring>|30`, etc.
   Pump-and-poll as above. A `timeout` is a FINDING to explain, not an error to retry blindly
   — `observe.state|tasks` shows `pendingReason`, `observe.state|nearby|x|z|r` shows the F7
   `power.satisfaction` RATIO (0.28 satisfaction runs crafters at 28% and looks exactly like
   a stall — check power before calling anything a bug).
3. **Observe** structured state (`observe.state|<scope>` — player, inventory[|craftable=all],
   nearby, tasks, research, objectives, alerts[|sinceSeq], session) — snapshots are the
   primary oracle and are written into the session dir. `observe.state|session` also lists
   registered waits.
4. **Judge**: compare expected vs observed YOURSELF. The game's own feedback is in
   `observe.state|alerts` (notifications, dialogs, placement rejections journal automatically
   — D4). An action a human would see fail must be visible there; if it ISN'T, that's an
   FR-008 bug in its own right.

**Allow the real inventory UI to settle between steps.** Without bounded render waits between
opening the inventory, resolving its current slot, placing the pointer, clicking, closing, and the
next pointer placement, the observed slot was stale or the click did nothing. Pump or wait between
those steps and verify the result before continuing; do not assume a same-frame chain exercised the
interaction.

**Blueprint cleanup has two parts.** `ExecuteBlueprintDrop` calls both
`PlayerDataController.CleanupBlueprintItems` (owned preview entities) and `ClearBlueprint`
(buffer/native allocations); `ClearBlueprint` alone does not remove ghost entities. Use actual
right-click when validating the player's input path; `blueprint.drop` is valid for harness
cleanup. See the linked coordinate/cleanup lesson for the evidence boundary.

**Upgrade input requires a functional selection check.** Open `ui.open|upgrade`, select a real
From/To pair, click Begin, and drag a visible rectangle. Reopening a panel or seeing it close is
insufficient — the failure mode this guards against is a `SwapStructureAction.Start` that holds
a null player controller and only fails once selection actually runs. Repeated empty row paths
are ambiguous, so select them via observed pointer coordinates. An empty selection rectangle
proves input lifetime, not successful replacement of an actual structure.

Test Begin while a placement item is still held. `PlayerDataController.UpgradeToolOnSwapsSelected`
invokes `RequestClearPlayerHand` before changing state
(`Assets/Scripts/PlayerController/PlayerDataController.cs:437-446`); otherwise
`UnitSelector.IsReadyForSelection` rejects the nonempty hand. Accept it only when a built
structure was actually replaced on both peers: the swapped structure in each peer's snapshot,
the matching inventory move (one of the old kind back, one of the new kind spent), and
screenshots of both. Reproduce the real input sequence; do not pre-clear the hand or substitute
`construction.swap` when verifying this callback.

For world placement, `pointer.click|0|2` is only two rendered frames
(`Assets/Scripts/PlayerController/AutomationPointer.cs:61-75`). Placement samples held input
in a heartbeat group (`Assets/Scripts/ControllerSystems/BlueprintPlacementSystem.cs:212`;
`Assets/Scripts/FFCore/Systems/FinalFactorySimulationRateManager.cs:39-72`), so the pulse can be
missed between ticks. Move, let the preview settle and inspect it, then press, wait one second,
release, and verify a built structure in the snapshot. That is a stable fixture recipe; it does
not prove quick player clicks are reliable. Use separate command-array elements for
AgentControl HTTP chains, as specified in its contract; do not pass a semicolon chain as one element.

**A nearby asteroid's reported `tile` is its footprint anchor, not its center.**
`PlaytestStateSnapshot.CaptureNearby` emits `Placeable.GridTile` directly
(`Assets/Scripts/Behaviours/Multiplayer/PlaytestStateSnapshot.cs:354-364`), while `Placeable`
derives its center from that lower-left anchor and its width/length
(`Assets/Scripts/FFComponents/Core/PlaceableAuthoring.cs:191-207`). Resolve the asteroid footprint
before choosing a miner placement tile; treating the snapshot tile as the center can put the miner
on the asteroid or on the wrong edge.

## Screenshots — two channels, be honest about which (F3)

Journal a marker FIRST (`ffauto:observe.screenshot|<note>|world` or `|ui`), then capture on
the agent side. **Judging UI (alerts, panels, HUD, objective cards) needs the `ui` channel**
— a world capture cannot show overlay UI, and correlating an alert with a capture that can't
contain it is a vacuous check.

**The capture mechanics live in ONE place — the `drive-game` skill's "📸 Screenshots — THE
canonical recipe" section** (Free Aspect prerequisite, the two channels, the never-focus-with-a-
blueprint-in-hand trap). Don't re-derive them here. Playtest-specific on top of that:

- `ui` marker → capture with a UI-inclusive channel. The composited `manage_camera` game_view
  capture (Channel A) is the safe default: no focus click, works occluded. Fall back to
  `ScreenCapture` + focused GameView (Channel B) if it comes back blank/stale.
- `world` marker → records intent, but a genuinely UI-free capture is NOT available (the
  camera-specified render returns BLANK), so what you get still has overlay UI. Say so when a
  finding leans on it.

## Watch motion over time — temporal visual episodes (feature 058)

**Use a visual episode whenever the claim is about motion, pacing, stutter, animation continuity,
or another multi-frame presentation behavior. A screenshot cannot prove those properties.** The
engine-side source of truth is `Documentation/Agent-Playtest-Harness.md` → “Temporal visual
episodes”; exact syntax and artifact rules live under
`specs/058-agent-visual-episodes/contracts/`. Do not substitute a hand-recorded screen capture for
that evidence path.

1. From an active playtest session, run
   `ffauto:visualepisode.start|<episode-id>|[scenario-id]|[tracker-kind]`.
2. Poll `ffauto:visualepisode.status` until `status=Recording` and
   `preflight.status=Passed`. Stop on `Invalid`/`Incomplete`; capture is not active during the
   two-second timing preflight.
3. Exercise the real player action. Put `ffauto:visualepisode.mark|<name>|[note]` immediately
   around the event that matters so the review can jump to it.
4. Run `ffauto:visualepisode.stop|<reason>` after 2–15 seconds. `Complete` means the raw evidence
   finalized cleanly; it does **not** mean the behavior passed.
5. Resolve a Python runtime with Pillow/NumPy (use the Codex workspace-dependency helper when
   available; do not assume system Python), then build:
   `<python> scripts/visual-episode-review.py build --episode <absolute-episode-directory>
   [--scenario <scenario-json>]`.
6. Open the generated `review.html` — this is the **Watch** surface. Play at normal speed and slow
   motion, step individual observations, jump through markers, and check its visible playback
   status plus `window.visualEpisodePlaybackDiagnostics`. Skipped paints/observations invalidate
   the playback; never judge a stutter from a player that skipped evidence silently.

Raw frames/JSONL are immutable evidence. Add an agent judgment only after watching the generated
review, and cite exact markers/observations. Use the CLI's `list` and one-exact-path `prune`
operations for eligible machine-local episodes; never manually delete an active, incomplete,
referenced, or bug-linked episode directory.

## Bug reports (D6 — the journal IS the repro)

For each finding, write `bugs/<n>-<slug>.md` in the session dir
(`~/Library/Application Support/Never Games/finalfactory/PlaytestSessions/<label>/`):

```markdown
# <one-line defect statement>
- **Session**: <label>, world <seed/save>, heartbeat range <hb..hb>
- **What I did**: journal seq <a>..<b> — the exact ffauto command chain (verbatim, replayable)
- **Expected**: <what a correct game does>
- **Observed**: <what happened> (snapshot refs snapshots/<seq>-<scope>.json, screenshot marker seq=<n>)
- **Game feedback**: <alerts journaled, or "none — silent failure" (itself an FR-008 finding)>
- **Repro**: same seed/save + paste the command chain into PostReadyCommand (`;`-joined) or a .playtest
```

Reproduce it once from the recorded chain before calling it a bug (SC-004). Distinguish
"the game did the wrong thing" from "I drove it wrong" — rejection feedback in `alerts` +
the F7 power ratio + F4 pendingReason are the discriminators the harness gives you.

## Delegating drive legs (cost control)

Fully specified pump-and-poll legs (fly here, mine until N, click through a craft chain, poll a
wait to completion) can be delegated, while goal choice and judgment stay in the parent.

- **Claude Code:** use the plugin's `game-driver` role on its declared Sonnet model. Give it the
  exact command list, termination condition, and JSON to return.
- **Codex:** there is no packaged `game-driver` role. Either execute the leg in the main driver or
  spawn one native direct child on `gpt-5.6-terra` at `medium` effort, using a fresh bounded
  brief with the complete game-driver instructions: exact
  project and MCP pin, allowed commands, the 600-Step cap, terminal condition, evidence to return,
  no judgment, no editor recovery outside `editor-ops`, and no grandchildren. Use native bounded
  waits of at most 60 seconds and keep the child active until it returns a terminal result; never
  end a child turn merely to wait for a background action.

Check delegated results against `observe.state` and the journal before using them.

## Cleanup checklist (SC-006 — leave no trace)

- `ffauto:session.stop` (interactive attach) or let the bootstrap auto-stop.
- If a visual episode is active, `ffauto:visualepisode.stop|session-cleanup`; if calibration-only
  motion control was armed, `ffauto:visualepisode.control|smooth-linear|off`.
- Delete `.ff-local-automation.json` from the project root (BOTH roots if a clone was used).
- `pointer.clear` if a session ended abnormally mid-drive; exit play mode.
- `git status` must be clean (session dirs + saves live outside the repo; `claude_*` saves in
  the save dir are the sanctioned artifact).
- Un-pause: `UnityEditor.EditorApplication.isPaused = false` so the editor behaves when Ben
  focuses it.
