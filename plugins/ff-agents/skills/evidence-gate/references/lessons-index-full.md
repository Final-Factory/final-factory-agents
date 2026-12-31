# evidence-gate: the full lessons index

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Lessons: the rules this team paid for

One file each under `lessons/`: the rule, why (the incident, dated), how to apply.

- [One change for every worker and every OS](../lessons/clean-up-after-yourself.md#one-change-for-every-worker-and-every-os-a-one-machine-fix-goes-into-the-shared-code-w6996) (lothsahn, 2026-11-29, w6996): a worker, machine, installer, CI-script or runner-tooling change is built for Windows, macOS and Linux together; an OS is left out only for a missing capability shown in the PR; a staged rollout ends on for every worker and OS; machines differ only in their config files; a fix found on one machine goes into the shared code, installer or updater, never stays a hand fix there (ffu #1207 and #1224, w5616).
- [Standard upgrades go through the installer and updater only; the ops worker's hand work only fixes problems](../lessons/clean-up-after-yourself.md#standard-upgrades-go-through-the-installer-and-updater-only-the-ops-workers-hand-work-only-fixes-problems-w7777) (lothsahn, 2026-12-02, w7777): a switch, protection, tool or layout change meant for every worker is built into each OS's installer and updater with per-machine values from the machine's config, so a plain install or update brings a machine to the standard; a drifted or lagging machine is brought up by its update; the ops worker or a person by hand only fixes a broken machine the update cannot fix now, never carries a standard upgrade or rollout step.
- [C: helpers are installed by the installer, called by workers, written by nobody else](../lessons/clean-up-after-yourself.md#c-helpers-the-installer-installs-them-workers-call-them-nobody-else-writes-them-w6598) (lothsahn,
  2026-11-27, w6598): the C: rule stops data leaving the system drive and changes to it, not running a helper; workers
  write only inside ffw, read no data off C:, and call the installer's helpers (`C:\ProgramData\ffsb-helpers`, or its
  link or broker) without modifying them. A fix that needs C: is such a helper, never a hand-write and never "can't".
- [A failed call changes its form before it runs again](../lessons/settle-your-own-guesses.md#a-failed-call-changes-its-form-before-it-runs-again-w4501-2026-11-17):
  lothsahn, 2026-11-17 (w4501): read the error, name its cause, change the call; an identical retry only for a transient
  you can name. 8 hours of transcripts held about 49 unintended Bash exits, about 36 Unity calls sent before the bridge
  was up and about 13 `execute_code` compiles failing on a short type name.
- [Idle at most 60 s before a leg, never wait for a temperature](../lessons/settle-your-own-guesses.md#idle-at-most-60-s-before-a-leg-never-wait-for-a-temperature-w100053-2026-12-27): then run
  whatever the temperature is; alternate the sides and log heat per leg (lothsahn, w100053).
- [Hold the bench lock as briefly as the question allows](../lessons/settle-your-own-guesses.md#hold-the-bench-lock-as-briefly-as-the-question-allows-w1628-2026-10-20): lothsahn,
  2026-10-20: "A benchmark with 90% fidelity that runs twice as fast as better one is likely the right choice." The
  shortest run that answers the question, early stop, shared tickets for untimed work (w1628: BEAST held 15.5 of 16 h);
  "Get them all to shorten their plans a lot", "if they have sufficient signal, just make a decision"; since w1832 the
  queue itself ends a turn while someone waits (30 minutes exclusive, a shared group's hour, a 5-minute warning first),
  and exclusive is only for exact timings or the whole machine.
- [Research the decision, not the topic](../lessons/research-the-decision-not-the-topic.md): the
  Reddit caps came from a topic survey; nobody asked what bid wins US auctions. Label every basis.
- [A CI or build safeguard is removed only after you know why it is there](../lessons/research-the-decision-not-the-topic.md#a-ci-or-build-safeguard-is-removed-only-after-you-know-why-it-is-there-w4817-w5025-2026-11-21):
  before a change turns off, skips or removes a check, cache purge, compile mode (Burst, IL2CPP), test category or
  other CI or build safeguard: find why it is there (blame, docs, the PR that added it), say what coverage is lost,
  prefer a fix that keeps it (wait for Burst, not Burst off), and hand a removal up as a decision instead of merging
  it. w4817 (#3988) stopped the nightly's ShaderCache purge and w5025 (#4111) turned Burst off in pre-1.0's gate, both
  to make CI faster; lothsahn reversed both.
- [A change that reverses a person's recorded design asks that designer first](../lessons/research-the-decision-not-the-topic.md#a-change-that-reverses-a-persons-recorded-design-asks-that-designer-first-w1290-w4937-w5096-2026-11-22):
  before you change behaviour, look for a person's recorded design (a comment quoting them, git blame and log, docs,
  tests naming it); a change that reverses it does not merge on a non-owner's word: ask the designer, saying who asked for which, and write `Design reversal: asked <person> (<where>)` or `none`. Search the
  same way before asking a UI or behaviour question. w1290 (#1731) replaced Ben's Overdriver formula; w4937 (#4052)
  reversed his w2097 E rule beside the comment quoting it. Ben: "please stop regressing this". Either owner's own
  explicit ask is the designer's word, and lothsahn's beats Ben's earlier design (w3510): note the departure, never hold
  for Ben (w5370 #4286, w5220 ffu#1047).
- [Build the pick the person saw](../lessons/research-the-decision-not-the-topic.md#build-the-pick-the-person-saw-its-still-checked-against-their-words-w1323-w2580-2026-10-31):
  a pick is named by its still and what it shows, checked against the person's own words before building, and the
  PR shows the build beside the picked still (`Picked:` line, `pr_evidence.py`; `--pick` before building). w1323
  changed the classic assembler when Ben's screenshot showed the new one; w2580 built mock C's bottom-centre tiles
  when Ben, whose C and D stills had not rendered, meant the bottom-left card his words described.
- [Settle your own guesses](../lessons/settle-your-own-guesses.md): Ben wants agents mostly
  autonomous; he confirms money, reserved actions and real forks, and is not a way out of research.
- [Look early, by breakdown, against a written expectation](../lessons/look-early-by-breakdown.md):
  four checks of totals said "nothing wrong"; the country table at 21.6 hours showed the failure.
- [A visual fix is verified by looking](../lessons/visual-fixes-are-verified-by-looking.md): a built
  player, a clip that contains the event, the intended look in the person's words; `watch_video`
  is a second opinion; also hunt for what should not be there (ghosts, leftovers, overlaps, z-order) before saying "matches" ([section](../lessons/visual-fixes-are-verified-by-looking.md#hunt-for-what-should-not-be-there-w895-w1015), w895, w1015); new art matches the art language: two solid main colours + one bright bloomy HDR accent, a highlight is the object's own emissive/rim light, never a world-space halo or UI-like indicator, compared side by side with a named reference asset ([section](../lessons/visual-fixes-are-verified-by-looking.md#new-art-matches-final-factorys-art-language-w1066-w1241), checklist 5c; w1066, w1241). A glow is measured against a powered mass driver in the same built-player frame with the game repo's `scripts/feel/glow_compare.py` before it goes to the requester ([section](../lessons/visual-fixes-are-verified-by-looking.md#a-glow-is-measured-against-a-glowing-reference-in-the-same-frame-w1323), checklist 5d; w1323). Every "it's gone" or "it happens" ("no z-fight", "ships spaghettify") names a 1:1 crop or a slowed segment of that moment, over every surface the effect overlaps (terrain, structures, other VFX), and the fresh critic gets it as a question; `pr_evidence.py` checks the `Close-ups:` and `Surfaces:` lines, `--note` a review note before `publish_review` ([section](../lessons/visual-fixes-are-verified-by-looking.md#every-its-gone-is-shown-close-up-against-every-surface-w1567), checklist 5g; w1470, w1567). A transition ("stretches into", "swallowed", "stays lit as itself") is every frame of it, cropped on the object, until its end state, from `transition_strip.py`, and a second opinion's "disappears" is cleared only by that strip, never a 0.2 s sheet ([section](../lessons/visual-fixes-are-verified-by-looking.md#a-transition-is-stepped-every-frame-on-the-object-and-it-disappears-is-cleared-only-that-way-w1686), checklist 5h; w1470, the Guardian vanishing mid-swallow, w1686). The same strip run with `--track X,Y` frames a one-frame jump or a creep-then-lunge in the object's place and a turn to colours that are not its own, and the critic is asked both ([lesson](../lessons/visual-fixes-are-verified-by-looking.md#a-transition-keeps-its-place-and-its-colours-w1816), checklist 5i, 5j; w1685, Ben: "it suddenly jumps to the center of the black hole and then also becomes that purple", w1816).
- [A before-and-after of a view that moves with game time is shot at one heartbeat](../lessons/visual-fixes-are-verified-by-looking.md#a-before-and-after-of-a-view-that-moves-with-game-time-is-shot-at-one-heartbeat-w2469): two legs compared still for still wait for the same game heartbeat before each shot, never a wall time after launch (checklist 5m; w2469, a fog A/B that differed by 46.7 at wall time and by under 2.4 at one heartbeat).
- [Hero art is creative and detailed](../lessons/visual-fixes-are-verified-by-looking.md#hero-art-is-creative-detailed-and-different-w1470-w1466): a new model or hero VFX
  (w1470 Singularity Lance, w1466 Urso Ballista; Ben: "this is the end game weapon that needs to look really cool ...
  be creative with this", "we need high quality models") first comes as 2 or 3 different concepts, a literal object
  (bow, disc) is reinterpreted for space, the detail is compared in one still with our best models of the class, a new
  weapon's projectile and impact are compared with the Railgun's and Plasma Bolt's (reuse called out), and the verdict
  says what makes it distinctive (checklist 5e). A third correction (w1475 shield effect: "more subtle and tighter to the
  ship itself ... be creative and be more high quality (but performant)") made it a tool check: `pr_evidence.py` fails a
  PR that adds a model or effect art without a filled `Hero art:` line (concepts and pick, detail comparison, how it
  differs, distinct, measured cost; merge checklist), and checklist 5f is the reviewer's read; publish the concepts
  before any build-quality clip (w1497).
- [Recreated art is graded on the game's screen and by the art language](../lessons/visual-fixes-are-verified-by-looking.md#recreated-art-is-graded-on-the-games-screen-and-by-the-art-language-not-by-a-file-w2895):
  art that rebuilds something the game shows (FFU's rebuild of FF1, a pack stand-in) is graded against a capture of
  it in the built game (light, bloom, camera, placement), never only its file or the pack, and by the two colours
  plus HDR accent before closeness; no capture, the critic says so; a flaw back round after round brings Ben 2 or 3
  different takes, not another near-match (checklist 5o; w2895: "it doenst look right"). `pr_evidence.py` fails FFU
  art (`art/`) without `Reference capture:` and `Art language:`.
- [New models are checked at scale, in the game](../lessons/visual-fixes-are-verified-by-looking.md#new-models-are-checked-at-scale-in-the-game-beside-their-neighbours-w2204): a new or changed
  in-world model (item, structure, ship, projectile, pickup) gets a built-game still beside its existing neighbours at
  gameplay zoom (an item on a connector and in an inserter hand), and its size matches theirs; a still of it alone or an
  editor preview does not count (Ben, w2204, after #1596's Repair Pack: "the repair pack connector item is comically
  large. make sure you test these visually when you add new models to the game in the future"). `pr_evidence.py` fails
  a PR that adds or changes a model without a filled `Scale:` line (checklist 5k), and the critic asks "is it in scale
  with its neighbours?".
- [No merge before the review](../lessons/merge-your-own-pr.md#no-merge-before-the-review-913-2026-10-02): "pending" is not done.
- [Merge main into your PR branch only on a conflict](../lessons/merge-your-own-pr.md#merge-main-into-your-pr-branch-only-on-a-conflict-w7947-2026-12-03) (w7947): never to refresh CI or before merging; main's batch catches the rest.
- [Don't dispatch main's full CI batch on an ffu PR branch](../lessons/merge-your-own-pr.md#dont-dispatch-mains-full-ci-batch-on-your-ffu-pr-branch-w7944-2026-12-03) (w7944): rely on the PR's CI; one named-reason dispatch at most.
- [Merge your own pull request](../lessons/merge-your-own-pr.md): verified and green means merge;
  hold only for exceptional risk or a timing reason, and say which and when. A save version bump with its old-save load test green is not a risk (Ben, 2026-10-23, w1826: backwards compatibility is the gate). mechanics: check `git branch --show-current` after a wait, gate `gh pr merge` on a passing check: in an FF Factory worker `ff-pr merge`, one call (w1478; its vault token cannot read checks and the guard refuses `gh pr checks`, w2015); elsewhere `gh pr checks N && gh pr merge N --match-head-commit <sha>` (exit 8 is pending; w864), post the verdict only from the newest ff-agents (w807); a red check that is not your change, and `not our ref` at checkout ([section](../lessons/merge-your-own-pr.md#a-red-check-that-is-not-your-change-read-the-failing-test-then-the-cause-w1337-2026-10-15), w1337).
- [Port to pre-1.0 only hangs, crashes, desyncs or what was asked](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#port-to-pre-10-only-hangs-crashes-desyncs-or-what-the-request-names-w6507-2026-11-27):
  a hang, crash or desync fix is cherry-picked to `pre-1.0` by default (a high-risk port says so instead); anything
  else only when the request names 0.50 or pre-1.0; otherwise master only, no cherry-pick, and no asking whether
  (w6507, lothsahn 2026-11-27).
- [What is in a player's build is checked by running it](../lessons/whats-in-a-players-build-is-checked-by-running-it.md):
  "X is (not) in Build N / on branch Z" rests on running that build or its exact commit and opening X, never a grep or
  git ancestry (else: guess, naming the build to run); asked to investigate, run the check (an orchestrator files it in
  the same turn); a player-facing fix's DONE says `Ships in:` and `pre-1.0:` (`build_claim_check.py`; w1770, after
  #1760's tabs were called in Build 111 from git and players had none). Where a release lands: a master bump on
  `development`, a 0.50.x pre-1.0 bump on `pre-release` (w6522), nothing sets the default; run `release-status.py`, never recall it
  ([section](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#where-a-release-lands-is-read-not-recalled-2026-10-03)). A tech reward or tech-gated content reaches players only when its tech is in the shipped tree
  (`TechTree.cs:19` drops `_disabled` and toggled-off techs); check it and see the path fire on a live load before you call
  a bug player-facing ([section](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#a-tech-reward-reaches-players-only-if-its-tech-is-in-the-shipped-tree-w4435-2026-11-16), w4435).
- [Ask before content goes live](../lessons/ask-before-content-goes-live.md): a build that makes major new
  content live on any Steam branch (1.0, a toggle on by default, an open beta) waits for the person's go for
  that moment, even on an agreed plan; a brief or PR that changes what a branch serves by default names that
  go (w1453: 1.0.0.0 reached `development` before Ben's Steam event; release checklist 1b).
- [A release after work items builds on the tip](../lessons/a-release-is-done-when-its-notes-are-posted.md#a-release-after-work-items-has-no-a-or-b-card-w2536): a release
  asked for after work items has no A-or-B card; it is blocked on them and bumps on master's tip once they merged, and
  asks the person only if one closes without a merged change (lothsahn, w2536: "If someone asks for a release after a
  workitem or set of work items, always build off the tip when those work items merge."; "Because they need to have
  those there."). Release checklist 0.
- [A release is done when its notes are posted](../lessons/a-release-is-done-when-its-notes-are-posted.md):
  live on its branch AND the patch notes posted as Max in #dev-patch-notes (`post_as_max`, any
  machine); a failed post stays an open step in the report, with FFBox's reason. The notes are for
  players only (features, fixes, balance, performance, platform support), never branches, the dev flow,
  CI, merge queue, FFBox or agents (Build 101, w1190); `release_notes_lint.py` runs before the bump and
  before `post_as_max`. A line about a change behind a feature toggle never ships either (every toggle is
  off for a release player: Build 104's "Mobile stations take their bots and barges with them", w1242):
  `release_notes_check.py <notes> --repo <game clone> --range <prev>..<release>` flags both kinds and runs
  before the bump and before `post_as_max` ([section](../lessons/a-release-is-done-when-its-notes-are-posted.md#patch-notes-list-only-what-players-can-use-build-104-w1242)).
- [The patch notes never wait on a Steam branch](../lessons/a-release-is-done-when-its-notes-are-posted.md#the-notes-never-wait-on-a-steam-branch-w2431-w2440): "live"
  is LANDED on the branch the lane sets, `development` included (a pre-1.0 hotfix: BUILT); the notes post then, the
  first check counts from then, and a person's branch move is never a precondition or a question (lothsahn on w2440:
  "It's a dev build but you still upload the patch notes ... We've done that for ages"; on w2431: "Add the patch notes
  now"). `waiting_on_person` refuses a branch card.
- [What still reaches a person](../lessons/clean-up-after-yourself.md#what-still-reaches-a-person-counted-w5148-2026-11-22)
  (w5148, 21 questions counted over 30 days): no zsh-only expansions, no `$(` in grep patterns, delete only paths
  written out, one leading `cd`, edits through the Edit tool ([delete checklist](../checklists/delete.md) item 8).
- [On Windows, delete a tree that may hold a junction with `rd /s /q`](../lessons/clean-up-after-yourself.md#on-windows-delete-a-tree-that-may-hold-a-junction-with-rd-s-q-never-git-bash-rm-rf-w6252)
  (w6252, measured): Git Bash `rm -rf` follows a worker's `mklink /J` junction (`\??\Global\`) and deletes its target;
  `rd /s /q` and `fs.rmSync` do not ([delete checklist](../checklists/delete.md) item 9).
- [Keep rm out of long commands](../lessons/clean-up-after-yourself.md#keep-rm-out-of-long-commands-w63-w194-w1097): a deletion chained
  into a long command waits on a permission prompt nobody sees; in bypass mode only an `rm` of
  `$VAR/*` or `$VAR/{a,b}` (or a critical path) asks (measured, w1097). A new folder per run,
  multi-step logic in a script file in `$TMPDIR`, the game's settings and saves through
  `scripts/game_data.py`.
- [Public copy sounds like the person](../lessons/public-copy-sounds-like-the-person.md): short, plain, their voice,
  every line earning its place, and a fresh critic before anyone sees it; a clean word lint passed w1825's "LLM speak"
  (2026-10-02, w1825, w1926; [checklist](../checklists/public-copy.md)). Text to paste goes in the chat as plain text, no
  code block or formatting ([section](../lessons/public-copy-sounds-like-the-person.md#text-for-the-person-to-paste-is-plain-2026-10-02)).
- [Review media goes inline](../lessons/visual-fixes-are-verified-by-looking.md#review-media-goes-inline-never-as-a-bare-path-w1384): publish preview images, screenshots, visual comparisons, and clips via `publish_review` (`/srv/fff/review/<topic>/<file>.png`), never `publish_attachment` (`att_` links, reserved for non-visual downloads like logs/saves/CSVs/zips); matching paired frames (same camera/view/crop) with clear labels for scrollable `stills` (`{path, look_at, sides}`) in decision cards; every still and clip inline as `![name](<absolute path>)`, a folder as its files, never a bare path (w1384; lothsahn, 2026-12-31, w100443 / w100450).
- [Say what an id is, every time](../lessons/say-what-an-id-is.md): w293, #972, a sha or a sandbox
  name means nothing to a person; put what it is beside it, every time.
- [Lessons belong in the harness repo, written before DONE](../lessons/lessons-belong-in-the-harness-repo.md):
  every DONE carries `Learned:`; a correction or reopen gets a check; the strongest home first (tool,
  checklist, skill, the doc beside the code); a second correction of a kind is filed by the
  orchestrator (w741: five rounds of Deck UI corrections before a check changed). A GitHub 403 on a token for a
  permission or repository not on ff-factory's `shared/githubRequirements.ts` is added there in a PR, so the portal's
  banner asks for it (w904).
- [Verify simulation at a slow host's frame rate](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md):
  per-frame code writes no simulation state; prove a move with a frame-without-heartbeat test and a
  multiplayer run whose host is held near 20 fps (w342/w356: a Steam Deck host forked alone).
- [Name a decider only from the sender line](../lessons/name-a-decider-only-from-the-sender-line.md):
  an approval, hold or decision gets the name on its message's `[from …]` line or the ledger's
  requester; none means "unconfirmed" and ask (w389: a bare message became "Release hold lifted (Ben)").
- [Reproduce under the reporter's conditions](../lessons/settle-your-own-guesses.md#name-a-cause-only-from-a-repro-under-the-reporters-conditions-w844-w2448-2026-10-28): list the reported
  conditions beside the repro's before naming a cause; an unmatched one means "contributing factor" (w844: late
  versus never flew out; w2448: judder measured only with the mod loaded).
- [Check the other system's live config](../lessons/check-the-other-systems-live-config.md): a tool's
  sentence about what another system does is a guess until that system's own config says so (w412:
  "automatic investigations are not built yet" while FFBox's `intake.auto` was on); what FF Factory itself did
  comes from `portal_logs`, not from the code (w920).
- [Check who uses a shared shader or material](../lessons/check-who-uses-a-shared-asset.md): run the
  game repo's `scripts/asset_usage.py` before the edit; more users than the target means a new
  shader or material for it, or a built-player before/after of every user; the PR's `## Used by`
  lists them and `pr_evidence.py` and CI fail without it (w410: one sprite-shader edit for the
  Alt-view icons darkened every range ring in Build 77).
- [A discarded cache is a rebuild](../lessons/clean-up-after-yourself.md#a-discarded-cache-is-a-rebuild-prune-only-stale-entries-measure-the-cost-state-it-in-the-pr-w2765): before a change deletes
  build state (BurstCache, BuildCache, Library, CI caches, outputs) or adds a rebuild, prune only stale entries
  (a wipe is a last resort), measure the rebuild's CPU and wall time, and state it in the PR; the build machines
  have no spare CPU (w2275: a separate 25-minute cache build; w2752: the clean-up wiped Burst and build caches whole).
- [Every timing measurement holds an exclusive ticket](../lessons/settle-your-own-guesses.md#every-timing-measurement-holds-an-exclusive-ticket-w1923-2026-10-23): not only a
  bench script's leg but a snippet that reads a clock in the editor (`unity-bridge.py eval`, MCP `execute_code`), in-job
  counters, a local Performance test and a profiler capture; `unity-bridge.py --timed` for one call, `bench_queue.py
  timed` across calls; the game repo's tools and FF Factory's guard refuse it without one (w1923: w1892 timed a Burst job
  in its editor for an hour on a LothDesktop at 100% CPU with none).
- [Harness tests never take a real exclusive bench ticket](../lessons/settle-your-own-guesses.md#hold-the-bench-lock-as-briefly-as-the-question-allows-w1628-2026-10-20):
  FF Factory's own bench, yield or priority code is tried with its unit tests or a queue under your `$TMPDIR`, never
  with `bench_lock --timing`/`--machine` on a shared machine (w1894: a test ticket on BEAST ended w1826's host build).
- [A check proves the outcome, in every state, on the claimed path](../lessons/measure-against-what-the-player-sees.md#a-check-proves-the-outcome-in-every-state-on-the-claimed-path-w2976-2026-11-03):
  a fix's proof, a nightly check or a merge review's verdict shows what a player would see broken: a toggle on and off in
  a built player, the PR's claimed path first; combat by an enemy's health dropping, never a target acquired; a HUD
  layout with chat lines and the map up at 1920x1080, 1280x800 and 1280x720. A red check made green by changing the
  check is the suspect, and a merge with no review job is a named miss (w2976: four regressions of Loth's 2026-11-03
  playtest passed the nightly and its merge review; checklists merge.md and ui.md item 11).
- [Check every kind of object shared presentation draws](../lessons/check-every-kind-of-object-shared-presentation-draws.md):
  a change to the selection boxes, highlights, icons or panels is verified on every kind of object
  they draw, spinning and moving ones included, and a discriminating component is counted against
  every archetype that carries it (w586: w453 turned every `Placeable`'s box with its target, so
  comet fragments' boxes spun from 0.50.0.80).
- [A hide hides everything the thing carries](../lessons/check-every-kind-of-object-shared-presentation-draws.md#a-hide-hides-everything-the-thing-carries-proven-by-a-census-w2210):
  a hide, cull or visibility change lists every visual the thing carries, its children and the entities that follow it,
  and proves it with a built-game census of what is still drawn inside its bounds, expect 0, on a `Hidden census:` line
  (Ben, w2209, after F7 left connector items, the hover field, then shields and engines: "and anything else, you keep missing
  stuff").
- [Design and mock player-facing work before code](../lessons/design-and-mock-player-facing-work-before-code.md): a
  short design, mocks beside FF1's equivalent screen (2 or 3 options where the look is a choice), a fresh critic and the
  person's pick come before any code, and a stand-in look never ships (Ben, 2026-11-12, w2895 and w4008: "this is
  supposed to be a professional level game, surpassing ff1"). Plan and fan-out rows that are player-facing start there.
- [FFU matches FF1 only when a worker has played both](../lessons/visual-fixes-are-verified-by-looking.md#ffu-matches-ff1-only-when-a-worker-has-played-both-w7584-w7588-w7589): FFU work a
  player sees or does is done only when a worker has played the real FFU player build beside FF1, on Windows, in a new
  single-player game started as a player starts it (code reads, feature lists and watcher stills with no ship do not
  count); what FFU draws that FF1 has takes FF1's models, textures, shaders or sounds, shown in an FFU-beside-FF1 still
  at the same zoom graded by a fresh critic; a gap audit lists every drawn kind not on FF1's art (ffu's `ff1_art` test)
  and every difference seen in play (lothsahn, w7584: "The asteroids look like blobs.  You were supposed to use the
  models from FF1"; w7589: "These are *really* basic things.  How did they all get missed?"; checklist visual.md 5p).
- [Judge every UI still by eye](../lessons/verify-ui-with-full-content-like-a-player.md#judge-every-still-by-eye-before-the-person-sees-it-w1386-w1296-2026-10-16): before a still goes to a person, one line
  per still on whether anything looks broken or poor (stretched controls, mostly empty windows, overlapping labels, text
  dumps), apart from every before/after comparison; `ui_layout.py shape` measures the first two and walls of text; a
  redesign goes out as 2-3 options built from the game's best dialogs (w1386: a 485x23 switch passed as "Same both
  sides"; w1296: round 3 nudged spacing; Ben: "the light panel is really messed up obviously", "looks terrible. you can
  do better", "reuse components when you can damnit"; checklist ui.md 27-29). And a fresh critic, never the author, grades
  every still from a pack of crops, reference panels and the person's words before a person sees it, with `ui_look.py
  colour` clean against the before (w1399: three rejected screens all said "Looked: yes"; round 2's see-through chips drawn
  delta E 13.6 off their twins in a plain row; UI alpha blends in linear space here; checklist ui.md 30-31). And the
  window is measured and judged beside a reference window of the game's: one family of corner radii, the header at the
  other titles' size on one line, the same edge padding (`ui_look.py family`; w1761, Ben after a fresh critic passed it:
  "i dont like the differing border-radius values all smashed together"; checklist ui.md 33;
  [lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-window-is-judged-beside-the-games-other-windows-corners-header-padding-w1818-2026-10-23)).
- [A child popup over its own window is by design](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#a-child-popup-over-its-own-window-is-by-design-w4504-2026-11-16): a picker
  or dialog a window opened for a choice covers that window by design. It is never a flaw, never STANDING and never
  handed up, while the same popup over another window or the HUD is still graded; `ui_layout.py check` counts it as
  `child popup` (w4504, lothsahn: "Never worry about overlap in cases like this.").
- [Verify UI with full content, like a player](../lessons/verify-ui-with-full-content-like-a-player.md):
  every screen and sub-view in a late-game save, whole, on the classic look, still in a real-rate
  clip, each still checked against the requester's words (w718: the w644 hub, #1251, passed a tour
  of "opens, fits, 9 px" stills; on Ben's Deck it was navy, Crafting one row, no tech grid; w764: ten photos of
  a real Deck found eight faults the tour's census had no count for, so a player's photos are tests; w770: a Deck-facing change is "verified on a real Deck" (who, Steam client and SteamOS
  versions, what they saw) or "not verified on a real Deck", never a bare done on a tour, and `pr_evidence.py` fails the PR
  without a `Real Deck:` line, [checklist](../checklists/deck.md): w684's glyph fix passed a tour and Ben's Deck showed none,
  w767's resolution bug is invisible to a tour that forces its size).
- [A resize brings candidate sizes side by side](../lessons/visual-fixes-are-verified-by-looking.md#a-resize-brings-candidate-sizes-side-by-side-not-one-new-size-w3243-w2195-w3316):
  "too big" or "too small" gets 2 or 3 labelled sizes in one still per zoom, from a built game; match a visible reference (w3316).
- [A UI change leaves the rest of the screen as it was](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md):
  a layout census before and after with the whole HUD up: no new overlap between always-on HUD
  blocks (a panel the player opens may cover the HUD: Ben, w742), no anchored cluster
  drifting over 2 px, every touched panel measured against a classic one; run the released
  `pr_evidence.py` (w733: the minimap buttons drifted, a slide-out covered the hotbar, and #1272's
  navy passed a check older than the release that would have failed it); and nothing moves that the
  brief did not ask to move, every move listed and asked for in the brief's own words (w826: #1280
  pushed the objectives card under the Station strip, #1282 moved the Station Info box to the top left;
  Ben: "i didnt tell you to move that"); w894: the hard rule, no "justified" moves, quotes checked against the
  brief, the docked layout censused, and the places Ben fixed pinned (`hud-pins.json` in the game repo, `scripts/nightly/ui_layout/`) because the dock had
  kept Station Info and the hover card top left since w772 and every parent-based diff called that normal.
- [Options move only what the person named](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#options-and-mocks-move-only-what-the-person-named-w1429-2026-10-17): the hard rule holds
  for every option and mock offered, not only the pull request (w1429: on w1386 the round-3 options A, B and C each moved
  the station controls panel after Ben said "keep the station controls where they were"); `ui_layout.py options` against
  master's census drops every option with an unnamed move, and the ui-critic fails it (checklist item 32). A screen with
  no census (a web page, an FF Factory portal mock) is checked on its stills: `still_moves.py before.png option.png
  --named <the rectangle the person named>` (w4153: two critic rounds found a grown sidebar block and a shrunk panel by eye).
- [Window overlaps are measured by the tool, not by eye](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#window-overlaps-are-measured-by-the-tool-not-by-eye-w981-2026-10-11): `ui_layout.py
- [A fix that clears one overlap must not land on a window that was clear](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#a-fix-that-clears-one-overlap-must-not-land-on-a-window-that-was-clear-w1911-2026-10-24): `unity-ui/window_changes.py` lists NEW COVER, RESIZED and moved windows between two censuses; a gate FAIL on window overlaps is a regression, and a case with no free way is a fork with stills (w1911).
  overlaps` counted only always-on HUD blocks, so the Station strip standing 11 px over the Player Inventory (w961, #1444;
  22 to 45 px on develop with w978) read 0 and a worker measured rects by hand (w981); now every open window against the
  HUD and each other is the `Window overlaps:` line, allowed only by a quoted `hud-clusters.json` `windowOverlaps` entry (game repo, `scripts/nightly/ui_layout/`),
  and `pr_evidence.py` fails a new or kept one ([UI checklist](../checklists/ui.md), item 24).
- [UI overlaps follow the layer order](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#ui-overlaps-follow-the-layer-order-higher-over-lower-is-by-design-w2150-2026-10-25): "Before calling an overlap a defect, name both elements' layers; higher-over-lower is by design (Ben)". The game world, then HUD info
  (Station Info, the Objectives card and the tutorial), then station and structure windows; higher over lower is not a
  finding (Ben's third correction of the kind, 2026-10-25, w1911/w1966: "Think of it in layers. Station UI is a higher
  layer than tutorial or station info. You don't need to fix this"; PR #2434's two-request fix closed unmerged).
- [Text is covered by its drawn bounds, not its box](../lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md#text-is-covered-by-its-drawn-bounds-not-its-box-w727-2026-10-11): the Technology tab's "Excess Research 0.0" label ran half under the hub's tab bar and every census check read 0, because the census held RectTransform boxes only (w727, #1291); now the census records `textRect` and `ui_layout.py covered-text` flags a text of an opened screen under an opaque element (checklist item 26).
- [Measure against what the player sees](../lessons/measure-against-what-the-player-sees.md): a
  placement metric is checked against the drawn surface or outline, computed independently of the
  code under test, never against the code's own answer (w587: w176's impacts scored 0.0 u against
  the simulated hit point while they landed inside the hull).
- [Say DONE per request](../lessons/say-done-per-request.md): end a report with `DONE: wNNN` only when
  every step of the request is finished, post-merge steps included; answer a wrap-up or "Is it
  done?" with DONE or what is left (w419: w342 stayed open with its work done).
- [Close what other work superseded](../lessons/say-done-per-request.md#close-what-other-work-superseded-naming-what-covers-it-w3248-2026-11-06): a PR or work request you found fully
  covered by other work is closed with a note naming what supersedes it (`gh pr close --comment`, a `SUPERSEDED: wNNN by
  <what>` report line), never left open because no PR of yours replaces it (w3248: #3254 left open, covered by #3244).
- [A fix PR names its reports](../lessons/a-fix-pr-names-its-reports.md): a
  `Discord: <thread or message link>` line before it merges, and `RESOLVED: already fixed by PR #N`;
  FFBox tells the reporter from those only (w436 / #1076 went untold). And a `Report: <id>` line per
  player crash or desync report it fixes, or the id as a request subject; a brief's ids claim nothing,
  and FFBox keeps the report open (w414 / #1064 left two Build 76 crash reports NEEDS-INFO). Every bug thread has an
  owner ([section](../lessons/a-fix-pr-names-its-reports.md#every-bug-thread-has-an-owner-w1783-2026-10-22), w1783): a
  sweep covers every thread in its window, not titles someone picked, and an owner's acknowledgement in any words is a
  filed request (FF Factory's coverage check and owner watch now do both).
- [An FF1 game change is reviewed by a person before work starts](../lessons/a-fix-pr-names-its-reports.md#an-ff1-game-change-is-reviewed-by-a-person-before-work-starts-w100240-2026-12-28)
  (lothsahn, w100240): no worker starts or merges one without a yes, crashes, hangs, stalls and desyncs excepted; a bug you
  find is a brief you hand up, and the PR carries a `Game change:` line `pr_evidence.py` checks.
- [Max speaks in a bug thread only when asked](../lessons/a-fix-pr-names-its-reports.md#max-speaks-in-a-bug-thread-only-when-asked-w2711-2026-10-31)
  (lothsahn, w2711: "Stop"): a worker posts as Max in a #bug-reports, dev_bug_reports or feedback thread only when someone
  there mentioned Max or a person asked for that post; a save or a repro step it needs goes in its report as a blocker
  ([public copy](../checklists/public-copy.md) step 0).
- [A crash inside a GPU driver is not "nothing to fix"](../lessons/settle-your-own-guesses.md#a-crash-inside-a-gpu-driver-is-not-nothing-to-fix-until-four-checks-are-done-w956-2026-10-13): date the
  driver, read the CPU from the dump, measure the game step that fed it, look for a guard (w956).
- [Listeners start from a stable path or bind loopback; a clip is checked for system dialogs](../lessons/clean-up-after-yourself.md#a-listener-binds-127001-or-runs-from-a-stable-path-never-from-tmpdir-w1742):
  bind what you start to 127.0.0.1, take node from PATH (the root's `tools\node`), never a runtime unpacked into
  `$TMPDIR`, run players only from their slot (`player_slots.py firewall` names a missing rule), and look at a frame of
  every clip for a firewall, UAC or crash dialog before publishing it (w1742: node copies in temp folders prompted on
  lothdesktop; a slot2-0 prompt covered all 12 of w1722's clips on BEAST).
- [Delete the big things you made before DONE](../lessons/clean-up-after-yourself.md) (Ben, 2026-11-08, w3686: "Please address
  this problem with a harness update so you're cleaning up after yourself"). Before DONE and before ending a long turn,
  delete the temp files, test data, build outputs and repeat-run artefacts you created; never leave GBs in tmp. Use a plain
  `rm -rf "$TMPDIR/<name>"` with every path written out, which asks nobody (w913: "Random clean up commands take a lot of
  approvals"). Check with `du -sh "$TMPDIR"`; FF Factory warns above 15 GB. On 2026-11-08 V:\ffw\tmp held 102.6 GB, 56% of it
  scratch game clones and 19% cargo targets (measured). Never `player_slots.py prune`; each test leg writes to a new
  `$TMPDIR/<leg>-<timestamp>` (w1097). Low disk on a machine is fixed by the harness or by filed clean-up work, never by
  asking a person (w596/w626).
  Measure Windows folders with robocopy `/L` on the install drive only, never Git Bash `du`, and look for your own tool processes that a stopped shell left running ([section](../lessons/clean-up-after-yourself.md#measure-windows-folders-with-robocopy-l-not-git-bash-du-w1561), w1561).
  Hunt a disk writer with single-link files: the daemon's hardlinks give every clone one shared mtime, so `find -mmin`
  and per-folder `du` show untouched clones as written ([section](../lessons/clean-up-after-yourself.md#a-deduped-file-looks-freshly-written-in-every-clone-hunt-a-writer-with-single-link-files-w3389), w3389).
  Same lesson, deletes (w896): only inside the machine's worker install folder (`$FF_WORKER_ROOT`); outside it you measure, report
  sizes and list what makes FF Factory write there, whatever the brief says (w876 cleared dotnet temp, the Unity Hub installer,
  Temp, test output and old transcripts on LothDesktop's C:; lothsahn: "in general we should only be clearing data in the
  install folder for the worker"; [checklist](../checklists/delete.md)).
  **Windows: disk work stays on the install drive, never C:** (w1755): a clean-up, a low-disk check, a leftover scan or a
  disk measurement reads, measures and deletes only on the drive of `$FF_WORKER_ROOT` (V: on LothDesktop, F: on BEAST), not
  even a `du` of `AppData` or `~/.claude` (w1754 did; lothsahn: "You need to only look at v:.  Stop messing with my c:";
  the game's AppData `Never Games` folders alone may be read, never modified: "Let's let it scan the never games folder, but
  not the rest of C.  And it shouldn't modify it.";
  [lesson](../lessons/clean-up-after-yourself.md#windows-disk-work-stays-on-the-install-drive-never-c-w1755), [checklist](../checklists/delete.md) item 1a).
  The ops worker is the exception (lothsahn, 2026-11-29, w7015: "allow ops workers to always read. The C drive ... This is just for reads"): it may always read C: on every machine over ssh (listings, logs, config, scheduled
  tasks), never write, modify or delete there. A C: read your work needs goes to it through your orchestrator (your report
  or `hand_up_requests`), never your own read.
  The C: rule stops data leaving the system drive and changes to it, not running a helper (lothsahn, 2026-11-27, w6598):
  privileged helper scripts on C: (`C:\ProgramData\ffsb-helpers`) are installed and updated only by FF Factory's installer
  and updater; workers call them, directly or through a link or broker the installer provides, and never modify them. A fix
  that needs something on C: is such a helper, never a worker writing C: by hand and never a reason to say it can't be done
  ([lesson](../lessons/clean-up-after-yourself.md#c-helpers-the-installer-installs-them-workers-call-them-nobody-else-writes-them-w6598)).
  And (w1379): a clean-up deletes only what `ff-leftovers folders` marks DELETE (closed requests, orphans); the temp, build and review
  folders of a worker whose request is open, stalled or paused stay, running or not, and a brief's list of live workers is not the ledger
  (w1374 deleted stopped worker a735f37c's builds and clips while its request w1332 was stalled; [the rule](../lessons/clean-up-after-yourself.md#a-clean-up-never-takes-the-folders-of-a-request-that-has-not-closed-w1379)).
  And (w1387): a DELETE row is not a go for a folder holding a git clone with uncommitted, unpushed or stashed work: check its git state or
  the portal's clean-up log ("kept for a person") first (w1385 deleted two such clones the sweeps were keeping; [the rule](../lessons/clean-up-after-yourself.md#a-delete-row-is-not-a-go-for-a-folder-that-holds-a-git-clone-with-work-w1387)).
- [Never rewrite a running script](../lessons/clean-up-after-yourself.md#never-rewrite-a-running-script-after-stopping-one-look-for-what-it-left-w3826) (w3826): bash reads a background script as it
  runs, so write each new version to a new file name; after stopping one, `ff-leftovers list` for its orphaned children and
  `git log origin/<base>..HEAD` for commits it made before the next push (an orphan pushed a TEMP revert into PR #3482).
- A finished worker's folder stays for the 7-day reopen hold, but its rebuildable bulk (clean clones, Library copies, test output, caches) shows as DELETE rows inside it once idle; a clean-up short of its target reads what the holds protect (w2219 freed 0 GB of 60 with 55 GB in four finished folders; [the rule](../lessons/clean-up-after-yourself.md#a-finished-workers-folder-is-held-by-the-reopen-window-its-rebuildable-bulk-is-not-w2223)).
  Same lesson, Unity slots: your own `-batchmode` builds end before DONE (`unity-slot status`); a start refused for a
  stuck batch holder gets `unity clear_batch`, not a multi-hour wait or a request to end it by hand (w791: two builds
  held slots for hours).
- [No human-time estimates](../lessons/no-human-time-estimates.md): size work by scope, or by a
  measured agent time from a named comparable run, never in human days or weeks (w545: the Steam
  Deck report's "1–2 weeks" and "weeks to months"; Ben: "stop giving human time estimates").

- [A wait on a person is declared, not polled](../lessons/a-person-wait-is-declared-not-polled.md): when only a
  person can move you on, call `waiting_on_person` and end the turn naming who and what; a `wake_me` check-in
  shows the request Working (w665: Working for 10 h while it waited for Ben to reboot the m3). First check a
  person is needed: never hand a person a step you or the ops worker can do, an installer rerun included
  (w855: the dispatcher asked Ben to rerun biscuit's installer for w847) and Unity closed, opened or reopened, git
  commands and file copies (w935: a worker told Ben to close Unity on his m5 main clone; Ben: "You can close Unity").
  An approval ask explains each change in six parts with a cropped, ringed before/after pair, checked by
  `approval_ask.py check` ([section](../lessons/a-person-wait-is-declared-not-polled.md#an-approval-ask-explains-every-change-with-a-cropped-marked-pair)).
- [A ship-count gap is not a garrison change](../lessons/look-early-by-breakdown.md#a-ship-count-gap-is-not-a-garrison-change-w1740): a `BAL-*`
  `enemyShipsMax` gap from a camp-building change can be trajectory; measure both arms' spawner mix, capacity and
  ships by type on a pinned editor timeline first (w1740: 95 against 134 on players, 104 against 100 pinned).
- [Your orchestrator reviews the card first](../lessons/a-person-wait-is-declared-not-polled.md#your-orchestrator-reviews-the-card-first-most-cards-should-not-exist-w11569-2026-12-26): no card for what is safe,
  undoable, covered by their words or settled by research; one that needs the person never expires (w11569).
- [Never ask a person what they already answered](../lessons/a-person-wait-is-declared-not-polled.md#never-ask-a-person-what-they-already-answered-w1812):
  read the request's notes and its worker's other requests before you ask; one question on several requests is asked once
  (w1812: Ben answered c28c5061's questions on w1767 and was asked them again on w1768; w1182 re-asked an answered fog look).
- [Never file or propose what a person decided against](../lessons/a-person-wait-is-declared-not-polled.md#never-file-or-propose-what-a-person-decided-against-w7316):
  search the request's and its predecessors' notes, and read_work's "Decided against earlier", before filing or
  proposing work; record a chat decline with `record_decline` (w7316, w7302 refiled w6780's declined follow-up; w6599).
- [A decided UI change gets no look OK](../lessons/a-person-wait-is-declared-not-polled.md#a-decided-ui-change-gets-no-look-ok-w2084):
  read every note on the request and its related requests before asking; content the person decided, as plain text in an
  existing component, merges on green (w2084: a fresh session asked Ben to OK the low-ore tooltip line he had written).
- [Your own checks are yours](../lessons/a-person-wait-is-declared-not-polled.md#your-own-checks-are-yours-never-wait-on-the-orchestrator-for-them-w1841):
  a two-machine or pair check, a build, a test run and your CI are yours to run; never end a turn waiting on the
  orchestrator for them (w1841: w1685's worker did, and the request sat Stalled; w1841 as filed for Ben: "pair checks are the worker's own").
  A check on two or more computers at once is `request_pair`: its legs start together and your sandbox is freed meanwhile (w1945).
- [Capacity is never a question](../lessons/a-person-wait-is-declared-not-polled.md#capacity-is-never-a-question-w2147-2026-10-25): never ask a person to bring a computer
  online, wake one, pick one, allow one or run its installer; work no online computer fits waits Queued and starts by
  itself on the first that fits. Only a blocker only they can clear (their login, password, a reboot) reaches them (w1958:
  "bring desktop-coosego back online, or say which computer may time the shield frame-rate A/B"; w847; lothsahn: "Stop
  asking to bring computers online").
- [A shell preamble fails closed](../lessons/research-the-route-before-you-say-cant.md#never-pipe-an-eval-that-sets-your-shells-variables-and-guard-every-cd-into-one-w7916-after-w7626-2026-12-03) (w7916, after w7626, 2026-12-03): an
  `eval "$(ffu-slot take|where ...)"` never piped (a pipe's subshell drops `FFU_DIR`), and `cd "${FFU_DIR:?no ffu slot}"`
  (`cd ""` succeeds); `ff-pr push` ran in the game sandbox when both were missed.
- [Research the route before you say "can't"](../lessons/research-the-route-before-you-say-cant.md): before "I can't" or
  "you do it", research the route (docs, the machines and sessions already signed in, the tools), then try it or file
  it; only a concrete blocker with evidence and the smallest step only the person can take reach them (w935; w1287:
  the orchestrator told Ben twice it could not make a Claude Design project while his m5 was signed in; Ben: "I
  already asked for this").
- [No click-steps for what an agent route does](../lessons/research-the-route-before-you-say-cant.md#no-click-steps-for-what-an-agent-route-does-portal_action-or-hand-up-the-route-w8928-2026-12-09): `portal_action`, or hand up the route (w8928).
- [Check the web before you say it doesn't exist](../lessons/research-the-route-before-you-say-cant.md#check-the-web-before-you-say-it-doesnt-exist-w4-2026-11-13): a model, version, product or
  feature a person names that you do not recognise is newer than your training: look it up and use it; call it missing
  only with the URLs checked or the error text (Lens Scout w2/w4, 2026-11-13: "Fable 5.2 isn't a model I know of"; Ben:
  "check the internet update the god damn harness so you dont make these mistakes").
- [A worker hands up the requests it cannot file](../lessons/research-the-route-before-you-say-cant.md#a-worker-hands-up-the-requests-it-cannot-file-w2969-2026-11-03):
  a worker's follow-up requests go through `hand_up_requests` to the requester's orchestrator, never only a "couldn't
  file" line in its report (w2969: w2194's five approved dragon stages closed unfiled).
- [Drive only the windows you opened](../lessons/research-the-route-before-you-say-cant.md#drive-only-the-windows-you-opened-w1287-2026-10-14): computer-use on a person's
  computer touches only windows you opened and your own tools, never their Claude desktop app or other open apps,
  even the signed-in one (w1287: a worker switched Ben's desktop app to Chat mode looking for Design while his
  thread ran; Safari, in its own window, and Claude Code's DesignSync were the routes).
- [A wait is a harness timer, never a background loop](../lessons/a-person-wait-is-declared-not-polled.md#a-wait-on-a-machine-is-a-harness-timer-never-a-background-loop-w1106): what must be checked
  after the turn goes to `wake_me`, `blocked_on`, `set_timer` or `waiting_on_person`, which the portal keeps across
  deploys and restarts. Never a backgrounded `sleep` loop, `nohup`, `&` or Monitor: the process ends at an idle reap, a
  sandbox release or a portal deploy, and the loop with it (w1106: w1070's idle poll died at the first deploy, unseen).
- [A pair leg's player dies to another worker's timed run](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-legs-player-dies-to-another-workers-timed-run-and-an-old-client-rejoins-the-next-host-w2407-2026-10-27):
  launch with `--bench-wait`, call a scenario void on `[QuitSave] ApplicationQuit: not saving (AutomationProcess)`, redo it
  elsewhere when timed runs keep coming, and end each client after its scenario (w2407).
- [Size a pair run to its slowest required event](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-is-sized-to-its-slowest-required-event-not-the-briefs-minimum-w2570-2026-10-29):
  compute when each required event lands from measured rates and run past the latest, with dumps along the way (w2570).
- [Reach the host from the client's machine before it joins](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-client-leg-reaches-the-host-from-its-own-machine-first-w2259-2026-10-26): a client leg
  pings the host from its own machine (`scripts/nightly/reach.py @<machine>`) and joins the first address that answers,
  Tailscale first, or stops naming each one tried; configs name the machine, never a LAN IP (w2252: LothDesktop could
  not reach the m3's 10.0.0.110 and waited out a 150 s join timeout; 100.104.235.48 worked).
- [Wait for a kind of event, not one pull request](../lessons/a-person-wait-is-declared-not-polled.md#a-wait-for-a-kind-of-event-takes-any-such-event-not-one-pull-request-w3424-2026-11-08): a done-when that
  names a kind of event (a merge that changes X) takes any such event; list recent merges and runs before blocked_on
  someone else's PR (w3424: ~10 h blocked on ffu #397 while qualifying deploys ran).
- [One crash of a person's machine ends the runs there](../lessons/a-person-wait-is-declared-not-polled.md#one-crash-of-a-persons-machine-ends-the-runs-there-until-they-say-yes-w3740-2026-11-08):
  after a test crashes, hangs or reboots m3, m5, BEAST, LothDesktop or LothLaptop, no further crash, repro or player run
  there in that request: publish the evidence, report, `waiting_on_person` for the person's own yes; a crash-repro brief
  says "stop after one crash" (w3704: two m3 panics in one request, the second after "limit your crash tests").
- [A runtime-added [Save] buffer is kept empty, or says why it need not be](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-runtime-added-save-buffer-is-kept-empty-or-says-why-it-need-not-be-w3850-2026-11-09):
  a new runtime `AddBuffer` of a `[Save]` type goes in `ColumnarWorldCapture.KeepsEmptyBuffer` or gets a verdict in
  `EmptySaveBufferGuardTest`; the writers drop empty buffers and the census counts presence (w3850: four player-found
  join desyncs, nine more found by the guard).
- [A digest is blind to fields its fixtures never carry](../lessons/look-early-by-breakdown.md#a-digest-is-blind-to-fields-its-fixtures-never-carry-w2124-2026-10-25): a
  re-pinned digest proves nothing about a field no fixture sets or the hash leaves out; assert each excluded field, write
  old-file fixtures with the old tree's own serializer and read them at HEAD with mutant arms, and turn the feature
  toggle on (w2124: no checked-in string carried a circuit, an Intermediates filter or a projector copy).
- [A UI element built in code has a test that it draws](../lessons/verify-ui-with-full-content-like-a-player.md#a-ui-element-built-in-code-has-a-test-that-it-draws-and-is-looked-at-in-the-editor-too-w4386-2026-11-16):
  a runtime-made Graphic's GameObject gets `typeof(CanvasRenderer)` and its class the RequireComponent, a test asserts a
  live renderer and a non-empty mesh, and it is looked at in the editor too (w4386: the tech tree drew no lines in the
  editor for 40 days; the editor's fake null kept uGUI from adding the renderer, a player drew them).
- [A change whose effect is in the world is shown in the world](../lessons/verify-ui-with-full-content-like-a-player.md#a-change-whose-effect-is-in-the-world-is-shown-in-the-world-with-a-setup-where-before-and-after-differ-w4383-2026-11-15):
  shoot the world effect in a setup where before and after differ, both builds (w4383: a panel on a save whose zones
  all faced Up showed nothing; turning the zone showed the ship land Right before and Up after).
- [FFU UI checks and play-throughs go through real input, never ops](../lessons/verify-ui-with-full-content-like-a-player.md#ffu-ui-checks-and-play-throughs-go-through-real-mouse-and-keyboard-input-never-ops-w8338-2026-12-05):
  drive the `ffu` window with `--ui-script` (ui_drive.rs); an op-driven win verifies no control (w8338: the op
  play-through missed the hotbar click, w8330, and the rubber-band under load, w8390).
