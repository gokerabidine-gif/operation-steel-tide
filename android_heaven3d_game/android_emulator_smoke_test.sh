#!/usr/bin/env bash
set -Eeuo pipefail

cd "$GITHUB_WORKSPACE"
echo "Workspace: $PWD"
APK="$(find "$PWD/android_heaven3d_game/bin" -maxdepth 1 -type f -name '*arm64-v8a*x86_64*.apk' -print -quit)"
if [[ -z "$APK" ]]; then
  echo "APK not found in android_heaven3d_game/bin"
  find "$PWD" -maxdepth 5 -type f -name '*.apk' -print
  exit 1
fi

echo "Installing APK: $APK"
adb install -r "$APK"
adb logcat -c
adb shell monkey -p org.operationsteeltide.heaven3dhqfps 1
STARTED=0

for attempt in $(seq 1 90); do
  LOGS="$(adb logcat -d -s Heaven3DStartup:E Python:E AndroidRuntime:E)"
  if grep -Fq "STARTUP FAILED AT:" <<<"$LOGS"; then
    printf '%s\n' "$LOGS"
    echo "Heaven3D reported a startup exception"
    exit 1
  fi
  if grep -Fq "Engine initialized successfully; entering game loop" <<<"$LOGS"; then
    STARTED=1
    break
  fi
  sleep 2
done

if [[ "$STARTED" -ne 1 ]]; then
  echo "Startup marker not found; complete relevant logcat follows"
  adb logcat -d -s Heaven3DStartup:V Python:V AndroidRuntime:E
  exit 1
fi

sleep 20
if ! adb shell pidof org.operationsteeltide.heaven3dhqfps >/dev/null; then
  adb logcat -d -s Heaven3DStartup:V Python:V AndroidRuntime:E
  echo "Heaven3D process exited after entering the game loop"
  exit 1
fi

echo "Android emulator runtime smoke test passed"
