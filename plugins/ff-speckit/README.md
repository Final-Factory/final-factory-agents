# ff-speckit

Final Factory's copy of the Spec Kit commands as skills. Where it differs from upstream Spec Kit:

- **No hook dispatch** (w8914, 2026-12-08). Upstream's "Pre-Execution Checks" and "Post-Execution
  Hooks" sections read `.specify/extensions.yml` and run the hooks it enables. None is enabled in any
  Final-Factory repo (the game's two are `enabled: false` since 2026-07-16; ffu, ff-factory, ffbox,
  LensScout and finalfactory-agent-kit have none), so each skill now carries a one-line `## Hooks`
  note instead (about 27 KB less across the nine skills). Before you enable a hook, copy the
  dispatch sections back from upstream; a re-sync from upstream brings them back by itself.
- **No person at the terminal.** speckit-implement goes past an incomplete checklist unless an item
  blocks, and speckit-clarify and speckit-specify settle questions by research first and ask the rest
  on one card (`mcp__machine__waiting_on_person`), since FF Factory workers cannot ask in chat.
