# -*- coding: utf-8 -*-
"""
Tutto Cade sul Pancione - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py teste cose            # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py teste1:orsa           # solo gli sprite del gruppo il cui nome contiene «orsa»

Riusa costruisci.py (stessi modelli) e scrive in .prove/pancione-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per
sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è di fronte: +X a destra, +Z in alto, camera da -Y. Chi sta seduto è inclinato di 12 gradi (VISTA).
«q» = pixel per unità del modello. Nel gioco un'unità vale 43,9 punti (Motore.UNITA).

GLI ANIMALI sono a pezzi, e il canvas li rimonta al peso giusto come fa montaggio() di costruisci.py:
    corpo-, pancia-, mano-, piede-, testa-<nome>-<faccia>, ala-colibri, gobba, proboscide-<giu|alzata>, linguetta
L'ancora di ogni pezzo è la sua origine in costruisci.py. La pancia è senza contorno e ha raggio 1: il contorno lo
disegna il canvas, così resta sottile uguale a ogni peso. Le teste «fame», «calma» e «sorpresa» hanno gli occhi senza
pupille: le mette il canvas, che così fa seguire i biscotti con lo sguardo ("occhi" nei metadati: x, y, raggio).
"""
import json
import math
import os
import sys
import bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
import costruisci as C                                   # noqa: E402
from costruisci import T, Sc, Rx, Ry, Rz, I4, VISTA, Costruttore, Vector, E, Tu, B, To, lastra, decal, tratto, morbido, ellisse, arco, rad, luminoso   # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "pancione-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
META, FILTRO = {}, ""
U = 43.9                                                 # punti per unità nel gioco
Q = 140                                                  # pixel per unità: 3,2 per punto
SP = .026                                                # contorno: poco più di un punto
CV, SV = math.cos(rad(12)), math.sin(rad(12))

C.COL.update({"bordo_chiaro": "#FFF3C4", "cuscino_vivo": "#E4CFFF", "parete": "#6B412F", "parete_2": "#5C3628", "parete_3": "#4A2A22", "nicchia": "#3A2030", "mensola": "#C08A55",
              "assito": "#8C5A3C", "assito_2": "#7B4D34", "notte": "#35205A", "lontano": "#4B2C6C", "lontano_2": "#573479", "lontano_3": "#3F2460", "lucina": "#E8B765", "sabbia": "#F2D08A", "calda": "#FFD65A"})


# ---------------------------------------------------------------------------
# scena, camera, scatto
# ---------------------------------------------------------------------------
def nuova_scena():
    sc = C.nuova_scena()
    C.materiale_contorno_render()
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    if FILI:
        sc.render.threads_mode, sc.render.threads = "FIXED", FILI


def luci(tipo="notte"):
    sc = bpy.context.scene
    if tipo == "fronte":                                 # quello che il canvas ruota: luce quasi di fronte, senza un lato buio
        C.mondo(sc, "#E6DAF6", .78)
        C.luce("principale", 1.7, "#FFF2DE", direzione=(.12, 1.0, -.22), ang=14)
    elif tipo == "casa":                                 # dentro la tana: lume caldo dall'alto
        C.mondo(sc, "#E8B98E", .50)
        C.luce("principale", 2.1, "#FFDDA8", direzione=(.25, 1.0, -.85), ang=16)
        C.luce("taglio", .5, "#C79CFF", direzione=(-.8, .5, .2), ang=30)
    else:                                                # le stesse di scena.png
        C.mondo(sc, "#C3B2EE", .66)
        C.luce("principale", 2.0, "#FFE9CC", direzione=(.55, 1.0, -.80), ang=10)
        C.luce("taglio", .9, "#B79CFF", direzione=(-.8, .35, .25), ang=30)
        C.luce("controluce", .7, "#FFB6D0", direzione=(-.35, -.8, -.7), ang=20)


def inquadra(x0, x1, z0, z1, q):
    sc = bpy.context.scene
    rx, rz = max(6, math.ceil((x1 - x0) * q - 1e-4)), max(6, math.ceil((z1 - z0) * q - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, rz
    cx, cz = x0 + rx / q / 2, z1 - rz / q / 2
    C.camera(sc, (cx, -40, cz), (cx, 0, cz), orto=max(rx, rz) / q)
    return rx, rz


def pro(p, M=VISTA):
    """Dal punto del modello allo schermo, in unità: x a destra, y in su."""
    p = M @ Vector(p)
    return round(p.x, 4), round(p.z, 4)


def scatta(nome, cc, q=Q, luce="notte", spess=SP, A=VISTA, buco=(), taglia=None, ombre=True, colore=None, **extra):
    """cc = [(Costruttore, matrice)]; l'ancora è l'origine. buco = pezzi che nascondono senza vedersi (holdout)."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(luce)
    vv = []
    for lista, vuoto in ((cc, False), (buco, True)):
        for c, M in lista:
            if spess and not vuoto and not getattr(c, "contornato", False):
                c.contorna(min(getattr(c, "spess", spess), spess), colore)
                c.contornato = True
            ob = C.oggetto(c.mesh(nome), A @ M)
            ob.is_holdout = vuoto
            ob.visible_shadow = ombre and not vuoto
            if not vuoto:
                vv += [A @ M @ Vector(c.v[i]) for i in {i for f in c.f for i in f}]
    m = 2.5 / q
    x0, x1, z0, z1 = taglia or (min(p.x for p in vv) - m, max(p.x for p in vv) + m, min(p.z for p in vv) - m, max(p.z for p in vv) + m)
    rx, rz = inquadra(x0, x1, z0, z1, q)
    META[nome] = {"q": q, "ancora": [round(-x0 * q, 2), round(z1 * q, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-30s %4dx%-4d" % (nome, rx, rz), flush=True)


def vai(nome):
    """Costruire un modello costa: si salta se il filtro non lo vuole."""
    C._BLOCCHI[0] = 0
    return FILTRO in nome


# ---------------------------------------------------------------------------
# GLI ANIMALI
# ---------------------------------------------------------------------------
def corpo(n):
    if n != "colibri":
        return C.corpo(n)
    c = Costruttore()                                    # il colibrì senza ali: quelle battono, e sono un pezzo a parte
    E(c, 0, .05, .34, .20, .19, .29, "colibri", seg=13, an=9)
    return c


def ala():
    """Ala destra dello schermo, con l'origine sulla spalla."""
    c = Costruttore()
    for k, (g, l, col) in enumerate(((22, .48, "colibri_2"), (48, .46, "colibri"), (74, .38, "colibri_3"))):
        E(c, 0, 0, l * .55, .085, .030, l * .52, col, seg=9, an=8, M=T((0, .03 * k, 0)) @ Ry(g))
    return c


def g_corpi():
    for n in C.NOMI:
        scatta("corpo-" + n, [(corpo(n), I4)]) if vai("corpo-" + n) else None
        if vai("pancia-" + n):
            scatta("pancia-" + n, [(C.pancia(n), I4)], q=104, spess=0)
        if n in ("orsa", "oca", "tricheco", "elefantina") and vai("mano-" + n):
            scatta("mano-" + n, [(C.mano(n), I4)])
        if n != "pitone" and vai("piede-" + n):
            scatta("piede-" + n, [(C.piede(n), Rz(12))])
    scatta("ala-colibri", [(ala(), I4)])
    scatta("gobba", [(C.gobba(), I4)])
    scatta("proboscide-giu", [(C.proboscide("giu"), I4)])
    scatta("proboscide-alzata", [(C.proboscide("alzata"), I4)])
    scatta("linguetta", [(C.linguetta(), I4)])


_decal, _bocca, _becco, _E = C.decal, C._bocca, C._becco, C.E


def testa(n, f):
    """Come C.testa, ma senza pupille quando gli occhi sono aperti. «calma» è la faccia di tutti i momenti: occhi aperti, bocca chiusa."""
    def senza(c, H, poli, x, z, col, h=.012, gira=0.0, M=I4, anelli=(.5, 1.0)):
        if col == "nero" or (col == "bianco" and anelli == (1.0,)):
            return
        _decal(c, H, poli, x, z, col, h, gira, M, anelli)
    try:
        if f in ("fame", "calma", "sorpresa"):
            C.decal = senza
        if f == "calma":
            C._bocca = lambda c, H, x, z, l, faccia, M=I4, h=.012: _bocca(c, H, x, z, l, "sazio", M, h)
            C._becco = lambda c, a, b, l, y, z, apre, *k: _becco(c, a, b, l, y, z, 3, *k)
            C.E = lambda c, x, y, z, rx, ry, rz, col, *a, **k: None if col == "celeste" else _E(c, x, y, z, rx, ry, rz, col, *a, **k)
        return C.testa(n, "fame" if f == "calma" else f)
    finally:
        C.decal, C._bocca, C._becco, C.E = _decal, _bocca, _becco, _E


def g_teste(nomi):
    def fa():
        for n in nomi:
            for f in ["calma"] + C.FACCE:
                nome = "testa-%s-%s" % (n, f)
                if not vai(nome):
                    continue
                extra = {}
                if f in ("calma", "fame", "sorpresa"):
                    (ex, ez, er), (rx, ry, rz) = C.OCCHI[n], C.TESTA[n]
                    k = 1.2 if f == "sorpresa" else 1.0
                    extra["occhi"] = [round(v, 4) for v in (ex, pro(C.sup(("sfera", 0, 0, 0, rx, ry, rz), ex, ez, .017))[1], er * k)]
                    extra["pelle"] = [0, pro(C.sup(("sfera", 0, 0, 0, rx, ry, rz), 0, ez + .01, 0))[1]]
                scatta(nome, [(testa(n, f), I4)], **extra)
    return fa


# ---------------------------------------------------------------------------
# IL GHIRO
# ---------------------------------------------------------------------------
def coda(gradi):
    """La coda dritta piegata in curva: in punta gira di «gradi». La piega segue la guida, e il canvas la specchia."""
    c = C.coda("dritta")
    if gradi:
        L, a = .80, rad(gradi)
        R = L / a
        v = []
        for x, y, z in c.v:
            t = a * max(0, z) / L
            v.append((R - (R - x) * math.cos(t), y, (R - x) * math.sin(t) + min(0, z)))
        c.v = v
    return c


def ghiro(posa, occhi=None):
    if not occhi:
        return C.ghiro(posa)
    vera = C._testa_ghiro
    try:
        C._testa_ghiro = lambda c, M, o="aperti", orecchie=0.0: vera(c, M, occhi, orecchie)
        return C.ghiro(posa)
    finally:
        C._testa_ghiro = vera


def guance(n):
    """Le guance di costruisci.py, ma color crema e con la gota piccola: grigie e rosa sembravano un secondo paio di orecchie."""
    def piccola(c, H, poli, x, z, col, *a, **k):
        _decal(c, H, [(u * .62, v * .62) for u, v in poli], x, z, "guancia", *a, **k)
    try:
        C.decal = piccola
        c = C.guance(n)
    finally:
        C.decal = _decal
    c.mats = [C.mat("crema") if m.name == "perla_3" else m for m in c.mats]
    return c


def g_ghiro():
    q = 150
    A = C.ANCORE_GHIRO
    for p in C.POSE_GHIRO:
        gira = p in ("planata", "palla")
        V, L = (I4, "fronte") if gira else (VISTA, "notte")
        extra = {"coda": [*pro(A[p]["coda"].translation, V), {"planata": 0, "palla": 20, "seduto": 48, "gonfio": 62}[p]]}
        if vai("ghiro-" + p):
            scatta("ghiro-" + p, [(ghiro(p), I4)], q=q if p != "gonfio" else 130, luce=L, A=V, **extra)
        for o, nome in (("chiusi", "ghiro-planata-felice"), ("fieri", "ghiro-planata-fiero")):
            if p == "planata" and vai(nome):
                scatta(nome, [(ghiro(p, o), I4)], q=q, luce=L, A=V)
        for n in {"planata": (1, 2, 3), "seduto": (1, 2, 3), "gonfio": (3,)}.get(p, ()):
            nome = "guance-%s-%d" % (p, n)
            if vai(nome):                                # la testa fa da buco: muso e baffi restano davanti alle guance
                scatta(nome, [(guance(n), A[p]["testa"] @ (Sc(1.08, 1.08, 1.08) if p == "gonfio" else I4))], q=q, luce=L, A=V, buco=[(ghiro(p), I4)], spess=.018)
    for i, g in enumerate((0, 28, 58, 92)):
        scatta("coda-%d" % i, [(coda(g), I4)], q=q, luce="fronte", A=I4)


# ---------------------------------------------------------------------------
# QUELLO CHE CADE, I CUSCINI, LA TANA, LA LUNA
# ---------------------------------------------------------------------------
def g_cose():
    for n in C.CADENTI:
        if vai("cosa-" + n):
            scatta("cosa-" + n, [(C.COSE[n](), I4)], q=150, luce="fronte", A=Rx(8) if n in ("sedia", "teiera", "tazza", "ombrellone") else I4, spess=.022 if n == "riccio" else SP)
    c = C.ghianda()                                      # quella calda è d'oro tutta, cappuccio compreso
    oro = {"marrone": C.materiale("calda", "calda", rough=.25, metal=.2, emis=.35), "marrone_2": C.materiale("calda_2", "#E59A1E", rough=.3, metal=.2, emis=.2)}
    c.mats = [oro.get(m.name, luminoso("burro", .75) if m.name.startswith("oro") else m) for m in c.mats]
    scatta("cosa-calda", [(c, I4)], q=150, luce="fronte", A=I4)
    lucine = lambda: [[*pro((.90 * C._bordo_cuscino(t) * math.cos(t) * .985, -.28, .37 + .37 * C._bordo_cuscino(t) * math.sin(t) * .985))] for t in [2 * math.pi * (k + .5) / 16 for k in range(16)]]
    for i in range(3):
        scatta("cuscino-%d" % i, [(C.cuscino(i), I4)])
    c = C.cuscino(0, True)                               # il filo di lucine, da posare sopra al cuscino di chi è il giù
    n0 = next(i for i, m in enumerate(c.m) if c.mats[m].name == "oro")
    f = Costruttore()
    for i in range(n0, len(c.f)):
        o = len(f.v)
        f.v += [c.v[k] for k in c.f[i]]
        f.f.append([o + k for k in range(len(c.f[i]))])
        f.m.append(c.m[i]), f.bordo.append(False), f.liscio.append(c.liscio[i])
    f.mats = c.mats
    base = C.cuscino(0)
    scatta("lucine", [(f, I4)], spess=0, buco=[(base, I4)], lampade=lucine())
    c = C.cuscino(0)                                     # il bersaglio: chiaro, con il bordo spesso e pieno; il bottone lo copre un biscotto
    c.mats = [C.materiale("vivo", "cuscino_vivo", rough=.5, emis=.22) if m.name == "lilla" else m for m in c.mats]
    scatta("cuscino-bersaglio", [(c, I4)], spess=.045, colore=C.materiale_contorno_render("bordo_chiaro", 1.0), bottone=pro((0, -.33, .37)))
    scatta("impronta", [(C.impronta(), I4)], q=170, spess=0)
    if vai("tana"):
        P = []
        for i in range(1, 40, 2):
            t = i / 40
            a, z = rad(-215 + 610 * t), .60 + .62 * t
            r = .445 + .035 * math.sin(t * math.pi) - .02 * t + .040 + .025
            if math.sin(a) < -.12:
                P.append([*pro((r * math.cos(a), r * math.sin(a), z - .035 - .72), I4), (i // 2) % 4])
        scatta("tana", [(C.tana(), T((0, 0, -.72)))], q=150, A=Rx(9), lampade=P, porta=pro((-.125, -.46, .650 - .72), Rx(9)), finestra=pro((.165, -.45, .915 - .72), Rx(9)))
    for f in C.FACCE_LUNA:
        scatta("luna-" + f, [(C.luna(f), I4)], q=150, A=I4)


# ---------------------------------------------------------------------------
# IL LUNA PARK LONTANO: pezzi appesi nel buio, storti ciascuno a modo suo (in questo cielo non c'è un sotto)
# ---------------------------------------------------------------------------
def nuvoletta(c, k=1.0):
    for x, z, r in ((-.62, -.02, .34), (-.22, .08, .44), (.28, .04, .42), (.68, -.05, .30)):
        E(c, x * k, .12, z * k, r * k, r * k * .5, r * k * .62, "lontano", seg=18, an=12, cont=False)


def ruota():
    c = Costruttore()
    R, z0, lam = 1.0, 1.42, []
    for r in (R, R * .80):
        c.aggiungi(*C.toro(r, .022, 40, 5), C.mat("lontano_2"), M=T((0, 0, z0)), contorno=False, liscio=True)
    for k in range(10):
        a = 2 * math.pi * k / 10
        p = Vector((R * math.cos(a), 0, z0 + R * math.sin(a)))
        Tu(c, [(0, 0, z0), p], .014, "lontano_2", 4, cont=False)
        To(c, [(-.17, 0), (-.16, .085), (-.06, .105)], 10, "lontano_2" if k % 2 else "lontano_3", M=T(p), cont=False)
        To(c, [(.0, .12), (.07, 0)], 10, "lontano", M=T(p), cont=False)
        lam.append([*pro(p, I4), k % 3])
    for s in (-1, 1):
        Tu(c, [(0, -.05, z0), (s * .52, -.05, .1)], .030, "lontano_2", 6, cont=False)
    nuvoletta(c, 1.0)
    return c, lam


def tendone():
    c = Costruttore()
    n = 18
    for z0, r0, z1, r1 in ((.12, .62, .62, .66), (.62, .78, 1.22, .0)):
        v = [(r0 * math.cos(2 * math.pi * k / n), .5 * r0 * math.sin(2 * math.pi * k / n), z0) for k in range(n)] + [(r1 * math.cos(2 * math.pi * k / n), .5 * r1 * math.sin(2 * math.pi * k / n), z1) for k in range(n)]
        for j, m in enumerate(("lontano_2", "lontano_3")):
            c.aggiungi(v, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n) if k // 1 % 2 == j], C.mat(m), contorno=False)
    Tu(c, [(0, 0, 1.18), (0, 0, 1.48)], .018, "lontano_2", 5, cont=False)
    lastra(c, [(0, 1.46), (.24, 1.39), (0, 1.32)], 0, .01, "lontano_2")
    nuvoletta(c, .95)
    return c, [[*pro((.78 * math.cos(rad(a)), -.39 * abs(math.sin(rad(a))), .60), I4), i % 3] for i, a in enumerate((180, 150, 120, 90, 60, 30, 0))]


def giostra():
    c = Costruttore()
    To(c, [(.10, .70), (.20, .70)], 20, "lontano_2", M=Sc(1, .5, 1), cont=False)
    To(c, [(.86, .74), (.96, .74), (1.24, 0)], 20, "lontano_2", M=Sc(1, .5, 1), cont=False)
    for i, x in enumerate((-.55, -.2, .2, .55)):
        Tu(c, [(x, -.1, .2), (x, -.1, .9)], .016, "lontano_2", 5, cont=False)
        z = .44 + .12 * (i % 2)
        E(c, x, -.12, z, .15, .06, .085, "lontano_3" if i % 2 else "lontano_2", seg=10, an=7, cont=False)
        E(c, x + .15, -.12, z + .11, .060, .045, .075, "lontano_3" if i % 2 else "lontano_2", seg=8, an=6, cont=False, R=Ry(30))
    nuvoletta(c, .95)
    return c, [[*pro((x, -.35, .90), I4), i % 3] for i, x in enumerate((-.66, -.40, -.13, .13, .40, .66))]


def festone():
    """Un filo di lampadine lungo due unità e mezzo, appeso ai capi; l'ancora è il capo di sinistra."""
    c, n, lam = Costruttore(), 20, []
    P = [Vector((2.5 * i / n, 0, -.50 * math.sin(math.pi * i / n) ** .9)) for i in range(n + 1)]
    Tu(c, P, .013, "filo", 4, cont=False)
    for j, i in enumerate(range(2, n, 2)):
        p = P[i]
        Tu(c, [p + Vector((0, 0, .01)), p - Vector((0, 0, .06))], .020, "filo", 6, cont=False)
        C._lampadina(c, p - Vector((0, 0, .115)), .052, ("oro", "confetto", "celeste", "burro", "smeraldo")[j % 5])
        lam.append([*pro(p - Vector((0, 0, .115)), I4), j % 5])
    return c, lam


def g_cielo():
    for n, f in (("ruota", ruota), ("tendone", tendone), ("giostra", giostra)):
        if vai("lontano-" + n):
            c, lam = f()
            scatta("lontano-" + n, [(c, I4)], q=100, A=Rx(4), spess=0, lampade=lam)
    c, lam = festone()
    scatta("festone", [(c, I4)], q=110, A=I4, lampade=lam, spess=.018)


# ---------------------------------------------------------------------------
# I QUATTORDICI REGALI: due per amico, appoggiati sulla mensola (origine alla base)
# ---------------------------------------------------------------------------
def regalo(k, j):
    c = Costruttore()
    if k == "orsa" and j == 0:                           # coperta a righe, piegata
        for i, (z, w) in enumerate(((.07, .94), (.20, .90), (.33, .92))):
            for s in range(7):
                x = -w / 2 + w * (s + .5) / 7
                B(c, x, 0, z, w / 7 + .004, .46, .135, "corallo" if s % 2 else "crema", .03, cont=False)
            B(c, 0, .01, z, w - .01, .45, .134, "crema", .05)
        E(c, 0, -.20, .33, .10, .03, .05, "oro", seg=9, an=6)
    elif k == "orsa":                                    # la seconda cuffia, rosa
        To(c, [(.0, .30), (.05, .33), (.11, .33), (.14, .29)], 16, "crema")
        morbido(c, [(0, 0, .12), (.02, .0, .30), (.14, -.02, .44), (.33, -.05, .40), (.42, -.10, .22)], [.27, .22, .15, .09, .05], ["confetto", "crema"], .92, 12, 3, 2)
        E(c, .445, -.12, .13, .085, .085, .085, "crema", seg=9, an=7)
    elif k == "oca" and j == 0:                          # il fiocco giallo
        for s in (-1, 1):
            E(c, s * .25, 0, .30, .235, .09, .165, "oro", seg=12, an=8, R=Ry(-s * 18))
            E(c, s * .24, -.07, .30, .12, .04, .07, C.materiale("oro_s", "#D9921F"), seg=9, an=7, R=Ry(-s * 18), cont=False)
            Tu(c, [(s * .04, -.02, .26), (s * .16, -.06, .03)], [.05, .085], "oro", 6)
        E(c, 0, -.05, .30, .09, .08, .095, "becco", seg=9, an=7)
    elif k == "oca":                                     # l'uovo dipinto nel portauovo
        To(c, [(0, .20), (.04, .20), (.09, .07), (.15, .08), (.24, .20), (.25, .17)], 14, "celeste")
        To(c, [(.14, 0), (.16, .10), (.25, .20), (.38, .235), (.52, .20), (.64, .12), (.70, .05), (.715, 0)], 18, luminoso("perlato", .1))
        H = ("sfera", 0, 0, .40, .237, .237, .32)
        for z, col in ((.33, "confetto"), (.55, "smeraldo")):
            tratto(c, H, [(-.20 + .05 * i, z + (.028 if i % 2 else -.028)) for i in range(9)], .020, col, h=.006)
        for x in (-.11, 0, .11):
            decal(c, H, ellisse(.028, .030, 9), x, .44, "oro", h=.010)
    elif k == "tricheco" and j == 0:                     # la conchiglia che russa
        n, v = 7, []
        for i in range(n):
            a = rad(-66 + 132 * i / (n - 1))
            Tu(c, [(0, -.02, .08), (.22 * math.sin(a), -.07, .08 + .24 * math.cos(a)), (.40 * math.sin(a), -.02, .08 + .46 * math.cos(a))], [.05, .085, .082], "elefantina_2" if i % 2 else "crema", 8)
        E(c, 0, -.05, .07, .14, .08, .07, "confetto", seg=10, an=7)
        for s in (-1, 1):
            tratto(c, ("piano", -.155), arco(s * .085, .27, .045, .03, 195, 345), .014)
        decal(c, ("piano", -.150), ellisse(.022, .020, 8), 0, .185, "bocca", h=.006)
    elif k == "tricheco":                                # il secchiello per la pioggia
        To(c, [(0, 0), (0, .20), (.40, .28), (.43, .30), (.46, .30), (.46, .26), (.40, .24)], 18, "celeste")
        To(c, [(.40, .25), (.41, 0)], 16, "tricheco", cont=False)
        To(c, [(.13, .222), (.20, .238)], 18, "corallo", cont=False)
        Tu(c, [(.29 * math.cos(rad(a)), -.04, .45 + .26 * math.sin(rad(a))) for a in range(0, 181, 20)], .020, "crema", 6)
        E(c, .0, -.235, .30, .05, .02, .065, "celeste", seg=9, an=7)
    elif k == "colibri" and j == 0:                      # la piuma verde in una boccetta
        To(c, [(0, .15), (.04, .17), (.14, .15), (.18, .07), (.24, .07), (.25, .09), (.27, .09)], 14, "celeste")
        for s in (-1, 1):
            E(c, s * .055 + .05, 0, .60, .085, .022, .27, "colibri" if s < 0 else "colibri_2", seg=10, an=9, R=Ry(8 + s * 5))
        Tu(c, [(0, -.03, .22), (.03, -.035, .55), (.09, -.03, .88)], [.018, .014, .006], "crema", 5)
    elif k == "colibri":                                 # il gambo del fiore che frulla: i petali sono a parte
        To(c, [(0, .15), (.16, .19), (.20, .20), (.20, .16)], 14, "confetto")
        Tu(c, [(0, 0, .15), (.02, 0, .40), (0, 0, .62)], .022, "foglia_2", 6)
        E(c, .10, 0, .34, .10, .03, .045, "foglia", seg=8, an=6, R=Ry(-28))
    elif k == "cammello" and j == 0:                     # il tappeto arrotolato
        for x in range(9):
            To(c, [(-.055, .17), (.055, .17)], 14, ("corallo", "oro", "crema")[x % 3], M=T((-.40 + .10 * x, 0, .17)) @ Ry(90), cont=False)
        To(c, [(-.45, 0), (-.45, .168), (.45, .168), (.45, 0)], 14, "corallo", M=T((0, 0, .17)) @ Ry(90))
        for s in (-1, 1):
            for k_ in range(4):
                Tu(c, [(s * .44, -.10 + .06 * k_, .10), (s * .53, -.12 + .06 * k_, .04)], .014, "crema", 4)
        B(c, .06, -.17, .05, .70, .16, .035, "corallo", .01)
        B(c, .06, -.19, .055, .62, .10, .035, "oro", .01, cont=False)
    elif k == "cammello":                                # la sabbiera col castello
        B(c, 0, 0, .09, .96, .50, .17, "legno_chiaro_2", .03)
        B(c, 0, 0, .15, .84, .40, .08, "sabbia", .02, cont=False)
        for x, h in ((-.20, .26), (.05, .36)):
            To(c, [(.17, .13), (.17 + h * .8, .10), (.17 + h * .8, .12), (.17 + h, .11), (.17 + h, 0)], 10, "sabbia", M=T((x, 0, 0)))
        Tu(c, [(.05, 0, .50), (.05, 0, .74)], .012, "legno_2", 5)
        lastra(c, [(.05, .74), (.20, .68), (.05, .62)], 0, .01, "corallo", cont=True)
        Tu(c, [(.30, -.05, .16), (.38, -.10, .46)], .026, "celeste", 6)
        E(c, .39, -.10, .50, .07, .03, .05, "celeste", seg=9, an=6)
    elif k == "pitone" and j == 0:                       # il calzino lunghissimo, con le onde
        P = [(-.44, 0, .62), (-.43, 0, .30), (-.34, 0, .12), (-.18, -.02, .16), (-.10, -.03, .36), (.04, -.03, .44), (.16, -.03, .30), (.20, -.03, .13), (.36, -.03, .11), (.46, -.03, .15)]
        morbido(c, P, [.105] * 7 + [.11, .115, .09], ["pitone", "crema", "corallo"], .8, 10, 4, 2)
        To(c, [(-.04, .125), (.06, .125)], 12, "crema", M=T((-.44, 0, .68)))
    elif k == "pitone":                                  # il gomitolo lime
        E(c, 0, 0, .30, .30, .28, .30, "pitone", seg=18, an=12)
        H = ("sfera", 0, 0, .30, .30, .28, .30)
        for g, n_ in ((20, 5), (-50, 4)):
            for i in range(n_):
                d = (i - (n_ - 1) / 2) * .085
                l = math.sqrt(max(.01, .24 ** 2 - d * d))
                ca, sa = math.cos(rad(g)), math.sin(rad(g))
                tratto(c, H, [(u * ca - (d + .03 * (1 - (u / l) ** 2)) * sa, .30 + u * sa + (d + .03 * (1 - (u / l) ** 2)) * ca) for u in [l * (t / 4 - 1) for t in range(9)]], .012, "pitone_3" if i % 2 else "pitone_2", h=.004)
        Tu(c, [(.22, -.10, .10), (.36, -.14, .03), (.50, -.14, .04), (.52, -.14, .12)], .020, "pitone", 6)
    elif k == "elefantina" and j == 0:                   # la margherita nel vaso
        To(c, [(0, .15), (.24, .21), (.25, .24), (.31, .24), (.31, .18)], 14, "corallo")
        Tu(c, [(0, 0, .28), (.03, 0, .46), (0, -.02, .64)], .024, "foglia_2", 6)
        E(c, -.11, 0, .42, .11, .03, .05, "foglia", seg=8, an=6, R=Ry(28))
        for i in range(8):
            a = rad(45 * i)
            E(c, .145 * math.cos(a), -.05, .70 + .145 * math.sin(a), .095, .035, .065, "crema", seg=9, an=6, R=Ry(-45 * i))
        E(c, 0, -.08, .70, .085, .05, .085, "oro", seg=10, an=7)
    else:                                                # il fazzoletto enorme, steso ad asciugare fra due paletti
        for x in (-.52, .52):
            Tu(c, [(x, .04, 0), (x, .04, .84)], .030, "legno_chiaro", 6)
            E(c, x, .04, .86, .045, .045, .045, "oro", seg=8, an=6)
        orlo = [(.48 - .96 * i / 24, .13 + .045 * math.cos(i * math.pi / 3)) for i in range(25)]
        su = [(-.48 + .96 * i / 8, .78 - .07 * math.sin(math.pi * i / 8)) for i in range(9)]
        lastra(c, orlo + su, 0, .03, "crema", cont=True)
        lastra(c, [(x * .86, z + .07) for x, z in orlo] + [(x * .86, z - .07) for x, z in su], -.012, .02, "confetto")
        for i, (x, z) in enumerate(((-.28, .56), (0, .60), (.28, .56), (-.14, .42), (.14, .42), (-.28, .30), (0, .28), (.28, .30))):
            lastra(c, ellisse(.045, .045, 11, x=x, z=z), -.024, .015, "crema")
        for x in (-.46, .46):
            B(c, x, -.03, .78, .045, .05, .11, "celeste", .01)
    return c


def petali():
    c = Costruttore()
    for i in range(5):
        a = 72 * i
        E(c, 0, 0, .15, .085, .03, .13, ("oro", "confetto", "celeste", "burro", "corallo")[i], seg=9, an=7, M=Ry(a) @ Rz(25))
    E(c, 0, -.04, 0, .07, .04, .07, "crema", seg=9, an=7)
    return c


def g_regali():
    for k in C.NOMI:
        for j in (0, 1):
            n = "regalo-%s-%d" % (k, j + 1)
            if vai(n):
                scatta(n, [(regalo(k, j), I4)], q=118, luce="casa")
    scatta("petali", [(petali(), I4)], q=118, luce="fronte", A=I4)


# ---------------------------------------------------------------------------
# DENTRO LA TANA: una nicchia per amico, più la finestra. Misure in punti del canvas (100 per unità)
# ---------------------------------------------------------------------------
CASA = {"v": dict(w=360, h=640, nw=152, nh=102, nicchie=[(97 + 166 * (i % 2), 160 + 114 * (i // 2)) for i in range(8)], terra=520),
        "o": dict(w=640, h=360, nw=138, nh=98, nicchie=[(91 + 152.6 * (i % 4), 146 + 112 * (i // 4)) for i in range(8)], terra=276)}


def nicchia(c, w, h, finestra=False):
    """Un vano ad arco scavato nel legno: origine in mezzo alla mensola, davanti alla parete."""
    n, r = 9, .30
    P = [(-w / 2, 0), (w / 2, 0)] + arco(w / 2 - r, h - r, r, r, 0, 90, n) + arco(-w / 2 + r, h - r, r, r, 90, 180, n)
    f, k = .30, len(P)
    col = "notte" if finestra else "nicchia"
    c.aggiungi([(x, f, z) for x, z in P], [list(range(k))], C.mat(col) if not finestra else C._smalto("notte_vetro", "notte"), contorno=False)
    c.aggiungi([(x, 0, z) for x, z in P] + [(x, f, z) for x, z in P], [[(i + 1) % k, i, k + i, k + (i + 1) % k] for i in range(k)], C.mat("parete_3"), contorno=False)
    Tu(c, [(x, -.02, z) for x, z in P[1:] + P[:1]], .042, "mensola", 8, cont=True)
    if finestra:
        Tu(c, [(0, 0, 0), (0, 0, h)], .026, "mensola", 6)
        Tu(c, [(-w / 2, 0, h * .5), (w / 2, 0, h * .5)], .026, "mensola", 6)
    B(c, 0, -.10, -.035, w + .12, .36, .085, "mensola", .025)
    return P


def g_casa():
    for o, D in CASA.items():
        nome = "casa-" + o
        if not vai(nome):
            continue
        C.svuota_scena()
        luci("casa")
        w, h, k = D["w"] / 100, D["h"] / 100, 100
        X, Z = (lambda x: (x - D["w"] / 2) / k), (lambda y: (D["h"] / 2 - y) / k)
        c = Costruttore()
        # parete a doghe con i buchi delle nicchie: strisce verticali spezzate dove c'è un vano
        nw, nh = D["nw"] / k, D["nh"] / k
        vani = [(X(x) - nw / 2, X(x) + nw / 2, Z(y), Z(y) + nh) for x, y in D["nicchie"]]
        passo = .2
        xs = sorted({round(-w / 2 - .4 + passo * i, 3) for i in range(int((w + .8) / passo) + 1)} | {v for a in vani for v in a[:2]})
        for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
            if x1 - x0 < .01:
                continue
            m = (x0 + x1) / 2
            col = ("parete", "parete_2")[int((m + 9) / passo) % 2]
            buchi = sorted([(a[2], a[3]) for a in vani if a[0] < m < a[1]])
            z = Z(D["terra"]) - .05
            for a, b in buchi + [(h / 2 + .4, 0)]:
                if a > z:
                    B(c, m, .06, (z + a) / 2, x1 - x0 + .002, .10, a - z, col, .004, cont=False)
                z = b
        for (x0, x1, z0, z1), i in zip(vani, range(8)):   # angoli tondi dei vani
            r = .30
            for s, cx in ((1, x1 - r), (-1, x0 + r)):
                P = [(cx + s * r, z1 - r), (cx + s * r, z1 + .002), (cx, z1 + .002)] + [(cx + s * r * math.cos(rad(a)), z1 - r + r * math.sin(rad(a))) for a in (80, 65, 50, 35, 20, 8)]
                lastra(c, P, .012, .09, "parete")
        for (x, y), i in zip(D["nicchie"], range(8)):
            n = Costruttore()
            nicchia(n, nw, nh, i == 7)
            C.oggetto(C.pronto(n, .012).mesh("n"), T((X(x), 0, Z(y))))
        # pavimento: assi viste un po' dall'alto, e il letto di foglie
        z0 = Z(D["terra"])
        n = 5 if o == "v" else 4
        for i in range(n):
            B(c, 0, -.15 - .03 * i, z0 - .13 - (h / 2 + z0) * i / (n - .4), w + 1, .2, (h / 2 + z0) / (n - .4) - .018, ("assito", "assito_2")[i % 2], .02, cont=False)
        C.oggetto(c.mesh("parete"))
        t = Costruttore()                                 # tappeto tondo
        bx, bz = (0, Z(584)) if o == "v" else (0, Z(324))
        for j, (r, col) in enumerate(((1.28, "melanzana"), (1.14, "lilla_scuro"), (.92, "melanzana"), (.78, "lilla"))):
            lastra(t, ellisse(r, r * .27, 40), -.60 - .02 * j, .01, col, cont=j == 0)
        C.oggetto(C.pronto(t, .014).mesh("t"), T((bx, 0, bz)))
        # lucine in alto
        L, lam = Costruttore(), []
        m = 24 if o == "v" else 36
        P = [Vector((-w / 2 - .1 + (w + .2) * i / m, -.25, h / 2 - .06 - .17 * abs(math.sin(math.pi * i / 12)))) for i in range(m + 1)]
        Tu(L, P, .012, "filo", 4, cont=False)
        for i in range(2, m, 2):
            C._lampadina(L, P[i] - Vector((0, 0, .07)), .042, ("oro", "confetto", "celeste", "burro")[(i // 2) % 4])
            lam.append([round(P[i].x * k + D["w"] / 2, 1), round(D["h"] / 2 - (P[i].z - .07) * k, 1), (i // 2) % 4])
        C.oggetto(C.pronto(L, .012).mesh("l")).visible_shadow = False
        q = 180
        rx, rz = inquadra(-w / 2, w / 2, -h / 2, h / 2, q)
        META[nome] = {"q": q, "ancora": [0, 0], "intera": 1, "nicchie": [[round(a, 1), round(b - 7, 1)] for a, b in D["nicchie"]], "nw": D["nw"], "nh": D["nh"], "tappeto": [D["w"] / 2, 584 if o == "v" else 324], "lampade": lam}
        bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
        bpy.ops.render.render(write_still=True)
        print("  %-30s %4dx%-4d" % (nome, rx, rz), flush=True)


GRUPPI = {"corpi": g_corpi, "teste1": g_teste(C.NOMI[:3]), "teste2": g_teste(C.NOMI[3:]), "ghiro": g_ghiro, "cose": g_cose, "cielo": g_cielo, "regali": g_regali, "casa": g_casa}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        META.clear()
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(os.path.join(USCITA, "meta-%s%s.json" % (g, "-" + FILTRO if FILTRO else "")), "w"))


if __name__ == "__main__":
    principale()
