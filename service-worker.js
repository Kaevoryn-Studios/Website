const CACHE_NAME = "my-infinity-shell-v22";
const APP_SHELL = [
  "./",
  "./index.html",
  "./infinity-guest-app.html",
  "./infinity-backup-restore.html",
  "./infinity-notifications.html",
  "./infinity-ticket-wallet.html",
  "./infinity-account-center.html",
  "./infinity-auth.html",
  "./infinity-live-guide.html",
  "./infinity-vacation-hub.html",
  "./infinity-party-hub.html",
  "./infinity-navigation-hub.html",
  "./infinity-live-experience.html",
  "./infinity-live-park-companion.html",
  "./infinity-interactive-park-map.html",
  "./infinity-queue-center.html",
  "./infinity-dining-center.html",
  "./infinity-resort-experience.html",
  "./infinity-accessibility-center.html",
  "./infinity-guest-help-desk.html",
  "./infinity-operations-connection.html",
  "./site.css",
  "./manifest.webmanifest",
  "./infinity-app-icon.svg",
  "./infinity-pwa.js"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request)
        .then(response => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
          }
          return response;
        })
        .catch(async () => {
          const cached = await caches.match(request);
          return cached || caches.match("./infinity-guest-app.html");
        })
    );
    return;
  }

  event.respondWith(
    caches.match(request).then(cached => {
      if (cached) return cached;
      return fetch(request).then(response => {
        if (response && response.ok && response.type === "basic") {
          const copy = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(request, copy));
        }
        return response;
      });
    })
  );
});
