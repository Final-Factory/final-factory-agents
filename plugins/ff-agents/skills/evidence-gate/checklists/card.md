# Decision cards: before any card goes to a person

For any agent, an orchestrator or a worker, before `ask_person`, `waiting_on_person` or relaying a `[needs you]`
(w7369, lothsahn 2026-12-01: "What is this question about?";
[lesson](../lessons/a-person-wait-is-declared-not-polled.md#a-card-stands-on-its-own-what-the-request-is-why-you-ask-now-what-each-answer-does-w7369-2026-12-01)).

1. **The card says what the request is and why you ask now, in plain words**, in `about`: one or two short sentences for
   someone who has read nothing about it. Never an id, a pull request number or the request's title alone, and no
   jargon the person has not seen (a code name, a file, "the allowlist change"). Say what the work does for them.
2. **Only what the person needs to decide, in plain short words** (w9137, lothsahn 2026-12-13): one plain question
   sentence (at most 180 chars), why it matters in a line when not obvious, and short answers in the person's voice
   with each consequence in a line (recommended marked). No file names, code identifiers, internal jargon (`daemon`,
   `per-slot`, `warn-only`, `shell-group`, `TSV`, `ffu-lint`, `PR gate`) or bare ids (`wNNN` is fine only with its
   plain meaning beside it). Detail stays on the request, for when they ask.
3. **Each answer says what happens if it is picked**, what does not happen included ("Nothing is posted and the pull
   request waits"), in its description.
4. **Read only the card.** No chat above it, no ledger, no report: if you would have to open anything to decide, it is
   not done. FF Factory enforces length, file names, code identifiers, curated jargon and bare ids (`cardClarityProblem`),
   plus `about` and answer descriptions (`aboutProblem`, `answersProblem`); catching subtler jargon is still yours.
5. **No click-steps** for what `portal_action` does ([lesson](../lessons/research-the-route-before-you-say-cant.md#no-click-steps-for-what-an-agent-route-does-portal_action-or-hand-up-the-route-w8928-2026-12-09)).
