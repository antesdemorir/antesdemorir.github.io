// Fase 3 · Resolver el canon contra TIDAL (catálogo oficial, país AR).
// Normalmente corre en GitHub Actions (workflow «Buscar en TIDAL», con los Secrets del repositorio).
// También se puede correr a mano:  TIDAL_CLIENT_ID=... TIDAL_CLIENT_SECRET=... node scripts/tidal_resolver.mjs [--solo id1,id2]
// Lee  data/pool.json (canon + "casi entran"), y opcionalmente data/barcodes.json {id: "UPC"}.
// Escribe data/tidal_resueltos.json de forma incremental (punto de control cada 20 discos): se puede cortar y retomar.
import fs from "node:fs";
import { porBarcode, buscar } from "./tidal_api.mjs";
import { mejor, estado, isoMin, calidad, baseTitle, variantes, ALIAS, norm } from "./match.mjs";

const POOL = JSON.parse(fs.readFileSync("data/pool.json", "utf8"));
const BAR = fs.existsSync("data/barcodes.json") ? JSON.parse(fs.readFileSync("data/barcodes.json", "utf8")) : {};
const OUT = "data/tidal_resueltos.json";
const res = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, "utf8")) : {};
const args = process.argv.slice(2);
const solo = args.includes("--solo") ? new Set(args[args.indexOf("--solo") + 1].split(",")) : null;
const espera = ms => new Promise(r => setTimeout(r, ms));

// Consultas de búsqueda, de la más precisa a la más amplia (sin repetir)
function consultas(d) {
  const q = [];
  const sinPar = t => String(t || "").replace(/\(.*?\)|\[.*?\]/g, " ").replace(/\s+/g, " ").trim();
  if (d.cupo === "Clásica") {
    const inter = (d.interpretes || "").split(/[\/,]/).map(s => s.trim()).filter(Boolean);
    q.push(`${d.compositor} ${d.obra} ${inter.at(-1) || ""}`, `${d.obra} ${inter[0] || ""}`, `${d.compositor} ${d.obra}`, `${d.compositor} ${sinPar(d.obra)}`);
  } else {
    const t = sinPar(d.titulo), art = sinPar(d.artista).split(/\s*\/\s*|\s+&\s+(?:his|her|the)\b.*$/i)[0];
    q.push(`${d.artista} ${d.titulo}`, `${art} ${t}`, `${art} ${baseTitle(d.titulo)}`);
    for (const a of ALIAS[norm(d.artista)] || []) q.push(`${a} ${t}`);
    // nombres y títulos en su escritura original (hangul, árabe…)
    const o = [...String(d.artista).matchAll(/\((.*?)\)/g)].map(m => m[1]), ot = [...String(d.titulo).matchAll(/\((.*?)\)/g)].map(m => m[1]);
    if (o.length) q.push(`${o[0]} ${ot[0] || t}`);
    q.push(t);
  }
  return [...new Set(q.map(x => x.replace(/\s+/g, " ").trim()).filter(x => x.length > 1))];
}

let n = 0;
for (const d of POOL) {
  if (solo && !solo.has(d.id)) continue;
  // en la corrida completa se saltean los ya encontrados (✅); se reintentan los ⚠, ❌ y errores con las búsquedas mejoradas
  if (!solo && res[d.id] && res[d.id].estado === "✅") continue;
  try {
    let cands = [], via = "texto";
    if (BAR[d.id]) { cands = await porBarcode(BAR[d.id]); via = "barcode"; }
    for (const q of consultas(d)) {
      if (cands.length && via === "barcode") break;
      const r = await buscar(q, 12); cands.push(...r);
      const m = cands.length ? mejor(d, cands) : null;
      if (m && m.score >= 0.86) break;
      await espera(250);
    }
    const uniq = [...new Map(cands.map(c => [c.id, c])).values()];
    const m = uniq.length ? mejor(d, uniq) : null;
    if (!m) { res[d.id] = { estado: "❌", motivo: "sin resultados en TIDAL AR" }; }
    else {
      const c = m.c, sc = via === "barcode" ? Math.max(m.score, 0.95) : m.score;
      res[d.id] = { estado: estado(sc), score: sc, via, motivos: m.motivos, id: c.id, url: c.url, titulo_tidal: c.title,
        artistas_tidal: c.artists, fecha_tidal: c.releaseDate, cover: c.cover, cover_s: c.cover_s, calidad: calidad(c.mediaTags),
        temas: c.numberOfItems, duracion_min: isoMin(c.duration), disponible_ar: true,
        alternativas: uniq.filter(x => x.id !== c.id).slice(0, 3).map(x => ({ id: x.id, titulo: x.title, fecha: x.releaseDate })) };
    }
  } catch (e) {
    res[d.id] = { estado: "error", motivo: String(e.message || e) };
  }
  n++;
  process.stdout.write(`\r${n} · ${res[d.id].estado} ${d.artista || d.compositor} – ${d.titulo}`.padEnd(100).slice(0, 100));
  if (n % 20 === 0) fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  await espera(300);
}
fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
const c = Object.values(res).reduce((a, r) => (a[r.estado] = (a[r.estado] || 0) + 1, a), {});
console.log("\nlisto", c);
