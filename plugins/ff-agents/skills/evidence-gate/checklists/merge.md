# Merges: the Evidence section

For a pull request that changes what a player sees, or simulation, save or netcode state, or that
claims to fix a reported bug. Docs, tools and tests of existing behaviour need none of this, but in the game repo
`pr_evidence.py` decides by the files: any file under `Assets/` outside `Tests/`, `TestsSlow/`, `Editor/` and
`Scripts/PlayModeTests/` needs the section, dev automation and diagnostics under `Assets/Scripts/` included (write
`Kind: other`, a claims table and `Not verified:`). Run `pr_evidence.py --repo <repo> --pr <n>`, the check merge runs,
before you arm `merge_on_green`, and `gh pr ready <n>` first if the PR is a draft (w4495: #3748 and #3760 were refused
after green CI, #3741 as a draft;
[lesson](../lessons/merge-your-own-pr.md#the-evidence-check-reads-the-files-not-the-topic-a-draft-never-merges-w4495-2026-11-16)).

Merge your own pull request once its verification is done and CI is green (in the game repo: the
required `Test in editmode`, which on a PR runs only the touched tests; the whole suite runs after the merge in the master batch, w1180). Don't leave it open
waiting for the person. Hold one only for exceptional risk or a concrete timing reason, and say in
your report which it is and when it will merge
([merge your own pull request](../lessons/merge-your-own-pr.md)). This list is what "verified"
means, and `pr_evidence.py` checks the part a script can check. Run it alone and read its verdict before the merge:
never `pr_evidence.py ... | tail && ff-pr merge`, whose exit is tail's (w4145, #3605). Take the newest installed checker
(`ls -d <plugin cache>/ff-agents/* | sort -V | tail -1`) when `$FF_SKILLS` names an older one. When the checker answers that a
newer ff-agents is released and no installed copy is that new (w9862: every slot's cache held 1.37.204, 1.37.206 was out), run
the released one from a shallow clone in your temp folder: `git clone -q --depth 1
https://github.com/Final-Factory/final-factory-agents.git "$TMPDIR/fa"`, then
`python3 "$TMPDIR/fa/plugins/ff-agents/skills/evidence-gate/pr_evidence.py" --repo ... --pr <n>` from the game checkout,
and delete the clone afterwards.

**A worker, machine, installer, CI-script or runner-tooling change answers, in its PR: "Does this run on Windows, macOS and Linux? If not, what capability is missing? Does the rollout end on for all? Is a one-machine fix built into the shared code or installer?"** (lothsahn, w6996, 2026-11-29). Write a `## Platforms` section: one line per OS, built and tested, or left out with the missing capability and its evidence; the rollout's stages ending on for every worker, with no OS left off and no machine-specific switch left on; and, for a fix found on one machine, the shared code, installer or updater change that gives it to every worker. Machines differ only in their config files (sizing). Without those answers, it does not merge ([lesson](../lessons/clean-up-after-yourself.md#one-change-for-every-worker-and-every-os-a-one-machine-fix-goes-into-the-shared-code-w6996)).

**Does this change sit beside a peer subsystem (a second engine or provider, a parallel mode, a sibling feature)? If yes, does it match the peer's whole architecture: pushes and events, refresh, error and limit paths, shared types, client store, UI?** (lothsahn, w9098, 2026-12-13: "Claude and Antigravity are just two separate AI engines--otherwise they should function the same".) Name each peer path in the PR and say how the new one matches it, or why it cannot ([lesson](../lessons/check-the-other-systems-live-config.md#a-change-beside-a-peer-subsystem-matches-the-peers-whole-architecture-w9098-2026-12-13)).

**Does this rollout need an ops-worker or hand step on any machine? If yes, move it into the installer or updater.** (lothsahn, w7777, 2026-12-02: "No manual or ops worker changes for standard upgrade paths.  The ops worker should only be used to resolve problems".) A switch, protection, tool or layout change meant for every worker reaches each machine by a plain install or update, with per-machine values from its config; a machine that drifted or lags is brought up by its update, and the ops worker or a person by hand only fixes a broken machine the update cannot fix now ([lesson](../lessons/clean-up-after-yourself.md#standard-upgrades-go-through-the-installer-and-updater-only-the-ops-workers-hand-work-only-fixes-problems-w7777)).

**Does this change a machine's OS settings (registry, scheduled task or service, system config, dump/WER, power), directly or by an installer or update step? Then the PR quotes the owner's explicit OK; a brief's "allowed" is not one.** (lothsahn, w9529, 2026-12-17: "Please don't change system settings without asking.") Else ask (what, why, pick, undo); no merge. FF Factory's own install folder is not a system setting ([lesson](../lessons/ask-before-content-goes-live.md#ask-before-changing-a-machines-system-settings-w9529-2026-12-17)).

**A PR that turns off, skips or removes a CI or build safeguard is a person's decision, not yours to merge** (w4817,
w5025, 2026-11-21). Read your workflow, build-script and test-runner diff for anything it narrows: a check or job
deleted or made conditional, a folder taken out of a cache purge or clean, a compile mode turned off
(`UNITY_BURST_DISABLE_COMPILATION`, `--burst-disable-compilation`, IL2CPP to Mono), a test category excluded,
`continue-on-error`, a looser timeout. For each: (1) find why it is there (`git log -S`/`git blame` on the line, its
comment, the docs and the request or PR that added it); (2) write what coverage is lost; (3) try a fix that keeps it
(wait for Burst instead of turning it off; speed the build another way instead of keeping a cache the nightly clears);
(4) if removal still looks right, hand it up with `waiting_on_person` and do not merge it. The PR carries a
`## Safeguard` paragraph with all four and who decided. A person's removal for one gate or branch is not a precedent for the
next (w5025: lothsahn, "No, we need to run tests with burst"; w4869)
([lesson](../lessons/research-the-decision-not-the-topic.md#a-ci-or-build-safeguard-is-removed-only-after-you-know-why-it-is-there-w4817-w5025-2026-11-21)).

**A change that reverses a person's recorded design asks that designer, not the requester** (w1290, w4937, w5096,
2026-11-22). Before the first edit, `git blame` the lines you change and read the comments, docs and tests around
them for a design a person recorded (`w2097 (Ben: "...")`). If the change reverses or contradicts it, hand it up to
that person with both people's words and your pick; a non-owner's request, or a player's, does not settle it. **Either owner's own explicit ask is the designer's word** (Ben's or lothsahn's), and **when lothsahn's ask contradicts an earlier Ben design, lothsahn's wins** (Ben, w3510, 2026-11-07: lothsahn's call wins over Ben's earlier holds and designs, and Ben is never asked to arbitrate): build it, write the departure in the report and the PR (`Design reversal: lothsahn asked (<where>), departs from Ben's <wNNN>`), and do not hold or put a card to Ben (w5370, w5220). The PR carries
`Design reversal: asked <person> (<where>)` or `Design reversal: none`; `pr_evidence.py` asks for it beside a comment
quoting Ben or lothsahn. Search the same way before asking a person a design question. **Last look before any hold or card for a design:** whose words ask for this change? If lothsahn's or Ben's own, quoted, there is no one to ask; if it departs from the other owner's earlier design and lothsahn is the one asking, go on. #1731 replaced Ben's Overdriver
formula and #4052 his E rule; Ben: "please stop regressing this"
([lesson](../lessons/research-the-decision-not-the-topic.md#a-change-that-reverses-a-persons-recorded-design-asks-that-designer-first-w1290-w4937-w5096-2026-11-22)).

**Read the PR's base and the trunk rule again just before you merge** (w1065, 2026-10-12): a base can change after
you open the PR. When w1137 retired `develop`, GitHub moved every open PR based on it to `master`, and the branch's own
CLAUDE.md still said develop. `gh pr view <n> --json baseRefName`, and the rule from `git show origin/master:CLAUDE.md`,
not from your branch's copy. A base you did not pick is a question to stop on, not a detail.

**A person's "merge past the unrelated red" covers only that red** (w3488, 2026-11-08, ffu PR #423): Ben decided the failing ffu-server failover test was unrelated and to merge anyway; the worker merged with Windows `test` red while Linux `lint`, `check-release` and `hashcheck` and all of macOS were still queued, and the orchestrator reopened it: "covers merging past the unrelated failover red, not merging with legs unrun". Before `gh pr merge`, read every leg (`gh run view <run> --json jobs`): each other leg is completed success, or you wait for it. A leg that shows cancelled is unrun, not green: a failed leg makes the run cancel the rest (w3488's main run cancelled Linux `hashcheck` and all of macOS). Name each unrun leg in the report, and read the merge commit's run on trunk to its end.

**CI evidence names a run at the head** (w7705, 2026-12-02): `gh api repos/<o>/<r>/commits/<head>/check-suites` lists runs at your head; none minutes after a push means GitHub is holding the pull_request events, so start the workflows with `gh workflow run <wf>.yml --ref <branch>` and say so in the PR ([lesson](../lessons/settle-your-own-guesses.md#check-that-ci-ran-at-the-head-and-compare-a-slow-files-tests-before-you-blame-the-runner-w7705-2026-12-02)).

**A PR with no CI run merges only on ff-pr's `CI: none will run`** (w5017, 2026-11-21; ffu #395, #754, #938 each merged by hand after a wait): a repo whose workflow path-filters its pull requests (ffu's ci.yml: `paths-ignore: ['docs/**']`) gives a docs-only PR no run at all. `ff-pr push`, `status` and `merge` read the workflows at the PR's base and say `CI: none will run: every changed file (N) is filtered out: ...`; then `ff-pr merge` merges at the head, with no `blocked_on` wait. Any other "no workflow run on this head yet" (`CI is expected: ...`) is CI not started: wait for it, never merge it by hand. Hand route for an older ff-pr only: ffu-build-test, "A PR that changes only `docs/` runs no CI".

**A red you call flaky or unrelated has its history read first** (w4922): before you rerun or merge past a red game test as flaky, run the portal's `test_history` with `{query:"test", test:"<ClassName>"}` and say what it shows (its `fp` labels, its fail rate, or no failures before this one) in the PR or the report. A test with no record of false positives is not flaky on your word ([editor-ops](../../editor-ops/SKILL.md), "Every run is recorded").

**An ffu PR's legs are its merge gate; the rest is main's batch** (w7642, 2026-12-02, ffu #1486): a pull request runs `select`, `lint`, `gate` (the touched crates' tests) and at most the Linux `hashcheck`; `check`, `check-oracle`, `check-release`, the Windows legs and `crosscompare` run on main after the merge, and a red batch is bisected by ci.yml's `culprit`, which names its PR; FF Factory then opens and merges the revert as a pull request and hands the merge back to the request to land again (w7754, ffu #1676; the game repo's master batch the same since ff-factory #1878: a culprit's worker reverts by hand only when FF Factory says its revert could not open or merge). Every leg the PR's run lists still must be green before `gh pr merge`; a skipped `gate` (the change selected no crate) or skipped batch legs are not unrun legs. Never dispatch `gh workflow run ci.yml` on a PR branch as a routine pre-merge step (`verify=true`, or `batch=true`): rely on the PR's CI and main's train; a full-batch dispatch needs a reason named in the request and is at most one per PR (lessons/merge-your-own-pr.md, w7944). Checklist: did you start any `workflow run ci.yml --ref <your branch>`? If so, name the request's reason or stop.

**Merge main (or master) into your PR branch only on a conflict, or for code that just landed that your change needs** (w7947, lothsahn, 2026-12-03: "merge main only on conflict, no up-to-date rule, the main batch catches the rest"). A pull_request run already tests the branch merged with its base as the base is when the run starts, and no Final Factory repo requires an up-to-date branch, so a merge to refresh CI or "before merging" only restarts the PR's whole run (66 of ffu's 85 PR runs in 3 hours, w7942). `ff-pr push` merges the base only on a conflict (`--merge-base` when you need its new code). Checklist: before a push that holds a merge of the base, can you name the conflict or the commit you need? If not, drop the merge (`git reset --hard ORIG_HEAD` while it is unpushed) and push without it ([lesson](../lessons/merge-your-own-pr.md#merge-main-into-your-pr-branch-only-on-a-conflict-w7947-2026-12-03)).

**A red from main hides every crate after it** (w3783, 2026-11-09, ffu PR #547): CI's `cargo test` leg stops at the first failing test binary, so behind main's red `ffu-oracle` trailer test, `ffu-sim` and `ffu-ui` (the crates #547 changed) never ran on macOS. Before merging past a known red, run `cargo test --workspace --all-features --locked --no-fail-fast` at your head and confirm the known test is the only failure (there: 130 binaries ok, `ff1_import` the only red). It does not replace the queued legs above: #547 merged with Windows `test` and `hashcheck` still queued, which the rule above forbids; wait for them too.

**Every repo's trunk takes your work only through a PR, from every clone** (w3111, 2026-11-04): a worker in a `$TMPDIR`
clone of final-factory-agents committed on its local master and ran `git push origin HEAD`, which put ec77f376 and
46605709 straight on master with no PR check. Before you push from a clone, `git branch --show-current`: on master or
main, push under a branch name (`git push origin HEAD:refs/heads/<branch>`) and open the PR; never `git push origin HEAD`
or a bare `git push` there. FF Factory's guard refuses it for the game repo, the plugin and FF Factory (ff-factory#824).

**A fix is proven by the outcome, in every state, on the path it claims** (w2976, 2026-11-03: four regressions of one
playtest passed the nightly and its merge review). The `## Evidence` names the outcome a player would see broken and
shows it: a toggle or mode on and off in a built player, the PR's claimed path first (#3068's minimap Signal was checked
only on the reverse path); combat by an enemy's health dropping or its kill, never a target acquired (w2950 proved #3080
on the Targeter while platform drones never fired); a HUD change with chat lines and the map up at 1920x1080, 1280x800
and 1280x720 (`UI-w2976-hud-with-chat`). A PR that makes a red check pass by changing the check (an invariant exempted,
an assert loosened, a scenario moved; #2971 after #2923) shows the outcome measured with the gameplay change in and
out before it merges
([lesson](../lessons/measure-against-what-the-player-sees.md#a-check-proves-the-outcome-in-every-state-on-the-claimed-path-w2976-2026-11-03)).
A test named as the fix's guard goes RED with the fix reverted at its call site, not only in the helper it adds
([lesson](../lessons/settle-your-own-guesses.md#a-test-proves-a-fix-red-with-the-fix-reverted-where-the-game-calls-it-not-only-in-the-helper-w4770-2026-11-19), w4770).

**Code that hands a person's words to "the" worker of a request has a test with two workers on it** (w3117, 2026-11-05):
on w2895 Ben's note named worker aa60d124 and ffu #202, and FF Factory's update_work sent it to b4440e1e as the answer to
the [needs you] it held, because the request had one open question; b4440e1e took it as a correction and asked Ben again.
Route by what the words name (a session id, a PR), never by which worker holds the open question, and say what happens
to words that name nobody (ff-factory#827).

**Compile the merged tree before you wait on CI** (w1555, 2026-10-20, PR #2068): after `git merge origin/master`, or
`ff-pr push`, which merges it in again at push time, list what the merge brought (`git diff --name-only HEAD^1 HEAD --
'*.cs'`). If any `.cs` changed, compile and run your touched tests on the merged head before you push or wait: an API
your branch calls may have changed under it. There, master's `SimCollisionFilter` replaced Unity Physics'
`CollisionFilter` in `FpCollisionWorld.CastRay`; the branch compiled before the merge, CI went red on `error CS1503`,
and one CI cycle was lost.
It recurred in w1572 (2026-10-21, PR #2089): the merge brought w1440's `TargetingSystem.cs:867` reading
`SimCollisionWorld.UseFixedPoint`, which the branch had removed; the compile check had run before the merge.

**A CI fix that edits an asset runs every test and builder that reads it** (w1470, 2026-10-22, PR #1921): when a
red test makes you change an asset (a prefab child removed, a material renamed, a fixture line added), find what
else names that asset or child, `git grep -n -E '<asset file name>|<child name>' -- Assets/Tests Assets/Editor`,
and run those classes too, not only the ones that failed. There, `StructureMapIconsTest` (w1488) failed on the
Lance prefab's hand-placed `StationDisplay` map plane; removing it passed that class, and on the next CI run the
Lance's own `SingularityLanceConfigTest` threw a NullReferenceException reading `Find("StationDisplay")`, and the
editor builder that makes the prefab still set the plane's scale. One CI cycle was lost.

**A test that ran and failed is fixed, never rerun to green** (Ben, relayed for w3476, 2026-11-08: "a flaky test gets
its cause fixed. Never rerun it to get green, and never lengthen a timeout on its own."). `gh run rerun --failed` is for
a job where no test ran (a runner, checkout or network failure): quote the log line that shows it. A test that failed
gets its cause named and fixed, in your PR when small, else handed up as a request; a rerun's green is not merge
evidence. There, PR #3403's run 42453750898 failed `test_unity_slot.test_two_runs_go_one_after_the_other` on a
leftover `grant-*.json`; the rerun was wrong. The cause was the test's `FakeArbiter`: it read the requests once per
round and checked grants later, so a client that released in between got its grant written again. A sleep widening
that window reproduced it (old fake leaked within 150 runs, the fixed one none in 150). The ffu rule is the same
(`ffu-build-test`).
A worker's `gh run rerun` (`--failed`, `--job`, or the API's rerun) of a job that failed in a step is refused by FF
Factory's guard (w3784, ff-factory#927, `server/rerunGuard.ts`): only a runner loss may be rerun, a failed job with zero
steps or the annotation "The self-hosted runner lost communication with the server". Refused: fix the cause, or, when the
fix has its own request, merge past the unrelated red and name that request (wNNN) in the PR.

**A red test your diff cannot reach: read master's batch verdict before you rerun** (w2351, 2026-10-27, PR #2686): a
PR's run tests the branch with master merged in, so a culprit already on master fails it too. Before `gh run rerun`,
`gh run list --workflow master-batch.yml -L 10` and, for a red one, `gh run view <id> --log-failed | grep
MASTER_BATCH_VERDICT`: if it names a pull request your branch holds, wait for (or find) its revert on master, merge
`origin/master` in and push; a rerun of the same tree fails the same way. There, an Entities Graphics patch failed
`BlueprintPasteBefore2334DigestTest` twice with the same hash; batch 40494217033 had named #2682 (w2375, three
`ValidationScenarios` blueprint files), already reverted by #2695, and the rerun cost a 30-minute CI cycle.

**A revert of a simulation PR carries the full simulation Evidence** (w3644, 2026-11-08, PR #3426): `ff-pr merge` runs
`pr_evidence.py` on a revert too, and it refused `Kind: revert`. Write `Kind: simulation`, a claims table (MEASURED:
the batch verdict's run id; MEASURED: the diff over the culprit's files is empty against its parent, `git diff
<merge>^1 <revert head> -- <its files>`), `Tests:` with the revert PR's counts, `Determinism audit: not needed: <that
empty diff>`, `Save compatibility:` and `Not verified:`.

**Before you push a revert, find the later tests that pin what you revert** (w4915, 2026-11-20, PR #4035): `git revert`
removes only the reverted PR's own tests, while a later PR (a regression check, a pin) may assert its behaviour too.
Grep the tests for the PR number and its request id (`git grep -n "#4014\|w4876" -- Assets/Tests Assets/TestsSlow`) and
fix each hit in the revert PR. Reverting #4014 left w4896's `BlockedOutputSkipEquivalenceTest` asserting the 50% hold:
the first CI run failed 2 of 1,648 and cost a CI cycle on a release-blocking revert.

**A culprit whose test asserts a value is unknown may only clash with a neighbour** (w3644, 2026-11-08): a PR's fast
gate ran on the master of its last push, so a PR merged in between can make its test wrong without its code being
wrong. #3401's test called circuit set mode 3 unknown; #3406, merged just before it, had made 3..27 packed modes. Before
you change the culprit's code, `git log <culprit PR's CI base>..<its merge> -- <the validator's file>`; if a neighbour
widened the rule, the test moves to the new boundary (still refusing the first value past it), and the code re-lands
unchanged.

**After a removal merges, look for the removed names on master** (w1572, 2026-10-21, PR #2089): a PR that deletes or
renames a type, member, package or asmdef reference is checked against the master it merged in, and so is every PR
that merged minutes before it. Once yours merges, `git fetch origin && git grep -n -E '<removed names>' origin/master
-- '*.cs' '*.asmdef'`, and fix a hit at once in its own PR. There, #2090 (w1627) merged minutes before #2089,
both green alone, and master's tests did not compile until #2091.

## What goes in the pull request

```markdown
## Evidence

Kind: visual, simulation          <!-- visual | ui | simulation | visual, simulation | other -->

| Claim | Basis | Where |
|---|---|---|
| A remote rider is drawn on their seat | MEASURED: stepped frames 118-190 of the built-player clip | proofs/after.mp4 |
| No simulation state changes | MEASURED: two-peer determinism audit, 2354 shared heartbeats, no divergence | proofs/audit.txt |

Intended look (Ben): "the other player appears outside of the ship behind it" must not happen
Built player: yes
Clips: proofs/before.mp4, proofs/after.mp4 (the hand-over is at frames 118-190)
Looked: yes, every frame of 118-190 at 2x crop
Review: watch_video report in proofs/review/; no blind model review (no Gemini key here)
Art language: compared with the Railgun's glow in the same still; no ring, circle, halo or UI-like overlay

Tests: FFEditorTests 6494 run, 6479 passed, 0 failed
Determinism audit: 2354 shared heartbeats, no divergence
Save compatibility: none, no saved state is touched

Not verified: the Bats' slot lag (simulation, follow-up PR)
```

- **One row per claim** the title and TL;DR make. The basis is MEASURED (how) or SOURCED (a link
  or path). A claim that rests on a guess is not a row: verify it, or move it to "Not verified"
  and take it out of the title.
- **Effect art** (a changed shader, material or VFX file; icons, sprites, UI, holograms and fog excepted) also needs
  `Art language:` naming the reference compared and saying it draws no ring, circle, halo or UI-like overlay, or
  quoting the person asking for one (`n/a: <why>` for an indicator asked for; visual.md 5c; w1241, w1332).
- **Hero art** (a model file added, or effect art added or rewritten by 40+ changed lines; third-party packs, icons,
  sprites, UI and scripts excepted; `pr_evidence.py` decides from the file list) needs one `Hero art:` line: `concepts:`
  (the 2-3 concept stills shown, who picked which), `detail:` (compared with the game's best models or effects in one
  still), `differs:` (from the Railgun, Plasma Bolt and the other weapons' and effects', "no reuse" or what it reuses),
  `distinct:` (what makes it distinctive), `cost:` (measured ms or fps in a built player). `Hero art: n/a (<why: a bug
  fix, a re-tint, an icon, a re-export, a third-party import>)` shows in the verdict for the reviewer
  (visual.md 5e; w1470, w1466, w1475, w1497).
- **A pick** (the brief or the evidence says someone picked or chose a design, "option C", "look A", or quotes a relayed
  pick such as "C, the Tiles"; `pr_evidence.py` reads it) needs one `Picked (<who>):` line: `still:` (the file or link
  of the option they picked, never only its letter or label), `shows:` (what is visible in it, in a sentence: where on
  screen, its look, the prefab or toggle state), `words:` (their own words, quoted, found in the brief), `matches:`
  (how those words fit that still), `beside:` (a still of the built result beside the picked still). `Picked: n/a
  (<why>)` when what was chosen is no design (a number, a cut depth). Before building, `pr_evidence.py --pick <brief>`
  checks the same line without `beside:` (w1323, w2580, w2669).
- **A world model** (a model file or a mesh `.asset` under `Assets/Art/{Content,Models,ItemArt}/` added or changed, or
  an item, structure, ship or projectile prefab added under `Assets/Resources/{ConnectorEntities,ItemEntities}/` or
  `Assets/Prefabs/EffectsEntities/Projectiles/`; effects, icons, sprites, UI and third-party packs excepted) needs
  `Scale: <built-player still>: <model> beside <its neighbours> at gameplay zoom; its size matches theirs (or the
  ratio)`; an item's line names a connector and an inserter hand. `Scale: n/a (<why: a re-tint, a material only, size
  unchanged, not drawn in the world>)` shows in the verdict (visual.md 5k; w2204, the Repair Pack).
- **A hide or visibility change** (a game script under `Assets/Scripts` named `…Visibility…`, `…Hide…`, `…Hidden…` or
  `…Cull…`, added or changed; UI, the lobby, probes, audits and tests excepted) needs `Hidden census: <census log,
  clip>: with <the thing> hidden in a built player, 0 renderers, particle systems and VFX still drawn inside its bounds;
  it carries <its children, VFX, shields, engines, lights, trails, outlines, labels, icons, attached items>`.
  `Hidden census: n/a (<why: a revert, selection or input only, who owns the setting, nothing drawn changes>)` shows in
  the verdict (visual.md 5l; w2210, Hide Flying Stations).
- **A defect gone or an effect shown** ("no z-fight", "no flicker", "no longer draws through", "ships spaghettify",
  "pulls in", anywhere in the description but the person's quoted words) needs `Close-ups: <claim>: <1:1 crop.png or
  slowed clip.mp4 and its seconds>; ...`, and an occlusion claim also `Surfaces: <every surface the effect overlaps>`
  with a crop over each (visual.md 5g; w1470, w1567). A transition ("stretches in", "swallowed", "dissolves", "stays
  lit as itself", "spaghettify", "pulled in") needs every frame of it cropped on the object, with its seconds:
  `<claim>: <name>-strip-3.40-6.20s-every1f.png` from `transition_strip.py`; a sheet every 0.2 s, a still or a 0.25x
  clip fails, and so does a second opinion's "disappears" beside it with no strip (visual.md 5h; w1470, w1686).
- **Kind `visual`** needs the five lines from "Intended look" to "Review"
  ([visual.md](visual.md)). "Built player: no" fails. So does a "Clips" line that does not say
  where the event is.
- **Kind `ui`** (a screen, panel, tab, HUD element or layout; any changed file under `/UI/` with
  Kind `visual` counts) needs the visual lines plus `Content:` (the save and what fills it),
  `Full content:`, `Style:` (the classic panel compared, and the result), `Shots:` (the
  one-line-per-still notes) and a flicker result on `Clips:` or `Flicker:`. A clip of 1 to 9 fps,
  or "a sequence of the shots", fails ([ui.md](ui.md); w718: #1251 passed every other rule).
  Where a line does not apply (a name tag's colour has no grid), write `n/a:` and why.
  Since w733 also `Overlaps:` and `Alignment:` (from `unity-ui/ui_layout.py check`: 0 new overlaps between always-on HUD blocks; since w981 also a `Window overlaps:` line, open windows against the HUD and each other, 0 new and 0 kept unless the requester's words allow the pair; an opened panel over the HUD also needs its `Opened panels:` line, w742,
  max drift 2 px or less) and a `Style:` line with a measured delta E (10 or less) and alpha for
  every touched panel; a difference the requester asked for carries `intended (who): "..."`. The
  verdict names its ff-agents version and fails when a newer one is released.
  **Run it in its own call and read its first line before you merge** ([lesson](../lessons/merge-your-own-pr.md#merge-only-after-reading-the-checkers-verdict-w978-2026-10-11); w978: a merge chained after it with `;` ran on a FAIL that said "1.26.27 is released"). Merge only on `PASS` from the released version.
- **A Deck-facing change** (Steam Input, glyphs, the display settings, Deck UI, or an Evidence section that names the
  Deck) needs a `Real Deck:` line: `verified (who, date; Steam client <build>, SteamOS <version>): <what they saw>`, or
  `not verified on a real Deck: <what stays open>`. A Deck tour on a PC cannot show Steam's layout choice, the Proton
  first-frame resolution, the Steam client or touch ([deck.md](deck.md); w684 -> w768, w767).
- **Kind `simulation`** needs "Tests", "Determinism audit" (with the heartbeat count, per the
  `determinism-audit` skill) and "Save compatibility" (the repo's hard rule).
  A state dump the audit compares across peers is taken at one heartbeat (ffauto `waituntil|heartbeat|<n>`), never after
  each peer's own wall-clock wait (w5254: `run_projector_audit.sh` compared completed 8 against 9, dumps 157 heartbeats
  apart, with every fingerprint matching).
- **Save version bumped -> old-save load test present** ([lesson](../lessons/merge-your-own-pr.md#a-save-version-bump-that-keeps-old-saves-loading-needs-no-person-w1826-2026-10-23);
  Ben, 2026-10-23, w1826). The PR's Save compatibility line names the test that loads a save from
  before the bump and says it ran green. With it, the bump merges without a person (a newer save
  refused by an older build is fine); without it, writing it is the work. Only a change that breaks
  loading existing saves goes to a person.
- **A runtime-added `[Save]` buffer is kept or has a verdict** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-runtime-added-save-buffer-is-kept-empty-or-says-why-it-need-not-be-w3850-2026-11-09);
  w3850): a new `AddBuffer`/`AddComponent` of a `[Save]` buffer on an entity whose prefab does not bake it adds the type
  to `ColumnarWorldCapture.KeepsEmptyBuffer` or to `EmptySaveBufferGuardTest`'s allow-list with the reason; the PR's
  Save compatibility line says which. A generic-parameter add escapes the guard's scan: check it by hand. A buffer added
  at runtime that old saves never carry is the same case (w4975: `HaulerWaypointPace`, added by the first Hold append
  and emptied when its stops go, went into `ColumnarWorldCapture.KeptEmpty`, else a joiner's station lacks it while the
  host's keeps it, a census desync).
- **A changed layout rule is a save change when something saved was derived from it** (w5254): a change to how
  positions, turns or footprints are computed (a pivot, an anchor, a centring rule) greps the `[Save]` components for
  bounds, areas, tiles or offsets cached through the old rule, and its Save compatibility line names each with its
  verdict. #4182 moved `PlaceableHelper.RotateItem`'s pivot, said "no saved state is touched", and every Blueprint
  Projector from a 1.0.0.61 save built a tile off its saved `AreaMin`/`AreaMax`; #4219 added the UpgradeStep.
- **A re-pinned digest or golden test says what its fixtures don't carry** ([lesson](../lessons/look-early-by-breakdown.md#a-digest-is-blind-to-fields-its-fixtures-never-carry-w2124-2026-10-25);
  w2124): the Tests line names each field the digest excludes and the assertion that pins its value, any feature the
  change touches that no fixture sets and the test that now sets it, and the mutant arm that went red.
- **A new system has a test that runs it** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-new-system-runs-in-a-test-before-the-first-in-game-run-w809-2026-10-09)): the PR's Tests line names
  the test that schedules each new `ISystem`/`SystemBase` in a world with a matching entity, presentation and animation
  systems included (w809: a job's aliasing error only showed when a golden fixture loaded in PlayMode).
- **A new or moved system, or code that runs per frame or on one peer only** (a request leg, a
  publisher): the PR names the system's group; per-frame code writes nothing the simulation reads
  (`PerFrameSystemCensusTest` passes, a frame-without-heartbeat test pins a move); and the
  determinism run names its frame rates, with a host held near 20 fps against 60 fps clients
  ([verify at a slow host's frame rate](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md)).
  A reviewer checks the same three things.
- **The determinism run names its pair and why** (w1692): two players on whatever machines are free, any OS. A
  cross-OS pair (a Mac host against a Windows or Linux client) only for float or math-library use in the simulation,
  Burst or IL2CPP codegen-sensitive code, platform APIs or file paths, the desync hash or its capture, or a desync
  reported only across OSes; the Evidence row says which applied, or "no cross-OS pair: <why>"
  ([any two free machines](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-determinism-pair-is-any-two-free-machines-a-cross-os-pair-only-when-the-change-can-differ-by-platform-w1692-2026-10-21)).
- **A single-machine MP scenario never runs on a Mac** (w3697): an `ffnightly.py` run of an `MP-*` scenario starts its
  host and client on one computer, and `scripts/nightly/player_slots.py` `require_mac_client_ok` refuses any multiplayer
  client on a Mac (`FF_MAC_GPU_HANG_OK=<request>` alone lifts it). A pair whose legs each run one alone asks for Windows
  or Linux legs; only a pair lab or the relay (leg 1 hosts, the others join) lets a Mac host. w3669's m5 leg ended `env`
  3 times in 20 s after a 10-minute build
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-single-machine-mp-scenario-never-runs-on-a-mac-w3697-2026-11-08)).
- **A PR's scripted MP check runs on one computer, yours when it can** (w4596, 2026-11-17, lothsahn: "A minor loss in
  coverage is acceptable if it can result in significant speed ups"): `ffnightly.py` on the default lab
  (`lab.win.json`, `lab.linux.json`) runs host and client side by side on one computer, the host held at 20 fps
  (`--slow-host 20`, which adds the host's `-ffFeelProbe -ffFeelFps 20 -ffFeelVsync 0`). On Windows or Linux, once your own player build and `--dry` passed (w2963), run the PR's MP
  scenarios yourself (`--sha <head> --scenarios-from <head> --player <player cache>/<head>-win/player`; without `--player` it refuses with `SlotRequired`, w5256) and report that run: no `request_pair`. From a Mac,
  `request_pair` `legs: 1` (ff-factory#1008). A check commit older than FinalFactory#3828 lacks
  `preflight` and `--slow-host`: copy master's `scripts/nightly/ffnightly.py` over the worktree's after the build
  and `git checkout` it back after the runs (a copy in `$TMPDIR` finds no repo, w4609). Two computers at once only for a cross-OS pair
  (w1692), Steam (w2459), a timed pair, the network or join path itself, or a desync seen only across machines. The
  Evidence row says "one computer: default lab, host held at 20 fps". 21 pairs on 2026-11-17: median 64 min filed to
  done, 17 min of it waiting for two computers at once (measured, `work_timing`). The first one-leg run (w4609, same commit as
  the two-leg w4595) took 51 min filed to done, 17 of them work, while w4595 still waited for two computers
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-prs-scripted-mp-check-runs-on-one-computer-the-requesters-own-when-it-can-w4596-2026-11-17)).
- **A master merge after a passed pair run asks `pair_rerun_check.py` before any repeat** (w4737, 2026-11-19): `python scripts/nightly/pair_rerun_check.py
  --passed <the commit the run passed at>` reads the PR's own diff and each merge's `M^1..M` diff since the pass. It says yes when the
  merge changes a file the PR changes, sim code declaring a type the PR's changed lines use (or using one it declares), or the op
  queue or heartbeat core, or when the PR's own game code changed. On no, the earlier run stands and the Evidence row quotes the `no` line
  with both commits. On yes, run the one-leg command it prints (`--slow-host 20`, or `request_pair` `legs: 1` from a Mac), never a
  two-leg repeat by default. w4572 re-ran a 79 min two-leg pair on PR #3784 for w4520's HaulerCommand change (r290)
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-after-a-master-merge-repeats-only-when-the-merge-touches-the-prs-ops-and-as-one-leg-w4737-2026-11-19)).
- **A relay or cross-machine pair runs `ffnightly.py preflight` before either leg builds** (w4600, 2026-11-17):
  `python scripts/nightly/ffnightly.py preflight --lab <the lab or its copy> --scenario <each> [--scenarios-from <sha>]
  [--add-relay-client]`, on the host leg, from the files alone. It refuses a `"windowed"` scenario on a `"headless"`
  relay peer (w4572 and w4579 built both players first, 8 to 12 min each), a scenario peer the lab lacks (b of a
  three-peer scenario, w4586) and a Mac client (w665); once `FF_PAIR_RELAY_KEY` is set, a placeholder key (w4572) or the
  lab's `CLIENT_ADDRESS` left in the relay URL. `run` repeats the check for named scenarios before it launches anything.
  Fix what it names before anyone builds.
- **Each client leg proves it reaches the host before it builds or joins** (w2259): `python scripts/nightly/reach.py
  @<host machine>` run on the client's own machine ends `PICKED <ip>`, and the leg joins that IP; `UNREACHABLE` stops
  the leg at once with the addresses tried. A host address is a machine name (`@m3`, `lab_hosts.json`), never a copied
  LAN IP: w2252's LothDesktop client lost every ping to the m3's 10.0.0.110 and waited out a 150 s join timeout
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-client-leg-reaches-the-host-from-its-own-machine-first-w2259-2026-10-26)).
- **A pair run of a pull request plays that PR's scenarios** (w4286): the host runs `ffnightly.py run --sha <sha>
  --scenarios-from <sha>`, the commit the player was built from, since the runner otherwise reads master's
  `scripts/nightly/scenarios/`. A PR that renames content failed master's research steps for reasons not its own
  (w4214, PR #3624). A Linux relay client takes a headless lab (`lab.pair-m5-relay-linux.json`,
  `lab.pair-beast-relay-linux.json`), because a windowed Linux player crashed at start on biscuit
  ([gotcha](../../determinism-audit/gotchas.md#pr-pair-run-traps)).
- **A pair client leg checks its computer's load before the run** (w4428, 2026-11-16): `uptime` on the client;
  a 1-minute load above its core count (FFU CI's rustc and test binaries) gets the client removed as
  `FlowControl:TooSlow`. biscuit sat at 13-58 on 16 cores for 45+ minutes and all 4 client launches were dropped
  before 10 game minutes, with 0 diverged. Report it at once so the requester re-files with `request_pair` `avoid`
  that computer; do not wait it out.
- **A pair leg's scenario survives the bench turn** (w2407): each player launches with `player_slots.py launch
  --bench-wait`; a player log with `[QuitSave] ApplicationQuit: not saving (AutomationProcess)` and no quit of its own
  makes that scenario void (say so to the partner and in the report), and each client is ended once its scenario's
  result is taken, so its reconnect cannot join the next host
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-legs-player-dies-to-another-workers-timed-run-and-an-old-client-rejoins-the-next-host-w2407-2026-10-27)).
- **A pair run that needs Steam says so** (w2459, 2026-10-28): a check of lobbies, a Steam host, join or invite passes
  `request_pair` `steam: "<why>"` (FF Factory also reads it from a lobby or a Steam join in `what` or `brief`), so its legs
  go only on computers signed in to Steam, a different account on each leg; a direct-IP pair whose words name a lobby
  passes `steam: "none"`. w2458's client leg went on biscuit, which has no Steam client, and died at its Steam check. When
  too few computers are signed in, the run is Blocked on that and names each computer; it starts by itself once they are.
  A leg that clicks the game's menus (every Steam pair, or one whose `what`/`brief` names a menu or a click; else pass
  `menus: "<what it clicks>"`) goes only where the screen is unlocked: w2460's host leg went on m5, signed in to Steam
  behind a locked screen, where a Mac's menus take no clicks. A running Steam that is not connected (BEAST, w2461: "Logged
  In Elsewhere") counts as signed out.
- **A pair run is sized to its slowest required event** (w2570): the brief or scenario names, from measured rates, the
  heartbeat each required event lands at (a latch flip, a crossing), and the leg after the join runs to the latest plus a
  margin, not just the stated minimum; it dumps the checked state at intervals and on every leg at the end
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-is-sized-to-its-slowest-required-event-not-the-briefs-minimum-w2570-2026-10-29)).
- **A pair run's compared count is samples, not heartbeats** (w3541, 2026-11-08): `desync.stats` "N compared" counts
  fingerprints, one per 8 heartbeats (`RuntimeDesyncDetection.SampleIntervalHeartbeats`), while a scenario's "300+
  heartbeats" counts heartbeats run: 92/92 compared is about 736 run. The report and the PR's `Determinism audit:` line
  give both (samples, heartbeats run and their range), so a reviewer does not read 92 samples as 92 heartbeats.
- **A pair run is filed only on a commit that compiles** (w2125): before `request_pair`, the head the legs run has a
  green `Test in editmode` run, or your own editor's `refresh_unity` at that head logged no `error CS`; a red or
  unfinished CI run is not a go
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-is-filed-only-on-a-commit-that-compiles-w2125-2026-10-25)).
- **...and on a player build and a dry run that pass** (w2963): a simulation change's pair run is filed only after your
  own `build_player.sh` of that head shows no `error CS` or `BC1` line (Burst AOT runs only there; an editor runs a
  `[BurstCompile] OnCreate` managed) and the scenario's host-only `--dry` run passed on it with the pair's value asserts
  (w3003 spent a pair on BC1028, then its dry run found two bugs EditMode had missed)
  ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-is-filed-only-on-a-player-build-and-a-dry-run-that-pass-w2963-2026-11-04)).
- **After merging `origin/master` in, look for tests it brought that pin what you changed** (w2095, 2026-10-25): grep
  `Assets/Tests` for each constant or member you changed (`git diff origin/master...HEAD`), and run the selection
  again (`scripts/test_select.py`). A guard test merged meanwhile pins the old value: w2129's
  `W2129UiFixGuardTests.DockedTabPillsAreInset16SideAnd10Top` pinned `StructuredDock.TabInsetTop` at 10 while
  w2095 moved it to 18 at Ben's pick, and `Test in editmode` went red only after `ff-pr push` merged master in. Update
  the guard in your PR, quoting the words that asked for the new value.
- **FULL SUITE from `scripts/test_select.py` means the merge gate's list, never a local whole-suite run** (lothsahn,
  w4735; r290: five local runs of 37-50 min cost w4488 about 2.7 h, four red on unrelated timing tests). Run the list it
  prints (`python .github/scripts/merge-gate-tests.py --base origin/master --local --names-out "$TMPDIR/gate.txt"`); the PR's gate and master-batch run the rest
  ([lesson](../lessons/merge-your-own-pr.md#full-suite-means-the-merge-gates-list-never-a-local-whole-suite-run-w4735-2026-11-19)).
- **Run `scripts/test_select.py` again after every commit, not once per branch** (w4079, 2026-11-13): a later commit
  can widen the selection. A new `ValidationScenarios/*.ffbp.txt` fixture selects `BlueprintPasteBefore2334DigestTest`,
  which hashes every blueprint not in its `FilesAddedAfter2334` list; w4079 added `w4079-calc-two-modules.ffbp.txt`
  after its last local selection and `Test in editmode` went red twice (expected 8589d77dba8f2338, was
  06cb0acd245fd591). A new fixture goes into that list in the same commit.
- **A changed shader, shader graph, subgraph, include or material** needs a `## Used by` section
  beside `## Evidence`: the output of the game repo's `python3 scripts/asset_usage.py --changed
  origin/master --markdown`, with the tool's table whole and a basis on every row (`TARGET:`,
  `MEASURED:` naming a built-player before/after, or `SOURCED:`). The game repo's CI job
  `asset-usage.yml` checks the same list against the PR's own diff
  ([check who uses a shared asset](../lessons/check-who-uses-a-shared-asset.md)).

  ```markdown
  ## Used by

  asset-usage: `Assets/Art/Shaders/AltIconSprite.ShaderGraph` has 1 user (1 material); they are used by 1 prefab

  | User | Basis |
  |---|---|
  | `Assets/Art/Materials/AsteroWorldSpriteMat.mat` | TARGET: the Alt-view icon template (Evidence above) |
  ```
- **Content or a feature not ready for players** (new items, recipes, buildings, research, belt models) is gated by
  a feature toggle that is off for players, and the description names it and how to turn it on (`-ffFeatures=<id>`,
  Final Factory > Feature Toggles); a Simulation toggle's row names its two-peer run with it on
  ([unfinished content goes behind a toggle](../../project-memory/memories/feedback-unfinished-content-behind-a-toggle.md)).
- **A fix for a Discord report** has its `Discord: https://discord.com/channels/<guild>/<thread>` line
  (or the original message's `/<guild>/<channel>/<message>` link for a message in a channel) in the
  description before it merges, one per report: FFBox tells the reporter from it and nothing else
  ([a fix PR names its reports](../lessons/a-fix-pr-names-its-reports.md#its-discord-report)).
- **A fix for a player's crash or desync report** has a `Report: <report id>` line per report it
  fixes in the description (or the id among its request's subjects): FFBox shows the report fixed
  only from that ([a fix PR names its reports](../lessons/a-fix-pr-names-its-reports.md#its-player-report)).
- **An FFBox branch is reviewed file by file against its report**: its run can end with a commit
  `ffbox <run>: uncommitted work at exit` that sweeps in editor serialization noise. In w944, #1422's fix for a stop
  drag also carried `DysonBeam.mat` `m_CustomRenderQueue` 3000 -> 2000, a render change nobody asked for. Run
  `git diff origin/master...<branch> --stat`, and put back every file the report does not explain before you land it.
- **Before the merge's first git write after a wait**, `git branch --show-current` names your branch
  (`lessons/merge-your-own-pr.md`, w807). **Post the verdict with `--comment` only from the
  newest ff-agents**: a stale copy's FAIL is about the copy, so `pr_evidence.py` now refuses to post it.
- **An independent or lockout review compares accounts before it posts**: `gh api user -q .login` against
  `gh pr view <n> --json author -q .author.login`. The same account cannot approve, so post `gh pr review <n>
  --comment` with `PASS` or `FAIL` in its first line and say it is not an approval because the token's account
  opened the PR. As the author, take a `PASS` comment review from a different worker as the independent review,
  as much as an APPROVED one ([lesson](../lessons/merge-your-own-pr.md#an-independent-review-cannot-approve-a-pr-its-tokens-account-opened-w5852-from-w5851-2026-11-25), w5851).
- **"Not verified"** is always there, even when it says "nothing". It is the honest place for
  what you could not check.
- Nothing in the section may be pending. Finish the review, then merge.

## Check it, then merge

**Run it when the PR opens, not at the merge** (w3510, 2026-11-08). `ff-pr merge` refuses on a FAIL (w3088), and any file under `/UI/` (one new tooltip stat row was enough) brings the whole UI set: before and after players, censuses in three layouts, clips, a fresh critic. PR #3380 reached its merge with CI and the determinism pair green, holding the 1.0 release, and spent about 45 minutes more building that evidence. Plan its legs beside the build you already make. A draft PR is refused too (`Pull Request is still a draft`): `gh pr ready <n>` first.

```sh
# The newest installed copy (sort -V: `ls | tail -1` picks 1.20.6 over 1.20.41; w712 posted a stale PASS that way).
PE="$(ls -d ~/.claude/plugins/cache/final-factory-agents/ff-agents/*/ | sort -V | tail -1)skills/evidence-gate/pr_evidence.py"
python3 "$PE" --repo Final-Factory/FinalFactory --pr 913
python3 "$PE" --repo Final-Factory/FinalFactory --pr 913 --comment
# The merge itself, gated on the verdict: `&&`, never `;`, a new line (w793) or a pipe before it (w888).
python3 "$PE" --repo Final-Factory/FinalFactory --pr 913 --comment && gh pr merge 913 --repo Final-Factory/FinalFactory --merge
# FAIL "older than the released ff-agents": update, then run it again (no restart needed for the script).
claude plugin marketplace update final-factory-agents && claude plugin update ff-agents@final-factory-agents
```

It prints PASS or FAIL with the reasons, and exits 1 on FAIL. Chain the merge to it with `&&`
only: after `;` or on the next line of the same command the merge runs on a FAIL too (w793). Never pipe the
check's output before the `&&` (`| head`, `| tail`, `| grep`): a pipeline's exit status is its last command's, so
`pr_evidence.py ... 2>&1 | head -2 && gh pr merge` merges on a FAIL (w888, #1393). To trim the output, redirect it to
a file and test the exit (`pr_evidence.py ... > v.txt 2>&1 && gh pr merge ...`). `ff-pr merge`, the merge-on-green
pilot and a raw `gh pr merge` in an FF Factory worker's shell now run `pr_evidence.py --repo <repo> --pr <n>` themselves
on a Final-Factory/FinalFactory PR and refuse on anything but exit 0, naming the failing lines (w3088, ff-factory
machine/evidenceGate.ts: #3180 merged on green after `pr_evidence.py --pr 3180`, with no `--repo`, printed only a usage
error). A usage error is not a verdict: always pass both `--repo` and `--pr`, and read PASS before you call the evidence
checked. Outside FF Factory, or on an ff-pr older than that, `ff-pr merge` reads CI, not the
verdict: gate it the same way (w1684, #2148: `... --comment 2>&1 | head -2; ...; ff-pr merge` merged on a FAIL; w2083, #2484: `pr_evidence.py ... 2>&1 | tail -3 && gh pr edit ... && ff-pr merge` merged on a stale-copy FAIL). A
draft checked with `--body-file` needs the PR's files too (`--repo`, `--pr`; before 1.29.82 it ran with none, so the
Balance and Used by rules never fired on the draft). `--comment` posts the verdict on the
pull request, so there is a record, timestamped before the merge, of what the evidence was. Run it
again after you change the description. A FAIL means fix the evidence or the claim, not the
wording.

`--audit --since 2026-10-01` lists merged pull requests with their verdict and whether a PASS
comment existed before the merge. A reviewer, or an orchestrator's worker, can run it over the
changes going into a release.

What the script cannot do: judge whether you looked carefully. It checks that the claim, the
basis and the place to look are written down, that nothing is pending, and that a visual change
names a built player, the event's frames and the intended look.

## After the merge: close the request

When the PR serves an FF Factory request (its `Request: wNNN` line) and every step after the merge
is finished too, end your report with a line `DONE: wNNN` and say there how each step after the
merge went; while one is left, say which instead. The ledger closes the request on that line
([say DONE per request](../lessons/say-done-per-request.md)).

Lessons behind this list:
[merge your own pull request](../lessons/merge-your-own-pr.md),
[no merge before the review](../lessons/merge-your-own-pr.md#no-merge-before-the-review-913-2026-10-02),
[a visual fix is verified by looking](../lessons/visual-fixes-are-verified-by-looking.md).

**Before you merge a remote branch you took over, read what it adds** (w5177, 2026-11-23): `git log HEAD..origin/<branch>`; an FF Factory auto-save of a red leg in progress reverts the fix ([lesson](../lessons/merge-your-own-pr.md#a-red-leg-that-swaps-files-in-the-sandbox-can-be-auto-saved-as-a-commit-that-undoes-the-fix-w5177-2026-11-23)).
