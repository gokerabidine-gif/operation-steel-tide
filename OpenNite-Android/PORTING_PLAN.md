# OpenNite Android porting plan

## Findings from upstream inspection

Source: https://github.com/jirohn/OpenNite (public repository, branch `main`).

- Runtime: Three.js + React, built with Vite.
- Desktop shell: Electron 33; upstream release workflow targets Windows NSIS/portable installers.
- Android build: no Gradle project, Capacitor configuration, Android manifest, or Android APK workflow was found in the inspected upstream tree.
- Local settings and account data already have browser `localStorage` fallbacks.
- Map handling has browser storage fallbacks for JSON maps, but GLB map downloads currently rely on the Electron maps API for persistent binary storage.
- Input implementation is keyboard/mouse based and uses Pointer Lock; that is not an Android touch-control implementation.
- Desktop-only functions exposed through `window.opennite` include settings/account persistence, map management, file operations, display mode, external links, app quit, and updater operations.

## Required work, in order

1. **Source isolation completed:** pin upstream OpenNite as a Git submodule under `OpenNite-Android/upstream`, leaving the root Godot game and its Android workflow untouched. The current pin is `77e21249cf1cd57b96c0d68fb8745cb131bf4f3f`.
2. **Create an Android runtime adapter** replacing Electron IPC with browser-compatible storage, IndexedDB-backed map files, safe external-link handling, and Android lifecycle behavior. Disable desktop updater/window operations on Android.
3. **Touch-input preparation completed, integration pending:** a multi-touch adapter and a patch/script are committed. Upstream key and mouse bindings were inspected; integration still needs to be applied to the pinned source and tested in a running match.
4. **Adapt UI and rendering** for portrait/landscape policy, notches/safe areas, mobile scaling, touch targets, memory pressure, and GPU quality presets.
5. **Add Capacitor/Android project and CI build** only after the runtime adapter and touch input are implemented.
6. **Validate** startup, training/match loading, character movement, camera, weapons, audio, map install/remove, persistence, pause/resume, and performance on a real Android device.

## Acceptance gates

- No Electron imports or required Electron IPC calls in the Android runtime bundle.
- Touch controls work simultaneously (e.g. move + look + fire).
- Bundled training map can load offline.
- JSON and GLB map install/remove work without Electron.
- Android back/pause/resume does not corrupt a match.
- APK is produced by CI and installed/launched on a physical Android device before it is described as tested.

## Current status

- Upstream source is pinned as a submodule.
- A touch adapter is authored and the upstream action mappings have been checked against `player.js` and `game.js`.
- A preparation script and lifecycle integration patch are included.
- The patch has not been executed against a full local checkout in this environment; do not call the touch port tested.
- No Android runtime adapter, Capacitor project, or APK exists yet.

## Current decision

Do not add a placeholder APK workflow. A workflow that merely wraps the current desktop web build would conceal missing gameplay controls and persistence. First implement and test the Android runtime adapter and touch input.
