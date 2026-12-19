# Android preview 0.1.0-alpha1

## Automated evidence

The signed, universal APK was compiled against Android API 35 using Android Build Tools 35 and OpenJDK 21. The minimum API is 26. Android package io.github.eightist7.mallowmobile, version code 1. AAPT reported a launchable activity and only INTERNET permission. Android zipalign passed and apksigner verified v2 and v3 signatures. The preview certificate SHA-256 is `48de2fb94c657389a9bb4cd9560944253f0efb92bbd66161de5a8cadb4495b95`.

44 tests passed with JUnit 4.13.2 and Robolectric 4.14.1 using cached SDK jars. Thirteen Android tests ran against each of API 26, 34 and 35. Five additional tests exercised pure Java logic. Robolectric logged two warnings about an already loaded SQLite native library. The suite uses legacy SQLite and graphics. The project was built with the command-line SDK without Gradle. The test run used TEST_DEPS with preloaded dependencies. The fresh Maven bootstrap is unverified.

- All 51 launcher entries were opened by simulated taps and returned to Home. Each screen had an action. The Linux app list, Java registry and documentation matched.
- Tests include note save, recovery, search, SQLite operations, JSON formatting, bookmark deletion, a sample document query, diagnostics, file-picker requests, output requests, web addresses, malformed input, SHA-256, WAV generation and QCOW2 header parsing.
- Intent tests verify requests sent to Android, not that a third-party app completed an operation. Robolectric tests the source under an Android simulation. The signed APK has not been installed on a physical device or full Android emulator. Do not infer feature parity from the number of tools.

## Device checks still needed

1. On a test phone verify the certificate and SHA-256, install, open normally and check layout, TalkBack, scaling, scrolling, keyboard entry and Back.
2. Test the optional default launcher, switching back, app list, pinning, rotation, process restart and interruption during file selection.
3. Use disposable files for copy, image edits, export, Android print, PDF reading and verification. Check cancellation, access denial, slow content providers and low memory.
4. Verify the Keystore round trip and data loss behavior on uninstall. Avoid personal secrets. Check camera, media, Bluetooth, casting, calendar, chat, remote and external client behavior on devices that support them.
5. Check WebView navigation, HTTPS responses, downloads, redirects and connectivity failures. Validate with and without compatible third-party apps. Verify no desktop files were changed.

This is an independent Android preview. Linux remains available at tag v0.3.1-alpha4.
