# Decision cards: before any card goes to a person

Before `ask_person`, `waiting_on_person` or relaying a `[needs you]` (w7369, w9137, w9238;
[lesson](../lessons/a-person-wait-is-declared-not-polled.md#review-cards-one-decision-what-to-look-at-and-what-each-choice-costs-w9238-2026-12-15)):

1. **One decision per card (w9238).** Never bundle two separate settings or features into one question ("X and Y",
   "both X and Y") or split them across options ("Ship X, keep old Y" / "Hold both"). Split into one card per decision.
2. **Use structured fields instead of free-text prose (w9238).** Fill in `about`/`what_changed`, `stills: [{ path,
   look_at, sides }]` (published `/srv/fff/review/...` paths only — never a worker machine path like `F:/...`), and per
   option `changes` + `cost` (with number and basis, or `"not measured"` / `"no change"`). The portal assembles a short,
   uniform card and shows each still's caption visibly.
3. **Every still says what to look at and which side is which (w9238).** Never attach a comparison still without telling
   the person what visual detail to inspect (e.g. jagged vs smooth edges, soft vs sharp shadow edges) and which side is
   which (`left: off, right: 2x` or `today vs smaller`).
4. **Every option says what it changes and what it costs or saves (w9238).** Include the number and its basis where one
   exists (`saves 24 MB, measured`; `+60 MB at 1080p, estimated`), or say `"not measured"` / `"no change"`. Include what
   does not happen ("Nothing changes on Medium").
5. **Plain, short, no internals (w9137).** One plain question sentence (<=200 chars), why it matters in one line
   (`about`, w7369), and short answers in the person's voice (recommended marked). No file names, code identifiers,
   internal jargon or bare ids (an id is fine with its plain meaning beside it). Detail stays on the request.
6. **Read only the card.** No chat above it, no ledger, no report: if you must open anything to decide, it is not done.
   FF Factory enforces `cardClarityProblem`, `cardReviewProblem` (unpublished paths, bundled decisions, still captions/cues,
   option costs), and a cheap reader-critic pass (`server/cardCritic.ts`) before showing the card.
7. **No click-steps** for what `portal_action` does ([lesson](../lessons/research-the-route-before-you-say-cant.md#no-click-steps-for-what-an-agent-route-does-portal_action-or-hand-up-the-route-w8928-2026-12-09)).

## Before / after example (w9233 → w9238, 2026-12-15)

- **Bad (refused):** Question *"Do 2x smoothing on Medium in both games and the new Medium shadow sizes (both games now
  2048) look right to ship?"* with 7 stills (`![FF1 4K Medium, smoothing off vs 2x](...)`), `about` mentioning only
  shadow memory (`24 MB`), and options *"Looks good, ship it"* / *"Ship smoothing, keep the old shadows"* / *"Hold both"*.
  Failed in three ways: bundled two decisions, never said what to compare or which side was which, and omitted the
  anti-aliasing memory/frame-time cost. (An earlier attempt also passed `F:/...` paths on LothDesktop so no stills showed.)
- **Good (two split cards, both passed and clicked in seconds):**
  - Card 1 (anti-aliasing only): *"Should Medium quality smooth jagged edges (2x) by default in both games?"* · stills
    captioned *"FF1 at 1080p: left off, right 2x — compare jagged vs smooth edges"* · options *"Yes, 2x on Medium"*
    (*"Smoother edges on Medium in both games, for a little more video memory; frame time not measured"*) / *"No, keep
    Medium without smoothing"* (*"Nothing changes on Medium; players can still turn smoothing on themselves"*).
  - Card 2 (shadows only): *"Do Medium shadows look fine at the new size in both games?"* · stills captioned *"FF1 Medium
    shadows: today vs smaller — compare sharp vs soft shadow edges"* · options *"Looks fine, ship both"* (*"FF1 saves 24
    MB; FFU's Medium shadows get sharper for 24 MB more"*) / *"Keep FF1's Medium shadows as today"* (*"FF1 keeps its
    sharper shadows and doesn't save the 24 MB"*).
