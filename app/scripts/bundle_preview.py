"""Genera un único HTML autocontenido (app + canon + fuente) para previsualizar sin servidor."""
import base64, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / "public"
css = (P / "app.css").read_text(encoding="utf-8")
for w in ("400", "500"):
    css = css.replace(f"url(fonts/inter-{w}.woff2)", "url(data:font/woff2;base64," + base64.b64encode((P / f"fonts/inter-{w}.woff2").read_bytes()).decode() + ")")
store = (P / "store.js").read_text(encoding="utf-8").replace('import { FIREBASE_CONFIG } from "./firebase-config.js";', "const FIREBASE_CONFIG = null;").replace("export const store", "const store")
app = (P / "app.js").read_text(encoding="utf-8").replace('import { store } from "./store.js";', "").replace("export function parseTidal", "function parseTidal")
app = app.replace('const r = await fetch("canon.json", { cache: "no-cache" });\n  const j = await r.json();', "const j = window.__CANON__;")
app = app.replace("fetch(`fichas/${k}.json`).then(r => r.json())", "Promise.resolve(window.__FICHAS__[k])")
assert "window.__FICHAS__" in app
app = app.replace('if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});', "")
assert "window.__CANON__" in app
body = (P / "index.html").read_text(encoding="utf-8").split("<body>")[1].split("<script")[0]
canon = (P / "canon.json").read_text(encoding="utf-8").replace("</", "<\\/")
import json
fichas = json.dumps({f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((P / "fichas").glob("*.json"))}, ensure_ascii=False).replace("</", "<\\/")
html = f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Antes de morir · preview</title><style>{css}</style></head><body>{body}
<script>window.__CANON__ = {canon}; window.__FICHAS__ = {fichas};</script>
<script type="module">{store}
{app}</script></body></html>'''
out = pathlib.Path("/home/claude/antes-de-morir-preview.html"); out.write_text(html, encoding="utf-8"); print(out, len(html))
