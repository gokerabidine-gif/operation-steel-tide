/**
 * OpenNite mobile touch adapter (isolated port).
 *
 * Bridges multi-touch pointer input to the existing Input class shape:
 *   input.keys (Set), input.buttons (Set), input.dx / input.dy.
 *
 * This module is intentionally isolated until the upstream source is vendored.
 * It does not replace desktop keyboard/mouse input.
 */

const STYLE_ID = 'opennite-mobile-touch-style';

const CSS = `
.on-touch-root{position:fixed;inset:0;z-index:9999;pointer-events:none;touch-action:none;user-select:none;-webkit-user-select:none}
.on-touch-stick{position:absolute;left:24px;bottom:26px;width:148px;height:148px;border:2px solid #ffffff70;border-radius:50%;background:#10182755;pointer-events:auto;touch-action:none}
.on-touch-knob{position:absolute;left:50%;top:50%;width:62px;height:62px;margin:-31px;border-radius:50%;background:#dce8f4a8;border:1px solid #fff;box-shadow:0 2px 12px #0008;pointer-events:none}
.on-touch-look{position:absolute;right:0;top:0;width:58%;height:68%;pointer-events:auto;touch-action:none}
.on-touch-actions{position:absolute;right:18px;bottom:18px;width:190px;height:190px;pointer-events:none}
.on-touch-btn{position:absolute;display:flex;align-items:center;justify-content:center;width:54px;height:54px;border-radius:50%;border:1px solid #ffffffa0;background:#172334b8;color:white;font:600 12px system-ui;pointer-events:auto;touch-action:none;box-shadow:0 2px 10px #0007}
.on-touch-btn[data-action=fire]{width:66px;height:66px;right:0;bottom:62px;background:#9b302dcc}
.on-touch-btn[data-action=aim]{right:70px;bottom:122px}
.on-touch-btn[data-action=jump]{right:70px;bottom:0}
.on-touch-btn[data-action=reload]{right:0;bottom:0}
.on-touch-btn[data-action=crouch]{right:132px;bottom:60px}
.on-touch-btn[data-action=interact]{right:132px;bottom:0}
.on-touch-btn[data-action=weapon]{right:0;bottom:132px}
.on-touch-btn[data-action=sprint]{left:0;bottom:132px}
.on-touch-btn.is-active{filter:brightness(1.45);transform:scale(.96)}
@media (max-width:600px){.on-touch-stick{width:126px;height:126px;left:14px;bottom:16px}.on-touch-knob{width:54px;height:54px;margin:-27px}.on-touch-actions{right:10px;bottom:10px;transform:scale(.88);transform-origin:bottom right}}
`;

const ACTION_KEYS = {
  jump: 'Space',
  reload: 'KeyR',
  crouch: 'KeyC',
  interact: 'KeyE',
  sprint: 'ShiftLeft',
};

export function installTouchControls(input, host = document.body) {
  if (!input || !(input.keys instanceof Set) || !(input.buttons instanceof Set)) {
    throw new TypeError('Expected the OpenNite Input instance');
  }

  if (!document.getElementById(STYLE_ID)) {
    const style = document.createElement('style');
    style.id = STYLE_ID;
    style.textContent = CSS;
    document.head.appendChild(style);
  }

  const previousAutoLock = input.autoLock;
  input.autoLock = true;
  const root = document.createElement('div');
  root.className = 'on-touch-root';
  root.style.display = 'none';
  root.innerHTML = `
    <div class="on-touch-stick"><div class="on-touch-knob"></div></div>
    <div class="on-touch-look" aria-label="Camera look area"></div>
    <div class="on-touch-actions">
      <button class="on-touch-btn" data-action="weapon">SWAP</button>
      <button class="on-touch-btn" data-action="sprint">RUN</button>
      <button class="on-touch-btn" data-action="aim">AIM</button>
      <button class="on-touch-btn" data-action="fire">FIRE</button>
      <button class="on-touch-btn" data-action="jump">JUMP</button>
      <button class="on-touch-btn" data-action="reload">RELOAD</button>
      <button class="on-touch-btn" data-action="crouch">CROUCH</button>
      <button class="on-touch-btn" data-action="interact">USE</button>
    </div>`;
  host.appendChild(root);

  const stick = root.querySelector('.on-touch-stick');
  const knob = root.querySelector('.on-touch-knob');
  const look = root.querySelector('.on-touch-look');
  const activePointers = new Map();
  let stickPointer = null;
  let lookPointer = null;
  let stickVector = { x: 0, y: 0 };

  const setKey = (code, down) => {
    if (down) input.keys.add(code);
    else input.keys.delete(code);
  };
  const setMouse = (button, down) => {
    if (down) input.buttons.add(button);
    else input.buttons.delete(button);
  };

  function updateStick(event) {
    const rect = stick.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    const max = rect.width * .34;
    let x = (event.clientX - cx) / max;
    let y = (event.clientY - cy) / max;
    const length = Math.hypot(x, y);
    if (length > 1) { x /= length; y /= length; }
    stickVector = { x, y };
    knob.style.transform = `translate(${x * max}px,${y * max}px)`;
    const dead = .22;
    setKey('KeyA', x < -dead);
    setKey('KeyD', x > dead);
    setKey('KeyW', y < -dead);
    setKey('KeyS', y > dead);
  }

  function resetStick() {
    stickPointer = null;
    stickVector = { x: 0, y: 0 };
    knob.style.transform = '';
    ['KeyA','KeyD','KeyW','KeyS'].forEach((key) => setKey(key, false));
  }

  function onPointerDown(event) {
    if (event.pointerType === 'mouse') return;
    const target = event.target.closest('[data-action]');
    if (target) {
      event.preventDefault();
      const action = target.dataset.action;
      target.classList.add('is-active');
      target.setPointerCapture?.(event.pointerId);
      activePointers.set(event.pointerId, { kind: 'button', action, target });
      if (action === 'fire') setMouse(0, true);
      else if (action === 'aim') setMouse(2, true);
      else if (action === 'jump' || action === 'reload' || action === 'crouch' || action === 'interact') {
        setKey(ACTION_KEYS[action], true);
      } else if (action === 'weapon') input.wheel = 1;
      else if (action === 'sprint') setKey(ACTION_KEYS.sprint, true);
      return;
    }
    if (stick.contains(event.target) && stickPointer === null) {
      event.preventDefault();
      stickPointer = event.pointerId;
      stick.setPointerCapture(event.pointerId);
      activePointers.set(event.pointerId, { kind: 'stick' });
      updateStick(event);
      return;
    }
    if (look.contains(event.target) && lookPointer === null) {
      event.preventDefault();
      lookPointer = event.pointerId;
      look.setPointerCapture(event.pointerId);
      activePointers.set(event.pointerId, { kind: 'look', x: event.clientX, y: event.clientY });
    }
  }

  function onPointerMove(event) {
    const state = activePointers.get(event.pointerId);
    if (!state) return;
    if (state.kind === 'stick') {
      event.preventDefault();
      updateStick(event);
    } else if (state.kind === 'look') {
      event.preventDefault();
      input.dx += event.clientX - state.x;
      input.dy += event.clientY - state.y;
      state.x = event.clientX;
      state.y = event.clientY;
    }
  }

  function release(event) {
    const state = activePointers.get(event.pointerId);
    if (!state) return;
    activePointers.delete(event.pointerId);
    if (state.kind === 'stick') resetStick();
    if (state.kind === 'look') lookPointer = null;
    if (state.kind === 'button') {
      state.target.classList.remove('is-active');
      if (state.action === 'fire') setMouse(0, false);
      else if (state.action === 'aim') setMouse(2, false);
      else if (ACTION_KEYS[state.action]) setKey(ACTION_KEYS[state.action], false);
      else if (state.action === 'sprint') setKey(ACTION_KEYS.sprint, false);
    }
  }

  root.addEventListener('pointerdown', onPointerDown, { passive: false });
  root.addEventListener('pointermove', onPointerMove, { passive: false });
  root.addEventListener('pointerup', release);
  root.addEventListener('pointercancel', release);
  root.addEventListener('lostpointercapture', release);

  const onBlur = () => {
    for (const [id] of activePointers) release({ pointerId: id });
    input.clear?.();
  };
  window.addEventListener('blur', onBlur);

  const setEnabled = (enabled) => {
    root.style.display = enabled ? 'block' : 'none';
    if (!enabled) onBlur();
    input.autoLock = enabled ? true : previousAutoLock;
  };

  return Object.assign(() => {
    onBlur();
    window.removeEventListener('blur', onBlur);
    root.removeEventListener('pointerdown', onPointerDown);
    root.removeEventListener('pointermove', onPointerMove);
    root.removeEventListener('pointerup', release);
    root.removeEventListener('pointercancel', release);
    root.removeEventListener('lostpointercapture', release);
    root.remove();
    input.autoLock = previousAutoLock;
  }, { setEnabled });
}
