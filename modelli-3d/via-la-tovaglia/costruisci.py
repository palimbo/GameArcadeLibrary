# -*- coding: utf-8 -*-
"""
Via la Tovaglia! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo-scena   # solo scena.png        (--solo-modelli: solo modelli.png)

Importandolo da un altro script non parte niente: si chiama nuova_scena() e poi le funzioni
dei modelli, che restituiscono un Costruttore (mesh con i materiali) già in posa.

Convenzioni: 1 unità = 1 unità della scheda (Fosco è alto 1,8, il tavolo tondo è largo 3).
+Z è l'alto; il giocatore guarda da -Y. Personaggi e gatto hanno il DAVANTI verso -Y, gli
oggetti che si inclinano cadono verso +X (specchiare per l'altro lato), la tovaglia si sfila
verso -Y. L'origine è alla base, al centro; quella delle tovaglie è a terra, al centro del tavolo.

Stile «Mattina di glicine»: facce piatte, colori pieni, bordo bianco sottile attorno alle
stoviglie (guscio di Solidify a normali invertite) per staccarle dalla stoffa. Il rosso fragola
è solo delle fragole e degli archi di pericolo.
Le pose con la stessa topologia diventano shape key (morph target) dello stesso .glb.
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
CAMPIONI = 16 if PROVA else 64
rad = math.radians
sin, cos, pi = math.sin, math.cos, math.pi

COL = {
    # palette «Mattina di glicine»
    "panna": "#FBF7F0", "glicine": "#B497D6", "lilla": "#CDB4DB", "prugna": "#7B4B94",
    "menta": "#6CC5A1", "prato": "#A8D98A", "celeste": "#8EC5E8", "pesca": "#F6A98B",
    "rosa": "#F4B6C2", "oro": "#E9C46A", "vino": "#B5446E", "inchiostro": "#2F2A3A",
    "fragola": "#E4576B",
    # propri dei modelli
    "pelle": "#F0C6A0", "calzoni": "#4A4458", "guanti": "#F6D55C", "vetro": "#DDF1F5",
    "bottiglia": "#4F8F6B", "minestra": "#F2A65A", "torta": "#FFF3E6", "argento": "#D5DCE4",
    "branzino": "#7FA9C2", "branzino_scuro": "#5C87A6", "legno": "#E3C9A8", "legno_2": "#D8BA95",
    "legno_scuro": "#BF9C76", "gatto": "#B8B4C4", "gatto_scuro": "#9A95AB", "lago": "#9BD3E0",
    "limone": "#F8E16C", "foglia": "#7DBE7A", "foglia_scura": "#5FA56B", "fiamma": "#FFB347",
    "fiamma_cuore": "#FFF0A8", "bianco": "#FFFFFF", "guancia": "#EFA99A", "castano": "#8A5A44",
    "biondo": "#D9A95C", "canuto": "#DAD6E2", "acqua": "#BDE3F2", "neve": "#F4F8FC",
    "abete": "#86BFA6", "bagnata": "#BDB0D0", "bagnata_2": "#9C8CB8",
}


def lineare(h):
    """Da colore esadecimale sRGB (o nome della palette) a RGBA lineare."""
    h = COL.get(h, h).lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def misto(a, b, t):
    """Colore esadecimale fra a (t = 0) e b (t = 1): serve ai fondali poco contrastati."""
    a, b = COL.get(a, a).lstrip("#"), COL.get(b, b).lstrip("#")
    return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


_MAT = {}


def materiale(nome, colore=None, rough=0.7, metal=0.0, emis=0.0, alpha=1.0):
    """Materiale Principled a colore pieno (riusato se esiste già)."""
    if nome in _MAT:
        return _MAT[nome]
    colore = colore or nome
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
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m


def vetro():
    return materiale("vetro", "vetro", rough=0.12, alpha=0.24)


def oro():
    return materiale("oro_lucido", "oro", rough=0.35, metal=0.25)


def materiale_contorno_render():
    """Contorno per Cycles: bianco solo dove la camera vede il retro del guscio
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
    em.inputs["Color"].default_value = lineare("bianco")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare("bianco")
    _MAT[nome] = m
    return m


def materiale_contorno_glb():
    """Contorno per i .glb: Principled bianco a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb", "bianco", rough=1.0)
    m.use_backface_culling = True
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce e materiali
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.mats, self.bordo = [], [], [], [], []
        self.uv = {}          # vertice -> (u, v), solo per la tovaglia

    def aggiungi(self, verts, facce, mat, M=None, contorno=True, uv=None):
        """mat: un materiale per tutte le facce, oppure una lista con un materiale per faccia."""
        o = len(self.v)
        for i, q in enumerate(uv or ()):
            self.uv[o + i] = q
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
        mat = mat if isinstance(mat, list) else [mat] * len(facce)
        for fa, mt in zip(facce, mat):
            if mt not in self.mats:
                self.mats.append(mt)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mt))
            self.bordo.append(contorno)
        return o

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore (con i suoi materiali e i flag di contorno)."""
        o = len(self.v)
        for i, q in altro.uv.items():
            self.uv[o + i] = q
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

    def contorna(self, spess, pari=True):
        """Contorno bianco: Solidify (offset +1, normali invertite, senza bordo) applicato
        alle sole facce marcate; del risultato si tiene il guscio esterno, materiale «contorno».
        pari = False sui pezzi con spigoli vivi (cocci): lo spessore uniforme farebbe le punte."""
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
        mod.use_even_offset = pari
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
        if self.uv:
            strato = me.uv_layers.new(name="UVMap")
            for giro in me.loops:
                strato.data[giro.index].uv = self.uv.get(giro.vertex_index, (0.0, 0.0))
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
    piatto < 1 schiaccia la sezione (nastri, baffi, code)."""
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



def girato(c, profilo, seg=12, M=None, contorno=True, sfasa=0.5):
    """Solido di rotazione a più colori. profilo = [(z, r, materiale)]: il materiale vale per la
    fascia che parte da quel punto (e per il tappo in cima se è l'ultimo)."""
    vs, fs = tornio([(p[0], p[1]) for p in profilo], seg, sfasa)
    mats = []
    if profilo[0][1] > 0:
        mats.append(profilo[0][2])
    for p in profilo[:-1]:
        mats += [p[2]] * seg
    if profilo[-1][1] > 0:
        mats.append(profilo[-1][2])
    c.aggiungi(vs, fs, mats, M=M, contorno=contorno)


def guscio(profilo, a0, a1, n, spess, frastaglio=0.0, seme=0):
    """Fetta di una superficie di rotazione, con lo spessore: cocci, veli, grembiuli, capelli.
    profilo = [(z, r)], angoli in gradi, frastaglio = quanto (in gradi) ballano i bordi."""
    rnd = random.Random(seme)
    R, K = len(profilo), n + 1
    v = []
    bordi = [(a0 + rnd.uniform(-1, 1) * frastaglio, a1 + rnd.uniform(-1, 1) * frastaglio) for _ in profilo]
    for strato in (0, 1):
        for (z, r), (b0, b1) in zip(profilo, bordi):
            rr = max(r - spess * strato, 0.004)
            for k in range(K):
                a = rad(b0 + (b1 - b0) * k / n)
                v.append((rr * cos(a), rr * sin(a), z + (spess * 0.6 if strato and r < 0.01 else 0)))
    N = R * K
    f = []
    for i in range(R - 1):
        for k in range(n):
            a, b, cc, d = i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k
            f.append([a, b, cc, d])
            f.append([N + d, N + cc, N + b, N + a])
        a, b = i * K, (i + 1) * K
        f.append([a, b, N + b, N + a])
        a, b = i * K + n, (i + 1) * K + n
        f.append([b, a, N + a, N + b])
    for k in range(n):
        f.append([k, N + k, N + k + 1, k + 1])
        a = (R - 1) * K + k
        f.append([a, a + 1, N + a + 1, N + a])
    return v, f


def striscia(punti, larghezza, verso):
    """Nastro sottile a una faccia sola (si vede dai due lati): punti centrali, larghezza, verso."""
    verso = Vector(verso).normalized()
    v, f = [], []
    n = len(punti)
    for i, p in enumerate(punti):
        w = larghezza[i] if hasattr(larghezza, "__len__") else larghezza
        v += [tuple(Vector(p) - verso * w / 2), tuple(Vector(p) + verso * w / 2)]
    for i in range(n - 1):
        f.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
    return v, f


def ellissoide(rx, ry, rz, seg=8, anelli=6):
    vs, fs = sfera(seg, anelli, 1.0)
    return [(x * rx, y * ry, z * rz) for x, y, z in vs], fs


def interpola(profilo, z):
    """Raggio di un profilo [(z, r, ...)] alla quota z."""
    if z <= profilo[0][0]:
        return profilo[0][1]
    for p, q in zip(profilo[:-1], profilo[1:]):
        if p[0] <= z <= q[0] and q[0] > p[0]:
            return p[1] + (q[1] - p[1]) * (z - p[0]) / (q[0] - p[0])
    return profilo[-1][1]


BORDO = 0.013      # spessore del bordo bianco delle stoviglie


def inclina(raggio_base, gradi):
    """Inclinazione verso +X attorno al bordo della base: la stessa rotazione che fa il canvas."""
    return attorno((raggio_base, 0, 0), Ry(gradi))


def liquido(profilo, z_fondo, z_pelo, gradi, z_max, seg=12, aria=0.94):
    """Liquido dentro un profilo [(z, r)], in coordinate dell'oggetto: il pelo resta orizzontale
    nel mondo anche se il recipiente è inclinato (sale dalla parte verso cui pende)."""
    tg = math.tan(rad(gradi))
    v, f = [], []
    livelli = (0.0, 0.35, 0.7, 1.0)
    for t in livelli:
        for k in range(seg):
            a = 2 * pi * (k + 0.5) / seg
            zt = z_pelo
            for _ in range(8):
                zt = 0.5 * zt + 0.5 * (z_pelo + interpola(profilo, zt) * aria * cos(a) * tg)
            zt = max(z_fondo + 0.01, min(z_max, zt))
            z = z_fondo + (zt - z_fondo) * t
            r = interpola(profilo, z) * aria
            v.append((r * cos(a), r * sin(a), z))
    for i in range(len(livelli) - 1):
        for k in range(seg):
            j = (k + 1) % seg
            f.append([i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k])
    f.append(list(reversed(range(seg))))
    o = len(v)
    cima = v[-seg:]
    v.append(tuple(sum(p[i] for p in cima) / seg for i in range(3)))
    for k in range(seg):
        f.append([o - seg + k, o - seg + (k + 1) % seg, o])
    return v, f


# ---------------------------------------------------------------------------
# STOVIGLIE E PORTATE (origine sotto la base, inclinate verso +X)
# ---------------------------------------------------------------------------
def piatto():
    """Piatto piano, diametro 0,7, col filo celeste."""
    c = Costruttore()
    p, f = materiale("panna"), materiale("celeste")
    girato(c, [(0, 0.19, p), (0.03, 0.21, p), (0.075, 0.35, f), (0.095, 0.35, f), (0.088, 0.30, p),
               (0.062, 0.235, f), (0.058, 0.215, p), (0.05, 0.0, p)], 16)
    return c.contorna(BORDO)


PROF_COPPA = [(0.33, 0.03), (0.37, 0.10), (0.44, 0.155), (0.52, 0.17), (0.62, 0.155), (0.70, 0.135)]


def calice(gradi=0):
    """Calice alto 0,7: vetro trasparente, vino che resta in piano."""
    c = Costruttore()
    v, vino, b = vetro(), materiale("vino", rough=0.25, emis=0.22), materiale("vetro_bordo", "bianco", rough=0.2)
    M = inclina(0.15, gradi)
    girato(c, [(0, 0.15, b), (0.018, 0.155, b), (0.045, 0.035, v), (0.10, 0.022, v), (0.28, 0.022, v),
               (0.33, 0.03, v)], 12, M=M, contorno=False)
    vs, fs = tornio(PROF_COPPA, 12)
    c.aggiungi(vs, fs[1:-1], v, M=M, contorno=False)          # la coppa è aperta
    vs, fs = liquido(PROF_COPPA, 0.35, 0.545, gradi, 0.69)
    c.aggiungi(vs, fs, vino, M=M, contorno=False)
    # orlo chiaro: è quello che fa leggere il vetro sulla stoffa
    giro = [(0.137 * cos(2 * pi * k / 12 + pi / 12), 0.137 * sin(2 * pi * k / 12 + pi / 12), 0.70) for k in range(13)]
    vs, fs = tubo(giro, 0.011, 4)
    c.aggiungi(vs, fs, b, M=M, contorno=False)
    # riflesso verticale sulla coppa, dal lato della luce
    vs, fs = guscio([(0.42, 0.153), (0.52, 0.178), (0.62, 0.163)], 222, 238, 1, 0.006)
    c.aggiungi(vs, fs, b, M=M, contorno=False)
    return c


PROF_BOTTIGLIA = [(0, 0.125), (0.02, 0.14), (0.50, 0.14), (0.60, 0.10), (0.66, 0.05), (0.84, 0.045)]


def bottiglia(gradi=0):
    """Bottiglia di vino alta 0,9 con l'etichetta crema."""
    c = Costruttore()
    v, e = materiale("bottiglia", rough=0.25), materiale("etichetta", "torta")
    M = inclina(0.125, gradi)
    girato(c, [(z, r, v) for z, r in PROF_BOTTIGLIA] + [(0.84, 0.055, materiale("prugna")),
               (0.90, 0.055, materiale("prugna"))], 12, M=M)
    vs, fs = guscio([(0.16, 0.146), (0.42, 0.146)], 195, 345, 5, 0.012)
    c.aggiungi(vs, fs, e, M=M, contorno=False)
    vs, fs = guscio([(0.20, 0.151), (0.24, 0.151)], 215, 325, 5, 0.012)
    c.aggiungi(vs, fs, materiale("oro"), M=M, contorno=False)
    vs, fs = guscio([(0.29, 0.151), (0.38, 0.151)], 245, 295, 3, 0.012)     # grappolo stilizzato
    c.aggiungi(vs, fs, materiale("glicine"), M=M, contorno=False)
    vs, fs = guscio([(0.08, 0.145), (0.5, 0.145)], 178, 188, 1, 0.01)       # riflesso
    c.aggiungi(vs, fs, materiale("riflesso_verde", misto("bottiglia", "bianco", 0.5)), M=M, contorno=False)
    return c.contorna(BORDO)


PROF_BROCCA = [(0, 0.15), (0.02, 0.165), (0.14, 0.25), (0.26, 0.275), (0.38, 0.24), (0.50, 0.155), (0.58, 0.14), (0.70, 0.175)]


def _beccuccio(vs):
    """Tira verso +X l'orlo della brocca."""
    out = []
    for x, y, z in vs:
        if z > 0.55 and x > 0:
            k = (z - 0.55) / 0.15 * max(0.0, x / math.hypot(x, y)) ** 3
            x, y, z = x + 0.11 * k, y * (1 - 0.35 * k), z + 0.03 * k
        out.append((x, y, z))
    return out


def brocca(gradi=0):
    """Brocca panciuta celeste con manico (-X) e beccuccio (+X); dentro, l'acqua."""
    c = Costruttore()
    a, b = materiale("celeste"), materiale("panna")
    M = inclina(0.15, gradi)
    prof = [(z, r, b if 0.13 < z < 0.2 else a) for z, r in PROF_BROCCA]
    prof[-1] = (0.70, 0.175, b)
    prof += [(0.70, 0.155, b), (0.58, 0.12, b), (0.45, 0.16, b), (0.40, 0.0, b)]
    vs, fs = tornio([(p[0], p[1]) for p in prof], 14)
    mats = [a] + [m for p in prof[:-1] for m in [p[2]] * 14]
    c.aggiungi(_beccuccio(vs), fs, mats, M=M)
    vs, fs = tubo([(-0.15, 0, 0.62), (-0.30, 0, 0.64), (-0.37, 0, 0.50), (-0.35, 0, 0.34), (-0.24, 0, 0.24)],
                  [0.03, 0.035, 0.035, 0.032, 0.03], 6)
    c.aggiungi(vs, fs, b, M=M)
    interno = [(0.40, 0.14), (0.45, 0.16), (0.58, 0.12), (0.70, 0.155)]
    vs, fs = liquido(interno, 0.42, 0.60 if gradi < 20 else 0.62, gradi, 0.695, 14, aria=0.97)
    c.aggiungi(_beccuccio(vs), fs, materiale("acqua", rough=0.2), M=M, contorno=False)
    return c.contorna(BORDO)


def zuppiera(gradi=0):
    """Zuppiera rosa 0,8 x 0,5 col coperchio a pomello; inclinata, il coperchio scivola e si vede la minestra."""
    c = Costruttore()
    r, p = materiale("rosa"), materiale("panna")
    M = inclina(0.17, gradi)
    girato(c, [(0, 0.17, p), (0.04, 0.15, p), (0.06, 0.16, r), (0.14, 0.28, r), (0.25, 0.325, p), (0.29, 0.335, p),
               (0.29, 0.30, r), (0.22, 0.29, r), (0.12, 0.20, r), (0.10, 0.0, r)], 16, M=M)
    for sx in (-1, 1):
        vs, fs = tubo([(sx * 0.30, -0.07, 0.23), (sx * 0.39, -0.06, 0.25), (sx * 0.41, 0, 0.255), (sx * 0.39, 0.06, 0.25),
                       (sx * 0.30, 0.07, 0.23)], 0.026, 5)
        c.aggiungi(vs, fs, p, M=M)
    interno = [(0.10, 0.15), (0.12, 0.20), (0.22, 0.29), (0.29, 0.30)]
    vs, fs = liquido(interno, 0.12, 0.235, gradi, 0.305, 16)
    c.aggiungi(vs, fs, materiale("minestra", rough=0.35), M=M, contorno=False)
    # coperchio: scivola verso l'alto della pendenza e si apre
    ap = gradi / 30.0
    Mc = M @ T((-0.12 * ap, 0, 0.29)) @ attorno((-0.30, 0, 0), Ry(-26 * ap))
    girato(c, [(0, 0.325, p), (0.025, 0.325, r), (0.09, 0.25, r), (0.14, 0.13, r), (0.155, 0.04, p), (0.17, 0.035, p),
               (0.19, 0.06, p), (0.215, 0.055, p), (0.23, 0.0, p)], 16, M=Mc)
    return c.contorna(BORDO)


def fiamma(c, p, piega=0.0, scala=1.0, accesa=True):
    """Fiamma a goccia, sempre verso l'alto del mondo; piega = quanto la punta resta indietro."""
    prof = [(0, 0.0), (0.03, 0.036), (0.07, 0.042), (0.12, 0.022), (0.18, 0.0)]
    for col, k, dy in (("fiamma", 1.0, 0.0), ("fiamma_cuore", 0.6, -0.022)):
        vs, fs = tornio([(z * k * scala, r * k * scala) for z, r in prof], 6)
        vs = [(x - piega * (z / 0.18) ** 2, y + dy, z) for x, y, z in vs]
        c.aggiungi(vs, fs, materiale(col, col, emis=0.75), M=T(p), contorno=False)


def candelabro(gradi=0, accese=True):
    """Candelabro d'oro a tre bracci, alto 1 con le fiamme; le fiamme restano dritte."""
    c = Costruttore()
    o, cera = oro(), materiale("cera", "torta")
    M = inclina(0.19, gradi)
    girato(c, [(0, 0.19, o), (0.03, 0.19, o), (0.06, 0.10, o), (0.09, 0.045, o), (0.16, 0.032, o), (0.20, 0.06, o),
               (0.24, 0.032, o), (0.42, 0.028, o), (0.46, 0.055, o), (0.50, 0.03, o), (0.57, 0.03, o)], 10, M=M)
    for sx in (-1, 1):
        vs, fs = tubo([(0, 0, 0.33), (sx * 0.13, 0, 0.30), (sx * 0.25, 0, 0.34), (sx * 0.29, 0, 0.44), (sx * 0.29, 0, 0.50)],
                      0.026, 6)
        c.aggiungi(vs, fs, o, M=M)
    for x, z in ((-0.29, 0.49), (0, 0.56), (0.29, 0.49)):
        girato(c, [(0, 0.03, o), (0.025, 0.075, o), (0.045, 0.075, o)], 8, M=M @ T((x, 0, z)))
        girato(c, [(0.04, 0.042, cera), (0.23, 0.04, cera)], 8, M=M @ T((x, 0, z)))
        vs, fs = asta((x, 0, z + 0.22), (x, 0, z + 0.255), 0.007, 4)
        c.aggiungi(vs, fs, materiale("inchiostro"), M=M, contorno=False)
        if accese:
            fiamma(c, M @ Vector((x, 0, z + 0.235)), piega=0.05 * gradi / 30)
    return c.contorna(BORDO)


STRATI_TORTA = [(0.40, 0.22), (0.30, 0.20), (0.20, 0.18)]       # raggio e altezza


def fragola(c, p, s=1.0):
    vs, fs = tornio([(0, 0.0), (0.025 * s, 0.03 * s), (0.055 * s, 0.038 * s), (0.075 * s, 0.0)], 6)
    vs = [(x, y, 0.075 * s - z) for x, y, z in vs]
    c.aggiungi(vs, [list(reversed(fa)) for fa in fs], materiale("fragola", rough=0.4), M=T(p), contorno=False)
    vs, fs = cilindro(5, 0.022 * s, 0.0, 0.02 * s)
    c.aggiungi(vs, fs, materiale("foglia"), M=T(Vector(p) + Vector((0, 0, 0.08 * s))), contorno=False)


def strato_torta(i):
    """Uno dei tre strati (0 = sotto), con l'origine alla sua base: ogni strato oscilla per conto suo."""
    r, h = STRATI_TORTA[i]
    c = Costruttore()
    p, g = materiale("torta"), materiale("rosa")
    girato(c, [(0, r, g), (0.035, r, p), (h - 0.03, r, p), (h, r - 0.025, p)], 16)
    # colatura rosa a festoni attorno all'orlo
    n = 16
    v, f = [], []
    for k in range(n * 2 + 1):
        a = 2 * pi * k / (n * 2)
        giu = 0.035 + (0.05 if k % 4 in (1, 2) else 0.0)
        for z, rr in ((h - 0.02 - giu, r + 0.012), (h - 0.012, r + 0.012)):
            v.append((rr * cos(a), rr * sin(a), z))
    for k in range(n * 2):
        f.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
    c.aggiungi(v, f, g, contorno=False)
    if i < 2:
        nf = (10, 8)[i]
        rf = (r + STRATI_TORTA[i + 1][0]) / 2
        for k in range(nf):
            a = 2 * pi * (k + 0.25) / nf
            fragola(c, (rf * cos(a), rf * sin(a), h - 0.005))
    return c.contorna(BORDO)


def sposini():
    """I due sposini in cima alla torta, con l'archetto di glicine."""
    c = Costruttore()
    pelle = materiale("pelle")
    girato(c, [(0, 0.13, materiale("panna")), (0.02, 0.13, materiale("panna"))], 12)
    girato(c, [(0.02, 0.055, materiale("panna")), (0.13, 0.022, materiale("panna"))], 8, M=T((-0.048, 0, 0)))
    girato(c, [(0.02, 0.032, materiale("celeste")), (0.13, 0.028, materiale("celeste"))], 8, M=T((0.048, 0, 0)))
    for sx, col in ((-1, "castano"), (1, "inchiostro")):
        vs, fs = ico(1, 0.034)
        c.aggiungi(vs, fs, pelle, M=T((sx * 0.048, 0, 0.155)))
        vs, fs = ico(1, 0.036)
        c.aggiungi(vs, fs, materiale(col), M=T((sx * 0.048, 0.012, 0.168)))
    for k in range(9):
        a = pi * k / 8
        vs, fs = ico(0, 0.026)
        c.aggiungi(vs, fs, materiale("glicine") if k % 3 else materiale("foglia"),
                   M=T((0.115 * cos(a), 0.02, 0.05 + 0.20 * sin(a))), contorno=False)
    return c.contorna(0.008)


def torta(oscilla=(0, 0, 0)):
    """Torta intera; oscilla = inclinazione di ciascuno strato rispetto a quello sotto (gradi)."""
    c = Costruttore()
    M = Matrix.Identity(4)
    for i, g in enumerate(oscilla):
        M = M @ inclina(STRATI_TORTA[i][0] * (1 if g > 0 else -1), g)
        c.unisci(strato_torta(i), M)
        M = M @ T((0, 0, STRATI_TORTA[i][1]))
    c.unisci(sposini(), M)
    return c


def bicchiere(c, M):
    """Coppa da brindisi bassa: una delle sei della piramide."""
    v, b = vetro(), materiale("vetro_bordo", "bianco", rough=0.2)
    girato(c, [(0, 0.085, b), (0.014, 0.085, b), (0.03, 0.02, v), (0.09, 0.018, v)], 10, M=M, contorno=False)
    prof = [(0.09, 0.02), (0.12, 0.09), (0.17, 0.13), (0.24, 0.14)]
    vs, fs = tornio(prof, 10)
    c.aggiungi(vs, fs[1:-1], v, M=M, contorno=False)
    vs, fs = liquido(prof, 0.10, 0.19, 0, 0.23, 10)
    c.aggiungi(vs, fs, materiale("rosato", misto("rosa", "vino", 0.25), rough=0.25, emis=0.15), M=M, contorno=False)
    giro = [(0.141 * cos(2 * pi * (k + .5) / 10), 0.141 * sin(2 * pi * (k + .5) / 10), 0.24) for k in range(11)]
    vs, fs = tubo(giro, 0.010, 4)
    c.aggiungi(vs, fs, b, M=M, contorno=False)


def piramide(onda=0.0):
    """Piramide di 6 coppe (3 + 2 + 1); onda sposta i piani di lato quando traballa."""
    c = Costruttore()
    girato(c, [(0, 0.36, materiale("argento", rough=0.3, metal=0.2)), (0.02, 0.38, materiale("argento"))], 16,
           M=Sc(1.2, 0.5, 1))
    for piano, n in enumerate((3, 2, 1)):
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.285 + onda * piano * 0.04
            bicchiere(c, T((x, 0, 0.02 + piano * 0.245)) @ Ry(onda * 5 * piano))
    return c.contorna(BORDO)


def branzino(c, M):
    """Il pesce, lungo 0,75 lungo X, coricato sul fianco (origine al centro)."""
    b, s, p = materiale("branzino", rough=0.35), materiale("branzino_scuro", rough=0.35), materiale("pancia_pesce", misto("branzino", "bianco", 0.65))
    prof = [(-0.36, 0.0), (-0.31, 0.055), (-0.20, 0.10), (-0.04, 0.12), (0.10, 0.095), (0.24, 0.045), (0.28, 0.035)]
    vs, fs = tornio(prof, 10)
    R = Ry(90) @ Sc(0.62, 1, 1)                 # lungo X, più basso che largo
    mats = []
    for fa in fs:
        y = sum(vs[i][1] for i in fa) / len(fa)
        mats.append(p if y < -0.045 else s if y > 0.055 else b)
    c.aggiungi(vs, fs, mats, M=M @ R)
    vs, fs = prisma([(0.26, 0.0), (0.33, 0.035), (0.42, 0.13), (0.385, 0.0), (0.42, -0.13), (0.33, -0.035)], 0.03)
    c.aggiungi(vs, fs, s, M=M @ Rx(-90))
    vs, fs = prisma([(-0.12, 0.10), (-0.02, 0.19), (0.12, 0.16), (0.12, 0.08)], 0.022)
    c.aggiungi(vs, fs, s, M=M @ Rx(-90) @ Sc(1, 1, -1))
    vs, fs = prisma([(-0.10, -0.02), (0.03, -0.055), (0.03, 0.025)], 0.02)      # pinna sul fianco
    c.aggiungi(vs, fs, s, M=M @ T((0, 0, 0.078)) @ Rx(-90), contorno=False)
    vs, fs = ellissoide(0.026, 0.026, 0.014, 8, 4)
    c.aggiungi(vs, fs, materiale("bianco"), M=M @ T((-0.255, 0.018, 0.044)) @ Ry(-22), contorno=False)
    vs, fs = ellissoide(0.013, 0.013, 0.012, 6, 4)
    c.aggiungi(vs, fs, materiale("inchiostro"), M=M @ T((-0.258, 0.018, 0.054)), contorno=False)


def fetta_limone(c, M, r=0.075):
    girato(c, [(0, r, materiale("limone_buccia", "guanti")), (0.02, r, materiale("bianco")),
               (0.021, r * 0.85, materiale("limone")), (0.022, 0.0, materiale("limone"))], 10, M=M, contorno=False)


def vassoio():
    """Vassoio d'argento ovale col branzino, le fette di limone e il prezzemolo."""
    c = Costruttore()
    a, a2 = materiale("argento", rough=0.3, metal=0.2), materiale("argento_chiaro", misto("argento", "bianco", 0.6))
    vs, fs = tornio([(0, 0.36), (0.025, 0.38), (0.06, 0.47), (0.072, 0.47), (0.045, 0.37), (0.04, 0.0)], 16)
    mats = [a] + [m for m in (a, a, a2, a, a2) for _ in range(16)]
    c.aggiungi([(x * 1.06, y * 0.62, z) for x, y, z in vs], fs, mats)
    branzino(c, T((0, 0.0, 0.115)))
    for x, y, g in ((0.16, -0.17, 12), (0.03, -0.185, -8), (-0.11, -0.18, 10)):
        fetta_limone(c, T((x, y, 0.055)) @ Rx(24) @ Ry(g))
    for x, y in ((-0.31, -0.12), (0.30, -0.10), (-0.27, 0.15), (0.24, 0.16)):
        vs, fs = ico(0, 0.04)
        c.aggiungi(vs, fs, materiale("foglia"), M=T((x, y, 0.075)), contorno=False)
    return c.contorna(BORDO)


# --- versioni rotte: 4-5 cocci a terra; la macchia è un modello a parte ------------------------
def _coccio(c, pezzi, x, y, R):
    """Mette a terra un coccio: pezzi = [(verts, facce, materiale)], ruotati da R e appoggiati."""
    centro = [R @ Vector(p) for vs, _, _ in pezzi for p in vs]
    cx = (min(p.x for p in centro) + max(p.x for p in centro)) / 2
    cy = (min(p.y for p in centro) + max(p.y for p in centro)) / 2
    z = min(p.z for p in centro)
    M = T((x - cx, y - cy, 0.012 - z)) @ R
    for vs, fs, m in pezzi:
        c.aggiungi(vs, fs, m, M=M)


def piatto_rotto():
    c = Costruttore()
    p, f = materiale("panna"), materiale("celeste")
    base = [(0.03, 0.02), (0.032, 0.21), (0.075, 0.335)]
    filo = [(0.075, 0.335), (0.09, 0.355)]
    for k, (a0, a1, dx, dy, g) in enumerate(((95, 175, -0.20, 0.10, 8), (185, 262, -0.18, -0.15, -12), (272, 325, 0.05, -0.23, 15),
                                             (335, 400, 0.24, -0.02, -8), (48, 88, 0.09, 0.20, 20))):
        pezzi = [(*guscio(base, a0, a1, 4, 0.02, 5, k), p), (*guscio(filo, a0, a1, 4, 0.022, 2, k), f)]
        _coccio(c, pezzi, dx, dy, Rz(g))
    return c.contorna(BORDO, pari=False)


def calice_rotto():
    c = Costruttore()
    v, b = vetro(), materiale("vetro_bordo", "bianco", rough=0.2)
    piede = Costruttore()
    girato(piede, [(0, 0.15, b), (0.018, 0.155, b), (0.045, 0.035, v), (0.10, 0.022, v), (0.24, 0.022, v), (0.27, 0.0, v)], 12)
    R = Rz(25) @ Ry(100)
    q = [R @ Vector(p) for p in piede.v]
    c.unisci(piede, T((-0.24, 0.10, 0.012 - min(p.z for p in q))) @ R)
    cp = [p for p in PROF_COPPA[1:]]
    for k, (a0, a1, dx, dy, R) in enumerate(((200, 330, 0.16, 0.10, Rx(-75) @ Rz(5)), (240, 310, -0.08, -0.17, Rx(-82) @ Rz(0)),
                                             (235, 285, 0.27, -0.10, Rz(60) @ Rx(-80)), (250, 290, 0.10, -0.20, Rz(-40) @ Rx(-85)))):
        pr = cp if k < 2 else cp[1:4]
        pezzi = [(*guscio(pr, a0, a1, 4, 0.012, 10, k + 3), v)]
        if k < 2:
            pezzi.append((*guscio([(0.69, 0.140), (0.712, 0.142)], a0 + 8, a1 - 8, 4, 0.018), b))
        _coccio(c, pezzi, dx, dy, R)
    return c


def bottiglia_rotta():
    c = Costruttore()
    v, e, pr = materiale("bottiglia", rough=0.25), materiale("etichetta", "torta"), materiale("prugna")
    # fondo in piedi con l'orlo a denti
    girato(c, [(0, 0.125, v), (0.02, 0.14, v), (0.10, 0.14, v)], 12, M=T((-0.20, 0.10, 0.0)))
    for k in range(6):
        vs, fs = guscio([(0.09, 0.14), (0.14 + 0.10 * (k % 2) + 0.05 * (k % 3), 0.14)], 60 * k, 60 * k + 60, 2, 0.02, 9, k)
        c.aggiungi(vs, fs, v, M=T((-0.20, 0.10, 0.0)))
    # collo coricato
    collo = Costruttore()
    girato(collo, [(0.55, 0.12, v), (0.60, 0.10, v), (0.66, 0.05, v), (0.84, 0.045, v), (0.84, 0.055, pr), (0.90, 0.055, pr)], 10)
    c.unisci(collo, T((0.10, -0.12, 0.125)) @ Rz(-20) @ Ry(96) @ T((0, 0, -0.62)))
    # tre cocci del corpo, uno con l'etichetta
    for k, (a0, a1, z0, z1, dx, dy, R, et) in enumerate(((215, 325, 0.16, 0.42, 0.20, 0.14, Rz(15) @ Rx(-80), True),
                                                         (240, 300, 0.2, 0.4, -0.12, -0.18, Rz(50) @ Rx(-84), False),
                                                         (245, 300, 0.2, 0.36, 0.36, -0.02, Rz(-60) @ Rx(-86), False))):
        pezzi = [(*guscio([(z0, 0.14), ((z0 + z1) / 2, 0.14), (z1, 0.14)], a0, a1, 4, 0.02, 9, k + 20), v)]
        if et:
            pezzi.append((*guscio([(z0 + 0.03, 0.148), (z1 - 0.04, 0.148)], a0 + 14, a1 - 14, 4, 0.01, 3, 5), e))
        _coccio(c, pezzi, dx, dy, R)
    return c.contorna(BORDO, pari=False)


def brocca_rotta():
    c = Costruttore()
    a, b = materiale("celeste"), materiale("panna")
    girato(c, [(0, 0.15, a), (0.02, 0.165, a), (0.06, 0.195, a)], 12, M=T((-0.12, 0.12, 0)))
    for k in range(5):
        vs, fs = guscio([(0.055, 0.193), (0.11 + 0.07 * (k % 2) + 0.02 * k, 0.235)], 72 * k, 72 * k + 72, 2, 0.022, 9, k)
        c.aggiungi(vs, fs, a, M=T((-0.12, 0.12, 0)))
    pancia = [p for p in PROF_BROCCA if 0.13 < p[0] < 0.51]
    orlo = PROF_BROCCA[5:]
    # coccio col manico, coccio con l'orlo, due cocci di pancia
    man = tubo([(-0.15, 0, 0.62), (-0.30, 0, 0.64), (-0.37, 0, 0.50), (-0.35, 0, 0.34), (-0.24, 0, 0.24)], 0.033, 6)
    _coccio(c, [(*guscio(PROF_BROCCA[3:], 150, 210, 3, 0.025, 8, 1), a), (*man, b)], 0.30, 0.17, Rz(20) @ Rx(80))
    _coccio(c, [(*guscio(orlo, 200, 330, 5, 0.022, 8, 2), a), (*guscio([(0.70, 0.18), (0.725, 0.185)], 205, 325, 5, 0.03), b)],
            -0.16, -0.20, Rz(-15) @ Rx(-70))
    _coccio(c, [(*guscio(pancia, 230, 310, 4, 0.025, 8, 3), a), (*guscio([(0.15, 0.262), (0.21, 0.277)], 235, 305, 4, 0.02), b)],
            0.17, -0.19, Rz(20) @ Rx(-75))
    _coccio(c, [(*guscio(pancia[1:3], 250, 295, 3, 0.025, 8, 4), a)], 0.42, -0.10, Rz(-50) @ Rx(-80))
    return c.contorna(BORDO, pari=False)


def zuppiera_rotta():
    c = Costruttore()
    r, p = materiale("rosa"), materiale("panna")
    corpo = [(0.05, 0.155), (0.14, 0.28), (0.25, 0.325)]
    orlo = [(0.25, 0.327), (0.29, 0.337)]
    for k, (a0, a1, dx, dy, R) in enumerate(((100, 260, -0.26, 0.08, Ry(-12)), (275, 350, 0.14, -0.22, Rz(-10) @ Rx(-38)),
                                             (5, 85, 0.27, 0.15, Rz(10) @ Ry(48)))):
        pezzi = [(*guscio(corpo, a0, a1, 6, 0.03, 6, k), r), (*guscio(orlo, a0, a1, 6, 0.034, 2, k), p)]
        if k == 0:
            pezzi.append((*tubo([(-0.30, -0.07, 0.23), (-0.39, -0.06, 0.25), (-0.41, 0, 0.255), (-0.39, 0.06, 0.25),
                                 (-0.30, 0.07, 0.23)], 0.026, 5), p))
        _coccio(c, pezzi, dx, dy, R)
    # il coperchio, intero, finito di lato
    cop = Costruttore()
    girato(cop, [(0, 0.325, p), (0.025, 0.325, r), (0.09, 0.25, r), (0.14, 0.13, r), (0.155, 0.04, p), (0.17, 0.035, p),
                 (0.19, 0.06, p), (0.215, 0.055, p), (0.23, 0.0, p)], 14)
    R = Rz(15) @ Rx(28)
    z = min((R @ Vector(q)).z for q in cop.v)
    c.unisci(cop, T((-0.08, -0.30, 0.012 - z)) @ R @ Sc(0.8, 0.8, 0.8))
    return c.contorna(BORDO, pari=False)


def torta_spiaccicata():
    """La torta caduta: panna schiacciata, fette storte, fragole in giro, sposini a testa in giù."""
    c = Costruttore()
    p, g = materiale("torta"), materiale("rosa")
    rnd = random.Random(8)
    n = 18
    v = [(0, 0, 0.05)]
    for ra, z in ((0.34, 0.06), (0.52, 0.0)):
        for k in range(n):
            q = ra * (1 + (0.14 if k % 3 else -0.10)) * rnd.uniform(0.95, 1.05)
            v.append((q * cos(2 * pi * k / n), 0.8 * q * sin(2 * pi * k / n), z))
    f = [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)]
    f += [[1 + k, 1 + n + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n] for k in range(n)]
    c.aggiungi(v, f, p)
    c.unisci(strato_torta(0), T((-0.10, 0.10, 0.03)) @ Ry(-8) @ Sc(0.85, 0.85, 0.7))
    c.unisci(strato_torta(1), T((0.20, 0.0, 0.16)) @ Ry(38) @ Sc(0.9, 0.9, 0.9))
    for x, y, s in ((0.38, -0.27, 1.2), (-0.35, -0.24, 1.2), (0.02, -0.34, 1.2), (-0.50, 0.05, 1.1)):
        fragola(c, (x, y, 0.03), s)
    c.unisci(sposini(), T((-0.12, -0.27, 0.13)) @ Rz(15) @ Rx(115) @ Ry(10))
    return c


def candelabro_caduto():
    """Candelabro a terra, candele spente e un filo di fumo."""
    c = candelabro(0, accese=False)
    M = T((-0.40, 0.05, 0.19)) @ Ry(83) @ Rx(12) @ T((0, 0, 0))
    c.trasforma(M).appoggia()
    fumo = materiale("fumo", "gatto_scuro", alpha=0.6)
    for k, (x, z) in enumerate(((-0.29, 0.74), (0, 0.81), (0.29, 0.74))):
        p = M @ Vector((x, 0, z))
        vs, fs = tubo([p + Vector((0.02 + 0.03 * sin(i * 1.7 + k), 0, 0.02 + 0.08 * i)) for i in range(5)],
                      [0.008, 0.016, 0.02, 0.016, 0.004], 5)
        c.aggiungi(vs, fs, fumo, contorno=False)
    return c


def macchia(colore, seme=3, r=0.42):
    """Macchia piatta di una bevanda, con gli schizzi attorno."""
    c = Costruttore()
    rnd = random.Random(seme)
    m = materiale("macchia_" + colore, colore, rough=0.25)
    luc = materiale("macchia_luce_" + colore, misto(colore, "bianco", 0.45), rough=0.25)
    n = 22

    def pozza(cx, cy, ra, mat, n, z, lobi):
        fase = rnd.uniform(0, 6)
        vs = [(cx, cy, z)]
        for k in range(n):
            a = 2 * pi * k / n
            q = ra * (1 + lobi * (0.6 * sin(3 * a + fase) + 0.5 * sin(5 * a + 2 * fase)))
            vs.append((cx + q * cos(a), cy + 0.75 * q * sin(a), z))
        vs += [(x + (x - cx) * 0.03, y + (y - cy) * 0.03, 0.0) for x, y, _ in vs[1:]]
        fs = [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)]
        fs += [[1 + k, 1 + n + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n] for k in range(n)]
        c.aggiungi(vs, fs, mat, contorno=False)
    pozza(0, 0, r, m, n, 0.012, 0.22)
    pozza(-r * 0.32, r * 0.22, r * 0.22, luc, 10, 0.016, 0.15)
    for k in range(6):
        a = 2 * pi * (k + rnd.uniform(-.2, .2)) / 6
        d = r * rnd.uniform(1.35, 1.6)
        pozza(d * cos(a), 0.75 * d * sin(a), r * rnd.uniform(0.07, 0.13), m, 8, 0.012, 0.05)
    return c


# ---------------------------------------------------------------------------
# FOSCO, L'EX ILLUSIONISTA (alto 1,8; davanti = -Y; braccia staccate dal corpo)
# ---------------------------------------------------------------------------
PROF_GILET = [(-0.06, 0.150), (0.08, 0.135), (0.24, 0.155), (0.40, 0.180), (0.48, 0.140), (0.52, 0.065)]
SCHIACCIO = 0.72       # il busto è più largo che profondo


def _fronte(z):
    """y del davanti del gilet alla quota z del busto."""
    return -interpola(PROF_GILET, z) * SCHIACCIO * 0.955


def _viso_fosco(c, M, occhio_dx=1.0, occhio_sx=1.0, baffi=0.0, bocca=0.0, sopracciglia=0.0):
    """Testa a uovo alta 0,45 (origine al centro). occhi: 1 aperto, 0 chiuso; baffi: 0 fermi, 1 al vento."""
    pelle, ink, bianco = materiale("pelle"), materiale("inchiostro"), materiale("bianco")
    prof = [(-0.225, 0.0), (-0.20, 0.075), (-0.12, 0.145), (-0.01, 0.172), (0.09, 0.158), (0.17, 0.105), (0.225, 0.0)]
    vs, fs = tornio(prof, 12, sfasa=0)
    c.aggiungi(vs, fs, pelle, M=M)
    # capelli lisci con la riga: due calotte ai lati della riga, basse sulla nuca
    cap = [(0.045, 0.184), (0.125, 0.166), (0.182, 0.118), (0.224, 0.062), (0.238, 0.004)]

    def attaccatura(vs):
        """Abbassa i capelli sulla nuca e li alza sulla fronte."""
        out = []
        for x, y, z in vs:
            if z < 0.06:
                av = max(0.0, -y) / 0.184
                z += 0.085 * av - 0.135 * max(0.0, y) / 0.184
                x, y = x * (1 - 0.08 * av), y * (1 - 0.13 * av)       # sulla fronte aderiscono: niente visiera
            out.append((x, y, z))
        return out
    vs, fs = guscio(cap, -90, 270, 16, 0.03)
    c.aggiungi(attaccatura(vs), fs, ink, M=M)
    # basetta dall'altro lato
    vs, fs = tubo([(0.120, -0.105, 0.120), (0.160, -0.075, 0.070), (0.170, -0.055, 0.015)], [0.020, 0.018, 0.006], 5)
    c.aggiungi(vs, fs, ink, M=M)
    # la riga: un filo più chiaro dalla fronte alla cima
    vs, fs = tubo([(0.060, -0.150, 0.138), (0.055, -0.106, 0.184), (0.040, -0.045, 0.226), (0.022, 0.030, 0.236)], [0.007, 0.009, 0.009, 0.004], 4)
    c.aggiungi(vs, fs, materiale("riga", misto("inchiostro", "pelle", 0.62)), M=M)
    # ciuffo impomatato che parte dalla riga
    vs, fs = tubo([(0.048, -0.130, 0.165), (-0.010, -0.160, 0.190), (-0.085, -0.150, 0.160), (-0.150, -0.095, 0.095), (-0.172, -0.060, 0.030)], [0.012, 0.036, 0.040, 0.026, 0.008], 5)
    c.aggiungi(vs, fs, ink, M=M)
    for sx in (-1, 1):
        vs, fs = ellissoide(0.022, 0.034, 0.045, 6, 5)
        c.aggiungi(vs, fs, pelle, M=M @ T((sx * 0.176, 0.01, -0.01)))
    # naso a cuneo
    vs = [(-0.026, -0.150, 0.055), (0.026, -0.150, 0.055), (-0.042, -0.150, -0.050), (0.042, -0.150, -0.050), (0, -0.285, -0.035)]
    c.aggiungi(vs, [[0, 2, 4], [1, 4, 3], [0, 4, 1], [2, 3, 4], [0, 1, 3, 2]], materiale("naso", misto("pelle", "guancia", 0.55)), M=M)
    # occhi e palpebre: se è chiuso il bianco si schiaccia e resta la riga scura
    for sx, ap in ((-1, occhio_sx), (1, occhio_dx)):
        aperto = ap > 0.3
        vs, fs = ellissoide(0.036, 0.020, 0.012 + 0.036 * ap, 8, 6)
        if not aperto:                      # il bianco rientra nella testa
            vs = [(x * 0.3, y * 0.3 + 0.06, z * 0.3) for x, y, z in vs]
        c.aggiungi(vs, fs, bianco, M=M @ T((sx * 0.066, -0.150, 0.045)) @ Rz(sx * 14))
        vs, fs = ellissoide(*((0.016, 0.014, 0.020 * min(ap, 1.0)) if aperto else (0.038, 0.016, 0.009)), 6, 5)
        c.aggiungi(vs, fs, ink, M=M @ T((sx * 0.062, -0.167 if aperto else -0.155, 0.042)) @ Rz(0 if aperto else sx * 14))
        vs, fs = scatola(0.075, 0.022, 0.018)
        c.aggiungi(vs, fs, ink, M=M @ T((sx * 0.068, -0.153, 0.108 + 0.03 * max(0, sopracciglia) + 0.012 * (ap > 1)))
                   @ Rz(sx * 14) @ Ry(-sx * 24 * sopracciglia + sx * 8))
    # baffi a punta, larghi quanto la faccia
    for sx in (-1, 1):
        a = Vector((sx * 0.012, -0.192, -0.072))
        b = Vector((sx * 0.085, -0.190 - 0.02 * baffi, -0.088 + 0.03 * baffi))
        d = Vector((sx * (0.165 + 0.03 * baffi), -0.165 - 0.05 * baffi, -0.060 + 0.07 * baffi))
        e = Vector((sx * (0.195 + 0.06 * baffi), -0.145 - 0.09 * baffi, 0.000 + 0.10 * baffi))
        vs, fs = tubo([a, b, d, e], [0.024, 0.033, 0.019, 0.004], 6)
        c.aggiungi(vs, fs, ink, M=M)
    # bocca: un trattino, che si apre
    vs, fs = ellissoide(0.030 + 0.012 * bocca, 0.012, 0.007 + 0.034 * bocca, 8, 5)
    c.aggiungi(vs, fs, materiale("bocca", misto("vino", "inchiostro", 0.45)), M=M @ T((0, -0.132, -0.128)) @ Rx(18))


def _mano(c, M, mat, sx):
    """Mano a muffola col pollice (dita verso -Z locale)."""
    vs, fs = ellissoide(0.040, 0.050, 0.068, 7, 5)
    c.aggiungi(vs, fs, mat, M=M @ T((0, 0, -0.045)))
    vs, fs = ellissoide(0.020, 0.022, 0.042, 5, 4)
    c.aggiungi(vs, fs, mat, M=M @ T((-sx * 0.012, -0.048, -0.030)) @ Rx(-28))


def _orienta(direzione):
    """Matrice che porta -Z sulla direzione data."""
    return Vector(direzione).normalized().to_track_quat("-Z", "Y").to_matrix().to_4x4()


# pose: bacino (y, z), inclina = piega del busto in avanti (gradi), mani e piedi in assoluto
POSE_FOSCO = {
    # mani sul lembo, ginocchia piegate, sguardo concentrato
    "pronto": dict(bacino=(0, 0.20, 0.60), inclina=24, testa=(-10, 0, 0), mani=((-0.17, -0.46, 0.84), (0.17, -0.46, 0.84)),
                   piedi=((-0.17, 0.06), (0.17, 0.16)), gomiti=(0.5, 0.2, -0.6), occhi=(0.75, 0.75), sopr=-0.8, baffi=0.0, bocca=0.0),
    # corpo all'indietro di 35 gradi, braccia tese, baffi al vento
    "strappo": dict(bacino=(0, 0.16, 0.66), inclina=-35, testa=(24, 0, 0), mani=((-0.09, -0.12, 1.16), (0.09, -0.12, 1.16)),
                    piedi=((-0.15, -0.40), (0.15, -0.14)), gomiti=(0.2, 0, -1), occhi=(1.1, 1.1), sopr=0.9, baffi=1.0, bocca=1.0),
    # spalle alzate, un occhio chiuso, pugni davanti al petto
    "attesa": dict(bacino=(0, 0.02, 0.76), inclina=-4, testa=(6, 0, 9), mani=((-0.12, -0.27, 1.20), (0.12, -0.27, 1.20)),
                   piedi=((-0.07, 0.0), (0.07, 0.0)), gomiti=(1, 0.1, -0.8), occhi=(1.15, 0.0), sopr=0.7, baffi=0.15, bocca=0.25,
                   spalle=0.06, polsi=(0, -0.1, 1)),
    # mani nei capelli
    "mani_nei_capelli": dict(bacino=(0, 0.02, 0.77), inclina=-3, testa=(-3, 0, 0), mani=((-0.21, -0.03, 1.66), (0.21, -0.03, 1.66)),
                             piedi=((-0.15, 0.0), (0.15, 0.0)), gomiti=(1, -0.35, 0.15), occhi=(1.35, 1.35), sopr=1.2, baffi=-0.35,
                             bocca=1.3, polsi=(0, 0.25, 1), spalle=0.03),
    # inchino profondo, la tovaglia piegata sull'avambraccio sinistro, l'altro braccio aperto
    "inchino": dict(bacino=(0, 0.20, 0.77), inclina=52, testa=(-22, 0, 0), mani=((-0.10, -0.42, 0.86), (0.60, 0.16, 1.12)),
                    piedi=((-0.10, 0.10), (0.12, 0.22)), gomiti=(1, 0.0, -0.4), occhi=(0.0, 0.0), sopr=0.5, baffi=0.2, bocca=0.2),
    # sconsolato davanti alla tinozza, con i guanti gialli
    "lavapiatti": dict(bacino=(0, 0.10, 0.75), inclina=13, testa=(14, 0, 7), mani=((-0.14, -0.33, 0.84), (0.14, -0.33, 0.82)),
                       piedi=((-0.10, 0.08), (0.10, 0.08)), gomiti=(0.8, 0.5, -0.8), occhi=(0.45, 0.45), sopr=1.3, baffi=-0.7,
                       bocca=0.1, spalle=-0.03),
}
FOSCO_SHAPE = ["pronto", "strappo", "attesa", "mani_nei_capelli"]     # stessa topologia


def fosco(posa="pronto", gira_testa=0.0, **par):
    """Fosco in una delle POSE_FOSCO. gira_testa: gradi attorno alla verticale del collo.
    testa_mondo=(beccheggio, imbardata, rollio) la orienta invece rispetto a terra.
    par sovrascrive qualunque voce della posa (per i fotogrammi intermedi degli sprite)."""
    P = dict(POSE_FOSCO[posa], **par)
    c = Costruttore()
    pelle, camicia, gilet = materiale("pelle"), materiale("panna"), materiale("prugna")
    calz, ink, au, lil = materiale("calzoni"), materiale("inchiostro"), oro(), materiale("lilla")
    manomat = materiale("guanti", rough=0.4) if posa == "lavapiatti" else pelle
    al = P.get("spalle", 0.0)
    Mb = T(P["bacino"]) @ Rx(P["inclina"])
    S = Sc(1, SCHIACCIO, 1)
    # gambe: ginocchia in avanti
    for i, sx in enumerate((-1, 1)):
        anca = Mb @ Vector((sx * 0.078, 0, -0.02))
        px, py = P["piedi"][i]
        cav = Vector((px, py, 0.09))
        gin, cav = ik(anca, cav, 0.36, 0.36, (sx * 0.12, -1, 0.1))
        vs, fs = tubo([anca, gin, cav], [0.080, 0.062, 0.050], 7)
        c.aggiungi(vs, fs, calz)
        vs, fs = scatola(0.095, 0.21, 0.075)
        vs = [(x * (0.75 if y < 0 and z > 0 else 1), y, z * (0.7 if y < 0 and z > 0 else 1)) for x, y, z in vs]
        c.aggiungi(vs, fs, ink, M=T((cav.x, cav.y - 0.045, 0.0375 + max(0.0, cav.z - 0.09))) @ Rz(sx * 10))
    # busto: bacino coi calzoni, camicia sotto, gilet
    vs, fs = ellissoide(0.142, 0.105, 0.095, 10, 6)
    c.aggiungi(vs, fs, calz, M=Mb @ T((0, 0, -0.03)))
    vs, fs = tornio(PROF_GILET, 10, sfasa=0)
    c.aggiungi(vs, fs, gilet, M=Mb @ S)
    # sparato bianco a V, con i risvolti
    y1, y2 = _fronte(0.485) - 0.012, _fronte(0.40) - 0.012
    y3 = _fronte(0.25) - 0.010
    vs = [(-0.058, y1, 0.485), (0.058, y1, 0.485), (0.044, y2, 0.40), (0, y3, 0.25), (-0.044, y2, 0.40)]
    vs += [(x, y + 0.05, z) for x, y, z in vs]
    c.aggiungi(vs, [[0, 4, 3, 2, 1], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9]], camicia, M=Mb)
    for z in (0.215, 0.150, 0.085, 0.020):                    # i quattro bottoni d'oro
        vs, fs = ellissoide(0.018, 0.012, 0.018, 7, 4)
        c.aggiungi(vs, fs, au, M=Mb @ T((0, _fronte(z) - 0.006, z)))
    # collo, colletto e farfallino menta
    vs, fs = cilindro(8, 0.060, None, 0.10)
    c.aggiungi(vs, fs, pelle, M=Mb @ T((0, 0, 0.545 + al * 0.3)))
    vs, fs = anello(0.495, 0.080, 0.540, 0.074, 10, True, True)
    c.aggiungi(vs, fs, camicia, M=Mb)
    fy = _fronte(0.485) - 0.03
    menta = materiale("menta")
    for sx in (-1, 1):
        vs, fs = prisma([(sx * 0.010, 0.012), (sx * 0.092, 0.046), (sx * 0.092, -0.046), (sx * 0.010, -0.012)], 0.03)
        c.aggiungi(vs, fs, menta, M=Mb @ T((0, fy, 0.500)))
    vs, fs = scatola(0.030, 0.042, 0.036)
    c.aggiungi(vs, fs, menta, M=Mb @ T((0, fy, 0.500)))
    # grembiule corto lilla: cintura, telo e tasca (segue metà della piega del busto)
    Mg = T(P["bacino"]) @ Rx(P["inclina"] * 0.45)
    vs, fs = guscio([(-0.24, 0.225), (-0.10, 0.200), (0.035, 0.160)], 205, 335, 7, 0.016)
    vs = [(x, y * (0.84 if z > 0 else 1.0), z) for x, y, z in vs]
    c.aggiungi(vs, fs, lil, M=Mg)
    vs, fs = anello(0.012, 0.160, 0.050, 0.155, 12, False, False)
    c.aggiungi(vs, fs, materiale("nastro_grembiule", misto("lilla", "prugna", 0.35)), M=Mg @ Sc(1, 0.84, 1))
    # mazzo di carte a ventaglio che spunta dalla tasca del gilet
    for k, col in enumerate(("panna", "celeste", "panna")):
        vs, fs = scatola(0.062, 0.010, 0.10)
        c.aggiungi(vs, fs, materiale(col), M=Mb @ T((0.090, _fronte(0.2) + 0.022 - 0.007 * k, 0.175)) @ Rz(26)
                   @ Ry(-16 + 18 * k) @ T((0, 0, 0.045)))
    vs, fs = scatola(0.088, 0.022, 0.060)
    c.aggiungi(vs, fs, materiale("gilet_scuro", misto("prugna", "inchiostro", 0.35)), M=Mb @ T((0.088, _fronte(0.15) + 0.014, 0.150)) @ Rz(26))
    # braccia: manica bianca rimboccata, avambraccio nudo, mano
    for i, sx in enumerate((-1, 1)):
        spalla = Mb @ Vector((sx * 0.188, 0, 0.415 + al))
        g = P["gomiti"]
        gom, mano = ik(spalla, P["mani"][i], 0.29, 0.27, (sx * g[0], g[1], g[2]))
        vs, fs = ico(1, 0.078)
        c.aggiungi(vs, fs, camicia, M=T(spalla))
        vs, fs = tubo([spalla, gom], [0.070, 0.062], 7)
        c.aggiungi(vs, fs, camicia)
        d = (mano - gom).normalized()
        vs, fs = tubo([gom - d * 0.045, gom + d * 0.045], [0.074, 0.070], 8)        # il risvolto
        c.aggiungi(vs, fs, camicia)
        vs, fs = tubo([gom, mano], [0.046, 0.038], 6)
        c.aggiungi(vs, fs, pelle)
        if posa == "lavapiatti":
            vs, fs = tubo([mano - d * 0.14, mano - d * 0.10, mano], [0.062, 0.050, 0.046], 7)
            c.aggiungi(vs, fs, manomat)
        verso = P.get("polsi") or d
        if posa == "mani_nei_capelli":
            verso = (-sx * 0.55, 0.2, 0.8)
        _mano(c, T(mano) @ _orienta(verso), manomat, sx)
    # testa: il collo la tiene, poi beccheggio, imbardata, rollio
    pt, ya, ro = P["testa"]
    Mt = Mb @ T((0, 0, 0.560 + al * 0.3)) @ Rz(gira_testa + ya) @ Rx(pt) @ Ry(ro) @ T((0, -0.01, 0.215))
    if P.get("testa_mondo"):                                  # testa orientata da sola, qualunque sia la piega del busto
        pt, ya, ro = P["testa_mondo"]
        Mt = T(Mb @ Vector((0, 0, 0.560))) @ Rz(ya) @ Rx(pt) @ Ry(ro) @ T((0, -0.01, 0.215))
    _viso_fosco(c, Mt, P["occhi"][0], P["occhi"][1], P["baffi"], P["bocca"], P["sopr"])
    if posa == "inchino":
        # tovaglia ripiegata sul braccio: tre falde con l'orlo lilla
        g, m = ik(Mb @ Vector((-0.188, 0, 0.415)), P["mani"][0], 0.29, 0.27, (-1, 0, -0.4))
        mezzo, asse = (g * 0.35 + m * 0.65), (m - g).normalized()
        Mv = T(mezzo) @ Matrix.Rotation(math.atan2(asse.y, asse.x), 4, "Z")
        for k, (l, h) in enumerate(((0.24, 0.42), (0.21, 0.34), (0.18, 0.27))):
            r = 0.060 + 0.014 * k
            prof = [(-r, -h), (-r, -h + 0.05), (-r, 0.02), (-r * 0.5, 0.06 + 0.012 * k), (r * 0.5, 0.06 + 0.012 * k), (r, 0.02), (r, -h * 0.8)]
            n = 6
            v, f, ma = [], [], []
            for j, (y, z) in enumerate(prof):
                for q in range(n + 1):
                    x = (q / n - 0.5) * l * (1 + 0.12 * (z < -0.05))
                    v.append((x, y + (0.012 * (1 if q % 2 else -1) if z < 0 else 0), z))
            for j in range(len(prof) - 1):
                for q in range(n):
                    a = j * (n + 1) + q
                    f.append([a, a + 1, a + n + 2, a + n + 1])
                    ma.append(lil if j == 0 else camicia)
            c.aggiungi(v, f, ma, M=Mv)
    if posa == "lavapiatti":
        _tinozza(c, T((0, -0.46, 0)))
        # piatto e spugna in mano
        vs, fs = tornio([(0, 0.10), (0.02, 0.17), (0.03, 0.17), (0.02, 0.13), (0.016, 0.115), (0.015, 0.0)], 14)
        pan, cel = materiale("panna"), materiale("celeste")
        c.aggiungi(vs, fs, [pan] + [m for m in (pan, cel, pan, cel, pan) for _ in range(14)], M=T((-0.05, -0.43, 0.90)) @ Rx(48) @ Ry(-14))
        vs, fs = scatola(0.12, 0.05, 0.08)
        c.aggiungi(vs, fs, materiale("menta"), M=T((0.12, -0.44, 0.87)) @ Rz(20) @ Rx(30))
    return c


def _tinozza(c, M):
    """Tinozza di legno con la schiuma e una pila di piatti da lavare."""
    le, au = materiale("legno"), oro()
    girato(c, [(0, 0.27, le), (0.10, 0.285, au), (0.15, 0.292, le), (0.40, 0.33, au), (0.45, 0.336, le), (0.56, 0.35, le),
               (0.56, 0.31, le), (0.46, 0.30, le)], 14, M=M)
    rnd = random.Random(2)
    sch = materiale("schiuma", "bianco")
    for k in range(16):
        a, d = rnd.uniform(0, 2 * pi), 0.25 * math.sqrt(rnd.random())
        vs, fs = ico(1, rnd.uniform(0.05, 0.09))
        c.aggiungi(vs, fs, sch if k % 3 else materiale("schiuma_2", misto("celeste", "bianco", 0.6)), M=M @ T((d * cos(a), d * sin(a), 0.52)))
    for k in range(6):
        vs, fs = tornio([(0, 0.10), (0.025, 0.17), (0.035, 0.17), (0.02, 0.0)], 12)
        c.aggiungi(vs, fs, materiale("panna") if k % 2 else materiale("celeste"), M=M @ T((0.56 + 0.012 * (-1) ** k, 0.05, 0.035 * k)) @ Ry(2 * (-1) ** k))


# ---------------------------------------------------------------------------
# INVITATI A MEZZO BUSTO (corpo a campana alto 0,9, testa tonda; davanti = -Y)
# ---------------------------------------------------------------------------
INVITATI = {
    "sposa": dict(corpo="panna", scala=1.0, largo=1.0),
    "sposo": dict(corpo="celeste", scala=1.04, largo=1.0),
    "zio": dict(corpo="pesca", scala=1.0, largo=1.32),
    "nonna": dict(corpo="glicine", scala=0.92, largo=1.08),
    "bambina": dict(corpo="guanti", scala=0.76, largo=1.0),
}
POSE_INVITATO = ["tranquillo", "copre_occhi", "applaude_1", "applaude_2"]
Z_TESTA, R_TESTA = 1.12, 0.265
PROF_CAMPANA = [(0, 0.40), (0.10, 0.405), (0.35, 0.36), (0.58, 0.285), (0.74, 0.205), (0.86, 0.12), (0.90, 0.085)]


def invitato(chi="sposa", posa="tranquillo", pesce=False):
    P = INVITATI[chi]
    L = P["largo"]
    c = Costruttore()
    pelle = materiale("pelle_nonna", misto("pelle", "bianco", 0.25)) if chi == "nonna" else materiale("pelle")
    ink, panna = materiale("inchiostro"), materiale("panna")
    corpo = materiale(P["corpo"])
    S = Sc(L, 0.80 * (1 + (L - 1) * 0.8), 1)

    def fronte(z):
        return -interpola(PROF_CAMPANA, z) * 0.80 * (1 + (L - 1) * 0.8) * 0.965
    vs, fs = tornio(PROF_CAMPANA, 12, sfasa=0)
    c.aggiungi(vs, fs, corpo, M=S)
    vs, fs = cilindro(8, 0.085, None, 0.12)
    c.aggiungi(vs, fs, pelle, M=T((0, 0, 0.90)))
    H = T((0, 0, Z_TESTA)) @ Rx({"copre_occhi": 10, "applaude_1": -6, "applaude_2": -6}.get(posa, 0))
    kx = 1.12 if chi == "zio" else 1.0
    vs, fs = sfera(12, 8, R_TESTA)
    c.aggiungi([(x * kx, y, z) for x, y, z in vs], fs, pelle, M=H)
    # viso
    ride = posa.startswith("applaude")
    for sx in (-1, 1):
        vs, fs = ellissoide(0.030, 0.016, 0.040 if not ride else 0.030, 7, 5)
        c.aggiungi(vs, fs, ink, M=H @ T((sx * 0.090, -0.242, 0.030)))
        vs, fs = ellissoide(0.010, 0.008, 0.012, 5, 4)
        c.aggiungi(vs, fs, materiale("bianco"), M=H @ T((sx * 0.090 - 0.010, -0.258, 0.045)))
        vs, fs = ellissoide(0.045, 0.014, 0.030, 7, 5)
        c.aggiungi(vs, fs, materiale("guancia"), M=H @ T((sx * 0.150 * kx, -0.208, -0.050)) @ Rz(sx * 34))
        vs, fs = scatola(0.060, 0.016, 0.014)
        c.aggiungi(vs, fs, materiale("canuto") if chi in ("zio", "nonna") else materiale("castano"),
                   M=H @ T((sx * 0.092, -0.243, 0.098)) @ Ry(sx * 10))
    vs, fs = ellissoide(0.030, 0.034, 0.028, 7, 5)
    c.aggiungi(vs, fs, materiale("naso", misto("pelle", "guancia", 0.55)), M=H @ T((0, -0.262, -0.025)))
    # sorriso: mezza luna, sottile da tranquilli e aperta quando applaudono
    lb, hb = (0.062, 0.062) if ride else (0.045, 0.020)
    vs, fs = prisma([(lb * cos(pi * q / 8), -hb * sin(pi * q / 8)) for q in range(9)], 0.03)
    c.aggiungi(vs, fs, materiale("bocca", misto("vino", "inchiostro", 0.45)), M=H @ T((0, -0.236, -0.090)) @ Rx(20))

    # --- segni particolari
    if chi == "sposa":
        cap = materiale("castano")
        vs, fs = guscio([(-0.10, 0.262), (0.02, 0.280), (0.14, 0.248), (0.23, 0.155), (0.283, 0.006)], -28, 208, 10, 0.03)
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = guscio([(0.125, 0.262), (0.225, 0.170), (0.283, 0.006)], 206, 334, 6, 0.03)     # calotta sulla fronte
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = tubo([(0.20, -0.17, 0.02), (0.13, -0.21, 0.15), (0, -0.19, 0.215), (-0.13, -0.21, 0.15), (-0.20, -0.17, 0.02)],
                      [0.03, 0.05, 0.055, 0.05, 0.03], 6)
        c.aggiungi(vs, fs, cap, M=H)
        # velo: due falde dietro la testa, fino a mezza schiena
        velo = materiale("velo", "bianco", alpha=0.85)
        vs, fs = guscio([(0.30, 0.41), (0.62, 0.385), (0.90, 0.345), (1.12, 0.325), (1.28, 0.262), (1.40, 0.12), (1.43, 0.01)], -14, 194, 12, 0.015)
        vs = [(x * (1 + (0.035 if (i % 13) % 2 else -0.02) * (z < 1.0)), y * (1 + (0.05 if (i % 13) % 2 else -0.03) * (z < 1.0)) + 0.02, z)
              for i, (x, y, z) in enumerate(vs)]
        c.aggiungi(vs, fs, velo)
        for k in range(13):                                   # coroncina di glicine
            a = 2 * pi * k / 13
            vs, fs = ico(0, 0.045 if k % 3 else 0.036)
            c.aggiungi(vs, fs, materiale("glicine") if k % 3 == 1 else materiale("foglia") if k % 3 == 0 else materiale("lilla"),
                       M=H @ T((0.232 * cos(a), 0.215 * sin(a) + 0.01, 0.185 + 0.02 * sin(a))))
        vs, fs = anello(0.40, 0.352, 0.48, 0.327, 12, False, False)
        c.aggiungi([(x * 1.02, y * 1.02, z) for x, y, z in vs], fs, materiale("lilla"), M=S)
        vs, fs = anello(0.80, 0.175, 0.87, 0.125, 12, False, True)
        c.aggiungi(vs, fs, materiale("bianco"), M=S)
    elif chi == "sposo":
        cap = materiale("castano")
        vs, fs = guscio([(-0.06, 0.262), (0.04, 0.282), (0.14, 0.250), (0.23, 0.155), (0.283, 0.006)], -30, 210, 10, 0.03)
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = guscio([(0.125, 0.262), (0.225, 0.170), (0.283, 0.006)], 206, 334, 6, 0.03)     # calotta sulla fronte
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = tubo([(0.19, -0.14, 0.13), (0.06, -0.20, 0.20), (-0.12, -0.17, 0.20), (-0.21, -0.08, 0.15)], [0.03, 0.06, 0.055, 0.02], 6)
        c.aggiungi(vs, fs, cap, M=H)
    elif chi == "zio":
        for sx in (-1, 1):                                    # pelato: due ciuffi ai lati e i baffoni
            vs, fs = ellissoide(0.05, 0.12, 0.075, 7, 5)
            c.aggiungi(vs, fs, materiale("canuto"), M=H @ T((sx * 0.285, 0.045, -0.02)))
            vs, fs = tubo([(sx * 0.005, -0.262, -0.070), (sx * 0.075, -0.255, -0.085), (sx * 0.125, -0.225, -0.060)], [0.026, 0.032, 0.008], 6)
            c.aggiungi(vs, fs, materiale("canuto"), M=H)
        # tovagliolo al collo: punta davanti e nodo dietro
        y0, y1, y2 = fronte(0.80) - 0.04, fronte(0.62) - 0.05, fronte(0.40) - 0.045
        vs = [(-0.20, y0 + 0.05, 0.84), (0.20, y0 + 0.05, 0.84), (0.14, y1, 0.62), (0, y2, 0.38), (-0.14, y1, 0.62), (0, y0 - 0.01, 0.80)]
        fs = [[5, 0, 4], [5, 4, 3], [5, 3, 2], [5, 2, 1], [0, 5, 1]]
        c.aggiungi(vs, fs, materiale("bianco"))
        for z in (0.32, 0.2):
            vs, fs = ellissoide(0.024, 0.014, 0.024, 7, 4)
            c.aggiungi(vs, fs, oro(), M=T((0, fronte(z) - 0.006, z)))
        if pesce:
            M = H @ T((0.02, -0.03, R_TESTA + 0.055)) @ Rz(12) @ Ry(4)
            b = Costruttore()
            branzino(b, Matrix.Identity(4))
            # il pesce si piega sulla testa: le punte scendono
            b.v = [(x, y, z - 0.75 * x * x) for x, y, z in b.v]
            c.unisci(b, M @ Sc(1.15, 1.15, 1.15))
            fetta_limone(c, H @ T((0.12, -0.20, 0.17)) @ Rx(52) @ Ry(18), 0.06)
    elif chi == "nonna":
        can = materiale("canuto")
        vs, fs = guscio([(-0.12, 0.258), (0.02, 0.284), (0.14, 0.252), (0.23, 0.155), (0.283, 0.006)], -34, 214, 10, 0.03)
        c.aggiungi(vs, fs, can, M=H)
        for k in range(5):                                    # riccioli sulla fronte
            a = rad(210 + 30 * k)
            vs, fs = ico(1, 0.062)
            c.aggiungi(vs, fs, can, M=H @ T((0.215 * cos(a), 0.215 * sin(a), 0.150)))
        cm = materiale("menta")
        girato(c, [(0, 0.31, cm), (0.022, 0.31, cm), (0.028, 0.205, materiale("panna")), (0.07, 0.20, cm), (0.15, 0.165, cm), (0.17, 0.0, cm)],
               14, M=H @ T((0.02, 0.02, 0.185)) @ Ry(7) @ Rx(-6))
        for k in range(5):
            a = 2 * pi * k / 5
            vs, fs = ico(0, 0.032)
            c.aggiungi(vs, fs, materiale("rosa"), M=H @ T((0.13 + 0.035 * cos(a), -0.175, 0.255 + 0.035 * sin(a))))
        vs, fs = ico(0, 0.026)
        c.aggiungi(vs, fs, oro(), M=H @ T((0.13, -0.195, 0.255)))
        for sx in (-1, 1):                                    # occhiali tondi
            giro = [(sx * 0.092 + 0.062 * cos(2 * pi * k / 10), -0.262, 0.030 + 0.062 * sin(2 * pi * k / 10)) for k in range(11)]
            vs, fs = tubo(giro, 0.008, 4)
            c.aggiungi(vs, fs, oro(), M=H)
        for k in range(9):                                    # filo di perle
            a = rad(200 + 17.5 * k)
            vs, fs = ico(1, 0.026)
            c.aggiungi(vs, fs, materiale("bianco"), M=T((0.165 * cos(a), 0.150 * sin(a) - 0.01, 0.815 + 0.02 * cos(2 * a))))
    elif chi == "bambina":
        cap = materiale("biondo")
        vs, fs = guscio([(-0.10, 0.262), (0.02, 0.284), (0.14, 0.252), (0.23, 0.155), (0.283, 0.006)], -30, 210, 10, 0.03)
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = guscio([(0.125, 0.262), (0.225, 0.170), (0.283, 0.006)], 206, 334, 6, 0.03)     # calotta sulla fronte
        c.aggiungi(vs, fs, cap, M=H)
        vs, fs = tubo([(0.20, -0.15, 0.10), (0.11, -0.215, 0.155), (0, -0.20, 0.195), (-0.11, -0.215, 0.155), (-0.20, -0.15, 0.10)],
                      [0.03, 0.05, 0.055, 0.05, 0.03], 6)
        c.aggiungi(vs, fs, cap, M=H)
        for sx in (-1, 1):                                    # trecce col fiocco menta
            for k in range(5):
                vs, fs = ellissoide(0.066 - 0.007 * k, 0.060 - 0.006 * k, 0.058, 7, 5)
                c.aggiungi(vs, fs, cap, M=H @ T((sx * (0.29 + 0.022 * k), 0.02, -0.02 - 0.080 * k)) @ Ry(sx * (12 if k % 2 else -12)))
            for sy in (-1, 1):
                vs, fs = cilindro(5, 0.045, 0.012, 0.08)
                c.aggiungi(vs, fs, materiale("menta"), M=H @ T((sx * 0.385 + sy * 0.04, -0.01, -0.38)) @ Ry(-sy * 90))
            vs, fs = ico(1, 0.045)
            c.aggiungi(vs, fs, cap, M=H @ T((sx * 0.39, 0.02, -0.44)))
        vs, fs = anello(0.77, 0.215, 0.85, 0.135, 12, True, True)
        c.aggiungi(vs, fs, panna, M=S)
    if chi == "sposo" or chi == "zio":                        # sparato e farfallino
        if chi == "sposo":
            ys = [fronte(z) - d for z, d in ((0.86, 0.015), (0.72, 0.035), (0.36, 0.040))]
            vs = [(-0.085, ys[0], 0.86), (0.085, ys[0], 0.86), (0.095, ys[1], 0.72), (0, ys[2], 0.36), (-0.095, ys[1], 0.72)]
            vs += [(x, y + 0.08, z) for x, y, z in vs]
            c.aggiungi(vs, [[0, 4, 3, 2, 1], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9]], panna)
            col, yy = "prugna", ys[0] - 0.03
            for sx in (-1, 1):
                vs, fs = prisma([(sx * 0.010, 0.014), (sx * 0.105, 0.052), (sx * 0.105, -0.052), (sx * 0.010, -0.014)], 0.035)
                c.aggiungi(vs, fs, materiale(col), M=T((0, yy, 0.85)))
            vs, fs = scatola(0.036, 0.05, 0.042)
            c.aggiungi(vs, fs, materiale(col), M=T((0, yy, 0.85)))
            vs, fs = ico(0, 0.045)                            # glicine all'occhiello
            c.aggiungi(vs, fs, materiale("glicine"), M=T((0.17, fronte(0.66) + 0.045, 0.66)))
    # braccia staccate dal corpo
    mx = {"tranquillo": 0.17, "copre_occhi": 0.092, "applaude_1": 0.20, "applaude_2": 0.040}[posa]
    for sx in (-1, 1):
        spalla = Vector((sx * 0.225 * L, -0.02, 0.70))
        if posa == "tranquillo":
            mano = Vector((sx * mx, fronte(0.40) - 0.075, 0.42))
            polo, verso = (sx, 0.2, -0.6), (-sx * 0.8, -0.4, -0.25)
        elif posa == "copre_occhi":
            mano = H @ Vector((sx * mx, -0.300, -0.055))
            polo, verso = (sx * 1, -0.2, -0.8), (-sx * 0.12, 0.0, 1)
        else:
            mano = Vector((sx * mx, fronte(0.60) - 0.19, 0.74 + (0.03 if posa == "applaude_2" else 0)))
            polo, verso = (sx, 0.1, -0.7), (-sx * 0.15, -0.35, 1)
        lu = 0.27 if chi != "zio" else 0.33
        gom, mano = ik(spalla, mano, lu, lu, polo)
        man = panna if chi == "sposa" else corpo
        if chi == "sposa":
            man = materiale("manica_sposa", misto("panna", "lilla", 0.35))
        vs, fs = tubo([spalla, gom, mano], [0.085, 0.072, 0.062], 7)
        c.aggiungi(vs, fs, man)
        vs, fs = tubo([mano - (mano - gom).normalized() * 0.03, mano + (mano - gom).normalized() * 0.02], [0.068, 0.068], 7)
        c.aggiungi(vs, fs, materiale("bianco"))
        Mm = T(mano) @ _orienta(verso)
        vs, fs = ellissoide(0.062, 0.050, 0.082, 7, 5)
        if posa == "copre_occhi":
            Mm = Mm @ Rz(90)
            vs, fs = ellissoide(0.040, 0.075, 0.085, 7, 5)
        elif posa.startswith("applaude"):
            vs, fs = ellissoide(0.036, 0.062, 0.088, 7, 5)
        c.aggiungi(vs, fs, pelle, M=Mm @ T((0, 0, -0.05)))
    k = P["scala"]
    return c.trasforma(Sc(k, k, k))


# ---------------------------------------------------------------------------
# IL GATTO (lungo 0,8; davanti = -Y quando cammina)
# ---------------------------------------------------------------------------
POSE_GATTO = (["dorme_%d" % k for k in range(6)] + ["occhio_aperto"] + ["cammina_%d" % k for k in range(6)] + ["si_stiracchia"])


def gatto(posa="dorme_0"):
    """Gatto grigio perla. Tutte le pose hanno la stessa topologia (shape key di un solo .glb)."""
    c = Costruttore()
    g, gs, b, ink = materiale("gatto"), materiale("gatto_scuro"), materiale("bianco"), materiale("inchiostro")
    acciambellato = posa.startswith("dorme") or posa == "occhio_aperto"
    k = int(posa.rsplit("_", 1)[1]) if posa[-1].isdigit() else 0
    fase = 2 * pi * k / 6
    resp = 1.0
    raggi = [0.075, 0.110, 0.122, 0.118, 0.116, 0.112, 0.085]
    if acciambellato:
        resp = 1 + 0.07 * (0.5 - 0.5 * cos(fase))
        ang = [rad(200 - 43 * i) for i in range(7)]           # la schiena gira attorno al muso
        sp = [Vector((0.175 * cos(a), 0.165 * sin(a), 0.115)) for a in ang]
        raggi = [0.085, 0.115, 0.13, 0.135, 0.13, 0.115, 0.085]
        pancia = [Vector((-p.x * 0.30, -p.y * 0.30, -0.045)) for p in sp]      # resta sotto: dall'alto si vede il pelo grigio
        testa, giro, piega = Vector((-0.055, -0.215, 0.135)), -28, 14
        coda = [Vector((0.205 * cos(a) * k2, 0.20 * sin(a) * k2, z)) for a, k2, z in
                ((rad(195), 1.10, 0.09), (rad(218), 1.45, 0.055), (rad(243), 1.70, 0.045), (rad(268), 1.80, 0.045),
                 (rad(292), 1.76, 0.045), (rad(314), 1.66, 0.05))]
        zampe = [((0.05, -0.10, 0.09), (0.07, -0.18, 0.07), (0.055, -0.265, 0.055)), ((0.13, -0.10, 0.09), (0.15, -0.17, 0.07), (0.135, -0.245, 0.05)),
                 ((-0.13, 0.08, 0.08), (-0.10, 0.02, 0.06), (-0.06, 0.0, 0.05)), ((0.13, 0.05, 0.08), (0.08, 0.02, 0.06), (0.04, 0.0, 0.05))]
    else:
        onda = 0.012 * sin(2 * fase)
        sp = [Vector((0, 0.25 - 0.5 * i / 6, 0.265 + 0.02 * sin(pi * i / 6) + onda)) for i in range(7)]
        testa, giro, piega = Vector((0, -0.335, 0.385 + onda)), 0, 0
        coda = [Vector((0.02 * sin(fase + i * 0.7), 0.27 + 0.055 * i, 0.28 + z)) for i, z in enumerate((0, 0.05, 0.13, 0.22, 0.30, 0.36))]
        zampe = []
        for i, (x, y) in enumerate(((-0.062, -0.20), (0.062, -0.20), (-0.062, 0.20), (0.062, 0.20))):
            f = fase + (0 if i in (0, 3) else pi)
            passo, su = 0.095 * cos(f), 0.055 * max(0.0, -sin(f))
            if posa == "si_stiracchia":
                passo, su = 0, 0
            zampe.append([(x, y, 0.24), (x, y + passo * 0.4 + (0.03 if i > 1 else -0.01), 0.135 + su * 0.6), (x, y + passo, 0.03 + su)])
        if posa == "si_stiracchia":
            # davanti giù, sedere in alto, zampe anteriori allungate
            sp = [Vector((0, 0.24 - 0.5 * i / 6, z)) for i, z in enumerate((0.31, 0.345, 0.325, 0.27, 0.215, 0.175, 0.165))]
            testa, piega = Vector((0, -0.345, 0.225)), -14
            coda = [Vector((0, y, z)) for y, z in ((0.26, 0.33), (0.31, 0.40), (0.33, 0.49), (0.32, 0.58), (0.28, 0.65), (0.22, 0.69))]
            zampe[0] = [(-0.075, -0.20, 0.15), (-0.085, -0.33, 0.07), (-0.085, -0.46, 0.03)]
            zampe[1] = [(0.075, -0.20, 0.15), (0.085, -0.33, 0.07), (0.085, -0.46, 0.03)]
            zampe[2] = [(-0.07, 0.20, 0.27), (-0.075, 0.23, 0.14), (-0.075, 0.21, 0.03)]
            zampe[3] = [(0.07, 0.20, 0.27), (0.075, 0.23, 0.14), (0.075, 0.21, 0.03)]
        pancia = [Vector((0, 0, -0.042))] * 7
    vs, fs = tubo(sp, [r * resp for r in raggi], 9)
    c.aggiungi(vs, fs, g)
    vs, fs = tubo([p + q for p, q in zip(sp[1:6], pancia[1:6])], [r * resp * 0.86 for r in raggi[1:6]], 8)
    c.aggiungi(vs, fs, b)
    # strisce più scure sulla schiena
    for i in (1, 2, 3, 4):
        d = (sp[i + 1] - sp[i - 1]).normalized() * 0.016
        vs, fs = tubo([sp[i] - d + Vector((0, 0, 0.012)), sp[i] + d + Vector((0, 0, 0.012))], [raggi[i] * resp] * 2, 9)
        c.aggiungi(vs, fs, gs)
    vs, fs = tubo(coda, [0.040, 0.040, 0.038, 0.036, 0.034, 0.022], 6)
    c.aggiungi(vs, fs, g)
    vs, fs = tubo([coda[-2] * 0.55 + coda[-1] * 0.45, coda[-1] + (coda[-1] - coda[-2]) * 0.12], [0.034, 0.020], 6)
    c.aggiungi(vs, fs, gs)
    for z in zampe:
        vs, fs = tubo(z, [0.048, 0.038, 0.032], 6)
        c.aggiungi(vs, fs, g)
        vs, fs = ellissoide(0.040, 0.052, 0.032, 7, 5)
        c.aggiungi(vs, fs, b, M=T(Vector(z[2]) + Vector((0, -0.016, 0.002))))
    # testa
    M = T(testa + Vector((0, 0, 0.02 * (resp - 1)))) @ Rz(giro) @ Rx(piega)
    vs, fs = ellissoide(0.128, 0.108, 0.105, 10, 7)
    c.aggiungi(vs, fs, g, M=M)
    vs, fs = ellissoide(0.062, 0.045, 0.045, 8, 5)
    c.aggiungi(vs, fs, b, M=M @ T((0, -0.082, -0.035)))
    vs, fs = ellissoide(0.018, 0.014, 0.013, 6, 4)
    c.aggiungi(vs, fs, materiale("rosa"), M=M @ T((0, -0.125, -0.012)))
    for sx in (-1, 1):
        vs, fs = cilindro(4, 0.050, 0.004, 0.095)
        c.aggiungi(vs, fs, g, M=M @ T((sx * 0.075, 0.0, 0.108)) @ Ry(sx * 16) @ Sc(1, 0.6, 1))
        vs, fs = cilindro(4, 0.030, 0.003, 0.062)
        c.aggiungi(vs, fs, materiale("rosa"), M=M @ T((sx * 0.073, -0.016, 0.100)) @ Ry(sx * 16) @ Sc(1, 0.6, 1))
        ap = 0.0 if acciambellato or posa == "si_stiracchia" else 1.0
        if posa == "occhio_aperto" and sx == 1:
            ap = 1.25
        kk = 1.0 if ap else 0.2             # chiuso: l'iride rientra nella testa, resta la riga
        vs, fs = ellissoide(0.033 * kk, 0.013 * kk, 0.030 * kk * max(ap, 1), 8, 5)
        c.aggiungi(vs, fs, oro(), M=M @ T((sx * 0.055, -0.096 + 0.05 * (1 - kk), 0.022)) @ Rz(sx * 24))
        vs, fs = ellissoide(*((0.010, 0.009, 0.024 * ap) if ap else (0.034, 0.012, 0.007)), 6, 4)
        c.aggiungi(vs, fs, ink, M=M @ T((sx * 0.053, -0.108 if ap else -0.098, 0.022)) @ Rz(sx * 24))
    return c


# ---------------------------------------------------------------------------
# TAVOLE: piano e gambe separati, fascia d'oro sul bordo
# ---------------------------------------------------------------------------
H_TAV = 0.90
# semilarghezza, semiprofondità, raggio degli angoli
TAVOLI = {"tondo": (1.5, 1.5, 1.5), "lungo": (2.5, 1.0, 0.35)}


def contorno_tavolo(tipo, dentro=0.0, n=12):
    """Punti (x, y) del bordo del tavolo, ristretto di «dentro»; sempre 4 * (n + 1) punti."""
    a, b, r = TAVOLI[tipo]
    rr = max(r - dentro, 0.04)
    pts = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        cx, cy = sx * (a - dentro - rr), sy * (b - dentro - rr)
        for k in range(n + 1):
            an = pi / 2 * (q + k / n)
            pts.append((cx + rr * cos(an), cy + rr * sin(an)))
    return pts


def sul_bordo(tipo, x, y):
    """Distanza dal bordo (> 0 fuori), punto del bordo più vicino, normale, ascissa lungo il bordo."""
    a, b, r = TAVOLI[tipo]
    sx, sy = (1 if x >= 0 else -1), (1 if y >= 0 else -1)
    qx, qy = abs(x) - (a - r), abs(y) - (b - r)
    if qx > 0 and qy > 0:
        L = math.hypot(qx, qy)
        nx, ny, d = qx / L, qy / L, L - r
        s = (a - r) + r * math.atan2(qx, qy)
    elif qx - r > qy - r:
        nx, ny, d, s = 1.0, 0.0, qx - r, (a - r) + r * pi / 2 + (b - r) - abs(y)
    else:
        nx, ny, d, s = 0.0, 1.0, qy - r, abs(x)
    nx, ny = nx * sx, ny * sy
    return d, Vector((x - nx * d, y - ny * d)), Vector((nx, ny)), s * sx * (1 if sy < 0 else -1)


def _lastra(c, pts, z0, z1, mat):
    n = len(pts)
    v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    f = [list(reversed(range(n))), list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
    c.aggiungi(v, f, mat)


def fascia_oro(tipo, z=0.003):
    """La fascia d'oro: un anello piatto da 6 a 34 centesimi dal bordo (origine sul piano)."""
    c = Costruttore()
    A, B = contorno_tavolo(tipo, 0.34), contorno_tavolo(tipo, 0.06)
    n = len(A)
    v = [(x, y, z) for x, y in A] + [(x, y, z) for x, y in B]
    c.aggiungi(v, [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)], materiale("oro_fascia", "oro", rough=0.5), contorno=False)
    return c


def piano_tavolo(tipo):
    """Il piano di legno a doghe, con la fascia d'oro segnata sul bordo. Origine sotto il piano."""
    c = Costruttore()
    a, b, _ = TAVOLI[tipo]
    _lastra(c, contorno_tavolo(tipo), 0.0, 0.085, materiale("legno"))
    # doghe: strisce appena rialzate, di due toni
    nd = 9 if tipo == "tondo" else 7
    for k in range(nd):
        y0, y1 = -b + 2 * b * k / nd, -b + 2 * b * (k + 1) / nd
        sin_, des = [], []
        for j in range(5):
            y = y0 + (y1 - y0) * j / 4
            y = max(-b + 0.012, min(b - 0.012, y))
            x = a
            while x > 0 and sul_bordo(tipo, x, y)[0] > -0.008:
                x -= 0.01
            sin_.append((-x, y, 0.087))
            des.append((x, y, 0.087))
        c.aggiungi(des + sin_[::-1], [list(range(10))], materiale("legno" if k % 2 else "legno_2"), contorno=False)
    c.unisci(fascia_oro(tipo, 0.090))
    return c


def gambe_tavolo(tipo):
    c = Costruttore()
    le, sc = materiale("legno_2"), materiale("legno_scuro")
    a, b, _ = TAVOLI[tipo]
    px, py = (0.92, 0.92) if tipo == "tondo" else (2.1, 0.68)
    for sx in (-1, 1):
        for sy in (-1, 1):
            girato(c, [(0, 0.055, sc), (0.06, 0.07, le), (0.45, 0.085, le), (0.50, 0.105, le), (0.55, 0.085, le), (0.80, 0.10, le)], 8,
                   M=T((sx * px, sy * py, 0)))
    for sy in (-1, 1):
        c.aggiungi(*scatola(2 * px, 0.05, 0.12), le, M=T((0, sy * py, 0.745)))
        c.aggiungi(*scatola(0.05, 2 * py, 0.12), le, M=T((sy * px, 0, 0.745)))
    return c


def tavolo(tipo="tondo"):
    """Tavolo intero (alto 0,9)."""
    c = gambe_tavolo(tipo)
    c.unisci(piano_tavolo(tipo), T((0, 0, H_TAV - 0.09)))
    return c


# ---------------------------------------------------------------------------
# LA TOVAGLIA: superficie suddivisa che si sfila verso -Y in 6 fasi
# ---------------------------------------------------------------------------
FASI_TOVAGLIA = ["tesa", "tirata", "arricciata", "a_mezz_aria", "via", "a_terra"]
CADUTA_DIETRO, CADUTA_DAVANTI = 0.55, 0.72       # quanto pende: davanti c'è il lembo


def _liscio(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _curva(pts, t):
    """Catmull-Rom su una lista di punti, t da 0 a 1."""
    n = len(pts) - 1
    i = min(int(t * n), n - 1)
    u = t * n - i
    p = [Vector(pts[max(0, min(n, i + j))]) for j in (-1, 0, 1, 2)]
    return 0.5 * ((2 * p[1]) + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)


def fantasia_quadretti(i, j, nx, ny):
    """Fantasia di prova: quadretti lilla e glicine (nel gioco le fantasie le mette il canvas)."""
    a, b = (i // 2) % 2, (j // 2) % 2
    return "panna" if a + b == 0 else "quadro_scuro" if a + b == 2 else "quadro_chiaro"


COL["quadro_scuro"] = misto("glicine", "bianco", 0.12)
COL["quadro_chiaro"] = misto("lilla", "bianco", 0.45)


def tovaglia(tipo="tondo", fase="tesa", bagnata=False, piega=False, fantasia=None, sfilata=None, presa=None, passi=None):
    """Tovaglia sopra il tavolo «tipo». Coordinate del tavolo: a terra al centro, si sfila verso -Y.
    sfilata = di quanto è già scivolata (se None la decide la fase); presa = punto (x, y, z) delle mani;
    fantasia = funzione (i, j, nx, ny) -> colore della cella. Le UV coprono la stoffa distesa da 0 a 1."""
    a, b, r = TAVOLI[tipo]
    larga = a + CADUTA_DIETRO
    y0, y1 = -(b + CADUTA_DAVANTI), b + CADUTA_DIETRO
    nx, ny = passi or ((40, 42) if tipo == "tondo" else (56, 32))
    H = H_TAV + 0.012
    n_fase = FASI_TOVAGLIA.index(fase)
    s = sfilata if sfilata is not None else (0.0, 0.22, 0.45 * (y1 - y0) * (0.72 if tipo == "tondo" else 0.62))[min(n_fase, 2)]
    pr = Vector(presa or (0, -b - (0.62, 0.95, 1.15, 1.45, 1.75, 1.6)[n_fase], (0.55, 0.88, 0.95, 0.90, 1.0, 0)[n_fase]))
    amp = 0.35 if bagnata else 1.0                # bagnata: si appiccica, pieghe piatte
    k_pieghe = 2 * pi / 0.46
    rnd = random.Random(5)
    rumore = [[rnd.uniform(-1, 1) for _ in range(nx + 1)] for _ in range(ny + 1)]
    x_piega = 0.48 * a

    def punto(u, w, i, j):
        """u, w in -1..1 (w = -1 è il lembo davanti)."""
        # stoffa quadrata dagli angoli arrotondati, così non tocca terra
        ka = 0.80 if tipo == "tondo" else 0.42
        x = u * larga * math.sqrt(1 - ka * w * w / 2)
        ym, yh = (y0 + y1) / 2, (y1 - y0) / 2
        y = ym + w * yh * math.sqrt(1 - ka * u * u / 2)
        rilievo = 0.0
        if piega:
            rilievo = 0.075 * math.exp(-((x - x_piega) / 0.055) ** 2)
        t = (w + 1) / 2                           # 0 = lembo in mano, 1 = coda
        if n_fase >= 3:
            if fase == "a_terra":
                ro = math.hypot(u, w)
                an = math.atan2(w, u)
                q = 0.98 * ro * (1 + 0.10 * sin(5 * an + 1) + 0.05 * sin(9 * an))
                z = 0.02 + (0.30 * max(0, 1 - ro * 0.95) ** 0.7 + 0.12 * abs(sin(3.1 * u + 6.3 * w)) * (1.15 - 0.7 * ro)
                            + 0.10 * abs(sin(7.2 * u - 2.4 * w + 1)) * (1.1 - 0.7 * ro) + 0.012 * rumore[j][i])
                return (pr.x + 0.95 * q * cos(an), pr.y + 0.62 * q * sin(an), max(0.012, z))
            if fase == "a_mezz_aria":
                cur = [pr, (0, pr.y + 0.45, pr.z + 0.30), (0, pr.y + 0.95, pr.z + 0.12), (0, pr.y + 1.45, pr.z + 0.42),
                       (0, pr.y + 2.0, pr.z + 0.30), (0, pr.y + 2.45, pr.z + 0.62)]
            else:
                cur = [pr, (0, pr.y + 0.15, pr.z + 0.55), (0, pr.y + 0.55, pr.z + 0.95), (0, pr.y + 1.0, pr.z + 0.75),
                       (0, pr.y + 1.35, pr.z + 1.05), (0, pr.y + 1.75, pr.z + 0.95)]
            p = _curva(cur, t)
            apre = 0.10 + 0.90 * _liscio(t / 0.55)
            stretto = 0.72 if tipo == "tondo" else 0.62
            onda = sin(u * 8 + t * 4) * 0.07 * apre + 0.10 * sin(u * 3.0 - 5 * t) * t
            q = _curva(cur, min(1.0, t + 0.02)) - _curva(cur, max(0.0, t - 0.02))
            nrm = Vector((0, -q.z, q.y)).normalized()
            giu = -0.16 * u * u * _liscio(t * 1.5)
            p = p + nrm * onda + Vector((x * stretto * apre + 0.06 * sin(t * 7), 0, giu + rilievo))
            return tuple(p)
        ys = y - s
        d, q, no, asc = sul_bordo(tipo, x, ys)
        coda = (y1 - s) - ys                      # distanza dal lembo di dietro
        z_top = H + rilievo
        if n_fase == 2:
            # onde della stoffa che si arriccia, più alte verso la coda che si solleva
            v = _liscio(1 - (coda - 0.05) / 1.15)
            z_top += amp * v * (0.095 * (0.5 - 0.5 * cos(2 * pi * coda / 0.34 + 0.7 * sin(x * 2.3))) + 0.26 * math.exp(-max(coda, 0) / 0.13))
        elif n_fase == 1:
            v = _liscio(1 - coda / 1.4)
            z_top += amp * 0.022 * v * (0.5 - 0.5 * cos(2 * pi * coda / 0.30))
        if d <= 0.07:                             # sul piano, e sporge appena oltre lo spigolo
            return (x, ys, z_top)
        d -= 0.07
        q = q + no * 0.07
        # la stoffa che pende: si allarga un poco, con le pieghe
        prof = min(1.0, d / 0.45)
        fuori = 0.012 + 0.10 * d + amp * 0.055 * prof * (1 + sin(k_pieghe * asc))
        app = Vector((q.x + no.x * fuori, q.y + no.y * fuori, max(0.03, H - d * 0.97 - 0.004)))
        if n_fase == 0:
            return (app.x + no.x * rilievo, app.y + no.y * rilievo, app.z)
        # la parte tirata: dal bordo del tavolo alle mani, che la raccolgono a ventaglio
        peso = _liscio((-no.y - 0.10) / 0.62)
        if peso <= 0:
            return tuple(app)
        lung = max(0.2, -(y0 - s) - b)
        tt = min(1.0, (abs(ys) - abs(q.y)) / max(0.15, lung - (b - abs(q.y)) * 0.6)) if tipo == "tondo" else min(1.0, d / lung)
        tt = max(tt, min(1.0, d / lung))
        e = Vector((q.x, q.y, H + 0.004))
        m = pr + Vector((x * 0.085, 0, -0.10 * abs(u) ** 1.5))
        tesa = e.lerp(m, tt)
        dist = (Vector((0, -b, H)) - pr).length
        molle = math.sqrt(max(0.0, lung * lung - dist * dist)) * 0.16
        tesa.z -= (0.05 + molle) * sin(pi * tt)
        raggio = sin(pi * min(1.0, tt * 1.02))
        tesa.z += amp * 0.045 * raggio * sin(x * 13.0 / max(a, 1.2) * 1.4)
        return tuple(app.lerp(tesa, peso))

    v, uv = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            v.append(punto(2 * i / nx - 1, 2 * j / ny - 1, i, j))
            uv.append((i / nx, j / ny))
    f, mats = [], []
    base = materiale("stoffa_bagnata", "bagnata", rough=0.28) if bagnata else materiale("stoffa", "panna", rough=0.9)
    orlo = materiale("orlo_bagnato", "bagnata_2", rough=0.3) if bagnata else materiale("orlo", "lilla", rough=0.9)
    for j in range(ny):
        for i in range(nx):
            q = j * (nx + 1) + i
            f.append([q, q + 1, q + nx + 2, q + nx + 1])
            m = base
            u = (2 * (i + 0.5) / nx - 1) * larga
            if fantasia:
                col = fantasia(i, j, nx, ny)
                m = materiale("fantasia_" + col, col, rough=0.9)
            elif min(i, j, nx - 1 - i, ny - 1 - j) == 1:
                m = orlo
            if piega and abs(u - x_piega) < 0.10:       # la cucitura a punti sulla piega
                m = orlo if j % 3 else materiale("filo", "prugna")
            mats.append(m)
    c = Costruttore()
    c.aggiungi(v, f, mats, contorno=False, uv=uv)
    return c


# ---------------------------------------------------------------------------
# GIARDINO DELLE NOZZE E FONDALI
# ---------------------------------------------------------------------------
def grappolo(c, p, h=0.5, r=0.13, verde=True):
    """Grappolo di glicine: cono rovesciato a gradini, con le foglie in cima."""
    prof = [(-h, 0.0), (-h * 0.80, r * 0.42), (-h * 0.62, r * 0.36), (-h * 0.50, r * 0.78), (-h * 0.34, r * 0.66), (-h * 0.18, r), (0, r * 0.4)]
    vs, fs = tornio(prof, 6)
    mats = []
    for k in range(len(prof) - 1):
        mats += [materiale("glicine") if k < 3 else materiale("glicine_chiaro", misto("glicine", "bianco", 0.28))] * 6
    mats.append(materiale("glicine"))
    c.aggiungi(vs, fs, mats, M=T(p), contorno=False)
    if verde:
        for k in range(2):
            vs, fs = ellissoide(0.12, 0.05, 0.035, 5, 3)
            c.aggiungi(vs, fs, materiale("foglia") if k else materiale("foglia_scura"), contorno=False,
                       M=T(Vector(p) + Vector((0.05 * (-1) ** k, 0, 0.03))) @ Rz(55 * (-1) ** k) @ Ry(18 * (-1) ** k))


def pergola(larga=4.4, prof=1.3, alta=2.7, seme=4):
    """Pergola bianca col glicine che pende."""
    c = Costruttore()
    b = materiale("bianco_pergola", "panna")
    rnd = random.Random(seme)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.aggiungi(*scatola(0.13, 0.13, alta), b, M=T((sx * (larga / 2 - 0.2), sy * prof / 2, alta / 2)))
            c.aggiungi(*scatola(0.22, 0.22, 0.12), b, M=T((sx * (larga / 2 - 0.2), sy * prof / 2, 0.06)))
    for sy in (-1, 1):
        c.aggiungi(*scatola(larga + 0.3, 0.09, 0.16), b, M=T((0, sy * prof / 2, alta + 0.06)))
    n = int(larga / 0.42)
    for k in range(n + 1):
        x = -larga / 2 + larga * k / n
        c.aggiungi(*scatola(0.07, prof + 0.55, 0.11), b, M=T((x, 0, alta + 0.19)))
    for k in range(int(larga * 5.2)):
        x = -larga / 2 + (k + 0.5) / 5.2
        y = (-prof / 2 - 0.16) if k % 3 else rnd.uniform(-prof * 0.3, prof * 0.4)
        bordo = abs(x) / (larga / 2)
        grappolo(c, (x + rnd.uniform(-.05, .05), y + rnd.uniform(-.04, .06), alta + 0.10), 0.30 + 0.32 * bordo + rnd.uniform(0, 0.14), rnd.uniform(0.10, 0.14))
    for k in range(int(larga * 3)):
        x = rnd.uniform(-larga / 2, larga / 2)
        vs, fs = ico(0, rnd.uniform(0.11, 0.17))
        c.aggiungi(vs, fs, materiale("foglia") if k % 2 else materiale("foglia_scura"), contorno=False,
                   M=T((x, rnd.uniform(-prof / 2 - 0.1, prof / 2), alta + 0.27)) @ Sc(1.3, 1, 0.6))
    return c


def sedia():
    """Sedia bianca da giardino, col nastro lilla sullo schienale (davanti = -Y)."""
    c = Costruttore()
    b = materiale("bianco_pergola", "panna")
    for sx in (-1, 1):
        c.aggiungi(*asta((sx * 0.21, -0.20, 0), (sx * 0.19, -0.18, 0.46), 0.024, 5), b)
        c.aggiungi(*tubo([(sx * 0.21, 0.24, 0), (sx * 0.19, 0.19, 0.46), (sx * 0.19, 0.24, 0.80), (sx * 0.12, 0.27, 0.98)], 0.026, 5), b)
    c.aggiungi(*asta((-0.13, 0.27, 0.975), (0.13, 0.27, 0.975), 0.03, 5), b)
    girato(c, [(0.45, 0.225, b), (0.49, 0.235, b)], 10)
    girato(c, [(0.49, 0.20, materiale("lilla")), (0.525, 0.185, materiale("lilla"))], 10)
    for x in (-0.09, 0, 0.09):
        c.aggiungi(*asta((x, 0.20, 0.48), (x, 0.265, 0.96), 0.014, 4), b)
    for sx in (-1, 1):
        vs, fs = prisma([(0, 0), (sx * 0.13, 0.07), (sx * 0.13, -0.05)], 0.03)
        c.aggiungi(vs, fs, materiale("glicine"), M=T((0, 0.215, 0.78)))
        c.aggiungi(*striscia([(0, 0.20, 0.78), (sx * 0.05, 0.20, 0.66), (sx * 0.06, 0.21, 0.56)], 0.05, (1, 0, 0)), materiale("glicine"))
    return c


def lucine(larga=4.0, sfere=9, freccia=0.45):
    """Filo di lucine a sfera teso fra due punti alla stessa quota (origine sotto la sfera più bassa)."""
    c = Costruttore()
    z0 = 0.22
    pts = [(-larga / 2 + larga * k / 24, 0, z0 + freccia * (2 * k / 24 - 1) ** 2) for k in range(25)]
    c.aggiungi(*tubo(pts, 0.010, 4), materiale("filo_luci", "calzoni"))
    for k in range(sfere):
        t = (k + 0.5) / sfere
        x, z = -larga / 2 + larga * t, z0 + freccia * (2 * t - 1) ** 2
        vs, fs = cilindro(6, 0.028, 0.022, 0.05)
        c.aggiungi(vs, fs, materiale("filo_luci", "calzoni"), M=T((x, 0, z - 0.03)))
        vs, fs = ico(1, 0.078)
        c.aggiungi(vs, fs, materiale("lampadina", "fiamma_cuore", emis=0.6), M=T((x, 0, z - 0.12)))
    return c


POSE_NASTRI = ["calmi", "si_alzano", "vento"]


def nastri(posa="calmi"):
    """Palo con i nastri che si alzano verso +X per annunciare la raffica."""
    c = Costruttore()
    al = {"calmi": 0.0, "si_alzano": 0.55, "vento": 1.0}[posa]
    b = materiale("bianco_pergola", "panna")
    girato(c, [(0, 0.16, b), (0.05, 0.14, b), (0.08, 0.04, b), (1.75, 0.03, b)], 8)
    girato(c, [(1.72, 0.0, oro()), (1.77, 0.065, oro()), (1.83, 0.065, oro()), (1.88, 0.0, oro())], 8)
    for k, col in enumerate(("glicine", "menta", "pesca", "celeste")):
        ang = rad(86 - 78 * al - 7 * k * al)               # 86 gradi = pende, 0 = orizzontale
        p = Vector((0.03, -0.045 + 0.03 * k, 1.68 - 0.035 * k))
        pts, w = [], []
        for j in range(10):
            pts.append(p + Vector((0, 0, 0)))
            w.append(0.085 * (1 - 0.35 * j / 9))
            on = al * 34 * sin(j * 1.25 + k) + (1 - al) * 5 * sin(j + k)
            pz = ang + rad(on)
            p = p + Vector((0.115 * cos(pz), (0.018 * (k - 1.5)) * (1 - 0.6 * al), -0.115 * sin(pz)))
        largo = Vector((0, 1, 0)).lerp(Vector((0.0, 0.55, 0.8)), al)
        c.aggiungi(*striscia(pts, w, largo if al else (0.55, 0.8, 0)), materiale("nastro_" + col, col))
    return c


def pacco(c, x, y, z, sx, sy, sz, col, nastro, g=0):
    M = T((x, y, z)) @ Rz(g)
    c.aggiungi(*scatola(sx, sy, sz), materiale(col), M=M @ T((0, 0, sz / 2)))
    c.aggiungi(*scatola(sx * 1.06, sy * 1.06, 0.05), materiale(col), M=M @ T((0, 0, sz - 0.02)))
    c.aggiungi(*scatola(sx * 1.08, 0.05, sz + 0.012), materiale(nastro), M=M @ T((0, 0, sz / 2 + 0.003)))
    c.aggiungi(*scatola(0.05, sy * 1.08, sz + 0.012), materiale(nastro), M=M @ T((0, 0, sz / 2 + 0.003)))
    for s in (-1, 1):
        vs, fs = prisma([(0, 0), (s * 0.10, 0.09), (s * 0.12, 0.01)], 0.04)
        c.aggiungi(vs, fs, materiale(nastro), M=M @ T((0, 0, sz)))


def tavolo_regali():
    """Tavolino con la tovaglietta e i regali di nozze."""
    c = Costruttore()
    girato(c, [(0, 0.60, materiale("lilla")), (0.05, 0.60, materiale("panna")), (0.62, 0.55, materiale("panna")), (0.64, 0.54, materiale("panna"))], 14)
    pacco(c, -0.22, 0.05, 0.64, 0.42, 0.36, 0.30, "celeste", "panna", 12)
    pacco(c, 0.24, 0.10, 0.64, 0.32, 0.32, 0.42, "pesca", "prugna", -10)
    pacco(c, 0.08, -0.26, 0.64, 0.26, 0.22, 0.18, "menta", "oro", 20)
    pacco(c, -0.22, 0.05, 0.94, 0.26, 0.24, 0.18, "rosa", "vino", -14)
    pacco(c, 0.60, -0.28, 0.0, 0.34, 0.30, 0.30, "glicine", "panna", 24)
    return c


def siepe(larga=8.0, seme=1):
    """Siepe bassa e chiara: chiude il prato dietro gli invitati."""
    c = Costruttore()
    rnd = random.Random(seme)
    v1, v2 = materiale("siepe", misto("prato", "foglia_scura", 0.32)), materiale("siepe_2", misto("prato", "foglia_scura", 0.14))
    n = int(larga / 0.42)
    for k in range(n):
        x = -larga / 2 + larga * (k + 0.5) / n
        vs, fs = ico(1, 0.36)
        c.aggiungi(vs, fs, v1 if k % 2 else v2, M=T((x, rnd.uniform(-.05, .05), 0.30)) @ Rz(rnd.uniform(0, 90)) @ Sc(1, 0.8, rnd.uniform(1.0, 1.3)))
        if k % 2:
            vs, fs = ico(0, 0.05)
            c.aggiungi(vs, fs, materiale("rosa") if k % 4 == 1 else materiale("bianco"), M=T((x + 0.1, -0.29, 0.40 + 0.12 * (k % 3))))
    return c.appoggia()


def fondale_giardino():
    """Prato, siepe, pergola col glicine, sedie e tavolo dei regali."""
    c = Costruttore()
    c.aggiungi(*scatola(8, 3.0, 0.08), materiale("prato"), M=T((0, 0, 0.04)))
    c.unisci(siepe(8.0), T((0, 1.15, 0.08)))
    c.unisci(pergola(5.0, 1.1), T((0, 0.25, 0.08)))
    c.unisci(sedia(), T((-1.2, -0.6, 0.08)) @ Rz(15))
    c.unisci(sedia(), T((0.9, -0.6, 0.08)) @ Rz(-12))
    c.unisci(tavolo_regali(), T((3.1, -0.4, 0.08)) @ Sc(0.85, 0.85, 0.85))
    c.unisci(nastri("calmi"), T((-3.3, -0.5, 0.08)))
    return c


def fondale_lago():
    """Riva del lago: acqua a strisce, colline chiare, pontile, barchetta e canne."""
    c = Costruttore()
    rnd = random.Random(6)
    c.aggiungi(*scatola(8, 2.9, 0.06), materiale("lago"), M=T((0, 0.05, 0.03)))
    v = [(-4, -1.5, 0.09), (4, -1.5, 0.09)] + [(4 - 8 * k / 10, -0.85 + 0.14 * sin(k * 1.4), 0.09) for k in range(11)]
    v += [(x, y, 0.0) for x, y, _ in v]
    n = 13
    f = [list(range(n)), list(reversed(range(n, 2 * n)))] + [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)]
    c.aggiungi(v, f, materiale("prato"))
    chiaro = materiale("lago_luce", misto("lago", "bianco", 0.5))
    for k in range(16):
        x, y, l = rnd.uniform(-3.4, 3.4), rnd.uniform(-0.45, 1.0), rnd.uniform(0.25, 0.7)
        c.aggiungi([(x - l / 2, y, 0.066), (x, y - 0.025, 0.066), (x + l / 2, y, 0.066), (x, y + 0.025, 0.066)], [[0, 1, 2, 3]], chiaro)
    for k, (x, r, h) in enumerate(((-3.0, 1.3, 0.85), (-1.1, 1.5, 0.62), (1.0, 1.4, 0.95), (2.9, 1.3, 0.70))):
        vs, fs = tornio([(0, r), (h * 0.45, r * 0.80), (h * 0.85, r * 0.42), (h, 0.0)], 9)
        vs = [(max(-4 - x, min(4 - x, px)), py * 0.28, pz) for px, py, pz in vs]
        c.aggiungi(vs, fs, materiale("collina_%d" % (k % 2), misto(("menta", "glicine")[k % 2], "bianco", 0.45)), M=T((x, 1.28, 0.02)))
    # barchetta a vela
    M = T((-1.7, 0.15, 0.05))
    vs, fs = prisma([(-0.42, 0.20), (0.46, 0.20), (0.30, 0.0), (-0.32, 0.0)], 0.26)
    c.aggiungi(vs, fs, materiale("bianco_pergola", "panna"), M=M)
    c.aggiungi(*asta((0, 0, 0.18), (0, 0, 1.12), 0.018, 5), materiale("legno_scuro"), M=M)
    c.aggiungi([(0.04, 0, 0.30), (0.42, 0, 0.32), (0.04, 0, 1.08)], [[0, 1, 2]], materiale("pesca"), M=M)
    c.aggiungi([(-0.04, 0, 0.32), (-0.30, 0, 0.34), (-0.04, 0, 0.92)], [[0, 2, 1]], materiale("bianco"), M=M)
    # pontile
    for k in range(7):
        c.aggiungi(*scatola(0.62, 0.17, 0.05), materiale("legno" if k % 2 else "legno_2"), M=T((1.7, -0.85 + 0.20 * k, 0.24)))
    for y in (-0.65, 0.35):
        for sx in (-1, 1):
            c.aggiungi(*asta((1.7 + sx * 0.33, y, 0.0), (1.7 + sx * 0.33, y, 0.42), 0.04, 6), materiale("legno_scuro"))
    for k in range(12):                                       # canne sulla riva
        x = (-3.6 if k < 6 else 3.2) + 0.13 * (k % 6)
        h = rnd.uniform(0.5, 0.85)
        c.aggiungi(*asta((x, -0.85, 0.08), (x + rnd.uniform(-.06, .06), -0.85, h), 0.014, 4), materiale("foglia_scura"))
        c.aggiungi(*asta((x, -0.85, h - 0.06), (x, -0.85, h + 0.10), 0.034, 6), materiale("legno_scuro"))
    return c


def fondale_salone():
    """Salone del sindaco: parete rosa pallido, specchi d'oro, tende e parquet a scacchi."""
    c = Costruttore()
    c.aggiungi(*scatola(8, 3.0, 0.06), materiale("legno"), M=T((0, 0, 0.03)))
    m2 = materiale("legno_2")
    for i in range(16):
        for j in range(6):
            if (i + j) % 2:
                x, y = -4 + 0.5 * i, -1.5 + 0.5 * j
                c.aggiungi(*quad((x, y, 0.064), (x + 0.5, y, 0.064), (x + 0.5, y + 0.5, 0.064), (x, y + 0.5, 0.064)), m2)
    par = materiale("parete_salone", misto("rosa", "bianco", 0.55))
    c.aggiungi(*scatola(8, 0.10, 2.9), par, M=T((0, 1.45, 1.45)))
    c.aggiungi(*scatola(8, 0.16, 0.55), materiale("bianco_pergola", "panna"), M=T((0, 1.42, 0.30)))
    c.aggiungi(*scatola(8, 0.22, 0.14), oro(), M=T((0, 1.40, 2.85)))
    for x in (-2.3, 0, 2.3):                                  # specchi ad arco
        def arco(l, h, z0):
            return [(-l, z0), (l, z0)] + [(l * cos(pi * k / 8), z0 + h + l * 0.8 * sin(pi * k / 8)) for k in range(9)]
        vs, fs = prisma(arco(0.52, 1.10, 0.72), 0.08)
        c.aggiungi(vs, fs, oro(), M=T((x, 1.37, 0)))
        vs, fs = prisma(arco(0.44, 1.08, 0.80), 0.04)
        c.aggiungi(vs, fs, materiale("specchio", misto("celeste", "bianco", 0.55), rough=0.15), M=T((x, 1.33, 0)))
        for dx in (-0.12, 0.10):
            c.aggiungi([(x + dx - 0.16, 1.305, 0.95), (x + dx - 0.08, 1.305, 0.95), (x + dx + 0.20, 1.305, 1.75), (x + dx + 0.12, 1.305, 1.75)],
                       [[0, 1, 2, 3]], materiale("bianco"))
    for x in (-3.55, -1.15, 1.15, 3.55):                      # tende a pieghe raccolte da un cordone
        n = 12
        v, f = [], []
        for z, l in ((0.10, 0.36), (0.75, 0.24), (1.15, 0.17), (1.7, 0.30), (2.75, 0.38)):
            for k in range(n + 1):
                v.append((x + l * (2 * k / n - 1), 1.25 + (0.07 if k % 2 else -0.03), z))
        for j in range(4):
            for k in range(n):
                q = j * (n + 1) + k
                f.append([q, q + 1, q + n + 2, q + n + 1])
        c.aggiungi(v, f, materiale("tenda", misto("glicine", "bianco", 0.40)))
        c.aggiungi(*scatola(0.40, 0.18, 0.07), oro(), M=T((x, 1.25, 1.15)))
    return c


def fondale_veranda():
    """Veranda di Natale: vetrata con la neve sui davanzali, colline bianche e abete addobbato."""
    c = Costruttore()
    b, neve = materiale("bianco_pergola", "panna"), materiale("neve")
    c.aggiungi(*scatola(8, 3.0, 0.06), materiale("legno"), M=T((0, 0, 0.03)))
    for k in range(0, 8, 2):
        c.aggiungi(*quad((-4, -1.5 + 0.35 * k, 0.064), (4, -1.5 + 0.35 * k, 0.064), (4, -1.15 + 0.35 * k, 0.064), (-4, -1.15 + 0.35 * k, 0.064)), materiale("legno_2"))
    c.aggiungi(*scatola(8, 0.04, 2.7), materiale("cielo_neve", misto("celeste", "bianco", 0.45)), M=T((0, 1.46, 1.40)))
    for k, (x, r, h) in enumerate(((-2.4, 1.5, 0.95), (0.3, 1.8, 0.70), (2.6, 1.35, 1.05))):    # colline dietro il vetro
        vs, fs = ellissoide(r, 0.015, h, 14, 8)
        vs = [(px, py, max(pz, -0.45)) for px, py, pz in vs]
        c.aggiungi(vs, fs, materiale("neve_%d" % (k % 2), misto("neve", "celeste", 0.06 + 0.12 * (k % 2))), M=T((x, 1.425 - 0.012 * k, 0.70)))
    rnd = random.Random(3)
    for k in range(26):
        vs, fs = ico(0, rnd.uniform(0.025, 0.045))
        c.aggiungi(vs, fs, materiale("bianco"), M=T((rnd.uniform(-3.8, 3.8), 1.385, rnd.uniform(1.0, 2.6))))
    c.aggiungi(*scatola(8, 0.16, 0.70), b, M=T((0, 1.40, 0.35)))
    for k in range(9):
        c.aggiungi(*scatola(0.09, 0.14, 2.1), b, M=T((-4 + 0.045 + k * 0.989, 1.38, 1.70)))
    for z in (1.65, 2.72):
        c.aggiungi(*scatola(8, 0.12, 0.09), b, M=T((0, 1.38, z)))
    for z, y in ((0.74, 1.30), (1.72, 1.34)):                  # neve sui davanzali
        for k in range(8):
            vs, fs = ellissoide(0.42, 0.10, 0.07 + 0.03 * (k % 3), 8, 5)
            c.aggiungi(vs, fs, neve, M=T((-3.5 + k * 0.989, y, z)))
    M = T((2.75, 0.35, 0.06))                                  # abete
    c.aggiungi(*asta((0, 0, 0), (0, 0, 0.35), 0.10, 7), materiale("legno_scuro"), M=M)
    for k, (z, r, h) in enumerate(((0.25, 0.78, 0.85), (0.75, 0.62, 0.75), (1.20, 0.46, 0.65), (1.58, 0.30, 0.55))):
        girato(c, [(0, r * 0.85, materiale("abete")), (0.06, r, materiale("abete")), (h, 0.0, materiale("abete"))], 9, M=M @ T((0, 0, z)) @ Rz(17 * k))
        for q in range(6 - k):
            a = 2 * pi * (q + 0.3 * k) / (6 - k)
            vs, fs = ico(1, 0.065)
            c.aggiungi(vs, fs, materiale(("oro", "rosa", "glicine")[(q + k) % 3]), M=M @ T((0.93 * r * cos(a), 0.93 * r * sin(a), z + 0.05)))
    vs, fs = prisma([((0.15 if k % 2 == 0 else 0.065) * sin(2 * pi * k / 10), (0.15 if k % 2 == 0 else 0.065) * cos(2 * pi * k / 10)) for k in range(10)], 0.05)
    c.aggiungi(vs, fs, oro(), M=M @ T((0, 0, 2.20)))
    pacco(c, 1.85, 0.0, 0.06, 0.42, 0.36, 0.32, "menta", "panna", 15)
    pacco(c, 3.45, -0.35, 0.06, 0.34, 0.32, 0.40, "rosa", "oro", -12)
    return c


# ---------------------------------------------------------------------------
# Scena, luci, camera, render
# ---------------------------------------------------------------------------
def nuova_scena(campioni=None):
    """Scena vuota con Cycles su CPU: da chiamare prima di qualunque modello."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = campioni or CAMPIONI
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
# Elenco dei modelli
# ---------------------------------------------------------------------------
def modelli_semplici():
    """Un oggetto, nessuna animazione: {nome del .glb: Costruttore}."""
    return {
        "piatto": piatto(), "bottiglia": bottiglia(), "vassoio-branzino": vassoio(), "piramide-bicchieri": piramide(),
        "piatto-rotto": piatto_rotto(), "calice-rotto": calice_rotto(), "bottiglia-rotta": bottiglia_rotta(),
        "brocca-rotta": brocca_rotta(), "zuppiera-rotta": zuppiera_rotta(), "torta-spiaccicata": torta_spiaccicata(),
        "candelabro-caduto": candelabro_caduto(),
        "macchia-vino": macchia("vino", 3), "macchia-acqua": macchia("acqua", 5), "macchia-minestra": macchia("minestra", 9),
        "fosco-inchino": fosco("inchino"), "fosco-lavapiatti": fosco("lavapiatti"),
        "zio-branzino": invitato("zio", "tranquillo", pesce=True),
        "pergola": pergola(), "siepe": siepe(), "sedia": sedia(), "lucine": lucine(), "tavolo-regali": tavolo_regali(),
        "fondale-lago": fondale_lago(), "fondale-salone": fondale_salone(), "fondale-veranda": fondale_veranda(),
    }


def modelli_con_pose():
    """Pose con la stessa topologia: {nome: {posa: Costruttore}}; la prima è la base, le altre shape key."""
    out = {
        "protagonista": {p: fosco(p) for p in FOSCO_SHAPE},
        "gatto": {p: gatto(p) for p in POSE_GATTO},
        "nastri": {p: nastri(p) for p in POSE_NASTRI},
        "tovaglia-tonda": {f: tovaglia("tondo", f) for f in FASI_TOVAGLIA},
        "tovaglia-lunga": {f: tovaglia("lungo", f) for f in FASI_TOVAGLIA},
        "tovaglia-bagnata": {f: tovaglia("tondo", f, bagnata=True) for f in FASI_TOVAGLIA},
        "tovaglia-piega": {f: tovaglia("tondo", f, piega=True) for f in FASI_TOVAGLIA},
    }
    for nome, fn in (("calice", calice), ("brocca", brocca), ("zuppiera", zuppiera), ("candelabro", candelabro)):
        out[nome] = {("dritto" if g == 0 else "inclinato_%d" % g): fn(g) for g in (0, 15, 30)}
    for chi in INVITATI:
        out[chi] = {p: invitato(chi, p) for p in POSE_INVITATO}
    return out


def modelli_a_parti():
    """Modelli fatti di pezzi separati: {nome: {parte: (Costruttore, matrice)}}."""
    out = {"torta": {}}
    z = 0.0
    for i in range(3):
        out["torta"]["strato_%d" % (i + 1)] = (strato_torta(i), T((0, 0, z)))
        z += STRATI_TORTA[i][1]
    out["torta"]["sposini"] = (sposini(), T((0, 0, z)))
    for tipo in TAVOLI:
        out["tavolo-" + tipo] = {"gambe": (gambe_tavolo(tipo), Matrix.Identity(4)), "piano": (piano_tavolo(tipo), T((0, 0, H_TAV - 0.09)))}
    return out


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali, su una gradinata
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E9E4F6", 0.50)
    larga = 19.6
    el = 28.0
    gr = Costruttore()
    fondo, fondo2 = materiale("vetrina", "#CFC8DE", rough=0.95), materiale("vetrina_2", "#C4BCD6", rough=0.95)
    # righe dal davanti: (alzata del gradino, profondità, [(modello, x, scala, rotazione)])
    dritti = [(piatto(), 1.89, 0), (calice(), 2.01, 0), (bottiglia(), 1.89, 0), (brocca(), 2.01, 0), (zuppiera(), 1.89, 0),
              (candelabro(), 1.77, 0), (torta(), 1.89, 0), (piramide(), 1.89, 0), (vassoio(), 1.89, 0)]
    storti = [(calice(15), 1.74, 0), (calice(30), 1.74, 0), (brocca(15), 1.62, 0), (brocca(30), 1.62, 0), (zuppiera(15), 1.57, 0),
              (zuppiera(30), 1.57, 0), (candelabro(15), 1.51, 0), (candelabro(30), 1.51, 0), (torta((3, 6, 9)), 1.57, 0)]

    def con_macchia(c, col, seme):
        m = macchia(col, seme, 0.44)
        m.unisci(c)
        return m
    cocci = [(piatto_rotto(), 1.73, 0), (con_macchia(calice_rotto(), "vino", 3), 1.73, 0), (con_macchia(bottiglia_rotta(), "vino", 7), 1.66, 0),
             (con_macchia(brocca_rotta(), "acqua", 5), 1.66, 0), (con_macchia(zuppiera_rotta(), "minestra", 9), 1.66, 0),
             (torta_spiaccicata(), 1.54, 0), (candelabro_caduto(), 1.60, 0)]
    foschi = [(fosco("pronto"), 1.51, 28), (fosco("strappo"), 1.51, 62), (fosco("attesa"), 1.51, 0), (fosco("inchino"), 1.51, 32),
              (fosco("mani_nei_capelli"), 1.51, 0), (fosco("lavapiatti"), 1.51, 16)]
    gatti = [(gatto("dorme_0"), 1.44, 0), (gatto("occhio_aperto"), 1.44, 0), (gatto("cammina_1"), 1.44, 60), (gatto("cammina_4"), 1.44, 60),
             (gatto("si_stiracchia"), 1.44, 65)]
    ospiti = [(invitato("sposa"), 1.31, 0), (invitato("sposo"), 1.31, 0), (invitato("zio"), 1.31, 0), (invitato("nonna"), 1.31, 0),
              (invitato("bambina"), 1.31, 0), (invitato("zio", "tranquillo", True), 1.31, 0), (invitato("sposa", "copre_occhi"), 1.31, 0),
              (invitato("nonna", "copre_occhi"), 1.31, 0), (invitato("sposo", "applaude_1"), 1.31, 0), (invitato("bambina", "applaude_2"), 1.31, 0)]
    stoffe = []
    for f in FASI_TOVAGLIA:
        if f in ("tesa", "tirata", "arricciata"):
            t = tavolo("tondo")
            t.unisci(tovaglia("tondo", f))
        else:                                                 # quelle già sfilate, senza tavolo
            t = tovaglia("tondo", f, presa=(0, -0.9 if f != "a_terra" else 0, 0.95))
            t.appoggia(None if f == "a_terra" else 0.25)
        stoffe.append((t, 0.66, 0))
    for kw in (dict(bagnata=True), dict(piega=True)):
        t = tavolo("tondo")
        t.unisci(tovaglia("tondo", "tesa", **kw))
        stoffe.append((t, 0.66, 0))
    lunghi = tavolo("lungo")
    lunghi.unisci(tovaglia("lungo", "arricciata"))
    mobili = [(tavolo("tondo"), 0.66, 0), (tavolo("lungo"), 0.66, 0), (lunghi, 0.66, 0), (sedia(), 1.25, -20), (nastri("calmi"), 0.85, 0),
              (nastri("vento"), 0.85, 0), (tavolo_regali(), 0.95, 0)]
    scenari = [(fondale_giardino(), 0.56, 0), (fondale_lago(), 0.56, 0), (fondale_salone(), 0.56, 0), (fondale_veranda(), 0.56, 0)]
    righe = [  # (contenuto, quota del gradino, y, posizioni x o None)
        (dritti, None), (storti, None), (cocci, None), (foschi + gatti, None), (ospiti, None), (stoffe, None), (mobili, None), (scenari, None)]
    # posizione verticale sullo schermo (unità della camera) della base di ogni riga
    quota_v = [0.0, 2.25, 4.45, 6.05, 8.80, 11.10, 13.25, 15.05]
    se, ce = sin(rad(el)), cos(rad(el))
    passo = 1.5
    for riga, ((roba, _), v) in enumerate(zip(righe, quota_v)):
        y = passo * riga
        z = (v - y * se) / ce
        gr.aggiungi(*scatola(60, passo, 40), fondo if riga % 2 else fondo2, M=T((0, y + (0 if riga < 7 else 0), z - 20)), contorno=False)
        larghezze = []
        for c, k, g in roba:
            R = Rz(g)
            xs = [(R @ Vector(p)).x * k for p in c.v]
            larghezze.append((min(xs), max(xs)))
        tot = sum(b - a for a, b in larghezze)
        aria = (larga - 0.7 - tot) / max(1, len(roba) - 1)
        x = -larga / 2 + 0.35
        for n, ((c, k, g), (a, b)) in enumerate(zip(roba, larghezze)):
            oggetto(c.mesh("m_%d_%d" % (riga, n)), T((x - a, y, z)) @ Rz(g) @ Sc(k, k, k))
            x += b - a + aria
        print("riga %d: spazio fra i modelli %.2f" % (riga, aria))
    # parete di fondo
    gr.aggiungi(*scatola(60, 0.2, 60), fondo2, M=T((0, passo * 8 + 1.0, 0)), contorno=False)
    gr.aggiungi(*scatola(60, 12, 0.2), fondo2, M=T((0, -6.75, -0.1)), contorno=False)
    oggetto(gr.mesh("gradinata"))
    luce("principale", 2.1, "#FFF8EE", direzione=(0.45, 0.55, -0.85), ang=8)
    luce("riempimento", 0.35, "#E8E4FF", direzione=(-0.7, 0.6, -0.4), ang=25)
    centro = Vector((0, 0, 8.70 / ce))
    pos = centro - Vector((0, ce, -se)) * 60
    camera(sc, pos, centro, orto=larga)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: lo strappo, come lo vede il giocatore
# ---------------------------------------------------------------------------
def arco_pericolo(raggio=0.30, a0=-10, a1=75, spess=0.026):
    """Arco rosso con la punta: dice da che parte sta cadendo un oggetto (piano xz, verso +X)."""
    c = Costruttore()
    m = materiale("arco_pericolo", "fragola", emis=0.55)
    pts = [(raggio * sin(rad(a)), 0, raggio * cos(rad(a))) for a in [a0 + (a1 - a0) * k / 10 for k in range(11)]]
    c.aggiungi(*tubo(pts, [spess * (0.35 + 0.65 * k / 10) for k in range(11)], 6), m, contorno=False)
    f = Vector(pts[-1])
    vs, fs = cilindro(6, spess * 2.6, 0.0, spess * 5)
    c.aggiungi(vs, fs, m, M=T(f) @ Ry(90 + a1) @ T((0, 0, spess * 2)), contorno=False)
    return c


def prato(larga=16, y0=-7, y1=16, seme=2):
    """Prato con ciuffi e fiorellini."""
    c = Costruttore()
    rnd = random.Random(seme)
    n, m = 16, 23
    chiaro = [materiale("prato"), materiale("prato_2", misto("prato", "bianco", 0.10)), materiale("prato_3", misto("prato", "menta", 0.14))]
    for i in range(n):
        for j in range(m):
            x0, x1 = -larga / 2 + larga * i / n, -larga / 2 + larga * (i + 1) / n
            a, b = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
            c.aggiungi(*quad((x0, a, 0), (x1, a, 0), (x1, b, 0), (x0, b, 0)), chiaro[0 if (i + j) % 2 else 1])
    for k in range(230):
        x, y = rnd.uniform(-4.5, 4.5), rnd.uniform(-5, 9)
        for q in range(3):
            vs, fs = cilindro(3, 0.022, 0.0, rnd.uniform(0.10, 0.17))
            c.aggiungi(vs, fs, chiaro[2] if q else materiale("foglia"), M=T((x + 0.04 * (q - 1), y, 0.06)) @ Ry(14 * (q - 1)))
        if k % 4 == 0:
            vs, fs = ico(0, 0.04)
            c.aggiungi(vs, fs, materiale(("bianco", "rosa", "guanti")[k // 4 % 3]), M=T((x + 0.1, y, 0.06)))
    return c


def render_scena():
    sc = svuota_scena()
    mondo(sc, "#DCD6F6", 0.54)
    zt = H_TAV + 0.02

    def metti(c, x, y, z, g=0, k=1.0):
        n = "s_%d" % len(bpy.data.objects)
        return oggetto(c.mesh(n), T((x, y, z)) @ Rz(g) @ Sc(k, k, k))

    metti(prato(), 0, 0, 0)
    metti(tavolo("tondo"), 0, 0, 0)
    # Fosco in basso a sinistra: tira verso di sé e guarda il giocatore
    F = T((-0.80, -3.42, 0)) @ Rz(142) @ Sc(1.16, 1.16, 1.16)
    f = fosco("strappo", testa_mondo=(-16, -108, -10))
    oggetto(f.mesh("fosco"), F)
    m = POSE_FOSCO["strappo"]["mani"]
    mani = (F @ Vector(m[0]) + F @ Vector(m[1])) / 2
    metti(tovaglia("tondo", "arricciata", fantasia=fantasia_quadretti, sfilata=1.92, presa=tuple(mani + Vector((0.02, 0.05, 0.0)))), 0, 0, 0)
    # stoviglie: quelle dietro già sul legno, quelle davanti ancora sulla stoffa che scappa
    metti(candelabro(0), 0.02, 0.95, H_TAV, k=0.95)
    metti(torta((1.5, 3, 5)), -0.80, 0.52, H_TAV, k=1.0)
    metti(zuppiera(0), 0.82, 0.52, H_TAV, k=0.95)
    metti(brocca(0), 0.02, 0.33, H_TAV, k=0.80)
    metti(piatto(), -0.92, -0.46, zt + 0.055, k=0.85)
    metti(calice(15), 1.02, -0.36, zt, k=1.0)
    metti(bottiglia(0), -0.42, -0.62, zt, k=0.92)
    metti(arco_pericolo(0.40, -5, 62), 1.14, -0.40, zt + 0.42)
    # il gatto dorme fra le stoviglie; sul prato, il conto dei danni della tavola prima
    metti(gatto("dorme_0"), 0.42, -0.80, zt, 12, 0.95)
    metti(macchia("vino", 3), 1.22, -2.75, 0.005, 0, 0.95)
    metti(calice_rotto(), 1.22, -2.75, 0.01, 10, 1.0)
    # invitati dietro la tavola
    metti(invitato("nonna", "copre_occhi"), -1.52, 2.25, 0.36, 14)
    metti(invitato("sposa", "copre_occhi"), -0.66, 2.55, 0.42, 6)
    metti(invitato("sposo", "applaude_1"), 0.24, 2.55, 0.42, 0)
    metti(invitato("zio", "tranquillo"), 1.24, 2.35, 0.36, -10)
    metti(invitato("bambina", "applaude_2"), 1.95, 1.55, 0.44, -28)
    # giardino
    metti(pergola(6.4, 1.4, 2.75), 0, 5.0, 0)
    metti(siepe(10), 0, 6.8, 0)
    metti(sedia(), -2.0, 3.6, 0, 20)
    metti(sedia(), 1.7, 3.8, 0, -15)
    metti(tavolo_regali(), 2.0, 5.2, 0, 0, 0.8)
    metti(nastri("si_alzano"), -2.02, 0.9, 0, 0, 1.0)
    metti(lucine(5.4, 9, 0.5), 0, 3.4, 2.55)
    luce("sole", 2.55, "#FFF6E2", direzione=(0.55, 0.42, -1.0), ang=5)
    luce("cielo", 0.25, "#E3DCFF", direzione=(-0.5, 0.6, -0.6), ang=40)
    bersaglio = Vector((0.0, -0.04, 0.72))
    el = rad(33)
    pos = bersaglio + Vector((0, -cos(el), sin(el))) * 17.0
    cam = camera(sc, pos, bersaglio, lente=85)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36.0
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def esporta(obs, nome):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_animations=False, export_morph=True, export_morph_normal=False, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for ob in obs for p in ob.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    if tri > 5000:
        print("ATTENZIONE: %s supera i 5000 triangoli" % nome)
    return tri


def con_shape_key(nome, base, pose):
    """Oggetto con le pose come shape key (stessa topologia della posa di base)."""
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v) and cp.f == base.f, (nome, np)
            k = ob.shape_key_add(name=np, from_mix=False)
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta_tutto():
    rap = {}
    for nome, c in modelli_semplici().items():
        pulisci_oggetti()
        z = c.zmin()
        if abs(z) > 0.03:
            print("base di %s a z = %.3f" % (nome, z))
        rap[nome] = esporta([con_shape_key(nome, c, None)], nome)
    for nome, pose in modelli_con_pose().items():
        pulisci_oggetti()
        nomi = list(pose)
        rap[nome] = esporta([con_shape_key(nome, pose[nomi[0]], {n: pose[n] for n in nomi[1:]})], nome)
    for nome, parti in modelli_a_parti().items():
        pulisci_oggetti()
        obs = []
        for np, (c, M) in parti.items():
            ob = con_shape_key(np, c, None)
            ob.matrix_world = M
            obs.append(ob)
        rap[nome] = esporta(obs, nome)
    print("TRIANGOLI:", rap)


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if "--solo-scena" not in sys.argv:
        render_modelli()
    if "--solo-modelli" not in sys.argv:
        render_scena()
    if SOLO_RENDER or "--solo-scena" in sys.argv or "--solo-modelli" in sys.argv:
        return
    esporta_tutto()


if __name__ == "__main__":
    main()
