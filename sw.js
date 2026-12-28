const CACHE_NAME = "card-shop-sim-v5.2.2";
const ART_CACHE_NAME = "card-shop-sim-art-v2";
const ART_CACHE_MAX = 220;
const PRECACHE_URLS = [
  "./",
  "./index.html",
  "./sfx.js",
  "./manifest.webmanifest",
  "./icons/icon.svg",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-512.png",
  "./icons/apple-touch-icon.png",
  "./icons/powered-by-bgg-reversed-rgb.svg",
  "./data/sets_index.json",
  "./data/chase_index.json"
];

const OPTIONAL_PRECACHE_URLS = [
  "./data/boardgames.json",
  "./data/rpgs.json"
];

const NETWORK_FIRST_PATHS = [
  "/",
  "/index.html",
  "/sfx.js",
  "/manifest.webmanifest",
  "/data/sets_index.json",
  "/data/chase_index.json",
  "/data/boardgames.json",
  "/data/rpgs.json"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(async (cache) => {
      await cache.addAll(PRECACHE_URLS);
      await Promise.allSettled(OPTIONAL_PRECACHE_URLS.map((u) => cache.add(u)));
    })
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key.startsWith("card-shop-sim-") && key !== CACHE_NAME && key !== ART_CACHE_NAME)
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

function isCardArtRequest(url) {
  const h = url.hostname.toLowerCase();
  return (
    h === "cards.scryfall.io" ||
    h.endsWith(".scryfall.io") ||
    h === "assets.tcgdex.net" ||
    h === "cf.geekdo-images.com" ||
    h.endsWith(".geekdo-images.com")
  );
}

async function trimArtCache(cache, maxEntries) {
  const keys = await cache.keys();
  if (keys.length <= maxEntries) return;
  const excess = keys.slice(0, keys.length - maxEntries);
  await Promise.all(excess.map((req) => cache.delete(req)));
}

function isNetworkFirstRequest(request, url) {
  if (request.mode === "navigate") return true;
  const p = url.pathname;
  if (p.endsWith("/")) return true;
  if (p.includes("/data/sets/")) return true;
  return NETWORK_FIRST_PATHS.some((suffix) => p.endsWith(suffix));
}

function isCacheFirstRequest(url) {
  const p = url.pathname;
  return p.includes("/icons/");
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  const url = new URL(request.url);

  if (isCardArtRequest(url)) {
    event.respondWith(
      caches.open(ART_CACHE_NAME).then(async (cache) => {
        const cacheKey = request.url;
        const cached = await cache.match(cacheKey);
        if (cached) {
          // Refresh recency in background so the cap retains the ~220 most recently viewed cards & tabletop covers
          const touchCopy = cached.clone();
          event.waitUntil(
            cache.delete(cacheKey)
              .then(() => cache.put(cacheKey, touchCopy))
              .then(() => trimArtCache(cache, ART_CACHE_MAX))
              .catch(() => {})
          );
          return cached;
        }
        try {
          const response = await fetch(request);
          if (response && (response.ok || response.type === "opaque")) {
            const copy = response.clone();
            event.waitUntil(
              cache.put(cacheKey, copy)
                .then(() => trimArtCache(cache, ART_CACHE_MAX))
                .catch(() => {})
            );
          }
          return response;
        } catch (err) {
          return Response.error();
        }
      }).catch(() => fetch(request).catch(() => Response.error()))
    );
    return;
  }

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
