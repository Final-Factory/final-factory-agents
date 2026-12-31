# evidence-gate: Reports and briefs

Moved whole from evidence-gate SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## Reports and briefs

- Label each number and recommendation **measured**, **sourced** or **guess**. Say what you saw,
  not what a title, a measurement table or a tool verdict implies.
- **Terminology: connectors, not belts** ([lesson](../lessons/public-copy-sounds-like-the-person.md#terminology-connectors-not-belts-w100526-2026-12-31), lothsahn, w100526): Final Factory has **connectors**, not belts. Never write "belt" / "belts" in docs, skills, PRs, reports, or public copy (except when quoting a literal legacy on-disk symbol or path).
- A brief for consequential work lists the decisions the work must settle, and says the worker
  settles its own guesses.
- **A crash-repro brief states its budget: stop after one crash** of a person's machine ([checklist](../checklists/crash-repro.md), w3740).
- When you pass on someone's report, keep its labels. A guess never becomes a recommendation on
  the way up.
- **"How it always worked": read today's handler (and a year-old one) before changing it** ([lesson](../lessons/settle-your-own-guesses.md#how-it-always-worked-read-todays-handler-before-you-change-it-w2097-2026-10-25)).
  Change only what the code does not already do (w2097: the E key already did what Ben described; the "fix" was reverted).
- **A crash inside a GPU driver is not "nothing to fix" yet** ([lesson](../lessons/settle-your-own-guesses.md#a-crash-inside-a-gpu-driver-is-not-nothing-to-fix-until-four-checks-are-done-w956-2026-10-13)).
  Before a NOT-A-BUG verdict on a crash with only driver frames, give the driver's date and how far behind
  current it is (vendor release notes), the CPU from the dump (stream 7; Intel family 6 model 0xB7/0xBF is
  Raptor Lake), the game step that fed the driver and how long it runs, and a lever that keeps that player
  booting or why there is none (w956: Ben reopened "driver, nothing to fix").
- **Mod code: fetch the source through app-gherik before Steam Workshop or steamcmd** ([lesson](../lessons/settle-your-own-guesses.md#mod-code-fetch-the-source-through-app-gherik-before-steam-workshop-or-steamcmd-w2755-2026-11-01)).
  List the installation's repos (`GH_REPO=Gherik1/TowBot gh api installation/repositories`) and clone the mod from there; the
  token is never printed; a mod not in the list goes to the Workshop or steamcmd, and the report says so (w2755).
- **A desync in Gherik's mod gets a fix PR on the mod's repo** ([lesson](../lessons/settle-your-own-guesses.md#mod-code-fetch-the-source-through-app-gherik-before-steam-workshop-or-steamcmd-w2755-2026-11-01)).
  Source through app-gherik, based on `develop` when ahead of `master`, the PR names the report ids, what differs between
  peers and why the fix is deterministic; never merged by you, no permission needed, a doc note alone is a miss; patch
  attached with `publish_attachment` if the App cannot open a PR.
- **A tool's "lost" and a subagent's file are guesses until checked** ([lesson](../lessons/settle-your-own-guesses.md#a-tools-lost-and-a-subagents-file-are-guesses-until-checked-w3627-2026-11-08)).
  A `lost_lines.py` line is lost only when it is gone on origin/master (the tool says gone, still there or rewritten); a
  read-only subagent (`code-analyst`, `Explore`, `scout`) answers in its reply, so never wait on a file from it (w3627).
- **A subagent's "ruled out" is a guess until you re-open it** ([lesson](../lessons/settle-your-own-guesses.md#a-subagents-ruled-out-is-a-guess-until-you-re-open-it-w4344-w4599-2026-11-17)).
  Re-open or re-run each subagent claim your result rests on, a negative one first, and say which you checked; steps that
  chain on each other's output stay in your own loop (w4344, w4599; done checklist line 13).
- **A cause is named only from a repro under the reporter's conditions** ([lesson](../lessons/settle-your-own-guesses.md#name-a-cause-only-from-a-repro-under-the-reporters-conditions-w844-w2448-2026-10-28)).
  Before a report says "the cause", list the reported save, mods, settings, machine/GPU and exact symptom beside the
  repro's; remove each difference or show the cause with and without it, and say which conditions were matched.
  Otherwise it is a contributing factor (w844: "bats arrive too late" for "never flew out"; w2448: only with the mod loaded).
- **A claim about what another system does comes from that system** ([lesson](../lessons/check-the-other-systems-live-config.md)).
  Before you relay "X is not built", "nothing will investigate this" or "that is off" from one
  system's tool about another, read the other system's live config or state (for FFBox,
  `ffbox_activity show config` / `show signatures`) and quote the key and value, or say unknown.
  For what FF Factory itself did (a deploy, a clean-up, an update, a restart), read the portal's own logs with
  `mcp__machine__portal_logs` (w920) and name the source and window; never infer it from the code.
- **A hold or "not on X" is read live, never copied from a brief** ([lesson](../lessons/check-the-other-systems-live-config.md#a-hold-a-ban-or-a-not-on-x-is-read-live-never-copied-from-a-brief-w6687-2026-11-28)).
  Before a brief, request_pair `avoid`, decide_work `needs` or `pin` keeps work off a machine, read the live lists
  (the capacity block's `Crash holds now` line and HELD tags, `clear_crash_hold`, config `placement`) and cite what you read.
- **What is in a player's build comes from running it** ([lesson](../lessons/whats-in-a-players-build-is-checked-by-running-it.md)).
  "X is in Build N", "players on development have it", "it's not in pre-1.0": run that build (or a player of its exact
  commit) and open X, and say what you ran; from a grep, git ancestry or a past report it is a guess that names the
  build to run. Asked to investigate, a doubt your quick look leaves is settled by the run, and an orchestrator files
  it in the same turn. A player-facing fix's DONE names the Steam branch and build that carry it (`Ships in:`) and
  whether pre-1.0 needs a cherry-pick (`pre-1.0:`); `python "$FF_SKILLS/evidence-gate/build_claim_check.py" <report> [--done]` checks both
  (w1770: Ben, "so you're lying to me, or you didn't actually check").
- **Port to pre-1.0 only hangs, crashes, desyncs or what was asked** ([lesson](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#port-to-pre-10-only-hangs-crashes-desyncs-or-what-the-request-names-w6507-2026-11-27)):
  is this a hang, crash or desync fix, or did the request name 0.50? If neither, no pre-1.0 port; master only
  (lothsahn, 2026-11-27, w6507: "Stop putting fixes in .50!").
- **An FF1 game change is reviewed by a person before work starts** ([lesson](../lessons/a-fix-pr-names-its-reports.md#an-ff1-game-change-is-reviewed-by-a-person-before-work-starts-w100240-2026-12-28)):
  a bug you find is reproduced and handed up as a brief, not fixed, unless it is a crash, hang, stall or desync; tests and
  tooling need no review (lothsahn, 2026-12-28, w100240).
- **Every FF1 bugfix checks and fixes FFU too** ([lesson](../lessons/a-fix-pr-names-its-reports.md#every-ff1-bugfix-checks-and-fixes-ffu-too-w9165-2026-12-14)):
  after fixing an FF1 bug, check `Final-Factory/ffu` for the same bug (by play or test where FFU has the feature)
  and fix it there in its own PR, porting missing FF1 systems as needed (or handing up a follow-up when big); report
  an `FFU:` line naming the FFU PR, why FFU is unaffected, or the follow-up (lothsahn, 2026-12-14, w9165).
- **List environment variables by name, never their values** ([lesson](../../project-memory/memories/list-env-by-name-never-values.md)).
  `env | cut -d= -f1 | grep -i <word>`, or `printenv NAME | wc -c` to see a value is set; never `env | grep` and a sed
  that redacts what you thought of (w1664: a filter on TOKEN printed the vault's FFSTEAM_PASSWORD into a transcript).
- **Compile-check before you start the editor after a revert or a delete** ([lesson](../../project-memory/memories/compile-check-before-you-start-the-editor.md)).
  Change code with the editor running and `refresh_unity`. With it stopped, `git grep` every name you removed (tests
  too) and run editor-ops' offline compile check before `unity start`/`restart`: a compile error on disk at boot puts
  the editor on the "Enter Safe Mode?" prompt with no bridge (w1470, w1495).
- **Research the route before you say "can't" or "you do it"** ([lesson](../lessons/research-the-route-before-you-say-cant.md)).
  Before you send a person "I can't", "no agent can", "you can ... yourself" or "<Name> needs to", research the route
  (the tool's own docs, the skills, the machines and the sessions already signed in on them, the tools you and the
  workers have), then try it or file it for an agent whose tools reach it; an orchestrator's own limits are not the
  system's. Only a concrete blocker reaches the person, with its evidence and the smallest step only they can take
  (their own login, password or 2FA code, an approval). Ben corrected this twice: w935 (Unity on his m5: "You can close
  Unity") and w1287 (the Factions design doc in Claude Design: "I already asked for this").
- **Check the web before you say it doesn't exist** ([lesson](../lessons/research-the-route-before-you-say-cant.md#check-the-web-before-you-say-it-doesnt-exist-w4-2026-11-13)). Before you write or relay that a model, software version, product, release, API or feature a person named does not exist or is not out yet, look it up (official docs, release notes, model lists, the tool's own `--help` or API) and use it: what you do not recognise is newer than your training. Call it missing only with the URLs you checked or the exact error text; without web access, brief a worker to look it up, with the person's name for it unchanged.
- **A shell approval is a nudge to find another route** ([lesson](../lessons/research-the-route-before-you-say-cant.md#a-shell-approval-is-a-nudge-to-find-another-route-w5914-2026-11-26)).
  Prefer Read, Grep, Glob, Edit, Write and `mcp__machine__*` to the shell. Denied with `[FF Factory, w5914: no person was
  asked yet]`: take the route that needs no approval; only with none, run it again described `No other route: <the
  concrete reason>`; once the harness names a new route, use it (lothsahn, w5914).
- **Call a tool by the name your tool list has** ([lesson](../lessons/research-the-route-before-you-say-cant.md#call-a-tool-by-the-name-your-tool-list-has-w7018-2026-11-29)).
  An MCP tool by its full name (`mcp__sandboxes__list_work`, `mcp__machine__read_work`), never bare as summaries write it;
  a built-in never prefixed and case-sensitive (`Read`, `Bash`); a deferred one, `Monitor` and `TaskStop` included,
  through ToolSearch first. A week of these cost 109 failed calls (w7018).
- **Edit: copy old_string from a fresh Read** ([lesson](../lessons/research-the-route-before-you-say-cant.md#edit-copy-old_string-from-a-fresh-read-w7018-2026-11-29)).
  No backslash spans (they arrive halved), the file's own tabs and line endings, a failed Edit read again and never
  guessed (47 failed in a week, w7018).
- **A shell preamble fails closed** ([lesson](../lessons/research-the-route-before-you-say-cant.md#never-pipe-an-eval-that-sets-your-shells-variables-and-guard-every-cd-into-one-w7916-after-w7626-2026-12-03)). Never pipe or redirect an
  `eval "$(ffu-slot take|where ...)"` (a pipe runs it in a subshell and its variables are lost; quiet it with
  `2>/dev/null` inside the `$(...)`), and `cd "${FFU_DIR:?no ffu slot}" || exit 1`, since `cd ""` succeeds. In w7626 both
  together let `ff-pr push` merge origin/master into an empty game sandbox branch and push it (w7916).
- **Drive only the windows you opened** ([lesson](../lessons/research-the-route-before-you-say-cant.md#drive-only-the-windows-you-opened-w1287-2026-10-14)). Before any
  computer-use click or key on a person's computer, name the app and the window id you opened in this request and pass
  that window to every call; never click, type or scroll in a window they had open (their Claude desktop app, chat,
  editor, terminal, dashboard), even when it holds the signed-in session you need: open your own browser window or use
  Claude Code's own tool. Touched one by mistake: put it back and report each click (w1287; Ben: "WHY IS IT POKING
  AROUND IN MY CLAUDE DESKTOP APP").
- **Drive only the player you launched** ([lesson](../lessons/research-the-route-before-you-say-cant.md#drive-only-the-player-you-launched-w1856-2026-10-23)).
  Input, screenshots and clips go to the pid your `player_slots.py launch --detach` printed, through that pid's own
  session file (`player_slots.py mine --one`), never the newest file in `AgentControl/` or the newest FinalFactory
  process: every worker's player writes there (w1856: a worker drove another worker's player on BEAST).
- **A decision card stands on its own** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#a-card-stands-on-its-own-what-the-request-is-why-you-ask-now-what-each-answer-does-w7369-2026-12-01); [checklist](../checklists/card.md)):
  `about` says what the request is and why you ask now in plain words, never an id or a title alone; each answer says
  what happens if picked (w7369, lothsahn: "What is this question about?").
- **A visual question shows its stills in the card** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#a-visual-question-shows-its-stills-in-the-card-and-a-gate-reads-the-field-its-brief-names-w2478-2026-10-28)).
  A question about a look, clip or layout inlines the still or clip in the question or its option as `![what](../<path>)`;
  FF Factory refuses one on a request with review media that shows none (w2478; Ben: "i need to see previews"). A gate
  you build is tested with input written the way its brief says (w1602 read ids from words the brief kept them out of).
- **Never ask a person what they already answered** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#never-ask-a-person-what-they-already-answered-w1812)).
  Before you ask (`waiting_on_person`, `decide_work ask`, `ask_person`, a relayed `[needs you]`), read the request's
  notes and log and those of the other requests its worker holds: an answer given after the question was raised is the
  answer, so pass it on. One question on several requests is asked once (w1812; Ben: "i already answered this why are
  you asking me in the waiting on input for this still"). FF Factory refuses an ask the person's notes may settle
  (w2756): read the note it names; if it leaves something open, call again with `decided_override`, never the same call
  (six refusals in 8 h, w4495). A design pick puts each option's own stills in that option (w2664).
- **Never file or propose what a person decided against** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#never-file-or-propose-what-a-person-decided-against-w7316)).
  Before you file (`request_work`, `hand_up_requests`) or propose work, search the request's notes and log and those of
  its predecessors (the requests it names, its parent's dropped follow-ups) for an earlier decision against it, and read
  the "Decided against earlier" lines in `read_work` (an orchestrator: `record_decline` with no arguments lists its
  person's). A decline heard in chat is recorded with `record_decline`; `request_work` holds a matching filing until
  `override_decline` quotes the person's own words in this turn (w7316: lothsahn declined w6780's flying-station
  follow-up and it was filed as w7302 seven hours later, "I thought we decided not to do w7302"; w6599: "we already said
  we wanted the saves not to use the default save location for workers, I thought?").
- **A decided UI change gets no look OK** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#a-decided-ui-change-gets-no-look-ok-w2084)).
  Before any question for Ben, read every note of his on the request and its related requests, from the start. His
  wording or behaviour added as plain text in an existing component, nothing else moved, merges on green with his words
  quoted; new components, layout and art still need his OK on stills (w2084, #2395; Ben: "i already answered this. you
  keep asking me questions i already answered"). A note that says what to change in art or layout is not an OK of
  the new look: when FF Factory refuses such a card as "already decided", call `waiting_on_person` again with
  `decided_override` naming the new art or layout (w2617).
- **An approval ask explains every change, with a cropped, marked pair** ([lesson](../lessons/a-person-wait-is-declared-not-polled.md#an-approval-ask-explains-every-change-with-a-cropped-marked-pair)).
  Before you ask anyone to OK a change (UI, behaviour or look), each change gets its own section: Before (the player's
  steps and what they saw), After, Fixes, Code (file, method, old -> new value), Unchanged, and a before/after pair from
  `approval_ask.py mark`, cropped to what differs and ringed. `approval_ask.py check <ask.md>` must pass before the
  `waiting_on_person` card goes out (Ben: "youre not explaining in detail what youre changing. i dont get it").
- **Say what every id is, every time** ([lesson](../lessons/say-what-an-id-is.md)). Before you send
  anything a person reads, scan it for request ids (w293), PR numbers (#972), commits, worker or
  session ids and sandbox names: each one gets its plain-English words beside it, on every
  appearance, not only the first.
- **Review media goes inline via `publish_review`, never `publish_attachment` or a bare path** ([lesson](../lessons/visual-fixes-are-verified-by-looking.md#review-media-goes-inline-never-as-a-bare-path-w1384)). Publish preview images, screenshots, visual comparisons, and clips with `publish_review` (`/srv/fff/review/<topic>/<file>.png`), NEVER `publish_attachment` (`att_` downloadable links; reserve `publish_attachment` for non-visual downloads like logs, saves, CSVs, zips). For visual comparisons (before/after, A vs B, quality/format/UI options), publish matching paired frames (same camera/view/crop) with clear filenames and labels so the orchestrator can embed them inline (`![caption](</srv/fff/review/...>)`) and attach them as scrollable `stills` (`{path, look_at, sides}`) in decision cards. Before you send anything a person reads, scan it for `att_` image links, review paths (`/srv/fff/review/…`), folders, wildcards and `.mp4`/`.png`/`.jpg` names: each still and clip is its own `![name](<absolute path>)` line, a folder is each of its files (newest first, never `.preview/`). Ben, 2026-10-15: "Stop giving me paths to videos and inline the videos like you should be doing and I've reminded you as such like 100 times" (w1384). lothsahn, 2026-12-31 (`w100443`): "Please make sure that in the future for preview images (especially comparisons) they're built inline and with comparisons I can scroll between and not downloadable links" (w100450).
- **No human-time estimates** ([lesson](../lessons/no-human-time-estimates.md)). Before you send a
  report, plan or TL;DR, scan it for sizes in days, weeks, months or sprints ("1–2 weeks",
  "weeks to months"). Rewrite each as scope (files and systems touched, surfaces, risk,
  dependencies) or as a measured agent wall-clock time or cost from a named comparable run,
  labelled measured. No comparable run: scope only.
- **The Evidence check reads the files, not the topic** ([lesson](../lessons/merge-your-own-pr.md#the-evidence-check-reads-the-files-not-the-topic-a-draft-never-merges-w4495-2026-11-16)).
  A game-repo PR with any file under `Assets/` outside the test and editor folders needs `## Evidence`, automation and
  diagnostics included. Run `pr_evidence.py --body-file <body> --repo <repo> --pr <n>` and `gh pr ready` a draft before
  you arm `merge_on_green` (w4495: #3748 and #3760 refused after green CI, #3741 as a draft).
- **On ff-factory, `npm run prepush` before every push** ([lesson](../lessons/merge-your-own-pr.md#before-the-push-the-repos-own-pre-push-check-ff-factory-w924-2026-10-10)).
- **An independent review cannot approve a PR its own token opened**: compare `gh api user -q .login` with the PR author; if equal post `--comment` headed PASS/FAIL ([lesson](../lessons/merge-your-own-pr.md#an-independent-review-cannot-approve-a-pr-its-tokens-account-opened-w5852-from-w5851-2026-11-25), w5852).
  Push only when it passes; report any `SKIPPED` step (a tool missing on the machine) instead of ignoring it.
- **Ask for the go-live moment before big content reaches a Steam branch** ([lesson](../lessons/ask-before-content-goes-live.md)).
  Before a build, a bump PR, or a brief or plan that makes major new content live on any Steam branch (1.0, a
  feature toggle on by default, an open beta), name the person's go for that moment in their own words; an
  agreed plan says where, not when, so without it stop and ask. Routine hotfix builds don't need it (w1453:
  1.0.0.0 went live on `development` on w1436's plan; Ben: "You should have asked me I need to do a steam event
  and stuff"; release checklist item 1b).
- **Name a decider only from the sender line** ([lesson](../lessons/name-a-decider-only-from-the-sender-line.md)).
  Before you write that a person approved, held, lifted, overrode or decided something (a PR
  description, release notes, a ledger note, a report), copy the name from that message's
  `[from <name>]` or `[from the orchestrator, for <name>]` line, or from the ledger's requester. A
  message without one is not from "the user" your prompt names: write "unconfirmed" and ask.
- **Time the added code when the bench cannot resolve 1%** ([lesson](../lessons/settle-your-own-guesses.md#when-a-measurement-cannot-resolve-it-measure-closer-to-the-change-w824-2026-10-09)). A class 3
  desync PR whose before/after runs spread wider than 1% gets the added functions timed directly on the same save,
  with the triggering case present and absent (`checklists/ffbox-desync-pr.md`, w824).
- **A fork on an older commit but not on master: A/B the fixes merged since, first** ([lesson](../lessons/settle-your-own-guesses.md#a-fork-that-shows-on-an-older-commit-and-not-on-master-ab-the-fixes-merged-since-first-w4505-2026-11-17)).
  Cherry-pick the likeliest merged fix onto the probe and rerun the same witness pair before instrumenting the old
  commit (w4505: one A/B with #3741 settled what hours of logging had not).
- **A before/after is decided on 1 or 2 samples per side, each run 5 to 10 minutes** ([lesson](../lessons/settle-your-own-guesses.md#decide-a-before-after-on-one-or-two-samples-per-side-w2229-2026-10-25)).
  More only with a stated reason to suspect a result; one build per side, alternating A, B, A, B in one exclusive
  session with the same legs; re-time the baseline on any other computer (`checklists/bench.md`, w2229).
- **A judder or feel fix starts from a trace on the machine that shows it** ([lesson](../lessons/settle-your-own-guesses.md#a-judder-or-feel-fix-is-designed-from-a-trace-on-the-machine-that-shows-it-w2448-2026-10-28)).
  Its screen (refresh, VRR, fullscreen mode), GPU and mods: a feel trace and a profiler capture there before any code; a
  cause modelled elsewhere is a guess (w2448: adaptive vSync built for a fixed-refresh model, while the laptop ran G-SYNC
  and a mod's 6.3 ms `Update` delayed one frame in ten).
- **A timed A/B gates done only for a performance goal; one ticket for all its legs** ([bench](../checklists/bench.md)).
  lothsahn, w4924: "Timed tests gate only perf-goal requests; others merge and time after". Any other change merges
  on green CI and hands up its after-merge timing, reverted if it regresses. An A/B keeps one exclusive ticket across
  its legs (`bench_leg_done`, one held `timed`); a ticket per leg queued at the back each time (w4787: 18 tickets, 314
  min waiting).
- **A speed-up is one build, switched off and on, back to back** ([lesson](../lessons/settle-your-own-guesses.md#a-speed-up-is-one-build-switched-off-and-on-back-to-back-w1069-2026-10-13)).
- **An A/B on one machine: prove the action happened, run both builds at once and swap the CPU sets** ([lesson](../lessons/settle-your-own-guesses.md#an-ab-on-one-machine-check-the-thing-happened-and-run-both-builds-at-once-w1329-2026-10-15)).
  Before you report a performance gain, measure the same build with the change switched off and on, back to back on
  the same machine, and check that a system the change does not touch reads the same in both (within about 10%); a
  run from earlier is not a baseline on a shared machine (w1069: 2.3x against an earlier run, 20% against the switch).
  Before each leg, nothing of yours still runs: `TaskStop` does not end the loop script or its player, so list the processes and
  `ff-leftovers list` first ([w1258](../lessons/settle-your-own-guesses.md#before-every-leg-nothing-of-yours-is-still-running-w1258-2026-10-14)).
- **An equivalence test of a pruned search puts a tie on each bound** ([lesson](../lessons/settle-your-own-guesses.md#an-equivalence-test-of-a-pruned-search-puts-a-tie-on-each-bound-and-fails-on-the-flip-w1069-2026-10-13)).
  Before you call an index or pruned search "the same pick as the full scan", have a case with a tie exactly on each
  bound it stops or skips on, and see the test go RED with that bound's `>` flipped to `>=` (w1069: random worlds all
  passed the flip).
- **A test proves a fix RED with the fix reverted where the game calls it** ([lesson](../lessons/settle-your-own-guesses.md#a-test-proves-a-fix-red-with-the-fix-reverted-where-the-game-calls-it-not-only-in-the-helper-w4770-2026-11-19)).
  A test that calls a fix's helper directly proves the helper; revert the call site, the value it sizes to, or the input
  that makes it matter, and see it go RED (w4770: #3925's and #3900's own tests stayed green with the call site reverted).
- **A CI test does not gate on the clock** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-ci-test-does-not-gate-on-the-clock-w857-2026-10-10)). A test the editmode job runs asserts no wall-clock ratio or time limit (move the timing to a `[Category("Performance")]` test, assert the structure), and a `[UnityTest]` waiting on real I/O counts seconds, not frames (w857: a 19 % flake and 422 s of a 14 minute job).
- **A flake rate counts only failures at an unchanged test** ([lesson](../lessons/settle-your-own-guesses.md#a-flake-rate-counts-only-failures-at-an-unchanged-test-w5454-2026-11-24)). Before fixing a test `test_history` ranks flaky, split its failures by source and diff each failing run's `runs.changes` with the next pass's: a test file in the diff, or a broken editor, is no flake; prove the verdict with 50+ repeats on master (w5454: 69 local failures, 0 in 356 CI runs).
- **A census diff names a cause only from lines aligned at one heartbeat** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-census-diff-names-a-cause-only-from-lines-aligned-at-one-heartbeat-w3436-2026-11-07)). Diff both peers' `CensusAtSample` for the same heartbeat; a host half with `sampleHeartbeat=unavailable` gives leads only (w3436: bats looked guilty in an hb-268-vs-hb-8 diff).
- **A pair run is filed only on a player build and a dry run that pass** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-is-filed-only-on-a-player-build-and-a-dry-run-that-pass-w2963-2026-11-04)). Build a player of the head (Burst AOT runs only there) and pass the scenario's host-only dry run with its value asserts before `request_pair` (w2963: w3003 spent a pair on BC1028).
- **A determinism pair is any two free machines; a cross-OS pair only when the change can differ by platform** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-determinism-pair-is-any-two-free-machines-a-cross-os-pair-only-when-the-change-can-differ-by-platform-w1692-2026-10-21)).
- **A single-machine MP scenario never runs on a Mac** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-single-machine-mp-scenario-never-runs-on-a-mac-w3697-2026-11-08)). `ffnightly.py` runs an `MP-*` scenario's host and client on one computer, and `player_slots.py` `require_mac_client_ok` refuses a Mac client: legs that each run one alone go on Windows or Linux (w3669's m5 leg: 3 runs `env` in 20 s).
- **A PR's scripted MP check runs on one computer, the requester's own when it can** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-prs-scripted-mp-check-runs-on-one-computer-the-requesters-own-when-it-can-w4596-2026-11-17)). `ffnightly.py`'s default lab runs host and client on one computer, the host held at 20 fps: on Windows or Linux run the PR's MP scenarios yourself after your build and `--dry`; from a Mac `request_pair` `legs: 1`; two computers only for cross-OS, Steam, timed, the network or join path, or a desync seen only across machines (w4596: pairs waited a median 17 min, hours on busy days, for two computers at once, then 4 to 15 min more for the other leg's build and relay).
- **A pair run after a master merge repeats only when the merge touches the PR's ops, and as one leg** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-pair-run-after-a-master-merge-repeats-only-when-the-merge-touches-the-prs-ops-and-as-one-leg-w4737-2026-11-19)). `python scripts/nightly/pair_rerun_check.py --passed <sha the run passed at>` answers yes or no from the PR's diff and the merged-in diff; on yes, run the one-leg command it prints (w4737: w4572 spent 79 min on a two-leg repeat).
  Two players on whatever machines are free, any OS; a Mac host against a Windows or Linux client only for float or
  math-library use in the simulation, Burst or IL2CPP codegen-sensitive code, platform APIs or file paths, the desync
  hash or its capture, or a desync reported only across OSes. The report says why the pair did or did not need it (lothsahn, w1692).
- **A timing test is tagged Performance and checks nothing else** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-timing-test-is-tagged-performance-and-checks-nothing-else-w1690-2026-10-21)). A game test that asserts on
  timing (ms, frame time, throughput, a speed ceiling or ratio) carries `[Category("Performance")]` and asserts nothing
  functional; a functional test never carries it, since every CI lane leaves the category out. Performance tests run in no
  CI: locally, against a baseline from the same machine. A mis-tagged or mixed test you meet, you fix (split a mixed one).
  Never loosen a timing threshold to pass CI (lothsahn, w1690).
- **Read why a CI job died before re-running it** ([lesson](../lessons/settle-your-own-guesses.md#read-why-a-ci-job-died-before-re-running-it-w906-2026-10-10)). A job
  cancelled at its timeout with no log at all (`BlobNotFound`) lost its runner; one with its log names the hung test
  (a watchdog prints it); "coverage file is empty" with every test green is a node child ended mid-exit. Name the
  cause before any re-run (w906: 27 coverage failures in 30 days and two lost jobs, each re-run blind).
- **Bulk GitHub reads take the cheap path and stay inside the shared budget** ([lesson](../lessons/settle-your-own-guesses.md#read-github-history-the-cheap-way-well-inside-the-shared-budget-w1175-2026-10-13)).
  Before bulk GitHub API reads (CI history, many runs or logs), use the cheap path (one day per page, GraphQL batches,
  check-run annotations instead of log downloads), cap the call count, and check the budget of the token you actually
  spend (w1173 and w1175 spent the account's ~5,000 calls an hour together on 2026-10-13 and stalled CI for everyone).
- **Every new system runs in a test** ([lesson](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-new-system-runs-in-a-test-before-the-first-in-game-run-w809-2026-10-09)). Before you report a change
  that adds an `ISystem` or `SystemBase` (presentation and animation systems too), name the test that schedules it in a
  world with a matching entity. A system nobody runs throws on its first frame in a real world (w809: an aliasing error
  in a job, found by a PlayMode fixture load, not by 9,381 green tests).
