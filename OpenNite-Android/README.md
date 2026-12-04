# OpenNite Android (isolated port)

This directory is reserved for an Android-native adaptation of [OpenNite](https://github.com/jirohn/OpenNite).

## Status

**Porting preparation only — no APK is published yet.**

The upstream project is a Three.js/React browser game packaged for desktop with Electron. Its current release workflow creates Windows installers; it does not contain an Android Gradle project or Android export configuration.

The Android version must remain isolated from the existing Godot game in the repository. Do not replace, rename, or modify the root Godot project to add this port.

## Requirements for a usable Android build

- Preserve the upstream Three.js game, assets, maps, and gameplay.
- Replace Electron-only persistence, file, map-download, window, and updater APIs with Android/browser-compatible implementations.
- Add real touch controls: left movement joystick, right-side camera/look area, and contextual buttons for jump, aim, fire, reload, crouch, and interact.
- Handle Android lifecycle, safe areas, orientation, audio focus, and local storage.
- Provide quality presets appropriate for mobile GPUs; do not claim stable 60 FPS until tested on physical devices.
- Build a signed or debug APK through a separate GitHub Actions workflow.
- Keep upstream license notices and all third-party asset attributions.

## Why there is no APK workflow yet

A simple WebView/Capacitor wrapper would not be enough: the current game input is keyboard/mouse-oriented, and some map and desktop functions depend on Electron IPC. Publishing an APK before replacing these paths would produce an incomplete or unusable mobile game.

See [PORTING_PLAN.md](PORTING_PLAN.md) for the implementation gates.
