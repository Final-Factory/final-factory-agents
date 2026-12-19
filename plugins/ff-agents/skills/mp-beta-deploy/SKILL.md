---
name: mp-beta-deploy
description: "LAST-RESORT FALLBACK: the manual M5 build and Steam upload of the multiplayer Mac + Windows players (normally a master version bump through ci-release). Use only when ffbox CI is actually down AND Ben has OK'd a manual build, or Ben asks for a special build that must not come from a master bump. A failed player on ffbox is not \"ffbox down\". Never start it on your own initiative."
---

# Manual M5 build and Steam upload (last-resort fallback)

**Only when Ben asks** (plain English is enough), or ffbox CI is actually down AND Ben OKs a manual build.
A player that fails on ffbox is not "ffbox down": report the job log's reason and fix it there
(`ci-release`). This publishes a build other people download, so never start one on your own initiative; if you
think one is needed, say so and wait. Name the gate that applies in your report.

**Both players are built on the M5, never on BEAST** (Ben, 2026-09-25), except lothsahn's urgent releases
(`ci-release/urgent-release.md`; Ben 2026-12-19).

The procedure, both routes (a `[skip ci]` master bump built with `Editor.ReleaseBuild`, or an editor build of a
pushed commit), the gates, the staging, the upload and the Steam check are in
`../ci-release/references/manual-build.md`. steamcmd login: `steam-upload`. Patch notes: `ci-release/patch-notes.md`.
