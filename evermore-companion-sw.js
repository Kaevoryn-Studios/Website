"use strict";
const CACHE_NAME = "evermore-companion-shell-v1";
const SHELL_URL = new URL("evermore-companion-preview.html", self.registration.scope).href;
const STYLE_URL = new URL("site.css", self.registration.scope).href;
const ICON_URL = new URL("evermore-app-icon.svg", self.registration.scope).href;

// This worker caches only public presentation assets. It must never cache
// authenticated pages, family records, uploads, API responses, or credentials.
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll([SHELL_URL, STYLE_URL, ICON_URL])));
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith("evermore-companion-shell-") && key !== CACHE_NAME).map(key => caches.delete(key))))
  );
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (url.href !== SHELL_URL && url.href !== STYLE_URL && url.href !== ICON_URL) return;
  if (url.href === SHELL_URL) {
    event.respondWith(fetch(request).then(response => {
      if (response.ok) caches.open(CACHE_NAME).then(cache => cache.put(request, response.clone()));
      return response;
    }).catch(async () => (await caches.match(request)) || Response.error()));
    return;
  }
  event.respondWith(caches.match(request).then(cached => cached || fetch(request)));
});
