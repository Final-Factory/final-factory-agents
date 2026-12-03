---
name: publish-skills
description: Add, edit, or fix a skill or subagent role, or record a durable project lesson, in the final-factory-agents marketplace repo, and publish it (version bump, validate, push) so every machine gets it. Use when the user asks to change a skill, add a skill or role, "remember this" or "capture this lesson", and proactively at the end of a session that produced a hard-won reusable lesson.
---

# Publishing skills, roles, and project memory

Skills and subagent roles are NOT in the game repo. They live in the
**final-factory-agents** marketplace repo (`https://github.com/Final-Factory/final-factory-agents`)
and are installed as Claude Code and Codex plugins at user scope. Editing anything under a game-repo
`.claude/` directory reaches nobody.

Live sessions read from each runtime's managed marketplace clone and per-version cache, **not**
from any working checkout. So an edit only reaches anybody after a version bump + push + update.

## 1. Locate the working checkout — STOP if it cannot be verified

The checkout can be anywhere — its location differs per machine, so never assume a path.
`registerAgents.sh` records where it lives when it runs. Read that marker:

```sh
cat ~/.claude/final-factory-agents-checkout
```

It must hold one absolute path (native form, e.g. `D:/work/final-factory-agents` or
`/home/ben/src/final-factory-agents`), usable by both shell and file tools. Check ALL of:

1. The marker file exists and is non-empty.
2. It contains exactly one path — not multiple lines, not a comment, not stray text.
3. That path exists and is a directory.
4. That directory contains `.claude-plugin/marketplace.json`.
5. That directory is a git repo (`git -C <path> rev-parse --show-toplevel` succeeds).

### If ANY check fails: STOP and do nothing else

Report to the user, in plain language: which check failed, the exact value found in the
marker (or that it was missing), and how to fix it —

> Run `sh registerAgents.sh --marker-only` from your final-factory-agents checkout to re-record the path.
> If there is no checkout on this machine, clone one first:
> `git clone https://github.com/Final-Factory/final-factory-agents`

Then **end your turn**. Do not work around it. Specifically, do NOT:

- clone the repo yourself to "fix" it, or write the marker file yourself
- guess or search for a checkout in other directories
- edit `~/.claude/plugins/marketplaces/final-factory-agents/` (Claude Code's managed clone —
  marketplace updates reset it, so edits there are silently lost)
- edit any `.claude/skills/` or `.claude/agents/` directory in the game repo — there are none on
  `master` (develop is retired, w1137), and a legacy copy left on an older branch shadows the plugin locally
  while reaching nobody else
- make the requested change anywhere else, or hold it "for later"

A broken marker means the machine's setup is wrong, and the user is the one who should decide
where their checkout lives. Fixing it silently hides a setup problem that will recur; leaving
the edit unpublished but unreported is worse than not starting.

### If every check passes

`git -C <checkout> pull` before editing so you are not branching off stale content, then
continue to step 2.

If the checkout is not writable, holds someone else's uncommitted edits, or `pull` cannot fast-forward, do not touch it:
clone into your `$TMPDIR` and make the change there. On a worker root the marker names FF Factory's own checkout,
`<root>/tools-medium/final-factory-agents`, which no worker can write (ff-factory #1233, w5597), so a worker's `pull`
there fails with "Permission denied": that is this case, not a broken marker (w5777). Its `registerAgents.sh` in step 5 installs the new version and leaves the
marker on the lasting checkout, since it never records a clone in a temp folder (w2655: the marker on BEAST named a
swept `$TMPDIR` clone for two days before that rule).

## 2. Make the change

| Change | Where |
|---|---|
| Edit/add a skill | `plugins/<plugin>/skills/<name>/SKILL.md` (+ supporting files beside it) |
| Edit/add a subagent role | `plugins/<plugin>/agents/<name>.md` |
| Record a durable lesson about one system (Unity, ECS, a tool trap, a test recipe) | `plugins/ff-agents/skills/project-memory/memories/<slug>.md` **plus** one index line, in that skill's `SKILL.md` for standing feedback / ECS-Burst / localization / modding, otherwise in the matching `index-<area>.md` beside it |
| Record a working rule: how to decide, verify or report, learned from a miss | A `## <rule> (wNNN, date)` section in the closest existing `plugins/ff-agents/skills/evidence-gate/lessons/<slug>.md` (the rule, why with the dated incident, how to apply): the folder is capped at 26 files and a new file needs frontmatter (`scripts/check_lessons.py`; w7916's new file turned `validate` red), so add a file only after merging or retiring one; **plus** one index line in that skill's `SKILL.md`, **plus** the checklist line or tool check that would have caught it. A marketing lesson goes to the ff-marketing repo's `lessons/` instead |

Plugins: `ff-agents` (core roles + workflow skills), `ff-speckit` (speckit-*),
`ff-discord` (Discord roles + skills). Skill frontmatter needs `name:` and `description:`;
role frontmatter needs `name:`, `description:`, `model:`, `effort:`, `tools:` — every existing
role carries all five, so match them.

Skills are shared by Claude Code AND Codex (same `skills/<name>/SKILL.md` layout), so keep ONE
copy per skill — never fork a body per tool. Subagent roles under `agents/` are Claude-only;
Codex loads its roles from the game repo's `.codex/agents/*.toml` instead.

**Never** write durable lessons to `~/.claude/projects/*/memory/` — those are machine-local,
keyed on checkout path, and never propagate. That fragmentation is why this repo exists. The same
goes for an orchestrator's memory folder in FF Factory: it holds a pointer and one person's
preferences; the rule itself comes here by pull request, so every agent and every fork gets it
(`evidence-gate`, `lessons/lessons-belong-in-the-harness-repo.md`).

## 3. Bump the version — MANDATORY, via the script

A plugin's version is recorded in three files that must stay equal. **Do not edit them by
hand** — run the script from the checkout root, which updates all three and verifies them:

```sh
sh bumpVersion.sh <plugin> patch      # a fix, a reworded skill, a new memory
sh bumpVersion.sh <plugin> minor      # a new skill or role
sh bumpVersion.sh --check             # verify every plugin agrees (also run before committing)
```

It prints `old -> new` and a per-plugin consistency table, and fails loudly rather than
leaving the manifests half-updated.

> Skipping the bump is the classic failure: `registerAgents.sh` reports "already at the latest
> version" and keeps serving the OLD content, with no error anywhere. Drifted versions fail the
> same silent way, which is why `--check` exists.

## 4. Validate, commit, push

```sh
sh bumpVersion.sh --check       # mandatory: versions agree across all three files
jq empty .claude-plugin/marketplace.json .agents/plugins/marketplace.json \
  plugins/*/.claude-plugin/plugin.json plugins/*/.codex-plugin/plugin.json
```

The version check and JSON parse are mandatory on every host. If `jq` is unavailable, use another
installed JSON parser and report the exact command. Then run the validators provided by the
installed runtimes:

- If Claude Code is installed, run `claude plugin validate .`.
- Run the repo's own checks, which the `validate` workflow runs too: `python scripts/check_lessons.py` and
  `python scripts/check_frontmatter.py` (w7916: `claude plugin validate .` passed while the lesson cap failed CI).
- If Codex is installed, inspect `codex plugin --help`. Run its plugin validation command when
  that build exposes one. Do not invent a command from a different Codex version.
- Codex has no standalone plugin validator on the builds seen so far. Where it does not expose
  one, the mandatory JSON/version checks plus the post-push registration check in step 5 ARE the
  Codex validation path. Do not describe the plugin as unvalidated merely because the CLI has no
  separate `validate` verb.

After those checks pass, stage only the intended files, commit on a branch, push it and open a pull
request into `master` (`Request: wNNN` in its description when it comes from a request). Merge it
yourself once the `validate` check is green; don't push to `master` directly (w741: 80 of 92 commits
since 2026-09-25 went straight to master with no check run on them). The driver owns the commit,
the push and the merge. A shell call that waits for the run and then merges makes the merge depend on the
conclusion (`[ "$C" = success ] && gh pr merge <n> --merge --match-head-commit <sha>`): w7916 waited for
`status = completed`, printed `failure` and merged #1150 anyway in the same command.
A worker session's PreToolUse hook refuses `gh pr create --base master` (it guards the *game* repo's master); this
repo's default branch is master, so run `gh pr create` without `--base` and put the body in a file (w742).
The same hook refuses `git switch` and `git checkout <branch>` in any clone, a `$TMPDIR` clone too, while the sandbox's
editor runs (w1770). Commit on the clone's checked-out branch and push it under a new name:
`git push origin HEAD:refs/heads/<branch>`, then `gh pr create --head <branch>`; never `git push origin HEAD` or a bare
`git push` from a clone on master (w3111: that put ec77f376 and 46605709 straight on this repo's master; the guard refuses
it since ff-factory#824, and the repo's master has no branch protection); `git merge --ff-only origin/master`
brings it up to date afterwards.

The manifests are UTF-8 with literal em-dashes. `bumpVersion.sh` uses sed, which rewrites only
the matched bytes; never reimplement a version edit by parsing and re-serializing the JSON,
which mangles the encoding.

## 5. Install it here, and tell the user

```sh
sh registerAgents.sh            # in the marketplace checkout: pulls + installs the new version
```

It registers/updates both Claude Code and Codex — whichever CLIs are on the machine.
On a Codex-only host, run `sh registerAgents.sh --codex`, then verify with `codex plugin list` that
the expected plugin and version are registered. A successful script exit without the list check
is not the final registration verdict.

Then tell the user plainly: **open Claude Code sessions must be restarted** to pick up the
change — plugins are discovered only at session start, so the edit is not live in the current
conversation (in Codex, `/reload-plugins` does it without a restart). Other machines get it
when someone runs `registerAgents.sh` there.

## Reporting

Say which plugin changed, the old → new version, and that a restart is needed. If you only
edited the working checkout without bumping/pushing, say so explicitly — a half-published
change looks identical to a working one until someone notices stale behavior.
