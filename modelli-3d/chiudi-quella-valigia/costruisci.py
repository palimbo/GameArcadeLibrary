"""
Chiudi Quella Valigia! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|<nome del modello>   # un render solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il letto è il piano XY: +X è la destra dello schermo, +Y l'alto dello schermo, +Z l'altezza.
La camera del gioco guarda dall'alto a 60° (vedi DIR_CAMERA). Origine alla base, al centro della pianta.
- Bagagli: distesi sul letto, col manico verso -Y; il coperchio si alza dal lato +Y (il contrabbasso da -X).
- Roba che spunta e musi del cane: distesi nel piano XY; la parte che esce guarda verso +Y,
  così nel canvas basta ruotare lo sprite verso l'esterno del bordo.
- Persone, taxi, lampadario, fondale, partenze: in piedi, davanti verso -Y (per gli sprite si usa
  una camera quasi frontale, oppure li si inclina all'indietro come fa render_scena).

Per il passo degli sprite:
    bagaglio(nome, "chiuso"|"aperto")   -> Costruttore       BAGAGLI          -> misure e colori
    percorso_cerniera(nome)             -> punti (x, y, z, nx, ny) lungo cui corre la cerniera
    persona(nome, posa)                 -> famiglia e tassista   POSE_PERSONE  -> le pose
    ROBA[nome]()                        -> i dodici oggetti      cane(posa)    -> POSE_CANE
    MODELLI[nome]()                     -> ogni modello esportato, pose comprese
Stile: facce piatte, palette «Partenza delle sette», contorno inchiostro sottile (Solidify a
normali invertite). Il rosso vivo c'è solo sulle cuciture che stanno per cedere.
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
SOLO_RENDER = "--solo-render" in sys.argv
SOLO = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]

CAMPIONI = 16 if PROVA else 40
rad = math.radians
DIR_CAMERA = Vector((0, -math.cos(rad(60)), math.sin(rad(60))))     # dal letto verso la camera

# Palette «Partenza delle sette»
COL = {
    "acqua": "#A9DDD3", "turchese": "#2BB5AE", "corallo": "#F2705A", "giallo": "#FFC94D", "rosa": "#F7A8B8",
    "crema": "#FFF6E5", "blu": "#2F4C7A", "cuoio": "#A8643C", "ottone": "#D9A441", "bosco": "#3F8F6B",
    "ombra": "#2B3440", "allarme": "#E02D3C",
    # derivati
    "corallo_scuro": "#D4543F", "rosa_scuro": "#E07F95", "cuoio_scuro": "#7E4629", "bosco_scuro": "#2F7053",
    "blu_scuro": "#223858", "blu_chiaro": "#5B7DB3", "turchese_scuro": "#1E8E89", "acqua_2": "#9DD4C9", "acqua_3": "#B6E4DB",
    "crema_2": "#F0DFC0", "arancio": "#F58B3C", "salame": "#8E3B46", "salame_chiaro": "#A8505A", "orso": "#B9825A", "orso_chiaro": "#E3BE94",
    "bassotto": "#9A5B34", "bassotto_scuro": "#6F3D22", "bassotto_chiaro": "#C98A55", "capelli_n": "#C9CED1", "codini": "#6B4433",
    "paglia": "#E8C66B", "pelle_n": "#F3C7A2", "pelle_p": "#E0A578", "pelle_b": "#EDB88C", "pelle_t": "#C98B60",
    "bianco": "#FFFDF7", "menta": "#CFEBDD", "nero": "#2B3440", "ambra": "#F2A93B", "bocca": "#7A2B38", "lingua": "#F08A94",
    "vetro": "#8FD3E8", "legno": "#C98B52", "grigio": "#8D99A6", "fessura": "#3A2B35", "filo": "#DDBE8E",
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
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        for fa in facce:
            self.f.append([o + i for i in fa])
            self.m.append(mi)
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
    """Sfera a spicchi con i poli su z. Fatta a mano: quella di bmesh numera i vertici in un ordine
    che cambia da una chiamata all'altra, e le pose devono avere la stessa topologia."""
    prof = [(-r, 0)] + [(-r * math.cos(math.pi * k / anelli), r * math.sin(math.pi * k / anelli)) for k in range(1, anelli)] + [(r, 0)]
    return tornio(prof, seg, sfasa=0.0)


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
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
SPESS = 0.011          # spessore del contorno scuro
I4 = Matrix.Identity(4)


def mat(nome, rough=0.7, metal=0.0):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=rough, metal=metal)


_BLOCCHI = [0]


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo con gli spigoli smussati, centrato nell'origine. Le misure variano di qualche
    decimo di millimetro da un blocco all'altro: due facce sullo stesso piano verrebbero nere."""
    _BLOCCHI[0] = (_BLOCCHI[0] + 1) % 11
    d = 0.0003 * _BLOCCHI[0]
    sx, sy, sz = sx - d, sy - d, sz - d
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    return da_bm(bm)


def lastra(poli, z0, z1):
    """Estrude in altezza un poligono (x, y) in senso antiorario."""
    n = len(poli)
    v = [(x, y, z0) for x, y in poli] + [(x, y, z1) for x, y in poli]
    f = [list(reversed(range(n))), list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return v, f


def rientro(poli, d):
    """Poligono antiorario spostato verso l'interno di d lungo le normali dei vertici."""
    n, out = len(poli), []
    for i in range(n):
        a, b, q = Vector(poli[i - 1]), Vector(poli[i]), Vector(poli[(i + 1) % n])
        u, w = (b - a).normalized(), (q - b).normalized()
        m = Vector((-(u.y + w.y), u.x + w.x))
        m = m.normalized() if m.length > 1e-6 else Vector((-u.y, u.x))
        k = d / max(m.dot(Vector((-u.y, u.x))), 0.55)
        out.append(tuple(b + m * k))
    return out


def pila(anelli):
    """Solido fatto di anelli sovrapposti [(poligono, z)] con lo stesso numero di punti."""
    n = len(anelli[0][0])
    v = [(x, y, z) for p, z in anelli for x, y in p]
    f = [list(reversed(range(n)))]
    for a in range(len(anelli) - 1):
        f += [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for i in range(n)]
    f.append([(len(anelli) - 1) * n + i for i in range(n)])
    return v, f


def cuscino(poli, h, b=0.02):
    """Sagoma gonfia: contorno rientrato sotto e sopra, pieno a metà altezza."""
    r = rientro(poli, b)
    return pila([(r, 0), (poli, h * 0.35), (poli, h * 0.65), (r, h)])


def cerchio(r, n, cx=0.0, cy=0.0, a0=0.0, a1=360.0, ry=None):
    """Punti di un cerchio, di un'ellisse (ry) o di un arco (estremi compresi)."""
    k = n if abs(a1 - a0) >= 359.9 else n - 1
    ry = r if ry is None else ry
    return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / k)), cy + ry * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


def rettangolo(w, h, r, k=4, cx=0.0, cy=0.0):
    """Rettangolo con gli angoli arrotondati, antiorario da in basso a destra."""
    out = []
    for sx, sy, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        out += cerchio(r, k, cx + sx * (w / 2 - r), cy + sy * (h / 2 - r), a, a + 90)
    return out


def specchia(destra):
    """Chiude una mezza sagoma: punti di destra dal basso (x=0) all'alto (x=0)."""
    return destra + [(-x, y) for x, y in reversed(destra) if x > 1e-6]


def curva(pti, n, chiusa=False):
    """Catmull-Rom campionata in n punti (per tratto uguale), 2D o 3D."""
    pp = [Vector(p) for p in pti]
    m = len(pp)
    tr = m if chiusa else m - 1
    out = []
    for j in range(n):
        t = j * tr / (n if chiusa else n - 1)
        i = min(int(t), tr - 1)
        u = t - i
        if chiusa:
            a, b, c, d = (pp[(i + k) % m] for k in (-1, 0, 1, 2))
        else:
            a, b, c, d = pp[max(i - 1, 0)], pp[i], pp[i + 1], pp[min(i + 2, m - 1)]
        out.append(tuple(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)))
    return out


def cuore(r, n=14):
    out = []
    for i in range(n):
        a = -2 * math.pi * i / n + math.pi
        out.append((r / 16 * 16 * math.sin(a) ** 3, r / 16 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    return out if area(out) > 0 else out[::-1]


def area(poli):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poli, poli[1:] + poli[:1]))


def dentro(p, poli):
    """Punto nel poligono (raggio orizzontale)."""
    x, y = p
    d = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            d = not d
    return d


def verso(p, n, su=(0, 0, 1)):
    """Matrice che mette l'origine in p con l'asse z lungo n (per bottoni, pois, borchie)."""
    n = Vector(n).normalized()
    su = Vector(su)
    x = su.cross(n)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = n.cross(x)
    return T(p) @ Matrix((x, y, n)).transposed().to_4x4()


def tubo_righe(c, percorso, raggi, colori, lati=8, piatto=1.0, M=None):
    """Tubo in cui ogni tratto ha il suo colore (calze a righe, maniche)."""
    v, f = tubo(percorso, raggi, lati, piatto)
    tr = len(percorso) - 1
    o = c.aggiungi(v, [], colori[0], M)
    for i, fa in enumerate(f):
        k = min(i // lati, tr - 1) if i < tr * lati else (0 if i == tr * lati else tr - 1)
        m = colori[k % len(colori)]
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([o + j for j in fa])
        c.m.append(c.mats.index(m))
        c.bordo.append(True)


def calotta(r, tieni, seg=12, anelli=8):
    """Pezzo di sfera: solo le facce il cui centro soddisfa tieni(Vector unitario)."""
    v, f = sfera(seg, anelli, r)
    f = [fa for fa in f if tieni(sum((Vector(v[i]) for i in fa), Vector()) / len(fa) / r)]
    uso = sorted({i for fa in f for i in fa})
    k = {i: j for j, i in enumerate(uso)}
    return [v[i] for i in uso], [[k[i] for i in fa] for fa in f]


class Appoggio:
    """Quota della superficie già costruita: serve ad appoggiare cinghie, nervature e stampe sul coperchio."""
    def __init__(self, c):
        self.bvh = BVHTree.FromPolygons([Vector(p) for p in c.v], c.f)

    def z(self, x, y, base=0.0):
        p, n, _, _ = self.bvh.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))
        return (p.z, n) if p is not None else (base, Vector((0, 0, 1)))

    def nastro(self, c, pti, largo, spesso, m, passi=10, contorno=True):
        """Striscia che segue la superficie lungo la polilinea (x, y)."""
        pp = [Vector(p) for p in pti]
        fitti = []
        for a, b in zip(pp[:-1], pp[1:]):
            fitti += [a.lerp(b, i / passi) for i in range(passi)]
        fitti.append(pp[-1])
        v, n = [], len(fitti)
        for i, p in enumerate(fitti):
            t = (fitti[min(i + 1, n - 1)] - fitti[max(i - 1, 0)]).normalized()
            q = Vector((-t.y, t.x)) * largo / 2
            for s, dz in ((1, -0.02), (1, spesso), (-1, spesso), (-1, -0.02)):
                w = p + q * s
                v.append((w.x, w.y, max(self.z(w.x, w.y)[0], self.z(p.x, p.y)[0]) + dz))
        f = [[4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4] for i in range(n - 1) for k in range(4)]
        f += [[0, 1, 2, 3], [4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4]]
        c.aggiungi(v, [fa[::-1] for fa in f] if area([(v[1][0], v[1][1]), (v[2][0], v[2][1]), (v[6][0], v[6][1]), (v[5][0], v[5][1])]) < 0 else f, m, contorno=contorno)

    def stampa(self, c, poli, x, y, m, giro=0.0, h=0.008, M=I4, contorno=False):
        """Sagoma piatta appoggiata e inclinata come la superficie sotto di lei."""
        z, n = self.z(x, y)
        c.aggiungi(*lastra(poli, 0.0, h), m, M=verso((x, y, z + 0.002), n, (0, 1, 0)) @ Rz(giro) @ M, contorno=contorno)


# ---------------------------------------------------------------------------
# Bagagli
# ---------------------------------------------------------------------------
def _goccia():
    d = [(0, -1.15), (0.44, -1.12), (0.69, -0.88), (0.75, -0.45), (0.69, 0.05), (0.56, 0.52), (0.40, 0.90), (0.22, 1.10), (0, 1.15)]
    return specchia([(max(x, 0), y) for x, y in curva(d, 15)])


def _otto():
    d = [(0, -1.5), (0.42, -1.39), (0.70, -1.06), (0.75, -0.66), (0.64, -0.28), (0.50, 0.06), (0.51, 0.36), (0.61, 0.66),
         (0.61, 1.0), (0.44, 1.33), (0, 1.5)]
    return specchia([(max(x, 0), y) for x, y in curva(d, 19)])


# larg: mezza larghezza del bordo crema; h: altezza del bordo; b: quanto sale la pancia; k: quanto rientra la pancia
BAGAGLI = {
    "beauty": dict(forma=("rett", 1.2, 0.9, 0.22), colore="rosa", scuro="rosa_scuro", larg=0.075, h=0.30, b=0.13, k=0.62),
    "trolley": dict(forma=("rett", 1.6, 2.2, 0.26), colore="corallo", scuro="corallo_scuro", larg=0.135, h=0.34, b=0.20, k=1.0),
    "baule": dict(forma=("rett", 2.2, 1.6, 0.14), colore="cuoio", scuro="cuoio_scuro", larg=0.10, h=0.40, b=0.20, k=1.0),
    "zaino": dict(forma=("scala", _goccia, 0.75, 1.15), colore="bosco", scuro="bosco_scuro", larg=0.09, h=0.32, b=0.24, k=0.95),
    "contrabbasso": dict(forma=("normali", _otto), colore="blu", scuro="blu_scuro", larg=0.09, h=0.32, b=0.18, k=0.55),
    "borsone": dict(forma=("scala", lambda: cerchio(1.0, 32, ry=0.7), 1.0, 0.7), colore="turchese", scuro="turchese_scuro", larg=0.09, h=0.34, b=0.24, k=0.85),
}


def contorno_bagaglio(nome, d=0.0):
    """Contorno del bagaglio rientrato di d: stessi punti a ogni d, in senso antiorario."""
    f = BAGAGLI[nome]["forma"]
    if f[0] == "rett":
        return rettangolo(f[1] - 2 * d, f[2] - 2 * d, max(f[3] - d, 0.045), 5)
    if f[0] == "scala":
        return [(x * (1 - d / f[2]), y * (1 - d / f[3])) for x, y in f[1]()]
    return rientro(f[1](), d)


def percorso_cerniera(nome, passo=0.05, inizio=(-0.35, -9)):
    """Punti equidistanti della cerniera in senso orario: (x, y, z, nx, ny), con n verso l'esterno.
    Parte dal punto più vicino a inizio (di norma in basso a sinistra) e fa tutto il giro."""
    B = BAGAGLI[nome]
    p = [Vector(q) for q in contorno_bagaglio(nome, B["larg"])][::-1]
    fitti = [a.lerp(b, i / 12) for a, b in zip(p, p[1:] + p[:1]) for i in range(12)]
    i0 = min(range(len(fitti)), key=lambda i: (fitti[i] - Vector(inizio)).length)
    fitti = fitti[i0:] + fitti[:i0 + 1]
    lung = sum((b - a).length for a, b in zip(fitti, fitti[1:]))
    n = round(lung / passo)
    out, s, meta = [], 0.0, 0.0
    for a, b in zip(fitti, fitti[1:]):
        l = (b - a).length
        while meta <= s + l + 1e-9 and len(out) < n:
            q = a.lerp(b, (meta - s) / l) if l else a
            t = (b - a).normalized()
            out.append((q.x, q.y, B["h"] + 0.012, -t.y, t.x))
            meta += lung / n
        s += l
    return out


def _fondo(nome):
    """Metà di sotto: fianchi, bordo crema esterno."""
    B, C = BAGAGLI[nome], lambda d: contorno_bagaglio(nome, d)
    c, h, L = Costruttore(), B["h"], B["larg"]
    c.aggiungi(*pila([(C(0.10), 0.0), (C(0.05), 0.05), (C(0.045), h - 0.10)]), mat(B["colore"]))
    # bordo: anello crema aperto in mezzo
    n = len(C(0))
    e, i = C(0), C(L)
    v = [(x, y, h - 0.10) for x, y in e] + [(x, y, h - 0.02) for x, y in e] + [(x, y, h) for x, y in C(0.02)] + [(x, y, h) for x, y in i] + [(x, y, h - 0.16) for x, y in i]
    f = [[a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k] for a in range(4) for k in range(n)]
    c.aggiungi(v, f, mat("crema"))
    return c


def _anelli_coperchio(nome, gonfio=1.0):
    B = BAGAGLI[nome]
    L, h, b, k = B["larg"], B["h"], B["b"] * gonfio, B["k"]
    return [(2 * L + d * k, h + 0.01 + b * q) for d, q in ((0.0, 0.12), (0.03, 0.42), (0.10, 0.74), (0.20, 0.93), (0.34, 1.0))]


def _coperchio(nome, gonfio=1.0, spinte=()):
    """Metà di sopra, chiusa, con decorazioni. spinte = [(x, y, raggio, altezza)]: gobbe della roba che preme."""
    B, C = BAGAGLI[nome], lambda d: contorno_bagaglio(nome, d)
    L, h = B["larg"], B["h"]
    c = Costruttore()
    an = _anelli_coperchio(nome, gonfio)
    n = len(C(0))
    # falda crema interna, poi la pancia
    c.aggiungi(*pila([(C(L + 0.004), h - 0.05), (C(L + 0.004), h), (C(2 * L), h + 0.012), (C(2 * L + 0.01), h - 0.03)]), mat("crema"))
    v, f = pila([(C(2 * L - 0.005), h - 0.02)] + [(C(d), z) for d, z in an])
    # cima: ventaglio attorno al centro del bagaglio (per l'otto, faccia unica)
    if BAGAGLI[nome]["forma"][0] != "normali":
        cima = f.pop()
        v.append((0, 0, an[-1][1] + 0.012))
        f += [[cima[i], cima[(i + 1) % n], len(v) - 1] for i in range(n)]
    for x, y, r, a in spinte:                                
        v = [(p[0], p[1], p[2] + (a * math.exp(-((p[0] - x) ** 2 + (p[1] - y) ** 2) / r ** 2) if p[2] > h + 0.02 else 0)) for p in v]
    c.aggiungi(v, f, mat(B["colore"], 0.55))
    _DECORI[nome](c, Appoggio(c), h)
    return c


def _fibbia(c, x, y, z, M=I4, k=1.0):
    c.aggiungi(*blocco(0.13 * k, 0.10 * k, 0.03, 0.01), mat("ottone", 0.35, 0.3), M=M @ T((x, y, z)))
    c.aggiungi(*scatola(0.07 * k, 0.045 * k, 0.01), mat("cuoio_scuro"), M=M @ T((x, y, z + 0.016)), contorno=False)


def _maniglia(c, x, y, z, largo, sporge, m, r=0.03):
    """Manico ad arco nel piano XY, che sporge dal lato -Y."""
    p = [(x - largo / 2, y, z), (x - largo / 2 * 0.92, y - sporge * 0.7, z), (x - largo / 2 * 0.6, y - sporge, z),
         (x + largo / 2 * 0.6, y - sporge, z), (x + largo / 2 * 0.92, y - sporge * 0.7, z), (x + largo / 2, y, z)]
    c.aggiungi(*tubo(p, r, 6), m)


def _dec_beauty(c, a, h):
    a.stampa(c, cuore(0.17, 18), 0, 0.02, mat("crema"), h=0.012)
    a.stampa(c, cuore(0.115, 18), 0, 0.02, mat("corallo"), h=0.018)
    for x in (-0.26, 0.26):
        a.stampa(c, cerchio(0.03, 8), x, 0.0, mat("giallo"), h=0.012)


def _dec_trolley(c, a, h):
    for x in (-0.31, 0.0, 0.31):
        a.nastro(c, [(x, -0.78), (x, 0.78)], 0.10, 0.028, mat("corallo_scuro"), 12)
    # targhetta col nome, spostata tra due nervature
    a.stampa(c, rettangolo(0.17, 0.26, 0.03, 3), 0.155, -0.52, mat("giallo"), h=0.036, contorno=True)
    a.stampa(c, rettangolo(0.11, 0.05, 0.01, 2), 0.155, -0.47, mat("crema"), h=0.042)


def _dec_baule(c, a, h):
    for x in (-0.52, 0.52):
        a.nastro(c, [(x, -0.57), (x, 0.57)], 0.15, 0.022, mat("cuoio_scuro"), 12)
        for y in (-0.36, 0.36):
            z = a.z(x, y)[0]
            _fibbia(c, x, y, z + 0.04, k=1.25)
    a.stampa(c, cerchio(0.13, 14), -0.12, 0.10, mat("crema"), h=0.012)
    a.stampa(c, cerchio(0.10, 14), -0.12, 0.10, mat("turchese"), h=0.018)
    a.stampa(c, cuore(0.055), -0.12, 0.10, mat("crema"), h=0.024)


def _dec_zaino(c, a, h):
    # tasca davanti, cinghie gialle, materassino arrotolato in cima
    z = a.z(0, -0.42)[0]
    p = rettangolo(0.74, 0.62, 0.16, 5, 0, -0.42)
    c.aggiungi(*pila([(p, z - 0.12), (p, z + 0.05), (rientro(p, 0.05), z + 0.10)]), mat("bosco_scuro"))
    c.aggiungi(*pila([(rettangolo(0.78, 0.22, 0.07, 4, 0, -0.20), z + 0.05), (rettangolo(0.78, 0.22, 0.07, 4, 0, -0.20), z + 0.10), (rettangolo(0.70, 0.15, 0.05, 4, 0, -0.20), z + 0.125)]), mat("bosco"))
    c.aggiungi(*blocco(0.10, 0.30, 0.03, 0.01), mat("giallo"), M=T((0, -0.28, z + 0.13)))
    _fibbia(c, 0, -0.38, z + 0.15, k=1.0)
    for x in (-0.46, 0.46):
        a.nastro(c, [(x, -0.62), (x * 0.92, -0.1), (x * 0.50, 0.52)], 0.09, 0.024, mat("giallo"), 6)
    zz = a.z(0, 0.36)[0]
    c.aggiungi(*tubo([(-0.40, 0.36, zz + 0.09), (0.40, 0.36, zz + 0.09)], 0.13, 10), mat("corallo"))
    for x in (-0.22, 0.22):
        c.aggiungi(*tubo([(x - 0.035, 0.36, zz + 0.09), (x + 0.035, 0.36, zz + 0.09)], 0.146, 10), mat("giallo"))
    for x in (-0.402, 0.402):
        c.aggiungi(*tubo([(x - 0.004, 0.36, zz + 0.09), (x + 0.004, 0.36, zz + 0.09)], 0.075, 10), mat("crema"), contorno=False)


def sagoma_contrabbasso(k=1.0):
    d = [(0, -0.62), (0.24, -0.58), (0.36, -0.38), (0.32, -0.16), (0.19, 0.02), (0.20, 0.14), (0.27, 0.26), (0.24, 0.44), (0.10, 0.56), (0.05, 0.62), (0, 0.63)]
    return [(x * k, y * k) for x, y in specchia([(max(x, 0), y) for x, y in curva(d, 19)])]


def _dec_contrabbasso(c, a, h):
    # sagoma dello strumento dipinta in crema: si capisce subito che cosa c'è dentro
    z = a.z(0, -0.3)[0] + 0.001
    c.aggiungi(*lastra([(x, y - 0.42) for x, y in sagoma_contrabbasso(0.92)], z - 0.01, z + 0.012), mat("crema"), contorno=False)
    c.aggiungi(*scatola(0.075, 0.80, 0.022), mat("crema"), M=T((0, 0.50, z)), contorno=False)
    c.aggiungi(*tubo([(-0.10, 0.88, z), (0.10, 0.88, z)], 0.022, 5), mat("crema"), contorno=False)
    c.aggiungi(*tubo([(-0.08, 0.78, z), (0.08, 0.78, z)], 0.022, 5), mat("crema"), contorno=False)
    c.aggiungi(*scatola(0.035, 1.05, 0.02), mat("blu"), M=T((0, 0.0, z + 0.006)), contorno=False)
    for s in (-1, 1):
        p = [(s * 0.13, -0.62, z + 0.008), (s * 0.18, -0.56, z + 0.008), (s * 0.13, -0.46, z + 0.008), (s * 0.17, -0.36, z + 0.008), (s * 0.13, -0.31, z + 0.008)]
        c.aggiungi(*tubo(p, 0.016, 5), mat("blu"), contorno=False)


def zampetta(a, c, x, y, giro, k=1.0, m="crema"):
    a.stampa(c, cerchio(0.055 * k, 10, ry=0.045 * k), x, y, mat(m), giro, 0.012)
    for i, (dx, dy) in enumerate(((-0.065, 0.045), (-0.024, 0.08), (0.024, 0.08), (0.065, 0.045))):
        a.stampa(c, cerchio(0.02 * k, 7), x, y, mat(m), giro, 0.012, M=T((dx * k, dy * k, 0)))


def _dec_borsone(c, a, h):
    for s in (-1, 1):                                              # reti d'aria
        z, n = a.z(s * 0.40, 0.0)
        c.aggiungi(*lastra(cerchio(0.215, 16, s * 0.40, 0, ry=0.27), z - 0.05, z + 0.022), mat("crema"))
        c.aggiungi(*lastra(cerchio(0.165, 16, s * 0.40, 0, ry=0.22), z - 0.05, z + 0.027), mat("blu"), contorno=False)
        for i in (-2, -1, 0, 1, 2):
            t = i * 0.062
            q = 0.215 * math.sqrt(1 - (t / 0.165) ** 2) if abs(t) < 0.165 else 0
            c.aggiungi(*scatola(0.013, 2 * q, 0.010), mat("acqua"), M=T((s * 0.40 + t, 0, z + 0.030)), contorno=False)
            t = i * 0.078
            q = 0.16 * math.sqrt(1 - (t / 0.22) ** 2)
            c.aggiungi(*scatola(2 * q, 0.013, 0.010), mat("acqua"), M=T((s * 0.40, t, z + 0.031)), contorno=False)
    zampetta(a, c, 0.0, 0.17, 18, 1.35)
    zampetta(a, c, 0.0, -0.16, -14, 1.35)


_DECORI = {"beauty": _dec_beauty, "trolley": _dec_trolley, "baule": _dec_baule, "zaino": _dec_zaino, "contrabbasso": _dec_contrabbasso, "borsone": _dec_borsone}


def _accessori_fondo(c, nome, h):
    """Quel che sta attaccato alla metà di sotto: manici, ruote, angolari."""
    ot = mat("ottone", 0.35, 0.3)
    if nome == "beauty":
        _maniglia(c, 0, -0.42, 0.17, 0.46, 0.16, mat("cuoio"), 0.032)
        for x in (-0.23, 0.23):
            c.aggiungi(*blocco(0.09, 0.06, 0.10, 0.015), ot, M=T((x, -0.43, 0.17)))
    elif nome == "trolley":
        for x in (-0.56, 0.56):
            c.aggiungi(*blocco(0.24, 0.10, 0.20, 0.02), mat("blu"), M=T((x, -1.07, 0.14)))
            for d in (-0.07, 0.07):
                c.aggiungi(*tubo([(x + d - 0.035, -1.15, 0.10), (x + d + 0.035, -1.15, 0.10)], 0.10, 10), mat("ombra", 0.5))
                c.aggiungi(*tubo([(x + d - 0.038, -1.15, 0.10), (x + d + 0.038, -1.15, 0.10)], 0.045, 8), mat("grigio", 0.4), contorno=False)
        for x in (-0.24, 0.24):
            c.aggiungi(*asta((x, 1.05, 0.20), (x, 1.30, 0.20), 0.025), mat("grigio", 0.35, 0.3))
        c.aggiungi(*blocco(0.60, 0.09, 0.09, 0.03), mat("blu"), M=T((0, 1.33, 0.20)))
    elif nome == "baule":
        for sx in (-1, 1):
            for sy in (-1, 1):                                     # angolari a spigolo, sotto il bordo
                p = [(1.115, 0.815), (0.80, 0.815), (0.80, 0.70), (1.0, 0.70), (1.0, 0.50), (1.115, 0.50)]
                p = [(sx * x, sy * y) for x, y in p]
                c.aggiungi(*lastra(p if area(p) > 0 else p[::-1], 0.03, h - 0.12), ot)
        _maniglia(c, 0, -0.76, 0.18, 0.52, 0.18, mat("cuoio_scuro"), 0.038)
        for x in (-0.26, 0.26):
            c.aggiungi(*blocco(0.12, 0.07, 0.13, 0.015), ot, M=T((x, -0.77, 0.18)))
    elif nome == "zaino":
        c.aggiungi(*tubo([(-0.16, 1.06, 0.22), (-0.14, 1.24, 0.22), (0.14, 1.24, 0.22), (0.16, 1.06, 0.22)], 0.032, 6), mat("giallo"))
        for s in (-1, 1):                                          # spallacci che spuntano ai lati
            c.aggiungi(*tubo(curva([(s * 0.60, -0.92, 0.08), (s * 0.86, -0.66, 0.08), (s * 0.88, -0.2, 0.08), (s * 0.66, 0.16, 0.08)], 8), 0.05, 6, 0.6), mat("giallo"))
    elif nome == "contrabbasso":
        c.aggiungi(*tubo([(0.62, -0.02, 0.18), (0.76, 0.02, 0.18), (0.78, 0.16, 0.18), (0.76, 0.30, 0.18), (0.62, 0.34, 0.18)], 0.034, 6), mat("cuoio"))
        for x, y in ((0.53, 0.0), (0.54, 0.33)):
            c.aggiungi(*blocco(0.16, 0.09, 0.10, 0.015), ot, M=T((x, y, 0.18)))
        for s in (-1, 1):
            c.aggiungi(*blocco(0.16, 0.12, 0.10, 0.02), ot, M=T((s * 0.36, -1.40, 0.06)) @ Rz(s * 24))
    elif nome == "borsone":
        for s in (-1, 1):
            c.aggiungi(*tubo(curva([(-0.36, s * 0.60, 0.18), (-0.30, s * 0.82, 0.16), (0, s * 0.88, 0.16), (0.30, s * 0.82, 0.16), (0.36, s * 0.60, 0.18)], 9), 0.035, 6), mat("crema_2"))


def _bucato(c, nome, seme):
    """I vestiti piegati alla rinfusa dentro il bagaglio aperto."""
    B = BAGAGLI[nome]
    h, dentro_p = B["h"], contorno_bagaglio(nome, B["larg"] + 0.03)
    c.aggiungi(*lastra(dentro_p, 0.06, h - 0.085), mat(B["scuro"]), contorno=False)
    rnd = random.Random(seme)
    if nome == "contrabbasso":                                     # lo strumento, con le calze attorno
        z = h - 0.09
        co = [(x, y - 0.45) for x, y in sagoma_contrabbasso(1.22)]
        c.aggiungi(*pila([(co, z), (co, z + 0.10), (rientro(co, 0.03), z + 0.13)]), mat("legno", 0.4))
        c.aggiungi(*blocco(0.11, 1.05, 0.05, 0.01), mat("cuoio_scuro"), M=T((0, 0.52, z + 0.15)))
        c.aggiungi(*blocco(0.16, 0.24, 0.08, 0.02), mat("legno"), M=T((0, 1.15, z + 0.13)))
        c.aggiungi(*blocco(0.30, 0.05, 0.08, 0.01), mat("cuoio_scuro"), M=T((0, -0.62, z + 0.16)))
        for x in (-0.03, 0, 0.03):
            c.aggiungi(*asta((x, -1.0, z + 0.17), (x, 1.05, z + 0.19), 0.005, 4), mat("crema"), contorno=False)
        for s in (-1, 1):
            p = [(s * 0.22, -0.78, z + 0.135), (s * 0.27, -0.70, z + 0.135), (s * 0.22, -0.58, z + 0.135), (s * 0.26, -0.46, z + 0.135), (s * 0.22, -0.41, z + 0.135)]
            c.aggiungi(*tubo(p, 0.013, 5), mat("cuoio_scuro"), contorno=False)
        for x, y, r, col in ((0.50, -1.02, 0.10, "giallo"), (-0.50, -1.05, 0.11, "corallo"), (0.36, 0.95, 0.11, "acqua"), (-0.36, 0.98, 0.10, "rosa"), (-0.40, 0.55, 0.09, "giallo")):
            c.aggiungi(*ico(1, r), mat(col), M=T((x, y, z + 0.06)) @ Sc(1, 1, 0.8))
        return
    colori = ["giallo", "crema", "rosa", "acqua", "corallo", "blu_chiaro", "bosco"]
    colori = [k for k in colori if k != B["colore"]]
    posti = []
    w0 = 0.44 if nome != "beauty" else 0.27
    for _ in range(500):
        if len(posti) >= (10 if nome not in ("beauty", "zaino") else 8):
            break
        w, l = w0 * rnd.uniform(0.75, 1.1), w0 * rnd.uniform(0.62, 0.95)
        x, y, g = rnd.uniform(-1.1, 1.1), rnd.uniform(-1.1, 1.1), rnd.choice((0, 90)) + rnd.uniform(-12, 12)
        M = T((x, y, 0)) @ Rz(g)
        ang = [M @ Vector((sx * w / 2, sy * l / 2, 0)) for sx in (-1, 1) for sy in (-1, 1)]
        if not all(dentro((p.x, p.y), dentro_p) for p in ang) or any(math.hypot(x - a, y - b) < w0 * 0.66 for a, b in posti):
            continue
        posti.append((x, y))
        m = mat(colori[len(posti) % len(colori)])
        z = h - 0.05 + 0.02 * (len(posti) % 3)
        c.aggiungi(*blocco(w, l, 0.11, 0.035), m, M=T((0, 0, z)) @ M)
        c.aggiungi(*blocco(w * 0.94, l * 0.50, 0.05, 0.02), m, M=T((0, 0, z + 0.06)) @ M @ T((0, l * 0.18, 0)))
        if len(posti) % 2:
            c.aggiungi(*scatola(w * 0.95, 0.035, 0.012), mat("crema_2" if len(posti) % 4 == 1 else "turchese"), M=T((0, 0, z + 0.058)) @ M @ T((0, -l * 0.28, 0)), contorno=False)


def _fodera(c, nome):
    """La faccia interna del coperchio, che si vede quando è alzato (guarda verso -Z)."""
    B, C = BAGAGLI[nome], lambda d: contorno_bagaglio(nome, d)
    h, L = B["h"], B["larg"]
    giu = T((0, 0, h - 0.05)) @ Rx(180) @ Sc(1, -1, 1)              # z locale verso l'interno, stessa x e y
    fod = {"beauty": "crema", "trolley": "rosa", "baule": "acqua", "zaino": "giallo", "contrabbasso": "corallo", "borsone": "crema"}[nome]

    def piana(p, z0, z1, m, contorno=False):
        v, f = lastra(p, z0, z1)
        c.aggiungi(v, [fa[::-1] for fa in f], m, M=giu, contorno=contorno)
    piana(C(L + 0.06), -0.02, 0.012, mat(fod))
    if nome == "beauty":                                           # specchio
        piana(cerchio(0.29, 20, ry=0.24), 0.0, 0.028, mat("ottone", 0.35, 0.3), True)
        piana(cerchio(0.245, 20, ry=0.20), 0.0, 0.036, mat("vetro", 0.2))
        piana([(-0.12, -0.08), (-0.07, -0.10), (0.09, 0.12), (0.04, 0.14)], 0.0, 0.040, mat("bianco"))
        return
    w = max(x for x, _ in C(L + 0.10))
    if nome in ("trolley", "baule"):                               # elastici incrociati
        a, b = w * 0.86, max(y for _, y in C(L + 0.12)) * 0.80
        for s in (-1, 1):
            p = [(-a, -s * b), (a, s * b)]
            d = Vector((p[1][0] - p[0][0], p[1][1] - p[0][1])).normalized() * 0.035
            q = [(p[0][0] + d.y, p[0][1] - d.x), (p[1][0] + d.y, p[1][1] - d.x), (p[1][0] - d.y, p[1][1] + d.x), (p[0][0] - d.y, p[0][1] + d.x)]
            piana(q, 0.0, 0.03 + 0.006 * s, mat("crema" if nome == "trolley" else "cuoio"))
        piana(cerchio(0.07, 10), 0.0, 0.05, mat("ottone", 0.35, 0.3), True)
    elif nome == "borsone":                                        # zampona stampata
        piana(cerchio(0.17, 12, 0, -0.10, ry=0.14), 0, 0.02, mat("turchese"))
        for x, y in ((-0.21, 0.06), (-0.08, 0.18), (0.08, 0.18), (0.21, 0.06)):
            piana(cerchio(0.065, 9, x, y), 0, 0.02, mat("turchese"))
    else:                                                          # tasca interna
        p = rettangolo(w * 1.1, 0.42, 0.08, 4, 0, -0.45)
        piana(p, 0.0, 0.03, mat("crema"), True)
        piana(rettangolo(w * 1.1, 0.07, 0.03, 3, 0, -0.27), 0.0, 0.036, mat("ottone"))


def bagaglio(nome, stato="chiuso", gonfio=1.0, spinte=(), contorno=True):
    """Un bagaglio visto dall'alto. stato: "chiuso" o "aperto" (coperchio alzato, vestiti in vista)."""
    B = BAGAGLI[nome]
    c = _fondo(nome)
    _accessori_fondo(c, nome, B["h"])
    if stato == "chiuso":
        c.unisci(_coperchio(nome, gonfio, spinte))
        # il solco scuro dove il canvas disegna i denti
        n, L, h = len(contorno_bagaglio(nome)), B["larg"], B["h"]
        a, b = contorno_bagaglio(nome, L - 0.012), contorno_bagaglio(nome, L + 0.012)
        v = [(x, y, h + 0.006) for x, y in a] + [(x, y, h + 0.006) for x, y in b]
        c.aggiungi(v, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], mat("fessura"), contorno=False)
    else:
        _bucato(c, nome, len(nome))
        k = _coperchio(nome)
        _fodera(k, nome)
        if nome == "contrabbasso":                                 # troppo lungo: si apre di lato, come un libro
            x0 = min(x for x, _ in contorno_bagaglio(nome)) + 0.03
            k.trasforma(attorno((x0, 0, B["h"]), Ry(-142)))
        else:
            y1 = max(y for _, y in contorno_bagaglio(nome)) - 0.03
            k.trasforma(attorno((0, y1, B["h"]), Rx(-108)))
            if nome == "zaino":                                    # il manico in cima resta davanti
                k.trasforma(T((0, 0.04, 0)))
        c.unisci(k)
    return c.contorna(SPESS) if contorno else c


def cursore():
    """Corpo d'ottone del cursore: guarda verso +Y (dove corre). Origine al centro, sulla cerniera.
    L'anello sta col laccio: così il corpo gira seguendo la curva e il laccio pende sempre in giù."""
    c = Costruttore()
    o = mat("ottone", 0.3, 0.35)
    p = [(-0.055, -0.10), (0.055, -0.10), (0.09, 0.02), (0.085, 0.10), (0.03, 0.12), (0, 0.07), (-0.03, 0.12), (-0.085, 0.10), (-0.09, 0.02)]
    c.aggiungi(*pila([(p, 0.0), (p, 0.06), (rientro(p, 0.015), 0.08)]), o)
    c.aggiungi(*tubo([(0, 0.06, 0.07), (0, 0.045, 0.125), (0, -0.045, 0.125), (0, -0.06, 0.07)], 0.020, 6), o)
    return c.contorna(0.009)


def laccio(lungo=0.75, piega=0.05):
    """Anello d'ottone e laccio rosso annodato: pende verso -Y; origine nel centro del cursore."""
    c = Costruttore()
    o, m, s = mat("ottone", 0.3, 0.35), materiale("laccio", "#D8432F"), materiale("laccio_scuro", "#B23324")
    an = [(x, y, 0.105) for x, y in cerchio(0.080, 14, 0, -0.085)]
    c.aggiungi(*tubo(an + an[:1], 0.019, 6), o)
    y0 = -0.165                                                    # il laccio fa cappio in fondo all'anello
    c.aggiungi(*tubo([(-0.028, y0 - 0.05, 0.105), (-0.026, y0 + 0.012, 0.150), (0.026, y0 + 0.012, 0.150), (0.028, y0 - 0.05, 0.105)], 0.022, 6), m)
    c.aggiungi(*tubo([(-0.050, y0 - 0.055, 0.100), (0.050, y0 - 0.055, 0.100)], 0.034, 7), s)
    p = curva([(0, y0 - 0.05, 0.09), (piega, y0 - lungo * 0.3, 0.06), (-piega, y0 - lungo * 0.6, 0.05), (0, y0 - lungo * 0.82, 0.05)], 12)
    c.aggiungi(*tubo(p, 0.028, 6), m)
    y = y0 - lungo * 0.84
    c.aggiungi(*ico(1, 0.066), m, M=T((0, y, 0.065)) @ Sc(1.1, 0.9, 0.8))
    c.aggiungi(*tubo([(-0.05, y + 0.03, 0.09), (0.05, y - 0.03, 0.09)], 0.028, 6), s)
    for i, x in enumerate((-0.05, 0.0, 0.05)):
        c.aggiungi(*tubo([(x * 0.4, y - 0.04, 0.055), (x, y - 0.13, 0.05), (x * 1.3, y - 0.21, 0.05)], [0.020, 0.028, 0.022], 6), m if i % 2 else s)
    return c.contorna(0.009)


def cerniera(nome, frazione, apertura=0.075, tesa=None):
    """Denti, fessura e cuciture come li disegnerà il canvas: chiusi fino a `frazione` del giro,
    aperti dopo. tesa = (centro, ampiezza) in frazioni di giro: dove le cuciture arrossiscono.
    Restituisce il Costruttore e il punto del cursore (x, y, z, nx, ny)."""
    c = Costruttore()
    P = percorso_cerniera(nome, 0.052)
    n = len(P)
    k0 = int(n * frazione)
    den = mat("ottone", 0.3, 0.3)
    largo = [0.0 if i <= k0 else apertura * min(1.0, (i - k0) / 5.0) * min(1.0, (n - 1 - i) / 4.0) for i in range(n)]
    ap = [i for i in range(k0, n)]
    v, f = [], []
    for i in ap:
        x, y, z, nx, ny = P[i]
        v += [(x + nx * largo[i], y + ny * largo[i], z + 0.002), (x - nx * largo[i], y - ny * largo[i], z + 0.002)]
    f = [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(ap) - 1)]
    c.aggiungi(v, f, mat("fessura"), contorno=False)
    for i, (x, y, z, nx, ny) in enumerate(P):
        g = math.degrees(math.atan2(ny, nx))
        q = largo[i]
        x1, y1, _, nx1, ny1 = P[i - 1]
        stretto = math.hypot(x - nx * q - x1 + nx1 * q, y - ny * q - y1 + ny1 * q) < 0.038
        for s in (-1, 1):
            if s < 0 and q and stretto and i % 3:                  # all'interno degli angoli i denti si accavallerebbero
                continue
            if q == 0 and s != (1 if i % 2 else -1):
                continue
            d = s * (q + (0.012 if q == 0 else 0.004))
            c.aggiungi(*scatola(0.062 if q == 0 else 0.045, 0.030, 0.026), den, M=T((x + nx * d, y + ny * d, z + 0.012)) @ Rz(g), contorno=False)
        if i % 2 == 0:                                             # cuciture sul bordo crema, ai due lati dei denti
            col = "filo"
            if tesa:
                e = abs(i / n - tesa[0]) / tesa[1]
                col = "allarme" if e < 0.55 else "ambra" if e < 1.0 else "filo"
            for e in (-0.105, 0.105):
                q = 1.45 if col == "allarme" else 1.0                  # quelle che stanno per cedere sono più grosse
                c.aggiungi(*blocco(0.024 * q, 0.070 * min(q, 1.25), 0.022 * q, 0.006), mat(col), M=T((x + nx * e, y + ny * e, z + 0.001)) @ Rz(g), contorno=False)
    return c, P[k0]


# ---------------------------------------------------------------------------
# Roba che spunta: distesa sul piano XY, la parte che esce verso +Y
# ---------------------------------------------------------------------------
SP_ROBA = 0.009


def calzino():
    c = Costruttore()
    a, b = mat("corallo"), mat("crema")
    p = curva([(0.04, -0.27, 0.07), (0.05, -0.12, 0.07), (0.05, 0.03, 0.07), (0.02, 0.14, 0.07), (-0.10, 0.20, 0.07), (-0.23, 0.20, 0.07)], 13)
    r = [0.085, 0.085, 0.082, 0.08, 0.08, 0.082, 0.09, 0.098, 0.10, 0.092, 0.088, 0.08, 0.045]
    tubo_righe(c, p, r, [a, a, b, a, b, a, b, a, b, a, b, a], 8, 0.7)
    c.aggiungi(*tubo([(0.04, -0.29, 0.07), (0.043, -0.23, 0.07)], 0.098, 8, 0.72), b)
    return c.contorna(SP_ROBA)


def ciabatta():
    c = Costruttore()
    d = [(0, -0.29), (0.09, -0.27), (0.115, -0.18), (0.095, -0.02), (0.13, 0.13), (0.10, 0.25), (0, 0.29)]
    p = specchia([(max(x, 0), y) for x, y in curva(d, 12)])
    c.aggiungi(*pila([(rientro(p, 0.012), 0), (p, 0.02), (p, 0.055)]), mat("blu_scuro"))
    c.aggiungi(*lastra(rientro(p, 0.018), 0.05, 0.066), mat("crema"), contorno=False)
    # tomaia: arco che scavalca il piede
    v, n = [], 9
    for y, k, h in ((0.0, 0.112, 0.13), (0.10, 0.142, 0.15), (0.20, 0.128, 0.12), (0.275, 0.05, 0.07)):
        v += [(-k * math.cos(math.pi * i / (n - 1)), y, 0.045 + h * math.sin(math.pi * i / (n - 1)) ** 0.8) for i in range(n)]
    f = [[a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i] for a in range(3) for i in range(n - 1)]
    c.aggiungi(v, f + [[3 * n + i for i in range(n)]], mat("blu_chiaro"))
    c.aggiungi(*tubo([(x, -0.005, z) for x, _, z in v[:n]], 0.022, 5), mat("crema"))
    c.aggiungi(*ico(1, 0.05), mat("corallo"), M=T((0, 0.10, 0.205)))
    return c.contorna(SP_ROBA)


def manica():
    c = Costruttore()
    p = curva([(0.05, -0.36, 0.075), (-0.03, -0.18, 0.075), (0.02, 0.02, 0.075), (0.0, 0.20, 0.075)], 8)
    c.aggiungi(*tubo(p, [0.15, 0.145, 0.14, 0.135, 0.125, 0.12, 0.115, 0.11], 8, 0.55), mat("turchese"))
    for t, s in ((1, -0.05), (2, 0.06), (4, -0.03), (6, 0.03)):    # fiorellini hawaiani
        x, y, z = p[t]
        for a in range(5):
            c.aggiungi(*lastra(cerchio(0.018, 6, x + s + 0.026 * math.cos(rad(72 * a)), y + 0.026 * math.sin(rad(72 * a))), 0.06, 0.153 - abs(s) * 0.30), mat("giallo"), contorno=False)
    q = rettangolo(0.29, 0.13, 0.03, 3, 0, 0.26)
    c.aggiungi(*cuscino(q, 0.15, 0.02), mat("crema"))
    c.aggiungi(*cilindro(8, 0.025, None, 0.02), mat("corallo"), M=T((0.09, 0.26, 0.155)))
    c.aggiungi(*lastra(cerchio(0.10, 10, 0, 0.0, ry=0.035), 0, 0.02), mat("fessura"), M=T((0, 0.318, 0.075)) @ Rx(-60), contorno=False)
    return c.contorna(SP_ROBA)


def costume():
    c = Costruttore()
    d = [(0, -0.27), (0.045, -0.27), (0.09, -0.19), (0.19, -0.13), (0.175, -0.02), (0.15, 0.06), (0.17, 0.15), (0.13, 0.17), (0.06, 0.13), (0, 0.115)]
    c.aggiungi(*cuscino(specchia(d), 0.08, 0.015), mat("giallo"))
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * 0.145, 0.15, 0.05), (s * 0.12, 0.27, 0.05), (s * 0.06, 0.31, 0.05), (s * 0.03, 0.27, 0.05), (s * 0.085, 0.14, 0.05)], 0.017, 5), mat("corallo"))
    for x, y in ((-0.08, 0.06), (0.06, 0.02), (-0.04, -0.06), (0.10, -0.08), (-0.12, -0.09), (0.01, -0.17)):
        c.aggiungi(*lastra(cerchio(0.022, 8, x, y), 0.07, 0.087), mat("corallo"), contorno=False)
    # gonnellino a balze in vita
    g = [(-0.20, -0.10), (-0.13, -0.135), (-0.07, -0.105), (0, -0.14), (0.07, -0.105), (0.13, -0.135), (0.20, -0.10), (0.16, -0.01), (-0.16, -0.01)]
    c.aggiungi(*lastra(g, 0.055, 0.098), materiale("ala", "#F2B435", 0.4))
    return c.contorna(SP_ROBA)


def anatra():
    """Anatra di gomma coricata di profilo, testa verso +Y e becco a sinistra."""
    c = Costruttore()
    g, a = mat("giallo", 0.4), mat("arancio", 0.4)
    co = [(-0.19, -0.10), (-0.13, -0.20), (0.02, -0.225), (0.15, -0.18), (0.23, -0.08), (0.30, 0.02), (0.22, 0.055), (0.10, 0.0), (-0.05, 0.02), (-0.17, 0.0)]
    pc = curva(co, 20, True)
    c.aggiungi(*pila([(rientro(pc, 0.035), 0.0), (rientro(pc, 0.012), 0.04), (pc, 0.10), (rientro(pc, 0.012), 0.17), (rientro(pc, 0.035), 0.21)]), g)
    c.aggiungi(*ico(2, 0.135), g, M=T((-0.06, 0.12, 0.12)))
    b = [(-0.17, 0.155), (-0.25, 0.15), (-0.30, 0.105), (-0.24, 0.08), (-0.165, 0.07)]
    c.aggiungi(*cuscino(b, 0.12, 0.012), a, M=T((0, 0, 0.06)))
    c.aggiungi(*asta((-0.17, 0.112, 0.182), (-0.285, 0.112, 0.182), 0.007, 4), mat("cuoio_scuro"), contorno=False)
    ala = curva([(-0.02, -0.10), (0.10, -0.13), (0.20, -0.03), (0.08, -0.03)], 12, True)
    c.aggiungi(*pila([(ala, 0.17), (ala, 0.225), (rientro(ala, 0.02), 0.245)]), materiale("ala", "#F2B435", 0.4))
    c.aggiungi(*sfera(8, 5, 0.034), mat("bianco"), M=T((-0.095, 0.155, 0.225)))
    c.aggiungi(*sfera(8, 5, 0.022), mat("nero", 0.3), M=T((-0.10, 0.157, 0.243)), contorno=False)
    c.aggiungi(*tubo([(-0.055, 0.225, 0.12), (-0.035, 0.265, 0.12), (0.0, 0.285, 0.12)], [0.036, 0.032, 0.020], 6), g)
    return c.contorna(SP_ROBA)


def salame():
    c = Costruttore()
    p = curva([(0.0, -0.34, 0.09), (0.02, -0.1, 0.09), (0.02, 0.12, 0.09), (0.0, 0.27, 0.09)], 9)
    r = [0.04, 0.085, 0.10, 0.105, 0.105, 0.105, 0.10, 0.08, 0.035]
    c.aggiungi(*tubo(p, r, 10), mat("salame", 0.6))
    sp = mat("crema_2")
    for s in (1, -1):                                              # rete a spirale nei due versi
        for f0 in (0.0, 0.5):
            q = []
            for i in range(17):
                t = 0.6 + i * 6.8 / 16
                j = min(int(t), 7)
                u = t - j
                x, y, z = (Vector(p[j]).lerp(Vector(p[j + 1]), u))
                rr = (r[j] * (1 - u) + r[j + 1] * u) * 1.0 + 0.001
                a = 2 * math.pi * (s * i / 16 * 1.25 + f0)
                q.append((x + rr * math.cos(a), y, z + rr * math.sin(a)))
            c.aggiungi(*tubo(q, 0.0075, 4), sp, contorno=False)
    c.aggiungi(*tubo([(0, 0.265, 0.09), (0, 0.295, 0.09)], 0.05, 8), sp)
    c.aggiungi(*tubo([(0, 0.29, 0.09), (0.0, 0.33, 0.09)], [0.03, 0.055], 7), mat("salame_chiaro"))
    c.aggiungi(*tubo([(0, 0.28, 0.12), (-0.07, 0.33, 0.12), (-0.05, 0.40, 0.11), (0.02, 0.39, 0.11), (0.03, 0.31, 0.12)], 0.011, 5), sp)
    # fetta tagliata in fondo
    c.aggiungi(*tubo([(0, -0.345, 0.09), (0, -0.325, 0.09)], 0.075, 10), mat("salame_chiaro"))
    return c.contorna(SP_ROBA)


def mutande(c=None, M=I4):
    """Mutandoni crema a cuori corallo; elastico verso +Y."""
    solo = c is None
    c = c or Costruttore()
    d = [(0, -0.05), (0.03, -0.17), (0.24, -0.20), (0.235, 0.02), (0.20, 0.14), (0, 0.14)]
    c.aggiungi(*cuscino(specchia(d), 0.08, 0.015), mat("crema"), M=M)
    c.aggiungi(*blocco(0.43, 0.075, 0.10, 0.02), mat("corallo"), M=M @ T((0, 0.165, 0.045)))
    for x, y in ((-0.12, 0.05), (0.11, 0.06), (0.0, 0.03), (-0.16, -0.07), (0.15, -0.06), (-0.10, -0.14), (0.11, -0.145), (-0.06, -0.035), (0.055, -0.045)):
        for z0, z1 in ((0.07, 0.088), (-0.008, 0.01)):
            c.aggiungi(*lastra([(x + a, y + b) for a, b in cuore(0.034, 12)], z0, z1), mat("corallo"), M=M, contorno=False)
    return c.contorna(SP_ROBA) if solo else c


def phon():
    """Asciugacapelli: bocchettone verso +Y, manico a destra in basso."""
    c = Costruttore()
    p, s = mat("rosa", 0.4), mat("rosa_scuro", 0.4)
    c.aggiungi(*tornio([(-0.17, 0), (-0.16, 0.07), (-0.10, 0.115), (0.0, 0.12), (0.10, 0.09), (0.15, 0.075)], 12), p, M=T((-0.04, 0.06, 0.12)) @ Rx(-90))
    c.aggiungi(*tornio([(0.14, 0.085), (0.24, 0.10), (0.24, 0.07), (0.20, 0.0)], 12), mat("blu"), M=T((-0.04, 0.06, 0.12)) @ Rx(-90))
    c.aggiungi(*tubo([(0.0, 0.03, 0.11), (0.13, -0.10, 0.10), (0.17, -0.26, 0.10)], [0.055, 0.05, 0.045], 8), s)
    c.aggiungi(*blocco(0.05, 0.07, 0.03, 0.01), mat("giallo"), M=T((0.13, -0.13, 0.155)) @ Rz(25))
    c.aggiungi(*cilindro(12, 0.055, None, 0.02), mat("crema"), M=T((-0.04, 0.05, 0.243)), contorno=False)
    c.aggiungi(*cilindro(12, 0.030, None, 0.02), s, M=T((-0.04, 0.05, 0.248)), contorno=False)
    c.aggiungi(*tubo(curva([(0.17, -0.25, 0.09), (0.15, -0.34, 0.05), (0.02, -0.33, 0.04), (-0.08, -0.26, 0.04)], 8), 0.014, 5), mat("ombra"))
    return c.contorna(SP_ROBA)


def orsetto():
    c = Costruttore()
    o, k = mat("orso"), mat("orso_chiaro")
    c.aggiungi(*ico(2, 0.15), o, M=T((0, -0.10, 0.10)) @ Sc(1, 1.05, 0.72))
    c.aggiungi(*ico(1, 0.10), k, M=T((0, -0.11, 0.165)) @ Sc(1, 1.05, 0.62), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * 0.10, -0.03, 0.09), (s * 0.22, 0.03, 0.09)], [0.05, 0.058], 7), o)
        c.aggiungi(*tubo([(s * 0.08, -0.20, 0.08), (s * 0.15, -0.30, 0.09)], [0.06, 0.068], 7), o)
        c.aggiungi(*cilindro(8, 0.042, None, 0.02), k, M=T((s * 0.15, -0.31, 0.158)), contorno=False)
        c.aggiungi(*ico(1, 0.062), o, M=T((s * 0.12, 0.27, 0.10)) @ Sc(1, 1, 0.6))
        c.aggiungi(*ico(1, 0.036), k, M=T((s * 0.122, 0.272, 0.125)) @ Sc(1, 1, 0.6), contorno=False)
        c.aggiungi(*sfera(8, 5, 0.022), mat("nero", 0.3), M=T((s * 0.062, 0.18, 0.232)), contorno=False)
    c.aggiungi(*ico(2, 0.155), o, M=T((0, 0.16, 0.12)) @ Sc(1.05, 0.95, 0.8))
    c.aggiungi(*ico(1, 0.072), k, M=T((0, 0.12, 0.215)) @ Sc(1.1, 0.85, 0.7))
    c.aggiungi(*sfera(8, 5, 0.026), mat("nero", 0.3), M=T((0, 0.138, 0.268)) @ Sc(1.2, 0.85, 0.7), contorno=False)
    for s in (-1, 1):                                              # fiocco
        c.aggiungi(*lastra([(0, 0.02), (s * 0.085, 0.055), (s * 0.085, -0.055)][::s], 0, 0.04), mat("turchese"), M=T((0, 0.015, 0.185)))
    c.aggiungi(*ico(1, 0.024), mat("turchese_scuro"), M=T((0, 0.015, 0.215)), contorno=False)
    return c.contorna(SP_ROBA)


def cappello():
    """Cappello da sole a tesa larga e ondulata, nastro rosa."""
    c = Costruttore()
    n = 20
    onda = [0.022 * math.sin(2 * math.pi * 5 * i / n) for i in range(n)]
    e, m_, i_ = cerchio(0.32, n), cerchio(0.24, n), cerchio(0.15, n)
    v = [(x, y, 0.05 + o) for (x, y), o in zip(e, onda)] + [(x, y, 0.055 + o * 0.4) for (x, y), o in zip(m_, onda)] + [(x, y, 0.07) for x, y in i_]
    v += [(x, y, z - 0.02) for x, y, z in v]
    f = []
    for a in range(2):
        for k in range(n):
            q = [a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k]
            f += [q, [3 * n + j for j in reversed(q)]]
    f += [[3 * n + k, 3 * n + (k + 1) % n, (k + 1) % n, k] for k in range(n)]
    c.aggiungi(v, f, mat("paglia"))
    c.aggiungi(*tubo([(x, y, z - 0.01) for x, y, z in v[:n]] + [(v[0][0], v[0][1], v[0][2] - 0.01)], 0.014, 4), mat("crema"), contorno=False)
    c.aggiungi(*tornio([(0.05, 0.165), (0.10, 0.165), (0.12, 0.16)], 14), mat("rosa_scuro"))
    c.aggiungi(*tornio([(0.12, 0.155), (0.19, 0.135), (0.225, 0.08), (0.232, 0)], 14), mat("paglia"))
    for s in (-1, 1):                                              # fiocco del nastro
        c.aggiungi(*lastra([(0, 0.0), (s * 0.09, 0.045), (s * 0.08, -0.05)][::s], 0, 0.03), mat("rosa_scuro"), M=T((0.0, -0.20, 0.10)))
    return c.contorna(SP_ROBA)


def spazzolone():
    """Spazzola per la schiena dal manico lungo: setole in vista, testa verso +Y."""
    c = Costruttore()
    d = [(0, -0.36), (0.032, -0.35), (0.036, -0.28), (0.024, -0.10), (0.034, 0.02), (0.095, 0.09), (0.105, 0.22), (0.07, 0.32), (0, 0.345)]
    p = specchia([(max(x, 0), y) for x, y in curva(d, 15)])
    c.aggiungi(*cuscino(p, 0.07, 0.012), mat("legno"))
    q = [(x * 0.80, 0.21 + (y - 0.21) * 0.80) for x, y in cerchio(0.10, 14, 0, 0.21, ry=0.13)]
    c.aggiungi(*lastra(q, 0.06, 0.085), mat("cuoio_scuro"), contorno=False)
    for i in range(-1, 2):
        for j in range(5):
            x, y = i * 0.045, 0.125 + 0.043 * j
            c.aggiungi(*tubo([(x, y, 0.07), (x * 1.15, y, 0.155)], [0.015, 0.021], 5), mat("bianco" if (i + j) % 2 else "acqua"), contorno=(abs(i) == 1 or j in (0, 4)))
    c.aggiungi(*tubo([(0, -0.33, 0.05), (-0.05, -0.40, 0.05), (0.0, -0.44, 0.05), (0.05, -0.40, 0.05), (0, -0.33, 0.05)], 0.010, 5), mat("corallo"))
    return c.contorna(SP_ROBA)


def racchetta():
    c = Costruttore()
    e = [(x, y, 0.04) for x, y in cerchio(0.165, 18, 0, 0.17, ry=0.20)]
    c.aggiungi(*tubo(e + e[:1], 0.026, 6), mat("turchese", 0.4))
    for i in range(-3, 4):
        t = i * 0.043
        q = 0.20 * math.sqrt(max(0, 1 - (t / 0.165) ** 2))
        c.aggiungi(*scatola(0.009, 2 * q, 0.009), mat("bianco"), M=T((t, 0.17, 0.043)), contorno=False)
        t = i * 0.051
        q = 0.165 * math.sqrt(max(0, 1 - (t / 0.20) ** 2))
        c.aggiungi(*scatola(2 * q, 0.009, 0.009), mat("bianco"), M=T((0, 0.17 + t, 0.047)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*asta((s * 0.085, 0.0, 0.04), (0, -0.13, 0.04), 0.022, 6), mat("turchese", 0.4))
    c.aggiungi(*tubo([(0, -0.11, 0.04), (0, -0.35, 0.04)], [0.032, 0.036], 8), mat("corallo"))
    for y in (-0.17, -0.23, -0.29):
        c.aggiungi(*tubo([(0, y, 0.04), (0, y - 0.018, 0.04)], 0.039, 8), mat("crema"), contorno=False)
    return c.contorna(SP_ROBA)


ROBA = {"calzino": calzino, "ciabatta": ciabatta, "manica": manica, "costume": costume, "anatra": anatra, "salame": salame,
        "mutande": mutande, "phon": phon, "orsetto": orsetto, "cappello": cappello, "spazzolone": spazzolone, "racchetta": racchetta}


# ---------------------------------------------------------------------------
# Il cane: bassotto
# ---------------------------------------------------------------------------
POSE_CANE = ["annusa", "abbaia", "lingua", "salta"]


def _occhio(c, p, n, r=0.03, sguardo=(0, 0), pr=0.55, su=(0, 0, 1)):
    """Occhio bianco con la pupilla, sul punto p rivolto lungo n."""
    M = verso(p, n, su)
    c.aggiungi(*sfera(10, 6, r), mat("bianco", 0.4), M=M @ Sc(1, 1, 0.55))
    c.aggiungi(*sfera(8, 4, r * pr), mat("nero", 0.3), M=M @ T((sguardo[0] * r * 0.45, sguardo[1] * r * 0.45, r * 0.42)) @ Sc(1, 1, 0.35), contorno=False)
    c.aggiungi(*ico(1, r * 0.17), mat("bianco", 0.3), M=M @ T((sguardo[0] * r * 0.45 + r * 0.2, sguardo[1] * r * 0.45 + r * 0.22, r * 0.60)), contorno=False)


def _collare(c, a, b, r):
    c.aggiungi(*tubo([a, b], r, 10), mat("turchese"))


def cane(posa="annusa"):
    """annusa / abbaia: testa vista da sopra, muso verso +Y (fuori dal bordo).
    lingua: testa di fronte alla camera, mento verso -Y. salta: intero, di profilo, verso +X, col calzino."""
    c = Costruttore()
    m, s, k, n = mat("bassotto"), mat("bassotto_scuro"), mat("bassotto_chiaro"), mat("nero", 0.3)
    if posa in ("annusa", "abbaia"):
        c.aggiungi(*tubo([(0, -0.34, 0.09), (0, -0.05, 0.12)], [0.115, 0.115], 9), m)
        _collare(c, (0, -0.25, 0.097), (0, -0.19, 0.104), 0.128)
        c.aggiungi(*lastra(cerchio(0.04, 9), 0, 0.02), mat("ottone", 0.35, 0.3), M=T((0, -0.22, 0.225)))
        c.aggiungi(*ico(2, 0.145), m, M=T((0, 0, 0.13)) @ Sc(1.0, 0.98, 0.85))
        for q in (-1, 1):                                          # orecchie larghe ai lati
            p = [(q * 0.10, -0.04, 0.17), (q * 0.20, -0.02, 0.15), (q * 0.25, 0.10, 0.09), (q * 0.235, 0.19, 0.07)]
            if posa == "abbaia":
                p = [(q * 0.10, -0.04, 0.17), (q * 0.22, -0.06, 0.19), (q * 0.31, -0.12, 0.17), (q * 0.37, -0.16, 0.15)]
            c.aggiungi(*tubo(p, [0.045, 0.075, 0.085, 0.05], 8, 0.35), s)
        if posa == "annusa":
            c.aggiungi(*tubo([(0, 0.02, 0.12), (0, 0.17, 0.115), (0, 0.31, 0.12)], [0.10, 0.074, 0.058], 9), m)
            c.aggiungi(*tubo([(0, 0.12, 0.09), (0, 0.32, 0.095)], [0.085, 0.066], 9, 0.7), k)
            c.aggiungi(*ico(1, 0.05), n, M=T((0, 0.35, 0.145)) @ Sc(1.15, 0.85, 0.85))
            c.aggiungi(*ico(1, 0.013), mat("bianco"), M=T((0.015, 0.345, 0.187)), contorno=False)
            for q in (-1, 1):
                _occhio(c, (q * 0.062, 0.055, 0.235), (q * 0.25, 0.45, 1), 0.044, (0, 0.1), 0.6, (0, 1, 0))
                c.aggiungi(*asta((q * 0.035, 0.005, 0.262), (q * 0.10, -0.005, 0.245), 0.012, 5), s, contorno=False)
        else:
            # mandibola a terra, muso alzato: si vedono gola, lingua e denti
            c.aggiungi(*tubo([(0, 0.02, 0.07), (0, 0.25, 0.05), (0, 0.50, 0.055)], [0.10, 0.105, 0.085], 9, 0.55), k)
            c.aggiungi(*tubo([(0, 0.04, 0.085), (0, 0.25, 0.085), (0, 0.48, 0.083)], [0.075, 0.085, 0.065], 9, 0.45), mat("bocca"), contorno=False)
            c.aggiungi(*tubo([(0, 0.10, 0.11), (0, 0.30, 0.105), (0, 0.44, 0.12)], [0.045, 0.058, 0.042], 8, 0.45), mat("lingua"), contorno=False)
            for q in (-1, 1):
                c.aggiungi(*tubo([(q * 0.055, 0.50, 0.07), (q * 0.055, 0.49, 0.15)], [0.021, 0.003], 5), mat("bianco"), contorno=False)
            c.aggiungi(*tubo([(0, 0.0, 0.17), (0, 0.08, 0.235), (0, 0.15, 0.30)], [0.10, 0.082, 0.066], 9), m)
            c.aggiungi(*ico(1, 0.05), n, M=T((0, 0.165, 0.35)) @ Sc(1.15, 0.85, 0.85))
            for q in (-1, 1):
                _occhio(c, (q * 0.080, -0.015, 0.262), (q * 0.3, 0.0, 1), 0.045, (-q * 0.3, 0.4), 0.45, (0, 1, 0))
                c.aggiungi(*asta((q * 0.030, 0.0, 0.312), (q * 0.13, 0.045, 0.285), 0.014, 5), s, contorno=False)
    elif posa == "lingua":
        c.aggiungi(*tubo([(0, -0.36, 0.09), (0, -0.06, 0.11)], [0.14, 0.12], 9), m)
        _collare(c, (0, -0.27, 0.097), (0, -0.21, 0.102), 0.148)
        c.aggiungi(*lastra(cerchio(0.045, 9), 0, 0.02), mat("ottone", 0.35, 0.3), M=T((0, -0.25, 0.25)))
        c.aggiungi(*ico(2, 0.17), m, M=T((0, 0.07, 0.13)) @ Sc(1.0, 0.95, 0.85))
        for q in (-1, 1):
            c.aggiungi(*tubo([(q * 0.12, 0.17, 0.12), (q * 0.22, 0.13, 0.12), (q * 0.27, 0.0, 0.10), (q * 0.25, -0.11, 0.09)], [0.045, 0.075, 0.09, 0.05], 8, 0.5), s)
            _occhio(c, (q * 0.068, 0.125, 0.255), (q * 0.2, 0.25, 1), 0.045, (0, 0), 0.62, (0, 1, 0))
            c.aggiungi(*asta((q * 0.04, 0.20, 0.25), (q * 0.105, 0.19, 0.235), 0.012, 5), s, contorno=False)
        c.aggiungi(*tubo([(0, 0.05, 0.20), (0, 0.01, 0.30), (0, -0.02, 0.37)], [0.105, 0.085, 0.07], 9), k)
        c.aggiungi(*ico(1, 0.048), n, M=T((0, 0.015, 0.435)) @ Sc(1.2, 0.85, 0.7))
        c.aggiungi(*sfera(9, 5, 0.06), mat("bocca"), M=T((0, -0.065, 0.36)) @ Sc(1.05, 0.7, 0.7))
        c.aggiungi(*tubo([(0.01, -0.06, 0.395), (0.025, -0.13, 0.39), (0.035, -0.20, 0.34)], [0.034, 0.042, 0.032], 8, 0.45), mat("lingua"))
    else:
        z = 0.34
        c.aggiungi(*tubo([(-0.42, 0, z - 0.03), (-0.34, 0, z), (0.0, 0, z + 0.03), (0.26, 0, z + 0.05), (0.36, 0, z + 0.09)], [0.07, 0.125, 0.12, 0.135, 0.09], 10), m)
        c.aggiungi(*tubo([(0.28, 0, z + 0.08), (0.45, 0, z + 0.22)], [0.105, 0.085], 9), m)
        _collare(c, (0.36, 0, z + 0.145), (0.395, 0, z + 0.175), 0.103)
        c.aggiungi(*tubo([(-0.42, 0, z), (-0.55, 0, z + 0.10), (-0.62, 0, z + 0.24)], [0.035, 0.026, 0.012], 6), m)
        for q in (-1, 1):                                          # zampe distese: è a mezz'aria
            c.aggiungi(*tubo([(0.24, q * 0.075, z - 0.02), (0.36, q * 0.085, z - 0.13), (0.47, q * 0.085, z - 0.14)], [0.055, 0.042, 0.042], 7), m if q < 0 else s)
            c.aggiungi(*tubo([(-0.32, q * 0.075, z - 0.02), (-0.42, q * 0.085, z - 0.14), (-0.53, q * 0.085, z - 0.20)], [0.065, 0.045, 0.042], 7), m if q < 0 else s)
            c.aggiungi(*ico(1, 0.045), k, M=T((0.50, q * 0.085, z - 0.14)) @ Sc(1.2, 1, 0.8))
            c.aggiungi(*ico(1, 0.045), k, M=T((-0.56, q * 0.085, z - 0.21)) @ Sc(1.2, 1, 0.8))
        c.aggiungi(*ico(2, 0.125), m, M=T((0.50, 0, z + 0.27)))
        c.aggiungi(*tubo([(0.52, 0, z + 0.25), (0.66, 0, z + 0.225), (0.78, 0, z + 0.22)], [0.088, 0.065, 0.05], 9), k)
        c.aggiungi(*ico(1, 0.043), n, M=T((0.82, 0, z + 0.245)))
        for q in (-1, 1):
            c.aggiungi(*tubo([(0.47, q * 0.10, z + 0.33), (0.38, q * 0.15, z + 0.36), (0.25, q * 0.17, z + 0.36), (0.20, q * 0.16, z + 0.33)], [0.04, 0.065, 0.075, 0.04], 8, 0.45), s)
            _occhio(c, (0.565, q * 0.085, z + 0.325), (0.75, q * 1.0, 0.35), 0.036, (0, 0), 0.6)
        # il calzino in bocca
        a, b = mat("corallo"), mat("crema")
        tubo_righe(c, curva([(0.72, -0.09, z + 0.20), (0.715, -0.11, z + 0.06), (0.71, -0.11, z - 0.06), (0.78, -0.11, z - 0.13), (0.86, -0.11, z - 0.12)], 9),
                   [0.05, 0.052, 0.052, 0.052, 0.055, 0.06, 0.06, 0.055, 0.03], [b, a, b, a, b, a, b, a], 8, 0.8)
        c.aggiungi(*tubo([(0.72, 0.07, z + 0.20), (0.72, -0.09, z + 0.20)], [0.03, 0.05], 7), b)
    c.contorna(SP_ROBA)
    return c.appoggia() if posa in ("lingua", "salta") else c


# ---------------------------------------------------------------------------
# La famiglia Strabordi e il tassista: mezzi busti in piedi, davanti verso -Y
# ---------------------------------------------------------------------------
TIPI = {
    "nonna": dict(prof=[(0, 0.43), (0.04, 0.445), (0.16, 0.42), (0.32, 0.33), (0.45, 0.215), (0.53, 0.11), (0.56, 0)], veste="corallo", manica="corallo", pelle="pelle_n",
                  zt=0.665, rt=0.215, sp=(0.235, 0.40), br=(0.20, 0.19), rb=(0.075, 0.065, 0.055), py=0.85),
    "papa": dict(prof=[(0, 0.20), (0.03, 0.21), (0.25, 0.20), (0.45, 0.185), (0.56, 0.12), (0.61, 0.06), (0.63, 0)], veste="turchese", manica="turchese", pelle="pelle_p",
                 zt=0.79, rt=0.165, sp=(0.175, 0.51), br=(0.21, 0.20), rb=(0.062, 0.058, 0.045), py=0.8),
    "bambina": dict(prof=[(0, 0.21), (0.03, 0.22), (0.16, 0.195), (0.28, 0.15), (0.36, 0.09), (0.39, 0)], veste="giallo", manica="crema", pelle="pelle_b",
                    zt=0.515, rt=0.195, sp=(0.135, 0.285), br=(0.13, 0.13), rb=(0.048, 0.043, 0.036), py=0.85),
    "tassista": dict(prof=[(0, 0.31), (0.03, 0.32), (0.20, 0.31), (0.38, 0.25), (0.48, 0.14), (0.52, 0.07), (0.54, 0)], veste="crema", manica="crema", pelle="pelle_t",
                     zt=0.67, rt=0.185, sp=(0.235, 0.385), br=(0.18, 0.17), rb=(0.068, 0.06, 0.05), py=0.85),
}
# mani: (x, y, z) della destra dello schermo (d) e della sinistra (s); poli dei gomiti; testa = (inclina, gira);
# occhi = sguardo; bocca = sorriso | dritta | aperta | ride | storta; ciglia = angolo (+ arrabbiate, - tristi)
POSE_PERSONE = {
    "nonna": {
        "tranquilla": dict(d=(0.13, -0.40, 0.22), s=(-0.13, -0.40, 0.22), testa=(0, 0), occhi=(0, 0), bocca="sorriso", ciglia=-6),
        "seduta": dict(d=(-0.17, -0.40, 0.325), s=(0.18, -0.46, 0.255), testa=(4, 0), occhi=(0, -0.2), bocca="storta", ciglia=16,
                       gomiti=((0.36, -0.20, 0.235), (-0.36, -0.20, 0.235))),
        "mani_in_testa": dict(d=(0.235, -0.09, 0.80), s=(-0.235, -0.09, 0.80), testa=(-4, 0), occhi=(0, 0.3), bocca="aperta", ciglia=-22, polo=(1, -0.1, 0.1)),
        "saluta": dict(d=(0.50, -0.12, 0.72), s=(-0.13, -0.40, 0.22), testa=(0, -8), occhi=(0.3, 0.1), bocca="ride", ciglia=-10),
    },
    "papa": {
        "orologio": dict(d=(0.03, -0.31, 0.44), s=(-0.24, -0.20, 0.24), testa=(14, 10), occhi=(-0.1, -0.7), bocca="storta", ciglia=-14, polo=(1, -0.2, -0.3)),
        "dispera": dict(d=(0.165, -0.13, 0.78), s=(-0.165, -0.13, 0.78), testa=(-6, 0), occhi=(0, 0.4), bocca="aperta", ciglia=-26, polo=(1, -0.5, -0.4)),
        "pollice": dict(d=(0.32, -0.26, 0.54), s=(-0.24, -0.16, 0.24), testa=(0, 6), occhi=(0.1, 0), bocca="ride", ciglia=-6),
    },
    "bambina": {
        "tranquilla": dict(d=(0.18, -0.16, 0.12), s=(-0.18, -0.16, 0.12), testa=(0, 0), occhi=(0, 0), bocca="sorriso", ciglia=-6),
        "ride": dict(d=(0.30, -0.06, 0.45), s=(-0.30, -0.06, 0.45), testa=(-8, 8), occhi=(0, 0.1), bocca="ride", ciglia=-12),
        "copre_occhi": dict(d=(0.080, -0.225, 0.550), s=(-0.080, -0.225, 0.550), testa=(0, 0), occhi=(0, 0), bocca="storta", ciglia=-10,
                            gomiti=((0.25, -0.17, 0.34), (-0.25, -0.17, 0.34))),
    },
    "tassista": {
        "aspetta": dict(d=(0.165, -0.20, 0.555), s=(0.10, -0.40, 0.16), testa=(2, 0), occhi=(-0.5, 0.3), bocca="dritta", ciglia=-4, polo=(0.9, -0.7, -0.6)),
        "suona": dict(d=(0.38, -0.26, 0.56), s=(-0.20, -0.32, 0.20), testa=(0, 0), occhi=(0.2, 0), bocca="aperta", ciglia=20),
    },
}


def _su_campana(t, a, z, fuori=0.0):
    """Punto e matrice sulla veste, ad angolo a (0 = davanti) e quota z."""
    pr = t["prof"]
    for (z0, r0), (z1, r1) in zip(pr, pr[1:]):
        if z0 <= z <= z1:
            r = r0 + (r1 - r0) * (z - z0) / (z1 - z0)
            nz = (r0 - r1) / max(z1 - z0, 1e-4)
            break
    r = r * 0.985 + fuori
    x, y = math.sin(rad(a)), -math.cos(rad(a))
    return verso((x * r, y * r * t["py"], z), (x, y / t["py"], nz))


def persona(nome, posa):
    t, p = TIPI[nome], POSE_PERSONE[nome][posa]
    c = Costruttore()
    pel, ves = mat(t["pelle"]), mat(t["veste"])
    c.aggiungi(*tornio(t["prof"], 16), ves, M=Sc(1, t["py"], 1))
    zt, rt = t["zt"], t["rt"]
    c.aggiungi(*tubo([(0, 0, zt - rt - 0.05), (0, 0, zt - rt * 0.5)], rt * 0.42, 8), pel)
    Mt = attorno((0, 0, zt - rt * 0.8), Rx(p["testa"][0]) @ Rz(p["testa"][1])) @ T((0, 0, zt))
    # testa e faccia
    c.aggiungi(*sfera(14, 10, rt), pel, M=Mt @ Sc(1, 0.95, 1.04))
    for s in (-1, 1):
        c.aggiungi(*ico(1, rt * 0.20), pel, M=Mt @ T((s * rt * 0.98, 0.01, -0.02)) @ Sc(0.6, 1, 1.2))
    ro = rt * 0.225
    for s in (-1, 1):
        n = Vector((s * 0.36, -0.93, 0.10)).normalized()
        M = Mt @ verso(n * rt * 0.97, n)
        c.aggiungi(*sfera(10, 6, ro), mat("bianco", 0.4), M=M @ Sc(1, 1.1, 0.5))
        gx, gz = p["occhi"]
        c.aggiungi(*sfera(8, 4, ro * 0.56), mat("nero", 0.3), M=M @ T((gx * ro * 0.42, gz * ro * 0.42, ro * 0.38)) @ Sc(1, 1.1, 0.35), contorno=False)
        c.aggiungi(*ico(1, ro * 0.16), mat("bianco", 0.3), M=M @ T((gx * ro * 0.42 + ro * 0.2, gz * ro * 0.42 + ro * 0.25, ro * 0.58)), contorno=False)
        # sopracciglia
        g = rad(p["ciglia"]) * s
        a, b = Vector((s * rt * 0.36 - ro * math.cos(g), -rt * 1.0, rt * 0.46 - ro * math.sin(g))), Vector((s * rt * 0.36 + ro * math.cos(g), -rt * 0.94, rt * 0.46 + ro * math.sin(g)))
        cg = {"nonna": "grigio", "papa": "codini", "bambina": "codini", "tassista": "ombra"}[nome]
        c.aggiungi(*asta(a, b, rt * 0.045, 5), mat(cg), M=Mt, contorno=False)
        if nome in ("nonna", "bambina"):                           # guance
            n = Vector((s * 0.62, -0.75, -0.26)).normalized()
            c.aggiungi(*sfera(8, 4, rt * 0.17), mat("rosa"), M=Mt @ verso(n * rt * 0.965, n) @ Sc(1, 0.8, 0.12), contorno=False)
    rn = {"nonna": 0.17, "papa": 0.24, "bambina": 0.12, "tassista": 0.22}[nome]
    c.aggiungi(*ico(1, rt * rn), materiale("naso_" + nome, {"nonna": "#EBA987", "papa": "#D08E62", "bambina": "#E09C72", "tassista": "#B5774F"}[nome]), M=Mt @ T((0, -rt * 1.0, -rt * 0.12)) @ Sc(1, 1.1, 1.0))
    _bocca(c, Mt, rt, p["bocca"], -0.50 if nome != "tassista" else -0.60)
    # braccia
    mani = {}
    for s, k in ((1, "d"), (-1, "s")):
        A = Vector((s * t["sp"][0], 0, t["sp"][1]))
        C = Vector(p[k])
        po = p.get("polo", (0.8, 0.1, -0.7))
        B, C = ik(A, C, t["br"][0], t["br"][1], (s * po[0], po[1], po[2]))
        if "gomiti" in p:
            B, C = Vector(p["gomiti"][0 if s > 0 else 1]), Vector(p[k])
        r = t["rb"]
        m = mat(t["manica"])
        A2 = A + Vector((-s * 0.05, 0, 0.0))
        if nome == "papa":                                         # maniche corte
            c.aggiungi(*tubo([A2, A.lerp(B, 0.75)], [r[0] * 1.05, r[0] * 1.2], 8), m)
            c.aggiungi(*tubo([A.lerp(B, 0.6), B, C], [r[1] * 0.75, r[1] * 0.75, r[2] * 0.7], 8), pel)
        else:
            c.aggiungi(*tubo([A2, B, B.lerp(C, 0.85)], [r[0], r[1], r[1]], 8), m)
            if nome == "bambina":                                  # righe turchesi sulla maglietta
                for u in (0.35, 0.8):
                    q = A.lerp(B, u)
                    c.aggiungi(*tubo([q, A.lerp(B, u + 0.12)], r[1] * 1.13, 8), mat("turchese"), contorno=False)
            c.aggiungi(*tubo([B.lerp(C, 0.76), B.lerp(C, 0.88)], r[1] * 1.12, 8), mat({"nonna": "crema", "bambina": "turchese", "tassista": "blu"}[nome]))
        c.aggiungi(*ico(1, r[2] * 1.22), pel, M=T(C))
        mani[k] = (B, C)
    _VESTI[nome](c, t, p, posa, Mt, rt, mani, pel)
    return c.contorna(SPESS)


def _bocca(c, Mt, rt, tipo, z):
    y = -rt * math.sqrt(max(0.1, 0.94 - z * z)) - 0.004
    b = mat("bocca")
    if tipo in ("sorriso", "dritta", "storta"):
        k = {"sorriso": 0.12, "dritta": 0.0, "storta": -0.09}[tipo]
        q = [(x * rt * 0.28, y + abs(x) ** 2 * rt * 0.07, (z + k * (x * x - 0.5)) * rt) for x in (-1, -0.5, 0, 0.5, 1)]
        c.aggiungi(*tubo(q, rt * 0.038, 5), b, M=Mt, contorno=False)
    elif tipo == "aperta":
        c.aggiungi(*sfera(10, 6, rt * 0.20), b, M=Mt @ T((0, y + 0.012, z * rt)) @ Sc(1, 0.45, 1.25), contorno=False)
        c.aggiungi(*sfera(8, 4, rt * 0.12), mat("lingua"), M=Mt @ T((0, y - 0.004, (z - 0.12) * rt)) @ Sc(1, 0.45, 0.7), contorno=False)
    else:                                                          # ride: mezzaluna coi denti
        p = [(rt * 0.33 * math.cos(rad(a)), rt * 0.32 * math.sin(rad(a))) for a in range(180, 361, 20)]
        M = Mt @ T((0, y - 0.004, (z + 0.10) * rt)) @ Rx(78)
        c.aggiungi(*lastra(p, -0.02, 0.014), b, M=M, contorno=False)
        c.aggiungi(*lastra([(-rt * 0.27, -rt * 0.075), (rt * 0.27, -rt * 0.075), (rt * 0.31, -0.001), (-rt * 0.31, -0.001)], 0, 0.019), mat("bianco"), M=M, contorno=False)


def _pollice_su(c, C, pel, r):
    c.aggiungi(*tubo([(C.x, C.y, C.z + r * 0.5), (C.x + 0.004, C.y, C.z + r * 2.1)], [r * 0.5, r * 0.42], 7), pel)


def _vesti_nonna(c, t, p, posa, Mt, rt, mani, pel):
    g, cr = mat("capelli_n"), mat("crema")
    c.aggiungi(*calotta(rt * 1.09, lambda n: n.z * 1.0 + n.y * 0.95 > 0.36, 14, 10), g, M=Mt)
    c.aggiungi(*ico(2, rt * 0.52), g, M=Mt @ T((0, 0.03, rt * 1.28)) @ Sc(1, 1, 0.85))
    c.aggiungi(*asta((-rt * 0.75, 0.0, rt * 1.18), (rt * 0.75, 0.0, rt * 1.46), 0.011, 5), mat("ottone"), M=Mt)
    c.aggiungi(*ico(1, 0.03), mat("corallo"), M=Mt @ T((rt * 0.78, 0, rt * 1.47)))
    for s in (-1, 1):                                              # occhiali tondi
        n = Vector((s * 0.36, -0.93, 0.10)).normalized()
        M = Mt @ verso(n * rt * 1.09, n)
        q = [(x, y, 0) for x, y in cerchio(rt * 0.31, 14)]
        c.aggiungi(*tubo(q + q[:1], rt * 0.04, 5), mat("blu"), M=M, contorno=False)
    c.aggiungi(*asta((-rt * 0.09, -rt * 1.10, rt * 0.12), (rt * 0.09, -rt * 1.10, rt * 0.12), rt * 0.04, 5), mat("blu"), M=Mt, contorno=False)
    # colletto, bottoni e pois
    c.aggiungi(*tornio([(0.455, 0.225), (0.475, 0.235), (0.515, 0.15)], 14), cr, M=Sc(1, 0.87, 1))
    for z, a0, n in ((0.09, 0, 11), (0.21, 17, 11), (0.33, 0, 9)):
        for i in range(n):
            a = a0 + 360 * i / n
            c.aggiungi(*cilindro(8, 0.030, None, 0.014), cr, M=_su_campana(t, a, z), contorno=False)
    if posa == "seduta":                                           # ginocchia, pantofole
        for s in (-1, 1):
            c.aggiungi(*tubo([(s * 0.13, -0.24, 0.10), (s * 0.15, -0.50, 0.10)], [0.12, 0.105], 9), mat("corallo"))
            c.aggiungi(*tubo([(s * 0.15, -0.50, 0.09), (s * 0.155, -0.61, 0.07)], 0.055, 7), pel)
            c.aggiungi(*ico(2, 0.085), mat("turchese"), M=T((s * 0.16, -0.66, 0.095)) @ Sc(0.85, 1.0, 1.15))
            c.aggiungi(*ico(1, 0.032), cr, M=T((s * 0.16, -0.735, 0.15)))
    if posa == "saluta":                                           # fazzoletto
        C = mani["d"][1]
        q = [(0, 0), (0.05, -0.02), (0.15, 0.05), (0.24, 0.02), (0.20, 0.13), (0.23, 0.23), (0.11, 0.19), (0.02, 0.21), (0.03, 0.10)]
        c.aggiungi(*lastra(q, -0.012, 0.012), cr, M=T(C + Vector((0.0, -0.03, 0.02))) @ Rx(90) @ Rz(8))
        c.aggiungi(*lastra([(0.05, 0.02), (0.17, 0.07), (0.16, 0.10), (0.05, 0.05)], 0.0, 0.017), mat("turchese"), M=T(C + Vector((0.0, -0.03, 0.02))) @ Rx(90) @ Rz(8), contorno=False)


def _vesti_papa(c, t, p, posa, Mt, rt, mani, pel):
    # cappello di paglia, capelli, camicia coi fiori
    c.aggiungi(*calotta(rt * 1.06, lambda n: n.y * 1.2 + n.z * 0.5 > 0.25, 14, 10), mat("codini"), M=Mt)
    H = Mt @ T((0, 0.02, rt * 0.62)) @ Rx(-10)
    c.aggiungi(*tornio([(0, rt * 1.72), (0.022, rt * 1.72), (0.03, rt * 1.1)], 16), mat("paglia"), M=H)
    c.aggiungi(*tornio([(0.02, rt * 1.03), (0.075, rt * 1.0)], 14), mat("corallo"), M=H)
    c.aggiungi(*tornio([(0.07, rt * 0.99), (0.15, rt * 0.86), (0.175, rt * 0.6), (0.165, 0)], 14), mat("paglia"), M=H)
    rnd = random.Random(4)
    for z, n, a0 in ((0.09, 6, 0), (0.22, 6, 32), (0.35, 6, 4), (0.47, 5, 36)):
        for i in range(n):
            M = _su_campana(t, a0 + 360 * i / n + rnd.uniform(-5, 5), z) @ Rz(rnd.uniform(0, 72))
            q = [((0.034 + 0.010 * math.cos(rad(120 * k))) * math.cos(rad(24 * k)), (0.034 + 0.010 * math.cos(rad(120 * k))) * math.sin(rad(24 * k))) for k in range(15)]
            c.aggiungi(*lastra(q, 0, 0.007), mat("giallo"), M=M, contorno=False)
            c.aggiungi(*cilindro(6, 0.013, None, 0.02), mat("corallo"), M=M, contorno=False)
    for s in (-1, 1):                                              # bavero aperto
        c.aggiungi(*lastra([(0, 0), (s * 0.10, 0.05), (s * 0.085, 0.13), (s * 0.02, 0.12)][::s], 0, 0.018), mat("crema"), M=T((0, -0.165, 0.475)) @ Rx(62))
    if posa == "orologio":
        B, C = mani["d"]
        q = B.lerp(C, 0.80)
        d = (C - B).normalized()
        c.aggiungi(*tubo([q - d * 0.022, q + d * 0.022], 0.047, 9), mat("cuoio"))
        n = Vector((0, -0.6, 0.8))
        n = n - d * n.dot(d)
        c.aggiungi(*cilindro(12, 0.05, None, 0.026), mat("ottone", 0.35, 0.3), M=verso(q + n.normalized() * 0.047, n))
        c.aggiungi(*cilindro(12, 0.039, None, 0.034), mat("bianco"), M=verso(q + n.normalized() * 0.047, n), contorno=False)
        c.aggiungi(*scatola(0.008, 0.032, 0.04), mat("nero"), M=verso(q + n.normalized() * 0.047, n) @ T((0, 0.012, 0)), contorno=False)
    if posa == "pollice":
        _pollice_su(c, mani["d"][1], pel, 0.05)


def _vesti_bambina(c, t, p, posa, Mt, rt, mani, pel):
    m = mat("codini")
    c.aggiungi(*calotta(rt * 1.09, lambda n: n.z * 0.95 + n.y * 0.9 > 0.30, 14, 10), m, M=Mt)
    for s in (-1, 1):                                              # codini
        c.aggiungi(*ico(1, 0.034), mat("corallo"), M=Mt @ T((s * rt * 0.98, 0.05, rt * 0.52)))
        c.aggiungi(*tubo([(s * rt * 1.0, 0.05, rt * 0.52), (s * rt * 1.45, 0.05, rt * 0.62), (s * rt * 1.72, 0.05, rt * 0.10)], [0.04, 0.07, 0.022], 7), m, M=Mt)
    # maschera da sub in fronte
    M = Mt @ verso(Vector((0, -0.72, 0.72)).normalized() * rt * 1.09, (0, -0.72, 0.72))
    e = rettangolo(0.27, 0.13, 0.055, 4)
    c.aggiungi(*pila([(e, -0.03), (e, 0.03), (rientro(e, 0.012), 0.04)]), mat("turchese"), M=M)
    for s in (-1, 1):
        c.aggiungi(*lastra(rettangolo(0.095, 0.08, 0.032, 3, s * 0.058, 0), 0, 0.047), mat("vetro", 0.2), M=M, contorno=False)
        c.aggiungi(*lastra([(s * 0.058 - 0.028, -0.01), (s * 0.058 - 0.012, -0.016), (s * 0.058 + 0.022, 0.022), (s * 0.058 + 0.006, 0.028)], 0, 0.051), mat("bianco"), M=M, contorno=False)
    q = [(rt * 1.12 * math.cos(rad(a)), rt * 1.12 * math.sin(rad(a)) * 0.62, rt * 1.0 * (0.62 - 0.5 * math.sin(rad(a)))) for a in range(-32, 213, 27)]
    c.aggiungi(*tubo(q, 0.018, 5), mat("blu"), M=Mt, contorno=False)
    if posa == "copre_occhi":                                      # mani aperte sugli occhi, dita verso l'alto
        for s, k in ((1, "d"), (-1, "s")):
            C = mani[k][1] + Vector((0, -0.010, -0.010))
            c.aggiungi(*ico(2, 0.062), pel, M=T(C) @ Sc(1.0, 0.5, 0.95))
            for i in range(4):
                a = rad(-18 + 12 * i) * s
                c.aggiungi(*tubo([C + Vector((s * (-0.040 + 0.027 * i), 0, 0.02)), C + Vector((s * (-0.040 + 0.027 * i) + 0.05 * math.sin(a), 0.008, 0.098 - 0.008 * abs(i - 1.3)))], [0.018, 0.015], 6), pel)
    # maglietta crema sopra la salopette
    c.aggiungi(*tornio([(0.24, 0.170), (0.29, 0.152), (0.365, 0.095), (0.395, 0)], 16), mat("crema"), M=Sc(1, 0.87, 1))
    pe = rettangolo(0.19, 0.17, 0.03, 3)
    c.aggiungi(*pila([(pe, 0), (pe, 0.02), (rientro(pe, 0.01), 0.026)]), mat("giallo"), M=T((0, -0.148, 0.245)) @ Rx(68))
    c.aggiungi(*lastra(rettangolo(0.10, 0.07, 0.02, 3, 0, -0.01), 0, 0.034), mat("corallo"), M=T((0, -0.148, 0.245)) @ Rx(68), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * 0.075, -0.13, 0.30), (s * 0.09, -0.085, 0.365), (s * 0.09, 0.04, 0.37)], 0.02, 5), mat("giallo"))
        c.aggiungi(*cilindro(8, 0.017, None, 0.02), mat("blu"), M=T((s * 0.074, -0.146, 0.305)) @ Rx(68), contorno=False)


def _vesti_tassista(c, t, p, posa, Mt, rt, mani, pel):
    b = mat("blu")
    c.aggiungi(*calotta(rt * 1.05, lambda n: n.y * 1.2 + n.z * 0.4 > 0.25, 14, 10), mat("ombra"), M=Mt)
    H = Mt @ T((0, 0.0, rt * 0.55)) @ Rx(-6)                       # berretto con la visiera
    c.aggiungi(*tornio([(0, rt * 1.02), (0.055, rt * 1.05)], 14), mat("blu_scuro"), M=H)
    c.aggiungi(*tornio([(0.05, rt * 1.06), (0.10, rt * 1.30), (0.145, rt * 1.15), (0.165, 0)], 14), b, M=H)
    v = cerchio(rt * 1.05, 9, a0=200, a1=340)
    v = v + [(x * 1.12, y * 1.42) for x, y in v[::-1]]
    c.aggiungi(*lastra(v if area(v) > 0 else v[::-1], 0, 0.018), mat("ombra"), M=H @ T((0, 0, 0.004)) @ Rx(8))
    c.aggiungi(*cilindro(8, 0.032, None, 0.02), mat("giallo"), M=H @ T((0, -rt * 1.10, 0.075)) @ Rx(80))
    for s in (-1, 1):                                              # baffoni
        c.aggiungi(*tubo([(s * 0.004, -rt * 1.04, -rt * 0.33), (s * rt * 0.32, -rt * 1.0, -rt * 0.40), (s * rt * 0.62, -rt * 0.84, -rt * 0.24)], [rt * 0.13, rt * 0.12, rt * 0.03], 7), mat("ombra"), M=Mt)
    # gilet e cravatta
    pr = [(z, r * 1.035) for z, r in t["prof"][:-3]] + [(0.45, 0.19)]
    vv, ff = tornio(pr, 16)
    c.aggiungi(vv, [f for f in ff if len(f) == 4 and not all(abs(vv[i][0]) < 0.13 and vv[i][1] < 0 for i in f)], b, M=Sc(1, t["py"], 1))
    c.aggiungi(*lastra([(0, 0), (0.035, 0.05), (0.02, 0.23), (-0.02, 0.23), (-0.035, 0.05)], 0, 0.02), mat("corallo"), M=T((0, -0.268, 0.20)) @ Rx(66), contorno=False)
    if posa == "suona":                                            # trombetta di ottone con la pera
        C = mani["d"][1]
        o = mat("ottone", 0.35, 0.3)
        c.aggiungi(*ico(1, 0.075), mat("ombra"), M=T(C + Vector((0.03, 0, -0.02))))
        c.aggiungi(*tornio([(0.0, 0.028), (0.16, 0.03), (0.24, 0.06), (0.30, 0.125), (0.31, 0.10), (0.24, 0)], 12), o, M=T(C + Vector((0.02, 0, 0.0))) @ Ry(24) @ Rx(18))
        c.aggiungi(*ico(1, 0.05), pel, M=T(C + Vector((-0.02, -0.055, -0.01))))


_VESTI = {"nonna": _vesti_nonna, "papa": _vesti_papa, "bambina": _vesti_bambina, "tassista": _vesti_tassista}


# ---------------------------------------------------------------------------
# Camera da letto
# ---------------------------------------------------------------------------
def coperta(w=5.0, h=7.0, passo=0.46, risvolto=True):
    """Letto con la trapunta a rombi, centrato; superficie a quota 0. Piastrellabile a multipli del passo."""
    c = Costruttore()
    ms = [mat("acqua"), mat("acqua_3"), mat("acqua_2")]
    for m in ms:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    nx, ny = round(w / passo), round(h / passo)
    P = lambda x, y: (x, y, -0.030)
    for i in range(nx * 2 + 1):
        for j in range(ny * 2 + 1):
            if (i + j) % 2:
                continue
            x, y, q = -w / 2 + i * w / nx / 2, -h / 2 + j * h / ny / 2, (w / nx / 2, h / ny / 2)
            ang = [(x + q[0], y), (x, y + q[1]), (x - q[0], y), (x, y - q[1])]
            ang = [P(min(max(a, -w / 2), w / 2), min(max(b, -h / 2), h / 2)) for a, b in ang]
            cc = (x, y, 0.0)
            f = [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
            c.aggiungi(ang + [cc], f, ms[0] if (i % 4) else ms[1], contorno=False)
    c.aggiungi(*lastra([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.35, -0.032), ms[2], contorno=False)
    if risvolto:                                                   # lenzuolo rimboccato verso il fondo
        c.aggiungi(*blocco(w + 0.02, 0.26, 0.09, 0.03), mat("crema"), M=T((0, h / 2 - 0.10, 0.0)), contorno=False)
        c.aggiungi(*scatola(w, 0.03, 0.02), mat("corallo"), M=T((0, h / 2 - 0.17, 0.042)), contorno=False)
    return c


FINESTRA = (0.42, 1.36, 0.28, 0.96)      # x0, x1, z0, z1 nel fondale


def fondale(w=5.0, h=1.25):
    """Fascia di parete crema a righe menta, con la finestra a destra (il taxi e il tassista stanno dietro)."""
    c = Costruttore()
    x0, x1, z0, z1 = FINESTRA
    cr, me, bi = mat("crema", 0.9), mat("menta", 0.9), mat("bianco")

    def pezzo(a, b, u, v, m, y=0.0, s=0.06):
        if b - a > 1e-4 and v - u > 1e-4:
            c.aggiungi(*scatola(b - a, s, v - u), m, M=T(((a + b) / 2, y + s / 2, (u + v) / 2)), contorno=False)
    for a, b, u, v in ((-w / 2, x0, 0, h), (x1, w / 2, 0, h), (x0, x1, 0, z0), (x0, x1, z1, h)):
        pezzo(a, b, u, v, cr)
    x, i = -w / 2 + 0.05, 0
    while x < w / 2 - 0.1:
        a, b = x, x + 0.11
        if b < x0 or a > x1:
            pezzo(a, b, 0, h, me, -0.004, 0.02)
        else:
            pezzo(a, b, 0, z0, me, -0.004, 0.02)
            pezzo(a, b, z1, h, me, -0.004, 0.02)
        x += 0.24
    c.aggiungi(*blocco(w, 0.05, 0.12, 0.015), bi, M=T((0, -0.02, 0.06)), contorno=False)
    # cornice, davanzale, tende
    for a, b, u, v in ((x0 - 0.05, x1 + 0.05, z1, z1 + 0.06), (x0 - 0.05, x0, z0, z1), (x1, x1 + 0.05, z0, z1)):
        c.aggiungi(*blocco(b - a, 0.10, v - u, 0.012), bi, M=T(((a + b) / 2, -0.01, (u + v) / 2)))
    c.aggiungi(*blocco(x1 - x0 + 0.18, 0.20, 0.05, 0.015), bi, M=T(((x0 + x1) / 2, -0.06, z0 - 0.02)))
    for s, x in ((1, x0 - 0.02), (-1, x1 + 0.02)):
        t = [(x, z1 + 0.02), (x + s * 0.20, z1 + 0.02), (x + s * 0.11, z1 - 0.25), (x + s * 0.02, z1 - 0.40), (x + s * 0.06, z0 + 0.04), (x - s * 0.06, z0 + 0.04), (x - s * 0.05, z1 - 0.40)]
        t = t if area(t) > 0 else t[::-1]
        c.aggiungi(*lastra(t, 0, 0.04), mat("rosa"), M=T((0, -0.06, 0)) @ Rx(90))
        c.aggiungi(*blocco(0.12, 0.06, 0.045, 0.01), mat("corallo"), M=T((x + s * 0.0, -0.09, z1 - 0.40)))
    c.aggiungi(*asta((x0 - 0.13, -0.08, z1 + 0.055), (x1 + 0.13, -0.08, z1 + 0.055), 0.02, 6), mat("ottone", 0.35, 0.3))
    # cielo del mattino: pannello basso, così dall'alto non sbuca sopra la parete
    c.aggiungi(*scatola(x1 - x0 + 0.5, 0.02, 0.93), materiale("cielo", "#BFE9F0", emis=0.35), M=T(((x0 + x1) / 2, 0.76, 0.465)), contorno=False)
    return c.contorna(SPESS)


def como():
    c = Costruttore()
    le, ot = mat("cuoio"), mat("ottone", 0.35, 0.3)
    c.aggiungi(*blocco(0.86, 0.34, 0.50, 0.02), le, M=T((0, 0, 0.30)))
    c.aggiungi(*blocco(0.94, 0.40, 0.06, 0.015), mat("cuoio_scuro"), M=T((0, 0, 0.575)))
    for z in (0.18, 0.41):
        c.aggiungi(*blocco(0.76, 0.04, 0.19, 0.012), mat("legno"), M=T((0, -0.175, z)))
        for x in (-0.2, 0.2):
            c.aggiungi(*ico(1, 0.030), ot, M=T((x, -0.215, z)))
    for x in (-0.36, 0.36):
        for y in (-0.12, 0.12):
            c.aggiungi(*cilindro(6, 0.03, None, 0.06), mat("cuoio_scuro"), M=T((x, y, 0.03)))
    # sveglia e vaso di fiori
    c.aggiungi(*cilindro(14, 0.10, None, 0.07), mat("turchese"), M=T((0.22, 0, 0.715)) @ Rx(90))
    c.aggiungi(*cilindro(14, 0.078, None, 0.08), mat("bianco"), M=T((0.22, 0, 0.715)) @ Rx(90), contorno=False)
    c.aggiungi(*asta((0.22, -0.045, 0.715), (0.22, -0.045, 0.665), 0.007, 4), mat("nero"), contorno=False)
    c.aggiungi(*asta((0.22, -0.045, 0.715), (0.22, -0.045, 0.775), 0.006, 4), mat("nero"), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*ico(1, 0.035), ot, M=T((0.22 + s * 0.06, 0, 0.82)))
    c.aggiungi(*tornio([(0, 0.05), (0.06, 0.08), (0.13, 0.05), (0.16, 0.06)], 9), mat("rosa"), M=T((-0.24, 0, 0.60)))
    for i, (x, z, k) in enumerate(((-0.33, 0.90, "corallo"), (-0.24, 0.96, "giallo"), (-0.15, 0.89, "corallo"))):
        c.aggiungi(*asta((-0.24, 0, 0.74), (x, 0, z), 0.010, 5), mat("bosco"), contorno=False)
        c.aggiungi(*ico(1, 0.055), mat(k), M=T((x, 0, z)))
    return c.contorna(SPESS)


def taxi():
    """Taxi giallo di fianco, muso a sinistra, col finestrino grande dove si affaccia il tassista."""
    c = Costruttore()
    g, b = mat("giallo", 0.4), mat("blu")
    co = [(-0.80, 0.14), (0.80, 0.14), (0.82, 0.38), (0.72, 0.44), (0.50, 0.46), (0.36, 0.80), (-0.26, 0.80), (-0.42, 0.47), (-0.78, 0.40)]
    c.aggiungi(*prisma(co, 0.50), g)
    c.aggiungi(*prisma([(-0.32, 0.47), (0.02, 0.47), (0.02, 0.74), (-0.21, 0.74)], 0.52), mat("vetro", 0.2), contorno=False)
    c.aggiungi(*prisma([(0.08, 0.47), (0.41, 0.47), (0.30, 0.74), (0.08, 0.74)], 0.52), mat("vetro", 0.2), contorno=False)
    for i in range(16):                                            # fascia a scacchi
        for j in range(2):
            c.aggiungi(*scatola(0.092, 0.515, 0.04), mat("nero" if (i + j) % 2 else "bianco"), M=T((-0.69 + 0.092 * i, 0, 0.31 + 0.04 * j)), contorno=False)
    for x in (-0.50, 0.50):
        c.aggiungi(*cilindro(14, 0.155, None, 0.54), mat("ombra"), M=T((x, 0, 0.155)) @ Rx(90))
        c.aggiungi(*cilindro(10, 0.085, None, 0.56), mat("crema"), M=T((x, 0, 0.155)) @ Rx(90), contorno=False)
    c.aggiungi(*blocco(0.26, 0.16, 0.10, 0.02), mat("crema"), M=T((0.04, 0, 0.855)))
    c.aggiungi(*scatola(0.18, 0.17, 0.035), b, M=T((0.04, 0, 0.855)), contorno=False)
    c.aggiungi(*ico(1, 0.05), mat("crema"), M=T((-0.80, -0.16, 0.33)))
    c.aggiungi(*blocco(0.10, 0.55, 0.06, 0.015), mat("grigio", 0.35, 0.3), M=T((-0.80, 0, 0.18)))
    c.aggiungi(*blocco(0.10, 0.55, 0.06, 0.015), mat("grigio", 0.35, 0.3), M=T((0.81, 0, 0.18)))
    return c.contorna(SPESS)


def lampadario(con_mutande=False):
    """Lampadario a tre bracci; l'origine è sotto la boccia, il filo arriva a quota 0,9.
    Le mutande appese pendono sotto l'origine, così i due sprite si sovrappongono."""
    c = Costruttore()
    o = mat("ottone", 0.35, 0.3)
    c.aggiungi(*asta((0, 0, 0.30), (0, 0, 0.90), 0.014, 6), o)
    c.aggiungi(*tornio([(0.0, 0), (0.03, 0.03), (0.08, 0.02), (0.14, 0.065), (0.22, 0.06), (0.32, 0.018)], 10), o)
    for a in (205, 335, 90):
        M = Rz(a)
        c.aggiungi(*tubo(curva([(0.03, 0, 0.16), (0.16, 0, 0.07), (0.31, 0, 0.10), (0.34, 0, 0.20)], 8), 0.017, 6), o, M=M)
        c.aggiungi(*tornio([(0.20, 0.03), (0.21, 0.055), (0.225, 0.055)], 9), o, M=M @ T((0.34, 0, 0)))
        c.aggiungi(*tornio([(0.24, 0.12), (0.39, 0.065)], 10), materiale("paralume", "#FFE9B0", emis=0.35), M=M @ T((0.34, 0, 0)))
        c.aggiungi(*tornio([(0.232, 0.123), (0.252, 0.119)], 10), mat("corallo"), M=M @ T((0.34, 0, 0)), contorno=False)
    if con_mutande:                                                # appese per una gamba al braccio di destra
        mutande(c, T((0.29, -0.23, 0.05)) @ Rz(0) @ Rx(82) @ Rz(-20) @ Sc(1.0, 1.0, 0.8))
    return c.contorna(SPESS)


# ---------------------------------------------------------------------------
# Le quattro partenze: pochi oggetti ciascuna, in piedi, davanti verso -Y
# ---------------------------------------------------------------------------
def partenza_mare():
    c = Costruttore()
    d = [(0, 0), (0.06, 0.0), (0.08, 0.05), (0.075, 0.20), (0.16, 0.56), (0.10, 0.60), (0.05, 0.54), (0, 0.57)]
    for x, g, k in ((-0.42, -13, "turchese"), (-0.22, 13, "turchese")):  # pinne appoggiate in piedi
        M = T((x, 0.05, 0)) @ Ry(g) @ Rx(90)
        c.aggiungi(*cuscino(specchia(d), 0.06, 0.01), mat(k), M=M)
        for q in (-0.055, 0.055):
            c.aggiungi(*tubo([(q * 0.7, 0.24, 0.06), (q * 1.4, 0.50, 0.06)], 0.012, 5), mat("turchese_scuro"), M=M, contorno=False)
        c.aggiungi(*lastra(cerchio(0.055, 10, 0, 0.10, ry=0.06), 0.05, 0.072), mat("ombra"), M=M, contorno=False)
    c.aggiungi(*tornio([(0, 0.13), (0.26, 0.19)], 12), mat("corallo"), M=T((0.30, 0, 0)))
    c.aggiungi(*tornio([(0.23, 0.195), (0.275, 0.205)], 12), mat("crema"), M=T((0.30, 0, 0)))
    c.aggiungi(*ico(2, 0.175), materiale("sabbia", "#F0D9A0"), M=T((0.30, 0, 0.27)) @ Sc(1, 1, 0.5))
    c.aggiungi(*tubo([(0.42, 0, 0.25), (0.50, 0, 0.52)], 0.018, 6), mat("giallo"))     # paletta
    c.aggiungi(*blocco(0.11, 0.035, 0.16, 0.015), mat("giallo"), M=T((0.525, 0, 0.60)) @ Ry(16))
    q = [(0.09 * (1 if i % 2 == 0 else 0.45) * math.cos(rad(90 + 36 * i)), 0.09 * (1 if i % 2 == 0 else 0.45) * math.sin(rad(90 + 36 * i))) for i in range(10)]
    c.aggiungi(*cuscino(q, 0.04, 0.008), mat("arancio"), M=T((0.27, -0.21, 0.13)) @ Rx(90))
    return c.contorna(SPESS)


def partenza_montagna():
    c = Costruttore()
    for x, g in ((-0.40, 5), (-0.24, -4)):                         # sci in piedi e racchette
        M = T((x, 0.06, 0)) @ Ry(g)
        p = curva([(0, 0, 0.0), (0, 0, 0.5), (0, 0, 0.95), (0, -0.03, 1.02), (0, -0.09, 1.07)], 8)
        v, f = tubo(p, 0.048, 4)
        c.aggiungi([(q[0], q[1] * 0.45, q[2]) for q in v], f, mat("corallo"), M=M)
        c.aggiungi(*blocco(0.085, 0.06, 0.13, 0.01), mat("blu"), M=M @ T((0, -0.03, 0.42)))
        c.aggiungi(*scatola(0.05, 0.06, 0.05), mat("crema"), M=M @ T((0, 0, 0.72)), contorno=False)
    for x, g in ((-0.58, 8), (-0.08, -9)):
        M = T((x, 0.04, 0)) @ Ry(g)
        c.aggiungi(*asta((0, 0, 0), (0, 0, 0.82), 0.013, 5), mat("grigio", 0.35, 0.3), M=M)
        c.aggiungi(*asta((0, 0, 0.72), (0, 0, 0.86), 0.026, 6), mat("ombra"), M=M)
        c.aggiungi(*tornio([(0.07, 0.065), (0.085, 0.065)], 9), mat("giallo"), M=M)
    for x, y in ((0.18, 0.05), (0.46, -0.06)):                     # scarponi
        M = T((x, y, 0)) @ Rz(-20)
        c.aggiungi(*prisma([(-0.13, 0.05), (0.18, 0.05), (0.19, 0.12), (0.13, 0.17), (0.03, 0.20), (0.0, 0.36), (-0.13, 0.36), (-0.14, 0.18)], 0.17), mat("cuoio"), M=M @ Ry(0))
        c.aggiungi(*blocco(0.36, 0.20, 0.06, 0.015), mat("ombra"), M=M @ T((0.025, 0, 0.03)))
        c.aggiungi(*blocco(0.17, 0.20, 0.07, 0.025), mat("corallo"), M=M @ T((-0.065, 0, 0.37)))
        for i in range(3):
            c.aggiungi(*asta((0.02 + 0.03 * i, -0.095, 0.29 - 0.05 * i), (0.02 + 0.03 * i, 0.095, 0.29 - 0.05 * i), 0.013, 5), mat("giallo"), M=M, contorno=False)
    return c.contorna(SPESS)


def partenza_matrimonio():
    """Abito da sposa sulla gruccia, col velo e un mazzolino."""
    c = Costruttore()
    cr = mat("bianco", 0.6)
    c.aggiungi(*tornio([(0.0, 0.36), (0.03, 0.37), (0.22, 0.27), (0.44, 0.13), (0.56, 0.085), (0.70, 0.13), (0.78, 0.115), (0.80, 0.0)], 14), cr, M=Sc(1, 0.6, 1))
    for z, r in ((0.10, 0.345), (0.24, 0.268)):                    # balze
        v, f = tornio([(z, r), (z + 0.02, r + 0.035), (z + 0.07, r - 0.03)], 14)
        c.aggiungi([(x, y * 0.62, q) for x, y, q in v], f, mat("crema"))
    c.aggiungi(*tornio([(0.54, 0.098), (0.60, 0.103)], 14), mat("rosa"), M=Sc(1, 0.66, 1))
    c.aggiungi(*ico(1, 0.045), mat("rosa_scuro"), M=T((0.03, -0.075, 0.575)))
    for s in (-1, 1):                                              # spalline e gruccia
        c.aggiungi(*tubo([(s * 0.10, 0, 0.76), (s * 0.11, 0, 0.87)], 0.02, 5), cr)
        c.aggiungi(*tubo([(0, 0, 0.93), (s * 0.20, 0, 0.855)], 0.018, 6), mat("legno"))
    c.aggiungi(*tubo(curva([(0, 0, 0.92), (0, 0, 1.0), (0.045, 0, 1.03), (0.05, 0, 1.08), (0, 0, 1.11), (-0.04, 0, 1.085)], 10), 0.011, 5), mat("grigio", 0.35, 0.3))
    for i, (x, z, k) in enumerate(((0.50, 0.20, "corallo"), (0.43, 0.25, "crema"), (0.57, 0.25, "rosa"), (0.50, 0.30, "giallo"))):
        c.aggiungi(*ico(1, 0.06), mat(k), M=T((x, -0.05, z)))
    c.aggiungi(*tubo([(0.50, -0.03, 0.18), (0.50, 0, 0.0)], [0.055, 0.03], 7), mat("bosco"))
    return c.contorna(SPESS)


def partenza_capodanno():
    """Panettone col fiocco e festoni di bandierine tra due paletti."""
    c = Costruttore()
    M = T((0, -0.05, 0))
    c.aggiungi(*tornio([(0, 0.20), (0.24, 0.225)], 14), mat("blu"), M=M)
    for i in range(14):
        a = 360 * i / 14
        c.aggiungi(*asta((0.203 * math.cos(rad(a)), 0.203 * math.sin(rad(a)), 0.01), (0.226 * math.cos(rad(a)), 0.226 * math.sin(rad(a)), 0.235), 0.011, 4), mat("ottone"), M=M, contorno=False)
    c.aggiungi(*tornio([(0.22, 0.21), (0.27, 0.245), (0.36, 0.20), (0.41, 0.10), (0.42, 0)], 14), mat("cuoio"), M=M)
    rnd = random.Random(7)
    for i in range(16):                                            # zucchero, canditi
        a, u = rnd.uniform(0, 360), rnd.uniform(0.05, 0.20)
        z = 0.42 - 0.9 * u * u / 0.45 - (0.02 if u > 0.15 else 0)
        c.aggiungi(*ico(1, 0.021), mat(("bianco", "corallo", "giallo", "bosco")[i % 4]), M=M @ T((u * math.cos(rad(a)), u * math.sin(rad(a)), z)), contorno=False)
    c.aggiungi(*tornio([(0.10, 0.218), (0.145, 0.222)], 14), mat("corallo"), M=M)
    for s in (-1, 1):
        c.aggiungi(*lastra([(0, 0.0), (s * 0.12, 0.06), (s * 0.11, -0.07)][::s], 0, 0.04), mat("corallo"), M=M @ T((0, -0.21, 0.125)) @ Rx(90))
        c.aggiungi(*asta((s * 0.62, 0.1, 0), (s * 0.62, 0.1, 0.92), 0.02, 6), mat("ottone", 0.35, 0.3))
        c.aggiungi(*ico(1, 0.045), mat("corallo"), M=T((s * 0.62, 0.1, 0.94)))
    p = [(-0.62 + 1.24 * i / 12, 0.1, 0.88 - 0.20 * math.sin(math.pi * i / 12)) for i in range(13)]
    c.aggiungi(*tubo(p, 0.012, 5), mat("ombra"), contorno=False)
    for i in range(12):
        x, z = (p[i][0] + p[i + 1][0]) / 2, (p[i][2] + p[i + 1][2]) / 2
        c.aggiungi(*lastra([(-0.045, 0), (0, -0.11), (0.045, 0)], 0, 0.014), mat(("corallo", "giallo", "turchese", "rosa")[i % 4]), M=T((x, 0.095, z)) @ Rx(90))
    c.aggiungi(*tubo([(0.36, -0.05, 0.0), (0.36, -0.05, 0.22), (0.36, -0.05, 0.30), (0.36, -0.05, 0.42)], [0.065, 0.065, 0.028, 0.026], 9), mat("bosco"))
    c.aggiungi(*tubo([(0.36, -0.05, 0.36), (0.36, -0.05, 0.44)], 0.034, 9), mat("ottone", 0.35, 0.3))
    c.aggiungi(*tubo([(0.36, -0.05, 0.08), (0.36, -0.05, 0.17)], 0.069, 9), mat("crema"), contorno=False)
    return c.contorna(SPESS)


PARTENZE = {"mare": partenza_mare, "montagna": partenza_montagna, "matrimonio": partenza_matrimonio, "capodanno": partenza_capodanno}


# ---------------------------------------------------------------------------
# Scoppio e adesivi
# ---------------------------------------------------------------------------
def nuvola(fase=1):
    """Scoppio della valigia in 4 fotogrammi: lampo a stella, nuvola piena, nuvola che si apre, sbuffi e stoffa."""
    c = Costruttore()
    rnd = random.Random(10 + fase)
    if fase == 1:
        q = [((0.42 if i % 2 == 0 else 0.22) * math.cos(rad(15 * i)), (0.42 if i % 2 == 0 else 0.22) * math.sin(rad(15 * i))) for i in range(24)]
        c.aggiungi(*pila([(q, 0.0), (q, 0.07), ([(x * 0.8, y * 0.8) for x, y in q], 0.12)]), mat("giallo"))
        c.aggiungi(*pila([([(x * 0.70, y * 0.70) for x, y in q], 0.10), ([(x * 0.62, y * 0.62) for x, y in q], 0.17)]), mat("crema"), contorno=False)
        n, R, r = 7, 0.24, 0.10
    else:
        n, R, r = {2: (11, 0.36, 0.19), 3: (12, 0.56, 0.155), 4: (10, 0.74, 0.085)}[fase]
    for i in range(n):
        a = rad(360 * i / n + rnd.uniform(-9, 9))
        d, q = R * rnd.uniform(0.86, 1.1), r * rnd.uniform(0.8, 1.2)
        c.aggiungi(*ico(2 if q > 0.12 else 1, q), mat("bianco" if i % 3 else "crema"), M=T((d * math.cos(a), d * math.sin(a), 0.14 + rnd.uniform(-0.03, 0.05))))
    if fase == 2:
        for x, y, q in ((0, 0, 0.30), (0.17, 0.12, 0.22), (-0.17, 0.10, 0.22), (0.02, -0.18, 0.22)):
            c.aggiungi(*ico(2, q), mat("bianco"), M=T((x, y, 0.22)))
    if fase >= 3:                                                  # brandelli e denti di cerniera che volano
        k = 14 if fase == 3 else 18
        for i in range(k):
            a = rad(360 * i / k + rnd.uniform(-8, 8))
            d = (0.40 if fase == 3 else 0.62) * rnd.uniform(0.6, 1.35)
            c.aggiungi(*blocco(0.085, 0.05, 0.022, 0.006), mat(("corallo", "ottone", "turchese", "giallo", "rosa")[i % 5]),
                       M=T((d * math.cos(a), d * math.sin(a), 0.26)) @ Rz(rnd.uniform(0, 180)) @ Rx(rnd.uniform(-35, 35)))
    return c.appoggia().contorna(SPESS)


ADESIVI = ["mare", "montagna", "matrimonio", "capodanno", "aereo", "ancora"]


def adesivo(nome):
    """Adesivo da viaggio: disco o targa sottile col bordo bianco e un disegno a strati."""
    c = Costruttore()
    z = [0.020]

    def st(p, m, dz=0.004):
        c.aggiungi(*lastra(p if area(p) > 0 else p[::-1], 0.012, z[0] + dz), mat(m), contorno=False)
        z[0] += dz
    forma = {"mare": cerchio(0.25, 24), "montagna": [(0, -0.27)] + cerchio(0.02, 2, 0.24, -0.10) + [(0.25, 0.20), (0, 0.26), (-0.25, 0.20), (-0.24, -0.10)],
             "matrimonio": [(x * 1.0, y) for x, y in cuore(0.28, 26)], "capodanno": rettangolo(0.44, 0.50, 0.07, 4),
             "aereo": rettangolo(0.56, 0.36, 0.17, 6), "ancora": cerchio(0.25, 24)}[nome]
    c.aggiungi(*lastra(forma if area(forma) > 0 else forma[::-1], 0, 0.020), mat("bianco"))
    f2 = [(x * 0.87, y * 0.87) for x, y in forma]
    st(f2, {"mare": "vetro", "montagna": "acqua", "matrimonio": "rosa", "capodanno": "blu", "aereo": "corallo", "ancora": "blu"}[nome])
    if nome == "mare":
        st(cerchio(0.075, 14, 0.07, 0.08), "giallo")
        onda = [(-0.21, -0.03), (-0.14, 0.01), (-0.07, -0.03), (0, 0.01), (0.07, -0.03), (0.14, 0.01), (0.21, -0.03)]
        st(onda + cerchio(0.2174, 9, a0=-9, a1=-171), "turchese")
        st([(x * 0.92, y - 0.075) for x, y in onda] + [(x * 0.90, y - 0.105) for x, y in onda[::-1]], "bianco")
        st([(-0.10, 0.0), (0.02, 0.0), (-0.01, -0.035), (-0.07, -0.035)], "corallo")
        st([(-0.045, 0.012), (-0.045, 0.13), (0.015, 0.012)], "bianco")
    elif nome == "montagna":
        st([(-0.19, -0.09), (0.19, -0.09), (0.04, 0.16), (-0.02, 0.16)], "bosco")
        st([(-0.03, 0.045), (0.0, 0.07), (0.035, 0.035), (0.07, 0.11), (0.04, 0.16), (-0.02, 0.16), (-0.065, 0.085)], "bianco")
        st([(-0.18, -0.12), (0.18, -0.12), (0, -0.21)], "giallo")
    elif nome == "matrimonio":
        for x, k in ((-0.055, "ottone"), (0.055, "giallo")):
            e, i = cerchio(0.085, 16, x, 0.03), cerchio(0.058, 16, x, 0.03)
            zz = z[0] = z[0] + 0.004
            v = [(a, b, zz) for a, b in e] + [(a, b, zz) for a, b in i]
            c.aggiungi(v, [[j, (j + 1) % 16, 16 + (j + 1) % 16, 16 + j] for j in range(16)], mat(k), contorno=False)
    elif nome == "capodanno":
        st([(-0.10, -0.17), (0.10, -0.17), (0.12, 0.0), (-0.12, 0.0)], "ottone")
        st(cerchio(0.135, 14, 0, 0.015, ry=0.09), "cuoio")
        for x, y, k in ((-0.06, 0.04, "giallo"), (0.02, 0.07, "corallo"), (0.07, 0.02, "bianco"), (-0.01, 0.01, "bosco")):
            st(cerchio(0.016, 6, x, y), k, 0.001)
        for x, y in ((-0.13, 0.15), (0.0, 0.17), (0.13, 0.15)):
            st([(x + (0.030 if i % 2 == 0 else 0.012) * math.cos(rad(45 * i)), y + (0.030 if i % 2 == 0 else 0.012) * math.sin(rad(45 * i))) for i in range(8)], "giallo", 0.001)
    elif nome == "aereo":
        G = Rz(20)
        for p, k in (([(-0.03, 0.02), (0.03, 0.02), (-0.03, 0.14), (-0.065, 0.14)], "crema"), ([(-0.03, -0.02), (-0.065, -0.14), (-0.03, -0.14), (0.03, -0.02)], "crema"),
                     ([(-0.18, 0.0), (-0.205, 0.07), (-0.165, 0.07), (-0.12, 0.0)], "giallo"), (cerchio(0.18, 16, 0, 0, ry=0.036), "bianco")):
            st([tuple((G @ Vector((x, y, 0))).xy) for x, y in p], k)
        for i in range(4):
            q = G @ Vector((-0.06 + 0.05 * i, 0.004, 0))
            st(cerchio(0.011, 6, q.x, q.y), "blu", 0.001)
    else:
        st([(-0.016, -0.15), (0.016, -0.15), (0.016, 0.09), (-0.016, 0.09)], "crema")
        st([(-0.075, 0.035), (0.075, 0.035), (0.075, 0.062), (-0.075, 0.062)], "crema")
        st(cerchio(0.040, 12, 0, 0.115), "crema")
        st(cerchio(0.019, 10, 0, 0.115), "blu")
        st(cerchio(0.135, 9, 0, -0.03, 200, 340) + cerchio(0.105, 9, 0, -0.015, 340, 200), "crema")
        for s in (-1, 1):
            st([(s * 0.155, -0.045), (s * 0.095, -0.075), (s * 0.150, -0.110 + 0.10)], "crema")
    return c.contorna(0.008)


# ---------------------------------------------------------------------------
# Elenco dei modelli da esportare: nome del file -> funzione senza argomenti
# ---------------------------------------------------------------------------
MODELLI = {
    **{"%s-%s" % (n, p.replace("_", "-")): (lambda n=n, p=p: persona(n, p)) for n, pp in POSE_PERSONE.items() for p in pp},
    **{"bagaglio-%s-%s" % (n, s): (lambda n=n, s=s: bagaglio(n, s)) for n in BAGAGLI for s in ("chiuso", "aperto")},
    "cursore": cursore, "laccio": laccio,
    **ROBA,
    **{"cane-" + p: (lambda p=p: cane(p)) for p in POSE_CANE},
    "coperta": coperta, "fondale": fondale, "como": como, "taxi": taxi,
    "lampadario": lampadario, "lampadario-mutande": lambda: lampadario(True),
    **{"partenza-" + n: f for n, f in PARTENZE.items()},
    **{"nuvola-%d" % i: (lambda i=i: nuvola(i)) for i in range(1, 5)},
    **{"adesivo-" + n: (lambda n=n: adesivo(n)) for n in ADESIVI},
}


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




def verso_camera(x, y, z, inclina=0.0, rz=0.0, k=1.0):
    """Mette in piedi un modello in (x, y, z), inclinato all'indietro verso la camera di `inclina` gradi."""
    return T((x, y, z)) @ Rx(-inclina) @ Rz(rz) @ Sc(k, k, k)


def camera_60(sc, centro, largo, w, h):
    """Camera ortografica del gioco: 60° sul letto; `largo` unità in larghezza."""
    b = Vector(centro)
    return camera(sc, b + DIR_CAMERA * 30, b, orto=largo * max(1, h / w))


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E6F0EE", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(120, 120, 0.1), materiale("vetrina", "#C9D2CE", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))
    LARGO = 13.4

    def metti(c, u, v, k=1.0, inclina=0.0, rz=0.0, z=0.0):
        """u, v: posizione nel riquadro (v = altezza sullo schermo)."""
        oggetto(c.mesh("m"), verso_camera(u, v / math.sin(rad(60)), z, inclina, rz, k))

    # 1. la famiglia e il tassista
    v, k, inc = 5.35, 1.12, 38
    for u, n, p in ((-5.95, "nonna", "tranquilla"), (-4.75, "nonna", "seduta"), (-3.50, "nonna", "mani_in_testa"), (-2.25, "nonna", "saluta"),
                    (-0.95, "papa", "orologio"), (-0.05, "papa", "dispera"), (0.85, "papa", "pollice"),
                    (1.95, "bambina", "tranquilla"), (2.90, "bambina", "ride"), (3.85, "bambina", "copre_occhi"),
                    (4.85, "tassista", "aspetta"), (5.95, "tassista", "suona")):
        metti(persona(n, p), u, v, k, inc)
    # 2. bagagli chiusi e aperti
    for nome, u, vc, va, k in (("beauty", -5.85, 4.05, 2.35, 0.95), ("trolley", -4.15, 3.72, 0.98, 0.82), ("baule", -2.10, 3.85, 1.60, 0.82),
                               ("zaino", -0.10, 3.72, 0.98, 0.82), ("borsone", 1.75, 3.90, 1.75, 0.82)):
        metti(bagaglio(nome), u, vc, k)
        metti(bagaglio(nome, "aperto"), u, va, k)
    metti(bagaglio("contrabbasso"), 3.55, 3.22, 0.84)
    metti(bagaglio("contrabbasso", "aperto"), 5.75, 3.22, 0.84)
    # 3. cursore, laccio, adesivi, nuvola accanto al contrabbasso
    metti(cursore(), 2.98, 1.55, 1.8)
    metti(laccio(), 3.55, 1.95, 1.15)
    for i, n in enumerate(ADESIVI):
        metti(adesivo(n), 4.45 + 0.78 * (i % 3), 1.62 - 0.66 * (i // 3), 1.18)
    # 4. roba che spunta e cane
    for i, n in enumerate(ROBA):
        metti(ROBA[n](), -6.05 + 1.05 * (i % 6), -0.86 - 1.18 * (i // 6), 1.4, 0, {"salame": -30, "racchetta": 25, "spazzolone": 20, "manica": -12}.get(n, 0))
    for p, u, vv, k, inc in (("annusa", 0.45, -0.78, 1.3, 0), ("abbaia", 1.70, -0.82, 1.3, 0), ("lingua", 0.45, -1.92, 1.25, 0), ("salta", 1.60, -2.2, 0.82, 40)):
        metti(cane(p), u, vv, k, inc)
    for i in range(4):
        metti(nuvola(i + 1), 3.45 + 1.95 * (i % 2), -0.60 - 1.42 * (i // 2), (1.1, 0.95, 0.88, 0.84)[i])
    # 5. camera da letto e partenze
    metti(fondale(3.3), -4.85, -4.95, 1.0, 38, z=0.02)
    metti(taxi(), -3.98, -4.95, 0.52, 38, z=0.33)
    metti(como(), -5.75, -5.05, 0.88, 38)
    metti(taxi(), -2.05, -4.05, 0.98, 38)
    metti(coperta(1.84, 1.38, 0.46), -2.05, -5.55, 1.0, 0, z=0.36)
    metti(lampadario(), -0.35, -4.95, 1.12, 38)
    metti(lampadario(True), 0.95, -4.95, 1.12, 38)
    for n, u, vv in (("mare", 2.55, -4.05), ("montagna", 5.25, -4.05), ("matrimonio", 2.75, -5.65), ("capodanno", 5.25, -5.65)):
        metti(PARTENZE[n](), u, vv, 1.12, 38)
    luce("principale", 1.9, "#FFF4E2", direzione=(-0.55, 0.35, -1.0), ang=4)
    luce("riempimento", 0.4, "#DFF3F0", direzione=(0.7, 0.5, -0.5), ang=25)
    camera_60(sc, (0, 0.12 / math.sin(rad(60)), 0), LARGO, 1080, 1080)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def spunta(nome_bagaglio, s, k_bag, sporge, giro=0.0, k=1.0, dz=-0.055):
    """Matrice per un oggetto che esce dalla cerniera alla frazione s del giro, rivolto verso l'esterno
    e inclinato: la parte di dentro resta sotto il coperchio."""
    P = percorso_cerniera(nome_bagaglio)
    x, y, z, nx, ny = P[int(s * len(P)) % len(P)]
    g = math.degrees(math.atan2(ny, nx)) - 90
    return Sc(k_bag, k_bag, k_bag) @ T((x + nx * sporge, y + ny * sporge, z + dz)) @ Rz(g) @ Rx(18) @ Rz(giro) @ Sc(k, k, k)


def render_scena():
    """Il trolley mezzo chiuso: la nonna ci sta seduta sopra, il cursore corre lungo il bordo tirato dal
    laccio, e davanti a lui spuntano manica, anatra, calzino e il muso del cane. Cuciture rosse sulla gobba."""
    sc = svuota_scena()
    mondo(sc, "#BFE8E2", 0.62)

    def metti(c, M=I4):
        return oggetto(c.mesh("m"), M)
    K = 1.17
    metti(coperta(5.06, 8.28), T((0, -2.66, 0)))
    metti(fondale(5.0, 1.6), verso_camera(0, 1.52, -0.06, 42))
    metti(taxi(), verso_camera(0, 1.52, -0.06, 42) @ T((0.98, 0.42, 0.10)) @ Sc(0.95, 0.95, 0.95))
    metti(persona("tassista", "suona"), verso_camera(0, 1.52, -0.06, 42) @ T((0.80, 0.10, 0.17)) @ Sc(0.72, 0.72, 0.72))
    metti(persona("papa", "dispera"), verso_camera(-1.03, 1.30, -0.10, 34, 14, 1.02))
    metti(persona("bambina", "ride"), verso_camera(-0.52, 1.36, 0.05, 34, 0, 0.92))
    metti(lampadario(True), verso_camera(0.16, 1.55, 0.62, 42, 0, 0.72))
    # il bagaglio, gonfio dove preme la roba, con la cerniera chiusa per poco più di metà
    fraz = 0.725
    M, SP = Sc(K, K, K), [(0.38, -0.66, 0.36, 0.15)]
    metti(bagaglio("trolley", "chiuso", 1.15, SP), M)
    z, P = cerniera("trolley", fraz, 0.075, (fraz + 0.0, 0.20))
    metti(z, M)
    metti(persona("nonna", "seduta"), verso_camera(-0.06, 0.42, 0.60, 22, 6, 1.0))
    # cursore e laccio: il laccio pende nel terzo basso, dove tira il dito
    x, y, q, nx, ny = P
    g = math.degrees(math.atan2(-nx, ny))                          # verso orario
    metti(cursore(), M @ T((x, y, q + 0.02)) @ Rz(math.degrees(math.atan2(-nx, ny)) - 90) @ Sc(1.4, 1.4, 1.4))
    metti(laccio(1.8, 0.06), T((x * K, y * K, q * K + 0.05)) @ Rx(3) @ Sc(1.35, 1.35, 1.35))
    for n, s, sp, gi, k in (("anatra", 0.872, 0.17, 172, 0.95), ("manica", 0.93, 0.17, 6, 0.95), ("calzino", 0.99, 0.15, 10, 0.95)):
        metti(ROBA[n](), spunta("trolley", s, K, sp, gi, k, 0.0 if n == "anatra" else -0.055))
    # reduci dell'ultimo scoppio sparsi sulla coperta
    metti(ciabatta(), T((-1.02, -1.75, 0)) @ Rz(35))
    metti(orsetto(), T((-0.62, -2.52, 0)) @ Rz(-24))
    luce("sole", 2.6, "#FFF0D2", direzione=(-0.62, -0.18, -1.0), ang=2.5)
    luce("riempimento", 0.55, "#D5F1EC", direzione=(0.5, 0.6, -0.7), ang=25)
    camera_60(sc, (0, -0.35 / math.sin(rad(60)), 0), 2.8, 720, 1280)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


def render_uno(nome):
    """Prova di un modello solo (nome di MODELLI), o di più modelli separati da virgola."""
    sc = svuota_scena()
    mondo(sc, "#E6F0EE", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(60, 60, 0.1), materiale("vetrina", "#C9D2CE", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))
    nomi = [n for q in nome.split(",") for n in MODELLI if n.startswith(q)]
    col = math.ceil(math.sqrt(len(nomi)))
    passo = float(os.environ.get("PASSO", 1.0))
    for i, n in enumerate(nomi):
        piedi = n.split("-")[0] in TIPI or n.split("-")[0] in ("como", "taxi", "lampadario", "partenza", "fondale") or n == "cane-salta"
        oggetto(MODELLI[n]().mesh("m"), verso_camera((i % col - (col - 1) / 2) * passo, -(i // col - (math.ceil(len(nomi) / col) - 1) / 2) * passo * 1.15, 0, 38 if piedi else 0))
    luce("principale", 1.9, "#FFF4E2", direzione=(-0.55, 0.35, -1.0), ang=4)
    luce("riempimento", 0.4, "#DFF3F0", direzione=(0.7, 0.5, -0.5), ang=25)
    camera_60(sc, (0, 0.1, 0.1), col * passo * 1.02, 100, 100)
    rendi(sc, os.path.join(USCITA, "prova.png"), 1000, 1000)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def esporta_tutto():
    rep = {}
    for nome, f in MODELLI.items():
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        for me in list(bpy.data.meshes):                           # così i nomi nei .glb restano puliti
            bpy.data.meshes.remove(me)
        c = f()
        oggetto(c.mesh(nome, per_glb=True), nome=nome)
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True,
                                  export_yup=True, export_animations=False, export_materials="EXPORT")
        rep[nome] = c.triangoli()
    print("TRIANGOLI:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if "--due" in sys.argv:                                        # due soli thread, per non occupare la macchina
        bpy.context.scene.render.threads_mode = "FIXED"
        bpy.context.scene.render.threads = 2
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if SOLO not in (None, "modelli", "scena"):
        render_uno(SOLO)
    if not SOLO_RENDER and SOLO is None:
        esporta_tutto()


if __name__ == "__main__":
    main()
