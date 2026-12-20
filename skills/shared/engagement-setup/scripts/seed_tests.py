#!/usr/bin/env python3
"""Seeds tests/<CODE>.md from a mobile-test-catalog reference.

Usage:
    python3 seed_tests.py APK1 android /path/to/case
    python3 seed_tests.py SVC1 api /path/to/case

Searches for the reference in the mobile-test-catalog skill across the skill
directories on the machine and the repository layout. If it does not appear, pass
--catalog.

Does not overwrite an existing matrix: filling the matrix is the auditor's work and a
second pass would delete the results. To regenerate it you have to pass --force.
"""
import argparse
import glob
import os
import re
import sys

AXES = {"android": "android.md", "ios": "ios.md", "api": "api.md"}


def find_catalog(axis, explicit=None):
    if explicit:
        return explicit
    name = AXES[axis]
    here = os.path.dirname(os.path.abspath(__file__))
    roots = [os.path.normpath(os.path.join(here, "..", "..", ".."))]
    roots += [p for p in os.environ.get("AGENT_SKILLS_DIR", "").split(os.pathsep) if p]
    roots += glob.glob(os.path.expanduser("~/.*/skills"))
    roots += glob.glob(os.path.expanduser("~/*/skills"))
    roots.append(os.path.join(os.getcwd(), "skills"))
    for root in roots:
        for dirpath, _dirs, files in os.walk(root):
            if name in files and "mobile-test-catalog" in dirpath:
                return os.path.join(dirpath, name)
    raise SystemExit(f"cannot find {name} in {roots}. Pass --catalog.")


def parse(path):
    sections = []
    title, rows, prose = None, [], []

    def flush():
        if title is not None:
            sections.append((title, rows if rows else None, prose))

    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("## "):
            flush()
            title, rows, prose = line[3:].strip(), [], []
            continue
        if title is None:
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and not set(cells[0]) <= set("-: "):
                low = cells[0].lower()
                if low not in ("test", "prueba", "test name"):
                    if len(cells) >= 3 and re.match(r"^`?MASVS-", cells[1]):
                        rows.append((cells[0], cells[2]))
                    else:
                        rows.append((cells[0], cells[1]))
        elif line.strip():
            prose.append(line.strip())
    flush()
    return sections


def render(code, axis, catalog):
    out = [
        f"# {code} - test matrix",
        "",
        f"Asset: {code}. Reference: mobile-test-catalog skill, references/{AXES[axis]}",
        "Result: OK, finding id, N/A with reason, BLOCKED with reason.",
        "",
    ]
    total = 0
    for title, rows, prose in parse(catalog):
        out.append(f"## {title}")
        out.append("")
        if rows:
            out.append("| Test | Objective | Result |")
            out.append("|---|---|---|")
            for test, objective in rows:
                out.append(f"| {test} | {objective} | |")
                total += 1
        if prose:
            out.append("\n".join(prose))
        out.append("")
    return "\n".join(out) + "\n", total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("axis", choices=sorted(AXES))
    ap.add_argument("case")
    ap.add_argument("--catalog")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not re.match(r"^[A-Z]{2,3}[0-9]+$", args.code):
        raise SystemExit(f"invalid code {args.code!r}: the validator requires ^[A-Z]{{2,3}}[0-9]+$")

    target = os.path.join(args.case, "tests", f"{args.code}.md")
    if os.path.exists(target) and not args.force:
        raise SystemExit(f"{target} already exists. A second pass would delete the results. Use --force if you really want to regenerate it.")

    catalog = find_catalog(args.axis, args.catalog)
    body, total = render(args.code, args.axis, catalog)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    open(target, "w", encoding="utf-8").write(body)
    print(f"{target}: {total} tests seeded from {os.path.basename(catalog)}")


if __name__ == "__main__":
    main()
