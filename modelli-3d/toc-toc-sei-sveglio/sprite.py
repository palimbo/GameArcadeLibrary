# -*- coding: utf-8 -*-
"""
Toc Toc, Sei Sveglio? - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py fratello serpente   # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py alba:nido           # solo gli sprite del gruppo il cui nome contiene «nido»

Riusa costruisci.py (stessi modelli) e scrive in .prove/toctoc-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per
sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è di fronte: +X a destra, +Z in alto. Ogni sprite ha una misura naturale in punti del canvas (360x640 o
640x360): «pt» = punti per unità del modello, «q» = pixel per punto.

SENZA SCALINI. Quello che si monta (ciuffo e carattere sul fratello, serpente sul ramo) è renderizzato con l'altro
pezzo in scena come buco (is_holdout): dove l'altro sta davanti lo sprite è già trasparente, e basta disegnarli uno
sopra l'altro con la stessa ancora. Il ramo qui è dritto apposta: il serpente combacia a ogni altezza.

QUELLO CHE NON C'È lo fa il canvas: la luce del guscio e il suo orlo (le stesse formule di costruisci.guscio), i
quattro segni dei colpi, il cielo dell'alba (le stesse formule di costruisci.fondale_alba), i cartelli.
"""
import json
import math
import os
import random
import sys
import bpy                         # prima di mathutils, che sta dentro bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, E, FR, I4, Rx, Ry, Rz, Sc, T, Tu, lastra, mat, rad  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "toctoc-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
META, FILTRO = {}, ""

# misure sullo schermo, in punti per unità del modello
PT_IO, PT_FRATELLO, PT_SERPE = 58, 70, 46
# il mio guscio sullo schermo: larghezza, altezza e centro dell'uovo in punti (Motore.disposizione ci sta dentro)
GUSCIO = {"v": (500, 600, 180, 396), "o": (620, 430, 250, 220)}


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
        sc.render.threads_mode, sc.render.threads = "FIXED", FILI


def luci(tipo):
    sc = bpy.context.scene
    if tipo == "ambra":                                  # dentro l'uovo: calda davanti, il guscio che splende alle spalle
        C.mondo(sc, "#FFE2BC", .62)
        C.luce("davanti", 1.75, "#FFF1DC", direzione=(.32, 1.0, -.55), ang=10)
        C.luce("contro", 1.5, "#FFD79A", direzione=(-.35, -.75, -.75), ang=20)
    elif tipo == "nido":                                 # il fratello: più chiaro, deve staccarsi dall'ambra del suo uovo
        C.mondo(sc, "#FFEDD2", .82)
        C.luce("davanti", 2.2, "#FFF6E8", direzione=(.32, 1.0, -.55), ang=10)
        C.luce("contro", 1.5, "#FFE0AE", direzione=(-.35, -.75, -.75), ang=20)
    elif tipo == "piatta":                               # legno e tavoletta: luce da in alto a sinistra
        C.mondo(sc, "#FFEBD2", .60)
        C.luce("davanti", 2.1, "#FFF3E2", direzione=(.40, 1.0, -.95), ang=8)
    else:                                                # alba: chiara, con il cielo che riempie
        C.mondo(sc, "#EAF0F0", .78)
        C.luce("sole", 2.0, "#FFE9CC", direzione=(-.30, 1.0, -.55), ang=6)


def camera(x0, x1, z0, z1, u):
    sc = bpy.context.scene
    rx, rz = max(6, math.ceil((x1 - x0) * u - 1e-4)), max(6, math.ceil((z1 - z0) * u - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, rz
    cx, cz = x0 + rx / u / 2, z1 - rz / u / 2
    C.camera(sc, (cx, -60, cz), (cx, 0, cz), orto=max(rx, rz) / u, nome="CamSprite")
    return rx, rz


def scatta(nome, cc, pt, q, luce="ambra", buchi=(), taglia=None, contorno=True, spess=None, ancora=(0, 0), **extra):
    """cc = un Costruttore o più d'uno (o un dizionario); l'ancora è l'origine. buchi: Costruttori che bucano lo sprite.
    taglia = (x0, x1, z0, z1) per i bordi esatti."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(luce)
    cc = list(cc.values()) if isinstance(cc, dict) else list(cc) if isinstance(cc, (list, tuple)) else [cc]
    vv = []
    for c in cc:
        if not c.f:
            continue
        if spess is not None:
            c.spess = spess
        C.oggetto((C.pronto(c) if contorno else c).mesh(nome))
        if luce == "piatta":                             # legno opaco: senza riflesso i bruni restano scuri
            for m in c.mats:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Specular IOR Level"].default_value = 0
        vv += [c.v[i] for i in {i for f in c.f for i in f}]
    for c in buchi:
        C.oggetto(c.mesh("buco")).is_holdout = True
    m, u = 1.5 / pt, pt * q
    x0, x1, z0, z1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m, min(p[2] for p in vv) - m, max(p[2] for p in vv) + m)
    rx, rz = camera(x0, x1, z0, z1, u)
    META[nome] = {"q": q, "ancora": [round((ancora[0] - x0) * u, 2), round((z1 - ancora[1]) * u, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-34s %4dx%-4d" % (nome, rx, rz), flush=True)


def pezzo(M, f, *a, spess=None):
    """Un Costruttore spostato."""
    c = f(*a)
    return Costruttore(c.spess if spess is None else spess).unisci(c, M)


def tondo_rett(w, h, r, n=5, x=0.0, z=0.0):
    """Rettangolo w x h con gli angoli tondi, centrato in (x, z), in punti/100."""
    P = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        P += [(x + cx + r * math.cos(rad(a + 90 * i / (n - 1))), z + cz + r * math.sin(rad(a + 90 * i / (n - 1)))) for i in range(n)]
    return P


# ---------------------------------------------------------------------------
# IL GUSCIO: vene, crepe, nido, fronde. La luce e l'orlo li fa il canvas.
# ---------------------------------------------------------------------------
def crepa(seme, lung, rami, larg):
    """Una crepa che parte dall'origine e va verso l'alto: ritaglio chiaro con l'orlo scuro (come costruisci.crepa, ma
    piatta: il canvas la gira e la mette dove serve). In punti/100."""
    c, rng, fatti = Costruttore(0), random.Random(seme), []
    m1, m2 = C.piatto("#6A2F10"), C.piatto("crepa")

    def fessura(p, d, L, w, prof):
        m = max(3, int(L / .085))
        P, s = [p], rng.choice((-1, 1))
        for i in range(m):
            q = d + s * rng.uniform(.35, .80)
            s = -s
            P.append((P[-1][0] + math.cos(q) * L / m, P[-1][1] + math.sin(q) * L / m))
            if prof and 0 < i < m - 1 and len(fatti) < rami:
                fatti.append(1)
                fessura(P[-1], d - s * rng.uniform(.6, 1.05), L * rng.uniform(.36, .56), w * .66, prof - 1)
        for h, extra, col in ((0, .013, m1), (-.05, 0, m2)):
            v, f = [], []
            for i, (x, z) in enumerate(P):
                a_, b_ = P[max(i - 1, 0)], P[min(i + 1, m)]
                t = math.atan2(b_[1] - a_[1], b_[0] - a_[0]) + math.pi / 2
                g = w * (1 - i / m) ** .7 / 2 * (1.6 if i == 0 else 1.25 if i % 2 else .85) + extra
                if i == m:
                    x, z, g = x + math.cos(d) * extra, z + math.sin(d) * extra, .001
                for s_ in (1, -1):
                    v.append((x + s_ * g * math.cos(t), h, z + s_ * g * math.sin(t)))
            f = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(m)]
            c.aggiungi(v, f, col, contorno=False)
    fessura((0, 0), math.pi / 2, lung, larg, 2)
    return c


CREPE = ((71, .80, 3, .085), (74, 1.00, 4, .090), (83, .92, 4, .095), (90, 1.10, 5, .100), (97, .86, 4, .090))


def g_guscio():
    for verso, (w, h, _, _) in GUSCIO.items():
        W, H = w / 100, h / 100
        C.MISURE["schermo"] = (W, H, 1.5)
        C.MISURE[False] = C.MISURE["schermo"]
        c = C.guscio(False)["vene"]
        for i, m in enumerate(c.mats):
            c.mats[i] = C.piatto("vena")
        scatta("vene-" + verso, c, 100, 1.5, contorno=False, ancora=(0, H / 2), taglia=(-W / 2, W / 2, 0, H))
    for i, a in enumerate(CREPE):
        scatta("crepa-%d" % (i + 1), crepa(*a), 100, 2.4, contorno=False)
    n = C.nido(False)
    scatta("nido-notte", [n["retro"], n["fronte"]], 165, 1.4)
    c = Costruttore(0)
    C._frasca(c, 0, 0, 0, 1.0, "#2C140A", 0, 3)
    scatta("fronda", c, 90, 1.2, contorno=False)


# ---------------------------------------------------------------------------
# OMBRE E FIGURINE
# ---------------------------------------------------------------------------
# punti per unità di ogni ombra: riempiono tutte circa 96 x 84 punti
PT_OMBRA = {"falco": 47, "gatto": 45, "mamma": 55, "pioggia": 66, "luna": 74, "civetta": 58}


def al_centro(c, *altri):
    """Origine al centro del disegno."""
    vv = [p for q in (c,) + altri for p in q.v]
    x, z = [(min(p[i] for p in vv) + max(p[i] for p in vv)) / 2 for i in (0, 2)]
    for q in (c,) + altri:
        q.trasforma(T((-x, 0, -z)))
    return [c, *altri]


def g_ombre():
    for chi in C.SAGOME:
        scatta("ombra-" + chi, al_centro(C.ombra(chi)), PT_OMBRA[chi], 1.5, contorno=False)


def figurina_piccola(chi):
    """Per le caselle, in un quadro di 33 punti: contorno più spesso e, sui pericoli, le punte diventano una stella scura
    orlata d'avorio dietro la sagoma (tante punticine a questa misura non si leggono)."""
    c = al_centro(C.figurina(chi)["figurina"])[0]
    L = [max(p[i] for p in c.v) - min(p[i] for p in c.v) for i in (0, 2)]
    lar, alt = {"falco": (.285, .23), "gatto": (.235, .225)}.get(chi, (.33, .33))
    k = min(lar / L[0], alt / L[1])
    c.trasforma(Sc(k, k, k))
    c.spess = .010
    if chi not in C.PERICOLI:
        return [c]
    s = Costruttore(.008)
    for g, y, col, cont in ((1.0, -.05, "avorio", True), (.86, -.04, "#5E2410", False)):
        P = []
        for i in range(28):
            a, r = math.pi * i / 14, 1.0 if i % 2 else .78
            P.append((.172 * r * g * math.sin(a), .165 * r * g * math.cos(a)))
        lastra(s, P, y, .01, col, cont=cont, M=FR)
    return [s, c]


def g_figurine():
    for chi in C.CHI:
        d = al_centro(*C.figurina(chi).values())
        L = [max(p[i] for c in d for p in c.v) - min(p[i] for c in d for p in c.v) for i in (0, 2)]
        k = min(62 / L[0], 58 / L[1])
        scatta("figura-" + chi, d, k, 2.6, "piatta", spess=1.5 / k)
        scatta("mini-" + chi, figurina_piccola(chi), 100, 3, "piatta")
    for l in C.LATI:
        scatta("dove-" + l, al_centro(ovetto(l)), 60, 2.6, "piatta", spess=.026)
        scatta("minidove-" + l, al_centro(ovetto(l, 1.12)), 26, 3.4, "piatta", spess=.040)


def ovetto(lato, k=1.0):
    """L'ovetto del DOVE, più netto di quello dei modelli: la parte in ombra è un terzo pieno dell'uovo."""
    c = Costruttore(.02)
    W, H = .50, .66
    P = [C.uovo_pt(rad(360 / 40 * i), W, H) for i in range(40)]
    lastra(c, P, 0, .05, "avorio", cont=True, M=FR)
    s = .40 * k
    def taglia(P, f):                                    # taglio di un poligono convesso con un semipiano
        out = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            if (f(a) >= 0) != (f(b) >= 0):
                t = f(a) / (f(a) - f(b))
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if f(b) >= 0:
                out.append(b)
        return out
    f = {"sinistra": lambda p: -p[0] - W * (.5 - s), "destra": lambda p: p[0] - W * (.5 - s), "sopra": lambda p: p[1] - H * (1 - s * .92)}[lato]
    lastra(c, taglia(P, f), .05, .02, "#5A2A10", M=FR)
    return c


# ---------------------------------------------------------------------------
# I DUE PULCINI
# ---------------------------------------------------------------------------
def g_io():
    for p in C.POSE:
        scatta("io-" + p, C.protagonista(p), PT_IO, 2.7)


def ciglia():
    """Il fratello «sicuro» con gli occhi chiusi: il battito di ciglia."""
    vero = C._occhio
    C._occhio = lambda c, F, k=1.0, *a, **b: C._arco_occhio(c, F, False, 1.05)
    try:
        return C.fratello("sicuro")
    finally:
        C._occhio = vero


def testa_buco(k=.965):
    """Il corpo del fratello un filo più piccolo, per bucare ciuffo e accessori senza lasciare fessure quando si muovono."""
    c = Costruttore(0)
    r = C.TESTA_SUA
    E(c, r[0], tuple(q * k for q in r[1]), "miele", seg=16, an=10)
    E(c, (0, .02, .275), (.375 * k, .32 * k, .27 * k), "miele", seg=14, an=9)
    return c


# quanto sono grandi gli occhi di ogni faccia (sinistro, destro) e quanto li copre il sognatore; 0 = chiusi, solo occhiaie
OCCHI = {"sicuro": (1.06, 1.06), "dubbioso": (0, 1.10), "confuso": (1.56, 1.16), "spaventato": (1.70, 1.70), "felice": (0, 0), "dorme": (0, 0)}
CIGLIO = {"sicuro": 0, "dubbioso": .5, "confuso": .4, "spaventato": 1.0, "felice": 0, "dorme": 0}


def sognatore(faccia):
    """Palpebre a mezz'asta sugli occhi di quella faccia, e le occhiaie."""
    c = Costruttore(.012)
    M = T(C.TESTA_SUA[0])
    for s, k in zip((-1, 1), OCCHI[faccia]):
        F = C._su(M, C.TESTA_SUA[1], s * 31, 3, .0)
        g = 1.0 if not k else k
        if k:
            C._palpebra(c, F, .090 * k, .100 * k, .50, 0, "miele", .052 + .010 * k)
        z = -.082 if g < 1.12 else -.082 - .05 * (g - 1)
        Tu(c, [(-.070, -.040, z), (0, -.046, z - .026), (.070, -.036, z)], [.010, .017, .010], "cannella_3", 5, cont=False, M=F)
        Tu(c, [(-.045, -.034, z - .040), (0, -.036, z - .054), (.045, -.030, z - .040)], [.006, .011, .006], "cannella_2", 5, cont=False, M=F)
    return c


def testardo(faccia):
    """Sopracciglia folte: più alte quando gli occhi sono sgranati."""
    c = Costruttore(.012)
    M = T(C.TESTA_SUA[0])
    for s in (-1, 1):
        F = C._su(M, C.TESTA_SUA[1], s * 29, 22 + 9 * CIGLIO[faccia], .012)
        for i, (x, z, a) in enumerate(((-.095, -.046, 34), (-.045, -.022, 24), (.010, .004, 16), (.060, .020, 2))):
            C.piuma(c, (s * x, -.012 - .003 * i, z), (s * math.cos(rad(a)), -.10, math.sin(rad(a))), .118, .078, "cannella_3" if i % 2 else "guscio", (0, -1, .1), M=F)
    return c


def g_fratello():
    for f in C.FACCE:
        scatta("fratello-" + f, C.fratello(f), PT_FRATELLO, 2.7, "nido")
    scatta("fratello-ciglia", ciglia(), PT_FRATELLO, 2.7, "nido")
    az = C.ANCORA_CIUFFO
    for p in C.CIUFFI:
        c = pezzo(T(az), C.ciuffo, p)
        # l'ancora del ciuffo è l'attaccatura: lì il canvas lo fa dondolare
        scatta("ciuffo-" + p, c, PT_FRATELLO, 2.7, "nido", buchi=[testa_buco()], ancora=(az[0], az[2]))
        scatta("ciuffo-%s-fifone" % p, pezzo(T(az), C.ciuffo, p), PT_FRATELLO, 2.7, "nido", buchi=[testa_buco(), C.accessorio("fifone")], ancora=(az[0], az[2]))
    for q in ("fifone", "chiacchierone", "poeta"):
        scatta("carattere-" + q, C.accessorio(q), PT_FRATELLO, 2.7, "nido", buchi=[testa_buco()] if q != "poeta" else [])
    for f in C.FACCE:
        scatta("sognatore-" + f, sognatore(f), PT_FRATELLO, 2.7, "nido", buchi=[testa_buco()])
        scatta("testardo-" + f, testardo(f), PT_FRATELLO, 2.7, "nido", buchi=[testa_buco()])
    # l'impostore, quando lo si smaschera: stesso corpo, piume verde cuculo
    vere = C.TINTE_SUE
    C.TINTE_SUE = ("cuculo", "#CDB960", "cuculo_2", "#E8DCA0")
    c = C.fratello("dubbioso").unisci(C.ciuffo("storto", C.TINTE_SUE), T(az)).unisci(C.accessorio("testardo"))
    C.TINTE_SUE = vere
    scatta("cuculo", c, PT_FRATELLO, 2.7, "nido")


def g_uova():
    for t in ("fratello", "cuculo"):
        u = C.uovo(t)
        scatta("uovo-%s-retro" % t, u["retro"], 65, 2.4, contorno=False)
        scatta("uovo-%s-fronte" % t, u["fronte"], 65, 2.4, contorno=False)
    for t in ("fratello", "mio", "cuculo"):
        for p in ("sotto", "sopra"):
            scatta("mezzo-%s-%s" % (t, p), C.mezzo_guscio(p, t), 72, 2, "alba")


# ---------------------------------------------------------------------------
# SERPENTE, RAMO, NUVOLETTE
# ---------------------------------------------------------------------------
R = C.R_RAMO


def ramo_dritto(H=6.3):
    """Il ramo di costruisci.ramo(), ma dritto e senza tacche: quelle le mette il canvas secondo la difficoltà."""
    c = Costruttore(.024)
    rng = random.Random(3)
    n = 20
    Tu(c, [(0, 0, H * i / n) for i in range(n + 1)], [R * rng.uniform(.95, 1.05) for i in range(n + 1)], "corteccia", 9)
    for i in range(17):
        a, z = rng.uniform(-1.2, 1.2), .15 + i * .36
        r = R * 1.02
        Tu(c, [(r * math.sin(a), -r * math.cos(a), z), (r * math.sin(a + .08), -r * math.cos(a + .08) - .006, z + .15), (r * math.sin(a), -r * math.cos(a), z + .28)], [.004, .017, .004], "corteccia_3" if i % 3 else "corteccia_2", 4, cont=False)
    return c


def tacca(viva):
    """Intaglio a mandorla, legno chiaro e taglio scuro."""
    c = Costruttore(.024)
    for (w, h, y, col) in ((.215, .095, R * .85, "#F2C98A" if viva else "legno"), (.170, .026, R * .85 + .052, "corteccia_3")):
        m = [(-w, .02), (-w * .5, h * .8), (w * .1, h), (w * .6, h * .7), (w, -.02), (w * .5, -h * .8), (-w * .1, -h), (-w * .6, -h * .7)]
        lastra(c, m, y, .05, col, cont=y < R * .9, M=FR)
    return c


def nidino():
    """In cima al ramo: il nido con le due uova. È lì che il serpente dà la testata."""
    c = Costruttore(.024)
    rng = random.Random(5)
    for x, col, g in ((-.17, "cannella_2", 10), (.17, "miele", -8)):
        E(c, (x, .02, .40), (.185, .16, .235), col, R=Ry(g), seg=12, an=9)
    c.aggiungi(*C.tornio([(.0, .16), (.08, .34), (.24, .42), (.24, .30), (.12, 0)], 14), mat("rametti_3"))
    for i in range(15):
        a = -100 + 200 * (i * .618 % 1)
        z = .05 + .17 * (i % 5) / 4
        r = .40 + .06 * (z / .2)
        P = [(r * math.sin(rad(a + d)), -r * math.cos(rad(a + d)), z + rng.uniform(-.03, .03)) for d in (-34, -11, 11, 34)]
        Tu(c, P, [.018, .030, .030, .014], ("rametti", "rametti_2", "rametti")[i % 3], 4)
    return c


def rondella():
    """La fetta di legno dove si vede un colpo che il serpente sente: orlo verde, solo suo."""
    c = Costruttore(.030)
    c.aggiungi(*C.tornio([(0, .300), (.05, .300), (.07, .275)], 18), mat("oliva_3"), M=FR)
    c.aggiungi(*C.tornio([(.066, .245), (.075, .24)], 18), mat("oliva_nube"), M=FR, contorno=False)
    return c


def nuvola(w, h, chi, r=.115, n=13):
    """Nuvoletta dei pensieri fatta su misura del motore (w x h punti/100, bozzi compresi), origine al centro."""
    c = Costruttore(.018)
    orlo, dentro = ("nube_bordo", "nube") if chi == "fratello" else ("oliva_3", "oliva_nube")
    a, b = w / 2 - r * 1.05, h / 2 - r * 1.05
    e = 2.7                                              # superellisse: più spazio dentro di un'ellisse
    giro = lambda t, k=0.0: ((a + k) * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), (b + k) * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t)))
    fitti = [giro(2 * math.pi * i / 400) for i in range(400)]
    for i, (x, z, _, _) in enumerate(C._passi_uguali(fitti, sum(math.dist(fitti[j - 1], fitti[j]) for j in range(400)) / n)):
        k = r * (1.0 + .10 * math.sin(i * 2.6))
        E(c, (x, 0, z), (k, .08, k), orlo, seg=12, an=7)
    lastra(c, [giro(2 * math.pi * i / 60, .045) for i in range(60)], .085, .02, dentro, M=FR)
    return c


def bolla(chi, k):
    c = Costruttore(.018)
    orlo, dentro = ("nube_bordo", "nube") if chi == "fratello" else ("oliva_3", "oliva_nube")
    E(c, (0, 0, 0), (k, k * .7, k), orlo, seg=12, an=8)
    c.aggiungi(*C.tornio([(0, k * .62), (.01, k * .6)], 12), mat(dentro), M=FR @ T((0, 0, k * .68)), contorno=False)
    return c


def g_serpente():
    scatta("ramo", ramo_dritto(), PT_SERPE, 2.4, taglia=(-.26, .26, 0, 6.3))
    scatta("tacca", tacca(False), PT_SERPE, 2.6)
    scatta("tacca-viva", tacca(True), PT_SERPE, 2.6)
    scatta("nidino", nidino(), PT_SERPE, 2.6)
    scatta("rondella", rondella(), PT_SERPE, 2.8)
    for p in C.POSE_SERPENTE:
        buco = Costruttore(0)
        Tu(buco, [(0, 0, -1), (0, 0, 4)], R, "corteccia", 16, cont=False)
        scatta("serpente-" + p, C.serpente(p), PT_SERPE, 3, buchi=[buco])
    vera = C._palpebra                                   # prima di svegliarsi: la palpebra tutta giù
    C._palpebra = lambda c, F, rx, rz, quanto, *a, **b: vera(c, F, rx, rz, .93, *a, **b)
    c = C.serpente("ascolta")
    C._palpebra = vera
    scatta("serpente-dorme", c, PT_SERPE, 3, buchi=[buco])
    c = Costruttore(.020)
    for g, s in ((70, 1), (15, .85)):
        C._foglia(c, (0, 0, 0), (math.cos(rad(g)), -.05, math.sin(rad(g))), .50 * s, .26 * s, "corteccia_2")
    scatta("fogliolina", c, PT_SERPE, 2.4)


def g_nuvole():
    scatta("nuvola-v", nuvola(1.48, .96, "fratello", .13, 14), 100, 2.2)
    scatta("nuvola-o", nuvola(1.06, .88, "fratello", .12, 12), 100, 2.2)
    scatta("nuvola-verde", nuvola(.69, .60, "serpente", .085, 11), 100, 2.6, spess=.016)
    for i, k in enumerate((.055, .035)):
        scatta("bolla-%d" % (i + 1), bolla("fratello", k), 100, 2.6, spess=.012)
        scatta("bolla-verde-%d" % (i + 1), bolla("serpente", k * .9), 100, 2.6, spess=.012)


# ---------------------------------------------------------------------------
# TAVOLETTA, ZONE, CONTATORI (misure in punti/100; il canvas li allunga tenendo fermi i bordi)
# ---------------------------------------------------------------------------
def asse_tavoletta():
    """Pezzo di corteccia 218 x 250 senza caselle: più scuro di quello dei modelli, così l'avorio si stacca."""
    c = Costruttore(.018)
    rng = random.Random(14)
    W, H = 2.18, 2.50
    P = []
    for x0, z0, x1, z1, n in ((-W / 2 + .07, .03, W / 2 - .07, .03, 11), (W / 2 - .03, .07, W / 2 - .03, H - .07, 12), (W / 2 - .07, H - .03, -W / 2 + .07, H - .03, 11), (-W / 2 + .03, H - .07, -W / 2 + .03, .07, 12)):
        for i in range(n):
            t = i / (n - 1)
            s = rng.uniform(-.016, .016)
            P.append((x0 + (x1 - x0) * t + (s if x0 == x1 else 0), z0 + (z1 - z0) * t + (s if z0 == z1 else 0)))
    lastra(c, P, 0, .08, "corteccia_3", cont=True, M=FR)
    lastra(c, tondo_rett(W - .11, H - .11, .06, 4, 0, H / 2), .08, .035, "#94622F", M=FR)
    lastra(c, tondo_rett(W - .15, H - .15, .05, 4, 0, H / 2), .115, .012, "#7E5029", M=FR)
    for i in range(13):                                  # venature
        z = .12 + (H - .24) * i / 12 + rng.uniform(-.05, .05)
        Tu(c, [(-W / 2 + .09, -.128, z), (-.35, -.128, z + rng.uniform(-.03, .03)), (.4, -.128, z + rng.uniform(-.03, .03)), (W / 2 - .09, -.128, z)], .006, ("#6B4222", "#8E5C30")[i % 2], 4, cont=False, piatto=.3)
    return c


def casella(viva, w=.57, h=.52):
    """Buca nel legno: orlo scuro, fondo, e il filo di luce sul bordo basso. viva = quando tocca a me rispondere."""
    c = Costruttore(0)
    lastra(c, tondo_rett(w, h, .09), 0, .010, "#FFD79A" if viva else "#A8713C", M=FR)
    lastra(c, tondo_rett(w - (.036 if viva else .012), h - (.036 if viva else .022), .08, 5, 0, 0 if viva else .008), .010, .004, "#2A150A", M=FR)
    lastra(c, tondo_rett(w - (.064 if viva else .05), h - (.066 if viva else .06), .066, 5, 0, -.010), .014, .004, "#6A3E1E" if viva else "#4C2B16", M=FR)
    return c


def zona(viva, w=.81, h=.88):
    """Un tasto di legno smussato: spento quando non tocca a me, orlato di lume quando posso battere."""
    c = Costruttore(.018)
    lastra(c, tondo_rett(w - .03, h - .03, .15, 6), 0, .06, "#FFDDA6" if viva else "#7A5230", cont=True, M=FR)
    lastra(c, tondo_rett(w - (.085 if viva else .065), h - (.085 if viva else .065), .125, 6), .06, .03, "#8A4F26" if viva else "#4E2D18", M=FR)
    lastra(c, tondo_rett(w - .15, h - .15, .10, 6), .09, .010, "#713C1B" if viva else "#432513", M=FR)
    return c


def uovetto(rotto):
    """Contatore delle crepe."""
    c = Costruttore(.020)
    W, H = .150, .195
    lastra(c, [C.uovo_pt(rad(15 * i), W, H) for i in range(24)], 0, .03, "guscio" if rotto else "avorio", cont=True, M=FR)
    if rotto:
        P = [(-.02, .185), (.022, .135), (-.024, .092), (.020, .052), (-.004, .012)]
        for w, y, col in ((.013, .031, "crepa"),):
            lastra(c, [(x - w * (1 - abs(i - 2) * .22), z) for i, (x, z) in enumerate(P)] + [(x + w * (1 - abs(i - 2) * .22), z) for i, (x, z) in enumerate(P)][::-1], y, .006, col, M=FR)
    return c


def parti():
    """Le quattro parti del corpo, per i tasti: la testa col becco in avanti, l'ala aperta, la zampa, la schiena con la codina."""
    t = C.TINTE_MIE
    out = {}
    c = Costruttore(.030)                                # becco: testa di profilo verso sinistra
    M = Rz(-78)
    E(c, (0, 0, 0), (.31, .30, .285), t[0], seg=14, an=10, M=M)
    C._occhio(c, C._su(M, (.31, .30, .285), 47, 8, 0), 1.35)
    C._becco(c, C._su(M, (.31, .30, .285), 0, -8, -.012), 2.0)
    c.unisci(C.ciuffo("dritto", t, .8), T((.03, 0, .27)) @ Ry(14))
    out["becco"] = c
    c = Costruttore(.030)
    C._ala_aperta(c, I4, 1, 1.25, t, 26)
    out["ala"] = c
    c = Costruttore(.022)
    C._zampa(c, (.10, 0, .52), (0, -.02, .16), (-.35, -.1, -1), 2.1, 38, su=(0, -1, .1))
    out["zampa"] = c
    out["schiena"] = C.protagonista("schiena")
    out["schiena"].spess = .030
    return out


def g_legni():
    scatta("tavoletta", asse_tavoletta(), 100, 2, "piatta", taglia=(-1.09, 1.09, 0, 2.50), ancora=(-1.09, 2.50))
    for v, n in ((False, "casella"), (True, "casella-viva")):
        scatta(n, casella(v), 100, 2.2, "piatta", contorno=False, taglia=(-.285, .285, -.26, .26), ancora=(-.285, .26))
    for v, n in ((False, "zona"), (True, "zona-viva")):
        scatta(n, zona(v), 100, 2.2, "piatta", taglia=(-.405, .405, -.44, .44), ancora=(-.405, .44))
    scatta("uovetto-intero", al_centro(uovetto(False)), 100, 3.2, "piatta", spess=.012)
    scatta("uovetto-rotto", al_centro(uovetto(True)), 100, 3.2, "piatta", spess=.012)
    for n, c in parti().items():
        L = [max(p[i] for p in c.v) - min(p[i] for p in c.v) for i in (0, 2)]
        scatta("parte-" + n, al_centro(c), 34 / max(L), 3)


# ---------------------------------------------------------------------------
# ALBA E ALBERO DEI NATI
# ---------------------------------------------------------------------------
def g_alba():
    n = C.nido(True)
    scatta("nido-alba-retro", n["retro"], 125, 1.8, "alba", spess=.018)
    scatta("nido-alba-fronte", n["fronte"], 125, 1.8, "alba", spess=.018)
    scatta("abbraccio", C.abbraccio(), 132, 2, "alba")


PT_ALBERO = 78


def g_albero():
    vero = C.posatoi
    C.posatoi = lambda pagina="radici": []
    tronco, radici = C.albero("seguito"), C.albero("radici")
    nf = len(tronco.f)
    C.posatoi = lambda pagina="radici": [(1.42, .95 + .54 * i) for i in range(5)]
    tutto = C.albero("seguito")
    C.posatoi = vero
    scatta("tronco", tronco, PT_ALBERO, 1.6, "alba", taglia=(-.68, .68, 0, C.PASSO_ALBERO))
    scatta("radici", radici, PT_ALBERO, 1.6, "alba", taglia=(-1.62, 1.62, -.10, 1.30))
    per = (len(tutto.f) - nf) // 5                       # facce di ogni ramo
    buco = Costruttore(0)                                # il ramo esce da dietro il fianco del tronco
    buco.aggiungi(*C.tornio([(-2, .54), (2, .54)], 16), mat("tronco"), M=Sc(1, 1.1, 1), contorno=False)
    for i in range(3):
        a, b = nf + per * i, nf + per * (i + 1)
        c = Costruttore(tutto.spess)
        c.mats = list(tutto.mats)
        usati = sorted({v for f in tutto.f[a:b] for v in f})
        ri = {v: k for k, v in enumerate(usati)}
        c.v, c.c = [tutto.v[v] for v in usati], [tutto.c[v] for v in usati]
        c.f, c.m, c.bordo, c.liscio = [[ri[v] for v in f] for f in tutto.f[a:b]], tutto.m[a:b], tutto.bordo[a:b], tutto.liscio[a:b]
        c.trasforma(T((0, 0, -(.95 + .54 * i))))
        # origine: il centro del tronco, all'altezza dei piedi dell'uccellino (che si posa a x = 1,42)
        scatta("ramo-nato-%d" % (i + 1), c, PT_ALBERO, 1.8, "alba", buchi=[buco], taglia=(.44, 2.62, -.66, .48))


def g_uccellini():
    for t in C.TINTE:
        for p in C.POSE_UCCELLINO:
            scatta("uccellino-%s-%s" % (t, p), C.uccellino(t, p), 92, 2, "alba")


GRUPPI = {"guscio": g_guscio, "ombre": g_ombre, "figurine": g_figurine, "io": g_io, "fratello": g_fratello, "uova": g_uova, "serpente": g_serpente, "nuvole": g_nuvole,
          "legni": g_legni, "alba": g_alba, "albero": g_albero, "uccellini": g_uccellini}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for voce in sys.argv[1:] or list(GRUPPI):
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (nome, "-" + FILTRO if FILTRO else "")), "w"), indent=1)


if __name__ == "__main__":
    principale()
