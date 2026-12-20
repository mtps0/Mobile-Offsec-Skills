#!/usr/bin/env python3
"""Validates the structure of an engagement. Usage: validate_engagement.py <path>

Two identifier modes:
  - shared: engagement.json carries ids: {"prefix": ..., "digits": n, "shared": true}
    A single pattern for the whole case and each finding declares env (api, android, ios).
  - per asset: each app and each API carries id_prefix and id_digits.
"""
import json
import os
import re
import sys

REQUIRED_FILES = [
    "engagement.json", "engagement-info.md", "scope.md", "AGENTS.md",
    "rubric.md", "README.md", "findings.jsonl", "verdicts.jsonl",
    "findings.schema.json",
]
REQUIRED_DIRS = ["target", "evidence", "tests", "report/out", "scripts"]
CODE_RE = re.compile(r"^[A-Z]{2,3}[0-9]+$")
ENVS = ("android", "ios", "api", "web")


def main(root):
    problems = []
    for f in REQUIRED_FILES:
        if not os.path.isfile(os.path.join(root, f)):
            problems.append(f"missing file {f}")
    for d in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(root, d)):
            problems.append(f"missing directory {d}")

    path = os.path.join(root, "engagement.json")
    if not os.path.isfile(path):
        print("\n".join(problems))
        return 1
    try:
        e = json.load(open(path))
    except Exception as exc:
        problems.append(f"engagement.json does not parse: {exc}")
        print("\n".join(problems))
        return 1

    ref = str(e.get("engagement", ""))
    if not ref or "TODO" in ref.upper():
        problems.append("missing project reference, it is provided by the client")
    if not e.get("report_language"):
        problems.append("missing report_language in engagement.json")
    if not e.get("client"):
        problems.append("missing client in engagement.json")

    apps = e.get("apps") or []
    apis = e.get("apis") or []
    if not apps:
        problems.append("the engagement has no app")

    shared = e.get("ids") or {}
    shared_re = None
    if shared.get("shared") and shared.get("prefix") and isinstance(shared.get("digits"), int):
        shared_re = re.compile(rf"^{re.escape(shared['prefix'])}[0-9]{{{shared['digits']}}}$")

    codes = []
    id_re = {}
    for a in apps:
        code = a.get("code", "")
        codes.append(code)
        if not CODE_RE.match(code):
            problems.append(f"invalid app code: {code!r}")
        plat = a.get("platform")
        if plat not in ("android", "ios", "web"):
            problems.append(f"{code}: platform must be android, ios or web, it is {plat!r}")
        if plat == "android" and not a.get("package"):
            problems.append(f"{code}: missing package")
        if plat == "ios" and not a.get("bundle"):
            problems.append(f"{code}: missing bundle")
        if plat == "web" and not (a.get("host") or a.get("base")):
            problems.append(f"{code}: missing host or base")
        if plat in ("android", "ios") and not a.get("version"):
            problems.append(f"{code}: missing version")
        if not shared_re:
            prefix = a.get("id_prefix")
            digits = a.get("id_digits")
            if not prefix:
                problems.append(f"{code}: missing id_prefix")
            if not isinstance(digits, int) or not 1 <= digits <= 6:
                problems.append(f"{code}: id_digits must be an integer between 1 and 6")
            if prefix and isinstance(digits, int):
                id_re[code] = re.compile(rf"^{re.escape(prefix)}[0-9]{{{digits}}}$")

    for x in apis:
        code = x.get("code", "")
        codes.append(code)
        if not CODE_RE.match(code):
            problems.append(f"invalid API code: {code!r}")
        if not x.get("base"):
            problems.append(f"{code}: missing base")
        if not shared_re:
            prefix = x.get("id_prefix")
            digits = x.get("id_digits")
            if not prefix or not isinstance(digits, int):
                problems.append(f"{code}: missing id_prefix or id_digits")
            elif prefix:
                id_re[code] = re.compile(rf"^{re.escape(prefix)}[0-9]{{{digits}}}$")
        for ref_app in x.get("apps", []):
            if ref_app not in [a.get("code") for a in apps]:
                problems.append(f"{code}: nonexistent app reference {ref_app}")

    dups = {c for c in codes if codes.count(c) > 1}
    if dups:
        problems.append(f"duplicate codes: {sorted(dups)}")

    if not shared_re:
        prefixes = {k: v.pattern for k, v in id_re.items()}
        if len(set(prefixes.values())) != len(prefixes):
            problems.append("two assets produce the same id pattern")

    # one test file per asset
    for code in codes:
        tests = os.path.join(root, "tests", f"{code}.md")
        if not os.path.isfile(tests):
            problems.append(f"missing tests/{code}.md")

    lines = [l for l in open(os.path.join(root, "findings.jsonl"), encoding="utf-8").read().splitlines() if l.strip()]
    seen = {}
    for i, line in enumerate(lines, 1):
        try:
            f = json.loads(line)
        except Exception as exc:
            problems.append(f"findings.jsonl line {i}: does not parse ({exc})")
            continue
        for key in ("id", "title", "platform", "severity_raw", "status", "evidence", "claim", "masvs"):
            if key not in f:
                problems.append(f"findings.jsonl line {i}: missing {key}")
        seen[f.get("id")] = seen.get(f.get("id"), 0) + 1
        app = f.get("app")
        if app and app not in codes:
            problems.append(f"findings.jsonl line {i}: unknown app {app!r}")
            continue
        if shared_re:
            if not shared_re.match(str(f.get("id", ""))):
                problems.append(f"findings.jsonl line {i}: id {f.get('id')!r} does not match the shared pattern")
            env = f.get("env")
            if env not in ENVS:
                problems.append(f"findings.jsonl line {i}: env must be android, ios or api, it is {env!r}")
        elif app and app in id_re and not id_re[app].match(str(f.get("id", ""))):
            problems.append(f"findings.jsonl line {i}: id {f.get('id')!r} does not match the pattern of {app}")
        if f.get("platform") == "api" and not apis:
            problems.append(f"findings.jsonl line {i}: platform api without declared APIs")

    dup_ids = sorted(k for k, v in seen.items() if v > 1)
    if dup_ids:
        problems.append(f"duplicate ids in findings.jsonl: {dup_ids}")

    if problems:
        print("FAIL")
        for p in problems:
            print("  -", p)
        return 1

    print(f"OK: {ref} | {len(apps)} app(s) | {len(apis)} API(s) | {len(lines)} finding(s)")
    if shared_re:
        print(f"  shared id space: {shared_re.pattern}")
    for code in codes:
        patron = id_re.get(code).pattern if id_re.get(code) else "shared"
        print(f"  {code}: {patron} | tests/{code}.md")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: validate_engagement.py <engagement-path>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
