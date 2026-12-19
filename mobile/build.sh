#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${SDK_PLATFORM:?path to Android API 35 platform}"
: "${BUILD_TOOLS:?path to Android build tools 35}"
: "${KEYSTORE:?use a private PKCS12 outside the checkout}"
: "${KS_PASS:?set the keystore password in your environment}"
export PATH="$BUILD_TOOLS:$PATH"
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
mkdir -p build "$dir/classes"
android="$SDK_PLATFORM/android.jar"
aapt2 compile --dir res -o "$dir/res.zip"
aapt2 link -I "$android" --manifest AndroidManifest.xml -o "$dir/base.apk" "$dir/res.zip"
java com.sun.tools.javac.Main -encoding UTF-8 -source 8 -target 8 -bootclasspath "$android:$BUILD_TOOLS/core-lambda-stubs.jar" -d "$dir/classes" src/*.java
d8 --release --lib "$android" --min-api 26 --output "$dir" $(find "$dir/classes" -name '*.class')
(cd "$dir" && zip -q base.apk classes.dex)
zipalign -f 4 "$dir/base.apk" "$dir/aligned.apk"
app=build/MallowOS-Mobile-0.1.0-alpha1.apk
apksigner sign --ks "$KEYSTORE" --ks-pass env:KS_PASS --out "$app" "$dir/aligned.apk"
apksigner verify --verbose --print-certs "$app"
zipalign -c 4 "$app"
(cd build && sha256sum *.apk > SHA256SUMS)
