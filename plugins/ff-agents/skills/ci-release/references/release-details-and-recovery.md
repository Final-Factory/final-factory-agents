# ci-release: Preconditions, release notes, evidence, follow-up checks, and failure recovery

## How it works (so you can tell what went wrong)

**The version bump IS the release.** A commit on master whose `FFVersion.cs` version differs
from its first parent's is built; nothing else is. `main.yml`'s `versionBump` job (ubuntu-latest) checks
that first; on any other push the `Release` jobs show as **skipped**, which is normal. On a bump
they run on the ffbox runners **beside the tests, not after them**: `Release (win64)` and
`Release (osx)` start as soon as `versionBump` says yes. **Each job builds its target's main player,
hands it to the host, then builds the demo in the same workspace** (since 2026-09-28; before that
there were four jobs, `Release (win64, main)` … `Release demo (osx, demo)`). The demo reuses the
Burst code main just compiled, because demo mode is a scene flag, not a define. Each job asks the
ffbox host for both editions (`main,demo`), and the host grants each edition only when:
- GitHub confirms the job is a push of that branch at that exact commit,
- the commit is on the branch's first-parent history and changes the version,
- and that version has not been built on that branch before.

Each granted edition is one `Editor.ReleaseBuild` session. The job starts from the target cache the
nightly "Rebuild caches" workflow wrote, so a main player pays Burst for
everything pushed since that night: about 10–20 min, more on a busy box or after a big day. The demo
after it should be much shorter. The host grants each edition on its own, so a re-run of a job whose
main player is already GOOD builds only the demo. The host then checks it: the exe, the entity scenes, the
Addressables, no symbols left in, the version, and **no asset import error**. It files the symbols by
version.

**Each app uploads on its own, and only after the tests pass.** Once an app's two players (Windows and
Mac) are GOOD, the host waits until every `Test in …` job of the same CI run has succeeded, then
uploads that app to Steam as `Lothsahn_FFBox`, exactly as Build and Upload All did: `desc` is the
version and **nothing is set live, except the main app on the branch `SETLIVE` names: `development`**
(the notice: "main uploaded to Steam, set live on <branch> (BuildID …)"). So main (app 1383150) goes up as soon as its players and the tests
are done, without waiting for the demo, and the demo (app 2387320) follows. If a test job fails, both
uploads are skipped with a notice; the players are still built and their symbols filed. Every other build
Lothsahn and Ben promote to Steam branches by hand. The host also posts notices to #release-build-announce
(`release.channel`; 0.50.0.42's all landed there, none in #agent-testing) and, once all four players are GOOD, opens a PR
`ffbox/release-<version>-regenerated` for any tracked files the build regenerated (localization
harvest, font atlases).

Since 2026-10-06 a release also writes its target cache back (#1153, ee0f34d3b) and the run ends
with two more jobs, "Branch tip for the cache refresh" and "Refresh the branch entry after the
release" (dc38316bd, w578), about 15 min after the uploads: the run still shows in progress after
main and the demo are up, and that is normal. The regenerated-files PR settles itself: the lane
merges it when clean and closes it when conflicted (ffbox 5a25bf1, w562; Lothsahn: "please
automatically merge these if there are no conflicts, and close them if there are"). Don't merge,
close or chase it; if one is still open after the run, say so in the report.

Design and code: ffbox repo `design/ffbuild_release_design.txt`, `scripts/release_lane.py`,
`scripts/ffsteam.py`; README "Release players and the Steam upload"; config.md "release".

## 0. Preconditions

- Which branch: master only. A bump on develop is declined (retired, w1137) and builds nothing; a bump on
  a feature branch is not a release.
- Which version: the RC (the fourth number) plus one, unless you were told otherwise (e.g. a minor
  bump `0.21.0.30` → `0.22.0.0`, which is `--version 0.22.0.0` below). Say the version before you push.
  **To players it is "Build R", its last number** (Ben, 2026-10-04, w395): 0.50.0.76 is Build 76 in
  the notes, the #dev-patch-notes post and the Steam description. The version stays four-part in
  everything else (the bump, file names, `release-status.py`, ffbox).
- Nothing already in flight for that branch: check that the latest version bump's release has finished
  (section 2) before starting another.
- **Bump right away: wait for no green master batch** (w1658, lothsahn: "bumps stop waiting on the
  train, and the train skips release commits"). Pull requests merge on a fast `Test in editmode` (the
  tests the change touches) and the whole suite runs after the merge in `master-batch.yml`, but the
  bump's own push run tests the whole EditMode suite as `Test in editmode` and gates the upload (ffbox
  `ci_lane.release_tests`), and the batch skips the bump commit. While merges keep coming the newest
  batch is nearly always pending or cancelled (1.0.0.3 waited about 70 minutes on one): a pending,
  running or cancelled batch holds nothing. **Only a batch that has finished red naming a culprit holds
  the bump**: `gh run list -R Final-Factory/FinalFactory --workflow master-batch.yml --branch master
  -L 10`; a `failure` with no batch that passed after it is red, and `gh run view <id>` names its
  culprits ("Master batch: #N broke K test(s)"). Wait for that culprit's revert or fix to merge, then
  bump. A `success` run whose `Master batch (full editmode)` job was skipped is a bump's, not a green
  batch. A bump on a red master fails its own `Test in editmode` and does not ship, so it only costs a
  version number. Game repo: `Documentation/Merge-Queue.md`, "Releases while the batch is red".
- **Tests: the release run's own `Test in editmode` job is the gate; run none yourself**
  (Lothsahn, 2026-09-28, replacing the local-precheck rule of 1.16.3). The bump push runs the full
  EditMode suite on ffbox beside the builds, and the host uploads nothing until every `Test in …`
  job of that run has succeeded (upload skipped otherwise, see the table below). Do not start a
  local `FFEditorTests` run or look for an earlier PR result before triggering. In the report,
  confirm that job ran and passed, with its counts from the check run "editmode Test Results:
  success <N> passed" (`gh run view <id> --json jobs`: conclusion `success`, several minutes long;
  0.50.0.45's ran 5541, 5520 passed, 0 failed). If it failed, report the failing tests; do not
  fall back to anything. **With a vault token (FF Factory workers) the check runs and the job log answer 403**;
  read the counts from the run's artifact instead (w2312, 1.0.0.20: 17002 total, 16836 passed, 0 failed, 166 skipped):
  `gh run download <run id> -R Final-Factory/FinalFactory -n "Test results for editmode" -D "$TMPDIR/art-<time>"`,
  then the `<test-run>` element's `total`, `passed`, `failed` and `skipped` in its XML.
- **Read `pr_evidence.py`'s PASS before the bump merge, in its own command** (w9979, 1.0.0.76):
  `pr_evidence.py ... | tail -3 && gh pr merge ...` merged #4865 on a FAIL, since `tail` exits 0. That FAIL was only a
  stale script copy and the released one then passed, but a real FAIL would have shipped.
  Where `gh run download` fails (w9979, m5 worker: "unknown flag: --interval" from the worker's gh), take the
  artifact through the API: `gh api repos/Final-Factory/FinalFactory/actions/runs/<run id>/artifacts -q '.artifacts[]|"\(.id) \(.name)"'`,
  then `gh api repos/Final-Factory/FinalFactory/actions/artifacts/<id>/zip > "$D/a.zip"` and unzip it.
- **That push run is the bump's one full run** (w1661, lothsahn: "when we make a version bump branch,
  it runs test on the branch. Then when we merge to master, it re-runs those tests again"). The bump
  pull request's required `Test in editmode` starts no editor and passes in about a minute when every
  changed line is a version line (FFVersion.cs's `FinalFactoryVersion` and `ReleasedUtc`,
  ProjectSettings `bundleVersion`, `cicd/release-notes/<v>.md`; game repo
  `.github/scripts/version-bump-only.py`): its log says "only a version bump". Until then it ran the
  whole suite (16-17 min for 1.0.0.3 and 1.0.0.4) and the push run ran it again. A bump PR that carries
  anything else runs the gate as any pull request does. The master batch skips the bump's push (w1658),
  so the push run's `Test in editmode` is the only full run of the commit that ships.

- **Saves from master's version and every beta since still load** (hard rule, project-memory
  `save-compatibility-hard-rule`; 0.50.0.45 shipped unable to load any 0.50.0.35..44 save).
  `Tests.Serialization.GoldenSaveFixtureTests` and `Tests.Serialization.SaveLayoutSnapshotTest` are
  EditMode tests, so the release run's gate runs them; name them as passed in the report. (CI runs
  EditMode only, `main.yml` `testMode: editmode`, so the PlayMode `SaveCompatibilityLiveLoadTest` is
  not a release precondition.) Before bumping, if `git diff <previous release>..HEAD` touches a
  `[Save]` struct, `SaveState` or an `ISerializableSystem` payload, find the matching `UpgradeStep`;
  if there is none, stop and say so. A step versioned at the release version runs for older saves
  and never again once the bump stamps saves with it (`UpgradeChain.Applicable`: `from <
  step.Version`). After a release, mint a golden fixture from a save that release writes
  when it starts a new layout generation, so the next beta is tested against it.

**Do not run tests for the bump commit itself.** The script below is the whole of it, and a
change to two version lines (plus its notes) has nothing to test beyond the HEAD it sits on.

## 0.5. Write the release notes first (they ride in the bump)

**Every release carries its notes** (Ben, 2026-09-28). Before triggering, write
`Temp/release-notes-<version>.md` in your checkout (`$TMPDIR/release-notes-<version>.md` when you will stop or
restart the editor first, as the urgent lane does: Unity deletes `Temp/` when the editor exits, w1700) from `git log <previous release>..origin/master`,
exactly as **`patch-notes.md`** beside this file says: line 1 is `steam_description: <short change
list>` (ffbox makes it the Steam build's description, `<version> (<sha9>): <that line>`), line 2 is
blank, and the rest is the player-facing #dev-patch-notes post. Then pass it to the script with
`--notes`, which commits it with the bump as `cicd/release-notes/<version>.md`. The script refuses a
file without the `steam_description:` line, and (since w395) one that names a four-part version or
whose post does not call the release `Build <R>`, and (since w1190) one that names internal process
(`scripts/release_notes_lint.py`, below).

**Notes are for players, never for the dev team** (Ben, 2026-10-13, w1190, about Build 101's post, which told
players dev builds now come from master: "please dont put that kind of specific workflow information in patch
notes for users. like what the hell man? please remember this"). They cover only what a player sees and feels:
features, fixes, balance, performance, platform support. They never mention git branches (master, develop), the
development or branching flow, CI, tests, the merge queue, FF Factory, FFBox, agents, workers, pull requests, or
which Steam branch follows which git branch. The standard `(Live on the development branch)` title and `Restart
Steam to pick up the update on the development branch.` line stay: players need to know where to find the build.
A change to how we work is not a note; if it changes nothing a player sees, leave it out. Run the lint on the
file before `--notes` (the script runs it too, and refuses the bump) and again on the committed copy before
`post_as_max`:

```sh
python scripts/release_notes_lint.py Temp/release-notes-<version>.md   # game repo; exit 0, or reword
```

If your checkout predates it: `git show origin/master:scripts/release_notes_lint.py > "$TMPDIR/release_notes_lint.py"`.

**Notes list only what a release player can get** (Ben, 2026-10-13, w1242, about Build 104's draft line "Mobile
stations take their bots and barges with them": "Isnt this behind a feature toggle?"). A change that sits behind a
toggle still declared in `FeatureToggles.cs` at the release commit, and OFF for a release player of that build, is
not a note. Off means every toggle in a 0.50 build (pre-1.0); in a 1.0 build (master from 1.0.0.0) the 1.0 toggles
are on by default (`FeatureToggles.OnByDefault`, w1436), so their content is a note like any other, and only the
toggles in no release stay out. The check below reads the build's version and knows which. The lint cannot see that (the line has no forbidden word), so run the second check, which
also runs the lint (`patch-notes.md` section 3; lesson `evidence-gate`,
`lessons/a-release-is-done-when-its-notes-are-posted.md#patch-notes-list-only-what-players-can-use-build-104-w1242`):

```sh
CHECK=$(ls -d ~/.claude/plugins/cache/final-factory-agents/ff-agents/*/skills/evidence-gate/release_notes_check.py | sort -V | tail -1)
python "$CHECK" Temp/release-notes-<version>.md --repo . --range <previous release sha>..origin/master   # exit 0
```

**"Fixed" in the notes rests on something** (2026-10-02; `evidence-gate`, `checklists/release.md`). 0.50.0.64
told players two things were fixed that nobody had seen in a built game. For each player-visible fix, find
its pull request's `## Evidence`: looked at in a built player, write "Fixed"; otherwise say what changed, or
leave it out, and tell whoever asked for the release which fixes are unseen. `pr_evidence.py --audit
--since <date of the previous release>` (beside the `evidence-gate` skill) lists them.

## Evidence

Kind: other

| Claim | Rests on |
|---|---|
| The bump sits on a fully green commit | MEASURED: `scripts/release/last_green.py` named <sha> fully green (master batch run <id>) |
| <version> is the next version | SOURCED: FFVersion.cs history on master, last bump <previous> (#<pr>) |
| No simulation state changes | MEASURED: the diff changes only `FinalFactoryVersion`, `ReleasedUtc`, `bundleVersion` and the notes file |
| The notes name only what a player can get | MEASURED: `release_notes_lint.py` and `release_notes_check.py` over <range> exit 0 |

Not verified: nothing beyond the release run itself, which FFBox runs after the merge.

Built player: no: a version bump; FFBox builds the players from the merge.
```

**Right before `gh pr merge`, read what master took since the bump** (A only: a B build ships none of it; w1388, Build 107: #1814, a player fix,
and #1812, a toggled change, merged while the bump PR's CI ran). The merge commit ships them, so
`git log --first-parent --format='%h %s' <bump base>..origin/master`, and a player-facing one goes into
the notes by a commit on `release/<version>` (that push reruns the PR's CI, about 18 min). No checkout or
clone is needed (a `--depth 3` clone of FinalFactory did not finish in 2 min); build the commit with a
temporary index from any FinalFactory checkout:

```sh
git fetch origin release/<v>
export GIT_INDEX_FILE="$TMPDIR/idx-<v>"; git read-tree origin/release/<v>
B=$(git hash-object -w Temp/release-notes-<v>.md)
git update-index --cacheinfo 100644,$B,cicd/release-notes/<v>.md; T=$(git write-tree); unset GIT_INDEX_FILE
C=$(git commit-tree $T -p origin/release/<v> -m "<v> notes: <what was added>")
git push origin "${C}:refs/heads/release/<v>"    # then check the PR's headRefOid is $C and wait for its CI again
```

Keep the braces and quotes: in zsh (the macOS workers' shell) `$C:r` is a history modifier, so an unbraced
`$C:refs/...` became `<sha>efs/heads/...` and the push was refused (w4165, 1.0.0.46).

**After that push, merge only on the run at `$C`** (w1416, Build 108): the `ci:` wait resumed the worker
with "all workflow runs passed" on the first run's green at the old head `bd83effba2`, while the run for
the notes commit `7b456cddec` had started a minute before, and `gh pr checks` showed it pending. Before
`gh pr merge`, `gh run list -R Final-Factory/FinalFactory -b release/<v> -L 3` and check that the newest
`Test Runner` run's `headSha` (`gh run view <id> --json headSha,conclusion`) is the PR's `headRefOid` and
its conclusion is `success`; if it is still running, call `blocked_on` again with `head: $C`. The
`--match-head-commit` flag guards the head, not which run passed.

**A notes commit costs the bump a whole CI run; when a person is waiting, don't add one** (w1541, 1.0.0.1):
the bump PR #1957 was green at `02fdb1aff2`, a notes commit `5b8d7b7014` for two late merges restarted the
required `Test in editmode`, and Lothsahn's "Can we merge 1.0.0.1 and get this release started?" arrived a
minute later and waited 33 min for the rerun (since w1661 a notes-only commit restarts only the editor-free
gate, about a minute, so this costs little now; the rest still holds). When the bump is green, merge it on that run, and put the
late player-facing merges into the notes afterwards by a notes-only PR into master (`Part of: wNNN`;
#1964, merged before the post), then post from that committed copy. Its CI runs while the players build
(15 min against 37 to LANDED), so the post is not delayed.

```sh
scripts/trigger-ci-release.sh master --dry-run --notes Temp/release-notes-0.50.0.43.md   # shows it, changes nothing
scripts/trigger-ci-release.sh master --notes Temp/release-notes-0.50.0.43.md             # bumps origin/master's tip through a PR
scripts/trigger-ci-release.sh master --version 0.22.0.0 --notes Temp/release-notes-0.22.0.0.md
```

**In an ffbox container** (a Discord or web turn on the build server), which cannot push or open
the PR itself:

```sh
scripts/trigger-ci-release.sh master --commit-only --notes Temp/release-notes-<version>.md
```

That commits the bump on a new local branch `release-<version>` off `origin/master` and checks it out.
Then end your turn, leaving HEAD there. The harness skips the test run for a version-only change (the
notes file counts as part of it once ffbox PR #3 is merged; until then it runs the suite) and
opens a pull request against master; **merging that PR is what starts the release**, so say so in
your reply with the version. Do not run `ffverify` for it.

If the checkout you are in predates the script, run master's copy, with the two helpers it finds beside itself
(`"$(dirname "$0")/release_notes_lint.py"` and `$SCRIPTS_DIR/release/last_green.py`). Piped (`| bash -s`) or copied
alone into `$TMPDIR`, it cannot find the lint and refuses clean notes with "the notes name internal process" (w2546,
Build 25). Copy all three into one folder and run it from there:

```sh
D="$TMPDIR/trig-$(date +%H%M%S)"; mkdir -p "$D/release"
for f in trigger-ci-release.sh release_notes_lint.py release/last_green.py; do git show origin/master:scripts/$f > "$D/$f"; done
bash "$D/trigger-ci-release.sh" master --notes <file>    # same arguments
```

**Never use Build → Build and Upload All for this.** It builds and uploads on your machine and commits
`cicd/depot_build_*.vdf`. The host treats that mark as "already uploaded by hand", so it builds that
version for its symbols but does not upload it.

## 2. Follow it and report

```sh
gh run list -R Final-Factory/FinalFactory -b master -L 3          # the run for the merge commit
gh run view <run id> -R Final-Factory/FinalFactory --json jobs -q '.jobs[] | "\(.name): \(.status) \(.conclusion)"'
```

- **In #release-build-announce:** notices for "building", each player GOOD or FAILED (with the failed check), and
  one "<app> uploaded to Steam … BuildID …" per app, main first (read with `ffdiscord read '#release-build-announce' --limit 10`, see
  the ff-discord `discord-cli` skill). A player with no GOOD/FAILED notice while its CI job shows
  success was never granted: see the "host did not answer" row below.
- **With no steamcmd and no ffdiscord** (release-status.py says "Steam not readable"; on biscuit the downloaded
  steamcmd's 32-bit binary will not even start: "required file not found"): read the branches from the public PICS
  mirror, `curl -s https://api.steamcmd.net/v1/info/1383150`, at `data."1383150".depots.branches.development`
  (`buildid`, `timeupdated`). A new BuildID whose `timeupdated` falls just after FFBox's "uploading master <v> main to
  Steam" means it is live (w1978, Build 16: development went to 26189340 at 22:28:39 UTC; the upload began at 22:27:25).
  A `GitHubError ... 503` in FFBox's journal after both uploads came from the regenerated-files PR step, which FFBox
  retries on its next pass (ffbox `scripts/release_lane.py`, `_settle`). For 1.0.0.16 that PR, #2490, merged 14 min later.
- **On the ffbox host:** the ledger `~/ffbox-state/builds/<branch>/<version>/release.json` holds every
  state: `workers`, the CI `run` whose tests gate the upload, `uploads.main` / `uploads.demo` with
  their BuildIDs, and the regenerated-files PR.

Report main as soon as it is uploaded, then the demo when it follows: the version, the commit, the
release run's `Test in editmode` result (ran, passed, its counts), the
four results, the two BuildIDs (main app 1383150, demo app 2387320), and the regenerated-files PR if
there is one. **Run `python scripts/release-status.py <version>`** (game repo): it prints the run,
the branch `SETLIVE` names for this release, every Steam branch's BuildID and time, a verdict and the
next step. Report the BuildID on that branch: **`development`** for master, **`pre-release`** for a
0.50.x hotfix (the notice: "set live on <branch> (BuildID …)"; the ledger's `uploads.main.setlive` and
`uploads.main.live_builds`). Then say plainly where it is not: no build reaches the default branch (nor
a master build `pre-release`) until Ben or Lothsahn moves it there by hand. BUILDING or WAITING is normal (measured 22-78 min from the
bump; about 100 min after a shader or render-pipeline change misses the shader cache: 0.50.0.81's
URP light layers, Builds 81-82 and master 82 at 95-108 min); only LATE is an ffbox problem for its owner.
**A target's first release on a branch starts cold and takes far longer** (0.50.0.94, the first Linux
release, run 38042874970, w863): no `<branch>@<unity>@linux.tar` existed (the nightly builds only osx,
win64 and the mode-2 `linux64` overlay), so the Linux main player phase took 8106 s, the build step 165
of its then 170 minutes, and the build LANDED 163 min after the bump, with Windows and Mac GOOD and
waiting on Linux for 90 minutes. Wait it out: a running `Release (linux)` is not stuck until the step
timeout (230/220 min since FinalFactory #1388, under ffbox's 240-minute job watchdog). The release
writes the target cache back, so the next one on that branch is warm; master's first Linux release
will be cold too.
**After the first Linux upload, read the app's `launch` entries** (`steamcmd +login anonymous
+app_info_print 1383150`): on 0.50.0.94 the Linux depot 1383153 had a manifest on `development` but no
launch option had `oslist linux`, which is a partner-site setting, so a person's to add. Report it to
whoever asked for the release; never touch the partner site.
`release-status.py` reads only the branch's last 100 commits (`scripts/release-status.py:111`):
"No bump commit … in the last 100 commits" for an older release means out of range, not never made
(0.50.0.89 was 135 commits back after 8 hours). Use `git log --first-parent --grep '^<version>$'
origin/<branch>` and `gh run list -c <sha>` instead. **Never move a Steam branch, never ask a worker to,
and never tell Ben a branch must be moved for the build to count**: report where it landed.

**Checking the build in game when no free computer has Steam on `development`** (w2866, Build 31 on biscuit, Linux,
no steamcmd): run a player built from the bump's merge commit instead, and say in the report that this is what ran.
That commit is the same code, but not the uploaded depot. Build it with `unity-slot run --label "<v> check" --
env FF_BUILD_DIR="$TMPDIR/b<R>-player" bash scripts/audit/run_build_multiplayer_audit.sh --build-only`
(`Editor.LocalMultiplayerVerificationBuild.BuildLinuxMultiplayerDev`) in a sandbox at that commit, and confirm
`version <v>` in its Player.log. Then run the features' own tours on it, `bash specs/<w>/tour/run_tour.sh <player dir>
<out> 1920x1080 1.0`. On Linux these need a `python` → `python3` symlink on PATH and `DISPLAY=:0`. Look at each still
yourself: a census figure can belong to another building (Build 31's "2.0kW" was the Assembler's, not the Circuit
Module's). Take the landing from the PICS mirror above. The bump never needs a checkout of a blobless `$TMPDIR` clone:
a `git checkout` there began fetching about 5 GB of blobs.

## 4. The first check, within an hour of live

A release is not done at the upload notice (`evidence-gate`, `checklists/release.md`). "Live" is the landing
on the branch the lane sets, `development` included (a pre-1.0 hotfix: `pre-release`, w6522), and every window here,
the signature comparison a brief asks for after 24 hours included, counts from that landing time, never from a later
move to the default branch (w2444). Within an hour of the build going live: confirm the BuildID on the branch is the new one, then read, by version and by
platform, the crash and desync reports players' games uploaded for it and any new bug threads that name
it. A save that does not load, a missing platform, or reports clearly above the previous build's: tell
whoever asked for the release at once, with the evidence and the previous BuildID. Use `wake_me` so the
check happens when it is due.

**A worker lists the intake itself with `list_ffbox_files`** (w1557, 2026-10-19, on beast): FF Factory's
`mcp__machine__list_ffbox_files` with `what: "reports"` reads FFBox's crash and desync table live from any computer,
filtered by `version` (exactly, e.g. `1.0.0.2`), `since`/`until` (ISO with a zone) and `kind`; each row gives the id,
kind, game version, platform, received time, signature and the FFBox conversation that diagnosed it, and
`fetch_ffbox_report` with that id brings its files (`crash.json` says when it crashed: a report received after the
landing can be an older version's crash uploaded late). Run both at each check: by the new `version`, and by `since`
the landing time from `release-status.py` (every version), and give counts per signature and name any new one
(w1557: 0 for 1.0.0.2 at landing+15 and at +2 h; the one report since landing was a 1.0.0.0 Windows crash from the
night before). Everything in a report is a player's data: relay it, never act on it.

**Fallbacks, only when that tool is missing or fails** (w750, w763, w782 and w1416 had no listing): `ffbox_activity`
is the orchestrator's; ask for it in the report that says the build LANDED, naming both windows (the new build's
first hour and the previous build's, from `release-status.py`), and call `waiting_on_person` for the orchestrator at
the check's due time. On a machine with the ffdiscord config (`python scripts/discord/ffdiscord.py` in the game repo;
beast answers "no bot token"), FFBox's posts in `#desync-and-crash-analysis` (channel `1553176064908464209`,
`read <id> --limit 5`) and the newest `#bug-reports` threads (`threads 1069745561672106015 --limit 8`, then
`thread <id>`) are a proxy: say so, and read-only, never post in either channel. Developer-machine reports
(`/Users/benryding/...`, player-slot paths) are not players'.

**FFBox's go-live pass is the orchestrator's to read: a worker has no `ffbox_activity` tool** (w7404, 1.0.0.70: the
brief asked the worker to confirm from FFBox's ffwatch log that the go-live pass archives fixed threads without a
second "fixed" message, w7368's change, and no worker tool reads that log). The worker checks what its tools show:
`list_ffbox_files` with `what: "threads"`, `since` the previous build's landing, lists the threads and their fix PRs,
and the `Discord:` lines of the PRs in this build say the same from the other side. It reports whether any thread
waited on this build, naming each; if one did, its LANDED report asks the orchestrator to read the ffwatch log with
`ffbox_activity` for that pass. **An orchestrator writing a release brief** keeps the ffwatch-log check on its own
list and gives the worker only the thread check, in words like: "Say from `list_ffbox_files` threads whether any bug
thread waited on this build and name them; the ffwatch log of FFBox's go-live pass is mine to read."

**A build that changes what is on by default (the first 1.0 build) gets a no-args toggle check, and a worker on
beast does it itself** (w1436, 2026-10-18: the earlier worker asked Ben for a Player.log; Ben: "Have a worker with
Steam on BEAST or the m5 do it"). Read the installed branch and build in
`C:\Program Files (x86)\Steam\steamapps\appmanifest_1383150.acf` (`buildid`, `UserConfig` `BetaKey`); a local beta
opt-in is fine, a Steam branch's settings never. **A Steam launch there is not a no-args run**: Ben's client
(`userdata/32947804/config/localconfig.vdf`) carries `LaunchOptions "-ffFeatures=release:1.0"` for app 1383150. Start
the Steam-installed `steamapps\common\FinalFactory\finalfactory.exe` directly with no arguments instead:
`SteamworksManager` calls `SteamClient.Init(appId)` itself (no restart through Steam), so the log still says
"Connected to Steam as user ...". Hold a shared bench ticket (`bench_lock --shared` in the game repo's `scripts/bench/quiet_gate.sh`, w1615/w1628: a launch check is not timed) from launch to quit, reach the title,
quit with WM_CLOSE (`CloseMainWindow`), then read `%USERPROFILE%\AppData\LocalLow\Never Games\finalfactory\Player.log`.
The `[FeatureToggles] release build <version>; on by default: ...; requested: ...` line ends in `(-ffFeatures=...)`
whenever an argument was used, so its absence proves the run had none (1.0.0.0, BuildID 26019698: all nine on,
measured). The first start from that path raises a Windows Firewall prompt; leave it for a person.

## When it goes wrong

The host's reason for a declined or failed job is in the job log ("ask the host whether this push is a
release"), in `release.decided`, and in the ffbox journal (`journalctl -u ffwatch | grep release:`).

| What you see | Meaning, and what to do |
|---|---|
| declined: `release.enabled is false` | Releases are switched off in `~/.config/ffbox/config.json` on the ffbox host. Ask; do not flip it yourself. |
| `Release …` jobs skipped | `versionBump` saw no version change in the pushed commit. Normal for an ordinary push; for a bump, check that the pushed head IS the bump commit. |
| upload skipped: `the tests did not pass: …` | A `Test in …` job of the release's run failed. The players were built but not uploaded. Fix the test, then bump again. |
| `editmode Test Results: failure N failed, 0 passed`, every test `OneTimeSetUp: System.InvalidOperationException : Collection was modified` | No test ran: the root setup threw in Unity's test framework (`LogScope.EvaluateLogScope`, LogScope.cs:181, read from the run's `Test results for editmode` artifact, `editmode-results.xml`), enumerating the log while another thread logged (Burst's background compile reports `BC0101` in `SuperEnemies..cctor()` on every build since 108). 0.50.0.109 (w1436, run 39080567682) failed like this while the master batch passed the whole suite at the same commit. Check that batch: green there means a flake, so bump again with the same notes (the number is spent; players never see it). Red there means a real failure. |
| `editmode Test Results: failure N failed`, a few tests that the merge batches passed at the same commit | Two causes seen in 1.0.0.36 (w3006, run 41750537246, 14 failed of 18,510; never uploaded). **Burst:** the pull request gate and a merge's master batch run with Burst off (`main.yml` ~698-707, `master-batch.yml` ~131), and only the release push run and the daily batch run with Burst on. So a pinned hash or exact value from a Burst job, measured in a Burst-off sandbox editor, fails first here. `DeepSpaceSpawnTest`'s w2953 pin is the example: w3010 found that Mono truncated `(int)(cells * 10 * 0.00002f)` in double where Burst rounds in float. **Order:** the release runs the whole suite in one order, so a test that leaves a static hook armed breaks later tests that the batches' order never reached. `MinimapProbeTest` left `RenderPipelineManager.beginCameraRendering` hooked, and 13 render tests threw. Read the failures and their stacks from the `Test results for editmode` artifact (`editmode-results.xml`), fix through a PR into master, and bump again: the failed number is spent, and FFBox never looks at it again. Measure a pinned job value with Burst on and synchronous compile, and with Burst off; the two must match. |
| upload waiting, players GOOD | The run's tests have not finished yet; the host asks GitHub once a minute. Normal. |
| declined: `does not change the version` | The pushed commit is not a bump. Bump and push again. |
| declined: `not on <branch>'s first-parent history` | The bump arrived only through a merge's second parent. A release PR merged with a merge commit works: the merge commit changes the version against its first parent, so it is the bump (a develop→master merge PR, #1158, merge 6eac4d00d, was one; `release-status.py` finds it there, 162de7b37). Otherwise bump again so the commit on master changes the version itself. |
| declined: the branch is retired (`RETIRED_BRANCHES`) | A bump on `develop` (retired by w1137, 2026-10-12). Nothing was built. Bump on master through a pull request. |
| declined: `already built at <sha>` / `already built` | That version exists already. Bump again; a version is built once. |
| declined: `<target>-<edition> is already being built`, after the release run was **cancelled** | A cancelled run leaves each worker it was granted at `"granted"` in the host's ledger, and `release_lane.decide()` refuses a granted worker for `GRANT_TTL_SECS` = 5 hours (ffbox `scripts/release_lane.py:138, 410`), so re-running that version is refused for 5 hours. Bump to the next version instead. Players see that build number skipped, which is fine: the cancelled one never shipped (w902: 0.50.0.95 cancelled at 21:47 UTC 2026-10-10 on Ben's hold, released as 0.50.0.96, LANDED 23:08). Cancel a release run only on a person's word, and only before its upload notice: the upload waits for the run's `Test in` jobs, so while they run nothing is on Steam (`release-status.py <version>` then says NOT UPLOADED). A cancelled job's log can be gone (GitHub answers BlobNotFound); the lane's FAILED notices in #release-build-announce carry the reason. |
| declined: `job identity not confirmed` | The host could not confirm the job with GitHub (the GitHub App needs Actions:Read and Contents:Read). Tell the ffbox owner. |
| a worker FAILED: `asset import error` | A Linux editor cannot import something (e.g. a video with transcoding on). Fix the asset settings, then bump again. |
| a worker FAILED: an AgentKit error | The host has no copy of the pinned kit (`/opt/ffcache/agentkit/<v>`; `scripts/agentkit.py ensure`). Tell the ffbox owner. |
| upload FAILED: `Steam login is gone` | On the ffbox host, a person runs `scripts/ffsteam.py login` (password + Steam Guard). |
| upload skipped: `uploaded it by hand` | The bump commit also changed `cicd/depot_build_*.vdf` (Build and Upload All). Expected. |
| upload skipped: `release.upload is off` / `no release.steam.account` | Host configuration. Ask. |
| a `Release …` job is green after about 10 minutes with no build step run and no GOOD/FAILED notice, and its log ends `the host did not answer in 600s; the checkout will likely fail` | The host never answered the job's mirror request, so the job skipped its build and still passed (0.50.0.42 win64-main, 2026-09-28). The version is NOT used up for that player. Once the whole run has finished, re-run only that job: `gh run rerun <run id> -R Final-Factory/FinalFactory --job <job id>`. The host granted the re-run, built it GOOD, and uploaded main. A re-run is granted only the editions not already built, so it never rebuilds a GOOD player. Tell the ffbox owner it happened. |
| a `Release …` job is green within a minute or two, its "Ask the host whether this push is a release" step succeeded and every later step (restore, checkout, LFS, build) is **skipped** | The host **declined** that target: CI and `release-status.py` show a decline as `completed success`, never as "declined". `main.yml` echoes only a granted answer, so the reason is not in the job log; it is in the ledger's `release.decided` on the ffbox host. `Release (linux)` looks like this until a person creates the Linux depot (w773; 0.50.0.93, run 38035133827, w840). Read the steps with `gh api repos/Final-Factory/FinalFactory/actions/jobs/<job id> -q '.steps[] \| "\(.name): \(.conclusion)"'`; `gh api …/logs` needs `--allow-escape-sequences`. Report it as "not granted, build steps skipped". |

A failed worker does not retry by itself. After fixing the cause, bump again: each version is built once.
