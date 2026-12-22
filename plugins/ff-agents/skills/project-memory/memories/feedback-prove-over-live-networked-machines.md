---
name: feedback-prove-over-live-networked-machines
description: "Ben (2026-09-11): always test in live networked multiplayer games between machines on his network — a determinism/multiplayer fix is proven by a cross-machine networked leg on whatever machines are free (a cross-OS pair only when the change can differ by platform, w1692), never by an editor pair on one box."
---

# Prove multiplayer work over live networked machines (Ben, 2026-09-11; read by lothsahn 2026-12-22)

**What Ben said:** "Remember you need to always be testing in live networked multiplayer games
over machines on my network."

**Which machines (lothsahn, 2026-10-21, w1692):** "Not windows by default, any OS.  Being particular about a machine
or OS limits the fleet we can use." A determinism pair is two players on whatever machines are free; a cross-OS pair
only when the change can differ by platform (evidence-gate `verify-simulation-at-a-slow-hosts-frame-rate.md`, "A determinism pair is any two free
machines").

## Use whatever machines make a task finish fastest at the same quality (2026-12-22)

Ben (2026-09-20): “make sure youre testing using all machines on the network, do real tests. make use of the other machines to do parallel tasks too if necessary. you are supposed to be orchestating work using all machines.”

What he meant, lothsahn answering for Ben (2026-12-21, w8978): “what Ben meant was he wanted the dispatcher to more evenly spread work across computers instead of going in priority order.  He didn't intend that tasks spread themselves across computers unnecessarily.  Tasks should use as many machines as they need, but prefer using less machines if it will save system resources.  We are constrained on build and test resources, especially with FFU, so I'm asking you to please efficiently use resources.”

Then (2026-12-22): “Don't necessarily take my words literally.  Adjust how jobs are arranged and dispatched to efficiently use system resources.” and “For optimizing system resources, your primary optimization is to make sure that development speed and testing goes as fast as possible while maintaining quality.  All the machines in your pool are dedicated to you, so there's no value in keeping CPU or ram idle (unless it helps dev go faster somehow).  Your optimization should be about making things go fast, not idling machines, FYI”

- A task uses whatever machines make it finish fastest at the same quality: parallel builds,
  test legs or remote workers when they shorten the run. Leaving a machine idle saves nothing.
- Avoid only work that slows other work down: the same test run twice, or two jobs contending
  for one machine's build, editor or bench. Where jobs are placed is the dispatcher's job.
- A task takes the machines its proof needs: a multiplayer or determinism fix is still proven
  in live built players on networked machines (two, unless the scenario needs more), with
  matching source revisions and verified build artifacts. Editor probes and unit tests are
  intermediate evidence; they do not replace this run. Host choice follows the scenario.
  Local children all run on the driver's host; naming one “M3” does not make it remote.
- Keep a per-machine ownership/status record. One writer/editor/build owner per checkout; use
  isolated checkouts for concurrent edits. Never sync into a checkout with an active editor job.
  Bound remote workers, preserve other work, and collect real exit codes and artifacts.
- The orchestrator owns every dispatched job through completion, failure or a concrete blocker,
  and reports the actual machine coverage with the result. No “tests passed” claim based only
  on launch receipts, command acceptance, an idle world, or one peer's report.
- Store the authoritative evidence bundle, build receipts, replay saves and next-run scripts in
  a persistent project-owned directory. Temporary folders are scratch space only: a restart can
  remove them. Before deleting a peer's only copy, independently verify its size and streaming
  SHA-256 against the retained persistent copy. Record the destination and any missing evidence.
- Budget diagnostics against the smallest available machine. Account for the in-memory capture,
  editor/player memory, OS swap, terminal output, partial reports and final reports together.
  First measure a short capture with the selected surfaces; use the smallest useful heartbeat
  window and byte limits. A large per-surface limit is permission to consume that capacity,
  not proof that a peer can afford it. On exhaustion, preserve the failure, stop the owned run,
  archive completed project artifacts with hash verification and retry a smaller capture.
- Before each platform build, measure that machine's current free space and budget the expected
  output, staging copies, and incremental-build headroom. Fail early when the measured capacity
  cannot cover that specific build; do not substitute a universal free-space threshold.
  To recover capacity, inventory only completed project-owned outputs selected for removal.
  Archive them to a different machine when remote scratch is scarce, then verify every file's
  relative path, size, and streaming SHA-256 against the archive and retain the receipt. Recheck
  that no process uses the exact roots, delete only those literal roots, remeasure free space, and
  retry into a fresh output directory. Preserve failed build reports. T65 archived 1,639 files
  from four closed BEAST build roots and restored about 8.4 GiB; its 8 GiB retry guard was specific
  to that retry, not a standing rule.
- Apply this automatically. An explicit task or constraint from Ben or lothsahn can override
  it; explain any remaining gap.

## Coordinator sequencing and worker artifacts

- Finish the host's entire pre-connect chain before launching any client. `host-ready` is
  emitted before that chain, and `pre-connect-command-complete` also appears after each
  individual segment. Require the completed **full chain**, followed by
  `waiting-host-peers-connected`, before joining. Feature074 t34 connected during the final
  five-second wait; `enemy.activateeconomy` correctly rejected the now-postjoin mutation and
  invalidated the setup. Source: `LocalMultiplayerAutomationBootstrap.RunHostAsync` and
  `ExecuteChainedCommandsAsync`; `LocalMultiplayerAutomationCommandRunner.EnsureHostBeforeClientsJoin`.
- A remote worker's artifact and the CLI final-response output must have different paths.
  For example, ask it to write `recipe.md` and use `codex exec -o result.txt`. In feature074's
  t33 M3 job, using `final.txt` for both overwrote the completed recipe with the final
  acknowledgment. Retrieve and inspect the actual artifacts, not just the worker's final text.

Read [fleet operations](../../editor-ops/references/codex-fleet.md) for routes, remote workers,
capacity and editor ownership. These obligations apply to both Claude Code and Codex; use each
runtime's own worker mechanisms.

**Why:** an editor pair on one machine shares the platform, the codegen, the frame cadence and
the file system, so it cannot see the cross-platform and cross-machine classes that players hit
(float ULP noise between x64 and arm64, join/rejoin over a real transport, a built player's
Burst/IL2CPP code paths). The same day's B3 fix (`EntityGridPersistenceSystem`) was first
"proven" as an M5 editor pair (rejoin11) and had to be re-proven cross-machine before it counted.

**How to apply:**
- Put the cross-machine leg in the plan BEFORE claiming "proven"; unit tests, EditMode suites and
  editor-pair legs are supporting evidence only (see
  [[cross-machine-built-player-gameplay-acceptance]] for the full gate).
- Host on BEAST with a built player: stage the build with the tar.gz + `make_manifest.py`
  recipe (move the tar.gz with `publish_attachment` + `fetch_attachment`; a worker's scp is refused since w7344) and launch through `run_saved_cross_platform_peer.py` (the `_outlive` variant adds
  `--outlive-pair-break` → `-ffAutomationOutlivePairBreak true` for park + reclaim rejoin legs);
  the peer is a built Mac player (M5/M3) or, when no Mac rebuild is needed, the M5 editor with a
  `.ff-local-automation.json` pointing at the remote `Host`/`Port` (Tailscale `100.86.157.116:7827`
  worked; the LAN `10.0.0.x` addresses also do). See
  [[cross-platform-leg-staging-and-the-movers-position-residual]] for the exact commands.
- A rejoin over the network: client `PostReadyCommand` with
  `ffauto:net.rejoin|<host>|<port>|50|realmap`; the host must outlive the pair break.
- Proof rejoin12-44a7f32ff (BEAST built host / M5 editor client): `GridRestore` derived
  229,109→restored 230,625 and 229,110→230,626 after the rejoin, `mapEntries` identical on both
  peers for 1000+ hb, only `movers` differed (the known cross-platform position-flip residual).
- Report what the leg could NOT prove (a direct-IP run says nothing about the Steam lobby/relay
  path; an editor client says nothing about the built Mac player).
