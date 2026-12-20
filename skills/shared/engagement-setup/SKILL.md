---
name: engagement-setup
description: "Use when starting a new pentest engagement folder."
version: 1.0.0
author: mtps0
license: MIT
platforms: [linux]
metadata:
  tags: [pentest, engagement, scaffolding, ids, scope, project]
  category: security
---

# Engagement Setup

Creates a new engagement folder the same way every time. One skill, one script and one
validator. If the validator does not pass, the engagement is not ready.

## When to Use

- A new client arrives or a new assignment from an existing client.
- The folder structure, ids and scope need to be opened.
- You need to decide how many apps and APIs the engagement has.

## Data to request before creating anything

Do not invent any of it. **The project reference is provided by the user, never
generated from a date or a pattern.** It is the first question.

Without all the data, nothing is created. No folder is opened, no ids are issued, the
project is not registered. Ask for what is missing and wait.

`TODO` is only written if the user explicitly authorizes it. By default, if
a piece of data is missing, the process stops.

1. Client and internal engagement reference.
2. Testing window, with start and end dates.
3. Document classification (CONFIDENTIAL or equivalent).
4. Apps: for each one, code, name, platform, package or bundle, version.
5. APIs: for each one, code, base URL and which apps consume it.
6. Authorization: who signs and with what document.
7. Out of scope, explicit.
8. Where the lab credentials are (never in the repo).
9. Report language. The report is written in English. It goes in `report_language`
   inside engagement.json as `en`.

When the assignment brings several apps and several binaries, for example two apps and three
binaries because one has an APK and an IPA, ask whether the split is by app or by
binary. The engagement is the app with its APIs, and the report is one per engagement, so
splitting by binary multiplies reports and duplicates findings. The figure the user mentions
is not translated into a number of folders without confirming it.

The distinction that must be clear before opening anything: the same product on two
platforms is not the same as another app. The APK and IPA of the same product are ONE asset with two
deliverables and share an id space inside the same engagement. A different app,
even if it is from the same client and the same backend, is ANOTHER asset: a separate engagement and its own
registry. If the user says "it is another app, do not mix them", this is what they mean.

## If the user orders auditing before having the complete data

It happens often: the binary arrives before the authorization and the human asks to
start. The audit is executed, the case is not opened. The analysis and its artifacts
go to a sibling directory with the `_work` suffix (`<case path>_work/`), never inside the
folder that will become the case, with one subdirectory per asset and `decoded/`, `jadx_out/`
and `notes/` inside. Each response lists the fields that are still pending. When the
data arrives, the artifacts are moved to `target/` and `evidence/`, the
`tests/<CODE>.md` files are seeded and the validator is run.

If the user has already left the binary inside the case folder, it is decoded from there and
left where it is. Moving it before opening the case breaks the paths the user has in
mind and adds nothing, the binary moves to `target/` when the case is opened.

Candidates are written to `notes/candidates.md`, with a visible provisional identifier
and no severity. The engagement id and the score depend on triage and the id scheme,
which does not exist yet. A candidate without a complete trace is marked as such on the
same line, not after three paragraphs.

Opening the case with `TODO` fields requires explicit authorization from the user. It is not
done on one's own initiative or to be able to say that the work is underway.

## If the user orders opening the case with incomplete data

Different from the previous case: the human asks to create the structure now, without waiting for the briefing. It
is opened with what is verified and the validator has the final word. Mechanics:

- Only assets whose binary is in `target/` are declared in `apps`. The validator requires
  `package` or `bundle` and `version`, so an asset announced but without a binary cannot
  enter there without inventing data.
- Announced assets still without a binary go in a `pending_assets` key, which the
  validator ignores, with the proposed code, the platform if known and the status. They do
  not generate ids and do not appear in `tests/`.
- `client` is mandatory and does not accept `TODO`. If the user has not said it, it is deduced from the
  API host or from the package name, it is marked `"client_confirmed": false` and it is warned
  in the response. A value marked as unconfirmed is preferable to an empty field that
  breaks validation.
- Window, authorization and out of scope remain in `TODO` only with explicit authorization.
- The rest of the flow is identical: ids, seeded tests, registered project and validator.

There is already an order to create, so opening is not blocked with a questionnaire: the
value marked as unconfirmed is applied, `TODO` is written where there is no data and it is warned in
the same response. Asking and waiting leaves the work stopped without gaining precision.

The opening response lists the fields that are still pending. A case opened this way is
said to be partially open, not "ready".

## When a pending asset arrives

The default is that it enters the existing case, as one more app: it is added to `apps` with its
code and its prefix, its `tests/<CODE>.md` is seeded and the findings of the common API are
marked as affecting it in `affected`. There is still a single report, and the new
platform inherits the shared part without repeating context. Opening a separate folder splits the
report in two and duplicates the header work, so it is only done when the user
asks for it with those words.

If a sister is opened by mistake and then the user says it goes inside, the recently created folder
is deleted and the registration is redone as an app of the original case: remove `IPA1` from `apps`, create
`tests/IPA1.md`, extend the API `apps` and validate again. No trace of the intermediate
folder remains.

## When an asset is separated as a sibling engagement

An announced asset without a binary ends up arriving months later, or the user decides to separate it
because it has its own cycle. Then it is not put inside the original case: a sibling folder
is opened with a platform suffix (`<case>-ios`, `<case>-app-android`) and the same
skeleton. The original case is not touched and remains valid.

What is inherited and what is not:

- The platform does not decide scope: "it will only be android" speaks about the app, not that the API
  is left out, because the backend is the same and it is inherited unless the user says with those words
  that the API is out. Trimming the scope on one's own initiative forces undoing it later:
  removing the API from `apis` drags its `tests/SVC1.md`, its entry in the schema enum and its
  row in `scope.md`, and restoring it costs the same as not having touched it.
- Findings are not copied. The sibling is born with its registry empty even if the backend is the
  same: the app is another asset and its report stands on its own tests. Copying lines
  from the parent reads as the same record in two reports and the manager rejects it. If, on
  reproducing, the same defect appears, it is written here with its own id, evidence and verdict.
- If the user wants the relationship visible, a `REFERENCE-<case>.md` is left that cites the parent's id and
  title without scoring anything. That file does not enter `findings.jsonl` nor count in
  totals. If they say not to mix them, not even that is written.
- The registry starts at the number set by the user, normally the one after the parent's last
  (`MO-001` to `MO-005` in the parent, here it starts at `MO-006`), and that start is left
  written in `ids.start` of `engagement.json` so that the next session does not start
  at 001 again. A number that means two things in two reports breaks traceability.
- If lines were already copied by mistake, they are removed from the registry and archived in
  `.work/backup-<date>/` with the reason in `discarded.md`. The registry is not emptied without a trace.
- `findings.schema.json`, `rubric.md`, `AGENTS.md`, `scope.md`, the probe scripts and the
  list of lab accounts are copied. The field contract and the client headers are already
  resolved and rewriting them costs a session.
- Before treating two apps as variants of the same bundle, the name of the other is searched in the
  parent's bundle (`grep -ril "<brand>" assets/public/*.js`). Zero matches confirms that it
  is another binary and that its own must be awaited. Analyzing the parent's and calling it a variant
  produces an entire report on the wrong asset.
- The decoded tree and the binary are not copied. A `decoded/` is around hundreds of megabytes and
  duplicating it adds nothing: the path of the original case is cited in the new `README`,
  next to the binary hash.
- The sibling's `README` says in three lines what exists, what is missing and where the previous artifacts
  are. It is the first thing read when coming back.

The validator does not forgive the empty skeleton: it requires `package` or `bundle` plus `version`,
`engagement-info.md` and `tests/<CODE>.md`. Without a binary that only passes with explicit `TODO` and
authorization, and the status is declared partially open. Seeding the new asset's matrix with
the tests for its platform is part of opening it, not an extra: without a matrix the validator fails.

## Rebuilding a case from scratch

It happens when the folder exists but the user says it must be started without data, because the
binary has not arrived yet or because what was there was a skeleton borrowed from another case.

- It is rebuilt in place, from the templates of this skill, and the response says the exact
  path and what has been replaced. A case without findings has no history to preserve, but the
  message names the folder: the user has several siblings open and confuses which one was touched.
- The matrices are seeded and the registries remain empty. Hypotheses, notes or lines
  from other cases are not copied so that the case "does not look empty": what has not been tested on this
  asset does not enter the registry nor `HYPOTHESES.md`.
- Package and version in `TODO`, `ids.start` where the user set it, and the status is declared
  partially open. The validator requires `package` and `version` present, and `TODO` satisfies them.
- The backup of the previous skeleton goes to `.work/backup-<date>/` only if it had something to cite, if
  it was empty, it is said and no noise is saved.

If the user asks about a folder they do not see, it is checked before answering: listing of the
parent directory, trash and the state at the start of the session. Claiming "I have not deleted it" without
that check is not valid, and claiming that it existed when there is no trace is not either.

## Requesting material from the client mid-engagement

An engagement stops because something only the client has is missing: a tenant with a feature
enabled, a second phone, a portal user, published content. The request is
written short, in English, and with a single thing to ask for.

- One request per email. A list of five points goes unanswered entirely, because
  each point depends on a different person. Ask for what unblocks the most expensive finding
  and leave the rest for the next round.
- Give the no a way out. Closing with "if there are none, say so" turns silence into an answer:
  without that phrase, the client who does not have the resource does not reply and the wait stretches for days.
- Do not include findings, severities or technical detail. The email asks for test
  configuration: it may be forwarded and does not carry the report inside.
- Name the resource by name and by identifier (`tenant 116 (Example Tenant)`), not
  just by the number: the client recognizes the name before the row in their database.
- Do not touch the lab tenant being used. If the change is needed, ask for a new one: enabling a feature
  on the test account mid-engagement leaves the auditor out and
  stops the work.
- If they do not reply, continue with what does not depend on that and note the gap in the
  coverage statement. The engagement does not sit waiting.

## PoCs and screenshots: who makes them and how they are named

The PoC is captured with the client at hand, not written from memory. When the operator
says they make the screenshots, the work is walked through one by one, in registry order,
and each pass closes a finding.

- Each finding carries `pocs/<ID>.md`: prerequisites, the exact request with the app
  headers, the expected response with values already redacted, what it proves and what is missing
  to execute it. It is written from the saved evidence, a new request is not launched
  just to fill in the sheet.
- If a finding is withdrawn or renumbered between screenshots, the order is recalculated by CVSS and
  it is said which is next and which ids have moved. Continuing with the old list makes
  the operator photograph the wrong finding and the figure numbering comes out crossed.
- The operator's screenshots enter `inbox/<ID>/` with `NN-app-<step>.png` and
  `NN-burp-<request>.png`. The numeric prefix orders the sequence and the name says what is
  seen, so as not to guess later what each image was.
- The proxy export is worth more than the screenshot and it is convenient to ask for both: from the export
  the literal request is cited, from the screenshot the screen state is seen.
- Before asking for a screenshot, what it must prove and what request closes it are written. A
  screenshot asked for "of the flow" comes back useless and has to be repeated.
- When the screenshot arrives, the sheet is written immediately, with phone, token, code and id
  covered, and the finding is updated if the screenshot changes the severity or the status.
- Screenshots of what is already proven in a previous one are not requested: it is reused and cited.
- When the operator reserves an identifier for their screenshot ("the 127 is mine, do not touch it"),
  it is not touched: not even a check request. A prior probe creates rows in the tenant that will
  be photographed and dirties their test.
- The screenshot that proves access without authentication cannot carry `Authorization`. If the
  header travels, the 200 may come from the token and the finding falls in review. And vice versa:
  if what is proven is that the token works, the header must be visible.
- Each image is opened and checked against its name before archiving it. A file called
  `01-...-no-auth` that actually shows a request with a token is a report defect
  waiting for someone to cite it as a figure. Proxy screenshots carry token, phone and
  code visible: the image is saved as is in `inbox/`, and the figure that goes into the document
  is masked before mounting it.
- The screenshot that closes a finding is saved with the name of what it proves, not with the
  name of the moment. When moving to `evidence/<ID>/` the name is the one the report uses to
  cite it, so it is fixed there and not left for the end.

## Lab accounts: creation, deletion and control

Every time a lab account is created or deleted, the response to the manager includes the
table of those still alive: email, password and id. They ask for it to keep control, and without
that table the next session does not know which account can be used to enter the app.

- The table is printed in chat with the three columns. The case file
  (`tests/lab-accounts.txt`) carries email, id, origin, date and a note of where the
  password is. The password is not written in the file: the rule of no credentials in
  case files is not broken for convenience.
- Each creation and each deletion is noted with its id and, for deletion, with how it was deleted (API DELETE or
  impossible). Accounts created and deleted in the same round are said to be deleted in that
  same response.
- If deletion cannot be done from the case token (403 on the DELETE), the residue is noted with email and id
  and it is said that there is no way to delete it from the API, so the
  client can clean it up.

## Identifiers: one space per engagement, with an environment flag

The findings of an engagement share ONE id space, with the same prefix and the same
number of digits for the whole app and for the API. The prefix is chosen by the user and is not
inherited from another case. Example: `MO-001`, `MO-002`, and so on to the last.

Each finding also carries `env`, which says where the defect lives:

| `env` | When |
|---|---|
| `api` | backend shared by Android and iOS. The finding is written once |
| `android` | defect of the Android binary or bundle |
| `ios` | defect of the IPA |

The pair `id` plus `env` is what is read in the tables and what avoids explaining that SVC1-001
appears in the app and in the API at the same time. `app` still stores the asset code to
trace the evidence, but the one that rules in the table is `env`.

The per-asset prefixes (`APK1-001`, `SVC1-001`, `IPA1-001`) are only used if the user asks for them
with those words. When starting with them and later the user asks for a single space,
renumbering is a full-case operation: see the scheme change section.

When opening the engagement, the prefix and number of digits are proposed and the choice is awaited:

    a) MO-001    short engagement prefix and three-digit sequential
    b) MO-0001   the same prefix with four digits
    c) OTHER-001 client mnemonic prefix

- The id is `prefix` plus the sequential padded to `digits` digits, in a single key
  `ids: {"prefix": "MO-", "digits": 3, "shared": true}` of `engagement.json`.
- Prefixes live ONLY in engagement.json. No other file redefines them.
- Ids are not repeated inside the case and are not reused between engagements.
- The validator, in shared mode, applies a single pattern, requires `env` in
  `android`, `ios` or `api` and rejects duplicate ids. The `app` of an API finding is still
  the API code, not the code of the app that consumes it.
- The validator accepts codes with `^[A-Z]{2,3}[0-9]+$`. A client alias with hyphens or
  words, such as `APP-APK`, cannot go in `code`. It is translated to a valid code (`APK1`,
  `IPA1`) and the alias is kept as a reference for the report.

### Changing the id scheme mid-case

It happens when the case started with per-asset prefixes and the user asks for a single space. It is
an operation for the whole case, not a folder rename. Order:

0. If the sibling case carries ids from an old scheme and also inherits findings that the parent
   already withdrew, they are not renumbered line by line: the entire registry is archived in
   `.work/backup-<date>/`, the old ids are written with their reason in `discarded.md` and the
   registry is rebuilt from the parent. Renumbering what no longer exists in the parent leaves the
   report citing withdrawn defects.
1. Write the old-to-new mapping and show it before touching anything. If the order is by
   severity, say so, because the user may expect chronological order.
2. Copy `findings.jsonl` to `.work/` as a dated backup.
3. Rename `pocs/<ID>.md`, `evidence/<ID>/` and `inbox/<ID>/` of the live findings.
4. Rewrite `id` in `findings.jsonl` and `verdicts.jsonl`, and the `evidence` paths inside
   each record, which point to the renamed folder.
5. Replace the old id in prose and tables with word boundaries, never with a plain
   replacement: `SVC1-01` is a prefix of `SVC1-011`, `SVC1-013` and `SVC1-014`, and a replacement without
   a word boundary turns them into garbage. Expression: `(?<![\w-])ID(?!\w-)`.
6. Regenerate the derived tables from `findings.jsonl`. A table edited by hand is left with
   the old order and count.
7. Update BOTH validation gates and run them again. The validator is not enough: the
   `id` pattern also lives in `findings.schema.json`, and `env` must be in its
   `properties` and in `required`. If not, the case validator says OK and `triage.sh` rejects every
   line with "does not match" and "Additional properties are not allowed ('env')", which is a
   failure that appears after the work is considered done. `duplicate_of` also keeps the
   pattern of ids of the case the schema was copied from: it is rewritten to the new space or the
   first duplicate with a new id is rejected months later.
8. Leave the mapping written (`.work/` or `discarded.md`) so the report can be cross-checked with the
   session history.

The evidence of withdrawn findings keeps the old name: it is archive and
`discarded.md` cites it that way. It is said in the response, because the user sees a folder with
`SVC1-004` and thinks the renaming was left half done.

### Withdrawing a finding mid-case

The manager says a finding does not go: expected configuration, false positive, noise. The
line is removed from the registry and, if the case is young, the rest are renumbered so as not to leave a
visible gap in the report table. In an already delivered case it is not renumbered: the gap is left
and explained in `discarded.md`, because moving ids breaks the document citations.

1. Copy `findings.jsonl` and `verdicts.jsonl` to `.work/backup-<date>/`.
2. Write in `discarded.md` the withdrawn id, its title and the reason, with the mapping table of
   those that move (old id, new id, what it was).
3. Renumber the ids in `findings.jsonl` and `verdicts.jsonl` and the `evidence` paths inside
   each record. When moving the `evidence/<ID>/` folders, go through a temporary directory
   first: moving one folder on top of another in the same step overwrites evidence. The `pocs/<ID>.md`
   are renamed the same way and in the same step, also through a temporary: a second loop that forgets
   them leaves `tmp-MO-0xx.md` and the sheet is lost for the report.

   Renumbering traps, all of the same family:

   - Replacing ids over prose cannot be sequential when an old id is a prefix of
     another: applying `MO-010 -> MO-009` and then `MO-011 -> MO-010` leaves 011 converted into 009.
     Go through unique markers in two passes, or traverse in descending order so that
     no new value is the key of a later substitution.
   - `discarded.md` and `.work/` remain outside the replacement: their tables of previous mappings are
     history and rewriting them tells the story backwards.
   - After renumbering, sweep the prose, not just the registry: rows of `HYPOTHESES.md` that say
     "it is MO-0xx", `tests/<CODE>.md` that cite the withdrawn finding (they become "no finding", the dead id
     is not left), `STATUS.md` and `README.md`.
4. Archive the evidence of the withdrawn finding in `.work/backup-<date>/`, without deleting it.
5. Review the phrases that depended on the withdrawn finding. An `allowBackup` whose text supported
   the severity on the withdrawn `debuggable` is left without an argument and must be rewritten.
6. Run validator and `triage.sh` and reread the `STATUS.md` table and the `README.md` count,
   which usually keep the old number.
7. Tell the manager the new order that comes from CVSS. The cut changes which is the first
   finding and with it the screenshot round: screenshots already archived stay in their
   finding's folder and the figures are reassigned when mounting the document.

### Changing a scope decision mid-case

Moving the API in or out, adding or removing an asset, opening a sibling where an app of the
parent was going. Such a change is not finished in `engagement.json`: it leaves old phrases scattered around the
case that the next session reads as current.

1. Touch the source: `apps`, `apis` or `pending_assets` in `engagement.json`, and `ids.start` if
   the numbering start changes.
2. Seed or remove the `tests/<CODE>.md` of the asset that enters or leaves. Declaring an app or an
   API forces having its matrix or the validator fails.
3. Adjust the `app` enum in `findings.schema.json` to the declared codes.
4. Sweep the case for the old word and the new word, excluding `.work/`:

       grep -rniE "<old term>|<new term>" --include=*.md --include=*.json . | grep -v '^./.work'

   Each hit is a document that states the previous decision: `scope.md`, `AGENTS.md`,
   `STATUS.md`, `README.md`, `HANDOVER.md`, `engagement-info.md`. All of them are corrected, not the one that
   is remembered. An `AGENTS.md` that still sends to a deleted file is obeyed in the
   next session.
5. Run both gates and reread the touched files: a patch applied twice leaves the
   duplicated line and no validator catches it.

## Web and passive reconnaissance engagement

The skeleton is the same with `platform: web` in each entry of `apps`. The validator admits
`web` from now on: it requires `host` or `base` instead of `package`, `bundle` and `version`, and
accepts `env: web` in findings. A typical web case groups several scopes as distinct assets
(`WEB1`, `WEB2`, `WEB3`), one per line of the client's `scope.txt`, and the
discovered surface that is not in scope is listed in `surface_out_of_scope` without
turning it into an asset.

When the assignment is passive reconnaissance only, the deliverable is not a findings section but a
report by topics. The full report structure is followed and the
findings block is replaced by thematic sections: entity
and physical addresses, DNS and email, subdomain inventory, addressing and
infrastructure, in-scope applications, organization and management, financing,
third parties, adjacent domains, surface sources and observations to review in the active
phase. Partial case data goes to `report/report.json` with one key per topic and
the text to `report/out/`. Evidence is grouped by topic (`evidence/RECON-01-dns/`,
`RECON-02-certificados/` and so on) instead of by finding id, and does not block the empty registry
of `findings.jsonl`.

In a passive engagement the rule is taken literally: passive means zero packets to the
client infrastructure, including a single GET to the home page, a TLS handshake and a DNS
query against the zone. Reading `robots.txt`, the sitemap or a legal page with curl or with
an extractor is already direct traffic and the operator calls it active. That traffic is
only authorized with written permission, and it is recorded before it is emitted. What is
truly passive is certificate transparency (certspotter if crt.sh fails), third-party
resolution caches (hackertarget), Shodan InternetDB, whois, company registries and search
engines. If a requirement such as MX, SPF, DMARC, CAA or the web stack needs it, it is
noted as pending for the active phase and it is not requested.

Traps seen in the field: a subdomain that resolves to RFC1918 in a public Route 53 zone is
addressing leakage and not an error of the local resolver. Historical names
from Shodan InternetDB over AWS IPs often belong to previous leases of
other clients and are not attributed to the company. If crt.sh returns 502, certspotter
gives the same certificate transparency by API.

## Files created, always the same

    engagement.json        data: apps, APIs, codes, window, hashes
    engagement-info.md     narrative: briefing, business, contacts, decisions
    scope.md               scope and authorization
    AGENTS.md              case rules for sessions
    rubric.md              client triage criteria
    README.md              structure and work cycle
    findings.jsonl         empty, append-only
    verdicts.jsonl         empty, append-only
    findings.schema.json   shape contract
    target/                binaries and their hash
    evidence/              immutable evidence
    pocs/                  one PoC sheet per finding, ready to paste
    inbox/                 raw client material and proxy exports
    tests/                 one file of executed tests per asset
    HYPOTHESES.md           open static clues, with source, how they are closed and status
    report/out/            generated documents
    scripts/               triage.sh, seed_tests.py and validate_engagement.py
    .gitignore

## Division between the two header files

`engagement.json` is the truth for the machine. Codes, packages, versions,
API base and hashes. If there is doubt, this file rules.

`engagement-info.md` is for the person. It explains what the company is about, why
it is audited, who signs, what was decided and when. It does not repeat codes or packages,
it references them.

Duplicating the data in both is the error to avoid. One piece of data, one place.

## Steps

1. Ask for the briefing from the previous section and confirm apps and APIs. What the binary
   can answer, package, version, versionCode, minSdk, permissions and hash, is read with
   `aapt2 dump badging` and `sha256sum` and is not asked.
2. Propose id formats and wait for the choice. Without a choice, do not continue.
3. Create the folder at the path agreed with the client or with the responsible human.
4. Write `engagement.json` from `templates/engagement.json`, with the shared `ids` block
   and the codes of each app and each API.
5. Write `engagement-info.md` from `templates/engagement-info.md`.
6. Create `tests/<CODE>.md` for each asset, seeded with the applicable tests from
   `mobile-test-catalog`. One file per asset, never a common one. It is not typed by hand:

       python3 scripts/seed_tests.py APK1 android <path>   # or ios, or api

   The script transforms the reference tables into a matrix with a Result column and
   refuses to overwrite an existing matrix, because a second pass would delete the results
   already noted. Declaring an API in `engagement.json` forces seeding its
   `tests/SVC1.md`: the validator requires one file per code, including APIs.
7. Write `scope.md`, `AGENTS.md`, `rubric.md` and `README.md` adapted to the case, with
   `rubric.md` starting from `templates/rubric.md`.
8. Copy `findings.schema.json` from `templates/findings.schema.json` and `scripts/triage.sh`
   from `scripts/triage.sh`, both in this skill. If there is already a previous engagement on
   the machine, they are copied from there to preserve the field contract already in use.
9. Create empty folders, `.gitkeep` and `.gitignore`.
10. Register the project in the agent workspace if the harness provides project
    registration. Without it the folder works the same.

11. Validate with `scripts/validate_engagement.py <path>`. Do not continue until
    it says OK.
12. Warn about the toolchain status. Without apktool and jadx there is no static analysis.
13. If the engagement declares an API, read the API reference (`references/api.md`) of the `mobile-test-catalog` skill before the
    first manual request. It brings the tests for the API axis and `scripts/replay_probe.py`, which
    resends with the real client headers and logs each attempt. A custom script for
    the same costs half a session and ends up repeating errors that are already written there.

## Hard rules

- One report per engagement, not per app.
- Findings are grouped by app, and each API has its own section.
- The backend does not generate ids until the API is declared in engagement.json.
- An API finding carries in `app` the API code, not the code of the app that consumes it.
  In shared mode the `id` does not encode the asset: the validator checks the single pattern, the
  `env` and that the `app` exists. Consistency between `env: api` and an API `app` is reviewed by
  hand, the validator does not deduce it.
- The `app` enum in `findings.schema.json` must list all declared codes,
  apps and APIs. Declaring a new API forces extending it or `triage.sh` rejects its findings.
- No credentials in case files.
- A duplicate finding is marked with `duplicate_of` and keeps `status: new` and severity
  `TBD`. The operator registry only admits `new` or `confirmed`, and merging two findings is
  a triage verdict, which is written in `verdicts.jsonl` with its reason. Deleting the line from
  the registry to "clean up" destroys the case history. Nor is it deleted on the agent's initiative:
  withdrawing a line, even if the reason is good and the finding is weak, is proposed
  with the technical reason and the manager's yes is awaited.
- The exception is the consolidation requested by the manager to reduce the count: the
  duplicate is absorbed, its evidence and its wording pass to the surviving finding, the title is extended
  and `affected` of the original and only then its line is deleted. Absorbing first and
  deleting later preserves the history, deleting without absorbing destroys it. The rule of not inheriting
  severity remains in force as long as the duplicate exists as a line.
- Severity is not inherited from the original in the registry: the duplicate stays at `TBD` and the
  count table excludes it by `duplicate_of`. Copying the original's severity makes it look like
  an independent Critical in any view that does not filter the field.
- `findings.schema.json` closes the record shape (`additionalProperties: false`). A
  field that does not exist in the schema, even if useful such as `remediation`, `tests` or
  `attack_path`, throws the whole validator and forces rewriting the line. The schema is read
  before writing a new finding, and `origin` is mandatory in all of them. If the field is truly needed,
  it is added first to the schema and then to the records.
- Client identifiers do not leave the case directory: they are not passed to web searches
  or external services, and in chat token, phone and key are redacted leaving
  only the field name visible.
- If the validator fails, it is fixed before starting to audit.
- Closing a case requires passing both gates, validator and `triage.sh`. The schema enum
  admits `accepted` because it is the state with which it is archived when generating the report, but the
  operator registry only carries `new` or `confirmed` and triage rejects `accepted`. A case
  closed with the five records in `accepted` passes the validator and fails triage: `./scripts/triage.sh .` is checked
  before saying the case is closed.
