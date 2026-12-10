# editor-ops: Failed Unity calls, a lost instance, cross-machine contention

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

### A Unity call failed: match the message, take its one next step (w4501)

In w4501's pass over every agent's transcript (2026-11-17 00:00 to 08:00 UTC, measured), about 36 of
some 75 Unity failures were calls made before the bridge was up: just after a start, a compile or a
reload. Agents spent one to three failed calls each before they waited. Do the step on the right
first, not a second identical call:

| The message | What it means | The next step |
|---|---|---|
| `No Unity instances are currently connected` / `No Unity Editor instances found`, right after `unity` start or restart | the editor process is up, the project is still loading | poll `mcp__machine__unity` status until it says `running` (its description: "the MCP bridge follows once the project has loaded"), or wait for `StdioBridgeHost started on port` in the editor log, in one `until` loop; then pin |
| the same, mid-session, after a compile or a test run | a reload's sub-second drop, cached 5 s | the section below: wait 2 s, then re-pin by port |
| `refresh_unity` `timed out after 60s waiting for editor readiness` | a slow compile and reload (10 to 31 s reloads on lothdesktop, measured); the compile still runs | don't call it again: wait for `Domain Reload Profiling` in the editor log or the status to go idle, then `read_console` for `error CS` |
| `unity-bridge.py`: `bridge closed the connection` / `Connection refused` mid-script | the bridge dropped for a reload | `python scripts/unity-bridge.py wait-ready` (one bounded call, w4966), then retry the call once |
| `unity-bridge.py eval`: `bridge closed the connection` after about 30 s with no reload | the editor gave up waiting on a long eval, which **keeps running** in the editor (a second send logs "Suppressed duplicate command"); its return value is lost (measured 2026-11-19, w4801, biscuit: a timing eval of 3 runs and a probe lost their output twice) | keep each eval under about 20 s (one timed run per call, a loop of calls in a script), or have it write its result to a static field or file and read that in a second call; do not resend it while it runs |
| `Command TCS timed out` / `Timeout receiving Unity response` three times running | the main thread is starved or hung (b0e2d247 on biscuit: 52 in a row, then the editor crashed) | stop sending calls; read the editor log; if it is hung, `mcp__machine__unity` restart (force for a frozen one) |
| `No such tool available: mcp__UnityMCP__<tool>`, the server connected | the server is mid-reload or does not offer that tool | wait for the reload; for a console read, grep the editor log for `error CS` meanwhile |
| `UnityMCP (ECONNREFUSED)` at session start on biscuit (Linux) | no MCP-for-Unity stdio server there | go straight to `scripts/unity-bridge.py` |
| `Compilation failed` / `CS0246` from `execute_code` | a short game type name: snippets take no `using` | the game repo's `Documentation/Execute-Code-Snippets.md` (the full names; ~13 such failures in that window) |

### "No Unity Editor instances found" mid-session — transient, re-pin by PORT

Discovery drops a perfectly healthy editor for a fraction of a second around domain reloads and
test-run boundaries, and the failure then sticks for up to 5 s. Measured on Windows /
FinalFactory2, 2026-09-12, mcpforunityserver 10.0.0 + com.coplaydev.unity-mcp v10.0.0.

Recovery, in this order:

1. Wait ~2 s and retry the same call. Every drop window measured was sub-second; the error
   outlives it only because the empty result is cached (`unity_connection.py:487`, 5 s TTL).
2. Still failing → `set_active_instance` with the editor's PORT NUMBER (usually 6400; confirm
   with `Get-NetTCPConnection -State Listen -OwningProcess <unity pid>`). The port form calls
   `discover_all_instances(force_refresh=True)`, which busts that cache. That is why re-pinning
   works — it is NOT bypassing a staleness filter.
3. Expect to repeat step 2 after EVERY domain reload and test run in a long session.

Why: discovery requires `~/.unity-mcp/unity-mcp-status-<sha1(dataPath)[:8]>.json`
(`port_discovery.py:237`) — a port file alone never registers an instance. Three transient
windows make that file or its socket unusable, and in each the resolver hard-fails on the empty
list (`unity_connection.py:544`) BEFORE it looks at your pinned instance, so a pin cannot save
the call:

| Window | Measured | Covered by the 60 s `reloading` grace? |
|---|---|---|
| `Stop()` deletes the status file; the `reloading` heartbeat is written after | 6 ms | No — no file left to grace |
| Listener aborts connections while tearing down, before `reloading` is set | one isolated sample, <500 ms | No — `reloading` still false |
| Listener down during the reload itself | ~8 s | **Yes** — this one works correctly |

**Do NOT chase `PortDiscovery.CONNECT_TIMEOUT`** (`port_discovery.py:32`, 0.3 s). It looks like
the culprit and is not. Across 809 samples spanning a full `FFEditorTests` run and two reloads,
every probe while the listener was up answered in **1–26 ms, p50 2 ms** — the ping is served
inline on the listener's async path (`StdioBridgeHost.cs:584-591`), never queued to the main
thread, so a saturated editor does not slow it. Every failure was a REFUSED or ABORTED
connection, which no timeout value can fix. Nor is there a knob: that timeout, the 60 s grace,
the 5 s cache and the 0.5 s heartbeat cadence are all hardcoded literals — no env var (30
`UNITY_MCP_*` checked), no config file, no EditorPrefs key (63 checked) — and upstream `beta`
10.0.1-beta.3 is byte-identical. A real fix means patching the Unity C# package, which is not
ours to modify.

Two things that look like this bug and are not:

- `Timeout receiving Unity response` / `Command TCS timed out` in Editor.log is main-thread
  starvation. Real commands queue and drain only in `ProcessCommands` on
  `EditorApplication.update` (`StdioBridgeHost.cs:357`), so a busy editor stops servicing them
  while still answering pings. Wait for idle; re-pinning changes nothing.
- A long `execute_code` call itself answers `Timeout receiving Unity response` (seen past about 10 s) but **keeps
  running** in the editor, and the bridge's resend may run it **again** (w4016, 2026-11-12: a timed-out 15-iteration
  chunk advanced its counter by 30). For a loop (a timing run, a sweep), send chunks of a few seconds each, keep the
  state across calls in `AppDomain.CurrentDomain.SetData/GetData` with a done-counter (a doubled chunk then only adds
  iterations), repeat with `execute_code` `replay <index>`, and after a timeout read the counter before the next chunk.
- `editor/state` reporting `blocking_reasons: ["stale_status"]` under load is NORMAL. The
  heartbeat writer sits on that same update tick and went **56.5 s** stale during one EditMode
  suite. Harmless while the port answers — but that is only 3.5 s from the 60 s cliff above, so
  a slower suite can turn a clean reload into a real drop.

At session start, `instance_count: 0` usually means the editor is still BOOTING, not that the
bridge is broken: the host does not start until project load completes, and no status file
exists before that (`Stop()` deletes it on clean quit, so between sessions there is none).
FinalFactory2 measured a 208 s boot — 191 s of it AssetDatabase refresh — after a large merge.
Confirm the process and whether it is listening before starting any recovery.

## Cross-machine runs and implementor legs contend for the same pinned editor

A cross-machine determinism run and an `implementor`/`build-verifier` leg on the same machine
fight over the ONE pinned editor: a leg's `refresh_unity` during a paired play session breaks
the run, and a run's preflight fails on an editor that is mid-compile from a leg's edit.
Sequence them — run first, leg after, or the reverse — never overlap, and put the "wait until
`play_mode.is_playing` is false" rule in every leg brief so a delegated agent doesn't step on a
live run it can't see.

A Windows GUI player started through SSH can run in Session 0 and stall at DX11 window setup even
though its process exists. Before recovery, identify the exact executable, PID, Windows session,
and owned log. Preserve that attempt, stop only the positively identified player, and launch the
task-owned executable in the already logged-in desktop session through a uniquely named scoped
task. Clean up only that task, its automation config, and its player. Never stop Steam, a user's
game, Unity Hub, or another checkout's editor. The full cross-machine evidence gate is in
[project memory](../../project-memory/memories/cross-machine-built-player-gameplay-acceptance.md).

Also relevant when a leg runs from a worktree: `EnterWorktree` branches from `origin/MASTER` in
this repo, which since w1137 (develop retired) is the right base (see
[project memory](../../project-memory/memories/enterworktree-cuts-from-master.md)), and
a worktree has no `Library/`, so compile verification still happens in the MAIN editor after an
ff-merge, not in the worktree.
