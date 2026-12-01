# Codex fleet operations

The main Codex task owns design, the queue, final verdicts, commits and pushes. Local native
children own bounded implementation or lookup legs. A worker cannot ssh to the other machines
(w7344: workers' ssh is refused); a step on another machine goes to the orchestrator for the ops
worker (say it in the report, or `mcp__machine__hand_up_requests`), or through the portal's scoped
operations (`timed_run` / `timed_place`, `request_pair`, `publish_attachment` + `fetch_attachment`).
A native child is not a remote worker merely because its prompt names M3 or BEAST.

**Required at lane start:** apply [Ben’s all-machines orchestration requirement](../../project-memory/memories/feedback-prove-over-live-networked-machines.md). Inventory the fleet, assign useful work across available machines, and plan real built-player acceptance on all of them before calling a gameplay/MP fix proven.

## Routing

| Work | Codex model / effort | Role |
|---|---|---|
| Orchestration and determinism decisions | gpt-6-astra / driver-selected | parent |
| Designed implementation | gpt-5.6-sol / medium | implementor |
| One focused lookup | gpt-5.6-luna / low | scout |
| Broad source exploration | gpt-5.6-terra / low | explore |
| Fully specified mechanical edits | gpt-5.6-terra / medium | mech-executor |
| Independent requested review angle | gpt-5.6-terra / high | reviewer |
| Hard-problem specialist via deep-think | gpt-6-astra / xhigh | deep-thinker |

Claude keeps its own role models. The game repo's `.codex/agents/*.toml` adapters carry Codex
settings; a plugin reload does not prove an already-running task has reloaded role definitions.
Inspect the callable role. If it is stale, give a native child a fresh bounded brief with explicit
model/effort and the role's full guardrails. Do not accept silent inheritance of the premium model.
Full-history forks may disallow model overrides in the active runtime; use a fresh brief then.

The repo's `Documentation/Crown-Jewel-Surfaces.md` remains binding. No remote shell, role choice,
or tool translation widens an implementor's ownership. Native workers are direct children. Remote CLI workers are separate processes owned directly
by the same driver and may not spawn children. The driver counts BOTH kinds against one fleet-wide
cap of four active agents including itself, records them in the queue, and reserves capacity before
launching. Only the driver commits or pushes.

## The fleet

| Machine | Route from a worker | Checkout | Use |
|---|---|---|---|
| M5 | local | `/Users/benryding/nevergames/FinalFactory` | driver; editor verification when idle |
| M3 | portal operations or the ops worker | `/Users/benryding/nevergames/FinalFactory` | macOS peer and bounded workers |
| BEAST | portal operations or the ops worker | `C:/Users/rydin/nevergames/FinalFactory` | Windows player builds and audit sweeps |

Since w7344 (2026-11-30) a worker's ssh is refused; only the portal's ops worker keeps `ssh m3` /
`ssh beast`. Do not diagnose a refused ssh or a sandbox DNS denial as a dead machine. Availability is
never a given: prove each machine's route, Codex CLI and login at the start of a lane rather than
assuming a previous lane's success carries over.

Before each lane, read the machine's branch, HEAD, working changes, existing job state and editor
state. One writer/build/editor owner per checkout. Never sync C# into a checkout while another
job owns its editor. Use an isolated checkout based explicitly on `origin/master` for concurrent
code work. Do not reset or clean shared state to manufacture parity.

Before a platform build, record the target machine's free bytes and the expected output, staging,
and incremental-build headroom. Fail the build plan early if those measured needs do not fit.
For the archive-and-cleanup rule, including streaming SHA-256 verification, literal-root process
checks, and fresh retry outputs, read [the standing fleet requirement](../../project-memory/memories/feedback-prove-over-live-networked-machines.md). On Windows, write a task-specific PowerShell
script and transfer it before archive or cleanup work; do not rely on nested quoted commands.

`scripts/fleet-sync.sh` in the game repo fast-forwards the fleet and checks exact HEAD parity.
It runs over ssh, so since w7344 it is the ops worker's to run: hand it up. Read it before use; verify each remote command's exit status, not just its final printed SHA.
BEAST normally receives a Git bundle because its game-repo GitHub credentials are unavailable.
M3 commands need `zsh -lc` for the Node/Codex PATH. Windows commands with quotes should be written
to a task-specific `.ps1` or `.sh` and moved with `publish_attachment` + `fetch_attachment` (a worker
cannot scp, w7344); nested quoting is fragile.

## Remote Codex workers

Distribute useful independent work to available remote machines while the driver owns the critical path. Use native local roles for tightly coupled local work; remote workers run on the assigned host, started by the ops worker or a portal `timed_run` (a worker's ssh is refused, w7344). A local child is not a substitute for the remote assignment.
For a remote worker, stage a bounded prompt on that machine, then use Codex's own CLI. A typical
Git Bash/macOS command is:

```sh
codex exec -C /absolute/checkout -m gpt-5.6-sol \
  -c model_reasoning_effort=medium --json \
  -o /absolute/job/final.txt - < /absolute/job/prompt.md > /absolute/job/events.jsonl 2>&1
```

Use native Windows paths under PowerShell and file-based input instead of complex inline prompts.
The prompt must include the implementor policy, owned files, design, required evidence, no child
spawns, no commit/push, preservation of other workers' changes, and editor ownership. `codex exec`
does not select the `implementor` role just because the model is Sol. Explicit model and effort are
mandatory; the remote user's default may still be Sol/xhigh. Do not reuse the old
`~/ff-worker/run-leg-local.sh`: it invokes `claude -p` and reads Claude credentials.

Keep a foreground job attached to a tool session that the driver can poll. For a long nested
`tools.exec_command`, use `text(await tools.exec_command({ ..., yield_time_ms: 1000 }))` so its
`session_id` is exposed, then poll that terminal with `tools.write_stdin`. `functions.wait` resumes
only the outer JavaScript cell; empty outer-cell output is not an exit status or evidence that the
host killed the command. Record job ID, PID, HEAD, model, log path, output path and real exit code.
Retain `thread.started.thread_id` for a deliberate `codex exec resume <id>` if needed; never resume
an arbitrary latest task. Bounded status waits must expose failure, completion and required input.
A scheduled monitor is appropriate only when continued monitoring was requested; use Codex's
automation tool, not a Claude `Monitor` command. A child cannot finish by promising to watch a job
later. The parent owns collection and reporting.

For archive verification and complete examples of terminal polling, see
[long tool sessions and archive verification](../../project-memory/memories/tool-session-polling-and-archive-verification.md).

## Unity and proof

Unity MCP works in Codex. Discover `mcpforunity://instances`, match the exact checkout path and
pin it; then run editor preflight. Tool availability is session-specific, and an instance id
belongs to one checkout — never carry one across. Expect preflight to find Burst disabled after a
launcher-driven start; enable and drain it before any verification.

Register the local stdio server with `codex mcp add UnityMCP -- <absolute-uvx> --from
mcpforunityserver==10.0.0 mcp-for-unity` only if no matching server is configured. Match the
installed Unity package version and verify the real editor connection. Machine-specific executable
paths belong in local configuration, not a shared Mac path committed for Windows.

For a remote editor use its local worker's MCP connection, or the project-scoped
`python scripts/unity-bridge.py ... --project-path <absolute-checkout>` run on that machine (by the
ops worker or a portal `timed_run`; a worker's ssh is refused, w7344) when the driver has no
remote MCP tool connection (`scripts/unity-cli.sh` and its `com.unity.pipeline` server were removed in w533). Explain the channel choice. Keep its structured recompile/test result and
verify a fresh compilation, Burst drain and imports. Never infer compilation from a green test or
clear dirty verification state on a failed refresh. The editor-ops skill has the full ritual.

No play-mode automation on M5 while Ben is using it unless he authorizes that run. Read
`pmset -g batt` before a long lane; on battery below 25%, checkpoint and follow the low-battery
workflow. Do not replace a failed or unrun witness with a previous sweep's success.
