# Heaven3D Android Port Evaluation

This repository tracks the upstream Heaven3D engine as a Git submodule at
`third_party/Heaven3D`. The submodule is pinned to upstream commit
`14bc4c5084beaecfbfef8efc1218c875c00028a1` (the upstream `main` tip inspected
when this integration was prepared).

- Upstream: https://github.com/lolgg313/Heaven3D
- Upstream license: Apache-2.0 for the engine source. Individual bundled asset
  packs have separate terms; do not copy or redistribute their raw assets
  unless their specific license permits it.
- This is a source reference, **not an Android port and not an APK**.
- The upstream project currently documents desktop runtime/export targets.
  Android support must be proven separately before enabling an APK workflow.

## Why it is a submodule

Keeping upstream as a submodule preserves its history and avoids copying
third-party assets with mixed redistribution terms into this MIT game
repository. Update it deliberately after reviewing the upstream changes and
asset licenses.

## Clone

```bash
git clone --recurse-submodules https://github.com/gokerabidine-gif/operation-steel-tide.git
```

If the repository was already cloned:

```bash
git submodule update --init --recursive
```

## Android port checklist

1. Identify a supported Android Python/runtime packaging route for the exact
   Python dependencies used by Heaven3D.
2. Verify that its Pygame window/input layer can create an Android surface and
   receive touch input.
3. Verify ModernGL context creation against Android OpenGL ES; desktop OpenGL
   context creation is not sufficient evidence.
4. Isolate a minimal runtime entry point that does not import the desktop Hub,
   editor, or Tkinter UI.
5. Add an Android touch-control layer and lifecycle handling (pause/resume,
   focus loss, rotation, back button).
6. Build a debug APK in CI and install/run it on a real ARM64 Android device.
7. Only then consider importing compatible gameplay assets. Check the exact
   license for each asset pack first.

No Android build job is added at this stage because the upstream engine has
not yet passed these compatibility checks. The existing Operation Steel Tide
Godot Android workflow remains unchanged.
