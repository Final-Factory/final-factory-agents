---
name: Big-save MP checks, a mid-session reload, and scratch scenarios (w7431)
description: The determinism audit's legacy path freezes the main thread for 41-72 s on a big save, which breaks joins, so a big-save MP check uses the runtime desync detector. ffauto:ui.loadgame with no client connected restarts the host on the first free port, so a mid-session reload needs a connected client to take HostWorldSwitch. A scenario that is not in the tree runs through ffnightly --scenarios-from a dangling commit.
---

w7431 (2026-12-01, lothdesktop/slot4, a pair run for w7419) needed a host that loads LifeSave 0.50.0.105, loads it again
mid-session, and takes a late-joining client, with 600+ heartbeats compared. Three traps cost runs. Line numbers were
checked on game-repo master b8d8143 (2026-12-01). The C# files had not changed since w7431's db3c6dad.

## 1. A big-save MP check uses the runtime desync detector, not `-ffAutomationDeterminismAudit`

The audit's legacy path (`NetworkDeterminismAudit.CapturePolicy == null`,
`Assets/Scripts/FFSystems/Multiplayer/DeterminismFingerprintSystem.cs:194`, `:944`) writes per-entity detail dumps on a
fixed cadence. On LifeSave each dump froze the main thread for **41-72 s** (measured by the HangWatchdog lines in w7431):

- `CampOccupancyDetail` on heartbeats <= 8 after each load and on every `heartbeat % 40 == 7` (`:826-832`);
- `CensusDetail` on heartbeat <= 1, every `heartbeat % 60 == 0` and whenever the census hash changes (`:894-900`).

A freeze that long is longer than the nightly runner's HTTP timeouts. Those are lab.py's request default of 60 s
(`scripts/nightly/lab.py:885`), its `heartbeat()` of 15 s (`:951`) and a scenario's `wait_playing` of 180 s
(`scripts/nightly/ffnightly.py:1575`). It is also longer than the transport's connect window. In w7431's run 7 a join
failed with `Join attempt ended before the rpc manager spawned (transport failure)`
(`Assets/Scripts/FFNetcode/GameManagement/NetworkedGameManager.cs:1673`). No launch argument turns the dumps off: the
bootstrap reads only `-ffAutomationDeterminismAudit` on or off
(`Assets/Scripts/Behaviours/Multiplayer/LocalMultiplayerAutomationBootstrap.cs:2604-2648`).

**Do this instead.** Do what `scripts/nightly/scenarios/MP-W4481-old-save-join.json` does: leave the audit off and let the
runtime desync detector judge the run. It samples on every `hb % 8 == 0`
(`Assets/Scripts/FFCore/Network/RuntimeDesyncDetection.cs:177`, `SampleIntervalHeartbeats = 8`) and compares 25 surfaces
(`Assets/Scripts/FFSystems/Multiplayer/DeterminismStateFingerprint.cs:407-413`, `WireSurfaceNames`). Launch with
`-ffRecordSaveFingerprints`, then check three things: `desync.stats` shows compared > 0 and diverged 0; the log has no
`[DesyncDetector] Multiplayer desync detected` line (a `logAbsent` step); and the run has no `noVerdict`. w7431 passed
this way: 313 samples, nothing diverged.

## 2. A mid-session reload with no client connected moves the host off its port

`ffauto:ui.loadgame` with no client connected runs a single-player load. That load restarts the host through
`NetworkedGameManager.Instance.StartHostInLocalOnlyModeAsync()` with no port
(`Assets/Scripts/Behaviours/TitleScreenManager.cs:574-583`). With no port given, the new host binds the first free port
from 7777 (`NetworkedGameManager.cs:1489-1518`), not the automation port. A late joiner that dials the automation port
then fails with join-timeout.

**Do this instead.** Keep a client connected when you reload. The load then takes HostWorldSwitch ("Load for everyone"):
the session is kept when the host is listening and has remote peers
(`Assets/Scripts/Serialization/HostWorldSwitch.cs:69-71`, `KeepsSession`). `ui.loadgame` confirms that dialog by itself
(`Assets/Scripts/Behaviours/Multiplayer/NightlyHarnessCommands.cs:800-813`). Late-join a fresh client after the reload.

## 3. A scratch scenario that is not in the tree: `ffnightly --scenarios-from <dangling commit>`

`ffnightly.py run --scenarios-from <commit>` reads the scenarios from that commit. To try a scenario without committing
it, build a commit that no branch points at, using a temporary index:

```sh
export GIT_INDEX_FILE="$TMPDIR/scratch.index"
git read-tree origin/master
blob=$(git hash-object -w "$TMPDIR/MP-scratch.json")
git update-index --add --cacheinfo 100644,"$blob",scripts/nightly/scenarios/MP-scratch.json
tree=$(git write-tree)
commit=$(git commit-tree "$tree" -p origin/master -m "scratch scenario")
unset GIT_INDEX_FILE
python scripts/nightly/ffnightly.py run --scenarios-from "$commit" ...
```

Your branch, your index and the remote stay as they were. Nothing is committed to a branch or pushed.
