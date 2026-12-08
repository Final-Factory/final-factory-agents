#!/usr/bin/env python3
"""A cut keeps the incidents its rules rest on (w8914).

Every rule in these skills names the request (w1234) or pull request (#1234) it came from, and the clean-up moves and
cuts text. This check fails when an id present in plugins/**/*.md at the base is in none of them at HEAD, unless
scripts/retired-ids.txt lists it with a reason ("w1234 the rule it carried was cut in #1300 because ..."). Moving a
rule to a reference file keeps its id, so only a real cut needs a line there. It reads git only (the runner has no
GitHub API).

    python3 scripts/check_ids.py --base <commit>     # in CI: the pull request's merge base
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ID = re.compile(r"(?<![\w/#&-])(w\d{3,5}|#\d{3,5})(?![\w-])")
RETIRED = Path("scripts/retired-ids.txt")


def ids_at(root: Path, rev: str | None) -> set[str]:
    """Ids in plugins/**/*.md at a commit, or in the working tree (tracked and new files) when rev is None."""
    if rev:
        names = subprocess.run(["git", "ls-tree", "-r", "--name-only", rev, "plugins"], cwd=root, check=True,
                               capture_output=True, text=True).stdout.split("\n")
        md = [n for n in names if n.endswith(".md")]
        out: set[str] = set()
        # one cat-file --batch process for every blob, not one git call per file
        blobs = "".join(f"{rev}:{n}\n" for n in md)
        data = subprocess.run(["git", "cat-file", "--batch"], cwd=root, input=blobs.encode("utf-8"), check=True,
                              capture_output=True).stdout
        out.update(ID.findall(data.decode("utf-8", "replace")))
        return out
    return {i for p in (root / "plugins").rglob("*.md") for i in ID.findall(p.read_text("utf-8", "replace"))}


def retired(root: Path) -> dict[str, str]:
    out = {}
    path = root / RETIRED
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        line = line.strip()
        if line and not line.startswith("#"):
            key, _, why = line.partition(" ")
            out[key] = why.strip()
    return out


def problems(base_ids: set[str], head_ids: set[str], gone_ok: dict[str, str]) -> list[str]:
    out = []
    for i in sorted(base_ids - head_ids):
        if i not in gone_ok:
            out.append(f"{i} was in the skills at the base and is nowhere now. Keep the incident with the rule it "
                       f"guards (moving a rule keeps its id), or list it in {RETIRED.as_posix()} with the reason the rule went")
        elif not gone_ok[i]:
            out.append(f"{i} is in {RETIRED.as_posix()} with no reason")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--base", required=True, help="the commit to compare with (the pull request's merge base)")
    args = ap.parse_args(argv)
    root = Path(args.root)
    found = problems(ids_at(root, args.base), ids_at(root, None), retired(root))
    for line in found:
        print(f"::error::{line}")
    print(f"ids: {'FAIL' if found else 'OK'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
