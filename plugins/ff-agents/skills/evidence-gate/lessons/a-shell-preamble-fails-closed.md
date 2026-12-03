# A shell preamble fails closed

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
