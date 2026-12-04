# OpenNite desktop API audit for Android

Inspected upstream files at pinned revision `77e21249cf1cd57b96c0d68fb8745cb131bf4f3f`:
- `electron/preload.mjs`
- `electron/main.js`
- `electron/server.js`
- `src/core/settings.js`
- `src/core/account.js`
- `src/core/map-manager.js`

## Exposed Electron bridge

| Bridge | Desktop behavior | Android plan |
|---|---|---|
| `app.getVersion` | Electron app version | Return a port build version constant |
| `app.quit` | Quit desktop process | No-op or delegate to Android back handling |
| `app.openExternal` | Open external URL through Electron shell | Validate http/https and use browser navigation |
| `app.writeFile/readFile/saveMapFile/openMapFile` | Desktop filesystem and file picker | Disable editor-only file operations initially; add Android document picker only if editor support is required |
| `window.setDisplayMode` | Electron window modes | Use browser fullscreen where supported; otherwise no-op |
| `settings.get/set` | JSON file persistence | Existing settings module already has localStorage fallback |
| `account.get/set` | JSON file persistence | Existing account module already has localStorage fallback |
| `maps.list/read/download/remove` | Installed map index and files | Implement IndexedDB for metadata, JSON, and binary GLB data |
| `updater.check/download/install/onProgress` | Electron updater | Disable in Android build; use app-store/package update path later |

## Map storage gap

The browser fallback in `MapManager` stores JSON maps in localStorage. For GLB maps it currently only fetches the URL and retains metadata; it does not persist the binary file. The desktop path stores GLB bytes and serves them through the Electron static server under `/installed-maps/`.

An Android adapter must therefore:
1. Download and validate GLB bytes.
2. Store the binary Blob in IndexedDB with the map ID and metadata.
3. Expose a stable object URL or an explicit GLB loader URL to the world loader.
4. Revoke object URLs when maps are removed or the app session ends.
5. Keep map metadata and binary data consistent if an install is interrupted.

Do not report GLB map installation as supported until the world loader consumes the Android/browser URL path.

## Existing browser fallbacks

- Settings: localStorage is already implemented.
- Account profile: localStorage is already implemented.
- JSON map metadata/data: localStorage is already implemented.

These paths should be retained rather than replaced unnecessarily. The missing runtime work is primarily Electron API compatibility and persistent binary map handling.

## Mobile-specific requirements

- Android back button must pause/resume or return to menu safely; it must not close a match unexpectedly.
- Pause/resume and visibility changes must clear held virtual keys/buttons.
- Touch camera deltas must continue through the existing `Input.consumeMouse()` and `Player.handleMouse()` path.
- Test landscape orientation and safe-area insets on devices with gesture navigation.
- Start with a conservative mobile quality preset; performance targets require physical-device testing.
