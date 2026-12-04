#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM="$ROOT/upstream"
ADAPTER="$ROOT/adapters/touch-controls.js"
PATCH="$ROOT/PATCHES/0001-wire-touch-controls.patch"

if [[ ! -f "$UPSTREAM/package.json" || ! -f "$UPSTREAM/src/main.js" ]]; then
  echo "OpenNite upstream submodule is missing. Clone with: git submodule update --init --recursive"
  exit 1
fi

mkdir -p "$UPSTREAM/src/adapters"
cp "$ADAPTER" "$UPSTREAM/src/adapters/touch-controls.js"

if ! grep -q "installTouchControls" "$UPSTREAM/src/main.js"; then
  git -C "$UPSTREAM" apply --check "$PATCH"
  git -C "$UPSTREAM" apply "$PATCH"
fi

echo "OpenNite mobile touch adapter prepared in the upstream working tree."
echo "This prepares source integration only; Android runtime and APK build are not complete."
