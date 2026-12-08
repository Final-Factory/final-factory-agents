# final-factory-agents

Claude Code **plugin marketplace** for Final Factory. Skills, subagent roles, and project
memory live here — NOT in the game repo — so one checkout serves every clone, worktree, and
branch of FinalFactory. See README.md for install instructions.

## Layout

```
.claude-plugin/marketplace.json     Claude Code marketplace — 3 entries, each with a version
.agents/plugins/marketplace.json    Codex marketplace — same 3 plugins, NO versions here
plugins/<name>/
  .claude-plugin/plugin.json        Claude plugin manifest — name + version
  .codex-plugin/plugin.json         Codex plugin manifest — name + version + skills globs
  skills/<skill>/SKILL.md           SHARED by both tools. YAML frontmatter: name + description
                                    Supporting files sit beside it, executables included:
                                    ff-discord/skills/discord-cli/ holds the ffdiscord CLI,
                                    the Gateway listener, their offline tests, and bin/ (the
                                    PATH launcher registerAgents.sh installs). Keep runnable
                                    tooling UNDER skills/ — the Codex manifest globs ./skills/
                                    and would not package a sibling directory.
  agents/<role>.md                  Claude Code ONLY — Codex plugins cannot carry subagent roles
bumpVersion.sh                      the ONLY sanctioned way to change a version — updates all
                                    three manifests at once; --check audits for drift
registerAgents.sh                   idempotent per-machine bootstrap for BOTH Claude Code and
                                    Codex (marketplace add + install, for whichever CLIs are on
                                    PATH); installs ff-agents + ff-speckit by default, --plugin
                                    NAME (repeatable / comma-separated) adds others and
                                    --remove --plugin NAME drops one — both edit the remembered
                                    set in ~/.claude/final-factory-agents-plugins so later bare
                                    runs keep it accurate; --claude / --codex to limit it to
                                    one, --reinstall (remove + re-add, for a stale clone),
                                    --remove (whole marketplace + forget the set), --help;
                                    a plugin removal also deletes its cache copy, since
                                    'claude plugin uninstall' only unregisters and would
                                    leave the skills on disk;
                                    also records this checkout's path to
                                    ~/.claude/final-factory-agents-checkout so publish-skills
                                    can find it on any machine, wherever it was cloned
                                    (never a clone in a temp folder, w2655; --marker-only
                                    records it and stops; test: scripts/test_register_agents.py)
```

Plugins: `ff-agents` (core roles + skills, incl. `project-memory` and `watch-video`, whose
`watch_video` and `record_clip`
launchers registerAgents.sh also puts in `~/.local/bin`), `ff-speckit`
(speckit-* skills), `ff-discord` (Discord roles + skills, plus the `ffdiscord` CLI itself in
the `discord-cli` skill; installing the plugin puts an `ffdiscord` launcher in `~/.local/bin`,
so skills and roles invoke it by name rather than by a versioned cache path).

## Updating skills — the publish workflow

Installed plugins are served from a **cache copy** under
`~/.claude/plugins/cache/final-factory-agents/<plugin>/<version>/`, NOT from this working
copy, and the cache refreshes **only on a version change**. Editing a file here does
nothing to live sessions until you publish:

1. Edit skills/agents under `plugins/<plugin>/`.
2. Bump the version with **`sh bumpVersion.sh <plugin> [patch|minor|major]`** — never by hand.
   It updates all three files that record a version (`.claude-plugin/plugin.json`,
   `.codex-plugin/plugin.json`, and the plugin's entry in `.claude-plugin/marketplace.json`)
   and verifies they agree. `sh bumpVersion.sh --check` audits every plugin and exits 1 on
   drift — run it before committing.

   (`.agents/plugins/marketplace.json` carries no versions — nothing to bump there.)
3. Commit on a branch, open a pull request into `master` and merge it yourself once the
   `validate` check is green; never push to `master` directly (w741: 80 of 92 commits since
   2026-09-25 went straight to master with no check run). publish-skills has the details.
4. On each machine: `sh registerAgents.sh` — it pulls the marketplace and updates the plugins
   for both Claude Code and Codex. (By hand that is
   `claude plugin marketplace update final-factory-agents` — the git pull — then
   `claude plugin update <plugin>@final-factory-agents`; for Codex,
   `codex plugin marketplace upgrade final-factory-agents`.)
5. Restart open sessions — plugins are discovered at session start only. Codex has
   `/reload-plugins`, which does it without a restart.

Forgetting step 2 is the classic failure: `claude plugin update` reports "already at the
latest version" and silently serves the old content. No version bump = no publish.

The `publish-skills` skill in `ff-agents` carries this same workflow, so a Claude session in
ANY repo (the game repo included, where skills no longer exist locally) knows to come here
and how to publish. Keep the two in sync when the workflow changes.

## Adding a skill

Create `plugins/<plugin>/skills/<name>/SKILL.md` with `name:` and `description:` frontmatter
(supporting files live next to it in the same directory), then follow the publish workflow.
New durable project lessons go in `plugins/ff-agents/skills/project-memory/` — one file under
`memories/`, one index line in its SKILL.md or the matching `index-<area>.md` — not in the machine-local
`~/.claude/projects/*/memory/` dirs, which never propagate. Working rules (how to decide, verify and
report, learned from a miss) go in `plugins/ff-agents/skills/evidence-gate/lessons/` with one index
line in that skill's SKILL.md and the checklist line or tool check that would have caught the miss.

## Adding a plugin

Create `plugins/<name>/.claude-plugin/plugin.json`, add a matching entry (same name, same
version) to `.claude-plugin/marketplace.json`, and add the plugin to the `DEFAULT_PLUGINS` line
in `registerAgents.sh` if every machine should install it. If it is opt-in instead, leave it out
— users add it per run with `sh registerAgents.sh --plugin <name>` — and list it under
"Optional extras" in the script's `usage()` and in the README.

## Codex support

Codex has its own plugin marketplace with the SAME `skills/<name>/SKILL.md` layout, so both
tools read one shared `skills/` tree — no duplication, no symlink bridge (the old
`.agents/skills/` bridge in the game repo is retired; it never worked on Windows anyway).
Codex install is handled by `registerAgents.sh` alongside Claude Code — it drives the
`codex plugin` CLI (`marketplace add|upgrade|remove`, `plugin add|list|remove`), which landed
around Codex v0.121. On an older build that CLI is missing; the script detects that and prints
the in-session equivalents instead: `/plugin marketplace add Final-Factory/final-factory-agents`,
`/plugin install ff-agents@final-factory-agents`, `/reload-plugins`.

Note that Codex ALSO auto-discovers `.agents/plugins/marketplace.json` when a session starts
inside this checkout — that is separate from the registration the script performs, which is
what every other repo on the machine sees.

Two runtime-format asymmetries to keep in mind when editing:

- **Plugin-packaged subagent roles are Claude-only.** Codex plugins carry skills, MCP servers,
  app connectors, and hooks — not agents. Codex's matching role adapters stay repo-local in the
  game repo's `.codex/agents/*.toml`; this is an unavoidable runtime adapter, not a second skill
  source.
- **Shared skill bodies stay runtime-neutral.** When a skill requests a role, Codex uses the
  matching repo-local role where available and otherwise performs that leg inline. Never fork a
  skill body per tool.

The Codex path was live-verified on macOS with `codex-cli 0.145.0` on 2026-08-02: marketplace
registration, default-plugin installation, an idempotent update run, and fresh-session exposure of
the namespaced skills all passed. Keep testing other Codex versions and platforms as they come online.

## Gotchas

- `marketplace.json` and `plugin.json` are UTF-8 with literal em-dashes; edit them with
  Edit/Write, not scripted re-serialization that can mangle the encoding.
- Machine registration is once per machine (`sh registerAgents.sh`), user scope — never
  per project. The marketplace is registered from GitHub (`Final-Factory/final-factory-agents`),
  so the machine needs git read access to the repo; each tool keeps its own clone
  (`~/.claude/plugins/marketplaces/`, `~/.codex/`) — this working copy is NOT what live
  sessions read.
- The game repo may still carry legacy copies of these skills in `.claude/skills/` on some
  branches; those shadow the plugin for bare `/name` invocations until removed there.

## ffbox

The build-server harness is no longer here. It moved to its own repo,
[Final-Factory/ffbox](https://github.com/Final-Factory/ffbox), on 2026-09-22, with its history and its `ffbox/`, `design/` and
`docs/` paths unchanged. The config rules that used to be in this section (`ffbox/config.md` is
the settings reference, and a config-shape change edits it in the same commit) are in that repo's
CLAUDE.md now.

A box still needs this repo: the containers read their skills from `plugins/`, and ffbox's
`setup.sh` runs `registerAgents.sh` from here. It finds this checkout through the path
`registerAgents.sh` records in `~/.claude/final-factory-agents-checkout`, and its updater
fast-forwards it. So a plugin version bump pushed here still reaches the box on its own.
Durable ffbox lessons still go in `project-memory` here.
