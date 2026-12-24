# -*- coding: utf-8 -*-
"""
Etciù, Zenzero! - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py zenzero volo        # solo i gruppi nominati (vedi GRUPPI)
    python sprite.py appoggi:cassa       # solo gli sprite del gruppo il cui nome contiene «cassa»

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/etciu-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo trasparente per ogni
fotogramma e un meta-<gruppo>.json: gruppi diversi si possono lanciare insieme. Poi atlante.py
li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: di fronte, ortografico, alzato di 10 gradi: un filo di piano si vede sempre.
Le misure sono in METRI DI GIOCO e già sullo schermo: la corte è larga 8 e un modulo di sfondo
è alto 64/9 = 7,111. I personaggi e le raccolte sono ingranditi (K) perché si leggano sul telefono:
la scala è già dentro lo sprite. Punti e linee: metri dall'ancora, x a destra, y IN GIÙ.
"""
import json
import math
import os
import sys
import bpy                         # prima di mathutils, che sta dentro bpy
from mathutils import Matrix, Vector

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge --prova e --uscita da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import Costruttore, T, Sc, Ry, scatola, prisma, cilindro, materiale  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "etciu-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
CAMPIONI_FONDI = int(os.environ.get("CAMPIONI_FONDI", "48"))
ELEV = 10.0
KY, KZ = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
DENSITA = 1.25                     # moltiplica la risoluzione di tutti gli sprite (non degli sfondi)
U = 100 * DENSITA                  # px dell'immagine per metro (2,8 px per px del canvas verticale)
LARGA = 8.0                        # larghezza della corte in metri di gioco
KF = LARGA / 9                     # i moduli di sfondo sono larghi 9: si riducono
PASSO = 8 * KF                     # 7,111: passo di ripetizione degli sfondi
U_FONDO = 90                       # 720 x 640 px per modulo
BORDO_FONDO = 4                    # px ripetuti sopra e sotto, per le giunte
META = {}
FILTRO = ""

# ingrandimento dei modelli rispetto alle misure di costruisci.py
K = {"zenzero": 1.25, "nonna": 1.2, "mercante": 1.0, "tessitrice": 1.05, "scimmietta": 1.45, "compagno": 1.6,
     "candita": 1.6, "pepe-rosa": 1.35, "spezia": 1.1, "cesto": 1.0, "lampada": 1.0, "cuscino": 1.7,
     "girandola": 1.15, "nuvola": 1.25, "fazzoletto": 1.45}


# ---------------------------------------------------------------------------
# scena, luce, camera
# ---------------------------------------------------------------------------
def nuova_scena(campioni=None):
    sc = C.nuova_scena(campioni or CAMPIONI)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    C.mondo(sc, "#C9C6F2", 0.58)
    piatta(C.bordo())
    return sc


def piatta(m):
    """Colore pieno che non dipende dalla luce: il bordo d'appoggio resta #FFD98A, il cielo non prende ombre."""
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = m.diffuse_color
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Specular IOR Level"].default_value = 0.0


def luci(k=1.0):
    """Luna chiara dall'alto a sinistra, e da sotto la luce calda delle lampade sulla pancia."""
    C.sole("luna", 2.15 * k, "#FFF6EC", (0.50, 0.75, -0.70), 8)
    C.sole("festa", 0.85 * k, "#FFC98C", (-0.30, 0.85, 0.45), 30).data.use_shadow = False


def luci_fondo():
    C.mondo(bpy.context.scene, "#8E88DA", 0.55)
    C.sole("luna", 1.5, "#C8CCFF", (0.45, 0.75, -0.60), 6)
    C.sole("festa", 0.8, "#FFD9A6", (-0.35, 0.9, 0.12), 25)


def uv(p):
    """Punto del modello -> (u, v) sullo schermo in unità, v verso l'alto."""
    return p[0], p[1] * KY + p[2] * KZ


def camera_orto(u0, u1, v0, v1, k):
    """Camera che inquadra il rettangolo dato (unità); ritorna (w, h) in px."""
    sc = bpy.context.scene
    rx, ry = max(8, math.ceil((u1 - u0) * k - 1e-4)), max(8, math.ceil((v1 - v0) * k - 1e-4))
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


def scatta(nome, c, ancora=(0, 0, 0), punti=None, linea=None, k=1.0, u=U, extra=None, margine=0.03, finestra=None, luce=1.0):
    """Un modello (Costruttore) -> uno sprite. ancora, punti e linea in coordinate del modello;
    k = ingrandimento; nel json escono in metri di gioco dall'ancora, y in giù."""
    if FILTRO not in nome:
        return
    sc = C.svuota_scena()               # toglie gli oggetti, non i materiali
    luci(luce)
    C.oggetto(c.mesh(nome), Sc(k))
    q = [uv(p) for p in c.v]
    if finestra:
        u0, u1, v0, v1 = finestra
    else:
        u0, u1 = min(p[0] for p in q) * k - margine, max(p[0] for p in q) * k + margine
        v0, v1 = min(p[1] for p in q) * k - margine, max(p[1] for p in q) * k + margine
    rx, ry = camera_orto(u0, u1, v0, v1, u)
    a0, b0 = uv(ancora)

    def metri(p):
        a, b = uv(p)
        return [round((a - a0) * k, 3), round((b0 - b) * k, 3)]
    voce = {"u": u, "ancora": [round((a0 * k - u0) * u, 2), round((v1 - b0 * k) * u, 2)]}
    if punti:
        voce["punti"] = {n: metri(p) for n, p in punti.items()}
    if linea:
        voce["linea"] = [metri(p) for p in linea]
    voce.update(extra or {})
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-30s %4dx%-4d" % (nome, rx, ry), flush=True)


# ---------------------------------------------------------------------------
# ZENZERO: sempre senza proboscide e senza fazzoletti, che il gioco disegna a parte
# ---------------------------------------------------------------------------
def nodi_coda(P):
    """Quattro punti della coda dove annodare i fazzoletti (stesse formule di C.zenzero)."""
    s, sz = P["gonf"], P["gonf"] * P["schiaccia"]
    sl = s * (1 + (1 - P["schiaccia"]) * 0.55)
    cz, cd = 0.04 + 0.38 * sz, P["coda"]
    p1 = Vector((0.46 * sl, 0.20, cz - 0.17 * sz + 0.02 * cd))
    p2 = Vector((0.46 * sl + 0.17, 0.12, cz - 0.10 * sz + 0.12 * cd))
    p3 = Vector((0.46 * sl + 0.33, 0.08, cz + 0.05 * sz + 0.24 * cd))
    p4 = Vector((0.46 * sl + 0.40, 0.07, cz + 0.22 * sz + 0.34 * cd))
    return [p1.lerp(p2, 0.25), p4, p2.lerp(p3, 0.45), p3.lerp(p4, 0.35)]


def zenzero(nome, posa, volo=False):
    if FILTRO not in nome:
        return
    P = C.POSE_ZENZERO[posa]
    c = C.zenzero(posa, 0)
    R = C.attorno(C.CENTRO_ZENZERO, Ry(P["ruota"])) if P["ruota"] else Matrix.Identity(4)
    H = c.perno @ T((0, 0.335, 0.03))                 # il centro della testa
    asse = H.to_3x3() @ Vector((1, 0, 0))
    centro = tuple(C.CENTRO_ZENZERO) if volo else (0, 0, 0.04 + 0.38 * P["gonf"] * P["schiaccia"] + 0.16)
    punti = {"perno": c.perno.to_translation(), "centro": centro, "testa": H @ Vector((0, -0.05, 0.31))}
    for i, p in enumerate(nodi_coda(P)):
        punti["coda%d" % (i + 1)] = R @ (p + Vector((0, -0.03, 0)))
    tipo, ang = P["tromba"]
    extra = {"giro": round(math.degrees(math.atan2(-asse.z, asse.x)), 1), "proboscide": tipo, "angolo": ang if tipo == "puntata" else 0,
             "scalaTesta": round(1 + 0.30 * (P["gonf"] - 1), 3)}
    scatta(nome, c, ancora=centro if volo else (0, -0.15, 0), punti=punti, k=K["zenzero"], u=115 * DENSITA, extra=extra)


def g_zenzero():
    for i in range(5):
        zenzero("zenzero-gonfio-%d" % i, "gonfio_%d" % i)
    for p in ("seduto", "starnuto", "atterraggio", "stordito", "impolverato", "felice"):
        zenzero("zenzero-" + p, p)


def g_volo():
    for i in range(8):
        zenzero("zenzero-volo-%d" % i, "volo_%d" % i, True)
    k = K["zenzero"]
    scatta("proboscide-puntata", C.proboscide("puntata"), punti={"punta": (0.765, 0, 0)}, k=k, u=115 * DENSITA)
    scatta("proboscide-rilassata", C.proboscide("rilassata"), punti={"punta": (0.25, -0.18, -0.34)}, k=k, u=115 * DENSITA)
    for col in ("magenta", "turchese", "zafferano", "blu"):
        c = Costruttore()
        C.fazzoletto(c, Matrix.Identity(4), col, 0.19, 0.15)
        scatta("fazzoletto-" + col, c, k=K["fazzoletto"], u=115 * DENSITA)
    scatta("turbante", C.turbante(), k=K["mercante"])
    for chi in C.COMPAGNI:
        for posa, n in (("seduto", "seduto"), ("in_volo", "volo")):
            scatta("%s-%s" % (chi, n), C.compagno(chi, posa), k=K["compagno"], u=130 * DENSITA)


# ---------------------------------------------------------------------------
# COSE DA SOFFIARE E DA RACCOGLIERE
# ---------------------------------------------------------------------------
def linea_tenda(c):
    """Dove si posano i piedi: la cresta della stoffa a metà profondità, un punto ogni 1/16."""
    out = []
    for i in range(17):
        out.append(max((c.v[i * 7 + j] for j in (2, 3, 4)), key=lambda p: uv(p)[1]))
    return out


def g_tende():
    for col in ("magenta", "turchese"):
        for i, posa in enumerate(C.ONDE_TENDA):
            c = C.tenda(posa, col)
            scatta("tenda-%s-%d" % (col, i), c, ancora=(0, -1.15, 0.52), linea=linea_tenda(c), u=95 * DENSITA,
                   extra={"larga": 2.4, "rimbalza": posa == "gonfia"})


def senza(c, tieni):
    """Copia del modello con le sole facce per cui tieni(punti) è vero."""
    d = Costruttore()
    for fa, mi in zip(c.f, c.m):
        p = [c.v[i] for i in fa]
        if tieni(p):
            d.metti((p, [list(range(len(p)))]), c.mats[mi])
    return d


def g_cose():
    k = K["girandola"]
    scatta("girandola-ruota", C.girandola_ruota(), ancora=(0, -0.13, 0), k=k)
    scatta("girandola-sostegno", C.girandola_sostegno(), ancora=(0, -0.05, 1.0), k=k,
           punti={"mozzo": (0, -0.05, 1.0), "carrucola": (1.11, 0.02, 1.0)})
    c = senza(C.girandola_piattaforma(), lambda p: max(q[2] for q in p) < 1.06)      # la corda lunga la tira il gioco
    scatta("girandola-pedana", c, ancora=(0, -0.10, 0.165), k=k, linea=[(-0.76, -0.10, 0.165), (0.76, -0.10, 0.165)],
           punti={"corda": (0, 0.12, 1.03)}, extra={"larga": round(1.52 * k, 2)})
    k = K["cesto"]
    scatta("cesto", C.cesto(), k=k)
    scatta("pila-cesti", C.pila_cesti(), k=k)
    scatta("cesto-pezzi", C.cesto_pezzi(), k=k)
    for n in C.SPEZIE:
        scatta("spezia-" + n, C.mucchio_spezia(n), k=K["spezia"], punti={"cima": (0, 0, 0.5)})
    scatta("pepe-rosa", C.pepe_rosa(), k=K["pepe-rosa"], punti={"centro": (0, 0, 0.27)})
    for n in ("arancia", "ciliegia", "dattero", "cedro"):
        c = C.candita(n)
        z = [p[2] for p in c.v]
        scatta("candita-" + n, c, ancora=(0, 0, (min(z) + max(z)) / 2), k=K["candita"])
    for n in C.VETRI:
        scatta("lampada-" + n, C.lampada(n), ancora=(0, 0, 1.13), punti={"luce": (0, 0, 0.34)}, k=K["lampada"], u=90 * DENSITA)
    scatta("lampada-spenta", C.lampada("blu", False), ancora=(0, 0, 1.13), punti={"luce": (0, 0, 0.34)}, k=K["lampada"], u=90 * DENSITA)


def g_nuvole():
    k = K["nuvola"]
    for i in range(6):
        scatta("sbuffo-%d" % i, C.nuvola_starnuto(i), k=k, u=80 * DENSITA, luce=0.62)
    for i in range(8):
        scatta("spezia-nuvola-%d" % i, C.nuvola_spezia(i), ancora=(0, 0, 0.75), k=k, u=75 * DENSITA, luce=0.62)
    # fronte di pepe: tre copie, si inquadra un passo esatto (più 2 px ripetuti ai lati)
    f, c = C.fronte_pepe(), Costruttore()
    for i in (-1, 0, 1):
        c.unisci(f, T((C.LARG_PEPE * i, 0, 0)))
    c = senza(c, lambda p: max(q[2] for q in p) > 0.02)
    g = 2 / U
    alto = max(uv(p)[1] for p in c.v) + 0.03
    scatta("fronte-pepe", c, ancora=(0, 0, 0.75), finestra=(-g, C.LARG_PEPE + g, 0.10, alto),
           extra={"passo": C.LARG_PEPE, "margine": 2})


# ---------------------------------------------------------------------------
# APPOGGI: linea = dove si posano i piedi (metri dall'ancora, che è il punto di mezzo della linea)
# ---------------------------------------------------------------------------
def g_appoggi():
    def piano(nome, c, mezza, y, z, k=1.0, u=95 * DENSITA, **kw):
        scatta(nome, c, ancora=(0, y, z), linea=[(-mezza, y, z), (mezza, y, z)], k=k, u=u, extra={"larga": round(2 * mezza * k, 2)}, **kw)
    piano("balcone", C.balcone(), 1.33, -0.60, 0.72)
    piano("mensola-vasi", C.mensola_vasi(), 1.13, -0.62, 0.42)
    piano("cassa", C.cassa(), 0.52, -0.50, 0.97)
    piano("tettoia-canne", C.tettoia_canne(), 1.22, -0.62, 0.74)
    piano("cupoletta", C.cupoletta(), 0.62, -0.75, 1.10)
    c = C.cuscino()
    piano("cuscino", c, 0.37, -0.06, max(p[2] for p in c.v) - 0.015, K["cuscino"])
    c = C.tappeto_teso()
    dz = C.APPOGGIO["tappeto-teso"] - 0.45            # quanto lo ha alzato appoggia()
    fil = [((i / 12 - 0.5) * 2.6, -0.60, 0.62 + dz - 0.20 * math.sin(math.pi * i / 12)) for i in range(13)]
    scatta("tappeto-teso", c, ancora=fil[6], linea=fil, u=95 * DENSITA, extra={"larga": 2.6}, punti={"ganci": (1.74, -0.35, 1.28 + dz)})
    c = C.terrazzo_nonna()
    z = C.APPOGGIO["terrazzo-nonna"]
    scatta("terrazzo-nonna", c, ancora=(0, -1.0, z), linea=[(-2.76, -1.0, z), (2.76, -1.0, z)], u=90 * DENSITA, extra={"larga": 5.52},
           punti={"nonna": (0.95, -0.70, z), "arrivo": (-0.65, -1.15, z), "pentola": (-1.95, -0.95, z + 0.8)})


# ---------------------------------------------------------------------------
# ABITANTI DEL BAZAR
# ---------------------------------------------------------------------------
def g_abitanti():
    k = K["nonna"]
    for posa, n in (("affacciata", "affacciata"), ("saluta", "saluta"), ("cala_corda", "corda"), ("abbraccio", "abbraccio")):
        pt = {"testa": (0, -0.2, 1.75)}
        if posa == "cala_corda":
            pt["corda"] = (-0.04, -1.0, -0.87)
        scatta("nonna-" + n, C.nonna(posa, con_pentola=False), ancora=(0, -0.10, 0), punti=pt, k=k)
    for posa, n in (("dorme", "dorme-0"), ("respira", "dorme-1"), ("sveglio", "sveglio"), ("tira", "tira")):
        scatta("mercante-" + n, C.mercante(posa), ancora=(0, -0.10, 0), punti={"turbante": (0, -0.1, 1.12), "mano": (0.74, -0.16, 1.18)}, k=K["mercante"])
    for posa in C.POSE_TESSITRICE:
        scatta("tessitrice-" + posa, C.tessitrice(posa), k=K["tessitrice"], u=90 * DENSITA)
    k = K["scimmietta"]
    scatta("scimmietta-appesa", C.scimmietta("appesa"), ancora=(-0.10, 0, 0.88), k=k, u=110 * DENSITA)
    scatta("scimmietta-corre-ladra", C.scimmietta("corre"), ancora=(0, -0.05, 0), k=k, u=110 * DENSITA)
    f, C.fazzoletto = C.fazzoletto, lambda *a, **q: None
    scatta("scimmietta-corre", C.scimmietta("corre"), ancora=(0, -0.05, 0), punti={"mano": (0.33, -0.12, 0.60)}, k=k, u=110 * DENSITA)
    scatta("scimmietta-sorpresa", C.scimmietta("sorpresa"), ancora=(0, -0.05, 0), punti={"mano": (0.32, -0.10, 0.62)}, k=k, u=110 * DENSITA)
    C.fazzoletto = f


# ---------------------------------------------------------------------------
# ARREDI DEL FONDO (atlante.py li scurisce come gli sfondi: non ci si atterra)
# ---------------------------------------------------------------------------
def cimasa():
    """La cima di una corte: cornice e merli, larga come la corte."""
    c = Costruttore()
    c.metti(scatola(9, 0.7, 0.30), "terracotta_scura", T((0, 0.10, -0.15)))
    c.metti(scatola(9, 0.9, 0.12), "terracotta_chiara", T((0, 0.05, 0.02)))
    c.metti(scatola(9, 0.8, 0.07), "terracotta_chiara", T((0, 0.05, -0.32)))
    for i in range(12):
        c.metti(prisma([(-0.22, 0), (0.22, 0), (0.22, 0.24), (0, 0.44), (-0.22, 0.24)], 0.18), "terracotta", T((-4.125 + 0.75 * i, 0.05, 0.07)))
    return c


def base_corte():
    """Il piede di una corte che comincia sopra il cielo: fregio e punte che pendono."""
    c = Costruttore()
    c.metti(scatola(9, 0.7, 0.34), "terracotta_scura", T((0, 0.10, 0.17)))
    c.metti(scatola(9, 0.9, 0.10), "terracotta_chiara", T((0, 0.05, 0.36)))
    c.metti(scatola(9, 0.8, 0.08), "terracotta_chiara", T((0, 0.05, 0.02)))
    for i in range(15):
        c.metti(prisma([(-0.29, 0), (0, -0.42), (0.29, 0)], 0.14), "terracotta" if i % 2 else "terracotta_scura", T((-4.2 + 0.6 * i, -0.10, -0.02)))
        c.metti(cilindro(4, 0.08, None, 0.05), C.scuro_di("zafferano", 0.35), T((-4.2 + 0.6 * i, -0.28, 0.18)) @ C.Rx(90))
    return c


def g_arredi():
    F = {"fondo": True}
    m = LARGA / 2
    for n, c, su, giu in (("cimasa", cimasa(), 0.62, 0.42), ("base-corte", base_corte(), 0.55, 0.52)):
        scatta(n, c, k=KF, u=U_FONDO, finestra=(-m, m, -giu, su), extra=F)
    scatta("corda-stoffe", C.corda_stoffe(), k=0.95, u=60, ancora=(0, 0, max(p[2] for p in C.corda_stoffe().v)), extra=F)
    scatta("vasca-tintori", C.vasca_tintori(), k=1.0, u=70, extra=F)
    scatta("scala-pioli", C.scala_pioli(), k=1.0, u=60, extra=F)
    scatta("luna", C.luna(), k=0.9, u=80 * DENSITA, ancora=(0, 0, 0.8))
    scatta("case-lontane", C.sfondo_finestre(), k=KF, u=60, extra={"case": True}, finestra=(-m, m, 0.1, 7.6))


# ---------------------------------------------------------------------------
# SFONDI: strisce larghe quanto la corte che si ripetono in verticale
# ---------------------------------------------------------------------------
def g_sfondi():
    zz = KF / KZ                       # in altezza si compensa l'alzata: il passo sullo schermo è 64/9
    for nome in tuple(C.CORTI) + ("cielo",):
        if FILTRO not in nome:
            continue
        sc = nuova_scena(CAMPIONI_FONDI)
        luci_fondo()
        me = C.corte(nome).mesh("corte") if nome != "cielo" else None
        cielo = C.sfondo_cielo().mesh("cielo") if nome in ("cielo", "tetti") else None
        for m in C._MAT.values():
            if m.name.startswith("cielo_"):             # un indaco solo: niente gradini fra le fasce
                m.diffuse_color = C.lineare("cielo")
                piatta(m)
        for i in range(-2, 4):
            M = T((0, 0, 8 * zz * i)) @ Matrix.Diagonal((KF, KF, zz, 1))
            if me:
                C.oggetto(me, M)
            if cielo:
                C.oggetto(cielo, T((0, 5.0, 0)) @ M)
        g = BORDO_FONDO / U_FONDO
        w, h = camera_orto(-LARGA / 2, LARGA / 2, -g, PASSO + g, U_FONDO)
        sc.render.filepath = os.path.join(USCITA, "sfondo-" + nome + ".png")
        bpy.ops.render.render(write_still=True)
        META["sfondo-" + nome] = {"sfondo": nome, "margine": BORDO_FONDO}
        print("  sfondo-%s %dx%d" % (nome, w, h), flush=True)


GRUPPI = {"zenzero": g_zenzero, "volo": g_volo, "tende": g_tende, "cose": g_cose, "nuvole": g_nuvole, "appoggi": g_appoggi,
          "abitanti": g_abitanti, "arredi": g_arredi, "sfondi": g_sfondi}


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
        if FILTRO and os.path.exists(mp):
            META.update(json.load(open(mp)))
        nuova_scena()
        GRUPPI[g]()
        json.dump(META, open(mp, "w"))


if __name__ == "__main__":
    principale()
