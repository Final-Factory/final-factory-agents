---
name: built-pair-lab-traps-2026-09-18
description: "Six more built-pair lab traps from the 073 g10/g11 legs (Mac host + BEAST Windows client): macOS sed has no `\\b` (a leg script kept the old leg's file names silently); scp to Windows OpenSSH needs `C:/Users/...` targets, `/c/Users/...` fails with 'No such file'; `snapshot/nearby?x=&z=&r=` takes TILE coordinates (a world-unit probe returns 0 structures); PowerShell Select-String is case-INsensitive so `BC[0-9]{4}` matches a cache-hit hash — pass -CaseSensitive and `\\b`; `PowerSatisfactionDetail` carries a per-peer `nCalc` counter — mask it before diffing rows; the client's auto-written report on a kick lives under LocalLow/DeterminismAudit (copy to a plain path, then scp)."
---

# Built-pair lab traps, day 3 (073 g10/g11 legs, 2026-09-18)

1. **macOS sed ignores `\b`.** `sed 's/-g9\b/-g10/'` on BSD sed matches nothing and says nothing; the
   generated `launch-host-g10.sh` still opened `host-config-g9.json` and `host-terminal-g9.log`. Generate leg
   files with plain substitutions (`s/g9/g10/g` then re-pin the build sha) and `grep` the result for the old
   leg id before launching.
2. **scp to Windows OpenSSH wants the Windows path.** `rydin@beast:/c/Users/rydin/ff-worker/x` → "dest open …
   No such file or directory"; `rydin@beast:C:/Users/rydin/ff-worker/x` works. Git-bash `/c/…` paths are for
   commands run INSIDE bash.exe, not for the OpenSSH server's file API.
3. **`snapshot/nearby?x=&z=&r=` is in TILES.** Probing world (70,-220) returned 0 structures; tile (7,-22)
   returned 44 (`nearby_dp.py` was always called with tiles; the r≥40 rule for asteroids still holds).
4. **PowerShell Select-String is case-insensitive.** A "Burst error" gate written as `BC[0-9]{4}` fired on
   `…bc0110…` inside a Bee cache-hit hash and rejected a clean build. Use `-CaseSensitive -Pattern
   "\bBC[0-9]{4}\b"` and print the matching line before believing a count.
5. **`PowerSatisfactionDetail.nCalc` is per peer** (the peer's own calculation count — a joined client is
   behind by its join time). Every row "differs" until you strip ` nCalc=\d+`; the fingerprint field itself
   never folds it.
6. **The kicked client's report.** `cp.sh` cannot checkpoint a client that was kicked ~5 s after the first
   verdict, but the client writes its own report on the kick:
   `C:\Users\<u>\AppData\LocalLow\Never Games\finalfactory\DeterminismAudit\network-determinism-audit-<runId>-<leg>-client.log`.
   `Copy-Item` it to a plain path (spaces defeat scp quoting), scp it, and `fpcompare.py` it against the host's
   checkpoint report — it holds the same per-heartbeat Fingerprint records (and the diagnostic rows).

Also confirmed: a diagnostic leg must checkpoint on the FIRST `DesyncRecoveryAttempt` — the kick follows
within seconds ([[built-pair-structure-removal-and-early-diagnostic-checkpoint]]); and both peers must be
stopped BY PATH and both `.ff-local-automation.json` removed after every leg, or the next launch silently
joins a stale player (the g10d client was still alive when g10i was being armed).

## Added 2026-09-19 (074 leg t6, M5 FF15)
- macOS `wc -l` pads its count with spaces, so `tail -n +$B` built from it fails with "illegal offset"; grep a fixed `tail -n 3000` of the log instead.
- zsh does NOT word-split `set -- $var` (a `for spec in "a 1" "b 2"; do set -- $spec` loop sees one argument); write the cases out or use `read -r a b <<< "$spec"`.
- zsh reads `$REF:A` as the `:A` (absolute path) modifier, so `M=origin/master; git show $M:Assets/x.cs` asks git for `<cwd>/origin/masterssets/x.cs` and fails "ambiguous argument" (w1732, m5, 2026-10-22). Write `"${M}:Assets/..."` or the ref itself; `:h`, `:t`, `:r`, `:e`, `:l`, `:u` after a bare `$VAR` bite the same way.
- scp to BEAST only with the Windows path form `rydin@10.0.0.158:C:/Users/rydin/ff-worker/` — the `/c/Users/…` form fails "remote mkdir … No such file or directory".
- The Windows build that actually runs: a FOREGROUND `ssh … "C:\Program Files\Git\bin\bash.exe" -c /c/Users/rydin/ff-worker/build-win-<leg>.sh` inside a `run_in_background` Bash call (the ssh stays up ~7 min: prepare pass ~2.5 min + build ~4.5 min; `build-status.txt` records `head=<sha40>` and both rc's).
- `mk-leg.sh FROM TO SHA7 SHA40 SAVE SAVESHA` derives every leg file from the previous leg (run/launch/beast/m3/build-win scripts, all three configs, `beast-sync-<TO>.sh`); the Mac player is a one-shot `execute_code` `EditorApplication.update` callback calling `BuildPipeline.BuildPlayer` (Development, StandaloneOSX, `<xplat>/player-<leg>-<sha7>/finalfactory.app`) that writes `mac-build-<leg>-<sha7>.marker` (`scheduled → running → returned result=… seconds=…`; ~220 s); it refuses if the dir or marker exists and requires `FF_ENABLE_MULTIPLAYER_BUILD` already in ProjectSettings (the dirty `ProjectSettings.asset` carries it) and the OSX target. The M3 copy is `rsync -ac --delete --rsync-path='ulimit -n 8192; rsync' --link-dest=<previous player dir>/`; prove completeness by comparing `sha256` of `FFSystems.dll` Mac vs M3.

**Day 4 additions (074 T108 lane, 2026-09-19).** `ffauto:construction.place` reports "placed
blueprint (1 structures)" even when the ghost never commits: a Mining/Research Station validates
only with a Mineable inside its 16-tile finder range (`ExecuteConstructionPlace` comment,
`LocalMultiplayerAutomationCommandRunner.cs:6586-6600`) and the player inside its 200-unit
action range — verify with a `TerrainExtractorStation` count or the site row, never the verb's
reply. `ffauto:desync.inject` on a client is a one-second forced recovery (verdict at the next
8-hb sample; it leaves a dropped-Connector pickupable row at hb 0). A fork that only "lasts" until
a kick at hb 13 is not permanent — measure past the settle time (a construction site heals when
the bot builds it, ~150 hb with the player nearby). `game.save` works in single-player
(`SaveGameManager.IsSaveAuthorityPeer` = not listening OR server, `SaveGameManager.cs:270-284`).

**Day 6 addition (074 T116 leg t19, 2026-09-20) — WHY the BEAST bundle is mandatory, and the two
ways the bundle itself fails.** BEAST cannot fetch from GitHub at all under non-interactive ssh:
Git Credential Manager reports `fatal: Unable to persist credentials with the 'wincredman'
credential store`, then `could not read Username for 'https://github.com' `. With a TTY absent and
no `GIT_TERMINAL_PROMPT=0`, `git fetch` HANGS INDEFINITELY with zero output — a silent six-minute
stall that looks like a slow network, not an auth failure. Diagnose it by re-running with
`export GIT_TERMINAL_PROMPT=0` so it fails fast and names the cause. Two gotchas in the workaround
itself: (a) `git bundle create f.bundle <sha>..<sha>` refuses with "Refusing to create empty
bundle" — a bundle needs a REF range, so use `<base>..master` (`develop` before w1137); (b) receive it with
`git fetch /c/Users/rydin/ff-worker/f.bundle master:refs/remotes/origin/master` then
`git merge --ff-only`. `mk-leg.sh` already emits a `beast-sync-<TO>.sh` doing exactly this — use
it rather than improvising. Worth fixing at the source (a credential store that persists; an ssh remote is no option for a
worker since w7344, whose git is https only) instead of re-bundling every session.

Same leg: when both Macs are arm64 and the player is a universal x86_64+arm64 binary, COPYING the
host's built `.app` to M3 is stronger evidence than two independent builds — it makes the managed
assemblies byte-identical by construction (verify `sha256` of FFSpaghetti/FFSystems/FFCore on both
ends) and avoids quitting M3's editor for the project lock. The x86_64-vs-arm64 distinction is only
which slice each launcher selects (`arch -x86_64` on the host), not two different builds.

Since w7344 (2026-11-30) a worker's ssh is refused: the ssh, scp and rsync steps above are history, or the ops worker's. A worker runs a step on BEAST or the M3 with `mcp__machine__timed_run` / `timed_place` (`request_pair` for host + client at once), moves builds, scripts and reports with `publish_attachment` + `fetch_attachment`, and hands anything else up to the orchestrator for the ops worker.
