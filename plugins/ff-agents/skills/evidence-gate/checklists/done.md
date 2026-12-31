# Done: before you report a request finished

For a worker about to end a report with `DONE: wNNN`, or to say a request is finished. Every line
holds, or the report says what is left instead of DONE.

1. **Merged.** Every PR of the request merged (verified and CI green, the game repo's `Test in editmode`, which on a PR runs only the touched tests;
   a master batch that names your PR afterwards reopens the work as an urgent revert request, w1180;
   [merge your own pull request](../lessons/merge-your-own-pr.md)), its `## Evidence` checked
   ([merges](merge.md)).
2. **The brief's Done, item by item.** Every check the brief's "Done" or "Done when" names ran and
   passed (a live SP or MP run, a built-player still, a paired audit); one that did not is "still
   open", whatever the PR's "Not verified" says. A failed run is explained with evidence (`git
   merge-base --is-ancestor <fix> <build>`, the fixture fixed and rerun), never waved off (w704:
   DONE on unit tests, reopened when the live run read 0 of 100).
   A timed A/B is a Done item only when the request's goal is a performance number (lothsahn, w4924: "Timed tests
   gate only perf-goal requests; others merge and time after"); for any other change, the after-merge timing is a
   follow-up you hand up (`hand_up_requests`, reverting the change if it regresses), and it does not hold DONE
   ([bench](bench.md)).
   A built-player run counts only from the player you launched: its pid from your `launch --detach`, its session
   file from `player_slots.py mine` ([w1856](../lessons/research-the-route-before-you-say-cant.md#drive-only-the-player-you-launched-w1856-2026-10-23):
   the newest session file was another worker's player).
3. **Steps after the merge.** Each step the brief asks for after the merge (a paired audit, a
   release's first-hour check, the patch notes posted) ran, and the report says how it went
   ([say DONE per request](../lessons/say-done-per-request.md)).
4. **Your temp files are cleaned up (w3686).** Before DONE, and before ending a long turn, you deleted the temp files, test
   data, build outputs and repeat-run artefacts you created, and left no GBs in tmp. Each one went with a plain
   `rm -rf "$TMPDIR/<name>"` with every path written out, so nobody was asked. `du -sh "$TMPDIR"` reads a few hundred MB at
   most, and the report gives that number ([delete the big things you made](../lessons/clean-up-after-yourself.md); Ben,
   2026-11-08: "Please address this problem with a harness update so you're cleaning up after yourself"). Make your files
   in `$TMPDIR` only, and never run `player_slots.py prune`. What the report links is published first (`publish_review`,
   `specs/<NNN>/proofs/`), and every clone you need is pushed before you delete it.
   No background script you stopped left children or commits behind: `ff-leftovers list` shows none of its processes,
   and `git log origin/<base>..HEAD` held only your commits at every push. A new version of a running script went to a
   new file name ([lesson](../lessons/clean-up-after-yourself.md#never-rewrite-a-running-script-after-stopping-one-look-for-what-it-left-w3826), w3826).
   No runtime of yours ran from `$TMPDIR` while listening (a node or python copy unpacked there): everything you started
   bound 127.0.0.1 or ran from a stable path such as PATH's node and the player slots, so no firewall prompt was raised
   ([lesson](../lessons/clean-up-after-yourself.md#a-listener-binds-127001-or-runs-from-a-stable-path-never-from-tmpdir-w1742), w1742).
   Every delete you did run was strictly inside the machine's worker install folder (`$FF_WORKER_ROOT`); what lies outside it you measured and
   reported with sizes, plus the list of what makes FF Factory write there, and did not delete, whatever the brief said. On Windows you
   read, measured and deleted nothing off the install folder's drive, C: above all, and the report says you did not look there
   ([lesson](../lessons/clean-up-after-yourself.md#windows-disk-work-stays-on-the-install-drive-never-c-w1755), w1755).
   Nothing you did wrote on C:; a step that needed something there called a helper the installer and updater install
   (`C:\ProgramData\ffsb-helpers`, directly or through its link or broker) and changed none of it
   ([lesson](../lessons/clean-up-after-yourself.md#c-helpers-the-installer-installs-them-workers-call-them-nobody-else-writes-them-w6598), w6598)
   ([the delete checklist](delete.md), [delete only inside the worker root](../lessons/clean-up-after-yourself.md#delete-only-inside-the-workers-install-folder-outside-it-measure-and-report-w896), w896).
   A clean-up request: every folder of another worker you deleted was a DELETE row of `ff-leftovers folders`, and the report lists the KEEP rows with
   their request ([the rule](../lessons/clean-up-after-yourself.md#a-clean-up-never-takes-the-folders-of-a-request-that-has-not-closed-w1379), w1379).
   **Unity batch builds** you started (`-batchmode`, a build or test run) have ended: `unity-slot status` shows none of
   yours, and a stuck one is cleared with `unity` `clear_batch`, not left running
   ([clean up after yourself](../lessons/clean-up-after-yourself.md), w791). **No runaway process**: nothing of yours is
   looping or writing a huge `.output` file ([clean up after yourself](../lessons/clean-up-after-yourself.md), w899).
   **Nothing you started still runs** (w1196, w1197): `ff-leftovers list` shows nothing of your session, or you ended
   what it listed (game players, Xvfb and its window manager, ffmpeg, background jobs, servers) and the report says
   what. **Run `ff-leftovers end` alone, in its own command** (w4871, 2026-11-20, beast: `ff-leftovers end; bash both.sh`
   as one background command ended the stills job it had just started, the session's own leftover). Every player you started had a quit timer (`-ffSoloQuitAfterSeconds`). A run you keep going while you
   are stopped has a `wake_me` check-in set for it, due when it ends: that check-in is what keeps it from the leftover
   sweep. Your own `blocked_on` holds it, and so does a dispatcher's block of your request when you are its one worker or
   it names you in `session_ids`; a held one still keeps your run until it is due (w3120: before that fix w2895's block on
   another leg's CI cancelled 738652d6's soak check-in, and the sweep killed the 24 h soak 12 h in). A dispatcher blocking
   a request with several workers names the workers the block is about in `session_ids`. Biscuit, 2026-10-13: two headless players of closed requests (w1072,
   w1025) ran 27 h and 34 h on about 6 cores at 100% fans, and nobody's report had said they were still up
   ([processes you started end before DONE](../lessons/clean-up-after-yourself.md#processes-you-started-end-before-done-w1196-w1197)).
5. **Labels and ids.** Each number and recommendation is labelled measured, sourced or guess, and
   every id has its plain words beside it ([say what an id is](../lessons/say-what-an-id-is.md)).
   **Quotes are copied, not recalled** (w1399): `python "$FF_SKILLS/evidence-gate/quote_check.py" <report or PR body> <the files it quotes>...` lists
   every quoted piece that is not word for word in its source (the brief, the person's words, the reports you cite). Copy
   the source's words or drop the quote marks. w1399's draft proof had Ben asking for "making the add stop button look
   nicer", which he never wrote (his words: "stand out just a little more"), and four critic quotes retyped from memory.
   **Review media inline via `publish_review`** (w1384, w100450): every preview image, screenshot, visual comparison,
   or clip the person must look at is published with `publish_review` (`/srv/fff/review/<topic>/<file>.png`), NEVER
   `publish_attachment` (`att_` downloadable links; reserve `publish_attachment` for non-visual downloads like logs,
   saves, CSVs, zips), and goes in as its own `![name](<absolute path>)` line. For visual comparisons (before/after, A
   vs B, quality/format/UI options), publish matching paired frames (same camera/view/crop) with clear filenames and
   labels so the orchestrator can embed them inline and attach them as scrollable `stills` (`{path, look_at, sides}`) in
   decision cards. Scan the report for `att_` image links, review paths (`/srv/fff/review/…`), folders, wildcards and
   `.mp4`/`.png`/`.jpg` names: one not inside `![..](<..>)` is a miss, and a folder is each of its files, newest first,
   never `.preview/`
   ([review media goes inline](../lessons/visual-fixes-are-verified-by-looking.md#review-media-goes-inline-never-as-a-bare-path-w1384)).
   Ben, 2026-10-15: "Stop giving me paths to videos and inline the videos like you should be doing and I've reminded you
   as such like 100 times". lothsahn, 2026-12-31 (`w100443`): "Please make sure that in the future for preview images
   (especially comparisons) they're built inline and with comparisons I can scroll between and not downloadable links".
6. **Open waits.** Every `wNNN: still open:` line that names a person (a reboot, a login, a decision, an
   approval) was declared with `waiting_on_person` before the turn ended, and no `wake_me` stands in
   for it ([a wait on a person is declared, not polled](../lessons/a-person-wait-is-declared-not-polled.md)).
   Not already answered: the request's notes and those of the other requests you hold have no answer from that person
   since you raised it, and one question for several requests is one declaration with no `request`
   ([never ask what they already answered](../lessons/a-person-wait-is-declared-not-polled.md#never-ask-a-person-what-they-already-answered-w1812), w1812).
   Not already decided: you read every note of theirs on the request and its related requests from the start, and none
   covers the question; a UI change whose content they decided, as plain text in an existing component, merges on green
   ([a decided UI change gets no look OK](../lessons/a-person-wait-is-declared-not-polled.md#a-decided-ui-change-gets-no-look-ok-w2084), w2084).
   Not already declined: each follow-up you hand up or propose was searched for in the request's and its predecessors'
   notes and logs and in `read_work`'s "Decided against earlier", and none says the person decided against it
   ([never file what a person decided against](../lessons/a-person-wait-is-declared-not-polled.md#never-file-or-propose-what-a-person-decided-against-w7316), w7316).
   Every other wait left open is a harness timer (`wake_me`, `blocked_on`, `set_timer`), never a background shell
   loop, `nohup`, `&` or Monitor left to finish it ([a wait is a harness timer](../lessons/a-person-wait-is-declared-not-polled.md#a-wait-on-a-machine-is-a-harness-timer-never-a-background-loop-w1106), w1106).
   No `still open:` line waits on the orchestrator or the dispatcher for your own work: a two-machine or pair check, a
   build, a test run or your CI you run yourself; a check that needs two or more computers at once is `request_pair`, whose
   legs start together while your sandbox is freed, never a sandbox held for a second machine's worker (w1945); files or results
   another request's worker makes for you are `blocked_on` with `reports` ([your own checks are yours](../lessons/a-person-wait-is-declared-not-polled.md#your-own-checks-are-yours-never-wait-on-the-orchestrator-for-them-w1841), w1841).
7. **A Deck-facing fix names its real-Deck status** (w770). A change a Steam Deck player meets (glyphs, Steam Input,
   launch resolution, Deck UI, touch) is reported "verified on a real Deck" (who, Steam client and SteamOS versions,
   what they saw) or "not verified on a real Deck: <what stays open>", never a bare done on a tour
   ([the Deck list](deck.md), [a simulated Deck is not a Deck](../lessons/verify-ui-with-full-content-like-a-player.md#a-simulated-deck-is-not-a-deck-w770)). When the
   request is a player's report from their own Deck, DONE waits for their check: end with `wNNN: still open: waiting on
   <name> to check on the Deck` and declare it with `waiting_on_person`.
7a. **An FFU change a player sees or does names where it was played beside FF1** (w7589). The report says "played on
   <machine>, FFU <build or commit>, new single-player game from the title screen, beside FF1 <build>" with the
   side-by-side stills and the critic's verdict, or "not played beside FF1: <what stays open>" and no DONE. A code read,
   a headless or agent-API run, or a watcher still with no ship is not that ([visual list](visual.md) 5p,
   [lesson](../lessons/visual-fixes-are-verified-by-looking.md#ffu-matches-ff1-only-when-a-worker-has-played-both-w7584-w7588-w7589)).
7b. **A controls, menu or interaction-flow change names one end-to-end leg per input** (w102, w103, w104). The
   person's whole flow was driven with each pad kind, the keyboard and the mouse, by scripted input through the app's
   real input path or a recorded run. Per leg: the input log lines showing each press reached what it moves (camera,
   tab, option, shot) and a still or clip per step; else "not driven with <input>: <what stays open>" and no DONE. A
   launch log, a still of the screen, unit tests or a pass that only opens menus is not that
   ([lesson](../lessons/verify-ui-with-full-content-like-a-player.md#a-controls-change-is-driven-end-to-end-with-every-input-the-user-has-w102-w103-w104-2026-12-15)).
8. **Tests tagged right** (w1690). A new or touched test that asserts on time carries `[Category("Performance")]` and
   asserts nothing functional; a functional test does not carry it. A mis-tagged or mixed test you met is fixed in this
   change or its own small PR, a mixed one split so its functional asserts keep running in CI
   ([a timing test is tagged Performance](../lessons/verify-simulation-at-a-slow-hosts-frame-rate.md#a-timing-test-is-tagged-performance-and-checks-nothing-else-w1690-2026-10-21)).
8. **Steps handed to a person.** Every "someone has to run X" or "Ben needs to ..." in the report, a question or a
   `still open:` line was checked against the tools: nothing you or the ops worker can do is left to a person.
   Closing, opening or restarting Unity (a person's editor on a main clone too: save its scenes or back up, close it,
   do the work, reopen it), git commands, copying files and installers are yours. Left to a person: approvals, design
   decisions, spending, publishing and admin acts that need their own words
   ([never hand a person a step a tool can do, first section](../lessons/a-person-wait-is-declared-not-polled.md), w855, w935).
   Every "can't", "not possible", "no agent can" or "you can ... yourself" names the route you researched (the sources),
   the try or the filed request (its wNNN), and, for what is left, the blocker's evidence (the error, a screenshot) and
   the one smallest step only the person can take (their own login, password or 2FA code, an approval)
   ([research the route before you say can't](../lessons/research-the-route-before-you-say-cant.md), w935, w1287).
   A UI critic's STANDING or minor finding, or one the test setup made, is not a follow-up: it is noted in the report,
   never handed up unless a person asked ([setup artifacts are not findings](../lessons/verify-ui-with-full-content-like-a-player.md#what-the-test-setup-made-is-not-a-ui-finding-and-a-standing-one-is-noted-not-handed-up-w4341-2026-11-15), w4341).
   Requests your work leaves to file (stages, follow-ups) are handed up with `hand_up_requests` before the DONE, never
   left as "I couldn't file them" in the report
   ([a worker hands up the requests it cannot file](../lessons/research-the-route-before-you-say-cant.md#a-worker-hands-up-the-requests-it-cannot-file-w2969-2026-11-03), w2969).
   **Capacity is never a question** (w2147): no question, card or `still open:` line asks a person to bring a computer
   online, wake or unpause one, say which computer may run the work, allow one, or run an installer; that work waits
   Queued (`timed_run`, `timed_place`, `request_pair`, or `queued for <computer>`) and starts by itself on the first that
   fits ([capacity is never a question](../lessons/a-person-wait-is-declared-not-polled.md#capacity-is-never-a-question-w2147-2026-10-25), w1958, w847).
8a. **Where a player-facing fix ships, and every build claim run** (w1770). A fix players see names the Steam branch
   and build that carry it, or the bump that will, in a `Ships in:` line, and whether the pre-1.0 line needs a
   cherry-pick in a `pre-1.0:` line (`cherry-pick needed (<wNNN or PR>)`, `#<PR>` for one you opened, or `not needed:
   <why>`): master is the 1.0 build on `development`, pre-1.0 the line default-branch players get until 1.0 ships.
   **Is this a hang, crash or desync fix, or did the request name 0.50? If neither, no pre-1.0 port** (`pre-1.0: not
   needed: not a hang, crash or desync, and the request did not name 0.50`); a hang, crash or desync fix whose port is
   high risk says so instead of porting ([port to pre-1.0 only hangs, crashes, desyncs or what was
   asked](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#port-to-pre-10-only-hangs-crashes-desyncs-or-what-the-request-names-w6507-2026-11-27), w6507).
   Every "is in", "has", "contains", "missing" or "not in" beside a build number, version or Steam branch in the report
   rests on a run of that build or its exact commit with the feature opened (what you ran, what you saw), or says guess
   and names the build to run; a grep, `git merge-base` or a past report is not a run. `python "$FF_SKILLS/evidence-gate/build_claim_check.py"
   <report> --done` checks both ([what is in a player's build is checked by running
   it](../lessons/whats-in-a-players-build-is-checked-by-running-it.md)). Ben, on #1760's tabs called done on master
   and then "in Build 111" from git: "so you're lying to me, or you didn't actually check".
8b. **FF1 game changes and bugfixes.** A functional FF1 change was reviewed by a person before work started, or stops a
    crash, hang, stall or desync; any other FF1 bug you found is a brief handed up, not a fix
    ([lesson](../lessons/a-fix-pr-names-its-reports.md#an-ff1-game-change-is-reviewed-by-a-person-before-work-starts-w100240-2026-12-28), w100240).
    **Every FF1 bugfix checks and fixes FFU too** (w9165): its report has an `FFU:` line with the FFU PR, why FFU is
    unaffected, or the handed-up port ([lesson](../lessons/a-fix-pr-names-its-reports.md#every-ff1-bugfix-checks-and-fixes-ffu-too-w9165-2026-12-14)).
9. **Every bug thread.** A request to sweep, triage or cover bug reports has one row per #bug-reports and dev_bug_reports
   thread created or active in its window, read from the full thread list (FF Factory's `bug threads: coverage` journal
   lines, or the channels themselves), never from titles someone picked; and every thread where an owner acknowledged
   the bug, in any words, has a request whose subject it is
   ([every bug thread has an owner](../lessons/a-fix-pr-names-its-reports.md#every-bug-thread-has-an-owner-w1783-2026-10-22), w1783).
10. **Cause named under the reporter's conditions.** A report that names a bug's cause lists the reported save, mods,
   settings, machine/GPU and exact symptom beside the repro's, says which were matched, and either removed each
   difference or showed the cause with and without it; otherwise it says "contributing factor", not "cause" ([lesson](../lessons/settle-your-own-guesses.md#name-a-cause-only-from-a-repro-under-the-reporters-conditions-w844-w2448-2026-10-28), w844, w2448).
10a. **Reached by players.** A bug called player-facing in content behind a tech, an asset flag or a feature toggle
   names the check that the content is on in the shipped tree, and a live load where its path ran; otherwise it says
   "latent" ([w4435](../lessons/whats-in-a-players-build-is-checked-by-running-it.md#a-tech-reward-reaches-players-only-if-its-tech-is-in-the-shipped-tree-w4435-2026-11-16):
   Probe Engine Speed's reload bug, measured in EditMode, sat in four `_disabled` techs).
11. **Learned.** The report has `Learned: <file or PR>` or `Learned: nothing new`. A correction or a
   reopen gets the check that would have caught it ([lessons belong in the harness
   repo](../lessons/lessons-belong-in-the-harness-repo.md)).
   A GitHub 403 or "Resource not accessible" you met on a person's or the portal's token, for a permission or repository
   not in ff-factory's `shared/githubRequirements.ts`, was added there and to docs/vault.md 13.2 in a merged PR, named in
   the report (Checks and repositories outside Final-Factory excepted; [lessons belong in the harness
   repo](../lessons/lessons-belong-in-the-harness-repo.md), "A GitHub refusal becomes a requirement", w904).
   A tool call that failed twice in one form during the work (a shell trap, a Unity call sent before the bridge was up,
   an `execute_code` type name) is in project-memory `agent-shell-traps-by-machine` or editor-ops, "A Unity call failed",
   or was added there ([a failed call changes its form before it runs
   again](../lessons/settle-your-own-guesses.md#a-failed-call-changes-its-form-before-it-runs-again-w4501-2026-11-17), w4501).
12. **Superseded work closed.** Before DONE: any PR or work request you found fully covered by other work is closed
   with a note naming what supersedes it (`gh pr close <n> --comment "Superseded by ..."`; a `SUPERSEDED: wNNN by <what>`
   line in the report), whoever opened it ([lesson](../lessons/say-done-per-request.md#close-what-other-work-superseded-naming-what-covers-it-w3248-2026-11-06), w3248: #3254 stayed
   open beside #3244 on master because "no PR of mine replaces it").
13. **Subagent claims re-checked.** Every claim the report or the change rests on that came from a subagent (a `file:line`,
    a "ruled out", a test result) you re-opened or re-ran yourself, and the report says which; a claim you did not check is
    labelled as the subagent's guess ([lesson](../lessons/settle-your-own-guesses.md#a-subagents-ruled-out-is-a-guess-until-you-re-open-it-w4344-w4599-2026-11-17),
    w4344, w4599).
