const CACHE_NAME = "card-shop-sim-v5.0";
const PRECACHE_URLS = [
  "./",
  "./index.html",
  "./styles.css",
  "./ui-assets.js",
  "./manifest.webmanifest",
  "./icons/icon.svg",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./data/sets_index.json",
  "./data/chase_index.json",
  "./data/boardgames.json",
  "./data/rpgs.json"
];

const NETWORK_FIRST_PATHS = [
  "/",
  "/index.html",
  "/styles.css",
  "/ui-assets.js",
  "/manifest.webmanifest",
  "/data/sets_index.json",
  "/data/chase_index.json",
  "/data/boardgames.json",
  "/data/rpgs.json"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS))
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key.startsWith("card-shop-sim-") && key !== CACHE_NAME)
          .map((key) => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

function isNetworkFirstRequest(request, url) {
  if (request.mode === "navigate") return true;
  const p = url.pathname;
  if (p.endsWith("/")) return true;
  return NETWORK_FIRST_PATHS.some((suffix) => p.endsWith(suffix));
}

function isCacheFirstRequest(url) {
  const p = url.pathname;
  return p.includes("/data/sets/") || p.includes("/icons/");
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (isNetworkFirstRequest(request, url)) {
    event.respondWith(
      fetch(request, { cache: "no-cache" })
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() =>
          caches.match(request, { ignoreSearch: true }).then((cached) => {
            if (cached) return cached;
            if (request.mode === "navigate") {
              return caches.match("./index.html", { ignoreSearch: true });
            }
            return Response.error();
          })
        )
    );
    return;
  }

  if (isCacheFirstRequest(url)) {
    event.respondWith(
      caches.match(request, { ignoreSearch: true }).then((cached) => {
        if (cached) return cached;
        return fetch(request).then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        });
      })
    );
    return;
  }

  event.respondWith(
    caches.match(request, { ignoreSearch: true }).then((cached) => {
      const networkFetch = fetch(request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => cached || Response.error());
      return cached || networkFetch;
    })
  );
});
