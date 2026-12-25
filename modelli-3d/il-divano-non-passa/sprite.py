# -*- coding: utf-8 -*-
"""
Il Divano non Passa - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py mobili gente        # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py mobili:divano       # solo gli sprite del gruppo il cui nome contiene «divano»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in .prove/divano-sprite/grezzi/
(o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni fotogramma e un meta-<gruppo>.json: gruppi
diversi si possono lanciare insieme. Poi atlante.py li impacchetta e inserisci.py li mette nella pagina.

DUE PUNTI DI VISTA
- A PIOMBO tutto quello che il gioco ruota (mobili, traslocatori, vicini, gatto, porte, mano): solo così la
  sagoma disegnata è la pianta del modello a ogni angolo, cioè quella della collisione. A 80 gradi un mobile
  alto 2 metri sporgerebbe di 35 cm, e da un lato diverso a ogni rotazione.
- A 80 GRADI quello che resta sempre dritto sullo schermo: i soprammobili.
I mobili si renderizzano quattro volte, col sole da +X, -X, +Y, -Y: atlante.py ne fa la media (che non ha un
verso) e due veli di luce, e il gioco li dosa secondo l'angolo. La luce così resta ferma mentre il mobile gira.
Punti: metri dall'ancora, x a destra, y IN GIÙ (come il canvas, a mobile non ruotato).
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
from costruisci import Costruttore, T, Rx, Ry, Rz, mat, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "divano-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
U_MOBILI = 208                     # px dell'immagine per metro: 3,25 per punto del canvas (64 punti al metro)
U_GENTE = 184
U_OGG = 184
U_PAV = 160
META = {}
FILTRO = ""
SOLO_META = bool(os.environ.get("SOLO_META"))     # aggiorna solo i dati (sagome, ...), senza rifare i render
MONDO, SOLE = 0.62, 2.35
# sole da sinistra in alto dello schermo, come l'ombra (C.VERSO_OMBRA)
VERSI = {"xp": (-1, 0), "xm": (1, 0), "yp": (0, -1), "ym": (0, 1)}


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    return sc


def luci(verso=None, forza=1.0):
    """verso = da che parte va la luce (x, y); None = quattro soli a croce, senza un lato in ombra."""
    C.mondo(bpy.context.scene, "#EFECDD", MONDO * forza)
    for i, (x, y) in enumerate([verso] if verso else VERSI.values()):
        C.luce("sole%d" % i, SOLE * forza * (1 if verso else 0.25), "#FFF3DF", direzione=(x, y, -1.15), ang=6)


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


def scatta(nome, c, ancora=(0, 0, 0), punti=None, u=U_OGG, alzata=90, extra=None, verso=None, finestra=None, forza=1.0, file=None, pieno=False, terra=False):
    if FILTRO not in nome:
        return
    if SOLO_META and nome in META:
        META[nome].update(extra or {})
        return
    sc = C.svuota_scena()
    sc.render.film_transparent = not pieno
    luci(verso, forza)
    if pieno:                                                 # pavimenti: colore del materiale, senza ombre
        for l in list(bpy.data.objects):
            bpy.data.objects.remove(l)
        C.mondo(sc, "#FFFFFF", 1.0)
    C.oggetto(c.mesh(nome))
    anc, (rx, ry), su = camera(c, alzata, ancora, u, finestra=finestra)
    voce = {"u": u, "ancora": anc}
    if punti:
        a = Vector(ancora)
        voce["punti"] = {n: [round(p[0] - a.x, 3), round((a - Vector(p)).dot(su), 3)] for n, p in punti.items()}
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, (file or nome) + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (file or nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# MOBILI: a piombo, quattro soli
# ---------------------------------------------------------------------------
def quattro(nome, c, **k):
    m, _, posa = nome.rpartition("-")
    if m in C.MOBILI and posa in C.POSE_MOBILI[m]:           # atlante.py ripassa il contorno proprio sulla collisione
        if (m, posa) == ("divano-elle", "coricato"):
            k["sagoma"] = C.ELLE[::-1]
        else:
            k["sagoma"] = [(round(x, 4), round(y, 4)) for x, y in C.sagoma(m, posa)[0]]
    for v, verso in VERSI.items():
        scatta(nome, c, u=U_MOBILI, verso=verso, file="%s@%s" % (nome, v), extra={"luci": True, **k})


def senza_anta():
    """L'armadio coricato con la cassa aperta: l'anta è uno sprite a parte."""
    vera, C.anta = C.anta, lambda g=0: Costruttore()
    try:
        c = C.armadio("coricato", 0)
    finally:
        C.anta = vera
    return c


# Dove la collisione è più piena del modello (fra i piedini, attorno allo stelo) sotto al mobile c'è una base che la
# riempie: il fondo del divano, la coperta da trasloco del pianoforte, la plastica a bolle della lampada. Così quel che
# tocca il muro si vede sempre.
BASI = {"divano-in_piedi": ("divano_scuro", 0.5), "divano-elle-in_piedi": ("divano_scuro", 0.5), "divano-coricato": ("divano_scuro", 0.12),
        "pianoforte-in_piedi": ("celeste_scuro", 0.12), "armadio-in_piedi": ("noce_scuro", 0.12),
        "lampada-coricato": ("#BCD0D4", 0.03), "lampada-in_piedi": ("#BCD0D4", 0.02)}


def con_base(nome, posa):
    c = C.MOBILI[nome](posa)
    if nome + "-" + posa in BASI:
        col, h = BASI[nome + "-" + posa]
        b = Costruttore()
        for p in C.sagoma(nome, posa):
            q = C._sposta(p, [-0.01] * len(p))
            b.aggiungi(*C.lastra(q, 0.002, h), mat(col) if col in C.COL else materiale("bolle", col, rough=0.5))
            if nome == "lampada" and posa == "coricato":     # bordo saldato, bolle e due giri di nastro
                z = C._sposta(p, [-0.045] * len(p))
                for i in range(len(q)):
                    j = (i + 1) % len(q)
                    b.aggiungi([(*q[i], h + 0.002), (*q[j], h + 0.002), (*z[j], h + 0.002), (*z[i], h + 0.002)], [[0, 1, 2, 3]], materiale("bolle_b", "#93B0B8", rough=0.6), contorno=False)
                for i in range(23):
                    for j in range(7):
                        x, y = -0.95 + 0.085 * (i + 0.5 * (j % 2)), -0.27 + 0.09 * j
                        if C.dentro((x, y), C._sposta(p, [-0.07] * len(p))):
                            b.aggiungi(*C.piatto(C.cerchio(0.026, 8, x, y), h + 0.003), materiale("bolla", "#DDE9EA", rough=0.3), contorno=False)
                for x, y in ((-0.62, 0.17), (0.05, 0.205)):
                    b.aggiungi(*C.scatola(0.07, 2 * y, 0.004), materiale("nastro", "#EAC98A", rough=0.6), M=T((x, 0, h + 0.004)), contorno=False)
        b.contorna(C.SPESS)
        if nome == "armadio":                                # da sopra sarebbe un quadrato marrone: cornice, pannello e l'etichetta «fragile»
            z = max(p[2] for p, _ in C._vertici_non_contorno(c))
            et = Costruttore()
            for k, (sx, sy, m) in enumerate(((0.56, 0.50, "noce_scuro"), (0.50, 0.44, "noce_chiaro"), (0.27, 0.32, "bianco"))):
                et.aggiungi(*C.piatto([(-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)], z + 0.003 + 0.002 * k), mat(m), contorno=False)
            ro, q = mat("mattone"), z + 0.009
            et.aggiungi(*C.piatto([(-0.07, 0.12), (-0.055, 0.03), (0, -0.01), (0.055, 0.03), (0.07, 0.12)], q), ro, contorno=False)
            et.aggiungi(*C.scatola(0.022, 0.10, 0.002), ro, M=T((0, -0.05, q)), contorno=False)
            et.aggiungi(*C.scatola(0.11, 0.025, 0.002), ro, M=T((0, -0.11, q)), contorno=False)
            b.unisci(et)
        b.unisci(c, T((0, 0, h if nome == "lampada" else 0)))
        c = b
    return c


def g_mobili():
    for n in ("divano", "divano-elle", "pianoforte", "lampada"):
        quattro(n + "-coricato", con_base(n, "coricato"))
        quattro(n + "-in_piedi", con_base(n, "in_piedi"))
    quattro("materasso-coricato", C.materasso("coricato"))
    quattro("materasso-piegato", C.materasso("piegato_60"))   # coricato e premuto contro il muro
    quattro("materasso-in_piedi", C.materasso("in_piedi"))    # la piega la fa il gioco, a fettine
    quattro("armadio-coricato", senza_anta())
    quattro("armadio-in_piedi", con_base("armadio", "in_piedi"))
    quattro("anta-davanti", C.anta(0))                        # chiusa: specchio in su, ancora sul cardine
    quattro("anta-dietro", C.anta(180))                       # ribaltata: legno in su


# ---------------------------------------------------------------------------
# GENTE E GATTO: a piombo, luce senza verso
# ---------------------------------------------------------------------------
SU_LA_FACCIA = 16                  # gradi in più alla testa: a piombo la faccia si leggerebbe meno che a 80 gradi


def in_posa(nome, posa):
    p = C.POSE[posa]
    vecchia = p.get("testa", 20)
    p["testa"] = vecchia + (SU_LA_FACCIA if posa != "seduto" else 0)
    try:
        return C.personaggio(nome, posa)
    finally:
        p["testa"] = vecchia


def mani(nome, posa):
    """Centro fra le due mani: è l'ancora di chi tira e di chi spinge."""
    c = in_posa(nome, posa)
    m = C.TIPI[nome]["mano"]
    alto = [c.v[i] for fa, k in zip(c.f, c.m) if c.mats[k].name == m for i in fa]
    if nome == "lungone":                                     # la mano è del colore della pelle: si prende il davanti
        y = max(p[1] for p in alto)
        alto = [p for p in alto if p[1] > y - 0.2]
    return c, (0, (min(p[1] for p in alto) + max(p[1] for p in alto)) / 2, 0)


def g_gente():
    for n in ("gino", "lungone"):
        for p in ("tira", "spinge"):
            c, a = mani(n, p)
            scatta("%s-%s" % (n, p), c, ancora=a, u=U_GENTE)
        for i in range(4):
            scatta("%s-cammina-%d" % (n, i), in_posa(n, "cammina_%d" % (i + 1)), u=U_GENTE)
        for p in ("incastrato", "asciuga", "esulta"):
            scatta("%s-%s" % (n, p), in_posa(n, p), u=U_GENTE)


def g_vicini():
    for n in ("pina", "professore", "bambino"):
        for p in C.POSE_VICINI:
            c = in_posa(n, p)
            pt = None
            if p == "indica":
                m = C.TIPI[n]["mano"]
                q = max((c.v[i] for fa, k in zip(c.f, c.m) if c.mats[k].name == m for i in fa if c.v[i][0] > 0), key=lambda q: q[1])
                pt = {"dito": (q[0], q[1], 0)}
            scatta("%s-%s" % (n, p), c, punti=pt, u=U_GENTE)


def g_gatto():
    scatta("gatto-dorme", C.gatto("dorme"), u=200)
    scatta("gatto-stira", C.gatto("si_stira"), u=200)
    for i in range(6):
        scatta("gatto-cammina-%d" % i, C.gatto("cammina_%d" % (i + 1)), u=200)


# ---------------------------------------------------------------------------
# OGGETTI
# ---------------------------------------------------------------------------
def g_soprammobili():
    """Sempre dritti sullo schermo: a 80 gradi, col sole dalla parte giusta."""
    giro = {"triciclo": 35, "airone": -40}
    for n, f in C.SOPRAMMOBILI.items():
        if n == "quadretto":
            continue
        for r in (False, True):
            c = f(r).trasforma(Rz(giro.get(n, 0)))
            scatta(n + ("-rotto" if r else ""), c, alzata=80, verso=(0.83, -0.55), forza=0.92)
    for r in (False, True):
        scatta("quadretto" + ("-storto" if r else ""), C.quadretto(r), verso=(0.83, -0.55), forza=0.9)


def freccia(col):
    c = Costruttore()
    c.aggiungi(*C.lastra([(0, -0.15), (0.17, 0), (0, 0.15)], 0.004, 0.03), materiale("tacca_" + col, C.COLORI_TACCA[col], rough=0.6))
    return c.contorna(0.02)


def montanti():
    c = Costruttore()
    C.stipiti(c, T((0, 0, 0)))
    return c.contorna(0.014)


def oblo():
    c = Costruttore()
    c.aggiungi(*C.cilindro(14, 0.24, None, 0.08), mat("ottone", 0.35, 0.3), M=T((0, 0, 0.04)))
    c.aggiungi(*C.cilindro(14, 0.17, None, 0.02), mat("celeste", 0.2), M=T((0, 0, 0.085)), contorno=False)
    c.aggiungi(*C.piatto([(-0.10, -0.06), (-0.02, -0.13), (0.10, 0.06), (0.02, 0.13)], 0.097), mat("bianco"), contorno=False)
    return c.contorna(0.014)


def bucato():
    """Panni stesi visti dall'alto sul filo del ballatoio, lungo x."""
    c = Costruttore()
    c.aggiungi(*C.asta((-0.85, 0, 1), (0.85, 0, 1), 0.012), mat("grigio"))
    for x, l, col, a in ((-0.58, 0.36, "intonaco", 4), (-0.16, 0.30, "celeste", -5), (0.20, 0.26, "senape", 3), (0.58, 0.34, "intonaco", -3)):
        c.aggiungi(*C.blocco(l, 0.17, 0.4, 0.03), mat(col), M=T((x, 0, 0.8)) @ Rz(a))
    return c.contorna(0.014)


def lanterna():
    """La lampada del faro in cima alla colonna."""
    c = Costruttore()
    c.aggiungi(*C.tornio([(0.0, 0.52), (0.06, 0.50), (0.06, 0.42)], 14), mat("ottone", 0.35, 0.3))
    c.aggiungi(*C.tornio([(0.0, 0.40), (0.15, 0.34), (0.22, 0.16), (0.24, 0)], 14), mat("senape", 0.3))
    return c.contorna(0.016)


def g_oggetti():
    scatta("mano", C.mano_aperta(), ancora=(0, 0.04, 0), u=250)   # il gioco la disegna ingrandita di 1,35
    scatta("anello", C.anello_presa(), u=200)
    for col in C.COLORI_TACCA:
        scatta("tacca-" + col, freccia(col), u=200)
    for col in C.COLORI_ZERBINI:
        scatta("zerbino-" + col, C.zerbino(col), u=150)
    for i in range(2):
        scatta("graffio-%d" % i, C.graffio(i), u=200)
    for i in range(3):
        scatta("polvere-%d" % i, C.polvere(i + 1), verso=(0.83, -0.55), u=150)
    scatta("porta", C.porta(), u=150)                         # ancora sul cardine, chiusa verso destra
    scatta("stipiti", montanti(), u=150)                      # stessa ancora
    scatta("fornelli", C.fornelli(), u=150)
    scatta("tavolo", C.tavolo(), u=150)
    scatta("oblo", oblo(), u=150)
    scatta("bucato", bucato(), u=150)
    scatta("lanterna", lanterna(), u=150)


# ---------------------------------------------------------------------------
# PAVIMENTI: mattonelle che si ripetono senza giunte (il gioco ne fa dei motivi)
# ---------------------------------------------------------------------------
def pavimento(tipo):
    """Costruttore e misura (w, h) della mattonella: quel che esce da un bordo rientra da quello opposto."""
    c = Costruttore()
    rnd = random.Random(7)
    base = {"graniglia": "graniglia", "esagoni": "#D9B98C", "pietre": "#8B8A82", "assi": "#CFE0E4", "piastrelle": "graniglia", "parquet": "#84694A"}[tipo]
    c.aggiungi(*C.quad((-3, -3, 0), (6, -3, 0), (6, 6, 0), (-3, 6, 0)), materiale("pav_" + tipo, base), contorno=False)
    r = 0.20
    w, h = {"graniglia": (2, 2), "esagoni": (6 * math.sqrt(3) * r, 6 * 1.5 * r), "pietre": (3, 2), "assi": (3, 2), "piastrelle": (1, 1), "parquet": (2.2, 1.6)}[tipo]
    quota = [0.001]

    def pezzo(p, m):
        quota[0] += 1e-5
        for dx in (-w, 0, w):
            for dy in (-h, 0, h):
                q = [(x + dx, y + dy) for x, y in p]
                if max(x for x, _ in q) > -0.05 and min(x for x, _ in q) < w + 0.05 and max(y for _, y in q) > -0.05 and min(y for _, y in q) < h + 0.05:
                    c.aggiungi(*C.piatto(q, quota[0]), m, contorno=False)

    def rett(x0, y0, x1, y1, m):
        pezzo([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], m)

    if tipo == "graniglia":
        ms = [materiale("scaglia_" + k, col) for k, col in (("a", "#D9A98F"), ("b", "#B7C09A"), ("c", "#D8CBB0"), ("d", "#CDBFA3"))]
        for i in range(68):
            x, y, s, a = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(0.018, 0.042), rnd.uniform(0, 360)
            pezzo([(x + s * k * math.cos(math.radians(a + b)), y + s * k * math.sin(math.radians(a + b)))
                   for b, k in ((0, 1.2), (80, rnd.uniform(0.6, 1)), (170, 1), (265, rnd.uniform(0.6, 1)))], ms[i % 4])
        fu = materiale("fuga_graniglia", "#DDD2BA")
        for i in range(2):
            rett(i - 0.009, 0, i + 0.009, h, fu)
            rett(0, i - 0.009, w, i + 0.009, fu)
    elif tipo == "esagoni":
        # tranquilli: terracotta smorzata e uno crema ogni tanto, perché il rosso resti ai mobili
        ms = [materiale("esa_a", "#CDA07C"), materiale("esa_b", "#D6AC88"), materiale("esa_c", "graniglia")]
        for j in range(6):
            for i in range(6):
                cx, cy = (i + 0.5 * (j % 2)) * math.sqrt(3) * r, j * 1.5 * r
                k = 2 if j % 2 == 0 and (i + j // 2) % 3 == 0 else (i * 7 + j * 3) % 2
                pezzo([(cx + (r - 0.012) * math.cos(math.radians(30 + 60 * q)), cy + (r - 0.012) * math.sin(math.radians(30 + 60 * q))) for q in range(6)], ms[k])
    else:
        a, l = {"pietre": (0.5, 0.75), "assi": (0.25, 1.5), "piastrelle": (0.5, 0.5), "parquet": (0.2, 1.1)}[tipo]
        ms = {"pietre": ["#C2C0B6", "#B9B7AD", "#CAC8BE"], "assi": ["#F0EEE4", "#E6E8E2", "#F6F3EA"], "piastrelle": ["graniglia", "#BBD0D4"], "parquet": ["#A58460", "#9C7B58", "#AC8C68"]}[tipo]
        ms = [materiale("%s_%d" % (tipo, k), q) for k, q in enumerate(ms)]
        g = 0.012
        for j in range(round(h / a)):
            o = {"pietre": l * 0.5 * (j % 2), "assi": l * ((j * 0.37) % 1), "parquet": l * ((j * 0.37) % 1)}.get(tipo, 0)
            for i in range(round(w / l)):
                rett(o + i * l + g, j * a + g, o + (i + 1) * l - g, (j + 1) * a - g, ms[(i + j) % 2] if tipo == "piastrelle" else rnd.choice(ms))
    return c, (w, h)


def g_pavimenti():
    for t in ("graniglia", "esagoni", "pietre", "assi", "piastrelle", "parquet"):
        c, (w, h) = pavimento(t)
        # misura esatta in px: niente mezzo pixel ai bordi, altrimenti si vede la giunta
        u = round(w * U_PAV) / w
        hh = round(h * u) / u
        scatta("pav-" + t, c, u=u, finestra=(0, w, 0, hh), pieno=True, extra={"pieno": True, "misura": [round(w, 4), round(h, 4)]})


# ---------------------------------------------------------------------------
# MENU: i due seduti sul divano, di fronte
# ---------------------------------------------------------------------------
def g_menu():
    scatta("menu-divano", C.menu_divano(), alzata=24, u=250, verso=(0.6, 0.75), forza=0.95)


GRUPPI = {"mobili": g_mobili, "gente": g_gente, "vicini": g_vicini, "gatto": g_gatto, "soprammobili": g_soprammobili,
          "oggetti": g_oggetti, "pavimenti": g_pavimenti, "menu": g_menu}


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
        if (FILTRO or SOLO_META) and os.path.exists(mp):
            META.update(json.load(open(mp)))
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(mp, "w"))


if __name__ == "__main__":
    principale()
