'use strict';
const CACHE = 'treknow-offline-v1';
const OFFLINE = '/offline.html';
const SAFE_ASSETS = [OFFLINE, '/static/pwa/icon-192.png', '/static/pwa/icon-512.png',
                     '/static/pwa/icon-maskable-512.png', '/static/pwa/apple-touch-icon.png'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache =>
    cache.addAll(SAFE_ASSETS.map(path => new Request(path, {credentials: 'omit', cache: 'reload'})))
  ).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(key => key.startsWith('treknow-offline-') && key !== CACHE).map(key => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin) return;
  if (request.mode === 'navigate') {
    // Never store server-rendered pages, cookies, CSRF tokens or private records.
    event.respondWith(fetch(request, {cache: 'no-store'}).catch(async () => {
      const cache = await caches.open(CACHE);
      const fallback = await cache.match(OFFLINE);
      return new Response(fallback ? await fallback.text() : 'TrekNow requires an internet connection.',
        {status: 503, headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'}});
    }));
  } else if (SAFE_ASSETS.includes(url.pathname) && !url.search) {
    event.respondWith(caches.open(CACHE).then(async cache =>
      (await cache.match(url.pathname)) || fetch(request)));
  }
  // Every other request, including all writes and APIs, stays network-only.
});
