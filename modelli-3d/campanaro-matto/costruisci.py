"""
Il Campanaro Matto - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                 # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova         # render piccoli e veloci
    python costruisci.py --uscita DIR    # scrive i file in DIR invece che accanto allo script

Si parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Un'unità = 1 metro: Fra' Tobia è alto 1,76 m, il campanile 16 m (largo 9), il campanone 1,6 m.
La piazza è un plastico in miniatura (le pedine dei ballerini sono alte 0,4) perché nel gioco
è una fascia vista da lontano.

Ogni modello è una sola mesh con più materiali (Principled, colori pieni della palette
«Tramonto low-poly»), facce piatte, origine alla base (z minima = 0) e pochi poligoni.
Le campane sono ricavate con il modificatore Screw da una curva di profilo (24 lati) e il
modificatore viene applicato prima dell'esportazione. Le pose hanno tutte la stessa topologia:
nei .glb diventano shape key (morph target); Fra' Tobia ha anche un'armatura con poche ossa.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
PROVA = "--prova" in sys.argv
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]
os.makedirs(USCITA, exist_ok=True)

S = 1.0          # metri per unità
CAMPIONI = 16 if PROVA else 48
rad = math.radians

# Palette «Tramonto low-poly» (+ i toni specifici del gioco)
COL = {
    "crema": "#FFF4E0", "corallo": "#FF6F59", "sole": "#FFC93C", "salvia": "#7BC67E",
    "turchese": "#2EC4B6", "notte": "#1F3A5F", "viola": "#6C4AB6", "legno": "#B07A4A",
    "pietra": "#8C8C99", "ombra": "#2B2D42",
    # specifici del Campanaro
    "bronzo": "#C98A3A", "riflesso": "#FFC93C", "interno": "#5A3A1A", "batacchio": "#8C8C99",
    "giogo": "#B07A4A", "saio": "#8B5A3C", "saio_scuro": "#6E4630", "pelle": "#F2C7A0",
    "guance": "#FF6F59", "capelli": "#5A3A1A", "sandalo": "#6E4630",
    "piuma": "#8C8C99", "ala": "#6E6E80", "piumino": "#C9C9D3", "occhio": "#FF9F1C",
    "muro": "#D8C8B0", "muro_ombra": "#8C8C99", "cornice": "#E9DDC8", "canapa": "#E8C99A",
    "trave": "#8A5A32", "persiane": "#4E8F55", "rosa": "#FFB5C2", "selciato": "#C9B79C",
}
def lineare(h):
    """Da colore esadecimale sRGB a RGBA lineare (quello che vuole il Principled)."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mescola(h1, h2, t):
    a = [int(h1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join("%02X" % round(a[i] + (b[i] - a[i]) * t) for i in range(3))


_MAT = {}


def materiale(nome, colore, alpha=1.0, rough=0.6, metal=0.0, emis=0.0, coat=0.0):
    """Materiale Principled a colore pieno (riusato se esiste già)."""
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    hexc = COL.get(colore, colore)
    bsdf.inputs["Base Color"].default_value = lineare(hexc)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emis:
        bsdf.inputs["Emission Color"].default_value = lineare(hexc)
        bsdf.inputs["Emission Strength"].default_value = emis
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = lineare(hexc)
    _MAT[nome] = m
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce, materiali e gruppi (per il rig)
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.g, self.mats, self.liscio = [], [], [], [], [], []

    def aggiungi(self, verts, facce, mat, gruppo="corpo", M=None, liscio=False):
        o = len(self.v)
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
            self.g.append(gruppo)
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        for fa in facce:
            self.f.append([o + i for i in fa])
            self.m.append(mi)
            self.liscio.append(liscio)
        return o

    def appoggia(self):
        """Porta l'origine alla base: z minima = 0."""
        zmin = min(p[2] for p in self.v)
        self.v = [(p[0], p[1], p[2] - zmin) for p in self.v]
        return self

    def mesh(self, nome):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        lis = self.liscio + [False] * (len(self.f) - len(self.liscio))
        for p, mi, li in zip(me.polygons, self.m, lis):
            p.material_index = mi
            p.use_smooth = li
        # normali coerenti verso l'esterno, isola per isola
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.update()
        return me


def da_bm(bm):
    bm.verts.index_update()
    v = [tuple(x.co) for x in bm.verts]
    f = [[x.index for x in fa.verts] for fa in bm.faces]
    bm.free()
    return v, f


def sfera(seg=8, anelli=6, r=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anelli, radius=r)
    return da_bm(bm)


def ico(sud=1, r=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sud, radius=r)
    return da_bm(bm)


def cilindro(seg=8, r1=1.0, r2=None, h=1.0):
    """Cilindro/cono lungo z, centrato nell'origine."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r1, radius2=r1 if r2 is None else r2, depth=h)
    return da_bm(bm)


def scatola(sx, sy, sz, smusso=0.0, seg=1):
    """Parallelepipedo centrato nell'origine, con smusso facoltativo."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if smusso > 0:
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=smusso,
                        segments=seg, profile=0.5, affect="EDGES")
    return da_bm(bm)


def tornio(profilo, seg=8, sfasa=0.5):
    """Solido di rotazione attorno a z. profilo = [(z, r)], primo e ultimo r = 0 (poli)."""
    v, f = [], []
    anelli = []
    for z, r in profilo:
        if r == 0:
            anelli.append([len(v)])
            v.append((0, 0, z))
        else:
            idx = []
            for k in range(seg):
                a = 2 * math.pi * (k + sfasa) / seg
                idx.append(len(v))
                v.append((r * math.cos(a), r * math.sin(a), z))
            anelli.append(idx)
    for A, B in zip(anelli[:-1], anelli[1:]):
        if len(A) == 1:
            for k in range(seg):
                f.append([A[0], B[(k + 1) % seg], B[k]])
        elif len(B) == 1:
            for k in range(seg):
                f.append([A[k], A[(k + 1) % seg], B[0]])
        else:
            for k in range(seg):
                f.append([A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k]])
    return v, f


def calotta(r=1.0, seg=10, anelli=4, phimax=80):
    """Calotta sferica aperta (polo in alto, bordo a phimax gradi dal polo)."""
    v = [(0, 0, r)]
    f = []
    for i in range(1, anelli + 1):
        phi = rad(phimax) * i / anelli
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((r * math.sin(phi) * math.cos(a), r * math.sin(phi) * math.sin(a), r * math.cos(phi)))
    for k in range(seg):
        f.append([0, 1 + k, 1 + (k + 1) % seg])
    for i in range(anelli - 1):
        a0, a1 = 1 + i * seg, 1 + (i + 1) * seg
        for k in range(seg):
            f.append([a0 + k, a1 + k, a1 + (k + 1) % seg, a0 + (k + 1) % seg])
    return v, f


def ciotola(r=1.0, seg=10, anelli=3, phimax=80, spess=0.05):
    """Guscio spesso a forma di ciotola (apertura verso +z): esterno, interno e bordo."""
    ve, fe = calotta(r, seg, anelli, phimax)
    vi, fi = calotta(r - spess, seg, anelli, phimax)
    # rovescio: la calotta guarda in basso
    ve = [(x, y, -z) for x, y, z in ve]
    vi = [(x, y, -z) for x, y, z in vi]
    n = len(ve)
    v = ve + vi
    f = [list(reversed(x)) for x in fe] + [[i + n for i in x] for x in fi]
    b0 = 1 + (anelli - 1) * seg
    for k in range(seg):
        a, b = b0 + k, b0 + (k + 1) % seg
        f.append([a, b, b + n, a + n])
    return v, f


def tubo(percorso, raggi, lati=6, punta=0.0, rot0=0.0):
    """Tubo lungo una polilinea, con trasporto parallelo del riferimento.
    punta > 0: chiude la fine con un vertice a punta; altrimenti con un tappo piatto."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    T = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, -1, 0)) if abs(T[0].y) < 0.9 else Vector((1, 0, 0))
    N = (ref - T[0] * ref.dot(T[0])).normalized()
    v, f = [], []
    for i in range(n):
        if i > 0:
            asse = T[i - 1].cross(T[i])
            if asse.length > 1e-6:
                N = Matrix.Rotation(T[i - 1].angle(T[i]), 3, asse.normalized()) @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        for k in range(lati):
            a = 2 * math.pi * k / lati + rot0
            v.append(tuple(pts[i] + (N * math.cos(a) + B * math.sin(a)) * raggi[i]))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
    f.append(list(reversed(range(lati))))
    ult = (n - 1) * lati
    if punta > 0:
        v.append(tuple(pts[-1] + T[-1] * punta))
        for k in range(lati):
            f.append([ult + k, ult + (k + 1) % lati, len(v) - 1])
    else:
        f.append([ult + k for k in range(lati)])
    return v, f


def prisma(contorno, spess, retro=True, senza_lato=None):
    """Estrude un contorno 2D (x, z) lungo y, centrato in y = 0 (faccia davanti a -y).
    retro=False toglie la faccia dietro, senza_lato toglie un fianco (per le parti nascoste)."""
    n = len(contorno)
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    f = [list(range(n))]
    if retro:
        f.append(list(reversed(range(n, 2 * n))))
    for i in range(n):
        if i == senza_lato:
            continue
        j = (i + 1) % n
        f.append([i, j, j + n, i + n])
    return v, f


def orienta(direzione):
    """Matrice di rotazione che porta l'asse z sulla direzione data."""
    return Vector((0, 0, 1)).rotation_difference(Vector(direzione).normalized()).to_matrix().to_4x4()


T = Matrix.Translation


def Sc(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def Rx(g):
    return Matrix.Rotation(rad(g), 4, "X")


def Ry(g):
    return Matrix.Rotation(rad(g), 4, "Y")


def Rz(g):
    return Matrix.Rotation(rad(g), 4, "Z")



def _aggiungi(self, verts, facce, mat, gruppo="corpo", M=None, liscio=False):
    """Come prima, ma 'mat' può essere anche una lista con un materiale per faccia."""
    o = len(self.v)
    for p in verts:
        p = Vector(p)
        self.v.append(tuple(M @ p) if M is not None else tuple(p))
        self.g.append(gruppo)
    mats = mat if isinstance(mat, list) else [mat] * len(facce)
    for fa, m in zip(facce, mats):
        if m not in self.mats:
            self.mats.append(m)
        self.f.append([o + i for i in fa])
        self.m.append(self.mats.index(m))
        self.liscio.append(liscio)
    return o


Costruttore.aggiungi = _aggiungi


def sposta(c, dz):
    c.v = [(p[0], p[1], p[2] + dz) for p in c.v]
    return c


def ruota_attorno(M, centro):
    """Applica la trasformazione M attorno al punto 'centro'."""
    return T(centro) @ M @ T(-Vector(centro))


def lastra(contorno, spess):
    """Lastra sottile chiusa da un contorno 2D (x, y) nel piano orizzontale, spessa 'spess' in z."""
    n = len(contorno)
    v = [(x, y, -spess / 2) for x, y in contorno] + [(x, y, spess / 2) for x, y in contorno]
    f = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append([i, j, j + n, i + n])
    return v, f


def arco(centro, r, a0, a1, n):
    """Punti di un arco nel piano xz (angoli in gradi, 0 = +x, 90 = +z)."""
    return [(centro[0] + r * math.cos(rad(a0 + (a1 - a0) * k / n)), centro[1],
             centro[2] + r * math.sin(rad(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# ---------------------------------------------------------------------------
# Profilo a tulipano ricavato con il modificatore Screw da una curva
# ---------------------------------------------------------------------------
# (z, r) in frazioni dell'altezza: prima l'interno (dall'asse al labbro), poi l'esterno
PROFILO_ESTERNO = [(0.0, 0.50), (0.035, 0.52), (0.09, 0.47), (0.22, 0.385), (0.40, 0.33),
                   (0.62, 0.305), (0.82, 0.295), (0.93, 0.265), (1.0, 0.19), (1.0, 0.0)]
PROFILO_INTERNO = [(0.965, 0.0), (0.965, 0.16), (0.90, 0.235), (0.62, 0.27), (0.40, 0.295),
                   (0.22, 0.35), (0.09, 0.435), (0.0, 0.47)]


def screw_da_curva(punti, passi=24):
    """Crea una curva POLY nel piano xz, la converte in mesh, le applica il modificatore
    Screw attorno a z e restituisce vertici e facce della mesh risultante."""
    cu = bpy.data.curves.new("profilo", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(punti) - 1)
    for p, (z, r) in zip(sp.points, punti):
        p.co = (r, 0.0, z, 1.0)
    obc = bpy.data.objects.new("profilo", cu)
    bpy.context.scene.collection.objects.link(obc)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obc.evaluated_get(dg))
    ob = bpy.data.objects.new("tornio", me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Screw", "SCREW")
    mod.axis = "Z"
    mod.steps = passi
    mod.render_steps = passi
    mod.angle = 2 * math.pi
    mod.use_merge_vertices = True
    mod.merge_threshold = 1e-4
    mod.use_normal_calculate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))      # modificatore applicato
    v = [tuple(x.co) for x in me2.vertices]
    f = [list(p.vertices) for p in me2.polygons]
    for o in (ob, obc):
        bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(me2)
    bpy.data.curves.remove(cu)
    return v, f


def r_esterno(zn):
    for (z0, r0), (z1, r1) in zip(PROFILO_ESTERNO[:-1], PROFILO_ESTERNO[1:]):
        if z0 <= zn <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (zn - z0) / (z1 - z0)
    return 0.19


_SCREW = {}


def guscio_campana(h):
    """Vertici, facce e indice di materiale (0 bronzo, 1 riflesso, 2 fascia, 3 interno) del corpo."""
    if "base" not in _SCREW:
        _SCREW["base"] = screw_da_curva(PROFILO_INTERNO + PROFILO_ESTERNO, 24)
    v0, f = _SCREW["base"]
    v = [(x * h, y * h, z * h) for x, y, z in v0]
    tipi = []
    for fa in f:
        cx = sum(v0[i][0] for i in fa) / len(fa)
        cy = sum(v0[i][1] for i in fa) / len(fa)
        cz = sum(v0[i][2] for i in fa) / len(fa)
        rc = math.hypot(cx, cy)
        interno = rc < r_esterno(cz) * math.cos(math.pi / 24) - 0.012 and cz > 0.002
        if interno:
            tipi.append(3)
        elif cz < 0.07:
            tipi.append(1)            # labbro più chiaro
        elif cz < 0.2:
            tipi.append(2)            # fascia colorata della corda
        elif 0.9 < cz < 0.97:
            tipi.append(1)            # anello di riflesso sulla spalla
        else:
            tipi.append(0)
    return v, f, tipi


# ---------------------------------------------------------------------------
# LE QUATTRO CAMPANE
# ---------------------------------------------------------------------------
CAMPANE = [  # nome, altezza, colore della fascia (= maniglia della corda)
    ("campanella", 0.6, "corallo"),
    ("mezzana", 0.9, "sole"),
    ("campana-grande", 1.2, "turchese"),
    ("campanone", 1.6, "viola"),
]
OSCILLA = [-35, -21, -7, 7, 21, 35]      # i 6 fotogrammi dell'oscillazione (andata e ritorno)


def dati_campana(h):
    """Misure comuni: perno, lunghezza della leva, cima delle staffe (z dal labbro a riposo)."""
    rl = 0.52 * h
    yg = 0.19 * h + 0.22                     # metà lunghezza del giogo (lungo y)
    perno = h + 0.16 * h + 0.06
    R = rl + 0.12                            # lunghezza della leva della corda
    cima = perno + 0.12 + 0.12 * h
    return dict(rl=rl, yg=yg, perno=perno, R=R, cima=cima)


def campana(h, fascia, posa="ferma", angolo=0.0):
    """Campana di bronzo con giogo di legno, perni, staffe, leva della corda e batacchio a goccia.
    La campana oscilla attorno all'asse y dei perni (piano dello schermo)."""
    c = Costruttore()
    d = dati_campana(h)
    bronzo = materiale("bronzo", "bronzo", rough=0.38, metal=0.35)
    rifl = materiale("bronzo_riflesso", "riflesso", rough=0.3, metal=0.3)
    band = materiale("fascia_" + fascia, fascia, rough=0.5)
    interno = materiale("bronzo_interno", "interno", rough=0.7)
    legno = materiale("giogo", "giogo", rough=0.75)
    ferro = materiale("ferro", "batacchio", rough=0.45, metal=0.5)
    onde = materiale("onde_stonate", "crema", rough=0.6, emis=0.4)

    if posa == "stonata":
        angolo = 14.0
    perno = (0, 0, d["perno"])
    Mb = ruota_attorno(Ry(-angolo), perno)            # angolo > 0: il labbro va verso +x
    # corpo della campana (Screw)
    v, f, tipi = guscio_campana(h)
    c.aggiungi(v, f, [[bronzo, rifl, band, interno][t] for t in tipi], M=Mb)
    # giogo: trapezio di legno sopra la corona, lungo y
    gh = 0.16 * h + 0.1
    vs, fs = prisma([(-0.17 * h - 0.05, 0), (0.17 * h + 0.05, 0), (0.12 * h + 0.04, gh), (-0.12 * h - 0.04, gh)],
                    2 * d["yg"])
    c.aggiungi(vs, fs, legno, M=Mb @ T((0, 0, h - 0.02)))
    # perni (cilindri lungo y) alle due estremità del giogo
    for s in (-1, 1):
        vs, fs = cilindro(8, 0.035 + 0.02 * h, None, 0.14)
        c.aggiungi(vs, fs, ferro, M=Mb @ T((0, s * (d["yg"] + 0.06), d["perno"])) @ Rx(90))
    # leva di legno che sporge a destra: la corda pende dalla sua punta, fuori dal labbro
    R = d["R"]
    gh0 = d["perno"]
    vs, fs = prisma([(0.0, gh0 - 0.05 - 0.03 * h), (R + 0.04, gh0 - 0.035), (R + 0.04, gh0 + 0.035),
                     (0.0, gh0 + 0.05 + 0.03 * h)], 0.08 + 0.04 * h)
    c.aggiungi(vs, fs, legno, M=Mb)
    pts = arco((R, 0, gh0 - 0.07), 0.05, 90, 450, 6)
    vs, fs = tubo(pts, [0.015] * len(pts), lati=4)
    c.aggiungi(vs, fs, ferro, M=Mb)
    # batacchio a goccia: asta e goccia, oscilla un po' in ritardo (attorno alla corona)
    Mc = Mb @ ruota_attorno(Ry(0.45 * angolo), (0, 0, 0.93 * h))
    vs, fs = tubo([(0, 0, 0.94 * h), (0, 0, 0.12 * h)], [0.022 + 0.01 * h] * 2, lati=5)
    c.aggiungi(vs, fs, ferro, M=Mc)
    vs, fs = tornio([(0, 0), (0.03, 0.06), (0.09, 0.1), (0.17, 0.075), (0.26, 0.0)], seg=8)
    c.aggiungi(vs, fs, ferro, M=Mc @ T((0, 0, -0.06 * h)) @ Sc(h, h, h))
    # staffe di ferro (ferme): dalle travi del castello fino ai perni
    for s in (-1, 1):
        y = s * (d["yg"] + 0.06)
        vs, fs = scatola(0.07 + 0.03 * h, 0.05, d["cima"] - d["perno"] + 0.06)
        c.aggiungi(vs, fs, ferro, M=T((0, y, (d["cima"] + d["perno"]) / 2 - 0.03)))
        vs, fs = scatola(0.22 + 0.1 * h, 0.12, 0.04)
        c.aggiungi(vs, fs, ferro, M=T((0, y, d["cima"] - 0.02)))
    # onde sonore storte (si vedono solo nella posa «stonata»: altrimenti sono schiacciate in un punto)
    for s in (-1, 1):
        for k, rr2 in enumerate((0.6, 0.85)):
            base = Vector((s * (d["rl"] + 0.12 + 0.18 * k) * 1.0, -0.1, 0.25 * h))
            pts = []
            for i in range(7):
                t = i / 6
                pts.append(Vector((s * 0.06 * math.sin(t * 3 * math.pi) + s * 0.1 * t,
                                   0, (t - 0.5) * h * rr2)))
            if posa == "stonata":
                Mw = T(base) @ Ry(s * 15)
            else:
                Mw = T((0, 0, 0.5 * h)) @ Sc(0.001, 0.001, 0.001)
            vs, fs = tubo([tuple(p) for p in pts], [0.03] * 7, lati=4)
            c.aggiungi(vs, fs, onde, M=Mw)
    return c


# ---------------------------------------------------------------------------
# FRA' TOBIA, IL CAMPANARO
# ---------------------------------------------------------------------------
Z0 = 0.08                      # il saio comincia 8 cm sopra il pavimento (si vedono i sandali)
SPALLA = [(0.40, 0.0, Z0 + 0.84), (-0.40, 0.0, Z0 + 0.84)]      # .L (+x), .R (-x)
ANCA = [(0.19, -0.04, 0.36), (-0.19, -0.04, 0.36)]
COLLO = (0, 0, Z0 + 1.1)
CENTRO_TESTA = (0, 0, Z0 + 1.38)

POSE_TOBIA = {
    # s = allungamento verticale (squash & stretch), braccia = direzione e allungamento,
    # testa = (rx, rz), gambe = (avanti, fuori) in gradi, incl = inclinazione laterale
    "pronto": dict(s=1.0, bL=((-0.55, -0.75, 0.5), 1.15), bR=((0.55, -0.75, 0.5), 1.15),
                   testa=(-8, 0), gambe=(0, 0), incl=0),
    # nelle due pose appese le braccia salgono dietro la testa: la faccia resta libera e le mani
    # si uniscono sopra la chierica, dove stringono la maniglia
    "tirata": dict(s=1.25, bL=((-0.3, 0.45, 1.0), 2.9), bR=((0.3, 0.45, 1.0), 2.9),
                   testa=(-12, 0), gambe=(8, 4), incl=0),
    "sollevato": dict(s=0.85, bL=((-0.3, 0.45, 1.0), 2.9), bR=((0.3, 0.45, 1.0), 2.9),
                      testa=(-5, 0), gambe=(-15, 140), incl=-8, lg=2.2),
    "scaccia": dict(s=1.03, bL=((0.85, -0.25, 0.75), 1.3), bR=((-0.25, -0.1, -1.0), 1.0),
                    testa=(0, 25), gambe=(0, 6), incl=-6),
    "esulta": dict(s=1.1, bL=((0.55, -0.2, 1.0), 1.35), bR=((-0.55, -0.2, 1.0), 1.35),
                   testa=(-15, 0), gambe=(0, 10), incl=0),
    "sconsolato": dict(s=0.95, bL=((0.15, -0.1, -1.0), 1.0), bR=None, mano_fronte=True,
                       testa=(8, -10), gambe=(0, 0), incl=4),
}


def sup_testa(phi, az, r=0.31):
    """Punto sulla superficie della testa (non ruotata): la faccia guarda verso -y."""
    return Vector(CENTRO_TESTA) + Vector((r * math.sin(rad(phi)) * math.sin(rad(az)),
                                          -r * math.sin(rad(phi)) * math.cos(rad(az)), r * math.cos(rad(phi))))


def tobia(nome_posa="pronto"):
    p = dict(POSE_TOBIA[nome_posa])
    if p.get("mano_fronte"):
        # mano destra appoggiata sulla fronte: direzione e lunghezza del braccio calcolate dalla testa ruotata
        Rt = ruota_attorno(Rz(p["testa"][1]) @ Rx(p["testa"][0]), COLLO)
        meta = Rt @ sup_testa(54, -8, 0.31 + 0.07)
        d = meta - Vector(SPALLA[1])
        p["bR"] = (tuple(d), (d.length - 0.07) / 0.34)
    c = Costruttore()
    saio = materiale("saio", "saio", rough=0.85)
    saio2 = materiale("saio_scuro", "saio_scuro", rough=0.85)
    cord = materiale("cordone", "crema", rough=0.7)
    pelle = materiale("pelle", "pelle", rough=0.6)
    guance = materiale("guance", "guance", rough=0.6)
    capelli = materiale("capelli", "capelli", rough=0.8)
    scuro = materiale("occhi", "ombra", rough=0.4)
    sand = materiale("sandalo", "sandalo", rough=0.8)

    # trasformazione globale: allungamento attorno alla base + inclinazione laterale
    s = p["s"]
    G = Ry(p["incl"]) @ Sc(1 / math.sqrt(s), 1 / math.sqrt(s), s)

    # --- corpo a uovo 1 x 1,2 con il saio
    prof = [(Z0 + z, r) for z, r in [(0, 0), (0.03, 0.3), (0.14, 0.45), (0.4, 0.5), (0.7, 0.46),
                                     (0.95, 0.36), (1.12, 0.21), (1.2, 0)]]
    vs, fs = tornio([(z, r) for z, r in prof], seg=12)
    c.aggiungi(vs, fs, saio, "corpo", M=G)
    # orlo del saio (anello più scuro)
    vs, fs = tornio([(Z0 + 0.0, 0.0), (Z0 + 0.01, 0.31), (Z0 + 0.07, 0.42), (Z0 + 0.075, 0.0)], seg=12)
    c.aggiungi(vs, fs, saio2, "corpo", M=G @ T((0, 0, -0.005)) @ Sc(1.02, 1.02, 1))
    # cordone in vita con il nodo e due nappe
    pts = [(0.5 * math.cos(2 * math.pi * k / 14), 0.5 * math.sin(2 * math.pi * k / 14), Z0 + 0.52) for k in range(15)]
    vs, fs = tubo(pts, [0.035] * 15, lati=5)
    c.aggiungi(vs, fs, cord, "corpo", M=G)
    vs, fs = ico(1, 0.06)
    c.aggiungi(vs, fs, cord, "corpo", M=G @ T((0.2, -0.47, Z0 + 0.5)))
    for dx, l in ((0.17, 0.3), (0.25, 0.22)):
        vs, fs = tubo([(dx, -0.48, Z0 + 0.48), (dx + 0.02, -0.5, Z0 + 0.48 - l)], [0.025, 0.025], lati=4)
        c.aggiungi(vs, fs, cord, "corpo", M=G)
        vs, fs = cilindro(6, 0.045, 0.025, 0.07)
        c.aggiungi(vs, fs, cord, "corpo", M=G @ T((dx + 0.02, -0.5, Z0 + 0.45 - l)))
    # cappuccio abbassato: rotolo attorno al collo e lembo sulla schiena
    pts = [(0.27 * math.cos(2 * math.pi * k / 12), 0.25 * math.sin(2 * math.pi * k / 12) + 0.02, Z0 + 1.1) for k in range(13)]
    vs, fs = tubo(pts, [0.08] * 13, lati=5)
    c.aggiungi(vs, fs, saio2, "corpo", M=G)
    vs, fs = sfera(8, 5, 1.0)
    c.aggiungi(vs, fs, saio2, "corpo", M=G @ T((0, 0.3, Z0 + 0.92)) @ Rx(-15) @ Sc(0.26, 0.12, 0.24))

    # --- testa tonda di 0,6 con chierica, guance rosse e faccina
    H = G @ ruota_attorno(Rz(p["testa"][1]) @ Rx(p["testa"][0]), COLLO)
    ct = Vector(CENTRO_TESTA)
    vs, fs = sfera(12, 8, 0.31)
    c.aggiungi(vs, fs, pelle, "testa", M=H @ T(ct))
    # corona di capelli (la chierica lascia scoperta la cima)
    anello = []
    for i, phi in enumerate((50, 62, 74, 86)):
        rr = 0.325 * math.sin(rad(phi))
        anello.append((ct.z + 0.325 * math.cos(rad(phi)) - ct.z, rr))
    prof = [(z, r) for z, r in anello]
    v2, f2 = [], []
    seg = 12
    for z, r in prof:
        for k in range(seg):
            a = 2 * math.pi * (k + 0.5) / seg
            v2.append((r * math.cos(a), r * math.sin(a) * 1.02, z))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            f2.append([a, b, b + seg, a + seg])
    # chiusura in spessore (bordo interno) per un guscio pulito
    n = len(v2)
    v2 += [(x * 0.93, y * 0.93, z) for x, y, z in v2]
    f2 += [[a + n for a in reversed(fa)] for fa in f2]
    for k in range(seg):
        a, b = k, (k + 1) % seg
        f2.append([b, a, a + n, b + n])
        a, b = (len(prof) - 1) * seg + k, (len(prof) - 1) * seg + (k + 1) % seg
        f2.append([a, b, b + n, a + n])
    c.aggiungi(v2, f2, capelli, "testa", M=H @ T(ct) @ Rx(-8))
    # occhi, naso, guance, bocca, orecchie (la faccia guarda verso -y)
    def sup(phi, az, r=0.31):
        return ct + Vector((r * math.sin(rad(phi)) * math.sin(rad(az)), -r * math.sin(rad(phi)) * math.cos(rad(az)),
                            r * math.cos(rad(phi))))
    for s2 in (-1, 1):
        vs, fs = sfera(6, 4, 1.0)
        c.aggiungi(vs, fs, scuro, "testa", M=H @ T(sup(88, 28 * s2, 0.29)) @ Sc(0.042, 0.03, 0.055))
        vs, fs = sfera(6, 4, 1.0)
        c.aggiungi(vs, fs, guance, "testa", M=H @ T(sup(104, 44 * s2, 0.285)) @ Rz(44 * s2) @ Sc(0.075, 0.035, 0.055))
        vs, fs = sfera(6, 4, 1.0)
        c.aggiungi(vs, fs, pelle, "testa", M=H @ T(ct + Vector((0.3 * s2, 0.0, -0.02))) @ Sc(0.05, 0.06, 0.08))
    vs, fs = ico(1, 0.06)
    c.aggiungi(vs, fs, pelle, "testa", M=H @ T(sup(100, 0, 0.31)) @ Sc(1, 0.9, 0.85))
    # sorriso: il centro più in basso degli angoli; broncio («sconsolato»): angoli in giù
    curva = [1 - ((k - 2) / 2) ** 2 for k in range(5)]
    bocca = [tuple(sup(116 + 4 * q, (k - 2) * 9, 0.305)) for k, q in enumerate(curva)]
    if nome_posa == "sconsolato":
        bocca = [tuple(sup(119 - 6 * q, (k - 2) * 10, 0.305)) for k, q in enumerate(curva)]
    vs, fs = tubo(bocca, [0.021] * 5, lati=4)
    c.aggiungi(vs, fs, scuro, "testa", M=H)

    # --- braccia corte: manica svasata e mano tonda
    for i, lato in enumerate(("braccio.L", "braccio.R")):
        d, allung = p["bL"] if i == 0 else p["bR"]
        R = Vector((0, 0, -1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        Ma = G @ T(SPALLA[i]) @ R
        L = 0.34 * allung
        vs, fs = cilindro(8, 0.15, 0.11, L)
        c.aggiungi(vs, fs, saio, lato, M=Ma @ T((0, 0, -L / 2)))
        vs, fs = cilindro(8, 0.13, 0.13, 0.03)
        c.aggiungi(vs, fs, saio2, lato, M=Ma @ T((0, 0, -L + 0.0)))
        vs, fs = sfera(8, 6, 0.085)
        c.aggiungi(vs, fs, pelle, lato, M=Ma @ T((0, 0, -L - 0.07)))

    # --- gambette e sandali (sotto il saio; nella posa «sollevato» vanno all'aria)
    for i, lato in enumerate(("gamba.L", "gamba.R")):
        sx = 1 if i == 0 else -1
        av, fu = p["gambe"]
        lg = p.get("lg", 1.0)
        Mg = G @ T(ANCA[i]) @ Rx(-av) @ Ry(-sx * fu) @ T((0, 0, -0.3 * (lg - 1)))
        vs, fs = cilindro(6, 0.06, 0.07, 0.3 * lg)
        c.aggiungi(vs, fs, pelle, lato, M=Mg @ T((0, 0, -0.15 + 0.15 * (lg - 1))))
        vs, fs = scatola(0.17, 0.3, 0.05, smusso=0.02)
        c.aggiungi(vs, fs, sand, lato, M=Mg @ T((0.0, -0.1, -0.335)))
        vs, fs = sfera(8, 5, 1.0)
        c.aggiungi(vs, fs, pelle, lato, M=Mg @ T((0.0, -0.12, -0.29)) @ Sc(0.075, 0.13, 0.05))
        vs, fs = scatola(0.19, 0.05, 0.04)
        c.aggiungi(vs, fs, sand, lato, M=Mg @ T((0.0, -0.15, -0.28)))
    return c


# ---------------------------------------------------------------------------
# IL PICCIONE
# ---------------------------------------------------------------------------
POSE_PICCIONE = {
    # corpo = beccheggio (+ coda in su), testa = spostamento (dx, dz) e rotazione,
    # ali = (alzata nel piano xz, apertura verso fuori), zampe = rotazione, piuma = visibile
    "appollaiato": dict(corpo=12, testa=(0, 0, 0), ali=(-6, 4), zampe=0, coda=0, petto=1.0, piuma=False),
    "tuba": dict(corpo=18, testa=(0.06, -0.035, -18), ali=(0, 6), zampe=0, coda=6, petto=1.12, piuma=False),
    "atterraggio": dict(corpo=-18, testa=(-0.01, 0.01, 10), ali=(75, 35), zampe=-35, coda=-15, petto=1.0, piuma=False),
    "decollo": dict(corpo=28, testa=(0.02, 0.0, -10), ali=(100, 28), zampe=45, coda=10, petto=1.0, piuma=True),
    "offeso": dict(corpo=-10, testa=(-0.045, 0.03, 25), ali=(-8, 14), zampe=0, coda=18, petto=1.3, piuma=False),
}


def piccione(nome_posa="appollaiato"):
    p = POSE_PICCIONE[nome_posa]
    c = Costruttore()
    grigio = materiale("piccione", "piuma", rough=0.75)
    ala = materiale("piccione_ali", "ala", rough=0.75)
    verde = materiale("collo_verde", "salvia", rough=0.25, metal=0.2, coat=0.6)
    viola = materiale("collo_viola", "viola", rough=0.25, metal=0.2, coat=0.6)
    cor = materiale("becco_zampe", "corallo", rough=0.55)
    occhio = materiale("occhio_arancio", "occhio", rough=0.3)
    scuro = materiale("occhi", "ombra", rough=0.4)
    piuma = materiale("piuma", "piumino", rough=0.8)

    # il corpo ruota attorno ai piedi (origine)
    B = ruota_attorno(Ry(p["corpo"]), (0.02, 0, 0.1))
    # corpo a goccia lungo 0,5: muso arrotondato davanti (+x), punta della coda dietro
    prof = [(0, 0), (0.02, 0.08), (0.08, 0.13), (0.18, 0.15), (0.3, 0.12), (0.42, 0.065), (0.5, 0)]
    vs, fs = tornio(prof, seg=10)
    k = p["petto"]
    Mcorpo = B @ T((0.22, 0, 0.25)) @ Sc(1, 0.88, 1) @ Ry(-90) @ Sc(k, k, 1)
    c.aggiungi(vs, fs, grigio, "corpo", M=Mcorpo)
    # coda a ventaglio (2 facce) più scura
    cr = p["coda"]
    Mt = B @ ruota_attorno(Ry(cr), (-0.2, 0, 0.27))
    vs, fs = lastra([(-0.18, 0.0), (-0.36, 0.07), (-0.39, 0.0), (-0.36, -0.07)], 0.02)
    c.aggiungi(vs, fs, ala, "corpo", M=Mt @ T((0, 0, 0.27)))
    # collo iridescente (facce alterne verde/viola) e testa
    dx, dz, rt = p["testa"]
    Mh = B @ T((dx, 0, dz))
    pts = [(0.14, 0, 0.29), (0.2, 0, 0.36), (0.24, 0, 0.42)]
    vs, fs = tubo(pts, [0.085 * k, 0.07, 0.06], lati=8)
    mats = []
    for i in range(len(fs)):
        mats.append(verde if (i % 2 == 0) else viola)
    c.aggiungi(vs, fs, mats, "testa", M=Mh)
    Mt2 = Mh @ ruota_attorno(Ry(rt), (0.24, 0, 0.42))
    vs, fs = sfera(8, 6, 0.075)
    c.aggiungi(vs, fs, grigio, "testa", M=Mt2 @ T((0.26, 0, 0.45)))
    vs, fs = cilindro(6, 0.026, 0.004, 0.08)
    c.aggiungi(vs, fs, cor, "testa", M=Mt2 @ T((0.36, 0, 0.44)) @ Ry(100))
    for s in (-1, 1):
        vs, fs = sfera(6, 4, 0.022)
        c.aggiungi(vs, fs, occhio, "testa", M=Mt2 @ T((0.29, s * 0.055, 0.465)))
        vs, fs = sfera(6, 4, 0.011)
        c.aggiungi(vs, fs, scuro, "testa", M=Mt2 @ T((0.298, s * 0.073, 0.468)))
    # ali a 3 facce per lato, più scure, incernierate alla spalla
    alz, ap = p["ali"]
    for s in (-1, 1):
        spalla = Vector((0.12, s * 0.115, 0.295))
        Mw = B @ T(spalla) @ Rx(-s * ap) @ Ry(alz)
        cont = [(0, 0), (-0.05, -0.08), (-0.2, -0.1), (-0.36, -0.05), (-0.33, 0.03)]
        v = []
        for x, z in cont:
            v.append((x, -0.01, z))
        for x, z in cont:
            v.append((x, 0.01, z))
        f = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [5, 7, 6], [5, 8, 7], [5, 9, 8]]
        for i in range(5):
            j = (i + 1) % 5
            f.append([i, j, j + 5, i + 5])
        c.aggiungi(v, f, ala, "ala.L" if s > 0 else "ala.R", M=Mw)
    # zampette corallo con tre dita avanti e uno dietro
    zr = p["zampe"]
    for s in (-1, 1):
        anca = (0.04, s * 0.045, 0.13)
        Mz = B @ ruota_attorno(Ry(zr), anca)
        caviglia = (0.04, s * 0.045, 0.012)
        vs, fs = tubo([anca, caviglia], [0.014, 0.012], lati=4)
        c.aggiungi(vs, fs, cor, "corpo", M=Mz)
        for a in (-30, 0, 30, 180):
            q = (caviglia[0] + 0.055 * math.cos(rad(a)), caviglia[1] + 0.04 * math.sin(rad(a)), 0.006)
            vs, fs = tubo([(caviglia[0], caviglia[1], 0.008), q], [0.009, 0.006], lati=4)
            c.aggiungi(vs, fs, cor, "corpo", M=Mz)
    # piuma che cade (solo nel decollo; altrimenti nascosta, schiacciata dentro il corpo)
    cont = [(0, 0), (0.03, 0.012), (0.07, 0.016), (0.1, 0.0), (0.07, -0.016), (0.03, -0.012)]
    vs, fs = lastra(cont, 0.006)
    if p["piuma"]:
        Mf = T((-0.36, 0.05, 0.1)) @ Ry(-35) @ Rx(20) @ Sc(1.5, 1.5, 1.5)
    else:
        Mf = T((0.0, 0.0, 0.25)) @ Sc(0.001, 0.001, 0.001)
    c.aggiungi(vs, fs, piuma, "corpo", M=Mf)
    return c


# ---------------------------------------------------------------------------
# PEDINA DEI BALLERINI
# ---------------------------------------------------------------------------
def ballerino(posa="ferma", colore="corallo"):
    c = Costruttore()
    m = materiale("pedina_" + colore, colore, rough=0.5)
    s = {"ferma": 1.0, "salto": 1.15, "atterra": 0.8}[posa]
    G = Sc(1 / math.sqrt(s), 1 / math.sqrt(s), s)
    vs, fs = tornio([(0, 0), (0.0, 0.11), (0.04, 0.11), (0.06, 0.085), (0.24, 0.07), (0.25, 0)], seg=10)
    c.aggiungi(vs, fs, m, M=G)
    vs, fs = sfera(10, 6, 0.09)
    c.aggiungi(vs, fs, m, M=G @ T((0, 0, 0.31)))
    return c


# ---------------------------------------------------------------------------
# IL CAMPANILE IN SEZIONE
# ---------------------------------------------------------------------------
LARGO, INT = 9.0, 3.9            # larghezza totale e semi-larghezza interna
Y_TAGLIO, Y_MURO, Y_FONDO = -0.7, 1.55, 2.4   # piano di sezione, faccia del muro di fondo, esterno
PAV0 = 0.4                       # piano del pavimento a terra
SOLAIO = (9.0, 9.3)              # solaio della cella campanaria
TRAVE = (13.55, 13.95)           # trave del castello delle campane
CORNICE = (14.4, 14.7)
CORSIE = [-2.85, -0.95, 0.95, 2.85]  # x delle quattro corde (le corsie del pollice)
MANIGLIA = (4.0, 4.75)           # z della maniglia colorata
BIFORE = [(-2.05, 10.0), (2.05, 10.0)]   # (x centro, z davanzale)


def posizioni_campane():
    """Centro x e quota del labbro di ogni campana: la corda (lato destro della ruota) cade sulla corsia."""
    out = []
    for (nome, h, fascia), xc in zip(CAMPANE, CORSIE):
        d = dati_campana(h)
        out.append(dict(nome=nome, h=h, fascia=fascia, x=xc - d["R"], z=TRAVE[0] - d["cima"], d=d))
    return out


def bifora_pezzi(cx, z0):
    """Contorni (x, z) della cornice di pietra di una bifora e il rettangolo del cielo."""
    lw, col, r = 0.55, 0.14, 0.275       # luce, colonnina, raggio dell'arco
    hl = 1.9                             # altezza dei piedritti
    bordo = 0.2
    x0 = cx - col / 2 - lw - bordo
    x1 = cx + col / 2 + lw + bordo
    ztop = z0 + hl + r + 0.35
    pezzi = []
    luci = [cx - col / 2 - lw / 2, cx + col / 2 + lw / 2]
    # piedritti esterni, colonnina, davanzale e architrave
    pezzi.append([(x0, z0), (x0 + bordo, z0), (x0 + bordo, ztop), (x0, ztop)])
    pezzi.append([(x1 - bordo, z0), (x1, z0), (x1, ztop), (x1 - bordo, ztop)])
    pezzi.append([(cx - col / 2, z0), (cx + col / 2, z0), (cx + col / 2, z0 + hl), (cx - col / 2, z0 + hl)])
    pezzi.append([(x0 - 0.1, z0 - 0.18), (x1 + 0.1, z0 - 0.18), (x1 + 0.1, z0), (x0 - 0.1, z0)])
    # pennacchi sopra i due archi (poligoni concavi)
    for lx in luci:
        zs = z0 + hl
        a = arco((lx, 0, zs), r, 0, 180, 8)
        xa = lx - lw / 2 if lx < cx else cx + col / 2
        xb = cx - col / 2 if lx < cx else lx + lw / 2
        poly = [(p[0], p[2]) for p in a] + [(xa, ztop), (xb, ztop)]
        # partenza dell'arco a filo dei piedritti
        pezzi.append(poly[:9] + [(lx - lw / 2, ztop), (lx + lw / 2, ztop)])
    pezzi.append([(cx - col / 2, z0 + hl), (cx + col / 2, z0 + hl), (cx + col / 2, ztop), (cx - col / 2, ztop)])
    cielo = (x0 + bordo - 0.02, z0, x1 - bordo + 0.02, ztop)
    return pezzi, cielo, (x0 - 0.1, z0 - 0.18, x1 + 0.1, ztop + 0.15)


def campanile():
    c = Costruttore()
    rnd = random.Random(7)
    pietra = materiale("pietra_campanile", "muro", rough=0.9)
    pietra2 = materiale("pietra_chiara", "cornice", rough=0.9)
    malta = materiale("pietra_ombra", "muro_ombra", rough=0.95)
    legno = materiale("legno", "legno", rough=0.8)
    trave = materiale("travi_testa", "trave", rough=0.85)
    tetto = materiale("coppi", "corallo", rough=0.7)
    canapa = materiale("canapa", "canapa", rough=0.9)
    cieli = [materiale("cielo_%d" % i, mescola("#FFC93C", "#FF6F59", t), rough=1.0, emis=0.9)
             for i, t in enumerate((0.0, 0.33, 0.66, 1.0))]

    # --- conci con le facce irregolari (fronte in due triangoli a profondità diverse)
    def concio(x0, x1, z0, z1, yf, yb, mat=pietra):
        g = 0.035
        x0, x1, z0, z1 = x0 + g, x1 - g, z0 + g, z1 - g
        j = [yf - rnd.uniform(0.0, 0.07) for _ in range(4)]
        v = [(x0, j[0], z0), (x1, j[1], z0), (x1, j[2], z1), (x0, j[3], z1),
             (x0, yb, z0), (x1, yb, z0), (x1, yb, z1), (x0, yb, z1)]
        if rnd.random() < 0.5:
            f = [[0, 1, 2], [0, 2, 3]]
        else:
            f = [[0, 1, 3], [1, 2, 3]]
        f += [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        c.aggiungi(v, f, mat)

    # muro di fondo: malta dietro e file di conci sfalsate, saltando le bifore
    vs, fs = scatola(2 * INT, 0.2, CORNICE[0] - 0.0)
    c.aggiungi(vs, fs, malta, M=T((0, Y_MURO + 0.12, CORNICE[0] / 2)))
    fori = []
    for cx, z0 in BIFORE:
        pezzi, cielo, ingombro = bifora_pezzi(cx, z0)
        fori.append(ingombro)
        for poly in pezzi:
            vs, fs = prisma(poly, 0.16)
            c.aggiungi(vs, fs, pietra2, M=T((0, Y_MURO - 0.02, 0)))
        # cielo del tramonto in 4 fasce (dal giallo sole in basso al corallo in alto)
        x0, z0c, x1, z1 = cielo
        for i in range(4):
            za, zb = z0c + (z1 - z0c) * i / 4, z0c + (z1 - z0c) * (i + 1) / 4
            vs, fs = scatola(x1 - x0, 0.02, zb - za)
            c.aggiungi(vs, fs, cieli[i], M=T(((x0 + x1) / 2, Y_MURO + 0.03, (za + zb) / 2)))
    z = PAV0
    fila = 0
    while z < CORNICE[0] - 0.05:
        h = min(0.6, CORNICE[0] - z)
        x = -INT
        primo = True
        while x < INT - 0.05:
            w = rnd.uniform(0.85, 1.5)
            if primo and fila % 2 == 1:
                w *= 0.5
            primo = False
            x1 = min(INT, x + w)
            if INT - x1 < 0.35:
                x1 = INT
            # i conci che toccano una bifora vengono accorciati ai suoi lati
            pezzi = [(x, x1)]
            for a, zc0, b, zc1 in fori:
                if zc0 - 0.02 < z + h and z < zc1 + 0.02:
                    nuovi = []
                    for pa, pb in pezzi:
                        if pb <= a or pa >= b:
                            nuovi.append((pa, pb))
                            continue
                        if a - pa > 0.12:
                            nuovi.append((pa, a))
                        if pb - b > 0.12:
                            nuovi.append((b, pb))
                    pezzi = nuovi
            for pa, pb in pezzi:
                concio(pa, pb, z, z + h, Y_MURO, Y_MURO + 0.05)
            x = x1
        z += h
        fila += 1

    # --- muri laterali tagliati: massa in ombra e conci sulla faccia di sezione
    for s in (-1, 1):
        xa, xb = (INT, LARGO / 2) if s > 0 else (-LARGO / 2, -INT)
        vs, fs = scatola(xb - xa, Y_FONDO - Y_TAGLIO, CORNICE[0])
        c.aggiungi(vs, fs, malta, M=T(((xa + xb) / 2, (Y_TAGLIO + Y_FONDO) / 2, CORNICE[0] / 2)))
        z = 0.0
        fila = 0
        while z < CORNICE[0] - 0.05:
            h = min(0.6, CORNICE[0] - z)
            if fila % 2 == 0:
                concio(xa, xb, z, z + h, Y_TAGLIO, Y_TAGLIO + 0.06)
            else:
                xm = (xa + xb) / 2 + rnd.uniform(-0.08, 0.08)
                concio(xa, xm, z, z + h, Y_TAGLIO, Y_TAGLIO + 0.06)
                concio(xm, xb, z, z + h, Y_TAGLIO, Y_TAGLIO + 0.06)
            z += h
            fila += 1

    # --- pavimento a terra (lastra di pietra tagliata) e solaio di legno della cella
    vs, fs = scatola(2 * INT, Y_FONDO - Y_TAGLIO, PAV0)
    c.aggiungi(vs, fs, pietra2, M=T((0, (Y_TAGLIO + Y_FONDO) / 2, PAV0 / 2)))
    vs, fs = scatola(2 * INT, Y_MURO - Y_TAGLIO, SOLAIO[1] - SOLAIO[0])
    c.aggiungi(vs, fs, legno, M=T((0, (Y_TAGLIO + Y_MURO) / 2, sum(SOLAIO) / 2)))
    for k in range(7):                                    # teste delle travi sotto il solaio
        x = -INT + 0.35 + k * (2 * INT - 0.7) / 6
        vs, fs = scatola(0.32, Y_MURO - Y_TAGLIO + 0.02, 0.32, smusso=0.02)
        c.aggiungi(vs, fs, trave, M=T((x, (Y_TAGLIO + Y_MURO) / 2, SOLAIO[0] - 0.16)))
    # trave del castello con due saettoni per parte
    vs, fs = scatola(2 * INT, Y_MURO - Y_TAGLIO, TRAVE[1] - TRAVE[0], smusso=0.03)
    c.aggiungi(vs, fs, legno, M=T((0, (Y_TAGLIO + Y_MURO) / 2, sum(TRAVE) / 2)))
    for s in (-1, 1):
        x0 = s * INT
        vs, fs = tubo([(x0, Y_MURO - 0.2, TRAVE[0] - 1.1), (x0 - s * 0.9, Y_MURO - 0.2, TRAVE[0] + 0.02)], [0.12, 0.12], lati=4,
                      rot0=math.pi / 4)
        c.aggiungi(vs, fs, trave, M=Matrix.Identity(4))
    # scala a pioli appoggiata al muro (da terra al solaio)
    for dx in (-0.22, 0.22):
        vs, fs = tubo([(-3.35 + dx, 1.2, PAV0), (-3.35 + dx, 0.95, SOLAIO[0])], [0.05, 0.05], lati=4,
                      rot0=math.pi / 4)
        c.aggiungi(vs, fs, legno)
    for k in range(1, 12):
        t = k / 12
        zz = PAV0 + (SOLAIO[0] - PAV0) * t
        yy = 1.2 + (0.95 - 1.2) * t
        vs, fs = tubo([(-3.6, yy, zz), (-3.1, yy, zz)], [0.035, 0.035], lati=4)
        c.aggiungi(vs, fs, legno)

    # --- cornice e tetto a capanna in sezione (falde di coppi, catena e monaco)
    vs, fs = scatola(LARGO + 0.5, Y_FONDO - Y_TAGLIO + 0.3, CORNICE[1] - CORNICE[0], smusso=0.03)
    c.aggiungi(vs, fs, pietra2, M=T((0, (Y_TAGLIO + Y_FONDO) / 2, sum(CORNICE) / 2)))
    colmo = 16.0
    ab = LARGO / 2 + 0.45
    for s in (-1, 1):
        poly = [(s * ab, CORNICE[1] - 0.05), (s * (ab - 0.05), CORNICE[1] + 0.22), (0.0, colmo),
                (0.0, colmo - 0.32)]
        if s < 0:
            poly = list(reversed(poly))
        vs, fs = prisma(poly, Y_FONDO - Y_TAGLIO + 0.4)
        c.aggiungi(vs, fs, tetto, M=T((0, (Y_TAGLIO + Y_FONDO) / 2, 0)))
    vs, fs = prisma([(-ab + 0.3, CORNICE[1]), (ab - 0.3, CORNICE[1]), (0, colmo - 0.32)], 0.1)
    c.aggiungi(vs, fs, malta, M=T((0, Y_MURO + 0.1, 0)))
    vs, fs = scatola(0.22, 0.25, colmo - 0.32 - CORNICE[1])
    c.aggiungi(vs, fs, legno, M=T((0, Y_MURO - 0.2, (colmo - 0.32 + CORNICE[1]) / 2)))

    # --- corde di canapa con le maniglie colorate (dalla ruota di ogni campana fino al pollice)
    for cp in posizioni_campane():
        d = cp["d"]
        xr = CORSIE[CAMPANE.index((cp["nome"], cp["h"], cp["fascia"]))]
        ztop = cp["z"] + d["perno"]
        ztop -= 0.07
        pts = [(xr, 0.0, ztop), (xr, 0.1, SOLAIO[0] + 0.5), (xr, 0.2, MANIGLIA[1] + 0.3),
               (xr, 0.2, MANIGLIA[0] - 0.35)]
        vs, fs = tubo(pts, [0.035] * 4, lati=6)
        c.aggiungi(vs, fs, canapa)
        man = materiale("maniglia_" + cp["fascia"], cp["fascia"], rough=0.8)
        vs, fs = tornio([(0, 0), (0.0, 0.06), (0.08, 0.095), (MANIGLIA[1] - MANIGLIA[0] - 0.08, 0.095),
                         (MANIGLIA[1] - MANIGLIA[0], 0.06), (MANIGLIA[1] - MANIGLIA[0], 0)], seg=8)
        c.aggiungi(vs, fs, man, M=T((xr, 0.2, MANIGLIA[0])))
        # asola in fondo alla corda
        vs, fs = tubo(arco((xr, 0.2, MANIGLIA[0] - 0.5), 0.13, 90, 450, 8), [0.03] * 9, lati=4)
        c.aggiungi(vs, fs, canapa)
    return c


# ---------------------------------------------------------------------------
# LA PIAZZA DEL BORGO (plastico per la fascia in basso)
# ---------------------------------------------------------------------------
PIANO = 0.9
CASE = [  # x0, x1, piani, colore della facciata
    (-4.5, -2.3, 2, "rosa"), (-2.3, 0.1, 3, "sole"), (0.1, 2.1, 2, "salvia"), (2.1, 4.5, 3, "crema"),
]
Y_CASE = 1.2
OSTE = (3.55, 0.22)        # x della finestra dell'oste e quota del davanzale


def piazza(chiusa=False):
    c = Costruttore()
    rnd = random.Random(11)
    selc = materiale("selciato", "muro", rough=0.95)
    selc2 = materiale("ciottoli", "selciato", rough=0.95)
    tetto = materiale("tetti", "corallo", rough=0.7)
    vetro = materiale("finestre", "notte", rough=0.3)
    davan = materiale("davanzali", "crema", rough=0.7)
    legno = materiale("legno", "legno", rough=0.8)
    pietra = materiale("fontana", "pietra", rough=0.8)
    acqua = materiale("acqua", "turchese", rough=0.15, emis=0.15)
    pers = materiale("persiane", "persiane", rough=0.7)
    luce = materiale("osteria_luce", "sole", rough=0.6, emis=1.5)
    bandierine = [materiale("bandierina_" + n, n, rough=0.6) for n in ("corallo", "sole", "turchese", "viola", "salvia")]
    filo = materiale("filo", "ombra", rough=0.8)

    # --- selciato
    vs, fs = scatola(LARGO, 5.0, 0.1)
    c.aggiungi(vs, fs, selc, M=T((0, 0, -0.05)))
    fx, fy = 0.0, -0.45                    # centro della fontana
    for k in range(16):                    # anello di lastre attorno alla fontana
        a0, a1 = 2 * math.pi * k / 16 + 0.02, 2 * math.pi * (k + 1) / 16 - 0.02
        r0, r1 = 1.0, 1.4
        cont = [(fx + r0 * math.cos(a0), fy + r0 * math.sin(a0)), (fx + r1 * math.cos(a0), fy + r1 * math.sin(a0)),
                (fx + r1 * math.cos(a1), fy + r1 * math.sin(a1)), (fx + r0 * math.cos(a1), fy + r0 * math.sin(a1))]
        vs, fs = lastra(cont, 0.03)
        c.aggiungi(vs, fs, selc2, M=T((0, 0, 0.0)))
    for _ in range(26):                    # ciottoli sparsi
        x, y = rnd.uniform(-4.2, 4.2), rnd.uniform(-2.3, 1.0)
        if math.hypot(x - fx, y - fy) < 1.6:
            continue
        r = rnd.uniform(0.12, 0.2)
        cont = [(x + r * math.cos(2 * math.pi * i / 6 + 0.3), y + r * 0.8 * math.sin(2 * math.pi * i / 6 + 0.3)) for i in range(6)]
        vs, fs = lastra(cont, 0.025)
        c.aggiungi(vs, fs, selc2)

    # --- case a 2-3 piani lungo il fondo
    def finestra(x, z, y, verso=(0, -1), larga=0.32, alta=0.42):
        # verso = normale della facciata nel piano (x, y)
        ang = math.degrees(math.atan2(verso[0], -verso[1]))
        M = T((x, y, z)) @ Rz(ang)
        vs, fs = scatola(larga, 0.05, alta)
        c.aggiungi(vs, fs, vetro, M=M @ T((0, -0.01, alta / 2)))
        vs, fs = scatola(larga + 0.1, 0.1, 0.05)
        c.aggiungi(vs, fs, davan, M=M @ T((0, -0.04, -0.02)))

    def tetto_capanna(xc, yc, lx, ly, z, lungo_x=True):
        alt = 0.32
        if lungo_x:
            cont = [(-ly / 2 - 0.12, 0), (ly / 2 + 0.12, 0), (0, alt)]
            vs, fs = prisma(cont, lx + 0.1)
            c.aggiungi(vs, fs, tetto, M=T((xc, yc, z)) @ Rz(90))
        else:
            cont = [(-lx / 2 - 0.12, 0), (lx / 2 + 0.12, 0), (0, alt)]
            vs, fs = prisma(cont, ly + 0.1)
            c.aggiungi(vs, fs, tetto, M=T((xc, yc, z)))

    for i, (x0, x1, np_, col) in enumerate(CASE):
        fac = materiale("casa_" + col, col, rough=0.85)
        H = np_ * PIANO + 0.15
        prof = 0.9
        vs, fs = scatola(x1 - x0 - 0.02, prof, H)
        c.aggiungi(vs, fs, fac, M=T(((x0 + x1) / 2, Y_CASE + prof / 2, H / 2)))
        tetto_capanna((x0 + x1) / 2, Y_CASE + prof / 2, x1 - x0, prof, H)
        for piano in range(np_):
            zf = piano * PIANO + 0.3
            xs = [x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7]
            for k, x in enumerate(xs):
                if piano == 0 and k == 0:
                    # porta
                    vs, fs = scatola(0.4, 0.06, 0.65)
                    c.aggiungi(vs, fs, legno, M=T((x, Y_CASE - 0.01, 0.325)))
                    continue
                if i == 3 and piano == 0:
                    continue              # qui c'è la finestra dell'oste
                finestra(x, zf, Y_CASE)
    # finestra dell'oste: vano illuminato, cornice e persiane verdi (aperte o chiuse)
    ox, oz = OSTE
    lw, lh = 0.6, 0.55
    vs, fs = scatola(lw, 0.05, lh)
    c.aggiungi(vs, fs, luce, M=T((ox, Y_CASE - 0.005, oz + lh / 2)))
    vs, fs = scatola(lw + 0.12, 0.1, 0.06)
    c.aggiungi(vs, fs, davan, M=T((ox, Y_CASE - 0.04, oz - 0.02)))
    for s in (-1, 1):
        cerniera = Vector((ox + s * lw / 2, Y_CASE - 0.05, oz))
        ang = 0.0 if chiusa else 170.0
        Mp = T(cerniera) @ Rz(-s * ang)
        vs, fs = scatola(lw / 2, 0.035, lh)
        c.aggiungi(vs, fs, pers, M=Mp @ T((-s * lw / 4, -0.02, lh / 2)))
        for k in range(3):                # stecche delle persiane
            vs, fs = scatola(lw / 2 - 0.05, 0.02, 0.03)
            c.aggiungi(vs, fs, materiale("persiane_stecche", "#3E7445", rough=0.7),
                       M=Mp @ T((-s * lw / 4, -0.045, 0.12 + k * 0.15)))
    # insegna dell'osteria e due botti
    vs, fs = tubo([(4.05, Y_CASE, 1.05), (4.05, Y_CASE - 0.4, 1.05)], [0.02, 0.02], lati=4)
    c.aggiungi(vs, fs, filo)
    vs, fs = scatola(0.04, 0.32, 0.24)
    c.aggiungi(vs, fs, legno, M=T((4.05, Y_CASE - 0.28, 0.88)))
    for bx in (2.45, 2.75):
        vs, fs = tornio([(0, 0), (0, 0.12), (0.15, 0.145), (0.3, 0.12), (0.3, 0)], seg=10)
        c.aggiungi(vs, fs, legno, M=T((bx, Y_CASE - 0.25, 0)))

    # --- due alberelli tondi agli angoli davanti
    chioma = materiale("chioma", "salvia", rough=0.8)
    for x in (-3.55, 3.55):
        vs, fs = cilindro(6, 0.07, 0.05, 0.6)
        c.aggiungi(vs, fs, legno, M=T((x, -1.9, 0.3)))
        vs, fs = ico(1, 0.38)
        c.aggiungi(vs, fs, chioma, M=T((x, -1.9, 0.85)) @ Sc(1, 1, 1.15))
        vs, fs = cilindro(8, 0.3, 0.26, 0.22)
        c.aggiungi(vs, fs, materiale("vaso", "corallo", rough=0.7), M=T((x, -1.9, 0.11)))
    # --- fontana tonda
    vs, fs = tornio([(0, 0), (0, 0.85), (0.34, 0.85), (0.36, 0.78), (0.36, 0.7), (0.15, 0.7), (0.15, 0)], seg=16)
    c.aggiungi(vs, fs, pietra, M=T((fx, fy, 0)))
    vs, fs = cilindro(16, 0.71, None, 0.03)
    c.aggiungi(vs, fs, acqua, M=T((fx, fy, 0.29)))
    vs, fs = cilindro(8, 0.09, 0.07, 0.65)
    c.aggiungi(vs, fs, pietra, M=T((fx, fy, 0.3 + 0.32)))
    vs, fs = tornio([(0, 0), (0.0, 0.08), (0.1, 0.3), (0.14, 0.3), (0.14, 0)], seg=12)
    c.aggiungi(vs, fs, pietra, M=T((fx, fy, 0.9)))
    vs, fs = cilindro(12, 0.27, None, 0.02)
    c.aggiungi(vs, fs, acqua, M=T((fx, fy, 1.03)))
    vs, fs = ico(1, 0.07)
    c.aggiungi(vs, fs, acqua, M=T((fx, fy, 1.1)) @ Sc(1, 1, 1.6))
    for k in range(4):                     # zampilli che ricadono nella vasca
        a = math.pi / 4 + k * math.pi / 2
        pts = []
        for i in range(6):
            t = i / 5
            r = 0.3 + 0.32 * t
            pts.append((fx + r * math.cos(a), fy + r * math.sin(a), 1.02 + 0.12 * t - 0.82 * t * t))
        vs, fs = tubo(pts, [0.025] * 6, lati=4)
        c.aggiungi(vs, fs, acqua)

    # --- pali e festoni di bandierine triangolari
    pali = [(-4.15, -2.25), (4.15, -2.25)]
    for x, y in pali:
        vs, fs = cilindro(6, 0.05, 0.04, 2.3)
        c.aggiungi(vs, fs, legno, M=T((x, y, 1.15)))
    fili = [((-4.15, -2.25, 2.25), (2.9, Y_CASE - 0.02, 2.55)),
            ((4.15, -2.25, 2.25), (-3.2, Y_CASE - 0.02, 1.75)),
            ((-4.15, -2.25, 2.25), (4.15, -2.25, 2.25))]
    nb = 0
    for a, b in fili:
        a, b = Vector(a), Vector(b)
        n = 12
        pts = []
        for i in range(n + 1):
            t = i / n
            p = a.lerp(b, t)
            p.z -= 0.45 * 4 * t * (1 - t)
            pts.append(p)
        vs, fs = tubo([tuple(p) for p in pts], [0.012] * len(pts), lati=4)
        c.aggiungi(vs, fs, filo)
        dirh = (b - a)
        ang = math.degrees(math.atan2(dirh.y, dirh.x))
        for i in range(1, n):
            p = pts[i]
            vs, fs = prisma([(-0.1, 0), (0.1, 0), (0, -0.24)], 0.012)
            c.aggiungi(vs, fs, bandierine[nb % 5], M=T(p) @ Rz(ang))
            nb += 1
    return c


# ---------------------------------------------------------------------------
# Scena, luci, render
# ---------------------------------------------------------------------------
def nuova_scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = CAMPIONI
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    return sc


def mondo(sc, colore, forza):
    w = bpy.data.worlds.new("mondo")
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lineare(colore)
    bg.inputs["Strength"].default_value = forza
    sc.world = w


def oggetto(me, M=Matrix.Identity(4), nome=None):
    ob = bpy.data.objects.new(nome or me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = M
    return ob


def luce(tipo, nome, forza, colore="#FFFFFF", direzione=None, pos=None, ang=None, size=None):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = forza
    ld.color = lineare(colore)[:3]
    if ang is not None:
        ld.angle = rad(ang)
    if size is not None:
        ld.size = size
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    if pos is not None:
        ob.location = pos
    if direzione is not None:
        ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(sc, pos, rot, orto, nome="camera"):
    cd = bpy.data.cameras.new(nome)
    cd.type = "ORTHO"
    cd.ortho_scale = orto
    cd.clip_start, cd.clip_end = 0.1, 300
    ob = bpy.data.objects.new(nome, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = [rad(a) for a in rot]
    sc.camera = ob
    return ob


def rendi(sc, percorso, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if PROVA else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


def svuota_scena():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for cm in list(bpy.data.cameras):
        bpy.data.cameras.remove(cm)
    return bpy.context.scene


def render_modelli(M):
    """Tutti i modelli affiancati su tre gradoni neutri, con luce a tre punti."""
    sc = svuota_scena()
    mondo(sc, "#E9E7EE", 0.5)
    c = Costruttore()
    pav = materiale("pavimento", "#DEDBE4", rough=0.9)
    gr = materiale("gradoni", "#D2CEDA", rough=0.9)
    vs, fs = scatola(80, 80, 0.1)
    c.aggiungi(vs, fs, pav, M=T((0, 0, -0.05)))
    Z1, Z2 = 2.05, 4.45                     # altezza dei due gradoni
    vs, fs = scatola(80, 0.2, 40)
    c.aggiungi(vs, fs, pav, M=T((0, 12, 20)))         # fondale
    vs, fs = scatola(13.4, 5.0, Z1, smusso=0.04)
    c.aggiungi(vs, fs, gr, M=T((0, 0.9, Z1 / 2)))
    vs, fs = scatola(13.4, 3.4, Z2, smusso=0.04)
    c.aggiungi(vs, fs, gr, M=T((0, 1.7, Z2 / 2)))
    oggetto(c.mesh("gradoni"))
    # gradone alto: campanile (x0,32) e piazza (x0,62)
    k = 0.32
    oggetto(M["campanile"], T((-3.9, 1.2, Z2)) @ Sc(k, k, k))
    oggetto(M["piazza"], T((2.4, 1.75, Z2)) @ Sc(0.62, 0.62, 0.62))
    # gradone di mezzo: le quattro campane ferme, la mezzana stonata e le pedine dei ballerini
    x = -5.9
    for n, h, fascia in CAMPANE:
        d = dati_campana(h)
        x += d["rl"]
        oggetto(M[n], T((x, -0.6, Z1)))
        x += d["R"] + 0.28
    oggetto(M["mezzana_stonata"], T((x + 1.0, -0.6, Z1)))
    oggetto(M["mezzana_oscilla_6"], T((x + 2.55, -0.6, Z1)))
    for i, n in enumerate(("ballerino_ferma_0", "ballerino_salto_2", "ballerino_atterra_3")):
        oggetto(M[n], T((4.5 + i * 0.62, -0.9, Z1 + (0.2 if "salto" in n else 0))) @ Sc(1.8, 1.8, 1.8))
    # davanti: le sei pose di Fra' Tobia e le cinque del piccione
    # x scelte a mano: «sollevato» allarga le gambe e «scaccia» il braccio, servono più spazio
    for x, n in zip((-5.8, -4.65, -3.25, -1.85, -0.62, 0.52), POSE_TOBIA):
        oggetto(M["tobia_" + n], T((x, -2.6, 0)))
    for i, n in enumerate(POSE_PICCIONE):
        oggetto(M["piccione_" + n], T((1.6 + i * 1.0, -2.5, 0)) @ Rz(-40) @ Sc(1.35, 1.35, 1.35))
    # luce a tre punti
    luce("SUN", "principale", 3.2, "#FFF6EA", direzione=(-0.55, 0.75, -0.7), ang=8)
    luce("SUN", "riempimento", 1.1, "#E6F0FF", direzione=(0.8, 0.6, -0.35), ang=20)
    luce("SUN", "controluce", 2.0, "#FFFFFF", direzione=(0.15, -0.9, -0.45), ang=10)
    camera(sc, (0.0, -40, 4.75 + 40 * math.tan(rad(6))), (84, 0, 0), 12.9)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


ZT = 5.6           # quota del campanile nella scena verticale


def mano_tobia(posa):
    """Punto medio fra le due mani (coordinate del modello appoggiato)."""
    p = POSE_TOBIA[posa]
    s = p["s"]
    G = Ry(p["incl"]) @ Sc(1 / math.sqrt(s), 1 / math.sqrt(s), s)
    q = Vector()
    for i, b in enumerate(("bL", "bR")):
        d, allung = p[b]
        R = Vector((0, 0, -1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        q += G @ T(SPALLA[i]) @ R @ Vector((0, 0, -0.34 * allung - 0.07))
    return q / 2


def render_scena(M, BASE):
    sc = svuota_scena()
    mondo(sc, "#FFE6C8", 0.35)
    extra = Costruttore()
    # cielo del tardo pomeriggio a fasce e colline in lontananza
    cielo = [("#6C4AB6", 21.6, 30), ("#A85A92", 18.5, 21.6), ("#FF6F59", 15.0, 18.5), ("#FF8F4A", 11.5, 15.0),
             ("#FFB040", 8.0, 11.5), ("#FFC93C", -2, 8.0)]
    for i, (col, za, zb) in enumerate(cielo):
        m = materiale("cielo_scena_%d" % i, col, rough=1.0, emis=1.0)
        vs, fs = scatola(40, 0.1, zb - za)
        extra.aggiungi(vs, fs, m, M=T((0, 30, (za + zb) / 2)))
    for i, (col, yy, zz, amp) in enumerate((("#9FD49F", 20, 7.2, 1.3), ("#7BC67E", 14, 6.2, 1.1), ("#5FAE6A", 8, 5.0, 1.0))):
        m = materiale("colline_%d" % i, col, rough=0.9)
        cont = [(-14, -2)]
        for k in range(15):
            x = -14 + 28 * k / 14
            cont.append((x, zz + amp * math.sin(k * 1.3 + i * 2.1) + 0.5 * math.sin(k * 0.6 + i)))
        cont.append((14, -2))
        vs, fs = prisma(cont, 0.2)
        extra.aggiungi(vs, fs, m, M=T((0, yy, 0)))
    # campanile
    oggetto(M["campanile"], T((0, 0, ZT)))
    # campane: campanella in oscillazione, mezzana ferma, grande che suona forte, campanone stonato
    pos = {cp["nome"]: cp for cp in posizioni_campane()}
    scelte = {"campanella": "campanella_oscilla_3", "mezzana": "mezzana", "campana-grande": "campana-grande_oscilla_2",
              "campanone": "campanone_stonata"}
    for n, cp in pos.items():
        oggetto(M[scelte[n]], T((cp["x"], 0, ZT + cp["z"] - BASE[n])))
    # piccione appollaiato sul labbro del campanone stonato (che si inclina)
    cp = pos["campanone"]
    h = cp["h"]
    Mb = T((cp["x"], 0, ZT + cp["z"] - BASE["campanone"])) @ ruota_attorno(Ry(-14), (0, 0, cp["d"]["perno"] + BASE["campanone"]))
    p = Mb @ Vector((0.05, -0.8, 0.035 * h + BASE["campanone"]))
    oggetto(M["piccione_appollaiato"], T(p) @ Ry(-14) @ Rz(-20) @ Sc(1.25, 1.25, 1.25))
    # un altro piccione in atterraggio fra la campanella e la mezzana
    cp2 = pos["mezzana"]
    oggetto(M["piccione_atterraggio"], T((cp2["x"] - 0.95, -1.0, ZT + cp2["z"] - 0.1)) @ Rz(10) @ Sc(1.25, 1.25, 1.25))
    # onde sonore del campanone stonato già nella mesh; onde dritte per la campana grande
    onda = materiale("onde_buone", "crema", rough=0.5, emis=1.2)
    cg = pos["campana-grande"]
    for s in (-1,):
        for k, r in enumerate((0.9, 1.2, 1.5)):
            pts = arco((0, 0, 0), r, -35, 35, 6)
            pts = [(s * px, py, pz) for px, py, pz in pts]
            vs, fs = tubo(pts, [0.035] * len(pts), lati=4)
            extra.aggiungi(vs, fs, onda, M=T((cg["x"] - 0.25, -1.1, ZT + cg["z"] + 0.35)) @ Ry(21))
    # Fra' Tobia appeso alla corda turchese (posa «tirata»)
    corsia = CORSIE[2]
    kt = 1.4                                        # personaggi ingranditi per leggerli sul telefono
    mano = mano_tobia("tirata") * kt
    zt = ZT + MANIGLIA[0] + 0.12 - mano.z           # le mani stringono la maniglia colorata
    assert zt > ZT + PAV0, "Tobia finirebbe sotto il pavimento"
    oggetto(M["tobia_tirata"], T((corsia - mano.x, 0.2 - mano.y, zt)) @ Sc(kt, kt, kt))
    # piccione offeso sul pavimento a sinistra, piuma a terra
    oggetto(M["piccione_offeso"], T((-1.9, -0.3, ZT + PAV0)) @ Rz(-25) @ Sc(1.25, 1.25, 1.25))
    # linea del tiro e note d'ombra che scendono sulle corde (segno pieno e tacca tratteggiata)
    zl = ZT + MANIGLIA[1] + 0.45
    lin = materiale("linea_tiro", "crema", rough=0.5, emis=0.6, alpha=0.85)
    vs, fs = scatola(2 * INT - 0.2, 0.02, 0.05)
    extra.aggiungi(vs, fs, lin, M=T((0, -0.75, zl)))
    ombra = materiale("nota_ombra", "ombra", rough=0.6, alpha=0.55)
    oro = materiale("nota_accento", "sole", rough=0.4, emis=0.6)
    v_ritardo = [0.6, 1.2, 1.8, 2.4]                 # distanza fra tacca e segno pieno (¼, ½, ¾, 1 battito)
    note = [(0, 1.0, False), (0, 2.6, True), (1, 0.6, False), (1, 2.5, True), (2, 0.0, True), (3, 0.9, False)]
    for corsia_i, quota, accento in note:
        x = CORSIE[corsia_i]
        col = CAMPANE[corsia_i][2]
        mc = materiale("segno_" + col, col, rough=0.5, emis=0.5)
        zt = zl + quota                               # tacca del tiro
        zp = zt + v_ritardo[corsia_i]                 # segno pieno: dove la campana suona
        if zp > ZT + SOLAIO[0] - 0.3:
            continue
        vs, fs = scatola(0.62, 0.02, 0.08)
        extra.aggiungi(vs, fs, mc, M=T((x, -0.8, zp)))
        for k in range(4):
            vs, fs = scatola(0.11, 0.02, 0.05)
            extra.aggiungi(vs, fs, mc, M=T((x - 0.24 + 0.16 * k, -0.8, zt)))
        vs, fs = tornio([(z * 0.42, r * 0.42) for z, r in PROFILO_ESTERNO[:-1]] + [(0.42, 0.0)], seg=12)
        extra.aggiungi(vs, fs, ombra, M=T((x, -0.82, zp + 0.06)))
        if accento:
            pts = [(x + 0.24 * math.cos(2 * math.pi * k / 12), -0.82 + 0.24 * math.sin(2 * math.pi * k / 12), zp + 0.07)
                   for k in range(13)]
            vs, fs = tubo(pts, [0.03] * 13, lati=4)
            extra.aggiungi(vs, fs, oro, M=ruota_attorno(Rx(80), (x, -0.82, zp + 0.07)))
    # polvere in sospensione nella luce (puntini crema) e fasci di luce dalle bifore
    pol = materiale("polvere", "crema", rough=1.0, emis=3.0)
    fascio = materiale("fascio_luce", "#FFE2A8", rough=1.0, emis=0.6, alpha=0.16)
    rnd = random.Random(5)
    for cx, z0 in BIFORE:
        cont = [(cx - 0.75, z0 + 2.6), (cx + 0.75, z0 + 2.6), (cx + 0.75 + 2.6, z0 - 4.2), (cx - 0.75 + 1.6, z0 - 4.2)]
        vs, fs = prisma(cont, 0.02)
        extra.aggiungi(vs, fs, fascio, M=T((0, 0.9, ZT)))
        for _ in range(16):
            t = rnd.random()
            x = cx - 0.6 + 1.2 * rnd.random() + 2.2 * t
            z = z0 + 2.4 - 6.4 * t
            if z < SOLAIO[1] - 4.0:
                continue
            vs, fs = ico(0, rnd.uniform(0.025, 0.045))
            extra.aggiungi(vs, fs, pol, M=T((x, 0.6 - rnd.random(), ZT + z)))
    oggetto(extra.mesh("scenografia"))
    # piazza in basso, vista dall'alto a 60°, con i ballerini a tempo
    k = 1.15
    P = T((0, -10, -0.4 + 2.165 * k)) @ Rx(60) @ Sc(k, k, k)
    oggetto(M["piazza"], P)
    cols = ["corallo", "sole", "turchese", "viola", "salvia", "rosa", "notte"]
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2
        r = 1.75 + 0.25 * (i % 2)
        x, y = 0.0 + r * math.cos(a) * 1.25, -0.45 + r * math.sin(a) * 0.62
        posa = ["ferma", "salto", "atterra"][i % 3]
        dz = 0.18 if posa == "salto" else 0.0
        oggetto(M["ballerino_%s_%d" % (posa, i % len(cols))], P @ T((x, y, dz)))
    # coriandoli sopra la piazza
    for i in range(36):
        col = cols[i % 5]
        m = materiale("coriandolo_" + col, col, rough=0.6, emis=0.2)
        vs, fs = scatola(0.09, 0.01, 0.06)
        cr = Costruttore()
        cr.aggiungi(vs, fs, m)
        oggetto(cr.mesh("coriandolo"), T((rnd.uniform(-4.5, 4.5), -12, rnd.uniform(1.0, 5.8))) @ Ry(rnd.uniform(0, 180)) @ Rx(rnd.uniform(0, 90)))
    # luci: sole basso del tardo pomeriggio da sinistra, riempimento freddo, bagliore dalle bifore
    luce("SUN", "sole", 3.2, "#FFE3B8", direzione=(0.55, 0.55, -0.55), ang=6)
    luce("SUN", "riempimento", 0.8, "#DDE6FF", direzione=(-0.6, 0.7, -0.3), ang=30)
    for cx, z0 in BIFORE:
        luce("AREA", "bifora", 120, "#FFC07A", pos=(cx, 1.2, ZT + z0 + 1.2), size=1.5,
             direzione=(0.2, -1.0, -0.6))
    camera(sc, (0, -40, 10.6), (90, 0, 0), 22)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for a in list(bpy.data.armatures):
        bpy.data.armatures.remove(a)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def esporta(oggetti, nome):
    for ob in bpy.context.scene.objects:
        ob.select_set(False)
    for ob in oggetti:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_animations=False,
                              export_morph=True, export_skins=True, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for ob in oggetti if ob.type == "MESH" for p in ob.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def con_shape_key(nome, base, pose):
    """Oggetto in metri con le pose come shape key (stessa topologia della base)."""
    me = base.mesh(nome)
    me.transform(Matrix.Scale(S, 4))
    ob = oggetto(me, nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np_, cp in pose.items():
            assert len(cp.v) == len(base.v), np_
            k = ob.shape_key_add(name=np_, from_mix=False)
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p) * S
    return ob


OSSA_TOBIA = {  # osso: (testa, coda, padre)
    "radice": ((0, 0, 0), (0, 0, 0.3), None),
    "corpo": ((0, 0, 0.3), COLLO, "radice"),
    "testa": (COLLO, (0, 0, Z0 + 1.72), "corpo"),
    "braccio.L": (SPALLA[0], None, "corpo"),
    "braccio.R": (SPALLA[1], None, "corpo"),
    "gamba.L": (ANCA[0], (ANCA[0][0], ANCA[0][1], 0.05), "radice"),
    "gamba.R": (ANCA[1], (ANCA[1][0], ANCA[1][1], 0.05), "radice"),
}


def esporta_tobia(base, pose):
    """Fra' Tobia con 7 ossa (pesi rigidi) e le pose come shape key."""
    ob = con_shape_key("protagonista", base, pose)
    arm = bpy.data.armatures.new("rig_tobia")
    ar = oggetto(arm, nome="rig_tobia")
    bpy.context.view_layer.objects.active = ar
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    pb = POSE_TOBIA["pronto"]
    for n, (h, t, padre) in OSSA_TOBIA.items():
        b = arm.edit_bones.new(n)
        b.head = Vector(h) * S
        if t is None:                                  # le braccia puntano verso la mano
            d, allung = pb["bL"] if n.endswith(".L") else pb["bR"]
            t = Vector(h) + Vector(d).normalized() * 0.34 * allung
        b.tail = Vector(t) * S
        eb[n] = b
    for n, (h, t, padre) in OSSA_TOBIA.items():
        if padre:
            eb[n].parent = eb[padre]
    bpy.ops.object.mode_set(mode="OBJECT")
    gruppi = {}
    for i, g in enumerate(base.g):
        gruppi.setdefault(g, []).append(i)
    for g, idx in gruppi.items():
        vg = ob.vertex_groups.new(name=g)
        vg.add(idx, 1.0, "REPLACE")
    ob.parent = ar
    mod = ob.modifiers.new("Armatura", "ARMATURE")
    mod.object = ar
    return esporta([ar, ob], "protagonista")


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    nuova_scena()
    BASE = {}             # di quanto è stato alzato ogni modello per avere z minima = 0

    def appoggia_pose(nome, base, pose):
        dz = -min(p[2] for p in base.v)
        BASE[nome] = dz
        sposta(base, dz)
        for c in pose.values():
            sposta(c, dz)
        return base, pose

    # --- costruzione
    tob = {n: tobia(n) for n in POSE_TOBIA}
    tob_base, tob_pose = appoggia_pose("protagonista", tob["pronto"], {n: c for n, c in tob.items() if n != "pronto"})
    pic = {n: piccione(n) for n in POSE_PICCIONE}
    pic_base, pic_pose = appoggia_pose("piccione", pic["appollaiato"], {n: c for n, c in pic.items() if n != "appollaiato"})
    camp = {}
    for n, h, fascia in CAMPANE:
        pose = {"oscilla_%d" % (i + 1): campana(h, fascia, angolo=a) for i, a in enumerate(OSCILLA)}
        pose["stonata"] = campana(h, fascia, "stonata")
        camp[n] = appoggia_pose(n, campana(h, fascia), pose)
    ball = appoggia_pose("ballerino", ballerino("ferma"), {"salto": ballerino("salto"), "atterra": ballerino("atterra")})
    tor = campanile()
    BASE["campanile"] = 0.0
    pz = appoggia_pose("piazza", piazza(False), {"persiane_chiuse": piazza(True)})

    # --- mesh per i render
    M = {}
    for n, c in tob.items():
        M["tobia_" + n] = c.mesh("tobia_" + n)
    for n, c in pic.items():
        M["piccione_" + n] = c.mesh("piccione_" + n)
    for n, (b, pose) in camp.items():
        M[n] = b.mesh(n)
        for pn, c in pose.items():
            M[n + "_" + pn] = c.mesh(n + "_" + pn)
    cols = ["corallo", "sole", "turchese", "viola", "salvia", "rosa", "notte"]
    for posa in ("ferma", "salto", "atterra"):
        for i, col in enumerate(cols):
            M["ballerino_%s_%d" % (posa, i)] = ballerino(posa, col).mesh("ballerino")
    M["campanile"] = tor.mesh("campanile")
    M["piazza"] = pz[0].mesh("piazza")

    render_modelli(M)
    render_scena(M, BASE)

    # --- esportazione
    report = {}
    pulisci_oggetti()
    report["protagonista"] = esporta_tobia(tob_base, tob_pose)
    pulisci_oggetti()
    report["piccione"] = esporta([con_shape_key("piccione", pic_base, pic_pose)], "piccione")
    for n, (b, pose) in camp.items():
        pulisci_oggetti()
        report[n] = esporta([con_shape_key(n, b, pose)], n)
    pulisci_oggetti()
    report["ballerino"] = esporta([con_shape_key("ballerino", ball[0], ball[1])], "ballerino")
    pulisci_oggetti()
    report["campanile"] = esporta([con_shape_key("campanile", tor, None)], "campanile")
    pulisci_oggetti()
    report["piazza"] = esporta([con_shape_key("piazza", pz[0], pz[1])], "piazza")
    print("TRIANGOLI:", report)


if __name__ == "__main__":
    main()
