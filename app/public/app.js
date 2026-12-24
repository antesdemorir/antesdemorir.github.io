import { store } from "./store.js";

const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
let CANON = [], META = {}, POR_ID = new Map(), RECORRIDO = [];
const vista = $("#vista");

// ── datos ──────────────────────────────────────────────────────────────
async function cargarCanon() {
  const r = await fetch("canon.json", { cache: "no-cache" });
  const j = await r.json();
  META = j.meta; CANON = j.discos; POR_ID = new Map(CANON.map(d => [d.id, d]));
  RECORRIDO = armarRecorrido(CANON);
}
// Recorrido: intercala los cupos en proporción a su tamaño, cada uno en orden de consenso.
function armarRecorrido(discos) {
  const colas = {};
  for (const d of [...discos].sort((a, b) => a.rank_cupo - b.rank_cupo)) (colas[d.cupo] ||= []).push(d);
  const tam = Object.fromEntries(Object.entries(colas).map(([k, v]) => [k, v.length]));
  const usados = Object.fromEntries(Object.keys(colas).map(k => [k, 0]));
  const out = [];
  while (out.length < discos.length) {
    let mejor = null, m = Infinity;
    for (const k of Object.keys(colas)) {
      if (usados[k] >= tam[k]) continue;
      const r = (usados[k] + 1) / tam[k];
      if (r < m) { m = r; mejor = k; }
    }
    out.push(colas[mejor][usados[mejor]++]);
  }
  return out;
}
const quien = d => d.artista || [d.compositor, d.interpretes].filter(Boolean).join(" · ");
const urlTapa = (d, px) => d.t?.i && /^[0-9a-f/]+$/i.test(d.t.i) ? `https://resources.tidal.com/images/${d.t.i}/${px}x${px}.jpg` : null;
const tapa = (d, alt = "", chica = false) => urlTapa(d, chica ? 320 : 640)
  ? `<img class="cover" src="${urlTapa(d, chica ? 320 : 640)}" alt="${esc(alt)}" loading="lazy" decoding="async" width="${chica ? 48 : 420}" height="${chica ? 48 : 420}">`
  : `<div class="cover" role="img" aria-label="Sin tapa"></div>`;
// El código cargado a mano tiene prioridad: es la corrección del usuario.
const idTidal = d => store.tidalManual(d.id) || d.t?.id || null;

// Fichas completas: 16 fragmentos que se piden recién cuando hacen falta (y quedan en caché del navegador / service worker)
const FICHAS = new Map(), PEDIDAS = new Map();
const detalle = id => FICHAS.get(id[0])?.[id];
function pedirFicha(id) {
  const k = id[0];
  if (FICHAS.has(k)) return Promise.resolve();
  if (!PEDIDAS.has(k)) PEDIDAS.set(k, fetch(`fichas/${k}.json`).then(r => r.json()).then(j => { FICHAS.set(k, j); })
    .catch(() => { PEDIDAS.delete(k); }));
  return PEDIDAS.get(k);
}
const linkTidal = d => idTidal(d) ? `https://tidal.com/album/${idTidal(d)}` : null;
// Acepta un número o un link de TIDAL (tidal.com/album/…, listen.tidal.com/album/…, tidal.com/browse/album/…)
export function parseTidal(v) {
  v = (v || "").trim();
  if (/^\d{3,12}$/.test(v)) return v;
  const m = /tidal\.com\/(?:browse\/)?album\/(\d{3,12})/i.exec(v);
  return m ? m[1] : null;
}
const buscarTidal = d => "https://listen.tidal.com/search?q=" + encodeURIComponent(d.cupo === "Clásica" ? `${d.compositor} ${d.obra} ${(d.interpretes || "").split(/[,/]/).pop().trim()}` : `${d.artista} ${d.titulo}`);

const botonTidal = d => linkTidal(d)
  ? `<a class="btn" href="${esc(linkTidal(d))}" target="_blank" rel="noopener noreferrer">Escuchar en TIDAL</a>`
  : `<a class="btn" href="${esc(buscarTidal(d))}" target="_blank" rel="noopener noreferrer">Buscar en TIDAL</a>`;
const fechaLarga = iso => { try { return new Date(iso + "T12:00:00").toLocaleDateString("es-AR", { day: "numeric", month: "long", year: "numeric" }); } catch { return iso; } };

// Botones de filtro: solo opciones con discos según el otro filtro activo, con su cantidad.
function chips(attr, opciones, actual, contar, todos) {
  const tot = opciones.reduce((a, o) => a + contar(o), 0);
  return `<button class="chip" data-${attr}="" aria-pressed="${!actual}">${todos} <span class="num">${tot}</span></button>` +
    opciones.filter(o => contar(o) > 0 || o === actual)
      .map(o => `<button class="chip" data-${attr}="${esc(o)}" aria-pressed="${actual === o}">${esc(o)} <span class="num">${contar(o)}</span></button>`).join("");
}

// ── vistas ─────────────────────────────────────────────────────────────
function siguiente() { return RECORRIDO.find(d => !store.escuchado(d.id)) || RECORRIDO[0]; }

function vHoy() {
  const d = siguiente();
  const pos = RECORRIDO.indexOf(d) + 1;
  return `<section class="hero">
    <div>${tapa(d, d.titulo)}</div>
    <div>
      <p class="s">Hoy · ${pos} de ${RECORRIDO.length} · ${esc(d.genero)}</p>
      <h1 class="l" style="margin:10px 0 4px">${esc(d.titulo)}</h1>
      <p>${esc(quien(d))}${d.anio ? " · " + d.anio : ""}</p>
      ${detalle(d.id)?.texto ? `<p class="texto">${esc(detalle(d.id).texto)}</p>` : ""}
      <div class="acciones">
        ${botonTidal(d)}
        <button class="link" data-marcar="${d.id}">Ya lo escuché</button>
        <a class="link" href="#/disco/${d.id}">Ver ficha</a>
      </div>
    </div></section>`;
}

let recCupo = null, recRegion = null;
function vRecorrido() {
  const cupos = META.generos;
  const lista = RECORRIDO.filter(d => (!recCupo || d.genero === recCupo) && (!recRegion || d.region === recRegion));
  const i0 = Math.max(0, lista.findIndex(d => !store.escuchado(d.id)));
  const ventana = lista.slice(Math.max(0, i0 - 3), i0 + 40);
  return `<div class="chips" role="group" aria-label="Género">
      ${chips("rec", cupos, recCupo, g => RECORRIDO.filter(d => d.genero === g && (!recRegion || d.region === recRegion)).length, "Todos los géneros")}
    </div>
    <div class="chips" role="group" aria-label="Región" style="padding-top:0">
      ${chips("recr", META.regiones, recRegion, z => RECORRIDO.filter(d => d.region === z && (!recCupo || d.genero === recCupo)).length, "Todo el mundo")}
    </div>
    <p class="s">${lista.filter(d => store.escuchado(d.id)).length} de ${lista.length} escuchados</p>
    <div class="lista">${ventana.map(fila).join("")}</div>`;
}

let ex = { q: "", cupo: null, region: null, orden: "rank", lim: 60 };
function vExplorar() {
  return `<div class="ctl">
      <input class="campo" id="q" type="search" placeholder="Artista, título o año" value="${esc(ex.q)}" aria-label="Buscar">
      <select class="campo" id="orden" aria-label="Orden">
        <option value="rank">Consenso</option><option value="anio">Año</option><option value="artista">Artista</option>
      </select></div>
    <div class="chips" role="group" aria-label="Género">
      <span id="chips-g">${chipsExG()}</span>
    </div>
    <div class="chips" role="group" aria-label="Región" style="padding-top:0">
      <span id="chips-r">${chipsExR()}</span>
    </div><div id="res"></div>`;
}
const sinTilde = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const coincide = d => { const q = sinTilde(ex.q.trim()); return !q || sinTilde(`${quien(d)} ${d.titulo} ${d.anio || ""} ${d.pais || ""}`).includes(q); };
const chipsExG = () => chips("ex", META.generos, ex.cupo, g => CANON.filter(d => d.genero === g && (!ex.region || d.region === ex.region) && coincide(d)).length, "Todos");
const chipsExR = () => chips("exr", META.regiones, ex.region, z => CANON.filter(d => d.region === z && (!ex.cupo || d.genero === ex.cupo) && coincide(d)).length, "Todo el mundo");
function resultados() {
  const g = document.getElementById("chips-g"), r = document.getElementById("chips-r");
  if (g) g.innerHTML = chipsExG(); if (r) r.innerHTML = chipsExR();
  const q = ex.q.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  let L = CANON.filter(d => (!ex.cupo || d.genero === ex.cupo) && (!ex.region || d.region === ex.region) &&
    (!q || `${quien(d)} ${d.titulo} ${d.anio || ""} ${d.pais || ""}`.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").includes(q)));
  const f = { rank: (a, b) => a.rank - b.rank, anio: (a, b) => (a.anio || 9999) - (b.anio || 9999), artista: (a, b) => quien(a).localeCompare(quien(b), "es") }[ex.orden];
  L.sort(f);
  $("#res").innerHTML = !L.length ? `<p class="vacio">Ningún disco coincide. Probá con otra palabra o sacá un filtro.</p>` : `<p class="s">${L.length} ${L.length === 1 ? "disco" : "discos"}</p><div class="lista">${L.slice(0, ex.lim).map(fila).join("")}</div>
    ${L.length > ex.lim ? `<button class="link" id="mas">Mostrar más</button>` : ""}`;
}

function vProgreso() {
  const tot = CANON.length, n = CANON.filter(d => store.escuchado(d.id)).length;
  const porCupo = META.generos.map(c => { const L = CANON.filter(d => d.genero === c); return [c, L.filter(d => store.escuchado(d.id)).length, L.length]; });
  const dec = {}; for (const d of CANON) { const k = d.anio ? Math.floor(d.anio / 10) * 10 : null; if (!k) continue; dec[k] ||= [0, 0]; dec[k][1]++; if (store.escuchado(d.id)) dec[k][0]++; }
  const ult = Object.entries(store.get().escuchados).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([id]) => POR_ID.get(id)).filter(Boolean);
  const pct = (a, b) => (b ? (a / b * 100).toFixed(1) : 0);
  return `<section style="padding:24px 0">
      <p class="l num">${n} <span class="s" style="font-size:15px">de ${tot}</span></p>
      <div class="barra"><i style="width:${pct(n, tot)}%"></i></div></section>
    <div class="grid">${porCupo.map(([c, a, b]) => `<div><p style="font-size:13px">${esc(c)}</p><p class="s num">${a} / ${b}</p><div class="barra"><i style="width:${pct(a, b)}%"></i></div></div>`).join("")}</div>
    <h2 class="s sec">Por región</h2>
    <div class="grid">${META.regiones.map(c => { const L = CANON.filter(d => d.region === c); const a = L.filter(d => store.escuchado(d.id)).length; return `<div><p style="font-size:13px">${esc(c)}</p><p class="s num">${a} / ${L.length}</p><div class="barra"><i style="width:${pct(a, L.length)}%"></i></div></div>`; }).join("")}</div>
    <h2 class="s sec">Por década</h2>
    <div class="grid">${Object.entries(dec).sort().map(([k, [a, b]]) => `<div><p style="font-size:13px">Años ${k}</p><p class="s num">${a} / ${b}</p><div class="barra"><i style="width:${pct(a, b)}%"></i></div></div>`).join("")}</div>
    ${ult.length ? `<h2 class="s sec">Últimos escuchados</h2><div class="lista">${ult.map(fila).join("")}</div>` : ""}`;
}

function vAjustes() {
  const u = store.usuario();
  return `<section style="padding:24px 0;max-width:560px">
    <h1 class="l">Ajustes</h1>
    <dl class="kv"><dt>Cuenta</dt><dd>${!store.hayNube() ? "Sin configurar: el progreso se guarda en este dispositivo." : u ? esc(u.email) : "Sin iniciar sesión"}</dd>
      <dt>Canon</dt><dd>Versión ${esc(META.version)} · ${CANON.length} discos · ${esc(fechaLarga(META.generado))}</dd>
      <dt>País TIDAL</dt><dd>Argentina</dd></dl>
    <div class="acciones">
      ${store.hayNube() ? (u ? `<button class="link" id="salir">Cerrar sesión</button>` : `<button class="btn" id="entrar">Iniciar sesión con Google</button>`) : ""}
      <button class="link" id="exportar">Exportar progreso</button>
      <button class="link" id="borrar">Borrar progreso</button>
    </div>
    <h2 class="s sec">Cómo se armó el canon</h2>
    <p class="texto">Se combinaron ${Object.keys(META.fuentes).filter(k => !k.startsWith("K")).length} listas publicadas y verificadas, cada una con un peso según quién la hizo, más una curaduría propia para regiones sin listas confiables. Los discos se reparten en cupos por género y región para que el recorrido cubra música de todo el mundo. Los textos de las fichas son propios.</p>
    <p class="aviso">Datos de catálogo y enlaces: TIDAL. Este proyecto no está afiliado a TIDAL.</p></section>`;
}

function vDisco(id) {
  const base = POR_ID.get(id);
  if (!base) return `<p class="vacio">Ese disco no está en el canon.</p>`;
  const d = { ...base, ...(detalle(id) || {}), listas: detalle(id)?.listas || [] };
  const F = META.fuentes;
  const listas = d.listas.map(l => { const f = F[l.fuente] || {}; return `${f.medio ? esc(f.medio) + " — " : ""}${esc(f.nombre || l.fuente)}${l.pos ? " · #" + l.pos : ""}`; }).join("<br>");
  const clas = d.cupo === "Clásica";
  const fila2 = (k, v) => v ? `<dt>${k}</dt><dd>${v}</dd>` : "";
  return `<section class="hero">
    <div>${tapa(d, d.titulo)}</div>
    <div>
      <p class="s">${esc(d.genero)}${d.subgenero ? " · " + esc(d.subgenero) : ""}${d.region && d.region !== "Anglosajón" ? " · " + esc(d.region) : ""}</p>
      <h1 class="l" style="margin:10px 0 4px">${esc(clas ? d.obra : d.titulo)}</h1>
      <p>${esc(clas ? d.compositor : d.artista)}${d.anio ? " · " + d.anio : ""}</p>
      <div class="acciones">
        ${botonTidal(d)}
        <button class="link" data-marcar="${d.id}">${store.escuchado(d.id) ? "Desmarcar" : "Ya lo escuché"}</button>
      </div>
    </div></section>
    ${d.texto ? `<p class="texto">${esc(d.texto)}</p>` : ""}
    <dl class="kv">
      ${d.temas?.length ? fila2("Temas clave", d.temas.map(esc).join("<br>")) : ""}
      ${clas ? fila2("Intérpretes", esc(d.interpretes)) + fila2("Catálogo", esc(d.catalogo)) + fila2("Período", esc(d.periodo)) + fila2("Composición", esc(d.anio_composicion)) + fila2("Grabación", esc(d.anio_grabacion || d.anio)) + fila2("Sello", esc(d.sello)) + fila2("Por qué esta", esc(d.por_que)) + fila2("Alternativas", (d.alternativas || []).map(esc).join("<br>")) : ""}
      ${fila2("País", esc(d.pais))}${fila2("Idioma", esc(d.idioma))}
      ${fila2("Duración", d.duracion_min ? Math.round(d.duracion_min) + " min" : "")}
      ${fila2("Calidad", esc(d.calidad))}
      <dt>Código TIDAL</dt><dd>${store.tidalManual(d.id)
        ? `<span class="num">${esc(store.tidalManual(d.id))}</span> <span class="s">· cargado por vos</span> <button class="link" data-tidal-borrar="${d.id}">Quitar</button>`
        : `${d.t?.id ? `<span class="num">${esc(d.t.id)}</span> <span class="s">· automático${d.t.e === "⚠" ? ", a revisar" : ""}</span><br>` : ""}
           <form class="tidal-form" data-tidal-form="${d.id}" style="display:flex;gap:8px;margin-top:6px;max-width:420px">
             <input class="campo" name="t" inputmode="url" autocomplete="off" placeholder="https://tidal.com/album/77646168" aria-label="Link o código del álbum en TIDAL">
             <button class="link" type="submit">Guardar</button></form>
           <p class="s" id="tidal-err" role="alert"></p>
           <span class="s">Si encontrás el álbum exacto, pegá su link (Compartir → Copiar link).</span>`}</dd>
      ${fila2("Consenso", `${d.consenso.toFixed(2)} · #${d.rank} general · #${d.rank_cupo} en su cupo`)}
      ${fila2("Listas", listas)}
      ${d.reemplaza_a ? fila2("Nota", "Entra en lugar de " + esc(d.reemplaza_a) + ", que no está en TIDAL Argentina.") : ""}
    </dl>
    ${idTidal(d) ? `<iframe class="player" src="https://embed.tidal.com/albums/${encodeURIComponent(idTidal(d))}?disableAnalytics=true" title="Reproductor de TIDAL" allow="encrypted-media" loading="lazy"></iframe>` : ""}`;
}

function fila(d) {
  return `<a class="fila" href="#/disco/${d.id}">${tapa(d, "", true)}<div style="min-width:0"><p class="t">${esc(d.titulo)}</p><p class="s t">${esc(quien(d))}${d.anio ? " · " + d.anio : ""}</p></div><span class="s">${store.escuchado(d.id) ? "Escuchado" : ""}</span></a>`;
}

// ── router ─────────────────────────────────────────────────────────────
function chipsVisibles() {
  document.querySelectorAll(".chips").forEach(fila => {
    const b = fila.querySelector('.chip[aria-pressed="true"]');
    if (b && b.offsetLeft) fila.scrollLeft = Math.max(0, b.offsetLeft - fila.offsetLeft - 24);
  });
}
function render() {
  const [, ruta = "hoy", arg] = (location.hash || "#/hoy").split("/");
  document.querySelectorAll(".tabs a").forEach(a => a.toggleAttribute("aria-current", a.dataset.tab === ruta));
  const v = { hoy: vHoy, recorrido: vRecorrido, explorar: vExplorar, progreso: vProgreso, ajustes: vAjustes, disco: () => vDisco(arg) }[ruta] || vHoy;
  vista.style.animation = "none"; void vista.offsetWidth; vista.style.animation = "";
  vista.innerHTML = v();
  if (ruta === "explorar") { $("#orden").value = ex.orden; resultados(); }
  const necesita = ruta === "disco" ? arg : (ruta === "hoy" || !ruta) ? siguiente()?.id : null;
  if (necesita && POR_ID.has(necesita) && !detalle(necesita)) pedirFicha(necesita).then(() => { if (location.hash.split("/")[1] === (ruta || "hoy")) render(); });
  $("#cuenta").textContent = `${Object.keys(store.get().escuchados).filter(id => POR_ID.has(id)).length} / ${CANON.length}`;
}
vista.addEventListener("click", async e => {
  const t = e.target.closest("button"); if (!t) return;
  if (t.dataset.marcar) await store.marcar(t.dataset.marcar, !store.escuchado(t.dataset.marcar));
  else if ("rec" in t.dataset) { recCupo = t.dataset.rec || null; render(); }
  else if ("ex" in t.dataset) { ex.cupo = t.dataset.ex || null; ex.lim = 60; render(); }
  else if ("exr" in t.dataset) { ex.region = t.dataset.exr || null; ex.lim = 60; render(); }
  else if ("recr" in t.dataset) { recRegion = t.dataset.recr || null; render(); }
  else if (t.id === "mas") { ex.lim += 60; resultados(); }
  else if (t.dataset.tidalBorrar) await store.setTidal(t.dataset.tidalBorrar, null);
  else if (t.id === "entrar") await store.entrar();
  else if (t.id === "salir") await store.salir();
  else if (t.id === "exportar") { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([store.exportar()], { type: "application/json" })); a.download = "antes-de-morir-progreso.json"; a.click(); }
  else if (t.id === "borrar" && confirm("¿Borrar todo tu progreso? No se puede deshacer.")) await store.borrarTodo();
});
vista.addEventListener("submit", async e => {
  const f = e.target.closest("[data-tidal-form]"); if (!f) return;
  e.preventDefault();
  const id = parseTidal(f.t.value);
  if (!id) { $("#tidal-err").textContent = "No reconozco ese link. Pegá el link del álbum o solo el número."; f.t.focus(); return; }
  await store.setTidal(f.dataset.tidalForm, id);
});
vista.addEventListener("input", e => {
  if (e.target.closest?.("[data-tidal-form]")) { const er = $("#tidal-err"); if (er) er.textContent = ""; } if (e.target.id === "q") { ex.q = e.target.value; ex.lim = 60; resultados(); } });
vista.addEventListener("change", e => { if (e.target.id === "orden") { ex.orden = e.target.value; resultados(); } });
addEventListener("hashchange", () => { render(); vista.focus({ preventScroll: true }); scrollTo(0, 0); });

(async () => {
  try { await cargarCanon(); } catch { vista.innerHTML = `<p class="vacio">No se pudo cargar el canon. Revisá la conexión.</p>`; return; }
  store.on(() => { if (!document.activeElement || document.activeElement.id !== "q") render(); });
  render();
  store.iniciar().catch(() => {});
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
})();
