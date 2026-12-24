# -*- coding: utf-8 -*-
"""
Via la Tovaglia! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py fosco oggetti       # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py tovaglie:lunga      # solo le tovaglie il cui nome contiene «lunga»
    python sprite.py fondali:lago        # solo i fondali il cui nome contiene «lago»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/tovaglia-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo trasparente per
ogni fotogramma e meta.json con ancore, punti, griglie e ombre. Poi atlante.py li impacchetta
e inserisci.py li mette nella pagina del gioco.

Punto di vista: quello di scena.png, ma ortografico. La camera guarda in avanti (+Y) e in basso
di 30 gradi: con P px per unità, un punto (x, y, z) sta a
    X = x0 + x * P        Y = y0 - (y * 0,5 + z * 0,866) * P
dove (x0, y0) è il punto a terra sotto il centro del tavolo. Luce di mattina dall'alto a sinistra.

Le ombre NON sono negli sprite: per ognuno si salvano i poligoni della mesh proiettati sul piano
d'appoggio lungo il sole, e atlante.py ne fa uno sprite a parte (ombra-<nome>).
Le tovaglie si renderizzano col tavolo in «holdout»: quello che il tavolo copre resta trasparente,
quindi tavolo + tovaglia disegnati uno sull'altro combaciano al pixel.
"""
import json
import math
import os
import sys
import base64
import struct
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge --prova e --uscita da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, T, Sc, Rx, Ry, Rz, scatola, quad, materiale, misto  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "tovaglia-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "48"))
ELEV = 30.0
KY, KZ = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
U = 200                            # px dell'immagine per unità: 2 px per px del canvas verticale
SOLE = Vector((0.55, 0.42, -1.0))  # verso cui va la luce (come in scena.png)
H = C.H_TAV
META = {}
FILTRO = ""

# Le due inquadrature: P = px del canvas per unità, (x0, y0) = a terra sotto il centro del tavolo.
VISTE = {
    "v": dict(W=360, H=640, P=100, x0=180, y0=430, tavolo="tondo"),
    "o": dict(W=640, H=360, P=116, x0=320, y0=312, tavolo="lungo"),
}
# Fosco mentre tira: piedi (x, y) a terra, giro, scala (K_FOSCO è già dentro lo sprite)
K_FOSCO = 1.16
GIRO_FOSCO = 142
FOSCO_POSTO = {
    "tondo": dict(k=1.0, pronto=(-0.95, -2.75), strappo=(-0.80, -3.30)),
    "lungo": dict(k=0.8, pronto=(-2.15, -2.00), strappo=(-2.05, -1.95)),
}


# ---------------------------------------------------------------------------
# scena, luce, camera
# ---------------------------------------------------------------------------
def nuova_scena(campioni=None):
    sc = C.nuova_scena(campioni or CAMPIONI)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    C.mondo(sc, "#E2DDF6", 0.62)
    luci()
    return sc


def luci(k=1.0, davanti=1.0):
    """Sole di mattina da sinistra e, davanti, una luce fresca che schiarisce i visi."""
    C.luce("sole", 2.3 * k, "#FFF6E2", direzione=tuple(SOLE), ang=5)
    C.luce("cielo", 0.7 * k * davanti, "#EDE6FF", direzione=(-0.35, 0.8, -0.45), ang=40).data.use_shadow = False


def piano_uv(p):
    """Punto del mondo -> (u, v) sullo schermo in unità, v verso l'alto."""
    return p[0], p[1] * KY + p[2] * KZ


def camera_orto(u0, u1, v0, v1, k):
    """Camera che inquadra il rettangolo dato; ritorna (w, h) in px."""
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((u1 - u0) * k)), max(8, math.ceil((v1 - v0) * k))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.clip_start, cd.clip_end = 0.01, 400
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    uc, vc = u0 + rx / k / 2, v1 - ry / k / 2
    cam.location = Vector((uc, 0, 0)) + Vector((0, KY, KZ)) * vc - Vector((0, KZ, -KY)) * 60
    cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def poligoni_ombra(c, z0=0.0):
    """Facce del modello schiacciate sul piano z0 lungo il sole: [[alfa, [u, v, u, v, ...]], ...]."""
    out = []
    for fa, mi in zip(c.f, c.m):
        n = c.mats[mi].name
        if n == "contorno" or n.startswith("fiamma") or n == "fumo":
            continue
        a = 0.35 if n.startswith("vetro") else 1.0
        pts = []
        for i in fa:
            x, y, z = c.v[i]
            h = max(0.0, z - z0)
            pts += [round(x + SOLE.x * h, 3), round((y + SOLE.y * h) * KY, 3)]
        out.append([a, pts])
    return out


def scatta(nome, c, punti=None, ombra=True, extra=None, u=U, ancora=(0, 0, 0), holdout=None, margine=0.03, luce=1.0, davanti=1.0):
    """Un modello (Costruttore) -> uno sprite. ancora e punti in coordinate del modello."""
    sc = C.svuota_scena()               # toglie gli oggetti, non i materiali
    luci(luce, davanti)
    C.oggetto(c.mesh(nome))
    if holdout is not None:
        hb = C.oggetto(holdout.mesh("holdout"))
        hb.is_holdout = True
    uv = [piano_uv(p) for p in c.v]
    u0, u1 = min(p[0] for p in uv) - margine, max(p[0] for p in uv) + margine
    v0, v1 = min(p[1] for p in uv) - margine, max(p[1] for p in uv) + margine
    rx, ry = camera_orto(u0, u1, v0, v1, u)

    def px(p):
        a, b = piano_uv(p)
        return [round((a - u0) * u, 2), round((v1 - b) * u, 2)]
    voce = {"u": u, "ancora": px(ancora)}
    if punti:
        voce["punti"] = {k: px(p) for k, p in punti.items()}
    if ombra:
        voce["ombra"] = poligoni_ombra(c)
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# FOSCO
# ---------------------------------------------------------------------------
TESTA_MONDO = {"pronto": (-6, -112, 0), "strappo": (-16, -108, -10)}


def matrice_fosco(tipo, posa):
    q = FOSCO_POSTO[tipo]
    k = K_FOSCO * q["k"]
    return T((*q[posa], 0)) @ Rz(GIRO_FOSCO) @ Sc(k, k, k)


def mani_fosco(tipo, posa):
    """Dove sono le mani (punto di mezzo) in coordinate del tavolo."""
    F = matrice_fosco(tipo, posa)
    m = C.POSE_FOSCO[posa]["mani"]
    return (F @ Vector(m[0]) + F @ Vector(m[1])) / 2


def g_fosco():
    pose = [("fosco-pronto", "pronto", GIRO_FOSCO, {}), ("fosco-strappo", "strappo", GIRO_FOSCO, {}),
            ("fosco-attesa", "attesa", 0, {}), ("fosco-mani-nei-capelli", "mani_nei_capelli", 0, {}),
            ("fosco-inchino-0", "inchino", 24, dict(inclina=22, bacino=(0, 0.10, 0.77), testa=(-8, 0, 0), occhi=(1.0, 1.0),
                                                     mani=((-0.12, -0.36, 0.98), (0.56, -0.02, 1.02)))),
            ("fosco-inchino-1", "inchino", 24, {}), ("fosco-lavapiatti", "lavapiatti", 12, {})]
    for nome, posa, giro, par in pose:
        if posa in TESTA_MONDO:
            par = dict(par, testa_mondo=TESTA_MONDO[posa])
        c = C.fosco(posa, **par)
        R = Rz(giro) @ Sc(K_FOSCO, K_FOSCO, K_FOSCO)
        c.trasforma(R)
        m = par.get("mani") or C.POSE_FOSCO[posa]["mani"]
        a, b = R @ Vector(m[0]), R @ Vector(m[1])
        scatta(nome, c, {"mani": (a + b) / 2}, davanti=1.5)


# ---------------------------------------------------------------------------
# OGGETTI SULLA TAVOLA
# ---------------------------------------------------------------------------
# larghezza della base (diametro d'appoggio), altezza, attrito indicativo: li usa il gioco
BASI = {"piatto": 0.38, "calice": 0.30, "bottiglia": 0.25, "brocca": 0.30, "zuppiera": 0.34, "candelabro": 0.38,
        "torta-1": 0.80, "torta-2": 0.60, "torta-3": 0.40, "sposini": 0.26, "piramide": 0.90, "vassoio": 0.76}


def base(nome, c, alta=None):
    return {"base": BASI[nome], "alto": round(alta if alta is not None else max(p[2] for p in c.v), 3)}


def _inclina(raggio, gradi):
    """Come C.inclina, ma con i gradi negativi si appoggia sull'altro bordo e pende verso -X."""
    return C.attorno((raggio if gradi >= 0 else -raggio, 0, 0), Ry(gradi))


def g_oggetti():
    C.inclina = _inclina
    for nome, fn in (("piatto", C.piatto), ("bottiglia", C.bottiglia), ("vassoio", C.vassoio)):
        c = fn()
        scatta(nome, c, extra=base(nome, c))
    for nome, fn, gradi in (("calice", C.calice, (0, 15, 30)), ("brocca", C.brocca, (0, 15, 30, -15, -30)),
                            ("zuppiera", C.zuppiera, (0, 15, 30)), ("candelabro", C.candelabro, (0, 15, 30))):
        for g in gradi:
            c = fn(g)
            n = nome if g == 0 else "%s-%s%d" % (nome, "sx" if g < 0 else "", abs(g))
            alto = base(nome, fn(0))
            alto["gradi"] = g
            scatta(n, c, extra=alto, ombra=(g == 0))
    scatta("candelabro-spento", C.candelabro(0, accese=False), extra=base("candelabro", C.candelabro(0)), ombra=False)
    for i in range(3):
        c = C.strato_torta(i)
        scatta("torta-%d" % (i + 1), c, extra=base("torta-%d" % (i + 1), c, C.STRATI_TORTA[i][1]), ombra=False)
    c = C.sposini()
    scatta("sposini", c, extra=base("sposini", c), ombra=False)
    META["torta-1"]["ombra"] = poligoni_ombra(C.torta())      # l'ombra è quella della torta intera
    for n, onda in (("piramide", 0.0), ("piramide-onda", 1.0)):
        c = C.piramide(onda)
        scatta(n, c, extra=base("piramide", c), ombra=(onda == 0))


_vetro = C.vetro


def g_rotti():
    C.vetro = lambda: materiale("vetro_rotto", misto("vetro", "celeste", 0.3), rough=0.2, alpha=0.62)     # i cocci si devono vedere
    for n, fn in (("piatto-rotto", C.piatto_rotto), ("calice-rotto", C.calice_rotto), ("bottiglia-rotta", C.bottiglia_rotta),
                  ("brocca-rotta", C.brocca_rotta), ("zuppiera-rotta", C.zuppiera_rotta), ("torta-spiaccicata", C.torta_spiaccicata),
                  ("candelabro-caduto", C.candelabro_caduto)):
        scatta(n, fn())
    for n, col, s in (("macchia-vino", "vino", 3), ("macchia-acqua", "acqua", 5), ("macchia-minestra", "minestra", 9)):
        scatta(n, C.macchia(col, s), ombra=False)
    # la piramide rotta: coppe coricate sul vassoio e qualche coccio
    c = Costruttore()
    C.girato(c, [(0, 0.36, materiale("argento", rough=0.3, metal=0.2)), (0.02, 0.38, materiale("argento"))], 16, M=Sc(1.2, 0.5, 1))
    c.contorna(C.BORDO)
    for x, y, g, r in ((-0.38, 0.02, 20, 88), (0.02, 0.10, 150, 92), (0.42, -0.05, -30, 88)):
        b = Costruttore()
        C.bicchiere(b, Rz(g) @ Ry(r))
        b.appoggia()
        c.unisci(b, T((x, y, 0.03)))
    c.unisci(C.calice_rotto(), T((0.02, -0.26, 0.0)) @ Sc(0.75, 0.75, 0.75))
    scatta("piramide-rotta", c)
    # il branzino da solo: vola in testa allo zio
    c = Costruttore()
    C.branzino(c, Matrix.Identity(4))
    c.trasforma(Rx(35))
    c.contorna(C.BORDO)
    scatta("branzino", c, ombra=False)
    C.vetro = _vetro


# ---------------------------------------------------------------------------
# GATTO, INVITATI, NASTRI
# ---------------------------------------------------------------------------
def g_gatto():
    for k in range(4):                     # il respiro è simmetrico: 0 1 2 3 2 1
        scatta("gatto-dorme-%d" % k, C.gatto("dorme_%d" % k).trasforma(Rz(12)), extra={"base": 0.55, "alto": 0.3}, ombra=(k == 0))
    scatta("gatto-occhio", C.gatto("occhio_aperto").trasforma(Rz(12)), ombra=False)
    for k in range(6):                     # cammina verso destra
        scatta("gatto-cammina-%d" % k, C.gatto("cammina_%d" % k).trasforma(Rz(66)), ombra=(k == 0))
    scatta("gatto-stiracchia", C.gatto("si_stiracchia").trasforma(Rz(66)))


def g_invitati():
    for chi in C.INVITATI:
        for posa, n in zip(C.POSE_INVITATO, ("tranquillo", "occhi", "applauso-0", "applauso-1")):
            c = C.invitato(chi, posa)
            k = C.INVITATI[chi]["scala"]
            scatta("%s-%s" % (chi, n), c, {"testa": (0, 0, (C.Z_TESTA + C.R_TESTA) * k)}, ombra=False, davanti=1.8)
    scatta("zio-branzino", C.invitato("zio", "tranquillo", pesce=True), {"testa": (0, 0, C.Z_TESTA + C.R_TESTA)}, ombra=False, davanti=1.8)
    META["sposo-tranquillo"]["ombra"] = poligoni_ombra(C.invitato("sposo"))


def g_nastri():
    for n, posa, fase in (("nastri-0", "calmi", None), ("nastri-1", "si_alzano", None),
                          ("nastri-vento-0", "vento", 0), ("nastri-vento-1", "vento", 1), ("nastri-vento-2", "vento", 2)):
        c = C.nastri(posa)
        if fase:                           # la stoffa sventola: un'onda che corre lungo il nastro
            v = []
            for x, y, z in c.v:
                d = max(0.0, x - 0.09)
                if d and z > 0.4:
                    z += 0.13 * min(1, d * 1.6) * math.sin(6.5 * d - fase * 2 * math.pi / 3)
                v.append((x, y, z))
            c.v = v
        scatta(n, c, ombra=False)


# ---------------------------------------------------------------------------
# TAVOLI E TOVAGLIE
# ---------------------------------------------------------------------------
def u_tavolo(tipo):
    return 150 if tipo == "tondo" else 174        # 1,5 px per px del canvas nelle due inquadrature


def g_tavoli():
    for tipo in ("tondo", "lungo"):
        c = C.tavolo(tipo)
        scatta("tavolo-" + tipo, c, {"piano": (0, 0, H)}, u=u_tavolo(tipo))
        c.unisci(C.tovaglia(tipo, "tesa"))
        META["tavolo-" + tipo]["ombra_vestito"] = poligoni_ombra(c)


def griglia(c, nx, ny, passo=2):
    """I nodi della stoffa sullo schermo, uno ogni «passo»: Int16 in base64, terne (u, -v, vicinanza)
    in millesimi di unità dall'ancora. Riga 0 = lembo davanti, colonna 0 = sinistra."""
    out = []
    for j in range(0, ny + 1, passo):
        for i in range(0, nx + 1, passo):
            x, y, z = c.v[j * (nx + 1) + i]
            a, b = piano_uv((x, y, z))
            out += [round(a * 1000), round(-b * 1000), round((-y * KZ + z * KY) * 1000)]
    return {"nx": nx // passo, "ny": ny // passo, "p": base64.b64encode(struct.pack("<%dh" % len(out), *out)).decode("ascii")}


FASI = [("tesa", "tesa"), ("tirata", "tirata"), ("arricciata", "arricciata"), ("a_mezz_aria", "aria"), ("via", "via"), ("a_terra", "terra")]


PRESA_DX = (1.75, -2.05, 0.62)        # dove finisce, a destra, il lembo lungo mentre viene tirato
PRESA_DX_VOLO = (-0.9, -2.2, 0.75)    # e quando la tovaglia è già volata via


def larga_presa(c, d, nx):
    """La tovaglia lunga si tira per tutto il lembo, non per un punto: a sinistra segue le mani di
    Fosco (c), a destra PRESA_DX (d), in mezzo si passa dall'una all'altra."""
    c.v = [tuple(Vector(p).lerp(Vector(q), (i % (nx + 1)) / nx)) for i, (p, q) in enumerate(zip(c.v, d.v))]


def g_tovaglie():
    materiale("stoffa_bagnata", "bagnata", rough=0.45)       # meno lucida che in scena.png: niente facce bianche
    materiale("orlo_bagnato", "bagnata_2", rough=0.45)
    for tipo, corto in (("tondo", "tonda"), ("lungo", "lunga")):
        nx, ny = (40, 42) if tipo == "tondo" else (56, 32)
        for variante, kw in (("", {}), ("-bagnata", dict(bagnata=True)), ("-piega", dict(piega=True))):
            for k, (fase, nf) in enumerate(FASI):
                nome = "tovaglia-%s%s-%s" % (corto, variante, nf)
                if FILTRO not in nome or (variante == "-piega" and k > 2) or (nf == "terra" and tipo == "lungo"):
                    continue
                pr = mani_fosco(tipo, "pronto" if k < 2 else "strappo")
                if nf == "terra":
                    pr = Vector((0, 0, 0))
                c = C.tovaglia(tipo, fase, presa=tuple(pr), **kw)
                if tipo == "lungo" and k > 0:
                    larga_presa(c, C.tovaglia(tipo, fase, presa=PRESA_DX if k < 3 else PRESA_DX_VOLO, **kw), nx)
                hold = C.tavolo(tipo) if k < 3 else None
                scatta(nome, c, None if nf in ("tesa", "terra") else {"presa": tuple(pr)}, ombra=(nome == "tovaglia-tonda-terra"),
                       u=u_tavolo(tipo), holdout=hold, luce=0.62, extra={"griglia": griglia(c, nx, ny)})


# ---------------------------------------------------------------------------
# FONDALI (4 x 2 inquadrature), a tutto schermo
# ---------------------------------------------------------------------------
def pavimento(tipo, y0=-5.0, y1=9.0, larga=9.0):
    c = Costruttore()
    m1, m2 = materiale("legno"), materiale("legno_2")
    if tipo == "scacchi":
        n, m = int(larga / 0.5), int((y1 - y0) / 0.5)
        for i in range(n):
            for j in range(m):
                x, y = -larga / 2 + 0.5 * i, y0 + 0.5 * j
                c.aggiungi(*quad((x, y, 0), (x + 0.5, y, 0), (x + 0.5, y + 0.5, 0), (x, y + 0.5, 0)), m1 if (i + j) % 2 else m2, contorno=False)
    else:
        for j in range(int((y1 - y0) / 0.35)):
            y = y0 + 0.35 * j
            c.aggiungi(*quad((-larga / 2, y, 0), (larga / 2, y, 0), (larga / 2, y + 0.35, 0), (-larga / 2, y + 0.35, 0)), m1 if j % 2 else m2, contorno=False)
    return c


def prato_corto(y1):
    """Il prato fino a y1, senza i ciuffi che finirebbero nell'acqua."""
    c, d = C.prato(16, -7, y1), Costruttore()
    for fa, mi in zip(c.f, c.m):
        if max(c.v[i][1] for i in fa) <= y1 + 1e-6:
            d.aggiungi([c.v[i] for i in fa], [list(range(len(fa)))], c.mats[mi], contorno=False)
    return d


def cielo(y):
    """Un cielo chiaro in tre fasce, in fondo a tutto."""
    c = Costruttore()
    for k, t in enumerate((0.80, 0.70, 0.60)):
        c.aggiungi(*quad((-9, y, -3 + 0.0 + 2.2 * k), (9, y, -3 + 2.2 * k), (9, y, -0.8 + 2.2 * k), (-9, y, -0.8 + 2.2 * k)),
                   materiale("cielo_%d" % k, misto("celeste", "bianco", t), emis=0.35), contorno=False)
    return c


def fondale(nome, v):
    """Lista di (Costruttore, matrice). Il centro del tavolo è nell'origine."""
    vert = v == "v"
    if nome == "giardino":
        roba = [(C.prato(16, -7, 16), Matrix.Identity(4))]
        if vert:
            roba += [(C.pergola(6.4, 1.4, 2.75), T((0, 3.5, 0))), (C.siepe(10), T((0, 5.0, 0))), (C.lucine(5.0, 9, 0.5), T((0, 3.0, 2.15))),
                     (C.sedia(), T((-1.45, 3.35, 0)) @ Rz(20)), (C.tavolo_regali(), T((1.35, 3.9, 0)) @ Sc(0.8, 0.8, 0.8))]
        else:
            roba += [(C.pergola(6.6, 1.3, 1.70), T((0, 2.35, 0))), (C.siepe(10), T((0, 3.0, 0))), (C.lucine(5.6, 11, 0.3), T((0, 1.9, 1.30))),
                     (C.tavolo_regali(), T((1.25, 2.2, 0)) @ Sc(0.75, 0.75, 0.75))]
        return roba
    if nome == "lago":
        roba = [(prato_corto(2.0 if vert else 1.45), Matrix.Identity(4))]
        roba += [(C.fondale_lago(), T((0.35, 4.3, -0.07)) @ Sc(0.95, 1.75, 1.0)) if vert else (C.fondale_lago(), T((0, 2.65, -0.07)))]
        roba.append((cielo(9.0 if vert else 5.0), Matrix.Identity(4)))
        return roba
    if nome == "salone":
        return [(pavimento("scacchi"), Matrix.Identity(4)), (C.fondale_salone(), T((0, 2.6 if vert else 0.95, -0.07)))]
    return [(pavimento("doghe"), Matrix.Identity(4)), (C.fondale_veranda(), T((-1.55 if vert else -0.75, 2.6 if vert else 0.95, -0.07)))]


def g_fondali():
    for nome in ("giardino", "lago", "salone", "veranda"):
        for v, q in VISTE.items():
            n = "fondale-%s-%s" % (nome, v)
            if FILTRO not in n:
                continue
            sc = nuova_scena(CAMPIONI)
            for c, M in fondale(nome, v):
                C.oggetto(c.mesh("f"), M)
            sc.render.film_transparent = False
            k = q["P"] * 1.5
            camera_orto(-q["x0"] / q["P"], (q["W"] - q["x0"]) / q["P"], -(q["H"] - q["y0"]) / q["P"], q["y0"] / q["P"], k)
            sc.render.resolution_x, sc.render.resolution_y = round(q["W"] * 1.5), round(q["H"] * 1.5)
            sc.render.filepath = os.path.join(USCITA, n + ".png")
            bpy.ops.render.render(write_still=True)
            META[n] = {"fondale": nome, "vista": v}
            print("  " + n, flush=True)


GRUPPI = {"fosco": g_fosco, "oggetti": g_oggetti, "rotti": g_rotti, "gatto": g_gatto, "invitati": g_invitati,
          "nastri": g_nastri, "tavoli": g_tavoli, "tovaglie": g_tovaglie, "fondali": g_fondali}


def scena_json():
    """Le due inquadrature con le misure che servono al gioco."""
    out = {}
    for v, q in VISTE.items():
        t = q["tavolo"]
        a, b, r = C.TAVOLI[t]
        f = FOSCO_POSTO[t]

        def px(x, y, z):
            return [round(q["x0"] + x * q["P"], 1), round(q["y0"] - (y * KY + z * KZ) * q["P"], 1)]
        out[v] = dict(q, piano=px(0, 0, H), fosco={"k": f["k"], "pronto": px(*f["pronto"], 0), "strappo": px(*f["strappo"], 0)})
    return out


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    mp = os.path.join(USCITA, "meta.json")
    if os.path.exists(mp):
        META.update(json.load(open(mp)))
    for a in sys.argv[1:] or list(GRUPPI):
        g, _, FILTRO = a.partition(":")
        if g not in GRUPPI:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s)" % (g, ", ".join(GRUPPI)))
        print("==", a, flush=True)
        nuova_scena()
        GRUPPI[g]()
        META["_scena"] = scena_json()
        json.dump(META, open(mp, "w"))
    print("fatto: %d immagini in %s" % (len(META) - 1, USCITA))


if __name__ == "__main__":
    principale()
