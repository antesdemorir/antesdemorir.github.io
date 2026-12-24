"""Género musical de pantalla (uno por disco, sin géneros cruzados) y región.
Lo usan consenso.py (pisos por género dentro de cada cupo) y export_canon.py (pestañas de la app).
Fuentes del dato, en orden: corrección manual > lista de origen > etiqueta de Acclaimed Music > estilos/géneros Discogs > cupo.
"""
import re, unicodedata

ORDEN = ["Rock", "Pop", "Soul", "R&B", "Funk", "Disco", "Hip-hop", "Electrónica", "Metal", "Punk", "Jazz", "Blues", "Folk",
         "Country", "Reggae", "Salsa", "Tango", "Bossa nova", "Samba", "MPB", "Flamenco", "Afrobeat", "Músicas del mundo",
         "Clásica", "Bandas sonoras"]
REGIONES = ["Anglosajón", "Latinoamérica", "Caribe", "África", "Medio Oriente y N. África", "Asia del Sur", "Asia del Este",
            "Europa no anglosajona"]
# pisos por género dentro de los cupos combinados (los porcentajes de cada cupo no cambian)
PISOS = {"Blues": 20, "Folk": 20, "Country": 20, "Soul": 20, "R&B": 20, "Funk": 15, "Metal": 22, "Punk": 22}

def _n(s):
    return re.sub(r"[^a-z0-9& ]+", " ", unicodedata.normalize("NFKD", (s or "")).encode("ascii", "ignore").decode().lower()).strip()

# correcciones manuales por artista (o "artista||título") — criterio musicológico
_ART = {
 "Tango": ["astor piazzolla", "astor piazzolla & horacio ferrer", "carlos gardel", "anibal troilo", "osvaldo pugliese", "roberto goyeneche",
           "bajofondo", "gotan project", "susana rinaldi", "edmundo rivero", "julio sosa", "horacio salgan"],
 "Folk": ["mercedes sosa", "atahualpa yupanqui", "ariel ramirez", "leon gieco", "victor jara", "violeta parra", "silvio rodriguez",
          "pablo milanes", "joan manuel serrat", "inti illimani", "quilapayun", "chabuca granda", "simon diaz", "facundo cabral",
          "los jaivas", "chavela vargas", "lhasa de sela", "planxty", "the chieftains", "van morrison & the chieftains", "jacques brel",
          "fabrizio de andre", "shirley collins and the albion country band", "le mystere des voix bulgares", "cesaria evora",
          "amalia rodrigues", "dulce pontes", "madredeus", "lila downs", "susana baca", "juana molina", "gustavo santaolalla"],
 "Salsa": ["willie colon", "willie colon & ruben blades", "ruben blades", "hector lavoe", "fania all stars", "celia cruz",
           "eddie palmieri", "ray barretto", "el gran combo de puerto rico", "oscar d leon", "joe arroyo", "grupo niche",
           "tito puente", "machito", "johnny pacheco", "cheo feliciano", "ismael rivera", "la sonora ponceña", "sonora poncena",
           "richie ray & bobby cruz", "larry harlow", "irakere", "los van van", "buena vista social club"],
 "Bossa nova": ["joao gilberto", "antonio carlos jobim", "antonio carlos jobim & vinicius de moraes", "elis regina & antonio carlos jobim",
                "frank sinatra and antonio carlos jobim", "stan getz and joao gilberto", "nara leao", "sergio mendes & brasil 66",
                "astrud gilberto", "baden powell & vinicius de moraes", "os afro sambas"],
 "Samba": ["cartola", "jorge ben", "jorge ben jor", "novos baianos", "os novos baianos", "paulinho da viola", "martinho da vila",
           "clara nunes", "beth carvalho", "zeca pagodinho", "tom ze", "nelson cavaquinho", "candeia", "alcione"],
 "MPB": ["caetano veloso", "gilberto gil", "chico buarque", "milton nascimento", "milton nascimento & lo borges", "elis regina",
         "gal costa", "maria bethania", "djavan", "joao bosco", "tim maia", "secos & molhados", "marisa monte", "jards macale",
         "gilberto gil & jorge ben", "various artists tropicalia ou panis et circencis", "os mutantes", "lo borges", "ney matogrosso",
         "belchior", "fagner", "alceu valenca", "ze ramalho", "luiz gonzaga", "rita lee", "arnaldo baptista", "seu jorge"],
 "Flamenco": ["lole y manuel", "enrique morente & lagartija nick", "paco de lucia", "camaron", "camaron de la isla", "paco de lucia", "pata negra", "veneno", "ketama", "ketama toumani diabate & danny thompson",
              "enrique morente", "kiko veneno", "rosalia", "lole y manuel"],
 "Afrobeat": ["fela kuti", "fela anikulapo kuti", "tony allen", "ebo taylor", "william onyeabor", "orlando julius", "antibalas", "seun kuti"],
 "Reggae": ["bob marley and the wailers", "the wailers", "toots and the maytals", "peter tosh", "bunny wailer", "burning spear",
            "culture", "lee perry", "the upsetters", "king tubby", "augustus pablo", "black uhuru", "jimmy cliff", "big youth", "u roy",
            "linton kwesi johnson", "steel pulse", "the abyssinians", "the congos", "max romeo & the upsetters", "buju banton",
            "sizzla", "the mighty diamonds", "ub40", "desmond dekker", "gregory isaacs", "dennis brown", "chaka demus & pliers",
            "yabby you", "keith hudson", "junior murvin", "the heptones", "israel vibration"],
 "Músicas del mundo": ["umm kulthum", "fairuz", "nusrat fateh ali khan", "nusrat fateh ali khan & michael brook", "ravi shankar",
                       "ravi shankar & yehudi menuhin", "ali akbar khan", "shivkumar sharma brijbhushan kabra & hariprasad chaurasia",
                       "abida parveen", "master musicians of jajouka", "hamza el din", "ali hassan kuban", "abdel gadir salim",
                       "kayhan kalhor & erdal erzincan", "ofra haza", "cheikha rimitti", "ladysmith black mambazo", "mahlathini and the mahotella queens",
                       "toumani diabate", "ali farka toure", "ali farka toure with ry cooder", "ali farka toure ry cooder", "baaba maal & mansour seck",
                       "baaba maal mansour seck", "konono no 1", "mbongwana star", "babatunde olatunji", "mulatu astatke", "mahmoud ahmed",
                       "various artists ethiopiques", "tinariwen", "bombino", "oumou sangare", "salif keita", "youssou n dour", "orchestra baobab",
                       "franco", "franco & le tpok jazz", "le tpok jazz", "koffi olomide", "zakir hussain", "shakti with john mclaughlin",
                       "the gabby pahinui hawaiian band", "amadou & mariam", "amadou and mariam", "rokia traore", "angelique kidjo",
                       "miriam makeba", "khaled", "rachid taha", "souad massi", "omar souleyman", "selda", "erkin koray", "ilaiyaraaja",
                       "ananda shankar", "indian ocean", "mahmoud guinia", "cheb khaled", "ziad rahbani", "anouar brahem", "rabih abou khalil",
                       "ghulam mohammed", "naushad", "s d burman", "r d burman", "a r rahman", "sakamoto ryuichi"],
}
_ART2 = {
 "Hip-hop": ["iam", "racionais mc s", "wos", "mc solaar", "supreme ntm", "sabotage", "emicida", "canserbero", "control machete", "orishas"],
 "Pop": ["lucio battisti", "franco battiato", "francoise hardy", "jane birkin & serge gainsbourg", "serge gainsbourg", "culture club", "julieta venegas", "roberto carlos", "nathy peluso", "sezen aksu", "burna boy", "wizkid", "rema", "black sherif", "asa", "sauti sol",
         "yoo jae ha", "lee sang eun", "eoddeonnal", "kim hyun chul", "lee moon sae", "yumi arai", "eiichi ohtaki", "cornelius", "robyn",
         "michel polnareff", "christine and the queens", "la femme", "benjamin biolay", "lucio dalla", "carlos vives", "alaska y dinarama",
         "brenda fassie", "fally ipupa", "mayra andrade"],
 "Rock": ["heroes del silencio", "triana", "vasco rossi", "area", "kino", "the plastic people of the universe", "omega", "einsturzende neubauten", "rita lee", "rita lee & tutti frutti", "erasmo carlos", "os mutantes", "secos & molhados", "arnaldo baptista", "los fabulosos cadillacs",
          "erkin koray", "baris manco", "selda", "mashrou leila", "junoon", "indian ocean", "happy end", "rc succession", "deulgukhwa",
          "shin joong hyun & yeopjeondeul", "sanullim", "fishmans", "sadistic mika band", "n ex t", "eikichi yazawa", "the jacks", "motoharu sano",
          "manu chao", "mano negra", "phoenix", "noir desir", "tocotronic", "gabinete caligari", "los planetas", "radio futura", "pfm", "magma",
          "ton steine scherben", "nina hagen band", "can", "neu", "faust", "amon duul ii", "songhoy blues", "tamikrest", "bombino"],
 "Punk": ["the blue hearts", "berurier noir"],
 "Metal": ["sepultura", "rata blanca", "v8", "hermetica", "almafuerte", "kvelertak", "mayhem", "darkthrone", "emperor", "bathory",
           "meshuggah", "opeth", "gojira", "celtic frost", "sodom", "scorpions", "behemoth"],
 "Electrónica": ["yellow magic orchestra", "sun el musician", "jean michel jarre", "manuel gottsching", "deutsch amerikanische freundschaft"],
 "Funk": ["banda black rio", "los amigos invisibles"],
 "Soul": ["tim maia"],
 "Samba": ["dorival caymmi"],
 "MPB": ["luiz melodia", "karnak", "tribalistas", "walter franco", "arrigo barnabe", "vários caetano gil", "varios caetano gil"],
 "Jazz": ["sons of kemet", "sarah vaughan", "ella fitzgerald", "billie holiday", "krzysztof komeda", "jan johansson", "esbjorn svensson trio", "moacir santos", "anouar brahem", "rabih abou khalil", "hugh masekela", "richard bona", "shakti with john mclaughlin", "zakir hussain",
          "sabu martinez", "mulatu astatke"],
 "Reggae": ["alpha blondy"],
 "Folk": ["fabrizio de andre", "paolo conte", "jose afonso", "amalia rodrigues", "madredeus", "han dae soo", "kim min ki", "jang pil soon", "jacques brel", "natalia lafourcade", "joan manuel serrat"],
 "Bandas sonoras": ["naushad", "ghulam mohammed", "s d burman", "a r rahman", "r d burman"],
}
for g, l in _ART2.items():
    for a in l: _ART.setdefault(g, []).append(a)
for g in _ART2:   # _ART2 corrige a _ART: sacar de otros géneros
    for a in _ART2[g]:
        for g2 in _ART:
            if g2 != g and a in _ART[g2]: _ART[g2].remove(a)
ART = {_n(a): g for g, l in _ART.items() for a in l}
_TIT = {  # por "artista||título" cuando el artista hace varios géneros
 "Rock": ["elvis presley||from elvis in memphis", "elvis presley||the sun sessions", "elvis presley||elvis presley", "tom waits||bone machine",
          "purple mountains||purple mountains", "nine inch nails||the downward spiral", "red hot chili peppers||blood sugar sex magik", "the velvet underground||the velvet underground & nico",
          "talking heads||remain in light", "television||marquee moon", "the stooges||fun house", "mc5||kick out the jams", "roxy music||for your pleasure",
          "prince and the revolution||purple rain", "david bowie||station to station", "todd rundgren||a wizard a true star",
          "van morrison||moondance", "u2||the joshua tree", "led zeppelin||led zeppelin iv", "santana||abraxas", "santana||santana", "the clash||london calling"],
 "Electrónica": ["fever ray||plunge", "air||the virgin suicides"],
 "Punk": ["refused||the shape of punk to come", "patti smith||horses", "new york dolls||new york dolls", "wire||pink flag"],
 "Jazz": ["john zorn||naked city"],
 "Hip-hop": ["beastie boys||ill communication", "dizzee rascal||boy in da corner", "the streets||original pirate material",
             "the streets||a grand don t come for free", "m i a||arular", "m i a||kala"],
 "Metal": ["ozzy osbourne||blizzard of ozz", "metallica||ride the lightning", "metallica||kill em all", "sepultura||chaos a d",
           "system of a down||toxicity", "guns n roses||appetite for destruction", "rage against the machine||rage against the machine"],
 "Funk": ["parliament||funkentelechy vs the placebo syndrome", "thundercat||drunk", "dr john||gris gris", "james brown||sex machine", "james brown||star time", "earth wind & fire||that s the way of the world",
          "sly and the family stone||there s a riot goin on", "sly and the family stone||stand", "the isley brothers||3 3",
          "herbie hancock||head hunters"],
 "Disco": ["donna summer||love to love you baby", "donna summer||bad girls", "chic||risque", "chic||c est chic", "sister sledge||we are family", "diana ross||diana",
           "bee gees||saturday night fever", "giorgio moroder||from here to eternity"],
 "R&B": ["soul ii soul||club classics vol one keep on movin", "janet jackson||control", "janet jackson||rhythm nation 1814", "janet jackson||the velvet rope", "janet jackson||janet",
         "frank ocean||blonde", "frank ocean||channel orange", "d angelo and the vanguard||black messiah", "d angelo||voodoo", "d angelo||brown sugar",
         "janelle monae||dirty computer", "anderson paak||malibu", "soul ii soul||club classics vol one keep on movin", "solange||when i get home",
         "solange||a seat at the table", "mary j blige||what s the 411", "mary j blige||my life", "beyonce||lemonade", "beyonce||beyonce",
         "whitney houston||whitney houston", "sade||diamond life", "sade||love deluxe"],
 "Soul": ["sam cooke||night beat", "etta james||tell mama", "etta james||at last", "ray charles||modern sounds in country and western music",
          "amy winehouse||back to black", "blood sweat and tears||blood sweat and tears",
          "terence trent d arby||introducing the hardline according to terence trent d arby"],
 "Country": ["lucinda williams||lucinda williams", "lucinda williams||car wheels on a gravel road", "the chicks||fly", "gram parsons||gp",
             "shania twain||come on over", "hank williams||40 greatest hits", "the nitty gritty dirt band||will the circle be unbroken",
             "john hiatt||bring the family", "johnny cash||at san quentin", "johnny cash||at folsom prison", "johnny cash||american iii solitary man",
             "johnny cash||american recordings", "willie nelson||stardust", "taylor swift||fearless", "the byrds||sweetheart of the rodeo"],
 "Blues": ["junior wells chicago blues band||hoodoo man blues", "stevie ray vaughan and double trouble||texas flood",
           "b b king||live at the regal", "john mayall||blues breakers with eric clapton", "john mayall||blues breakers"],
 "Folk": ["mount eerie||a crow looked at me", "tom waits||closing time", "bob dylan||the freewheelin bob dylan", "bob dylan||blood on the tracks",
          "joni mitchell||blue", "leonard cohen||songs of leonard cohen", "nick drake||pink moon", "nick drake||five leaves left", "nick drake||bryter layter"],
 "Pop": ["abba||the visitors", "david bowie||let s dance", "various artists||a christmas gift for you from philles records phil spector",
         "abba||arrival", "abba||the definitive collection", "paul simon||graceland", "michael jackson||thriller", "michael jackson||bad", "michael jackson||off the wall"],
}
TIT = {}
for g, l in _TIT.items():
    for k in l:
        a, t = k.split("||"); TIT[_n(a) + "||" + _n(t)] = g

R = [  # (regex sobre etiquetas AM + estilos/géneros Discogs, género)
 (r"heavy metal|thrash|doom metal|death metal|black metal|sludge|grindcore|nu metal|stoner metal|industrial metal|metalcore|groove metal|speed metal|nwobhm|alternative metal|progressive metal|glam metal|rap metal|funk metal|power metal", "Metal"),
 (r"hardcore punk|punk rock|pop punk|skate punk|riot grrrl|\boi\b|melodic hardcore|street punk|(?<!post )(?<!art )(?<!dance )(?<!synth )(?<!proto )\bpunk\b(?! blues| revival)|garage punk|ska punk", "Punk"),
 (r"hip hop|\brap\b|trap|grime|boom bap|g funk|gangsta|turntablism", "Hip-hop"),
 (r"reggae|\bdub\b|dancehall|ragga|rocksteady|\bska\b|dub poetry", "Reggae"),
 (r"\bsalsa\b|\bson\b cubano|mambo|guaracha|boogaloo|descarga|timba|guaguanco", "Salsa"),
 (r"tango", "Tango"),
 (r"bossa nova", "Bossa nova"),
 (r"\bsamba\b|samba rock|pagode", "Samba"),
 (r"\bmpb\b|tropicalia", "MPB"),
 (r"flamenco|rumba flamenca", "Flamenco"),
 (r"afrobeat|highlife|\bjuju\b|afro funk", "Afrobeat"),
 (r"qawwali|\brai\b|mande|mbalax|hindustani|carnatic|arabic|morna|fado|gnawa|ethio|tishoumaren|mbube|soukous|rumba congolaise|tradi modern|slack key|celtic folk|irish folk|nguni|songhai|african", "Músicas del mundo"),
 (r"techno|\bhouse\b|\bidm\b|ambient|trip hop|drum and bass|drum n bass|jungle|dubstep|\belectro\b|big beat|downtempo|breakbeat|footwork|microhouse|uk garage|future garage|electronic|electroacoustic|musique concrete|progressive electronic|glitch|acid house|krautrock(?=.*electronic)", "Electrónica"),
 ("SOUL", None),
 (r"\bjazz\b|bebop|hard bop|cool jazz|free jazz|post bop|swing|big band|fusion|modal|soul jazz|avant garde jazz|third stream|vocal jazz|stride|dixieland", "Jazz"),
 (r"blues(?! rock)|delta blues|chicago blues|electric blues|piano blues|acoustic blues|country blues|texas blues|british blues|zydeco", "Blues"),
 (r"country(?! rock)|honky tonk|outlaw|bakersfield|bluegrass|nashville sound|alt country|western swing|cowboy|close harmony", "Country"),
 (r"\bfolk\b(?! rock| pop| punk)|folk revival|singer songwriter(?=.*folk)|chanson|canzone|nueva cancion|liedermacher|freak folk|chamber folk|psychedelic folk|contemporary folk|indie folk", "Folk"),
 (r"\bpop\b|synthpop|synth pop|dance pop|electropop|sophisti pop|europop|k pop|j pop|city pop|bubblegum|teen pop|french pop|new romantic|vocal\b|standards|traditional pop|show tunes|ballad", "Pop"),
]
def _soul(t):
    """familia soul: decide un solo género. Discogs suele listar 'Funk; Soul' juntos: eso es Soul."""
    t = t.replace("jazz funk", "").replace("soul jazz", "")
    if re.search(r"\bp funk\b|synth funk|minneapolis", t) or (re.search(r"\bfunk\b(?! metal| rock)", t) and not re.search(r"\bsoul\b|r&b|rhythm & blues", t)): return "Funk"
    if re.search(r"contemporary r&b|neo soul|new jack swing|alternative r&b|\brnb\b|quiet storm", t): return "R&B"
    if re.search(r"\bsoul\b|gospel|rhythm & blues|motown|doo wop|girl group|new orleans r&b", t): return "Soul"
    if re.search(r"\bdisco\b|nu disco|italo disco|hi nrg", t): return "Disco"
    if re.search(r"\bfunk\b(?! metal| rock)", t): return "Funk"
    return None

def genero(c, cupo, am="", raw=False):
    """c: dict con artist, album, genero (Discogs 'Genres | Styles'), rs_genre; cupo final; am: etiqueta Acclaimed Music."""
    a, t = _n(c.get("artist")), _n(c.get("album"))
    if cupo == "Clásica": return "Clásica"
    if cupo == "Bandas sonoras": return "Bandas sonoras"
    if a + "||" + t in TIT: return TIT[a + "||" + t]
    a1 = _n(re.split(r",|&| and | with ", (c.get("artist") or "").lower())[0])
    for k in (a, a1):
        if k in ART: return ART[k]
    src = set(c.get("fuentes", {}) or [])
    if src & {"R16"}: return "Salsa"
    if src & {"R18"}: return "Reggae"
    if src & {"R11"}: return "Blues"
    if src & {"R10"}: return "Country"
    if src & {"R21", "R14", "R12"} and not (c.get("genero") or c.get("am")): return "Rock"
    if "R07" in src or "R04" in src: return "Electrónica" if not c.get("genero") else None or "Electrónica"
    txt = _n(" ".join([am or c.get("am", "") or "", (c.get("genero") or "").split("|")[-1]]))
    full = _n(" ".join([txt, c.get("genero") or "", (c.get("rs_genre") or "").replace("Soul/R&B", "Soul")]))
    # rock como base: solo si la etiqueta fina no dice otra cosa
    aj = (lambda g: g) if raw else (lambda g: _ajuste(g, cupo))
    # si las etiquetas finas dicen rock, el disco es de rock (o metal/punk); no se pasa a pop, soul o electrónica por una etiqueta secundaria
    if re.search(ROCKSTY, txt):
        for rx, g in R[:2]:
            if re.search(rx, txt): return aj(g)
        if cupo == "Pop global": return "Pop"
        return aj("Rock") if raw or cupo not in ("Blues/folk/country", "Metal/punk", "Soul/R&B") else _ajuste("Rock", cupo)
    for paso, t in enumerate((txt, full)):
        for rx, g in R:
            # las etiquetas generales de Discogs («Blues», «Folk, World & Country») no alcanzan para decidir blues/folk/country
            if paso == 1 and g in ("Blues", "Folk", "Country", "Punk", "Metal"): continue
            if rx == "SOUL":
                g = _soul(t)
                if g: return aj(g)
            elif re.search(rx, t): return aj(g)
    if raw: return None
    return {"Pop global": "Pop", "Hip-hop": "Hip-hop", "Electrónica": "Electrónica", "Jazz": "Jazz", "Soul/R&B": "Soul",
            "Blues/folk/country": "Folk", "Metal/punk": "Punk", "Caribe": "Reggae", "África": "Músicas del mundo",
            "Medio Oriente y N. África": "Músicas del mundo", "Asia del Sur": "Músicas del mundo", "Asia del Este": "Pop"}.get(cupo, "Rock")

ROCKSTY = (r"\brock\b|new wave|post punk|britpop|grunge|shoegaze|\bindie\b|garage|\bbeat\b|glam|krautrock|noise|\bmod\b|power pop|"
           r"rockabilly|psychedelic|jangle|paisley|art punk|dream pop|slowcore|emo|math rock|post rock|madchester|baggy|pub rock|proto punk|no wave|freakbeat|merseybeat")

def _ajuste(g, cupo):
    # dentro de cupos combinados, el género tiene que ser uno de sus géneros
    if cupo == "Metal/punk" and g not in ("Metal", "Punk"): return "Punk" if g in ("Rock", "Pop") else "Metal"
    if cupo == "Soul/R&B" and g not in ("Soul", "R&B", "Funk", "Disco"): return "Soul"
    if cupo == "Blues/folk/country" and g not in ("Blues", "Folk", "Country"): return "Folk"
    return g

def region(cupo):
    return cupo if cupo in REGIONES else "Anglosajón"
