# Discord triage reference — gates, zones, templates

Companion to `SKILL.md` (the flow). Consult the section the flow points you at.
## TOC

- [AUTOFIX gates](#autofix-gates)
- [Forbidden zones](#forbidden-zones)
- [Hard preconditions](#hard-preconditions)
- [AUTOFIX flow (agent steps + close-the-loop templates)](#autofix-flow)
- [Issue template](#issue-template)
- [Escalation messages](#escalation-messages)
- [Reply-only verdicts](#reply-only-verdicts)
- [FFBox conversation ids](#conversation-ids)

## AUTOFIX gates — ALL must hold {#autofix-gates}

If **any** gate fails, the verdict is ESCALATE. No exceptions, no "it's probably fine".

0. **Allowed without review**: the report is a crash, a hang or a desync, or an operator asked for this bug
   (`SKILL.md`, "What may be fixed or filed without review"). Any other bug or feedback thread is HELD for
   lothsahn's own review, however small the fix: change nothing and file nothing.
1. **Root cause identified in source**, path-traced to `file.cs:line` — not inferred from
   the symptom.
2. **Localized**: roughly ≤3 files, no new public API, no data-format or save-layout change,
   no change to a system's execution group or ordering.
3. **Outside every forbidden zone** (below).
4. **Verifiable**: the EditMode tests the change touches (`scripts/test_select.py`) pass AND the change is
   confirmed compiled — through **the Unity MCP bridge or ffbox batchmode**, named explicitly
   because those are the only two channels that prove it. A regression test covering the bug is
   strongly preferred; if the bug cannot be covered by a test, that is a signal to ESCALATE.
5. **No design or balance judgement** — if fixing it means deciding how the game *should*
   behave, that is Ben's call, not yours.
6. **Not a duplicate** of an open PR or issue.

## Forbidden zones — always ESCALATE, never auto-fix {#forbidden-zones}

Two groups. First, every determinism crown-jewel surface — the canonical list is the game
repo's `Documentation/Crown-Jewel-Surfaces.md` (read it; a wrong call there is a silent
cross-peer desync, not a compile error; your tier is inspect-and-cite, never auto-fix).
Second, triage-specific zones:

- Build, release, Steamworks, or anything touching webhooks/secrets
- Binary assets — shaders, materials, prefabs, scenes (cannot be reviewed as a diff)
- Localization **table** structure (adding a `Messages`/`Labels` constant is fine, and a fix
  that adds visible text must add its table rows for every locale in the same change — see
  `docs/LocalizationWorkflow.md`)

## Hard preconditions for any autofix {#hard-preconditions}

- **One of the two verification channels must be available.** There is no third, and "I read
  the code carefully" is not one of them.
  - **The Unity MCP bridge**, live and pinned to an instance whose `path` is under this working
    directory (`set_active_instance`). This is the channel on a developer desktop. Without it
    you cannot confirm the code compiled, and a green test run proves nothing on its own — the
    editor keeps the last good assembly.
  - **ffbox batchmode**, which is the channel when the run is a Discord `fix`/`dev` turn on the
    build server. There is no editor and no bridge there. The harness runs
    `unity-editor -runTests -testPlatform EditMode` in the container after the agent exits — a
    cold compile in a fresh container, so the stale-assembly trap cannot occur — and records
    the result where the agent cannot write it. You can run the same thing yourself with
    `ffverify`, which writes to its own per-invocation results path. Some runs also have a LIVE
    editor on the MCP bridge (`ffmcp`, off by default per class) — when they do, the prompt says so
    and `run_tests` through the bridge is the test channel, because one project cannot hold two
    editors. You can also reproduce a runtime bug
    with `ffplaytest --chain 'ffauto:...'` (one play-mode session, journal reported as JSON;
    needs a workspace with the automation harness (master since w1137), and its frame timings mean nothing — no GPU in that
    container). Neither is a fence around Unity: the allow list is bare `Bash`, so a direct
    `unity-editor` launch is available when the wrappers do not cover the job — prefer them
    anyway, because they own the results path, the licence seat and the automation-config
    cleanup.
  - Neither available → ESCALATE, and say which channel was missing.
- **Never read Unity's shared results file.** The Performance Testing package writes
  `TestResults.xml` and `PerformanceTestResults.json` into a companyName/productName path that
  every copy of the project shares — `…/AppData/LocalLow/Never Games/finalfactory/` on Windows,
  `~/.config/unity3d/Never Games/finalfactory/` on Linux. Whichever copy ran last clobbers it.
  Trust the MCP job result, or the results file `ffverify` was told to write, and nothing else.
- **Max 3 autofixes per pass, and check what is left of the day's budget.** Beyond that,
  ESCALATE the remainder. Bounded blast radius matters more than throughput. On the build
  server there is a harder ceiling underneath this one, enforced rather than advised: ffwatch
  allows **five turns per rolling 24 hours for anything a player caused**, counted across every
  kind of turn rather than per lane, and blocks the sixth with a reason on the record. The
  triage turn you are running now spent one of those five. So three autofixes is the ceiling on
  a quiet day and may be more than the budget has left; an AUTOFIX that gets blocked helps
  nobody, so prefer ESCALATE for the marginal ones when the day has been busy.
  Operator-caused turns are uncapped.

## AUTOFIX flow — agent steps + close-the-loop templates {#autofix-flow}

Give the agent the complete report text, the log excerpt, your root-cause analysis with
`file.cs:line` citations, and the thread id. The agent must:

1. Claim a spec number per `CLAUDE.md` (fetch `origin/master` first; take the next number
   not present on origin and not reserved in the newest handoff commits).
2. Run the speckit flow, kept proportionate to a bug fix:
   `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`.
   The spec is short: the report, the root cause, the fix, the regression test.
3. Implement the fix plus a regression test.
4. **Verify** through whichever channel this run has:
   - *MCP bridge*: confirm the recompile (`refresh_unity`, poll `editor/state` until
     `is_compiling` is false and the domain reload is newer than the edit, then `read_console`
     for `error CS`), then run the tests `python scripts/test_select.py` selects (never the whole
     suite locally, w4735) and require green. A `PASSED` result without a
     confirmed fresh domain reload is worthless — see `CLAUDE.md`.
   - *ffbox batchmode*: run `ffverify` and read its JSON report. The container is fresh, so the
     compile is cold and a `PASSED` cannot be stale. The harness re-runs it after you exit
     regardless, and its result — not your claim — is what gates the PR.
5. Commit, push the branch, open a PR into `master`, the one trunk (develop is retired, w1137).
   Anything unfinished or risky goes in behind a feature toggle; an AUTOFIX reached this point
   because a stranger's bug report said so, so keep the change small and say in your summary what
   it touches and why.
6. **Never merge it.** Opening the PR is where your work ends — a human decides
   what lands. Say in the thread and in your summary that the fix is up for review, never that
   it shipped.

**On the build server, steps 5 and 6 are not yours.** A Discord `fix` or `dev` turn holds no
GitHub token and no push credential, and the image has no `gh` — so `git push` and `gh pr
create` fail for want of a credential rather than for want of permission. Leave the change in
the working tree and describe it. ffbox commits it on `ffbox/<run-id>`, ffwatch pushes it and
opens the PR against whichever branch you based the work on, and the branch, base and PR
recorded come from git and the GitHub API response rather than from anything you write. Nothing merges automatically, ever.

**Outside an FFBox turn, the thread post below is not yours either.** #bug-reports and
dev_bug_reports belong to FFBox (Lothsahn, 2026-09-30): the CLI refuses an agent's post there; a
word the reporter needs goes through FFBox only when someone in that thread mentioned Max or a person asked for that post, never to ask a player a question on a worker's own initiative (lothsahn, 2026-10-31, w2711: "Stop"; a save or a repro step the work needs goes in the report as a blocker, and the person's orchestrator decides): `mcp__machine__post_as_max` with channel `conversation` and the thread (a worker or an orchestrator), or an orchestrator's `reply_to_ffbox`.
Put `Discord: https://discord.com/channels/<guild id>/<thread id>` in the PR description instead
(one line per thread); FFBox tells the thread when the PR merges. After an `ffbox/*` branch lands,
nobody posts "fixed" or "merged": FFBox does.

Then close the loop with the reporter and the team. The templates below are *content*
checklists, not wording to copy; keep each post to 1 to 3 short sentences per
[the `max-voice` skill](../max-voice/SKILL.md):

```bash
ffdiscord post <thread_id> --mention <reporter_id> --text "Found it, fix is up for review: <what was wrong, one plain sentence>. (PR #123)"
ffdiscord post dev_chat --text "🤖 Auto-fix: <title>, PR #123 against <base>, needs a merge. Root cause: <one line>. <thread link>"
```

Post the dev-chat note **without** a ping for autofixes — it is an FYI, not an escalation.

## Issue template {#issue-template}

Only for a crash, hang, desync or operator-named bug that failed another gate. A HELD report gets no issue.

```bash
gh issue create --repo Final-Factory/FinalFactory \
  --title "<concise symptom>" \
  --body "$(cat <<'EOF'
Reported on Discord: <thread link>
Reporter: <discord name>  |  Version: <x.y.z>  |  Platform: <...>

## What the player reported
<verbatim description>

## Log evidence
<the relevant stack trace / error lines, fenced>

## Analysis
<what you established, with file.cs:line citations>

## Why this was not auto-fixed
<which gate in the triage rubric it failed — e.g. "touches NetworkOperationQueues ordering">

## Suggested next step
<the most promising lead, or the specific question that needs a human decision>
EOF
)"
```

Attach the save file to the issue if it is small enough and the bug is state-dependent;
otherwise note where it is in the thread.

## Escalation messages {#escalation-messages}

Only for a report whose issue you just filed, never a HELD one. Alert both humans in #dev-chat, and
acknowledge the reporter:

```bash
ffdiscord post dev_chat --text "🐛 @ben @lothsahn new bug needs a look: <title>. <why, one line>. Issue #<n>: <url> | <thread link>"
ffdiscord post <thread_id> --mention <reporter_id> --text "Thanks, got it: logged as issue #<n>."
```

`@ben` and `@lothsahn` in the message body expand to real pings automatically.

## Reply-only verdicts {#reply-only-verdicts}

One to three short sentences each. NOT-A-BUG in particular is where the sarcasm rule bites: the
joke may point at the game's weirdness, never at the person who misread it.

- **NEEDS-INFO** — say exactly what would make it actionable (repro steps, whether it
  survives a restart, a save from just before it happens).
- **NOT-A-BUG** — explain the intended behaviour in a sentence. If it is really a *feature
  request*, file and post nothing about it: list it in your summary for lothsahn, who reviews feedback by hand,
  and never tell the player it reached the devs.
- **DUPLICATE** — link the existing issue or thread and say it's already tracked.
- **ALREADY-FIXED** — say which version/build carries the fix.

React so players can see a report was picked up. 👀 means working on it and comes off when
you are done with it; ✅ is what a resolved report is left wearing:

```bash
ffdiscord react <thread_id> <thread_id> 👀             # picked it up
ffdiscord react <thread_id> <thread_id> 👀 --remove    # done with it
ffdiscord react <thread_id> <thread_id> ✅             # and it is resolved
```

## FFBox conversation ids {#conversation-ids}

FFBox conversation ids are
shared by every conversation it has (ask-claude, DMs, reports): one per thread (`conversation.thread_id` UNIQUE), but
they map to threads by position only where a range holds exactly as many threads as ids, so a brief that names
conversations also gives their thread ids or titles.
