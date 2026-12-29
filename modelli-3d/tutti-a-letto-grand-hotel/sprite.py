# -*- coding: utf-8 -*-
"""
Tutti a Letto al Grand Hotel - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py ospiti porte          # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py ali:terme-o           # solo gli sprite del gruppo il cui nome contiene «terme-o»

Riusa costruisci.py (stessi modelli) e scrive in .prove/letto-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA è a 55 gradi. I pezzi che si muovono sono ortografici, a K = 62 punti del canvas per unità; il canvas li
rimpicciolisce con la distanza. Le quattro ali invece sono immagini a tutto schermo, una per verso, fatte con la
STESSA proiezione che il gioco usa per tappeto, onde e ospiti (tabella VISTE, uguale in scena.js):
  - verticale: il corridoio va in su, prospettiva leggera, punto principale sul lembo del tappeto;
  - orizzontale: il corridoio va da sinistra a destra, ortografica. Non è l'immagine girata: porte, luci e
    personaggi restano dritti, e le porte di sotto guardano anche loro verso la camera.
Il tappeto non è renderizzato: lo disegna scena.js con le misure di costruisci.tappeto().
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
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, blocco, cilindro, lastra, mat, materiale, rad, scatola  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "letto-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
FILA = C.FILA
MEZZO = 1.9                        # mezza larghezza del tappeto nel gioco (nei modelli 1,6: qui prende più spazio)
K = 62.0                           # punti del canvas per unità degli sprite sciolti
VISTE = {"v": {"w": 360, "h": 640, "K": 64.0, "D": 28.0, "x0": 180, "y0": 516},       # d = D + y cos55 - z sin55; k = K D / d
         "o": {"w": 640, "h": 360, "K": 53.0, "x0": 96, "y0": 194}}
MURO_V, MURO_O, SOTTO_O = 2.38, 2.17, -3.72      # dove stanno le porte: in verticale di lato, in orizzontale sopra e sotto
SCORTA, PX_ALA = 6, 2.0            # punti in più tutt'attorno per lo scossone; pixel per punto
META, FILTRO, VISTA = {}, "", [55.0]
SPESSO = [1.0]

_contorna = Costruttore.contorna
Costruttore.contorna = lambda self, sp: _contorna(self, sp * SPESSO[0])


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


def luci(frontale=False):
    sc = bpy.context.scene
    if frontale:                                # simmetrica: frecce e distintivi girano senza che cambi la luce
        C.mondo(sc, "#FFF6EC", 0.85)
        C.luce("sole", 1.6, "#FFF0DC", direzione=(0, 0.35, -1) if VISTA[0] > 45 else (0, 1, -0.35), ang=8)
    else:
        C.mondo(sc, "#E9D8E2", 0.80)
        C.luce("sera", 2.7, "#FFEBCF", direzione=(0.42, 0.62, -1.0), ang=4)
        C.luce("fresca", 0.6, "#C4CCF4", direzione=(-0.7, 0.5, -0.6), ang=30)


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


def gira(c, M):
    n = Costruttore()
    n.unisci(c, M)
    return n


def scatta(nome, c, px=2.2, ancora=(0, 0, 0), punti=None, buco=(), k=K, frontale=False, **extra):
    """px = pixel per punto; ancora e punti in coordinate del modello; buco = modelli che bucano l'immagine."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(frontale)
    C.oggetto(c.mesh(nome))
    for q in buco:
        C.oggetto(q.mesh("buco")).is_holdout = True
    m = 0.04
    x0, x1 = min(p[0] for p in c.v) - m, max(p[0] for p in c.v) + m
    v0, v1 = min(alto(p) for p in c.v) - m, max(alto(p) for p in c.v) + m
    u = px * k
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    META[nome] = {"u": px, "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)], **extra}
    if punti:
        META[nome]["punti"] = {n: [round((p[0] - a.x) * k, 1), round((alto(a) - alto(p)) * k, 1)] for n, p in punti.items()}
    scrivi(nome)
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# OSPITI: disteso, schiena (per rotolare), in volo, appeso, furioso; «dist» = dove va il distintivo
# ---------------------------------------------------------------------------
TAGLIA = {"bambino": 1.12, "ballerina": 1.10, "contessa": 1.04, "cuoco": 1.04, "baritono": 0.97, "generale": 0.97}
_SU = {"bambino": -0.04, "ballerina": -0.02, "contessa": -0.06, "cuoco": 0.03, "baritono": 0.10, "generale": 0.12}


# il risveglio generale: in piedi, occhi aperti, sopracciglia a V, bocca spalancata, i pugni per aria
FURIOSO = dict(mani=((0.50, -0.45, 0.62), (0.66, -0.30, 0.56)), piedi=((0.20, 0.0, -0.95), (0.26, -0.05, -0.95)), rollio=0, girata=0, alza=0, ciglia=-30, bocca=2.0)


def ospite(nome, posa):
    """Come costruisci.ospite, ma insegue anche il punto della pancia e le mani."""
    t = C.OSPITI[nome]
    c = C.manichino(t, FURIOSO if posa == "furioso" else C.POSE_OSPITI["disteso" if posa == "schiena" else posa], posa != "furioso", C._ACCESSORI[nome], 0.017)
    pan = Vector((0, C._davanti(t, max(_SU[nome], t["torso"][0][0])) * t["piatto"], t["anca"] + _SU[nome]))
    cima = Vector((0, 0, t["anca"] + t["tz"]))
    M = {"disteso": Rx(26) @ Rz(90) @ Rx(-90), "schiena": Rx(200) @ Rz(90) @ Rx(-90), "in_volo": Rx(-50), "furioso": Rx(-42),
         "appeso": C.attorno((0, 0, t["anca"] + t["tz"]), Rx(-26))}[posa]
    c.trasforma(M)
    pan, cima = M @ pan, M @ cima
    vv = [p for p, _ in C._vertici_non_contorno(c)]
    lo, hi = (Vector(f(p[i] for p in vv) for i in range(3)) for f in (min, max))
    s = T((0 if posa == "appeso" else -(lo.x + hi.x) / 2, 0 if posa == "appeso" else -(lo.y + hi.y) / 2, -lo.z))
    c.trasforma(s)
    pan, cima, hi, lo = s @ pan, s @ cima, s @ hi, s @ lo
    g = Sc(*[TAGLIA[nome]] * 3)
    c.trasforma(g)
    return c, g @ pan, g @ cima, g @ lo, g @ hi


def g_ospiti():
    SPESSO[0] = 1.0
    for nome in C.OSPITI:
        for posa in ("disteso", "schiena", "in_volo", "appeso", "furioso"):
            c, pan, cima, lo, hi = ospite(nome, posa)
            if posa in ("disteso", "schiena"):
                anc = (0, lo.y * 0.55, 0)                   # il bordo davanti di dove tocca il tappeto
            elif posa in ("in_volo", "furioso"):
                anc = tuple((lo + hi) / 2)                  # gira attorno al centro
            else:
                anc = (0, cima.y, hi.z)                     # le mani, attaccate al lampadario
            scatta("%s-%s" % (nome, posa), c, 2.2, anc, {"dist": pan, "testa": cima}, peso=C.PESI[nome])


# ---------------------------------------------------------------------------
# AMBROGIO: sette pose continue per il lembo (u = 0, 0,5 ... 3), colpo, ribaltato, silenzio; berretti a parte
# ---------------------------------------------------------------------------
# quota delle mani e del lembo a tacca u: la stessa di scena.js
LEMBO = [0.24, 0.44, 0.92, 1.44]
CHIAVI = [dict(lean=56, bac=(0.20, 0.80), alza=34, ciglia=-8), dict(lean=38, bac=(0.10, 0.90), alza=22, ciglia=-8),
          dict(lean=12, bac=(0.05, 0.96), alza=8, ciglia=-4), dict(lean=-7, bac=(0.0, 1.0), alza=10, ciglia=14)]
MANI_X, MANI_Y = 0.40, -0.40


def misto(a, b, k):
    return tuple(misto(x, y, k) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k


def posa_lembo(u):
    i = min(2, int(u))
    k = u - i
    p = {q: misto(CHIAVI[i][q], CHIAVI[i + 1][q], k) for q in CHIAVI[0]}
    h = misto(LEMBO[i], LEMBO[i + 1], k)
    p.update(mani=((MANI_X, MANI_Y, h - 0.02, "a"),) * 2, piedi=((0.14, 0.13, 0.0, "a"), (0.13, -0.09, 0.0, "a")), girata=-60)
    return p


class senza_berretto:
    """Al posto del berretto quattro punti sciolti: dicono dove va messo."""

    def __enter__(self):
        self.b = C.berretto

        def segno(*a, **q):
            c = Costruttore()
            c.v = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
            return c
        C.berretto = segno

    def __exit__(self, *a):
        C.berretto = self.b


def ambrogio(posa):
    C.POSE_AMBROGIO["_"] = posa
    with senza_berretto():
        c = C.ambrogio("_", "tamburello")
    usati = {i for f in c.f for i in f}
    o, x, y, z = (Vector(c.v[i]) for i in range(len(c.v)) if i not in usati)
    M = Matrix((x - o, y - o, z - o)).transposed().to_4x4()
    M.translation = o
    c.v = [p if i in usati else tuple(o) for i, p in enumerate(c.v)]
    return c, M


def g_ambrogio():
    pose = [("u%d" % i, posa_lembo(i / 2), i % 2 == 0) for i in range(7)]
    pose.append(("colpo", dict(lean=50, bac=(0.16, 0.86), alza=30, girata=-60, ciglia=10, bocca=0.6,
                               mani=((0.44, -0.62, 0.42, "a"),) * 2, piedi=((0.14, 0.20, 0.0, "a"), (0.13, -0.16, 0.0, "a"))), True))
    pose.append(("ribaltato", dict(C.POSE_AMBROGIO["ribaltato"]), True))
    for nome, p, cappelli in pose:
        c, M = ambrogio(p)
        for verso, rz in (("v", 180), ("o", 90)):
            if nome == "ribaltato":
                rz = 168 if verso == "v" else 98
            R = Rz(rz)
            b = gira(c, R)
            testa = R @ M @ Vector((0, 0, 0))
            punti = {"testa": testa}
            if "mani" in p and nome != "ribaltato":
                punti["mani"] = R @ Vector((0, p["mani"][0][1], p["mani"][0][2]))
            scatta("ambrogio-%s-%s" % (verso, nome), b, 2.2, (0, 0, 0), punti)
            if cappelli:
                for s in C.BERRETTI:
                    q = C.berretto(s)
                    q.contorna(0.016)
                    scatta("berretto-%s-%s-%s" % (s, verso, nome), gira(q, R @ M), 2.2, tuple(testa), buco=[b])
    c, M = ambrogio(dict(C.POSE_AMBROGIO["silenzio"]))
    R = Rz(12)
    b = gira(c, R)
    testa = R @ M @ Vector((0, 0, 0))
    scatta("ambrogio-silenzio", b, 2.2, (0, 0, 0), {"testa": testa})
    for s in C.BERRETTI:
        q = C.berretto(s)
        q.contorna(0.016)
        scatta("berretto-%s-silenzio" % s, gira(q, R @ M), 2.2, tuple(testa), buco=[b])


# ---------------------------------------------------------------------------
# PORTE (senza targa: è uno sprite a parte), piumone che si gonfia, ascensore
# ---------------------------------------------------------------------------
TARGA_PORTA = (0, -0.13, C.PORTA_H + 0.08 + 0.17)
GIRI = {"sx": C.GIRO, "dx": -C.GIRO, "fr": 0}       # sx = porta sulla parete di sinistra, guarda verso il centro


def g_porte():
    vero = C._piumone
    for g, rz in GIRI.items():
        R = Rz(rz)
        dentro = R @ Vector((0, 0.10, 0.45))
        for stato in ("chiusa", "aperta"):
            c = gira(C.porta(stato), R)
            scatta("porta-%s-%s" % (stato, g), c, 2.0, (0, 0, 0), {"targa": R @ Vector(TARGA_PORTA), "dentro": dentro})
        p = Costruttore()
        vero(p, T((0, 0.02, 0)), "malva", 1.05)
        for x in (-0.13, 0.13):
            p.aggiungi(*C.ico(1, 0.085), mat("malva"), M=T((x, -0.12, 0.66)) @ Sc(0.9, 0.8, 1.2))
        # il solo piumone, senza letto: dalla quota 0,30 in su, bucato dagli stipiti
        q = Costruttore()
        q.mats = list(p.mats)
        q.v = list(p.v)
        for f, m, b in zip(p.f, p.m, p.bordo):
            if p.mats[m].name in ("malva", "piumone_chiaro"):
                q.f.append(f)
                q.m.append(m)
                q.bordo.append(b)
        usati = sorted({i for f in q.f for i in f})
        ind = {i: n for n, i in enumerate(usati)}
        q.v, q.f = [q.v[i] for i in usati], [[ind[i] for i in f] for f in q.f]
        q.contorna(0.014)
        C._piumone = lambda *a, **k: None
        vuota = gira(C.porta("aperta"), R)
        C._piumone = vero
        scatta("piumone-%s" % g, gira(q, R), 2.0, tuple(R @ Vector((0, -0.12, 0.30))), {"porta": (0, 0, 0)}, buco=[vuota])
    for stato, ap in (("chiuso", False), ("aperto", True)):
        c = C.ascensore(ap)
        muro = Costruttore()                    # il muro sopra la porta: nasconde il soffitto della cabina
        muro.aggiungi(*scatola(3, 0.02, 2.0), mat("noce"), M=T((0, 0.10, 2.63)))
        scatta("ascensore-" + stato, c, 2.0, (0, 0, 0), {"a": (-0.48, 0, 1.62), "b": (0.48, 0, 0), "dentro": (0, 0.3, 0)}, buco=[muro])


def g_oggetti():
    for p in ("normale", "piegato"):
        # gancio in cima; dove si attaccano le mani degli appesi, da destra (dove cede) a sinistra
        c = C.lampadario(p)
        scatta("lampadario-" + p, c, 2.2, (0, 0, 1.23), {"m0": (0.52, -0.30, 0.20 if p == "piegato" else 0.36), "m1": (-0.46, -0.32, 0.46), "m2": (0.05, -0.60, 0.36)})
    scatta("carrello", C.carrello(), 2.2, (0, -0.28, 0))
    scatta("vapore", C.vapore(), 1.6, (0, 0, 0))


# ---------------------------------------------------------------------------
# SEGNI: visti di faccia. Targhe, distintivi con i bottoni del peso, frecce, spie, quadro, orologio
# ---------------------------------------------------------------------------
ROSSO_FRECCIA = "#E8402F"


def distintivo(simbolo, peso):
    """La targa della porta con, sul bordo in basso, tanti bottoni d'avorio quanto pesa l'ospite."""
    c = C.targa(simbolo, 0.23)
    for i in range(peso):
        a = rad(-90 + 27 * (i - (peso - 1) / 2))
        q = Costruttore()
        q.aggiungi(*cilindro(14, 0.056, None, 0.05), mat("bianco"), M=T((0.225 * math.cos(a), 0.225 * math.sin(a), 0.09)))
        q.contorna(0.022)
        c.unisci(q)
    return c


def lastrina(poli, m):
    c = Costruttore()
    for p in poli:
        c.aggiungi(*lastra(p, 0, 0.05), m)
    return c


def frecce():
    piega = [(-0.28, -0.28), (-0.08, -0.28), (-0.08, -0.04), (0.04, -0.04), (0.04, -0.20), (0.34, 0.06), (0.04, 0.32), (0.04, 0.16), (-0.28, 0.16)]
    su = [(-0.10, -0.28), (0.10, -0.28), (0.10, 0.02), (0.27, 0.02), (0, 0.32), (-0.27, 0.02), (-0.10, 0.02)]
    av, ro, ce = mat("bianco"), materiale("rosso_freccia", ROSSO_FRECCIA), mat("celeste")
    yield "stanza", lastrina([piega], mat("menta", 0.4))
    # stanza vuota: entra e torna indietro (gancio a U)
    yield "vuota", lastrina([[(-0.24, -0.30), (-0.08, -0.30), (-0.08, 0.02), (-0.03, 0.10), (0.05, 0.10), (0.10, 0.02), (0.10, -0.04), (-0.01, -0.04), (0.18, -0.30), (0.37, -0.04), (0.26, -0.04), (0.26, 0.06), (0.14, 0.24), (-0.10, 0.24), (-0.24, 0.08)]], av)
    yield "sbagliata", lastrina([piega], ro)   # stanza dove dorme già qualcuno: rossa, col punto esclamativo (a parte, così resta dritto)
    yield "avanti", lastrina([su], av)
    c = lastrina([su], ro)
    for x, y in ((-0.22, 0.34), (0, 0.46), (0.22, 0.34)):
        c.aggiungi(*cilindro(10, 0.062, None, 0.05), mat("ambra"), M=T((x, y, 0.025)))
    yield "lampadario", c
    yield "scale", lastrina([[(-0.34, 0.30), (-0.34, 0.12), (-0.12, 0.12), (-0.12, -0.05), (0.06, -0.05), (0.06, -0.12), (-0.04, -0.12), (0.17, -0.36), (0.38, -0.12), (0.26, -0.12), (0.26, 0.13), (0.06, 0.13), (0.06, 0.30)]], ro)
    yield "passa", lastrina([[(-0.26, -0.05), (0.26, -0.05), (0.26, 0.06), (-0.26, 0.06)]], mat("grigio"))
    # chi sta per girarsi nel sonno: due punte, celesti; rosse se finisce giù per le scale
    punte = [[(-0.26, y), (0, y + 0.22), (0.26, y), (0.26, y + 0.14), (0, y + 0.36), (-0.26, y + 0.14)] for y in (-0.32, -0.08)]
    yield "gira", lastrina(punte, ce)
    yield "gira-scale", lastrina(punte, ro)


def quadro():
    """Il quadro del portiere largo e basso, senza spie: le mette il canvas, da 4 a 7."""
    c = Costruttore()
    cont = [(-0.95, -0.21), (0.95, -0.21), (0.95, 0.13), (0.80, 0.21), (-0.80, 0.21), (-0.95, 0.13)]
    c.aggiungi(*C.prisma(cont, 0.09), mat("noce"))
    c.aggiungi(*C.prisma([(x * 0.97, z * 0.86) for x, z in cont], 0.02), mat("oro", 0.45), M=T((0, -0.045, 0)), contorno=False)
    c.aggiungi(*C.prisma([(x * 0.94, z * 0.70) for x, z in cont], 0.02), materiale("battente", "#5E3535"), M=T((0, -0.053, 0)), contorno=False)
    return c.contorna(0.02)


def orologio():
    """L'orologio da parete senza lancette (le muove il canvas)."""
    vera = C.scatola
    C.scatola = lambda sx, sy, sz: vera(sx, sy, sz) if (sx, sy) in ((0.016, 0.045), (0.016, 0.022)) else ([], [])
    c = C.orologio()
    C.scatola = vera
    return c


def g_segni():
    VISTA[0] = 90.0
    for s in C.SIMBOLI:
        scatta("targa-" + s, C.targa(s, 0.23), 3.0, (0, 0, 0), frontale=True)
    for n, s in C.SIMBOLO_DI.items():
        scatta("distintivo-" + s, distintivo(s, C.PESI[n]), 3.0, (0, 0, 0), frontale=True)
    for n, c in frecce():
        scatta("freccia-" + n, c, 2.6, (0, 0, 0), frontale=True, bordo=1)
    c = lastrina([[(-0.07, -0.10), (0.07, -0.10), (0.10, 0.28), (-0.10, 0.28)]], materiale("rosso_freccia", ROSSO_FRECCIA))
    c.aggiungi(*cilindro(12, 0.075, None, 0.05), materiale("rosso_freccia", ROSSO_FRECCIA), M=T((0, -0.21, 0.025)))
    scatta("esclama", c, 2.6, (0, 0, 0), frontale=True, bordo=1)
    scatta("zeta", C.zeta(), 2.4, (0, 0, 0), frontale=True)
    for n, a in (("spenta", False), ("accesa", True)):
        scatta("spia-" + n, C.spia(a), 3.6, (0, 0, 0), frontale=True)
    VISTA[0] = 0.0
    scatta("quadro", quadro(), 2.4, (0, 0, 0), frontale=True)
    scatta("orologio", orologio(), 2.6, (0, 0, 0.28), frontale=True)


# ---------------------------------------------------------------------------
# ALI: un'immagine sola per ala e per verso, senza giunte
# ---------------------------------------------------------------------------
# più chiare e più tranquille dei modelli: si leggono alla luce del giorno
CHIARE = {
    "corridoio": dict(muro="#7A5160", muro2="#865C6B", zocc="#5B373F", scacchi=("#6B5058", "#775B62"), oltre="#4A313B"),
    "terme": dict(muro="#4F9092", muro2="#5B9D9D", zocc="#2F6E72", scacchi=("#5C9496", "#69A2A2"), oltre="#2F5F65"),
    "transatlantico": dict(muro="#4C5F9E", muro2="#586CAB", zocc="#7A4D45", scacchi=("#8A6352", "#97705D"), oltre="#2E3A68"),
    "castello": dict(muro="#7F7889", muro2="#8C8597", zocc="#5C5566", scacchi=("#6C6573", "#7A7381"), oltre="#46404E"),
}


def scacchi(stile, x0, x1, y0, y1):
    """Pavimento grande quanto serve, stesso disegno dei modelli."""
    c = Costruttore()
    a, b = (materiale("scacco%d_%s" % (i, stile), col, 0.8) for i, col in enumerate(C.ALI[stile]["scacchi"]))
    if stile == "transatlantico":               # doghe del ponte: lungo il corridoio in tutti e due i versi
        lungo = x1 - x0 > y1 - y0
        A0, A1, B0, B1 = (y0, y1, x0, x1) if lungo else (x0, x1, y0, y1)
        for i in range(math.ceil((A1 - A0) / 0.30)):
            for j in range(math.ceil((B1 - B0) / 0.60)):
                p, q = A0 + 0.30 * i, B0 + 0.60 * j
                r = [(p, q), (p + 0.30, q), (p + 0.30, q + 0.60), (p, q + 0.60)]
                r = [(v, u, 0) for u, v in r][::-1] if lungo else [(u, v, 0) for u, v in r]
                c.aggiungi(*C.quad(*r), a if i % 2 else b, contorno=False)
        return c
    s = 0.60
    for j in range(math.ceil((y1 - y0) / s)):
        for i in range(math.ceil((x1 - x0) / s)):
            x, y = x0 + s * i, y0 + s * j
            c.aggiungi(*C.quad((x, y, 0), (x + s, y, 0), (x + s, y + s, 0), (x, y + s, 0)), a if (i + j) % 2 else b, contorno=False)
    return c


def scatole(*voci):
    """Costruttore di parallelepipedi: (x0, x1, y0, y1, z0, z1, materiale)."""
    c = Costruttore()
    for x0, x1, y0, y1, z0, z1, m in voci:
        c.aggiungi(*blocco(x1 - x0, y1 - y0, z1 - z0, 0.012), m, M=T(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))
    return c.contorna(0.013)


def metti(c, M=Matrix.Identity(4)):
    return C.oggetto(c.mesh("a"), M)


def fondo_vuoto(stile):
    """Il fondo dei modelli senza ascensore né orologio, che sono sprite."""
    a, o = C.ascensore, C.orologio
    C.ascensore = lambda *q: Costruttore()
    C.orologio = lambda *q: Costruttore()
    c = C.fondo(stile)
    C.ascensore, C.orologio = a, o
    return c


def ornamento(stile):
    return {"corridoio": C.palma, "terme": C.palma, "transatlantico": C.palma, "castello": C.armatura}[stile]()


def ala_v(stile):
    s = C.ALI[stile]
    m1, m2, oltre = materiale("muro_" + stile, s["muro"], 0.95), materiale("muro2_" + stile, s["muro2"], 0.95), materiale("oltre_" + stile, CHIARE[stile]["oltre"], 1.0)
    zo = materiale("zocc_" + stile, s["zocc"])
    metti(scacchi(stile, -3.0, 3.0, -3.0, 9.0), T((0, 0, -0.004)))
    for f in range(-1, 7):
        for lato in (-1, 1):
            if f >= 1 and lato == (-1 if f % 2 else 1):
                continue                                                  # qui va una porta
            metti(C.pannello(stile), T((lato * MURO_V, FILA * f, 0)) @ Rz(-lato * C.GIRO))
    for lato in (-1, 1):                                                  # il muro pieno dietro lo zigzag
        x0, x1 = sorted((lato * 2.62, lato * 4.6))
        metti(scatole((x0, x1, -4, 9.9, -0.3, 0.02, oltre)))
    metti(fondo_vuoto(stile), T((0, 6.6 * FILA + 0.12, 0)))
    y = 6.6 * FILA + 0.12 + 0.90
    metti(scatole((-4.6, -2.7, y, y + 0.12, 0, 2.17, m1), (2.50, 4.6, y, y + 0.12, 0, 2.17, m1), (-4.6, -2.7, y - 0.04, y, 0, 0.62, zo), (2.50, 4.6, y - 0.04, y, 0, 0.62, zo),
                  (-1.7, -0.2, y + 0.02, y + 0.16, -0.1, 2.15, m1), (-5, 0.44, y + 0.02, y + 0.2, 2.1, 4.5, m2), (2.45, 5, y + 0.02, y + 0.2, 2.1, 4.5, m2)))
    o = ornamento(stile)
    k = 1.0 if stile != "castello" else 0.92
    metti(o, T((2.12, -1.42, 0)) @ Rz(20) @ Sc(k, k, k))
    if stile == "castello":
        metti(ornamento(stile), T((-2.12, -1.42, 0)) @ Rz(-20) @ Sc(-k, k, k))
    elif stile == "transatlantico":
        metti(C.salvagente(), T((-2.15, -1.40, 0.12)) @ Rx(28))
    else:
        metti(ornamento(stile), T((-2.15, -1.45, 0)) @ Rz(65))
    C.lampada_punto("scale", (1.45, y + 0.5, 1.3), 30)


def ala_o(stile):
    s = C.ALI[stile]
    m1, m2, oltre = materiale("muro_" + stile, s["muro"], 0.95), materiale("muro2_" + stile, s["muro2"], 0.95), materiale("oltre_" + stile, CHIARE[stile]["oltre"], 1.0)
    zo, ot, no, nc = materiale("zocc_" + stile, s["zocc"]), mat("ottone", 0.5, 0.1), mat("noce"), mat("noce_chiaro")
    X = 6.6 * FILA
    # il pavimento lascia il buco delle scale, in basso a destra
    xs, ys0, ys1 = X + 0.30, -1.95, 0.55
    pa = scacchi(stile, -2.4, 11.4, -4.6, 2.6)
    pa.f, pa.m, pa.bordo = zip(*[(f, m, b) for f, m, b in zip(pa.f, pa.m, pa.bordo)
                                 if not (max(pa.v[i][0] for i in f) > xs + 0.02 and max(pa.v[i][1] for i in f) > ys0 + 0.02 and min(pa.v[i][1] for i in f) < ys1 - 0.02)])
    metti(pa, T((0, 0, -0.004)))
    a = materiale("scacco0_" + stile, s["scacchi"][0], 0.8)
    c = Costruttore()                                                     # rifinisce il bordo del buco, che le mattonelle non seguono
    for q in ((X - 0.6, xs, ys0 - 0.6, ys1 + 0.6), (xs, 11.4, ys1, ys1 + 0.62), (xs, 11.4, ys0 - 0.62, ys0)):
        c.aggiungi(*C.quad((q[0], q[2], -0.012), (q[1], q[2], -0.012), (q[1], q[3], -0.012), (q[0], q[3], -0.012)), a, contorno=False)
    metti(c)
    ro = mat("rosso")
    st = Costruttore()
    for i in range(6):
        x, z = xs + 0.27 * i, -0.16 * (i + 1)
        st.aggiungi(*scatola(0.27, ys1 - ys0, 0.10), nc if i % 2 == 0 else no, M=T((x + 0.135, (ys0 + ys1) / 2, z - 0.05)), contorno=False)
        st.aggiungi(*scatola(0.03, ys1 - ys0, 0.02), ot, M=T((x + 0.015, (ys0 + ys1) / 2, z + 0.006)), contorno=False)
        st.aggiungi(*scatola(0.272, 1.5, 0.02), ro, M=T((x + 0.135, (ys0 + ys1) / 2, z + 0.004)), contorno=False)
    st.aggiungi(*scatola(3, 0.03, 1.4), no, M=T((xs + 1.5, ys1 + 0.015, -0.71)), contorno=False)
    metti(st)
    ri = Costruttore()
    for y in (ys0, ys1):
        ri.aggiungi(*C.asta((xs, y, 0), (xs, y, 0.62), 0.035), ot)
        ri.aggiungi(*C.ico(1, 0.06), ot, M=T((xs, y, 0.66)))
        ri.aggiungi(*C.tubo([(xs, y, 0.58), (xs + 1.9, y, -0.45)], 0.026, 6), ot)
    metti(ri.contorna(0.013))
    # parete di sopra: alta, liscia oltre la boiserie
    metti(scatole((-2.6, 11.4, MURO_O + 0.12, MURO_O + 0.3, 0, 5.0, m2), (-2.6, 11.4, MURO_O + 0.06, MURO_O + 0.14, 2.42, 2.52, zo)))
    for f in range(-1, 8):
        if f % 2 == 0 or f == -1:
            if f != 7:
                metti(C.pannello(stile, 1.30), T((FILA * f, MURO_O + 0.02, 0)))
        if f % 2 or f == 0:
            metti(C.pannello(stile, 1.30), T((FILA * f, SOTTO_O, 0)))
    metti(scatole((-2.6, 11.4, SOTTO_O - 1.6, SOTTO_O - 0.02, -0.2, 0.02, oltre)))
    k = 0.95
    metti(ornamento(stile), T((-1.28, 1.28, 0)) @ Rz(20) @ Sc(k, k, k))
    if stile == "transatlantico":
        metti(C.salvagente(), T((-1.25, -2.25, 0.10)) @ Rx(28))
    elif stile == "castello":
        metti(C.armatura(), T((-1.25, -2.55, 0)) @ Sc(-0.9, 0.9, 0.9))
    else:
        metti(C.palma(), T((-1.28, -2.45, 0)) @ Rz(65) @ Sc(k, k, k))


def camera_ala(o):
    """La proiezione di scena.js, con SCORTA punti in più per lato."""
    V, sc = VISTE[o], bpy.context.scene
    w, h = V["w"] + 2 * SCORTA, V["h"] + 2 * SCORTA
    sc.render.resolution_x, sc.render.resolution_y = round(w * PX_ALA), round(h * PX_ALA)
    cd = bpy.data.cameras.new("CamAla")
    cam = bpy.data.objects.new("CamAla", cd)
    sc.collection.objects.link(cam)
    lato = max(w, h)
    cd.shift_x, cd.shift_y = (V["w"] / 2 - V["x0"]) / lato, (V["y0"] - V["h"] / 2) / lato
    cd.clip_start, cd.clip_end = 0.1, 300
    dist = V.get("D", 40.0)
    if "D" in V:
        cd.sensor_fit, cd.sensor_width, cd.sensor_height = "AUTO", 36, 36
        cd.lens = 36 * V["K"] * V["D"] / lato
    else:
        cd.type, cd.ortho_scale = "ORTHO", lato / V["K"]
    a = rad(55)
    cam.location = Vector((0, -math.cos(a), math.sin(a))) * dist
    cam.rotation_euler = (rad(35), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()


def g_ali():
    for stile in C.ALI:
        C.ALI[stile].update({k: v for k, v in CHIARE[stile].items() if k != "oltre"})
    for stile in C.ALI:
        for o in VISTE:
            nome = "ala-%s-%s" % (stile, o)
            if FILTRO not in nome:
                continue
            nuova_scena()
            sc = C.svuota_scena()
            sc.render.film_transparent = False
            C.mondo(sc, "#E6D5E0", 0.62)
            C.luce("sera", 1.9, "#FFE6C4", direzione=(0.38, 0.72, -1.0), ang=6)
            C.luce("fresca", 0.45, "#BCC6F2", direzione=(-0.7, 0.5, -0.6), ang=30)
            (ala_v if o == "v" else ala_o)(stile)
            camera_ala(o)
            scrivi(nome)
            META[nome] = {"u": PX_ALA, "ancora": [SCORTA * PX_ALA] * 2, "ala": 1}
            print("  " + nome, flush=True)


GRUPPI = {"ospiti": g_ospiti, "ambrogio": g_ambrogio, "porte": g_porte, "oggetti": g_oggetti, "segni": g_segni, "ali": g_ali}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        META.clear()
        VISTA[0], SPESSO[0] = 55.0, 1.0
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (g, "-" + FILTRO if FILTRO else "")), "w"))


if __name__ == "__main__":
    principale()
