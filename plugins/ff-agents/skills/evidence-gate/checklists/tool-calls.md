# Tool calls: after a compaction, and after a failed call

For any agent, an orchestrator, the dispatcher or a worker, right after its conversation is compacted, and after any
tool call that failed. The census behind it is in w7018 (2026-11-22..29): 109 calls failed on a tool's name and 47
Edits did not find their text
([lesson](../lessons/research-the-route-before-you-say-cant.md#call-a-tool-by-the-name-your-tool-list-has-w7018-2026-11-29)).

1. **The name comes from your tool list.** Write `mcp__sandboxes__<tool>` or `mcp__machine__<tool>` in full, even
   where the summary, the brief or memory writes it bare. Built-ins (`Read`, `Bash`, `ToolSearch`) never take a
   prefix and are case-sensitive.
2. **Load a deferred tool first.** For a tool listed as deferred (`Monitor` and `TaskStop` included), call
   `ToolSearch` with `select:<name>` before its first call.
3. **Grep and Glob only where listed.** If your tool list has no `Grep` or `Glob`, use `grep` and `find` in the
   shell.
4. **"No such tool available" means look the name up.** Find the right name with `ToolSearch` and call that. Never
   repeat the same name.
5. **Copy an Edit's `old_string` from a Read of those lines in this turn.** Avoid backslash spans, and match the
   file's tabs and line endings. After "String to replace not found", Read again
   ([lesson](../lessons/research-the-route-before-you-say-cant.md#edit-copy-old_string-from-a-fresh-read-w7018-2026-11-29)).
6. **A schema error names the field.** Read the field's description for its limit (a title of at most 120
   characters, a question of at most 300) and fix that field. Don't resend the call as it was.
7. **A shell call that pushes, merges or commits fails closed when it is in the wrong checkout** (w7916, after
   w7626). Any time, not only after a compaction: the `eval "$(ffu-slot take|where ...)"` line stands alone, never
   piped (`| tail` runs it in a subshell and drops `FFU_DIR`); quiet it inside the `$(...)` (`2>/dev/null`); `cd` as
   `cd "${FFU_DIR:?no ffu slot}" || exit 1`, since `cd ""` succeeds
   ([lesson](../lessons/research-the-route-before-you-say-cant.md#never-pipe-an-eval-that-sets-your-shells-variables-and-guard-every-cd-into-one-w7916-after-w7626-2026-12-03)).
8. **A command or script that calls GitHub makes one call at a time** (w9813). Any time: no thread or process pool,
   asyncio, `Promise.all`, `xargs -P` or `gh ... &` in a loop around `gh` or `api.github.com`; run history and jobs come
   from `ff-runs -R <owner/repo> -L 400 --jobs`. One burst refuses every worker's and the portal's GitHub calls,
   merges included, for minutes
   ([lesson](../lessons/clean-up-after-yourself.md#github-is-shared-too-one-call-at-a-time-run-history-through-ff-runs-w9813-2026-12-18)).
