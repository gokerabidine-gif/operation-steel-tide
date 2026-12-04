#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM="$ROOT/upstream"
ADAPTER="$ROOT/adapters/touch-controls.js"
RUNTIME="$ROOT/adapters/browser-runtime.js"
PATCH="$ROOT/PATCHES/0001-wire-touch-controls.patch"
RUNTIME_PATCH="$ROOT/PATCHES/0002-browser-runtime-and-glb.patch"

if [[ ! -f "$UPSTREAM/package.json" || ! -f "$UPSTREAM/src/main.js" ]]; then
  echo "OpenNite upstream submodule is missing. Clone with: git submodule update --init --recursive"
  exit 1
fi

mkdir -p "$UPSTREAM/src/adapters"
cp "$ADAPTER" "$UPSTREAM/src/adapters/touch-controls.js"
cp "$RUNTIME" "$UPSTREAM/src/adapters/browser-runtime.js"

if ! grep -q "installTouchControls" "$UPSTREAM/src/main.js"; then
  git -C "$UPSTREAM" apply --check "$PATCH"
  git -C "$UPSTREAM" apply "$PATCH"
fi

if ! grep -q "installBrowserRuntime" "$UPSTREAM/src/main.js"; then
  git -C "$UPSTREAM" apply --check "$RUNTIME_PATCH"
  git -C "$UPSTREAM" apply "$RUNTIME_PATCH"
fi

echo "OpenNite browser runtime and mobile touch adapters prepared in the upstream working tree."
echo "This prepares source integration only; Android runtime and APK build are not complete."
