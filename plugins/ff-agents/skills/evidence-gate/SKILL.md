---
name: evidence-gate
description: "Use before any consequential action or recommendation (spending money, publishing, a live setting, a release, merging a simulation or player-visible change, deleting, reporting a fix as done), before acting on anything unverified, when writing a brief or report with numbers, and after any miss (add a lesson): list the choices, label each measured, sourced or guess, settle the guesses, name how it could fail. Holds the lessons, the checklists and pr_evidence.py."
---

# Evidence gate: research the decision before acting

**Scripts** (w2012): this skill's scripts are in `$FF_SKILLS/evidence-gate/` (`python "$FF_SKILLS/evidence-gate/pr_evidence.py"`; PowerShell `$env:FF_SKILLS`). `python` is Windows' name; on macOS or Linux use `python3`, or run the script itself (`"$FF_SKILLS/evidence-gate/pr_evidence.py"`, `#!/usr/bin/env python3`). An FF Factory worker on a machine with only python3 also gets a `python` that runs it (w5836: biscuit has no `python`). FF Factory sets `FF_SKILLS` for its workers to the `skills` folder of the ff-agents plugin the session loaded; without it, the folder is the "Base directory for this skill" Claude Code printed above this text. Never search a disk for them: `find / -name ui_look.py` walked all of lothsahn's C: ("Stop messing with my c:"), and FF Factory's guard refuses a search of `/`, a drive or a home folder.

One rule: **every choice or claim behind a consequential action carries a basis that fits it, and
you do not act while one that affects the outcome is a guess.**

You enforce this on yourself, and then you proceed. It is not a form for the person to fill in.

## When it applies

Both must hold.

- **Consequential.** It spends money, publishes or sends something outside, changes a live
  setting, releases a build, merges a simulation, save, netcode or player-visible change, or
  deletes something you cannot restore. Reporting a fix as done counts too: someone will act on it.
- **Uncertain.** At least one choice that affects the outcome is not already measured for this
  same setup.

A repeat of a setup that has measured results cites them in one line and goes. Reading, drafting,
local edits, tests and ordinary pull requests need none of this.

## The record: a few lines, written before the action

| Choice or claim | Value | Basis |
|---|---|---|
| each thing you are about to set or assert | | MEASURED: how. SOURCED: the source, and why it fits this case. GUESS. |

1. **List the choices first.** Take them from the action itself: every field of the form you will
   fill in, every claim your pull request or report makes ("fixed", "looks right", "no simulation
   change"). Research questions come from the GUESS rows. A topic is not a research question.
2. **MEASURED** means you measured the thing the row claims. A position number does not measure
   how something looks. An editor rig does not measure the built game.
3. **SOURCED** needs a source that fits: same platform, country, version and period. The
   platform's own docs and the value its own screen recommends come first; a third party does not
   overrule them. A source about other conditions is a guess with a link.
4. Then three lines. **Fails if:** the three likeliest ways, and what would show each. **Expect:**
   numbers. **First check:** when, by which breakdowns, and the result that means stop.

Write it where the action is recorded: the proposal, the pull request (`## Evidence`), the release
notes. Otherwise put it in your report.

## The gate is yours to pass

A GUESS on a row that affects the outcome blocks the action. Settle it yourself, in this order:
the tool's or platform's own docs, the value its own screen shows, our own data, other people's
write-ups, a small reversible test. About 20 minutes a row. Record the basis and carry on. Don't
hand the person the question.

- **A subagent's "ruled out" is a guess until you re-open it** ([lesson](lessons/settle-your-own-guesses.md#a-subagents-ruled-out-is-a-guess-until-you-re-open-it-w4344-w4599-2026-11-17)).
  Re-open or re-run each subagent claim your result rests on, a negative one first, and say which you checked; steps that
  chain on each other's output stay in your own loop (w4344, w4599; done checklist line 13).
- **A fork shares your `$TMPDIR`** ([lesson](lessons/settle-your-own-guesses.md#a-fork-shares-your-temp-folder-name-its-files-apart-and-re-read-a-file-before-you-publish-it-w9749-2026-12-18)): give each scratch file its owner's name and read a body file back before you publish it (w9749). A split or round-robin test feeds slower than the outputs take, or busy outputs hide the bias (same lesson file).

Ask the person only for:

1. **Money.** They confirm the value (a budget, a bid, a purchase) once per decision, with the
   record in front of them.
2. **What the rules already reserve for them:** deleting, app settings and deploys, publishing in
   their name, releases.
3. **A real fork research could not settle:** the options, what each rests on, and the one you
   recommend.

**Merging is not on that list.** Once the verification is done and CI is green, merge your own
pull request. In the game repo, "CI is green" means its required `Test in editmode` check, which on a pull request now runs only the compile, the
tests the change touches and one smoke PlayMode test; the whole suite runs after the merge in
`master-batch.yml`, and a pull request that breaks it comes back as an urgent revert request (w1180,
the game repo's `Documentation/Merge-Queue.md`). Don't stop at an open PR waiting for the person. Hold one only for exceptional risk
or a concrete timing reason, and say in your report which it is and when it will merge.

## After the action

Do the first check when you said you would (`wake_me` brings you back; an FF Factory orchestrator
watching something every N hours or each morning sets `set_timer` once instead, which survives
restarts and its person's messages: FF Factory docs/orchestrators.md, "Timers"), by the breakdowns you
named, against the numbers you wrote. If reality is far off, stop, find which failure it is, and
report. Change nothing on a guess.

## Lessons: the rules this team paid for

One file each under `lessons/`: the rule, why (the incident, dated), how to apply.

- [lessons/clean-up-after-yourself.md](lessons/clean-up-after-yourself.md): Delete the big things you made before DONE (Ben, w3686).
- [lessons/settle-your-own-guesses.md](lessons/settle-your-own-guesses.md): Ben wants agents mostly autonomous; he confirms money, reserved actions and real forks, and is not a way out of research.
- [lessons/research-the-decision-not-the-topic.md](lessons/research-the-decision-not-the-topic.md): Research the decision, not the topic; label every basis.
- [lessons/look-early-by-breakdown.md](lessons/look-early-by-breakdown.md): Look early, by breakdown, against a written expectation.
- [lessons/visual-fixes-are-verified-by-looking.md](lessons/visual-fixes-are-verified-by-looking.md): A built player, a clip that contains the event, the intended look in the person's words.
- [lessons/merge-your-own-pr.md](lessons/merge-your-own-pr.md): Verified and green means merge.
- [lessons/whats-in-a-players-build-is-checked-by-running-it.md](lessons/whats-in-a-players-build-is-checked-by-running-it.md): "X is (not) in Build N" rests on running that build, never a grep or git ancestry (w1770).
- [lessons/ask-before-content-goes-live.md](lessons/ask-before-content-goes-live.md): Major new content on any Steam branch waits for the person's go for that moment (w1453); so do a machine's OS settings (w9529).
- [lessons/a-release-is-done-when-its-notes-are-posted.md](lessons/a-release-is-done-when-its-notes-are-posted.md): Live on its branch AND the patch notes posted as Max in #dev-patch-notes.
- [lessons/public-copy-sounds-like-the-person.md](lessons/public-copy-sounds-like-the-person.md): Short, plain, their voice, and a fresh critic before anyone sees it (w1825, w1926).
- [lessons/say-what-an-id-is.md](lessons/say-what-an-id-is.md): Put what an id is beside it, every time (w293, #972).
- [lessons/lessons-belong-in-the-harness-repo.md](lessons/lessons-belong-in-the-harness-repo.md): Every DONE carries `Learned:`; a correction or reopen gets a check (w741).
- [lessons/verify-simulation-at-a-slow-hosts-frame-rate.md](lessons/verify-simulation-at-a-slow-hosts-frame-rate.md): Per-frame code writes no simulation state (w342/w356: a Steam Deck host forked alone).
- [lessons/name-a-decider-only-from-the-sender-line.md](lessons/name-a-decider-only-from-the-sender-line.md): None on the `[from …]` line means "unconfirmed" and ask (w389).
- [lessons/check-the-other-systems-live-config.md](lessons/check-the-other-systems-live-config.md): Another system's behaviour is a guess until its own config says so (w412, w920). A change beside a peer matches its whole architecture (w9098).
- [lessons/check-who-uses-a-shared-asset.md](lessons/check-who-uses-a-shared-asset.md): Run `scripts/asset_usage.py` before editing a shared shader or material (w410).
- [lessons/measure-against-what-the-player-sees.md](lessons/measure-against-what-the-player-sees.md): A metric is checked against the drawn surface, never against the code's own answer (w587).
- [lessons/check-every-kind-of-object-shared-presentation-draws.md](lessons/check-every-kind-of-object-shared-presentation-draws.md): Verify on every kind of object it draws, spinning and moving ones included (w586).
- [lessons/design-and-mock-player-facing-work-before-code.md](lessons/design-and-mock-player-facing-work-before-code.md): Design, mocks, a critic and the person's pick before code (Ben, w2895, w4008).
- [lessons/verify-ui-with-full-content-like-a-player.md](lessons/verify-ui-with-full-content-like-a-player.md): Every screen and sub-view in a late-game save, whole (w718). Controls: every input, end to end (w102-w104).
- [lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md](lessons/a-ui-change-leaves-the-rest-of-the-screen-as-it-was.md): A layout census before and after with the whole HUD up (Ben, w742, w894).
- [lessons/say-done-per-request.md](lessons/say-done-per-request.md): `DONE: wNNN` only when every step of the request is finished, post-merge steps included (w419).
- [lessons/a-fix-pr-names-its-reports.md](lessons/a-fix-pr-names-its-reports.md): A `Discord:` line and a `Report: <id>` line per report it fixes (w436 / #1076); every FF1 bugfix also checks and fixes FFU (w9165).
- [lessons/no-human-time-estimates.md](lessons/no-human-time-estimates.md): Size work by scope or measured agent time (w545; Ben: "stop giving human time estimates").
- [lessons/a-person-wait-is-declared-not-polled.md](lessons/a-person-wait-is-declared-not-polled.md): Declare waits (w665); check other chats (w9232); one decision, still cues, option costs (w9238).
- [lessons/research-the-route-before-you-say-cant.md](lessons/research-the-route-before-you-say-cant.md): Research the route before "I can't" or "you do it" (w935, w1287).

## Adding a lesson: before every DONE

Every request ends with a `Learned:` line in the DONE report: the file or PR you added, or
`nothing new` (FF Factory's ledger refuses a DONE without it). **The strongest home** (Ben, w741): a tool check with the failing case as a fixture, then a checklist line,
then the task's skill, then the doc beside the code in the game repo; a lesson here only for the
dated why. Lessons about one system go to `project-memory`, marketing to ff-marketing. The rest (what counts as learned,
the 26 cap, a second correction): [references/adding-a-lesson.md](references/adding-a-lesson.md).

## When to read which file

| File | Read it when |
|---|---|
| [checklists/done.md](checklists/done.md) | before `DONE: wNNN` or saying a request is finished |
| [checklists/delete.md](checklists/delete.md) | before any remove on a machine's disk, a clean-up above all (w896) |
| [checklists/tool-calls.md](checklists/tool-calls.md) | after a compaction and after a failed call (w7018) |
| [checklists/card.md](checklists/card.md) | before `ask_person`, `waiting_on_person` or a relayed `[needs you]` (w7369) |
| [checklists/visual.md](checklists/visual.md) | visual changes |
| [checklists/ui.md](checklists/ui.md) | screens, panels, tabs, HUD, layouts |
| [checklists/deck.md](checklists/deck.md) | glyphs, Steam Input, launch resolution, Deck UI, touch (w770) |
| [checklists/merge.md](checklists/merge.md) | merges, with `pr_evidence.py` for the pull request's `## Evidence` section |
| [checklists/balance.md](checklists/balance.md) | enemy, combat, spawn, economy or research numbers (w1440) |
| [checklists/release.md](checklists/release.md) | releases |
| [checklists/bench.md](checklists/bench.md) | before any timing measurement (w1628, w1923) |
| [checklists/crash-repro.md](checklists/crash-repro.md) | crash repros on a person's machine (w3740) |
| [checklists/ffbox-desync-pr.md](checklists/ffbox-desync-pr.md) | FFBox desync PRs (Lothsahn's standing policy, 2026-10-04) |
| [checklists/ffbox-crash-pr.md](checklists/ffbox-crash-pr.md) | FFBox crash and hang diagnoses (lothsahn's standing policy, 2026-10-23, w1827) |
| [checklists/public-copy.md](checklists/public-copy.md) | website pages, Steam store text, Discord and Reddit posts, emails, press kits, text to paste (w1926) |
| ff-marketing repo | ads and outreach (`lessons/ads.md`, `lessons/outreach.md`, `scripts/ads/ffads lint`) |
| [references/checklist-summaries.md](references/checklist-summaries.md) | each checklist's old one-paragraph summary |
| [references/reports-and-briefs.md](references/reports-and-briefs.md) | "Reports and briefs": a report, brief, DONE or relay; "Drive only the windows you opened" |
| [references/player-facing-and-design.md](references/player-facing-and-design.md) | any UI change or mock ("Move only what the person asked to move", Ben, w894), player-facing work before code, a UI still for a person, a design or model edit |
| [references/merge-bench-and-ff-factory-dev.md](references/merge-bench-and-ff-factory-dev.md) | a local EditMode suite (lothsahn, w4735), CI at the head, a PERF or load test (none on BEAST or LothLaptop: w8505), a flake rate, a rollback |
| [references/lessons-index-full.md](references/lessons-index-full.md) | every lesson rule, with its ids and section link |
| [references/adding-a-lesson.md](references/adding-a-lesson.md) | adding a lesson; design.md and the replay |
