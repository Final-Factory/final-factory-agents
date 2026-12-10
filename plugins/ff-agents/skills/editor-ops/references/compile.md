# editor-ops: Compile verification

Moved whole from editor-ops SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Compile verification — a PASSED result does NOT prove your code compiled

The editor will NOT recompile while it is in **play mode** (compilation blocks during play),
and if compilation **fails** it keeps the **last good assembly**. In either case the test run
executes against **stale code** and still reports `PASSED`. So after EVERY code change you
MUST positively confirm the change actually recompiled and is live — do not trust `PASSED`
alone. **Verify through the MCP bridge, not by watching files**:

1. **Ensure the editor is idle in Edit mode first** (no active/auto-started play session —
   e.g. a determinism-audit run). Recompile triggered during play is silently ignored. Check
   the `mcpforunity://editor/state` resource: `play_mode.is_playing` false, `activity.phase`
   idle.
2. **Trigger and await the compile**: call `refresh_unity` with `compile: "request"` (its
   `wait_for_ready`, on by default, returns once the editor is ready for tools), then read
   `editor/state` once: `compilation.is_compiling` false and `last_domain_reload_after_unix_ms`
   NEWER than your edit. Poll it again only if not; a poll loop of short calls is what costs
   (w1478: 7.7% of worker calls were waits back in under 30 s). (A "Connection closed" error from `refresh_unity` usually IS the domain reload —
   poll state, don't retry blindly.)
3. **The compile verdict (the one rule; the roles and CLAUDE.md point here).** Compiled means
   BOTH: a domain reload newer than your edit (step 2's `last_domain_reload_after_unix_ms`, or a
   fresh `Reloading assemblies after finishing script compilation` line in `Editor.log` after
   the offset you recorded), AND no `error CS|Compilation failed|PostProcessing failed|Will not
   reload` since then (grep `Editor.log` from that offset, or `read_console` with
   `filterText: "error CS"`; it reads from the start of its buffer, see the caveat below). A
   failed compile reloads nothing, so no errors WITHOUT a fresh reload is not a verdict: report
   it as a stale-assembly risk. On failure the entry gives the exact file and line.
4. Where a **behavioral signal** is available (a new log line, a changed test count, a changed
   result), prefer confirming it too. Identical-as-before behavior after a "fix" usually means
   the old assembly is still running.
5. **Prove the new code path EXECUTES, not just that it compiled.** A fix shipped behind a
   never-matching gate — an ECS query missing a component the live data doesn't have, a
   `RequireForUpdate`, a feature flag — "lands" cleanly (compiles, suite green, review passes)
   while never executing once, and the dead gate also hides downstream bugs (an unassigned
   lookup, a bad job field) until the gate opens. Probe the live world for the fix's EFFECT
   (state it should have changed, a counter, an instrumented sample), and prove the probe can
   go positive before believing its negative. The worked example this rule comes from: a beam
   re-anchor system's query required `WeaponOwner`, which no live beam owner carried, so two
   shipped "fixes" in it had never run — and a second bug, a never-assigned `ComponentLookup`
   that threw on first scheduling, only surfaced once the query was corrected.

**Without MCP, never wait on a log line alone** (w4350, 2026-11-15): with UnityMCP down, a wait that grepped
`Editor.log` for a reload marker matched an EARLIER reload, missed a `CS0246` in a new test file, and the next start
stopped at "Enter Safe Mode?". Through `scripts/unity-bridge.py`, wait until `Library/ScriptAssemblies/<asm>.dll` is
newer than the edited source, then grep `error CS` only in the log lines after the reload that produced it.

**Restored assets need a forced refresh** (w4350): after a RED check (`git stash apply`, `git checkout -- <asset>`)
puts `.asset` files back while the editor runs, `refresh_unity` with `mode: "force"` before the next test run. Without
it, 4 of 8 tests failed in a merge-gate run against the pre-restore assets; all passed after the forced refresh.

**New `.cs` files**: an unimported script is not compiled at all — 0 errors + fresh domain
reload + green tests can all be true while your new file is absent from the build. Confirm the
`.meta` appeared next to it after refresh.

**Burst disabled**: `error CS` clean + green suite covers the C#/IL compile only. If Burst
compilation is off, no `BC` error can even be produced, so nothing here says the Burst path
builds. Enable Burst and let its queue drain before the run — see "Before ANY test run" above.

**Why not file-based checks**: they're slow and error-prone in a lot of edge cases (e.g. a
compile failure in the editor may never update the watched file, hanging the watcher forever).
Recover MCP first. If the runtime truly has no Unity MCP tools, use the explicitly reported CLI
fallback above and verify the result through MCP when a later session exposes it. If neither
channel can produce evidence, report exactly which compile/test proof remains unavailable.

**Deterministic hooks back this ritual** — the game repo's `.claude/settings.json` +
`scripts/hooks/`, with state under `Library/ClaudeHookState/`. What each signal means and how
to clear it:

- **Stop block listing `.cs` files** = those files were edited with no `refresh_unity` since.
  Clear it by running the ritual above (refresh → fresh domain reload → `error CS` check →
  the tests the change touches if behavior changed), or state explicitly why verification isn't needed, then
  finish. It reminds **once per edit** (game repo, w500): a new edit of a file re-arms it.
  Verified another way (a batchmode `-logFile` compile or a player build log with no
  `error CS`, or a green CI run at a commit holding the edits)? Record it once and the files
  clear: `python scripts/hooks/cs-verified.py --how "<what>" --log <log>` or
  `--ci-run <run id> --commit <sha>`. The script checks the evidence and refuses what does not
  hold; never record a check you did not run.
- **Missing-`.meta` warning after a refresh** = the named new `.cs` files were NEVER imported —
  the false-green trap above is live for them; force a reimport / `scope=all` refresh and
  confirm the `.meta` before trusting any result.
- **Crown-jewel warning on an Edit/Write** = the target matches a glob in
  `Documentation/Crown-Jewel-Surfaces.md` — determinism-critical, driver-only edit territory;
  non-blocking, but re-read the tier rules before proceeding.
- Hooks **fail open** (a broken hook exits silently rather than bricking the session), so hook
  silence is a missing signal, not proof of a clean state — the ritual itself stays binding.

**Bridge console caveat** (Windows box): `read_console` reliably returns warnings/errors/
exceptions but generally NOT plain `Debug.Log` entries — never treat "0 log entries" as proof
a log-line marker didn't fire. It also returns from the START of its buffer rather than the
tail, so pass `filterText` to find recent lines instead of asking for the last N. For Log-level
markers, use a state probe via `execute_code` instead; it compiles via Roslyn on Windows as
well as macOS.

This applies to BOTH editors in a paired run — the clone (`../<project root>_clone_0`) has the
same stale-assembly trap (see the `determinism-audit` skill).
