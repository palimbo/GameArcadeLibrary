# -*- coding: utf-8 -*-
"""
Sotto il Pollice - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py cose1 disco           # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py cose1:gufo            # solo gli sprite del gruppo il cui nome contiene «gufo»

Riusa costruisci.py (stessi modelli) e scrive in .prove/pollice-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per
sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina.

LA VISTA è quella di costruisci.py: dall'alto a tre quarti, 1 unità = 100 punti del canvas nei due orientamenti.
«q» = pixel per unità. L'ancora di tutto quello che sta su un piattino è il CENTRO DEL PIATTINO (il posto del motore).

LE COSE. Ogni cosa è fatta di:
    cosa-<nome>            il corpo, senza ombra
    ali-, fiamma-, fumo-   le parti che il canvas muove da sole (c.strati in costruisci.py), stessa ancora
    occhi-<nome>-<chiusi|sx|dx>   toppe: solo i pixel degli occhi che cambiano (li ritaglia atlante.py)
    ombra-<nome>           la sua ombra sul piano, a parte e sfumata: resta a terra quando la cosa salta
SCALA dice quanto ingrandire ogni modello: nessuna cosa sale più di 78 punti sopra il centro del suo piattino, perché la
fila di dietro sta 92 punti più su (100 in orizzontale) e non deve mai sparire dietro a quella davanti.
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
from costruisci import T, Sc, Rx, Rz, Costruttore, Vector, SE, CE, AL_VETRO, DI_FRONTE, PENDE, schermo   # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "pollice-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "36"))
FILI = int(os.environ.get("FILI", "0"))
META, FILTRO = {}, ""
Q = 240                                                  # pixel per unità: 2,4 per punto
QS = 200                                                 # scena e cassetto: 2 per punto
QO = 80                                                  # ombre, che sono sfumate

SCALA = {"seme": 1.20, "germoglio": 1.28, "fiore": 1.10, "fiore-secco": 1.28, "ghianda": 1.32, "alberello": 1.10, "quercia": .94, "quercia-cava": .92, "mela": 1.34, "mela-marcia": 1.40,
         "fungo": 1.28, "pietra": 1.24, "pietra-muschio": 1.28, "ghiaccio": 1.16, "pozza": 1.14, "stagno": 1.02, "candela": 1.18, "mozzicone": 1.22, "cenere": 1.24, "latte": 1.28,
         "formaggio": 1.24, "miele": 1.28, "bozzolo": 1.18, "bozzolo-d-oro": 1.20, "uovo": 1.22, "uovo-d-oro": 1.26, "pulcino": 1.14, "gallina": 1.02, "gallina-sazia": 1.07, "bruco": 1.18,
         "bruco-grasso": 1.14, "falena": 1.07, "farfalla": 1.05, "girino": 1.12, "rana": 1.26, "rana-principessa": 1.26, "ape": 1.20, "topo": 1.28, "gufo": 1.14, "gran-gufo": .93,
         "orsetto": 1.22, "lucciola": 1.20, "gnomo": 1.13, "festa-gnomi": 1.05, "draghetto": 1.08, "fenice": 1.0}

# Le stesse disposizioni di motore.js (Motore.DISP): punti del canvas
DISP = {"v": dict(w=360, h=640, dav=(0, 92, 360, 416), cas=(0, 516, 360, 124), piatto=lambda i: (75 + (i % 3) * 105, 186 + (i // 3) * 92)),
        "o": dict(w=640, h=360, dav=(104, 0, 426, 360), cas=(532, 40, 108, 320), piatto=lambda i: (160 + (i // 3) * 102, 108 + (i % 3) * 100))}


# ---------------------------------------------------------------------------
# scena, camera, scatto
# ---------------------------------------------------------------------------
def nuova_scena():
    sc = C.nuova_scena()
    C.materiale_contorno_render()                        # prima di tutto: topo e baffi chiedono un colore con lo stesso nome
    sc.cycles.samples = CAMPIONI
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    if FILI:
        sc.render.threads_mode, sc.render.threads = "FIXED", FILI


def luci(tipo="mattino"):
    sc = bpy.context.scene
    C.mondo(sc, "#DDEBE2", .58)
    if tipo == "fronte":                                 # il disco: gira, quindi luce quasi dall'alto
        C.lampada("sole", 1.25, "#FFF6E0", direzione=(.45, .30, -1.0), ang=9)
        C.lampada("cielo", .35, "#DDF3E6", direzione=(-.35, .75, -.75), ang=40)
    elif tipo == "velluto":                              # luce radente: disegna le pieghe
        C.lampada("sole", 5.2, "#F4F6E6", direzione=(.80, -.55, -.62), ang=14)
        C.lampada("cielo", 1.1, "#BFE0D0", direzione=(-.7, .5, -.7), ang=40)
    else:
        C.luci_mattino()


def proietta(p):
    """Dal punto del mondo ai punti dello schermo / 100 (x a destra, y in su)."""
    return p[0], p[1] * SE + p[2] * CE


def camera(x0, x1, y0, y1, q):
    """Inquadra esattamente il rettangolo (x0..x1, y0..y1) dello schermo."""
    sc = bpy.context.scene
    rx, ry = max(6, math.ceil((x1 - x0) * q - 1e-4)), max(6, math.ceil((y1 - y0) * q - 1e-4))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    C.camera_gioco(sc, max(rx, ry) / q, x0 + rx / q / 2, y1 - ry / q / 2)
    return rx, ry


def scatta(nome, cc, q=Q, luce="mattino", taglia=None, spess=C.SPESS, ombra=False, m=None, **extra):
    """cc = [(Costruttore, matrice)]; l'ancora è l'origine dello schermo. taglia = (x0, x1, y0, y1) per i bordi esatti.
    ombra = si vede solo l'ombra che fa sul piano z = .05 (il fondo del piattino)."""
    if FILTRO not in nome:
        return
    C.svuota_scena()
    luci(luce)
    vv = []
    for c, M in cc:
        if spess:
            C.pronto(c, spess)
        ob = C.oggetto(c.mesh(nome), M)
        ob.visible_camera = not ombra
        vv += [proietta(M @ Vector(c.v[i])) for i in {i for f in c.f for i in f}]
    m = 2.5 / q if m is None else m
    x0, x1, y0, y1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m, min(p[1] for p in vv) - m, max(p[1] for p in vv) + m)
    if ombra:
        x1, y0 = x1 + .55, y0 - .12
        p = Costruttore()
        C.lastra(p, C.ret(-4, 4, -4, 4), .03, .02, "bianco")
        C.oggetto(p.mesh("piano")).is_shadow_catcher = True
    rx, ry = camera(x0, x1, y0, y1, q)
    META[nome] = {"q": q, "ancora": [round(-x0 * q, 2), round(y1 * q, 2)], **extra}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


def a_strati(c):
    """Divide un modello nelle sue parti: {"": corpo, "ali": ..., ...}."""
    tagli = [(0, "")] + c.strati + [(len(c.f), None)]
    out = {}
    for (a, nome), (b, _) in zip(tagli, tagli[1:]):
        d = out.setdefault(nome, Costruttore())
        d.mats = c.mats
        for i in range(a, b):
            o = len(d.v)
            d.v += [c.v[k] for k in c.f[i]]
            d.f.append([o + k for k in range(len(c.f[i]))])
            d.m.append(c.m[i])
            d.bordo.append(c.bordo[i])
    return {n: _salda(d) for n, d in out.items() if d.f}


def _salda(d):
    """Rimette in comune i vertici uguali: il contorno ne ha bisogno per restare chiuso."""
    idx, v, mappa = {}, [], []
    for p in d.v:
        k = tuple(round(x, 6) for x in p)
        if k not in idx:
            idx[k] = len(v)
            v.append(p)
        mappa.append(idx[k])
    d.v, d.f = v, [[mappa[i] for i in f] for f in d.f]
    buone = [i for i, f in enumerate(d.f) if len(set(f)) == len(f)]
    d.f, d.m, d.bordo = [d.f[i] for i in buone], [d.m[i] for i in buone], [d.bordo[i] for i in buone]
    return d


def unione(pezzi):
    q = [proietta(M @ Vector(p)) for c, M in pezzi for p in c.v]
    m = .03
    return min(p[0] for p in q) - m, max(p[0] for p in q) + m, min(p[1] for p in q) - m, max(p[1] for p in q) + m


# ---------------------------------------------------------------------------
# LE 46 COSE
# ---------------------------------------------------------------------------
def cosa(n):
    C._BLOCCHI[0] = 0                                    # così due copie della stessa cosa hanno gli stessi vertici
    return C.cosa(n)


def una_cosa(n):
    k = SCALA[n]
    M = T((0, 0, C.ORLO_PIATTINO)) @ C.posa(n) @ Sc(k, k, k)
    C.SGUARDO = ""
    P = a_strati(cosa(n))
    extra = {}
    if "scintille" in P:                                 # il canvas le accende una per una: bastano i posti
        del P["scintille"]
        dove = {"uovo-d-oro": [(-.25, -.14, .50, .075), (.26, -.14, .22, .055), (.20, -.10, .56, .045)], "bozzolo-d-oro": [(.26, -.16, .50, .070), (-.14, -.20, .13, .050), (.20, -.20, .18, .036)]}[n]
        extra["scintille"] = [[round(v, 3) for v in (*proietta(M @ Vector(p[:3])), p[3] * k)] for p in dove]
    q = unione([(c, M) for c in P.values()])
    corpo = P[""]
    extra["cima"] = round(q[3], 3)
    for nome, c in P.items():
        scatta((nome or "cosa") + "-" + n, [(c, M)], taglia=q, spess=C.SPESS, **(extra if not nome else {}))
    dritti = {tuple(p) for p in cosa(n).v}
    for s in ("chiusi", "sx", "dx"):
        C.SGUARDO = s
        c = cosa(n)
        diversi = {tuple(p) for p in c.v} ^ dritti
        if not diversi:
            break
        pp = [proietta(M @ Vector(p)) for p in diversi]   # si renderizza solo il riquadro degli occhi, sulla griglia di pixel del corpo
        sx, su = q[0] + math.floor((min(p[0] for p in pp) - .05 - q[0]) * Q) / Q, q[3] - math.floor((q[3] - max(p[1] for p in pp) - .05) * Q) / Q
        scatta("occhi-%s-%s" % (n, s), [(a_strati(c)[""], M)], taglia=(sx, max(p[0] for p in pp) + .05, min(p[1] for p in pp) - .05, su), base="cosa-" + n)
    C.SGUARDO = ""
    scatta("ombra-" + n, [(cosa(n), M)], q=QO, spess=0, ombra=True, m=.10)


def g_cose(a, b):
    def f():
        for n in list(C.COSE)[a:b]:
            if FILTRO in n:
                una_cosa(n)
    return f


# ---------------------------------------------------------------------------
# IL DISCO, I PEZZETTI, I SEGNI, LA CLESSIDRA, I PIATTINI
# ---------------------------------------------------------------------------
def g_disco():
    P = a_strati(C.disco(True))
    M = AL_VETRO
    scatta("velluto", [(P[""], M)], q=300, luce="velluto", spess=0)
    scatta("ghiera", [(P["ghiera"], M)], q=300, luce="fronte")
    R = a_strati(C.disco(True))["ghiera"]
    R.mats = [C.materiale("smalto", "#DE2A1C", rough=.30, emis=.12) if m.name == "ottone" else m for m in R.mats]
    scatta("ghiera-rossa", [(R, M)], q=300, luce="fronte")
    for n in C.PEZZETTI:
        scatta("pezzetto-" + n, [(C.pezzetto(n), DI_FRONTE)])
    c = Costruttore()
    C.lastra(c, C.stella(.10, .028), 0, .012, C.luminoso("scintilla", .9), cont=True, M=C.RITTO)
    scatta("scintilla", [(c, DI_FRONTE)], spess=.010)
    for n in C.SEGNI:
        scatta("segno-" + n, [(C.segno(n), DI_FRONTE)], spess=.016)
    scatta("piattino", [(C.piattino(), T((0, 0, 0)))])
    scatta("piattino-acceso", [(C.piattino(True), T((0, 0, 0)))])
    # la clessidra: il profilo del vetro serve al canvas per la sabbia
    M = Rx(-PENDE)
    prof = [(.11, .11), (.13, .145), (.22, .166), (.32, .145), (.42, .072), (.485, .022), (.515, .022), (.58, .072), (.68, .145), (.78, .166), (.87, .145), (.89, .11)]
    scatta("clessidra", [(C.clessidra(None, (197, 343)), M)], profilo=[[round(r, 3), round(proietta(M @ Vector((0, 0, z)))[1], 3)] for z, r in prof])
    scatta("pollice", [(C.pollice(), AL_VETRO)], q=130, taglia=(-.62, .62, -2.60, .42))


# ---------------------------------------------------------------------------
# LA SCENA: davanzale, finestra, cassetto, davanzale di casa
# ---------------------------------------------------------------------------
def specchiata(c):
    c.v = [(-x, y, z) for x, y, z in c.v]
    c.f = [list(reversed(f)) for f in c.f]
    return c


def scena(nome, or_, pezzi, rett, q=QS, trasparente=True):
    """pezzi = [(Costruttore, matrice, ombra?)] nel mondo con lo zero al centro del canvas; rett in punti del canvas."""
    if FILTRO not in nome:
        return
    D = DISP[or_]
    C.svuota_scena()
    luci()
    for c, M, om in pezzi:
        ob = C.oggetto(C.pronto(c).mesh("m"), M)
        ob.visible_shadow = om
    x, y, w, h = rett
    x0, y1 = (x - D["w"] / 2) / 100, (D["h"] / 2 - y) / 100
    rx, ry = camera(x0, x0 + w / 100, y1 - h / 100, y1, q)
    META[nome] = {"q": q, "ancora": [0, 0], "rett": list(rett), "intera": 1}
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


def al_canvas(or_, x, y, su=0.0):
    D = DISP[or_]
    return T(schermo((x - D["w"] / 2) / 100, (D["h"] / 2 - y) / 100, su))


def lastra_di(or_, x0, x1, y0, y1, sp):
    """La lastra di pietra che riempie il rettangolo del canvas, sul piano z = 0."""
    return C.davanzale(or_ == "o", ((x1 - x0) / 100, (y1 - y0) / 100 / SE, sp), True), al_canvas(or_, (x0 + x1) / 2, (y0 + y1) / 2), True


def pezzi_finestra(or_):
    if or_ == "v":
        y0 = (320 - 92) / 100 / SE
        F = T((0, y0 + .10, -.04)) @ Rx(-10)
        return [(C.finestra(4.0, 1.62), F, False), (specchiata(C.tenda(.86, 1.50)), F @ T((1.42, -.16, .10)), False)]
    F = al_canvas("o", 52, 360, .6) @ DI_FRONTE
    return [(C.finestra(1.06, 3.64, 1, 4), F @ T((0, 0, -.02)), False), (C.tenda(.50, 2.9), F @ T((-.20, -.16, .46)), False)]


def piattini(or_):
    return [(C.piattino(), al_canvas(or_, *DISP[or_]["piatto"](i)), True) for i in range(12)]


def legno(or_, x0, x1, y0, y1, z):
    c = Costruttore()
    C.B(c, 0, 0, -.05, (x1 - x0) / 100, (y1 - y0) / 100 / SE, .10, "noce_3", .01, cont=False)
    return c, al_canvas(or_, (x0 + x1) / 2, (y0 + y1) / 2) @ T((0, 0, z)), True


def g_scene():
    scena("scena-v", "v", pezzi_finestra("v") + [lastra_di("v", -20, 380, 92, 508, .13), legno("v", -30, 390, 470, 700, -.25)] + piattini("v"), (0, 0, 360, 640))
    scena("scena-o", "o", pezzi_finestra("o") + [lastra_di("o", 104, 531, -60, 420, .13), legno("o", 480, 700, -40, 420, -.25)] + piattini("o"), (0, 0, 640, 360))


def g_casa():
    scena("casa-v", "v", pezzi_finestra("v") + [lastra_di("v", -20, 380, 92, 632, .13), legno("v", -30, 390, 600, 700, -.25)] + piattini("v"), (0, 0, 360, 640), q=170)
    scena("casa-o", "o", pezzi_finestra("o") + [lastra_di("o", 104, 680, -60, 420, .13)] + piattini("o"), (0, 0, 640, 360), q=170)
    for n, k in (("gerani", 1.05), ("gomitolo", .95), ("nido", 1.0)):
        M = (Rx(-8) if n == "gerani" else T((0, 0, 0))) @ Sc(k, k, k)
        scatta("casa-" + n, [(getattr(C, n)(), M)], q=200)
        scatta("ombra-casa-" + n, [(getattr(C, n)(), T((0, 0, .05)) @ M)], q=QO, spess=0, ombra=True, m=.10)


def g_cassetti():
    """I cassetti, con gli scomparti dove li mette il motore. In misure.slot c'è il fondo di ogni scomparto, dove si appoggia la cosa."""
    for or_, n, ly, h in (("v", 4, 1.328, .22), ("v", 3, 1.328, .22), ("o", 4, 4.07, .15), ("o", 3, 4.07, .15)):
        x, y, w, hh = DISP[or_]["cas"]
        col = or_ == "o"
        lx = 1.06 if col else 3.558
        cx, cy = (588, 199.5) if col else (180, 578)
        M = al_canvas(or_, cx, cy) @ T((0, -.01, -.08))
        fondo = legno(or_, x - 30, x + w + 30, y - 30, y + hh + 60, -.20)
        c = C.cassetto(n, col, (lx, ly, h))
        tinte = {"piuma": C.materiale("fodera", "#E6D9BC"), "carta": C.materiale("fodera_2", "#D2C096")}
        c.mats = [tinte.get(m.name, m) for m in c.mats]      # fodera più scura: uova, ghiaccio e latte ci si staccano
        scena("cassetto-%s%d" % (or_, n), or_, [(c, M, True), fondo], (x, y, w, hh))


def g_sfondi():
    for t in C.TEMPI:
        for or_, w, h, q in (("v", 3.7, 1.0, 90), ("o", 1.08, 3.7, 90)):
            c = C.sfondo(t, w, h)
            scatta("sfondo-%s-%s" % (t, or_), [(c, DI_FRONTE)], q=q, spess=0, taglia=(-w / 2 + .03, w / 2 - .03, .03, h - .03), intera=1)


GRUPPI = {"cose1": g_cose(0, 12), "cose2": g_cose(12, 24), "cose3": g_cose(24, 35), "cose4": g_cose(35, 46), "disco": g_disco, "scene": g_scene, "casa": g_casa, "cassetti": g_cassetti, "sfondi": g_sfondi}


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
