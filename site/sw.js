// Dexter offline cache. scripts/build_data.py rewrites V on every data build.
const V = 'dexter-f10-acf7a9d-d7b009d-107830a-40c24';
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'data/index.json', 'data/meta.json', 'data/moves.json', 'data/chains.json', 'data/avail.json', 'data/hm.json', 'data/npcs.json', 'data/items.json', 'data/text.json',
  ...[400, 500, 600, 700].map(w => `fonts/barlow-${w}.woff2`), ...[500, 600, 700].map(w => `fonts/barlow-condensed-${w}.woff2`)];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // The page itself, and anything the app asks for with cache: 'reload' (its Update and Reset
  // buttons): network first so updates arrive, cache when offline.
  const page = req.mode === 'navigate';
  if (page || req.cache === 'reload') {
    e.respondWith(fetch(req).then(r => {
      if (r.ok && (page || /\/(index\.html)?$/.test(url.pathname))) { const c = r.clone(); caches.open(V).then(x => x.put('index.html', c)); }
      return r;
    }).catch(() => caches.match(page ? 'index.html' : req)));
    return;
  }
  // Data, sprites and fonts: cache first, then network (and keep a copy).
  e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req).then(r => {
    if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(req, c)); }
    return r;
  })));
});
