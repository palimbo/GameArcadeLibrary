# -*- coding: utf-8 -*-
"""
Doccia Scozzese - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py clienti fila          # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py fondi:nave-o          # solo gli sprite del gruppo il cui nome contiene «nave-o»

Riusa costruisci.py (stessi modelli) e scrive in .prove/doccia-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA è di fronte, ortografica, con la camera 4 gradi sopra l'orizzonte (come scena.png). Gli otto fondi sono
immagini a tutto schermo, una per bagno e per verso: muro, corridoio, pavimento, vasca intera, anello, tenda raccolta e
soffione. Le misure stanno in VERSI e BAGNO e sono le stesse di scena.js: se si cambia una, si cambia anche l'altra.
Tubo, acqua, termometro, tubicini, schiuma e vapore li disegna scena.js.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, D, E, I4, Rx, Ry, Rz, Sc, T, Tu, B, mat, materiale, rad  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "doccia-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
TILT = 4.0
SI, CO = math.sin(rad(TILT)), math.cos(rad(TILT))
META, FILTRO = {}, ""

# punti del canvas per unità: K del bagno, cx = dove sta X = 0, py = quota del pavimento contro il muro, sof = (x, y) in cui
# il tubo entra nel soffione, vasca = centro della vasca, varco = bordo sinistro e destro del corridoio
VERSI = {"v": {"w": 360, "h": 640, "K": 84.0, "cx": 180, "py": 272, "sof": (133, 40), "vasca": 133, "varco": (272, 361)},
         "o": {"w": 640, "h": 360, "K": 98.0, "cx": 158, "py": 318, "sof": (125, 46), "vasca": 125, "varco": (281, 369)}}
K_CLIENTE, K_FILA, K_TUBO, K_MANO, K_AGGEGGI, K_PADRONA = 105.0, 88.0, 65.0, 68.0, 62.0, 62.0
PX_FONDO = 2.0
S_VASCA, S_SOF, S_SOF2 = .95, .70, .52          # scala di vasca e soffione; S_SOF2 = i due piccoli della palestra
DUE = .54                                        # palestra: distanza dei due soffioni dal centro, in unità

# muri tranquilli: piastrella, seconda piastrella, fuga (contrasto delle fughe sotto il 15%)
MURI = {"pensione": ("#9CCDB4", "#96C8AE", "#8FC0A7"), "palestra": ("#C5B5DC", "#BFAED8", "#B7A6D2"),
        "nave": ("#F1E8D4", "#EDE3CD", "#E2D7BF"), "terme": ("#EFEAE2", "#E9E3D9", "#E0D8CD")}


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


def luci(tipo="scena"):
    sc = bpy.context.scene
    if tipo == "frontale":                      # simmetrica: le manopole girano senza che cambi la luce
        C.mondo(sc, "#F4F4EC", 0.66)
        C.luce("sole", 1.65, "#FFF4E2", direzione=(0, 1, -0.10), ang=20)
        return
    C.mondo(sc, "#EDF3EC", 0.68)
    C.luce("sole", 2.0, "#FFF0D8", direzione=(0.42, 1.0, -0.80), ang=8)
    C.luce("riempimento", 0.55, "#DDEFEA", direzione=(-0.7, 0.8, -0.1), ang=30)


def alto(p):
    return p[1] * SI + p[2] * CO


def camera(x0, x1, v0, v1, u):
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((x1 - x0) * u - 1e-6)), max(8, math.ceil((v1 - v0) * u - 1e-6))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, SI, CO)) * (v1 - ry / u / 2) + Vector((0, -CO, SI)) * 60
    cam.rotation_euler = (rad(90 - TILT), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def gira(c, M):
    n = Costruttore()
    n.unisci(c, M)
    n.contornato = getattr(c, "contornato", False)
    return n


def scatta(nome, c, k, px=2.0, ancora=(0, 0, 0), punti=None, buco=(), luce="scena", spess=None, **extra):
    """k = punti del canvas per unità; px = pixel per punto; buco = modelli che bucano l'immagine."""
    if FILTRO not in nome:
        return
    C.pronto(c, spess or C.SPESS)
    C.svuota_scena()
    luci(luce)
    C.oggetto(c.mesh(nome))
    for q in buco:
        C.oggetto(q.mesh("buco")).is_holdout = True
    usati = {i for f in c.f for i in f}
    vv = [c.v[i] for i in usati]
    m = 0.03
    x0, x1 = min(p[0] for p in vv) - m, max(p[0] for p in vv) + m
    v0, v1 = min(alto(p) for p in vv) - m, max(alto(p) for p in vv) + m
    u = px * k
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    META[nome] = {"u": px, "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)], **extra}
    if punti:
        META[nome]["punti"] = {n: [round((p[0] - a.x) * k, 1), round((alto(a) - alto(p)) * k, 1)] for n, p in punti.items()}
    scrivi(nome)
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# CLIENTI: corpo, facce (bucate dal corpo), fila in accappatoio
# ---------------------------------------------------------------------------
def punti_testa(n):
    v, (_, _, alta, z0) = C.VOLTI[n], C.CUFFIE[n]
    return {"occhi": (0, -.3, v["ez"]), "bocca": (0, -.3, v["bz"]), "orlo": (0, -.28, z0 + .02), "cima": (0, 0, z0 + alta), "guancia": (v["gx"], -.25, v["gz"])}


def g_clienti():
    for n in C.CLIENTI:
        for var in ("normale", "gonfia") if n == "pecora" else ("normale",):
            p = punti_testa(n)
            p["petto"] = (0, -.31, .26)
            scatta("corpo-" + n + ("-gonfia" if var == "gonfia" else ""), C.corpo(n, var), K_CLIENTE, 2.2, punti=p)
        for e in C.ESPRESSIONI_DI[n]:
            scatta("faccia-%s-%s" % (n, e.replace("_", "-")), C.faccia(n, e), K_CLIENTE, 2.2, buco=[C.pronto(C.corpo(n))])


def g_fila():
    for n in C.CLIENTI:
        scatta("fila-" + n, C.fila(n), K_FILA, 2.1, punti={"testa": C.M_FILA @ Vector((0, 0, 0)), "cartello": (0, -.40, .56)})
    c = Costruttore()                           # il cartello liscio: scala e fascia le scrive il canvas
    B(c, 0, 0, 0, .92, .05, .52, "pino", .016)
    B(c, 0, -.03, 0, .84, .014, .44, "crema", .008, cont=False)
    for s in (-1, 1):
        E(c, s * .40, -.05, -.20, .055, .05, .06, "crema_2", seg=7, an=5)
    scatta("cartello", c, K_FILA, 2.2)


# ---------------------------------------------------------------------------
# MANOPOLE (luce di faccia, perché girano), piastra, raccordi, valvola
# ---------------------------------------------------------------------------
def g_ottoni():
    for n, f in C.MANOPOLE.items():
        # tutte grandi uguali: la punta arriva a 1,12 dal mozzo
        if n == "girasole":                     # la freccia sul petalo di panna, che così sta in cima
            punta, C._punta = C._punta, lambda *a, **k: None
            c = gira(f(), Ry(-360 * .5 / 14))
            C._punta = punta
            punta(c, -.26, .80, .95)
        else:
            c = f()
        r = max(math.hypot(p[0], p[2]) for p in c.v)
        scatta("manopola-" + n if n != "manopola" else "manopola-ottone", gira(c, Sc(*[1.10 / r] * 3)), K_MANO, 2.2, luce="frontale", spess=.016)
    c = Costruttore()
    D(c, 0, 0, 0, 1.26, .05, "crema", 48, r2=1.23)
    c.aggiungi(*C.toro(1.235, .035, 48, 6), mat("ottone"), M=T((0, -.04, 0)), contorno=False)
    scatta("piastra", c, K_MANO, 1.8, luce="frontale", spess=.02)
    for verso, M in (("v", I4), ("o", Ry(90))):
        c = Costruttore()
        C._raccordo(c, I4)
        C._raccordo(c, Rx(180))
        scatta("raccordo-" + verso, gira(c, M), K_TUBO, 2.4, spess=.020)
    vero = C.volantino
    C.volantino = lambda *a, **k: None
    c = C.tubo_valvola("ottone")
    C.volantino = vero
    scatta("valvola", gira(c, Ry(90) @ T((0, 0, -.5))), K_TUBO, 2.4, spess=.020)
    c = Costruttore()
    vero(c, r=.30)
    scatta("volantino", c, K_TUBO, 2.4, luce="frontale", spess=.022)


# ---------------------------------------------------------------------------
# CALDAIA, BRACIERE, LAVATRICE nella finestrella, PADRONA, oggettini
# ---------------------------------------------------------------------------
POSE_BRACIERE = ["tranquillo", "avviso", "vampa"]


def _fiamma(c, x, z, w, h, y, col, pende=0.0):
    p = [(-.5, .12), (-.42, .34), (-.22, .55), (-.10, .78), (.06, 1.0), (.16, .74), (.36, .52), (.48, .30), (.42, .08), (.18, 0), (-.22, 0)]
    c.aggiungi(*C.prisma([(x + u * w + pende * v * v * h, z + v * h) for u, v in reversed(p)], .04), materiale("fiamma_" + col, C.COL[col], emis=.35), M=T((0, y, 0)))


def braciere(posa):
    """Terme: il braciere di bronzo al posto della caldaia. Stessa taglia (1,6), stessi occhi, il fuoco per capelli."""
    c = Costruttore()
    for a in (-1, 0, 1):
        Tu(c, [(a * .26, -.10 - .14 * (a == 0), .62), (a * .36, -.16 - .12 * (a == 0), .30), (a * .30, -.14 - .12 * (a == 0), 0)], [.06, .05, .07], "ottone_scuro", 7)
    c.aggiungi(*C.tornio([(.24, .30), (.27, .34), (.31, .30)], 14), mat("ottone_scuro"), M=Sc(1, .7, 1))
    c.aggiungi(*C.tornio([(.38, .10), (.42, .28), (.56, .46), (.74, .56), (.92, .60), (.93, .50), (.86, .46)], 18), mat("ottone"), M=Sc(1, .8, 1))
    c.aggiungi(*C.tornio([(.86, .60), (.87, .635), (.95, .635), (.96, .60)], 18), mat("ottone_chiaro"), M=Sc(1, .8, 1))
    for s in (-1, 1):
        c.aggiungi(*C.toro(.09, .024, 12, 6), mat("ottone_scuro"), M=T((s * .62, -.05, .72)))
    C.nuvola(c, [(-.34, -.10, .95, .11), (-.12, -.20, .97, .13), (.12, -.20, .97, .13), (.34, -.10, .95, .11), (0, .05, 1.0, .14)], "brace")
    F = {"tranquillo": [(-.20, .22, .34), (.04, .28, .46), (.25, .20, .30)], "avviso": [(-.30, .28, .50), (-.04, .34, .78), (.24, .30, .56)],
         "vampa": [(-.40, .34, .62), (-.16, .40, 1.0), (.16, .44, 1.15), (.42, .32, .66)]}[posa]
    for x, w, h in F:
        _fiamma(c, x, .94, w, h, -.10, "becco", .08 if posa == "vampa" else 0)
        _fiamma(c, x, .94, w * .55, h * .58, -.18, "giallo", .06 if posa == "vampa" else 0)
    H = ("piano", -.50)
    z, ap = .74, {"tranquillo": .7, "avviso": 1.25, "vampa": 1.0}[posa]
    for s in (-1, 1):
        if posa == "vampa":
            C.tratto(c, H, [(s * .26, z + .06), (s * .12, z), (s * .26, z - .05)], .020)
        else:
            C.decal(c, H, C.ellisse(.085, .085 * ap, 12), s * .18, z, "crema", anelli=(1.0,))
            C.decal(c, H, C.ellisse(.040, .045 * ap, 10), s * .17, z, "inchiostro", h=.02, anelli=(1.0,))
        C.tratto(c, H, [(s * .10, z + .10 + (.05 if posa != "tranquillo" else 0)), (s * .28, z + .14)], .020)
    q = {"tranquillo": C.arco(0, .60, .10, .05, 200, 340, 7), "avviso": None, "vampa": None}[posa]
    if q:
        C.tratto(c, H, q, .018)
    else:
        k = 1.0 if posa == "avviso" else 1.7
        C.decal(c, H, C.ellisse(.055 * k, .050 * k, 12), 0, .575, "bocca", anelli=(1.0,))
    return c


def g_aggeggi():
    for p in C.POSE_CALDAIA:
        scatta("caldaia-" + {"tranquilla": "0", "guance_gonfie": "1", "rutta": "2"}[p], C.caldaia(p), K_AGGEGGI, 2.2, punti={"cima": (0, 0, 1.6), "bocca": (0, -.5, .5)})
    for i, p in enumerate(POSE_BRACIERE):
        scatta("braciere-%d" % i, braciere(p), K_AGGEGGI, 2.2, punti={"cima": (0, 0, .95), "bocca": (0, -.5, .58)})
    for i, p in enumerate(C.POSE_LAVATRICE):
        c = Costruttore()
        c.unisci(C.finestrella())
        c.unisci(C.lavatrice(p), T((0, .02, .04)) @ Sc(.96, .96, .96))
        scatta("lavatrice-%d" % i, c, K_AGGEGGI, 2.2, punti={"cima": (0, 0, 1.30), "oblo": (0, -.3, .42)})
    for i, p in enumerate(C.POSE_PADRONA):
        scatta("padrona-%d" % i, C.padrona(p), K_PADRONA, 2.2)
    for n, f in C.OGGETTI.items():
        scatta(n, f(), 80, 2.0)


# ---------------------------------------------------------------------------
# BAGNI
# ---------------------------------------------------------------------------
def meta_vasca(nome, davanti=True):
    """Solo la metà davanti della vasca: sta sopra il cliente e combacia con quella intera del fondo."""
    c = C.pronto(C.vasca(nome))
    q = Costruttore()
    q.mats, q.v = list(c.mats), list(c.v)
    for f, m, b in zip(c.f, c.m, c.bordo):
        y = sum(c.v[i][1] for i in f) / len(f)
        if (y < -.02) and c.mats[m].name != "interno" and not (nome == "palestra" and y > -.20):
            q.f.append(f)
            q.m.append(m)
            q.bordo.append(b)
    q.contornato = True
    return q


def g_bagni():
    k = VERSI["v"]["K"] * S_VASCA
    for n in C.BAGNI:
        scatta("vasca-" + n, meta_vasca(n), k, 2.3, punti={"orlo": (0, -.4, .74)})
        s = C.STILI[n]
        c = Costruttore()
        v, f = C._telo(2.26, 2.30, 11, .055, 88)
        c.aggiungi(v, f, mat(s["tenda"]))
        v, f = C._telo(2.27, .12, 11, .065, 88)
        c.aggiungi(v, f, mat(s["tenda2"]), M=T((-.005, -.004, -.005)), contorno=False)
        scatta("telo-" + n, c, k, 1.6, ancora=(0, 0, 2.30))


def rett(c, x0, x1, z0, z1, y, m):
    c.aggiungi([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [[0, 1, 2, 3]], m, contorno=False)


def parete(nome, zone, passo, tecnica):
    """Muro piastrellato e tranquillo. zone = rettangoli (x0, x1, z0, z1) sulla stessa griglia, così le piastrelle proseguono da una zona all'altra."""
    import random
    c = Costruttore()
    ma, mb, mf = (materiale("%s_%s" % (t, nome), h, .75) for t, h in zip(("pa", "pb", "pf"), MURI[nome]))
    s, g = C.STILI[nome], .012
    for x0, x1, z0, z1 in zone:
        c.aggiungi(*C.scatola(x1 - x0, .10, z1 - z0), mf, M=T(((x0 + x1) / 2, .052, (z0 + z1) / 2)), contorno=False)
        for i in range(math.floor(x0 / passo), math.ceil(x1 / passo)):
            for j in range(math.floor((z0 - C.PIANO) / passo), math.ceil((z1 - C.PIANO) / passo)):
                a, b = max(x0, i * passo + g), min(x1, (i + 1) * passo - g)
                p, q = max(z0, C.PIANO + j * passo + g), min(z1, C.PIANO + (j + 1) * passo - g)
                if b - a < .02 or q - p < .02:
                    continue
                rett(c, a, b, p, q, 0, mb if random.Random(i * 97 + j * 31 + 5).random() < .38 else ma)
                if nome == "nave":
                    for u in (i * passo + .09, (i + 1) * passo - .09):
                        for w in (C.PIANO + j * passo + .09, C.PIANO + (j + 1) * passo - .09):
                            if x0 < u - .03 and u + .03 < x1 and z0 < w - .03 and w + .03 < z1:
                                c.aggiungi([(u + e, -.008, w + h) for e, h in C.ellisse(.022, .022, 8)], [list(range(8))], mf, contorno=False)
    for z, a, b in tecnica:
        B(c, (a + b) / 2, -.012, z, b - a, .04, .13, s["listello"], .012, cont=False)
        if nome == "pensione":
            for k in range(int((b - a) / .3)):
                D(c, a + .16 + k * .3, -.03, z, .030, .010, "crema", 8, cont=False)
    return c


def arredo(nome, qui):
    """Poche cose, e lontane da termometro e testa: qui(px, py) dà il punto del muro sotto quel punto dello schermo."""
    c = Costruttore()
    if nome == "nave":
        for s in (-1, 1):
            x, z = qui(s * .86, 1.62)
            D(c, x, -.01, z, .27, .07, "ottone", 22)
            D(c, x, -.075, z, .205, .012, "oblo", 22, cont=False)
            c.aggiungi(*C.prisma(C.ellisse(.20, .20, 12, 190, 350), .01), mat("zucchero"), M=T((x, -.094, z - .02)), contorno=False)
    elif nome == "palestra":
        for k in range(5):
            x, z = qui(-.88 + .44 * k, 1.35)
            B(c, x, -.06, z, .42, .12, 1.25, "lilla" if k % 2 else "lilla_2", .02)
            for q in range(3):
                B(c, x, -.125, z + .48 - .06 * q, .20, .01, .02, "lilla_scuro", .003, cont=False)
    elif nome == "terme":
        x, z = qui(0, 1.62)
        rett(c, x - 1.02, x + 1.02, z - .40, z + .40, -.018, materiale("cornice_mos", "#D8C48F"))
        rett(c, x - .99, x + .99, z - .37, z + .37, -.022, mat("crema"))
        import random
        rnd = random.Random(3)
        for i in range(20):
            for j in range(7):
                if rnd.random() < .5:
                    a, b = x - .98 + i * .098, z - .36 + j * .103
                    rett(c, a, a + .085, b, b + .088, -.026, materiale("tes%d" % (rnd.random() < .5), "#F0E8D6" if rnd.random() < .5 else "#E6EEEA"))
        for s in (-1, 1):
            C._delfino(c, x + s * .68, z + .06, -s * .58, -.030, "goccia")
    return c                                    # la pensione ha solo le piastrelle


def g_fondi():
    originali = {k: getattr(C, k) for k in ("LARGO", "ALTO", "PIANO", "VARCO")}
    for verso, V in VERSI.items():
        K = V["K"]
        X = lambda px: (px - V["cx"]) / K
        C.PIANO, C.LARGO = 4.31, 4.3
        zeta = lambda py, y=0: ((V["py"] - py) / K + C.PIANO * CO - y * SI) / CO      # quota di un punto dello schermo, alla profondità y
        su, giu = zeta(-8), zeta(V["h"] + 8)
        vx0 = X(V["varco"][0]) + .085
        vz = C.PIANO + (2.40 if verso == "v" else 2.36)
        C.VARCO, C.ALTO = (vx0, 2.15, vz), su
        xv = X(V["vasca"])
        Y = C.Y_VASCA
        for n in C.BAGNI:
            nome = "fondo-%s-%s" % (n, verso)
            if FILTRO not in nome:
                continue
            C.svuota_scena()
            luci()
            metti = lambda c, M=I4: C.oggetto(C.pronto(c).mesh("m"), M)
            passo = {"pensione": .36, "palestra": .42, "nave": .90, "terme": .54}[n]
            sx, dx = X(-10), X(V["w"] + 10)
            if verso == "v":
                zone = [(sx, dx, giu, C.PIANO), (sx, vx0, C.PIANO, su), (vx0, dx, vz, su)]
                lis = [(C.PIANO + 1.02, sx, vx0 - .06), (zeta(628), sx, dx)]
            else:
                zone = [(sx, dx, giu, C.PIANO), (sx, vx0, C.PIANO, su), (vx0, 2.15, vz, su), (2.15, dx, C.PIANO, su)]
                lis = [(C.PIANO + 1.02, sx, vx0 - .06), (zeta(350), 2.24, dx)]
            metti(parete(n, zone, passo, lis))
            s = C.STILI[n]
            c = Costruttore()                   # cornice del varco
            B(c, vx0 - .03, -.03, (C.PIANO + vz) / 2, .11, .14, vz - C.PIANO, s["cornice"], .02)
            fx = 2.35 if verso == "v" else 2.17
            B(c, (vx0 - .11 + fx) / 2, -.03, vz + .05, fx - vx0 + .11, .16, .12, s["cornice"], .02)
            if verso == "o":
                B(c, 2.19, -.10, (giu + su) / 2, .10, .30, su - giu, s["cornice"], .02)
            metti(c)
            metti(arredo(n, lambda a, b: (xv + a, C.PIANO + b)))
            metti(C.corridoio(n))
            metti(C.pavimento(n), T((2.15, 0, 0)) @ Sc(1.0 if verso == "v" else 1.04, 1, 1) @ T((-2.15, 0, 0)))
            metti(C.vasca(n), T((xv, Y, C.PIANO)) @ Sc(*[S_VASCA] * 3))
            h = (V["py"] - 58 * K / 84) / K / 2.68                   # l'anello passa sopra il soffione
            metti(C.tenda(n), T((xv, Y, C.PIANO)) @ Sc(S_VASCA, S_VASCA, h if verso == "v" else (V["py"] - 66) / K / 2.68))
            # soffione: la cima del gambo cade esattamente in V["sof"]
            ys = Y - .25
            px, py = V["sof"]

            def appendi(x, y_px, k):
                q = C.soffione()
                tz = max(v[2] for v in q.v)
                ty = [v[1] for v in q.v if v[2] > tz - 1e-3]
                yy = ys - sum(ty) / len(ty) * k
                metti(q, T((x, yy, zeta(y_px, ys) - tz * k)) @ Sc(k, k, k))
            if n == "palestra":
                z = zeta(py + 7 * K / 84, ys)
                c = Costruttore()
                c.aggiungi(*C.tubo([(X(px) - DUE - .10, ys, z), (X(px) + DUE + .10, ys, z)], .095, 12), mat("ottone"))
                c.aggiungi(*C.tubo([(X(px), ys, z), (X(px), ys, zeta(py, ys))], .13, 12), mat("ottone"))
                for t in (-DUE, 0, DUE):
                    c.aggiungi(*C.tubo([(X(px) + t - .09, ys, z), (X(px) + t + .09, ys, z)], .125, 12), mat("ottone_chiaro"))
                metti(c)
                for t in (-DUE, DUE):
                    appendi(X(px) + t, py + 10 * K / 84, S_SOF2)
            else:
                appendi(X(px), py, S_SOF)
            lp = bpy.data.lights.new("corridoio", "POINT")
            lp.energy, lp.color, lp.shadow_soft_size = 14, C.lineare("#FFDFA8")[:3], .2
            ob = bpy.data.objects.new("corridoio", lp)
            ob.location = ((vx0 + 2.15) / 2, .25, C.PIANO + 2.15)
            bpy.context.scene.collection.objects.link(ob)
            u = PX_FONDO * K
            v1 = C.PIANO * CO + V["py"] / K
            r = camera(X(0), X(V["w"]), v1 - V["h"] / K, v1, u)
            bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = int(V["w"] * PX_FONDO), int(V["h"] * PX_FONDO)
            META[nome] = {"u": PX_FONDO, "ancora": [0, 0], "fondo": 1}
            scrivi(nome)
            print("  %-26s %s" % (nome, r), flush=True)
    for k, v in originali.items():
        setattr(C, k, v)


GRUPPI = {"clienti": g_clienti, "fila": g_fila, "ottoni": g_ottoni, "aggeggi": g_aggeggi, "bagni": g_bagni, "fondi": g_fondi}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for voce in sys.argv[1:] or list(GRUPPI):
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        f = os.path.join(USCITA, "meta-%s.json" % nome)
        vecchi = json.load(open(f)) if FILTRO and os.path.exists(f) else {}
        vecchi.update(META)
        json.dump(vecchi, open(f, "w"), indent=1)


if __name__ == "__main__":
    principale()
