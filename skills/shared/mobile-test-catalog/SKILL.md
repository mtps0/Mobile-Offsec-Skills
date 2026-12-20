---
name: mobile-test-catalog
description: "Use when planning or closing mobile pentest coverage."
version: 1.0.0
author: mtps0
license: MIT
platforms: [linux, macos]
metadata:
  tags: [pentest, coverage, checklist, api, android, ios, masvs, reporting]
  category: security
---

# Mobile Test Catalog

Executable test catalog for mobile engagements. It serves two moments: at the start, to
plan coverage, and at closing, to fill in the annex of performed tests in the report.

Central rule: no test is left without a result. A gap in the matrix is an unaudited
area, and that must be declared, not hidden.

## When to Use

- An engagement starts and you have to decide what is tested.
- You have to demonstrate coverage at closing, with a name and objective per test.
- You have to fill in the performed tests table of the report template.
- You doubt whether some axis is missing coverage in a mobile app.

## Structure

| Reference | Content |
|---|---|
| `references/api.md` | 27 tests on the API axis |
| `references/android.md` | 41 tests on the Android app |
| `references/ios.md` | 37 tests on the iOS app |

Every test carries its MASVS v2 control identifier in the second column. The column maps the
test to the control it exercises, not a compliance verdict. The controls are the OWASP MASVS
v2 set: STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE and PRIVACY. When a
finding is written, the primary control goes to the `masvs` field of the finding.
| `scripts/replay_probe.py` | Replays a request from a Logger++ export with the real client headers |

To replay captured requests use `scripts/replay_probe.py` instead of writing a
`curl` by hand: it copies the capture headers, enforces a delay, requires `--send`
for non-GET methods and logs every attempt to a JSONL for evidence.

Only the reference for the relevant axis is loaded. An Android engagement with API loads
two, an iOS one with API loads another two.

## Result vocabulary

| Mark | Meaning |
|---|---|
| `OK` | test executed, no finding |
| `<ID>` | finding with its engagement id |
| `N/A` | not applicable, with reason |
| `BLOQ` | could not be executed, with reason |

`BLOQ` is not `N/A`. N/A means it does not apply. BLOQ means it applies and could not be
run, and that goes in the coverage statement as a gap.

## How it is used in the workflow

1. When the engagement opens, one file per asset is created at `tests/<CODE>.md`,
   seeded with the applicable tests and with the result column empty.
   One file per asset, never a shared one for the whole engagement.
2. During the audit it is executed and marked. Each finding carries the engagement id,
   not an id of the catalog itself.
3. At closing, the full matrix goes into the report as the annex of performed tests.
   The template has a four-column table: Module, Test name, Objective, Outcome.
4. The BLOQ rows are repeated in the coverage statement.

## Hard rules

- One test, one row. They are not grouped to make the matrix look complete.
- The objective is written before executing, not after knowing the result.
- No test is removed from the matrix if it does not apply. It is marked N/A with a reason.
- Write tests are done against your own tenant. To see whether a tenant field is accepted, use an id that does not exist, never that of another real tenant: the moved record cannot be returned or deleted.
- Client identifiers do not enter this skill. Everything is masked.

## Default masking

When reusing a matrix from a previous client, it is replaced before saving:

| Real | Placeholder |
|---|---|
| package or bundle | `com.example.app` |
| backend host | `api.example.com` |
| API paths | `/auth/token`, `/users/authenticate`, `/records/<id>/pdf` |
| deep link | `myapp://section/<id>` |
| keystore alias | `<alias>`, `<keystore>` |
| corporate system | `<system>` |
| device | `<device>`, `emulator` |
| build | `<build>` |

If a piece of text makes it possible to reconstruct the client, it does not go in.
