# -*- coding: utf-8 -*-
"""
Balla sul Tronco - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                    # tutto
    python sprite.py tronco oggetti     # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py avversari:orsa     # solo gli sprite del gruppo il cui nome contiene «orsa»

Riusa costruisci.py (stessi modelli) e scrive in .prove/tronco-sprite/grezzi/ (o in USCITA=<cartella>) un PNG
trasparente per sprite e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py li
impacchetta e inserisci.py li mette nella pagina.

LA VISTA è quella di scena.png: ortografica, dall'alto di 40 gradi; le rive a 14 gradi, come nella scena.

LE MISURE, in punti del canvas verticale (360 x 640) per unità di modello:
  KS = 73,2          tronco, freccia, ghiaccio, spruzzi, papera, boe, pontile
  K  = 73,2 x 0,89   personaggi e bottoni
  KR = 62,5          rive e pubblico: 10,4 unità = 650 punti, quanto basta anche al canvas orizzontale

IL TRONCO non è fatto di fotogrammi: è la sua corteccia SROTOLATA, 120 gradi di giro (poi il disegno si ripete), presa
una fascia alla volta con la camera sempre di fronte alla fascia. Il canvas la riavvolge a strisce, all'angolo che vuole.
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
from costruisci import B, Costruttore, I4, Rx, Ry, Rz, Sc, T, Tu, mat, materiale, rad  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "tronco-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
FILI = int(os.environ.get("FILI", "0"))
KS, KR = 73.2, 62.5
K = KS * .89
PX = float(os.environ.get("PX", "2.4"))        # pixel per punto dei personaggi
META, FILTRO = {}, ""
TILT = [40.0]
R = C.RAGGI["grosso"]
PELO = R * 2 / 3                               # quanto il tronco sta sotto il pelo dell'acqua (per il grosso, 0,30)

# ---------------------------------------------------------------------------
# Pose aggiunte o ritoccate per leggersi a misura di telefono
# ---------------------------------------------------------------------------
P = C.POSE
# chi spinge indica col braccio di DENTRO, verso la freccia sul tronco: la mano di fuori in aria vuol dire solo «saluto»
for _p in ("spinge_fondo", "spinge_noi"):
    P[_p] = C._specchio(P[_p])
P["spinge_fondo"].update(lean=10, bs=((.42, -.30, .42), (.78, -.55, .92), "indica"))
P["spinge_noi"].update(lean=8, bs=((.46, .45, -.20), (.78, .95, -.62), "indica"))
P["saluta"].update(bd=((.36, .02, .48), (.44, .02, 1.12), "aperta"))
# saluta anche da storto: prima lo diceva solo una posa dritta
P["saluta_noi"] = dict(P["saluta"], lean=30, testa=(-44, 0, 7), roll=5, ps=(-.04, 0, 14), pd=(-.04, 0, 14), bd=((.40, -.30, .40), (.52, -.62, .98), "aperta"))
P["saluta_fondo"] = dict(P["saluta"], lean=-32, testa=(0, 0, 7), roll=4, ps=(.05, .06, -38), pd=(.05, .06, -38), bd=((.36, .10, .48), (.46, .30, 1.10), "aperta"))
# quasi in acqua ma saluta ancora: verso il fondo la spinta all'indietro si vede poco, quindi si torce di lato, alza un piede e sbraccia col braccio di dentro
P["saluta_molto_fondo"] = dict(P["saluta"], lean=-38, crouch=.04, roll=17, testa=(14, 0, -12), espr="panico", ps=(.40, .32, -42), pd=(.06, .06, -38), apre=.10,
                               bs=((.52, .20, -.06), (1.0, .40, -.20), "aperta"), bd=((.34, .08, .50), (.40, .20, 1.12), "aperta"))
P["pende_noi"].update(lean=31, testa=(-36, 0, 0))
P["pende_fondo"].update(lean=-28, ps=(.04, .06, -34), pd=(.04, .06, -34))
# il mulinello serve in tutti e due i versi
P["mulinello"].update(lean=41, testa=(-50, 0, -16))
P["mulinello_fondo"] = dict(lean=-38, crouch=.04, roll=-15, testa=(16, 0, 14), espr="panico", ps=(.06, .06, -38), pd=(.40, .32, -42), apre=.10,
                            bs=((.50, .25, -.16), (.92, .50, -.42), "aperta"), bd=((.52, .20, .04), (1.0, .40, .14), "aperta"))    # mai la mano in aria: è solo del saluto
P["molto_noi"].update(lean=42)
DOPPIE = ["saluta_noi", "saluta_fondo", "saluta_molto_fondo", "mulinello_fondo"]
POSE_AVV = C.POSE_AVVERSARIO + DOPPIE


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
    if tipo == "fascia":                        # dritta dalla camera: le fasce del tronco si uniscono senza giunte; il chiaroscuro lo dà il canvas
        C.mondo(sc, "#F3E9D2", 0.95)
        C.luce("sole", 1.9, "#FFF0D2", direzione=(0, math.cos(rad(TILT[0])), -math.sin(rad(TILT[0]))), ang=30)
        return
    if tipo in ("riva", "notte"):               # la luce della scena, girata come la riva (che lì è inclinata di 26 gradi)
        q = lambda d: tuple(Rx(26).to_3x3() @ Vector(d))
        if tipo == "notte":
            C.mondo(sc, "#C9D6F0", 0.62)
            C.luce("luna", 1.3, "#DCE6FF", direzione=q((-0.5, 0.62, -0.95)), ang=12)
            return
        C.mondo(sc, "#F3E9D2", 0.70)
        C.luce("sole", 2.2, "#FFE6BC", direzione=q((0.62, 0.62, -0.95)), ang=8)
        C.luce("riempimento", 0.5, "#DCE8EE", direzione=q((-0.6, 0.9, -0.5)), ang=30)
        return
    C.mondo(sc, "#F3E9D2", 0.70)
    C.luce("sole", 2.5, "#FFE6BC", direzione=(0.55, 0.75, -0.95), ang=5)
    C.luce("riempimento", 0.8, "#E2ECF2", direzione=(-0.6, 0.9, -0.4), ang=30)


def alto(p):
    return p[1] * math.sin(rad(TILT[0])) + p[2] * math.cos(rad(TILT[0]))


def camera(x0, x1, v0, v1, u, rx=None, ry=None):
    sc = bpy.context.scene
    si, co = math.sin(rad(TILT[0])), math.cos(rad(TILT[0]))
    rx, ry = rx or max(8, math.ceil((x1 - x0) * u - 1e-6)), ry or max(8, math.ceil((v1 - v0) * u - 1e-6))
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


def pelo_acqua(z):
    """Quello che sta sotto il pelo dell'acqua non si vede: un piano che buca l'immagine."""
    me = bpy.data.meshes.new("pelo")
    me.from_pydata([(-30, -30, z), (30, -30, z), (30, 30, z), (-30, 30, z)], [], [[0, 1, 2, 3]])
    ob = C.oggetto(me)
    ob.is_holdout = True
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def scatta(nome, c, k=KS, px=2.0, ancora=(0, 0, 0), punti=None, luce="scena", spess=C.SPESS, contorno=True, taglia=None, acqua=None, **extra):
    """k = punti per unità; px = pixel per punto; taglia = bordi esatti in x; acqua = quota del pelo dell'acqua."""
    if FILTRO not in nome:
        return
    if contorno:
        C.pronto(c, spess)
    C.svuota_scena()
    luci(luce)
    C.oggetto(c.mesh(nome))
    vv = [c.v[i] for i in {i for f in c.f for i in f}]
    m = 0.03
    x0, x1 = taglia or (min(p[0] for p in vv) - m, max(p[0] for p in vv) + m)
    v0, v1 = min(alto(p) for p in vv) - m, max(alto(p) for p in vv) + m
    if acqua is not None:
        pelo_acqua(acqua)
    u = px * k
    rx, ry = camera(x0, x1, v0, v1, u)
    a = Vector(ancora)
    META[nome] = {"u": round(px, 4), "ancora": [round((a.x - x0) * u, 2), round((v1 - alto(a)) * u, 2)], **extra}
    if punti:
        META[nome]["punti"] = {n: [round((p[0] - a.x) * k, 1), round((alto(a) - alto(p)) * k, 1)] for n, p in punti.items()}
    scrivi(nome)
    print("  %-28s %4dx%-4d" % (nome, rx, ry), flush=True)


def fetta(c, tieni):
    """Un Costruttore con le sole facce per cui tieni(i, centro) è vero."""
    q = Costruttore()
    q.mats, q.v = list(c.mats), list(c.v)
    for i, f in enumerate(c.f):
        cen = sum((Vector(c.v[k]) for k in f), Vector()) / len(f)
        if tieni(i, cen):
            q.f.append(f)
            q.m.append(c.m[i])
            q.bordo.append(c.bordo[i])
    return q


# ---------------------------------------------------------------------------
# PERSONAGGI
# ---------------------------------------------------------------------------
def punti_corpo(nome, posa):
    S, Q, U, H, _ = C.giunti(nome, posa)
    G = C._giro_tuffo(nome, posa)
    out = {"testa": G @ H @ Vector((0, -.1, 0)), "vita": G @ U @ Vector((0, 0, S["collo"] * .4))}
    for s, k, n in ((-1, "bs", "manoS"), (1, "bd", "manoD")):
        g = Q[k][1]
        out[n] = G @ U @ (Vector((s * S["sp"][0], 0, S["sp"][1])) + Vector((s * g[0], -g[1], g[2])) * S["br"] * 1.12)
    return out


BOTTONI_Z = (.06, .25, .44)                    # più larghi che nel modello: nove punti l'uno, a contarli bastano gli occhi
IN_FILA = {"molto_noi": (.02, 11.5), "pende_noi": (.08, 11.5)}   # piegato in due la barba coprirebbe tutto: stanno in fila sulla pancia (quota, passo in punti)


def punti_bottoni(posa):
    S, _, U, _, _ = C.giunti("berengario", posa)
    G, out = C._giro_tuffo("berengario", posa), []
    guarda = Vector((0, -math.cos(rad(40)), math.sin(rad(40))))
    for z in BOTTONI_Z:
        p = C.su_corpo(S["prof"], S["sy"], 0, IN_FILA.get(posa, (z,))[0], .022)
        q = C.su_corpo(S["prof"], S["sy"], 0, z + .02, .022) - C.su_corpo(S["prof"], S["sy"], 0, z - .02, .022)
        M = G @ U @ T(p) @ Rx(-math.degrees(math.atan2(q.y, q.z)))
        w = M.translation
        n = M.to_3x3() @ Vector((0, -1, 0))
        out.append([round(w.x * K, 1), round(-alto(w) * K, 1), round(max(.62, n.dot(guarda)), 2)])
    if posa in IN_FILA:
        for i, b in enumerate(out):
            b[0], b[1] = round(b[0] + (i - 1) * IN_FILA[posa][1], 1), round(b[1] - abs(i - 1) * 1.6, 1)
    return out


def g_berengario():
    for posa in C.POSE_BERENGARIO:
        for m in C.MUTANDONI:
            scatta("berengario-%s%s" % (posa.replace("_", "-"), "" if m == "rossi" else "-" + m), C.persona("berengario", posa, mutandoni=m), K, PX, punti=punti_corpo("berengario", posa),
                   lean=P[posa]["lean"], **({"bottoni": punti_bottoni(posa)} if m == "rossi" else {}))
    for n, col in (("acceso", "ottone_chiaro"), ("spento", "ottone_spento")):
        c = Costruttore()
        C.D(c, 0, 0, 0, .074, .030, col, 14, r2=.060)
        for a in (-.021, .021):
            C.E(c, a, -.031, 0, .011, .006, .011, "cuoio_scuro", seg=5, an=3, cont=False)
        TILT[0] = 0
        scatta("bottone-" + n, c, K, 5.0, spess=.018)
        TILT[0] = 40.0


def g_avversari():
    for n in C.AVVERSARI:
        for posa in POSE_AVV:
            scatta("%s-%s" % (n, posa.replace("_", "-")), C.persona(n, posa), K, PX, punti=punti_corpo(n, posa), lean=P[posa]["lean"] * (.8 if n == "gemelli" else 1))


# ---------------------------------------------------------------------------
# TRONCO
# ---------------------------------------------------------------------------
LUNGO = 6.9                        # la corteccia srotolata è lunga quanto serve in orizzontale; in verticale se ne usa il centro
FASCE = 16
RIGA = 11                          # px di altezza per fascia: 16 x 11 = 176 px per 120 gradi


def g_tronco():
    vero = C.LUNGO
    u = RIGA / (2 * R * math.sin(rad(60 / FASCE)))
    C.LUNGO = LUNGO + .40          # le estremità smussate restano fuori
    C.COL.update(scorticato="#C4965C", vena="#94632F")
    C.RAGGI["sottile"] = R         # stessa scala per tutte e due: il raggio lo mette il canvas
    for tipo in ("grosso", "sottile"):
        if FILTRO not in "corteccia-srotolata-" + tipo:
            continue
        assi, vera = [], C._placca

        def spia(c, r, x0, x1, a0, a1, alt, col, *q, **w):
            if col.startswith("corteccia") and tipo == "grosso":
                assi.append([x0, x1, a0, a1])
            if col == "scorticato_2":          # le vene del legno: sul liscio sono loro a far vedere che il tronco gira
                r, alt, col = R, .006, "vena"
            return vera(c, r, x0, x1, a0, a1, alt, col, *q, **w)
        C._placca = spia
        C.tronco(tipo, 0)
        C._placca = vera
        largo = round(LUNGO * u)
        for k in range(FASCE):
            phi = 120 - (k + .5) * 120 / FASCE
            c = C.tronco(tipo, (40 - phi) / C.PASSO)
            for x, a, w, da in (((-2.95, 60, .40, 22), (2.75, 28, .44, 26), (2.35, 96, .30, 16)) if tipo == "grosso" else ()):      # altro muschio per il tronco lungo
                for g in range(3):
                    A = 40 - phi + g * 120 + a
                    C._placca(c, R, x, x + w, A, A + da, .055, "muschio", 2, sm=.05)
                    C._placca(c, R, x + w * .25, x + w * .7, A + da * .25, A + da * .75, .085, "muschio_2", 1, cont=False, sm=.03)
            if tipo == "sottile":
                rng = random.Random(4)
                for q in range(26):
                    x, w, a = rng.uniform(-3.4, 2.6), rng.uniform(.35, .9), q % 6 * 20 + rng.uniform(-3, 12)
                    for g in range(3):
                        A = 40 - phi + g * 120 + a
                        C._placca(c, R, x, x + w, A, A + rng.choice((2.5, 4)), .006, "vena", 1, cont=False, sm=.015)
            C.pronto(c, .013)
            C.svuota_scena()
            luci("fascia")
            C.oggetto(c.mesh("fascia"))
            m = R * math.cos(rad(40))
            h = R * math.sin(rad(60 / FASCE))
            camera(-LUNGO / 2, LUNGO / 2, m - h, m + h, u, largo, RIGA)
            scrivi("fascia-%s-%02d" % (tipo, k))
        # le assi della corteccia grossa, in px della striscia, per staccarle una alla volta; una sola delle tre ripetizioni
        ret = []
        for x0, x1, a0, a1 in assi:
            if a0 >= 120:
                continue
            ret.append([round((x0 - .012 + LUNGO / 2) * u), round((120 - a1 - 1.2) / 120 * FASCE * RIGA), round((x1 - x0 + .024) * u), round((a1 - a0 + 2.4) / 120 * FASCE * RIGA)])
        META["corteccia-srotolata-" + tipo] = {"u": round(u / KS, 4), "ancora": [largo / 2, 0], "fasce": FASCE, "gradi": 120, **({"assi": ret} if ret else {})}
        print("  corteccia-srotolata-" + tipo, largo, FASCE * RIGA, flush=True)
    C.LUNGO = vero
    l = vero / 2 - .20
    c = C.tronco("grosso", 0)
    for s, n in ((-1, "sx"), (1, "dx")):
        scatta("punta-" + n, fetta(c, lambda i, p: p.x * s > l and "muschio" not in c.mats[c.m[i]].name), KS, 2.4, (s * l, 0, PELO), acqua=PELO, spess=.014)
    for n, v in (("su", 1), ("giu", -1)):
        c = C.freccia("grosso", 0, v)
        un = len(c.f) // 6           # due colori per tre ripetizioni: si tiene solo la prima
        scatta("freccia-" + n, fetta(c, lambda i, p: i // un in (0, 3)), KS, 2.8, (0, 0, R), contorno=False)
    # ghiaccio srotolato: visto dritto, copre 46 gradi per parte, come nel motore (il doppio dell'arco in cui fa effetto è 50)
    c = Costruttore()
    giro = [(1.0, 0), (.86, .5), (.40, .95), (-.15, .80), (-.62, 1.0), (-1.0, .35), (-.88, -.35), (-.45, -.95), (.1, -.78), (.62, -1.0), (.95, -.55)]
    n = len(giro)
    for q, dr, col in ((1.0, .055, "ghiaccio"), (.62, .070, "ghiaccio_2")):
        v = [C._su_tronco(R, 0, 0, dr)]
        for j in (.33, .66, 1.0):
            v += [C._su_tronco(R, a * .74 * q * j, b * 46 * q * j, dr) for a, b in giro]
        v += [C._su_tronco(R, a * .78 * q, b * 48 * q, -.02) for a, b in giro]
        f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        for j in range(3):
            f += [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for i in range(n)]
        c.aggiungi(v, f, materiale(col, col, rough=.2), contorno=q == 1.0)
    TILT[0] = 0
    scatta("ghiaccio", c, KS, 2.0, (0, 0, R), luce="fascia", spess=.016)
    TILT[0] = 40.0


# ---------------------------------------------------------------------------
# OGGETTI
# ---------------------------------------------------------------------------
def pontile():
    c = Costruttore()
    for i in range(5):
        B(c, 0, -.44 + .22 * i, .20, 1.35, .20, .07, ("legno", "anello")[i % 2], .012)
    for x in (-.55, .55):
        Tu(c, [(x, -.50, -.3), (x, -.50, .38)], .06, "corteccia", 7)
    return c


def g_oggetti():
    for i in range(3):
        scatta("spruzzo-%d" % i, C.spruzzo(i), KS, 1.7)
        scatta("scaglia-%d" % i, C.corteccia(i), KS, 2.2, (0, 0, .03))
    for p in C.POSE_PAPERA:
        scatta("papera-" + p, C.papera(p), KS, 2.0, (0, 0, .06), acqua=.06)
    for t in ("tonda", "alta"):
        scatta("boa-" + t, C.boa(t), KS, 1.8, (0, 0, .08), acqua=.08)
    for p in C.POSE_BARCHETTA:
        scatta("barchetta-" + p, C.barchetta(p), 61.5, 2.2, (0, 0, .05), acqua=.05, punti={"gong": (.45, -.05, .70)})
    scatta("pontile", pontile(), 61.5, 1.8, acqua=0, punti={"posto": (-.28, -.06, .235), "cartello": (.34, .24, .235)})
    TILT[0] = 18.0
    for n in C.AVVERSARI:
        scatta("cartello-" + n, C.cartello(n), 50, 2.2, punti={"ritratto": (0, -.08, 1.12)})
    scatta("medaglia", C.medaglia(), 90, 2.0, (0, 0, .36))
    TILT[0] = 40.0


# ---------------------------------------------------------------------------
# RIVE: lontano e medio in un pezzo solo (la camera è ferma), il pubblico e la sponda davanti
# ---------------------------------------------------------------------------
PXR = 1.55


def g_rive():
    TILT[0] = 14.0
    taglia = (-C.MEZZA, C.MEZZA)
    for n in C.RIVE:
        C._MAT.clear()
        notte = n == "lanterne"
        s = C.riva(n)
        c = s["lontano"]
        c.unisci(s["medio"])
        scatta("riva-" + n, c, KR, PXR, luce="notte" if notte else "riva", contorno=False, taglia=taglia)
        scatta("sponda-" + n, s["vicino"], KR, PXR, luce="notte" if notte else "riva", contorno=False, taglia=taglia, acqua=0)
    for notte in (False, True):
        for p, q in (("fermo", "fermo"), ("braccia_alzate", "su")):
            scatta("pubblico-%s%s" % (q, "-notte" if notte else ""), C.pubblico(p, 9, notte), KR, PXR, luce="notte" if notte else "riva", contorno=False, taglia=taglia)
    TILT[0] = 40.0


GRUPPI = {"berengario": g_berengario, "avversari": g_avversari, "tronco": g_tronco, "oggetti": g_oggetti, "rive": g_rive}


def principale():
    global FILTRO
    os.makedirs(USCITA, exist_ok=True)
    for voce in sys.argv[1:] or list(GRUPPI):
        nome, _, FILTRO = voce.partition(":")
        META.clear()
        nuova_scena()
        print(voce, flush=True)
        GRUPPI[nome]()
        f = os.path.join(USCITA, "meta-%s%s.json" % (nome, "-" + FILTRO if FILTRO else ""))
        json.dump(META, open(f, "w"), indent=1)


if __name__ == "__main__":
    principale()
