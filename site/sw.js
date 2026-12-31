// Dexter offline cache. scripts/build_data.py rewrites V on every data build.
const V = 'dexter-f10-acf7a9d-d7b009d-107830a-40c24-icon3';
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'data/index.json', 'data/meta.json', 'data/moves.json', 'data/chains.json', 'data/avail.json', 'data/hm.json', 'data/npcs.json', 'data/items.json', 'data/text.json',
  ...[400, 500, 600, 700].map(w => `fonts/barlow-${w}.woff2`), ...[500, 600, 700].map(w => `fonts/barlow-condensed-${w}.woff2`)];
// A downloaded app (the page puts an 'offline-flag' entry in the cache once every file is saved) changes only when
// asked to: it opens from its saved page without asking the server, and a newer worker waits and leaves the saved
// files alone until the page's Update sends 'skip'. A copy that isn't downloaded takes a new worker at once and
// gets the newest page each time it opens.
const ROOT = new URL(self.registration.scope).pathname, OURS = /^(?:$|index\.html$|manifest\.webmanifest$|version\.txt$|(?:data|img|fonts|vendor|icons)\/)/;
const downloaded = () => caches.match('offline-flag').then(r => !!r);
let asked = false; // Update asked for this worker: it may clear the caches of the ones before it
self.addEventListener('install', e => {
  // with a download in place nothing is fetched here either: the new cache fills as the app is used after Update
  e.waitUntil(downloaded().then(d => d && !asked ? null : caches.open(V).then(c => c.addAll(CORE)).then(() => self.skipWaiting())));
});
const prune = () => caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k))));
self.addEventListener('activate', e => {
  // Taking over because the app was closed and opened again, with a download in place: the older cache stays, and
  // goes on being served (a cache search finds the oldest first), so nothing changes until Update.
  e.waitUntil(downloaded().then(d => d && !asked ? null : prune()).then(() => self.clients.claim()));
});
self.addEventListener('message', e => {
  if (e.data === 'skip') { asked = true; self.skipWaiting(); }
  if (e.data === 'prune') e.waitUntil(prune());
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Only the app's own files. Other sites share this address (a pack's page at /dexter-pack-…/): their pages are
  // not the app's page, and nothing of theirs belongs in its cache.
  if (!url.pathname.startsWith(ROOT) || !OURS.test(url.pathname.slice(ROOT.length))) return;
  const page = req.mode === 'navigate', net = () => fetch(req).then(r => {
    if (r.ok && (page || /\/(index\.html)?$/.test(url.pathname))) { const c = r.clone(); caches.open(V).then(x => { x.put('index.html', c); x.put('checked', new Response(String(Date.now()))); }); }
    return r;
  });
  // What the app asks for with cache: 'reload' (Update, Reset, the daily version check): the network, the cache when offline.
  if (req.cache === 'reload') { e.respondWith(net().catch(() => caches.match(req))); return; }
  // The page itself: the saved one when downloaded, otherwise the network first so updates arrive.
  if (page) { e.respondWith(downloaded().then(d => d ? caches.match('index.html').then(hit => hit || net()) : net().catch(() => caches.match('index.html')))); return; }
  // Data, sprites and fonts: cache first, then network (and keep a copy).
  e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req).then(r => {
    if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(req, c)); }
    return r;
  })));
});
