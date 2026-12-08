# Harness cleanup after "Unhobbling agent harnesses" (w8914, December 2026)

Ben asked on 2026-12-08: "please review this and update our harnesses as needed, using fable 5.2 deep-think to come up with a good plan to clean up our harnesses." On the same day he added LensScout to the scope.

This folder holds the work:

- This README: a summary of the post, the points that apply to us, and the status of each PR.
- [plan-fable-5-2.md](plan-fable-5-2.md): the cleanup plan. Claude Fable 5.2 (`claude-fable-5-2`) wrote it at maximum effort from the six audits, and it is kept here as written.
- [audits/](audits/): the brief the auditors worked to, and the six audits. Opus 5.5 subagents wrote them from the repos at 2026-12-08: FF Factory worker prompt, orchestrator and dispatcher prompts, evidence-gate, FFU skills, Unity skills and roles, and the game CLAUDE.md with the small plugins.

## The post

"Unhobbling agent harnesses" by Lance Martin was published on 2026-12-08 at <https://claude.dev/blog/unhobbling-agent-harnesses/>. We fetched it and read it in full.

Its argument is that harnesses add structure (rules, review steps, narrow tools, fixed roles) to patch the limits of a model. As models improve, much of that structure stops helping and starts costing. All of the measured effects below come from the post's own toy support-desk benchmark (sourced):

| Anti-pattern | Post's measurement (Opus 5.5) |
|---|---|
| Verification rituals ("look the order up again after any refund") | cost +23%, no accuracy gain |
| A reviewer checking every tool call | cost +89%, no accuracy gain |
| Mandated delegation to a specialist (instead of offered) | cost +55% |
| Booster "be extra careful on every ticket" | cost +11% |
| A 6,000-token budget for 12 tickets (vs 40,000) | late tickets 41% resolved vs 100% |
| Fixed process rules | Claude Code cut over 80% of its system prompt for Opus 5 / Fable 5 with no measurable loss on coding evals |

The post's guidance, in short:

- **Verification:** check the finished work against clear completion criteria, and limit retries. Avoid intermediate review steps.
- **Effort:** set the `effort` parameter. Avoid boosters (IMPORTANT, MUST, CRITICAL) and scripted reasoning. If work is shallow, try higher effort before adding rules.
- **Process:** give the goal, the reasons and the completion criteria. Prescribe steps only when their order or completeness matters. Remove outdated rules. For each rule you keep, say when it applies and why.
- **Tools:** prefer general tools with simple interfaces. Keep narrow tools that enforce a boundary or that testing showed useful.
- **Multi-agent:** say when delegation is worthwhile. Never mandate it, and avoid fixed roles.
- **Resources:** show the real time and token limits. Keep hard limits as backstops, but make none too small for the task.
- **Practice:** run evals before and after. Give unattended agents a tool to report problems with the task or the environment. Revisit the harness as models change. The post's audit commands are `/doctor prompt-audit`, `/claude-api prompt-audit` and `/claude-api harness-audit`.

## What applies to us

Section 1 of the plan has the full table. The points that bite hardest:

1. **Overlong text, read many times (measured).** Some sizes:
   - The worker system prompt is 34-37 KB and is re-read on each of about 250 calls in a session.
   - The game CLAUDE.md is 34 KB and loads in every game-repo session.
   - ffu-build-test's SKILL.md is 225 KB (about 56k tokens), unity-ui is 135 KB, evidence-gate is 109 KB and editor-ops is 78 KB.

   Most of these big files are incident stories, not rules.
2. **Big skills lose their rules at compaction (measured and sourced; this is Fable's finding, none of the six audits had it).** After a compaction, Claude Code keeps only the first 5,000 tokens of each invoked skill. A 56k-token skill is mostly gone after the first one. The fix is a short core per skill with the task-long rules first, and the rest moved into reference files read on a named trigger.
3. **About 20 instructions are false or contradict each other (sourced).** Examples: stale CI facts, the frame rate given as 16 UPS where it is 20, three opposite rules on `read_console`, and a "345k tokens per call" figure that is now 3.7 times too high.
4. **The harness grows by design (measured).** `Learned:` on every DONE accepts only a harness edit. The lesson cap counts files, not bytes. No size budget covers the skills or the worker prompt.
5. **A few mandated-delegation and booster lines (sourced).** Examples: "Multi-machine orchestration is the default", "even when you could do it in a few calls", and "MANDATORY preflight ... No exceptions". Most of these are owner rules, so they go to Ben as questions.

What does not apply: we use no reasoning scaffolds, no reviewer on every tool call and no undersized countdown. Our narrow tools mostly enforce boundaries (`blocked_on`, `post_as_max`, `timed_run`), which the post says to keep.

## Rules for the cleanup (from the request)

- A rule that guards against a documented real failure stays unless the post's reasoning plus evidence shows it is no longer needed. Each kept rule names its incident.
- Rules lothsahn or Ben set by name keep their meaning. A cut or a change in strength goes to Ben as a question (plan section 6).
- Code guards stay. The prose that re-explains a guard shrinks to the route.
- Every finding carries a label: measured, sourced or guess.

## Status

The work log for each PR is below, with its before and after sizes. Items still open are at the end.

| Stage | PR | What | Status |
|---|---|---|---|
| plan | ffa #1185 | post summary, Fable 5.2 plan, audits | merged |
| 1 | ffa #1186 | stale facts: one compile verdict, 20 UPS, w1222 shipped, ffu CI facts, handoff and update-docs merge on green; 30 files, 983,567 → 985,550 B (facts added where they were wrong) | merged |
| 1 | ffa #1187 | ff-discord one posting rule (w2711), touched tests (w4735); ff-speckit dead hook dispatch cut, no "STOP and ask" for workers; speckit skills 113,185 → 85,532 B | merged |
| 1 | ff-factory #2073 | worker brief: per-call cost 345k → 94k (docs/spend.md), one wait rule | merged |
| 1 | FinalFactory #4686 | game CLAUDE.md: 400+ ISystems, compile check names editor-ops, develop and w1469 leftovers | merged |
| 2 | ffa #1188 | `scripts/check_sizes.py` + `budgets.json` (75 files, 3 totals, caps that only go down; new skill over 16,000 B fails), `scripts/check_ids.py` + `retired-ids.txt` | open |
| LensScout (w8917) | lens-scout #59 (private repo) | new CLAUDE.md, 0 → 3,996 B, capped at 6,000 B by a test; 32 Unreal lessons that lived only in the ledger moved to the skill's `lessons.md`, read on a named trigger; README's copy of the skill's traps cut, 18,727 → 16,489 B; skill 10,999 → 11,014 B, capped at 16,000 B; the portal's Lens worker brief, 34,258 → 33,209 B, now points at CLAUDE.md (w8918) | merged |
