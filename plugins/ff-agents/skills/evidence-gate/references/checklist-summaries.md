# evidence-gate: what each checklist covers

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Checklists: read the one for what you are doing

- [Done](../checklists/done.md): before `DONE: wNNN` or saying a request is finished: merged, every
  check the brief's Done names, the steps after the merge, the `Learned:` line, your disk leftovers removed (builds, Captures, worktrees, player slots),
  labels and ids, and every quote copied from its source (`quote_check.py`, w1399); a player-facing fix's `Ships in:` and
  `pre-1.0:` lines, every build claim from a run (`build_claim_check.py --done`, w1770), every FF1 game change's yes
  (w100240), and every FF1 bugfix's `FFU:` check and fix line (w9165).
- [Delete](../checklists/delete.md) (w896): before any remove on a machine's disk, a clean-up above all: every path strictly inside
  the worker install folder (`$FF_WORKER_ROOT`); outside it you measure and report sizes and list what writes there, whatever
  the brief says. On Windows (w1755) you read, measure and delete only on the install folder's drive, never C:. Helpers on C: (w6598) are the
  installer's: you call them, directly or through its link or broker, and never write them ([lesson](../lessons/clean-up-after-yourself.md#c-helpers-the-installer-installs-them-workers-call-them-nobody-else-writes-them-w6598)).
- [Tool calls](../checklists/tool-calls.md) (w7018): after a compaction and after a failed call: the full `mcp__…` name from
  your tool list, ToolSearch before a deferred tool (Monitor, TaskStop), no prefix on a built-in, an Edit's old_string
  copied from a fresh Read, a schema error's field fixed to its stated limit; and any shell call that pushes or merges
  fails closed in the wrong checkout (an unpiped slot `eval`, `cd "${FFU_DIR:?no ffu slot}"`, w7916).
- [Decision cards](../checklists/card.md) (w7369): before `ask_person`, `waiting_on_person` or a relayed `[needs you]`: whether
  the card should exist at all (w11569), what the request is and why now, in plain words in `about`; what each answer does; readable from the card alone.
- [Visual changes](../checklists/visual.md)
- [UI changes](../checklists/ui.md): screens, panels, tabs, HUD, layouts: a late-game save, every
  sub-view, the whole content, the classic look side by side, a real-rate clip, one written line
  per still against the requester's words, and the rest of the screen unchanged (a layout census
  before and after: no new overlap between always-on HUD blocks, no cluster drift over 2 px, every
  touched panel's colour and alpha against a classic panel; a panel the player opens may cover
  the HUD if it is on top, clickable and gives the HUD back; every HUD element the change moved, at
  1920x1080, 1280x800 and 1280x800 docked, asked for in the brief's own words, and every pin held); `Content:`, `Full content:`,
  `Style:`, `Shots:`, `Overlaps:`, `Alignment:`, `Moved:`, `Pinned:` (and `Opened panels:`) in the PR.
- [Steam Deck changes](../checklists/deck.md) (w770): glyphs, Steam Input, launch resolution, Deck UI, touch: what a Deck
  tour cannot show, the cheap stand-ins, the real-Deck request to write for your orchestrator (first step: the Deck's
  Steam client and SteamOS are up to date), and the `Real Deck:` line in the PR.
- [Merges](../checklists/merge.md), with `pr_evidence.py` for the pull request's `## Evidence` section; a worker, machine, installer,
  CI-script or runner-tooling change also answers its `## Platforms` question: Windows, macOS and Linux, the missing
  capability if one is left out, a rollout that ends on for all, and a one-machine fix built into the shared code or
  installer (w6996, [lesson](../lessons/clean-up-after-yourself.md#one-change-for-every-worker-and-every-os-a-one-machine-fix-goes-into-the-shared-code-w6996)),
  and "Does this rollout need an ops-worker or hand step on any machine? If yes, move it into the installer or updater."
  (w7777, [lesson](../lessons/clean-up-after-yourself.md#standard-upgrades-go-through-the-installer-and-updater-only-the-ops-workers-hand-work-only-fixes-problems-w7777))
- [Balance changes](../checklists/balance.md) (w1440): enemy, combat, spawn, economy or research numbers: the game repo's
  `BAL-*` stages on players of the base and the branch, `balance_lane.py compare` in a `## Balance` section (`Stages:`,
  the table, `Flags:`, `Baseline:`), or `No curve change: <why>`; `pr_evidence.py` fails an enemy, combat or spawn change
  without it (Build 108's late-game raids, w1439).
- [Releases](../checklists/release.md)
- [Timed bench runs](../checklists/bench.md) (w1628, w1923): before any timing measurement, an editor snippet's included (an exclusive ticket for every one): the shortest run that
  answers the question, the fewest rounds, early stop on and a decision once the signal is clear, at most one hour per
  exclusive hold, the exclusive ticket only for timed numbers (`bench_lock --shared` for untimed work, nothing for a
  build), nothing under the lock but the leg, and the lock time in the report.
- [Crash repros on a person's machine](../checklists/crash-repro.md) (w3740): the brief's "stop after one crash" budget;
  after one crash, hang or reboot of m3, m5, BEAST, LothDesktop or LothLaptop no further run there in the request;
  publish the evidence, report, ask the person (`waiting_on_person`) before any run there again.
- [FFBox desync PRs](../checklists/ffbox-desync-pr.md) (Lothsahn's standing policy, 2026-10-04): classify
  1 report generation only, 2 a game desync fix, 3 capture during play; tests, a 2-peer red/green
  check for 2, a before/after tick and frame measurement for 3 (under 1% merges, above escalates
  through the intake with `PERF-ESCALATION`).
- [FFBox crash and hang diagnoses](../checklists/ffbox-crash-pr.md) (lothsahn's standing policy, 2026-10-23, w1827):
  every one is worked, a cause or not: read the report yourself, reproduce it or show the faulty path, a test red on
  master and green with the fix, review FFBox's PR (merge it, or fix properly and close it with the reason), a
  per-frame or per-tick cost above 1% escalates with `PERF-ESCALATION`, NOT-A-BUG is checked and closed.
- [Public copy](../checklists/public-copy.md) (w1926): website pages, Steam store text, Discord and Reddit posts, emails,
  press kits, text to paste. Cut any line that doesn't need to exist. Write the way the person talks: short, plain,
  casual. No taglines or marketing words, no run of sentences or paragraphs all the same length, and no lines explaining
  what the page is. Then a fresh critic reads only the copy and quotes every line that sounds machine-written. A clean
  word lint isn't a pass. `copy_check.py` flags rhythm, repeated openings, explainers and stock phrases, and never passes anything
  (w1825's Patch notes intro passed a word lint and Ben called it "LLM speak").
- Ads and outreach live in the ff-marketing repo: `lessons/ads.md` and `lessons/outreach.md`,
  enforced by `scripts/ads/ffads lint`.
