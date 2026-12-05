#!/usr/bin/env python3
"""Report declared local prerequisites without loading or executing a skill."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SECTION = re.compile(r"^## ([a-z0-9][a-z0-9-]*)$")
EXTERNAL_ROW = re.compile(r"^\| `([^`]+)` \| غير مرفق / External or missing \|$")
BUNDLED_ROW = re.compile(r"^\| `([^`]+)` \| مرفق / Bundled \|$")


def inventory(text: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if section := SECTION.fullmatch(line):
            current = section[1]
            if current in result:
                raise ValueError(f"Duplicate skill in inventory: {current}")
            result[current] = []
        elif line.startswith("| `"):
            if current is None:
                raise ValueError("Dependency row is outside a skill section.")
            if external := EXTERNAL_ROW.fullmatch(line):
                result[current].append(external[1])
            elif not BUNDLED_ROW.fullmatch(line):
                raise ValueError(f"Unrecognized dependency row for {current}.")
    if not result:
        raise ValueError("No skill sections found in dependency inventory.")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", help="Exact folder name from the catalog")
    args = parser.parse_args(argv)
    try:
        dependencies = inventory((ROOT / "docs/DEPENDENCIES.md").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Cannot check readiness: {exc}", file=sys.stderr)
        return 2
    if args.skill not in dependencies:
        print("Unknown skill. Use the exact folder name from the catalog.", file=sys.stderr)
        return 2

    missing = dependencies[args.skill]
    if missing:
        print(f"{args.skill}: external or missing paths listed ({len(missing)})")
        for path in missing:
            print(f"  - {path}")
        print("Review the source instructions and obtain required resources before use.")
        return 1

    print(f"{args.skill}: no external paths listed in the inventory.")
    print("Runtime tools, permissions, and skill behavior are not checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
