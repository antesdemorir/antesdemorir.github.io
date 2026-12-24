"""Fase 1 · genera fuentes.csv / fuentes.json / checkpoint a partir de la tabla verificada.
Pesos (brief): panel 1.0 · libro/editor 0.8 · género/región 0.8 · usuarios 0.5 · ventas 0.4.
Listas sin orden: peso × 0.5.
"""
import csv, json, pathlib, datetime

OUT = pathlib.Path(__file__).resolve().parent.parent
PESO = {"panel": 1.0, "libro/editor": 0.8, "género/región": 0.8, "usuarios": 0.5, "ventas": 0.4, "agregador": None}

# id, nombre, medio/autor, edición y año, n, método, ordenada(sí/no/?), url, cupos, estado, nota
S = [
# ── 1. Canon general ──
("G01","1001 Albums You Must Hear Before You Die","Robert Dimery (ed.), Cassell/Octopus","Nueva ed. 15-oct-2026 (ISBN 9781788406895); anterior 2021",1001,"libro/editor","no","https://www.hachette.co.uk/titles/robert-dimery/1001-albums-you-must-hear-before-you-die/9781788406895/","todos","verificada","Ed. 2026 recién publicada: falta una copia completa de la lista (ver decisión D3)."),
("G02","The 500 Greatest Albums of All Time","Rolling Stone (EE. UU.)","2020, actualizada dic-2023",500,"panel","sí","https://www.rollingstone.com/music/music-lists/best-albums-of-all-time-1062063/","todos","verificada",">300 votantes (artistas, críticos, industria), top 50 c/u. Admite compilados."),
("G03","The 250 Greatest Albums of the 21st Century So Far","Rolling Stone (EE. UU.)","ene-2025",250,"libro/editor","sí","https://www.rollingstone.com/music/music-lists/best-albums-21st-century-1235177256/","todos (2000–2024)","verificada","Útil para la corrección por antigüedad."),
("G04","100 Best Albums","Apple Music","may-2024",100,"libro/editor","sí","https://100best.music.apple.com","todos","verificada","Equipo editorial + artistas invitados; independiente de streams."),
("G05","The 500 Greatest Albums of All Time","NME","oct-2013",500,"panel","sí","https://www.nme.com/list/the-500-greatest-albums-of-all-time-1258","todos","verificada","~80 periodistas, listas ponderadas de 50. Sesgo británico/indie."),
("G06","Ultimate Record Collection: The 500 Greatest Albums of All Time","Uncut","13-dic-2024",500,"panel","sí","https://mortonsbooks.co.uk/book/ultimate-record-collection-500-greatest-albums-of-all-time","todos","verificada","Votación del equipo de Uncut. Lista completa en espejo muzieklijstjes.nl."),
("G07","The 100 Greatest Albums Ever Made","Mojo","ago-1995",100,"panel","sí","https://muzieklijstjes.nl/Mojo100in1995.htm","todos","verificada","76 críticos, top 25 c/u, orden por menciones. Antigua (nada post-1995)."),
("G08","All-TIME 100 Albums","Time (Tyrangiel y Light)","nov-2006",100,"libro/editor","no","https://entertainment.time.com/2006/11/02/the-all-time-100-albums/","todos","verificada","Sin ranking, agrupada por décadas. Incluye compilados."),
("G09","1000 Albums to Hear Before You Die","The Guardian","nov-2007",1000,"libro/editor","no","http://music.guardian.co.uk/1000albums","todos","verificada","Alfabética. Regla propia: evitar lo 'obvio' → sesgo a alternativas."),
("G10","Top 100 Albums of the 1970s","Pitchfork","2004",100,"panel","sí","https://en.wikipedia.org/wiki/Histoire_de_Melody_Nelson","rock/pop/soul 70s","verificada","Staff. Por década: el puntaje se compara dentro de la década."),
("G11","The 200 Best Albums of the 1960s","Pitchfork","ago-2017",200,"panel","sí","https://www.besteveralbums.com/thechart.php?c=40057","todos 60s","verificada","Staff."),
("G12","The 200 Best Albums of the 1980s","Pitchfork","sep-2018",200,"panel","sí","https://www.metafilter.com/176466/albums-of-the-80s","todos 80s","verificada","Staff."),
("G13","The 150 Best Albums of the 1990s","Pitchfork","sep-2022",150,"panel","sí","https://www.besteveralbums.com/thechart.php?c=72644","todos 90s","verificada","Reemplaza la versión de 2003."),
("G14","The Top 200 Albums of the 2000s","Pitchfork","oct-2009",200,"panel","sí","https://www.besteveralbums.com/thechart.php?c=11042","todos 2000s","verificada","Staff."),
("G15","The 200 Best Albums of the 2010s","Pitchfork","oct-2019",200,"panel","sí","https://www.besteveralbums.com/thechart.php?c=55454","todos 2010s","verificada","Staff."),
("G16","The 150 Greatest Albums Made by Women","NPR Music (Turning the Tables)","jul-2017",150,"panel","sí","https://www.npr.org/2017/07/24/538387823/turning-the-tables-150-greatest-albums-made-by-women","todos (1964→)","verificada","~50 votantes. Lista correctiva de género; incluye África (Moussolou)."),
("G17","100 Greatest Albums Ever (lectores)","Q","feb-2006",100,"usuarios","sí","https://muzieklijstjes.nl/Q100greatestalbumsever2006.htm","todos","verificada","Voto de lectores. #1 OK Computer."),
# ── 2. Agregador ──
("A01","Top 3000 Albums of All Time","Acclaimed Music (Henrik Franzon)","Última actualización limitada 8-jul-2025; el sitio dejó de actualizarse",3000,"agregador","sí","https://www.acclaimedmusic.net/year/alltime_albums.htm","todos","verificada","Agrega cientos de listas (muchas ya están arriba) → riesgo de doble conteo (decisión D2). Tiene listas por año y década."),
# ── 3. Melómanos ──
("U01","Top albums of all time","Rate Your Music","Vivo (instantánea a fijar en Fase 2)",None,"usuarios","sí","https://rateyourmusic.com/charts/top/album/all-time/","todos","verificada con reparo","Sus términos prohíben la extracción automática: hace falta exportación manual (decisión D4)."),
("U02","Overall Chart","BestEverAlbums","Vivo (agrega >53.000 listas; top 10.000)",10000,"usuarios","sí","https://www.besteveralbums.com/overall.php","todos","verificada","Mezcla listas de crítica y de usuarios."),
("U03","Highest rated albums (user score)","Album of the Year (aoty.org)","Vivo",None,"usuarios","sí","https://www.albumoftheyear.org/lists.php","todos","verificada","Sesgo fuerte a 1990–2020 e indie/rap."),
# ── 4. Géneros y regiones ──
("R01","The 200 Greatest Hip-Hop Albums of All Time","Rolling Stone","jun-2022",200,"género/región","sí","https://au.rollingstone.com/?p=40859","Hip-hop","verificada","Solo en inglés (lo aclaran)."),
("R02","The 100 Greatest Metal Albums of All Time","Rolling Stone","jun-2017",100,"género/región","sí","https://www.rollingstone.com/music/music-lists/the-100-greatest-metal-albums-of-all-time-113614/","Metal/punk","verificada","#1 Paranoid."),
("R03","The 100 Greatest Punk Albums of All Time","Rolling Stone","2026 (50 años del debut de Ramones)",100,"género/región","sí","https://au.rollingstone.com/music/music-lists/-95192/","Metal/punk","verificada","Reemplaza la de 40 (2016)."),
("R04","The 50 Most Influential Dance Music Albums of All Time","Mixmag","ago-2018",50,"género/región","?","https://mixmag.net/feature/the-50-most-influential-dance-music-albums-of-all-time","Electrónica","verificada","Orden a confirmar al extraer."),
("R05","The 50 Best IDM Albums of All Time","Pitchfork","ene-2017",50,"género/región","sí","https://pitchfork.com/features/lists-and-guides/10011-the-50-best-idm-albums-of-all-time/","Electrónica","verificada","Panel de críticos invitados."),
("R06","The 50 Best Ambient Albums of All Time","Pitchfork","sep-2016",50,"género/región","sí","https://pitchfork.com/features/lists-and-guides/9948-the-50-best-ambient-albums-of-all-time/","Electrónica","verificada",""),
("R07","The 30 Greatest EDM Albums of All Time","Rolling Stone","ago-2012",30,"género/región","sí","https://www.rollingstone.com/music/lists/the-30-greatest-edm-albums-of-all-time-20120802","Electrónica","verificada",""),
("R08","The Penguin Jazz Guide: The History of the Music in the 1001 Best Albums","Brian Morton y Richard Cook (Penguin)","nov-2010",1001,"género/región","no","https://www.penguin.co.uk/books/178125/the-penguin-jazz-guide/","Jazz","verificada","Cronológica. Marca 'Core Collection' y coronas (útil para desempate)."),
("R09","The 100 Jazz Albums That Shook the World","Jazzwise (Jon Newey)","ed. libro dic-2021 (listas previas 1999 y 2006)",100,"género/región","sí","https://www.jazzwise.com/Features/the-100-jazz-albums-that-shook-the-world","Jazz","verificada","#1 Kind of Blue."),
("R10","The 100 Greatest Country Albums of All Time","Rolling Stone","ago-2022",100,"género/región","sí","https://www.rollingstone.com/music/music-lists/best-country-albums-1234581876/","Blues/folk/country","verificada","#1 Coat of Many Colors."),
("R11","Blues Hall of Fame — Classics of Blues Recording (Album)","The Blues Foundation","1982–2026 (anual)",None,"género/región","no","https://blues.org/hall/","Blues/folk/country","verificada","Comité de expertos; incluye antologías (se unifican en la edición original)."),
("R12","Los 100 mejores discos del rock nacional","Rolling Stone Argentina","abr-2007; reedición en libro jun-2013 (ISBN 9789871690442)",100,"género/región","sí","https://en.wikipedia.org/wiki/Rolling_Stone_Argentina%27s_The_100_Greatest_Albums_of_National_Rock","Latinoamérica (Argentina)","verificada","No hay evidencia de que 2013 sea otra lista: se cuenta una vez. #1 Artaud."),
("R13","Los 40 discos esenciales del metal argentino","Rolling Stone Argentina","may-2024",40,"género/región","sí","https://es.rollingstone.com/los-40-discos-esenciales-del-metal-argentino-arg","Latinoamérica (Argentina)","verificada","Panel de músicos y periodistas. #1 Ácido argentino."),
("R14","The 50 Best Latin-American Rock Albums","Rolling Stone","sep-2023",50,"género/región","sí","https://www.rollingstone.com/music/music-lists/best-latin-american-rock-albums-1234818717/","Latinoamérica","verificada","#1 Re (Café Tacvba), #2 Bocanada."),
("R15","Os 100 maiores discos da música brasileira","Rolling Stone Brasil","oct-2007",100,"género/región","sí","https://rollingstone.com.br/artigo/os-100-maiores-discos-da-musica-brasileira/","Latinoamérica (Brasil)","verificada","~60 votantes. #1 Acabou Chorare."),
("R16","The 50 Greatest Salsa Albums of All Time","Rolling Stone","nov-2024",50,"género/región","sí","https://www.rollingstone.com/music/music-lists/best-salsa-albums-1235139298/","Latinoamérica (salsa)","verificada","#1 Siembra."),
("R17","50 most influential Spanish-language albums","Billboard","2015",50,"género/región","?","https://www.nbcnews.com/news/latino/remember-these-heres-billboards-50-best-spanish-language-albums-n463096","Latinoamérica (pop latino)","verificada con reparo","Verificada vía nota de NBC; falta la lista primaria y saber si tiene orden."),
("R18","The 50 Greatest Reggae Albums","Mojo","fecha a confirmar",50,"género/región","sí","https://www.mojo4music.com/articles/the-mojo-list/the-50-greatest-reggae-albums","Caribe","verificada","Una entrada por artista grande. #1 East of the River Nile."),
("R19","The 100 Best African Albums (According to Our Readers)","OkayAfrica","2024",100,"usuarios","?","https://www.okayafrica.com/best-african-albums-list-readers/","África","verificada","Voto de lectores (pocas menciones por disco)."),
("R20","50 Essential African Albums","Songlines","2005",50,"género/región","?","https://www.listchallenges.com/songlines-50-essential-african-albums","África","verificada con reparo","Solo vista en espejo; hay que conseguir la lista primaria."),
("R21","The 100 Greatest Japanese Rock Albums of All Time","Rolling Stone Japan","sep-2007",100,"género/región","sí","https://neojaponisme.com/?p=150","Asia del Este","verificada","#1 Kazemachi Roman (no está en streaming: probable baja en Fase 3)."),
("R22","150 Greatest Albums of Japanese Rock'n'Roll","Snoozer","dic-2007",150,"género/región","sí","https://timog.net/t/snoozers-december-2007-issue-japan-the-dark-continent-of-rock/664","Asia del Este","verificada","Respuesta a la lista de RS Japan."),
("R23","한국대중음악 100대 명반 (100 mejores discos del pop coreano)","Kyunghyang Shinmun + Gasum Network","ago-2007",100,"género/región","sí","https://www.khan.co.kr/article/200708231025551/amp","Asia del Este","verificada","52 expertos. #1 Deulgukhwa (1985)."),
("R24","한국 대중음악 명반 100","Melon + Hankyoreh + Taerim Score","2018",100,"género/región","sí","https://www.wikitree.co.kr/articles/1004962","Asia del Este","verificada","47 expertos."),
("R25","The 30 Greatest K-Pop Albums of All Time","Paste","fecha a confirmar",30,"usuarios","sí","https://www.pastemagazine.com/music/best-albums/30-greatest-k-pop-albums-of-all-time","Pop global (K-pop)","verificada","Encuesta a >100 fans."),
("R26","I 100 dischi italiani più belli di sempre","Rolling Stone Italia","2012",100,"usuarios","sí","https://www.linkiesta.it/2012/01/il-miglior-disco-italiano-bollicine-di-vasco-rossi/","Europa no anglosajona","verificada","Jurado de 100 personalidades no especialistas → peso de usuarios. #1 Bollicine."),
("R27","The 100 Greatest French Rock Albums","Rolling Stone France","2010",100,"género/región","sí","https://en.wikipedia.org/wiki/Histoire_de_Melody_Nelson","Europa no anglosajona","verificada con reparo","Solo vista como cita; falta la lista primaria."),
("R28","The 101 Greatest Soundtracks of All Time","Rolling Stone","fecha a confirmar",101,"género/región","sí","https://www.rollingstone.com/music/music-lists/best-movie-soundtracks-1082670/","Bandas sonoras","verificada","Excluye partituras orquestales y musicales."),
("R29","The 101 Best Movie Soundtracks of All Time","Time Out (elegidas por compositores de cine)","fecha a confirmar",101,"panel","sí","https://www.timeout.com/film/best-soundtracks-of-all-time","Bandas sonoras","verificada","Incluye partituras (Blade Runner #1)."),
# ── 5. Clásica ──
("C01","1001 Classical Recordings You Must Hear Before You Die","Matthew Rye (ed.), Cassell","nov-2007; reimpresión 2017 sin revisión conocida",1001,"libro/editor","no","https://www.musicweb-international.com/classrev/2007/Nov07/1001_recordings.htm","Clásica","verificada","Cronológica (medieval→contemporáneo); da grabación recomendada por obra."),
("C02","The Penguin Guide to the 1000 Finest Classical Recordings","March, Greenfield, Czajkowski, Layton (Penguin)","oct-2011 (rústica 2012)",1000,"libro/editor","no","https://www.penguin.co.uk/books/179468/the-penguin-guide-to-the-1000-finest-classical-recordings/9780141399751","Clásica","verificada","Última guía Penguin de clásica."),
("C03","Penguin Guide — Rosettes","Penguin Guide to Recorded Classical Music","ediciones hasta 2010",400,"libro/editor","no","https://www.prestomusic.com/classical/awards/penguin-rosettes","Clásica","verificada","Distinción, no lista: se usa como marca de calidad (+desempate)."),
("C04","Gramophone Recording of the Year","Gramophone","1977–2025 (anual)",49,"panel","no","https://gramophone.co.uk/feature/gramophones-recordings-of-the-year-2000-2014","Clásica","verificada","Un disco por año; jurado de críticos."),
("C05","250 Greatest Recordings of All Time","Gramophone (35 músicos)","may-2021",250,"panel","?","https://gramophone.co.uk/features/focus/greatest-recordings-of-all-time-chosen-by-leading-musicians","Clásica","verificada","Orden a confirmar."),
("C06","The 50 Greatest Recordings of All Time","BBC Music Magazine (voto de críticos)","fecha a confirmar",50,"panel","sí","https://www.classical-music.com/article/50-greatest-recordings-all-time","Clásica","verificada",""),
("C07","Building a Library — First Choice","BBC Radio 3","1999–2024 (planilla BAL_1999-2024)",None,"libro/editor","no","https://www.prestomusic.com/classical/awards/building-a-library","Clásica","verificada","Una 1.ª elección por obra: ideal para 'obra + grabación de referencia'."),
("C08","Diapason d'Or de l'Année","Diapason + France Musique","anual",None,"panel","no","https://en.wikipedia.org/wiki/Diapason_d%27Or","Clásica","verificada","Mayormente grabaciones recientes."),
# ── 6. Popularidad ──
("P01","Top 100 Albums (unidades certificadas)","RIAA (EE. UU.)","vigente",100,"ventas","sí","https://en.wikipedia.org/wiki/List_of_best-selling_albums_in_the_United_States","desempate","verificada","Solo EE. UU.; incluye recopilaciones."),
("P02","Greatest of All Time Billboard 200 Albums","Billboard","1963–2015 (actualizaciones posteriores a confirmar)",200,"ventas","sí","https://www.billboard.com/charts/greatest-billboard-200-albums","desempate","verificada","Puntaje por semanas en el chart. #1 21 (Adele)."),
("P03","Top Latin Albums — más semanas en el #1","Billboard","1993–2018",20,"ventas","sí","https://en.wikipedia.org/wiki/Top_Latin_Albums","desempate (latino)","verificada",""),
]

DESC = [
("X01","Rolling Stone 500 (ediciones 2003/2012)","Reemplazada por la de 2020/2023."),
("X02","Uncut 200 Greatest Albums (feb-2016)","Reemplazada por la de 500 (dic-2024) del mismo medio."),
("X03","Pitchfork Top 100 of the 1990s (2003)","Reemplazada por la de 2022."),
("X04","Rolling Stone 40 Greatest Punk Albums (2016)","Reemplazada por la de 100 (2026)."),
("X05","Mixmag Best dance albums of all time (1996)","Antigua; se usa la de 2018."),
("X06","Mojo Readers 100 (1996)","Voto de lectores antiguo y redundante con Mojo 1995."),
("X07","Gramophone Hall of Fame","Lista de personas, no de grabaciones (sirve solo para marcar 'hitos')."),
("X08","Al Borde · 250 discos del rock iberoamericano","No se pudo verificar existencia ni edición."),
("X09","Rockdelux · 300 mejores discos del siglo XX","No se pudo verificar en esta sesión."),
("X10","Pitchfork 'K-pop mejor puntuado'","No es una lista: son puntajes de reseñas sueltas."),
("X11","WorldMusicViews 100 best reggae / Ranker / WatchMojo","Sin método verificable o voto abierto sin control."),
("X12","Listas de tango y folklore argentino","No se encontró ningún ranking de discos verificable (solo notas de 5–10 discos)."),
("X13","Música árabe, raï, gnawa, turca, persa","No se encontró ningún ranking de discos de crítica verificable."),
("X14","Asia del Sur (indostaní, carnática, filmi)","No se encontró ningún ranking de discos verificable."),
("X15","Calipso, soca, kompa, dancehall","No se encontró ningún ranking verificable (solo reggae)."),
("X16","Fado, flamenco, rebetiko, chanson, canzone (como géneros)","No se encontró ranking verificable por género; solo RS Italia y RS France (rock)."),
("X17","IFPI y rankings nacionales (CAPIF, etc.)","No verificados aún."),
("X18","DownBeat (jazz)","No se encontró una lista de discos con método verificable."),
("X19","Listas de soul/R&B de todos los tiempos","Solo listas por década (Complex 90s/2000s); el soul depende del canon general."),
]

def eff(m, o):
    p = PESO[m]
    if p is None: return ""
    return round(p * (0.5 if o == "no" else 1.0), 2)

cols = ["id","nombre","medio_autor","edicion_anio","n_discos","metodo","ordenada","url","cupos","estado","nota","peso_base","peso_efectivo"]
rows = [dict(zip(cols[:11], r), peso_base=PESO[r[5]] if PESO[r[5]] is not None else "a definir", peso_efectivo=eff(r[5], r[6]) if PESO[r[5]] is not None else "a definir") for r in S]
for r in rows:
    if r["ordenada"] == "?": r["nota"] = (r["nota"] + " Si no tiene orden, el peso se reduce a la mitad.").strip()

with open(OUT/"fuentes.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(OUT/"fuentes_descartadas.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id","fuente","motivo"]); w.writerows(DESC)
json.dump({"version":"fase1-v1","generado":str(datetime.date.today()),"pesos":PESO,"verificadas":rows,
           "descartadas":[dict(zip(["id","fuente","motivo"],d)) for d in DESC]},
          open(OUT/"fuentes.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

# resumen por cupo (≥2 fuentes)
CUPOS = ["Rock","Pop global","Soul/R&B","Hip-hop","Electrónica","Metal/punk","Jazz","Clásica","Blues/folk/country",
         "Latinoamérica","Caribe","África","Medio Oriente y N. África","Asia del Sur","Asia del Este","Europa no anglosajona","Bandas sonoras"]
spec = {"Rock":["todos"],"Pop global":["todos","K-pop"],"Soul/R&B":["todos"],"Hip-hop":["Hip-hop"],"Electrónica":["Electrónica"],
        "Metal/punk":["Metal/punk"],"Jazz":["Jazz"],"Clásica":["Clásica"],"Blues/folk/country":["Blues/folk/country"],
        "Latinoamérica":["Latinoamérica"],"Caribe":["Caribe"],"África":["África"],"Medio Oriente y N. África":["Medio Oriente"],
        "Asia del Sur":["Asia del Sur"],"Asia del Este":["Asia del Este"],"Europa no anglosajona":["Europa no anglosajona"],"Bandas sonoras":["Bandas sonoras"]}
res = {}
for c in CUPOS:
    ids = [r["id"] for r in rows if any(k in r["cupos"] for k in spec[c]) and not r["cupos"].startswith("todos") or (c in ("Rock","Soul/R&B") and r["cupos"].startswith("todos") and False)]
    res[c] = ids
json.dump(res, open(OUT/"cobertura_cupos.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows), "verificadas ·", len(DESC), "descartadas")
for c,i in res.items(): print(f"{c:28s} {len(i):2d}  {' '.join(i)}")
