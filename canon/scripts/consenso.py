"""Fase 2 · consolida listas, unifica duplicados, calcula consenso y arma el canon provisorio.
Entrada: listas/*.txt (rank;artist;album;year[;extra]) + raw/rs_tidy.csv + raw/purarue (1001, NME, metadatos Discogs).
Salida: candidatos.csv, canon_provisorio.csv, control2_resumen.json
"""
import csv, re, json, unicodedata, collections, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generos import genero as genero_musical, region as region_de, PISOS

B = pathlib.Path(__file__).resolve().parent.parent
L = B / "listas"

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\[.*?\]|\(.*?(remaster|deluxe|edition|version).*?\)", "", s)
    s = s.replace("&", " and ")
    s = re.sub(r"^the\s+|\s+the\s+|[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

ALIAS_ART = {  # variantes de crédito → artista canónico
    "stan getz charlie byrd": "stan getz and charlie byrd", "ella fitzgerald louis armstrong": "ella fitzgerald and louis armstrong",
    "prince and revolution": "prince", "neil young and crazy horse": "neil young", "neil young with crazy horse": "neil young",
    "bob marley and wailers": "bob marley", "wailers": "bob marley", "elvis costello and attractions": "elvis costello",
    "nick cave and bad seeds": "nick cave", "iggy and stooges": "stooges", "genius gza": "gza", "j dilla jay dee": "j dilla",
    "eno": "brian eno", "missy misdemeanor elliott": "missy elliott", "snoop doggy dogg": "snoop dogg",
    "john lennon plastic ono band": "john lennon", "velvet underground and nico": "velvet underground",
    "d angelo and vanguard": "d angelo", "luis alberto spinetta credited to pescado rabioso": "pescado rabioso",
    "dave brubeck quartet": "dave brubeck", "bill evans trio": "bill evans", "stan getz and joao gilberto": "stan getz",
    "stan getz joao gilberto": "stan getz", "upsetters": "lee scratch perry", "lee scratch perry and upsetters": "lee scratch perry",
    "art blakey and jazz messengers": "art blakey", "captain beefheart and his magic band": "captain beefheart",
    "simon and garfunkel": "simon garfunkel", "flying burrito bros": "flying burrito brothers",
}
ALIAS_ALB = {"black sabbath vol 4": "vol 4", "live at apollo": "live at the apollo", "otis blue otis redding sings soul": "otis blue",
             "trans europa express trans europe express": "trans europe express", "beatles white album": "beatles",
             "die mensch maschine man machine": "man machine", "computerwelt computer world": "computer world",
             "metal box second edition": "metal box", "classics in jazz birth of cool": "birth of cool",
             "please please me introducing beatles": "please please me", "with beatles meet beatles": "with beatles",
             "tropicalia ou panis et circencis": "tropicalia ou panis et circensis", "re": "re", "ok computer": "ok computer"}

DALIAS = {"mothers": "mothersofinvention", "scottengel": "scottwalker", "johnprince": "johnprine", "lanadelray": "lanadelrey",
          "billevanstrio": "billevans", "countbasieorchestra": "countbasie", "peterbrotzmannoctet": "peterbrotzmann",
          "various": "variousartists", "alexanderspence": "alexanderskipspence", "johnmayall": "johnmayall",
          "originalsoundtrack": "variousartists", "missymisdemeanorelliott": "missyelliott", "snoopdoggydogg": "snoopdogg",
          "flyingburritobros": "flyingburritobrothers", "panditshivkumarsharma": "shivkumarsharma", "genius": "gza", "captainbeefheartandhismagicband": "captainbeefheart"}
DALB = {"janetjacksonsrhythmnation1814": "rhythmnation1814", "blacksabbathvol4": "vol4", "johnlennon": "plasticonoband", "transeuropeexpress": "transeuropaexpress", "arthurordeclineandfallofbritishempire": "arthur", "bluesbreakerswitheric": "bluesbreakers", "bluesbreakerswithericclapton": "bluesbreakers"}
def dkey(artist, album):
    """clave de unificación (más agresiva que key): artista principal + título sin subtítulos/ediciones, sin espacios"""
    a0 = unicodedata.normalize("NFKD", artist or "").encode("ascii", "ignore").decode().lower().replace(".", "").replace(" - ", ", ").replace("/", ", ").replace("-", " ")
    if not a0.startswith(("simon and", "simon &", "ike and", "ike &", "earth, wind")):
        a0 = re.split(r"\s*,\s*|\s+(?:&|and|with|featuring|feat)\s+", a0)[0]
    a = norm(a0).replace(" his orchestra", "").replace(" her trio", "").replace(" his magic band", "").replace(" ", "")
    a = DALIAS.get(a, a)
    t0 = unicodedata.normalize("NFKD", album or "").encode("ascii", "ignore").decode().lower().replace(".", "")
    t = re.sub(r"\(.*?\)|\[.*?\]", "", t0)
    t = t.split("/")[0] if t.split("/")[0].strip() else t
    t = t.split(":")[0] if len(t.split(":")[0].strip()) > 3 else t
    t = norm(t) or norm(re.sub(r"[\[\]()]", " ", t0))
    t = re.sub(r"\s*(vol|volume)\s*(1|one)$", "", t)
    t = re.sub(r"\s*(19|20)\d\d$", "", t).replace(" ", "")
    t = DALB.get(t, t)
    return DKEY.get(a + "||" + t, a + "||" + t)
DKEY = {"beegees||saturdaynightfever": "variousartists||saturdaynightfever"}

def key(artist, album):
    a = norm(artist); a = ALIAS_ART.get(a, a)
    t = norm(album); t = ALIAS_ALB.get(t, t)
    t = re.sub(r"\s*(vol|volume)\s*1$", "", t)
    return a + "||" + t

# ── fuentes: (archivo, id, peso, N, ordenada, cupo_forzado) ──
FUENTES = [
    ("A01_acclaimed_001_400.txt", "A01", 0.5, 3000, True, None),
    ("A01_acclaimed_401_800.txt", "A01", 0.5, 3000, True, None),
    ("A01_acclaimed_801_1150.txt", "A01", 0.5, 3000, True, None),
    ("A01_acclaimed_1151_3000_sel.txt", "A01", 0.5, 3000, True, None),
    ("R04_mixmag_dance.txt", "R04", 0.8, 50, True, None),
    ("R10_rs_country_top20.txt", "R10", 0.8, 100, True, "Blues/folk/country"),
    ("R11_blues_hof.txt", "R11", 0.8, 100, False, "Blues/folk/country"),
    ("R02_rs_metal.txt", "R02", 0.8, 100, True, "Metal/punk"),
    ("R09_jazzwise_2006.txt", "R09", 0.8, 100, True, "Jazz"),
    ("R12_rs_argentina_top10.txt", "R12", 0.8, 100, True, "Latinoamérica"),
    ("R14_rs_rock_latino.txt", "R14", 0.8, 50, True, "Latinoamérica"),
    ("R15_rs_brasil.txt", "R15", 0.8, 100, True, "Latinoamérica"),
    ("R16_rs_salsa.txt", "R16", 0.8, 50, True, "Latinoamérica"),
    ("R18_mojo_reggae.txt", "R18", 0.8, 50, True, "Caribe"),
    ("R19_okayafrica_lectores.txt", "R19", 0.5, 100, False, "África"),
    ("R21_rs_japan_top40.txt", "R21", 0.8, 100, True, "Asia del Este"),
    ("R24_corea_melon2018_top40.txt", "R24", 0.8, 100, True, "Asia del Este"),
    ("R29_timeout_soundtracks.txt", "R29", 0.8, 101, True, None),
    # curaduría documentada (sin lista publicada verificable): peso 0.5, sin orden — ver notas_fase2.md
    ("K01_curaduria_mena.txt", "K01", 0.5, 100, False, "Medio Oriente y N. África"),
    ("K02_curaduria_asia_sur.txt", "K02", 0.5, 100, False, "Asia del Sur"),
    ("K03_curaduria_argentina.txt", "K03", 0.5, 100, False, "Latinoamérica"),
    ("K04_curaduria_europa.txt", "K04", 0.5, 100, False, "Europa no anglosajona"),
]

cand = {}
def add(src, w, N, ordered, pos, artist, album, year, cupo=None, extra=None):
    k = dkey(artist, album)
    c = cand.setdefault(k, {"artist": artist, "album": album, "year": year, "fuentes": {}, "cupo": None, "pais": None, "genero": ""})
    pts = w * ((N - pos + 1) / N) if ordered else w * 0.5
    if src not in c["fuentes"] or c["fuentes"][src][1] < pts:
        c["fuentes"][src] = (pos if ordered else None, round(pts, 4))
    if cupo and not c["cupo"]: c["cupo"] = cupo
    if extra and not c["pais"]: c["pais"] = extra
    if (not c["year"] or c["year"] in ("0", "")) and year: c["year"] = year

for f, sid, w, N, o, cupo in FUENTES:
    for line in open(L / f, encoding="utf-8"):
        p = line.rstrip("\n").split(";")
        if len(p) < 4: continue
        pos = int(p[0]) if p[0].isdigit() and int(p[0]) > 0 else 0
        cu = p[5] if len(p) > 5 and p[5] else (cupo if not (len(p) > 5) else None)
        if f.startswith("A01_acclaimed_1151"):   # 5.º campo = etiqueta de género de Acclaimed Music
            add(sid, w, N, o and pos > 0, pos, p[1], p[2], p[3][:4], cu, None)
            cand[dkey(p[1], p[2])].setdefault("am", p[4]); continue
        pa = p[4] if len(p) > 4 and p[4] else {"R12": "AR", "R15": "BR", "R21": "JP", "R24": "KR"}.get(sid)
        add(sid, w, N, o and pos > 0, pos, p[1], p[2], p[3][:4], cu, pa)

# RS 500 (2020)
for r in csv.DictReader(open(B / "raw/rs_tidy.csv", encoding="utf-8")):
    if r["rank_2020"] in ("", "NA"): continue
    add("G02", 1.0, 500, True, int(float(r["rank_2020"])), r["clean_name"], r["album"], r["release_year"])
    k = dkey(r["clean_name"], r["album"]); cand[k]["rs_genre"] = r["genre"]

# 1001 (ediciones combinadas, sin orden) y NME 500 (sin posiciones en esta fuente) + metadatos Discogs
meta = {}
for row in csv.reader(open(B / "raw/purarue/spreadsheet.csv", encoding="utf-8")):
    if len(row) < 11: continue
    alb, art, yr, reasons, genres, styles = row[1], row[2], row[3], row[5], row[9], row[10]
    k = dkey(art, alb); meta[k] = (genres, styles)
    if "1001 Albums" in reasons: add("G01", 0.8, 1001, False, 0, art, alb, yr)
    if "NME's 500" in reasons: add("G05", 1.0, 500, False, 0, art, alb, yr)
for k, c in cand.items():
    if k in meta: c["genero"] = meta[k][0] + " | " + meta[k][1]

# ── clásica: OBRA + GRABACIÓN. Clave = obra normalizada (una grabación por obra; la mejor puntuada queda) ──
def add_clas(src, w, N, ordered, pos, obra, interpretes, year=""):
    k = "CLAS||" + norm(obra.split("(")[0])
    c = cand.setdefault(k, {"artist": obra.split(":")[0].strip(), "album": obra, "year": year, "fuentes": {}, "cupo": "Clásica",
                            "pais": None, "genero": "Classical", "grabaciones": {}})
    pts = w * ((N - pos + 1) / N) if ordered else w * 0.5
    c["grabaciones"][interpretes] = c["grabaciones"].get(interpretes, 0) + pts
    if src not in c["fuentes"] or c["fuentes"][src][1] < pts: c["fuentes"][src] = (pos if ordered else None, round(pts, 4))
    if year and not c["year"]: c["year"] = year
for line in open(L / "C06_bbc_greatest_recordings.txt", encoding="utf-8"):
    p = line.rstrip("\n").split(";")
    add_clas("C06", 1.0, 50, True, int(p[0]), p[1], p[2], p[3][:4])
for line in open(L / "C05_gramophone250.txt", encoding="utf-8"):
    p = line.rstrip("\n").split(";")
    if len(p) == 2 and ":" in p[0]: add_clas("C05", 1.0, 250, False, 0, p[0], p[1])
for c in cand.values():
    if c.get("grabaciones"):
        c["referencia"] = max(c["grabaciones"].items(), key=lambda x: x[1])[0]
        c["artist"] = c["referencia"]

# ── región por artista (lo no anglosajón va a su región) — curado, ver notas ──
REG = {}
for reg, arts in {
 "Europa no anglosajona": ["kraftwerk","can","neu","serge gainsbourg","bjork","sigur ros","daft punk","air","justice","knife","fever ray","abba","jacques brel","edith piaf","fabrizio de andre","lucio battisti","franco battiato","paolo conte","amalia rodrigues","camaron de la isla","paco de lucia","rosalia","stereolab","phoenix","notwist","manu chao","faust","cluster","harmonia","ash ra tempel","popol vuh","tangerine dream","klaus schulze","amon duul ii","francoise hardy","jane birkin","mariza","madredeus","heroes del silencio","radio futura","kino","lucio dalla","mina","vangelis","esbjorn svensson trio","jan garbarek","jan johansson","krzysztof komeda","tomasz stanko","eberhard weber","peter brotzmann octet","kvelertak","mayhem","darkthrone","emperor","bathory","entombed","at the gates","meshuggah","opeth","nightwish","celtic frost","sodom","scorpions","gojira","refused","robyn","knife"],
 "Latinoamérica": ["buena vista social club","caetano veloso","os mutantes","jorge ben","joao gilberto","milton nascimento","gilberto gil","tom ze","sepultura","astor piazzolla","mercedes sosa","soda stereo","cafe tacvba","celia cruz","willie colon","ruben blades","hector lavoe","fania all stars","eddie palmieri","tito puente","bad bunny","calle 13","los fabulosos cadillacs","natalia lafourcade","jose jose","juan gabriel","selena","shakira","santana","novos baianos","chico buarque","elis regina","tim maia","gal costa","secos and molhados","cartola","racionais mc s","chico science and nacao zumbi","marisa monte","tribalistas"],
 "África": ["fela kuti","king sunny ade","ali farka toure","salif keita","youssou n dour","miriam makeba","hugh masekela","orchestra baobab","tinariwen","amadou and mariam","mulatu astatke","cesaria evora","franco","oumou sangare","burna boy","angelique kidjo","toumani diabate","konono no 1","manu dibango","ladysmith black mambazo","william onyeabor","various artists ethiopiques","mahlathini and mahotella queens","rokia traore","bombino","wizkid","baaba maal","koffi olomide"],
 "Caribe": ["bob marley","burning spear","congos","augustus pablo","lee scratch perry","toots and maytals","peter tosh","culture","king tubby","gregory isaacs","black uhuru","bunny wailer","jimmy cliff","sizzla","buju banton","prince buster","skatalites","u roy","big youth","max romeo","mighty sparrow","lord kitchener"],
 "Asia del Este": ["yellow magic orchestra","happy end","haruomi hosono","ryuichi sakamoto","cornelius","boredoms","fishmans","tatsuro yamashita","mariya takeuchi","taeko onuki","pizzicato five","shiina ringo","utada hikaru","seo taiji and boys","bts","shin joong hyun","faye wong","teresa teng","jay chou","sandii and sunsets","merzbow","flower travellin band","les rallizes denudes"],
 "Asia del Sur": ["ravi shankar","nusrat fateh ali khan","ali akbar khan","lata mangeshkar","asha bhosle","r d burman","a r rahman","zakir hussain","bismillah khan","m s subbulakshmi"],
 "Medio Oriente y N. África": ["umm kulthum","fairuz","abdel halim hafez","khaled","rachid taha","cheb khaled","ofra haza","mohammed abdel wahab","dalida","omar souleyman","master musicians of jajouka","cheikha rimitti","googoosh","mohammad reza shajarian","erkin koray","baris manco","selda","sezen aksu"],
}.items():
    for a in arts: REG[a] = reg

OVR = {  # cupo curado: discos sin metadatos de género (solo Acclaimed Music) y correcciones puntuales de etiqueta
 "Rock": ["u2||joshua tree"],
 "Soul/R&B": ["james brown||live at apollo","janelle monae||dirty computer","soul ii soul||club classics vol one keep on movin","prince||parade","sam cooke||live at harlem square club 1963"],
 "Hip-hop": ["run d m c||raising hell","run d m c||run d m c","vince staples||summertime 06","mos def||black on both sides"],
 "Electrónica": ["arca||arca","jamie xx||in colour","underworld||dubnobasswithmyheadman","disclosure||settle","boards of canada||geogaddi","aphex twin||richard d james album","chromatics||kill for love","portishead||portishead","lcd soundsystem||lcd soundsystem","postal service||give up","m83||hurry up we re dreaming"],
 "Pop global": ["paul simon||graceland","lana del rey||norman fucking rockwell","lana del rey||born to die","carly rae jepsen||e mo tion","grimes||art angels","madonna||madonna","madonna||like a virgin","various artists||a christmas gift for you from philles records phil spector","prefab sprout||steve mcqueen two wheels good","fka twigs||magdalene"],
 "Jazz": ["thelonious monk||genius of modern music volume one","benny goodman||famous 1938 carnegie hall jazz concert","quintet||jazz at massey hall","john coltrane||my favorite things","bill evans||waltz for debby","miles davis||porgy and bess"],
 "Clásica": ["steve reich||music for 18 musicians"],
 "Bandas sonoras": ["original broadway cast||west side story","original soundtrack||saturday night fever"],
 "Blues/folk/country": ["joni mitchell||blue","gram parsons||gp","woody guthrie||dust bowl ballads","johnny cash||at san quentin","bob dylan||nashville skyline","john mayall||blues breakers with eric clapton","john hiatt||bring family"],
}
OVRK = {k: cup for cup, ks in OVR.items() for k in ks}
# artistas cuyo cupo natural contradice la etiqueta Discogs (p. ej. pop etiquetado Electronic): se fuerza
FORZADO = {norm(a): "Pop global" for a in ["madonna","kate bush","cyndi lauper","whitney houston","adele","george michael","taylor swift","britney spears","lady gaga","harry styles","dusty springfield","a-ha","the human league","carpenters","tears for fears","depeche mode","rihanna","lorde","billie eilish","abba","pet shop boys","eurythmics","robyn","kylie minogue","charli xcx","dua lipa","olivia rodrigo","sabrina carpenter","chappell roan","michael jackson"]}
FORZADO.update({norm(a): "Soul/R&B" for a in ["sade","beyonce","frank ocean","sza","janet jackson"]})
# cupo por artista para discos sin metadatos (solo Acclaimed Music); criterio musicológico, ver notas_fase2.md
ART_CUPO = {}
for cup, arts in {
 "Pop global": ["frank sinatra","judy garland","feist","sky ferreira","st vincent","robyn","pet shop boys","eurythmics","soft cell","frankie goes to hollywood","abba","ronettes","laurie anderson","blue nile","kd lang","k d lang","nilsson","sinead o connor","damien rice","carly rae jepsen","lorde","taylor swift","charli xcx","kylie minogue","george michael","whitney houston","adele","beyonce","rihanna","dua lipa","olivia rodrigo","billie eilish","lady gaga","britney spears","cyndi lauper","tears for fears","depeche mode","new order","human league","duran duran","a ha","talk talk","prefab sprout","everything but the girl","sade","kate bush","annie lennox","fleetwood mac","carpenters","burt bacharach","dusty springfield","scott walker"],
 "Soul/R&B": ["james brown","sam cooke","supremes","curtis mayfield","ike and tina turner","neville brothers","solange","weeknd","anita baker","mary j blige","isley brothers","o jays","smokey robinson and miracles","etta james","ray charles","donna summer","chic","janet jackson","anderson paak"],
 "Hip-hop": ["chance rapper","tyler creator","vince staples","cannibal ox","jay z and kanye west","last poets","noname","shabazz palaces","death grips","cardi b","2pac","lil wayne","clipse","mobb deep","cypress hill","ll cool j","ghostface killah","arrested development","missy elliott","kanye west","de la soul","a tribe called quest"],
 "Electrónica": ["orbital","four tet","lfo","klf","caribou","fennesz","hercules and love affair","cut copy","hot chip","oneohtrix point never","fuck buttons","rapture","throbbing gristle","tangerine dream"],
 "Jazz": ["bud powell","charles mingus","duke ellington","ella fitzgerald and louis armstrong","erroll garner","gil evans","lennie tristano","miles davis","stan getz and charlie byrd","thelonious monk","thelonious monk with john coltrane","peter brotzmann","wes montgomery","lee morgan","horace silver","andrew hill","max roach","sun ra","clifford brown and max roach","sarah vaughan","weather report"],
 "Clásica": ["terry riley"],
 "Blues/folk/country": ["emmylou harris","johnny cash","junior wells chicago blues band","stevie ray vaughan and double trouble","karen dalton","robert plant and alison krauss","simon and garfunkel","gillian welch","john prine","willie nelson","steve earle","lucinda williams","cowboy junkies","linda ronstadt","jayhawks","albert king","muddy waters","billy bragg and wilco","ry cooder"],
 "Metal/punk": ["tool","pantera","stiff little fingers","damned","saints","new york dolls","heartbreakers","richard hell and voidoids","refused","metallica","ozzy osbourne","kiss","def leppard","guns n roses","faith no more","rage against machine","big black"],
 "Europa no anglosajona": ["les rita mitsouko","alain bashung","miossec","noir desir","blumfeld","fehlfarben","mano negra","le mystere des voix bulgares","sigur ros","fever ray","tocotronic","element of crime","benjamin biolay","michel polnareff","magma","pfm","mc solaar","supreme ntm","berurier noir","deutsch amerikanische freundschaft","trio","nina hagen band","ton steine scherben","alaska y dinarama","gabinete caligari","los planetas","pata negra","veneno","kiko veneno","ketama","camaron","joan manuel serrat","einsturzende neubauten","jean michel jarre","manuel gottsching","christine and the queens","la femme","dominique a","lucio dalla","fabrizio de andre","el guincho","bilderbuch","jens lekman","hakan hellstrom","mouse on mars","kruder and dorfmeister","ricardo villalobos","todd terje","lindstrom","roykopp","royksopp","the field","luomo","dungen","motorpsycho","turbonegro","herman brood and his wild romance","urban dance squad","deus","bettie serveert","dirty three"],
}.items():
    for a in arts: ART_CUPO[norm(a)] = cup
POPSTY = ("synth-pop","europop","ballad","vocal","disco","dance-pop","teen pop","indie pop","chanson","schlager","k-pop","j-pop","city pop","soft rock")
ROCKSTY = ("hard rock","prog","psychedelic rock","garage","punk","grunge","alternative rock","indie rock","blues rock","classic rock","art rock","krautrock","noise","shoegaze","post-punk","folk rock","rock & roll","glam")
# artistas anglosajones que entraron por listas de reggae/África pero no son de esa región (la regla del brief es por origen)
ANGLO = {"primal scream": "Rock", "the specials": "Rock", "specials": "Rock", "the clash": "Rock", "clash": "Rock", "ub40": "Rock",
         "m i a": "Hip-hop", "mia": "Hip-hop", "outkast": "Hip-hop", "malcolm mclaren": "Pop global", "jungle brothers": "Hip-hop",
         "the bug": "Electrónica", "bug": "Electrónica", "steel pulse": "Rock", "the slits": "Rock", "slits": "Rock",
         "culture club": "Pop global", "sade": "Soul/R&B", "sons of kemet": "Jazz", "finley quaye": "Soul/R&B", "kali uchis": "Soul/R&B"}
def cupo_por_genero(c):
    _a1 = norm(re.split(r",|&| and | with ", (c["artist"] or "").lower())[0])
    if _a1 in ANGLO or norm(c["artist"]) in ANGLO: return ANGLO.get(_a1) or ANGLO[norm(c["artist"])]
    if c.get("cupo"): return c["cupo"]
    k0 = key(c["artist"], c["album"])
    if k0 in OVRK: return OVRK[k0]
    a = k0.split("||")[0]
    if a in REG: return REG[a]
    a1 = norm(re.split(r",|&| and | with ", (c["artist"] or "").lower())[0])
    if a1 in REG: return REG[a1]
    if re.search(r"hindustani|carnatic|indian classical|raga|qawwali", (c.get("genero") or "").lower()): return "Asia del Sur"
    if re.search(r"african|afrobeat|highlife|mbalax|soukous|desert blues|juju", (c.get("genero") or "").lower()): return "África"
    if a in FORZADO: return FORZADO[a]
    if not (c.get("genero") or "").strip() and not c.get("rs_genre") and a in ART_CUPO: return ART_CUPO[a]
    g = (c.get("genero") or "") + " " + (c.get("rs_genre") or "")
    gl = g.lower()
    gen = set(x.strip() for x in (c.get("genero") or "").split("|")[0].split(";") if x.strip())
    sty = (c.get("genero") or "").split("|")[-1].lower()
    if "Classical" in gen and not gen & {"Rock","Pop","Electronic","Jazz"}: return "Clásica"
    if "Stage & Screen" in gen and not gen & {"Rock","Pop","Funk / Soul","Hip Hop"}: return "Bandas sonoras"
    if "Rock" in gen and not any(s in sty for s in POPSTY) and "Hip Hop" not in gen and "Jazz" not in gen and "Reggae" not in gen:
        if re.search(r"heavy metal|thrash|doom metal|black metal|death metal|speed metal|sludge|grindcore|nu metal|hardcore|punk", sty) and "post-punk" not in sty and "pop punk" not in sty: return "Metal/punk"
        return "Rock"
    if "reggae" in gl: return "Caribe"
    if "latin" in gl and "rock" not in gl: return "Latinoamérica"
    if "hip hop" in gl or "hip-hop" in gl: return "Hip-hop"
    if "jazz" in gl and "rock" not in gl and "pop" not in gl: return "Jazz"
    if re.search(r"heavy metal|thrash|doom|black metal|death metal|punk|hardcore|metal", gl) and "post-punk" not in gl: return "Metal/punk"
    if "electronic" in gl and "rock" not in gl: return "Electrónica"
    if "funk / soul" in gl or "soul" in gl or "funk/disco" in gl or "r&b" in gl: return "Soul/R&B"
    if "blues" in gl and "rock" not in gl: return "Blues/folk/country"
    if "folk, world, & country" in gl or "country" in gl or "folk" in gl: return "Blues/folk/country"
    if "pop" in gl and ("rock" not in gl or any(x in sty for x in POPSTY)) and not any(x in sty for x in ROCKSTY): return "Pop global"
    return "Rock"

# consenso
for c in cand.values():
    pts = [v[1] for v in c["fuentes"].values()]
    c["consenso"] = round(sum(pts) + 0.1 * max(0, len(pts) - 1), 4)
    c["cupo"] = cupo_por_genero(c)
    # cupos combinados: si el género real del disco no es de esa familia, el disco va al cupo de su género
    FAM = {"Blues/folk/country": {"Blues", "Folk", "Country"}, "Metal/punk": {"Metal", "Punk"}, "Soul/R&B": {"Soul", "R&B", "Funk", "Disco"}}
    if c["cupo"] in FAM:
        crudo = genero_musical(c, None, c.get("am", ""), raw=True)
        forzado = any(s in c["fuentes"] for s in ("R11", "R10", "R02"))
        if crudo not in FAM[c["cupo"]] and not (crudo is None and forzado):
            c["cupo"] = {"Pop": "Pop global", "Hip-hop": "Hip-hop", "Electrónica": "Electrónica", "Jazz": "Jazz",
                         "Metal": "Metal/punk", "Punk": "Metal/punk", "Blues": "Blues/folk/country", "Folk": "Blues/folk/country",
                         "Country": "Blues/folk/country", "Soul": "Soul/R&B", "R&B": "Soul/R&B", "Funk": "Soul/R&B",
                         "Disco": "Soul/R&B"}.get(crudo, "Rock")
    c["gm"] = genero_musical(c, c["cupo"], c.get("am", ""))
    # si el género musical contradice un cupo genérico (Rock / Pop global), el disco pasa al cupo de su género
    MOVER = {"Hip-hop": "Hip-hop", "Electrónica": "Electrónica", "Jazz": "Jazz", "Metal": "Metal/punk", "Punk": "Metal/punk",
             "Blues": "Blues/folk/country", "Folk": "Blues/folk/country", "Country": "Blues/folk/country",
             "Soul": "Soul/R&B", "R&B": "Soul/R&B", "Funk": "Soul/R&B", "Disco": "Soul/R&B"}
    if c["cupo"] in ("Rock", "Pop global") and c["gm"] in MOVER:
        c["cupo"] = MOVER[c["gm"]]
    elif c["cupo"] == "Rock" and c["gm"] == "Pop":
        c["cupo"] = "Pop global"
    try: c["y"] = int(str(c["year"])[:4])
    except: c["y"] = 0

# corrección por antigüedad: discos 2016+ se escalan contra su década
recientes = sorted([c["consenso"] for c in cand.values() if c["y"] >= 2016], reverse=True)
todos = sorted([c["consenso"] for c in cand.values()], reverse=True)
f = 1.0
if len(recientes) >= 20:
    f = min(2.0, statistics.mean(todos[:200]) / statistics.mean(recientes[:20]) * (20 / 200) ** 0) if False else min(2.0, todos[len(todos)//10] / max(recientes[len(recientes)//10], 1e-6))
for c in cand.values():
    c["consenso_aj"] = round(c["consenso"] * (f if c["y"] >= 2016 else 1.0), 4)

CUPOS = {"Rock":14,"Pop global":7,"Soul/R&B":6,"Hip-hop":6,"Electrónica":5,"Metal/punk":4,"Jazz":8,"Clásica":10,"Blues/folk/country":6,
         "Latinoamérica":12,"Caribe":3,"África":5,"Medio Oriente y N. África":2,"Asia del Sur":2,"Asia del Este":3,"Europa no anglosajona":5,"Bandas sonoras":2}
TOTAL = 1300
obj = {k: round(v * TOTAL / 100) for k, v in CUPOS.items()}

ARG = {"astor piazzolla","mercedes sosa","soda stereo","los fabulosos cadillacs","charly garcia","luis alberto spinetta","pescado rabioso","gustavo cerati","fito paez","andres calamaro","babasonicos","divididos","sumo","almendra","manal","moris","patricio rey y sus redonditos de ricota","serú giran","seru giran","sui generis","juana molina","gato barbieri","atahualpa yupanqui"}
def es_arg(c): return (c.get("pais") or "").upper() in ("AR","ARG","ARGENTINA") or key(c["artist"], c["album"]).split("||")[0] in ARG
MIN_ARG = round(0.04 * TOTAL)
orden = sorted(cand.values(), key=lambda c: -c["consenso_aj"])
por_art = collections.Counter(); sel = []; cnt = collections.Counter()
# piso Argentina (≥4% del total) dentro del cupo Latinoamérica: se reservan primero los mejores argentinos
for c in orden:
    if sum(1 for x in sel if es_arg(x)) >= MIN_ARG: break
    if c["cupo"] != "Latinoamérica" or not es_arg(c): continue
    a = key(c["artist"], c["album"]).split("||")[0]
    if por_art[a] >= 5: continue
    por_art[a] += 1; cnt[c["cupo"]] += 1; sel.append(c)
# pisos por género musical dentro de cada cupo combinado (no cambian los porcentajes de los cupos).
# Un piso nunca usa el lugar de un artista que corresponde a uno de sus 5 discos con más consenso.
_top5, _n5 = set(), collections.Counter()
for c in orden:
    a = key(c["artist"], c["album"]).split("||")[0]
    if _n5[a] < 5: _top5.add(id(c)); _n5[a] += 1
for g, piso in PISOS.items():
    for c in orden:
        if id(c) not in _top5: continue
        if sum(1 for x in sel if x["gm"] == g) >= piso: break
        if c in sel or c["gm"] != g: continue
        a = key(c["artist"], c["album"]).split("||")[0]
        if cnt[c["cupo"]] >= obj.get(c["cupo"], 0) or por_art[a] >= 5: continue
        por_art[a] += 1; cnt[c["cupo"]] += 1; sel.append(c)
for c in orden:
    if c in sel: continue
    clas = c["cupo"] == "Clásica" and c.get("grabaciones")
    a = ("COMP::" + norm(c["album"].split(":")[0])) if clas else key(c["artist"], c["album"]).split("||")[0]
    if cnt[c["cupo"]] >= obj.get(c["cupo"], 0): continue
    if por_art[a] >= (8 if clas else 5): continue
    por_art[a] += 1; cnt[c["cupo"]] += 1; sel.append(c)

def fila(c, i):
    return {"orden": i, "artista": c["artist"], "titulo": c["album"], "anio": c["y"], "cupo": c["cupo"], "consenso": c["consenso_aj"],
            "pais": c.get("pais") or "", "n_listas": len(c["fuentes"]), "listas": " ".join(f"{s}#{p[0]}" if p[0] else s for s, p in sorted(c["fuentes"].items())), "genero_discogs": c["genero"],
            "genero_musical": c["gm"], "region": region_de(c["cupo"]), "etiqueta_am": c.get("am", "")}
# si algún cupo quedó corto (sus discos pasaron al cupo de su género), los lugares libres van al mejor disco disponible de un cupo anglosajón
if len(sel) < TOTAL:
    for c in orden:
        if len(sel) >= TOTAL: break
        if c in sel or c["cupo"] not in ("Rock", "Pop global", "Soul/R&B", "Hip-hop", "Electrónica", "Metal/punk", "Jazz", "Blues/folk/country"): continue
        a = key(c["artist"], c["album"]).split("||")[0]
        if por_art[a] >= 5: continue
        por_art[a] += 1; cnt[c["cupo"]] += 1; sel.append(c)
# "casi entran": suplentes POR CUPO (hasta 15 en cada uno), para reemplazar los que no estén en TIDAL sin cambiar los cupos.
# Se calcula después del relleno, así ningún suplente repite un disco que ya entró.
sel_ids = {id(c) for c in sel}
afuera, por_cupo_sup, art_sup = [], collections.Counter(), collections.Counter(por_art)
for c in orden:
    if id(c) in sel_ids or por_cupo_sup[c["cupo"]] >= 15: continue
    clas = c["cupo"] == "Clásica" and c.get("grabaciones")
    a = ("COMP::" + norm(c["album"].split(":")[0])) if clas else key(c["artist"], c["album"]).split("||")[0]
    if art_sup[a] >= (8 if clas else 5): continue
    art_sup[a] += 1; por_cupo_sup[c["cupo"]] += 1; afuera.append(c)
with open(B / "candidatos.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(fila(orden[0], 1).keys())); w.writeheader()
    for i, c in enumerate(orden, 1): w.writerow(fila(c, i))
with open(B / "canon_provisorio.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(fila(orden[0], 1).keys())); w.writeheader()
    for i, c in enumerate(sel, 1): w.writerow(fila(c, i))
with open(B / "casi_entran.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(fila(orden[0], 1).keys())); w.writeheader()
    for i, c in enumerate(afuera, 1): w.writerow(fila(c, i))
res = {"candidatos": len(cand), "seleccionados": len(sel), "factor_recientes": round(f, 3), "argentina": sum(1 for x in sel if es_arg(x)), "piso_argentina": MIN_ARG,
       "por_cupo": {k: {"objetivo": obj[k], "cubiertos": cnt[k], "faltan": obj[k] - cnt[k]} for k in CUPOS}}
json.dump(res, open(B / "control2_resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
