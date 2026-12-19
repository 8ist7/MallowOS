#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
D=${TEST_DEPS:-"$PWD/build/test-deps"}
mkdir -p "$D/jars" build/testbin
if [ -z "${TEST_DEPS:-}" ]; then
    mvn -B -f tests/pom.xml org.apache.maven.plugins:maven-dependency-plugin:3.8.1:copy-dependencies -DoutputDirectory="$D/jars"
    for f in "$D"/jars/*.aar; do unzip -p "$f" classes.jar > "$f.jar"; done
    for version in 8.0.0_r4-robolectric-r1 14-robolectric-10818077 15-robolectric-12650502; do
        file="android-all-$version.jar"
        test -s "$D/$file" || curl -fSL "https://repo.maven.apache.org/maven2/org/robolectric/android-all/$version/$file" -o "$D/$file"
    done
fi
CP="$(printf "%s:" "$D"/jars/*.jar)$D/android-all-15-robolectric-12650502.jar"
java com.sun.tools.javac.Main -encoding UTF-8 -cp "$CP" -d build/testbin src/*.java tests/*.java
java -Xmx1300m -Drobolectric.offline=true -Drobolectric.dependency.dir="$D" -Drobolectric.usePreinstrumentedJars=false -cp "build/testbin:$CP" org.junit.runner.JUnitCore io.github.eightist7.mallowmobile.MobileTest io.github.eightist7.mallowmobile.CoreTest
