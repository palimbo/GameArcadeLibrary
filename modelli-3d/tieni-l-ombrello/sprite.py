# -*- coding: utf-8 -*-
"""
Tieni l'Ombrello! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                       # tutto
    python sprite.py ermengarda ombrelli   # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py facciate:torre        # solo gli sprite del gruppo il cui nome contiene «torre»

Riusa costruisci.py (stessi modelli) e scrive in .prove/ombrello-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA è di fronte, ortografica, con la camera 4 gradi sopra l'orizzonte (come scena.png); le facciate a 0 gradi,
perché un piano sia alto esattamente 108 punti e i moduli si ripetano senza giunte.

LE MISURE sono quelle del motore, in punti del mondo per unità di modello:
  K = 76,5   Ermengarda, ombrello, ostacoli, piazza (Ermengarda alta 92, ombrello largo 122, filo largo 138)
  KF = 90    facciate, finestre, vicini, selciato (facciata 360, piano 108)
  150 / 2,2  la lancetta, lunga 150 dal perno alla punta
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
sys.dont_write_bytecode = True
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import B, Costruttore, D, E, I4, Rx, Ry, Rz, Sc, T, Tu, mat, materiale, rad, stile, tornio  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "ombrello-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
K, KF, K_LANCETTA, K_COSE = 76.5, 90.0, 150 / 2.2, 96.0
PIEDI = 46                         # Motore.PIEDI: quanto i piedi stanno sotto il centro del corpo
META, FILTRO = {}, ""
TILT = [4.0]

# contorno più chiaro per chi sta alla finestra: quello viola scuro è solo di Ermengarda e di ciò che fa male
C.COL["contorno_vicini"] = "#8E7BAE"
C.SPESS_OSTACOLO = .025            # 1,9 punti: gli ostacoli si leggono per primi


def tinte_quiete():
    """Vetri chiari, persiane e tegole vicine al muro: lo sfondo deve restare sotto agli ostacoli."""
    C.COL.update(vano="#CFC2E2", vano_2="#DACFE8", cipria_4="#EBB9BA", cipria_3="#F2C6BF", verdino="#CBD5BD", verdino_2="#BDCDB4", fiorellino="#F1AFBD",
                 celestino="#D6DFE2", celestino_2="#CBD7DD", burro_4="#EBD29A", coppo="#F0C6B0", coppo_2="#ECBCA4", coppo_3="#F4D0BC", calce_3="#F3D0B9",
                 giunto="#C5B4E2", quadrante="#EFE7F9")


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


def luci(tipo="scena"):
    sc = bpy.context.scene
    if tipo == "frontale":                      # simmetrica: lancette e ombrelli girano senza che cambi la luce
        C.mondo(sc, "#EEEAF8", 0.70)
        C.luce("sole", 1.8, "#FFF2E0", direzione=(0, 1, -0.35), ang=15)
        return
    if tipo == "facciata":                      # tranquilla e senza lato: i moduli si possono anche specchiare
        C.mondo(sc, "#EFEAFA", 0.74)
        C.luce("sole", 1.55, "#FFF1DE", direzione=(0, 1, -0.55), ang=22)
        return
    C.mondo(sc, "#E2E2F8", 0.70)
    C.luce("sole", 2.1, "#FFEFDA", direzione=(0.55, 1.0, -0.62), ang=8)
    C.luce("riempimento", 0.7, "#C9D6F6", direzione=(-0.7, 0.8, -0.15), ang=30)


def alto(p):
    return p[1] * math.sin(rad(TILT[0])) + p[2] * math.cos(rad(TILT[0]))


def camera(x0, x1, v0, v1, u):
    sc = bpy.context.scene
    si, co = math.sin(rad(TILT[0])), math.cos(rad(TILT[0]))
    rx, ry = max(8, math.ceil((x1 - x0) * u - 1e-6)), max(8, math.ceil((v1 - v0) * u - 1e-6))
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type, cd.ortho_scale, cd.clip_start, cd.clip_end = "ORTHO", max(rx, ry) / u, 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = Vector((x0 + rx / u / 2, 0, 0)) + Vector((0, si, co)) * (v1 - ry / u / 2) + Vector((0, -co, si)) * 60
    cam.rotation_euler = (rad(90 - TILT[0]), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return rx, ry


def scrivi(nome):
    bpy.context.scene.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)


def scatta(nome, c, k=K, px=2.2, ancora=(0, 0, 0), punti=None, luce="scena", spess=None, colore="contorno", taglia=None, **extra):
    """k = punti del mondo per unità; px = pixel per punto; taglia = bordi esatti in x, per ciò che si affianca; spess = contorno (altrimenti quello del modello)."""
    if FILTRO not in nome:
        return
    if spess and not getattr(c, "contornato", False):
        c.contorna(spess, colore, pari=not getattr(c, "stoffa", False))
        c.contornato = True
    C.pronto(c)
    C.svuota_scena()
    luci(luce)
    C.oggetto(c.mesh(nome))
    vv = [c.v[i] for i in {i for f in c.f for i in f}]
    m = 0.03
    x0, x1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m)
    v0, v1 = min(alto(p) for p in vv) - m, max(alto(p) for p in vv) + m
    u = px * k
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    META[nome] = {"u": px, "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)], **extra}
    if punti:
        META[nome]["punti"] = {n: [round((p[0] - a.x) * k, 1), round((alto(a) - alto(p)) * k, 1)] for n, p in punti.items()}
    scrivi(nome)
    print("  %-26s %4dx%-4d" % (nome, rx, ry), flush=True)


def fetta(c, scelte):
    """Un Costruttore con le sole facce scelte (indici)."""
    q = Costruttore()
    q.mats, q.v = list(c.mats), list(c.v)
    for i in scelte:
        q.f.append(c.f[i])
        q.m.append(c.m[i])
        q.bordo.append(c.bordo[i])
    return q


# ---------------------------------------------------------------------------
# ERMENGARDA: corpo, due gambe, cappello e borsetta separati, così li muove il canvas
# ---------------------------------------------------------------------------
# sporta a sinistra: il corpo penzola dall'altra parte ma la mano che tiene l'ombrello resta la destra, e l'ombrello non salta
C.POSE["sporta_sx"] = dict(espr="felice", dx=((.36, -.06, .80), (.39, -.14, 1.00)), sx=((-.36, -.05, .56), (-.42, -.12, .50)),
                           gambe=(((-.04, -.05, .14), (.03, .03, .02)), ((.14, -.02, .15), (.21, .04, .05))), piedi=(55, 55), testa=(0, -14), gonna=0,
                           borsa=("sx", -10), ruota=(0, -15, 0), inclina=-10, piuma=20)
# nell'atterrata la mano libera saluta: è la posa del traguardo
SPEZZATE = ["plana", "sporta", "sporta_sx", "picchiata", "tulipano"]
INTERE = ["capitombolo", "atterrata", "fontana"]
SP_E = .019                        # 1,45 punti: il contorno della protagonista si legge anche in orizzontale


def g_ermengarda():
    vera, M_borsa = C.borsetta, []
    C.borsetta = lambda c, M: M_borsa.append(M.copy())
    perno = {}

    def misure(posa):
        """Il modello senza borsetta e la funzione che porta un punto della posa «in piedi» dove è finito nel modello."""
        P = C.POSE[posa]
        c = C.ermengarda(posa)
        r = P.get("ruota", (0, 0, 0))
        G = T((0, 0, .5)) @ Rx(r[0]) @ Ry(r[1]) @ T((0, 0, -.5))
        giu = (G @ Vector(P["dx"][1])).z - c.mano.z
        return P, c, (lambda p: G @ Vector(p) - Vector((0, 0, giu))), r[1], giu

    _, _, dove, _, _ = misure("plana")
    base = K * alto(dove((0, 0, .5)))                                      # altezza del perno (vita) sui piedi, da «plana»
    for posa in SPEZZATE + INTERE:
        M_borsa.clear()
        P, c, dove, giro, giu = misure(posa)
        nomi = [c.mats[m].name for m in c.m]
        ng = min(i for i, n in enumerate(nomi) if n in ("lenzuolo", "ottanio"))
        h0, h1 = nomi.index("ottanio_scuro"), max(i for i, n in enumerate(nomi) if n == "borsetta_scura") + 1
        spezza, togli = posa in SPEZZATE, posa in SPEZZATE and posa != "picchiata"      # nella picchiata il cappello lo tiene la mano
        testa = Rx(P["testa"][0]) @ Ry(P["testa"][1])
        inTesta = lambda p: dove(C.attorno((0, 0, .70), testa) @ Vector(p))
        bm = M_borsa[0]
        su = bm.to_3x3() @ Vector((0, 0, 1))
        pb = bm.translation - Vector((0, 0, giu))                           # la borsetta si attacca dopo la rotazione
        A = dove((0, 0, .5))
        nome = posa.replace("_", "-")
        punti = {"mano": c.mano, "borsa": pb, "cappello": inTesta((0, .005, 1.005)), "testa": inTesta((0, -.02, .865)), "ancaS": dove((-.10, 0, .30)), "ancaD": dove((.10, 0, .30))}
        restano = [i for i in range(len(c.f)) if not (spezza and i < ng) and not (togli and h0 <= i < h1)]
        scatta("corpo-" + nome, fetta(c, restano), K, 3.0, A, punti, spess=SP_E, gradi={"cappello": round(giro + P["testa"][1], 1), "borsa": round(math.degrees(math.atan2(su.x, su.z)), 1), "ombrello": c.inclina},
               spezzata=int(spezza), conCappello=int(not togli))
        if spezza:
            for s, a, b in (("S", 0, ng // 2), ("D", ng // 2, ng)):
                scatta("gamba%s-%s" % (s, nome), fetta(c, range(a, b)), K, 2.8, dove((-.10 if s == "S" else .10, 0, .30)), spess=SP_E)
        perno[posa] = round(K * alto(A), 1)
    # cappello: fermo e col vento da sotto (piuma dritta)
    for nome, piuma in (("cappello", 0), ("cappello-vento", 62)):
        salva = dict(C.POSE["plana"])
        C.POSE["plana"].update(testa=(0, 0), piuma=piuma)
        _, c, dove, _, _ = misure("plana")
        nomi = [c.mats[m].name for m in c.m]
        h0, h1 = nomi.index("ottanio_scuro"), max(i for i, n in enumerate(nomi) if n == "borsetta_scura") + 1
        scatta(nome, fetta(c, range(h0, h1)), K, 3.0, dove((0, .005, 1.005)), spess=SP_E)
        C.POSE["plana"].clear()
        C.POSE["plana"].update(salva)
    C.borsetta = vera
    c = Costruttore()
    vera(c, I4)
    scatta("borsetta", c, K, 2.6, spess=SP_E)
    META["_ermengarda"] = {"perno": round(PIEDI - base, 2), "altezze": perno}      # il perno sta tanto sotto il centro del motore


# ---------------------------------------------------------------------------
# OMBRELLI: sette stati per quattro fantasie, più il chiuso arancio e quello rosso, uguali per tutte
# ---------------------------------------------------------------------------
def _mezza(a, b, k):
    (pa, qa, za), (pb, qb, zb) = C.CUPOLA[a], C.CUPOLA[b]
    m = lambda x, y: x + (y - x) * k
    return [(m(p[0], q[0]), m(p[1], q[1])) for p, q in zip(pa, pb)], m(qa, qb), m(za, zb)


STATI = ["chiuso", "quarto", "mezzo", "trequarti", "aperto", "ribalta", "tulipano"]


def g_ombrelli():
    C.CUPOLA["quarto"] = _mezza("chiuso", "mezzo", .5)
    C.CUPOLA["trequarti"] = _mezza("mezzo", "aperto", .55)
    p, q, z = _mezza("aperto", "tulipano", .55)
    C.CUPOLA["ribalta"] = ([(r * (1.12 if i < 2 else 1), h) for i, (r, h) in enumerate(p)], q, z)
    # la coccinella vira al rosa e l'arancia alla crema: il rosso e l'arancio pieni sono solo del pericolo
    C.COL.update(corallo="#EF86A0", corallo_scuro="#A9486E", polpa="#FFE3AE", polpa_2="#FFF0CF", scorza="#F6D08E")
    for f in C.FANTASIE:
        for s in STATI:
            c = C.ombrello(s, f)
            c.trasforma(Rx(8))
            c.stoffa = s in ("chiuso", "quarto")                            # tele a pieghe strette: contorno senza punte
            cima = max(alto(v) for v in c.v)
            scatta("ombrello-%s-%s" % (f, s), c, K, 2.6, punti={"cima": (0, 0, cima)}, luce="frontale", spess=.017)
    veri, prof = dict(C.COL), C.CUPOLA["chiuso"]
    nomi = ("magenta", "magenta_2", "magenta_scuro", "borsetta")
    for nome, tinte, gonfio in (("arancio", ("#FF7A12", "#FF8A1F", "#BE5206", "#FFF6E3"), .30), ("rosso", ("#E3262E", "#F23A3A", "#97101F", "#FFF6E3"), .58)):
        for n, t in zip(nomi, tinte):
            C._MAT.pop(n, None)
            C._MAT[n] = materiale("%s_%s" % (nome, n), t, .7, emis=.10)
        # anche la forma cambia: la tela si gonfia, e nel rosso l'orlo scappa in fuori
        P, pg, al = _mezza("chiuso", "mezzo", gonfio)
        if nome == "rosso":
            P = [(P[0][0] * 1.22, P[0][1] + .03)] + P[1:]
        C.CUPOLA["chiuso"] = (P, pg, al)
        c = C.ombrello("chiuso", "magenta")
        c.trasforma(Rx(8))
        marcate, n0 = list(c.bordo), len(c.v)                                # contorno doppio: scuro e poi chiaro, solo per il pericolo
        c.contorna(.050, "contorno_chiaro", pari=False)
        c.v[n0:] = [(x, y + .08, z) for x, y, z in c.v[n0:]]
        c.bordo = marcate + [False] * (len(c.f) - len(marcate))
        c.stoffa = True
        scatta("ombrello-" + nome, c, K, 2.6, spess=.018, punti={"cima": (0, 0, max(alto(v) for v in c.v))}, luce="frontale")
        for n in nomi:
            C._MAT.pop(n, None)
    C.CUPOLA["chiuso"] = prof
    C.COL.update(veri)


# ---------------------------------------------------------------------------
# OSTACOLI E COSE
# ---------------------------------------------------------------------------
def comignolo():
    """Con la mensola di mattoni che lo regge al muro: sotto l'origine, più stretta, non fa parte dell'ostacolo."""
    c = C.comignolo()
    for j, w in enumerate((.42, .30, .16)):
        B(c, 0, .04, -.045 - .075 * j, w, .30, .078, "mattone" if j % 2 else "mattone_2", .012)
    return c


def g_ostacoli():
    for p in C.PANNI:
        for v in (False, True):
            scatta("filo-%s%s" % (p, "-piega" if v else ""), C.filo(p, v), K, 2.0)
    for g in ("piccolo", "grande"):
        scatta("vaso-" + g, C.vaso(g), K, 2.1)
    scatta("piccioni", C.piccioni(False), K, 2.1)
    C_ferro = Costruttore()                     # il posatoio rimasto vuoto dopo la botta
    Tu(C_ferro, [(-.62, 0, .10), (.62, 0, .10)], .026, "ferro", 6)
    for s in (-1, 1):
        Tu(C_ferro, [(s * .50, .0, .10), (s * .50, .03, .0)], .020, "ferro", 6)
        E(C_ferro, s * .63, 0, .10, .036, .036, .036, "ferro", seg=7, an=5)
    scatta("posatoio", stile(C.alla_base(C_ferro), "ostacolo"), K, 1.8)
    for i in (0, 1):
        c = Costruttore()
        C._piccione(c, True, I4, 1, i)
        scatta("piccione-volo-%d" % i, stile(c, "ostacolo"), K * .95, 2.0, (0, 0, .16))
    scatta("camino", comignolo(), K, 2.1, punti={"bocca": (0, 0, .93)})
    scatta("tenda", C.tenda_righe(), K, 2.1)
    scatta("lancetta", C.lancetta(), K_LANCETTA, 2.1, luce="frontale", spess=.024)
    for n, f in C.COSE.items():
        c = f()
        z = max(p[2] for p in c.v) / 2
        scatta(n, c, K_COSE, 2.3, (0, 0, z))


# ---------------------------------------------------------------------------
# VICINI, con la loro finestra per ogni quartiere
# ---------------------------------------------------------------------------
def schiaccia(c, k):
    """Riduce le sporgenze: ombre corte e muri tranquilli."""
    c.v = [(x, y * k, z) for x, y, z in c.v]
    return c


def g_vicini():
    for n in C.VICINI:
        for p in C.POSE_VICINO:
            c = C.vicino(n, p)
            scatta("vicino-%s-%s" % (n, p), c, KF, 2.1, punti={"mano": c.mano}, spess=.014, colore="contorno_vicini")
    tinte_quiete()
    for q in C.QUARTIERI:
        for n in ("vano", "vano_2", "cipria_4", "celestino", "coppo_3"):
            C._MAT.pop(n, None)
        c = Costruttore()
        C._finestra(c, 0, q, z=0, w=.70, h=.80, aperte=q != "torre")
        TILT[0] = 0
        scatta("finestra-" + q, stile(schiaccia(c, .5), "sfondo"), KF, 2.0, luce="facciata")
        TILT[0] = 4.0


# ---------------------------------------------------------------------------
# PIAZZA, cesto, terrazzo, paese lontano
# ---------------------------------------------------------------------------
def orologio():
    """Senza lancette: le gira il canvas con l'ora vera del mercato."""
    vero = C.Tu
    C.Tu = lambda c, pti, r, col, *a, **k: None if col == "inchiostro" else vero(c, pti, r, col, *a, **k)
    c = C.orologio()
    C.Tu = vero
    return c


def terrazzo():
    """La cima della casa: cornicione, due pezzi di balaustra, vasi e il trampolino da cui ci si butta. Il piano è a z = 0."""
    c = Costruttore()
    B(c, 0, .05, -.10, 4.0, .60, .20, "calce_2", .02, cont=False)
    B(c, 0, .08, -.245, 4.0, .50, .10, "calce_3", .015, cont=False)
    for k in range(14):
        B(c, -1.86 + .286 * k, -.14, -.25, .10, .14, .10, "calce_2", .012, cont=False)
    for s in (-1, 1):
        B(c, s * 1.33, .16, .40, 1.34, .12, .07, "calce_2", .012, cont=False)
        for k in range(7):
            c.aggiungi(*tornio([(0, .045), (.10, .065), (.24, .034), (.36, .05)], 8), mat("calce_3"), M=T((s * (.76 + .19 * k), .16, 0)), contorno=False)
        B(c, s * .66, .16, .23, .13, .15, .46, "calce_2", .015, cont=False)
        E(c, s * .66, .16, .52, .08, .08, .08, "calce_2", seg=9, an=6, cont=False)
    for x, k in ((-1.55, 1.0), (1.72, .85)):                                # vasi, chiari come lo sfondo
        c.aggiungi(*tornio([(0, .09), (.17, .13), (.18, .15), (.22, .15), (.23, .11)], 10), mat("cipria_4"), M=T((x, -.08, 0)) @ Sc(k, k, k), contorno=False)
        for a, r in ((-.09, .10), (.09, .10), (0, .13)):
            E(c, x + a * k, -.10, .32 * k + (.05 if a == 0 else 0), r * k, .09, .11 * k, "verdino" if a else "verdino_2", seg=8, an=6, cont=False)
    B(c, 0, -.30, -.012, .56, .50, .045, "tenda_1", .012, cont=False)       # trampolino
    B(c, 0, -.552, -.012, .56, .02, .050, "crema", .004, cont=False)
    return stile(c, "sfondo")


def g_piazza():
    c = Costruttore()
    for x in (-4, 0, 4):
        c.unisci(C.selciato(), T((x, 0, 0)))
    scatta("selciato", stile(c, "sfondo"), KF, 1.6, (0, -.60, .40), taglia=(-2, 2))
    scatta("panchina", C.panchina(), K, 1.9, spess=.018, punti={"sedile": (0, -.1, .40)})
    for p in C.POSE_SAGRAMORO:
        scatta("sagramoro-" + p.replace("_", "-"), C.sagramoro(p), K, 2.3, spess=.018, punti={"testa": (0, -.02, 1.0)})
    f = C.fontana()
    scatta("fontana", f, K, 2.0, spess=.018, punti={"acqua": (0, -.3, .36)})
    # solo il bordo davanti della vasca: copre chi ci sta seduto
    f = C.fontana()
    davanti = []
    for i, q in enumerate(f.f):
        n = f.mats[f.m[i]].name
        y, z = sum(f.v[k][1] for k in q) / len(q), max(f.v[k][2] for k in q)
        if (n == "conchiglia" and y < -.12 and z < .45) or (n == "acqua" and z < .45 and y < -.30):
            davanti.append(i)
    scatta("fontana-davanti", fetta(f, davanti), K, 2.0, spess=.018)
    scatta("bancarella", C.bancarella(), K, 1.9, spess=.018, punti={"tendone": (0, .1, 1.16)})
    scatta("tendone", C.tendone(False), K, 1.9)
    scatta("tendone-sfondato", C.tendone(True), K, 1.9, punti={"buco": (0, -.5, .05)})
    scatta("orologio", orologio(), K, 2.0, spess=.018, punti={"quadrante": (0, -.13, 1.88)})
    scatta("cesto", C.cesto(), K, 2.0, spess=.018, punti={"fondo": (0, 0, .08), "corda": (0, 0, 2.0), "orlo": (0, 0, .44)})
    scatta("terrazzo", terrazzo(), KF, 1.8, luce="facciata")
    scatta("paese", C.profilo_paese(), 48, 1.3)


# ---------------------------------------------------------------------------
# FACCIATE: un piano per immagine, 360 x 108 punti, opache; più il quadrante della Torre
# ---------------------------------------------------------------------------
PX_MURO = 2.0
SCHIACCIA = {"balconi": .45, "panni": .45, "tetti": .42, "torre": .40}


def nudo(q):
    """Un piano di solo muro: sta dietro alle finestre dei vicini, che possono stare a qualunque altezza."""
    c = Costruttore()
    C._muro(c, q)
    if q == "tetti":
        C._coppi(c, .045, 2, seme=5)
    elif q != "torre":                          # niente cornicione, che la finestra taglierebbe a metà
        c = Costruttore()
        c.aggiungi(*C.scatola(C.LARGO, .10, C.PIANO), mat(C.TINTE[q][0]), M=T((0, .05, C.PIANO / 2)), contorno=False)
    return stile(c, "sfondo")


def modulo(q, t):
    if t == "nudo":
        return nudo(q)
    c = C.modulo(q, t)
    if (q, t) == ("balconi", "liscio"):         # il rampicante finisce dentro il piano
        tieni = [i for i, f in enumerate(c.f) if not (c.mats[c.m[i]].name in ("verdino", "verdino_2", "fiorellino") and max(c.v[k][2] for k in f) > 1.12)]
        c = stile(fetta(c, tieni), "sfondo")
    if (q, t) == ("tetti", "liscio"):           # falda più lunga ma non più sporgente
        schiaccia(c, .55)
    return c


def g_facciate():
    tinte_quiete()
    TILT[0] = 0
    for q in C.QUARTIERI:
        for t in C.TIPI_MODULO + ["nudo"]:
            nome = "muro-%s-%s" % (q, t)
            if FILTRO not in nome:
                continue
            C.svuota_scena()
            luci("facciata")
            for dz in (-1, 0, 1):               # sopra e sotto solo muro: ogni piano può stare accanto a ogni altro
                c = modulo(q, t) if dz == 0 else nudo(q)
                C.oggetto(schiaccia(c, SCHIACCIA[q]).mesh("m"), T((0, 0, dz * C.PIANO)))
            u = PX_MURO * KF
            camera(-2, 2, 0, C.PIANO, u)
            sc = bpy.context.scene
            sc.render.resolution_x, sc.render.resolution_y = round(4 * u), round(C.PIANO * u)
            META[nome] = {"u": PX_MURO, "ancora": [0, 0], "muro": q}
            scrivi(nome)
            print("  " + nome, flush=True)
    scatta("quadrante", schiaccia(C.quadrante_grande(), .5), 156 / 1.75, 1.3, (0, 0, 1.75), luce="facciata")
    TILT[0] = 4.0


GRUPPI = {"ermengarda": g_ermengarda, "ombrelli": g_ombrelli, "ostacoli": g_ostacoli, "vicini": g_vicini, "piazza": g_piazza, "facciate": g_facciate}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    base = dict(C.COL)
    for voce in sys.argv[1:] or list(GRUPPI):
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        C.COL.clear()
        C.COL.update(base)
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        f = os.path.join(USCITA, "meta-%s.json" % nome)
        vecchi = json.load(open(f)) if FILTRO and os.path.exists(f) else {}
        vecchi.update(META)
        json.dump(vecchi, open(f, "w"), indent=1)


if __name__ == "__main__":
    principale()
