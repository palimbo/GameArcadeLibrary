"""
Rodeo dei Carrelli - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Si modella in metri: 1 unità di gioco = 1 m (il carrello è 1 x 1,4 x 0,8, il pilota è alto 1,6,
un blocco di via è largo 9 e lungo 16). +Y è la direzione di marcia (la discesa), +Z è l'alto.

Stile: facce piatte, colori pieni della palette «Tramonto low-poly» su materiali Principled,
e un contorno scuro sottile fatto con il modificatore Solidify a normali invertite
(guscio esterno con il materiale «contorno»). Nei .glb il contorno è un materiale a una sola
faccia (backface culling), che nei motori web dà lo stesso effetto «inverted hull».

Le pose (carrello col pilota, vigile, piccione, venditore) hanno la stessa topologia della posa
di base, così nei .glb diventano shape key (morph target); nei render si usano come mesh separate.
I prodotti hanno due animazioni: «in_volo» (rotazione) e «preso» (scala 1,2 -> 1 con rimbalzo).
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
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]
os.makedirs(USCITA, exist_ok=True)

CAMPIONI = 16 if PROVA else 48
rad = math.radians

# Palette «Tramonto low-poly» + i colori propri di questo gioco
COL = {
    "crema": "#FFF4E0", "corallo": "#FF6F59", "sole": "#FFC93C", "salvia": "#7BC67E",
    "turchese": "#2EC4B6", "notte": "#1F3A5F", "viola": "#6C4AB6", "legno": "#B07A4A",
    "pietra": "#8C8C99", "ombra": "#2B2D42",
    # propri del gioco
    "lastricato": "#C9B8A0", "fuga": "#8C8C99", "marciapiede": "#D8C8B0", "metallo": "#C9C9D3",
    "anguria_scura": "#4E8F55", "anguria_chiara": "#7BC67E", "baguette": "#D89A50",
    "taglio": "#F2D2A0", "crosta": "#E0A82C", "uovo": "#FFF4E0", "vaschetta": "#C9B8A0",
    "grata": "#6E6E80", "arancia": "#FF9F1C", "rosa": "#FFB5C2", "persiana": "#4E8F55",
    "pelle": "#F4C7A1", "pasta": "#FFE08A", "legno_scuro": "#8E5E36", "coppo_scuro": "#D9533F",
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


# ---------------------------------------------------------------------------
# IL CARRELLO (in coordinate del carrello: origine a terra al centro, +Y avanti)
# ---------------------------------------------------------------------------
RUOTE = [(-0.38, 0.72), (0.38, 0.72), (-0.38, -0.42), (0.38, -0.42)]
R_RUOTA = 0.1
PEDANA = Vector((0, -0.98, 0.255))        # dove poggiano i piedi del pilota
MANIGLIA_Y, MANIGLIA_Z = -0.70, 1.30


def cesto_a_griglia():
    """Cesto a tronco di piramide (1 x 1,4 in alto, alto 0,8) senza coperchio, tagliato da
    piani a passo regolare e trasformato in barre dal modificatore Wireframe."""
    z0, z1 = 0.42, 1.22
    basso = [(-0.4, -0.38), (0.4, -0.38), (0.4, 0.68), (-0.4, 0.68)]
    alto = [(-0.5, -0.55), (0.5, -0.55), (0.5, 0.85), (-0.5, 0.85)]
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, z0)) for x, y in basso]
    va = [bm.verts.new((x, y, z1)) for x, y in alto]
    bm.faces.new(list(reversed(vb)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([vb[i], vb[j], va[j], va[i]])
    # tagli: tre in larghezza, cinque in lunghezza, due in altezza
    tagli = [((x, 0, 0), (1, 0, 0)) for x in (-0.22, 0.0, 0.22)]
    tagli += [((0, y, 0), (0, 1, 0)) for y in (-0.2, 0.05, 0.3, 0.55)]
    tagli += [((0, 0, z), (0, 0, 1)) for z in (0.69, 0.96)]
    for co, no in tagli:
        geo = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geo, plane_co=co, plane_no=no)
    v, f = da_bm(bm)
    return da_modificatore(v, f, "WIREFRAME", thickness=0.028, use_even_offset=True,
                           use_relative_offset=False, offset=0.0, use_replace=True, use_boundary=True)


_CESTO = None


def carrello(colore_maniglia="corallo", metallo_col="metallo"):
    """Carrello della spesa: telaio, 4 ruotine col mozzo, cesto a griglia, maniglia, seggiolino."""
    global _CESTO
    if _CESTO is None:
        _CESTO = cesto_a_griglia()
    c = Costruttore()
    met = materiale("carrello_metallo", metallo_col, rough=0.35, metal=0.5)
    mani = materiale("carrello_maniglia", colore_maniglia, rough=0.45)
    gomma = materiale("ruota", "ombra", rough=0.8)
    mozzo = materiale("mozzo", "sole", rough=0.45)
    seggio = materiale("seggiolino", "sole", rough=0.5)
    # cesto (le barre sottili restano senza contorno: sono già scure abbastanza sul bordo)
    vs, fs = _CESTO
    c.aggiungi(vs, fs, met, contorno=False)
    # bordo superiore del cesto più spesso, così si legge la forma
    alto = [(-0.5, -0.55, 1.22), (0.5, -0.55, 1.22), (0.5, 0.85, 1.22), (-0.5, 0.85, 1.22)]
    vs, fs = tubo(alto + [alto[0]], 0.03, 4)
    c.aggiungi(vs, fs, met)
    # telaio: due longheroni, due traverse, pedana posteriore
    for x in (-0.38, 0.38):
        vs, fs = scatola(0.05, 2.0, 0.05)
        c.aggiungi(vs, fs, met, M=T((x, -0.2, 0.22)))
    for y in (0.72, -0.42, -1.15):
        vs, fs = scatola(0.81, 0.05, 0.05)
        c.aggiungi(vs, fs, met, M=T((0, y, 0.22)))
    vs, fs = scatola(0.76, 0.36, 0.03)
    c.aggiungi(vs, fs, materiale("pedana", "#A9A9B8", rough=0.5, metal=0.4), M=T((0, -0.98, 0.24)))
    # montanti dal telaio al fondo del cesto
    for x, y in ((-0.38, -0.36), (0.38, -0.36), (-0.38, 0.66), (0.38, 0.66)):
        vs, fs = asta((x, y, 0.22), (x * 1.05, y, 0.43), 0.025, 4)
        c.aggiungi(vs, fs, met)
    # maniglia: due bracci dal bordo posteriore e il manico corallo
    for x in (-0.47, 0.47):
        vs, fs = asta((x, -0.55, 1.2), (x, MANIGLIA_Y, MANIGLIA_Z), 0.028, 4)
        c.aggiungi(vs, fs, met)
    vs, fs = cilindro(8, 0.045, None, 1.04)
    c.aggiungi(vs, fs, mani, M=T((0, MANIGLIA_Y, MANIGLIA_Z)) @ Ry(90))
    # seggiolino dei bambini ribaltabile (chiuso contro il lato posteriore)
    vs, fs = scatola(0.62, 0.05, 0.3)
    c.aggiungi(vs, fs, seggio, M=T((0, -0.49, 1.03)) @ Rx(-12))
    vs, fs = scatola(0.66, 0.06, 0.04)
    c.aggiungi(vs, fs, met, M=T((0, -0.52, 1.19)))
    # ruotine: forcella, ruota nera, mozzo giallo
    for x, y in RUOTE:
        vs, fs = scatola(0.1, 0.06, 0.12)
        c.aggiungi(vs, fs, met, M=T((x, y, 0.17)))
        vs, fs = cilindro(10, R_RUOTA, None, 0.07)
        c.aggiungi(vs, fs, gomma, M=T((x, y, R_RUOTA)) @ Ry(90))
        vs, fs = cilindro(6, 0.045, None, 0.09)
        c.aggiungi(vs, fs, mozzo, M=T((x, y, R_RUOTA)) @ Ry(90))
    return c


# ---------------------------------------------------------------------------
# IL PILOTA: corpo rigido + braccia e gambe a due segmenti risolte verso i bersagli
# ---------------------------------------------------------------------------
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


def pilota(Mc, Mb, mani, piedi, poli_braccia, poli_gambe, sciarpa_onda=0.0, guance=0.0):
    """Mc non serve qui: Mb è la matrice del bacino (in coordinate finali).
    mani/piedi = bersagli (sx, dx) in coordinate finali; poli = direzioni di gomiti e ginocchia."""
    c = Costruttore()
    pelle = materiale("pelle", "pelle", rough=0.7)
    blu = materiale("maglia_blu", "notte", rough=0.7)
    crema = materiale("maglia_crema", "crema", rough=0.7)
    calzoni = materiale("calzoni", "ombra", rough=0.8)
    casco = materiale("casco", "sole", rough=0.4)
    occhiali = materiale("occhialoni", "turchese", rough=0.2, metal=0.2)
    cinghia = materiale("cinghia", "ombra", rough=0.7)
    sciarpa = materiale("sciarpa", "corallo", rough=0.7)
    scarpe = materiale("scarpe", "corallo", rough=0.6)
    # busto a righe: cinque fasce alternate blu notte / crema
    prof = [(0.0, 0.15), (0.1, 0.17), (0.2, 0.18), (0.3, 0.185), (0.4, 0.18), (0.48, 0.13)]
    for i in range(5):
        vs, fs = anello(prof[i][0], prof[i][1], prof[i + 1][0], prof[i + 1][1], 8, sotto=(i == 0), sopra=(i == 4))
        c.aggiungi(vs, fs, blu if i % 2 == 0 else crema, M=Mb @ Sc(1, 0.8, 1))
    # bacino (calzoni)
    vs, fs = anello(-0.08, 0.13, 0.02, 0.15, 8, sotto=True, sopra=True)
    c.aggiungi(vs, fs, calzoni, M=Mb @ Sc(1, 0.8, 1))
    # collo e testa
    vs, fs = cilindro(6, 0.055, None, 0.1)
    c.aggiungi(vs, fs, pelle, M=Mb @ T((0, 0, 0.52)))
    Mt = Mb @ T((0, 0, 0.64))
    vs, fs = sfera(8, 6, 0.135)
    c.aggiungi(vs, fs, pelle, M=Mt)
    # naso e guance (le guance servono al vigile: qui restano piccole)
    vs, fs = ico(0, 0.03)
    c.aggiungi(vs, fs, pelle, M=Mt @ T((0, 0.135, -0.02)))
    # casco a scodella con la tesa
    v1, f1 = tornio([(0.03, 0.15), (0.09, 0.145), (0.14, 0.11), (0.17, 0.05), (0.175, 0.0)], 10)
    c.aggiungi(v1, f1, casco, M=Mt)
    vs, fs = cilindro(10, 0.175, 0.17, 0.03)
    c.aggiungi(vs, fs, casco, M=Mt @ T((0, 0.0, 0.03)))
    # occhialoni turchesi sul casco... no: davanti agli occhi, con la cinghia
    for sx in (-1, 1):
        vs, fs = cilindro(8, 0.05, None, 0.05)
        c.aggiungi(vs, fs, occhiali, M=Mt @ T((sx * 0.055, 0.125, 0.0)) @ Rx(90))
    vs, fs = anello(-0.02, 0.142, 0.02, 0.142, 10, False, False)
    c.aggiungi(vs, fs, cinghia, M=Mt @ Sc(1, 1, 1), contorno=False)
    # sciarpa: giro al collo e coda lunga in 3 segmenti che sventola all'indietro
    vs, fs = anello(0.44, 0.12, 0.52, 0.09, 8, True, True)
    c.aggiungi(vs, fs, sciarpa, M=Mb)
    o = sciarpa_onda
    coda = [Mb @ Vector((0.06, -0.1, 0.47)), Mb @ Vector((-0.04 - 0.05 * o, -0.38, 0.5)),
            Mb @ Vector((0.13, -0.64, 0.42 + 0.04 * o)), Mb @ Vector((0.0 + 0.1 * o, -0.9, 0.47))]
    vs, fs = tubo(coda, [0.06, 0.055, 0.05, 0.045], 4, piatto=0.35)
    c.aggiungi(vs, fs, sciarpa)
    # braccia (maniche blu) e mani
    for i, sx in enumerate((-1, 1)):
        spalla = Mb @ Vector((sx * 0.2, 0, 0.4))
        gomito, mano = ik(spalla, mani[i], 0.3, 0.29, poli_braccia[i])
        vs, fs = tubo([spalla, gomito], [0.06, 0.055], 6)
        c.aggiungi(vs, fs, blu)
        vs, fs = tubo([gomito, mano], [0.055, 0.045], 6)
        c.aggiungi(vs, fs, crema)
        vs, fs = ico(0, 0.06)
        c.aggiungi(vs, fs, pelle, M=T(mano))
        vs, fs = ico(0, 0.07)
        c.aggiungi(vs, fs, blu, M=T(spalla))
    # gambe e scarpe
    for i, sx in enumerate((-1, 1)):
        anca = Mb @ Vector((sx * 0.09, 0, -0.04))
        gin, piede = ik(anca, piedi[i], 0.41, 0.41, poli_gambe[i])
        vs, fs = tubo([anca, gin], [0.075, 0.065], 6)
        c.aggiungi(vs, fs, calzoni)
        vs, fs = tubo([gin, piede], [0.065, 0.055], 6)
        c.aggiungi(vs, fs, calzoni)
        dirp = (Mb.to_3x3() @ Vector((0, 1, 0)))
        dirp.z = 0
        dirp = dirp.normalized() if dirp.length > 1e-4 else Vector((0, 1, 0))
        ang = math.atan2(-dirp.x, dirp.y)
        vs, fs = scatola(0.11, 0.22, 0.07)
        c.aggiungi(vs, fs, scarpe, M=T(piede + Vector((0, 0, -0.02))) @ Mb.to_quaternion().to_matrix().to_4x4() @ T((0, 0.04, 0)))
    return c


POSE_PILOTA = ["dritto", "sinistra_20", "sinistra_40", "destra_20", "destra_40", "due_ruote", "salto", "ribaltone"]


def protagonista(posa="dritto"):
    """Carrello col pilota nelle pose di gioco. La geometria ha sempre la stessa topologia."""
    lean, Mc = 0.0, Matrix.Identity(4)
    braccio_libero = None
    accovacciato = 0.0
    if posa.startswith("sinistra") or posa.startswith("destra"):
        lean = float(posa.split("_")[1]) * (-1 if posa.startswith("sinistra") else 1)
        perno = (0.38 if lean > 0 else -0.38, 0.15, 0)
        Mc = Rz(-0.25 * lean) @ attorno(perno, Ry(0.12 * lean))
    elif posa == "due_ruote":
        lean = 38.0
        Mc = Rz(-8) @ attorno((0.38 + R_RUOTA * 0.3, 0.15, 0), Ry(25))
        braccio_libero = 1
    elif posa == "salto":
        Mc = T((0, 0, 0.4)) @ attorno((0, 0.15, 0), Rx(6))
        accovacciato = 1.0
    c = carrello()
    if posa == "ribaltone":
        # carrello di lato: ruotato di 90° sul fianco sinistro, poi appoggiato a terra
        Mc = Rz(25) @ Ry(-90)
        tmp = Costruttore()
        tmp.v = [tuple(Mc @ Vector(p)) for p in c.v]
        Mc = T((0.15, 0.2, -tmp.zmin())) @ Mc
    c.trasforma(Mc)
    # pilota
    piedi_c = [Vector((-0.13, PEDANA.y, PEDANA.z)), Vector((0.13, PEDANA.y, PEDANA.z))]
    mani_c = [Vector((-0.27, MANIGLIA_Y, MANIGLIA_Z)), Vector((0.27, MANIGLIA_Y, MANIGLIA_Z))]
    if posa == "ribaltone":
        # pilota a stella, in volo davanti a destra del carrello, a pancia in giù
        Mb = T((1.15, 0.9, 0.95)) @ Rz(-30) @ Rx(-80) @ Ry(15)
        piedi = [Mb @ Vector((-0.45, 0.05, -0.75)), Mb @ Vector((0.45, 0.05, -0.75))]
        mani = [Mb @ Vector((-0.65, 0.1, 0.75)), Mb @ Vector((0.65, 0.1, 0.75))]
        poli_b = [Mb.to_3x3() @ Vector((-1, 0, 0)), Mb.to_3x3() @ Vector((1, 0, 0))]
        poli_g = [Mb.to_3x3() @ Vector((-1, 0.3, 0)), Mb.to_3x3() @ Vector((1, 0.3, 0))]
        p = pilota(None, Mb, mani, piedi, poli_b, poli_g, sciarpa_onda=1.0)
    else:
        extra = lean - (0.12 * lean if posa != "due_ruote" else 25)
        h_bacino = 0.82 - 0.3 * accovacciato
        Mb = Mc @ T(PEDANA) @ Ry(extra * 0.9) @ T((0, 0.05 + 0.1 * accovacciato, h_bacino)) @ Rx(-10 - 22 * accovacciato)
        piedi = [Mc @ p for p in piedi_c]
        mani = [Mc @ p for p in mani_c]
        poli_b = [Mc.to_3x3() @ Vector((-1, 0, -0.6)), Mc.to_3x3() @ Vector((1, 0, -0.6))]
        poli_g = [Mc.to_3x3() @ Vector((-0.3, 1, 0)), Mc.to_3x3() @ Vector((0.3, 1, 0))]
        if braccio_libero is not None:
            spalla = Mb @ Vector((0.2, 0, 0.4))
            mani[1] = spalla + Vector((0.5, 0.25, 0.12))
            poli_b[1] = Vector((0, 0, -1))
        p = pilota(None, Mb, mani, piedi, poli_b, poli_g, sciarpa_onda=(lean / 40.0))
    c.unisci(p)
    return c.contorna(0.022)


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
# PRODOTTI DA RACCOGLIERE (0,5-0,7 m, colori saturi, contorno scuro)
# ---------------------------------------------------------------------------
def anguria():
    """Anguria ovale a 12 spicchi con le strisce alternate scuro/chiaro."""
    c = Costruttore()
    scura = materiale("anguria_scura", "anguria_scura", rough=0.45)
    chiara = materiale("anguria_chiara", "anguria_chiara", rough=0.45)
    prof = [(-1, 0)] + [(-math.cos(rad(a)), math.sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(1, 0)]
    v, f = tornio(prof, 12, sfasa=0.0)
    # 12 spicchi: il colore dipende dal settore della faccia
    Mf = T((0, 0, 0.25)) @ Ry(90) @ Sc(0.25, 0.25, 0.36)
    for fa in f:
        cx = sum(v[i][0] for i in fa) / len(fa)
        cy = sum(v[i][1] for i in fa) / len(fa)
        sett = int(((math.atan2(cy, cx) / (2 * math.pi)) % 1.0) * 12)
        c.aggiungi([v[i] for i in fa], [list(range(len(fa)))], scura if sett % 2 == 0 else chiara, M=Mf)
    # picciolo
    vs, fs = cilindro(5, 0.02, 0.012, 0.06)
    c.aggiungi(vs, fs, materiale("picciolo", "legno", rough=0.8), M=T((0.37, 0, 0.27)) @ Ry(90))
    return _salda(c).appoggia().contorna(0.014)


def _salda(c, dist=1e-4):
    """Unisce i vertici doppi (le facce dell'anguria sono state aggiunte una per una)."""
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in c.v]
    for fa, mi in zip(c.f, c.m):
        try:
            nf = bm.faces.new([vv[i] for i in fa])
            nf.material_index = mi
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.verts.index_update()
    n = Costruttore()
    n.mats = list(c.mats)
    n.v = [tuple(x.co) for x in bm.verts]
    for fa in bm.faces:
        n.f.append([x.index for x in fa.verts])
        n.m.append(fa.material_index)
        n.bordo.append(True)
    bm.free()
    return n


def anguria_spaccata():
    """Mezza anguria spaccata a terra: buccia a strisce, polpa corallo e semi scuri."""
    c = Costruttore()
    scura = materiale("anguria_scura", "anguria_scura", rough=0.45)
    chiara = materiale("anguria_chiara", "anguria_chiara", rough=0.45)
    polpa = materiale("polpa", "corallo", rough=0.6)
    bianco = materiale("albedo", "crema", rough=0.6)
    semi = materiale("semi", "ombra", rough=0.4)
    # mezza buccia: la stessa anguria a 12 spicchi, tenendo solo le facce sotto il taglio
    prof = [(-1, 0)] + [(-math.cos(rad(a)), math.sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(1, 0)]
    v, f = tornio(prof, 12, sfasa=0.0)
    Mf = Ry(90) @ Sc(0.25, 0.25, 0.36)
    v = [tuple(Mf @ Vector(p)) for p in v]
    for fa in f:
        if sum(v[i][2] for i in fa) / len(fa) > 1e-6:
            continue
        cy = sum(v[i][1] for i in fa) / len(fa)
        cz = sum(v[i][2] for i in fa) / len(fa)
        sett = int(((math.atan2(cz, cy) / (2 * math.pi)) % 1.0) * 12)
        c.aggiungi([v[i] for i in fa], [list(range(len(fa)))], scura if sett % 2 == 0 else chiara)
    c = _salda(c)
    # faccia del taglio: anello bianco e polpa corallo un filo più in basso
    n = 24
    ell = [(0.36 * math.cos(2 * math.pi * i / n), 0.25 * math.sin(2 * math.pi * i / n), 0.0) for i in range(n)]
    c.aggiungi(ell, [list(range(n))], bianco)
    ell2 = [(x * 0.9, y * 0.86, 0.006) for x, y, _ in ell]
    c.aggiungi(ell2, [list(range(n))], polpa, contorno=False)
    random.seed(7)
    for i in range(9):
        a = 2 * math.pi * i / 9 + random.uniform(-0.2, 0.2)
        r = random.uniform(0.35, 0.6)
        vs, fs = cilindro(3, 0.022, 0.0, 0.03)
        c.aggiungi(vs, fs, semi, M=T((0.3 * r * math.cos(a), 0.2 * r * math.sin(a), 0.012)) @ Rz(math.degrees(a)) @ Sc(1.4, 0.7, 0.5), contorno=False)
    return c.appoggia().contorna(0.014)


def baguette():
    """Baguette a fuso lunga 0,9 con tre tagli chiari obliqui."""
    c = Costruttore()
    crosta = materiale("baguette", "baguette", rough=0.75)
    taglio = materiale("taglio", "taglio", rough=0.8)
    prof = [(-0.45, 0), (-0.42, 0.04), (-0.34, 0.075), (-0.2, 0.09), (0.0, 0.095), (0.2, 0.09),
            (0.34, 0.075), (0.42, 0.04), (0.45, 0)]
    vs, fs = tornio(prof, 8)
    c.aggiungi(vs, fs, crosta, M=T((0, 0, 0.085)) @ Ry(90) @ Sc(1.0, 0.95, 1.0))
    for x in (-0.22, 0.0, 0.22):
        vs, fs = ico(1, 1.0)
        c.aggiungi(vs, fs, taglio, M=T((x, 0, 0.165)) @ Rz(35) @ Sc(0.11, 0.025, 0.02), contorno=False)
    return c.appoggia().contorna(0.012)


def formaggio():
    """Forma di formaggio: cilindro schiacciato con uno spicchio mancante (60°)."""
    c = Costruttore()
    pasta = materiale("formaggio", "sole", rough=0.55)
    crosta = materiale("crosta", "crosta", rough=0.6)
    taglio = materiale("formaggio_taglio", "pasta", rough=0.55)
    R, H, n = 0.32, 0.2, 14
    a0, a1 = rad(30), rad(330)          # manca lo spicchio fra -30° e +30°
    ang = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    bordo = [(R * math.cos(a), R * math.sin(a)) for a in ang]
    giu = [(x, y, 0) for x, y in bordo] + [(0, 0, 0)]
    su = [(x, y, H) for x, y in bordo] + [(0.0, 0.0, H)]
    m = len(giu)
    v = giu + su
    c.aggiungi(v, [list(reversed(range(m)))], pasta)
    c.aggiungi(v, [list(range(m, 2 * m))], pasta)
    for i in range(n):          # crosta sul fianco, un po' bombato
        c.aggiungi(v, [[i, i + 1, m + i + 1, m + i]], crosta)
    c.aggiungi(v, [[n, m - 1, 2 * m - 1, m + n]], taglio)   # facce del taglio
    c.aggiungi(v, [[m - 1, 0, m, 2 * m - 1]], taglio)
    # bordino di crosta sopra e sotto (anello sottile) per staccare la pasta
    for z in (0.0, H):
        pts = [(x * 1.005, y * 1.005, z) for x, y in bordo]
        pts2 = [(x * 0.92, y * 0.92, z + (0.002 if z > 0 else -0.002)) for x, y in bordo]
        for i in range(n):
            q = [pts[i], pts[i + 1], pts2[i + 1], pts2[i]]
            c.aggiungi(q if z > 0 else list(reversed(q)), [[0, 1, 2, 3]], crosta, contorno=False)
    c = _salda_tieni(c)
    return c.appoggia().contorna(0.012)


def _salda_tieni(c):
    """Come _salda ma conserva i flag di contorno (le facce senza contorno restano tali)."""
    flags = list(c.bordo)
    n = _salda(c, 1e-5)
    if len(n.f) == len(flags):
        n.bordo = flags
    return n


def ananas():
    """Ananas a uovo, a rombi gialli e ambra, con il ciuffo verde."""
    c = Costruttore()
    giallo = materiale("ananas", "sole", rough=0.6)
    ambra = materiale("ananas_rombi", "crosta", rough=0.6)
    foglia = materiale("ciuffo", "anguria_chiara", rough=0.6)
    foglia2 = materiale("ciuffo_scuro", "anguria_scura", rough=0.6)
    prof = [(0.0, 0.0), (0.03, 0.11), (0.1, 0.17), (0.2, 0.19), (0.3, 0.18), (0.38, 0.14), (0.43, 0.08), (0.45, 0.0)]
    v, f = tornio(prof, 8, sfasa=0.0, torsione=0.5)
    for k, fa in enumerate(f):
        anello_j = k // 8
        c.aggiungi([v[i] for i in fa], [list(range(len(fa)))], giallo if (k + anello_j) % 2 == 0 else ambra)
    c = _salda(c)
    for i in range(7):
        a = 360 * i / 7
        incl = 20 if i % 2 else 35
        h = 0.26 if i % 2 else 0.2
        vs, fs = prisma([(-0.035, 0), (0.035, 0), (0.0, h)], 0.015)
        c.aggiungi(vs, fs, foglia if i % 2 else foglia2, M=T((0, 0, 0.42)) @ Rz(a) @ Rx(incl))
    return c.appoggia().contorna(0.012)


def uova(rotte=False):
    """Cartone da 6 uova (2 x 3) nella vaschetta; con rotte=True tre uova sono una frittata."""
    c = Costruttore()
    vasch = materiale("vaschetta", "vaschetta", rough=0.9)
    guscio = materiale("uovo", "uovo", rough=0.5)
    tuorlo = materiale("tuorlo", "sole", rough=0.25)
    chiaro = materiale("albume", "#FFFBF2", rough=0.2)
    vs, fs = scatola(0.5, 0.34, 0.1)
    c.aggiungi(vs, fs, vasch, M=T((0, 0, 0.05)))
    vs, fs = scatola(0.52, 0.36, 0.02)
    c.aggiungi(vs, fs, vasch, M=T((0, 0, 0.1)))
    # coperchio aperto ribaltato dietro
    vs, fs = scatola(0.5, 0.04, 0.3)
    c.aggiungi(vs, fs, vasch, M=T((0, 0.2, 0.22)) @ Rx(-15))
    rotte_idx = {0, 2, 4} if rotte else set()
    k = 0
    for j in (-0.08, 0.08):
        for i in (-0.16, 0.0, 0.16):
            if k in rotte_idx:
                # guscio rotto (due mezze coppe) e tuorlo sull'albume
                vs, fs = cilindro(8, 0.06, 0.045, 0.04)
                c.aggiungi(vs, fs, guscio, M=T((i, j, 0.13)))
                vs, fs = cilindro(10, 0.075, 0.07, 0.012)
                c.aggiungi(vs, fs, chiaro, M=T((i + 0.01, j, 0.155)) @ Sc(1.0, 0.8, 1), contorno=False)
                vs, fs = sfera(8, 4, 0.035)
                c.aggiungi(vs, fs, tuorlo, M=T((i + 0.015, j, 0.162)) @ Sc(1, 1, 0.6), contorno=False)
            else:
                vs, fs = tornio([(0, 0), (0.02, 0.05), (0.07, 0.065), (0.12, 0.055), (0.16, 0.03), (0.18, 0)], 8)
                c.aggiungi(vs, fs, guscio, M=T((i, j, 0.07)))
            k += 1
    if rotte:
        # macchia gialla colata sul bordo
        vs, fs = cilindro(8, 0.06, None, 0.01)
        c.aggiungi(vs, fs, tuorlo, M=T((-0.2, -0.175, 0.075)) @ Rx(90) @ Sc(1, 1.1, 1), contorno=False)
    return c.appoggia().contorna(0.012)


# ---------------------------------------------------------------------------
# OSTACOLI E PERSONAGGI DI STRADA
# ---------------------------------------------------------------------------
def tombino():
    """Tombino: disco di 0,8 leggermente rialzato con la griglia a croce."""
    c = Costruttore()
    ghisa = materiale("tombino", "pietra", rough=0.5, metal=0.3)
    grata = materiale("grata", "grata", rough=0.5, metal=0.3)
    vs, fs = cilindro(16, 0.4, 0.38, 0.05)
    c.aggiungi(vs, fs, ghisa, M=T((0, 0, 0.025)))
    for a in (0, 90):
        vs, fs = scatola(0.7, 0.06, 0.025)
        c.aggiungi(vs, fs, grata, M=T((0, 0, 0.06)) @ Rz(a), contorno=False)
    for x in (-0.18, 0.18):
        for a in (0, 90):
            vs, fs = scatola(0.04, 0.5 if abs(x) < 0.2 else 0.4, 0.02)
            c.aggiungi(vs, fs, grata, M=Rz(a) @ T((x, 0, 0.058)), contorno=False)
    return c.appoggia().contorna(0.012)


def gradino():
    """Gradino di pietra alto 0,25 su tutta la larghezza della via (9 m), con lo spigolo smussato."""
    c = Costruttore()
    pietra = materiale("gradino", "lastricato", rough=0.85)
    spigolo = materiale("gradino_spigolo", "marciapiede", rough=0.85)
    prof = [(-0.25, 0), (0.25, 0), (0.25, 0.2), (0.2, 0.25), (-0.25, 0.25)]
    vs, fs = prisma(prof, 9.0)
    c.aggiungi(vs, fs, pietra, M=Rz(90) @ Ry(0))
    # giunti fra i conci: sottili scanalature scure
    giunto = materiale("fuga", "fuga", rough=0.9)
    for x in (-3.0, -1.2, 0.9, 2.7):
        vs, fs = scatola(0.03, 0.51, 0.252)
        c.aggiungi(vs, fs, giunto, M=T((x, 0, 0.125)), contorno=False)
    vs, fs = scatola(9.0, 0.06, 0.02)
    c.aggiungi(vs, fs, spigolo, M=T((0, 0.21, 0.24)), contorno=False)
    return c.appoggia().contorna(0.02)


def cassetta():
    """Cassetta di frutta in legno 0,7 x 0,5 piena di arance."""
    c = Costruttore()
    legno = materiale("legno", "legno", rough=0.8)
    scuro = materiale("legno_scuro", "legno_scuro", rough=0.8)
    arancia = materiale("arancia", "arancia", rough=0.5)
    foglia = materiale("fogliolina", "anguria_chiara", rough=0.6)
    vs, fs = scatola(0.66, 0.46, 0.03)
    c.aggiungi(vs, fs, scuro, M=T((0, 0, 0.03)))
    for z in (0.07, 0.19):          # due doghe per lato
        for y in (-0.235, 0.235):
            vs, fs = scatola(0.7, 0.03, 0.09)
            c.aggiungi(vs, fs, legno, M=T((0, y, z)))
        for x in (-0.335, 0.335):
            vs, fs = scatola(0.03, 0.44, 0.09)
            c.aggiungi(vs, fs, legno, M=T((x, 0, z)))
    for x in (-0.33, 0.33):         # spigoli più scuri
        for y in (-0.23, 0.23):
            vs, fs = scatola(0.045, 0.045, 0.26)
            c.aggiungi(vs, fs, scuro, M=T((x, y, 0.13)))
    random.seed(3)
    for i in range(4):
        for j in range(3):
            x, y = -0.225 + 0.15 * i, -0.14 + 0.14 * j
            z = 0.2 + random.uniform(0, 0.04)
            vs, fs = ico(1, 0.075)
            c.aggiungi(vs, fs, arancia, M=T((x, y, z)))
            if (i + j) % 3 == 0:
                vs, fs = prisma([(-0.02, 0), (0.02, 0), (0, 0.06)], 0.01)
                c.aggiungi(vs, fs, foglia, M=T((x, y, z + 0.07)) @ Ry(60), contorno=False)
    return c.appoggia().contorna(0.012)


POSE_VIGILE = ["fermo", "alt", "fischia", "salta"]


def vigile(posa="fermo"):
    """Vigile a pedina alto 1,5: divisa blu notte, casco bianco, guanti bianchi, fischietto."""
    c = Costruttore()
    divisa = materiale("divisa", "notte", rough=0.7)
    bianco = materiale("bianco", "crema", rough=0.5)
    pelle = materiale("pelle", "pelle", rough=0.7)
    fischietto = materiale("fischietto", "sole", rough=0.3, metal=0.3)
    nero = materiale("occhi", "ombra", rough=0.4)
    cintura = materiale("cintura", "crema", rough=0.5)
    M = Matrix.Identity(4)
    guance, mano_dx, mano_sx = 0.4, None, None
    if posa == "salta":
        M = T((0.45, 0, 0.35)) @ Ry(-18)
    # corpo a pedina: base, gonna, busto, spalle
    corpo = [(0.0, 0.0), (0.0, 0.3), (0.06, 0.3), (0.12, 0.24), (0.5, 0.2), (0.85, 0.22), (0.98, 0.17), (1.02, 0.0)]
    vs, fs = tornio(corpo, 10)
    c.aggiungi(vs, fs, divisa, M=M)
    vs, fs = anello(0.5, 0.205, 0.56, 0.21, 10, False, False)
    c.aggiungi(vs, fs, cintura, M=M @ Sc(1.02, 1.02, 1), contorno=False)
    # testa, occhi, naso, guance
    Mt = M @ T((0, 0, 1.17))
    vs, fs = sfera(10, 6, 0.17)
    c.aggiungi(vs, fs, pelle, M=Mt)
    for sx in (-1, 1):
        vs, fs = ico(0, 0.022)
        c.aggiungi(vs, fs, nero, M=Mt @ T((sx * 0.06, 0.155, 0.03)), contorno=False)
    vs, fs = ico(0, 0.035)
    c.aggiungi(vs, fs, pelle, M=Mt @ T((0, 0.17, -0.01)))
    g = 1.0 if posa == "fischia" else 0.4
    for sx in (-1, 1):
        vs, fs = ico(1, 0.07)
        c.aggiungi(vs, fs, materiale("guance", "#F7A58F", rough=0.7), M=Mt @ T((sx * 0.1 * (0.7 + 0.3 * g), 0.1 + 0.03 * g, -0.05)) @ Sc(g, g, g))
    # fischietto in bocca
    vs, fs = scatola(0.04, 0.09, 0.04)
    c.aggiungi(vs, fs, fischietto, M=Mt @ T((0, 0.19 + 0.02 * g, -0.07)))
    # casco bianco con la tesa, portato all'indietro: dall'alto (camera di gioco a 55°)
    # si devono vedere occhi, guance e fischietto, non solo la calotta
    Mc = Mt @ T((0, -0.03, 0.02)) @ Rx(22)
    vs, fs = tornio([(0.0, 0.18), (0.08, 0.175), (0.16, 0.13), (0.2, 0.06), (0.205, 0.0)], 10)
    c.aggiungi(vs, fs, bianco, M=Mc @ T((0, 0, 0.03)))
    vs, fs = cilindro(10, 0.2, 0.19, 0.025)
    c.aggiungi(vs, fs, bianco, M=Mc @ T((0, 0.01, 0.04)))
    # braccia con i guanti bianchi
    spalle = [M @ Vector((-0.24, 0, 0.88)), M @ Vector((0.24, 0, 0.88))]
    if posa == "fermo":
        mani = [M @ Vector((-0.3, 0.05, 0.45)), M @ Vector((0.3, 0.05, 0.45))]
    elif posa == "alt":
        mani = [M @ Vector((-0.3, 0.05, 0.45)), M @ Vector((0.34, 0.42, 1.28))]   # mano alzata davanti: «alt!»
    elif posa == "fischia":
        mani = [M @ Vector((-0.42, 0.05, 0.62)), M @ Vector((0.42, 0.05, 0.62))]
    else:  # salta, spaventato: braccia in alto
        mani = [M @ Vector((-0.5, 0.0, 1.35)), M @ Vector((0.5, 0.0, 1.35))]
    for sp, mn in zip(spalle, mani):
        polo = Vector((sp.x * 2, -0.3, -1))
        gom, mn2 = ik(sp, mn, 0.27, 0.27, polo)
        vs, fs = tubo([sp, gom, mn2], [0.07, 0.06, 0.055], 6)
        c.aggiungi(vs, fs, divisa)
        vs, fs = ico(1, 0.075)
        c.aggiungi(vs, fs, bianco, M=T(mn2))
    return c.contorna(0.016)


POSE_PICCIONE = ["a_terra", "ali_su", "ali_giu"]


def piccione(posa="a_terra"):
    """Piccione grigio col collo cangiante viola e verde; ali chiuse o in volo."""
    c = Costruttore()
    grigio = materiale("piccione", "pietra", rough=0.7)
    chiaro = materiale("piccione_chiaro", "#A9A9B8", rough=0.7)
    viola = materiale("collo_viola", "viola", rough=0.35)
    verde = materiale("collo_verde", "salvia", rough=0.35)
    becco = materiale("becco", "arancia", rough=0.5)
    occhio = materiale("occhi", "ombra", rough=0.4)
    zampa = materiale("zampe", "corallo", rough=0.6)
    vola = posa != "a_terra"
    M = T((0, 0, 0.12 if vola else 0.0))
    # corpo ovale (asse lungo +y), coda a ventaglio
    vs, fs = sfera(8, 6, 1.0)
    c.aggiungi(vs, fs, grigio, M=M @ T((0, 0, 0.13)) @ Rx(-12 if not vola else 0) @ Sc(0.09, 0.15, 0.085))
    vs, fs = prisma([(-0.04, 0), (0.04, 0), (0.07, -0.13), (-0.07, -0.13)], 0.015)
    c.aggiungi(vs, fs, chiaro, M=M @ T((0, -0.12, 0.14)) @ Rx(-90 - (8 if vola else 20)))
    # collo a due colori e testa
    vs, fs = anello(0.0, 0.07, 0.07, 0.055, 8, True, True)
    c.aggiungi(vs, fs, viola, M=M @ T((0, 0.1, 0.17)) @ Rx(30))
    vs, fs = anello(0.07, 0.055, 0.11, 0.045, 8, True, True)
    c.aggiungi(vs, fs, verde, M=M @ T((0, 0.1, 0.17)) @ Rx(30))
    Mh = M @ T((0, 0.17, 0.29))
    vs, fs = sfera(8, 5, 0.055)
    c.aggiungi(vs, fs, grigio, M=Mh)
    vs, fs = cilindro(4, 0.014, 0.0, 0.05)
    c.aggiungi(vs, fs, becco, M=Mh @ T((0, 0.065, -0.01)) @ Rx(-80))
    for sx in (-1, 1):
        vs, fs = ico(0, 0.012)
        c.aggiungi(vs, fs, occhio, M=Mh @ T((sx * 0.045, 0.025, 0.015)), contorno=False)
    # ali: piatte, chiuse sui fianchi o aperte (su/giù)
    ala = [(0.0, -0.06), (0.0, 0.07), (0.12, 0.05), (0.22, -0.02), (0.26, -0.1), (0.1, -0.12)]
    for sx in (-1, 1):
        if posa == "a_terra":
            Ma = M @ T((sx * 0.075, 0.0, 0.15)) @ Sc(sx, 1, 1) @ Ry(80) @ Rz(-10)
            sc_ = Sc(0.55, 1.0, 1.0)
        else:
            ang = 40 if posa == "ali_su" else -30
            Ma = M @ T((sx * 0.06, 0.02, 0.17)) @ Sc(sx, 1, 1) @ Ry(-ang)
            sc_ = Sc(1.0, 1.0, 1.0)
        pts = [(x, y, 0.0) for x, y in ala]
        n = len(pts)
        v2 = [tuple(Vector(p)) for p in pts] + [(x, y, 0.015) for x, y, _ in pts]
        f2 = [list(range(n)), list(reversed(range(n, 2 * n)))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        c.aggiungi(v2, f2, chiaro, M=Ma @ sc_)
    # zampette (sollevate in volo)
    for sx in (-1, 1):
        if vola:
            vs, fs = asta((sx * 0.03, -0.03, 0.08 + 0.12), (sx * 0.03, -0.1, 0.03 + 0.12), 0.012, 4)
        else:
            vs, fs = asta((sx * 0.03, 0.0, 0.07), (sx * 0.035, 0.01, 0.0), 0.012, 4)
        c.aggiungi(vs, fs, zampa, contorno=False)
    return c.contorna(0.008)


# ---------------------------------------------------------------------------
# BANCARELLA COL VENDITORE (il davanti guarda -Y, verso chi passa)
# ---------------------------------------------------------------------------
POSE_VENDITORE = ["riposo", "carica", "lancio"]


def bancarella(posa="riposo", tenda=("corallo", "crema")):
    """Banco di legno 2,2 x 0,9 con il tendone a strisce e il venditore che lancia (3 pose del braccio)."""
    c = Costruttore()
    legno = materiale("legno", "legno", rough=0.8)
    scuro = materiale("legno_scuro", "legno_scuro", rough=0.8)
    s1 = materiale("tenda_" + tenda[0], tenda[0], rough=0.7)
    s2 = materiale("tenda_" + tenda[1], tenda[1], rough=0.7)
    W, D, H = 2.2, 0.9, 0.9
    # banco: piano, fronte a doghe, gambe
    vs, fs = scatola(W + 0.1, D + 0.1, 0.06)
    c.aggiungi(vs, fs, legno, M=T((0, 0, H)))
    for k, z in enumerate((0.2, 0.45, 0.7)):
        vs, fs = scatola(W, 0.04, 0.2)
        c.aggiungi(vs, fs, legno if k % 2 == 0 else scuro, M=T((0, -D / 2, z)))
    for x in (-W / 2, W / 2):
        vs, fs = scatola(0.06, D, 0.08)
        c.aggiungi(vs, fs, scuro, M=T((x, 0, 0.1)))
    # pali del tendone (davanti più bassi, dietro più alti)
    for x in (-W / 2 + 0.03, W / 2 - 0.03):
        for y, h in ((-D / 2 - 0.05, 2.1), (D / 2 + 0.25, 2.5)):
            vs, fs = scatola(0.07, 0.07, h)
            c.aggiungi(vs, fs, scuro, M=T((x, y, h / 2)))
    # tendone inclinato: 6 strisce alternate, con la balza a festoni davanti
    n = 6
    y0, z0, y1, z1 = -D / 2 - 0.35, 2.05, D / 2 + 0.3, 2.55
    for i in range(n):
        xa = -W / 2 - 0.15 + (W + 0.3) * i / n
        xb = -W / 2 - 0.15 + (W + 0.3) * (i + 1) / n
        mat = s1 if i % 2 == 0 else s2
        v = [(xa, y0, z0), (xb, y0, z0), (xb, y1, z1), (xa, y1, z1),
             (xa, y0, z0 + 0.04), (xb, y0, z0 + 0.04), (xb, y1, z1 + 0.04), (xa, y1, z1 + 0.04)]
        f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        c.aggiungi(v, f, mat)
        # festone: trapezio con la punta arrotondata (prisma sottile)
        xm = (xa + xb) / 2
        fest = [(xa - xm, 0), (xb - xm, 0), ((xb - xm) * 0.7, -0.16), (0, -0.22), ((xa - xm) * 0.7, -0.16)]
        vs, fs = prisma(fest, 0.03)
        c.aggiungi(vs, fs, mat, M=T((xm, y0, z0 + 0.02)))
    # merce sul banco: angurie, arance, pagnotte
    an_s = materiale("anguria_scura", "anguria_scura", rough=0.45)
    ar = materiale("arancia", "arancia", rough=0.5)
    pane = materiale("baguette", "baguette", rough=0.75)
    for x in (-0.75, -0.4):
        vs, fs = sfera(8, 5, 1.0)
        c.aggiungi(vs, fs, an_s, M=T((x, -0.1, H + 0.17)) @ Sc(0.22, 0.16, 0.15))
    for i in range(6):
        vs, fs = ico(1, 0.08)
        c.aggiungi(vs, fs, ar, M=T((0.05 + 0.16 * (i % 3), -0.2 + 0.16 * (i // 3), H + 0.1)))
    for i in range(3):
        vs, fs = tornio([(-0.25, 0), (-0.2, 0.05), (0, 0.065), (0.2, 0.05), (0.25, 0)], 6)
        c.aggiungi(vs, fs, pane, M=T((0.75, -0.25 + 0.17 * i, H + 0.08)) @ Rz(15) @ Ry(90))
    # venditore dietro il banco (pedina con grembiule) e il braccio destro che lancia
    pelle = materiale("pelle", "pelle", rough=0.7)
    camicia = materiale("camicia", tenda[0], rough=0.7)
    grembiule = materiale("grembiule", "crema", rough=0.7)
    capelli = materiale("capelli", "ombra", rough=0.8)
    Mv = T((0.0, 0.62, 0.0))
    vs, fs = tornio([(0.0, 0.0), (0.0, 0.26), (0.5, 0.22), (1.15, 0.24), (1.32, 0.17), (1.38, 0.0)], 10)
    c.aggiungi(vs, fs, camicia, M=Mv)
    vs, fs = prisma([(-0.2, 0.6), (0.2, 0.6), (0.18, 1.15), (-0.18, 1.15)], 0.02)
    c.aggiungi(vs, fs, grembiule, M=Mv @ T((0, -0.245, 0)))
    Mt = Mv @ T((0, 0, 1.55))
    vs, fs = sfera(10, 6, 0.18)
    c.aggiungi(vs, fs, pelle, M=Mt)
    vs, fs = tornio([(0.0, 0.18), (0.08, 0.17), (0.15, 0.12), (0.19, 0.0)], 10)
    c.aggiungi(vs, fs, capelli, M=Mt @ T((0, 0.03, 0.0)) @ Rx(-15))
    vs, fs = ico(0, 0.035)
    c.aggiungi(vs, fs, pelle, M=Mt @ T((0, -0.18, -0.01)))
    for sx in (-1, 1):
        vs, fs = ico(0, 0.022)
        c.aggiungi(vs, fs, materiale("occhi", "ombra", rough=0.4), M=Mt @ T((sx * 0.065, -0.16, 0.04)), contorno=False)
    # baffoni
    vs, fs = scatola(0.16, 0.04, 0.035)
    c.aggiungi(vs, fs, capelli, M=Mt @ T((0, -0.18, -0.06)), contorno=False)
    # braccio sinistro appoggiato al banco
    sp = Mv @ Vector((-0.27, 0, 1.18))
    gom, mn = ik(sp, Mv @ Vector((-0.35, -0.5, 0.98)), 0.3, 0.3, Vector((-1, 0, -0.5)))
    vs, fs = tubo([sp, gom, mn], [0.07, 0.06, 0.055], 6)
    c.aggiungi(vs, fs, camicia)
    vs, fs = ico(1, 0.07)
    c.aggiungi(vs, fs, pelle, M=T(mn))
    # braccio destro: riposo (giù), carica (indietro in alto), lancio (avanti verso la strada)
    sp = Mv @ Vector((0.27, 0, 1.18))
    bers = {"riposo": Vector((0.4, -0.35, 0.98)), "carica": Vector((0.45, 0.4, 1.7)),
            "lancio": Vector((0.32, -0.6, 1.55))}[posa]
    gom, mn = ik(sp, Mv @ bers, 0.3, 0.3, Vector((1, 0.3, -0.6)))
    vs, fs = tubo([sp, gom, mn], [0.07, 0.06, 0.055], 6)
    c.aggiungi(vs, fs, camicia)
    vs, fs = ico(1, 0.07)
    c.aggiungi(vs, fs, pelle, M=T(mn))
    return c.contorna(0.02)


# ---------------------------------------------------------------------------
# VIA DEL MERCATO MODULARE (blocchi larghi 9: carreggiata 6,6 + due marciapiedi da 1,2)
# ---------------------------------------------------------------------------
MEZZA = 3.3        # mezza carreggiata
MARC = 1.2         # larghezza del marciapiede
FACCIATE = ["rosa", "sole", "salvia", "crema", "turchese"]


def linea_media(tipo):
    """Linea mediana del modulo, ricampionata ogni 0,5 m (punti 2D)."""
    fine = []
    if tipo == "curva-s":
        # «esse» di cambio corsia: entra al centro ed esce spostata di 2,5 m a destra,
        # sempre in direzione +Y (il blocco seguente si affianca con lo stesso scarto)
        D = 2.5
        for i in range(1601):
            t = i / 1600
            fine.append(Vector((D * (t - math.sin(2 * math.pi * t) / (2 * math.pi)), 16 * t)))
    elif tipo == "gomito":
        r, y0 = 4.6, 5.5
        for i in range(551):
            fine.append(Vector((0, y0 * i / 550)))
        for i in range(1, 301):
            a = math.pi - (math.pi / 2) * i / 300
            fine.append(Vector((r + r * math.cos(a), y0 + r * math.sin(a))))
        for i in range(1, 551):
            fine.append(Vector((r + 5.5 * i / 550, y0 + r)))
    else:
        for i in range(1601):
            fine.append(Vector((0, 16 * i / 1600)))
    # ricampiona per lunghezza d'arco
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


def telai(pts):
    """Per ogni punto: tangente e normale verso destra."""
    out = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = (b - a).normalized()
        out.append((pts[i], t, Vector((t.y, -t.x))))
    return out


def dist_linea(p, pts):
    p = Vector(p)
    best = 1e9
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        best = min(best, (a + ab * t - p).length)
    return best


def si_toccano(A, B):
    """Due poligoni convessi 2D si sovrappongono? (teorema dell'asse separatore)"""
    for P in (A, B):
        for i in range(len(P)):
            e = P[(i + 1) % len(P)] - P[i]
            asse = Vector((-e.y, e.x))
            pa = [asse.dot(q) for q in A]
            pb = [asse.dot(q) for q in B]
            if max(pa) <= min(pb) + 1e-6 or max(pb) <= min(pa) + 1e-6:
                return False
    return True


def punto(fr, u, z):
    p, t, n = fr
    q = p + n * u
    return (q.x, q.y, z)


def casa(c, larg, prof, piani, colore, M, seme, piede=0.0):
    """Casa a 2-4 piani: facciata colorata (verso -Y locale), tetto a coppi, finestre con le persiane."""
    rnd = random.Random(seme)
    fac = materiale("facciata_" + colore, colore, rough=0.85)
    tetto = materiale("coppi", "corallo", rough=0.7)
    tetto2 = materiale("coppi_scuri", "coppo_scuro", rough=0.7)
    vetro = materiale("finestra", "ombra", rough=0.3)
    pers = materiale("persiane", "persiana", rough=0.7)
    porta = materiale("porta", "legno_scuro", rough=0.8)
    zocc = materiale("zoccolo", "pietra", rough=0.9)
    hp = 1.7
    H = 0.4 + piani * hp
    vs, fs = scatola(larg, prof, H)
    c.aggiungi(vs, fs, fac, M=M @ T((0, prof / 2, H / 2)))
    vs, fs = scatola(larg + 0.02, prof + 0.02, 0.4 + piede)
    c.aggiungi(vs, fs, zocc, M=M @ T((0, prof / 2, (0.4 - piede) / 2)), contorno=False)
    # tetto a capanna (colmo parallelo alla via), con la gronda sporgente
    sp, ht = 0.25, 1.0
    prof_t = [(-sp, 0), (prof + sp, 0), (prof / 2, ht)]
    v = [(-larg / 2 - 0.1, y - 0.0, H + z) for y, z in prof_t] + [(larg / 2 + 0.1, y, H + z) for y, z in prof_t]
    f = [[0, 2, 1], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]]
    c.aggiungi(v, f, tetto, M=M @ T((0, 0, -0.05)))
    # file di coppi più scuri sullo spiovente davanti
    for k in range(1, 4):
        tt = k / 4
        y = -sp + (prof / 2 + sp) * tt
        z = H - 0.05 + ht * tt + 0.015
        vs, fs = scatola(larg + 0.2, 0.06, 0.03)
        c.aggiungi(vs, fs, tetto2, M=M @ T((0, y, z)) @ Rx(-math.degrees(math.atan2(ht, prof / 2 + sp))), contorno=False)
    vs, fs = scatola(larg + 0.24, 0.12, 0.08)
    c.aggiungi(vs, fs, tetto2, M=M @ T((0, prof / 2, H + ht - 0.04)), contorno=False)
    # finestre (piani alti) e porta (pianterreno), appena staccate dal muro
    nf = max(1, int(larg / 1.25))
    for p in range(piani):
        z = 0.4 + p * hp + hp * 0.5
        for k in range(nf):
            x = -larg / 2 + larg * (k + 0.5) / nf
            if p == 0 and k == nf // 2:
                c.aggiungi(*quad((x - 0.3, -0.02, 0.4), (x + 0.3, -0.02, 0.4), (x + 0.3, -0.02, 1.55), (x - 0.3, -0.02, 1.55)), porta, M=M, contorno=False)
                continue
            w2, h2 = 0.26, 0.42
            c.aggiungi(*quad((x - w2, -0.02, z - h2), (x + w2, -0.02, z - h2), (x + w2, -0.02, z + h2), (x - w2, -0.02, z + h2)), vetro, M=M, contorno=False)
            if rnd.random() < 0.8:
                for sx in (-1, 1):
                    xa, xb = x + sx * w2, x + sx * (w2 + 0.24)
                    a, b = (xa, xb) if sx > 0 else (xb, xa)
                    c.aggiungi(*quad((a, -0.03, z - h2), (b, -0.03, z - h2), (b, -0.03, z + h2), (a, -0.03, z + h2)), pers, M=M, contorno=False)
    return H


def via(tipo):
    """Modulo di via: rettilineo, curva-s, gomito, scalinata, molo, arrivo."""
    c = Costruttore()
    rnd = random.Random({"rettilineo": 1, "curva-s": 2, "gomito": 3, "scalinata": 4, "molo": 5, "arrivo": 6}[tipo])
    pts = linea_media(tipo)
    fr = telai(pts)
    pietre = [materiale("lastricato", "lastricato", rough=0.9), materiale("lastricato_2", "#BFAE96", rough=0.9),
              materiale("lastricato_3", "#D2C3AC", rough=0.9)]
    fuga = materiale("fuga", "fuga", rough=0.95)
    marc = [materiale("marciapiede", "marciapiede", rough=0.9), materiale("marciapiede_2", "#CDBCA2", rough=0.9)]
    cordolo = materiale("cordolo", "#B5A48A", rough=0.9)
    gradone = materiale("gradoni", "marciapiede", rough=0.9)
    alzata = materiale("alzata", "#B5A48A", rough=0.9)
    acqua = materiale("acqua", "turchese", rough=0.15)
    assi = [materiale("assi", "legno", rough=0.8), materiale("assi_2", "#A06C3E", rough=0.8)]
    legno_scuro = materiale("legno_scuro", "legno_scuro", rough=0.8)

    def quota(s):
        """Altezza del piano stradale (solo la scalinata scende: 8 gradoni da 0,25)."""
        if tipo != "scalinata":
            return 0.0
        k = max(0, min(8, math.floor((s - 2.0) / 1.5) + 1))
        return 2.0 - 0.25 * k

    n = len(fr) - 1
    passo = 0.5
    u0 = MEZZA + MARC
    for i in range(n):
        a, b = fr[i], fr[i + 1]
        s_m = (i + 0.5) * passo
        z = quota(s_m)
        if tipo == "scalinata" and 2.0 <= s_m <= 14.0:
            # gradoni a tutta larghezza (carreggiata e marciapiedi)
            c.aggiungi(*quad(punto(a, -u0, z), punto(a, u0, z), punto(b, u0, z), punto(b, -u0, z)), gradone, contorno=False)
            z_prima = quota(s_m - passo)
            if z_prima > z + 1e-6:
                c.aggiungi(*quad(punto(a, -u0, z), punto(a, u0, z), punto(a, u0, z_prima), punto(a, -u0, z_prima)), alzata, contorno=False)
            if quota(s_m + passo) < z - 1e-6 or s_m + passo > 14.0:
                # spigolo del gradone (lato a valle), con il contorno scuro per leggerlo dall'alto
                pa = (a[0].lerp(b[0], 0.75), a[1], a[2])
                c.aggiungi(*quad(punto(pa, -u0, z + 0.03), punto(pa, u0, z + 0.03), punto(b, u0, z + 0.03), punto(b, -u0, z + 0.03)), alzata, contorno=False)
                c.aggiungi(*quad(punto(b, -u0, z - 0.25 if s_m + passo <= 14.0 else z - 0.25), punto(b, u0, z - 0.25), punto(b, u0, z + 0.03), punto(b, -u0, z + 0.03)), alzata, contorno=False)
            for sx in (-1, 1):   # fianchi esterni fino a terra
                c.aggiungi(*quad(punto(a, sx * u0, 0), punto(b, sx * u0, 0), punto(b, sx * u0, z), punto(a, sx * u0, z)), alzata, contorno=False)
            continue
        if tipo == "molo":
            # assi di legno trasversali con le fessure, sopra l'acqua
            c.aggiungi(*quad(punto(a, -3.6, 0.3), punto(a, 3.6, 0.3), punto(b, 3.6, 0.3), punto(b, -3.6, 0.3)), legno_scuro, contorno=False)
            for k2, (sa, sb) in enumerate(((0.03, 0.47),)):
                pa = (a[0].lerp(b[0], sa), a[1], a[2])
                pb = (a[0].lerp(b[0], sb), a[1], a[2])
                c.aggiungi(*quad(punto(pa, -3.6, 0.36), punto(pa, 3.6, 0.36), punto(pb, 3.6, 0.36), punto(pb, -3.6, 0.36)), assi[i % 2], contorno=False)
                c.aggiungi(*quad(punto(pa, -3.6, 0.3), punto(pa, -3.6, 0.36), punto(pb, -3.6, 0.36), punto(pb, -3.6, 0.3)), assi[i % 2], contorno=False)
                c.aggiungi(*quad(punto(pb, 3.6, 0.3), punto(pb, 3.6, 0.36), punto(pa, 3.6, 0.36), punto(pa, 3.6, 0.3)), assi[i % 2], contorno=False)
            continue
        # carreggiata: base delle fughe e pietre irregolari sfalsate a file alterne
        c.aggiungi(*quad(punto(a, -MEZZA, z), punto(a, MEZZA, z), punto(b, MEZZA, z), punto(b, -MEZZA, z)), fuga, contorno=False)
        lp = 0.66
        off = (lp / 2) if i % 2 else 0.0
        u = -MEZZA - off
        while u < MEZZA - 1e-6:
            ua, ub = max(u, -MEZZA), min(u + lp, MEZZA)
            if ub - ua > 0.12:
                g = [rnd.uniform(0.03, 0.07) for _ in range(4)]
                ta, tb = g[0] / passo, 1 - g[1] / passo
                pa = (a[0].lerp(b[0], ta), a[1].lerp(b[1], ta), a[2].lerp(b[2], ta))
                pb = (a[0].lerp(b[0], tb), a[1].lerp(b[1], tb), a[2].lerp(b[2], tb))
                zz = z + 0.03
                c.aggiungi(*quad(punto(pa, ua + g[2], zz), punto(pa, ub - g[3], zz), punto(pb, ub - g[2], zz), punto(pb, ua + g[3], zz)),
                           pietre[rnd.randrange(3)], contorno=False)
            u += lp
        # marciapiedi rialzati con il cordolo
        zm = z + 0.14
        for sx in (-1, 1):
            ui, ue = sx * MEZZA, sx * u0
            q = [punto(a, ui, zm), punto(a, ue, zm), punto(b, ue, zm), punto(b, ui, zm)]
            c.aggiungi(q if sx > 0 else list(reversed(q)), [[0, 1, 2, 3]], marc[i % 2], contorno=False)
            q = [punto(a, ui, z), punto(b, ui, z), punto(b, ui, zm), punto(a, ui, zm)]
            c.aggiungi(q if sx > 0 else list(reversed(q)), [[0, 1, 2, 3]], cordolo, contorno=False)
    # fondo sotto tutto (chiude i buchi fra le case)
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    bx0, bx1, by0, by1 = min(xs) - 7.5, max(xs) + 7.5, min(ys), max(ys)
    if tipo == "gomito":
        by1 = max(ys) + 7.5
    if tipo == "molo":
        c.aggiungi(*quad((bx0, by0, 0), (bx1, by0, 0), (bx1, by1, 0), (bx0, by1, 0)), acqua, contorno=False)
        # pali, bitte, casse di pesce e un lampione
        for s_i in range(0, n + 1, 4):
            for sx in (-1, 1):
                p, t, nn = fr[s_i]
                q = p + nn * sx * 3.65
                vs, fs = cilindro(6, 0.14, None, 0.55)
                c.aggiungi(vs, fs, legno_scuro, M=T((q.x, q.y, 0.275)))
        for s_i, sx in ((6, -1), (18, 1), (26, -1)):
            p, t, nn = fr[s_i]
            q = p + nn * sx * 3.25
            vs, fs = cilindro(8, 0.13, 0.1, 0.3)
            c.aggiungi(vs, fs, materiale("bitta", "ombra", rough=0.5), M=T((q.x, q.y, 0.51)))
            vs, fs = cilindro(8, 0.17, None, 0.06)
            c.aggiungi(vs, fs, materiale("bitta", "ombra", rough=0.5), M=T((q.x, q.y, 0.69)))
        pesce = materiale("pesce", "#A9B4C2", rough=0.4, metal=0.2)
        ghiaccio = materiale("ghiaccio", "crema", rough=0.3)
        for (s_i, sx, rz) in ((10, 1, 10), (11, 1, -5), (22, -1, 20)):
            p, t, nn = fr[s_i]
            q = p + nn * sx * 2.7
            Mcs = T((q.x, q.y, 0.36)) @ Rz(rz)
            vs, fs = scatola(0.7, 0.5, 0.28)
            c.aggiungi(vs, fs, assi[0], M=Mcs @ T((0, 0, 0.14)))
            vs, fs = scatola(0.62, 0.42, 0.02)
            c.aggiungi(vs, fs, ghiaccio, M=Mcs @ T((0, 0, 0.29)), contorno=False)
            for k in range(3):
                vs, fs = sfera(6, 4, 1.0)
                c.aggiungi(vs, fs, pesce, M=Mcs @ T((0, -0.13 + 0.13 * k, 0.33)) @ Rz(8 * k) @ Sc(0.25, 0.05, 0.04))
                vs, fs = prisma([(0, 0), (0.08, 0.06), (0.08, -0.06)], 0.02)
                c.aggiungi(vs, fs, pesce, M=Mcs @ T((0.27, -0.13 + 0.13 * k, 0.33)) @ Rz(8 * k) @ Rx(90))
        return c.contorna(0.03)
    c.aggiungi(*quad((bx0, by0, -0.02), (bx1, by0, -0.02), (bx1, by1, -0.02), (bx0, by1, -0.02)), fuga, contorno=False)

    # case lungo i due lati: larghezze che riempiono il modulo, facciata verso la via
    L = n * passo
    lati = (-1, 1)
    alt_case = {}
    occupati = []
    for sx in lati:
        s = 0.0
        k = 0
        while s < L - 0.5:
            w = rnd.uniform(2.6, 3.8)
            if L - (s + w) < 2.0:
                w = L - s
            sc_ = s + w / 2
            i_c = min(n, max(0, round(sc_ / passo)))
            p, t, nn = fr[i_c]
            prof = 3.0
            centro = p + nn * sx * (u0 + 0.02)
            # orientamento: x locale lungo la via, +y locale lontano dalla via (facciata verso la via)
            xl = Vector((t.x, t.y, 0))
            yl = Vector((nn.x * sx, nn.y * sx, 0))
            M = Matrix(((xl.x, yl.x, 0, centro.x), (xl.y, yl.y, 0, centro.y), (0, 0, 1, 0), (0, 0, 0, 1)))
            specchio = M.to_3x3().determinant() < 0
            if specchio:
                M = M @ Sc(-1, 1, 1)
            ok = True
            for xx in (-w / 2, 0, w / 2):
                for yy in (0.1, prof):
                    q = M @ Vector((xx, yy, 0))
                    if dist_linea(q.xy, pts) < u0 - 0.05:
                        ok = False
            rett = [(M @ Vector((xx, yy, 0))).xy for xx, yy in ((-w / 2 + 0.05, 0), (w / 2 - 0.05, 0), (w / 2 - 0.05, prof), (-w / 2 + 0.05, prof))]
            if ok and any(si_toccano(rett, r2) for r2 in occupati):
                ok = False
            if ok:
                occupati.append(rett)
                piani = rnd.choice((2, 3, 3, 4)) if tipo != "arrivo" else 3
                colore = FACCIATE[(k * 2 + (0 if sx < 0 else 3) + rnd.randrange(2)) % 5]
                zb = quota(sc_)
                cc = Costruttore()
                Hc = casa(cc, w - 0.06, prof, piani, colore, Matrix.Identity(4), rnd.randrange(1000), piede=zb)
                if specchio:    # lo specchio inverte le facce: ripristino l'ordine
                    cc.f = [list(reversed(fa)) for fa in cc.f]
                c.unisci(cc, M=T((0, 0, zb)) @ M)
                alt_case[(sx, k)] = (centro, Hc + zb)
            s += w
            k += 1
    # panni stesi attraverso la via (rettilineo e curva)
    if tipo in ("rettilineo", "curva-s"):
        filo = materiale("filo", "ombra", rough=0.6)
        i_c = round(n * 0.62)
        p, t, nn = fr[i_c]
        za = 3.9
        A = p - nn * u0
        B = p + nn * u0
        vs, fs = asta((A.x, A.y, za), (B.x, B.y, za - 0.15), 0.02, 4)
        c.aggiungi(vs, fs, filo, contorno=False)
        colori = ["corallo", "crema", "turchese", "sole", "rosa"]
        for k, uu in enumerate((-2.6, -1.4, -0.2, 1.1, 2.3)):
            q = p + nn * uu
            zz = za - 0.15 * (uu + u0) / (2 * u0)
            hcl = 0.6 if k % 2 else 0.45
            vs, fs = scatola(0.55, 0.03, hcl)
            ang = math.degrees(math.atan2(nn.y, nn.x))
            c.aggiungi(vs, fs, materiale("panno_" + colori[k], colori[k], rough=0.8),
                       M=T((q.x, q.y, zz - hcl / 2)) @ Rz(ang))
    # arrivo: linea a scacchi, striscione su due pali e gong d'ottone a lato
    if tipo == "arrivo":
        bianco = materiale("scacchi_chiari", "crema", rough=0.6)
        nero = materiale("scacchi_scuri", "ombra", rough=0.6)
        yl = 10.0
        for r in range(2):
            for k in range(12):
                x0 = -MEZZA + 2 * MEZZA * k / 12
                x1 = -MEZZA + 2 * MEZZA * (k + 1) / 12
                y0 = yl + 0.275 * r
                c.aggiungi(*quad((x0, y0, 0.045), (x1, y0, 0.045), (x1, y0 + 0.275, 0.045), (x0, y0 + 0.275, 0.045)),
                           bianco if (k + r) % 2 == 0 else nero, contorno=False)
        palo = materiale("palo", "notte", rough=0.6)
        for x in (-u0 + 0.35, u0 - 0.35):
            vs, fs = cilindro(8, 0.08, None, 4.6)
            c.aggiungi(vs, fs, palo, M=T((x, yl + 0.27, 2.3 + 0.14)))
        # striscione: 2 file x 14 quadri
        for r in range(2):
            for k in range(14):
                x0 = -u0 + 0.35 + (2 * u0 - 0.7) * k / 14
                x1 = -u0 + 0.35 + (2 * u0 - 0.7) * (k + 1) / 14
                vs, fs = scatola(x1 - x0, 0.05, 0.35)
                c.aggiungi(vs, fs, bianco if (k + r) % 2 == 0 else nero,
                           M=T(((x0 + x1) / 2, yl + 0.27, 4.0 + 0.35 * r)), contorno=False)
        vs, fs = scatola(2 * u0 - 0.7, 0.07, 0.72)
        c.aggiungi(vs, fs, palo, M=T((0, yl + 0.27, 4.17 + 0.0)) @ Sc(1, 1, 1.02), contorno=True)
        # gong: telaio di legno, disco d'ottone con l'umbone, mazzuolo
        ottone = materiale("ottone", "sole", rough=0.25, metal=0.8)
        legno = materiale("legno", "legno", rough=0.8)
        gx, gy = u0 - 0.6, yl + 1.6
        for x in (-0.85, 0.85):
            vs, fs = scatola(0.12, 0.12, 2.2)
            c.aggiungi(vs, fs, legno, M=T((gx + x, gy, 1.1 + 0.14)))
        vs, fs = scatola(1.95, 0.14, 0.14)
        c.aggiungi(vs, fs, legno, M=T((gx, gy, 2.3 + 0.14)))
        vs, fs = cilindro(16, 0.65, None, 0.06)
        c.aggiungi(vs, fs, ottone, M=T((gx, gy, 1.4 + 0.14)) @ Rx(90))
        vs, fs = cilindro(12, 0.22, 0.15, 0.06)
        c.aggiungi(vs, fs, ottone, M=T((gx, gy - 0.05, 1.4 + 0.14)) @ Rx(90))
        for x in (-0.35, 0.35):
            vs, fs = asta((gx + x, gy, 2.25 + 0.14), (gx + x * 0.6, gy, 1.98 + 0.14), 0.015, 4)
            c.aggiungi(vs, fs, materiale("filo", "ombra", rough=0.6), contorno=False)
        vs, fs = asta((gx + 0.8, gy - 0.5, 0.9), (gx + 0.3, gy - 0.5, 1.6), 0.03, 6)
        c.aggiungi(vs, fs, legno)
        vs, fs = sfera(8, 5, 0.11)
        c.aggiungi(vs, fs, materiale("mazzuolo", "corallo", rough=0.7), M=T((gx + 0.3, gy - 0.5, 1.6)))
    return c.contorna(0.035)


# ---------------------------------------------------------------------------
# Elenco dei modelli
# ---------------------------------------------------------------------------
def costruisci_tutto():
    """Restituisce: modelli semplici {nome: Costruttore} e modelli con pose {nome: {posa: Costruttore}}."""
    semplici = {
        "anguria": anguria(), "anguria-spaccata": anguria_spaccata(), "baguette": baguette(),
        "formaggio": formaggio(), "ananas": ananas(), "uova": uova(), "uova-rotte": uova(True),
        "tombino": tombino(), "gradino": gradino(), "cassetta": cassetta(),
    }
    for tp in ("rettilineo", "curva-s", "gomito", "scalinata", "molo", "arrivo"):
        semplici["via-" + tp] = via(tp)
    con_pose = {
        "protagonista": {p: protagonista(p) for p in POSE_PILOTA},
        "vigile": {p: vigile(p) for p in POSE_VIGILE},
        "piccione": {p: piccione(p) for p in POSE_PICCIONE},
        "bancarella": {p: bancarella(p) for p in POSE_VENDITORE},
        "bancarella-turchese": {p: bancarella(p, ("turchese", "crema")) for p in POSE_VENDITORE},
    }
    # origine alla base: la stessa traslazione per tutte le pose (quella della posa di base)
    for nome, pose in con_pose.items():
        base = next(iter(pose.values()))
        z = min(p[2] for p, fa in _vertici_non_contorno(base))
        for c in pose.values():
            c.appoggia(z)
    for nome, c in semplici.items():
        if nome.startswith("via-"):
            # i blocchi di via: il piano stradale più basso a quota 0 (l'acqua per il molo)
            z = min(p[2] for p, fa in _vertici_non_contorno(c))
            c.appoggia(max(z, -0.05) if nome != "via-molo" else 0.0)
    return semplici, con_pose


PRODOTTI = ("anguria", "anguria-spaccata", "baguette", "formaggio", "ananas", "uova", "uova-rotte")


def _vertici_non_contorno(c):
    """Vertici delle facce che non sono contorno (per appoggiare a terra la parte visibile)."""
    out = []
    for fa, mi in zip(c.f, c.m):
        if c.mats[mi].name != "contorno":
            for i in fa:
                out.append((c.v[i], fa))
    return out


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli affiancati (luce a tre punti, sfondo neutro)
# ---------------------------------------------------------------------------
def render_modelli(semplici, con_pose):
    sc = svuota_scena()
    mondo(sc, "#ECEAF0", 0.45)
    c = Costruttore()
    pav = materiale("pavimento", "#ECEAF0", rough=0.95)
    ped = materiale("pedana_vetrina", "#DEDAE6", rough=0.95)
    c.aggiungi(*scatola(80, 80, 0.1), pav, M=T((0, 0, -0.05)), contorno=False)
    c.aggiungi(*scatola(13.4, 3.2, 0.4), ped, M=T((0, 3.6, 0.2)), contorno=False)    # pedane dei blocchi
    c.aggiungi(*scatola(13.4, 3.4, 1.0), ped, M=T((0, 6.9, 0.5)), contorno=False)
    oggetto(c.mesh("vetrina"))
    m = {}

    def mesh_di(nome, c):
        if nome not in m:
            m[nome] = c.mesh(nome)
        return m[nome]

    # dietro, su due pedane: i sei blocchi di via in scala 3:20
    k = 0.15
    for tp, x, y, z, dx in (("rettilineo", -4.3, 2.4, 0.4, 0), ("curva-s", 0.0, 2.4, 0.4, -0.2), ("scalinata", 4.3, 2.4, 0.4, 0),
                            ("gomito", -4.6, 5.5, 1.0, -0.4), ("molo", 0.0, 5.5, 1.0, 0), ("arrivo", 4.3, 5.5, 1.0, 0)):
        nome = "via-" + tp
        oggetto(mesh_di(nome, semplici[nome]), T((x + dx, y, z + 0.01)) @ Sc(k, k, k))
    # seconda fila: bancarelle, vigile, piccioni, gradino e tombino
    # (vigile e piccioni hanno il davanti verso +Y: si girano verso la camera, che guarda da -Y)
    yb = 0.6
    oggetto(mesh_di("banc", con_pose["bancarella"]["lancio"]), T((-5.1, yb + 0.1, 0)) @ Rz(-20) @ Sc(0.75, 0.75, 0.75))
    oggetto(mesh_di("banc_t", con_pose["bancarella-turchese"]["carica"]), T((-3.0, yb + 0.2, 0)) @ Rz(-10) @ Sc(0.75, 0.75, 0.75))
    oggetto(mesh_di("vig_alt", con_pose["vigile"]["alt"]), T((-1.25, yb, 0)) @ Rz(155))
    oggetto(mesh_di("vig_fis", con_pose["vigile"]["fischia"]), T((-0.15, yb - 0.1, 0)) @ Rz(170))
    oggetto(mesh_di("vig_sal", con_pose["vigile"]["salta"]), T((1.0, yb + 0.15, 0)) @ Rz(190))
    for i, p in enumerate(POSE_PICCIONE):
        oggetto(mesh_di("pic_" + p, con_pose["piccione"][p]),
                T((2.45 + 0.75 * i, yb - 0.2 + 0.1 * i, 0.35 * (i > 0))) @ Rz(150) @ Sc(2.2, 2.2, 2.2))
    oggetto(mesh_di("gradino", semplici["gradino"]), T((5.2, yb + 0.95, 0)) @ Sc(0.17, 1, 1))
    oggetto(mesh_di("tombino", semplici["tombino"]), T((5.75, yb - 0.05, 0)) @ Sc(1.1, 1.1, 1.1))
    # terza fila: il carrello col pilota in sei pose
    for i, (p, rz) in enumerate((("dritto", -30), ("sinistra_40", -30), ("destra_20", -30), ("due_ruote", -30),
                                 ("salto", -30), ("ribaltone", -10))):
        x = -5.2 + 1.85 * i + (0.1 if p == "ribaltone" else 0)
        oggetto(mesh_di("pil_" + p, con_pose["protagonista"][p]), T((x, -2.0, 0)) @ Rz(rz) @ Sc(0.8, 0.8, 0.8))
    # davanti: i prodotti (ingranditi x1,6) e la cassetta
    kp = 1.6
    for i, n in enumerate(PRODOTTI + ("cassetta",)):
        rz = {"baguette": 30, "anguria": 20, "anguria-spaccata": -10, "uova": -15, "uova-rotte": 15,
              "formaggio": -30, "cassetta": -20}.get(n, 0)
        kk = 1.2 if n == "cassetta" else kp
        oggetto(mesh_di(n, semplici[n]), T((-5.3 + 1.5 * i, -4.4, 0)) @ Rz(rz) @ Sc(kk, kk, kk))
    # luce a tre punti
    luce("principale", 2.6, "#FFF6EA", direzione=(-0.45, 0.6, -0.75), ang=6)
    luce("riempimento", 1.0, "#E6F0FF", direzione=(0.8, 0.5, -0.35), ang=20)
    luce("controluce", 1.6, "#FFFFFF", direzione=(0.1, -0.85, -0.5), ang=10)
    camera(sc, (0, -22.4, 26.2), (0, 2.0, 0.6), orto=13.4)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale, come sul telefono
# ---------------------------------------------------------------------------
def disco_ombra(x, y, r, alpha=0.45):
    """Ombra-bersaglio a terra che indica dove atterra un prodotto lanciato."""
    mat = bpy.data.materials.get("ombra_bersaglio")
    if mat is None:
        mat = bpy.data.materials.new("ombra_bersaglio")
        mat.use_nodes = True
        b = mat.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = lineare("ombra")
        b.inputs["Alpha"].default_value = alpha
        b.inputs["Roughness"].default_value = 1.0
    me = bpy.data.meshes.new("ombra")
    vs, fs = cilindro(16, r, None, 0.005)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    oggetto(me, T((x, y, 0.05)) @ Sc(1, 0.8, 1))


def render_scena(semplici, con_pose):
    sc = svuota_scena()
    mondo(sc, "#CFE3F2", 0.5)
    m = {}

    def mesh_di(nome, c):
        if nome not in m:
            m[nome] = c.mesh(nome)
        return m[nome]

    # tre blocchi di via uno dopo l'altro: rettilineo, rettilineo con l'arrivo lontano... qui: rettilineo, curva
    oggetto(mesh_di("via-rettilineo", semplici["via-rettilineo"]), T((0, -16, 0)))
    oggetto(mesh_di("via-rettilineo2", semplici["via-rettilineo"]), T((0, 0, 0)))
    oggetto(mesh_di("via-curva-s", semplici["via-curva-s"]), T((0, 16, 0)))
    # bancarelle sui marciapiedi, col fronte verso la via
    oggetto(mesh_di("banc_l", con_pose["bancarella"]["lancio"]), T((-3.55, 5.0, 0.14)) @ Rz(90))
    oggetto(mesh_di("banc_r", con_pose["bancarella-turchese"]["carica"]), T((3.55, 11.5, 0.14)) @ Rz(-90))
    oggetto(mesh_di("banc_l2", con_pose["bancarella-turchese"]["riposo"]), T((-3.55, 16.5, 0.14)) @ Rz(90))
    # il carrello in presa su due ruote, l'anguria lanciata che arriva alla mano
    oggetto(mesh_di("pil", con_pose["protagonista"]["due_ruote"]), T((-0.3, 2.6, 0.03)) @ Rz(0))
    # i prodotti in volo non proiettano l'ombra del sole (sarebbe una seconda macchia spostata):
    # sotto ciascuno c'è solo il disco d'ombra, come nel gioco, che dice dove sta il prodotto
    in_volo = []
    in_volo.append(oggetto(mesh_di("anguria", semplici["anguria"]), T((0.95, 3.9, 1.25)) @ Ry(25) @ Rz(30)))
    disco_ombra(0.95, 3.9, 0.35)
    # baguette in volo dalla bancarella di sinistra
    in_volo.append(oggetto(mesh_di("baguette", semplici["baguette"]), T((-1.6, 6.6, 2.0)) @ Rz(40) @ Ry(-20)))
    disco_ombra(-1.6, 6.6, 0.42)
    # formaggio lanciato da destra
    in_volo.append(oggetto(mesh_di("formaggio", semplici["formaggio"]), T((1.6, 10.2, 1.7)) @ Rx(30) @ Rz(20)))
    disco_ombra(1.6, 10.2, 0.36)
    for ob in in_volo:
        ob.visible_shadow = False
    # ostacoli: tombino, cassetta, gradino, vigile più avanti, piccioni che si alzano
    oggetto(mesh_di("tombino", semplici["tombino"]), T((-1.5, 5.4, 0.03)))
    oggetto(mesh_di("cassetta", semplici["cassetta"]), T((2.2, 7.0, 0.03)) @ Rz(12))
    oggetto(mesh_di("uova", semplici["uova"]), T((-2.0, 9.0, 0.03)) @ Rz(-20) @ Sc(1.2, 1.2, 1.2))
    oggetto(mesh_di("vigile", con_pose["vigile"]["alt"]), T((-0.6, 15.0, 0.03)) @ Rz(180))   # oltre i festoni, che non lo coprano
    oggetto(mesh_di("ananas", semplici["ananas"]), T((1.8, 14.5, 0.03)) @ Rz(10) @ Sc(1.2, 1.2, 1.2))
    for i, (x, y, z, rz, p) in enumerate(((0.6, 17.0, 0.0, 200, "a_terra"), (1.3, 17.4, 0.0, 160, "a_terra"),
                                          (0.2, 18.0, 0.9, 150, "ali_su"), (1.0, 18.6, 1.4, 190, "ali_giu"),
                                          (1.8, 18.0, 1.1, 210, "ali_su"))):
        oggetto(mesh_di("pic_" + p, con_pose["piccione"][p]), T((x, y, z + 0.03)) @ Rz(rz) @ Sc(2.0, 2.0, 2.0))
    # luce di mattina tersa: sole alto da sinistra (ombre corte e nette verso destra) e cielo
    luce("sole", 3.6, "#FFF3E0", direzione=(0.3, 0.1, -0.95), ang=1.5)
    luce("cielo", 0.5, "#DDEBFF", direzione=(-0.4, 0.5, -0.75), ang=30)
    # camera dall'alto a 55°, inclinata in avanti («a volo di piccione»)
    bersaglio = Vector((0.0, 7.8, 0.0))
    el = rad(55)
    dist = 27.0
    pos = bersaglio - Vector((0, math.cos(el), -math.sin(el))) * dist
    cam = camera(sc, pos, bersaglio, lente=40)
    cam.data.sensor_fit = "VERTICAL"
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def esporta(ob, nome, anima=False):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_animations=anima,
                              export_animation_mode="NLA_TRACKS" if anima else "ACTIONS",
                              export_morph=True, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def con_shape_key(nome, base, pose):
    """Oggetto con le pose come shape key (stessa topologia della posa di base)."""
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v), (nome, np)
            k = ob.shape_key_add(name=np, from_mix=False)
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta_prodotto(c, nome):
    """Prodotto con due animazioni (tracce NLA): «in_volo» gira su se stesso, «preso» rimbalza 1,2 -> 1."""
    ob = con_shape_key(nome, c, None)
    sc = bpy.context.scene
    ob.animation_data_create()
    # in volo: un giro completo in 24 fotogrammi (asse verticale + un po' di capriola)
    ob.rotation_euler = (0, 0, 0)
    ob.keyframe_insert("rotation_euler", frame=0)
    ob.rotation_euler = (2 * math.pi, 0, 2 * math.pi)
    ob.keyframe_insert("rotation_euler", frame=24)
    a1 = ob.animation_data.action
    a1.name = "in_volo"
    tr = ob.animation_data.nla_tracks.new()
    tr.name = "in_volo"
    tr.strips.new("in_volo", 0, a1)
    ob.animation_data.action = None
    ob.rotation_euler = (0, 0, 0)
    # preso: scala 1,2 -> 0,92 -> 1,04 -> 1
    for f, s in ((0, 1.2), (4, 0.92), (8, 1.04), (12, 1.0)):
        ob.scale = (s, s, s)
        ob.keyframe_insert("scale", frame=f)
    a2 = ob.animation_data.action
    a2.name = "preso"
    tr = ob.animation_data.nla_tracks.new()
    tr.name = "preso"
    tr.strips.new("preso", 0, a2)
    ob.animation_data.action = None
    ob.scale = (1, 1, 1)
    sc.frame_start, sc.frame_end = 0, 24
    return esporta(ob, nome, anima=True)


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    nuova_scena()
    semplici, con_pose = costruisci_tutto()
    render_modelli(semplici, con_pose)
    render_scena(semplici, con_pose)
    if SOLO_RENDER:
        return
    report = {}
    for nome, c in semplici.items():
        pulisci_oggetti()
        if nome in PRODOTTI:
            report[nome] = esporta_prodotto(c, nome)
        else:
            report[nome] = esporta(con_shape_key(nome, c, None), nome)
    for nome, pose in con_pose.items():
        pulisci_oggetti()
        nomi = list(pose)
        base = pose[nomi[0]]
        report[nome] = esporta(con_shape_key(nome, base, {n: pose[n] for n in nomi[1:]}), nome)
    print("TRIANGOLI:", report)


if __name__ == "__main__":
    main()
