---
name: clean-up-after-yourself
description: "On Windows, disk work stays on the install drive, never C:, not even to measure (w1755); helpers on C: are installed and updated only by the installer and updater, and workers call them but never modify them (w6598). Workers delete the big things they made before DONE and before a long wait (w3686, Ben 2026-11-08: clones, cargo targets, builds, recordings, repeat output, runaway logs), each with a plain rm -rf '$TMPDIR/<name>' written out, which asks nobody; check du -sh '$TMPDIR'; FF Factory warns above 15 GB. Make everything in your own $TMPDIR; the daemon removes it a few minutes after no request waits for you any more (closed, or moved to another worker; a wait for CI or a person, a stop or a pause keeps it whole, since w1097) and your sandbox's build and capture output when it is released. Never player_slots prune, and never clear a folder mid-task to reuse it: each test leg writes to a new $TMPDIR/<leg>-<timestamp> (w1097). The one delete left to a worker (a huge build mid-task, disk short) is a plain rm -rf under $TMPDIR, which the session answers itself with no approval, and a save copy you put in the saves folder, named with your temp folder's name in front. Low disk on a machine is fixed by the harness or by filed clean-up work, never by asking a person. Every delete is strictly inside the machine's worker install folder (root.json's root, $FF_WORKER_ROOT); outside it a worker only measures and reports (w896). A clean-up deletes only the folders `ff-leftovers folders` marks DELETE (closed requests and orphans); the temp, build and review folders of a worker whose request is open, stalled or paused are kept whether or not its process runs (w1379), and a folder holding a git clone with uncommitted, unpushed or stashed work is kept whatever the ledger says: check its git state or the portal's clean-up log first (w1387). A -batchmode build you started is ended before DONE. A worker, machine, installer, CI-script or runner-tooling change is built for Windows, macOS and Linux together and its rollout ends on for every worker; an OS is left out only for a missing capability shown in the PR; a fix found on one machine goes into the shared code, installer or updater (w6996). GitHub is shared too: never call it in parallel (thread pools, asyncio, Promise.all, xargs -P, gh & in a loop); run history comes from ff-runs, the rest one gh call after another (w9813)."
date: 2026-10-10
---

# Delete the big things you made before DONE; the harness sweeps the rest (w3686, w913)

**Rule.** Put everything you make for a request in your own temp folder (`$TMPDIR`, also TMP and TEMP:
`<install>/tmp/ffa-<session>`). **Before DONE, and before you end a long turn or start a long wait, delete the temp
files, test data, build outputs and repeat-run artefacts you created; never leave GBs in tmp.** That means a scratch clone
or Library copy you are done with, a cargo target you will not build in again, a player build, recordings, tour and repeat
output, and a runaway log. Delete each with a plain `rm -rf "$TMPDIR/<name>"` with every path written out. That asks
nobody (see "How to delete" below); a `$VAR`, glob or brace list in the path still asks a person, so never send one.
Check it with `du -sh "$TMPDIR"`, and find what is biggest with `du -sm "$TMPDIR"/* | sort -rn | head`. FF Factory warns
you, and the request log, when your folder passes 15 GB. Small files (notes, logs under a few MB, scripts) may stay.
Publish the proofs your report links (`publish_review`, `specs/<NNN>/proofs/`) before you delete them. Never
`player_slots.py prune` (the slots are shared), and never delete anything outside your own folder.

**Why the rule turned (w3686, 2026-11-08).** Ben: "Please address this problem with a harness update so you're cleaning
up after yourself". This was after FFU work had left about 166 GB in V:\ffw\tmp on LothDesktop and driven BEAST's F:
critically low (lothsahn's warning). The sweep below only runs after a request closes, while a worker's folder fills
during the request.

Measured on V:\ffw\tmp, 2026-11-08 16:44 UTC, 102.6 GB, each hard-linked file counted once (`tmpshare.py`, w3686):

| What | Size | Share |
|---|---|---|
| scratch game clones: the clone | 32.0 GB | 31% |
| scratch game clones: their Library | 25.7 GB | 25% |
| cargo targets | 19.3 GB | 19% |
| other scratch | 9.8 GB | 9.5% |
| player builds | 6.1 GB | 6% |
| one runaway background shell output (a python REPL looping on an error) | 5.4 GB | 5% |
| ffu clones | 4.2 GB | 4% |
| ffu test data | ~0 | 0% |

Two of 89 worker folders were above 15 GB (36.5 GB and 19.4 GB, both scratch clones); the next was 7.3 GB, a cargo target.
That spread is where the 15 GB warning comes from.

The section below is the earlier rule (w913): what the daemon sweeps, and how to delete without a prompt. Both still hold.
Its "leave it there, no clean-up step before DONE" is replaced by the rule above.

# What the harness sweeps (w913)

**Not mid-task either: a test leg gets a new folder, never a cleared one** (w1097, 2026-10-12). w1079's worker ran its tour
twice per screen size into `$TMPDIR/f1920` and `$TMPDIR/f1280` and, to rerun them, sent `rm -rf $TMPDIR/f1920
$TMPDIR/f1280` inside its long test command; Claude Code's dangerous-rm check stopped it for a person (its PR #1536: "the
evidence was re-run until both legs agreed"). lothsahn: "For w1097 why are workers deleting stuff in temp? Can't we have
the cleanup process when a worker is done do this for them so the worker doesn't have to worry about it?" It does: write
each leg to `$TMPDIR/<leg>-<timestamp>` (`OUT="$TMPDIR/f1920-$(date +%H%M%S)"`) and point the report at the newest; the old
ones go with the folder. Measured that day: the portal's clean-up log on lothdesktop lists whole finished sessions'
folders removed (`ffa-dd8193f8` 5.3 GB, `ffa-476c7481` 3.8 GB). It also showed the sweep was wrong about pauses: it
emptied the folders of b3327616 (w1097) and dcf976fc (w1086, its "before" clips and a player build in progress) while they
were only stopped for LothDesktop's V: grow. FF Factory now keeps a stopped worker's folder while a request still waits
for it (FF Factory PR #350, `server/resumable.ts`); on a machine whose daemon predates that, a long wait can still lose
scratch, so publish proofs as soon as you have them.

What removes it, and when (FF Factory `docs/self-recovery.md`, "Workers do not clean up"):

- your temp folder, a few minutes after no request waits for you any more (your requests closed, or moved to another
  worker; a wait for CI or a person, a stop or a pause keeps it whole, w1097): everything but git clones; the clones six hours
  after that, unless one holds work nothing else has (that one is kept and listed);
- your sandbox's cached builds beyond the newest, benchmark builds and capture output, when the sandbox is released;
- old nightly output, per-commit builds, stale scratch and runaway task output in the daily pass; player slots nobody holds
  and pushed agent worktrees when the disk is low.

Because the sweep waits for a process that names your folder, a build you leave running in it is not pulled from under it;
and because a clone with unpushed work is kept, push before you leave.

**How to delete.** Whether you are done with it or the disk is short in the middle of your task (a huge player build), free it with a plain
`rm -rf "$TMPDIR/<name>"` (PowerShell: `Remove-Item -Recurse -Force $env:TEMP\<name>`) with every path written out under
`$TMPDIR`. The session answers that itself, with no approval (`server/tempDelete.ts`); anything else asks a person, so do
not send it: the folder itself, `/tmp` (Git Bash's `/tmp` is not your folder), `..`, `~`, a variable that is not `$TMPDIR`, a
pipe, a redirect into a file, `$(...)`, a path outside the folder. A save copy you put in the game's saves folder (outside
the install folder, so no sweep takes it) is named with your temp folder's name in front, `ffa-<session>-<name>.zip`, and
`rm -f` on exactly that file is approval-free too; a save with another name is a person's. Never ask a person to approve a
clean-up: if a delete would ask, you do not need it.

When a machine is short of disk, FF Factory's own leftovers are not anyone's personal files and removing them needs nobody's
go: the daemon does it, or the orchestrators file clean-up work (`machine_cleanup`). That is for a clean-up request; an
ordinary worker leaves them. A person decides only about their own files (documents, downloads, their own projects and saves,
a worktree with unpushed work): list those with sizes, do not ask about the rest.

**Why.** 2026-10-10 (w913, lothsahn): "Random clean up commands take a lot of approvals. Is there some way we can build what
those cleanup commands are doing into the harness (like we have for trimming the Burst Cache) so that they run every time a
worker is done, and stop asking the workers to do cleanup and need approvals?" Claude Code asks about `rm -rf`, a wildcard or
a path outside the working folder, so `rm -rf $TMPDIR/ff-factory $TMPDIR/ffbox $TMPDIR/*.log` (w901) and `rm -rf $TMPDIR/ff
$TMPDIR/*.txt` (w907, approved twice by Ben) waited for a person. Measured on beast over 8 days: 1351 delete statements, 388 on
`$TMPDIR` or `/tmp` (100 sessions), 61 save copies, 57 `player_slots.py prune`, and 21 GB of `ffa-*` folders on disk anyway.
This reverses the instruction Ben's 2026-10-07 correction (w596/w626: "PLEASE FOR THE LOVE OF GOD CLEAN UP AFTER YOURSELF")
produced; the aim was a disk that stays free without him asking, which the daemon now delivers without the prompts.

**How to apply.**

- Builds, recordings, tour output and test saves go under `$TMPDIR`, not the worktree, `/tmp` or a shared scratch folder
  (the sweep and the guard know your folder; a build left in a sandbox's `Builds/` is taken at release only when it is a
  cached build beyond the newest or a bench or capture folder).
- Before you end: everything the report links is published, every clone you need is pushed, and then the big things you made are deleted (`du -sh "$TMPDIR"` reads a few hundred MB at most; w3686).
- Never delete another agent's work in progress or a protected path (the main clone, the daemon's folder): the harness blocks
  those anyway.
- Orchestrators and the dispatcher: low disk on a machine (a `[machine <id>] Clean-up cannot free enough disk space` notice,
  DISK in `list_machines`, a worker saying so) gets `machine_cleanup` and then clean-up work filed for that machine. Never a
  question to its owner.

## Delete only inside the worker's install folder; outside it, measure and report (w896)

On Windows, outside the install folder's drive you do not even measure: [the install drive only](#windows-disk-work-stays-on-the-install-drive-never-c-w1755) (w1755).

**Rule.** Before any delete, name the folder it is in and the machine's worker install folder (the `root` of its
`root.json`; `$FF_WORKER_ROOT` is set in your environment; your sandbox, your `$TMP`, the player slots and the nightly
lab are inside it). Inside: delete what you made or what FF Factory left, as the [clean up after yourself](#clean-up-after-yourself-low-disk-is-never-a-persons-question)
lesson says. Outside: **do not delete**. On macOS and Linux, measure (`du -sh`), report the sizes, and list every
setting, script or tool that makes FF Factory write there, so the write can be moved inside the folder (a request of its
own for the machine's owner). On Windows, never look at C: or another drive at all, not even to measure
([the install drive only](#windows-disk-work-stays-on-the-install-drive-never-c-w1755), w1755). The one exception is a save copy you put in the game's saves
folder (`LocalLow\Never Games\finalfactory\saves\<your-copy>`), which you remove yourself.

This holds when the brief says otherwise. A clean-up brief that tells you to clear C:, AppData, the system temp, the Unity
Hub installer, dotnet or package caches, `LocalLow` test output or `~/.claude` transcripts is wrong: on macOS and Linux do
the measuring, on Windows not even that (w1755), say in the report that you did not delete there and why, and carry on
with what is inside the folder. Do not ask a
person to approve the delete either; the answer is already "no, only inside the folder".

**Why.** 2026-10-10 (w896): w876, LothDesktop's low-disk clean-up, deleted on C: outside `D:\work\ffw` (dotnet workload
temp, the Unity Hub installer, Temp entries past three days, `LocalLow\Never Games\finalfactory` test output,
`~/.claude` transcripts past seven days; worker 37a50761's transcript). The dispatcher's own brief told it to, copying the
w626 rule ("remove FF Factory's own leftovers, never ask a person"), which had no boundary; w892 was then filed to clear
outside the folder too. Lothsahn: "Why are you clearing C: on LothDesktop?  How much space are the unity caches using?  In
general we should only be clearing D:", then "Sorry, in general we should only be clearing data in the install folder for
the worker".

**How to apply.**

- The [delete checklist](../checklists/delete.md) is the line that would have caught it: where is the root, is every
  path of this delete strictly inside it.
- Brief writers (the dispatcher, the orchestrators): never put a path outside the root in a delete; for what lies outside,
  ask for sizes and a list of what makes FF Factory write there. A "biggest remaining" list in a notice is for
  measuring, not an inventory to clear.
- FF Factory enforces the same rule where it can (w896): the daemon's own pass on a machine with a root removes only
  what is inside it and lists the rest (`fenceToRoot`, docs/self-recovery.md "Where clean-up may delete"), and the
  sandbox guard refuses an `rm`, `Remove-Item`, `del`, `rd`, `find -delete` or `xargs rm` outside the root
  (`server/rootFence.ts`). A refusal quotes the rule; it is not a prompt to find another way (a script, `shutil.rmtree`
  and a variable it cannot expand are the guard's known holes, and the rule binds you there too).
- A machine without a root install (the portal's own host, an old install) has no folder to name: say so and measure
  only, and an owner can name the folder for it.

## Windows: disk work stays on the install drive, never C: (w1755)

**Rule.** On a Windows machine, every piece of disk work (a clean-up, a low-disk check, a leftover scan, a disk
measurement, "where did the space go") reads, measures and deletes only on the drive of the worker install folder:
the drive of `$FF_WORKER_ROOT` (the `root` of the machine's `root.json`), `V:` on LothDesktop (`V:\ffw`), `F:` on BEAST
(`F:\ffw`). Never C:, not even to measure: no `du`, `dir /s`, `Get-ChildItem -Recurse`, `find`, `tree`, `robocopy /L` or
`ff-leftovers check` of the home folder, `AppData`, `~/.claude`, the system temp, Unity Hub or package caches. Read the
drive from the root, never assume a letter. If the install folder itself is on C:, look only inside it and say so in your
report.

**The ops worker reads C: always, and never writes there** (lothsahn, 2026-11-29, w7015: "allow ops workers to always read. The C drive ... This is just for reads"). This rule binds sandbox workers; the portal's ops worker,
over ssh, may read C: on every machine (listings, logs, config files, scheduled tasks) and never writes, modifies or
deletes there. A C: read your work needs goes in your report or `hand_up_requests`: your orchestrator hands it to the ops
worker. Never read it yourself.

**The one exception on C: is the game's data folders under AppData, read-only** (lothsahn, 2026-10-22: "Let's let it scan
the never games folder, but not the rest of C.  And it shouldn't modify it.", then "By never games I mean in appdata"):
`AppData\LocalLow\Never Games`, and a `Never Games` folder in `AppData\Local` or `AppData\Roaming`, of any profile. You may
read and measure them (`du`, `Get-ChildItem -Recurse`, `ff-leftovers check`, which says KEEP), and you never modify them:
no delete, move, rename, copy into them or write there. Copying a file out to read it is fine. Every other folder on C:,
the rest of `AppData` and a `Never Games` folder outside AppData included, stays off limits for reading too.

A brief, a notice or an orchestrator's question that asks you to measure C: ("where did AppData's space go") is wrong:
measure inside the install folder, report what you freed and what is still short there, and say that you did not look
at C: and why. Do not ask a person to look there either. macOS and Linux keep the w896 rule: outside the install folder
you measure and report.

**Running a helper on C: is not disk work** (lothsahn, 2026-11-27, w6598: "The point of the C: prohibition is to stop
data exfiltration and modification to the system drive.  It shouldn't prevent workers from running necessary helper
scripts"). Privileged helper scripts on C: (`C:\ProgramData\ffsb-helpers`) are installed and updated only by FF
Factory's installer and updater; a worker calls them, directly or through a link or broker the installer provides,
and never modifies them. Workers still write only inside ffw and never read data off C: ([section](#c-helpers-the-installer-installs-them-workers-call-them-nobody-else-writes-them-w6598)).

A save copy you put in the game's saves folder (under `LocalLow\Never Games` on C:) for a test is a test step, not disk
work: it is the one file you put there and remove again (`read_rules saves`); a test's settings go through the game repo's
`scripts/game_data.py`.

**Why.** 2026-10-22 (w1754): LothDesktop's clean-up worker ran `du` over `C:\Users\…\AppData` and `~\.claude` after the
orchestrator asked where AppData's space went. It deleted nothing on C:, but the w896 rule told it to "measure and report"
outside the install folder, the daemon's low-disk notice named the home folder and AppData as the biggest consumers, and
the w1561 lesson here sized "the whole home folder" with robocopy. Lothsahn: "Your worker on LothDesktop is still scanning
c:  it should not.  You need to only look at v:.  Stop messing with my c:", then "Fix the instructions for Windows boxes
to only look at v:".

**How to apply.**

- The [delete checklist](../checklists/delete.md) item 1a is the line that would have caught it: on Windows, is every path
  you are about to measure or delete on the install drive?
- Brief writers (the dispatcher, the orchestrators): a clean-up brief for a Windows machine never asks for a size, a scan
  or a question about C:.
- FF Factory enforces it where it can (ff-factory w1755, `docs/self-recovery.md` "Windows: the install drive only"): the
  sandbox guard refuses those scans of a path off the install drive (`checkOffDriveScan`, `server/rootFence.ts`), the
  delete fence's refusal says the drive rule and refuses a delete, move, copy into or write in Never Games,
  `ff-leftovers check` keeps such a path without looking at it, and the daemon's clean-up neither reads, measures nor
  lists anything off the install drive, Never Games included (`rulesOnInstallDrive`). A refusal quotes the rule; it
  is not a prompt to find another way (a script, python's `os.walk` and a variable it cannot expand are the guard's known
  holes, and the rule binds you there too).


## C: helpers: the installer installs them, workers call them, nobody else writes them (w6598)

**Rule.** On Windows the worker fence and the [install-drive rule](#windows-disk-work-stays-on-the-install-drive-never-c-w1755)
still hold whole: a worker writes only inside the worker install folder (`ffw`, `$FF_WORKER_ROOT`), and never reads
data off C: (the one read-only exception stays the game's AppData `Never Games` folders). What the rule is for is
two things: no data leaves the system drive, and nothing on it changes. It is not a ban on running programs that live
there.

- **Helpers on C: are the installer's.** A privileged helper script on C: (for example `C:\ProgramData\ffsb-helpers`)
  is installed and updated only by FF Factory's installer and updater, never by a worker, an orchestrator or a
  person's hand-copy.
- **Workers call them.** A worker may run such a helper, directly or through a link or broker the installer provides
  (a launcher inside ffw, a scheduled task, a service). Calling it is not "touching C:"; do it when the work needs it.
- **Workers never modify them.** No edit, copy over, rename, delete, new file beside them or ACL change, not even to
  fix a bug in one. A helper that is wrong or missing is fixed in FF Factory's installer and updater (ff-factory), by
  pull request, and reaches the machine on its next update.

**A fix that needs something on C:** is a helper the installer and updater install, which workers call but never
write. It is never a worker writing C: by hand, and never a reason to say it can't be done: write the helper and its
install step in ff-factory (or hand that up as a follow-up with `hand_up_requests`), then call it once it is deployed
(`blocked_on` with deploys for that machine). See [research the route before you say "can't"](research-the-route-before-you-say-cant.md).

**Why.** 2026-11-27, w6598: lothsahn, clarifying the C: rule: "The point of the C: prohibition is to stop data
exfiltration and modification to the system drive.  It shouldn't prevent workers from running necessary helper
scripts, etc.  We should provide them either access to run those scripts or links to them that they can run somehow.
The helper scripts should be installed by the installer and updater--the workers should be able to call, but not
modify them". The earlier rules (w896, w1755) said only what a worker may not do on C:, which read as "nothing on C:
may be run either" and left fixes that need a system-level step stuck.

**How to apply.**
- Before calling something on C:, check it is one of the installer's helpers (it is under the folder the installer
  writes, such as `C:\ProgramData\ffsb-helpers`, or the link or broker in ffw points at it). Anything else on C:
  stays off limits for reading, as before.
- Its output goes inside ffw (your `$TMPDIR` or sandbox), never a new file on C:.
- A helper that refuses, is missing or is stale on a machine: report it with the exact error and hand the fix to
  ff-factory's installer or updater; do not patch the machine's copy.
- A brief that asks you to write on C: by hand is wrong in the same way as one that asks you to measure C:: say so,
  and route it through the installer.

## One change for every worker and every OS; a one-machine fix goes into the shared code (w6996)

**Rule.** A change to workers, machines, the installer, CI scripts or runner tooling is built for Windows, macOS and
Linux together, in the same pull request or the same planned series.

- **An OS is left out only when it truly lacks the capability.** The PR says which capability is missing and shows the
  evidence: the OS's own docs, a probe's output or the exact error. "I only had a Linux box", "Linux was where it
  broke" and "the other OSes can follow later" are not missing capabilities. Where the mechanism differs (Seatbelt on
  macOS, Landlock on Linux, a job object or ACL on Windows), the rule still holds: build each OS's mechanism, or show that
  the OS has none.
- **A staged rollout for safety is fine** (warn first, one machine first, a canary). The plan in the PR names the
  last stage, and that stage has the change on for every worker on every OS. No OS stays off and no machine-specific
  switch stays on at the end. A per-machine setting used for the rollout is removed, or set the same everywhere, by
  the plan's last step.
- **Machines differ only in their config files** (sizing: sandbox, agent and editor counts, disk and memory sizes; FF
  Factory's `machine.json`, docs/machine-config.md). Behaviour, paths, gates and tools are the same code on every
  worker.
- **A fix found on one machine is built into the shared code, the installer or the updater**, so every worker gets it
  on its next update, and a new machine gets it at install. It is never left as a hand fix (a command typed over ssh, a
  file edited in place, a registry key set by hand) or as a setting on that one machine. If the hand fix was needed to
  get the machine working now, the same PR or a handed-up follow-up builds it in, and the report names which.

**Why.** lothsahn, 2026-11-29 (w6996): "Stop building architecture specific fixes unless you're blocked on capability
somehow. Make sure every worker change applies to all architectures and except for a slow rollout for safety, should
eventually be on for all workers. We need to have our workers look as similar as possible." And: "Make sure this is in
your rules for how the workers and portal is updated. If we run into a problem on one worker and solve it, it should be
solved for all workers."

The misses it names:

- **ffu #1207 (w6146, a memory gate for release builds and the check's heavy test steps) and ffu #1224 (w6227, test
  binaries start only when their peak RSS fits in free memory)** were built for Linux only, after the OOM killer took
  jobs on biscuit (2026-11-26). #1207 added `build_gate_linux.py` as a second gate "following the Windows gate"
  instead of one gate for every OS, and macOS got none; #1224's admission by free memory runs "on Linux" only. Free
  memory and a process's peak RSS can be read on macOS and Windows too (`vm_stat`/`sysctl`, `GlobalMemoryStatusEx`,
  job objects), so no capability was missing.
- **w5616's per-slot Claude Code home (ff-factory #1653)** was built as a macOS and Linux setting whose
  `machine_update` refuses a Windows PC. A per-slot Claude Code home is a folder and an environment variable, which
  Windows has; only the fence around it differs by OS. Each worker type ended up with a different home layout.

Each passed review because the reviewer checked that the change worked where it ran, not where it did not.

**How to apply.**

- Before you design: list the three OSes and how each does the thing. If one cannot, find the evidence now, not after
  the PR.
- In the PR description, a `## Platforms` section: one line per OS (Windows, macOS, Linux), each `built and tested`,
  `built, tested by CI only` or `left out: <missing capability>, <evidence>`; then the rollout's stages, ending
  `last stage: on for every worker`. A setting or flag that names one machine or one OS says when it goes.
- Test on each OS: CI's Windows, macOS and Linux jobs, or a machine of each kind. A test skipped on an OS is a gap the
  PR names, not a pass.
- A one-machine fix (you fixed biscuit by hand, a setting on LothDesktop): the PR that builds it into the shared code,
  installer or updater is part of the work. If you cannot build it now, hand it up as a follow-up with
  `hand_up_requests` and keep your request open on it; never close with "fixed on <machine>".
- Reviewing someone else's worker or CI change: ask the checklist question in [merge.md](../checklists/merge.md)
  ("Does this run on Windows, macOS and Linux? ...") before you pass it.

## Standard upgrades go through the installer and updater only; the ops worker's hand work only fixes problems (w7777)

**Rule.** Any switch, protection, tool or layout change meant for every worker machine is built into each OS's
installer and updater, with the per-machine values read from the machine's config (`machine.json`, the values the
installer writes from it). A plain install, or a plain update, brings the machine to the standard. The ops worker, or a
person by hand, only fixes a machine that broke: neither carries a standard upgrade or a feature's rollout step by
hand. Running the installer or update is the standard path, whoever runs it.
This extends [the w6996 rule above](#one-change-for-every-worker-and-every-os-a-one-machine-fix-goes-into-the-shared-code-w6996):
there a hand fix found on one machine is built in afterwards; here the standard change never starts as a hand step.

**Why.** lothsahn, 2026-12-02 (w7777), on bringing LothLaptop up to the other machines' protections (w7745): "When you
bring LothLaptop up to the other machine protections make sure it's done via the installer.  We need the installer to
handle all of this so that we can just install and every machine updates.  No manual or ops worker changes for standard
upgrade paths.  The ops worker should only be used to resolve problems". A rollout that needs an `ops_worker send` job
(edit daemon.json, add a firewall rule, place a tool) on each machine leaves a new machine, or the next reinstall,
without it, and makes machines differ by who touched them last.

**How to apply.**

- Before you plan a rollout, ask: "Does this rollout need an ops-worker or hand step on any machine? If yes, move it
  into the installer or updater." Build that step into `install.ps1`, `install.sh`/`join.sh` and the update, for every
  OS, then roll out by update (the rollout after a deploy, or `ops_worker machine_update`).
- Running the installer or the update on a machine is the standard path, by whoever runs it (w855: the ops worker
  runs it, never a person). A `send` job that makes the change by hand is not.
- A machine that drifted or lags the others (LothLaptop missing a protection; list_machines' baseline drift) is
  brought up by its installer or update. If that does not get it there, the gap is in the installer: fix the
  installer, not the machine. "It drifted" is no licence for a hand step.
- The ops worker's hand work is for a broken machine the update cannot fix now. If a hand fix was needed to get it
  working, the installer or updater change that prevents it is the w6996 follow-up above.
- In FF Factory: docs/worker-install.md ("One build for every worker and every OS"), docs/ops-worker.md and the ops
  worker's brief carry the same rule (ff-factory #1877).

## Measure Windows folders with robocopy /L, not Git Bash du (w1561)

**Rule.** Only on the install drive (w1755: never a folder on C:, [the install drive only](#windows-disk-work-stays-on-the-install-drive-never-c-w1755)).
On Windows, size a folder with `robocopy <dir> <a path that does not exist> /L /S /E /BYTES /NFL /NDL /NJH /NC
/NP /R:0 /W:0 /XJ /MT:16` and read its `Bytes :` line, one call per child folder. `/L` only lists and copies nothing, and
`/XJ` skips junctions so nothing is counted twice. Never run Git Bash `du` on a large tree. When free space looks
unchanged after a delete, re-read it exactly with `Get-PSDrive` of the install drive (`Get-PSDrive V` on LothDesktop).

**Why.** 2026-10-19, lothdesktop (w1561, disk clean-up): Git Bash `du -m --max-depth=1` took 19 minutes on
`AppData\Local` (69 GB) and was still in `AppData\LocalLow` when it was stopped. The robocopy script measured `.cache`
and `AppData\Local\Unity` in 0.6 s and the whole home folder (180 GB, 17 roots) in a few minutes. Git Bash `df -h`
still showed 78G free on V: after a 10 GB delete, while `Get-PSDrive` showed 81.40 GB.

**How to apply.** Write the loop as a `.ps1` in `$TMPDIR` that takes a list of roots on the install drive (the install
folder's children) and prints the biggest children in GB, then run it once for every root you need. The home folder and
`AppData` measured in w1561 are on C:, which w1755 put off limits: the guard refuses `robocopy /L` there now.

## A scratch clone links its LFS files, and `du` is not what it costs (w3177, w3180)

**Rule.** Build a player of the game repo at another commit (an old commit, an A/B arm, a bisect leg) in your own
sandbox, one commit at a time: check the commit out (`switch_branch` with create_from, or `git checkout --detach <sha>`
with the editor stopped), run `scripts/nightly/build_player.sh` on the sandbox (it writes the player to the shared player cache (`<worker root>/player-cache/<sha>-<os>`, outside the tree), so leave it there, since the next leg on that computer reuses it (w4614)), then check out the next commit. Never a clone of the game repo in a temp folder (w3703, lothsahn: "The worker put a whole clone of the repo in
the temp directory. It should not be doing this."): `scratch_clone.sh` is retired, `build_player.sh` refuses a project
in a temp folder (exit 68), and FF Factory's guard refuses a full `git clone` of the game repo. w3683's clone reached
43 GB on LothDesktop's V: and w3682's `--library` clone 48 GB on BEAST's F:, after this lesson had sent them to
scratch_clone.sh. Do not make a `git worktree` of the main clone either. To say what clones cost, compare `df` before
and after deleting them, or add up only the files with one link (`find <dir> -type f -links 1`). Never add up `du` or
robocopy's `Bytes :` over trees that hold hardlinks: both count every link again.

**Why.** 2026-11-06, BEAST (w3177): ten scratch clones were under F:\ffw\tmp. `du` read about 18 GB each, and the brief
said each clone had "its own copy of the LFS store, ~14 GB". Both were wrong (measured):
- `git clone --shared` from a checkout makes git-lfs hardlink the source's `.git/lfs` objects. Each clone's 8 GB
  `.git/lfs` had 9 links per object and 0 MB with a single link.
- The cost was the checked-out LFS files in `Assets/`: about 6 GB of real copies, with no links. On Windows `cp -c` is a
  plain full copy, because GNU cp's `-c` is not clonefile. It is free only on macOS APFS.
- The other files added about 3.4 GB per clone. Deleting four clones freed 51 GB (df).
- A `git worktree` of the main clone wrote its LFS downloads and metadata into the protected main clone, so the
  harness could not remove it.

scratch_clone.sh (w3180, retired by w3703) did four things:
1. checks out with `GIT_LFS_SKIP_SMUDGE=1`;
2. hardlinks every LFS file that matches the sandbox's (`cp -c` on macOS);
3. marks the linked files `--assume-unchanged`, so `git status` never runs the LFS clean filter over them;
4. downloads only the LFS files that differ.

Measured on BEAST at 7eb465e2: 5166 files linked, 14 downloaded, 2 MB of LFS data with one link, 0 MB with one link in
`.git/lfs`, 1829 MB of real disk for the whole tree (df), and a clean tree.

**How to apply.** Linking the LFS files kept a clone near 2 GB, but its `--library` copy was a full copy on Windows
(about 32 GB from a sandbox), and on a loaded machine the link loop took hours; those clones filled V: and F:. The
sandbox already holds the Library and the LFS files, so build there.

## A deduped file looks freshly written in every clone: hunt a writer with single-link files (w3389)

**Rule.** To find what is filling a disk, add up only the recent files that have one link
(`find <dirs> -xdev -type f -links 1 -mmin -<n> -printf '%s %p\n'`), or dedupe by inode (`-printf '%i %s %p\n'` and count
each inode once). Size the folders with one `du` call over all of them (`du -s tmp/*/`), never one call per folder: `du`
counts a hardlinked file once per call, so separate calls count it in every folder. Report what `df` gained, not what a
listed size promised. Since ff-factory w5168 `ff-leftovers folders`, `remove` and `remove-slot` count a hardlinked file only
when every link goes (a player slot reads `0 MB, +1.3 GB hard-linked to files kept elsewhere, not freed`): in w5165 the 12
LothDesktop slots read 15.7 GB as DELETE and freed almost nothing.

**Why.** 2026-11-07, BEAST (w3389, F: at 11 GB free). FF Factory's daemon hardlinks identical files across worker clones.
One Assets/Audio wav in ffa-932935f8/clone-before, ffa-4c0fdc7a/clone-3307 and ffa-7f09f9cd/clone-3340 was one inode
with 5 links. Linked files share one mtime, so when one copy is touched every clone looks freshly written. `find -mmin
-15` showed about 9.2 GB "new" in each of five clones that wrote nothing (measured). The real writer was a cargo target:
ffa-c2dfe71a/ffu/target/debug wrote 17.7 GB in those 15 minutes. `ff-leftovers folders` listed the orphan ffa-932935f8 at
38.4 GB. Most of that was links, and deleting it freed far less (df).

**How to apply.** Run every write hunt with `-links 1` or an inode dedupe before naming a writer. When a folder size looks
too big, check one large file's link count (`stat -c '%h %i' <file>`) before you trust it.

## A clean-up never takes the folders of a request that has not closed (w1379)

**Rule.** Before you delete a folder that is not yours (another worker's `tmp/ffa-<session>`, a `scratch/` or review folder named for a
request, a sandbox's `Builds/` or `.nightly-builds/` output), run `ff-leftovers folders` (the whole list) or `ff-leftovers check <path>...` (the
paths you mean to delete; exit 1 means keep) and delete **only what it marks DELETE**. It judges the ledger's facts, which you cannot read
yourself: a folder is deletable only when its request is closed (done, merged, rejected, cancelled) or it belongs to no worker at all (an
orphan). The temp, build and review folders of a worker whose request is **open, stalled or paused** are KEEP rows **whether or not the worker's process runs**:
a usage limit, a wait for CI, a wait for a person's OK or a hold stops the process and not the request. A KEEP row you report with its reason
("skipped: w1332 stalled, a735f37c resumes"); you do not weigh it against the space you need. When the command answers "no ledger facts", "not
connected", "predates w1379" or is not found (an older daemon), **delete no worker's folder at all**, say so in the report, and let your orchestrator get
the daemon updated; the space you can still free is your own sandbox and what is clearly FF Factory's own and inside the install folder.

**Never take a list of live or "will resume" workers from a brief and delete the rest.** A brief's list is a guess of the dispatcher at
the minute it wrote it; the ledger moves (a request stalls on a usage limit, a person asks for a change, a hold ends). Brief writers (the
dispatcher, the orchestrators): a clean-up brief says "run `ff-leftovers folders` and delete only its DELETE rows, each with `ff-leftovers remove <path>`" (w4394; a raw `rm -rf` of a worker's folder is denied), never "these workers are live".

**Why.** 2026-10-15 (w1379): w1374, LothDesktop's low-disk clean-up (worker d314b54b, V:\ffw), deleted the temp folder of stopped worker
a735f37c, which is on w1332 (the comet catch-tail VFX). The ledger had stalled w1332 at 13:15 on a usage limit (revived at 13:59) and it was then
waiting for Ben's OK of the look; it lost its player builds and preview clips and rebuilt them (the look itself was committed). The brief
listed five live workers and "39b00201 and d4c4ff2c are stopped but will resume", and a735f37c was on neither list. The daemon's own sweeps
keep such a session (FF Factory `server/resumable.ts`, w1097); the by-hand delete had no ledger behind it. A worker can read only its own
requests (`read_work`), so the machine now tells it: FF Factory PR #402 (`server/cleanupFolders.ts`, `ff-leftovers folders|check`).

**How to apply.**

- The [delete checklist](../checklists/delete.md) item 2a is the line that would have caught it: whose folder is it, and what does the ledger say about its request.
- Not provable means KEEP: old facts (the daemon writes them every 30 s), a daemon not connected to the portal, a folder naming no request,
  a path outside the install folder (w896). The command says why in its answer.
- The daemon's own passes follow the same rule, and wait for the portal's welcome before they judge any worker folder (FF Factory
  `docs/self-recovery.md`, "A clean-up worker's deletes are judged by the ledger").
- The portal host's review folder (`/srv/fff/review/<topic>`) is outside any worker root, so no sweep takes it and `ff-leftovers` cannot judge
  it: a topic named for a request that is not closed is not yours to delete either.

## A DELETE row is not a go for a folder that holds a git clone with work (w1387)

**Rule.** Before you delete any folder that holds a git clone or worktree (another worker's `tmp/ffa-<session>/<clone>`, a `wt-*`
worktree, anything with a `.git` in it or a few levels below), even on a DELETE row of `ff-leftovers folders`, look at its git state or at what
the portal's own clean-up said about it, and keep it if either says it holds work:

```sh
git -C <clone> status --porcelain              # uncommitted or untracked files
git -C <clone> log --oneline --branches --not --remotes   # commits no remote has
git -C <clone> stash list                      # work set aside
```

or `portal_logs` with `source: cleanup`, `machine: <id>`, `grep: <folder name>`: a line "kept for a person: ... holds a git repo with
uncommitted or unpushed work" means the sweeps keep it on purpose, and so do you. Report it as KEEP with that reason; it is not
yours to judge whether the work matters.

**Why.** 2026-10-15 (w1387): w1385, LothDesktop's next low-disk clean-up (worker d18033fb), deleted `V:fw	mpfa-31ffe8cc` (538 MB, the
clone `ff` of the nightly merge review w1367) and `V:fw	mpfa-28ebd585` (45 MB, the worktree `wt-w1258-claims-gather-parallel`) on DELETE
rows: their requests were done, and `ff-leftovers` judged by the ledger alone. The portal's clean-up log had kept both "for a person:
holds a git repo with uncommitted or unpushed work" (31ffe8cc at 21:11Z, 21:32Z and 22:11Z; 28ebd585 at every pass since 2026-10-14
05:40Z). The uncommitted files went with them. FF Factory PR #405 (w1387) makes `ff-leftovers folders|check` run the sweeps' own git check, so a
daemon updated after it shows these as KEEP; until a machine's daemon is, this check is yours.

**How to apply.** The [delete checklist](../checklists/delete.md) item 2b is the line that would have caught it.

## A finished worker's folder is held by the reopen window; its rebuildable bulk is not (w2223)

**Rule.** The 7-day reopen hold (w1575) keeps a finished worker's `tmp/ffa-<session>` folder, not everything in it. A worker is
finished when it is stopped, nothing running names its folder, and every request it was on has closed (`ff-leftovers folders`
shows its folder as KEEP "closed within the last 7 days and may be reopened"). Since FF Factory PR #694, its rebuildable bulk shows as
**DELETE rows inside that kept folder** (kind `session-bulk`), and the daemon's own sweep takes the same items. That bulk is clones and
checkouts with nothing on no remote, Unity Library copies, test-output folders, loose non-evidence files of 1 MiB or more, and the
caches. Rows appear once nothing in the folder was written for 24 h, or for 15 min while free space is below the soft threshold. Delete
those rows and leave the folder. Evidence published nowhere else (images, clips, notes, zips), a repo with work on no remote, and an open
request's or live worker's folder stay KEEP. When a clean-up frees far less than its target, read what the KEEP rows' holds protect before
you report the shortfall: "kept by the hold" is a reason for the folder, not for every byte under it.

**Why.** 2026-10-26 (w2223): w2219, LothDesktop's V: clean-up, freed 0 GB against a 60 GB target. The four biggest folders, about 55 GB,
all belonged to finished work: w1909's before/after test folders (PR #2345 merged), a w2135 pair leg's copied Unity caches, a w2093 pair
leg's checkout, and w1851's revert clone (PR #2302 merged). Every one was a KEEP row under the hold. The w1719 idle-cache rule had already
taken their Libraries and players and recognised nothing else.

**How to apply.**

- On a daemon that predates PR #694 there are no `session-bulk` rows. Report the held folders with their sizes, delete none of them, and
  name the update.
- Evidence counts as published only when the daemon recorded the `publish_review` / `publish_attachment` call (`published.jsonl`, by path,
  size and mtime). Publish what a report links before you end, or it stays for the full hold.
- Full rule and why a day (minutes when low): FF Factory `docs/self-recovery.md`, "A finished worker's bulk goes too (w2223)".

## Unity batch builds and the slots they hold (w791)

**Rule.** A `-batchmode` Unity build you start runs under `unity-slot run` (the game repo's build scripts
already do) with a `-logFile`, and is gone before DONE: `unity-slot status` shows none of yours. When
`mcp__machine__unity` refuses a start because a batch build holds the slot for more than an hour, call it with
`action: "clear_batch"`: the daemon's reaper (`machine/unityReaper.ts` in FF Factory) ends the sandboxes' batch
builds whose owner is gone (10 min without log or CPU progress, or 90 min old) or that hang with a live owner
(an hour old, 30 min without progress), removes the stale `Temp/UnityLockfile`, and says for every build it keeps
why. A build it calls healthy is waited on with `wake_me`; the limits do not move on request. Nobody ends Unity by
hand (the hook refuses it) and no person is asked to approve it.

**Why.** 2026-10-09 (w791): twice a batch build held a sandbox's Unity slot for hours until a person approved
ending it through the ops worker. LothDesktop pid 3856, a nightly prepare build of slot4, hung 209 min on "More
than one copy of bee_backend running in slot4" with its script alive and blocked w769's worker (the Steam Deck
hint draw-order fix); m5 pid 81390, a worker's Mac build, was 15 h old with parent pid 1. Ben's rule: the harness
learns from a repeated problem.

**How to apply.**

- Measured on 15 healthy nightly builds (4.5 to 36.9 min, median 8.4): a build under an hour old is not stuck.
- An answer of "protocol 8 ... cannot clear" means the daemon is old: say so in the report; the orchestrator asks
  for the deploy.
- Do not start a batch build in a sandbox whose interactive editor runs (two copies of bee_backend lock each
  other); `unity stop` first.
- FF Factory side: `docs/unity-lifecycle.md`, "Orphaned and hung batch builds are ended".

## Processes you started end before DONE (w1196, w1197)

(History: on 2026-10-13 four Windows workers, w1203, w1215, w1216 and w1219, ran `ff-leftovers end` and it ended
their own Claude process. FF Factory's w1222 fix, `d36539c1`, makes it skip the caller's own chain; it is on every
machine, so `end` is safe to run.)

**Rule.** Files you leave; processes you end. Before you report DONE, and before you end a turn that leaves no
`wake_me` check-in for a run still going, run `ff-leftovers list`, then `ff-leftovers end`, and say in the report
what it ended or that nothing was left. It ends what your own session started that still runs (by the
`FF_SESSION_ID` every process you start inherits): game players, Xvfb and its window manager, ffmpeg, background
jobs and scripts, batch builds, servers. It never ends your own shell chain, claude's MCP servers, an interactive
editor or another worker's processes. Give every player you start a way to end by itself: `-ffSoloQuitAfterSeconds
<n>`, or `timeout -s TERM <n>` around its launch. A run you need while you are stopped needs a check-in set for when
you will look at it.

**Why.** 2026-10-13, biscuit: Ben's fans ran at 100% around the clock. Two headless players that workers had started,
pid 2459040 (slot1-1, Xvfb :101, worker a33e1437, w1072) and pid 2311211 (slot2-0, Xvfb :62, worker 1290a5e0,
w1025), were still up 27 h and 34 h after those workers stopped and their requests closed, about 6 cores between
them, beside 17 Xvfb displays of earlier workers and a 38-hour-old dbus/gvfs session of a third. Nothing reaped them
and no report had said they were still running. Ben (w1197): "please update the fff harness to ensure everything is
properly cleaned up so we arent wasting system resources on our machines after work is done".

**How to apply.**

- FF Factory's daemon ends the rest by itself (ff-factory `machine/leftovers.ts`, docs/self-recovery.md): everything
  a session started, 2 min after its process stops once no request waits for it, 10 min after it stops while one still
  does, and never before a pending check-in is due plus 10 min; a game player nobody owns 10 min after it is first
  seen so. That is a safety net, not the teardown: the report still says what you ended.
- **Never put `ff-leftovers end` in a leg or queue script that other background legs of yours run beside** (w3125,
  2026-11-05): it ends everything your session started, your own background queue and later legs' players too. Run it
  once, at the end, after every background run has finished.
- `ff-leftovers` comes with the FF Factory daemon (w1196). On a machine whose daemon predates it (the command is not
  found), end your own players by pid: `player_slots.py status` lists the leases, and `kill <pid>` of a player passes
  the hook (it refuses a kill whose command names Unity, node, claude or PowerShell).
- A player paused in its Esc menu or back at the title cannot be closed through the agent channel
  ([project-memory `visual-check-players-must-quit-themselves`](../../project-memory/memories/visual-check-players-must-quit-themselves.md)):
  the quit timer or `ff-leftovers end` does it.
- **A stopped background shell leaves its children running, and `ff-leftovers list` may not show them** (w1561,
  2026-10-19, lothdesktop). After `TaskStop` on a background Bash job running `du`, `du.exe` (pid 19908) kept running,
  and `ff-leftovers list` printed "Nothing your session (…) started is still running". Before DONE, also look for your
  own tool processes (`tasklist /FI "IMAGENAME eq du.exe"`) and read each command line (`Get-CimInstance
  Win32_Process -Filter "ProcessId=<pid>"`). End one by pid only when its command line shows it is yours.

## A runaway task output, and `python -` through `eval` (w876, w899)

**Rule.** Do not run `python - <<'E' ... E` inside `eval '...'`, `bash -c "..."` or any wrapper that re-parses
the command: write the script to a file in your temp folder and run `python file.py`. A background process of yours is
ended before DONE; the daemon also ends the writer of an oversize task `.output` file once your session has stopped (w899),
but a live one is only listed, so a process of yours that loops is yours to end.

**Why.** 2026-10-10: a worker's `eval 'python - <<E ... E'` lost its heredoc, so `python -` opened its interactive
REPL and looped on `OSError: [WinError 123]` for a day, writing a 99.6 GB Claude task `.output` file; LothDesktop's D:
fell from 104 GB to 60 GB free. Deleting the file freed nothing until the process (PID 23756) was ended. The
daemon's clean-up now removes such a file and ends its writer once the session has stopped (FF Factory PR #284, w899).

## Keep rm out of long commands (w63, w194, w1097)

**Rule.** Never chain `rm` into a command that then does real work or waits. Delete in a short
command of its own, or don't delete: write to a new, uniquely named folder and overwrite files
in place.

**Why.** Late September and early October 2026, in FF Factory sandboxes. Claude Code can ask for
permission on a destructive shell command (a delete with a wildcard, `-rf`, a path outside the
working folder), and the whole compound command waits with it. Nobody watches a worker's
terminal, so it waits until a person happens to open the sandbox panel. Ben's orchestrator
reported several workers stuck this way for 15 to 90 minutes. The "waiting for permission"
notices in the orchestrators' transcripts show the shape each time, a clean-up glued to the real
work: `cd ... && cp ... && rm -f clips/*; ... python take.py ...` (w63; also w194, w165, w157).

**How to apply.**

- Make the output folder new each run (`out/run-$(date +%H%M%S)`), so there is nothing to clear.
- Let tools overwrite: `ffmpeg -y`, a file opened for writing. That needs no delete.
- When a delete is needed, run it alone and first.
- If a command has not returned and you cannot tell why, a prompt is one of the likelier causes.
  Say in your report that you may be waiting on one.

### What asks, measured (w1097, 2026-10-12)

 lothsahn: "I just got prompted to accept a bash prompt in w1079. Why did it
do that, and how do we allow it to do what it just needed to do without a complex bash prompt?" w1079's worker had sent one
multi-line command: a `rm -rf` of its last run's folders in `$TMPDIR`, a shell function with a `cp` retry loop restoring
the game's `settings.json`, its test-leg script, a grep of the result. Claude Code 2.1.284 was driven through a stand-in
Messages API with the exact commands (FF Factory `docs/self-recovery.md`, "Routine test steps without a prompt"): in
bypass mode, where workers run, functions, loops, several lines, `&&`, pipes, heredocs, `$(...)`
and script runs never ask. Only its dangerous-rm check does:
`rm -rf $TMPDIR/{a,b}`, `rm -f $TMPDIR/*.log` (a `$VAR` with a glob or a brace list), `rm -rf /x` or `C:/x` (a critical
path). Plain `rm -rf "$TMPDIR/f1920"` does not. FF Factory answers such a prompt itself when every delete in the
command is written out under `$TMPDIR`.

The routes that never ask (a new folder per leg, a script file in `$TMPDIR`, `scripts/game_data.py` for settings
and saves) are in the worker prompt's "Shell steps that never wait for a person". A rerun's output folders are
clean-up too (w1079's worker did not count them): never delete a folder to use it again.

### What still reaches a person, counted (w5148, 2026-11-22)

lothsahn: "I just got a bash request. Figure out why I get those and how to cut them down 90%". From 2026-10-23 to
2026-11-22, 21 Bash commands from workers waited on a person or an orchestrator, from 0 to 595 minutes (measured from
the portal's relay). Each one was one of Claude Code's own checks: either its dangerous-rm check, or a check that "did
not finish" because it could not parse the command. Our hooks deny before it asks, so they raised none. FF Factory#1075
answers most of these shapes in the session now: deletes in your own sandbox after your own `cd`, commands that only
read, and a refusal of a command bash cannot parse. These shapes still ask a person, or get refused:

- **No zsh-only expansions in Bash.** `${(f)VAR}`, `*(e:…:)` or `=(…)` leaves Claude Code's parser unable to finish.
  Use a `while read` loop or the Grep tool instead.
- **No `$(` or backquote inside a grep pattern.** w4540 ran `grep "subst\|\\$(\|x"`. Inside double quotes `\\$(` is a
  backslash and then a command substitution, which never closed, so the command could only fail; it waited 4.7 h. Search
  with the Grep tool, or put the pattern in single quotes.
- **Delete only paths you wrote out.** An `rm` of `"$N/$(basename $d)"` (w2186), or of a name read in a
  `while read f` loop (w2682), cannot be judged and asks. Write each path out, use a `for d in leg-*; do rm -rf
  "$TMPDIR/$d"; done` loop with the use quoted, or `rm -rf "$(cat $TMPDIR/x.path)"` when that file holds one plain path
  and nothing before the delete in the command changes it.
- **Delete first, or `cd` once at the start.** A delete after an `eval` or a second `cd` cannot be read: one leading
  `cd "$TMPDIR/x" &&` or `cd <your sandbox> &&`, then relative paths.
- **Edit files with the Edit or Write tool, not a `python` heredoc.** A script that writes is never judged safe.
- **Reading is the Read and Grep tools' job.** They never ask.

## A listener binds 127.0.0.1 or runs from a stable path, never from $TMPDIR (w1742)

**Rule.** Windows Firewall shows an "allow access" prompt the first time a program path listens on any address but
loopback: 0.0.0.0, `::`, or no host at all, which is the default for node's `listen(port)` and Python's
`bind(("", port))`. A listen on 127.0.0.1 never prompts, and neither does a path a rule names. The prompt sits over the
unattended desktop and over every clip taken under it. So:

- Bind what you start to 127.0.0.1: a test server, a mock, a probe, a dev server (`--host 127.0.0.1`). A port check
  binds loopback and finds a wildcard holder another way: connect to it, or on Windows read `netstat` (game repo
  `player_slots.udp_port_free`). On Windows a loopback bind succeeds beside a socket on 0.0.0.0 of the same port
  (measured).
- Never unpack a runtime into `$TMPDIR` and run it: every session's temp folder is a new path, so a new prompt. On a
  Windows worker, node 24 is on PATH from the root's `tools\node` (ff-factory `server/agentNode.ts`). If it is missing
  or too old, say so in the report; do not download one.
- A built player runs only from its slot. A launch that warns `no inbound firewall rule names ...`, or a prompt over a
  slot player, means that machine's install lacks the rule. Put `python scripts/nightly/player_slots.py firewall`'s
  output in the report, and have the orchestrator send the ops worker for an elevated rerun of the install. Never ask a
  person to click the prompt.

**Why.** lothsahn, 2026-10-22: "We made a bunch of static slots to fix the windows firewall which has solved it there,
but now we're making random folders under the temp directory and nodejs is triggering the windows firewall." Measured
on lothdesktop:

- The firewall log (events 2097) held rules from prompts for three `V:\ffw\tmp\ffa-*\` node.exe copies (2026-10-12 to
  10-20). Each was a worker that downloaded node 24 into its temp folder to run ff-factory's tests; the machine's node
  is 22.17.
- A listen spy over that suite found `server/testPorts.ts` binding 0.0.0.0 41 times, and nothing else beyond loopback.
  ff-factory's `server/listenLoopback.test.ts` now fails a wide listen.
- On BEAST the same day, a slot2-0 prompt covered all 12 of w1722's clips. On lothdesktop a slot player listened on
  0.0.0.0:55000 with no prompt, because its rule exists. Checking what a process holds:
  `Get-NetTCPConnection -State Listen -OwningProcess <pid>` and `Get-NetUDPEndpoint`.

## A discarded cache is a rebuild: prune only stale entries, measure the cost, state it in the PR (w2765)

**Rule.** A change or design that deletes build state (Unity `Library` caches: `BurstCache`, `BuildCache`,
`ScriptAssemblies`, `Bee`; CI caches; build outputs) or adds a rebuild step measures, before it ships, the CPU and
wall time of the rebuild it causes, and weighs that against what it saves.

- **Prune only stale entries** (old, unreferenced, past a budget by age); a whole wipe is a last resort, and the design says
  why pruning cannot do it.
- **The PR states the rebuild cost, measured** (CPU-minutes and wall-minutes of a cold Unity start or of the build it
  adds, on the machine class that pays), beside the saving. Not "should be quick".
- **Count the siblings.** Wiping one cache usually forces the others to rebuild (asset import, script compile after
  the Burst cache): measure the cold start, not one folder.
- **The build and worker machines usually have no spare CPU.** LothDesktop is almost always at full CPU, and a cold Unity
  start is slow, so each wipe is paid for by every other job there.
- Prefer a way that rebuilds nothing extra: the build that already runs saves its own cache.

**Why.** Lothsahn made this correction twice. w2275 (FFBox caches after a release): a separate post-release cache
rebuild took about 25 minutes of build CPU. Lothsahn: "It's doing a separate build?  It shouldn't do that as that
wastes CPU.  Also, every OS cache should get updated by its own release build" (#2611 saved each cache from its own
release build). w2752 (the portal clean-up, ff-factory PR #791): it deleted a sandbox's `BurstCache` and `BuildCache`
whole past 6 GB. Lothsahn: "Doesn't deleting the burst caches make the next startup really slow and use a lot of
CPU?" and "Not just the burst cache, but all the caches.  A cold unity station is quite slow so we should make sure to
not do it often.  LothDesktop is almost always at full CPU and doesn't have any to spare." The disk saving was weighed
both times, the CPU cost not. Checklist: [delete](../checklists/delete.md) item 7.

## Never rewrite a running script; after stopping one, look for what it left (w3826)
**Rule.** A shell script started in the background (`run_in_background`, `nohup`, a build or A/B driver) is read by bash
**a little at a time while it runs**. Overwriting it with Write or editing it in place makes the running process carry on
from its old byte offset in the *new* file and run lines it was never meant to run. So:

1. Write each new version of a script to a **new file name** (`build2.sh`, then `build2b.sh`), never over one that may still run.
2. `TaskStop` (or killing the shell) may not end the script's children, and an orphaned script carries on to its next
   line once the child it waited on dies. After stopping one, run `ff-leftovers list` and end every leftover of that run
   (`unity_slot.py run` waiters, `build_player.sh`, players).
3. Before the next push from that worktree, run `git log --oneline origin/<base>..HEAD`: it must hold only your commits.
   A script that makes temporary commits gets `trap '<reset>' EXIT INT TERM HUP`, so every way out puts the branch back.

**Why (w3826, 2026-11-09, lothlaptop slot1).** A background `build2.sh` built a HEAD player, then committed a TEMP revert
of #3471's code to build an A/B base player. Its build waited behind a person's editor for the Unity slot. The worker
stopped the task, rewrote `build2.sh` and started it again. The old script's orphan had lost the child it waited on, so it
went on, made the TEMP commit, and later re-read the rewritten file. `ff-pr push` then pushed the TEMP commit into PR #3482.
It was undone by a follow-up commit (no force-push), and two duplicate `build_player` waiters (one for the TEMP commit) had
to be found with `ff-leftovers list` and the process tree, then ended.

**How to apply.** Treat a background script like a running binary: new version, new name. Stopping it is not the end of
it until `ff-leftovers list` shows none of its children and `git log` shows none of its commits.

## On Windows, delete a tree that may hold a junction with `rd /s /q`, never Git Bash `rm -rf` (w6252)
**Rule.** A junction made by `cmd /c mklink /J` in a worker session stores its target as `\??\Global\F:\...`. Git Bash's
`rm -rf` treats that as a plain folder: it goes into it and deletes the **target's** contents, then fails on the
junction itself ("Directory not empty"). Before you delete a folder that holds such a junction (a junction repro, a test
fixture, a copied build), delete it with `cmd //c "rd /s /q $(cygpath -w "$TMPDIR/<name>")"`. `rd /s /q` and Node's
`fs.rmSync(..., {recursive: true})` remove the junction and leave its target alone.

**Why (w6252, 2026-11-26, BEAST, measured at Low).** In a review of ff-factory#1405, `rm -rf "$TMPDIR/rmt/tree"` on a tree
holding `j`, made by `mklink /J` and pointing at `rmt/target`, deleted `rmt/target` whole and left `tree/j`. The same tree
under `rd /s /q` and under `fs.rmSync` kept the target file. Node's `lstat` misses this junction form too, which was the
blocking finding of w6247 on that PR. The target here was inside the temp folder; a junction to a folder outside it would
have lost that folder.

**How to apply.** If you made a junction, or copied in a tree you did not make, clean it with `rd /s /q`. Treat a
"Directory not empty" from `rm -rf` as a sign that it followed a junction: check what the junction pointed at.

## GitHub is shared too: one call at a time, run history through ff-runs (w9813, 2026-12-18)

**Rule.** Every worker and the portal share a few GitHub accounts' tokens, and GitHub limits each account per minute as
well as per hour (100 requests at once, about 900 points a minute for REST, a write 5 points, code search 10 a minute).
**Never call GitHub in parallel**: no thread or process pool, `concurrent.futures`, asyncio gather, `aiohttp`,
`Promise.all`, `xargs -P`, GNU parallel, PowerShell jobs or `gh ... &` in a loop around `gh` or `api.github.com`, in a
command or in a script. Read a repository's run history and jobs with **`ff-runs -R <owner/repo> -L 400 [--jobs]
[--tsv]`** (one call, cached and paced by the portal, up to 1,000 runs); anything else goes through `gh`, one call after
another. Never call `api.github.com` with your own HTTP client: it goes around the gh shim and its throttle.

**Why.** 2026-12-18 14:38 UTC: a worker on w9805 read the jobs of ~2,420 workflow runs with a Python
`ThreadPoolExecutor(8)` of `urllib` calls. GitHub's per-minute (secondary) limit then refused every caller of
lothsahn's token from 14:39 to 14:50, with 90% of the hour's 5,000 calls unused: the portal's CI waits and CI queue
stopped, and `ff-pr merge` of FinalFactory #4798 (w9789) and ff-factory #2354 (w9796) were refused. The hourly reserve of
w3758 could not see it, since it is a per-minute limit. FF Factory now paces every worker's gh per account with priority
lanes (merges first) and refuses a Bash command that fans GitHub calls out (ff-factory `docs/github-throttle.md`), but a
script that goes around gh is caught only by its shape: the rule is still yours.

**How to apply.** Before you run a script that reads GitHub more than a handful of times, ask whether `ff-runs` answers
it; if not, make the calls one after another, and expect a wait ("held by FF Factory's GitHub throttle") rather than
going faster. A refusal for a rate limit is waited out (`retry-after`, or a minute), never retried at once or from
several threads.

## The game repo CLAUDE.md's rule, whole (moved w8976)

The game repo's CLAUDE.md now keeps this rule in one line and points here; its full text, word for word:

- **Delete the big temp files you made before DONE; keep them in `$TMPDIR`** (Ben, 2026-11-08, w3686: "Please address
  this problem with a harness update so you're cleaning up after yourself"; FFU work had left about 166 GB on V:). Put
  clones, logs, builds and scratch in your own `$TMPDIR`. Once one is done with, and before DONE or a long wait, remove
  it with a plain `rm -rf "$TMPDIR/<name>"`, every path written out: that asks nobody, which settles lothsahn's worry
  (2026-10-10, w913: "Random clean up commands take a lot of approvals"). A `$VAR` or glob in the path still asks. Check
  with `du -sh "$TMPDIR"`. Small files may stay; the daemon sweeps the rest when the session closes. Details:
  `/ff-agents:evidence-gate`, `lessons/clean-up-after-yourself.md`.
