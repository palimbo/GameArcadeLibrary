# -*- coding: utf-8 -*-
"""
Rimbalzello sul Lago - modelli 3D low-poly costruiti in modo procedurale.

Uso (Blender come modulo Python):
    python costruisci.py

Lo script parte da una scena vuota, costruisce tutti i modelli (sassi,
schizzo, anatra, barchetta, ninfea, anello, pesce, pontile, canneto, pino,
riva, colline, acqua, cielo e le varianti «lava»), li esporta in .glb
(in metri reali, con le animazioni come tracce NLA) e fa due render:
  - modelli.png  1080x1080, tutti i modelli affiancati con luce a tre punti;
  - scena.png    720x1280, la scena di gioco come la vede il giocatore.

Stile: poligoni sfaccettati, flat shading, nessuna texture, un colore pieno
per faccia (palette comune «Tramonto low-poly»).
"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix, Euler

CARTELLA = os.path.dirname(os.path.abspath(__file__))
CAMPIONI = int(os.environ.get("CAMPIONI", "48"))
# per le prove: USCITA=<cartella> scrive render e .glb altrove
USCITA = os.environ.get("USCITA", CARTELLA)
TAU = math.tau

# ---------------------------------------------------------------------------
# Palette «Tramonto low-poly» (+ poche tinte di servizio citate nella scheda)
# ---------------------------------------------------------------------------
PAL = {
    "crema": "#FFF4E0", "corallo": "#FF6F59", "sole": "#FFC93C",
    "salvia": "#7BC67E", "turchese": "#2EC4B6", "notte": "#1F3A5F",
    "viola": "#6C4AB6", "legno": "#B07A4A", "pietra": "#8C8C99",
    "ombra": "#2B2D42",
    # tinte della scheda del gioco
    "venatura": "#C9C9D3", "becco": "#FF9F1C", "piega": "#E8D8BC",
    "rosa": "#FFB5C2", "palo": "#7A5230", "canna": "#4E8F55",
    "viola2": "#8E6CC9", "viola3": "#B49BE0",
}


def lineare(c):
    """Da sRGB (0-255) a lineare, perché i colori a schermo siano i #hex."""
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(h):
    h = PAL.get(h, h)
    return tuple(lineare(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def mescola(h1, h2, t):
    """Colore esadecimale a metà strada fra due colori (in sRGB)."""
    a = [int(PAL.get(h1, h1)[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(PAL.get(h2, h2)[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02X" % round(x + (y - x) * t) for x, y in zip(a, b))


_MAT = {}


def mat(colore, rug=0.8, met=0.0, alfa=1.0, emis=0.0, nome=None, spec=0.5):
    """Materiale Principled a colore pieno (riusato se già creato)."""
    hexc = PAL.get(colore, colore)
    chiave = (hexc, rug, met, alfa, emis, spec)
    if chiave in _MAT:
        return _MAT[chiave]
    m = bpy.data.materials.new(nome or ("%s_%s" % (colore, hexc[1:])).replace("#", ""))
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    col = (*rgb(hexc), 1.0)
    if emis > 0:
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emis
    else:
        bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Metallic"].default_value = met
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if alfa < 1.0:
        bsdf.inputs["Alpha"].default_value = alfa
    m.diffuse_color = (*rgb(hexc), alfa)
    m.use_backface_culling = False
    _MAT[chiave] = m
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: si sommano "pezzi" (vertici, facce, materiale)
# ---------------------------------------------------------------------------
class Pezzi:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, geo, materiale, M=None):
        v, f = geo[0], geo[1]
        if M is not None:
            v = [M @ Vector(p) for p in v]
        o = len(self.v)
        self.v += [tuple(p) for p in v]
        mats = materiale if isinstance(materiale, list) else [materiale] * len(f)
        for faccia, mm in zip(f, mats):
            self.f.append([i + o for i in faccia])
            self.m.append(mm)
        return self

    def oggetto(self, nome, ricalcola=True):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        elenco = []
        for mm in self.m:
            if mm not in elenco:
                elenco.append(mm)
        for mm in elenco:
            me.materials.append(mm)
        me.polygons.foreach_set("material_index", [elenco.index(mm) for mm in self.m])
        if ricalcola:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        me.update()
        ob = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# --------------------------- forme di base ---------------------------------
def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


def S(x=1, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))


def tornio_x(profilo, lati, sy=1.0, sz=1.0, fase=0.0):
    """Solido di rotazione attorno all'asse X. profilo = [(x, raggio, z_centro)]."""
    v, anelli, f = [], [], []
    for x, r, zc in profilo:
        if r <= 1e-9:
            anelli.append([len(v)])
            v.append((x, 0.0, zc))
        else:
            idx = []
            for j in range(lati):
                a = TAU * j / lati + fase
                idx.append(len(v))
                v.append((x, r * sy * math.cos(a), zc + r * sz * math.sin(a)))
            anelli.append(idx)
    for a, b in zip(anelli, anelli[1:]):
        if len(a) == 1:
            f += [(a[0], b[j], b[(j + 1) % lati]) for j in range(lati)]
        elif len(b) == 1:
            f += [(a[j], a[(j + 1) % lati], b[0]) for j in range(lati)]
        else:
            f += [(a[j], a[(j + 1) % lati], b[(j + 1) % lati], b[j]) for j in range(lati)]
    if len(anelli[0]) > 1:
        f.append(tuple(reversed(anelli[0])))
    if len(anelli[-1]) > 1:
        f.append(tuple(anelli[-1]))
    return v, f


def sfera(r, lati=8, anelli=5):
    prof = []
    for i in range(anelli + 1):
        phi = -math.pi / 2 + math.pi * i / anelli
        prof.append((r * math.sin(phi), r * math.cos(phi), 0.0))
    v, f = tornio_x(prof, lati)
    # l'asse del tornio è X: lo giro su Z perché i poli siano in alto e in basso
    v = [(-p[2], p[1], p[0]) for p in v]
    return v, f


def cono(r0, r1, h, lati=6):
    """Tronco di cono lungo Z, da 0 a h."""
    v, f = tornio_x([(0, r0, 0), (h, r1, 0)] if r1 > 0 else [(0, r0, 0), (h, 0, 0)], lati)
    return [(-p[2], p[1], p[0]) for p in v], f


def scatola(sx, sy, sz):
    """Parallelepipedo centrato in x,y con la base a z=0."""
    x, y = sx / 2, sy / 2
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0),
         (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def prisma(poligono, h, tappi=True):
    """Estrude un poligono 2D (x,y) da z=0 a z=h."""
    n = len(poligono)
    v = [(x, y, 0) for x, y in poligono] + [(x, y, h) for x, y in poligono]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if tappi:
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    return v, f


def toro(R0, r0, lati=16, sezione=6):
    v, f = [], []
    for i in range(lati):
        a = TAU * i / lati
        for j in range(sezione):
            b = TAU * j / sezione
            rr = R0 + r0 * math.cos(b)
            v.append((rr * math.cos(a), rr * math.sin(a), r0 * math.sin(b)))
    for i in range(lati):
        for j in range(sezione):
            a0 = i * sezione + j
            a1 = i * sezione + (j + 1) % sezione
            b0 = ((i + 1) % lati) * sezione + j
            b1 = ((i + 1) % lati) * sezione + (j + 1) % sezione
            f.append((a0, b0, b1, a1))
    return v, f


def lente(contorno, h, k=0.62):
    """Sasso piatto: contorno 2D, bordo a metà altezza, cupola sopra e sotto.
    Ordine facce: n quad sopra, n spicchi sopra, n quad sotto, n spicchi sotto."""
    n = len(contorno)
    v = [(x, y, h / 2) for x, y in contorno]
    v += [(x * k, y * k, h * 0.85) for x, y in contorno]
    v += [(x * k, y * k, h * 0.15) for x, y in contorno]
    v += [(0, 0, h), (0, 0, 0)]
    cima, fondo = 3 * n, 3 * n + 1
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [(n + i, n + (i + 1) % n, cima) for i in range(n)]
    f += [((i + 1) % n, i, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)]
    f += [(2 * n + (i + 1) % n, 2 * n + i, fondo) for i in range(n)]
    return v, f


# --------------------------- utilità oggetti --------------------------------
def applica_modificatori(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    vecchia = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    if vecchia.users == 0:
        bpy.data.meshes.remove(vecchia)


def smussa(ob, larghezza, angolo=40):
    md = ob.modifiers.new("Smusso", "BEVEL")
    md.width = larghezza
    md.segments = 1
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angolo)
    applica_modificatori(ob)


def unisci(oggetti, nome):
    a = oggetti[0]
    if len(oggetti) > 1:
        with bpy.context.temp_override(active_object=a, object=a, selected_objects=oggetti,
                                       selected_editable_objects=oggetti):
            bpy.ops.object.join()
    a.name = nome
    a.data.name = nome
    return a


def origine_alla_base(ob, centra=True):
    """Sposta la mesh perché l'origine stia sotto, al centro della base."""
    vs = [v.co for v in ob.data.vertices]
    mx = min(v.x for v in vs), max(v.x for v in vs)
    my = min(v.y for v in vs), max(v.y for v in vs)
    mz = min(v.z for v in vs)
    dx = -(mx[0] + mx[1]) / 2 if centra else 0
    dy = -(my[0] + my[1]) / 2 if centra else 0
    ob.data.transform(T(dx, dy, -mz))
    for c in ob.children:
        c.location += Vector((dx, dy, -mz))


def scala_modello(radice, u):
    """Porta il modello in metri reali (u = metri per unità di gioco)."""
    def giro(o):
        if o.type == "MESH":
            o.data.transform(S(u))
        for c in o.children:
            c.location *= u
            giro(c)
    giro(radice)


def triangoli(radice):
    n = 0
    for o in [radice] + list(radice.children_recursive):
        if o.type == "MESH":
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def svuota_scena():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)


# ---------------------------------------------------------------------------
# MODELLI (tutte le misure in unità di gioco della scheda; u = scala finale)
# ---------------------------------------------------------------------------
def contorno_ellisse(n, a=0.5, b=0.35, fase=0.0):
    return [(a * math.cos(TAU * i / n + fase), b * math.sin(TAU * i / n + fase)) for i in range(n)]


def contorno_cuore(n=16):
    pts = []
    for i in range(n):
        t = TAU * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((y, x))  # la punta del cuore guarda verso -X
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    sx, sy = 0.9 / (max(xs) - min(xs)), 0.85 / (max(ys) - min(ys))
    return [((x - cx) * sx, (y - cy) * sy) for x, y in pts]


def contorno_stella(n=20):
    pts = []
    for i in range(n):
        a = TAU * i / n
        r = 0.30 + 0.20 * ((1 + math.cos(5 * a)) / 2) ** 1.6
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def sasso(variante, u=1.0):
    """Sasso piatto 1 x 0,7 x 0,18 con bordo smussato (Bevel, 1 segmento)."""
    h = 0.18
    p = Pezzi()
    if variante == "liscio":
        # 6 punti di contorno -> 24 facce prima dello smusso
        v, f = lente(contorno_ellisse(6), h)
        p.add((v, f), mat("pietra"))
    elif variante == "cuore":
        v, f = lente(contorno_cuore(16), h)
        p.add((v, f), mat("corallo"))
    elif variante == "stella":
        v, f = lente(contorno_stella(20), h, k=0.55)
        p.add((v, f), mat("turchese"))
    else:  # dorato
        n = 8
        v, f = lente(contorno_ellisse(n), h)
        cols = [mat("sole", rug=0.35, met=0.35)] * len(f)
        for i in (n + 2, n + 3, 2):   # riflesso crema su due spicchi e un quad
            cols[i] = mat("crema", rug=0.3, emis=0.25)
        p.add((v, f), cols)
    ob = p.oggetto("sasso-" + variante)
    smussa(ob, 0.022, 35)
    if variante == "liscio":
        # venatura chiara: una striscia di quad appoggiata sulla cupola
        q = Pezzi()
        pts = []
        for i in range(7):
            t = -0.32 + 0.64 * i / 6
            x, y = t, 0.10 * math.sin(t * 5) - 0.05
            rn = math.hypot(x / 0.5, y / 0.35)
            if rn < 0.62:
                z = h - (h * 0.15) * rn / 0.62
            else:
                z = h * 0.85 - (h * 0.35) * (rn - 0.62) / 0.38
            pts.append((x, y, z + 0.012))
        vv, ff = [], []
        for i, (x, y, z) in enumerate(pts):
            vv += [(x, y - 0.022, z), (x, y + 0.022, z)]
            if i:
                ff.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        q.add((vv, ff), mat("venatura"))
        vena = q.oggetto("venatura")
        ob = unisci([ob, vena], "sasso-liscio")
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def schizzo(u=1.0, alto=1.0):
    """Schizzo d'acqua: corona di lame triangolari e qualche goccia."""
    p = Pezzi()
    random.seed(3)
    n = 9
    for i in range(n):
        a = TAU * i / n + random.uniform(-0.15, 0.15)
        hh = (0.45 + random.uniform(0, 0.25)) * alto
        r0, r1 = 0.22, 0.42 + random.uniform(0, 0.1)
        w = 0.09
        c, s = math.cos(a), math.sin(a)
        # lama: base larga sul pelo dell'acqua, punta in alto e in fuori
        v = [(r0 * c - w * s, r0 * s + w * c, 0), (r0 * c + w * s, r0 * s - w * c, 0),
             (r1 * c, r1 * s, hh), ((r0 + 0.06) * c, (r0 + 0.06) * s, 0.02)]
        f = [(0, 1, 2), (1, 3, 2), (3, 0, 2)]
        p.add((v, f), mat("turchese" if i % 3 == 0 else "crema", rug=0.4))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        r = 0.5 + 0.08 * (i % 2)
        z = (0.55 + 0.15 * (i % 3)) * alto
        p.add(sfera(0.045, 4, 2), mat("crema", rug=0.4),
              T(r * math.cos(a), r * math.sin(a), z))
    # anello di schiuma alla base
    p.add(toro(0.3, 0.04, 12, 4), mat("crema", rug=0.5), T(0, 0, 0.04))
    ob = p.oggetto("schizzo")
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


# angoli delle ali (rotazione attorno all'asse X, cerniera sulla spalla):
# a riposo l'ala è appoggiata sul fianco, aperta sta a 60° sopra l'orizzontale
ALA_RIPOSO, ALA_APERTA = 25, 150


def ala(nome, lato):
    """Ala piatta a goccia con la punta all'indietro. L'origine è la cerniera
    sulla spalla; a rotazione zero l'ala pende verso il basso nel piano XZ."""
    contorno = [(0.14, 0.0), (0.07, -0.15), (-0.09, -0.24), (-0.29, -0.22),
                (-0.44, -0.09), (-0.33, 0.0), (-0.11, 0.035)]
    n = len(contorno)
    sp = 0.045
    # prisma sottile: faccia esterna (y = +sp/2) e interna (y = -sp/2)
    v = [(x, sp / 2, z) for x, z in contorno] + [(x, -sp / 2, z) for x, z in contorno]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    f += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    p = Pezzi().add((v, f), mat("piega"))
    # specchio alare turchese sulla faccia esterna (il "lampo" colorato dell'anatra)
    vs = [(-0.10, sp / 2 + 0.004, -0.10), (-0.26, sp / 2 + 0.004, -0.09),
          (-0.30, sp / 2 + 0.004, -0.14), (-0.12, sp / 2 + 0.004, -0.16)]
    p.add((vs, [(0, 3, 2, 1)]), mat("turchese", 0.6))
    ob = p.oggetto(nome)
    if lato < 0:                      # ala destra: specchiata, faccia esterna verso -Y
        ob.data.transform(S(1, -1, 1))
        ob.data.flip_normals()
    return ob


def anatra(u=1.0, posa="galleggia", testa_col="salvia"):
    """Anatra: corpo a goccia 1 x 0,6 x 0,6, testa sferica di 0,35, becco a cuneo."""
    p = Pezzi()
    prof = [(-0.5, 0.0, 0.50), (-0.40, 0.10, 0.40), (-0.25, 0.22, 0.33), (-0.05, 0.29, 0.30),
            (0.15, 0.30, 0.30), (0.33, 0.25, 0.31), (0.46, 0.13, 0.33), (0.50, 0.0, 0.35)]
    p.add(tornio_x(prof, 8), mat("crema"))
    # collo corto e testa
    p.add(cono(0.10, 0.09, 0.26, 6), mat("crema"), T(0.30, 0, 0.50) @ R(0, 12, 0))
    p.add(sfera(0.175, 8, 6), mat(testa_col), T(0.36, 0, 0.84))
    # becco a cuneo: base sulla testa, spigolo in avanti
    vb = [(0.47, -0.08, 0.86), (0.47, 0.08, 0.86), (0.47, 0.08, 0.76), (0.47, -0.08, 0.76),
          (0.68, -0.05, 0.79), (0.68, 0.05, 0.79)]
    fb = [(0, 3, 2, 1), (0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)]
    p.add((vb, fb), mat("becco"))
    # occhi a punto
    for s in (-1, 1):
        p.add(sfera(0.035, 6, 3), mat("ombra", rug=0.3), T(0.46, 0.115 * s, 0.90))
    corpo = p.oggetto("anatra")
    origine_alla_base(corpo, centra=False)
    alas = []
    for s, nome in ((1, "ala-sinistra"), (-1, "ala-destra")):
        a = ala(nome, s)
        a.parent = corpo
        a.location = (0.10, 0.20 * s, 0.56)
        alas.append(a)
    imposta_posa_anatra(corpo, alas, posa)
    scala_modello(corpo, u)
    return corpo


def imposta_posa_anatra(corpo, alas, posa):
    for a, s in zip(alas, (1, -1)):
        a.rotation_euler = (math.radians(ALA_RIPOSO * s), 0, 0)
        if posa == "starnazza":
            # ali aperte e alzate a 60° sopra l'orizzontale
            a.rotation_euler = (math.radians(ALA_APERTA * s), 0, 0)
    if posa == "tuffo":
        corpo.rotation_euler = (0, math.radians(115), 0)


def barchetta(u=1.0):
    """Barchetta di carta origami: lunga 1,2, alta 0,5, bandierina corallo."""
    K1, K2 = (-0.30, 0, 0), (0.30, 0, 0)
    P1, P2 = (-0.60, 0, 0.24), (0.60, 0, 0.24)
    L1, L2 = (-0.33, 0.20, 0.20), (0.33, 0.20, 0.20)
    R1, R2 = (-0.33, -0.20, 0.20), (0.33, -0.20, 0.20)
    A1, A2 = (-0.36, 0.03, 0.21), (0.36, 0.03, 0.21)
    B1, B2 = (-0.36, -0.03, 0.21), (0.36, -0.03, 0.21)
    TOP = (0, 0, 0.40)
    v = [K1, K2, P1, P2, L1, L2, R1, R2, A1, A2, B1, B2, TOP]
    k1, k2, p1, p2, l1, l2, r1, r2, a1, a2, b1, b2, t = range(13)
    carta, piega = mat("crema", 0.9), mat("piega", 0.9)
    facce = [
        ((k1, k2, l2, l1), carta), ((k2, k1, r1, r2), carta),        # fianchi
        ((k1, l1, p1), piega), ((k1, p1, r1), piega),                 # prua
        ((k2, p2, l2), piega), ((k2, r2, p2), piega),                 # poppa
        ((l1, l2, a2, a1), piega), ((r2, r1, b1, b2), piega),         # coperta
        ((p1, l1, a1), carta), ((p1, b1, r1), carta),
        ((a1, a2, t), carta), ((b2, b1, t), carta),                   # vela centrale
    ]
    p = Pezzi()
    p.add((v, [fc for fc, _ in facce]), [m for _, m in facce])
    # alberino e bandierina
    p.add(scatola(0.018, 0.018, 0.12), mat("palo"), T(0, 0, 0.38))
    p.add(([(0, 0, 0.50), (0, 0, 0.42), (0.13, 0, 0.46)], [(0, 1, 2)]), mat("corallo", 0.7))
    ob = p.oggetto("barchetta", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def ninfea(u=1.0):
    """Ninfea: disco 1,4 con uno spicchio tagliato e fiore a 6 petali."""
    p = Pezzi()
    n, R0, h = 14, 0.7, 0.04
    taglio = math.radians(38)
    pts = [(0.0, 0.0)]
    for i in range(n + 1):
        a = taglio / 2 + (TAU - taglio) * i / n
        rr = R0 * (0.96 + 0.04 * ((i * 7) % 3) / 2)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    v, f = prisma(pts, h)
    cols = [mat("canna")] * len(f)
    cols[-1] = mat("salvia")
    p.add((v, f), cols)
    # nervature: spicchi più scuri appoggiati sul disco
    for i in range(0, n, 2):
        a0 = taglio / 2 + (TAU - taglio) * (i + 0.35) / n
        a1 = taglio / 2 + (TAU - taglio) * (i + 0.65) / n
        tri = [(0, 0, h + 0.004), (0.62 * math.cos(a0), 0.62 * math.sin(a0), h + 0.004),
               (0.62 * math.cos(a1), 0.62 * math.sin(a1), h + 0.004)]
        p.add((tri, [(0, 1, 2)]), mat("canna"))
    # fiore: 6 petali appuntiti inclinati verso l'alto, centro giallo
    fx, fy = -0.12, 0.05
    # un solo giro di 6 petali, come da scheda
    for strato, (k, incl, fase) in enumerate(((1.15, 40, 0),)):
        for i in range(6):
            a = 60 * i + fase
            vp = [(0, 0, 0), (0.13 * k, 0.07 * k, 0.03), (0.30 * k, 0, 0.0), (0.13 * k, -0.07 * k, 0.03),
                  (0.13 * k, 0, -0.03)]
            fp = [(0, 1, 2), (0, 2, 3), (0, 4, 2), (1, 4, 2)]
            fp = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 4, 2), (4, 3, 2)]
            col = mat("rosa")
            p.add((vp, fp[:4] + [(4, 3, 2), (1, 4, 2)]), col,
                  T(fx, fy, h + 0.03 + 0.02 * strato) @ R(0, 0, a) @ R(0, -incl, 0))
    p.add(cono(0.06, 0.05, 0.08, 6), mat("sole"), T(fx, fy, h))
    ob = p.oggetto("ninfea", ricalcola=False)
    origine_alla_base(ob, centra=False)
    scala_modello(ob, u)
    return ob


def anello(u=1.0, R0=0.56, r0=0.045, alfa=0.75, nome="anello", grumi=True):
    """Anello d'acqua: toro di schiuma semitrasparente, appena increspato."""
    v, f = toro(R0, r0, 16, 5)
    random.seed(7)
    v = [(x, y, z + (abs(z) > 0.01) * random.uniform(0, 0.02)) for x, y, z in v]
    p = Pezzi().add((v, f), mat("crema", 0.5, alfa=alfa))
    # piccoli grumi di schiuma sopra il toro
    for i in range(8 if grumi else 0):
        a = TAU * i / 8 + 0.2
        p.add(cono(0.05, 0.0, 0.05, 4), mat("crema", 0.5, alfa=alfa),
              T(R0 * math.cos(a), R0 * math.sin(a), r0 * 0.6))
    ob = p.oggetto(nome, ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def pesce(u=1.0):
    """Pesce saltatore: fuso di 0,8 a 8 facce, dorso blu notte e ventre turchese."""
    prof = [(-0.36, 0.0, 0.0), (-0.28, 0.06, 0.0), (-0.10, 0.13, 0.0), (0.10, 0.14, 0.0),
            (0.28, 0.09, 0.0), (0.40, 0.0, -0.01)]
    v, f = tornio_x(prof, 8, sy=0.75, sz=1.0, fase=TAU / 16)
    cols = []
    for fc in f:
        zc = sum(v[i][2] for i in fc) / len(fc)
        cols.append(mat("notte") if zc > -0.005 else mat("turchese"))
    p = Pezzi().add((v, f), cols)
    # coda a V
    for s in (1, -1):
        vc = [(-0.33, -0.012, 0.0), (-0.33, 0.012, 0.0), (-0.52, 0.0, 0.17 * s), (-0.46, 0.0, 0.03 * s)]
        p.add((vc, [(0, 1, 2), (1, 3, 2), (0, 2, 3), (0, 3, 1)]), mat("notte"))
    # pinna dorsale e pinnette
    p.add(([(-0.05, 0, 0.12), (0.12, 0, 0.13), (-0.10, 0, 0.22)], [(0, 1, 2)]), mat("notte"))
    for s in (1, -1):
        p.add(([(0.12, 0.09 * s, -0.04), (0.02, 0.10 * s, -0.06), (0.0, 0.17 * s, -0.11)], [(0, 1, 2)]),
              mat("turchese"))
        p.add(sfera(0.022, 6, 3), mat("crema", 0.3), T(0.28, 0.065 * s, 0.03))
        p.add(sfera(0.013, 4, 2), mat("ombra", 0.3), T(0.29, 0.08 * s, 0.032))
    ob = p.oggetto("pesce", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def pontile(u=1.0):
    """Pontile: 6 assi 0,3 x 3, 4 pali scuri, traversi, corda arrotolata e bandierina.
    La base dei pali è a z=0, il piano delle assi a z=1 (0,4 restano sott'acqua)."""
    p = Pezzi()
    legno = [mat("legno"), mat("legno", 0.7)]   # stesso colore, lucidità diversa
    for i in range(6):
        x = -0.775 + 0.31 * i
        lun = 3.0 - 0.06 * ((i * 5) % 3)
        p.add(scatola(0.28, lun, 0.07), legno[i % 2], T(x, lun / 2 - 1.5, 0.93) @ R(0, 0, (i % 3 - 1) * 0.6))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.add(cono(0.09, 0.08, 1.25, 6), mat("palo"), T(0.86 * sx, 1.35 * sy, 0))
        # traverso sotto le assi
        p.add(scatola(0.12, 2.9, 0.12), mat("palo"), T(0.80 * sx, 0, 0.80))
    for sy in (-1, 1):
        p.add(scatola(1.72, 0.12, 0.12), mat("palo"), T(0, 1.35 * sy, 0.80))
    # corda arrotolata: tre giri concentrici distesi sull'asse e un giro sopra
    for k, (rr, dz) in enumerate(((0.20, 0.0), (0.135, 0.0), (0.07, 0.0), (0.165, 0.055))):
        p.add(toro(rr, 0.034, 12, 4), mat("piega", 0.95), T(0.42, -0.9, 1.034 + dz))
    # bandierina del vento sul palo anteriore sinistro
    p.add(cono(0.02, 0.02, 0.7, 4), mat("palo"), T(-0.86, 1.35, 1.25))
    p.add(([(0, 0, 0), (0, 0, -0.22), (0.38, 0.05, -0.11)], [(0, 1, 2)]), mat("corallo", 0.7),
          T(-0.86, 1.35, 1.93))
    ob = p.oggetto("pontile")
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def canneto(u=1.0, seme=5):
    """Ciuffo di canne: coni sottili in due verdi e qualche pannocchia."""
    random.seed(seme)
    p = Pezzi()
    for i in range(11):
        a = random.uniform(0, TAU)
        r = random.uniform(0, 0.35)
        h = random.uniform(0.9, 1.7)
        incl = random.uniform(-14, 14)
        M = T(r * math.cos(a), r * math.sin(a), 0) @ R(incl, random.uniform(-14, 14), 0)
        p.add(cono(0.045, 0.0, h, 4), mat("salvia" if i % 2 else "canna"), M)
        if i % 3 == 0:
            p.add(cono(0.05, 0.05, 0.22, 5), mat("palo"), M @ T(0, 0, h * 0.62))
    # foglie larghe alla base
    for i in range(5):
        a = TAU * i / 5
        p.add(([(0.05 * math.cos(a + 1.5), 0.05 * math.sin(a + 1.5), 0),
                (0.05 * math.cos(a - 1.5), 0.05 * math.sin(a - 1.5), 0),
                (0.55 * math.cos(a), 0.55 * math.sin(a), 0.45)], [(0, 1, 2)]), mat("canna"))
    ob = p.oggetto("canneto", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def pino(u=1.0):
    """Pino conico: tronco e tre coni blu notte."""
    p = Pezzi()
    p.add(cono(0.16, 0.12, 0.9, 6), mat("palo"))
    for i, (r, z, h) in enumerate(((1.1, 0.6, 1.7), (0.85, 1.5, 1.5), (0.6, 2.3, 1.4))):
        p.add(cono(r, 0.0, h, 7), mat("notte"), T(0, 0, z) @ R(0, 0, 20 * i))
    ob = p.oggetto("pino")
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def riva(u=1.0, larghezza=44.0, prof=5.0):
    """Sponda erbosa sfaccettata: striscia di terra che sale dall'acqua."""
    random.seed(11)
    nx, ny = 22, 4
    v, f, cols = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -larghezza / 2 + larghezza * i / nx
            y = prof * j / ny
            z = (0.9 * (j / ny) ** 0.8) + (random.uniform(-0.12, 0.18) if 0 < j else -0.15)
            v.append((x + (random.uniform(-0.4, 0.4) if 0 < i < nx else 0), y, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c, d = a + 1, a + nx + 2, a + nx + 1
            f += [(a, b, c), (a, c, d)]
            cols += [mat("canna") if (i + j) % 3 else mat("salvia", 0.95), mat("salvia") if j else mat("legno")]
    # fronte che scende sotto il pelo dell'acqua
    for i in range(nx):
        a, b = i, i + 1
        n0 = len(v)
        v += [(v[a][0], v[a][1], -0.4), (v[b][0], v[b][1], -0.4)]
        f.append((n0, n0 + 1, b, a))
        cols.append(mat("legno"))
    ob = Pezzi().add((v, f), cols).oggetto("riva", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def colline(u=1.0, lava=False):
    """Tre strati di colline in silhouette, dal viola scuro (vicino) al lilla (lontano)."""
    random.seed(21)
    p = Pezzi()
    strati = [("viola3", 6.0, 16.0), ("viola2", 4.2, 9.0), ("viola", 2.6, 2.0)]
    if lava:
        strati = [(mescola("ombra", "corallo", 0.22), 6.0, 16.0), (mescola("ombra", "corallo", 0.11), 4.2, 9.0),
                  ("ombra", 2.6, 2.0)]
    for col, hmax, y in strati:
        n = 12
        pts = []
        for i in range(n + 1):
            x = -36 + 72 * i / n + (random.uniform(-2, 2) if 0 < i < n else 0)
            z = hmax * (0.45 + 0.55 * random.random()) if i % 2 else hmax * random.uniform(0.25, 0.5)
            pts.append((x, z))
        v, f, cols = [], [], []
        for i in range(n):
            (x0, z0), (x1, z1) = pts[i], pts[i + 1]
            o = len(v)
            # faccia frontale e faccia arretrata in cima: due toni per lo sfaccettato
            v += [(x0, 0, 0), (x1, 0, 0), (x1, 0, z1 * 0.55), (x0, 0, z0 * 0.55),
                  (x1, 2.5, z1), (x0, 2.5, z0)]
            f += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 4, o + 5)]
            chiaro = mescola(PAL.get(col, col), "crema", 0.12)
            cols += [mat(col, 0.95), mat(chiaro if i % 2 else col, 0.95)]
        p.add((v, f), cols, T(0, y, 0))
    ob = p.oggetto("colline-lava" if lava else "colline", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


def acqua(u=1.0, lava=False, larg=40.0, lung=80.0):
    """Piano d'acqua 40 x 80 suddiviso, onde lente con Displace, colore a fasce
    da turchese (vicino) a blu notte (largo), riflesso del sole a triangoli."""
    nx, ny = 16, 32
    v, f, cols = [], [], []
    fasce = 10
    vicino, lontano = ("corallo", "sole") if lava else ("turchese", "notte")
    for j in range(ny + 1):
        for i in range(nx + 1):
            v.append((-larg / 2 + larg * i / nx, lung * j / ny, 0.0))
    for j in range(ny):
        t = min(fasce - 1, int(fasce * j / ny)) / (fasce - 1)
        m = mat(mescola(vicino, lontano, t), rug=0.85, spec=0.15, emis=0.25 if not lava else 0.45)
        for i in range(nx):
            a = j * (nx + 1) + i
            b, c, d = a + 1, a + nx + 2, a + nx + 1
            f += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
            cols += [m, m]
    ob = Pezzi().add((v, f), cols).oggetto("acqua-lava" if lava else "acqua", ricalcola=False)
    # onde lente: modificatore Displace con una texture a nuvole
    tex = bpy.data.textures.get("OndeLente") or bpy.data.textures.new("OndeLente", "CLOUDS")
    tex.noise_scale = 3.0
    md = ob.modifiers.new("Onde", "DISPLACE")
    md.texture = tex
    md.direction = "Z"
    md.strength = 0.6
    md.mid_level = 0.5
    applica_modificatori(ob)
    # riflesso del sole: striscia di triangoli crema che si allarga verso chi guarda
    q = Pezzi()
    random.seed(4)
    # la striscia va dal sole (in alto a sinistra) verso chi guarda dal pontile
    riflesso = mat("crema", 0.3, emis=0.8)
    n = 14
    for k in range(n):
        t = k / (n - 1)
        y = 78 - 54 * t ** 0.85
        x = -9.0 + 5.5 * t + random.uniform(-0.25, 0.25)
        w = 0.35 + 0.35 * t
        lun = 0.9 + 0.8 * t
        q.add(([(x - w, y, 0.22), (x + w, y, 0.22), (x + random.uniform(-0.2, 0.2), y - lun, 0.22)],
               [(0, 1, 2)]), riflesso)
    rif = q.oggetto("riflesso", ricalcola=False)
    ob = unisci([ob, rif], ob.name)
    # origine al centro del lato vicino, a livello medio dell'acqua (z=0)
    ob.data.transform(T(0, 0, 0))
    scala_modello(ob, u)
    return ob


def cielo(u=1.0, larg=110.0, alto=42.0):
    """Fondale del cielo a bande (giallo sole -> corallo -> viola) e sole a 12 lati."""
    p = Pezzi()
    tappe = ["sole", "corallo", "viola"]
    bande = 9
    for b in range(bande):
        t = b / (bande - 1)
        col = mescola(tappe[0], tappe[1], t * 2) if t < 0.5 else mescola(tappe[1], tappe[2], (t - 0.5) * 2)
        z0, z1 = alto * b / bande, alto * (b + 1) / bande
        # bordo superiore leggermente a zig-zag per un effetto "a triangoli"
        nx = 10
        v = [(-larg / 2 + larg * i / nx, 0, z0) for i in range(nx + 1)]
        v += [(-larg / 2 + larg * i / nx, 0, z1 + (0.6 if i % 2 and b < bande - 1 else 0)) for i in range(nx + 1)]
        f = [(i, i + 1, nx + 2 + i, nx + 1 + i) for i in range(nx)]
        p.add((v, f), mat(col, 1.0, emis=1.0), T(0, 0.05 * b, 0))
    # sole a 12 lati e alone
    sx, sz = -16.0, 11.0
    n = 12
    vs = [(0, 0, 0)] + [(3.2 * math.cos(TAU * i / n), 0, 3.2 * math.sin(TAU * i / n)) for i in range(n)]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    p.add((vs, fs), mat("crema", 1.0, emis=1.6), T(sx, -1.0, sz))
    va = [(4.3 * math.cos(TAU * (i + 0.5) / n), 0, 4.3 * math.sin(TAU * (i + 0.5) / n)) for i in range(n)]
    va = [(0, 0, 0)] + va
    p.add((va, fs), mat("sole", 1.0, emis=1.5), T(sx, -0.6, sz))
    ob = p.oggetto("cielo", ricalcola=False)
    origine_alla_base(ob)
    scala_modello(ob, u)
    return ob


# ---------------------------------------------------------------------------
# Animazioni (tracce NLA, una per gesto: il glTF le esporta per nome)
# ---------------------------------------------------------------------------
def anima(ob, nome, chiavi):
    """chiavi = [(fotogramma, {proprietà: valore})]."""
    ad = ob.animation_data_create()
    ad.action = None
    riposo = {k: tuple(getattr(ob, k)) for _, d in chiavi for k in d}
    for fr, d in chiavi:
        for k, val in d.items():
            setattr(ob, k, val)
            ob.keyframe_insert(k, frame=fr)
    az = ad.action
    az.name = "%s-%s" % (ob.name, nome)
    traccia = ad.nla_tracks.new()
    traccia.name = nome
    striscia = traccia.strips.new(nome, int(chiavi[0][0]), az)
    striscia.extrapolation = "NOTHING"   # fuori dal gesto resta la posa di riposo
    try:
        if ad.action_slot is not None:
            striscia.action_slot = ad.action_slot
    except Exception:
        pass
    ad.action = None
    for k, val in riposo.items():
        setattr(ob, k, val)


def rad(*g):
    return tuple(math.radians(x) for x in g)


def anima_sasso(ob):
    # in volo: un giro sul proprio asse in 8 fotogrammi
    anima(ob, "volo", [(1 + i, {"rotation_euler": rad(0, 0, 45 * i)}) for i in range(9)])
    anima(ob, "riposo", [(1, {"rotation_euler": rad(10, 0, 0)}), (2, {"rotation_euler": rad(10, 0, 0)})])
    anima(ob, "impatto", [(1, {"rotation_euler": rad(0, -20, 0)}), (2, {"rotation_euler": rad(0, -20, 0)})])


def anima_anatra(corpo):
    alas = sorted(corpo.children, key=lambda o: o.name)  # ala-destra, ala-sinistra
    oscill = [(1 + i, {"rotation_euler": rad(5 * math.sin(TAU * i / 16), 0, 0)}) for i in range(17)]
    anima(corpo, "galleggia", oscill)
    anima(corpo, "starnazza", [(1, {"location": (0, 0, 0)}), (4, {"location": (0, 0, 0.12 * corpo["u"])}),
                               (8, {"location": (0, 0, 0)}), (12, {"location": (0, 0, 0.08 * corpo["u"])}),
                               (16, {"location": (0, 0, 0)})])
    for a in alas:
        s = 1 if "sinistra" in a.name else -1
        r0, ap = ALA_RIPOSO * s, ALA_APERTA * s
        anima(a, "starnazza", [(1, {"rotation_euler": rad(r0, 0, 0)}), (4, {"rotation_euler": rad(ap, 0, 0)}),
                               (6, {"rotation_euler": rad(ap - 40 * s, 0, 0)}), (8, {"rotation_euler": rad(ap, 0, 0)}),
                               (12, {"rotation_euler": rad(ap - 30 * s, 0, 0)}), (16, {"rotation_euler": rad(r0, 0, 0)})])
    anima(corpo, "tuffo", [(1, {"rotation_euler": rad(0, 0, 0), "location": (0, 0, 0)}),
                           (8, {"rotation_euler": rad(0, 115, 0), "location": (0, 0, 0.05 * corpo["u"])}),
                           (16, {"rotation_euler": rad(0, 115, 0), "location": (0, 0, -0.25 * corpo["u"])})])


def anima_barchetta(ob):
    anima(ob, "dondola", [(1 + i, {"rotation_euler": rad(6 * math.sin(TAU * i / 24), 3 * math.cos(TAU * i / 24), 0)})
                          for i in range(25)])
    anima(ob, "inclina", [(1, {"rotation_euler": rad(0, 0, 0)}), (5, {"rotation_euler": rad(15, 0, 0)}),
                          (12, {"rotation_euler": rad(0, 0, 0)})])


def anima_ninfea(ob, u):
    zs = [0, -0.06, -0.1, -0.07, 0, 0.03, 0.01, 0]
    anima(ob, "tocco", [(1 + 2 * i, {"location": (0, 0, z * u)}) for i, z in enumerate(zs)])


def anima_anello(ob):
    anima(ob, "pulsa", [(1, {"scale": (1, 1, 1)}), (9, {"scale": (1.1, 1.1, 1.1)}), (17, {"scale": (1, 1, 1)})])


def anima_pesce(ob, u):
    ch = []
    for i in range(13):
        t = i / 12
        ch.append((1 + i, {"location": ((-0.8 + 1.6 * t) * u, 0, (4 * t * (1 - t) * 1.0 - 0.15) * u),
                           "rotation_euler": rad(0, -55 + 110 * t, 0)}))
    anima(ob, "salto", ch)


# ---------------------------------------------------------------------------
# Esportazione glTF
# ---------------------------------------------------------------------------
def esporta(radice, nome, animato=False):
    bpy.context.scene.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    tutti = [radice] + list(radice.children_recursive)
    for o in tutti:
        o.select_set(True)
    bpy.context.view_layer.objects.active = radice
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=percorso, export_format="GLB", use_selection=True, export_apply=True,
        export_yup=True, export_animations=animato,
        export_animation_mode="NLA_TRACKS", export_optimize_animation_keep_anim_object=True,
        export_cameras=False, export_lights=False,
        export_materials="EXPORT")
    print("  %-16s %5d triangoli  -> %s" % (nome, triangoli(radice), os.path.basename(percorso)))


# metri reali per unità di gioco (le misure della scheda sono proporzioni di gioco)
SCALA_REALE = {
    "sasso": 0.12,      # sasso di 12 cm
    "schizzo": 0.5,
    "anatra": 0.4,      # anatra di 40 cm
    "barchetta": 0.3,   # barchetta di 36 cm
    "ninfea": 0.4,      # foglia di 56 cm
    "anello": 0.6,      # cerchio di schiuma di 72 cm
    "pesce": 0.45,      # pesce di 36 cm
    "ambiente": 1.0,    # pontile, canne, pini, riva, colline, acqua, cielo: già in metri
}


def esporta_tutto():
    print("Esportazione dei modelli .glb")
    for var in ("liscio", "cuore", "stella", "dorato"):
        ob = sasso(var, SCALA_REALE["sasso"])
        anima_sasso(ob)
        esporta(ob, "sasso-" + var, True)
    esporta(schizzo(SCALA_REALE["schizzo"]), "schizzo")
    u = SCALA_REALE["anatra"]
    ob = anatra(u)
    ob["u"] = u
    anima_anatra(ob)
    del ob["u"]
    esporta(ob, "anatra", True)
    ob = barchetta(SCALA_REALE["barchetta"])
    anima_barchetta(ob)
    esporta(ob, "barchetta", True)
    u = SCALA_REALE["ninfea"]
    ob = ninfea(u)
    anima_ninfea(ob, u)
    esporta(ob, "ninfea", True)
    ob = anello(SCALA_REALE["anello"])
    anima_anello(ob)
    esporta(ob, "anello", True)
    u = SCALA_REALE["pesce"]
    ob = pesce(u)
    anima_pesce(ob, u)
    esporta(ob, "pesce", True)
    esporta(pontile(), "pontile")
    esporta(canneto(), "canneto")
    esporta(pino(), "pino")
    esporta(riva(), "riva")
    esporta(colline(), "colline")
    esporta(colline(lava=True), "colline-lava")
    esporta(acqua(), "acqua")
    esporta(acqua(lava=True), "acqua-lava")
    esporta(cielo(), "cielo")
    svuota_scena()


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
def impostazioni_render(rx, ry):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = CAMPIONI
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"   # i colori #hex restano quelli
    sc.view_settings.look = "None"
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.render.image_settings.file_format = "PNG"


def mondo(colore, forza):
    w = bpy.data.worlds.get("Mondo") or bpy.data.worlds.new("Mondo")
    bpy.context.scene.world = w
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*rgb(colore), 1)
    bg.inputs["Strength"].default_value = forza


def luce(nome, tipo, energia, colore, pos=None, rot=None, dim=None, angolo=None):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = energia
    ld.color = rgb(colore)
    if dim is not None:
        ld.size = dim
    if angolo is not None:
        ld.angle = math.radians(angolo)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    if pos:
        ob.location = pos
    if rot:
        ob.rotation_euler = rad(*rot)
    return ob


def punta(ob, bersaglio):
    d = Vector(bersaglio) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(nome, pos, bersaglio, lente=50, orto=None):
    cd = bpy.data.cameras.new(nome)
    if orto:
        cd.type = "ORTHO"
        cd.ortho_scale = orto
    else:
        cd.lens = lente
    cd.clip_end = 500
    ob = bpy.data.objects.new(nome, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    punta(ob, bersaglio)
    bpy.context.scene.camera = ob
    return ob


def etichetta(testo, pos, dim, rot_x):
    cu = bpy.data.curves.new("et-" + testo, "FONT")
    cu.body = testo
    cu.align_x = "CENTER"
    cu.size = dim
    ob = bpy.data.objects.new("et-" + testo, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (math.radians(rot_x), 0, 0)
    ob.data.materials.append(mat("ombra", 1.0, emis=0.0))
    return ob


def adatta(ob, misura):
    """Scala un modello (e i figli) perché la sua dimensione massima sia 'misura'."""
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in [ob] + list(ob.children_recursive):
        if o.type == "MESH":
            pts += [o.matrix_world @ v.co for v in o.data.vertices]
    dx = max(p.x for p in pts) - min(p.x for p in pts)
    dy = max(p.y for p in pts) - min(p.y for p in pts)
    dz = max(p.z for p in pts) - min(p.z for p in pts)
    k = misura / max(dx, dy, dz * 1.25)
    ob.scale = (k, k, k)
    return k


def colloca(ob, x, y):
    """Mette il modello con il centro dell'ingombro in (x, y) e appoggiato a z=0."""
    ob.location = (0, 0, 0)
    bpy.context.view_layer.update()
    pts = []
    for o in [ob] + list(ob.children_recursive):
        if o.type == "MESH":
            pts += [o.matrix_world @ v.co for v in o.data.vertices]
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2
    cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    ob.location = (x - cx, y - cy, -min(p.z for p in pts))


def render_modelli():
    """modelli.png: 20 modelli in griglia 5 x 4, sfondo neutro, luce a tre punti."""
    svuota_scena()
    impostazioni_render(1080, 1080)
    mondo("#B8B8C0", 0.45)
    # pavimento neutro che raccoglie le ombre
    pav = Pezzi().add(scatola(60, 60, 0.01), mat("#C8C8CE", 1.0)).oggetto("pavimento")
    pav.location = (0, 0, -0.01)
    voci = [
        (lambda: sasso("liscio"), "sasso liscio", 1.0, -25),
        (lambda: sasso("cuore"), "sasso a cuore", 1.0, 90),
        (lambda: sasso("stella"), "sasso a stella", 1.0, -25),
        (lambda: sasso("dorato"), "sasso dorato", 1.0, -25),
        (lambda: schizzo(), "schizzo", 1.0, 0),
        (lambda: anatra(), "anatra", 1.25, -35),
        (lambda: anatra(posa="starnazza"), "anatra starnazza", 1.25, -35),
        (lambda: barchetta(), "barchetta", 1.35, -30),
        (lambda: ninfea(), "ninfea", 1.45, -20),
        (lambda: anello(), "anello d'acqua", 1.35, 0),
        (lambda: pesce(), "pesce", 1.3, -30),
        (lambda: pontile(), "pontile", 1.5, -30),
        (lambda: canneto(), "canneto", 1.3, 0),
        (lambda: pino(), "pino", 1.35, 0),
        (lambda: riva(), "riva", 1.6, -10),
        (lambda: acqua(), "acqua", 1.3, -12),
        (lambda: acqua(lava=True), "acqua lava", 1.3, -12),
        (lambda: colline(), "colline", 1.6, 0),
        (lambda: colline(lava=True), "colline lava", 1.6, 0),
        (lambda: cielo(), "cielo e sole", 1.6, 0),
    ]
    col_n, passo_x, passo_y = 5, 2.0, 4.5
    elev = 30
    for k, (fabbrica, nome, misura, rz) in enumerate(voci):
        r, c = divmod(k, col_n)
        x = (c - (col_n - 1) / 2) * passo_x
        y = ((len(voci) // col_n - 1) / 2 - r) * passo_y
        ob = fabbrica()
        ob.rotation_euler = (ob.rotation_euler.x, ob.rotation_euler.y, math.radians(rz))
        adatta(ob, misura)
        colloca(ob, x, y + 0.25)
        etichetta(nome, (x, y - 0.75, 0.002), 0.2, 0)
    # camera ortografica dall'alto a 30° di elevazione + luce a tre punti
    d = 40
    cam = camera("CameraModelli", (0, -d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev))),
                 (0, 0.0, 0.3), orto=10.6)
    luce("Chiave", "AREA", 1500, "#FFF1DD", pos=(-9, -9, 12), dim=8).rotation_euler = (0, 0, 0)
    punta(bpy.data.objects["Chiave"], (0, 0, 0))
    luce("Riempimento", "AREA", 500, "#DDE6FF", pos=(11, -7, 6), dim=10)
    punta(bpy.data.objects["Riempimento"], (0, 0, 0))
    luce("Controluce", "AREA", 1100, "#FFFFFF", pos=(2, 12, 9), dim=8)
    punta(bpy.data.objects["Controluce"], (0, 0, 0))
    bpy.context.scene.render.filepath = os.path.join(USCITA, "modelli.png")
    bpy.ops.render.render(write_still=True)
    print("render: modelli.png")


def sul_pelo(acq, ob, x, y, affondo=0.0):
    """Appoggia un oggetto sull'acqua increspata: legge la quota delle onde in (x, y)
    con un raggio verso il basso e la usa come base (meno 'affondo')."""
    bpy.context.view_layer.update()
    o = acq.matrix_world.inverted() @ Vector((x, y, 20.0))
    ok, pos, _n, _i = acq.ray_cast(o, Vector((0, 0, -1)))
    z = (acq.matrix_world @ pos).z if ok else 0.0
    ob.location = (x, y, z - affondo)
    return z


def senza_ombra(ob):
    """Le increspature sono disegnate sull'acqua: non devono proiettare ombre."""
    ob.visible_shadow = False


def render_scena():
    """scena.png: la partita vista sul telefono (720 x 1280, verticale)."""
    svuota_scena()
    impostazioni_render(720, 1280)
    mondo("viola", 0.6)
    random.seed(99)

    # ambiente: acqua, riva lontana, canneti, pini, colline, cielo
    acq = acqua()
    acq.location = (0, -6, 0)
    rv = riva()
    rv.location = (0, 71.5, 0)
    for x, y, s in ((-10, 72.5, 2.0), (-5, 73.0, 1.6), (5.5, 72.6, 2.0), (11, 73.2, 1.7), (1.0, 73.2, 1.4)):
        c = canneto(seme=int(abs(x) * 7))
        c.location = (x, y, 0.2)
        c.scale = (s, s, s)
    for x, y, s in ((-15, 76, 1.9), (-12, 75.5, 1.4), (-6.5, 76.5, 2.1), (2.5, 76.2, 1.6), (8.5, 75.8, 2.2),
                    (13, 76.5, 1.7), (17.5, 75.8, 1.5), (-19, 75.5, 1.6), (-1.5, 77, 1.3), (5.5, 76.9, 1.2)):
        p = pino()
        p.location = (x, y, 0.5)
        p.scale = (s, s, s)
        p.rotation_euler.z = random.uniform(0, 6)
    coll = colline()
    coll.location = (0, 80, 0)
    cl = cielo()
    cl.location = (0, 112, -2)
    # canne vicine ai lati del pontile per incorniciare
    for x, y, s in ((-2.6, 2.4, 1.3), (2.9, 1.2, 1.5)):
        c = canneto(seme=int(x * 10) + 50)
        c.location = (x, y, -0.2)
        c.scale = (s, s, s)

    # pontile in primo piano (i pali affondano 0,4 nell'acqua)
    pt = pontile()
    pt.location = (0, -1.6, -0.4)
    # sasso pronto sul pontile per il lancio dopo (posa «in mano a riposo», 10°)
    s0 = sasso("liscio")
    s0.location = (-0.35, -0.9, 0.62)
    s0.rotation_euler = rad(10, 0, 25)
    s0.scale = (0.8, 0.8, 0.8)

    # il sasso in gioco: increspature delle battute passate, poi l'impatto con lo schizzo
    for (x, y, r) in ((0.1, 2.2, 0.85), (0.5, 4.4, 0.75), (0.9, 6.4, 0.65)):
        a = anello(R0=r, r0=0.03, alfa=0.5, nome="increspatura", grumi=False)
        sul_pelo(acq, a, x, y, 0.02)
        senza_ombra(a)
    sc_ = schizzo(alto=0.9)
    sc_.scale = (1.7, 1.7, 1.7)
    zs = sul_pelo(acq, sc_, 1.3, 8.6, 0.04)
    sd = sasso("dorato")
    sd.location = (1.3, 8.4, zs + 0.55)
    sd.rotation_euler = rad(0, -20, 20)
    sd.scale = (1.3, 1.3, 1.3)
    # oggetti sul lago, tutti appoggiati sul pelo dell'acqua
    n1 = ninfea()
    n1.rotation_euler.z = math.radians(40)
    n1.scale = (1.4, 1.4, 1.4)
    sul_pelo(acq, n1, -1.7, 10.5, 0.02)
    n2 = ninfea()
    n2.rotation_euler.z = math.radians(160)
    n2.scale = (1.1, 1.1, 1.1)
    sul_pelo(acq, n2, -3.0, 13.5, 0.02)
    an = anello()
    an.scale = (1.5, 1.5, 1.5)
    sul_pelo(acq, an, 0.1, 12.6, 0.03)
    senza_ombra(an)
    b = barchetta()
    b.rotation_euler = rad(6, 0, 25)
    b.scale = (1.9, 1.9, 1.9)
    sul_pelo(acq, b, -2.6, 17.5, 0.04)
    # famiglia di anatre più grande e più vicina: la madre starnazza a ali aperte
    for i, (dx, dy, s) in enumerate(((0, 0, 2.3), (2.0, 0.9, 1.4), (3.4, 1.7, 1.3))):
        d = anatra(posa="starnazza" if i == 0 else "galleggia")
        # la madre guarda verso chi gioca: le due ali aperte si leggono in silhouette
        d.rotation_euler.z = math.radians(250 if i == 0 else 200)
        d.scale = (s, s, s)
        sul_pelo(acq, d, 1.4 + dx, 14.6 + dy, 0.10 * s)
    pz = pesce()
    pz.rotation_euler = rad(0, -30, 160)
    pz.scale = (2.2, 2.2, 2.2)
    sp = schizzo(alto=0.6)
    sp.scale = (1.3, 1.3, 1.3)
    zp = sul_pelo(acq, sp, 1.0, 23.4, 0.04)
    pz.location = (-0.2, 23.0, zp + 1.3)

    # luce: sole basso e radente da sinistra, ombre lunghe (cielo viola come riempimento)
    sole = luce("Sole", "SUN", 3.0, "#FFD27A", angolo=3)
    sole.rotation_euler = Vector((1.0, -0.5, -0.32)).to_track_quat("-Z", "Y").to_euler()
    # telecamera dietro il pontile, inclinata verso il basso; con lo spostamento
    # dell'obiettivo l'orizzonte cade al 30% dall'alto dell'immagine
    inclinazione, lente = 25.0, 20.0
    cam = camera("CameraGioco", (0, -7.2, 4.6), (0, 0, 0), lente=lente)
    cam.rotation_euler = rad(90 - inclinazione, 0, 0)
    cam.data.sensor_fit = "VERTICAL"
    th = (cam.data.sensor_height / 2) / lente
    alto = math.tan(math.radians(inclinazione)) + 0.30 * 2 * th
    cam.data.shift_y = (alto - th) / (2 * th)
    bpy.context.scene.render.filepath = os.path.join(USCITA, "scena.png")
    bpy.ops.render.render(write_still=True)
    print("render: scena.png")


# ---------------------------------------------------------------------------
def principale():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    import sys
    solo = sys.argv[1:] or ["glb", "modelli", "scena"]
    if "glb" in solo:
        esporta_tutto()
    if "modelli" in solo:
        render_modelli()
    if "scena" in solo:
        render_scena()


if __name__ == "__main__":
    principale()
