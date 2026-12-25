"""
Il Gran Crollo - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb   # un passo solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il tavolo si vede dall'alto a 70 gradi: +X è la destra dello schermo, +Y l'alto, +Z l'altezza.
Tutto guarda verso -Y, cioè verso chi gioca. Origine alla base, al centro della pianta.
Scala consigliata per gli sprite: 1 unità = 60 punti del canvas (le tessere distano 0,23 / 0,37 / 0,50).
Il piano dei tavoli è a quota PIANO: tutto ciò che sta sul tavolo si costruisce a quota zero.

Per il passo degli sprite:
    CON_POSE[nome] = (funzione(posa), [pose])   medusa, medusa-intera, mano, direttore, topo
    BERSAGLI[nome](attivo)                      gong, campanella, mappamondo, grammofono
    mappamondo_base(), mappamondo_sfera()       la sfera ha l'origine nel centro: si gira attorno al suo asse
    PEZZI[nome]()                               tutto il resto (tessere, ostacoli, tavoli, sale, segni)
Medusa e il direttore si riprendono quasi di fronte (camera a 10-15 gradi), il resto a 70 gradi.

Le pose hanno la stessa topologia, così nei .glb diventano shape key (morph target).
Stile: facce piatte, palette «Lampada verde»; contorno scuro sottile per arredi e personaggi,
contorno CHIARO per i bersagli (Solidify a normali invertite). Il giallo brillante #FFD466 è
riservato alle tessere d'oro e alle loro scintille.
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
SOLO = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]

CAMPIONI = 16 if PROVA else 56
FILI = 2               # fili di calcolo: la macchina è condivisa
rad = math.radians

# Palette «Lampada verde»
COL = {
    "notte": "#0E1F1B", "bottiglia": "#1F5B45", "vetro": "#2FA36B", "feltro": "#1B4A3A", "mogano": "#5A2A22",
    "scaffale": "#2B1512", "ottone": "#D9A94A", "avorio": "#F4E9CF", "calda": "#FFE3A1", "bordeaux": "#8C2F39",
    "petrolio": "#2F7F86", "inchiostro": "#1C1A22", "oro": "#FFD466", "montatura": "#C9973F", "ocra": "#C98F3E",
    "cartone": "#A98558", "topo": "#A79C93", "spinta_verde": "#5FD08A", "spinta_ambra": "#F2A33A", "spinta_rosso": "#E5483F",
    # derivati
    "ombra": "#120E14", "bordo_chiaro": "#FFEFC8", "pelle": "#EDC3A3", "pelle_scura": "#D99C7C", "guance": "#E39A86",
    "mogano_chiaro": "#7C4030", "mogano_scuro": "#421D18", "ottone_scuro": "#8E6424", "carta": "#E6D6B0", "legno": "#E2B878",
    "legno_scuro": "#9A6236", "bottiglia_chiara": "#2C7A5C", "riccio": "#37323F", "bianco": "#FFFBF0", "bocca": "#5B1F28",
    "lingua": "#D9737A", "topo_chiaro": "#D3C9BE", "rosa": "#D89A94", "segnalibro": "#C4323A", "cartone_scuro": "#7F6240",
    "bordeaux_chiaro": "#B4505A", "grigio": "#8F8A88", "grigio_scuro": "#5E5A5C", "luna": "#FFF6D8", "cielo": "#23585E",
    "petrolio_scuro": "#1F565C", "moquette": "#16332B", "moquette_2": "#1B3D33",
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


def materiale_contorno_render(chiaro=False):
    """Contorno per Cycles: pieno solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno_chiaro" if chiaro else "contorno"
    if nome in _MAT:
        return _MAT[nome]
    colore = "bordo_chiaro" if chiaro else "ombra"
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


def materiale_contorno_glb(chiaro=False):
    """Contorno per i .glb: Principled a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_chiaro_glb" if chiaro else "contorno_glb", "bordo_chiaro" if chiaro else "ombra", rough=1.0)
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
        """Quota minima delle parti visibili (il contorno sporge di qualche millimetro e non conta)."""
        return min(self.v[i][2] for fa, mi in zip(self.f, self.m) if not self.mats[mi].name.startswith("contorno") for i in fa)

    def appoggia(self):
        """Porta l'origine alla base: z minima = 0."""
        return self.trasforma(T((0, 0, -self.zmin())))

    def contorna(self, spess, chiaro=False):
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
        vs = [Vector(v.co) for v in em.vertices]
        # negli spigoli molto acuti lo spessore «pari» fa schizzare via i vertici: si limita lo spostamento
        n = len(uso)
        assert len(vs) == 2 * n
        for i in range(2 * n):
            o = Vector(self.v[uso[i % n]])
            d = vs[i] - o
            if d.length > 1.7 * spess:
                vs[i] = o + d * (1.7 * spess / d.length)
        vs = [tuple(v) for v in vs]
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
        self.aggiungi(vs2, fs2, materiale_contorno_render(chiaro), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            if per_glb and m.name in ("contorno", "contorno_chiaro"):
                m = materiale_contorno_glb(m.name == "contorno_chiaro")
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


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
PIANO = 1.30           # quota del piano dei tavoli
SP_TAVOLO, SP_PERS, SP_CHIARO = 0.016, 0.0085, 0.026      # spessori dei contorni


def luminoso(nome, colore, forza=1.0):
    """Materiale che brilla da solo (lampade, luna, tessere d'oro)."""
    return materiale(nome, colore, rough=0.6, emis=forza)


def lucido(nome):
    return mat(nome, 0.28, 0.35)


def smussato(w, h, r, n=4):
    """Rettangolo antiorario con gli angoli tondi, centrato nell'origine."""
    p = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        p += cerchio(r, n + 1, sx * (w / 2 - r), sy * (h / 2 - r), a0, a0 + 90)
    return p


def fascia(fuori, dentro_, z):
    """Striscia piatta fra due contorni con lo stesso numero di punti."""
    n = len(fuori)
    v = [(x, y, z) for x, y in fuori] + [(x, y, z) for x, y in dentro_]
    return v, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]


def verso(pos, dita, palmo):
    """Riferimento della mano: +Z verso le dita, -Y dalla parte del palmo."""
    z = Vector(dita).normalized()
    y = -Vector(palmo)
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z)
    return T(pos) @ Matrix((x, y, z)).transposed().to_4x4()


def archi(c, M, raggi, a0, a1, sp=0.016, nome="calda"):
    """Archetti chiari: il segno del suono o del movimento."""
    for r in raggi:
        pti = [M @ Vector((r * math.cos(rad(a0 + (a1 - a0) * k / 6)), 0, r * math.sin(rad(a0 + (a1 - a0) * k / 6)))) for k in range(7)]
        c.aggiungi(*tubo(pti, [sp * q for q in (0.35, 0.8, 1, 1, 1, 0.8, 0.35)], 5), luminoso("segno_" + nome, nome, 1.0), contorno=False)


def libro(c, M, w, d, h, col, fregi=True):
    """Libro coricato: dorso verso -Y, pagine sugli altri lati, origine al centro della base."""
    m = mat(col)
    c.aggiungi(*scatola(w - 0.03, d - 0.03, h - 0.02), mat("carta"), M=M @ T((0, 0.0, h / 2)))
    c.aggiungi(*blocco(w, d, h * 0.16, 0.008), m, M=M @ T((0, 0, h * 0.08)))
    c.aggiungi(*blocco(w, d, h * 0.16, 0.008), m, M=M @ T((0, 0, h * 0.92)))
    c.aggiungi(*blocco(w, h * 0.22, h, 0.010), m, M=M @ T((0, -d / 2 + h * 0.05, h / 2)))
    if fregi:
        o = mat("ottone", 0.5)
        for s in (-1, 1):
            c.aggiungi(*scatola(0.022, 0.012, h * 0.98), o, M=M @ T((s * w * 0.30, -d / 2 - h * 0.062, h / 2)), contorno=False)
        a, b = smussato(w * 0.76, d * 0.66, 0.02, 1), smussato(w * 0.70, d * 0.58, 0.02, 1)
        c.aggiungi(*fascia(a, b, h + 0.002), o, M=M @ T((0, d * 0.03, 0)), contorno=False)


# ---------------------------------------------------------------------------
# PERSONAGGI: il viso e la mano sono comuni a Medusa e al direttore
# ---------------------------------------------------------------------------
def manina(c, M, curva, s, pelle, k=1.0, apri=0.0):
    """Mano a cinque dita. Dita verso +Z, palmo verso -Y, pollice dalla parte -s*X.
    curva = piega di pollice, indice, medio, anulare, mignolo (0 teso, 1 chiuso)."""
    M = M @ Sc(k, k, k)
    c.aggiungi(*blocco(0.074, 0.032, 0.078, 0.012), pelle, M=M @ T((0, 0, 0.036)))
    for i, (x, l) in enumerate(((0.029, 0.066), (0.010, 0.074), (-0.010, 0.069), (-0.028, 0.054))):
        a = rad(100) * curva[i + 1]
        b = Vector((-s * x, 0, 0.066))
        la = rad(9 * apri) * (1.5 - i) * -s
        d1 = Vector((math.sin(la) * math.cos(a), -math.sin(a), math.cos(a) * math.cos(la)))
        d2 = Vector((math.sin(la) * math.cos(a), -math.sin(1.9 * a), math.cos(1.9 * a)))
        q = b + d1 * l * 0.55
        c.aggiungi(*tubo([M @ b, M @ q, M @ (q + d2 * l * 0.5)], [0.0125 * k, 0.0125 * k, 0.0095 * k], 5), pelle)
    a = curva[0]
    p0 = Vector((-s * 0.030, -0.002, 0.018))
    p1 = p0 + Vector((-s * (0.034 - 0.018 * a), -0.022 * a, 0.022))
    p2 = p1 + Vector((-s * (0.014 - 0.040 * a), -0.024 * a, 0.030))
    c.aggiungi(*tubo([M @ p0, M @ p1, M @ p2], [0.014 * k, 0.013 * k, 0.010 * k], 5), pelle)


def viso(c, M, a, b, h, pelle, p, naso="lungo", ciglia_col="inchiostro", labbra="bordeaux"):
    """Testa a ellissoide (semiassi a, b, h) che guarda verso -Y, con i lineamenti in rilievo.
    p: occhi (apertura), sguardo (dx, dz), ciglia (gradi, + = severe), su (alza le ciglia),
    bocca (apertura), larga, sorriso (curva), lingua, guance (gonfie), felice (occhi ad arco)."""
    def sup(x, z, fuori=0.0):
        y = -b * math.sqrt(max(0.05, 1 - (x / a) ** 2 - (z / h) ** 2))
        return Vector((x, y - fuori, z))
    ne, bi = mat("inchiostro", 0.4), mat("bianco", 0.4)
    c.aggiungi(*sfera(12, 9), pelle, M=M @ Sc(a, b, h))
    ap, fel = p.get("occhi", 1.0), p.get("felice", False)
    gx, gz = p.get("sguardo", (0, 0))
    r = a * 0.27
    zo = h * 0.03
    for s in (-1, 1):
        x = s * a * 0.40
        c.aggiungi(*sfera(6, 5, a * 0.17), pelle, M=M @ T((s * a * 0.98, 0.01, 0)) @ Sc(0.6, 0.8, 1.3))
        Mo = M @ T(sup(x, zo, -r * 0.25))
        ka = 0.001 if fel else 1.0
        c.aggiungi(*sfera(8, 5, r), bi, M=Mo @ Sc(ka, 0.55 * ka, 1.12 * ap * ka), contorno=False)
        c.aggiungi(*sfera(8, 4, r * 0.52), ne, M=Mo @ T((gx * r * 0.42, -r * 0.40 * ka, gz * r * 0.45)) @ Sc(ka, 0.5 * ka, 1.15 * min(1, ap + 0.15) * ka), contorno=False)
        c.aggiungi(*sfera(4, 3, r * 0.15), bi, M=Mo @ T((gx * r * 0.42 + r * 0.16, -r * 0.66 * ka, gz * r * 0.45 + r * 0.22)) @ Sc(ka, 0.5 * ka, ka), contorno=False)
        # palpebra: una riga scura sopra l'occhio, che diventa un arco quando l'occhio ride
        alt = r * (0.55 if fel else 0.42)
        z0 = zo + (-0.25 * r if fel else r * (1.05 * ap - 0.42))
        pti = [M @ (sup(x + r * 1.05 * q, z0 + alt * (1 - q * q), r * (0.12 + 0.26 * (1 - q * q)))) for q in (-1, -0.5, 0, 0.5, 1)]
        c.aggiungi(*tubo(pti, [r * 0.10, r * 0.15, r * 0.16, r * 0.15, r * 0.10], 4), ne, contorno=False)
        zc = zo + r * (1.60 + p.get("su", 0.0) * 0.8)
        g = math.tan(rad(p.get("ciglia", 0)))
        pti = [M @ sup(x + s * r * q, zc + g * r * q + 0.18 * r * (1 - q * q), r * 0.10) for q in (-1, 0, 1)]
        c.aggiungi(*tubo(pti, [r * 0.20, r * 0.17, r * 0.08], 4), mat(ciglia_col), contorno=False)
        gu = p.get("guance", 0.0)
        c.aggiungi(*sfera(7, 4, a * 0.24), mat("guance"), M=M @ T(sup(s * a * 0.58, -h * 0.30, -a * (0.12 - 0.10 * gu))) @ Sc(1 + 0.35 * gu, 0.35 + 0.8 * gu, 0.75 + 0.45 * gu), contorno=False)
    if naso == "lungo":
        c.aggiungi(*tubo([M @ sup(0, h * 0.16, -0.004), M @ sup(0, -h * 0.06, a * 0.16), M @ sup(0, -h * 0.20, a * 0.20), M @ sup(0, -h * 0.25, 0.0)],
                         [a * 0.07, a * 0.10, a * 0.13, a * 0.07], 6), mat("pelle_scura"), contorno=False)
    else:
        c.aggiungi(*sfera(8, 6, a * 0.30), mat("guance"), M=M @ T(sup(0, -h * 0.14, a * 0.14)), contorno=False)
    # bocca: apertura scura, lingua, labbra
    zb, lar, bo, so = -h * 0.56, a * 0.34 * p.get("larga", 1.0), p.get("bocca", 0.0), p.get("sorriso", 0.0)
    kb = max(bo, 0.001)
    c.aggiungi(*sfera(10, 6), mat("bocca"), M=M @ T(sup(0, zb, -0.002)) @ Sc(lar * (0.95 if bo else 0.001), 0.013 if bo else 0.0001, h * 0.24 * kb), contorno=False)
    kl = 1.0 if p.get("lingua") else 0.001
    c.aggiungi(*sfera(8, 5), mat("lingua"), M=M @ T(sup(lar * 0.55, zb - h * 0.075, 0.008 * kl - 0.01 * (1 - kl))) @ Ry(-18) @ Sc(a * 0.13 * kl, 0.014 * kl, h * 0.14 * kl), contorno=False)
    q5 = (-1, -0.6, 0, 0.6, 1)
    sopra = [M @ sup(lar * q, zb + so * h * 0.10 * (q * q - 0.5) + h * 0.22 * bo * math.sqrt(1 - q * q * 0.98), 0.004) for q in q5]
    sotto = [M @ sup(lar * q, zb + so * h * 0.10 * (q * q - 0.5) - h * 0.22 * bo * math.sqrt(1 - q * q * 0.98) - 0.005 * (1 - abs(q)), 0.004) for q in q5]
    for pti, g in ((sopra, 1.0), (sotto, 1.25)):
        c.aggiungi(*tubo(pti, [a * q * g for q in (0.022, 0.045, 0.050, 0.045, 0.022)], 4), mat(labbra), contorno=False)
    return sup


_CHIUSA = (0.9, 0.05, 1, 1, 1)
_TESA = (0.1, 0.0, 0.0, 0.0, 0.05)
_MORBIDA = (0.3, 0.25, 0.3, 0.35, 0.4)
_PIZZICO = (0.6, 0.45, 0.45, 0.55, 0.6)
# mani: (polso, direzione delle dita, palmo, piega delle dita, apertura); prima quella a sinistra dello schermo
POSE_MEDUSA = {
    "silenzio": dict(mani=(((-0.185, -0.05, 0.965), (0.75, -0.35, -0.55), (0.6, 0.8, 0.2), _MORBIDA, 0),
                           ((0.034, -0.225, 1.185), (-0.12, 0.02, 1), (0, 1, 0), _CHIUSA, 0)),
                     viso=dict(occhi=0.80, ciglia=24, su=-0.15, sorriso=-0.8, larga=0.7, sguardo=(0, -0.2)), testa=(6, 0, 0)),
    "concentrata": dict(mani=(((-0.125, -0.235, 1.045), (0.75, -0.55, 0.30), (0.5, 0.2, -0.7), _PIZZICO, 0),
                              ((0.125, -0.235, 1.085), (-0.75, -0.55, 0.30), (-0.5, 0.2, -0.7), _PIZZICO, 0)),
                        tessera=((0.0, -0.345, 1.05), 6), viso=dict(occhi=0.70, ciglia=14, sorriso=0.5, larga=0.9, lingua=True, sguardo=(0, -0.7)),
                        testa=(14, 9, 0), lean=5),
    "soffia": dict(mani=(((-0.115, -0.24, 1.075), (0.80, -0.60, 0.0), (0, 0, 1), _TESA, 0),
                         ((0.150, -0.215, 1.235), (-0.25, -0.65, 0.75), (-0.9, 0.1, 0.0), (0.2, 0.15, 0.15, 0.2, 0.25), 0)),
                   tessera=((-0.005, -0.325, 1.095), 0), viso=dict(occhi=0.45, ciglia=-6, su=0.25, bocca=0.42, larga=0.42, guance=1.0, sguardo=(-0.2, -0.6)),
                   testa=(10, -4, 0), lean=7),
    "orecchie": dict(mani=(((-0.200, -0.045, 1.375), (0.22, -0.05, 1), (1, 0, 0), _TESA, 0.3),
                           ((0.200, -0.045, 1.375), (-0.22, -0.05, 1), (-1, 0, 0), _TESA, 0.3)),
                     viso=dict(felice=True, ciglia=-14, su=0.35, sorriso=2.2, larga=1.25, bocca=0.28, guance=0.35), testa=(2, 6, 0), ricci=1.15),
    "esulta": dict(mani=(((-0.300, -0.05, 1.585), (-0.28, 0, 1), (0, -1, 0), _TESA, 1.0),
                         ((0.300, -0.05, 1.585), (0.28, 0, 1), (0, -1, 0), _TESA, 1.0)),
                   viso=dict(occhi=1.15, ciglia=-16, su=0.55, sorriso=3.2, larga=1.3, bocca=0.62, sguardo=(0, 0.2)), testa=(-6, 0, 0), lean=-4, ricci=1.3),
    "disperata": dict(mani=(((-0.170, -0.105, 1.445), (0.35, 0.10, 0.9), (0.8, 0.6, 0), _MORBIDA, 0.8),
                            ((0.170, -0.105, 1.445), (-0.35, 0.10, 0.9), (-0.8, 0.6, 0), _MORBIDA, 0.8)),
                      viso=dict(occhi=1.05, ciglia=-30, su=0.35, sorriso=-2.0, larga=0.85, bocca=0.75, sguardo=(0, 0.3)), testa=(4, -8, 0), lean=3, ricci=0.9, cade=1.0),
}
VITA = 0.80            # quota a cui si taglia il mezzo busto


def medusa(posa="silenzio", intera=False):
    """Medusa Silenzi, la bibliotecaria. Mezzo busto (origine sotto la vita) o figura intera con le
    pantofole a forma di gatto. Guarda verso -Y; altezza 1,7 circa."""
    p = POSE_MEDUSA[posa]
    c = Costruttore()
    ve, av, ne, pe = mat("bottiglia"), mat("avorio"), mat("inchiostro", 0.45), mat("pelle")
    mo = mat("montatura", 0.35, 0.3)
    Mb = attorno((0, 0, VITA), Rx(p.get("lean", 0)))
    # --- abito: stretto e dritto come un segnalibro
    prof = [(VITA, 0.118), (0.92, 0.112), (1.05, 0.135), (1.15, 0.150), (1.205, 0.118), (1.24, 0.060)]
    c.aggiungi(*tornio(prof, 12), ve, M=Mb @ Sc(1, 0.78, 1))
    c.aggiungi(*anello(0.895, 0.119, 0.925, 0.119, 12, sopra=True, sotto=True), mat("bordeaux"), M=Mb @ Sc(1, 0.79, 1), contorno=False)
    if intera:
        c.aggiungi(*tornio([(0.13, 0.215), (0.16, 0.222), (0.45, 0.165), (VITA + 0.004, 0.119)], 12), ve, M=Sc(1, 0.80, 1))
        c.aggiungi(*anello(0.165, 0.2235, 0.20, 0.2165, 12, sopra=True, sotto=True), mat("bottiglia_chiara"), M=Sc(1, 0.80, 1), contorno=False)
        for s in (-1, 1):
            pantofola(c, T((s * 0.095, -0.05, 0)) @ Rz(s * 10))
            c.aggiungi(*asta((s * 0.085, 0.0, 0.08), (s * 0.08, 0.0, 0.20), 0.032, 6), mat("inchiostro"))
    # bottoni e colletto a due punte
    for z, r in ((1.145, 0.150), (1.095, 0.142), (1.045, 0.134), (0.99, 0.124), (0.94, 0.114), (0.855, 0.1155)):
        c.aggiungi(*sfera(5, 3, 0.0125), mo, M=Mb @ T((0, -r * 0.78 * 0.975, z)), contorno=False)
    c.aggiungi(*anello(1.205, 0.082, 1.262, 0.060, 10, sopra=True, sotto=True), av, M=Mb)
    for s in (-1, 1):
        v = [(s * 0.004, -0.088, 1.232), (s * 0.075, -0.052, 1.232), (s * 0.092, -0.100, 1.166), (s * 0.034, -0.126, 1.150)]
        v += [(x, y + 0.018, z) for x, y, z in v]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        c.aggiungi(v, f if s < 0 else [fa[::-1] for fa in f], av, M=Mb)
    c.aggiungi(*sfera(8, 5, 0.020), mat("bordeaux", 0.3), M=Mb @ T((0, -0.118, 1.205)) @ Sc(1, 0.6, 1.25), contorno=False)
    # --- testa
    pi, ro, im = p.get("testa", (0, 0, 0))
    a, b, h = 0.148, 0.150, 0.182
    Mt = Mb @ T((0, -0.015, 1.265)) @ Rz(im) @ Ry(ro) @ Rx(pi) @ T((0, 0, 0.165))
    c.aggiungi(*tubo([Mb @ Vector((0, 0, 1.22)), Mt @ Vector((0, 0.02, -0.10))], 0.043, 8), pe)
    sup = viso(c, Mt, a, b, h, pe, p["viso"])
    # occhiali a mezzaluna, calati sul naso
    for s in (-1, 1):
        q = [(s * (0.060 + 0.045 * math.cos(rad(t))), -0.012 + 0.044 * math.sin(rad(t))) for t in (180, 210, 240, 270, 300, 330, 360, 360, 270, 180)]
        q = q[:7] + [(s * 0.060, -0.012), q[0]]
        c.aggiungi(*tubo([Mt @ sup(x, z, 0.022) for x, z in q], 0.0062, 4), mo, contorno=False)
        c.aggiungi(*tubo([Mt @ sup(s * 0.105, -0.012, 0.022), Mt @ Vector((s * 0.150, -0.01, 0.012))], 0.005, 4), mo, contorno=False)
        # catenella
        c.aggiungi(*tubo([Mt @ Vector((s * 0.152, -0.01, 0.01)), Mt @ Vector((s * 0.158, -0.035, -0.10)), Mb @ Vector((s * 0.105, -0.075, 1.225))], 0.0042, 3), mo, contorno=False)
    c.aggiungi(*tubo([Mt @ sup(-0.015, -0.012, 0.024), Mt @ sup(0, -0.004, 0.036), Mt @ sup(0.015, -0.012, 0.024)], 0.006, 5), mo, contorno=False)
    # --- capelli: calotta, crocchia infilzata dalla matita, riccioli a serpentina
    c.aggiungi(*sfera(10, 7), ne, M=Mt @ T((0, 0.040, 0.050)) @ Sc(a * 1.10, b * 1.02, h * 0.98))
    for s in (-1, 1):                                   # riga in mezzo: due onde sulla fronte
        c.aggiungi(*tubo([Mt @ sup(s * 0.004, h * 0.93, 0.0), Mt @ sup(s * 0.060, h * 0.82, 0.002), Mt @ sup(s * 0.112, h * 0.50, 0.0), Mt @ Vector((s * 0.148, -0.035, 0.0))],
                         [0.024, 0.032, 0.030, 0.018], 6), ne)
    Mc = Mt @ T((0, 0.045, h * 1.02)) @ Rx(-6)
    c.aggiungi(*tornio([(0, 0.075), (0.028, 0.092), (0.055, 0.078), (0.085, 0.072), (0.110, 0.045), (0.140, 0.030), (0.155, 0)], 8), ne, M=Mc)
    Mm = Mc @ T((0, -0.045, 0.060)) @ Ry(62)
    c.aggiungi(*cilindro(6, 0.0145, None, 0.27), mat("petrolio"), M=Mm)
    c.aggiungi(*cilindro(6, 0.0145, 0.003, 0.045), mat("legno"), M=Mm @ T((0, 0, 0.1575)))
    c.aggiungi(*cilindro(6, 0.0155, None, 0.03), mat("bordeaux"), M=Mm @ T((0, 0, -0.15)))
    kr, cade = p.get("ricci", 1.0), p.get("cade", 0.0)
    for i, g in enumerate((-30, 30, -62, 62, -93, 93, -124, 124)):
        s = 1 if g > 0 else -1
        u = Vector((math.sin(rad(g)), 0.0, math.cos(rad(g))))
        o = Vector((u.x * a * 0.95, 0.055, 0.045 + u.z * h * 0.88))
        n = Vector((-u.z, 0, u.x)) * s
        L = (0.150 if abs(g) < 70 else 0.185) * kr
        pti = []
        for k in range(7):                              # esse ampia, con la punta che si arriccia
            t = k / 6
            onda = 0.050 * math.sin(2 * math.pi * 1.15 * t) * (0.55 + 0.6 * t)
            q = o + u * L * t + n * onda + Vector((0, -0.055 * t, -0.11 * t * t * (0.35 + 1.5 * cade)))
            pti.append(Mt @ q)
        c.aggiungi(*tubo(pti, [0.029, 0.028, 0.026, 0.024, 0.021, 0.017, 0.006], 5), ne if i % 4 < 2 else mat("riccio", 0.45))
    # --- braccia
    for i, s in enumerate((-1, 1)):
        pos, dita, palmo, curva, apri = p["mani"][i]
        spalla = Mb @ Vector((s * 0.132, 0.0, 1.150))
        polso = Vector(pos)
        alto = pos[2] > 1.30
        gom, polso = ik(spalla, polso, 0.225, 0.215, (s, 0.05 if alto else 0.25, -0.5 if alto else -0.8))
        c.aggiungi(*sfera(7, 4, 0.050), ve, M=T(spalla))
        c.aggiungi(*tubo([spalla, gom, polso], [0.045, 0.040, 0.033], 7), ve)
        d = (polso - gom).normalized()
        c.aggiungi(*tubo([polso - d * 0.012, polso + d * 0.016], [0.040, 0.043], 7), av)
        manina(c, verso(polso + d * 0.010, dita, palmo), curva, s, pe, 1.22, apri)
    # --- la tessera che tiene in mano (nelle altre pose è nascosta nel busto)
    te = p.get("tessera")
    Mte = T(te[0]) @ Ry(te[1]) if te else T((0, 0, 1.0)) @ Sc(0.001, 0.001, 0.001)
    c.aggiungi(*blocco(0.072, 0.024, 0.135, 0.006), mat("legno"), M=Mte @ T((0, 0, 0.067)), contorno=False)
    c.aggiungi(*scatola(0.050, 0.003, 0.006), mat("legno_scuro"), M=Mte @ T((0, -0.013, 0.067)), contorno=False)
    c.contorna(SP_PERS)
    return c.trasforma(T((0, 0, -(0 if intera else VITA))))


def pantofola(c, M):
    """Pantofola a forma di gatto: muso sulla punta, orecchie, baffi e codina."""
    g, s2 = mat("grigio"), mat("avorio")
    c.aggiungi(*sfera(7, 4), g, M=M @ T((0, 0, 0.045)) @ Sc(0.062, 0.115, 0.045))
    c.aggiungi(*sfera(7, 4), g, M=M @ T((0, -0.085, 0.060)) @ Sc(0.066, 0.055, 0.055))
    c.aggiungi(*sfera(6, 3), s2, M=M @ T((0, -0.132, 0.048)) @ Sc(0.030, 0.016, 0.018), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*cilindro(4, 0.024, 0.002, 0.045), g, M=M @ T((s * 0.038, -0.075, 0.118)) @ Ry(s * 12) @ Rz(45))
        c.aggiungi(*sfera(4, 3, 0.011), mat("inchiostro"), M=M @ T((s * 0.026, -0.133, 0.074)), contorno=False)
    c.aggiungi(*sfera(5, 3, 0.009), mat("rosa"), M=M @ T((0, -0.147, 0.056)), contorno=False)
    c.aggiungi(*tubo([M @ Vector(q) for q in ((0, 0.10, 0.05), (0.02, 0.15, 0.08), (0.0, 0.165, 0.13), (-0.03, 0.15, 0.16))], [0.016, 0.015, 0.014, 0.008], 4), g)


def mano(posa="posa"):
    """La mano di Medusa vista dall'alto, con la manica verde: dita verso +Y, polso verso chi gioca.
    «posa» pizzica una tessera (la tessera la disegna il canvas, il punto di presa è (0,10; 0,58)); «aperta»
    dà il colpetto. Lunga 1,1 circa."""
    c = Costruttore()
    pe, un = mat("pelle"), mat("bordeaux", 0.35)
    ap = posa == "aperta"
    zd = 0.13
    c.aggiungi(*blocco(0.27, 0.27, 0.10, 0.035), pe, M=T((0, 0.02, zd)))
    punte = {
        False: (((0.085, 0.12), (0.020, 0.36), (0.045, 0.580)), ((0.030, 0.14), (-0.070, 0.35), (-0.075, 0.51)), ((-0.040, 0.14), (-0.145, 0.29), (-0.170, 0.42)), ((-0.100, 0.12), (-0.205, 0.21), (-0.250, 0.30))),
        True: (((0.095, 0.12), (0.135, 0.30), (0.165, 0.46)), ((0.032, 0.14), (0.045, 0.35), (0.055, 0.54)), ((-0.035, 0.14), (-0.055, 0.34), (-0.070, 0.51)), ((-0.100, 0.12), (-0.150, 0.26), (-0.190, 0.39))),
    }[ap]
    for i, pti in enumerate(punte):
        z = (zd, zd + (0.03 if ap else 0.10), zd + (0.02 if ap else (0.02 if i < 2 else -0.02)))
        q = [Vector((x, y, w)) for (x, y), w in zip(pti, z)]
        r = 0.041 - 0.004 * (i == 3)
        c.aggiungi(*tubo(q, [r, r, r * 0.78], 7), pe)
        d = (q[2] - q[1]).normalized()
        c.aggiungi(*sfera(6, 4), un, M=T(q[2] - d * 0.018 + Vector((0, 0, r * 0.62))) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4() @ Sc(0.022, 0.036, 0.012), contorno=False)
    # il pollice è verso il centro dello schermo: nella posa va incontro all'indice
    po = [(0.10, -0.05, zd), (0.20, 0.10, zd + 0.02), (0.275, 0.24, zd + 0.02)] if ap else [(0.10, -0.05, zd), (0.265, 0.21, zd + 0.03), (0.165, 0.500, zd + 0.01)]
    c.aggiungi(*tubo(po, [0.050, 0.044, 0.032], 7), pe)
    # polsino avorio e manica verde con il bottone d'ottone
    c.aggiungi(*tubo([(0, -0.09, zd), (0, -0.16, zd + 0.005)], [0.100, 0.092], 9, piatto=0.7), pe)
    c.aggiungi(*tubo([(0, -0.14, zd), (0, -0.215, zd + 0.01)], [0.130, 0.140], 10, piatto=0.8), mat("avorio"))
    c.aggiungi(*tubo([(0, -0.20, zd + 0.01), (0, -0.36, zd + 0.03), (0, -0.58, zd + 0.06)], [0.145, 0.150, 0.185], 10, piatto=0.8), mat("bottiglia"))
    c.aggiungi(*tubo([(0, -0.535, zd + 0.053), (0, -0.565, zd + 0.058)], [0.186, 0.190], 10, piatto=0.8), mat("bottiglia_chiara"), contorno=False)
    c.aggiungi(*sfera(8, 4, 0.024), lucido("ottone"), M=T((0.045, -0.25, zd + 0.125)), contorno=False)
    return c.contorna(0.013).appoggia()


POSE_DIRETTORE = {
    # la lanterna sta sempre nella mano a destra dello schermo
    "sorpreso": dict(mani=(((-0.300, -0.17, 1.13), (-0.25, -0.1, 1), (0.2, -1, 0), _TESA, 1.0), ((0.385, -0.26, 1.10), (-0.1, -0.6, 0.35), (0, 0.4, -1), (0.8, 0.8, 0.8, 0.8, 0.8), 0)),
                     viso=dict(occhi=1.25, ciglia=-18, su=0.55, bocca=0.75, larga=0.7, sguardo=(0, 0)), testa=(-4, 5, 0), lean=-5),
    "severo": dict(mani=(((-0.265, -0.33, 0.98), (0.05, -0.12, 1), (0.5, 0.9, 0), _CHIUSA, 0), ((0.365, -0.17, 0.80), (0.1, -0.7, -0.2), (0, 0.4, -1), (0.8, 0.8, 0.8, 0.8, 0.8), 0)),
                   viso=dict(occhi=0.80, ciglia=26, su=-0.05, sorriso=-1.5, larga=0.9, sguardo=(-0.3, 0)), testa=(4, -5, 0), lean=4),
}


def direttore(posa="sorpreso"):
    """Il direttore in pigiama a righe, berretto da notte e lanterna: apre la porta all'alba."""
    p = POSE_DIRETTORE[posa]
    c = Costruttore()
    av, pt, pe = mat("avorio"), mat("petrolio"), mat("pelle")
    bi = materiale("canizie", "#C9C3BA")
    Mb = attorno((0, 0, 0.55), Rx(p["lean"]))

    def righe(v, f, M):
        """Alterna i due colori spicchio per spicchio (le righe del pigiama)."""
        n = 16
        lati = [fa for fa in f if len(fa) == 4]
        c.aggiungi(v, [fa for i, fa in enumerate(lati) if (i % n) % 2 == 0] + [fa for fa in f if len(fa) != 4], av, M=M)
        c.aggiungi(v, [fa for i, fa in enumerate(lati) if (i % n) % 2 == 1], pt, M=M)

    righe(*tornio([(0.47, 0.235), (0.60, 0.270), (0.78, 0.262), (0.95, 0.215), (1.04, 0.150), (1.08, 0.080)], 16), Mb @ Sc(1, 0.86, 1))
    for s in (-1, 1):
        anca, pie = Vector((s * 0.115, 0, 0.55)), Vector((s * 0.135, 0, 0.10))
        for k in range(4):                              # gambe a fasce
            c.aggiungi(*tubo([anca.lerp(pie, k / 4), anca.lerp(pie, (k + 1) / 4)], [0.105 - 0.004 * k] * 2, 9), av if k % 2 else pt)
        c.aggiungi(*sfera(10, 6), mat("bordeaux"), M=T((s * 0.145, -0.06, 0.055)) @ Sc(0.078, 0.140, 0.055))
        # colletto
        v = [(s * 0.006, -0.105, 1.075), (s * 0.090, -0.070, 1.070), (s * 0.125, -0.150, 0.985), (s * 0.040, -0.180, 0.965)]
        v += [(x, y + 0.02, z) for x, y, z in v]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        c.aggiungi(v, f if s < 0 else [fa[::-1] for fa in f], pt, M=Mb)
    for z, r in ((0.90, 0.228), (0.79, 0.260), (0.68, 0.268), (0.58, 0.266)):
        c.aggiungi(*sfera(6, 4, 0.017), mat("bordeaux"), M=Mb @ T((0, -r * 0.86, z)), contorno=False)
    pi, ro, im = p["testa"]
    a, b, h = 0.175, 0.165, 0.180
    Mt = Mb @ T((0, -0.02, 1.07)) @ Rz(im) @ Ry(ro) @ Rx(pi) @ T((0, 0, 0.165))
    sup = viso(c, Mt, a, b, h, pe, p["viso"], naso="tondo", ciglia_col="grigio_scuro", labbra="pelle_scura")
    for s in (-1, 1):                                   # baffoni e ciuffi bianchi
        c.aggiungi(*tubo([Mt @ sup(s * 0.004, -h * 0.33, 0.014), Mt @ sup(s * 0.050, -h * 0.36, 0.020), Mt @ sup(s * 0.105, -h * 0.40, 0.014), Mt @ sup(s * 0.140, -h * 0.22, 0.020)],
                         [0.018, 0.026, 0.020, 0.006], 6), bi)
        c.aggiungi(*ico(1, 0.055), bi, M=Mt @ T((s * a * 0.97, 0.05, 0.035)) @ Sc(0.7, 1, 1.1))
    # berretto da notte con la punta che ricade e il fiocco
    be, or_ = mat("bottiglia_chiara"), mat("bottiglia")
    Mc = Mt @ T((0, 0.02, h * 0.50)) @ Rx(-10)
    c.aggiungi(*anello(-0.015, a * 0.99, 0.045, a * 0.99, 14, sopra=True, sotto=True), or_, M=Mc @ Sc(1.03, 1, 1))
    c.aggiungi(*tubo([Mc @ Vector(q) for q in ((0, 0, 0.04), (0.005, 0, 0.11), (0.05, 0.0, 0.185), (0.14, -0.01, 0.20), (0.215, -0.03, 0.13))], [a * 0.95, a * 0.82, a * 0.56, a * 0.34, a * 0.14], 10), be)
    c.aggiungi(*ico(1, 0.042), mat("bordeaux"), M=Mc @ T((0.225, -0.035, 0.095)))
    for i, s in enumerate((-1, 1)):
        pos, dita, palmo, curva, apri = p["mani"][i]
        spalla = Mb @ Vector((s * 0.190, 0.0, 0.955))
        gom, polso = ik(spalla, pos, 0.215, 0.205, (s, 0.2, -0.8))
        c.aggiungi(*sfera(8, 5, 0.076), pt, M=T(spalla))
        pti = [spalla, spalla.lerp(gom, 0.5), gom, gom.lerp(polso, 0.5), polso]
        for k in range(4):
            c.aggiungi(*tubo(pti[k:k + 2], [0.070 - 0.004 * k] * 2, 8), pt if k % 2 else av)
        d = (polso - gom).normalized()
        Mm = verso(polso + d * 0.008, dita, palmo)
        manina(c, Mm, curva, s, pe, 1.35, apri)
        if i == 1:                                      # lanterna appesa alle dita, sempre dritta
            q = Mm @ Vector((0, -0.045, 0.105))
            lanterna(c, T((q.x, q.y, q.z - 0.345)))
    c.contorna(SP_PERS)
    return c


def lanterna(c, M):
    ot = lucido("ottone")
    c.aggiungi(*tornio([(0, 0.075), (0.03, 0.080), (0.045, 0.060)], 8), ot, M=M)
    c.aggiungi(*tornio([(0.045, 0.052), (0.10, 0.064), (0.165, 0.052)], 8), luminoso("lanterna", "calda", 1.6), M=M)
    c.aggiungi(*tornio([(0.165, 0.066), (0.185, 0.070), (0.225, 0.028), (0.245, 0.030), (0.25, 0)], 8), ot, M=M)
    for k in range(4):
        c.aggiungi(*asta(Rz(90 * k) @ Vector((0.068, 0, 0.04)), Rz(90 * k) @ Vector((0.062, 0, 0.17)), 0.007, 4), ot, M=M, contorno=False)
    c.aggiungi(*tubo([(0.065 * math.cos(rad(t)), 0, 0.235 + 0.110 * math.sin(rad(t))) for t in range(0, 181, 30)], 0.008, 5), ot, M=M, contorno=False)


# ---------------------------------------------------------------------------
# TOPO DI BIBLIOTECA
# ---------------------------------------------------------------------------
POSE_TOPO = ["cammina_1", "cammina_2", "sorpreso", "dorme"]


def topo(posa="cammina_1"):
    """Topo con gli occhialini e un segnalibro rosso per sciarpa; lungo 0,4 senza la coda. Guarda
    verso -Y: per le quattro direzioni si gira il modello. In «dorme» sta sopra un libro chiuso."""
    c = Costruttore()
    g, ch, ne, ro = mat("topo"), mat("topo_chiaro"), mat("inchiostro", 0.4), mat("rosa")
    sr = mat("segnalibro")
    dorme, sorp = posa == "dorme", posa == "sorpreso"
    f = 1 if posa == "cammina_1" else -1
    z0 = 0.115 if dorme else 0.0
    Mc = T((0, 0.05, z0 + 0.115)) @ Rx(-28 if sorp else 0) @ Rz(0 if dorme else 4 * f)
    if sorp:
        Mc = T((0, 0.05, 0.165)) @ Rx(-30)
    c.aggiungi(*sfera(12, 8), g, M=Mc @ Sc(0.118, 0.165, 0.108))
    # testa grande, un po' alzata perché il muso si legga dall'alto
    Mt = {True: T((0.0, -0.135, z0 + 0.115)) @ Ry(16) @ Rx(-14)}.get(dorme, T((0, -0.135, 0.175)) @ Rz(-3 * f) @ Rx(-26))
    if sorp:
        Mt = T((0, -0.115, 0.285)) @ Rx(-34)
    c.aggiungi(*tornio([(-0.095, 0), (-0.075, 0.062), (-0.01, 0.092), (0.045, 0.074), (0.095, 0.036), (0.112, 0)], 10), g, M=Mt @ Rx(90) @ Sc(1, 0.92, 1))
    c.aggiungi(*sfera(6, 5, 0.021), ro, M=Mt @ T((0, -0.115, 0.004)))
    for s in (-1, 1):
        Mo = Mt @ T((s * 0.076, 0.035, 0.070)) @ Rz(-s * 14) @ Rx(-24 + (8 if sorp else 0))
        c.aggiungi(*cilindro(10, 0.062, None, 0.022), g, M=Mo @ Rx(90))
        c.aggiungi(*cilindro(10, 0.043, None, 0.008), ro, M=Mo @ T((0, -0.013, 0)) @ Rx(90), contorno=False)
        kd = 0.001 if dorme else (1.35 if sorp else 1.0)
        O = Vector((s * 0.037, -0.055, 0.060))
        c.aggiungi(*sfera(8, 5, 0.022), mat("bianco"), M=Mt @ T(O) @ Sc(kd, kd, kd), contorno=False)
        c.aggiungi(*sfera(6, 4, 0.0125), ne, M=Mt @ T(O + Vector((0, -0.013, 0.011) if not sorp else (0, -0.019, 0.017))) @ Sc(kd, kd, kd), contorno=False)
        kp = 1.0 if dorme else 0.001
        c.aggiungi(*tubo([Mt @ (O + Vector((q * 0.020, -0.012, 0.012 - 0.010 * (1 - q * q))) * kp) for q in (-1, 0, 1)], 0.0055 * kp, 4), ne, contorno=False)
        cer = [Mt @ (O + Vector((0.032 * math.cos(rad(t)), -0.006 + 0.022 * -math.sin(rad(t)), 0.006 + 0.026 * math.sin(rad(t))))) for t in range(0, 361, 45)]
        c.aggiungi(*tubo(cer, 0.0062, 4), lucido("ottone"), contorno=False)
        for k in (-1, 1):
            c.aggiungi(*tubo([Mt @ Vector((s * 0.022, -0.10, 0.0)), Mt @ Vector((s * 0.095, -0.105, 0.018 * k))], [0.0035, 0.002], 4), ne, contorno=False)
    # sciarpa: collarino e le due code del segnalibro che svolazzano sul dorso
    Mn = Mt @ T((0, 0.075, -0.020)) @ Rx(58)
    c.aggiungi(*tornio([(-0.022, 0.084), (0.0, 0.098), (0.022, 0.084)], 10), sr, M=Mn)
    on = 0.03 * f if not dorme else 0.01
    base = Mt @ Vector((0.045, 0.085, 0.060))
    alto = 0.265 if sorp else z0 + 0.238
    q = [base, Vector((0.075 + on * 0.3, 0.05, alto)), Vector((0.085 + on, 0.15, alto - 0.015)), Vector((0.075 - on, 0.25, alto - 0.055))]
    v, fa = [], []
    for k, x in enumerate(q):
        v += [x + Vector((-0.028, 0, 0)), x + Vector((0.028, 0, 0)), x + Vector((-0.028, 0, -0.010)), x + Vector((0.028, 0, -0.010))]
    v += [q[3] + Vector((-0.028, 0.035, -0.012)), q[3] + Vector((0.028, 0.035, -0.012)), q[3] + Vector((0, 0.004, -0.003))]
    for k in range(3):
        o = 4 * k
        fa += [[o, o + 1, o + 5, o + 4], [o + 2, o + 6, o + 7, o + 3], [o, o + 4, o + 6, o + 2], [o + 1, o + 3, o + 7, o + 5]]
    fa += [[12, 14, 16], [13, 14, 16][::-1], [12, 13, 14]][:0] + [[12, 18, 16], [18, 13, 17], [12, 13, 18]]
    c.aggiungi(v, fa, sr)
    # zampe
    for i, (sx, y) in enumerate(((-1, -0.075), (1, -0.075), (-1, 0.135), (1, 0.135))):
        passo = 0.045 * f * (1 if i in (0, 3) else -1)
        su = 0.018 if passo < 0 else 0.0
        if sorp and i < 2:
            M = T((sx * 0.125, -0.150, 0.215))
        elif dorme:
            M = T((sx * 0.075, y - 0.10 if i < 2 else y, z0 + 0.018))
        else:
            M = T((sx * 0.092, y + (passo if not sorp else 0.03), 0.018 + (su if not sorp else 0)))
        c.aggiungi(*sfera(7, 5), ro, M=M @ Sc(0.027, 0.042, 0.018))
    # coda: a esse quando cammina, dritta per lo spavento, arrotolata quando dorme
    if dorme:
        coda = [(0.05, 0.20, z0 + 0.03), (0.13, 0.15, z0 + 0.025), (0.165, 0.04, z0 + 0.022), (0.155, -0.06, z0 + 0.022), (0.12, -0.13, z0 + 0.022), (0.08, -0.18, z0 + 0.022)]
    elif sorp:
        coda = [(0, 0.17, 0.08), (0.02, 0.23, 0.12), (-0.03, 0.27, 0.20), (0.03, 0.30, 0.27), (-0.02, 0.33, 0.34), (0.02, 0.36, 0.40)]
    else:
        coda = [(0, 0.19, 0.09), (0.03 * f, 0.26, 0.07), (0.05 * f, 0.33, 0.05), (0.0, 0.40, 0.04), (-0.05 * f, 0.46, 0.045), (-0.03 * f, 0.53, 0.06)]
    c.aggiungi(*tubo(coda, [0.019, 0.017, 0.015, 0.013, 0.011, 0.005], 5), ro)
    # il libro su cui dorme (nelle altre pose è nascosto nel corpo)
    k = 1.0 if dorme else 0.001
    libro(c, (T((0, 0, 0)) if dorme else T((0, 0.05, 0.12))) @ Rz(8) @ Sc(k, k, k), 0.46, 0.60, 0.11, "petrolio")
    c.contorna(0.011)
    return c


def orma():
    """Orma di topo: quattro ditini e il cuscinetto, piatta e chiara (il muso va verso -Y)."""
    c = Costruttore()
    m = materiale("orma", "#C9A98C", rough=0.9)
    c.aggiungi(*piatto(cerchio(0.024, 8), 0.003), m, contorno=False)
    for a in (-60, -20, 20, 60):
        c.aggiungi(*piatto(cerchio(0.0105, 6, 0.042 * math.sin(rad(a)), -0.042 * math.cos(rad(a))), 0.003), m, contorno=False)
    return c


# ---------------------------------------------------------------------------
# BERSAGLI: due stati ciascuno (fermo e attivo) e bordo chiaro
# ---------------------------------------------------------------------------
def gong(attivo=False):
    """Disco d'ottone largo 1 in una cornice di mogano, sdraiato all'indietro come su un leggio
    perché dall'alto si veda la faccia. Batacchio alzato di lato, oppure appoggiato al centro."""
    c = Costruttore()
    mo, ms, ot = mat("mogano_chiaro", 0.5), mat("mogano", 0.5), mat("ottone", 0.32, 0.25)
    M = T((0, -0.30, 0.10)) @ Rx(-52)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.10, 0.10, 1.20, 0.02), mo, M=M @ T((s * 0.62, 0, 0.58)))
        c.aggiungi(*sfera(8, 5, 0.075), lucido("ottone"), M=M @ T((s * 0.62, 0, 1.22)))
        c.aggiungi(*blocco(0.13, 0.95, 0.09, 0.02), ms, M=T((s * 0.62, 0.05, 0.045)))
        c.aggiungi(*asta(M @ Vector((s * 0.62, 0.02, 0.85)), (s * 0.62, 0.45, 0.08), 0.035, 6), ms)
    c.aggiungi(*blocco(1.42, 0.12, 0.11, 0.02), mo, M=M @ T((0, 0, 1.13)))
    c.aggiungi(*blocco(1.30, 0.09, 0.09, 0.02), mo, M=M @ T((0, 0, 0.03)))
    # disco: piatto largo, bordo rialzato, borchia al centro. Da attivo oscilla un poco
    Md = M @ T((0, -0.02, 0.58)) @ (Ry(7) if attivo else Ry(0)) @ Rx(90) @ (Rx(-5) if attivo else Rx(0))
    c.aggiungi(*tornio([(-0.03, 0.47), (0.0, 0.50), (0.05, 0.49), (0.045, 0.43)], 24), ot, M=Md)
    c.aggiungi(*anello(0.046, 0.43, 0.030, 0.40, 24), mat("ottone_scuro", 0.4), M=Md, contorno=False)
    c.aggiungi(*tornio([(0.029, 0.401), (0.042, 0.20), (0.046, 0.17), (0.095, 0.13), (0.115, 0.06), (0.118, 0)], 24), ot, M=Md, contorno=False)
    c.aggiungi(*anello(0.0425, 0.215, 0.0475, 0.170, 24), mat("ottone_scuro", 0.4), M=Md, contorno=False)
    for s in (-1, 1):
        c.aggiungi(*asta(M @ Vector((s * 0.22, -0.02, 1.12)), Md @ Vector((s * 0.22, 0.44, 0.02)), 0.014, 5), mat("avorio"), contorno=False)
    # batacchio
    if attivo:
        a, b = Md @ Vector((0.03, -0.03, 0.20)), Vector((0.66, -0.62, 0.42))
    else:
        a, b = Vector((0.58, -0.42, 0.95)), Vector((0.80, -0.62, 0.36))
    a, b = Vector(a), Vector(b)
    d = (a - b).normalized()
    c.aggiungi(*asta(b, a, 0.026, 7), mat("legno"))
    c.aggiungi(*tornio([(-0.10, 0.06), (-0.06, 0.105), (0.06, 0.105), (0.10, 0.06)], 10), mat("bordeaux"), M=T(a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
    c.contorna(SP_CHIARO, chiaro=True)
    if attivo:
        for a0, a1 in ((20, 70), (110, 160), (200, 250)):
            archi(c, Md @ T((0, 0, 0.10)) @ Rx(-90), (0.60, 0.72), a0, a1, 0.024)
    return c.appoggia()


def campanella(attivo=False):
    """Campanella da banco lucida: cupola d'ottone, base scura e pulsante. Da attiva s'inclina e squilla."""
    c = Costruttore()
    ot = lucido("ottone")
    c.aggiungi(*tornio([(0, 0.32), (0.04, 0.33), (0.075, 0.27), (0.08, 0)], 18), mat("bordeaux", 0.5))
    M = T((0, 0, 0.10)) @ (Ry(9) if attivo else Ry(0)) @ (Rx(6) if attivo else Rx(0))
    c.aggiungi(*tornio([(0, 0.265), (0.03, 0.285), (0.055, 0.270)], 18), ot, M=M)
    c.aggiungi(*tornio([(0.055, 0.270), (0.16, 0.225), (0.24, 0.140), (0.275, 0.05), (0.278, 0)], 18), ot, M=M)
    c.aggiungi(*anello(0.075, 0.2655, 0.105, 0.252, 18), mat("ottone_scuro", 0.4), M=M, contorno=False)
    zp = 0.0 if attivo else 0.045
    c.aggiungi(*cilindro(8, 0.022, None, 0.10), ot, M=M @ T((0, 0, 0.27 + zp)))
    c.aggiungi(*tornio([(0, 0.050), (0.03, 0.062), (0.055, 0.035), (0.06, 0)], 10), mat("avorio", 0.4), M=M @ T((0, 0, 0.30 + zp)))
    # riflesso a spicchio, dipinto: la fa sembrare lucida anche rimpicciolita
    v, f = [], []
    for k in range(5):
        an = rad(118 + 13 * k)
        for z, r in ((0.125, 0.249), (0.185, 0.204)):
            v.append((r * math.cos(an), r * math.sin(an), z + 0.004))
    for k in range(4):
        f.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
    c.aggiungi(v, f, luminoso("riflesso", "bianco", 0.7), M=M, contorno=False)
    c.contorna(SP_CHIARO, chiaro=True)
    if attivo:
        for a0, a1 in ((-28, 28), (152, 208)):
            archi(c, T((0, 0, 0.30)) @ Rx(-68), (0.40, 0.51), a0, a1, 0.021)
    return c


# terre inventate: (longitudine, latitudine, raggio in gradi)
_TERRE = ((-75, 28, 34), (-52, -8, 22), (-60, -34, 20), (10, 40, 26), (30, 12, 24), (25, -22, 18), (85, 48, 38), (118, 22, 24), (135, -28, 20), (170, 50, 18), (-150, 58, 20))


def mappamondo_sfera():
    """La sfera del mappamondo, da sola: l'origine è nel centro e l'asse è +Z, così si può girare."""
    c = Costruttore()
    v, f = sfera(24, 14, 0.40)
    terra, mare = [], []
    for fa in f:
        q = Vector((sum(v[i][0] for i in fa), sum(v[i][1] for i in fa), sum(v[i][2] for i in fa))).normalized()
        dentro_ = False
        for lo, la, r in _TERRE:
            w = Vector((math.cos(rad(la)) * math.cos(rad(lo)), math.cos(rad(la)) * math.sin(rad(lo)), math.sin(rad(la))))
            dentro_ = dentro_ or q.dot(w) > math.cos(rad(r))
        (terra if dentro_ else mare).append(fa)
    c.aggiungi(v, mare, mat("petrolio", 0.45))
    # le terre sporgono appena
    c.aggiungi([tuple(Vector(p) * 1.018) for p in v], terra, mat("ocra", 0.6), contorno=False)
    c.aggiungi(*anello(-0.012, 0.403, 0.012, 0.403, 24), mat("avorio"), contorno=False)
    return c


GLOBO = (0, 0, 0.56)       # centro della sfera sul suo piede
GLOBO_M = T(GLOBO) @ Rx(-24) @ Ry(23)


def mappamondo_base():
    c = Costruttore()
    ot, mo = lucido("ottone"), mat("mogano_chiaro", 0.5)
    c.aggiungi(*tornio([(0, 0.30), (0.05, 0.31), (0.08, 0.22), (0.10, 0.07), (0.16, 0.05)], 14), mo)
    pti = [GLOBO_M @ Vector((0.462 * math.sin(rad(t)), 0, 0.462 * math.cos(rad(t)))) for t in range(0, 181, 18)]
    c.aggiungi(*tubo(pti, 0.030, 6), ot)
    for z in (-1, 1):
        c.aggiungi(*cilindro(8, 0.040, None, 0.10), ot, M=GLOBO_M @ T((0, 0, z * 0.45)))
    return c


def mappamondo(attivo=False):
    """Il mappamondo intero, 0,8 di sfera; da attivo la sfera è girata di mezzo giro e ha i segni del moto."""
    c = mappamondo_base()
    c.unisci(mappamondo_sfera(), M=GLOBO_M @ Rz(150 if attivo else 0))
    c.contorna(SP_CHIARO, chiaro=True)
    if attivo:
        for a in (0, 180):
            archi(c, GLOBO_M @ Rz(a) @ T((0, 0, 0.0)) @ Rx(-90), (0.52, 0.61), -75, -15, 0.022)
    return c


def nota(c, M, doppia=False):
    m = luminoso("segno_calda", "calda", 1.0)
    for x in ((-0.05, 0.07) if doppia else (0,)):
        c.aggiungi(*sfera(8, 5), m, M=M @ T((x, 0, 0)) @ Ry(20) @ Sc(0.050, 0.022, 0.036))
        c.aggiungi(*scatola(0.016, 0.018, 0.20), m, M=M @ T((x + 0.040, 0, 0.10)))
    if doppia:
        c.aggiungi(*scatola(0.137, 0.02, 0.038), m, M=M @ T((0.05, 0, 0.195)))
    else:
        c.aggiungi(*scatola(0.075, 0.02, 0.030), m, M=M @ T((0.070, 0, 0.180)) @ Ry(35))


def grammofono(attivo=False):
    """Grammofono: cassa di mogano, disco nero, braccio d'ottone e tromba a petali bordeaux aperta
    verso l'alto e verso chi gioca. Da attivo la tromba si gonfia e volano le note."""
    c = Costruttore()
    mo, ot = mat("mogano_chiaro", 0.5), lucido("ottone")
    c.aggiungi(*blocco(0.74, 0.62, 0.05, 0.015), mat("mogano"), M=T((0, 0, 0.025)))
    c.aggiungi(*blocco(0.66, 0.54, 0.17, 0.02), mo, M=T((0, 0, 0.13)))
    c.aggiungi(*blocco(0.72, 0.60, 0.04, 0.015), mat("mogano"), M=T((0, 0, 0.235)))
    c.aggiungi(*scatola(0.30, 0.01, 0.07), mat("ottone_scuro", 0.5), M=T((0, -0.272, 0.13)), contorno=False)
    Md = T((-0.06, -0.06, 0.262)) @ Rz(40 if attivo else 0)
    c.aggiungi(*cilindro(20, 0.225, None, 0.022), mat("inchiostro", 0.25), M=Md)
    c.aggiungi(*fascia(cerchio(0.175, 20), cerchio(0.162, 20), 0.0125), mat("grigio_scuro", 0.3), M=Md, contorno=False)
    c.aggiungi(*piatto(cerchio(0.080, 12), 0.013), mat("avorio"), M=Md, contorno=False)
    c.aggiungi(*piatto(cerchio(0.070, 6, a1=180.0), 0.0145), mat("bordeaux"), M=Md, contorno=False)
    # manovella
    c.aggiungi(*tubo([(0.34, 0.05, 0.13), (0.45, 0.05, 0.13), (0.45, -0.07, 0.17)], 0.018, 6), ot)
    c.aggiungi(*sfera(6, 5, 0.032), mat("avorio"), M=T((0.45, -0.10, 0.18)))
    # collo e tromba
    k = 1.12 if attivo else 1.0
    collo = [(0.02, 0.0, 0.32), (0.13, 0.13, 0.34), (0.24, 0.25, 0.42), (0.24, 0.29, 0.56), (0.15, 0.24, 0.68)]
    c.aggiungi(*tubo(collo, [0.018, 0.025, 0.034, 0.044, 0.058], 8), ot)
    d = Vector((-0.42, -0.50, 0.62)).normalized()
    Mt = T(collo[-1]) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    N = 32
    prof = ((-0.02, 0.055, 0), (0.12, 0.10, 0), (0.24, 0.18, 0.04), (0.32, 0.30, 0.10), (0.345, 0.42, 0.20))
    v, est, inn, orlo = [], [], [], []
    for z, r, o in prof:
        for j in range(N):
            a = 2 * math.pi * j / N
            rr = r * k * (1 + o * (abs(math.cos(4 * a)) - 0.55))
            v.append((rr * math.cos(a), rr * math.sin(a), z - 0.12 * o * (1 - abs(math.cos(4 * a)))))
    n = len(v)
    v += [(x * 0.965, y * 0.965, z + 0.014) for x, y, z in v]
    for q in range(len(prof) - 1):
        for j in range(N):
            a, b = q * N + j, q * N + (j + 1) % N
            est.append([a, b, b + N, a + N])
            inn.append([n + b, n + a, n + a + N, n + b + N])
    for j in range(N):
        a, b = 4 * N + j, 4 * N + (j + 1) % N
        orlo.append([a, b, b + n, a + n])
    c.aggiungi(v, est, mat("bordeaux", 0.45), M=Mt)
    c.aggiungi(v, inn[:N * 2], materiale("tromba_fondo", "#4A1820"), M=Mt, contorno=False)
    c.aggiungi(v, [fa for i, fa in enumerate(inn[N * 2:]) if ((i % N + 2) // 4) % 2 == 0], mat("bordeaux", 0.45), M=Mt, contorno=False)
    c.aggiungi(v, [fa for i, fa in enumerate(inn[N * 2:]) if ((i % N + 2) // 4) % 2 == 1], mat("bordeaux_chiaro", 0.45), M=Mt, contorno=False)
    c.aggiungi(v, orlo, mat("ottone", 0.4), M=Mt)
    c.contorna(SP_CHIARO, chiaro=True)
    if attivo:
        for x, y, z, r, dop in ((-0.52, -0.22, 0.95, -14, False), (-0.10, -0.42, 1.20, 12, True), (-0.55, 0.32, 1.25, 8, False)):
            nota(c, T((x, y, z)) @ Rx(-62) @ Ry(r) @ Sc(1.25, 1.25, 1.25), dop)
    return c


def scintilla(c, M, r=0.10, forza=1.5):
    """Stellina a quattro punte: solo per le tessere d'oro."""
    v = [(0, 0, 0.012)]
    for k in range(8):
        q = r if k % 2 == 0 else r * 0.24
        v.append((q * math.cos(rad(45 * k)), q * math.sin(rad(45 * k)), 0))
    c.aggiungi(v, [[0, k + 1, (k + 1) % 8 + 1] for k in range(8)], luminoso("scintilla", "oro", forza), M=M, contorno=False)


TESSERE = ("legno", "avorio", "libro", "pianoforte", "oro")
TS = (0.27, 0.085, 0.52)         # larghezza, spessore, altezza di una tessera


def tessera(serie="legno", brilla=False):
    """Una tessera in piedi, faccia verso -Y. Nel gioco le disegna il canvas come prismi: questi modelli
    fissano proporzioni e colori delle serie; quella d'oro serve da segnaposto."""
    c = Costruttore()
    w, d, h = TS
    M = T((0, 0, h / 2))
    if serie == "legno":
        c.aggiungi(*blocco(w, d, h, 0.016), mat("legno"), M=M)
        for s in (-1, 1):
            c.aggiungi(*scatola(w * 0.68, 0.006, 0.018), mat("legno_scuro"), M=M @ T((0, s * d / 2, 0)), contorno=False)
            for z in (-1, 1):
                c.aggiungi(*cilindro(8, 0.030, None, 0.006), mat("legno_scuro"), M=M @ T((0, s * d / 2, z * h * 0.25)) @ Rx(90), contorno=False)
    elif serie == "avorio":
        c.aggiungi(*blocco(w, d * 0.62, h, 0.014), mat("avorio", 0.35), M=M @ T((0, -d * 0.19, 0)))
        c.aggiungi(*blocco(w, d * 0.40, h, 0.014), mat("bordeaux", 0.4), M=M @ T((0, d * 0.30, 0)))
        for x, z in ((-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)):
            c.aggiungi(*cilindro(8, 0.022, None, 0.006), mat("bordeaux"), M=M @ T((x * w * 0.24, -d / 2, z * h * 0.28)) @ Rx(90), contorno=False)
    elif serie == "libro":
        c.aggiungi(*blocco(w, d, h, 0.020), mat("petrolio"), M=M)
        for z in (-0.36, -0.28, 0.28, 0.36):
            c.aggiungi(*scatola(w * 1.01, d * 1.05, 0.014), mat("ottone", 0.5), M=M @ T((0, 0, z * h)), contorno=False)
        c.aggiungi(*blocco(w * 0.62, 0.008, h * 0.20, 0.003), mat("bordeaux"), M=M @ T((0, -d / 2 - 0.002, 0.02)), contorno=False)
    elif serie == "pianoforte":
        c.aggiungi(*blocco(w, d, h, 0.016), mat("avorio", 0.25), M=M)
        c.aggiungi(*blocco(w * 0.42, d * 1.35, h * 0.58, 0.014), mat("inchiostro", 0.25), M=M @ T((w * 0.12, 0, h * 0.222)))
    else:
        # base ambrata e luce propria gialla: così resta #FFD466 anche sotto le lampade
        mo = luminoso("oro_brilla" if brilla else "oro", "oro", 0.95 if brilla else 0.78)
        mo.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lineare("#5E3804")
        c.aggiungi(*blocco(w * 1.04, d * 1.1, h * 1.03, 0.018), mo, M=M @ T((0, 0, h * 0.015)))
        for s in (-1, 1):
            scintilla(c, M @ T((0, s * (d * 0.55 + 0.004), 0.02)) @ Rx(90 * s) @ Rz(0), 0.085)
        c.mats[-1] = mat("legno_scuro", 0.6)         # la stella è incisa nella faccia
    serie_chiara = serie == "oro"
    c.contorna(0.020 if serie_chiara else 0.012, chiaro=serie_chiara)
    if brilla:
        for x, y, z, r in ((0.30, -0.10, 0.66, 0.17), (-0.32, -0.12, 0.45, 0.13), (-0.12, 0.02, 0.88, 0.10)):
            scintilla(c, T((x, y, z)) @ Rx(20), r, 1.8)
    return c.appoggia()


def stella_oro():
    """La scintilla da sola, per il colpetto riuscito."""
    c = Costruttore()
    scintilla(c, Matrix.Identity(4), 0.17, 1.8)
    return c


def timbro(consumato=False):
    """Timbro della biblioteca: è la vita. Consumato: impugnatura scheggiata e storta, gomma secca."""
    c = Costruttore()
    le = mat("grigio_scuro" if consumato else "bordeaux", 0.45)
    ot = mat("grigio") if consumato else lucido("ottone")
    c.aggiungi(*blocco(0.50, 0.34, 0.06, 0.015), mat("grigio_scuro" if consumato else "inchiostro"), M=T((0, 0, 0.03)))
    c.aggiungi(*blocco(0.54, 0.38, 0.10, 0.025), mat("cartone_scuro" if consumato else "legno_scuro"), M=T((0, 0, 0.11)))
    c.aggiungi(*tornio([(0.155, 0.12), (0.20, 0.125), (0.215, 0.07)], 12), ot)
    M = T((0, 0, 0.21)) @ (Ry(16) if consumato else Ry(0))
    if consumato:
        c.aggiungi(*tornio([(0, 0.055), (0.12, 0.075), (0.20, 0.110), (0.27, 0.115), (0.262, 0.05), (0.24, 0)], 9), le, M=M)
        for a, x in ((10, 0.16), (-20, -0.15)):
            c.aggiungi(*blocco(0.012, 0.10, 0.004, 0.001), mat("inchiostro"), M=T((x, -0.12, 0.163)) @ Rz(a), contorno=False)
        c.aggiungi(*ico(1, 0.045), le, M=T((0.40, -0.12, 0.030)) @ Sc(1.2, 0.8, 0.7))
    else:
        c.aggiungi(*tornio([(0, 0.055), (0.12, 0.070), (0.20, 0.115), (0.29, 0.130), (0.36, 0.095), (0.39, 0)], 14), le, M=M)
        c.aggiungi(*anello(0.13, 0.0765, 0.155, 0.092, 14), lucido("ottone"), M=M, contorno=False)
    return c.contorna(0.018, chiaro=not consumato)


# ---------------------------------------------------------------------------
# OSTACOLI
# ---------------------------------------------------------------------------
ALTO_PONTE = 0.56


def ponte():
    """Ponte di dizionari lungo l'asse X: due pile bordeaux e petrolio con un'asse sopra e un gradino
    di libri a ogni capo. Sotto la luce è larga 1 e il topo ci passa; sopra si cammina a quota ALTO_PONTE."""
    c = Costruttore()
    for s in (-1, 1):
        for i, (col, r) in enumerate((("bordeaux", 1), ("petrolio", -2), ("bordeaux", 1.5))):
            libro(c, T((s * 0.70, 0, 0.163 * i)) @ Rz(r * s), 0.42, 0.74, 0.158, col, fregi=False)
        libro(c, T((s * 1.12, 0, 0)) @ Rz(s * 2), 0.42, 0.66, 0.158, "petrolio", fregi=False)
        libro(c, T((s * 1.10, 0, 0.163)) @ Rz(-s * 1), 0.36, 0.62, 0.140, "bordeaux", fregi=False)
        libro(c, T((s * 1.50, 0, 0)) @ Rz(-s * 2), 0.36, 0.62, 0.130, "bottiglia_chiara", fregi=False)
        for z in (0.08, 0.243, 0.406):                  # coste d'oro sui dorsi
            for x in (-0.12, 0.12):
                c.aggiungi(*scatola(0.020, 0.012, 0.12), mat("ottone", 0.5), M=T((s * 0.70 + x, -0.392, z)), contorno=False)
    c.aggiungi(*blocco(1.92, 0.54, 0.062, 0.014), mat("legno_scuro"), M=T((0, 0, ALTO_PONTE - 0.036)))
    for y in (-0.13, 0.13):                             # fughe fra le tavole
        c.aggiungi(*scatola(1.90, 0.010, 0.004), mat("mogano"), M=T((0, y, ALTO_PONTE - 0.004)), contorno=False)
    for s in (-1, 1):
        for y in (-0.19, 0.0, 0.19):
            c.aggiungi(*cilindro(6, 0.018, None, 0.01), lucido("ottone"), M=T((s * 0.90, y, ALTO_PONTE - 0.003)), contorno=False)
    return c.contorna(SP_TAVOLO)


def scalino():
    """Scalino di tre libri lungo l'asse X: si sale e si riscende."""
    c = Costruttore()
    libro(c, T((-0.24, 0, 0)) @ Rz(2), 0.46, 0.66, 0.13, "petrolio")
    libro(c, T((0.24, 0, 0)) @ Rz(-2), 0.46, 0.66, 0.13, "bottiglia_chiara")
    libro(c, T((0, 0, 0.133)) @ Rz(1), 0.44, 0.62, 0.13, "bordeaux")
    return c.contorna(SP_TAVOLO)


def feltro():
    """Tappetino di feltro verde con l'orlo cucito."""
    c = Costruttore()
    c.aggiungi(*lastra(smussato(1.70, 1.15, 0.14), 0, 0.022), mat("feltro", 1.0))
    c.aggiungi(*fascia(smussato(1.70, 1.15, 0.14), smussato(1.61, 1.06, 0.10), 0.0235), mat("bottiglia_chiara", 1.0), contorno=False)
    for sx, sy, n, L in ((1, 0, 9, 1.40), (0, 1, 6, 0.86)):
        for s in (-1, 1):
            for k in range(n):
                q = -L / 2 + L * k / (n - 1)
                x, y = (q, s * 0.485) if sx else (s * 0.76, q)
                c.aggiungi(*piatto([(-0.05, -0.008), (0.05, -0.008), (0.05, 0.008), (-0.05, 0.008)], 0.0245), mat("carta"), M=T((x, y, 0)) @ Rz(0 if sx else 90), contorno=False)
    return c.contorna(0.012)


_COLORI_PILA = ("bordeaux", "petrolio", "bottiglia_chiara", "ocra", "mogano_chiaro", "petrolio_scuro")


def pila(n=2):
    """Pila di 2, 4 o 6 volumi, ognuno girato a modo suo."""
    c = Costruttore()
    rnd = random.Random(n)
    z = 0
    for i in range(n):
        h = rnd.uniform(0.11, 0.15)
        k = 1 - 0.035 * i
        libro(c, T((rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), z)) @ Rz(rnd.uniform(-16, 16)), 0.66 * k, 0.88 * k, h, _COLORI_PILA[(i + n) % 6], fregi=i == n - 1)
        z += h + 0.003
    return c.contorna(SP_TAVOLO)


def calamaio():
    c = Costruttore()
    c.aggiungi(*blocco(0.56, 0.40, 0.05, 0.02), mat("mogano_chiaro", 0.5), M=T((0, 0, 0.025)))
    c.aggiungi(*tornio([(0.05, 0.13), (0.07, 0.15), (0.18, 0.14), (0.225, 0.085), (0.27, 0.085), (0.28, 0.095), (0.30, 0.095), (0.30, 0.066), (0.27, 0.062)], 10), materiale("cristallo", "#3E6E8C", 0.15), M=T((-0.09, 0, 0)))
    c.aggiungi(*piatto(cerchio(0.064, 10), 0.276), mat("inchiostro", 0.15), M=T((-0.09, 0, 0)), contorno=False)
    c.aggiungi(*anello(0.235, 0.098, 0.262, 0.098, 10, sopra=True, sotto=True), lucido("ottone"), M=T((-0.09, 0, 0)), contorno=False)
    # penna d'oca
    Mp = T((-0.07, 0.0, 0.26)) @ Ry(38) @ Rx(-28)
    c.aggiungi(*tubo([Mp @ Vector((0, 0, -0.03)), Mp @ Vector((0, 0, 0.62))], [0.011, 0.005], 5), mat("carta"), contorno=False)
    v = [(0, 0, 0.12), (0.075, 0.0, 0.26), (0.085, 0.01, 0.45), (0.02, 0.01, 0.68), (-0.050, 0.01, 0.50), (-0.058, 0.0, 0.28)]
    v += [(x * 0.96, 0.014, z) for x, _, z in v]
    c.aggiungi(v, [list(range(6)), list(reversed(range(6, 12)))] + [[(i + 1) % 6, i, i + 6, (i + 1) % 6 + 6] for i in range(6)], mat("avorio"), M=Mp)
    c.aggiungi(*blocco(0.09, 0.20, 0.05, 0.015), mat("bordeaux"), M=T((0.17, 0, 0.07)))
    return c.contorna(SP_TAVOLO)


def tazza():
    """Tazza di camomilla sul piattino, con il fiorellino che galleggia e la bustina."""
    c = Costruttore()
    av = mat("avorio", 0.3)
    c.aggiungi(*tornio([(0, 0.16), (0.015, 0.20), (0.045, 0.335), (0.060, 0.330), (0.035, 0.17), (0.03, 0)], 18), av)
    c.aggiungi(*anello(0.0535, 0.306, 0.0615, 0.322, 18), mat("petrolio"), contorno=False)
    c.aggiungi(*tornio([(0.035, 0.10), (0.06, 0.13), (0.15, 0.195), (0.28, 0.215), (0.285, 0.195), (0.235, 0.185)], 16), av)
    c.aggiungi(*anello(0.235, 0.2175, 0.262, 0.2195, 16), mat("petrolio"), contorno=False)
    c.aggiungi(*piatto(cerchio(0.187, 16, a0=11.25, a1=371.25), 0.240), materiale("camomilla", "#D8A748", 0.2), contorno=False)
    c.aggiungi(*tubo([(0.195, 0, 0.23), (0.285, 0, 0.25), (0.315, 0, 0.19), (0.275, 0, 0.125), (0.175, 0, 0.12)], 0.023, 6), av)
    for k in range(7):
        c.aggiungi(*piatto(cerchio(0.021, 6, 0.040, 0), 0.246 + 0.0003 * k), mat("bianco"), M=T((-0.045, -0.03, 0)) @ Rz(51.4 * k), contorno=False)
    c.aggiungi(*sfera(6, 4, 0.020), mat("ocra"), M=T((-0.045, -0.03, 0.249)), contorno=False)
    c.aggiungi(*tubo([(-0.10, -0.165, 0.27), (-0.125, -0.215, 0.27), (-0.135, -0.235, 0.17), (-0.150, -0.275, 0.075)], 0.006, 4), mat("carta"), contorno=False)
    c.aggiungi(*blocco(0.075, 0.095, 0.010, 0.002), mat("bordeaux"), M=T((-0.155, -0.310, 0.068)) @ Rz(-20))
    return c.contorna(SP_TAVOLO)


def scatola_archivio():
    """Scatola d'archivio in cartone col coperchio, l'etichetta e la maniglia."""
    c = Costruttore()
    c.aggiungi(*blocco(0.86, 0.66, 0.50, 0.012), mat("cartone"), M=T((0, 0, 0.25)))
    c.aggiungi(*blocco(0.92, 0.72, 0.15, 0.014), materiale("coperchio", "#BC9868"), M=T((0, 0, 0.47)))
    c.aggiungi(*scatola(0.44, 0.24, 0.004), mat("avorio"), M=T((0, 0.0, 0.5465)), contorno=False)
    for i, y in enumerate((0.05, 0.0, -0.05)):
        c.aggiungi(*scatola(0.30 if i else 0.20, 0.018, 0.004), mat("bordeaux" if i == 0 else "grigio"), M=T((0, y, 0.549)), contorno=False)
    c.aggiungi(*blocco(0.24, 0.02, 0.07, 0.006), mat("cartone_scuro"), M=T((0, -0.332, 0.26)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*scatola(0.05, 0.724, 0.005), mat("cartone_scuro"), M=T((s * 0.35, 0, 0.545)), contorno=False)
    return c.contorna(SP_TAVOLO)


def telescopio():
    """Telescopio in ottone sul treppiede, puntato in alto a sinistra: per l'Osservatorio."""
    c = Costruttore()
    ot, os_ = lucido("ottone"), mat("ottone_scuro", 0.4)
    P = Vector((0, 0, 0.62))
    for k in range(3):
        c.aggiungi(*tubo([P, Rz(120 * k + 30) @ Vector((0.44, 0, 0.02))], [0.034, 0.024], 6), mat("mogano_chiaro"))
    c.aggiungi(*tornio([(0.55, 0.06), (0.60, 0.08), (0.68, 0.06), (0.72, 0.03)], 10), os_)
    d = Vector((-0.70, 0.30, 0.42)).normalized()
    M = T((0, 0, 0.76)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    c.aggiungi(*tornio([(-0.52, 0.045), (-0.50, 0.060), (-0.42, 0.060), (-0.41, 0.050), (-0.28, 0.050)], 12), os_, M=M)
    c.aggiungi(*tornio([(-0.28, 0.068), (-0.27, 0.075), (0.02, 0.075), (0.03, 0.068)], 12), ot, M=M)
    c.aggiungi(*tornio([(0.03, 0.090), (0.04, 0.100), (0.50, 0.105), (0.51, 0.125), (0.58, 0.128), (0.585, 0.100), (0.54, 0.095), (0.54, 0)], 14), ot, M=M)
    c.aggiungi(*piatto(cerchio(0.092, 14), 0.545), materiale("lente", "#8FD0D6", 0.1), M=M, contorno=False)
    c.aggiungi(*anello(0.10, 0.1025, 0.16, 0.1035, 14, sopra=True, sotto=True), mat("bordeaux"), M=M, contorno=False)
    c.aggiungi(*tubo([M @ Vector((0.0, 0.115, -0.22)), M @ Vector((0.0, 0.115, 0.10))], 0.022, 6), os_)
    return c.contorna(SP_TAVOLO)


# ---------------------------------------------------------------------------
# TAVOLI E SALE
# ---------------------------------------------------------------------------
def _tavolo(poli, gambe):
    """Piano di mogano col bordo a cornice e l'intarsio chiaro; poli(d) dà il contorno rientrato di d."""
    c = Costruttore()
    z = PIANO
    c.aggiungi(*lastra(poli(0.0), z - 0.16, z - 0.003), mat("mogano_chiaro", 0.55))
    c.aggiungi(*lastra(poli(0.10), z - 0.30, z - 0.155), mat("mogano_scuro", 0.6))
    c.aggiungi(*fascia(poli(0.0), poli(0.16), z), mat("mogano_chiaro", 0.55), contorno=False)
    c.aggiungi(*fascia(poli(0.16), poli(0.20), z + 0.001), materiale("intarsio", "#D9B07A", 0.5), contorno=False)
    c.aggiungi(*piatto(poli(0.20), z), mat("mogano", 0.55), contorno=False)
    c.aggiungi(*fascia(poli(0.29), poli(0.305), z + 0.002), materiale("intarsio", "#D9B07A", 0.5), contorno=False)
    for x, y in gambe:
        c.aggiungi(*tornio([(0, 0.07), (0.06, 0.10), (0.16, 0.06), (0.75, 0.10), (0.85, 0.08), (0.90, 0.13), (z - 0.29, 0.13)], 8), mat("mogano_scuro", 0.6), M=T((x, y, 0)))
    return c.contorna(0.018)


def tavolo_rettangolare(w=5.3, h=8.4):
    return _tavolo(lambda d: smussato(w - 2 * d, h - 2 * d, max(0.45 - d, 0.10)), [(sx * (w / 2 - 0.45), sy * (h / 2 - 0.45)) for sx in (-1, 1) for sy in (-1, 1)])


def tavolo_lungo():
    return _tavolo(lambda d: smussato(4.0 - 2 * d, 9.4 - 2 * d, 1.99 - d, 7), [(sx * 1.1, y) for sx in (-1, 1) for y in (-3.4, 0, 3.4)])


def tavolo_tondo():
    return _tavolo(lambda d: cerchio(2.75 - d, 40), [(1.7 * math.cos(rad(a)), 1.7 * math.sin(rad(a))) for a in (45, 135, 225, 315)])


def tavolo_stretto():
    """Il tavolo dell'Archivio: stretto, chiuso fra due file di scatole appoggiate a terra."""
    c = tavolo_rettangolare(3.1, 8.4)
    b = scatola_archivio()
    rnd = random.Random(5)
    for s in (-1, 1):
        for k in range(5):
            M = T((s * 2.22, -3.35 + 1.68 * k, 0)) @ Rz(90 + rnd.uniform(-5, 5)) @ Sc(1.75, 1.75, 1.75)
            c.unisci(b, M=M)
            if (k + (s > 0)) % 3 == 1:
                c.unisci(b, M=T((0, 0, 0.965)) @ M @ Rz(rnd.uniform(-4, 4)) @ Sc(0.94, 0.94, 0.8))
    return c


LIVELLI_LAMPADA = ("piena", "media", "bassa")
QUOTA_LAMPADA = {"piena": 1.02, "media": 0.84, "bassa": 0.66}


def lampada(livello="piena"):
    """Lampada da studio: cappello di vetro verde, stelo e base d'ottone, catenella. È l'orologio della
    partita: scende e si affievolisce in tre passi. L'orlo di luce sotto il vetro si vede anche dall'alto."""
    c = Costruttore()
    ot = lucido("ottone")
    f = {"piena": 1.0, "media": 0.45, "bassa": 0.10}[livello]
    z = QUOTA_LAMPADA[livello]
    c.aggiungi(*tornio([(0, 0.30), (0.04, 0.31), (0.07, 0.24), (0.10, 0.08), (0.16, 0.045)], 16), ot, M=T((0, 0.10, 0)))
    c.aggiungi(*asta((0, 0.10, 0.12), (0, 0.10, z + 0.02), 0.030, 8), ot)
    # cappello allungato, come quelli da biblioteca
    M = T((0, 0, z)) @ Sc(1.45, 1, 1)
    vetro = materiale("vetro_" + livello, {"piena": "#38B87A", "media": "#278457", "bassa": "#184F39"}[livello], 0.25, emis=0.42 * f)
    c.aggiungi(*tornio([(-0.005, 0.400), (0.06, 0.385), (0.16, 0.325), (0.235, 0.215), (0.27, 0.10), (0.275, 0)], 20), vetro, M=M)
    c.aggiungi(*anello(-0.045, 0.432, -0.004, 0.418, 20, sopra=True, sotto=True), luminoso("orlo_" + livello, {"piena": "#FFE3A1", "media": "#E0A85C", "bassa": "#8C5A34"}[livello], 1.5 * f), M=M)
    c.aggiungi(*tornio([(0, 0.07), (0.03, 0.055), (0.05, 0.025), (0.085, 0.035), (0.11, 0)], 10), ot, M=T((0, 0, z + 0.272)))
    # riflesso dipinto sul vetro
    v = []
    for a in (108, 124, 140, 156):
        for zz, r in ((0.085, 0.374), (0.165, 0.322)):
            v.append((r * math.cos(rad(a)), r * math.sin(rad(a)), zz + 0.006))
    c.aggiungi(v, [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(3)], materiale("riflesso_" + livello, "#BFF0D0", 0.4, emis=0.7 * f), M=M, contorno=False)
    c.aggiungi(*asta((0.30, -0.05, z - 0.05), (0.30, -0.05, z - 0.27), 0.007, 4), ot, contorno=False)
    c.aggiungi(*sfera(6, 5, 0.024), ot, M=T((0.30, -0.05, z - 0.28)))
    return c.contorna(SP_TAVOLO)


def sedia():
    """Sedia della biblioteca, con lo schienale a stecche verso +Y e il cuscino verde."""
    c = Costruttore()
    m, ms = mat("mogano_chiaro", 0.55), mat("mogano", 0.55)
    for sx in (-1, 1):
        c.aggiungi(*asta((sx * 0.52, -0.50, 0), (sx * 0.50, -0.48, 0.82), 0.060, 6), ms)
        c.aggiungi(*tubo([(sx * 0.52, 0.56, 0), (sx * 0.50, 0.50, 0.82), (sx * 0.50, 0.66, 1.95)], 0.065, 6), ms)
    c.aggiungi(*blocco(1.22, 1.18, 0.12, 0.04), m, M=T((0, 0, 0.86)))
    c.aggiungi(*blocco(1.06, 0.98, 0.14, 0.06), mat("bottiglia"), M=T((0, -0.04, 0.96)))
    c.aggiungi(*sfera(6, 4, 0.045), lucido("ottone"), M=T((0, -0.04, 1.03)) @ Sc(1, 1, 0.5), contorno=False)
    c.aggiungi(*blocco(1.24, 0.11, 0.26, 0.04), m, M=T((0, 0.66, 1.92)) @ Rx(-8))
    c.aggiungi(*blocco(1.02, 0.07, 0.10, 0.02), m, M=T((0, 0.55, 1.20)) @ Rx(-8))
    for x in (-0.28, 0.0, 0.28):
        c.aggiungi(*blocco(0.11, 0.05, 0.64, 0.015), m, M=T((x, 0.605, 1.52)) @ Rx(-8))
    return c.contorna(0.020)


def scaffale(w=3.0, h=3.2, seme=4):
    """Scaffale pieno di libri, frontale verso -Y."""
    c = Costruttore()
    s1 = mat("scaffale", 0.7)
    s2 = materiale("scaffale_bordo", "#472620", 0.6)
    d = 0.55
    c.aggiungi(*scatola(w - 0.05, 0.05, h - 0.05), s1, M=T((0, d / 2 - 0.03, h / 2)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.12, d, h, 0.02), s2, M=T((s * (w / 2 - 0.06), 0, h / 2)))
    n = 4
    passo = (h - 0.16) / n
    rnd = random.Random(seme)
    for i in range(n + 1):
        c.aggiungi(*blocco(w - 0.2 if 0 < i < n else w + 0.10, d - 0.04 if 0 < i < n else d + 0.08, 0.10, 0.02), s2, M=T((0, 0, 0.08 + passo * i)))
        if i == n:
            break
        x = -w / 2 + 0.16
        while x < w / 2 - 0.34:
            l = rnd.uniform(0.10, 0.19)
            hh = passo * rnd.uniform(0.58, 0.80)
            if rnd.random() < 0.10:
                x += 0.16
                continue
            col = rnd.choice(("bordeaux", "petrolio", "bottiglia", "ocra", "mogano_chiaro", "petrolio_scuro", "bottiglia_chiara", "carta"))
            g = 9 if rnd.random() < 0.12 else 0
            M = T((x + l / 2, -0.04, 0.13 + passo * i)) @ Ry(-g) @ T((0, 0, hh / 2))
            c.aggiungi(*scatola(l - 0.008, 0.36, hh), mat(col), M=M)
            for z in (-0.33, 0.33):
                c.aggiungi(*scatola(l - 0.006, 0.004, 0.022), mat("ottone", 0.5), M=M @ T((0, -0.181, z * hh)), contorno=False)
            x += l + (0.05 if g else 0.004)
    return c.contorna(0.016)


def scala_pioli():
    """Scala a pioli da biblioteca, con le rotelle d'ottone, appoggiata all'indietro."""
    c = Costruttore()
    m = mat("legno_scuro", 0.6)
    M = Rx(-14)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.11, 0.13, 3.20, 0.02), m, M=M @ T((s * 0.42, 0, 1.68)))
        c.aggiungi(*cilindro(12, 0.10, None, 0.06), lucido("ottone"), M=T((s * 0.42, 0, 0.10)) @ Ry(90))
        c.aggiungi(*tubo([M @ Vector((s * 0.42, 0.0, 3.25)), M @ Vector((s * 0.42, 0.10, 3.36)), M @ Vector((s * 0.42, 0.22, 3.28))], 0.030, 6), lucido("ottone"))
    for k in range(8):
        c.aggiungi(*blocco(0.80, 0.14, 0.06, 0.015), mat("legno", 0.6), M=M @ T((0, 0, 0.42 + 0.36 * k)))
    return c.contorna(0.018)


def vetrata():
    """Finestra ad arco a vetri piombati con la luna, dietro cui c'è la notte chiara."""
    c = Costruttore()
    w, h, r = 2.2, 2.2, 1.1
    te = mat("mogano_chiaro", 0.6)
    arco = [(-w / 2, 0.12), (w / 2, 0.12)] + [(r * math.cos(rad(a)), h + r * math.sin(rad(a))) for a in range(0, 181, 15)]

    def allarga(d):
        """Lo stesso arco, più largo di d: stesso numero di punti."""
        return [(-w / 2 - d, 0.12 - d), (w / 2 + d, 0.12 - d)] + [((r + d) * math.cos(rad(a)), h + (r + d) * math.sin(rad(a))) for a in range(0, 181, 15)]
    n = len(arco)
    f0, f1 = allarga(0.16), allarga(0.0)
    v = [(x, y, z) for y in (-0.10, 0.06) for q in (f0, f1) for x, z in q]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [[i, j, n + j, n + i], [n + i, n + j, 3 * n + j, 3 * n + i], [2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j], [j, i, 2 * n + i, 2 * n + j]]
    c.aggiungi(v, f, te)
    # vetri: tre colori di notte, riquadri sotto e spicchi nell'arco
    ve = [luminoso("notte_%d" % i, x, 0.55) for i, x in enumerate(("#2C6E74", "#23585E", "#2F7A6A", "#1F4E5C"))]
    rnd = random.Random(8)
    xs, zs = [-1.1, -0.55, 0, 0.55, 1.1], [0.12, 0.81, 1.51, 2.2]
    for i in range(4):
        for k in range(3):
            c.aggiungi([(xs[i], 0, zs[k]), (xs[i + 1], 0, zs[k]), (xs[i + 1], 0, zs[k + 1]), (xs[i], 0, zs[k + 1])], [[0, 1, 2, 3]], ve[(i + k + rnd.randint(0, 1)) % 4], contorno=False)
    for k in range(6):
        q = [(ra * math.cos(rad(a)), 0, h + ra * math.sin(rad(a))) for ra, a in ((0.45, 30 * k), (1.1, 30 * k), (1.1, 30 * k + 15), (1.1, 30 * k + 30), (0.45, 30 * k + 30), (0.45, 30 * k + 15))]
        c.aggiungi(q, [[5, 0, 1, 2], [4, 5, 2, 3]], ve[k % 4], contorno=False)
        c.aggiungi([(0, 0, h), q[0], q[5], q[4]], [[0, 1, 2, 3]], ve[(k + 2) % 4], contorno=False)
    # luna con l'alone e due nuvolette
    Ml = T((0.30, -0.012, 1.95)) @ Rx(90)
    c.aggiungi(*piatto(cerchio(0.56, 28), 0.0), luminoso("alone", "#4E9590", 0.7), M=Ml, contorno=False)
    c.aggiungi(*piatto(cerchio(0.42, 28), 0.004), luminoso("luna", "luna", 1.0), M=Ml, contorno=False)
    for x, y, q in ((-0.14, 0.12, 0.085), (0.13, -0.06, 0.11), (-0.06, -0.20, 0.055)):
        c.aggiungi(*piatto(cerchio(q, 10, x, y), 0.008), luminoso("mari_luna", "#E3D5AC", 0.8), M=Ml, contorno=False)
    # piombi
    pb = mat("scaffale", 0.6)
    for x in xs[1:4]:
        c.aggiungi(*scatola(0.045, 0.05, 2.1), pb, M=T((x, -0.03, 1.16)), contorno=False)
    for z in zs[1:]:
        c.aggiungi(*scatola(2.2, 0.05, 0.045), pb, M=T((0, -0.032, z)), contorno=False)
    for a in range(30, 180, 30):
        c.aggiungi(*asta((0.45 * math.cos(rad(a)), -0.03, h + 0.45 * math.sin(rad(a))), (1.1 * math.cos(rad(a)), -0.03, h + 1.1 * math.sin(rad(a))), 0.022, 4), pb, contorno=False)
    c.aggiungi(*tubo([(0.45 * math.cos(rad(a)), -0.03, h + 0.45 * math.sin(rad(a))) for a in range(0, 181, 20)], 0.022, 4), pb, contorno=False)
    c.aggiungi(*blocco(2.70, 0.34, 0.12, 0.03), te, M=T((0, -0.06, -0.07)))
    return c.contorna(0.018).appoggia()


def carta_geografica():
    """Carta stesa, con le terre, la rotta tratteggiata, la rosa dei venti e i bordi arricciati."""
    c = Costruttore()
    c.aggiungi(*lastra(smussato(2.3, 1.55, 0.04, 1), 0, 0.012), mat("carta", 0.9))
    c.aggiungi(*fascia(smussato(2.12, 1.40, 0.03, 1), smussato(2.07, 1.35, 0.03, 1), 0.013), mat("legno_scuro"), contorno=False)
    c.aggiungi(*piatto(smussato(2.07, 1.35, 0.03, 1), 0.0135), materiale("mare_carta", "#8FB5A8", 0.9), contorno=False)
    rnd = random.Random(12)
    for x, y, r in ((-0.62, 0.20, 0.34), (-0.45, -0.38, 0.20), (0.18, 0.30, 0.24), (0.62, -0.08, 0.32), (0.20, -0.42, 0.12)):
        p = [(x + r * rnd.uniform(0.70, 1.15) * math.cos(rad(a)), y + r * 0.85 * rnd.uniform(0.70, 1.10) * math.sin(rad(a))) for a in range(0, 360, 30)]
        c.aggiungi(*piatto(p, 0.0145), mat("ocra", 0.9), contorno=False)
        c.aggiungi(*piatto([(x + (a - x) * 0.55, y + (b - y) * 0.55) for a, b in p], 0.0155), mat("carta", 0.9), contorno=False)
    for k in range(9):
        t = k / 8
        c.aggiungi(*piatto([(-0.045, -0.010), (0.045, -0.010), (0.045, 0.010), (-0.045, 0.010)], 0.018), mat("bordeaux"),
                   M=T((-0.60 + 1.2 * t, 0.05 - 0.30 * math.sin(math.pi * t), 0)) @ Rz(-38 * math.cos(math.pi * t)), contorno=False)
    for k in range(4):
        c.aggiungi([(0, 0.13, 0), (-0.028, 0, 0), (0.028, 0, 0)], [[0, 1, 2]], mat("bordeaux" if k == 0 else "legno_scuro"), M=T((0.86, 0.50, 0.018 + 0.0004 * k)) @ Rz(90 * k), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*cilindro(10, 0.055, None, 1.57), mat("carta", 0.9), M=T((s * 1.15, 0, 0.050)) @ Rx(90))
        c.aggiungi(*cilindro(8, 0.030, None, 1.575), mat("legno_scuro"), M=T((s * 1.15, 0, 0.050)) @ Rx(90), contorno=False)
    return c.contorna(0.012)


def soffio():
    """Lo sbuffo di Medusa: tre ricci d'aria che partono dall'origine verso +X."""
    c = Costruttore()
    m = luminoso("aria", "#DFF2E6", 0.9)
    for y, L, s, r in ((0.10, 0.62, 1, 0.075), (0.0, 0.80, 1, 0.095), (-0.10, 0.52, -1, 0.065)):
        pti = [Vector((0.02, y * 0.3, 0)), Vector((L * 0.35, y * 0.9, 0)), Vector((L * 0.7, y, 0))]
        for a in range(0, 271, 45):
            q = rad(a) - math.pi / 2
            pti.append(Vector((L + r * math.cos(q), y + s * (r + r * math.sin(q)), 0)))
        n = len(pti)
        c.aggiungi(*tubo(pti, [0.008 + 0.014 * math.sin(math.pi * min(1, (k + 0.6) / n)) for k in range(n)], 5), m, contorno=False)
    return c.appoggia()


# ---------------------------------------------------------------------------
# Elenchi dei modelli
# ---------------------------------------------------------------------------
BERSAGLI = {"gong": gong, "campanella": campanella, "mappamondo": mappamondo, "grammofono": grammofono}
PEZZI = {
    **{n + "-" + s: (lambda f=f, s=s: f(s == "attivo")) for n, f in BERSAGLI.items() if n != "mappamondo" for s in ("fermo", "attivo")},
    **{"tessera-" + s: (lambda s=s: tessera(s)) for s in TESSERE},
    "tessera-oro-brilla": lambda: tessera("oro", True), "stella-oro": stella_oro,
    "timbro-intero": timbro, "timbro-consumato": lambda: timbro(True),
    "ponte": ponte, "scalino": scalino, "feltro": feltro,
    "pila-bassa": lambda: pila(2), "pila-media": lambda: pila(4), "pila-alta": lambda: pila(6),
    "calamaio": calamaio, "tazza": tazza, "scatola-archivio": scatola_archivio, "telescopio": telescopio,
    "tavolo-rettangolare": tavolo_rettangolare, "tavolo-lungo": tavolo_lungo, "tavolo-tondo": tavolo_tondo, "tavolo-stretto": tavolo_stretto,
    **{"lampada-" + l: (lambda l=l: lampada(l)) for l in LIVELLI_LAMPADA},
    "sedia": sedia, "scaffale": scaffale, "scala-pioli": scala_pioli, "vetrata": vetrata, "carta-geografica": carta_geografica,
    "orma": orma, "soffio": soffio,
}
# modelli con le pose (shape key): nome -> (funzione della posa, elenco delle pose)
CON_POSE = {
    "medusa": (medusa, list(POSE_MEDUSA)),
    "medusa-intera": ((lambda p: medusa(p, True)), ["silenzio", "esulta"]),
    "mano": (mano, ["posa", "aperta"]),
    "direttore": (direttore, list(POSE_DIRETTORE)),
    "topo": (topo, POSE_TOPO),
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
    sc.render.threads_mode, sc.render.threads = "FIXED", FILI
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


def faretto(pos, guarda, forza, colore, cono=70, sfuma=0.9, raggio=0.25):
    """Luce a cono: la pozza sotto una lampada."""
    ld = bpy.data.lights.new("faretto", "SPOT")
    ld.energy, ld.color = forza, lineare(colore)[:3]
    ld.spot_size, ld.spot_blend, ld.shadow_soft_size = rad(cono), sfuma, raggio
    ob = bpy.data.objects.new("faretto", ld)
    ob.location = pos
    ob.rotation_euler = (Vector(guarda) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEEEEA", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(120, 120, 0.1), materiale("vetrina", "#D3D3CB", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, y, k=1.0, rz=0.0, alza=0.0, z=0.0):
        """alza: gradi di cui il modello si sdraia all'indietro, per mostrarsi di faccia alla camera."""
        oggetto(c.mesh("m"), T((x, y, z)) @ Rx(-alza) @ Rz(rz) @ Sc(k, k, k))

    # 1. tavoli in scala ridotta e contorno delle sale
    for n, x in (("rettangolare", -9.25), ("lungo", -6.35), ("tondo", -3.35), ("stretto", 0.0)):
        metti(PEZZI["tavolo-" + n](), x, 10.6, 0.54)
    metti(vetrata(), 3.45, 10.35, 0.84, alza=42)
    metti(scaffale(), 6.35, 10.35, 0.86, alza=42)
    metti(scala_pioli(), 8.75, 10.35, 0.80, alza=42)
    metti(sedia(), 10.05, 10.5, 0.80)
    metti(carta_geografica(), 3.6, 9.0, 1.05)
    for i, l in enumerate(LIVELLI_LAMPADA):
        metti(lampada(l), 6.15 + 1.75 * i, 8.85, 1.05)
    # 2. Medusa a mezzo busto nelle sei pose, poi intera, e il direttore
    for i, p in enumerate(POSE_MEDUSA):
        metti(medusa(p), -8.95 + 3.58 * i, 4.4, 3.05, alza=42)
    for i, p in enumerate(("silenzio", "esulta")):
        metti(medusa(p, True), -9.7 + 2.05 * i, 0.55, 1.75, alza=42)
    for i, p in enumerate(POSE_DIRETTORE):
        metti(direttore(p), -5.45 + 2.55 * i, 0.55, 1.75, alza=42)
    # 3. bersagli: fermo e attivo, uno accanto all'altro
    for n, x0, y, passo, k in (("gong", -0.15, 1.05, 2.65, 1.45), ("campanella", 5.3, 1.05, 2.4, 1.85), ("mappamondo", -9.55, -2.6, 2.0, 1.45), ("grammofono", -3.6, -2.7, 2.2, 1.5)):
        for s in (False, True):
            metti(BERSAGLI[n](s), x0 + passo * s, y, k)
    metti(mappamondo_sfera(), -5.75, -2.6, 1.45, z=0.58)
    metti(timbro(), 9.95, 1.35, 1.6)
    metti(timbro(True), 9.95, -0.2, 1.6)
    # 4. ostacoli
    for n, x, y, k in (("scatola-archivio", 0.95, -2.5, 1.45), ("telescopio", 3.5, -2.5, 1.45), ("calamaio", 5.55, -2.4, 1.55), ("tazza", 7.35, -2.4, 1.55), ("scalino", 9.65, -2.4, 1.5),
                       ("ponte", -8.3, -5.5, 1.35), ("feltro", -4.1, -5.5, 1.35), ("pila-bassa", -1.65, -5.5, 1.35), ("pila-media", -0.1, -5.5, 1.35), ("pila-alta", 1.5, -5.5, 1.35)):
        metti(PEZZI[n](), x, y, k)
    # 5. mano, topo nelle quattro direzioni, sorpreso e addormentato, orme, soffio
    metti(mano("posa"), 4.0, -5.55, 1.6)
    metti(tessera(), 4.16, -5.55 + 0.93, 1.1)
    metti(mano("aperta"), 5.75, -5.55, 1.6)
    for x, y, w, h in ((8.75, -5.35, 3.0, 1.5), (-7.05, -10.05, 6.2, 0.75)):   # fondini scuri per i segni chiari
        c = Costruttore()
        c.aggiungi(*lastra(smussato(w, h, 0.15), 0, 0.02), mat("bottiglia"), contorno=False)
        metti(c, x, y)
    metti(soffio(), 7.6, -5.35, 2.2, z=0.05)
    for i, (p, rz) in enumerate((("cammina_1", 0), ("cammina_2", 90), ("cammina_1", 180), ("cammina_2", -90), ("sorpreso", 0), ("dorme", 0))):
        metti(topo(p), (-9.75, -8.1, -6.0, -4.2, -1.9, -0.15)[i], -8.05, 2.2, rz)
    for i in range(7):
        metti(orma(), -9.6 + 0.85 * i, -10.05 + 0.10 * (-1) ** i, 2.4, 90, z=0.025)
    # 6. tessere delle quattro serie, d'oro e d'oro colpita
    for i, s in enumerate(TESSERE):
        metti(tessera(s), 1.75 + 1.25 * i, -8.0, 1.95, -14)
    metti(tessera("oro", True), 8.45, -8.0, 1.95, -14)
    metti(stella_oro(), 10.1, -7.8, 2.4, alza=25, z=0.3)
    # una filetta che cade, per le proporzioni
    for k in range(11):
        a = (72, 72, 72, 71, 69, 62, 46, 24, 0, 0, 0)[k]
        oggetto(tessera(("legno", "avorio", "libro", "pianoforte")[k % 4]).mesh("m"), T((1.6 + 0.70 * k, -10.0, 0)) @ Sc(1.8, 1.8, 1.8) @ _caduta(90, a))
    luce("principale", 2.3, "#FFF6EA", direzione=(0.45, 0.50, -0.95), ang=4)
    luce("riempimento", 0.7, "#EAF0F0", direzione=(-0.7, 0.5, -0.5), ang=25)
    el = rad(62)
    camera(sc, (0, 1.75 - 40 * math.cos(el), 40 * math.sin(el)), (0, 1.75, 0), orto=22.6)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def _caduta(verso_, gradi):
    """Tessera che va giù: gira sullo spigolo davanti. verso_ = direzione della fila (0 = +X in gradi
    a partire da +Y in senso orario: 90 = verso destra)."""
    d = TS[1] / 2
    return Rz(-verso_) @ T((0, d, 0)) @ Rx(-gradi) @ T((0, -d, 0))


def _curva(punti, passi=24):
    """Catmull-Rom per i punti dati."""
    P = [Vector(p) for p in punti]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(passi):
            t = k / passi
            a, b, c, d = P[i - 1:i + 3]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def _lungo(curva, passo, inizio=0.0):
    """Punti a distanza costante sulla curva, con la direzione: [(p, d, lunghezza percorsa)]."""
    out, s, prossimo = [], 0.0, inizio
    for a, b in zip(curva[:-1], curva[1:]):
        l = (b - a).length
        while l > 0 and prossimo <= s + l:
            out.append((a.lerp(b, (prossimo - s) / l), (b - a).normalized(), prossimo))
            prossimo += passo
        s += l
    return out


def render_scena():
    """Il crollo a metà: la fila disegnata sul tavolo è già caduta fino alla tessera d'oro, la mano di
    Medusa le dà il colpetto a tempo; davanti ci sono ancora il ponte (il topo ci passa sotto), il
    mappamondo, il grammofono e il gong. Il filo sotto le tessere va dal verde al rosso."""
    sc = svuota_scena()
    mondo(sc, "#3A6A5C", 0.75)
    Z = PIANO

    def metti(c, x, y, k=1.0, rz=0.0, z=Z, alza=0.0):
        return oggetto(c.mesh("m"), T((x, y, z)) @ Rx(-alza) @ Rz(rz) @ Sc(k, k, k))

    # pavimento di moquette a losanghe e tavolo
    c = Costruttore()
    c.aggiungi(*scatola(30, 30, 0.1), mat("moquette", 1.0), M=T((0, 0, -0.05)), contorno=False)
    for i in range(-4, 5):
        for j in range(-8, 6):
            q = 0.42
            c.aggiungi(*piatto([(-q, 0), (0, -q), (q, 0), (0, q)], 0.002), mat("moquette_2", 1.0), M=T((i * 1.1 + 0.55 * (j % 2), j * 0.55 * 1.6, 0)), contorno=False)
    oggetto(c.mesh("pavimento"))
    metti(tavolo_rettangolare(5.36, 8.4), 0, 0, z=0)

    # parete di fondo, sdraiata perché si legga dall'alto: vetrata con la luna, scaffali, Medusa
    metti(vetrata(), -0.80, 4.95, 0.80, z=0.42, alza=60)
    metti(scaffale(seme=4), 2.02, 4.95, 0.95, z=0.42, alza=60)
    metti(scaffale(seme=9), -3.75, 4.95, 0.95, z=0.42, alza=60)
    metti(medusa("orecchie"), -1.45, 4.34, 2.15, z=Z - 0.62, alza=58)

    # fila di tessere: una esse che sale dal basso a sinistra fino al gong
    kp, xp, yp = 0.86, 0.02, 0.62                       # scala e posto del ponte
    cur = _curva([(-1.95, -2.75), (-1.35, -2.42), (-0.45, -2.10), (0.55, -2.12), (1.42, -1.93), (1.93, -1.30), (2.02, -0.45), (1.80, 0.30),
                  (1.30, yp), (0.60, yp), (-0.60, yp), (-1.30, yp), (-1.86, 0.92), (-2.04, 1.62), (-1.72, 2.28), (-0.95, 2.52), (-0.05, 2.42), (0.62, 2.20), (1.14, 2.26), (1.40, 2.66)])

    def quota(p):
        dx, dy = abs(p.x - xp) / kp, abs(p.y - yp)
        if dy > 0.3 or dx > 1.68:
            return 0.0
        return kp * (ALTO_PONTE if dx < 0.96 else 0.312 if dx < 1.29 else 0.134)

    fila = _lungo(cur, 0.372, 0.05)
    tot = fila[-1][2]
    oro = min(range(len(fila)), key=lambda i: (fila[i][0] - Vector((2.03, -0.62))).length)
    oro2 = min(range(len(fila)), key=lambda i: (fila[i][0] - Vector((-2.04, 1.62))).length)
    for i, (p, d, s) in enumerate(fila):
        v = math.degrees(math.atan2(d.x, d.y))
        k = oro - i                                     # quante tessere mancano all'onda
        g = 72 if k > 3 else {3: 66, 2: 52, 1: 33, 0: 9}.get(k, 0)
        m = tessera("oro", i == oro) if i in (oro, oro2) else tessera("legno" if i % 2 else "avorio")
        oggetto(m.mesh("m"), T((p.x, p.y, Z + quota(p) + 0.006)) @ _caduta(v, g))
    # filo della spinta, sotto le tessere
    c = Costruttore()
    fine = _lungo(cur, 0.06)
    toni = ("spinta_verde", "spinta_ambra", "spinta_rosso")
    for (p, d, s), (p2, d2, _) in zip(fine[:-1], fine[1:]):
        if abs(quota(p) - quota(p2)) > 0.01:
            continue
        t = s / tot
        col = toni[0] if t < 0.48 else toni[1] if t < 0.80 else toni[2]
        n, n2 = Vector((-d.y, d.x)) * 0.032, Vector((-d2.y, d2.x)) * 0.032
        z = Z + quota(p) + 0.006 + 0.022 * (abs(p.x + 0.35) < 0.90 and p.y < -1.6)
        q = [p - n, p2 - n2, p2 + n2, p + n]
        c.aggiungi([(a.x, a.y, z) for a in q], [[0, 1, 2, 3]], luminoso(col, col, 0.9), contorno=False)
    oggetto(c.mesh("filo"))

    # bersagli e fastidi
    metti(gong(), 1.42, 3.16, 0.98)
    metti(ponte(), xp, yp, kp)
    metti(campanella(True), 1.12, -1.18, 1.02)
    metti(mappamondo(), -1.05, 1.52, 0.88)
    metti(grammofono(), 0.55, 1.36, 0.84)
    metti(feltro(), -0.35, -2.10, 1.0, 4)
    metti(topo("cammina_1"), 0.02, -0.02, 1.35, 4)
    for i, (p, d, _) in enumerate(_lungo(_curva([(-0.05, -0.55), (-0.15, -1.0), (-0.60, -1.32), (-1.25, -1.36), (-1.80, -1.62), (-2.25, -2.1)]), 0.19)):
        n = Vector((-d.y, d.x)) * 0.055 * (-1) ** i
        metti(orma(), p.x + n.x, p.y + n.y, 1.25, math.degrees(math.atan2(d.x, -d.y)), Z + 0.003)
    # mano che dà il colpetto alla tessera d'oro
    metti(mano("aperta"), 2.20, -1.78, 1.12, -6, Z + 0.52)
    # cornice: lampade, libri, tazza, calamaio, sedia tagliata dal bordo
    metti(lampada("piena"), -2.30, -0.45, 1.05)
    metti(lampada("piena"), 2.42, 1.62, 0.92)
    metti(tazza(), -2.02, -3.48, 1.05, 30)
    metti(pila(4), 2.02, -3.42, 0.92, 12)
    metti(calamaio(), 0.72, -3.52, 0.95)
    metti(sedia(), -0.55, -4.75, 1.10, 180, 0)
    # luci: luna fredda dalla vetrata, pozze calde sotto le lampade e una generale sul tavolo
    luce("luna", 0.9, "#9FD0D8", direzione=(0.35, -0.55, -1.0), ang=3)
    faretto((-2.25, -0.75, Z + 3.4), (-1.0, -1.2, Z), 900, "calda", 78)
    faretto((2.3, 1.2, Z + 3.4), (1.1, 1.6, Z), 850, "calda", 74)
    faretto((0.3, -0.6, Z + 6.5), (0.0, -0.2, Z), 1500, "calda", 66, 1.0, 0.5)
    faretto((-1.2, 2.2, Z + 4.2), (-1.35, 4.9, Z + 0.6), 620, "#FFEBC4", 48, 1.0, 0.4)
    # camera a 70 gradi, lontana: quasi una pianta
    b = Vector((0, 0.58, Z))
    pos = b + Vector((0, -math.cos(rad(70)), math.sin(rad(70)))) * 30
    cam = camera(sc, pos, b, lente=100)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = 2 * math.atan(10.75 / 2 / 30)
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
    for nome, f in PEZZI.items():
        pulisci_oggetti()
        con_shape_key(nome, f(), None)
        rep[nome] = esporta(nome)
    # il mappamondo ha base e sfera come oggetti separati: la sfera gira attorno al suo asse locale
    pulisci_oggetti()
    con_shape_key("base", mappamondo_base().contorna(SP_CHIARO, chiaro=True), None)
    con_shape_key("sfera", mappamondo_sfera().contorna(SP_CHIARO, chiaro=True), None).matrix_world = GLOBO_M
    rep["mappamondo"] = esporta("mappamondo")
    for nome, (f, pose) in CON_POSE.items():
        pulisci_oggetti()
        tutte = {p: f(p) for p in pose}
        con_shape_key(nome, tutte[pose[0]], {p: tutte[p] for p in pose[1:]})
        rep[nome] = esporta(nome)
    print("TRIANGOLI:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if (SOLO is None and not SOLO_RENDER) or SOLO == "glb":
        esporta_tutto()


if __name__ == "__main__":
    main()
