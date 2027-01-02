# -*- coding: utf-8 -*-
"""
I Buchi non si Tappano - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py buchi posti           # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py posti:botte           # solo gli sprite del gruppo il cui nome contiene «botte»

Riusa costruisci.py (stessi modelli) e scrive in .prove/navebuca-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per
sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è quella del gioco: di fronte come una casa di bambola, da -Y, alzata di 11 gradi.
«q» = pixel per unità del modello; «k» = quanto è grande nel gioco (punti del canvas = unità * 100 * k, in verticale).
L'ancora dei posti di bordo è il punto dove si attacca il buco (FORO): lo sprite si disegna proprio sul centro che dà il
motore, e i piedi cadono da soli sul ponte. Gli occhi aperti sono senza pupille: le mette il canvas ("occhi": x, y, rx, ry).
"""
import json
import math
import os
import random
import sys
import bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
import costruisci as C                                   # noqa: E402
from costruisci import T, Sc, Rx, Ry, Rz, I4, Costruttore, Vector, E, Tu, B, To, toro, pannello, decal, tratto, stoffa, ellisse, arco, rad, mat, sup, braccio   # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "navebuca-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "36"))
FILI = int(os.environ.get("FILI", "0"))
META, FILTRO = {}, ""
VISTA = Rx(C.INCLINA)
CO, SE = math.cos(rad(C.INCLINA)), math.sin(rad(C.INCLINA))
FITTO = 250                                              # pixel per unità quando k = 1: 2,5 per punto
C.COL.update({"roccia_ch": "#A9B8B3", "pozza": "#0E4A4A"})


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


def luci(tipo="giorno"):
    sc = bpy.context.scene
    if tipo == "piano":                                  # quello che gira o si specchia: luce quasi di fronte
        C.mondo(sc, "#E4EEF2", .78)
        C.luce("principale", 1.7, "#FFF4E2", direzione=(.10, 1.0, -.25), ang=14)
    else:                                                # le stesse di scena.png
        C.mondo(sc, "#D6ECEE", .66)
        C._luci(.95)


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


VISTI = []                                               # gli occhi aperti trovati costruendo l'ultimo modello


def occhi(c, H, x, z, d, k, tipo, M=I4, pelle="pelle_1", guarda=(0, 0)):
    """Come C.occhi, ma quelli aperti restano bianchi: la pupilla la mette il canvas, che così fa seguire il buco."""
    if tipo not in ("aperti", "stupiti", "cattivi"):
        return _occhi(c, H, x, z, d, k, tipo, M, pelle, guarda)
    g = {"stupiti": 1.25}.get(tipo, 1.0)
    for s in (-1, 1):
        ex = x + s * d
        decal(c, H, ellisse(.040 * k * g, .050 * k * g, 14), ex, z, "bianco", .008, M=M)
        VISTI.append((M @ Vector(sup(H, ex, z, .012)), .040 * k * g, .050 * k * g, .62 if tipo == "stupiti" else .80))
        if tipo == "cattivi":
            tratto(c, H, [(ex + s * .058 * k, z + .088 * k), (ex - s * .040 * k, z + .042 * k)], .015 * k, h=.020, M=M)


_occhi, C.occhi = C.occhi, occhi
_trasforma, _appoggia = Costruttore.trasforma, Costruttore.appoggia


def trasforma(self, M):                                  # se il modello si sposta, si spostano anche i suoi occhi
    VISTI[:] = [(M @ p, a, b, k) for p, a, b, k in VISTI]
    return _trasforma(self, M)


def appoggia(self, dz=None):
    z = self.zmin() if dz is None else dz
    VISTI[:] = [(p - Vector((0, 0, z)), a, b, k) for p, a, b, k in VISTI]
    return _appoggia(self, z)


Costruttore.trasforma, Costruttore.appoggia = trasforma, appoggia


def scatta(nome, cc, k=1.0, fitto=FITTO, luce="giorno", spess=.013, A=VISTA, ancora=(0, 0, 0), taglia=None, q=None, **extra):
    """cc = [(Costruttore, matrice)]. k = misura nel gioco, ancora = punto del modello che finisce nel punto dato al canvas."""
    if FILTRO not in nome:
        VISTI.clear()
        return
    C.svuota_scena()
    luci(luce)
    q = q or round(fitto * k)
    vv = []
    for c, M in cc:
        if spess and not getattr(c, "contornato", False):
            c.contorna(spess / k ** .5)
            c.contornato = True
        C.oggetto(c.mesh(nome), A @ M)
        vv += [A @ M @ Vector(c.v[i]) for i in {i for f in c.f for i in f}]
    m = 2.5 / q
    x0, x1, z0, z1 = taglia or (min(p.x for p in vv) - m, max(p.x for p in vv) + m, min(p.z for p in vv) - m, max(p.z for p in vv) + m)
    rx, rz = inquadra(x0, x1, z0, z1, q)
    ax, az = pro(ancora, A)
    if VISTI:
        extra["occhi"] = [[round(a - b, 4) for a, b in zip(pro(p, A), (ax, az))] + [round(rx_, 4), round(rz_, 4), kp] for p, rx_, rz_, kp in VISTI]
        VISTI.clear()
    META[nome] = {"q": q, "k": k, "ancora": [round((ax - x0) * q, 2), round((z1 - az) * q, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-30s %4dx%-4d" % (nome, rx, rz), flush=True)


def vai(nome):
    C._BLOCCHI[0] = 0
    VISTI.clear()
    return FILTRO in nome


def senza(c, *nomi):
    """Toglie da un modello le facce fatte con certi materiali."""
    via = {i for i, m in enumerate(c.mats) if m.name in nomi}
    t = [(f, m, b) for f, m, b in zip(c.f, c.m, c.bordo) if m not in via]
    c.f, c.m, c.bordo = [list(v) for v in zip(*t)]
    return c


# ---------------------------------------------------------------------------
# LA NAVE, una per verso
# ---------------------------------------------------------------------------
# lo scafo di costruisci.py, più panciuto in basso (il formaggio sta vicino alla murata) e, in orizzontale, con poppa e prua più
# basse: lì accanto passa la gente
PROFILI = {
    "v": [(-1.60, 2.92), (-1.69, 2.55), (-1.71, 2.14), (-1.71, 1.60), (-1.69, 1.05), (-1.61, .55), (-1.38, .17), (-.85, .02), (0, 0), (.85, .02), (1.38, .17), (1.61, .55), (1.69, 1.05), (1.71, 1.60), (1.71, 2.14), (1.67, 2.55), (1.57, 2.80)],
    "o": [(-2.66, 2.30), (-2.69, 2.05), (-2.68, 1.78), (-2.65, 1.34), (-2.55, .88), (-2.33, .44), (-1.84, .11), (-.95, .01), (0, 0), (.95, .01), (1.84, .11), (2.33, .44), (2.55, .88), (2.65, 1.34), (2.68, 1.78), (2.69, 2.05), (2.64, 2.24)]}
CHIGLIA = {"v": (180, 553), "o": (320, 343)}             # dove sta nel gioco l'origine della nave (sotto la chiglia)
VERSO = {"v": "verticale", "o": "orizzontale"}
# l'interno sta un passo indietro: legni meno accesi di quelli dei posti, ogni ponte col suo colore
CALMI = {"miele": "#D9B88C", "miele_2": "#D3B083", "miele_3": "#DEC097", "stiva_1": "#93AFA0", "stiva_2": "#8CA899", "stiva_3": "#9AB6A7", "costola": "#86917C", "ponte_1": "#EFD9B4", "ponte_2": "#E8CFA6", "noce_3": "#A97C58"}


def profilo(o, z0, z1):
    """Il contorno di dentro dello scafo fra due quote, in punti del canvas."""
    P = [p for p in C.profilo_nave(VERSO[o], True) if z0 <= p[1] <= z1]
    a, b = C.largo(VERSO[o], z1)
    cx, cy = CHIGLIA[o]
    return [[round(cx + x * 100, 1), round(cy - z * CO * 100, 1)] for x, z in [(a, z1)] + P + [(b, z1)]]


def nome_mat(v, m):
    m = v.mats[m]
    return getattr(m, "name", str(m)).split(".")[0]


def g_nave():
    C.COL.update(CALMI)
    C._scaletta = lambda *a, **k: None
    _fin = C._finestrella
    C._finestrella = lambda c, x, *a: None if abs(x) < .1 else _fin(c, x, *a)      # quella dietro all'albero non si vede
    for o, verso in VERSO.items():
        if not vai("nave-" + o):
            continue
        C._PROFILO[verso] = PROFILI[o]
        C.MASSIMO[verso] = -3                            # la riga rossa la disegna il canvas, sempre davanti a tutto
        C.ALBERO[verso] = (0, 4.06 if o == "v" else 2.90)
        C.svuota_scena()
        luci()
        C.luci_nave(verso, VISTA, 1.05)
        for v in (C.nave(verso),):
            if o == "o":                                 # senza lanterna e ricciolo: lì accanto passa la gente
                lim = min(PROFILI[o][0][1], PROFILI[o][-1][1]) + .035
                t = [(f, m, b) for f, m, b in zip(v.f, v.m, v.bordo) if not (all(v.v[i][2] > lim - .16 and abs(v.v[i][0]) > 2.2 for i in f) and nome_mat(v, m) in ("ottone", "sole_acceso"))]
                v.f, v.m, v.bordo = [list(q) for q in zip(*t)]
            C.pronto(v, .014)
            C.oggetto(v.mesh("nave"), VISTA)
        L = {"v": (-1.80, 1.80, -.12, 4.16), "o": (-2.80, 2.80, -.12, 3.06)}[o]
        q = 250 if o == "v" else 240
        rx, rz = inquadra(*L, q)
        zs, zm, zc, zf = C.PIANI[verso]
        META["nave-" + o] = {"q": q, "k": 1, "ancora": [round(-L[0] * q, 2), round(L[3] * q, 2)], "chiglia": CHIGLIA[o],
                             "stiva": profilo(o, zs - .01, zm - .09), "ponti": [round(CHIGLIA[o][1] - z * CO * 100, 1) for z in (zs, zm, zc)]}
        bpy.context.scene.render.filepath = os.path.join(USCITA, "nave-%s.png" % o)
        bpy.ops.render.render(write_still=True)
        print("  nave-%s %dx%d" % (o, rx, rz), flush=True)


# ---------------------------------------------------------------------------
# I BUCHI: orlo-<bordo>-<p|g>. Il nero largo 28 punti (p) e 40 (g)
# ---------------------------------------------------------------------------
def orlo(misura, bordo):
    if bordo not in ("formaggio", "roccia"):
        return C.buco(misura, bordo)
    c, R, q, n = Costruttore(), C.RAGGIO[misura], .92, 28
    pannello(c, ellisse(R, R * q, n), 0, .030, "nero", cont=False)
    k = R / .175
    if bordo == "formaggio":                             # sottile: sulla forma ce ne stanno tre in fila
        c.aggiungi(*toro(R + .020 * k, .026 * k, n, 8, 1, q), mat("formaggio_3"), M=T((0, -.008, 0)))
    else:                                                # sassi
        rnd, m = random.Random(8), 11 if misura == "piccolo" else 14
        for i in range(m):
            a = 2 * math.pi * i / m
            r = rnd.uniform(.050, .066) * k ** .7
            E(c, (R + .034) * math.cos(a), -.012, (R + .034) * math.sin(a) * q, r, r * .7, r * .9, ("roccia_ch", "roccia_2", "roccia")[i % 3], seg=6, an=5, R=Ry(40 * i))
    return c


def g_buchi():
    for b in ("legno", "stoffa", "metallo", "nuvola", "acqua", "formaggio", "roccia", None):
        for m, k in (("piccolo", .80), ("grande", .667)):
            n = "orlo-%s-%s" % (b or "mano", m[0])
            if vai(n):
                scatta(n, [(orlo(m, b), I4)], k, 300, "piano", A=I4)


# ---------------------------------------------------------------------------
# I POSTI DI BORDO, pieni e vuoti. L'ancora è il punto dove si attacca il buco
# ---------------------------------------------------------------------------
POSTI = {"botte": .92, "giacca": .96, "pentolone": .94, "cannone": .88, "pavimento": .92, "vela": 1.0, "organetto": .88}


def g_posti():
    for n, k in POSTI.items():
        for s in ("pieno", "vuoto"):
            nome = "posto-%s-%s" % (n, s)
            if not vai(nome):
                continue
            c, M, f = C.posto(n, s), I4, C.FORO[n]
            if n == "vela":                              # più larga che alta: sopra passa la gente, sotto c'è il ponte
                M = Sc(.84, .80, .66)
                f = (0, -.35, .40)
            if n == "cannone" and s == "pieno":          # le palle di scorta più vicine alle ruote
                c.v = [(x - .07 if x > .33 else x, y, z) for x, y, z in c.v]
            if M != I4:
                c.trasforma(M)
            scatta(nome, [(c, I4)], k, ancora=f, piedi=round((pro(f)[1] - pro((0, .05, 0))[1]) * 100 * k, 1))
    for i in (1, 2):
        if vai("formaggio-%d" % i):
            c = C.formaggio(i)
            c.trasforma(Sc(1.10, 1, 1))
            scatta("formaggio-%d" % i, [(c, I4)], 1.04, ancora=(0, -.32, .25))
    if vai("cassa"):
        scatta("cassa", [(C.cassa("pieno"), I4)], .46)


# ---------------------------------------------------------------------------
# L'EQUIPAGGIO: corpo e testa a parte. L'ancora del corpo è fra i piedi, quella della testa è il collo
# ---------------------------------------------------------------------------
K_MAR, K_CAP = .84, .84
MAGLIA = ["avorio", "vetro"]


def corpo_marinaio(tipo, posa):
    """C.marinaio senza testa. posa = canta | conserte | pompa1 | pompa2. Ritorna il modello e dove sta il collo."""
    c, pelle = Costruttore(), C.PELLE[tipo]
    fase = {"pompa1": 1, "pompa2": 2}.get(posa)
    dz = -.045 if fase == 2 else 0
    for s in (-1, 1):
        ax = s * (.110 if fase else .080)
        Tu(c, [(ax, 0, .05), (ax * 1.15, -.02, .12 + dz / 2), (s * .070, 0, .22 + dz)], .055, "giacca", 7)
        E(c, ax, -.030, .038, .060, .088, .040, "noce_2", seg=8, an=6)
    M = T((0, 0, dz)) @ T((0, 0, .20)) @ (Ry(6 if fase == 1 else 14) if fase else I4) @ T((0, 0, -.20))
    To(c, [(.155, .115), (.18, .150), (.225, .155)], "giacca", 12, M @ Sc(1, .85, 1))
    To(c, [(.225, .152), (.262, .155), (.300, .152), (.338, .144), (.376, .130), (.414, .105), (.445, .07)], lambda j, i: MAGLIA[j % 2], 12, M @ Sc(1, .85, 1))
    To(c, [(.418, .105), (.440, .112), (.462, .085)], "lacca", 10, M)
    pannello(c, [(-.012, .43), (.045, .43), (.060, .345), (.022, .37), (-.012, .335)], -.105, .025, "lacca", M=M)
    pt = lambda p: tuple(M @ Vector(p))
    if posa == "canta":
        for s in (-1, 1):
            braccio(c, [(s * .115, 0, .39), (s * .22, -.05, .36), (s * .275, -.10, .46)], MAGLIA, pelle, .042, .050, 2)
    elif posa == "conserte":
        braccio(c, [(.115, 0, .39), (.20, -.07, .29), (.06, -.185, .30), (-.075, -.185, .315)], MAGLIA, pelle, .040, .046, 2)
        braccio(c, [(-.115, 0, .39), (-.20, -.07, .28), (-.06, -.225, .265), (.085, -.215, .275)], MAGLIA, pelle, .040, .046, 2)
    else:
        h = Vector(C.LEVA[fase]) + Vector((C.A_POMPA, 0, 0))
        braccio(c, [pt((.115, 0, .39)), (h.x - .11, -.03, (h.z + .36) / 2 - .03), (h.x + .015, h.y - .03, h.z + .01)], MAGLIA, pelle, .042, .050, 2)
        braccio(c, [pt((-.105, -.03, .39)), (.02, -.20, .36 + (.06 if fase == 1 else -.04)), (h.x - .055, h.y - .055, h.z - .01)], MAGLIA, pelle, .042, .050, 2)
    return c, pt((0, 0, .45))


def testa_marinaio(tipo, faccia):
    """calma | canta | muso | paura, con l'origine sul collo."""
    c, pelle = Costruttore(), C.PELLE[tipo]
    G = T((0, 0, .46)) @ (Ry(-4) @ Rx(-8) if faccia == "canta" else I4) @ T((0, 0, -.46))
    TH = ("sfera", 0, -.01, .600, .182, .168, .165)
    E(c, 0, -.01, .600, .182, .168, .165, pelle, seg=14, an=10, M=G)
    for s in (-1, 1):
        E(c, s * .178, .0, .590, .032, .024, .040, pelle, seg=7, an=5, M=G)
    E(c, 0, -.185, .580, .036, .034, .032, "guancia", seg=8, an=6, cont=False, M=G)
    C.guance(c, TH, 0, .548, .112, 1.05, M=G)
    z, k, o, b, bz, bk = {"calma": (.626, 1.05, "aperti", "sorriso", .512, 1.05), "canta": (.628, 1.05, "felici", "canto", .508, 1.25),
                          "muso": (.620, 1.0, "cattivi", "broncio", .512, 1.15), "paura": (.630, 1.05, "stupiti", "o", .505, 1.35)}[faccia]
    C.occhi(c, TH, 0, z, .076, k, o, G)
    C.bocca(c, TH, 0, bz, bk, b, G)
    C._berretto(c, tipo, G if faccia != "paura" else T((0, 0, .025)) @ G)
    return c


def corpo_capitana(posa):
    """C.capitana senza testa: comanda | monete | guance (mani sulle guance)."""
    c = Costruttore()
    for s in (-1, 1):
        Tu(c, [(s * .085, 0, .05), (s * .085, 0, .17)], .058, "avorio", 8)
        E(c, s * .095, -.035, .045, .070, .095, .045, "noce_2", seg=9, an=6)
    To(c, [(.12, .20), (.16, .245), (.27, .260), (.38, .230), (.47, .165), (.52, .10)], "giacca", 14, Sc(1, .88, 1))
    H = ("sfera", 0, 0, .29, .262, .232, .26)
    decal(c, H, [(-.055, -.13), (.055, -.13), (.075, .16), (0, .10), (-.075, .16)], 0, .33, "avorio", .012)
    for s in (-1, 1):
        for i in range(3):
            E(c, *sup(H, s * .085, .22 + .085 * i, .014), .017, .013, .017, "ottone", seg=7, an=5, cont=False)
        E(c, s * .165, 0, .475, .070, .070, .028, "ottone", seg=9, an=5)
    To(c, [(.49, .125), (.53, .130), (.545, .09)], "lacca", 12)
    m, p = ["giacca_2"], "pelle_1"
    if posa == "comanda":
        braccio(c, [(.18, -.02, .45), (.29, -.05, .44), (.37, -.07, .50)], m, p, .052, .055, polso="avorio")
        Tu(c, [(.38, -.075, .505), (.455, -.085, .55)], [.026, .021], p, 6)
        braccio(c, [(-.18, -.02, .45), (-.32, -.02, .36), (-.24, -.13, .26)], m, p, .052, .055, polso="avorio")
    elif posa == "guance":
        for s in (-1, 1):
            braccio(c, [(s * .18, -.02, .45), (s * .31, -.07, .42), (s * .275, -.16, .53), (s * .205, -.20, .60)], m, p, .048, .054, polso="avorio")
    else:
        braccio(c, [(-.18, -.02, .45), (-.30, -.10, .34), (-.17, -.25, .36)], m, p, .050, .055, polso="avorio")
        braccio(c, [(.18, -.02, .45), (.33, -.10, .40), (.23, -.24, .47)], m, p, .050, .055, polso="avorio")
        for i in range(5):
            To(c, [(0, .052), (.022, .052)], ("oro", "formaggio_2")[i % 2], 10, T((-.15 + .006 * (i % 2), -.265, .405 + .023 * i)))
        To(c, [(-.012, .052), (.012, .052)], "oro", 10, T((.185, -.285, .52)) @ Rz(-14) @ Rx(80))
    return c


def testa_capitana(faccia):
    """calma | felice | paura | muso, con l'origine sul collo."""
    c, M = Costruttore(), I4
    TH = ("sfera", 0, -.01, .69, .195, .180, .180)
    for x, y, z, rx, rz in ((0, .055, .69, .225, .19), (-.175, .02, .62, .085, .10), (.175, .02, .62, .085, .10), (-.195, .03, .53, .06, .065), (.195, .03, .53, .06, .065)):
        E(c, x, y, z, rx, rx * .8 if rx < .2 else .165, rz, "capelli" if abs(x) < .18 else "capelli_2", seg=8, an=6, M=M)
    E(c, 0, -.01, .69, .195, .180, .180, "pelle_1", seg=13, an=9, M=M)
    for s in (-1, 1):
        E(c, s * .19, -.02, .60, .020, .020, .024, "ottone", seg=7, an=5, cont=False, M=M)
    E(c, 0, -.195, .668, .034, .030, .030, "guancia", seg=8, an=6, cont=False, M=M)
    C.guance(c, TH, 0, .640, .115, 1.1, M=M)
    z, k, o, b, bz, bk = {"calma": (.714, 1.05, "aperti", "sorriso", .612, 1.1), "felice": (.710, 1.05, "felici", "aperta", .615, 1.05),
                          "paura": (.718, 1.05, "stupiti", "o", .598, 1.3), "muso": (.708, 1.05, "cattivi", "broncio", .606, 1.15)}[faccia]
    C.occhi(c, TH, 0, z, .079, k, o, M)
    C.bocca(c, TH, 0, bz, bk, b, M)
    C._feluca(c, .80, M=M @ T((0, -.035, .842)) @ (T((0, 0, .045)) @ Ry(-7) if faccia == "paura" else I4))
    return c


def g_gente():
    for t, pose in ((0, ("canta", "conserte")), (1, ("pompa1", "pompa2", "conserte", "canta")), (2, ("canta", "conserte"))):
        for p in pose:
            n = "corpo-m%d-%s" % (t, p)
            if vai(n):
                c, col = corpo_marinaio(t, p)
                scatta(n, [(c, I4)], K_MAR, collo=pro(col))
        for f in ("calma", "canta", "muso", "paura"):
            n = "testa-m%d-%s" % (t, f)
            if vai(n):
                scatta(n, [(testa_marinaio(t, f), I4)], K_MAR, ancora=(0, 0, .45))
    for p in ("comanda", "monete", "guance"):
        if vai("corpo-cap-" + p):
            scatta("corpo-cap-" + p, [(corpo_capitana(p), I4)], K_CAP, collo=pro((0, 0, .54)))
    for f in ("calma", "felice", "paura", "muso"):
        if vai("testa-cap-" + f):
            scatta("testa-cap-" + f, [(testa_capitana(f), I4)], K_CAP, ancora=(0, 0, .54))
    for i in (1, 2):
        if vai("pompa-%d" % i):
            scatta("pompa-%d" % i, [(C.pompa(i), I4)], K_MAR)


def g_bestie():
    for p in ("fermo", "becca"):
        if vai("picchio-" + p):
            scatta("picchio-" + p, [(C.picchio(p), I4)], .92)
    for i in (1, 2):
        if vai("topo-%d" % i):
            scatta("topo-%d" % i, [(C.topo(i), I4)], .86)
    if vai("gallina"):
        scatta("gallina", [(C.gallina(), I4)], .80)
    if vai("gabbiano"):
        scatta("gabbiano", [(C.gabbiano(), I4)], .60, ancora=(0, 0, .16))


# ---------------------------------------------------------------------------
# CHI PASSA. foro = dove si attacca il buco, rispetto all'ancora
# ---------------------------------------------------------------------------
def nuvola(faccia):
    """ferma = imbronciata; stupita = col buco (che disegna il canvas, come il raggio e i chicchi)."""
    b = C.buco
    C.buco = lambda *a: Costruttore()
    try:
        c = C.nuvola("nera", faccia == "stupita", .60)
    finally:
        C.buco = b
    return senza(c, "sole_velo", "oro_velo", "cielo")


def scoglio(sveglio):
    o, b = C.occhi, C.bocca
    if sveglio:
        C.occhi = lambda c, H, x, z, d, k, tipo, *a, **q: _occhi(c, H, x, z, d, k * 1.1, "felici", *a, **q)
        C.bocca = lambda *a, **q: None                   # al posto della bocca c'è la galleria
    try:
        return C.scoglio()
    finally:
        C.occhi, C.bocca = o, b


def gorgo():
    """Il fondo è verde abisso: il nero è solo dei buchi."""
    m = C.mat
    C.mat = lambda n: m("pozza" if n == "nero" else n)
    try:
        return C.gorgo()
    finally:
        C.mat = m


def centro(c):
    v = [VISTA @ Vector(p) for p in c.v]
    return (min(p.x for p in v) + max(p.x for p in v)) / 2, (min(p.z for p in v) + max(p.z for p in v)) / 2


def g_ospiti():
    for f in ("ferma", "stupita"):
        if vai("nuvola-" + f):
            scatta("nuvola-" + f, [(nuvola(f), I4)], .74, ancora=(0, 0, .38 if f == "ferma" else .60), foro=[0, -.04])
    for f, n in (("raffreddata", "ferma"), ("contenta", "contenta")):
        if vai("balena-" + n):
            s = [a - b for a, b in zip(pro(C.SFIATATOIO), pro((0, 0, .5)))]
            scatta("balena-" + n, [(C.balena(f), I4)], .54, 290, ancora=(0, 0, .5), foro=[round(v, 3) for v in s])
    for f, n in (("feroce", "ferma"), ("smemorato", "smemorata")):
        if vai("pirati-" + n):
            scatta("pirati-" + n, [(C.pirati(f), I4)], .62, ancora=(0, 0, .78), foro=[.30, -.53])
    if vai("mongolfiera"):
        scatta("mongolfiera", [(C.mongolfiera(), I4)], .60, ancora=(0, 0, .80), foro=[0, .10])
    for s in (0, 1):
        n = "scoglio-" + ("sveglio" if s else "ferma")
        if vai(n):
            scatta(n, [(scoglio(s), I4)], .84, ancora=(0, 0, .36), foro=[.02, -.20])
    if vai("gorgo"):
        scatta("gorgo", [(gorgo(), I4)], .62, ancora=(0, 0, .30))


# ---------------------------------------------------------------------------
# MARE, CIELO, ISOLE, SCENE
# ---------------------------------------------------------------------------
def nuvoletta():
    c = Costruttore()
    for dx, dz, r in ((-.24, 0, .13), (0, .05, .20), (.24, 0, .15), (.0, -.04, .16)):
        E(c, dx, 0, dz, r * 1.3, .05, r, "avorio", seg=12, an=8, cont=False)
    return c


def salvagente():
    """Il salvagente di questa nave è un buco: nero in mezzo, ciambella a righe attorno. Visto dall'alto, galleggia."""
    c = Costruttore()
    R, q = .30, .40
    pannello(c, ellisse(R, R * q, 28), 0, .02, "nero", cont=False)
    n, lati = 24, 8
    v, f = toro(R + .055, .070, n, lati, 1, q)
    base = c.aggiungi(v, [], mat("avorio"), M=T((0, -.02, 0)))
    for i, fa in enumerate(f):
        m = mat("lacca" if (i // lati) // 3 % 2 else "avorio")
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + j for j in fa]), c.m.append(c.mats.index(m)), c.bordo.append(True)
    return c


def g_mare():
    for n, alta in ((1, .62), (2, .62), (3, .62)):
        nome = "onda-%d" % n
        if vai(nome):                                    # larga giusta una ripetizione: i bordi si attaccano
            h = alta
            scatta(nome, [(C.onda(n, alta), I4)], 1, 200, "piano", 0, A=I4, taglia=(-C.ONDA_L / 2, C.ONDA_L / 2, 0, h + .01), ancora=(-C.ONDA_L / 2, 0, h))
    scatta("nuvoletta", [(nuvoletta(), I4)], .8, 170, "piano", 0, A=I4)
    scatta("luna", [(C.luna(), I4)], .55, ancora=(0, 0, .6), A=I4)
    scatta("stella", [(C.stella(), I4)], .80, ancora=(0, 0, .27), A=I4, luce="piano")
    scatta("salvagente", [(salvagente(), I4)], .90, A=I4)
    scatta("mano", [(C.mano(), I4)], .62, A=I4)
    for col in ("lacca", "formaggio", "vetro", "giacca_2", "rame", "spento"):
        scatta("bandierina-" + {"formaggio": "giallo", "lacca": "rosso", "vetro": "verde", "giacca_2": "blu", "rame": "rame", "spento": "spenta"}[col], [(C.bandierina(col), I4)], .90, luce="piano", A=I4)


def g_isole():
    for n in C.ISOLE:
        if vai("isola-" + n):
            c = C.isola(n)
            scatta("isola-" + n, [(c, I4)], 1.0, 300 if n == "porto" else 215)


def g_carte():
    for o, w, h in (("v", 3.40, 4.70), ("o", 6.10, 2.96)):
        if vai("carta-" + o):
            scatta("carta-" + o, [(C.carta(w, h), I4)], 1, 150, "piano", A=I4, ancora=(0, 0, h / 2), largo=w, alto=h)


GRUPPI = {"nave": g_nave, "buchi": g_buchi, "posti": g_posti, "gente": g_gente, "bestie": g_bestie, "ospiti": g_ospiti, "mare": g_mare, "isole": g_isole, "carte": g_carte}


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
