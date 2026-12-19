# -*- coding: utf-8 -*-
"""
Rimbalzello sul Lago - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                 # tutto: sprite e sfondi
    python sprite.py sprite          # solo gli sprite
    python sprite.py sfondi          # solo gli sfondi dei cinque laghi
    python sprite.py sasso anatra    # solo i gruppi nominati (vedi GRUPPI)

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori) e scrive
in .prove/rimbalzello-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo
sfondo trasparente per ogni fotogramma e meta.json con le ancore in pixel.
Poi atlante.py li impacchetta e inserisci.py li mette nella pagina del gioco.

Punto di vista: quello della partita. Gli oggetti piccoli sono ripresi con una
camera ortografica inclinata di 35° dall'alto (dietro il pontile, guardando il
lago); il pontile e gli sfondi con la stessa camera prospettica di scena.png.
Luce: lo stesso sole basso, caldo e radente da sinistra, e il cielo viola come
riempimento. Le parti sott'acqua sono tagliate da un piano «holdout» a z=0.
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import costruisci as C  # noqa: E402
from costruisci import Pezzi, mat, mescola, rad, T, R, cono, scatola, sfera  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "rimbalzello-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "64"))
ELEVAZIONE = 35.0      # gradi: la camera di gioco guarda il lago da dietro il pontile
RENDER = 2             # gli sprite si renderizzano al doppio e atlante.py li dimezza
META = {}


# ---------------------------------------------------------------------------
# scena, luce, camere
# ---------------------------------------------------------------------------
def nuova_scena(rx, ry, campioni=CAMPIONI):
    C.svuota_scena()
    for c in list(bpy.data.cameras):
        bpy.data.cameras.remove(c)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    C.impostazioni_render(rx, ry)
    sc = bpy.context.scene
    sc.cycles.samples = campioni
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    C.mondo("viola", 0.6)


def sole(colore="#FFD27A", forza=3.0, riempimento=0.0):
    """Il sole di scena.png: basso, caldo, da sinistra (e un po' da dietro)."""
    s = C.luce("Sole", "SUN", forza, colore, angolo=3)
    s.rotation_euler = Vector((1.0, -0.5, -0.32)).to_track_quat("-Z", "Y").to_euler()
    if riempimento > 0:
        # un filo di luce dal lato della camera, perché uno sprite di 20 px non resti
        # tutto in ombra (il sole viene da dietro a sinistra)
        f = C.luce("Riempimento", "SUN", riempimento, "#FFE7C4", angolo=20)
        f.rotation_euler = Vector((0.55, 0.75, -0.55)).to_track_quat("-Z", "Y").to_euler()
        f.data.use_shadow = False
    return s


def holdout(z=0.0):
    """Piano invisibile al pelo dell'acqua: quello che sta sotto non compare."""
    m = bpy.data.materials.get("Holdout") or bpy.data.materials.new("Holdout")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    ho = nt.nodes.new("ShaderNodeHoldout")
    nt.links.new(ho.outputs[0], out.inputs["Surface"])
    ob = Pezzi().add(scatola(60, 60, 0.0001), m).oggetto("holdout", ricalcola=False)
    ob.location = (0, 0, z - 0.00005)
    ob.visible_shadow = False
    return ob


def assi_camera(elev):
    """Destra, alto e avanti della camera ortografica inclinata di 'elev' gradi."""
    e = math.radians(elev)
    avanti = Vector((0, math.cos(e), -math.sin(e)))
    destra = Vector((1, 0, 0))
    alto = destra.cross(avanti) * -1
    return destra, alto, avanti


def punti_mesh(oggetti):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in oggetti:
        for o in [ob] + list(ob.children_recursive):
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            M = o.matrix_world
            pts += [M @ v.co for v in me.vertices]
            ev.to_mesh_clear()
    return pts


def proietta(cam, p):
    sc = bpy.context.scene
    q = world_to_camera_view(sc, cam, Vector(p))
    return [q.x * sc.render.resolution_x, (1 - q.y) * sc.render.resolution_y]


def scatta(nome, oggetti, ppu, ancora, punti=None, acqua=None, margine=0.06,
           elev=ELEVAZIONE, riduci=RENDER):
    """Inquadra gli oggetti con la camera ortografica (ppu = pixel dello sprite
    finale per unità di gioco; si renderizza a ppu*riduci) e salva il PNG."""
    destra, alto, avanti = assi_camera(elev)
    pts = punti_mesh(oggetti)
    if acqua is not None:       # quello che sta sotto il pelo dell'acqua non si vede:
        # schiaccio i vertici sommersi sul pelo (l'ingombro resta giusto per le facce a cavallo)
        pts = [Vector((p.x, p.y, max(p.z, acqua))) for p in pts]
    us = [p.dot(destra) for p in pts]
    vs = [p.dot(alto) for p in pts]
    ws = [p.dot(avanti) for p in pts]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    du, dv = (u1 - u0) * (1 + 2 * margine) + 0.04, (v1 - v0) * (1 + 2 * margine) + 0.04
    k = ppu * riduci
    rx, ry = max(8, math.ceil(du * k)), max(8, math.ceil(dv * k))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    centro = destra * (u0 + u1) / 2 + alto * (v0 + v1) / 2 + avanti * (min(ws) - 10)
    cd = bpy.data.cameras.new("CamSprite")
    cd.type = "ORTHO"
    cd.ortho_scale = max(rx, ry) / k
    cd.sensor_fit = "AUTO"
    cd.clip_start, cd.clip_end = 0.01, 200
    cam = bpy.data.objects.new("CamSprite", cd)
    sc.collection.objects.link(cam)
    cam.location = centro
    cam.rotation_euler = (math.radians(90 - elev), 0, 0)
    sc.camera = cam
    if acqua is not None:
        holdout(acqua)
    bpy.context.view_layer.update()
    salva(nome, cam, ancora, punti, riduci)


def salva(nome, cam, ancora, punti, riduci):
    sc = bpy.context.scene
    bpy.context.view_layer.update()      # matrix_world della camera aggiornata
    voce = {"ancora": proietta(cam, ancora), "riduci": riduci}
    if punti:
        voce["punti"] = {k: proietta(cam, p) for k, p in punti.items()}
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-22s %4dx%-4d" % (nome, sc.render.resolution_x, sc.render.resolution_y), flush=True)


# ---------------------------------------------------------------------------
# gli sprite
# ---------------------------------------------------------------------------
LUCE = dict(colore="#FFD27A", forza=3.0, riempimento=1.1)


def g_sasso():
    # 8 fotogrammi: un giro sul proprio asse (45° l'uno), leggermente inclinato
    # in avanti perché la faccia di sopra si legga anche da 20 px
    for var in ("liscio", "cuore", "stella", "dorato"):
        for i in range(8):
            nuova_scena(64, 64)
            sole(**LUCE)
            s = C.sasso(var)
            # origine alla base: la sposto al centro del sasso (z = 0,09)
            s.data.transform(T(0, 0, -0.09))
            s.rotation_mode = "ZXY"
            s.rotation_euler = (math.radians(12), 0, math.radians(45 * i + (90 if var == "cuore" else 0)))
            scatta("sasso-%s-%d" % (var, i), [s], 64, (0, 0, 0))


def anatra_in_posa(posa, roll=0.0, alza=0.0, ala=None, pitch=0.0, giu=0.0):
    d = C.anatra()
    yaw = -35.0
    d.rotation_euler = rad(roll, pitch, yaw)
    d.location = (0, 0, alza - 0.10 - giu)   # galleggia: 0,1 sotto il pelo
    if ala is not None:
        for a in d.children:
            s = 1 if "sinistra" in a.name else -1
            a.rotation_euler = (math.radians(ala * s), 0, 0)
    return d


def g_anatra():
    ppu = 96
    # galleggia: oscillazione di ±5° in 4 fotogrammi, con un po' di beccheggio
    for i in range(4):
        nuova_scena(64, 64)
        sole(**LUCE)
        a = math.tau
        r = 5 * math.sin(a * i / 4)
        p = 3 * math.cos(a * i / 4)
        d = anatra_in_posa("galleggia", roll=r, pitch=p, alza=0.015 * math.sin(a * i / 4))
        scatta("anatra-galleggia-%d" % i, [d], ppu, (0, 0, 0), acqua=0.0)
    # starnazza: ali aperte a 60° sopra l'orizzontale, poi un battito
    for i, (ala, alza) in enumerate(((C.ALA_APERTA, 0.12), (C.ALA_APERTA - 40, 0.06))):
        nuova_scena(64, 64)
        sole(**LUCE)
        d = anatra_in_posa("starnazza", ala=ala, alza=alza)
        scatta("anatra-starnazza-%d" % i, [d], ppu, (0, 0, 0), acqua=0.0)
    # tuffo: si china in avanti, poi testa sott'acqua, coda e zampe in su
    for i, (pitch, giu) in enumerate(((35, 0.0), (70, 0.08))):
        nuova_scena(64, 64)
        sole(**LUCE)
        d = anatra_in_posa("tuffo", pitch=pitch, giu=giu)
        zampe(d)
        scatta("anatra-tuffo-%d" % i, [d], ppu, (0, 0, 0), acqua=0.0)


def zampe(d):
    """Zampe palmate arancio (il modello non le ha: servono solo nel tuffo)."""
    p = Pezzi()
    for s in (1, -1):
        p.add(([(-0.05, 0.12 * s, 0.08), (-0.30, 0.20 * s, -0.12), (-0.32, 0.04 * s, -0.10)], [(0, 1, 2)]),
              mat("becco"))
        p.add(([(-0.02, 0.12 * s, 0.12), (-0.08, 0.12 * s, 0.12), (-0.2, 0.12 * s, -0.05)], [(0, 1, 2)]),
              mat("becco"))
    z = p.oggetto("zampe", ricalcola=False)
    z.parent = d
    return z


def g_barchetta():
    for nome, roll in (("barchetta-dritta", 0), ("barchetta-inclinata", 15)):
        nuova_scena(64, 64)
        sole(**LUCE)
        b = C.barchetta()
        b.rotation_euler = rad(roll, 0, -30)
        b.location = (0, 0, -0.05)
        scatta(nome, [b], 96, (0, 0, 0), acqua=0.0)


def g_ninfea():
    nuova_scena(64, 64)
    sole(**LUCE)
    n = C.ninfea()
    n.rotation_euler = rad(0, 0, 70)
    n.location = (0, 0, -0.02)
    scatta("ninfea", [n], 80, (0, 0, 0), acqua=0.0)


def g_anello():
    nuova_scena(64, 64)
    sole(**LUCE)
    a = C.anello(alfa=0.85)
    a.location = (0, 0, -0.02)
    scatta("anello", [a], 100, (0, 0, 0), acqua=0.0)


def g_pesce():
    # 6 fotogrammi dell'arco di salto; l'ancora di ogni fotogramma è il centro
    # dell'arco sul pelo dell'acqua, così il gioco li disegna tutti nello stesso
    # punto e il pesce si muove da solo lungo l'arco
    yaw = math.radians(-25)
    for i in range(6):
        nuova_scena(64, 64)
        sole(**LUCE)
        t = i / 5
        x, z = -0.8 + 1.6 * t, 4 * t * (1 - t) * 1.0 - 0.15
        p = C.pesce()
        p.location = (x * math.cos(yaw), x * math.sin(yaw), z)
        p.rotation_euler = (0, math.radians(-55 + 110 * t), yaw)
        scatta("pesce-%d" % i, [p], 80, (0, 0, 0), acqua=0.0)


def g_schizzo():
    # tre altezze: il gioco usa la più alta per i «Perfetto!» in serie
    for i, alto in enumerate((0.6, 1.0, 1.5)):
        nuova_scena(64, 64)
        sole(**LUCE)
        s = C.schizzo(alto=alto)
        s.location = (0, 0, -0.04)
        scatta("schizzo-%d" % i, [s], 90, (0, 0, 0), acqua=0.0)


def pontile_senza_bandiera():
    """Il pontile di costruisci.py senza l'asta e la bandierina (sono uno sprite
    a parte, così il gioco la gira secondo il vento)."""
    ob = C.pontile()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    via = [v for v in bm.verts if v.co.z > 1.27]
    bmesh.ops.delete(bm, geom=via, context="VERTS")
    sciolti = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=sciolti, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def camera_gioco(rx, ry, lente=20.0, inclinazione=25.0, orizzonte=0.30, sotto=0):
    """La camera di scena.png: dietro il pontile, orizzonte al 30% dall'alto.
    Con 'sotto' l'immagine si allunga verso il basso di altrettanti pixel senza
    cambiare né la scala né il resto dell'inquadratura (serve al pontile intero)."""
    sc = bpy.context.scene
    cam = C.camera("CameraGioco", (0, -7.2, 4.6), (0, 0, 0), lente=lente)
    cam.rotation_euler = rad(90 - inclinazione, 0, 0)
    cam.data.sensor_fit = "VERTICAL"
    th = (cam.data.sensor_height / 2) / lente
    alto = math.tan(math.radians(inclinazione)) + orizzonte * 2 * th
    shift = (alto - th) / (2 * th)
    ry2 = ry + sotto
    th2 = th * ry2 / ry
    cam.data.lens = (cam.data.sensor_height / 2) / th2
    cam.data.shift_y = (shift * 2 * th + th - th2) / (2 * th2)
    cam.data.clip_end = 600
    sc.render.resolution_x, sc.render.resolution_y = rx, ry2
    return cam


def g_pontile():
    # come in scena.png (canvas verticale, al doppio): 720 x 1280
    nuova_scena(720, 1280)
    sole(colore="#FFD27A", forza=3.0, riempimento=0.5)
    pt = pontile_senza_bandiera()
    pt.location = (0, -1.6, -0.4)
    cam = camera_gioco(720, 1280, sotto=200)   # 200 px in più: il pontile intero
    holdout(0.0)
    # ancora: la punta del pontile verso il lago (centro dell'ultima asse, sul piano)
    salva("pontile", cam, (0, -1.6 + 1.5, -0.4 + 1.0),
          {"lancio": (-0.2, -1.6 + 0.9, -0.4 + 1.0),       # dove posare il sasso
           "bandierina": (-0.86, -1.6 + 1.35, -0.4 + 1.25),  # base dell'asta
           "vicino": (0, -1.6 - 1.5, -0.4 + 1.0)},           # inizio del pontile
          riduci=1)
    # dove cade l'ancora sul canvas verticale 360 x 640 (come in scena.png)
    META["pontile"]["schermo"] = META["pontile"]["ancora"]


def g_canneto():
    for i, seme in enumerate((5, 31)):
        nuova_scena(64, 64)
        sole(**LUCE)
        c = C.canneto(seme=seme)
        c.location = (0, 0, -0.1)
        scatta("canneto-%d" % i, [c], 80, (0, 0, 0), acqua=0.0)


def g_pino():
    nuova_scena(64, 64)
    sole(**LUCE)
    p = C.pino()
    p.rotation_euler = rad(0, 0, 15)
    scatta("pino", [p], 40, (0, 0, 0))


def bandierina(stato):
    """Asta e bandierina corallo; stato 0 = floscia, 1 = mezza, 2 = tesa (vento verso destra)."""
    p = Pezzi()
    p.add(cono(0.035, 0.03, 0.75, 6), mat("palo"))
    p.add(sfera(0.045, 6, 3), mat("palo"), T(0, 0, 0.76))
    punta = [(0.10, 0.06, -0.40), (0.30, 0.10, -0.26), (0.42, 0.05, -0.12)][stato]
    piega = [(0.05, 0.05, -0.21), (0.16, 0.06, -0.17), (0.22, 0.03, -0.10)][stato]
    a, b = (0, 0, 0), (0, 0, -0.24)
    # due triangoli con una piega: luce e ombra diverse, si legge anche piccola
    p.add(([a, piega, punta], [(0, 1, 2)]), mat("corallo", 0.7), T(0, 0, 0.74))
    p.add(([a, b, piega, punta], [(0, 1, 2), (1, 3, 2)]), mat("corallo", 0.7), T(0, 0, 0.74))
    ob = p.oggetto("bandierina", ricalcola=False)
    return ob


def g_bandierina():
    for i in range(3):
        nuova_scena(64, 64)
        sole(**LUCE)
        b = bandierina(i)
        scatta("bandierina-%d" % i, [b], 90, (0, 0, 0), margine=0.08)


GRUPPI = {
    "sasso": g_sasso, "anatra": g_anatra, "barchetta": g_barchetta, "ninfea": g_ninfea,
    "anello": g_anello, "pesce": g_pesce, "schizzo": g_schizzo, "pontile": g_pontile,
    "canneto": g_canneto, "pino": g_pino, "bandierina": g_bandierina,
}


# ---------------------------------------------------------------------------
# sfondi: cielo, colline, pini e riva lontana, senza l'acqua
# ---------------------------------------------------------------------------
LAGHI = {
    # cielo (basso -> alto), sole, colline (lontane -> vicine) con altezze, pini, luce
    "mulino": dict(cielo=("sole", "corallo", "viola"), sole=("crema", "sole"),
                   colline=(("viola3", 6.0), ("viola2", 4.2), ("viola", 2.6)), cime=0.12,
                   pino="notte", luce="#FFD27A", mondo="viola"),
    "alpino": dict(cielo=("#FFE08A", "#FFB5C2", "#6F8FD0"), sole=("crema", "#FFE08A"),
                   colline=(("#C9D3EA", 15.0), ("#8E9FC8", 9.0), ("#4F5F8F", 4.0)), cime=0.55,
                   pino="#2F4A6B", pino_alto=1.3, luce="#FFE3B0", mondo="#6F8FD0", sole_z=16.0),
    "fiordo": dict(cielo=("#F3D9C9", "#B9A3C4", "#56607E"), sole=("#FFF4E0", "#F3D9C9"),
                   colline=(("#9AA3BC", 19.0), ("#6B7594", 13.0), ("#3E4766", 7.0)), cime=0.10,
                   pino="#2B3550", luce="#F0DCE0", mondo="#56607E", nebbia=True, sole_z=19.0,
                   ripide=True),
    "laguna": dict(cielo=("#FFC93C", "#FF8F6B", "#C2577A"), sole=("crema", "sole"),
                   colline=(("#E7A6B7", 2.6), ("#C27C9A", 1.7), ("#8A5277", 1.0)), cime=0.12,
                   pino="#3D5A3F", cipressi=True, campanili=True, luce="#FFB98A", mondo="#C2577A",
                   sole_z=8.0),
    "lava": dict(cielo=("#FF9F1C", "#B8322A", "#2B2D42"), sole=("#FFF4E0", "#FF9F1C"),
                 colline=((mescola("ombra", "corallo", 0.22), 7.0), (mescola("ombra", "corallo", 0.11), 5.0),
                          ("ombra", 3.0)), cime=0.10,
                 pino="#1E1A24", luce="#FF8A50", mondo="#6B2A3A", vulcano=True, riva_scura=True),
}


def cielo_lago(cfg, larg=260.0, alto=60.0):
    """Come cielo() di costruisci.py, con i colori e l'altezza del sole del lago."""
    p = Pezzi()
    tappe = cfg["cielo"]
    bande = 11
    for b in range(bande):
        t = b / (bande - 1)
        col = mescola(tappe[0], tappe[1], t * 2) if t < 0.5 else mescola(tappe[1], tappe[2], (t - 0.5) * 2)
        z0, z1 = alto * b / bande, alto * (b + 1) / bande
        nx = 24
        v = [(-larg / 2 + larg * i / nx, 0, z0) for i in range(nx + 1)]
        v += [(-larg / 2 + larg * i / nx, 0, z1 + (0.8 if i % 2 and b < bande - 1 else 0)) for i in range(nx + 1)]
        f = [(i, i + 1, nx + 2 + i, nx + 1 + i) for i in range(nx)]
        p.add((v, f), mat(col, 1.0, emis=1.0), T(0, 0.05 * b, 0))
    sx, sz = -16.0, cfg.get("sole_z", 11.0)
    n = 12
    vs = [(0, 0, 0)] + [(3.2 * math.cos(math.tau * i / n), 0, 3.2 * math.sin(math.tau * i / n)) for i in range(n)]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    p.add((vs, fs), mat(cfg["sole"][0], 1.0, emis=1.6), T(sx, -1.0, sz))
    va = [(0, 0, 0)] + [(4.3 * math.cos(math.tau * (i + 0.5) / n), 0, 4.3 * math.sin(math.tau * (i + 0.5) / n))
                        for i in range(n)]
    p.add((va, fs), mat(cfg["sole"][1], 1.0, emis=1.5), T(sx, -0.6, sz))
    return p.oggetto("cielo", ricalcola=False)


def colline_lago(cfg, larg=150.0):
    """Tre strati di colline in silhouette (come colline() di costruisci.py), più larghe
    per il canvas orizzontale e con i colori e le altezze del lago."""
    random.seed(21)
    p = Pezzi()
    ys = (16.0, 9.0, 2.0)
    for (col, hmax), y in zip(cfg["colline"], ys):
        n = 30 if not cfg.get("ripide") else 22
        pts = []
        for i in range(n + 1):
            x = -larg / 2 + larg * i / n + (random.uniform(-2, 2) if 0 < i < n else 0)
            z = hmax * (0.45 + 0.55 * random.random()) if i % 2 else hmax * random.uniform(0.2, 0.5)
            pts.append((x, z))
        v, f, cols = [], [], []
        for i in range(n):
            (x0, z0), (x1, z1) = pts[i], pts[i + 1]
            o = len(v)
            v += [(x0, 0, 0), (x1, 0, 0), (x1, 0, z1 * 0.55), (x0, 0, z0 * 0.55),
                  (x1, 2.5, z1), (x0, 2.5, z0)]
            f += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 4, o + 5)]
            hexc = C.PAL.get(col, col)
            chiaro = mescola(hexc, "crema", cfg.get("cime", 0.12))
            cols += [mat(hexc, 0.95), mat(chiaro if i % 2 else hexc, 0.95)]
        p.add((v, f), cols, T(0, y, 0))
    return p.oggetto("colline", ricalcola=False)


def ricolora(ob, mappa):
    """Cambia i colori di un modello: mappa = {nome colore della palette: nuovo #hex}."""
    for i, m in enumerate(ob.data.materials):
        for k, nuovo in mappa.items():
            if m and m.name.startswith(k + "_"):
                ob.data.materials[i] = mat(nuovo, 0.9)


def campanile(x, y, s):
    p = Pezzi()
    p.add(scatola(0.9, 0.9, 4.2), mat("#E8B48A", 0.9))
    p.add(scatola(1.05, 1.05, 0.25), mat("crema", 0.9), T(0, 0, 3.3))
    p.add(cono(0.75, 0.0, 1.6, 4), mat("corallo", 0.9), T(0, 0, 4.2) @ R(0, 0, 45))
    ob = p.oggetto("campanile", ricalcola=False)
    ob.location = (x, y, 0.4)
    ob.scale = (s, s, s)
    return ob


def vulcano():
    p = Pezzi()
    p.add(cono(16.0, 3.0, 13.0, 9), mat("#3A2433", 0.95))
    p.add(cono(3.0, 2.4, 0.6, 9), mat("corallo", 1.0, emis=2.5), T(0, 0, 13.0))
    # colate di lava finta: tre lingue luminose sul fianco rivolto al lago
    for a, l in ((-100, 7.0), (-80, 9.5), (-60, 6.0)):
        ar = math.radians(a)
        v = [(3.0 * math.cos(ar - 0.08), 3.0 * math.sin(ar - 0.08), 13.0),
             (3.0 * math.cos(ar + 0.08), 3.0 * math.sin(ar + 0.08), 13.0)]
        rr = 3.0 + 13.0 * l / 13.0
        v.append((rr * math.cos(ar) * 1.03, rr * math.sin(ar) * 1.03, 13.0 - l))
        p.add((v, [(0, 1, 2)]), mat("sole", 1.0, emis=2.0))
    ob = p.oggetto("vulcano", ricalcola=False)
    return ob


def nebbia(y, larg, alto, alfa, colore="#E4DCEB"):
    v = [(-larg / 2, 0, 0), (larg / 2, 0, 0), (larg / 2, 0, alto), (-larg / 2, 0, alto)]
    p = Pezzi().add((v, [(0, 1, 2, 3)]), mat(colore, 1.0, alfa=alfa, emis=0.7))
    ob = p.oggetto("nebbia", ricalcola=False)
    ob.location = (0, y, 0)
    ob.visible_shadow = False
    return ob


def scena_lago(cfg):
    random.seed(99)
    rv = C.riva(larghezza=150.0)
    rv.location = (0, 71.5, 0)
    if cfg.get("riva_scura"):
        ricolora(rv, {"canna": "#3A2F3F", "salvia": "#4A3A48", "legno": "#2B2D42"})
    for k in range(22):
        x = -62 + 124 * k / 21 + random.uniform(-2, 2)
        c = C.canneto(seme=k * 7 + 3)
        c.location = (x, random.uniform(72.3, 73.3), 0.2)
        s = random.uniform(1.3, 2.0)
        c.scale = (s, s, s)
        if cfg.get("riva_scura"):
            ricolora(c, {"canna": "#3A2F3F", "salvia": "#4A3A48"})
    # pini lungo la riva: prima quelli di scena.png, poi altri ai lati per il canvas largo
    posti = [(-15, 76, 1.9), (-12, 75.5, 1.4), (-6.5, 76.5, 2.1), (2.5, 76.2, 1.6), (8.5, 75.8, 2.2),
             (13, 76.5, 1.7), (17.5, 75.8, 1.5), (-19, 75.5, 1.6), (-1.5, 77, 1.3), (5.5, 76.9, 1.2)]
    for k in range(26):
        x = random.choice((-1, 1)) * random.uniform(21, 66)
        posti.append((x, random.uniform(75.4, 77.0), random.uniform(1.2, 2.2)))
    for x, y, s in posti:
        if cfg.get("campanili") and abs(x) < 9 and s > 1.8:
            continue
        p = C.pino()
        ricolora(p, {"notte": C.PAL.get(cfg["pino"], cfg["pino"])})
        p.location = (x, y, 0.5)
        sz = s * cfg.get("pino_alto", 1.0)
        if cfg.get("cipressi"):
            p.scale = (s * 0.45, s * 0.45, s * 1.25)
        else:
            p.scale = (s, s, sz)
        p.rotation_euler.z = random.uniform(0, 6)
    if cfg.get("campanili"):
        campanile(-8.0, 75.2, 1.8)
        campanile(4.0, 75.4, 1.4)
        campanile(30.0, 75.3, 1.6)
        campanile(-34.0, 75.3, 1.5)
    coll = colline_lago(cfg)
    coll.location = (0, 80, 0)
    if cfg.get("vulcano"):
        vu = vulcano()
        vu.location = (14.0, 104.0, 0)
    if cfg.get("nebbia"):
        # banchi di nebbia a gradini (come le bande del cielo): più fitta in basso
        for y, alto in ((79.0, 4.0), (87.0, 8.0), (94.0, 11.0)):
            for k in range(4):
                nebbia(y + 0.2 * k, 260, alto * (k + 1) / 4, 0.13)
    cl = cielo_lago(cfg)
    cl.location = (0, 112, -2)


def g_sfondi(laghi=None):
    for lago in laghi or LAGHI:
        cfg = LAGHI[lago]
        for verso, (rx, ry, lente) in (("v", (720, 1280, 20.0)), ("o", (1280, 720, 30.0))):
            nuova_scena(rx, ry, campioni=int(os.environ.get("CAMPIONI_SFONDI", "40")))
            C.mondo(cfg["mondo"], 0.6)
            sole(colore=cfg["luce"], forza=3.0)
            scena_lago(cfg)
            cam = camera_gioco(rx, ry, lente=lente)
            # orizzonte: dove la riva lontana tocca l'acqua (z = 0 a y = 71,5)
            salva("sfondo-%s-%s" % (lago, verso), cam, (0, 71.5, 0.0), None, riduci=1)


# ---------------------------------------------------------------------------
def principale():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C._MAT.clear()
    os.makedirs(USCITA, exist_ok=True)
    mp = os.path.join(USCITA, "meta.json")
    if os.path.exists(mp):
        META.update(json.load(open(mp)))
    scelta = [a for a in sys.argv[1:]] or ["sprite", "sfondi"]
    gruppi = []
    for a in scelta:
        if a == "sprite":
            gruppi += list(GRUPPI)
        elif a == "sfondi":
            gruppi.append("sfondi")
        elif a.startswith("sfondi:"):
            gruppi.append(a)
        elif a in GRUPPI:
            gruppi.append(a)
        else:
            sys.exit("gruppo sconosciuto: %s (scegli fra %s, sfondi)" % (a, ", ".join(GRUPPI)))
    for g in gruppi:
        print("==", g, flush=True)
        if g == "sfondi":
            g_sfondi()
        elif g.startswith("sfondi:"):
            g_sfondi(g.split(":")[1].split(","))
        else:
            GRUPPI[g]()
        json.dump(META, open(mp, "w"), indent=1, sort_keys=True)
    print("fatto: %d immagini in %s" % (len(META), USCITA))


if __name__ == "__main__":
    principale()
