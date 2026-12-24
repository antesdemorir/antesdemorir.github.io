// Puntuación de coincidencia canon ↔ TIDAL. Módulo puro (sin red) para poder testearlo.
export function norm(s = "") {
  return s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase()
    .replace(/&/g, " and ").replace(/\b(the|el|la|los|las|le|les)\b/g, " ")
    .replace(/[^a-z0-9]+/g, " ").trim();
}
const NOISE = /\b(remaster(ed)?|deluxe|expanded|anniversary|edition|version|bonus|mono|stereo|live|edit|\d{4} mix|legacy|collector'?s|super)\b/;

export function baseTitle(t = "") {
  return norm(t.replace(/\(.*?\)|\[.*?\]/g, " ").split(/\s[-–:]\s/)[0].split("/")[0]);
}
function bigrams(s) { const b = new Set(); for (let i = 0; i < s.length - 1; i++) b.add(s.slice(i, i + 2)); return b; }
export function sim(a, b) {
  a = a.replace(/ /g, ""); b = b.replace(/ /g, "");
  if (!a || !b) return 0; if (a === b) return 1;
  const A = bigrams(a), B = bigrams(b); let n = 0; for (const x of A) if (B.has(x)) n++;
  return (2 * n) / (A.size + B.size || 1);
}

/**
 * @param canon {titulo, artista|interpretes|compositor, anio, cupo}
 * @param cand  {title, version, artists:[names], releaseDate, albumType, numberOfItems}
 * @returns {score 0..1, motivos:[]}
 */
// Nombres con los que un artista figura en TIDAL distinto que en las listas
export const ALIAS = {
  "umm kulthum": ["oum kalthoum", "om kalthoum", "oum kalsoum", "umm kulthum"],
  "terence trent d arby": ["sananda maitreya"],
  "koffi olomide": ["koffi olomide"],
  "captain beefheart and his magic band": ["captain beefheart"],
  "john lennon plastic ono band": ["john lennon", "plastic ono band"],
};
// variantes de un nombre: completo, sin lo que va entre paréntesis, cada parte separada por / , y "& His …"
export function variantes(nombre = "") {
  const out = new Set();
  const add = x => { const n = norm(x); if (n) out.add(n); };
  add(nombre);
  const sinPar = nombre.replace(/\(.*?\)/g, " ");
  add(sinPar);
  for (const p of sinPar.split(/\s*[\/,;]\s*|\s+(?:&|and|y|with|feat\.?)\s+(?:his|her|the|su|sus)\b.*$/i)) add(p);
  for (const p of nombre.match(/\((.*?)\)/g) || []) out.add(p.slice(1, -1).trim());   // nombre en su escritura original (hangul, árabe…)
  for (const v of [...out]) for (const a of ALIAS[v] || []) out.add(a);
  return [...out];
}

export function score(canon, cand) {
  const motivos = [];
  // título: se compara con el título de TIDAL completo y con cada parte si TIDAL junta dos discos ("A / B")
  const tC = baseTitle(canon.titulo);
  const partesT = [cand.title, ...String(cand.title || "").split(/\s+\/\s+/)].map(baseTitle).filter(Boolean);
  let st = 0, porParte = false;
  partesT.forEach((tT, i) => {
    let x = sim(tC, tT);
    if (tT && tC && (tT.includes(tC) || tC.includes(tT))) x = Math.max(x, 0.9);
    if (x > st) { st = x; porParte = i > 0 && partesT.length > 2; }
  });
  // título en escritura original entre paréntesis («Long Long Road (멀고 먼 길)»): comparación literal
  for (const p of String(canon.titulo || "").match(/\((.*?)\)/g) || []) {
    const o = p.slice(1, -1).trim();
    if (o && !/^[\x00-\x7F]+$/.test(o) && String(cand.title || "").includes(o)) st = Math.max(st, 0.95);
  }
  const who = canon.cupo === "Clásica" ? `${canon.interpretes || ""} / ${canon.compositor || ""}` : canon.artista || "";
  const vs = variantes(who), crudos = (cand.artists || []), arts = crudos.map(norm);
  let sa = 0;
  for (const wN of vs) for (const a of arts) {
    sa = Math.max(sa, sim(a, wN), wN.includes(a) && a.length > 3 ? 0.95 : 0, a.includes(wN) && wN.length > 3 ? 0.95 : 0);
  }
  // nombres en escritura no latina (김민기, أم كلثوم…): comparación literal
  for (const v of vs) if (!/^[a-z0-9 ]+$/.test(v) && crudos.some(c => c.includes(v) || v.includes(c) && c.length > 1)) sa = Math.max(sa, 0.95);
  if (/^various/.test(norm(who)) && arts.some(a => /various/.test(a))) sa = 1;
  let s = canon.cupo === "Clásica" ? 0.55 * st + 0.45 * sa : 0.6 * st + 0.4 * sa;
  const yT = parseInt((cand.releaseDate || "").slice(0, 4)), yC = canon.anio;
  let anioExacto = false;
  if (yC && yT) {
    const d = yT - yC;
    if (d === 0) { s += 0.05; anioExacto = true; motivos.push("año exacto"); }
    else if (d > 1) motivos.push(`reedición ${yT}`);
  }
  const extra = `${cand.title} ${cand.version || ""}`.toLowerCase();
  if (NOISE.test(extra) && !NOISE.test((canon.titulo || "").toLowerCase())) { s -= 0.04; motivos.push("versión ampliada/remaster"); }
  if (cand.albumType && cand.albumType !== "ALBUM") { s -= 0.15; motivos.push(cand.albumType); }
  if (/greatest hits|best of|essential|collection|lo mejor/.test(extra) && !/greatest|best|essential|collection|mejor/.test((canon.titulo || "").toLowerCase())) { s -= 0.25; motivos.push("recopilatorio"); }
  // mismo título exacto y mismo año aunque el artista figure con otro nombre: es casi seguro el disco → "a revisar", no "no está"
  if (st >= 0.95 && anioExacto && sa < 0.6) { s = Math.max(s, UMBRAL_DUDA + 0.02); motivos.push("artista con otro nombre"); }
  // TIDAL lo tiene dentro de un "2 en 1": sirve, pero se marca para revisar
  if (porParte && st >= 0.9 && sa >= 0.8) { s = Math.min(Math.max(s, UMBRAL_DUDA + 0.05), UMBRAL_OK - 0.01); motivos.push("incluido en un 2 en 1"); }
  if (st < 0.6) motivos.push("título distinto");
  if (sa < 0.6) motivos.push("artista distinto");
  // "bruto" sin tope: así, entre dos candidatos perfectos, gana la edición original y no la ampliada/remaster
  return { score: Math.max(0, Math.min(1, +s.toFixed(3))), bruto: +s.toFixed(3), motivos };
}

export const UMBRAL_OK = 0.86, UMBRAL_DUDA = 0.62;
export function estado(sc, disponibleAR = true) {
  if (!disponibleAR) return "❌";
  return sc >= UMBRAL_OK ? "✅" : sc >= UMBRAL_DUDA ? "⚠" : "❌";
}

// elige el mejor candidato: primero la edición original (sin "deluxe", "legacy", "remaster"…), después el puntaje,
// y ante empate cercano el lanzamiento más antiguo
const ampliada = x => x.motivos.includes("versión ampliada/remaster");
export function mejor(canon, cands) {
  const r = cands.map(c => ({ c, ...score(canon, c) }))
    .sort((a, b) => b.bruto - a.bruto || (a.c.releaseDate || "9").localeCompare(b.c.releaseDate || "9"));
  if (!r.length) return null;
  const original = r.find(x => !ampliada(x) && x.score >= UMBRAL_OK && x.score >= r[0].score - 0.06);
  if (original) return original;
  if (r.length > 1 && r[0].bruto - r[1].bruto < 0.03) {
    return r.slice(0, 3).filter(x => x.bruto >= r[0].bruto - 0.03)
      .sort((a, b) => (a.c.releaseDate || "9").localeCompare(b.c.releaseDate || "9"))[0];
  }
  return r[0];
}

// "PT43M12S" → 43.2
export function isoMin(d = "") {
  const m = /P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) || [];
  return +(((+m[1] || 0) * 1440 + (+m[2] || 0) * 60 + (+m[3] || 0) + (+m[4] || 0) / 60).toFixed(1));
}
export function calidad(tags = []) {
  return tags.includes("HIRES_LOSSLESS") ? "Hi-Res" : tags.includes("LOSSLESS") ? "Lossless" : tags.length ? tags[0] : "Estándar";
}
