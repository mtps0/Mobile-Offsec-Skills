#!/usr/bin/env bash
# triage.sh - validates the case records before triaging or generating the report.
# Usage: ./scripts/triage.sh [engagement-path]
# No dependencies: jsonschema is used only if installed.
set -u
ROOT="${1:-$(cd "$(dirname "$0")/.." && pwd)}"
cd "$ROOT" || exit 2

python3 - "$ROOT" <<'PY'
import json, sys, os, collections

root = sys.argv[1]
schema_path = os.path.join(root, "findings.schema.json")
f_path = os.path.join(root, "findings.jsonl")
v_path = os.path.join(root, "verdicts.jsonl")

if not os.path.isfile(schema_path):
    sys.exit("missing findings.schema.json, copy it from templates/findings.schema.json")

schema = json.load(open(schema_path))
required = schema["required"]
props = schema["properties"]
problems = []

records = []
for i, line in enumerate(open(f_path, encoding="utf-8").read().splitlines(), 1):
    if not line.strip():
        continue
    try:
        r = json.loads(line)
    except Exception as exc:
        problems.append(f"findings.jsonl:{i}: does not parse ({exc})")
        continue
    for k in required:
        if k not in r:
            problems.append(f"findings.jsonl:{i}: missing {k}")
    for k, v in r.items():
        if k not in props:
            problems.append(f"findings.jsonl:{i}: undeclared field {k!r}")
            continue
        enum = props[k].get("enum")
        if enum and v not in enum:
            problems.append(f"findings.jsonl:{i}: {k}={v!r} outside the enum")
    if r.get("status") not in (None, "new", "confirmed"):
        problems.append(f"findings.jsonl:{i}: the operator does not write status {r.get('status')!r}")
    records.append(r)

try:
    import jsonschema
    validator = jsonschema.Draft202012Validator(schema)
    for i, r in enumerate(records, 1):
        for err in validator.iter_errors(r):
            problems.append(f"findings.jsonl:{i}: {err.message}")
except ImportError:
    pass

for dup, n in collections.Counter(r.get("id") for r in records).items():
    if n > 1:
        problems.append(f"id repeated: {dup}")

verdicts = []
for i, line in enumerate(open(v_path, encoding="utf-8").read().splitlines(), 1):
    if not line.strip():
        continue
    try:
        verdicts.append(json.loads(line))
    except Exception as exc:
        problems.append(f"verdicts.jsonl:{i}: does not parse ({exc})")

known = {r.get("id") for r in records}
for v in verdicts:
    if v.get("id") not in known:
        problems.append(f"verdicts.jsonl: verdict on nonexistent id {v.get('id')!r}")
    for k in ("id", "verdict", "reason", "evidence_checked", "by", "ts"):
        if k not in v:
            problems.append(f"verdicts.jsonl: {v.get('id')!r} without {k}")
    if v.get("verdict") == "uncertain" and not v.get("question"):
        problems.append(f"verdicts.jsonl: {v.get('id')!r} uncertain without question")
    if v.get("verdict") == "fp" and not v.get("reason"):
        problems.append(f"verdicts.jsonl: {v.get('id')!r} fp without reason")

print(f"findings: {len(records)}  verdicts: {len(verdicts)}")
if records:
    print("by status:", dict(collections.Counter(r.get("status") for r in records)))
    print("by app   :", dict(collections.Counter(r.get("app") for r in records)))

if problems:
    print("FAIL")
    for p in problems:
        print("  -", p)
    sys.exit(1)
print("OK")
PY
