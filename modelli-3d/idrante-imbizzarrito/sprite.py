# -*- coding: utf-8 -*-
"""
L'Idrante Imbizzarrito - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py gente tubo            # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py piazze:falo-o         # solo gli sprite del gruppo il cui nome contiene «falo-o»

Riusa costruisci.py (stessi modelli, stessa luce) e scrive in .prove/idrante-sprite/grezzi/ (o in USCITA=<cartella>)
un PNG trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: ortografica, 50 gradi sopra l'orizzonte. Ogni modello ha la sua misura K in punti del
canvas per unità, scelta perché riempia la sagoma con cui il motore decide se è bagnato (Piazza.FORME). L'ancora è il
punto più vicino a chi guarda, cioè la linea di terra «piede» del motore.

BOCCA E GUANTONI fanno eccezione: sono visti di faccia, con l'asse del tubo in su, e con una luce simmetrica. Così il canvas li
gira a qualunque angolo, in modo continuo e senza scatti di luce. Pupille e sopracciglia le disegna il canvas.

CONTORNI. costruisci.py li aggiunge alla fine di ogni modello; qui restano in sospeso (Costruttore.contorna e bordo_bianco
sostituiti) e li mette finisci(), dopo aver tolto fumo, gocce e pozze e girato il modello: quello bianco vale per una camera sola.
"""
import json
import math
import os
import random
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, blocco, cilindro, ico, mat, materiale, met, rad, scatola, tornio  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "idrante-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
SOLE = Vector((0.55, 0.42, -0.95))
META, FILTRO, VISTA = {}, "", [50.0]

# ---------------------------------------------------------------------------
# contorni in sospeso, pezzi da togliere, specchio
# ---------------------------------------------------------------------------
_contorna, _bianco = Costruttore.contorna, Costruttore.bordo_bianco


def _dopo(self, spess, colore="ombra"):
    self.sp = spess
    return self


Costruttore.contorna = _dopo
Costruttore.bordo_bianco = lambda self, spess, a_terra=True: self


def finisci(c, bianco=0.0, sp=None):
    """Mette i contorni al modello già girato; bianco = spessore del bordo di chi non va bagnato."""
    _contorna(c, sp or getattr(c, "sp", C.SPESS))
    if bianco:
        Costruttore.contorna = _contorna
        _bianco(c, bianco)
        Costruttore.contorna = _dopo
    return c


def tieni(c, che):
    """Un nuovo Costruttore con le sole facce per cui che(nome del materiale, centro, indice) è vero."""
    n = Costruttore()
    n.sp = getattr(c, "sp", C.SPESS)
    n.mats = list(c.mats)
    usati = {}
    for i, (f, m, b) in enumerate(zip(c.f, c.m, c.bordo)):
        g = sum((Vector(c.v[k]) for k in f), Vector()) / len(f)
        if che(c.mats[m].name, g, i):
            n.f.append([usati.setdefault(k, len(usati)) for k in f])
            n.m.append(m)
            n.bordo.append(b)
    n.v = [c.v[k] for k in usati]
    return n


def gira(c, M):
    sp = getattr(c, "sp", C.SPESS)
    n = Costruttore()
    n.unisci(c, M)
    n.sp = sp
    if M.determinant() < 0:                    # specchiato: le facce vanno rovesciate, la luce resta a sinistra
        n.f = [f[::-1] for f in n.f]
    return n


class senza:
    """with senza("pozza", "gocciola"): i modelli si costruiscono senza l'acqua, che la disegna il canvas."""

    def __init__(self, *nomi):
        self.n = nomi

    def __enter__(self):
        self.v = {k: getattr(C, k) for k in self.n}
        for k in self.n:
            setattr(C, k, lambda *a, **q: None)

    def __exit__(self, *a):
        for k, f in self.v.items():
            setattr(C, k, f)


# ---------------------------------------------------------------------------
# scena, camera, scatto
# ---------------------------------------------------------------------------
def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    if FILI:
        sc.render.threads = FILI


def luci(frontale=False):
    sc = bpy.context.scene
    if frontale:                                # simmetrica: chi gira nel piano dello schermo non cambia luce
        C.mondo(sc, "#D6C8DA", 0.80)
        C.luce("sole", 2.6, "#FFE6BE", direzione=(0, 0.95, -0.40), ang=6)
    else:
        C.mondo(sc, "#AE97C2", 0.72)
        C.luce("sole", 3.0, "#FFD9A0", direzione=SOLE, ang=2.5)
        C.luce("riempimento", 0.55, "#B9A0DC", direzione=(-0.6, 0.6, -0.6), ang=30)


def alto(p):
    a = rad(VISTA[0])
    return p[1] * math.sin(a) + p[2] * math.cos(a)


def camera(x0, x1, v0, v1, u):
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((x1 - x0) * u)), max(8, math.ceil((v1 - v0) * u))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    a = rad(VISTA[0])
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, math.sin(a), math.cos(a))) * (v1 - ry / u / 2) + Vector((0, -math.cos(a), math.sin(a))) * 60
    cam.rotation_euler = (rad(90 - VISTA[0]), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def scatta(nome, c, K, px=2.4, ancora=(0, 0, 0), punti=None, ombra=True, altri=(), frontale=False, margine=0.04):
    """K = punti del canvas per unità, px = pixel per punto; ancora e punti in coordinate del modello;
    altri = [(Costruttore, come)]: «nascosto» buca l'immagine, «ombra» si vede solo per l'ombra che fa."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(frontale)
    C.oggetto(c.mesh(nome))
    for q, come in altri:
        o = C.oggetto(q.mesh("altro"))
        if come == "nascosto":
            o.is_holdout = True
        else:
            o.visible_camera = False
    pp = [Vector(p) for p in c.v]
    if ombra:
        t = C.oggetto(piano().mesh("terra"))
        t.is_shadow_catcher = True
        pp += [Vector((p.x - SOLE.x / SOLE.z * p.z, p.y - SOLE.y / SOLE.z * p.z, 0)) for p in pp + [Vector(p) for q, come in altri if come == "ombra" for p in q.v]]
        margine = max(margine, 0.18)
    x0, x1 = min(p.x for p in pp) - margine, max(p.x for p in pp) + margine
    v0, v1 = min(alto(p) for p in pp) - margine, max(alto(p) for p in pp) + margine
    u = px * K
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    m = {"u": px, "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)]}
    if ombra:
        m["ombra"] = 1
    if punti:
        m["punti"] = {n: [round((p[0] - a.x) * K, 1), round((alto(a) - alto(p)) * K, 1)] for n, p in punti.items()}
    scrivi(nome)
    META[nome] = m
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


def piano():
    q = Costruttore()
    q.aggiungi([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [[0, 1, 2, 3]], materiale("terra_ombre", "#FFFFFF"))
    return q


# ---------------------------------------------------------------------------
# RICHIESTE
# ---------------------------------------------------------------------------
FIAMME = [((-.36, .02, .40, .12, -.05), (-.12, .06, .70, .17, .05), (.13, .05, .52, .15, -.06), (.35, .02, .42, .12, .06)),
          ((-.33, .02, .52, .13, .06), (-.10, .06, .56, .16, -.06), (.15, .05, .72, .17, .05), (.37, .02, .36, .11, -.05)),
          ((-.37, .02, .46, .12, .03), (-.14, .06, .62, .17, -.03), (.10, .05, .64, .16, .04), (.34, .02, .52, .13, -.07))]


def fiamme(f, z=0.74):
    c = Costruttore()
    for x, y, h, q, p in FIAMME[f]:
        for k, col, em in ((1, "#D8402B", .5), (.68, "#EC7A2C", .8), (.42, "#FFD27A", 1.1)):
            c.aggiungi(*C.lingua(q * k, h * k, p * k), materiale("fiamma_%d" % (k * 100), col, emis=em), M=T((x, y - .16 * (1 - k) * 1.6, z)), contorno=k == 1)
    c.sp = C.SPESS
    return c


def g_griglia():
    K, A = 50, (0, -.24, 0)
    via = {"fuma": lambda n, g, i: n != "fumo_chiaro", "spenta": lambda n, g, i: n != "bianco",
           "fuoco": lambda n, g, i: not (n in ("vermiglio", "arancio", "fumo_scuro") or n == "senape" and g.z > .66)}
    with senza("pozza", "gocciola"):
        for s, che in via.items():
            scatta("griglia-" + s, finisci(tieni(C.griglia(s), che)), K, 2.6, A)
    for f in range(3):
        scatta("fiamme-%d" % f, finisci(fiamme(f)), K, 2.4, A, ombra=False)
    for s in ("secca", "fiorita"):
        scatta("aiuola-" + s, finisci(C.aiuola(s)), 49, 2.6, (0, -.25, 0))


def g_fontana():
    K, A = 53, (0, -.776, 0)
    corpo = C.fontana("vuota")
    nudo = finisci(tieni(corpo, lambda n, g, i: True))
    scatta("fontana", nudo, K, 2.4, A)
    F = C.FONTANA
    for i in range(1, 6):                                    # il pelo dell'acqua a cinque altezze, bucato da vasca e coppa
        l = i / 5
        z, r = F["fondo"] + (F["colmo"] - F["fondo"]) * l, .635 + .03 * l
        c = Costruttore()
        c.aggiungi(*tornio([(z, r), (z + .001, 0)], 8), materiale("pelo", "#BFEFFF", rough=.3, emis=.35))
        for q in (.55, .38):
            c.aggiungi(*C.anello(z + .004, q, z + .005, q + .025, 16), materiale("cresta", "#FFFFFF", emis=.5))
        scatta("acqua-%d" % i, c, K, 2.0, A, ombra=False, altri=[(nudo, "nascosto")])
    p = C.fontana("piena")
    z = tieni(p, lambda n, g, i: n in ("ghiaccio", "bianco") and g.z > .355)
    vuoto = finisci(tieni(p, lambda n, g, i: n not in ("ghiaccio", "bianco")))
    scatta("zampillo", z, K, 2.2, A, ombra=False, altri=[(vuoto, "nascosto")])


def g_giostrina():
    K, A = 57, (0, -.74, 0)
    C.GIOSTRA["asse"] = 1.32                                 # tettuccio un filo più alto del modello: si vedono i cavallini
    vero = C.cavallino
    C.cavallino = lambda c, M, manto, sella: vero(c, M, "bianco", "vermiglio")       # uguali: bastano 120 gradi di giro
    base, tetto = C.giostrina_base(), C.giostrina_tetto()
    C.cavallino = vero
    su = T((0, 0, C.GIOSTRA["asse"]))
    bandiera = tieni(tetto, lambda n, g, i: n == "vite")
    tetto = tieni(tetto, lambda n, g, i: n != "vite")

    def coperto(g):
        c = gira(tetto, su @ Rz(g))
        c.unisci(gira(bandiera, su @ Rz(-20)))
        return finisci(c)
    for f in range(12):                                      # 12 fotogrammi da 10 gradi; il tettuccio si ripete ogni 6
        scatta("giostrina-%02d" % f, finisci(gira(base, Rz(10 * f))), K, 2.2, A, altri=[(coperto(0), "ombra")])
        if f < 6:
            scatta("tettuccio-%d" % f, coperto(10 * f), K, 2.2, A, ombra=False)


def g_campo():
    for col in C.COLORI_TENDONE:                             # gambe più lunghe: il telo sta fra 36 e 76 punti dai piedi, come nel motore
        c = C.tendone(col)
        c.v = [(x, y, z + .57 if z > .80 else z) for x, y, z in c.v]
        scatta("tendone-" + col, finisci(c), 44.7, 2.4, (0, -.40, 0))
    f = C.falo()
    A, K = (0, -.50, 0), 45
    via = lambda n, g, i: not n.startswith("fiamma_viva")
    for k, forme in enumerate((((0, .02, .86, .20, .04), (-.17, 0, .56, .14, -.05), (.18, -.02, .52, .13, .05)), ((.02, .02, .74, .19, -.06), (-.16, 0, .44, .13, .04), (.17, -.02, .68, .15, -.03)))):
        c = tieni(f, via)
        for x, y, h, r in [q[:4] for q in forme]:
            p = [q[4] for q in forme if q[0] == x][0]
            for q, col, em in ((1, "#D8402B", .7), (.66, "#EC7A2C", 1.0), (.40, "#FFD27A", 1.4)):
                c.aggiungi(*C.lingua(r * q, h * q, p), materiale("fv_%d" % (q * 100), col, emis=em), M=T((x, y - .22 * (1 - q), .16)), contorno=q == 1)
        c.sp = C.SPESS
        scatta("falo-%d" % k, finisci(c, .055), K, 2.4, A)
    scatta("falo-spento", finisci(tieni(f, lambda n, g, i: via(n, g, i) and n != "brace_viva")), K, 2.4, A)


# ---------------------------------------------------------------------------
# GENTE: contorno bianco sul modello già girato. Ancora = orlo davanti
# ---------------------------------------------------------------------------
class spavento:
    """La testa di chi si volta: occhi sbarrati, bocca aperta, sopracciglia su."""

    def __enter__(self):
        self.t = C.testa

        def t(c, M, *a, **q):
            q.update(ciglia=-26, bocca=1.0, occhi=1.3)
            return self.t(c, M, *a, **q)
        C.testa = t

    def __exit__(self, *a):
        C.testa = self.t


def g_gente():
    with senza("pozza", "gocciola"):
        def dama(stato="cammina"):
            c = C.contessa(stato)
            x, y, z = C.ANCORA_PARRUCCA[stato]
            c.unisci(C.parrucca(False), T((x + .05, y, z)) @ Ry(3))
            return c
        K, A, B = 58, (0, -.37, 0), C.SPESS_BIANCO
        testa = (0, .05, 1.03)
        cam = dama()
        scatta("contessa-dx", finisci(gira(cam, Rz(30)), B), K, 2.5, A, {"testa": testa})
        scatta("contessa-sx", finisci(gira(cam, Rz(-34)), B), K, 2.5, A, {"testa": testa})
        with spavento():
            scatta("contessa-voltata", finisci(dama(), B), K, 2.5, A, {"testa": testa})
            gv = C.gelataio("cammina")
            sv = C.sposi("in_posa")
        scatta("contessa-zuppa", finisci(C.contessa("zuppa"), B), K, 2.5, A, {"testa": testa})
        K, A = 50, (0, -.27, 0)
        for n, c in (("", C.gelataio("cammina")), ("voltato", gv), ("zuppo", C.gelataio("zuppo"))):
            for lato, s in (("dx", 1), ("sx", -1)):
                scatta("gelataio-%s%s" % (n + "-" if n else "", lato), finisci(gira(c, Sc(s, 1, 1)), B * 1.1), K, 2.5, A)
        K, A = 55, (0, -.30, 0)
        for n, c in (("sposi", C.sposi("in_posa")), ("sposi-voltati", sv), ("sposi-zuppi", C.sposi("zuppi"))):
            scatta(n, finisci(c, B), K, 2.5, A)
    scatta("parrucca", finisci(C.parrucca(False)), 58, 2.4, (0, 0, .24), ombra=False)
    for s in ("agitato", "benedicente"):
        scatta("parroco-" + s, finisci(C.parroco(s)), 52, 2.4, (0, -.30, 0))
    for s in ("applaude", "chiude"):
        scatta("sindaco-" + s, finisci(C.sindaco(s)), 62, 2.4, (0, -.28, 0))
    for s in ("antipasto", "primo", "secondo", "dolce"):
        scatta("tavolata-" + s, finisci(C.tavolata(s)), 47, 2.5, (0, -.335, 0))


def g_gatto():
    K = 68
    with senza("pozza"):
        scatta("gatto-aggrappato", finisci(C.gatto("aggrappato")), K, 2.6, (0, -.05, .42), ombra=False)
        scatta("gatto-seduto", finisci(C.gatto("seduto")), K, 2.6, (0, -.05, 0), ombra=False)
        scatta("gatto-scrolla", finisci(tieni(C.gatto("scrolla"), lambda n, g, i: n != "ghiaccio")), K, 2.6, (0, -.10, 0))


# ---------------------------------------------------------------------------
# TUBO: bocche e guantoni visti di faccia, da girare nel canvas; idrante
# ---------------------------------------------------------------------------
PIEGA = 26                                                   # la bocca guarda un po' verso di noi: si vede il buco


def g_tubo():
    VISTA[0] = 0.0
    M = Rx(PIEGA)
    p = lambda x, y, z: tuple(M @ Vector((x, y, z)))
    for stile in ("ottone",) + C.STILI_BOCCA:
        for esp in ("dispettosa", "domata"):
            c = tieni(C.bocca(esp, stile), lambda n, g, i: n != "carbone" and not (n == "bianco" and g.y < -.2315))
            scatta("bocca-%s-%s" % (stile, esp), finisci(gira(c, M), sp=.017), 64, 2.8, (0, 0, 0),
                   {"punta": p(0, 0, .77), "sx": p(-.098, -.225, .405), "dx": p(.098, -.225, .405)}, False, frontale=True)
    M = Rx(12)
    asta = Costruttore()                                    # il tubo, bucato via: i guantoni gli girano attorno
    asta.aggiungi(*tornio([(-1.2, 0), (-1.2, .15), (1.2, .15), (1.2, 0)], 16), mat("tela"))
    asta = gira(asta, M)
    for posa in ("stretti", "scivolano"):
        c = C.guantoni(posa)
        n = len(c.f) - (24 if posa == "scivolano" else 0)
        for lato, a, z in (("sx", 0, .19), ("dx", n // 2, .62)):
            q = gira(tieni(c, lambda m, g, i: a <= i < a + n // 2), M @ T((0, 0, -z)))
            scatta("guanto-%s-%s" % (posa, lato), finisci(q, sp=.017), 60, 2.8, (0, 0, 0), None, False, [(asta, "nascosto")], True)
    VISTA[0] = 50.0
    a, b = C.idrante("normale"), C.idrante("gonfio")
    for i, k in enumerate((0, .5, 1)):
        c = tieni(a, lambda n, g, i: True)
        c.v, c.f = [tuple(Vector(p).lerp(Vector(q), k)) for p, q in zip(a.v, b.v)], [list(f) for f in a.f]
        if not i:
            c = tieni(c, lambda n, g, i: n != "bianco")
        scatta("idrante-%d" % i, finisci(c), 56, 2.4, (0, -.20, 0))


def g_segni():
    VISTA[0] = 0.0
    for s in C.FUMETTI:
        scatta("fumetto-" + s, finisci(C.fumetto(s)), 48, 3.0, (0, 0, 0), None, False, frontale=True)
    VISTA[0] = 50.0
    c = Costruttore()
    c.aggiungi(*ico(2, .5), materiale("fumo_neutro", "#D8D8D8", rough=1))
    c.v = [tuple(Vector(p) * (1 + .07 * math.sin(9 * p[0] + 5 * p[2]) * math.cos(8 * p[1]))) for p in c.v]
    scatta("sbuffo", finisci(c, sp=.05), 24, 2.4, (0, 0, 0), None, False)


# ---------------------------------------------------------------------------
# PIAZZE: un'immagine sola per piazza e orientamento, senza giunte
# ---------------------------------------------------------------------------
SCORTA, PX_PIAZZA = 10, 2.0                                  # punti in più tutt'attorno per lo scossone; pixel per punto
FORMATI = {"v": (360, 640), "o": (640, 360)}
# case = riga di terra delle case; K = punti per unità; campanile dove il gatto combacia con LAY.gatto; statua e tavolata in punti del canvas
POSTI = {"v": {"K": 50.0, "case": 146, "gatto": (50, 130), "statua": (151, 160), "tavolata": (277, 113)},
         "o": {"K": 46.0, "case": 60, "gatto": (42, 80), "statua": (520, 118), "tavolata": (590, 117)}}
SELCIATO = {"#B8623F": "#BD7C5E", "#BE6C49": "#C48F76", "#5E3550": "#7C5876"}
ANCORE_STATUA = {"testa": C.ANCORA_STATUA, "oca": (-.295, 0, 1.44), "mestolo": (.395, -.05, 1.86)}


def selciato(piazza):
    """Quello di costruisci.py, più grande e molto più tranquillo: fughe e toni quasi uguali."""
    vero, larga, fonda = C.mescola, C.LARGA, C.FONDA
    C.mescola = lambda a, b, t: vero(SELCIATO.get(a, a), b, t * .42)
    C.LARGA, C.FONDA = 16.0, 15.0
    c = C.terreno(piazza)
    C.mescola, C.LARGA, C.FONDA = vero, larga, fonda
    return c


def terrazza():
    """Il muretto dell'osteria: i pompieri mangiano lassù, sempre sopra la testa di tutti."""
    c = Costruttore()
    met(c, blocco(2.70, 1.60, 1.10, .02), "ocra_scura", T((0, 0, .55)))
    met(c, blocco(2.84, 1.72, .10, .02), "pietra", T((0, 0, 1.15)))
    for x in (-.86, 0, .86):
        met(c, C.prisma([(-.26, 0), (.26, 0), (.26, .46), (.18, .66), (-.18, .66), (-.26, .46)], .05), "pietra_scura", T((x, -.81, .10)), False)
        met(c, C.prisma([(-.20, 0), (.20, 0), (.20, .44), (.13, .58), (-.13, .58), (-.20, .44)], .06), "bottiglia", T((x, -.815, .10)), False)
    for s in (-1, 1):
        for k in range(7):
            met(c, ico(1, .10 - .006 * k), ("vite", "vite_scura", "arancio")[k % 3], T((s * (1.28 - .05 * (k % 2)), -.85, 1.12 - .14 * k)), k < 3)
    c.contorna(C.SPESS)
    return c


def cassetta(col):
    c = Costruttore()
    met(c, blocco(.62, .50, .26, .02), "cuoio", T((0, 0, .13)))
    for i in range(12):
        met(c, ico(1, .095), col, T((-.21 + .14 * (i % 4), -.14 + .14 * (i // 4), .28)))
    c.contorna(C.SPESS)
    return c


def g_piazze():
    for piazza in C.PIAZZE:
        for o, L in POSTI.items():
            nome = "piazza-%s-%s" % (piazza, o)
            if FILTRO not in nome:
                continue
            nuova_scena()
            sc = C.svuota_scena()
            sc.render.film_transparent = False
            w, h = FORMATI[o]
            K, S, Z, base = L["K"], math.sin(rad(50)), math.cos(rad(50)), L["case"]
            dove = lambda x, y, z=0: Vector(((x - w / 2) / K, ((base - y) / K - z * Z) / S, z))     # il punto a quota z che cade in (x, y) sul canvas

            def metti(c, x, y, k=1.0, rz=0, z=0.0, sp=True):
                m = gira(c, T(dove(x, y, z)) @ Rz(rz) @ Sc(k, k, k))
                C.oggetto((finisci(m, sp=c.sp * k) if sp else m).mesh("a"))
            C.oggetto(selciato(piazza).mesh("t"), T((0, .25 - 15, 0)))
            for dx in ((-.35,) if o == "v" else (-5.4, 6.6)):
                C.oggetto(C.fondale(piazza).mesh("f"), T((dx, 0, 0)))
            # campanile: il centro del gatto aggrappato (68 punti per unità) sta in LAY.gatto, con le zampe al cornicione
            gx, gy = L["gatto"]
            kc = (1.0 if o == "v" else 1.0)
            piede = gy + ((-.62 * S + 2.06 * Z) * K * kc - .52 * 68 * (1 if o == "v" else .92) * Z) + 6
            metti(C.campanile(), gx, piede, kc)
            sx, sy = L["statua"]
            metti(C.statua(), sx, sy - .33 * S * K, 1.0)
            if o == "v":
                metti(terrazza(), L["tavolata"][0], base + 1)
            # arredi: fuori dalle file e dal ballo del tubo, ai bordi
            if piazza == "sagra":
                if o == "v":
                    [metti(C.balla_paglia(), *q) for q in ((106, 160, .85, 12), (346, 604, 1.25, -18), (316, 640, 1.2, 24))]
                else:
                    [metti(C.balla_paglia(), *q) for q in ((98, 66, .8, 10), (626, 196, 1.1, -14), (604, 356, 1.25, 20), (642, 330, 1.2, -25))]
            elif piazza == "mercato":
                if o == "v":
                    [metti(cassetta(q[0]), *q[1:]) for q in (("vermiglio", 106, 158, .9, 10), ("senape", 342, 598, 1.3, -14), ("viola", 318, 636, 1.3, 12))]
                else:
                    [metti(cassetta(q[0]), *q[1:]) for q in (("vite", 100, 68, .9, 8), ("senape", 624, 190, 1.15, -12), ("viola", 606, 352, 1.3, 14), ("vermiglio", 646, 322, 1.3, -12))]
            elif piazza == "matrimonio":
                if o == "v":
                    metti(C.arco_fiori(), sx, base + 3, 1.12)
                    [metti(C.sedia(), *q) for q in ((338, 566, 1.15, -28), (346, 604, 1.15, -34), (334, 640, 1.15, -28))]
                else:
                    metti(C.arco_fiori(), 284, 62, 1.0)
                    [metti(C.sedia(), *q) for q in ((624, 186, 1.1, -28), (632, 222, 1.1, -34), (612, 352, 1.15, -28), (644, 326, 1.15, -34))]
            else:
                pos = ((108, 160, .95, 0), (346, 470, 1.15, 180), (12, 500, 1.15, 0), (340, 630, 1.25, 180)) if o == "v" else ((98, 66, .85, 0), (628, 200, 1.1, 180), (618, 350, 1.25, 180), (10, 230, 1.1, 0))
                [metti(C.lanterna(), *q) for q in pos]
            luci()
            VISTA[0] = 50.0
            camera(-(w / 2 + SCORTA) / K, (w / 2 + SCORTA) / K, (base - h - SCORTA) / K, (base + SCORTA) / K, PX_PIAZZA * K)
            scrivi(nome)
            sullo = lambda p: [round(sx + p[0] * K, 1), round(sy - .33 * S * K - (p[1] * S + p[2] * Z) * K, 1)]
            META[nome] = {"u": PX_PIAZZA, "ancora": [SCORTA * PX_PIAZZA] * 2, "piazza": 1, "case": base,
                          "punti": {**{k: sullo(p) for k, p in ANCORE_STATUA.items()}, "tavolata": list(L["tavolata"]), "statua": [sx, sy]}}
            print("  " + nome, flush=True)


GRUPPI = {"griglia": g_griglia, "fontana": g_fontana, "giostrina": g_giostrina, "campo": g_campo, "gente": g_gente, "gatto": g_gatto,
          "tubo": g_tubo, "segni": g_segni, "piazze": g_piazze}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        META.clear()
        VISTA[0] = 50.0
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (g, "-" + FILTRO if FILTRO else "")), "w"))


if __name__ == "__main__":
    principale()
