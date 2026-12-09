// Offline: the app and the last model stay readable. Network first, so a running server always wins.
const CACHE = 'runbooks-v35';
const SHELL = ['/', '/model', '/app/app.css', '/app/main.js', '/app/store.js', '/app/map.js', '/app/inspector.js', '/app/blocks.js', '/app/context.js', '/context', '/app/behaviors.js', '/app/layer.js', '/app/panel.js', '/app/tour.js', '/app/palette.js', '/app/direct.js', '/app/live.js', '/app/paint.js', '/app/tidy.js', '/app/review.js', '/app/agent.js', '/comments', '/behaviors', '/app/manifest.webmanifest', '/app/icon.svg', '/blockly/blockly_compressed.js', '/blockly/msg_en.js'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || url.pathname === '/events') return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(url.pathname, copy)); }
    return r;
  }).catch(async () => {
    const hit = await caches.match(url.pathname);
    if (!hit) return Response.error();
    const headers = new Headers(hit.headers);
    headers.set('x-from-cache', '1');
    return new Response(await hit.blob(), { headers });
  }));
});
