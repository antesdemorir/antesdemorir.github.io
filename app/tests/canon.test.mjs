// Fase 5 · tests automáticos sobre el canon versionado (data/canon.json)
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { baseTitle, norm } from "../scripts/match.mjs";

const { meta, discos } = JSON.parse(fs.readFileSync(new URL("../data/canon.json", import.meta.url)));
const CUPOS = { "Rock": 14, "Pop global": 7, "Soul/R&B": 6, "Hip-hop": 6, "Electrónica": 5, "Metal/punk": 4, "Jazz": 8, "Clásica": 10,
  "Blues/folk/country": 6, "Latinoamérica": 12, "Caribe": 3, "África": 5, "Medio Oriente y N. África": 2, "Asia del Sur": 2,
  "Asia del Este": 3, "Europa no anglosajona": 5, "Bandas sonoras": 2 };

test("tamaño del canon entre 1.000 y 1.500", () => assert.ok(discos.length >= 1000 && discos.length <= 1500));
test("ids únicos", () => assert.equal(new Set(discos.map(d => d.id)).size, discos.length));
test("sin duplicados por artista + título base", () => {
  const vistos = new Map(), dup = [];
  for (const d of discos) {
    const k = norm((d.artista || d.compositor || "").split(/[,&/]| and /)[0]) + "|" + baseTitle(d.titulo).replace(/ /g, "");
    if (vistos.has(k)) dup.push(`${d.titulo} ↔ ${vistos.get(k)}`); else vistos.set(k, d.titulo);
  }
  assert.deepEqual(dup, []);
});
test("cada disco tiene al menos una fuente y todas existen en meta.fuentes", () => {
  for (const d of discos) {
    assert.ok(d.listas.length >= 1, d.titulo);
    for (const l of d.listas) assert.ok(meta.fuentes[l.fuente], `${d.titulo}: fuente ${l.fuente}`);
  }
});
test("cupos dentro de ±1 punto del objetivo", () => {
  const n = discos.length, c = {};
  for (const d of discos) c[d.cupo] = (c[d.cupo] || 0) + 1;
  for (const [k, pct] of Object.entries(CUPOS)) assert.ok(Math.abs((c[k] || 0) / n * 100 - pct) <= 1, `${k}: ${c[k]}`);
});
test("Argentina ≥ 4 %", () => {
  const ar = discos.filter(d => d.pais === "AR" || /argentin/i.test(d.pais || "")).length;
  assert.ok(ar / discos.length >= 0.04, `Argentina ${ar}`);
});
test("máximo 5 discos por artista (8 obras por compositor en clásica)", () => {
  const c = {};
  for (const d of discos) { const k = d.cupo === "Clásica" ? "C:" + norm(d.compositor) : norm(d.artista); c[k] = (c[k] || 0) + 1; }
  const malos = Object.entries(c).filter(([k, v]) => v > (k.startsWith("C:") ? 8 : 5));
  assert.deepEqual(malos, []);
});
test("campos obligatorios", () => {
  for (const d of discos) {
    assert.ok(d.titulo && d.cupo && typeof d.consenso === "number" && d.rank && d.rank_cupo, d.id);
    if (d.cupo === "Clásica") assert.ok(d.compositor && d.obra && d.interpretes, d.titulo);
    else assert.ok(d.artista, d.titulo);
  }
});
test("fichas escritas: 2–3 líneas propias, 3 temas, textos no repetidos", () => {
  const con = discos.filter(d => d.texto);
  const textos = new Set();
  for (const d of con) {
    const pal = d.texto.split(/\s+/).length;
    assert.ok(pal >= 20 && pal <= 80, `${d.titulo}: ${pal} palabras`);
    assert.equal(d.temas?.length, 3, d.titulo);
    assert.ok(!textos.has(d.texto), "texto repetido: " + d.titulo); textos.add(d.texto);
    assert.ok(!/["“”]{1}[^"“”]{60,}["“”]{1}/.test(d.texto), "cita larga en " + d.titulo);
  }
});
test("TIDAL: todo disco resuelto tiene estado válido y link oficial", () => {
  for (const d of discos.filter(d => d.tidal?.estado && d.tidal.estado !== "pendiente")) {
    assert.ok(["✅", "⚠", "❌"].includes(d.tidal.estado), d.titulo);
    if (d.tidal.estado !== "❌") assert.match(d.tidal.url, /^https:\/\/tidal\.com\/album\/\d+$/);
  }
});
test("géneros de pantalla separados: ninguno cruzado y todos los discos asignados", () => {
  for (const g of meta.generos) assert.ok(!/[\/]/.test(g) || g === "Medio Oriente y N. África", `género cruzado: ${g}`);
  for (const d of discos) assert.ok(meta.generos.includes(d.genero), `${d.titulo}: ${d.genero}`);
});

test("pisos por género: Blues, Folk, Country, Soul, R&B, Metal y Punk con al menos 20; Funk 15", () => {
  const c = {}; for (const d of discos) c[d.genero] = (c[d.genero] || 0) + 1;
  for (const [g, n] of Object.entries({ Blues: 20, Folk: 20, Country: 20, Soul: 20, "R&B": 20, Funk: 15, Metal: 20, Punk: 20 }))
    assert.ok((c[g] || 0) >= n, `${g}: ${c[g]}`);
});
test("todo disco tiene región válida y al menos 30 % del canon es no anglosajón", () => {
  for (const d of discos) assert.ok(meta.regiones.includes(d.region), d.titulo);
  const no = discos.filter(d => d.region !== "Anglosajón").length;
  assert.ok(no / discos.length >= 0.30, `no anglosajón: ${no}`);
});
test("discos no clásicos con año", () => {
  const sin = discos.filter(d => d.cupo !== "Clásica" && !d.anio).map(d => d.titulo);
  assert.ok(sin.length <= 2, sin.join(", "));
});
