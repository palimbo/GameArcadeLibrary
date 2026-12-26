# -*- coding: utf-8 -*-
"""
Il Gran Crollo - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py bersagli sale         # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py sale:archivio         # solo gli sprite del gruppo il cui nome contiene «archivio»

Riusa costruisci.py (stessi modelli, stessi colori) e scrive in .prove/grancrollo-sprite/grezzi/ (o in USCITA=<cartella>)
un PNG trasparente per ogni sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png, 70 gradi, ma ortografica e con la pianta stirata di 1/sen(70): così un punto del tavolo
(x, y) del motore sta sullo schermo proprio in (x, y), e ciò che è alto z punti sale di z * cos(70) = 0,342 z.
Le tessere disegnate dal canvas usano la stessa regola. 1 unità dei modelli = 60 punti.
Le misure (raggi, muri, ponte, scalini, tavoli) sono quelle di tavoli.js. Le ombre portate sono sprite a parte
(«ombra-<nome>»), così stanno sempre sotto le tessere.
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
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge le sue opzioni da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, Rx, Ry, Rz, Sc, T, blocco, mat, materiale, scatola  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "grancrollo-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "36"))
PT = 60.0                                  # punti per unità
ALZATA = math.radians(70)
S70, C70 = math.sin(ALZATA), math.cos(ALZATA)
PIANTA = Sc(1, 1 / S70, 1)                 # la pianta stirata
LUCE = (0.50, 0.12, -1.0)                  # la stessa in disegno.js: ombre verso destra e un filo in su
META = {}
FILTRO = ""


def nuova_scena():
    sc = C.nuova_scena()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    # colori un po' più chiari di costruisci.py: sul mogano illuminato e su uno schermo piccolo si devono staccare
    C.COL.update(topo="#BDB3A9", topo_chiaro="#E4DBD0", feltro="#1F5A45")


def luci():
    sc = bpy.context.scene
    C.mondo(sc, "#FFF3E2", 0.62)
    C.luce("lampada", 2.5, "#FFF0D2", direzione=LUCE, ang=5)
    C.luce("riempi", 0.9, "#EAF2EA", direzione=(-0.15, 0.9, -0.55), ang=30)


def camera(x0, x1, v0, v1, u, alz=ALZATA, margine=0.03):
    """Camera ortografica: sullo schermo un punto sta a (x, y * sen + z * cos)."""
    sc = bpy.context.scene
    s, g = math.sin(alz), math.cos(alz)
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
    cam.rotation_euler = (math.pi / 2 - alz, 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return x0, v1, rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def scatta(nome, c, k=1.0, px=3.0, ancora=(0, 0, 0), punti=None, centra=None, ombra=False, piano=True, alz=None, espo=0.0, extra=None):
    """k: scala del modello sul tavolo; px: pixel per punto del canvas. piano: vista del tavolo (70 gradi, pianta stirata),
    altrimenti di fronte ad alz gradi. centra: l'ancora sta sotto il centro dell'immagine di tanti punti (per i bersagli,
    che nel motore sono cerchi). ombra: fa anche «ombra-<nome>»."""
    if FILTRO not in nome:
        return
    a = ALZATA if piano else math.radians(alz)
    M = (PIANTA if piano else Matrix.Identity(4)) @ Sc(k, k, k)
    c = Costruttore.trasforma(c, M)
    s, g = math.sin(a), math.cos(a)
    v = lambda p: p[1] * s + p[2] * g
    xs, vs = [p[0] for p in c.v], [v(p) for p in c.v]
    u = px * PT
    an = M @ Vector(ancora)
    ax, av = an.x, v(an)
    if centra is not None:
        ax, av = (min(xs) + max(xs)) / 2, (min(vs) + max(vs)) / 2 - centra / PT
    voce = lambda x0, v1, uu: {"u": uu / PT, "ancora": [round((ax - x0) * uu, 2), round((v1 - av) * uu, 2)]}
    C.svuota_scena().view_settings.exposure = espo
    luci()
    me = c.mesh(nome)
    C.oggetto(me)
    x0, v1, rx, ry = camera(min(xs), max(xs), min(vs), max(vs), u, a)
    m = voce(x0, v1, u)
    if punti:
        m["punti"] = {}
        for n, p in punti.items():
            q = M @ Vector(p)
            m["punti"][n] = [round((q.x - ax) * PT, 2), round((av - v(q)) * PT, 2)]
    m.update(extra or {})
    scrivi(nome)
    META[nome] = m
    print("  %-24s %4dx%-4d" % (nome, rx, ry), flush=True)
    if ombra:
        C.svuota_scena()
        luci()
        o = C.oggetto(me)
        o.visible_camera = False
        p = Costruttore()
        p.aggiungi(*scatola(20, 20, 0.02), mat("bianco"), M=T((0, 0, -0.011)), contorno=False)
        C.oggetto(p.mesh("piano")).is_shadow_catcher = True
        z = max(q[2] for q in c.v)
        uo = 1.25 * PT
        x0, v1, rx, ry = camera(min(xs) - 0.12, max(xs) + 0.12 + 0.5 * z, min(vs) - 0.12, max(q[1] * s for q in c.v) + 0.12 + 0.12 * z, uo, a)
        scrivi("ombra-" + nome)
        META["ombra-" + nome] = voce(x0, v1, uo)


# ---------------------------------------------------------------------------
# BERSAGLI: contorno chiaro, larghi quanto il raggio del motore (RAGGI in tavoli.js)
# ---------------------------------------------------------------------------
def g_bersagli():
    for s, a in (("fermo", False), ("suona", True)):        # stessa ancora: non deve saltare quando suona
        scatta("gong-" + s, C.gong(a), 0.80, ancora=(0, 0.13, 0.06), ombra=not a)
        scatta("campanella-" + s, C.campanella(a), 0.86, ancora=(0, 0.03, 0), ombra=not a)
        scatta("grammofono-" + s, C.grammofono(a), 0.74, ancora=(-0.04, 0.12, 0), ombra=not a)
    for i in range(6):
        c = C.mappamondo_base()
        c.unisci(C.mappamondo_sfera(), M=C.GLOBO_M @ Rz(60 * i))
        c.contorna(C.SP_CHIARO, chiaro=True)
        scatta("mappamondo-%d" % (i + 1), c, 0.78, ancora=(0, 0.13, 0), ombra=i == 0)


# ---------------------------------------------------------------------------
# OSTACOLI nelle due orientazioni: «-v» = tavolo verticale, «-o» = tavolo girato di 90 gradi
# ---------------------------------------------------------------------------
P = lambda *v: tuple(q / PT for q in v)            # da punti a unità
ALTO_PONTE, ALTO_CAPO, LUNGO_CAPO = 24, 12, 13     # le stesse in disegno.js


def scat(c, sx, sy, z0, z1, m, x=0, y=0, contorno=True, b=1.0):
    """Blocco smussato in punti."""
    f = blocco(*P(sx, sy, z1 - z0), b / PT) if b else scatola(*P(sx, sy, z1 - z0))
    c.aggiungi(*f, m, M=T(P(x, y, (z0 + z1) / 2)), contorno=contorno)


def ponte():
    """Lungo X: 84 punti d'asse (b = 42) più un gradino per capo; larga 48 fra le sponde (a = 24), 64 in tutto.
    La luce sotto è larga 72 e il topo ci passa di traverso, al centro o vicino a un capo."""
    c = Costruttore()
    ot = mat("ottone", 0.5)
    for s in (-1, 1):
        for i, col in enumerate(("bordeaux", "petrolio", "bordeaux")):
            scat(c, 6.5, 60 - 2 * i, 7 * i, 7 * i + 6.7, mat(col), x=s * 39)
        scat(c, LUNGO_CAPO, 58, 0, ALTO_CAPO, materiale("asse_capo", "#94603A", 0.6), x=s * (42 + LUNGO_CAPO / 2 + 0.2))
        for y in (-19, 19):
            scat(c, LUNGO_CAPO + 0.3, 2, 0.3, ALTO_CAPO + 0.3, ot, x=s * (42 + LUNGO_CAPO / 2 + 0.2), y=y, contorno=False, b=0)
    asse = [materiale("asse_%d" % i, h, 0.6) for i, h in enumerate(("#B9814B", "#C68E56", "#B07A46"))]
    for i in range(3):
        scat(c, 84, 15.6, 20.5, ALTO_PONTE, asse[i], y=16 * (i - 1))
        for x in (-38, 38):
            c.aggiungi(*C.cilindro(8, 1.2 / PT, None, 0.5 / PT), C.lucido("ottone"), M=T(P(x, 16 * (i - 1), ALTO_PONTE)), contorno=False)
    for s in (-1, 1):                              # sponde: due atlanti lunghi, col filetto d'oro
        scat(c, 84, 8, 20.5, ALTO_PONTE + 6, mat("petrolio" if s > 0 else "bordeaux"), y=s * 28)
        for x in (-34, 34):
            scat(c, 2, 8.3, 20.6, ALTO_PONTE + 6.3, ot, x=x, y=s * 28, contorno=False, b=0)
    return c.contorna(0.9 / PT)


def libro_muro(t, h, col):
    """Un volume posato sul taglio, dorso in su: t lungo X (il muro), 22 lungo Y."""
    c = Costruttore()
    scat(c, t - 0.4, 21.6, 0, h, mat(col), b=1.3)
    for s in (-1, 1):                              # le pagine che si vedono alle due estremità
        scat(c, t - 4, 0.8, 0, h - 2.4, mat("carta"), y=s * 10.7, contorno=False, b=0)
        scat(c, t - 0.1, 1.5, h - 1, h + 0.25, mat("ottone", 0.5), y=s * 6.4, contorno=False, b=0)
    if t > 11:
        scat(c, t * 0.5, 6.5, h - 1, h + 0.25, mat("carta" if col != "ocra" else "bordeaux"), contorno=False, b=0)
    return c.contorna(0.8 / PT)


def scatola_muro(l):
    """Scatola d'archivio bassa: l lungo X."""
    c = Costruttore()
    scat(c, l - 1.4, 20.5, 0, 14, mat("cartone"))
    scat(c, l - 0.4, 21.6, 11, 18, materiale("coperchio", "#C29F70"))
    scat(c, l * 0.52, 9, 17.9, 18.2, mat("avorio"), contorno=False, b=0)
    for i, y in enumerate((2, -0.3, -2.4)):
        scat(c, l * (0.24 if i == 0 else 0.38), 0.9, 18.1, 18.4, mat("bordeaux" if i == 0 else "grigio"), y=y, contorno=False, b=0)
    return c.contorna(0.8 / PT)


LIBRI = ((9, 17, "bordeaux"), (12, 18, "petrolio"), (10, 16, "ocra"), (14, 18, "bottiglia_chiara"), (11, 17, "carta"), (13, 16, "bordeaux_chiaro"), (10, 18, "petrolio_scuro"))
SCATOLE = (30, 24)


def scalino(col):
    """Un volume coricato 62 x 22, alto 8: dorso verso chi gioca."""
    c = Costruttore()
    scat(c, 60, 20.4, 1, 7.2, mat("carta"), b=0.4)
    for z in (0, 6.4):
        scat(c, 62, 22, z, z + 1.6, mat(col), b=0.6)
    scat(c, 62, 1.6, 0, 8, mat(col), y=-10.4, b=0.6)
    ot = mat("ottone", 0.5)
    for a, b, x, y in ((52, 0.9, 0, 6.6), (52, 0.9, 0, -6.6), (0.9, 14.1, 25.6, 0), (0.9, 14.1, -25.6, 0)):
        scat(c, a, b, 7.9, 8.12, ot, x=x, y=y, contorno=False, b=0)
    return c.contorna(0.9 / PT)


def g_ostacoli():
    for o, g in (("v", 90), ("o", 0)):
        scatta("ponte-" + o, ponte().trasforma(Rz(g)), ombra=True)
    for o, g in (("v", 0), ("o", 90)):
        for i, (t, h, col) in enumerate(LIBRI):
            scatta("libro-%s-%d" % (o, i + 1), libro_muro(t, h, col).trasforma(Rz(g)), extra={"lungo": t})
        for i, l in enumerate(SCATOLE):
            scatta("cartone-%s-%d" % (o, i + 1), scatola_muro(l).trasforma(Rz(g)), extra={"lungo": l})
        for i, col in enumerate(("bottiglia_chiara", "petrolio", "bordeaux")):
            scatta("scalino-%s-%d" % (o, i + 1), scalino(col).trasforma(Rz(g)))
    scatta("feltro", C.feltro(), 90 / 1.70 / PT, px=2.5)
    # arredi che ingombrano ma non contano: contorno scuro, colori spenti (atlante.py)
    scatta("pila", C.pila(4), 0.50, centra=1.5, ombra=True)
    scatta("tazza", C.tazza(), 0.66, centra=1.5, ombra=True)
    scatta("calamaio", C.calamaio(), 0.66, centra=2.5, ombra=True)
    scatta("telescopio", C.telescopio(), 0.58, centra=3, ombra=True)
    scatta("scatola", C.scatola_archivio(), 0.50, centra=1.5, ombra=True)


# ---------------------------------------------------------------------------
# TOPO nelle quattro direzioni dello schermo, orme, mano, segni
# ---------------------------------------------------------------------------
def g_topo():
    for d, g in (("giu", 0), ("dx", 90), ("su", 180), ("sx", -90)):
        for i in (1, 2):
            scatta("topo-%s-%d" % (d, i), C.topo("cammina_%d" % i).trasforma(Rz(g)), 1.12, ombra=i == 1)
    scatta("topo-sorpreso", C.topo("sorpreso"), 1.12)
    scatta("topo-dorme", C.topo("dorme"), 1.0, ombra=True)
    scatta("orma", C.orma(), 1.5, px=4)            # il muso verso il basso: si gira sul canvas


def g_mano():
    scatta("mano-posa", C.mano("posa"), 0.66, ancora=(0.105, 0.56, 0.14))
    scatta("mano-aperta", C.mano("aperta"), 0.66, ancora=(0.055, 0.54, 0.14))
    scatta("stella", C.stella_oro(), 1.0, px=4)
    scatta("soffio", C.soffio(), 0.8, px=3)
    for i, l in enumerate(C.LIVELLI_LAMPADA):      # la base ferma, il cappello che scende: l'orologio del tavolo
        scatta("lampada-%d" % (3 - i), C.lampada(l), 0.80, ancora=(0, 0.10, 0), punti={"luce": (0, 0, C.QUOTA_LAMPADA[l])}, ombra=i == 0)
    scatta("timbro-buono", C.timbro(), 0.72, px=3.4, centra=0)
    scatta("timbro-rotto", C.timbro(True), 0.72, px=3.4, centra=0)


# ---------------------------------------------------------------------------
# PERSONAGGI, quasi di fronte (12 gradi). 1 unità = 60 * k punti
# ---------------------------------------------------------------------------
def g_gente():
    for p in C.POSE_MEDUSA:                        # mezzo busto: ancora in vita, si taglia col bordo del tavolo
        scatta("medusa-" + p, C.medusa(p), 1.36, px=2.7, piano=False, alz=12, espo=0.2)
    for p in ("silenzio", "esulta"):
        scatta("intera-" + p, C.medusa(p, True), 1.55, px=2.3, piano=False, alz=12, espo=0.2)
    for p in C.POSE_DIRETTORE:
        scatta("direttore-" + p, C.direttore(p), 1.60, px=2.3, piano=False, alz=12, espo=0.1)


# ---------------------------------------------------------------------------
# SALE: pavimento, parete, tavolo e arredi di contorno in un'immagine sola per orientamento (niente giunte).
# La superficie del tavolo è a quota zero e sta dove dice il motore (FORMATI in motore.js, rientro e raggio in tavoli.js)
# ---------------------------------------------------------------------------
SCORTA = 14                                        # punti in più tutt'attorno, per lo scossone
PX_SALA = 2.0
FORMATI = {"v": (360, 640, 16, 78, 328, 350), "o": (640, 360, 14, 16, 350, 328)}
SALE = {"lettura": (0, 20), "mappe": (6, 84), "osservatorio": (0, 130), "archivio": (22, 12)}
BORDO = 8                                          # la cornice del tavolo, fuori dalla parte utile
TERRA = -1.30
LEGNI = {"lettura": ("#8A5038", "#6B382A"), "mappe": ("#8C5A38", "#70402A"), "osservatorio": ("#7C4A40", "#5E332E"), "archivio": ("#8F6240", "#704428")}


def tela(x, y, z=0.0):
    """Dal canvas (punti) allo spazio, a quota z sul tavolo (il punto si vede proprio in x, y)."""
    return Vector((x / PT, (-y / PT - z * C70) / S70, z))


class Sala:
    def metti(self, c, x, y, k=1.0, rz=0.0, z=0.0):
        """In pianta: (x, y) è dove si vede la base."""
        C.oggetto(c.mesh("m"), T(tela(x, y, z)) @ PIANTA @ Rz(rz) @ Sc(k, k, k))

    def parete(self, c, x, y, k=1.0, z=TERRA, rz=0.0):
        """Sdraiato verso la camera, di faccia: scaffali, vetrate, carte appese."""
        C.oggetto(c.mesh("m"), T(tela(x, y, z)) @ Rx(-70) @ Ry(rz) @ Sc(k, k, k))


def C_mischia(a, b, t):
    q = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b)]
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(*q))


def tondo(w, h, r, n=18):
    r = max(1.5, min(r, w / 2 - 0.5, h / 2 - 0.5))
    return [(x / PT, y / PT) for x, y in C.smussato(w, h, r, n)]


def tavolino(sa, x, y, r=36):
    """Il tavolino delle lampade e della tazza, fuori dal tavolo di gioco."""
    c = Costruttore()
    cer = lambda q: [(a * q / PT, b * q / PT) for a, b in C.cerchio(1, 32)]
    c.aggiungi(*C.lastra(cer(r), -0.10, 0), mat("mogano_chiaro", 0.55))
    c.aggiungi(*C.piatto(cer(r - 4), 0.002), mat("mogano", 0.55), contorno=False)
    c.aggiungi(*C.fascia(cer(r - 5), cer(r - 6.2), 0.004), materiale("intarsio", "#D9B07A", 0.5), contorno=False)
    c.aggiungi(*C.cilindro(10, 0.09, 0.14, 0.9), mat("mogano_scuro", 0.6), M=T((0, 0, -0.55)))
    sa.metti(c.contorna(0.016), x, y, z=-0.25)


def tavolo(sala, w, h):
    rie, rag = SALE[sala]
    chiaro, scuro = LEGNI[sala]
    piano, cornice = materiale("piano_" + sala, chiaro, 0.62), materiale("cornice_" + sala, scuro, 0.5)
    L, A = (w, h - 2 * rie) if w > h else (w - 2 * rie, h)
    B = BORDO
    anello = lambda d: tondo(L + 2 * d, A + 2 * d, rag + d)
    c = Costruttore()
    c.aggiungi(*C.lastra(anello(B), -0.16, 0.035), cornice)
    c.aggiungi(*C.fascia(anello(B), anello(1.5), 0.036), cornice, contorno=False)
    c.aggiungi(*C.fascia(anello(5.2), anello(4.0), 0.038), materiale("intarsio", "#E3BC84", 0.5), contorno=False)
    c.aggiungi(*C.piatto(anello(1.5), 0.0365), piano, contorno=False)
    c.aggiungi(*C.fascia(anello(-2.0), anello(-2.9), 0.0375), materiale("intarsio_2", "#B8875A", 0.6), contorno=False)
    c.aggiungi(*C.lastra(anello(B - 7), -0.42, -0.15), mat("mogano_scuro", 0.6))
    c.trasforma(T((0, 0, -0.0375)))
    c.contorna(0.018)
    # venature larghe, appena più scure: il piano resta calmo
    rnd = random.Random(len(sala))
    vena = materiale("vena_" + sala, C_mischia(chiaro, scuro, 0.35), 0.8)
    dentro = [(x, y) for x, y in anello(-4)]
    for i in range(16):
        y = (-0.46 + 0.92 * (i + rnd.random() * 0.6) / 16) * (A if w > h else L) / PT
        lung = rnd.uniform(0.25, 0.55) * (L if w > h else A) / PT
        x = rnd.uniform(-0.45, 0.45) * ((L if w > h else A) / PT - lung)
        pti = []
        for t, q in ((-1, 0), (-0.5, 1), (0.5, 1), (1, 0), (0.5, -1), (-0.5, -1)):
            pti.append((x + t * lung / 2, y + q * 0.006))
        if w < h:
            pti = [(-b, a) for a, b in pti]
        if all(_in(p, dentro) for p in pti):
            c.aggiungi(*C.piatto(pti, 0.0004), vena, contorno=False)
    return c


def _in(p, poli):
    d = False
    for (x1, y1), (x2, y2) in zip(poli, poli[1:] + poli[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            d = not d
    return d


def pavimento(sa, col, col2, legno=False):
    c = Costruttore()
    c.aggiungi(*scatola(40, 40, 0.1), materiale("terra_" + col, col, 1.0), M=T((0, 0, -0.05)), contorno=False)
    m2 = materiale("terra2_" + col2, col2, 1.0)
    if legno:
        for i in range(-22, 23):
            c.aggiungi(*scatola(40, 0.03, 0.004), m2, M=T((0, i * 0.62, 0.002)), contorno=False)
            for j in range(-8, 9):
                c.aggiungi(*scatola(0.03, 0.6, 0.004), m2, M=T((j * 2.4 + (i % 3) * 0.8, i * 0.62 + 0.31, 0.002)), contorno=False)
    else:
        q = 0.36
        for i in range(-14, 15):
            for j in range(-24, 25):
                c.aggiungi(*C.piatto([(-q, 0), (0, -q), (q, 0), (0, q)], 0.002), m2, M=T((i * 1.1 + 0.55 * (j % 2), j * 0.80, 0)), contorno=False)
    C.oggetto(c.mesh("pavimento"), T(tela(180, 320, TERRA)))


def muro_di_fondo(sa, x0, x1, y, col="#17332B"):
    """La parete sopra la riga y, col battiscopa."""
    c = Costruttore()
    l = (x1 - x0) / PT
    c.aggiungi(*scatola(l, 0.1, 5.0), materiale("parete_" + col, col, 1.0), M=T((l / 2, 0.1, 2.5)), contorno=False)
    c.aggiungi(*blocco(l, 0.12, 0.16, 0.02), mat("mogano_scuro"), M=T((l / 2, 0, 0.08)))
    C.oggetto(c.mesh("parete"), T(tela(x0, y, TERRA)) @ Rx(-70))


def tappeto(sa, x, y, r, col, orlo):
    c = Costruttore()
    cer = lambda q: [(a * q / PT, b * q / PT) for a, b in C.cerchio(1, 48)]
    c.aggiungi(*C.piatto(cer(r), 0.01), materiale("tap_" + col, col, 1.0), contorno=False)
    for a, b in ((0.95, 0.90), (0.86, 0.845)):
        c.aggiungi(*C.fascia(cer(r * a), cer(r * b), 0.013), materiale("tap_" + orlo, orlo, 1.0), contorno=False)
    sa.metti(c, x, y, z=TERRA)


def arreda(sala, o, sa):
    v = o == "v"
    base = 66 if v else 84                         # dove finisce la parete
    x0, x1 = (-SCORTA, 360 + SCORTA) if v else (-SCORTA, 640 + SCORTA)
    if sala == "archivio":
        pavimento(sa, "#1F2A22", "#17201A", True)
    elif sala == "osservatorio":
        pavimento(sa, "#12282C", "#163136")
    else:
        pavimento(sa, "#16332B", "#1B3D33")
    muro_di_fondo(sa, x0, x1, base, {"osservatorio": "#15333A", "archivio": "#26291F", "mappe": "#1D3A30"}.get(sala, "#17332B"))
    pa = sa.parete
    k = 0.72
    d = 0 if v else 372                            # in orizzontale la parete che si vede sta a destra del tavolo
    if sala == "lettura":
        pa(C.scaffale(seme=4), 36 + d, base, k)
        pa(C.vetrata(), (176 if v else 520), base + 8, 0.44)
        pa(C.scaffale(seme=9), (316 if v else 632), base, k)
    elif sala == "mappe":
        pa(C.carta_geografica().trasforma(T((0, 0, 0.8)) @ Rx(90)), *((62, base - 2, 0.98) if v else (428, base - 2, 0.80)))
        pa(C.vetrata(), (176 if v else 520), base + 8, 0.44)
        pa(C.carta_geografica().trasforma(T((0, 0, 0.8)) @ Rx(90) @ Rz(180)), *((300, base - 2, 0.98) if v else (616, base - 2, 0.80)))
    elif sala == "osservatorio":
        for i, x in enumerate((40, 180, 320) if v else (420, 520, 620)):
            f = C.vetrata()
            if i != 1:                              # la luna sta in una finestra sola
                tieni = [q for q, m in enumerate(f.m) if f.mats[m].name not in ("luna", "alone", "mari_luna")]
                f.f, f.m, f.bordo = ([z[q] for q in tieni] for z in (f.f, f.m, f.bordo))
            pa(f, x, base + 8, 0.46)
    else:
        pa(C.scaffale(seme=21), 30 + d, base, k)
        pa(C.scaffale(seme=33), (330 if v else 632), base, k)
        pa(C.scala_pioli(), (182 if v else 516), base + 6, 0.55)
    # sotto il tavolo (verticale) o alla sua destra (orizzontale): scuro e tranquillo, c'è il pollice
    sedia = (180, 505, 0.95, 180) if v else (446, 170, 0.95, 90)
    if sala == "osservatorio":
        tappeto(sa, *((180, 470, 250) if v else (300, 190, 270)), "#1B3A40", "#8E6424")
        pa(C.telescopio(), *((330, 640, 1.5) if v else (500, 350, 1.2)))
    if sala == "archivio":
        for i, (x, y, r) in enumerate(((40, 560, 8), (336, 556, -10), (180, 625, 3), (250, 640, 94)) if v else ((400, 150, 6), (470, 168, -9), (600, 352, 4), (420, 356, 92))):
            sa.metti(C.scatola_archivio(), x, y, 1.05, r, TERRA)
        lati = [(4, 110 + 62 * i) for i in range(6)] + [(356, 128 + 62 * i) for i in range(5)] if v else [(44 + 62 * i, 6) for i in range(6)] + [(40 + 62 * i, 362) for i in range(6)]
        for i, (x, y) in enumerate(lati):
            sa.metti(C.scatola_archivio(), x, y, 0.80, (90 if v else 0) + (i * 37 % 13 - 6), TERRA + 0.55)
    else:
        sa.metti(C.sedia(), sedia[0], sedia[1], sedia[2], sedia[3], TERRA)
    if sala == "mappe":
        for x, y, r in (((70, 590, 24), (300, 600, -30)) if v else ((420, 330, 12), (610, 200, 80))):
            sa.metti(C.carta_geografica(), x, y, 0.75, r, TERRA)
    if v:
        tavolino(sa, 46, 482)
        tavolino(sa, 314, 482)
        sa.metti(C.tazza(), 306, 478, 0.62, 30, -0.25)
        sa.metti(C.pila(2), 330, 492, 0.40, 20, -0.25)
    else:
        tavolino(sa, 408, 298)
        tavolino(sa, 588, 128)                      # sotto Medusa


def g_sale():
    for n in SALE:
        for o in ("v", "o"):
            nome = "sala-%s-%s" % (n, o)
            if FILTRO not in nome:
                continue
            nuova_scena()
            sc = C.svuota_scena()
            sc.render.film_transparent = False
            sc.cycles.samples = int(CAMPIONI * 0.7)      # superfici grandi e lisce: ci pensa il denoiser
            w, h, tx, ty, tw, th = FORMATI[o]
            sa = Sala()
            arreda(n, o, sa)
            C.oggetto(tavolo(n, tw, th).mesh("tavolo"), T(tela(tx + tw / 2, ty + th / 2)) @ PIANTA)
            C.mondo(sc, "#4E7F70" if n != "osservatorio" else "#4A7384", 0.42)
            C.luce("luna", 0.7, "#9FD0D8", direzione=(0.35, -0.35, -1.0), ang=4)
            C.luce("riempi", 0.35, "#FFE9C8", direzione=(0.0, 0.8, -0.5), ang=30)
            cx, cy = tx + tw / 2, ty + th / 2
            p = tela(cx, cy)                        # una luce sola e alta: il tavolo è chiaro uguale dappertutto
            C.faretto(p + Vector((0, 0, 15)), p, 7800, "#FFE9C0", 33, 0.75, 0.9)
            q = tela(296 if v_(o) else 590, 30)     # un po' di luce dove sta Medusa
            C.faretto(q + Vector((0, -2.5, 4)), q, 230, "#FFEBC4", 40, 1.0, 0.4)
            q = tela(46 if v_(o) else 408, 482 if v_(o) else 298)
            C.faretto(q + Vector((0, 0, 3)), q, 110, "calda", 50, 1.0, 0.3)
            u = PX_SALA * PT
            camera(-SCORTA / PT, (w + SCORTA) / PT, -(h + SCORTA) / PT, SCORTA / PT, u, margine=0)
            sc.render.resolution_x, sc.render.resolution_y = round((w + 2 * SCORTA) * PX_SALA), round((h + 2 * SCORTA) * PX_SALA)
            scrivi(nome)
            META[nome] = {"u": PX_SALA, "ancora": [SCORTA * PX_SALA, SCORTA * PX_SALA], "sala": 1}
            print("  " + nome, flush=True)


def v_(o):
    return o == "v"


GRUPPI = {"bersagli": g_bersagli, "ostacoli": g_ostacoli, "topo": g_topo, "mano": g_mano, "gente": g_gente, "sale": g_sale}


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
        nuova_scena()
        GRUPPI[g]()
        vecchio = json.load(open(mp)) if FILTRO and os.path.exists(mp) else {}      # letto alla fine: i filtri possono girare insieme
        vecchio.update(META)
        json.dump(vecchio, open(mp, "w"))


if __name__ == "__main__":
    principale()
