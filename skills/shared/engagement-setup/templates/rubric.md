# rubric.md - <reference>

Triage criteria for this engagement. The triager applies them literally.
If this file contradicts the `pentest-triage` skill, this file wins.

## Gates

1. SCOPE. The component is inside scope.md.
2. OWN EVIDENCE. The verdict relies on files in evidence/.
3. REPRODUCIBILITY. There are steps that allow repeating it from scratch.
4. DEMONSTRATED IMPACT. It describes what an attacker achieves. Theoretical impact:
   maximum severity Medium.
5. PRIVILEGES. Root, physical access or debug build are reflected and lower severity.
6. BY DESIGN. Configuration expected for the version is not a vulnerability.
7. DUPLICATE. Same cause and component as a previous finding.
8. VERSION. Version and build identified.

## Severity

CVSS 4.0 with full vector and score, business criterion as ceiling.

## Source filter

| Source | Critical | High | Medium | Low |
|---|---|---|---|---|
| mobsf | Yes | Yes | At discretion | No |
| static grep | Yes | Yes | Yes | Yes, if relevant |
| frida / adb | Yes | Yes | Yes | At discretion |

## Verdict format

    {"id":"<id>","verdict":"confirmed|fp|uncertain","severity":"High",
     "cvss_vector":"CVSS:4.0/...","cvss_score":"8.1","cwe":"CWE-79: ...",
     "confidence":"high","duplicate_of":null,"reason":"...",
     "evidence_checked":["..."],"question":null,"by":"triager","ts":"..."}

## Human validator FP examples

(fill with 3 to 5 real cases, without this the criteria drift)

1. ...
2. ...
3. ...
