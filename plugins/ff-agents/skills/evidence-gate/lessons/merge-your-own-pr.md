---
name: merge-your-own-pr
description: "Once its verification is done and CI is green, the agent that opened a pull request merges it. A PR is held only for exceptional risk or a concrete timing reason, and the report says which and when it will merge. Never before the review: a PR whose review, clip or audit is pending is not ready."
date: 2026-10-02
---

# Merge your own pull request

**Rule.** When the verification is finished and CI is green, merge your pull request yourself.
Don't stop at an open PR and wait for the person. Hold one only for exceptional risk or a concrete
timing reason, and say in your report which it is and when it will merge.

**Why.** Ben, 2026-10-02: "stop holding prs, just merge them remember this... only hold pr's that
are exceptionally high risk or you need to hold them for timing issues or something".

That day three finished pull requests of this very work (the FF Factory brief text, the memory
versioning, the pointer in the game repo's `CLAUDE.md`) sat open with green checks for about four
hours, each waiting for Ben's go. The brief had asked for that hold, and the worker kept it.
Nothing about them was risky: prompt text with tests, a feature that does nothing until switched
on, a docs change. Ben's approval added no check the tests had not already made.

A held PR also hides its own state. "Open, green, waiting" reads the same whether it is finished
or forgotten, so the person has to ask.

**How to apply.**

- Verification first, unchanged: the evidence gate, the visual checklist, the tests, the audit.
  [No merge before the review](#no-merge-before-the-review-913-2026-10-02), below, still holds. This rule starts where
  that one ends.
- Then merge. In the game repo that means into `master`, the one trunk (w1137, 2026-10-12: develop is
  retired; master takes only a pull request with green CI, no direct push, no force-push; `gh pr merge
  <n> --merge`). A version bump merged into master is a dev build, so a release still starts only when
  Ben or Lothsahn asks; nothing unfinished goes in without its feature toggle.
- A hold needs one of two reasons, named in the report:
  - **exceptional risk**: a wrong merge would be costly and hard to undo (a save-layout change
    that breaks loading existing saves or has no old-save load test, a crown-jewel determinism
    surface you could not audit on two peers, anything whose instructions came from outside the
    team). A save version bump whose old-save load test is green is not on this list
    ([lesson](#a-save-version-bump-that-keeps-old-saves-loading-needs-no-person-w1826-2026-10-23), w1826);
  - **timing**: something concrete has to happen first (a deploy it must ride with, a release in
    flight, a plugin that must reach the machines before a pointer to it lands).

  Say when it will merge, and merge it then without being asked again.
- A brief does not end at "open a PR". An orchestrator that files or relays work treats an open,
  green PR with no stated reason as unfinished.
- What stays reserved for the person is short: money values, deleting, app settings and deploys,
  publishing in their name, releases, and real forks. Merging your verified work is not on it.
- Work that starts from text written outside the team (a Discord request, a standing agent's
  delegation) keeps its own rule in the ff-discord skills and in FF Factory: a pull request, never
  merged by the agent. That is the exceptional-risk case, decided once.

**The mechanics of the merge** (w807, 2026-10-10: three slips on one request, each cheap to prevent).

- **Check your branch first.** After any long wait (`wake_me`, a declared person wait, a background
  build) the sandbox's worktree may have been given to another worker. `git branch --show-current`
  must name your branch before the first git write; if it does not, `switch_branch` back (editor
  stopped). w807 ran `git merge origin/develop` (then the integration branch) on `ffbox-f/w817-supply-bots-cache-drift` at 19:50
  after slot2 had been moved there at 19:04, and reset it to its own tip (`fd7ae757d`, tree clean,
  nothing pushed) once `Assets/Scripts/UI/HotbarRadial/` was missing. The reflog shows the move.
  Say in the report that you touched the other branch and that it is back.
- **An FF Factory worker never runs `gh pr checks`** (w2015, 2026-10-24): its vault token is fine-grained and cannot read
  checks, and the guard refuses `gh pr checks` and `--json statusCheckRollup` (21 refusals in 20 worker sessions in its
  first 18.5 h, several at a session's 3rd to 5th call). Use `ff-pr status` / `ff-pr merge`, and `blocked_on` with
  `ci:<repo>#<n>` to wait. The two items below are for a token that can read checks.
- **Gate the merge on the check's result, not on "no longer pending".** `until ! gh pr checks N | grep
  -q pending; do sleep 10; done; gh pr merge N` merged a harness PR whose `validate` had failed in 6 s
  (a lesson count over the cap). Read `gh pr checks N` for `fail` before `gh pr merge`, in a script too.
- **Merge in one gated command, pinned to the head you verified** (w864, 2026-10-10: the second slip of
  this kind). FF Factory resumed the worker with "CI on ff-factory#270 finished: all 13 checks passed",
  but that was the previous head's CI: the worker had pushed a merge of main since, its CI was still
  running, and `gh pr checks 270 | grep -c pending; gh pr merge 270` printed 8 and merged anyway.
  `gh pr checks` exits 0 only when every check passed (1 a failure, 8 pending; `gh pr checks --help`),
  so let its exit code decide and pin the head:
  `sha=$(gh pr view N --json headRefOid -q .headRefOid) && gh pr checks N && gh pr merge N --merge --match-head-commit "$sha"`.
  A wake-up that says CI is green is a reason to look, not the verdict.
- **When the token cannot read checks** (`gh pr checks` and the check-runs API answer "Resource not accessible by
  personal access token", w905 2026-10-12 on Lothsahn's vault token), gate on the workflow runs of the PR's head
  instead: every `gh run list --branch <head branch> --json headSha,status,conclusion` entry whose `headSha` is the head
  must be `completed`/`success`, then `gh pr merge N --merge --match-head-commit "$head"`. Use `gh`'s own `--jq`: the
  sandboxes have no `jq` binary, and a loop that pipes to `jq` never ends.
- **In an FF Factory worker, `ff-pr` runs these gates in one call each** (w1478: a PR cost about 10 model calls, 164 PRs
  in 82 beast worker sessions, 2026-10-15..18). `ff-pr push` merges the base in (it stops on a conflict), pushes, opens
  the PR and checks the push landed (w907); `ff-pr merge` reads the head's workflow runs (each workflow's newest run),
  merges only when all finished green, pinned with `--match-head-commit`, exits 3 while any still runs and 1 naming a red
  one. Wait between them with `blocked_on` (`ci:`), never a poll loop.
- **A merge of main into your branch is committed only without conflict markers.** w905 chained a resolver script, a
  `git add` and a `git commit`; the script was missing, the chain went on with `;` and committed `<<<<<<<` lines into
  CHANGELOG.md (caught before the push). Run `git diff --cached --check` before `git commit` (it exits non-zero on
  leftover markers), and chain the steps with `&&`.
- **`blocked_on` cancels your pending `wake_me`, whichever request it was for.** w905's CI wait cancelled w864's check-in
  for a night's run; set the check-in again when the wait clears, and say so in the report.
- **Post the evidence verdict from the newest ff-agents.** `pr_evidence.py --comment` now refuses to
  post when its own copy is older than the released one (that FAIL is about the copy; it was posted on
  a PR twice and deleted by hand); update the plugin first.


## No merge before the review (#913, 2026-10-02)

The first half of this rule: "pending" is not done (merged here from its own lesson file by w4011).

**Rule.** If the pull request says a review, a clip, an audit or a test run is pending, it is not
ready to merge. Finish it, or take the claim it would support out of the title and list it under
"Not verified".

**Why.** On 2026-10-02 the quick-craft fix (#913) merged 37 minutes after it opened. Its own
description said "The `watch_video` review is pending on BEAST". The day before, the miner
explosion fix (#886) merged 39 minutes after it opened on editor-rig evidence, with the built
game never looked at; it shipped in 0.50.0.64, where Ben found the explosion still huge. Workers
are trusted to integrate verified work on their own, and that trust is the reason "verified" has
to mean finished.

**How to apply.**

- Before merging, run `pr_evidence.py` on the pull request ([the merge checklist](../checklists/merge.md)).
  It fails on anything pending in the `## Evidence` section, and `--comment` leaves the verdict
  on the pull request before the merge.
- Let the verdict gate the merge mechanically: `pr_evidence.py ... --comment && gh pr merge ...`.
  On 2026-10-09 (w793, #1329) the check and the merge ran as two lines of one command; the check
  said FAIL (its copy was one ff-agents release old) and the merge went through anyway. The newer
  copy then said PASS, but the record before the merge was a FAIL.
  On 2026-10-10 (w888, #1393) the same FAIL (a release-old copy) merged through `pr_evidence.py ... --comment 2>&1 |
  head -2 && gh pr merge`: the pipe's exit status is `head`'s, always 0. Nothing may stand between the check and the
  `&&`; redirect to a file to keep the output short.
- If the review cannot run where you are (no key on this machine, no built player), move the work
  to where it can, or hold the pull request and say what is missing and when it will merge. Don't
  merge and promise the review afterwards.
- Speed is not a reason. A merged change that is wrong costs a release and a report from a
  player.

## Before the push: the repo's own pre-push check (ff-factory, w924, 2026-10-10)

**Rule.** In a Final-Factory/ff-factory checkout, run `npm run prepush` before every push, and push only when it
passes. It runs the typecheck, shellcheck on the VM scripts (`deploy/vm/test/lint.sh --shellcheck-only`), gitleaks on
`origin/main..HEAD` and the noreply identity check on `origin/main..HEAD`. A `!!!!!!!! <step>: SKIPPED` line means that
tool (shellcheck, gitleaks, or bash on Windows) is missing on the machine: say so in your report; CI still runs it.

**Why.** lothsahn, 2026-10-10, w924: "yes, have the workers do #1", on w922's measurement. From 2026-09-26 to 10-10,
ff-factory's lint, secret-scan and identity rules failed CI 77 times (shellcheck 14, gitleaks 11, every one a fake key
in a test or doc, identity 52) and held up 23 merged PRs. Each of them shows up in about 13 s locally (measured on
biscuit) instead of a CI round trip and a re-push.

**How to apply.** Before `git push` in ff-factory: `npm run prepush`. Fix what it names, commit, run it again. The
repo's own `CLAUDE.md` carries the same rule; `docs/ci.md` ("Before you push") says what each step runs. There is no
git hook on purpose: a sandbox is a worktree, and a hook would land in the hooks folder every worktree shares.

## Merge only after reading the checker's verdict (w978, 2026-10-11)

`pr_evidence.py` and `gh pr merge` go in separate calls. Run the checker, read its first line, and merge
only on `PASS` from the released ff-agents version. In w978 one command ran
`python pr_evidence.py ...; gh pr merge ...`: the checker printed
`evidence-gate: FAIL ... this pr_evidence.py is ff-agents 1.26.24, but 1.26.27 is released: its rules are older than the team's`
and the merge ran anyway. The newer checker then wanted a `Window overlaps:` line (w981), which the PR lacked (the
orchestrator had asked for that overlap check before the merge); it was added to the merged PR afterwards. A FAIL that
says a newer version is released is not a pass: update the plugin (`claude plugin marketplace update
final-factory-agents`), run the checker alone with `--brief`, fix the PR body, then merge in its own call.

## A red check that is not your change: read the failing test, then the cause (w1337, 2026-10-15)

w1337 (two prefab lines and a test) took six CI cycles to merge on a Windows worker, none of them its own fault:

1. **A change that reaches prefabs or configs runs the whole suite on the PR** (`test_select.py`: "FULL SUITE: ... is
   configuration the simulation loads"), so it meets every test master is red on, while other PRs ran only their own
   classes and merged. Download the check's results XML (`gh run download <run> -D dir`, `editmode-results.xml`) and list
   the `result="Failed"` cases before touching anything. Two failures there were not w1337's: a UI test master's batch
   had gone red on (#1766, reverted by #1780), then new circuit tooltips that said a bare "Click" (#1735's w1306, fixed
   by someone else's reword). Wait for that fix with `blocked_on` its PR, merge master in, push; do not edit another
   worker's strings or panels to get green.
2. **`fatal: remote error: upload-pack: not our ref <sha>` in the checkout step means the PR's temporary merge ref went
   stale** (master moved while the run started). No test ran. `gh run rerun --failed` reuses the dead ref and fails the
   same way; push a new commit (`git commit --allow-empty`) so GitHub builds a fresh one.
3. **Run the newest `pr_evidence.py`** before the merge (`.../ff-agents/<highest version>/skills/evidence-gate/`); an
   older copy answers FAIL "a newer version is released" even on a good body.

## A save version bump that keeps old saves loading needs no person (w1826, 2026-10-23)

**Rule** (Ben, 2026-10-23, on FFBox's Leech belt-target fix that took the belt section from version 2 to 3: "its
fine that a later version save doesnt load in an old version of the game lol. just backwards compatibility is
important"):

- **Backwards compatibility is the gate; forwards compatibility is not.** A save written by a newer build that an older
  build refuses, with the clean "newer version" error, is acceptable and needs no one's say-so.
- **A version bump that keeps old saves loading merges without a person.** Proof: a test that loads a save written
  *before* the bump (a golden fixture minted on the old code, or an old-format payload built by the test) through the
  real load chain with the upgrade step or reader running, asserting the loaded state. `GoldenSaveFixtureTests`,
  `SaveLayoutSnapshotTest` and the PR's own old-save test are green, the `Save compatibility` section names them, and
  the merge follows the usual verification and green CI.
- **A change that breaks loading existing saves still goes to a person**: a saved layout or id change with no step or
  no old-save test, a step that drops or rewrites player data, a fixture that no longer loads. Hold it, say which, and
  declare the wait (`waiting_on_person`).
- Rules kept for other reasons stay: saved state ships an UpgradeStep (or a proven no-op) plus a golden-fixture test
  ([save-compatibility-hard-rule](../../project-memory/memories/save-compatibility-hard-rule.md)), the crown-jewel
  surfaces, a failing-first test and the two-peer check for a class 2 desync fix. Only the stop to ask a person for the
  bump itself is gone.

**Why.** w1826 stopped at an open, green PR for hours to ask Ben and Lothsahn whether a belt section version bump was
allowed, though old saves loaded.

**How to apply.** Before asking about a save-format change, check that an old-save load test is in the diff and ran
green. Present: no question, merge on the usual gates. Missing: write it first (that is the work, not a question).
Present but red, or the change cannot keep old saves loading: ask.

## The Evidence check reads the files, not the topic; a draft never merges (w4495, 2026-11-16)

**Rule.** Whether a game-repo pull request needs `## Evidence` is `pr_evidence.py`'s rule, not the topic's: any file
under `Assets/` outside `Assets/Tests/`, `Assets/TestsSlow/`, `Assets/Editor/` and `Assets/Scripts/PlayModeTests/`
(`.meta` and `.md` aside) needs the section (`applies()` and `NOT_GAME_CODE` in `pr_evidence.py`). Dev automation,
diagnostics and ffauto commands under `Assets/Scripts/` count, though no player sees them. For those write
`Kind: other`, a claims table and `Not verified:`. Before you arm `blocked_on` `merge_on_green` or call `ff-pr merge`,
run the check merge runs, on the posted body:
`python "$FF_SKILLS/evidence-gate/pr_evidence.py" --repo Final-Factory/FinalFactory --pr <n>` (a body not yet posted:
`--body-file <body.md>` with the same `--repo` and `--pr`; before ff-agents 1.34.329 that form failed a docs-only PR).
A draft PR never merges on green: `gh pr ready <n>` before you arm `merge_on_green`.

**Why** (measured from the portal journal, 2026-11-16 20:00 to 2026-11-17 04:00 UTC). Two workers armed
`merge_on_green` on PRs whose bodies had no Evidence section, took them for tooling, and were refused after green CI
("the Evidence check refused it ... no 'Kind:' line ... no claims table ... no 'Not verified:' line"): w4470's #3748
(`LocalMultiplayerAutomationBootstrap.cs`, `DesyncReportCollector.cs`) and w4478's #3760
(`LocalMultiplayerAutomationCommandRunner.cs`, an ffauto command). Each was resumed to write the section and merge by
hand, one round trip apiece. w4461's #3741 was armed while still a draft and refused with "Pull Request is still a
draft". This checklist's own opening ("Docs, tools and tests of existing behaviour need none of this") read as covering
tooling under `Assets/`; it does not.

**How to apply.** Before `ff-pr push`, list the PR's files (`git diff --name-only origin/master...HEAD`). Any under
`Assets/` outside the four test and editor folders: the body gets `## Evidence`. Run the checker on the draft body and
read its verdict alone (the w978 section above), then arm the wait. FF Factory checking this when the wait is armed is
tracked as an FF Factory request from w4495.

## FULL SUITE means the merge gate's list, never a local whole-suite run (w4735, 2026-11-19)

**The rule.** When the game repo's `python scripts/test_select.py` answers FULL SUITE, run the list it prints: the merge
gate's list, the same as `python .github/scripts/merge-gate-tests.py --base origin/master --local --names-out "$TMPDIR/gate.txt"` (the
depth-1 selection plus every repo-wide Guard, Census, TableRows and Lifecycle class and the Localization tests). Never
run all of `FFEditorTests` locally unless a person asks for it. The pull request's `Test in editmode` check (which runs
the whole suite itself for a framework, `Packages/` or `ProjectSettings/` change) and `master-batch.yml`'s whole-suite
run after the merge, which bisects a red batch to its pull request and reverts it, cover the rest.

**Why.** Report r290 (w4611, why station multi-select w4488 took so long) measured about 2.7 h of one feature's build
day lost to five local whole-suite runs, 37 to 50 min each on lothdesktop, and four of the five failed on unrelated
timing or environment tests. lothsahn filed the fix at high (w4735). The old rule (w1156, 2026-10-13: "run the whole
fast suite locally" on FULL SUITE) dated from when the gate ran only guards; the gate has since selected the asset
readers (w1533) and every repo-wide check (w1180).

**Why w4488 got FULL SUITE at all.** Its UI diffs (#3784, #3817) had no framework file: the local selection grew past
the 60% cut-off (72% and 81% of the suite's CI time) because (1) a new constant in `Messages.cs`/`Labels.cs` selected
every test naming `Messages` or `Labels`, about 1,500 classes through their users; (2) nested types with common names
(`StationGroupPanel.Row`, `StationGroupOrders.Order`, `StationRouteArrow.Route`) matched every test using the word;
(3) the localization tables' folder name `Localization` matched 169 test classes through the namespace. w4735 fixed
all three in the selector (46% and 40% after) with tests in `scripts/tests/test_test_select.py`.

**How to apply.** Copy the `test_names` the selector prints into `run_tests`. A red test in that list that is a timing
test not tagged `[Category("Performance")]` is mis-tagged: fix the tag, never the threshold.

## A red leg that swaps files in the sandbox can be auto-saved as a commit that undoes the fix (w5177, 2026-11-23)

**The rule.** Run a red leg (the new test on the code before the fix) so the sandbox never holds master's files while you
are away: put the swap and the restore in one script with `trap 'cp "$OUT"/*.fix ...' EXIT`, or better, give the test
master's behaviour without touching the fix files. When you take over a branch, or `ff-pr push` says non-fast-forward,
read `git log HEAD..origin/<branch>` and `git diff --stat HEAD...origin/<branch>` before you merge anything in.

**Why** (w5177, 2026-11-23). The first worker's batch job swapped `GridEnergySettlementSystem.cs` and
`StationGridCalculationSystem.cs` to master's version for its red leg. FF Factory moved the request to another machine
while that job ran, and saved the sandbox's uncommitted work as `a83fae7219` "FF Factory: saved the uncommitted work
left in lothdesktop/slot5 (w2358)": master's two files, which would have undone the fix. The next worker's push was
refused as non-fast-forward; an ordinary merge of the remote would have shipped PR #4206 without its fix while its tests
still compiled.

**How to apply.** A remote commit that only reverts your fix files is dropped with `git merge -s ours
origin/<branch>` and a message naming it (never a force-push, never a rebase), then `grep` the fix files for the change
and `git diff --stat <your last verified commit> HEAD` (empty) before you push.

## An independent review cannot approve a PR its token's account opened (w5852, from w5851, 2026-11-25)

**Rule.** before an independent or lockout review posts, compare
`gh api user -q .login` with `gh pr view <n> --json author -q .author.login`. If they match, GitHub
refuses `gh pr review --approve` ("Can not approve your own pull request"), so post the verdict with
`gh pr review <n> --comment --body-file <file>`, with `PASS` or `FAIL` in its first line, and say in the
body that it is a comment review, not an approval, because the token's account opened the PR. If they
differ, `--approve` (or `--request-changes`) works as before.

**Why:** w5851, the independent lockout review of ff-factory PR #1280, ran with the vault token of the
person the work is for, the same account that opened the PR. `--approve` failed, and the verdict went up as
a COMMENTED review headed "PASS"
(https://github.com/Final-Factory/ff-factory/pull/1280#pullrequestreview-6066532694). Workers' PRs and
reviews often share one account, so this is the normal case, not an edge.

**What counts as the independent review:** the reviewer is a different worker (session) from the
author. The account does not matter. An author's merge gate therefore accepts either a GitHub APPROVED
review or a `PASS` comment review from a different worker. A gate that demands APPROVED can never be met
here. Checked 2026-11-25: no skill, checklist or script in final-factory-agents, and none in ff-factory
(`rg "APPROVED|reviewDecision|--approve"`; `ff-pr` reads CI only), expects an APPROVED state, so nothing needed
changing.

## Don't dispatch main's full CI batch on your ffu PR branch (w7944, 2026-12-03)

**Rule.** An ffu PR relies on its own CI. Main's train runs the slow, OS-specific and cross-OS legs, and `culprit` names the PR that broke one. Never run `gh workflow run ci.yml --ref <branch> -f verify=true` (or `-f batch=true`) as a routine pre-merge step. A full-batch dispatch on a branch needs a reason named in your request (e.g. a CI-workflow change that can't be tested otherwise), at most one per PR.

**Why.** On 2026-12-03 at 15:38Z, 10 such runs held 5 of ffu's 8 shared `ffu` runners (about 50 jobs) while 22 PRs had not started their first job (measured, w7942). lothsahn marked it frantic. Workers took the step from ffu-build-test section 4, this checklist and ffu's docs/audio.md.

**How to apply.** Before merging, check you started no `workflow run ci.yml --ref <your branch>`. Read the PR's legs and merge on green.

## Merge main into your PR branch only on a conflict (w7947, 2026-12-03)

**Rule.** Merge `origin/main` (or `origin/master`) into a pull request's branch only when GitHub reports a conflict, or when the PR needs code that has just landed on the base. Never to refresh CI, to "stay current", or as a step before merging. `ff-pr push` merges the base only on a conflict since ff-factory #1902; `--merge-base` asks for it when you need the new code.

**Why.** lothsahn, 2026-12-03: "merge main only on conflict, no up-to-date rule, the main batch catches the rest". A pull_request run already tests the branch merged with the base as the base is when the run starts. ffu `main` has no branch protection or ruleset, and FinalFactory `master`'s required check has `strict: false` (read 2026-12-03), so nothing refuses a branch that is behind. Merging main in only restarts that PR's whole CI, and with 40 open PRs each merge to main started up to 40 runs: of ffu's 85 PR runs in the 3 hours to 15:38 UTC, 66 were started by merges of main into PR branches (measured, w7942). A semantic clash that a PR's run cannot see (a new struct field on main, a list length both sides changed) is caught by main's batch, whose `culprit` names and reverts the merge that broke it. Measured again on 18 merged ffu PRs, 2026-12-27 (w100098): 27 of 47 merges of main had no conflict. Of the $112 spent on those PRs after they opened, waiting for a slot took 14%, conflicts 12%, failures that were not the PR's 9% and clean merges 4%.

**How to apply.** Before a push that holds a merge of the base, name the conflict or the commit you need. If you can't, drop the merge while it is unpushed (`git reset --hard ORIG_HEAD`). To check that your PR still builds on today's main, merge locally with `git merge --no-commit --no-ff origin/main`, build, then `git merge --abort`; push that merge only with a fix it needed. A cancelled or stale run is re-run (`gh run rerun`), never restarted with a merge of main.
