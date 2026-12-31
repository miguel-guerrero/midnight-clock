// Keeps the app usable offline. Change the number when you change any file in MEDIA or the icons.
const CACHE = 'midnight-3';
const FILES = ['./', 'manifest.webmanifest', 'icon-180.png', 'icon-512.png', 'backgrounds/default.jpg', 'backgrounds/UTC-05.jpg', 'backgrounds/UTC%2B01.jpg', 'backgrounds/UTC-08.jpg',
  'media/bell-hour.wav', 'media/bell-quarter.wav', 'media/cheer.mp3', 'media/clap.mp3', 'media/count-en.wav', 'media/fireworks.mp3', 'media/horns.mp3', 'media/wish-en.mp3', 'media/wish-es.mp3'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('midnight-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
const cached = r => caches.match(r, {ignoreSearch: true});
// The page itself: newest version when online, the saved copy if the network is slow or missing.
async function page(req) {
  const c = await caches.open(CACHE), saved = await c.match('./');
  const net = fetch(req).then(r => { if (r.ok) c.put('./', r.clone()); return r; });
  if (!saved) return net;
  return Promise.race([net.catch(() => saved), new Promise(r => setTimeout(r, 2500, saved))]);
}
// Background pictures can be added or replaced at any time: show the saved one at once and refresh it for next time.
async function picture(req) {
  const c = await caches.open(CACHE), saved = await c.match(req);
  const net = fetch(req, {cache: 'no-cache'}).then(r => { if (r.ok) c.put(req, r.clone()); return r; });
  if (!saved) return net;
  net.catch(() => {}); return saved;
}
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.searchParams.has('time')) return; // clock checks always use the network
  e.respondWith(e.request.mode === 'navigate' ? page(e.request) : u.pathname.includes('/backgrounds/') ? picture(e.request) : cached(e.request).then(r => r || fetch(e.request)));
});
