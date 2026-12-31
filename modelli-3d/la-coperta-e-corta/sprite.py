# -*- coding: utf-8 -*-
"""
La Coperta è Corta - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py corpi segnali       # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py fondi:nave          # solo gli sprite del gruppo il cui nome contiene «nave»

Riusa costruisci.py (stessi modelli) e scrive in .prove/coperta-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è a piombo, 1 unità = 100 punti del canvas, nei due versi del telefono: +X a destra, +Y verso i cuscini.

DUE LUCI. Quello che nel gioco gira o si specchia (coperta, dormienti, chi arriva, mani) ha la luce dall'alto a
piombo: così resta giusto a ogni angolo, e l'unica cosa con un verso è l'ombra, che disegna il canvas (in basso a
destra). Le stanze e gli oggetti fermi hanno la luna da in alto a sinistra e la lama tiepida della porta, e sono
renderizzati DUE volte: «v» in piedi, «o» col letto di traverso e i cuscini a sinistra, con la stessa luce.

IL FREDDO: spalle, braccia e piedi hanno tre stati (0 caldo, 1 lilla, 2 azzurro) con la stessa sagoma; il canvas
sfuma dall'uno all'altro e ottiene quanti gradi vuole. La brina (fiocchi e cristalli bianchi) cresce con lo stato.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import B, Costruttore, E, I4, IN_PIEDI, Rz, Sc, T, Tu, lastra, mat, rad  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "coperta-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
U = 200                            # pixel per unità: due per punto
UF = 150                           # le stanze: uno e mezzo per punto
CENTRO = {"v": (0, -.08), "o": (0, .04)}          # il centro dello schermo rispetto al centro del letto (Motore.SCHERMO)
FONDO = {"v": (5.0, 8.2), "o": (8.2, 5.0)}        # quanto si vede: lo schermo più un margine per i telefoni lunghi e i tablet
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
    if tipo == "piombo":
        C.mondo(sc, "#E6ECF8", .74)
        C.luce("sole", 1.75, "#FFF8EE", direzione=(0, 0, -1), ang=24)
    elif tipo == "stanza":
        C.mondo(sc, "#A9BCE8", .62)
        C.luce("luna", 2.15, "#D3DEFF", direzione=(.45, -.55, -1.0), ang=5)
        ld = bpy.data.lights.new("porta", "SPOT")                        # la lama di luce tiepida dalla porta, in basso a destra
        ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = 1500, C.lineare("#FFC080")[:3], rad(40), .55, .3
        ob = bpy.data.objects.new("porta", ld)
        ob.location = LAMA[0]
        ob.rotation_euler = (C.Vector(LAMA[1]) - C.Vector(LAMA[0])).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(ob)
    else:                                                                # oggetti fermi, stessa luna senza lama
        C.mondo(sc, "#C4D0EC", .70)
        C.luce("luna", 2.0, "#E6ECFF", direzione=(.45, -.55, -1.0), ang=5)


LAMA = ((3.4, -3.9, 2.6), (.2, .1, .2))


def camera(x0, x1, y0, y1, u):
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((x1 - x0) * u - 1e-4)), max(8, math.ceil((y1 - y0) * u - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, .01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = (x0 + rx / u / 2, y1 - ry / u / 2, 40)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scatta(nome, cc, luce="piombo", u=U, spess=.013, taglia=None, **extra):
    """cc = un Costruttore o più d'uno; l'ancora è l'origine. taglia = (x0, x1, y0, y1) per i bordi esatti."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(luce)
    vv = []
    for c in cc if isinstance(cc, (list, tuple)) else [cc]:
        if spess and not c.f:
            continue
        C.oggetto((C.pronto(c, spess) if spess else c).mesh(nome))
        vv += [c.v[i] for i in {i for f in c.f for i in f}]
    m = .03
    x0, x1, y0, y1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m, min(p[1] for p in vv) - m, max(p[1] for p in vv) + m)
    rx, ry = camera(x0, x1, y0, y1, u)
    META[nome] = {"u": u, "ancora": [round(-x0 * u, 2), round(y1 * u, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-30s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# COPERTA: solo il disegno, senza orlo né nappe (l'orlo lo ondeggia il canvas, le nappe si tirano una alla volta)
# ---------------------------------------------------------------------------
def g_coperta():
    a, b = C.LARGA / 2 - .05, C.LUNGA / 2 - .05
    for f in C.FANTASIE:
        scatta("coperta-" + f, C.coperta(f, nappe=False, con_orlo=False), spess=0, taglia=(-a, a, -b, b))
    c = Costruttore()
    C._nappa(c, Sc(1.12, 1.12, 1))
    scatta("nappa", c, spess=.016)
    scatta("lembo", C.lembo(), spess=.016)


# ---------------------------------------------------------------------------
# DORMIENTI
# ---------------------------------------------------------------------------
def _fiocco(c, x, y, z, r, gira=0, col="bianco"):
    """Cristallo di brina a sei punte."""
    p = []
    for i in range(12):
        a, q = rad(30 * i + gira), r if i % 2 == 0 else r * .36
        p.append((x + q * math.sin(a), y + q * math.cos(a)))
    lastra(c, p, z, .012, col)


def brina(c, parte, nome, stato):
    """Brina sopra spalle e piedi: due fiocchi sul lilla, sei con le chiazze gelate sull'azzurro. Si legge anche senza i colori."""
    k = C.TAGLIA[nome]
    if parte == "spalle":
        z = .46 if nome == "cane" else .34
        w = (.17 if nome == "cane" else C.LARGHE[nome]) * k
        P = [(-w * .92, .005, .062, 8), (w * .88, .02, .058, 40), (w * .42, .045, .046, 15), (-w * .40, .05, .046, 50), (-w * 1.06, -.12 * k, .050, 25), (w * 1.08, -.13 * k, .050, 5)]
    else:
        z = .46 if nome == "cane" else .32
        w = .125 * k * (1.25 if nome == "cane" else 1)
        P = [(-w * 1.05, -.05 * k, .060, 10), (w * 1.05, .03 * k, .056, 35), (-w * .9, .10 * k, .044, 45), (w * 1.2, -.11 * k, .046, 5), (-w * 1.45, -.15 * k, .036, 20), (w * .7, .13 * k, .036, 0)]
    for i, (x, y, r, g) in enumerate(P[:2] if stato == 1 else P):
        if stato == 2 and i < 4:                                         # chiazza gelata sotto il cristallo
            c.aggiungi(*C.tornio([(0, r * 1.45), (.006, r * 1.35)], 7), mat("neve"), M=T((x, y, z - .030 + .0023 * i)) @ Rz(g), contorno=False)
        _fiocco(c, x, y, z + .0023 * i, r * (1 if stato == 2 else .82), g)
    return c


def g_corpi():
    pose = {n: {p: {q: [round(a[0] * 100, 1), round(-a[1] * 100, 1), -a[2]] for q, a in C.ancore(n, p).items()} for p in C.POSE} for n in C.DORMIENTI}
    json.dump(pose, open(os.path.join(USCITA, "pose.json"), "w"))        # le ancore in punti del letto (y verso i piedi) e gradi del canvas
    for n in C.DORMIENTI:
        for p in C.POSE:
            scatta("tronco-%s-%s" % (n, p), C.tronco(n, p))


def g_parti():
    for n in C.DORMIENTI:
        for i, f in enumerate((0, .5, 1.0)):
            for parte, fun in (("spalle", C.spalle), ("piedi", C.piedi)):
                c = C.pronto(fun(n, f), .013)
                if i:
                    brina(c, parte, n, i)
                scatta("%s-%s-%d" % (parte, n, i), c)


def g_braccia():
    for n in C.DORMIENTI[:4]:
        for p in C.POSE:
            for i, f in enumerate((0, .5, 1.0)):
                scatta("braccia-%s-%s-%d" % (n, p, i), C.braccia(n, p, f))


def g_teste():
    for n in C.DORMIENTI:
        k = C.TAGLIA[n]
        for f in C.FACCE:
            scatta("testa-%s-%s" % (n, f), C.testa(n, f).trasforma(Sc(k, k, k)))


# ---------------------------------------------------------------------------
# SEGNALI E ARRIVI
# ---------------------------------------------------------------------------
def sogno(cosa):
    """La nuvoletta del sogno, centrata sul suo disegno: è il punto da coprire. Larga circa mezza unità."""
    c = C.sogno(cosa)
    q = Costruttore()                                                    # via le bollicine della coda
    q.mats, q.v = list(c.mats), list(c.v)
    for f, m, b in zip(c.f, c.m, c.bordo):
        if not all(math.hypot(c.v[i][0] - .02, c.v[i][1] - .03) < .225 for i in f):
            q.f.append(f), q.m.append(m), q.bordo.append(b)
    return q.trasforma(Sc(.66, .66, .66) @ T((-.46, -.52, 0)))


def g_segnali():
    for n in C.DORMIENTI:
        scatta("arrivo-" + n, C.arrivo(n))
        for p in C.POSE_MANO:
            scatta("mano-%s-%s" % (p, n), C.mano(p, n).trasforma(Sc(.92, .92, .92)))
    for s in C.SOGNI:
        scatta("sogno-" + s, sogno(s))
    for i in (1, 2):
        scatta("starnuto-%d" % i, C.starnuto(i).trasforma(Sc(.72, .72, 1)))
    scatta("spiffero", C.spiffero(), spess=.010)


# ---------------------------------------------------------------------------
# STANZE: pavimento, parete, letto e oggetti in un'immagine sola per posto e per verso
# ---------------------------------------------------------------------------
def comodino(w=.86, h=.56):
    c = Costruttore()
    B(c, 0, 0, .16, w, h, .32, "larice", .04)
    B(c, 0, 0, .34, w + .08, h + .08, .06, "larice_2", .025)
    return c


def secchio(M):
    c = Costruttore()
    c.aggiungi(*C.tornio([(0, .16), (.30, .23), (.32, .245), (.34, .235)], 14), mat("corallo"), M=M)
    c.aggiungi(*C.tornio([(.325, .215), (.345, .20)], 14), mat("mare"), M=M, contorno=False)
    c.aggiungi(*C.tornio([(.12, .196), (.18, .208)], 14), mat("crema"), M=M, contorno=False)
    return c


# dove sta la luce del comodino (la base), dal centro del letto e nel verso dello SCHERMO: la usa anche il canvas
LUME = {"v": (1.45, -2.86), "o": (2.76, -1.42)}


def stanza(posto, verso):
    """Elenco di Costruttori nel verso dello schermo, con l'origine al centro del letto."""
    w, h = (6.4, 9.2)
    fuori, giro = [], (I4 if verso == "v" else Rz(90))
    pezzi = C.cornice(posto, w, h, .0, luci=False)
    if posto == "nave" or (posto == "tenda" and verso == "o"):            # zaini e secchio stanno in piedi: di traverso vanno rifatti
        o = Costruttore()
        if posto == "tenda":
            o.unisci(C.zaino("corallo", "zafferano"), T((2.42, .30, .06)) @ Rz(10) @ IN_PIEDI)
            o.unisci(C.zaino("petrolio", "petrolio_2"), T((2.80, -.42, .06)) @ Rz(-12) @ IN_PIEDI @ Sc(.80, .80, .80))
        else:
            q = Costruttore()                                            # cima arrotolata
            for i in range(4):
                r = .27 - .056 * i
                q.aggiungi(*C.anello(C.ellisse(r, r, 20), .032, 7), mat("crema_2" if i % 2 else "larice_2"), M=T((0, 0, .07 + .004 * i)))
            Tu(q, [(.02, -.26, .07), (.20, -.49, .06), (.06, -.71, .06), (.24, -.87, .06)], .032, "larice_2", 7)
            o.unisci(q, T((2.42, .55, 0)) if verso == "o" else T((-1.25, -2.60, 0)) @ Rz(62))
            o.unisci(C.pantofola("petrolio", "pompon"), T((2.95, .06, .035)) @ Rz(-60) if verso == "o" else T((.42, -2.64, .035)) @ Rz(-20))
            o.unisci(secchio(I4), T((2.92, .80, .06) if verso == "o" else (.02, -2.98, .06)) @ IN_PIEDI @ Sc(.8, .8, .8))
        pezzi["oggetti"] = o.trasforma(Rz(-90)) if verso == "o" else o
    for c in list(pezzi.values()) + list(C.letto(posto).values()):
        fuori.append(c.trasforma(giro))
    x, y = LUME[verso]
    if posto != "tenda":
        q = -.17 if verso == "v" else -.22
        fuori.append(comodino().trasforma(T((x + q, y + .14, 0))))
        fuori.append(C.sveglia().trasforma(T((x - .40, y, .38)) @ Rz(8) @ IN_PIEDI @ Sc(.80, .80, .80)))
    if posto == "baita":
        fuori.append(C.stufa().trasforma(T((-1.36, -3.04, .08) if verso == "v" else (-2.72, -1.52, .08)) @ Rz(6) @ IN_PIEDI @ Sc(.80, .80, .80)))
    return fuori


def g_fondi():
    global LAMA
    for verso in "vo":
        LAMA = ((3.4, -3.9, 2.6), (.2, .1, .2)) if verso == "v" else ((4.3, -2.6, 2.6), (.4, 0, .2))
        (cx, cy), (w, h) = CENTRO[verso], FONDO[verso]
        for p in C.POSTI:
            if FILTRO in "fondo-%s-%s" % (p, verso):
                scatta("fondo-%s-%s" % (p, verso), stanza(p, verso), "stanza", UF, taglia=(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2))


def g_oggetti():
    for p in C.POSTI:
        for luce in C.LUCI:
            for o in range(3 if p == "nave" else 1):
                scatta("finestra-%s-%s%s" % (p, luce, "-%d" % o if p == "nave" else ""), C.finestra(p, luce, o), "oggetto")
    for i in (0, 1):
        scatta("lume-%d" % i, C.lampada(bool(i)).trasforma(IN_PIEDI @ Sc(.80, .80, .80)), "oggetto")
        scatta("lanterna-%d" % i, C.lanterna(bool(i)).trasforma(IN_PIEDI @ Sc(1.15, 1.15, 1.15)), "oggetto")


GRUPPI = {"coperta": g_coperta, "corpi": g_corpi, "parti": g_parti, "braccia": g_braccia, "teste": g_teste, "segnali": g_segnali, "fondi": g_fondi, "oggetti": g_oggetti}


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
