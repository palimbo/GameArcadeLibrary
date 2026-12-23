# -*- coding: utf-8 -*-
"""
Il Campanaro Matto - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                 # tutto: sprite e sfondi
    python sprite.py sprite          # solo gli sprite
    python sprite.py sfondi          # solo i due sfondi (con i loro strati: festoni, luci, persiane)
    python sprite.py tobia campane   # solo i gruppi nominati (vedi GRUPPI e SFONDI)

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/campanaro-sprite/grezzi/ (o in USCITA=<cartella>) un PNG per ogni immagine e
meta.json con le ancore e i punti in pixel del render. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina del gioco.

Punto di vista: quello di scena.png, camera ortografica frontale. Le campane, le corde
e le maniglie sono riprese perfettamente di fronte (0°), come il campanile dello
sfondo, così si appendono ai perni al pixel; Fra' Tobia e i piccioni un filo dall'alto
(5° e 8°), per dare volume; i ballerini, che stanno nella piazza, dall'alto a 60°
come la piazza. Luce del tardo pomeriggio: sole caldo e basso da sinistra (le ombre
vanno a destra), riempimento freddo, e negli sfondi il bagliore delle bifore.

Scala (canvas verticale 360 x 640): il campanile è a 30 px per unità (9 unità = 270 px);
le campane, le corde e le maniglie alla stessa scala; Fra' Tobia a 42 (1,4 volte, come
in scena.png), i piccioni a 45, i ballerini a 60 (le pedine del plastico ingrandite 2
volte). Sul canvas orizzontale il campanile è a 22 px per unità: gli sprite della torre
si disegnano con k = 22/30. Tutto si renderizza al doppio (densità 2).
"""
import bpy
import json
import math
import os
import random
import sys
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]          # costruisci.py legge --prova e --uscita da sys.argv
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import (Costruttore, materiale, T, Sc, Rx, Ry, Rz, scatola, cilindro,  # noqa: E402
                        sfera, ico, tubo, prisma, tornio, lastra, arco, ruota_attorno)

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "campanaro-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
CAMPIONI_SFONDI = int(os.environ.get("CAMPIONI_SFONDI", "64"))
RENDER = 2
META = {}

PPU_V = 30.0           # campanile sul canvas verticale (px per unità)
PPU_O = 22.0           # campanile sul canvas orizzontale
PPU_TORRE = PPU_V      # campane, corde, maniglie, onde
PPU_TOBIA = 42.0
PPU_PICCIONE = 45.0
PPU_BALLO = 60.0
PPU_NOTA = 60.0

SOLE_DIR = Vector((0.55, 0.55, -0.55)).normalized()     # da sinistra, davanti, dall'alto (scena.png)
SOLE_COL = "#FFE3B8"


# ---------------------------------------------------------------------------
# scena, luci, camera
# ---------------------------------------------------------------------------
def nuova_scena(campioni=CAMPIONI):
    sc = C.nuova_scena()
    sc.cycles.samples = campioni
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    C.mondo(sc, "#FFE6C8", 0.4)
    return sc


def luci(forza=3.0):
    C.luce("SUN", "sole", forza, SOLE_COL, direzione=tuple(SOLE_DIR), ang=8)
    f = C.luce("SUN", "riempimento", 0.9, "#DDE6FF", direzione=(-0.6, 0.7, -0.3), ang=30)
    f.data.use_shadow = False
    # un filo di controluce caldo da dietro a destra: stacca le sagome dal muro di pietra
    r = C.luce("SUN", "controluce", 1.2, "#FFD7A0", direzione=(-0.4, -0.8, -0.4), ang=15)
    r.data.use_shadow = False


def assi_camera(elev):
    e = math.radians(elev)
    avanti = Vector((0, math.cos(e), -math.sin(e)))
    destra = Vector((1, 0, 0))
    alto = destra.cross(avanti) * -1
    return destra, alto, avanti


def punti_mesh(oggetti):
    bpy.context.view_layer.update()
    pts = []
    for ob in oggetti:
        M = ob.matrix_world
        pts += [M @ v.co for v in ob.data.vertices]
    return pts


def proietta(cam, p):
    sc = bpy.context.scene
    q = world_to_camera_view(sc, cam, Vector(p))
    return [q.x * sc.render.resolution_x, (1 - q.y) * sc.render.resolution_y]


def scatta(nome, oggetti, ppu, ancora, punti=None, margine=0.05, elev=0.0, extra=None):
    """Inquadra gli oggetti con la camera ortografica (ppu = px del canvas per unità; si
    renderizza a ppu*RENDER) e salva il PNG con l'ancora e i punti proiettati."""
    destra, alto, avanti = assi_camera(elev)
    pts = punti_mesh(oggetti)
    us = [p.dot(destra) for p in pts]
    vs = [p.dot(alto) for p in pts]
    ws = [p.dot(avanti) for p in pts]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    du = (u1 - u0) * (1 + 2 * margine) + 0.08
    dv = (v1 - v0) * (1 + 2 * margine) + 0.08
    k = ppu * RENDER
    rx, ry = max(8, math.ceil(du * k)), max(8, math.ceil(dv * k))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    centro = destra * (u0 + u1) / 2 + alto * (v0 + v1) / 2 + avanti * (min(ws) - 10)
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = centro
    cam.rotation_euler = (math.radians(90 - elev), 0, 0)
    sc.camera = cam
    salva(nome, cam, ancora, punti, extra)


def salva(nome, cam, ancora, punti, extra=None, ancora_px=None):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    voce = {"ancora": ancora_px if ancora_px is not None else proietta(cam, ancora)}
    if punti:
        voce["punti"] = {k: proietta(cam, p) for k, p in punti.items()}
    if extra:
        voce.update(extra)
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-26s %4dx%-4d" % (nome, sc.render.resolution_x, sc.render.resolution_y), flush=True)


def metti(c, nome, M=Matrix.Identity(4)):
    return C.oggetto(c.mesh(nome), M, nome=nome)


def filtra(c, tieni):
    """Copia del Costruttore con le sole facce il cui materiale passa tieni(nome, centro)."""
    out = Costruttore()
    for fa, mi in zip(c.f, c.m):
        m = c.mats[mi]
        cen = Vector((0, 0, 0))
        for i in fa:
            cen += Vector(c.v[i])
        cen /= len(fa)
        if not tieni(m.name, cen):
            continue
        out.aggiungi([c.v[i] for i in fa], [list(range(len(fa)))], m)
    return out


def mescola_pose(a, b, t):
    """Pose intermedie: interpola numeri e tuple (annidate) fra due pose."""
    def mx(x, y):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)):
            return x + (y - x) * t
        if isinstance(x, (tuple, list)) and isinstance(y, (tuple, list)):
            return tuple(mx(p, q) for p, q in zip(x, y))
        return x if t < 0.5 else y
    out = {}
    for k in set(a) | set(b):
        if k in a and k in b:
            out[k] = mx(a[k], b[k])
        else:
            out[k] = a.get(k, b.get(k))
    return out


# ---------------------------------------------------------------------------
# FRA' TOBIA
# ---------------------------------------------------------------------------
P = C.POSE_TOBIA
C.POSE_TOBIA.update({
    # la tirata in due tempi (allungamento 1,12 e poi 1,25) e il ritorno elastico
    # (le braccia salgono dietro la testa come nella tirata: interpolate da «pronto» coprirebbero la faccia)
    "tira-1": dict(P["tirata"], s=1.12, bL=((-0.3, 0.45, 1.0), 2.45), bR=((0.3, 0.45, 1.0), 2.45),
                   testa=(-10, 0), gambe=(4, 2)),
    "appeso": dict(P["tirata"], s=1.0, gambe=(4, 10), testa=(-6, 0)),
    "rimbalzo": dict(mescola_pose(P["sollevato"], P["tirata"], 0.55), s=1.08, lg=1.4),
    # scaccia il piccione: braccio teso di lato e poi alzato
    "scaccia-0": dict(P["scaccia"], bL=((1.0, -0.35, 0.1), 1.3), testa=(-4, 30), incl=-4),
    # esultanza: braccia al cielo e il piegamento prima del saltello
    "esulta-1": dict(P["esulta"], s=0.9, bL=((0.75, -0.25, 0.55), 1.25), bR=((-0.75, -0.25, 0.55), 1.25),
                     testa=(-6, 0), gambe=(0, 16)),
    # sconsolato che dondola la testa
    "sconsolato-1": dict(P["sconsolato"], testa=(10, 8), incl=-3),
})
POSE_SPRITE = [  # nome dello sprite, posa di costruisci.py
    ("tobia-pronto", "pronto"), ("tobia-tira-0", "tira-1"), ("tobia-tira-1", "tirata"),
    ("tobia-appeso", "appeso"), ("tobia-sollevato", "sollevato"), ("tobia-rimbalzo", "rimbalzo"),
    ("tobia-scaccia-0", "scaccia-0"), ("tobia-scaccia-1", "scaccia"),
    ("tobia-esulta-0", "esulta"), ("tobia-esulta-1", "esulta-1"),
    ("tobia-sconsolato-0", "sconsolato"), ("tobia-sconsolato-1", "sconsolato-1"),
]


def mani(nome_posa):
    """Centri delle due mani (come in costruisci.tobia), modello non appoggiato."""
    p = dict(C.POSE_TOBIA[nome_posa])
    if p.get("mano_fronte"):
        Rt = ruota_attorno(Rz(p["testa"][1]) @ Rx(p["testa"][0]), C.COLLO)
        meta = Rt @ C.sup_testa(54, -8, 0.31 + 0.07)
        d = meta - Vector(C.SPALLA[1])
        p["bR"] = (tuple(d), (d.length - 0.07) / 0.34)
    s = p["s"]
    G = Ry(p["incl"]) @ Sc(1 / math.sqrt(s), 1 / math.sqrt(s), s)
    out = []
    for i, b in enumerate(("bL", "bR")):
        d, allung = p[b]
        R = Vector((0, 0, -1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        out.append(G @ T(C.SPALLA[i]) @ R @ Vector((0, 0, -0.34 * allung - 0.07)))
    return out


def g_tobia():
    for nome, posa in POSE_SPRITE:
        nuova_scena()
        if posa.startswith("sconsolato"):
            # costruisci.tobia mette il broncio solo alla posa che si chiama «sconsolato»
            vera = C.POSE_TOBIA["sconsolato"]
            C.POSE_TOBIA["sconsolato"] = C.POSE_TOBIA[posa]
            c = C.tobia("sconsolato")
            C.POSE_TOBIA["sconsolato"] = vera
        else:
            c = C.tobia(posa)
        ob = metti(c, nome)
        luci()
        mL, mR = mani(posa)
        p = C.POSE_TOBIA[posa]
        testa = Ry(p["incl"]) @ Sc(1 / math.sqrt(p["s"]), 1 / math.sqrt(p["s"]), p["s"]) @ Vector(C.CENTRO_TESTA)
        scatta(nome, [ob], PPU_TOBIA, (0, 0, 0),
               {"mani": tuple((mL + mR) / 2), "mano-sx": tuple(mR), "mano-dx": tuple(mL), "testa": tuple(testa)},
               elev=5.0)


# ---------------------------------------------------------------------------
# CAMPANE: ferma, 6 fotogrammi d'oscillazione, stonata. Ancora = il perno.
# ---------------------------------------------------------------------------
def punti_campana(h, angolo):
    d = C.dati_campana(h)
    perno = Vector((0, 0, d["perno"]))
    Mb = ruota_attorno(Ry(-angolo), perno)
    gh = 0.16 * h + 0.1
    return {
        "leva": tuple(Mb @ Vector((d["R"], 0, d["perno"] - 0.12))),     # fondo dell'anello: lì pende la corda
        "posatoio": tuple(Mb @ Vector((0, 0, h - 0.02 + gh))),           # in cima al giogo
        "labbro": tuple(Mb @ Vector((0, 0, 0.0))),                       # centro della bocca
        "labbro-sx": tuple(Mb @ Vector((-d["rl"], 0, 0.035 * h))),
        "labbro-dx": tuple(Mb @ Vector((d["rl"], 0, 0.035 * h))),
        "fianco": tuple(Mb @ Vector((-0.5 * d["rl"], 0, 0.6 * h))),      # dove nascono le onde (a sinistra)
    }


def g_campane():
    for nome, h, fascia in C.CAMPANE:
        d = C.dati_campana(h)
        pose = [(nome + "-ferma", "ferma", 0.0)]
        pose += [("%s-%d" % (nome, i), "oscilla", a) for i, a in enumerate(C.OSCILLA)]
        pose += [(nome + "-stonata", "stonata", 14.0)]
        for sp, posa, ang in pose:
            nuova_scena()
            c = C.campana(h, fascia, "stonata" if posa == "stonata" else "ferma", angolo=ang)
            ob = metti(c, sp)
            luci()
            scatta(sp, [ob], PPU_TORRE, (0, 0, d["perno"]), punti_campana(h, ang), margine=0.03,
                   extra={"angolo": ang})


# ---------------------------------------------------------------------------
# PICCIONE (guarda a destra, girato di 3/4) e piuma
# ---------------------------------------------------------------------------
C.POSE_PICCIONE.update({
    "tuba-1": mescola_pose(C.POSE_PICCIONE["appollaiato"], C.POSE_PICCIONE["tuba"], 0.5),
    "volo-0": dict(C.POSE_PICCIONE["decollo"], ali=(110, 20), piuma=False, corpo=8, zampe=60),
    "volo-1": dict(C.POSE_PICCIONE["decollo"], ali=(10, 75), piuma=False, corpo=8, zampe=60),
})
POSE_PICCIONE = [
    ("piccione-atterraggio", "atterraggio"), ("piccione-tuba-0", "appollaiato"), ("piccione-tuba-1", "tuba-1"),
    ("piccione-tuba-2", "tuba"), ("piccione-decollo", "decollo"), ("piccione-volo-0", "volo-0"),
    ("piccione-volo-1", "volo-1"), ("piccione-offeso", "offeso"),
]
GIRO_PICCIONE = Rz(-25)


def g_piccione():
    for nome, posa in POSE_PICCIONE:
        nuova_scena()
        ob = metti(C.piccione(posa), nome, GIRO_PICCIONE)
        luci()
        scatta(nome, [ob], PPU_PICCIONE, (0, 0, 0), {"testa": tuple(GIRO_PICCIONE @ Vector((0.26, 0, 0.45)))},
               elev=8.0)
    nuova_scena()
    c = Costruttore()
    cont = [(0, 0), (0.03, 0.012), (0.07, 0.016), (0.1, 0.0), (0.07, -0.016), (0.03, -0.012)]
    vs, fs = lastra(cont, 0.006)
    c.aggiungi(vs, fs, materiale("piuma", "piumino", rough=0.8), M=Rx(90) @ Sc(1.6, 1.6, 1.6) @ T((-0.05, 0, 0)))
    ob = metti(c, "piuma")
    luci()
    scatta("piuma", [ob], 120, (0, 0, 0), margine=0.1)


# ---------------------------------------------------------------------------
# CORDA (pezzo da ripetere in verticale) e MANIGLIE colorate
# ---------------------------------------------------------------------------
R_CORDA = 0.06
PASSO_CORDA = 0.25


def corda(c, z0, z1):
    """Canapa a tre trefoli attorcigliati (periodica: passo PASSO_CORDA)."""
    canapa = materiale("canapa", "canapa", rough=0.9)
    scura = materiale("canapa_scura", C.mescola(C.COL["canapa"], C.COL["legno"], 0.45), rough=0.9)
    vs, fs = cilindro(8, R_CORDA * 0.8, None, z1 - z0)
    c.aggiungi(vs, fs, scura, M=T((0, 0, (z0 + z1) / 2)))
    for k in range(3):
        pts = []
        z = z0
        while z <= z1 + 1e-6:
            a = 2 * math.pi * (z / PASSO_CORDA + k / 3)
            pts.append((0.6 * R_CORDA * math.cos(a), 0.6 * R_CORDA * math.sin(a), z))
            z += PASSO_CORDA / 12
        vs, fs = tubo(pts, [R_CORDA * 0.5] * len(pts), lati=6)
        c.aggiungi(vs, fs, canapa)


ALTO_MANIGLIA = 0.75


def maniglia(fascia):
    c = Costruttore()
    corda(c, -0.38, ALTO_MANIGLIA + 0.25)
    man = materiale("maniglia_" + fascia, fascia, rough=0.7)
    L = ALTO_MANIGLIA
    vs, fs = tornio([(0, 0), (0.0, 0.07), (0.08, 0.105), (L - 0.08, 0.105), (L, 0.07), (L, 0)], seg=10)
    c.aggiungi(vs, fs, man)
    for z in (0.12, L - 0.12):                 # due legature più scure
        vs, fs = cilindro(10, 0.112, None, 0.03)
        c.aggiungi(vs, fs, materiale("legatura_" + fascia, C.mescola(C.COL[fascia], "#2B2D42", 0.3), rough=0.7),
                   M=T((0, 0, z)))
    vs, fs = tubo(arco((0, 0, -0.5), 0.14, 90, 450, 10), [0.035] * 11, lati=5)
    c.aggiungi(vs, fs, materiale("canapa", "canapa", rough=0.9))
    return c


def g_corde():
    # pezzo di corda: costruito lungo, la camera inquadra esattamente un tratto di 2 passi
    nuova_scena()
    c = Costruttore()
    corda(c, -1.0, 1.5)
    metti(c, "corda")
    luci()
    sc = bpy.context.scene
    k = PPU_TORRE * RENDER
    H, W, B = 2 * PASSO_CORDA, 0.4, 8
    rx, ry = round(W * k), round(H * k) + 2 * B
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamCorda")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cam = bpy.data.objects.new("CamCorda", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, -30, H / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    salva("corda", cam, (0, 0, 0), None, {"tessera": True, "bordo": B, "passo": H})
    for nome, h, fascia in C.CAMPANE:
        nuova_scena()
        ob = metti(maniglia(fascia), "maniglia-" + fascia)
        luci()
        scatta("maniglia-" + fascia, [ob], PPU_TORRE, (0, 0, ALTO_MANIGLIA + 0.25),
               {"presa": (0, 0, ALTO_MANIGLIA / 2), "fondo": (0, 0, -0.64)}, margine=0.04)


# ---------------------------------------------------------------------------
# NOTE, ONDE, CORIANDOLI
# ---------------------------------------------------------------------------
def nota(accento=False):
    c = Costruttore()
    om = materiale("nota_ombra", "ombra", rough=0.6)
    prof = [(z * 0.42, r * 0.42) for z, r in C.PROFILO_ESTERNO[:-1]] + [(0.42, 0.0)]
    vs, fs = tornio(prof, seg=14)
    c.aggiungi(vs, fs, om)
    vs, fs = ico(1, 0.045)
    c.aggiungi(vs, fs, om, M=T((0, 0, -0.03)))
    if accento:
        oro = materiale("nota_accento", "sole", rough=0.35, metal=0.3, emis=0.5)
        pts = [(0.27 * math.cos(2 * math.pi * k / 16), 0, 0.2 + 0.27 * math.sin(2 * math.pi * k / 16)) for k in range(17)]
        vs, fs = tubo(pts, [0.035] * 17, lati=5)
        c.aggiungi(vs, fs, oro, M=T((0, -0.3, 0)))
    return c


def g_effetti():
    for nome, acc in (("nota", False), ("nota-accento", True)):
        nuova_scena()
        ob = metti(nota(acc), nome)
        luci()
        scatta(nome, [ob], PPU_NOTA, (0, 0, 0.2), margine=0.06)
    # onde sonore dritte (verso destra; specchiare per la sinistra), ancora = il centro degli archi
    nuova_scena()
    c = Costruttore()
    onda = materiale("onde_buone", "crema", rough=0.5, emis=1.5)
    for r in (0.5, 0.8, 1.1):
        pts = arco((0, 0, 0), r, -35, 35, 8)
        vs, fs = tubo(pts, [0.045] * len(pts), lati=4)
        c.aggiungi(vs, fs, onda)
    ob = metti(c, "onde")
    luci()
    scatta("onde", [ob], PPU_TORRE, (0, 0, 0), margine=0.08)
    # coriandoli: 5 colori x 3 fotogrammi della capriola
    for col in ("corallo", "sole", "turchese", "viola", "salvia"):
        for i, (ax, az) in enumerate(((10, 20), (65, 60), (120, -30))):
            nuova_scena()
            c = Costruttore()
            vs, fs = scatola(0.12, 0.012, 0.08)
            c.aggiungi(vs, fs, materiale("coriandolo_" + col, col, rough=0.6, emis=0.25))
            nome = "coriandolo-%s-%d" % (col, i)
            ob = metti(c, nome, Rz(az) @ Rx(ax))
            luci()
            scatta(nome, [ob], 60, (0, 0, 0), margine=0.15)


# ---------------------------------------------------------------------------
# BALLERINI (pedine) viste dall'alto a 60° come la piazza
# ---------------------------------------------------------------------------
COLORI_BALLO = ["corallo", "sole", "turchese", "viola", "salvia", "rosa", "notte"]


def g_ballerini():
    for col in COLORI_BALLO:
        for i, posa in enumerate(("ferma", "salto", "atterra")):
            nuova_scena()
            nome = "ballerino-%s-%d" % (col, i)
            ob = metti(C.ballerino(posa, col), nome)
            luci()
            scatta(nome, [ob], PPU_BALLO, (0, 0, 0), {"testa": (0, 0, 0.31 * {"ferma": 1, "salto": 1.15, "atterra": 0.8}[posa])},
                   elev=60.0, margine=0.06)


# ---------------------------------------------------------------------------
# SFONDI: cielo, colline, campanile in sezione (senza corde: le disegna il gioco),
# piazza (senza festoni, persiane e ballerini: sono strati e sprite)
# Strati allineati allo sfondo: festoni, luci dei festoni, persiane aperte e chiuse.
# ---------------------------------------------------------------------------
def cielo_e_colline(c, colline, sole=None):
    bande = [("#6C4AB6", 16.0, 26), ("#A85A92", 12.9, 16.0), ("#FF6F59", 9.4, 12.9), ("#FF8F4A", 5.9, 9.4),
             ("#FFB040", 2.4, 5.9), ("#FFC93C", -8, 2.4)]
    for i, (col, za, zb) in enumerate(bande):
        m = materiale("cielo_scena_%d" % i, col, rough=1.0, emis=1.0)
        vs, fs = scatola(60, 0.1, zb - za)
        c.aggiungi(vs, fs, m, M=T((0, 34, (za + zb) / 2)))
    if sole:          # sole basso a sinistra
        vs, fs = cilindro(16, 1.3, None, 0.05)
        c.aggiungi(vs, fs, materiale("sole_disco", "#FFF1C2", rough=1, emis=1.0), M=T((sole[0], 33, sole[1])) @ Rx(90))
        vs, fs = cilindro(16, 1.8, None, 0.05)
        c.aggiungi(vs, fs, materiale("sole_alone", "#FFE08A", rough=1, emis=0.9), M=T((sole[0], 33.02, sole[1])) @ Rx(90))
    for i, (col, yy, zz, amp) in enumerate(colline):
        m = materiale("colline_%d" % i, col, rough=0.9)
        cont = [(-24, -8)]
        for k in range(25):
            x = -24 + 48 * k / 24
            cont.append((x, zz + amp * math.sin(k * 1.3 + i * 2.1) + 0.5 * math.sin(k * 0.6 + i)))
        cont.append((24, -8))
        vs, fs = prisma(cont, 0.2)
        c.aggiungi(vs, fs, m, M=T((0, yy, 0)))


def scenografia_torre(c):
    """Fasci di luce dalle bifore (come in scena.png, senza la polvere: la fa il gioco)."""
    fascio = materiale("fascio_luce", "#FFE2A8", rough=1.0, emis=0.6, alpha=0.16)
    xm = C.INT - 0.05
    for cx, z0 in C.BIFORE:
        a, b = (cx + 0.75, z0 + 2.6), (cx + 0.75 + 2.6, z0 - 4.2)
        cont = [(cx - 0.75, z0 + 2.6), a]
        if b[0] > xm:                 # il fascio non esce dalla torre
            t = (xm - a[0]) / (b[0] - a[0])
            cont += [(xm, a[1] + (b[1] - a[1]) * t), (xm, z0 - 4.2)]
        else:
            cont.append(b)
        cont.append((cx - 0.75 + 1.6, z0 - 4.2))
        vs, fs = prisma(cont, 0.02)
        c.aggiungi(vs, fs, fascio, M=T((0, 0.9, 0)))


def torre_senza_corde():
    return filtra(C.campanile(), lambda n, cen: not (n == "canapa" or n.startswith("maniglia_")))


FESTONE = ("bandierina_", "filo")


def piazza_fondo(chiusa=False, lato=0):
    """La piazza senza festoni e persiane; lato = -1/+1 tiene solo la metà sinistra/destra
    (per lo sfondo orizzontale) e rifà il selciato di quella metà."""
    pz = C.piazza(chiusa)

    def tieni(n, cen):
        if n.startswith("bandierina_") or n.startswith("persiane"):
            return False
        if n == "filo" and cen.z > 1.2:          # i fili dei festoni (l'asta dell'insegna resta)
            return False
        if lato and n == "selciato":
            return False
        if lato and (cen.x * lato < 0):
            return False
        return True
    out = filtra(pz, tieni)
    if lato:
        vs, fs = scatola(5.2, 5.0, 0.1)
        out.aggiungi(vs, fs, materiale("selciato", "muro", rough=0.95), M=T((lato * (4.5 - 2.6), 0, -0.05)))
    return out


def persiane(chiusa):
    return filtra(C.piazza(chiusa), lambda n, cen: n.startswith("persiane"))


FILI_V = [((-4.15, -2.25, 2.25), (2.9, C.Y_CASE - 0.02, 2.55)),
          ((4.15, -2.25, 2.25), (-3.2, C.Y_CASE - 0.02, 1.75)),
          ((-4.15, -2.25, 2.25), (4.15, -2.25, 2.25))]
FILI_O = [((-4.15, -2.25, 2.25), (0.0, C.Y_CASE - 0.02, 2.45)), ((-4.15, -2.25, 2.25), (0.0, -2.25, 2.0)),
          ((4.15, -2.25, 2.25), (0.0, C.Y_CASE - 0.02, 2.45)), ((4.15, -2.25, 2.25), (0.0, -2.25, 2.0))]


def festoni(fili, luci_sole=False, lato=None):
    """Fili con le bandierine triangolari (come in costruisci.piazza); con luci_sole solo le
    lampadine lungo i fili. lato = -1/+1: solo i fili di quel lato (orizzontale)."""
    c = Costruttore()
    bandierine = [materiale("bandierina_" + n, n, rough=0.6) for n in ("corallo", "sole", "turchese", "viola", "salvia")]
    filo = materiale("filo", "ombra", rough=0.8)
    lamp = materiale("lampadina", "#FFF1B8", rough=0.4, emis=6.0)
    nb = 0
    for a, b in fili:
        if lato is not None and a[0] * lato < 0:
            continue
        a, b = Vector(a), Vector(b)
        n = 12
        pts = []
        for i in range(n + 1):
            t = i / n
            p = a.lerp(b, t)
            p.z -= 0.45 * 4 * t * (1 - t)
            pts.append(p)
        dirh = (b - a)
        ang = math.degrees(math.atan2(dirh.y, dirh.x))
        if luci_sole:
            for i in range(n):
                p = (pts[i] + pts[i + 1]) / 2
                vs, fs = ico(1, 0.045)
                c.aggiungi(vs, fs, lamp, M=T(p + Vector((0, 0, -0.03))))
            continue
        vs, fs = tubo([tuple(p) for p in pts], [0.014] * len(pts), lati=4)
        c.aggiungi(vs, fs, filo)
        for i in range(1, n):
            vs, fs = prisma([(-0.1, 0), (0.1, 0), (0, -0.24)], 0.012)
            c.aggiungi(vs, fs, bandierine[nb % 5], M=T(pts[i]) @ Rz(ang))
            nb += 1
    return c


def proiezione_z(c, M):
    return [(M @ Vector(p)).z for p in c.v]


# posti dei ballerini (coordinate della piazza, z = 0)
BALLO_V = []
for i in range(9):
    a = 2 * math.pi * i / 9 + 0.2
    r = 1.75 + 0.25 * (i % 2)
    BALLO_V.append((r * math.cos(a) * 1.25, -0.45 + r * math.sin(a) * 0.62))
BALLO_O = [(-2.7, -0.9), (-1.6, -1.6), (-3.1, 0.25), (-1.7, 0.35), (-2.4, -2.0),
           (2.7, -0.9), (1.6, -1.6), (3.1, 0.15), (1.5, 0.3), (2.4, -2.0)]


def camera_sfondo(sc, verso):
    if verso == "v":
        rx, ry, ppu, yb = 720, 1280, PPU_V, 490.0        # y del canvas della base del campanile
    else:
        rx, ry, ppu, yb = 1280, 720, PPU_O, 362.0
    W, H = rx / RENDER, ry / RENDER
    zc = (yb - H / 2) / ppu
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSfondo")
    cd.type = "ORTHO"
    cd.ortho_scale = max(W, H) / ppu
    cd.clip_start, cd.clip_end = 0.1, 300
    cam = bpy.data.objects.new("CamSfondo", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, -40, zc)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    return cam, ppu, yb, H


def bordo_render(cam, oggetti, margine=10):
    """Limita il render al rettangolo degli oggetti (l'immagine resta intera)."""
    sc = bpy.context.scene
    pts = [proietta(cam, p) for p in punti_mesh(oggetti)]
    W, H = sc.render.resolution_x, sc.render.resolution_y
    x0 = max(0, min(p[0] for p in pts) - margine) / W
    x1 = min(W, max(p[0] for p in pts) + margine) / W
    y0 = max(0, min(p[1] for p in pts) - margine) / H
    y1 = min(H, max(p[1] for p in pts) + margine) / H
    sc.render.use_border = True
    sc.render.use_crop_to_border = False
    sc.render.border_min_x, sc.render.border_max_x = x0, x1
    sc.render.border_min_y, sc.render.border_max_y = 1 - y1, 1 - y0


def g_sfondo(verso):
    sc = nuova_scena(CAMPIONI_SFONDI)
    sc.render.film_transparent = False
    C.mondo(sc, "#FFE6C8", 0.35)
    cam, ppu, yb, Hc = camera_sfondo(sc, verso)
    fondo = []
    ex = Costruttore()
    if verso == "v":
        cielo_e_colline(ex, (("#9FD49F", 22, 1.6, 1.3), ("#7BC67E", 16, 0.6, 1.1), ("#5FAE6A", 10, -0.6, 1.0)))
    else:
        cielo_e_colline(ex, (("#9FD49F", 26, 12.2, 1.0), ("#7BC67E", 23, 11.2, 0.9), ("#5FAE6A", 20, 10.2, 0.8)), sole=(-11.0, 13.8))
    scenografia_torre(ex)
    cielo = metti(ex, "cielo")
    cielo.visible_shadow = False         # cielo, sole, colline e fasci di luce non fanno ombra
    fondo.append(cielo)
    torre = metti(torre_senza_corde(), "campanile")
    fondo.append(torre)
    strati = {}
    if verso == "v":
        k = 1.0
        Pz = Rx(60) @ Sc(k, k, k)
        pz = piazza_fondo()
        zmin = min(proiezione_z(pz, Pz))
        zfondo = (yb - Hc) / ppu - 0.12                  # il bordo davanti del selciato appena sotto il canvas
        P = T((0, -10, zfondo - zmin)) @ Pz
        fondo.append(metti(pz, "piazza", P))
        mats = {"P": P}
        strati["festoni"] = [metti(festoni(FILI_V), "festoni", P)]
        strati["luci"] = [metti(festoni(FILI_V, True), "luci", P)]
        strati["oste-aperte"] = [metti(persiane(False), "aperte", P)]
        strati["oste-chiuse"] = [metti(persiane(True), "chiuse", P)]
        posti = [P @ Vector((x, y, 0)) for x, y in BALLO_V]
        oste = P @ Vector((C.OSTE[0], C.Y_CASE - 0.05, C.OSTE[1] + 0.275))
        fontana = P @ Vector((0, -0.45, 1.1))
        kball = 1.0
    else:
        k = 2.2
        Pz = Rx(60) @ Sc(k, k, k)
        meta_l, meta_r = piazza_fondo(lato=-1), piazza_fondo(lato=1)
        zmin = min(proiezione_z(meta_l, Pz) + proiezione_z(meta_r, Pz))
        zfondo = (yb - Hc) / ppu - 0.1
        PL = T((-4.5, 12, zfondo - zmin)) @ Pz
        PR = T((4.5, 12, zfondo - zmin)) @ Pz
        fondo.append(metti(meta_l, "piazza_sx", PL))
        fondo.append(metti(meta_r, "piazza_dx", PR))
        strati["festoni"] = [metti(festoni(FILI_O, lato=-1), "festoni_sx", PL),
                             metti(festoni(FILI_O, lato=1), "festoni_dx", PR)]
        strati["luci"] = [metti(festoni(FILI_O, True, lato=-1), "luci_sx", PL),
                          metti(festoni(FILI_O, True, lato=1), "luci_dx", PR)]
        strati["oste-aperte"] = [metti(persiane(False), "aperte", PR)]
        strati["oste-chiuse"] = [metti(persiane(True), "chiuse", PR)]
        posti = [(PL if x < 0 else PR) @ Vector((x, y, 0)) for x, y in BALLO_O]
        oste = PR @ Vector((C.OSTE[0], C.Y_CASE - 0.05, C.OSTE[1] + 0.275))
        fontana = None
        kball = round(k * PPU_O * 0.62 / (PPU_BALLO / 2), 3)     # pedine un po' più piccole che in verticale
        torre.visible_shadow = False        # niente ombra della torre sulla piazza dietro
    # luci
    C.luce("SUN", "sole", 3.2, SOLE_COL, direzione=tuple(SOLE_DIR), ang=6)
    f = C.luce("SUN", "riempimento", 0.8, "#DDE6FF", direzione=(-0.6, 0.7, -0.3), ang=30)
    f.data.use_shadow = False
    for cx, z0 in C.BIFORE:
        C.luce("AREA", "bifora", 120, "#FFC07A", pos=(cx, 1.2, z0 + 1.2), size=1.5, direzione=(0.2, -1.0, -0.6))
    # punti esportati (in px del render; atlante.py li riporta al canvas)
    pt = {}
    for cp, (nome, h, fascia) in zip(C.posizioni_campane(), C.CAMPANE):
        pt["perno-" + nome] = (cp["x"], 0, cp["z"] + cp["d"]["perno"])
    for i, x in enumerate(C.CORSIE):
        pt["maniglia-%d" % i] = (x, 0.2, C.MANIGLIA[0] + ALTO_MANIGLIA + 0.25)
    pt["linea"] = (0, 0, C.MANIGLIA[1] + 0.45)
    pt["pavimento"] = (0, 0, C.PAV0)
    pt["solaio"] = (0, 0, C.SOLAIO[1])
    pt["solaio-sotto"] = (0, 0, C.SOLAIO[0] - 0.32)
    pt["trave"] = (0, 0, C.TRAVE[0])
    pt["torre-sx"] = (-C.INT, 0, C.PAV0)
    pt["torre-dx"] = (C.INT, 0, C.PAV0)
    pt["muro-sx"] = (-C.LARGO / 2, 0, 0)
    pt["muro-dx"] = (C.LARGO / 2, 0, 0)
    pt["colmo"] = (0, 0, 16.0)
    for j, (cx, z0) in enumerate(C.BIFORE):
        pt["bifora-%d" % j] = (cx, 0, z0 + 1.3)
    for j, p in enumerate(posti):
        pt["ballo-%d" % j] = tuple(p)
    pt["oste"] = tuple(oste)
    if fontana is not None:
        pt["fontana"] = tuple(fontana)
    extra = {"sfondo": True, "ppu": ppu, "kBallerini": kball, "kTorre": round(ppu / PPU_TORRE, 4)}
    for ob in strati.values():
        for o in ob:
            o.hide_render = True
    salva("sfondo-" + verso, cam, (0, 0, 0), pt, extra)
    # strati: stesso render con il resto «holdout» (fa da maschera) e lo sfondo trasparente
    sc.render.film_transparent = True
    for ob in fondo:
        ob.is_holdout = True
    for nome, obs in strati.items():
        for altri in strati.values():
            for o in altri:
                o.hide_render = altri is not obs
        bordo_render(cam, obs)
        salva("%s-%s" % (nome, verso), cam, None, None, {"strato": True}, ancora_px=[0.0, 0.0])
    sc.render.use_border = False


GRUPPI = {"tobia": g_tobia, "campane": g_campane, "piccione": g_piccione, "corde": g_corde,
          "effetti": g_effetti, "ballerini": g_ballerini}
SFONDI = {"sfondo-v": lambda: g_sfondo("v"), "sfondo-o": lambda: g_sfondo("o")}


def principale():
    os.makedirs(USCITA, exist_ok=True)
    mp = os.path.join(USCITA, "meta.json")
    if os.path.exists(mp):
        META.update(json.load(open(mp)))
    scelta = sys.argv[1:] or ["sprite", "sfondi"]
    gruppi = []
    for a in scelta:
        if a == "sprite":
            gruppi += list(GRUPPI)
        elif a == "sfondi":
            gruppi += list(SFONDI)
        elif a in GRUPPI or a in SFONDI:
            gruppi.append(a)
        else:
            sys.exit("gruppo sconosciuto: %s (scegli fra sprite, sfondi, %s)" % (a, ", ".join(list(GRUPPI) + list(SFONDI))))
    for g in gruppi:
        print("==", g, flush=True)
        (GRUPPI.get(g) or SFONDI[g])()
        json.dump(META, open(mp, "w"), indent=1, sort_keys=True)
    print("fatto: %d immagini in %s" % (len(META), USCITA))


if __name__ == "__main__":
    principale()
