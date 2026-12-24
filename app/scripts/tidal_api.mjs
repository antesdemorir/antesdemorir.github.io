// Cliente mínimo y de solo lectura del catálogo oficial de TIDAL (openapi.tidal.com/v2).
// Lo usa SOLO el buscador (scripts/tidal_resolver.mjs), que corre en GitHub Actions o en tu computadora.
// Las credenciales llegan por variables de entorno (TIDAL_CLIENT_ID / TIDAL_CLIENT_SECRET, desde los Secrets de GitHub).
// La app publicada nunca habla con esta API ni conoce la clave: solo muestra los IDs, enlaces y tapas ya resueltos.
const API = "https://openapi.tidal.com/v2";
const TOKEN_URL = "https://auth.tidal.com/v1/oauth2/token";
const COUNTRY = process.env.TIDAL_COUNTRY || "AR";
let tok = null, exp = 0;

async function token() {
  if (tok && Date.now() < exp - 60_000) return tok;
  const id = process.env.TIDAL_CLIENT_ID, sec = process.env.TIDAL_CLIENT_SECRET;
  if (!id || !sec) throw new Error("faltan credenciales en el servidor");
  const r = await fetch(TOKEN_URL, {
    method: "POST",
    headers: { Authorization: "Basic " + Buffer.from(`${id}:${sec}`).toString("base64"), "Content-Type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials",
  });
  if (!r.ok) throw new Error("token " + r.status);
  const j = await r.json(); tok = j.access_token; exp = Date.now() + (j.expires_in || 3600) * 1000;
  return tok;
}

export async function tidalGet(path, params = {}) {
  const u = new URL(API + path);
  u.searchParams.set("countryCode", COUNTRY);
  for (const [k, v] of Object.entries(params)) [].concat(v).forEach(x => u.searchParams.append(k, x));
  for (let i = 0; i < 4; i++) {
    const r = await fetch(u, { headers: { Authorization: `Bearer ${await token()}`, Accept: "application/vnd.api+json" } });
    if (r.status === 429) { await new Promise(s => setTimeout(s, 1000 * 2 ** i)); continue; }
    if (r.status === 401) { tok = null; continue; }
    if (!r.ok) {
      // Se guarda el motivo que da TIDAL (sin datos sensibles: nunca incluye el token ni la clave) para poder diagnosticar
      let det = "";
      try { const j = await r.json(); det = (j.errors || []).map(e => [e.code, e.detail, e.source?.parameter].filter(Boolean).join(" ")).join(" | "); } catch {}
      const e = new Error(`TIDAL ${r.status} ${path}${det ? " · " + det.slice(0, 300) : ""}`); e.status = r.status; throw e;
    }
    return r.json();
  }
  throw new Error("TIDAL rate limit");
}

// Aplana un documento JSON:API de álbumes con artists + coverArt incluidos
export function aplanar(doc) {
  const inc = new Map((doc.included || []).map(x => [x.type + ":" + x.id, x]));
  return [].concat(doc.data || []).filter(d => d.type === "albums").map(d => {
    const a = d.attributes || {}, rel = d.relationships || {};
    const artists = (rel.artists?.data || []).map(x => inc.get("artists:" + x.id)?.attributes?.name).filter(Boolean);
    const art = (rel.coverArt?.data || []).map(x => inc.get("artworks:" + x.id)).find(Boolean);
    const files = (art?.attributes?.files || []).sort((x, y) => (x.meta?.width || 0) - (y.meta?.width || 0));
    const cover = (files.find(f => (f.meta?.width || 0) >= 640) || files.at(-1))?.href || null;
    const cover_s = (files.find(f => (f.meta?.width || 0) >= 300) || files.at(-1))?.href || null;
    return { id: d.id, title: a.title, version: a.version, artists, releaseDate: a.releaseDate, albumType: a.albumType || a.type,
      numberOfItems: a.numberOfItems, duration: a.duration, mediaTags: a.mediaTags || [], barcodeId: a.barcodeId,
      cover, cover_s, url: `https://tidal.com/album/${d.id}` };
  });
}

export async function porIds(ids) {
  if (!ids.length) return [];
  return aplanar(await tidalGet("/albums", { "filter[id]": ids.slice(0, 20), include: ["artists", "coverArt"] }));
}
export async function porBarcode(upc) {
  return aplanar(await tidalGet("/albums", { "filter[barcodeId]": upc, include: ["artists", "coverArt"] }));
}
// Búsqueda: prueba primero la relación de álbumes y, si TIDAL la rechaza, la búsqueda general con álbumes incluidos.
let VARIANTE = 0;
const VARIANTES = [
  q => tidalGet(`/searchResults/${encodeURIComponent(q)}/relationships/albums`, { explicitFilter: "INCLUDE" }),
  q => tidalGet(`/searchResults/${encodeURIComponent(q)}`, { include: ["albums"], explicitFilter: "INCLUDE" }),
  q => tidalGet(`/searchResults/${encodeURIComponent(q)}/relationships/albums`, {}),
];
export async function buscar(q, n = 8) {
  let ultimo;
  for (let i = VARIANTE; i < VARIANTES.length; i++) {
    try {
      const d = await VARIANTES[i](q);
      VARIANTE = i;                       // la que funcionó se usa para el resto
      const rel = d.data?.relationships?.albums?.data;
      const ids = (Array.isArray(d.data) ? d.data : rel || []).filter(x => x.type === "albums").map(x => x.id);
      return porIds(ids.slice(0, n));
    } catch (e) { ultimo = e; if (e.status !== 400 && e.status !== 404) throw e; }
  }
  throw ultimo;
}
