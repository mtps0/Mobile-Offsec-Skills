# iOS test catalog

## Static analysis

| Test | MASVS | Objective |
|---|---|---|
| FairPlay check | `MASVS-RESILIENCE-3` | `otool -arch all -l` on `LC_ENCRYPTION_INFO_64` to read `cryptid` |
| ATS review | `MASVS-NETWORK-1` | `plutil` on `Info.plist` for `NSAppTransportSecurity` and `NSExceptionDomains` |
| TLS pinning implementation | `MASVS-NETWORK-2` | Look for `didReceiveChallenge`, `SecTrustEvaluate` and TrustKit |
| Keychain accessibility | `MASVS-STORAGE-1, MASVS-CRYPTO-2` | Look for `SecItemAdd`, `kSecAttrAccessible*` and biometric access controls |
| URL schemes and universal links | `MASVS-PLATFORM-1` | Review `CFBundleURLTypes`, `LSApplicationQueriesSchemes` and the associated domains entitlement |
| WebView security | `MASVS-PLATFORM-2` | Look for `WKWebView`, `UIWebView` and `allowUniversalAccessFromFileURLs` |
| Jailbreak detection | `MASVS-RESILIENCE-1` | Look for Cydia paths, `/private/var/lib/apt/`, `cydia://` and `fork()` abuse |
| Anti-debugging | `MASVS-RESILIENCE-3, MASVS-RESILIENCE-4` | Look for `ptrace` with `PT_DENY_ATTACH`, `sysctl` with `P_TRACED` and loaded image scans |
| SDK age | `MASVS-CODE-1` | `otool -L` on linked frameworks and version keys in embedded plists |
| Secret sweep | `MASVS-CRYPTO-2` | `strings` on Mach-O and plists |
| Configuration leak | `MASVS-STORAGE-2` | Review the bundle for `Config.plist` and `xcconfig` fragments |
| Background snapshot protection | `MASVS-PLATFORM-3` | Look for blurring or suppression of the snapshot in `applicationWillResignActive` |
| Firebase Analytics default collection | `MASVS-PRIVACY-3` | Review `GoogleService-Info.plist` for `IS_ANALYTICS_ENABLED` |
| Entitlements review | `MASVS-PLATFORM-1` | `codesign -d --entitlements -` on the bundle |
| Clipboard use | `MASVS-STORAGE-2` | Look for writes to `UIPasteboard.general` |
| Provisioning profile review | `MASVS-RESILIENCE-2` | `security cms -D` on `embedded.mobileprovision` |
| Crypto implementation review | `MASVS-CRYPTO-1` | Look for `kCCOptionECBMode`, MD5, SHA1, hardcoded keys or IVs and weak PBKDF iterations |
| Privacy manifest review | `MASVS-PRIVACY-3` | Read `PrivacyInfo.xcprivacy` for collected data, tracking domains and required reason API declarations |
| App extensions review | `MASVS-PLATFORM-1` | Inspect `PlugIns/*.appex`, `NSExtension` keys, keyboard Full Access and shared containers |
| App Groups review | `MASVS-PLATFORM-1` | Check group entitlements and what is written to shared containers or shared UserDefaults |
| Data protection classes | `MASVS-STORAGE-1` | Look for `NSFileProtectionNone`, `NSFileProtectionCompleteUntilFirstUserAuthentication` and file attributes |
| UserDefaults review | `MASVS-STORAGE-1` | Check `Library/Preferences` plists for tokens, identifiers and PINs |
| CoreData and SQLite review | `MASVS-STORAGE-1` | Inspect stores in the container, file protection class and backup exclusion |
| Pinning configuration review | `MASVS-NETWORK-2` | Read `NSPinnedDomains` in Info.plist and TrustKit or Alamofire pinning configuration |
| Excessive permissions review | `MASVS-PRIVACY-1` | Map every usage description and requested permission to a legitimate feature and confirm runtime use when granted |

## Dynamic analysis

| Test | MASVS | Objective |
|---|---|---|
| Installation and dynamic exercise | `MASVS-CODE-4` | Install the IPA on a jailbroken device and walk the main flows |
| TLS interception with Frida | `MASVS-NETWORK-1, MASVS-NETWORK-2` | Hook the network classes and the trust manager |
| Jailbreak detection bypass | `MASVS-RESILIENCE-1` | Hook the binary's own detection function |
| Keychain dump | `MASVS-STORAGE-1` | Enumerate entries and accessibility attributes at runtime |
| Memory capture | `MASVS-STORAGE-2` | Search the heap for tokens and personal identifiers |
| Snapshot capture | `MASVS-PLATFORM-3` | Check whether sensitive content appears in the app switcher |
| Deep link test at runtime | `MASVS-PLATFORM-1` | Open `myapp://section/<id>` from Safari and from another app |
| Biometric bypass | `MASVS-AUTH-2` | Hook the success callback of the biometric prompt |
| Universal link handling test | `MASVS-PLATFORM-1` | Open a crafted universal link and check validation of the activity parameters |
| App Group and shared container inspection | `MASVS-PLATFORM-1` | Read the group container at runtime and check what other apps in the group can see |
| WebView bridge test at runtime | `MASVS-PLATFORM-2` | Drive `WKScriptMessageHandler` hooks and `evaluateJavaScript` paths with attacker controlled input |
| RASP and integrity bypass check | `MASVS-RESILIENCE-2` | Hook jailbreak, debugger and Frida detection and verify the app continues to a protected flow |
