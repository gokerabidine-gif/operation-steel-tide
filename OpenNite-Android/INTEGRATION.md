# Applying the mobile input adapter

The upstream source is kept separate from the existing Godot project. When importing OpenNite into this directory, place the adapter at `src/adapters/touch-controls.js` and apply:

`PATCHES/0001-wire-touch-controls.patch`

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
