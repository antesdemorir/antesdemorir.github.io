"""Exporta el canon aprobado (Control 2 OK) a canon.json / canon.csv versionados.
Combina: canon_provisorio.csv + fichas/*.json (textos propios) + tidal/resueltos.json (Fase 3).
Los IDs son estables: hash corto de la clave de unificación, no cambian entre versiones.
"""
import csv, json, hashlib, pathlib, datetime, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generos import ORDEN, REGIONES

B = pathlib.Path(__file__).resolve().parent.parent
VERSION = "1.2.1"
OUT = B / "dist"; OUT.mkdir(exist_ok=True)

# nombres para mostrar (el id se sigue calculando con el dato original de las listas)
TIT_VER = {"Trans Europa Express/Trans-Europe Express": "Trans-Europa Express", "Die Mensch Maschine/The Man Machine": "Die Mensch·Maschine",
    "Computerwelt / Computer World": "Computerwelt", "Otis Blue/Otis Redding Sings Soul": "Otis Blue: Otis Redding Sings Soul",
    "Steve McQueen/Two Wheels Good": "Steve McQueen", "Club Classics Vol. One/Keep On Movin'": "Club Classics Vol. One",
    "Getz/Gilberto [featuring Antônio Carlos Jobim]": "Getz/Gilberto", "★ [Blackstar]": "★ (Blackstar)",
    "Speakerboxxx / The Love Below": "Speakerboxxx/The Love Below", "Immigres": "Immigrés", "White Light / White Heat": "White Light/White Heat"}
ART_VER = {"Genius/GZA": "GZA", "John Lennon/Plastic Ono Band": "John Lennon", "Roni Size / Reprazent": "Roni Size & Reprazent",
    "Simon and Garfunkel": "Simon & Garfunkel", "Stan Getz and João Gilberto": "Stan Getz & João Gilberto"}
KEEP_AND = {"Derek and The Dominos", "Antony and The Johnsons", "Big Brother and The Holding Company"}
def ver_titulo(t):
    t = TIT_VER.get(t, t)
    return re.sub(r'\s*\["(.+?)"\]', r" (\1)", t)
def ver_artista(a):
    if not a: return a
    a = ART_VER.get(a, a)
    if a in KEEP_AND: return a.replace(" and The ", " and the ")
    return a.replace(" and The ", " & The ")
PAISES = {"AR": "Argentina", "BR": "Brasil", "MX": "México", "CL": "Chile", "CO": "Colombia", "CU": "Cuba", "PR": "Puerto Rico", "VE": "Venezuela",
    "PE": "Perú", "UY": "Uruguay", "PA": "Panamá", "DO": "República Dominicana", "JM": "Jamaica", "NG": "Nigeria", "SN": "Senegal", "ML": "Malí",
    "ZA": "Sudáfrica", "GH": "Ghana", "CD": "R. D. del Congo", "CM": "Camerún", "KE": "Kenia", "ZW": "Zimbabue", "CI": "Costa de Marfil",
    "CV": "Cabo Verde", "AO": "Angola", "BJ": "Benín", "GM": "Gambia", "NE": "Níger", "ET": "Etiopía", "EG": "Egipto", "DZ": "Argelia",
    "MA": "Marruecos", "TN": "Túnez", "LB": "Líbano", "SY": "Siria", "IL": "Israel", "TR": "Turquía", "IR": "Irán", "SD": "Sudán",
    "IN": "India", "PK": "Pakistán", "JP": "Japón", "KR": "Corea del Sur", "IT": "Italia", "ES": "España", "PT": "Portugal", "FR": "Francia",
    "BE": "Bélgica", "DE": "Alemania", "RU": "Rusia", "CZ": "Chequia", "PL": "Polonia", "HU": "Hungría", "SE": "Suecia"}

def sid(a, t):
    base = re.sub(r"[^a-z0-9]", "", (a + "|" + t).lower())
    return hashlib.sha1(base.encode()).hexdigest()[:10]

fichas = {}
for f in sorted((B / "fichas").glob("*.json")):
    for k, v in json.load(open(f, encoding="utf-8")).items(): fichas[k] = v
TR = B.parent / "app/data/tidal_resueltos.json"
tidal = json.load(open(TR, encoding="utf-8")) if TR.exists() else {}
# códigos cargados a mano en la app (Ajustes → Exportar progreso → guardar como app/data/progreso.json): ganan sobre lo automático
PM = B.parent / "app/data/progreso.json"
if PM.exists():
    for k, v in (json.load(open(PM, encoding="utf-8")).get("tidal") or {}).items():
        tidal[k] = {**tidal.get(k, {}), "estado": "✅", "via": "manual", "id": str(v), "url": f"https://tidal.com/album/{v}"}

rows = list(csv.DictReader(open(B / "canon_provisorio.csv", encoding="utf-8")))
casi = list(csv.DictReader(open(B / "casi_entran.csv", encoding="utf-8")))
rows.sort(key=lambda r: -float(r["consenso"]))

def base(r):
    clas = r["cupo"] == "Clásica"; comp, _, obra = r["titulo"].partition(":")
    return {"id": sid(r["artista"], r["titulo"]), "cupo": r["cupo"], "titulo": r["titulo"], "anio": int(r["anio"] or 0) or None,
            "artista": None if clas else r["artista"], "compositor": comp.strip() if clas else None,
            "obra": (obra.strip() or r["titulo"]) if clas else None, "interpretes": r["artista"] if clas else None}
# pool para el resolvedor TIDAL: canon + casi entran
json.dump([base(r) for r in rows + casi], open(OUT / "pool.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# sustitución: ❌ en TIDAL → entra el siguiente de "casi entran" del mismo cupo que sí esté (✅/⚠)
no_disp, usados = [], set()
cola = {}
for r in casi: cola.setdefault(r["cupo"], []).append(r)
final = []
en_canon = {sid(r["artista"], r["titulo"]) for r in rows}
for r in rows:
    t = tidal.get(sid(r["artista"], r["titulo"]), {})
    if t.get("estado") != "❌": final.append(r); continue
    no_disp.append({**r, "motivo": t.get("motivo", "no encontrado en TIDAL AR")})
    for c in cola.get(r["cupo"], []):
        k = sid(c["artista"], c["titulo"])
        if k in usados or k in en_canon: continue
        if tidal.get(k, {}).get("estado") in ("✅", "⚠"):
            usados.add(k); final.append({**c, "reemplaza_a": f'{r["artista"]} – {r["titulo"]}'}); break
    else:
        # sin suplente disponible en TIDAL: el disco se queda (así no se achica su cupo) y la app ofrece buscarlo o cargar el código a mano
        final.append(r)
with open(OUT / "no_disponible_en_tidal.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["artista", "titulo", "anio", "cupo", "consenso", "motivo"], extrasaction="ignore"); w.writeheader(); w.writerows(no_disp)
rows = sorted(final, key=lambda r: -float(r["consenso"]))
pos_cupo = {}
discos = []
for i, r in enumerate(rows, 1):
    clas = r["cupo"] == "Clásica"
    i_d = sid(r["artista"], r["titulo"])
    pos_cupo[r["cupo"]] = pos_cupo.get(r["cupo"], 0) + 1
    listas = []
    for tok in r["listas"].split():
        s, _, p = tok.partition("#")
        listas.append({"fuente": s, "pos": int(p) if p else None})
    d = {"id": i_d, "rank": i, "rank_cupo": pos_cupo[r["cupo"]], "cupo": r["cupo"],
         "genero": r["genero_musical"], "region": r["region"],
         "artista": ver_artista(r["artista"]) if not clas else None, "titulo": ver_titulo(r["titulo"]), "anio": int(r["anio"] or 0) or None,
         "pais": PAISES.get((r.get("pais") or "").upper(), r.get("pais") or None), "consenso": float(r["consenso"]), "listas": listas,
         "curaduria": all(l["fuente"].startswith("K") for l in listas)}
    if clas:
        comp, _, obra = r["titulo"].partition(":")
        d.update({"compositor": comp.strip(), "obra": obra.strip() or r["titulo"], "interpretes": r["artista"]})
    fi = fichas.get(i_d, {})
    if fi.get("interpretes"): d["interpretes"] = fi["interpretes"]
    d.update({k: fi.get(k) for k in ("subgenero", "idioma", "texto", "temas", "catalogo", "periodo", "anio_composicion",
                                     "anio_grabacion", "sello", "por_que", "alternativas")})
    d["tidal"] = tidal.get(i_d) if tidal.get(i_d, {}).get("estado") in ("✅", "⚠", "❌") else {"estado": "pendiente"}
    if r.get("reemplaza_a"): d["reemplaza_a"] = r["reemplaza_a"]
    d["duracion_min"] = d["tidal"].get("duracion_min")
    discos.append(d)

F = json.load(open(B / "fuentes.json", encoding="utf-8"))["verificadas"]
fuentes = {f["id"]: {"nombre": f["nombre"], "medio": f["medio_autor"], "url": f["url"]} for f in F}
fuentes.update({"K01": {"nombre": "Curaduría del proyecto · Medio Oriente y N. África", "medio": "Antes de morir", "url": None},
                "K02": {"nombre": "Curaduría del proyecto · Asia del Sur", "medio": "Antes de morir", "url": None},
                "K03": {"nombre": "Curaduría del proyecto · Argentina", "medio": "Antes de morir", "url": None},
                "K04": {"nombre": "Curaduría del proyecto · Europa no anglosajona", "medio": "Antes de morir", "url": None},
                "R04": {"nombre": "The 50 Most Influential Dance Music Albums of All Time", "medio": "Mixmag", "url": "https://mixmag.net/feature/the-50-most-influential-dance-music-albums-of-all-time"},
                "R10": {"nombre": "The 100 Greatest Country Albums of All Time (top 20 verificable)", "medio": "Rolling Stone (vía Saving Country Music)", "url": "https://savingcountrymusic.com/assessing-rolling-stones-100-greatest-country-albums-of-all-time/"},
                "R11": {"nombre": "Blues Hall of Fame — Classics of Blues Recording (Album)", "medio": "The Blues Foundation (vía Wikipedia)", "url": "https://en.wikipedia.org/wiki/Blues_Hall_of_Fame"}})
meta = {"fuentes": fuentes, "version": VERSION, "generado": datetime.date.today().isoformat(), "total": len(discos),
        "metodo": "ver notas_fase2.md", "generos": [g for g in ORDEN if any(d["genero"] == g for d in discos)], "regiones": [x for x in REGIONES if any(d["region"] == x for d in discos)],
        "cupos": [c for c in ["Rock","Pop global","Soul/R&B","Hip-hop","Electrónica","Metal/punk","Jazz","Clásica","Blues/folk/country","Latinoamérica","Caribe","África","Medio Oriente y N. África","Asia del Sur","Asia del Este","Europa no anglosajona","Bandas sonoras"] if any(d["cupo"] == c for d in discos)]}
json.dump({"meta": meta, "discos": discos}, open(OUT / "canon.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
with open(OUT / "canon.csv", "w", newline="", encoding="utf-8") as fh:
    cols = ["id", "rank", "rank_cupo", "cupo", "genero", "region", "artista", "compositor", "titulo", "anio", "pais", "consenso", "curaduria",
            "subgenero", "idioma", "temas", "tidal_id", "tidal_url", "tidal_estado"]
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
    for d in discos:
        w.writerow({**{c: d.get(c) for c in cols if c in d}, "temas": " / ".join(d.get("temas") or []),
                    "tidal_id": d["tidal"].get("id"), "tidal_url": d["tidal"].get("url"), "tidal_estado": d["tidal"]["estado"]})
print(json.dumps({"version": VERSION, "discos": len(discos), "con_ficha": sum(1 for d in discos if d.get("texto")),
                  "tidal_resueltos": sum(1 for d in discos if d["tidal"]["estado"] != "pendiente")}))
