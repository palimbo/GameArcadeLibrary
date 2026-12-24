"""
La Palla di Zia Berta - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena   # uno solo dei due render (implica --solo-render)

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 blocco dell'edificio. La telecamera del gioco guarda di lato, dalla parte di -Y verso +Y,
rialzata di 10°: +X è la destra dello schermo (l'edificio), +Z è l'alto, il davanti è -Y.
Berta, la signora, il nano, la statua, la cuccia e il pianoforte guardano verso -Y;
il bassotto, i piccioni e il camioncino guardano verso +X (per l'altro verso si gira o si specchia).

Stile: facce piatte, colori pieni della palette «Polvere di cantiere» e un contorno sottile fatto con
Solidify a normali invertite. Il contorno è asfalto scuro per tutto, TURCHESE solo per le cose da salvare.

Che cosa contiene ogni .glb:
  - pose con la stessa topologia (Berta, signora, piccione, bassotto, polvere, getto): shape key;
  - stati diversi (blocchi interi/crepati/spezzati, oggetti sani/schiacciati, i 6 cocci): un nodo per
    stato, affiancati lungo X, ognuno con l'origine alla propria base.

Punti di aggancio (servono anche agli sprite): GRU_CABINA, GRU_TORRE, BRACCIO_TIRO, PALLA_OCCHIELLO,
PASSO_CATENA, FINESTRA_SIGNORA, BUCO_SERBATOIO.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
PROVA = "--prova" in sys.argv
SOLO = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
SOLO_RENDER = "--solo-render" in sys.argv or SOLO is not None
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]

CAMPIONI = 16 if PROVA else 48
ELEVAZIONE = 10.0                       # gradi di rialzo della telecamera di gioco
SOLE = (-0.62, 0.62, -0.72)             # verso cui va la luce: primo pomeriggio, da destra
rad = math.radians

# Palette «Polvere di cantiere» + i colori propri dei pezzi
COL = {
    "giallo": "#F2B705", "ocra": "#D9B777", "polvere": "#E3C08B", "mattone": "#B5533C",
    "ruggine": "#C8602B", "cemento": "#A7A9A4", "acciaio": "#6B7280", "petrolio": "#2A6F77",
    "cielo": "#BFE0DC", "crema": "#F4F1DE", "vestaglia": "#E07A5F", "asfalto": "#3B4048",
    "salva": "#2EC4C6",                 # riservato alle cose da salvare
    # propri del gioco
    "fuga": "#D9A184", "vetro": "#9FD3D6", "legno": "#A9784A", "trave": "#4B5563", "rosa": "#E8A0BF",
    "riflesso": "#C4CBD4", "specchio": "#DDE6EA", "acqua": "#5FB3BF", "pelle": "#EFBE98",
    "cuccia": "#7FA650", "piano": "#5A3A2E", "cappello": "#D64545", "statua": "#D9D4C5",
    "piccione": "#8A8F98", "orizzonte": "#F6E3B4", "crepa": "#2B2A2E", "arancio": "#EE7B30",
    "bassotto": "#8A4B2A",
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


def materiale_piatto(nome, colore):
    """Colore pieno che non prende luce né ombra (cielo, sagome dei fondali, tratti dell'arco)."""
    if nome in _MAT:
        return _MAT[nome]
    m = materiale(nome, colore, rough=1.0, emis=1.0)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return m


def materiale_contorno_render(colore="crepa"):
    """Contorno per Cycles: visibile solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno_" + colore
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
    em.inputs["Color"].default_value = lineare(colore)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m

def materiale_contorno_glb(nome):
    """Contorno per i .glb: Principled a una sola faccia (doubleSided = false)."""
    m = materiale(nome + "_glb", nome.split("_", 1)[1], rough=1.0)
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
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        gira = M is not None and M.determinant() < 0     # specchiato: si rigirano le facce
        for fa in facce:
            fa = list(reversed(fa)) if gira else fa
            self.f.append([o + i for i in fa])
            self.m.append(mi)
            self.bordo.append(contorno)
        return o

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore (con i suoi materiali e i flag di contorno)."""
        o = len(self.v)
        for p in altro.v:
            self.v.append(tuple(M @ Vector(p)) if M is not None else tuple(p))
        gira = M is not None and M.determinant() < 0
        for fa, mi, b in zip(altro.f, altro.m, altro.bordo):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            fa = list(reversed(fa)) if gira else fa
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mat))
            self.bordo.append(b)

    def trasforma(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        return self

    # --- pezzi pronti: tutti prendono il materiale, la posizione e una rotazione facoltativa ---
    def box(self, mat, pos, dim, R=None, contorno=True, M=None):
        m = T(pos) @ (R or Matrix.Identity(4))
        self.aggiungi(*scatola(*dim), mat, M=(M @ m) if M else m, contorno=contorno)
        return self

    def cil(self, mat, pos, r1, h, r2=None, R=None, seg=8, contorno=True, M=None):
        m = T(pos) @ (R or Matrix.Identity(4))
        self.aggiungi(*cilindro(seg, r1, r2, h), mat, M=(M @ m) if M else m, contorno=contorno)
        return self

    def palla(self, mat, pos, r, seg=8, anelli=6, R=None, contorno=True, M=None):
        r = (r, r, r) if not hasattr(r, "__len__") else r
        m = T(pos) @ (R or Matrix.Identity(4)) @ Sc(*r)
        self.aggiungi(*sfera(seg, anelli), mat, M=(M @ m) if M else m, contorno=contorno)
        return self

    def asta(self, mat, a, b, r, lati=4, contorno=True, M=None):
        self.aggiungi(*tubo([a, b], r, lati), mat, M=M, contorno=contorno)
        return self

    def copia(self):
        c = Costruttore()
        c.unisci(self)
        return c

    def limiti(self):
        return [(min(p[i] for p in self.v), max(p[i] for p in self.v)) for i in range(3)]

    def zmin(self):
        return min(p[2] for p in self.v)

    def appoggia(self, dz=None):
        """Porta l'origine alla base: z minima = 0 (o sposta di -dz se dato)."""
        z = self.zmin() if dz is None else dz
        self.v = [(p[0], p[1], p[2] - z) for p in self.v]
        return self

    def contorna(self, spess, colore="crepa"):
        """Contorno scuro: Solidify (offset +1, normali invertite, senza bordo) applicato
        alle sole facce marcate; del risultato si tiene il guscio esterno, materiale «contorno»."""
        idx = [i for i, b in enumerate(self.bordo) if b]
        if not idx:
            return self
        uso = sorted({vi for i in idx for vi in self.f[i]})
        mappa = {vi: k for k, vi in enumerate(uso)}
        me = bpy.data.meshes.new("_tmp_contorno")
        me.from_pydata([self.v[i] for i in uso], [], [[mappa[vi] for vi in self.f[i]] for i in idx])
        for t in ("_a", "_b"):
            me.materials.append(bpy.data.materials.get(t) or bpy.data.materials.new(t))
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
        self.aggiungi(vs2, fs2, materiale_contorno_render(colore), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            if per_glb and m.name.startswith("contorno_"):
                m = materiale_contorno_glb(m.name)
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
    torsione: sfasamento (in segmenti) aggiunto a ogni anello, per i rombi dell'ananas."""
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
    piatto < 1 schiaccia la sezione (per la sciarpa)."""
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


def anello(z0, r0, z1, r1, seg=8, sopra=False, sotto=False):
    """Tronco di cono aperto (fascia), con i tappi a richiesta."""
    v = [(r0 * math.cos(2 * math.pi * (k + .5) / seg), r0 * math.sin(2 * math.pi * (k + .5) / seg), z0) for k in range(seg)]
    v += [(r1 * math.cos(2 * math.pi * (k + .5) / seg), r1 * math.sin(2 * math.pi * (k + .5) / seg), z1) for k in range(seg)]
    f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
    if sotto:
        f.append(list(reversed(range(seg))))
    if sopra:
        f.append(list(range(seg, 2 * seg)))
    return v, f


def lastra(punti, y=0.0, spess=0.1):
    """Sagoma (x, z) estrusa lungo y, centrata in y: il verso del contorno si aggiusta da solo."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(punti, punti[1:] + punti[:1]))
    v, f = prisma(punti if area > 0 else list(reversed(punti)), spess)
    return [(p[0], p[1] + y, p[2]) for p in v], f


def estrudi_z(punti, h):
    """Sagoma (x, y) in senso antiorario estrusa verso l'alto da z = 0 a z = h."""
    n = len(punti)
    v = [(x, y, 0.0) for x, y in punti] + [(x, y, h) for x, y in punti]
    f = [list(reversed(range(n))), list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return v, f


def toro(R, r, seg=10, lati=4, sx=1.0, sz=1.0):
    """Anello nel piano xz (occhielli, maglie): sx e sz lo allungano senza deformare il tondino."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        n = Vector((math.cos(a) / sx, 0, math.sin(a) / sz)).normalized()
        c = Vector((R * sx * math.cos(a), 0, R * sz * math.sin(a)))
        for k in range(lati):
            b = 2 * math.pi * (k + 0.5) / lati
            v.append(tuple(c + n * r * math.cos(b) + Vector((0, 1, 0)) * r * math.sin(b)))
    for i in range(seg):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            c, d = ((i + 1) % seg) * lati + (k + 1) % lati, ((i + 1) % seg) * lati + k
            f.append([a, d, c, b][::-1])
    return v, f


def cerchio(r, n=8, cx=0.0, cz=0.0, sfasa=0.0):
    return [(cx + r * math.cos(2 * math.pi * (i + sfasa) / n), cz + r * math.sin(2 * math.pi * (i + sfasa) / n)) for i in range(n)]


def albero(c):
    """BVH della geometria già costruita, per appoggiarci sopra crepe, pois e fiori."""
    return BVHTree.FromPolygons([Vector(p) for p in c.v], c.f)


def crepa(c, punti, larg=0.07, mat=None, bvh=None, sporge=0.012, y=None):
    """Crepa a nastro sul davanti (-Y): polilinea (x, z) larga al centro e a punta agli estremi.
    Ogni punto viene proiettato sul modello, così segue anche le superfici curve."""
    mat = mat or materiale("crepa", "crepa", rough=1.0)
    bvh = bvh or (None if y is not None else albero(c))
    fitti = []
    for (a, b) in zip(punti, punti[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.12))
        fitti += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    fitti.append(punti[-1])
    n, v = len(fitti), []
    for i, (x, z) in enumerate(fitti):
        p, q = fitti[max(i - 1, 0)], fitti[min(i + 1, n - 1)]
        dx, dz = q[0] - p[0], q[1] - p[1]
        l = math.hypot(dx, dz) or 1
        w = larg / 2 * max(0.12, math.sin(math.pi * (0.12 + 0.76 * i / max(n - 1, 1))))
        for s in (-1, 1):
            X, Z = x - s * dz / l * w, z + s * dx / l * w
            yy = y
            if yy is None:
                h = bvh.ray_cast(Vector((X, -8, Z)), Vector((0, 1, 0)))
                yy = h[0].y - sporge if h[0] is not None else (v[-1][1] if v else -0.49)
            v.append((X, yy, Z))
    f = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-1] for i in range(n - 1)]
    c.aggiungi(v, f, mat, contorno=False)
    return c


CREPE = [   # tre disegni di crepe in un quadrato 1 x 1 (x da -0.5 a 0.5, z da 0 a 1)
    [([(-0.12, 0.97), (-0.02, 0.74), (-0.16, 0.56), (0.05, 0.36), (-0.04, 0.0)], 0.085),
     ([(-0.16, 0.56), (-0.34, 0.5), (-0.47, 0.34)], 0.055), ([(0.05, 0.36), (0.24, 0.42), (0.34, 0.62), (0.47, 0.66)], 0.06)],
    [([(0.47, 0.8), (0.22, 0.66), (0.12, 0.46), (-0.14, 0.42), (-0.24, 0.2), (-0.47, 0.12)], 0.085),
     ([(0.12, 0.46), (0.2, 0.22), (0.12, 0.0)], 0.06), ([(-0.14, 0.42), (-0.2, 0.68), (-0.08, 0.95)], 0.055)],
    [([(0.16, 0.97), (0.06, 0.72), (0.2, 0.5), (0.0, 0.3), (0.1, 0.0)], 0.085),
     ([(0.06, 0.72), (-0.18, 0.66), (-0.28, 0.46), (-0.47, 0.44)], 0.06), ([(0.2, 0.5), (0.38, 0.36), (0.47, 0.18)], 0.05)],
]


def crepe(c, disegno=0, sx=1.0, sz=1.0, x0=0.0, z0=0.0, **k):
    """Applica uno dei tre disegni di crepe, scalato e spostato."""
    bvh = albero(c)
    for punti, larg in CREPE[disegno % 3]:
        crepa(c, [(x0 + x * sx, z0 + z * sz) for x, z in punti], larg * max(1.0, min(sx, sz)), bvh=bvh, **k)
    return c


def _taglia(c, co, no, mat, conta=True):
    """Taglia il modello con un piano (resta la parte dietro la normale) e chiude il taglio con mat."""
    if not c.f:
        return c
    out = Costruttore()
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in c.v]
    lb = bm.faces.layers.int.new("bordo")
    for fa, mi, b in zip(c.f, c.m, c.bordo):
        try:
            q = bm.faces.new([vs[i] for i in fa])
        except ValueError:
            continue
        q.material_index, q[lb] = mi, int(b)
    co, no = Vector(co), Vector(no).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                           clear_outer=True, dist=1e-5)
    orlo = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs((v.co - co).dot(no)) < 1e-4 for v in e.verts)]
    prima = set(bm.faces)
    if orlo:
        bmesh.ops.holes_fill(bm, edges=orlo, sides=0)
    out.mats = list(c.mats)
    if mat not in out.mats:
        out.mats.append(mat)
    for q in bm.faces:
        if q not in prima:
            q.normal_update()
            if q.normal.dot(no) < 0:
                q.normal_flip()
            q.material_index, q[lb] = out.mats.index(mat), int(conta)
    bm.verts.index_update()
    out.v = [tuple(v.co) for v in bm.verts]
    for q in bm.faces:
        out.f.append([v.index for v in q.verts])
        out.m.append(q.material_index)
        out.bordo.append(bool(q[lb]))
    bm.free()
    return out


def spacca(c, mat, fasce, x0=0.0, apre=9.0, largo=0.07, cala=0.0):
    """Spezza in due un modello con un taglio a gradini: fasce = [(z0, z1, x del taglio, pendenza)].
    Le due metà si aprono a V, ognuna appoggiata sul proprio angolo esterno."""
    (ax, bx), _, (az, bz) = c.limiti()
    sx, dx = Costruttore(), Costruttore()
    for i, (z0, z1, xc, pend) in enumerate(fasce):
        p = c
        if i > 0:
            p = _taglia(p, (0, 0, z0), (0, 0, -1), mat, conta=False)
        if i < len(fasce) - 1:
            p = _taglia(p, (0, 0, z1), (0, 0, 1), mat, conta=False)
        zm = (z0 + z1) / 2
        n = Vector((1, 0.25 * (-1) ** i, pend))
        sx.unisci(_taglia(p, (x0 + xc, 0, zm), n, mat))
        dx.unisci(_taglia(p, (x0 + xc, 0, zm), -n, mat))
    out = Costruttore()
    out.unisci(sx, T((-largo, 0, 0)) @ attorno((ax + (x0 - ax) * 0.35, 0, 0), Ry(-apre)))
    out.unisci(dx, T((largo, 0, -cala)) @ attorno((bx - (bx - x0) * 0.35, 0, 0), Ry(apre * 1.15)))
    z = out.zmin()
    if z < 0:
        out.trasforma(T((0, 0, -z)))
    return out


def fasce_a_caso(seme, h, n=4, ampio=0.13):
    r = random.Random(seme)
    out, s = [], r.choice((-1, 1))
    for i in range(n):
        out.append((h * i / n, h * (i + 1) / n, s * ampio * r.uniform(0.4, 1.0), r.uniform(-0.5, 0.5)))
        s = -s
    return out


# ---------------------------------------------------------------------------
# ZIA BERTA (guarda verso -Y, piedi a z = 0, alta 1,5 col casco)
# ---------------------------------------------------------------------------
# posa: bacino (inclinazione avanti, di lato, giro), testa (avanti, di lato, giro), mani sx/dx,
#       bocca (larghezza, altezza), pupille (x, z)
BERTA = {
    "guida": dict(corpo=(4, 0, 0), testa=(0, 0, 8), mani=((-0.3, -0.42, 0.78), (0.26, -0.46, 0.82)),
                  bocca=(0.075, 0.026), pupille=(0.02, 0.0)),
    "attesa": dict(corpo=(14, 0, 14), testa=(-10, -6, 6), mani=((-0.3, -0.5, 0.72), (0.2, -0.36, 1.25)),
                   bocca=(0.032, 0.03), pupille=(0.03, -0.01)),
    "esulta": dict(corpo=(-6, 0, 0), testa=(-10, 5, 0), mani=((-0.43, -0.12, 1.42), (0.43, -0.12, 1.42)),
                   bocca=(0.085, 0.07), pupille=(0.0, 0.025)),
    "si_aggrappa": dict(corpo=(4, 16, -10), testa=(4, 12, -8), mani=((-0.26, -0.1, 1.36), (0.26, -0.1, 1.34)),
                        bocca=(0.09, 0.045), pupille=(-0.03, 0.03)),
    "mani_in_faccia": dict(corpo=(6, 0, 0), testa=(6, 0, 0), mani=((-0.17, -0.27, 0.98), (0.17, -0.27, 0.98)),
                           bocca=(0.045, 0.075), pupille=(0.0, -0.015)),
}
POSE_BERTA = list(BERTA)
VESTAGLIE = {"corallo": ("vestaglia", "crema"), "petrolio": ("petrolio", "crema"),
             "crema": ("crema", "vestaglia"), "ocra": ("giallo", "mattone")}


def fiore(r=0.06, petali=5):
    """Fiore piatto visto da davanti: contorno a lobi (petali tondi) e bottone centrale."""
    punti = []
    for i in range(petali):
        for da, k in ((-0.24, 1.0), (0.24, 1.0), (0.5, 0.45)):
            a = 2 * math.pi * (i + da) / petali + 0.3
            punti.append((r * k * math.cos(a), r * k * math.sin(a)))
    return punti


def berta(posa="guida", vestaglia="corallo"):
    p = BERTA[posa]
    tela, fiori = VESTAGLIE[vestaglia]
    c = Costruttore()
    m_vest = materiale("vestaglia_" + vestaglia, tela, rough=0.85)
    m_fiore = materiale("fiori_" + vestaglia, fiori, rough=0.85)
    m_giallo = materiale("casco", "giallo", rough=0.4)
    m_rosa = materiale("bigodini", "rosa", rough=0.6)
    m_pelle = materiale("pelle", "pelle", rough=0.75)
    m_guance = materiale("guance", "#E58E78", rough=0.8)
    m_stiv = materiale("stivali", "petrolio", rough=0.4)
    m_scuro = materiale("asfalto", "asfalto", rough=0.7)
    m_lente = materiale("lenti", "crema", rough=0.25)
    m_nero = materiale("crepa", "crepa", rough=1.0)
    m_bocca = materiale("bocca", "#7A2E2A", rough=0.8)
    m_cap = materiale("capelli", "riflesso", rough=0.85)
    av, lat, giro = p["corpo"]
    Mb = Rz(giro) @ attorno((0, 0, 0.3), Ry(lat) @ Rx(av))
    # stivali di gomma: gambale largo, bordo e punta tonda (restano a terra)
    for s in (-1, 1):
        c.cil(m_stiv, (s * 0.16, 0, 0.17), 0.11, 0.3, r2=0.125, seg=8)
        c.palla(m_stiv, (s * 0.17, -0.09, 0.065), (0.105, 0.16, 0.08), 8, 4)
    # vestaglia a campana con la pancia
    prof = [(0.22, 0.38), (0.36, 0.40), (0.52, 0.415), (0.66, 0.40), (0.82, 0.335), (0.93, 0.26), (0.99, 0.12)]
    veste = Costruttore()
    veste.aggiungi(*tornio(prof, 12), m_vest, M=Sc(1, 0.88, 1))
    bvh = albero(veste)
    c.unisci(veste, Mb)
    # fiori appoggiati alla stoffa
    r = random.Random(4)
    for i in range(28):
        a = 2 * math.pi * (i // 4 + (0.0, 0.5, 0.25, 0.7)[i % 4]) / 7 + 0.15
        z = (0.30, 0.445, 0.69, 0.84)[i % 4] + r.uniform(-0.015, 0.015)
        d = Vector((math.cos(a), math.sin(a), 0))
        h, n, _, _ = bvh.ray_cast(d * 3 + Vector((0, 0, z)), -d)
        if h is None or (abs(h.x) < 0.07 and h.y < 0):
            continue
        q = (-n).to_track_quat("Y", "Z").to_matrix().to_4x4()
        rr = r.uniform(0.062, 0.08)
        c.aggiungi(*lastra(fiore(rr), 0.0, 0.012), m_fiore, M=Mb @ T(h) @ q, contorno=False)
        c.aggiungi(*lastra(cerchio(rr * 0.36, 6), -0.008, 0.01), m_giallo, M=Mb @ T(h) @ q, contorno=False)
    # abbottonatura e cintura annodata
    for z0, z1 in ((0.235, 0.36), (0.36, 0.52), (0.6, 0.66), (0.66, 0.82), (0.82, 0.92)):
        h0 = bvh.ray_cast(Vector((0, -3, z0)), Vector((0, 1, 0)))[0]
        h1 = bvh.ray_cast(Vector((0, -3, z1)), Vector((0, 1, 0)))[0]
        c.asta(m_fiore, h0, h1, 0.018, 4, contorno=False, M=Mb)
    c.aggiungi(*anello(0.53, 0.425, 0.60, 0.42, 12, True, True), m_fiore, M=Mb @ Sc(1, 0.88, 1))
    for s in (-1, 1):
        c.palla(m_fiore, (s * 0.06, -0.4, 0.565), (0.06, 0.03, 0.04), 6, 4, M=Mb)
    # testa: capelli, faccia, guance, naso, bocca, occhialoni
    ta, tl, tg = p["testa"]
    Mt = Mb @ T((0, -0.02, 1.115)) @ Rz(tg) @ Ry(tl) @ Rx(ta)
    c.palla(m_cap, (0, 0.04, 0.02), (0.225, 0.2, 0.2), 10, 6, M=Mt)
    c.palla(m_pelle, (0, -0.02, -0.01), (0.2, 0.185, 0.195), 10, 7, M=Mt)
    for s in (-1, 1):
        c.palla(m_guance, (s * 0.12, -0.155, -0.085), (0.05, 0.03, 0.04), 6, 4, M=Mt, contorno=False)
    c.palla(m_guance, (0, -0.215, -0.045), 0.04, 6, 4, M=Mt)
    bx, bz = p["bocca"]
    c.palla(m_bocca, (0, -0.185, -0.118), (bx, 0.03, bz), 8, 5, M=Mt, contorno=False)
    px, pz = p["pupille"]
    for s in (-1, 1):
        c.cil(m_stiv, (s * 0.09, -0.185, 0.03), 0.086, 0.07, R=Rx(90), seg=10, M=Mt)
        c.cil(m_lente, (s * 0.092, -0.192, 0.03), 0.07, 0.075, R=Rx(90), seg=10, M=Mt, contorno=False)
        c.cil(m_nero, (s * 0.092 + px, -0.2, 0.03 + pz), 0.032, 0.07, R=Rx(90), seg=8, M=Mt, contorno=False)
    # tre bigodini sulla fronte e il casco calzato sopra
    for x in (-0.135, 0.0, 0.135):
        c.cil(m_rosa, (x, -0.185 + abs(x) * 0.4, 0.158), 0.062, 0.125, R=Rz(x * 200) @ Ry(90), seg=8, M=Mt)
    Mc = Mt @ T((0, 0.045, 0.2)) @ Rx(-9)
    c.aggiungi(*tornio([(0.0, 0.245), (0.09, 0.235), (0.16, 0.17), (0.2, 0.07), (0.205, 0.0)], 12), m_giallo, M=Mc)
    c.cil(m_giallo, (0, -0.01, 0.005), 0.275, 0.03, r2=0.27, seg=12, M=Mc)
    c.box(m_giallo, (0, 0, 0.165), (0.06, 0.3, 0.07), M=Mc, contorno=False)
    # braccia: maniche larghe, polsino a fiori, mani
    for i, s in enumerate((-1, 1)):
        spalla = Mb @ Vector((s * 0.25, 0, 0.87))
        polo = Vector((s, 0.2, -0.7)) if posa != "esulta" else Vector((s, 0, -0.2))
        g, m = ik(spalla, Vector(p["mani"][i]), 0.27, 0.27, polo)
        c.palla(m_vest, spalla, 0.115, 6, 4)
        c.aggiungi(*tubo([spalla, g, g + (m - g) * 0.72], [0.11, 0.105, 0.115], 7), m_vest)
        c.aggiungi(*tubo([g + (m - g) * 0.62, g + (m - g) * 0.78], [0.122, 0.124], 7), m_fiore)
        c.aggiungi(*tubo([g + (m - g) * 0.7, m], [0.06, 0.06], 6), m_pelle, contorno=False)
        c.palla(m_pelle, m, 0.082, 7, 5)
    return c.contorna(0.02)


# ---------------------------------------------------------------------------
# LA GRU: base cingolata, cabina girevole, torre a sezioni, braccio, carrello, catena
# ---------------------------------------------------------------------------
GRU_CABINA = Vector((0, 0, 1.12))       # dove si appoggia la cabina sulla base (ci gira sopra)
GRU_TORRE = Vector((0, 1.55, 0.95))     # dove parte la torre, dietro la cabina: la giravolta non la tocca
BERTA_IN_CABINA = Vector((0.12, -0.40, 0.12))
CARRELLO_ALTO = 0.55                    # dal gancio del carrello alla rotaia del braccio
PASSO_CATENA = 0.30


def _mat_gru():
    return (materiale("giallo_cantiere", "giallo", rough=0.5), materiale("asfalto", "asfalto", rough=0.7),
            materiale("acciaio", "acciaio", rough=0.4, metal=0.35), materiale("crema", "crema", rough=0.8))


def gru_base():
    c = Costruttore()
    gi, asf, acc, _ = _mat_gru()
    chiaro = materiale("mozzi", "riflesso", rough=0.5)
    for s in (-1, 1):
        y = s * 0.85
        # cingolo: sagoma a stadio larga 3 e pattini in rilievo
        r, L = 0.39, 1.5
        sag = [(L - r + r * math.cos(rad(a)), r + r * math.sin(rad(a))) for a in range(-90, 91, 30)]
        sag += [(-L + r - r * math.cos(rad(a)), r + r * math.sin(rad(a))) for a in range(90, -91, -30)]
        c.aggiungi(*lastra(sag, y, 0.5), asf)
        for i in range(12):
            x = -1.05 + 2.1 * i / 11
            for z in (0.0, 2 * r):
                c.box(asf, (x, y, z), (0.11, 0.54, 0.05), contorno=False)
        # incavo chiaro e cinque ruote per lato
        interno = [(x * 0.88, 0.39 + (z - 0.39) * 0.68) for x, z in sag]
        c.aggiungi(*lastra(interno, y + s * 0.255, 0.02), acc, contorno=False)
        for i in range(5):
            x = -1.04 + 0.52 * i
            c.cil(asf, (x, y + s * 0.3, 0.37), 0.23, 0.1, R=Rx(90), seg=10)
            c.cil(chiaro, (x, y + s * 0.33, 0.37), 0.1, 0.1, R=Rx(90), seg=8, contorno=False)
    c.box(gi, (0, 0, 0.78), (2.3, 1.5, 0.26))
    c.box(gi, (0, 1.2, 0.8), (1.1, 1.5, 0.26))                       # mensola dietro che regge la torre
    c.cil(asf, (0, 0, 1.0), 0.72, 0.22, seg=12)                      # ralla
    c.box(asf, (0, 1.55, 0.9), (0.9, 0.9, 0.1))
    return c.contorna(0.025)


def gru_cabina():
    """Cabina cubica di 2 unità, aperta davanti (-Y) e verso l'edificio (+X): dentro si vede Berta."""
    c = Costruttore()
    gi, asf, acc, crema = _mat_gru()
    rosso = materiale("mattone", "mattone", rough=0.8)
    c.box(asf, (0, 0, 0.05), (1.9, 1.9, 0.1))
    # pareti piene dietro e a sinistra (fuori gialle, dentro crema)
    c.box(gi, (0, 0.94, 0.98), (1.9, 0.1, 1.8))
    c.box(crema, (0, 0.87, 0.98), (1.8, 0.06, 1.7), contorno=False)
    c.box(gi, (-0.94, 0, 0.98), (0.1, 1.86, 1.8))
    c.box(crema, (-0.87, 0, 0.98), (0.06, 1.8, 1.7), contorno=False)
    # pannelli bassi davanti e a destra, con le strisce da cantiere
    c.box(gi, (0, -0.93, 0.38), (1.86, 0.1, 0.62))
    c.box(gi, (0.93, 0, 0.38), (0.1, 1.86, 0.62))
    for i in range(6):
        x = -0.84 + 0.29 * i
        c.aggiungi(*lastra([(x, 0.1), (x + 0.15, 0.1), (x + 0.27, 0.28), (x + 0.12, 0.28)], -0.985, 0.012), asf, contorno=False)
        c.aggiungi(*lastra([(x, 0.1), (x + 0.15, 0.1), (x + 0.27, 0.28), (x + 0.12, 0.28)], -0.985, 0.012), asf, M=Rz(90), contorno=False)
    # davanzale, montanti agli angoli, tetto con visiera e lampeggiante
    c.box(asf, (0.0, -0.95, 0.71), (2.06, 0.17, 0.07))
    c.box(asf, (0.95, 0.0, 0.708), (0.17, 1.7, 0.065))
    for x, y in ((-0.925, -0.925), (0.925, -0.925), (0.925, 0.925), (-0.925, 0.925)):
        c.box(gi, (x, y, 0.97), (0.15, 0.15, 1.78))
    c.box(gi, (0.0, 0.0, 1.92), (2.06, 2.06, 0.14))
    c.box(asf, (0.0, 0.0, 2.02), (1.5, 1.5, 0.06))
    c.cil(asf, (0.55, -0.45, 2.08), 0.16, 0.08, seg=8)
    c.cil(materiale("lampeggiante", "arancio", rough=0.3, emis=0.5), (0.55, -0.45, 2.2), 0.13, 0.2, r2=0.09, seg=8)
    # tendina a smerlo sopra il finestrone: è pur sempre la cabina di zia Berta
    m_t = [materiale("tenda_a", "vestaglia", rough=0.9), crema]
    for i in range(7):
        x0 = -0.84 + i * 0.24
        pts = [(x0, 1.86), (x0 + 0.24, 1.86), (x0 + 0.24, 1.8), (x0 + 0.19, 1.75), (x0 + 0.12, 1.73), (x0 + 0.05, 1.75), (x0, 1.8)]
        c.aggiungi(*lastra(pts, -0.9, 0.03), m_t[i % 2], contorno=False)
    # due leve col pomello rosso
    for x in (-0.2, 0.42):
        c.asta(acc, (x, -0.72, 0.3), (x, -0.86, 0.86), 0.025, 5)
        c.palla(rosso, (x, -0.87, 0.9), 0.06, 6, 4)
    # vano motore dietro (verso -X) con le feritoie e la marmitta
    c.box(asf, (-1.12, 0.1, 0.5), (0.3, 1.4, 0.8))
    for i in range(4):
        c.box(acc, (-1.12, -0.615, 0.24 + 0.17 * i), (0.22, 0.02, 0.07), contorno=False)
    c.cil(acc, (-1.12, 0.45, 1.1), 0.07, 0.6, seg=6)
    return c.contorna(0.025)


def gru_torre():
    """Una sezione di traliccio 0,7 x 0,7 alta 1, da impilare fino al braccio."""
    c = Costruttore()
    gi, asf, _, _ = _mat_gru()
    a = 0.32
    ang = [(-a, -a), (a, -a), (a, a), (-a, a)]
    for x, y in ang:
        c.box(gi, (x, y, 0.5), (0.1, 0.1, 1.0))
    for i in range(4):
        p, q = ang[i], ang[(i + 1) % 4]
        for z in (0.04, 0.96):
            c.asta(gi, (p[0], p[1], z), (q[0], q[1], z), 0.035, 4)
        c.asta(gi, (p[0], p[1], 0.04), (q[0], q[1], 0.96), 0.032, 4)
    return c.contorna(0.02)


def gru_braccio():
    """Braccio a traliccio lungo 8 verso +X; l'origine è sull'asse della torre, alla quota della rotaia."""
    c = Costruttore()
    gi, asf, acc, _ = _mat_gru()
    cem = materiale("cemento", "cemento", rough=0.9)
    d, h, x0, x1 = 0.24, 0.55, -1.0, 8.0
    for y in (-d, d):
        c.box(gi, ((x0 + x1) / 2, y, 0.05), (x1 - x0, 0.09, 0.1))
    c.box(gi, ((x0 + x1 - 0.5) / 2, 0, h), (x1 - x0 - 0.5, 0.1, 0.09))
    n = 9
    for i in range(n):
        xa, xb = x0 + i * 1.0, x0 + (i + 1) * 1.0
        xm = (xa + xb) / 2 if i < n - 1 else xb - 0.5
        for y in (-d, d):
            c.asta(gi, (xa, y, 0.07), (xm, 0, h), 0.034, 4)
            c.asta(gi, (xm, 0, h), (xb, y, 0.07), 0.034, 4)
        c.box(gi, (xb, 0, 0.05), (0.06, 2 * d, 0.06), contorno=False)
    # testa della torre, cuspide e tiranti
    c.box(gi, (0, 0, 0.0), (0.8, 0.8, 0.12))
    for y in (-0.2, 0.2):
        c.asta(gi, (-0.25, y, 0.1), (0, 0, 1.6), 0.05, 4)
        c.asta(gi, (0.25, y, 0.1), (0, 0, 1.6), 0.05, 4)
    for x in (-0.9, 3.0, 6.0):
        c.asta(asf, (0, 0, 1.55), (x, 0, h), 0.025, 4, contorno=False)
    c.palla(materiale("lampeggiante", "arancio", rough=0.3, emis=0.5), (0, 0, 1.66), 0.1, 6, 4)
    # contrappeso di cemento e respingente in punta
    c.box(cem, (-0.8, 0, -0.18), (0.55, 0.62, 0.62))
    c.box(asf, (8.0, 0, 0.1), (0.1, 0.62, 0.3))
    return c.contorna(0.02)


def gru_carrello():
    """Carrello che scorre sotto il braccio: origine nel punto in cui si aggancia la catena."""
    c = Costruttore()
    gi, asf, acc, _ = _mat_gru()
    rosso = materiale("mattone", "mattone", rough=0.8)
    c.box(rosso, (0, 0, 0.37), (0.86, 0.6, 0.16))
    for x in (-0.28, 0.28):
        for y in (-0.33, 0.33):
            c.cil(asf, (x, y, 0.5), 0.12, 0.08, R=Rx(90), seg=8)
    for y in (-0.11, 0.11):
        c.aggiungi(*lastra([(-0.2, 0.32), (0.2, 0.32), (0.08, 0.02), (-0.08, 0.02)], y, 0.05), rosso)
    c.cil(acc, (0, 0, 0.17), 0.15, 0.14, R=Rx(90), seg=10)
    c.cil(asf, (0, 0, 0.05), 0.035, 0.34, R=Rx(90), seg=6)
    return c.contorna(0.02)


def catena_maglia():
    """Una maglia ovale centrata nell'origine; le maglie si ripetono ogni PASSO_CATENA, girate di 90°."""
    c = Costruttore()
    c.aggiungi(*toro(0.105, 0.036, 10, 5, sx=1.0, sz=1.85), materiale("catena", "asfalto", rough=0.45, metal=0.3))
    return c.contorna(0.014)


def catena(lungh):
    """Catena lunga lungh che scende da (0,0,0) verso -Z: solo per scena e vetrina."""
    m, c = catena_maglia(), Costruttore()
    n = max(1, round(lungh / PASSO_CATENA))
    for i in range(n):
        c.unisci(m, T((0, 0, -lungh * (i + 0.5) / n)) @ Rz(35 + 90 * (i % 2)))
    return c


# ---------------------------------------------------------------------------
# LE PALLE (centro nell'origine, diametro 1,2, occhiello in cima)
# ---------------------------------------------------------------------------
PALLE = ["acciaio", "pois", "gomitolo", "zucca", "specchi", "riserva"]
R_PALLA = 0.6
PALLA_OCCHIELLO = 0.72


def palla(tipo="acciaio"):
    c = Costruttore()
    asf = materiale("catena", "asfalto", rough=0.45, metal=0.3)
    R = R_PALLA
    if tipo in ("acciaio", "riserva"):
        acc = materiale("palla_acciaio", "acciaio", rough=0.32, metal=0.35)
        rif = materiale("palla_riflesso", "riflesso", rough=0.3, metal=0.2)
        scu = materiale("palla_ammaccata", "#525965", rough=0.5, metal=0.3)
        v, f = ico(2, R)
        r = random.Random(3)
        amm = r.sample([i for i, p in enumerate(v) if p[2] < 0.5], 5)       # ammaccature: vertici rientrati
        v = [tuple(Vector(p) * (0.9 if i in amm else 1.0)) for i, p in enumerate(v)]
        for fa in f:
            q = sum((Vector(v[i]) for i in fa), Vector()) / 3
            s = q.normalized().dot(Vector((0.45, -0.55, 0.7)).normalized())
            m = scu if any(i in amm for i in fa) else (rif if s > 0.93 else acc)
            c.aggiungi([v[i] for i in fa], [[0, 1, 2]], m)
        c = _salda(c)
    elif tipo == "pois":
        c.aggiungi(*ico(2, R), materiale("palla_rossa", "cappello", rough=0.4))
        bvh, crema = albero(c), materiale("crema", "crema", rough=0.8)
        for v in ico(1, 1.0)[0]:
            d = Vector(v)
            if d.z > 0.95:
                continue
            q = (-d).to_track_quat("Y", "Z").to_matrix().to_4x4()
            pts = []
            for x, z in cerchio(0.13, 9):
                o = q @ Vector((x, 0, z))
                h = bvh.ray_cast(o + d * 2, -d)[0]
                pts.append(tuple(h + d * 0.012))
            cen = tuple(bvh.ray_cast(d * 2, -d)[0] + d * 0.02)
            c.aggiungi(pts + [cen], [[(i + 1) % 9, i, 9][::-1] for i in range(9)], crema, contorno=False)
    elif tipo == "gomitolo":
        c.aggiungi(*ico(2, R * 0.95), materiale("lana", "rosa", rough=0.95))
        chiara, scura = materiale("lana_chiara", "#F2BDD3", rough=0.95), materiale("lana_scura", "#C9749A", rough=0.95)
        r = random.Random(8)
        for g, (rx, rz) in enumerate(((20, 0), (75, 40), (70, 160))):       # tre matasse di fili paralleli
            for k in range(-2, 3):
                h = k * 0.1
                rr = math.sqrt((R * 0.985) ** 2 - h * h)
                v, f = toro(rr, 0.034, 18, 4)
                c.aggiungi(v, f, scura if (k + g) % 3 == 0 else chiara, M=Rz(rz) @ Rx(rx) @ T((0, h, 0)), contorno=False)
        # il filo che scappa
        c.aggiungi(*tubo([(0.3, -0.42, -0.25), (0.46, -0.46, -0.42), (0.62, -0.4, -0.48), (0.74, -0.36, -0.4), (0.86, -0.34, -0.5)],
                         [0.035, 0.035, 0.035, 0.035, 0.03], 5), chiara)
    elif tipo == "zucca":
        due = (materiale("zucca", "ruggine", rough=0.5, metal=0.15), materiale("zucca_scura", "#A44C20", rough=0.5, metal=0.15))
        n = 8
        v = [(0, 0, 0.47), (0, 0, -0.5)]
        for j in range(1, 6):
            t = math.pi * j / 6
            for k in range(n * 2):
                a = 2 * math.pi * k / (n * 2)
                rr = R * math.sin(t) ** 0.75 * (1.0 if k % 2 else 0.84)
                v.append((rr * math.cos(a), rr * math.sin(a), R * 0.92 * math.cos(t)))
        N = n * 2
        for k in range(N):
            k2 = (k + 1) % N
            f = [[0, 2 + k, 2 + k2], [1, 2 + 4 * N + k2, 2 + 4 * N + k]]
            f += [[2 + j * N + k, 2 + (j + 1) * N + k, 2 + (j + 1) * N + k2, 2 + j * N + k2] for j in range(4)]
            c.aggiungi(v, f, due[k % 2])
        c = _salda(c)
        c.cil(materiale("cuccia", "cuccia", rough=0.8), (0, 0, 0.53), 0.12, 0.12, r2=0.08, seg=6)
        c.aggiungi(*lastra([(0, 0), (0.12, 0.08), (0.3, 0.05), (0.34, -0.05), (0.2, -0.1), (0.08, -0.06)], -0.05, 0.03),
                   materiale("cuccia", "cuccia", rough=0.8), M=T((0.08, 0, 0.56)))
    elif tipo == "specchi":
        tre = [materiale("specchio_a", "specchio", rough=0.12, metal=0.45), materiale("specchio_b", "#A9C3CE", rough=0.12, metal=0.5),
               materiale("specchio_c", "#FFFFFF", rough=0.1, metal=0.2, emis=0.15)]
        r = random.Random(12)
        c.aggiungi(*sfera(12, 8, R * 0.97), materiale("specchio_fughe", "acciaio", rough=0.6))
        na = 9
        for j in range(na):
            t0, t1 = math.pi * (j + 0.07) / na, math.pi * (j + 0.93) / na
            m = max(5, round(18 * math.sin((t0 + t1) / 2)))
            for k in range(m):
                a0, a1 = 2 * math.pi * (k + 0.06) / m, 2 * math.pi * (k + 0.94) / m
                q = [Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))) * R * 1.005
                     for t, a in ((t0, a0), (t1, a0), (t1, a1), (t0, a1))]
                c.aggiungi([tuple(p) for p in q], [[0, 1, 2, 3]], r.choice((tre[0], tre[0], tre[1], tre[2])), contorno=False)
    # ghiera e occhiello
    c.cil(asf, (0, 0, R - 0.02), 0.15, 0.1, r2=0.12, seg=8)
    c.aggiungi(*toro(0.095, 0.034, 10, 5), asf, M=T((0, 0, PALLA_OCCHIELLO)))
    if tipo == "riserva":
        c.trasforma(Sc(0.8 / 1.2, 0.8 / 1.2, 0.8 / 1.2))
    return c.contorna(0.022)


def _salda(c, dist=1e-4):
    """Unisce i vertici doppi (mesh costruita faccia per faccia) tenendo i materiali."""
    out, mappa = Costruttore(), {}
    out.mats, out.m, out.bordo = list(c.mats), list(c.m), list(c.bordo)
    for fa in c.f:
        nf = []
        for i in fa:
            k = tuple(round(x / dist) for x in c.v[i])
            if k not in mappa:
                mappa[k] = len(out.v)
                out.v.append(c.v[i])
            nf.append(mappa[k])
        out.f.append(nf)
    return out


# ---------------------------------------------------------------------------
# DETRITI, POLVERE, ACQUA, SCINTILLE
# ---------------------------------------------------------------------------
MATERIALI = ["mattone", "cemento", "vetro", "legno", "lamiera", "trave"]


def coccio(mat, i):
    """Uno dei 6 cocci (0-5) di un materiale: circa 0,3 di lato, centrato nell'origine."""
    r = random.Random("%s-%d" % (mat, i))
    c = Costruttore()
    k = (1.25, 1.0, 0.85, 0.7, 0.6, 1.1)[i]
    Rr = Rz(r.uniform(-40, 40)) @ Ry(r.uniform(0, 360)) @ Rx(r.uniform(-30, 30))
    if mat == "mattone":
        m = materiale("mattone" if i % 3 else "mattone_chiaro", "mattone" if i % 3 else "#C66A50", rough=0.85)
        c.box(m, (0, 0, 0), (0.3 * k, 0.2 * k, 0.18 * k))
        c = _taglia(c, (0.09 * k, 0, 0), (1, 0.3, r.uniform(-0.7, 0.7)), materiale("mattone_dentro", "#D9785C", rough=0.9))
        if i % 2 == 0:
            c.box(materiale("fuga", "fuga", rough=0.9), (-0.03, 0, 0.11 * k), (0.2 * k, 0.17 * k, 0.05))
    elif mat == "cemento":
        v, f = ico(1, 0.17 * k)
        v = [tuple(Vector(p) * r.uniform(0.72, 1.2)) for p in v]
        c.aggiungi(v, f, materiale("cemento", "cemento", rough=0.9))
        if i % 2 == 0:
            c.asta(materiale("ferro", "ruggine", rough=0.7), (0, 0, 0), (0.27 * k, 0.03, 0.12 * k), 0.018, 4)
    elif mat == "vetro":
        n = r.choice((3, 4))
        pts = [(0.2 * k * r.uniform(0.6, 1.1) * math.cos(2 * math.pi * (j + r.uniform(-.2, .2)) / n),
                0.2 * k * r.uniform(0.6, 1.1) * math.sin(2 * math.pi * (j + r.uniform(-.2, .2)) / n)) for j in range(n)]
        c.aggiungi(*lastra(pts, 0, 0.03), materiale("vetro", "vetro", rough=0.12))
        Rr = Ry(r.uniform(0, 360)) @ Rx(r.uniform(-20, 20))
    elif mat == "legno":
        L = 0.45 * k
        pts = [(-L / 2, -0.05), (L * 0.35, -0.05), (L / 2, -0.01), (L * 0.38, 0.02), (L * 0.46, 0.06), (-L * 0.4, 0.06), (-L * 0.5, 0.02), (-L * 0.42, 0.0)]
        c.aggiungi(*lastra(pts, 0, 0.1), materiale("legno" if i % 2 else "legno_chiaro", "legno" if i % 2 else "#C09465", rough=0.85))
    elif mat == "lamiera":
        w, pts = 0.34 * k, []
        for j in range(7):
            pts.append((-w / 2 + w * j / 6, 0.04 * (-1) ** j + 0.09 * math.sin(j * 0.8)))
        pts += [(x, z + 0.03) for x, z in reversed(pts)]
        c.aggiungi(*lastra(pts, 0, 0.26 * k), materiale("lamiera", "ruggine", rough=0.6, metal=0.15))
        Rr = Rz(r.uniform(-40, 40)) @ Ry(r.uniform(-40, 40)) @ Rx(r.uniform(20, 60))
    else:
        m = materiale("trave", "trave", rough=0.5, metal=0.3)
        L = 0.34 * k
        c.box(m, (0, 0, 0.09), (L, 0.18, 0.045))
        c.box(m, (0.02, 0, 0), (L * 0.85, 0.05, 0.16))
        if i % 2 == 0:
            c.box(m, (0.03, 0, -0.09), (L * 0.7, 0.18, 0.045))
        Rr = Rz(r.uniform(-30, 30)) @ Ry(r.uniform(0, 360)) @ Rx(12)
    c.trasforma(Rr)
    return c.contorna(0.014)


POLVERE_FOTOGRAMMI = 6


def polvere(forma=0, t=1):
    """Nuvola di polvere (tre forme) al fotogramma t = 1..6: scoppia, si gonfia, si sfilaccia."""
    r = random.Random(20 + forma)
    c = Costruttore()
    due = (materiale("polvere", "polvere", rough=1.0, emis=0.18), materiale("polvere_scura", "ocra", rough=1.0, emis=0.18),
           materiale("polvere_chiara", "#F0D9AE", rough=1.0, emis=0.18))
    s = (t - 1) / (POLVERE_FOTOGRAMMI - 1)
    apri = 0.35 + 0.95 * (1 - (1 - s) ** 2)
    for i in range(11):
        a = 2 * math.pi * i * 0.381966
        d = 0.75 * math.sqrt(i / 11)
        sx, sz = ((1.0, 0.75), (1.45, 0.45), (0.65, 1.15))[forma]
        x = d * math.cos(a) * sx * apri
        z = (0.55 * sz + d * math.sin(a) * sz * 0.8) * apri + 0.25 * s
        g = r.uniform(0.28, 0.42) * (0.55 + 0.75 * min(1, s * 2.2))
        fine = max(0.0, (s - 0.45) / 0.55)                                 # i fiocchi si consumano
        g *= max(0.12, 1 - fine * r.uniform(0.5, 1.05))
        v, f = ico(1, 1.0)
        c.aggiungi(v, f, due[i % 3], M=T((x, r.uniform(-0.25, 0.25), max(z, g * 0.7))) @ Rz(i * 50) @ Sc(g, g, g * 0.92), contorno=False)
    return c


def getto(t=1):
    """Getto d'acqua del serbatoio bucato, verso +X, in tre fotogrammi (origine nel buco)."""
    c = Costruttore()
    acq, chi = materiale("acqua", "acqua", rough=0.15), materiale("acqua_chiara", "#BFE6EA", rough=0.2)
    fase = 2 * math.pi * t / 3
    pts, rg = [], []
    for i in range(9):
        u = i / 8
        pts.append((1.7 * u, 0, 0.12 * math.sin(u * 3) - 0.95 * u * u))
        rg.append(0.1 + 0.1 * u + 0.025 * math.sin(fase + i * 2.1))
    c.aggiungi(*tubo(pts, rg, 6), acq)
    c.aggiungi(*tubo([(p[0], -0.1 - 0.06 * i / 8, p[2] + 0.05) for i, p in enumerate(pts)][:8], [q * 0.35 for q in rg][:8], 4), chi, contorno=False)
    for i in range(7):
        a = i * 2.4 + fase
        c.palla(acq if i % 2 else chi, (1.6 + 0.3 * math.cos(a), 0.1 * math.sin(i), -0.85 + 0.28 * math.sin(a)), 0.05 + 0.02 * (i % 3), 6, 4)
    return c.contorna(0.014, "petrolio")


def scintilla(t=0):
    """Scintille dell'urto: stella a punte irregolari in tre grandezze."""
    r = random.Random(60 + t)
    c = Costruttore()
    R, n = (0.35, 0.55, 0.7)[t], (6, 8, 9)[t]
    for k, m in ((1.0, materiale("scintilla", "arancio", emis=0.6)), (0.62, materiale("scintilla_gialla", "giallo", emis=0.7)),
                 (0.3, materiale("scintilla_bianca", "crema", emis=0.8))):
        pts = []
        for i in range(2 * n):
            rr = R * k * (r.uniform(0.75, 1.1) if i % 2 == 0 else 0.42)
            a = math.pi * i / n
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        c.aggiungi(*lastra(pts, -0.03 * (1.1 - k) * 3, 0.03), m, contorno=False)
    return c


# ---------------------------------------------------------------------------
# BLOCCHI 1 x 1 x 1 IN TRE STATI (centro in x e y, base a z = 0)
# ---------------------------------------------------------------------------
STATI = ["intero", "crepato", "spezzato"]
L_ = 0.97                               # lato vero: lascia un filo scuro fra un blocco e l'altro


def _mattone():
    c = Costruttore()
    c.box(materiale("fuga", "fuga", rough=0.9), (0, 0, L_ / 2), (L_ - 0.03, L_ - 0.03, L_))
    tre = [materiale("mattone", "mattone", rough=0.85), materiale("mattone_chiaro", "#C66A50", rough=0.85),
           materiale("mattone_scuro", "#A04531", rough=0.85)]
    r = random.Random(5)
    n, h = 4, L_ / 4
    for j in range(n):
        tagli = [-0.485, 0.0, 0.485] if j % 2 == 0 else [-0.485, -0.25, 0.25, 0.485]
        for a, b in zip(tagli, tagli[1:]):
            c.box(r.choice((tre[0], tre[0], tre[1], tre[2])), ((a + b) / 2, 0, h * (j + 0.5)),
                  (b - a - 0.03, L_ + 0.01, h - 0.035), contorno=False)
    return c


def _cemento():
    c = Costruttore()
    cem = materiale("cemento", "cemento", rough=0.9)
    sc = materiale("cemento_scuro", "#8B8E8A", rough=0.9)
    c.box(cem, (0, 0, L_ / 2), (L_, L_, L_))
    c.box(sc, (0, -L_ / 2, L_ * 0.5), (L_ - 0.04, 0.012, 0.03), contorno=False)
    for x in (-0.3, 0.3):
        for z in (0.24, 0.73):
            c.aggiungi(*lastra(cerchio(0.045, 7), -L_ / 2 - 0.004, 0.01), sc, M=T((x, 0, z)), contorno=False)
    return c


def _ferri(c, punti):
    """Ferri d'armatura arrugginiti che escono dal cemento rotto."""
    f = materiale("ferro", "ruggine", rough=0.7)
    for a, b, d in punti:
        c.aggiungi(*tubo([a, b, d], 0.028, 5), f)


def _telaio_vetro(c):
    tel, ve = materiale("telaio", "petrolio", rough=0.5), materiale("vetro", "vetro", rough=0.12)
    a = L_ / 2
    for s in (-1, 1):
        c.box(tel, (s * (a - 0.045), 0, a), (0.09, L_, L_))
        c.box(tel, (0, 0, a + s * (a - 0.045)), (L_ - 0.18, L_, 0.09))
    return tel, ve


def _vetro(rotto=False):
    c = Costruttore()
    tel, ve = _telaio_vetro(c)
    a = L_ / 2
    chiaro = materiale("vetro_riflesso", "#D8EEF0", rough=0.12)
    if not rotto:
        c.box(ve, (0, 0, a), (L_ - 0.16, 0.8, L_ - 0.16), contorno=False)
        for x, w in ((-0.2, 0.13), (0.02, 0.06)):
            c.aggiungi(*lastra([(x - 0.1, 0.12), (x - 0.1 + w, 0.12), (x + 0.2 + w, 0.85), (x + 0.2, 0.85)], -0.405, 0.01), chiaro, contorno=False)
    else:
        # dentro si vede il vuoto: fondo scuro e denti di vetro attaccati al telaio
        c.box(materiale("vuoto", "#3F5C63", rough=1.0), (0, 0.3, a), (L_ - 0.16, 0.1, L_ - 0.16), contorno=False)
        for pts in ([(-0.4, 0.08), (-0.05, 0.08), (-0.18, 0.3), (-0.26, 0.22), (-0.4, 0.5)], [(0.4, 0.08), (0.05, 0.08), (0.2, 0.2), (0.4, 0.42)],
                    [(-0.4, 0.89), (-0.4, 0.62), (-0.3, 0.7), (-0.2, 0.89)], [(0.4, 0.89), (0.08, 0.89), (0.22, 0.7), (0.28, 0.74), (0.4, 0.55)]):
            c.aggiungi(*lastra(pts, -0.35, 0.05), ve, contorno=False)
    return c


def _legno():
    c = Costruttore()
    due = [materiale("legno", "legno", rough=0.85), materiale("legno_chiaro", "#BC8C5C", rough=0.85), materiale("legno_scuro", "#8F6239", rough=0.85)]
    ch = materiale("chiodi", "asfalto", rough=0.6)
    c.box(due[2], (0, 0, L_ / 2), (L_ - 0.06, L_ - 0.06, L_ - 0.02))
    for j in range(4):
        z = L_ * (j + 0.5) / 4
        c.box(due[j % 2], (0, 0, z), (L_ - 0.02, L_ - 0.02, L_ / 4 - 0.03), contorno=False)
    for x in (-0.37, 0.37):
        c.box(due[2], (x, 0, L_ / 2), (0.17, L_, L_))
        for z in (0.13, 0.84):
            c.box(ch, (x, -L_ / 2, z), (0.05, 0.02, 0.05), contorno=False)
    return c


def _lamiera():
    c = Costruttore()
    la, sc = materiale("lamiera", "ruggine", rough=0.6, metal=0.15), materiale("lamiera_scura", "#9C4520", rough=0.75, metal=0.1)
    n, a, pts = 14, L_ / 2, []
    for i in range(n + 1):                                 # onde davanti (trapezi)
        x = -a + L_ * i / n
        pts.append((x, -a + (0.0 if i % 2 else 0.075)))
    pts += [(a, a), (-a, a)]
    c.aggiungi(*estrudi_z(pts, L_), la)
    for z in (0.16, 0.8):                                  # due correnti imbullonati
        c.box(sc, (0, -a + 0.01, z), (L_, 0.06, 0.1), contorno=False)
        for x in (-0.36, 0.0, 0.36):
            c.box(materiale("chiodi", "asfalto", rough=0.6), (x, -a - 0.025, z), (0.055, 0.03, 0.055), contorno=False)
    c.aggiungi(*lastra([(-0.42, 0.24), (-0.18, 0.22), (-0.1, 0.4), (-0.25, 0.52), (-0.4, 0.44)], -a - 0.004, 0.01), sc, contorno=False)
    c.aggiungi(*lastra([(0.16, 0.5), (0.36, 0.52), (0.42, 0.7), (0.22, 0.72)], -a - 0.004, 0.01), sc, contorno=False)
    return c


def _trave():
    """Trave a doppia T lunga 3: ali, anima, irrigidimenti e bulloni."""
    c = Costruttore()
    m, ch = materiale("trave", "trave", rough=0.5, metal=0.3), materiale("trave_chiara", "#6E7A8A", rough=0.45, metal=0.3)
    L = 2.97
    c.box(m, (0, 0, 0.09), (L, L_, 0.18))
    c.box(m, (0, 0, L_ - 0.09), (L, L_, 0.18))
    c.box(m, (0, 0, L_ / 2), (L, 0.3, L_ - 0.3))
    for x in (-1.4, -0.5, 0.5, 1.4):
        c.box(ch, (x, 0, L_ / 2), (0.1, L_ - 0.12, L_ - 0.34))
    for i in range(12):
        x = -1.38 + 2.76 * i / 11
        for z in (0.09, L_ - 0.09):
            c.box(ch, (x, -L_ / 2, z), (0.06, 0.03, 0.06), contorno=False)
    return c


def _ammacca(c, dz, L):
    """Piega verso il basso al centro (trave che sta per cedere)."""
    c.v = [(x, y, z - dz * max(0.0, 1 - abs(x) / (L / 2))) for x, y, z in c.v]
    return c


def _suddividi_x(c, tagli):
    """Aggiunge tagli verticali alle ascisse date, senza chiudere: servono per piegare la trave."""
    bm = bmesh.new()
    me = c.mesh("_tmp_sud")
    bm.from_mesh(me)
    lb = bm.faces.layers.int.new("bordo")
    bm.faces.ensure_lookup_table()
    for i, b in enumerate(c.bordo):
        bm.faces[i][lb] = int(b)
    for x in tagli:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.verts.index_update()
    out = Costruttore()
    out.mats = list(c.mats)
    out.v = [tuple(v.co) for v in bm.verts]
    out.f = [[v.index for v in q.verts] for q in bm.faces]
    out.m = [q.material_index for q in bm.faces]
    out.bordo = [bool(q[lb]) for q in bm.faces]
    bm.free()
    bpy.data.meshes.remove(me)
    return out


def blocco(tipo="mattone", stato="intero"):
    """Un blocco da abbattere. tipo in MATERIALI, stato in STATI. La trave è lunga 3."""
    if tipo == "mattone":
        c = _mattone()
        if stato == "crepato":
            crepe(c, 0)
            c.box(materiale("crepa", "crepa", rough=1.0), (0.4, -0.45, 0.86), (0.16, 0.1, 0.2), R=Ry(20), contorno=False)
        elif stato == "spezzato":
            c = spacca(c, materiale("mattone_dentro", "#D9785C", rough=0.9), fasce_a_caso(2, L_, 4, 0.17))
    elif tipo == "cemento":
        c = _cemento()
        if stato == "crepato":
            crepe(c, 1)
            _ferri(c, [((0.4, -0.3, 0.8), (0.42, -0.55, 0.84), (0.36, -0.62, 0.95)), ((-0.3, -0.3, 0.2), (-0.32, -0.56, 0.2), (-0.38, -0.62, 0.1))])
        elif stato == "spezzato":
            c = spacca(c, materiale("cemento_scuro", "#8B8E8A", rough=0.9), fasce_a_caso(6, L_, 4, 0.15), apre=11)
            _ferri(c, [((-0.4, -0.25, 0.75), (-0.08, -0.28, 0.72), (0.02, -0.32, 0.6)), ((0.4, -0.25, 0.7), (0.12, -0.25, 0.8), (0.1, -0.28, 0.98)),
                       ((-0.25, 0.1, 0.7), (-0.3, 0.1, 1.1), (-0.2, 0.05, 1.2)), ((0.3, -0.1, 0.7), (0.36, -0.1, 1.1), (0.46, -0.12, 1.16))])
    elif tipo == "vetro":
        c = _vetro(rotto=stato == "spezzato")
        if stato == "crepato":
            bi, ns = materiale("crepa_vetro", "#F7FCFC", rough=0.6), materiale("crepa", "crepa", rough=1.0)
            cx, cz = 0.06, 0.55
            raggi = [(0.40, 0.86), (0.4, 0.42), (0.12, 0.1), (-0.3, 0.16), (-0.4, 0.62), (-0.1, 0.88)]
            for i, (x, z) in enumerate(raggi):
                mx, mz = (cx + x) / 2 + 0.03 * (-1) ** i, (cz + z) / 2 + 0.03
                crepa(c, [(cx, cz), (mx, mz), (x, z)], 0.055, ns if i % 2 == 0 else bi, y=-0.425)
            c.aggiungi(*lastra([(-0.06, 0.52), (0.08, 0.45), (0.17, 0.58), (0.05, 0.68)], -0.43, 0.012), ns, contorno=False)
        elif stato == "spezzato":
            c = spacca(c, materiale("telaio", "petrolio", rough=0.5), [(0, L_ / 2, -0.05, 0.4), (L_ / 2, L_, 0.06, -0.5)], apre=12, largo=0.03)
    elif tipo == "legno":
        c = _legno()
        if stato == "crepato":
            crepe(c, 2)
            c.box(materiale("legno_chiaro", "#BC8C5C", rough=0.85), (0.02, -0.52, 0.62), (0.8, 0.05, 0.17), R=Ry(14))
        elif stato == "spezzato":
            c = spacca(c, materiale("legno_dentro", "#D9B07E", rough=0.9), [(0, 0.24, 0.12, 0.8), (0.24, 0.485, -0.16, -0.9), (0.485, 0.73, 0.1, 0.9), (0.73, L_, -0.13, -0.8)], apre=10)
    elif tipo == "lamiera":
        c = _lamiera()
        if stato == "crepato":
            crepe(c, 1, sporge=0.03)
            c.aggiungi(*lastra([(0.18, 0.02), (0.47, 0.02), (0.44, 0.3), (0.3, 0.34)], -0.52, 0.03), materiale("lamiera", "ruggine", rough=0.6, metal=0.15),
                       M=attorno((0.3, -0.5, 0.0), Rx(12)))
        elif stato == "spezzato":
            c = spacca(c, materiale("lamiera_scura", "#9C4520", rough=0.75, metal=0.1), [(0, 0.5, -0.1, 0.9), (0.5, L_, 0.12, -0.9)], apre=15)
    else:
        c = _trave()
        if stato == "crepato":
            c = _ammacca(_suddividi_x(c, (-0.75, -0.25, 0.0, 0.25, 0.75)), 0.09, 2.97)
            c.trasforma(T((0, 0, 0.09)))
            ns, bvh = materiale("crepa", "crepa", rough=1.0), albero(c)
            for x, s in ((0.02, 1), (-0.85, -1)):
                crepa(c, [(x, 1.04), (x + 0.07 * s, 0.86), (x - 0.05 * s, 0.66), (x + 0.1 * s, 0.42), (x + 0.02 * s, 0.2)], 0.1, ns, bvh=bvh, sporge=0.03)
        elif stato == "spezzato":
            c = spacca(c, materiale("trave_dentro", "riflesso", rough=0.5, metal=0.2), [(0, 0.35, 0.1, 0.7), (0.35, 0.65, -0.1, -0.8), (0.65, L_, 0.08, 0.8)], apre=-11, largo=0.06)
    c.appoggia(min(p[2] for p in c.v))
    return c.contorna(0.016)


# ---------------------------------------------------------------------------
# PEZZI SPECIALI: serbatoio, ciminiera, insegna, silo
# ---------------------------------------------------------------------------
BUCO_SERBATOIO = Vector((-0.3, -0.42, 1.0))


def serbatoio(stato="intero"):
    """Serbatoio a botte alto 2 sulle gambe. Stati: intero, bucato (il getto è un modello a parte), spezzato."""
    c = Costruttore()
    asf = materiale("trave", "trave", rough=0.5, metal=0.3)
    dog = [materiale("legno", "legno", rough=0.85), materiale("legno_chiaro", "#BC8C5C", rough=0.85)]
    corpo = Costruttore()
    seg = 14
    prof = [(0.55, 0.43), (0.8, 0.49), (1.1, 0.51), (1.4, 0.49), (1.62, 0.44)]
    v, f = tornio(prof, seg)
    corpo.aggiungi(v, [q for q in f if len(q) > 4], dog[0])
    for k in range(seg):
        corpo.aggiungi(v, [[j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k] for j in range(4)], dog[k % 2])
    c.unisci(_salda(corpo))
    for z, r in ((0.7, 0.485), (1.1, 0.525), (1.5, 0.485)):
        c.aggiungi(*anello(z - 0.035, r, z + 0.035, r, seg, True, True), asf, contorno=False)
    c.aggiungi(*tornio([(1.6, 0.53), (1.66, 0.53), (1.95, 0.1), (2.0, 0.0)], seg), materiale("lamiera", "ruggine", rough=0.6, metal=0.15))
    if stato == "bucato":
        ns = materiale("crepa", "crepa", rough=1.0)
        crepa(c, [(-0.3, 1.45), (-0.24, 1.25), (-0.32, 1.02), (-0.2, 0.8), (-0.26, 0.6)], 0.06)
        crepa(c, [(-0.3, 1.0), (-0.08, 1.06), (0.1, 0.96), (0.24, 1.02)], 0.055)
        d = Vector((-0.3, -0.42, 0)).normalized()
        q = (-d).to_track_quat("Y", "Z").to_matrix().to_4x4()
        pts = [(rr * math.cos(a), rr * math.sin(a)) for rr, a in ((0.15, 0), (0.09, 0.6), (0.17, 1.3), (0.1, 2.0), (0.16, 2.8), (0.09, 3.5), (0.15, 4.2), (0.09, 5.0), (0.14, 5.6))]
        c.aggiungi(*lastra(pts, 0, 0.03), ns, M=T(d * 0.51 + Vector((0, 0, 1.0))) @ q, contorno=False)
    if stato == "spezzato":
        c = spacca(c, materiale("legno_dentro", "#D9B07E", rough=0.9), [(0.55, 0.85, 0.12, 0.7), (0.85, 1.2, -0.12, -0.8), (1.2, 1.5, 0.1, 0.8), (1.5, 2.0, -0.05, -0.6)], apre=16, largo=0.09)
        c.trasforma(T((0, 0, -0.5)))
        gambe = [((-0.55, -0.35, 0.05), (0.0, -0.5, 0.05)), ((0.15, -0.45, 0.05), (0.7, -0.35, 0.05))]
    else:
        gambe = [((x * 1.12, y * 1.12, 0.0), (x * 0.95, y * 0.95, 0.6)) for x, y in ((-0.36, -0.3), (0.36, -0.3), (0.36, 0.3), (-0.36, 0.3))]
        for y in (-0.33, 0.33):
            c.asta(asf, (-0.38, y, 0.12), (0.36, y, 0.5), 0.025, 4)
    for a, b in gambe:
        c.asta(asf, a, b, 0.055, 4)
    c.appoggia()
    return c.contorna(0.02)


STATI_CIMINIERA = STATI + ["cima"]


def ciminiera(stato="intero"):
    """Una sezione di ciminiera (se ne impilano 4: tre «intero» e una «cima»), a righe mattone e crema."""
    c = Costruttore()
    ro, cr = materiale("riga_mattone", "mattone", rough=0.8), materiale("crema", "crema", rough=0.8)
    r = 0.42
    c.aggiungi(*anello(0.0, r, L_ / 2, r, 12, False, True), ro)
    c.aggiungi(*anello(L_ / 2, r, L_, r, 12, True, False), cr)
    c = _salda(c)
    c.aggiungi(*anello(0.0, r + 0.04, 0.09, r + 0.04, 12, True, True), ro)
    if stato == "cima":
        c.aggiungi(*anello(L_ - 0.16, r + 0.07, L_, r + 0.09, 12, True, True), materiale("asfalto", "asfalto", rough=0.7))
        c.cil(materiale("crepa", "crepa", rough=1.0), (0, 0, L_ + 0.004), r - 0.06, 0.01, seg=12, contorno=False)
    elif stato == "crepato":
        crepe(c, 0, sx=0.8, sz=L_)
    elif stato == "spezzato":
        c = spacca(c, materiale("mattone_dentro", "#D9785C", rough=0.9), fasce_a_caso(9, L_, 4, 0.13), apre=10)
    c.appoggia()
    return c.contorna(0.018)


STATI_INSEGNA = ["intera", "pendente", "spezzata"]


def _freccia():
    """Il pannello dell'insegna: freccia larga 2,3 che punta a -X, con lampadine sul bordo. Centro nell'origine."""
    c = Costruttore()
    sag = [(-1.15, 0.0), (-0.5, 0.52), (-0.5, 0.27), (1.15, 0.27), (0.95, 0.0), (1.15, -0.27), (-0.5, -0.27), (-0.5, -0.52)]
    c.aggiungi(*lastra(sag, 0, 0.2), materiale("insegna", "mattone", rough=0.6))
    c.aggiungi(*lastra([(x * 0.84 - (0.02 if x < 0 else -0.0), z * 0.68) for x, z in sag], -0.105, 0.03), materiale("crema", "crema", rough=0.8), contorno=False)
    lam = materiale("lampadina", "giallo", rough=0.3, emis=0.55)
    bordo = sag + sag[:1]
    for a, b in zip(bordo, bordo[1:]):
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.28))
        for i in range(n):
            u = (i + 0.5) / n
            c.palla(lam, ((a[0] + (b[0] - a[0]) * u) * 0.935, -0.12, (a[1] + (b[1] - a[1]) * u) * 0.86), 0.05, 6, 4, contorno=False)
    return c


def insegna(stato="intera"):
    """Insegna luminosa appesa a una mensola con due bulloni: intera, pendente da un bullone, spezzata a terra."""
    c = Costruttore()
    acc, asf = materiale("acciaio", "acciaio", rough=0.4, metal=0.35), materiale("asfalto", "asfalto", rough=0.7)
    fr = _freccia()
    att = [Vector((-0.28, 0, 0.36)), Vector((0.85, 0, 0.36))]             # occhielli sulla freccia
    for a in att:
        fr.box(acc, (a.x, 0, 0.3), (0.12, 0.08, 0.22))
    if stato == "spezzata":
        c = spacca(fr, materiale("insegna", "mattone", rough=0.6), [(-0.6, 0.0, 0.25, 0.6), (0.0, 0.6, 0.1, -0.6)], apre=17, largo=0.08)
        c.appoggia()
        return c.contorna(0.02)
    zb = 1.2
    c.box(asf, (0.28, 0.0, zb), (1.7, 0.16, 0.12))                          # mensola
    for x in (-0.45, 1.0):
        c.box(asf, (x, 0.2, zb), (0.12, 0.4, 0.12))
    M = T((0, 0, zb - 0.4))
    if stato == "pendente":
        M = M @ attorno(att[1], Ry(-58))
    c.unisci(fr, M)
    for i, a in enumerate(att):
        if stato == "pendente" and i == 0:
            continue                                                       # il bullone che manca
        c.cil(materiale("bulloni", "riflesso", rough=0.35, metal=0.3), (a.x, -0.1, zb - 0.02), 0.085, 0.1, R=Rx(90), seg=6)
    c.appoggia()
    return c.contorna(0.02)


def silo(stato="intero"):
    """Silo largo 1,9 e alto 3, con la cupola, i cerchi e la scaletta."""
    c = Costruttore()
    cr, ru = materiale("silo", "#D8CDB0", rough=0.75), materiale("lamiera", "ruggine", rough=0.6, metal=0.15)
    asf = materiale("trave", "trave", rough=0.5, metal=0.3)
    R = 0.9
    c.aggiungi(*tornio([(0, R), (2.15, R), (2.5, R * 0.9), (2.78, R * 0.62), (2.93, R * 0.25), (2.95, 0)], 16), cr)
    for z in (0.08, 0.75, 1.45, 2.13):
        c.aggiungi(*anello(z - 0.05, R + 0.03, z + 0.05, R + 0.03, 16, True, True), ru, contorno=False)
    c.cil(ru, (0, 0, 2.96), 0.16, 0.12, seg=8)
    bvh = albero(c)
    if stato != "spezzato":
        for x in (0.32, 0.56):                                             # scaletta
            c.asta(asf, (x, -0.92, 0.0), (x, -0.92, 2.25), 0.028, 4)
        for i in range(8):
            c.asta(asf, (0.32, -0.92, 0.2 + 0.27 * i), (0.56, -0.92, 0.2 + 0.27 * i), 0.022, 4, contorno=False)
        c.aggiungi(*lastra([(-0.5, 0.14), (-0.08, 0.14), (-0.08, 0.66), (-0.5, 0.66)], -0.88, 0.1), ru)
    if stato == "crepato":
        for punti, w in (([(-0.2, 2.75), (-0.05, 2.3), (-0.3, 1.9), (-0.05, 1.5), (-0.35, 1.1), (-0.2, 0.75)], 0.13),
                         ([(-0.3, 1.9), (-0.6, 1.7), (-0.8, 1.75)], 0.08), ([(-0.05, 1.5), (0.15, 1.25), (0.1, 0.9), (0.24, 0.6)], 0.09)):
            crepa(c, punti, w, bvh=bvh, sporge=0.02)
    elif stato == "spezzato":
        c = spacca(c, materiale("silo_dentro", "#B7A880", rough=0.9),
                   [(0, 0.6, 0.15, 0.4), (0.6, 1.2, -0.2, -0.5), (1.2, 1.8, 0.2, 0.5), (1.8, 2.4, -0.15, -0.5), (2.4, 3.1, 0.1, 0.4)], apre=9, largo=0.06)
    c.appoggia()
    return c.contorna(0.025)


# ---------------------------------------------------------------------------
# DA SALVARE (contorno turchese) e le versioni schiacciate (contorno scuro: ormai è andata)
# ---------------------------------------------------------------------------
SPESSO_SALVA = 0.042


def schiaccia(c, k=0.3, largo=1.28, seme=1):
    """Appiattisce un modello come una frittella un po' irregolare."""
    r = random.Random(seme)
    a, b, d = (r.uniform(0, 6) for _ in range(3))
    c.v = [(x * largo + 0.05 * math.sin(6 * z + a), y * largo * 0.95 + 0.04 * math.sin(7 * z + b),
            z * k * (1 + 0.22 * math.sin(5 * x + d))) for x, y, z in c.v]
    return c


def _testa_cane(c, M, bocca=0.0):
    """Muso lungo, orecchie a penzoloni, occhi: guarda verso +X nel suo riferimento."""
    ma, sc = materiale("bassotto", "bassotto", rough=0.75), materiale("bassotto_scuro", "#5E3019", rough=0.8)
    foc, ns = materiale("focatura", "#D08A4E", rough=0.8), materiale("crepa", "crepa", rough=1.0)
    c.palla(ma, (0, 0, 0), (0.15, 0.13, 0.135), 8, 6, M=M)
    c.aggiungi(*tubo([(0.06, 0, -0.01), (0.2, 0, -0.035), (0.3, 0, -0.045)], [0.105, 0.075, 0.055], 7), foc, M=M)
    c.palla(ns, (0.32, 0, -0.02), 0.04, 6, 4, M=M, contorno=False)
    c.palla(materiale("lingua", "cappello", rough=0.7), (0.24, 0, -0.1 - bocca * 0.05), (0.07, 0.035, 0.012 + bocca * 0.03), 6, 4, M=M, contorno=False)
    for s in (-1, 1):
        c.palla(sc, (-0.03, s * 0.135, -0.07 + 0.1 * bocca), (0.075, 0.035, 0.135), 7, 5, R=Ry(18 + 45 * bocca) @ Rx(s * 12), M=M)
        c.palla(materiale("crema", "crema", rough=0.8), (0.095, s * 0.085, 0.06), 0.042, 6, 4, M=M, contorno=False)
        c.palla(ns, (0.125, s * 0.097, 0.065), 0.024, 6, 4, M=M, contorno=False)


STATI_CUCCIA = ["col_bassotto", "vuota", "schiacciata"]


def cuccia(stato="col_bassotto"):
    c = Costruttore()
    ve, vs = materiale("cuccia", "cuccia", rough=0.8), materiale("cuccia_scura", "#5E8038", rough=0.8)
    le, cr, ns = materiale("mattone", "mattone", rough=0.85), materiale("crema", "crema", rough=0.8), materiale("crepa", "crepa", rough=1.0)
    casa = [(-0.42, 0.0), (0.42, 0.0), (0.42, 0.52), (0.0, 0.86), (-0.42, 0.52)]
    c.aggiungi(*lastra(casa, 0, 0.8), ve)
    for z in (0.18, 0.36, 0.54):                                           # doghe
        w = 0.42 if z < 0.52 else 0.40
        c.box(vs, (0, -0.4, z), (2 * w, 0.012, 0.018), contorno=False)
    porta = [(-0.21, 0.04), (0.21, 0.04), (0.21, 0.34)] + [(0.21 * math.cos(rad(a)), 0.34 + 0.21 * math.sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(-0.21, 0.34)]
    c.aggiungi(*lastra([(x * 1.22, (z - 0.04) * 1.12 + 0.02) for x, z in porta], -0.4, 0.05), cr, contorno=False)
    c.aggiungi(*lastra(porta, -0.42, 0.05), ns, contorno=False)
    for s in (-1, 1):                                                      # falde del tetto
        c.box(le, (s * 0.27, -0.02, 0.72), (0.72, 0.98, 0.08), R=Ry(s * 39))
    c.box(le, (0, -0.02, 0.965), (0.1, 1.0, 0.1), R=Ry(45), contorno=False)   # colmo
    # targhetta a osso
    c.box(cr, (0, -0.42, 0.67), (0.12, 0.03, 0.045), contorno=False)
    for x in (-0.07, 0.07):
        for z in (0.65, 0.69):
            c.palla(cr, (x, -0.42, z), (0.032, 0.02, 0.032), 6, 4, contorno=False)
    if stato == "col_bassotto":
        ma = materiale("bassotto", "bassotto", rough=0.75)
        c.aggiungi(*tubo([(0, -0.25, 0.2), (0, -0.44, 0.24), (0.01, -0.52, 0.33)], [0.12, 0.115, 0.1], 7), ma)
        _testa_cane(c, T((0.01, -0.56, 0.4)) @ Rz(-62) @ Sc(1.12, 1.12, 1.12))
        for s in (-1, 1):
            c.palla(materiale("focatura", "#D08A4E", rough=0.8), (s * 0.12, -0.52, 0.06), (0.055, 0.09, 0.05), 6, 4)
    if stato == "schiacciata":
        schiaccia(c, 0.36, 1.22, 3)
        for i, (x, y, a) in enumerate(((-0.6, -0.45, 25), (0.62, -0.4, -40), (0.2, -0.62, 8))):
            c.box((ve, vs, le)[i], (x, y, 0.06 + 0.03 * i), (0.42, 0.12, 0.05), R=Rz(a) @ Ry(12))
        c.appoggia(min(p[2] for p in c.v))
        return c.contorna(0.02)
    return c.contorna(SPESSO_SALVA, "salva")


POSE_BASSOTTO = ["seduto", "corsa_1", "corsa_2", "corsa_3", "corsa_4"]


def bassotto(posa="corsa_1"):
    """Il bassotto che scappa verso +X: galoppo in 4 fotogrammi, più il cane seduto a cose fatte."""
    c = Costruttore()
    ma, sc = materiale("bassotto", "bassotto", rough=0.75), materiale("bassotto_scuro", "#5E3019", rough=0.8)
    foc, col = materiale("focatura", "#D08A4E", rough=0.8), materiale("collare", "giallo", rough=0.5)
    # arco della schiena, altezza, inclinazione e angoli delle zampe (davanti, dietro)
    dati = {"seduto": (0.0, 0.0, 24, (-24, -24), (55, 55)), "corsa_1": (-0.03, 0.10, 0, (55, 38), (-58, -40)),
            "corsa_2": (0.05, 0.03, 6, (10, -14), (-10, 14)), "corsa_3": (0.10, 0.06, 0, (-48, -30), (46, 30)),
            "corsa_4": (0.02, 0.02, -6, (-8, 24), (14, -14))}
    arco, su, inc, da, di = dati[posa]
    M = T((0, 0, 0.27 + su)) @ Ry(-inc)
    schiena = [(-0.42, 0, 0.0), (-0.25, 0, arco * 0.7), (0.0, 0, arco), (0.22, 0, arco * 0.7), (0.4, 0, 0.03)]
    c.aggiungi(*tubo(schiena, [0.1, 0.14, 0.135, 0.145, 0.12], 8), ma, M=M)
    c.aggiungi(*tubo([(0.36, 0, 0.02), (0.47, 0, 0.13), (0.5, 0, 0.2)], [0.11, 0.09, 0.09], 7), ma, M=M)
    c.aggiungi(*tubo([(0.435, 0, 0.09), (0.475, 0, 0.135)], [0.108, 0.105], 8), col, M=M)
    corre = posa != "seduto"
    _testa_cane(c, M @ T((0.54, 0, 0.29)) @ Ry(inc * 0.8), bocca=1.0 if corre else 0.2)
    c.aggiungi(*tubo([(-0.44, 0, 0.02), (-0.58, 0, 0.12 + arco), (-0.68, 0, 0.27 if corre else 0.1)], [0.05, 0.035, 0.015], 5), sc, M=M)
    for x, ang in ((0.3, da), (-0.32, di)):
        for s, a in zip((-1, 1), ang):
            Mz = M @ T((x, s * 0.09, -0.04)) @ Ry(-a)
            c.aggiungi(*tubo([(0, 0, 0.02), (0, 0, -0.17)], [0.062, 0.045], 6), ma, M=Mz)
            c.palla(foc, (0.03, 0, -0.19), (0.07, 0.05, 0.04), 6, 4, M=Mz)
    if posa == "seduto":
        c.appoggia()
    return c.contorna(0.03, "salva")


def pianoforte(schiacciato=False):
    c = Costruttore()
    pi, ps = materiale("piano", "piano", rough=0.45), materiale("piano_chiaro", "#7A5240", rough=0.45)
    cr, ns = materiale("crema", "crema", rough=0.8), materiale("crepa", "crepa", rough=1.0)
    ot = materiale("ottone", "giallo", rough=0.35, metal=0.3)
    c.box(pi, (0, 0.12, 0.5), (1.16, 0.42, 1.0))
    c.box(ps, (0, 0.1, 1.0), (1.26, 0.52, 0.07))
    c.box(ps, (0, -0.1, 0.8), (0.98, 0.02, 0.24), contorno=False)
    c.box(ps, (0, -0.1, 0.26), (0.98, 0.02, 0.36), contorno=False)
    c.box(pi, (0, -0.24, 0.5), (1.16, 0.36, 0.1))                           # ripiano della tastiera
    c.box(cr, (0, -0.28, 0.565), (1.02, 0.25, 0.05), contorno=False)
    for i in range(1, 12):
        x = -0.51 + 1.02 * i / 12
        c.box(ns, (x, -0.28, 0.592), (0.012, 0.25, 0.006), contorno=False)
        c.box(ns, (x, -0.408, 0.565), (0.012, 0.006, 0.05), contorno=False)
        if i % 7 not in (3, 0):
            c.box(ns, (x, -0.235, 0.605), (0.05, 0.15, 0.04), contorno=False)
    for s in (-1, 1):
        c.box(pi, (s * 0.54, -0.36, 0.24), (0.09, 0.09, 0.48))
        c.asta(ot, (s * 0.44, -0.12, 0.8), (s * 0.44, -0.24, 0.8), 0.02, 4, contorno=False)
        c.cil(cr, (s * 0.44, -0.24, 0.86), 0.028, 0.12, seg=6, contorno=False)
        c.box(ot, (s * 0.07, -0.16, 0.05), (0.07, 0.12, 0.03), contorno=False)
    # spartito aperto con due note
    c.aggiungi(*lastra([(-0.22, 0.66), (0.0, 0.64), (0.22, 0.66), (0.22, 0.9), (0.0, 0.88), (-0.22, 0.9)], -0.14, 0.02), cr, contorno=False)
    for x, z in ((-0.12, 0.74), (0.1, 0.76)):
        c.aggiungi(*lastra(cerchio(0.03, 6), -0.155, 0.01), ns, M=T((x, 0, z)), contorno=False)
        c.box(ns, (x + 0.025, -0.155, z + 0.05), (0.012, 0.01, 0.1), contorno=False)
    if not schiacciato:
        return c.contorna(SPESSO_SALVA, "salva")
    schiaccia(c, 0.34, 1.15, 5)
    r = random.Random(3)
    for i in range(9):                                                     # tasti che schizzano via
        x = -0.7 + 1.4 * i / 8
        c.box(cr if i % 3 else ns, (x, -0.42 + r.uniform(-0.1, 0.1), 0.42 + 0.16 * math.sin(i * 1.9)), (0.07, 0.05, 0.26),
              R=Ry(r.uniform(-70, 70)) @ Rx(r.uniform(-30, 30)))
    for i in range(4):                                                     # corde arricciate
        x0 = -0.35 + 0.24 * i
        c.aggiungi(*tubo([(x0, 0, 0.3), (x0 - 0.05, 0, 0.55), (x0 + 0.1, 0, 0.72), (x0 + 0.2, 0, 0.6), (x0 + 0.12, 0, 0.53)], 0.016, 4), ot, contorno=False)
    c.appoggia()
    return c.contorna(0.02)


def nano(schiacciato=False):
    """Nano da giardino con cappello a punta, barba e annaffiatoio."""
    c = Costruttore()
    ro, gi = materiale("cappello_nano", "cappello", rough=0.5), materiale("giacca_nano", "giallo", rough=0.6)
    pe, cr = materiale("pelle", "pelle", rough=0.75), materiale("crema", "crema", rough=0.8)
    pt, asf, ns = materiale("stivali", "petrolio", rough=0.4), materiale("asfalto", "asfalto", rough=0.7), materiale("crepa", "crepa", rough=1.0)
    c.cil(materiale("cuccia", "cuccia", rough=0.8), (0, 0, 0.03), 0.34, 0.06, seg=10)
    for s in (-1, 1):
        c.palla(asf, (s * 0.12, -0.06, 0.12), (0.1, 0.15, 0.08), 7, 4)
        c.cil(pt, (s * 0.11, 0, 0.24), 0.1, 0.2, seg=7)
    c.aggiungi(*tornio([(0.26, 0.22), (0.36, 0.25), (0.5, 0.21), (0.58, 0.12)], 10), gi)
    c.aggiungi(*anello(0.33, 0.258, 0.38, 0.255, 10, True, True), asf, contorno=False)
    c.palla(pe, (0, -0.02, 0.63), (0.17, 0.16, 0.15), 8, 6)
    barba = [(-0.17, 0.64), (-0.15, 0.48), (-0.08, 0.38), (0.0, 0.32), (0.08, 0.38), (0.15, 0.48), (0.17, 0.64), (0.07, 0.6), (0.0, 0.62), (-0.07, 0.6)]
    c.aggiungi(*lastra(barba, -0.19, 0.12), cr)
    c.palla(materiale("guance", "#E58E78", rough=0.8), (0, -0.2, 0.66), (0.05, 0.05, 0.045), 6, 4)
    for s in (-1, 1):
        c.palla(ns, (s * 0.07, -0.165, 0.71), 0.022, 6, 4, contorno=False)
        c.aggiungi(*tubo([(s * 0.2, 0, 0.52), (s * 0.31, -0.08, 0.42), (s * 0.27, -0.2, 0.36)], [0.075, 0.075, 0.07], 6), gi)
        c.palla(pe, (s * 0.26, -0.23, 0.35), 0.055, 6, 4)
    c.aggiungi(*tornio([(0.72, 0.225), (0.77, 0.21), (0.92, 0.12), (1.06, 0.055), (1.14, 0.0)], 10), ro, M=attorno((0, 0, 0.72), Ry(7)))
    # annaffiatoio nella mano destra
    c.cil(pt, (0.3, -0.27, 0.22), 0.085, 0.16, seg=8)
    c.asta(pt, (0.36, -0.29, 0.2), (0.5, -0.33, 0.32), 0.025, 5)
    if not schiacciato:
        return c.contorna(SPESSO_SALVA, "salva")
    schiaccia(c, 0.3, 1.5, 7)
    # il cappello resta intero, storto in cima alla frittella
    c.aggiungi(*tornio([(0, 0.2), (0.05, 0.19), (0.2, 0.11), (0.34, 0.05), (0.42, 0.0)], 10), ro, M=T((0.12, -0.12, 0.27)) @ Ry(28))
    c.appoggia()
    return c.contorna(0.02)


def statua(schiacciata=False):
    """Il sindaco di pietra: tuba, baffoni, fascia e braccio teso, sul piedistallo."""
    c = Costruttore()
    st, sc = materiale("statua", "statua", rough=0.9), materiale("statua_scura", "#B8B2A2", rough=0.9)
    tg = materiale("targa", "giallo", rough=0.4, metal=0.3)
    c.box(sc, (0, 0, 0.05), (0.72, 0.6, 0.1))
    c.box(st, (0, 0, 0.21), (0.56, 0.46, 0.24))
    c.box(sc, (0, 0, 0.35), (0.64, 0.54, 0.06))
    c.box(tg, (0, -0.235, 0.21), (0.3, 0.02, 0.1), contorno=False)
    busto = Costruttore()
    for s in (-1, 1):
        busto.cil(st, (s * 0.075, 0, 0.48), 0.075, 0.22, seg=7)
    busto.aggiungi(*tornio([(0.54, 0.15), (0.66, 0.19), (0.8, 0.185), (0.9, 0.1)], 10), st)
    busto.aggiungi(*tubo([(-0.13, -0.09, 0.86), (0.0, -0.185, 0.74), (0.13, -0.13, 0.6)], 0.035, 5, piatto=0.6), sc)   # fascia
    busto.palla(st, (0, -0.01, 0.98), (0.12, 0.12, 0.125), 8, 6)
    for s in (-1, 1):
        busto.palla(sc, (s * 0.055, -0.12, 0.95), (0.065, 0.03, 0.026), 6, 4, R=Ry(s * 22))
    busto.palla(st, (0, -0.135, 0.985), 0.028, 6, 4)
    busto.cil(st, (0, 0, 1.075), 0.17, 0.025, seg=10)
    busto.cil(st, (0, 0, 1.17), 0.105, 0.17, r2=0.115, seg=10)
    busto.aggiungi(*anello(1.09, 0.112, 1.125, 0.112, 10, True, True), sc, contorno=False)
    busto.aggiungi(*tubo([(0.16, 0, 0.83), (0.32, -0.05, 0.86), (0.47, -0.08, 0.97)], [0.06, 0.055, 0.045], 6), st)       # braccio teso
    busto.palla(st, (0.49, -0.085, 0.99), 0.05, 6, 4)
    busto.aggiungi(*tubo([(-0.17, 0, 0.83), (-0.27, -0.02, 0.7), (-0.18, -0.13, 0.63)], [0.06, 0.055, 0.045], 6), st)
    if not schiacciata:
        c.unisci(busto)
        return c.contorna(SPESSO_SALVA, "salva")
    c = Costruttore()
    c.unisci(schiaccia(_piedistallo(st, sc, tg), 0.6, 1.1, 2))
    c.unisci(busto, T((-0.1, -0.12, 0.1)) @ Rz(12) @ attorno((0, 0, 0.4), Ry(97)) @ T((0, 0, -0.28)))
    r = random.Random(5)
    for i in range(7):
        v, f = ico(0, 0.07 + 0.03 * (i % 3))
        c.aggiungi(v, f, (st, sc)[i % 2], M=T((-0.62 + 0.2 * i, -0.36 - 0.1 * (i % 2), 0.06)) @ Rz(i * 40) @ Rx(i * 25))
    c.appoggia()
    return c.contorna(0.02)


def _piedistallo(st, sc, tg):
    c = Costruttore()
    c.box(sc, (0, 0, 0.05), (0.72, 0.6, 0.1))
    c.box(st, (-0.03, 0, 0.21), (0.56, 0.46, 0.24), R=Ry(5))
    c.box(tg, (-0.03, -0.235, 0.21), (0.3, 0.02, 0.1), R=Ry(5), contorno=False)
    return c


# ---------------------------------------------------------------------------
# CANTIERE: terreno, erbaccia, cono, recinzione, cartello, camioncino, condominio, signora, piccioni
# ---------------------------------------------------------------------------
def erbaccia(k=1.0):
    c = Costruttore()
    due = (materiale("erba", "#8E9E4C", rough=0.9), materiale("erba_scura", "#6F8040", rough=0.9))
    for i in range(7):
        a = i * 2.4
        d = Vector((math.cos(a), math.sin(a) * 0.6, 0))
        b = d * 0.05 * k
        p = d * (0.1 + 0.05 * (i % 3)) * k + Vector((0, 0, (0.22 + 0.09 * (i % 3)) * k))
        c.aggiungi(*tubo([b, (b + p) / 2 + Vector((0, 0, 0.05 * k)), p], [0.035 * k, 0.03 * k, 0.006], 4), due[i % 2])
    return c.contorna(0.01)


def cono():
    c = Costruttore()
    ar, cr = materiale("arancio", "arancio", rough=0.5), materiale("crema", "crema", rough=0.8)
    c.box(ar, (0, 0, 0.03), (0.46, 0.46, 0.06))
    rr = lambda z: 0.17 - 0.13 * (z - 0.06) / 0.56
    zz = [0.06, 0.22, 0.34, 0.44, 0.52, 0.62]
    for i in range(5):
        c.aggiungi(*anello(zz[i], rr(zz[i]), zz[i + 1], rr(zz[i + 1]), 9, i == 4, i == 0), cr if i in (1, 3) else ar)
    return _salda(c).contorna(0.018)


def terreno():
    """Modulo di terreno 4 x 3, spesso 1: lastre sabbia in cima, strati di terra e sassi sul fronte."""
    c = Costruttore()
    r = random.Random(11)
    te, ts = materiale("terra", "#C49A5E", rough=0.95), materiale("terra_scura", "#A67C48", rough=0.95)
    c.box(te, (0, 0, -0.33), (4.0, 3.0, 0.5), contorno=False)
    c.box(ts, (0, 0, -0.79), (4.0, 3.0, 0.42), contorno=False)
    la = [materiale("lastra", "ocra", rough=0.9), materiale("lastra_chiara", "#E4C891", rough=0.9), materiale("lastra_scura", "#CDA966", rough=0.9)]
    for i in range(4):
        for j in range(3):
            c.box(la[(i * 2 + j) % 3], (-1.5 + i, -1 + j, -0.06 + r.uniform(-0.015, 0.015)), (0.95, 0.95, 0.14))
    ns = materiale("fessura", "#8E6B3E", rough=1.0)
    for x, y in ((-1.6, -1.1), (1.4, -0.9)):                               # lastre crepate
        pts = [(x - 0.35, y - 0.35), (x - 0.1, y - 0.05), (x + 0.1, y + 0.02), (x + 0.4, y + 0.38)]
        for a, b in zip(pts, pts[1:]):
            c.asta(ns, (*a, 0.018), (*b, 0.018), 0.018, 4, contorno=False)
    for y in (-0.55, 0.25):                                                # solchi dei cingoli
        for i in range(16):
            c.box(ns, (-1.88 + 0.25 * i, y, 0.018), (0.1, 0.3, 0.02), contorno=False)
    sassi = [materiale("cemento", "cemento", rough=0.9), materiale("lastra_scura", "#CDA966", rough=0.9), materiale("mattone", "mattone", rough=0.85)]
    for i in range(13):
        v, f = ico(1, 1.0)
        c.aggiungi(v, f, sassi[(0, 1, 1, 0, 2)[i % 5]], M=T((-1.85 + 0.31 * i, -1.5, r.uniform(-0.92, -0.25))) @ Sc(r.uniform(0.05, 0.13), 0.04, r.uniform(0.04, 0.09)), contorno=False)
    for x, y in ((-1.02, -1.42), (0.98, -1.44), (1.95, -0.5), (0.0, 0.5)):
        c.unisci(erbaccia(0.9), T((x, y, 0)))
    c.contorna(0.012)
    return c


def recinzione():
    """Steccato di assi largo 4: una spezzata, una mancante, una rattoppata."""
    c = Costruttore()
    tre = [materiale("legno", "legno", rough=0.85), materiale("legno_chiaro", "#BC8C5C", rough=0.85), materiale("legno_grigio", "#9C8060", rough=0.9)]
    r = random.Random(4)
    for z in (0.38, 1.05):
        c.box(materiale("legno_scuro", "#8F6239", rough=0.85), (0, 0.07, z), (4.0, 0.07, 0.14))
    for i in range(12):
        if i == 7:
            continue
        x, h, w = -1.835 + i * 0.3336, r.uniform(1.3, 1.5), 0.29
        if i == 3:
            pts = [(-w / 2, 0), (w / 2, 0), (w / 2, 0.8), (0.03, 0.66), (-0.05, 0.86), (-w / 2, 0.7)]
        else:
            pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.08), (0.0, h + 0.04), (-w / 2, h - 0.08)]
        c.aggiungi(*lastra(pts, 0, 0.06), tre[r.randrange(3)], M=T((x, 0, 0)) @ Ry(r.uniform(-1.8, 1.8)))
    c.box(tre[1], (1.15, -0.05, 0.85), (0.8, 0.04, 0.16), R=Ry(14))
    return c.contorna(0.018)


def cartello():
    """Cartello di cantiere col campo crema vuoto (1,5 x 0,85): la percentuale la scrive il gioco."""
    c = Costruttore()
    gi, asf, cr = materiale("giallo_cantiere", "giallo", rough=0.5), materiale("asfalto", "asfalto", rough=0.7), materiale("crema", "crema", rough=0.8)
    le = materiale("legno", "legno", rough=0.85)
    for x in (-0.55, 0.55):
        c.box(le, (x, 0.06, 0.85), (0.12, 0.1, 1.7))
    c.box(gi, (0, -0.02, 1.3), (1.9, 0.1, 1.25))
    c.box(asf, (0, -0.075, 1.24), (1.6, 0.02, 0.95), contorno=False)
    c.box(cr, (0, -0.085, 1.24), (1.5, 0.02, 0.85), contorno=False)
    for i in range(6):                                                     # fascia a strisce in alto
        x = -0.9 + 0.31 * i
        c.aggiungi(*lastra([(x, 1.76), (x + 0.14, 1.76), (x + 0.25, 1.9), (x + 0.11, 1.9)], -0.075, 0.015), asf, contorno=False)
    for x in (-0.6, 0.6):
        c.palla(materiale("lampeggiante", "arancio", rough=0.3, emis=0.5), (x, -0.02, 2.01), 0.1, 8, 5)
        c.box(asf, (x, -0.02, 1.94), (0.16, 0.12, 0.06))
    return c.contorna(0.022)


def camioncino():
    """Il camioncino del cliente, lungo 3, muso verso +X, col cassone di legno e un divano legato sopra."""
    c = Costruttore()
    pt, cr, asf = materiale("camion", "petrolio", rough=0.4), materiale("crema", "crema", rough=0.8), materiale("asfalto", "asfalto", rough=0.7)
    le, ve, gi = materiale("legno", "legno", rough=0.85), materiale("vetro", "vetro", rough=0.12), materiale("lampadina", "giallo", rough=0.3, emis=0.55)
    c.box(asf, (0, 0, 0.4), (2.9, 0.9, 0.14))
    sag = [(0.3, 0.42), (1.48, 0.42), (1.5, 0.82), (1.42, 0.92), (1.05, 0.98), (0.88, 1.5), (0.36, 1.5), (0.3, 1.42)]
    c.aggiungi(*lastra(sag, 0, 1.1), pt)
    c.aggiungi(*lastra([(0.42, 0.98), (0.96, 0.98), (0.82, 1.4), (0.42, 1.4)], 0, 1.13), ve, contorno=False)
    c.aggiungi(*lastra([(0.3, 0.66), (1.5, 0.66), (1.5, 0.74), (0.3, 0.74)], 0, 1.12), cr, contorno=False)
    c.box(cr, (0.6, 0, 1.53), (0.62, 1.12, 0.06))
    c.box(asf, (1.5, 0, 0.5), (0.1, 1.14, 0.14))
    for y in (-0.42, 0.42):
        c.palla(gi, (1.49, y, 0.72), (0.05, 0.09, 0.09), 8, 5, contorno=False)
    c.box(le, (-0.6, 0, 0.52), (1.7, 1.1, 0.1))
    for y in (-0.53, 0.53):
        for z in (0.68, 0.86):
            c.box(le, (-0.6, y, z), (1.7, 0.05, 0.14))
        for x in (-1.4, -0.6, 0.2):
            c.box(materiale("legno_scuro", "#8F6239", rough=0.85), (x, y * 1.05, 0.75), (0.08, 0.05, 0.42), contorno=False)
    c.box(le, (-1.43, 0, 0.77), (0.05, 1.1, 0.32))
    for x in (-0.95, 0.95):
        for y in (-0.5, 0.5):
            c.cil(asf, (x, y, 0.3), 0.3, 0.2, R=Rx(90), seg=12)
            c.cil(cr, (x, y * 1.22, 0.3), 0.13, 0.02, R=Rx(90), seg=8, contorno=False)
    # il divano del cliente
    m = materiale("bigodini", "rosa", rough=0.6)
    c.box(m, (-0.62, 0, 0.82), (1.05, 0.55, 0.42))
    c.box(m, (-0.62, 0.22, 1.12), (1.05, 0.16, 0.42))
    for x in (-1.17, -0.07):
        c.cil(m, (x, 0, 1.03), 0.12, 0.58, R=Rx(90), seg=8)
    return c.contorna(0.022)


FINESTRA_SIGNORA = Vector((0.75, -0.72, 2.12))       # davanzale su cui si affaccia


def condominio():
    """Condominio abitato di 3 piani (largo 3,2, alto 6): persiane, balcone, panni stesi, una finestra aperta."""
    c = Costruttore()
    cr, cs = materiale("intonaco", "crema", rough=0.9), materiale("intonaco_scuro", "#DDD3B4", rough=0.9)
    pt, te, bu = materiale("persiana", "petrolio", rough=0.7), materiale("tegole", "mattone", rough=0.85), materiale("buio", "#34464E", rough=1.0)
    ve = materiale("vetro", "vetro", rough=0.12)
    L, P = 3.2, 1.3
    c.box(cr, (0, 0, 2.7), (L, P, 5.4))
    c.box(cs, (0, 0, 0.2), (L + 0.06, P + 0.06, 0.4))
    for z in (1.85, 3.6):
        c.box(cs, (0, 0, z), (L + 0.06, P + 0.06, 0.1))
    c.aggiungi(*lastra([(-L / 2 - 0.2, 5.38), (L / 2 + 0.2, 5.38), (L / 2 - 0.35, 5.95), (-L / 2 + 0.35, 5.95)], 0, P + 0.3), te)
    for i in range(9):
        c.box(materiale("mattone_scuro", "#A04531", rough=0.85), (-1.4 + 0.35 * i, -0.81, 5.65), (0.04, 0.02, 0.44), contorno=False)
    c.box(te, (0.95, 0, 6.1), (0.36, 0.36, 0.6))
    F = -P / 2
    for piano in range(3):
        z = 0.72 + 1.75 * piano
        for x in (-0.75, 0.75):
            if piano == 0 and x < 0:
                c.box(cs, (x, F, 0.72), (0.82, 0.08, 1.4), contorno=False)      # portone
                c.box(pt, (x, F - 0.03, 0.7), (0.64, 0.08, 1.3))
                c.palla(materiale("lampadina", "giallo", rough=0.3, emis=0.55), (x + 0.22, F - 0.08, 0.68), 0.035, 6, 4, contorno=False)
                continue
            aperta = piano == 1 and x > 0
            c.box(bu if aperta else ve, (x, F - 0.01, z + 0.36), (0.62, 0.04, 0.88), contorno=False)
            if not aperta:
                c.box(cr, (x, F - 0.035, z + 0.36), (0.05, 0.03, 0.88), contorno=False)
                c.box(cr, (x, F - 0.035, z + 0.42), (0.62, 0.03, 0.05), contorno=False)
            for s in (-1, 1):
                c.box(pt, (x + s * 0.46, F - 0.04, z + 0.36), (0.28, 0.06, 0.94))
                for k in range(4):
                    c.box(materiale("persiana_scura", "#1F565D", rough=0.8), (x + s * 0.46, F - 0.075, z + 0.06 + 0.2 * k), (0.2, 0.01, 0.05), contorno=False)
            c.box(cs, (x, F - 0.06, z - 0.12), (0.8, 0.16, 0.08))
    # filo dei panni fra le finestre del secondo e terzo piano
    zf, y = 3.98, F - 0.3
    for x in (-1.5, 1.5):
        c.asta(materiale("asfalto", "asfalto", rough=0.7), (x, F, zf), (x, y, zf), 0.025, 4)
    c.asta(materiale("asfalto", "asfalto", rough=0.7), (-1.5, y, zf), (1.5, y, zf), 0.014, 4, contorno=False)
    def panno(pts, col, x):
        c.aggiungi(*lastra(pts, 0, 0.03), materiale("panno_" + col, col, rough=0.9), M=T((x, y, zf - 0.02)))
    maglia = [(-0.13, -0.45), (0.13, -0.45), (0.13, -0.17), (0.24, -0.22), (0.28, -0.1), (0.12, 0.0), (-0.12, 0.0), (-0.28, -0.1), (-0.24, -0.22), (-0.13, -0.17)]
    calzoni = [(-0.15, 0), (0.15, 0), (0.17, -0.55), (0.04, -0.55), (0.0, -0.2), (-0.04, -0.55), (-0.17, -0.55)]
    panno(maglia, "vestaglia", -1.1)
    panno(calzoni, "acciaio", -0.55)
    panno([(-0.24, 0), (0.24, 0), (0.24, -0.6), (0.0, -0.56), (-0.24, -0.62)], "giallo", 0.02)
    panno(maglia, "rosa", 0.62)
    panno([(-0.07, 0), (0.07, 0), (0.08, -0.25), (0.18, -0.3), (0.16, -0.4), (-0.06, -0.38)], "mattone", 1.1)
    return c.contorna(0.02)


POSE_SIGNORA = ["tranquilla", "arrabbiata"]


def signora(posa="tranquilla"):
    """Signora a mezzo busto da mettere alla finestra (origine sul davanzale)."""
    c = Costruttore()
    ab, pe = materiale("abito_signora", "petrolio", rough=0.85), materiale("pelle", "pelle", rough=0.75)
    ca, ns = materiale("chioma", "#6B4A3A", rough=0.9), materiale("crepa", "crepa", rough=1.0)
    ar = posa == "arrabbiata"
    M = Rx(12 if ar else 0)
    c.aggiungi(*tornio([(0.0, 0.2), (0.2, 0.21), (0.32, 0.12)], 9), ab, M=M)
    Mt = M @ T((0, -0.01, 0.45)) @ Ry(0 if ar else 8)
    c.palla(ca, (0, 0.03, 0.03), (0.17, 0.16, 0.165), 8, 6, M=Mt)
    c.palla(ca, (0, 0.03, 0.2), 0.08, 7, 5, M=Mt)
    c.palla(pe, (0, -0.03, 0), (0.145, 0.14, 0.145), 8, 6, M=Mt)
    c.palla(materiale("guance", "#E58E78", rough=0.8), (0, -0.175, -0.01), 0.028, 6, 4, M=Mt)
    for s in (-1, 1):
        c.palla(ns, (s * 0.055, -0.16, 0.035), 0.02, 6, 4, M=Mt, contorno=False)
        c.box(ns, (s * 0.06, -0.165, 0.085), (0.08, 0.02, 0.022), R=Ry(s * (28 if ar else -8)), M=Mt, contorno=False)
    c.palla(materiale("bocca", "#7A2E2A", rough=0.8), (0, -0.15, -0.075), (0.05, 0.03, 0.045) if ar else (0.045, 0.03, 0.012), 7, 4, M=Mt, contorno=False)
    mani = ((-0.17, -0.14, 0.05), (0.32, -0.16, 0.62)) if ar else ((-0.16, -0.16, 0.05), (0.16, -0.16, 0.05))
    for s, m in zip((-1, 1), mani):
        sp = M @ Vector((s * 0.17, 0, 0.24))
        g, m = ik(sp, Vector(m), 0.2, 0.21, Vector((s, 0, -0.3)))
        c.aggiungi(*tubo([sp, g], [0.065, 0.055], 6), ab)
        c.aggiungi(*tubo([g, m], [0.045, 0.04], 6), pe)
        c.palla(pe, m, 0.055, 6, 4)
    # mattarello: nascosto dietro il davanzale finché è tranquilla
    q = T(mani[1]) @ (Ry(-30) if ar else T((0, 0.25, -0.25)) @ Ry(90) @ Sc(0.4, 0.4, 0.4))
    c.cil(materiale("legno", "legno", rough=0.85), (0, 0, 0.17), 0.05, 0.3, seg=7, M=q)
    c.cil(materiale("legno_scuro", "#8F6239", rough=0.85), (0, 0, 0.17), 0.022, 0.44, seg=6, M=q)
    return c.contorna(0.014)


POSE_PICCIONE = ["fermo", "volo_1", "volo_2", "volo_3", "volo_4"]


def piccione(posa="fermo"):
    """Piccione grigio verso +X, lungo circa 0,5: fermo o in volo (quattro battiti)."""
    c = Costruttore()
    gr, ch = materiale("piccione", "piccione", rough=0.7), materiale("piccione_chiaro", "#B4B9C0", rough=0.7)
    sc, ve = materiale("piccione_scuro", "#5C6169", rough=0.7), materiale("collo", "petrolio", rough=0.35)
    be, ns = materiale("becco", "arancio", rough=0.5), materiale("crepa", "crepa", rough=1.0)
    vola = posa != "fermo"
    M = T((0, 0, 0.16)) @ Ry(0 if vola else -22)
    c.palla(gr, (0, 0, 0.05), (0.2, 0.115, 0.115), 8, 6, M=M)
    c.aggiungi(*estrudi_z([(-0.36, -0.08), (-0.14, -0.045), (-0.14, 0.045), (-0.36, 0.08)], 0.025), sc, M=M @ T((0, 0, 0.05)))
    c.aggiungi(*tubo([(0.11, 0, 0.08), (0.17, 0, 0.17), (0.19, 0, 0.23)], [0.09, 0.07, 0.055], 8), ve, M=M)
    Mh = M @ T((0.2, 0, 0.27)) @ Ry(0 if vola else 22)
    c.palla(gr, (0, 0, 0), 0.07, 8, 5, M=Mh)
    c.cil(be, (0.09, 0, -0.012), 0.022, 0.07, r2=0.002, R=Ry(98), seg=5, M=Mh)
    for s in (-1, 1):
        c.palla(materiale("arancio", "arancio", rough=0.5), (0.028, s * 0.058, 0.015), 0.02, 6, 4, M=Mh, contorno=False)
        c.palla(ns, (0.032, s * 0.072, 0.016), 0.011, 6, 4, M=Mh, contorno=False)
    ang = {"fermo": -80, "volo_1": 58, "volo_2": 24, "volo_3": -38, "volo_4": -10}[posa]
    ala = [(0.12, 0.0), (0.12, 0.14), (0.05, 0.36), (-0.08, 0.42), (-0.14, 0.22), (-0.12, 0.0)]
    for s in (-1, 1):
        Ma = M @ T((0, s * (0.075 if vola else 0.1), 0.1)) @ Sc(1, s, 1) @ Rx(ang)
        k = Sc(1, 1, 1) if vola else Sc(1.25, 0.42, 1)
        c.aggiungi(*estrudi_z(ala, 0.022), ch, M=Ma @ k)
        punta = [(0.06, 0.33), (0.05, 0.36), (-0.08, 0.42), (-0.1, 0.35)]
        c.aggiungi(*estrudi_z(punta, 0.03), sc, M=Ma @ k @ T((0, 0.004, -0.004)), contorno=False)
        if vola:
            a, b = (-0.05, s * 0.04, 0.12), (-0.17, s * 0.045, 0.09)
        else:
            a, b = (0.02, s * 0.045, 0.1), (0.04, s * 0.05, 0.0)
        c.asta(be, a, b, 0.014, 4, contorno=False)
        c.box(be, (b[0] + (0.02 if not vola else -0.02), b[1], b[2] + 0.008), (0.08, 0.05, 0.014), contorno=False)
    return c.contorna(0.014)


# ---------------------------------------------------------------------------
# FONDALI: due strati in sagoma chiara (senza luce) e il cielo a tre bande
# ---------------------------------------------------------------------------
FONDALI = ["periferia", "porto", "luna-park", "fabbrica-di-gelati"]
FONDO_L = 24.0                          # larghezza di uno strato


def cielo():
    """Cielo a tre bande, largo 24 e alto 20, da #BFE0DC in alto a #F6E3B4 all'orizzonte."""
    c = Costruttore()
    for i, (z0, z1, col) in enumerate(((0, 5.2, "orizzonte"), (5.2, 10.5, "#DDE2C9"), (10.5, 20.0, "cielo"))):
        c.box(materiale_piatto("cielo_%d" % i, col), (0, 0, (z0 + z1) / 2), (FONDO_L, 0.05, z1 - z0), contorno=False)
    return c


def _strato(strato):
    """Costruttore + due funzioni per disegnare sagome piatte: poligono pieno e linea."""
    c = Costruttore()
    lon = strato == "lontano"
    pieno = materiale_piatto("fondo_" + strato, "#D9DBBB" if lon else "#BCC9AE")
    segno = materiale_piatto("fondo_segni_" + strato, "#E8E3C0" if lon else "#D0D8BC")

    def pol(pts, y=0.0, m=None):
        c.aggiungi(*lastra(pts, y, 0.04), m or pieno, contorno=False)

    def lin(a, b, w=0.12, y=0.0, m=None):
        d = Vector((b[0] - a[0], b[1] - a[1]))
        n = Vector((-d.y, d.x)).normalized() * w / 2
        pol([(a[0] - n.x, a[1] - n.y), (b[0] - n.x, b[1] - n.y), (b[0] + n.x, b[1] + n.y), (a[0] + n.x, a[1] + n.y)], y, m)

    def ret(x0, z0, x1, z1, y=0.0, m=None):
        pol([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, m)

    def finestre(x0, z0, nx, nz, px=0.7, pz=0.9, l=0.3, h=0.42):
        for i in range(nx):
            for j in range(nz):
                ret(x0 + i * px, z0 + j * pz, x0 + i * px + l, z0 + j * pz + h, -0.03, segno)
    return c, pol, lin, ret, finestre, segno


def fondale(zona="periferia", strato="vicino"):
    """Un modulo di sagoma largo 24 con la base a z = 0."""
    c, pol, lin, ret, finestre, segno = _strato(strato)
    H = FONDO_L / 2
    ret(-H, 0, H, 0.8)
    vic = strato == "vicino"
    if zona == "periferia":
        if vic:
            def traliccio(x, h):
                for s in (-1, 1):
                    lin((x + s * 0.8, 0), (x + s * 0.12, h), 0.12)
                for i in range(6):
                    k0, k1 = i / 6, (i + 1) / 6
                    w0, w1 = 0.8 - 0.68 * k0, 0.8 - 0.68 * k1
                    lin((x - w0, h * k0), (x + w1, h * k1), 0.07)
                    lin((x + w0, h * k0), (x - w1, h * k1), 0.07)
                for z, w in ((h * 0.74, 1.5), (h * 0.9, 1.1)):
                    pol([(x - w, z), (x + w, z), (x, z + 0.32)])
            traliccio(-5.4, 7.2)
            traliccio(5.6, 6.6)
            for z0, z1, dx in ((5.33, 4.88, 1.45), (6.48, 5.94, 1.05)):     # fili che pendono
                p = [(-5.4 + dx + (11.0 - 2 * dx) * i / 10, z0 + (z1 - z0) * i / 10 - 1.0 * (1 - ((i - 5) / 5) ** 2)) for i in range(11)]
                for a, b in zip(p, p[1:]):
                    lin(a, b, 0.05)
                lin((-H, z0 - 0.7), (-5.4 - dx, z0), 0.05)
                lin((5.6 + dx, z1), (H, z1 - 0.7), 0.05)
            for x, w, h in ((-10.5, 2.4, 2.3), (-2.2, 2.8, 1.9), (0.9, 2.2, 2.6), (8.8, 3.0, 2.2)):
                pol([(x, 0), (x + w, 0), (x + w, h), (x + w / 2, h + 0.7), (x, h)])
                finestre(x + 0.4, 1.0, int(w / 0.8), 1, 0.8)
        else:
            for x, w, h in ((-12, 2.6, 6.0), (-9.1, 2.2, 8.4), (-6.6, 3.2, 5.2), (-3.0, 2.2, 9.2), (-0.5, 3.0, 6.4), (2.8, 2.2, 8.0), (5.3, 3.2, 5.6), (8.8, 3.2, 7.4)):
                ret(x, 0, x + w, h)
                finestre(x + 0.35, 1.4, int((w - 0.3) / 0.7), int((h - 1.6) / 0.9))
                lin((x + w * 0.7, h), (x + w * 0.7, h + 0.9), 0.06)
                lin((x + w * 0.7 - 0.35, h + 0.65), (x + w * 0.7 + 0.35, h + 0.65), 0.05)
    elif zona == "porto":
        if vic:
            for x, s in ((-6.5, 1), (4.5, -1)):                             # gru a cavalletto
                for dx in (-1.1, 1.1):
                    lin((x + dx, 0), (x + dx * 0.8, 5.4), 0.24)
                lin((x - 1.1, 2.2), (x + 1.1, 2.2), 0.18)
                lin((x - 1.0, 2.2), (x + 0.9, 5.2), 0.1)
                ret(x - 1.3, 5.2, x + 1.3, 5.9)
                lin((x - s * 1.6, 5.6), (x + s * 4.6, 6.9), 0.24)
                lin((x, 5.8), (x, 7.8), 0.18)
                lin((x, 7.7), (x + s * 4.4, 6.9), 0.07)
                lin((x + s * 3.8, 6.7), (x + s * 3.8, 4.2), 0.06)
                ret(x + s * 3.8 - 0.3, 3.8, x + s * 3.8 + 0.3, 4.3)
            r = random.Random(3)
            for i in range(10):                                             # container
                for j in range(r.choice((1, 2, 2))):
                    ret(-11.8 + i * 2.4, 0.8 + j * 0.8, -11.8 + i * 2.4 + 2.2, 1.54 + j * 0.8)
                    for k in range(5):
                        ret(-11.6 + i * 2.4 + 0.4 * k, 0.9 + j * 0.8, -11.5 + i * 2.4 + 0.4 * k, 1.42 + j * 0.8, -0.03, segno)
        else:
            for x, k in ((-8.0, 1.0), (3.5, 1.25)):                         # navi
                pol([(x - 3.6 * k, 2.4 * k), (x - 3.0 * k, 0), (x + 3.0 * k, 0), (x + 4.0 * k, 2.6 * k), (x + 2.6 * k, 2.0 * k), (x - 1.0 * k, 2.0 * k)])
                ret(x - 2.8 * k, 2.0 * k, x - 0.6 * k, 3.6 * k)
                ret(x - 2.5 * k, 3.5 * k, x - 1.0 * k, 4.5 * k)
                pol([(x - 2.1 * k, 4.5 * k), (x - 1.3 * k, 4.5 * k), (x - 1.4 * k, 5.9 * k), (x - 2.0 * k, 5.9 * k)])
                lin((x + 1.8 * k, 2.0 * k), (x + 1.8 * k, 4.8 * k), 0.12)
                for i in range(3):
                    ret(x + (-2.5 + 0.6 * i) * k, 2.7 * k, x + (-2.2 + 0.6 * i) * k, 3.1 * k, -0.03, segno)
            lin((10.4, 0), (10.4, 6.0), 0.9)                                # faro
            pol([(9.7, 6.0), (11.1, 6.0), (10.4, 7.2)])
    elif zona == "luna-park":
        if vic:
            cx, cz, R = -3.6, 5.0, 3.7                                      # la ruota storta, con due cabine cadute
            for i in range(16):
                a, b = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
                for q in (R, R * 0.82):
                    lin((cx + q * math.cos(a), cz + q * 0.94 * math.sin(a)), (cx + q * math.cos(b), cz + q * 0.94 * math.sin(b)), 0.13)
            for i in range(8):
                a = math.pi * i / 4 + 0.2
                p = (cx + R * math.cos(a), cz + R * 0.94 * math.sin(a))
                lin((cx, cz), p, 0.09)
                if i not in (1, 6):
                    pol([(p[0] - 0.45, p[1] - 0.75), (p[0] + 0.45, p[1] - 0.75), (p[0] + 0.55, p[1] - 0.1), (p[0], p[1] + 0.12), (p[0] - 0.55, p[1] - 0.1)], -0.02)
            pol(cerchio(0.5, 10, cx, cz), -0.02)
            lin((cx, cz), (cx - 2.4, 0), 0.3)
            lin((cx, cz), (cx + 1.6, 0), 0.3)
            for x, w, h in ((4.2, 4.2, 3.6), (9.6, 3.2, 2.8)):              # tendoni
                pol([(x - w / 2, 0), (x + w / 2, 0), (x + w / 2, h * 0.5), (x, h), (x - w / 2, h * 0.5)])
                for k in (-0.3, 0.1):
                    pol([(x + k * w, 0.8), (x + (k + 0.18) * w, 0.8), (x + (k + 0.18) * w * 0.8, h * 0.5), (x + k * w * 0.8, h * 0.5)], -0.03, segno)
                lin((x, h), (x, h + 0.9), 0.07)
                pol([(x, h + 0.9), (x + 0.8, h + 0.65), (x, h + 0.4)])
        else:
            p = [(-12 + i * 0.5, 4.2 + 2.6 * math.sin(i * 0.36) * (0.55 + 0.45 * math.sin(i * 0.13 + 1))) for i in range(49)]
            for i, (a, b) in enumerate(zip(p, p[1:])):                      # montagne russe
                lin(a, b, 0.24)
                if i % 2 == 0:
                    lin((a[0], 0), a, 0.1)
                    if i + 2 < len(p):
                        lin((a[0], 0.4), (p[i + 2][0], p[i + 2][1] * 0.8), 0.06)
    else:
        if vic:
            # la fabbrica col tetto a sega e il cono di cemento gigante
            ret(-12, 0, -2.4, 3.2)
            for i in range(4):
                x = -12 + 2.4 * i
                pol([(x, 3.2), (x + 2.4, 3.2), (x + 2.4, 4.3)])
            finestre(-11.4, 1.5, 7, 1, 1.25, 0.9, 0.7, 0.9)
            for x, h in ((-9.8, 7.2), (-7.4, 6.3)):
                pol([(x - 0.42, 3), (x + 0.42, 3), (x + 0.3, h), (x - 0.3, h)])
                ret(x - 0.4, h - 0.3, x + 0.4, h)
            x = 4.4
            pol([(x - 1.7, 4.4), (x - 0.35, 0), (x + 0.35, 0), (x + 1.7, 4.4)])
            for k in range(-2, 3):
                lin((x + k * 0.55, 4.3), (x + k * 0.1 + 0.35, 1.0 + 0.4 * abs(k)), 0.06, -0.03, segno)
                lin((x + k * 0.55, 4.3), (x + k * 0.1 - 0.35, 1.0 + 0.4 * abs(k)), 0.06, -0.03, segno)
            ret(x - 1.95, 4.2, x + 1.95, 4.7, -0.01)
            for dx, z, R in ((-0.85, 5.4, 1.1), (0.85, 5.4, 1.1), (0, 6.6, 1.15)):
                pol(cerchio(R, 14, x + dx, z), 0.01)
                pol([(q[0], q[1]) for q in cerchio(R * 0.3, 8, x + dx - 0.35, z + 0.4)], -0.03, segno)
            pol(cerchio(0.3, 8, x, 7.95))
            ret(7.6, 0, 12, 2.6)
            finestre(8.1, 1.3, 3, 1, 1.2, 0.9, 0.7, 0.8)
            for dx in (-1.5, 1.5):
                lin((x + dx * 1.3, 0), (x + dx * 0.55, 3.2), 0.16)
        else:
            for x, k in ((-7.5, 1.15), (0.2, 0.9), (8.6, 1.2)):             # ghiaccioli e coni in lontananza
                if x == 0.2:
                    pol([(x - 1.2, 3.4), (x - 0.2, 0), (x + 0.2, 0), (x + 1.2, 3.4)])
                    pol(cerchio(1.35, 14, x, 4.2))
                    pol(cerchio(0.95, 12, x, 5.6))
                else:
                    ret(x - 0.25 * k, 0, x + 0.25 * k, 2.4 * k)
                    pol([(x - 1.2 * k, 2.0 * k), (x + 1.2 * k, 2.0 * k)] + [(x + 1.2 * k * math.cos(rad(a)), 5.2 * k + 1.2 * k * math.sin(rad(a))) for a in range(0, 181, 20)])
                    for dx in (-0.5, 0.3):
                        ret(x + dx * k, 2.8 * k, x + (dx + 0.2) * k, 5.4 * k, -0.03, segno)
            for x, w, h in ((-12, 2.6, 2.6), (-4.8, 3.4, 2.2), (3.0, 3.6, 2.4)):
                ret(x, 0, x + w, h)
    return c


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
    sc.cycles.seed = 1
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
# PRODOTTI DA RACCOGLIERE (0,5-0,7 m, colori saturi, contorno scuro)


def luci_cantiere(sole=SOLE, forza=3.7):
    """Luce dura di primo pomeriggio da destra; le ombre restano petrolio grazie al cielo freddo."""
    mondo(bpy.context.scene, "#8FB6BA", 0.72)
    luce("sole", forza, "#FFEBC8", direzione=sole, ang=1.0)
    luce("cielo", 0.9, "#E4F0EC", direzione=(0.35, 0.9, -0.2), ang=40)


def lume_cabina(x, y):
    """Lucina calda davanti alla cabina: il tetto fa ombra e la faccia di Berta deve leggersi."""
    ld = bpy.data.lights.new("lume_cabina", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 42, lineare("#FFF1D6")[:3], 0.25
    ob = bpy.data.objects.new("lume_cabina", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x + 0.5, y - 1.75, GRU_CABINA.z + 1.25)
    return ob


# ---------------------------------------------------------------------------
# Catalogo: tutti i modelli, con le pose (shape key) e gli stati (nodi affiancati)
# ---------------------------------------------------------------------------
CON_SHAPE_KEY = {"berta", "bassotto", "signora", "piccione", "getto-acqua", "polvere-tonda", "polvere-bassa", "polvere-alta"}


def costruisci_tutto():
    """{nome: {stato o posa: Costruttore}}. L'origine è alla base (z minima = 0, contorno escluso)."""
    m = {
        "berta": {p: berta(p) for p in POSE_BERTA},
        "gru-base": {"base": gru_base()}, "gru-cabina": {"cabina": gru_cabina()}, "gru-torre": {"torre": gru_torre()},
        "gru-braccio": {"braccio": gru_braccio()}, "gru-carrello": {"carrello": gru_carrello()},
        "catena-maglia": {"maglia": catena_maglia()},
        "bassotto": {p: bassotto(p) for p in POSE_BASSOTTO},
        "cuccia": {s: cuccia(s) for s in STATI_CUCCIA},
        "pianoforte": {"intero": pianoforte(), "schiacciato": pianoforte(True)},
        "nano": {"intero": nano(), "schiacciato": nano(True)},
        "statua": {"intera": statua(), "schiacciata": statua(True)},
        "serbatoio": {s: serbatoio(s) for s in ("intero", "bucato", "spezzato")},
        "ciminiera": {s: ciminiera(s) for s in STATI_CIMINIERA},
        "insegna": {s: insegna(s) for s in STATI_INSEGNA},
        "silo": {s: silo(s) for s in STATI},
        "getto-acqua": {"getto_%d" % t: getto(t) for t in (1, 2, 3)},
        "scintille": {"scintilla_%d" % (t + 1): scintilla(t) for t in range(3)},
        "terreno": {"terreno": terreno()}, "erbaccia": {"erbaccia": erbaccia()}, "cono": {"cono": cono()},
        "recinzione": {"recinzione": recinzione()}, "cartello": {"cartello": cartello()},
        "camioncino": {"camioncino": camioncino()}, "condominio": {"condominio": condominio()},
        "signora": {p: signora(p) for p in POSE_SIGNORA},
        "piccione": {p: piccione(p) for p in POSE_PICCIONE},
        "cielo": {"cielo": cielo()},
    }
    for t in PALLE:
        m["palla-" + t] = {t: palla(t)}
    for t in MATERIALI:
        m["blocco-" + t] = {s: blocco(t, s) for s in STATI}
        m["detriti-" + t] = {"coccio_%d" % (i + 1): coccio(t, i) for i in range(6)}
    for i, n in enumerate(("tonda", "bassa", "alta")):
        m["polvere-" + n] = {"fotogramma_%d" % t: polvere(i, t) for t in range(1, POLVERE_FOTOGRAMMI + 1)}
    for z in FONDALI:
        m["fondale-" + z] = {s: fondale(z, s) for s in ("vicino", "lontano")}
    # origine alla base: per le pose vale la traslazione della prima, così non saltano fra loro
    for nome, stati in m.items():
        if nome in ("terreno", "erbaccia", "gru-braccio", "gru-carrello", "getto-acqua", "signora"):
            continue            # origine già scelta: piano di calpestio, rotaia, gancio, buco, davanzale
        z0 = None
        for c in stati.values():
            if z0 is None or nome not in CON_SHAPE_KEY:
                z0 = zmin_visibile(c)
            c.appoggia(z0)
    return m


def zmin_visibile(c):
    """Quota più bassa delle facce che non sono contorno."""
    return min(c.v[i][2] for fa, mi in zip(c.f, c.m) if not c.mats[mi].name.startswith("contorno_") for i in fa)


class Banco:
    """Mette in scena i modelli del catalogo creando ogni mesh una volta sola."""
    def __init__(self, modelli):
        self.modelli, self.fatte = modelli, {}

    def metti(self, nome, stato=None, M=Matrix.Identity(4)):
        stato = stato or next(iter(self.modelli[nome]))
        k = (nome, stato)
        if k not in self.fatte:
            self.fatte[k] = self.modelli[nome][stato].mesh("%s_%s" % k)
        return oggetto(self.fatte[k], M)

    def limiti(self, nome, stato=None):
        stato = stato or next(iter(self.modelli[nome]))
        return self.modelli[nome][stato].limiti()


def monta_gru(b, x, y, posa="guida", giro_cabina=0.0, sezioni=10, x_carrello=3.0):
    """Gru completa con Berta. Restituisce il punto in cui si aggancia la catena."""
    G = T((x, y, 0))
    b.metti("gru-base", M=G)
    C = G @ T(GRU_CABINA) @ Rz(giro_cabina)
    b.metti("gru-cabina", M=C)
    b.metti("berta", posa, C @ T(BERTA_IN_CABINA) @ Rz(24))
    for i in range(sezioni):
        b.metti("gru-torre", M=G @ T(GRU_TORRE + Vector((0, 0, i))))
    zb = GRU_TORRE.z + sezioni
    B = G @ T((GRU_TORRE.x, GRU_TORRE.y, zb))
    b.metti("gru-braccio", M=B)
    b.metti("gru-carrello", M=B @ T((x_carrello, 0, -CARRELLO_ALTO)))
    return B @ Vector((x_carrello, 0, -CARRELLO_ALTO))


def appendi_palla(b, gancio, lungh, angolo, tipo="acciaio"):
    """Palla in fondo alla catena, inclinata di angolo gradi verso +X. Restituisce il centro della palla."""
    k = 0.8 / 1.2 if tipo == "riserva" else 1.0
    M = T(gancio) @ Ry(-angolo)
    oggetto(catena(lungh - PALLA_OCCHIELLO * k).mesh("catena"), M)
    b.metti("palla-" + tipo, M=M @ T((0, 0, -lungh - R_PALLA * k)))
    return M @ Vector((0, 0, -lungh))


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli su uno scaffale, visti come nel gioco (di lato, da 10° più in alto)
# ---------------------------------------------------------------------------
LARGO_VETRINA = 36.0


def file_vetrina():
    """Le file dall'alto in basso: [(nome, stato, giro, scala)]."""
    return [
        [("berta", p, 12, 2.25) for p in POSE_BERTA] + [("signora", p, 0, 2.6) for p in POSE_SIGNORA]
        + [("gru-cabina", None, 0, 1.45), ("gru-base", None, 0, 1.3), ("gru-carrello", None, 0, 1.4), ("gru-torre", None, 0, 1.4), ("catena-maglia", None, 25, 2.2)],
        [("palla-" + t, None, 0, 1.65) for t in PALLE] + [("polvere-tonda", "fotogramma_%d" % t, 0, 1.25) for t in (1, 3, 5)]
        + [("polvere-bassa", "fotogramma_4", 0, 1.1), ("polvere-alta", "fotogramma_4", 0, 1.1), ("getto-acqua", None, 0, 1.4), ("scintille", "scintilla_2", 0, 1.5)],
        [("blocco-" + t, s, 0, 1.4) for t in MATERIALI[:5] for s in STATI] + [("blocco-trave", s, 0, 0.95) for s in STATI],
        [("serbatoio", s, 0, 1.4) for s in ("intero", "bucato", "spezzato")] + [("ciminiera", s, 0, 1.5) for s in STATI_CIMINIERA]
        + [("insegna", s, 0, 1.3) for s in STATI_INSEGNA] + [("silo", s, 0, 1.05) for s in STATI],
        [("cuccia", s, 0, 1.65) for s in STATI_CUCCIA] + [("pianoforte", "intero", 14, 1.65), ("pianoforte", "schiacciato", 0, 1.65), ("nano", "intero", 0, 1.75),
         ("nano", "schiacciato", 0, 1.75), ("statua", "intera", 0, 1.65), ("statua", "schiacciata", 0, 1.65)]
        + [("bassotto", p, 0, 1.6) for p in ("corsa_1", "corsa_3", "seduto")] + [("piccione", p, 0, 2.0) for p in ("fermo", "volo_1", "volo_3")],
        [("detriti-" + t, "coccio_%d" % i, 0, 1.9) for t in MATERIALI for i in range(1, 7)],
    ]


def render_modelli(modelli):
    sc = svuota_scena()
    b = Banco(modelli)
    W = LARGO_VETRINA
    muro, ripiano = Costruttore(), Costruttore()
    m_mur, m_rip = materiale("vetrina_muro", "#CDD5D2", rough=1.0), materiale("vetrina_ripiano", "#AEB9B8", rough=0.95)
    z = 0.0
    ripiano.box(m_rip, (0, 0, -3.0), (W + 4, 3.4, 5.9), contorno=False)          # zoccolo
    for pezzi in reversed(file_vetrina()):
        lim = [b.limiti(n, st) for n, st, _, _ in pezzi]
        larg = [p[3] * (l[0][1] - l[0][0]) for p, l in zip(pezzi, lim)]
        spazio = (W - 1.4 - sum(larg)) / max(len(pezzi) - 1, 1)
        print("fila %-14s spazio fra i pezzi %.2f" % (pezzi[0][0], spazio))
        x, h = -W / 2 + 0.7, 0
        for (n, st, giro, k), l, w in zip(pezzi, lim, larg):
            su = -k * l[2][0] if n in ("getto-acqua", "gru-carrello") else 0
            su += 0.4 if n in ("scintille", "getto-acqua") else 0
            b.metti(n, st, T((x - k * l[0][0], 0, z + su)) @ Rz(giro) @ Sc(k, k, k))
            h = max(h, k * l[2][1] + su)
            x += w + spazio
        ripiano.box(m_rip, (0, 0, z - 0.1), (W + 4, 3.4, 0.2), contorno=False)
        z += h + 0.95
    # in cima: la gru montata, le cose del cantiere e i quattro fondali incorniciati col loro cielo
    k, base = 1.0, z
    ripiano.box(m_rip, (0, 0, base - 0.1), (W + 4, 3.4, 0.2), contorno=False)
    prima = set(bpy.data.objects)
    g = monta_gru(b, 0, 0, "esulta", sezioni=10, x_carrello=4.6)
    appendi_palla(b, g, 4.4, 16)
    b.metti("condominio", M=T((9.6, 0, 0)))
    b.metti("signora", "arrabbiata", T((9.6, 0, 0)) @ T(FINESTRA_SIGNORA))
    for n, x, y in (("cono", 12.0, -0.6), ("recinzione", 15.0, 0.2), ("erbaccia", 17.4, -0.4), ("cartello", 19.0, 0), ("camioncino", 22.2, -0.2),
                    ("cono", 24.2, -0.4)):
        b.metti(n, M=T((x, y, 0)))
    b.metti("terreno", M=T((27.2, 0.0, 1.05)))
    for ob in set(bpy.data.objects) - prima:
        ob.matrix_world = T((-W / 2 + 2.3, 0, base)) @ Sc(k, k, k) @ ob.matrix_world
    q = 0.44
    for i, zona in enumerate(FONDALI):
        F = T((1.05 + 11.0 * (i % 2), 0.9, base + 9.3 - 5.15 * (i // 2))) @ Sc(q, q, q)
        oggetto(_ritaglia(modelli["cielo"]["cielo"], 11.2).mesh("cielo_" + zona), F @ T((0, 0.6, 0))).visible_shadow = False
        b.metti("fondale-" + zona, "lontano", F @ T((0, 0.3, 0))).visible_shadow = False
        b.metti("fondale-" + zona, "vicino", F).visible_shadow = False
    alto = base + 14.5
    muro.box(m_mur, (0, 1.8, alto / 2), (W * 3, 0.2, alto * 3), contorno=False)
    oggetto(muro.mesh("muro"))
    oggetto(ripiano.mesh("ripiani")).visible_shadow = False      # i ripiani non fanno ombra sui pezzi sotto
    luci_cantiere((-0.5, 0.8, -0.45), 3.0)
    zc = alto / 2 - 0.2
    orto = max(W, (alto + 0.9) * math.cos(rad(ELEVAZIONE)) + 0.6)
    print("vetrina: larga %.1f, alta %.1f, inquadratura %.1f" % (W, alto, orto))
    camera(sc, (0, -80 * math.cos(rad(ELEVAZIONE)), zc + 80 * math.sin(rad(ELEVAZIONE))), (0, 0, zc), orto=orto)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


def _ritaglia(c, h):
    """Taglia un modello alla quota h (per il cielo delle cornici)."""
    return _taglia(c, (0, 0, h), (0, 0, 1), c.mats[-1], conta=False)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale, come sul telefono
# ---------------------------------------------------------------------------
def render_scena(modelli):
    sc = svuota_scena()
    b = Banco(modelli)
    m = b.metti
    # fondo: cielo a bande e periferia in due strati
    m("cielo", M=T((0, 16, -5.5)))
    m("fondale-periferia", "lontano", T((1.0, 14, -1.5)))
    m("fondale-periferia", "vicino", T((-1.2, 12, -1.3)))
    for x in (-4, 0, 4):
        m("recinzione", M=T((x + 0.6, 2.0, 0)))
        m("terreno", M=T((x, 1.5, 0)))
        m("terreno", M=T((x, -1.5, 0)))
    # sottosuolo: la fascia bassa dove il gioco mette il cruscotto
    s = Costruttore()
    s.box(materiale("sottosuolo", "#8C6A40", rough=1.0), (0, 0, -3.5), (14, 6, 5.0), contorno=False)
    r = random.Random(9)
    for i in range(16):
        v, f = ico(1, 1.0)
        s.aggiungi(v, f, (materiale("sasso_a", "#A07C4E", rough=1.0), materiale("sasso_b", "#7A5B36", rough=1.0))[i % 2],
                   M=T((-5.5 + 0.75 * i, -3.0, r.uniform(-3.4, -1.3))) @ Sc(r.uniform(0.1, 0.26), 0.05, r.uniform(0.07, 0.16)), contorno=False)
    oggetto(s.mesh("sottosuolo"))
    # la gru a sinistra con Berta che esulta, la palla che entra nel muro
    gancio = monta_gru(b, -3.75, -GRU_TORRE.y, "esulta", sezioni=11, x_carrello=2.05)
    lume_cabina(-3.75, -GRU_TORRE.y)
    lungh, ang = 6.75, 27.0
    P = appendi_palla(b, gancio, lungh, ang)
    # l'arco tratteggiato della prossima oscillazione, rosso vicino alla cabina
    arco = Costruttore()
    bianco, rosso = materiale_piatto("arco", "#FFFFFF"), materiale_piatto("arco_rosso", "#D8362B")
    for i in range(18):
        a = ang - 8.5 - i * 3.0
        d = Vector((math.sin(rad(a)), 0, -math.cos(rad(a)))) * lungh + gancio
        arco.box(rosso if a < -11 else bianco, (d.x, -0.75, d.z), (0.2, 0.02, 0.085), R=Ry(-a), contorno=False)
    ob = oggetto(arco.mesh("arco"))
    ob.visible_shadow = False
    # l'edificio: 4 colonne da x = 0.9, righe da z = 0
    X = [1.45, 2.45, 3.45, 4.45]
    muro = {
        0: [("mattone", "intero"), None, None, ("cemento", "intero")],
        1: [("mattone", "intero"), "trave", None, None],
        2: [("legno", "intero"), ("vetro", "intero"), ("vetro", "intero"), ("mattone", "intero")],
        3: [("mattone", "crepato"), ("vetro", "crepato"), ("mattone", "intero"), ("lamiera", "intero")],
        4: [("mattone", "crepato"), ("legno", "crepato"), ("vetro", "intero"), ("lamiera", "intero")],
        5: [None, ("mattone", "spezzato"), ("mattone", "crepato"), ("cemento", "intero")],
        6: [None, ("cemento", "crepato"), ("vetro", "crepato"), ("mattone", "intero")],
        7: [None, None, ("mattone", "intero"), ("legno", "intero")],
    }
    for z, riga in muro.items():
        for x, q in zip(X, riga):
            if q == "trave":
                m("blocco-trave", "intero", T((3.45, 0, z)))
            elif q:
                m("blocco-" + q[0], q[1], T((x, 0, z)))
    # il pezzo di muro che vola via sopra la palla e l'insegna che cade come una mannaia
    m("blocco-mattone", "crepato", T((1.0, 0.75, 7.0)) @ Ry(-24))
    m("blocco-legno", "crepato", T((2.35, 0.0, 7.1)) @ Ry(-7))
    m("insegna", "pendente", T((3.75, -0.62, 4.45)) @ Sc(0.85, 0.85, 0.85))
    m("serbatoio", "bucato", T((3.6, 0, 8.0)))
    m("getto-acqua", "getto_2", T((3.3, -0.45, 9.0)) @ Rz(180) @ Sc(0.85, 0.85, 0.85))
    m("piccione", "fermo", T((4.55, -0.1, 8.0)) @ Rz(200) @ Sc(1.25, 1.25, 1.25))
    # da salvare: il pianoforte sotto la trave, il nano, la cuccia vuota col bassotto che scappa
    m("pianoforte", "intero", T((2.45, -0.15, 0)) @ Sc(0.84, 0.84, 0.84))
    m("nano", "intero", T((3.35, -0.3, 0)) @ Sc(0.85, 0.82, 0.82))
    m("cuccia", "vuota", T((0.3, -0.3, 0)))
    m("bassotto", "corsa_3", T((-1.2, -1.1, 0.02)) @ Rz(180) @ Sc(1.05, 1.05, 1.05))
    m("cartello", M=T((4.68, -2.35, 0)) @ Sc(0.8, 0.8, 0.8))
    m("cono", M=T((-0.2, -2.45, 0)))
    m("cono", M=T((1.45, -2.4, 0)))
    m("erbaccia", M=T((0.9, -2.5, 0)))
    m("erbaccia", M=T((-5.0, -2.6, 0)))
    # l'urto: scintille, polvere e cocci che schizzano verso la gru
    m("scintille", "scintilla_3", T((P.x + 0.5, 0.35, P.z + 0.2)) @ Sc(1.7, 1.7, 1.7)).visible_shadow = False
    for n, t, x, y, z, k in (("tonda", 3, 1.0, 1.3, 5.0, 1.3), ("bassa", 3, 0.6, 1.5, 4.6, 1.1), ("alta", 3, 1.6, 1.3, 6.0, 1.1), ("bassa", 4, 0.6, 1.2, 0.0, 0.9), ("bassa", 5, 3.4, 1.2, 7.9, 0.9)):
        m("polvere-" + n, "fotogramma_%d" % t, T((x, y, z)) @ Sc(k, k, k)).visible_shadow = False
    volo = [("mattone", 1, -0.05, 6.55, 1.5), ("mattone", 2, 0.35, 7.35, 1.3), ("mattone", 3, -0.3, 4.55, 1.3), ("mattone", 5, 0.25, 3.6, 1.3),
            ("mattone", 6, -0.75, 5.9, 1.2), ("mattone", 4, 0.45, 2.3, 1.2), ("vetro", 1, 0.5, 4.4, 1.3), ("vetro", 4, -0.6, 3.5, 1.3),
            ("legno", 2, 0.75, 7.9, 1.3), ("legno", 3, -0.25, 2.9, 1.2), ("cemento", 1, 1.35, 8.1, 1.2), ("mattone", 1, 0.55, 1.55, 1.3)]
    for i, (t, n, x, z, k) in enumerate(volo):
        m("detriti-" + t, "coccio_%d" % n, T((x, -0.5, z)) @ Ry(i * 47) @ Sc(k, k, k))
    for i, (t, n, x, y) in enumerate((("mattone", 2, 0.75, -1.3), ("mattone", 4, -0.5, -1.7), ("vetro", 3, 1.6, -1.5))):
        m("detriti-" + t, "coccio_%d" % n, T((x, y, 0.02)) @ Sc(1.2, 1.2, 1.2))
    # due piccioni che se la battono
    m("piccione", "volo_1", T((-1.7, -0.3, 9.0)) @ Rz(180) @ Ry(-15) @ Sc(1.5, 1.5, 1.5))
    m("piccione", "volo_3", T((-0.6, -0.3, 9.9)) @ Rz(170) @ Ry(-20) @ Sc(1.5, 1.5, 1.5))
    luci_cantiere()
    # telecamera di lato, ortografica, rialzata di 10°: 11 unità in larghezza
    alt = 11.0 * 1280 / 720
    zc = alt / 2 - 3.75
    e = rad(ELEVAZIONE)
    camera(sc, (0, -40 * math.cos(e), zc + 40 * math.sin(e)), (0, 0, zc), orto=alt)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def con_shape_key(nome, pose):
    """Oggetto con le pose come shape key (stessa topologia della prima, che fa da base)."""
    nomi = list(pose)
    base = pose[nomi[0]]
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    ob.shape_key_add(name=nomi[0], from_mix=False)
    for np in nomi[1:]:
        cp = pose[np]
        assert len(cp.v) == len(base.v), (nome, np)
        k = ob.shape_key_add(name=np, from_mix=False)
        for i, p in enumerate(cp.v):
            k.data[i].co = Vector(p)
    return ob


def esporta(nome, stati):
    """Un .glb per modello: shape key per le pose, nodi affiancati per gli stati."""
    pulisci_oggetti()
    if nome in CON_SHAPE_KEY:
        con_shape_key(nome, stati)
    else:
        x = 0.0
        for i, (st, c) in enumerate(stati.items()):
            l = c.limiti()
            if nome.startswith("fondale-"):
                pos = T((0, 0.5 * i, 0))                 # i due strati stanno uno dietro l'altro
            else:
                x = 0.0 if i == 0 else x - l[0][0] + 0.25
                pos = T((x, 0, 0))
                x += l[0][1]
            oggetto(c.mesh(nome + ("" if len(stati) == 1 else "_" + st), per_glb=True), pos)
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", use_selection=True,
                              export_apply=nome not in CON_SHAPE_KEY, export_yup=True, export_animations=False,
                              export_morph=True, export_morph_normal=False, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    modelli = costruisci_tutto()
    if SOLO in (None, "modelli"):
        render_modelli(modelli)
    if SOLO in (None, "scena"):
        render_scena(modelli)
    if SOLO_RENDER:
        return
    report = {n: esporta(n, st) for n, st in modelli.items()}
    print("MODELLI:", len(report), "- il più pesante:", max(report.items(), key=lambda q: q[1]))


if __name__ == "__main__":
    main()
