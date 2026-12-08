---
name: feedback-delete-your-own-build-output
description: "Ben 2026-11-08 (w3686): put builds and scratch in $TMPDIR and delete the big ones yourself before DONE or a long wait (rm -rf with every path written out asks nobody); the daemon sweeps the rest. Still true: output that is not in $TMPDIR and not attributed (request id or commit sha in the folder name) is only listed by FF Factory, never removed."
---

# Build output: in $TMPDIR, the big things deleted before DONE (Ben w459; lothsahn w913; Ben w3686)

**Rule now.** Build player builds, bench and feel runs, recordings and screenshot sets under `$TMPDIR`. Delete the big ones
once done with them and before DONE or a long wait, with a plain `rm -rf "$TMPDIR/<name>"` (Windows: `rd /s /q`), every
path written out; the daemon sweeps the rest when your process ends ([clean up after yourself](../../evidence-gate/lessons/clean-up-after-yourself.md)).
Keep only the proofs your report links, in `specs/<NNN>/proofs/` or the review folder. A build that must live in a sandbox's
`Builds/` is named `Builds/w<id>-<what>` or `Builds/<sha>-win` so the daily pass can attribute it.

**History.** 2026-10-05 (w459): disk filled with nobody's builds; Ben: "please just update the harness to do this cleanup
regularly so i dont have to keep telling you". That became a daily pass (FF Factory `server/staleOutput.ts`) plus a rule that
workers delete their own output when their PR merges. 2026-10-10 (w913): "Random clean up commands take a lot of approvals"
(lothsahn), so the worker half was removed: the harness does it at the end of the session, and a delete under `$TMPDIR`
needs no approval. 2026-11-08 (w3686): FFU work had left about 166 GB on V:; Ben: "Please address this problem
with a harness update so you're cleaning up after yourself", so workers delete their big output again, by explicit
path under `$TMPDIR` (which asks nobody, settling w913's worry). Related: [[m3-scratch-sweep-refused-delete-named-roots]] (delete by name, never a wildcard sweep, when a
clean-up request has to delete on a Mac over ssh).
