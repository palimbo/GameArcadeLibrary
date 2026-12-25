# -*- coding: utf-8 -*-
"""
Chiudi Quella Valigia! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py bagagli roba        # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py bagagli:trolley     # solo gli sprite del gruppo il cui nome contiene «trolley»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in .prove/strabordi-sprite/grezzi/
(o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni sprite e un meta-<gruppo>.json: gruppi
diversi si possono lanciare insieme. Poi atlante.py li impacchetta e inserisci.py li mette nella pagina.

QUATTRO PUNTI DI VISTA
- 60 GRADI (quello di scena.png) per i bagagli: la proiezione è la stessa di Bagagli.proietta nel motore, quindi
  la cerniera disegnata dal gioco cade sul bordo dello sprite.
- 26 GRADI per persone, mobili, partenze (in scena.png sono inclinati di 34 verso la camera a 60); 38 per la nonna
  seduta sul baule; 18 per la parete e la finestra.
- A PIOMBO, con la luce senza verso, tutto quello che il gioco ruota: roba, cane, cursore, anello, nodo.

IL BAGAGLIO È IN DUE STRATI con la stessa inquadratura: «fondo» (metà di sotto, aperta, stracolma) e «coperchio»
(metà di sopra col suo bordo crema). Chiuso = i due strati; aperto = il solo fondo; a metà = il coperchio
ritagliato lungo la curva, più indietro dove la cerniera è ancora aperta.
Punti: unità del modello dall'ancora, x a destra, y IN GIÙ (come il canvas).
"""
import json
import math
import os
import random
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, T, Rx, Rz, Sc, mat, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "strabordi-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FITTO = 2.6                        # px dell'immagine per punto del canvas, per bagagli, roba e cursore
# punti del canvas per unità: il più grande fra verticale e orizzontale (Bagagli.POSTO nel motore)
K_BAG = {"beauty": 205, "trolley": 150.4, "baule": 150, "zaino": 142, "contrabbasso": 112, "borsone": 160}
K_ROBA, K_GENTE = 105, 105
META = {}
FILTRO = ""
# da che parte va la luce: da destra in alto dello schermo, come in scena.png
SOLE_LETTO, SOLE_PIEDI = (-0.62, -0.18, -1.0), (-0.62, 0.70, -0.95)


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100


def luci(sole=None, forza=1.0):
    """sole = direzione; None = quattro soli a croce, senza un lato in ombra."""
    if sole:
        C.mondo(bpy.context.scene, "#D5ECE8", 0.62 * forza)
        C.luce("sole", 2.45 * forza, "#FFF0D2", direzione=sole, ang=3)
        C.luce("riempimento", 0.55 * forza, "#D5F1EC", direzione=(0.5, 0.6, -0.7), ang=25)
        return
    C.mondo(bpy.context.scene, "#EFEFE6", 0.62 * forza)
    for i, (x, y) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
        C.luce("sole%d" % i, 0.62 * forza, "#FFF3DF", direzione=(x, y, -1.1), ang=6)


def camera(c, alzata, ancora, u, margine=0.05, finestra=None):
    """Camera ortografica con quell'alzata sull'orizzonte (90 = a piombo). Restituisce l'ancora in px."""
    sc = bpy.context.scene
    e = math.radians(alzata)
    su, dietro = Vector((0, math.sin(e), math.cos(e))), Vector((0, -math.cos(e), math.sin(e)))
    if finestra:
        u0, u1, v0, v1 = finestra
    else:
        xs, vs = [p[0] for p in c.v], [Vector(p).dot(su) for p in c.v]
        u0, u1, v0, v1 = min(xs) - margine, max(xs) + margine, min(vs) - margine, max(vs) + margine
    rx, ry = max(8, math.ceil((u1 - u0) * u - 1e-3)), max(8, math.ceil((v1 - v0) * u - 1e-3))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / u
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((u0 + rx / u / 2, 0, 0)) + su * (v1 - ry / u / 2) + dietro * 50
    cam.rotation_euler = (math.radians(90 - alzata), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    a = Vector(ancora)
    return [round((a.x - u0) * u, 2), round((v1 - a.dot(su)) * u, 2)], (rx, ry), su


def scatta(nome, c, ancora=(0, 0, 0), punti=None, u=273, alzata=90, sole=None, finestra=None, forza=1.0, extra=None):
    if FILTRO not in nome:
        return
    sc = C.svuota_scena()
    luci(sole, forza)
    C.oggetto(c.mesh(nome))
    anc, (rx, ry), su = camera(c, alzata, ancora, u, finestra=finestra)
    voce = {"u": u, "ancora": anc}
    if punti:
        a = Vector(ancora)
        voce["punti"] = {n: [round(p[0] - a.x, 3), round((a - Vector(p)).dot(su), 3)] for n, p in punti.items()}
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# BAGAGLI: fondo stracolmo e coperchio, stessa camera a 60 gradi
# ---------------------------------------------------------------------------
def orlo_di_panni(c, nome):
    """Panni arrotolati pigiati lungo la parete: sono quelli che si vedono dalla fessura."""
    B = C.BAGAGLI[nome]
    h, L = B["h"], B["larg"]
    colori = [k for k in ("giallo", "crema", "rosa", "acqua", "corallo", "blu_chiaro", "bosco", "turchese") if k != B["colore"]]
    p = [Vector(q) for q in C.contorno_bagaglio(nome, L + 0.075)]
    fitti = [a.lerp(b, i / 10) for a, b in zip(p, p[1:] + p[:1]) for i in range(10)]
    cum = [0.0]
    for a, b in zip(fitti, fitti[1:] + fitti[:1]):
        cum.append(cum[-1] + (b - a).length)
    rnd, tot, s, i, k = random.Random(len(nome) + 3), cum[-1], 0.0, 0, 0
    passo = 0.19 if nome != "beauty" else 0.14
    n = round(tot / passo)
    for k in range(n):
        s = (k + rnd.uniform(-0.12, 0.12)) * tot / n % tot
        i = max(j for j in range(len(fitti)) if cum[j] <= s)
        a, b = fitti[i], fitti[(i + 1) % len(fitti)]
        q, g = a.lerp(b, (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i])), math.degrees(math.atan2(b.y - a.y, b.x - a.x))
        c.aggiungi(*C.blocco(passo * rnd.uniform(0.95, 1.25), rnd.uniform(0.17, 0.21), 0.12, 0.04), mat(colori[k % len(colori)]),
                   M=T((q.x, q.y, h - 0.085 + 0.02 * (k % 3))) @ Rz(g + rnd.uniform(-14, 14)))


def g_bagagli():
    for nome, B in C.BAGAGLI.items():
        f = C._fondo(nome)
        C._accessori_fondo(f, nome, B["h"])
        C._bucato(f, nome, len(nome))
        orlo_di_panni(f, nome)
        f.contorna(C.SPESS)
        u = round(K_BAG[nome] * FITTO)
        scatta("bag-%s-fondo" % nome, f, alzata=60, sole=SOLE_LETTO, u=u)
        scatta("bag-%s-coperchio" % nome, C._coperchio(nome).contorna(C.SPESS), alzata=60, sole=SOLE_LETTO, u=u)


# ---------------------------------------------------------------------------
# ROBA, CANE, CURSORE, LACCIO: a piombo, luce senza verso. La parte che esce guarda in su
# ---------------------------------------------------------------------------
# quota del modello che sta sulla cerniera quando la roba è tutta fuori: sotto resta nel bagaglio
USCITA_Y = {"calzino": -0.17, "ciabatta": -0.15, "manica": -0.11, "costume": -0.13, "anatra": -0.15, "salame": -0.07, "mutande": -0.17,
            "phon": -0.13, "orsetto": -0.12, "cappello": -0.10, "spazzolone": -0.09, "racchetta": -0.07}


def g_roba():
    u = round(K_ROBA * FITTO)
    for n, f in C.ROBA.items():
        c = f()
        y0, y1 = min(p[1] for p in c.v), max(p[1] for p in c.v)
        scatta("roba-" + n, c, ancora=(0, USCITA_Y[n], 0), u=u, extra={"fuori": round(y1 - USCITA_Y[n], 3), "dentro": round(USCITA_Y[n] - y0, 3)})
    for p, y in (("annusa", -0.12), ("abbaia", -0.10)):
        c = C.cane(p)
        scatta("cane-" + p, c, ancora=(0, y, 0), u=u, extra={"fuori": round(max(q[1] for q in c.v) - y, 3), "dentro": round(y - min(q[1] for q in c.v), 3)})
    c = C.cane("lingua")                                      # la testa che ti guarda resta dritta: il collo finisce al collare
    c.v = [(x, max(y, -0.29), z) for x, y, z in c.v]
    scatta("cane-lingua", c, u=u)
    scatta("cane-salta", C.cane("salta"), alzata=30, ancora=(0.1, 0, 0.4), sole=SOLE_PIEDI, u=250)


def anello():
    c = Costruttore()
    o, m = mat("ottone", 0.3, 0.35), materiale("laccio", "#D8432F")
    an = [(x, y, 0.105) for x, y in C.cerchio(0.080, 16, 0, -0.085)]
    c.aggiungi(*C.tubo(an + an[:1], 0.021, 6), o)
    c.aggiungi(*C.tubo([(-0.030, -0.225, 0.105), (-0.028, -0.150, 0.150), (0.028, -0.150, 0.150), (0.030, -0.225, 0.105)], 0.024, 6), m)
    c.aggiungi(*C.tubo([(-0.050, -0.222, 0.100), (0.050, -0.222, 0.100)], 0.036, 7), materiale("laccio_scuro", "#B23324"))
    return c.contorna(0.010)


def nodo():
    """Nodo e frange in fondo al laccio, da tirare: ancora dove entra il laccio, pende in giù."""
    c = Costruttore()
    m, s = materiale("laccio", "#D8432F"), materiale("laccio_scuro", "#B23324")
    c.aggiungi(*C.ico(2, 0.080), m, M=T((0, -0.055, 0.065)) @ Sc(1.12, 0.92, 0.8))
    c.aggiungi(*C.tubo([(-0.075, -0.030, 0.10), (0.0, -0.055, 0.135), (0.075, -0.085, 0.10)], 0.030, 6), s)
    for i, x in enumerate((-0.062, 0.0, 0.062)):
        c.aggiungi(*C.tubo([(x * 0.4, -0.10, 0.055), (x, -0.20, 0.05), (x * 1.35, -0.29, 0.05)], [0.024, 0.034, 0.027], 6), m if i % 2 else s)
    return c.contorna(0.010)


def g_cursore():
    scatta("cursore", C.cursore(), u=430)
    scatta("anello", anello(), u=430, punti={"laccio": (0, -0.235, 0)})
    scatta("nodo", nodo(), u=400)


# ---------------------------------------------------------------------------
# GENTE: famiglia e tassista
# ---------------------------------------------------------------------------
def g_gente():
    u = round(K_GENTE * 2.5)
    for n, pp in C.POSE_PERSONE.items():
        for p in pp:
            nome = "%s-%s" % (n, p.replace("_", "-"))
            if FILTRO in nome:
                scatta(nome, C.persona(n, p), alzata=38 if p == "seduta" else 26, sole=SOLE_PIEDI, u=u if n != "tassista" else 215)


# ---------------------------------------------------------------------------
# STANZA: parete e trapunta a mattonelle, finestra col buco, mobili
# ---------------------------------------------------------------------------
PARETE_H = 1.6


def parete(w):
    c = Costruttore()
    c.aggiungi(*C.scatola(w, 0.06, PARETE_H), mat("crema", 0.9), M=T((0, 0.03, PARETE_H / 2)), contorno=False)
    for i in range(-round(w / 0.48), round(w / 0.48) + 1):
        c.aggiungi(*C.scatola(0.11, 0.02, PARETE_H), mat("menta", 0.9), M=T((0.24 * i + 0.12, 0.006, PARETE_H / 2)), contorno=False)
    c.aggiungi(*C.blocco(w, 0.05, 0.12, 0.015), mat("bianco"), M=T((0, -0.02, 0.06)), contorno=False)
    return c


def finestra():
    """Cornice, davanzale, tende e bastone, col buco trasparente: cielo e taxi li mette il gioco dietro."""
    c = Costruttore()
    x1, z1, bi = 0.47, 0.68, mat("bianco")
    x0 = -x1
    for a, b, p, v in ((x0 - 0.05, x1 + 0.05, z1, z1 + 0.06), (x0 - 0.05, x0, 0, z1), (x1, x1 + 0.05, 0, z1)):
        c.aggiungi(*C.blocco(b - a, 0.10, v - p, 0.012), bi, M=T(((a + b) / 2, -0.01, (p + v) / 2)))
    c.aggiungi(*C.blocco(x1 - x0 + 0.18, 0.20, 0.05, 0.015), bi, M=T((0, -0.06, -0.02)))
    for s, x in ((1, x0 - 0.02), (-1, x1 + 0.02)):
        t = [(x, z1 + 0.02), (x + s * 0.20, z1 + 0.02), (x + s * 0.11, z1 - 0.25), (x + s * 0.02, z1 - 0.40), (x + s * 0.06, 0.04), (x - s * 0.06, 0.04), (x - s * 0.05, z1 - 0.40)]
        c.aggiungi(*C.lastra(t if C.area(t) > 0 else t[::-1], 0, 0.04), mat("rosa"), M=T((0, -0.06, 0)) @ Rx(90))
        c.aggiungi(*C.blocco(0.12, 0.06, 0.045, 0.01), mat("corallo"), M=T((x, -0.09, z1 - 0.40)))
    c.aggiungi(*C.asta((x0 - 0.13, -0.08, z1 + 0.055), (x1 + 0.13, -0.08, z1 + 0.055), 0.02, 6), mat("ottone", 0.35, 0.3))
    return c.contorna(C.SPESS)


def g_stanza():
    # mattonelle: misure in px intere, così non si vede la giunta
    u = 236 / 0.92
    w, h = 0.92, 511 / u                                      # 5 rombi in altezza visti a 60 gradi: 1,992 unità
    scatta("trapunta", C.coperta(6 * 0.92, 14 * 0.46, risvolto=False), alzata=60, sole=SOLE_LETTO, u=u, finestra=(0, w, 0, h), extra={"pieno": "xy", "misura": [w, round(h, 5)]})
    u = 160
    a = math.radians(18)
    h = math.floor(PARETE_H * math.cos(a) * u) / u
    scatta("parete", parete(4.8), alzata=18, sole=SOLE_PIEDI, u=u, finestra=(0, 0.48 * 2, 0, h), extra={"pieno": "x", "misura": [0.96, round(h, 5)]})
    scatta("finestra", finestra(), alzata=18, sole=SOLE_PIEDI, u=290, punti={"a": (-0.47, -0.01, 0.68), "b": (0.47, -0.01, 0)})
    scatta("taxi", C.taxi(), alzata=18, sole=SOLE_PIEDI, u=190)
    scatta("como", C.como(), alzata=26, sole=SOLE_PIEDI, u=220)
    scatta("lampadario", C.lampadario(), alzata=26, sole=SOLE_PIEDI, u=260)
    scatta("lampadario-mutande", C.lampadario(True), alzata=26, sole=SOLE_PIEDI, u=260)
    for n, f in C.PARTENZE.items():
        scatta("partenza-" + n, f(), alzata=26, sole=SOLE_PIEDI, u=215)


def g_effetti():
    for i in range(4):
        scatta("nuvola-%d" % i, C.nuvola(i + 1), u=(250, 250, 230, 210)[i], forza=0.95)
    for n in C.ADESIVI:
        scatta("adesivo-" + n, C.adesivo(n), u=250)


GRUPPI = {"bagagli": g_bagagli, "roba": g_roba, "cursore": g_cursore, "gente": g_gente, "stanza": g_stanza, "effetti": g_effetti}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        META.clear()
        mp = os.path.join(USCITA, "meta-%s.json" % g)
        if FILTRO and os.path.exists(mp):
            META.update(json.load(open(mp)))
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(mp, "w"))


if __name__ == "__main__":
    principale()
