/**
 * Browser/Capacitor runtime bridge for OpenNite.
 *
 * Install before settings/account/map managers initialize. Settings and account
 * intentionally use their existing localStorage fallbacks. GLB files are stored
 * as Blobs in IndexedDB and read directly by the world loader.
 */

const DB_NAME = 'opennite-mobile';
const DB_VERSION = 1;
const STORE = 'maps';

function openDatabase() {
  return new Promise((resolve, reject) => {
    if (!('indexedDB' in window)) {
      reject(new Error('IndexedDB is unavailable on this browser'));
      return;
    }
    const request = indexedDB.open(DB_NAME, DB_VERSION);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE)) db.createObjectStore(STORE, { keyPath: 'id' });
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error || new Error('Could not open map database'));
  });
}

async function storeRequest(mode, operation) {
  const db = await openDatabase();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE, mode);
      const request = operation(tx.objectStore(STORE));
      let result;
      if (request) {
        request.onsuccess = () => { result = request.result; };
        request.onerror = () => reject(request.error || new Error('Map database request failed'));
      }
      tx.oncomplete = () => resolve(result);
      tx.onerror = () => reject(tx.error || new Error('Map database transaction failed'));
      tx.onabort = () => reject(tx.error || new Error('Map database transaction aborted'));
    });
  } finally {
    db.close();
  }
}

const cleanId = (value) => String(value || '').replace(/[^a-zA-Z0-9_-]/g, '');
const metadata = (record) => ({
  id: record.id,
  name: record.name || record.id,
  type: record.type,
  file: record.file,
  version: record.version || 1,
  installedAt: record.installedAt,
});

async function listMaps() {
  const records = await storeRequest('readonly', (store) => store.getAll());
  return (records || []).map(metadata);
}

async function readMap(id) {
  const record = await storeRequest('readonly', (store) => store.get(cleanId(id)));
  if (!record) return null;
  return record.type === 'glb' ? metadata(record) : record.data;
}

async function downloadMap({ id, url, version = 1, binary = false } = {}) {
  const clean = cleanId(id);
  if (!clean || !/^https:\/\//i.test(String(url || ''))) throw new Error('Invalid map URL');
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Map download failed: HTTP ${response.status}`);

  const isGlb = !!binary || /\.glb(?:$|\?)/i.test(String(url));
  let record;
  if (isGlb) {
    const bytes = await response.arrayBuffer();
    const magic = new TextDecoder().decode(bytes.slice(0, 4));
    if (magic !== 'glTF') throw new Error('Downloaded file is not a valid GLB');
    record = {
      id: clean,
      name: clean,
      type: 'glb',
      file: `${clean}.glb`,
      version,
      installedAt: Date.now(),
      blob: new Blob([bytes], { type: 'model/gltf-binary' }),
    };
  } else {
    const data = await response.json();
    if (!data?.id || !data?.seed) throw new Error('Downloaded JSON is not a recognized OpenNite map');
    record = {
      id: clean,
      name: data.name || clean,
      type: 'json',
      file: `${clean}.json`,
      version: version || data.version || 1,
      installedAt: Date.now(),
      data,
    };
  }

  await storeRequest('readwrite', (store) => store.put(record));
  return record.type === 'glb' ? metadata(record) : record.data;
}

async function removeMap(id) {
  await storeRequest('readwrite', (store) => store.delete(cleanId(id)));
  return true;
}

async function readBinaryMap(file) {
  const records = await storeRequest('readonly', (store) => store.getAll());
  const record = (records || []).find((item) => item.type === 'glb' && item.file === file);
  return record?.blob || null;
}

function openExternal(url) {
  const value = String(url || '');
  if (!/^https?:\/\//i.test(value)) throw new Error('Only HTTP(S) links are allowed');
  window.open(value, '_blank', 'noopener,noreferrer');
}

export function installBrowserRuntime() {
  window.opennite = {
    app: {
      getVersion: async () => 'OpenNite Android port (development)',
      openExternal,
    },
    window: {
      setDisplayMode: async (mode) => {
        if (mode === 'fullscreen' && document.documentElement.requestFullscreen) {
          try { await document.documentElement.requestFullscreen(); } catch { /* browser may deny fullscreen */ }
        }
        return mode;
      },
    },
    maps: {
      list: listMaps,
      read: readMap,
      download: downloadMap,
      remove: removeMap,
      readBinary: readBinaryMap,
    },
  };
  return window.opennite;
}
