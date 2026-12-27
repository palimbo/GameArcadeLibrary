# -*- coding: utf-8 -*-
"""
Il Gatto in Grembo - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py budino oggetti        # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py stanze:baita          # solo gli sprite del gruppo il cui nome contiene «baita»

Riusa costruisci.py (stessi modelli, stessi colori) e scrive in .prove/gattogrembo-sprite/grezzi/ (o in USCITA=<cartella>)
un PNG trasparente per ogni sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: ortografica, 55 gradi dall'alto. 1 unità dei modelli = 70 punti del canvas.
Pavimenti, tappeti e mobili hanno la pianta stirata di 1/sen(55): così un punto della stanza del motore sta sullo schermo
proprio dove dice Motore.sulloSchermo e i cerchi del rumore restano cerchi. Gli oggetti piccoli no (sembrerebbero alti).
Mano, topo e orecchio si girano sul canvas: mano e topo sono visti quasi a piombo, l'orecchio di faccia.
In orizzontale la stanza del motore è girata di 90 gradi in senso orario: per questo poltrona, braccio e mobili hanno
le versioni «-v» e «-o»; Budino è lo stesso, col muso sempre verso chi guarda.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Rz, Sc, T, blocco, mat, materiale, scatola  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "gattogrembo-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "32"))
PT = 70.0                                  # punti per unità
ALZATA = 55
S55, C55 = math.sin(math.radians(ALZATA)), math.cos(math.radians(ALZATA))
PIANTA = Sc(1, 1 / S55, 1)
LUCE = (0.42, 0.10, -1.0)                  # ombre verso destra e un filo in su
META = {}
FILTRO = ""


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def luci(calda=1.0):
    sc = bpy.context.scene
    C.mondo(sc, "#FFF1E2", 0.66)
    C.luce("lampada", 2.3 * calda, "#FFEACB", direzione=LUCE, ang=6)
    C.luce("riempi", 0.8, "#E6E8FA", direzione=(-0.15, 0.9, -0.5), ang=30)


def camera(x0, x1, v0, v1, u, alz, margine=0.03):
    """Camera ortografica: sullo schermo un punto sta a (x, y * sen + z * cos)."""
    sc = bpy.context.scene
    s, g = math.sin(math.radians(alz)), math.cos(math.radians(alz))
    su, dietro = Vector((0, s, g)), Vector((0, -g, s))
    x0, x1, v0, v1 = x0 - margine, x1 + margine, v0 - margine, v1 + margine
    rx, ry = max(8, math.ceil((x1 - x0) * u)), max(8, math.ceil((v1 - v0) * u))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / u
    cd.clip_start, cd.clip_end = 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + su * (v1 - ry / u / 2) + dietro * 80
    cam.rotation_euler = (math.pi / 2 - math.radians(alz), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return x0, v1, rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def scatta(nome, c, k=1.0, px=2.8, ancora=(0, 0, 0), punti=None, ombra=False, piano=False, alz=ALZATA, espo=0.0, calda=1.0, nudo=False):
    """k: scala (numero o terna); px: pixel per punto del canvas; ancora e punti in coordinate del modello;
    piano: pianta stirata; ombra: fa anche «ombra-<nome>»; nudo: solo l'ombra."""
    if FILTRO not in nome:
        return
    M = (PIANTA if piano else Matrix.Identity(4)) @ (Sc(*k) if hasattr(k, "__len__") else Sc(k, k, k))
    c.trasforma(M)
    s, g = math.sin(math.radians(alz)), math.cos(math.radians(alz))
    v = lambda p: p[1] * s + p[2] * g
    xs, vs = [p[0] for p in c.v], [v(p) for p in c.v]
    u = px * PT
    an = M @ Vector(ancora)
    ax, av = an.x, v(an)
    voce = lambda x0, v1, uu: {"u": uu / PT, "ancora": [round((ax - x0) * uu, 2), round((v1 - av) * uu, 2)]}
    me = c.mesh(nome)
    if not nudo:
        C.svuota_scena().view_settings.exposure = espo
        luci(calda)
        C.oggetto(me)
        x0, v1, rx, ry = camera(min(xs), max(xs), min(vs), max(vs), u, alz)
        m = voce(x0, v1, u)
        if punti:
            m["punti"] = {}
            for n, p in punti.items():
                q = M @ Vector(p)
                m["punti"][n] = [round((q.x - ax) * PT, 2), round((av - v(q)) * PT, 2)]
        scrivi(nome)
        META[nome] = m
        print("  %-24s %4dx%-4d" % (nome, rx, ry), flush=True)
    if ombra:
        C.svuota_scena().view_settings.exposure = 0
        luci()
        o = C.oggetto(me)
        o.visible_camera = False
        p = Costruttore()
        p.aggiungi(*scatola(30, 30, 0.02), mat("crema"), M=T((0, 0, -0.011)), contorno=False)
        C.oggetto(p.mesh("piano")).is_shadow_catcher = True
        z = max(q[2] for q in c.v)
        uo = 1.1 * PT
        x0, v1, rx, ry = camera(min(xs) - 0.12, max(xs) + 0.15 + 0.45 * z, min(q[1] * s for q in c.v) - 0.15, max(q[1] * s for q in c.v) + 0.15 + 0.12 * z, uo, alz)
        scrivi("ombra-" + nome)
        META["ombra-" + nome] = voce(x0, v1, uo)


# ---------------------------------------------------------------------------
# BUDINO: corpo, testa e orecchio destro separati; tutti hanno l'origine del gatto
# ---------------------------------------------------------------------------
K_GATTO = 1.10


def attacco(posa):
    p = C.ATTACCO_ORECCHIO[posa] @ Vector((0, 0, 0.02))
    return {"orecchio": tuple(p), "muso": tuple(C._testa_gatto(posa) @ Vector((0, -0.26, 0)))}


def sogna(f):
    """Le quattro zampe che corrono: galoppo in quattro tempi."""
    d = C._dati_gatto("sogna")["zampe"]
    giro = lambda i, fase: ((0.17 * math.sin(math.pi / 2 * (f + fase))), 0.10 * math.cos(math.pi / 2 * (f + fase)))
    z = []
    for i, (a, b) in enumerate(d):
        dx, dy = giro(i, (0, 1.2, 2, 3.2)[i])
        z.append((a, (b[0] + dx, b[1] + max(dy, -0.04), b[2])))
    return {"zampe": z}


def zampata(f):
    """In piedi e girato verso il braccio (lo specchio è dopo): la zampa davanti si alza e poi scatta."""
    d = [list(q) for q in C._dati_gatto("sveglio")["zampe"]]
    d[0] = [(-0.30, -0.12, 0.40), ((-0.88, -0.10, 0.92), (-0.90, -0.34, 0.10))[f]]
    return {"zampe": [tuple(q) for q in d], "grandi": 1.25}


def g_budino():
    X = Sc(-1, 1, 1)
    k, px = K_GATTO, 3.0
    scatta("corpo-dorme", C.gatto("dorme", False, "corpo"), k, px)
    for f in range(4):
        scatta("corpo-sogna-%d" % (f + 1), C.gatto("sogna", False, "corpo", sogna(f)), k, px)
    for nome, posa in (("chiusi", "dorme"), ("sogna", "sogna"), ("fessura", "fessura"), ("mezzi", "mezzi_aperti")):
        scatta("testa-" + nome, C.gatto(posa, False, "testa"), k, 4.0, punti=attacco(posa))
    # quarto grado: occhi spalancati, ancora sdraiato
    vero = C._dati_gatto

    def spalancati(posa):
        d = vero(posa)
        if posa == "mezzi_aperti":
            d.update(occhi=1.0, grandi=1.32, testa=((-0.21, -0.28, 0.50), -2, -34, 0), orecchie=((4, 8, 1.3), (4, 8, 1.3)))
        return d
    C._dati_gatto = spalancati
    p = attacco("mezzi_aperti")
    p["orecchio"] = tuple(C._attacco("mezzi_aperti", 1) @ Vector((0, 0, 0.02)))
    scatta("testa-tondi", C.gatto("mezzi_aperti", False, "testa"), k, 4.0, punti=p)
    C._dati_gatto = vero
    c = Costruttore()
    C._un_orecchio(c, Rx(-35), 1)
    scatta("orecchio", c.contorna(0.013), k, 5.0, ancora=(0, 0, 0))
    c = Costruttore()                              # quando ascolta: grande il doppio e con l'orlo chiaro, che si stacca dal pelo
    C._un_orecchio(c, Rx(-35) @ Sc(1.5, 1, 2.0), 1)
    scatta("orecchio-dritto", c.contorna(0.034, "crema"), k, 5.0, ancora=(0, 0, 0))
    scatta("sveglio", C.gatto("sveglio", cambia={"grandi": 1.25}), k, px)
    for f in range(2):
        c = C.gatto("sveglio", cambia=zampata(f)).trasforma(X)
        c.f = [list(reversed(q)) for q in c.f]
        scatta("zampata-%d" % (f + 1), c, k, px, punti={"zampa": ((0.88, -0.10, 0.92), (0.90, -0.34, 0.10))[f]})
    c = C.gatto("beato")
    c.unisci(C.coperta_stesa())
    scatta("beato", c, k, px)
    scatta("offeso", C.gatto("offeso"), k, px, ombra=True)


# ---------------------------------------------------------------------------
# POLTRONA, PERSONA, BRACCIO: l'ancora è la spalla di gomma, cioè il punto (a 215, p 0) del motore
# ---------------------------------------------------------------------------
def g_poltrona():
    fine = C.FINE_BRACCIO
    for o, g in (("v", 0), ("o", -90)):
        gira = Rz(g)
        an = tuple(gira @ Vector(fine))
        c = C.poltrona()
        c.unisci(C.persona(1.74 if o == "v" else 1.02))
        gre = C.GREMBO if o == "v" else (0.0, 0.58, 0.80)
        scatta("poltrona-" + o, c.trasforma(gira), 1.0, 2.5, ancora=an, punti={"grembo": tuple(gira @ Vector(gre)), "spalla": tuple(gira @ Vector((-C.SPALLA[0], C.SPALLA[1], C.SPALLA[2]))), "testa": tuple(gira @ Vector((0, -0.93, 1.3)))}, ombra=True)
        for i, p in enumerate(C.POSE_BRACCIO[:2]):   # 1 = sul bracciolo, 2 = accarezza (il canvas lo fa oscillare attorno alla spalla)
            sp = (-C.SPALLA[0], C.SPALLA[1], C.SPALLA[2])
            scatta("braccio-%s-%d" % (o, i + 1), C.braccio_sinistro(p).trasforma(gira), 1.0, 2.5, ancora=tuple(gira @ Vector(sp)))
    scatta("poltrona-vuota", C.poltrona(), 1.0, 2.2, punti={"seduta": (0, -0.1, C.SEDUTA)})


def g_mano():
    for p in C.POSE_MANO:                          # ancora = centro del palmo; polso = dove finisce la manica
        scatta("mano-" + p, C.mano(p), 1.06, 3.4, ancora=(0, 0, 0.12), punti={"polso": (0, -0.24, 0.12), "dita": (0, 0.24, 0.12)}, alz=78)
    for i, p in enumerate(C.POSE_TOPO):
        scatta("topo-%d" % (i + 1), C.topo(p), 0.80, 3.2, alz=78)


# ---------------------------------------------------------------------------
# OGGETTI DELLA LISTA E OSTACOLI: ancora = punto d'appoggio, quello del motore
# ---------------------------------------------------------------------------
GRANDI = {"tazza": 1.25, "bollitore": 1.10, "telecomando": 1.25, "telefono": 1.10, "biscotti": 1.10, "occhiali": 1.15, "gomitolo": 1.10, "libro": 1.05, "ombrello": 1.10, "ciotola": 1.15, "lettera": 1.10, "coperta": 1.10}


def g_oggetti():
    for n, f in C.FACCENDE.items():
        c = f()
        if n == "telecomando":
            c.trasforma(Rz(-24))
        scatta(n, c, GRANDI[n], 3.0, ombra=True)
    scatta("bollitore-fischia", C.bollitore(True), GRANDI["bollitore"], 3.0)


OST = {"vaso": 0.86, "libri": 0.86, "pianta": 0.92, "campanello": 0.88, "giradischi": 0.84, "pentole": 0.86}


def g_ostacoli():
    for n, f in C.OSTACOLI.items():
        scatta(n, f(), OST[n], 2.8, ombra=True)
        scatta(n + "-caduto", f(True), OST[n], 2.8, ombra=True)


def g_mobili():
    for o, g in (("v", 0), ("o", -90)):
        gira = Rz(g)
        scatta("divanetto-" + o, C.divanetto().trasforma(gira @ Sc(0.73, 0.90, 0.78)), 1.0, 2.4, piano=True, ombra=True)
        scatta("tavolo-te-" + o, C.tavolo_te().trasforma(gira @ Sc(0.98, 0.95, 0.90)), 1.0, 2.4, piano=True, ombra=True)
    scatta("pouf", C.pouf(), (0.93, 0.93, 0.9), 2.4, piano=True, ombra=True)
    scatta("attaccapanni", C.attaccapanni(), 0.86, 2.4, ombra=True)
    scatta("tavolino", C.tavolino(), 0.95, 2.4, punti={"piano": (0, 0, 0.68)}, ombra=True)
    scatta("lampada", C.lampada(False), 1.0, 2.4, punti={"luce": (0, 0, 1.45)}, ombra=True)


# ---------------------------------------------------------------------------
# STANZE: un'immagine sola per stanza e orientamento, senza giunte. Il pavimento è a quota zero
# ---------------------------------------------------------------------------
SCORTA = 14                                        # punti in più tutt'attorno, per lo scossone della zampata
PX_STANZA = 2.0
# larghezza e altezza del canvas, pavimento da x0 a x1
FORMATI = {"v": (360, 640, 14, 346), "o": (640, 360, -30, 566)}
# dove il muro di fondo tocca terra, in verticale e in orizzontale, e l'esposizione: i mobili profondi non devono invadere la parte utile
FONDO = {"salotto": (44, 30, 0.38), "cucina": (38, 24, 0.0), "veranda": (54, 40, 0.18), "baita": (30, 18, 0.20)}


def g_stanze():
    vera = C.lampada
    for n in C.STANZE:
        for o in ("v", "o"):
            nome = "stanza-%s-%s" % (n, o)
            if FILTRO not in nome:
                continue
            nuova_scena()
            sc = C.svuota_scena()
            sc.render.film_transparent = False
            sc.cycles.samples = int(CAMPIONI * 0.8)
            w, h, x0, x1 = FORMATI[o]
            y0 = FONDO[n][o == "o"]
            sc.view_settings.exposure = FONDO[n][2]
            if n == "salotto":                                    # tappeto più spento: sopra ci stanno gli oggetti col filo ambra
                C.COL.update(ocra="#8F6E45", ocra_scuro="#7F603C", ocra_chiaro="#9E7D50")
            W, D = (x1 - x0) / PT, (h + SCORTA + 30 - y0) / PT
            cx = (x0 + x1) / 2 / PT
            C.lampada = lambda cono=True: Costruttore()          # la lampada è uno sprite a parte
            c = C.veranda(W, D, cesta=False) if n == "veranda" else C.STANZE[n](W, D)
            for k, h_ in enumerate(("#7E5348", "#8C6152", "#9C7862")):
                if "plaid_%d" % k in C._MAT:
                    C._MAT["plaid_%d" % k].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = C.lineare(h_)
            C.lampada = vera
            via = {"lampo"}                                       # la saetta la disegna il gioco, quando tuona
            tieni = [i for i, m in enumerate(c.m) if c.mats[m].name not in via]
            c.f, c.m, c.bordo = ([q[i] for i in tieni] for q in (c.f, c.m, c.bordo))
            c.contorna(0.014)
            # y = 0 del modello è il bordo davanti; la pianta è stirata, le altezze no
            base = Vector((cx, -(h + SCORTA + 30) / PT / S55, 0))
            C.oggetto(c.mesh("stanza"), T(base) @ PIANTA)
            f = Costruttore()                                     # oltre i muri laterali: legno scuro, senza buchi
            for a, b in ((-3, x0 / PT - 0.12), (x1 / PT + 0.12, w / PT + 3)):
                f.aggiungi(*scatola(b - a, D + 4, 0.5), materiale("oltre", "#2E2734", 1.0), M=T(((a + b) / 2, D / 2, 0.24)), contorno=False)
            f.trasforma(T((0, base.y, 0)) @ PIANTA)
            C.oggetto(f.mesh("oltre"))
            luci_stanza(sc, n, o, w, h, x0, x1, y0)
            camera(-SCORTA / PT, (w + SCORTA) / PT, -(h + SCORTA) / PT, SCORTA / PT, PX_STANZA * PT, ALZATA, margine=0)
            sc.render.resolution_x, sc.render.resolution_y = round((w + 2 * SCORTA) * PX_STANZA), round((h + 2 * SCORTA) * PX_STANZA)
            scrivi(nome)
            META[nome] = {"u": PX_STANZA, "ancora": [SCORTA * PX_STANZA, SCORTA * PX_STANZA], "stanza": 1}
            print("  " + nome, flush=True)


def tela(x, y, z=0.0):
    return Vector((x / PT, (-y / PT - z * C55) / S55, z))


def luci_stanza(sc, n, o, w, h, x0, x1, y0):
    """Sera: riempimento azzurro uniforme (il pavimento deve restare leggibile), una chiazza calda vicino alla poltrona."""
    v = o == "v"
    C.mondo(sc, "#A9A9C6", 0.72)
    C.luce("sera", 1.25, "#C2CBEA", direzione=(-0.20, -0.30, -0.95), ang=14)
    calda = {"salotto": "#FFC47E", "cucina": "#FFD09A", "veranda": "#FFC98C", "baita": "#FFB067"}[n]
    p = tela(*((70, 520) if v else (70, 150)))
    C.luce_punto("lampada_sopra", p + Vector((0, 0, 2.6)), 190, calda, 0.5)
    p = tela(*((180, 250) if v else (360, 200)))              # il centro della parte utile
    C.luce_punto("lampadario", p + Vector((0, 0, 4.4)), 330, "#FFE2BE", 1.0)
    if n == "baita":
        C.luce_punto("camino", tela(x0 + 80, y0 + 30, 0.5), 40, "#FF9A50", 0.2)


GRUPPI = {"budino": g_budino, "poltrona": g_poltrona, "mano": g_mano, "oggetti": g_oggetti, "ostacoli": g_ostacoli, "mobili": g_mobili, "stanze": g_stanze}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        META.clear()
        nuova_scena()
        GRUPPI[g]()
        # un file per gruppo e filtro: i lanci possono girare insieme
        mp = os.path.join(USCITA, "meta-%s%s.json" % (g, "-" + FILTRO if FILTRO else ""))
        json.dump(META, open(mp, "w"))


if __name__ == "__main__":
    principale()
