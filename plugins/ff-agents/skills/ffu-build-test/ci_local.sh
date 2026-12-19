#!/usr/bin/env bash
# ci_local.sh [options] [PR] [BODY_FILE]: run every step of ffu CI's whole-workspace jobs here, before a push (w4917).
#
# Run it from an ffu checkout (an ffu slot: `eval "$(ffu-slot take ...)"`), after merging origin/main in, as CI tests a
# pull request merged into main. It reads .github/workflows/ci.yml at your HEAD (ci_local.py), so the steps cannot
# drift from CI's; a step key it does not know stops it with exit 2 and names the step. Each step prints one line,
# PASS, FAIL or SKIP (runner upkeep, with the reason), and logs to $TMPDIR/step-<job>-<NN>-<name>.log; a failed step
# prints its last lines. Every step runs, after a failure too, so one run names every red. A step that runs past its
# `timeout-minutes`, else CI_LOCAL_STEP_MINUTES (default 60), is ended and prints TIMEOUT, so no step hangs the run
# (w4987: a test of tools/ci-runners/postmerge_culprit.py hung for 20 min and more on BEAST). Every step runs with
# PYTHONUTF8=1, as CI's Linux Python writes UTF-8 (w4987: the PR body's emoji stopped the row-doc step on Windows).
# The jobs are main's batch on this OS, read from ci.yml (w8415): each job whose `if:` holds on a push to main and that
# needs no other job, on Linux check, check-oracle and check-release, on Windows check and test; macOS has no ffu runner
# (w6836), so a Mac runs the Linux ones, its own slow suite (slow-macos) in place of slow-linux, and a step CI runs on
# Linux only is NOT RUN there. A step (or a job: <job>-00-job) whose `if:` or `${{ }}` reads what a local run has no
# value for (steps.*, needs.*) prints SKIP with "NOT RUN" and the expression, and the summary counts them. Steps run
# with RUNNER_TEMP, TMPDIR, TMP and TEMP at $TMPDIR/rt, emptied at each run (TMPDIR must be your own temp folder, not
# /tmp; one run at a time per TMPDIR), short enough on macOS for the crash monitor's socket path (100 bytes).
# A failed step whose every failed test failed only for what this machine lacks (a GPU adapter, a crash monitor allowed
# to start: ci_local.py LACKS) prints SKIP with that reason and counts neither as passed nor as failed (w5994: a
# sandboxed, screen-locked m5). Any other failure in it keeps it FAIL.
#
#   PR         a pull request number: the steps see a pull_request event (event.json, github.event_name, and
#              check-release's previous build is the PR's base); its body is read with gh unless BODY_FILE is given
#   BODY_FILE  the PR body (the file you give `ff-pr push --body-file`); with it and no PR, a new pull request.
#              With neither, a push to main. The row checks (row_numbers.py, check_row_docs.py) live in the gate
#              job's build step, which reads steps.reuse / steps.sel and so is NOT RUN here: run them by hand (SKILL.md)
#   --jobs J   the jobs to run, comma-separated (default: main's batch on this OS, above; --list shows them)
#   --list     print the plan and run nothing
#   --all      also run the steps that pass only on Linux (sweep_target_test.sh)
#   --ci-cargo-env  keep the workflow's CARGO_INCREMENTAL and CARGO_PROFILE_DEV_DEBUG (left out by default: they
#              change how cargo builds, not what passes, and flipping them rebuilds your warm target)
#   --base B   the base branch (default main)
#
# Exit 0 when no step failed (the last line says "every step passed" only when none was SKIPPED for what this machine
# lacks or NOT RUN), 1 when one failed, 2 when the plan could not be made. Linux, macOS, Git Bash.
set -uo pipefail

here=$(cd "$(dirname "$0")" && pwd)
jobs="" list=0 extra=() pr="" body=""
while [ $# -gt 0 ]; do
  case "$1" in
    --jobs) jobs=$2; shift 2 ;;
    --base) extra+=(--base "$2"); shift 2 ;;
    --list) list=1; shift ;;
    --all | --ci-cargo-env) extra+=("$1"); shift ;;
    -h | --help) sed -n '2,36p' "$0"; exit 0 ;;
    -*) echo "ci_local.sh: unknown option $1" >&2; exit 2 ;;
    *)
      if [ -z "$pr" ] && [[ "$1" =~ ^[0-9]+$ ]]; then pr=$1
      elif [ -z "$body" ]; then body=$1
      else echo "ci_local.sh: one PR and one BODY_FILE at most" >&2; exit 2; fi
      shift ;;
  esac
done

repo=$(git rev-parse --show-toplevel 2> /dev/null) || { echo "ci_local.sh: run it inside an ffu checkout" >&2; exit 2; }
[ -f "$repo/.github/workflows/ci.yml" ] && [ -f "$repo/tools/check_sim_rules.sh" ] \
  || { echo "ci_local.sh: $repo is not an ffu checkout (no ci.yml or tools/check_sim_rules.sh)" >&2; exit 2; }

native() { if command -v cygpath > /dev/null; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }
# The worker's own temp folder (FF Factory sets TMPDIR; Git Bash may have only TMP or TEMP): /tmp may be closed to an
# agent sandbox on a Mac (w8415).
# On Windows the shared-/tmp refusal reads the native path: Git Bash mounts the process's own TEMP as /tmp (`usertemp`),
# so a worker's own F:/ffw/tmp/ffa-<id> reads as plain "/tmp" through `cygpath -u` and was refused (w9015, BEAST).
tmp=${TMPDIR:-${TMP:-${TEMP:-}}}
shown=$tmp
if command -v cygpath > /dev/null && [ -n "$tmp" ]; then
  shown=$(cygpath -m "$tmp")
  tmp=$(cygpath -u "$tmp")
fi
tmp=${tmp%/}
shown=${shown%/}
case $shown in
  "" | /tmp | /private/tmp | /var/tmp)
    echo "ci_local.sh: set TMPDIR to your own temp folder (FF Factory sets it); it is '${shown:-unset}', and $shown/rt is emptied at each run" >&2
    exit 2 ;;
esac
run_dir="$tmp/ci-local-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$run_dir"
# The steps' RUNNER_TEMP and temp folder: short, as check_temp_leaks.sh makes ffu-leak-check.XXXXXX in it and the crash
# monitor's socket (ffu-crash-<pid>-<ms>.sock, about 36 bytes) must fit in 100 bytes below that; longer, the monitor
# falls back to /tmp, which a Mac's agent sandbox refuses ("crash monitor: Operation not permitted", w5591, w8364).
runner_temp="$tmp/rt"
# emptied at the start of each run (a runner empties RUNNER_TEMP at each job): an earlier run's leftovers would fail the
# leak checks. Two runs at once in one TMPDIR would empty each other's: run one at a time per temp folder.
[ "$list" = 1 ] || rm -rf "$runner_temp"
mkdir -p "$runner_temp"
if [ "$(uname -s)" = Darwin ] && [ "${#runner_temp}" -gt 41 ]; then
  echo "note: $runner_temp is ${#runner_temp} bytes, over the 41 the crash monitor's socket path leaves; its tests may fall back to /tmp" >&2
fi
# A runner's tool cache, outside the temp folder: without it pg_cluster.sh unpacks PostgreSQL into TMPDIR/ffu-ci, and
# check_temp_leaks.sh fails the Postgres step for that folder (w8415, measured on m3).
export RUNNER_TOOL_CACHE="${RUNNER_TOOL_CACHE:-$(native "$tmp/tool-cache")}"
mkdir -p "$RUNNER_TOOL_CACHE"

# Windows: python3 may be the WindowsApps Store stub (exit 49), and CI's steps call python3 by that name.
PY=python3
if ! python3 -c '' > /dev/null 2>&1; then
  real=$(command -v python) && python -c '' > /dev/null 2>&1 \
    || { echo "ci_local.sh: no working python3 or python on PATH" >&2; exit 2; }
  mkdir -p "$run_dir/pybin"
  printf '#!/bin/sh\nexec "%s" "$@"\n' "$real" > "$run_dir/pybin/python3"
  chmod +x "$run_dir/pybin/python3"
  export PATH="$run_dir/pybin:$PATH"
  PY=python
fi

# cargo and cmake on PATH, as CI's setup steps put them (left out of the plan as runner setup): the toolchain in
# CARGO_HOME or ~/.cargo, else FF Factory's shared one under $FF_WORKER_ROOT/tools (lothdesktop); on Windows cmake for
# SDL3's build from there, else Visual Studio's, as the Windows jobs' first step finds it with vswhere.
unixp() { if command -v cygpath > /dev/null; then cygpath -u "$1"; else printf '%s\n' "$1"; fi; }
tools=""; [ -n "${FF_WORKER_ROOT:-}" ] && tools="$(unixp "$FF_WORKER_ROOT")/tools"
if ! command -v cargo > /dev/null; then
  for c in "${CARGO_HOME:-$HOME/.cargo}" ${tools:+"$tools/cargo"}; do
    c=$(unixp "$c")
    if [ -x "$c/bin/cargo" ] || [ -x "$c/bin/cargo.exe" ]; then
      export PATH="$c/bin:$PATH" CARGO_HOME="$c"
      r="$(dirname "$c")/rustup"
      if [ -z "${RUSTUP_HOME:-}" ] && [ -d "$r/toolchains" ] && [ ! -d "$HOME/.rustup/toolchains" ]; then
        export RUSTUP_HOME="$r"
      fi
      break
    fi
  done
fi
command -v cargo > /dev/null || { echo "ci_local.sh: cargo is not on PATH; see ffu-build-test, the toolchain" >&2; exit 2; }
if ! command -v cmake > /dev/null && command -v cygpath > /dev/null; then
  for d in ${tools:+"$tools"/cmake-*/bin}; do
    [ -x "$d/cmake.exe" ] && { export PATH="$d:$PATH"; break; }
  done
  if ! command -v cmake > /dev/null; then
    vswhere="$(unixp "${ProgramFiles:-C:/Program Files} (x86)")/Microsoft Visual Studio/Installer/vswhere.exe"
    [ -x "$vswhere" ] && vs=$("$vswhere" -latest -products '*' -property installationPath | tr -d '\r') \
      && export PATH="$(unixp "$vs")/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin:$PATH"
  fi
  command -v cmake > /dev/null || echo "note: no cmake on PATH; ffu-client's SDL3 build will fail" >&2
fi

[ -n "$body" ] && body=$(native "$(cd "$(dirname "$body")" && pwd)/$(basename "$body")")
args=(plan --repo "$(native "$repo")" --out "$(native "$run_dir")" --runner-temp "$(native "$runner_temp")" ${extra[@]+"${extra[@]}"})
[ -n "$jobs" ] && args+=(--jobs "$jobs")
[ -n "$pr" ] && args+=(--pr "$pr")
[ -n "$body" ] && args+=(--body-file "$body")
"$PY" "$here/ci_local.py" "${args[@]}" || exit 2

if ! git -C "$repo" merge-base --is-ancestor origin/main HEAD 2> /dev/null; then
  echo "note: HEAD does not hold origin/main; CI tests your PR merged into main, so merge origin/main in first" >&2
fi
# The output folders steps make in the checkout (lavapipe-captures, warp-captures, crosscheck-out): those absent before
# the run move beside the logs after it, so your tree stays clean and `ffu-slot release` is not refused (w8434).
# A folder git tracks (warp-captures/) already exists, so it stays: after the run its rewritten tracked files are restored
# and the untracked files the run added are moved to the run folder, so `git status --short` is as it was (w9992).
outputs=""; tracked=""
st="$tmp/pre-status"; mkdir -p "$st"
for d in lavapipe-captures warp-captures crosscheck-out; do
  if [ ! -e "$repo/$d" ]; then outputs="$outputs $d"
  elif [ -n "$(git -C "$repo" ls-files -- "$d" | head -n 1)" ]; then
    tracked="$tracked $d"
    git -C "$repo" diff --name-only -- "$d" | sort > "$st/$d.mod"
    git -C "$repo" ls-files --others --exclude-standard -- "$d" | sort > "$st/$d.new"
  fi
done

# The step timeout: coreutils timeout (Linux, Git Bash; gtimeout from Homebrew's coreutils on macOS), else none.
step_minutes=${CI_LOCAL_STEP_MINUTES:-60}
tmo=$(command -v timeout || command -v gtimeout || true)
[ -z "$tmo" ] && [ "$list" = 0 ] && echo "note: no timeout or gtimeout on PATH; a step that hangs is not ended" >&2

fails=0 n=0 lacked=0 unread=0
while IFS=$'\t' read -r verdict slug third name mins; do
  n=$((n + 1))
  if [ "$verdict" = SKIP ]; then
    case $third in "NOT RUN"*) unread=$((unread + 1)) ;; esac
    printf 'SKIP  %-52s %s\n' "$slug" "($third)"
    continue
  fi
  if [ "$list" = 1 ]; then
    printf 'RUN   %-52s %s\n' "$slug" "$name"
    continue
  fi
  log="$tmp/step-$slug.log"
  start=$(date +%s)
  m=$step_minutes; [ "${mins:--}" != - ] && m=$mins
  if [ -n "$tmo" ]; then
    "$tmo" -k 30 "${m}m" bash --noprofile --norc "$third" < /dev/null > "$log" 2>&1
  else
    bash --noprofile --norc "$third" < /dev/null > "$log" 2>&1
  fi
  rc=$?
  secs=$(($(date +%s) - start))
  if [ "$rc" = 0 ]; then
    printf 'PASS  %-52s %5ss  %s\n' "$slug" "$secs" "$name"
  elif [ -n "$tmo" ] && { [ "$rc" = 124 ] || [ "$rc" = 137 ]; }; then
    fails=$((fails + 1))
    printf 'TIMEOUT %-50s %5ss  ended after %s min  %s\n' "$slug" "$secs" "$m" "$name"
    echo "      log: $log; its last lines:"
    tail -n 30 "$log" | sed 's/^/      | /'
  elif why=$("$PY" "$here/ci_local.py" classify --log "$(native "$log")" 2> /dev/null); then
    # every failed test failed only for what this machine lacks (no GPU adapter, no crash monitor; w5994): not passed
    lacked=$((lacked + 1))
    printf 'SKIP  %-52s %5ss  %s\n' "$slug" "$secs" "($why)"
    echo "      log: $log"
  else
    fails=$((fails + 1))
    printf 'FAIL  %-52s %5ss  exit %s  %s\n' "$slug" "$secs" "$rc" "$name"
    echo "      log: $log; its last lines:"
    tail -n 30 "$log" | sed 's/^/      | /'
  fi
done < "$run_dir/plan.tsv"

for d in $outputs; do
  [ -d "$repo/$d" ] && mv "$repo/$d" "$run_dir/" && echo "$d: $run_dir/$d"
done

for d in $([ "$list" = 0 ] && echo $tracked); do
  { git -C "$repo" diff --name-only -- "$d" | sort | comm -23 - "$st/$d.mod"; } > "$st/$d.restore"
  git -C "$repo" ls-files --others --exclude-standard -- "$d" | sort | comm -23 - "$st/$d.new" > "$st/$d.added"
  mkdir -p "$run_dir/$d"
  while IFS= read -r f; do
    [ -n "$f" ] && [ -f "$repo/$f" ] && mkdir -p "$run_dir/$(dirname "$f")" && cp "$repo/$f" "$run_dir/$f"
  done < <(cat "$st/$d.restore" "$st/$d.added")
  while IFS= read -r f; do [ -n "$f" ] && git -C "$repo" checkout -- "$f"; done < "$st/$d.restore"
  while IFS= read -r f; do [ -n "$f" ] && rm -f "$repo/$f"; done < "$st/$d.added"
  echo "$d: tracked; restored $(wc -l < "$st/$d.restore" | tr -d ' ') rewritten, removed $(wc -l < "$st/$d.added" | tr -d ' ') new; the run's copies: $run_dir/$d"
done

[ "$list" = 1 ] && exit 0
skipped=""; [ "$lacked" != 0 ] && skipped="; $lacked step(s) SKIPPED for what this machine lacks, not passed: CI runs them"
[ "$unread" != 0 ] && skipped="$skipped; $unread step(s) NOT RUN, not checked here (their SKIP lines say why)"
if [ "$fails" = 0 ]; then
  if [ "$lacked" = 0 ] && [ "$unread" = 0 ]; then echo "ci_local: every step passed ($n in the plan; scripts in $run_dir)"
  else echo "ci_local: no step failed$skipped ($n in the plan; scripts in $run_dir)"; fi
  exit 0
fi
echo "ci_local: $fails step(s) failed$skipped; logs at $tmp/step-<name>.log, scripts in $run_dir"
exit 1
