# -*- coding: utf-8 -*-
"""
Rodeo dei Carrelli - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                    # tutto: sprite e strisce della via
    python sprite.py sprite             # solo gli sprite
    python sprite.py via                # solo le strisce della via (e i loro pezzi alti)
    python sprite.py carrello prodotti  # solo i gruppi nominati (vedi GRUPPI e STRISCE)
    python sprite.py via:molo,arrivo    # solo alcune strisce

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive in
.prove/rodeo-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo trasparente
per ogni fotogramma e meta.json con le ancore e i punti in pixel del render.
Poi atlante.py li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: quello di scena.png, ma ortografico. La camera guarda in avanti (+Y, la
direzione della discesa) e in basso di 55°: sullo schermo +Y va verso l'alto (ridotto a
sin 55° = 0,819) e l'altezza z va verso l'alto (ridotta a cos 55° = 0,574).
Luce di mattina tersa: il sole alto da sinistra di scena.png (ombre corte e nette verso
destra) più il cielo azzurro. Gli oggetti che stanno a terra hanno sotto un piano
«shadow catcher»: la loro ombra resta nello sprite (pixel scuri semitrasparenti).

Le strisce della via sono i blocchi di costruisci.py (16 m di via) visti dalla stessa
camera, larghe 20 m (la carreggiata al centro, i marciapiedi, una fila di case in più per
il canvas orizzontale) e con una finta prospettiva: le case pendono un po' verso l'esterno,
come in scena.png, così le facciate colorate si vedono anche con la camera ortografica.
Festoni, striscione e gong non sono dipinti nella striscia: sono sprite a parte (si
disegnano sopra il carrello), ma la loro ombra sulla via sì.

Scala: la via è a PPU_VIA = 36,01 px del canvas per metro (9 m = 324 px, quasi tutto il
canvas verticale largo 360), scelto perché un blocco di 16 m sia lungo 472 px esatti.
Tutto si renderizza al doppio (RENDER = 2): 2 px dell'immagine per 1 px del canvas.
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
from costruisci import Costruttore, T, Sc, Rx, Ry, Rz, scatola  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "rodeo-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
CAMPIONI_VIA = int(os.environ.get("CAMPIONI_VIA", "32"))
ELEV = 55.0
SE, CE = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
RENDER = 2
PPU_VIA = 944.0 / (32.0 * SE)          # 36,01: 16 m di via = 472 px del canvas
BLOCCO = 16.0
LARGO = 11.2                           # mezza larghezza delle strisce (m): 22,4 m = 645 px a scala 0,8
BORDO = 16                             # px di servizio attorno alle strisce (atlante.py li toglie)
PENDENZA = 0.22                        # finta prospettiva delle case (m di spostamento per m d'altezza)
SCHIACCIA = 0.72                       # le case nelle strisce sono più basse (tetti meno invadenti)
SOLE = Vector((0.3, 0.1, -0.95)).normalized()   # verso cui va la luce (come in scena.png)
META = {}

# scala degli sprite rispetto alla via (1 = la stessa misura della via)
K_CARRELLO = 1.25
K_PRODOTTI = 1.5
K_VIGILE = 1.15
K_PICCIONE = 2.2       # il modello è piccolo (30 cm): ingrandito come in scena.png
K_OSTACOLI = 1.0
K_BANCARELLE = 1.0


# ---------------------------------------------------------------------------
# scena, luce, camera
# ---------------------------------------------------------------------------
def nuova_scena(campioni=CAMPIONI):
    sc = C.nuova_scena()
    sc.cycles.samples = campioni
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.resolution_percentage = 100
    C.mondo(sc, "#CFE3F2", 0.5)
    C.luce("sole", 3.6, "#FFF3E0", direzione=tuple(SOLE), ang=1.5)
    cielo = C.luce("cielo", 0.5, "#DDEBFF", direzione=(-0.4, 0.5, -0.75), ang=30)
    cielo.data.use_shadow = False
    return sc


def pavimento_ombra(z=0.0):
    """Piano a terra che raccoglie soltanto l'ombra (shadow catcher)."""
    c = Costruttore()
    c.aggiungi(*scatola(80, 80, 0.01), C.materiale("catcher", "crema"), contorno=False)
    ob = C.oggetto(c.mesh("catcher"), T((0, 0, z - 0.005)))
    ob.is_shadow_catcher = True
    return ob


def assi():
    avanti = Vector((0, CE, -SE))
    destra = Vector((1, 0, 0))
    alto = Vector((0, SE, CE))
    return destra, alto, avanti


def metti(c, nome, M=Matrix.Identity(4), camera=True):
    ob = C.oggetto(c.mesh(nome), M, nome=nome)
    if not camera:
        ob.visible_camera = False
    return ob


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


def camera_orto(rx, ry, k, centro):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.clip_start, cd.clip_end = 0.01, 300
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = centro
    cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
    sc.camera = cam
    bpy.context.view_layer.update()
    return cam


def scatta(nome, oggetti, k, ancora, punti=None, ombra=True, margine=0.05, misura=None, extra=None):
    """Inquadra gli oggetti con la camera di gioco (k = scala rispetto alla via; si
    renderizza a PPU_VIA*k*RENDER px per metro) e salva il PNG. Con ombra=True c'è il
    piano shadow catcher a z=0 e l'inquadratura comprende l'ombra.
    Con misura=N la scala si sceglie perché il lato più lungo sia N px del canvas."""
    destra, alto, avanti = assi()
    pts = punti_mesh(oggetti)
    if ombra:
        pts = pts + [p + SOLE * (p.z / -SOLE.z) for p in pts if p.z > 0]
        pavimento_ombra()
    us = [p.dot(destra) for p in pts]
    vs = [p.dot(alto) for p in pts]
    ws = [p.dot(avanti) for p in pts]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    if misura:
        k = misura / max(u1 - u0, v1 - v0) / PPU_VIA
    kk = PPU_VIA * k * RENDER
    pad = 0.04 + (0.08 if ombra else 0.0)
    du, dv = (u1 - u0) * (1 + 2 * margine) + pad, (v1 - v0) * (1 + 2 * margine) + pad
    rx, ry = max(8, math.ceil(du * kk)), max(8, math.ceil(dv * kk))
    centro = destra * (u0 + u1) / 2 + alto * (v0 + v1) / 2 + avanti * (min(ws) - 20)
    cam = camera_orto(rx, ry, kk, centro)
    v = {"k": round(k, 4)}
    v.update(extra or {})
    salva(nome, cam, ancora, punti, v)


def salva(nome, cam, ancora, punti, extra=None):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    voce = {"ancora": proietta(cam, ancora)}
    if punti:
        voce["punti"] = {k: proietta(cam, p) for k, p in punti.items()}
    if extra:
        voce.update(extra)
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-30s %4dx%-4d" % (nome, sc.render.resolution_x, sc.render.resolution_y), flush=True)


def specchia(c):
    """Specchia un Costruttore da sinistra a destra (le facce si girano per restare dritte)."""
    c.trasforma(Sc(-1, 1, 1))
    c.f = [list(reversed(fa)) for fa in c.f]
    return c


# ---------------------------------------------------------------------------
# IL CARRELLO COL PILOTA
# ---------------------------------------------------------------------------
ONDA = [0.0]
_pilota = C.pilota


def _pilota_onda(*a, sciarpa_onda=0.0, **kw):
    """Il pilota di costruisci.py con la sciarpa spostata di ONDA (i fotogrammi che sventolano)."""
    return _pilota(*a, sciarpa_onda=sciarpa_onda + ONDA[0], **kw)


C.pilota = _pilota_onda
ONDE = (-1.8, 0.0, 1.8)


def telaio_carrello(posa):
    """La matrice del carrello nella posa (la stessa di protagonista() in costruisci.py)."""
    if posa.startswith("sinistra") or posa.startswith("destra"):
        lean = float(posa.split("_")[1]) * (-1 if posa.startswith("sinistra") else 1)
        perno = (0.38 if lean > 0 else -0.38, 0.15, 0)
        return Rz(-0.25 * lean) @ C.attorno(perno, Ry(0.12 * lean))
    if posa == "due_ruote":
        return Rz(-8) @ C.attorno((0.38 + C.R_RUOTA * 0.3, 0.15, 0), Ry(25))
    if posa == "salto":
        return T((0, 0, 0.4)) @ C.attorno((0, 0.15, 0), Rx(6))
    return Matrix.Identity(4)


def mano_libera():
    """La mano tesa della posa su due ruote (come in protagonista())."""
    Mc = telaio_carrello("due_ruote")
    extra = 38.0 - 25
    Mb = Mc @ T(C.PEDANA) @ Ry(extra * 0.9) @ T((0, 0.05, 0.82)) @ Rx(-10)
    spalla = Mb @ Vector((0.2, 0, 0.4))
    return spalla + Vector((0.5, 0.25, 0.12))


POSE_CARRELLO = [  # nome dello sprite, posa di costruisci.py, specchiata
    ("sx2", "sinistra_40", False), ("sx1", "sinistra_20", False), ("dritto", "dritto", False),
    ("dx1", "destra_20", False), ("dx2", "destra_40", False),
    ("dueruote-dx", "due_ruote", False), ("dueruote-sx", "due_ruote", True), ("salto", "salto", False),
]


def g_carrello():
    """Per ogni posa: il carrello col pilota senza la coda della sciarpa («carrello-<posa>», con
    l'ombra della sciarpa ferma) e la coda da sola in 3 fotogrammi che sventolano
    («sciarpa-<posa>-<n>»), renderizzata col resto in holdout: si disegna sopra con la stessa ancora."""
    k = K_CARRELLO

    def posa_c(posa, spec, o):
        ONDA[0] = o
        c = C.protagonista(posa)
        ONDA[0] = 0.0
        return specchia(c) if spec else c

    def rifletti(p, spec):
        return Vector((-p.x, p.y, p.z)) if spec else p

    for nome, posa, spec in POSE_CARRELLO:
        nuova_scena()
        a, b = posa_c(posa, spec, ONDE[0]), posa_c(posa, spec, ONDE[-1])
        muove = {j for j, (p, q) in enumerate(zip(a.v, b.v)) if (Vector(p) - Vector(q)).length > 1e-6}
        coda = lambda c: {i for i, fa in enumerate(c.f) if any(j in muove for j in fa)}
        Mc = telaio_carrello(posa)
        punti = {"cesto": rifletti(Mc @ Vector((0, 0.15, 1.22)), spec)}
        if posa == "due_ruote":
            punti["mano"] = rifletti(mano_libera(), spec)
        ombra = posa != "salto"
        c = posa_c(posa, spec, 0.0)
        cd = coda(c)
        ob = metti(filtra(c, lambda i, cen, m: i not in cd), "carrello")
        obc = metti(filtra(c, lambda i, cen, m: i in cd), "sciarpa", camera=False)
        scatta("carrello-" + nome, [ob, obc], k, (0, 0, 0), punti, ombra=ombra, margine=0.1)
        for n, o in enumerate(ONDE):
            nuova_scena()
            c = posa_c(posa, spec, o)
            obs = metti(filtra(c, lambda i, cen, m: i in cd), "sciarpa")
            resto = filtra(c, lambda i, cen, m: i not in cd)
            ho = holdout()
            resto.mats = [ho for _ in resto.mats]
            metti(resto, "resto")
            scatta("sciarpa-%s-%d" % (nome, n), [obs], k, (0, 0, 0), ombra=False, margine=0.15)
    # ribaltone: il carrello sul fianco e il pilota a stella
    nuova_scena()
    ob = metti(C.protagonista("ribaltone"), "ribaltone")
    scatta("carrello-ribaltone", [ob], k, (0, 0, 0))
    # l'ombra del carrello da sola (sotto il salto, più piccola quanto più è alto)
    nuova_scena()
    ob = metti(C.protagonista("dritto"), "ombra", camera=False)
    scatta("ombra-carrello", [ob], k, (0, 0, 0))


# ---------------------------------------------------------------------------
# PRODOTTI: in volo (8 fotogrammi di rotazione), a terra, icone per la lista
# ---------------------------------------------------------------------------
PRODOTTI = ("anguria", "baguette", "formaggio", "ananas", "uova")
GIRO = 8


def prodotto(nome):
    return {"anguria": C.anguria, "anguria-spaccata": C.anguria_spaccata, "baguette": C.baguette,
            "formaggio": C.formaggio, "ananas": C.ananas, "uova": lambda: C.uova(False),
            "uova-rotte": lambda: C.uova(True)}[nome]()


def centro_z(c):
    zs = [p[2] for p, fa in C._vertici_non_contorno(c)]
    return (min(zs) + max(zs)) / 2


def g_prodotti():
    k = K_PRODOTTI
    for n in PRODOTTI:
        for i in range(GIRO):
            nuova_scena()
            c = prodotto(n)
            hc = centro_z(c)
            a = 2 * math.pi * i / GIRO
            R = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(a, 4, "X")
            # il centro del prodotto in (0, 0, 1): è l'ancora, il gioco la mette all'altezza del volo
            ob = metti(c, "%s-%d" % (n, i), T((0, 0, 1.0)) @ R @ T((0, 0, -hc)))
            scatta("%s-volo-%d" % (n, i), [ob], k, (0, 0, 1.0), ombra=False)
    for n in PRODOTTI + ("anguria-spaccata", "uova-rotte"):
        nuova_scena()
        rz = {"baguette": 30, "anguria": 20, "anguria-spaccata": -10, "uova": -15, "uova-rotte": 15,
              "formaggio": -30}.get(n, 0)
        ob = metti(prodotto(n), n, Rz(rz))
        nome = n if n in ("anguria-spaccata", "uova-rotte") else n + "-terra"
        scatta(nome, [ob], k, (0, 0, 0))
    # icone per la lista e lo scontrino: 26 px del canvas sul lato lungo, senza ombra
    for n in PRODOTTI + ("uova-rotte",):
        nuova_scena()
        rz = {"baguette": 35, "anguria": 20, "uova": -10, "uova-rotte": -10, "formaggio": -30}.get(n, 0)
        ob = metti(prodotto(n), n, Rz(rz))
        scatta("icona-" + n, [ob], 1.0, (0, 0, 0), ombra=False, misura=26, margine=0.02)


# ---------------------------------------------------------------------------
# OSTACOLI, VIGILE, PICCIONI, BANCARELLE
# ---------------------------------------------------------------------------
def g_ostacoli():
    for n, fn in (("tombino", C.tombino), ("cassetta", C.cassetta), ("gradino", C.gradino)):
        nuova_scena()
        ob = metti(fn(), n, Rz(12) if n == "cassetta" else Matrix.Identity(4))
        scatta(n, [ob], K_OSTACOLI, (0, 0, 0))


def g_vigile():
    # guarda verso la camera (verso il carrello che arriva); ancora: i piedi (in «salta» il
    # vigile è già spostato a sinistra e in aria: l'ancora resta dov'era)
    for posa in C.POSE_VIGILE:
        nuova_scena()
        ob = metti(C.vigile(posa), "vigile-" + posa, Rz(180))
        scatta("vigile-" + posa, [ob], K_VIGILE, (0, 0, 0), {"testa": (0, 0, 1.5)} if posa != "salta" else None,
               margine=0.1)


def g_piccione():
    s = K_PICCIONE / K_OSTACOLI
    for i, rz in enumerate((160, 250)):
        nuova_scena()
        ob = metti(C.piccione("a_terra"), "piccione", Rz(rz) @ Sc(s, s, s))
        scatta("piccione-terra-%d" % i, [ob], K_OSTACOLI, (0, 0, 0))
    # in volo, di schiena (si allontana verso l'alto dello schermo, un po' a destra);
    # ancora: il centro del corpo, che il gioco mette all'altezza del volo
    for i, posa in enumerate(("ali_su", "ali_giu")):
        nuova_scena()
        ob = metti(C.piccione(posa), "piccione", T((0, 0, 1.0)) @ Rz(-25) @ Sc(s, s, s) @ T((0, 0, -0.25)))
        scatta("piccione-volo-%d" % i, [ob], K_OSTACOLI, (0, 0, 1.0), ombra=False)


def mano_venditore(posa):
    """Dove sta la mano che lancia (come in bancarella() di costruisci.py, coordinate del modello)."""
    Mv = T((0.0, 0.62, 0.0))
    sp = Mv @ Vector((0.27, 0, 1.18))
    bers = {"riposo": Vector((0.4, -0.35, 0.98)), "carica": Vector((0.45, 0.4, 1.7)),
            "lancio": Vector((0.32, -0.6, 1.55))}[posa]
    _, mn = C.ik(sp, Mv @ bers, 0.3, 0.3, Vector((1, 0.3, -0.6)))
    return mn


def holdout():
    m = bpy.data.materials.get("holdout") or bpy.data.materials.new("holdout")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    ho = nt.nodes.new("ShaderNodeHoldout")
    nt.links.new(ho.outputs[0], out.inputs["Surface"])
    return m


def g_bancarelle():
    """Il banco col venditore senza il braccio che lancia («bancarella-<colore>-<lato>»), e il
    braccio da solo nelle 3 pose («braccio-<colore>-<lato>-<n>»), renderizzato col resto del banco
    in holdout: ha solo i pixel che si vedono davvero, e si disegna sopra il banco con la stessa
    ancora. A sinistra della via il banco guarda a destra (Rz 90), a destra guarda a sinistra
    (Rz -90). Ancora: il centro del banco a terra; «mano» è la mano che lancia."""
    for colore, tenda in (("corallo", ("corallo", "crema")), ("turchese", ("turchese", "crema"))):
        for lato, rz in (("sx", 90), ("dx", -90)):
            # il banco di sinistra è specchiato: così il braccio che lancia sta dal lato della
            # camera (altrimenti lo nasconderebbero il venditore e il tendone)
            M = Rz(rz) @ (Sc(-1, 1, 1) if lato == "sx" else Matrix.Identity(4))
            banco = (lambda p: specchia(C.bancarella(p, tenda))) if lato == "sx" else (lambda p: C.bancarella(p, tenda))
            Mo = Rz(rz)
            nuova_scena()
            pose = {p: banco(p) for p in C.POSE_VENDITORE}
            base = pose["riposo"]
            muove = {j for p in pose.values() for j, (a, b) in enumerate(zip(base.v, p.v))
                     if (Vector(a) - Vector(b)).length > 1e-6}
            braccio = lambda c: {i for i, fa in enumerate(c.f) if any(j in muove for j in fa)}
            br = braccio(base)
            ob = metti(filtra(base, lambda i, cen, m: i not in br), "banco", Mo)
            scatta("bancarella-%s-%s" % (colore, lato), [ob], K_BANCARELLE, (0, 0, 0))
            for n, posa in enumerate(C.POSE_VENDITORE):
                nuova_scena()
                c = banco(posa)
                br = braccio(c)
                obb = metti(filtra(c, lambda i, cen, m: i in br), "braccio", Mo)
                resto = filtra(c, lambda i, cen, m: i not in br)
                ho = holdout()
                resto.mats = [ho for _ in resto.mats]
                metti(resto, "resto", Mo)
                scatta("braccio-%s-%s-%d" % (colore, lato, n), [obb], K_BANCARELLE, (0, 0, 0),
                       {"mano": M @ mano_venditore(posa)}, ombra=False, margine=0.15)


# ---------------------------------------------------------------------------
# STRISCE DELLA VIA
# ---------------------------------------------------------------------------
GOMITO_D = 6.0          # di quanto si sposta la via nel gomito (m)
GOMITO_R = 5.0          # raggio delle due curve del gomito (m)
GOMITO_ANG = 50.0       # di quanto girano (gradi)


def _ricampiona(fine):
    lung = [0.0]
    for a, b in zip(fine[:-1], fine[1:]):
        lung.append(lung[-1] + (b - a).length)
    L = lung[-1]
    n = max(2, round(L / 0.5))
    pts, j = [], 0
    for k in range(n + 1):
        s = L * k / n
        while j < len(lung) - 2 and lung[j + 1] < s:
            j += 1
        t = (s - lung[j]) / max(lung[j + 1] - lung[j], 1e-9)
        pts.append(fine[j].lerp(fine[j + 1], t))
    return pts


_linea = C.linea_media


def _linea_media(tipo):
    """Il gomito di costruisci.py gira di 90° (non si può scendere verso l'alto dello schermo):
    qui è una «chicane» stretta che sposta la via di GOMITO_D metri: due curve di raggio
    GOMITO_R (il minimo perché il marciapiede interno non si ripieghi) che girano di
    GOMITO_ANG gradi, con un tratto dritto in diagonale fra le due. Si prende col freno a mano."""
    if tipo != "gomito":
        return _linea(tipo)
    R, th = GOMITO_R, math.radians(GOMITO_ANG)
    arco = R * th
    dx_archi = 2 * R * (1 - math.cos(th))
    diag = (GOMITO_D - dx_archi) / math.sin(th)
    y_mezzo = 2 * R * math.sin(th) + diag * math.cos(th)
    dritto = (BLOCCO - y_mezzo) / 2
    tratti = [(dritto, 0.0), (arco, 1 / R), (diag, 0.0), (arco, -1 / R), (dritto, 0.0)]
    p, phi, ds = Vector((0.0, 0.0)), 0.0, 0.005
    fine = [p.copy()]
    for lung, kappa in tratti:
        n = max(1, round(lung / ds))
        for _ in range(n):
            phi += kappa * lung / n / 2
            p = p + Vector((math.sin(phi), math.cos(phi))) * (lung / n)
            phi += kappa * lung / n / 2
            fine.append(p.copy())
    fine[-1] = Vector((GOMITO_D, BLOCCO))
    return _ricampiona(fine)


C.linea_media = _linea_media

STRISCE = {  # nome: (tipo in costruisci.py, specchiata)
    "rettilineo": ("rettilineo", False), "curva-dx": ("curva-s", False), "curva-sx": ("curva-s", True),
    "gomito-dx": ("gomito", False), "gomito-sx": ("gomito", True),
    "scalinata": ("scalinata", False), "molo": ("molo", False), "arrivo": ("arrivo", False),
}


def quota(tipo, s):
    """Altezza del piano stradale (come quota() dentro via(): solo la scalinata scende)."""
    if tipo != "scalinata":
        return 0.0
    k = max(0, min(8, math.floor((s - 2.0) / 1.5) + 1))
    return 2.0 - 0.25 * k


def nome_mat(c, i):
    return c.mats[c.m[i]].name


def filtra(c, tieni):
    """Nuovo Costruttore con le sole facce per cui tieni(i_faccia, centro, materiale) è vero."""
    out = Costruttore()
    mappa = {}
    for i, fa in enumerate(c.f):
        ps = [Vector(c.v[j]) for j in fa]
        cen = sum(ps, Vector()) / len(ps)
        if not tieni(i, cen, nome_mat(c, i)):
            continue
        nf = []
        for j in fa:
            if j not in mappa:
                mappa[j] = len(out.v)
                out.v.append(c.v[j])
            nf.append(mappa[j])
        mat = c.mats[c.m[i]]
        if mat not in out.mats:
            out.mats.append(mat)
        out.f.append(nf)
        out.m.append(out.mats.index(mat))
        out.bordo.append(c.bordo[i])
    return out


def pezzo_alto(tipo, cen, mat):
    """Le facce che diventano sprite a parte: festoni, e nell'arrivo striscione e gong."""
    if mat.startswith("panno_") or (mat.startswith("filo") and cen.z > 2.5):
        return "festoni" if tipo != "arrivo" or cen.y < 10.8 else "gong"
    if tipo == "arrivo":
        if mat.startswith(("palo", "ottone", "mazzuolo")) or mat == "legno" or mat.startswith("filo"):
            return "gong" if cen.y > 10.8 else "striscione"
        if mat.startswith("scacchi") and cen.z > 1.0:
            return "striscione"
    return None


def fila_dietro(c, tipo, pts, fr, rnd):
    """Una seconda fila di case dietro la prima (per il canvas orizzontale, più largo)."""
    n = len(fr) - 1
    L = n * 0.5
    off = C.MEZZA + C.MARC + 3.12
    for sx in (-1, 1):
        s, k = 0.0, 0
        while s < L - 0.5:
            w = rnd.uniform(2.4, 3.6)
            if L - (s + w) < 2.0:
                w = L - s
            sc_ = s + w / 2
            p, t, nn = fr[min(n, max(0, round(sc_ / 0.5)))]
            prof = 3.4
            centro = p + nn * sx * off
            xl = Vector((t.x, t.y, 0))
            yl = Vector((nn.x * sx, nn.y * sx, 0))
            M = Matrix(((xl.x, yl.x, 0, centro.x), (xl.y, yl.y, 0, centro.y), (0, 0, 1, 0), (0, 0, 0, 1)))
            spec = M.to_3x3().determinant() < 0
            if spec:
                M = M @ Sc(-1, 1, 1)
            ok = all(C.dist_linea((M @ Vector((xx, yy, 0))).xy, pts) > off - 0.15
                     for xx in (-w / 2, 0, w / 2) for yy in (0.0, prof))
            if ok:
                zb = quota(tipo, sc_)
                cc = Costruttore()
                colore = C.FACCIATE[(k * 3 + (1 if sx < 0 else 4) + rnd.randrange(2)) % 5]
                C.casa(cc, w - 0.08, prof, rnd.choice((2, 3, 3)), colore, Matrix.Identity(4), rnd.randrange(1000), piede=zb)
                if spec:
                    cc.f = [list(reversed(fa)) for fa in cc.f]
                c.unisci(cc, M=T((0, 0, zb)) @ M)
            s += w
            k += 1


def centro_via(pts, y):
    """x della linea mediana all'ordinata y (le linee qui salgono sempre in +Y)."""
    if y <= pts[0].y:
        return pts[0].x
    for a, b in zip(pts[:-1], pts[1:]):
        if a.y <= y <= b.y:
            t = (y - a.y) / max(b.y - a.y, 1e-9)
            return a.x + (b.x - a.x) * t
    return pts[-1].x


def pendi(c, tipo, pts):
    """Finta prospettiva: quello che sta fuori dalla carreggiata pende verso l'esterno
    di PENDENZA metri per metro d'altezza sul piano stradale; e si abbassa (SCHIACCIA)."""
    out = []
    for x, y, z in c.v:
        d = x - centro_via(pts, y)
        f = max(0.0, min(1.0, (abs(d) - 3.4) / 0.8)) * (1 if d > 0 else -1)
        zg = quota(tipo, y)
        zr = max(0.0, z - zg)
        z2 = zg + zr * (1 - (1 - SCHIACCIA) * abs(f)) if z > zg else z
        out.append((x + PENDENZA * zr * f, y, z2))
    c.v = out
    return c


def costruisci_striscia(nome):
    """La striscia e i suoi pezzi alti (festoni, striscione, gong), già contornati, specchiati
    e con la finta prospettiva; più la linea mediana."""
    tipo, spec = STRISCE[nome]
    salta = Costruttore.contorna
    Costruttore.contorna = lambda self, s: self       # il contorno lo faccio dopo, separato
    try:
        c = C.via(tipo)
    finally:
        Costruttore.contorna = salta
    pts = C.linea_media(tipo)
    fr = C.telai(pts)
    alti = {}
    for parte in ("festoni", "striscione", "gong"):
        p = filtra(c, lambda i, cen, m: pezzo_alto(tipo, cen, m) == parte)
        if p.f:
            alti[parte] = p
    # via anche il fondo grigio (o l'acqua del molo), largo solo 15 m: lo rifaccio largo come la striscia
    def resta(i, cen, m):
        if pezzo_alto(tipo, cen, m):
            return False
        if m == "fuga" and abs(cen.z + 0.02) < 1e-3:
            return False
        if m == "acqua":
            return False
        return True
    c = filtra(c, resta)
    if tipo != "molo":
        fila_dietro(c, tipo, pts, fr, random.Random(len(nome) * 7 + 1))
    xs = [p.x for p in pts]
    x0, x1 = min(xs) - LARGO - 2, max(xs) + LARGO + 2
    if tipo == "molo":
        c.aggiungi(*C.quad((x0, 0, 0), (x1, 0, 0), (x1, BLOCCO, 0), (x0, BLOCCO, 0)),
                   C.materiale("acqua", "turchese", rough=0.15), contorno=False)
    else:
        c.aggiungi(*C.quad((x0, 0, -0.02), (x1, 0, -0.02), (x1, BLOCCO, -0.02), (x0, BLOCCO, -0.02)),
                   C.materiale("cortile", "#BFAE96", rough=0.95), contorno=False)
    c.contorna(0.035)
    for p in alti.values():
        p.contorna(0.035)
    if spec:
        specchia(c)
        for p in alti.values():
            specchia(p)
        pts = [Vector((-p.x, p.y)) for p in pts]
    pendi(c, tipo, pts)
    if "festoni" in alti:      # i festoni pendono come le facciate a cui sono legati; striscione e gong no
        pendi(alti["festoni"], tipo, pts)
    return c, alti, pts, tipo


def g_via(nomi=None):
    for nome in nomi or STRISCE:
        print("== striscia", nome, flush=True)
        nuova_scena(CAMPIONI_VIA)
        sc = bpy.context.scene
        c, alti, pts, tipo = costruisci_striscia(nome)
        ob = metti(c, "via")
        # copie che fanno solo ombra e luce: il blocco prima e quello dopo (stessa striscia),
        # e i pezzi alti, che la striscia non mostra ma di cui porta l'ombra
        fine = pts[-1]
        for dx, dy in ((-fine.x, -BLOCCO), (fine.x, BLOCCO)):
            metti(c, "copia", T((dx, dy, 0)), camera=False)
        for p in alti.values():
            metti(p, "alto", camera=False)
        # inquadratura: x da LARGO m a sinistra del punto più a sinistra della linea a LARGO m a
        # destra di quello più a destra; in basso il bordo del blocco (y = 0 sul piano stradale),
        # in alto le case che sporgono oltre la fine del blocco
        xs = [p.x for p in pts]
        xa, xb = min(xs) - LARGO, max(xs) + LARGO
        kk = PPU_VIA * RENDER
        v_cima = BLOCCO * SE + quota(tipo, BLOCCO) * CE
        passo = 2 * round((v_cima - quota(tipo, 0.0) * CE) * kk / 2)      # pari: intero anche a densità 1
        v_fondo = v_cima - passo / kk
        destra, alto, avanti = assi()
        vv = [p.dot(alto) for p in punti_mesh([ob])]
        h = 2 * math.ceil((max(vv) - v_fondo) * kk / 2 + 2)
        w = 2 * round((xb - xa) * kk / 2)
        rx, ry = w + 2 * BORDO, h + 2 * BORDO
        uc, vc = (xa + xb) / 2, v_fondo + h / kk / 2
        ws = [p.dot(avanti) for p in punti_mesh([ob])]
        cam = camera_orto(rx, ry, kk, destra * uc + alto * vc + avanti * (min(ws) - 30))
        # dove sta tutto sulla striscia: px del canvas dal bordo sinistro (x) e dal bordo basso (su)
        def su(y, z):
            return round(((y * SE + z * CE) - v_fondo) * PPU_VIA, 2)

        def xp(x):
            return round((x - xa) * PPU_VIA, 2)

        centro = [[su(p.y, quota(tipo, p.y)), xp(p.x)] for p in pts]
        info = {"striscia": True, "bordo": BORDO, "w": w, "h": h, "passo": passo,
                "x0": xp(0.0), "dx": round(fine.x * PPU_VIA, 2), "centro": centro, "tipo": tipo}
        if tipo == "scalinata":
            gr = []
            for i in range(31):
                y = (i + 1) * 0.5
                za, zb = quota(tipo, y - 0.25), quota(tipo, y + 0.25)
                if za > zb + 1e-6:
                    gr.append(su(y, za))
            info["gradoni"] = gr
        # gli sprite dei pezzi alti, con la stessa scala della via
        punti = {}
        for parte, p in alti.items():
            if parte == "festoni":
                i_c = round((len(pts) - 1) * 0.62)
                q = pts[i_c]
                anc = (q.x, q.y, 0.0)
            elif parte == "striscione":
                anc = (0.0, 10.27, 0.0)
            else:
                anc = (C.MEZZA + C.MARC - 0.6, 11.6, 0.14)
            punti[parte] = [xp(anc[0]), su(anc[1], anc[2])]
            info.setdefault("sprite", {})[parte] = "%s-%s" % (parte, nome) if parte == "festoni" else parte
        info["punti"] = punti
        sc.render.filepath = os.path.join(USCITA, "via-%s.png" % nome)
        bpy.ops.render.render(write_still=True)
        META["via-" + nome] = info
        print("  via-%-26s %4dx%-4d passo %d" % (nome, rx, ry, passo), flush=True)
        for parte, p in alti.items():
            if parte != "festoni" and nome != "arrivo":
                continue
            nuova_scena()
            c2, alti2, pts, tipo = costruisci_striscia(nome)
            obp = metti(alti2[parte], parte)
            if parte == "festoni":
                i_c = round((len(pts) - 1) * 0.62)
                anc = (pts[i_c].x, pts[i_c].y, 0.0)
                scatta("festoni-%s" % nome, [obp], 1.0, anc, ombra=False)
            elif parte == "striscione":
                scatta("striscione", [obp], 1.0, (0.0, 10.27, 0.0), ombra=False)
            else:
                scatta("gong", [obp], 1.0, (C.MEZZA + C.MARC - 0.6, 11.6, 0.14),
                       {"disco": (C.MEZZA + C.MARC - 0.6, 11.6, 1.54)}, ombra=True)


GRUPPI = {
    "carrello": g_carrello, "prodotti": g_prodotti, "ostacoli": g_ostacoli, "vigile": g_vigile,
    "piccione": g_piccione, "bancarelle": g_bancarelle,
}


def principale():
    os.makedirs(USCITA, exist_ok=True)
    mp = os.path.join(USCITA, "meta.json")
    if os.path.exists(mp):
        META.update(json.load(open(mp)))
    scelta = sys.argv[1:] or ["sprite", "via"]
    lavori = []
    for a in scelta:
        if a == "sprite":
            lavori += [(g, None) for g in GRUPPI]
        elif a == "via":
            lavori.append(("via", None))
        elif a.startswith("via:"):
            lavori.append(("via", a[4:].split(",")))
        elif a in GRUPPI:
            lavori.append((a, None))
        else:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s, via, via:<strisce>)" % (a, ", ".join(GRUPPI)))
    for g, arg in lavori:
        print("==", g, flush=True)
        if g == "via":
            for n in arg or []:
                if n not in STRISCE:
                    sys.exit("striscia sconosciuta: %s (%s)" % (n, ", ".join(STRISCE)))
            g_via(arg)
        else:
            GRUPPI[g]()
        json.dump(META, open(mp, "w"), indent=1, sort_keys=True)
    print("fatto: %d immagini in %s" % (len(META), USCITA))


if __name__ == "__main__":
    principale()
