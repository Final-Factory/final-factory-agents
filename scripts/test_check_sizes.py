"""Tests for check_sizes.py and check_ids.py (w8914): budgets that only go down, and ids a cut must keep."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_ids as ci  # noqa: E402
import check_sizes as cs  # noqa: E402

SKILL = "plugins/p/skills/s/SKILL.md"


def repo(d: str, files: dict[str, str], caps: dict[str, int] | None = None, totals: dict[str, int] | None = None) -> Path:
    root = Path(d)
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(text.encode("utf-8"))
    (root / "scripts").mkdir(exist_ok=True)
    budgets = {"slack": 0.05, "new_skill_max": 100, "files": caps or {},
               "totals": totals if totals is not None else cs.measure(root)[1]}
    (root / cs.BUDGETS).write_text(json.dumps(budgets), encoding="utf-8")
    return root


def body(n: int) -> str:
    head = "---\nname: s\ndescription: d\n---\n"
    return head + "x" * (n - len(head))


class Sizes(unittest.TestCase):
    def run_check(self, files, caps=None, totals=None):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d, files, caps, totals)
            return cs.problems(root, json.loads((root / cs.BUDGETS).read_text(encoding="utf-8")))

    def test_at_or_just_under_the_cap_passes(self):
        self.assertEqual(self.run_check({SKILL: body(100)}, {SKILL: 100}), [])
        self.assertEqual(self.run_check({SKILL: body(96)}, {SKILL: 100}), [])

    def test_over_the_cap_fails(self):
        self.assertIn("over its cap", self.run_check({SKILL: body(101)}, {SKILL: 100})[0])

    def test_well_under_the_cap_asks_to_lower_it(self):
        self.assertIn("Lower the cap", self.run_check({SKILL: body(90)}, {SKILL: 100})[0])

    def test_crlf_counts_as_lf(self):
        crlf = body(100).replace("\n", "\r\n")
        self.assertEqual(self.run_check({SKILL: crlf}, {SKILL: 100}), [])

    def test_new_big_skill_fails_and_new_small_one_needs_a_cap(self):
        self.assertIn("a new skill", self.run_check({SKILL: body(150)})[0])
        self.assertIn("no cap", self.run_check({SKILL: body(80)})[0])

    def test_cap_of_a_gone_file_fails(self):
        self.assertIn("no file", self.run_check({}, {SKILL: 100})[0])

    def test_description_total(self):
        found = self.run_check({SKILL: body(80)}, {SKILL: 80}, {"skill descriptions": 0, "role descriptions": 0,
                                                                  "evidence-gate lessons": 0})
        self.assertTrue(any("total of skill descriptions" in f for f in found))

    def test_write_lowers_adds_and_drops_but_never_raises(self):
        with tempfile.TemporaryDirectory() as d:
            big = "plugins/p/agents/r.md"
            root = repo(d, {SKILL: body(80), big: body(500)}, {SKILL: 100, big: 400, "plugins/p/agents/gone.md": 5})
            out = cs.write(root, json.loads((root / cs.BUDGETS).read_text(encoding="utf-8")))
            self.assertEqual(out["files"], {big: 400, SKILL: 80})


class Ids(unittest.TestCase):
    def test_regex(self):
        found = ci.ID.findall("w1222 and (w4735) and #1186, not w12, #12, abc#1234, w8914-pr1 or a/w1234")
        self.assertEqual(found, ["w1222", "w4735", "#1186"])

    def test_a_cut_id_fails_unless_retired_with_a_reason(self):
        self.assertEqual(len(ci.problems({"w1", "w2"}, {"w2"}, {})), 1)
        self.assertEqual(ci.problems({"w1", "w2"}, {"w2"}, {"w1": "rule cut in #9"}), [])
        self.assertIn("no reason", ci.problems({"w1"}, set(), {"w1": ""})[0])

    def test_git_base_against_the_working_tree(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            g = ["git", "-c", "user.email=t@t", "-c", "user.name=t"]
            subprocess.run(["git", "init", "-q"], cwd=d, check=True)
            (root / "plugins/a").mkdir(parents=True)
            (root / "plugins/a/x.md").write_text("rule (w1234, #5678)\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=d, check=True)
            subprocess.run(g + ["commit", "-q", "-m", "x"], cwd=d, check=True)
            self.assertEqual(ci.ids_at(root, "HEAD"), {"w1234", "#5678"})
            (root / "plugins/a/x.md").write_text("rule (w1234)\n", encoding="utf-8")
            (root / "plugins/a/moved.md").write_text("moved (#5678)\n", encoding="utf-8")
            self.assertEqual(ci.ids_at(root, None), {"w1234", "#5678"})


if __name__ == "__main__":
    unittest.main()
