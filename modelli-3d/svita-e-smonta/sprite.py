# -*- coding: utf-8 -*-
"""
Svita e Smonta - dai modelli Blender agli sprite del gioco.

Uso (Blender come modulo Python, solo Cycles su CPU):
    python sprite.py                     # tutto
    python sprite.py giocattoli          # solo le assi dei quattro giocattoli
    python sprite.py casetta-uccelli viti scatolette   # solo i gruppi nominati (vedi GRUPPI)

Riusa le funzioni di costruisci.py (stessi modelli, stessi colori, stesse viti) e
scrive in .prove/svita-sprite/grezzi/ (o in USCITA=<cartella>) un PNG con lo sfondo
trasparente per ogni sprite, meta.json con le ancore in pixel del render e
giocattoli.json con assi, viti e rotazioni. Poi atlante.py li impacchetta e
inserisci.py li mette nella pagina del gioco.

Punto di vista: camera ortografica alzata di 30° (la camera della scheda e di
scena.png), sempre la stessa. I giocattoli si girano sotto la camera: la rotazione k
è il giocattolo girato di -45° + 90°·k attorno al suo asse verticale (vista
isometrica: due facce per volta, ogni faccia verticale si vede da due rotazioni).
Scatolette, cassetto, orologio, lampada e banco sono visti di fronte (giro 0°).

Ogni asse di ogni giocattolo si renderizza DA SOLA, senza viti, per ognuna delle 4
rotazioni, con la camera agganciata a una griglia di pixel comune: tutti gli sprite
di una rotazione hanno la stessa ancora (la base del giocattolo, il centro in basso)
e si ricompongono esattamente uno sull'altro. Le altre assi ci sono lo stesso, ma
invisibili alla camera: fanno ombra e riflettono la luce, così l'asse ha le ombre che
avrebbe nel giocattolo intero. L'ordine di disegno si ricava lanciando raggi dalla
camera (chi sta davanti a chi, pixel per pixel); con gli stessi raggi si trova, per
ogni vite, se da quella rotazione si vede e quali assi la coprono.

Scala: densità 2 (2 px dell'immagine per 1 px del canvas). Ogni giocattolo ha la sua
scala (ppu = px del canvas per unità del modello) scelta perché in tutte le rotazioni
stia in circa 285 x 330 px del canvas verticale 360 x 640.
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys
from collections import defaultdict
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
_argv = sys.argv
sys.argv = [sys.argv[0]]
import costruisci as C  # noqa: E402
sys.argv = _argv
from costruisci import T, R, Pezzi, mat, legno, metallo, smalto, scatola, cilindro, SP  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, "..", ".."))
USCITA = os.environ.get("USCITA", os.path.join(RADICE, ".prove", "svita-sprite", "grezzi"))
CAMPIONI = int(os.environ.get("CAMPIONI", "40"))
CAMPIONI_SFONDI = int(os.environ.get("CAMPIONI_SFONDI", "64"))
RENDER = 2                       # densità: tutto al doppio della misura sul canvas
ELEV = 30.0                      # gradi sopra l'orizzonte
ROTAZIONI = [-45.0 + 90.0 * k for k in range(4)]
LARGO_MAX, ALTO_MAX = 285.0, 330.0   # ingombro massimo di un giocattolo sul canvas (px)
PPU_VITI = 70.0                  # viti: testa (0,4 unità) di 28 px sul canvas
PPU_SCATOLETTE = 80.0            # scatoletta (0,9) larga 72 px
PASSO_CASSETTO = 0.784           # larghezza di uno scomparto del cassetto di costruisci.py
PPU_CASSETTO = 50.0 / PASSO_CASSETTO   # scomparto di 50 px esatti (100 px nell'atlante)
PPU_BANCO = 720 / RENDER / 5.3   # gli sfondi: la scala di scena.png (5,3 unità = 360 px)
PPU_OROLOGIO = 80.0
PPU_ATTREZZI = PPU_BANCO
META = {}
GIOCATTOLI = {}

# luce: la lampada da banco calda da sinistra, alta e un po' davanti; riempimento freddo
SOLE_DIR = Vector((0.5, 0.36, -0.8)).normalized()        # verso cui va la luce
SOLE_COL = "#FFE4BE"
QUOTA_OMBRA = 0.35       # quanta luce del sole fa ombra fra un'asse e l'altra

GIOCHI = [("casetta-uccelli", C.casetta), ("trenino", C.trenino),
          ("orologio-cucu", C.orologio_cucu), ("mulino", C.mulino)]


# ---------------------------------------------------------------------------
# scena, luci, camera
# ---------------------------------------------------------------------------
def assi_camera(elev=ELEV):
    e = math.radians(elev)
    avanti = Vector((0, math.cos(e), -math.sin(e)))
    destra = Vector((1, 0, 0))
    alto = Vector((0, math.sin(e), math.cos(e)))
    return destra, alto, avanti


DESTRA, ALTO, AVANTI = assi_camera()
VERSO_CAMERA = -AVANTI


def nuova_scena(campioni=CAMPIONI):
    C.svuota_scena()
    for coll in (bpy.data.lights, bpy.data.cameras):
        for x in list(coll):
            if x.users == 0:
                coll.remove(x)
    C.impostazioni_render(8, 8)
    sc = bpy.context.scene
    sc.cycles.samples = campioni
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filter_size = 1.2
    sc.render.use_persistent_data = True
    C.mondo("#E9DCCB", 0.45)
    return sc


def luci(ombre_riempimento=False):
    """Sole caldo da sinistra diviso in due: una parte fa ombra (QUOTA_OMBRA), l'altra no.
    Così l'ombra che un'asse getta sulle altre è leggera: si legge nel giocattolo intero
    e non resta un «fantasma» scuro quando l'asse che la faceva è caduta."""
    s = C.luce("Sole", "SUN", 3.0 * QUOTA_OMBRA, SOLE_COL, pos=(0, 0, 10), angolo=14,
               bersaglio=tuple(Vector((0, 0, 10)) + SOLE_DIR))
    s2 = C.luce("SoleMorbido", "SUN", 3.0 * (1 - QUOTA_OMBRA), SOLE_COL, pos=(0, 0, 10), angolo=14,
                bersaglio=tuple(Vector((0, 0, 10)) + SOLE_DIR))
    s2.data.use_shadow = False
    _CAM["sole2"] = s2
    f = C.luce("Riempimento", "SUN", 0.7, "#DDE6FF", pos=(0, 0, 10), angolo=30,
               bersaglio=tuple(Vector((0, 0, 10)) + Vector((-0.6, 0.7, -0.35))))
    f.data.use_shadow = ombre_riempimento
    return s, f


_CAM = {}


def camera_griglia(ppu, pts, margine_px=4, pts_extra=()):
    """Camera ortografica sulla griglia comune: un pixel = 1/(ppu*RENDER) unità, e i
    bordi dell'inquadratura cadono su multipli del pixel contati dall'origine.
    Restituisce la funzione che porta un punto del mondo in pixel dell'immagine."""
    s = 1.0 / (ppu * RENDER)
    pts = list(pts) + list(pts_extra)
    us = [p.dot(DESTRA) for p in pts]
    vs = [p.dot(ALTO) for p in pts]
    ws = [p.dot(AVANTI) for p in pts]
    u0 = math.floor(min(us) / s) - margine_px
    u1 = math.ceil(max(us) / s) + margine_px
    v0 = math.floor(min(vs) / s) - margine_px
    v1 = math.ceil(max(vs) / s) + margine_px
    rx, ry = u1 - u0, v1 - v0
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam = _CAM.get("cam")
    try:
        vivo = cam is not None and cam.name in bpy.data.objects
    except ReferenceError:
        vivo = False
    if not vivo:
        cd = bpy.data.cameras.new("CamSprite")
        cd.type = "ORTHO"
        cam = bpy.data.objects.new("CamSprite", cd)
        sc.collection.objects.link(cam)
        _CAM["cam"] = cam
    cam.data.sensor_fit = "AUTO"
    cam.data.ortho_scale = max(rx, ry) * s
    cam.data.clip_start, cam.data.clip_end = 0.01, 400
    uc, vc = (u0 + rx / 2) * s, (v1 - ry / 2) * s
    cam.location = DESTRA * uc + ALTO * vc + AVANTI * (min(ws) - 40)
    cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
    sc.camera = cam

    def px(p):
        p = Vector(p)
        return [round(p.dot(DESTRA) / s - u0, 2), round(v1 - p.dot(ALTO) / s, 2)]
    return px


def renderizza(nome, px, ancora, punti=None, extra=None):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    voce = {"ancora": px(ancora)}
    if punti:
        voce["punti"] = {k: px(p) for k, p in punti.items()}
    if extra:
        voce.update(extra)
    sc.render.filepath = os.path.join(USCITA, nome + ".png")
    bpy.ops.render.render(write_still=True)
    META[nome] = voce
    print("  %-34s %4dx%-4d" % (nome, sc.render.resolution_x, sc.render.resolution_y), flush=True)


def vedi(ob, camera=True, resto=True):
    ob.hide_render = False
    ob.visible_camera = camera
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"):
        setattr(ob, k, resto)


def punti_mesh(oggetti):
    bpy.context.view_layer.update()
    pts = []
    for ob in oggetti:
        if ob.type == "MESH":
            M = ob.matrix_world
            pts += [M @ v.co for v in ob.data.vertices]
    return pts


def piano_ombra(nome, lato=14.0, z=0.0, M=None, disco=None):
    """Piano che raccoglie soltanto l'ombra (shadow catcher)."""
    if disco:
        pz = Pezzi().add(cilindro(disco, 0.001, 16), mat("crema", 1.0))
    else:
        pz = Pezzi().add(scatola(lato, lato, 0.001), mat("crema", 1.0))
    ob = pz.oggetto(nome)
    ob.matrix_basis = M if M is not None else T(0, 0, z - 0.001)
    ob.is_shadow_catcher = True
    return ob


# ---------------------------------------------------------------------------
# GIOCATTOLI: un'asse per sprite, 4 rotazioni
# ---------------------------------------------------------------------------
def bvh_di(ob):
    M = ob.matrix_world
    vs = [M @ v.co for v in ob.data.vertices]
    return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in ob.data.polygons])


def ordine_di_disegno(assi, bvh, pts_box, passo):
    """Raggi dalla camera su una griglia (passo in unità): per ogni coppia di assi conta
    in quanti punti una sta davanti all'altra. Poi ordina dalla più lontana alla più
    vicina, rompendo i cicli dove costa meno (minimo di pixel in disaccordo)."""
    us = [p.dot(DESTRA) for p in pts_box]
    vs = [p.dot(ALTO) for p in pts_box]
    w0 = min(p.dot(AVANTI) for p in pts_box) - 5
    davanti = defaultdict(int)
    prof = defaultdict(list)
    u = min(us)
    while u <= max(us):
        v = min(vs)
        while v <= max(vs):
            o = DESTRA * u + ALTO * v + AVANTI * w0
            colpi = []
            for n in assi:
                h = bvh[n].ray_cast(o, AVANTI)
                if h[0] is not None:
                    colpi.append((h[3], n))
            colpi.sort()
            for i in range(len(colpi)):
                prof[colpi[i][1]].append(colpi[i][0])
                for j in range(i + 1, len(colpi)):
                    davanti[(colpi[i][1], colpi[j][1])] += 1
            v += passo
        u += passo
    media = {n: (sum(prof[n]) / len(prof[n]) if prof[n] else 0.0) for n in assi}
    # grafo: a va disegnata dopo b se sta davanti a b in più punti che il contrario
    dopo = {a: {} for a in assi}
    for a in assi:
        for b in assi:
            w = davanti[(a, b)] - davanti[(b, a)]
            if a != b and w > 2:
                dopo[a][b] = w
    resto = set(assi)
    ordine = []
    while resto:
        pronte = [n for n in resto if not any(b in resto for b in dopo[n])]
        if not pronte:
            # un ciclo: si rompe dove costa meno (meno pixel sbagliati)
            pronte = [min(resto, key=lambda n: sum(w for b, w in dopo[n].items() if b in resto))]
        n = max(pronte, key=lambda n: media[n])          # fra le pronte, la più lontana
        ordine.append(n)
        resto.remove(n)
    conflitti = 0
    for i, a in enumerate(ordine):
        for b in ordine[i + 1:]:
            conflitti += davanti[(a, b)]        # a disegnata prima di b ma sta davanti
    return ordine, media, conflitti


def base_vite(n):
    n = Vector(n).normalized()
    a = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
    t1 = a.cross(n).normalized()
    t2 = n.cross(t1).normalized()
    return n, t1, t2


# pose di riferimento delle teste (normali nel mondo, con la camera fissa)
def _n(az, alza):
    a, b = math.radians(az), math.radians(alza)
    # az: 0 = verso la camera (-Y), negativo verso sinistra
    return Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))).normalized()


ORIENTAMENTI = {
    "sx": _n(-45, 0), "fr": _n(0, 0), "dx": _n(45, 0),
    "sx-su": _n(-45, 45), "fr-su": _n(0, 45), "dx-su": _n(45, 45), "su": Vector((0, 0, 1)),
}


def orientamento(n):
    return max(ORIENTAMENTI, key=lambda k: ORIENTAMENTI[k].dot(n))


def studia_viti(g, assi, bvh, ppu, anc):
    """Per ogni vite: punto 2D (px del canvas rispetto all'ancora), se è rivolta verso
    la camera, se la sua asse la nasconde, quali altre assi la coprono."""
    out = []
    for v in g.viti:
        mw = v["oggetto"].matrix_world
        p = mw.translation.copy()
        n, t1, t2 = base_vite(mw.to_3x3() @ Vector((0, 0, 1)))
        faccia = n.dot(VERSO_CAMERA)
        campioni = [p + n * 0.12] + [p + n * 0.07 + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.15
                                     for a in (0.3, 1.87, 3.44, 5.01)]
        copre = defaultdict(int)
        propria = False
        for k, q in enumerate(campioni):
            o = q - AVANTI * 60.0
            for nome in assi:
                h = bvh[nome].ray_cast(o, AVANTI, 60.0)
                if h[0] is not None and h[3] < 60.0 - 0.02:
                    if nome == v["asse"]:
                        if k == 0:
                            propria = True
                    else:
                        copre[nome] += 2 if k == 0 else 1
        d = p - anc
        out.append({
            "p": [round(d.dot(DESTRA) * ppu, 1), round(-d.dot(ALTO) * ppu, 1)],
            "testa": [round((d + n * 0.06).dot(DESTRA) * ppu, 1), round(-(d + n * 0.06).dot(ALTO) * ppu, 1)],
            "vista": bool(faccia > 0.12 and not propria),
            "toccabile": bool(faccia > 0.3 and not propria),
            "faccia": round(faccia, 2),
            "orient": orientamento(n),
            "copre": sorted([k for k, c in copre.items() if c >= 2], key=lambda k: -copre[k]),
        })
    return out


def g_giocattolo(nome_g, fabbrica):
    nuova_scena()
    radice = fabbrica()
    g = C._giocattolo_di(radice)
    assi = [k for k in g.assi]
    obs = {k: g.assi[k] for k in assi}
    ucc = getattr(g, "uccellino", None)
    if ucc is not None:
        ucc.location.y -= 0.75            # fuori dalla porticina (la posa di modelli.png)
    luci()
    # scala: l'ingombro più grande fra le 4 rotazioni
    du = dv = 0
    for th in ROTAZIONI:
        radice.rotation_euler.z = math.radians(th)
        pts = punti_mesh(obs.values())
        us = [p.dot(DESTRA) for p in pts]
        vs = [p.dot(ALTO) for p in pts]
        du, dv = max(du, max(us) - min(us)), max(dv, max(vs) - min(vs))
    ppu = math.floor(min(LARGO_MAX / du, ALTO_MAX / dv) * 2) / 2
    anc = Vector((0, 0, 0))               # il centro della base del giocattolo
    viti_ob = [v["oggetto"] for v in g.viti]
    ombra = piano_ombra("ombra-banco")
    dati = {"ppu": ppu, "testa": round(0.4 * ppu, 1), "rotazioni": [], "assi": assi,
            "viti": [{"id": k + 1, "colore": v["colore"], "impronta": C.IMPRONTE[v["colore"]],
                      "arrugginita": v["arrugginita"], "asse": v["asse"], "coperta_da": v["coperta_da"]}
                     for k, v in enumerate(g.viti)],
            "vitiPerAsse": {a: sum(1 for v in g.viti if v["asse"] == a) for a in assi}}
    print("== %s: ppu %.1f, testa %.1f px, %d assi, %d viti" % (nome_g, ppu, 0.4 * ppu, len(assi), len(g.viti)),
          flush=True)
    for k, th in enumerate(ROTAZIONI):
        radice.rotation_euler.z = math.radians(th)
        bpy.context.view_layer.update()
        bvh = {a: bvh_di(obs[a]) for a in assi}
        tutti = punti_mesh(obs.values())
        passo = 2.0 / ppu                      # un raggio ogni 2 px del canvas
        ordine, media, confl = ordine_di_disegno(assi, bvh, tutti, passo)
        viti = studia_viti(g, assi, bvh, ppu, anc)
        rot = {"theta": th, "ordine": ordine, "assi": {}, "viti": viti,
               "ombra": "%s-r%d-ombra" % (nome_g, k)}
        us = [(p - anc).dot(DESTRA) * ppu for p in tutti]
        vs = [-(p - anc).dot(ALTO) * ppu for p in tutti]
        rot["box"] = [round(min(us), 1), round(min(vs), 1), round(max(us), 1), round(max(vs), 1)]
        print("  rotazione %d (%+.0f°): ordine %s, %d px in disaccordo" % (k, th, ordine, confl), flush=True)
        # ogni asse da sola, le altre invisibili alla camera (ma fanno ombra)
        for o in viti_ob:
            o.hide_render = True
        if ucc is not None:
            ucc.hide_render = True
        ombra.hide_render = True
        for a in assi:
            for b in assi:
                vedi(obs[b], camera=(a == b))
            pts = punti_mesh([obs[a]])
            px = camera_griglia(ppu, pts)
            nome = "%s-r%d-%s" % (nome_g, k, a)
            c = sum(pts, Vector()) / len(pts) - anc
            rot["assi"][a] = {"sprite": nome, "centro": [round(c.dot(DESTRA) * ppu, 1), round(-c.dot(ALTO) * ppu, 1)]}
            renderizza(nome, px, anc)
        # l'ombra del giocattolo intero sul banco
        for b in assi:
            vedi(obs[b], camera=False)
        ombra.hide_render = False
        vedi(ombra)
        ext = [p + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in tutti]
        ext = [Vector((p.x, p.y, 0)) for p in ext] + [Vector((p.x, p.y, 0)) for p in tutti]
        px = camera_griglia(ppu, ext, margine_px=14)
        _CAM["sole2"].data.use_shadow = True        # sul banco l'ombra intera
        renderizza(rot["ombra"], px, anc, extra={"ombra": True})
        _CAM["sole2"].data.use_shadow = False
        ombra.hide_render = True
        # l'uccellino del cucù (fuori dalla porticina), con la stessa ancora
        if ucc is not None:
            for b in assi:
                vedi(obs[b], camera=False)
            vedi(ucc)
            px = camera_griglia(ppu, punti_mesh([ucc]))
            rot["uccellino"] = "%s-r%d-uccellino" % (nome_g, k)
            renderizza(rot["uccellino"], px, anc)
            ucc.hide_render = True
        # il giocattolo intero con le viti (solo per il controllo della ricomposizione)
        for b in assi:
            vedi(obs[b])
        for o in viti_ob:
            vedi(o)
        if ucc is not None:
            ucc.hide_render = True
        px = camera_griglia(ppu, tutti + punti_mesh(viti_ob), margine_px=6)
        renderizza("%s-r%d-intero" % (nome_g, k), px, anc, extra={"controllo": True})
        dati["rotazioni"].append(rot)
    GIOCATTOLI[nome_g] = dati
    salva_giocattoli()


def salva_giocattoli():
    p = os.path.join(USCITA, "giocattoli.json")
    vecchi = json.load(open(p)) if os.path.exists(p) else {}
    vecchi.update(GIOCATTOLI)
    json.dump(vecchi, open(p, "w"), indent=1, ensure_ascii=False)


# ---------------------------------------------------------------------------
# VITI: la testa per colore, nelle pose di riferimento e nei vari stati
# ---------------------------------------------------------------------------
def orienta_n(n, giro=20.0):
    n, t1, t2 = base_vite(n)
    M = Matrix((t1, t2, n)).transposed().to_4x4()
    return M @ R(z=giro)


def mesh_mezza(colore, stato):
    """Vite mezza svitata: girata di 180° e sollevata di 0,2; si vede solo il gambo fuori dal legno."""
    pz = Pezzi()
    C.testa_vite(pz, colore, stato)
    C.gambo(pz, stato)
    me = bpy.data.meshes.new("mezza-%s-%s" % (colore, stato))
    C.riempi_mesh(me, pz)
    me.transform(T(0, 0, 0.2) @ R(z=180))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.002),
                           plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(me)
    bm.free()
    return me


def orientamenti_usati():
    p = os.path.join(USCITA, "giocattoli.json")
    usati = {"su", "fr", "sx", "dx"}
    if os.path.exists(p):
        for d in json.load(open(p)).values():
            for r in d["rotazioni"]:
                usati |= {v["orient"] for v in r["viti"] if v["vista"]}
    return [k for k in ORIENTAMENTI if k in usati]


def g_viti():
    ors = orientamenti_usati()
    print("== viti: orientamenti", ors, flush=True)
    for col in C.COLORI_VITI:
        for stato, suff in (("", ""), ("ruggine", "-ruggine"), ("grigio", "-grigia")):
            for o in ors:
                nuova_scena()
                luci()
                n = ORIENTAMENTI[o]
                ob = bpy.data.objects.new("vite", C.mesh_vite(col, stato, False))
                bpy.context.scene.collection.objects.link(ob)
                ob.matrix_basis = orienta_n(n)
                piano_ombra("ombra", M=orienta_n(n), disco=0.34)
                pts = punti_mesh([ob])
                pts += [ob.matrix_world @ Vector((x, y, 0)) for x in (-0.33, 0.33) for y in (-0.33, 0.33)]
                px = camera_griglia(PPU_VITI, pts, margine_px=2)
                renderizza("vite-%s-%s%s" % (col, o, suff), px, (0, 0, 0), extra={"ombra": True})
                if stato == "grigio":
                    continue
                # mezza svitata nella stessa posa
                nuova_scena()
                luci()
                ob = bpy.data.objects.new("vite", mesh_mezza(col, stato))
                bpy.context.scene.collection.objects.link(ob)
                ob.matrix_basis = orienta_n(n)
                piano_ombra("ombra", M=orienta_n(n), disco=0.4)
                pts = punti_mesh([ob]) + [ob.matrix_world @ Vector((x, y, 0)) for x in (-0.38, 0.38)
                                          for y in (-0.38, 0.38)]
                px = camera_griglia(PPU_VITI, pts, margine_px=2)
                renderizza("vite-%s-mezza-%s%s" % (col, o, suff), px, (0, 0, 0), extra={"ombra": True})
            if stato == "grigio":
                continue
            # in volo: la vite intera inclinata di 30° (ancora al centro della testa)
            nuova_scena()
            luci()
            ob = C.vite(col, stato, True)
            ob.matrix_basis = R(x=-30, y=-20)
            px = camera_griglia(PPU_VITI, punti_mesh([ob]), margine_px=2)
            renderizza("vite-%s-volo%s" % (col, suff), px, ob.matrix_world @ Vector((0, 0, 0.06)))
        # coricata (nel cassetto)
        nuova_scena()
        luci()
        ob = C.vite(col, "", True)
        ob.matrix_basis = T(0, 0, 0.14) @ R(z=25) @ R(x=90)
        piano_ombra("ombra", lato=1.6)
        pts = punti_mesh([ob])
        pts += [Vector((x, y, 0)) for x in (-0.7, 0.7) for y in (-0.5, 0.5)]
        px = camera_griglia(PPU_VITI, pts, margine_px=2)
        c = sum(punti_mesh([ob]), Vector()) / len(punti_mesh([ob]))
        renderizza("vite-%s-coricata" % col, px, Vector((c.x, c.y, 0)), extra={"ombra": True})
    # la scia del volo (bianca, va ruotata e tinta dal gioco se serve)
    nuova_scena()
    luci()
    sc = C.scia(lung=1.6, larg=0.3)
    sc.matrix_basis = R(x=90 - ELEV)     # i nastri di fronte alla camera
    px = camera_griglia(PPU_VITI, punti_mesh([sc]), margine_px=2)
    renderizza("scia", px, (0, 0, 0))


# ---------------------------------------------------------------------------
# SCATOLETTE: corpo per colore + coperchio in 6 pose (il corpo fa da «holdout»)
# ---------------------------------------------------------------------------
ANGOLI_COPERCHIO = [-165, -80, 0, -14]     # aperta, a metà, clac (chiusa), rimbalzo
SEQ_CHIUSURA = [0, 1, 2, 3, 2]


def g_scatolette():
    for k in [k for k in META if k.startswith(("coperchio-", "scatoletta-"))]:
        del META[k]
    for col in C.COLORI_VITI:
        nuova_scena()
        luci()
        ob = C.scatoletta(col, aperta=True)
        cop = ob.children[0]
        piano_ombra("ombra", lato=4)
        # ingombro comune di corpo e coperchio in tutte le pose
        pts = []
        for a in ANGOLI_COPERCHIO:
            cop.rotation_euler.x = math.radians(a)
            pts += punti_mesh([ob, cop])
        pts += [p + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in list(pts)]
        punti = {"posto-%d" % (i + 1): (0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), 0.5)
                 for i, a in enumerate((90, 210, 330))}
        punti["bocca"] = (0, 0, 0.5)
        # corpo senza coperchio (con l'ombra sul banco)
        cop.rotation_euler.x = math.radians(-165)
        vedi(cop, camera=False)
        px = camera_griglia(PPU_SCATOLETTE, pts, margine_px=10)
        renderizza("scatoletta-%s" % col, px, (0, 0, 0), punti, extra={"ombra": True})
        # il coperchio, pose per pose: il corpo davanti lo taglia (holdout)
        ob.is_holdout = True
        bpy.data.objects["ombra"].hide_render = True
        vedi(cop)
        for i, a in enumerate(ANGOLI_COPERCHIO):
            cop.rotation_euler.x = math.radians(a)
            renderizza("coperchio-%s-%d" % (col, i), px, (0, 0, 0))


# ---------------------------------------------------------------------------
# CASSETTO di riserva: a pezzi da ripetere (sinistra + N-1 scomparti + destra)
# ---------------------------------------------------------------------------
def cassetto_pezzi(n=3):
    """Il cassetto di costruisci.py con n scomparti, centrato sullo scomparto di mezzo,
    in due oggetti: il vassoio e la sponda davanti (che copre le viti coricate)."""
    br = legno("legno")
    sc = legno(C.mescola("legno", "#7A4A20", 0.25))
    P, H, s = 0.8, 0.3, 0.08
    passo = PASSO_CASSETTO
    L = n * passo + s
    fondo, fronte = Pezzi(), Pezzi()
    fondo.add(scatola(L, P, s), sc)
    fronte.add(scatola(L, s, H), br, T(0, -P / 2 + s / 2, 0))
    fondo.add(scatola(L, s, H), br, T(0, P / 2 - s / 2, 0))
    fondo.add(scatola(s, P, H), br, T(-L / 2 + s / 2, 0, 0))
    fondo.add(scatola(s, P, H), br, T(L / 2 - s / 2, 0, 0))
    for i in range(1, n):
        fondo.add(scatola(0.05, P - 2 * s, H * 0.85), br, T(-L / 2 + s / 2 + passo * i, 0, 0))
    a = fondo.oggetto("cassetto")
    b = fronte.oggetto("cassetto-fronte")
    C.smussa(a, 0.012, 40)
    C.smussa(b, 0.012, 40)
    ott = metallo("sole")
    mn = Pezzi()
    for xx in (-0.35, 0.35):
        mn.add(cilindro(0.04, 0.14, 6), ott, T(xx, -P / 2, H * 0.55) @ R(x=90))
    mn.add(C.tornio_z([(0.045, 0), (0.045, 0.8)], 6), ott, T(-0.4, -P / 2 - 0.14, H * 0.55) @ R(y=90))
    m = mn.oggetto("maniglia")
    luce = Pezzi().add(scatola(passo - 0.12, P - 2 * s - 0.06, 0.012),
                       mat("corallo", 0.5, emis=2.5)).oggetto("luce")
    luce.location = (0, 0, s)
    return a, b, m, luce, L


def g_cassetto():
    nuova_scena()
    luci()
    a, b, m, luce, L = cassetto_pezzi(3)
    piano_ombra("ombra", lato=8)
    pts = punti_mesh([a, b, m])
    pts += [Vector((p.x, p.y, 0)) + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in pts]
    # colonne dei centri degli scomparti (sono su pixel interi: lo scomparto è di 100 px)
    centri = {"centro-%d" % i: Vector(((i - 1) * PASSO_CASSETTO, 0, 0.08)) for i in range(3)}
    for o in (m, luce):
        o.hide_render = True
    px = camera_griglia(PPU_CASSETTO, pts, margine_px=6)
    vedi(b, camera=False)
    renderizza("cassetto-vassoio", px, (0, 0, 0), centri, extra={"pezzi": True, "ombra": True})
    bpy.data.objects["ombra"].hide_render = True
    vedi(b)
    vedi(a, camera=False)
    renderizza("cassetto-fronte", px, (0, 0, 0), centri, extra={"pezzi": True})
    vedi(b, camera=False)
    vedi(m)
    renderizza("cassetto-maniglia", px, (0, 0, 0), extra={"pezzi": True, "fronte": px((0, -0.4, 0.3))})
    m.hide_render = True
    vedi(luce)
    renderizza("cassetto-luce", px, (0, 0, 0), extra={"pezzi": True})


# ---------------------------------------------------------------------------
# ATTREZZI: lampada (e cono di luce), cacciavite, orologio con le lancette,
# mensola, trucioli
# ---------------------------------------------------------------------------
def g_attrezzi():
    # lampada (girata come in scena.png) e il suo cono di luce, stessa ancora
    nuova_scena()
    luci()
    lp = C.lampada(cono_luce=True)
    lp.rotation_euler.z = math.radians(-24)
    cono = lp.children[0]
    piano_ombra("ombra", lato=10)
    bpy.context.view_layer.update()
    testa = lp.matrix_world @ Vector(lp["testa_lampada"])
    pts = punti_mesh([lp, cono])
    pts += [Vector((p.x, p.y, 0)) + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in punti_mesh([lp])]
    px = camera_griglia(PPU_ATTREZZI, pts, margine_px=12)
    vedi(cono, camera=False, resto=False)
    renderizza("lampada", px, (0, 0, 0), {"testa": testa}, extra={"ombra": True})
    bpy.data.objects["ombra"].hide_render = True
    vedi(lp, camera=False)
    vedi(cono)
    renderizza("lampada-cono", px, (0, 0, 0))

    # cacciavite coricato sul banco, e in piedi con la punta in giù (ancora: la punta)
    for nome, M in (("cacciavite", R(z=205)), ("cacciavite-su", R(y=90 + 10))):
        nuova_scena()
        luci()
        cv = C.cacciavite()
        cv.matrix_basis = M
        bpy.context.view_layer.update()
        pts = punti_mesh([cv])
        if nome == "cacciavite":
            piano_ombra("ombra", lato=6)
            anc = Vector(((max(p.x for p in pts) + min(p.x for p in pts)) / 2,
                          (max(p.y for p in pts) + min(p.y for p in pts)) / 2, 0))
            pts += [Vector((p.x, p.y, 0)) + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in pts]
            px = camera_griglia(PPU_ATTREZZI, pts)
            renderizza(nome, px, anc, extra={"ombra": True})
        else:
            anc = min(pts, key=lambda p: p.z)
            px = camera_griglia(PPU_ATTREZZI * 0.75, pts)
            renderizza(nome, px, anc)

    # orologio da comodino, girato verso la camera (il quadrante si legge tondo):
    # corpo senza lancette e le due lancette a mezzogiorno, ancorate al perno
    nuova_scena()
    luci()
    oc = C.orologio_comodino()
    oc.rotation_euler.x = math.radians(-ELEV)
    lanc = [c for c in oc.children if c.name.startswith("lancetta")]
    prof = 0.32
    for lo in lanc:
        lo.matrix_basis = C.orienta((0, -prof / 2 - 0.015 - (0.02 if "min" in lo.name else 0), 0.68),
                                    (0, -1, 0), (0, 0, 1))
    bpy.context.view_layer.update()
    perno = oc.matrix_world @ Vector((0, -prof / 2, 0.68))
    pts = punti_mesh([oc] + lanc)
    px = camera_griglia(PPU_OROLOGIO, pts)
    for lo in lanc:
        vedi(lo, camera=False)
    renderizza("orologio", px, perno, {"base": oc.matrix_world @ Vector((0, 0, 0))})
    for lo in lanc:
        for x in lanc:
            vedi(x, camera=(x is lo))
        vedi(oc, camera=False)
        renderizza(lo.name, px, perno)

    # mensola per la collezione (ancora: il centro del bordo davanti, sul piano)
    nuova_scena()
    luci()
    ms = C.mensola(7.0)
    bpy.context.view_layer.update()
    pts = punti_mesh([ms])
    zt = max(p.z for p in pts)
    ytop = min(p.y for p in pts)
    px = camera_griglia(PPU_BANCO * 0.82, pts)
    renderizza("mensola", px, (0, ytop, zt), {"piano": (0, ytop + 0.45, zt), "sx": (-3.4, ytop + 0.45, zt),
                                              "dx": (3.4, ytop + 0.45, zt)})

    # trucioli (tre ricci diversi)
    for i in range(3):
        nuova_scena()
        luci()
        pz = Pezzi()
        C.truciolo(pz, random.Random(10 + i), T(0, 0, 0) @ R(z=40 + 70 * i))
        t = pz.oggetto("truciolo")
        piano_ombra("ombra", lato=1.5)
        pts = punti_mesh([t])
        pts += [Vector((p.x, p.y, 0)) + SOLE_DIR * (p.z / -SOLE_DIR.z) for p in pts]
        px = camera_griglia(PPU_BANCO * 1.3, pts)
        renderizza("truciolo-%d" % i, px, (0, 0, 0), extra={"ombra": True})


# ---------------------------------------------------------------------------
# SFONDI: il banco da falegname, verticale 360x640 e orizzontale 640x360
# ---------------------------------------------------------------------------
def g_sfondi():
    for verso, (W, H) in (("v", (360, 640)), ("o", (640, 360))):
        nuova_scena(CAMPIONI_SFONDI)
        sc = bpy.context.scene
        sc.render.film_transparent = False
        C.mondo("#3A2F3F", 0.35)
        largo = 1.0 if verso == "v" else 1.18
        # muro di perline verticali (due tinte appena diverse) e uno zoccolo più scuro
        mz = Pezzi()
        for i in range(-22, 23):
            mz.add(scatola(0.86, 0.3, 24), legno("#5B4A63" if i % 2 else "#564660"), T(i * 0.9, 3.4, -8))
            mz.add(scatola(0.05, 0.3, 24), legno("#3E3247"), T(i * 0.9 + 0.45, 3.38, -8))
        mz.add(scatola(46, 0.4, 1.2), legno("#46384F"), T(0, 3.3, -0.2))
        mz.oggetto("muro")
        pav = Pezzi().add(scatola(50, 50, 0.1), legno("#4A3B45")).oggetto("pavimento")
        pav.location = (0, 0, -3.1)
        bc = C.banco()
        bc.scale = (largo, 1, 1)
        bc.location = (0, -0.95, -3.0)            # piano a z = 0, come in scena.png
        # luce: la lampada (che nel gioco è uno sprite) accesa a sinistra, calda; riempimento freddo
        xl = -3.0 if verso == "v" else -5.2
        lp = C.lampada(cono_luce=False)
        lp.location = (xl, 1.7, 0)
        lp.rotation_euler.z = math.radians(-24)
        bpy.context.view_layer.update()
        pos_l = lp.matrix_world @ Vector(lp["testa_lampada"])
        lp.hide_render = True
        C.luce("Lampada", "SPOT", 900, "#FFD9A0", pos=tuple(pos_l + Vector((0, 0, -0.35))), dim=0.6,
               angolo=110, bersaglio=(xl + 4.0, -0.6, 0))
        C.luce("Calda", "AREA", 900, "#FFD9A0", pos=(-7, -4, 8), dim=6, bersaglio=(0.5, -0.5, 0.5))
        C.luce("Riempimento", "AREA", 350, "#C8D4FF", pos=(8, -8, 5), dim=8, bersaglio=(0, 0, 0.5))
        C.luce("Controluce", "AREA", 300, "#FFE6C8", pos=(1, 6, 7), dim=6, bersaglio=(0, 0, 1))
        rx, ry = W * RENDER, H * RENDER
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        s = 1.0 / (PPU_BANCO * RENDER)
        # inquadratura: in verticale il bordo davanti del banco a 40 px dal fondo e il
        # muro sopra; in orizzontale il bordo davanti a 24 px dal fondo
        bordo = Vector((0, -0.95 - 3.0, 0))        # spigolo davanti del piano
        dal_fondo = 40 if verso == "v" else 24
        vc = bordo.dot(ALTO) + (ry / 2 - dal_fondo * RENDER) * s
        cd = bpy.data.cameras.new("CamSfondo")
        cd.type = "ORTHO"
        cd.ortho_scale = max(rx, ry) * s
        cam = bpy.data.objects.new("CamSfondo", cd)
        sc.collection.objects.link(cam)
        cam.location = ALTO * vc + AVANTI * -40
        cam.rotation_euler = (math.radians(90 - ELEV), 0, 0)
        sc.camera = cam
        bpy.context.view_layer.update()

        def px(p):
            q = world_to_camera_view(sc, cam, Vector(p))
            return [round(q.x * rx, 1), round((1 - q.y) * ry, 1)]
        if verso == "v":
            punti = {"giocattolo": (0.0, 1.2, 0), "scatolette": (0, -2.7, 0), "cassetto": (0, -3.55, 0),
                     "lampada": (xl, 1.7, 0), "orologio": (2.3, 1.9, 0), "mensola": (0, 3.2, 4.5),
                     "bordo": (0, -3.95, 0)}
        else:
            punti = {"giocattolo": (-1.4, 0.0, 0), "scatolette": (3.3, -0.6, 0), "cassetto": (3.3, -2.6, 0),
                     "lampada": (xl, 1.7, 0), "orologio": (-4.4, -2.2, 0), "mensola": (0, 3.2, 1.0),
                     "bordo": (0, -3.95, 0)}
        sc.render.filepath = os.path.join(USCITA, "sfondo-%s.png" % verso)
        bpy.ops.render.render(write_still=True)
        META["sfondo-" + verso] = {"sfondo": True, "punti": {k: px(p) for k, p in punti.items()},
                                   "ppu": PPU_BANCO}
        print("  sfondo-%s %dx%d" % (verso, rx, ry), flush=True)


GRUPPI = {n: (lambda n=n, f=f: g_giocattolo(n, f)) for n, f in GIOCHI}
GRUPPI.update({"viti": g_viti, "scatolette": g_scatolette, "cassetto": g_cassetto,
               "attrezzi": g_attrezzi, "sfondi": g_sfondi})


def principale():
    os.makedirs(USCITA, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C._MAT.clear()
    mp = os.path.join(USCITA, "meta.json")
    if os.path.exists(mp):
        META.update(json.load(open(mp)))
    scelta = sys.argv[1:] or ["giocattoli", "viti", "scatolette", "cassetto", "attrezzi", "sfondi"]
    gruppi = []
    for a in scelta:
        if a == "giocattoli":
            gruppi += [n for n, _ in GIOCHI]
        elif a in GRUPPI:
            gruppi.append(a)
        else:
            sys.exit("gruppo sconosciuto: %s (scegli fra giocattoli, %s)" % (a, ", ".join(GRUPPI)))
    for g in gruppi:
        print("==", g, flush=True)
        GRUPPI[g]()
        json.dump(META, open(mp, "w"), indent=1, sort_keys=True)
    print("fatto: %d immagini in %s" % (len(META), USCITA))


if __name__ == "__main__":
    principale()
