# evidence-gate: Adding a lesson

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Adding a lesson: before every DONE

Every request ends with a `Learned:` line in the DONE report: the file or PR you added, or
`nothing new` (FF Factory's ledger refuses a DONE without it). Something was learned when a person
corrected you or reopened the request (always: add the check that would have caught it), a check
failed on you before it passed or you redid a step three times, `git log --since=14.days` on your
files shows another fix of the same kind, or you found a fact a future agent would have needed.

1. **Search first** and extend an entry rather than add one.
2. **The strongest home**: a tool check with the failing case as a fixture, then a checklist line,
   then the task's skill, then the doc beside the code in the game repo; a lesson here only for the
   dated why. Lessons about one system go to `project-memory`, marketing to ff-marketing.
3. **Quote the person**, never a paraphrase. Their latest words beat a lesson or a check: follow
   them and fix the lesson.
4. **Through `publish-skills`**, as a pull request. CI caps this list at 26: a new lesson merges or
   retires one. A rule a tool now enforces shrinks to its why.

A person's **second correction of the same kind** is a harness bug: their orchestrator tallies
corrections by kind and files the harness work on the second; a worker that sees it adds the check
with the fix. The rule, the homes and the Deck UI story: [lessons belong in the harness
repo](../lessons/lessons-belong-in-the-harness-repo.md). The design and its sources:
[design-w741.md](../design-w741.md).

The reasoning behind this skill, the incident it came from and the prior art: [design.md](../design.md).
The week's cases replayed against it: [replay-2026-10-02.md](../replay-2026-10-02.md).
