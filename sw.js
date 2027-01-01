/* NJ Mods, service worker: o app abre até sem internet depois da primeira visita.
   Páginas, js, css e versions.json: sempre a rede primeiro, então mod novo aparece na hora.
   Imagens e fontes: cache primeiro. Trocou uma imagem mantendo o nome? Aumenta o número do CACHE. */
const CACHE = "njmods-v78";
const SHELL = ["./", "index.html", "settings.html", "privacy.html", "terms.html", "manifest.json", "css/site.css",
  "js/mods.js", "js/esculturas.js", "js/mundo.js", "js/caneta.js", "js/download.js", "js/app.js", "fontes/bungee.woff2", "fontes/rubik.woff2", "fontes/patrick.woff2", "versions.json", "images/icon-192.png"];

self.addEventListener("install", (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    await c.addAll(SHELL.map((u) => new Request(u, { cache: "reload" })));
    /* as artes saem da lista de mods; se uma falhar, o app instala mesmo assim */
    const txt = await (await c.match("js/mods.js")).text();
    const ids = [...txt.matchAll(/^ {2}([a-z]+): \{/gm)].map((m) => m[1]);
    await Promise.allSettled(ids.flatMap((id) => [`images/mods/${id}.webp`, `images/mods/${id}-q.webp`]).map((u) => c.add(u)));
    await self.skipWaiting();
  })());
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
  if (url.pathname.endsWith(".mcaddon")) return; /* mod baixado não ocupa espaço no cache do app */

  /* páginas, código e versões: rede primeiro, cache só se estiver offline */
  if (e.request.mode === "navigate" || /\.(js|css|json|html)$/.test(url.pathname)) {
    e.respondWith(
      fetch(e.request, { cache: "no-cache" })
        .then((r) => {
          if (r.ok) {
            const copy = r.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
          }
          return r;
        })
        .catch(() => caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || (e.request.mode === "navigate" ? caches.match("index.html") : Response.error())))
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
