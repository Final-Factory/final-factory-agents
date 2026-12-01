---
name: determinism-audit
description: Verify multiplayer determinism work — the paired two-editor localhost audit (ParrelSync clone setup incl. the FMOD symlink gotcha, .ff-local-automation.json, per-heartbeat fingerprint comparison) plus the persistent determinism testcases (feature 009) and the wrapper audit scripts (run_join_catchup_audit.sh, run_construction_audit.sh, compare_determinism_reports.sh). Use when verifying any multiplayer/determinism change, running a paired host+client session, comparing determinism reports, or diagnosing a desync/divergence. Not for an ffu checkout (FFU, the Rust engine), where ffu-determinism replaces it.
---


**Multi-machine orchestration is the default:** read and apply
[Ben's all-machines requirement](../project-memory/memories/feedback-prove-over-live-networked-machines.md).
Assign the available fleet real work, run live built-player acceptance across those machines,
and collect each job's result. Local tests and local subagents do not substitute for remote coverage.
# Verifying multiplayer work (the determinism harness)

> 📇 **Which script for which scenario**: the game repo's
> **`Documentation/Audit-Script-Index.md`** indexes every `run_*_audit.sh` (30+) and the
> `scripts/` audit utilities — one sourced row each. Start there when picking a lane.
> 🪤 **Dated traps and hard-won triage recipes** live in **`gotchas.md`** next to this file —
> read its TOC before diagnosing any divergence, "missing report", flaky gate, or clone
> weirdness. The recipes there are load-bearing, not history.
> 🚫 **Never hunt desyncs in a player launched with only plain `-ffAgentControl`** — that is a
> player session, and its desync reports upload to ffintake on ffbox, so the fork would be triaged
> twice. The harness (`-ffAutomationRole`), the editor, `-ffAgentControlDev true` and honest play
> never upload. See project-memory `feedback-no-desync-hunts-on-plain-agent-control`.

> 📋 **Persistent determinism testcases (feature 009)**: the standing, version-controlled
> regression suite lives under `Assets/Resources/TestRunner/<Subject>/*.playtest` (folders name
> WHAT is tested — Smoke/ConstructionBots/Crafters/Power/Logistics/Mining/Settings — never the run mode).
> One testcase, three run modes: **mode 1** run-once golden (`FinalTestRunner.RunAllTests`),
> **mode 2** two-editor divergence (`./scripts/audit/run_determinism_testcases.sh`), **mode 3** same-editor
> run-twice divergence with snapshot-restore (`DeterminismTestRunner.RunDeterminismGate` — runs
> in the normal play-mode loop, no build/clone). See the "Persistent determinism testcases"
> section of `Documentation/Determinism-Test-Strategy.md` and
> `specs/009-determinism-testcase-harness/contracts/determinism-verdict.md`.

Two complementary layers, plus the cross-machine harness:

1. **EditMode determinism tests** — `Assets/Tests/Multiplayer/` (e.g. `DeterminismStateFingerprintTest`, `HeartbeatCatchUpTest`) and `Assets/Tests/Player/PlayerSimulationPositionReplicationTest.cs`. Run via the MCP bridge (the `editor-ops` skill). The paired audit below still uses filesystem channels (`.ff-local-automation.json`, the report files, the comparison scripts).
2. **Paired localhost audit** — runs a real host+client play session and compares per-heartbeat state:
   - **The clone editor is a second Unity editor and takes a slot** (`editor-ops`, "Unity slots"). Your own editor holds one through `unity start`. Before opening the clone, run `unity-slot acquire --count 1 --label "clone editor" --project ../<this project's folder name>_clone_0`, which waits for a slot. `unity-slot release <id>` once the clone editor is closed. A script that opens both editors itself asks for both at once (`--count 2`).
   - Requires a sibling **ParrelSync clone**. **The clone directory is ALWAYS `<this project's folder name>_clone_0`** (ParrelSync convention), i.e. the sibling dir = base working directory + `_clone_0`. Its `Assets`/`ProjectSettings` symlink the originals, so code is shared — verify with `ls -l ../<this project's folder name>_clone_0/Assets` → must point at `…/<this project's folder name>/Assets`. The clone ALSO needs a manual `FMODProject` symlink, and a wrong-named sibling dir is a DIFFERENT project's clone — both traps in `gotchas.md` §Clone setup.
   - Write `.ff-local-automation.json` to **both** project roots (host = repo root, client = clone) with `Enabled`/`AutoStartInEditor` true, a unique `Label`, asymmetric `PostConnectDelayMs` (host longer so the client writes its report first), and an optional `PostReadyCommand` (e.g. `ffauto:movement.hold|x|z|seconds`, `ffauto:mining.startnearest`). Each open editor's 1s poller auto-starts play mode. Menu items under `Final Factory/Multiplayer/Automation/` do the same.
   - `DeterminismFingerprintSystem` writes a per-heartbeat fingerprint (station-grid, power, player inventories, player simulation position) into reports under `~/Library/Application Support/Never Games/finalfactory/DeterminismAudit/` (macOS; Windows: `~/AppData/LocalLow/Never Games/finalfactory/DeterminismAudit/`).
   - Compare the host/client reports with `scripts/audit/compare_determinism_reports.sh <host.log> <client.log>` → prints the first diverging heartbeat or "NO DIVERGENCE". **Never accept a verdict from a partial window** — see `gotchas.md` §Full-window rule before believing ANY diagnosis.
   - `run_join_catchup_audit.sh` wraps the whole flow (recompile both editors, drive a moving-player paired session, assert per-heartbeat `playerSimPos` alignment) as a one-command regression test for the join-time heartbeat catch-up. It recompiles each editor by invoking that root's `run-tests.sh fast` (which waits via `wait_for_test_results.sh`) over the `run-tests-fast.trigger` / `test-results.txt` file-watch channel (`Assets/Editor/TestRunnerTrigger.cs`) — the one place that fallback mechanism is still required. Note: back-to-back paired runs can contaminate each other (stale play sessions) — restart both editors for a clean run.
   - `run_construction_audit.sh` is the construction-lane sibling (feature 005): by default a post-join `construction.place` task-symmetry check; `MODE=build` provisions bot+items through the deterministic queue and asserts the full place→build→finalize loop cross-peer (completion witness on cbots/grids); `MODE=build PROVISION=preconnect` provisions PRE-join so the spawned fleet bot rides the join save (the 005 R3.5 lanes). Dwell sizing (wall-clock vs shared heartbeats) and the phase-1 timeout trap: `gotchas.md` §Wrapper-script traps.
3. **Cross-machine audit (feature 021)** — `run_cross_machine_audit.sh` runs a host on THIS machine
   and a client on ANOTHER LAN machine (over SSH) and compares per-heartbeat fingerprints. This is
   the ONLY way to catch desyncs that only appear across genuinely different hardware (different CPU
   core counts / Job-System scheduling) — a single box can't. One command, no MCP:
   `SCENARIO=movement|construction|save [SAVE=Wittlebase] [LINES=12 BOTS=8 DURATION_S=60] [MIN_HB=0] [CLIENT_HOST=m3] ./scripts/audit/run_cross_machine_audit.sh` (`m3` is the M3's Tailscale MagicDNS name; its LAN address 10.0.0.110 answers only on the home LAN, w2259)
   (exit 0 = NO DIVERGENCE). It pre-flights (SSH, same-sim-commit, free port, no stale state), writes
   both `.ff-local-automation.json` configs, waits for both reports, `scp`s the client's, compares
   with `compare_determinism_reports.sh`, and always cleans up (configs + play-mode `.mat` nulling on
   both machines while preserving material changes that were already dirty). `SCENARIO=save`
   compares from the first shared heartbeat by default; use `MIN_HB` only when an investigation
   explicitly needs a later lower bound (`run_cross_machine_audit.sh` `build_scenario/save` and
   `cleanup()`). Uses direct-IP UnityTransport — **no Steam needed** (the game runs Steam-logged-out
   gracefully). Prereqs: both editors OPEN + idle in Edit mode, same sim commit, client SSH-reachable
   with the repo at `~/nevergames/FinalFactory`. Proven runs + known limits: `gotchas.md`
   §Cross-machine. **The script drives the client over ssh, so a worker cannot run it** (w7344: workers'
   ssh is refused). For a check that needs two machines at once use `mcp__machine__request_pair` (host +
   client) and move the client's report with `publish_attachment` + `fetch_attachment`; otherwise hand the
   run up to your orchestrator for the ops worker.

## Built-player acceptance for multiplayer gameplay fixes

**A client leg of a pair run reads `gotchas.md` §linux-client-leg before its first launch** (w2491, 2026-10-28): a
client with `-ffAutomationAutoQuit true` and no `-ffAutomationPostConnectDelayMs` quits 1.5 s after it joins, and its
reconnect loop rejoins the host's restarted run during that run's setup; both cost w2491 two host runs, and both were
already written there (w2326, w2432).

**A fork that only a peer that just loaded a save makes needs a fixed host and a broken-build client for its RED run** (w3278, 2026-11-06): a broken host that loads the save makes the same move as its joiners, so they agree. The recipe, and how to read a built player's belts from outside: `gotchas.md` §load-asymmetry-red.

**A pair run of a pull request reads the PR's head before it builds, and again when its run ends** (w2697, 2026-10-31). w2697's brief named eef79f3285 for PR #2917; while the host's first run went, the head moved to 764a9b753d, which added b1b9d0b3f4, a change to `CometMoverSystem.cs` (simulation). A run at the brief's commit cannot cover that, so a second pair was built and run at the new head (both passed, 221/221 and 222/222 compared). Before the build, `git fetch origin <branch>` and compare its head with the brief's sha; after the run, fetch again, and when `git diff --stat <built> <head>` names simulation files, run again at the new head and tell the other legs its full sha with `message_pair`. The report names both commits and which one the verdict covers. A head that moved only by a merge of `origin/master` runs again only when `scripts/nightly/pair_rerun_check.py --passed <built> --head <head>` says yes, and then as one leg ([w4737](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-after-a-master-merge-repeats-only-when-the-merge-touches-the-prs-ops-and-as-one-leg-w4737-2026-11-19)).

**A join pair judged on desync reports and session end runs both players with the audit off** (w3635, 2026-11-08): `-ffAutomationDeterminismAudit false -ffAutomationWriteReport false`. Desync reports (`DesyncReportCollector`) do not depend on the audit flag; the per-heartbeat audit is only for a run that compares the two reports. Measured on the BaseSurviving save (m5 macOS host, BEAST Windows client, commit 8a49957): with the audit on, the host wrote an 845 MB report, the client 110 MB in 22 s, stayed 5.5-9.2 s behind (FlowControl CatchingUp) and was kicked `FlowControl:TooSlow` at hb 259; with it off the same pair ran clean (client 6439 heartbeats in 400 s at 16.10 UPS, `clean-after-window`). A brief that asks for "a dwell of at least N seconds" needs `-ffAutomationPostConnectDelayMs` (wall clock; `dwell-complete` still reports `heartbeatsApplied`): `-ffAutomationPostConnectDelayHeartbeats N` ends the dwell at N applied heartbeats, N/16 s at 16 UPS.

**Before a client leg builds or joins, prove its machine reaches the host** (w2259, 2026-10-26): from the client's
machine run `python scripts/nightly/reach.py @<host machine>` (a machine in the game repo's
`scripts/nightly/lab_hosts.json`, e.g. `@m3`), or `reach.py <address> <address>` with the addresses the host leg posted.
It pings each address, Tailscale first, prints `tailscale ping` for a tailnet address and ends `PICKED <ip>` (exit 0:
join that IP) or `UNREACHABLE: ... tried ...` (exit 1: tell the other legs at once, never sit through the join's 150 s
timeout). ffnightly runs the same pick before every remote join (`"hostAddress": "@m3"` in the lab config). In w2252
LothDesktop lost every ping to the m3's LAN address 10.0.0.110 and its first join timed out after 150 s; the m3's
Tailscale address 100.104.235.48 answered and worked
([lesson](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-client-leg-reaches-the-host-from-its-own-machine-first-w2259-2026-10-26)).

**A two-peer built-player run cannot happen on a Mac** (w1306, 2026-10-14): `scripts/nightly/player_slots.py` refuses
to start a Mac multiplayer client (the w665 Metal GPU page fault hung or panicked the m3 seven times), so
`ffnightly.py run` on a Mac ends `env` before the client joins. A request whose brief asks for a two-peer check and
lands in a Mac sandbox needs a Windows pair (`lab.win.json`) or Linux pair (biscuit, `lab.linux.json`,
`ffnightly_linux.py`) from the start: write the scenario, push the branch and ask the orchestrator for that run in your
first report, instead of building a Mac player for it (w1306 lost a build and an hour learning this). A two-editor
audit on the Mac risks the same hang on a machine other workers share.

The editor and scripted layers above are necessary checks, but they do not replace a live gameplay
run for a multiplayer gameplay fix. Run matching current built players on two physical machines,
on whatever OS is free; a cross-OS pair (a Mac host) only when the change can differ by platform
([when](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-determinism-pair-is-any-two-free-machines-a-cross-os-pair-only-when-the-change-can-differ-by-platform-w1692-2026-10-21)), and replay the reported
sequence through real input on both peers. A direct child or another explicitly coordinated agent
drives the second peer. The playtest skill owns input and visual evidence; this skill owns the
fingerprint verdict.

**A PR's scripted MP check runs on one computer** (w4596, 2026-11-17): an `ffnightly.py run` of its `MP-*` scenarios on
the default lab starts host and client side by side and compares them there; hold the host at 20 fps
(`--slow-host 20`, which adds the host's `-ffFeelProbe -ffFeelFps 20 -ffFeelVsync 0`).
A requester on Windows or Linux runs them in its own sandbox after its build and `--dry`, a Mac requester files
`request_pair` `legs: 1`, and two computers at once are only for a cross-OS pair, Steam, a timed pair, the network or
join path itself, or a desync seen only across machines. The two-machine replay above is for a multiplayer gameplay fix
driven by real input, not a PR's scripted check
([lesson](../evidence-gate/lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-prs-scripted-mp-check-runs-on-one-computer-the-requesters-own-when-it-can-w4596-2026-11-17)).

**A BEAST peer runs from an ffsb sandbox** (Ben 2026-09-23): create one with `mcp__ffsb__create_sandbox`, build
the Windows player in it, and launch it through a player slot, never from its `Builds/<leg>/` folder:
`python scripts/nightly/player_slots.py launch <build folder or exe> -- <args>` (`--detach` returns at once), or
`"${FF_LAUNCH[@]}"` in bash after sourcing `scripts/nightly/player_launch.sh`. Built players run only from
`<slot root>/slotK/player/`, the paths Windows Firewall allows once per machine (w513); FF Factory's guard refuses a
direct launch from anywhere else, and every launch while another worker's timed run holds that machine's bench
lock (w1750; the game repo's `Documentation/Bench-Lock.md`). On a busy machine do not rely on the gate plus `--bench-wait <s>` / `FF_BENCH_WAIT_S`: it
holds no place in line, so each newly queued exclusive ticket goes ahead of it (w3372, measured: LothDesktop's client waited 840 s and was refused; biscuit's
host was refused the same way). Wrap each leg's player launch in a queued shared ticket instead, which takes a first-in-first-out place and, once granted,
holds the machine for the whole run (`--max-min` bounds the turn; a shared one is capped at 60 min, `MAX_HOLD_MIN`):

```sh
python3 scripts/bench/bench_queue.py run --mode shared --what "<leg>" --max-min 45 -- <launch>
```

Order the legs: the client reports "TICKET GRANTED", the host launches and sends "HOST WAITING", then the client launches (w3372 run 3b compared 9,803
heartbeats with no evictions). **Start that `run` as a managed background job** (the Bash tool's `run_in_background`), never with a trailing `&` inside a
foreground call: when the starter shell exits the queue stops the command (exit 79, `EXIT_JOB_STOPPED`; Bench-Lock.md, w1964). In w3372 the host died a
minute after host-ready and the client's join then failed at the transport level. More in `gotchas.md` (the "Better: hold a queued shared ticket" entry). On a worker-root install (LothDesktop since w576) each sandbox slotK has its own two player folders, `players/slotK-0` and `slotK-1`: `launch` picks them from the sandbox it runs in, and `--peer 1` puts a same-build client in `slotK-1` (project-memory `feedback-built-players-run-from-the-slot-pool`). A cross-build pair (host on one build, client on another) gets one
folder each with no flag. Recipe in project-memory `feedback-beast-work-goes-through-a-sandbox`.

Compare the complete shared heartbeat window across every fingerprint field (currently 25). Do not discard the
first failing heartbeats or raise a window bound to hide them. Typed JSON audit records require the
typed comparator. If `compare_determinism_reports.sh` says it found no fingerprints for a typed
report, that is unsupported input, not `NO DIVERGENCE`. Preserve both raw reports and record the
source/tree, build manifests and hashes, OS/transport/roles, scenario and actions, shared window and
duration, lifecycle/desync/crash outcome, visual verdict, artifact paths, and gaps. Direct IP does
not prove the Steam lobby, relay or invite path, even if Steam initialized in the players. A pair run
that proves that path passes `request_pair` `steam: "<why>"`: its legs go only on computers signed in to Steam, one
account each, each screen unlocked (w2459); a direct-IP pair needs none, and one that clicks menus passes `menus`. The
durable checklist is in
[project memory](../project-memory/memories/cross-machine-built-player-gameplay-acceptance.md).

**Replaying a desync report's served save** (w1014, 2026-10-11). The host's report zip carries
`*_served-<time>-e<N>.zip`, the world the host served when epoch N began. Copy it into the saves
folder as `ffa-<session>-<name>.zip`. Load it with `run_build_multiplayer_audit.sh --skip-build
--host-extra "-ffAutomationSave ffa-<session>-<name> -ffAutomationFlatMap false"` and
`FF_CLIENT_LAUNCH_DELAY_SECONDS=90`, so the host settles before the client asks to join. Otherwise the
host approves the join after the client has timed out (w257).

On a big world the driver cannot reach the fork. It always passes `-ffAutomationDeterminismAudit true`,
and the first value of a flag wins. With 31,605 entities, two headless players on BEAST managed 5 to 9
heartbeats in 5 minutes, against a fork at heartbeat 864.

So launch the pair yourself through the slot pool with `-ffAutomationDeterminismAudit false
-ffAutomationWriteReport false`, the same `-ffAutomationRole`/`Host`/`Port`/`Save` flags, and the client
started 90 s later. That pair ran at 16 UPS with a 12 ms round trip. The game's runtime desync detector
then judges the run: grep both players' logs and the desync-reports folder for a verdict.

The same holds for a scripted big-save MP check under ffnightly (w7431, LifeSave 0.50.0.105). The audit's legacy detail
dumps froze the main thread for 41-72 s each, longer than the runner's HTTP timeouts and the join window, and no flag
turns them off. Run the scenario with the audit off and `-ffRecordSaveFingerprints`, as `MP-W4481-old-save-join` does,
and gate it on `desync.stats` (compared > 0, diverged 0), no `[DesyncDetector] Multiplayer desync detected` and no
`noVerdict` ([memory](../project-memory/memories/big-save-mp-checks-and-mid-session-reload-w7431.md)).

**Before any paired run after a code change**: the clone does NOT auto-recompile — force it
through the MCP bridge and confirm a clean compile on BOTH editors first (`gotchas.md` §Clone
stale assembly). **Long audits**: launch detached and monitor the log file, not the job
(`gotchas.md` §Wrapper-script traps).

## Before you launch a pair leg (checklist)

- [ ] The player comes from the machine's shared player cache: `bash scripts/nightly/build_player.sh <your sandbox's full path, e.g. /v/ffw/sandboxes/slotN> <full 40-hex sha> <mac|win|linux>` with NO cache root (w4549). A bare sandbox name (`slot4`) exits 64 (`build_player.sh:101`), and the refusal goes to stderr, which a `unity-slot run --detach` job log does not show: the job just ends 64 with no reason (w4816 lost two builds to it). A commit some leg, rerun or worker already built on the machine prints `cached: <entry> (built ...; build skipped)` and is reused in seconds; a second leg of the same commit waits on the first's build instead of building again. Launch the entry with `player_slots.py launch <entry>`. Never delete a shared entry (the cache evicts itself, 24 GB / 8 entries) and never build into your `$TMPDIR` for a pair. A flag, argument, environment variable or scenario change needs no new player; a diagnostic code patch does: commit it (a local branch is enough) so its build is cached by that sha too. Linux (biscuit) is `linux` here, under the memory guard (w4550, `scripts/linux_build_memory.sh`), no longer `run_build_multiplayer_audit.sh --build-only`.
- [ ] A pair lab (`lab.pair-*.json`) takes its own `lab-<port>.lock`, not the machine's `lab.lock`, so a night or battery on the machine's own port no longer makes it exit 75 (w4549; w4529's first leg did). Two runs of the same lab port still queue: pass `--lock-wait-min` rather than retrying.
- [ ] Each leg's player runs under `bench_queue.py run --mode shared ... -- <launch>`, started as a managed background job, not `&` in a foreground call (w3372).
- [ ] The order is client "TICKET GRANTED", host launch and "HOST WAITING", client launch; a leg that was refused or evicted once moves to this route, not to a longer `--bench-wait`.
- [ ] A host launched by hand (player_slots.py, not ffnightly) leaves `-ffAutomationTargetClients` out or passes 2: it counts the host itself, so `1` starts the host's dwell at host-ready, before any client joins ([gotchas.md](gotchas.md#hand-launched-host); w3521 hit it again on 2026-11-08 and relaunched).
- [ ] A script that drives the host (prejoin, a blueprint, observe) runs only after `status host-ready` is in the host's `-logFile`: the agent channel answers before the world exists ([gotchas.md](gotchas.md#agent-channel-before-world), w3853).
- [ ] A client's load-time check line is compared with the host's served join snapshot, not the host's post-load line ([gotchas.md](gotchas.md#served-snapshot-check), w3521).
- [ ] A host leg posts HOST WAITING with the port its player actually bound, read with `lsof -nP -iUDP | grep <player pid>`, never the lab file's `port`: `ffnightly.py` listens on lab `port` + `LANE_PORT_STRIDE`*lane + attempt (`scripts/nightly/ffnightly.py:573`), so try1 of a lab with port 7951 binds 7952 (w4019, 2026-11-12, measured).
- [ ] A host that reloads mid-session (`ffauto:ui.loadgame`) keeps a client connected while it loads, so the load takes HostWorldSwitch and keeps its port. With no client, the host restarts on the first free port from 7777 and a later late joiner times out ([memory](../project-memory/memories/big-save-mp-checks-and-mid-session-reload-w7431.md), w7431).
- [ ] Watch a multi-GB `Host.log` with `tail -c`, never a whole-file grep (w3372, measured on biscuit: grepping a 2.6 GB `Host.log` every 5 s for status lines was too slow). Read the last few MB and grep with `-a`: `tail -c 3000000 "$LOG" | grep -a -o "status [a-z-]*: .\{0,150\}" | tail -4`, or `tail -c 200000 "$LOG" | grep -a -o "\[Heartbeat ..."` for the heartbeat.
