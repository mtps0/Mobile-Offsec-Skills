# Mobile Offsec Skills

Agent skills for mobile application security audits: Android, iOS and their APIs.
Each skill is a self-contained Markdown playbook (`SKILL.md`) with references,
scripts and templates. They are written for AI agents that support the `SKILL.md`
format and work as human checklists too.

## Using the repo

1. Clone the repository.
2. Copy the skills you need into the skills directory of your agent, or point the
   agent at the `skills/` folder of this repository. Keep the folder of each skill:

   ```
   cp -r skills/shared/* <agent-skills-dir>/
   cp -r skills/android/android-pentest <agent-skills-dir>/
   cp -r skills/ios/ios-pentest <agent-skills-dir>/
   ```

   `engagement-setup`, `mobile-test-catalog` and `pentest-triage` are shared by
   both platforms. Install the Android skill, the iOS skill, or both.
3. Ask the agent to audit an APK, an IPA or an API. The skill loads when its
   trigger description matches the task.
4. Without an agent, `SKILL.md` is read top to bottom as the procedure.
   `references/` holds the deep dives and `scripts/` the helpers that can be run
   directly.

## Workflow

```
engagement-setup
      │
      ▼
mobile-test-catalog (plan coverage)
      │
      ├── android-pentest ──┐
      └── ios-pentest ──────┤
                            ▼
                     pentest-triage
                            │
                            ▼
                  validated findings and evidence
```

## Skills

### Android

| Skill | Purpose |
|---|---|
| [`android-pentest`](skills/android/android-pentest/) | Audit an APK end to end: decode, attack surface, hybrid apps (Capacitor/Cordova), source-to-sink tracing, dynamic testing with TLS interception. |

### iOS

| Skill | Purpose |
|---|---|
| [`ios-pentest`](skills/ios/ios-pentest/) | Audit an IPA end to end: Mach-O, Info.plist, entitlements, URL schemes, keychain, dynamic testing. |

### Shared

| Skill | Purpose |
|---|---|
| [`engagement-setup`](skills/shared/engagement-setup/) | Scaffold a new engagement: folder layout, scope, asset codes, finding ID namespace, templates and a validator. |
| [`mobile-test-catalog`](skills/shared/mobile-test-catalog/) | 105 executable tests (41 Android, 37 iOS, 27 API) mapped to MASVS v2 controls, to plan coverage and fill the performed-tests annex. |
| [`pentest-triage`](skills/shared/pentest-triage/) | Hostile review of findings: nine gates, verdicts, CVSS 4.0, false-positive removal. |

## Repository layout

```
skills/
  android/
    android-pentest/
  ios/
    ios-pentest/
  shared/
    engagement-setup/
    mobile-test-catalog/
    pentest-triage/
```

Inside each skill:

```
SKILL.md          entry point: when to use, procedure, hard rules
references/       deep dives loaded on demand
scripts/          deterministic helpers
templates/        engagement files and schemas
```

## Dependencies

Scripts are Python 3 and use only the standard library. External tools
(apktool, jadx, adb, frida, objection, MobSF, plutil, otool, codesign and others) are
listed in each skill's preflight section, together with how to degrade gracefully
when one of them is missing.

## Scope and disclaimer

These skills are for authorized security testing only: engagements with a signed
scope, CTFs, or your own applications. Examples use placeholders.

No warranty. Use at your own risk. The scripts run on your machine and against your lab:
read them before executing them.

## Project files

- [CHANGELOG.md](CHANGELOG.md): version history.
- [LICENSE](LICENSE): MIT.

## License

MIT. See `LICENSE`.
