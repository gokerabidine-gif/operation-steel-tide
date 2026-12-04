# Applying the mobile input adapter

The upstream source is kept separate from the existing Godot project. Run `bash OpenNite-Android/scripts/prepare-upstream.sh` from the repository root (or `bash ./scripts/prepare-upstream.sh` from this directory). The script copies the adapters and makes guarded, idempotent edits to the pinned upstream files.

The patch targets the currently inspected upstream `src/main.js` and wires the overlay to actual match lifecycle events:
- controls remain hidden in menus and lobby;
- controls enable after a match/training scene loads;
- controls disable on pause, match end, or return to menu;
- controls re-enable on resume.

The adapter also sets `input.autoLock` while active because upstream `Game.updateMatch()` only consumes camera deltas while pointer lock or auto-lock is active. The mobile look drag writes into the same `input.dx/dy` consumed by `Player.handleMouse()`.

## Verified upstream bindings

From upstream `src/game/player.js` and `src/game/game.js`:
- movement: `KeyW/A/S/D`
- sprint: `ShiftLeft`
- crouch: `ControlLeft` or `KeyC`
- jump / bus exit: `Space`
- aim: mouse button 2
- fire: mouse button 0
- reload: `KeyR`
- interact / hold to open: `KeyE`
- weapon cycling: `input.wheel` (+1 / -1), not `Digit2`

The SWAP button emits one positive wheel step. Verify desired direction and slot behavior in-game.

This patch is an integration patch, not a complete Android port. Runtime storage, map binary persistence, Android packaging, and device testing remain outstanding.


## Browser runtime bridge

`adapters/browser-runtime.js` installs a minimal `window.opennite` bridge before the settings/account/map managers initialize. Settings and account intentionally retain their existing localStorage fallbacks. The bridge provides:
- safe HTTP(S) external links;
- a browser fullscreen request where supported;
- map list/read/download/remove using IndexedDB;
- `maps.readBinary(file)` for locally stored GLB blobs.

Patch `0002-browser-runtime-and-glb.patch` imports this bridge before app initialization and changes the GLB loader to read an installed binary from IndexedDB before trying the network/bundled map path.

The adapter is not yet proven in Capacitor. File-editor operations and the Electron updater remain unsupported in the Android runtime and must stay unavailable/disabled until intentionally implemented.
