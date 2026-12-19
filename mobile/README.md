# MallowOS Mobile · Android preview

[Download the Android preview](https://github.com/8ist7/MallowOS/releases/tag/mobile-v0.1.0-alpha1) · [Linux desktop release](https://github.com/8ist7/MallowOS/releases/tag/v0.3.1-alpha4)

One Android application includes 51 tools and an optional Home launcher. Install the APK on Android 8.0 or newer. Keep Android installed. You do not need root, a bootloader change, a PC or a Linux ISO. This preview has no iOS build and does not provide a replacement phone operating system.

## Install and switch back

1. Open the mobile release on your Android phone. Download the APK linked in the release notes. GitHub’s source ZIP cannot be installed.
2. Check the SHA-256 against the published value. Open the APK in Downloads. If Android requests permission to install from this source, enable it only for the app you used and turn it off afterward. Keep Play Protect enabled. If Android blocks installation, stop and check the package and device policy.
3. Open MallowOS Mobile like any other app. Type a tool name or tap a tile. Hold a tile to request a shortcut on a compatible launcher. Use **Installed apps** to see Android applications.
4. Test the tools before trying launcher mode. To change launchers use **Settings → Default home app**. Select your previous launcher there before uninstalling. Export anything important first.

## Scope of the first 51 tools

Some modules provide a narrow subset of the desktop plan. Android or an external app handles operations where listed. Availability depends on installed apps, hardware, network and device policy. Treat this as a test build.

| # | Tool | Available operation | Dependency or limit |
|---|---|---|---|
| 01 | Drop | Choose one file and open the share sheet | Android share targets handle delivery |
| 02 | PDF | Read a PDF page by page | Local, seekable documents |
| 03 | Office | Edit text, export text and paginated PDF | Office formats open in a compatible app |
| 04 | Notes | Save, reopen, import and export a note | One local note |
| 05 | Mail | Compose recipient, subject and message | Mail client handles sending |
| 06 | Calendar | Prepare event title and place | Calendar app sets time and saves |
| 07 | Board | Draw in two colors, clear and export PNG | Unsaved canvas clears on exit |
| 08 | Convert | Convert photos to JPEG or PNG | Large images downsampled |
| 09 | Search | Search saved note and SQLite snippets | App data only |
| 10 | Scan | Photograph a page, rotate, grayscale, export PDF | Camera and manual photo selection |
| 11 | Print | Print text or choose Save as PDF | Android print service |
| 12 | Translate | Send text to a processor or Hindi to English website | External translator |
| 13 | Studio | Crop to square, rotate and export | Images only |
| 14 | Capture | Start photo or video capture | Camera app |
| 15 | Play | Select music or video to play | Device media player |
| 16 | Music | Read title, artist and duration, hand off playback | Metadata depends on file |
| 17 | Photos | Preview and rotate a picture | Reduced resolution for large inputs |
| 18 | Beat | Program a kick/hat loop and export WAV | 40–240 BPM |
| 19 | Voice | Request sound recording or share audio | Compatible recorder |
| 20 | Cast | Select a display | System casting settings |
| 21 | Games | Find and open installed games | Android game category |
| 22 | Chat | Prepare and share a message | Messaging app determines encryption |
| 23 | Connect | Pair Bluetooth or configure Wi-Fi | Android settings |
| 24 | Verify | Stream SHA-256 and compare to a trusted digest | Local files |
| 25 | Space | Import, export and delete private copies | 8 MiB each, local only |
| 26 | Download | Queue HTTPS download | Download Manager on Android 10+, browser on older versions |
| 27 | Meet | Create a random Jitsi link or open meeting link | External conference service |
| 28 | Remote | Open RDP host or Chrome Remote Desktop | Authorized devices and external client |
| 29 | Sync | Compare two digests and manually copy | No automatic background sync |
| 30 | Browser | HTTPS reading, DuckDuckGo search and bookmarks | Android WebView, scripts off, system browser option |
| 31 | Code | Plain text editor and JSON object formatting | No code execution |
| 32 | Terminal | Run five allowlisted read-only commands | App sandbox only |
| 33 | Lab | Practice file modes on a disposable file | One Linux permissions exercise |
| 34 | DB | Insert and retrieve SQLite snippets | Local fixed schema |
| 35 | Web | Render offline HTML and export source | Scripts and network loads off |
| 36 | Auto | Preview and confirm one file copy | 8 MiB limit |
| 37 | API | Send HTTPS GET and JSON POST requests | 256 KiB response limit |
| 38 | XRay | Inspect app threads and process ID | This process only |
| 39 | AI | Retrieve a matching sentence or open system assistant | Word overlap, no bundled AI model |
| 40 | VM | Inspect QCOW2 version and virtual size | Header reader only, no guest execution |
| 41 | Shield | Verify a digest and inspect security settings | No malware scanning |
| 42 | Vault | Encrypt and reveal one note with Android Keystore | Test data only, no second authentication |
| 43 | Undo | Restore previous saved Notes version | One level |
| 44 | Fix | Check storage and memory and open storage controls | Diagnostics only |
| 45 | Backup | Export and restore Notes text | No full-device backup |
| 46 | Monitor | Read RAM and free storage | On demand |
| 47 | Privacy | Review app permissions and clear bookmarks | Separate WebView data |
| 48 | Store | Search Google Play and F-Droid | External sites |
| 49 | Settings | Open Home, display, accessibility and general settings | System controls |
| 50 | Rescue | Copy a readable file elsewhere | Cannot recover deleted files |
| 51 | Explorer | Inspect, view, copy or share a document | Android file picker |

## Privacy and safety

The APK declares INTERNET. There are no advertising or analytics SDKs. The launcher queries launchable apps locally. External sites and other apps have their own policies. The system picker grants access to selected content. Online requests send the data you specify. Verify URLs and recipients before proceeding. WebView can store cookies. Notes, snippets and bookmarks use ordinary private app storage. Vault uses AES-GCM with Android Keystore but an unlocked user can reveal the note. The app disables Android cloud backup. Uninstalling can permanently destroy app data and keys. Use backups and non-sensitive data. Avoid choosing existing output files.

## Build

Use Linux, JDK 21, Android SDK Platform 35, Build Tools 35.0.0 and zip. From this directory set SDK_PLATFORM to the directory containing android.jar and BUILD_TOOLS to the directory containing aapt2, d8, zipalign and apksigner. Use your own keystore outside the repository. Use the same password for key and store.

```bash
export SDK_PLATFORM="$ANDROID_HOME/platforms/android-35"
export BUILD_TOOLS="$ANDROID_HOME/build-tools/35.0.0"
export KEYSTORE="$HOME/mallow-local.p12"
keytool -genkeypair -alias mobile -keystore "$KEYSTORE" -keyalg RSA -keysize 3072 -validity 10000
read -rs -p "Keystore password " KS_PASS
export KS_PASS
bash build.sh
unset KS_PASS
```

Install only builds you trust. Your local signing identity differs from the published preview. Android generally requires a matching signing key for in-place updates.

## Test

Run `bash test.sh` with JDK 21, Maven, curl and unzip. Tests use Robolectric and JUnit in legacy graphics and SQLite mode. The first run downloads large Android framework jars. TEST_DEPS may point to a prepopulated directory with framework jars and a jars/ folder containing dependencies plus classes extracted from Android archives. See TESTING.md for results and manual tests.

Original mobile source uses the repository GPL-3.0-or-later license. The SDK and test frameworks are build dependencies. Android system services and external clients are supplied separately.
