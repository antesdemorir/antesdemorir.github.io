# Antes de morir — los discos esenciales del mundo, en TIDAL

1.300 discos elegidos por consenso de listas publicadas y verificadas, de todos los géneros y regiones, para escuchar en TIDAL.
La app se publica gratis en **GitHub Pages**. La búsqueda en TIDAL corre en **GitHub Actions**, y solo cuando vos la lanzás.

## Estructura

```
canon/                 Fases 1–2: fuentes, listas, scripts de consenso, fichas y canon versionado (canon/dist)
app/public/            la app (PWA): HTML, CSS, JS, índice liviano canon.json y fichas/0…f.json
app/scripts/           build_canon.mjs (índice + fichas), tidal_api.mjs y tidal_resolver.mjs (buscador de TIDAL)
app/data/              canon completo, resultados de TIDAL
app/tests/             tests automáticos (node --test)
.github/workflows/     publicar.yml (Pages) y tidal.yml (buscador, manual)
```

## Puesta en marcha (una sola vez)

1. **Activá la verificación en dos pasos en GitHub** (Settings → Password and authentication). Es lo que más protege todo lo demás.
2. **Creá un repositorio público** llamado `antes-de-morir` y subí esta carpeta. En un repositorio público, Pages y Actions son gratis.
3. **Activá Pages:** Settings → Pages → Source: **GitHub Actions**. Cada cambio que subas se publica solo en `https://<tu-usuario>.github.io/antes-de-morir/`.
4. **Cargá las claves de TIDAL vos mismo** (nunca las pegues en un chat ni en un archivo):
   - Creá una app en developer.tidal.com. Te da un Client ID y un Client Secret.
   - En GitHub, entrá a Settings → Secrets and variables → Actions → New repository secret y creá:
     - `TIDAL_CLIENT_ID`
     - `TIDAL_CLIENT_SECRET`
5. **Buscá los discos en TIDAL:** pestaña Actions → «Buscar en TIDAL» → Run workflow.
   - Guarda IDs, enlaces, tapas (en dos tamaños), calidad y duración.
   - Reemplaza los discos que no están en TIDAL Argentina por el siguiente de su cupo.
   - Después vuelve a publicar la app.
   - Si se corta, la próxima corrida sigue desde donde quedó.
6. **Login y progreso en la nube (opcional), con Firebase:**
   - Creá un proyecto, activá Authentication → Google y Firestore.
   - Pegá la configuración web en `app/public/firebase-config.js`. Esa configuración es pública por diseño.
   - Publicá las reglas de `app/firestore.rules`.
   - En Authentication → Settings → Authorized domains agregá `<tu-usuario>.github.io`.
   - Sin Firebase, la app igual funciona y guarda el progreso en el teléfono.

## Costos

| Parte | Uso | Costo |
|---|---|---|
| GitHub Pages | sitio estático, ~350 KB la primera visita y casi nada después (caché) | gratis (límite blando de 100 GB/mes) |
| GitHub Actions | publicar ≈ 1 min por cambio; buscar en TIDAL, a mano, unas pocas veces | gratis en repositorio público |
| Firebase | login + un documento por usuario | gratis en el plan Spark para uso personal |
| TIDAL API | solo lectura de catálogo | gratis según los términos de developer.tidal.com |

## Optimización

- **Índice liviano.** `canon.json` lleva solo lo que necesitan las listas y la búsqueda: 268 KB, unos 57 KB comprimido.
- **Fichas por demanda.** Los textos, temas y listas de cada disco están en 16 fragmentos de unos 3 KB comprimidos, que se piden al abrir una ficha.
- **Tapas en dos tamaños.** Las listas usan la chica (≥300 px) y Hoy y la ficha la grande (≥640 px). Se cargan perezosamente y quedan guardadas: cada tapa se descarga una sola vez.
- **Uso sin conexión.** El service worker guarda la app y el índice; con cada versión nueva del canon se actualiza solo.
- **Llamadas a TIDAL.** La app publicada no hace ninguna llamada a la API de TIDAL. Solo usa el reproductor oficial (embed) y los enlaces.

## Seguridad

- **Dónde vive la clave.** El Client Secret de TIDAL está solo en los Secrets de GitHub: cifrado, oculto en los registros y fuera del código. Nunca llega al navegador, y un test verifica que no aparezca en nada de lo publicado.
- **Qué permite.** Son credenciales de desarrollador para leer el catálogo público. No dan acceso a tu cuenta de TIDAL, tu biblioteca, tus playlists ni tu pago.
- **Quién la usa.** El buscador solo corre cuando vos lo lanzás. Los forks no reciben los Secrets.
- **Sin APIs privadas ni scraping.**
- **Política de contenido (CSP) estricta.** Solo se ejecuta código propio y de Firebase, y solo se embebe el reproductor de TIDAL.
- **Datos de cada usuario.** Las reglas de Firestore permiten leer y escribir únicamente el propio documento.
- **Si la clave se filtrara:** regenerá el secreto en developer.tidal.com y actualizá el Secret en GitHub. Nada más cambia.

## Desarrollo local

```
cd app
node scripts/build_canon.mjs        # arma public/canon.json y public/fichas
node --test tests/*.test.mjs        # 29 tests
python3 -m http.server -d public    # abrir http://localhost:8000
```

Para rehacer el canon: `cd canon && python3 scripts/consenso.py && python3 scripts/export_canon.py`, y después copiá `canon/dist/canon.json` y `pool.json` a `app/data/`.
