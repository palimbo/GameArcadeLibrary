# -*- coding: utf-8 -*-
"""
Polpo Ventosa - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                 # tutto: sprite, tessere delle pareti, fasce e cielo
    python sprite.py sprite          # solo gli sprite
    python sprite.py sfondi          # solo le tessere delle pareti, le fasce e il cielo
    python sprite.py otto tessere    # solo i gruppi nominati (vedi GRUPPI e SFONDI)

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/polpo-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo
trasparente per ogni fotogramma e meta.json con le ancore in pixel.
Poi atlante.py li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: la parete vista di fronte. Gli sprite sono ripresi con una camera
ortografica alzata di 8° (un filo dall'alto, per dare volume), le tessere delle
pareti con la camera ortografica perfettamente frontale, così si ripetono al pixel.
Luce: quella di scena.png, morbida e calda dall'alto a destra, con un riempimento
freddo e, sul polpo, il controluce turchese. Dietro gli oggetti appoggiati al muro
c'è un piano «shadow catcher»: l'ombra sulla parete resta nello sprite (pixel neri
semitrasparenti), e cade in basso a sinistra come sulle tessere.

Scala: la parete è larga 9 unità = 360 px del canvas verticale (40 px per unità).
Tutto si renderizza al doppio (RENDER = 2), e l'atlante tiene questa densità:
2 px dell'immagine per 1 px del canvas, nitidi anche sugli schermi ad alta densità.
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
                        sfera, ico, tubo, prisma, mescola, COL)

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "polpo-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "48"))
CAMPIONI_TESSERE = int(os.environ.get("CAMPIONI_TESSERE", "32"))
ELEVAZIONE = 8.0       # gradi: gli sprite sono visti un filo dall'alto
RENDER = 2             # tutto al doppio della misura sul canvas (la densità dell'atlante)
PPU_MURO = 40          # pixel del canvas per unità della parete (9 unità = 360 px)
META = {}

# luce di scena.png, un po' più calda
SOLE_DIR = Vector((-0.45, 0.6, -0.65)).normalized()     # verso cui va la luce: dall'alto a destra
SOLE_COL = "#FFEBCC"


# ---------------------------------------------------------------------------
# scena, luce, camere
# ---------------------------------------------------------------------------
def nuova_scena(campioni=CAMPIONI):
    sc = C.nuova_scena()
    sc.cycles.samples = campioni
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    C.mondo(sc, "#C9D6E8", 0.45)
    return sc


def luci(rim=False, centro=(0, 0, 0.6)):
    C.luce("SUN", "sole", 3.0, SOLE_COL, direzione=tuple(SOLE_DIR), ang=12)
    f = C.luce("SUN", "riempimento", 0.7, "#DDE8FF", direzione=(0.5, 0.8, -0.2), ang=30)
    f.data.use_shadow = False      # una sola ombra sul muro, quella del sole
    if rim:
        # controluce turchese dietro il polpo, ai due lati (come in scena.png, scalato)
        cx, cy, cz = centro
        for dx, dz, forza in ((-1.75, 1.75, 520), (1.75, 1.5, 380)):
            r = C.luce("AREA", "controluce", forza, "#2EC4B6", pos=(cx + dx, cy + 0.6, cz + dz), size=1.0)
            r.rotation_euler = (Vector(centro) - r.location).to_track_quat("-Z", "Y").to_euler()


def muro_ombra(y, larg=40.0):
    """Piano dietro l'oggetto che raccoglie soltanto l'ombra (shadow catcher)."""
    c = Costruttore()
    vs, fs = scatola(larg, 0.01, larg)
    c.aggiungi(vs, fs, materiale("catcher", "crema"))
    ob = C.oggetto(c.mesh("catcher"), T((0, y + 0.005, 0)))
    ob.is_shadow_catcher = True
    return ob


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


def scatta(nome, oggetti, ppu, ancora, punti=None, muro=None, margine=0.05, elev=ELEVAZIONE):
    """Inquadra gli oggetti con la camera ortografica (ppu = pixel del canvas per unità;
    si renderizza a ppu*RENDER) e salva il PNG. Con muro=y c'è lo shadow catcher in y
    e l'inquadratura comprende anche l'ombra."""
    destra, alto, avanti = assi_camera(elev)
    pts = punti_mesh(oggetti)
    if muro is not None:
        ombre = [p + SOLE_DIR * ((muro - p.y) / SOLE_DIR.y) for p in pts if p.y < muro]
        pts = pts + [Vector((p.x, muro, p.z)) for p in ombre]
        muro_ombra(muro)
    us = [p.dot(destra) for p in pts]
    vs = [p.dot(alto) for p in pts]
    ws = [p.dot(avanti) for p in pts]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    extra = 0.06 + (0.2 if muro is not None else 0.0)     # l'ombra morbida sfuma oltre il contorno
    du, dv = (u1 - u0) * (1 + 2 * margine) + extra, (v1 - v0) * (1 + 2 * margine) + extra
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
    salva(nome, cam, ancora, punti, 1)


def salva(nome, cam, ancora, punti, riduci, extra=None):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    voce = {"ancora": proietta(cam, ancora), "riduci": riduci}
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


# ---------------------------------------------------------------------------
# OTTO
# ---------------------------------------------------------------------------
PPU_OTTO = 38           # Otto (circa 2,2 unità con i tentacoli) è alto 80-90 px sul canvas
# pose in più, con gli stessi parametri di POSE_POLPO di costruisci.py
C.DIETRO["su"] = ([-60, -80, -95, -85, -100, -120], [40, 30, 15, -15, -30, -40], 0.95)
POSE_IN_PIU = {
    "riposo-1":  dict(tilt=0, sx=1.04, sz=0.97, L=(163, -55, 1.0), R=(17, 55, 1.0), dietro="appesi"),
    "riposo-2":  dict(tilt=0, sx=1, sz=1, L=(160, -55, 1.0), R=(20, 55, 1.0), dietro="appesi", palpebre=88),
    "presa-sx":  dict(tilt=10, sx=1.07, sz=0.94, L=(122, -28, 1.12), R=(-30, 45, 1.0), dietro="appesi"),
    "presa-dx":  dict(tilt=-10, sx=1.07, sz=0.94, L=(210, -45, 1.0), R=(58, 28, 1.12), dietro="appesi"),
    "carica":    dict(tilt=0, sx=0.9, sz=1.12, L=(118, -20, 1.35), R=(62, 20, 1.35), dietro="raccolti",
                      pupille=(0, 0.35)),
    "squish":    dict(tilt=0, sx=1.32, sz=0.62, L=(182, -20, 1.0), R=(-2, 20, 1.0), dietro="spalmati",
                      palpebre=70, bocca="onda"),
    "caduta":    dict(tilt=0, sx=0.95, sz=1.08, L=(128, 45, 1.0), R=(52, -45, 1.0), dietro="su",
                      bocca="o", pupille=(0, 0.45)),
    "festa":     dict(tilt=0, sx=1.0, sz=1.04, L=(128, -70, 1.15), R=(52, 70, 1.15), dietro="appesi",
                      guance=0.35, pupille=(0, 0.3)),
}
POSE_OTTO = [
    # nome dello sprite, posa
    ("otto-riposo-0", "neutra"), ("otto-riposo-1", "riposo-1"), ("otto-riposo-2", "riposo-2"),
    ("otto-allungo-sx", "presa_sx"), ("otto-allungo-dx", "presa_dx"),
    ("otto-presa-sx", "presa-sx"), ("otto-presa-dx", "presa-dx"),
    ("otto-carica", "carica"), ("otto-balzo", "balzo"),
    ("otto-scivolata", "scivolata"), ("otto-squish", "squish"), ("otto-caduta", "caduta"),
    ("otto-inchiostro", "inchiostro"), ("otto-seduto", "seduto"), ("otto-festa", "festa"),
]
C.POSE_POLPO.update(POSE_IN_PIU)
CENTRO_OTTO = (0, 0, 0.62)       # ancora: il centro del mantello, fra gli occhi (stesso punto in tutte le pose)


def g_otto():
    for nome, posa in POSE_OTTO:
        nuova_scena()
        c, info = C.polpo(posa)        # niente appoggia(): la base del mantello resta in (0, 0, 0)
        ob = metti(c, nome)
        luci(rim=True, centro=CENTRO_OTTO)
        punte = {}
        for n, pts in info["percorsi"]:
            if n in ("L", "R"):
                punte["punta" + ("Sx" if n == "L" else "Dx")] = tuple(pts[-1])
        scatta(nome, [ob], PPU_OTTO, CENTRO_OTTO, punte, muro=0.62)


# ---------------------------------------------------------------------------
# OSTACOLI
# ---------------------------------------------------------------------------
PPU_OSTACOLI = 52


def g_spugna():
    for nome, posa in (("spugna", "neutra"), ("spugna-strizza", "strizza")):
        nuova_scena()
        c = C.spugna(posa)
        # la spugna scorre su un'asta che esce dal muro: la giro un po', così l'asta si legge
        ob = metti(c, nome, T((0, -0.2, 0)))
        luci()
        zc = 0.25 * (1.18 if posa == "strizza" else 1.0)
        scatta(nome, [ob], PPU_OSTACOLI, (0, -0.2, zc), {"asta": (2.45, -0.2, zc)}, muro=0.12)


def ugello_parte(getto=None, bocca_sola=False):
    """L'ugello di costruisci.py diviso in due: il boccaglio (senza getto) e il getto da
    solo, con la lunghezza 'getto' (1 = quello del modello) e un'ondulazione."""
    c = Costruttore()
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    acqua = materiale("getto_acqua", "turchese", alpha=0.6, rough=0.1, emis=0.3)
    spruzzo = materiale("spruzzi", "turchese", alpha=0.75, rough=0.1, emis=0.3)
    zc = 0.25
    if getto is None:
        vs, fs = cilindro(8, 0.25, None, 0.06)
        c.aggiungi(vs, fs, metallo, M=T((0, 0.03, zc)) @ Rx(90) @ Rz(22.5))
        for k in range(4):
            a = math.radians(45 + 90 * k)
            vs, fs = cilindro(6, 0.03, None, 0.03)
            c.aggiungi(vs, fs, scuro, M=T((0.18 * math.cos(a), -0.01, zc + 0.18 * math.sin(a))) @ Rx(90))
        vs, fs = cilindro(8, 0.09, None, 0.3)
        c.aggiungi(vs, fs, metallo, M=T((0, -0.15, zc)) @ Rx(90))
        vs, fs = sfera(8, 6, 0.13)
        c.aggiungi(vs, fs, metallo, M=T((0, -0.33, zc)))
        vs, fs = cilindro(8, 0.15, None, 0.35)
        c.aggiungi(vs, fs, metallo, M=T((0.17, -0.33, zc)) @ Ry(90))
        vs, fs = cilindro(8, 0.15, 0.08, 0.1)
        c.aggiungi(vs, fs, metallo, M=T((0.395, -0.33, zc)) @ Ry(90))
        return c
    g, w = getto
    bocca = Vector((0.44, -0.33, zc))
    for j, (lung, r2, inc, gira) in enumerate(((1.15, 0.2, 0, 0), (0.85, 0.15, 7, 0), (0.85, 0.15, 7, 180),
                                               (0.75, 0.13, 7, 90), (0.75, 0.13, 7, 270))):
        ln = lung * g * (1 + 0.08 * math.sin(w + j * 1.7))
        vs, fs = cilindro(8, 0.075, r2 * (0.8 + 0.2 * g), ln)
        d = Matrix.Rotation(math.radians(gira + 25 * w), 4, "X") @ Rz(inc)
        c.aggiungi(vs, fs, acqua, M=T(bocca) @ d @ Ry(90) @ T((0, 0, ln / 2)))
    for dx, dy, dz, r in ((1.62, 0.0, 0.2, 0.06), (1.68, -0.08, -0.02, 0.05), (1.55, 0.05, -0.2, 0.045),
                          (1.4, 0.02, 0.28, 0.035)):
        x = 0.44 + (dx - 0.44) * g * (1 + 0.05 * math.cos(w * 2 + dz * 9))
        vs, fs = ico(0, r)
        c.aggiungi(vs, fs, spruzzo, M=T((x, -0.33 + dy, zc + dz * (0.7 + 0.3 * math.sin(w + dx)))))
    return c


def g_ugello():
    nuova_scena()
    ob = metti(ugello_parte(), "ugello")
    luci()
    # l'ancora è il centro della flangia sul muro; «bocca» è dove parte il getto
    scatta("ugello", [ob], PPU_OSTACOLI, (0, 0, 0.25), {"bocca": (0.44, -0.33, 0.25)}, muro=0.06)
    for i, (g, w) in enumerate(((0.35, 0.0), (0.7, 1.2), (1.0, 2.4), (1.0, 3.9))):
        nuova_scena()
        ob = metti(ugello_parte(getto=(g, w)), "getto-%d" % i)
        luci()
        # stessa ancora dell'ugello: il gioco li disegna nello stesso punto
        # (niente ombra: l'acqua è trasparente)
        scatta("getto-%d" % i, [ob], PPU_OSTACOLI, (0, 0, 0.25), {"bocca": (0.44, -0.33, 0.25)})


def g_cartello():
    nuova_scena()
    c = C.cartello()
    ob = metti(c, "cartello")
    luci()
    scatta("cartello", [ob], PPU_OSTACOLI, (0, 0, 0.3), muro=0.03)


def gabbiano_ali(diedro, freccia=0.0, ciuffo=False, piega=0.0):
    """Il gabbiano di costruisci.py con le ali libere (diedro e freccia in gradi; piega =
    quanto la punta dell'ala scende rispetto alla parte interna), per il battito."""
    c = Costruttore()
    bianco = materiale("gabbiano_bianco", "crema", rough=0.6)
    grigio = materiale("gabbiano_ali", "pietra", rough=0.6)
    punte = materiale("gabbiano_punte", "ombra", rough=0.6)
    becco = materiale("gabbiano_becco", "sole", rough=0.5)
    occhio = materiale("polpo_pupille", "ombra", rough=0.3)
    xs = [-0.45, -0.34, -0.18, 0.0, 0.15, 0.27]
    zs = [0.02, 0.0, 0.0, 0.0, 0.02, 0.05]
    rr = [0.03, 0.08, 0.12, 0.14, 0.12, 0.09]
    vs, fs = tubo([(x, 0, z) for x, z in zip(xs, zs)], rr, lati=8, punta=0.03, rot0=math.pi / 8)
    c.aggiungi(vs, fs, bianco)
    vs, fs = sfera(8, 6, 0.11)
    c.aggiungi(vs, fs, bianco, M=T((0.33, 0, 0.1)))
    vs, fs = cilindro(6, 0.035, 0.0, 0.15)
    c.aggiungi(vs, fs, becco, M=T((0.49, 0, 0.085)) @ Ry(95))
    for y in (-1, 1):
        vs, fs = sfera(6, 4, 0.024)
        c.aggiungi(vs, fs, occhio, M=T((0.39, y * 0.08, 0.14)))
    coda = [(-0.0, -0.08), (0.0, 0.08), (-0.16, 0.13), (-0.2, 0.0), (-0.16, -0.13)]
    vs, fs = prisma(coda, 0.025)
    c.aggiungi(vs, fs, grigio, M=T((-0.4, 0, 0.03)) @ Rx(90))
    if ciuffo:
        for a in (-30, 0, 35):
            vs, fs = cilindro(4, 0.025, 0.0, 0.14)
            c.aggiungi(vs, fs, bianco, M=T((0.32, 0, 0.12)) @ Ry(a) @ T((0, 0, 0.13)))
    interna = [(0.0, 0.13), (0.55, 0.09), (0.55, -0.13), (0.0, -0.17)]
    esterna = [(0.0, 0.09), (0.43, -0.06), (0.37, -0.16), (0.0, -0.13)]
    for lato in (1, -1):
        M = T((0.05, lato * 0.08, 0.07)) @ Rx(lato * diedro) @ Rz(lato * freccia)
        for forma, mat, Mx in ((interna, grigio, Matrix.Identity(4)),
                               (esterna, punte, T((0, lato * 0.55, 0)) @ Rx(-lato * piega))):
            vs, fs = prisma([(v, u) for u, v in forma], 0.025)
            vs = [(x, lato * z, -y) for x, y, z in vs]
            c.aggiungi(vs, fs, mat, M=M @ Mx)
    return c


PPU_GABBIANO = 56
# il gabbiano vola verso destra (testa a +x), girato di 3/4 verso chi guarda per mostrare le ali
GIRO_GABBIANO = Rz(-18) @ Rx(-28)


def g_gabbiano():
    fot = [("gabbiano-volo-0", dict(diedro=55, piega=-20)),
           ("gabbiano-volo-1", dict(diedro=12, piega=8)),
           ("gabbiano-volo-2", dict(diedro=-32, piega=18)),
           ("gabbiano-picchiata", dict(diedro=22, freccia=58)),
           ("gabbiano-spennacchiato", dict(diedro=72, piega=-30, freccia=-10, ciuffo=True))]
    for nome, kw in fot:
        nuova_scena()
        c = gabbiano_ali(**kw)
        giro = GIRO_GABBIANO
        if "picchiata" in nome:
            giro = Ry(42) @ giro                    # becco in giù
        elif "spennacchiato" in nome:
            giro = Ry(-14) @ giro
        ob = metti(c, nome, giro)
        luci()
        scatta(nome, [ob], PPU_GABBIANO, (0, 0, 0.05), {"becco": tuple(giro @ Vector((0.56, 0, 0.08)))},
               margine=0.06)


# ---------------------------------------------------------------------------
# OGGETTI DA RACCOGLIERE (ruotano sul proprio asse: 12 fotogrammi da 30°)
# ---------------------------------------------------------------------------
GIRI = 12


def g_raccolta():
    for nome, fn, ppu, alza in (("conchiglia", C.conchiglia, 92, 0), ("stella", C.stella, 84, 0),
                                ("perla", C.perla, 74, 0)):
        for i in range(GIRI):
            nuova_scena()
            c = fn()
            zs = [p[2] for p in c.v]
            zc = (min(zs) + max(zs)) / 2
            ob = metti(c, "%s-%d" % (nome, i), Rz(30 * i) @ Rx(-10) @ T((0, 0, -zc)))
            luci()
            scatta("%s-%d" % (nome, i), [ob], ppu, (0, 0, 0), margine=0.04)
    nuova_scena()
    c = C.goccia()
    ob = metti(c, "goccia", T((0, 0, -0.12)))
    luci()
    scatta("goccia", [ob], 96, (0, 0, 0), margine=0.04)


def nuvola_inchiostro(fase):
    """Sbuffo d'inchiostro: palline blu-viola che si aprono (fase 0..2)."""
    rnd = random.Random(7)
    c = Costruttore()
    m1 = materiale("inchiostro", "#2B2D42", rough=0.8)
    m2 = materiale("inchiostro_viola", "#4A3A78", rough=0.7)
    k = (0.55, 0.85, 1.1)[fase]
    for j in range(11):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.0, 0.42) * k
        r = rnd.uniform(0.13, 0.26) * (0.7 + 0.3 * k) * (1.0 if fase < 2 else 0.85)
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, m2 if j % 3 == 0 else m1, M=T((d * math.cos(a), -0.1 * rnd.random(), d * math.sin(a))))
    if fase == 2:     # goccioline staccate
        for j in range(6):
            a = math.tau * j / 6 + 0.4
            vs, fs = ico(0, 0.05)
            c.aggiungi(vs, fs, m1, M=T((0.75 * math.cos(a), -0.05, 0.75 * math.sin(a))))
    return c


def ventosa_segno():
    """Ventosa vista di fronte: il segno della presa sul muro."""
    c = Costruttore()
    rosa = materiale("polpo_ventose", "ventosa", rough=0.5)
    scuro = materiale("ventosa_dentro", "tentacolo_dietro", rough=0.6)
    vs, fs = cilindro(10, 0.11, 0.09, 0.04)
    c.aggiungi(vs, fs, rosa, M=Rx(90))
    vs, fs = cilindro(10, 0.055, None, 0.02)
    c.aggiungi(vs, fs, scuro, M=T((0, -0.02, 0)) @ Rx(90))
    return c


def g_effetti():
    for i in range(3):
        nuova_scena()
        ob = metti(nuvola_inchiostro(i), "inchiostro-%d" % i)
        luci()
        scatta("inchiostro-%d" % i, [ob], 48, (0, 0, 0), margine=0.04)
    nuova_scena()
    ob = metti(ventosa_segno(), "ventosa")
    luci()
    scatta("ventosa", [ob], 60, (0, 0, 0), margine=0.08, muro=0.03)


# ---------------------------------------------------------------------------
# ARREDI DELLE PARETI: finestra con il davanzale, pozzanghera, antenna, banderuola
# ---------------------------------------------------------------------------
def finestra():
    c = Costruttore()
    crema = materiale("davanzale", "crema", rough=0.6)
    vetro = materiale("finestra_vetro", "notte", rough=0.2)
    riflesso = materiale("vetro_riflesso", "#FFFFFF", alpha=0.25, rough=0.1, emis=0.5)
    vaso = materiale("vaso", "crema", rough=0.5)
    fiore = materiale("gerani", "corallo", rough=0.6)
    foglia = materiale("foglie", "salvia", rough=0.7)
    vs, fs = scatola(3.0, 0.1, 3.3)
    c.aggiungi(vs, fs, vetro, M=T((0, -0.04, 1.85)))
    for x, z in ((-0.7, 2.6), (0.75, 1.1)):
        vs, fs = scatola(0.18, 0.01, 0.9)
        c.aggiungi(vs, fs, riflesso, M=T((x, -0.1, z)) @ Ry(-30))
    for sx, sz, x, z in [(3.3, 0.18, 0, 3.6), (0.18, 3.5, -1.56, 1.85), (0.18, 3.5, 1.56, 1.85),
                         (0.1, 3.3, 0, 1.85), (3.1, 0.1, 0, 2.0)]:
        vs, fs = scatola(sx, 0.16, sz)
        c.aggiungi(vs, fs, crema, M=T((x, -0.1, z)))
    vs, fs = scatola(3.8, 0.55, 0.2, smusso=0.03)          # davanzale (il piano è a z = 0,1)
    c.aggiungi(vs, fs, crema, M=T((0, -0.22, 0.0)))
    vs, fs = cilindro(8, 0.22, 0.3, 0.45)                  # vaso di gerani a sinistra
    c.aggiungi(vs, fs, vaso, M=T((-1.1, -0.25, 0.325)))
    for dx, dz, r in [(-0.25, 0.65, 0.22), (0.1, 0.75, 0.25), (0.3, 0.6, 0.2), (-0.05, 0.95, 0.2), (-0.35, 0.9, 0.16)]:
        vs, fs = ico(1, r * 0.9)
        c.aggiungi(vs, fs, foglia, M=T((-1.1 + dx * 1.1, -0.3, dz - 0.1)))
        vs, fs = ico(1, r * 0.55)
        c.aggiungi(vs, fs, fiore, M=T((-1.1 + dx, -0.45, dz + 0.12)))
    return c


def pozzanghera():
    c = Costruttore()
    acqua = materiale("pozzanghera", "turchese", rough=0.05, emis=0.25)
    luce = materiale("polpo_riflessi", "#FFFFFF", rough=0.2, emis=1.5)
    vs, fs = cilindro(10, 0.5, None, 0.03)
    c.aggiungi(vs, fs, acqua, M=Sc(1, 0.42, 1))
    vs, fs = ico(0, 0.04)
    c.aggiungi(vs, fs, luce, M=T((0.18, -0.08, 0.02)) @ Sc(2.2, 0.6, 0.4))
    return c


def antenna():
    c = Costruttore()
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    vs, fs = cilindro(6, 0.07, None, 7.0)
    c.aggiungi(vs, fs, metallo, M=T((0, 0, 3.5)))
    vs, fs = scatola(2.4, 0.08, 0.08)
    c.aggiungi(vs, fs, metallo, M=T((0, 0, 6.7)))
    for k in range(6):
        h = 0.9 - 0.08 * k
        vs, fs = scatola(0.06, 0.06, h)
        c.aggiungi(vs, fs, metallo, M=T((-1.0 + 0.4 * k, 0, 6.7)))
    vs, fs = scatola(1.6, 0.06, 0.06)
    c.aggiungi(vs, fs, metallo, M=T((0, 0, 5.5)))
    vs, fs = scatola(0.5, 0.4, 0.3)
    c.aggiungi(vs, fs, scuro, M=T((0, 0, 0.15)))
    return c


def banderuola():
    c = Costruttore()
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    pesce = materiale("banderuola", "sole", rough=0.4, metal=0.3)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    vs, fs = cilindro(6, 0.06, None, 5.3)
    c.aggiungi(vs, fs, metallo, M=T((0, 0, 2.65)))
    for a in (0, 90):
        vs, fs = scatola(1.4, 0.05, 0.05)
        c.aggiungi(vs, fs, metallo, M=T((0, 0, 3.8)) @ Rz(a + 30))
    for a in (0, 90, 180, 270):
        vs, fs = ico(0, 0.09)
        c.aggiungi(vs, fs, pesce, M=T((0.7 * math.cos(math.radians(a + 30)), 0.7 * math.sin(math.radians(a + 30)), 3.8)))
    contorno = [(1.0, 0.0), (0.75, 0.22), (0.3, 0.32), (-0.2, 0.25), (-0.55, 0.05),
                (-0.9, 0.35), (-0.85, 0.0), (-0.9, -0.35), (-0.55, -0.05), (-0.2, -0.25), (0.3, -0.32), (0.75, -0.22)]
    vs, fs = prisma(contorno, 0.06)
    c.aggiungi(vs, fs, pesce, M=T((0, 0, 5.3)) @ Sc(1.1, 1, 1.1))
    vs, fs = ico(0, 0.07)
    c.aggiungi(vs, fs, scuro, M=T((0.65, -0.05, 5.4)))
    vs, fs = cilindro(6, 0.12, 0.0, 0.3)
    c.aggiungi(vs, fs, metallo, M=T((0, 0, 5.0)) @ Rx(180))
    return c


def g_arredi():
    nuova_scena()
    ob = metti(finestra(), "finestra")
    luci()
    # ancora: il centro del bordo davanti del davanzale; «pozzanghera» dove va la pozza
    scatta("finestra", [ob], PPU_MURO, (0, -0.5, 0.1), {"pozzanghera": (0.3, -0.25, 0.1)},
           muro=0.06, elev=0)
    nuova_scena()
    ob = metti(pozzanghera(), "pozzanghera")
    luci()
    # vista più dall'alto, se no una pozza piatta è solo una riga
    scatta("pozzanghera", [ob], PPU_MURO, (0, 0, 0), margine=0.1, elev=35)
    for nome, fn, anc in (("antenna", antenna, (0, 0, 0)), ("banderuola", banderuola, (0, 0, 0))):
        nuova_scena()
        ob = metti(fn(), nome)
        luci()
        scatta(nome, [ob], PPU_MURO, anc, margine=0.04, elev=0)


# ---------------------------------------------------------------------------
# TESSERE DELLE PARETI: 9 unità di larghezza (360 px del canvas), periodiche in
# verticale E in orizzontale. Il contenuto si costruisce ripetuto 3 x 3 volte, così
# anche le ombre al bordo sono quelle della tessera accanto; la camera è frontale
# e inquadra esattamente la tessera di mezzo.
# ---------------------------------------------------------------------------
LARGO = 9.0
BORDO = 16


def ripeti(costruisci, H, nome):
    """Costruisce la tessera (funzione c, dx, dz) nelle 9 copie e ne fa un oggetto."""
    c = Costruttore()
    for dx in (-LARGO, 0, LARGO):
        for dz in (-H, 0, H):
            costruisci(c, dx, dz)
    return metti(c, nome)


def scatta_tessera(nome, H, extra=None, z0=0.0, trasparente=False):
    """Camera frontale ortografica sulla tessera centrale [-4,5, 4,5] x [z0, z0 + H]."""
    sc = bpy.context.scene
    k = PPU_MURO * RENDER
    # si renderizza con un bordo in più di BORDO px per lato (atlante.py lo toglie): il
    # denoiser lavora peggio sul bordo dell'immagine e lascerebbe una riga sulla giunta
    rx, ry = round(LARGO * k) + 2 * BORDO, round(H * k) + 2 * BORDO
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.film_transparent = trasparente
    cd = bpy.data.cameras.new("CamTessera")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamTessera", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, -30, z0 + H / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    v = {"tessera": True, "unita": [LARGO, H], "bordo": BORDO}
    v.update(extra or {})
    salva(nome, cam, (0, 0, z0), None, 1, v)


def t_vetro(c, dx, dz, H=8.0):
    rnd = random.Random(1)
    fondo = materiale("vasca_fondo", "notte", rough=0.9)
    fondo2 = materiale("vasca_fondo2", mescola(COL["notte"], COL["turchese"], 0.18), rough=0.9)
    alghe = materiale("alghe", "salvia", rough=0.7)
    alghe2 = materiale("alghe_scure", mescola(COL["salvia"], COL["notte"], 0.35), rough=0.7)
    bolle = materiale("bolle", "crema", alpha=0.55, rough=0.1, emis=0.2)
    vetro = materiale("vetro_acquario", "turchese", alpha=0.4, rough=0.05)
    lucido = materiale("vetro_riflesso", "#FFFFFF", alpha=0.22, rough=0.1, emis=0.5)
    if dx == 0 and dz == 0:
        # fondo e vetro una volta sola, grandi come le 9 copie: due lastre che si toccano
        # lascerebbero una riga (doppia trasparenza) sulla giunta
        vs, fs = scatola(3 * LARGO, 0.1, 3 * H)
        c.aggiungi(vs, fs, fondo, M=T((0, 1.6, H / 2)))
        vs, fs = scatola(3 * LARGO, 0.06, 3 * H)
        c.aggiungi(vs, fs, vetro, M=T((0, 0.0, H / 2)))
    # sassi di luce sul fondo (macchie più chiare, periodiche)
    for k in range(6):
        vs, fs = ico(1, rnd.uniform(0.5, 0.9))
        c.aggiungi(vs, fs, fondo2, M=T((dx + rnd.uniform(-4.5, 4.5), 1.5, dz + rnd.uniform(0, H))) @ Sc(1.6, 0.1, 1))
    # alghe a nastro: ondulate con un periodo che divide H, così continuano da una tessera all'altra
    for k in range(8):
        x0 = -4.0 + k * 1.15 + rnd.uniform(-0.25, 0.25)
        fase = rnd.uniform(0, math.tau)
        amp = rnd.uniform(0.25, 0.45)
        y = 0.8 + 0.25 * (k % 3)
        n = 17
        pts = [(dx + x0 + amp * math.sin(2 * math.pi * 2 * i / (n - 1) + fase), y, dz + H * i / (n - 1)) for i in range(n)]
        pts = [(pts[0][0], y, dz - 0.3)] + pts + [(pts[-1][0], y, dz + H + 0.3)]
        rr = [0.2 + 0.04 * math.sin(i * 1.3 + k) for i in range(len(pts))]
        vs, fs = tubo(pts, rr, lati=4)
        c.aggiungi(vs, fs, alghe if k % 3 else alghe2, M=T((0, y, 0)) @ Sc(1, 0.35, 1) @ T((0, -y, 0)))
    for k in range(16):
        r = rnd.uniform(0.07, 0.2)
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, bolle, M=T((dx + rnd.uniform(-4.4, 4.4), 0.45, dz + rnd.uniform(0, H))))
    for x, z in ((-1.8, 5.5), (2.3, 1.6)):
        for w, ox in ((0.35, 0), (0.15, 0.55)):
            vs, fs = scatola(w, 0.01, 3.2)
            c.aggiungi(vs, fs, lucido, M=T((dx + x + ox, -0.05, dz + z)) @ Ry(-30))


def t_montante(c, dx, dz, H=2.0):
    """Montante della vasca (la cornice blu notte con i rivetti), da mettere ai lati."""
    cornice = materiale("cornice", "notte", rough=0.5, metal=0.2)
    rivetti = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    if dx != 0:
        return
    vs, fs = scatola(0.4, 0.4, H)
    c.aggiungi(vs, fs, cornice, M=T((0, -0.05, dz + H / 2)))
    vs, fs = scatola(0.08, 0.42, H)
    c.aggiungi(vs, fs, materiale("cornice_luce", mescola(COL["notte"], COL["turchese"], 0.35), rough=0.5),
               M=T((0.16, -0.06, dz + H / 2)))
    vs, fs = ico(0, 0.065)
    c.aggiungi(vs, fs, rivetti, M=T((-0.03, -0.27, dz + 1.0)))


def t_piastrelle(c, dx, dz, H=8.0):
    rnd = random.Random(2)
    fuga = materiale("fughe", "fuga", rough=0.9)
    crema = materiale("piastrella", "crema", rough=0.35)
    turc = materiale("piastrella_decorata", "turchese", rough=0.35)
    vs, fs = scatola(LARGO, 0.08, H)
    c.aggiungi(vs, fs, fuga, M=T((dx, 0.04, dz + H / 2)))
    for j in range(int(H)):
        for i in range(9):
            deco = ((i + j * 2) % 7 == 0) or rnd.random() < 0.05
            vs, fs = scatola(0.92, 0.06, 0.92)
            c.aggiungi(vs, fs, turc if deco else crema, M=T((dx - 4 + i, -0.03, dz + 0.5 + j)))
            if deco:
                vs, fs = scatola(0.34, 0.03, 0.34)
                c.aggiungi(vs, fs, crema, M=T((dx - 4 + i, -0.07, dz + 0.5 + j)) @ Ry(45))


def t_mattoni(c, dx, dz, H=4.0):
    m1 = materiale("mattone", "legno", rough=0.85)
    m2 = materiale("mattone_scuro", "mattone2", rough=0.85)
    m3 = materiale("mattone_chiaro", mescola(COL["legno"], COL["crema"], 0.14), rough=0.85)
    malta = materiale("malta", "fuga", rough=0.95)
    vs, fs = scatola(LARGO, 0.08, H)
    c.aggiungi(vs, fs, malta, M=T((dx, 0.04, dz + H / 2)))
    rnd = random.Random(3)
    righe = int(H / 0.5)
    tinte = [[rnd.random() for _ in range(9)] for _ in range(righe)]
    for r in range(righe):
        sf = 0.5 if r % 2 else 0.0
        for i in range(9):
            x = -4.5 + sf + i + 0.5          # centro del mattone; il nono di una fila sfalsata esce a destra
            t = tinte[r][i]
            col = m1 if t < 0.55 else m2 if t < 0.85 else m3
            vs, fs = scatola(0.93, 0.12, 0.43)
            c.aggiungi(vs, fs, col, M=T((dx + x, -0.04, dz + 0.25 + 0.5 * r)))


def t_tegole(c, dx, dz, H=7.0):
    t1 = materiale("tegola", "corallo", rough=0.7)
    t2 = materiale("tegola_scura", "macchia", rough=0.7)
    vs, fs = scatola(LARGO, 0.08, H)
    c.aggiungi(vs, fs, materiale("sottotetto", "macchia", rough=0.9), M=T((dx, 0.04, dz + H / 2)))
    arco = [(0.45 * math.cos(math.radians(a)), 0.45 + 0.45 * math.sin(math.radians(a))) for a in (0, -45, -90, -135, -180)]
    forma = [(-0.45, 0.85), (0.45, 0.85)] + arco
    passo = 0.7
    file = int(round(H / passo))
    # dall'alto verso il basso: le file più basse coprono quelle sopra
    for fila in range(file - 1, -1, -1):
        z = dz + fila * passo
        sf = 0.5 if fila % 2 else 0.0
        for i in range(9):
            x = -4.5 + i + sf
            scura = (i * 7 + fila * 3) % 5 == 0
            vs, fs = prisma([(xx * 0.97, zz) for xx, zz in forma], 0.08, retro=False, senza_lato=0)
            c.aggiungi(vs, fs, t2 if scura else t1, M=T((dx + x, -0.14, z)) @ Rx(-16))


def g_tessere():
    for nome, fn, H in (("vetro", t_vetro, 8.0), ("piastrelle", t_piastrelle, 8.0),
                        ("mattoni", t_mattoni, 4.0), ("tegole", t_tegole, 7.0)):
        nuova_scena(CAMPIONI_TESSERE)
        ripeti(lambda c, dx, dz: fn(c, dx, dz, H), H, nome)
        luci()
        scatta_tessera("tessera-" + nome, H)
    # montante: striscia stretta (0,5 unità) con la sua ombra, sfondo trasparente
    nuova_scena(CAMPIONI_TESSERE)
    H = 2.0
    ripeti(lambda c, dx, dz: t_montante(c, dx, dz, H), H, "montante")
    luci()
    muro_ombra(0.0)
    sc = bpy.context.scene
    k = PPU_MURO * RENDER
    rx, ry = round(0.8 * k) + 2 * BORDO, round(H * k) + 2 * BORDO
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamTessera")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cam = bpy.data.objects.new("CamTessera", cd)
    sc.collection.objects.link(cam)
    cam.location = (0.0, -30, H / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    # ancora: il centro del montante sul bordo basso
    salva("tessera-montante", cam, (0, 0, 0), None, 1, {"tessera": True, "unita": [0.8, H], "bordo": BORDO})


# ---------------------------------------------------------------------------
# FASCE: i passaggi fra una zona e l'altra, larghe 9 unità e periodiche in
# orizzontale, con lo sfondo trasparente (l'ombra sul muro resta).
# ---------------------------------------------------------------------------
def f_acquario(c, dx):
    cornice = materiale("cornice", "notte", rough=0.5, metal=0.2)
    luce = materiale("cornice_luce", mescola(COL["notte"], COL["turchese"], 0.35), rough=0.5)
    rivetti = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    vs, fs = scatola(LARGO, 0.42, 0.45)
    c.aggiungi(vs, fs, cornice, M=T((dx, -0.05, 0.0)))
    vs, fs = scatola(LARGO, 0.44, 0.07)
    c.aggiungi(vs, fs, luce, M=T((dx, -0.06, 0.19)))
    for i in range(6):
        vs, fs = ico(0, 0.06)
        c.aggiungi(vs, fs, rivetti, M=T((dx - 4.5 + 0.75 + 1.5 * i, -0.28, -0.04)))


def f_cornicione(c, dx):
    crema = materiale("davanzale", "crema", rough=0.6)
    ombra = materiale("cornicione_ombra", mescola(COL["crema"], COL["pietra"], 0.35), rough=0.6)
    vs, fs = scatola(LARGO, 0.3, 0.22)
    c.aggiungi(vs, fs, ombra, M=T((dx, -0.1, -0.2)))
    vs, fs = scatola(LARGO, 0.5, 0.2)
    c.aggiungi(vs, fs, crema, M=T((dx, -0.2, 0.0)))
    vs, fs = scatola(LARGO, 0.38, 0.14)
    c.aggiungi(vs, fs, crema, M=T((dx, -0.14, 0.17)))
    for i in range(9):             # mensoline sotto il cornicione
        vs, fs = scatola(0.22, 0.3, 0.22)
        c.aggiungi(vs, fs, crema, M=T((dx - 4.0 + i, -0.12, -0.4)))


def f_grondaia(c, dx):
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    vs, fs = cilindro(8, 0.24, None, LARGO)
    c.aggiungi(vs, fs, metallo, M=T((dx, -0.42, 0.0)) @ Ry(90) @ Rz(22.5))
    vs, fs = scatola(LARGO, 0.05, 0.28)
    c.aggiungi(vs, fs, metallo, M=T((dx, -0.2, 0.0)))
    for i in range(3):
        vs, fs = scatola(0.08, 0.5, 0.55)
        c.aggiungi(vs, fs, scuro, M=T((dx - 3.0 + 3.0 * i, -0.3, 0.05)))


def f_colmo(c, dx):
    tegola2 = materiale("tegola_scura", "macchia", rough=0.7)
    t1 = materiale("tegola", "corallo", rough=0.7)
    vs, fs = cilindro(8, 0.3, None, LARGO)
    c.aggiungi(vs, fs, tegola2, M=T((dx, -0.15, 0.0)) @ Ry(90) @ Rz(22.5))
    for i in range(9):
        vs, fs = cilindro(8, 0.32, 0.3, 0.12)
        c.aggiungi(vs, fs, t1, M=T((dx - 4.0 + i, -0.15, 0.0)) @ Ry(90) @ Rz(22.5))


FASCE = {
    # nome: (costruttore, altezza in unità, z del bordo basso, z di attacco = dove finisce la zona sotto)
    "acquario": (f_acquario, 0.8, -0.4),
    "cornicione": (f_cornicione, 1.0, -0.6),
    "grondaia": (f_grondaia, 1.0, -0.5),
    "colmo": (f_colmo, 0.8, -0.4),
}


def g_fasce():
    for nome, (fn, H, z0) in FASCE.items():
        nuova_scena(CAMPIONI_TESSERE)
        c = Costruttore()
        for dx in (-LARGO, 0, LARGO):
            fn(c, dx)
        metti(c, "fascia-" + nome)
        luci()
        muro_ombra(0.0)
        # l'ombra cade più in basso dell'oggetto: la fascia comprende anche quella
        scatta_tessera("fascia-" + nome, H, {"fascia": True, "z0": z0}, z0=z0, trasparente=True)


# ---------------------------------------------------------------------------
# CIELO: il tramonto sul mare visto dal tetto, con la città lontana
# (sfondo della cima, e dei lati sul canvas orizzontale)
# ---------------------------------------------------------------------------
def cielo(larg, alto):
    rnd = random.Random(5)
    c = Costruttore()
    nb = 12
    tappe = ["#FFD36A", "sole", "#FF9F6B", "#D9729A", "viola", "#4A3A8A"]
    for k in range(nb):
        t = k / (nb - 1) * (len(tappe) - 1)
        a, b = int(t), min(int(t) + 1, len(tappe) - 1)
        col = mescola(COL.get(tappe[a], tappe[a]), COL.get(tappe[b], tappe[b]), t - a)
        h = alto / nb
        vs, fs = scatola(larg, 0.05, h + 0.01)
        c.aggiungi(vs, fs, materiale("cielo_%d" % k, col, rough=1.0, emis=0.75), M=T((0, 6.0, h * (k + 0.5))))
    # sole basso sul mare
    vs, fs = cilindro(14, 1.1, None, 0.05)
    c.aggiungi(vs, fs, materiale("sole_disco", "#FFF4C8", rough=1, emis=0.85), M=T((2.2, 5.8, 1.9)) @ Rx(90))
    vs, fs = cilindro(14, 1.55, None, 0.05)
    c.aggiungi(vs, fs, materiale("sole_alone", "#FFE08A", rough=1, emis=0.75), M=T((2.2, 5.85, 1.9)) @ Rx(90))
    # mare: fasce turchese e blu notte con le scie del sole
    for k, (z, col) in enumerate(((1.3, mescola(COL["turchese"], COL["notte"], 0.25)),
                                   (0.85, mescola(COL["turchese"], COL["notte"], 0.45)),
                                   (0.4, mescola(COL["turchese"], COL["notte"], 0.65)))):
        vs, fs = scatola(larg, 0.05, 0.45 + 0.01)
        c.aggiungi(vs, fs, materiale("mare_%d" % k, col, rough=1, emis=0.75), M=T((0, 5.5 - 0.1 * k, z)))
    for k in range(7):
        w = 1.4 - 0.15 * k
        vs, fs = scatola(w, 0.02, 0.06)
        c.aggiungi(vs, fs, materiale("scia", "#FFE9A8", rough=1, emis=0.85),
                   M=T((2.2 + rnd.uniform(-0.2, 0.2), 5.2, 1.45 - 0.17 * k)))
    # città lontana: tetti e campanili in viola scuro sopra il mare (in basso)
    citta = materiale("citta", mescola(COL["viola"], COL["notte"], 0.55), rough=1, emis=0.75)
    citta2 = materiale("citta2", mescola(COL["viola"], COL["notte"], 0.3), rough=1, emis=0.75)
    x = -larg / 2
    while x < larg / 2:
        w = rnd.uniform(0.5, 1.3)
        h = rnd.uniform(0.2, 0.9)
        m = citta if rnd.random() < 0.6 else citta2
        vs, fs = scatola(w, 0.05, h)
        c.aggiungi(vs, fs, m, M=T((x + w / 2, 4.5, h / 2)))
        if rnd.random() < 0.35:          # tetto a punta
            vs, fs = prisma([(-w / 2, 0), (w / 2, 0), (0, w * 0.45)], 0.05)
            c.aggiungi(vs, fs, m, M=T((x + w / 2, 4.5, h)))
        if rnd.random() < 0.08:          # campanile
            vs, fs = scatola(0.25, 0.05, 1.6)
            c.aggiungi(vs, fs, citta, M=T((x + w / 2, 4.45, 0.8)))
            vs, fs = prisma([(-0.16, 0), (0.16, 0), (0, 0.35)], 0.05)
            c.aggiungi(vs, fs, citta, M=T((x + w / 2, 4.45, 1.6)))
        x += w
    # nuvole low-poly crema/rosa
    nuv = materiale("nuvole", "crema", rough=0.9, emis=0.6)
    nuv2 = materiale("nuvole_rosa", "#FFD1C4", rough=0.9, emis=0.6)
    for k in range(int(larg * alto / 30)):
        cx, cz, s = rnd.uniform(-larg / 2, larg / 2), rnd.uniform(3.2, alto - 1.0), rnd.uniform(0.6, 1.1)
        m = nuv if cz > alto * 0.55 else nuv2
        for ddx, ddz, r in ((0, 0, 0.55), (0.6, -0.1, 0.4), (-0.6, -0.12, 0.42), (0.25, 0.25, 0.38)):
            vs, fs = ico(1, r * s)
            c.aggiungi(vs, fs, m, M=T((cx + ddx * s, 3.0, cz + ddz * s)) @ Sc(1.4, 0.5, 0.75))
    return c


def g_cielo():
    for verso, (w, h) in (("v", (9.0, 16.0)), ("o", (16.0, 9.0))):
        nuova_scena(CAMPIONI_TESSERE)
        metti(cielo(w + 2, h), "cielo")
        # niente sole: il cielo è fatto di colori emessi (escono uguali alla palette) e solo
        # un filo di luce ambiente dà le faccette alle nuvole
        sc = bpy.context.scene
        C.mondo(sc, "#FFE6D0", 0.35)
        k = PPU_MURO * RENDER
        rx, ry = round(w * k), round(h * k)
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        sc.render.film_transparent = False
        cd = bpy.data.cameras.new("CamCielo")
        cd.type = "ORTHO"
        cd.ortho_scale = max(rx, ry) / k
        cam = bpy.data.objects.new("CamCielo", cd)
        sc.collection.objects.link(cam)
        cam.location = (0, -30, h / 2)
        cam.rotation_euler = (math.radians(90), 0, 0)
        sc.camera = cam
        # ancora: la linea dell'orizzonte (il bordo alto del mare)
        salva("cielo-" + verso, cam, (0, 0, 1.525), None, 1, {"cielo": True, "unita": [w, h]})


GRUPPI = {
    "otto": g_otto, "spugna": g_spugna, "ugello": g_ugello, "cartello": g_cartello,
    "gabbiano": g_gabbiano, "raccolta": g_raccolta, "effetti": g_effetti, "arredi": g_arredi,
}
SFONDI = {"tessere": g_tessere, "fasce": g_fasce, "cielo": g_cielo}


# ---------------------------------------------------------------------------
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
