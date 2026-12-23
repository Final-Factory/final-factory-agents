"""Tests for ci_local.py and ci_local.sh (w4917): the plan read from a workflow shaped like ffu's ci.yml, the drift
checks that stop it, and one end-to-end run with a passing and a failing step."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import ci_local  # noqa: E402

WORKFLOW = """\
# a comment
name: ci
on:
  pull_request:
    paths-ignore: ['docs/**']
env:
  CARGO_TERM_COLOR: always
  CARGO_INCREMENTAL: 0
  CARGO_PROFILE_DEV_DEBUG: line-tables-only
jobs:
  lint:
    runs-on: [self-hosted, ffu-linux-biscuit]
    timeout-minutes: 70  # 25 + 45
    steps:
      - name: cargo on PATH
        if: runner.os != 'Windows'
        run: echo "$HOME/.cargo/bin" >> "$GITHUB_PATH"
      - uses: actions/checkout@v4
        with:
          clean: false
      - name: toolchain
        run: rustup toolchain install 1.94.0 --profile minimal && rustup show active-toolchain
      - run: echo fmt ok
      # a comment between steps
      - name: numbers (w3640)
        env:
          GITHUB_TOKEN: ${{ github.token }}
        run: |
          echo "event=${{ github.event_name }} pr=${{ github.event.pull_request.number }}"
          if [ "${{ github.event_name }}" = pull_request ]; then
            git fetch -q --no-tags --depth=1 origin "+refs/heads/${{ github.base_ref }}:refs/remotes/origin/${{ github.base_ref }}"
          fi
      - name: fuzz
        run: |
          cargo check --manifest-path fuzz/Cargo.toml --locked --target-dir target
      - name: fails on purpose
        shell: bash
        run: |
          echo "# not a comment, a line of the script"
          echo boom >&2
          exit 3
      - name: keep target
        if: always()
        shell: bash
        run: tools/ci-runners/keep_target.sh end
      - run: tools/ci-runners/runner_health_test.sh
      - run: tools/ci-runners/sweep_target_test.sh
      - name: runner health
        if: always() && runner.os == 'Linux'
        run: tools/ci-runners/runner_health.sh "$(dirname "$RUNNER_WORKSPACE")"
  check:
    runs-on: ffu-linux
    steps:
      - run: echo check ok
        env:
          FFU_REQUIRE_GPU: "1"
          FFU_CAPTURE_DIR: ${{ github.workspace }}/caps
"""


def plan(root: Path, workflow: str, *extra: str, jobs="lint,check"):
    wf = root / "repo" / ".github" / "workflows"
    wf.mkdir(parents=True, exist_ok=True)
    (wf / "ci.yml").write_text(workflow, encoding="utf-8")
    out = root / "out"
    code = ci_local.main(["plan", "--repo", str(root / "repo"), "--out", str(out), *(["--jobs", jobs] if jobs else []),
                          *extra])
    rows = []
    if (out / "plan.tsv").exists():
        rows = [l.split("\t") for l in (out / "plan.tsv").read_text(encoding="utf-8").splitlines()]
    return code, rows, out


class Yaml(unittest.TestCase):
    def test_block_scalar_keeps_hash_lines_and_comments_drop(self):
        doc = ci_local.load_yaml(WORKFLOW)
        steps = doc["jobs"]["lint"]["steps"]
        self.assertEqual(doc["jobs"]["lint"]["timeout-minutes"], "70")
        self.assertIn('echo "# not a comment', steps[6]["run"])
        self.assertEqual(steps[1]["with"], {"clean": "false"})
        self.assertEqual(doc["jobs"]["check"]["steps"][0]["env"]["FFU_REQUIRE_GPU"], "1")
        self.assertEqual(len(steps), 11)

    def test_unreadable_line_raises(self):
        with self.assertRaises(ci_local.PlanError):
            ci_local.load_yaml("jobs:\n  lint:\n    steps:\n      - run: x\n       oops: y\n")


class Plan(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_runs_the_checks_and_skips_only_runner_upkeep(self):
        code, rows, _ = plan(self.tmp, WORKFLOW)
        self.assertEqual(code, 0)
        verdicts = {r[3]: r[0] for r in rows}
        for name in ("cargo on PATH", "actions/checkout@v4", "toolchain", "keep target", "runner health"):
            self.assertEqual(verdicts[name], "SKIP", name)
        for name in ("echo fmt ok", "numbers (w3640)", "fuzz", "fails on purpose",
                     "tools/ci-runners/runner_health_test.sh", "echo check ok"):
            self.assertEqual(verdicts[name], "RUN", name)
        linux = sys.platform not in ("win32", "darwin")
        self.assertEqual(verdicts["tools/ci-runners/sweep_target_test.sh"], "RUN" if linux else "SKIP")
        self.assertTrue(rows[0][1].startswith("lint-01-"))

    def test_push_and_pr_context(self):
        _, rows, _ = plan(self.tmp, WORKFLOW)
        s = Path(next(r[2] for r in rows if r[3] == "numbers (w3640)")).read_text(encoding="utf-8")
        self.assertIn("event=push pr=", s)
        body = self.tmp / "body.txt"
        body.write_text("Plan-edit: x\n", encoding="utf-8")
        _, rows, out = plan(self.tmp, WORKFLOW, "--pr", "17", "--body-file", str(body))
        s = Path(next(r[2] for r in rows if r[3] == "numbers (w3640)")).read_text(encoding="utf-8")
        self.assertIn("event=pull_request pr=17", s)
        self.assertIn("refs/heads/main:refs/remotes/origin/main", s)
        self.assertIn("Plan-edit: x", (out / "event.json").read_text(encoding="utf-8"))

    def test_rewrites_and_token(self):
        _, rows, _ = plan(self.tmp, WORKFLOW, "--pr", "17", "--body-file", os.devnull)
        numbers = Path(next(r[2] for r in rows if r[3] == "numbers (w3640)")).read_text(encoding="utf-8")
        self.assertNotIn("--depth", numbers)
        self.assertIn(f"export GITHUB_TOKEN={ci_local.TOKEN_SHELL}", numbers)
        self.assertNotIn(ci_local.TOKEN, numbers.replace(ci_local.TOKEN_SHELL, ""))
        fuzz = Path(next(r[2] for r in rows if r[3] == "fuzz")).read_text(encoding="utf-8")
        self.assertIn('--target-dir "${CARGO_TARGET_DIR:-target}"', fuzz)

    def test_cargo_build_env_only_on_request(self):
        _, rows, _ = plan(self.tmp, WORKFLOW)
        s = Path(rows[3][2]).read_text(encoding="utf-8")
        self.assertIn("CARGO_TERM_COLOR", s)
        self.assertNotIn("export CARGO_INCREMENTAL", s)
        _, rows, _ = plan(self.tmp, WORKFLOW, "--ci-cargo-env")
        self.assertIn("export CARGO_INCREMENTAL='0'", Path(rows[3][2]).read_text(encoding="utf-8"))

    def test_drift_stops_the_plan(self):
        cases = {
            "an unknown key": WORKFLOW.replace("      - run: echo fmt ok", "      - run: echo fmt ok\n        foo: 1"),
            "a missing job": WORKFLOW.replace("  check:", "  checks:"),
        }
        for what, wf in cases.items():
            code, _, _ = plan(self.tmp, wf)
            self.assertEqual(code, 2, what)

    def test_what_a_local_run_cannot_evaluate_is_skipped_and_named(self):
        # w8415: one `if:` the old reader could not evaluate stopped the whole plan; now only that step is left out
        cases = {
            "an if on a step output": (WORKFLOW.replace("      - run: echo fmt ok\n",
                                                        "      - run: echo fmt ok\n        if: steps.x.outputs.y != ''\n"),
                                       "echo fmt ok", "steps.x.outputs.y"),
            "an expression on a job output": (WORKFLOW.replace("echo fmt ok", "echo ${{ needs.a.outputs.b }}"),
                                              "echo ${{ needs.a.outputs.b }}", "needs.a.outputs.b"),
            "another shell": (WORKFLOW.replace("shell: bash\n        run: |\n          echo \"# not",
                                               "shell: pwsh\n        run: |\n          echo \"# not"),
                              "fails on purpose", "'pwsh'"),
        }
        for what, (wf, name, cited) in cases.items():
            code, rows, _ = plan(self.tmp, wf)
            self.assertEqual(code, 0, what)
            row = next(r for r in rows if r[3] == name)
            self.assertEqual(row[0], "SKIP", what)
            self.assertTrue(row[2].startswith("NOT RUN"), row[2])
            self.assertIn(cited, row[2], what)
            self.assertEqual(next(r for r in rows if r[3] == "echo check ok")[0], "RUN", what)

    def test_steps_get_the_short_runner_temp_as_their_temp_folder(self):
        rt = self.tmp / "rt"
        _, rows, _ = plan(self.tmp, WORKFLOW, "--runner-temp", str(rt))
        s = Path(next(r[2] for r in rows if r[3] == "echo fmt ok")).read_text(encoding="utf-8")
        self.assertIn(f"export RUNNER_TEMP={ci_local.sh_quote(rt.as_posix())}", s)
        self.assertIn(ci_local.TEMP_EXPORT, s)
        self.assertTrue(rt.is_dir())


# Shaped like ffu's ci.yml on 2026-12-05 (main 041f7d86): the jobs main's batch runs, a PR-only job, a job that needs
# another, and the `if:` lines and expressions the old reader stopped on (w8415).
BATCH = """\
on:
  workflow_dispatch:
    inputs:
      inject_float:
        type: boolean
        default: false
      batch:
        type: boolean
        default: false
jobs:
  select:
    if: ${{ !(github.event_name == 'push' || github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/') || inputs.batch) }}
    runs-on: ffu
    steps:
      - run: echo select
  check:
    if: (github.event_name == 'push' || github.ref == 'refs/heads/main' || inputs.batch)  # the batch on main only
    strategy:
      matrix:
        os: [Linux, Windows]
    runs-on: [self-hosted, ffu-gpu, X64, '${{ matrix.os }}']
    defaults:
      run:
        shell: bash  # Git Bash on Windows
    steps:
      - name: hand a red to the early culprit (w8162)
        if: always() && matrix.os == 'Linux' && github.ref == 'refs/heads/main' && !inputs.inject_float
        run: echo culprit
      - run: echo gpu
  check-oracle:
    if: (github.event_name == 'push' || github.ref == 'refs/heads/main' || inputs.batch)
    runs-on: [ffu, Linux]
    steps:
      - run: python3 tools/run_tests_parallel.py --suites fast,slow,slow-linux
        env:
          FFU_CROSSCHECK_INJECT_FLOAT: ${{ inputs.inject_float && '1' || '' }}
  test:
    if: (github.event_name == 'push' || github.ref == 'refs/heads/main' || inputs.batch)
    strategy:
      matrix:
        os: [Windows]
    runs-on: [self-hosted, ffu, '${{ matrix.os }}']
    steps:
      - shell: bash
        run: |
          base="${{ github.event.pull_request.base.sha || github.event.before }}"
          echo "$base"
  crosscompare:
    needs: [check-oracle, test]
    if: ${{ !cancelled() && (github.event_name == 'push' || inputs.batch) }}
    runs-on: ffu
    steps:
      - if: steps.arrived1.outputs.missing != ''
        run: echo late
"""


class Expressions(unittest.TestCase):
    CTX = {"github.event_name": "pull_request", "github.ref": "refs/pull/3/merge", "runner.os": "macOS",
           "matrix.os": "macOS", "inputs.batch": False, "inputs.inject_float": False}

    def test_ci_yml_if_lines(self):
        ev = lambda e, **kw: ci_local.eval_if(e, dict(self.CTX, **kw))
        self.assertTrue(ev("${{ !(github.event_name == 'push' || startsWith(github.ref, 'refs/tags/') || inputs.batch) }}"))
        self.assertFalse(ev("${{ !(github.event_name == 'push' || inputs.batch) }}", **{"inputs.batch": True}))
        self.assertFalse(ev("always() && matrix.os == 'Linux' && !inputs.inject_float"))
        self.assertTrue(ev("always() && matrix.os == 'linux'", **{"matrix.os": "Linux"}))  # GitHub compares case-blind
        self.assertTrue(ev("!cancelled() && runner.os != 'Windows'"))
        self.assertTrue(ev("(github.event_name == 'push' || github.ref == 'refs/heads/main')  # a comment",
                           **{"github.event_name": "push"}))

    def test_and_or_return_an_operand(self):
        self.assertEqual(ci_local.substitute("[${{ inputs.inject_float && '1' || '' }}]", self.CTX, "t"), "[]")
        self.assertEqual(ci_local.substitute("[${{ inputs.inject_float && '1' || '' }}]",
                                             dict(self.CTX, **{"inputs.inject_float": True}), "t"), "[1]")
        self.assertEqual(ci_local.substitute("${{ format('a{0}b{1}', 1, 'x') }}", self.CTX, "t"), "a1bx")

    def test_unknown_context_or_syntax_raises_unknown(self):
        for e in ("steps.x.outputs.y != ''", "needs.select.result == 'success'", "github.event.inputs['x']",
                  "hashFiles('a')"):
            with self.assertRaises(ci_local.Unknown, msg=e):
                ci_local.eval_if(e, self.CTX)

    def test_coercion_precedence_and_case(self):
        ev = lambda e: ci_local.evaluate(e, self.CTX)
        self.assertIs(ev("'1' == 1"), True)
        self.assertIs(ev("'0x10' == 16"), True)
        self.assertIs(ev("null == 0"), True)
        self.assertIs(ev("true == 1"), True)
        self.assertIs(ev("'abc' == 1"), False)  # NaN equals nothing
        self.assertIs(ev("'ABC' == 'abc'"), True)
        self.assertIs(ev("3 == 2 < 1"), False)  # < binds first: 3 == false
        self.assertIs(ev("1 == 2 < 3"), True)
        self.assertIs(ev("StartsWith(github.ref, 'REFS/')"), True)  # function names and string args case-blind
        self.assertEqual(ev("format('{{{0}}}', 'x')"), "{x}")
        with self.assertRaises(ci_local.Unknown):
            ev("format('{1}', 'x')")

    def test_short_circuit_needs_no_value_on_the_skipped_side(self):
        ev = lambda e: ci_local.evaluate(e, self.CTX)
        self.assertIs(ev("always() || steps.x.outputs.y == 'z'"), True)
        self.assertIs(ev("cancelled() && needs.a.result == 'x'"), False)
        with self.assertRaises(ci_local.Unknown):
            ev("cancelled() || steps.x.outputs.y")
        self.assertFalse(ci_local.eval_if("'abc' < 1 || 'abc' == 1", self.CTX))

    def test_failure_is_not_known_ahead(self):
        for e in ("failure()", "always() && failure()", "failure() && runner.os == 'macOS'"):
            with self.assertRaises(ci_local.Unknown, msg=e):
                ci_local.eval_if(e, self.CTX)


class EnvFile(unittest.TestCase):
    def test_literal_setup_writes(self):
        run = ('>>"%GITHUB_ENV%" echo FFU_TEST_JOBS=2\n'
               'echo "FFU_PACED_JOBS=1" >> "$GITHUB_ENV"\n'
               '>>"%GITHUB_ENV%" echo TMP=%RUNNER_TEMP%\n'
               'echo "TMPDIR=x" >> "$GITHUB_ENV"\n'
               'echo "X=$HOME" >> "$GITHUB_ENV"\n')
        self.assertEqual(ci_local.env_literals(run), {"FFU_TEST_JOBS": "2", "FFU_PACED_JOBS": "1"})

    def test_the_read_keeps_temp_and_cargo_keys_out(self):
        if not git_bash():  # defined further down
            self.skipTest("no bash")
        tmp = Path(tempfile.mkdtemp())
        try:
            f = tmp / "env"
            f.write_bytes(b"FOO=1\r\nTMPDIR=/nope\nCARGO_INCREMENTAL=1\nRUSTFLAGS=-x\nbad key=2\nBAR=a b\n")
            r = subprocess.run([git_bash(), "-c", ci_local.ENV_FILE_READ + '; echo "[$FOO][$BAR][$TMPDIR][${CARGO_INCREMENTAL:-}][${RUSTFLAGS:-}]"'],
                               env=dict(os.environ, GITHUB_ENV=str(f).replace("\\", "/"), TMPDIR="/keep"),
                               capture_output=True, text=True)
            self.assertEqual(r.stdout.strip().splitlines()[-1], "[1][a b][/keep][][]", r.stderr)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class PreviousBuild(unittest.TestCase):
    WF = """\
jobs:
  check-release:
    runs-on: ffu-linux
    steps:
      - run: echo "before=[${{ github.event.before }}] base=[${{ github.event.pull_request.base.sha }}] ref=${{ github.ref }}"
"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        g = lambda *a: subprocess.run(["git", "-C", str(self.repo), *a], check=True, capture_output=True, text=True).stdout.strip()
        self.git = g
        g("init", "-q", "-b", "main")
        g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "a")
        self.a = g("rev-parse", "HEAD")
        g("update-ref", "refs/remotes/origin/main", self.a)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def step(self, *extra):
        _, rows, _ = plan(self.tmp, self.WF, *extra, jobs="check-release")
        return Path(rows[0][2]).read_text(encoding="utf-8")

    def test_on_main_it_is_left_to_head_1(self):
        self.assertIn("before=[] base=[] ref=refs/heads/main", self.step())

    def test_on_a_branch_it_is_the_merge_base(self):
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "b")
        self.assertIn(f"before=[{self.a}] base=[]", self.step())
        body = self.tmp / "b.txt"
        body.write_text("x", encoding="utf-8")
        self.assertIn(f"before=[] base=[{self.a}] ref=refs/pull/9/merge", self.step("--pr", "9", "--body-file", str(body)))


class JobChoice(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.real = ci_local.runner_os

    def tearDown(self):
        ci_local.runner_os = self.real
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_main_batch_on_each_os(self):
        # no `lint` job (w7943 folded it into the tests), no PR-only job, no job that needs another (w8415)
        for os_name, want in (("Linux", ["check", "check-oracle"]), ("Windows", ["check", "test"]),
                              ("macOS", ["check", "check-oracle"])):
            ci_local.runner_os = lambda o=os_name: o
            got, _, _ = ci_local.pick_jobs(ci_local.load_yaml(BATCH)["jobs"], {"batch": False, "inject_float": False})
            self.assertEqual(got, want, os_name)

    def test_a_mac_runs_its_own_slow_suite_and_matrix_os_is_this_os(self):
        ci_local.runner_os = lambda: "macOS"
        code, rows, _ = plan(self.tmp, BATCH, jobs="")
        self.assertEqual(code, 0)
        by = {re.match(r"(.*?-\d\d)-", r[1]).group(1): r for r in rows}
        oracle = Path(by["check-oracle-01"][2]).read_text(encoding="utf-8")
        self.assertIn("--suites fast,slow,slow-macos", oracle)
        self.assertIn("export FFU_CROSSCHECK_INJECT_FLOAT=''", oracle)
        self.assertEqual(by["check-01"][0], "SKIP")
        gpu = Path(by["check-02"][2]).read_text(encoding="utf-8")
        self.assertIn("set -eo pipefail", gpu)  # the job's defaults.run.shell: bash

    def test_named_jobs(self):
        ci_local.runner_os = lambda: "Windows"
        code, rows, _ = plan(self.tmp, BATCH, "--pr", "5", "--body-file", os.devnull, jobs="test,crosscompare")
        self.assertEqual(code, 0)
        self.assertEqual([r[0] for r in rows], ["RUN", "SKIP"])
        self.assertIn("steps.arrived1.outputs.missing", rows[1][2])

    def test_a_windows_step_with_no_shell_runs_in_pwsh_on_github(self):
        ci_local.runner_os = lambda: "Windows"
        wf = "jobs:\n  t:\n    runs-on: windows\n    steps:\n      - run: echo hi\n      - run: echo there\n        shell: bash\n"
        _, rows, _ = plan(self.tmp, wf, jobs="t")
        self.assertEqual([r[0] for r in rows], ["SKIP", "RUN"])
        self.assertIn("NOT RUN: it runs in shell 'pwsh'", rows[0][2])

    def test_a_mac_counts_a_step_ci_runs_on_linux_only(self):
        ci_local.runner_os = lambda: "macOS"
        wf = """\
jobs:
  check:
    runs-on: [ffu, Linux]
    steps:
      - run: echo always
      - if: runner.os == 'Linux'
        run: echo lavapipe
      - if: runner.os == 'Windows'
        run: echo warp
"""
        _, rows, _ = plan(self.tmp, wf, jobs="")
        self.assertEqual([r[0] for r in rows], ["RUN", "SKIP", "SKIP"])
        self.assertTrue(rows[1][2].startswith("NOT RUN: CI runs it on Linux only"), rows[1][2])
        self.assertTrue(rows[2][2].startswith("its `if:"), rows[2][2])

    def test_a_job_if_it_cannot_read_is_a_not_run_row(self):
        ci_local.runner_os = lambda: "Linux"
        wf = """\
jobs:
  a:
    runs-on: [ffu, Linux]
    steps:
      - run: echo a
  b:
    if: vars.X == 'y'
    runs-on: [ffu, Linux]
    steps:
      - run: echo b
  c:
    if: vars.X == 'y'
    runs-on: [ffu, Windows]
    steps:
      - run: echo c
"""
        _, rows, _ = plan(self.tmp, wf, jobs="")
        self.assertEqual([(r[0], r[1]) for r in rows], [("SKIP", "b-00-job"), ("RUN", "a-01-echo-a")])
        self.assertTrue(rows[0][2].startswith("NOT RUN: the job's `if:"), rows[0][2])


def git_bash():
    b = shutil.which("bash")
    if not b or (sys.platform == "win32" and "system32" in b.lower()):
        return None
    return b


class LocalEnv(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_every_step_writes_python_output_as_utf8_unless_the_workflow_says(self):
        wf = WORKFLOW.replace("  CARGO_TERM_COLOR: always\n", "  CARGO_TERM_COLOR: always\n  PYTHONIOENCODING: latin-1\n")
        _, rows, _ = plan(self.tmp, wf)
        s = Path(next(r[2] for r in rows if r[3] == "echo fmt ok")).read_text(encoding="utf-8")
        self.assertIn("export PYTHONUTF8='1'", s)
        self.assertIn("export PYTHONIOENCODING='latin-1'", s)  # the workflow's own value wins
        self.assertNotIn("export PYTHONIOENCODING='utf-8'", s)

    def test_step_minutes_column(self):
        wf = WORKFLOW.replace("      - run: echo fmt ok\n", "      - run: echo fmt ok\n        timeout-minutes: 7\n")
        code, rows, _ = plan(self.tmp, wf)
        self.assertEqual(code, 0)
        self.assertTrue(all(len(r) == 5 for r in rows), rows)
        by = {r[3]: r[4] for r in rows}
        self.assertEqual((by["echo fmt ok"], by["fuzz"], by["toolchain"]), ("7", "-", "-"))
        code, _, _ = plan(self.tmp, wf.replace("timeout-minutes: 7", "timeout-minutes: ${{ inputs.t }}"))
        self.assertEqual(code, 2)


# Trimmed from m5's step logs (w5994): run_tests_parallel.py's sections, a libtest binary with captured output, a
# custom harness's FAILED lines, and run_built_tests.sh with --nocapture.
CRASH_LOG = """\
     Running ffu-client test crash_upload (/t/deps/crash_upload-2) 1.8s, at 94s

running 3 tests
test a_tester_build_segfault_arrives_intact ... FAILED
test no_secret_ships_in_the_client ... ok
test a_tester_build_panic_arrives_intact ... FAILED

failures:

---- a_tester_build_segfault_arrives_intact stdout ----

thread 'a_tester_build_segfault_arrives_intact' (1) panicked at crates/ffu-client/tests/crash_upload.rs:94:5:
assertion `left == right` failed: reports filed: []
ffu's stderr:
ffu: crash monitor: Operation not permitted (os error 1)

---- a_tester_build_panic_arrives_intact stdout ----

thread 'a_tester_build_panic_arrives_intact' (2) panicked at crates/ffu-client/tests/crash_upload.rs:94:5:
assertion `left == right` failed: reports filed: []
ffu's stderr:
ffu: crash monitor: Operation not permitted (os error 1)

failures:
    a_tester_build_panic_arrives_intact
    a_tester_build_segfault_arrives_intact

test result: FAILED. 1 passed; 2 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.53s

     Running ffu-crash-receiver test route (/t/deps/route-8) 0.6s, at 144s
test a-panic-arrives-intact ... FAILED: 0 reports filed, want 1: []
app stderr:
probe: crash monitor: Operation not permitted (os error 1)

test unsent-reports-go-on-the-next-launch-once ... FAILED: a send to a closed port was not kept: probe: crash monitor: Operation not permitted (os error 1)
     Running ffu-sim test ff1_fp_math (/t/deps/ff1_fp_math-4) 0.8s, at 150s

running 1 test
test atan2_properties ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.1s
run_tests_parallel: FAILED: ffu-client/test/crash_upload (exit 101); ffu-crash-receiver/test/route (exit 1)
"""

GPU_LOG = """\
     Running ffu_render (/t/deps/ffu_render-d) in /t/crates/ffu-render

running 3 tests
test blast::tests::the_budget_matches_ff1 ... ok

thread 'sky::tests::the_tint_multiplies_the_sky' (3) panicked at crates/ffu-render/src/lib.rs:1198:23:
no GPU adapter: No suitable graphics adapter found; metal had no fallback adapters
test sky::tests::the_tint_multiplies_the_sky ... FAILED

failures:
    sky::tests::the_tint_multiplies_the_sky

test result: FAILED. 2 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s
"""


class Classify(unittest.TestCase):
    def test_crash_monitor_failures_are_a_lack_not_a_pass(self):
        reason, why = ci_local.classify_log(CRASH_LOG)
        self.assertIsNotNone(reason, why)
        self.assertIn("not passed: 4 test(s) need the crash monitor", reason)
        self.assertIn("2 of 3 in ffu-client/test/crash_upload, 2 in ffu-crash-receiver/test/route", reason)
        self.assertNotIn("later commands", reason)

    def test_a_windows_worker_refused_the_monitor_socket(self):
        # w8434's LothDesktop run: the os error 10013 form of the same lack.
        windows = ("crash monitor: An attempt was made to access a socket in a way forbidden by its access "
                   "permissions. (os error 10013)")
        reason, why = ci_local.classify_log(CRASH_LOG.replace("crash monitor: Operation not permitted (os error 1)",
                                                              windows))
        self.assertIsNotNone(reason, why)
        self.assertIn("need the crash monitor", reason)

    def test_no_gpu_adapter_under_nocapture(self):
        reason, why = ci_local.classify_log("\x1b[1m" + GPU_LOG)
        self.assertIsNotNone(reason, why)
        self.assertIn("1 test(s) need a GPU adapter", reason)
        self.assertIn("1 of 3 in ffu_render", reason)
        self.assertIn("later commands did not run", reason)

    def test_one_other_failure_keeps_it_failed(self):
        log = CRASH_LOG.replace("probe: crash monitor: Operation not permitted (os error 1)\n\ntest unsent",
                                "probe: a real bug\n\ntest unsent")
        reason, why = ci_local.classify_log(log)
        self.assertIsNone(reason)
        self.assertIn("a-panic-arrives-intact failed for another reason", why)

    def test_a_failed_binary_with_no_failed_test_keeps_it_failed(self):
        log = CRASH_LOG.replace("FAILED: ffu-client/test/crash_upload (exit 101);",
                                "FAILED: ffu-sim/test/ff1_fp_math (exit 101); ffu-client/test/crash_upload (exit 101);")
        self.assertIsNone(ci_local.classify_log(log)[0])

    def test_a_build_error_keeps_it_failed(self):
        reason, why = ci_local.classify_log("error[E0004]: non-exhaustive patterns\nerror: could not compile\n")
        self.assertIsNone(reason)
        self.assertIn("no failed test binary", why)


@unittest.skipUnless(git_bash() and shutil.which("git"), "needs bash and git")
class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        (self.repo / ".github" / "workflows").mkdir(parents=True)
        (self.repo / "tools").mkdir()
        (self.repo / "tools" / "check_sim_rules.sh").write_text("#!/bin/sh\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        fake = self.tmp / "bin"  # the script stops without a cargo; these steps never call it
        fake.mkdir()
        (fake / "cargo").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        (fake / "cargo").chmod(0o755)
        self.env = dict(os.environ, TMPDIR=str(self.tmp).replace("\\", "/"), CARGO_HOME=str(self.tmp))
        for k in ("PYTHONUTF8", "PYTHONIOENCODING"):  # the run must set them itself
            self.env.pop(k, None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_local(self, wf, *args, **env):
        (self.repo / ".github" / "workflows" / "ci.yml").write_text(wf, encoding="utf-8")
        return self.script("--why", "a test", *args, **env)

    def script(self, *args, **env):
        return subprocess.run([git_bash(), str(HERE / "ci_local.sh"), *args], cwd=self.repo,
                              env=dict(self.env, **env), capture_output=True, text=True, encoding="utf-8")

    def test_a_full_run_needs_a_reason(self):
        # w10331: --jobs check is the whole test run, so it needs one as well; --list runs nothing and does not
        wf = "jobs:\n  lint:\n    steps:\n      - name: ran\n        run: touch \"$HOLD/ran\"\n"
        (self.repo / ".github" / "workflows" / "ci.yml").write_text(wf, encoding="utf-8")
        hold = dict(HOLD=self.env["TMPDIR"])
        for args in (["--jobs", "lint"], ["--all"], ["--why", " "], ["--why"]):
            r = self.script(*args, **hold)
            self.assertEqual(r.returncode, 2, (args, r.stdout, r.stderr))
            self.assertIn("--why", r.stderr, args)
        self.assertEqual(self.script("--list", "--jobs", "lint", **hold).returncode, 0)
        self.assertFalse((self.tmp / "ran").exists())
        r = self.script("--why", "a toolchain change", "--jobs", "lint", **hold)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Full local run: a toolchain change", r.stderr)
        self.assertTrue((self.tmp / "ran").exists())

    def quick(self, cargo="#!/bin/sh\necho \"$*\" >> \"$HOLD/cargo\"\n"):
        """A branch with one crate changed, not committed: run the quick checks; the cargo calls they made."""
        git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.repo,
                                        check=True, capture_output=True)
        for c in ("ffu-a", "ffu-b"):
            (self.repo / "crates" / c / "src").mkdir(parents=True)
            (self.repo / "crates" / c / "Cargo.toml").write_text(f'[package]\nname = "{c}"\n', encoding="utf-8")
        (self.repo / ".github" / "workflows" / "ci.yml").write_text("jobs:\n", encoding="utf-8")
        cir = self.repo / "tools" / "ci-runners"
        cir.mkdir()
        (cir / "gate_select.py").write_text(
            "import sys\na = sys.argv\nopen(a[a.index('--github-output') + 1], 'a').write("
            "'crates=ffu-a,ffu-b\\nextra_tests=ffu-a/test/gated\\ncrosscheck=true\\n')\n", encoding="utf-8")
        (cir / "test_suites.txt").write_text(
            "# slow  ffu-a/test/comment\nslow  ffu-a/test/gated::one  why\nslow  ffu-a/test/left  why\n"
            "gpu-slow  ffu-a/test/draws  why\nslow  ffu-b/test/other  why\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "base")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        (self.repo / "crates" / "ffu-a" / "src" / "new.rs").write_text("", encoding="utf-8")
        (self.tmp / "bin" / "cargo").write_text(cargo, encoding="utf-8")
        r = self.script(HOLD=self.env["TMPDIR"], PATH=f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}")
        calls = self.tmp / "cargo"
        return r, calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []

    def test_no_reason_runs_the_quick_checks_of_the_changed_crates(self):
        r, calls = self.quick()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(calls, ["fmt --all --check",
                                 "clippy -p ffu-a --all-targets --all-features --locked -- -D warnings",
                                 "test -p ffu-lint --test it --locked repo::"])
        self.assertIn("NOT a full run", r.stdout)
        self.assertIn("ffu-a/test/left", r.stdout)
        self.assertIn("ffu-a/test/draws", r.stdout)
        for key in ("ffu-a/test/gated::one", "ffu-b/test/other", "ffu-a/test/comment"):  # the gate's, not changed, prose
            self.assertNotIn(key, r.stdout)

    def test_a_failed_quick_check_fails_and_the_rest_still_run(self):
        r, calls = self.quick('#!/bin/sh\necho "$*" >> "$HOLD/cargo"\n[ "$1" = clippy ] && { echo "the lint"; exit 101; }\nexit 0\n')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(len(calls), 3)
        self.assertRegex(r.stdout, "FAIL  clippy")
        self.assertIn("the lint", r.stdout)
        self.assertNotIn("quick checks passed", r.stdout)

    def test_a_pr_body_with_an_emoji_passes_the_row_doc_read(self):
        # ffu ci.yml's row-doc step prints the PR body to a file with Python; on Windows that wrote cp1252 and the
        # robot emoji of the "Generated with Claude Code" line raised UnicodeEncodeError (w4987)
        wf = """\
jobs:
  lint:
    steps:
      - name: the body is read
        run: |
          if [ "${{ github.event_name }}" = pull_request ]; then
            python3 -c 'import json, os; print(json.load(open(os.environ["GITHUB_EVENT_PATH"]))["pull_request"].get("body") or "")' > "$RUNNER_TEMP/pr_body.txt"
            python3 -c 'import sys; t = open(sys.argv[1], encoding="utf-8").read(); sys.exit(0 if chr(0x1F916) in t else 5)' "$RUNNER_TEMP/pr_body.txt"
            python3 -c 'print(chr(0x1F916), "to stdout")'
          fi
"""
        body = self.tmp / "body.md"
        body.write_text("Row W1j.\n\n\U0001F916 Generated with [Claude Code](https://claude.com/claude-code)\n",
                        encoding="utf-8")
        r = self.run_local(wf, "--jobs", "lint", str(body))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"PASS  lint-01-the-body-is-read")

    @unittest.skipUnless(shutil.which("timeout") or shutil.which("gtimeout"), "no timeout or gtimeout (macOS)")
    def test_a_step_past_its_minutes_is_ended(self):
        wf = """\
jobs:
  lint:
    steps:
      - name: hangs
        run: echo started; sleep 120
      - run: echo after the hang
"""
        r = self.run_local(wf, "--jobs", "lint", CI_LOCAL_STEP_MINUTES="0.05")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"TIMEOUT lint-01-hangs .*ended after 0.05 min")
        self.assertIn("| started", r.stdout)
        self.assertRegex(r.stdout, r"PASS  lint-02-echo-after-the-hang")

    def test_a_step_that_lacks_a_gpu_is_skipped_not_passed(self):
        log = self.tmp / "gpu.log"
        log.write_text(GPU_LOG, encoding="utf-8")
        wf = f"""\
jobs:
  check:
    steps:
      - name: renderer golden images
        run: cat '{str(log).replace(chr(92), "/")}'; exit 1
      - name: a real red
        run: exit 3
"""
        r = self.run_local(wf, "--jobs", "check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"SKIP  check-01-renderer-golden-images .*\(not passed: 1 test\(s\) need a GPU adapter")
        self.assertRegex(r.stdout, r"FAIL  check-02-a-real-red .*exit 3")
        self.assertIn("1 step(s) failed; 1 step(s) SKIPPED for what this machine lacks", r.stdout)
        r = self.run_local(wf.split("      - name: a real red")[0], "--jobs", "check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ci_local: no step failed; 1 step(s) SKIPPED", r.stdout)

    def test_pass_fail_lines_logs_and_tail(self):
        wf = """\
jobs:
  lint:
    steps:
      - uses: actions/checkout@v4
      - run: echo fine
      - name: red one
        run: |
          echo line-one
          echo line-two >&2
          exit 4
      - run: echo after the red one
  check:
    steps:
      - run: test "$FFU_REQUIRE_GPU" = 1
        env:
          FFU_REQUIRE_GPU: "1"
"""
        r = self.run_local(wf, "--jobs", "lint,check")
        out = r.stdout
        self.assertEqual(r.returncode, 1, out + r.stderr)
        self.assertRegex(out, r"SKIP  lint-01-actions-checkout-v4")
        self.assertRegex(out, r"PASS  lint-02-echo-fine")
        self.assertRegex(out, r"FAIL  lint-03-red-one .*exit 4")
        self.assertIn("| line-two", out)
        self.assertRegex(out, r"PASS  lint-04-echo-after-the-red-one")
        self.assertRegex(out, r"PASS  check-01-test-ffu-require-gpu-1")
        self.assertEqual(len(list(self.tmp.glob("ci-local-*/step-lint-03-red-one.log"))), 1)


    def test_a_not_run_step_keeps_the_summary_from_saying_every_step_passed(self):
        wf = """\
jobs:
  check:
    steps:
      - run: echo fine
      - if: steps.x.outputs.y == 'z'
        run: echo never
"""
        r = self.run_local(wf, "--jobs", "check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("every step passed", r.stdout)
        self.assertIn("1 step(s) NOT RUN", r.stdout)


    def test_temp_folder_env_file_and_precedence_end_to_end(self):
        rt = self.tmp / "rt"
        rt.mkdir()
        (rt / "old").write_text("x", encoding="utf-8")
        wf = """\
env:
  W: workflow
  V: workflow
jobs:
  check:
    env:
      J: job
    steps:
      - run: |
          test ! -e "$RUNNER_TEMP/old"
          test "$TMPDIR" = "$RUNNER_TEMP"
          case $RUNNER_TEMP in */rt) ;; *) exit 5 ;; esac
          echo "A=from-env-file" >> "$GITHUB_ENV"
          echo "S=from-env-file" >> "$GITHUB_ENV"
          echo "V=from-env-file" >> "$GITHUB_ENV"
          echo "J=from-env-file" >> "$GITHUB_ENV"
          echo "TMPDIR=/nope" >> "$GITHUB_ENV"
      - run: |
          test "$A" = from-env-file && test "$S" = step && test "$W" = workflow && test "$TMPDIR" = "$RUNNER_TEMP"
          test "$V" = from-env-file && test "$J" = from-env-file
        env:
          S: step
"""
        r = self.run_local(wf, "--jobs", "check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("every step passed", r.stdout)

    # --- two runs at once (w10271) ---
    # Each step says its job, then waits for the file `go`, so both runs are certainly live together.
    PAIR = """\
jobs:
  check:
    defaults:
      run:
        shell: bash
    steps:
      - name: own
        run: |
          mkdir -p "$GITHUB_WORKSPACE/crosscheck-out" && echo mine > "$RUNNER_TEMP/mark" && echo "i am check"
          touch "$HOLD/up-check"; until [ -e "$HOLD/go" ] || [ -e "$HOLD/go-check" ]; do sleep 0.1; done
          test "$(cat "$RUNNER_TEMP/mark")" = mine && test -d "$GITHUB_WORKSPACE/crosscheck-out"
  check-oracle:
    defaults:
      run:
        shell: bash
    steps:
      - run: echo "i am check-oracle"
  check-release:
    defaults:
      run:
        shell: bash
    steps:
      - name: own
        run: |
          test ! -e "$RUNNER_TEMP/mark" && echo other > "$RUNNER_TEMP/mark" && echo "i am check-release"
          touch "$HOLD/up-check-release"; until [ -e "$HOLD/go" ] || [ -e "$HOLD/go-check-release" ]; do sleep 0.1; done
          test "$(cat "$RUNNER_TEMP/mark")" = other && exit 7
"""

    def start(self, jobs, **env):
        p = subprocess.Popen([git_bash(), str(HERE / "ci_local.sh"), "--why", "a test", "--jobs", jobs], cwd=self.repo,
                             env=dict(self.env, HOLD=self.env["TMPDIR"], CI_LOCAL_STEP_MINUTES="1", **env),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        self.addCleanup(lambda: (p.poll() is None and p.kill(), p.communicate()))
        return p

    def pair_setup(self):
        (self.repo / ".github" / "workflows" / "ci.yml").write_text(self.PAIR, encoding="utf-8")

    def wait_for(self, name, *procs):
        end = time.time() + 60
        while not (self.tmp / name).exists():
            self.assertLess(time.time(), end, f"no {name}")
            for p in procs:
                self.assertIsNone(p.poll(), "a run ended early")
            time.sleep(0.05)

    def frozen_date(self):
        """A `date` that answers one second for the run folder's name: every run starts in the same second."""
        real = shutil.which("date").replace("\\", "/")
        d = self.tmp / "bin" / "date"
        d.write_text('#!/bin/sh\ncase "$1" in +%Y*) echo 20261222-130700 ;; *) exec "' + real + '" "$@" ;; esac\n',
                     encoding="utf-8")
        d.chmod(0o755)
        return {"PATH": str(self.tmp / "bin") + os.pathsep + os.environ["PATH"]}

    def test_two_runs_in_the_same_second_each_run_and_report_their_own_jobs(self):
        self.pair_setup()
        same = self.frozen_date()
        a, b = self.start("check,check-oracle", **same), self.start("check-release", **same)
        self.wait_for("up-check", a, b)
        self.wait_for("up-check-release", a, b)
        # check-release ends first: it must leave the live run's crosscheck-out, runner temp and locks alone
        (self.tmp / "go-check-release").touch()
        b_out, b_err = b.communicate(timeout=60)
        (self.tmp / "go-check").touch()
        a_out, a_err = a.communicate(timeout=60)
        self.assertEqual(a.returncode, 0, a_out + a_err)
        self.assertEqual(b.returncode, 1, b_out + b_err)
        self.assertRegex(a_out, r"PASS  check-01-own")
        self.assertRegex(a_out, r"PASS  check-oracle-01-")
        self.assertIn("every step passed (2 in the plan", a_out)
        self.assertNotIn("check-release", a_out)
        self.assertRegex(b_out, r"FAIL  check-release-01-own .*exit 7")
        self.assertNotRegex(b_out, r"check-01-|check-oracle-01-")
        dirs = {d.name: d for d in self.tmp.glob("ci-local-*")}
        self.assertEqual(set(dirs), {"ci-local-20261222-130700", "ci-local-20261222-130700-2"})
        by_jobs = {(d / "jobs").read_text(encoding="utf-8").split()[0]: d for d in dirs.values()}
        for job in ("check", "check-release"):
            log = (by_jobs[job] / f"step-{job}-01-own.log").read_text(encoding="utf-8")
            self.assertEqual(log.strip(), f"i am {job}")
        self.assertTrue((by_jobs["check"] / "crosscheck-out").is_dir())
        self.assertEqual(list(self.tmp.glob("*.lock*")) + list((self.repo / ".git").glob("ci-local-*")), [])

    def test_a_job_that_shares_a_build_folder_with_a_live_run_is_refused(self):
        self.pair_setup()
        a = self.start("check")
        self.wait_for("up-check", a)
        other = self.tmp / "other-tmp"  # another worker's temp folder: the checkout is what they share
        other.mkdir()
        for jobs in ("check-oracle", "check", "check-oracle,check-release"):
            r = self.run_local(self.PAIR, "--jobs", jobs, TMPDIR=str(other).replace("\\", "/"))
            self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
            self.assertIn("REFUSED, nothing ran", r.stderr)
            self.assertEqual(r.stdout, "")
        r = self.run_local(self.PAIR, "--list", "--jobs", "check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.repo / "crosscheck-out").is_dir())
        (self.tmp / "go").touch()
        out, err = a.communicate(timeout=60)
        self.assertEqual(a.returncode, 0, out + err)
        r = self.run_local(self.PAIR, "--jobs", "check-oracle")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_killed_runs_locks_are_taken_over(self):
        self.pair_setup()
        gone = subprocess.run([git_bash(), "-c", "echo $$"], capture_output=True, text=True).stdout.strip()
        locks = [self.tmp / "rt.lock", self.repo / ".git" / "ci-local-debug.lock"]
        for f in locks:
            f.write_text(f"{gone} /nowhere\n", encoding="utf-8")
        r = self.run_local(self.PAIR, "--jobs", "check-oracle")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.tmp / "rt2").exists())
        self.assertFalse(any(f.exists() for f in locks))

    def failing_ln(self):
        """A `ln` that fails with Permission denied, as Git Bash's ln does on Windows ReFS Dev Drives (w10290)."""
        d = self.tmp / "bin-noln"
        d.mkdir(exist_ok=True)
        ln_bin = d / "ln"
        ln_bin.write_text('#!/bin/sh\necho "ln: failed to create hard link: Permission denied" >&2\nexit 1\n',
                          encoding="utf-8")
        ln_bin.chmod(0o755)
        return {"PATH": str(d) + os.pathsep + os.environ["PATH"]}

    def test_failing_ln_falls_back_to_noclobber_and_takes_over_stale_locks(self):
        self.pair_setup()
        noln = self.failing_ln()
        gone = subprocess.run([git_bash(), "-c", "echo $$"], capture_output=True, text=True).stdout.strip()
        locks = [self.tmp / "rt.lock", self.repo / ".git" / "ci-local-debug.lock"]
        for f in locks:
            f.write_text(f"{gone} /nowhere\n", encoding="utf-8")
        r = self.run_local(self.PAIR, "--jobs", "check-oracle", **noln)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"PASS  check-oracle-01-")
        self.assertFalse(any(f.exists() for f in locks))

    def test_two_runs_racing_for_the_same_lock_with_failing_ln_have_one_winner(self):
        self.pair_setup()
        noln = self.failing_ln()
        a, b = self.start("check", **noln), self.start("check", **noln)
        # Exactly one run wins the debug lock and reaches up-check; the other must be refused with exit 3.
        end = time.time() + 60
        loser = None
        while loser is None or not (self.tmp / "up-check").exists():
            self.assertLess(time.time(), end, "timed out waiting for race winner and loser")
            for p in (a, b):
                if p.poll() is not None and loser is None:
                    loser = p
            time.sleep(0.05)
        winner = b if loser is a else a
        self.assertIsNone(winner.poll(), "winner ended before go")
        l_out, l_err = loser.communicate(timeout=30)
        self.assertEqual(loser.returncode, 3, l_out + l_err)
        self.assertIn("REFUSED, nothing ran", l_err)
        self.assertEqual(l_out, "")
        (self.tmp / "go").touch()
        w_out, w_err = winner.communicate(timeout=60)
        self.assertEqual(winner.returncode, 0, w_out + w_err)
        self.assertRegex(w_out, r"PASS  check-01-own")
        self.assertEqual(list(self.tmp.glob("*.lock*")) + list((self.repo / ".git").glob("ci-local-*")), [])

    def test_incomplete_lock_file_waits_for_full_line_without_corruption(self):
        self.pair_setup()
        noln = self.failing_ln()
        gone = subprocess.run([git_bash(), "-c", "echo $$"], capture_output=True, text=True).stdout.strip()
        lock = self.repo / ".git" / "ci-local-debug.lock"
        # Simulate a racing set -C writer that has created the lock file but not yet written the trailing newline.
        lock.write_text(f"{gone}", encoding="utf-8")
        p = self.start("check-oracle", **noln)
        time.sleep(0.4)
        self.assertIsNone(p.poll(), "ci_local.sh should wait while lock line is incomplete")
        self.assertEqual(lock.read_text(encoding="utf-8"), f"{gone}")
        # Completing the line lets ci_local.sh see the dead PID, take over the lock, and pass.
        lock.write_text(f"{gone} /nowhere\n", encoding="utf-8")
        out, err = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 0, out + err)
        self.assertRegex(out, r"PASS  check-oracle-01-")
        self.assertFalse(lock.exists())

    def test_lock_creation_failure_reports_reason_without_delete_hint(self):
        # Extract live() and claim() from ci_local.sh and verify that failing lock creation reports the actual error
        # rather than telling the user to delete a lock file that does not exist (w10290).
        script = (HERE / "ci_local.sh").read_text(encoding="utf-8")
        start = script.index("locks=()")
        end = script.index("# The steps' RUNNER_TEMP")
        harness = self.tmp / "claim_err.sh"
        missing = (self.tmp / "no-such-dir" / "rt.lock").as_posix()
        harness.write_text(
            "#!/usr/bin/env bash\nset -uo pipefail\n"
            f'run_dir="{self.tmp.as_posix()}/run"\n'
            + script[start:end]
            + f'claim "{missing}"\n',
            encoding="utf-8",
        )
        r = subprocess.run([git_bash(), str(harness)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("cannot create", r.stderr)
        self.assertNotIn("delete it", r.stderr)

    # --- tracked capture folder restore (w9992, w10291) ---
    def setup_tracked_captures(self, names):
        caps = self.repo / "warp-captures"
        caps.mkdir(exist_ok=True)
        for name in names:
            (caps / name).write_text(f"orig-{name}\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "warp-captures"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-q", "-m", "add captures"], check=True)
        return caps

    def wrap_git(self, body):
        real_git = shutil.which("git").replace("\\", "/")
        d = self.tmp / "bin-git"
        d.mkdir(exist_ok=True)
        g = d / "git"
        g.write_text(f'#!/bin/sh\nREAL_GIT="{real_git}"\n{body}\n', encoding="utf-8")
        g.chmod(0o755)
        return {"PATH": str(d) + os.pathsep + os.environ["PATH"]}

    def test_tracked_captures_are_restored_in_one_batched_git_call(self):
        caps = self.setup_tracked_captures(["a.png", "b.png", "c.png", "d.png", "pre-dirty.png"])
        (caps / "pre-dirty.png").write_text("user-edit\n", encoding="utf-8")
        log = (self.tmp / "git-restore.log").as_posix()
        env = self.wrap_git(
            f'case " $* " in *" restore "*|*" checkout "*) echo "$*" >> "{log}" ;; esac\n'
            'exec "$REAL_GIT" "$@"'
        )
        wf = """\
jobs:
  check:
    defaults:
      run:
        shell: bash
    steps:
      - run: |
          for f in a.png b.png c.png d.png; do echo "run-$f" > "$GITHUB_WORKSPACE/warp-captures/$f"; done
          echo "new-file" > "$GITHUB_WORKSPACE/warp-captures/extra.png"
"""
        r = self.run_local(wf, "--jobs", "check", **env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("warp-captures: tracked; restored 4 rewritten, removed 1 new", r.stdout)
        self.assertNotIn("WARNING", r.stdout + r.stderr)
        for f in ("a.png", "b.png", "c.png", "d.png"):
            self.assertEqual((caps / f).read_text(encoding="utf-8"), f"orig-{f}\n")
        self.assertEqual((caps / "pre-dirty.png").read_text(encoding="utf-8"), "user-edit\n")
        self.assertFalse((caps / "extra.png").exists())
        restore_calls = Path(log).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(restore_calls), 1, restore_calls)
        self.assertIn("--pathspec-from-file=", restore_calls[0])

    def test_tracked_captures_retry_when_first_restore_leaves_a_file_dirty(self):
        caps = self.setup_tracked_captures(["a.png", "b.png"])
        log = (self.tmp / "git-restore-retry.log").as_posix()
        flag = (self.tmp / "missed-once").as_posix()
        b_path = (caps / "b.png").as_posix()
        env = self.wrap_git(
            f'case " $* " in *" restore "*)\n'
            f'  echo "$*" >> "{log}"\n'
            f'  "$REAL_GIT" "$@"\n'
            f'  rc=$?\n'
            f'  if [ ! -e "{flag}" ]; then touch "{flag}"; echo "still-dirty" > "{b_path}"; fi\n'
            f'  exit $rc ;;\n'
            f'esac\n'
            f'exec "$REAL_GIT" "$@"'
        )
        wf = """\
jobs:
  check:
    defaults:
      run:
        shell: bash
    steps:
      - run: |
          echo "run-a" > "$GITHUB_WORKSPACE/warp-captures/a.png"
          echo "run-b" > "$GITHUB_WORKSPACE/warp-captures/b.png"
"""
        r = self.run_local(wf, "--jobs", "check", **env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("WARNING", r.stdout + r.stderr)
        self.assertEqual((caps / "a.png").read_text(encoding="utf-8"), "orig-a.png\n")
        self.assertEqual((caps / "b.png").read_text(encoding="utf-8"), "orig-b.png\n")
        self.assertEqual(len(Path(log).read_text(encoding="utf-8").splitlines()), 2)

    def test_tracked_captures_reports_files_still_dirty_after_retry(self):
        caps = self.setup_tracked_captures(["a.png", "b.png"])
        b_path = (caps / "b.png").as_posix()
        env = self.wrap_git(
            f'case " $* " in *" restore "*)\n'
            f'  "$REAL_GIT" "$@"\n'
            f'  echo "stuck-dirty" > "{b_path}"\n'
            f'  exit 0 ;;\n'
            f'esac\n'
            f'exec "$REAL_GIT" "$@"'
        )
        wf = """\
jobs:
  check:
    defaults:
      run:
        shell: bash
    steps:
      - run: |
          echo "run-a" > "$GITHUB_WORKSPACE/warp-captures/a.png"
          echo "run-b" > "$GITHUB_WORKSPACE/warp-captures/b.png"
"""
        r = self.run_local(wf, "--jobs", "check", **env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WARNING: 1 file(s) still dirty after restore retry", r.stdout)
        self.assertIn("warp-captures/b.png", r.stderr)
        self.assertEqual((caps / "a.png").read_text(encoding="utf-8"), "orig-a.png\n")

    def test_no_temp_folder_of_its_own_stops_it(self):
        env = {k: v for k, v in self.env.items() if k not in ("TMPDIR", "TMP", "TEMP")}
        (self.repo / ".github" / "workflows" / "ci.yml").write_text("jobs:\n  check:\n    steps:\n      - run: true\n",
                                                                      encoding="utf-8")
        r = subprocess.run([git_bash(), str(HERE / "ci_local.sh"), "--list"], cwd=self.repo, env=env,
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("set TMPDIR", r.stderr)


class GateAndCheckWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_gate_job_runner_os_and_ref_name(self):
        wf = """\
name: ci
jobs:
  gate:
    if: ${{ !(github.event_name == 'push' || github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/') || inputs.batch) }}
    runs-on: ffu
    steps:
      - name: mirror on linux
        if: runner.os == 'Linux'
        run: echo mirror
      - id: base
        run: echo "branch=${{ github.ref_name }}"
      - name: win cache
        if: runner.os == 'Windows' && steps.reuse.outputs.reuse == ''
        run: echo win
      - name: ffu-ui no gpu
        if: steps.reuse.outputs.reuse == '' && contains(format(',{0},', steps.sel.outputs.crates), ',ffu-ui,')
        run: cargo check -p ffu-ui --no-default-features --locked
  check:
    runs-on: [self-hosted, ffu-gpu, X64, Linux]
    steps:
      - name: remap
        if: runner.os == 'Windows' || runner.os == 'Linux'
        run: echo remap
      - run: echo ok
"""
        code, rows, _ = plan(self.tmp, wf, jobs="gate")
        self.assertEqual(code, 0)
        by = {r[3]: r for r in rows}
        self.assertEqual(by['echo "branch=${{ github.ref_name }}"'][0], "RUN")
        script = Path(by['echo "branch=${{ github.ref_name }}"'][2]).read_text(encoding="utf-8")
        self.assertIn("branch=main", script)
        self.assertEqual(by["ffu-ui no gpu"][0], "SKIP")
        self.assertIn("NOT RUN", by["ffu-ui no gpu"][2])
        self.assertEqual(ci_local.check_workflow(self.tmp / "repo"), [])

    def test_check_subcommand_passes_and_catches_unparseable_constructs(self):
        wf_dir = self.tmp / "repo" / ".github" / "workflows"
        wf_dir.mkdir(parents=True)
        good = "jobs:\n  check:\n    runs-on: [self-hosted, Linux]\n    steps:\n      - run: echo ok\n"
        (wf_dir / "ci.yml").write_text(good, encoding="utf-8")
        self.assertEqual(ci_local.main(["check", "--repo", str(self.tmp / "repo")]), 0)
        (wf_dir / "ci.yml").write_text(good + "        bogus-key: 1\n", encoding="utf-8")
        self.assertEqual(ci_local.main(["check", "--repo", str(self.tmp / "repo")]), 2)

    @unittest.skipUnless(os.environ.get("FFU_REPO"), "set FFU_REPO to an ffu checkout to test against real ci.yml")
    def test_real_ffu_ci_yml(self):
        probs = ci_local.check_workflow(Path(os.environ["FFU_REPO"]))
        self.assertEqual(probs, [])


if __name__ == "__main__":
    unittest.main()
