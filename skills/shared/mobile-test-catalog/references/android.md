# Android test catalog

## Static analysis

| Test | MASVS | Objective |
|---|---|---|
| Build and flavor verification | `MASVS-RESILIENCE-2` | Inspect `BuildConfig.smali` for `DEBUG`, `BUILD_TYPE`, `FLAVOR` and `BASE_URL` |
| OkHttp interceptor review | `MASVS-NETWORK-1, MASVS-NETWORK-2` | Inspect the network module for logging, pinning and hostname verification |
| Logging sinks review | `MASVS-STORAGE-2` | Inspect logger initialization and sample the debug calls |
| Debug bridge integration | `MASVS-STORAGE-2` | Review `onCreate` and the dependency graph for Stetho or similar |
| Biometrics implementation | `MASVS-AUTH-2` | Review calls to `BiometricPrompt.authenticate` and the crypto manager |
| Secret sweep | `MASVS-CRYPTO-2` | `strings` and grep over smali and resources looking for passwords, keys and tokens |
| Firebase configuration exposure | `MASVS-STORAGE-2` | Review `strings.xml` for `firebase_database_url`, project ID and bucket |
| Manifest hardening | `MASVS-RESILIENCE-2, MASVS-STORAGE-2` | Review `debuggable`, `allowBackup`, `taskAffinity` and `networkSecurityConfig` |
| Exported component enumeration | `MASVS-PLATFORM-1` | List activities, services, receivers and providers with `exported=true` |
| PendingIntent immutability | `MASVS-PLATFORM-1` | Look for constructors without `FLAG_IMMUTABLE` |
| FileProvider configuration | `MASVS-PLATFORM-1` | Review authority and `provider_paths.xml` |
| FLAG_SECURE | `MASVS-PLATFORM-3` | Look for `FLAG_SECURE`, `0x2000` and `setSecure` |
| Root detection implementation | `MASVS-RESILIENCE-1` | Review RootBeer and other detection paths |
| SDK age | `MASVS-CODE-1` | Inspect `META-INF/*.version` and native library strings |
| External storage permissions | `MASVS-PRIVACY-1` | Review `WRITE_EXTERNAL_STORAGE` and `READ_EXTERNAL_STORAGE` with `maxSdkVersion` |
| BroadcastReceiver registration | `MASVS-PLATFORM-1` | Review symmetry between register and unregister in dynamic receivers |
| WebView configuration | `MASVS-PLATFORM-2` | Look for `setJavaScriptEnabled`, `setAllowFileAccess*` and `onReceivedSslError` |
| Insecure crypto detection | `MASVS-CRYPTO-1` | Look for ECB, DES, RC4, MD5, fixed IV or key and low PBKDF iterations |
| Clipboard use | `MASVS-STORAGE-2` | Look for `ClipboardManager` and `setPrimaryClip` with sensitive data |
| Insecure deserialization | `MASVS-CODE-4` | Look for `ObjectInputStream` and reading objects from untrusted input |
| Network security config review | `MASVS-NETWORK-1` | Read `network_security_config.xml` for cleartext, user trust anchors, pin sets and debug overrides |
| App Links verification | `MASVS-PLATFORM-1` | Check `autoVerify`, `assetlinks.json` fingerprints and path patterns on deep links |
| Native libraries review | `MASVS-CODE-3` | Inspect `lib/<abi>` for packers, JNI exports and crypto symbols |
| RASP and packer inventory | `MASVS-RESILIENCE-1` | Look for root detection, anti-debug, emulator checks, Frida checks, RASP SDKs and packers |
| Excessive permissions review | `MASVS-PRIVACY-1` | Map dangerous and special permissions to a legitimate feature and confirm runtime use when granted |

## Dynamic analysis

| Test | MASVS | Objective |
|---|---|---|
| Logcat during authenticated flow | `MASVS-STORAGE-2` | Capture logcat while logging in and while walking authenticated read flows (profile, lists, details) |
| Biometric bypass with Frida | `MASVS-AUTH-2` | Hook the success callback of biometric authentication |
| TLS interception | `MASVS-NETWORK-1, MASVS-NETWORK-2` | Install the proxy CA in the emulator and route traffic with the patched APK |
| Root detection bypass | `MASVS-RESILIENCE-1` | Hook the detection method so it returns false |
| Deep link exploitation | `MASVS-PLATFORM-1` | `adb shell am start` on `myapp://section/<id>` |
| Emulator detection check | `MASVS-RESILIENCE-1` | Confirm whether the app starts in an emulator without warning |
| Frida attach test | `MASVS-RESILIENCE-4` | Start frida-server and attach to the running process |
| Debugger test | `MASVS-RESILIENCE-3, MASVS-RESILIENCE-4` | `adb forward` and `jdb -attach` |

## Private storage

| Test | MASVS | Objective |
|---|---|---|
| `shared_prefs` inspection | `MASVS-STORAGE-1` | Extract each XML and look for tokens, email, identifiers and credentials |
| SQLite database dump | `MASVS-STORAGE-1` | Schema and sample rows of each database |
| Crashlytics breadcrumbs inspection | `MASVS-STORAGE-2` | Extract the user session files |
| External storage leak enumeration | `MASVS-STORAGE-2` | Recursively list `/sdcard/Android/data/com.example.app/` |
| Extraction via adb backup | `MASVS-STORAGE-2` | `adb backup -noapk com.example.app`, it only exists up to Android 11, and on 12+ the same attribute still opens the cloud backup. The `.ab` is read with `scripts/read_ab.py` and `references/android-backup.md` from the `android-pentest` skill |
| Decryption of encrypted preferences with Frida | `MASVS-STORAGE-1, MASVS-CRYPTO-2` | Instantiate the encrypted preferences manager in the process |
| Heap extraction | `MASVS-STORAGE-2` | `am dumpheap` and search for tokens and personal identifiers |
| Keystore enumeration | `MASVS-CRYPTO-2` | Review the app's own aliases and the key generation parameters |
