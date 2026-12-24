"""
Il Divano non Passa - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena   # un render solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 metro. Il gioco si vede dall'alto: +X è la destra dello schermo, +Y l'alto dello
schermo (il verso in cui si va), +Z l'altezza. Personaggi e gatto guardano verso +Y; i mobili
hanno il davanti verso -Y (la camera a 80° ne vede un filo). Origine alla base: al centro della
pianta per mobili e oggetti, sul cardine per le ante, nell'angolo in basso a sinistra per i moduli.

Per il passo degli sprite:
    MOBILI[nome](posa)      -> Costruttore del mobile         POSE_MOBILI[nome]  -> le sue pose
    sagoma(nome, posa)      -> poligoni di collisione (x, y)  ombra(nome, posa)  -> ombra separata
    personaggio(nome, posa) -> Gino, Lungone e i vicini       gatto(posa)
    MODULI[nome]()          -> pianerottoli                   PEZZI[nome]()      -> tutto il resto

Le pose hanno la stessa topologia, così nei .glb diventano shape key (morph target).
Stile: facce piatte, palette «Condominio anni Settanta», contorno scuro sottile (Solidify a
normali invertite). Il rosso pieno c'è solo sui divani da spostare.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector
from mathutils.geometry import convex_hull_2d, delaunay_2d_cdt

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
os.makedirs(USCITA, exist_ok=True)

CAMPIONI = 16 if PROVA else 48
rad = math.radians

# Palette «Condominio anni Settanta»
COL = {
    "divano": "#D13B2E", "cuscino": "#E8604C", "senape": "#D9A21B", "arancio": "#E98A2B",
    "pistacchio": "#B9C99A", "oliva": "#6E7B4A", "ottanio": "#1F5F66", "noce": "#7A4B2A",
    "graniglia": "#EFE6D2", "intonaco": "#F7F1E3", "celeste": "#A9C7CF", "mattone": "#B4452F",
    "nero": "#2A2320", "ceramica": "#2F7F86", "gradino": "#CFC4AE", "gatto": "#D9772B",
    "pelle_g": "#E8B48C", "pelle_l": "#8C5A3C", "guanti": "#F3E8CC", "ombra": "#2A2320",
    # derivati
    "divano_scuro": "#A82C22", "noce_chiaro": "#9A6438", "noce_scuro": "#5C371E", "ottone": "#C79A3A",
    "avorio": "#F6EED8", "celeste_scuro": "#7FA6B2", "massa": "#59653D", "grigio": "#9A9A92",
    "pietra": "#A8A69C", "pietra_scura": "#77766E", "blu_faro": "#2F5E8C", "felce": "#5E8C3A",
    "terra": "#5A3D28", "bianco": "#FBF8F0",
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


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
SPESS = 0.018          # spessore del contorno scuro


def mat(nome, rough=0.7, metal=0.0):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=rough, metal=metal)


_BLOCCHI = [0]


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo con gli spigoli smussati, centrato nell'origine. Ogni blocco è più piccolo del
    precedente di qualche decimo di millimetro: due facce esattamente sullo stesso piano (o i loro
    contorni) in Cycles verrebbero nere."""
    _BLOCCHI[0] = (_BLOCCHI[0] + 1) % 11
    d = 0.0004 * _BLOCCHI[0]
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


def piatto(poli, z):
    return [(x, y, z) for x, y in poli], [list(range(len(poli)))]


def cerchio(r, n, cx=0.0, cy=0.0, a0=0.0, a1=360.0):
    """Punti di un cerchio (o di un arco, estremi compresi)."""
    tutto = abs(a1 - a0) >= 359.9
    k = n if tutto else n - 1
    return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / k)), cy + r * math.sin(rad(a0 + (a1 - a0) * i / k)))
            for i in range(n)]


def dentro(p, poli):
    """Punto nel poligono (raggio orizzontale)."""
    x, y = p
    d = False
    for (x0, y0), (x1, y1) in zip(poli, poli[1:] + poli[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            d = not d
    return d


def area(poli):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poli, poli[1:] + poli[:1]))


def _sposta(poli, d):
    """Poligono antiorario con ogni lato spostato verso l'esterno di d[i] (angoli a spigolo vivo)."""
    n, out = len(poli), []
    for i in range(n):
        a, b, q = Vector(poli[i - 1]), Vector(poli[i]), Vector(poli[(i + 1) % n])
        u, w = (b - a).normalized(), (q - b).normalized()
        nu, nw = Vector((u.y, -u.x)), Vector((w.y, -w.x))
        d0, d1 = d[i - 1], d[i]
        det = u.x * w.y - u.y * w.x
        if abs(det) < 1e-3:
            out.append(tuple(b + nu * max(d0, d1, key=abs)))
            continue
        p, s = b + nu * d0, b + nw * d1
        k = ((s.x - p.x) * w.y - (s.y - p.y) * w.x) / det
        out.append(tuple(p + u * k))
    return out


def riempi(anelli, prova):
    """Triangola il piano diviso dai poligoni «anelli» e tiene i triangoli il cui centro supera prova(x, y)."""
    pts, bordi = [], []
    for a in anelli:
        o = len(pts)
        pts += [Vector((x, y)) for x, y in a]
        bordi += [(o + i, o + (i + 1) % len(a)) for i in range(len(a))]
    v, _, f, *_ = delaunay_2d_cdt(pts, bordi, [], 0, 1e-5)
    out = []
    for fa in f:
        cx, cy = sum(v[i].x for i in fa) / 3, sum(v[i].y for i in fa) / 3
        if prova(cx, cy):
            t = [(v[i].x, v[i].y) for i in fa]
            out.append(t if area(t) > 0 else t[::-1])
    return out


def ritaglia(poli, x0, y0, x1, y1):
    """Sutherland-Hodgman: poligono convesso ritagliato su un rettangolo."""
    for asse, lim, segno in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for a, b in zip(poli, poli[1:] + poli[:1]):
            da, db = (a[asse] - lim) * segno, (b[asse] - lim) * segno
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        poli = out
        if len(poli) < 3:
            return None
    return poli


def centra(c):
    """Pianta centrata sull'origine e base a quota zero (guardando le parti visibili, non il contorno)."""
    vv = [p for p, _ in _vertici_non_contorno(c)]
    dx = (min(p[0] for p in vv) + max(p[0] for p in vv)) / 2
    dy = (min(p[1] for p in vv) + max(p[1] for p in vv)) / 2
    dz = min(p[2] for p in vv)
    return c.trasforma(T((-dx, -dy, -dz)))


def _vertici_non_contorno(c):
    """Vertici delle facce che non sono contorno (per appoggiare a terra la parte visibile)."""
    out = []
    for fa, mi in zip(c.f, c.m):
        if c.mats[mi].name != "contorno":
            for i in fa:
                out.append((c.v[i], fa))
    return out


# ---------------------------------------------------------------------------
# MOBILI DA FAR PASSARE (coricati e in piedi)
# ---------------------------------------------------------------------------
def divano(posa="coricato"):
    """Divano a due posti 2,2 x 0,9 x 0,85, schienale verso +Y."""
    c = Costruttore()
    ro, cu, sc = mat("divano"), mat("cuscino"), mat("divano_scuro")
    c.aggiungi(*blocco(2.16, 0.84, 0.26, 0.03), ro, M=T((0, 0.0, 0.24)))
    c.aggiungi(*blocco(2.16, 0.24, 0.66, 0.07), ro, M=T((0, 0.33, 0.50)))
    for s in (-1, 1):                                           # braccioli col rotolo
        c.aggiungi(*blocco(0.24, 0.88, 0.40, 0.04), ro, M=T((s * 0.98, 0.0, 0.32)))
        c.aggiungi(*cilindro(10, 0.135, None, 0.9), ro, M=T((s * 0.965, 0.0, 0.55)) @ Rx(90))
        c.aggiungi(*cilindro(10, 0.075, None, 0.92), sc, M=T((s * 0.965, 0.0, 0.55)) @ Rx(90), contorno=False)
        # cuscino della seduta e dello schienale
        c.aggiungi(*blocco(0.82, 0.62, 0.17, 0.05), cu, M=T((s * 0.415, -0.12, 0.45)))
        c.aggiungi(*blocco(0.82, 0.18, 0.40, 0.06), cu, M=T((s * 0.415, 0.165, 0.68)) @ Rx(-14))
        # cuciture a croce e bottone
        M = T((s * 0.415, -0.17, 0.538))
        c.aggiungi(*scatola(0.70, 0.014, 0.008), sc, M=M, contorno=False)
        c.aggiungi(*scatola(0.014, 0.42, 0.008), sc, M=M, contorno=False)
        c.aggiungi(*tornio([(0, 0.04), (0.022, 0.032), (0.03, 0)], 8), sc, M=M, contorno=False)
        for x in (-0.2, 0.2):
            c.aggiungi(*ico(1, 0.032), sc, M=T((s * 0.415 + x, 0.075, 0.70)), contorno=False)
    # cucitura sopra lo schienale
    c.aggiungi(*scatola(2.0, 0.014, 0.008), sc, M=T((0, 0.36, 0.832)), contorno=False)
    for x in (-0.95, 0.95):
        for y in (-0.33, 0.33):
            c.aggiungi(*cilindro(6, 0.035, 0.05, 0.12), mat("noce"), M=T((x, y, 0.06)))
    return _posa_mobile(c, posa, Ry(-90))


def _posa_mobile(c, posa, M_piedi):
    c.contorna(SPESS)
    if posa == "in_piedi":
        c.trasforma(M_piedi)
    return centra(c)


ELLE = [(-1.2, 0.9), (-1.2, -0.9), (-0.3, -0.9), (-0.3, 0.0), (1.2, 0.0), (1.2, 0.9)]


def divano_elle(posa="coricato"):
    """Divano a elle 2,4 x 1,8, profondo 0,9, trapuntato: schienali a sinistra e in alto."""
    c = Costruttore()
    ro, cu, sc = mat("divano"), mat("cuscino"), mat("divano_scuro")

    c.aggiungi(*lastra(_sposta(ELLE, [-0.03] * 6), 0.11, 0.37), ro)
    # schienali e braccioli
    c.aggiungi(*blocco(2.4, 0.24, 0.72, 0.07), ro, M=T((0, 0.78, 0.47)))
    c.aggiungi(*blocco(0.24, 1.66, 0.72, 0.07), ro, M=T((-1.08, -0.05, 0.47)))
    c.aggiungi(*blocco(0.22, 0.9, 0.46, 0.05), ro, M=T((1.09, 0.45, 0.36)))
    c.aggiungi(*cilindro(10, 0.12, None, 0.9), ro, M=T((1.08, 0.45, 0.58)) @ Rx(90))
    c.aggiungi(*blocco(0.9, 0.2, 0.46, 0.05), ro, M=T((-0.75, -0.80, 0.36)))
    c.aggiungi(*cilindro(10, 0.11, None, 0.9), ro, M=T((-0.75, -0.79, 0.57)) @ Ry(90))
    # sedute trapuntate: angolo, chaise longue, due posti
    for x0, y0, x1, y1 in ((-0.96, 0.02, -0.30, 0.66), (-0.96, -0.68, -0.30, 0.0),
                           (-0.28, 0.02, 0.34, 0.66), (0.36, 0.02, 0.97, 0.66)):
        cx, cy, sx, sy = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        c.aggiungi(*blocco(sx, sy, 0.17, 0.05), cu, M=T((cx, cy, 0.44)))
        # trapunta a rombi: due diagonali incrociate per parte e i bottoni
        dx, dy = sx * 0.36, sy * 0.36
        for a, b in (((-dx, 0), (0, dy)), ((0, dy), (dx, 0)), ((dx, 0), (0, -dy)), ((0, -dy), (-dx, 0))):
            c.aggiungi(*_riga((cx + a[0], cy + a[1]), (cx + b[0], cy + b[1]), 0.014, 0.529), sc, contorno=False)
        for a, b in ((-dx, 0), (dx, 0), (0, dy), (0, -dy)):
            c.aggiungi(*tornio([(0, 0.03), (0.02, 0.024), (0.028, 0)], 6), sc, M=T((cx + a, cy + b, 0.525)), contorno=False)
    # cuscini dello schienale
    for x in (-0.60, 0.03, 0.66):
        c.aggiungi(*blocco(0.60, 0.15, 0.36, 0.05), cu, M=T((x, 0.60, 0.66)) @ Rx(-12))
    c.aggiungi(*blocco(0.15, 0.62, 0.36, 0.05), cu, M=T((-0.90, -0.33, 0.66)) @ Ry(-12))
    c.aggiungi(*_riga((-1.08, 0.78), (1.12, 0.78), 0.014, 0.835), sc, contorno=False)
    c.aggiungi(*_riga((-1.08, 0.78), (-1.08, -0.8), 0.014, 0.835), sc, contorno=False)
    for x, y in ((-1.1, 0.8), (1.1, 0.8), (1.1, 0.1), (-1.1, -0.8), (-0.4, -0.8), (-0.4, 0.1)):
        c.aggiungi(*cilindro(6, 0.035, 0.05, 0.12), mat("noce"), M=T((x, y, 0.06)))
    # in piedi: dritto sul bracciolo corto, pianta 1,8 x 0,85
    return _posa_mobile(c, posa, Rz(90) @ Ry(-90))


def _riga(a, b, l, z):
    """Strisciolina piatta (cucitura, fuga) da a a b a quota z."""
    a, b = Vector((a[0], a[1])), Vector((b[0], b[1]))
    n = (b - a).normalized()
    n = Vector((-n.y, n.x)) * l / 2
    pp = [a - n, b - n, b + n, a + n]
    return piatto([(p.x, p.y) for p in pp], z)


PIANO = [(-0.75, -1.0), (0.75, -1.0), (0.75, -0.40), (0.70, -0.08), (0.55, 0.20), (0.38, 0.44), (0.28, 0.64),
         (0.16, 0.86), (-0.06, 0.98), (-0.40, 1.0), (-0.66, 0.92), (-0.75, 0.74)]


def pianoforte(posa="coricato"):
    """Pianoforte a coda 1,5 x 2: tastiera verso -Y, il coperchio di dietro tolto per il trasloco."""
    c = Costruttore()
    ne = materiale("nero", "nero", rough=0.28)
    ne2 = materiale("nero_chiaro", "#4A3E38", rough=0.35)
    otto, avo = mat("ottone", 0.35, 0.3), mat("avorio", 0.4)
    # cassa: bordo alto e fondo più basso, con dentro la tavola armonica
    dentro_ = _sposta(PIANO, [-0.07] * len(PIANO))
    n = len(PIANO)
    v = [(x, y, z) for z, p in ((0.46, PIANO), (0.80, PIANO), (0.80, dentro_), (0.62, dentro_)) for x, y in p]
    f = [list(reversed(range(n)))]
    for i in range(n):
        j = (i + 1) % n
        for a in (0, n, 2 * n):
            f.append([a + i, a + j, a + n + j, a + n + i])
    f.append(list(range(3 * n, 4 * n)))
    c.aggiungi(v, f, ne)
    # telaio di ghisa dorato e corde
    arpa = [(-0.62, -0.28), (0.60, -0.28), (0.60, -0.10), (0.46, 0.16), (0.29, 0.39), (0.19, 0.59), (0.09, 0.77),
            (-0.10, 0.86), (-0.38, 0.88), (-0.58, 0.82), (-0.62, 0.70)]
    c.aggiungi(*lastra(arpa, 0.63, 0.67), otto, contorno=False)
    c.aggiungi(*lastra([(-0.52, -0.16), (0.50, -0.16), (0.50, -0.10), (0.36, 0.14), (0.20, 0.36), (0.10, 0.56), (0.0, 0.70),
                        (-0.14, 0.77), (-0.38, 0.78), (-0.50, 0.73), (-0.52, 0.64)], 0.63, 0.675), mat("noce_scuro"), contorno=False)
    for i in range(9):
        x = -0.46 + 0.11 * i
        y1 = min(0.74, 0.74 - max(0, x + 0.12) * 1.45)
        c.aggiungi(*_riga((x, -0.15), (x - 0.05, y1), 0.014, 0.682), mat("avorio", 0.4), contorno=False)
    c.aggiungi(*scatola(0.05, 1.0, 0.03), otto, M=T((-0.24, 0.31, 0.695)) @ Rz(3), contorno=False)
    c.aggiungi(*scatola(0.05, 0.62, 0.03), otto, M=T((0.13, 0.13, 0.695)) @ Rz(3), contorno=False)
    # coperchio davanti (chiuso) con leggio, e la tastiera
    c.aggiungi(*blocco(1.5, 0.36, 0.05, 0.015), ne2, M=T((0, -0.52, 0.825)))
    c.aggiungi(*blocco(0.80, 0.05, 0.13, 0.015), ne, M=T((0, -0.40, 0.90)) @ Rx(-20))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.12, 0.34, 0.12, 0.02), ne, M=T((s * 0.69, -0.86, 0.80)))
    c.aggiungi(*scatola(1.26, 0.26, 0.05), avo, M=T((0, -0.86, 0.815)), contorno=False)
    c.aggiungi(*blocco(1.3, 0.05, 0.10, 0.015), ne, M=T((0, -1.0, 0.79)))
    for i in range(1, 14):
        x = -0.63 + 0.09 * i
        c.aggiungi(*scatola(0.010, 0.255, 0.004), mat("grigio"), M=T((x, -0.86, 0.842)), contorno=False)
        if i % 7 not in (0, 3):
            c.aggiungi(*scatola(0.05, 0.15, 0.03), ne, M=T((x, -0.805, 0.855)), contorno=False)
    # tre gambe con le rotelle, e la lira dei pedali
    for x, y in ((-0.6, -0.78), (0.6, -0.78), (-0.25, 0.72)):
        c.aggiungi(*cilindro(8, 0.045, 0.085, 0.32), ne, M=T((x, y, 0.30)))
        c.aggiungi(*cilindro(8, 0.05, None, 0.05), otto, M=T((x, y, 0.13)))
        c.aggiungi(*cilindro(10, 0.055, None, 0.05), otto, M=T((x, y, 0.055)) @ Ry(90))
    for x in (-0.05, 0.05):
        c.aggiungi(*scatola(0.02, 0.03, 0.3), otto, M=T((x, -0.55, 0.32)))
    c.aggiungi(*blocco(0.22, 0.14, 0.05, 0.01), ne, M=T((0, -0.57, 0.17)))
    # in piedi: sul fianco lungo e dritto, come fanno i traslocatori veri
    return _posa_mobile(c, posa, Rz(180) @ Ry(-90))


def _piega(p, gradi):
    """Piega un foglio lungo x attorno a x = 0 (le due metà si alzano di gradi/2 ciascuna)."""
    x, y, z = p
    th, m = rad(gradi) / 2, 0.28
    if th == 0:
        return p
    s, a = (1, x) if x >= 0 else (-1, -x)
    r = m / th
    if a <= m:
        fi = a / r
        X, Z = r * math.sin(fi), r * (1 - math.cos(fi))
    else:
        fi = th
        X, Z = r * math.sin(th) + (a - m) * math.cos(th), r * (1 - math.cos(th)) + (a - m) * math.sin(th)
    return (s * (X - z * math.sin(fi)), y, Z + z * math.cos(fi))


def materasso(posa="coricato"):
    """Materasso 2 x 1,4 a righe celesti e crema; si piega a 30 e 60 gradi, coricato o in piedi."""
    c = Costruttore()
    ce, cr, sc = mat("celeste"), mat("graniglia"), mat("celeste_scuro")
    n, s, h = 20, 0.24, 0.24
    # sezione (y, z) con gli spigoli smussati
    sez = [(-0.66, 0), (0.66, 0), (0.70, 0.04), (0.70, 0.20), (0.66, 0.24), (-0.66, 0.24), (-0.70, 0.20), (-0.70, 0.04)]
    k = len(sez)
    for i in range(n):
        x0, x1 = -1.0 + 0.1 * i, -0.9 + 0.1 * i
        v = [(x0, y, z) for y, z in sez] + [(x1, y, z) for y, z in sez]
        f = [[j, (j + 1) % k, (j + 1) % k + k, j + k] for j in range(k)]
        m = ce if (i // 2) % 2 == 0 else cr
        c.aggiungi(v, f, m)
        if i == 0:
            c.aggiungi([(x0, y, z) for y, z in sez], [list(reversed(range(k)))], m)
        if i == n - 1:
            c.aggiungi([(x1, y, z) for y, z in sez], [list(range(k))], m)
    _salda(c)
    # cordoncini lungo i bordi lunghi e bottoni della trapunta
    for y in (-0.68, 0.68):
        for z in (0.225, 0.015):
            c.aggiungi(*tubo([(-1.0 + 0.1 * i, y, z) for i in range(21)], 0.018, 4), sc, contorno=False)
    for x in (-0.7, -0.3, 0.3, 0.7):
        for y in (-0.36, 0.0, 0.36):
            for z, a in ((0.24, 0), (0.0, 180)):
                c.aggiungi(*tornio([(0, 0.045), (0.012, 0.036), (0.02, 0)], 8), sc, M=T((x, y, z)) @ Rx(a), contorno=False)
    # maniglie di stoffa sui fianchi
    for y in (-0.71, 0.71):
        for x in (-0.5, 0.5):
            c.aggiungi(*scatola(0.26, 0.02, 0.05), mat("senape"), M=T((x, y, 0.12)))
    g = 60 if "60" in posa else 30 if "30" in posa else 0
    c.v = [_piega(p, g) for p in c.v]
    c.contorna(SPESS)
    if posa.startswith("in_piedi"):
        c.trasforma(Rx(90))
    return centra(c)


def _salda(c, dist=1e-5):
    """Unisce i vertici coincidenti di un costruttore (così il contorno non segna le giunture)."""
    vn, mappa, nuovi = {}, [], []
    for p in c.v:
        k = tuple(round(x / dist / 10) for x in p)
        if k not in vn:
            vn[k] = len(nuovi)
            nuovi.append(p)
        mappa.append(vn[k])
    c.v = nuovi
    c.f = [[mappa[i] for i in fa] for fa in c.f]
    return c


CARDINE = Vector((0.0, 0.33, 0.56))       # cardine dell'anta con l'armadio coricato


def anta(gradi=0):
    """Anta a specchio dell'armadio, origine sul cardine (il lato lungo), chiusa verso -Y."""
    c = Costruttore()
    no, sp = mat("noce_chiaro"), materiale("specchio", "#CFE6EA", rough=0.12, metal=0.25)
    c.aggiungi(*blocco(1.66, 0.62, 0.05, 0.012), no, M=T((0, -0.32, 0.0)))
    c.aggiungi(*scatola(1.36, 0.44, 0.012), mat("noce_scuro"), M=T((0, -0.32, 0.025)), contorno=False)
    c.aggiungi(*scatola(1.30, 0.38, 0.014), sp, M=T((0, -0.32, 0.028)), contorno=False)
    lu = materiale("riflesso", "#F4FBFB", rough=0.3)
    for x, l in ((-0.30, 0.10), (-0.14, 0.04), (0.36, 0.07)):       # riflessi in diagonale
        c.aggiungi(*piatto([(x, -0.51), (x + l, -0.51), (x + l + 0.22, -0.13), (x + 0.22, -0.13)], 0.0365), lu, contorno=False)
    c.aggiungi(*ico(1, 0.035), mat("ottone", 0.35, 0.3), M=T((0, -0.585, 0.05)))
    for x in (-0.6, 0.6):
        c.aggiungi(*cilindro(6, 0.02, None, 0.12), mat("ottone", 0.35, 0.3), M=T((x, 0.0, 0.0)) @ Ry(90))
    return c.contorna(SPESS).trasforma(Rx(gradi * -1))


def armadio(posa="coricato", apertura=None):
    """Armadio 1,8 x 0,7 (profondo 0,56): coricato sulla schiena, con l'anta a specchio in alto.
    posa «aperto»: l'anta è ribaltata fuori dal lato lungo e si vedono le grucce."""
    if apertura is None:
        apertura = 165 if posa == "aperto" else 0
    c = Costruttore()
    no, sc = mat("noce"), mat("noce_scuro")
    # cassa aperta sopra: fondo e quattro fianchi (+X = la testa dell'armadio)
    c.aggiungi(*blocco(1.80, 0.70, 0.06, 0.01), no, M=T((0, 0, 0.06)))
    for y in (-0.33, 0.33):
        c.aggiungi(*blocco(1.72, 0.05, 0.50, 0.01), no, M=T((0, y, 0.29)))
    c.aggiungi(*blocco(0.08, 0.70, 0.52, 0.015), no, M=T((-0.86, 0, 0.29)))
    c.aggiungi(*blocco(0.05, 0.66, 0.50, 0.01), no, M=T((0.83, 0, 0.29)))
    c.aggiungi(*blocco(0.09, 0.70, 0.62, 0.03), mat("noce_chiaro"), M=T((0.88, 0, 0.32)))    # cornicione
    c.aggiungi(*scatola(1.62, 0.60, 0.02), sc, M=T((0, 0, 0.095)), contorno=False)
    # bastone con tre grucce e una camicia
    c.aggiungi(*cilindro(6, 0.018, None, 0.62), mat("ottone", 0.35, 0.3), M=T((0.62, 0, 0.35)) @ Rx(90), contorno=False)
    for y, col in ((-0.19, "senape"), (0.0, "celeste"), (0.19, "ottanio")):
        c.aggiungi(*blocco(0.62, 0.13, 0.12, 0.03), mat(col), M=T((0.24, y, 0.26)), contorno=False)
        c.aggiungi(*scatola(0.12, 0.02, 0.02), mat("ottone", 0.35, 0.3), M=T((0.58, y, 0.32)), contorno=False)
    for x in (-0.80, 0.70):
        for y in (-0.27, 0.27):
            c.aggiungi(*scatola(0.10, 0.08, 0.06), sc, M=T((x, y, 0.03)), contorno=False)
    c.contorna(SPESS)
    c.unisci(anta(apertura), M=T(CARDINE))
    if posa == "in_piedi":
        c.trasforma(Rz(90) @ Ry(-90))
        return centra(c)
    return c.appoggia(min(p[2] for p, _ in _vertici_non_contorno(c)))


def lampada(posa="coricato"):
    """Lampada da terra lunga 2: base, stelo d'ottone, paralume arancio."""
    c = Costruttore()
    ot = mat("ottone", 0.35, 0.3)
    c.aggiungi(*tornio([(0, 0.19), (0.03, 0.19), (0.06, 0.13), (0.09, 0.05), (0.10, 0.0)], 12), ot)
    for z0, z1 in ((0.08, 0.80), (0.80, 1.55)):
        c.aggiungi(*cilindro(8, 0.028, None, z1 - z0), ot, M=T((0, 0, (z0 + z1) / 2)))
    for z in (0.45, 0.80, 1.15):
        c.aggiungi(*tornio([(-0.05, 0), (-0.03, 0.045), (0.03, 0.045), (0.05, 0)], 8), ot, M=T((0, 0, z)))
    # paralume a spicchi alternati, con il bordo e la lampadina dentro
    n = 12
    v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in ((0.27, 1.55), (0.15, 1.96)) for k in range(n)]
    a, b = mat("arancio"), materiale("arancio_chiaro", "#F2A94E")
    for m, r in ((a, 0), (b, 1)):
        c.aggiungi(v, [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(n) if k % 2 == r], m)
    c.aggiungi(*piatto(cerchio(0.27, n), 1.56), mat("intonaco"), contorno=False)
    c.f[-1] = c.f[-1][::-1]
    c.aggiungi(*piatto(cerchio(0.15, n), 1.95), b, contorno=False)
    c.aggiungi(*tubo([(x, y, 1.55) for x, y in cerchio(0.27, n)] + [(0.27, 0, 1.55)], 0.016, 4), mat("mattone"), contorno=False)
    c.aggiungi(*ico(1, 0.07), mat("intonaco"), M=T((0, 0, 1.52)), contorno=False)
    c.aggiungi(*tornio([(1.95, 0.03), (1.98, 0.035), (2.0, 0)], 8), ot)
    c.contorna(SPESS)
    if posa == "coricato":
        c.trasforma(Rz(180) @ Ry(-90))
    return centra(c)


MOBILI = {"divano": divano, "divano-elle": divano_elle, "pianoforte": pianoforte,
          "materasso": materasso, "armadio": armadio, "lampada": lampada}
POSE_MOBILI = {
    "divano": ["coricato", "in_piedi"], "divano-elle": ["coricato", "in_piedi"], "pianoforte": ["coricato", "in_piedi"],
    "materasso": ["coricato", "piegato_30", "piegato_60", "in_piedi", "in_piedi_30", "in_piedi_60"],
    "armadio": ["coricato", "aperto", "in_piedi"], "lampada": ["coricato", "in_piedi"],
}


def sagoma(nome, posa="coricato"):
    """Poligoni di collisione (x, y), antiorari, uguali alla pianta del mobile in quella posa.
    Uno solo per tutti; il divano a elle e il materasso in piedi piegato ne hanno due, convessi."""
    if nome == "divano-elle" and posa == "coricato":
        return [[(-1.2, -0.9), (-0.3, -0.9), (-0.3, 0.9), (-1.2, 0.9)], [(-0.3, 0.0), (1.2, 0.0), (1.2, 0.9), (-0.3, 0.9)]]
    if nome == "pianoforte" and posa == "coricato":
        return [list(PIANO)]
    pp = [(p[0], p[1]) for p, _ in _vertici_non_contorno(MOBILI[nome](posa))]
    if posa.startswith("in_piedi_"):
        gruppi = [[p for p in pp if p[0] <= 0.02], [p for p in pp if p[0] >= -0.02]]
    else:
        gruppi = [pp]
    out = []
    for g in gruppi:
        g = [Vector(p) for p in g]
        h = [(g[i].x, g[i].y) for i in convex_hull_2d(g)]
        h = h if area(h) > 0 else h[::-1]
        # via i vertici quasi allineati: bastano pochi lati
        cambia = True
        while cambia and len(h) > 4:
            cambia = False
            for i in range(len(h)):
                a, b, d = h[i - 1], h[i], h[(i + 1) % len(h)]
                if abs(area([a, b, d])) < 0.004:
                    h.pop(i)
                    cambia = True
                    break
        out.append(h)
    return out


ALTEZZE = {"divano": (0.85, 2.2), "divano-elle": (0.83, 2.4), "pianoforte": (0.85, 1.5), "materasso": (0.24, 1.4),
           "armadio": (0.62, 1.8), "lampada": (0.4, 2.0)}
VERSO_OMBRA = (0.30, -0.20)               # di quanto si sposta l'ombra per ogni metro d'altezza


def ombra_di(poligoni, altezza, verso=VERSO_OMBRA):
    """Ombra a terra (piatta, oliva scuro semitrasparente) di uno o più prismi alti «altezza»."""
    sx, sy = verso[0] * altezza, verso[1] * altezza
    pezzi = []
    for p in poligoni:
        q = [(x + sx, y + sy) for x, y in p]
        pezzi += [p, q]
        for i in range(len(p)):
            j = (i + 1) % len(p)
            t = [p[i], p[j], q[j], q[i]]
            if abs(area(t)) > 1e-6:
                pezzi.append(t)
    c = Costruttore()
    for t in riempi(pezzi, lambda x, y: any(dentro((x, y), p) for p in pezzi)):
        c.aggiungi(*piatto(t, 0.004), materiale_ombra(), contorno=False)
    return _salda(c)


def ombra(nome, posa="coricato"):
    return ombra_di(sagoma(nome, posa), ALTEZZE[nome][1 if posa.startswith("in_piedi") else 0])


def materiale_ombra():
    m = materiale("ombra_oliva", "#3A4226", rough=1.0)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.45
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


# ---------------------------------------------------------------------------
# PERSONAGGI: Gino, Lungone e i vicini (un solo manichino con misure e accessori diversi)
# ---------------------------------------------------------------------------
# anca: altezza del bacino; gamba e braccio: lunghezza dei due segmenti; torso: profilo (z, raggio)
TIPI = {
    "gino": dict(anca=0.50, gamba=0.215, rg=0.125, passo=0.15, torso=[(-0.10, .24), (0.02, .35), (0.18, .40), (0.34, .38), (0.47, .30), (0.55, .15)],
                 piatto=0.86, sx=0.375, sz=0.40, braccio=0.27, rb=0.115, collo=0.55, testa=0.225, tz=0.74, tx=1.06,
                 pelle="pelle_g", tuta="ottanio", manica="ottanio", avamb="ottanio", mano="guanti", calz="ottanio", scarpe="noce_scuro"),
    "lungone": dict(anca=0.92, gamba=0.42, rg=0.085, passo=0.10, torso=[(-0.08, .15), (0.03, .18), (0.22, .185), (0.42, .22), (0.56, .20), (0.66, .10)],
                    piatto=0.82, sx=0.26, sz=0.53, braccio=0.35, rb=0.075, collo=0.66, testa=0.175, tz=0.87, tx=0.92,
                    pelle="pelle_l", tuta="ottanio", manica="ottanio", avamb="pelle_l", mano="pelle_l", calz="ottanio", scarpe="noce_scuro"),
    "pina": dict(anca=0.62, gamba=0.262, rg=0.075, passo=0.11, torso=[(-0.10, .24), (0.0, .27), (0.15, .25), (0.32, .29), (0.45, .24), (0.53, .11)],
                 piatto=0.88, sx=0.28, sz=0.40, braccio=0.26, rb=0.08, collo=0.52, testa=0.20, tz=0.70, tx=1.05,
                 pelle="pelle_g", tuta="celeste", manica="celeste", avamb="pelle_g", mano="pelle_g", calz="pelle_g", scarpe="senape"),
    "professore": dict(anca=0.80, gamba=0.355, rg=0.08, passo=0.10, torso=[(-0.10, .19), (0.02, .21), (0.22, .21), (0.42, .24), (0.54, .20), (0.62, .10)],
                       piatto=0.84, sx=0.27, sz=0.49, braccio=0.31, rb=0.08, collo=0.61, testa=0.185, tz=0.80, tx=0.95,
                       pelle="pelle_g", tuta="noce_chiaro", manica="noce_chiaro", avamb="noce_chiaro", mano="pelle_g", calz="oliva", scarpe="noce_scuro"),
    "bambino": dict(anca=0.40, gamba=0.165, rg=0.07, passo=0.09, torso=[(-0.06, .14), (0.02, .16), (0.12, .165), (0.24, .165), (0.32, .14), (0.38, .07)],
                    piatto=0.88, sx=0.185, sz=0.29, braccio=0.19, rb=0.06, collo=0.37, testa=0.20, tz=0.55, tx=1.0,
                    pelle="pelle_l", tuta="senape", manica="senape", avamb="pelle_l", mano="pelle_l", calz="ottanio", scarpe="bianco"),
}

# mani: spostamento dalla spalla in lunghezze di braccio (x verso l'esterno); piedi: (x in passi, y, z in gambe)
GIU = (0.22, 0.12, -0.92)
POSE = {
    "fermo": dict(),
    "tira": dict(lean=-24, bac=(-0.22, 0.86), mani=(-0.18, 0.92, -0.18), piedi=((1.5, 0.42, 0), (1.5, 0.10, 0)), testa=24, ciglia=18, bocca=0.6),
    "spinge": dict(lean=34, bac=(-0.10, 0.84), mani=(-0.10, 0.95, -0.02), piedi=((1.4, -0.85, 0.05), (1.4, -0.30, 0)), testa=62, ciglia=18, bocca=0.6),
    "cammina_1": dict(lean=6, piedi=((1, 0.55, 0.05), (1, -0.55, 0.12)), mani=((0.2, -0.55, -0.75), (0.2, 0.65, -0.65)), testa=30, bac=(0, 0.93)),
    "cammina_2": dict(lean=6, piedi=((1, 0.05, 0), (1, -0.05, 0.35)), mani=((0.25, -0.1, -0.9), (0.25, 0.2, -0.9)), testa=30, bac=(0, 0.99)),
    "cammina_3": dict(lean=6, piedi=((1, -0.55, 0.12), (1, 0.55, 0.05)), mani=((0.2, 0.65, -0.65), (0.2, -0.55, -0.75)), testa=30, bac=(0, 0.93)),
    "cammina_4": dict(lean=6, piedi=((1, -0.05, 0.35), (1, 0.05, 0)), mani=((0.25, 0.2, -0.9), (0.25, -0.1, -0.9)), testa=30, bac=(0, 0.99)),
    "incastrato": dict(disteso=True, mani=((0.75, -0.35, 0.45), (0.8, 0.30, 0.45)), piedi=((2.6, 0.30, 1.45), (2.2, 0.85, 1.15)), testa=6, ciglia=-22, bocca=1.0),
    "asciuga": dict(lean=-6, mani=((0.42, 0.10, -0.55), "fronte"), testa=36, ciglia=-14, bocca=0.7),
    "esulta": dict(lean=-8, mani=((0.50, 0.15, 0.90), (0.50, 0.15, 0.90)), piedi=((1.6, 0, 0), (1.9, 0.10, 0.35)), testa=34, ciglia=-10, bocca=1.0, bac=(0, 1.0)),
    "seduto": dict(seduto=True, lean=-6, mani=((0.10, 0.80, -0.62), (0.10, 0.80, -0.62)), testa=8, ciglia=-6, bocca=0.5),
    # vicini
    "curioso": dict(lean=30, bac=(-0.15, 0.95), mani=((0.55, 0.05, -0.55), (0.30, 0.50, -0.55)), testa=52, rollio=14, ciglia=-16, bocca=0.4),
    "indica": dict(lean=12, mani=((0.42, 0.0, -0.55), (0.12, 0.98, 0.02)), testa=46, ciglia=-10, bocca=0.8, dito=True),
    "arrabbiato": dict(lean=10, mani=((0.42, 0.0, -0.55), (0.40, 0.72, 0.50)), testa=46, ciglia=26, bocca=1.0),
}
POSE_TRASLOCATORI = ["tira", "spinge", "cammina_1", "cammina_2", "cammina_3", "cammina_4", "incastrato", "asciuga", "esulta", "seduto"]
POSE_VICINI = ["curioso", "indica", "arrabbiato"]


def _specchia(v, s):
    return Vector((v[0] * s, v[1], v[2]))


def personaggio(nome, posa):
    """Un personaggio in posa. Guarda verso +Y; la testa è tenuta un po' in su perché la faccia
    si legga anche dalla camera a 80 gradi."""
    t, p = TIPI[nome], POSE[posa]
    c = Costruttore()
    pelle, tuta, nero = mat(t["pelle"]), mat(t["tuta"]), mat("nero", 0.5)
    bianco = mat("bianco", 0.4)
    L, A = 2 * t["gamba"], 2 * t["braccio"]
    by, bz = p.get("bac", (0, 0.98))
    if p.get("disteso"):
        Mb = T((0, 0.10, t["torso"][2][1] * t["piatto"] + 0.02)) @ Rx(82)
    elif p.get("seduto"):
        Mb = T((0, 0, t["rg"] + 0.08)) @ Rx(-p["lean"])
    else:
        Mb = T((0, by * L, 0.06 + (t["anca"] - 0.06) * bz)) @ Rx(-p.get("lean", 0))
    Msq = Mb @ Sc(1, t["piatto"], 1)
    # --- busto: due fasce di colore (petto e calzoni) che sono la stessa tuta, più i dettagli
    tr = t["torso"]
    for i in range(len(tr) - 1):
        m = mat(t["calz"]) if i == 0 and nome in ("professore", "bambino") else tuta
        if nome == "bambino" and i == 2:
            m = mat("intonaco")
        c.aggiungi(*anello(tr[i][0], tr[i][1], tr[i + 1][0], tr[i + 1][1], 10, sotto=(i == 0), sopra=(i == len(tr) - 2)), m, M=Msq)
    c.aggiungi(*cilindro(8, t["testa"] * 0.45, None, 0.14), pelle, M=Mb @ T((0, 0, t["collo"])))
    # --- testa
    r = t["testa"]
    Mt = Mb @ T((0, 0.02, t["tz"])) @ Rx(p.get("testa", 20)) @ Ry(p.get("rollio", 0))
    c.aggiungi(*sfera(12, 8, r), pelle, M=Mt @ Sc(t["tx"], 1, 1.04))
    for s in (-1, 1):
        c.aggiungi(*ico(1, r * 0.24), pelle, M=Mt @ T((s * r * t["tx"], 0, -0.02)) @ Sc(0.6, 0.9, 1.2))
        # occhi grandi, che si leggano da lontano
        Mo = Mt @ T((s * r * 0.38, r * 0.86, r * 0.14))
        c.aggiungi(*sfera(8, 6, r * 0.26), bianco, M=Mo @ Sc(1, 0.6, 1.15), contorno=False)
        c.aggiungi(*sfera(6, 4, r * 0.13), nero, M=Mo @ T((-s * r * 0.04, r * 0.13, 0)) @ Sc(1, 0.5, 1.2), contorno=False)
        # sopracciglia: con la rabbia scendono verso il naso
        c.aggiungi(*scatola(r * 0.46, r * 0.14, r * 0.12), mat({"pina": "grigio", "professore": "bianco"}.get(nome, "noce_scuro")) if nome != "lungone" else nero,
                   M=Mt @ T((s * r * 0.40, r * 0.95, r * 0.50)) @ Ry(-s * p.get("ciglia", 0)), contorno=False)
    kn = {"gino": 0.30, "lungone": 0.27, "professore": 0.27}.get(nome, 0.20)
    c.aggiungi(*ico(1, r * kn), materiale("naso_" + t["pelle"], {"pelle_g": "#DD9A74", "pelle_l": "#75472E"}[t["pelle"]]), M=Mt @ T((0, r * 1.06, -r * 0.10)))
    b = p.get("bocca", 0.35)
    c.aggiungi(*sfera(8, 4, r * 0.24), materiale("bocca", "#5A2A24"), M=Mt @ T((0, r * 0.86, -r * 0.50)) @ Sc(1.1, 0.45, 0.25 + 0.6 * b), contorno=False)
    # --- gambe e scarpe
    for i, s in enumerate((-1, 1)):
        anca = Mb @ Vector((s * t["passo"], 0, -0.04))
        polo = Vector((s * 0.25, 1, 0.1))
        if p.get("seduto"):
            pie = anca + Vector((s * 0.05, t["gamba"] * 1.05, -t["gamba"] * 0.95))
            polo = Vector((s * 0.15, 0.6, 1))
        elif p.get("disteso"):
            q = p["piedi"][i]
            pie = Vector((s * q[0] * t["passo"], anca.y + q[1] * L * 0.55, anca.z + q[2] * L * 0.60))
            polo = Vector((s * 0.6, 0.4, 0.6))
        else:
            q = p.get("piedi", ((1, 0, 0), (1, 0, 0)))[i]
            pie = Vector((s * q[0] * t["passo"], q[1] * L, 0.07 + q[2] * L))
        gin, pie = ik(anca, pie, t["gamba"], t["gamba"], polo)
        rg = t["rg"]
        corti = nome == "bambino"
        c.aggiungi(*tubo([anca, gin], [rg * 1.05, rg], 8), mat(t["calz"]))
        c.aggiungi(*tubo([gin, pie], [rg, rg * 0.85], 8), pelle if corti else mat(t["calz"]))
        if p.get("disteso"):
            Ms = T(pie) @ Rx(65)
        else:
            Ms = T((pie.x, pie.y, max(pie.z, 0.07))) @ Rx(-20 if pie.y < -0.2 and not p.get("seduto") else 0)
        lun = 0.17 + rg * 1.1
        c.aggiungi(*blocco(rg * 1.7, lun, 0.13, 0.035), mat(t["scarpe"]), M=Ms @ T((s * 0.01, lun * 0.22, -0.005)))
    # --- braccia, mani e dito (che sporge solo quando indica)
    mani_f = []
    for i, s in enumerate((-1, 1)):
        spalla = Mb @ Vector((s * t["sx"], 0, t["sz"]))
        q = p.get("mani", GIU)
        q = q if isinstance(q[0], (int, float)) else q[i]
        if q == "fronte":
            mano = Mt @ Vector((s * r * 0.62, r * 0.85, r * 0.72))
            polo = Vector((s, 0.4, 0.1))
        else:
            mano = spalla + _specchia(q, s) * A
            polo = Vector((s, -0.3, -0.35))
        if posa in ("esulta",):
            polo = Vector((s, 0.2, -0.2))
        gom, mano = ik(spalla, mano, t["braccio"], t["braccio"], polo)
        rb = t["rb"]
        c.aggiungi(*ico(1, rb * 1.25), mat(t["manica"]), M=T(spalla))
        c.aggiungi(*tubo([spalla, gom], [rb * 1.1, rb], 8), mat(t["manica"]))
        c.aggiungi(*tubo([gom, mano], [rb * (1.0 if t["avamb"] == t["manica"] else 0.82), rb * 0.75], 8), mat(t["avamb"]))
        d = (mano - gom).normalized()
        Mm = T(mano + d * rb * 0.5) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4()
        c.aggiungi(*sfera(8, 6, rb * 1.12), mat(t["mano"]), M=Mm @ Sc(1, 1.1, 0.85))
        c.aggiungi(*ico(1, rb * 0.42), mat(t["mano"]), M=Mm @ T((-s * rb * 0.95, rb * 0.2, 0.0)))
        dl = 0.17 if (p.get("dito") and s == 1) else 0.02
        c.aggiungi(*blocco(rb * 0.55, 0.17, rb * 0.55, 0.012), mat(t["mano"]), M=Mm @ T((0, rb * 0.9 + dl / 2 * (1 if dl > 0.1 else -3), 0)) @ Sc(1, dl / 0.17, 1))
        mani_f.append((mano, Mm))
    # --- accessori
    _ACCESSORI[nome](c, t, p, posa, Mb, Msq, Mt, r, mani_f)
    c.contorna(0.016 if nome != "bambino" else 0.013)
    z = min(q[2] for q, _ in _vertici_non_contorno(c))
    if p.get("seduto"):
        return c          # l'origine è il piano della seduta: si appoggia sul divano
    return c.trasforma(T((0, 0, -z)))


def _toppa(c, Mb, t, col="senape"):
    """Bretelle e toppa della ditta sulla schiena, bottoni davanti: danno un verso alle spalle viste dall'alto."""
    y = t["torso"][3][1] * t["piatto"]
    z = t["torso"][3][0]
    for s in (-1, 1):
        x = t["sx"] * 0.45
        ys, zs = t["torso"][4][1] * t["piatto"], t["torso"][4][0]
        zt = t["torso"][5][0]
        pti = [(s * x, y * 0.93, z - 0.12), (s * x, y * 0.96, z), (s * x * 0.95, ys * 0.92, zs + 0.01), (s * x * 0.62, 0, zt + 0.02),
               (s * x * 0.95, -ys * 0.92, zs + 0.01), (s * x, -y * 0.96, z), (s * x, -y * 0.93, z - 0.12)]
        c.aggiungi(*tubo([Mb @ Vector(q) for q in pti], 0.028, 4, piatto=0.7), mat(col), contorno=False)
    c.aggiungi(*blocco(0.20, 0.03, 0.13, 0.008), mat("intonaco"), M=Mb @ T((0, -y * 1.0, z - 0.02)), contorno=False)


def _acc_gino(c, t, p, posa, Mb, Msq, Mt, r, mani):
    _toppa(c, Mb, t)
    se = mat("senape")
    # berretto basso e largo, calato sulle ventitré, con la fascia e il picciolo
    Mh = Mt @ T((0.02, -r * 0.18, r * 0.62)) @ Rx(18) @ Ry(8)
    c.aggiungi(*tornio([(-0.05, r * 0.90), (0.0, r * 0.98), (0.04, r * 1.32), (0.09, r * 1.22), (0.13, r * 0.70), (0.145, 0)], 12), se, M=Mh)
    c.aggiungi(*anello(-0.065, r * 0.93, -0.01, r * 1.0, 12, sotto=True, sopra=True), materiale("senape_scuro", "#A97A10"), M=Mh, contorno=False)
    c.aggiungi(*cilindro(6, 0.02, 0.012, 0.06), se, M=Mh @ T((0, 0, 0.165)))
    # guance rosse e basettoni
    for s in (-1, 1):
        c.aggiungi(*ico(1, r * 0.17), materiale("guance", "#DD8E6C"), M=Mt @ T((s * r * 0.66, r * 0.74, -r * 0.24)) @ Sc(1, 0.4, 0.8), contorno=False)


def _acc_lungone(c, t, p, posa, Mb, Msq, Mt, r, mani):
    _toppa(c, Mb, t)
    mt = mat("mattone")
    Mh = Mt @ T((0, -r * 0.16, r * 0.42)) @ Rx(14)
    c.aggiungi(*tornio([(0.0, r * 1.02), (0.07, r * 1.0), (0.14, r * 0.78), (0.19, r * 0.38), (0.205, 0)], 12), mt, M=Mh)
    c.aggiungi(*anello(-0.03, r * 1.06, 0.045, r * 1.12, 12, sotto=True, sopra=True), materiale("mattone_scuro", "#8E3523"), M=Mh)
    # baffoni: due manubri che escono dai lati del viso
    for s in (-1, 1):
        pti = [(0, r * 1.02, -r * 0.30), (s * r * 0.45, r * 1.02, -r * 0.42), (s * r * 0.95, r * 0.78, -r * 0.46), (s * r * 1.30, r * 0.62, -r * 0.12)]
        c.aggiungi(*tubo([Mt @ Vector(q) for q in pti], [r * 0.17, r * 0.20, r * 0.13, r * 0.04], 6), mat("nero", 0.5))


def _margherita(c, M, k=1.0):
    for i in range(6):
        c.aggiungi(*piatto(cerchio(0.020 * k, 6, 0.030 * k, 0), 0.0002 * i), mat("bianco"), M=M @ Rz(60 * i), contorno=False)
    c.aggiungi(*piatto(cerchio(0.018 * k, 6), 0.004), mat("senape"), M=M, contorno=False)


def _acc_pina(c, t, p, posa, Mb, Msq, Mt, r, mani):
    # gonna svasata, grembiule ottanio a margherite (inclinati quanto basta per vederli dall'alto)
    c.aggiungi(*anello(-0.36, 0.43, -0.02, 0.27, 12, sotto=True, sopra=True), mat("celeste"), M=Msq)
    gr = mat("ottanio")
    v, f = anello(-0.35, 0.437, -0.015, 0.282, 12)
    c.aggiungi(v, [fa for fa in f if sum(v[i][1] for i in fa) / 4 > 0.10], gr, M=Msq, contorno=False)
    c.aggiungi(*blocco(0.32, 0.05, 0.34, 0.02), gr, M=Msq @ T((0, 0.285, 0.17)) @ Rx(4))
    for x, z in ((-0.09, 0.27), (0.08, 0.17), (-0.07, 0.07)):
        _margherita(c, Msq @ T((x, 0.316 + (z - 0.17) * 0.07, z)) @ Rx(-86), 1.5)
    for a, q in ((-34, 0.30), (-10, 0.62), (12, 0.25), (34, 0.66)):
        ra = (0.437 + (0.282 - 0.437) * q) * 0.985
        _margherita(c, Msq @ Rz(a) @ T((0, ra, -0.35 + 0.335 * q)) @ Rx(-65), 1.9)
    ca = mat("grigio")
    c.aggiungi(*sfera(10, 6, r * 1.04), ca, M=Mt @ T((0, -r * 0.20, r * 0.22)) @ Sc(1.04, 0.95, 0.95))
    # bigodini: file di cilindretti senape e arancio dalla fronte alla nuca
    for j, (a, n, z) in enumerate(((52, 3, 0), (92, 3, 0), (135, 3, 0))):
        for i in range(n):
            x = (i - 1) * r * 0.62
            q = Vector((x, math.cos(rad(a)) * r * 1.05 - r * 0.10, math.sin(rad(a)) * r * 1.08 + r * 0.20 - abs(i - 1) * r * 0.20))
            c.aggiungi(*cilindro(8, r * 0.24, None, r * 0.56), mat("arancio" if (i + j) % 2 else "senape"), M=Mt @ T(q) @ Ry(90 + (i - 1) * 18))


def _acc_professore(c, t, p, posa, Mb, Msq, Mt, r, mani):
    bi, ne = mat("bianco"), mat("nero", 0.5)
    # capelli bianchi ai lati, testa pelata, occhiali tondi, papillon, pipa spenta
    for s in (-1, 1):
        for a, z, k in ((0.55, 0.10, 0.42), (0.15, 0.22, 0.40), (-0.35, 0.10, 0.46)):
            c.aggiungi(*ico(1, r * k), bi, M=Mt @ T((s * r * 0.86, r * (a - 0.35), r * z)))
        c.aggiungi(*tubo([Mt @ Vector((s * r * 0.40 + r * 0.33 * math.cos(q), r * 1.08, r * 0.14 + r * 0.33 * math.sin(q)))
                          for q in [2 * math.pi * k / 10 for k in range(11)]], r * 0.05, 4), ne, contorno=False)
        c.aggiungi(*cilindro(6, 0.035, 0.012, 0.07), mat("senape"), M=Msq @ T((s * 0.035, 0.235, 0.50)) @ Ry(90 * s))
    c.aggiungi(*ico(1, r * 0.46), bi, M=Mt @ T((0, -r * 0.80, r * 0.05)))
    c.aggiungi(*blocco(0.13, 0.03, 0.34, 0.01), mat("intonaco"), M=Msq @ T((0, 0.215, 0.33)) @ Rx(-6), contorno=False)
    c.aggiungi(*tubo([Mt @ Vector(q) for q in ((r * 0.25, r * 0.9, -r * 0.48), (r * 0.55, r * 1.45, -r * 0.62), (r * 0.62, r * 1.65, -r * 0.55))], 0.014, 5), ne)
    c.aggiungi(*tornio([(-0.045, 0), (-0.04, 0.035), (0.035, 0.042), (0.036, 0.0)], 8), mat("noce"), M=Mt @ T((r * 0.62, r * 1.75, -r * 0.40)))


def _acc_bambino(c, t, p, posa, Mb, Msq, Mt, r, mani):
    # ciuffo riccio e pallone arancio a spicchi crema (sotto il braccio, o a terra se si arrabbia)
    ca = mat("nero", 0.6)
    for x, y, z, k in ((0, -0.15, 0.55, 0.62), (-0.55, -0.1, 0.42, 0.46), (0.55, -0.1, 0.42, 0.46), (0, -0.7, 0.25, 0.55),
                       (-0.35, 0.42, 0.72, 0.34), (0.05, 0.50, 0.80, 0.34), (0.42, 0.40, 0.72, 0.32), (0, -0.05, 0.92, 0.42), (-0.6, -0.55, 0.1, 0.42), (0.6, -0.55, 0.1, 0.42)):
        c.aggiungi(*ico(1, r * k), ca, M=Mt @ T((x * r, y * r, z * r)))
    if posa == "arrabbiato":
        q = Vector((0.36, 0.20, 0.13))
    elif posa == "indica":
        q = Vector((-0.30, 0.05, 0.30))
    else:
        q = Vector((-0.34, 0.02, 0.30))
    v, f = sfera(12, 8, 0.135)
    for m, k in (("arancio", 0), ("intonaco", 1)):
        c.aggiungi(v, [fa for fa in f if int(((math.atan2(sum(v[i][1] for i in fa), sum(v[i][0] for i in fa)) / math.pi / 2) % 1.0) * 6) % 2 == k], mat(m), M=T(q) @ Rx(25), contorno=True)


_ACCESSORI = {"gino": _acc_gino, "lungone": _acc_lungone, "pina": _acc_pina, "professore": _acc_professore, "bambino": _acc_bambino}


def mano_aperta(guanto=True):
    """La mano aperta di Gino da mettere sul punto di presa: palmo in giù, dita verso +Y, polsino ottanio."""
    c = Costruttore()
    g = mat("guanti" if guanto else "pelle_l")
    c.aggiungi(*blocco(0.20, 0.19, 0.07, 0.025), g, M=T((0, 0, 0.045)))
    for x, y1, a in ((-0.082, 0.205, 14), (-0.028, 0.25, 4), (0.028, 0.245, -4), (0.082, 0.195, -14)):
        b = Vector((x, 0.08, 0.045))
        e = b + Rz(a) @ Vector((0, y1 - 0.06, 0.0))
        c.aggiungi(*tubo([b, (b + e) / 2 + Vector((0, 0, 0.012)), e], [0.031, 0.030, 0.026], 6), g)
    c.aggiungi(*tubo([(-0.07, -0.04, 0.045), (-0.14, 0.03, 0.05), (-0.165, 0.09, 0.045)], [0.036, 0.032, 0.026], 6), g)
    c.aggiungi(*tubo([(0, -0.09, 0.05), (0, -0.15, 0.055)], [0.085, 0.095], 8, piatto=0.6), g)
    c.aggiungi(*tubo([(0, -0.14, 0.06), (0, -0.24, 0.07)], [0.085, 0.095], 8, piatto=0.7), mat("ottanio"))
    for x in (-0.045, 0.0, 0.045):                       # cuciture del dorso
        c.aggiungi(*scatola(0.008, 0.09, 0.006), mat("senape"), M=T((x, 0.0, 0.082)), contorno=False)
    return c.contorna(0.012)


# ---------------------------------------------------------------------------
# SOPRAMMOBILI (0,3-0,5 m), interi e rotti
# ---------------------------------------------------------------------------
def _felce(c, z, raggio=0.24, n=9, cade=0.0, M=Matrix.Identity(4)):
    fe, fe2 = mat("felce"), materiale("felce_chiara", "#86B04C")
    for i in range(n):
        a = 360 / n * i
        r = raggio * (1.0 if i % 2 else 0.78)
        h = 0.12 if i % 2 else 0.20
        # foglia a losanga allungata, piegata in due, che ricade in punta
        v = [(0, 0.02, 0), (0.045, r * 0.55, h), (0, r, h * 0.45), (-0.045, r * 0.55, h), (0, r * 0.55, h + 0.02)]
        c.aggiungi(v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], fe if i % 2 else fe2, M=M @ T((0, 0, z)) @ Rz(a))


def vaso(rotto=False):
    c = Costruttore()
    ce, fa, te = mat("ceramica", 0.35), mat("graniglia"), mat("terra")
    if not rotto:
        c.aggiungi(*tornio([(0, 0.10), (0.05, 0.14), (0.16, 0.185), (0.25, 0.165), (0.29, 0.175), (0.32, 0.175)], 12), ce)
        c.aggiungi(*anello(0.13, 0.182, 0.19, 0.186, 12), fa, contorno=False)
        c.aggiungi(*piatto(cerchio(0.15, 12), 0.325), te, contorno=False)
        _felce(c, 0.31)
    else:
        # fondo rimasto in piedi, terra sparsa, cocci e la felce di lato
        c.aggiungi(*tornio([(0, 0.10), (0.05, 0.14), (0.09, 0.155), (0.091, 0.12), (0.07, 0.0)], 12), ce, M=T((0.05, -0.02, 0)))
        c.aggiungi(*tornio([(0.0, 0.24), (0.03, 0.17), (0.06, 0.07), (0.065, 0)], 9), te, M=T((-0.08, 0.06, 0)))
        rnd = random.Random(3)
        for i in range(8):
            a = 45 * i + rnd.uniform(-12, 12)
            d = rnd.uniform(0.22, 0.34)
            k = rnd.uniform(0.8, 1.3)
            c.aggiungi(*lastra([(-0.06 * k, -0.04), (0.05 * k, -0.05), (0.07, 0.03 * k), (-0.01, 0.07 * k)], 0.02, 0.045), ce if i % 3 else fa,
                       M=Rz(a) @ T((d, 0, 0.012)) @ Rx(rnd.uniform(-14, 14)) @ Rz(rnd.uniform(0, 360)))
        _felce(c, 0.0, 0.24, 9, M=T((-0.10, 0.08, 0.08)) @ Rx(-48) @ Rz(20))
    return c.contorna(0.014).appoggia(0)


def _ombrello(c, M, col, col2=None):
    """Ombrello chiuso lungo z: puntale, tela a pieghe, manico curvo."""
    m = mat(col)
    c.aggiungi(*tornio([(0, 0), (0.05, 0.010), (0.06, 0.02), (0.36, 0.052), (0.42, 0.045), (0.45, 0.012)], 8), m, M=M)
    c.aggiungi(*anello(0.30, 0.053, 0.325, 0.056, 8), mat("intonaco"), M=M, contorno=False)
    pti = [(0, 0, 0.44), (0, 0, 0.54), (0.02, 0, 0.585), (0.055, 0, 0.59), (0.075, 0, 0.555)]
    c.aggiungi(*tubo([M @ Vector(p) for p in pti], 0.016, 6), mat("noce"))


def ombrelliera(rotta=False):
    c = Costruttore()
    ot, ott = mat("ottone", 0.35, 0.3), mat("oliva")
    M0 = Matrix.Identity(4) if not rotta else T((0.02, 0, 0.15)) @ Rz(20) @ Rx(-90) @ T((0, 0, -0.18))
    c.aggiungi(*tornio([(0, 0.13), (0.02, 0.14), (0.34, 0.155), (0.36, 0.165), (0.38, 0.165), (0.38, 0.135), (0.06, 0.12), (0.055, 0)], 10), ott, M=M0)
    for z in (0.06, 0.30):
        c.aggiungi(*anello(z, 0.148 + z * 0.03, z + 0.035, 0.150 + z * 0.03, 10), ot, M=M0, contorno=False)
    if not rotta:
        for a, col in ((0, "senape"), (120, "ottanio"), (240, "arancio")):
            _ombrello(c, Rz(a) @ T((0.05, 0, 0.07)) @ Ry(9) @ Rz(-a + 90 * (a == 120)), col)
    else:
        for x, y, a, col in ((0.12, 0.10, -35, "senape"), (-0.22, -0.10, 60, "ottanio"), (0.0, -0.26, 95, "arancio")):
            _ombrello(c, T((x, y, 0.055)) @ Rz(a) @ Rx(-90) @ Rz(90), col)
    c.contorna(0.014)
    return c.appoggia(min(p[2] for p, _ in _vertici_non_contorno(c)))


def bottiglie(rotte=False):
    """Cassettina con quattro bottiglie del latte; rotte: latte per terra, vetri e tappi."""
    c = Costruttore()
    ve, la, ta = materiale("vetro", "#D5E6E4", rough=0.15), mat("bianco", 0.4), mat("ottanio")
    prof = [(0, 0.055), (0.17, 0.058), (0.22, 0.032), (0.27, 0.030), (0.28, 0.036), (0.29, 0.036)]

    def bott(M):
        c.aggiungi(*tornio(prof[:3], 8), la, M=M)
        c.aggiungi(*tornio(prof[2:5], 8), ve, M=M)
        c.aggiungi(*cilindro(8, 0.040, 0.034, 0.03), ta, M=M @ T((0, 0, 0.29)))

    legno = mat("noce_chiaro")
    if not rotte:
        for x in (-0.075, 0.075):
            for y in (-0.075, 0.075):
                bott(T((x, y, 0.03)))
        c.aggiungi(*scatola(0.34, 0.34, 0.03), legno, M=T((0, 0, 0.015)))
        for s in (-1, 1):
            for z in (0.06, 0.13):
                c.aggiungi(*scatola(0.36, 0.02, 0.045), legno, M=T((0, s * 0.165, z)))
                c.aggiungi(*scatola(0.02, 0.36, 0.045), legno, M=T((s * 0.165, 0, z)))
    else:
        rnd = random.Random(7)
        pozza = [((0.30 + 0.07 * math.sin(3 * a) + rnd.uniform(-0.03, 0.03)) * math.cos(a), (0.26 + 0.05 * math.sin(2 * a + 1)) * math.sin(a))
                 for a in [2 * math.pi * k / 18 for k in range(18)]]
        c.aggiungi(*lastra(pozza, 0.0, 0.012), la)
        bott(T((-0.16, 0.05, 0.065)) @ Rz(30) @ Rx(-90) @ T((0, 0, -0.14)))
        for x, y, a in ((0.05, 0.02, 0), (0.18, -0.10, 40)):      # due fondi rotti a punte
            n = 8
            v = [(0.058 * math.cos(2 * math.pi * k / n), 0.058 * math.sin(2 * math.pi * k / n), 0) for k in range(n)]
            v += [(0.058 * math.cos(2 * math.pi * k / n), 0.058 * math.sin(2 * math.pi * k / n), 0.06 if k % 2 else 0.13) for k in range(n)]
            c.aggiungi(v, [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(n)] + [list(range(n))], ve, M=T((x, y, 0.018)) @ Rz(a), contorno=False)
        for i in range(6):
            a, d = 60 * i + 20, rnd.uniform(0.18, 0.30)
            c.aggiungi(*lastra([(-0.03, -0.02), (0.035, -0.01), (0.0, 0.05)], 0.012, 0.024), ve, M=Rz(a) @ T((d, 0, 0.013)) @ Rz(a * 3))
        c.aggiungi(*cilindro(8, 0.040, 0.034, 0.03), ta, M=T((0.24, 0.14, 0.03)))
        c.aggiungi(*cilindro(8, 0.040, 0.034, 0.03), ta, M=T((-0.02, -0.20, 0.03)))
    return c.contorna(0.012).appoggia(0)


def airone(rotto=False):
    """Statuetta di airone: corpo, collo a esse, becco lungo, zampe sul piedistallo."""
    c = Costruttore()
    bi, ce, ar, ba = mat("intonaco", 0.4), mat("celeste", 0.4), mat("arancio", 0.4), mat("ottanio", 0.4)
    c.aggiungi(*tornio([(0, 0.13), (0.03, 0.13), (0.05, 0.10), (0.05, 0)], 10), ba)
    for x in (-0.03, 0.03):
        c.aggiungi(*tubo([(x, 0, 0.04), (x, -0.01, 0.13), (x, 0, 0.20 if not rotto else 0.15)], 0.012, 5), ar)
    M = Matrix.Identity(4) if not rotto else T((-0.17, 0.03, 0.075)) @ Rz(40) @ Ry(80) @ T((0, 0, -0.26))
    c.aggiungi(*sfera(10, 6, 1), bi, M=M @ T((0, -0.03, 0.26)) @ Rx(-20) @ Sc(0.085, 0.15, 0.08))
    for s in (-1, 1):
        c.aggiungi(*sfera(8, 4, 1), ce, M=M @ T((s * 0.065, -0.05, 0.27)) @ Rx(-22) @ Sc(0.035, 0.15, 0.065))
    c.aggiungi(*cilindro(4, 0.03, 0.005, 0.12), ce, M=M @ T((0, -0.21, 0.23)) @ Rx(105))
    c.aggiungi(*tubo([M @ Vector(p) for p in ((0, 0.08, 0.29), (0, 0.15, 0.34), (0, 0.13, 0.40))], [0.045, 0.034, 0.028], 6), bi)
    N = M if not rotto else T((0.20, 0.02, 0.05)) @ Rz(-60) @ Rx(-80) @ T((0, -0.1, -0.45))
    c.aggiungi(*tubo([N @ Vector(p) for p in ((0, 0.13, 0.40), (0, 0.09, 0.45), (0, 0.11, 0.50))], [0.028, 0.026, 0.026], 6), bi)
    c.aggiungi(*sfera(8, 6, 0.045), bi, M=N @ T((0, 0.12, 0.52)) @ Sc(0.9, 1.25, 0.9))
    c.aggiungi(*cilindro(6, 0.022, 0.003, 0.19), ar, M=N @ T((0, 0.25, 0.51)) @ Rx(-95))
    c.aggiungi(*tubo([N @ Vector(p) for p in ((0, 0.12, 0.555), (0, 0.04, 0.565), (0, -0.03, 0.545))], [0.016, 0.014, 0.004], 5), mat("nero"))
    for s in (-1, 1):
        c.aggiungi(*ico(1, 0.010), mat("nero"), M=N @ T((s * 0.036, 0.14, 0.53)), contorno=False)
    if rotto:
        for x, y, a in ((0.05, -0.15, 0), (-0.05, 0.19, 70), (0.22, -0.13, 130), (-0.24, -0.12, 200)):
            c.aggiungi(*lastra([(-0.03, -0.02), (0.035, -0.01), (0.0, 0.045)], 0.016, 0.032), bi if a % 20 else ce, M=T((x, y, 0.0)) @ Rz(a))
    return c.contorna(0.013).appoggia(0)


def triciclo(rotto=False):
    """Triciclo da bambino, davanti verso +Y; rotto: ribaltato con una ruota staccata."""
    c = Costruttore()
    te, se, go, ma = mat("celeste_scuro", 0.4), mat("senape", 0.4), mat("nero", 0.8), mat("intonaco")

    def ruota(M, r):
        c.aggiungi(*cilindro(12, r, None, 0.045), go, M=M @ Ry(90))
        c.aggiungi(*cilindro(8, r * 0.55, None, 0.055), se, M=M @ Ry(90), contorno=False)
        c.aggiungi(*cilindro(6, r * 0.2, None, 0.07), go, M=M @ Ry(90), contorno=False)

    M = Matrix.Identity(4) if not rotto else T((0, 0, 0.17)) @ Rz(25) @ Ry(97)
    ruota(M @ T((0, 0.16, 0.10)), 0.10)
    ruota(M @ T((-0.13, -0.15, 0.07)), 0.07)
    ruota(M @ T((0.13, -0.15, 0.07)) if not rotto else T((0.24, 0.20, 0.024)) @ Ry(90), 0.07)
    for a, b, r in (((-0.13, -0.15, 0.07), (0.13, -0.15, 0.07), 0.015), ((0, -0.15, 0.09), (0, 0.10, 0.20), 0.024),
                    ((0, 0.16, 0.10), (0, 0.09, 0.34), 0.020), ((-0.03, 0.16, 0.10), (-0.03, 0.12, 0.22), 0.012), ((0.03, 0.16, 0.10), (0.03, 0.12, 0.22), 0.012)):
        c.aggiungi(*asta(M @ Vector(a), M @ Vector(b), r), te)
    c.aggiungi(*asta(M @ Vector((-0.13, 0.08, 0.34)), M @ Vector((0.13, 0.08, 0.34)), 0.016), te)
    for s in (-1, 1):
        c.aggiungi(*asta(M @ Vector((s * 0.10, 0.08, 0.34)), M @ Vector((s * 0.17, 0.08, 0.34)), 0.024), mat("arancio"))
        c.aggiungi(*scatola(0.05, 0.04, 0.02), ma, M=M @ T((s * 0.06, 0.16 + s * 0.05, 0.10)))
    c.aggiungi(*blocco(0.15, 0.16, 0.045, 0.02), se, M=M @ T((0, -0.09, 0.19)))
    c.contorna(0.013)
    return c.appoggia(min(p[2] for p, _ in _vertici_non_contorno(c)))


def quadretto(storto=False):
    """Quadretto con un faro dipinto. Sta appoggiato in pianta, sul bordo del muro, perché si legga
    dall'alto; storto: ruotato di 24 gradi e col vetro incrinato."""
    c = Costruttore()
    for x, y, sx, sy in ((0, 0.16, 0.44, 0.05), (0, -0.16, 0.44, 0.05), (-0.195, 0, 0.05, 0.30), (0.195, 0, 0.05, 0.30)):
        c.aggiungi(*blocco(sx, sy, 0.05, 0.012), mat("ottone", 0.4, 0.2), M=T((x, y, 0.03)))
    c.aggiungi(*scatola(0.36, 0.29, 0.02), mat("celeste"), M=T((0, 0, 0.02)), contorno=False)
    z = 0.032
    c.aggiungi(*piatto([(-0.17, -0.135), (0.17, -0.135), (0.17, -0.05), (0.03, -0.03), (-0.17, -0.07)], z), mat("ottanio"), contorno=False)
    c.aggiungi(*piatto([(0.03, -0.06), (0.11, -0.06), (0.095, 0.07), (0.045, 0.07)], z + 0.002), mat("intonaco"), contorno=False)
    c.aggiungi(*piatto([(0.038, -0.01), (0.102, -0.01), (0.098, 0.025), (0.042, 0.025)], z + 0.004), mat("mattone"), contorno=False)
    c.aggiungi(*piatto([(0.035, 0.07), (0.105, 0.07), (0.07, 0.11)], z + 0.004), mat("mattone"), contorno=False)
    c.aggiungi(*piatto(cerchio(0.032, 8, -0.09, 0.07), z + 0.002), mat("senape"), contorno=False)
    # incrinature: ci sono sempre, sotto il dipinto quando il quadretto è sano (così la topologia non cambia)
    zi = 0.040 if storto else 0.005
    for a, b in (((-0.02, 0.0), (0.13, 0.13)), ((-0.02, 0.0), (-0.16, 0.11)), ((-0.02, 0.0), (-0.10, -0.13)), ((-0.02, 0.0), (0.16, -0.09)), ((0.06, 0.07), (0.17, 0.03))):
        c.aggiungi(*_riga(a, b, 0.010, zi), mat("bianco"), contorno=False)
    c.contorna(0.013)
    return c.trasforma(Rz(24)) if storto else c


SOPRAMMOBILI = {"vaso": vaso, "ombrelliera": ombrelliera, "bottiglie": bottiglie, "airone": airone,
                "triciclo": triciclo, "quadretto": quadretto}


# ---------------------------------------------------------------------------
# IL GATTO rosso (lungo 0,6)
# ---------------------------------------------------------------------------
POSE_GATTO = ["dorme", "si_stira"] + ["cammina_%d" % i for i in range(1, 7)]


def gatto(posa="dorme"):
    c = Costruttore()
    ro, sc, cr = mat("gatto"), materiale("gatto_scuro", "#AE5519"), mat("graniglia")
    ne = mat("nero")
    if posa == "dorme":
        # ciambella: la spina gira in tondo e la coda chiude il cerchio
        spina = [(0.135 * math.cos(rad(a)), 0.125 * math.sin(rad(a)), 0.085) for a in (-150, -105, -60, -15, 30, 72, 105)]
        raggi = [0.06, 0.10, 0.108, 0.105, 0.10, 0.085, 0.05]
        testa, giro, tilt, k_occhi = Vector((-0.08, 0.13, 0.11)), 150, 24, 0.0
        coda = [(-0.10, -0.12, 0.05), (-0.19, -0.06, 0.05), (-0.225, 0.04, 0.045), (-0.17, 0.12, 0.04), (-0.10, 0.20, 0.04)]
        zampe = [((0.0, 0.06, 0.07), (-0.06, 0.045, 0.04)), ((0.05, 0.05, 0.07), (0.0, 0.01, 0.04)),
                 ((-0.04, -0.07, 0.07), (-0.09, -0.02, 0.04)), ((0.03, -0.06, 0.07), (-0.03, -0.03, 0.04))]
    elif posa == "si_stira":
        # davanti giù, sedere in su, zampe anteriori allungate
        spina = [(0, -0.23, 0.24), (0, -0.17, 0.26), (0, -0.09, 0.24), (0, 0.0, 0.18), (0, 0.08, 0.13), (0, 0.15, 0.11), (0, 0.19, 0.12)]
        raggi = [0.05, 0.085, 0.085, 0.08, 0.08, 0.07, 0.045]
        testa, giro, tilt, k_occhi = Vector((0, 0.25, 0.17)), 0, 40, 0.35
        coda = [(0, -0.24, 0.25), (0.02, -0.30, 0.33), (0.05, -0.33, 0.42), (0.03, -0.36, 0.50), (-0.03, -0.40, 0.54)]
        zampe = [((-0.05, 0.12, 0.09), (-0.075, 0.36, 0.025)), ((0.05, 0.12, 0.09), (0.075, 0.36, 0.025)),
                 ((-0.055, -0.18, 0.20), (-0.07, -0.20, 0.025)), ((0.055, -0.18, 0.20), (0.07, -0.20, 0.025))]
    else:
        f = (int(posa[-1]) - 1) / 6 * 2 * math.pi
        on = math.sin(f) * 0.018
        su = 0.012 * abs(math.sin(f))
        spina = [(-on, -0.22, 0.20 + su), (-on, -0.17, 0.21 + su), (0, -0.09, 0.215 + su), (on, 0.0, 0.21 + su), (on, 0.08, 0.21 + su), (0, 0.15, 0.215 + su), (0, 0.19, 0.23 + su)]
        raggi = [0.045, 0.08, 0.085, 0.085, 0.082, 0.07, 0.045]
        testa, giro, tilt, k_occhi = Vector((0, 0.255, 0.27 + su)), 0, 34, 1.0
        coda = [(-on, -0.23, 0.21), (-2 * on, -0.30, 0.27), (-3 * on, -0.36, 0.34), (-1 * on, -0.40, 0.42), (3 * on, -0.41, 0.49)]
        zampe = []
        for i, (x, y) in enumerate(((-0.055, 0.12), (0.055, 0.12), (-0.055, -0.16), (0.055, -0.16))):
            q = f + (0, math.pi, math.pi * 1.5, math.pi * 0.5)[i]
            zampe.append(((x, y, 0.17), (x * 1.15, y + 0.085 * math.cos(q), 0.025 + 0.05 * max(0, math.sin(q)))))
    # corpo a fasce tigrate: più anelli interpolati lungo la spina, colori alternati
    pts, rr = [], []
    for i in range(len(spina) - 1):
        a, b = Vector(spina[i]), Vector(spina[i + 1])
        for t_ in (0.0, 0.62):
            pts.append(a.lerp(b, t_))
            rr.append(raggi[i] + (raggi[i + 1] - raggi[i]) * t_)
    pts.append(Vector(spina[-1]))
    rr.append(raggi[-1])
    v, f_ = tubo(pts, rr, 8)
    n = len(pts) - 1
    c.aggiungi(v, f_, ro)
    c.mats.append(sc)
    c.m = [1 if i < n * 8 and (i // 8) % 2 == 1 else 0 for i in range(len(f_))]
    v, f_ = tubo(coda, [0.030, 0.028, 0.028, 0.026, 0.018], 6)
    c.aggiungi(v, f_[:18], ro)
    c.aggiungi(v, f_[18:], sc)
    for a, b in zampe:
        a, b = Vector(a), Vector(b)
        c.aggiungi(*tubo([a, a.lerp(b, 0.55) + Vector((0, -0.012, 0)), b], [0.036, 0.028, 0.024], 6), ro)
        c.aggiungi(*sfera(6, 4, 0.030), cr, M=T(b + Vector((0, 0.012, 0))) @ Sc(1, 1.25, 0.75))
    # testa: orecchie a punta, muso crema, occhi (chiusi quando dorme)
    Mt = T(testa) @ Rz(giro) @ Rx(tilt)
    c.aggiungi(*sfera(10, 7, 0.088), ro, M=Mt @ Sc(1.08, 0.95, 0.92))
    for s in (-1, 1):
        c.aggiungi(*cilindro(4, 0.040, 0.004, 0.075), ro, M=Mt @ T((s * 0.055, -0.005, 0.088)) @ Ry(s * 16) @ Rz(45) @ Sc(1, 0.7, 1))
        c.aggiungi(*ico(1, 0.030), cr, M=Mt @ T((s * 0.021, 0.074, -0.024)), contorno=False)
        ap = max(k_occhi, 0.12)
        c.aggiungi(*sfera(6, 4, 0.017), ne, M=Mt @ T((s * 0.036, 0.076, 0.014)) @ Sc(1.25 if ap < 0.5 else 0.9, 0.5, ap * 1.2), contorno=False)
        c.aggiungi(*scatola(0.012, 0.05, 0.010), sc, M=Mt @ T((s * 0.024, 0.030, 0.078)) @ Rx(-18), contorno=False)
    c.aggiungi(*ico(1, 0.012), mat("mattone"), M=Mt @ T((0, 0.096, -0.010)), contorno=False)
    c.contorna(0.012)
    return c.appoggia(min(p[2] for p, _ in _vertici_non_contorno(c)))


# ---------------------------------------------------------------------------
# PEZZI PIATTI E SEGNI: zerbini, tappeto, porta, graffi, polvere, tacca
# ---------------------------------------------------------------------------
COLORI_ZERBINI = ("senape", "ottanio", "mattone", "oliva")


def zerbino(colore="senape"):
    c = Costruttore()
    c.aggiungi(*blocco(0.72, 0.44, 0.035, 0.012), mat(colore, 0.95), M=T((0, 0, 0.018)))
    cr = mat("graniglia", 0.95)
    for x, y, sx, sy in ((0, 0.17, 0.62, 0.02), (0, -0.17, 0.62, 0.02), (-0.30, 0, 0.02, 0.34), (0.30, 0, 0.02, 0.34)):
        c.aggiungi(*scatola(sx, sy, 0.006), cr, M=T((x, y, 0.036)), contorno=False)
    if colore in ("senape", "mattone"):                         # rombo
        for x in (-0.13, 0.0, 0.13):
            c.aggiungi(*piatto([(x - 0.05, 0), (x, -0.08), (x + 0.05, 0), (x, 0.08)], 0.039), cr, contorno=False)
    else:                                                         # onde di righe
        for y in (-0.07, 0.0, 0.07):
            c.aggiungi(*scatola(0.44, 0.025, 0.006), cr, M=T((0, y, 0.036)), contorno=False)
    return c.contorna(0.012).appoggia(0)


def tappeto():
    """Passatoia a rombi 1,1 x 2 che frena il mobile."""
    c = Costruttore()
    c.aggiungi(*blocco(1.10, 1.90, 0.03, 0.01), mat("ottanio", 0.95), M=T((0, 0, 0.015)))
    z = 0.031
    for s in (-1, 1):
        c.aggiungi(*scatola(0.03, 1.76, 0.004), mat("senape", 0.95), M=T((s * 0.48, 0, z)), contorno=False)
        c.aggiungi(*scatola(0.99, 0.03, 0.004), mat("senape", 0.95), M=T((0, s * 0.88, z)), contorno=False)
        for i in range(14):                                       # frange
            c.aggiungi(*scatola(0.03, 0.08, 0.012), mat("graniglia", 0.95), M=T((-0.50 + i * 0.077, s * 0.985, 0.006)), contorno=False)
    for i in range(4):
        y = -0.63 + 0.42 * i
        for k, col in ((1.0, "graniglia"), (0.72, "arancio"), (0.36, "ottanio")):
            c.aggiungi(*piatto([(-0.36 * k, y), (0, y - 0.20 * k), (0.36 * k, y), (0, y + 0.20 * k)], z + 0.003 + 0.002 * (1.0 - k) * 5), mat(col, 0.95), contorno=False)
    return c.contorna(0.013).appoggia(0)


LARGO_PORTA = 0.96


def porta():
    """Anta di casa color noce, tagliata a un metro: origine sul cardine, chiusa verso +X."""
    c = Costruttore()
    no, sc, ot = mat("noce"), mat("noce_scuro"), mat("ottone", 0.35, 0.3)
    c.aggiungi(*blocco(LARGO_PORTA, 0.07, 1.0, 0.01), no, M=T((LARGO_PORTA / 2, 0, 0.5)))
    c.aggiungi(*scatola(LARGO_PORTA - 0.03, 0.035, 0.01), mat("noce_chiaro"), M=T((LARGO_PORTA / 2, 0, 1.0)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*scatola(0.66, 0.015, 0.34), sc, M=T((LARGO_PORTA / 2, s * 0.036, 0.30)), contorno=False)
        c.aggiungi(*blocco(0.24, 0.02, 0.10, 0.006), ot, M=T((LARGO_PORTA / 2, s * 0.045, 0.80)), contorno=False)      # targhetta
        c.aggiungi(*scatola(0.17, 0.022, 0.018), sc, M=T((LARGO_PORTA / 2, s * 0.046, 0.81)), contorno=False)
        c.aggiungi(*ico(1, 0.045), ot, M=T((LARGO_PORTA - 0.09, s * 0.075, 0.62)))
    c.aggiungi(*cilindro(8, 0.045, None, 1.0), sc, M=T((0, 0, 0.5)))
    return c.contorna(0.014)


def stipiti(c, M):
    """I due montanti e la soglia di una porta larga LARGO_PORTA, messi in un'apertura del muro."""
    for x in (-0.05, LARGO_PORTA + 0.05):
        c.aggiungi(*blocco(0.12, 0.20, 1.03, 0.01), mat("noce_scuro"), M=M @ T((x, 0, 0.515)))
    c.aggiungi(*scatola(LARGO_PORTA, 0.18, 0.012), mat("noce_chiaro"), M=M @ T((LARGO_PORTA / 2, 0, 0.006)), contorno=False)


def graffio(tipo=0):
    """Segno chiaro d'intonaco graffiato: strisce spezzate, piatte. Lungo x, da mettere sul bordo del muro o a terra."""
    c = Costruttore()
    rnd = random.Random(11 + tipo)
    for y, l, x0 in ((-0.05, 0.42, 0.02), (0.0, 0.62, -0.05), (0.045, 0.34, 0.06)):
        x, k = x0 - l / 2, 0.012
        while x < x0 + l / 2:
            p = rnd.uniform(0.10, 0.22)
            c.aggiungi(*piatto([(x, y - 0.004), (x + p * 0.5, y - k), (x + p, y - 0.003), (x + p * 0.5, y + k)], 0.004), mat("bianco"), contorno=False)
            x += p + rnd.uniform(0.0, 0.03)
    for i in range(7):                                            # schegge cadute
        x, y = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.16, -0.08)
        s = rnd.uniform(0.012, 0.024)
        c.aggiungi(*ico(0, s), mat("intonaco"), M=T((x, y, s * 0.6)), contorno=False)
    return c


def polvere(fase=1):
    """Nuvoletta d'intonaco in tre fasi: sbuffo, nuvola, si disperde."""
    c = Costruttore()
    rnd = random.Random(5)
    m1, m2 = materiale("polvere", "#FBF6E9", rough=1.0), materiale("polvere_2", "#E2D8C0", rough=1.0)
    ap, gr = {1: (0.09, 0.8), 2: (0.17, 1.0), 3: (0.27, 0.55)}[fase]
    for i in range(8):
        a, r = rad(45 * i + rnd.uniform(-15, 15)), rnd.uniform(0.7, 1.2)
        s = rnd.uniform(0.07, 0.105) * gr
        c.aggiungi(*ico(1, s), m1 if i % 3 else m2, M=T((ap * r * math.cos(a), ap * r * math.sin(a), 0.10 + 0.04 * (i % 3) * fase)))
    c.aggiungi(*ico(1, 0.12 * (gr if fase < 3 else 0.25)), m1, M=T((0, 0, 0.13)))
    c.contorna(0.010)
    return c.appoggia(min(p[2] for p, _ in _vertici_non_contorno(c)))


COLORI_TACCA = {"rossa": "#C8402F", "gialla": "#E0A92A", "verde": "#6FA544"}


def tacca(colore="gialla", largo=1.0):
    """Tacca del passaggio: due freccette a terra che dicono se il mobile ci passa."""
    c = Costruttore()
    m = materiale("tacca_" + colore, COLORI_TACCA[colore], rough=0.6)
    for s in (-1, 1):
        x = s * largo / 2
        p = [(x, -0.15), (x, 0.15), (x - s * 0.17, 0.0)]
        c.aggiungi(*lastra(p if area(p) > 0 else p[::-1], 0.004, 0.03), m)
    return c.contorna(0.014).appoggia(0)


# ---------------------------------------------------------------------------
# PIANEROTTOLI: moduli su griglia da un metro, muri tagliati ad altezza 1
# ---------------------------------------------------------------------------
ALTO_MURO = 1.0
STILI = {
    # parete, zoccolo, bordo, massa del muro tagliato, pavimento
    "condominio": ("pistacchio", "oliva", "intonaco", "massa", "graniglia"),
    "ringhiera": ("#E3C58F", "mattone", "intonaco", "#8A5A40", "esagoni"),
    "torre": ("pietra", "pietra_scura", "#D6D3C6", "#5E5D58", "pietre"),
    "faro": ("bianco", "blu_faro", "bianco", "blu_faro", "assi"),
    "cucina": ("pistacchio", "oliva", "intonaco", "massa", "piastrelle"),
}


def _pavimento(c, tipo, rett, libero, seme=1):
    """Pavimento del rettangolo rett = (x0, y0, x1, y1); i pezzi si mettono solo dove libero(x, y)."""
    x0, y0, x1, y1 = rett
    rnd = random.Random(seme)
    base = {"graniglia": "graniglia", "esagoni": "#D9B98C", "pietre": "#8B8A82", "assi": "#CFE0E4", "piastrelle": "graniglia", "parquet": "#84694A"}[tipo]
    c.aggiungi(*quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)), materiale("pav_" + tipo, base, rough=0.85), contorno=False)

    def pezzo(p, m, z):
        p = ritaglia(p, x0, y0, x1, y1)
        if p and any(libero(x, y) for x, y in p + [(sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))]):
            c.aggiungi(*piatto(p, z), m, contorno=False)

    if tipo == "graniglia":
        fu = materiale("fuga_graniglia", "#DDD2BA", rough=0.9)
        for i in range(math.ceil(x0), math.floor(x1) + 1):
            for j in range(math.floor(y0), math.ceil(y1)):
                pezzo([(i - 0.008, j), (i + 0.008, j), (i + 0.008, j + 1), (i - 0.008, j + 1)], fu, 0.0008)
        for j in range(math.ceil(y0), math.floor(y1) + 1):
            for i in range(math.floor(x0), math.ceil(x1)):
                pezzo([(i, j - 0.008), (i + 1, j - 0.008), (i + 1, j + 0.008), (i, j + 0.008)], fu, 0.001)
        ms = [materiale("scaglia_a", "#D9A98F"), materiale("scaglia_b", "#B7C09A"), materiale("scaglia_c", "#D8CBB0"), materiale("scaglia_d", "#CDBFA3")]
        for i in range(int((x1 - x0) * (y1 - y0) * 17)):
            x, y, s = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.018, 0.042)
            a = rnd.uniform(0, 360)
            if libero(x, y):          # ogni scaglia ha la sua quota: due sullo stesso piano verrebbero nere
                pezzo([(x + s * k * math.cos(rad(a + b)), y + s * k * math.sin(rad(a + b)))
                       for b, k in ((0, 1.2), (80, rnd.uniform(0.6, 1)), (170, 1), (265, rnd.uniform(0.6, 1)))], ms[i % 4], 0.002 + i * 4e-6)
    elif tipo == "esagoni":
        ms = [materiale("esa_a", "#C9764F"), materiale("esa_b", "#D8895E"), materiale("esa_c", "graniglia")]
        r = 0.20
        for j in range(int((y1 - y0) / (1.5 * r)) + 2):
            for i in range(int((x1 - x0) / (math.sqrt(3) * r)) + 2):
                cx, cy = x0 + (i + 0.5 * (j % 2)) * math.sqrt(3) * r, y0 + j * 1.5 * r
                k = 2 if (i + (j // 2)) % 3 == 0 and j % 2 == 0 else (i * 7 + j * 3) % 2
                pezzo([(cx + (r - 0.012) * math.cos(rad(30 + 60 * q)), cy + (r - 0.012) * math.sin(rad(30 + 60 * q))) for q in range(6)], ms[k], 0.002)
    elif tipo in ("pietre", "assi", "piastrelle", "parquet"):
        h, l = {"pietre": (0.5, 0.75), "assi": (0.25, 1.5), "piastrelle": (0.5, 0.5), "parquet": (0.2, 1.1)}[tipo]
        ms = {"pietre": ["#B4B2A8", "#A8A69C", "#BEBCB1"], "assi": ["#F0EEE4", "#E4E6E0", "#F6F3EA"], "piastrelle": ["graniglia", "#BBD0D4"], "parquet": ["#A58460", "#9C7B58", "#AC8C68"]}[tipo]
        ms = [materiale("%s_%d" % (tipo, k), q, rough=0.85) for k, q in enumerate(ms)]
        g = 0.012
        for j in range(math.ceil((y1 - y0) / h)):
            o = 0 if tipo == "piastrelle" else -l * (0.5 * (j % 2) if tipo == "pietre" else (j * 0.37) % 1)
            for i in range(math.ceil((x1 - x0) / l) + 1):
                a, b = x0 + o + i * l, y0 + j * h
                m = ms[(i + j) % 2] if tipo == "piastrelle" else rnd.choice(ms)
                pezzo([(a + g, b + g), (a + l - g, b + g), (a + l - g, b + h - g), (a + g, b + h - g)], m, 0.002)


def muri(c, W, H, contorno, buchi=(), stile="condominio", aperti=(), x0=0.0, y0=0.0, massa=True, bordo=0.14, stanze=()):
    """Muri attorno alla zona libera «contorno» (antioraria) dentro il rettangolo del modulo, e attorno
    ai pilastri «buchi» (antiorari). I lati sul bordo del rettangolo sono aperture; «aperti» = altri
    indici di lati senza muro; «stanze» = altre zone chiuse (antiorarie). Restituisce la funzione libero(x, y)."""
    pa, zo, bo, ma, _ = STILI[stile]
    mp, mz = materiale("parete_" + stile, pa, rough=0.9), materiale("zoccolo_" + stile, zo, rough=0.8)
    mb, mm = materiale("bordo_" + stile, bo, rough=0.8), materiale("massa_" + stile, ma, rough=1.0)
    X1, Y1, h = x0 + W, y0 + H, ALTO_MURO

    def sul_bordo(a, b):
        return any(abs(a[k] - q) < 1e-4 and abs(b[k] - q) < 1e-4 for k, q in ((0, x0), (0, X1), (1, y0), (1, Y1)))

    n = len(contorno)
    ap = [sul_bordo(contorno[i], contorno[(i + 1) % n]) or i in aperti for i in range(n)]
    fuori = _sposta(contorno, [0.0 if q else bordo for q in ap])
    fuori = [(min(max(x, x0), X1), min(max(y, y0), Y1)) for x, y in fuori]
    zoc = _sposta(contorno, [0.0 if q else -0.035 for q in ap])

    def parete(a, b, az, bz, ab, bb, buco=False):
        # faccia rivolta alla zona libera, zoccolo sporgente e bordo chiaro in cima
        c.aggiungi(*quad((*b, 0), (*a, 0), (*a, h), (*b, h)), mp, contorno=False)
        c.aggiungi(*quad((*bz, 0), (*az, 0), (*az, 0.17), (*bz, 0.17)), mz, contorno=False)
        c.aggiungi(*quad((*bz, 0.17), (*az, 0.17), (*a, 0.17), (*b, 0.17)), mz, contorno=False)
        if stile == "faro":                                       # fascia blu a mezza altezza
            c.aggiungi(*quad((*b, 0.45), (*a, 0.45), (*a, 0.80), (*b, 0.80)), mz, contorno=False)
        c.aggiungi(*quad((*a, h), (*ab, h), (*bb, h), (*b, h)), mb, contorno=False)

    for i in range(n):
        j = (i + 1) % n
        if not ap[i]:
            parete(contorno[i], contorno[j], zoc[i], zoc[j], fuori[i], fuori[j])
    pieni = []
    for bu in buchi:
        k = len(bu)
        e, z = _sposta(bu, [-min(bordo, 0.1)] * k), _sposta(bu, [0.035] * k)
        for i in range(k):
            j = (i + 1) % k
            parete(bu[j], bu[i], z[j], z[i], e[j], e[i])
        pieni.append(e)
    vuoti = [fuori]
    for st in stanze:
        e, z = _sposta(st, [bordo] * len(st)), _sposta(st, [-0.035] * len(st))
        for i in range(len(st)):
            j = (i + 1) % len(st)
            parete(st[i], st[j], z[i], z[j], e[i], e[j])
        vuoti.append(e)
    rett = [(x0, y0), (X1, y0), (X1, Y1), (x0, Y1)]
    if massa:
        for t in riempi([rett] + vuoti, lambda x, y: not any(dentro((x, y), q) for q in vuoti)):
            c.aggiungi(*piatto(t, h - 0.004), mm, contorno=False)
            for a, b in zip(t, t[1:] + t[:1]):                    # fianchi esterni del modulo
                if sul_bordo(a, b):
                    c.aggiungi(*quad((*a, 0), (*b, 0), (*b, h - 0.004), (*a, h - 0.004)), mm, contorno=False)
    for e in pieni:
        c.aggiungi(*piatto(e, h - 0.004), mm, contorno=False)
    return lambda x, y: dentro((x, y), contorno) and not any(dentro((x, y), b) for b in buchi)


def pianerottolo(W, H, contorno, buchi=(), stile="condominio", pav=None, seme=1, **k):
    """Modulo completo: pavimento più muri. pav = rettangoli del pavimento (di norma tutto il modulo)."""
    c = Costruttore()
    lib = muri(c, W, H, contorno, buchi, stile, **k)
    for i, r in enumerate(pav or [(k.get("x0", 0.0), k.get("y0", 0.0), k.get("x0", 0.0) + W, k.get("y0", 0.0) + H)]):
        _pavimento(c, STILI[stile][4], r, lib, seme + i)
    return c


def gradini(c, x0, x1, y, n, pedata=0.32, alzata=0.09, z=0.0, giu=False):
    """Rampa di n gradini che sale verso +Y da quota z (giu: che scende verso -Y a partire da y)."""
    m, bo, al = mat("gradino"), materiale("bordo_gradino", "#E9E0CC"), materiale("alzata", "#A79B82")
    for i in range(n):
        if giu:
            a, b, q = y - pedata * (i + 1), y - pedata * i, z - alzata * (i + 1)
        else:
            a, b, q = y + pedata * i, y + pedata * (i + 1), z + alzata * (i + 1)
        c.aggiungi(*scatola(x1 - x0, b - a, 0.02), m, M=T(((x0 + x1) / 2, (a + b) / 2, q - 0.01)), contorno=False)
        # il naso del gradino: striscia chiara e riga scura dell'alzata
        c.aggiungi(*scatola(x1 - x0, 0.05, 0.012), bo, M=T(((x0 + x1) / 2, a + 0.045, q)), contorno=False)
        c.aggiungi(*quad((x0, a, q - alzata), (x1, a, q - alzata), (x1, a, q), (x0, a, q)), al, contorno=False)
        c.aggiungi(*scatola(x1 - x0, 0.022, 0.012), al, M=T(((x0 + x1) / 2, a + 0.011, q + 0.001)), contorno=False)


def corrimano(c, pti, z=0.0):
    c.aggiungi(*tubo([(x, y, z + 0.86) for x, y in pti], 0.035, 6), mat("noce"))


def porta_chiusa(c, M):
    """Porta incassata nel muro, chiusa: stipiti e anta. M porta il cardine; +Y locale è dentro casa."""
    stipiti(c, M @ T((0, 0.06, 0)))
    c.unisci(porta(), M=M @ T((0, 0.02, 0)))


def modulo_corridoio():
    c = pianerottolo(4, 4, [(1, 0), (3, 0), (3, 4), (1, 4)], seme=2)
    porta_chiusa(c, T((1, 1.5, 0)) @ Rz(90))
    return c


def modulo_gomito():
    return pianerottolo(5, 5, [(1, 0), (2.6, 0), (2.6, 2.4), (5, 2.4), (5, 4), (1, 4)], seme=3)


def modulo_strettoia():
    """Corridoio largo tre metri con un pilastro nel mezzo: due passaggi, uno più stretto dell'altro."""
    p = [(1.90, 1.6), (2.45, 1.6), (2.45, 2.15), (1.90, 2.15)]
    return pianerottolo(4, 4, [(0.5, 0), (3.5, 0), (3.5, 4), (0.5, 4)], [p], seme=4)


def modulo_atrio():
    c = pianerottolo(6, 5, [(2, 0), (4, 0), (4, 0.8), (5.2, 0.8), (5.2, 4.2), (4, 4.2), (4, 5), (2, 5), (2, 4.2), (0.8, 4.2), (0.8, 0.8), (2, 0.8)], seme=5)
    porta_chiusa(c, T((0.8, 2.0, 0)) @ Rz(90))
    porta_chiusa(c, T((5.2, 2.96, 0)) @ Rz(-90))
    c.unisci(zerbino("senape"), M=T((1.12, 2.48, 0)) @ Rz(90))
    c.unisci(zerbino("ottanio"), M=T((4.88, 2.48, 0)) @ Rz(90))
    return c


def modulo_ballatoio():
    """Casa di ringhiera: muro a sinistra, ringhiera a destra sul cortile."""
    c = Costruttore()
    lib = muri(c, 4, 5, [(0.8, 0), (2.9, 0), (2.9, 5), (0.8, 5)], (), "ringhiera", aperti=(1,), massa=False)
    c.aggiungi(*scatola(0.66, 5, 0.996), materiale("massa_ringhiera", "#8A5A40"), M=T((0.33, 2.5, 0.498)), contorno=False)
    _pavimento(c, "esagoni", (0.67, 0, 3.0, 5), lib, 6)
    c.aggiungi(*scatola(0.12, 5, 0.12), mat("gradino"), M=T((3.02, 2.5, -0.05)), contorno=False)
    # il cortile di sotto, scuro e lontano
    c.aggiungi(*quad((3.08, 0, -0.6), (4, 0, -0.6), (4, 5, -0.6), (3.08, 5, -0.6)), materiale("cortile", "#5F6A48"), contorno=False)
    fe = materiale("ferro", "#33413A", rough=0.5)
    for i in range(6):
        c.aggiungi(*scatola(0.05, 0.05, 0.92), fe, M=T((3.0, 0.05 + 0.98 * i, 0.46)))
    for i in range(25):
        c.aggiungi(*scatola(0.02, 0.02, 0.86), fe, M=T((3.0, 0.1 + 0.2 * i, 0.45)), contorno=False)
    c.aggiungi(*scatola(0.03, 4.95, 0.03), fe, M=T((3.0, 2.5, 0.10)), contorno=False)
    c.aggiungi(*blocco(0.09, 5.0, 0.05, 0.012), fe, M=T((3.0, 2.5, 0.94)))
    # panni stesi e un vaso alla ringhiera
    for y, col in ((1.0, "intonaco"), (1.45, "celeste"), (3.4, "senape")):
        c.aggiungi(*blocco(0.13, 0.36, 0.42, 0.01), mat(col), M=T((3.0, y, 0.77)))
    porta_chiusa(c, T((0.8, 2.0, 0)) @ Rz(90))
    c.unisci(zerbino("mattone"), M=T((1.12, 2.48, 0)) @ Rz(90))
    return c


def modulo_scala():
    c = pianerottolo(4, 4, [(1, 0), (3, 0), (3, 4), (1, 4)], pav=[(0, 0, 4, 1.0)], seme=7)
    gradini(c, 1.0, 3.0, 1.0, 9, pedata=1 / 3, alzata=0.08)
    corrimano(c, [(2.88, 0.8), (2.88, 4.0)])
    for y in (1.0, 2.5, 3.9):
        c.aggiungi(*asta((2.88, y, 0.86), (3.02, y, 0.86), 0.02), mat("ottone", 0.35, 0.3), contorno=False)
    return c


def modulo_chiocciola():
    """Torre medievale: scala a spicchi attorno al perno, si entra dal basso e si esce in alto."""
    R, cx, cy, l = 2.1, 2.5, 2.5, 0.85
    a0 = math.degrees(math.asin(l / R))
    y_in = cy - math.sqrt(R * R - l * l)
    dx = cerchio(R, 9, cx, cy, -90 + a0, 90 - a0)
    sx = cerchio(R, 9, cx, cy, 90 + a0, 270 - a0)
    cont = [(cx - l, 0), (cx + l, 0)] + dx + [(cx + l, 5), (cx - l, 5)] + sx
    perno = cerchio(0.36, 10, cx, cy)
    c = pianerottolo(5, 5, cont, [perno], "torre", pav=[(0, 0, 5, 5)], seme=8)
    ms = [materiale("spicchio_a", "gradino"), materiale("spicchio_b", "#BDB29B")]
    bo, al = materiale("bordo_gradino", "#E9E0CC"), materiale("alzata", "#A79B82")
    n = 14
    p = 300 / n
    for i in range(n):
        b0, b1 = -60 + p * i, -60 + p * (i + 1)
        z = 0.05 * (i + 1)
        r = R - 0.04
        pp = [(cx + 0.36 * math.cos(rad(b0)), cy + 0.36 * math.sin(rad(b0)))] + [
            (cx + r * math.cos(rad(b0 + (b1 - b0) * k / 2)), cy + r * math.sin(rad(b0 + (b1 - b0) * k / 2))) for k in range(3)] + [
            (cx + 0.36 * math.cos(rad(b1)), cy + 0.36 * math.sin(rad(b1)))]
        c.aggiungi(*lastra(pp, 0.0, z), ms[i % 2], contorno=False)
        c.aggiungi(*_riga(pp[0], pp[1], 0.03, z + 0.003), al, contorno=False)
        q = [(cx + rr * math.cos(rad(b0 + d)), cy + rr * math.sin(rad(b0 + d))) for rr, d in ((0.45, 4), (r - 0.03, 1.4), (r - 0.03, 3.2), (0.45, 9))]
        c.aggiungi(*piatto(q, z + 0.003), bo, contorno=False)
    # conci di pietra sul bordo del muro e una feritoia
    for a in range(0, 360, 20):
        if min(abs(a - 90), abs(a - 270)) > a0 + 4:
            c.aggiungi(*scatola(0.02, 0.15, 0.01), mat("pietra_scura"), M=T((cx, cy, ALTO_MURO + 0.002)) @ Rz(a - 90) @ T((0, R + 0.07, 0)), contorno=False)
    return c


def modulo_faro():
    """Faro: corridoio ad anello attorno alla colonna della lampada, muri curvi bianchi e blu."""
    R, l = 2.2, 0.8
    cx = cy = 2.5
    a0 = math.degrees(math.asin(l / R))
    cont = [(cx - l, 0), (cx + l, 0)] + cerchio(R, 11, cx, cy, -90 + a0, 90 - a0) + [(cx + l, 5), (cx - l, 5)] + cerchio(R, 11, cx, cy, 90 + a0, 270 - a0)
    c = pianerottolo(5, 5, cont, [cerchio(0.75, 14, cx, cy)], "faro", seme=9)
    c.aggiungi(*tornio([(1.0, 0.52), (1.06, 0.50), (1.06, 0.42)], 12), mat("ottone", 0.35, 0.3), M=T((cx, cy, 0)))
    c.aggiungi(*tornio([(1.0, 0.40), (1.15, 0.34), (1.22, 0.16), (1.24, 0)], 12), mat("senape", 0.3), M=T((cx, cy, 0)))
    for a in (0, 180):                                            # oblò nel muro, visti di taglio
        c.aggiungi(*cilindro(12, 0.26, None, 0.12), mat("ottone", 0.35, 0.3), M=T((cx, cy, 0.62)) @ Rz(a) @ T((R + 0.0, 0, 0)) @ Ry(90))
        c.aggiungi(*cilindro(12, 0.19, None, 0.14), mat("celeste", 0.2), M=T((cx, cy, 0.62)) @ Rz(a) @ T((R + 0.0, 0, 0)) @ Ry(90), contorno=False)
    return c


def fornelli():
    """Fornelli, lavello e pentola: blocco lungo 1,75 con lo schienale verso -X."""
    c = Costruttore()
    bi, no = mat("intonaco", 0.4), mat("noce")
    # fornelli e lavello contro il muro di sinistra
    c.aggiungi(*blocco(0.60, 0.74, 0.84, 0.02), bi, M=T((0, 0.45, 0.42)))
    for x, y in ((-0.12, 0.29), (0.14, 0.29), (-0.12, 0.61), (0.14, 0.61)):
        c.aggiungi(*cilindro(10, 0.105, None, 0.02), mat("nero"), M=T((x, y, 0.85)), contorno=False)
        c.aggiungi(*anello(0.862, 0.075, 0.866, 0.05, 10), mat("arancio"), M=T((x, y, 0)), contorno=False)
    c.aggiungi(*cilindro(10, 0.125, None, 0.15), mat("ceramica", 0.4), M=T((0.14, 0.61, 0.94)))
    c.aggiungi(*cilindro(10, 0.10, None, 0.01), mat("mattone"), M=T((0.14, 0.61, 1.02)), contorno=False)
    c.aggiungi(*blocco(0.60, 1.0, 0.84, 0.02), mat("celeste"), M=T((0, -0.45, 0.42)))
    c.aggiungi(*blocco(0.62, 1.02, 0.05, 0.01), mat("noce_chiaro"), M=T((0.01, -0.45, 0.86)))
    c.aggiungi(*blocco(0.36, 0.46, 0.03, 0.01), mat("grigio", 0.3, 0.3), M=T((0, -0.3, 0.89)))
    c.aggiungi(*scatola(0.28, 0.36, 0.01), mat("pietra_scura"), M=T((0, -0.3, 0.907)), contorno=False)
    return c


def tavolo():
    """Tavolo di cucina con la tovaglia a quadretti, le arance e due sedie."""
    c = Costruttore()
    no = mat("noce")
    # tavolo con la tovaglia a quadretti e due sedie
    c.aggiungi(*blocco(0.95, 1.25, 0.05, 0.015), no, M=T((0, 0, 0.74)))
    for x in (-0.40, 0.40):
        for y in (-0.55, 0.55):
            c.aggiungi(*scatola(0.07, 0.07, 0.72), no, M=T((x, y, 0.36)))
    for i in range(4):
        for j in range(5):
            c.aggiungi(*scatola(0.20, 0.22, 0.008), mat("celeste" if (i + j) % 2 else "intonaco"), M=T((-0.30 + 0.2 * i, -0.44 + 0.22 * j, 0.768)), contorno=False)
    c.aggiungi(*tornio([(0, 0.07), (0.05, 0.13), (0.06, 0.13), (0.03, 0.0)], 10), mat("ceramica", 0.4), M=T((-0.02, 0, 0.77)))
    for x, y in ((-0.05, 0.02), (0.05, 0.03), (0.0, -0.05)):
        c.aggiungi(*ico(1, 0.045), mat("arancio"), M=T((-0.02 + x, y, 0.84)))
    for y, a in ((-0.90, 0), (0.90, 180)):
        M = T((0, y, 0)) @ Rz(a)
        c.aggiungi(*blocco(0.40, 0.38, 0.05, 0.015), mat("senape"), M=M @ T((0, 0, 0.44)))
        c.aggiungi(*blocco(0.40, 0.05, 0.42, 0.015), no, M=M @ T((0, -0.19, 0.68)))
        for x in (-0.16, 0.16):
            for q in (-0.15, 0.15):
                c.aggiungi(*scatola(0.04, 0.04, 0.42), no, M=M @ T((x, q, 0.21)), contorno=False)
    return c


def modulo_cucina():
    """La cucina della signora Pina: la scorciatoia piena di spigoli e soprammobili."""
    c = pianerottolo(5, 5, [(0.9, 0), (2.4, 0), (2.4, 0.7), (4.3, 0.7), (4.3, 4.3), (4.1, 4.3), (4.1, 5), (2.6, 5), (2.6, 4.3), (0.7, 4.3), (0.7, 0.7), (0.9, 0.7)],
                     stile="cucina", seme=10)
    c.unisci(fornelli(), M=T((1.02, 3.35, 0)))
    c.unisci(tavolo(), M=T((3.68, 2.25, 0)))
    return c


def anello_presa():
    """Cerchio senape attorno al punto di presa, sotto la mano."""
    c = Costruttore()
    e, i, n = cerchio(0.31, 20), cerchio(0.25, 20), 20
    v = [(x, y, z) for p, z in ((e, 0.0), (e, 0.03), (i, 0.03), (i, 0.0)) for x, y in p]
    f = [[a * n + k, a * n + (k + 1) % n, (a + 1) % 4 * n + (k + 1) % n, (a + 1) % 4 * n + k] for a in range(4) for k in range(n)]
    c.aggiungi(v, f, mat("senape"))
    return c.contorna(0.014)


MODULI = {
    "modulo-corridoio": modulo_corridoio, "modulo-gomito": modulo_gomito, "modulo-strettoia": modulo_strettoia,
    "modulo-atrio": modulo_atrio, "modulo-ballatoio": modulo_ballatoio, "modulo-scala": modulo_scala,
    "modulo-chiocciola": modulo_chiocciola, "modulo-faro": modulo_faro, "modulo-cucina": modulo_cucina,
}
PEZZI = {
    "mano": mano_aperta, "anello-presa": anello_presa, "fornelli": fornelli, "tavolo": tavolo, "anta-specchio": anta, "porta": porta, "tappeto": tappeto,
    "graffio": graffio,
    **{"zerbino-" + k: (lambda k=k: zerbino(k)) for k in COLORI_ZERBINI},
    **{"tacca-" + k: (lambda k=k: tacca(k)) for k in COLORI_TACCA},
    **{n: f for n, f in SOPRAMMOBILI.items() if n != "quadretto"},
    **{n + "-rotto": (lambda f=f: f(True)) for n, f in SOPRAMMOBILI.items() if n != "quadretto"},
}
# modelli con le pose (shape key): nome -> (funzione della posa, elenco delle pose)
CON_POSE = {
    **{n: (f, POSE_MOBILI[n]) for n, f in MOBILI.items()},
    **{n: ((lambda p, n=n: personaggio(n, p)), POSE_TRASLOCATORI) for n in ("gino", "lungone")},
    **{n: ((lambda p, n=n: personaggio(n, p)), POSE_VICINI) for n in ("pina", "professore", "bambino")},
    "gatto": (gatto, POSE_GATTO),
    "polvere": ((lambda p: polvere(int(p[-1]))), ["fase_1", "fase_2", "fase_3"]),
    "quadretto": ((lambda p: quadretto(p == "storto")), ["dritto", "storto"]),
}


def menu_divano():
    """Gino e Lungone a figura intera seduti sul divano, per il menu (davanti verso -Y).
    Non ha un .glb suo: è la somma di divano.glb e della posa «seduto» di gino.glb e lungone.glb."""
    c = divano()
    for nome, x in (("gino", -0.45), ("lungone", 0.45)):
        c.unisci(personaggio(nome, "seduto"), M=T((x, -0.10, 0.54)) @ Rz(180))
    return c


def menu_scala():
    """Il divano incagliato a metà della rampa, coi due traslocatori seduti sopra: il quadro del menu."""
    c = Costruttore()
    for i in range(7):
        c.aggiungi(*blocco(3.2, 0.42, 0.22 * (i + 1), 0.015), mat("gradino") if i % 2 else materiale("gradino_2", "#DBD1BC"), M=T((0, -1.3 + 0.4 * i, 0.11 * (i + 1))))
    c.unisci(menu_divano(), M=T((0, 0.0, 0.88)))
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
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEEEEA", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(120, 120, 0.1), materiale("vetrina", "#DEDCD4", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, y, rz=0, k=1.0, z=0.0):
        oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k, k, k))

    # 1. moduli dei pianerottoli, in scala ridotta, su due file
    k = 0.78
    for fila, y in ((("modulo-corridoio", "modulo-gomito", "modulo-strettoia", "modulo-atrio", "modulo-scala"), 11.6),
                    (("modulo-ballatoio", "modulo-chiocciola", "modulo-faro", "modulo-cucina"), 6.6)):
        larg = [(6 if "atrio" in n else 4 if n.split("-")[1] in ("corridoio", "strettoia", "scala", "ballatoio") else 5) * k for n in fila]
        spazio = (21.4 - sum(larg)) / (len(fila) - 1) if len(fila) > 4 else 0.62
        x = -10.7
        for n, l in zip(fila, larg):
            metti(MODULI[n](), x, y, 0, k, 0.03)
            x += l + spazio
    # il quadro del menu, a destra della seconda fila
    metti(menu_scala(), 8.6, 8.1, 0, 1.12)
    # 2. mobili: coricati, poi in piedi
    for n, p, x, y, rz in (("divano", "coricato", -9.3, 4.6, 0), ("divano-elle", "coricato", -6.3, 4.5, 0), ("pianoforte", "coricato", -3.6, 4.5, -12),
                           ("materasso", "coricato", -1.2, 4.6, 0), ("materasso", "piegato_60", 1.2, 4.6, 0), ("armadio", "coricato", 3.6, 4.4, 0),
                           ("armadio", "aperto", 6.2, 4.4, 0), ("lampada", "coricato", 9.0, 4.6, 0),
                           ("divano", "in_piedi", -10.0, 1.9, -12), ("divano-elle", "in_piedi", -7.9, 1.9, -12), ("pianoforte", "in_piedi", -5.4, 1.9, 60),
                           ("materasso", "in_piedi", -2.7, 2.0, 0), ("materasso", "in_piedi_60", 0.0, 1.9, 0), ("armadio", "in_piedi", 2.1, 1.9, -14),
                           ("lampada", "in_piedi", 3.5, 1.9, 0)):
        metti(MOBILI[n](p), x, y, rz)
    # porta, tappeto, mano
    metti(porta(), 4.4, 1.7, -14)
    metti(tappeto(), 6.5, 2.0, 0, 0.95)
    for i, col in enumerate(COLORI_ZERBINI):
        metti(zerbino(col), 7.9 + 1.0 * (i % 2), 2.35 - 0.75 * (i // 2), 0, 1.15)
    metti(mano_aperta(), 10.2, 2.0, -10, 2.4, 0.06)
    metti(anello_presa(), 10.2, 2.0, 0, 2.2)
    # 3. traslocatori (guardano verso la camera)
    pose = ["tira", "spinge", "cammina_1", "cammina_2", "incastrato", "asciuga", "esulta"]
    for i, p in enumerate(pose):
        rz = {"tira": 125, "spinge": 140, "incastrato": 160}.get(p, 180 + (18 if i % 2 else -18))
        metti(personaggio("gino", p), -9.9 + 1.52 * i, -1.0, rz)
        metti(personaggio("lungone", p), 0.9 + 1.52 * i, -1.0, rz)
    # 4. vicini e gatto
    for j, n in enumerate(("pina", "professore", "bambino")):
        for i, p in enumerate(POSE_VICINI):
            metti(personaggio(n, p), -10.0 + j * 4.0 + i * 1.25, -3.6, {"curioso": 180, "indica": 140, "arrabbiato": 190}[p], 1.0)
    for i, (p, rz) in enumerate((("dorme", 0), ("si_stira", 120), ("cammina_1", 120), ("cammina_3", 120), ("cammina_5", 120))):
        metti(gatto(p), 2.5 + 1.75 * i, -3.7, rz, 2.0)
    # 5. soprammobili interi (dietro) e rotti (davanti), quadretto, polvere, graffi, tacche
    for i, (n, f) in enumerate(SOPRAMMOBILI.items()):
        kk = 2.2
        metti(f(), -9.9 + 1.98 * i, -6.2, {"triciclo": 145, "airone": 130}.get(n, 0), kk)
        metti(f(True), -9.9 + 1.98 * i, -8.3, {"triciclo": 145}.get(n, 0), kk)
    for i in range(3):
        metti(polvere(i + 1), 2.9 + 1.55 * i, -6.1, 0, 1.6)
    for i, col in enumerate(COLORI_TACCA):
        metti(tacca(col), 2.8 + 1.6 * i, -8.3, 0, 1.25)
    oggetto(_lastrina(0.95, 0.50).mesh("l"), T((8.8, -6.1, 0)) @ Sc(1.8, 1.8, 1))
    metti(graffio(), 8.8, -6.05, 0, 1.8, 0.05)
    # un mobile con la sua ombra separata, spostata di lato perché si veda che è un pezzo a parte
    metti(ombra("lampada"), 9.2, -8.75)
    metti(lampada(), 9.0, -8.0)
    luce("principale", 2.3, "#FFF6EA", direzione=(0.45, 0.50, -0.95), ang=4)
    luce("riempimento", 0.7, "#EAF0F0", direzione=(-0.7, 0.5, -0.5), ang=25)
    camera(sc, (0, -40 * math.cos(rad(58)) + 3.0, 40 * math.sin(rad(58))), (0, 3.0, 0), orto=22.9)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


def _lastrina(sx, sy):
    """Pezzo di parete pistacchio su cui mostrare i graffi."""
    c = Costruttore()
    c.aggiungi(*blocco(sx, sy, 0.04, 0.01), mat("pistacchio"), M=T((0, 0, 0.02)))
    return c


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Il divano a metà del secondo gomito: ruota attorno alla mano di Gino, striscia sullo spigolo
    e la polvere vola; la signora Pina si affaccia e indica l'angolo buono."""
    sc = svuota_scena()
    mondo(sc, "#E9E6CF", 0.50)

    def metti(c, x, y, rz=0, k=1.0, z=0.0):
        return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k, k, k))

    # percorso a esse: si sale dalla scala in basso a sinistra, gomito, gomito, scala in alto a destra.
    # In alto a sinistra la cucina della signora Pina (la scorciatoia), in basso a destra un altro alloggio
    c = Costruttore()
    W, H, X0, Y0 = 9.0, 15.0, -1.5, -2.0
    cont = [(0.75, -2.0), (2.45, -2.0), (2.45, 3.6), (5.35, 3.6), (5.35, 13.0), (3.65, 13.0), (3.65, 5.35), (2.24, 5.35),
            (2.24, 5.65), (3.35, 5.65), (3.35, 11.0), (-1.0, 11.0), (-1.0, 5.65), (1.16, 5.65), (1.16, 5.35), (0.75, 5.35)]
    camera_ = [(2.75, -1.6), (6.5, -1.6), (6.5, 3.3), (2.75, 3.3)]
    lib = muri(c, W, H, cont, x0=X0, y0=Y0, stanze=[camera_], bordo=0.15)
    _pavimento(c, "graniglia", (0.6, 1.3, 2.6, 5.5), lib, 21)
    _pavimento(c, "graniglia", (2.6, 3.45, 7.0, 5.5), lib, 25)
    _pavimento(c, "graniglia", (3.5, 5.5, 7.0, 8.2), lib, 22)
    _pavimento(c, "piastrelle", (-1.1, 5.5, 3.5, 11.0), lib, 23)
    _pavimento(c, "parquet", (2.6, -1.7, 6.6, 3.45), lambda x, y: True, 24)
    gradini(c, 0.75, 2.45, 1.3, 9, giu=True, alzata=0.10)
    gradini(c, 3.65, 5.35, 8.2, 13, alzata=0.07)
    stipiti(c, T((1.22, 5.5, 0)))
    porta_chiusa(c, T((5.35, 7.55, 0)) @ Rz(-90))
    oggetto(c.mesh("pianerottolo"))
    metti(porta(), 1.24, 5.62, 98)
    metti(zerbino("senape"), 1.70, 5.05)
    metti(fornelli(), 3.02, 8.3, 180)
    metti(tavolo(), 1.45, 8.35)
    metti(tappeto(), 4.35, 1.35, 90, 0.95)
    metti(triciclo(), 3.40, 2.45, 40, 1.2)
    metti(personaggio("bambino", "indica"), 4.35, 1.45, 172)
    # il divano di traverso nel gomito, con lo schienale contro lo spigolo, sorretto ai due capi
    dx, dy, a = 4.02, 5.02, 55
    metti(divano(), dx, dy, a)
    R = T((dx, dy, 0)) @ Rz(a)
    p = R @ Vector((0.62, -0.14, 0))
    metti(anello_presa(), p.x, p.y, 0, 1.0, 0.88)
    metti(mano_aperta(), p.x, p.y - 0.02, -10, 1.35, 0.90)
    metti(personaggio("gino", "tira"), 4.62, 6.47, 178)
    metti(personaggio("lungone", "spinge"), 2.55, 3.98, -78)
    # polvere e graffi dove striscia sullo spigolo
    metti(polvere(2), 3.52, 5.52, 0, 1.05, 0.95)
    metti(polvere(3), 3.35, 5.55, 40, 1.2, 1.0)
    metti(graffio(), 3.05, 5.43, 0, 0.9, 1.004)
    metti(graffio(1), 3.58, 6.05, 90, 0.9, 1.004)
    # la vicina indica l'angolo buono; gatto e soprammobili sul percorso
    metti(personaggio("pina", "indica"), 1.70, 5.62, -128)
    metti(gatto("dorme"), 4.98, 7.85, 20, 1.2)
    metti(vaso(), 1.10, 2.05, 0, 1.1)
    metti(ombrelliera(), 1.05, 3.55, 0, 1.1)
    metti(bottiglie(True), 2.05, 2.55, 10, 1.05)
    metti(tacca("verde", 1.60), 4.5, 7.42, 0)
    luce("sole", 2.3, "#FFF0D8", direzione=(0.30, -0.22, -1.0), ang=1.5)
    ld = bpy.data.lights.new("lampadina", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 130, lineare("#FFD79A")[:3], 0.25
    ob = bpy.data.objects.new("lampadina", ld)
    ob.location = (3.4, 4.8, 4.2)
    sc.collection.objects.link(ob)
    # camera a 80 gradi, lontana: quasi una pianta
    b = Vector((3.05, 4.95, 0))
    pos = b + Vector((0, -math.cos(rad(80)), math.sin(rad(80)))) * 30
    cam = camera(sc, pos, b, lente=100)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = 2 * math.atan(9.9 / 2 / 30)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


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


def esporta(nome):
    """Esporta tutti gli oggetti della scena in <nome>.glb e restituisce i triangoli del modello."""
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", export_apply=True, export_yup=True,
                              export_animations=False, export_morph=True, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def esporta_tutto():
    rep = {}
    for nome, f in {**MODULI, **PEZZI}.items():
        pulisci_oggetti()
        con_shape_key(nome, f(), None)
        rep[nome] = esporta(nome)
    for nome, (f, pose) in CON_POSE.items():
        pulisci_oggetti()
        tutte = {p: f(p) for p in pose}
        con_shape_key(nome, tutte[pose[0]], {p: tutte[p] for p in pose[1:]})
        if nome in MOBILI:                    # l'ombra è un oggetto a parte nello stesso file, una per posa
            for p in ("coricato", "in_piedi"):
                con_shape_key("ombra_" + p, ombra(nome, p), None)
        rep[nome] = esporta(nome)
    print("TRIANGOLI:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    nuova_scena()
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if not SOLO_RENDER and SOLO is None:
        esporta_tutto()


if __name__ == "__main__":
    main()
