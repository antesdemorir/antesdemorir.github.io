import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { aplanar } from "../scripts/tidal_api.mjs";

const doc = { data: [{ id: "123", type: "albums", attributes: { title: "Artaud", albumType: "ALBUM", releaseDate: "1973-10-01", numberOfItems: 9, duration: "PT37M10S", mediaTags: ["LOSSLESS"], barcodeId: "0000" },
  relationships: { artists: { data: [{ id: "9", type: "artists" }] }, coverArt: { data: [{ id: "c1", type: "artworks" }] } } }],
  included: [{ id: "9", type: "artists", attributes: { name: "Pescado Rabioso" } },
    { id: "c1", type: "artworks", attributes: { files: [{ href: "https://resources.tidal.com/a/320.jpg", meta: { width: 320, height: 320 } }, { href: "https://resources.tidal.com/a/1280.jpg", meta: { width: 1280, height: 1280 } }, { href: "https://resources.tidal.com/a/640.jpg", meta: { width: 640, height: 640 } }] } }] };

test("aplanar JSON:API → álbum con artista, tapa grande ≥640, tapa chica ≥300 y link", () => {
  const [a] = aplanar(doc);
  assert.equal(a.artists[0], "Pescado Rabioso");
  assert.equal(a.cover, "https://resources.tidal.com/a/640.jpg");
  assert.equal(a.cover_s, "https://resources.tidal.com/a/320.jpg");
  assert.equal(a.url, "https://tidal.com/album/123");
});
test("la clave de TIDAL no está en nada de lo que se publica", () => {
  const pub = new URL("../public/", import.meta.url);
  const todos = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? todos(new URL(e.name + "/", d)) : [new URL(e.name, d)]);
  for (const f of todos(pub).filter(u => /\.(js|html|json|webmanifest)$/.test(u.pathname))) {
    const t = fs.readFileSync(f, "utf8");
    assert.ok(!/TIDAL_CLIENT|client_secret|auth\.tidal\.com|openapi\.tidal\.com/i.test(t), "aparece en " + f.pathname);
  }
});
test("el buscador lee las credenciales solo del entorno", () => {
  const t = fs.readFileSync(new URL("../scripts/tidal_api.mjs", import.meta.url), "utf8");
  assert.ok(/process\.env\.TIDAL_CLIENT_ID/.test(t) && /process\.env\.TIDAL_CLIENT_SECRET/.test(t));
  assert.ok(!/["'][A-Za-z0-9]{16,}["']/.test(t.replace(/https?:\/\/\S+/g, "")), "no debe haber claves escritas en el código");
});
test("índice liviano + 16 fragmentos de fichas cubren el canon completo", () => {
  const c = JSON.parse(fs.readFileSync(new URL("../data/canon.json", import.meta.url)));
  const idx = JSON.parse(fs.readFileSync(new URL("../public/canon.json", import.meta.url)));
  assert.equal(idx.discos.length, c.discos.length);
  assert.ok(fs.statSync(new URL("../public/canon.json", import.meta.url)).size < 0.45 * fs.statSync(new URL("../data/canon.json", import.meta.url)).size);
  let n = 0; for (const k of "0123456789abcdef") { const f = JSON.parse(fs.readFileSync(new URL(`../public/fichas/${k}.json`, import.meta.url))); n += Object.keys(f).length; }
  assert.equal(n, c.discos.length);
  for (const d of idx.discos) assert.ok(!("texto" in d) && !("listas" in d), "el índice no lleva textos ni listas");
});
test("service worker y manifest con rutas relativas (sirve en una subcarpeta de GitHub Pages)", () => {
  const sw = fs.readFileSync(new URL("../public/sw.js", import.meta.url), "utf8");
  const mf = JSON.parse(fs.readFileSync(new URL("../public/manifest.webmanifest", import.meta.url)));
  assert.ok(!/["']\/(?!\/)[a-z]/i.test(sw.split("const ARCHIVOS")[1].split(";")[0]));
  assert.equal(mf.start_url.startsWith("./"), true);
  assert.ok(mf.icons.every(i => !i.src.startsWith("/")));
});

test("uso personal: la página pide no ser indexada y no filtra su dirección", () => {
  const h = fs.readFileSync(new URL("../public/index.html", import.meta.url), "utf8");
  assert.match(h, /<meta name="robots" content="noindex, nofollow/);
  assert.match(h, /<meta name="referrer" content="no-referrer">/);
  assert.ok(!/<meta name="description"/.test(h), "sin descripción para buscadores");
});
