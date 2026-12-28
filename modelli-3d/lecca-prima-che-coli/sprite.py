# -*- coding: utf-8 -*-
"""
Lecca Prima che Coli - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py cono ottavio          # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py posti:festa-o         # solo gli sprite del gruppo il cui nome contiene «festa-o»

Riusa costruisci.py (stessi modelli, stessa luce) e scrive in .prove/leccacono-sprite/grezzi/ (o in USCITA=<cartella>)
un PNG trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: ortografica, inclinata di 8 gradi. 1 unità dei modelli = 100 punti del canvas.
L'origine del cono sullo schermo è il CENTRO DELL'ORLO, la stessa di Motore.posto(j, u).

COME GIRA IL CONO. Cialda e corpo delle palline si ripetono ogni 45 gradi, cioè ogni spicchio: 16 fotogrammi coprono
uno spicchio e bastano per tutto il giro, con la luce sempre a destra. Il corpo delle palline è neutro: lo tinge il gioco con
la rampa di ogni gusto (misurata da atlante.py sui render colorati «tinta-*»). I pezzetti (scaglie, semini, cristalli) non si
ripetono: sono piccoli sprite che il gioco mette in tre dimensioni sulla pallina.
"""
import json
import math
import os
import random
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector, noise

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, ico, mat, rad, scatola  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "leccacono-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
PT = 100.0                                 # punti per unità
SU, GIU = math.cos(rad(C.INCLINA)), math.sin(rad(C.INCLINA))
GIRI = 16                                  # fotogrammi per spicchio (45 gradi)
ORLO = (0, 0, C.ALTO_CONO)
META = {}
FILTRO = ""


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def alto(p):
    """Altezza sullo schermo di un punto del mondo."""
    return p[2] * SU + p[1] * GIU


def camera(x0, x1, v0, v1, u):
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((x1 - x0) * u)), max(8, math.ceil((v1 - v0) * u))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, GIU, SU)) * (v1 - ry / u / 2) - Vector((0, SU, -GIU)) * 60
    cam.rotation_euler = (rad(90 - C.INCLINA), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def scatta(nome, c, M=None, px=2.4, ancora=(0, 0, 0), punti=None, taglio=None, altri=(), luce=1.0, espo=0.0, margine=0.03):
    """M porta il modello al suo posto; ancora e punti in coordinate del modello; px = pixel per punto del canvas;
    taglio = altezza z sotto la quale non si inquadra; altri = [(Costruttore, come)] con come «nascosto» (buca l'immagine) o «ombra»."""
    if FILTRO not in nome:
        return
    M = M or Matrix.Identity(4)
    sc = C.svuota()
    sc.view_settings.exposure = espo
    C.luci_ferragosto(luce)
    C.oggetto(c.mesh(nome), M)
    for q, come in altri:
        o = C.oggetto(q.mesh("altro"), M)
        if come == "nascosto":
            o.is_holdout = True
        else:
            o.visible_camera = False
    pp = [M @ Vector(p) for p in c.v]
    u = px * PT
    v0 = min(alto(p) for p in pp) - margine
    if taglio is not None:
        v0 = max(v0, alto(M @ Vector((0, 0, taglio))))
    x0, x1, v1 = min(p.x for p in pp) - margine, max(p.x for p in pp) + margine, max(alto(p) for p in pp) + margine
    rx, ry = camera(x0, x1, v0, v1, u)
    a = M @ Vector(ancora)
    m = {"u": px, "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)]}
    if punti:
        m["punti"] = {}
        for n, p in punti.items():
            q = M @ Vector(p)
            m["punti"][n] = [round((q.x - a.x) * PT, 1), round((alto(a) - alto(q)) * PT, 1)]
    scrivi(nome)
    META[nome] = m
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# CONO: 16 fotogrammi da 2,8 gradi, tagliati dove comincia la mano. Ancora = centro dell'orlo
# ---------------------------------------------------------------------------
TAGLIO = 0.93


def g_cono():
    c = C.cono()
    for f in range(GIRI):                                   # giro positivo = la faccia davanti va verso destra
        scatta("cono-%02d" % f, c, Rz(22.5 + 45 * f / GIRI), 2.4, ORLO, taglio=TAGLIO)
    scatta("cono-morso", C.cono(True), Rz(8), 2.4, ORLO)
    scatta("cono-intero", c, Rz(22.5), 2.0, ORLO)


# ---------------------------------------------------------------------------
# PALLINE: corpo neutro che si ripete ogni 45 gradi. Ancora = centro della base
# ---------------------------------------------------------------------------
def corpo(ruvida=False, colore=None):
    """La pallina di costruisci.py con la stessa forma, ma uguale ogni 45 gradi e senza pezzetti."""
    rnd = random.Random(11)
    SEG, FASCE, OTTO = 32, 13, 4
    asp = 0.036 if ruvida else 0.013
    tab = {(i, k): (rnd.uniform(-asp, asp), rnd.uniform(-asp, asp)) for i in range(FASCE + 1) for k in range(OTTO)}
    v, f = [(0, 0, profilo(0)[1])], []
    for i in range(1, FASCE + 1):
        t = i / FASCE
        for k in range(SEG):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / SEG
            r, z = profilo(t)
            o = Vector((math.cos(8 * a) * 0.8, math.sin(8 * a) * 0.8, 1.7))
            n1, n2 = noise.noise(o), noise.noise(o * 1.9)
            if t > 0.68:
                s = (t - 0.68) / 0.32
                peso = math.sin(math.pi * min(1, s * 1.1)) if s < 0.9 else 0
                r += peso * (0.075 * n2 + 0.015)
                z += peso * (0.13 * n1 + 0.09 * n2)
            r *= 1 + 0.03 * n1
            dr, dz = tab[(i, k % OTTO)]
            r += dr
            z += dz * (0.6 if t < 0.95 else 0)
            v.append((r * math.cos(a), r * math.sin(a), max(0, z)))
    for k in range(SEG):
        f.append([0, 1 + k, 1 + (k + 1) % SEG])
    for i in range(1, FASCE):
        A, B = 1 + (i - 1) * SEG, 1 + i * SEG
        for k in range(SEG):
            l = (k + 1) % SEG
            f += [[A + k, B + k, B + l], [A + k, B + l, A + l]] if i % 2 else [[A + k, B + k, A + l], [A + l, B + k, B + l]]
    f.append([1 + (FASCE - 1) * SEG + k for k in range(SEG)])
    col = C.COL.get(colore, colore) or "#D2D2D2"
    chiaro = C.mescola(col, "#FFFFFF", 0.22)
    cols = []
    for q, fa in enumerate(f):
        z = sum(v[i][2] for i in fa) / len(fa)
        cols.append(mat(chiaro if z < 0.24 else col, 0.35 if ruvida else 0.5))
    return Costruttore().agg((v, f), cols)


def profilo(t):
    """Raggio e altezza del profilo liscio, t da 0 (cima) a 1 (sotto). Disegno.profilo in disegno.js è lo stesso."""
    if t <= 0.68:
        fi = t / 0.68 * rad(104)
        return 0.665 * math.sin(fi), 0.50 + 0.66 * math.cos(fi)
    P = [(0.665 * math.sin(rad(104)), 0.50 + 0.66 * math.cos(rad(104))), (0.735, 0.27), (0.755, 0.15), (0.66, 0.055), (0.30, 0.0)]
    x = (t - 0.68) / 0.32 * 4
    i = min(int(x), 3)
    return P[i][0] + (P[i + 1][0] - P[i][0]) * (x - i), P[i][1] + (P[i + 1][1] - P[i][1]) * (x - i)


def g_palline():
    for n, ruv in (("liscia", False), ("ruvida", True)):
        c = corpo(ruv)
        for f in range(GIRI):
            scatta("%s-%02d" % (n, f), c, Rz(45 * f / GIRI), 2.2)


def g_tinte():
    """Solo per misurare le rampe: la stessa pallina già colorata (non entra nell'atlante)."""
    piu_scuri = {"stracciatella": "#EFE6DC", "crema": "#F8D592", "limone": "#F7E55E"}      # al sole non devono sbiancare
    for g in C.GUSTI:
        scatta("tinta-" + g, corpo(g == "menta", piu_scuri.get(g, g)), None, 2.2)


def g_pezzetti():
    """Visti di faccia, con la superficie della pallina verso chi guarda. Ancora = centro."""
    pz = {
        "pistacchio-1": (ico(1, 0.052), "#6E9A48"), "pistacchio-2": (ico(1, 0.046), "#8A5A3C"), "pistacchio-3": (ico(1, 0.040), "#7FB053"),
        "stracciatella-1": (scatola(0.19, 0.05, 0.052, 0.008), "cioccolato"), "stracciatella-2": (scatola(0.12, 0.05, 0.055, 0.008), "cioccolato"),
        "fragola-1": (ico(1, 0.062), "#E8486A"), "fragola-2": (scatola(0.055, 0.03, 0.034, 0.006), "limone"),
        "limone-1": (scatola(0.12, 0.03, 0.032, 0.006), "#EFBE2A"), "limone-2": (scatola(0.09, 0.03, 0.032, 0.006), "#FFFBD0"),
        "crema-1": (ico(1, 0.024), "#A8743A"),
        "menta-1": (C.da_scala(ico(1, 0.085), (0.8, 0.8, 1.25)), "#D8FFF4"), "menta-2": (C.da_scala(ico(1, 0.075), (0.8, 0.8, 1.2)), "#5CCDB4"),
    }
    for i, (n, (s, col)) in enumerate(pz.items()):
        scatta("pezzo-" + n, Costruttore().agg(s, mat(col, 0.35)), Rx(-12) @ Rz(20 if s[0] and "stracc" not in n else 0), 3.0, margine=0.012)


# ---------------------------------------------------------------------------
# MANO: bucata dal cono (le dita davanti lo coprono, il palmo dietro no). Ancora = centro dell'orlo
# ---------------------------------------------------------------------------
def g_mano():
    c0 = C.cono()
    alto_ = Costruttore().unisci(c0)
    tieni = [i for i, f in enumerate(c0.f) if max(c0.v[k][2] for k in f) > 1.0]
    alto_.f, alto_.m, alto_.liscio = ([q[i] for i in tieni] for q in (alto_.f, alto_.m, alto_.liscio))
    pieno = Costruttore().agg(C.tornio([(1.0, 0), (1.0, C.raggio_cono(1.0) + 0.045), (2.28, C.raggio_cono(2.28) + 0.02), (2.4, 0.64), (2.4, 0)], 32), "cialda")
    for sporca in (False, True):
        c = C.mano(sporca)
        # sotto le dita il cono è fermo: solo il tovagliolino liscio, che girando non cambia
        R = C.raggio_cono
        basso = C.tornio([(0, 0), (0, R(0) + 0.055), (0.75, R(0.75) + 0.052), (1.0, R(1.0) + 0.045), (1.0, 0)], 16, 0)
        vb = Costruttore().agg(basso, ["panna" if (i // 2) % 2 == 0 else "bianco" for i in range(len(basso[1]))])
        c.unisci(vb)
        scatta("mano-appiccicosa" if sporca else "mano", c, None, 2.2, ORLO, taglio=-0.85, altri=[(pieno, "nascosto")])


# ---------------------------------------------------------------------------
# LINGUA: solo la punta. Ancora = dove si attacca il nastro del canvas
# ---------------------------------------------------------------------------
def g_lingua():
    for p in C.POSE_LINGUA:
        scatta("lingua-" + p, C.lingua(p), Rx(6) @ Sc(1.12, 1.12, 1.12), 2.6, (0, 0, 0))


# ---------------------------------------------------------------------------
# OTTAVIO: 5 pose, già girato dalle due parti (la luce resta a destra). Ancora = centro della base
# ---------------------------------------------------------------------------
K_OTT = 0.90


def g_ottavio():
    for lato, gz in (("dx", -28), ("sx", -152)):            # dx = guarda a destra (sta a sinistra del cono)
        M = Rz(gz) @ Sc(K_OTT, K_OTT, K_OTT)
        for nome, d in list(C.POSE_OTTAVIO.items()):
            d2 = dict(d)
            d2.pop("pallina", None)
            C.POSE_OTTAVIO["_"] = d2
            c = C.ottavio("_")
            z = c.base()
            c.appoggia()
            H = T((0, 0, -z)) @ T((d["testa"][0], 0, d["testa"][1])) @ Ry(-d["su"])
            punti = {"bocca": tuple(H @ Vector((0.30, 0, -0.05))), "testa": tuple(H @ Vector((-0.09, 0, 0.115)))}
            scatta("ottavio-%s-%s" % (nome, lato), c, M, 2.4, punti=punti)
            if nome == "pallina-in-testa":                  # la pallina è neutra, a parte: si tinge col gusto caduto
                C.POSE_OTTAVIO["_"] = dict(d)
                tutto = C.ottavio("_").appoggia()
                q = Costruttore()
                verde = mat("pistacchio", 0.45)
                q.v = tutto.v
                idx = [i for i, m in enumerate(tutto.m) if m == verde]
                q.f = [tutto.f[i] for i in idx]
                usati = {}
                q.f = [[usati.setdefault(k, len(usati)) for k in f] for f in q.f]
                q.v = [tutto.v[k] for k in usati]
                q.m = [mat("#D2D2D2", 0.45)] * len(idx)
                q.liscio = [False] * len(idx)
                scatta("cappello-" + lato, q, M, 2.4)
        C.POSE_OTTAVIO.pop("_", None)


# ---------------------------------------------------------------------------
# DISTURBATORI, SOLE, SEGNALI
# ---------------------------------------------------------------------------
def g_bestie():
    for i, p in enumerate(("ali-su", "ali-giu")):           # ancora = la pancia, dove tocca il cono
        scatta("vespa-%d" % (i + 1), C.vespa(p), Rz(-128) @ Sc(1.35, 1.35, 1.35), 3.0, (0, 0, 0.16))
    k = 1.7
    scatta("gabbiano-appostato", C.gabbiano("appostato"), Rz(-150) @ Sc(1.0, 1.0, 1.0), 2.4)
    scatta("gabbiano-volo", C.gabbiano("in-volo"), Rz(-28) @ Sc(k, k, k), 2.0, (0, 0, 0.42), {"becco": (0.55, 0, 0.52)})
    # il cono rubato è quello vero, grande: nel becco resta la sua presa
    scatta("gabbiano-cono", C.gabbiano("col-cono"), Rz(-28) @ Sc(k, k, k), 2.0, (0, 0, 0.42), {"becco": (0.55, 0, 0.52)})
    for p in ("normale", "applauso"):
        scatta("gelataio-" + p, C.gelataio(p), Sc(1.05, 1.05, 1.05), 2.2)


K_OCC = 1.24                                                # occhiali più grandi del modello: la faccia nelle lenti è l'indicatore del freddo


def g_sole():
    k, q = 0.76, 0.92 * K_OCC
    veri = C.occhiali

    def grandi(stato="rosa"):
        c = veri(stato)
        c.v = [(x * K_OCC, y, z * K_OCC) for x, y, z in c.v]
        return c
    C.occhiali = grandi
    for s in C.STATI_SOLE:                                  # punti sx e dx = centro delle lenti (raggio 24 punti)
        scatta("sole-" + s, C.sole(s), Rz(-6) @ Sc(k, k, k), 2.8, punti={"sx": (-0.265 * q, -0.55, 0.07), "dx": (0.265 * q, -0.55, 0.07)})
        scatta("faro-" + s, C.faro_pista(s), Rz(-6) @ Sc(k, k, k), 2.8, punti={"sx": (-0.265 * q, -0.33, 0.03), "dx": (0.265 * q, -0.33, 0.03)})
    C.occhiali = veri
    scatta("nuvola-1", C.nuvola(1), Sc(0.82, 0.82, 0.82), 2.0, (0, 0, 0.35))
    scatta("nuvola-2", C.nuvola(2), Sc(0.82, 0.82, 0.82), 2.0, (0, 0, 0.25))


def g_segnali():
    scatta("stellina", C.stellina(), Sc(0.5, 0.5, 0.5), 2.6)
    scatta("scaglia", C.scaglia(), Sc(0.6, 0.6, 0.6), 2.6)
    scatta("ombrellino", C.ombrellino(), Ry(-20) @ Sc(0.62, 0.62, 0.62), 2.4)
    scatta("ciliegia", C.ciliegia(), Sc(0.6, 0.6, 0.6), 2.4)
    scatta("cialdina", C.cialdina(), Ry(18) @ Sc(0.6, 0.6, 0.6), 2.4)
    V = C.COL["bianco"]
    C.COL["bianco"] = "#D2D2D2"                             # neutri come il corpo delle palline: si tingono uguale
    scatta("spiaccicata", C.pallina_spiaccicata(), Rx(16) @ Sc(0.62, 0.62, 0.62), 2.2)
    for i in (1, 2, 3):
        scatta("schizzo-%d" % i, C.schizzo(i), Rx(14) @ Sc(1.15, 1.15, 1.15), 2.4)
    C.COL["bianco"] = V


# ---------------------------------------------------------------------------
# POSTI: un'immagine sola per posto e orientamento, senza giunte
# ---------------------------------------------------------------------------
SCORTA = 10                                                 # punti in più tutt'attorno, per lo scossone
PX_POSTO = 2.0
FORMATI = {"v": (360, 640), "o": (640, 360)}
# in orizzontale: strisce (altezza in punti dal basso, colore)
CIELI_O = {
    "lungomare": [(0, "#FFEBCB"), (74, "#FFEFD6"), (75, "#C9F1EA"), (100, "#9FE4DE"), (163, "#86DCD8"), (164, "#FFF0E0"), (250, "#FFE2CC"), (380, "#FFD9BF")],
    "lunapark": [(0, "#F7DDE6"), (74, "#FBE6EA"), (75, "#BDEBE6"), (118, "#A9E4E0"), (119, "#FFF1E6"), (250, "#FFE0D6"), (380, "#FFCFD0")],
    "rifugio": [(0, "#CFE6B8"), (84, "#DDEEC8"), (85, "#E9F4F4"), (200, "#E3F3F6"), (380, "#C4E6F0")],
    "festa": [(0, "#4A4B8F"), (74, "#5558A0"), (75, "#3B55A6"), (163, "#2E3F8F"), (164, "#6A5DAE"), (250, "#4C4A9A"), (380, "#343678")],
}


def fondale_o(posto):
    """I pezzi rimessi per lo schermo largo: x = 0 al centro, zs in unità dal basso. Il cono sta a x = -0,7: lì dietro resta sgombro."""
    C.VELO[0] = C.VELI[posto]
    out = []

    def metti(c, x, zs, k, y=7.0, rz=0):
        out.append((c, T(C.sch(x, zs, y)) @ Rz(rz) @ Sc(k, k, k)))
    if posto == "lungomare":
        metti(C.molo(), 0.55, 1.30, 0.42, 9)
        metti(C.cabina("corallo"), -2.72, 0.58, 0.72, 7, 12)
        metti(C.cabina("corallo"), -1.88, 0.62, 0.68, 7.4, 8)
        metti(C.ombrellone("corallo"), 1.42, 0.56, 0.60, 6.6)
        metti(C.chiosco(), 2.42, 0.50, 0.50, 7, -10)
        metti(C.gelataio("applauso"), 2.40, 0.975, 0.45, 7, -10)
    elif posto == "lunapark":
        metti(C.ruota_panoramica(), 1.75, 0.72, 0.78, 9)
        metti(C.tendone("menta"), -2.70, 0.52, 0.62, 7)
        metti(C.tendone("fragola"), -1.60, 0.62, 0.50, 7.5)
        metti(C.tendone("lavanda"), 2.80, 0.52, 0.56, 7)
        metti(C.tendone("fragola"), 0.62, 0.62, 0.42, 7.5)
        metti(C.lampadine(7.2, 17), 0, 2.72, 1.0, 8)
    elif posto == "rifugio":
        metti(C.monti(), 1.55, 0.78, 0.95, 10)
        metti(C.monti(), -2.35, 0.78, 0.62, 10.5)
        for i, (x, zs, k) in enumerate(((-2.95, 0.60, 0.74), (-2.25, 0.70, 0.56), (2.95, 0.58, 0.78), (2.35, 0.70, 0.54), (0.35, 0.76, 0.40))):
            metti(C.larice(i), x, zs, k, 7.5 - i * 0.1)
        metti(C.panca(), 1.35, 0.44, 0.66, 5.5, -12)
    else:
        metti(C.molo(), 0.75, 1.30, 0.44, 9)
        metti(C.chiosco(), 2.42, 0.50, 0.50, 7, -10)
        metti(C.ombrellone("lavanda"), -2.55, 0.52, 0.66, 7)
        metti(C.ombrellone("corallo"), -1.75, 0.58, 0.54, 7.4)
        C.VELO[0] = None
        metti(C.lampadine(7.2, 17), 0, 2.85, 1.0, 8)
        metti(C.lampadine(7.2, 13), 0.4, 2.20, 0.95, 7.5)
    C.VELO[0] = None
    metti(C.ringhiera(7.2), 0, -0.62, 1.0, -0.9)
    return out


def quinta(posto, o):
    """Cielo, mare e sabbia a colore pieno. La rampa segue l'altezza dell'immagine, scorta compresa."""
    w, h = FORMATI[o]
    st = [(z * 100, c) for z, c in C.CIELI[posto]] if o == "v" else CIELI_O[posto]
    m = bpy.data.materials.new("cielo_%s_%s" % (posto, o))
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, sep, ramp, em, out = (nt.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB", "Emission", "OutputMaterial"))
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    dove = lambda z: min(1, max(0, (z + SCORTA) / (h + 2 * SCORTA)))
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0, C.lineare(st[0][1])
    el[1].position, el[1].color = 1, C.lineare(st[-1][1])
    for z, c in st[1:-1]:
        el.new(dove(z)).color = C.lineare(c)
    q = Costruttore().agg(([(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [[0, 1, 2, 3]]), m)
    ob = C.oggetto(q.mesh("cielo"), T(C.sch(0, h / 200, 14)))
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False


def g_posti():
    for p in C.POSTI:
        for o in ("v", "o"):
            nome = "posto-%s-%s" % (p, o)
            if FILTRO not in nome:
                continue
            nuova_scena()
            sc = C.svuota()
            sc.render.film_transparent = False
            w, h = FORMATI[o]
            quinta(p, o)
            for c, M in C.fondale(p) if o == "v" else fondale_o(p):
                C.oggetto(c.mesh("fondo"), M)
            C.luci_ferragosto(0.92 if p == "festa" else 1.0)
            camera(-(w / 2 + SCORTA) / PT, (w / 2 + SCORTA) / PT, -SCORTA / PT, (h + SCORTA) / PT, PX_POSTO * PT)
            scrivi(nome)
            META[nome] = {"u": PX_POSTO, "ancora": [SCORTA * PX_POSTO] * 2, "posto": 1}
            print("  " + nome, flush=True)


GRUPPI = {"cono": g_cono, "palline": g_palline, "tinte": g_tinte, "pezzetti": g_pezzetti, "mano": g_mano, "lingua": g_lingua, "ottavio": g_ottavio,
          "bestie": g_bestie, "sole": g_sole, "segnali": g_segnali, "posti": g_posti}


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
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (g, "-" + FILTRO if FILTRO else "")), "w"))


if __name__ == "__main__":
    principale()
