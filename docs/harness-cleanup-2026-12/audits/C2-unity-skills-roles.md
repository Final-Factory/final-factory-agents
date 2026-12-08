# C2: game (Unity) skills and subagent roles

The audit covers the clone `V:\ffw\sandboxes\agent-work\agent9\final-factory-agents` at 05152f46, under `plugins/ff-agents/`. It looks at:
- the skills unity-ui, editor-ops, ci-release, project-memory, watch-video, playtest, drive-game, determinism-audit, deep-think, honest-coop-play and mp-beta-deploy;
- the roles in `agents/*.md`;
- where these repeat the game repo's `CLAUDE.md` (agent9 game, HEAD 63b4bf857, 2026-12-08).

The game checkout is sparse, so game paths were checked with `git ls-tree` and `git show HEAD:<path>`. No repo file was edited.

Each finding carries one of three labels:
- **measured**: I counted it with wc, grep or git in this audit.
- **sourced**: it rests on a cited commit, w-id, owner quote or doc line.
- **guess**: it is my judgment.

Token counts are bytes/4. The finding ids are:
- AG: agent roles
- DT: deep-think
- HC: honest-coop-play
- XR: cross-file
- UI: unity-ui
- EO: editor-ops
- CR: ci-release
- MP: mp-beta-deploy
- X: CLAUDE.md
- PM: project-memory
- WV: watch-video
- PT: playtest
- DG: drive-game
- DA: determinism-audit

Sections 2b to 2e come from the per-skill passes. Each has its own size detail, its findings, a target structure and a top-5 list. Section 4 ranks the top 10 across all of them.

## 1. Size table (measured)

### 1a. What loads every session

| Item | Bytes | ~Tokens | Loads |
|---|---:|---:|---|
| Game `CLAUDE.md` (AGENTS.md is a symlink to it) | 33,956 | 8,489 | every session |
| - of which Delegation agents, lines 111-158 | 4,122 | 1,031 | every session |
| - of which Build & Test, lines 160-253 | 9,030 | 2,258 | every session |
| All ff-agents skill descriptions (the skill listing) | 14,669 | 3,667 | every session |
| - of which the 11 skills in this audit | 5,651 | 1,413 | every session |
| - ci-release 838, determinism-audit 627, playtest 588, honest-coop 515, unity-ui 514, project-memory 494, editor-ops 471, watch-video 445, mp-beta 419, drive-game 416, deep-think 324 | | | |
| All ff-agents agent descriptions | 4,143 | 1,036 | every session |

### 1b. What loads on skill invoke or on demand

| Skill | SKILL.md bytes | ~Tokens on invoke | All .md in the skill dir | ~Tokens on demand | Files |
|---|---:|---:|---:|---:|---:|
| unity-ui | 135,110 | 33,778 | 224,786 | 56,197 | 64 |
| (evidence-gate `checklists/ui.md`, read at every UI task) | 76,858 | 19,215 | | | |
| editor-ops | 77,952 | 19,488 | 120,660 | 30,165 | 5 |
| ci-release | 55,919 | 13,980 | 119,894 | 29,974 | 5 |
| project-memory | 47,651 | 11,913 | 1,300,790 | 325,198 | 344 |
| watch-video | 45,541 | 11,385 | 45,541 | 11,385 | 9 |
| playtest | 44,351 | 11,088 | 44,351 | 11,088 | 1 |
| drive-game | 35,523 | 8,881 | 101,040 | 25,260 | 6 |
| determinism-audit | 24,221 | 6,055 | 208,977 (gotchas.md about 185 KB) | 52,244 | 2 |
| mp-beta-deploy | 18,086 | 4,522 | 18,086 | 4,522 | 1 |
| honest-coop-play | 16,795 | 4,199 | 34,290 | 8,573 | 18 |
| deep-think | 7,506 | 1,877 | 7,506 | 1,877 | 1 |
| **Sum of the 11 SKILL.md files** | **508,655** | **127,164** | | | |

Notes on the project-memory row:
- The description says to consult it "at the start and end of every" development task, so SKILL.md loads on nearly every dev task, not only on invoke.
- Indexes plus one memory read come to about 12-24K tokens per task (PM-01).

### 1c. Agent roles (each body loads when that role is spawned)

| Role | Bytes | Model / effort | Description bytes (every session) |
|---|---:|---|---:|
| ui-critic | 13,482 | opus / high | 431 |
| build-verifier | 5,097 | sonnet / medium | 411 |
| deep-thinker | 4,501 | opus / xhigh | 512 |
| implementor-sonnet | 4,236 | sonnet / high | 425 |
| game-driver | 4,038 | sonnet / medium | 467 |
| code-analyst | 3,518 | opus / high | 500 |
| implementor | 3,452 | sonnet / high | 453 |
| mech-executor | 1,933 | sonnet / medium | 351 |
| Explore | 1,101 | haiku-5-5 / low | 353 |
| scout | 643 | haiku-5-5 / low | 240 |
| **Total** | **42,001** | | **4,143** |

### 1d. Estimated sizes after the target structures in section 3 (guess)

| Skill | SKILL.md now | SKILL.md after | Load at task start now | Load at task start after |
|---|---:|---:|---:|---:|
| unity-ui (with ui.md) | 135 KB + 77 KB | about 14 KB + about 25 KB | 212 KB | about 39 KB |
| editor-ops | 78 KB | about 14 KB | 78 KB | about 14 KB |
| ci-release | 56 KB | about 13 KB | 56 KB | about 13 KB |
| project-memory | 47.7 KB | about 5 KB | 47.7 KB, plus indexes 115 KB read in part | about 5 KB, plus indexes about 45 KB read in part |
| watch-video, playtest, drive-game, determinism-audit | 149.6 KB | about 47 KB | per skill | per skill |
| mp-beta-deploy | 18 KB | about 1.5 KB stub, rest in ci-release `references/manual-build.md` | 18 KB | about 1.5 KB |
| honest-coop-play | 16.8 KB | about 10 KB | 16.8 KB | about 10 KB |
| deep-think | 7.5 KB | about 4.5 KB | 7.5 KB | about 4.5 KB |
| ui-critic role | 13.5 KB | about 6 KB | per spawn | per spawn |
| **11 SKILL.md total** | **509 KB** | **about 110 KB** | | |

## 2. Findings

Each finding gives:
- **cat**: the category code from the brief.
- **Action**: what to do with the text.
- **Incident**: the incident it rests on.
- **OWNER**: whether an owner rule is involved.
- **Label**: measured, sourced or guess.
- **Risk**: low, med or high.
- **Measure before cutting**: what to run first, given for higher-risk items.

### 2a. Agent roles, deep-think, honest-coop-play and cross-file findings

The question was whether mandatory delegation (M1), as the post defines it, appears in the roles. Findings:
- No role body orders the driver to spawn anything.
- The mandates sit in five other places:
  - CLAUDE.md:129-133, lothsahn w2010 (AG-07).
  - The ui-critic description, "Run a NEW one ... after each fix" (AG-17, UI-13).
  - honest-coop-play step 6, three agents. This is Ben's goal, so it is kept (HC-04).
  - The editor-ops/playtest/determinism-audit banner "Multi-machine orchestration is the default" (EO-01, PT-01, DA-01).
  - One delegation line in the scout description that contradicts CLAUDE.md (AG-04).
- Model and effort choices follow the post. Judgment runs on Opus (code-analyst and ui-critic at high, deep-thinker at xhigh). Implementation and driving run on Sonnet. Lookups run on Haiku at low effort.
- build-verifier says outright that it is "not after every edit and never as a second opinion". CLAUDE.md:151-152 says "Don't spawn a subagent to double-check your own reasoning". Both are the post's V2 advice already in place: KEEP.

| id | file:line | quote (20 words or fewer) | cat | Action | Incident | OWNER | Label | Risk | Measure before cutting |
|---|---|---|---|---|---|---|---|---|---|
| AG-01 | agents/build-verifier.md:35, against implementor.md:38, implementor-sonnet.md:52, game CLAUDE.md:179-180, editor-ops SKILL.md:554 | "NEVER use `read_console` for the compile verdict (it returns stale/empty buffers during domain-reload churn)" vs "check `read_console` for `error CS`" | C1, D1 | REWRITE: state one compile-verdict rule once, in editor-ops (Editor.log grep, or read_console with filterText per editor-ops:615), and make the other four lines point to it | the stale-buffer behaviour in build-verifier (no w-id); the editor-ops:615 caveat that read_console returns from the start of its buffer | none | measured (the five texts); sourced (the caveat) | med | Plant 3 compile errors and compare the verdict from `read_console` (filterText "error CS") with the Editor.log grep, both right after refresh_unity |
| AG-02 | agents/build-verifier.md:37-46 | "Require Burst enabled and idle BEFORE any run. With Burst off, jobs run managed" | V1, hard guard exists | SIMPLIFY: the pref is now set by BurstPrefGuard.cs and BurstPrefGuardTest (w5270), so drop the read-and-set steps and keep the async-compile drain poll and the `BC` grep | the 10x managed slowdown and the 180 s watchdog; lothsahn "test runs keep Burst on" (w5270) | lothsahn rule, meaning kept by code | sourced | low | none |
| AG-03 | agents/build-verifier.md:3 | "Delegate on request when the output would bloat the driver's context, not after every edit and never as a second opinion" | (anti-V2) | KEEP | the CLAUDE.md:151-152 policy | Ben 2026-09-29 | sourced | low | none |
| AG-04 | agents/scout.md:3, against game CLAUDE.md:123 | "Delegate focused investigations here instead of searching inline so the main context stays lean" | M1, C1 | REWRITE as "for a lookup you expect to need five or more reads; do single lookups yourself" so it matches CLAUDE.md. The post measured mandated delegation at +55% cost | w1478: 11.8% of worker calls sat in long lookup runs, which supports delegating broad sweeps only | the rewrite brings the line into line with Ben 2026-09-29 | sourced | low | none |
| AG-05 | agents/scout.md and agents/Explore.md | "Cheap read-only single-answer lookups ... Haiku-tier" / "Read-only codebase search ... on Haiku" | T1 | MERGE scout into Explore: same model, same effort, same tools, same job. Saves 240 B every session and one choice for the driver. ff-discord:scout is a separate plugin; leave it | none found for keeping two | none | measured (frontmatter) | low | none |
| AG-06 | agents/implementor.md:14-19, implementor-sonnet.md:16-31, mech-executor.md:11-13, CLAUDE.md:134-140 | "Both implementors run Sonnet 5.5 at `high` since 2026-10-08" | D1, M1 (fixed roles) | Choose one: (1) MERGE into one Sonnet implementor whose body carries the surface hand-back list; or (2) keep two roles but keep the guardrail text only in the role files, cutting the CLAUDE.md:134-140 copy to one line | 2026-09-29 A/B: Sonnet "rarely opened the crown-jewel file" under the guardrails (the guardrails stay either way) | "Pick the implementor by surface" is Ben's policy: OWNER-RULE if merged | sourced | med | Run 6 past tasks (3 sim, 3 UI) through the merged role and count crown-jewel file opens, compile failures and escalations against the current pair |
| AG-07 | game CLAUDE.md:129-133 | "hands small, well-specified implementation pieces to Sonnet ... even when you could do it in a few calls" | M1 | KEEP for now and ask lothsahn. His quote says agents "should be **encouraged**" to launch a Sonnet implementor; the rule hardens that into "even when you could do it in a few calls". Rewording to "encouraged when the piece is well specified" keeps his meaning without the mandate | lothsahn w2010 (a cost wish: Sonnet is cheaper than Opus); no miss recorded | **OWNER-RULE** (lothsahn 2026-10-24) | sourced | med | Do 10 small jobs (under 5 calls each) inline on Opus and 10 via implementor-sonnet; compare total tokens, dollars and wall-clock, including the review of each diff |
| AG-08 | agents/implementor-sonnet.md:38-39 | "The A/B that created this role failed to compile twice on exactly this: a guessed overload and a missing `using`" | (rule with incident) | KEEP | the 2026-09-29 A/B | none | sourced | low | none |
| AG-09 | agents/implementor-sonnet.md:58 | "If you cannot get a clean compile after two fix rounds, stop and report" | (retry cap) | KEEP: matches the post's "limit retries" | the same A/B | none | sourced | low | none |
| AG-10 | agents/deep-thinker.md:3; deep-think SKILL.md:3 | "a fresh, unanchored context one effort level above the driver" | C1 | REWRITE as "at xhigh". The driver runs at medium (Agent-Delegation.md, lothsahn w2000), and medium to xhigh is two levels | w2000 | none | sourced | low | none |
| AG-11 | agents/deep-thinker.md:24 | "## Non-negotiable rules" | B1 | SIMPLIFY the heading to "Rules" | none found | none | guess | low | none |
| AG-12 | agents/deep-thinker.md:31-33 | "in one session the parent's own measurement was taken in the wrong configuration" | O1, L1 | SIMPLIFY to the rule: "re-measure any number in the brief in the configuration it claims" | one session, no id given | none | sourced (text); guess (value) | low | none |
| AG-13 | agents/deep-thinker.md:37 | "Agreement that merely confirms the brief is close to worthless" | R1 | REWRITE as "If you agree, say so and name what you checked". The current line can push toward contrarian answers | none found | none | guess | low | none |
| AG-14 | agents/game-driver.md:20 | "≤600 Step() calls per execute_code call" | hard limit | KEEP | the 2,800 and 3,000-step bridge wedges recorded in drive-game | none | sourced | low | none |
| AG-15 | agents/game-driver.md:48 | "End EVERY leg that used `ffauto:pointer.*` with `ffauto:pointer.clear`" | (rule with incident) | KEEP: the static pointer override survives play mode | the stuck pointer override (drive-game) | none | sourced | low | none |
| AG-16 | agents/game-driver.md:42 | pointer to drive-game "Screenshots — THE canonical recipe" | D1 (pointer) | KEEP: the target exists at drive-game SKILL.md:295 | n/a | none | measured | low | none |
| AG-17 | agents/ui-critic.md:3 (description) | "Run a NEW one on the ui_look.py pack before any UI still reaches a person and after each fix" | V2, M1 | Keep the fresh critic: the w1399 trial named Ben's defect on 4 of 4 screens. SIMPLIFY "after each fix" to "re-run only on stills whose pixels changed". See UI-13 | w1399 | **OWNER-RULE** (Ben 2026-10-16 design gate) | sourced | high | Re-run a fresh critic on 5 past stills that were not changed by the fix; if its findings never add anything, the re-run on unchanged stills is waste |
| AG-18 | agents/ui-critic.md:11-13, 41-46, 51-53, 57-68, 86-96 (13,482 B) | owner quotes from Ben 2026-10-16, w1761, w1386/w1429, w2150, w3344, lothsahn w4504, w4341, w2204, w2209, w3243 | O1, D1 (with unity-ui design-rubric.md) | SIMPLIFY to about 6 KB: keep each owner quote verbatim once, and move the incident narration to design-rubric.md, which the critic already reads | the listed w-ids | **OWNER-RULE** (quotes kept verbatim) | sourced | med | Grade the w1399 still set with the old and the new role; the same defects must be named |
| AG-19 | agents/mech-executor.md:18 | "Do not run tests or claim verification unless asked; the caller verifies" | (anti-V1) | KEEP | n/a | none | sourced | low | none |
| AG-20 | agents/Explore.md, code-analyst.md | lean role bodies (1.1 KB and 3.5 KB) | n/a | KEEP; the w3627 "writes no files" line rests on an incident | w3627 | none | measured | low | none |
| DT-01 | skills/deep-think/SKILL.md:107 | "Think at the configured effort (Codex: xhigh; Claude Code: high)." | C1, R1 | CUT: the role frontmatter sets effort (xhigh), and lines 3 and 91 say xhigh | none | none | measured | low | none |
| DT-02 | skills/deep-think/SKILL.md:63-71 and 127-129 | "Always include these instructions to the agent" | D1 (deep-thinker.md:26-41; repeated three times) | CUT from the brief template; the role body already carries them. Keep them in the Codex template only if the Codex role lacks them | none | none | measured | low | none |
| DT-03 | skills/deep-think/SKILL.md:61 | "Re-read it before sending." | V1 | CUT | none found | none | guess | low | none |
| DT-04 | skills/deep-think/SKILL.md:87 | "Direct children only, max four active threads." | D1 (CLAUDE.md:151) | CUT and point to CLAUDE.md | n/a | Ben policy, kept in CLAUDE.md | measured | low | none |
| DT-05 | skills/deep-think/SKILL.md:77-80, 134-136 | "verify before relaying" | D1 (CLAUDE.md:93-95, "Don't assert ... from an unverified subagent summary") | SIMPLIFY to one line | Ben 2026-07-24 | Ben, kept | sourced | low | none |
| DT-06 | skills/deep-think/SKILL.md:25-61 | ground-vs-anchor brief discipline | (durable how-to) | KEEP | the wrong-configuration session in deep-thinker.md:31-33 | none | sourced | low | none |
| HC-01 | skills/honest-coop-play/SKILL.md:3 (515 B, every session) | "Ben's standing goal (2026-09-22) that Claude beats the game with NO cheats" | O1, S1 | SIMPLIFY the description to about 200 B and mark the lane as paused. specs/074 plan.md's newest handoff (2026-09-26) says "HONEST GAME PAUSED for human testing (Ben)" | 074 plan.md | **OWNER-RULE** (the goal stays; only the wording shrinks) | measured | low | none |
| HC-02 | skills/honest-coop-play/SKILL.md:74, against 116 and 136 | "`C:/Users/rydin/ff-worker` is the legacy lab — don't add to it" vs deploy `ahttp.py` there | C1 | REWRITE: pick the BEAST lab dir and use it in all three places | w7344 edits (2a2c2843, 2026-11-30) left both versions | none | measured | low | none |
| HC-03 | skills/honest-coop-play/SKILL.md:123-127 and 164 | "(direct children, ...)" vs "Since w7344 the M3 and BEAST agents cannot be children" | C1, L1 | REWRITE step 6 and resume step 4 in the post-w7344 shape: the host is a child, and M3 and BEAST are paired workers (`request_pair`, `message_pair`) | w7344 (ssh refused from a worker) | goal is **OWNER-RULE**; the mechanics are not | sourced | med | Dry-run the resume steps on one machine pair before the next sitting |
| HC-04 | skills/honest-coop-play/SKILL.md:123 | "Agents — three, one per machine" | M1 (fixed roles) | KEEP: this is the goal's definition, not a delegation choice | Ben 2026-09-22 | **OWNER-RULE** | sourced | low | none |
| HC-05 | skills/honest-coop-play/SKILL.md:125 | "The driver does not play; it watches, adjudicates findings and owns fixes." | P1 | KEEP: it follows from "a distinct agent playing on each machine" | Ben 2026-09-22 | owner goal | guess | low | none |
| HC-06 | skills/honest-coop-play/SKILL.md:194-196 | "Players older than dcdea8adf must not be used" | L1 | SIMPLIFY to "use a player built from current master". T147 (3f3b7a4a3) and T148 (dcdea8adf) are long merged | T147, T148 | none | sourced | low | none |
| HC-07 | skills/honest-coop-play/SKILL.md:81-85 | EntitySubScene reimport trap | D1 (editor-ops, mp-beta-deploy, memories a-new-item-needs-a-fresh-bake and build-report-success-with-errors) | MERGE: keep it once in an editor-ops reference and point here | the empty-subscene player builds | none | measured (grep) | low | none |
| HC-08 | skills/honest-coop-play/SKILL.md:72-74 | BEAST work runs in an ffsb sandbox | D1 (CLAUDE.md:327, a memory) | SIMPLIFY to one line | CLAUDE.md:327 | none | measured | low | none |
| HC-09 | skills/honest-coop-play/SKILL.md:102-105 | slot pool | D1 (CLAUDE.md slot pool; 5 copies across skills, see part D) | SIMPLIFY to a pointer | Ben 2026-09-29 | Ben, kept in CLAUDE.md | measured | low | none |
| HC-10 | skills/honest-coop-play/SKILL.md:107-113 | schtasks re-fire trap | (rule with incident) | KEEP | h8, 2026-09-26 | none | sourced | low | none |
| HC-11 | skills/honest-coop-play/SKILL.md:171-199; references/brief-host.md:29 | "Agent hygiene learned in h2", "Traps already paid for"; hotbar coordinates | (durable game facts) | KEEP the hygiene; move game mechanics (hotbar x/y, armed abilities, mkbp recipe) to docs/HowToPlay.md, which the briefs already make the players read | h2-h8 | none | sourced | low | none |
| HC-12 | references/brief-host.md:16-17 | "LOOK at it with the Read tool — about every 10 minutes and before/after big builds" | V1 | KEEP: in honest play, looking at the game is the work itself, not a re-check | h4 windowed players | owner goal | guess | low | none |
| XR-01 | game CLAUDE.md:111-158 (4,122 B, every session) | role list with model and effort per role | D1 (Documentation/Agent-Delegation.md; agent frontmatter and descriptions) | SIMPLIFY to the policy bullets (delegate for scale; never-delegate list; crown jewels; at most 4 direct children; no second-opinion subagent; w2010 as decided) and point to Agent-Delegation.md for models. Saves about 2 KB every session | n/a | Ben and lothsahn policies kept verbatim | measured | low | none |
| XR-02 | game CLAUDE.md:160-253 (9,030 B, every session) | Build & Test | D1 (editor-ops) | See X-01 in part B: shrink to about 2.5 KB, keeping the owner lines (lothsahn w546 and w4735 on tests; Ben 2026-09-29 video; Ben w894 move-only) | listed | **OWNER-RULE** lines kept verbatim | measured | med | See X-01 |
| XR-03 | the editor-ops, playtest and determinism-audit banners; codex-fleet.md:9 | "Multi-machine orchestration is the default" | M1, P1 | See EO-01, PT-01, DA-01: scope it to work that needs remote coverage (live built-player acceptance), as the linked memory says | Ben 2026-09-20 | **OWNER-RULE** | sourced | high | Ask Ben; then count how many recent editor-ops invocations (compile or test only) dispatched remote jobs that found nothing local runs missed |


### 2b. unity-ui (part A)

#### A. unity-ui (plugins/ff-agents/skills/unity-ui) and its duplicates

Scope: the unity-ui SKILL.md and its five .md references, plus the places that repeat them: evidence-gate `checklists/ui.md` and the game repo's CLAUDE.md. I opened the scripts only to confirm that a rule is enforced in code. I did not edit any repo file.

## 1. Sizes

| File | Bytes | ~Tokens | When loaded |
|---|---:|---:|---|
| unity-ui/SKILL.md (1001 lines) | 135,110 | 33.8k | On skill invoke. Game CLAUDE.md:216 tells every UI task to load it. |
| evidence-gate/checklists/ui.md (683 lines) | 76,858 | 19.2k | On demand, but CLAUDE.md:216 tells every UI task to load it too. |
| unity-ui/layout-census.md (420) | 35,772 | 8.9k | On demand (census work) |
| unity-ui/ugui-pitfalls.md (256) | 26,204 | 6.6k | On demand |
| unity-ui/design-rubric.md (103) | 9,773 | 2.4k | On demand. Every ui-critic run also reads it. |
| unity-ui/rect-audit.md (159) | 9,435 | 2.4k | On demand (not reviewed in depth; 2 w-ids) |
| unity-ui/critic.md (104) | 8,492 | 2.1k | On demand (each design gate) |
| agents/ui-critic.md | 13,482 | 3.4k | Each critic spawn |
| game CLAUDE.md, UI lines 216-224 | ~1,100 | 0.3k | Every session |

**Measured: a UI task starts by loading SKILL.md plus checklists/ui.md, which is 212 KB or about 53k tokens.** That is before it opens any reference file.

**How SKILL.md splits by section (measured, bytes):**

| Section | Bytes | Share |
|---|---:|---:|
| §1 Know the UI | 2,805 | |
| §2 Write down "right" | 540 | |
| §3 Editor layout check | 4,686 | |
| §4 Verify in a built player | 97,541 | 72% |
| §5 Pixels | 2,475 | |
| §5a Design gate | 6,429 | |
| §5b Rest of the screen | 12,161 | |
| §5c Font size | 764 | |
| §5d Window open lag | 4,278 | |
| Related notes | 607 | |
| §6 Not verified | 228 | |

§4 is 91 bullets, each of them indexed by an incident (32 of the bullet titles read "...traps (wNNN, ...)").

**Durable how-to vs incident log (measured lower bound, plus a guess):**
- 223 of 1001 lines name a wNNN id, and those lines hold 60,111 of 134,109 bytes (44.8%).
- There are 175 unique w-ids.
- Guess: incident narrative (how it happened, measured numbers kept as history, repeated examples) is about 55% of SKILL.md. It is about 35% of checklists/ui.md (149 w-id mentions) and about 30% of layout-census.md and ugui-pitfalls.md.

**Boosters (measured):** none of the six files has a booster written in capitals. SKILL.md has 134 bold spans, mostly as bullet titles, not as effort signals.

**Stale paths (measured):** every game-repo path the skill names exists at game HEAD 63b4bf85 (checked with `git ls-tree`):
- `scripts/deck_audit/ui_check.py`, `quit_save_check.py`, `clip_video.py`, `build_audit_world.py`
- `scripts/nightly/build_player.sh`, `scripts/nightly/ui_layout/hud-pins.json`, `scripts/nightly/ui_layout/hud-clusters.json`
- `specs/w1064-craft-queue-grouping/run_station_tour{,_mac}.sh`, `make_station_tour.py`
- `specs/w895-info-panels/make_tour.py`, `specs/w1145-…`, `specs/w812-german-ui`
- `docs/UI-Style.md`, `docs/UI-Architecture.md`, `docs/ui-style/ref/`
- `Assets/Scripts/Diagnostics/DeckTour.cs`, `scripts/game_data.py`, `scripts/bench/bench_queue.py`, `scripts/nightly/player_slots.py`
- `ValidationScenarios/w1903-reading-hold.ffbp.txt`

So the staleness is in version gates, retired tools and fixed bugs, not in paths.

## 2. Findings

Column key:
- **Cat**: category code.
- **Rests on**: the incident the rule rests on.
- **OWNER**: owner-rule flag.
- **Label**: measured, sourced or guess.
- **Risk**: risk of the change.

| id | file:line | quote (≤20 words) | Cat | Action | Rests on | OWNER | Label | Risk / how to measure first |
|---|---|---|---|---|---|---|---|---|
| UI-01 | SKILL.md:110-695 | "Four traps of a hover-card change (w2272, FinalFactory #2625, Mac development player)." | O1, L1 | REWRITE §4 (97.5 KB) into on-demand `deck-tour.md` (recipe) and `tour-traps.md` (by topic, one line per trap with its wNNN, no story) | each bullet's own wNNN (175 ids) | some bullets (see UI-19, 21) | measured | med: a trap could get lost. Check: script that every w-id in old §4 appears in the new files (175/175). |
| UI-02 | SKILL.md:202, 259-261, 438-443, 505, 556 | "`record` frames ... are stored upside down: encode them with ffmpeg `-vf vflip`" | D1 | MERGE to one line in deck-tour.md: "frames are flipped; `clip_video.py --flip`; look at one frame before publishing" | w819, w4116 (six flipped mp4s), w4120, w4593, w2934 | – | measured (9 "upside" lines, ~8 restatements) | low |
| UI-03 | SKILL.md:165-189, 349, 392, 519-521, 654, 684 | "A tour player that quits writes quit saves into the shared saves folder (w1413)." | D1, O1 | SIMPLIFY to one rule plus one check. The rule: launch from a save copy or a seed. The check: `quit_save_check.py` exits 1. The delete is guard-refused, so its prose becomes one line. | w1413, w2486 (guard), w4021 (#3556 check), w1737 | – | sourced (guard and script exist) | low |
| UI-04 | SKILL.md:175 vs 393, 519, 550, 682; layout-census.md:252 | "give every leg `-ffAutomationRole solo`" vs "`-ffAutomationRole solo` beside `-ffSoloNewGame` hangs on 'Generating map'" | C1 | REWRITE as one flag table by tour kind: saved game, seeded new game, `-ffSoloNewGame` station tour, title screen | w2486, w881, w4162, w3359 | – | sourced (the 8 texts). Whether it still hangs on master: guess | med. Check: one new-game leg with and without the flag on a master player (~2 min each). |
| UI-05 | SKILL.md:389, 487, 562, 564, 681; layout-census.md:239-289; ui.md:235-288 | "pins census needs ... a station selected so Station Info and the building hover card are up" | D1 | MERGE: the pins-census recipe lives once in layout-census.md, and the others point to it | w2938, w3359, w5252 (an hour lost), w1119 (seven tries), w4975 | Ben's pins (hud-pins.json) | measured (repeated in 3 files, ~9 places) | low |
| UI-06 | SKILL.md:644 and 662 | "The tour needs a development player" / "A Deck tour needs a development player (w2344)" | D1 | MERGE into one line in deck-tour.md | w1231, w2344 | – | measured | low |
| UI-07 | SKILL.md (w3827/w1522/w2097/w1568 bullets); ugui-pitfalls.md:249-251 | "`build_player.sh` needs a clean tracked tree (w2929)." | D1, O1 | MERGE into a 3-line "Builds" block in deck-tour.md. These are build rules, not uGUI rules, so take them out of ugui-pitfalls.md. | w5048, w2929, w3156, w3827 | – | sourced | low |
| UI-08 | SKILL.md:367-369 | "`scratch_clone.sh` on a loaded ... filled V: ... `scratch_clone.sh` is retired" | L1 | SIMPLIFY to "build in your sandbox (the harness refuses scratch clones)". The guard enforces it: it refused my own grep that named the file. | w3683, w3682, w3703 | – | measured (hook refusal) | low |
| UI-09 | SKILL.md:8 | "Never search a disk for them: find / walked all of lothsahn's C: ('Stop messing with my c:')" | D1 (system prompt), guard | SIMPLIFY to the `$FF_SKILLS` path line. The quote moves to the owner block. The harness refuses disk-wide scans. | w2012, the lothsahn quote | **OWNER-RULE** (keep the meaning) | sourced | low |
| UI-10 | SKILL.md:121 | "Not beside another worker's timed run (w1750, lothsahn: 'Why is the game player running…')" | D1 | SIMPLIFY to one line. It is also in game CLAUDE.md:247-248 and the system prompt's bench-ticket rule, and code enforces it (the harness refuses an untimed measurement). | w1750 | **OWNER-RULE** | sourced | low |
| UI-11 | SKILL.md:84-108 | "w6808 (FinalFactory #4491) fixed the first two traps on master. On pre-1.0 ... use the workaround" | L1 | MOVE to a `pre-1.0.md` appendix. The master path needs one line. | w6793, w6808, w3181 | – | sourced | low |
| UI-12 | SKILL.md:67-75 | "An editor still and its census must be the same size (w4779)." | guard | SIMPLIFY to one line. ui_look.py:866-873 refuses a census whose screen differs from the still. | w4779 | – | measured (code read) | low |
| UI-13 | SKILL.md:802; critic.md:82-91; ui.md:401-411 | "Fix or answer every broken or ugly finding, then run a new critic on a new pack." | V2 | KEEP the critic as the completion check. SIMPLIFY the re-runs: after a fix round, the new critic gets only the stills that changed, and the 3-round cap stays. | w1399 trial (critic named Ben's defect 4/4; a worker-style fresh look 1/3); w1761 (Ben caught radii after a critic passed); w2102; Ben 2026-10-16 "you make bad UI mistakes constantly" | **OWNER-RULE** (the gate answers Ben's complaint) | sourced | **high**. Before cutting, read past `critic.md` files in review folders and count round 2+ BROKEN or UGLY findings on stills unchanged since round 1. Scope the re-runs only if that count is about 0. |
| UI-14 | design-rubric.md:3-4; ui.md:362-368 (item 27); SKILL.md:741; pr_evidence.py:814-824 | "graded ... by the worker for its `Eye:` line, by a fresh critic ..., and by the orchestrator" | V1, V2 | SIMPLIFY. Keep "open each still at full size and say what it shows" (w2162). Fold the worker's separate 9-question `Eye:` self-grade into the `Critic:` line, which needs a pr_evidence.py change. | w1399 measured that the author's own look ("Looked: yes") missed all 3 rejected screens; the critic is the check that measured well | – | sourced | med. Check: across past UI PRs, how often `Eye:` M>0 while `Critic:` M=0. |
| UI-15 | design-rubric.md:4; ui.md:37, 368, 448 | "The orchestrator relaying the stills checks the same before Ben sees them" | V2 | SIMPLIFY. The orchestrator checks that a `Critic:` line with 0 open is present and opens the stills; it does not run a third rubric grade. | w1399 (an orchestrator passed the 3 screens) | – | sourced | med |
| UI-16 | critic.md:59-61 | "A session started before ff-agents 1.28.0 has no such type yet" | L1 | CUT. `ff-agents:ui-critic` is in this session's own agent list. | none now | – | measured | low |
| UI-17 | ui.md:500 | "a check line from before ff-agents 1.34.330 counted it, so re-run it" | L1 | CUT | w4504 (the version note only) | – | sourced | low |
| UI-18 | ui.md:183-186 vs ui.md:274-277 | "no CI job runs it yet" vs "`ff-pr merge` and the merge-on-green pilot run `pr_evidence.py`" | C1, L1 | REWRITE item 14: `ff-pr merge` runs it, and the last run before the push is without `--brief` | w3258 | – | sourced | low |
| UI-19 | game CLAUDE.md:216-219; ui.md:49-61, 235-296, 428-448; layout-census.md:224-231; SKILL.md:866-892 | "stop moving panels around that I don't ask you to move around" | D1 | MERGE. Keep the quotes once, word for word, in a SKILL.md owner-rules block. The tool recipe (`moves`, `pins`, `options`) goes once in layout-census.md. The other places become one-line pointers. | Ben w894, w895, w722/w723, #1282; w1429 "twelve times" | **OWNER-RULE** (merge only, never cut) | measured (6 places) | low (the meaning is kept) |
| UI-20 | ui.md:290-296 and 49-51; layout-census.md:227-230 | "The four corrections: 'you did more with the overall layout than i wanted…'" | O1 | MERGE. The four quotes are printed 3 times; keep one copy. | same as UI-19 | **OWNER-RULE** | measured | low |
| UI-21 | SKILL.md:617 and §5b; design-rubric.md:59-85; ui.md:337-346, 484-502, 531; critic.md:83-90 | "Think of it in layers. Station UI is a higher layer than tutorial or station info." | D1 | MERGE into one "Not a finding" list in design-rubric.md: layers, child popup, hover, game world, setup. The critic already reads that file. Keep every quote verbatim. | Ben w2150/w1911 (closed PR #2434); lothsahn w4504; lothsahn w2849/w2885; Ben w3344; Ben w961/w1019; Ben w1432; lothsahn w4341 | **OWNER-RULE** | measured (4 files) | low |
| UI-22 | critic.md:1-16; ui.md:388-392; design-rubric.md:6 | "On 2026-10-16 three UI changes reached Ben with 'Looked: yes, every still'" | O1, D1 | SIMPLIFY the "why" to 2 lines with the numbers (critic 4/4, without examples 2/3, a worker-style look 1/3) and point to proof.md | w1399 | – | sourced | low |
| UI-23 | ui.md:388-412 (item 30, ~4.5 KB) | "`ui_look.py pack --after <still>::<census> ... --before <still> --repo …`" | D1 | MERGE. Item 30 becomes the criterion plus a pointer to critic.md. Add the incidents only ui.md holds (w3111 ask named in words.md, w4147 style tokens and mock backdrop, w1546, w1790/w1821) to critic.md. | w3111, w4147, w5744, w4341, w1546 | lothsahn w4341 | sourced | low |
| UI-24 | ui.md:369-380 (item 28) vs layout-census.md:163-183 | "STRETCHED (a sprite drawn 2x or more off its own aspect: the w1386 switch…14.1x)" | D1 | MERGE. The thresholds live in layout-census.md; ui.md keeps one criterion line. | w1386, w1396, w1468 | – | measured | low |
| UI-25 | ui.md:459-483 (item 33) vs design-rubric.md:46-57 (item 9) | "i dont like the differing border-radius values all smashed together" | D1 | MERGE. The w1761 quotes appear twice; keep them in the rubric and leave ui.md one line and the tool name. | w1761, w1296, w1818 | Ben quotes (keep one copy) | measured | low |
| UI-26 | ui.md:235 and 298 | "22. **Nothing moves that the brief did not ask to move**" / "22. **A layout change lists every HUD element it moved" | O1, C1 | REWRITE the numbering: there are two items 22 and no item 19, while SKILL.md, critic.md and pr_evidence cite "item N" | – | – | measured | low |
| UI-27 | ugui-pitfalls.md:229-239 | "Stop only the player pids your own run started." | L1, D1 | MOVE the main.unity and narration items to deck-tour.md. CUT the pid line: `ff-leftovers end` owns this (system prompt). | w812 | – | sourced | low |
| UI-28 | SKILL.md:538, 549 and similar | "Three evidence traps of a window that got shorter (w3802, FinalFactory #3478…)" | O1, T1 | MOVE the pr_evidence.py format quirks (w3802, w2934, w2830, w5828) into a `pr-lines.md` reference. pr_evidence.py already prints the remedy (pr_evidence.py:659-672). | w3802, w2934, w2830, w5828 | – | sourced | low |
| UI-29 | SKILL.md:22-46 (§1) | "Before you set a RectTransform's size or position, find who else does" | KEEP (also D1 with ugui-pitfalls.md:74-79) | KEEP in SKILL.md as durable how-to, one line each; the detail stays in ugui-pitfalls | w644 #1244 (rebuild each frame), w3208 (pooled factory), Ben w723 (settings) | **OWNER-RULE** (w723) | sourced | low |
| UI-30 | SKILL.md:944-985 (§5d) | "keep the nightly lane's lag budget at 2 frames" | O1 (loaded on every invoke) | MOVE to `window-open.md`, read only for open, animation or placement changes | w1155, Ben 2026-10-12 | **OWNER-RULE** | sourced | low |
| UI-31 | SKILL.md:893 | "Don't pad a window to keep its height." | KEEP | KEEP in the owner block | Ben 2026-10-21, w1530 | **OWNER-RULE** | sourced | – |
| UI-32 | SKILL.md:773 | "A fresh critic, never you." | M1 | KEEP. This is fixed delegation, but the w1399 blind trial measured it helping, which is the post's own exception. Say why in one line. | w1399 trial | – | sourced | – |
| UI-33 | SKILL.md (§4 one-offs, e.g. 663) | "Flying the ship in a tour (w1059)." | L1 | REVIEW each one-off trap that names a game bug (e.g. w3181 `!= null`, #4491). CUT it where the bug is fixed on master; otherwise keep one line in tour-traps.md. | per bullet | – | guess (not checked per bullet) | med. Check: for each such bullet, `git log -S` in the game repo for the fix. |
| UI-34 | game CLAUDE.md:216-219 | "load /ff-agents:unity-ui and the evidence-gate checklists/ui.md first ... design gate (w1399)" | D1 | SIMPLIFY to the trigger plus Ben's move-only quote. The design gate and built-player detail live in the skill. This line loads every session. | w1399, w718, Ben w894 | **OWNER-RULE** | sourced | low |
| UI-35 | ui.md:235, 298; SKILL.md:866 | "Checked, no way out." / "Hard rule" | B1 (mild) | SIMPLIFY the wording to "pr_evidence.py fails it". The tool is the boundary. | w826, w894 | – | guess | low |
| UI-36 | SKILL.md:303-306 (w884 in layout-census.md:302-306) | "about 15 minutes each on lothdesktop-class hardware ... 3 tour runs of about 100 s per build" | S1 (positive) | KEEP. These are honest cost signals the agent can plan with. | w884 measured | – | sourced | – |
| UI-37 | ui.md:8-15 | "w2999 added these lines one checker round at a time and needed four rounds." | P1 | KEEP the list of lines (pr_evidence enforces it) and CUT the story | w2999 | – | sourced | low |
| UI-38 | layout-census.md:43-149 | the C# census snippet (~6 KB) | O1? | KEEP. It is the editor-only route and sits on demand; the Deck tour's `setup:census:` writes the same file in a player. | w733, w761, w727, w1396 | – | sourced | – |

There are 38 findings in all:
- 14 involve an owner rule. All are MERGE, SIMPLIFY or KEEP; none is a plain CUT.
- 1 is high risk (UI-13).

## 3. Target structure

| File | Contents | Now | After (estimate) |
|---|---|---:|---:|
| unity-ui/SKILL.md | Goal and done criteria; the `## Evidence` lines and what each proves (one line each); §1 durable rules; the owner-rules block, verbatim (move only what was asked, layers, child popup, hover, game world, don't pad, w723 settings, w873 window overlaps, w1155 lag); the order of work as an outline; the design-gate kernel (one critic before a person sees stills, the rubric); a table of "read X when Y" | 135 KB | **~14 KB** |
| deck-tour.md (new) | Flags table (UI-04), builds (UI-07), before = merge-base master build, development player, selectors, `record` clips (flip once), quit saves (once), pins census pointer, `-ffFeatures` for toggles | (from §4) | ~22 KB |
| tour-traps.md (new) | Traps by topic (title menu, hub, hover card, world marker, map, power grid, chat/MP, Mac), one line each with its wNNN; fixed-bug ones cut (UI-33) | (from §4) | ~18 KB |
| pr-lines.md (new) | Each PR line's format, which tool prints it, pr_evidence quirks (UI-28), `Brief (Ben):` rules (w3258) | (from §4/§5b) | ~6 KB |
| editor-checks.md (new) | §3 editor census and stills (w4779 in one line, w6567); `pre-1.0.md` appendix (UI-11) | 4.7 KB | ~4 KB + ~2 KB |
| window-open.md (new) | §5d | 4.3 KB | ~4 KB |
| layout-census.md | The one home for moves, pins, options, shape and check recipes (UI-05, 19, 24) | 35.8 KB | ~30 KB |
| ugui-pitfalls.md | uGUI only (UI-07, UI-27 moved out) | 26.2 KB | ~22 KB |
| design-rubric.md | Rubric plus the one "Not a finding" list (UI-21) | 9.8 KB | ~11 KB |
| critic.md | Recipe; the why in 2 lines; the 1.28.0 note cut; the incidents from ui.md item 30 | 8.5 KB | ~7 KB |
| rect-audit.md | Unchanged | 9.4 KB | 9.4 KB |
| evidence-gate/checklists/ui.md | Criteria only, one line per item with its incident and a pointer to the unity-ui file that holds the recipe (UI-13 to 26) | 76.9 KB | ~25 KB |

Load at UI-task start (SKILL.md + ui.md):
- now: 212 KB (~53k tokens, measured)
- after: ~39 KB (~10k tokens, guess)

The references load only when their topic comes up.

## 4. Top 5 changes by expected value

1. **Split SKILL.md §4 (97.5 KB) into on-demand deck-tour.md and tour-traps.md, deduped (UI-01 to 07, 33).** SKILL.md goes from 135 KB to about 14 KB, which saves about 30k tokens on every UI skill invoke. Gate it with a w-id coverage script (175/175).
2. **Make checklists/ui.md a criteria list that points into unity-ui (UI-23 to 26, 18, 17).** It goes from 77 KB to about 25 KB, about 13k tokens saved per UI task. Game CLAUDE.md:216 makes every UI task load both files, and today they repeat the critic, shape, family, moves and pins recipes.
3. **One owner-rules block, verbatim, with the other copies as pointers (UI-19, 20, 21, 29 to 31, 34).** This removes 4 to 6 restatements of each Ben or lothsahn rule and keeps every quote. It also ends the drift between copies, such as the item 22 numbering clash and the versioned notes.
4. **Measure, then scope the design-gate reviews (UI-13, 14, 15; V1/V2, high risk, OWNER-RULE).** Today a still is graded three times (worker `Eye:`, critic, orchestrator) and the critic re-runs on every fix round. w1399's numbers support the critic and not the self-grade. Count round 2+ findings on unchanged stills in past critic.md files before cutting, and put the result to Ben.
5. **Clear the contradictions and the prose behind code-enforced guards (UI-04, 08 to 12, 16 to 18).** Write one table for `-ffAutomationRole solo`. Turn into one-liners the census size refusal, bench ticket, disk-search guard, scratch-clone guard and quit-save check. Cut the 1.28.0 and 1.34.330 version notes and the outdated "no CI job runs it". Each of these is low risk and removes either a wrong instruction or a repeated one.

### 2c. editor-ops, ci-release, mp-beta-deploy (part B)

#### C2 part B: editor-ops, ci-release, mp-beta-deploy

The clone is `final-factory-agents` at `plugins/ff-agents/skills/`. The game repo was checked at HEAD 63b4bf8 (2026-12-08). The checkout is sparse, so paths were checked with `git ls-tree`.

Labels:
- **measured** means I counted or ran it.
- **sourced** means the text, a commit or a code comment says it.
- **guess** is my judgement.

## 1. Size table

| File | Bytes | ~Tokens | Loaded | Incident share (lines with an incident marker / blocks citing one) |
|---|---:|---:|---|---|
| editor-ops/SKILL.md (897 lines) | 77,952 | 19,500 | on skill invoke (before any editor task: tests, compile, play mode) | 19% / 71% |
| editor-ops/references/recovery.md | 33,754 | 8,400 | on demand | 8% / 65% |
| editor-ops/references/codex-fleet.md | 8,954 | 2,200 | on demand (Codex lanes) | 12% / n.m. |
| ci-release/SKILL.md (604 lines) | 55,919 | 14,000 | on skill invoke (every release) | 31% / 93% |
| ci-release/urgent-release.md | 23,364 | 5,800 | on demand (urgent lane) | 21% / 85% |
| ci-release/patch-notes.md | 17,183 | 4,300 | on demand (every release) | 25% / 83% |
| ci-release/m5-manual-build.md | 15,505 | 3,900 | on demand (fallback only) | 15% / 85% |
| ci-release/pre-1.0-hotfix.md | 7,923 | 2,000 | on demand | 32% / 81% |
| mp-beta-deploy/SKILL.md | 18,086 | 4,500 | on skill invoke; its description loads in every session | 12% / 67% |
| *Overlap targets* | | | | |
| steam-upload/SKILL.md | 8,055 | 2,000 | on invoke | – |
| evidence-gate/checklists/release.md | 8,498 | 2,100 | on demand (release gate) | – |
| game CLAUDE.md, Build & Test section (lines 160-253 of 33,956 B) | ~9,000 | ~2,250 | **every session** | – |

All of these figures are measured.

The incident shares were also measured. A line counts when it carries a wNNN id, a dated quote or an "incident" word. That is a lower bound. A block counts when its bullet or paragraph cites any incident. That is an upper bound, because most such blocks are how-to text with a citation. My estimate is that pure narrative (how a rule came about, dated anecdotes, superseded history) is about 35-45% of bytes across these files. That figure is a guess, based on reading the text against the two bounds.

The usual boosters are rare: editor-ops has 2 (a "MUST" at :541 and "binding, not advisory" at :15), and the others have 0 (measured). Bold is the real emphasis signal: editor-ops has 106 bold pairs and ci-release has 87 (measured).

## 2. Findings

Codes are the BRIEF's. "OWNER" means an owner-set rule: the action may reword or move it, and any cut goes to Ben as a question.

| id | file:line | quote (≤20 words) | code | action | incident it rests on | OWNER-RULE | label | risk |
|---|---|---|---|---|---|---|---|---|
| EO-01 | editor-ops/SKILL.md:6-9 | "Multi-machine orchestration is the default… Local tests and local subagents do not substitute for remote coverage." | M1, P1, C1 | REWRITE: scope it to MP or gameplay acceptance and move it to determinism-audit. A compile check or an EditMode run should not trigger fleet orchestration. | Ben 2026-09-11 and 2026-09-20 ("testing using all machines on the network"), commit e8f62283 | OWNER | sourced (it conflicts with CLAUDE.md "delegates for scale, not by default", Ben 2026-09-29, and with w1692 "any two free machines") | high. Measure first: count the editor-ops sessions in the last 30 days (search_transcripts) that were single-machine compile or test work, and the remote legs those sessions started. Ask Ben whether the banner was meant for MP proof only. |
| EO-02 | editor-ops/SKILL.md:11 | "Standing authorization… Read [drive-interactive-verification]" | D1 | CUT. CLAUDE.md "Command execution and approvals" already loads every session. | none found | – | sourced | low |
| EO-03 | editor-ops/SKILL.md:15 | "The rules below are binding, not advisory." | B1 | CUT | none | – | measured | low |
| EO-04 | editor-ops/SKILL.md:18-22 | unity-bridge.py fixed commands, never improvised chains | D1 (CLAUDE.md:169-173, recovery.md:260) | SIMPLIFY to one line: "bridge-chain-warn.sh warns on chains; use the fixed commands". | lothsahn w4966 | OWNER (keep meaning) | sourced; hook present in scripts/hooks (measured) | low |
| EO-05 | editor-ops/SKILL.md:25-47 | Runtime translation table (Codex models and roles) | O1, D1 (codex-fleet.md routing table) | MOVE to codex-fleet.md only. Claude sessions pay about 1.5 KB for Codex-only text. | none | – | measured | low |
| EO-06 | editor-ops/SKILL.md:49-60 | "MCP bridge is the primary channel" | D1 (CLAUDE.md:165-168) | MERGE: keep one copy, in the skill. | none named | – | sourced | low |
| EO-07 | editor-ops/SKILL.md:62-67 | "Visual changes verified on video" | D1 (CLAUDE.md:212-213, watch-video, checklists/visual.md) | MERGE into a one-line pointer to watch-video. | Ben 2026-09-29 | OWNER | sourced | low |
| EO-08 | editor-ops/SKILL.md:69-83 | editor-preflight.sh exit codes 1/2/3/5 | – | KEEP, short. The code enforces it. | w4501 (36 of ~75 failures were calls made before the bridge was up) | – | measured (the script exists) | – |
| EO-09 | editor-ops/SKILL.md:85-100 | Pin the instance first | D1 (CLAUDE.md:174-176) | KEEP here, and cut the CLAUDE.md copy to a pointer. | w1478 (339 instance reads across 81 beast sessions) | – | sourced | low |
| EO-10 | editor-ops/SKILL.md:102-119 | Failure-message → cause → action table | – | KEEP (durable how-to) | w4501 | – | sourced | – |
| EO-11 | editor-ops/SKILL.md:121-180 | "No Unity Editor instances found"… "Do NOT chase CONNECT_TIMEOUT" (port_discovery.py:32, 809 samples) | O1 | MOVE the forensics (~4.5 KB) to references/bridge-internals.md. Keep 3 recovery lines inline. | the 809-sample measurement | – | measured (size) | low |
| EO-12 | editor-ops/SKILL.md:182-203 | Cross-machine contention, Session 0 player, EnterWorktree cuts from master | – | KEEP, tighten | w1137; memory enterworktree-cuts-from-master | – | sourced | low |
| EO-13 | editor-ops/SKILL.md:205-233 | Recovery authority: restart the editor yourself | – | KEEP | Ben 2026-09-24 | OWNER | sourced | – |
| EO-14 | editor-ops/SKILL.md:235-260 | "An editor open on a project you must change is yours to close" | D1 (system prompt "Machine steps are yours") | SIMPLIFY: keep the 5-step close procedure; the main-clone guard and the ssh refusal are harness-enforced. | Ben 2026-10-10 w935; w936; w7344 | OWNER | sourced | low |
| EO-15 | editor-ops/SKILL.md:281-300 | test_select.py picks the tests; never run the whole suite | D1 (CLAUDE.md:191-211, near verbatim) | KEEP the rule; cut the CLAUDE.md body to one line. test_select.py:20-22 redirects a full-suite request in code. | lothsahn w546, w4735 (r290: 2.7 h lost) | OWNER | measured (code present) | low |
| EO-16 | editor-ops/SKILL.md:~330 | Empty test_names runs the whole suite | L1 (now code-enforced) | SIMPLIFY to one line. unity-bridge.py:543-544 does `die(2,"run-tests needs --tests…")`. Keep a note for the raw MCP run_tests path. | w4790 | – | measured | low |
| EO-17 | editor-ops/SKILL.md:~340-360 | Wedged runner: restart, never retry | D1 with hook | SIMPLIFY to one line naming test-job-wedge-warn.sh | w4740, r290 (15 min lost) | – | measured (hook present) | low |
| EO-18 | editor-ops/SKILL.md:~300-370 | Qualified test_names, "0 tests is not a pass", explicit-by-class skipped, no assert printed, group_names regex 16.6 s vs 4.0 s | – | KEEP; MOVE to references/tests.md | w1499, w4081, w5256, w5308 (PR #4238), measured timings | – | sourced | low |
| EO-19 | editor-ops/SKILL.md:371-372 | "Verify the tests you ran pass before considering work complete" | V1 | CUT. The Stop hook and the done checklist cover it, and no miss is cited. | none found | – | sourced | low |
| EO-20 | editor-ops/SKILL.md:374-385 | run_tests route… removed com.unity.pipeline | L1 | CUT the history of the removed package | w533 (package gone) | – | sourced | low |
| EO-21 | editor-ops/SKILL.md:387-433 | Test history portal queries; "Recording is not your step" | O1 | MOVE ~3.5 KB to references/tests.md; keep 2 lines inline | lothsahn w4922 | OWNER (keep meaning) | measured (size) | low |
| EO-22 | editor-ops/SKILL.md:435-494 | Burst must be enabled… never set to false | L1 (now code-enforced) | SIMPLIFY ~3 KB to ~5 lines. BurstPrefGuard.cs (FinalFactory#4225) with NoCodeTurnsBurstPrefOffGuardTest and BurstPrefGuardTest, plus editor-preflight.sh exit 5, enforce it. | w5270 (BEAST ran managed for ~12 h) | – | measured (files in git) | low |
| EO-23 | editor-ops/SKILL.md:~480 | TestResults.xml is never read | D1 (CLAUDE.md:210-211) | MERGE: one copy | none named | – | sourced | low |
| EO-24 | editor-ops/SKILL.md:496-534 | ⚠️ two focus-throttle sections; osascript "tell Unity activate" | L1? D1 (two sections) | MERGE into one; move the macOS fix to a reference; re-test whether TestRunnerNoThrottle still throttles | spec 049 | – | guess (staleness unverified) | med. Measure first: one backgrounded EditMode run on the M5 with the fix and one without. |
| EO-25 | editor-ops/SKILL.md:536-560 | "after EVERY code change you MUST…" 5-step compile ritual | V1, B1, D1 (CLAUDE.md:177-189) | SIMPLIFY to: "The Stop hook (stop-verify-gate.sh with cs-dirty-track.sh) lists unverified .cs; clear it with refresh_unity or cs-verified.py". The hook is the backstop. | "PASSED does not prove compile" (stale-assembly trap; undated) | – | measured (hooks present) | med. Measure first: count the Stop-hook blocks in a week of transcripts. If the hook fires and agents comply, the prose is redundant. |
| EO-26 | editor-ops/SKILL.md:~565-600 | Step 5 "prove the new path executes"; read_console caveat; log-marker wait | – | KEEP, 2-3 lines | beam re-anchor WeaponOwner (undated); w4350 | – | sourced | low |
| EO-27 | editor-ops/SKILL.md:625-718 | Unity slots: per-machine incident pile (w1448, w5728, w2472, w5653, w3041, w4412, w5285, w4549, w1155/w1431/w4488, w1370/w1403/w3125) | O1, L1 | KEEP the slot model (~2 KB); MOVE the per-machine and Linux incidents to references/slots-linux.md | w469 (Lothsahn 2026-10-05) for the model | OWNER (model) | sourced | low |
| EO-28 | editor-ops/SKILL.md:661-662 | `unity-slot --help` one-off; a single ~1 KB line | L1, O1 | CUT or move to the reference | w5653 | – | measured | low |
| EO-29 | editor-ops/SKILL.md:733-760 | Background run timeout 7200000 | S1 (a good resource signal) | KEEP | w3852, w3845, w4488 | – | sourced | – |
| EO-30 | editor-ops/SKILL.md:~760 | "progress heartbeat about every three minutes" | P1 | SIMPLIFY to "report progress when a stage changes" | none found | – | guess | low |
| EO-31 | editor-ops/SKILL.md:~770-792 | Bench-turn kill ("I called it…"); TaskStop orphan | O1 (first-person narrative) | REWRITE as a rule plus its id | w7251; w3198, w3777 | – | sourced | low |
| EO-32 | editor-ops/SKILL.md:794-865 | BuildReport success with errors; players broker pre-broker workaround; bench lock; [CrashReport] grep | L1 (the broker workaround is transitional), D1 (slot pool = CLAUDE.md:226-228) | MOVE to references/building-and-players.md; cut the pre-broker branch text once every branch has the broker | memory build-report-success-with-errors; w6699, w7175; w1750 (bench lock refused in code); w4975 | OWNER (Ben 2026-09-29 firewall / slot pool) | sourced | low |
| EO-33 | editor-ops/SKILL.md:861-865 | Release note paragraph | D1 (ci-release) | CUT → pointer | none | – | sourced | low |
| EO-34 | editor-ops/SKILL.md:867-897 | Memory capture, native leaks | O1 (niche) | MOVE to a reference | w3116 | – | sourced | low |
| EO-35 | editor-ops/references/codex-fleet.md:9 | "**Required at lane start:** apply Ben's all-machines orchestration requirement" | M1, P1 | REWRITE, same scope fix as EO-01 | Ben 2026-09-20 | OWNER | sourced | high (as EO-01) |
| EO-36 | editor-ops/references/recovery.md (18 trap sections) | Busy compiling, Safe Mode, modals, UnityLockfile, stale Library, CS0246 rsp… | – | KEEP as is. This is the right on-demand form: incident-keyed traps, 8% marker lines. | each section's own wNNN | – | measured | – |
| CR-01 | ci-release/SKILL.md:8-26 | TWO LANES blockquote; A/B card; work-items | D1 (SKILL.md:293-308, urgent-release.md:16-45 near verbatim, checklists/release.md item 0) | MERGE: one copy in SKILL.md §1; urgent-release and the checklist point to it | lothsahn w1639; w1656; w2536 | OWNER | measured (text compared) | low |
| CR-02 | ci-release/SKILL.md:28-68 | SETLIVE code block; pre-1.0 rule; timing 22-78 min median 36 | S1 (a good time signal) | KEEP the timing and the rule; cut the ffbox history quotes to their ids | w1137, w6522, w1436, w6507 (lothsahn) | OWNER | sourced | low |
| CR-03 | ci-release/SKILL.md:75-85 | "FFBOX BUILDS AGAIN; THE M5 MANUAL BUILD IS HISTORY"… "resolved, not a risk to watch for" | L1, O1, B1 (caps heading) | CUT the history paragraph; keep one line: "M5 manual build only per mp-beta-deploy's gate" | disk full on ffbox (resolved) | – | sourced (the text calls it resolved) | low |
| CR-04 | ci-release/SKILL.md:87-97 | Only when asked; go-live moment | D1 (checklists/release.md 1b; skill description) | KEEP here, cut the checklist copy | Ben w1453 | OWNER | sourced | low |
| CR-05 | ci-release/SKILL.md:99-143 | "How it works" design narrative | O1 | MOVE ~4.5 KB to references/how-it-works.md | none needed | – | measured (size) | low |
| CR-06 | ci-release/SKILL.md:145-204 | Build R; bump right away; tests gate, run none yourself; one full run; saves load | D1 (checklist items 3-4, CLAUDE.md) | KEEP the rules, terse; cut the checklist restatement | Ben w395; w1658; Lothsahn 2026-09-28; w2312 (403 artifact); w1661; 0.50.0.45 | OWNER | sourced | low |
| CR-07 | ci-release/SKILL.md:203 | "Do not run tests for the bump commit itself" | P1 (good: removes work) | KEEP | Lothsahn 2026-09-28 | OWNER | sourced | – |
| CR-08 | ci-release/SKILL.md:206-254 | Notes first; notes for players; toggled content; "Fixed" rests on evidence | D1 (checklists/release.md 2/2b/2c, patch-notes.md) | SIMPLIFY to pointers: release_notes_lint.py (the trigger script refuses) and release_notes_check.py enforce format and evidence; keep the player-voice rule in patch-notes.md only | Ben 2026-09-28; Ben w1190; Ben w1242 | OWNER | measured (scripts present) | low |
| CR-09 | ci-release/SKILL.md:256-411 | trigger, ff-pr merge refusal, two-step merge, identity, temp-index notes commit, merge on run at $C | P1 (legitimate: order matters) | KEEP the ordered steps; MOVE the mechanics and their incident prose (~8 KB) to references/merge-mechanics.md | w7404, w2015, w2274, w3047, w1388, w4165 (zsh `$C:r`), w1416, w2546 | – | sourced | med. Measure first: replay one release from the short form in a dry run and check that no step is lost. |
| CR-10 | ci-release/SKILL.md:~380 | Notes-commit cost paragraph | L1 (its own text says w1661 made it obsolete) | CUT | w1541 → superseded by w1661 | – | sourced | low |
| CR-11 | ci-release/SKILL.md:413-473 | Follow and report; PICS mirror; cold Linux; 100-commit limit; Build 31 biscuit tour | O1 | KEEP the follow steps; MOVE the one-off checks to failures.md | w1978, w863, w2866 | – | sourced | low |
| CR-12 | ci-release/SKILL.md:475-521 | Patch notes required; post_as_max; chained releases | D1 (patch-notes.md §4, checklist item 9) | MERGE: keep "done = live AND notes posted" here (one line); mechanics only in patch-notes.md | Lothsahn 2026-10-03; lothsahn w2444; w901; w3289 | OWNER | measured (text compared) | low |
| CR-13 | ci-release/SKILL.md:523-575 | First check within an hour; list_ffbox_files; fallbacks; toggle check on BEAST with Ben's userdata path | D1 (checklist items 6-8), O1 | MOVE to references/first-check.md; keep "first check within an hour of LANDED" inline (it is an S1 time signal) | w1557, w750, w763, w782, w1416, w7404, w1436 (Ben) | OWNER (w1436) | sourced | low |
| CR-14 | ci-release/SKILL.md:577-605 | Failure table; the 0.50.0.109 row; the 1.0.0.36 Burst/order row (~1.5 KB) | O1 | KEEP the table; MOVE the long rows to references/failures.md | rows cite 0.50.0.109, 1.0.0.36 | – | measured | low |
| CR-15 | evidence-gate/checklists/release.md (items 0-9) | Restates A/B, go-live, notes for players, toggles, fixed evidence, saves, SETLIVE, first check, notes posted | D1, V2 (a second pass over the same rules) | REWRITE as a 10-line done-criteria list that points to ci-release sections | same as CR-01, -04, -06, -08, -12, -13 | OWNER (inherits) | measured | med. Measure first: diff the checklist against SKILL.md item by item; keep any item that appears only in the checklist. |
| CR-16 | ci-release/urgent-release.md:1-10 | Repeats the lothsahn w1639 quote | D1 (SKILL.md:8-11) | CUT → pointer | w1639 | OWNER (quote kept in SKILL.md) | measured | low |
| CR-17 | ci-release/urgent-release.md:16-45 | "## 0. One card first: A or B (w1656)" | D1 (SKILL.md:293-308 near verbatim) | MERGE → pointer | w1656 | OWNER | measured | low |
| CR-18 | ci-release/urgent-release.md:46-96, 150 | slot1 warm cache; "about an hour of Unity at first" | S1 (good) | KEEP | w1668 (lothsahn quote); measured cold slot3 ~1 h | OWNER | sourced | – |
| CR-19 | ci-release/urgent-release.md:198 | Symbols into FFBox's store before the release counts as done | – | KEEP | lothsahn w1639 | OWNER | sourced | – |
| CR-20 | ci-release/patch-notes.md:176-185 | Post on LANDED, never wait for a default-branch move; no card asking which branch | – (WAITING_ON_PERSON refuses such a card) | KEEP the rule, shrink the quotes; the tool already refuses the card | lothsahn w2444 2026-10-28 quotes | OWNER | sourced | low |
| CR-21 | ci-release/patch-notes.md:211-219 | "The likely cause: FFBox answered posts on its main pass… Since FFBox ee3a75a" | L1, O1 | CUT the cause narrative; keep "same key, retry once, then wake_me 5 min" | w1541, w1664; fixed in ffbox ee3a75a (2026-10-21) | – | sourced | low |
| CR-22 | ci-release/patch-notes.md:226-228 | "Fallback while a portal predates `post_as_max`" | L1 | CUT once every portal has post_as_max (it is in this session's tool list) | none | – | guess (the portal versions on other machines are unchecked) | low |
| CR-23 | ci-release/patch-notes.md:230-235 | Notes deleted from Discord: repost with `<version>-repost` key | – | KEEP (a non-obvious tool behaviour) | Ben w1456 2026-10-18 | OWNER | sourced | – |
| CR-24 | ci-release/m5-manual-build.md (whole) | "When: only while Ben has moved dev builds… to his m5" | L1 | MERGE with mp-beta-deploy into references/manual-build.md; SKILL.md already calls it "for the record (Builds 97 and 99)" | Ben 2026-10-10 w930 | OWNER | sourced (last substantive edit 2026-10-12) | med. Ask Ben whether the m5-dev-build arrangement can come back; if yes, keep the merged reference. |
| CR-25 | ci-release/m5-manual-build.md §4 | steamcmd home | D1 (steam-upload:32-82, mp-beta-deploy §6) | CUT → pointer to steam-upload | none | – | measured | low |
| CR-26 | ci-release/pre-1.0-hotfix.md (route, protection, numbers, notes per line) | – | – | KEEP; trim quotes to ids | w1436, w6522, w6534 | OWNER | sourced | low |
| MP-01 | mp-beta-deploy/SKILL.md:1-5 (description) | "LAST-RESORT FALLBACK — the manual M5 build…" | – | KEEP the description (it loads every session and steers away from use); the body becomes on demand | Lothsahn 2026-09-26/28; Ben 2026-09-25 | OWNER | sourced | – |
| MP-02 | mp-beta-deploy/SKILL.md:10 | "Proven 2026-09-23/09-25… develop f594db63d" | L1 | CUT the proof provenance | none (history) | – | sourced (unused since 0.50.0.40, 2026-09-27, per git log) | low |
| MP-03 | mp-beta-deploy/SKILL.md §2 | Mac entity-bake race, call A/B, dated anecdotes 2026-09-23/25 | O1 | SIMPLIFY to the procedure plus one line of cause | the bake race (2026-09-23) | – | sourced | low |
| MP-04 | mp-beta-deploy/SKILL.md §6 | steamcmd home / login | D1 (steam-upload:32-82, m5-manual-build:164-186) | CUT → steam-upload | none | – | measured | low |
| MP-05 | mp-beta-deploy/SKILL.md §8 | Patch notes by hand (vdf desc) | D1 (patch-notes.md §1) | CUT → pointer | none | – | sourced | low |
| MP-06 | mp-beta-deploy + m5-manual-build + urgent-release | Three manual-build documents | D1 | MERGE mp-beta-deploy and m5-manual-build into ci-release/references/manual-build.md (~10 KB after dedupe); urgent-release stays separate (other machines, ffbox scripts) | – | OWNER (the gates in MP-01) | guess (size) | med: the skill trigger must survive, so keep a stub SKILL.md with the description |
| X-01 | game CLAUDE.md:160-253 | "the full procedure… The kernel:" grew into near-copies of editor-ops | D1, O1 | REWRITE to ~2 KB of pointers plus the 4 hard rules (pin, never whole suite, compile not proven by PASSED, video for visuals) | as EO-09, -15, -25, -07 | OWNER (each rule) | measured (~6-7 KB duplicated) | med. Measure first: a week of transcripts. Do agents doing editor work invoke editor-ops anyway? If yes, the kernel copy buys nothing. |

That is 69 rows: 36 EO, 26 CR, 6 MP and 1 cross-cutting (X-01).

## 3. Target structures (size estimates are guesses from the section sizes I measured)

**editor-ops** (78 KB per invoke → about 14 KB)
- `SKILL.md` (~14 KB) contains:
  - when to use it;
  - the preflight one-liner;
  - pin;
  - the failure table;
  - compile = Stop hook, one line plus step 5;
  - test essentials (test_select, never whole suite, qualified names, 0 tests ≠ pass);
  - the slot model;
  - long runs (the 7200000 timeout);
  - recovery authority and the editor-close procedure;
  - an index of the references.
- `references/tests.md` (~12 KB): test details and test history.
- `references/bridge-internals.md` (~6 KB): the "No instances found" forensics and the focus throttle.
- `references/building-and-players.md` (~12 KB).
- `references/slots-linux-memory.md` (~8 KB).
- `recovery.md` stays as is.
- `codex-fleet.md` takes the runtime-translation table.

**ci-release** (56 KB per invoke plus about 17 KB of patch notes every release → about 13 + 12 KB)
- `SKILL.md` (~13 KB) contains:
  - when (asked only), the two lanes, A/B once;
  - the SETLIVE rule and timing;
  - the ordered steps (notes → bump → trigger → follow → LANDED → post → first check);
  - the done criteria.
- References:
  - `how-it-works.md` (~5 KB);
  - `merge-mechanics.md` (~8 KB);
  - `first-check.md` (~6 KB);
  - `failures.md` (~10 KB);
  - `patch-notes.md` (~12 KB after CR-21/22);
  - `urgent-release.md` (~18 KB after CR-16/17);
  - `pre-1.0-hotfix.md` (~6 KB);
  - `manual-build.md` (~10 KB, merging m5-manual-build and the mp-beta-deploy body; steamcmd only in steam-upload).
- `checklists/release.md` becomes ~1.5 KB of done criteria with pointers.

**mp-beta-deploy**: a stub SKILL.md of ~1.5 KB keeps the description and its gate (Ben/Lothsahn last-resort rules) and points to `ci-release/references/manual-build.md`.

**game CLAUDE.md Build & Test**: ~9 KB → ~2.5 KB of pointers plus 4 one-line hard rules. This loads every session.

## 4. Top 5 changes by expected value

1. **X-01: shrink the CLAUDE.md Build & Test duplicates.** It saves about 6-7 KB (~1.7k tokens) in every game-repo session, which is the largest multiplier. The guess is that it is safe because editor-ops carries the full text and the hooks enforce the rest.
2. **EO-01 / EO-35: scope the "multi-machine orchestration is the default" banner.** This is behaviour unhobbling: every compile or test task currently reads an order to orchestrate the fleet, which contradicts CLAUDE.md's "delegate for scale, not by default". It is OWNER-RULE, so it goes to Ben as a question.
3. **Split editor-ops into a short SKILL.md plus references** (EO-11, -18, -21, -22, -24, -27, -32, -34). This takes about 60 KB (~15k tokens) off each invoke, and editor-ops is invoked before most editor work. EO-16, -17, -22 and -25 shrink prose that hooks and code already enforce.
4. **Dedupe the release rules across ci-release, urgent-release §0 and checklists/release.md, and cut the stale history** (CR-01, -03, -08, -10, -12, -15, -16, -17, -21). This saves about 15 KB per release, and removes the second review pass that restates the same rules (V2).
5. **Fold mp-beta-deploy and m5-manual-build into one fallback reference** (MP-01..06, CR-24/25), with steamcmd only in steam-upload. This saves about 20 KB of overlapping fallback text and leaves one source for a route unused since 2026-09-27 (sourced: git log). It needs Ben's word on whether the M5 dev-build arrangement may return.

### 2d. project-memory (part C)

#### project-memory (plugins/ff-agents/skills/project-memory)

Paths below are relative to `plugins/ff-agents/skills/project-memory/` unless they say otherwise. "CLAUDE.md" means the game repo's `V:\ffw\sandboxes\agent-work\agent9\game\CLAUDE.md`.

### Size table (measured: `wc -c`, `git log` on the clone at 05152f46)

| File | Bytes | ~Tokens | Entries | Mean bytes/entry | When loaded |
|---|---|---|---|---|---|
| SKILL.md | 47,651 | 11.9K | 101 link lines (95 memories) | 450 | on invoke. The description tells agents to invoke it "at the start and end of every Final Factory repository development task", so in practice it loads on almost every dev task |
| description (frontmatter) | ~520 | 130 | - | - | every session (skill listing) |
| index-testing-tooling.md | 53,075 | 13.3K | 110 (header claims 62) | 479 | on demand |
| index-gameplay-diagnosis.md | 41,174 | 10.3K | 86 (claims 65) | 475 | on demand |
| index-editor-play-mode.md | 10,194 | 2.5K | 22 (claims 14) | 454 | on demand |
| index-unity-mcp.md | 6,410 | 1.6K | 15 (claims 11) | 414 | on demand |
| index-ffbox.md | 4,641 | 1.2K | 8 (claims 5) | 531 | on demand |
| memories/ (338 files) | 1,142,628 | 286K | - | 3,381 per file | on demand, one file at a time |
| SKILL.md + all five indexes | 163,145 | 40.8K | 342 | 477 | worst case when an agent follows "open the index for your area" for several areas |

Age of the memories (last change): 24 from Aug, 115 Sep, 137 Oct, 59 Nov, 3 Dec. 427 commits touch the skill; 49 of them since 2026-11-01 (measured).

Reachability (measured with a script): every one of the 336 `.md` memories is linked from SKILL.md or an index. No link points at a missing file. Two non-`.md` helpers are not linked: `drive-a-built-players-menus-win.ps1` and `timing-editor-load-hooks-dump.cs.txt`. One memory has two entries in SKILL.md: `mod-build-and-built-player-testing.md` at lines 113 and 120.

### (1) The loading rule

- The description (SKILL.md:3) says to consult the skill "at the start and end of every Final Factory repository development task so fixture-selection (and, in an ffbox run only, the @lothsahn completion note) is not missed". It came in with commit edde1d4c (2026-08-02, "docs: notify Lothsahn on task completion"). So this load-on-every-task rule exists to surface two memory files:
  - `feedback-focused-fixtures-before-meltcpu.md`. Ben, 2026-08-02: "use Wittle Base or another focused fixture by default".
  - `feedback-discord-completion-notify-lothsahn.md`. Ben, 2026-08-02, narrowed to ffbox runs only on 2026-09-12.
- Following the rule costs 47.7 KB (about 11.9K tokens) per dev task, and about twice that if the agent re-reads the skill at the end. Nothing in the clone records an agent missing either rule after the rule went in. This is a P1/V1 ritual: a load-everything rule that exists to surface about 3 KB of content.
- Of the 3 KB the ritual is meant to surface, the ffbox note matters only in ffbox runs. The fixture rule is a playtest choice that the `playtest` and `drive-game` skills could carry.

### (2) Index design (measured)

- SKILL.md contains content, not just an index: 101 entries averaging 450 bytes, up to 1,506 bytes (line 90). The ECS/Burst/baking section alone, lines 62-103, is 21 KB of desync-class rules. All of it loads on every invoke.
- SKILL.md:124 says "These indexes load only when opened, so this file stays small". It is 47.7 KB.
- index-testing-tooling.md:4 says "Add new entries ... one line each", and the entries are one line each. But each line is a 400-950 byte paragraph that restates most of the memory. For example, SKILL.md:21 is 953 bytes for a 7,475-byte memory, and SKILL.md:60 is 661 bytes for a 781-byte memory. The entry lines linked from SKILL.md total 45 KB, against 343 KB for the memories they point to.
- The "(N lessons)" counts in SKILL.md:127-131 are wrong for all five indexes: 11/14/62/65/5 stated, 15/22/110/86/8 actual.

### (3) Stale-sample table

The sample is 34 memories. I picked them on purpose from the oldest files and from files that name tools, paths, branches, UPS or machines, so the rate below is an upper bound for the whole set. "Stale" means the memory states something that is now false, or describes a tool or process that is gone.

| # | File | Last change | Verdict | Why (label) |
|---|---|---|---|---|
| 1 | unity-mcp-resource-uris.md | 2026-08-01 | current | URIs still used by editor-ops pinning (guess, not checked against a live bridge) |
| 2 | wsay-voice-notifications.md | 2026-08-01 | misplaced | Machine-local `~/.claude` hook config at `C:\shared\wsay`, not a project lesson (sourced) |
| 3 | watch-logs-without-full-scans.md | 2026-08-01 | current, partly superseded | `unity-bridge.py wait-for` (CLAUDE.md:169-173) now covers the editor case (sourced) |
| 4 | no-external-edits-to-open-unity-scenes.md | 2026-08-01 | current | Unity modal behaviour; incident 2026-07-27 camera-zoom work (sourced) |
| 5 | cargo-ship-teleport-diagnosis.md | 2026-08-01 | history | Fixed bug's root cause on branch `MasterUnity60003`; a commit/docs fact, not an agent rule (sourced) |
| 6 | mobile-station-merge-bug.md | 2026-08-01 | history | Diagnosis of BugReport_20260720 on v0.20.0.115 (sourced) |
| 7 | feedback-focused-fixtures-before-meltcpu.md | 2026-08-02 | STALE fact | "ordinary 16-UPS acceptance"; the rate is 20 UPS since w4404 (CLAUDE.md:289) (sourced) |
| 8 | player-domain-already-conventional.md | 2026-08-02 | STALE fact | 16 UPS / 057 program framing (sourced) |
| 9 | feedback-publish-harness-changes-to-ff-agents.md | 2026-08-04 | redundant | Same rule as CLAUDE.md:12-29 and evidence-gate `lessons/lessons-belong-in-the-harness-repo.md` (sourced) |
| 10 | code-review-sonnet-synthesis-retry-workaround.md | 2026-08-29 | obsolete (guess) | The workflow appears nowhere else in the clone; the only reference is this memory (measured grep) |
| 11 | headless-leg-corrective-resume.md | 2026-08-29 | obsolete | `~/ff-worker/run-leg.sh` legs; `ff-worker` is "the pre-sandbox lab and ... legacy" per feedback-beast-work-goes-through-a-sandbox.md:10-11 (sourced) |
| 12 | feedback-simple-report-language.md | 2026-08-17 | redundant | CLAUDE.md:84-92 and the plain-writing skill (sourced) |
| 13 | low-battery-wrap-up-and-sleep.md | 2026-09-04 | STALE in part | `~/ff-worker/run-leg-local.sh` legacy lab; the "check pmset before every leg" ritual (sourced) |
| 14 | feedback_mcp_bridge_down_stop.md | 2026-09-05 | STALE fact | Tells agents to diagnose "with ... the `unity` CLI"; that channel was removed in w533 (index-unity-mcp.md:15, feedback_test_command.md) (sourced) |
| 15 | feedback_test_command.md | 2026-10-06 | STALE / history | Says "CHANNEL REMOVED (w533) ... What follows is history"; the live rule is in CLAUDE.md:190-211 (sourced) |
| 16 | feedback_no_cd_prefix.md | 2026-09-11 | redundant | The Claude Code system prompt already says not to prefix `cd` (sourced: this session's tool docs) |
| 17 | feedback-context-relay-and-network-tutorial-goal.md | 2026-11-30 | STALE (one-off program) | Sept-2026 tutorial program; osascript with `/Users/benryding/...`; fixed "65% context" relay; listed under "always applies" (sourced) |
| 18 | project-unified-16ups-smooth-presentation.md | 2026-10-12 | STALE fact | "one 16 UPS baseline"; now 20 UPS (w4404) (sourced) |
| 19 | enterworktree-cuts-from-master.md | 2026-10-12 | obsolete | Its own text: "that default is right: no reset needed"; nothing to do (sourced) |
| 20 | sandbox-branch-after-rebase-without-force.md | 2026-10-12 | obsolete in part | Mostly the old develop push rule; develop retired w1137 (sourced) |
| 21 | feedback-delete-your-own-build-output.md | 2026-10-10 | STALE, contradicts | "workers no longer delete their builds" vs CLAUDE.md:47 "Delete the big temp files you made before DONE" (Ben, 2026-11-08, w3686) (sourced) |
| 22 | every-unity-launch-takes-a-slot.md | 2026-10-24 | current | w469 LothDesktop 63/64 GB RAM. `docs/unity-lifecycle.md` is missing from the game tree; probably FF Factory's repo (guess) |
| 23 | which-build-skill.md | 2026-11-27 | current | w6522 SETLIVE table (sourced) |
| 24 | feedback-beast-work-goes-through-a-sandbox.md | 2026-11-30 | contradicts | :13 "builds that go to Steam ... never made on BEAST" (Ben, 2026-09-25) vs ci-release/urgent-release.md:1-9 BEAST builds and uploads urgent releases (lothsahn, 2026-10-20, w1639) (sourced) |
| 25 | beast-sandbox-editor-driven-from-m5.md | 2026-11-30 | STALE fact | "the pipeline CLI (eval_file, recompile, run_tests)", `Temp/pipeline_test_status.json`; com.unity.pipeline was dropped in w533 (sourced) |
| 26 | stale-burst-after-merge.md | 2026-11-23 | STALE ritual | "check EnableBurstCompilation before every test run"; the cause was fixed in w5270 and `BurstPrefGuard.cs` plus `NoCodeTurnsBurstPrefOffGuardTest.cs` exist in the game tree (measured) |
| 27 | launch-editor-burst-off.md (+ SKILL.md:57) | 2026-11-23 | index STALE | The body says "the launch script was never the cause"; the SKILL.md:57 title still blames launch-editor.sh and prescribes "always editor-preflight after a relaunch" (sourced) |
| 28 | built-pair-lab-traps-2026-09-18.md | 2026-11-30 | one-off log | "Day 3" lab log of the 073 legs: BSD sed `\b`, scp paths, Select-String case (sourced) |
| 29 | fleet-harness-operational-2026-09-12.md | 2026-11-30 | obsolete (guess) | `ff-beast-go-host.sh` nohup-over-ssh recipes from the pre-sandbox lab (sourced: same legacy note as #11) |
| 30 | drive-interactive-verification.md | 2026-09-10 | redundant | The authorization is in CLAUDE.md:39-45 (sourced) |
| 31 | ffbox-two-docker-daemons.md | 2026-09-01 | unknown | ffbox server not in reach (guess current) |
| 32 | feedback-restart-unity-on-your-own-authority.md | 2026-10-20 | redundant, OWNER-RULE | Same delegation as CLAUDE.md:39-45 (sourced) |
| 33 | feedback-prove-over-live-networked-machines.md | 2026-11-30 | current | Updated for w1692 (sourced) |
| 34 | skill-docs-decision-first.md | 2026-09-11 | current, misplaced | A rule for skill authors; belongs in publish-skills (sourced) |

Rates (measured on this sample):
- 12/34 (35%) state a fact that is now false (#7, 8, 13, 14, 15, 17, 18, 21, 24, 25, 26, 27).
- 5/34 more describe a gone tool or process (#10, 11, 19, 20, 29).
- So 17/34 (50%) need an edit to be correct.
- Another 3 are closed-incident history, 6 are duplicates of CLAUDE.md, evidence-gate or the system prompt, and 1 is machine-local config.
- 7/34 (21%) are current and correctly placed.

Whole-corpus markers (measured):
- 14 files still say 16 UPS.
- 25 mention `develop`.
- 24 files mark themselves superseded, retired or "history" (96 KB). They are still linked from the indexes, and some from SKILL.md (lines 18, 28).
- 16 date-stamped lab-log files (`*-2026-09-*`, `*-lessons-*`, `*traps*`) hold 142 KB.
- Backticked repo paths: 16 of 224 are missing from both the game tree and the clone (7%). Some of those are FF Factory/ffbox repo paths. Path rot is low; meaning rot is high.

### (4) Duplication

Each row is the same rule stated in several places.

| Rule | project-memory | Elsewhere |
|---|---|---|
| Save compatibility | SKILL.md:32, memories/save-compatibility-hard-rule.md | CLAUDE.md:351-367 (cites the memory as the "Full rule") |
| Feature toggles | SKILL.md:19 | CLAUDE.md:332-349 |
| Built players from the slot pool | SKILL.md:21 (953 B) | CLAUDE.md:226-228, editor-ops |
| BEAST via ffsb sandbox | SKILL.md:22 | CLAUDE.md:327-328 |
| Restart Unity / recover the editor without asking | SKILL.md:31, :38 | CLAUDE.md:39-45 |
| Publish lessons to the harness repo | SKILL.md:46, :135-138 | CLAUDE.md:12-29, evidence-gate lessons/lessons-belong-in-the-harness-repo.md, publish-skills |
| Tests through the bridge, pinned instance | SKILL.md:28-29 | CLAUDE.md:174-211, editor-ops |
| Plain report language | SKILL.md:54 | CLAUDE.md:84-92, plain-writing |
| Per-frame systems never write sim state | SKILL.md:80 | CLAUDE.md:275-282 (+ PerFrameSystemCensusTest) |
| LocalToWorld in the fixed group | SKILL.md:78 | CLAUDE.md:283-288 (+ FixedGroupLocalToWorldReaderGuardTest) |
| UI worst-case screenshots | SKILL.md:36-37 | evidence-gate lessons/verify-ui-with-full-content-like-a-player.md, unity-ui |
| Clean-up of build output | SKILL.md:18 (contradicts) | CLAUDE.md:47-53, evidence-gate lessons/clean-up-after-yourself.md |

### Findings

| id | file:line | quote (<=20 words) | cat | action | incident it rests on | owner | label | risk |
|---|---|---|---|---|---|---|---|---|
| PM-01 | SKILL.md:3 | "Consult at the start and end of every Final Factory repository development task so fixture-selection ... is not missed" | P1, V1 | REWRITE the description to name topics only (Burst/ECS, desync classes, MCP bridge, mods, built-player labs, ffbox). Move the fixture rule into playtest/drive-game and the ffbox completion note into the ffbox run prompt | edde1d4c 2026-08-02; no recorded miss | OWNER-RULE (Ben 2026-08-02 completion note and fixture rule: their meaning is kept, only the trigger moves) | sourced | med. Measure first: search_transcripts over ffbox runs for whether the @lothsahn ping is posted, and whether any skill other than project-memory carries it, before moving it |
| PM-02 | SKILL.md:12-60 | "## Standing user feedback (always applies)" | O1, D1 | SIMPLIFY: drop the 11 entries duplicated in CLAUDE.md/evidence-gate (table above) to a pointer; move ffbox entries :47-51 to index-ffbox.md and fleet/orchestration entries :23, :26-27, :58-60 to a new index-fleet.md | per-entry incidents remain in the memories | several OWNER-RULE (Ben 09-24 restart, 09-28 save, 10-10 toggle, 09-23 BEAST; lothsahn 09-29 slot pool): MERGE, keep meaning | measured (20.3 KB section) | low |
| PM-03 | SKILL.md:62-103 | 40 desync-class / Burst entries, 21 KB, in the body | O1 | MOVE to index-ecs-burst.md (on demand). Long term, fold each desync class into game `Documentation/`/`docs/dots-reference.md` beside its guard test (CLAUDE.md:17-29 already says code facts go beside the code) | e.g. w356 per-frame writers, 055 R37 LocalToWorld | - | measured | low |
| PM-04 | SKILL.md:18 | "w913 reversed ... workers no longer delete their builds" | C1, L1 | REWRITE to match CLAUDE.md:47 (w3686, 2026-11-08) or CUT the line | w459, w913, w3686 | OWNER-RULE (Ben w459/w3686, lothsahn w913): the latest owner word (w3686) wins; ask Ben if unsure | sourced | low |
| PM-05 | SKILL.md:22, memories/feedback-beast-work-goes-through-a-sandbox.md:13 | "builds that go to Steam (Ben, 2026-09-25): never made on BEAST" | C1 | REWRITE to add "except the urgent-release lane (lothsahn, w1639)" | Ben 2026-09-25; lothsahn 2026-10-20 w1639 | OWNER-RULE (both): to Ben as a question | sourced | low |
| PM-06 | SKILL.md:23, memories/beast-sandbox-editor-driven-from-m5.md:3,30 | "the pipeline CLI (eval_file, recompile, run_tests)" | L1 | REWRITE to `scripts/unity-bridge.py`; keep the FMOD CRLF modal trap | black-hole session 2026-09-23; channel removed w533 | - | sourced | low |
| PM-07 | SKILL.md:26, memories/feedback-context-relay-and-network-tutorial-goal.md | "at ~65% context run /ff-agents:handoff then open a FRESH Claude Code instance ... via osascript" | L1, S1 | CUT from "always applies"; retire or archive. It was a Sept-2026 tutorial program, and a fixed 65% relay point is a distorted resource signal | Ben 2026-09-11 quote | OWNER-RULE (Ben quote): ask whether the program is closed | sourced | low |
| PM-08 | SKILL.md:27 | "Read at the start of every orchestration lane" | P1, V1 | CUT the ritual clause; keep the rule (use free machines; cross-machine proof) | Ben 2026-09-11/20; w1692 | OWNER-RULE (rule kept) | sourced | low |
| PM-09 | SKILL.md:28-29, memories/feedback_test_command.md, feedback_mcp_bridge_down_stop.md:19,33 | "CHANNEL REMOVED (w533) ... What follows is history"; "Diagnose with ... the `unity` CLI" | L1, D1 | CUT both lines from SKILL.md (CLAUDE.md:165-211 and editor-ops hold the live rule); retire feedback_test_command; fix the `unity` CLI mention | 2026-07-08 trigger-file retirement; w533 | - | sourced | low |
| PM-10 | SKILL.md:57, memories/launch-editor-burst-off.md | "launch-editor.sh brings editors up Burst-DISABLED ... always editor-preflight after a relaunch" | L1, V1 | REWRITE: "Burst pref was turned off by the automation launcher; fixed by #4225, and BurstPrefGuard re-enables it; if a suite runs ~10x slow, check the pref" | w5270, FinalFactory#4225 | - | measured (guard files exist in the game tree) | low |
| PM-11 | SKILL.md:65, memories/stale-burst-after-merge.md:11 | "check `EnableBurstCompilation` before EVERY test run" | V1, B1 | SIMPLIFY to a symptom-triggered check (green but ~10x slow, or no BC errors possible); keep the stale-native-code symptoms A-C | measured 2026-08-15 (476 s vs 45-60 s); w5270 root-cause fix | - | sourced | med. Measure first: BurstPrefGuardTest green on master, and grep a week of editor logs for `EnableBurstCompilation=False` |
| PM-12 | SKILL.md:58-60 | headless leg corrective resume; code-review-sonnet workaround; low battery `pmset` before every leg | L1, V1 | CUT 58-59 (ff-worker legs and the generated workflow are gone, guess for 59); 60: keep "wrap up and sleep on low battery" as one line in index-fleet, drop the per-leg check (run-leg-local.sh enforced it) | 2026-08-22 dead legs; 2026-09-04 M5 battery death | OWNER-RULE (Ben 2026-09-04 for 60): reword only | sourced (58, 60), guess (59) | low |
| PM-13 | SKILL.md:34, memories/feedback_no_cd_prefix.md | "No cd prefix in Bash" | D1 | CUT: the Claude Code system prompt already says it | approval prompts (no date) | - | sourced | low |
| PM-14 | SKILL.md:44, memories/feedback-focused-fixtures-before-meltcpu.md:9,21 | "ordinary 16-UPS acceptance" | L1 | REWRITE to say 20 UPS, or drop the number; move into the playtest skill | Ben 2026-08-02 | OWNER-RULE (Ben): rule kept | sourced | low |
| PM-15 | 14 memories, e.g. project-unified-16ups-smooth-presentation.md:3,10,21, index-gameplay-diagnosis.md:7 | "one 16 UPS baseline for single-player and multiplayer" | L1 | REWRITE the 14 mentions to 20 UPS (w4404); retire project-unified-16ups (the program has landed) | w4404 | - | measured (grep count) | low |
| PM-16 | SKILL.md:8-10 | "accumulated across the develop and master worktrees" | L1 | CUT the sentence (develop retired w1137) | w1137 | - | sourced | low |
| PM-17 | SKILL.md:124-131 | "These indexes load only when opened, so this file stays small"; "(62 lessons)" | O1, S1 | Fix or drop the counts (they understate by up to 77%); keep the "load only when opened" design | none | - | measured | low |
| PM-18 | index-*.md:4 and SKILL.md:135-138 | "Add new entries for this area here, one line each." | O1 | REWRITE the maintenance rule: entry = title + when it applies, ≤160 B; the rule lives only in the memory. The current mean is 477 B, so indexes restate the memories | none | - | measured | low |
| PM-19 | 24 self-marked files (96 KB), e.g. editor-via-unity-cli-when-the-bridge-is-down.md, unity-cli-mpdev-build-recipe.md, index-unity-mcp.md:15 | "channel removed in w533 ... history only" | L1, O1 | CUT the files and their index lines (git keeps the history) | w533 etc. | check each file for owner quotes before cutting | measured | low |
| PM-20 | 16 date-stamped lab logs (142 KB), e.g. built-pair-lab-traps-2026-09-18/21/22/27/29.md, nightly-e2e-*-2026-09-2x.md | "Six more built-pair lab traps from the 073 g10/g11 legs" | L1, O1 | MERGE the still-true traps into one `built-player-lab-traps.md` grouped by tool (ssh/scp, BSD sed, PowerShell, slot launch). Retire per-day logs. Overlaps determinism-audit gotchas.md (fork D's scope) | 073/069 legs, Sept 2026 | - | measured (sizes), guess (overlap amount) | med. Measure first: diff the trap list against determinism-audit/gotchas.md and agent-shell-traps-by-machine.md (w4501: 49 unintended exits in 8 h) |
| PM-21 | index-gameplay-diagnosis.md:9-10, memories/cargo-ship-teleport-diagnosis.md, mobile-station-merge-bug.md | "Root cause of cargo-ship teleporting (InserterRenderSystem camera gate)" | L1 | MOVE the method part (live-probe A/B) to playtest; retire the closed-bug narrative or put it in game docs beside the system | 2026-07-08 / BugReport_20260720 | - | sourced | low |
| PM-22 | index-editor-play-mode.md:12, memories/wsay-voice-notifications.md | "Global Claude hooks speak via wsay on notification/stop" | L1 | CUT: machine-local config (one user's `~/.claude`), not a project lesson | none | - | sourced | low |
| PM-23 | index-testing-tooling.md:36, memories/enterworktree-cuts-from-master.md | "that default is right: no reset needed" | L1 | CUT: a memory that says there is nothing to do | w1137 | - | sourced | low |
| PM-24 | SKILL.md:113 and :120 | same memory `mod-build-and-built-player-testing.md` twice | D1 | MERGE into one line | w485, w1227 | - | measured | low |
| PM-25 | SKILL.md:45, memories/feedback-discord-completion-notify-lothsahn.md | "ONLY when running in ffbox ... post one extremely brief `@lothsahn` FYI" | P1 | KEEP the rule. Move it to where ffbox runs read it (ffbox prompt or index-ffbox.md) so interactive sessions stop loading it | Ben 2026-08-02/03 (message 1533919898323914872), 2026-09-12 scope | OWNER-RULE | sourced | med (see PM-01 measurement) |
| PM-26 | memories/feedback-restart-unity-on-your-own-authority.md (4.6 KB), drive-interactive-verification.md (4.1 KB) | "Ben 2026-09-24, emphatic — agents have full authority to restart their own Unity editor" | D1, B1 | MERGE into CLAUDE.md:39-45 (which already says it) and keep the startup-dialog quick reference in editor-ops | Ben 2026-09-24; 2026-09-10 redundant approval interrupted an overnight run | OWNER-RULE: merge, keep meaning | sourced | low |
| PM-27 | SKILL.md:22 (790 B), memories/feedback-beast-work-goes-through-a-sandbox.md (10.4 KB) | "standing pool of 4 — reuse an idle one ... never create per feature" | O1 | KEEP the rule; cut the memory's history (pool sizes, legacy paths) to the current recipe | Ben 2026-09-23/25; w575 | OWNER-RULE | sourced | low |
| PM-28 | memories/save-compatibility-hard-rule.md (6.8 KB) | "HARD RULE: save compatibility" | D1 | KEEP as the "full rule" that CLAUDE.md:367 cites; drop SKILL.md:32 (CLAUDE.md already loads it in every session) | Ben 2026-09-28, 0.50.0.45 could not load 0.50.0.35..44 saves (Player 200→224 B) | OWNER-RULE | sourced | low |
| PM-29 | memories/* frontmatter | `originSessionId: 5283ba8b-...` in 26 files | O1 | CUT the dead session ids (a reader cannot resolve them) | none | - | measured | low |

Boosters are rare (measured): SKILL.md has 2× EVERY, 1× MUST, 1× NEVER, 1× "HARD RULE"; the memories have 30× EVERY, 6× MUST, 1× ALWAYS. B1 is a small problem here. The ones worth fixing are tied to rituals (PM-11).

### Target structure and sizes (estimates)

| Piece | Now | After | How |
|---|---|---|---|
| description | ~520 B | ~300 B | topic triggers only (PM-01) |
| SKILL.md | 47.7 KB | ~5 KB | Purpose (2 lines). One line per index with when to open it (7 indexes). ~12 standing rules that live nowhere else, ≤160 B each, e.g. carry-over-merges (w905), no desync hunts on plain -ffAgentControl, every Unity launch takes a slot (w469), never print a secret file, capture output once. Maintenance rule (≤160 B per entry, no copies of CLAUDE.md/evidence-gate, retire when superseded) |
| index-ecs-burst.md (new) | (21 KB inside SKILL.md) | ~7 KB | 40 entries × ~170 B; later fold the desync classes into game docs beside their guard tests |
| index-fleet.md (new) | (spread over SKILL.md) | ~2 KB | BEAST sandbox, M5 driving, networked proof, low battery, slot pool |
| index-testing-tooling.md | 53 KB | ~15 KB | ~90 entries after retirements × 160 B |
| index-gameplay-diagnosis.md | 41 KB | ~12 KB | ~75 entries × 160 B |
| index-editor-play-mode / unity-mcp / ffbox | 21 KB | ~7 KB | one-line entries; ffbox gets the 5 ffbox lines from SKILL.md and the completion note |
| memories/ | 1,143 KB, 338 files | ~950 KB, ~290 files (guess) | Retire 24 self-marked (96 KB) and ~10 obsolete/duplicate files. Merge 16 lab logs (142 KB) into ~3 grouped files (~50 KB). Fix the 14 16-UPS files |
| Load per dev task that follows the description | 47.7 KB (~11.9K tok), ×2 with the end re-read | ~5 KB only when a topic matches | −42 KB (~10.6K tokens) per invocation |

### Top 5 changes (project-memory)

1. PM-01 + PM-25: drop "start and end of every task" from the description; put the fixture rule in playtest and the completion note in the ffbox prompt. Saves ~12-24K tokens on every dev task that follows the description. OWNER-RULE meaning is kept.
2. PM-02 + PM-03: cut SKILL.md from 47.7 KB to ~5 KB. Move the ECS/Burst section and the fleet/ffbox entries to on-demand indexes; remove the 11 duplicates of CLAUDE.md/evidence-gate.
3. PM-04, PM-05, PM-06, PM-09, PM-10, PM-15: fix the facts that are now false and the two owner-rule contradictions (build clean-up w3686 vs w913; BEAST Steam builds vs the w1639 urgent lane). These actively mislead today; 35% of the sample states a false fact.
4. PM-11 + PM-08 + PM-12: remove the per-run rituals ("before EVERY test run", "every relaunch", "start of every orchestration lane", "pmset before every leg"). Code now enforces the Burst case (BurstPrefGuard, NoCodeTurnsBurstPrefOffGuardTest).
5. PM-18 + PM-19 + PM-20: one-line index entries (≤160 B), retire the 24 self-marked "history" files and merge the 16 dated lab logs. Indexes drop from 115 KB to ~45 KB, and the pile stops growing by appending a new day file.

### 2e. watch-video, playtest, drive-game, determinism-audit (part D)

#### C2 part D: watch-video, playtest, drive-game, determinism-audit

Scope: `plugins/ff-agents/skills/{watch-video,playtest,drive-game,determinism-audit}` in the agent9 clone of final-factory-agents. I checked game paths against the game repo at HEAD 63b4bf8 with `git ls-tree`, because the working tree is sparse. Nothing in either repo was edited.

## 1. Size table (measured)

| File | Bytes | ~Tokens (B/4) | Lines | Loaded | Incident-marked share* |
|---|---:|---:|---:|---|---:|
| watch-video/SKILL.md | 45,541 | 11,385 | 454 | on skill invoke | 81% (50 unique w-ids) |
| playtest/SKILL.md | 44,351 | 11,088 | 538 | on skill invoke | 37% (27 w-ids) |
| drive-game/SKILL.md | 35,523 | 8,881 | 436 | on skill invoke | 37% (23 w-ids) |
| drive-game/recipes.md | 65,517 | 16,379 | 742 | on demand | 42% (41 w-ids) |
| determinism-audit/SKILL.md | 24,221 | 6,055 | 183 | on skill invoke | 67% (31 w-ids) |
| determinism-audit/gotchas.md | 184,756 | 46,189 | 1,966 | on demand (TOC alone 7,680 B) | 51% (126 w-ids) |
| **The 4 SKILL.md files** | **149,636** | **37,409** | | on invoke | |
| For comparison: game CLAUDE.md | 33,956 | 8,489 | 419 | every session | |

\* "Incident-marked share" is the bytes of paragraphs or blocks that carry a w-id, a date, "measured" or a machine name. I counted these with a script, so the number is an upper bound on "incident log" (some marked paragraphs are durable how-to that cites its source). For a stricter count I used explicit section ranges:
- watch-video "Recording notes", L96-310: 23,087 B (51% of the file)
- playtest incident sections, L183-313: 11,634 B (26%)
- drive-game "MANDATORY preflight", L10-101: 5,886 B (17%)

Durable how-to vs. incident log, as an estimate (guess, based on the counts above):

| File | How-to | Incident log |
|---|---:|---:|
| watch-video | ~40% | ~60% |
| playtest | ~60% | ~40% |
| drive-game | ~60% | ~40% |
| determinism-audit SKILL | ~35% | ~65% |
| gotchas.md | | ~90% (its own first line says so: "Dated, hard-won findings") |

A playtest session usually loads playtest and drive-game together, and often watch-video too. That is about 31k tokens of skill text before the first tool call (measured: the sum of the three files divided by 4).

## 2. Findings

Columns:
- **Cat** is the BRIEF category code.
- **OR** is OWNER-RULE.
- **Lbl** is the label: m = measured, s = sourced, g = guess.

| id | file:line | quote (<=20 words) | Cat | Action | Incident it rests on | OR | Lbl | Risk (+ how to measure if high) |
|---|---|---|---|---|---|---|---|---|
| WV-01 | watch-video/SKILL.md:96-310 | "Recording notes" (per-machine capture traps: w375, w1934, w2408 ... w6282) | O1/L1 | MERGE into on-demand `capture-traps-windows.md` + `capture-mac-linux.md` + `game-frames.md`; SKILL.md keeps a 6-line index "symptom → file" | w375, w1934, w2408, w2380, w1086, w5282, w8070, w1058, w3993, w2790, w5125, w1667, w4940, w1232, w2195, w5040, w1067, w1335, w1332, w6315, w6982, w1488, w2348, w4807, w4883, w6282 | no | m (23,087 B) | low (moves the text and keeps it) |
| WV-02 | watch-video/SKILL.md:149 | "At 16 UPS a heartbeat is 3.75 frames" | L1 | REWRITE: derive from `SimulationRate.DefaultUpdatesPerSecond` (now 20, so 3 frames at 60 fps) | w4404 changed 16→20 UPS (SimulationRate.cs:25) | no | s | low |
| WV-03 | watch-video/SKILL.md:211 | "a develop player" | L1 | REWRITE as "a master player" or cut | develop retired in w1137 | no | s | low |
| WV-04 | watch-video/SKILL.md:73 | "Not beside another worker's timed run" bench-lock paragraph | D1 | CUT to one line: "a clip is a timed run: the harness refuses it without a bench ticket (Bench-Lock.md)" | w1750 (lothsahn quote) | yes (keep meaning) | m (in 6 files: drive-game, editor-ops, playtest, unity-ui, watch-video, memory feedback-built-players-run-from-the-slot-pool) | low: the guard enforces it |
| WV-05 | watch-video/SKILL.md:24 | "Where review media goes" | D1 | MERGE into evidence-gate checklists/visual.md (owner); leave a 1-line pointer here | w309 (Lothsahn 2026-10-03) | yes | m (4 copies: watch-video, drive-game:311, playtest:337, evidence-gate visual.md) | low |
| WV-06 | watch-video/SKILL.md:15-22 | "Screenshots alone do not count" (the VFX video rule) | D1 | KEEP here as the owner copy; CUT the copies in playtest:328 and drive-game:301 to a pointer | Ben 2026-09-29 (game CLAUDE.md:212) | yes | m (3 skills + CLAUDE.md) | low |
| WV-07 | watch-video/SKILL.md:26-31 | "you are the one who looks" | KEEP | KEEP (2 lines) | 2026-10-02: three fixes merged on wrong evidence | no | s | n/a |
| WV-08 | watch-video/SKILL.md:33-42 | "Live view first" | KEEP/O1 | SIMPLIFY the quote block to the rule plus its source | Ben, w1498 quote | yes | s | low |
| WV-09 | watch-video/SKILL.md:339-363 | "Then look at it" 5-step review order | P1 | SIMPLIFY: keep the goal (hunt for what should not be there, against the approved clip) and the w1032 rule; drop the numbering | w1032 | no | s | med: a missed artefact. Measure: re-run watch_video on 2-3 past VFX clips that had known defects and check the review still flags them |
| WV-10 | watch-video/SKILL.md:8 | "Never search a disk for them ... Stop messing with my c:" | D1 | MERGE: state once in the harness prompt (it already does: "never search a disk for them"); cut from the 4 skills | owner quote (C: drive) | yes | m (4 files: watch-video, drive-game, unity-ui, evidence-gate) | low: the harness refuses C: scans |
| WV-11 | watch-video/SKILL.md:386-423 | Gemini key, cost, limits; never print the key | KEEP | KEEP (security plus a spend boundary) | w154, w6982, w195/w196 | no | s | n/a |
| WV-12 | watch-video/SKILL.md:425-442 | 2026-09-29 validation tables | O1 | MERGE into `validation-2026-09-29.md` (on demand) | 2026-09-29 validation run | no | s | low |
| WV-13 | watch-video/SKILL.md:444-448 | "Not built yet" | O1 | CUT (roadmap, not how-to); move to an issue or the spec | none found | no | s | low |
| WV-14 | watch-video/SKILL.md:312-337, 365-384 | options table, flag table | KEEP | KEEP: durable, measured flags | flag table carries its own measurements | no | m | n/a |
| PT-01 | playtest/SKILL.md:7-10 | "Multi-machine orchestration is the default ... Local tests ... do not substitute for remote coverage." | C1/P1/D1 | REWRITE: scope it to multiplayer acceptance ("an MP fix is accepted on two machines; a PR's scripted MP check may run on one computer, w4596"); keep one copy (determinism-audit) | Ben 2026-09-20, memory feedback-prove-over-live-networked-machines: "you are supposed to be orchestating work using all machines" | **OWNER-RULE** | m (word-for-word in 3 skills, placed above the H1) / s (conflicts with determinism-audit:103-110 w4596, CLAUDE.md:325 w1692 and playtest:62) | high: an MP regression accepted on one box. Measure: count MP-fix PRs since w4596 that passed single-computer checks and later desynced on two machines (desync reports by PR) |
| PT-02 | playtest/SKILL.md:57-60 | "⛔ Run the drive-game MANDATORY preflight before every boot" | B1/V1/D1 | CUT (drive-game owns it; see DG-01) | null-scene boot stall (sourced in drive-game; no w-id) | no | s | low |
| PT-03 | playtest/SKILL.md:18 | "Standing authorization" | D1 | CUT to a pointer to CLAUDE.md "Command execution and approvals" | Ben 2026-09-10 (memory drive-interactive-verification) | yes (keep meaning) | s | low |
| PT-04 | playtest/SKILL.md:29 | "CLAUDE.md 🔌 rule" | L1 | REWRITE: name the CLAUDE.md section; CLAUDE.md has no 🔌 marker | none found | no | m (grep of CLAUDE.md: 0 hits) | low |
| PT-05 | playtest/SKILL.md:65 | "A focused 16-UPS scenario" | L1 | REWRITE: "20 UPS" or drop the number | w4404 (16→20) | no | s | low |
| PT-06 | playtest/SKILL.md:91 | develop-until-w1137 history note | L1/O1 | CUT | w1137 | no | s | low |
| PT-07 | playtest/SKILL.md:124-137 | "Enforced since w4167 ... FF Factory's shell guard refuses" plus slot pool and w576 text | D1 | SIMPLIFY to 1 line: "the shell guard refuses a player outside a slot: `player_slots.py take`" | w4167 (lothsahn), w576, w1196, w1222 | yes (keep meaning) | m (slot-pool text in 5 files; "Enforced since w4167" in 2; also CLAUDE.md:226) | low: code guard |
| PT-08 | playtest/SKILL.md:143-157 | session-file binding; "127.0.0.1, never localhost" | D1/KEEP | KEEP here as the owner copy (built-player-channel.md); CUT drive-game:129 | w1856, w5557, w6520, w1232 | no | m (2 copies) | low |
| PT-09 | playtest/SKILL.md:148 | `Tools/AgentKit/<platform>/ff-agent` | L1 | REWRITE: the path is not in the repo (AgentKit is now fetched by Assets/Editor/AgentKitFetch.cs and AgentKitPostBuild.cs); name where the binary lands | w6520 (ff-agent measured failing) | no | m (git ls-tree: no Tools/AgentKit) / g (where it now lands) | low |
| PT-10 | playtest/SKILL.md:183-313 | input-trap sections (4x speed, Esc menu, chords, clipboard, timing, demo, lab lock, real-click lane) | O1 | MERGE into `built-player-input-traps.md` (on demand); a symptom index stays | w931 (Ben), w1012 (beast 2026-10-11), w1122, w2470, w5087, w5135, w3988, w3208 | some (w931 Ben) | m (11,634 B) | low |
| PT-11 | playtest/SKILL.md:199 vs drive-game/SKILL.md:140-155 | "Never send OS mouse or keyboard input ... to a built player on a shared machine" | C1 | REWRITE both: say when read_os_cursor.ps1 (it moves the mouse and sends Alt via keybd_event) is allowed (editor or own machine only) | w1012 (Esc strands session); w980 / PR #1659 (OS cursor) | no | s | med: someone's desktop gets input. Confirm by reading read_os_cursor.ps1 before the rewrite |
| PT-12 | playtest/SKILL.md:173-176 | desync report upload rule | D1 | MERGE into determinism-audit (owner); keep a pointer | feedback-no-desync-hunts-on-plain-agent-control (memory) | no | m (3 skills; the memory name is in 5 files) | low |
| PT-13 | playtest/SKILL.md:348 | "open every image with view_image" | L1 | REWRITE: name both tools (Read in Claude Code, view_image in Codex) or say "open each image" | none (Codex-only tool name) | no | s | low |
| PT-14 | playtest/SKILL.md:370-440 | drive → observe → judge loop (numbered) | P1 | SIMPLIFY: goal, stop condition and evidence of done; keep the file:line facts (upgrade input, placement, asteroid anchor) | none found for the ordering | no | g | low |
| PT-15 | playtest/SKILL.md:460-490 | visual episodes, 6 steps | KEEP | KEEP numbered (order matters: record, then play back, then review) | the 020 harness design | no | s | n/a |
| PT-16 | playtest/SKILL.md:495 | `~/Library/...` session dir | L1 | REWRITE: give the per-OS path (Windows `%USERPROFILE%\AppData\LocalLow\...`) or point to `game_data.py` | none (macOS-only path in a cross-platform skill) | no | s | low |
| PT-17 | playtest/SKILL.md:511-526 | Codex delegation paragraph: `gpt-5.6-terra` at medium effort | M1/L1 | SIMPLIFY: "delegate a fully specified leg when its output would bloat your context"; drop the pinned model id (the agent definitions own the model) | none found | no | s | low |
| PT-18 | playtest/SKILL.md:526 | "Check delegated results against observe.state and the journal before using them" | V1 | SIMPLIFY into the done criterion ("a result counts when observe.state shows it"); no separate ritual | none found | no | g | low |
| PT-19 | playtest/SKILL.md:528-538 | cleanup checklist (SC-006) | KEEP | KEEP | SC-006 leftover state (players left running) | no | s | n/a |
| PT-20 | playtest/SKILL.md:492-509 | bug report template | KEEP | KEEP | none needed (format) | no | s | n/a |
| DG-01 | drive-game/SKILL.md:10-101 | "⛔ MANDATORY preflight — run BOTH checks, every time ... No exceptions: every driving failure ... has been one of these" | B1/V1/P1 | REWRITE as "when a boot stalls, or before calling the editor wedged: read active_scene and two frameCount reads", plus the traps table as a diagnosis table | null scene stalls the boot forever (sourced in the text); "every failure" is an unsourced generalisation | no | m (5,886 B; repeated at playtest:57 and step 2 at L275) / s | med: a stalled boot goes unseen. Measure: grep the transcripts for drive sessions that wedged with no preflight before and after the rewrite (search_transcripts "active_scene") |
| DG-02 | drive-game/SKILL.md:103-138 | built player: slot pool, w4167 guard, bench lock, ff-leftovers, w576 | D1 | MERGE into playtest `built-player-channel.md`; keep 1 line here | w4167, w1750, w1196, w1222, w576, w1232, w1856 | yes (keep meaning) | m (each paragraph duplicated in playtest) | low |
| DG-03 | drive-game/SKILL.md:171 | "k needs 16·k fps ... 60 Hz reaches 3.75x at most" | L1 | REWRITE: 20·k fps, 3x at 60 Hz; better, derive from SimulationRate | w4404 | no | s | low |
| DG-04 | drive-game/SKILL.md:157-178 | 4x game speed section | D1 | MERGE with playtest's copy (one owner) | w931 (Ben) | yes | m (2 copies) | low |
| DG-05 | drive-game/SKILL.md:174 | "Set the state a check needs; never wait for it in game time" | KEEP | KEEP | lothsahn w5282 | **OWNER-RULE** (keep) | s | n/a |
| DG-06 | drive-game/SKILL.md:180-236 | unity-bridge.py fixed commands | D1/KEEP | KEEP the rule; cut the CLAUDE.md:169 restatement down to a pointer, or the other way round | lothsahn w4966 | **OWNER-RULE** (keep) | s | low |
| DG-07 | drive-game/SKILL.md:216-218 + 289 | `dev_command.trigger` (escape, key:) vs ffauto `pointer.holdkey\|Escape` | T1/C1 | SIMPLIFY: name ffauto as the route; keep the trigger file only for "no Roslyn / no ffauto" (DevCommandWatcher.cs says it exists for that). CLAUDE.md:165-168 says not to substitute trigger files on your own initiative | w5059 (Escape through ffauto); DevCommandWatcher.cs header | no | s | low |
| DG-08 | drive-game/SKILL.md:275-293 | "Standard workflow" 7 steps; step 2 "Run the MANDATORY preflight ... now" | P1/D1 | CUT to the 2 steps whose order matters (pin the instance before play mode; enter play mode before ffauto); editor-ops owns pinning | none found for the full order | no | g | low |
| DG-09 | drive-game/SKILL.md:238-273 | Step() pump rules (≤600 per call, wall-clock holds, stallGated) | KEEP | KEEP | 2800/3000-step bridge wedge (measured in text) | no | s | n/a |
| DG-10 | drive-game/SKILL.md:200-210 | execute_code: fully qualified names | KEEP | KEEP | w4501: 13 failed calls | no | s | n/a |
| DG-11 | drive-game/SKILL.md:297-311 | quote blocks (ui-screenshot-worst-case memory, video rule, publish_review) | D1 | CUT to pointers (unity-ui, watch-video, evidence-gate own them) | memory ui-screenshot-worst-case-before-done; Ben 2026-09-29; w309 | yes (pointers keep meaning) | m | low |
| DG-12 | drive-game/SKILL.md:376-404 | TestJobManager.ClearStuckJob reflection recovery | D1 | MERGE into editor-ops recovery (owner) | stuck test job (no w-id in text) | no | g (did not diff it against editor-ops recovery.md) | low |
| DG-13 | drive-game/recipes.md:10-15 | "ffauto availability is branch-dependent ... Before w1137 it lived on develop only" | L1 | CUT | w1137 | no | s | low |
| DG-14 | drive-game/recipes.md:427 | "`FFTimeData.simulationElapsedTime * 16` (the 16 UPS heartbeat)" | L1 | REWRITE: use `SimulationRate.DefaultUpdatesPerSecond` (CLAUDE.md: never write a heartbeat count as a literal); a copied snippet is 20% wrong today | w4404 | no | s | med: a wrong heartbeat in a copied snippet. Check by evaluating it once in play mode against the heartbeat counter |
| DG-15 | drive-game/recipes.md:378-742 | dated recipes ("develop 0.50.0.90", "develop 8caa350be"; w762 ... w6693) | O1 | MERGE into `recipes-dated.md`; recipes.md keeps the menus, movement, research and saves sections | w762, w1218, w870, w1229, w1241, w827, w1047, w2497, w3194, w3232, w4744, w4814, w5354, w6693 | no | m | low (already on demand) |
| DG-16 | drive-game/SKILL.md:8 | Scripts header "Never search a disk" | D1 | CUT (see WV-10) | owner quote | yes | m | low |
| DA-01 | determinism-audit/SKILL.md:7-10 | "Multi-machine orchestration is the default" block above the H1 | D1/C1 | KEEP the one owner copy here, scoped (see PT-01) | Ben 2026-09-20 | **OWNER-RULE** | m (3 copies) | high (as PT-01) |
| DA-02 | determinism-audit/SKILL.md frontmatter + L38-44 | description leads with "the paired two-editor localhost audit (ParrelSync ...)" | L1/S1 | REWRITE the description to lead with built-player pairs / request_pair (the body's main route); keep the ParrelSync route as one layer | the two-editor scripts' last commit is 9a2f4e41 (2026-12-03, a merge) | no | m (git log) / g (which route is used more) | med: skill routing. Measure: count request_pair vs. ParrelSync runs in the last 30 days' transcripts |
| DA-03 | determinism-audit/SKILL.md:75, 158 | "16.10 UPS", "N/16 s at 16 UPS", "That pair ran at 16 UPS" | L1 | REWRITE L75 to 20 UPS; mark L158 as history or cut | w4404 | no | s | low |
| DA-04 | determinism-audit/SKILL.md:112-131 | slot pool and bench text | D1 | SIMPLIFY to pointers; KEEP "Anything on BEAST runs inside an ffsb sandbox" | Ben 2026-09-23 | **OWNER-RULE** (keep) | m | low |
| DA-05 | determinism-audit/SKILL.md:133-143 | full-window comparison across 25 fields | KEEP | KEEP | 052 full-window rule (sourced in text) | no | s | n/a |
| DA-06 | determinism-audit/SKILL.md:172-183 | pre-launch checklist | P1/KEEP | KEEP the ticket → host → client order (it matters); un-number the rest | w4549, w4816, w3372, w3521, w3853, w4019, w7431 | no | s | low |
| DA-07 | determinism-audit/SKILL.md:64-170 | built-player acceptance incident paragraphs | O1 | MERGE into `pair-run-routes.md` (on demand) | w2491, w3278, w2697, w3635, w2259, w1306, w4596, w3372, w1014, w257, w7431 | no | m (67% incident-marked) | low |
| DA-08 | determinism-audit/gotchas.md:699-958 | linux-client-leg section | O1 | SPLIT into `gotchas/linux-legs.md`; cut history (L727 "Before w4549 build_player.sh took only mac\|win") | w4549 and its own w-ids | no | m (27,136 B) | low |
| DA-09 | determinism-audit/gotchas.md (whole) | 1,966 lines in one file; TOC 7,680 B | O1 | SPLIT by topic (linux-legs, hand-launched-host 17,213 B, big-save 9,203 B, worldgen 6,637 B, editor-pair, pre-w5297 0.50 line 3,947 B) so one topic loads | 126 w-ids | no | m | low |
| DA-10 | determinism-audit/gotchas.md:pre-w5297 section | 0.50 / pre-1.0 player-pair recipes | L1 | KEEP while pre-1.0 is cherry-picked; mark it with its end condition | w5297 | no | g | low |

Total: 14 WV + 20 PT + 16 DG + 10 DA = 60 rows. The 4 KEEP-only rows (WV-07, WV-11, WV-14, DG-09) could be folded if the parent needs exactly 50.

## 3. Target structure per skill (size estimates are guesses from the measured section sizes)

**watch-video** (now 45.5 KB, on invoke)
- `SKILL.md`, ~12 KB: when it applies (VFX rule: owner copy), the 4-step VFX flow, run options, flag table, "look at it" as a goal with the w1032 rule, Gemini key/cost/limits, and a symptom → reference index.
- `capture-traps-windows.md` ~10 KB, `capture-mac-linux.md` ~5 KB, `game-frames.md` (ffFeelFrames, heartbeat maths from SimulationRate) ~5 KB, `validation-2026-09-29.md` ~3 KB.
- Saving at invoke: ~33 KB (~8.3k tokens).

**playtest** (now 44.4 KB, on invoke)
- `SKILL.md`, ~14 KB: execution model, the editor vs. built-player table, the loop as goal plus stop plus evidence, visual episodes (numbered), bug template, cleanup.
- `built-player-channel.md` ~8 KB: owner of the slot pool, session binding and 127.0.0.1, absorbing drive-game:103-138.
- `built-player-input-traps.md` ~10 KB.
- MP acceptance moves to determinism-audit.
- Saving at invoke: ~30 KB (~7.6k tokens).

**drive-game** (now 35.5 KB, on invoke)
- `SKILL.md`, ~12 KB: stalled-boot diagnosis table (was the MANDATORY preflight), Step() rules, channels (bridge fixed commands as OWNER-RULE, execute_code, ffauto first, trigger file as fallback), the canonical screenshot recipe, Files.
- `input-traps.md` ~5 KB (OS cursor, Escape, unfocused Input System).
- `recipes.md` ~35 KB plus `recipes-dated.md` ~30 KB (both on demand).
- Saving at invoke: ~23 KB (~5.9k tokens).

**determinism-audit** (now 24.2 KB, on invoke)
- `SKILL.md`, ~9 KB: which route when (one computer for a PR's scripted check, w4596; two machines for acceptance, the owner rule scoped), the three layers, the full-window rule, the pre-launch checklist.
- `pair-run-routes.md` ~8 KB.
- `gotchas/` split into 6-8 topic files of 3-27 KB (total about the same, fewer loaded at once).
- Saving at invoke: ~15 KB (~3.8k tokens).

The four SKILL.md files would go from 149.6 KB to ~47 KB (~25.6k tokens saved whenever all four load; ~18k for the usual playtest + drive-game + watch-video set).

## 4. Top 5 changes by expected value

1. **Move watch-video's capture-trap log (L96-310, 23 KB measured) and validation tables into on-demand references.** This is the largest single cut on an invoked file (~6k tokens per invoke), and nothing is lost (WV-01, WV-12).
2. **One owner per repeated rule, with one-line pointers elsewhere.** This covers the bench lock (6 copies), slot pool (5), publish_review (4), video rule (3 + CLAUDE.md), disk-search quote (4), 4x speed (2) and session binding (2). The slot-pool and bench rules shrink to one line each because the shell guard enforces them (WV-04/05/06/10, PT-07/08/12, DG-02/04/11/16). Estimated ~12 KB across the invoked files (guess).
3. **Scope "Multi-machine orchestration is the default"** (OWNER-RULE, Ben 2026-09-20) to multiplayer acceptance, keep one copy, and settle its conflict with w4596 (a scripted MP check runs on one computer) and w1692 (any two free machines). This goes to Ben as a question (PT-01, DA-01). It changes behaviour most: today a local-first check reads as forbidden.
4. **Rewrite drive-game's "⛔ MANDATORY preflight ... every time ... No exceptions"** as a stalled-boot diagnosis table. That removes a booster with an unsourced "every failure" claim, plus its two repeats in playtest:57 and the Standard workflow step 2 (DG-01, DG-08, PT-02). Measure it as DG-01 says.
5. **Fix the stale and contradictory facts.**
   - 16 UPS appears in watch-video:149, playtest:65, drive-game:171, recipes.md:427 (a copyable snippet) and determinism-audit:75/158.
   - Develop-branch notes: recipes.md:10-15, playtest:91, watch-video:211.
   - `Tools/AgentKit` is absent from the repo.
   - The 🔌 marker and the `view_image` tool name.
   - The OS-input contradiction: read_os_cursor.ps1 vs. "never OS input".
   - The trigger-file vs. ffauto overlap.

   See WV-02/03, PT-04/05/06/09/11/13, DG-03/07/13/14 and DA-03. These are small in bytes but each one is a wrong answer waiting to happen.

## 3. Target structures (summary; detail in 2b-2e)

| Skill | SKILL.md keeps | On-demand references (new or reshaped) | SKILL.md after (guess) |
|---|---|---|---|
| unity-ui | layout rules, the gate order, owner rules once (Ben w894 move-only, w1399 critic), one pointer per tool | deck-tour.md about 22 KB, tour-traps.md about 18 KB, pr-lines.md about 6 KB, editor-checks.md about 4 KB plus a 2 KB pre-1.0 appendix, window-open.md about 4 KB; evidence-gate ui.md becomes a criteria list (77 KB to about 25 KB) | about 14 KB (from 135 KB) |
| editor-ops | pin, compile verdict (the one rule from AG-01), tests via test_select, recovery decision tree | recovery.md, cli-channel.md, long-runs.md, burst.md (now short, code-enforced), codex-fleet.md scoped (EO-35) | about 14 KB (from 78 KB) |
| ci-release | lanes (w1639), the done definition, release-status.py, notes and posting | notes-style.md, ci-failures.md, urgent-release.md, manual-build.md (absorbs mp-beta-deploy and m5-manual-build); checklists/release.md cut to criteria (CR-15) | about 13 KB (from 56 KB) |
| mp-beta-deploy | a 1.5 KB stub pointing to ci-release manual-build.md (unused since 2026-09-27) | none | about 1.5 KB (from 18 KB) |
| project-memory | when to read (scoped, PM-01), how to add, the two owner notes inline | indexes trimmed to one line per memory with correct counts; history and lab logs archived; stale facts fixed | about 5 KB (from 47.7 KB); indexes about 45 KB (from 115 KB) |
| watch-video, playtest, drive-game, determinism-audit | one owner copy per repeated rule; durable recipes | capture-traps.md (watch-video L96-310), playtest harness reference, drive-game recipes.md kept, gotchas.md split by topic | about 47 KB total (from 149.6 KB) |
| honest-coop-play | the goal, the post-w7344 resume path, hygiene | the role briefs (already references); game mechanics moved to HowToPlay | about 10 KB (from 16.8 KB) |
| deep-think | the ground-vs-anchor brief, Codex runtime notes | none (the agent rules live in the role) | about 4.5 KB (from 7.5 KB) |
| ui-critic role | the grading task, owner quotes once | design-rubric.md carries the narration | about 6 KB (from 13.5 KB) |

## 4. Top 10 changes by expected value

Expected value is tokens saved × how often the text loads, plus the behaviour each change unhobbles.

1. **project-memory loading rule (PM-01, PM-25).**
   - Replace "consult at the start and end of every Final Factory development task" with triggers scoped to where the lessons live (tests, play mode, the bridge, Burst NREs, mods).
   - Keep the fixture rule and the ffbox @lothsahn completion note where they bite: CLAUDE.md, or the ffbox harness prompt.
   - The rule dates from edde1d4c (2026-08-02), and no miss is recorded.
   - Saves about 12-24K tokens on every dev task, the largest frequency × size in scope.
   - **OWNER-RULE** (meaning kept); med risk. Measure first: check that the fixture rule and the note still appear in 10 sampled dev sessions after the change.
2. **Split unity-ui §4 (97.5 KB) into references and make evidence-gate ui.md a criteria list.**
   - Load at UI-task start drops from 212 KB to about 39 KB, saving about 43K tokens per UI task.
   - It also ends 8 contradicting copies of the `-ffAutomationRole solo` advice (UI-series).
   - Low-med risk, since the owner rules are kept verbatim once.
3. **Shrink the game CLAUDE.md Build & Test (9 KB) and Delegation (4 KB) sections to pointers plus owner lines (X-01, XR-01, XR-02).**
   - Saves about 2.6K tokens in every session, on every machine and every agent, including sessions that never touch Unity.
4. **Split editor-ops from 78 KB to about 14 KB.**
   - Prose already enforced by hooks and BurstPrefGuard becomes one line each.
   - Rewrite the "after EVERY code change you MUST" compile ritual (EO-25, V1/B1), since the Stop hook covers it.
   - Saves about 16K tokens per invoke, and editor-ops is invoked before most live-editor work.
5. **One compile-verdict rule (AG-01).**
   - build-verifier forbids `read_console` for the verdict, while both implementors, CLAUDE.md and editor-ops prescribe it.
   - Contradictions like this make agents re-verify twice. Settle it with the 3-planted-error test, then state it once.
6. **Scope the "Multi-machine orchestration is the default" banner (EO-01, EO-35, PT-01, DA-01, XR-03).**
   - It is copied into 3 skills and conflicts with w4596 and w1692.
   - As written it mandates remote fan-out for local work: the post's M1, +55% cost.
   - **OWNER-RULE** (Ben 2026-09-20), high risk. Ask Ben whether it is meant for built-player acceptance only, and keep one copy.
7. **Fix stale facts across the skills and memories.**
   - 16 UPS instead of 20 (since w4404): 14 memory files, plus the copyable snippet at drive-game recipes.md:427.
   - The retired develop branch: 25 memories, plus the mp-beta-deploy notes.
   - Also: the removed com.unity.pipeline (EO-20), Tools/AgentKit missing, a pinned gpt-5.6-terra, and the "M5 manual build is history" paragraph (CR-03).
   - Settle the two owner-rule contradictions in the memories (w913 vs w3686; Ben 2026-09-25 vs lothsahn w1639) with Ben and lothsahn.
   - The stale sample found 35% of memories stating a false fact, so this prevents wrong actions rather than saving tokens.
8. **The playtest, watch-video, drive-game and determinism-audit splits (149.6 KB to about 47 KB).**
   - Keep one owner copy each of the bench lock (6 copies), slot pool (5), publish_review (4) and video rule (3).
   - Rewrite drive-game's "⛔ MANDATORY preflight ... every time ... No exceptions" (DG-01, B1/V1) as a calm trigger-based check.
   - Saves about 18-26K tokens on the usual playtest skill set.
9. **Delegation M1 cleanup.**
   - Ask lothsahn whether CLAUDE.md:129-133 can say "encouraged" (his w2010 word) instead of "even when you could do it in a few calls" (AG-07, **OWNER-RULE**).
   - Rewrite the scout description to stop urging single-lookup delegation, which contradicts CLAUDE.md:123 (AG-04).
   - Merge scout into Explore (AG-05).
   - Weigh merging the two same-model implementors once measured (AG-06).
   - Saves small amounts in every session, and stops the +55% pattern on small jobs.
10. **ui-critic and design gate (UI-13, UI-14, UI-15, AG-17, AG-18).**
    - Keep the fresh critic (w1399, 4 of 4).
    - Stop re-running it on unchanged stills, and stop grading each still three times.
    - Cut the role from 13.5 KB to about 6 KB, with the owner quotes kept verbatim.
    - **OWNER-RULE**, high risk. Measure first with a re-grade of 5 unchanged stills.
    - Smaller items:
      - The ci-release/checklist dedupe (CR-15).
      - Folding mp-beta-deploy into ci-release (CR-24, MP-06).
      - The honest-coop-play description and its post-w7344 contradictions for a lane paused since 2026-09-26 (HC-01 to HC-03).
      - The deep-think effort contradiction (DT-01, AG-10).
