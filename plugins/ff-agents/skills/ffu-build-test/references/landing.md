# ffu-build-test: Land it: merging main, conflicts, rows, merging your own PR

Moved whole from ffu-build-test SKILL.md (w8914); the skill's core says when to read this file. The rules here bind as they did there.

## 4. Land it: PR, CI with gh, merge your own

- **Resolve a merge conflict in your ffu slot, not in a partial clone** (w7809): a `--filter=blob:none` clone in
  `$TMPDIR` cannot be fetched from ("lazy fetching disabled ... could not fetch ... from promisor remote"), so its
  merge commit never reaches the slot. Take the slot (`ffu-slot take --wait 9`), merge there, check, `ff-pr push`.
  No slot free: wait asleep for one (SKILL.md, section 1), since a resolved conflict is code nothing has compiled.
  After a clean merge in a partial clone, check `git log -1` and `git diff --stat origin/main`
  before the push (w7936): a promisor fetch error ("not our ref") left the merge undone, and the push sent the old head.
- **A PR run cancelled in `select` with every other job skipped may have been cancelled on purpose** (w7809,
  2026-12-03: lothsahn had queued feature-PR runs cancelled so the CI queue fixes ffu #1605 to #1607 got runners
  first). Check `read_work` or ask your orchestrator before a `gh run rerun`; a rerun takes a runner back.
- **When `ff-pr push` merged `origin/main` in (a conflict, or `--merge-base`), run the workspace clippy on the head it
  pushed before you wait on CI** (w5187, ffu #981). main had changed unit ids to a u64 `Id`; the merge had no text conflict,
  the PR's `Option<(Fp, u32)>` no longer type-checked, and CI went red after a 20-minute wait. `git log -1` after
  `ff-pr push` says whether it merged; then `cargo clippy --workspace --all-targets --all-features -- -D warnings`.
- **Before `ff-pr merge`, compile the PR against today's main when main moved since its CI ran** (w5189, ffu #994).
  #994 added a field to `ffu_bake::Emissive` and went green; before it merged, w5238 put a new `Emissive { .. }` literal
  on main (material.rs:315). The merge had no text conflict, main stopped compiling (E0063) on every post-merge leg,
  and the culprit job reverted #994 (33f5e6df). A PR that adds a struct field, an enum variant or a trait method is
  exposed: `git fetch origin && git log --oneline HEAD..origin/main | head`; when it lists commits,
  `git merge --no-commit --no-ff origin/main` in the slot, run `cargo check --workspace --all-targets --all-features`
  (about 2 min warm), then `git merge --abort` and merge the PR when it passes: a local check, not a push (w7947). On
  an error, commit the merge with your fix, push and wait on CI again.
- Push your branch, `gh pr create -R Final-Factory/ffu --base main --title ... --body-file ...`, with
  `Request: wNNN` (or `Part of: wNNN`) in the body.
- **Two PRs that each add a row to a fixed-size table merge clean and break main together; the fix PR is red on
  snapshot compat by construction** (w4271). #798 (w4241, `Hull`) and #808 (w4247, `Enemy`) each added a `Word` and a
  row to ffu-ui's `WORDS: [[&str; 11]; 115]`. Git merged both, and main stopped compiling at 41a68c5b (E0308, "expected
  an array with a size of 115, found one with a size of 116"). If a build fails on main right after a fresh checkout,
  look at main's own run first (`gh run list -R Final-Factory/ffu --branch main --limit 3`). Send the fix as its own
  small PR so every branch can merge it. That PR's `check-release` step "the previous build's snapshots load (M1.12)"
  fails whatever it holds, because `tools/check_snapshot_compat.sh` builds ffu-headless at the base, which is the
  broken main. Merge it when every other job is green, and say in its description why that step is red (ffu #811,
  run 43684186320). The next PR's compat step passed.
  - **Never rerun a job of an older run once a newer one exists on the PR** (`gh run rerun <old> --failed` or
    `--job`). The rerun re-enters the `ci-<ref>` group with `cancel-in-progress` and cancels the newer run's queued
    and running jobs. In w3543 (ffu #442), a rerun of old run 42442283959's Windows hashcheck at 05:51:08Z cancelled
    run 42450726658's Windows `test` and `clippy` in that same second, before they had a runner (measured from the
    job times). The newer run then reads red as "cancelled". Rerun or wait on the newest run only.
  - **The rerun hook reads only a literal job id** (w3784, `server/rerunGuard.ts`): it takes the id from `--job <id>`,
    `--job=<id>`, `-j<id>` or a bare run id in the command text, so write `gh run rerun --job 12345` with the number
    itself. An id held in a shell variable (`--job "$J"`) is not a number the hook can read, so it cannot check that
    rerun against the rule below; do not route around the guard that way.
  - **FF Factory's guard refuses a rerun of a job that failed in a step, except one rerun of an out-of-resource runner
    fault** (w3784, w3836; ff-factory `server/rerunGuard.ts`). It reads the failed job's log. When the log shows the runner
    ran out of a resource (os error 1453 "Insufficient quota", 1455 or "The paging file is too small", LNK1171 with
    1455, os error 112 or 28 "no space", out of memory) and no rustc `error[E....]`, failed test or panic, the rerun
    passes at attempt 1 only. The machine failed, not the code: ffu run 42608839428's `clippy (ffu-windows)` on
    ffu-beast-3 died writing an .rmeta with os error 1453, while the same code passed clippy on macOS and the Windows
    test job beside it. A second fault in a row is the machine's to fix (BEAST's commit memory: w3421), not to rerun.
- **`gh pr edit --body-file` fails on ffu with "Projects (classic) is being deprecated"** (w3751): set the body with
  `gh api -X PATCH repos/Final-Factory/ffu/pulls/<n> -F body=@<file>`.
- **A PR that changes only `docs/` runs no CI: merge it with `ff-pr merge` straight after `ff-pr push`, with no
  `blocked_on` wait** (w5017). `ci.yml` has `pull_request: paths-ignore: ['docs/**']` (ffu #297), and a `ci:` wait on
  such a PR ends after 10 min with "no CI run exists" (w3382: ffu #395). Since ff-factory #1067, ff-pr reads the
  workflows at the PR's base when the head has no run: `ff-pr push` prints `CI: none will run: every changed file (N) is
  filtered out: ci.yml pull_request paths-ignore [docs/**] ...` and `next: ff-pr merge (no CI to wait for)`, and
  `ff-pr merge` merges with `--match-head-commit`. A PR that also changes one file outside `docs/` still waits for its
  CI (`CI is expected: ci.yml runs: <file> is outside ...`), and a red run is still red: never merge around those.
- Merge on green: `gh pr merge <n> -R Final-Factory/ffu --merge --match-head-commit <sha>`. "Not mergeable" means
  another PR touched the same lines (now mostly code lists: `Kind` arms, op encode/decode, `SECTIONS`): `git merge origin/main`, keep both sides, push, wait for CI
  again. Never force-push or rebase a pushed branch.
  - **Several rows landing at once outrun a green PR** (w2895 FP.22, ffu #659): it went "not mergeable" after each of two
    green runs (about 40 min each) and took three main merges. Merge the moment you are resumed on green; if refused,
    merge main in and push at once, then read the jobs while the new run goes.
  - **Two open PRs that claim the same row id: the one that reaches main second renumbers its row in the main merge**
    (w6181; w5695's #1177 and #1181). Rename its `docs/rows/<Id>.md` and `docs/oracle/<Id>.md`, change the id in its code
    comments and its PR title, and leave main's files for that id untouched. #1181 landed as M6.11c while #1177 (the Dark
    Star Gate, also M6.11c) was open; #1177 became M6.11d in merge commit 09772ea7.
  - **Check a "keep both" resolution compiles before you commit it** (w2895, #659): two tests appended at one file's end
    shared their closing braces, git kept them once, and the committed merge did not parse. Run `cargo fmt --all
    --check` before `git commit` on a merge.
  - **A PR whose CI queues for an hour behind busy runners goes stale while it waits** (w3487, ffu #428). #428 turned
    CONFLICTING twice after its legs went green: main took snapshot version 13 (#425), then the agent API's new `set`
    ops (#434). Each conflict cost a whole new CI run. Check `gh pr view <n> --json mergeable` (retry while `UNKNOWN`)
    as soon as the run's last leg finishes, not only before the merge. When it is `CONFLICTING`, merge
    `origin/main` straight away, rerun the local checks and push. The push cancels the old run
    (ci.yml's concurrency group, w7947).
  - When your PR renames or removes a constant (`HOLD_CAP` became `HOLD_MAX`), grep the code main just brought in for
    the old name. Take main's side of the conflict hunk, then substitute the new name.
- A conflict in a feature-gated list (`mod` lines under `#[cfg(feature = ...)]`, as in `ffu-bake/src/lib.rs`) keeps
  each side's `#[cfg]` line, and the check after it builds the crate without the feature too (`cargo check -p <crate>`):
  `--all-features` passes locally while CI's featureless build fails (w2895: ffu #149's merge dropped the `bake` gate on
  `surfaces`, and CI went red with E0433 on `png`).
- **Two PRs that each add a row to a fixed-length array can each pass CI and still break main together** (w3384).
  - ffu-ui's `locale.rs` `WORDS: [[&str; 11]; N]` is such an array. #377 and #379 each added one word and each set N
    from 46 to 47.
  - Git merged them without a conflict, and each PR's CI ran before the other merged.
  - Main then held 48 rows under a 47, and `ffu-ui` failed with E0308 until ffu #382.
  - Before merging a PR that changes such a length, check `git log HEAD..origin/main -- <file>`. If main touched the
    file since your CI ran, check the merge locally first (`git merge --no-commit --no-ff origin/main`,
    `cargo check -p <crate>`, `git merge --abort`); push the merge only with a fix it needed (w7947).
- **A `#[path]` on a `mod` declared inside an inline `mod tests {}` builds on Windows and fails on Linux** (w3384, ffu
  #377).
  - Its path is resolved from a folder named after the inline module (`src/follow/tests/`), which does not exist.
  - Windows resolves `..` from the text alone, so the path works there. Linux needs every folder on the path to exist,
    so CI's Linux `lint` and `check` went red at 7bef972.
  - Declare the module at the file's top level under `#[cfg(test)]`, where the path is relative to the file's own
    folder, and reach it from the tests through `use super::*`.
- **A player-facing row (an FP row, or any row whose output a player sees: a panel, the HUD, the world's look, the
  camera) starts with its design, not its code** (Ben, 2026-11-12, w2895 and w4008: "this is supposed to be a 3d game
  engine"; on FP.21's 32-page picker: "this is supposed to be a professional level game, surpassing ff1"). Its first
  PR is the design: a short `docs/rows/<Id>.md` design, mocks beside FF1's equivalent screen (2 or 3 options where
  the look is a choice), a fresh `ui-critic` report; then `waiting_on_person` for the pick. Code starts after the pick
  and names it (`Picked:`). A fan-out runs only that design step in parallel. Never build or polish on a stand-in look
  (flat tiles, a default button grid) as the product; green CI and two clients that agree are not the bar, FF1 or better
  is (evidence-gate `lessons/design-and-mock-player-facing-work-before-code.md`, UI checklist item 0).
- **A row writes only files of its own, never a `docs/PLAN.md` table line or `docs/ff1-oracle.md`** (w3844, ffu #574).
  Take a row by merging `docs/rows/<Id>.md` holding `in progress: <session> (wNNN)` in a docs-only PR before you start
  (a row PLAN.md does not list: its table line `| <Id> | Task | Passes when | Runs | Stream |` first); finish it by
  replacing that line with `Done (wNNN, ffu #N): ...`, numbers labelled. FF1 notes go in `docs/oracle/<Id>.md`. CI's
  lint (`tools/check_row_docs.py`) fails a PR that adds a PLAN.md table line or any ff1-oracle.md line unless its body
  says `Plan-edit: <why>`. Re-running the main merges of the 91 PRs after ffu #470: 85 conflicted, PLAN.md in 18 and
  ff1-oracle.md in 5, from rows writing "Done" into their table lines and appending notes at one spot (measured).
  - **Open a draft PR the moment you take a kind, op tag or section number** (`tools/row_numbers.py next ... --prs`): a
    number held only in a branch is no claim. ffu #567 committed op tags at 06:40Z and opened at 09:47Z; ffu #566,
    opened at 09:14Z, kept them and #567 had to renumber (w3844).
    w5488 (ffu #1088) did it again: it took section 62 at the start and opened its PR only when the code was done, by
    which time #1082 and #1086 held 61 and 62, and #1085 and #1087 held 63 and 64, so it moved to 65. Open the draft
    at your first commit. Then run `row_numbers.py check --base origin/main --prs --pr <your PR>`: without `--pr` it
    treats the branch as a new PR and names your own section as clashing with any PR opened after yours (#1089 on
    65), which is no clash. `check_row_docs.py check --pr <n>` reads the pushed PR's files, so a fix you have only
    committed locally (a new row's table line moved from docs/PLAN.md into the first line of `docs/rows/<Id>.md`)
    fails until you push it. (`ci_local.sh` no longer runs either: CI runs them in the gate job.)
  - **Run `tools/row_numbers.py check --base origin/main --prs` again right before you merge, not only when you
    claim** (w4272). ffu #810 (alarms, w4264) and #812 (ship hits, w4271) both took snapshot section 28 and merged two
    minutes apart. Each section lives in its own `snapshot/<name>.rs` and `SECTIONS` is sorted at compile time, so git
    merged both clean and main failed three tests (`sections_are_in_tag_order`, a Decode Truncated, a fixture
    BadParam) until #821 moved alarms to 30. A message kind on a stale branch collides the same way: #801's `Fleet`
    took kind 8 while w4272's `ShipHull` waited on a branch; that one showed as a git conflict, a section does not.
  - **A row adds a kind, an op or a snapshot section at its name, never at a list's end** (w3864, ffu #602, #607). The
    shared code lists sit between `// keep-sorted start` and `// keep-sorted end` markers in name order. One variant
    per arm, catch-alls after the end marker. `Kind::ALL` and `SECTIONS` are sorted by number at compile time, so
    hashes and snapshot bytes do not move. A new section gets its own `snapshot/<name>.rs`. The lint
    (`tools/keep_sorted.py`) fails an unsorted list; `--fix` sorts it. Re-running the main merges of the 91 PRs after
    ffu #470: 215 of 487 conflict hunks were two inserts at one spot (measured, w3844).
  - **Merge main with conflicted .rs files by `python3 tools/keep_sorted.py --remerge <files>`**, then
    `cargo fmt --all` and `python3 tools/keep_sorted.py`. It redoes the merge from git's stages, merging each marked
    list by entry name, and keeps both rows' items appended at one end of a file (two tests after the last test of
    the agent `tests.rs`). Two synthetic rows each adding a kind conflicted in 13 hunks; `--remerge` left 0. Four
    real main merges into #602 left 0 each (measured). A hunk it leaves is a real edit-edit conflict: resolve it by hand.
  - **Check every file `--remerge` touched against the PR's own diff; it can merge a file wrongly with no marker
    left** (w3800, ffu #568, reopened by Ben). On a 2-day-old row it doubled `match` arms in `sector.rs` and left a
    `let` at item level and a duplicate const in `ff1import.rs` and `ff1save.rs`. Compare
    `git diff --numstat MERGE_HEAD -- <file>` (the merge against main) with
    `git diff --numstat $(git merge-base HEAD MERGE_HEAD) HEAD -- <file>` (the PR's own); a file whose counts differ is
    rebuilt from `git show MERGE_HEAD:<file>` plus the PR's hunks. Then renumber: `row_numbers.py check --prs` found
    the PR's op tags 30 and 31 given to two other ops on main.
  - **After a merge of main, check the wire frame ids and the keys by hand: neither conflicts in git** (w7683, ffu
    #1531). A branch and main that each add a frame in `crates/ffu-server/src/net.rs` (`pub const X: u8 = N;`) take the
    same next number with no conflict marker, and no build or test failed on it: LEDGER_ASK/LEDGER_VIEW (M7.10) sat on
    CHAT_TO/MARKET_BOOK's 12 and 33, then after a second merge on DRAGON/PING's 43 and 44. Run
    `grep -nE 'pub const [A-Z_]+: u8 = [0-9]+;' crates/ffu-server/src/net.rs | sort -t= -k2 -n` and renumber the branch's
    past main's highest. Keys: re-read `key()` in `crates/ffu-platform/src/lib.rs` (main took U and Shift-U meanwhile),
    and never give a Shift-letter to a letter in `Keymap::default` (`keymap.rs`): the rebindable table takes it with or
    without Shift, so the Shift binding never fires (`the_default_keymap_gives_the_fixed_table` fails on it).
  - **After each merge of main run the PR's own unit tests and the trailer import suite, not only clippy**: rows that
    landed meanwhile move what its tests assume. M1.33 made passive params 0 and 1 their own kinds, so the PR's
    tests' plain passive at param 0 was refused (`NoBuilding` at the second building); newer main asserts (not-live
    list, placed and passive counts) counted the PR's kind as missing. Update a count only by the row's own measured
    delta (5394 + 8 = 5402) and say so in the PR.
  - `git merge ... | tail -2 && git push` pushes after a conflicted merge: the pipe's exit is `tail`'s. Write merge
    output to a file and test `git merge`'s own exit (w3800).
  - **Find the next free row in one call**: `python tools/gate_status.py docs/PLAN.md --prs --free` reads the open and
    merged PRs and prints `free rows: ...` or `free rows: none` (w3560). Without `--prs` it listed M1.24 and M2.16 as
    free on main 8d4444c, though M1.24's live part was open as ffu #429 and M2.16 was held; hand-parsing PLAN.md's long
    rows first cost w3560 about 12 calls (measured). It covers only rows a gate clause names (FP, G1, G2, G5): check an
    R, M0 or P0 row by its own Task cell and `gh pr list --state all --search "<id>"`, since marks go stale (on that
    commit M0.12c, M0.12d and FP.11 still read "in progress" after ffu #413, #414 and #418 merged).
- **A red in a test your PR does not touch is not rerun and does not hold the PR** (w3412, ffu #262). Ben, on ffu #370's
  failover red: "Yes, merge it now; the failing test is unrelated and its fix is a separate request." Name the exact
  failing test and line from the red run, hand up its cause fix (or name the one in flight), and merge on every other
  Linux and Windows check green, with the test and that request named in the PR. First read every job of that attempt
  (`gh api repos/<o>/<r>/actions/runs/<id>/attempts/1/jobs`): a `gh run cancel` also cancels jobs still queued, and
  #262's Linux `hashcheck`, queued 22 min behind busy biscuit runners, was cancelled that way without running: not
  green. Re-run that run's unfinished legs instead (`gh run rerun <id> --failed`), never a merge of main to restart
  it (w7947), and wait for that leg however long it queues.
  - **A leg still queued or running is not green: never merge over the red with one left** (w3790, ffu #546). After the
    first-failure `ci:` wake, #546 merged with Linux `check` and `hashcheck (ffu-linux)` still queued behind biscuit, and
    Ben's orchestrator sent it back to read both legs. Right before `gh pr merge`, list the legs not yet finished and
    merge only when it prints nothing; otherwise set `wake_me` for them:
    `gh run view <id> -R Final-Factory/ffu --json jobs --jq '.jobs[]|select(.status!="completed")|.name'`.
  - **That red stops the workspace `cargo test` step, so your own crate's tests never ran in CI** (w3574, ffu #455).
    In run 42455976949, ffu-content's stale `ff1.rs` test failed on main as well, and CI never reached `ffu-server`.
    The CI evidence for your test is then repeat.yml on its target, 50 runs each on `ffu-windows` and `ffu-linux`. Link
    both runs in the PR, then merge over the unrelated red.
- **A push that starts no CI run may be a PR with an empty diff: another PR already landed its code** (w5618, ffu
  #1137). Follow-up #1142 (w5685) had merged w5618's branch and reached main first. #1137 then changed 0 files, so
  ci.yml's `paths-ignore: ['docs/**']` left nothing to run. No run ever started at 454533e or ddb7b33, merge-on-green
  waited for a run that never came, and two workers re-merged main and re-ran the whole local suite (about 40 min)
  for nothing. When a push gets no run, check `gh pr view <n> --json changedFiles` and `git diff --name-only
  origin/main...HEAD` first. If they are empty, land only what is left (here, the row note) and run `ff-pr merge`:
  with no workflow left to run it merges on the head check.
- **Main can stop compiling with no conflict anywhere: look for its open fix PR and wait on it** (w5488, ffu #1088).
  #1109 (w5585) added `Weapon::GuardianCannon` and #1145 (w5661) added a sound `match` on `Weapon` without it. Each was
  green alone, and together they broke `ffu-client` (E0004), so every PR that merged main failed clippy and tests
  outside its own files. When a local check fails in a crate your diff does not touch, build `origin/main` alone. If it
  fails there, find the fix (`gh pr list -R Final-Factory/ffu --search "<symbol>"`), apply its diff locally to check
  your own work (uncommitted, then `git checkout --` it), and `blocked_on` that PR instead of pushing a red merge.
- Before writing an ffu fix, list the open PRs on the same files (`gh pr list -R Final-Factory/ffu --state open
  --json number,title,files`): w3096 and w3101 each wrote the same kept-connection helper at the same time, and the
  second had to rebuild on the first (ffu #229, #235).
- **`ff-pr merge` counts a dispatched `repeat` run as the PR's CI** and answers "CI: red" when only that repeat failed
  (ffu #397). When the request's merge rule is the `ci` workflow green on Linux and Windows, check that workflow's jobs
  (`gh run view <ci run> --json jobs`) and merge with `gh pr merge <n> -R Final-Factory/ffu --merge
  --match-head-commit <sha>`; the repeat's result is the request's own done-criterion, reported as such.

## `ff-pr push` refuses a slot on a detached HEAD (w9145)

A branch another slot had comes detached at its tip, and `ff-pr push` has no branch to push. Push with
`git push origin HEAD:<branch>`, open with `gh pr create -R Final-Factory/ffu --base main --head <branch>`, and on green
merge with `gh pr merge <n> -R Final-Factory/ffu --merge --match-head-commit <sha>`.
