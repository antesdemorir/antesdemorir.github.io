// Build de publicación: data/canon.json (completo, versionado) →
//   public/canon.json        índice liviano: lo necesario para listas, filtros y búsqueda
//   public/fichas/<x>.json   fichas completas en 16 fragmentos (por el primer carácter del id), se cargan al abrir una ficha
// y sella la versión del canon en el service worker para que los teléfonos reciban la nueva.
import fs from "node:fs";

const canon = JSON.parse(fs.readFileSync("data/canon.json", "utf8"));
const LIVIANO = ["id", "rank", "rank_cupo", "cupo", "genero", "region", "artista", "compositor", "obra", "interpretes", "titulo", "anio", "pais", "consenso"];
const indice = [], frag = {};
for (const d of canon.discos) {
  const l = {};
  for (const k of LIVIANO) if (d[k] !== null && d[k] !== undefined) l[k] = d[k];
  l.consenso = Math.round(d.consenso * 1000) / 1000;
  const t = d.tidal || {};
  // tapa: solo el identificador de la imagen; la app arma la dirección en 320 o 640 px (ahorra ~40 % del índice)
  const img = /resources\.tidal\.com\/images\/(.+?)\/\d+x\d+\.jpg/.exec(t.cover || t.cover_s || "")?.[1];
  if (t.id && t.estado !== "❌") l.t = { id: t.id, i: img, e: t.estado === "⚠" ? "⚠" : undefined };
  if (d.texto) l.f = 1;              // tiene ficha escrita
  indice.push(l);
  const det = {};
  for (const k of ["subgenero", "idioma", "texto", "temas", "catalogo", "periodo", "anio_composicion", "anio_grabacion", "sello", "por_que",
                   "alternativas", "listas", "reemplaza_a", "duracion_min", "curaduria"]) if (d[k] !== null && d[k] !== undefined && d[k] !== false) det[k] = d[k];
  if (t.calidad) det.calidad = t.calidad;
  (frag[d.id[0]] ||= {})[d.id] = det;
}
fs.mkdirSync("public/fichas", { recursive: true });
for (const f of fs.readdirSync("public/fichas")) fs.unlinkSync("public/fichas/" + f);
for (const [k, v] of Object.entries(frag)) fs.writeFileSync(`public/fichas/${k}.json`, JSON.stringify(v));
fs.writeFileSync("public/canon.json", JSON.stringify({ meta: canon.meta, discos: indice }));
const ver = `${canon.meta.version}-${canon.meta.generado}`;
fs.writeFileSync("public/sw.js", fs.readFileSync("public/sw.js", "utf8").replace(/const V = ".*?";/, `const V = "${ver}";`));
const kb = f => (fs.statSync(f).size / 1024).toFixed(0) + " KB";
console.log(`canon ${canon.meta.version}: ${indice.length} discos · índice ${kb("public/canon.json")} · fichas en ${Object.keys(frag).length} fragmentos`);
