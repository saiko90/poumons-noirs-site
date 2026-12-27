/* Écrase-Clopes hors ligne : garde la page du jeu et ce qu'il lui faut. Généré par build.py, ne pas modifier à la main. */
const CACHE = "ecrase-clopes-e526b4052f";
const PAGE = "/ecrase-clopes";
const FICHIERS = ["/ecrase-clopes", "/apple-touch-icon-v2.png", "/favicon-v2.png", "/fonts/courier-prime-latin-400-italic.woff2", "/fonts/courier-prime-latin-400-normal.woff2", "/fonts/courier-prime-latin-700-normal.woff2", "/fonts/stardos-stencil-latin-400-normal.woff2", "/fonts/stardos-stencil-latin-700-normal.woff2", "/img/icone-96-v2.webp", "/img/sergent/salut.webp", "/jeu.js?v=2", "/nouvelan.js?v=1", "/site.js?v=8", "/style.css?v=6"];

self.addEventListener("install", (ev) => {
  ev.waitUntil(caches.open(CACHE).then((c) => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (ev) => {
  ev.waitUntil(caches.keys()
    .then((cles) => Promise.all(cles.filter((k) => k.startsWith("ecrase-clopes-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (ev) => {
  const r = ev.request, url = new URL(r.url);
  if (r.method !== "GET" || url.origin !== location.origin) return;
  if (r.mode === "navigate") {
    // La page d'abord sur le réseau (toujours à jour), la copie gardée si on est hors ligne.
    ev.respondWith(fetch(r).then((rep) => {
      if (rep.ok && url.pathname === PAGE) { const copie = rep.clone(); caches.open(CACHE).then((c) => c.put(PAGE, copie)); }
      return rep;
    }).catch(() => caches.match(PAGE)));
    return;
  }
  // Le reste : la copie gardée d'abord ; les sons et images sont gardés au passage, pour la partie suivante.
  ev.respondWith(caches.match(r).then((deja) => deja || fetch(r).then((rep) => {
    if (rep.ok && /^\/(audio|img|fonts)\//.test(url.pathname)) { const copie = rep.clone(); caches.open(CACHE).then((c) => c.put(r, copie)); }
    return rep;
  })));
});
