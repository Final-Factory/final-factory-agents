# ffu-build-test: Slots: taking, keeping and checking an ffu checkout

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

- **A second branch takes a second slot** (`ffu-slot take --branch <b>` again with the other branch; two per worker at
  most, each with its own checkout and target; `ffu-slot --help`, w6204). Never two checkouts in one target. While you hold a slot, `blocked_on` with `ffu_slot: true`
  is refused: with no second slot free, push the first branch, run `ffu-slot release`, then take for the other.
- **Why never a build in your temp folder** (w5885): on LothDesktop on 2026-11-25 five workers built in theirs while one
  Unity worker held a slot all day, and one such target held 15.4 GB (w3330).
- **Exit 5 is the other exception** (w5870, ff-factory #1315): `ffu-slot take` or `where` refused you because you run
  outside the worker fences. Clone ffu into your own temp folder (`git clone https://github.com/Final-Factory/ffu.git
  "$TMPDIR/ffu"`, `CARGO_TARGET_DIR="$TMPDIR/ffu-target"`, inside ffw) and build there, as the refusal message says. Exit 4
  still means wait for a free slot.
- **Test a take by its exit code, not its output** (w8704, 2026-12-06, lothdesktop). `ffu-slot where` and a failed
  `ffu-slot take` print `false` on stdout, so `[ -n "$(ffu-slot take ...)" ]` or `[ -n "$(ffu-slot where)" ]` says
  "taken" with no slot held (it did twice). In a script write `ffu-slot take --wait 9 --branch <b> >/dev/null 2>&1; if
  ffu-slot where >/dev/null 2>&1; then ...`. On exit 4 wait with `blocked_on` and `ffu_slot: true` (SKILL.md, section 1),
  not in a loop or on a timer: it keeps your place while you sleep.
- **Other slots' cargo builds run beside your exclusive bench ticket** (w8704): 3 cargo and 6 to 9 rustc processes were
  sampled during its ffu-sim-only rounds, and one of five equal rounds took 550 s against 295 to 367 s. In a cargo
  timing leg, sample `tasklist` (cargo, rustc, players) every 15 s per round, run an extra round, and report the counts.
  After leg edits in a dev build, a release "no-op" run first rebuilds the edited crates: run it twice.
- **When a slot you did not release is freed** (ff-factory `machine/ffuSlots.ts`, docs/ffu-sandboxes.md). Never while a
  process of a running holder uses it; "unused" counts from the last take, git write, build or run in it:
  - holder on no open request: at once;
  - turn over, waiting only on CI, everything pushed: after 2 min unused, at the daemon's next look (every 2 min);
  - stopped, or its requests all wait: after 5 min unused (stopped with everything pushed: at once). One stopped on a `wake_me` check-in with its request open keeps
    it while nobody else needs a slot;
  - running on a working request: after 2 h unused, or 25 min when others are in line and no slot can be had.

  Your work is never lost: unpushed work is saved first, and your next `take` says `your slot slotN went to another
  worker ...; your work there is on branch rescue/ffu-slot/...` (pushed to origin). Take a slot again and merge that
  branch, or check it out.
- **`eval "$(ffu-slot where)"` resets `TMPDIR` to `/tmp` in Git Bash** (w5259): re-export your own temp folder after it
  (`export TMPDIR=/v/ffw/tmp/ffa-<session>`), or stills, logs and scratch land in `/tmp`, which is not yours.
- **Never `cd` into a slot path you remember; take it from `ffu-slot where`** (w2895, 2026-11-25): after a context
  compaction, a planner took `F:/ffw/ffu-sandboxes/slot1/ffu` from its summary while it held slot3, ran `git checkout
  --detach origin/main` there and moved running worker 5d9746da (w5484) off `design/w5484-pd-beam` with its uncommitted
  edits for 20 minutes (restored by `git cherry-pick -n` and a matching `git patch-id`). Start every shell call with
  `eval "$(ffu-slot where)"` and use `$FFU_DIR`; before any checkout or switch, `git branch --show-current` must be the
  branch you took and `git status --short` must hold only your edits. Uncommitted files you did not write mean the wrong
  checkout: stop, put back what you moved (`git reflog`), and touch nothing else.
  Write it `cd "${FFU_DIR:?no ffu slot}" || exit 1` (w5476, w7916): after a wait on another PR the worker's slot had
  been released and retaken, `ffu-slot where` printed nothing, the bare `cd` failed and the call's `git fetch` and
  `git merge origin/main` ran in the game sandbox instead (no harm: `origin/main` does not exist there). Then
  `ffu-slot take --branch <yours>` again. A plain `cd "$FFU_DIR"` is not enough: with `FFU_DIR` empty, `cd ""` succeeds
  and stays where it is; `${FFU_DIR:?…}` makes an empty or unset value an error.
  A `take` output saved to a file (`out=$(ffu-slot take ...) && printf '%s\n' "$out" > slot.env`) is a remembered
  path too (w8372, 2026-12-05): after `ffu-slot release`, a later `take --wait 5` timed out, the `&&` kept the old
  file, and its `cd` plus a `sed -i` ran in slot3, which worker 54f1fc77 then held on w8390 (only line endings moved;
  restored with `git checkout -- <file>` after `git diff` showed no change). Delete the file on release, and use only a
  `take` or `where` that just succeeded. A one-line fix to a branch you already pushed needs no slot: a sparse
  `git clone --filter=blob:none --sparse --branch <yours>` in `$TMPDIR`, commit, push, delete it.
- **Never pipe or redirect the `eval "$(ffu-slot take|where ...)"` line** (w7916, after w7626): `eval "$(ffu-slot take
  --branch <b>)" 2>&1 | tail -2` runs the eval in a pipeline subshell, so `FFU_DIR` and `CARGO_TARGET_DIR` never reach
  your shell. In w7626 the next `cd "$FFU_DIR"` was `cd ""`, which succeeded, and `ff-pr push` ran in the game sandbox:
  it merged origin/master into the empty `sandbox/slot2-w7626` and pushed it. To quiet it, put the redirect inside the
  `$(...)`: `eval "$(ffu-slot take --branch <b> 2>/dev/null)"`, on a line of its own.
  `ff-pr merge` and `ff-pr status` act on the branch checked out where they run (w5656, ffu #1159): resumed after CI,
  w5656 ran `ff-pr merge` in its remembered slot2, by then w5472's `w5472-turrets-shields`, and only a refused
  `gh pr merge` stopped it merging that PR. On resume, run `eval "$(ffu-slot take --branch <yours>)"` first, or read and
  merge by number from `$TMPDIR` (`gh pr view <n> --json headRefOid,mergeable`, `gh run list --commit <head>`).
- **Check the slot is still yours before every commit** (w3962): run `ffu-slot where` and `git branch --show-current`.
  While w3962 waited for a bench ticket, w3965's session held slot3 and switched it to `w3965-churn-local`. `ffu-slot
  where` printed nothing, and w3962's three commits and a main merge landed on w3965's unpushed branch. If the slot is
  gone, take one again (`eval "$(ffu-slot take --wait 9 --branch <your branch>)"`, w5885) and cherry-pick your commits
  onto `git checkout -B <your branch> origin/main` there. Then put the other branch back with `git reset
  --keep <its last own commit>` (from its reflog), but only while its tree is clean.
- **The Edit, Write and Read tools take a remembered slot path too: build file paths from `$FFU_DIR`** (w6256,
  2026-11-26, m5). After a compaction the worker held slot3, but its summary named `.../ffu-sandboxes/slot2/ffu`, and
  an Edit inserted 226 test lines into slot2's `laser.rs`. Slot2 was the checkout of running worker c00f7597 (w6255).
  A test run in slot3 that did not list the new tests caught it. The block was cut out of slot2 by an exact-marker
  script, leaving slot2's diff with only w6255's own files, and was then applied in slot3. Before the first
  Edit/Write of a turn after a compaction or resume, run `ffu-slot where` and take every file path from its
  `FFU_DIR`. A test run that does not list the tests you just wrote means you edited another checkout: stop, and
  undo exactly your lines there.
- **Never save a slot path in a file either: a `$TMPDIR` env script is a remembered path** (w5681, 2026-11-26): a worker
  took slot1 for `w5681-m61c-ffone-export`, wrote its path into a `$TMPDIR` env script, then waited hours on another
  PR (blocked_on). By the resume, slot1 was w5475's on `w5475-m6-14-bug-report`; the script cd'd there and `git merge
  origin/main` made a local merge commit on that branch. `git branch --show-current` caught it and `git reset --keep
  b1ba4f7c` (that branch's pushed head) undid it; nothing was pushed. After ANY wait or resume, get the slot from
  `eval "$(ffu-slot take --branch <your branch>)"` (or `ffu-slot where --branch <b>`), never from a script, a summary
  or a note.
  **Checklist, before any git write in a slot** (merge, commit, rebase, reset, push, `ff-pr`): (1) did this turn start
  after a wait or resume? Then re-run `take --branch <yours>` first; (2) `git branch --show-current` equals your
  branch; (3) `git status --short` holds only your edits. Any "no" means stop and touch nothing.
  **The tool now enforces (1) and (2)** (w6038, ff-factory #1354): `ffu-slot take` points every slot at hooks
  (reference-transaction, pre-push, pre-rebase) that refuse a ref update, push or rebase by a session that does not
  hold the slot, or on a branch other than the one ffu-slot recorded, and `ff-pr push`/`merge` refuse the same; the
  message names the slot, its holder session and the holder's branch. It is live on a machine once its daemon deploys
  #1354, on each slot's next take. Those hooks fire only after git has rewritten the files and the index, so since w9993
  (ff-factory #2380) the Bash guard also refuses, before git runs, any git write (checkout, switch, reset, restore,
  stash, clean, merge, an alias) in a slot your session does not hold, wherever it points there (the shell's folder,
  `cd`/`pushd`, `git -C`, `--git-dir`/`--work-tree`); read-only git (status, log, diff, show, fetch) still runs. Git
  inside a script the guard cannot read is still caught only by the hooks, after the rewrite, so keep the checklist. A
  refusal means you are in someone else's checkout: leave it, `take --branch <yours>`, and never work around it.
