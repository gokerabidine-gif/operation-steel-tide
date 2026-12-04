#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM="$ROOT/upstream"
ADAPTER="$ROOT/adapters/touch-controls.js"
RUNTIME="$ROOT/adapters/browser-runtime.js"

if [[ ! -f "$UPSTREAM/package.json" || ! -f "$UPSTREAM/src/main.js" || ! -f "$UPSTREAM/src/game/world.js" ]]; then
  echo "OpenNite upstream submodule is missing. Clone with: git submodule update --init --recursive"
  exit 1
fi

mkdir -p "$UPSTREAM/src/adapters"
cp "$ADAPTER" "$UPSTREAM/src/adapters/touch-controls.js"
cp "$RUNTIME" "$UPSTREAM/src/adapters/browser-runtime.js"

python3 - "$UPSTREAM/src/main.js" "$UPSTREAM/src/game/world.js" <<'PY'
from pathlib import Path
import sys

main_path, world_path = map(Path, sys.argv[1:3])
main = main_path.read_text(encoding="utf-8")
world = world_path.read_text(encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0 and new in source:
        return source
    if count != 1:
        raise SystemExit(f"Expected exactly one match for {label}; found {count}")
    return source.replace(old, new, 1)

main = replace_once(
    main,
    "import { Input } from './core/input.js';\n",
    "import { Input } from './core/input.js';\nimport { installTouchControls } from './adapters/touch-controls.js';\nimport { installBrowserRuntime } from './adapters/browser-runtime.js';\n",
    "input imports",
)
main = replace_once(
    main,
    "  async init() {\n    this.setLoading(8, 'Cargando configuración...');",
    "  async init() {\n    installBrowserRuntime();\n    this.setLoading(8, 'Cargando configuración...');",
    "browser runtime initialization",
)
main = replace_once(
    main,
    "    this.input = new Input(this.canvas);\n    this.ui = new UI",
    "    this.input = new Input(this.canvas);\n    this.touchControls = installTouchControls(this.input, document.body);\n    this.ui = new UI",
    "touch overlay initialization",
)
main = replace_once(
    main,
    "        difficulty: settings.get('botDifficulty'),\n      });\n      this.hideLoading();",
    "        difficulty: settings.get('botDifficulty'),\n      });\n      this.touchControls?.setEnabled(true);\n      this.hideLoading();",
    "match touch activation",
)
main = replace_once(
    main,
    "        difficulty: 'easy',\n      });\n      this.hideLoading();",
    "        difficulty: 'easy',\n      });\n      this.touchControls?.setEnabled(true);\n      this.hideLoading();",
    "training touch activation",
)
main = replace_once(
    main,
    "    this.game.setPaused(true);\n    this.ui.showPause();",
    "    this.touchControls?.setEnabled(false);\n    this.game.setPaused(true);\n    this.ui.showPause();",
    "pause touch deactivation",
)
main = replace_once(
    main,
    "    this.game.resume();\n  }",
    "    this.game.resume();\n    this.touchControls?.setEnabled(true);\n  }",
    "resume touch activation",
)
main = replace_once(
    main,
    "  returnToMenu() {\n    this.game.disposeMatch();",
    "  returnToMenu() {\n    this.touchControls?.setEnabled(false);\n    this.game.disposeMatch();",
    "menu touch deactivation",
)
main = replace_once(
    main,
    "  onMatchEnd(result) {\n    if (this.game) this.game.paused = true;",
    "  onMatchEnd(result) {\n    this.touchControls?.setEnabled(false);\n    if (this.game) this.game.paused = true;",
    "end-match touch deactivation",
)

old_loader = """    const res = (await tryFetch(installedUrl, true)) || (await tryFetch(bundledUrl));
    if (!res) throw new Error(`No se pudo descargar el mapa ${this.file}`);

    const buffer = await res.arrayBuffer();"""
new_loader = """    const storedBlob = await window.opennite?.maps?.readBinary?.(this.file);
    const res = storedBlob ? null : (await tryFetch(installedUrl, true)) || (await tryFetch(bundledUrl));
    if (!storedBlob && !res) throw new Error(`No se pudo descargar el mapa ${this.file}`);

    const buffer = storedBlob ? await storedBlob.arrayBuffer() : await res.arrayBuffer();"""
world = replace_once(world, old_loader, new_loader, "IndexedDB GLB loader")

# Preserve GLB map metadata: normalizeMapData intentionally converts JSON maps
# and drops desktop-only fields such as type/file. A GLB must bypass normalization.
map_path = main_path.parent / "core" / "map-manager.js"
map_manager = map_path.read_text(encoding="utf-8")
map_manager = replace_once(
    map_manager,
    "    if (installed && (!bundledVersion || installedVersion >= bundledVersion)) return normalizeMapData(installed);",
    "    if (installed && (!bundledVersion || installedVersion >= bundledVersion)) {\n      return installed.type === 'glb' ? { ...installed, type: 'glb' } : normalizeMapData(installed);\n    }",
    "installed GLB map preservation",
)
map_manager = replace_once(
    map_manager,
    "    if (installed) return normalizeMapData(installed);\n    throw new Error(`Mapa \"\u0024{id}\" no encontrado`);",
    "    if (entry?.type === 'glb') return { ...entry, type: 'glb' };\n    if (installed) return installed.type === 'glb' ? { ...installed, type: 'glb' } : normalizeMapData(installed);\n    throw new Error(`Mapa \"\u0024{id}\" no encontrado`);",
    "bundled GLB map preservation",
)
map_manager = replace_once(
    map_manager,
    "          id, name: data.name || id, description: data.description || 'Mapa descargado',\n          file: `${id}.json`, size: data.size || 4096, theme: data.theme || 'temperate',",
    "          id, name: data.name || id, description: data.description || 'Mapa descargado',\n          type: data.type, file: data.file || `${id}.json`, scale: data.scale || 1, size: data.size || 4096, theme: data.theme || 'temperate',",
    "installed map catalog metadata",
)
main_path.write_text(main, encoding="utf-8")
world_path.write_text(world, encoding="utf-8")
map_path.write_text(map_manager, encoding="utf-8")
print("OpenNite browser runtime, touch controls, and GLB map metadata integrated.")
PY

echo "OpenNite source adapters prepared."
echo "This is source integration only; Android runtime and APK build are not complete."
