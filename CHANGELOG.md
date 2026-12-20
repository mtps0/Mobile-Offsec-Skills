# Changelog

All notable changes to this project are documented in this file.

The format is based on Keep a Changelog and this project follows Semantic Versioning.

## [1.0.0] - 2026-12-17

### Added

- Five skills for mobile application security audits, organized by platform under
  `skills/android/`, `skills/ios/` and `skills/shared/`.
- Android workflow: `android-pentest` with 15 references and 3 scripts covering APK
  container, manifest and components, storage and Keystore, TLS interception, dynamic
  lab, repack and signing, RASP and integrity, IPC and WebView, frameworks, hybrid apps,
  backup, MobSF and capture parsing.
- iOS workflow: `ios-pentest` with 11 references and 4 scripts covering Mach-O analysis,
  Info.plist and entitlements, keychain and storage, TLS interception, jailbreak and
  Frida lab, physical device from Linux, IPA repack and signing, RASP and integrity, IPC
  and WebView, frameworks and hybrid apps.
- Shared workflow skills: `engagement-setup` with templates, validator and engagement
  scripts, `mobile-test-catalog` with 105 executable tests mapped to OWASP MASVS v2
  controls, and `pentest-triage` with the nine gates and verdict format.
- Finding schema with the `masvs` field and MASVS control identifiers in the test catalog.
- Project files: README, LICENSE (MIT) and this changelog.
