/* NJ Mods — service worker: app abre até sem internet depois da primeira visita.
   Estratégia: navegação e versions.json sempre pela rede (pra atualização aparecer
   na hora); imagens e ícones pelo cache. Nunca guarda resposta com erro. */
const CACHE = "njmods-v51";
const SHELL = [
  "./",
  "index.html",
  "manifest.json",
  "privacy.html",
  "terms.html",
  "settings.html",
  "images/icon-192.png",
  "images/icon-512.png",
  "images/icon-maskable-512.png",
  "images/chastiefol-nj.jpg",
  "images/hacknd-curse.jpg",
  "images/mahoraga-roda-da-adaptacao.png",
  "images/manopla-do-infinito.png",
  "images/demon-vamp.jpg",
  "images/legendary-fight.jpg",
  "images/void-scythe.jpg",
  "images/heaven-spell.jpg",
  "images/aot-titans.jpg",
  "images/villager-news.jpg",
  "images/pacto-celestial.jpg",
  "images/demon-blood.jpg",
  "fonts/jersey-10.woff2",
  "images/varinha-magica.jpg",
  "images/hand-of-god.jpg",
  "images/divine-aegis.jpg"
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (e) => {
  if (e.data && e.data.type === "SKIP_WAITING") self.skipWaiting();
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;

  /* navegação e versions.json: rede primeiro, cache só se estiver offline */
  if (e.request.mode === "navigate" || url.pathname.endsWith("versions.json")) {
    e.respondWith(
      fetch(e.request)
        .then((r) => {
          if (r.ok) {
            const copy = r.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
          }
          return r;
        })
        .catch(() => caches.match(e.request).then((hit) => hit || caches.match("index.html")))
    );
    return;
  }

  /* resto (imagens, ícones): cache primeiro, rede pra completar */
  e.respondWith(
    caches.match(e.request).then(
      (hit) =>
        hit ||
        fetch(e.request).then((r) => {
          if (r.ok) {
            const copy = r.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
          }
          return r;
        })
    )
  );
});
