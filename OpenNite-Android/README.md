# OpenNite Android (isolated port)

This workspace tracks the public [OpenNite](https://github.com/jirohn/OpenNite) game source as a pinned Git submodule at `upstream/`. The pinned upstream revision is `77e21249cf1cd57b96c0d68fb8745cb131bf4f3f`.

## Status

**Source pinned and touch-input adaptation prepared — no APK is published yet.**

The upstream project is a Three.js/React browser game packaged for desktop with Electron. Its current release workflow creates Windows installers; it does not contain an Android Gradle project or Android export configuration.

The Android version remains isolated from the existing Godot game in the repository. Do not replace, rename, or modify the root Godot project to add this port.

## Get the source

Clone the repository with submodules enabled:

```sh
git clone --recurse-submodules https://github.com/gokerabidine-gif/operation-steel-tide.git
cd operation-steel-tide/OpenNite-Android
bash ./scripts/prepare-upstream.sh
```

If the repository was already cloned without submodules:

```sh
git submodule update --init --recursive
bash ./OpenNite-Android/scripts/prepare-upstream.sh
```

The preparation script copies the mobile touch adapter into the upstream source tree and applies the verified integration patch. It does not yet replace Electron runtime APIs or produce an APK.

## Mobile requirements still outstanding

- Replace Electron-only persistence, file, map-download, window, and updater APIs with Android/browser-compatible implementations.
- Add IndexedDB-backed storage for JSON and GLB maps.
- Handle Android lifecycle, safe areas, orientation, audio focus, and local storage.
- Provide mobile GPU quality presets; do not claim stable 60 FPS until tested on physical devices.
- Add Capacitor/Android project and a separate GitHub Actions APK build.
- Test startup, training/match loading, movement, camera, weapons, audio, map install/remove, persistence, pause/resume, and performance on a real Android device.

A simple WebView/Capacitor wrapper is not enough on its own. The upstream game still needs a proper mobile runtime and device validation.
