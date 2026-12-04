# Touch adapter integration notes

## Added module

`adapters/touch-controls.js` exports:

```js
installTouchControls(input, host)
```

It accepts the existing OpenNite `Input` instance and creates an overlay with:
- left virtual joystick (W/A/S/D key-state translation);
- right-side camera drag (accumulates `input.dx` / `input.dy`);
- hold-to-fire and hold-to-aim (mouse buttons 0 and 2);
- jump, reload, crouch, interact, and weapon-switch key states;
- independent pointer tracking so movement, camera, and fire can be held together.

The returned function removes listeners and the overlay.

## Important integration boundary

This is an isolated adapter module, **not yet wired into the upstream game loop**. The source game has not yet been copied into this repository, and the actual gameplay action bindings must be checked before attaching it. In particular, confirm that the game maps:
- movement to `KeyW`, `KeyA`, `KeyS`, `KeyD`;
- jump/reload/crouch/interact to `Space`, `KeyR`, `KeyC`, `KeyE`;
- fire/aim to mouse buttons 0/2;
- weapon switch to `Digit2`.

Do not describe this as playable until it is integrated and tested against the real game.

## Required wiring point

After the game creates its `Input` instance and after the gameplay DOM is mounted, initialize once:

```js
import { installTouchControls } from './adapters/touch-controls.js';

const removeTouchControls = installTouchControls(input, document.body);
```

Call `removeTouchControls()` when leaving the game scene. Gate initialization to touch-capable/mobile builds so desktop controls remain unchanged.

## Validation still required

1. Verify action key mappings against the actual game controller.
2. Confirm the right look region does not block menu interaction or map-selection screens.
3. Test simultaneous joystick + look + fire and repeated pointer cancellation.
4. Test device rotation, safe areas, Android back/pause/resume, and screen-size scaling.
5. Verify the overlay never captures taps intended for the HUD outside gameplay.
