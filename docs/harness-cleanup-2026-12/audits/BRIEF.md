# Harness audit brief (w8914)

Goal: audit part of our agent harness against Anthropic's post "Unhobbling agent harnesses" (Lance Martin, 2026-12-08). The post's full text is in `V:\ffw\tmp\ffa-b3e9a141\post\post.txt`: read it first, it is newer than your training.

The anti-pattern categories from the post (use these codes):
- V1 verification rituals ("double-check", re-look-up after every action) where nothing measured shows the model skips the check
- V2 redundant intermediate review steps (reviewer on each step instead of one completion check against clear criteria)
- R1 reasoning scaffolds (write out your reasoning, think-tags, scripted reasoning)
- P1 fixed process guidance: prescribed step order where order/completeness does not matter; rules that decide in advance what the model could judge from context
- T1 narrow, overlapping single-purpose tools (keep narrow tools that enforce a boundary or that testing showed useful)
- M1 mandatory delegation / fixed sub-agent roles (vs. "here is when delegation is worthwhile")
- S1 hidden or distorted resource signals (undersized budgets, no clock, limits the model can't see)
- B1 boosters: IMPORTANT / MUST / CRITICAL / NEVER in caps, "always", bold emphasis used as an effort signal
Plus what Ben asked for:
- D1 duplicated instructions (same rule in several places: say where else)
- C1 contradicting instructions
- L1 stale lesson pile-up (a rule about a tool, path, bug or process that no longer exists; a narrow one-off incident generalised into a standing rule)
- O1 overlong text (size that buys nothing: history, narrative of how a rule came about, repeated examples)

Hard constraints from the request (do not get these wrong):
- A rule that guards against a documented real failure is KEPT unless the post's reasoning plus evidence shows it is no longer needed. For every rule you would keep, name the incident it rests on (a wNNN request id, a date + person quote, a measured number) as the text or the code comment gives it.
- Rules the owners set by name (a quote or decision attributed to lothsahn or Ben, e.g. `(lothsahn, 2026-10-10, w924: "...")`) are NOT ours to drop: you may propose rewording or merging them keeping their meaning; a cut of one must be flagged OWNER-RULE so it goes to Ben as a question.
- Hard guards enforced in code (a hook that refuses a command) are boundaries, not prompt bloat: the post says keep hard limits as backstops. But the prose that re-explains a guard the harness already enforces can often shrink to one line ("the harness refuses X; do Y instead").
- Label every finding: measured (you counted/measured it), sourced (the text/commit/comment says so) or guess.

Output: write your findings as Markdown to the file named in your task, in this shape:
1. A size table for what you audited (bytes, ~tokens = bytes/4, and when it is loaded: every session / on skill invoke / on demand).
2. Findings, one per row or bullet: id (e.g. EG-07), file:line, a short quote (<= 20 words), category code, proposed action (CUT / MERGE into X / SIMPLIFY / REWRITE / KEEP), the incident it rests on (or "none found"), OWNER-RULE flag if any, label (measured/sourced/guess), risk of the change (low/med/high) and, for high risk, how it could be measured before cutting.
3. A short list of the top 10 changes by expected value (tokens saved x how often loaded, plus behaviour unhobbled).
Be concrete; no general advice. Do NOT edit any repo file. Your final reply: just the path of your file and a 10-line summary.
