#!/usr/bin/env python3
"""Hold every skill, role and checklist to a byte budget that only goes down (w8914).

Each SKILL.md, role file and evidence-gate checklist has a cap in scripts/budgets.json, set at its size when it came in.
The check fails when a file is over its cap, and also when it is more than `slack` (5%) under it: a cut lowers its cap
in the same pull request, so the budget follows the file down and never leaves room to grow back. A new SKILL.md over
`new_skill_max` (16,000 bytes) fails: after a compaction Claude Code keeps only about the first 5,000 tokens of each
skill it re-attaches, so a skill's core must fit there and the rest goes in reference files the core names
(docs/harness-cleanup-2026-12/plan-fable-5-2.md). Totals (the description lines every session carries, the lessons) have
caps too. Sizes are bytes with CRLF counted as LF, so a Windows checkout measures what CI measures.

    python3 scripts/check_sizes.py            # check
    python3 scripts/check_sizes.py --write    # add caps for new files, lower caps to sizes, drop caps of gone files

--write never raises a cap. Text added to a capped file costs as many bytes cut from the same file. A cap is raised
only by a hand edit of budgets.json that a reviewer sees in the diff, with an owner's own words raising it quoted in
the pull request (Ben, 2026-12-17, request w8978: "Added always-loaded text costs as many bytes cut, unless an owner raises the cap.").
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BUDGETS = Path("scripts/budgets.json")
FILE_GLOBS = ("plugins/*/skills/*/SKILL.md", "plugins/*/agents/*.md",
              "plugins/ff-agents/skills/evidence-gate/checklists/*.md")
TOTALS = {
    "skill descriptions": ("plugins/*/skills/*/SKILL.md", "description"),
    "role descriptions": ("plugins/*/agents/*.md", "description"),
    "evidence-gate lessons": ("plugins/ff-agents/skills/evidence-gate/lessons/*.md", "bytes"),
}


def size(path: Path) -> int:
    return len(path.read_bytes().replace(b"\r\n", b"\n"))


def description(path: Path) -> int:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    d = m and re.search(r"^description:\s*(.*)$", m.group(1), re.M)
    return len(d.group(1).strip().strip('"').encode("utf-8")) if d else 0


def measure(root: Path) -> tuple[dict[str, int], dict[str, int]]:
    files = {p.relative_to(root).as_posix(): size(p) for g in FILE_GLOBS for p in sorted(root.glob(g))}
    totals = {name: sum(description(p) if kind == "description" else size(p) for p in root.glob(g))
              for name, (g, kind) in TOTALS.items()}
    return files, totals


def problems(root: Path, budgets: dict) -> list[str]:
    files, totals = measure(root)
    slack, new_max, caps = budgets["slack"], budgets["new_skill_max"], budgets["files"]
    out = []

    def judge(what: str, now: int, cap: int) -> None:
        if now > cap:
            out.append(f"{what}: {now:,} bytes, over its cap of {cap:,}. Cut as many bytes as you added (move detail "
                       f"to a reference file the core names); raise the cap in {BUDGETS.as_posix()} only with an "
                       f"owner's words raising it, quoted in the pull request (Ben, w8978)")
        elif now < cap * (1 - slack):
            out.append(f"{what}: {now:,} bytes, more than {slack:.0%} under its cap of {cap:,}. Lower the cap with "
                       f"python3 scripts/check_sizes.py --write")

    for path, now in files.items():
        if path in caps:
            judge(path, now, caps[path])
        elif path.endswith("/SKILL.md") and now > new_max:
            out.append(f"{path}: a new skill of {now:,} bytes, over {new_max:,}. Keep its core under that and put the "
                       f"rest in reference files it names")
        else:
            out.append(f"{path}: no cap. Add one with python3 scripts/check_sizes.py --write")
    for path in caps:
        if path not in files:
            out.append(f"{path}: has a cap but no file. Drop it with python3 scripts/check_sizes.py --write")
    for name, now in totals.items():
        judge(f"total of {name}", now, budgets["totals"][name])
    return out


def write(root: Path, budgets: dict) -> dict:
    files, totals = measure(root)
    caps = budgets["files"]
    new = {}
    for path, now in files.items():
        if path in caps:
            new[path] = min(caps[path], now)
        elif not (path.endswith("/SKILL.md") and now > budgets["new_skill_max"]):
            new[path] = now
    budgets["files"] = dict(sorted(new.items()))
    budgets["totals"] = {k: min(budgets["totals"].get(k, v), v) for k, v in totals.items()}
    return budgets


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--write", action="store_true", help="add caps for new files, lower caps, drop gone files")
    args = ap.parse_args(argv)
    root = Path(args.root)
    budgets = json.loads((root / BUDGETS).read_text(encoding="utf-8"))
    if args.write:
        text = json.dumps(write(root, budgets), indent=1) + "\n"
        (root / BUDGETS).write_bytes(text.encode("utf-8"))
    found = problems(root, budgets)
    for line in found:
        print(f"::error::{line}")
    print(f"sizes: {'FAIL' if found else 'OK'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
