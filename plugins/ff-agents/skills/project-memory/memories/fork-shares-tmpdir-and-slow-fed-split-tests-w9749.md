# A fork shares your temp folder; a split test feeds slower than intake (w9749, 2026-12-18)

## A forked or background subagent writes in the parent's `$TMPDIR`

Give every scratch file its owner's name (`ff1_pr_body.md`, `ffu_pr_body.md`, never a shared `pr_body.md`). Tell the
fork which file names it may write. Read a body file back before `gh pr edit --body-file` or `gh pr create`.

Why: on w9749 the FFU-port fork wrote its FFU pull request body to `$TMPDIR/pr_body.md`, the file the parent used for
FF1 PR #4782. The parent edited that file blind with `sed` and pushed the FFU body onto #4782. `pr_evidence.py` caught
it ("no '## Evidence' section") just before the merge.

## A round-robin or split test feeds slower than the outputs take

To prove a building shares items between its outputs, add one item every N heartbeats, with N longer than an output
needs to take another. With one item per heartbeat, a busy connector pushes the item on to the next output and hides the
bias.

Why: w9749's first RED test fed one product per heartbeat, and master's code alternated there.
`CrafterRoundRobinOutputTest` spaces products 10 heartbeats apart (`CraftHeartbeats`), and then master gave 60 of 60
to side 0.
