---
name: ci-release
description: "Use when Ben or Lothsahn asks for a build in any words (\"push a new dev build\", \"a build for the testers\", \"cut a release\"): release notes, version bump (FFVersion.cs + bundleVersion), CI on ffbox through the Windows/Mac main+demo builds, tests and Steam uploads, then the patch notes as Max in #dev-patch-notes. Done only when live on its Steam branch AND the notes are posted (scripts/release-status.py). \"A quick release\" or \"an urgent release\" is BEAST's, else LothDesktop's, lane (urgent-release.md). Never start it on your own initiative or as a side step of other work."
---

# Trigger a CI release (a version bump merged into master)

> **TWO LANES (w1639; lothsahn, 2026-10-20: "Release builds should be handed by ffbox. We should update the version and
> just let ffbox build it. But that can take up to 90m because ffbox is slow. If we need an urgent build, we should be
> able to ask beast or Lothdesktop to build it for us ... Then Ben and I can ask for a release (ffbox) or a quick or urgent
> release (beast, if offline, LothDesktop)").**
>
> - **"A release"** (any words without "quick" or "urgent"): this file. FFBox builds, uploads and sets development live;
>   no FF Factory computer builds it, and an FF Factory worker takes no `build_plan` for it. After the merge, `wake_me` 40
>   minutes and end the turn (FFBox lands 22 to 78 minutes after the bump, median 36), so no sandbox waits on FFBox.
>   First the person picks **A or B** on the same card as an urgent release (w1656; lothsahn: "A normal release should
>   also provide the option of starting from the last fully green commit"): section 1, "A or B first". A release asked
  for after work items has no card: it waits for them and bumps on master's tip (w2536; section 1).
> - **"A quick release" / "an urgent release"** from Ben or Lothsahn: **`urgent-release.md`** beside this file. The bump
>   carries `cicd/release-lane.json` (`trigger-ci-release.sh --urgent beast`), FFBox declines it, and BEAST (else
>   LothDesktop when BEAST is offline) builds it with FFBox's own scripts after FF Factory clears it, uploads it and sets
>   development live. Never pre-release or default. First the person picks **A or B** on one card from
>   `scripts/release/last_green.py` (B: build now from the last fully green commit; A: bump on master's tip), the build
>   waits for no one and runs in that computer's slot1, its Library kept warm (w1668: `build_plan start` moves the
>   worker there), and the worker follows it every 2 to 3 minutes (w1656; urgent-release.md sections 0, 1 and 3).
> - Both: the notes first, the patch-notes post as Max in #dev-patch-notes once live as the last step (section 3).

> **WHERE A RELEASE LANDS (ffbox `scripts/release_lane.py`, `SETLIVE`).** Read it there, or run
> `python scripts/release-status.py [<version>]` in the game repo, which reads it from ffbox and the
> branches from Steam. Never from memory.
>
> ```python
> SETLIVE = {("master", "main"): ("development",), ("pre-1.0", "main"): ("pre-release",)}
> SETLIVE_VERSIONS = {"pre-release": "0.50."}
> RETIRED_BRANCHES = ("develop",)
> ```
>
> (ffbox commit 8fbb8d5, 2026-10-12, w1137: Ben, "i want to get off develop as a branch and do
> everything off master ... keep development steam branch at the tip of master until we are ready to
> release a batch of updates into main"; Lothsahn, "Let's just have steam development branch track
> master and have pre-release and default be manual tags". ffbox e42c3c7, 2026-11-27, w6522: lothsahn, "The last .50
> release didn't set the pre-release tag. Can it set that whenever a .50 release is made?")
>
> - **A version bump merged into master IS a dev build:** ffbox builds it and sets the **main** app live
>   on **`development`**, automatically, as it uploads. `development` tracks the tip of master.
> - **develop is retired** (locked read-only on GitHub). A bump on develop is declined and builds
>   nothing.
> - **A version bump merged into `pre-1.0` sets its main app live on `pre-release`**, as it uploads, only for a
>   0.50.x version (`SETLIVE_VERSIONS`: a 1.0 build never goes onto pre-release). A failed or skipped upload
>   leaves pre-release where it was, and FFBox's notice in #release-build-announce says so. The urgent lane
>   sets the same for an urgent 0.50.x release since w6534 (`urgent-release.md`).
> - **The default (public) branch is set by nothing.** A release to players is Ben or Lothsahn moving the
>   default by hand on the partner site. An agent never sets, moves or plans a Steam branch, and never
>   proposes it while `release-status.py` says BUILDING or WAITING.
> - **Never:** the demo app is set live nowhere; ffbox never sets the default branch, nor a master (1.0)
>   release on `pre-release`.
> - **pre-1.0 is the production hotfix line until 1.0 ships** (w1436, Ben 2026-10-17: "any bug fixes that are
>   essential will be cherry picked to the pre 1.0 branch in the mean time for hot fixes"). A bump merged into
>   `pre-1.0` (0.50.0.R) builds and uploads both apps and sets main live on `pre-release` (w6522); master is
>   the 1.0 line (1.0.0.R, every 1.0 toggle on by default), its first bump after the cut 1.0.0.0. Fixes land on
>   master first. **Only a hang, crash or desync fix gets a cherry-pick PR into pre-1.0 by default** (unless the port
>   is high risk: say so instead); anything else goes there only when the request names 0.50 or pre-1.0, and
>   otherwise stays on master with no cherry-pick (lothsahn, 2026-11-27, w6507: ".50 is for hangs, crashes, and
>   desyncs and specifically requested features and fixes"). The whole route, numbers and notes:
>   `pre-1.0-hotfix.md` beside this file.
> - **Timing, measured** (CI run start to the branch moving, 0.50.0.57 to .67, nine uploads): 22 to
>   78 min, median 36; after the Release jobs ended, -7 to +43 min (main uploads before the demo is
>   built). `release-status.py` calls it LATE only past 60 min after the Release jobs end.
>
> **ffbox CI is THE way to build releases, and it is expected to work** (Lothsahn, 2026-09-28). The
> manual M5 procedure, `mp-beta-deploy`, is a last-resort fallback: only when ffbox CI is actually
> down, and only with Ben's OK. A failed player is not "ffbox down": get the reason from the job log,
> report it, and fix it here (re-run the job or bump again); never switch to `mp-beta-deploy` on your own.
>
> **FFBOX BUILDS AGAIN; THE M5 MANUAL BUILD IS HISTORY** (lothsahn, 2026-10-20, w1639: "Release builds should be
> handed by ffbox. We should update the version and just let ffbox build it"). That is the "FFBox builds again" that
> Ben's w930 rule waited for (Ben, 2026-10-10: "for the next build, please just do the process on my m5 ... ffbox is
> having issues with build speed so we are going to manually use my m5 for builds for a couple days"). A dev build is
> now a normal bump (section 1), and an urgent one is `urgent-release.md`. `references/manual-build.md` (the m5
> route of Builds 97 and 99, and `mp-beta-deploy`) is for an m5 build asked for by name, and the last resort
> when FFBox CI is down and Ben has OK'd it.
>
> History: the 0.50.0.36/.37/.39 Mac players failed with "Disk full" on the `ffghr-loth2400-*`
> runners (2026-09-27). Lothsahn fixed it in ffbox (the nightly cache rebuild, FinalFactory #651, and
> more); it is resolved, not a risk to watch for (0.50.0.42's Mac players built GOOD).

**Only when Ben or Lothsahn asks** (plain English is enough). A release uploads builds other people
download, so never start one yourself; if you think one is due, say so and wait.

**Major new content waits for the person's go-live moment** (Ben, 2026-10-18, w1453: "Wait I don't want 1.0 on
development yet" / "You should have asked me I need to do a steam event and stuff"). Before a build that makes
major new content live on any Steam branch (1.0, a feature toggle on by default through
`FeatureToggles.OnByDefault` or shipped in the range, an open beta), stop and ask the person for the moment it
goes live (`waiting_on_person`), and bump only on their go for this build. That holds even when an agreed plan
says the content goes there: 1.0.0.0 went live on `development` (BuildID 26019698) because w1436's plan said
master = 1.0 on development, and nobody asked when. Routine hotfix builds don't need it. Lesson:
evidence-gate `lessons/ask-before-content-goes-live.md`; checklist `release.md` item 1b.

## 1. Start it: one command

The game repo's `scripts/trigger-ci-release.sh` makes the bump (master is protected: PR plus green CI, no
direct push, so the script ships it as a pull request): the `FinalFactoryVersion` line in
`FFVersion.cs`, the `ReleasedUtc` line under it (the bump's time in UTC, which the main menu shows
beside the version, w395) and `bundleVersion` in `ProjectSettings.asset`, committed alone with the
version as the message. With `--notes FILE` it adds that file as `cicd/release-notes/<version>.md` in the same
commit. The Unity editor's **Build → Trigger CI Release** runs the same script (without notes, so its
Steam description is only the version: prefer the command line).

**Where you can push** (a session on a dev machine, or on the ffbox host itself; `gh auth status`),
from any FinalFactory clone, on any branch, with any uncommitted work. The script builds the commit
on origin/master's tip without touching your checkout, pushes it on a branch `release/<version>`, opens
a pull request into master and prints the merge command. Wait for that PR's checks (an FF Factory
worker: `blocked_on` with `prs: ["ci:Final-Factory/FinalFactory#<n>"]`), then merge it. **In an FF Factory worker,
not with `ff-pr merge`**: it merges only the PR of the checkout's own branch, and the bump's branch is
`release/<version>`, so it refuses (w7404, 1.0.0.70: "is not this branch's pull request: its head branch is
release/1.0.0.70, and this checkout is on sandbox/slot1-w7404. ff-pr merge merges only your own (w5549)"). A vault token
cannot read checks and the guard refuses `gh pr checks` (w2015), so merge in two steps:
1. `gh run list -R Final-Factory/FinalFactory -b release/<version> -L 3 --json headSha,conclusion,name,status`: the
   newest Test Runner run is `completed`/`success` and its `headSha` is the PR's head
   (`gh pr view <n> -R Final-Factory/FinalFactory --json headRefOid -q .headRefOid`);
2. `gh pr merge <n> -R Final-Factory/FinalFactory --merge --match-head-commit <that head>` (a push after the run
   moves the head, and the merge then refuses instead of shipping an untested commit).
   Run `pr_evidence.py` as its own command first and read `PASS` before this one; never chain them
   (w9979, 1.0.0.76: `pr_evidence.py ... | tail -3 && gh pr merge ...` merged #4865 on a FAIL, since `tail` exits 0;
   that FAIL was only a stale script copy and the released one then passed, but a real FAIL would have shipped).

The `Request:` line and `## Evidence` section below still go on the bump PR first: the ledger links the PR to
the request by that line, and the section is the PR's record (`pr_evidence.py` checks it; run it yourself before step 2). With a token that can read checks
(a dev machine), the printed `gh pr checks <n> && gh pr merge <n> --merge --match-head-commit <sha>` does the same. **The merge commit on master is
the release** (it changes `FFVersion.cs` against its first parent), so the build starts when the PR
merges, not when the branch is pushed.

**A fresh clone in `$TMPDIR` needs a git identity first** (w2274, Build 19, biscuit): with none set, the script
fails late with "Author identity unknown", then a misleading `fatal: invalid refspec '<old version>:refs/heads/release/'`,
and pushes nothing. Before running it, `git config user.name "Final Factory"` and
`git config user.email 481770+bryding@users.noreply.github.com` in that clone (the sandbox's own identity). On Linux
workers the game repo's Python scripts run as `python3` (there is no `python`).

**A or B first, on every release** (w1656; lothsahn, 2026-10-21: "A normal release should also provide the option of
starting from the last fully green commit"). Unless the person already said which, run
`python scripts/release/last_green.py` in the game repo and bring its two lines, with the real sha and count, as one
question (an FF Factory worker: `waiting_on_person`; B recommended): "Build now from the last fully green commit `<sha>`
(B: skips the N merges since it)" or "Bump on master's tip (A: ships N merges that only had gate tests)". When it says B
is not offered (master's tip is itself green, or the green commit is older than master's latest release), A goes with
no card.

**A release after work items has no card** (w2536; lothsahn, 2026-10-29: "If someone asks for a release after a
workitem or set of work items, always build off the tip when those work items merge."; why: "Because they need to have
those there.": an older green commit, B, can leave the requested work items out of the release). When a release is
requested to follow one or more work items ("release when w1 and w2 are done"), there is no A-or-B card: the release
request is blocked on those items (`blocked_on` with their pull requests), and once they have merged it bumps on
master's tip (A). If one of those items closes without a merged change, the person is asked (`waiting_on_person`)
before the release goes ahead. Every other release request keeps the A-or-B card as above (evidence-gate lesson
`a-release-is-done-when-its-notes-are-posted.md`, "A release after work items has no A-or-B card").

**B** is `scripts/trigger-ci-release.sh --from green --request wNNN --notes <file>` (no `--urgent`): the bump
is made on the green commit, `cicd/release-lane.json` says `{"lane": "ffbox", "from": <sha>}`, FFBox grants it as any
bump, and main.yml's versionBump (`scripts/release/release_built.py`) makes the Release jobs build the merge's second
parent, the green commit plus the bump, not master's tip. **Merge a B bump with `gh pr merge --merge`, as it is**: never
squash or rebase it, never merge master into it (versionBump then fails and nothing is built). `release-status.py`
prints `Built from: <sha>` for it. The game repo's `Documentation/Release-Lanes.md`, "A or B".

**Before the merge, give the bump PR a `Request:` line and an `## Evidence` section** (w3047, 1.0.0.38, PR #3188):
`ff-pr merge` runs `pr_evidence.py` on every FinalFactory PR since w3088 and refused the bump three times, first for no
`## Evidence`, then for no `Kind:` and no `Not verified:` line, and because `FFVersion.cs` counts as simulation code.
`trigger-ci-release.sh --request wNNN` did not write a `Request:` line into the body either. Append this to the body
(`gh pr view <n> --json body -q .body > f`, add, `gh api -X PATCH repos/Final-Factory/FinalFactory/pulls/<n> -F body=@f`;
`gh pr edit` exits 1 on the Projects (classic) deprecation, w4501), filled in:

```markdown
Request: wNNN

## 3. Patch notes: the required last step

**Every requested release ends with its patch notes posted in #dev-patch-notes** (Lothsahn,
2026-10-03: "any time a release is requested, you should always post the #dev-patch-notes after the
build is complete and uploaded"). A release is **done only when both** are true:

- [ ] **Live on its Steam branch**: `python scripts/release-status.py <version>` says LANDED, on
  `development` for master, `pre-release` for a 0.50.x pre-1.0 hotfix (w6522, and from the urgent lane w6534; a hotfix
  bumped before 2026-11-27 sets nothing live: once it says BUILT).
- [ ] **The notes post at that landing, never later** (w2444): not when someone moves the build to the default
  branch (or a master build to `pre-release`), and never after a question about which branch. A person's branch choice is not a step of the
  release: don't ask it, don't offer "leave it on development" as an answer that means no notes, and post even when
  the brief says "once live on default" (lothsahn, 2026-10-28, on 1.0 Build 22: "It's a dev build but you still upload
  the patch notes. Why did you suddenly decide not to update patch notes for development builds. We've done that for
  ages"; on 0.50 Build 113: "Add the patch notes now. I'll update it later. Close the workitem").
- [ ] **Notes posted once, as Max, in #dev-patch-notes** (channel `1072387196927094845`): the body of
  the release's `cicd/release-notes/<version>.md` (everything after its first two lines),
  player-facing, no internal ids, no branches, dev flow, CI, merge queue or agents (`release_notes_lint.py`
  exits 0 on the committed copy, w1190, and `release_notes_check.py` exits 0 too: no line about a change behind a
  feature toggle, w1242), never with @everyone; the message link is in the release report.

The procedure, the exact format with a template, and the 403 rule are in **`patch-notes.md`** beside
this file; follow it as written. Check the main upload notice's desc too if you can see it (the
ledger's `desc`). A release bumped without notes (the Build menu) still gets them: write them from
the commits then, and add the file to master afterwards (a pull request) for the record.

**Post with `mcp__machine__post_as_max` from any machine** (w901, Lothsahn, 2026-10-10: "workers can
request FFBox send a discord message"). FFBox holds the Discord bot and posts for you, so no machine
needs the ffdiscord config or a token: channel `dev_patch_notes`, `file` the committed notes copy with
`skip_lines: 2`, `key` the version. It answers the message link. The exact call is in `patch-notes.md`
section 4. A repeat with the same key answers the first link and posts nothing, so a retry (or a
second worker) is safe. FFBox refuses a mention, a secret, more than 2000 characters, or more than 12
posts an hour, and says which. Nothing to check before the bump.

If the tool does not exist in your session (a portal that has not been updated since 2026-10-10), the
old way still works on a machine with the ffdiscord config (LothDesktop): `ffdiscord post`, as
`patch-notes.md` shows. If neither is possible, the release is **not done**: report "live on <branch>
(BuildID …), patch notes NOT posted: <what the tool said>", with the notes file's path, and leave the
posting step open. Never finish a release report without one of the two: the message link, or that
open step.

**A request chained after this release starts from that report, not from your DONE** (w3289, lothsahn: "Please fix
that so that when we chain releases in the future you don't wait like this"). End the turn that has the build live and
the notes posted with a report that says both, even while an after-check (the 24-hour look at player reports) keeps
your request open, and give it a line `For wNNN: <version> live on <branch>, notes posted: <link>` for every request
FF Factory told you waits on your report. w3246 (the pre-1.0 release) waited a day behind w3245 (1.0.0.40) because
w3245's live-with-notes report had no `For w3246:` line.

## Reference files (read before starting a release or when a step fails)

- [references/release-details-and-recovery.md](references/release-details-and-recovery.md): **Read for full release preconditions, release-note drafting, evidence table, status polling (`release-status.py`), post-live 1-hour check, and failure recovery** (sections 0, 0.5, 2, 4, Evidence, How it works, When it goes wrong).
