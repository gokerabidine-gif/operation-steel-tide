# Heaven3D Android Port Evaluation

This repository tracks the upstream Heaven3D engine as a Git submodule at
`third_party/Heaven3D`. The submodule is pinned to upstream commit
`14bc4c5084beaecfbfef8efc1218c875c00028a1` (the upstream `main` tip inspected
when this integration was prepared).

- Upstream: https://github.com/lolgg313/Heaven3D
- Upstream engine source license: Apache-2.0. Individual bundled asset packs
  have separate terms; do not copy or redistribute raw assets unless their
  specific license permits it.
- This is a source reference and feasibility work, **not an Android port and
  not an APK**.
- The upstream documents Python 3.10+ and desktop OpenGL 3.3 Core as runtime
  requirements, with Windows/Linux/macOS export targets.

## Why it is a submodule

Keeping upstream as a submodule preserves its history and avoids copying
third-party assets with mixed redistribution terms into this game repository.
Update it deliberately after reviewing upstream changes and asset licenses.

## Clone

```bash
git clone --recurse-submodules https://github.com/gokerabidine-gif/operation-steel-tide.git
```

If the repository was already cloned:

```bash
git submodule update --init --recursive
```

## Source inspection: current Android blockers

The upstream runtime entry point is separable from the editor, which is
useful, but the following blockers remain:

1. **Graphics API mismatch risk.** Heaven3D requests a desktop OpenGL context
   through `pygame.display.set_mode(..., OPENGL | DOUBLEBUF)` and then calls
   `moderngl.create_context()`. The renderer's built-in GLSL shaders use
   `#version 330 core`. Android devices expose OpenGL ES, not desktop OpenGL
   3.3 Core as a general guarantee. A GLES-compatible context/backend and
   shader adaptation or translation must be demonstrated; a capable phone
   GPU alone does not prove compatibility.
2. **Native Python extensions.** The declared dependencies include ModernGL,
   pyglm, NumPy and Numba. ModernGL's upstream build configuration contains an
   Android target, but that does not establish that its window/context
   integration works with this engine on Android. Each native dependency
   needs an ARM64 Android build or a supported Python-for-Android recipe.
3. **Numba.** The engine treats Numba as optional at import time and has a
   Python fallback, so the first prototype should disable/omit Numba rather
   than make it an APK blocker. Performance without JIT must be measured.
4. **Desktop input assumptions.** The main loop handles keyboard and mouse
   events (KEYDOWN/KEYUP, mouse buttons and mouse motion). A mobile build needs
   touch controls, virtual joystick, camera drag, multi-touch, and Android
   lifecycle handling.
5. **Renderer cost.** The default renderer enables shadows, SSAO, bloom, FXAA
   and 4x MSAA, and sets a 4096 shadow map. These defaults are too aggressive
   to assume for a mobile prototype. Add low/medium/high mobile profiles and
   measure GPU memory, thermal behavior and frame time on-device.
6. **Desktop-only UI.** The Hub/editor and Tkinter-based tools are out of scope
   for the first Android runtime. Only a minimal game runtime should be
   packaged.

## Android recipe check (2026-12-04)

The current `python-for-android` development recipe tree contains a ModernGL
recipe (version 5.10.0). This is useful evidence that the Python extension can
be cross-compiled in at least one Android packaging configuration; it is not
proof that Heaven3D can create a valid rendering context on Android.

The same recipe tree still pins Pygame to 2.1.0 and explicitly warns that some
Pygame functionality and dependencies are untested or incomplete. Therefore,
do not assume the default Pygame recipe is compatible with a current Python
toolchain. A pinned, tested Pygame recipe may be required. Any recipe override
must be built and exercised on an actual ARM64 device before it is accepted.

References:
- https://github.com/kivy/python-for-android/blob/develop/pythonforandroid/recipes/moderngl/__init__.py
- https://github.com/kivy/python-for-android/blob/develop/pythonforandroid/recipes/pygame/__init__.py
- https://python-for-android.readthedocs.io/en/latest/

## Recommended prototype sequence

1. Use python-for-android/Buildozer as the first packaging experiment. The
   current recipe tree includes ModernGL, pyglm and NumPy support, but Pygame
   is pinned to an old version and needs compatibility testing or a recipe
   override.
2. Build a minimal ARM64 Android app and verify a Pygame SDL surface plus
   touch input. Treat a successful build as insufficient; install and launch
   the APK on-device and check native imports.
3. Prove a ModernGL context can be created on that surface. Record the actual
   GL vendor, renderer and version strings from the device.
4. Render one triangle using the exact shader language/profile supported by
   the device. Then test depth, framebuffer objects, multiple render targets,
   floating-point textures and shadow-map formats individually.
5. Build a stripped Heaven3D runtime with Numba disabled and without Hub,
   editor, Tkinter or desktop-only modules.
6. Add touch controls and Android pause/resume/focus handling.
7. Only after the graphics and dependency tests pass, add the character,
   animation, physics and a small test scene. Reduce renderer settings before
   profiling.
8. Produce a debug APK in CI and install/run it on a real ARM64 Android device.
   Do not call the port successful until the app boots, renders and accepts
   touch input on-device.

## Current decision

**Feasible only as an experimental port; not yet proven.** The main risk is
not packaging Python alone: it is providing the OpenGL 3.3-style rendering
pipeline on Android's OpenGL ES stack and getting the native modules built.
Do not add a misleading APK workflow until the minimal graphics proof passes.

The existing Operation Steel Tide Android workflow remains unchanged.
