---
name: research-the-route-before-you-say-cant
description: "Before an agent (an orchestrator included) tells a person something can't be done, or asks them to do a step themselves, it researches the route (the tool's own docs, the harness's skills and briefs, the machines and the sessions already signed in on them, the tools it and the workers have) and then tries the work or files it for an agent that can. Only a concrete blocker reaches the person, with its evidence, together with the smallest step only they can take (a login, a password or 2FA code typed by them, an approval, a design decision). An orchestrator's own limits (no shell, no browser) are not the system's: it files the work instead of saying can't. Ben corrected this twice: w934/w935 (close Unity on his m5) and w1268/w1287 (the Factions design doc in Claude Design). A route on a person's computer drives only the windows the agent opened, never their Claude desktop app or other open apps (w1287: \"WHY IS IT POKING AROUND IN MY CLAUDE DESKTOP APP\"). The same goes for \"it doesn't exist\": a model, version or product a person names that the agent does not recognise is newer than its training; it checks the web and uses it, and calls it missing only with the URLs checked or the error text (Lens Scout w4, 2026-11-13: Fable 5.2)."
date: 2026-10-14
---

# Before you say "can't" or "you do it", research the route, then try it or file it

**Rule.** Before you tell a person that something can't be done, or ask them to do a step themselves:

1. **Research the route.** The tool's or product's own docs and its import, export and API paths; the harness's skills
   and your brief (editor-ops, the ops worker, the vault); the machines FF Factory runs on and what is already signed
   in there (a person's browser and desktop apps on their own computer, the vault's accounts, `gh`, Steam, FFBox); the
   tools you and the workers have (shell, ssh through the ops worker, browser or computer-use automation, the
   `mcp__machine__*` tools). Write down what you found and where.
2. **Then try it, or file it.** Do the step if your tools reach it. If they do not, file it as work for an agent whose
   tools do: a worker on the machine where the session is signed in (`request_work`, or a `decide_work` note to the
   requester's orchestrator for the ops worker). An orchestrator has no shell and no browser by design; that is the
   orchestrator's limit, not FF Factory's, and its answer is a filed request, never "I can't".
3. **Only a concrete blocker reaches the person**, after the try: what blocked (a login wall, a captcha, a permission
   prompt, a refusal), its evidence (the error text, a screenshot, the doc that says so), and the smallest step only
   they can take: type their own password or 2FA code, click a permission prompt on their own computer, approve, decide
   a design question, confirm money. Say what you will do once they have done it, and declare the wait
   (`waiting_on_person`; [a wait on a person is declared](a-person-wait-is-declared-not-polled.md)).

The limits that stand: never handle, type or ask for someone's password, 2FA code or token; publish, share or spend only
as the rules allow; the reserved acts (deleting, app settings and deploys, releases) stay the person's. A rule that
reserves a step is a reason to ask; "I have no tool for it in this chat" is not.

Never a person's step at all, whatever the research says: closing, opening or restarting Unity (a person's editor on a
main clone too), git commands, copying files or saves, installers and daemon updates
([a wait on a person, first section](a-person-wait-is-declared-not-polled.md), w855, w935).

**Why.** Ben corrected the same mistake twice.

1. **2026-10-10, w934/w935: "close Unity" handed to Ben.** Worker b384063a found Unity open on Ben's m5 main clone and
   stopped with "What Ben needs to do: close Unity... then tell me", git commands included. Ben: "Dude, why are you
   telling me to close Unity? You can close Unity. There's tons of instructions on how to manage Unity instances. I
   can't believe I'm still having to tell you this." The route was in editor-ops all along (save the scenes, quit the
   editor through the bridge or `osascript`, do the work, reopen it).
2. **2026-10-14, w1268/w1287: "I can't create a Claude Design project".** On 2026-10-13 Ben asked w1268 (the
   Multiplayer Factions plan) to "make a Claude design that shows me the plan"; the worker made a self-contained HTML
   file instead. His orchestrator then told him twice that it could not (w1288's brief quotes it: "I can't create a
   Claude Design project ... You can upload the HTML file into it yourself"; w1287's brief: "no agent can sign in to
   claude.ai"). Nobody had looked at what was already there: Ben's m5 runs FF Factory workers, and his browser and
   Claude desktop app are signed in to claude.ai on it. Ben, 2026-10-14: "I want the html design doc in a Claude design
   document for ease of viewing and sharing. I already asked for this." Only then was it filed as w1287, to research
   Claude Design's import routes and try them on the m5 through its signed-in session, stopping with a screenshot at a
   login wall. **How it ended:** the w1287 worker first stopped at a locked screen and at "/design-login cannot run in
   this non-interactive session" and declared both as Ben's steps. Ben: "YOU CAN USE CLAUDE DESIGN FROM CLAUDE CODE".
   The route was a pty: an interactive `claude` under `expect`, `/design-login`, Authorize in a signed-in browser window
   the worker opened, then DesignSync wrote the HTML into a new project (project-memory
   `claude-design-from-a-headless-worker`). A tool's "needs an interactive session" means start one in a pty; it is
   not a person's step.

Both times the agent's own reach was taken for the system's reach, and the person got the work back. lothsahn's
correction of w847 (2026-10-10: "don't ask ben to run installers. Update your instructions. Stop doing that.") was the
same kind, for a machine step.

**How to apply.**

- **Scan before you send.** Any reply, report, brief or `still open:` line with "can't", "cannot", "no agent can",
  "not possible", "you can ... yourself", "you'll need to", "manually", "<Name> needs to" or "what <Name> needs to do":
  each one carries the route you researched (the sources, by name), the try or the filed request (its wNNN, with what
  it is), and, if a blocker is left, its evidence and the one smallest step. Without those, it does not go out:
  research, then try or file.
- **A brief for such work** says "research the route, then try it", names the machine and the signed-in session to use,
  the hard limits (credentials, sharing, money), and what to bring back if blocked: the blocker, a screenshot, the
  route found, the smallest step for the person (w1287's brief is the model).
- **An orchestrator** answers "can you put X into Y?" with a filed request, never with "I can't" from its own toolset.
  The request is cheap; the person asking twice is not.
- **A real "no"** (the product has no such feature, the docs say so) is a sourced claim: quote the doc and its date, and
  offer the nearest route that works.

The checklist lines: [done](../checklists/done.md) item 8, and "Reports and briefs" in [SKILL.md](../SKILL.md).

## Drive only the windows you opened (w1287, 2026-10-14)

**Rule.** On a person's own computer (Ben's m5, a lothsahn machine), computer-use and browser automation touch only:

- windows and tabs **you opened yourself** in this request (`open -a Safari <url>`, a browser you launched), and
- your own tools (Claude Code's DesignSync, `gh`, the `mcp__machine__*` tools, a pty session you started).

Never click, type or scroll in a window the person had open: their Claude desktop app (its chats, threads and
Code sessions), chat and mail apps, their editors, terminals, the FF Factory dashboard tab, a browser window they
were using. That holds when that app is the only one signed in to the service you need. Then you find another route
(a browser window you open, where the session also lives; Claude Code's own tool for the product), or you stop and ask
for the smallest step.

**Why.** w1287 (2026-10-14, putting the w1268 Multiplayer Factions design doc into Ben's Claude Design). Chrome on the m5 was
signed out of claude.ai, so the worker went to the Claude desktop app, which was signed in as Ben. Ben was using it at
the time, with a live thread running. The worker switched it from Code to Chat mode and opened the sidebar's
More menu twice, looking for Design. Ben: "WHY IS IT POKING AROUND IN MY CLAUDE DESKTOP APP". Two better routes were
there all along. Safari, in a window the worker had opened itself, turned out to be signed in to claude.ai. And Claude
Code reaches Claude Design directly (Ben: "YOU CAN USE CLAUDE DESIGN FROM CLAUDE CODE"; the recipe is project-memory
`claude-design-from-a-headless-worker`). The worker put the app back to Code mode with one click and reported each click.

**How to apply.**

- **Before the first click**, write down the app (bundle id) and the window id you opened, and pass that same
  `--window-id` to every `orca computer` call. `list-windows` first: a window that was there before you started is not yours.
- **A signed-in session in someone's app is not an invitation.** Try a browser window you open (`open -a Safari <url>`
  opens a new tab in a window you can then own; check each browser, since sign-in differs: on the m5 Chrome was signed
  out and Safari signed in), then the product's own CLI or Claude Code tool, then the smallest step for the person.
- **If you touched a person's window**, put it back as it was (compare against your first screenshot) and report
  every click and what it changed. Don't read or publish anything of theirs you saw (chat titles, threads).
- **At the end**, close what you opened except what the person should see (the project tab), and say which windows
  you closed and which you left open.

The checklist line: "Drive only the windows you opened" in [SKILL.md](../SKILL.md), "Reports and briefs".

## Drive only the player you launched (w1856, 2026-10-23)

**Rule.** A built player you send input to, screenshot or record is one **you** launched in this request, named by the
pid `player_slots.py launch --detach` printed. Its agent channel is that pid's own `AgentControl/session-<pid>.json`,
written after the launch: `python scripts/nightly/player_slots.py mine --one` (game repo) prints it, from your session's
leases. Never the newest file in `AgentControl/`, never "the newest FinalFactory process": every player on the computer,
any worker's, writes into that one folder, and the newest is whoever started last.

**Why.** Worker c28c5061 (w1767/w1768, BEAST, 2026-10-23) found "its" player by taking the newest agent session file and
sent its input to another worker's player on the same machine. Ben's request (w1856): "Make the drive-game /
agent-control tooling bind to the player the worker itself launched (by pid or slot), never the newest session file".
BEAST ran 7 workers at once that morning (portal journal, 09:56 UTC); two players starting minutes apart is the
normal case, not a corner. w1232 had
already lost runs to a stale file of a dead player whose pid Windows reused.

**How to apply.**

- Keep the pid from your launch's JSON (`{"pid", "slot", "agent_session"}`); pass it to everything: `ff-agent --pid`,
  `record_clip --pid` (or `--player`, which now asks `player_slots.py mine`), `read_os_cursor.ps1 -PlayerPid`.
- Lost it? `player_slots.py mine` lists yours (FF_SESSION_ID's leases) with each one's session file, or `stale_session_file`
  when the file there predates the player. Several: `--one --pid <n>`. None: launch one; do not borrow one.
- A player a person or another worker started is theirs, like a window they opened (the section above).

## A worker hands up the requests it cannot file (w2969, 2026-11-03)

**Rule.** A worker has no `request_work`, so it cannot file a request. When its work leaves new requests to file
(build stages, a follow-up fix, briefs it wrote), it calls `hand_up_requests` with one `{title, brief}` per request,
each brief written so it can be filed as it stands. The tool sends them to the requester's orchestrator as
`[follow-ups to file]`, and the request's DONE waits until each one is filed (`request_work` with `related_ids`
naming it) or its person closes the request. Writing "I couldn't file these" or "someone must file" in a report is
not a route: say what you handed up, and with how many.

**Why.** On w2194 (the Ancient Dragon design), Ben approved "Build it in the five stages as designed, numbers tuned in
stage 5". The worker wrote the five briefs and reported "I couldn't file the five build requests myself, because none
of my tools can create a request". That report went to no orchestrator, the cleanup's "is it done?" got a DONE, and
the request closed with nothing filed until Ben's orchestrator filed w2962 to w2966 by hand five days later. Ben: "Also
fix the harness for whatever caused the dragon work to not start". FF Factory now reads such a sentence as a hand-up
too, but the tool carries the briefs and the count.

**How to apply.** Before your DONE, list the requests your work leaves for later; hand them up in one
`hand_up_requests` call; name them in the report ("handed up 5 build requests: stage 1 ..."). An orchestrator that
gets `[follow-ups to file]` files each with `related_ids`, or closes the request saying why they are not wanted.

## No click-steps for what an agent route does: `portal_action`, or hand up the route (w8928, 2026-12-09)

**Rule.** An orchestrator never sends its person steps to click in the portal ("open Projects & People, click Link on
Kyle's row") for something an agent route can do. Its own `portal_action` runs any route of the person's page as that
person, with the page's own checks: a login added, a set-password link, project grants, a machine assigned to a project,
vault lending, a device decided, a delegation approved. A change needs their turn or their words verbatim, and a delete
or a revoke needs a turn they started. Other tools cover the rest (`set_app_config`, `update_work`, the ops worker's
`fffctl` for the VM). Only what stays the person's own reaches them: a secret they type, their browser's own sign-in,
an approval, a design decision. `portal_action` with no method lists those, with why. When no route exists, do the
part you can and hand up a request to add the route (`request_work`; a worker `hand_up_requests`) in the same turn.
A "click here" note is not a route.

**Why.** Kyle needed a set-password link (w8913). Ben was told to click Link on Kyle's row in the portal, and the link
was not made in the meantime. Ben, 2026-12-09: "in general everything this webapp can do, like new users or whatever,
should be able to be done agentically. very rarely should i have to use the UI as a human". The same day he asked for
his vault lending to Wingman (w8926) to be switched on "without clicking". w8928 added `portal_action` and a test
that fails when a new page route is left unclassified, so every button has an agent route or a written reason why
it stays the person's.

**How to apply.** Before a message to a person names a button, a page or "in Settings", ask whether
`portal_action` (or another tool) does it. If it does, do it in their turn, or ask them on a card to decide, never
to click. If it is refused, quote its reason and ask only for that step. If nothing does it, hand the route up as a
request and say so.

## Check the web before you say it doesn't exist (w4, 2026-11-13)

**Rule.** When a person names a model, software version, product, release, API or feature you do not recognise,
assume it came out after your training cutoff. Look it up (official docs, release notes, model lists, the tool's own
`--help` or API) and use it. Say it does not exist or is not out yet only with evidence: the URLs you checked, or the
exact error text. An orchestrator or dispatcher that cannot check the web does not relay its doubt as fact: it briefs
the worker to look the thing up and use it, and passes the person's name for it on unchanged.

**Why.** In Lens Scout's ledger (Ben's deployment), Ben asked on w2 (the Unreal-versus-own-engine analysis) for "a fable
5.2 deep think". His orchestrator told him "Fable 5.2 isn't a model I know of" and briefed "use 5.2 if it exists, else
5.1". The dispatcher and the worker took that as fact: the worker wrote "Fable 5.2 doesn't exist" and ran Fable 5.1. No
one checked the web. Claude Fable 5.2 had been out since 2026-11-09
(https://www.anthropic.com/news/claude-fable-and-mythos-5-2). Ben: "fable 5.2 does exist god damnit check the fucking
internet", and then: "why the hell do you not check that kind of thing ? you know your training data is limited. check
the internet update the god damn harness so you dont make these mistakes". Each agent's training ended before the
release. An agent's own prompt can lag too: a "the most recent models are ..." line is a snapshot, not a list of
everything that exists.

**How to apply.** Before you write "isn't a model I know of", "doesn't exist", "not released yet" or "if it exists",
search for it (`WebSearch`, the vendor's docs, `<tool> --help`, the API's model list). Found: use it, with the
person's name for it. Not found: say what you checked (the URLs, the exact error), and still try it once where trying
is cheap (an API call with that model id). A brief carries the person's words unchanged ("Fable 5.2"), not "X if it
exists, else Y".

## A shell approval is a nudge to find another route (w5914, 2026-11-26)

**The rule.** Prefer the dedicated tools to the shell (Read, Grep and Glob to read and search, Edit and Write to
change a file, an `mcp__machine__*` tool for FF Factory's steps) and avoid any command that needs a person's approval.
When FF Factory denies a shell command with `[FF Factory, w5914: no person was asked yet]`, no person has seen it yet:
do the same thing another way that needs none (a dedicated tool, an MCP tool, or the command without the part Claude
Code flagged, such as one step per call or a delete with every path written out). Only when there is truly no such
route, run the same command again with its description starting `No other route: ` and the concrete reason: what you
need, and why no tool or allowed command does it. A person is asked then, with your reason beside the command, and FF
Factory files a request to build that route. When the harness later denies the command naming a new route, use that
route; don't ask for the old command again.

**Why.** lothsahn, 2026-11-26: "Every time a worker needs approval for a bash command, can we send it back a message
asking if there's a non bash way to do it rather than blocking on bash approval?", and "Make this part of the FF
harness, not just your rules for yourself". Workers sat waiting on approval cards for commands a Read, an Edit or an
MCP tool would have done. In one case, w5869's card d732483b stayed on lothsahn's panel after the worker had been told to
use Edit instead. The harness now enforces it (ff-factory `docs/bash-nudge.md`, `server/bashNudge.ts`): one nudge per
command per agent per turn, one route request per need, and the card clears when a message reaches the worker, its
turn ends or the route deploys.

**How to apply.** Read the nudge as "find the route", not as a refusal to argue with. A bare retry with no reason
still reaches a person, and so does a vague one ("needed it"), but either one wastes that person's time and files a
route request nobody can build. Give the reason a reviewer could act on: "No other route: unity-slot run needs a
second editor for the peer run and no MCP tool starts one".

## Call a tool by the name your tool list has (w7018, 2026-11-29)

**The rule.**
- Call an MCP tool by its full name: `mcp__sandboxes__list_work` for an orchestrator, `mcp__machine__read_work` for a
  worker. Briefs, memory files and compaction summaries name tools bare for short.
- A built-in never takes a prefix, and its name is case-sensitive: `Read`, `ToolSearch` and `Bash`, never
  `mcp__sandboxes__Read` or `bash`.
- A deferred tool, Claude Code's own `Monitor` and `TaskStop` included, is loaded with ToolSearch (`select:Monitor`)
  before its first call.
- `Grep` and `Glob` are missing from some Claude Code builds. When your tool list lacks them, search with `grep` and
  `find` in the shell.

**Why.** lothsahn asked for w7018: "Also considering fixing the tools to make them easier to use or to fix an issue
that they might have." One week of transcripts, 2026-11-22..29, measured with search_transcripts:
- 53 orchestrator calls and 4 worker calls of a portal tool by its bare name failed with "No such tool available".
  The commonest were update_work, message_agent, list_work, request_work and decide_work. Most came right after a
  compaction, whose summary wrote the names bare.
- 16 calls were a built-in called with the portal prefix (`mcp__sandboxes__ToolSearch`, `mcp__sandboxes__Read`).
- 19 calls were lowercase `bash`.
- 17 calls were Monitor or TaskStop without ToolSearch. Claude Code's "Blocked: sleep" message suggests Monitor.

The harness now adds the rule to every brief's deferred-tools line and to every automatic compaction's focus
(ff-factory `server/toolManifest.ts` toolNamesRule, `server/autoCompact.ts` withToolNames).

**How to apply.** After a compaction, take a tool's name from your tool list, not from the summary. When a call answers
"No such tool available", look up the exact name (`ToolSearch` with `select:` or a keyword) before you try again. Never
retry the same name.

## Edit: copy old_string from a fresh Read (w7018, 2026-11-29)

**The rule.**
- Take `old_string` from a Read of those exact lines in this turn. Never retype it from memory or from a diff.
- Pick an anchor without backslashes. A Windows path or a regex in `old_string` loses its backslashes on the way
  through JSON unless each one is doubled: `V:\ffw` arrived as `V:fw`.
- Tabs and CRLF line endings must match the file's own.
- When an Edit fails, Read the lines again and copy them. Don't guess a variant.

**Why.** In the same week (w7018), 47 worker Edits failed with "String to replace not found". Most had a Windows path
or a regex that lost its backslashes, and most of the rest had tabs or CRLF endings the old_string did not have. Each
failure cost a retry, and some cost several.

**How to apply.** For a span full of backslashes, anchor on a nearby line without any and replace the block around it.
Or make the change with a short script written by Write.

## Never pipe an `eval` that sets your shell's variables, and guard every `cd` into one (w7916, after w7626, 2026-12-03)

**The rule.**
- A line that sets variables in your shell (`eval "$(ffu-slot take ...)"`, `eval "$(ffu-slot where)"`, `source`,
  `export`) stands alone: never `| tail`, `| head`, `2>&1 |` or any pipe after it. A pipeline runs each part in a
  subshell, and what the subshell sets is gone when it ends. To quiet one, redirect inside the `$(...)`:
  `eval "$(ffu-slot take --branch <b> 2>/dev/null)"`.
- `cd` into a directory held in a variable as `cd "${VAR:?what is missing}" || exit 1`. `cd ""` succeeds and leaves
  you where you were, so `cd "$VAR" || exit 1` does not stop on an empty variable.
- Before a command that pushes, merges or commits (`ff-pr push`, `git push`, `git merge`), the call must already have
  failed if it is not in the checkout you meant.

**Why.** In w7626 (FFU's Antimatter Cloud art), one shell call ran
`eval "$(ffu-slot take --branch <b>)" 2>&1 | tail -2; cd "$FFU_DIR" || exit 1; ... ff-pr push`. The pipe ran the eval
in a subshell, so `FFU_DIR` stayed empty in the shell that went on. `cd ""` succeeded, and `ff-pr push` ran in the game
sandbox: it merged origin/master into `sandbox/slot2-w7626`, a branch with no work and no PR, and pushed it. The branch
was deleted at once. The `|| exit 1` guard had been added after w5476 for the case where `cd` fails; it never fired,
because an empty `cd` does not fail.

**How to apply.** Write the slot preamble as two lines, the eval alone and then the guarded `cd`:

```sh
eval "$(ffu-slot where 2>/dev/null)"
cd "${FFU_DIR:?no ffu slot}" || exit 1
```

The same holds for any variable you `cd` into before a write (`$TMPDIR` clones, a worktree path): `${VAR:?}`.
Checklist: [tool calls](../checklists/tool-calls.md), item 7. Skill: `ffu-build-test`, "Never `cd` into a slot path
you remember".
