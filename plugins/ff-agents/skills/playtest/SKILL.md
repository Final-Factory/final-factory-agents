---
name: playtest
description: "Use when asked to playtest or watch the game, pursue a gameplay goal, verify a feature by playing, judge motion or pacing, or hunt gameplay bugs in Final Factory (the 020 harness): boot or attach a session, drive with ffauto commands, observe by state snapshots, screenshots and visual episodes, wait on predicates, judge outcomes, write reproducible bug reports. Not in an ffu checkout: use ffu-playtest."
---


**Use whatever machines finish the task fastest at the same quality** (lothsahn for Ben,
2026-12-22: "Your optimization should be about making things go fast, not idling machines"). Avoid only
duplicate or contending jobs; a multiplayer fix is still proven on networked machines ([the rule](../project-memory/memories/feedback-prove-over-live-networked-machines.md)).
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

## Reference files (read when triggered)

- [references/built-player-and-mp.md](references/built-player-and-mp.md): **Read when attaching to a built player (`--attach`), running two-player MP playtests, running `ffplaytest` on FFBox, or capturing temporal visual episodes**.
