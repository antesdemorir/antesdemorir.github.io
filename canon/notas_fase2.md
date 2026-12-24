# Fase 2 · Canon — método y decisiones

## Cómo se calcula
- **Puntaje por lista** = peso × (N − pos + 1)/N. En las listas sin orden: peso × 0,5.
- **Pesos**: panel 1,0 · libro/editor 0,8 · género/región 0,8 · usuarios y agregadores 0,5 · ventas 0,4.
- **Consenso** = suma de puntajes + 0,1 por cada lista adicional.
- **Discos de 2016 en adelante**: su consenso se multiplica por un factor que los compara con su década, calculado como el cociente entre los percentiles 10 del total y de los recientes. Tope ×2. Esta corrida dio ×1,64.
- **Duplicados**: se unifican con una clave de artista principal + título. La clave ignora subtítulos, «/», «:», ediciones y créditos secundarios (& / , / with). También se aplican alias puntuales, en `DALIAS`, `DALB` y `DKEY` de `consenso.py`.
- **Selección**: se ordena por consenso ajustado dentro de cada cupo, con un máximo de 5 discos por artista. En clásica el máximo es de 8 obras por compositor y la clave es la obra, con la grabación mejor puntuada como referencia.
- **Piso de Argentina**: dentro de Latinoamérica se reservan primero los 52 mejores argentinos (4 % de 1.300).

## Fuentes cargadas en esta corrida
- **Panel / editor**: RS 500 (2020), 1001 Albums (todas las ediciones), NME 500, RS Metal 100, Jazzwise 100, RS Argentina (solo top 10, el único verificable en línea), RS rock latino 50, RS Brasil 100, RS salsa 50, Mojo reggae 50, RS Japón (top 40), Melon/Corea (top 30), Time Out 101 bandas sonoras, BBC Music Magazine 50 grabaciones y Gramophone 250 (clásica).
- **Usuarios / agregador**: OkayAfrica (lectores) y Acclaimed Music, puestos 1–1.150 de 3.000.

## Decisiones que necesitan tu OK
- **D5 · Curaduría documentada.** No encontré listas publicadas y verificables de «mejores discos de todos los tiempos» para Medio Oriente y N. África ni para Asia del Sur, y la de RS Argentina solo está online hasta el puesto 10. Para cubrir esos cupos armé tres listas propias, marcadas `K01–K03`:
  - MENA: 28 discos, de los que entran 25.
  - Asia del Sur: 22 discos, de los que entran 21.
  - Argentina: 54 discos, de los que entran 35 que no estaban en otras listas.

  Pesan como «usuarios» (0,5) y van sin orden, así que nunca superan a un disco que esté en listas. Tu regla dice «lo que no se verifica se descarta». Estos discos existen y se verifican en TIDAL en la Fase 3, pero ninguna lista los respalda. Hay dos alternativas:
  - (a) aceptar la curaduría tal como está;
  - (b) bajar MENA y Asia del Sur al 1 % y repartir esos 26 lugares entre los cupos con más candidatos sobrantes (Rock, Jazz, Soul).
- **D6 · Acclaimed Music parcial.** Cargué los puestos 1–1.150. Agregarlos hasta 3.000 sumaría muy pocos discos que entren y aumentaría el riesgo de contar dos veces listas que ya están cargadas.
- **D7 · Asignación de cupos.** Se aplican en este orden:
  1. lista regional;
  2. región del artista (lo no anglosajón va a su región);
  3. artistas forzados por criterio musicológico. Por ejemplo, Madonna, Kate Bush, Michael Jackson y ABBA quedan en Pop global y no en «Electronic», como figuran en Discogs. Prince queda según su género;
  4. géneros y estilos de Discogs.

  Hay correcciones puntuales: *Graceland* va a Pop global, *The Joshua Tree* a Rock y *Blue* a folk.
- **D8 · Bandas sonoras.** Time Out 101 es una lista de compositores y críticos. RS 101 no fue accesible. Los álbumes de canciones (*Purple Rain*, *Superfly*, *Shaft*, *The Harder They Come*) se quedan en su género.
- **D9 · Clásica.** Entran 130 obras. A las que solo están en Gramophone 250 (sin orden) les falta el año de grabación. Lo completo en las fichas junto con 1–2 alternativas.

## Datos escritos de memoria (a verificar en la Fase 3 contra TIDAL)
- Los años de las listas de Corea y Time Out (en Time Out se usa el año de la película).
- Los títulos «Hush» y «Officium» de Gramophone 250.
- Los años de las listas de curaduría K01–K03.

## Aprobación
- 2026-12-02: el usuario dio OK al Punto de control 2 («avanza con todo»). Se toma D5 = (a) curaduría aceptada, a verificar en TIDAL; D6–D9 aprobadas como están. Canon congelado como v1.0.0 (dist/canon.json).

## v1.1.0 (2026-12-02)
- Pedido del usuario: en la app no hay géneros cruzados. Los cupos combinados se muestran separados: Soul / R&B / Funk, Metal / Punk, Blues / Folk / Country (scripts/generos.py, con reglas sobre estilos Discogs + correcciones manuales). Los porcentajes de selección por cupo no cambian.
- Correcciones de clasificación: Fela Kuti «Live!», Baaba Maal «Djam Leelii», Koffi Olomide y Ali Farka Touré & Ry Cooder → África; «Call of the Valley» → Asia del Sur (estaba duplicado con la curaduría K02); «Rhythm Nation 1814» duplicado unificado. Los lugares liberados los ocupan los siguientes de cada cupo.

## v1.2.0 (2026-12-02) — revisión completa, géneros y mundo
Pedido: «revisá todo, corregí errores, investigá por género y agregá de todo el mundo, no solo EE.UU.»

**Errores encontrados y corregidos**
- De las ~60 fuentes de la Fase 1 solo se habían cargado 21. Se sumaron: Blues Hall of Fame (69 álbumes), RS Country (top 20 verificable), Mixmag 50 dance, y Acclaimed Music 1151–3000 (458 entradas seleccionadas, con su etiqueta de género). Rolling Stone bloquea la lectura automática de sus listas (hip-hop 200, punk 100, country completo): no se eludió el bloqueo; quedan pendientes.
- La lista OkayAfrica tenía el país en la columna del año: 46 discos africanos sin año y sin país. Corregido (2 siguen sin año verificable: El Masreyeen y Franco & TPOK Jazz).
- Artistas anglosajones que habían caído en Caribe/África por estar en listas de reggae o música africana (Primal Scream, The Specials, The Clash, UB40, M.I.A., OutKast, Culture Club, Sade, etc.) vuelven a su cupo.
- Un piso por género no puede desplazar a uno de los 5 mejores discos de un artista (había sacado a Blonde on Blonde).

**Géneros**
- Cada disco tiene un género musical único (25 géneros, ninguno cruzado) además de su región. Los géneros se deciden por: corrección manual > lista de origen > etiqueta de Acclaimed Music > estilos Discogs > cupo.
- Los discos de un cupo genérico (Rock / Pop global) cuyo género es otro pasan al cupo de su género (p. ej. B.B. King «Live at the Regal» → Blues).
- Pisos dentro de los cupos combinados (sin cambiar sus porcentajes): Blues, Folk, Country, Soul, R&B ≥ 20; Metal, Punk ≥ 22; Funk ≥ 15.

**Más mundo** (cambio de cupos — reversible en CUPOS de consenso.py)
- Rock 18 % → 14 %; Europa no anglosajona 3 → 5 %; África 4 → 5 %; Asia del Este 2 → 3 %. El canon pasa de 28 % a 32 % no anglosajón.
- Nueva curaduría K04 Europa (36 discos de Italia, España, Portugal, Francia, Alemania, Europa del Este y Escandinavia), mismo criterio que K01–K03 (peso 0,5, sin orden, marcada como curaduría).
- La app filtra por género y por región a la vez (p. ej. Metal + Latinoamérica).

## v1.2.1 · publicación (2026-12-23)
- Hosting: GitHub Pages + GitHub Actions en lugar de Netlify (sin créditos ni pausa por límite; gratis en repositorio público).
- La consulta a TIDAL dejó de ser una función del servidor: es un workflow manual con las credenciales en los Secrets de GitHub. La app publicada no llama a la API.
- Carga: índice liviano + fichas en 16 fragmentos por demanda; tapas en dos tamaños; política de seguridad (CSP).
