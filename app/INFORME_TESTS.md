# Informe de tests — 2026-12-23 (canon 1.2.1, GitHub Pages)

## Automáticos (`node --test tests/*.test.mjs`): 29 de 29 pasan
También corren en GitHub Actions antes de cada publicación: si alguno falla, no se publica.
| Test | Resultado |
|---|---|
| Tamaño del canon entre 1.000 y 1.500 | ✅ 1.300 |
| IDs únicos | ✅ |
| Sin duplicados (artista principal + título base) | ✅ |
| Cada disco tiene al menos una fuente, y todas existen | ✅ |
| Cupos a ±1 punto del objetivo | ✅ los 17 al porcentaje exacto |
| Argentina ≥ 4 % | ✅ 52 discos |
| Máximo 5 por artista y 8 por compositor | ✅ |
| Campos obligatorios (y los de clásica) | ✅ |
| Fichas: 20–80 palabras, 3 temas, sin textos repetidos ni citas largas | ✅ 100 fichas (al principio falló una por corta; está corregida) |
| Coincidencia con TIDAL: título y artista, edición original contra remaster, recopilatorios, singles, clásica, acentos | ✅ 7 casos |
| Cliente de TIDAL: tapa grande (≥640) y chica (≥300), artista y enlace | ✅ |
| La clave de TIDAL no aparece en ningún archivo publicado (ni nombres de variables ni la API) | ✅ |
| El buscador lee las credenciales solo del entorno, sin claves escritas en el código | ✅ |
| Índice liviano (sin textos ni listas) + 16 fragmentos que cubren los 1.300 discos | ✅ índice 268 KB (57 KB comprimido), menos del 40 % del canon completo |
| Service worker y manifest con rutas relativas | ✅ |
| Estados y enlaces de TIDAL válidos | ✅ (hoy no hay ningún disco resuelto) |

## Revisión en navegador sin interfaz (Chromium), servida en subcarpeta `/antes-de-morir/` como en GitHub Pages
- Hoy pide un solo fragmento de fichas; la ficha muestra texto, temas y listas; cero errores de consola con la política de seguridad (CSP) activa.
- La política de seguridad bloquea scripts inyectados (comprobado: un script en línea fue rechazado).
- Service worker con alcance `/antes-de-morir/`; sin conexión, la app recarga y muestra el contenido.
- Accesibilidad (axe-core, WCAG 2 A/AA): 0 problemas en las cinco pestañas.
- Ancho de 375 px: no hay desbordamiento horizontal (`scrollWidth` = 375). La navegación va abajo, en la zona del pulgar.
- Escritorio de 1.280 px: el contenido tiene un ancho máximo de 1.100 px.
- Se recorrieron las cinco pestañas, una búsqueda, la ficha y la marca de escuchado, sin errores en consola.

## Pendientes (requieren credenciales o una persona)
- [ ] Revisar a mano 50 enlaces de TIDAL. Requiere haber corrido antes el resolvedor.
- [ ] Probar el reproductor embebido (`embed.tidal.com/albums/{id}`) con IDs reales.
- [ ] Cotejar 30 fichas contra una fuente externa.
- [ ] Sincronización entre dispositivos. Requiere la configuración de Firebase.
- [ ] Verificar contra TIDAL los datos cargados de memoria: años de Corea y de Time Out, listas K01–K03, Gramophone.
