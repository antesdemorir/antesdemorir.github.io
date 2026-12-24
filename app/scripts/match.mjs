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
export function score(canon, cand) {
  const motivos = [];
  const tC = baseTitle(canon.titulo), tT = baseTitle(cand.title);
  let st = sim(tC, tT);
  if (tT.includes(tC) || tC.includes(tT)) st = Math.max(st, 0.9);
  const who = canon.cupo === "Clásica" ? `${canon.interpretes || ""} ${canon.compositor || ""}` : canon.artista || "";
  const wN = norm(who), arts = (cand.artists || []).map(norm);
  let sa = Math.max(0, ...arts.map(a => Math.max(sim(a, wN), wN.includes(a) && a.length > 3 ? 0.95 : 0, a.includes(wN) && wN.length > 3 ? 0.95 : 0)));
  if (/^various/.test(wN) && arts.some(a => /various/.test(a))) sa = 1;
  let s = canon.cupo === "Clásica" ? 0.55 * st + 0.45 * sa : 0.6 * st + 0.4 * sa;
  const yT = parseInt((cand.releaseDate || "").slice(0, 4)), yC = canon.anio;
  if (yC && yT) {
    const d = yT - yC;
    if (d === 0) { s += 0.05; motivos.push("año exacto"); }
    else if (d > 1) motivos.push(`reedición ${yT}`);
  }
  const extra = `${cand.title} ${cand.version || ""}`.toLowerCase();
  if (NOISE.test(extra) && !NOISE.test((canon.titulo || "").toLowerCase())) { s -= 0.04; motivos.push("versión ampliada/remaster"); }
  if (cand.albumType && cand.albumType !== "ALBUM") { s -= 0.15; motivos.push(cand.albumType); }
  if (/greatest hits|best of|essential|collection|lo mejor/.test(extra) && !/greatest|best|essential|collection|mejor/.test((canon.titulo || "").toLowerCase())) { s -= 0.25; motivos.push("recopilatorio"); }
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
