"""
Coda di Mucca - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci (metà lato, pochi campioni)
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb   # un passo solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 metro. Lo schermo è il piano XZ: +X è la destra, +Z l'alto, la camera sta verso -Y ed
è poco rialzata. Marchesa dà la schiena alla camera (il muso di profilo del corpo è verso +Y);
testa, Firmino, insetti, gatto e giurati invece guardano la camera (-Y): si girano con Rz.

Per il passo degli sprite:
    corpo(), zampa(posa), orecchio(posa), testa(espressione)   -> i pezzi di Marchesa
    ATTACCHI                -> dove si montano i pezzi (coda, orecchie, testa, zampe)
    MACCHIE                 -> centri delle macchie, dove si posano le mosche
    marchesa(espr, ...)     -> la mucca montata senza coda
    segmento(), ciuffo(posa), punti_coda(angoli), coda(angoli, posa)
    firmino(posa, cappello, sgabello), cappello(), attacco_cappello(posa)
    secchio(livello), secchio_rovesciato(), gatto(posa), INSETTI[nome](ala), giurato(nome, posa)
    fondale(nome), paglia(), coccarda(colore), campanaccio(i), fiocco(i)

Le pose hanno la stessa topologia, così nei .glb diventano shape key (morph target): quello che in
una posa non si vede (latte, fango, ciuffo d'erba) è ridotto a un puntino dentro il corpo.
Stile: facce piatte, palette «Controra», contorno scuro sottile (Solidify a normali invertite).
Il giallo oro #FFD23F è solo della mosca d'oro; il contorno bianco solo di ciò che non va colpito.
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

CAMPIONI = 16 if PROVA else 48
rad = math.radians

# Palette «Controra»
COL = {
    "cobalto": "#1E6FD0", "azzurro": "#7DB9F0", "grano": "#F3CE63", "paglia": "#E9B93A",
    "panna": "#FFF3D6", "ruggine": "#A8481E", "terra": "#5B3420", "legno": "#8A5128",
    "denim": "#2D5DA8", "rosa": "#F2A08F", "zinco": "#A9B4BA", "notte": "#1F2A4D",
    "ottone": "#D99A1C", "oro": "#FFD23F", "gatto": "#E07B2A", "tafano": "#6B4A2A",
    "lucciola": "#E8FF7A",
    # derivati
    "ombra": "#2B1810", "bianco": "#FFFDF6", "nero": "#20151A", "pelle": "#EDB183",
    "pelle_scura": "#A9693F", "naso": "#DE8A62", "rosso": "#C93A2B", "rosa_scuro": "#CF7466",
    "denim_scuro": "#21477F", "grano_scuro": "#D3A640", "legno_scuro": "#66391B", "legno_chiaro": "#B57A42",
    "ala": "#E4F0FA", "bocca": "#5A231C", "latte": "#FFFEFA", "verde": "#7F8C3A", "verde_scuro": "#5F6E2E",
    "fango": "#6A4326", "corno": "#E3D3AE", "palpebra": "#E8C9A0", "palpebra_scura": "#8A3814",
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


def materiale_contorno_render(nome="contorno", colore="ombra"):
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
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

    def contorna(self, spess, m=None):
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
        self.aggiungi(vs2, fs2, m or materiale_contorno_render(), contorno=False)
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
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    # fatto a mano (bmesh.ops.bevel cambia l'ordine dei vertici da un giro all'altro): tre vertici per angolo,
    # uno su ciascuna delle tre facce che vi si incontrano
    v, idx = [], {}
    m = (sx / 2, sy / 2, sz / 2)
    segni = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for s in segni:
        for asse in range(3):
            idx[s, asse] = len(v)
            v.append(tuple(s[k] * (m[k] - (0 if k == asse else b)) for k in range(3)))
    f = [[idx[s, k] for k in range(3)] for s in segni]                          # gli otto angolini
    for asse in range(3):
        p, q = [k for k in range(3) if k != asse]

        def angolo(val):
            return tuple(val[k] for k in range(3))
        for u in (-1, 1):                                                       # le sei facce
            f.append([idx[angolo({asse: u, p: a, q: c}), asse] for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for a in (-1, 1):                                                       # i dodici spigoli lungo «asse»
            for c in (-1, 1):
                s0, s1 = angolo({asse: -1, p: a, q: c}), angolo({asse: 1, p: a, q: c})
                f.append([idx[s0, p], idx[s1, p], idx[s1, q], idx[s0, q]])
    for fa in f:                                                                # normali verso l'esterno
        A, B, C = (Vector(v[i]) for i in fa[:3])
        if (B - A).cross(C - A).dot(sum((Vector(v[i]) for i in fa), Vector())) < 0:
            fa.reverse()
    return v, f


def cerchio(r, n, cx=0.0, cy=0.0, a0=0.0, a1=360.0):
    """Punti di un cerchio (o di un arco, estremi compresi)."""
    tutto = abs(a1 - a0) >= 359.9
    k = n if tutto else n - 1
    return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / k)), cy + r * math.sin(rad(a0 + (a1 - a0) * i / k)))
            for i in range(n)]


def _vertici_non_contorno(c):
    """Vertici delle facce che non sono contorno (per appoggiare a terra la parte visibile)."""
    out = []
    for fa, mi in zip(c.f, c.m):
        if c.mats[mi].name != "contorno":
            for i in fa:
                out.append((c.v[i], fa))
    return out

PUNTINO = Sc(0.001, 0.001, 0.001)      # per far sparire un pezzo senza cambiare topologia


def se(visibile, M, dove=(0, 0, 0)):
    """La matrice M se il pezzo si vede, altrimenti un puntino nascosto in «dove»."""
    return M if visibile else T(dove) @ PUNTINO


def cono_punta(a, b, r, lati=5):
    """Ciocca o spina: tubo da a a b che finisce a punta."""
    a, b = Vector(a), Vector(b)
    return tubo([a, a.lerp(b, 0.55), b], [r, r * 0.75, r * 0.08], lati)


def occhio(c, M, r, pal=0.25, incl=0.0, sguardo=(0.0, 0.0), cpal="panna", iride=None, arco=False, pupilla=0.52, ciglia=False, giu=0.0, bordo=False):
    """Occhio da cartone che guarda verso +Y di M. pal: quanta parte copre la palpebra (0 aperto, 1 chiuso);
    incl: inclinazione della palpebra (positiva = arrabbiata); arco: chiuso e felice; giu: palpebra di sotto."""
    Mo = M @ Sc(1, 0.62, 1.12)
    c.aggiungi(*sfera(10, 6, r), mat("bianco", 0.35), M=Mo, contorno=bordo)
    px, pz = sguardo[0] * r * 0.42, sguardo[1] * r * 0.42
    c.aggiungi(*sfera(8, 6, r * pupilla), mat(iride or "nero", 0.3), M=Mo @ se(pal < 0.85, T((px, r * 0.78, pz)) @ Sc(1, 0.55, 1.1)), contorno=False)
    if iride:
        c.aggiungi(*sfera(6, 4, r * pupilla * 0.55), mat("nero", 0.3), M=Mo @ se(pal < 0.85, T((px, r * 0.97, pz)) @ Sc(1, 0.55, 1.1)), contorno=False)
    c.aggiungi(*ico(1, r * 0.15), mat("bianco", 0.35), M=Mo @ se(pal < 0.6, T((px + r * 0.17, r * 1.07, pz + r * 0.2))), contorno=False)
    # palpebra: calotta un po' più grande dell'occhio
    for quota, segno in ((pal, 1), (giu, -1)):
        th = max(0.2, math.acos(max(-0.9, 1 - 2 * quota)))
        R = r * 1.10
        prof = [(-R * math.cos(th * k / 3) * -segno, R * math.sin(th * k / 3)) for k in (3, 2, 1)] + [(segno * R, 0)]
        v, f = tornio(prof, 10, sfasa=0.0)
        c.aggiungi(v, f[1:] if len(f[0]) > 4 else f, mat(cpal), M=se(quota > 0.02, Mo @ Ry(-incl * segno)), contorno=False)
    zr = r * 1.10 * (1 - 2 * pal)
    if ciglia:                                       # ciglia da diva sul bordo della palpebra
        for x in (0.45, 0.75, 0.98):
            y = math.sqrt(max(0.05, 1.21 - x * x - (zr / r) ** 2 * 0.6)) * r * 0.75
            a = Vector((ciglia * x * r, y, zr))
            c.aggiungi(*cono_punta(a, a + Vector((ciglia * r * 0.42 * x, r * 0.3, r * (0.10 if pal > 0.8 else 0.42))), r * 0.11, 4), mat("nero"),
                       M=se(not arco, M @ Sc(1, 0.9, 1.1) @ Ry(-incl)), contorno=False)
    pti = [(math.cos(rad(a)) * r * 0.85, r * 0.72 + 0.1 * r * math.sin(rad(a)), math.sin(rad(a)) * r * 0.55 - r * 0.25) for a in (0, 36, 72, 108, 144, 180)]
    c.aggiungi(*tubo(pti, r * 0.13, 4), mat("nero"), M=se(arco, M), contorno=False)


def su_ellissoide(x, z, sx, sy, sz, davanti=1):
    """y della superficie di un ellissoide centrato nell'origine nel punto (x, z)."""
    return davanti * sy * math.sqrt(max(0.0, 1 - (x / sx) ** 2 - (z / sz) ** 2))


def bocca_curva(c, M, sx, sy, sz, largo, z, curva, r, storta=0.0, colore="bocca"):
    """Linea della bocca appoggiata a un ellissoide: curva > 0 sorride, < 0 è imbronciata."""
    pti = []
    for k in range(7):
        t = -1 + k / 3
        x = t * largo
        zz = z + curva * (t * t - 0.5) + storta * t
        pti.append((x, su_ellissoide(x, zz, sx, sy, sz) + r * 0.3, zz))
    c.aggiungi(*tubo(pti, [r * 0.5] + [r] * 5 + [r * 0.5], 5), mat(colore), M=M, contorno=False)

# ---------------------------------------------------------------------------
# MARCHESA: corpo, zampe, orecchie, testa (vista da dietro: il corpo guarda +Y, la testa si gira verso -Y)
# ---------------------------------------------------------------------------
# anelli del corpo: y, quota del centro, semilarghezza, semialtezza sopra e sotto
CORPO = [(-1.00, 1.32, 0.34, 0.40, 0.30), (-0.86, 1.31, 0.72, 0.66, 0.56), (-0.58, 1.29, 0.99, 0.82, 0.76), (-0.15, 1.27, 1.17, 0.89, 0.88),
         (0.32, 1.27, 1.20, 0.90, 0.90), (0.75, 1.30, 1.02, 0.84, 0.80), (1.05, 1.36, 0.62, 0.62, 0.54)]
# macchie viste da dietro: centro (x, z), raggi, inclinazione. Sono i posti dove si posano le mosche.
MACCHIE = [(-0.64, 1.70, 0.35, 0.23, 20), (0.62, 1.12, 0.30, 0.31, -15), (0.72, 1.88, 0.28, 0.15, -28), (-0.82, 0.90, 0.21, 0.20, 0), (-0.30, 1.20, 0.20, 0.17, 25)]
# dove si montano i pezzi, nelle coordinate del corpo
ATTACCHI = {"coda": (0.0, -0.95, 1.94), "testa": (0.76, 0.62, 1.98), "zampa_sx": (-0.56, -0.62, 0.0), "zampa_dx": (0.56, -0.62, 0.0)}
SCALA_TESTA = 1.17
ALTEZZA_ANCA = 0.86                    # perno della zampa: (0, 0, 0,86) nelle sue coordinate


def y_groppa(x, z):
    """y della superficie posteriore del corpo nel punto (x, z): per posarci una mosca."""
    for (y0, c0, w0, u0, d0), (y1, c1, w1, u1, d1) in zip(CORPO[:-1], CORPO[1:]):
        for k in range(12):
            t = k / 12
            y, cz, w, u, d = (a + (b - a) * t for a, b in ((y0, y1), (c0, c1), (w0, w1), (u0, u1), (d0, d1)))
            h = u if z > cz else d
            if abs(x / w) ** 2.3 + abs((z - cz) / h) ** 2.3 <= 1:
                return y
    return 0.4


def in_macchia(x, z):
    for cx, cz, rx, rz, a in MACCHIE:
        dx, dz = x - cx, z - cz
        ca, sa = math.cos(rad(a)), math.sin(rad(a))
        if ((dx * ca + dz * sa) / rx) ** 2 + ((dz * ca - dx * sa) / rz) ** 2 < 1:
            return True
    return False


def corpo():
    """Corpo a botte largo 2,4 e alto 1,8 con le macchie ruggine, la mammella, le zampe davanti e l'attacco della coda."""
    c = Costruttore()
    pa, ru, ro = mat("panna"), mat("ruggine"), mat("rosa")
    seg = 26
    # anelli infittiti, così le macchie hanno un bordo a poligoni leggibile
    an = []
    for A, B in zip(CORPO[:-1], CORPO[1:]):
        for t in (0.0, 0.5):
            an.append([a + (b - a) * t for a, b in zip(A, B)])
    an.append(list(CORPO[-1]))
    v = [(0, -1.05, 1.32)]
    for y, cz, w, u, d in an:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            s, co = math.sin(a), math.cos(a)
            e = 2 / 2.3
            v.append((w * math.copysign(abs(co) ** e, co), y, cz + (u if s > 0 else d) * math.copysign(abs(s) ** e, s)))
    v.append((0, 1.16, 1.36))
    n = len(an)
    f = [[0, 1 + (k + 1) % seg, 1 + k][::-1] for k in range(seg)]
    for i in range(n - 1):
        for k in range(seg):
            a, b = 1 + i * seg + k, 1 + i * seg + (k + 1) % seg
            q = [a, b, b + seg, a + seg][::-1]
            f += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if (i + k) % 2 else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]
    f += [[len(v) - 1, 1 + (n - 1) * seg + k, 1 + (n - 1) * seg + (k + 1) % seg][::-1] for k in range(seg)]
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in v]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    v, f = da_bm(bm)
    o = len(c.v)
    c.aggiungi(v, f, pa)
    c.mats.append(ru)
    for i, fa in enumerate(f):
        x, y, z = (sum(v[j][q] for j in fa) / 3 for q in range(3))
        if y < 0.75 and in_macchia(x, z):
            c.m[i] = 1
    # attacco della coda, ruggine
    c.aggiungi(*tubo([(0, -0.40, 2.08), (0, -0.66, 2.06), (0, -0.86, 1.97), (0, -0.96, 1.90)], [0.05, 0.15, 0.15, 0.085], 8), ru)
    # mammella con quattro capezzoli
    c.aggiungi(*sfera(12, 8, 1.0), ro, M=T((0, -0.62, 0.62)) @ Sc(0.36, 0.34, 0.27))
    for x, y in ((-0.17, -0.80), (0.17, -0.80), (-0.15, -0.52), (0.15, -0.52)):
        c.aggiungi(*tornio([(-0.15, 0), (-0.14, 0.035), (0.0, 0.05), (0.08, 0.06)], 7), mat("rosa_scuro"), M=T((x, y, 0.42)))
    # zampe davanti, che si intravedono sotto la pancia
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * 0.50, 0.70, 0.70), (s * 0.48, 0.72, 0.34), (s * 0.48, 0.70, 0.12)], [0.20, 0.11, 0.105], 8), pa)
        c.aggiungi(*tornio([(0.0, 0.15), (0.13, 0.115), (0.15, 0.0)], 8), mat("terra"), M=T((s * 0.48, 0.70, 0)))
    return c.contorna(0.020)

POSE_ZAMPA = ["a_terra", "scalcia"]


def zampa(posa="a_terra", lato=-1):
    """Zampa posteriore: coscia, garretto e zoccolo. Origine a terra sotto l'anca (il perno è a z = 0,86)."""
    c = Costruttore()
    pa = mat("panna")
    s = lato
    if posa == "a_terra":
        p = [(0, 0, 0.86), (s * 0.02, -0.12, 0.55), (s * 0.02, -0.02, 0.32), (s * 0.01, -0.06, 0.13)]
        Mz = T((s * 0.01, -0.07, 0))
    else:                                            # calcio indietro e in fuori, verso la camera
        p = [(0, 0, 0.86), (s * 0.12, -0.32, 0.80), (s * 0.34, -0.60, 0.80), (s * 0.50, -0.84, 0.88)]
        d = (Vector(p[3]) - Vector(p[2])).normalized()
        Mz = T(Vector(p[3]) + d * 0.10) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    c.aggiungi(*tubo(p, [0.27, 0.20, 0.115, 0.115], 9), pa)
    c.aggiungi(*tornio([(-0.13, 0.125), (0.0, 0.125)], 8), mat("ruggine"), M=Mz @ T((0, 0, 0.26)) @ Sc(1.02, 1.02, 0.6), contorno=False)
    c.aggiungi(*tornio([(0.0, 0.165), (0.14, 0.125), (0.16, 0.0)], 8), mat("terra"), M=Mz)
    c.aggiungi(*scatola(0.02, 0.05, 0.12), mat("nero"), M=Mz @ T((0, -0.140, 0.06)) @ Rx(-15), contorno=False)
    return c.contorna(0.018)

POSE_ORECCHIO = ["dritto", "basso", "indietro"]


def orecchio(posa="dritto", lato=1):
    """Orecchio con il perno nell'origine; lato = 1 a destra dello schermo. Il cartellino da concorso è a sinistra."""
    c = Costruttore()
    g = {"dritto": 12, "basso": -38, "indietro": 42}[posa]
    M = Rz(180) @ Sc(-lato, 1, 1) @ Ry(-g)
    prof = [(0.0, 0.0), (0.10, 0.085), (0.24, 0.095), (0.36, 0.015), (0.24, -0.085), (0.10, -0.07)]
    v = [(x, 0.0, z) for x, z in prof]
    dietro = [(x * 0.96, -0.07 if 0 < i < 5 and i != 3 else -0.03, z * 0.9) for i, (x, z) in enumerate(prof)]
    n = len(prof)
    f = [list(range(n)), [n + i for i in reversed(range(n))]] + [[(i + 1) % n, i, i + n, (i + 1) % n + n] for i in range(n)]
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in v + dietro]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    c.aggiungi(*da_bm(bm), mat("ruggine"), M=M)
    interno = [(x * 0.80 + 0.045, 0.006, z * 0.66) for x, z in prof]
    c.aggiungi(interno, [list(range(n))], mat("rosa"), M=M, contorno=False)
    if lato < 0:
        c.aggiungi(*blocco(0.075, 0.03, 0.085, 0.008), mat("azzurro"), M=M @ T((0.23, 0.015, -0.085)), contorno=False)
    return c.contorna(0.013)

ESPRESSIONI = {
    # pal: palpebre; incl: inclinazione; sg: sguardo; curva e storta: bocca; masc: mandibola (x, z)
    "rumina": dict(pal=0.36, incl=0, sg=(0.1, -0.35), curva=0.020, storta=0.014, masc=(0.045, -0.015), erba=True),
    "infastidita": dict(pal=0.33, incl=14, sg=(-0.9, -0.1), curva=-0.018, storta=-0.016, masc=(0, 0), giu=0.12),
    "furiosa": dict(pal=0.30, incl=26, sg=(-0.35, -0.3), curva=-0.045, masc=(0, -0.03), fumo=True, denti=True, giu=0.16),
    "offesa": dict(pal=0.42, incl=-10, sg=(1.0, 0.0), curva=-0.032, masc=(0, 0.01), gira=16, alza=8, stretta=0.6),
    "beata": dict(pal=0.97, incl=0, sg=(0, 0), curva=0.055, masc=(0, 0.0), guance=True, arco=True, gira=-6, alza=6),
}


def _telaio_testa(espr):
    p = ESPRESSIONI[espr]
    return T((0.08, -0.10, 0.90)) @ Rz(180 + p.get("gira", 0)) @ Rx(p.get("alza", 0) - 6)


def attacco_orecchio(espr, lato):
    """Matrice dell'orecchio (lato 1 = destra dello schermo) nelle coordinate della testa."""
    return Sc(SCALA_TESTA, SCALA_TESTA, SCALA_TESTA) @ T(_telaio_testa(espr) @ Vector((-lato * 0.265, -0.03, 0.115)))


def testa(espr="rumina", campana=0, con_orecchie=False):
    """La testa girata all'indietro, col collo, il nastro azzurro e il campanaccio. Guarda la camera (-Y).
    Origine alla base del collo; campana: quale dei quattro campanacci porta (None = nessuno)."""
    p = ESPRESSIONI[espr]
    c = Costruttore()
    pa, ru, ro = mat("panna"), mat("ruggine"), mat("rosa")
    collo = [(0, 0.10, -0.22), (0.0, 0.05, 0.10), (0.03, 0.0, 0.40), (0.07, -0.07, 0.74)]
    c.aggiungi(*tubo(collo, [0.36, 0.31, 0.26, 0.23], 10), pa)
    v, f = tubo(collo, [0.36, 0.31, 0.26, 0.23], 10)
    c.aggiungi([(x * 1.0, y, z) for x, y, z in v], [f[i] for i in (4, 5, 14, 15)], ru, M=T((0.0, -0.004, 0)), contorno=False)
    # nastro e campanaccio
    c.aggiungi(*anello(-0.045, 0.325, 0.045, 0.308, 14), mat("azzurro"), M=T((0.02, 0.025, 0.27)) @ Rx(4))
    if campana is not None:
        c.unisci(campanaccio(campana, contorno=False), M=T((0.02, -0.345, 0.02)) @ Sc(1.05, 1.05, 1.05))
    # testa: costruita verso +Y e poi girata
    Mt = _telaio_testa(espr)
    v, f = sfera(14, 9, 1.0)
    Mc = Mt @ T((0, 0, 0.02)) @ Sc(0.285, 0.26, 0.31)
    c.aggiungi(v, f, pa, M=Mc)
    im = c.mats.index(ru)
    base = len(c.f) - len(f)
    for i, fa in enumerate(f):                       # macchia sull'occhio
        x, y, z = (sum(v[j][q] for j in fa) / len(fa) for q in range(3))
        if x > 0.18 and z > -0.45:
            c.m[base + i] = im
    c.aggiungi(*tubo([(0, 0.06, -0.02), (0, 0.20, -0.14)], [0.235, 0.215], 10), pa, M=Mt)
    # musone rosa, narici, mandibola, bocca
    Mm = Mt @ T((0, 0.25, -0.19))
    sx, sy, sz = 0.265, 0.20, 0.175
    mx, mz = p["masc"]
    c.aggiungi(*sfera(12, 7, 1.0), materiale("rosa_mento", "#E08E7E"), M=Mm @ T((mx, -0.03, -0.105 + mz)) @ Sc(0.19, 0.16, 0.12))
    c.aggiungi(*sfera(14, 8, 1.0), ro, M=Mm @ Sc(sx, sy, sz))
    fur = p.get("fumo", False)
    for s in (-1, 1):
        x, z = s * 0.115, 0.055
        c.aggiungi(*sfera(8, 5, 0.040 if not fur else 0.052), mat("bocca"), M=Mm @ T((x, su_ellissoide(x, z, sx, sy, sz) - 0.006, z)) @ Ry(s * 25) @ Sc(1.15, 0.4, 0.8), contorno=False)
        # sbuffi dalle narici, solo quando è furiosa
        for k, (dx, dz, r) in enumerate(((0.10, 0.03, 0.045), (0.19, 0.07, 0.06), (0.30, 0.13, 0.045))):
            c.aggiungi(*ico(1, r), mat("bianco"), M=Mm @ se(fur, T((s * (0.16 + dx), 0.17, z + dz)) @ Sc(1.2, 0.7, 0.9)), contorno=False)
        c.aggiungi(*sfera(8, 5, 0.05), materiale("guance_mucca", "#F08A78"), M=Mt @ se(p.get("guance"), T((s * 0.205, 0.165, -0.055)) @ Sc(1.1, 0.4, 0.7)), contorno=False)
    st = p.get("stretta", 1.0)
    bocca_curva(c, Mm, sx, sy, sz, 0.15 * st, -0.070, p["curva"], 0.013, p.get("storta", 0))
    c.aggiungi(*blocco(0.17, 0.03, 0.05, 0.006), mat("bianco"), M=Mm @ se(p.get("denti"), T((0, 0.176, -0.092)) @ Rx(28)), contorno=False)
    # filo di paglia che spunta mentre rumina
    for a, b in (((0.06, 0.18, -0.08), (0.27, 0.32, -0.13)), ((0.08, 0.17, -0.09), (0.24, 0.32, -0.20))):
        c.aggiungi(*tubo([a, Vector(a).lerp(Vector(b), 0.5) + Vector((0, 0, 0.03)), b], [0.012, 0.011, 0.005], 4), mat("grano_scuro"), M=Mm @ se(p.get("erba"), Matrix.Identity(4)), contorno=False)
    # occhi da diva
    for s in (-1, 1):
        Mo = Mt @ T((s * 0.122, 0.205, 0.120)) @ Rz(-s * 14)
        occhio(c, Mo, 0.104, p["pal"], s * p["incl"], (p["sg"][0], p["sg"][1]), "palpebra_scura" if s > 0 else "palpebra", bordo=True, arco=p.get("arco", False), ciglia=s, giu=p.get("giu", 0.0))
        # corna e attacchi delle orecchie
        c.aggiungi(*tubo([(s * 0.16, -0.02, 0.24), (s * 0.245, 0.0, 0.34), (s * 0.235, 0.03, 0.45)], [0.062, 0.050, 0.012], 7), mat("corno"), M=Mt)
    # ciuffo sulla fronte
    for x, dx, dz in ((-0.07, -0.05, 0.03), (0.0, 0.02, -0.03), (0.07, 0.06, 0.02), (0.035, 0.0, 0.10), (-0.035, -0.02, 0.10)):
        c.aggiungi(*cono_punta((x, 0.09, 0.315), (x + dx, 0.24 - max(dz, 0) * 0.8, 0.245 + dz), 0.052, 5), mat("terra"), M=Mt)
    c.contorna(0.015)
    c.trasforma(Sc(SCALA_TESTA, SCALA_TESTA, SCALA_TESTA))
    if con_orecchie:
        po = {"infastidita": "indietro", "furiosa": "indietro", "offesa": "basso", "beata": "basso"}.get(espr, "dritto")
        for s in (-1, 1):
            c.unisci(orecchio(po, s), M=attacco_orecchio(espr, s))
    return c


def marchesa(espr="rumina", scalcia=None, campana=0):
    """Tutta la mucca meno la coda. scalcia: None, -1 (zampa sinistra) o 1."""
    c = corpo()
    for s, n in ((-1, "zampa_sx"), (1, "zampa_dx")):
        c.unisci(zampa("scalcia" if scalcia == s else "a_terra", s), M=T(ATTACCHI[n]))
    c.unisci(testa(espr, campana, True), M=T(ATTACCHI["testa"]))
    return c

# ---------------------------------------------------------------------------
# CODA: un segmento e un ciuffo, ripetuti e ruotati
# ---------------------------------------------------------------------------
N_SEGMENTI, L_SEGMENTO = 11, 0.25


def segmento():
    """Segmento di coda lungo 0,25 lungo +Z, con le punte tonde: girato attorno all'origine fa da giunto."""
    c = Costruttore()
    r = 0.068
    v, f = tornio([(-0.045, 0), (-0.03, r * 0.75), (0.0, r), (0.25, r), (0.28, r * 0.75), (0.295, 0)], 8)
    lati = f[16:24]
    c.aggiungi(v, [q for q in f if q not in lati], mat("ruggine"), contorno=False)
    c.aggiungi(v, lati, mat("ruggine"))
    return c.contorna(0.016)

POSE_CIUFFO = ["morbido", "schiocco"]


def ciuffo(posa="morbido"):
    """Ciuffo a pennello lungo 0,5: a riposo si chiude a punta, nello schiocco si schiaccia e si apre a ventaglio."""
    c = Costruttore()
    te, ch = mat("terra"), materiale("terra_chiara", "#7C4A2C")
    c.aggiungi(*tornio([(-0.04, 0), (-0.02, 0.055), (0.05, 0.078), (0.10, 0.07), (0.12, 0)], 8), mat("azzurro"))
    ciocche = [(0, 0)] + [(60 * k + 15, 1) for k in range(6)]
    for i, (a, d) in enumerate(ciocche):
        x, y = d * math.cos(rad(a)), d * math.sin(rad(a))
        if posa == "morbido":
            pti = [(x * 0.03, y * 0.03, 0.05), (x * 0.085, y * 0.075, 0.20), (x * 0.075, y * 0.06, 0.34), (x * 0.018 + 0.035, y * 0.012, 0.50 if d == 0 else 0.44 + 0.012 * i)]
            rr = [0.055, 0.075, 0.055, 0.005]
        else:
            u = (i - 3) / 3                          # ventaglio piatto nel piano dello schermo
            L = 0.50 - 0.13 * abs(u)
            an = u * 58
            pti = [(u * 0.03, 0, 0.05)] + [(math.sin(rad(an * k)) * L * q, 0.015 * (i % 2), 0.05 + math.cos(rad(an * k)) * (L - 0.05) * q) for k, q in ((0.8, 0.33), (0.95, 0.68), (1.1, 1.0))]
            rr = [0.050, 0.070, 0.058, 0.006]
        c.aggiungi(*tubo(pti, rr, 6), ch if i in (2, 5) else te)
    return c.contorna(0.016)


def punti_coda(angoli, base=(0, 0, 0)):
    """Matrici degli 11 segmenti e del ciuffo: angoli assoluti in gradi dalla verticale, positivi a destra (12 valori)."""
    p, out = Vector(base), []
    for a in angoli:
        M = T(p) @ Ry(a)
        out.append(M)
        p = M @ Vector((0, 0, L_SEGMENTO))
    return out


def coda(angoli, posa="morbido", base=(0, 0, 0)):
    """La coda montata come farà il canvas: segmenti via via più sottili e il ciuffo in fondo."""
    c, s = Costruttore(), segmento()
    mm = punti_coda(angoli, base)
    for i, M in enumerate(mm[:-1]):
        k = 1.12 - 0.040 * i
        c.unisci(s, M=M @ Sc(k, k, 1))
    c.unisci(ciuffo(posa), M=mm[-1])
    return c


def campanaccio(i=0, contorno=True):
    """Campanaccio da appendere al nastro: 0 semplice, 1 a bande, 2 a cuore, 3 da campionessa. Origine alla base."""
    c = Costruttore()
    ot = mat("ottone", 0.35, 0.35)
    sc = materiale("ottone_scuro", "#A8720F", 0.4, 0.35)
    larg = (1.0, 1.15, 0.95, 1.25)[i]
    c.aggiungi(*tornio([(0.035, 0.105), (0.055, 0.112), (0.16, 0.085), (0.21, 0.062), (0.225, 0)], (4, 8, 10, 8)[i], sfasa=0.5), ot, M=Sc(larg, 0.8, 1))
    c.aggiungi(*ico(1, 0.034), sc, M=T((0, 0, 0.03)))
    c.aggiungi(*tubo([(-0.035, 0, 0.215), (-0.035, 0, 0.262), (0.035, 0, 0.262), (0.035, 0, 0.215)], 0.013, 5), sc)
    if i == 1:
        for z, r in ((0.075, 0.112), (0.13, 0.099)):
            c.aggiungi(*anello(z, r, z + 0.022, r - 0.004, 8), mat("rosso"), M=Sc(larg, 0.8, 1), contorno=False)
    if i == 2:
        cu = [(0, -0.045), (0.045, 0.005), (0.040, 0.035), (0.018, 0.040), (0, 0.022), (-0.018, 0.040), (-0.040, 0.035), (-0.045, 0.005)]
        c.aggiungi(*prisma(cu, 0.02), mat("rosso"), M=T((0, -0.080, 0.115)) @ Rx(-14))
    if i == 3:
        for k in range(5):
            c.aggiungi(*ico(1, 0.020), mat("panna"), M=T((0.11 * (k - 2) / 2 * larg, -0.092 + 0.022 * abs(k - 2), 0.065)), contorno=False)
        st = [(0.046 * (1 if k % 2 == 0 else 0.45) * math.sin(rad(36 * k)), 0.046 * (1 if k % 2 == 0 else 0.45) * math.cos(rad(36 * k))) for k in range(10)]
        c.aggiungi(*prisma(st[::-1], 0.018), mat("azzurro"), M=T((0, -0.080, 0.135)) @ Rx(-14))
    return c.contorna(0.011) if contorno else c

COLORI_FIOCCO = [("azzurro", "panna"), ("rosso", "panna"), ("rosa", "azzurro"), ("denim", "panna")]


def fiocco(i=0):
    """Fiocco da coda: quattro modelli (semplice, a pois, doppio, con le code lunghe). Origine alla base."""
    c = Costruttore()
    a, b = COLORI_FIOCCO[i]
    ma, mb = mat(a), mat(b)
    z0 = 0.17
    for s in (-1, 1):
        for g, k in (((18, 1.0), (-22, 0.85)) if i == 2 else ((4, 1.0),)):
            M = T((0, 0, z0)) @ Sc(s, 1, 1) @ Ry(-g) @ Sc(k, 1, k)
            v = [(0.02, 0, 0.022), (0.17, 0.045, 0.085), (0.19, 0.045, -0.075), (0.02, 0, -0.022), (0.17, -0.045, 0.085), (0.19, -0.045, -0.075)]
            f = [[0, 3, 2, 1], [0, 4, 5, 3], [1, 2, 5, 4], [0, 1, 4], [3, 5, 2]]
            c.aggiungi(v, f, ma, M=M)
            if i == 1:
                for x, z in ((0.10, 0.02), (0.145, -0.03), (0.15, 0.045)):
                    c.aggiungi(*ico(1, 0.014), mb, M=M @ T((x, -0.030 - 0.12 * (x - 0.10), z)) @ Sc(1, 0.5, 1), contorno=False)
        l = 0.16 if i != 3 else 0.165
        c.aggiungi(*prisma([(0, 0), (s * 0.05, -l), (s * 0.085, -l + 0.03), (s * 0.12, -l * 0.9), (s * 0.03, 0.01)], 0.02), mb if i == 3 else ma, M=T((0, 0.012, z0)))
    c.aggiungi(*blocco(0.065, 0.075, 0.07, 0.016), mb, M=T((0, 0, z0)))
    return c.contorna(0.011)


def coccarda(colore="azzurro"):
    """Coccarda da concorso (azzurro, rosso o panna): rosetta pieghettata, tondo col musetto e due nastri."""
    c = Costruttore()
    m1 = mat(colore)
    m2 = mat("denim" if colore == "azzurro" else "panna" if colore == "rosso" else "rosa")
    zc = 0.34
    for s in (-1, 1):
        c.aggiungi(*prisma([(0, 0), (s * 0.06, -0.33), (s * 0.115, -0.27), (s * 0.17, -0.30), (s * 0.10, 0)], 0.018), m2 if s > 0 else m1, M=T((0, 0.02 + 0.006 * s, zc)))
    n = 18
    for r, y, m in ((0.20, 0.0, m1), (0.145, -0.022, m2)):
        v = [(0, y - 0.03, zc)] + [(r * (1 if k % 2 else 0.88) * math.cos(math.pi * k / n), y - (0.025 if k % 2 else 0), zc + r * (1 if k % 2 else 0.88) * math.sin(math.pi * k / n)) for k in range(2 * n)] + [(0, y + 0.02, zc)]
        f = [[0, 1 + k, 1 + (k + 1) % (2 * n)] for k in range(2 * n)] + [[2 * n + 1, 1 + (k + 1) % (2 * n), 1 + k] for k in range(2 * n)]
        c.aggiungi(v, f, m, contorno=False)
        if y == 0.0:                                 # bordo scuro: lo stesso giro di pieghe un po' più largo, dietro
            c.aggiungi([(x * 1.07, 0.012, zc + (z - zc) * 1.07) for x, _, z in v[1:-1]], [list(range(2 * n))], mat("ombra"), contorno=False)
    c.aggiungi(*cilindro(14, 0.092, None, 0.03), mat("bianco"), M=T((0, -0.055, zc)) @ Rx(90), contorno=False)
    # il musetto di Marchesa stilizzato
    c.aggiungi(*sfera(8, 5, 0.045), mat("ruggine"), M=T((0, -0.070, zc + 0.018)) @ Sc(1, 0.3, 1), contorno=False)
    c.aggiungi(*sfera(8, 5, 0.040), mat("rosa"), M=T((0, -0.080, zc - 0.022)) @ Sc(1.15, 0.3, 0.75), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*sfera(6, 4, 0.02), mat("ruggine"), M=T((s * 0.055, -0.070, zc + 0.036)) @ Sc(1.3, 0.3, 0.6), contorno=False)
        c.aggiungi(*ico(1, 0.008), mat("nero"), M=T((s * 0.017, -0.083, zc + 0.025)), contorno=False)
    c.contorna(0.011)
    return c.appoggia()

# ---------------------------------------------------------------------------
# FIRMINO il fattore, sgabello, cappello, secchio, gatto
# ---------------------------------------------------------------------------
SEDUTA = 0.30
# lean: busto in avanti; mani: posizione dal petto (x in fuori, y avanti, z dalle spalle); testa: su/giù
POSE_FIRMINO = {
    "munge_1": dict(lean=16, mani=((0.10, 0.40, -0.12), (0.10, 0.36, -0.27)), testa=10, pal=0.35, bocca=0.02),
    "munge_2": dict(lean=16, mani=((0.10, 0.36, -0.27), (0.10, 0.40, -0.12)), testa=6, rollio=4, pal=0.35, bocca=0.02),
    "si_ripara": dict(lean=26, mani=((0.10, 0.14, 0.44), (0.10, 0.18, 0.44)), testa=-10, pal=0.9, strizza=16, bocca=-0.03, trema=True),
    "colpito": dict(lean=-22, mani=((0.42, 0.10, 0.18), (0.42, 0.16, 0.05)), testa=16, rollio=-14, pal=0.0, urlo=True, sg=(0.2, 0.7), piedi=0.10, senza=True),
    "zuppo": dict(lean=6, mani=((0.16, 0.10, -0.34), (0.16, 0.10, -0.34)), testa=-4, pal=0.55, strizza=-20, bocca=-0.035, latte=True, giu=30, senza=True),
    "pollice_su": dict(lean=-4, mani=((0.12, 0.16, -0.32), (0.20, 0.30, 0.10)), testa=6, rollio=6, pal=0.12, strizza=-6, bocca=0.045, pollice=True, su=12),
    "in_piedi": dict(piedi2=((0, 0), (0, 0)), lean=0, mani=((0.14, 0.04, -0.36), (0.14, 0.04, -0.36)), testa=2, pal=0.3, bocca=0.02),
    "cammina_1": dict(piedi2=((0.17, 0.0), (-0.17, 0.06)), lean=8, mani=((0.12, -0.16, -0.32), (0.12, 0.20, -0.30)), testa=4, pal=0.3, bocca=0.02),
    "cammina_2": dict(piedi2=((-0.17, 0.06), (0.17, 0.0)), lean=8, mani=((0.12, 0.20, -0.30), (0.12, -0.16, -0.32)), testa=4, pal=0.3, bocca=0.02),
}
R_TESTA = 0.165


def _telaio_firmino(posa):
    """Matrici del busto e della testa (verso +Y, prima della mezza girata finale)."""
    p = POSE_FIRMINO[posa]
    z = 0.44 if "piedi2" in p else SEDUTA + 0.10
    Mb = T((0, 0, z)) @ Rx(-p["lean"])
    Mt = Mb @ T((0, 0.02, 0.575)) @ Rx(p["testa"]) @ Ry(p.get("rollio", 0))
    return Mb, Mt


def attacco_cappello(posa="munge_1"):
    """Matrice del cappello in testa a Firmino, nelle coordinate del modello finito."""
    return Rz(180) @ _telaio_firmino(posa)[1] @ T((0, -0.02, R_TESTA * 0.74)) @ Rx(4) @ Rz(180)


def cappello():
    """Cappello di paglia a tesa larga, con il nastro. Origine alla base."""
    c = Costruttore()
    pg = mat("paglia")
    c.aggiungi(*tornio([(0.0, 0.13), (-0.004, 0.27), (0.016, 0.275), (0.030, 0.150), (0.125, 0.120), (0.150, 0.075), (0.140, 0)], 14), pg)
    c.aggiungi(*anello(0.034, 0.156, 0.075, 0.145, 14), mat("rosso"), contorno=False)
    # paglia intrecciata: raggi più scuri sulla tesa e un filo scappato
    for k in range(7):
        a = 2 * math.pi * (k * 2 + 1.0) / 14
        c.aggiungi(*tubo([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.165, 0.033), (0.262, 0.022))], 0.006, 4), mat("grano_scuro"), contorno=False)
    c.aggiungi(*cono_punta((0.25, -0.05, 0.01), (0.33, -0.09, 0.045), 0.010, 4), pg, contorno=False)
    return c.contorna(0.013)


def sgabello():
    """Sgabello da mungitura a tre gambe, alto 0,30."""
    c = Costruttore()
    c.aggiungi(*tornio([(0.245, 0.165), (0.285, 0.175), (0.30, 0.16)], 10), mat("legno"))
    for a in (90, 210, 330):
        x, y = math.cos(rad(a)), math.sin(rad(a))
        c.aggiungi(*tubo([(x * 0.10, y * 0.10, 0.26), (x * 0.18, y * 0.18, 0.0)], [0.032, 0.024], 6), mat("legno_scuro"))
    return c.contorna(0.012)


def _quadri(c, profilo, seg, M):
    """Stoffa a quadri rossi e panna: un solido di rotazione con le facce a scacchi."""
    v, f = tornio(profilo, seg)
    for m, r in (("rosso", 0), ("panna", 1)):
        c.aggiungi(v, [fa for i, fa in enumerate(f) if (i + (i // seg if seg % 2 == 0 else 0)) % 2 == r], mat(m), M=M)


def _manica(c, pti, raggi, lati=8):
    v, f = tubo(pti, raggi, lati)
    for m, r in (("rosso", 0), ("panna", 1)):
        c.aggiungi(v, [fa for i, fa in enumerate(f) if (i + i // lati) % 2 == r], mat(m))


def firmino(posa="munge_1", con_cappello=True, con_sgabello=True):
    """Firmino guarda la camera; origine a terra sotto lo sgabello."""
    p = POSE_FIRMINO[posa]
    c = Costruttore()
    Mb, Mt = _telaio_firmino(posa)
    de, pe, ne = mat("denim"), mat("pelle"), mat("nero", 0.4)
    in_piedi = "piedi2" in p
    Mq = Mb @ Sc(1, 0.90, 1)
    # busto tondo: calzoni denim sotto, camicia a quadri sopra, pettorina e bretelle
    c.aggiungi(*tornio([(-0.12, 0.17), (-0.05, 0.255), (0.06, 0.285), (0.15, 0.285)], 12), de, M=Mq)
    _quadri(c, [(0.15, 0.280), (0.22, 0.268), (0.29, 0.240), (0.36, 0.195), (0.42, 0.10)], 12, Mq)
    c.aggiungi(*blocco(0.27, 0.05, 0.19, 0.02), de, M=Mb @ T((0, 0.243, 0.215)) @ Rx(14))
    c.aggiungi(*blocco(0.12, 0.02, 0.07, 0.006), mat("denim_scuro"), M=Mb @ T((0, 0.272, 0.215)) @ Rx(14), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([Mb @ Vector(q) for q in ((s * 0.11, 0.245, 0.27), (s * 0.115, 0.18, 0.375), (s * 0.10, 0.0, 0.425), (s * 0.09, -0.18, 0.37), (s * 0.05, -0.27, 0.15))], 0.026, 4, piatto=0.6), de, contorno=False)
        c.aggiungi(*ico(1, 0.021), mat("ottone"), M=Mb @ T((s * 0.105, 0.262, 0.285)), contorno=False)
    c.aggiungi(*cilindro(8, 0.075, None, 0.10), pe, M=Mb @ T((0, 0.01, 0.44)))
    # testa: guance, nasone, baffoni di paglia
    r = R_TESTA
    c.aggiungi(*sfera(12, 8, r), pe, M=Mt @ Sc(1.08, 1.0, 1.0))
    c.aggiungi(*tornio([(-0.05, r * 0.90), (0.03, r * 1.02), (0.075, r * 0.93)], 12), mat("grano_scuro"), M=Mt @ T((0, -0.045, 0.02)) @ Rx(-12), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*ico(1, r * 0.24), pe, M=Mt @ T((s * r * 1.07, 0, -0.01)) @ Sc(0.6, 0.9, 1.2))
        Mo = Mt @ T((s * r * 0.42, r * 0.80, r * 0.24))
        occhio(c, Mo, r * 0.32, p["pal"], s * p.get("strizza", 0), p.get("sg", (0, -0.1)), "pelle", pupilla=0.55, bordo=True)
        c.aggiungi(*blocco(r * 0.50, r * 0.16, r * 0.15, 0.006), mat("grano_scuro"), M=Mt @ T((s * r * 0.42, r * 0.92, r * (0.66 + (0.10 if p.get("urlo") else 0)))) @ Ry(-s * (p.get("strizza", 0) - (14 if p.get("urlo") else 0))), contorno=False)
        c.aggiungi(*ico(1, r * 0.22), materiale("guance", "#E98F6C"), M=Mt @ T((s * r * 0.70, r * 0.66, -r * 0.18)) @ Sc(1, 0.45, 0.8), contorno=False)
        giu, su = p.get("giu", 0), p.get("su", 0)
        b = Vector((s * r * 0.03, r * 1.02, -r * 0.33))
        pti = [b] + [b + Ry(s * (giu - su)) @ Vector(q) for q in ((s * r * 0.40, -r * 0.02, -r * 0.12), (s * r * 0.85, -r * 0.22, -r * 0.10), (s * r * 1.22, -r * 0.40, r * 0.16))]
        c.aggiungi(*tubo([Mt @ Vector(q) for q in pti], [r * 0.18, r * 0.24, r * 0.17, r * 0.03], 6), mat("grano_scuro"))
    c.aggiungi(*sfera(8, 6, r * 0.27), mat("naso"), M=Mt @ T((0, r * 1.08, -r * 0.12)) @ Sc(1.05, 0.95, 0.95))
    urlo = p.get("urlo", False)
    bocca_curva(c, Mt, r * 1.08, r, r, r * 0.34, -r * 0.62, p.get("bocca", 0) if not urlo else 0, r * 0.06)
    c.aggiungi(*sfera(8, 5, r * 0.26), mat("bocca"), M=Mt @ se(urlo, T((0, r * 0.76, -r * 0.62)) @ Sc(0.95, 0.5, 1.1)), contorno=False)
    # gambe: seduto a ginocchia larghe, oppure in piedi
    for i, s in enumerate((-1, 1)):
        anca = Mb @ Vector((s * 0.13, 0.02, -0.03))
        if in_piedi:
            y, z = p["piedi2"][i]
            pie, polo = Vector((s * 0.13, y, 0.06 + z)), Vector((s * 0.1, 1, 0))
        else:
            pie, polo = Vector((s * (0.21 + p.get("piedi", 0) * 0.5), 0.33 + p.get("piedi", 0), 0.06 + p.get("piedi", 0) * 0.6)), Vector((s * 0.5, 0.4, 1))
        gin, pie = ik(anca, pie, 0.21, 0.21, polo)
        c.aggiungi(*tubo([anca, gin, pie], [0.115, 0.095, 0.082], 8), de)
        d = (gin - pie).normalized()                 # risvolto dei calzoni
        c.aggiungi(*anello(0.03, 0.094, 0.085, 0.097, 8, sopra=True, sotto=True), mat("azzurro"), M=T(pie) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), contorno=False)
        c.aggiungi(*blocco(0.125, 0.23, 0.12, 0.035), mat("terra"), M=T((pie.x, pie.y + 0.045, pie.z)) @ Rx(18 if p.get("piedi") else 0))
    # braccia: spalla, gomito, mano; il pollice sporge solo quando approva
    for i, s in enumerate((-1, 1)):
        spalla = Mb @ Vector((s * 0.215, 0.02, 0.335))
        q = p["mani"][i]
        mano = spalla + Vector((s * (q[0] if not posa.startswith("munge") else -q[0]), q[1], q[2]))
        if posa == "si_ripara":
            mano = Mt @ Vector((s * 0.10, 0.06, 0.29 if i else 0.27))
        gom, mano = ik(spalla, mano, 0.20, 0.20, Vector((s, -0.2, -0.5 if posa != "si_ripara" else 0.1)))
        _manica(c, [spalla, spalla.lerp(gom, 0.5), gom], [0.085, 0.085, 0.076])
        c.aggiungi(*ico(1, 0.088), mat("rosso"), M=T(spalla))
        c.aggiungi(*tubo([gom, gom.lerp(mano, 0.25)], [0.080, 0.080], 8), mat("panna"))
        c.aggiungi(*tubo([gom, mano], [0.055, 0.050], 8), pe)
        d = (mano - gom).normalized()
        Mm = T(mano + d * 0.03) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4()
        su = p.get("pollice") and s == 1
        c.aggiungi(*sfera(8, 6, 0.072), pe, M=Mm @ Sc(1, 1.05, 0.95))
        a = Mm @ Vector((-s * 0.045, 0.02, 0.02))
        b = a + (Vector((-s * 0.012, 0.0, 0.135)) if su else (Mm.to_3x3() @ Vector((-s * 0.02, 0.05, 0.015))))
        c.aggiungi(*tubo([a, a.lerp(b, 0.6), b], [0.030, 0.030, 0.024], 6), pe)
        # goccioloni quando si ripara
        c.aggiungi(*tornio([(-0.03, 0), (-0.02, 0.022), (0.0, 0.024), (0.05, 0)], 6), mat("azzurro"), M=Mt @ se(p.get("trema"), T((s * r * 1.5, 0.08, r * (0.5 + 0.3 * i)))), contorno=False)
    # latte in testa, sulle spalle e che gocciola dai baffi
    la, L_ = mat("latte", 0.25), p.get("latte")
    c.aggiungi(*tornio([(-0.030, r * 1.02), (0.0, r * 1.12), (0.055, r * 0.95), (0.095, r * 0.5), (0.105, 0)], 11), la, M=Mt @ se(L_, T((0, -0.015, r * 0.52)) @ Rx(4)), contorno=True)
    for a, l in ((0, 0.10), (38, 0.16), (-36, 0.13), (85, 0.15), (-80, 0.19), (150, 0.12), (-140, 0.1)):
        q = Vector((math.sin(rad(a)) * r * 1.10, math.cos(rad(a)) * r * 1.06, r * 0.45))
        c.aggiungi(*tubo([q, q + Vector((0, 0.006, -l * 0.6)), q + Vector((0, 0.004, -l))], [0.050, 0.030, 0.036], 6), la, M=Mt @ se(L_, Matrix.Identity(4)), contorno=False)
    for x, y, z, k in ((-0.17, 0.08, 0.37, 1.0), (0.18, 0.06, 0.36, 1.1), (0.03, 0.262, 0.30, 0.8), (-0.10, 0.285, 0.10, 0.9), (0.13, 0.28, 0.07, 0.7), (-0.20, 0.20, 0.20, 0.7)):
        c.aggiungi(*sfera(7, 4, 0.062 * k), la, M=Mb @ se(L_, T((x, y, z)) @ Sc(1.15, 0.75, 0.9)), contorno=False)
        c.aggiungi(*tubo([(x, y + 0.012, z), (x, y + 0.024, z - 0.06 * k), (x, y + 0.026, z - 0.10 * k)], [0.056 * k, 0.030 * k, 0.034 * k], 6), la, M=Mb @ se(L_, Matrix.Identity(4)), contorno=False)
    c.trasforma(Rz(180))
    c.contorna(0.014)
    if con_sgabello and not in_piedi:
        c.unisci(sgabello())
    if con_cappello and not p.get("senza"):
        c.unisci(cappello(), M=attacco_cappello(posa))
    return c

LIVELLI = ["vuoto", "mezzo", "pieno"]


def secchio(livello="mezzo"):
    """Secchio di zinco alto 0,40 col manico giù e il latte a tre livelli."""
    c = Costruttore()
    zi, zs = mat("zinco", 0.35, 0.3), materiale("zinco_scuro", "#76838B", 0.4, 0.3)
    n = 14
    c.aggiungi(*tornio([(0.0, 0.0), (0.0, 0.145), (0.38, 0.205), (0.40, 0.215), (0.40, 0.193), (0.02, 0.135), (0.02, 0.0)], n), zi)
    for z, r in ((0.09, 0.163), (0.29, 0.195)):
        c.aggiungi(*anello(z, r, z + 0.028, r + 0.005, n), zs, contorno=False)
    q = {"vuoto": 0.045, "mezzo": 0.21, "pieno": 0.385}[livello]
    r = 0.135 + (0.193 - 0.135) * (q - 0.02) / 0.38
    gobba = {"vuoto": 0.004, "mezzo": 0.012, "pieno": 0.045}[livello]
    c.aggiungi(*tornio([(q, r * 0.99), (q + gobba * 0.7, r * 0.6), (q + gobba, 0)], n), mat("latte", 0.25), contorno=False)
    for k, (a, d) in enumerate(((20, 0.6), (140, 0.5), (260, 0.65), (75, 0.25), (310, 0.3))):      # schiuma
        s = livello == "pieno"
        c.aggiungi(*ico(1, 0.040 - 0.004 * k), mat("bianco"), M=se(s, T((math.cos(rad(a)) * r * d, math.sin(rad(a)) * r * d, q + gobba * 0.6)), (0, 0, 0.03)), contorno=False)
    pti = [(math.cos(rad(a)) * 0.215, -0.02 - math.sin(rad(a)) * 0.20, 0.37 - math.sin(rad(a)) * 0.13) for a in range(0, 181, 30)]
    c.aggiungi(*tubo(pti, 0.012, 5), zs)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.02, 0.06, 0.07, 0.006), zs, M=T((s * 0.21, 0, 0.36)))
    return c.contorna(0.013)


def secchio_rovesciato():
    """Il secchio sul fianco con la pozza di latte che si allarga."""
    c = Costruttore()
    s = secchio("vuoto")
    M = T((0.20, 0.05, 0.195)) @ Rz(-25) @ Ry(-100)
    c.unisci(s, M=M)
    random.seed(4)
    la = mat("latte", 0.25)
    n = 22
    b = [(-0.36 + 0.42 * math.cos(2 * math.pi * k / n) * random.uniform(0.82, 1.08), -0.12 + 0.24 * math.sin(2 * math.pi * k / n) * random.uniform(0.8, 1.1)) for k in range(n)]
    v = [(x, y, 0.004) for x, y in b] + [((x + 0.36) * 0.90 - 0.36, (y + 0.12) * 0.88 - 0.12, 0.028) for x, y in b] + [(-0.36, -0.12, 0.034)]
    f = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [[i + n, (i + 1) % n + n, 2 * n] for i in range(n)]
    c.aggiungi(v, f, la, contorno=False)
    c.aggiungi(*tubo([(0.03, 0.02, 0.10), (-0.10, -0.02, 0.055), (-0.22, -0.06, 0.025)], [0.10, 0.11, 0.09], 8, piatto=0.5), la, contorno=False)
    for x, y, r in ((-0.86, -0.02, 0.035), (-0.72, -0.40, 0.03), (0.02, -0.42, 0.028)):
        c.aggiungi(*sfera(8, 4, r), la, M=T((x, y, 0.008)) @ Sc(1, 1, 0.4), contorno=False)
    return c

POSE_GATTO = ["seduto", "seduto_bocca", "scappa_1", "scappa_2"]


def gatto(posa="seduto"):
    """Gatto rosso: seduto col naso in su che aspetta uno spruzzo di latte, oppure in fuga a balzi. Guarda la camera."""
    c = Costruttore()
    ro, sc, cr = mat("gatto"), materiale("gatto_scuro", "#B4551A"), mat("panna")
    ne = mat("nero", 0.4)
    aperta = posa == "seduto_bocca"
    if posa.startswith("seduto"):
        spina = [(0, -0.13, 0.07), (0, -0.11, 0.12), (0, -0.05, 0.17), (0, 0.0, 0.23), (0, 0.03, 0.29), (0, 0.045, 0.34), (0, 0.05, 0.38)]
        raggi = [0.07, 0.125, 0.130, 0.110, 0.092, 0.075, 0.05]
        Mt = T((0, 0.065, 0.43)) @ Rx(14 if not aperta else 30)
        coda_ = [(0.03, -0.18, 0.04), (0.14, -0.17, 0.035), (0.21, -0.07, 0.035), (0.20, 0.04, 0.04), (0.16, 0.10, 0.07)]
        zampe = [((-0.055, 0.05, 0.25), (-0.05, 0.11, 0.03)), ((0.055, 0.05, 0.25), (0.05, 0.11, 0.03)), ((-0.10, -0.06, 0.10), (-0.13, 0.07, 0.03)), ((0.10, -0.06, 0.10), (0.13, 0.07, 0.03))]
        largo = 1.0
    else:
        lungo = posa == "scappa_1"                   # galoppo disteso e galoppo raccolto
        z0 = 0.27 if lungo else 0.25
        spina = [(0, -0.25, z0 + 0.02), (0, -0.18, z0 + 0.03), (0, -0.09, z0 + (0.02 if lungo else 0.07)), (0, 0.0, z0 + (0.0 if lungo else 0.08)), (0, 0.09, z0), (0, 0.17, z0 + 0.01), (0, 0.22, z0 + 0.03)]
        raggi = [0.05, 0.095, 0.10, 0.10, 0.10, 0.085, 0.05]
        Mt = T((0, 0.29, z0 + 0.09)) @ Rx(6)
        coda_ = [(0, -0.26, z0 + 0.03), (0.01, -0.33, z0 + 0.12), (0.0, -0.36, z0 + 0.23), (-0.01, -0.35, z0 + 0.34), (0.01, -0.31, z0 + 0.43)]
        k = 1 if lungo else -0.55
        zampe = [((-0.06, 0.13, z0 - 0.02), (-0.065, 0.13 + 0.21 * k, 0.10 if lungo else 0.03)), ((0.06, 0.13, z0 - 0.02), (0.065, 0.13 + 0.15 * k, 0.07 if lungo else 0.06)),
                 ((-0.07, -0.17, z0), (-0.075, -0.17 - 0.22 * k, 0.09 if lungo else 0.03)), ((0.07, -0.17, z0), (0.075, -0.17 - 0.16 * k, 0.05 if lungo else 0.07))]
        largo = 1.0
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
    v, f_ = tubo(coda_, [0.042, 0.040, 0.038, 0.034, 0.016], 6)
    c.aggiungi(v, f_[:18], ro)
    c.aggiungi(v, f_[18:], sc)
    for a, b in zampe:
        a, b = Vector(a), Vector(b)
        c.aggiungi(*tubo([a, a.lerp(b, 0.55) + Vector((0, -0.012, 0)), b], [0.045, 0.034, 0.030], 6), ro)
        c.aggiungi(*sfera(6, 4, 0.038), cr, M=T(b + Vector((0, 0.014, 0))) @ Sc(1, 1.25, 0.75))
    c.aggiungi(*sfera(8, 5, 0.07), cr, M=se(posa.startswith("seduto"), T((0, 0.075, 0.27)) @ Sc(0.85, 0.55, 1.25), (0, 0, 0.25)), contorno=False)
    c.aggiungi(*sfera(12, 8, 0.115), ro, M=Mt @ Sc(1.12, 0.95, 0.92))
    fuga = posa.startswith("scappa")
    for s in (-1, 1):
        c.aggiungi(*cilindro(4, 0.054, 0.005, 0.11), ro, M=Mt @ T((s * 0.076, -0.005, 0.115)) @ Ry(s * (16 if not fuga else 42)) @ Rz(45) @ Sc(1, 0.7, 1))
        c.aggiungi(*cilindro(4, 0.032, 0.004, 0.07), mat("rosa"), M=Mt @ T((s * 0.075, 0.018, 0.108)) @ Ry(s * (16 if not fuga else 42)) @ Rz(45) @ Sc(1, 0.6, 1), contorno=False)
        c.aggiungi(*ico(1, 0.040), cr, M=Mt @ T((s * 0.027, 0.095, -0.036)), contorno=False)
        occhio(c, Mt @ T((s * 0.050, 0.092, 0.025)), 0.031, 0.0 if fuga else 0.12, -s * 6, (0, 0.6 if not fuga else 0.0), "gatto", pupilla=0.45 if fuga else 0.72)
        for dz in (-0.01, 0.012):
            c.aggiungi(*tubo([(s * 0.05, 0.12, -0.035), (s * 0.15, 0.11, -0.03 + dz * 2.5)], [0.0045, 0.002], 3), mat("bianco"), M=Mt, contorno=False)
        c.aggiungi(*scatola(0.013, 0.05, 0.012), sc, M=Mt @ T((s * 0.028, 0.055, 0.094)) @ Rx(-28), contorno=False)
    c.aggiungi(*ico(1, 0.017), mat("rosa_scuro"), M=Mt @ T((0, 0.128, -0.018)), contorno=False)
    c.aggiungi(*sfera(8, 5, 0.034), mat("bocca"), M=Mt @ se(aperta or fuga, T((0, 0.098, -0.078)) @ Sc(1, 0.6, 0.9)), contorno=False)
    c.aggiungi(*sfera(6, 4, 0.020), mat("rosa"), M=Mt @ se(aperta, T((0, 0.110, -0.090)) @ Sc(1, 0.7, 0.6)), contorno=False)
    c.trasforma(Rz(180))
    return c.contorna(0.013)

# ---------------------------------------------------------------------------
# INSETTI (0,2-0,35), ali su e ali giù. Guardano la camera; origine al centro in basso del corpo
# ---------------------------------------------------------------------------
ALI = ["su", "giu"]


def _ala(c, base, lungo, largo, alza, indietro, s, tilt, colore="ala"):
    """Un'ala a goccia sottile: alza = gradi sopra l'orizzonte, indietro = quanto punta alle spalle;
    tilt: rotazione del piano dell'ala, che compensa l'inclinazione del corpo e la mostra di faccia."""
    prof = [(0.0, 0.10), (0.35, 0.42), (0.72, 0.50), (1.0, 0.22), (0.95, -0.12), (0.55, -0.36), (0.18, -0.20)]
    pz = [(x * lungo, z * largo) for x, z in prof]
    M = T(base) @ Sc(s, 1, 1) @ Rz(-indietro) @ Ry(-alza) @ Rx(tilt)
    c.aggiungi(*prisma(pz, 0.012), mat(colore, 0.3), M=M)
    c.aggiungi(*tubo([(lungo * 0.08, -0.009, 0), (lungo * 0.80, -0.009, largo * 0.18)], [0.006, 0.003], 3), materiale("nervatura", "#9DB6CC"), M=M, contorno=False)


def _finisci_insetto(c, gradi, spess):
    """In volo gli insetti stanno a pancia in giù e muso in su: così da davanti si vedono anche le righe
    dell'addome. Poi li gira verso la camera, li contorna e li centra sulla base."""
    c.trasforma(Rz(180) @ Rx(gradi))
    c.contorna(spess)
    return c.appoggia()


def _spirale(c, M, r, verso=1):
    pti = [(math.cos(t) * r * t / 11 * verso, 0, math.sin(t) * r * t / 11) for t in [1.0 + 10 * k / 18 for k in range(19)]]
    c.aggiungi(*tubo(pti, r * 0.085, 4), mat("nero"), M=M, contorno=False)


def _stelline(c, z, r):
    """Tre stelline che girano sopra la testa (solo degli storditi)."""
    st = [(0.034 * (1 if k % 2 == 0 else 0.45) * math.sin(rad(36 * k)), 0.034 * (1 if k % 2 == 0 else 0.45) * math.cos(rad(36 * k))) for k in range(10)]
    for a in (20, 140, 265):
        c.aggiungi(*prisma(st, 0.014), mat("bianco"), M=T((math.cos(rad(a)) * r, math.sin(rad(a)) * r * 0.6, z)), contorno=False)


def mosca(ala="su", stordita=False, oro=False):
    """Mosca pigra blu notte con gli occhi rossi enormi; oro=True è la mosca d'oro con la coroncina."""
    c = Costruttore()
    co = mat("oro", 0.35) if oro else mat("notte", 0.45)
    c2 = materiale("oro_scuro", "#E0A818", 0.4) if oro else materiale("notte_chiara", "#3A4A7E", 0.45)
    c.aggiungi(*sfera(10, 7, 0.105), co, M=T((0, -0.075, 0.115)) @ Rx(-20) @ Sc(1, 1.15, 0.95))
    for d in (0.012, 0.058):                         # due righe più chiare attorno all'addome
        r0, r1 = (math.sqrt(0.105 ** 2 - q * q) * 1.05 for q in (d - 0.012, d + 0.012))
        c.aggiungi(*anello(d - 0.012, r0, d + 0.012, r1, 10), c2, M=T((0, -0.075, 0.115)) @ Rx(-20) @ Sc(1, 1.15, 0.95) @ Rx(90), contorno=False)
    c.aggiungi(*sfera(10, 7, 0.098), co, M=T((0, 0.055, 0.140)) @ Sc(1.1, 0.95, 0.95))
    for s in (-1, 1):
        Mo = T((s * 0.066, 0.115, 0.180)) @ Rz(-s * 18)
        if stordita:
            c.aggiungi(*sfera(10, 7, 0.066), mat("bianco"), M=Mo @ Sc(1, 0.8, 1.1))
            _spirale(c, Mo @ T((0, 0.058, 0)), 0.050, s)
        else:
            k = 0.80 if oro else 1.0
            c.aggiungi(*sfera(10, 7, 0.068 * k), mat("bianco" if oro else "rosso", 0.25), M=Mo @ Sc(1, 0.8, 1.12))
            c.aggiungi(*sfera(8, 5, 0.030), mat("nero", 0.3), M=Mo @ T((-s * 0.012, 0.046, 0.004)) @ Sc(0.9, 0.5, 1.2), contorno=False)
            c.aggiungi(*ico(1, 0.014), mat("bianco"), M=Mo @ T((0.012, 0.058, 0.030)), contorno=False)
        alza = {"su": 48, "giu": -8}[ala] if not stordita else (30 if s > 0 else -30)
        _ala(c, (s * 0.045, -0.02, 0.205), 0.20, 0.17, alza, 18, s, -26)
        for y, dy in ((0.07, 0.05), (0.02, 0.0), (-0.03, -0.05)):
            c.aggiungi(*tubo([(s * 0.05, y, 0.075), (s * 0.115, y + dy, 0.065 if not stordita else 0.10), (s * 0.135, y + dy * 1.6, 0.0 if not stordita else 0.03)], [0.011, 0.010, 0.007], 4), mat("nero"), contorno=False)
        c.aggiungi(*tubo([(s * 0.018, 0.10, 0.225), (s * 0.035, 0.13, 0.268)], [0.008, 0.005], 4), mat("nero"), contorno=False)
    # proboscide e bocca
    c.aggiungi(*tubo([(0, 0.13, 0.105), (0, 0.170, 0.075)], [0.014, 0.022], 6), mat("nero") if not oro else c2, contorno=False)
    if oro:
        # coroncina dritta sulla testa quando il muso è girato in su (42 gradi, vedi _finisci_insetto)
        Mc = T((0, 0.105, 0.222)) @ Rx(-42)
        c.aggiungi(*tornio([(0.0, 0.058), (0.030, 0.062), (0.030, 0.050), (0.0, 0.048)], 10), co, M=Mc)
        for k in range(5):
            a = 2 * math.pi * k / 5 + math.pi / 2
            P = (math.cos(a) * 0.056, math.sin(a) * 0.056)
            c.aggiungi(*tornio([(0, 0.024), (0.055, 0)], 4), co, M=Mc @ T((P[0], P[1], 0.026)))
            c.aggiungi(*ico(1, 0.013), mat("rosso"), M=Mc @ T((P[0] * 1.04, P[1] * 1.04, 0.084)), contorno=False)
    if stordita:
        _stelline(c, 0.31, 0.10)
    return _finisci_insetto(c, 42, 0.010)


def tafano(ala="su", stordito=False):
    """Tafano a righe: più lungo e massiccio, sopracciglia minacciose e pungiglione in bocca."""
    c = Costruttore()
    co, ch = mat("tafano"), materiale("tafano_riga", "#D9B06A")
    prof = [(-0.13, 0.0), (-0.115, 0.045), (-0.075, 0.085), (-0.03, 0.105), (0.02, 0.112), (0.07, 0.105), (0.115, 0.075), (0.13, 0)]
    v, f = tornio(prof, 10)
    M = T((0, -0.105, 0.125)) @ Rx(78)
    for m, r in ((co, 0), (ch, 1)):
        c.aggiungi(v, [fa for i, fa in enumerate(f) if (i // 10) % 2 == r], m, M=M)
    c.aggiungi(*sfera(10, 7, 0.112), co, M=T((0, 0.060, 0.150)) @ Sc(1.12, 0.9, 0.95))
    c.aggiungi(*tornio([(-0.02, 0.095), (0.0, 0.118), (0.025, 0.105)], 10), ch, M=T((0, -0.005, 0.160)) @ Rx(80), contorno=False)
    for s in (-1, 1):
        Mo = T((s * 0.060, 0.135, 0.180)) @ Rz(-s * 14)
        if stordito:
            c.aggiungi(*sfera(10, 7, 0.058), mat("bianco"), M=Mo @ Sc(1, 0.8, 1.1))
            _spirale(c, Mo @ T((0, 0.052, 0)), 0.045, s)
        else:
            c.aggiungi(*sfera(10, 7, 0.056), mat("verde", 0.3), M=Mo @ Sc(1, 0.8, 1.1))
            c.aggiungi(*sfera(8, 5, 0.026), mat("nero", 0.3), M=Mo @ T((-s * 0.010, 0.038, -0.002)) @ Sc(0.9, 0.5, 1.2), contorno=False)
        c.aggiungi(*blocco(0.105, 0.040, 0.034, 0.008), mat("nero"), M=T((s * 0.064, 0.168, 0.226)) @ Ry(-s * (24 if not stordito else -22)))
        alza = {"su": 46, "giu": -10}[ala] if not stordito else (32 if s > 0 else -28)
        _ala(c, (s * 0.050, -0.03, 0.225), 0.215, 0.15, alza, 24, s, -26)
        for y, dy in ((0.07, 0.05), (0.01, 0.0), (-0.05, -0.05)):
            c.aggiungi(*tubo([(s * 0.05, y, 0.075), (s * 0.13, y + dy, 0.070), (s * 0.155, y + dy * 1.6, 0.0)], [0.013, 0.011, 0.008], 4), mat("nero"), contorno=False)
    c.aggiungi(*cono_punta((0, 0.145, 0.115), (0, 0.235, 0.060), 0.020, 6), mat("nero"), contorno=False)
    if stordito:
        _stelline(c, 0.33, 0.11)
    return _finisci_insetto(c, 42, 0.010)


def zanzara(ala="su"):
    """Zanzara: corpo sottile, zampe lunghissime e proboscide diritta."""
    c = Costruttore()
    co, ch = materiale("zanzara", "#4B4452"), mat("panna")
    v, f = tubo([(0, 0.02, 0.215), (0, -0.05, 0.200), (0, -0.11, 0.170), (0, -0.16, 0.125)], [0.030, 0.034, 0.028, 0.010], 6)
    c.aggiungi(v, f, co)
    c.aggiungi(*anello(-0.010, 0.036, 0.010, 0.036, 6), ch, M=T((0, -0.075, 0.190)) @ Rx(65), contorno=False)
    c.aggiungi(*sfera(8, 6, 0.045), co, M=T((0, 0.020, 0.230)))
    c.aggiungi(*sfera(8, 6, 0.042), co, M=T((0, 0.075, 0.240)))
    for s in (-1, 1):
        occhio(c, T((s * 0.030, 0.105, 0.255)), 0.030, 0.2, s * 12, (0, -0.2), "terra", pupilla=0.5)
        alza = {"su": 55, "giu": 5}[ala]
        _ala(c, (s * 0.018, 0.0, 0.265), 0.165, 0.085, alza, 20, s, -4)
        for y, dy in ((0.05, 0.10), (0.02, 0.0), (-0.01, -0.10)):
            c.aggiungi(*tubo([(s * 0.02, y, 0.205), (s * 0.115, y + dy * 0.5, 0.235), (s * 0.150, y + dy, 0.0)], [0.009, 0.009, 0.006], 4), co, contorno=False)
    c.aggiungi(*tubo([(0, 0.110, 0.225), (0, 0.215, 0.165)], [0.010, 0.004], 5), mat("rosso"), contorno=False)
    return _finisci_insetto(c, 20, 0.008)


def farfalla(ala="su"):
    """Farfalla bianca del prato, da lasciare stare."""
    c = Costruttore()
    c.aggiungi(*tubo([(0, 0.07, 0.17), (0, 0.03, 0.165), (0, -0.05, 0.145), (0, -0.10, 0.12)], [0.018, 0.024, 0.020, 0.008], 6), mat("terra"))
    c.aggiungi(*sfera(8, 6, 0.032), mat("terra"), M=T((0, 0.095, 0.185)))
    alza = {"su": 58, "giu": 12}[ala]
    for s in (-1, 1):
        occhio(c, T((s * 0.018, 0.118, 0.195)), 0.017, 0.0, 0, (0, 0), "terra", pupilla=0.55)
        c.aggiungi(*tubo([(s * 0.01, 0.10, 0.212), (s * 0.03, 0.12, 0.262), (s * 0.05, 0.12, 0.275)], [0.005, 0.004, 0.007], 4), mat("terra"), contorno=False)
        for pz, M in (([(0, 0.0), (0.06, 0.11), (0.17, 0.15), (0.205, 0.09), (0.16, 0.0), (0.06, -0.03)], T((s * 0.012, 0.02, 0.17))),
                      ([(0, 0.0), (0.10, 0.01), (0.15, -0.05), (0.11, -0.125), (0.05, -0.10)], T((s * 0.012, -0.005, 0.16)))):
            Ma = M @ Sc(s, 1, 1) @ Ry(-alza * 0.45) @ Rx(-12)
            Ma = Ma @ Sc(1.0 if ala == "giu" else 0.72, 1, 1)
            c.aggiungi(*prisma(pz, 0.010), mat("bianco"), M=Ma)
            bx, bz = pz[2 if len(pz) == 6 else 3]
            c.aggiungi(*cilindro(7, 0.021, None, 0.004), mat("azzurro"), M=Ma @ T((bx * 0.78, -0.007, bz * 0.72)) @ Rx(90), contorno=False)
    return _finisci_insetto(c, 24, 0.009)


def lucciola(ala="su", spenta=False):
    """Lucciola con la pancia luminosa; spenta=True quando è stata colpita."""
    c = Costruttore()
    lu = materiale("pancia_spenta", "#8C9468") if spenta else materiale("lucciola_luce", "lucciola", emis=1.6)
    c.aggiungi(*sfera(10, 7, 0.098), lu, M=T((0, -0.045, 0.100)) @ Rx(-32) @ Sc(0.95, 1.05, 1.05))
    c.aggiungi(*sfera(10, 7, 0.070), mat("terra"), M=T((0, 0.045, 0.175)) @ Sc(1.1, 0.95, 0.9))
    c.aggiungi(*sfera(10, 7, 0.062), mat("ruggine"), M=T((0, 0.095, 0.215)))
    for s in (-1, 1):
        occhio(c, T((s * 0.030, 0.138, 0.228)), 0.032, 0.55 if spenta else 0.0, -s * 14 if spenta else 0, (0, 0.1), "ruggine", pupilla=0.6)
        c.aggiungi(*tubo([(s * 0.02, 0.10, 0.262), (s * 0.045, 0.115, 0.31), (s * 0.075, 0.115, 0.32)], [0.007, 0.006, 0.010], 4), mat("terra"), contorno=False)
        _ala(c, (s * 0.035, 0.01, 0.215), 0.175, 0.115, {"su": 48, "giu": 0}[ala], 22, s, -8)
        for y in (0.06, 0.02):
            c.aggiungi(*tubo([(s * 0.04, y, 0.13), (s * 0.09, y + 0.02, 0.105), (s * 0.095, y + 0.03, 0.055)], [0.009, 0.008, 0.006], 4), mat("terra"), contorno=False)
    bocca_curva(c, T((0, 0.095, 0.215)), 0.062, 0.062, 0.062, 0.022, -0.026, 0.012 if not spenta else -0.010, 0.005)
    return _finisci_insetto(c, 24, 0.009)

INSETTI = {
    "mosca": mosca, "tafano": tafano, "zanzara": zanzara, "mosca-oro": lambda ala="su": mosca(ala, oro=True), "farfalla": farfalla, "lucciola": lucciola,
}
STORDITI = {"mosca-stordita": lambda: mosca("su", True), "tafano-stordito": lambda: tafano("su", True), "lucciola-spenta": lambda: lucciola("giu", True)}

# ---------------------------------------------------------------------------
# GIURIA della fiera: tre mezzi busti col taccuino
# ---------------------------------------------------------------------------
POSE_GIURATO = ["tranquillo", "schizzato"]
GIURATI = {
    "signora": dict(giacca="rosa_scuro", pelle="pelle", testa=0.150, largo=0.92, capelli="terra"),
    "professore": dict(giacca="verde_scuro", pelle="pelle_scura", testa=0.150, largo=0.95, capelli="bianco"),
    "sindaco": dict(giacca="denim_scuro", pelle="pelle", testa=0.165, largo=1.18, capelli="nero"),
}


def giurato(nome="signora", posa="tranquillo"):
    """Mezzo busto (alto circa 0,85 senza cappello), taccuino nella sinistra e matita nella destra. Guarda la camera."""
    g = GIURATI[nome]
    sp = posa == "schizzato"
    c = Costruttore()
    gi, pe, ca = mat(g["giacca"]), mat(g["pelle"]), mat(g["capelli"])
    Mb = Rx(10 if sp else -3)
    Mq = Mb @ Sc(g["largo"], 0.78, 1)
    c.aggiungi(*tornio([(0.0, 0.255), (0.14, 0.265), (0.30, 0.255), (0.40, 0.205), (0.47, 0.09)], 12), gi, M=Mq)
    yb = 0.258 * 0.78
    c.aggiungi(*prisma([(0, 0.13), (0.085, 0.43), (-0.085, 0.43)], 0.05), mat("panna"), M=Mb @ T((0, yb - 0.035, 0)) @ Rx(6), contorno=False)
    c.aggiungi(*cilindro(8, 0.062, None, 0.12), pe, M=Mb @ T((0, 0.0, 0.50)))
    r = g["testa"]
    Mt = Mb @ T((0, 0.02, 0.655)) @ Rx(4 if not sp else 8) @ Ry(0 if not sp else -8)
    c.aggiungi(*sfera(12, 8, r), pe, M=Mt @ Sc(1.0 if nome != "sindaco" else 1.12, 0.96, 1.08))
    # viso
    for s in (-1, 1):
        c.aggiungi(*ico(1, r * 0.22), pe, M=Mt @ T((s * r * (1.0 if nome != "sindaco" else 1.12), 0, 0)) @ Sc(0.6, 0.9, 1.2))
        occhio(c, Mt @ T((s * r * 0.39, r * 0.78, r * 0.16)), r * (0.25 if not sp else 0.31), 0.0 if sp else 0.38, 0, (0, -0.35) if not sp else (0.0, 0.1), g["pelle"], pupilla=0.55 if not sp else 0.38, ciglia=s if nome == "signora" else False)
        c.aggiungi(*blocco(r * 0.44, r * 0.13, r * 0.12, 0.005), ca, M=Mt @ T((s * r * 0.42, r * 0.90, r * (0.56 if not sp else 0.72))) @ Ry(s * (4 if not sp else 16)), contorno=False)
    c.aggiungi(*sfera(8, 5, r * 0.22), materiale("naso_" + g["pelle"], {"pelle": "#DE8A62", "pelle_scura": "#8C522F"}[g["pelle"]]), M=Mt @ T((0, r * 1.0, -r * 0.08)) @ Sc(0.9, 1, 1), contorno=False)
    bocca_curva(c, Mt, r * 1.05, r * 0.96, r * 1.08, r * 0.28, -r * 0.50, r * 0.10 if not sp else 0, r * 0.05, colore="rosso" if nome == "signora" else "bocca")
    c.aggiungi(*sfera(8, 5, r * 0.24), mat("bocca"), M=Mt @ se(sp, T((0, r * 0.80, -r * 0.52)) @ Sc(1, 0.45, 1.05)), contorno=False)
    # taccuino e matita
    mani = ((-0.16, 0.27, 0.27), (0.11, 0.30, 0.30)) if not sp else ((-0.36, 0.17, 0.42), (0.34, 0.20, 0.50))
    for s, q in zip((-1, 1), mani):
        spalla = Mq @ Vector((s * 0.215, 0, 0.35))
        gom, mano = ik(spalla, Vector(q), 0.20, 0.20, Vector((s, -0.1, -0.7)))
        c.aggiungi(*ico(1, 0.080), gi, M=T(spalla))
        c.aggiungi(*tubo([spalla, gom, gom.lerp(mano, 0.8)], [0.076, 0.068, 0.058], 8), gi)
        c.aggiungi(*tubo([gom.lerp(mano, 0.78), gom.lerp(mano, 0.92)], [0.060, 0.056], 8), mat("panna"), contorno=False)
        c.aggiungi(*sfera(8, 6, 0.056), pe, M=T(mano))
        if s < 0:
            Mn = T(mano + Vector((0.03, 0.035, 0.085))) @ Rx(-28 if not sp else -5) @ Ry(8 if not sp else -20)
            c.aggiungi(*blocco(0.19, 0.022, 0.24, 0.006), mat("rosso"), M=Mn)
            c.aggiungi(*blocco(0.165, 0.012, 0.215, 0.003), mat("bianco"), M=Mn @ T((0, 0.012, 0)), contorno=False)
            for k in range(3):
                c.aggiungi(*scatola(0.10, 0.006, 0.010), mat("zinco"), M=Mn @ T((0, 0.019, 0.05 - 0.045 * k)), contorno=False)
        else:
            Mp = T(mano + Vector((0, 0.02, 0.03))) @ Ry(-24 if not sp else 35) @ Rx(-20)
            c.aggiungi(*cilindro(6, 0.013, None, 0.17), mat("ottone"), M=Mp @ T((0, 0, 0.03)), contorno=False)
            c.aggiungi(*cilindro(6, 0.013, 0.002, 0.03), mat("nero"), M=Mp @ T((0, 0, -0.07)) @ Rx(180), contorno=False)
    # ciascuno il suo
    if nome == "signora":
        for s in (-1, 1):
            c.aggiungi(*sfera(8, 6, r * 0.62), ca, M=Mt @ T((s * r * 0.72, -r * 0.35, -r * 0.35)) @ Sc(0.75, 0.9, 1.25))
            c.aggiungi(*ico(1, 0.022), mat("bianco"), M=Mt @ T((s * r * 1.02, r * 0.22, -r * 0.42)), contorno=False)
        c.aggiungi(*sfera(10, 6, r * 1.05), ca, M=Mt @ T((0, -r * 0.20, r * 0.20)))
        Mh = Mt @ T((0, -r * 0.05, r * 0.62)) @ Rx(10) @ Ry(0 if not sp else 16)
        c.aggiungi(*tornio([(0.0, 0.14), (-0.012, 0.335), (0.008, 0.340), (0.030, 0.155), (0.13, 0.128), (0.155, 0.07), (0.15, 0)], 16), mat("panna"), M=Mh)
        c.aggiungi(*anello(0.032, 0.160, 0.075, 0.150, 16), mat("rosso"), M=Mh, contorno=False)
        for k in range(5):
            c.aggiungi(*ico(1, 0.034), mat("azzurro"), M=Mh @ T((0.11 + 0.035 * math.cos(k * 1.257), 0.125 - 0.04, 0.055 + 0.035 * math.sin(k * 1.257))) @ Sc(1, 0.6, 1), contorno=False)
        c.aggiungi(*ico(1, 0.024), mat("panna"), M=Mh @ T((0.11, 0.11, 0.055)), contorno=False)
        for k in range(7):
            a = rad(-60 + 20 * k)
            c.aggiungi(*ico(1, 0.018), mat("bianco"), M=Mb @ T((math.sin(a) * 0.105, 0.075 + math.cos(a) * 0.085, 0.445 - math.cos(a) * 0.03)), contorno=False)
    elif nome == "professore":
        for s in (-1, 1):
            for a, z, k in ((0.10, 0.22, 0.40), (-0.35, 0.05, 0.46)):
                c.aggiungi(*ico(1, r * k), ca, M=Mt @ T((s * r * 0.86, r * (a - 0.2), r * z)))
            c.aggiungi(*cilindro(6, 0.042, 0.014, 0.075), mat("rosso"), M=Mb @ T((s * 0.040, yb - 0.02, 0.425)) @ Ry(90 * s))
        c.aggiungi(*cono_punta((0, r * 0.78, -r * 0.72), (0, r * 0.95, -r * 1.40), r * 0.30, 6), ca, M=Mt)
        # monocolo con la catenella: quando è schizzato salta via
        q = Vector((r * 0.39, r * 1.02, r * 0.16)) if not sp else Vector((r * 1.15, r * 1.25, r * 0.55))
        an = [q + Vector((math.cos(t) * r * 0.36, 0, math.sin(t) * r * 0.40)) for t in [2 * math.pi * k / 12 for k in range(13)]]
        c.aggiungi(*tubo(an, r * 0.055, 4), mat("ottone", 0.35, 0.3), M=Mt, contorno=False)
        fine = Mt.inverted() @ (Mb @ Vector((0.12, yb, 0.30)))
        c.aggiungi(*tubo([q + Vector((r * 0.36, 0, 0)), (q + fine) / 2 + Vector((0.05, 0.03, -0.03)), fine], 0.005, 3), mat("ottone", 0.35, 0.3), M=Mt, contorno=False)
    else:
        # fascia tricolore di traverso, capelli lisci, baffetti
        for k, col in enumerate(("verde_scuro", "bianco", "rosso")):
            pti = []
            for a in range(-70, 81, 25):
                z = 0.36 - 0.27 * (a + 70) / 150 + (k - 1) * -0.040
                R = 0.272 if z < 0.30 else 0.272 - (z - 0.30) * 0.45
                pti.append((math.sin(rad(a)) * R * g["largo"], math.cos(rad(a)) * R * 0.80, z))
            c.aggiungi(*tubo(pti, 0.024, 4, piatto=1.0), mat(col), M=Mb, contorno=False)
        c.aggiungi(*sfera(12, 7, r * 1.05), ca, M=Mt @ T((0, -r * 0.22, r * 0.24)) @ Sc(1.12, 0.95, 0.95))
        for s in (-1, 1):
            c.aggiungi(*tubo([(0, r * 0.98, -r * 0.30), (s * r * 0.35, r * 0.95, -r * 0.34), (s * r * 0.55, r * 0.82, -r * 0.24)], [r * 0.09, r * 0.10, r * 0.02], 5), ca, M=Mt, contorno=False)
        c.aggiungi(*cono_punta((0, r * 0.35, r * 1.10), (r * 0.25, r * 0.80, r * 1.05), r * 0.22, 5), ca, M=Mt)
    # schizzi di fango
    fa = mat("fango")
    for x, y, z, k in ((-0.45, 0.86, -0.30, 1.0), (0.62, 0.68, -0.38, 0.8), (0.05, 0.86, 0.60, 0.9), (-0.80, 0.55, 0.30, 0.7)):
        c.aggiungi(*sfera(8, 5, r * 0.26 * k), fa, M=Mt @ se(sp, T((x * r, y * r, z * r)) @ Sc(1.2, 0.55, 0.9)), contorno=False)
        c.aggiungi(*tubo([(x * r, y * r + 0.012, z * r), (x * r, y * r + 0.016, z * r - 0.06 * k)], [0.016 * k, 0.012 * k], 5), fa, M=Mt @ se(sp, Matrix.Identity(4)), contorno=False)
    for x, z, k in ((-0.14, 0.33, 1.0), (0.13, 0.17, 1.2), (-0.06, 0.10, 0.8), (0.17, 0.34, 0.7)):
        y = math.sqrt(max(0, 1 - (x / 0.26 / g["largo"]) ** 2)) * 0.205
        c.aggiungi(*sfera(8, 5, 0.050 * k), fa, M=Mb @ se(sp, T((x, y, z)) @ Sc(1.2, 0.6, 0.95), (0, 0, 0.2)), contorno=False)
        c.aggiungi(*tubo([(x, y + 0.016, z), (x, y + 0.022, z - 0.085 * k)], [0.032 * k, 0.018 * k], 5), fa, M=Mb @ se(sp, Matrix.Identity(4), (0, 0, 0.2)), contorno=False)
    c.trasforma(Rz(180))
    return c.contorna(0.013)

# ---------------------------------------------------------------------------
# FONDALI a strati bassi e paglia in primo piano. La mucca sta in y = 0, il cielo in fondo.
# ---------------------------------------------------------------------------
LARGO_F, ALTO_F, FONDO = 7.0, 8.4, 9.0             # semilarghezza, altezza e profondità dei fondali


def piena(nome, colore):
    """Tinta senza ombre (cielo, luna, lame di luce)."""
    m = materiale(nome, colore, rough=1.0, emis=1.0)
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0, 0, 0, 1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value = 0.0
    return m


def sfuma(a, b, t):
    a, b = COL.get(a, a).lstrip("#"), COL.get(b, b).lstrip("#")
    return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


def cielo(c, nome, basso, alto, z0=-1.0, z1=None, x0=-LARGO_F, x1=LARGO_F, y=FONDO, fasce=14, sfum=5.0):
    """Cielo a fasce sottili dal colore basso a quello alto: la sfumatura finisce a z0 + sfum."""
    z1 = ALTO_F if z1 is None else z1
    for i in range(fasce):
        a, b = z0 + sfum * i / fasce, z0 + sfum * (i + 1) / fasce
        if i == fasce - 1:
            b = z1
        c.aggiungi(*quad((x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)), piena("cielo_%s_%d" % (nome, i), sfuma(basso, alto, i / (fasce - 1))), contorno=False)


def cresta(c, colori, y, quote, seme, passo=0.7, base=-0.6, prof=1.2):
    """Colline: una striscia di grandi triangoli dal crinale (y) alla base più vicina, in due o tre tinte."""
    rnd = random.Random(seme)
    n = int(2 * LARGO_F / passo) + 1
    f = lambda x: sum(a * math.sin(x * w + ph) for a, w, ph in quote[1:]) + quote[0]
    righe = []
    for j, (k, dy) in enumerate(((1.0, 0.0), (0.62, -prof * 0.35), (0.28, -prof * 0.7), (0.0, -prof))):
        riga = []
        for i in range(n):
            x = -LARGO_F + passo * i
            z = base + (f(x) - base) * k
            riga.append((x + (rnd.uniform(-0.2, 0.2) if 0 < i < n - 1 and j else 0), y + dy + rnd.uniform(-0.12, 0.12) * (j > 0), z + rnd.uniform(-0.08, 0.08) * (0 < j < 3)))
        righe.append(riga)
    v = [p for r in righe for p in r]
    mm = [mat(x) if x in COL else materiale("m" + x, x) for x in colori]
    for j in range(3):
        for i in range(n - 1):
            a, b, d, e = j * n + i, j * n + i + 1, (j + 1) * n + i, (j + 1) * n + i + 1
            for t in ((a, d, e), (a, e, b)):
                m = mm[rnd.choice((0, 0, 0, 1, 1) if len(mm) < 3 else (0, 0, 1, 1, 2))]
                c.aggiungi([v[q] for q in t], [[0, 1, 2]], m, contorno=False)
    return f


def terreno(c, colori, y0=-7.0, y1=8.5, seme=3, passo=1.0):
    """Il suolo: grandi triangoli appena ondulati."""
    rnd = random.Random(seme)
    nx, ny = int(2 * LARGO_F / passo), int((y1 - y0) / passo)
    v = [(-LARGO_F + passo * i + (rnd.uniform(-.25, .25) if 0 < i < nx else 0), y0 + (y1 - y0) * j / ny + (rnd.uniform(-.25, .25) if 0 < j < ny else 0), -0.012 - rnd.uniform(0, 0.05)) for j in range(ny + 1) for i in range(nx + 1)]
    mm = [mat(x) if x in COL else materiale("m" + x, x) for x in colori]
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            for t in ((a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)):
                c.aggiungi([v[q] for q in t], [[0, 1, 2]], mm[rnd.randrange(len(mm))], contorno=False)


def balla(k=1.0):
    """Balla di fieno legata con due corde."""
    c = Costruttore()
    c.aggiungi(*blocco(0.95 * k, 0.55 * k, 0.50 * k, 0.05), mat("grano"), M=T((0, 0, 0.25 * k)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.035, 0.565 * k, 0.515 * k, 0.045), mat("legno_scuro"), M=T((s * 0.24 * k, 0, 0.25 * k)), contorno=False)
    rnd = random.Random(8)
    for i in range(14):
        x, z = rnd.uniform(-0.42, 0.42) * k, rnd.uniform(0.06, 0.44) * k
        c.aggiungi(*scatola(0.12 * k, 0.012, 0.014), mat("grano_scuro"), M=T((x, -0.278 * k, z)) @ Ry(rnd.uniform(-35, 35)), contorno=False)
    return c.contorna(0.02)


def fondale_prato():
    c = Costruttore()
    cielo(c, "prato", "azzurro", "cobalto", z0=0.6, sfum=3.4)
    c.aggiungi(*quad((-LARGO_F, FONDO, -1), (LARGO_F, FONDO, -1), (LARGO_F, FONDO, 0.6), (-LARGO_F, FONDO, 0.6)), piena("cielo_prato_0", sfuma("azzurro", "cobalto", 0)), contorno=False)
    cresta(c, ("#B9A45C", "#A8984F"), 8.6, (1.35, (0.22, 0.75, 0.4), (0.10, 1.9, 1.0)), 1, prof=1.4)
    cresta(c, ("grano", "#E6BD54"), 7.0, (0.95, (0.26, 0.62, 2.2), (0.08, 1.7, 0.2)), 2, prof=1.6)
    cresta(c, ("#DDB24A", "grano_scuro"), 5.3, (0.50, (0.14, 0.8, 4.0), (0.05, 2.1, 1.2)), 3, prof=1.6)
    terreno(c, ("#E3BC55", "#DAB04A", "#E9C661"))
    # staccionata
    a = Costruttore()
    for i in range(10):
        x = -6.3 + 1.4 * i
        a.aggiungi(*blocco(0.14, 0.12, 1.02 + 0.06 * (i % 3), 0.03), mat("legno"), M=T((x, 3.5, 0.50)) @ Ry((i % 3 - 1) * 2.0))
        for z in (0.42, 0.80) if i < 9 else ():
            a.aggiungi(*blocco(1.44, 0.06, 0.10, 0.02), mat("legno_chiaro"), M=T((x + 0.7, 3.42, z)) @ Ry(((i * 7 + int(z * 10)) % 5 - 2) * 0.9))
    # un albero solo, sulla collina a sinistra
    X, b = -1.42, Costruttore()
    b.aggiungi(*tubo([(0, 0, 0.0), (0.03, 0, 0.8), (-0.02, 0, 1.5)], [0.15, 0.10, 0.08], 7), mat("terra"))
    for x, z, r in ((0, 1.80, 0.52), (-0.42, 1.58, 0.36), (0.42, 1.55, 0.38), (0.12, 2.18, 0.34)):
        b.aggiungi(*ico(2, r), mat("verde" if r > 0.35 else "verde_scuro"), M=T((x, -0.1 * r, z)) @ Sc(1.1, 0.8, 0.9))
    a.unisci(b, M=T((X, 6.0, 0.42)) @ Sc(0.74, 0.74, 0.74))
    c.unisci(a.contorna(0.022))
    # tre nuvolette tonde e basse
    for x, z, k in ((3.2, 2.9, 0.8), (-4.4, 3.3, 1.0), (1.55, 2.25, 0.45)):
        for dx, dz, r in ((0, 0, 0.42), (0.45, -0.06, 0.30), (-0.45, -0.08, 0.28), (0.18, 0.16, 0.28)):
            c.aggiungi(*ico(1, r * k), materiale("nuvola", "#FDF7E8", emis=0.35), M=T((x + dx * k, 8.7, z + dz * k)) @ Sc(1.2, 0.35, 0.75), contorno=False)
    return c


def fondale_stalla():
    """Stalla: assi con lame di luce ai lati, travi e un grande portone aperto sul cielo del pomeriggio."""
    c = Costruttore()
    yp, L, H = 4.6, 1.42, 4.15                       # piano della parete, mezza larghezza e altezza del portone
    cielo(c, "stalla", "#CFE4F7", "azzurro", z0=0.2, sfum=4.5, z1=7.2, x0=-6.7, x1=6.7)
    cresta(c, ("grano", "#E6BD54"), 8.0, (0.62, (0.16, 0.62, 0.8), (0.05, 1.7, 0.2)), 5, prof=1.8)
    terreno(c, ("#C9954F", "#BD8745", "#D3A25B"))
    ls, lc = mat("legno"), materiale("asse_b", "#7C4823")
    luce_ = piena("lama", "#FFE9AE")
    for s in (-1, 1):
        i, x = 0, L
        while x < LARGO_F - 0.4:                          # assi verticali con una fessura luminosa fra l'una e l'altra
            w = 0.52 + 0.06 * ((i * 3) % 4)
            c.aggiungi(*scatola(w - 0.03, 0.10, ALTO_F), lc if i % 2 else ls, M=T((s * (x + w / 2), yp, ALTO_F / 2)), contorno=False)
            if i % 2 == 0:
                c.aggiungi(*scatola(0.030, 0.02, ALTO_F), luce_, M=T((s * (x + w), yp - 0.02, ALTO_F / 2)), contorno=False)
            x += w
            i += 1
        # lame di luce oblique che cadono sulle assi e sul pavimento
        for k in range(3):
            x0 = s * (L + 0.75 + 0.95 * k)
            c.aggiungi(*quad((x0, yp - 0.06, 0.6), (x0 + 0.16, yp - 0.06, 0.6), (x0 + 0.95, yp - 0.06, 3.7), (x0 + 0.85, yp - 0.06, 3.7)), materiale("lama_asse", "#C98A4E"), contorno=False)
    # assi sopra il portone
    for k in range(7):
        q = (ALTO_F - H) / 7
        z = H + q * (k + 0.5)
        c.aggiungi(*scatola(2 * L, 0.10, q - 0.03), ls if k % 2 else lc, M=T((0, yp, z)), contorno=False)
    a = Costruttore()
    for s in (-1, 1):
        a.aggiungi(*blocco(0.30, 0.30, H + 0.9, 0.04), mat("legno_scuro"), M=T((s * L, yp - 0.12, H / 2 - 0.1)))
        a.aggiungi(*tubo([(s * L, yp - 0.15, H - 0.70), (s * (L - 0.62), yp - 0.15, H + 0.0)], 0.10, 4), mat("legno_scuro"))
    a.aggiungi(*blocco(2 * L + 0.7, 0.32, 0.34, 0.04), mat("legno_scuro"), M=T((0, yp - 0.14, H + 0.10)))
    # mezza porta bassa e lanterna
    a.aggiungi(*blocco(2 * L - 0.3, 0.10, 0.16, 0.02), ls, M=T((0, yp + 0.05, 0.92)))
    a.aggiungi(*blocco(2 * L - 0.3, 0.10, 0.16, 0.02), ls, M=T((0, yp + 0.05, 0.48)))
    c.unisci(a.contorna(0.024))
    c.unisci(balla(1.1), M=T((-1.95, 2.9, 0)) @ Rz(8))
    c.unisci(balla(1.1), M=T((2.00, 2.9, 0)) @ Rz(-10))
    c.unisci(balla(1.0), M=T((2.10, 3.0, 0.55)) @ Rz(14))
    c.unisci(balla(1.0), M=T((-3.15, 2.9, 0)) @ Rz(-6))
    return c


def fondale_fiera():
    """Fiera del bestiame: tendone panna e rosso, bandierine, coccarde sul banco della giuria."""
    c = Costruttore()
    cielo(c, "fiera", "azzurro", "#2B79D6", z0=0.6, sfum=4.2)
    cresta(c, ("grano", "#E6BD54"), 8.4, (0.80, (0.18, 0.62, 1.2), (0.06, 1.7, 0.2)), 6, prof=1.6)
    terreno(c, ("#D9B25A", "#CFA44C", "#E0BC66"))
    a = Costruttore()
    for X, y, R, hm, hc in ((-1.75, 6.6, 1.55, 1.15, 2.55), (2.9, 7.0, 1.9, 1.2, 2.9)):
        n = 16
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0, p1 = Vector((math.cos(t0), math.sin(t0) * 0.6, 0)), Vector((math.cos(t1), math.sin(t1) * 0.6, 0))
            m = mat("rosso" if i % 2 else "panna")
            b = Vector((X, y, 0))
            a.aggiungi([b + p0 * R, b + p1 * R, b + p1 * R + Vector((0, 0, hm)), b + p0 * R + Vector((0, 0, hm))], [[0, 1, 2, 3]], m)
            a.aggiungi([b + p0 * R * 1.10 + Vector((0, 0, hm)), b + p1 * R * 1.10 + Vector((0, 0, hm)), b + p1 * R * 0.45 + Vector((0, 0, hm + (hc - hm) * 0.50)), b + p0 * R * 0.45 + Vector((0, 0, hm + (hc - hm) * 0.50)), b + Vector((0, 0, hc))],
                       [[0, 1, 2, 3], [3, 2, 4]], m)
            a.aggiungi([b + p0 * R * 1.10 + Vector((0, 0, hm + 0.01)), b + p1 * R * 1.10 + Vector((0, 0, hm + 0.01)), b + (p0 + p1) / 2 * R * 1.13 + Vector((0, 0, hm - 0.20))], [[0, 2, 1]], mat("panna" if i % 2 else "rosso"), contorno=False)
        a.aggiungi(*asta((X, y, hc - 0.05), (X, y, hc + 0.45), 0.025, 5), mat("legno_scuro"))
        a.aggiungi(*prisma([(0, 0), (0.34, -0.09), (0, -0.20)], 0.02), mat("azzurro"), M=T((X + 0.02, y, hc + 0.43)))
    # banco della giuria con le coccarde
    a.aggiungi(*blocco(4.6, 0.10, 0.52, 0.02), mat("panna"), M=T((0, 3.0, 0.28)))
    a.aggiungi(*blocco(4.8, 0.45, 0.08, 0.02), mat("legno"), M=T((0, 3.05, 0.56)))
    c.unisci(a.contorna(0.022))
    for i in range(9):
        c.aggiungi(*prisma([(-0.25, 0), (0.25, 0), (0, -0.22)], 0.02), mat("rosso"), M=T((-2.05 + 0.5125 * i, 2.93, 0.52)), contorno=False)
    # bandierine: due festoni alti
    cols = ("rosso", "panna", "azzurro", "ottone")
    for fx0, fx1, z, y, q in ((-6.6, 0.0, 4.75, 6.0, 0.9), (0.0, 6.6, 4.75, 6.0, 0.9)):
        n = 15
        P = [Vector((fx0 + (fx1 - fx0) * k / n, y, z - q * (1 - (2 * k / n - 1) ** 2))) for k in range(n + 1)]
        c.aggiungi(*tubo(P, 0.014, 4), mat("legno_scuro"), contorno=False)
        for k in range(n):
            m = (P[k] + P[k + 1]) / 2
            d = P[k + 1] - P[k]
            c.aggiungi(*prisma([(-0.15, 0), (0.15, 0), (0, -0.32)], 0.015), mat(cols[k % 4]), M=T(m) @ Ry(-math.degrees(math.atan2(d.z, d.x))), contorno=False)
    a = Costruttore()
    a.aggiungi(*asta((0, 6.0, 0), (0, 6.0, 4.85), 0.05, 6), mat("legno"))
    c.unisci(a.contorna(0.02))
    return c


def fondale_notte():
    """Notte di lucciole: colline blu, luna, stelle ed erba alta in controluce."""
    c = Costruttore()
    cielo(c, "notte", "#3F62A8", "#16214A", z0=0.4, sfum=4.6)
    # luna sfaccettata con l'alone
    X, Z = -1.05, 4.15
    for r, col, y in ((0.95, "#2B437F", 8.93), (0.72, "#3A5592", 8.90)):
        c.aggiungi([(X + r * math.cos(rad(a)), y, Z + r * math.sin(rad(a))) for a in range(0, 360, 20)], [list(range(18))], piena("alone_%d" % (r * 100), col), contorno=False)
    c.aggiungi(*ico(2, 0.50), materiale("luna", "#F6EFD6", emis=0.75), M=T((X, 8.8, Z)) @ Sc(1, 0.15, 1), contorno=False)
    for x, z, r in ((0.12, 0.14, 0.09), (-0.16, -0.05, 0.12), (0.08, -0.22, 0.07)):
        c.aggiungi(*cilindro(9, r, None, 0.01), piena("cratere", "#DCD3B4"), M=T((X + x, 8.70, Z + z)) @ Rx(90), contorno=False)
    rnd = random.Random(12)
    for i in range(46):
        x, z, r = rnd.uniform(-6.8, 6.8), rnd.uniform(2.4, 8.0), rnd.uniform(0.016, 0.036)
        if (x - X) ** 2 + (z - Z) ** 2 > 1.2:
            c.aggiungi([(x + r, 8.9, z), (x, 8.9, z + r * 1.5), (x - r, 8.9, z), (x, 8.9, z - r * 1.5)], [[0, 1, 2, 3]], piena("stella", "#DDE8FF"), contorno=False)
    cresta(c, ("#2C4A8A", "#274180"), 8.5, (1.35, (0.24, 0.75, 2.4), (0.08, 1.9, 0.0)), 7, prof=1.4)
    cresta(c, ("#22397A", "#1E3370"), 7.0, (0.90, (0.22, 0.62, 0.2), (0.07, 1.7, 1.2)), 8, prof=1.6)
    cresta(c, ("#1B2D63", "#182857"), 5.4, (0.48, (0.14, 0.8, 3.0), (0.05, 2.1, 1.2)), 9, prof=1.6)
    terreno(c, ("#3E4B63", "#384459", "#46546C"))
    for i in range(150):                             # erba alta: lame che si piegano
        x, y = rnd.uniform(-6.9, 6.9), rnd.uniform(3.0, 4.2)
        h, p, w = rnd.uniform(0.45, 1.05), rnd.uniform(-0.22, 0.22), rnd.uniform(0.035, 0.06)
        m = materiale("erba_%d" % (i % 3), ("#1C3A4E", "#24485A", "#16303F")[i % 3])
        c.aggiungi([(x - w, y, -0.05), (x + w, y, -0.05), (x + p * 0.4 + w * 0.7, y, h * 0.6), (x + p * 0.4 - w * 0.7, y, h * 0.6), (x + p, y, h)], [[0, 1, 2, 3], [3, 2, 4]], m, contorno=False)
    return c

FONDALI = {"stalla": fondale_stalla, "prato": fondale_prato, "fiera": fondale_fiera, "notte": fondale_notte}


def fondale(nome):
    return FONDALI[nome]()


def paglia():
    """Primo piano comune: lettiera di paglia che dalla mucca scende verso il pollice."""
    c = Costruttore()
    rnd = random.Random(21)
    W, y0, y1 = 3.6, -6.2, 0.9
    nx, ny = 18, 14
    # materasso ondulato: sale appena sotto la mucca e si perde ai bordi
    alt = lambda x, y: 0.075 * max(0.0, 1 - (x / W) ** 4) * min(1.0, (y1 - y) / 0.6) + 0.03 * math.sin(x * 3.1 + y) * math.sin(y * 2.3)
    v = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = -W + 2 * W * i / nx, y0 + (y1 - y0) * j / ny
            if 0 < i < nx and 0 < j < ny:
                x, y = x + rnd.uniform(-.1, .1), y + rnd.uniform(-.12, .12)
            bordo = i in (0, nx) or j == ny
            v.append((x, y + (rnd.uniform(-.2, .2) if j == ny else 0), -0.02 if bordo else max(0.012, alt(x, y) + rnd.uniform(-.012, .012))))
    mm = [mat("grano"), materiale("grano_b", "#EDC554"), materiale("grano_c", "#F7D77A")]
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            for t in ((a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)):
                c.aggiungi([v[q] for q in t], [[0, 1, 2]], mm[rnd.randrange(3)], contorno=False)
    fili = [mat("paglia"), mat("grano_scuro"), materiale("filo_chiaro", "#FFE9A6"), mat("grano")]
    for i in range(1150):                            # fili sparsi: strisce sottili, alcune ritte
        x, y = rnd.uniform(-W + 0.1, W - 0.1), rnd.uniform(y0 + 0.1, y1 - 0.15)
        a, l, w = rnd.uniform(0, 180), rnd.uniform(0.16, 0.42), rnd.uniform(0.010, 0.018)
        inc = rnd.uniform(-6, 6) if i % 6 else rnd.uniform(20, 55)
        z = max(0.012, alt(x, y)) + (0.030 if i % 6 else 0.0)
        M = T((x, y, z)) @ Rz(a) @ Ry(-inc)
        c.aggiungi([(-l / 2 if i % 6 else 0, -w, 0), (l / 2, -w * 0.6, 0.0), (l / 2, w * 0.6, 0.0), (-l / 2 if i % 6 else 0, w, 0)], [[0, 1, 2, 3]], fili[i % 4], M=M, contorno=False)
    return c

# ---------------------------------------------------------------------------
# EFFETTI: nel gioco li disegna il canvas; qui servono solo per il render della scena
# ---------------------------------------------------------------------------


def velo(nome, colore, alfa):
    """Tinta piena semitrasparente."""
    if nome in _MAT:
        return _MAT[nome]
    m = piena(nome, colore)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alfa
    return m


def stella(r, punte, dentro_=0.42, sfasa=0.0):
    n = punte * 2
    return [(r * (1 if k % 2 == 0 else dentro_) * math.sin(math.pi * (k + sfasa) / punte), r * (1 if k % 2 == 0 else dentro_) * math.cos(math.pi * (k + sfasa) / punte)) for k in range(n)]


def disco(poli, M, m, c):
    n = len(poli)
    cx, cz = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    c.aggiungi([(x, 0, z) for x, z in poli] + [(cx, 0, cz)], [[i, (i + 1) % n, n] for i in range(n)], m, M=M, contorno=False)


def scia(punti, larghezze, alfa=(0.05, 0.75), y=0.0, colore="bianco"):
    """Scia del ciuffo: nastro che si allarga e si schiarisce verso la punta."""
    c = Costruttore()
    n = len(punti)
    P = [Vector((x, y, z)) for x, z in punti]
    bordi = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        nn = Vector((-d.z, 0, d.x))
        bordi.append((P[i] + nn * larghezze[i], P[i] - nn * larghezze[i]))
    for i in range(n - 1):
        t = i / (n - 2)
        a = alfa[0] + (alfa[1] - alfa[0]) * t * t
        c.aggiungi([bordi[i][0], bordi[i][1], bordi[i + 1][1], bordi[i + 1][0]], [[0, 1, 2, 3]], velo("scia_%s_%d" % (colore, i), colore, round(a, 3)), contorno=False)
    return c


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
# Render 1: tutti i modelli e le pose principali, su una gradinata neutra
# ---------------------------------------------------------------------------


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EDF1F4", 0.62)
    c = Costruttore()
    neutro = materiale("vetrina", "#D3D0C8", rough=1.0)

    def metti(c, x, y, z, k=1.0, rz=0, rx=0):
        oggetto(c.mesh("m"), T((x, y, z)) @ Rx(rx) @ Rz(rz) @ Sc(k, k, k))

    # gradini dal basso (vicino) all'alto (lontano): profondità della pedata e altezza libera sopra
    righe = [(1.9, 1.75), (1.9, 1.65), (1.9, 1.75), (1.9, 2.25), (2.0, 2.45), (3.6, 4.75), (7.4, 4.0)]
    y, z, posto = 0.0, 0.0, []
    for d, h in righe:
        c.aggiungi(*scatola(80, d, 12.0), neutro, M=T((0, y + d / 2, z - 6.0)), contorno=False)
        posto.append((y, z, d))
        y, z = y + d, z + h - d * 0.10
    oggetto(c.mesh("vetrina"))

    # 1. gradino davanti: coccarde, campanacci, fiocchi, paglia
    y, z, d = posto[0]
    for i, col in enumerate(("azzurro", "rosso", "panna")):
        metti(coccarda(col), -10.3 + 1.35 * i, y + 0.9, z, 2.3)
    for i in range(4):
        metti(campanaccio(i), -5.9 + 1.25 * i, y + 0.9, z, 3.9)
        metti(fiocco(i), -0.6 + 1.75 * i, y + 0.9, z, 3.6)
    metti(paglia(), 8.9, y + 1.62, z, 0.26)
    # 2. insetti su due gradini: ali su, ali giù e storditi
    for r, nomi in ((2, ("mosca", "mosca-stordita", "tafano", "tafano-stordito", "mosca-oro")), (1, ("zanzara", "farfalla", "lucciola", "lucciola-spenta"))):
        y, z, d = posto[r]
        x = -10.1
        for n in nomi:
            for i, a in enumerate(ALI if n in INSETTI else (None,)):
                metti(INSETTI[n](a) if a else STORDITI[n](), x, y + 0.9, z + 0.02, 3.7, 26 - 52 * i if a else 0)
                x += 2.70 if r == 2 else 3.05
    # 3. giurati, gatto, secchi
    y, z, d = posto[3]
    for i, n in enumerate(GIURATI):
        for j, p in enumerate(POSE_GIURATO):
            metti(giurato(n, p), -10.4 + 3.3 * i + 1.6 * j, y + 0.9, z, 1.6)
    for i, p in enumerate(POSE_GATTO):
        metti(gatto(p), -0.45 + 1.28 * i, y + 0.9, z, 2.0, (0, 0, 68, 68)[i])
    for i, l in enumerate(LIVELLI):
        metti(secchio(l), 5.0 + 1.05 * i, y + 0.9, z + 0.10, 2.0, 0, 24)      # inclinati: si vede il livello
    metti(secchio_rovesciato(), 9.6, y + 0.9, z, 1.9)
    # 4. Firmino in nove pose, cappello, sgabello
    y, z, d = posto[4]
    for i, p in enumerate(POSE_FIRMINO):
        metti(firmino(p), -10.3 + 1.97 * i, y + 1.0, z, 1.55, {"munge_1": 40, "munge_2": 40, "cammina_1": 50, "cammina_2": 50}.get(p, 0))
    metti(cappello(), 7.8, y + 1.0, z, 1.9)
    metti(sgabello(), 9.7, y + 1.0, z, 1.9)
    # 5. Marchesa intera e a pezzi
    y, z, d = posto[5]
    ym = y + 1.8
    metti(marchesa("rumina"), -9.5, ym, z)
    metti(coda([-8, -14, -20, -24, -24, -18, -8, 6, 20, 32, 42, 50]), -9.5 + ATTACCHI["coda"][0], ym + ATTACCHI["coda"][1], z + ATTACCHI["coda"][2])
    metti(corpo(), -6.05, ym, z)
    metti(zampa("a_terra"), -4.2, ym - 0.6, z, 1.25)
    metti(zampa("scalcia"), -2.9, ym - 0.4, z, 1.25)
    for i, p in enumerate(POSE_ORECCHIO):
        metti(orecchio(p, 1), -4.0 + 0.85 * i, ym + 0.5, z + 2.75, 1.5)
    for i, p in enumerate(ESPRESSIONI):
        metti(testa(p, i % 4, True), -0.75 + 1.72 * i, ym, z + 0.33, 1.45)
    metti(segmento(), 8.15, ym - 0.6, z + 0.08, 2.0)
    metti(ciuffo("morbido"), 8.95, ym - 0.6, z + 0.08, 2.0)
    metti(ciuffo("schiocco"), 10.2, ym - 0.6, z + 0.08, 2.0)
    metti(coda([82, 76, 66, 52, 36, 20, 8, 0, -4, -8, -12, -16], "morbido"), 8.3, ym + 0.8, z + 1.75, 0.95)
    # 6. i quattro fondali in miniatura
    y, z, d = posto[6]
    for i, n in enumerate(FONDALI):
        metti(fondale(n), -8.55 + 5.70 * i, y + 3.0, z + 0.05, 0.39)
    luce("principale", 2.3, "#FFF4DE", direzione=(0.35, 0.55, -0.95), ang=4)
    luce("riempimento", 0.8, "#EAF1FA", direzione=(-0.6, 0.8, -0.35), ang=25)
    g = rad(14)
    alto = posto[6][1] + 0.05 + 8.4 * 0.39
    v0, v1 = 0.0 * math.sin(g) - 0.25, (posto[6][0] + 3.0 + 9 * 0.39) * math.sin(g) + alto * math.cos(g) + 0.25
    lato = max(v1 - v0, 23.3)
    print("alto:", round(v1 - v0, 2))
    vm = (v0 + v1) / 2
    ctr = Vector((0, 0, vm / math.cos(g)))
    camera(sc, ctr + Vector((0, -math.cos(g), math.sin(g))) * 60, ctr, orto=lato)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)

# ---------------------------------------------------------------------------
# Render 2: un momento di gioco
# ---------------------------------------------------------------------------
CODA_SCENA = [26, 29, 27, 21, 12, 1, -12, -26, -42, -56, -67, -75]


def render_scena():
    """Schiocco! Il pollice ha appena invertito: la coda fa la frusta, il ciuffo manda via tre mosche in
    fila, una è ancora posata su una macchia; Firmino munge sotto il cappello col contorno chiaro."""
    sc = svuota_scena()
    mondo(sc, "#BFD9F5", 0.62)

    def metti(c, x, y, z=0.0, k=1.0, rz=0, ry=0):
        return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Ry(ry) @ Sc(k, k, k))

    metti(fondale("prato"), 0, 0)
    metti(paglia(), 0, 0)
    metti(marchesa("infastidita"), 0, 0)
    base = Vector(ATTACCHI["coda"])
    metti(coda(CODA_SCENA, "schiocco"), *base)
    # punta della coda, scia, lampo
    M = T(base) @ punti_coda(CODA_SCENA)[-1]
    P = M @ Vector((0, 0, 0.36))
    pti = [(P.x + dx * 0.92, P.z + dz) for dx, dz in ((1.98, -0.62), (1.90, -0.28), (1.72, 0.04), (1.46, 0.29), (1.14, 0.44), (0.80, 0.47), (0.48, 0.38), (0.22, 0.22), (0.02, 0.02))]
    metti(scia(pti, [0.015, 0.03, 0.05, 0.075, 0.10, 0.125, 0.15, 0.17, 0.18], (0.10, 0.85)), 0, -0.60)
    c = Costruttore()
    disco(stella(0.62, 11, 0.52, 0.3), Matrix.Identity(4), velo("lampo_fuori", "bianco", 0.55), c)
    disco(stella(0.44, 11, 0.62, 0.0), T((0, -0.02, 0)), velo("lampo_dentro", "#FFF7D8", 0.95), c)
    metti(c, P.x - 0.10, -0.72, P.z + 0.02)
    # tre mosche in fila, spazzate via lungo un arco, con le stelline
    for dx, dz, k, ry in ((-0.42, 0.60, 1.05, -35), (-0.62, 0.02, 1.10, -70), (-0.46, -0.62, 1.05, -120)):
        metti(mosca("su", True), P.x + dx, -1.15, P.z + dz - 0.10, k, 0, ry)
        L = Vector((dx, 0, dz)).normalized()
        c = Costruttore()
        for off in (-0.06, 0.0, 0.06):               # trattini di velocità
            q = Vector((P.x, -1.0, P.z)) + L * 0.33 + Vector((-L.z, 0, L.x)) * off * 1.6
            c.aggiungi(*tubo([q, q + L * (0.14 if off else 0.18)], [0.004, 0.014], 4), piena("tratto", "bianco"), contorno=False)
        oggetto(c.mesh("tratti"))
    st = stella(0.075, 5, 0.45)
    for dx, dz, k in ((-0.18, 0.78, 1.0), (-0.84, 0.42, 0.8), (-0.82, -0.42, 0.9), (0.30, 0.62, 0.7), (-0.12, -0.60, 0.8)):
        c = Costruttore()
        c.aggiungi(*prisma(st, 0.02), piena("stellina", "bianco"))
        metti(c.contorna(0.012), P.x + dx, -1.1, P.z + dz, k, 0, dx * 60)
    # le altre: una posata su una macchia, il tafano che torna, la mosca d'oro che gira in cerchio
    mx, mz = MACCHIE[1][0], MACCHIE[1][1]
    metti(mosca("giu"), mx + 0.02, y_groppa(mx, mz) - 0.10, mz + 0.02, 1.0, 12)
    metti(tafano("su"), 1.42, -1.0, 3.84, 1.05, -30, 10)
    metti(mosca("su", oro=True), 1.22, -0.9, 4.72, 1.1, -25, -8)
    c = Costruttore()
    for k in range(9):
        a = rad(190 + 17 * k)
        c.aggiungi(*ico(1, 0.012 + 0.001 * k), piena("puntini", "#FFF3C4"), M=T((1.22 + 0.36 * math.cos(a), -0.8, 4.96 + 0.26 * math.sin(a))), contorno=False)
    # Firmino munge a sinistra, con il cappello segnato di bianco: è la cosa da non colpire
    Mf = T((-0.96, -1.35, 0.05)) @ Rz(52) @ Sc(1.12, 1.12, 1.12)
    oggetto(firmino("munge_1", False).mesh("firmino"), Mf)
    oggetto(cappello().mesh("cappello"), Mf @ attacco_cappello("munge_1"))
    h = Costruttore()
    n = cappello()
    h.aggiungi(n.v, [f for f, m in zip(n.f, n.m) if n.mats[m].name == "paglia"], mat("paglia"))
    h.contorna(0.040, materiale_contorno_render("contorno_bianco", "bianco"))
    h.f, h.m, h.bordo = zip(*[(f, m, b) for f, m, b in zip(h.f, h.m, h.bordo) if h.mats[m].name == "contorno_bianco"])
    oggetto(h.mesh("alone"), Mf @ attacco_cappello("munge_1"))
    metti(secchio("mezzo"), -0.13, -1.62, 0.05, 1.05)
    # uno spruzzo è per il gatto
    c = Costruttore()
    c.aggiungi(*tubo([(0.17, -0.94, 0.29), (0.21, -1.16, 0.46), (0.28, -1.42, 0.59), (0.37, -1.72, 0.67), (0.47, -2.04, 0.67), (0.585, -2.33, 0.57)],
                      [0.014, 0.018, 0.020, 0.022, 0.024, 0.026], 6), mat("latte", 0.25))
    for x, y, z, r in ((0.33, -1.62, 0.76, 0.020), (0.46, -2.0, 0.78, 0.016), (0.17, -1.1, 0.24, 0.018)):
        c.aggiungi(*ico(1, r), mat("latte", 0.25), M=T((x, y, z)))
    oggetto(c.contorna(0.007).mesh("spruzzo"))
    metti(gatto("seduto_bocca"), 0.71, -2.05, 0.05, 1.15, -28)
    # sole quasi a piombo di primo pomeriggio
    luce("sole", 2.8, "#FFEFC8", direzione=(0.22, 0.42, -1.0), ang=1.0)
    luce("rimbalzo", 0.75, "#FFE3B0", direzione=(-0.25, 1.0, 0.10), ang=40)
    b = Vector((0, -0.6, 2.23))
    g = rad(9)
    pos = b + Vector((0, -math.cos(g), math.sin(g))) * 20
    cam = camera(sc, pos, b, lente=100)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = 2 * math.atan(6.35 / 2 / 20)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)

# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------


def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)
    for m in list(bpy.data.materials):        # e i materiali non dipendono da ciò che è stato costruito prima
        bpy.data.materials.remove(m)
    _MAT.clear()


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

# modelli in una sola forma
PEZZI = {
    "marchesa-corpo": corpo, "coda-segmento": segmento, "sgabello": sgabello, "cappello": cappello, "secchio-rovesciato": secchio_rovesciato,
    **STORDITI,
    **{"campanaccio-%d" % (i + 1): (lambda i=i: campanaccio(i)) for i in range(4)},
    **{"fiocco-%d" % (i + 1): (lambda i=i: fiocco(i)) for i in range(4)},
    **{"coccarda-%s" % n: (lambda n=n: coccarda(n)) for n in ("azzurro", "rosso", "panna")},
    **{"fondale-%s" % n: f for n, f in FONDALI.items()},
    "paglia": paglia,
}
# modelli con le pose (la prima è la forma di base, le altre sono shape key)
CON_POSE = {
    "marchesa-zampa": (zampa, POSE_ZAMPA), "marchesa-orecchio": (orecchio, POSE_ORECCHIO), "marchesa-testa": (testa, list(ESPRESSIONI)),
    "coda-ciuffo": (ciuffo, POSE_CIUFFO),
    "firmino": (lambda p: firmino(p, False, False), list(POSE_FIRMINO)),
    "secchio": (secchio, LIVELLI), "gatto": (gatto, POSE_GATTO),
    **{n: (f, ALI) for n, f in INSETTI.items()},
    **{"giurato-" + n: (lambda p, n=n: giurato(n, p), POSE_GIURATO) for n in GIURATI},
}


def _daccapo(f, *a):
    """Costruisce un modello ripartendo dalla prima misura di blocco(): così ogni .glb esce identico a ogni giro."""
    _BLOCCHI[0] = 0
    return f(*a)


def esporta_tutto():
    rep = {}
    for nome, f in PEZZI.items():
        pulisci_oggetti()
        con_shape_key(nome, _daccapo(f), None)
        rep[nome] = esporta(nome)
    for nome, (f, pose) in CON_POSE.items():
        pulisci_oggetti()
        tutte = {p: _daccapo(f, p) for p in pose}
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
    if SOLO == "glb" or (SOLO is None and not SOLO_RENDER):
        esporta_tutto()

if __name__ == "__main__":
    main()
