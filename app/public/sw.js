// Service worker: la app y el índice funcionan sin conexión; fichas y tapas quedan en caché a medida que se ven.
// Rutas relativas: funciona igual en la raíz de un dominio o en una subcarpeta de GitHub Pages (/antes-de-morir/).
const V = "1.2.1-2026-12-24";
const SHELL = `adm-shell-${V}`, DATOS = `adm-fichas-${V}`, IMG = "adm-tapas-v1";
const BASE = new URL("./", self.location).href;
const ARCHIVOS = ["./", "index.html", "app.css", "app.js", "store.js", "firebase-config.js", "canon.json",
  "manifest.webmanifest", "fonts/inter-400.woff2", "fonts/inter-500.woff2", "icons/icon-192.png"].map(a => new URL(a, BASE).href);

self.addEventListener("install", e => { e.waitUntil(caches.open(SHELL).then(c => c.addAll(ARCHIVOS))); self.skipWaiting(); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => (k.startsWith("adm-shell-") && k !== SHELL) || (k.startsWith("adm-fichas-") && k !== DATOS)).map(k => caches.delete(k)))));
  self.clients.claim();
});
const guardar = (cache, req, r) => { if (r && (r.ok || r.type === "opaque")) caches.open(cache).then(c => c.put(req, r.clone())); return r; };

self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const u = new URL(req.url);
  // tapas de TIDAL: caché primero (no cambian), así se descargan una sola vez
  if (u.hostname === "resources.tidal.com") {
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(r2 => guardar(IMG, req, r2))));
    return;
  }
  if (!req.url.startsWith(BASE)) return;
  // fichas: caché primero (cambian solo con una versión nueva del canon, que usa otra caché)
  if (u.pathname.includes("/fichas/")) {
    e.respondWith(caches.match(req).then(r => r || fetch(req).then(r2 => guardar(DATOS, req, r2))));
    return;
  }
  // índice y HTML: red primero para recibir versiones nuevas; si no hay conexión, lo guardado
  if (u.pathname.endsWith("/canon.json") || req.mode === "navigate") {
    e.respondWith(fetch(req).then(r => guardar(SHELL, req, r)).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match(new URL("index.html", BASE).href))));
    return;
  }
  e.respondWith(caches.match(req).then(r => r || fetch(req)));
});
