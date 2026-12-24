"""Arma el paquete del PUNTO DE CONTROL 2 a partir de las salidas de consenso.py."""
import csv, json, random, pathlib, datetime, collections

B = pathlib.Path(__file__).resolve().parent.parent
canon = list(csv.DictReader(open(B / "canon_provisorio.csv", encoding="utf-8")))
casi = list(csv.DictReader(open(B / "casi_entran.csv", encoding="utf-8")))
res = json.load(open(B / "control2_resumen.json", encoding="utf-8"))
N = len(canon)
por = sorted(canon, key=lambda x: -float(x["consenso"]))

def fila(x, i=None, cols=("artista", "titulo", "anio", "cupo", "consenso", "listas")):
    v = [str(i)] if i is not None else []
    return "| " + " | ".join(v + [str(x[c]).replace("|", "/") for c in cols]) + " |"

L = []
L.append("# Punto de control 2 — Canon provisorio\n")
L.append(f"Generado: {datetime.date.today().isoformat()} · {N} discos seleccionados de {res['candidatos']} candidatos · factor de antigüedad para 2016+: ×{res['factor_recientes']}\n")
L.append("## 1. Reparto por cupo\n")
L.append("| Cupo | Objetivo % | Discos | % real | Cubierto por curaduría |")
L.append("|---|---:|---:|---:|---:|")
cur = collections.Counter(x["cupo"] for x in canon if all(s.startswith("K") for s in x["listas"].split()))
for k, v in res["por_cupo"].items():
    L.append(f"| {k} | {round(v['objetivo'] / 1300 * 100)} | {v['cubiertos']} | {v['cubiertos'] / N * 100:.1f} | {cur.get(k, 0)} |")
L.append(f"\nArgentina: {res['argentina']} discos (piso {res['piso_argentina']} = 4 %).\n")
L.append("## 2. Top 100 por consenso\n")
L.append("| # | Artista | Título | Año | Cupo | Consenso | Listas |")
L.append("|---:|---|---|---:|---|---:|---|")
L += [fila(x, i) for i, x in enumerate(por[:100], 1)]
L.append("\n## 3. 50 discos al azar (semilla 2026)\n")
L.append("| Artista | Título | Año | Cupo | Consenso | Listas |")
L.append("|---|---|---:|---|---:|---|")
L += [fila(x) for x in random.Random(2026).sample(canon, 50)]
L.append("\n## 4. Top 30 clásica (obra · grabación de referencia)\n")
L.append("| # | Obra | Grabación | Año | Consenso | Listas |")
L.append("|---:|---|---|---:|---:|---|")
L += [fila(x, i, ("titulo", "artista", "anio", "consenso", "listas")) for i, x in enumerate([x for x in por if x["cupo"] == "Clásica"][:30], 1)]
L.append("\n## 5. Casi entran (200) — ver casi_entran.csv; primeros 40\n")
L.append("| # | Artista | Título | Año | Cupo | Consenso | Listas |")
L.append("|---:|---|---|---:|---|---:|---|")
L += [fila(x, i) for i, x in enumerate(casi[:40], 1)]
(B / "control2_canon.md").write_text("\n".join(L) + "\n", encoding="utf-8")

ck = {"fase": 2, "estado": "esperando OK en PUNTO DE CONTROL 2", "fecha": datetime.date.today().isoformat(),
      "resumen": res,
      "archivos": ["scripts/consenso.py", "scripts/control2.py", "candidatos.csv", "canon_provisorio.csv", "casi_entran.csv",
                   "control2_resumen.json", "control2_canon.md", "notas_fase2.md", "listas/*.txt"],
      "pendiente_fase2": ["fichas (texto propio, temas clave, duración) — después del OK al canon",
                          "decisiones D5–D9 de notas_fase2.md"],
      "siguiente": "Fase 3 · TIDAL: el usuario registra una app en developer.tidal.com y pasa client_id/client_secret (van a variables de entorno de Netlify, nunca al navegador)",
      "como_retomar": "python3 scripts/consenso.py && python3 scripts/control2.py"}
json.dump(ck, open(B / "checkpoint_fase2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", N)
