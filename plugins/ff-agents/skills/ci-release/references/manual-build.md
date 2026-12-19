# Manual build and Steam upload on the M5 (last-resort fallback)

**Route A** (section 2): a master version bump with `[skip ci]`, built by `Editor.ReleaseBuild.Build`, ffbox's own
entry point (the m5 dev builds of w930). **Route B** (section 3): an editor build of a pushed commit staged into
`cicd/mp_beta_upload`, for a special build that must not be a master bump. Sections 1, 4, 5 and 6 are shared.

## Gates and standing rules

- **When:** only when ffbox CI is actually down AND Ben OKs it; or Ben asks for a special build that must not be a
  master bump; or a person asks for an m5 build by name. Say which in the report. Never start one on your own
  initiative: it publishes a build other people download. A player that fails on ffbox is not "ffbox down": take
  the reason from the job log, report it, fix it there (re-run or bump again). ffbox CI is THE way and expected to
  work (Lothsahn, 2026-09-28). Ben's m5-for-dev-builds arrangement (2026-10-10, w930) ended when ffbox built again
  (w1639). An urgent release is `../urgent-release.md`.
- **The m5 only, never BEAST or an ffsb sandbox on BEAST** (Ben, 2026-09-25): the m5 builds both players and runs
  the upload. Wait for it or ask Ben. BEAST sandboxes build test-leg and play-client players (`honest-coop-play`),
  never uploaded.
- **Branch:** main app set live on `development` only, as ffbox would. Never `pre-release` or the default branch
  (Ben or Lothsahn move those). Main only, no Linux. The demo only when the request asks (w1006; Ben, 2026-10-11: "win/mac
  and also the demo for win/mac. no linux necessary"): app 2387320, set live nowhere, report its BuildID, Ben
  moves its branches.
- **Never the Build menu** ("Build and Upload All" uploads to the default branch, commits `cicd/depot_build_*.vdf`
  so ffbox skips that version's upload, builds the demo too, finds only `steamcmd.exe` on a `;`-split PATH). No
  other shortcuts ("no hacks", Ben).
- **steamcmd home, login and token:** the `steam-upload` skill (own home, `slims20`, no password argument; Ben signs
  in only when the token is rejected). Agents never read, print, copy or type credentials (not
  `cicd/credentials.txt`). A branch's tester password is not in this repo: ask Ben.
- **Release notes:** `cicd/release-notes/<version>.md`, written as `../patch-notes.md` says, is committed with the
  bump (A) or the pre-steps push (B). The vdf `"desc"` is `<version> (<sha9>): <steam_description line>`, no `"`
  or `\`, at most 200 characters.

## 1. Clear the m5 first

Ben's rule: stop other workers and close open Unity editors and game instances, so the build has the m5's full power.
- Check yourself: `ps -axo pid,etime,command | grep -E "Unity.app/Contents/MacOS/Unity |finalfactory" | grep -v
  AssetImportWorker` and `unity-slot status`. Quit a leftover sandbox editor (`mcp__machine__unity` stop) or player
  (AppleScript quit or SIGTERM; kill -9 only after 2 minutes ignored).
- **Ben's own editor** (`-projectPath /Users/benryding/nevergames/FinalFactory`): leave it unless the request says
  to close it. Then no `*` in its window title (`osascript -e 'tell application "System Events" to get name of
  every window of (first process whose unix id is <pid>)'`) means nothing unsaved: `osascript -e 'tell application
  "Unity" to quit'`, and after the upload reopen it with `open -a /Applications/Unity/Hub/Editor/<ver>/Unity.app
  --args -projectPath <that path>`. A `*`: ask, never quit.
- No honest-coop mid-build on the same editor. After the upload, say the other m5 workers can resume.

## 2. Route A: bump with `--skip-ci`, build with `Editor.ReleaseBuild`

**Bump:** `scripts/trigger-ci-release.sh master --skip-ci --notes Temp/release-notes-<version>.md`. The bump gets
`[skip ci]`, so GitHub starts no `main.yml` run and ffbox's release lane (it acts only on a CI job's request,
`release_lane.py` `decide()`) builds, uploads and sets live nothing. Check `gh run list -R Final-Factory/FinalFactory
-c <bump sha>` prints `[]`. A bump that changes `cicd/depot_build_*.vdf` instead still makes ffbox build both editions.

**No release run, no test gate:** dispatch `gh workflow run main.yml -R Final-Factory/FinalFactory --ref master`,
report its result beside the build, never hold the upload for it, report any real failure. `release-status.py` reads
Steam correctly but its VERDICT is wrong for `[skip ci]` ("A Release job failed": the dispatched run's `Release`
job is skipped): quote its Steam lines and the test result, and say the verdict does not apply.

**Build.** `ReleaseBuild.Build` does the localization harvest and font rebake, Addressables, the player with
`BuildOptions.None`, the Localization copy, and moves `*_DoNotShip` to `symbols/`. In an m5 sandbox on the bump
commit (`git merge --ff-only origin/master`), editor stopped, one target per batchmode session, each under
`unity-slot`:

```sh
U=/Applications/Unity/Hub/Editor/6000.3.19f1/Unity.app/Contents/MacOS/Unity
export MONO_GC_PARAMS=nursery-size=1g        # ffbox's Burst speed-up on the m5 (not on Linux: unity-slots.md)
for T in win64:StandaloneWindows64 osx:StandaloneOSX; do
  k=${T%%:*}; bt=${T#*:}
  unity-slot run --label "<wNNN> Build <R> $k main" -- "$U" -batchmode -quit -nographics \
    -projectPath "$PWD" -buildTarget $bt -executeMethod Editor.ReleaseBuild.Build \
    -ffEdition main -ffOut "$TMPDIR/b<R>/$k" -logFile "$TMPDIR/b<R>/$k.log" || break
done
```

Run it in the background and wait on its exit (about 25 min Windows with a first import, 7 min Mac). Each `-ffOut`
gets `player/` (exactly what ships), `symbols/` and `release-build.json`.
- **With the demo:** loop `for E in main demo` inside the target loop, `-ffEdition $E`, out `$TMPDIR/b<R>/$k-$E`,
  main first (the demo reuses main's compile, ~30 s). Check each demo is the demo: `cmp -l
  <k>-main/player/.../level0 <k>-demo/player/.../level0 | wc -l` prints `1` (the DemoController flag). The
  Localization CSVs also differ, only in ids the harvest renews every run.
- `build_errors` counts 8 on each (NullReferenceException in `EntitiesGraphicsSystemUtility`, `RenderTexture.Create
  failed`): the headless editor opening `main.unity` in `BuildCommand2.SetDemoMode`, not the player; ffbox ignores
  it. Run ffbox's own check on each output (it reads `<dir>/release.json`, `<dir>/release/`, `<dir>/build.log`):
  ```sh
  mkdir -p chk/win64 && ln -sfn "$TMPDIR/b<R>/win64" chk/win64/release && ln -sf "$TMPDIR/b<R>/win64.log" chk/win64/build.log
  echo '{"target":"win64","edition":"main","exit":0,"version":"<version>"}' > chk/win64/release.json
  python3 -I <ffbox clone>/scripts/ffrelease-check.py chk/win64 --version <version>     # GOOD; same for osx
  ```
- The harvest and bundleVersion sync can leave tracked files changed (ffbox would open its
  `ffbox/release-<version>-regenerated` PR): commit them on a branch, open a PR into master (usually `main.unity` and
  the Noto Sans JP/KR/SC atlases and character sets; #1387, #1421, PR #1441). A re-saved `main.unity` can fold a TMP `m_text` into a
  single-quoted string with the same value: a scene-text test must compare the value, never the quoting (#1498).

**Depot vdfs:** write them in `$TMPDIR` (never the tracked `cicd/` ones) in ffbox's form (`scripts/ffsteam.py`
`depot_vdf` / `app_vdf`, imported from an ffbox clone): app 1383150, depots **1383152 = Windows** (contentroot
`<out>/win64/player`, `finalfactory.exe` executable) and **1383151 = Mac** (`<out>/osx/player`), `FileExclusion`
`*DoNotShip*` and `*.exclude`, `"setlive" "development"`, `"desc"` as above. The demo: app 2387320, depots
**2387321 = Windows**, **2387322 = Mac** (named in `cicd/ff_demo_app_2387320.vdf`), `"setlive" ""`.

## 3. Route B: an editor build of a pushed commit

**Preconditions.** The commit is on master and pushed (`git fetch && git status -sb`; master takes only pull
requests); never commit Ben's unrelated local edits (two `.mat` files, `ProjectSettings.asset`). Pin the Unity MCP
instance whose `path` is this repo (`ff-agents:editor-ops`); editor not playing or compiling; the standalone define
includes `FF_ENABLE_MULTIPLAYER_BUILD`, active target StandaloneOSX (else run
`LocalMultiplayerVerificationBuild.PrepareMacMultiplayerBuild` in a batchmode pass first). **Pulling master drops
the define, and an editor open during the pull holds stale ProjectSettings (e.g. an old `bundleVersion`) and can
write them back:** after the pull stop the editor, run batchmode `PrepareMacMultiplayerBuild` (~1 min), start the
editor, and check `PlayerSettings.bundleVersion` equals `FFVersion`.

**Pre-steps** (editor, `execute_code` reflection on `Editor.*`, writing a marker file), in order:
`Editor.Localizer.HarvestAndExport()`, `Editor.FontCoverage.RebuildFontAtlases()`,
`Editor.FontCoverage.ValidateFontCoverageOrThrow()`. A failure aborts the deploy. Commit what they change
(rebaked CJK atlases under `Assets/UI/Fonts/`) plus the release notes, and push: that commit is the source.

**Mac player (editor).**
1. Call A: `AssetDatabase.ImportAsset("Assets/Scenes/main/EntitySubScene.unity", ForceUpdate | ForceSynchronousImport)`.
2. Call B, a SEPARATE call: `BuildPipeline.BuildPlayer` with the enabled scenes, `StandaloneOSX`,
   `BuildOptions.Development`, into a fresh `cicd/mp_beta_stage-<sha7>/mac_main/finalfactory.app`, appending
   `returned result=…` to a marker. The bridge times out first: wait on the marker, never re-issue. Keep a "refuse
   if the stage dir exists" guard at the top of call B.
3. **The entity bake races the build** (the worker bakes the subscene during the first build after call A), so a
   build can ship only `scene_info.bin` (~2617 MB against a good ~2775 MB). The first build is not always bad:
   check `EntityScenes/` (`<hash>.entityheader` + `<hash>.0.entities`) after EVERY build and keep a good one. If bad,
   move the stage aside as `…-BAD-noentityscenes`, re-run call A, wait until the editor log shows `Baking the Entity
   Prefab Container` then `Streamed scene … .entities`, then run call B again.
4. **The bridge re-dispatches a timed-out call B:** the marker can hold several start/`returned` pairs, extra stage
   dirs can appear, and the reply can be a refusal ("refused: stage exists") although the build succeeded. Read the
   verdict from the marker. Before staging, confirm every stage file is from the build you trust (`find <app>
   -newermt '<local start time>' -type f | wc -l` equals the file count; `-newermt` is LOCAL time).

**Windows player (m5), same source sha.** Entry points: `Editor.LocalMultiplayerVerificationBuild.
PrepareWindowsMultiplayerBuild`, then `BuildWindowsMultiplayerDev` with `-ffVerificationBuildOutput
<stage>/windows_FinalFactory/finalfactory.exe` (`Assets/Editor/LocalMultiplayerVerificationBuild.cs`), as two
SEPARATE batchmode sessions with the editor closed, each under `python scripts/unity_slot.py run --`. One detached
script (`nohup … &`) runs both and refuses if the output dir exists or the editor is open (`Temp/UnityLockfile`);
wait on its status file (`prepare rc=`, `build rc=`, `done`), never the bridge (about 3 + 18 min). The Mono player
needs only `WindowsStandaloneSupport`. The prepare pass adds `FF_ENABLE_MULTIPLAYER_BUILD` to `ProjectSettings.asset`:
never commit that.
- `BuildPlayer` DELETES the output file's parent directory: give it its own `windows_FinalFactory/`.
- The output includes `finalfactory_BurstDebugInformation_DoNotShip`: tar-copy without it (section 4).
- The prepare pass leaves the project on **Win64**: before restarting the editor run `PrepareMacMultiplayerBuild`
  in batchmode again, so Ben's editor opens on StandaloneOSX.

**A RELEASE (non-Development) build:** batchmode `BuildWindowsMultiplayerDev` hardcodes `BuildOptions.Development`,
so build Windows in the editor like the Mac player: batchmode `PrepareWindowsMultiplayerBuild`, start the editor
(it opens on StandaloneWindows64), call A, then call B with `StandaloneWindows64`, `BuildOptions.None`, into
`<stage>/windows_raw/windows_FinalFactory/finalfactory.exe`, and `BuildOptions.None` for the Mac call B too. Then
stop the editor and run `PrepareMacMultiplayerBuild`. Proof Development is off: no `player-connection-*` lines in
`boot.config`, no `*.pdb`, FMOD `fmodstudio` (not `fmodstudioL`), Windows `UnityPlayer.dll` byte-identical to
`PlaybackEngines/WindowsStandaloneSupport/Variations/win64_player_nondevelopment_mono/UnityPlayer.dll`; ~220 MB smaller.

**Verify both players:** `EntityScenes/` as above; 0 `error CS` in the Windows `build.log`; the Mac marker says
`result=Succeeded errors=0`; a symbol added since the previous upload is in both `FFSpaghetti.dll`
(`honest-coop-play/scripts/symcheck.py <dll> <Symbol>`); file counts and sizes comparable to the previous build
(diff the lists; explain a big size change from git before trusting it; a missing `_DoNotShip` file is fine).

## 4. Stage (Route B), upload, verify on Steam

**Stage (Route B),** the layout the depot vdfs expect: `cicd/mp_beta_upload/mac_main/{finalfactory.app,
Localization}` and `cicd/mp_beta_upload/windows_FinalFactory/{finalfactory.exe, finalfactory_Data, …, Localization}`.
- `Localization/` = the `*.csv` files and `README.md` of the repo's `Localization/`, NOT `MissingTranslations.txt`
  or `FontCoverageReport.txt` (`BuildCommand2.CopyLocalizationToBuilds`).
- No `*DoNotShip*` folder (`BuildCommand2.CopyDirectory`): `tar cf - --exclude='*DoNotShip*' --exclude='.ff*' .`
  from inside the player folder.
- Move the old `cicd/mp_beta_upload` aside as `mp_beta_upload-<version>-<sha7>`, then rename the stage to it.
- In the untracked `cicd/ff_app_mp_beta.vdf` set `"desc"` and `"setlive"` (`development`) and read both back:
  nothing else checks them.

**Upload.** Mechanics, token test, Terminal `.command` launch: `steam-upload` skill. Route A runs its
`+run_app_build "$S/app_1383150.vdf"` with `< /dev/null > "$S/steamcmd.log" 2>&1`; Route B uses the `script -q` log
form on `cicd/ff_app_mp_beta.vdf` (absolute path).
- A cached login uploads at once: the stage and `"desc"` must be FINAL before you launch.
- The login replaces Ben's Steam desktop session: warn him first if he is playing; he restarts Steam after.
- If the window stops at `password:`, Ben types it, never the agent. Swapping stages is safe while it waits there
  (steamcmd reads the depots only after login), never after. A wrong password exits steamcmd: move the log aside
  and relaunch, no rebuild. Keys Ben types while a window opens can land in it (a stray `r` once made the command
  `r/tmp/...`): if no log appears, read the window (`tell application "Terminal" to get contents of selected tab
  of front window`).
- Done at `Successfully finished AppID 1383150 build (BuildID <n>)` (~40 s with chunk dedupe; `"setlive"` sets the
  branch in the same run). `depot_build_*.log` (Route B `cicd/output_mp_beta/`) names each depot's `New manifestID`.

**Verify on Steam:**
```sh
steamcmd +login anonymous +app_info_update 1 +app_info_print 1383150 +quit < /dev/null | awk '/"branches"/,/^\t\t}/'
```
Default home, anonymous: it lists `development`; its `buildid` must be the uploaded BuildID and `timeupdated` the
upload's time, and each depot's `gid` the `New manifestID`. Report the BuildID before and after. From the separate
slims20 home `app_info_print` lists only the public branches and a tester install with a beta password failed
(`Password check ... returned error Failure`), so use the anonymous query; if it cannot confirm, report the BuildID
from the log, say the branch was not independently confirmed, and ask Ben to glance at the partner Builds page.
The demo: `app_info_print 2387320`, whose branches must NOT have moved. Tell Ben the build is live and he may need
to restart Steam before updating on that branch.

## 5. Stills from the release player

A release player has no Deck tour (`DeckTour.cs` needs `Debug.isDebugBuild`): launch it with
`scripts/nightly/player_slots.py launch --detach <player> -- <args>` (`--detach` BEFORE the player path, or the
launch blocks) and `-ffAgentControl true` (agent HTTP channel and every `ffauto` command; `drive-game`; with
`-ffAgentControlDev true` each still shows an "Agent control ON" chip), and capture via `/v1/screenshot`.
- The player ignores `-screen-width/-screen-height`: it reads the stored prefs (`com.Never-Games.finalfactory`
  `ResolutionWidth/Height`); save them, set 1920x1080, restore them.
- The channel takes commands only while a game plays: start one with `-ffSoloNewGame <name>`, tutorial on with
  `-ffSoloObjectives Normal`. A New Game screen needs OS clicks, so a locked Mac gives none: say so. `ffauto:wait`
  stalls while the Esc menu pauses.
- **The whole Normal tutorial solo (clip, w949):** an uncommitted scenario in `scripts/nightly/scenarios/` shaped like
  `MP-tutorial-e2e-loth.json` with `"mode": "sp"`, `"peers": ["host"]`, `"peerArgs": {"host": ["-ffTutorialTrace",
  "true"]}` and the assert's `"peers": ["host"]`; `python3 scripts/nightly/ffnightly.py run --player
  <out>/osx/player/finalfactory.app --sha <bump sha> --scenario <id> --no-retry --invariants off --out
  "$TMPDIR/tut"`. It needs the seed `nightly-tutorial-e2e` and a recipes copy whose step 24 `prep` also adds
  `ffauto:inventory.add|Low Density Structure|2`; then all 40 steps pass in ~6 min. Clip: poll
  `/v1/screenshot?maxEdge=960` each second (port and token in `AgentControl/session-<pid>.json`), join with ffmpeg's
  concat demuxer at real times (about 1 fps: say so). Delete the two uncommitted files afterwards.

## 6. Record and patch notes

Commit a one-line note with version, source sha and BuildID where the active work is tracked (e.g. the active
spec's `tasks.md`). The build is not done until its notes are posted: `../patch-notes.md`. Crash and desync intake
and the first-hour check: `release-details-and-recovery.md` section 4 (`list_ffbox_files` with `what: "reports"`; if
the tool is missing ask the orchestrator for `ffbox_activity` reports at the hour mark: the m5 has no ffdiscord
token); fetch a report with `fetch_ffbox_report`. Report to Ben: TL;DR (version, sha, BuildID, branch), then what was
built, verified and staged. A new gotcha goes through `ff-agents:publish-skills` into THIS file.
