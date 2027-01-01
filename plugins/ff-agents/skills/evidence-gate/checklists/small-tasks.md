# Small-task (`small:`) and Sonnet-class routing (FF1 and FFU)

Which FF1 and FFU tasks are `small:` (Sonnet-class) and which stay on Opus (w100334, w11825).

## How `small:` routing works

- Pass `model_reason: "small: <concrete reason>"` and **omit `model`** (w11692, w100120). The start uses the person's **Small tasks** list (Sonnet on Auto).
- The request keeps the mark (w11877): `timed_place` sets it; `small` on `request_work`, `update_work` or `decide_work` sets or clears it for the next start. If your tools lack `small`, pass the reason at every start, replacements too (w100528). A model a person names wins.
- Never override a person's Settings or model lists.

## Hard Opus guardrails (NEVER tag `small:`)

Opus if it touches ANY of:

1. **Simulation & determinism:** FF1 `Assets/Scripts/FFSystems/`, `FFComponents/`, `FFCore/`, `Heartbeats/`, `[BurstCompile]` jobs, RNG, tick/iteration order, or anything in `Documentation/Crown-Jewel-Surfaces.md`; FFU `ffu-sim` / `ffu-core` simulation, `no-floats` determinism, station merges/flight/physics, enemy/fleet AI.
2. **Netcode & multiplayer:** FF1 `FFNetcode/`, `NetworkOperations/`, `*ReplicationOps.cs`, join/reconnect/snapshot/recovery, desyncs; FFU multiplayer sync, shards, ride-world, client/server protocol.
3. **Save state & imports:** FF1 `[Save]` layouts, `ISerializableSystem` payloads, save migration; FFU save/load, snapshot state, FF1 save import.
4. **Crashes, hangs, perf & GPU drivers:** crash/hang/stall/OOM/stack-overflow diagnosis, Vulkan/DX12/Metal driver bugs, VRAM/frame-time profiling and optimization. But a timed leg that only builds named commits and runs a fixed script is `small:`, whatever code it times (w11877).
5. **Ambiguous design, architecture, or multi-system work:** open-ended investigations, multi-crate feature ports, refactors across >3 files, or briefs without concrete done-criteria.

## Checkable `small:` (Sonnet-class) criteria

`small:` when **no** guardrail applies AND the task fits one of:

1. **Docs, skills, memory & player copy:** `CLAUDE.md`, `Documentation/`, `docs/`, `final-factory-agents` skills/memories/lessons, typos, localization/tooltip text fixes, changelog/notes.
2. **Scripts, CI & lab tooling:** single-cause fixes or additions in shell/Python scripts (`scripts/`, `build_player.sh`, `test_player_slots`, bench queue, nightly lab scripts), CI workflows, `ffu-lint` / flaky CI tool tests (excluding OOM/GPU/driver failures).
3. **Contained tests & regression guards:** adding or fixing unit/EditMode/guard tests of existing behavior, updating outdated nightly scenarios after a settled rule change, daily test speed-ups on isolated tests (excluding desync/netcode/save/determinism suites).
4. **Verification, captures & timed runs:** visual checks at named resolutions, play checks of already-merged PRs, FF1/FFU reference stills and recordings, timed A/B legs with a fixed script/command, nightly e2e runs and nightly merge reviews.
5. **Single-cause UI / input / audio / visual polish (1–3 named files):** tooltip values/wrapping, missing sound on window open/close, icon/glow/color/arrow tweaks, button click/hotkey/focus/z-order fixes, frame-rate-cap/UI-setting wiring — with a known surface and explicit done-criteria in the brief.

## Writing `hand_up_requests` follow-ups so `small:` works

- **Keep small legs separate.** File a doc update, capture, timed leg or UI polish fix as its own brief, never inside a simulation/netcode follow-up.
- **Name the surface and done-criteria.** State the 1–3 files (or exact script/command), confirm off-simulation/netcode/save, and give the concrete check that proves done.

## Escalation rule

If the cause touches a guardrail, or the fix fails to compile/verify after two rounds, **stop and report the blocker** so the orchestrator can escalate to Opus.
