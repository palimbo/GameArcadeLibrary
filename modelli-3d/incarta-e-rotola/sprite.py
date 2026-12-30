# -*- coding: utf-8 -*-
"""
Incarta e Rotola - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py trame cose          # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py gente:sposa         # solo gli sprite del gruppo il cui nome contiene «sposa»

Riusa costruisci.py (stessi modelli) e scrive in .prove/incarta-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA DEL BANCONE è obliqua come in scena.png, ma più ripida: un punto (x, y, z) finisce in
    X = x - OB z        Y = SI y + CO z  (verso l'alto)        SI = 0,88   CO = 0,475   OB = 0,22
cioè 61,6 gradi invece di 55, con la scatola larga 0,90 invece di 0,96. Così la scatola nasconde il 43 per cento della casella che
ha dietro (a 55 gradi era il 65) e le caselle sono alte almeno 55 punti (larghe 63). Il canvas usa gli stessi quattro numeri.

LA GENTE, le pareti, il rocchetto, il carrellino e le sorprese sono visti di fronte, da 6 gradi più in alto.

LA SCATOLA non è uno sprite: qui si fanno solo le sette trame quadrate delle sue facce, viste a piombo e senza ombre di parte, perché
il canvas le gira come vuole. Le ombre a terra le disegna il canvas, tutte nella stessa direzione.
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
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, D, E, Rx, Ry, Rz, Sc, T, Tu, mat, prisma, rad, tornio  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "incarta-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
SI, CO, OB = .88, .475, .22        # la vista del bancone
FRONTALE = 6.0                     # gradi, per gente e pareti
SCATOLA = .90                      # lato della scatola nel gioco
U = 200                            # pixel per casella delle cose sul bancone (una casella è larga 64-79 punti)
KG = 62.0                          # punti per unità della gente
KP, PERIODO, ALTA = 60.0, 6.0, 2.3     # pareti: punti per unità, larghezza di un periodo e altezza in unità
META, FILTRO = {}, ""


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
    if tipo == "piombo":                   # trame: luce quasi uguale da ogni parte, solo un'idea di pieghe
        C.mondo(sc, "#FFFFFF", .86)
        C.luce("sole", .62, "#FFFFFF", direzione=(0, 0, -1), ang=50)
    elif tipo == "bancone":
        C.mondo(sc, "#EEF2F6", .66)
        C.luce("sole", 1.80, "#FFF5E4", direzione=(.42, .42, -1.0), ang=5)
        C.luce("riempimento", .55, "#E3ECFF", direzione=(-.5, .9, -.5), ang=30)
    else:
        C.mondo(sc, "#EEF1F4", .66)
        C.luce("sole", 1.85, "#FFF6E8", direzione=(.32, 1.0, -.42), ang=6)
        C.luce("riempimento", .60, "#E6EEFF", direzione=(-.7, .8, -.1), ang=30)


def alto(p, vista):
    if vista == "bancone":
        return SI * p[1] + CO * p[2]
    if vista == "piombo":
        return p[1]
    return p[1] * math.sin(rad(FRONTALE)) + p[2] * math.cos(rad(FRONTALE))


def camera(x0, x1, v0, v1, u, vista):
    sc = bpy.context.scene
    g = {"bancone": math.degrees(math.atan2(SI, CO)), "piombo": 90, "fronte": FRONTALE}[vista]
    si, co = math.sin(rad(g)), math.cos(rad(g))
    rx, ry = max(8, math.ceil((x1 - x0) * u - 1e-4)), max(8, math.ceil((v1 - v0) * u - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, .01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, si, co)) * (v1 - ry / u / 2) + Vector((0, -co, si)) * 60
    cam.rotation_euler = (rad(90 - g), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scatta(nome, c, vista="bancone", u=U, ancora=(0, 0, 0), punti=None, luce=None, spess=.016, taglia=None, quote=None, buca=None, **extra):
    """u = pixel per unità del modello; taglia, quote = bordi esatti; buca = modello che copre ma non si disegna.
    Nel meta «u» sono i pixel per unità: è il canvas a dire quanti punti è grande un'unità."""
    if FILTRO not in nome:
        return
    ob = (lambda q: C.obliquo(q, OB)) if vista == "bancone" else (lambda q: q)
    ob(C.pronto(c, spess) if spess else c)
    C.svuota_scena()
    luci(luce or vista)
    C.oggetto(c.mesh(nome))
    if buca:
        C.oggetto(ob(buca).mesh("buca")).is_holdout = True
    vv = [c.v[i] for i in {i for f in c.f for i in f}]
    m = .03
    x0, x1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m)
    v0, v1 = quote or (min(alto(p, vista) for p in vv) - m, max(alto(p, vista) for p in vv) + m)
    rx, ry = camera(x0, x1, v0, v1, u, vista)
    piega = (lambda p: (p[0] - OB * p[2], p[1], p[2])) if vista == "bancone" else (lambda p: p)
    a = piega(ancora)
    META[nome] = {"u": round(u, 3), "ancora": [round((a[0] - x0) * u, 2), round((v1 - alto(a, vista)) * u, 2)], **extra}
    if punti:                              # in unità del modello dall'ancora: x a destra, y in giù
        META[nome]["punti"] = {n: [round(piega(p)[0] - a[0], 3), round(alto(a, vista) - alto(p, vista), 3)] for n, p in punti.items()}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-28s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# TRAME: le facce della scatola e i cartellini
# ---------------------------------------------------------------------------
def ingrandita(fantasia, k):
    """La fantasia ingrandita: su un cartellino di venti punti il disegno intero sarebbe una poltiglia."""
    base, pezzi = C.FANTASIE[fantasia]()
    return lambda: (base, [(col, [(x * k, y * k) for x, y in p]) for col, p in pezzi])


def cartellino(f):
    """Cartellino dell'anteprima, visto a piombo: cornice bianca e fantasia ingrandita; senza carta, un pezzo di cartone con la sua fessura."""
    c = Costruttore()
    C.B(c, 0, 0, .03, 1, 1, .06, "carta", .05)
    if f == "cartone":
        q = .40
        c.aggiungi([(-q, -q, .062), (q, -q, .062), (q, q, .062), (-q, q, .062)], [[0, 1, 2, 3]], mat("kraft"), contorno=False)

        def r(x0, x1, y0, y1, h, col):
            c.aggiungi([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [[0, 1, 2, 3]], mat(col), contorno=False)
        r(-q, q, -.035, .035, .064, "kraft_scuro")
        for s in (-1, 1):
            r(min(s * q, s * .14), max(s * q, s * .14), -.15, .15, .066, "kraft_3")
        return c
    vera, k = C.FANTASIE[f], {"righe": 1.55, "pallini": 1.75, "stelle": 2.1, "foglie": 1.9, "quadri": 2.0, "oro": 1.9}[f]
    C.FANTASIE[f] = ingrandita(f, k)
    try:
        C.foglio(c, f, lambda u, v, h: (u, v, .064 + h), 1, .80, 0, 1)
    finally:
        C.FANTASIE[f] = vera
    return c


def g_trame():
    q = C.LATO / 2
    for f in ["cartone"] + C.ORDINE:
        c = C.pacco({} if f == "cartone" else {"su": f})
        scatta("faccia-" + f, c, "piombo", 264 / C.LATO, spess=0, taglia=(-q + .004, q - .004), quote=(-q + .004, q - .004))
    for f in ["cartone"] + C.ORDINE:
        scatta("cartellino-" + f, cartellino(f), "piombo", 84, spess=.05)


# ---------------------------------------------------------------------------
# COSE DEL BANCONE
# ---------------------------------------------------------------------------
def forbici():
    """Il bicchiere delle forbici, inclinate all'indietro: dall'alto, dritte, gli anelli si vedrebbero di taglio."""
    c = C.barattolo("forbici")
    c.v = [(x, y - .06, z) if z < .47 else (x, y - .06 + (z - .47) * .95, .47 + (z - .47) * .62) for x, y, z in c.v]
    return c


def oro_in_su():
    """Il promemoria di Difficile, steso accanto al fiocco: la scatola col quadretto d'oro sopra e la freccia che lo indica dall'alto."""
    c = Costruttore()
    C.B(c, 0, 0, .02, .46, .52, .04, "carta", .03)

    def piano(p, h, col):
        a = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
        c.aggiungi([(x, y, h) for x, y in (p if a > 0 else p[::-1])], [list(range(len(p)))], mat(col), contorno=False)
    piano([(-.155, -.215), (.155, -.215), (.155, -.05), (-.155, -.05)], .043, "inchiostro")
    piano([(-.135, -.195), (.135, -.195), (.135, -.05), (-.135, -.05)], .045, "kraft")
    piano([(-.19, -.07), (.19, -.07), (.19, .045), (-.19, .045)], .047, "inchiostro")
    piano([(-.17, -.05), (.17, -.05), (.17, .025), (-.17, .025)], .049, "oro")
    for x in (-.11, 0, .11):
        piano([(x - .035, -.0125), (x, -.045), (x + .035, -.0125), (x, .02)], .051, "carta")
    piano([(-.045, .135), (.045, .135), (.045, .225), (-.045, .225)], .045, "vermiglio")
    piano([(-.12, .15), (0, .06), (.12, .15)], .046, "vermiglio")
    return c


def g_cose():
    for f in C.ORDINE:
        scatta("ritaglio-" + f, C.ritaglio(f).trasforma(Sc(.94, .94, .94)))
    for k in (1, 2):
        scatta("marmellata-%d" % k, C.marmellata(k).trasforma(Rz(10 if k == 1 else -15) @ Sc(.94, .94, .94)))
    for n in ("colla", "matite", "spago", "forbici"):
        c = (forbici() if n == "forbici" else C.barattolo(n)).trasforma(Rz(10 if n == "matite" else 0) @ Sc(.86, .86, .74))
        scatta("barattolo-" + n, c, raggio=.31, alto=.52)
    scatta("tappetino-orario", C.tappetino(-1))
    scatta("tappetino-antiorario", C.tappetino(1))
    for d in range(4):                     # 0 su, 1 destra, 2 giù, 3 sinistra; il modello porta verso +Y
        for k in (0, 1):
            scatta("trasportatore-%d-%d" % (d, k), C.trasportatore(k).trasforma(Rz(-90 * d)))
    for s in ("spento", "acceso"):
        scatta("fiocco-" + s, C.fiocco(s).trasforma(Sc(.90, .90, .90)))
    scatta("oro-in-su", oro_in_su())
    k = SCATOLA / C.LATO                   # il fiocco annodato, già bucato dalla scatola che ci sta sotto
    dentro = Costruttore()
    dentro.aggiungi(*C.blocco(SCATOLA - .012, SCATOLA - .012, SCATOLA - .012, .02), mat("kraft"), M=T((0, 0, SCATOLA / 2)))
    scatta("fiocco-scatola", C.fiocco("annodato").trasforma(Sc(k, k, k)), buca=dentro)


# ---------------------------------------------------------------------------
# BANCONI: 3 x 3 caselle, da cui il canvas compone qualunque misura ripetendo la casella di mezzo
# ---------------------------------------------------------------------------
def bancone(nome):
    """Il bancone di 3 x 3 con gli ornamenti del bordo davanti rifatti a passo di casella, così la striscia di mezzo si ripete senza giunte."""
    n, vera = 3, C.B
    W, y0 = n, -n / 2 - .12 - .012

    def B1(c, x, y, z, *a, **k):
        if z == .001:                      # le venature delle assi: nel modello sono così basse che alcune escono nere
            vera(c, x, y, -.002, a[0], a[1], .014, *a[3:], **k)
        elif not (abs(y - y0) < .10 and z > .045):
            vera(c, x, y, z, *a, **k)
    C.B = B1
    try:
        c = C.bancone(nome, n, n)
    finally:
        C.B = vera
    q = Costruttore()                      # via anche le strisce della busta aerea, che sono poligoni sciolti
    q.mats, q.v = list(c.mats), list(c.v)
    for f, m, b in zip(c.f, c.m, c.bordo):
        if not all(abs(c.v[i][2] - .058) < 1e-6 and abs(c.v[i][1] - y0) < .1 for i in f):
            q.f.append(f), q.m.append(m), q.bordo.append(b)
    c, B = q, C.B
    if nome == "bottega":                  # metro da sarta: quattro tacche per casella, la prima lunga
        B(c, 0, y0, .058, W - .1, .15, .02, "oro_chiaro", .004)
        for k in range(n * 4):
            t = .10 if k % 4 == 0 else .055
            B(c, -W / 2 + .125 + k * .25, y0 + .070 - t / 2, .071, .020, t, .006, "inchiostro", .001, cont=False)
        for s in (-1, 1):
            B(c, s * (W / 2 - .03), y0, .060, .07, .17, .03, "metallo", .008)
    elif nome == "mercatino":
        for k in range(n):
            B(c, -W / 2 + .75 + k, y0, .052, .48, .16, .012, "carta", .003, cont=False)
    elif nome == "posta":                  # bordo da busta aerea, due rosse e due bianche per casella
        for k in range(n * 4):
            x = -W / 2 + .125 + k * .25
            c.aggiungi([(x - .09, y0 - .07, .058), (x + .01, y0 - .07, .058), (x + .09, y0 + .07, .058), (x - .01, y0 + .07, .058)], [[0, 1, 2, 3]], mat("vermiglio" if k % 2 else "carta"), contorno=False)
    else:                                  # binario di legno
        for s in (-1, 1):
            B(c, 0, y0 + s * .045, .056, W - .2, .022, .014, "rosato_chiaro", .003, cont=False)
        for k in range(n * 4):
            B(c, -W / 2 + .125 + k * .25, y0, .053, .05, .15, .008, "rosato_chiaro", .002, cont=False)
    return c


def g_banconi():
    for n in C.BANCONI:                    # bordi a pixel interi: 258 px prima della prima incisione, poi una casella = 200 x 176 px
        scatta("bancone-" + n, bancone(n), taglia=(-1.79, 1.90), quote=(-1.82, 1.60), spess=.02, colonne=[258, 200, 280], righe=[232, 176, 276])


# ---------------------------------------------------------------------------
# PARETI: un periodo di 6 unità (360 punti) che si affianca a se stesso; in basso calme, perché lì stanno le persone
# ---------------------------------------------------------------------------
def pezzi_soffitta(quale):
    """Orsacchiotto o cavallo a dondolo presi dal fondale della soffitta, con i piedi a zero."""
    c, q = C.sfondo("soffitta"), Costruttore()
    q.mats, q.v = list(c.mats), list(c.v)
    x0, x1, z1 = (-3.2, -2.05, 1.5) if quale == "orso" else (1.6, 3.2, 1.6)
    for f, m, b in zip(c.f, c.m, c.bordo):
        if all(x0 < c.v[i][0] < x1 and c.v[i][2] < z1 and -.7 < c.v[i][1] < -.02 for i in f):
            q.f.append(f), q.m.append(m), q.bordo.append(b)
    return q.trasforma(T((2.6 if quale == "orso" else -2.45, .25, 0)))


def parete(nome):
    c, P, B = Costruttore(), PERIODO, C.B
    L, giri = 3 * P, range(-1, 2)
    col = {"bottega": "menta_chiara", "mercatino": "oro_chiaro", "posta": "azzurro_chiaro", "soffitta": "notte"}[nome]
    c.aggiungi(*C.scatola(L + 2, .1, 5), mat(col), M=T((0, .05, 2.0)), contorno=False)
    if nome == "bottega":                  # due ripiani di rotoli di carta
        cop = [("vermiglio", "vermiglio_scuro"), ("cobalto", "cobalto_scuro"), ("oro", "oro_scuro"), ("rosa", "rosa_scuro"), ("carta", "kraft_chiaro"), ("menta", "pino"), ("pino", "menta"), ("oro", "oro_scuro")]
        for z in (.98, 1.68, 2.36):
            B(c, 0, -.15, z, L, .34, .08, "kraft", .015)
        for j, z in enumerate((1.02, 1.72)):
            for k in range(-8, 16):
                a, b = cop[(k * 3 + j * 2) % 8]
                r = .295 - .02 * ((k * 5 + j) % 3)
                C._rotolo(c, -P / 2 + .375 + k * .75, -.02, z + r + .01, r, a, b)
    elif nome == "mercatino":              # tenda a righe con la balza tonda, e un filo di lampadine
        w = .5
        for i in range(-13, 25):
            x0, cc = -P / 2 + i * w, "vermiglio" if i % 2 == 0 else "carta"
            c.aggiungi([(x0, -.05, 2.6), (x0 + w, -.05, 2.6), (x0 + w, -.60, 1.72), (x0, -.60, 1.72)], [[0, 3, 2, 1]], mat(cc), contorno=False)
            p = [(x0, 1.73), (x0 + w, 1.73)] + [(x0 + w / 2 + w / 2 * math.cos(rad(t)), 1.54 + .16 * math.sin(rad(t))) for t in range(0, -181, -30)]
            p = [p[1], p[0]] + p[2:][::-1]
            c.aggiungi(*prisma(p, .04), mat(cc), M=T((0, -.61, 0)))
        for k in range(-7, 13):
            x = -P / 2 + .5 + k
            Tu(c, [(x - .5 + t / 6, -.30, 1.24 - .10 * math.sin(math.pi * t / 6)) for t in range(7)], .012, "inchiostro", 5, cont=False)
            E(c, x - .5, -.32, 1.17, .055, .055, .07, "carta", seg=8, an=6)
    elif nome == "posta":                  # caselle della posta e l'orologio
        rnd = random.Random(8)
        buste = [[(rnd.uniform(-10, 10), rnd.random(), rnd.choice(("carta", "rosa", "oro_chiaro", "kraft_chiaro", "menta"))) for _ in range(rnd.randint(0, 3))] for _ in range(16)]
        z0, z1, w = 1.0, 2.3, .72
        for g in giri:
            xa, xb = g * P - P / 2 + .12, g * P - P / 2 + .12 + 7 * w - .96 + .24
            nn = 6
            xb = xa + nn * w
            B(c, (xa + xb) / 2, -.02, (z0 + z1) / 2, xb - xa, .06, z1 - z0, "azzurro_scuro", .01)
            for i in range(nn + 1):
                B(c, xa + w * i, -.18, (z0 + z1) / 2, .06, .34, z1 - z0 + .06, "carta", .01)
            for j in range(3):
                B(c, (xa + xb) / 2, -.18, z0 + (z1 - z0) * j / 2, xb - xa + .06, .35, .06, "carta", .01)
            for i in range(nn):
                for j in range(2):
                    for k, (gi, h, cc) in enumerate(buste[i * 2 + j]):
                        B(c, xa + w * (i + .5) - .17 + .14 * k, -.16, z0 + (z1 - z0) * j / 2 + .25, .05, .20, .34 + .08 * h, cc, .006, R=Ry(gi), cont=False)
            x, z = xb + (P - .12 - nn * w) / 2 - .02, 1.62
            D(c, x, 0, z, .50, .10, "cobalto", 24)
            D(c, x, -.098, z, .41, .012, "carta", 24, cont=False)
            for k in range(12):
                D(c, x + .34 * math.sin(rad(30 * k)), -.11, z + .34 * math.cos(rad(30 * k)), .024, .006, "inchiostro", 6, cont=False)
            B(c, x - .07, -.122, z + .07, .038, .012, .24, "inchiostro", .004, R=Ry(-45), cont=False)
            B(c, x + .09, -.128, z + .08, .030, .012, .29, "vermiglio", .004, R=Ry(48), cont=False)
    else:                                  # la trave con i giocattoli in ombra e un abbaino
        B(c, 0, -.10, 1.02, L, .30, .12, "ombra_2", .02)
        for g in giri:
            for x, s in ((-.45, 1), (2.55, -1)):
                B(c, g * P + x, -.03, 1.85, .16, .08, 2.3, "ombra_2", .02, R=Ry(s * 40))
            x = g * P + 1.05
            B(c, x, -.04, 1.72, 1.30, .10, 1.10, "rosato_chiaro", .03)
            c.aggiungi(*C.scatola(1.08, .04, .88), C.materiale("cielo_luce", "cielo", 1.0, emis=.45), M=T((x, -.085, 1.72)), contorno=False)
            D(c, x + .25, -.10, 1.90, .15, .01, "carta", 18, cont=False)
            B(c, x, -.13, 1.72, .06, .06, .92, "rosato_chiaro", .01)
            B(c, x, -.13, 1.72, 1.12, .06, .06, "rosato_chiaro", .01)
            c.unisci(pezzi_soffitta("orso"), T((g * P - 2.45, -.12, 1.08)) @ Sc(.72, .72, .72))
            c.unisci(pezzi_soffitta("cavallo"), T((g * P - 1.35, -.12, 1.08)) @ Sc(.72, .72, .72))
            for k, (z, w) in enumerate(((.17, .32), (.45, .24), (.66, .18))):
                B(c, g * P + 2.55 + .04 * k, -.14, 1.08 + z, w, w * .8, w, "ombra", .02)
    return c


def g_pareti():
    co = math.cos(rad(FRONTALE))
    for n in C.BANCONI:
        scatta("parete-" + n, parete(n), "fronte", KP * 2, taglia=(-PERIODO / 2, PERIODO / 2), quote=(0, ALTA * co))


# ---------------------------------------------------------------------------
# GENTE: corpo e faccia separati con la stessa ancora; il campanello è a parte, lo scuote il canvas
# ---------------------------------------------------------------------------
def g_gente():
    k = KG * 2.6
    for p in C.POSE_CALOGERA:
        scatta("calogera-" + p.replace("_", "-"), C.calogera(p), "fronte", k, spess=.014)
    mano = (.70, -.15, .92)
    for p in C.POSE_CORRIERE:
        vero = C.campanello
        if p == "suona":
            C.campanello = lambda *a, **q: None
        try:
            c = C.corriere(p)
        finally:
            C.campanello = vero
        scatta("corriere-" + p, c, "fronte", k, spess=.014, punti={"mano": mano} if p == "suona" else None)
    c = Costruttore()
    C.campanello(c, T((.62, -.17, .80)) @ Ry(24))
    scatta("campanello", c, "fronte", k, mano, spess=.014)
    for n in C.CLIENTI:
        H = C.VOLTI[n]["H"]
        scatta("cliente-" + n, C.corpo(n), "fronte", k, spess=.014, punti={"testa": (0, H[2], H[3] + H[6] if len(H) > 6 else H[3])})
        for e in C.ESPRESSIONI:
            if FILTRO in "faccia-%s-%s" % (n, e):
                scatta("volto-%s-%s" % (n, e), C.faccia(n, e), "fronte", k, spess=.014, buca=C.pronto(C.corpo(n), .014))


def g_oggetti():
    for k in range(4):
        scatta("rocchetto-%d" % k, C.rocchetto(k), "fronte", 60 * 2.6, (0, 0, .56), spess=.018)
    scatta("carrellino", C.carrellino(0), "fronte", 44 * 2.6, spess=.02, punti={"piano": (0, -.30, .31)})
    for n, f in C.SORPRESE.items():
        scatta("sorpresa-" + n, f(), "fronte", 150, spess=.018)
    scatta("mensola", C.mensola(), "fronte", 104, spess=.018, punti={"posto%d" % i: C.posto_mensola(i) for i in range(16)})


GRUPPI = {"trame": g_trame, "cose": g_cose, "banconi": g_banconi, "pareti": g_pareti, "gente": g_gente, "oggetti": g_oggetti}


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
