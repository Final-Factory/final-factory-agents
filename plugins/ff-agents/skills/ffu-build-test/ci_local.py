#!/usr/bin/env python3
"""Plan ffu CI's jobs as local steps, read from .github/workflows/ci.yml itself (w4917, w8415).

ci_local.sh runs this; you rarely call it yourself. It reads the workflow at the checkout's HEAD, so a job or step added
to ci.yml runs locally with no change here. By default the jobs are main's batch on this OS (pick_jobs). A step is left
out by a rule in SKIP below, each with its reason, or by its `if:`; a step whose `if:` or `${{ }}` reads what a local
run has no value for is a SKIP line marked NOT RUN, never guessed; a step key it does not expect stops the plan with
exit 2: that is the drift check.

    ci_local.py plan --repo <ffu checkout> --out <run folder> [--jobs check,test] [--pr N] [--body-file F]
                     [--base main] [--runner-temp DIR] [--all] [--ci-cargo-env]

Writes <out>/plan.tsv, one line per step: RUN<TAB>slug<TAB>script<TAB>name<TAB>minutes (the step's `timeout-minutes`,
or `-`: ci_local.sh then uses its default), or SKIP<TAB>slug<TAB>reason<TAB>name<TAB>-, and one bash script per RUN
step (its env exported, then its `run:` body). Stdlib only, Python 3.8+.
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class PlanError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------------
# A small YAML reader: block maps, block lists, `|`/`>` block scalars, plain and quoted scalars, flow values kept as raw
# text. That is all ci.yml uses; anything else raises, so a new construct is seen, never misread.


def _strip_comment(s: str) -> str:
    q = None
    for i, c in enumerate(s):
        if q:
            if c == q:
                q = None
        elif c in "'\"":
            q = c
        elif c == "#" and (i == 0 or s[i - 1] in " \t"):
            return s[:i].rstrip()
    return s.rstrip()


def _scalar(s: str):
    s = _strip_comment(s).strip()
    if len(s) >= 2 and s[0] == s[-1] == '"':
        return json.loads(s)
    if len(s) >= 2 and s[0] == s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _blank(line: str) -> bool:
    t = line.strip()
    return not t or t.startswith("#")


KEY = re.compile(r"^([A-Za-z0-9_.-]+|'[^']*'|\"[^\"]*\"):(?:\s+(.*))?$")


class _Reader:
    def __init__(self, text: str):
        self.lines = text.splitlines()
        self.i = 0

    def _next(self):
        while self.i < len(self.lines) and _blank(self.lines[self.i]):
            self.i += 1
        return self.i if self.i < len(self.lines) else None

    def block(self, indent: int):
        j = self._next()
        if j is None or _indent(self.lines[j]) < indent:
            return None
        ind = _indent(self.lines[j])
        if self.lines[j][ind:].startswith("- ") or self.lines[j][ind:] == "-":
            return self._list(ind)
        return self._map(ind)

    def _list(self, ind: int):
        out = []
        while True:
            j = self._next()
            if j is None or _indent(self.lines[j]) != ind:
                break
            line = self.lines[j]
            if not (line[ind:].startswith("- ") or line[ind:] == "-"):
                break
            rest = line[ind + 2:]
            if not rest.strip():
                self.i = j + 1
                out.append(self.block(ind + 1))
            elif KEY.match(rest.strip()):
                self.lines[j] = " " * (ind + 2) + rest  # the item's first key, at the item's own indent
                out.append(self._map(ind + 2))
            else:
                self.i = j + 1
                out.append(_scalar(rest))
        return out

    def _map(self, ind: int):
        out = {}
        while True:
            j = self._next()
            if j is None or _indent(self.lines[j]) < ind:
                break
            line = self.lines[j]
            if _indent(line) > ind:
                raise PlanError(f"ci.yml line {j + 1}: unexpected indentation: {line.strip()[:80]}")
            if line[ind:].startswith("- "):
                break
            m = KEY.match(line[ind:])
            if not m:
                raise PlanError(f"ci.yml line {j + 1}: not a `key: value` line: {line.strip()[:80]}")
            key, rest = _scalar(m.group(1)), (m.group(2) or "")
            self.i = j + 1
            r = _strip_comment(rest).strip() if not rest.lstrip().startswith(("|", ">")) else rest.strip()
            if r.startswith(("|", ">")):
                out[key] = self._block_scalar(ind, r)
            elif r == "":
                k = self._next()
                if k is not None and _indent(self.lines[k]) == ind and self.lines[k][ind:].startswith("- "):
                    out[key] = self._list(ind)
                else:
                    out[key] = self.block(ind + 1)
            else:
                out[key] = _scalar(rest)
        return out

    def _block_scalar(self, ind: int, header: str) -> str:
        body = []
        while self.i < len(self.lines):
            line = self.lines[self.i]
            if line.strip() and _indent(line) <= ind:
                break
            body.append(line)
            self.i += 1
        while body and not body[-1].strip():
            body.pop()
        content = [l for l in body if l.strip()]
        cut = min((_indent(l) for l in content), default=0)
        lines = [l[cut:] for l in body]
        if header.startswith(">"):
            return " ".join(l.strip() for l in lines if l.strip()) + "\n"
        return "\n".join(lines) + "\n"


def load_yaml(text: str):
    r = _Reader(text)
    doc = r.block(0)
    if r._next() is not None:
        raise PlanError(f"ci.yml line {r.i + 1}: could not read past here")
    return doc


# ---------------------------------------------------------------------------------------------------------------------
# The plan.

STEP_KEYS = {"name", "run", "uses", "with", "if", "env", "shell", "continue-on-error", "id", "timeout-minutes",
             "working-directory"}

# (test on the step, reason). The first that matches leaves the step out. Each is runner upkeep, not a check.
SKIP = [
    (lambda s: "uses" in s, "an action (checkout, artifact upload): the runner's job, not a check"),
    (lambda s: "GITHUB_PATH" in s.get("run", ""), "runner setup (PATH, temp folder)"),
    (lambda s: "culprit_early.py" in s.get("run", ""), "CI's hand-off of a red to its culprit bisect (reads the run's jobs)"),
    (lambda s: "rustup toolchain install" in s.get("run", ""), "toolchain setup: rust-toolchain.toml pins it here"),
    (lambda s: "keep_target.sh" in s.get("run", ""), "the runner's target/ upkeep"),
    (lambda s: re.search(r"runner_health\.sh\b", s.get("run", "")), "runner health (reads RUNNER_WORKSPACE, never fails)"),
]

# Steps CI runs on Linux that cannot pass on another OS; --all runs them anyway.
LINUX_ONLY = [
    (lambda s: "sweep_target_test.sh" in s.get("run", ""),
     "fails on Windows (NTFS reads do not move access times) and skips on macOS; CI runs it on Linux (w4510)"),
]

# Text replaced before a step runs locally, and why. Each keeps what the step checks.
REWRITES = [
    (re.compile(r"\s--depth=1\b"), "",
     "a --depth fetch would make the shared clone behind an ffu slot shallow"),
    (re.compile(r"--target-dir target\b"), '--target-dir "${CARGO_TARGET_DIR:-target}"',
     "CI's target/ is the job's own target dir; locally that is CARGO_TARGET_DIR (the slot's)"),
]

# Workflow env that changes how cargo builds, not what passes: kept out by default so a local run reuses the warm
# target your other cargo runs built (each flip rebuilds the workspace). --ci-cargo-env keeps them.
CARGO_BUILD_ENV = {"CARGO_INCREMENTAL", "CARGO_PROFILE_DEV_DEBUG"}

# Env every step gets unless the workflow sets it. CI's Linux runners write Python's stdout as UTF-8; Windows Python
# writes it in the ANSI code page (cp1252), and the robot emoji of every PR body's "Generated with Claude Code" line
# stopped the row-doc step with UnicodeEncodeError there (w4987).
LOCAL_ENV = {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}

# Each test job names its own OS's slow suite (check-oracle slow-linux, test slow-windows); run here, it runs this OS's
# (macOS has slow-macos and no runner since w6836). tools/ci-runners/test_suites.txt holds the suites.
SLOW_SUITE = re.compile(r"\bslow-(?:linux|windows|macos)\b")

# Every temp folder at RUNNER_TEMP, as the jobs' temp step does on CI: TMPDIR for Unix and Git Bash, TMP and TEMP in
# Windows' own form for Windows programs.
TEMP_EXPORT = ('export TMPDIR="$RUNNER_TEMP"; '
               'if command -v cygpath > /dev/null; then TMP=$(cygpath -w "$RUNNER_TEMP"); export TMP TEMP="$TMP"; fi')


# What a step writes to $GITHUB_ENV reaches the job's later steps, as on CI, except these: the temp folders (every step
# gets the run's own, TEMP_EXPORT), and cargo's flags, which would rebuild the warm target for no check (CARGO_BUILD_ENV).
ENV_FILE_KEEP_OUT = r"TMPDIR|TMP|TEMP|CARGO_INCREMENTAL|CARGO_PROFILE_DEV_DEBUG|*RUSTFLAGS"
ENV_FILE_READ = ('if [ -f "$GITHUB_ENV" ]; then while IFS= read -r l || [ -n "$l" ]; do l=${l%$\'\\r\'}; '
                 'case ${l%%=*} in ""|*[!A-Za-z0-9_]*|' + ENV_FILE_KEEP_OUT + ') ;; *) export "$l" ;; esac; '
                 'done < "$GITHUB_ENV"; fi')
# A setup step skipped above that writes a plain KEY=value to GITHUB_ENV (cmd: `>>"%GITHUB_ENV%" echo K=V`): the value
# still reaches the later steps (w8415: the Windows test jobs' FFU_TEST_JOBS=2 and FFU_PACED_JOBS=1).
ENV_LITERAL = re.compile(r'(?:>>\s*"?%GITHUB_ENV%"?\s*echo\s+([A-Za-z_][A-Za-z0-9_]*)=([^\s%$"&|>]+)\s*$)'
                         r'|(?:echo\s+"?([A-Za-z_][A-Za-z0-9_]*)=([^\s%$"&|>]+)"?\s*>>\s*"?(?:\$GITHUB_ENV|%GITHUB_ENV%)"?)', re.M)


def env_literals(run: str) -> dict:
    out = {}
    for m in ENV_LITERAL.finditer(run):
        k, v = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        if not re.fullmatch(ENV_FILE_KEEP_OUT.replace("*", ".*"), k):
            out[k] = v
    return out


def runner_os() -> str:
    return {"win32": "Windows", "darwin": "macOS"}.get(sys.platform, "Linux")


# ---------------------------------------------------------------------------------------------------------------------
# GitHub's expression language (`if:` and `${{ }}`): literals, contexts, ! == != < <= > >= && || and parentheses, and
# the functions ci.yml calls. && and || return an operand, as GitHub's do (`inputs.x && '1' || ''`). A context a local run
# does not have (steps.*, needs.*, job.status) raises Unknown, and the step or job that reads it is skipped with that
# reason, never guessed (w8415: ci.yml's `if:` lines read matrix.os, inputs.* and `||` that eval_if could not).


class Unknown(Exception):
    """An expression reads a context a local run has no value for, or uses syntax this reader does not know."""


_TOKEN = re.compile(r"\s*(?:(?P<num>\d+(?:\.\d+)?)|(?P<str>'(?:[^']|'')*')|(?P<op>==|!=|<=|>=|&&|\|\||[!<>(),])"
                    r"|(?P<name>[A-Za-z_][A-Za-z0-9_-]*(?:\.[A-Za-z_*][A-Za-z0-9_-]*)*))")


def _tokens(expr: str):
    out, i = [], 0
    while i < len(expr):
        if expr[i:].strip() == "":
            break
        m = _TOKEN.match(expr, i)
        if not m:
            raise Unknown(f"cannot read {expr[i:i + 20]!r}")
        i = m.end()
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
    return out


def _truthy(v) -> bool:
    return not (v is None or v is False or v == "" or v == 0 or v != v)


def _number(v) -> float:
    """GitHub's cast to a number: null 0, true 1, false 0, a string its number ('' 0, else NaN)."""
    if v is None or v is False:
        return 0.0
    if v is True:
        return 1.0
    if isinstance(v, float):
        return v
    t = str(v).strip()
    if t == "":
        return 0.0
    try:
        return float(int(t, 16)) if t.lower().startswith("0x") else float(t)
    except ValueError:
        return float("nan")


def _compare(op: str, a, b) -> bool:
    """GitHub's comparison: two strings case-blind; values of different types (or null and booleans) as numbers."""
    if isinstance(a, str) and isinstance(b, str):
        a, b = a.lower(), b.lower()
    elif not (isinstance(a, float) and isinstance(b, float)) and not (type(a) is type(b) and op in ("==", "!=")):
        a, b = _number(a), _number(b)
    if op == "==":
        return a == b
    if op == "!=":
        return a != b
    return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]


# A local run runs every step whatever came before, so success() and always() hold and cancelled() does not; whether an
# earlier step failed is not known when the plan is made, so failure() is Unknown and its step is NOT RUN.
STATUS = {"always": True, "success": True, "cancelled": False}


class _Eval:
    def __init__(self, expr: str, ctx: dict):
        self.toks, self.i, self.ctx = _tokens(expr), 0, ctx
        self.dead = 0  # inside an operand && or || does not read: GitHub never evaluates it, so no value is needed

    def peek(self, value=None):
        if self.i < len(self.toks) and (value is None or self.toks[self.i][1] == value):
            return self.toks[self.i]
        return None

    def take(self, value=None):
        t = self.peek(value)
        if t is None:
            raise Unknown(f"expected {value or 'a value'}")
        self.i += 1
        return t

    def run(self):
        v = self.or_()
        if self.i != len(self.toks):
            raise Unknown(f"unexpected {self.toks[self.i][1]!r}")
        return v

    def or_(self):
        v = self.and_()
        while self.peek("||"):
            self.take()
            v = self.lazy(self.and_, v) if _truthy(v) else self.and_()
        return v

    def and_(self):
        v = self.eq()
        while self.peek("&&"):
            self.take()
            v = self.eq() if _truthy(v) else self.lazy(self.eq, v)
        return v

    def lazy(self, parse, result=None):
        """Parse an operand GitHub skips (short-circuit) without needing its values."""
        self.dead += 1
        try:
            parse()
        finally:
            self.dead -= 1
        return result

    # GitHub's precedence: < <= > >= bind tighter than == !=.
    def eq(self):
        v = self.rel()
        while self.peek() and self.peek()[1] in ("==", "!="):
            op = self.take()[1]
            v = _compare(op, v, self.rel())
        return v

    def rel(self):
        v = self.unary()
        while self.peek() and self.peek()[1] in ("<", "<=", ">", ">="):
            op = self.take()[1]
            v = _compare(op, v, self.unary())
        return v

    def unary(self):
        if self.peek("!"):
            self.take()
            return not _truthy(self.unary())
        return self.atom()

    def atom(self):
        kind, text = self.take()
        if text == "(":
            v = self.or_()
            self.take(")")
            return v
        if kind == "num":
            return float(text)
        if kind == "str":
            return text[1:-1].replace("''", "'")
        if kind != "name":
            raise Unknown(f"unexpected {text!r}")
        if self.peek("("):
            self.take()
            args = []
            while not self.peek(")"):
                args.append(self.or_())
                if not self.peek(")"):
                    self.take(",")
            self.take(")")
            return None if self.dead else self.call(text, args)
        if text in ("true", "false"):
            return text == "true"
        if text == "null":
            return None
        if text not in self.ctx:
            if self.dead:
                return None
            raise Unknown(f"`{text}` has no value in a local run")
        v = self.ctx[text]
        return v() if callable(v) else v

    @staticmethod
    def call(name, args):
        s = [_as_text(a) for a in args]
        fn = name.lower()
        if fn in STATUS and not args:
            return STATUS[fn]
        if fn == "startswith" and len(args) == 2:
            return s[0].lower().startswith(s[1].lower())
        if fn == "endswith" and len(args) == 2:
            return s[0].lower().endswith(s[1].lower())
        if fn == "contains" and len(args) == 2 and not isinstance(args[0], list):
            return s[1].lower() in s[0].lower()
        if fn == "format" and args:
            def arg(m):
                if m.group(0) in ("{{", "}}"):
                    return m.group(0)[0]
                i = 1 + int(m.group(1))
                if i >= len(s):
                    raise Unknown(f"format() has no argument {{{m.group(1)}}}")
                return s[i]
            return re.sub(r"\{\{|\}\}|\{(\d+)\}", arg, s[0])
        raise Unknown(f"the function {name}() is not known to ci_local.py")


def evaluate(expr: str, ctx: dict):
    try:
        return _Eval(expr, ctx).run()
    except (TypeError, ValueError, IndexError) as e:
        raise Unknown(f"cannot evaluate {expr!r} ({e})") from None


def eval_if(expr: str, ctx: dict) -> bool:
    expr = _strip_comment(expr).strip()
    if expr.startswith("${{") and expr.endswith("}}"):
        expr = expr[3:-2].strip()
    return _truthy(evaluate(expr, ctx))


def _as_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def substitute(text: str, ctx: dict, where: str) -> str:
    def one(m):
        try:
            return _as_text(evaluate(m.group(1), ctx))
        except Unknown as e:
            raise Unknown(f"{where}: `${{{{ {m.group(1).strip()} }}}}`: {e}") from None
    return re.sub(r"\$\{\{\s*(.*?)\s*\}\}", one, text)


def flow_list(v) -> list:
    """A flow list kept as raw text by the YAML reader (`[a, 'b']`), or a block list, or one scalar."""
    if isinstance(v, list):
        return [str(x) for x in v]
    s = str(v or "").strip()
    if s.startswith("[") and s.endswith("]"):
        return [_scalar(x) for x in s[1:-1].split(",") if x.strip()]
    return [s] if s else []


OSES = ("Linux", "Windows", "macOS")


def job_oses(job: dict) -> list:
    """The OSes a job runs on: GitHub's OS labels in runs-on, matrix.os expanded."""
    matrix = ((job.get("strategy") or {}).get("matrix") or {}) if isinstance(job.get("strategy"), dict) else {}
    out = []
    for label in flow_list(job.get("runs-on")):
        if "matrix.os" in label:
            out += flow_list(matrix.get("os"))
        else:
            out.append(label)
    out = {o.lower() for o in out}
    return [o for o in OSES if o.lower() in out]


def batch_ctx(inputs: dict) -> dict:
    """main's batch (a push to main): which jobs ffu CI runs on every merge, the whole-workspace checks."""
    return {"github.event_name": "push", "github.ref": "refs/heads/main", "runner.os": runner_os(),
            **{f"inputs.{k}": v for k, v in inputs.items()}}


def pick_jobs(jobs: dict, inputs: dict):
    """The jobs main's batch runs on this OS that need no other job (w8415: ffu's lint job went into the tests, w7943).
    macOS has no ffu runner since w6836, so a Mac runs the jobs of the Unix runners (Linux), as CI ran them there."""
    ctx = batch_ctx(inputs)
    batch, unread = [], []
    for name, j in jobs.items():
        if not isinstance(j, dict) or j.get("needs"):
            continue
        try:
            if "if" in j and not eval_if(str(j["if"]), ctx):
                continue
        except Unknown as e:
            unread.append((name, f"NOT RUN: the job's `if: {_strip_comment(str(j['if']))}` cannot be evaluated locally ({e})"))
            continue
        batch.append(name)
    target = runner_os()
    here = [n for n in batch if target in job_oses(jobs[n])]
    note = f"main's batch on {runner_os()}"
    if not here and runner_os() == "macOS":
        target = "Linux"
        here = [n for n in batch if target in job_oses(jobs[n])]
        note = "main's batch on Linux (macOS has no ffu runner since w6836), run on macOS"
    if not here:
        raise PlanError(f"no job of ci.yml runs on {runner_os()} in main's batch (jobs: {', '.join(jobs)}); "
                        "name them with --jobs")
    return here, note, [(n, why) for n, why in unread if target in job_oses(jobs[n])]


def dispatch_inputs(doc: dict) -> dict:
    on = doc.get("on") or doc.get(True) or {}
    wd = (on.get("workflow_dispatch") or {}) if isinstance(on, dict) else {}
    out = {}
    for k, spec in ((wd.get("inputs") or {}) if isinstance(wd, dict) else {}).items():
        d = (spec or {}).get("default", "") if isinstance(spec, dict) else ""
        out[k] = {"true": True, "false": False}.get(str(d).lower(), d)
    return out


def sh_quote(v: str) -> str:
    return "'" + v.replace("'", "'\\''") + "'"


def slugify(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", s.lower()).strip("-")
    return s[:48].rstrip("-") or "step"


# github.token: never written into a step's script; the script reads it from gh (or GITHUB_TOKEN) when it runs.
TOKEN = "__CI_LOCAL_GITHUB_TOKEN__"
TOKEN_SHELL = '"${GITHUB_TOKEN:-$(gh auth token 2>/dev/null)}"'


def plan(args) -> int:
    repo = Path(args.repo).resolve()
    wf = repo / ".github" / "workflows" / "ci.yml"
    doc = load_yaml(wf.read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    runner_temp = Path(args.runner_temp) if args.runner_temp else out / "runner-temp"
    runner_temp.mkdir(parents=True, exist_ok=True)

    body = ""
    if args.body_file:
        body = Path(args.body_file).read_text(encoding="utf-8")
    elif args.pr:
        r = subprocess.run(["gh", "pr", "view", str(args.pr), "--json", "body", "--jq", ".body"], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            raise PlanError(f"gh pr view {args.pr} failed: {r.stderr.strip()[:200]}")
        body = r.stdout
    event_path = out / "event.json"
    event_path.write_text(json.dumps({"pull_request": {"number": int(args.pr) if args.pr else None, "body": body}}),
                          encoding="utf-8")
    is_pr = bool(args.pr or args.body_file)

    def git(*a):
        return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True).stdout.strip()

    @functools.lru_cache(maxsize=None)
    def previous_build():
        """CI's previous build for check-release's snapshot, rolling-deploy and sim-switch steps: the commit main was at
        before this change lands (a PR's base, a push's `before`), which is the merge-base with origin/<base>. On main
        itself that is HEAD: then empty, which those steps read as HEAD~1, main's previous merge."""
        mb = git("merge-base", f"origin/{args.base}", "HEAD")
        if not mb:
            print(f"ci_local: no origin/{args.base} here, so check-release's previous build falls back to HEAD~1; "
                  f"run `git fetch origin {args.base}` first", file=sys.stderr)
        return "" if not mb or mb == git("rev-parse", "HEAD") else mb

    inputs = dispatch_inputs(doc)
    ctx = {
        "runner.os": runner_os(),
        "matrix.os": runner_os(),
        "runner.temp": runner_temp.as_posix(),
        "github.event_name": "pull_request" if is_pr else "push",
        "github.base_ref": args.base,
        "github.head_ref": "",
        "github.event.pull_request.number": str(args.pr or ""),
        # not HEAD~1 on a branch: after merging origin/main in, HEAD~1 is the branch itself (w8415 review)
        "github.event.pull_request.base.sha": previous_build if is_pr else "",
        "github.event.before": "" if is_pr else previous_build,
        "github.token": TOKEN,
        "github.workspace": repo.as_posix(),
        "github.sha": lambda: git("rev-parse", "HEAD"),
        "github.ref": "refs/pull/%s/merge" % args.pr if args.pr else f"refs/heads/{args.base}",
        "github.ref_name": lambda: git("rev-parse", "--abbrev-ref", "HEAD") or args.base,
        "github.run_attempt": "1",
        "strategy.job-index": "0",
        **{f"inputs.{k}": v for k, v in inputs.items()},
    }

    wf_env = dict(doc.get("env") or {})
    if not args.ci_cargo_env:
        for k in CARGO_BUILD_ENV:
            wf_env.pop(k, None)
    jobs = doc.get("jobs") or {}
    if args.jobs:
        chosen, note = [j.strip() for j in args.jobs.split(",") if j.strip()], "named with --jobs"
        unread_jobs = []
    else:
        chosen, note, unread_jobs = pick_jobs(jobs, inputs)
    print(f"ci_local: jobs {', '.join(chosen)} ({note}; ci.yml has {', '.join(jobs)})", file=sys.stderr)
    # a job of this OS whose `if:` cannot be read is a NOT RUN row, so the summary counts it
    rows = [("SKIP", f"{name}-00-job", why, name, "-") for name, why in unread_jobs]
    linux_jobs_on_mac = runner_os() == "macOS"
    for job in chosen:
        if job not in jobs:
            raise PlanError(f"ci.yml has no job {job!r} (jobs: {', '.join(jobs)})")
        j = jobs[job]
        ctx["github.job"] = job
        job_env = dict(j.get("env") or {})
        env_file = out / f"github-env-{job}"
        env_file.write_text("", encoding="utf-8")
        from_setup = {}
        def run_shell(d):
            return ((d.get("defaults") or {}).get("run") or {}).get("shell") if isinstance(d.get("defaults"), dict) else None
        job_shell = run_shell(j) or run_shell(doc)
        for n, step in enumerate(j.get("steps") or [], 1):
            if not isinstance(step, dict):
                raise PlanError(f"job {job} step {n} is not a map")
            extra = set(step) - STEP_KEYS
            if extra:
                raise PlanError(f"job {job} step {n} has keys ci_local.py does not know: {sorted(extra)}")
            name = step.get("name") or (step.get("run") or step.get("uses") or "").strip().splitlines()[0]
            slug = f"{job}-{n:02d}-{slugify(name)}"
            reason = next((why for test, why in SKIP if test(step)), None)
            if reason is None and "if" in step:
                try:
                    if not eval_if(str(step["if"]), ctx):
                        reason = f"its `if: {_strip_comment(str(step['if']))}` is false here"
                        if (linux_jobs_on_mac and "macOS" not in job_oses(j)
                                and eval_if(str(step["if"]), dict(ctx, **{"runner.os": "Linux", "matrix.os": "Linux"}))):
                            # CI runs this job on Linux, where the step runs: a Mac run did not check it (w8415 review)
                            reason = f"NOT RUN: CI runs it on Linux only (`if: {_strip_comment(str(step['if']))}`)"
                except Unknown as e:
                    reason = f"NOT RUN: its `if: {_strip_comment(str(step['if']))}` cannot be evaluated locally ({e})"
            if reason is None and runner_os() != "Linux" and not args.all:
                reason = next((why for test, why in LINUX_ONLY if test(step)), None)
            shell = step.get("shell") or job_shell or ("pwsh" if runner_os() == "Windows" else None)
            if reason is None and "GITHUB_ENV" in step.get("run", "") and shell not in (None, "bash"):
                reason = "runner setup (PATH, temp folder)"
            if reason is None and shell not in (None, "bash"):
                reason = f"NOT RUN: it runs in shell {shell!r}; ci_local.py runs bash only"
            if reason and reason.startswith("runner setup"):
                try:
                    if "if" not in step or eval_if(str(step["if"]), ctx):
                        from_setup.update(env_literals(step.get("run", "")))
                except Unknown:
                    pass
            if reason is None and "run" not in step:
                raise PlanError(f"job {job} step {n} ({name}) has neither run nor uses")
            env = {}
            if reason is None:
                try:
                    run = substitute(step["run"], ctx, f"job {job} step {n}")
                    for scope, d in (("workflow", wf_env), ("job", job_env), ("setup", from_setup),
                                     ("step", step.get("env") or {})):
                        for k, v in d.items():
                            env[k] = substitute(str(v), ctx, f"{scope} env {k}")
                except Unknown as e:
                    reason = f"NOT RUN: {e}"
            if reason:
                rows.append(("SKIP", slug, reason, name, "-"))
                continue
            for pat, rep, _why in REWRITES:
                run = pat.sub(rep, run)
            run = SLOW_SUITE.sub(f"slow-{runner_os().lower()}", run)
            env["RUNNER_TEMP"] = runner_temp.as_posix()
            env["GITHUB_EVENT_PATH"] = event_path.as_posix()
            env["GITHUB_WORKSPACE"] = repo.as_posix()
            env["CI_LOCAL"] = "1"
            for k, v in LOCAL_ENV.items():
                env.setdefault(k, v)
            flags = "-eo pipefail" if shell == "bash" else "-e"
            script = out / f"{slug}.sh"
            # GitHub's order (the runner's StepsRunner): workflow and job env, then $GITHUB_ENV over them, then the
            # step's own env and the runner's keys over that
            top = set(step.get("env") or {}) | {"RUNNER_TEMP", "GITHUB_EVENT_PATH", "GITHUB_WORKSPACE",
                                                "CI_LOCAL"}
            export = lambda k, v: f"export {k}={TOKEN_SHELL if v == TOKEN else sh_quote(v)}"
            lines = ["#!/usr/bin/env bash", f"set {flags}", f"cd {sh_quote(repo.as_posix())}"]
            lines += [export(k, v) for k, v in env.items() if k not in top]
            lines += [f"export GITHUB_ENV={sh_quote(env_file.as_posix())}", ENV_FILE_READ]
            lines += [export(k, v) for k, v in env.items() if k in top]
            # CI's temp step (skipped above as runner setup) points every temp folder at the job's own; so does this, at
            # the run's short runner temp in the worker's own temp folder, never /tmp (w8415)
            if not {"TMPDIR", "TMP", "TEMP"} & set(env):
                lines.append(TEMP_EXPORT)
            if TOKEN in run or any(TOKEN in v and v != TOKEN for v in env.values()):
                raise PlanError(f"job {job} step {n} uses github.token inside text; only `KEY: ${{{{ github.token }}}}` "
                                "env lines are supported")
            lines.append(run.rstrip("\n"))
            script.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            mins = str(step.get("timeout-minutes", "")).strip()
            if mins and not re.fullmatch(r"\d+(\.\d+)?", mins):
                raise PlanError(f"job {job} step {n} ({name}): timeout-minutes {mins!r} is not a number")
            rows.append(("RUN", slug, script.as_posix(), name, mins or "-"))
    # the jobs, one a line: ci_local.sh takes the locks they need from it (w10271)
    (out / "jobs").write_text("".join(f"{j}\n" for j in chosen), encoding="utf-8", newline="\n")
    with open(out / "plan.tsv", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in r) + "\n")
    return 0


# ---------------------------------------------------------------------------------------------------------------------
# A failed step whose every failing test failed only for what this machine lacks is reported SKIPPED, never passed
# (w5994). On a sandboxed, screen-locked Mac (m5) check-07's crash tests cannot start the crash monitor, and check-08's
# renderer tests find no GPU adapter (FFU_REQUIRE_GPU=1 makes them panic, as on CI, instead of passing silently). CI's
# runners have both, and run these tests from ci.yml itself: this changes only what a local run reports.

# (text every such failure shows, what is missing). Each failed test must show one, or the step stays FAIL.
LACKS = [
    ("no GPU adapter", "a GPU adapter (none here: a locked or headless Mac has none)"),
    ("crash monitor: Operation not permitted (os error 1)",
     "the crash monitor, which may not start here (Operation not permitted: the worker sandbox refuses it)"),
    # w8415: ffu-crash's long-temp-folder-minidump on a Low-integrity worker on LothDesktop (w8434); ffu's own Windows
    # runner passed the same test (run 47532263662).
    ("crash monitor: An attempt was made to access a socket in a way forbidden by its access permissions. (os error 10013)",
     "the crash monitor, which may not start here (os error 10013: this worker may not open its socket)"),
]

SECTION = re.compile(r"^\s+Running (.+?) \(", re.M)  # cargo / run_built_tests.sh / run_tests_parallel.py headers
FAILED_TEST = re.compile(r"^test (\S+) \.\.\. FAILED", re.M)
PARALLEL_FAILED = re.compile(r"^run_tests_parallel: FAILED: (.+)$", re.M)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _lack(text: str):
    for sig, what in LACKS:
        if sig in text:
            return what
    return None


def _evidence(section: str, test: str) -> str:
    """The text that tells why `test` failed: libtest's captured block, a custom harness's lines after its FAILED line,
    or a --nocapture panic under the test's thread name."""
    out = []
    t = re.escape(test)
    m = re.search(rf"^---- {t} stdout ----\n(.*?)(?=^---- |^failures:|\Z)", section, re.M | re.S)
    if m:
        out.append(m.group(1))
    m = re.search(rf"^test {t} \.\.\. FAILED(.*?)(?=^test |^running |^failures:|\Z)", section, re.M | re.S)
    if m:
        out.append(m.group(1))
    for m in re.finditer(rf"^thread '{t}' .*panicked at .*\n(.*)\n?(.*)", section, re.M):
        out.append(m.group(1) + "\n" + m.group(2))
    return "\n".join(out)


def classify_log(text: str):
    """(reason, None) when every failure in the log is for something this machine lacks, else (None, why not)."""
    text = ANSI.sub("", text).replace("\r\n", "\n")
    heads = list(SECTION.finditer(text))
    sections = {}
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        sections[h.group(1).replace(" ", "/")] = text[h.end():end]
    par = PARALLEL_FAILED.search(text)
    if par:
        failed = [re.sub(r" \(exit \d+\)$", "", x.strip()) for x in par.group(1).split(";")]
    else:
        failed = [k for k, s in sections.items() if re.search(r"^test result: FAILED", s, re.M)]
    if not failed:
        return None, "no failed test binary found in the log"
    counts, parts = {}, []
    for key in failed:
        sec = sections.get(key)
        if sec is None:
            return None, f"{key} failed with no output section"
        tests = FAILED_TEST.findall(sec)
        if not tests:
            return None, f"{key} failed with no failed test (a crash or a build error)"
        for t in tests:
            what = _lack(_evidence(sec, t))
            if what is None:
                return None, f"{key}: {t} failed for another reason"
            counts[what] = counts.get(what, 0) + 1
        total = re.search(r"^test result: FAILED\. (\d+) passed; (\d+) failed", sec, re.M)
        parts.append(f"{len(tests)} of {int(total.group(1)) + int(total.group(2))} in {key}" if total
                     else f"{len(tests)} in {key}")
    needs = "; ".join(f"{n} test(s) need {what}" for what, n in counts.items())
    reason = f"not passed: {needs} ({', '.join(parts)}); every other test that ran passed; CI runs them"
    if not par and heads and heads[-1].group(1).replace(" ", "/") in failed:
        reason += "; the step stopped there, so its later commands did not run"
    return reason, None


def classify(args) -> int:
    reason, why = classify_log(Path(args.log).read_text(encoding="utf-8", errors="replace"))
    if reason is None:
        print(why, file=sys.stderr)
        return 1
    print(reason)
    return 0


def check_workflow(repo: Path) -> list:
    """Dry-run plan ci.yml (default batch and every job individually) to catch constructs ci_local.py cannot parse."""
    wf = repo / ".github" / "workflows" / "ci.yml"
    try:
        doc = load_yaml(wf.read_text(encoding="utf-8"))
    except (OSError, PlanError) as e:
        return [f"ci.yml: {e}"]
    jobs = (doc or {}).get("jobs") or {}
    if not isinstance(jobs, dict) or not jobs:
        return ["ci.yml: no jobs map"]
    probs = []
    with tempfile.TemporaryDirectory() as td:
        base_args = dict(repo=str(repo), runner_temp="", pr="", body_file="", base="main", all=False, ci_cargo_env=False)
        for label, job_arg in [("default batch", ""), *[(f"job {j}", j) for j in jobs]]:
            out = Path(td) / slugify(label)
            try:
                plan(argparse.Namespace(out=str(out), jobs=job_arg, **base_args))
            except (PlanError, Unknown) as e:
                probs.append(f"{label}: {e}")
    return probs


SLOW_LINE = re.compile(r"^(slow|slow-linux|slow-windows|slow-macos|gpu-fast|gpu-slow)\s+(\S+)")


def not_in_gate(suites_text: str, crates, extra) -> list:
    """The slow and GPU tests of `crates` that the PR gate leaves out: [(suite, key)], from test_suites.txt (w10331)."""
    out = []
    for line in suites_text.splitlines():
        m = SLOW_LINE.match(line)
        if m and m.group(2).split("/")[0] in crates \
                and not any(m.group(2) == e or m.group(2).startswith(e + "::") for e in extra):
            out.append((m.group(1), m.group(2)))
    return out


def changed(args) -> int:
    """The quick checks (w10331): fmt, clippy of the changed crates, ffu-lint's repo checks. Every one runs, after a
    failure too; then what the PR gate runs, and the slow tests of the changed crates it leaves out, are printed."""
    repo, out = Path(args.repo).resolve(), Path(args.out)

    def git(*a):
        r = subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            raise PlanError(f"git {' '.join(a)}: {r.stderr.strip()[:200]}")
        return r.stdout

    mb = git("merge-base", f"origin/{args.base}", "HEAD").strip()
    # against the working tree, so edits not committed yet, and new files, count too
    files = sorted(set(git("diff", "--name-only", mb).splitlines()
                       + git("ls-files", "--others", "--exclude-standard").splitlines()))
    crates = []
    for d in sorted({f.split("/")[1] for f in files if f.startswith("crates/") and f.count("/") > 1}):
        toml = repo / "crates" / d / "Cargo.toml"  # gone when the change deletes the crate
        m = re.search(r'^name\s*=\s*"([^"]+)"', toml.read_text(encoding="utf-8"), re.M) if toml.is_file() else None
        if m:
            crates.append(m.group(1))
    print(f"ci_local: quick checks of {len(files)} changed file(s) since origin/{args.base}, crates: "
          f"{', '.join(crates) or 'none'}", flush=True)
    steps = [("fmt", ["cargo", "fmt", "--all", "--check"])]
    if crates:
        steps.append(("clippy", ["cargo", "clippy", *[x for c in crates for x in ("-p", c)], "--all-targets",
                                 "--all-features", "--locked", "--", "-D", "warnings"]))
    steps.append(("ffu-lint", ["cargo", "test", "-p", "ffu-lint", "--test", "it", "--locked", "repo::"]))
    failed = []
    for name, cmd in steps:
        log = out / f"quick-{name}.log"
        with open(log, "w", encoding="utf-8") as f:
            rc = subprocess.run(cmd, cwd=repo, stdout=f, stderr=subprocess.STDOUT).returncode
        print(f"{'PASS' if rc == 0 else 'FAIL'}  {name}  ({' '.join(cmd)}; {log})", flush=True)
        if rc != 0:
            failed.append(name)
            print("\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-30:]), flush=True)

    sel = out / "gate.txt"
    sel.write_text("", encoding="utf-8")
    r = subprocess.run([sys.executable, "tools/ci-runners/gate_select.py", "--github-output", str(sel), "--files", *files],
                       cwd=repo, capture_output=True, text=True, encoding="utf-8")
    gate = dict(x.split("=", 1) for x in sel.read_text(encoding="utf-8").splitlines() if "=" in x)
    if r.returncode != 0 or "crates" not in gate:
        failed.append("gate_select")
        print(f"FAIL  gate_select  {(r.stderr or r.stdout).strip()[-500:]}")
    else:
        extra = [x for x in gate.get("extra_tests", "").split(",") if x]
        print(f"\nThe PR gate runs these, so do not run them here: the fast suite of {gate['crates'] or 'ffu-lint alone'}"
              + (f"; the slow tests {', '.join(extra)}" if extra else "")
              + ("; the one-thread crosscheck" if gate.get("crosscheck") == "true" else ""))
        suites = repo / "tools" / "ci-runners" / "test_suites.txt"
        left = not_in_gate(suites.read_text(encoding="utf-8"), set(crates), extra) if suites.is_file() else []
        if left:
            print("Slow or GPU tests of the crates you changed that only main runs. Run by name, once, the ones that cover "
                  "your change (checks.md, \"Slow tests by the code you change\"), not all of them:")
            for suite, key in left:
                print(f"  {suite:<12} {key}")
    if failed:
        print(f"\nci_local: quick checks FAILED: {', '.join(failed)}")
        return 1
    print("\nci_local: quick checks passed. NOT a full run: no test of your change ran here. Run the ones it is about, push, "
          "and let the PR gate run the rest.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("plan")
    q.add_argument("--repo", required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--jobs", default="", help="default: main's batch on this OS, read from ci.yml")
    q.add_argument("--runner-temp", default="", help="the steps' RUNNER_TEMP and temp folder (default <out>/runner-temp)")
    q.add_argument("--pr", default="")
    q.add_argument("--body-file", default="")
    q.add_argument("--base", default="main")
    q.add_argument("--all", action="store_true", help="run the Linux-only steps on this OS too")
    q.add_argument("--ci-cargo-env", action="store_true", help="keep CARGO_INCREMENTAL and CARGO_PROFILE_DEV_DEBUG")
    c = sub.add_parser("classify", help="a failed step's log: SKIP reason (exit 0) when every failure is for what "
                                        "this machine lacks, else exit 1")
    c.add_argument("--log", required=True)
    k = sub.add_parser("check", help="dry-run parse and plan every job in <repo>/.github/workflows/ci.yml (w9574)")
    k.add_argument("--repo", required=True)
    g = sub.add_parser("changed", help="the quick checks of what this branch changed (w10331)")
    g.add_argument("--repo", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--base", default="main")
    args = p.parse_args(argv)
    if args.cmd == "changed":
        try:
            return changed(args)
        except PlanError as e:
            print(f"ci_local: {e}", file=sys.stderr)
            return 2
    if args.cmd == "classify":
        return classify(args)
    if args.cmd == "check":
        probs = check_workflow(Path(args.repo).resolve())
        for prob in probs:
            print(f"ci_local: {prob}", file=sys.stderr)
        return 2 if probs else 0
    try:
        return plan(args)
    except (PlanError, Unknown) as e:
        print(f"ci_local: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
