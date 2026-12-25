"""
Il Dentista dei Draghi - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo-glb     # salta i render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Si modella in unità di gioco: la dottoressa è alta 1, un canino 1,8, un muso di drago è largo 10
e alto circa 17 (la larghezza dello schermo del telefono). Il davanti è sempre -Y, l'alto +Z.

I draghi sono fatti a pezzi (cranio, occhi, palpebre, sopracciglia, narici, gola, mandibola,
lingua): drago(nome, espressione) li restituisce in un dizionario, tutti nello stesso riferimento,
così il gioco può sovrapporre i fotogrammi e muoverli da soli. I denti sono a parte:
posti_denti(...) dice dove va ciascuno. Le pose di uno stesso pezzo hanno la stessa topologia
e nei .glb diventano shape key (morph target).

L'arancio brace #FF7A2F si usa solo per il pericolo di fuoco (narici accese, fumo, fiammata).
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
SOLO_RENDER = "--solo-render" in sys.argv
SOLO_GLB = "--solo-glb" in sys.argv
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]
os.makedirs(USCITA, exist_ok=True)

CAMPIONI = 16 if PROVA else 56
rad = math.radians

# Palette «Caverna di cristallo»
COL = {
    "roccia": "#241B3A", "notte": "#3A2E5C", "acqua": "#4FD1C5", "ametista": "#9B6BDF",
    "giada": "#3FA67A", "ventre": "#BFE3A0", "viola": "#7A4FBF", "magenta": "#C64FA8",
    "rosso": "#A83246", "lingua": "#E8638C", "ottone": "#D4A24C", "avorio": "#FFF8E1",
    "tartaro": "#9A9B4E", "giallo": "#F5D547", "brace": "#FF7A2F", "gola": "#5B1F3F",
    # propri dei singoli modelli
    "pelle": "#C98F6B", "treccia": "#EDE7DA", "camice": "#6FD6C6", "stivali": "#3A2E5C",
    "fuliggine": "#2B2533", "setole": "#F7F3E8", "acciaio": "#B9C4CE", "schiuma": "#E9FFFB",
    "muschio": "#8FB58A", "oro": "#F2C14E", "elmo": "#8FA3B5", "legno": "#8A5A3C",
    "fiamma": "#FFE08A", "fiamma_rossa": "#C93A3A", "ombra": "#2B2533", "gengiva": "#B8446E",
    "buio": "#2A0D20", "roccia2": "#33284F", "roccia3": "#4A3C73", "cuoio": "#6B4630",
}


def lineare(h):
    """Da colore esadecimale sRGB a RGBA lineare (quello che vuole il Principled)."""
    h = COL.get(h, h).lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


_MAT = {}


def materiale(nome, colore, rough=0.65, metal=0.0, emis=0.0):
    """Materiale Principled a colore pieno (riusato se esiste già)."""
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = lineare(colore)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emis:
        bsdf.inputs["Emission Color"].default_value = lineare(colore)
        bsdf.inputs["Emission Strength"].default_value = emis
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m


def materiale_contorno_render():
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno"
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(inv.outputs[0], mx.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lineare("ombra")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare("ombra")
    _MAT[nome] = m
    return m


def materiale_contorno_glb():
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb", "ombra", rough=1.0)
    m.use_backface_culling = True
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce e materiali
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.mats, self.bordo = [], [], [], [], []

    def aggiungi(self, verts, facce, mat, M=None, contorno=True):
        o = len(self.v)
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
        for k, fa in enumerate(facce):
            mm = mat(k, fa) if callable(mat) else mat      # mat può scegliere il colore faccia per faccia
            if mm not in self.mats:
                self.mats.append(mm)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mm))
            self.bordo.append(contorno)
        return o

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore (con i suoi materiali e i flag di contorno)."""
        o = len(self.v)
        for p in altro.v:
            self.v.append(tuple(M @ Vector(p)) if M is not None else tuple(p))
        for fa, mi, b in zip(altro.f, altro.m, altro.bordo):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mat))
            self.bordo.append(b)

    def trasforma(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        return self

    def zmin(self):
        return min(p[2] for p in self.v)

    def appoggia(self, dz=None):
        """Porta l'origine alla base: z minima = 0 (o sposta di -dz se dato)."""
        z = self.zmin() if dz is None else dz
        self.v = [(p[0], p[1], p[2] - z) for p in self.v]
        return self

    def contorna(self, spess):
        """Contorno scuro: Solidify (offset +1, normali invertite, senza bordo) applicato
        alle sole facce marcate; del risultato si tiene il guscio esterno, materiale «contorno»."""
        idx = [i for i, b in enumerate(self.bordo) if b]
        if not idx:
            return self
        uso = sorted({vi for i in idx for vi in self.f[i]})
        mappa = {vi: k for k, vi in enumerate(uso)}
        me = bpy.data.meshes.new("_tmp_contorno")
        me.from_pydata([self.v[i] for i in uso], [], [[mappa[vi] for vi in self.f[i]] for i in idx])
        me.materials.append(bpy.data.materials.new("_a"))
        me.materials.append(bpy.data.materials.new("_b"))
        ob = bpy.data.objects.new("_tmp_contorno", me)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("contorno", "SOLIDIFY")
        mod.thickness = spess
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.use_even_offset = True
        mod.material_offset = 1
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        em = ev.to_mesh()
        vs = [tuple(v.co) for v in em.vertices]
        fs, usati = [], set()
        for p in em.polygons:
            if p.material_index == 1:
                fs.append(list(p.vertices))
                usati.update(p.vertices)
        ri = {vi: k for k, vi in enumerate(sorted(usati))}
        vs2 = [vs[vi] for vi in sorted(usati)]
        fs2 = [[ri[vi] for vi in fa] for fa in fs]
        ev.to_mesh_clear()
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        self.aggiungi(vs2, fs2, materiale_contorno_render(), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            if per_glb and m.name == "contorno":
                m = materiale_contorno_glb()
            me.materials.append(m)
        for p, mi in zip(me.polygons, self.m):
            p.material_index = mi
            p.use_smooth = False
        me.update()
        return me

    def triangoli(self):
        return sum(len(fa) - 2 for fa in self.f)


def da_bm(bm, normali=True):
    if normali:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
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


def scatola(sx, sy, sz):
    """Parallelepipedo centrato nell'origine."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return da_bm(bm)


def tornio(profilo, seg=8, sfasa=0.5, torsione=0.0):
    """Solido di rotazione attorno a z. profilo = [(z, r)], r = 0 ai poli.
    torsione: sfasamento (in segmenti) aggiunto a ogni anello."""
    v, f, anelli = [], [], []
    for j, (z, r) in enumerate(profilo):
        if r == 0:
            anelli.append([len(v)])
            v.append((0, 0, z))
        else:
            idx = []
            for k in range(seg):
                a = 2 * math.pi * (k + sfasa + torsione * j) / seg
                idx.append(len(v))
                v.append((r * math.cos(a), r * math.sin(a), z))
            anelli.append(idx)
    if len(anelli[0]) > 1:
        f.append(list(reversed(anelli[0])))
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
    if len(anelli[-1]) > 1:
        f.append(list(anelli[-1]))
    return v, f


def tubo(percorso, raggi, lati=6, piatto=1.0):
    """Tubo chiuso lungo una polilinea (trasporto parallelo del riferimento).
    piatto < 1 schiaccia la sezione."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    if not hasattr(raggi, "__len__"):
        raggi = [raggi] * n
    T_ = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(T_[0].z) < 0.9 else Vector((1, 0, 0))
    N = (ref - T_[0] * ref.dot(T_[0])).normalized()
    v, f = [], []
    for i in range(n):
        if i > 0:
            asse = T_[i - 1].cross(T_[i])
            if asse.length > 1e-6:
                N = Matrix.Rotation(T_[i - 1].angle(T_[i]), 3, asse.normalized()) @ N
            N = (N - T_[i] * N.dot(T_[i])).normalized()
        B = T_[i].cross(N)
        for k in range(lati):
            a = 2 * math.pi * (k + 0.5) / lati
            v.append(tuple(pts[i] + (N * math.cos(a) * piatto + B * math.sin(a)) * raggi[i]))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
    f.append(list(reversed(range(lati))))
    f.append([(n - 1) * lati + k for k in range(lati)])
    return v, f


def prisma(contorno, spess):
    """Estrude un contorno 2D (x, z) lungo y, centrato in y = 0."""
    n = len(contorno)
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    f = [list(range(n)), list(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        f.append([i, j, j + n, i + n])
    return v, f


def quad(a, b, c, d):
    return [a, b, c, d], [[0, 1, 2, 3]]


T = Matrix.Translation


def Sc(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def Rx(g):
    return Matrix.Rotation(rad(g), 4, "X")


def Ry(g):
    return Matrix.Rotation(rad(g), 4, "Y")


def Rz(g):
    return Matrix.Rotation(rad(g), 4, "Z")


def attorno(p, R):
    """Rotazione R attorno al punto p."""
    p = Vector(p)
    return T(p) @ R @ T(-p)


def asta(a, b, r, lati=6):
    """Cilindretto da a a b (per barre, braccia, pali)."""
    return tubo([a, b], r, lati)


def ik(A, C, l1, l2, polo):
    """Due segmenti (spalla-gomito-mano, anca-ginocchio-piede): posizione del gomito/ginocchio."""
    A, C, polo = Vector(A), Vector(C), Vector(polo)
    d = (C - A).length
    d = max(min(d, (l1 + l2) * 0.999), 1e-4)
    dirz = (C - A).normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    n = polo - dirz * polo.dot(dirz)
    n = n.normalized() if n.length > 1e-6 else Vector((0, 1, 0))
    B = A + dirz * a + n * h
    C2 = A + dirz * d
    return B, C2


def da_modificatore(v, f, tipo, **par):
    """Applica un modificatore a una mesh temporanea e restituisce vertici e facce."""
    me = bpy.data.meshes.new("_tmp_mod")
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new("_tmp_mod", me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("m", tipo)
    for k, val in par.items():
        setattr(mod, k, val)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    em = ev.to_mesh()
    vs = [tuple(x.co) for x in em.vertices]
    fs = [list(p.vertices) for p in em.polygons]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return vs, fs


# ---------------------------------------------------------------------------
# Scena, luci, camera, render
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
    sc.cycles.max_bounces = 4
    sc.cycles.transparent_max_bounces = 16
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    return sc


def svuota_scena():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for cm in list(bpy.data.cameras):
        bpy.data.cameras.remove(cm)
    return bpy.context.scene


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


def luce(nome, forza, colore="#FFFFFF", direzione=(0, 0, -1), ang=5):
    ld = bpy.data.lights.new(nome, "SUN")
    ld.energy = forza
    ld.color = lineare(colore)[:3]
    ld.angle = rad(ang)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(sc, pos, guarda, orto=None, lente=35, nome="camera"):
    cd = bpy.data.cameras.new(nome)
    if orto:
        cd.type = "ORTHO"
        cd.ortho_scale = orto
    else:
        cd.lens = lente
    cd.clip_start, cd.clip_end = 0.1, 300
    ob = bpy.data.objects.new(nome, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(guarda) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    return ob


def rendi(sc, percorso, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if PROVA else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


# ---------------------------------------------------------------------------
# Aiuti per questo gioco
# ---------------------------------------------------------------------------
def pot(x, e):
    """Potenza che tiene il segno (superellissi)."""
    return math.copysign(abs(x) ** e, x)


def loft(anelli, chiuso=True, tappo_inizio=False, tappo_fine=False):
    """Unisce anelli di punti con lo stesso numero di vertici."""
    v, f = [], []
    n = len(anelli[0])
    for a in anelli:
        v.extend(tuple(p) for p in a)
    for i in range(len(anelli) - 1):
        for k in range(n if chiuso else n - 1):
            a, b = i * n + k, i * n + (k + 1) % n
            f.append([a, b, b + n, a + n])
    if tappo_inizio:
        f.append(list(reversed(range(n))))
    if tappo_fine:
        o = (len(anelli) - 1) * n
        f.append([o + k for k in range(n)])
    return v, f


def raddrizza(v, f):
    """Normali coerenti verso l'esterno (serve al guscio del contorno)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    for fa in f:
        bm.faces.new([vs[i] for i in fa])
    return da_bm(bm)


def sfumature(nome, colore, passo=0.07, rough=0.65, seme=1):
    """Tre toni vicini dello stesso colore, scelti faccia per faccia: dà vita alle facce piatte."""
    base = [int(COL.get(colore, colore).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    toni = []
    for j, k in enumerate((1.0, 1.0 - passo, 1.0 + passo)):
        h = "#" + "".join("%02X" % max(0, min(255, round(c * k))) for c in base)
        toni.append(materiale("%s_%d" % (nome, j), h, rough=rough))

    def scegli(k, fa):
        return toni[random.Random(seme * 7919 + k).choice((0, 0, 1, 2))]
    return scegli


def goccia(r, h, seg=6):
    """Goccia lungo +z, dalla base alla punta (fiamme, ciuffi)."""
    return tornio([(0.0, 0.0), (0.18 * h, 0.75 * r), (0.4 * h, r), (0.7 * h, 0.55 * r), (h, 0.0)], seg)


def verso(d):
    """Rotazione che porta +z sulla direzione d."""
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()


SPESS = 0.022       # contorno scuro dei modelli piccoli


# ---------------------------------------------------------------------------
# DENTI: canino, incisivo, molare (origine alla base, punta verso +z, davanti a -y)
# ---------------------------------------------------------------------------
# sezioni: (z, centro x, larghezza, profondità, esponente: 1 = ellisse, <1 = squadrato)
SEZIONI = {
    "incisivo": [(0.0, 0.0, 0.70, 0.56, 0.7), (0.35, 0.0, 0.84, 0.60, 0.65), (0.8, 0.0, 0.94, 0.46, 0.6),
                 (1.1, 0.0, 0.94, 0.26, 0.6), (1.2, 0.0, 0.82, 0.14, 0.7)],
    "canino": [(0.0, 0.0, 0.84, 0.80, 0.9), (0.4, 0.0, 0.92, 0.84, 0.9), (0.9, 0.04, 0.70, 0.64, 1.0),
               (1.35, 0.13, 0.42, 0.40, 1.0), (1.8, 0.28, 0.06, 0.06, 1.0)],
    "molare": [(0.0, 0.0, 1.14, 0.96, 0.62), (0.4, 0.0, 1.36, 1.12, 0.6), (0.85, 0.0, 1.40, 1.18, 0.58),
               (1.05, 0.0, 1.24, 1.02, 0.6)],
}
ALTEZZA = {"incisivo": 1.2, "canino": 1.8, "molare": 1.4}
LATI_DENTE = 12


def _sezione(tipo, z):
    S_ = SEZIONI[tipo]
    z = max(S_[0][0], min(S_[-1][0], z))
    for a, b in zip(S_[:-1], S_[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a, b)]


def punto_dente(tipo, ang, z):
    """Punto e normale sulla superficie del dente (angolo in gradi, -90 = davanti)."""
    def p(a, zz):
        _, cx, w, d, e = _sezione(tipo, zz)
        return Vector((cx + w / 2 * pot(math.cos(rad(a)), e), d / 2 * pot(math.sin(rad(a)), e), zz))
    P = p(ang, z)
    n = (p(ang + 4, z) - p(ang - 4, z)).cross(p(ang, z + 0.05) - p(ang, z - 0.05)).normalized()
    if n.dot(Vector((P.x, P.y, 0))) < 0:
        n = -n
    return P, n


def dente(tipo, versione="lucido", pulito=None, specchio=False, contorno=SPESS):
    """versione: lucido | tartaro | oro.
    pulito: funzione(punto) -> True dove il tartaro è già stato strofinato via."""
    c = Costruttore()
    if versione == "oro":
        smalto = materiale("dente_oro", "oro", rough=0.28, metal=0.35)
    elif versione == "tartaro" and pulito is None:
        smalto = materiale("dente_sporco", "#D9CF9C", rough=0.8)
    else:
        smalto = materiale("dente_avorio", "avorio", rough=0.22)
    anelli = []
    for z, cx, w, d, e in SEZIONI[tipo]:
        anelli.append([(cx + w / 2 * pot(math.cos(a), e), d / 2 * pot(math.sin(a), e), z)
                       for a in [2 * math.pi * (k + 0.5) / LATI_DENTE for k in range(LATI_DENTE)]])
    vs, fs = raddrizza(*loft(anelli, tappo_inizio=True, tappo_fine=True))
    sporco = materiale("dente_sporco", "#D9CF9C", rough=0.8)
    if pulito is not None and versione == "tartaro":
        def smalto_f(k, fa):
            q = sum((Vector(vs[i]) for i in fa), Vector()) / len(fa)
            return smalto if pulito(q) else sporco
        c.aggiungi(vs, fs, smalto_f)
    else:
        c.aggiungi(vs, fs, smalto)
    if tipo == "molare":                       # quattro cuspidi
        for sx in (-1, 1):
            for sy in (-1, 1):
                v2, f2 = tornio([(-0.12, 0.0), (0.0, 0.25), (0.22, 0.17), (0.38, 0.0)], 6)
                q = Vector((sx * 0.32, sy * 0.23, 1.02))
                c.aggiungi(v2, f2, smalto if pulito is None or pulito(q) else sporco, M=T(q))
    # riflesso: una scheggia bianca in alto a sinistra sulla faccia davanti
    if versione != "tartaro" or pulito is not None:
        zr = {"incisivo": 0.62, "canino": 0.62, "molare": 0.6}[tipo]
        p, n = punto_dente(tipo, -112, zr)
        if pulito is None or pulito(p):
            v2, f2 = tornio([(-0.03, 0.0), (0.0, 0.085), (0.02, 0.0)], 6)
            bianco = materiale("riflesso", "#FFFFFF", rough=0.1, emis=0.5)
            c.aggiungi(v2, f2, bianco, M=T(p) @ Matrix.Rotation(rad(12), 4, "Y") @ verso(n) @ Sc(0.75, 2.3, 1), contorno=False)
    if contorno:
        c.contorna(contorno)
    if versione == "tartaro":                  # scaglie di tartaro, una sopra l'altra come tegole
        rnd = random.Random({"incisivo": 3, "canino": 5, "molare": 8}[tipo])
        toni = [materiale("tartaro_a", "tartaro", rough=0.95), materiale("tartaro_b", "#83853B", rough=0.95),
                materiale("tartaro_c", "#B3B263", rough=0.95)]
        alt = SEZIONI[tipo][-1][0]
        righe = [0.1, 0.32, 0.54, 0.74] + ([0.9] if tipo == "canino" else [])
        for j, t in enumerate(righe):
            z0 = t * alt * 0.92
            w = _sezione(tipo, z0)[2]
            # punti a distanza costante lungo il giro visibile (il retro non si vede mai)
            giro = [(g, punto_dente(tipo, g, z0)[0]) for g in range(-215, 36, 5)]
            lungo = [0.0]
            for (_, p0), (_, p1) in zip(giro[:-1], giro[1:]):
                lungo.append(lungo[-1] + (p1 - p0).length)
            quante = max(4, round(lungo[-1] / 0.25))
            for k in range(quante):
                meta = lungo[-1] * (k + 0.3 + 0.4 * (j % 2) + rnd.uniform(-0.12, 0.12)) / quante
                a = giro[min(range(len(lungo)), key=lambda q: abs(lungo[q] - meta))][0]
                z = z0 + rnd.uniform(-0.05, 0.06)
                mt, r = rnd.choice(toni), rnd.uniform(0.15, 0.2) * (0.7 + 0.35 * min(1.0, w))
                gir = rnd.uniform(0, 60)
                if j == len(righe) - 1 and rnd.random() < 0.22:
                    continue                    # l'orlo alto è irregolare
                p, n = punto_dente(tipo, a, z)
                if pulito is not None and pulito(p):
                    continue
                v2, f2 = tornio([(-0.03, 0.8 * r), (0.035, r), (0.075, 0.55 * r), (0.085, 0.0)], 6)
                c.aggiungi(v2, f2, mt, M=T(p) @ verso(n + Vector((0, 0, 0.25))) @ Rz(gir), contorno=False)
    if specchio:
        c.trasforma(Sc(-1, 1, 1))
        c.f = [list(reversed(fa)) for fa in c.f]
    return c


def gufo():
    """Piccolo gufo addormentato, alto 0,7 (sta sul dente del giudizio)."""
    c = Costruttore()
    corpo = materiale("gufo_corpo", "#8A6A9E", rough=0.8)
    pancia = materiale("gufo_pancia", "#E6D6EC", rough=0.8)
    scuro = materiale("nero_morbido", "ombra", rough=0.7)
    becco = materiale("ottone", "ottone", rough=0.35, metal=0.3)
    vs, fs = tornio([(0, 0), (0.03, 0.2), (0.25, 0.28), (0.48, 0.25), (0.62, 0.17), (0.66, 0)], 8)
    c.aggiungi(vs, fs, corpo, M=Sc(1, 0.85, 1))
    vs, fs = ico(1, 0.17)
    c.aggiungi(vs, fs, pancia, M=T((0, -0.12, 0.2)) @ Sc(0.95, 0.75, 1.05), contorno=False)
    for sx in (-1, 1):
        vs, fs = cilindro(8, 0.115, None, 0.05)
        c.aggiungi(vs, fs, pancia, M=T((sx * 0.105, -0.205, 0.45)) @ Rz(sx * 18) @ Rx(90))
        # palpebra chiusa: un archetto all'ingiù
        arco_ = [(sx * 0.105 + 0.06 * math.cos(rad(a)), -0.245, 0.455 + 0.045 * math.sin(rad(a))) for a in (180, 225, 270, 315, 360)]
        vs, fs = tubo(arco_, 0.014, 4)
        c.aggiungi(vs, fs, scuro, contorno=False)
        vs, fs = cilindro(4, 0.07, 0.0, 0.16)
        c.aggiungi(vs, fs, corpo, M=T((sx * 0.15, -0.02, 0.66)) @ Ry(sx * 20))
        vs, fs = ico(1, 0.15)
        c.aggiungi(vs, fs, corpo, M=T((sx * 0.25, 0, 0.27)) @ Ry(-sx * 12) @ Sc(0.42, 0.8, 1.3))
    vs, fs = cilindro(4, 0.04, 0.0, 0.1)
    c.aggiungi(vs, fs, becco, M=T((0, -0.25, 0.39)) @ Rx(150))
    return c.contorna(0.014)


def dente_giudizio(versione="lucido", con_gufo=True):
    c = Costruttore()
    c.unisci(dente("molare", versione), Sc(1.15, 1.15, 1.0))
    if con_gufo:
        c.unisci(gufo(), T((0, -0.12, 1.2)) @ Sc(1.25, 1.25, 1.25))
    return c


# ---------------------------------------------------------------------------
# DOTTORESSA MOLARETTI (alta 1, origine ai piedi, faccia verso -y)
# ---------------------------------------------------------------------------
# mani e piedi: bersagli rispetto al corpo; occhi: scala; bocca: (larghezza, altezza, curva)
POSE_DOTTORESSA = {
    "ferma":      dict(mani=((-0.27, -0.06, 0.24), (0.27, -0.06, 0.24)), piedi=((-0.1, 0, 0), (0.1, 0, 0)),
                       occhi=1.0, bocca=(0.07, 0.012, -0.03), treccia="giu"),
    # al lavoro: abbracciata al manico, che passa a destra del corpo (x = 0,3; y = -0,12)
    "al_lavoro":  dict(mani=((0.25, -0.2, 0.33), (0.3, -0.14, 0.62)), piedi=((-0.14, 0.02, 0.03), (0.25, -0.1, 0.07)),
                       occhi=1.0, bocca=(0.075, 0.02, -0.035), treccia="onda", corpo=dict(ry=6)),
    "spaventata": dict(mani=((-0.34, -0.12, 0.62), (0.34, -0.12, 0.62)), piedi=((-0.16, 0, 0), (0.16, 0, 0)),
                       occhi=1.45, bocca=(0.05, 0.055, 0.0), treccia="su"),
    "affumicata": dict(mani=((-0.3, -0.02, 0.2), (0.3, -0.02, 0.2)), piedi=((-0.09, 0, 0), (0.09, 0, 0)),
                       occhi=1.25, bocca=(0.06, 0.012, 0.03), treccia="scoppiata"),
    "in_volo":    dict(mani=((-0.42, -0.02, 0.52), (0.42, -0.02, 0.52)), piedi=((-0.3, 0.0, 0.03), (0.3, 0.0, 0.03)),
                       occhi=1.35, bocca=(0.06, 0.05, 0.0), treccia="vento", corpo=dict(ry=-24)),
    "trionfante": dict(mani=((-0.24, -0.1, 0.27), (0.3, -0.06, 0.78)), piedi=((-0.13, 0, 0), (0.13, 0, 0)),
                       occhi=1.0, bocca=(0.09, 0.04, -0.045), treccia="onda", corpo=dict(ry=-5)),
}
TRECCE = {
    "giu":       [(0.17, 0.08, 0.66), (0.25, 0.02, 0.56), (0.27, -0.05, 0.45), (0.27, -0.08, 0.34), (0.26, -0.08, 0.25)],
    "onda":      [(-0.17, 0.08, 0.66), (-0.28, 0.06, 0.6), (-0.36, 0.05, 0.5), (-0.38, 0.04, 0.38), (-0.44, 0.04, 0.28)],
    "su":        [(0.18, 0.08, 0.66), (0.29, 0.1, 0.76), (0.32, 0.1, 0.92), (0.31, 0.1, 1.1), (0.33, 0.1, 1.23)],
    "scoppiata": [(0.17, 0.08, 0.7), (0.29, 0.05, 0.74), (0.37, 0.03, 0.67), (0.45, 0.03, 0.73), (0.52, 0.03, 0.66)],
    "vento":     [(0.18, 0.08, 0.68), (0.28, 0.12, 0.77), (0.39, 0.14, 0.81), (0.5, 0.15, 0.88), (0.61, 0.16, 0.88)],
}


def dottoressa(posa="ferma", affumicata=None):
    """La stessa topologia in tutte le pose. Nella posa «affumicata» è tutta fuliggine tranne gli occhi."""
    P = POSE_DOTTORESSA[posa]
    nera = (posa == "affumicata") if affumicata is None else affumicata

    def mt(nome, colore, **k):
        return materiale("fuliggine", "#3A333F", rough=0.95) if nera else materiale(nome, colore, **k)
    pelle, capelli = mt("pelle", "pelle", rough=0.7), mt("treccia", "treccia", rough=0.8)
    camice, tasca = mt("camice", "camice", rough=0.7), mt("tasche", "#4DB3A4", rough=0.7)
    stivali, ottone = mt("stivali", "stivali", rough=0.6), mt("ottone", "ottone", rough=0.35, metal=0.3)
    naso = mt("naso", "#D9785F", rough=0.7)
    lampadina = mt("lampadina", "#FFF3C4", rough=0.3, emis=1.6)
    lente = materiale("lente", "#F4FFFD", rough=0.15, emis=0.25)
    nero = materiale("nero_morbido", "ombra", rough=0.7)
    bocca_m = materiale("bocca", "#5A1F2C" if not nera else "#5A1F2C", rough=0.7)
    c = Costruttore()
    k = P.get("corpo", {})
    Mb = Ry(k.get("ry", 0))
    # camice: campana tonda con l'orlo largo
    vs, fs = tornio([(0.1, 0.0), (0.1, 0.21), (0.2, 0.215), (0.34, 0.185), (0.46, 0.13), (0.52, 0.06), (0.52, 0.0)], 10)
    c.aggiungi(vs, fs, camice, M=Mb @ Sc(1, 0.85, 1))
    # tasche con uno specchietto che spunta, bottoni
    for sx in (-1, 1):
        vs, fs = scatola(0.1, 0.03, 0.09)
        c.aggiungi(vs, fs, tasca, M=Mb @ T((sx * 0.1, -0.165, 0.2)) @ Rz(sx * 25), contorno=False)
    for z in (0.3, 0.38):
        vs, fs = ico(0, 0.017)
        c.aggiungi(vs, fs, ottone, M=Mb @ T((0, -0.165 + (z - 0.3) * 0.35, z)), contorno=False)
    ko = 1.0 if P["occhi"] < 1.2 else 1.1
    # testa grande (0,45), naso a patata, orecchie
    Mt = Mb @ T((0, -0.01, 0.68))
    vs, fs = sfera(10, 7, 0.225)
    c.aggiungi(vs, fs, pelle, M=Mt @ Sc(1.0, 0.92, 0.95))
    vs, fs = ico(1, 0.045)
    c.aggiungi(vs, fs, naso, M=Mt @ T((0, -0.225, -0.068)), contorno=False)
    for sx in (-1, 1):
        vs, fs = ico(1, 0.045)
        c.aggiungi(vs, fs, pelle, M=Mt @ T((sx * 0.225, 0, -0.03)))
        # ciocche bianche sulle tempie
        vs, fs = ico(1, 0.07)
        c.aggiungi(vs, fs, capelli, M=Mt @ T((sx * 0.19, -0.02, 0.05)) @ Sc(0.7, 1.3, 1.1))
        # occhiali tondi: montatura, lente, pupilla
        Mo = Mt @ T((sx * 0.092, -0.2, -0.012)) @ Rz(sx * 12) @ Sc(ko, 1, ko)
        vs, fs = cilindro(10, 0.082, None, 0.04)
        c.aggiungi(vs, fs, ottone if not nera else nero, M=Mo @ Rx(90))
        vs, fs = cilindro(10, 0.064, None, 0.03)
        c.aggiungi(vs, fs, lente, M=Mo @ T((0, -0.018, 0)) @ Rx(90), contorno=False)
        r = 0.024 if P["occhi"] < 1.2 else 0.017      # spavento: pupille piccole in occhi spalancati
        vs, fs = cilindro(8, r, None, 0.02)
        c.aggiungi(vs, fs, nero, M=Mo @ T((-sx * 0.008, -0.032, 0.0)) @ Rx(90), contorno=False)
        # sopracciglia bianche, alte nello spavento
        vs, fs = scatola(0.085, 0.025, 0.022)
        zs = 0.083 if P["occhi"] < 1.2 else 0.096
        c.aggiungi(vs, fs, capelli, M=Mt @ T((sx * 0.092, -0.235, zs)) @ Ry(sx * (8 if P["occhi"] < 1.2 else 20)), contorno=False)
    # bocca: un disco deformato (sorriso, O di spavento, smorfia)
    bw, bh, bc = P["bocca"]
    v = [(0, -0.008, bc * 0.6)]
    for i in range(10):
        a = 2 * math.pi * i / 10
        x = bw * math.cos(a)
        v.append((x, 0, bh * math.sin(a) + bc * (1 - (x / bw) ** 2)))
    f = [[0, 1 + (i + 1) % 10, 1 + i] for i in range(10)]
    c.aggiungi(v, f, bocca_m, M=Mt @ T((0, -0.207 + 0.02 * (bh > 0.03), -0.125)) @ Rx(24), contorno=False)
    # casco da minatore con tesa, cresta e lampada
    vs, fs = tornio([(0.06, 0.0), (0.06, 0.236), (0.15, 0.215), (0.24, 0.14), (0.28, 0.0)], 10)
    c.aggiungi(vs, fs, ottone, M=Mt @ T((0, 0.02, 0.05)) @ Rx(-8))
    vs, fs = tornio([(0.05, 0.0), (0.05, 0.27), (0.08, 0.265), (0.08, 0.0)], 10)
    c.aggiungi(vs, fs, ottone, M=Mt @ T((0, 0.0, 0.06)) @ Rx(-8) @ Sc(1, 1.08, 1))
    vs, fs = scatola(0.05, 0.36, 0.05)
    c.aggiungi(vs, fs, ottone, M=Mt @ T((0, 0.05, 0.29)) @ Rx(-8), contorno=False)
    vs, fs = cilindro(8, 0.06, None, 0.06)
    c.aggiungi(vs, fs, ottone, M=Mt @ T((0, -0.195, 0.22)) @ Rx(82))
    vs, fs = sfera(8, 5, 0.05)
    c.aggiungi(vs, fs, lampadina, M=Mt @ T((0, -0.225, 0.225)), contorno=False)
    # treccia: palline che calano, con il fiocco acquamarina
    chiave = [Vector(p) for p in TRECCE[P["treccia"]]]
    pts = [chiave[0]]
    for p, q in zip(chiave[:-1], chiave[1:]):
        pts += [(p + q) / 2, q]
    for i, p in enumerate(pts):
        vs, fs = ico(1, 0.075 - 0.0035 * i)
        c.aggiungi(vs, fs, capelli, M=Mb @ T(p) @ Rz(30 * i))
    d = (pts[-1] - pts[-2]).normalized()
    vs, fs = cilindro(6, 0.022, 0.05, 0.08)
    c.aggiungi(vs, fs, tasca, M=Mb @ T(pts[-1] + d * 0.055) @ verso(d))
    # braccia (maniche del camice) e mani
    for i, sx in enumerate((-1, 1)):
        spalla = Mb @ Vector((sx * 0.12, -0.01, 0.43))
        mano = Mb @ Vector(P["mani"][i])
        polo = Vector((sx, 0.2, -0.5))
        l = max(0.13, (mano - spalla).length * 0.53)
        gomito, mano = ik(spalla, mano, l, l, polo)
        vs, fs = tubo([spalla, gomito, mano], [0.052, 0.054, 0.05], 6)
        c.aggiungi(vs, fs, camice)
        vs, fs = ico(1, 0.056)
        c.aggiungi(vs, fs, pelle, M=T(mano + (mano - gomito).normalized() * 0.03))
    # gambe e stivali
    for i, sx in enumerate((-1, 1)):
        piede = Mb @ Vector(P["piedi"][i])
        anca = Mb @ Vector((sx * 0.08, 0, 0.14))
        vs, fs = tubo([anca, piede + Vector((0, 0, 0.09))], [0.06, 0.062], 6)
        c.aggiungi(vs, fs, stivali)
        inc = max(-40, min(40, (piede.x - anca.x) * 160))
        vs, fs = scatola(0.115, 0.17, 0.085)
        c.aggiungi(vs, fs, stivali, M=T(piede + Vector((0, 0, 0.043))) @ Ry(-inc if abs(inc) > 20 else 0) @ T((0, -0.03, 0)))
    return c.contorna(0.016)


# ---------------------------------------------------------------------------
# STRUMENTI (lunghi 3, origine al fondo del manico, testa in alto verso +z)
# ---------------------------------------------------------------------------
INCLINAZIONI = (-50, -25, 0, 25, 50)        # i cinque angoli (attorno a y) per gli sprite
STRUMENTI = ("spazzolone", "spazzolone-doppio", "scopino", "pinza", "guanto")
LUNGO = 3.0


def _manico(c, fine, r=0.06):
    ott = materiale("ottone", "ottone", rough=0.35, metal=0.3)
    scuro = materiale("impugnatura", "notte", rough=0.7)
    vs, fs = tubo([(0, 0, 0.08), (0, 0, fine)], r, 8)
    c.aggiungi(vs, fs, ott)
    vs, fs = ico(1, r * 1.7)
    c.aggiungi(vs, fs, scuro, M=T((0, 0, 0.1)))
    for z in (0.75, 1.0, 1.25, 1.5):         # fasce antiscivolo dove si aggrappa la dottoressa
        vs, fs = cilindro(8, r * 1.35, None, 0.09)
        c.aggiungi(vs, fs, scuro, M=T((0, 0, z)), contorno=False)


def _testa_setole(c, x0, larg, fila):
    ott = materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3)
    set_a, set_b = materiale("setole", "setole", rough=0.85), materiale("setole_b", "#D9EFE8", rough=0.85)
    vs, fs = scatola(larg, 0.42, 0.2)
    c.aggiungi(vs, fs, ott, M=T((x0, 0, 2.45)))
    for i in range(fila):
        t = i / (fila - 1) * 2 - 1
        for j, y in enumerate((-0.11, 0.11)):
            vs, fs = tubo([(x0 + t * (larg / 2 - 0.09), y, 2.52), (x0 + t * (larg / 2 + 0.02), y * 1.35, 3.0 - 0.05 * abs(t))],
                          [0.085, 0.12], 5)
            c.aggiungi(vs, fs, set_a if (i + j) % 2 else set_b)


def strumento(nome, apertura=1.0):
    """apertura: solo per la pinza, 1 aperta e 0 chiusa (stessa topologia)."""
    c = Costruttore()
    if nome == "spazzolone":
        _manico(c, 2.4)
        _testa_setole(c, 0, 0.95, 5)
    elif nome == "spazzolone-doppio":
        _manico(c, 2.05)
        ott = materiale("ottone", "ottone", rough=0.35, metal=0.3)
        for sx in (-1, 1):
            vs, fs = tubo([(0, 0, 2.0), (sx * 0.3, 0, 2.15), (sx * 0.5, 0, 2.4)], 0.055, 6)
            c.aggiungi(vs, fs, ott)
            _testa_setole(c, sx * 0.5, 0.88, 4)
    elif nome == "scopino":
        _manico(c, 2.9, 0.045)
        nero_a, nero_b = materiale("setole_camino", "#4A3C73", rough=0.9), materiale("setole_camino_b", "#6A5A99", rough=0.9)
        # palla di setole a raggiera, su cinque giri
        for j, (z, r, inc) in enumerate(((2.1, 0.42, -35), (2.28, 0.52, -15), (2.46, 0.55, 5), (2.63, 0.48, 30), (2.76, 0.34, 58))):
            for k in range(9):
                a = 360 * (k + 0.5 * (j % 2)) / 9
                vs, fs = cilindro(4, 0.05, 0.085, r)
                c.aggiungi(vs, fs, nero_a if (j + k) % 2 else nero_b,
                           M=T((0, 0, z)) @ Rz(a) @ Ry(90 - inc) @ T((0, 0, r / 2)))
    elif nome == "pinza":
        acc, scuro = materiale("acciaio", "acciaio", rough=0.3, metal=0.4), materiale("impugnatura", "notte", rough=0.7)
        ott = materiale("ottone", "ottone", rough=0.35, metal=0.3)
        ap = 4 + 11 * apertura
        for sx in (-1, 1):                    # due leve incrociate sul perno a z = 2
            M = T((0, sx * 0.035, 2.0)) @ Ry(sx * ap)
            becco = [(0.0, 0.0, -0.1), (0.1, 0, 0.12), (0.27, 0, 0.4), (0.24, 0, 0.72), (0.02, 0, 1.0)]
            vs, fs = tubo([(sx * x, y, z) for x, y, z in becco], [0.1, 0.12, 0.105, 0.09, 0.06], 6)
            c.aggiungi(vs, fs, acc, M=M)
            vs, fs = tubo([(0, 0, -0.05), (-sx * 0.02, 0, -0.9), (sx * 0.1, 0, -1.9)], [0.075, 0.065, 0.06], 6)
            c.aggiungi(vs, fs, acc, M=M)
            vs, fs = tubo([(sx * 0.02, 0, -1.05), (sx * 0.1, 0, -1.93)], [0.1, 0.095], 6)
            c.aggiungi(vs, fs, scuro, M=M)
        vs, fs = cilindro(8, 0.13, None, 0.26)
        c.aggiungi(vs, fs, ott, M=T((0, 0, 2.0)) @ Rx(90))
    elif nome == "guanto":
        # guanto imbottito per la carezza, in cima a un manico: palmo tondo e quattro dita morbide
        _manico(c, 2.0)
        g, polso = materiale("guanto_rosa", "lingua", rough=0.9), materiale("guanto_polso", "setole", rough=0.9)
        vs, fs = cilindro(8, 0.27, 0.3, 0.2)
        c.aggiungi(vs, fs, polso, M=T((0, 0, 1.98)))
        vs, fs = ico(2, 0.4)
        c.aggiungi(vs, fs, g, M=T((0, 0, 2.34)) @ Sc(1, 0.55, 0.95))
        for x, a, l in ((-0.27, -14, 0.5), (-0.09, -4, 0.6), (0.1, 5, 0.58), (0.28, 16, 0.46)):
            vs, fs = tubo([(0, 0, 0), (0, 0, l * 0.6), (0, 0, l * 0.88), (0, 0, l)], [0.12, 0.125, 0.1, 0.045], 7)
            c.aggiungi(vs, fs, g, M=T((x * 0.9, 0, 2.5)) @ Ry(a) @ T((0, 0, -0.04)))
        vs, fs = tubo([(0, 0, 0), (0, 0, 0.3), (0, 0, 0.42), (0, 0, 0.48)], [0.12, 0.12, 0.09, 0.04], 7)
        c.aggiungi(vs, fs, g, M=T((0.27, 0, 2.2)) @ Ry(62))
    return c.contorna(0.02)


def dottoressa_al_lavoro(nome="spazzolone", apertura=1.0, gradi=0, posa="al_lavoro"):
    """La dottoressa aggrappata a metà manico; origine alla PUNTA dello strumento (dove tocca il dente)."""
    c = Costruttore()
    c.unisci(strumento(nome, apertura))
    y, x = (0.12, -0.3) if nome != "pinza" else (0.16, -0.36)
    c.unisci(dottoressa(posa), T((x, y, 0.62)))
    return c.trasforma(Ry(gradi) @ T((0, 0, -LUNGO)))


def schiuma(seme=4, n=20, larg=0.6):
    """Grappolo di bolle attorno all'origine (alto circa 0,7)."""
    c = Costruttore()
    a_, b_ = materiale("schiuma", "schiuma", rough=0.25), materiale("schiuma_b", "#BFEFE8", rough=0.25)
    rnd = random.Random(seme)
    for i in range(n):
        r = rnd.uniform(0.09, 0.24) * (1.15 if i < 4 else 0.85)
        a, d = 2.4 * i, larg * math.sqrt((i + 0.3) / n)
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, a_ if i % 3 else b_, M=T((d * math.cos(a), 0.3 * d * math.sin(a), r + (larg - d) * rnd.uniform(0, 0.55))) @ Rz(40 * i))
    return c


# ---------------------------------------------------------------------------
# DRAGHI: musi larghi 10 visti di fronte, a pezzi
# ---------------------------------------------------------------------------
# La bocca è un ovale: due arcate (sopra e sotto) che si alzano o si abbassano agli angoli.
A, B = 3.9, 2.6          # mezza larghezza e profondità dell'arcata
ZU = 10.0                # quota della gengiva di sopra, al centro
HZ = 0.45                # il mento sta sotto z = 0: si alza tutto di HZ all'esportazione
# Due formati del muso: «v» è quello dei .glb e del telefono in verticale; «o» (orizzontale) ha la bocca quasi
# doppia e gli occhi scesi ai lati delle narici. testa: mezza larghezza, quota e mezza altezza della fronte;
# guancia: x delle guance forti e x (punte, centro) della pelle elastica; corna: spostamento di corna, orecchie e creste.
FORMATI = {
    "v": dict(A=3.9, ZU=10.0, testa=(4.55, 13.5, 2.55), guancia=4.0, pelle=(3.75, 4.68), occhio=(2.35, -1.55, 14.05), dorso=2.6, corna=(0.0, 0.0)),
    "o": dict(A=7.6, ZU=7.75, testa=(8.1, 10.75, 2.0), guancia=7.5, pelle=(7.3, 8.3), occhio=(4.75, -2.3, 10.4), dorso=1.7, corna=(3.7, -3.4)),
}
F = FORMATI["v"]


def formato(nome):
    """Sceglie il formato del muso per i pezzi costruiti da qui in poi."""
    global A, ZU, F
    F = FORMATI[nome]
    A, ZU = F["A"], F["ZU"]

DRAGHI = {
    "verdone": dict(pelle="giada", scuro="#2F8263", ventre="ventre", muso=1.0, occhio=1.02, iride="giallo",
                    palpebra="#368F6A", corna="corte"),
    "violetta": dict(pelle="viola", scuro="#5E3A99", ventre="#E3A6D8", muso=0.93, occhio=1.36, iride="giallo",
                     palpebra="magenta", corna="ventaglio"),
    "tizzone": dict(pelle="rosso", scuro="#842538", ventre="#E0A58A", muso=1.03, occhio=0.95, iride="giallo",
                    palpebra="#93293C", corna="lunghe", oro=("sopra", 1)),
}
# mandibola: quota della gengiva di sotto (z) e quanto si alzano gli angoli (arco)
MANDIBOLA = {
    "aperta": dict(z=2.3, arco=2.3), "sbadiglio": dict(z=1.35, arco=3.1), "socchiusa": dict(z=5.6, arco=0.9),
    "chiusa": dict(z=8.35, arco=-1.2), "sorriso": dict(z=7.35, arco=1.25),
}
ARCO_SOPRA = 1.5         # quanto scende agli angoli l'arcata di sopra
# espressioni: mandibola, lingua, palpebre (sopra, sotto), sopracciglia (gradi), narici, arcata di sopra
ESPRESSIONI = {
    "normale":    dict(mand="aperta", lingua="piatta", palp=(-22, -70), ciglia=0, narici="normali", arco=1.5),
    "assonnato":  dict(mand="aperta", lingua="piatta", palp=(16, -60), ciglia=-8, narici="normali", arco=1.5),
    "irritato":   dict(mand="aperta", lingua="piatta", palp=(-4, -42), ciglia=20, narici="accese", arco=1.5),
    "solletico":  dict(mand="aperta", lingua="arricciata", palp=(-30, -28), ciglia=-14, narici="normali", arco=1.5),
    "morso":      dict(mand="socchiusa", lingua="piatta", palp=(8, -30), ciglia=16, narici="normali", arco=1.5),
    "sbadiglio":  dict(mand="sbadiglio", lingua="spinge", palp=(36, -34), ciglia=-14, narici="normali", arco=1.8),
    "sorriso":    dict(mand="sorriso", lingua="piatta", palp=(-26, -12), ciglia=-12, narici="normali", arco=-1.25),
    "chiuso":     dict(mand="chiusa", lingua="piatta", palp=(-10, -60), ciglia=0, narici="normali", arco=1.5),
}
PALPEBRE = {"aperte": (-22, -70), "mezze": (16, -60), "chiuse": (36, -34)}
LINGUE = ("piatta", "arricciata", "spinge")
PEZZI = ("cranio", "gola", "mandibola", "lingua", "occhi", "palpebre", "sopracciglia", "narici")


def arco_pianta(a, sx=1.0, sy=1.0):
    """Punto della pianta a ferro di cavallo: a = 0 davanti, ±90 agli angoli della bocca."""
    return (A * sx * pot(math.sin(rad(a)), 0.85), -B * sy * pot(math.cos(rad(a)), 0.85))


def _labbro(D, profilo, z0, arco, a_max=118, passi=22, verso_z=1):
    """Superficie dell'arcata: per ogni angolo, un profilo (scala, peso dell'arco, quota)."""
    anelli = []
    for i in range(passi + 1):
        a = -a_max + 2 * a_max * i / passi
        riga = []
        for s, w, h in profilo:
            x, y = arco_pianta(a, s * D["muso"] if s > 1.0 else s, s)
            t = min(1.0, abs(x) / A)
            riga.append((x, y, z0 + verso_z * h - arco * w * t * t))
        anelli.append(riga)
    return loft(anelli, chiuso=False)


def _toni(nome, D):
    seme = {"verdone": 1, "violetta": 2, "tizzone": 3}[nome]
    pelle = sfumature("pelle_" + nome, D["pelle"], 0.07, seme=seme)
    scuro = sfumature("scaglie_" + nome, D["scuro"], 0.08, seme=seme)
    ventre = sfumature("ventre_" + nome, D["ventre"], 0.04, seme=seme)
    return pelle, scuro, ventre


def _per_fascia(profilo_n, scelte):
    """Colore secondo la fascia del profilo (j = segmento del labbro)."""
    def f(k, fa):
        return scelte[k % (profilo_n - 1)](k, fa) if callable(scelte[k % (profilo_n - 1)]) else scelte[k % (profilo_n - 1)]
    return f


def _posto_occhio(D, sx):
    x, y, z = F["occhio"]
    return Vector((sx * (x + 0.18 * (D["occhio"] - 1)), y, z + 0.25 * (D["occhio"] - 1)))


def _guancia_forte(nome, D, sx):
    c = Costruttore()
    vs, fs = ico(2, 1.0)
    c.aggiungi(vs, fs, _toni(nome, D)[0], M=T((sx * F["guancia"] * D["muso"], 1.6, ZU + 0.2)) @ Sc(0.95, 1.9, 2.3))
    return c


def _cranio(nome, D, arco, guance=True):
    c = Costruttore()
    pelle, scuro, ventre = _toni(nome, D)
    geng, pal = materiale("gengiva", "gengiva", rough=0.5), materiale("palato", "#8C3158", rough=0.6)
    osso = materiale("corno_" + nome, {"verdone": "#E9DDB8", "violetta": "#F0C6E8", "tizzone": "#5A3A44"}[nome], rough=0.6)
    # arcata, labbro e muso in un'unica superficie, dal palato alla cima
    prof = [(0.05, 0.2, 1.1), (0.55, 0.6, 0.75), (0.84, 1, 0.12), (0.88, 1, -0.12), (1.0, 1, -0.14), (1.1, 1, 0.1),
            (1.12, 0.95, 0.5), (1.09, 0.7, 1.15), (1.05, 0.35, 1.9), (0.93, 0.1, 2.6), (0.6, 0, 3.05), (0.05, 0, 3.2)]
    vs, fs = _labbro(D, prof, ZU, arco)
    c.aggiungi(vs, fs, _per_fascia(len(prof), [pal, pal, geng, geng, geng, scuro, scuro, pelle, pelle, pelle, pelle]))
    # fronte e nuca
    vs, fs = ico(2, 1.0)
    tx, tz, th = F["testa"]
    vs = [(tx * pot(x, 0.9) * D["muso"], 2.3 + 3.0 * y, tz + th * z) for x, y, z in vs]
    c.aggiungi(vs, fs, pelle)
    # guance forti ai lati, che nascondono la cerniera
    for sx in (-1, 1):
        if guance:
            c.unisci(_guancia_forte(nome, D, sx))
        # orbite
        p, r = _posto_occhio(D, sx), D["occhio"]
        vs, fs = ico(2, 1.0)
        c.aggiungi(vs, fs, scuro, M=T(p + Vector((0, 0.42, 0.1))) @ Sc(1.32 * r, 1.05, 1.3 * r))
    # scaglie sul dorso del naso e file di placche ai lati del muso
    for i in range(5):
        t = i / 4
        vs, fs = tornio([(-0.12, 0.8), (0.1, 0.72), (0.22, 0.0)], 4, sfasa=0.0)
        k = 0.62 - 0.1 * abs(t - 0.4)
        y, z = -1.75 + 1.05 * t, ZU + 2.72 + F["dorso"] * t ** 1.5
        c.aggiungi(vs, fs, scuro, M=T((0, y - 0.25, z + 0.05)) @ Rx(38 + 30 * t) @ Sc(k, k * 1.2, 1))
    for sx in (-1, 1):
        for a, h in ((52, 1.75), (70, 1.45), (62, 2.25)):
            x, y = arco_pianta(sx * a, 1.07 * D["muso"], 1.07)
            z = ZU + h - arco * 0.5 * min(1, abs(x) / A) ** 2
            vs, fs = tornio([(-0.08, 0.3), (0.06, 0.26), (0.12, 0.0)], 6)
            c.aggiungi(vs, fs, scuro, M=T((x * 1.0, y, z)) @ Rz(sx * a * 0.8) @ Rx(90) @ Sc(0.95, 1.1, 1))
    dx, dz = F["corna"]
    if D["corna"] == "corte":                      # Verdone: cornetti corti e orecchie a foglia
        for sx in (-1, 1):
            vs, fs = tubo([(sx * 3.0, 1.6, 15.0), (sx * 3.35, 1.4, 15.75), (sx * 3.5, 1.1, 16.4), (sx * 3.45, 0.8, 16.8)],
                          [0.55, 0.46, 0.28, 0.06], 7)
            c.aggiungi(vs, fs, osso, M=T((sx * dx, 0, dz)))
            vs, fs = goccia(0.62, 1.9, 6)
            c.aggiungi(vs, fs, scuro, M=T((sx * (3.75 + dx), 0.9, 13.1 + dz)) @ Ry(sx * 68) @ Sc(1, 0.35, 1))
            vs, fs = goccia(0.36, 1.35, 6)
            c.aggiungi(vs, fs, ventre, M=T((sx * (3.95 + dx), 0.66, 13.15 + dz)) @ Ry(sx * 68) @ Sc(1, 0.3, 1))
        for i, x in enumerate((-0.9, 0.0, 0.9)):   # ciuffo di spine tonde
            vs, fs = goccia(0.38, 1.25 if i == 1 else 0.95, 5)
            c.aggiungi(vs, fs, scuro, M=T((x, 1.2, (15.55 if i == 1 else 15.35) + dz)) @ Ry(x * 18))
    elif D["corna"] == "ventaglio":                # Violetta: creste a ventaglio e cresta a corona
        mag = sfumature("cresta_violetta", "magenta", 0.08, seme=5)
        for sx in (-1, 1):
            orig = Vector((sx * (3.7 + dx), 0.9, 12.6 + dz))
            raggi = [(20, 2.7), (46, 2.55), (72, 2.15), (98, 1.7), (122, 1.3)]
            punte = [orig + Vector((sx * math.sin(rad(a)), 0, math.cos(rad(a)))) * l for a, l in raggi]
            for i in range(4):
                m = (punte[i] + punte[i + 1]) / 2
                m = orig + (m - orig) * 0.8
                v = [orig, punte[i], m, punte[i + 1]]
                vs = [tuple(p + Vector((0, -0.07, 0))) for p in v] + [tuple(p + Vector((0, 0.07, 0))) for p in v]
                c.aggiungi(vs, [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [1, 5, 6, 2], [2, 6, 7, 3]], mag)
            for p in punte:
                vs, fs = tubo([orig + Vector((0, -0.1, 0)), p + Vector((0, -0.06, 0))], [0.16, 0.05], 5)
                c.aggiungi(vs, fs, scuro)
        for i in range(5):
            x = (i - 2) * 0.75
            vs, fs = goccia(0.36, 1.75 - 0.32 * abs(i - 2), 5)
            c.aggiungi(vs, fs, mag, M=T((x, 1.1, 15.35 + dz - 0.08 * abs(i - 2))) @ Ry(x * 15) @ Sc(1, 0.5, 1))
    else:                                          # Nonno Tizzone: corna lunghe e ritorte, muschio
        mus = sfumature("muschio", "muschio", 0.09, rough=0.95, seme=6)
        for sx in (-1, 1):
            vs, fs = tubo([(sx * 2.9, 1.9, 14.9), (sx * 3.7, 1.7, 15.6), (sx * 4.55, 1.3, 15.7), (sx * 4.95, 0.7, 15.0),
                           (sx * 4.85, 0.1, 14.1), (sx * 4.5, -0.4, 13.7)], [0.68, 0.62, 0.52, 0.4, 0.26, 0.06], 7)
            c.aggiungi(vs, fs, osso, M=T((sx * dx, 0, dz)))
        rnd = random.Random(12)
        for i in range(9):                         # ciuffo di muschio sulla fronte
            vs, fs = ico(1, rnd.uniform(0.36, 0.55))
            c.aggiungi(vs, fs, mus, M=T(((i - 4) * 0.42, 0.7 + rnd.uniform(-0.2, 0.3), 15.95 + dz + rnd.uniform(-0.1, 0.35) - 0.05 * abs(i - 4))))
        for sx in (-1, 1):                         # baffi di muschio ai lati del naso
            for i in range(6):
                vs, fs = ico(1, 0.5 - 0.045 * i)
                x, y = arco_pianta(sx * (5 + 9 * i) * (1 if A < 5 else 0.5), 1.15, 1.13)
                z = ZU + 1.0 - 0.05 * i - arco * 0.9 * (x / A) ** 2 - (0.12 * (i - 3) if i > 3 else 0)
                c.aggiungi(vs, fs, mus, M=T((x, y, z)) @ Rz(25 * i) @ Sc(1.2, 0.8, 0.85))
    return c


def _mandibola(nome, D, z0, arco, arco_sopra, mento=True, guance=(-1, 1)):
    """mento e guance (la pelle elastica) si possono chiedere da soli: negli sprite sono pezzi diversi."""
    c = Costruttore()
    pelle, scuro, ventre = _toni(nome, D)
    geng, pal = materiale("gengiva", "gengiva", rough=0.5), materiale("palato", "#8C3158", rough=0.6)
    prof = [(0.05, 0.2, -0.9), (0.55, 0.6, -0.6), (0.84, 1, -0.1), (0.88, 1, 0.12), (1.0, 1, 0.14), (1.1, 1, -0.1),
            (1.12, 0.95, -0.5), (1.08, 0.75, -1.05), (0.98, 0.5, -1.7), (0.78, 0.3, -2.3), (0.45, 0.1, -2.65), (0.05, 0, -2.75)]
    vs, fs = _labbro(D, prof, z0, -arco)
    if mento:
        c.aggiungi(vs, fs, _per_fascia(len(prof), [pal, pal, geng, geng, geng, scuro, scuro, pelle, ventre, ventre, ventre]))
    # guance: la pelle elastica fra i due angoli della bocca
    zb, zt = z0 + arco * 1.0, ZU - arco_sopra * 1.0
    for sx in guance:
        anelli = []
        for i in range(7):
            t = i / 6
            z = (zb - 1.35) + (zt + 1.35 - zb + 1.35) * t
            gonf = math.sin(math.pi * t) ** 0.6          # le punte rientrano sotto le labbra
            cx, rx, ry = F["pelle"][0] * D["muso"] + (F["pelle"][1] - F["pelle"][0] * D["muso"]) * gonf, 0.2 + 0.34 * gonf, 0.7 + 0.65 * gonf
            anelli.append([(sx * (cx + rx * math.cos(2 * math.pi * k / 8)), 1.35 + ry * math.sin(2 * math.pi * k / 8), z) for k in range(8)])
        vs, fs = raddrizza(*loft(anelli, tappo_inizio=True, tappo_fine=True))
        c.aggiungi(vs, fs, pelle)
    if not mento:
        return c
    # tre placche sul mento
    for x in (-1.3, 0, 1.3):
        vs, fs = tornio([(-0.1, 0.42), (0.06, 0.36), (0.12, 0.0)], 6)
        c.aggiungi(vs, fs, scuro, M=T((x, -2.62 + 0.09 * x * x, z0 - 1.2)) @ Rz(x * 14) @ Rx(78))
    if D["corna"] == "lunghe":                     # barba di muschio
        mus = sfumature("muschio", "muschio", 0.09, rough=0.95, seme=6)
        rnd = random.Random(21)
        n = round(17 * (A / 3.9) ** 0.8)
        for i in range(n):
            u = (i / (n - 1)) * 2 - 1
            x, y = arco_pianta(u * 58, 1.05, 1.08)
            vs, fs = goccia(rnd.uniform(0.42, 0.58), rnd.uniform(1.3, 1.9) * (1.15 - 0.45 * abs(u)), 5)
            c.aggiungi(vs, fs, mus, M=T((x, y + 0.02, z0 - 0.95 + arco * 0.75 * (x / A) ** 2 - 0.35 * (i % 2))) @ Ry(180 - u * 14))
    return c


def _gola(z0, arco, arco_sopra):
    """Sacca della bocca con il fondo buio e l'ugola."""
    c = Costruttore()
    m1, m2, buio = materiale("gola", "gola", rough=0.7), materiale("gola_b", "#742A50", rough=0.7), materiale("buio", "buio", rough=0.9)
    zc, h = (ZU + z0) / 2, (ZU - z0) / 2
    anelli = []
    for s, y, kz in ((1.12, 0.05, 1.12), (0.95, 1.6, 0.98), (0.62, 2.9, 0.7), (0.3, 3.5, 0.34)):
        giunta = 0.8 if s > 1 and arco < 0 else 0.0     # a bocca chiusa la sacca sale dietro le labbra
        riga = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            e = 0.62 if s > 1 else 0.85          # la bocca è squadrata agli angoli: niente fessure
            x, zz = A * s * pot(math.cos(a), e), pot(math.sin(a), e)
            t2 = min(1, abs(x) / A) ** 2
            curva = -arco_sopra * t2 if zz > 0 else arco * t2
            riga.append((x, y, zc + zz * (h * kz + giunta) + curva * abs(zz) * (0.6 if arco > 0 else 1.0)))
        anelli.append(riga)
    vs, fs = loft(anelli)
    c.aggiungi(vs, fs, lambda k, fa: m1 if (k // 16) % 2 else m2)
    c.aggiungi([(p[0], 3.5, p[2]) for p in anelli[-1]], [list(range(16))], buio)
    # ugola
    vs, fs = tornio([(0.0, 0.0), (0.12, 0.2), (0.35, 0.26), (0.7, 0.14), (1.2, 0.12), (1.25, 0.0)], 8)
    k = max(0.25, min(1.0, h / 3.8))
    c.aggiungi(vs, fs, materiale("gengiva", "gengiva", rough=0.5), M=T((0, 2.7, zc + h * 0.78 - 1.2 * k)) @ Sc(k, k, k))
    return c


def _lingua(posa, z0):
    """Nove sezioni lungo un percorso (y, z): la forma cambia, la topologia no."""
    c = Costruttore()
    col, solco = materiale("lingua", "lingua", rough=0.45), materiale("lingua_solco", "#CC4A74", rough=0.5)
    if posa == "piatta":
        per = [(3.0, 1.5), (2.2, 2.1), (1.4, 2.3), (0.6, 2.15), (-0.2, 1.7), (-0.8, 1.15), (-1.2, 0.65), (-1.45, 0.25), (-1.6, -0.1)]
        lar = [1.3, 1.75, 2.0, 2.1, 2.05, 1.85, 1.45, 0.9, 0.25]
        spe = [0.5, 0.55, 0.55, 0.5, 0.45, 0.4, 0.34, 0.26, 0.12]
    elif posa == "arricciata":                     # la punta si alza e si arrotola: solletico
        per = [(3.0, 0.1), (2.2, 0.4), (1.3, 0.6), (0.3, 0.75), (-0.5, 1.15), (-0.95, 1.9), (-0.75, 2.75), (-0.05, 3.0), (0.3, 2.45)]
        lar = [1.3, 1.7, 1.85, 1.8, 1.7, 1.6, 1.4, 1.05, 0.5]
        spe = [0.5, 0.55, 0.5, 0.46, 0.42, 0.38, 0.33, 0.28, 0.2]
    else:                                          # spinge: gonfia in fuori, oltre i denti di sotto
        per = [(3.0, 0.3), (2.1, 0.9), (1.2, 1.35), (0.2, 1.55), (-0.9, 1.6), (-1.9, 1.5), (-2.8, 1.1), (-3.3, 0.45), (-3.45, -0.15)]
        lar = [1.3, 1.6, 1.75, 1.8, 1.8, 1.75, 1.55, 1.2, 0.6]
        spe = [0.55, 0.65, 0.65, 0.6, 0.55, 0.5, 0.44, 0.36, 0.24]
    anelli, n = [], len(per)
    for i, (y, z) in enumerate(per):
        a, b = per[max(0, i - 1)], per[min(n - 1, i + 1)]
        t = Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
        su = Vector((1, 0, 0)).cross(t)
        su = -su if su.z < 0 and i < 4 else su
        if i >= 4:                                 # il «sopra» resta dalla stessa parte anche nel ricciolo
            su = Vector((0, t.z, -t.y))
        elif su.dot(Vector((0, t.z, -t.y))) < 0:
            su = -su
        riga = []
        for k in range(10):
            ang = 2 * math.pi * k / 10
            xx, hh = math.cos(ang), math.sin(ang)
            incavo = -0.3 * spe[i] if k in (2, 3) else 0.0
            riga.append(Vector((lar[i] * pot(xx, 0.8), y, z0 - 0.35 + z)) + su * (hh * spe[i] + incavo))
        anelli.append(riga)
    vs, fs = raddrizza(*loft(anelli, tappo_inizio=True, tappo_fine=True))
    c.aggiungi(vs, fs, col)
    # solco al centro
    sol = []
    for i in range(3, n - 1):
        p = (anelli[i][2] + anelli[i][3]) / 2
        q = (anelli[i][7] + anelli[i][8]) / 2
        sol.append(p + (p - q).normalized() * -0.01)
    vs, fs = tubo(sol, [0.03, 0.07, 0.08, 0.07, 0.04], 4)
    c.aggiungi(vs, fs, solco)
    return c


def _occhi(D, sguardo=(0.0, -0.25)):
    c = Costruttore()
    iride, nero = materiale("iride", D["iride"], rough=0.25, emis=0.18), materiale("nero_morbido", "ombra", rough=0.7)
    rifl = materiale("riflesso", "#FFFFFF", rough=0.1, emis=0.5)
    r = D["occhio"]
    for sx in (-1, 1):
        p = _posto_occhio(D, sx)
        vs, fs = sfera(12, 8, r)
        c.aggiungi(vs, fs, iride, M=T(p))
        # pupilla a fessura e due riflessi, appoggiati sulla sfera
        d = Vector((sguardo[0] - sx * 0.12, -1, sguardo[1])).normalized()
        def sulla_sfera(ox, oz, k):
            return p + Vector((d.x + ox, d.y, d.z + oz)).normalized() * r * k
        n = 10
        vs = [sulla_sfera(0, 0, 1.05)]
        for q, k in ((0.55, 1.05), (1.0, 1.035)):
            for j in range(n):
                g = 2 * math.pi * j / n
                vs.append(sulla_sfera(0.27 * q * math.cos(g), 0.52 * q * math.sin(g), k))
        fs = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + \
             [[1 + j, 1 + n + j, 1 + n + (j + 1) % n, 1 + (j + 1) % n] for j in range(n)]
        c.aggiungi(vs, fs, nero)
        for ox, oz, k in ((-0.24, 0.34, 0.24), (0.16, -0.2, 0.14)):
            d2 = Vector((d.x + ox, d.y, d.z + oz)).normalized()
            vs, fs = ico(1, k * r)
            c.aggiungi(vs, fs, rifl, M=T(p + d2 * r * 0.88))
    return c


def _palpebre(nome, D, sopra, sotto):
    """Due gusci per occhio che ruotano attorno all'asse x: sopra -22 aperta ... 36 chiusa."""
    c = Costruttore()
    col, orlo = sfumature("palpebra_" + nome, D["palpebra"], 0.05, seme=9), materiale("orlo_palpebra", "ombra", rough=0.7)
    r = D["occhio"]

    def cupola(rr, seg=12, anelli=4):
        return tornio([(rr * math.sin(rad(90 * i / anelli)), rr * math.cos(rad(90 * i / anelli))) for i in range(anelli)] + [(rr, 0.0)], seg)
    for sx in (-1, 1):
        p = _posto_occhio(D, sx)
        incl = Ry(sx * (4 if nome == "tizzone" else -5))
        vs, fs = cupola(r * 1.17)
        c.aggiungi(vs, fs, col, M=T(p) @ incl @ Rx(sopra))
        bordo = [(r * 1.18 * math.cos(rad(a)), r * 1.18 * math.sin(rad(a)), 0.0) for a in range(180, 361, 20)]
        vs, fs = tubo(bordo, 0.07, 5)
        c.aggiungi(vs, fs, orlo, M=T(p) @ incl @ Rx(sopra))
        vs, fs = cupola(r * 1.13)
        c.aggiungi(vs, fs, col, M=T(p) @ Rx(-sotto) @ Rx(180))
        if nome == "violetta":                     # ciglia lunghe
            for a in (205, 228, 312, 335):
                q = Vector((r * 1.18 * math.cos(rad(a)), r * 1.18 * math.sin(rad(a)), 0))
                vs, fs = tubo([q, q * 1.24 + Vector((0, 0, 0.14))], [0.07, 0.02], 4)
                c.aggiungi(vs, fs, orlo, M=T(p) @ incl @ Rx(sopra))
    return c


def _sopracciglia(nome, D, gradi):
    """gradi > 0: aggrottate (scendono verso il naso)."""
    c = Costruttore()
    r = D["occhio"]
    for sx in (-1, 1):
        M = T(_posto_occhio(D, sx) + Vector((0, -0.75, 1.18 * r + 0.1 - 0.012 * max(0, gradi)))) @ Ry(sx * -gradi)
        if nome == "tizzone":
            mus = sfumature("muschio", "muschio", 0.09, rough=0.95, seme=6)
            for i in range(5):
                vs, fs = ico(1, 0.44 - 0.03 * abs(i - 2))
                c.aggiungi(vs, fs, mus, M=M @ T(((i - 2) * 0.44, 0, 0.1 * (i % 2) + 0.05)) @ Sc(1.1, 0.8, 0.85))
        else:
            scuro = _toni(nome, D)[1]
            vs, fs = tubo([(-1.05, 0.15, -0.1), (-0.5, -0.05, 0.12), (0.1, -0.08, 0.16), (0.65, 0.0, 0.08), (1.1, 0.2, -0.12)],
                          [0.1, 0.24, 0.28, 0.24, 0.1], 6)
            c.aggiungi(vs, fs, scuro, M=M)
    return c


def posto_narice(D, sx):
    x, y = arco_pianta(sx * 21, 0.98, 1.0)
    return Matrix.Translation((x * 1.0, y - 0.12, ZU + 2.15)) @ Rz(sx * 14) @ Rx(68)


def _narici(nome, D, stato):
    """stato: normali | accese | finta (accesa solo quella di destra di chi guarda)."""
    c = Costruttore()
    pelle, scuro, _ = _toni(nome, D)
    buio = materiale("buio", "buio", rough=0.9)
    acceso, cuore = materiale("brace", "brace", rough=0.5, emis=0.75), materiale("brace_cuore", "fiamma", rough=0.5, emis=1.0)
    for sx in (-1, 1):
        on = stato == "accese" or (stato == "finta" and sx > 0)
        k = 1.16 if on else 1.0
        M = posto_narice(D, sx) @ Sc(k * 1.12, k * 0.92, k)
        vs, fs = tornio([(-0.5, 0.72), (-0.1, 0.78), (0.22, 0.66), (0.3, 0.5), (0.2, 0.42), (0.02, 0.36), (0.0, 0.0)], 10)
        c.aggiungi(vs[:], fs, lambda q, fa, on=on: (scuro(q, fa) if q <= 30 else ((acceso if on else buio) if q <= 50 else (acceso if on else buio))), M=M)
        vs, fs = tornio([(-0.02, 0.0), (0.03, 0.2), (0.06, 0.0)], 8)
        c.aggiungi(vs, fs, cuore if on else buio, M=M)
    return c


def drago(nome, espressione="normale", specchio=False, **cambi):
    """Dizionario pezzo -> Costruttore. cambi: mand, lingua, palp, ciglia, narici, arco, sguardo."""
    D = DRAGHI[nome]
    E = dict(ESPRESSIONI[espressione])
    E.update(cambi)
    md = MANDIBOLA[E["mand"]]
    fuori = {
        "cranio": _cranio(nome, D, E["arco"]),
        "gola": _gola(md["z"], md["arco"], E["arco"]),
        "mandibola": _mandibola(nome, D, md["z"], md["arco"], E["arco"]),
        "lingua": _lingua(E["lingua"], md["z"]),
        "occhi": _occhi(D, E.get("sguardo", (0.0, -0.25))),
        "palpebre": _palpebre(nome, D, *E["palp"]),
        "sopracciglia": _sopracciglia(nome, D, E["ciglia"]),
        "narici": _narici(nome, D, E["narici"]),
    }
    for c in fuori.values():
        c.trasforma(T((0, 0, HZ)))
        if specchio:
            c.trasforma(Sc(-1, 1, 1))
            c.f = [list(reversed(fa)) for fa in c.f]
    return fuori


# angoli lungo l'arcata e tipo di dente: molare, canino, tre incisivi, canino, molare
FILA = ((-3.05, "molare"), (-1.92, "canino"), (-0.98, "incisivo"), (0.0, "incisivo"), (0.98, "incisivo"), (1.92, "canino"), (3.05, "molare"))


def posti_denti(nome, espressione="normale", fondo=True, specchio=False, **cambi):
    """Elenco di dict(fila, i, tipo, M, specchio, oro): dove va ogni dente per quell'espressione.
    I denti in fondo (fila «fondo») e il dente del giudizio (fila «giudizio») stanno nella gola."""
    D = DRAGHI[nome]
    E = dict(ESPRESSIONI[espressione])
    E.update(cambi)
    md = MANDIBOLA[E["mand"]]
    fuori = []
    for fila, z0, arco in (("sopra", ZU, -E["arco"]), ("sotto", md["z"], md["arco"])):
        for i, (x, tipo) in enumerate(FILA):
            a = math.degrees(math.asin(min(1.0, (abs(x) / (A * 0.95)) ** (1 / 0.85)))) * (1 if x >= 0 else -1)
            xx, yy = arco_pianta(a, 0.95, 0.94)
            z = z0 + arco * (abs(xx) / A) ** 2
            M = T((xx, yy, z + (0.12 if fila == "sopra" else -0.12) + HZ)) @ Rz(a * 0.62)
            # i denti si inclinano un poco seguendo l'ovale della bocca
            pend = math.degrees(math.atan(2 * arco * xx / (A * A))) * 0.55
            M = M @ Ry(-pend)
            if fila == "sopra":
                M = M @ Ry(180)
            if E["mand"] == "chiusa" and fila == "sotto":
                M = T((0, 0.75, 0)) @ M @ Sc(0.9, 0.7, 0.9)
            oro = D.get("oro") == (fila, i)
            fuori.append(dict(fila=fila, i=i, tipo=tipo, M=M, oro=oro, specchio=(x > 0) != (fila == "sopra")))
    if fondo and E["mand"] in ("aperta", "sbadiglio"):
        z = md["z"] + md["arco"] * 0.3
        for sx in (-1, 1):
            fuori.append(dict(fila="fondo", i=(sx + 1) // 2, tipo="molare", oro=False, specchio=False,
                              M=T((sx * 2.35, 1.5, z + 0.35 + HZ)) @ Rz(sx * 20) @ Sc(0.8, 0.8, 0.8)))
    if specchio:
        for d in fuori:
            d["M"] = Sc(-1, 1, 1) @ d["M"] @ Sc(-1, 1, 1)
            d["specchio"] = not d["specchio"]
    return fuori


# ---------------------------------------------------------------------------
# OGGETTI INCASTRATI (0,8-1,6 unità, origine alla base)
# ---------------------------------------------------------------------------
def elmo():
    c = Costruttore()
    m, scuro = materiale("elmo", "elmo", rough=0.35, metal=0.35), materiale("nero_morbido", "ombra", rough=0.7)
    ott, piuma = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("piuma", "magenta", rough=0.8)
    vs, fs = tornio([(0.0, 0.0), (0.0, 0.46), (0.1, 0.42), (0.5, 0.45), (0.8, 0.36), (0.98, 0.17), (1.02, 0.0)], 10)
    c.aggiungi(vs, fs, m)
    vs, fs = scatola(0.66, 0.1, 0.1)                # fessura della visiera e buchini
    c.aggiungi(vs, fs, scuro, M=T((0, -0.415, 0.58)), contorno=False)
    vs, fs = scatola(0.1, 0.08, 0.56)
    c.aggiungi(vs, fs, ott, M=T((0, -0.445, 0.36)), contorno=False)
    for sx in (-1, 1):
        for z in (0.2, 0.33):
            vs, fs = cilindro(6, 0.035, None, 0.06)
            c.aggiungi(vs, fs, scuro, M=T((sx * 0.18, -0.4, z)) @ Rz(sx * 20) @ Rx(90), contorno=False)
        vs, fs = cilindro(8, 0.1, None, 0.08)
        c.aggiungi(vs, fs, ott, M=T((sx * 0.44, 0, 0.55)) @ Ry(90))
    vs, fs = tubo([(0, 0.02, 0.98), (0, 0.12, 1.25), (0, 0.38, 1.36), (0, 0.6, 1.15), (0, 0.66, 0.9)], [0.07, 0.14, 0.17, 0.14, 0.04], 6)
    c.aggiungi(vs, fs, piuma, M=Rz(38))
    return c.contorna(SPESS)


def scudo():
    c = Costruttore()
    ferro, campo = materiale("elmo", "elmo", rough=0.35, metal=0.35), materiale("scudo_campo", "notte", rough=0.6)
    pera, foglia = materiale("pera", "#C9D66B", rough=0.6), materiale("foglia", "giada", rough=0.7)
    legno = materiale("legno", "legno", rough=0.8)
    vs, fs = tornio([(-0.06, 0.0), (-0.06, 0.7), (0.05, 0.7), (0.05, 0.0)], 12)
    c.aggiungi(vs, fs, ferro, M=T((0, 0, 0.7)) @ Rx(90))
    vs, fs = tornio([(0.0, 0.0), (0.0, 0.56), (0.09, 0.5), (0.13, 0.0)], 12)
    c.aggiungi(vs, fs, campo, M=T((0, 0, 0.7)) @ Rx(90), contorno=False)
    vs, fs = tornio([(-0.3, 0.0), (-0.24, 0.18), (-0.08, 0.25), (0.08, 0.17), (0.22, 0.1), (0.29, 0.0)], 8)
    c.aggiungi(vs, fs, pera, M=T((0, -0.11, 0.7)) @ Sc(1, 0.42, 1))
    vs, fs = tubo([(0, -0.12, 0.97), (0.04, -0.12, 1.1)], 0.026, 5)
    c.aggiungi(vs, fs, legno, contorno=False)
    vs, fs = goccia(0.07, 0.22, 5)
    c.aggiungi(vs, fs, foglia, M=T((0.03, -0.14, 1.03)) @ Ry(70) @ Sc(1, 0.5, 1), contorno=False)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        vs, fs = ico(0, 0.05)
        c.aggiungi(vs, fs, materiale("ottone", "ottone", rough=0.35, metal=0.3),
                   M=T((0.625 * math.cos(a), -0.06, 0.7 + 0.625 * math.sin(a))), contorno=False)
    return c.contorna(SPESS)


def ruota_carro():
    c = Costruttore()
    l1, l2 = materiale("legno", "legno", rough=0.8), materiale("legno_scuro", "#6A4028", rough=0.8)
    ferro = materiale("acciaio", "acciaio", rough=0.3, metal=0.4)
    R, n = 0.75, 12
    for r1, r2, d, mm in ((0.54, 0.7, 0.16, l1), (0.7, 0.75, 0.18, ferro)):
        v, f = [], []
        for k in range(n):
            a = 2 * math.pi * k / n
            for r, y in ((r1, -d / 2), (r2, -d / 2), (r2, d / 2), (r1, d / 2)):
                v.append((r * math.cos(a), y, R + r * math.sin(a)))
        for k in range(n):
            o, q = 4 * k, 4 * ((k + 1) % n)
            for j in range(4):
                f.append([o + j, o + (j + 1) % 4, q + (j + 1) % 4, q + j])
        c.aggiungi(*raddrizza(v, f), mm)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        c.aggiungi(*asta((0, 0, R), (0.58 * math.cos(a), 0, R + 0.58 * math.sin(a)), 0.05, 5), l2)
    vs, fs = cilindro(8, 0.17, 0.14, 0.32)
    c.aggiungi(vs, fs, l1, M=T((0, 0, R)) @ Rx(90))
    vs, fs = cilindro(8, 0.08, None, 0.36)
    c.aggiungi(vs, fs, ferro, M=T((0, 0, R)) @ Rx(90), contorno=False)
    return c.contorna(SPESS)


def stivale():
    c = Costruttore()
    cu, suola = materiale("cuoio", "cuoio", rough=0.7), materiale("suola", "ombra", rough=0.8)
    ris, ott = materiale("risvolto", "legno", rough=0.7), materiale("ottone", "ottone", rough=0.35, metal=0.3)
    contorno = [(-0.3, 0.1), (0.58, 0.1), (0.66, 0.24), (0.56, 0.4), (0.22, 0.5), (0.16, 1.0), (-0.3, 1.0), (-0.26, 0.5)]
    v, f = [], []
    for y, k in ((-0.2, 0.86), (-0.12, 1.0), (0.12, 1.0), (0.2, 0.86)):
        v.extend([((x - 0.0) * (k if x > 0 else 1) + 0.0, y, 0.1 + (z - 0.1) * 1.0) for x, z in contorno])
    n = len(contorno)
    f.append(list(range(n)))
    f.append([3 * n + i for i in reversed(range(n))])
    for j in range(3):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append([a, b, b + n, a + n])
    c.aggiungi(*raddrizza(v, f), cu)
    vs, fs = scatola(1.0, 0.44, 0.18)
    c.aggiungi(vs, fs, suola, M=T((0.18, 0, 0.06)))
    vs, fs = scatola(0.3, 0.42, 0.14)
    c.aggiungi(vs, fs, suola, M=T((-0.17, 0, 0.0)))
    vs, fs = scatola(0.58, 0.5, 0.2)
    c.aggiungi(vs, fs, ris, M=T((-0.07, 0, 1.05)))
    vs, fs = scatola(0.52, 0.46, 0.02)
    c.aggiungi(vs, fs, suola, M=T((-0.07, 0, 1.155)), contorno=False)
    vs, fs = scatola(0.52, 0.44, 0.08)
    c.aggiungi(vs, fs, ris, M=T((-0.05, 0, 0.52)), contorno=False)
    vs, fs = scatola(0.14, 0.06, 0.16)
    c.aggiungi(vs, fs, ott, M=T((0.0, -0.225, 0.52)))
    return c.contorna(SPESS)


def alberello():
    c = Costruttore()
    l1 = materiale("legno", "legno", rough=0.8)
    foglie = sfumature("fronde", "giada", 0.1, rough=0.85, seme=4)
    vs, fs = tubo([(0, 0, 0.3), (0.05, 0, 0.6), (-0.02, 0, 0.95)], [0.13, 0.09, 0.08], 6)
    c.aggiungi(vs, fs, l1)
    for x, y, z, r in ((0, 0, 1.2, 0.36), (-0.28, 0.02, 1.02, 0.25), (0.29, -0.03, 1.05, 0.26), (0.04, -0.05, 1.45, 0.2)):
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, foglie, M=T((x, y, z)) @ Rz(30))
    rnd = random.Random(2)
    for k in range(6):                              # radici strappate
        a = 2 * math.pi * k / 6 + 0.3
        d = Vector((math.cos(a), math.sin(a) * 0.7, 0))
        vs, fs = tubo([Vector((0, 0, 0.36)), d * 0.17 + Vector((0, 0, 0.24)), d * 0.32 + Vector((0, 0, rnd.uniform(0.08, 0.2))),
                       d * 0.42 + Vector((0, 0, rnd.uniform(0.0, 0.08)))], [0.09, 0.07, 0.045, 0.015], 5)
        c.aggiungi(vs, fs, l1)
    mela = materiale("mela", "rosso", rough=0.5)
    for p in ((-0.15, -0.32, 1.12), (0.22, -0.27, 1.22), (0.06, -0.24, 1.42)):
        vs, fs = ico(1, 0.07)
        c.aggiungi(vs, fs, mela, M=T(p), contorno=False)
    return c.contorna(SPESS)


def campana():
    c = Costruttore()
    ott, cu = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("cuoio", "cuoio", rough=0.7)
    fer = materiale("nero_morbido", "ombra", rough=0.7)
    an = []
    for z, w, d in ((0.12, 0.92, 0.66), (0.2, 0.9, 0.62), (0.55, 0.72, 0.46), (0.78, 0.6, 0.36), (0.84, 0.46, 0.26)):
        an.append([(w / 2 * pot(math.cos(a), 0.6), d / 2 * pot(math.sin(a), 0.6), z) for a in [2 * math.pi * (k + 0.5) / 12 for k in range(12)]])
    c.aggiungi(*raddrizza(*loft(an, tappo_inizio=True, tappo_fine=True)), ott)
    vs, fs = scatola(0.98, 0.7, 0.08)
    c.aggiungi(vs, fs, materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3), M=T((0, 0, 0.16)))
    vs, fs = ico(1, 0.12)
    c.aggiungi(vs, fs, fer, M=T((0, 0, 0.1)))
    giro = [(0.24 * math.cos(rad(a)), 0, 0.9 + 0.2 * math.sin(rad(a))) for a in range(-20, 201, 44)]
    c.aggiungi(*tubo(giro, 0.05, 5), cu)
    return c.contorna(SPESS)


def ombrello():
    c = Costruttore()
    t1, t2 = materiale("ombrello_a", "magenta", rough=0.6), materiale("ombrello_b", "avorio", rough=0.6)
    l1, ott = materiale("legno", "legno", rough=0.8), materiale("ottone", "ottone", rough=0.35, metal=0.3)
    # cupola a otto spicchi alternati, con l'orlo smerlato
    v, f = [(0, 0, 1.45)], []
    n = 16
    for r, z in ((0.36, 1.33), (0.62, 1.08), (0.74, 0.82)):
        for k in range(n):
            a = 2 * math.pi * k / n
            rr = r * (1.0 if k % 2 == 0 else 0.93)
            v.append((rr * math.cos(a), rr * math.sin(a), z + (0.09 if r > 0.7 and k % 2 else 0)))
    for k in range(n):
        f.append([0, 1 + k, 1 + (k + 1) % n])
    for i in range(2):
        for k in range(n):
            a, b = 1 + i * n + k, 1 + i * n + (k + 1) % n
            f.append([a, a + n, b + n, b])
    # interno, appena sotto, per dare spessore
    m0 = len(v)
    v.append((0, 0, 1.38))
    for k in range(n):
        x, y, z = v[1 + 2 * n + k]
        v.append((x, y, z))
        f.append([m0, m0 + 1 + (k + 1) % n, m0 + 1 + k])

    def spicchio(q, fa):
        k = q % n
        return t1 if (k // 2) % 2 == 0 else t2
    c.aggiungi(v, f, spicchio)
    c.aggiungi(*tubo([(0, 0, 0.16), (0, 0, 1.4), (0, 0, 1.6)], [0.035, 0.035, 0.02], 6), ott)
    man = [(0, 0, 0.35), (0, 0, 0.16), (0.05, 0, 0.06), (0.15, 0, 0.04), (0.23, 0, 0.1), (0.24, 0, 0.18)]
    c.aggiungi(*tubo(man, 0.05, 6), l1)
    return c.contorna(SPESS)


def corazza():
    c = Costruttore()
    m, ott = materiale("elmo", "elmo", rough=0.35, metal=0.35), materiale("ottone", "ottone", rough=0.35, metal=0.3)
    fer, m2 = materiale("nero_morbido", "ombra", rough=0.7), materiale("elmo_scuro", "#6F8496", rough=0.4, metal=0.35)
    an = []
    for z, w, d in ((0.0, 0.98, 0.66), (0.22, 0.8, 0.52), (0.34, 0.74, 0.5), (0.7, 1.02, 0.7), (0.95, 1.0, 0.6), (1.12, 0.62, 0.42), (1.2, 0.5, 0.36)):
        an.append([(w / 2 * pot(math.cos(a), 0.85), d / 2 * pot(math.sin(a), 0.85) * (1.12 if math.sin(a) < 0 else 1), z)
                   for a in [2 * math.pi * k / 12 for k in range(12)]])
    c.aggiungi(*raddrizza(*loft(an, tappo_inizio=True, tappo_fine=True)), m)
    c.aggiungi([(p[0] * 0.8, p[1] * 0.8, 1.215) for p in an[-1]], [list(range(12))], fer, contorno=False)
    for sx in (-1, 1):                              # spallacci a due lame
        vs, fs = sfera(8, 5, 0.27)
        c.aggiungi(vs, fs, m2, M=T((sx * 0.55, 0, 0.93)) @ Ry(sx * 25) @ Sc(0.85, 1, 0.75))
        vs, fs = sfera(8, 5, 0.22)
        c.aggiungi(vs, fs, m, M=T((sx * 0.62, 0, 0.78)) @ Ry(sx * 25) @ Sc(0.75, 1, 0.75))
    vs, fs = tubo([(0, -0.44, 0.92), (0, -0.44, 0.68), (0, -0.33, 0.36)], 0.03, 4)
    c.aggiungi(vs, fs, ott, contorno=False)
    vs, fs = tornio([(-0.05, 0.0), (0.0, 0.13), (0.05, 0.0)], 4, sfasa=0)
    c.aggiungi(vs, fs, ott, M=T((0, -0.44, 0.74)) @ Rx(90))
    cinta = [(0.42 * math.cos(rad(a)), -0.33 * math.sin(rad(a)), 0.28) for a in range(0, 361, 30)]
    c.aggiungi(*tubo(cinta, 0.045, 4), materiale("cuoio", "cuoio", rough=0.7), contorno=False)
    return c.contorna(SPESS)


def guanto_di_ferro():
    c = Costruttore()
    m, m2 = materiale("elmo", "elmo", rough=0.35, metal=0.35), materiale("elmo_scuro", "#6F8496", rough=0.4, metal=0.35)
    ott = materiale("ottone", "ottone", rough=0.35, metal=0.3)
    vs, fs = tornio([(0.0, 0.0), (0.0, 0.3), (0.3, 0.2), (0.42, 0.2), (0.42, 0.0)], 8)
    c.aggiungi(vs, fs, m2)
    vs, fs = tornio([(0.27, 0.0), (0.27, 0.235), (0.34, 0.235), (0.34, 0.0)], 8)
    c.aggiungi(vs, fs, ott)
    vs, fs = scatola(0.5, 0.24, 0.4)
    c.aggiungi(vs, fs, m, M=T((0, 0, 0.58)))
    for i, l in enumerate((0.3, 0.38, 0.36, 0.27)):
        x = (i - 1.5) * 0.128
        for j in range(3):                          # tre falangi a scaglie
            vs, fs = scatola(0.115, 0.2 - 0.03 * j, l / 3 + 0.02)
            c.aggiungi(vs, fs, m2 if j % 2 == 0 else m, M=T((x * (1 + 0.1 * j), -0.01 * j, 0.78 + l * (j + 0.5) / 3)) @ Ry((i - 1.5) * 5))
        vs, fs = ico(0, 0.04)
        c.aggiungi(vs, fs, ott, M=T((x, -0.125, 0.74)), contorno=False)
    vs, fs = tubo([(0.2, -0.02, 0.5), (0.36, -0.05, 0.62), (0.4, -0.06, 0.82)], [0.09, 0.085, 0.055], 6)
    c.aggiungi(vs, fs, m2)
    return c.contorna(SPESS)


def _fascia(c, z, r, h, mat, y=1.0, seg=12):
    """Cerchio pieno di metallo attorno a un corpo tondo."""
    vs, fs = cilindro(seg, r, None, h)
    c.aggiungi(vs, fs, mat, M=T((0, 0, z)) @ Sc(1, y, 1), contorno=False)


def botte():
    c = Costruttore()
    toni = sfumature("doghe", "#A56A3E", 0.12, rough=0.8, seme=3)
    fer = materiale("elmo_scuro", "#6F8496", rough=0.4, metal=0.35)
    c.aggiungi(*tornio([(0.0, 0.0), (0.0, 0.36), (0.3, 0.46), (0.6, 0.5), (0.9, 0.46), (1.2, 0.36), (1.2, 0.0)], 12), toni)
    for z, r in ((0.16, 0.44), (0.42, 0.5), (0.78, 0.5), (1.04, 0.44)):
        _fascia(c, z, r, 0.08, fer)
    c.aggiungi(*cilindro(8, 0.09, None, 0.12), materiale("legno_scuro", "#6A4028", rough=0.8), M=T((0, -0.5, 0.6)) @ Rx(90))
    return c.contorna(SPESS)


def lanterna():
    c = Costruttore()
    ott = materiale("ottone", "ottone", rough=0.35, metal=0.3)
    luce_m, fiam = materiale("vetro_lanterna", "#FFF0B8", rough=0.3, emis=0.7), materiale("cera", "oro", rough=0.4, emis=0.8)
    c.aggiungi(*tornio([(0.0, 0.0), (0.0, 0.36), (0.12, 0.34), (0.12, 0.0)], 8), ott)
    c.aggiungi(*tornio([(0.12, 0.0), (0.12, 0.25), (0.75, 0.25), (0.75, 0.0)], 8), luce_m, contorno=False)
    c.aggiungi(*goccia(0.09, 0.34, 6), fiam, M=T((0, -0.24, 0.2)), contorno=False)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        p = Vector((0.29 * math.cos(a), 0.29 * math.sin(a), 0.1))
        c.aggiungi(*asta(p, p + Vector((0, 0, 0.67)), 0.035, 5), ott)
    c.aggiungi(*tornio([(0.75, 0.0), (0.75, 0.37), (0.98, 0.13), (1.04, 0.0)], 8), ott)
    c.aggiungi(*tubo([(0.17 * math.cos(rad(a)), 0, 1.12 + 0.16 * math.sin(rad(a))) for a in range(-50, 231, 40)], 0.035, 5), ott)
    return c.contorna(SPESS)


def _anello(c, mat, x, z, r1, r2, d, seg=12):
    v, f = [], []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        for r, y in ((r1, -d / 2), (r2, -d / 2), (r2, d / 2), (r1, d / 2)):
            v.append((x + r * math.cos(a), y, z + r * math.sin(a)))
    for k in range(seg):
        o, q = 4 * k, 4 * ((k + 1) % seg)
        for j in range(4):
            f.append([o + j, o + (j + 1) % 4, q + (j + 1) % 4, q + j])
    c.aggiungi(*raddrizza(v, f), mat)


def chiave():
    """La chiave del portone di un castello: anello in alto, ingegno in basso."""
    c = Costruttore()
    oro_, sc = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3)
    _anello(c, oro_, 0, 1.18, 0.16, 0.34, 0.14)
    c.aggiungi(*asta((0, 0, 0.0), (0, 0, 0.9), 0.085, 8), oro_)
    for z, l in ((0.12, 0.34), (0.36, 0.26)):
        c.aggiungi(*scatola(l, 0.13, 0.15), oro_, M=T((l / 2, 0, z)))
    _fascia(c, 0.82, 0.14, 0.09, sc, seg=8)
    return c.contorna(SPESS)


def teiera():
    c = Costruttore()
    sm, or_ = materiale("teiera", "acqua", rough=0.35), materiale("oro_teiera", "oro", rough=0.35, metal=0.2)
    bia = materiale("teiera_b", "avorio", rough=0.4)
    c.aggiungi(*tornio([(0.0, 0.0), (0.0, 0.28), (0.12, 0.42), (0.38, 0.5), (0.62, 0.4), (0.74, 0.24), (0.74, 0.0)], 12), sm)
    c.aggiungi(*tornio([(0.74, 0.0), (0.74, 0.27), (0.84, 0.18), (0.88, 0.0)], 10), or_)
    c.aggiungi(*ico(1, 0.08), or_, M=T((0, 0, 0.94)))
    c.aggiungi(*tubo([(0.4, 0, 0.3), (0.62, 0, 0.42), (0.7, 0, 0.62), (0.82, 0, 0.76)], [0.14, 0.1, 0.075, 0.07], 7), sm)
    c.aggiungi(*tubo([(-0.38, 0, 0.6), (-0.62, 0, 0.66), (-0.74, 0, 0.46), (-0.62, 0, 0.24), (-0.42, 0, 0.2)], 0.05, 6), or_)
    for x in (-0.24, 0.0, 0.24):
        c.aggiungi(*ico(1, 0.075), bia, M=T((x, -0.46 + 0.25 * abs(x), 0.4)) @ Sc(1, 0.4, 1), contorno=False)
    return c.contorna(SPESS)


def sgabello():
    c = Costruttore()
    l1, l2, cu = materiale("legno", "legno", rough=0.8), materiale("legno_scuro", "#6A4028", rough=0.8), materiale("cuscino_rosso", "rosso", rough=0.8)
    for sx in (-1, 1):
        for y in (-0.2, 0.22):
            c.aggiungi(*asta((sx * 0.42, y * 1.3, 0.0), (sx * 0.28, y, 0.8), 0.06, 6), l1)
    c.aggiungi(*asta((-0.38, -0.24, 0.3), (0.38, -0.24, 0.3), 0.045, 5), l2)
    c.aggiungi(*tornio([(0.8, 0.0), (0.8, 0.46), (0.92, 0.46), (0.92, 0.0)], 12), l1, M=Sc(1, 0.8, 1))
    c.aggiungi(*tornio([(0.92, 0.0), (0.92, 0.42), (1.04, 0.36), (1.08, 0.0)], 12), cu, M=Sc(1, 0.8, 1))
    return c.contorna(SPESS)


def ancora():
    c = Costruttore()
    fer, oro_ = materiale("elmo_scuro", "#6F8496", rough=0.4, metal=0.35), materiale("ottone", "ottone", rough=0.35, metal=0.3)
    c.aggiungi(*asta((0, 0, 0.12), (0, 0, 1.12), 0.09, 7), fer)
    giro = [(0.55 * math.cos(rad(a)), 0, 0.62 + 0.55 * math.sin(rad(a))) for a in range(190, 351, 20)]
    c.aggiungi(*tubo(giro, [0.06, 0.08, 0.1, 0.11, 0.12, 0.11, 0.1, 0.08, 0.06], 6), fer)
    for sx in (-1, 1):
        c.aggiungi(*prisma([(sx * x, z) for x, z in ((0.72, 0.42), (0.36, 0.5), (0.58, 0.82))][::sx], 0.12), fer)
    c.aggiungi(*asta((-0.36, 0, 0.98), (0.36, 0, 0.98), 0.065, 6), oro_)
    _anello(c, oro_, 0, 1.27, 0.09, 0.18, 0.09, 10)
    return c.contorna(SPESS)


def liuto():
    c = Costruttore()
    cassa, tavola = materiale("legno", "legno", rough=0.6), materiale("tavola", "#E0AE6A", rough=0.6)
    scuro, corda = materiale("legno_scuro", "#6A4028", rough=0.8), materiale("corda", "avorio", rough=0.6)
    c.aggiungi(*tornio([(0.0, 0.0), (0.05, 0.24), (0.3, 0.42), (0.55, 0.34), (0.8, 0.14), (0.86, 0.0)], 12), cassa, M=Sc(1, 0.55, 1))
    vs, fs = tornio([(0.05, 0.0), (0.09, 0.2), (0.3, 0.35), (0.54, 0.28), (0.76, 0.11), (0.8, 0.0)], 12)
    c.aggiungi(vs, fs, tavola, M=T((0, -0.17, 0)) @ Sc(1, 0.24, 1), contorno=False)
    c.aggiungi(*cilindro(10, 0.105, None, 0.03), scuro, M=T((0, -0.255, 0.42)) @ Rx(90), contorno=False)
    c.aggiungi(*scatola(0.13, 0.12, 0.66), scuro, M=T((0, -0.1, 1.05)))
    c.aggiungi(*scatola(0.2, 0.12, 0.2), cassa, M=T((0, -0.06, 1.42)) @ Rx(-18))
    c.aggiungi(*scatola(0.22, 0.04, 0.04), scuro, M=T((0, -0.25, 0.18)), contorno=False)
    for x in (-0.036, 0.036):
        c.aggiungi(*scatola(0.018, 0.02, 1.2), corda, M=T((x, -0.27, 0.78)) @ Rx(-4), contorno=False)
    return c.contorna(SPESS)


def libro():
    """Un librone di ricette, chiuso, col segnalibro."""
    c = Costruttore()
    cop, pag = materiale("copertina", "viola", rough=0.7), materiale("carta", "avorio", rough=0.9)
    ott, seg = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("segnalibro", "rosso", rough=0.7)
    c.aggiungi(*scatola(0.86, 0.34, 1.08), pag, M=T((0.03, 0, 0.58)))
    for y in (-0.19, 0.19):
        c.aggiungi(*scatola(0.96, 0.06, 1.16), cop, M=T((0, y, 0.58)))
    c.aggiungi(*scatola(0.1, 0.4, 1.16), cop, M=T((-0.46, 0, 0.58)))
    for x in (-0.36, 0.4):
        for z in (0.1, 1.06):
            c.aggiungi(*scatola(0.17, 0.03, 0.17), ott, M=T((x, -0.23, z)), contorno=False)
    c.aggiungi(*_stella_piatta(5, 0.24, 0.11, 0.04), ott, M=T((0.02, -0.24, 0.6)), contorno=False)
    c.aggiungi(*scatola(0.12, 0.03, 0.34), seg, M=T((0.24, -0.02, 1.22)))
    return c.contorna(SPESS)


def sveglia():
    c = Costruttore()
    corpo_m, qua = materiale("sveglia", "rosso", rough=0.4), materiale("quadrante", "avorio", rough=0.5)
    ott, nero = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("nero_morbido", "ombra", rough=0.7)
    c.aggiungi(*cilindro(14, 0.46, None, 0.32), corpo_m, M=T((0, 0, 0.56)) @ Rx(90))
    c.aggiungi(*cilindro(14, 0.36, None, 0.04), qua, M=T((0, -0.17, 0.56)) @ Rx(90), contorno=False)
    for a, l, w in ((0, 0.26, 0.045), (110, 0.19, 0.055)):
        c.aggiungi(*scatola(w, 0.03, l), nero, M=T((0, -0.2, 0.56)) @ Ry(a) @ T((0, 0, l / 2)), contorno=False)
    for k in range(4):
        c.aggiungi(*ico(0, 0.035), nero, M=T((0, -0.2, 0.56)) @ Ry(90 * k) @ T((0, 0, 0.3)), contorno=False)
    for sx in (-1, 1):
        c.aggiungi(*tornio([(0.0, 0.0), (0.0, 0.2), (0.1, 0.17), (0.17, 0.0)], 8), ott, M=T((sx * 0.27, 0, 0.98)) @ Ry(sx * 32))
        c.aggiungi(*asta((sx * 0.24, 0, 0.22), (sx * 0.36, 0, 0.0), 0.055, 6), ott)
    c.aggiungi(*tubo([(-0.1, 0, 1.14), (-0.07, 0, 1.28), (0.07, 0, 1.28), (0.1, 0, 1.14)], 0.035, 5), ott)
    return c.contorna(SPESS)


def corno():
    """Corno da richiamo, con la bocca in ottone e la cinghia."""
    c = Costruttore()
    oss, ott = materiale("corno_chiaro", "#E9DDB8", rough=0.5), materiale("ottone", "ottone", rough=0.35, metal=0.3)
    nero, cu = materiale("nero_morbido", "ombra", rough=0.7), materiale("cuoio", "cuoio", rough=0.7)
    per = [(-0.62, 0, 0.95), (-0.5, 0, 0.58), (-0.24, 0, 0.32), (0.1, 0, 0.3), (0.38, 0, 0.5), (0.52, 0, 0.8)]
    c.aggiungi(*tubo(per, [0.05, 0.09, 0.14, 0.2, 0.27, 0.34], 9), oss)
    d = (Vector(per[5]) - Vector(per[4])).normalized()
    M = T(Vector(per[5])) @ verso(d)
    c.aggiungi(*tornio([(-0.06, 0.0), (-0.06, 0.37), (0.07, 0.4), (0.07, 0.0)], 10), ott, M=M)
    c.aggiungi(*cilindro(10, 0.3, None, 0.03), nero, M=M @ T((0, 0, 0.07)), contorno=False)
    c.aggiungi(*ico(1, 0.085), ott, M=T((-0.63, 0, 1.0)))
    c.aggiungi(*tubo([(-0.42, -0.08, 0.5), (-0.2, -0.1, 0.12), (0.12, -0.12, 0.06), (0.3, -0.16, 0.34)], 0.032, 5), cu)
    return c.contorna(SPESS)


def lisca():
    """L'avanzo della cena: una lisca di pesce, testa in su."""
    c = Costruttore()
    o1, o2, nero = materiale("osso", "#EFE6CC", rough=0.6), materiale("squama", "#7FA8C9", rough=0.5), materiale("nero_morbido", "ombra", rough=0.7)
    c.aggiungi(*asta((0, 0, 0.2), (0, 0, 1.05), 0.05, 6), o1)
    for i, l in enumerate((0.2, 0.3, 0.36, 0.38)):
        z = 0.38 + 0.18 * i
        c.aggiungi(*tubo([(-l, 0, z - 0.1), (0, 0, z), (l, 0, z - 0.1)], [0.02, 0.045, 0.02], 5), o1)
    c.aggiungi(*prisma([(0, 0.34), (-0.32, 0.0), (0, 0.1), (0.32, 0.0)], 0.1), o2)
    c.aggiungi(*tornio([(0.98, 0.0), (1.02, 0.28), (1.2, 0.3), (1.42, 0.15), (1.5, 0.0)], 9), o2, M=Sc(1, 0.6, 1))
    for sx in (-1, 1):
        c.aggiungi(*cilindro(8, 0.075, None, 0.05), o1, M=T((sx * 0.13, -0.17, 1.2)) @ Rx(90), contorno=False)
        c.aggiungi(*scatola(0.1, 0.03, 0.028), nero, M=T((sx * 0.13, -0.2, 1.2)) @ Ry(45), contorno=False)
        c.aggiungi(*scatola(0.1, 0.03, 0.028), nero, M=T((sx * 0.13, -0.2, 1.2)) @ Ry(-45), contorno=False)
    return c.contorna(SPESS)


OGGETTI = {"elmo": elmo, "scudo": scudo, "ruota": ruota_carro, "stivale": stivale, "alberello": alberello,
           "campana": campana, "ombrello": ombrello, "corazza": corazza, "guanto-di-ferro": guanto_di_ferro,
           "botte": botte, "lanterna": lanterna, "chiave": chiave, "teiera": teiera, "sgabello": sgabello, "ancora": ancora,
           "liuto": liuto, "libro": libro, "sveglia": sveglia, "corno": corno, "lisca": lisca}
# Pose degli oggetti: matrice rispetto al punto della gengiva fra i due denti (incastrato), o alla base
POSE_OGGETTI = {
    "incastrato": T((0, -0.1, -0.5)) @ Rx(-6) @ Ry(16),     # metà sotto il filo della gengiva
    "libero": T((0, 0, 0.35)) @ Ry(-14),
    "mensola": Sc(0.62, 0.62, 0.62),
}


def incastrato(nome, versione="tartaro"):
    """Quadretto: l'oggetto infilato fra due molari, con il pezzo di gengiva che lo copre a metà."""
    c = Costruttore()
    c.unisci(OGGETTI[nome](), T((0, 0, 0.1)) @ Ry(16) @ T((0, 0, -0.15)))
    for sx in (-1, 1):
        c.unisci(dente("molare", versione if sx < 0 else "lucido"), T((sx * 1.05, 0.05, 0.35)) @ Ry(sx * 5))
    vs, fs = ico(2, 1.0)
    c.aggiungi(vs, fs, materiale("gengiva", "gengiva", rough=0.5), M=T((0, -0.05, 0.25)) @ Sc(1.95, 0.85, 0.55))
    return c


# ---------------------------------------------------------------------------
# EFFETTI (stesso numero di pezzi in ogni fotogramma: nei .glb sono shape key)
# ---------------------------------------------------------------------------
def _materia_effetto(nome, colore, emis):
    return materiale(nome, colore, rough=0.9, emis=emis)


def fumo(i=0, n=6):
    """Sbuffo dalle narici: sale lungo +z da un'origine alla narice. Vicino al naso è arancio brace."""
    c = Costruttore()
    t = i / (n - 1)
    toni = [_materia_effetto("fumo_brace", "brace", 0.9), _materia_effetto("fumo_a", "#A99BC2", 0.2),
            _materia_effetto("fumo_b", "#CFC5E0", 0.2), _materia_effetto("fumo_c", "#83739F", 0.18)]
    rnd = random.Random(31)
    for k in range(9):
        nasc = k / 9 * 0.75
        eta = max(0.0, min(1.0, (t + 0.12 - nasc * 0.7) / 0.6))
        r0, fase, tono = rnd.uniform(0.75, 1.15), rnd.uniform(0, 6.28), rnd.choice((1, 2, 3))
        vive = eta * (1 - max(0.0, (t - 0.8) / 0.4) * (k < 3))
        z = 2.5 * eta ** 0.8 * (1.05 - 0.055 * k) + 0.1
        x = 0.34 * math.sin(2.2 * z + fase) * (0.25 + eta)
        r = max(0.012, r0 * (0.16 + 0.34 * math.sin(math.pi * min(1, 0.15 + 0.75 * vive))) * min(1, eta * 4))
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, toni[0] if k >= 7 else toni[tono], M=T((x, 0.05 * k, z)) @ Rz(47 * k))
    return c


def fiammata(i=0, n=8):
    """Vampata vista di fronte: tre strati di lingue (rosso, brace, giallo) che scoppiano e si spengono."""
    c = Costruttore()
    cresc = [0.22, 0.5, 0.82, 1.0, 1.04, 0.92, 0.62, 0.3][i * 8 // n]
    dentro = [1.0, 1.0, 1.0, 0.95, 0.8, 0.55, 0.28, 0.08][i * 8 // n]
    strati = ((_materia_effetto("fiamma_rossa", "fiamma_rossa", 0.85), 2.5, 0.72, 0.0, 1.0),
              (_materia_effetto("fiamma_brace", "brace", 1.0), 1.95, 0.6, -0.5, 0.3 + 0.7 * dentro),
              (_materia_effetto("fiamma_gialla", "fiamma", 1.15), 1.3, 0.46, -1.0, dentro))
    for s, (m, l, r, y, k) in enumerate(strati):
        for j in range(11):
            a = 360 * j / 11 + 13 * s + 9 * math.sin(i * 1.7 + j)
            su = 1.0 + 0.32 * math.cos(rad(a)) + 0.2 * math.sin(i * 2.1 + j * 2.3)     # le lingue in alto sono più lunghe
            stacco = max(0.0, (i / (n - 1) - 0.6)) * 2.2 * (s == 0)
            vs, fs = goccia(r * cresc * max(0.05, k), l * cresc * max(0.05, k) * su, 6)
            c.aggiungi(vs, fs, m, M=T((0, y, 0)) @ Ry(a) @ T((0, 0, stacco * cresc)))
        vs, fs = ico(1, max(0.02, 0.95 * r * cresc * k * (1.0 if i < 5 else 0.4)))
        c.aggiungi(vs, fs, m, M=T((0, y - 0.1, 0)) @ Sc(1.5, 0.6, 1.5))
    return c


def vapore():
    c = Costruttore()
    a_, b_ = _materia_effetto("vapore_a", "#D8F5F1", 0.15), _materia_effetto("vapore_b", "#A9DDD8", 0.12)
    for j in range(3):
        for k in range(6):
            z = 0.25 + 0.36 * k
            vs, fs = ico(1, 0.36 - 0.055 * abs(k - 2))
            c.aggiungi(vs, fs, a_ if (j + k) % 2 else b_, M=T(((j - 1) * 0.75 + 0.2 * math.sin(1.4 * k + j), 0.1 * j, z)) @ Sc(0.8, 0.6, 1.1))
    return c


def _stella_piatta(punte, r1, r2, spess, sfasa=0.0):
    cont = []
    for k in range(punte * 2):
        a = math.pi * k / punte + sfasa
        r = r1 if k % 2 == 0 else r2
        cont.append((r * math.sin(a), r * math.cos(a)))
    v = [(0, -spess, 0), (0, spess, 0)] + [(x, 0, z) for x, z in cont]
    n = len(cont)
    f = [[0, 2 + (k + 1) % n, 2 + k] for k in range(n)] + [[1, 2 + k, 2 + (k + 1) % n] for k in range(n)]
    return v, f


def stella_luccichio():
    """Luccichio del dente pulito: stella a quattro punte con due sorelline."""
    c = Costruttore()
    m, b = _materia_effetto("luccichio", "#FFFFFF", 1.2), _materia_effetto("luccichio_b", "#C9FFF6", 1.0)
    c.aggiungi(*_stella_piatta(4, 0.75, 0.16, 0.12), m, M=T((0, 0, 0.75)))
    c.aggiungi(*_stella_piatta(4, 0.3, 0.07, 0.06), b, M=T((0.55, -0.05, 1.25)))
    c.aggiungi(*_stella_piatta(4, 0.22, 0.05, 0.05), b, M=T((-0.5, -0.05, 0.32)))
    return c


def lampo_sorriso():
    """Lampo del sorriso finale: raggiera a due corone con il cuore bianco."""
    c = Costruttore()
    m1, m2, m3 = (_materia_effetto("lampo_a", "#FFD070", 0.6), _materia_effetto("lampo_b", "avorio", 1.1),
                  _materia_effetto("luccichio", "#FFFFFF", 1.2))
    c.aggiungi(*_stella_piatta(12, 2.0, 0.95, 0.15), m1, M=T((0, 0.1, 2.0)))
    c.aggiungi(*_stella_piatta(12, 1.45, 0.8, 0.2, math.pi / 12), m2, M=T((0, -0.12, 2.0)))
    c.aggiungi(*_stella_piatta(4, 1.7, 0.3, 0.25), m3, M=T((0, -0.35, 2.0)))
    return c


# ---------------------------------------------------------------------------
# STUDIO NELLA CAVERNA
# ---------------------------------------------------------------------------
def _roccia(seme=7):
    toni = [materiale("roccia_a", "roccia", rough=0.95), materiale("roccia_b", "roccia2", rough=0.95), materiale("roccia_c", "roccia3", rough=0.95)]
    return lambda k, fa: toni[random.Random(seme * 101 + k).choice((0, 1, 1, 2))]


def cornice_roccia(w=5.0, h=8.9, lato=9.0, alto=13.0, seme=3):
    """Anello di roccia a grandi facce attorno al muso, centrato in x = 0 e a metà altezza."""
    c = Costruttore()
    rnd = random.Random(seme)
    n = 26
    an = [[], [], [], []]
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = pot(math.cos(a), 0.55), pot(math.sin(a), 0.55)
        for j, (kw, y, g) in enumerate(((0.0, 1.8, 0.35), (0.22, -0.6, 0.45), (0.6, -0.2, 0.5), (1.0, 0.8, 0.0))):
            ww, hh = w + (lato - w) * kw, h + (alto - h) * kw
            an[j].append((ww * ca + rnd.uniform(-g, g), y + rnd.uniform(-g, g), alto + hh * sa + rnd.uniform(-g, g)))
    vs, fs = loft(an)
    c.aggiungi(vs, [[f[0], f[1], f[2]] for f in fs] + [[f[0], f[2], f[3]] for f in fs], _roccia(seme))
    return c


def cristalli(colore="acqua", seme=2, n=6, alto=1.7):
    c = Costruttore()
    m = materiale("cristallo_" + colore, colore, rough=0.15, emis=0.3)
    m2 = materiale("cristallo_chiaro_" + colore, {"acqua": "#A5F0E6", "ametista": "#CDB0F5"}[colore], rough=0.15, emis=0.3)
    rnd = random.Random(seme)
    for i in range(n):
        a = -58 + 116 * i / (n - 1) + rnd.uniform(-6, 6)
        l = alto * (1.0 - 0.45 * abs(a) / 60) * rnd.uniform(0.85, 1.1)
        r = l * rnd.uniform(0.13, 0.17)
        vs, fs = tornio([(-0.2, 0.0), (-0.15, r * 0.8), (l * 0.75, r), (l, 0.0)], 6)
        c.aggiungi(vs, fs, lambda k, fa: m2 if k % 6 in (3, 4) else m, M=T((a * 0.006, rnd.uniform(-0.25, 0.25), 0.15)) @ Ry(a) @ Rz(rnd.uniform(0, 50)))
    vs, fs = ico(1, 0.55)
    c.aggiungi(vs, fs, _roccia(4), M=T((0, 0, 0.05)) @ Sc(1.5, 1, 0.45))
    return c


def poltrona():
    c = Costruttore()
    p1, cus, bor = _roccia(5), materiale("cuscino", "magenta", rough=0.8), materiale("cuscino_b", "#8E3580", rough=0.8)
    for sx, sy, sz, x, y, z, rx in ((2.6, 2.0, 0.7, 0, 0, 0.35, 0), (2.4, 0.6, 2.6, 0, 0.95, 1.75, -12), (0.5, 2.0, 0.6, -1.3, 0, 1.2, 0),
                                    (0.5, 2.0, 0.6, 1.3, 0, 1.2, 0), (0.42, 0.5, 0.7, -1.3, -0.6, 0.65, 0), (0.42, 0.5, 0.7, 1.3, -0.6, 0.65, 0)):
        vs, fs = scatola(sx, sy, sz)
        c.aggiungi(vs, fs, p1, M=T((x, y, z)) @ Rx(rx))
    vs, fs = scatola(1.9, 1.7, 0.3)
    c.aggiungi(vs, fs, cus, M=T((0, -0.15, 0.82)))
    vs, fs = scatola(1.7, 0.3, 1.5)
    c.aggiungi(vs, fs, cus, M=T((0, 0.6, 1.7)) @ Rx(-12))
    vs, fs = cilindro(8, 0.32, None, 1.7)            # poggiatesta a rullo
    c.aggiungi(vs, fs, bor, M=T((0, 0.98, 3.05)) @ Ry(90))
    return c.contorna(0.035)


def lampada():
    """Lampada da dentista: base a muro in alto (origine), braccio snodato, piatto verso il basso a sinistra."""
    c = Costruttore()
    ott, sc = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3)
    luce_m = materiale("lampada_luce", "#FFF1C9", rough=0.3, emis=2.2)
    snodi = [Vector((0, 0, 0)), Vector((-0.5, -0.4, 1.7)), Vector((-2.1, -0.8, 1.2)), Vector((-2.6, -1.0, 0.35))]
    vs, fs = cilindro(10, 0.45, 0.32, 0.3)
    c.aggiungi(vs, fs, sc, M=T((0, 0, 0.0)))
    for a, b in zip(snodi[:-1], snodi[1:]):
        c.aggiungi(*asta(a, b, 0.09, 6), ott)
        c.aggiungi(*asta(a + Vector((0.05, 0.16, 0.05)), b + Vector((0.05, 0.16, 0.05)), 0.045, 5), sc)
    for p in snodi[1:]:
        vs, fs = cilindro(8, 0.19, None, 0.36)
        c.aggiungi(vs, fs, sc, M=T(p) @ Rx(90))
    M = T(snodi[-1]) @ verso((-0.45, -0.35, -1.0))
    vs, fs = tornio([(-0.05, 0.0), (0.0, 0.25), (0.3, 0.85), (0.5, 0.95), (0.5, 0.0)], 12)
    c.aggiungi(vs, fs, ott, M=M)
    vs, fs = tornio([(0.5, 0.0), (0.51, 0.8), (0.6, 0.6), (0.62, 0.0)], 12)
    c.aggiungi(vs, fs, luce_m, M=M, contorno=False)
    return c.contorna(0.025)


def catino():
    """Il catino per sciacquarsi, grande come una piscina."""
    c = Costruttore()
    ott, acq = materiale("ottone", "ottone", rough=0.35, metal=0.3), materiale("acqua_catino", "acqua", rough=0.1, emis=0.2)
    vs, fs = tornio([(0, 0), (0, 0.9), (0.2, 0.75), (0.45, 1.3), (1.0, 1.75), (1.12, 1.85), (1.2, 1.75), (0.95, 1.55), (0.94, 0)], 14)
    c.aggiungi(vs, fs, ott)
    vs, fs = tornio([(0.9, 0.0), (0.98, 1.55), (1.0, 0.0)], 14)
    c.aggiungi(vs, fs, acq, contorno=False)
    c.aggiungi(*tubo([(1.3, 0.9, 0.9), (1.35, 0.95, 2.0), (1.1, 0.7, 2.4), (0.7, 0.4, 2.35), (0.6, 0.3, 2.05)], 0.11, 7), materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3))
    c.unisci(schiuma(9, 9, 0.6), T((-0.6, -0.3, 0.95)) @ Sc(0.9, 0.9, 0.9))
    return c.contorna(0.03)


def diplomi():
    """Tre diplomi appesi storti."""
    c = Costruttore()
    carta, riga, l1 = materiale("carta", "avorio", rough=0.9), materiale("inchiostro", "notte", rough=0.9), materiale("legno", "legno", rough=0.8)
    sig = materiale("sigillo", "rosso", rough=0.6)
    for x, z, w, h, g in ((-1.05, 1.0, 1.1, 0.85, -9), (0.25, 0.75, 0.85, 1.1, 6), (1.3, 1.15, 1.0, 0.78, 13)):
        M = T((x, 0, z)) @ Ry(g)
        vs, fs = scatola(w + 0.18, 0.1, h + 0.18)
        c.aggiungi(vs, fs, l1, M=M)
        vs, fs = scatola(w, 0.06, h)
        c.aggiungi(vs, fs, carta, M=M @ T((0, -0.04, 0)), contorno=False)
        for i in range(3):
            vs, fs = scatola(w * (0.5 if i == 0 else 0.72), 0.02, 0.045)
            c.aggiungi(vs, fs, riga, M=M @ T((0, -0.075, h * (0.28 - 0.2 * i))), contorno=False)
        vs, fs = cilindro(8, 0.1, None, 0.03)
        c.aggiungi(vs, fs, sig, M=M @ T((w * 0.28, -0.08, -h * 0.33)) @ Rx(90), contorno=False)
    return c.contorna(0.022)


def mensola():
    """Mensola dei ricordi, vuota: gli oggetti ci vanno sopra con POSE_OGGETTI['mensola'] a z = 0,6."""
    c = Costruttore()
    l1, ott = materiale("legno", "legno", rough=0.8), materiale("ottone_scuro", "#B07F33", rough=0.4, metal=0.3)
    vs, fs = scatola(5.0, 0.9, 0.16)
    c.aggiungi(vs, fs, l1, M=T((0, 0, 0.52)))
    for sx in (-1, 1):
        c.aggiungi(*tubo([(sx * 1.9, 0.4, 0.0), (sx * 1.9, -0.05, 0.12), (sx * 1.9, -0.3, 0.45)], 0.06, 5), ott)
        c.aggiungi(*asta((sx * 1.9, 0.4, 0.0), (sx * 1.9, 0.4, 0.45), 0.06, 5), ott)
    return c.contorna(0.022)


def scala():
    c = Costruttore()
    l1, l2 = materiale("legno", "legno", rough=0.8), materiale("legno_scuro", "#6A4028", rough=0.8)
    for sx in (-1, 1):
        vs, fs = scatola(0.12, 0.14, 4.0)
        c.aggiungi(vs, fs, l1, M=T((sx * 0.42, 0, 2.0)) @ Ry(-sx * 1.5))
    for i in range(8):
        c.aggiungi(*asta((-0.45, 0, 0.35 + 0.47 * i), (0.45, 0, 0.35 + 0.47 * i), 0.05, 5), l2)
    return c.contorna(0.02)


def drago_seduto(nome, giornale=True):
    """Drago intero seduto (alto circa 2,6) che legge il giornale: per la sala d'attesa del menu."""
    D = DRAGHI[nome]
    c = Costruttore()
    pelle, scuro, ventre = _toni(nome, D)
    osso = materiale("corno_" + nome, {"verdone": "#E9DDB8", "violetta": "#F0C6E8", "tizzone": "#5A3A44"}[nome], rough=0.6)
    iride, nero = materiale("iride", D["iride"], rough=0.25, emis=0.18), materiale("nero_morbido", "ombra", rough=0.7)
    vs, fs = tornio([(0, 0), (0.08, 0.6), (0.55, 0.75), (1.1, 0.55), (1.5, 0.32), (1.6, 0)], 9)
    c.aggiungi(vs, fs, pelle)
    vs, fs = ico(1, 0.6)
    c.aggiungi(vs, fs, ventre, M=T((0, -0.32, 0.68)) @ Sc(0.85, 0.75, 1.05), contorno=False)
    for sx in (-1, 1):
        c.aggiungi(*tubo([(sx * 0.42, -0.2, 0.3), (sx * 0.55, -0.85, 0.28), (sx * 0.58, -1.05, 0.3)], [0.26, 0.24, 0.2], 7), pelle)
        vs, fs = ico(1, 0.25)
        c.aggiungi(vs, fs, scuro, M=T((sx * 0.58, -1.15, 0.36)) @ Sc(0.85, 0.6, 1.15))
        c.aggiungi(*tubo([(sx * 0.42, -0.1, 1.15), (sx * 0.78, -0.45, 0.95), (sx * 0.62, -0.92, 1.1)], [0.17, 0.15, 0.13], 6), pelle)
        # ali piccole ripiegate
        c.aggiungi([(sx * 0.35, 0.3, 1.2), (sx * 1.15, 0.45, 1.75), (sx * 1.2, 0.45, 1.1), (sx * 0.95, 0.4, 0.65), (sx * 0.4, 0.38, 0.6)],
                   [[0, 1, 2, 3, 4]], scuro, contorno=False)
    c.aggiungi(*tubo([(0, 0.4, 0.3), (0.7, 0.6, 0.18), (1.25, 0.2, 0.14), (1.45, -0.35, 0.16)], [0.35, 0.24, 0.14, 0.03], 6), pelle)
    # testa
    Mt = T((0, -0.12, 1.95)) @ Rx(8) @ Sc(1.22, 1.22, 1.22)
    vs, fs = ico(2, 0.52)
    c.aggiungi(vs, fs, pelle, M=Mt @ Sc(1.05, 0.9, 0.85))
    vs, fs = ico(1, 0.4)
    c.aggiungi(vs, fs, pelle, M=Mt @ T((0, -0.45, -0.12)) @ Sc(1.1, 0.95, 0.68))
    for sx in (-1, 1):
        vs, fs = ico(1, 0.06)
        c.aggiungi(vs, fs, scuro, M=Mt @ T((sx * 0.16, -0.8, 0.02)), contorno=False)
        vs, fs = sfera(8, 6, 0.17 * D["occhio"])
        c.aggiungi(vs, fs, iride, M=Mt @ T((sx * 0.27, -0.33, 0.3)))
        vs, fs = cilindro(8, 0.075, None, 0.04)
        c.aggiungi(vs, fs, nero, M=Mt @ T((sx * 0.26, -0.33 - 0.165 * D["occhio"], 0.26)) @ Rx(100), contorno=False)
        if D["corna"] == "ventaglio":
            for a in (30, 58, 86):
                vs, fs = goccia(0.12, 0.6, 5)
                c.aggiungi(vs, fs, sfumature("cresta_violetta", "magenta", 0.08, seme=5), M=Mt @ T((sx * 0.38, 0.1, 0.12)) @ Ry(sx * a) @ Sc(1, 0.4, 1))
        elif D["corna"] == "lunghe":
            c.aggiungi(*tubo([(sx * 0.3, 0.05, 0.35), (sx * 0.55, 0.05, 0.55), (sx * 0.75, 0, 0.42), (sx * 0.72, -0.08, 0.2)], [0.12, 0.1, 0.07, 0.02], 6), osso, M=Mt)
            mus = sfumature("muschio", "muschio", 0.09, rough=0.95, seme=6)
            vs, fs = ico(1, 0.14)
            c.aggiungi(vs, fs, mus, M=Mt @ T((sx * 0.27, -0.42, 0.5)) @ Ry(sx * 12) @ Sc(1.4, 0.8, 0.6), contorno=False)
            vs, fs = goccia(0.16, 0.5, 5)
            c.aggiungi(vs, fs, mus, M=Mt @ T((sx * 0.13, -0.55, -0.3)) @ Ry(180 - sx * 8))
        else:
            c.aggiungi(*tubo([(sx * 0.28, 0.05, 0.35), (sx * 0.36, 0.02, 0.6), (sx * 0.34, -0.03, 0.74)], [0.1, 0.08, 0.02], 6), osso, M=Mt)
    if giornale:
        carta, riga = materiale("carta", "avorio", rough=0.9), materiale("inchiostro", "notte", rough=0.9)
        for sx in (-1, 1):
            M = T((0, -1.08, 1.02)) @ Rx(-14) @ Rz(sx * -16)
            vs, fs = scatola(0.72, 0.03, 0.86)
            c.aggiungi(vs, fs, carta, M=M @ T((sx * 0.36, 0, 0)))
            vs, fs = scatola(0.56, 0.02, 0.09)
            c.aggiungi(vs, fs, riga, M=M @ T((sx * 0.36, -0.02, 0.3)), contorno=False)
            for i in range(4):
                vs, fs = scatola(0.56 if i % 2 else 0.44, 0.02, 0.035)
                c.aggiungi(vs, fs, riga, M=M @ T((sx * 0.36, -0.02, 0.12 - 0.13 * i)), contorno=False)
            vs, fs = ico(1, 0.12)
            c.aggiungi(vs, fs, pelle, M=T((sx * 0.7, -0.93, 1.05)))
    return c.contorna(0.025)


def panca():
    """Panca di pietra della sala d'attesa, con la targhetta a forma di dente."""
    c = Costruttore()
    vs, fs = scatola(9.0, 1.9, 0.5)
    c.aggiungi(vs, fs, _roccia(8), M=T((0, 0, 0.75)))
    for x in (-3.4, 0, 3.4):
        vs, fs = scatola(0.9, 1.5, 0.55)
        c.aggiungi(vs, fs, _roccia(9), M=T((x, 0, 0.27)))
    vs, fs = scatola(9.2, 0.35, 2.2)
    c.aggiungi(vs, fs, _roccia(10), M=T((0, 1.0, 1.9)))
    return c.contorna(0.03)


ATTESA_X = {"verdone": -2.9, "violetta": 0.0, "tizzone": 2.9}


def sala_attesa():
    """Tutta la sala d'attesa in un pezzo (per il menu e per il render); nei .glb i draghi sono separati."""
    c = Costruttore()
    c.unisci(panca())
    for nome, x in ATTESA_X.items():
        c.unisci(drago_seduto(nome), T((x, 0.05, 1.0)))
    return c


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali, in file come su una bacheca
# ---------------------------------------------------------------------------
def tutto_il_drago(nome, espressione="normale", specchio=False, versione="lucido", **cambi):
    """Il muso intero con i suoi denti in un solo Costruttore (per la bacheca)."""
    c = Costruttore()
    for p in drago(nome, espressione, specchio, **cambi).values():
        c.unisci(p)
    for t in posti_denti(nome, espressione, specchio=specchio, **cambi):
        c.unisci(dente(t["tipo"], "oro" if t["oro"] else versione, specchio=t["specchio"]), t["M"])
    return c


def unione(*parti):
    c = Costruttore()
    for p, M in parti:
        c.unisci(p, M)
    return c


def mensola_piena():
    parti = [(mensola(), Matrix.Identity(4))]
    for i, n in enumerate(("elmo", "campana", "scudo", "stivale", "ombrello")):
        parti.append((OGGETTI[n](), T((-1.95 + 0.98 * i, -0.05, 0.62)) @ POSE_OGGETTI["mensola"]))
    return unione(*parti)


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E9E6F2", 0.55)
    L = 16.4                                        # larghezza utile della bacheca
    pezzo = lambda n, k, **e: drago(n, **e)[k]
    file_ = [
        (4.25, [(tutto_il_drago("verdone", "assonnato", versione="tartaro"), 0.235), (tutto_il_drago("violetta", "irritato"), 0.235),
                (tutto_il_drago("violetta", "sbadiglio", specchio=True), 0.225), (tutto_il_drago("tizzone", "sorriso"), 0.235),
                (tutto_il_drago("verdone", "solletico"), 0.235)]),
        (1.55, [(pezzo("verdone", "mandibola", mand=m), 0.15) for m in ("aperta", "socchiusa", "chiusa")]
         + [(_lingua(p, 2.3), 0.27) for p in LINGUE]
         + [(unione((pezzo("violetta", "occhi"), Matrix.Identity(4)), (pezzo("violetta", "palpebre", palp=PALPEBRE[p]), Matrix.Identity(4))), 0.21) for p in PALPEBRE]
         + [(pezzo("tizzone", "narici", narici=s_), 0.32) for s_ in ("normali", "accese")]),
        (2.15, [(dottoressa(p), 1.25) for p in POSE_DOTTORESSA] + [(strumento(s_), 0.56) for s_ in STRUMENTI]
         + [(strumento("pinza", 0.0), 0.56), (dottoressa_al_lavoro(gradi=25), 0.62)]),
        (1.7, [(dente(t, v), 0.72) for t in ("incisivo", "canino", "molare") for v in ("lucido", "tartaro", "oro")]
         + [(dente("molare", "tartaro", pulito=lambda p: p.x < 0.05), 0.72), (dente_giudizio(), 0.66), (schiuma(), 0.8)]),
        (1.65, [(f(), 0.84) for f in list(OGGETTI.values())[:9]] + [(incastrato("elmo"), 0.62)]),
        (1.65, [(f(), 0.84) for f in list(OGGETTI.values())[9:]]),
        (1.35, [(fumo(i), 0.42) for i in range(6)] + [(fiammata(i), 0.21) for i in range(8)]
         + [(vapore(), 0.45), (stella_luccichio(), 0.62), (lampo_sorriso(), 0.3)]),
        (2.05, [(cornice_roccia(), 0.068), (poltrona(), 0.5), (lampada(), 0.52), (catino(), 0.52), (cristalli("acqua"), 0.75),
                (cristalli("ametista", 5), 0.75)]),
        (2.0, [(scala(), 0.42), (diplomi(), 0.62), (mensola_piena(), 0.85), (sala_attesa(), 0.47)]),
    ]
    alt = sum(h for h, _ in file_) + 0.25
    z = alt - 0.1
    muro, rip = materiale("bacheca", "#A6A2B4", rough=0.95), materiale("ripiano", "#C9C5D6", rough=0.95)
    b = Costruttore()
    b.aggiungi(*scatola(60, 0.2, 60), muro, M=T((0, 2.2, alt / 2)))
    for h, elementi in file_:
        z -= h
        b.aggiungi(*scatola(L + 0.4, 3.3, 0.07), rip, M=T((0, 0.5, z - 0.035)))
        larghi = []
        for c, k in elementi:
            xs = [p[0] for p in c.v]
            larghi.append((max(xs) - min(xs)) * k)
        vuoto = (L - sum(larghi)) / len(elementi)
        x = -L / 2 + vuoto / 2
        for (c, k), w in zip(elementi, larghi):
            xs, ys, zs = zip(*c.v)
            cy = (min(ys) + max(ys)) / 2
            M = T((x + w / 2, 0, z)) @ Sc(k, k, k) @ T((-(min(xs) + max(xs)) / 2, -cy, -min(zs)))
            oggetto(c.mesh("m"), M)
            x += w + vuoto
    oggetto(b.mesh("bacheca"))
    luce("principale", 2.3, "#FFF6EA", direzione=(-0.35, 0.8, -0.5), ang=8)
    luce("riempimento", 0.9, "#E6F0FF", direzione=(0.8, 0.6, -0.1), ang=25)
    camera(sc, (0, -60, alt / 2 + 6.0), (0, 0, alt / 2 + 0.05), orto=max(alt, L) + 0.75)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale, come sul telefono
# ---------------------------------------------------------------------------
def luce_area(nome, pos, guarda, watt, colore, lato=2.0):
    ld = bpy.data.lights.new(nome, "AREA")
    ld.energy, ld.size, ld.color = watt, lato, lineare(colore)[:3]
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(guarda) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    return ob


def render_scena():
    """Verdone fuma dalle narici mentre la dottoressa sta ancora strofinando: resto o tolgo la mano?"""
    sc = svuota_scena()
    mondo(sc, "#5A4A8C", 0.5)
    nome, esp = "verdone", "irritato"
    cambi = dict(palp=(-14, -52), sguardo=(-0.08, -0.42), ciglia=14)
    for k, c in drago(nome, esp, **cambi).items():
        oggetto(c.mesh(k))
    # denti: due già lucidi, uno a metà sotto lo spazzolone, gli altri col tartaro
    lucidi = {("sopra", 1), ("sopra", 2), ("sotto", 3)}
    a_meta = ("sopra", 3)
    for t in posti_denti(nome, esp, **cambi):
        chi = (t["fila"], t["i"])
        if chi == ("sotto", 5):                     # qui c'è l'elmo
            continue
        if chi == a_meta:                           # girato di 180 gradi: la sua destra è la nostra sinistra
            c = dente(t["tipo"], "tartaro", pulito=lambda p: p.x > -0.08, specchio=False)
        else:
            c = dente(t["tipo"], "lucido" if chi in lucidi else "tartaro", specchio=t["specchio"])
        oggetto(c.mesh("dente"), t["M"])
        if chi in (("sopra", 1), ("sotto", 3)):
            p = t["M"].translation
            dz = -0.95 if t["fila"] == "sopra" else 0.35
            oggetto(stella_luccichio().mesh("stella"), T((p.x - 0.25, p.y - 0.9, p.z + dz - 0.2)) @ Sc(0.85, 0.85, 0.85))
    # la dottoressa, alta come un canino, appesa allo spazzolone che lavora sull'incisivo centrale
    k = 1.62
    punta = Vector((0.12, -3.25, ZU + HZ - 0.55))
    oggetto(dottoressa_al_lavoro("spazzolone", gradi=-24).mesh("dottoressa"), T(punta) @ Sc(k, k, k))
    for x, z, q in ((-0.35, -0.55, 0.62), (0.85, -0.25, 0.5)):
        oggetto(schiuma(6).mesh("schiuma"), T(punta + Vector((x, -0.45, z))) @ Sc(q, q, q))
    for x, z, r_ in ((-0.9, -1.5, 0.12), (-0.55, -2.0, 0.08), (1.35, -1.1, 0.1), (-1.15, -0.9, 0.07)):
        vs, fs = ico(1, r_)
        c = Costruttore()
        c.aggiungi(vs, fs, materiale("schiuma", "schiuma", rough=0.25))
        oggetto(c.mesh("bolla"), T(punta + Vector((x, -0.3, z))))
    # l'elmo incastrato di sotto a destra, al posto del canino: metà dentro la gengiva
    p = next(t["M"] for t in posti_denti(nome, esp, **cambi) if (t["fila"], t["i"]) == ("sotto", 5)).translation
    oggetto(elmo().mesh("elmo"), T(p + Vector((0.05, 0.16, 0))) @ Sc(1.35, 1.35, 1.35) @ T((0, 0, -0.06)) @ Ry(12) @ Rz(-12))
    # fumo dalle narici accese
    D = DRAGHI[nome]
    for sx, f in ((-1, 3), (1, 2)):
        p = posto_narice(D, sx).translation + Vector((0, -0.35, HZ + 0.05))
        oggetto(fumo(f).mesh("fumo"), T(p) @ Ry(-sx * 13) @ Sc(-sx * 0.95, 0.95, 0.95))
    # studio-caverna: solo negli angoli
    oggetto(cornice_roccia(4.9, 8.6).mesh("roccia"), T((0, 3.0, 8.8 - 13.0)))
    fondo = Costruttore()
    fondo.aggiungi(*scatola(40, 0.2, 50), materiale("roccia_a", "roccia", rough=0.95), M=T((0, 8, 9)))
    oggetto(fondo.mesh("fondo"))
    for x, z, g, col, sm, q in ((-4.75, 0.2, 14, "acqua", 2, 1.0), (4.8, 0.1, -16, "ametista", 5, 0.95),
                                (-4.95, 16.6, 118, "ametista", 7, 0.85), (-5.1, 2.6, 60, "ametista", 3, 0.6), (5.15, 2.4, -62, "acqua", 4, 0.6)):
        oggetto(cristalli(col, sm).mesh("cristalli"), T((x, 0.3, z)) @ Ry(g) @ Sc(q, q, q))
    oggetto(lampada().mesh("lampada"), T((6.6, 0.5, 16.1)) @ Sc(0.78, 0.78, 0.78))
    # luci: lampada calda sui denti, cristalli verdazzurri alle spalle, riempimento freddo
    luce_area("dentista", (3.6, -11, 13.5), (0, -1.5, 7.0), 1500, "#FFE2B0", 2.0)
    luce_area("riempimento", (-6, -18, 6), (0, 0, 7.5), 2100, "#CFD6FF", 6.0)
    luce("controluce", 2.6, "acqua", direzione=(0.55, -0.75, -0.35), ang=12)
    luce("controluce_b", 1.6, "#8FD8FF", direzione=(-0.8, -0.5, 0.1), ang=12)
    cam = camera(sc, (0, -46, 5.6), (0, 0, 8.72), lente=88)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):                # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def con_shape_key(nome, base, pose=None):
    """Oggetto con le pose come shape key (stessa topologia della posa di base)."""
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v), (nome, np, len(cp.v), len(base.v))
            k = ob.shape_key_add(name=np, from_mix=False)
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta(nome, parti, appoggia=True):
    """parti: {nome del nodo: (base, {posa: Costruttore})}. Un solo .glb con un nodo per parte."""
    pulisci_oggetti()
    if appoggia:                                    # origine alla base, la stessa per tutte le pose
        z = min(b.zmin() for b, _ in parti.values())
        for b, pose in parti.values():
            for c in [b] + list(pose.values()):
                c.appoggia(z)
    tri = 0
    for n, (b, pose) in parti.items():
        con_shape_key(n, b, pose)
        tri += b.triangoli()
    bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", use_selection=False,
                              export_apply=True, export_yup=True, export_animations=False,
                              export_morph=True, export_materials="EXPORT")
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def parti_drago(nome, specchio=False):
    """I pezzi del drago con le loro pose: un nodo per pezzo, shape key per i movimenti."""
    d = lambda pezzo, **e: drago(nome, specchio=specchio, **e)[pezzo]
    mand = {"socchiusa": dict(mand="socchiusa"), "chiusa": dict(mand="chiusa"),
            "sbadiglio": dict(mand="sbadiglio", arco=1.8), "sorriso": dict(mand="sorriso", arco=-1.25)}
    return {
        "cranio": (d("cranio"), {"sorriso": d("cranio", arco=-1.25), "sbadiglio": d("cranio", arco=1.8)}),
        "gola": (d("gola"), {k: d("gola", **e) for k, e in mand.items()}),
        "mandibola": (d("mandibola"), {k: d("mandibola", **e) for k, e in mand.items()}),
        "lingua": (d("lingua"), {"arricciata": d("lingua", lingua="arricciata"), "spinge": d("lingua", lingua="spinge")}),
        "occhi": (d("occhi"), {}),
        "palpebre": (d("palpebre"), {k: d("palpebre", palp=PALPEBRE[k]) for k in ("mezze", "chiuse")}),
        "sopracciglia": (d("sopracciglia"), {"aggrottate": d("sopracciglia", ciglia=20), "alzate": d("sopracciglia", ciglia=-14)}),
        "narici": (d("narici"), {}),
        "narici_accese": (d("narici", narici="accese"), {}),
    }


def esporta_tutto():
    rep = {}

    def uno(nome, base, pose=None, **k):
        rep[nome] = esporta(nome, {nome: (base, pose or {})}, **k)
    altre = {p: dottoressa(p, affumicata=False) for p in POSE_DOTTORESSA if p not in ("ferma", "affumicata")}
    uno("dottoressa", dottoressa("ferma"), altre)
    uno("dottoressa-affumicata", dottoressa("affumicata"))
    for s_ in STRUMENTI:
        uno(s_, strumento(s_), {"chiusa": strumento(s_, 0.0)} if s_ == "pinza" else None)
    uno("schiuma", schiuma())
    for nome in DRAGHI:
        rep["drago-" + nome] = esporta("drago-" + nome, parti_drago(nome), appoggia=False)
    rep["drago-violetta-seconda"] = esporta("drago-violetta-seconda", parti_drago("violetta", True), appoggia=False)
    for t in SEZIONI:
        for v in ("lucido", "tartaro", "oro"):
            uno(t + "-" + v, dente(t, v))
    uno("dente-giudizio", dente_giudizio())
    uno("dente-giudizio-tartaro", dente_giudizio("tartaro"))
    for n, f in OGGETTI.items():
        uno(n, f())
    for n, f in (("cornice-roccia", cornice_roccia), ("cristalli-acquamarina", cristalli), ("poltrona", poltrona), ("lampada", lampada),
                 ("catino", catino), ("diplomi", diplomi), ("mensola", mensola), ("scala", scala), ("panca-attesa", panca),
                 ("vapore", vapore), ("luccichio", stella_luccichio), ("lampo-sorriso", lampo_sorriso)):
        uno(n, f())
    uno("cristalli-ametista", cristalli("ametista", 5))
    uno("fumo", fumo(0), {"f%d" % i: fumo(i) for i in range(1, 6)}, appoggia=False)          # origine alla narice
    uno("fiammata", fiammata(0), {"f%d" % i: fiammata(i) for i in range(1, 8)}, appoggia=False)  # origine al centro
    for nome in DRAGHI:
        uno("drago-seduto-" + nome, drago_seduto(nome))
    return rep


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    nuova_scena()
    if not SOLO_GLB:
        render_modelli()
        render_scena()
    if not SOLO_RENDER:
        rep = esporta_tutto()
        print("MODELLI:", len(rep), "TRIANGOLI:", rep)


if __name__ == "__main__":
    main()
