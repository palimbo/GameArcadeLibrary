"""
La Corda la Giri Tu - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci (2 thread)
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb   # una parte sola

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 metro. +X è la destra dello schermo, +Z l'alto, la camera guarda verso +Y: i personaggi
nascono rivolti verso -Y (verso chi gioca) e si girano a tre quarti quando si mettono in scena.
Origine alla base, al centro. Anche nella posa «in_aria» il punto più basso è a z = 0: è il canvas
che solleva lo sprite. Il braccio di Bettolina ha l'origine sulla spalla e pende verso -Z.

Per il passo degli sprite:
    ANIMALI[nome](posa)      -> Costruttore     POSE_ANIMALI[nome]  -> le sue pose
    bettolina(posa)          -> corpo senza il braccio destro      braccio()  -> il braccio
    SPALLA                   -> dove si attacca il braccio, nel riferimento di Bettolina
    paletto(posa), finestra(posa), spruzzo(fase)
    FONDALI[nome]() / TERRENI[nome]()  -> i quattro cortili, fondale e terreno separati
    PEZZI[nome]()            -> ombre, corde, merendine, gessi e segnali
    corda(A, B, raggio, gradi)         -> la corda in un istante del giro (0 = a terra)
    con_contorno(c)          -> aggiunge il contorno scuro (le funzioni qui sopra lo fanno già)

Le pose di uno stesso modello hanno la stessa topologia, così nei .glb diventano shape key (morph
target): le parti che in una posa non ci sono restano, ridotte a un punto dentro il corpo.
Stile: facce piatte, palette «Dopo il temporale», contorno blu notte su personaggi e oggetti,
nessun contorno sui fondali. L'oro c'è solo sulla fetta di terra e sull'ombra dei doppi giri.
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
USCITA = sys.argv[sys.argv.index("--uscita") + 1] if "--uscita" in sys.argv else QUI

CAMPIONI = 14 if PROVA else 56
SPESS = 0.013            # spessore del contorno
rad = math.radians

# Palette «Dopo il temporale»
COL = {
    "asfalto": "#8C86B5", "pervinca": "#A9B8F0", "rosa": "#F3B6C4", "limone": "#FFE14A",
    "rosso": "#EF476F", "lime": "#8FD14F", "celeste": "#9FD8F5", "turchese": "#3EC6C0",
    "viola": "#8E6BD8", "lilla": "#B79CED", "bianco": "#FFFDF5", "notte": "#2B2D5B",
    "oro": "#FFC83D",
    # colori propri di un modello e derivati
    "becco": "#FF9A3C", "capra": "#EFE6DA", "pelle": "#FFD3B0", "guancia": "#FF9DAE", "crema": "#FFF0C9",
    "limone_scuro": "#F2C832", "lime_scuro": "#74B53B", "turchese_scuro": "#23979C", "lilla_chiaro": "#D3C1F7",
    "lingua": "#FF7E93", "bocca": "#7A2B52", "legno": "#C98F5F", "legno_scuro": "#A06B45", "pane": "#F0C27B",
    "salsiccia": "#E8735A", "tarta": "#D9EE9C", "menta": "#A9E5CF", "sabbia": "#F7E3BC", "sabbia_ch": "#FFF3D8",
    "rosa_ch": "#F9D0D8", "rosa_sc": "#E2A0B4", "asfalto_ch": "#A7A1CB", "asfalto_sc": "#7D77A8",
    "muro_scuola": "#BFE2F4", "vetro": "#8FB4DE", "ferro": "#9A8FC2", "sera": "#8088CF", "sera_sc": "#6C70B4",
    "tetto": "#7F6FB5", "tetto_ch": "#9C8ACB", "comignolo": "#D79BB4", "lucina": "#FFF0B8", "verde_ch": "#B5DDA0",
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


def materiale(nome, colore, rough=0.6, metal=0.0, emis=0.0, alfa=1.0):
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
    bsdf.inputs["Alpha"].default_value = alfa
    if emis:
        bsdf.inputs["Emission Color"].default_value = lineare(colore)
        bsdf.inputs["Emission Strength"].default_value = emis
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m


def mat(nome, rough=0.6):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=rough)


def mat_acqua():
    """Pozzanghere: quasi uno specchio, tinto di pervinca."""
    return materiale("acqua", "#C3CFFA", rough=0.05, metal=0.85)


def mat_contorno():
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio (le facce hanno le
    normali verso l'interno), trasparente altrove e per tutti gli altri raggi."""
    nome = "contorno"
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    nuovo = nt.nodes.new
    out, geo, lp = nuovo("ShaderNodeOutputMaterial"), nuovo("ShaderNodeNewGeometry"), nuovo("ShaderNodeLightPath")
    inv, mx = nuovo("ShaderNodeMath"), nuovo("ShaderNodeMath")
    inv.operation, mx.operation = "SUBTRACT", "MAXIMUM"
    inv.inputs[0].default_value = 1.0
    em, tr, mix = nuovo("ShaderNodeEmission"), nuovo("ShaderNodeBsdfTransparent"), nuovo("ShaderNodeMixShader")
    em.inputs["Color"].default_value = lineare("notte")
    nt.links.new(lp.outputs["Is Camera Ray"], inv.inputs[1])
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(inv.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare("notte")
    _MAT[nome] = m
    return m


def mat_contorno_glb():
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb", "notte", rough=1.0)
    m.use_backface_culling = True
    return m


# ---------------------------------------------------------------------------
# Matrici
# ---------------------------------------------------------------------------
T = Matrix.Translation
I4 = Matrix.Identity(4)


def Sc(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1.0))


def Rx(g):
    return Matrix.Rotation(rad(g), 4, "X")


def Ry(g):
    return Matrix.Rotation(rad(g), 4, "Y")


def Rz(g):
    return Matrix.Rotation(rad(g), 4, "Z")


def se(visibile):
    """Matrice per le parti che ci sono solo in certe pose: se non servono si riducono a un punto."""
    return I4 if visibile else Sc(1e-4)


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce e materiali
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.mats, self.bordo = [], [], [], [], []

    def aggiungi(self, verts, facce, m, M=None, contorno=True):
        o = len(self.v)
        self.v += [tuple(M @ Vector(p)) if M is not None else tuple(p) for p in verts]
        gira = M is not None and M.determinant() < 0      # gli specchiati vanno rivoltati
        if m not in self.mats:
            self.mats.append(m)
        mi = self.mats.index(m)
        for fa in facce:
            fa = [o + i for i in fa]
            self.f.append(fa[::-1] if gira else fa)
            self.m.append(mi)
            self.bordo.append(contorno)

    def unisci(self, altro, M=I4):
        """Aggiunge un altro Costruttore (con i suoi materiali e il suo contorno)."""
        o = len(self.v)
        self.v += [tuple(M @ Vector(p)) for p in altro.v]
        for fa, mi, b in zip(altro.f, altro.m, altro.bordo):
            m = altro.mats[mi]
            if m not in self.mats:
                self.mats.append(m)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(m))
            self.bordo.append(b)
        return self

    def trasforma(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        return self

    def appoggia(self):
        """Porta il punto più basso a z = 0."""
        z = min(p[2] for p in self.v)
        self.v = [(p[0], p[1], p[2] - z) for p in self.v]
        return self

    def contorna(self, spess=SPESS):
        """Guscio esterno rivoltato: ogni vertice va in fuori lungo la sua normale media. Fatto a mano
        (e non col Solidify) perché la topologia non cambi mai da una posa all'altra."""
        norm, idx = {}, [i for i, b in enumerate(self.bordo) if b]
        for i in idx:
            p = [Vector(self.v[k]) for k in self.f[i]]
            n = Vector((0, 0, 0))
            for k in range(1, len(p) - 1):
                n += (p[k] - p[0]).cross(p[k + 1] - p[0])
            if n.length < 1e-9:                # parte nascosta: resta un punto
                continue
            n.normalize()
            for k in self.f[i]:
                norm.setdefault(k, []).append(n)
        mappa, vs = {}, []
        for i in idx:
            for k in self.f[i]:
                if k in mappa:
                    continue
                mappa[k] = len(vs)
                p, ns = Vector(self.v[k]), norm.get(k)
                if ns:
                    s = sum(ns, Vector((0, 0, 0)))
                    s = s.normalized() if s.length > 1e-6 else ns[0]
                    cosm = max(0.55, min(s.dot(n) for n in ns))
                    p = p + s * (spess / cosm)
                vs.append(tuple(p))
        self.aggiungi(vs, [[mappa[k] for k in reversed(self.f[i])] for i in idx], mat_contorno(), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(mat_contorno_glb() if per_glb and m.name == "contorno" else m)
        for p, mi in zip(me.polygons, self.m):
            p.material_index = mi
            p.use_smooth = False
        me.update()
        return me


def con_contorno(c, spess=SPESS):
    return c.contorna(spess)


# ---------------------------------------------------------------------------
# Forme di base (vertici, facce) con le normali verso l'esterno
# ---------------------------------------------------------------------------
def tornio(profilo, seg=8, sfasa=0.5):
    """Solido di rotazione attorno a z. profilo = [(z, r)] dal basso in alto, r = 0 ai poli."""
    v, f, anelli = [], [], []
    for z, r in profilo:
        if r == 0:
            anelli.append([len(v)])
            v.append((0, 0, z))
        else:
            anelli.append(list(range(len(v), len(v) + seg)))
            v += [(r * math.cos(2 * math.pi * (k + sfasa) / seg), r * math.sin(2 * math.pi * (k + sfasa) / seg), z) for k in range(seg)]
    if len(anelli[0]) > 1:
        f.append(anelli[0][::-1])
    for A, B in zip(anelli[:-1], anelli[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            if len(A) == 1:
                f.append([A[0], B[j], B[k]])
            elif len(B) == 1:
                f.append([A[k], A[j], B[0]])
            else:
                f.append([A[k], A[j], B[j], B[k]])
    if len(anelli[-1]) > 1:
        f.append(anelli[-1])
    return v, f


def sfera(seg=10, anelli=7, r=1.0):
    """Sfera a spicchi con i poli su z."""
    return tornio([(-r, 0)] + [(-r * math.cos(math.pi * k / anelli), r * math.sin(math.pi * k / anelli)) for k in range(1, anelli)] + [(r, 0)], seg)


def cilindro(seg=8, r1=1.0, r2=None, h=1.0):
    """Cilindro o tronco di cono lungo z, centrato nell'origine."""
    return tornio([(-h / 2, r1), (h / 2, r1 if r2 is None else r2)], seg)


def scatola(sx, sy, sz):
    """Parallelepipedo centrato nell'origine."""
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(a, b, c) for c in (-z, z) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))]
    return v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo con gli spigoli smussati, centrato nell'origine."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, sx * 0.45, sy * 0.45, sz * 0.45), segments=1, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    v, f = [tuple(x.co) for x in bm.verts], [[x.index for x in fa.verts] for fa in bm.faces]
    bm.free()
    return v, f


def tubo(percorso, raggi, lati=6, piatto=1.0):
    """Tubo chiuso lungo una polilinea (trasporto parallelo del riferimento)."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    if not hasattr(raggi, "__len__"):
        raggi = [raggi] * n
    D = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(D[0].z) < 0.9 else Vector((1, 0, 0))
    N = (ref - D[0] * ref.dot(D[0])).normalized()
    v, f = [], []
    for i in range(n):
        if i > 0:
            asse = D[i - 1].cross(D[i])
            if asse.length > 1e-6:
                N = Matrix.Rotation(D[i - 1].angle(D[i]), 3, asse.normalized()) @ N
            N = (N - D[i] * N.dot(D[i])).normalized()
        B = D[i].cross(N)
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
    """Estrude un contorno (x, z) antiorario visto dalla camera lungo y, centrato in y = 0."""
    n = len(contorno)
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    f = [list(range(n)), list(reversed(range(n, 2 * n)))]
    f += [[(i + 1) % n, i, i + n, (i + 1) % n + n] for i in range(n)]
    return v, f


def piastra(poli, z0=0.0, z1=0.02):
    """Estrude in altezza un poligono (x, y) antiorario visto dall'alto."""
    n = len(poli)
    v = [(x, y, z0) for x, y in poli] + [(x, y, z1) for x, y in poli]
    f = [list(reversed(range(n))), list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return v, f


def lenzuolo(poli, z=0.0):
    """Solo la faccia di sopra di un poligono (x, y)."""
    return [(x, y, z) for x, y in poli], [list(range(len(poli)))]


def tratto(punti, largo, z=0.0, chiuso=False):
    """Striscia piatta sul terreno lungo una polilinea (x, y): i segni di gesso."""
    p = [Vector((*q, 0)) for q in punti]
    n = len(p)
    v, f = [], []
    for i in range(n):
        a = p[(i - 1) % n] if chiuso or i > 0 else p[i]
        b = p[(i + 1) % n] if chiuso or i < n - 1 else p[i]
        d1, d2 = (p[i] - a), (b - p[i])
        d = (d1.normalized() + d2.normalized())
        d = d.normalized() if d.length > 1e-6 else d2.normalized()
        l = Vector((-d.y, d.x, 0))
        rif = d1 if d1.length > 1e-6 else d2
        k = 1 / max(0.5, abs(l.dot(Vector((-rif.y, rif.x, 0)).normalized())))
        v += [tuple(p[i] - l * largo / 2 * k + Vector((0, 0, z))), tuple(p[i] + l * largo / 2 * k + Vector((0, 0, z)))]
    for i in range(n if chiuso else n - 1):
        j = (i + 1) % n
        f.append([2 * i, 2 * j, 2 * j + 1, 2 * i + 1])
    return v, f


def cerchio(r, n=16, cx=0.0, cy=0.0, ry=None, da=0.0, a=360.0):
    """Punti di un cerchio (o di un arco, se a - da < 360)."""
    ry = r if ry is None else ry
    pieno = abs(a - da) >= 360
    m = n if pieno else n - 1
    return [(cx + r * math.cos(rad(da + (a - da) * k / m)), cy + ry * math.sin(rad(da + (a - da) * k / m))) for k in range(n)]


def ik(A, C, l1, l2, polo):
    """Due segmenti (spalla-gomito-mano, anca-ginocchio-piede): gomito e punta raggiungibile."""
    A, C, polo = Vector(A), Vector(C), Vector(polo)
    d = max(min((C - A).length, (l1 + l2) * 0.999), 1e-4)
    dz = (C - A).normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    n = polo - dz * polo.dot(dz)
    n = n.normalized() if n.length > 1e-6 else Vector((0, -1, 0))
    return A + dz * a + n * h, A + dz * d


def punta(a, b):
    """Matrice che porta l'asse z sul segmento a -> b, con l'origine in a."""
    d = Vector(b) - Vector(a)
    return T(Vector(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------------------
# Pezzi comuni ai personaggi
# ---------------------------------------------------------------------------
def tondo(c, centro, r, m, M=I4, seg=12, anelli=8, contorno=True, R=I4):
    """Ellissoide di semiassi r = (rx, ry, rz)."""
    c.aggiungi(*sfera(seg, anelli), m, M=M @ T(centro) @ R @ Sc(*r), contorno=contorno)


def sup(centro, r, x, z, fuori=0.0):
    """Riferimento sulla faccia (lato -Y) di un ellissoide, alla distanza x, z dal suo centro:
    -Y esce dalla superficie, Z va verso l'alto."""
    cx, cy, cz = centro
    y = -math.sqrt(max(0.02, 1 - (x / r[0]) ** 2 - (z / r[2]) ** 2)) * r[1]
    n = Vector((x / r[0] ** 2, y / r[1] ** 2, z / r[2] ** 2)).normalized()
    lato = Vector((-n.y, n.x, 0)).normalized()             # verso +X quando n = -Y
    alto = n.cross(lato)
    R = Matrix((lato, -n, alto)).transposed().to_4x4()
    return T(Vector((cx + x, cy + y, cz + z)) + n * fuori) @ R


def sbarretta(c, M, p, q, s, m):
    """Trattino da p a q nel piano (x, z) di M."""
    d = Vector((q[0] - p[0], q[1] - p[1]))
    c.aggiungi(*scatola(1, 1, 1), m, M=M @ T(((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2)) @ Ry(-math.degrees(math.atan2(d.y, d.x))) @ Sc(d.length + s * 0.6, s * 0.8, s), contorno=False)


def occhio(c, M, r, modo, lato, sguardo=(0, 0), largo=1.0, alto=1.12, pup=0.62):
    """Un occhio. modo: aperto, strizzato (> <), felice (^ ^), x. lato: -1 a sinistra, +1 a destra."""
    ap = se(modo == "aperto")
    sx, sz = sguardo
    c.aggiungi(*sfera(10, 6, r), mat("bianco", 0.35), M=M @ ap @ Sc(largo, 0.42, alto), contorno=False)
    c.aggiungi(*sfera(8, 6, r), mat("notte", 0.3), M=M @ ap @ T((sx * r, -r * 0.26, sz * r)) @ Sc(pup, 0.30, pup * 1.12), contorno=False)
    c.aggiungi(*sfera(6, 4, r), mat("bianco", 0.35), M=M @ ap @ T((sx * r + r * 0.20, -r * 0.50, sz * r + r * 0.28)) @ Sc(0.21, 0.14, 0.21), contorno=False)
    segni = {"x": ((-0.62, -0.62, 0.62, 0.62), (-0.62, 0.62, 0.62, -0.62)),
             "strizzato": ((lato * 0.75, 0.60, -lato * 0.55, 0.0), (-lato * 0.55, 0.0, lato * 0.75, -0.60)),
             "felice": ((-0.80, -0.25, 0.0, 0.42), (0.0, 0.42, 0.80, -0.25))}.get(modo, ((-0.6, 0, 0.6, 0), (-0.6, 0, 0.6, 0)))
    M2 = M @ se(modo != "aperto") @ T((0, -r * 0.10, 0))
    for a, b, d, e in segni:
        sbarretta(c, M2, (a * r, b * r), (d * r, e * r), r * 0.32, mat("notte", 0.3))


def bocca(c, M, w, modo, giu=1.0, linea=0.13):
    """Bocca: «sorriso» (linea curva), «triste», «dritta» oppure «aperta» con la lingua."""
    k = {"sorriso": 0.42, "triste": -0.42, "dritta": 0.02}.get(modo, 0.4)
    pts = [(w * x, 0.10 * w * x * x, -w * k * (1 - x * x) + w * k * 0.5) for x in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
    c.aggiungi(*tubo(pts, w * linea, 5), mat("notte", 0.4), M=M @ se(modo != "aperta"), contorno=False)
    Ma = M @ se(modo == "aperta")
    c.aggiungi(*sfera(10, 6, w), mat("bocca", 0.5), M=Ma @ Sc(0.80, 0.30, 0.72 * giu), contorno=False)
    c.aggiungi(*sfera(8, 5, w), mat("lingua", 0.5), M=Ma @ T((0, -w * 0.12, -w * 0.32 * giu)) @ Sc(0.52, 0.26, 0.34 * giu), contorno=False)


def guance(c, centro, r, x, z, rg):
    for s in (-1, 1):
        c.aggiungi(*sfera(8, 5, rg), mat("guancia"), M=sup(centro, r, s * x, z) @ Sc(1, 0.25, 0.75), contorno=False)


def arto(c, a, b, l, polo, r0, r1, m, lati=8):
    """Braccio o gamba di due segmenti lunghi l; restituisce dove arriva davvero."""
    g, b2 = ik(a, b, l, l, polo)
    a = Vector(a)
    c.aggiungi(*tubo([a, a.lerp(g, 0.75), g.lerp(b2, 0.15), b2], [r0, (r0 + r1) / 2, (r0 + r1) / 2, r1], lati), m)
    return b2


POSE_BASE = ["fermo", "accucciato", "in_aria", "gambe_aria"]


def finisci(c, posa, giro=160):
    """Le gambe all'aria sono una capriola sulla testa, sempre con la faccia verso chi gioca."""
    if posa == "gambe_aria":
        c.trasforma(Ry(giro))
    return c.appoggia().contorna()


# ---------------------------------------------------------------------------
# I sei saltatori
# ---------------------------------------------------------------------------
def rana(posa="fermo"):
    """Verde lime, bocca larghissima; in volo le zampe diventano lunghissime."""
    c = Costruttore()
    ve, sc_, cr = mat("lime", 0.4), mat("lime_scuro", 0.4), mat("crema")
    giu, aria, ko = posa == "accucciato", posa == "in_aria", posa == "gambe_aria"
    z = 0.17 if giu else 0.26
    rb = (0.27, 0.23, 0.15) if giu else ((0.215, 0.19, 0.25) if aria else (0.23, 0.21, 0.21))
    tondo(c, (0, 0.03, z), rb, ve)
    tondo(c, (0, -0.045, z - 0.02), (rb[0] * 0.80, rb[1] * 0.86, rb[2] * 0.86), cr, contorno=False)
    ht = (0, -0.03, z + rb[2] * 0.86 + (0.04 if giu else 0.06))
    rt = (0.285, 0.225, 0.155 if giu else 0.17)
    tondo(c, ht, rt, ve, seg=14)
    modo = {"accucciato": "aperto", "fermo": "aperto", "in_aria": "aperto", "gambe_aria": "x"}[posa]
    for s in (-1, 1):
        o = (ht[0] + s * 0.155, ht[1] - 0.03, ht[2] + rt[2] * 0.86)
        tondo(c, o, (0.108, 0.10, 0.108), ve, seg=10, anelli=6)
        occhio(c, T((o[0], o[1] - 0.075, o[2] + 0.012)), 0.083, modo, s, sguardo=(0, -0.12 if giu else (0.15 if aria else 0)))
        c.aggiungi(*sfera(5, 4, 0.011), sc_, M=sup(ht, rt, s * 0.04, 0.045), contorno=False)
    bocca(c, sup(ht, rt, 0, -0.045, 0.004), 0.135 if not aria else 0.12, {"in_aria": "aperta", "gambe_aria": "triste"}.get(posa, "sorriso"), linea=0.10)
    guance(c, ht, rt, 0.205, -0.03, 0.042)
    for s in (-1, 1):
        # zampe di dietro: ripiegate a terra, stese in volo, all'aria nella capriola
        anca = (s * rb[0] * 0.72, 0.06, z - rb[2] * 0.42)
        if aria:
            pie, polo = (s * 0.25, 0.10, z - 0.72), (s, 0.0, 0)
        elif ko:
            pie, polo = (s * 0.42, -0.02, z - 0.55 + 0.10 * s), (s, 0, 0.6)
        else:
            pie, polo = (s * (0.33 if giu else 0.27), -0.09, 0.035), (s * 1.0, 0.3, 0.55)
        p = arto(c, anca, pie, 0.29, polo, 0.078, 0.036, ve)
        Mp = T(p) @ (Rx(55 if aria else 0)) @ (Rx(180) if ko else I4) @ Rz(s * 14)
        for a in (-32, 0, 32):                      # piede palmato: tre dita e la pelle
            c.aggiungi(*tubo([(0, 0.01, 0), (0.13 * math.sin(rad(a)), -0.13 * math.cos(rad(a)), -0.012)], [0.026, 0.022], 5), sc_, M=Mp)
        c.aggiungi(*piastra([(0, 0.01), (-0.065, -0.10), (0, -0.115), (0.065, -0.10)], -0.018, 0.004), sc_, M=Mp, contorno=False)
        # braccia
        sp = (s * rb[0] * 0.80, -0.06, z + rb[2] * 0.45)
        if aria:
            ma, polo = (s * 0.44, -0.10, z + 0.40), (s, 0, -0.5)
        elif ko:
            ma, polo = (s * 0.46, -0.10, z + 0.05), (s, 0, 0.4)
        else:
            ma, polo = (s * 0.17, -0.25, 0.035), (s, 0.2, 0)
        p = arto(c, sp, ma, 0.16 if not aria else 0.15, polo, 0.046, 0.032, ve)
        tondo(c, p, (0.044, 0.05, 0.034), sc_, seg=8, anelli=5)
    return finisci(c, posa, 164)


def papera(posa="fermo"):
    """Bianca, testa grande e ciuffo. «in_aria» è il salto buono, a becco spalancato; «saltino» sono
    i due salti di prova, a becco chiuso."""
    c = Costruttore()
    bi, ar = mat("bianco", 0.5), mat("becco", 0.45)
    giu, buono, ko = posa == "accucciato", posa == "in_aria", posa == "gambe_aria"
    aria = buono or posa == "saltino"
    z = 0.15 if giu else 0.225
    rb = (0.205, 0.22, 0.125) if giu else (0.18, 0.20, 0.165)
    tondo(c, (0, 0.04, z), rb, bi)
    c.aggiungi(*tubo([(0, 0.17, z + 0.03), (0, 0.27, z + 0.10), (0, 0.30, z + 0.19)], [0.085, 0.055, 0.012], 6), bi)
    ht = (0, -0.05, z + rb[2] + (0.085 if giu else 0.125))
    rt = (0.165, 0.155, 0.155)
    c.aggiungi(*tubo([(0, 0.0, z + rb[2] * 0.3), ht], [0.12, 0.10], 8), bi)
    tondo(c, ht, rt, bi)
    for a, l in ((-22, 0.075), (4, 0.10), (28, 0.07)):  # ciuffo
        c.aggiungi(*tubo([(0, 0, 0), (0, 0.012, l * 0.7), (0, 0.045, l)], [0.026, 0.021, 0.005], 5), bi, M=T((0, 0.0, ht[2] + 0.140)) @ Ry(a))
    for s in (-1, 1):
        occhio(c, sup(ht, rt, s * 0.078, 0.045), 0.046, "x" if ko else "aperto", s, sguardo=(-s * 0.10, 0.1 if aria else 0), pup=0.70)
        # ali: chiuse, un po' aperte nei saltini, spalancate nel salto buono
        ap = 115 if buono else (62 if posa == "saltino" else (100 if ko else (28 if giu else 12)))
        c.aggiungi(*sfera(9, 6), bi, M=T((s * rb[0] * 0.88, 0.05, z + rb[2] * 0.42)) @ Ry(-s * ap) @ T((0, 0.03, -0.095)) @ Rx(18) @ Sc(0.042, 0.095, 0.125))
        for k in (-1, 0, 1):
            c.aggiungi(*sfera(6, 4), bi, M=T((s * rb[0] * 0.88, 0.05, z + rb[2] * 0.42)) @ Ry(-s * ap) @ T((0, 0.055 + k * 0.045, -0.20 + abs(k) * 0.012)) @ Sc(0.025, 0.028, 0.050))
        # zampe
        if aria or ko:
            pie = (s * 0.115, 0.02, z - rb[2] - 0.085)
        else:
            pie = (s * 0.090, -0.01, 0.018)
        c.aggiungi(*tubo([(s * 0.085, 0.02, z - rb[2] * 0.6), pie], 0.020, 6), ar)
        Mp = T(pie) @ Rz(s * 12) @ (Rx(48) if aria else (Rx(180) if ko else I4))
        c.aggiungi(*piastra([(-0.025, 0.035), (-0.072, -0.095), (-0.034, -0.082), (0, -0.112), (0.034, -0.082), (0.072, -0.095), (0.025, 0.035)], -0.014, 0.014), ar, M=Mp)
    # becco: due palette che si aprono
    a = 34 if buono else (14 if ko else 3)
    Mb = T((0, ht[1] - rt[1] * 0.80, ht[2] - 0.028))
    c.aggiungi(*sfera(10, 6), mat("bocca"), M=Mb @ se(buono) @ T((0, -0.045, -0.012)) @ Sc(0.060, 0.055, 0.045), contorno=False)
    for su in (1, -1):
        ang = -a * 0.75 if su > 0 else a * 1.15
        c.aggiungi(*sfera(10, 6), ar, M=Mb @ Rx(ang) @ T((0, -0.062, su * 0.013)) @ Sc(0.082 if su > 0 else 0.070, 0.092, 0.025))
    c.aggiungi(*sfera(8, 5), mat("lingua"), M=Mb @ se(buono) @ Rx(a * 0.85) @ T((0, -0.065, 0.012)) @ Sc(0.040, 0.060, 0.016), contorno=False)
    guance(c, ht, rt, 0.118, -0.030, 0.026)
    return finisci(c, posa, 198)


def coniglio(posa="fermo"):
    """Celeste, col batuffolo. «orecchie_dritte» è l'avviso che questa volta partirà in ritardo."""
    c = Costruttore()
    ce, bi, ro = mat("celeste"), mat("bianco"), mat("rosa")
    giu, aria, ko, su = posa == "accucciato", posa == "in_aria", posa == "gambe_aria", posa == "orecchie_dritte"
    z = 0.145 if giu else 0.215
    rb = (0.195, 0.19, 0.12) if giu else ((0.150, 0.15, 0.18) if aria else (0.160, 0.155, 0.165))
    tondo(c, (0, 0.03, z), rb, ce)
    tondo(c, (0, -0.025, z - 0.01), (rb[0] * 0.70, rb[1] * 0.80, rb[2] * 0.80), bi, contorno=False)
    tondo(c, (0, 0.03 + rb[1] * 1.05, z - 0.02), (0.065, 0.065, 0.065), bi, seg=7, anelli=5)
    ht = (0, -0.04, z + rb[2] + (0.085 if giu else 0.115))
    rt = (0.185, 0.165, 0.155)
    tondo(c, ht, rt, ce)
    for s in (-1, 1):
        occhio(c, sup(ht, rt, s * 0.082, 0.028), 0.050, {"gambe_aria": "x", "in_aria": "felice"}.get(posa, "aperto"), s,
               sguardo=(-s * 0.08, 0.30 if su else (-0.1 if giu else 0)), pup=0.70, alto=1.25)
        # orecchie: seguono il salto
        o = Vector((s * 0.075, ht[1] + 0.02, ht[2] + 0.125))
        if giu:
            pts = [o, o + Vector((s * 0.06, 0.11, 0.045)), o + Vector((s * 0.12, 0.21, 0.0)), o + Vector((s * 0.15, 0.28, -0.07))]
        elif aria:
            pts = [o, o + Vector((s * 0.12, 0.02, 0.07)), o + Vector((s * 0.24, 0.03, 0.03)), o + Vector((s * 0.32, 0.03, -0.09))]
        elif ko:
            pts = [o, o + Vector((s * 0.09, 0, 0.08)), o + Vector((s * 0.21, -0.02, 0.09)), o + Vector((s * 0.31, -0.03, 0.03))]
        elif su:
            pts = [o, o + Vector((s * 0.005, 0, 0.12)), o + Vector((s * 0.008, 0, 0.24)), o + Vector((s * 0.010, 0, 0.35))]
        else:
            pts = [o, o + Vector((s * 0.035, 0, 0.09)), o + Vector((s * 0.085, 0, 0.17)), o + Vector((s * 0.165, -0.01, 0.20))]
        c.aggiungi(*tubo(pts, [0.036, 0.055, 0.055, 0.020], 8, 1.0), ce)
        fr = Vector((0, -0.036, 0.022 if giu or aria or ko else 0))
        c.aggiungi(*tubo([Vector(p) * 1.0 + fr for p in pts[:3]] + [Vector(pts[2]).lerp(pts[3], 0.6) + fr * 0.7], [0.014, 0.029, 0.029, 0.010], 6), ro, contorno=False)
        # zampone di dietro
        if aria:
            pie, rot = (s * 0.125, 0.06, z - 0.27), 62
        elif ko:
            pie, rot = (s * 0.17, -0.02, z - 0.25 + 0.03 * s), 180
        else:
            pie, rot = (s * (0.145 if giu else 0.115), -0.06, 0.036), 0
        c.aggiungi(*tubo([(s * rb[0] * 0.62, 0.05, z - rb[2] * 0.45), (pie[0], pie[1] + 0.03, pie[2])], [0.072, 0.040], 7), ce)
        c.aggiungi(*sfera(9, 6), bi, M=T(pie) @ Rx(rot) @ T((0, -0.025, 0)) @ Sc(0.052, 0.098, 0.036))
        # zampine davanti
        sp = (s * rb[0] * 0.72, -0.075, z + rb[2] * 0.45)
        ma = {"in_aria": (s * 0.27, -0.13, z + 0.20), "gambe_aria": (s * 0.29, -0.10, z + 0.02), "accucciato": (s * 0.10, -0.21, 0.035)}.get(posa, (s * 0.062, -0.185, z + 0.035))
        c.aggiungi(*tubo([sp, ma], [0.042, 0.032], 7), ce)
        tondo(c, ma, (0.038, 0.040, 0.036), bi, seg=8, anelli=5)
    # musetto: due palline, naso e dentoni
    for s in (-1, 1):
        c.aggiungi(*sfera(8, 5, 0.044), bi, M=sup(ht, rt, s * 0.032, -0.052) @ Sc(1, 0.7, 0.8), contorno=False)
    c.aggiungi(*sfera(6, 4, 0.024), mat("rosso", 0.4), M=sup(ht, rt, 0, -0.022, 0.022) @ Sc(1.15, 0.8, 0.8), contorno=False)
    c.aggiungi(*scatola(0.038, 0.014, 0.034), bi, M=sup(ht, rt, 0, -0.092, 0.018), contorno=False)
    bocca(c, sup(ht, rt, 0, -0.098, -0.002), 0.036, "aperta" if aria or su else "dritta", linea=0.12)
    guance(c, ht, rt, 0.130, -0.040, 0.028)
    return finisci(c, posa, 164)


def capra(posa="fermo"):
    """Bianco sporco, corna corte viola e barbetta: a quattro zampe, in volo scalcia dietro."""
    c = Costruttore()
    ca, vi, bi = mat("capra"), mat("viola", 0.4), mat("bianco")
    giu, aria, ko = posa == "accucciato", posa == "in_aria", posa == "gambe_aria"
    z = 0.27 if giu else 0.43
    Mc = T((0, 0.20, z)) @ Rx(-16 if aria else (7 if giu else 0))
    rb = (0.235, 0.33, 0.19 if giu else 0.215)
    tondo(c, (0, 0, 0), rb, ca, M=Mc)
    for x, y, zz, rr in ((-0.12, -0.12, 0.10, 0.11), (0.12, -0.10, 0.10, 0.11), (0, 0.10, 0.13, 0.13), (-0.13, 0.16, 0.05, 0.11), (0.13, 0.16, 0.05, 0.11)):
        tondo(c, (x, y, zz), (rr, rr, rr * 0.95), ca, M=Mc, seg=7, anelli=5)        # vello a ciuffi
    c.aggiungi(*tubo([(0, 0.29, 0.06), (0, 0.37, 0.14), (0, 0.38, 0.23)], [0.050, 0.046, 0.012], 6), bi, M=Mc)
    ht = (0, -0.17, z + (0.23 if giu else (0.33 if aria else 0.31)))
    rt = (0.175, 0.17, 0.18)
    c.aggiungi(*tubo([Mc @ Vector((0, -0.16, 0.03)), (0, -0.12, ht[2] - 0.02)], [0.145, 0.115], 8), ca)
    tondo(c, ht, rt, ca)
    mu = (0, ht[1] - 0.125, ht[2] - 0.085)
    rm = (0.108, 0.095, 0.085)
    tondo(c, mu, rm, bi, seg=10, anelli=6)
    for s in (-1, 1):
        occhio(c, sup(ht, rt, s * 0.085, 0.045), 0.056, {"gambe_aria": "x", "in_aria": "strizzato"}.get(posa, "aperto"), s, sguardo=(-s * 0.1, -0.1 if giu else 0))
        c.aggiungi(*tubo([(s * 0.070, ht[1] - 0.02, ht[2] + 0.145), (s * 0.095, ht[1] + 0.0, ht[2] + 0.235), (s * 0.120, ht[1] + 0.07, ht[2] + 0.285)], [0.043, 0.032, 0.010], 7), vi)
        e = {"in_aria": 0.10, "accucciato": -0.09, "gambe_aria": 0.09}.get(posa, -0.02)
        c.aggiungi(*tubo([(s * 0.14, ht[1] + 0.02, ht[2] + 0.075), (s * 0.23, ht[1] + 0.0, ht[2] + 0.075 + e * 0.7), (s * 0.31, ht[1] - 0.01, ht[2] + 0.055 + e)], [0.030, 0.050, 0.012], 6, 0.6), ca)
        c.aggiungi(*sfera(5, 4, 0.012), mat("notte"), M=sup(mu, rm, s * 0.035, 0.022), contorno=False)
        # zampe con gli zoccoli viola
        for dietro in (0, 1):
            anca = Mc @ Vector((s * 0.135, 0.18 if dietro else -0.17, -0.09))
            if aria:
                pie = anca + (Vector((s * 0.07, 0.33, -0.10)) if dietro else Vector((s * 0.05, -0.20, -0.20)))
            elif ko:
                pie = anca + Vector((s * (0.13 + 0.05 * dietro), 0.10 if dietro else -0.10, -0.29 + 0.03 * s))
            else:
                pie = Vector((s * (0.19 if giu else 0.145), anca.y + (0.05 if giu and dietro else 0), 0.05))
            p = arto(c, anca, pie, 0.17 if posa != "fermo" else 0.148, (s * 0.6, 1 if not dietro else -1, 0.2), 0.066, 0.040, ca, 7)
            dirz = (p - anca).normalized() if aria or ko else Vector((0, 0, -1))
            c.aggiungi(*cilindro(7, 0.052, 0.044, 0.075), vi, M=punta(p + dirz * 0.012, p - dirz))
    bocca(c, sup(mu, rm, 0, -0.030, 0.004), 0.052, {"in_aria": "aperta", "gambe_aria": "triste"}.get(posa, "sorriso"), linea=0.14)
    sb = 0.05 if aria else 0
    c.aggiungi(*tubo([(0, mu[1] - 0.02, mu[2] - 0.065), (0, mu[1] - 0.03 - sb * 0.5, mu[2] - 0.13), (0, mu[1] - 0.01 - sb, mu[2] - 0.20 + sb)], [0.046, 0.036, 0.006], 6), vi)
    guance(c, ht, rt, 0.135, -0.03, 0.030)
    return finisci(c, posa, 165)


def ippopotamo(posa="fermo"):
    """Lilla, largo più che alto, coi piedini minuscoli; in volo strizza gli occhi e trattiene il fiato."""
    c = Costruttore()
    li, ch, bi, ro = mat("lilla", 0.45), mat("lilla_chiaro", 0.5), mat("bianco"), mat("rosa")
    giu, aria, ko = posa == "accucciato", posa == "in_aria", posa == "gambe_aria"
    z = 0.45 if giu else 0.60
    rb = (0.76, 0.56, 0.41) if giu else ((0.66, 0.53, 0.54) if aria else (0.70, 0.53, 0.50))
    tondo(c, (0, 0.08, z), rb, li, seg=16, anelli=10)
    tondo(c, (0, -0.02, z - 0.05), (rb[0] * 0.74, rb[1] * 0.90, rb[2] * 0.80), ch, seg=16, anelli=8, contorno=False)
    ht = (0, -0.16, z + (0.36 if giu else 0.47))
    rt = (0.36, 0.32, 0.27)
    tondo(c, ht, rt, li, seg=14)
    mu = (0, ht[1] - 0.21, ht[2] - 0.15)
    rm = (0.43 if aria else 0.40, 0.27, 0.205 if aria else 0.195)
    tondo(c, mu, rm, ch, seg=14)
    for s in (-1, 1):
        o = (s * 0.155, ht[1] - 0.16, ht[2] + 0.175)
        tondo(c, o, (0.100, 0.095, 0.100), li, seg=10, anelli=6)
        occhio(c, T((o[0], o[1] - 0.075, o[2] + 0.005)), 0.080, {"gambe_aria": "x", "in_aria": "strizzato"}.get(posa, "aperto"), s, sguardo=(-s * 0.05, -0.15 if giu else 0))
        # orecchie
        Me = T((s * 0.285, ht[1] + 0.03, ht[2] + 0.185)) @ Ry(s * (72 if aria else (55 if giu else 38)))
        c.aggiungi(*sfera(8, 5), li, M=Me @ T((0, 0, 0.055)) @ Sc(0.062, 0.038, 0.085))
        c.aggiungi(*sfera(7, 5), ro, M=Me @ T((0, -0.026, 0.055)) @ Sc(0.036, 0.018, 0.055), contorno=False)
        # narici e denti
        c.aggiungi(*sfera(8, 5), mat("viola"), M=sup(mu, rm, s * 0.130, 0.105) @ Sc(0.040, 0.016, 0.030), contorno=False)
        c.aggiungi(*blocco(0.070, 0.045, 0.082, 0.014), bi, M=sup(mu, rm, s * 0.115, -0.112, 0.012) @ Rx(-12), contorno=False)
        # gambe tozze e piedini con le unghie
        if aria:
            pie = (s * 0.27, 0.0, z - rb[2] - 0.075)
        elif ko:
            pie = (s * 0.36, -0.02, z - rb[2] - 0.11 + 0.05 * s)
        else:
            pie = (s * (0.36 if giu else 0.30), -0.06, 0.055)
        c.aggiungi(*tubo([(s * 0.28, 0.0, z - rb[2] * 0.70), pie], [0.155, 0.105], 9), li)
        Mp = T(pie) @ (Rx(35) if aria else (Rx(170) if ko else I4))
        c.aggiungi(*sfera(10, 6), li, M=Mp @ T((0, -0.03, 0)) @ Sc(0.125, 0.145, 0.060))
        for k in (-1, 0, 1):
            c.aggiungi(*sfera(6, 4), bi, M=Mp @ T((k * 0.062, -0.150 + abs(k) * 0.018, 0.004)) @ Sc(0.026, 0.018, 0.026), contorno=False)
        # braccine
        sp = Vector((s * rb[0] * 0.80, -0.14, z + rb[2] * 0.28))
        if aria:
            ma = sp + Vector((s * 0.25, -0.08, 0.13))
        elif ko:
            ma = sp + Vector((s * 0.25, -0.10, -0.10))
        elif giu:
            ma = sp + Vector((s * 0.12, -0.10, -0.20))
        else:
            ma = sp + Vector((s * 0.05, -0.19, -0.20))
        c.aggiungi(*tubo([sp, ma], [0.125, 0.075], 8), li)
        tondo(c, ma, (0.080, 0.080, 0.075), li, seg=8, anelli=5)
    # bocca: chiusa e larga; in volo le guance si gonfiano
    pts = [(x, 0, zz) for x, zz in ((-0.24, 0.02), (-0.13, -0.035), (0, -0.05), (0.13, -0.035), (0.24, 0.02))]
    pts = [sup(mu, rm, x, zz - 0.02, 0.0) @ Vector((0, 0, 0)) for x, _, zz in pts]
    c.aggiungi(*tubo(pts, 0.013, 5), mat("viola"), contorno=False)
    guance(c, mu, rm, 0.32, 0.03, 0.082 if aria else 0.060)
    return finisci(c, posa, 168)


def tartaruga(posa="fermo"):
    """Guscio a spicchi turchesi; in volo si chiude dentro e restano due occhi nel buio."""
    c = Costruttore()
    tu, ts, pe, cr = mat("turchese", 0.35), mat("turchese_scuro", 0.35), mat("tarta"), mat("crema")
    giu, aria, ko = posa == "accucciato", posa == "in_aria", posa == "gambe_aria"
    z = 0.075 if giu else 0.145
    Mg = T((0, 0.05, z)) @ Rx(-8 if not aria else -14)
    # guscio: calotta a dieci spicchi di due colori, bordo crema e piastra di sotto
    v, f = tornio([(0.0, 0.355), (0.10, 0.345), (0.20, 0.290), (0.285, 0.190), (0.335, 0.0)], 20, 0.0)
    f = f[1:]
    for par, m in ((0, tu), (1, ts)):
        c.aggiungi(v, [fa for i, fa in enumerate(f) if ((i % 20) // 2) % 2 == par], m, M=Mg, contorno=False)
    c.aggiungi(*tornio([(0.0, 0.350), (0.10, 0.340), (0.20, 0.285), (0.285, 0.185), (0.33, 0.0)], 20, 0.0), tu, M=Mg)
    c.aggiungi(*tornio([(-0.075, 0.27), (-0.045, 0.350), (-0.012, 0.392), (0.030, 0.375), (0.045, 0.340)], 20, 0.0), cr, M=Mg)
    ht = (0, -0.40, z + (0.12 if giu else 0.33))
    if ko:
        ht = (0, -0.42, z + 0.13)
    rt = (0.145, 0.135, 0.130)
    Mv = T((0, 0.05, z + 0.12)) @ se(not aria) @ T((0, -0.05, -z - 0.12))
    c.aggiungi(*tubo([(0, -0.22, z + 0.05), (0, -0.34, z + (0.06 if giu or ko else 0.12)), (ht[0], ht[1] + 0.03, ht[2] - 0.03)], [0.090, 0.078, 0.070], 8), pe, M=Mv)
    tondo(c, ht, rt, pe, M=Mv)
    for s in (-1, 1):
        occhio(c, Mv @ sup(ht, rt, s * 0.066, 0.030), 0.044, "x" if ko else "aperto", s, sguardo=(-s * 0.05, -0.1 if giu else 0))
        for dietro in (0, 1):
            anca = (s * 0.21, 0.25 if dietro else -0.15, z + 0.01)
            if ko:
                pie = (s * 0.33, 0.27 if dietro else -0.20, z - 0.21 + 0.03 * s)
            else:
                pie = (s * (0.31 if giu else 0.25), 0.29 if dietro else -0.20, 0.045)
            c.aggiungi(*tubo([anca, pie], [0.082, 0.066], 8), pe, M=Mv)
            tondo(c, pie, (0.074, 0.082, 0.044), pe, M=Mv, seg=8, anelli=5)
        # gli occhi nel buio del guscio, solo in volo
        occhio(c, Mg @ se(aria) @ T((s * 0.082, -0.402, 0.060)) @ Rx(12), 0.052, "aperto", s, sguardo=(-s * 0.05, 0.1), pup=0.66)
    c.aggiungi(*sfera(14, 6), mat("notte"), M=Mg @ se(aria) @ T((0, -0.320, 0.062)) @ Rx(12) @ Sc(0.205, 0.075, 0.082), contorno=False)
    c.aggiungi(*tubo([(0, 0.36, z - 0.01), (0, 0.47, z - 0.02)], [0.040, 0.008], 6), pe, M=Mv)
    bocca(c, Mv @ sup(ht, rt, 0, -0.050, 0.002), 0.050, "triste" if ko else ("dritta" if giu else "sorriso"), linea=0.13)
    guance(c, Vector(ht) if not aria else (0, 0.05, z + 0.12), rt if not aria else (0.05, 0.05, 0.05), 0.100 if not aria else 0.01, -0.03 if not aria else 0.0, 0.024 if not aria else 0.001)
    return finisci(c, posa, 170)


ANIMALI = {"rana": rana, "papera": papera, "coniglio": coniglio, "capra": capra, "ippopotamo": ippopotamo, "tartaruga": tartaruga}
POSE_ANIMALI = {n: list(POSE_BASE) for n in ANIMALI}
POSE_ANIMALI["papera"].append("saltino")             # a mezz'aria col becco chiuso: salto da non seguire
POSE_ANIMALI["coniglio"].append("orecchie_dritte")   # avviso: stavolta parte in ritardo


# ---------------------------------------------------------------------------
# Bettolina e il paletto
# ---------------------------------------------------------------------------
POSE_BETTOLINA = ["attenta", "esulta", "bocca_coperta", "annodata"]
SPALLA = Vector((-0.135, -0.02, 0.795))


def fiocco(c, M, k, m, coda=0.30):
    """Fiocco di corda: due occhielli, due code e il nodo. k è la larghezza di un occhiello."""
    for s in (-1, 1):
        pts = [(s * k * x, -0.02 - 0.03 * math.sin(x * 3), k * zz) for x, zz in ((0.05, 0.0), (0.42, 0.38), (0.85, 0.48), (1.05, 0.20), (0.85, -0.12), (0.42, -0.10), (0.05, 0.0))]
        c.aggiungi(*tubo(pts, k * 0.115, 5), m, M=M)
        c.aggiungi(*tubo([(s * k * 0.05, -0.02, 0), (s * k * 0.28, -0.05, -k * 0.45), (s * k * (0.40 + coda * 0.5), -0.03, -k * (0.75 + coda))], [k * 0.105, k * 0.10, k * 0.115], 5), m, M=M)
    c.aggiungi(*sfera(8, 6), m, M=M @ T((0, -0.045, 0)) @ Sc(k * 0.22, k * 0.20, k * 0.20))


def calotta(c, M, m, sotto, frangia, apertura=-0.42):
    """Capelli: una sfera di raggio 1 senza le facce più basse di «sotto» e, sul davanti, di «frangia»."""
    v, f = sfera(16, 11, 1.0)
    fc = []
    for fa in f:
        g = sum((Vector(v[i]) for i in fa), Vector((0, 0, 0))) / len(fa)
        if g.z >= sotto and not (g.y < apertura and g.z < frangia):
            fc.append(fa)
    uso = sorted({i for fa in fc for i in fa})
    ri = {i: k for k, i in enumerate(uso)}
    fc = [[ri[i] for i in fa] for fa in fc]
    c.aggiungi([v[i] for i in uso], fc, m, M=M)
    c.aggiungi([tuple(Vector(v[i]) * 0.955) for i in uso], [fa[::-1] for fa in fc], m, M=M, contorno=False)   # interno


def bettolina(posa="attenta"):
    """La bambina con l'impermeabile, senza il braccio destro (è un modello a parte: braccio())."""
    c = Costruttore()
    gi, gs, ros, pe, no, bi = mat("limone", 0.35), mat("limone_scuro", 0.4), mat("rosso", 0.3), mat("pelle"), mat("notte", 0.45), mat("bianco")
    su, cop, ann = posa == "esulta", posa == "bocca_coperta", posa == "annodata"
    dz = {"esulta": 0.03, "bocca_coperta": -0.035, "annodata": -0.02}.get(posa, 0)
    Mb = T((0, 0, dz)) @ Ry(-3 if su else (5 if ann else 0)) @ Rx(-3 if su else (5 if cop else 2))
    for s in (-1, 1):
        x = s * (0.075 if ann else (0.125 if su else 0.095))
        alza = 0.12 if su and s > 0 else 0.0
        c.aggiungi(*tubo([Mb @ Vector((s * 0.07, 0, 0.44)), (x, 0.0, 0.22 + alza)], [0.055, 0.050], 8), no)
        Ms = T((x, 0, alza)) @ (Rx(-24) if alza else I4) @ Rz(s * 10)
        c.aggiungi(*tornio([(0.02, 0.070), (0.10, 0.068), (0.26, 0.078)], 9), ros, M=Ms)
        c.aggiungi(*tornio([(0.255, 0.086), (0.290, 0.086)], 9), bi, M=Ms)
        c.aggiungi(*sfera(10, 6), ros, M=Ms @ T((0, -0.055, 0.052)) @ Sc(0.076, 0.125, 0.056))
        c.aggiungi(*blocco(0.140, 0.235, 0.026, 0.01), bi, M=Ms @ T((0, -0.045, 0.013)))
    # impermeabile a campana, orlo, bottoni, cappuccio abbassato
    c.aggiungi(*tornio([(0.375, 0.245), (0.400, 0.252), (0.60, 0.200), (0.78, 0.155), (0.85, 0.085)], 12), gi, M=Mb @ Sc(1, 0.84, 1))
    c.aggiungi(*tornio([(0.372, 0.256), (0.412, 0.256)], 12), gs, M=Mb @ Sc(1, 0.84, 1), contorno=False)
    for zz in (0.50, 0.60, 0.70):
        r = 0.226 - (zz - 0.50) * 0.24
        c.aggiungi(*sfera(7, 4), ros, M=Mb @ T((0, -r * 0.84, zz)) @ Sc(0.022, 0.014, 0.022), contorno=False)
    c.aggiungi(*sfera(12, 7), gi, M=Mb @ T((0, 0.085, 0.855)) @ Rx(28) @ Sc(0.190, 0.125, 0.105))
    c.aggiungi(*tubo([(0.155 * math.cos(rad(a)), 0.115 * math.sin(rad(a)) + 0.0, 0.850 + 0.03 * math.sin(rad(a))) for a in (-60, -20, 20, 60, 90, 120, 160, 200, 240)], 0.032, 6), gs, M=Mb)
    # testa
    r = 0.225
    incl = {"esulta": Rx(-8) @ Ry(-6), "bocca_coperta": Rx(4), "annodata": Ry(11)}.get(posa, I4)
    Mt = Mb @ T((0, -0.02, 1.045)) @ incl
    rt = (r * 1.06, r * 0.98, r)
    tondo(c, (0, 0, 0), rt, pe, M=Mt, seg=12, anelli=8, contorno=False)
    # caschetto: calotta con la frangia dritta, tagliata sotto e davanti
    calotta(c, Mt @ T((0, 0.012, 0.012)) @ Sc(rt[0] * 1.14, rt[1] * 1.13, rt[2] * 1.12), no, -0.62, 0.36)
    # viso
    modo = {"esulta": "felice", "bocca_coperta": "aperto", "annodata": "x"}.get(posa, "aperto")
    for s in (-1, 1):
        occhio(c, Mt @ sup((0, 0, 0), rt, s * 0.085, -0.005), 0.052 if not cop else 0.060, modo, s, sguardo=(0.10, 0.02), alto=1.28, pup=0.60 if cop else 0.72)
        c.aggiungi(*sfera(8, 5), mat("guancia"), M=Mt @ sup((0, 0, 0), rt, s * 0.140, -0.082) @ Sc(0.038, 0.012, 0.027), contorno=False)
    c.aggiungi(*sfera(6, 4, 0.018), mat("guancia"), M=Mt @ sup((0, 0, 0), rt, 0, -0.050), contorno=False)
    bocca(c, Mt @ sup((0, 0, 0), rt, 0, -0.108, 0.002), 0.058 if su else 0.045, {"esulta": "aperta", "annodata": "triste", "bocca_coperta": "dritta"}.get(posa, "sorriso"), linea=0.13)
    # braccio sinistro: manica e manina
    sp = Mb @ Vector((0.135, -0.02, 0.795))
    if su:
        ma, polo = sp + Vector((0.20, -0.05, 0.36)), (1, 0, -0.3)
    elif cop:
        ma, polo = Mt @ sup((0, 0, 0), rt, 0.012, -0.112, 0.045) @ Vector((0, 0, 0)), (1, -0.2, -0.6)
    elif ann:
        ma, polo = Mb @ Vector((0.20, -0.06, 0.55)), (1, 0.2, 0)
    else:
        ma, polo = sp + Vector((0.13, -0.16, -0.20)), (1, 0.5, 0)
    p = arto(c, sp, ma, 0.20 if su or cop else 0.17, polo, 0.066, 0.062, gi)
    d = (p - sp).normalized()
    tondo(c, p + d * 0.03, (0.052, 0.050, 0.055), pe, seg=9, anelli=6)
    # corda attorcigliata col fiocco: solo quando è annodata
    Mn = Mb @ T((0, 0, 0.6)) @ se(ann) @ T((0, 0, -0.6))
    for zz, rr, a in ((0.51, 0.275, 6), (0.585, 0.265, -7), (0.66, 0.245, 5)):
        c.aggiungi(*anello_tubo(rr, 0.030, 10, 5), ros if a > 0 else bi, M=Mn @ T((0, 0, zz)) @ Ry(a) @ Sc(1, 0.86, 1))
    fiocco(c, Mn @ T((0, -0.245, 0.60)), 0.24, ros)
    return c.appoggia().contorna()


def anello_tubo(r, s, n=16, lati=6):
    """Toro attorno a z."""
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for k in range(lati):
            b = 2 * math.pi * k / lati
            v.append(((r + s * math.cos(b)) * math.cos(a), (r + s * math.cos(b)) * math.sin(a), s * math.sin(b)))
    for i in range(n):
        for k in range(lati):
            f.append([i * lati + k, (i + 1) % n * lati + k, (i + 1) % n * lati + (k + 1) % lati, i * lati + (k + 1) % lati])
    return v, f


LUNGO_BRACCIO = 0.40         # dalla spalla al centro del pugno


def braccio():
    """Il braccio destro di Bettolina: origine sulla spalla, pende verso -Z, il pugno stringe la manopola."""
    c = Costruttore()
    c.aggiungi(*tubo([(0, 0, 0.02), (0, -0.005, -0.15), (0, 0, -0.325)], [0.066, 0.070, 0.072], 8), mat("limone", 0.35))
    c.aggiungi(*tornio([(-0.350, 0.077), (-0.315, 0.077)], 8), mat("limone_scuro"))
    tondo(c, (0, 0, -LUNGO_BRACCIO), (0.056, 0.060, 0.062), mat("pelle"), seg=9, anelli=6)
    c.aggiungi(*tubo([(0.0, -0.035, -LUNGO_BRACCIO + 0.02), (0.035, -0.055, -LUNGO_BRACCIO - 0.02)], [0.022, 0.018], 6), mat("pelle"))
    c.aggiungi(*tornio([(-0.55, 0.024), (-0.53, 0.032), (-0.46, 0.026), (-0.40, 0.030), (-0.34, 0.020)], 8), mat("legno"))
    return c.contorna()


ALTO_GANCIO = 0.72           # altezza dell'anello del paletto (e della mano) da terra


def paletto(posa="dritto"):
    """Il compagno di gioco di Bettolina: un paletto a righe, col secchio in testa e la faccia di gesso."""
    c = Costruttore()
    bi, vi, no = mat("bianco"), mat("viola", 0.45), mat("notte")
    st = posa == "storto"
    c.aggiungi(*tornio([(0, 0.23), (0.05, 0.225), (0.10, 0.16)], 10), mat("ferro"))
    M = T((0, 0, 0.07)) @ Ry(13 if st else 0) @ T((0, 0, -0.07))
    r, n = 0.118, 7
    for i in range(n):
        z0 = 0.07 + 0.135 * i
        c.aggiungi(*tornio([(z0, r), (z0 + 0.135, r)], 12), vi if i % 2 == 0 else bi, M=M)
    # secchio rovesciato come cappello, col manico
    Ms = M @ T((0, 0, 0.955)) @ (Ry(17) if st else Ry(-5)) @ T((0.02 if st else 0, 0, 0))
    c.aggiungi(*tornio([(0.0, 0.190), (0.030, 0.190), (0.032, 0.168), (0.235, 0.128), (0.240, 0.0)], 12), mat("turchese", 0.35), M=Ms)
    c.aggiungi(*tubo([(0.182 * math.cos(rad(a)), -0.11 * math.sin(rad(a)) - 0.02, 0.018 - 0.05 * math.sin(rad(a))) for a in range(0, 181, 30)], 0.010, 5), bi, M=Ms)
    # faccia col gesso, su una lavagnetta curva viola
    zf = 0.800
    v, f = [], []
    for k in range(7):
        a = rad(-90 - 66 + 22 * k)
        for zz in (zf - 0.095, zf + 0.105):
            v.append(((r + 0.006) * math.cos(a), (r + 0.006) * math.sin(a), zz))
    for k in range(6):
        f.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
    c.aggiungi(v, f, vi, M=M, contorno=False)
    for s in (-1, 1):
        a = s * 29
        Mo = M @ Rz(a) @ T((0, -r - 0.008, zf + 0.030 + (0.012 * s if st else 0)))
        k = (1.18 if s < 0 else 0.85) if st else 1.0
        c.aggiungi(*anello_tubo(0.040 * k, 0.0085, 12, 4), bi, M=Mo @ Rx(90), contorno=False)
        c.aggiungi(*sfera(7, 4, 0.017), bi, M=Mo @ T((0.004, 0, -0.004 + (0.012 if st else 0))) @ Sc(1, 0.5, 1.2), contorno=False)
    pts = []
    for x in (-1, -0.6, -0.2, 0.2, 0.6, 1):
        zz = 0.016 * math.sin(x * 7) if st else 0.026 * (x * x - 0.5)
        a = rad(-90 + x * 24)
        pts.append(((r + 0.009) * math.cos(a), (r + 0.009) * math.sin(a), zf - 0.052 + zz))
    c.aggiungi(*tubo(pts, 0.0085, 4), bi, M=M, contorno=False)
    # anello a cui è legata la corda, dalla parte della fila (-X)
    c.aggiungi(*anello_tubo(0.042, 0.013, 10, 5), mat("ferro", 0.35), M=M @ T((-r - 0.040, 0, ALTO_GANCIO - 0.08)) @ Rx(90))
    c.aggiungi(*tornio([(ALTO_GANCIO - 0.10, r + 0.012), (ALTO_GANCIO - 0.06, r + 0.012)], 12), mat("ferro", 0.35), M=M)
    return c.contorna()


# ---------------------------------------------------------------------------
# Ombre, spruzzi, segnali
# ---------------------------------------------------------------------------
def ombra(oro=False):
    """Ombra tonda di raggio 0,5: il canvas la stringe mentre l'animale è in aria."""
    c = Costruttore()
    c.aggiungi(*lenzuolo(cerchio(0.5, 28), 0.0), materiale("ombra", "notte", 1.0, alfa=0.55), contorno=False)
    if oro:
        c.aggiungi(*tratto(cerchio(0.535, 28), 0.075, 0.003, True), materiale("oro_segno", "#F5B62A", 0.8, emis=0.12), contorno=False)
        for k in range(8):                        # tacche verso l'esterno: «qui ci si passa due volte»
            a = rad(45 * k + 22.5)
            c.aggiungi(*tratto([(0.61 * math.cos(a), 0.61 * math.sin(a)), (0.68 * math.cos(a), 0.68 * math.sin(a))], 0.05, 0.003), materiale("oro_segno", "#F5B62A", 0.8, emis=0.12), contorno=False)
    return c


def goccia(c, p, d, r, m):
    """Goccia con la coda verso il punto da cui arriva."""
    c.aggiungi(*tornio([(-2.3 * r, 0), (-0.8 * r, 0.62 * r), (0, r), (0.62 * r, 0.78 * r), (r, 0)], 7), m, M=punta(p, Vector(p) + Vector(d)))


def spruzzo(fase=1):
    """Spruzzo di pozzanghera in tre fotogrammi: corona, volo, goccioline che ricadono."""
    c = Costruttore()
    ac, bi = materiale("spruzzo", "celeste", 0.15), mat("bianco", 0.3)
    q = fase - 1
    for giro, (n, ra, ha, rr) in enumerate((((9, (0.17, 0.30, 0.42), (0.17, 0.33, 0.10), (0.050, 0.050, 0.030))), ((6, (0.08, 0.17, 0.27), (0.27, 0.52, 0.24), (0.042, 0.046, 0.026))))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * giro) / n
            var = 1 + 0.18 * math.sin(k * 2.4 + giro)
            p = Vector((ra[q] * var * math.cos(a), ra[q] * var * 0.7 * math.sin(a), ha[q] * var))
            goccia(c, p, (math.cos(a) * 0.5, math.sin(a) * 0.35, (1.3, 0.7, -1.2)[q]), rr[q] * (1.15 if k % 2 else 0.9), bi if (k + giro) % 3 == 0 else ac)
    # corona d'acqua alla base e onda che si allarga
    h = (0.13, 0.07, 0.012)[q]
    r = (0.15, 0.26, 0.36)[q]
    n = 12
    v = [(r * 0.80 * math.cos(2 * math.pi * k / n), r * 0.56 * math.sin(2 * math.pi * k / n), 0.004) for k in range(n)]
    v += [(r * 1.12 * math.cos(2 * math.pi * k / n), r * 0.78 * math.sin(2 * math.pi * k / n), h * (1.45 if k % 2 else 0.75)) for k in range(n)]
    v += [(r * 1.0 * math.cos(2 * math.pi * k / n), r * 0.70 * math.sin(2 * math.pi * k / n), 0.0) for k in range(n)]
    f = [[k, k + n, (k + 1) % n + n, (k + 1) % n] for k in range(n)] + [[k + n, k + 2 * n, (k + 1) % n + 2 * n, (k + 1) % n + n] for k in range(n)]
    c.aggiungi(v, f, ac, contorno=False)
    return c.contorna(0.010)


def polvere():
    """Nuvoletta di polvere degli atterraggi e della caduta a domino."""
    c = Costruttore()
    for x, y, z, r in ((0, 0, 0.13, 0.13), (-0.17, 0.02, 0.10, 0.10), (0.18, 0.0, 0.095, 0.095), (0.09, -0.05, 0.21, 0.09), (-0.09, 0.0, 0.215, 0.08), (0.30, 0.03, 0.055, 0.055), (-0.29, 0.0, 0.06, 0.06)):
        tondo(c, (x, y, z), (r, r, r), mat("rosa_ch" if r < 0.09 else "bianco", 0.9), seg=9, anelli=6)
    return c.contorna()


def stella5(r, k=0.52):
    return [((r if i % 2 == 0 else r * k) * math.cos(rad(90 + 36 * i)), (r if i % 2 == 0 else r * k) * math.sin(rad(90 + 36 * i))) for i in range(10)]


def stelline():
    """Tre stelline da giramento di testa (rosa e bianche: l'oro resta alla fetta di terra)."""
    c = Costruttore()
    for x, z, r, a, m in ((-0.20, 0.13, 0.12, 14, "rosa"), (0.02, 0.24, 0.16, -8, "bianco"), (0.24, 0.12, 0.105, 24, "celeste")):
        c.aggiungi(*prisma(stella5(r), 0.05), mat(m, 0.4), M=T((x, 0, z)) @ Ry(a))
    return c.appoggia().contorna()


def segno_pollice():
    """L'anello leggero attorno al pollice, visto di fronte: 40 gradi d'oro in basso e la perla che gira."""
    c = Costruttore()
    Mv = Rx(90)
    ch = materiale("gesso_luce", "bianco", 0.9, emis=0.25, alfa=0.80)
    for k in range(20):                          # tratteggio, tranne la fetta di terra
        a = 270 + 20 + 16 * k
        c.aggiungi(*tratto(cerchio(1.0, 3, da=a + 3, a=a + 13), 0.045), ch, M=Mv, contorno=False)
    c.aggiungi(*tratto(cerchio(1.0, 9, da=250, a=290), 0.15), materiale("oro_segno", "#F5B62A", 0.8, emis=0.12), M=Mv @ T((0, 0, 0.01)), contorno=False)
    for k in range(6):                           # la coda della perla dice il verso del giro
        c.aggiungi(*sfera(8, 5, 0.075 - 0.009 * k), ch, M=T((math.cos(rad(266 - 13 * k - 13)), -0.03, math.sin(rad(266 - 13 * k - 13)))) @ Sc(1, 0.4, 1), contorno=False)
    c.aggiungi(*sfera(14, 8, 0.15), mat("bianco", 0.3), M=T((math.cos(rad(270)), -0.06, math.sin(rad(270)))) @ Sc(1, 0.4, 1))
    c.trasforma(T((0, 0, 1.16)))
    return c.contorna(0.02)


# ---------------------------------------------------------------------------
# La corda e le sue quattro teste
# ---------------------------------------------------------------------------
PANCIA = 4.0                 # quanto è piatta la pancia della corda: più è alto, più striscia larga


def curva_corda(A, B, raggio, gradi, n=33):
    """Punti della corda fra A e B. gradi: 0 = striscia a terra, 90 = verso chi gioca, 180 = in alto."""
    A, B = Vector(A), Vector(B)
    d = Vector((0, -math.sin(rad(gradi)), -math.cos(rad(gradi))))
    return [A.lerp(B, i / (n - 1)) + d * raggio * (1 - abs(2 * i / (n - 1) - 1) ** PANCIA) for i in range(n)]


def corda(A, B, raggio=0.70, gradi=0, r=0.034, colori=("rosso", "bianco"), scia=0):
    """La corda a strisce in un istante del giro; scia = di quanti gradi si vede la
    scia chiara (negativa: la corda arriva da dietro la fila)."""
    c = Costruttore()
    p = curva_corda(A, B, raggio, gradi, 49)
    for i in range(0, 48, 2):
        c.aggiungi(*tubo(p[i:i + 3], r, 7), mat(colori[i // 2 % 2], 0.45))
    c.contorna(0.010)
    if scia:
        passi = 7
        righe = [curva_corda(A, B, raggio, gradi + scia * k / passi, 33) for k in range(passi + 1)]
        for k in range(passi):
            m = materiale("scia_%d" % k, "bianco", 1.0, emis=0.5, alfa=0.52 * (1 - k / passi) ** 1.3 + 0.03)
            v = righe[k] + righe[k + 1]
            c.aggiungi(v, [[i, i + 1, i + 34, i + 33] for i in range(32)], m, contorno=False)
    return c


def _capo(c, colori, z0, n=6, passo=0.07, r=0.030):
    """Un pezzetto di corda che pende dalla manopola, con una piega morbida."""
    p = [(0.10 * math.sin(i / n * 2.6), 0, z0 - passo * i) for i in range(n + 1)]
    for i in range(n):
        c.aggiungi(*tubo(p[i:i + 2], r, 7), mat(colori[i % len(colori)]))
    return p


def testa_corda(tipo="legno"):
    """Le quattro corde da sbloccare: la testa da impugnare e un tratto di corda da ripetere."""
    c = Costruttore()
    if tipo == "legno":
        c.aggiungi(*tornio([(0.44, 0.030), (0.47, 0.050), (0.54, 0.062), (0.62, 0.050), (0.70, 0.058), (0.74, 0.050), (0.76, 0.0)], 10), mat("legno", 0.4))
        c.aggiungi(*tornio([(0.50, 0.060), (0.525, 0.066), (0.55, 0.064)], 10), mat("rosso"))
        _capo(c, ("rosso", "bianco"), 0.45)
    elif tipo == "lana":
        tondo(c, (0, 0, 0.61), (0.150, 0.150, 0.145), mat("lilla", 0.95), seg=12)
        for a, b in ((0, 20), (60, 70), (120, 60), (30, 100), (90, 30)):
            c.aggiungi(*anello_tubo(0.146, 0.017, 16, 5), mat("viola" if a % 60 else "lilla_chiaro", 0.95), M=T((0, 0, 0.61)) @ Rz(a) @ Rx(b), contorno=False)
        p = _capo(c, ("lilla", "lilla_chiaro"), 0.48, r=0.034)
        c.aggiungi(*tubo([(-0.02, -0.02, 0.72), (0.12, -0.03, 0.80), (0.20, -0.02, 0.74)], [0.018, 0.018, 0.012], 5), mat("viola", 0.95))
    elif tipo == "salsicce":
        for i, (x, z, a) in enumerate(((0.0, 0.63, 6), (0.03, 0.39, -16), (0.05, 0.15, 14))):
            M = T((x, 0, z)) @ Ry(a)
            c.aggiungi(*tornio([(-0.115, 0.012), (-0.098, 0.042), (-0.045, 0.060), (0.045, 0.060), (0.098, 0.042), (0.115, 0.012)], 9), mat("salsiccia", 0.25), M=M)
            c.aggiungi(*scatola(0.014, 0.012, 0.13), mat("rosa_ch", 0.3), M=M @ T((-0.022, -0.056, 0.0)), contorno=False)
            c.aggiungi(*tornio([(0.108, 0.020), (0.128, 0.020)], 7), mat("bianco"), M=M)
    else:
        c.aggiungi(*tornio([(0.60, 0.040), (0.64, 0.048), (0.74, 0.040), (0.76, 0.0)], 9), mat("turchese", 0.4))
        p = [(0.02 * math.sin(i), 0, 0.62 - 0.10 * i) for i in range(7)]
        c.aggiungi(*tubo(p, 0.018, 6), mat("bianco"))
        for i, m in enumerate(("rosso", "celeste", "limone", "lime", "viola")):
            z = 0.585 - 0.115 * i
            c.aggiungi(*prisma([(0.0, z), (0.0, z - 0.10), (0.155, z - 0.05)], 0.022), mat(m))
    return c.appoggia().contorna()


TESTE = ("legno", "lana", "salsicce", "bandierine")


# ---------------------------------------------------------------------------
# Merendine, cartelle, gessi
# ---------------------------------------------------------------------------
def pane_marmellata():
    """Fetta di pane e marmellata, col morso, appoggiata in piedi (un po' all'indietro)."""
    c = Costruttore()
    est = [(-0.15, 0.0), (0.15, 0.0), (0.155, 0.15), (0.185, 0.20), (0.175, 0.27), (0.12, 0.315), (0.05, 0.30), (0.02, 0.26), (-0.02, 0.255), (-0.05, 0.30), (-0.12, 0.315), (-0.175, 0.27), (-0.185, 0.20), (-0.155, 0.15)]
    dentro = [(x * 0.82, 0.028 + z * 0.83) for x, z in est]
    M = Rx(-18)
    c.aggiungi(*prisma(est, 0.065), mat("legno"), M=M)
    c.aggiungi(*prisma(dentro, 0.072), mat("pane"), M=M, contorno=False)
    c.aggiungi(*prisma([(x * 0.70, 0.050 + z * 0.70) for x, z in est], 0.092), mat("rosso", 0.2), M=M, contorno=False)
    c.aggiungi(*scatola(0.05, 0.010, 0.018), mat("rosa_ch", 0.2), M=M @ T((-0.055, -0.048, 0.205)) @ Ry(-20), contorno=False)
    return c.appoggia().contorna()


def borraccia():
    c = Costruttore()
    c.aggiungi(*tornio([(0.0, 0.085), (0.02, 0.095), (0.24, 0.095), (0.29, 0.055), (0.32, 0.050)], 10), mat("celeste", 0.3))
    c.aggiungi(*tornio([(0.085, 0.099), (0.155, 0.099)], 10), mat("bianco"), contorno=False)
    c.aggiungi(*tornio([(0.31, 0.062), (0.37, 0.062), (0.385, 0.045)], 10), mat("rosso", 0.3))
    c.aggiungi(*tubo([(0.055 * math.cos(rad(a)), 0, 0.375 + 0.055 * math.sin(rad(a))) for a in range(0, 181, 36)], 0.013, 5), mat("notte"))
    c.aggiungi(*prisma([(0.035 * x, 0.12 + 0.035 * z) for x, z in ((0, -1), (0.9, 0.2), (0.5, 0.9), (0, 0.45), (-0.5, 0.9), (-0.9, 0.2))], 0.21), mat("turchese"), contorno=False)
    return c.contorna()


def cartella(colore="rosso"):
    """Cartella di scuola con la patta, le fibbie e la maniglia."""
    c = Costruttore()
    patta = {"rosso": "rosa", "turchese": "menta", "viola": "lilla_chiaro"}[colore]
    c.aggiungi(*blocco(0.42, 0.17, 0.32, 0.04), mat(colore, 0.4), M=T((0, 0, 0.16)))
    c.aggiungi(*blocco(0.435, 0.19, 0.185, 0.035), mat(patta, 0.45), M=T((0, -0.006, 0.245)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.045, 0.02, 0.16, 0.008), mat("notte"), M=T((s * 0.12, -0.103, 0.185)), contorno=False)
        c.aggiungi(*blocco(0.062, 0.022, 0.042, 0.008), mat("bianco", 0.3), M=T((s * 0.12, -0.112, 0.135)), contorno=False)
    c.aggiungi(*tubo([(-0.07, 0, 0.33), (-0.055, 0, 0.385), (0.055, 0, 0.385), (0.07, 0, 0.33)], 0.017, 6), mat("notte"))
    return c.contorna()


COLORI_CARTELLA = ("rosso", "turchese", "viola")


def gessi():
    """Tre gessetti colorati buttati a terra."""
    c = Costruttore()
    for x, y, a, m in ((-0.09, 0.0, 25, "rosa"), (0.05, 0.05, -40, "celeste"), (0.06, -0.09, 8, "bianco")):
        c.aggiungi(*tornio([(-0.08, 0.024), (0.07, 0.024), (0.085, 0.015)], 8), mat(m, 0.95), M=T((x, y, 0.024)) @ Rz(a) @ Ry(90))
    return c.contorna(0.010)


def mat_gesso(col="bianco"):
    return materiale("gesso_" + col, col, 1.0)


CIFRE = {1: [[(-0.3, 0.6), (0, 1), (0, 0)]], 2: [[(-0.4, 0.8), (0, 1), (0.4, 0.75), (-0.4, 0), (0.45, 0)]],
         3: [[(-0.4, 1), (0.4, 1), (-0.05, 0.58), (0.4, 0.3), (0.1, 0), (-0.4, 0.1)]], 4: [[(0.15, 0), (0.15, 1), (-0.45, 0.3), (0.45, 0.3)]],
         5: [[(0.4, 1), (-0.35, 1), (-0.35, 0.6), (0.3, 0.55), (0.35, 0.1), (-0.4, 0)]], 6: [[(0.3, 1), (-0.35, 0.4), (-0.2, 0), (0.3, 0.05), (0.3, 0.45), (-0.3, 0.4)]],
         7: [[(-0.4, 1), (0.4, 1), (-0.1, 0)]]}


def campana(k=0.42):
    """Il gioco della campana disegnato a terra: piano sottile, sette caselle e il semicerchio."""
    c = Costruttore()
    celle = [(0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4)]
    tinte = ("bianco", "rosa", "celeste", "limone", "bianco", "rosa", "celeste")
    for i, (x, y) in enumerate(celle):
        q = [((x - 0.46) * k, y * k + 0.04 * k), ((x + 0.46) * k, y * k + 0.04 * k), ((x + 0.46) * k, (y + 0.96) * k), ((x - 0.46) * k, (y + 0.96) * k)]
        c.aggiungi(*tratto(q, 0.030, 0.0, True), mat_gesso(tinte[i]), contorno=False)
        for l in CIFRE[i + 1]:
            c.aggiungi(*tratto([(x * k + px * k * 0.42, (y + 0.25) * k + py * k * 0.5) for px, py in l], 0.026, 0.0), mat_gesso(tinte[i]), contorno=False)
    c.aggiungi(*tratto(cerchio(0.96 * k, 11, 0, 5.04 * k, da=0, a=180) , 0.030, 0.0, True), mat_gesso(), contorno=False)
    return c


def disegni():
    """Disegni di gesso sull'asfalto: un sole, un fiore, una nuvola e una casetta."""
    c = Costruttore()
    g = mat_gesso
    def linea(p, col, chiuso=False, l=0.024):
        c.aggiungi(*tratto(p, l, 0.0, chiuso), g(col), contorno=False)
    linea(cerchio(0.13, 14, -0.62, 0.05), "limone", True)
    for a in range(0, 360, 45):
        linea([(-0.62 + r * math.cos(rad(a)), 0.05 + r * math.sin(rad(a))) for r in (0.18, 0.25)], "limone")
    for a in range(0, 360, 72):
        linea(cerchio(0.062, 9, 0.02 + 0.095 * math.cos(rad(a + 18)), 0.12 + 0.095 * math.sin(rad(a + 18))), "rosa", True)
    linea(cerchio(0.038, 8, 0.02, 0.12), "bianco", True)
    linea([(0.02, -0.03), (0.01, -0.14), (0.03, -0.25)], "verde_ch")
    linea([(0.45, -0.20), (0.45, 0.06), (0.60, 0.21), (0.75, 0.06), (0.75, -0.20)], "celeste", True)
    linea([(0.56, -0.20), (0.56, -0.06), (0.65, -0.06), (0.65, -0.20)], "bianco")
    return c


def pozzanghera(seme=1, sx=0.6, sy=0.34):
    """Pozzanghera: una macchia sottile che riflette, con l'orlo bagnato."""
    c = Costruttore()
    rn = random.Random(seme)
    fasi = [rn.uniform(0, 6.28) for _ in range(3)]
    def forma(k):
        out = []
        for i in range(22):
            a = 2 * math.pi * i / 22
            r = 1 + 0.13 * math.sin(2 * a + fasi[0]) + 0.10 * math.sin(3 * a + fasi[1]) + 0.05 * math.sin(5 * a + fasi[2])
            out.append((sx * r * k * math.cos(a), sy * r * k * math.sin(a)))
        return out
    c.aggiungi(*lenzuolo(forma(1.10), 0.0), mat("asfalto_sc", 0.3), contorno=False)
    c.aggiungi(*lenzuolo(forma(1.0), 0.004), mat_acqua(), contorno=False)
    return c


# ---------------------------------------------------------------------------
# La finestra con la mamma che chiama
# ---------------------------------------------------------------------------
def finestra(posa="chiama"):
    """Finestra con le persiane e la mamma: «chiama» con le mani a imbuto, «mestolo» quando è pronto.
    Origine sul filo del muro, in basso al centro del davanzale."""
    c = Costruttore()
    bi, tu, pe, no = mat("bianco"), mat("turchese", 0.5), mat("pelle"), mat("notte", 0.45)
    me = posa == "mestolo"
    c.aggiungi(*scatola(1.02, 0.02, 1.22), mat("rosa_sc", 0.9), M=T((0, -0.012, 0.66)), contorno=False)
    c.aggiungi(*scatola(0.98, 0.01, 0.50), materiale("luce_casa", "#FFE3B0", 0.9, emis=0.25), M=T((0, -0.028, 0.98)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.09, 0.12, 1.34, 0.015), bi, M=T((s * 0.54, -0.05, 0.66)))
        Mp = T((s * 0.60, -0.07, 0.66)) @ Rz(s * 16) @ T((s * 0.25, 0, 0))
        c.aggiungi(*blocco(0.48, 0.045, 1.24, 0.012), tu, M=Mp)
        for k in range(6):
            c.aggiungi(*scatola(0.36, 0.03, 0.09), mat("turchese_scuro", 0.6), M=Mp @ T((0, -0.022, -0.48 + 0.19 * k)) @ Rx(18), contorno=False)
    c.aggiungi(*blocco(1.20, 0.17, 0.12, 0.015), bi, M=T((0, -0.06, 1.33)))
    c.aggiungi(*blocco(1.34, 0.26, 0.09, 0.02), bi, M=T((0, -0.12, 0.0)))
    # la mamma: busto, grembiule, testa con lo chignon
    dx = 0.05 if me else 0.0
    Mb = T((dx, -0.17, 0.10)) @ Rx(10 if not me else 3) @ Ry(0 if not me else 5)
    c.aggiungi(*tornio([(-0.06, 0.225), (0.16, 0.215), (0.34, 0.170), (0.40, 0.080)], 11), mat("celeste"), M=Mb @ Sc(1, 0.62, 1))
    c.aggiungi(*prisma([(-0.105, -0.05), (0.105, -0.05), (0.085, 0.25), (-0.085, 0.25)], 0.05), bi, M=Mb @ T((0, -0.125, 0)) @ Rx(-6), contorno=False)
    r = (0.195, 0.180, 0.190)
    Mt = Mb @ T((0, -0.02, 0.555)) @ Rx(3) @ Ry(-7 if me else 0)
    tondo(c, (0, 0, 0), r, pe, M=Mt, seg=13, anelli=8)
    calotta(c, Mt @ T((0, 0.012, 0.012)) @ Ry(-9) @ Sc(r[0] * 1.13, r[1] * 1.13, r[2] * 1.12), materiale("castano", "#7B4A6B", 0.5), -0.25, 0.48, -0.30)
    tondo(c, (0, 0.06, 0.245), (0.092, 0.085, 0.080), materiale("castano", "#7B4A6B", 0.5), M=Mt, seg=9, anelli=6)
    c.aggiungi(*anello_tubo(0.070, 0.018, 10, 5), mat("rosso"), M=Mt @ T((0, 0.06, 0.195)), contorno=False)
    for s in (-1, 1):
        occhio(c, Mt @ sup((0, 0, 0), r, s * 0.072, 0.005), 0.040, "felice" if me else "aperto", s, sguardo=(0, -0.2), alto=1.2, pup=0.72)
    guance(c, (0, 0, 0), r, 0, 0, 0.0001)
    for s in (-1, 1):
        c.aggiungi(*sfera(8, 5), mat("guancia"), M=Mt @ sup((0, 0, 0), r, s * 0.120, -0.060) @ Sc(0.032, 0.010, 0.023), contorno=False)
    bocca(c, Mt @ sup((0, 0, 0), r, 0, -0.090, 0.002), 0.056, "sorriso" if me else "aperta", linea=0.12)
    # braccia
    for s in (-1, 1):
        sp = Mb @ Vector((s * 0.165, -0.02, 0.32))
        if me and s > 0:
            ma, polo = sp + Vector((0.20, -0.08, 0.26)), (1, 0, -0.6)
        elif me:
            ma, polo = Vector((-0.27, -0.20, 0.075)), (-1, 0, 0.3)
        else:
            ma, polo = Mt @ Vector((s * 0.125, -0.245, -0.105)), (s, 0.1, -0.7)
        p = arto(c, sp, ma, 0.185, polo, 0.055, 0.042, mat("celeste"))
        tondo(c, p, (0.048, 0.050, 0.055), pe, seg=8, anelli=6)
        if s > 0:
            Mm = T(p) @ se(me) @ Ry(12)
            c.aggiungi(*tubo([(0, -0.02, -0.10), (0, -0.02, 0.24)], 0.016, 6), mat("legno"), M=Mm)
            c.aggiungi(*sfera(9, 6), mat("legno"), M=Mm @ T((0, -0.02, 0.28)) @ Sc(0.060, 0.030, 0.070))
    # cassetta di fiori sul davanzale
    c.aggiungi(*blocco(0.86, 0.15, 0.13, 0.02), mat("legno"), M=T((0, -0.33, -0.045)))
    for k in range(7):
        x = -0.36 + 0.12 * k
        tondo(c, (x, -0.33, 0.045), (0.070, 0.070, 0.055), mat("lime"), seg=7, anelli=5)
        tondo(c, (x + 0.01, -0.375, 0.085 + 0.018 * (k % 2)), (0.036, 0.030, 0.036), mat(("rosso", "bianco", "rosa")[k % 3]), seg=6, anelli=4, contorno=False)
    return c.contorna()


# ---------------------------------------------------------------------------
# I quattro cortili. Larghi 12 metri (bastano anche in orizzontale). Fondale: origine sul filo del
# muro, a terra. Terreno: origine al centro della fila; va da y = +3 (il muro) a y = -9.
# ---------------------------------------------------------------------------
LARGO, DIETRO, DAVANTI = 12.0, 3.0, -9.0
MEZZA_CORDA = 2.0            # mezza distanza fra la mano di Bettolina e il paletto
RAGGIO_CORDA = 0.70
FETTA = 40.0                 # gradi del giro in cui la corda striscia a terra


def _cielo(c, colore="pervinca", alto=9.0, y=1.2, nuvole=()):
    """Quinta del cielo con qualche nuvola piatta."""
    c.aggiungi(*scatola(LARGO + 4, 0.05, alto), materiale("cielo_" + colore, colore, 1.0, emis=0.30), M=T((0, y, alto / 2)), contorno=False)
    m = materiale("nuvola_" + colore, {"pervinca": "#C9D2F8"}.get(colore, "#8F97DA"), 1.0, emis=0.30)
    for x, z, k in nuvole:
        for i, (dx, dz, r) in enumerate(((0, 0, 0.55), (0.6, -0.08, 0.42), (-0.6, -0.1, 0.40), (0.2, 0.25, 0.42), (1.0, -0.2, 0.25))):
            c.aggiungi(*sfera(10, 6), m, M=T((x + dx * k, y - 0.10 + 0.01 * i, z + dz * k)) @ Sc(r * k, 0.05, r * k * 0.72), contorno=False)


def _finestrella(c, x, z, w, h, telaio, vetro, persiane=None, y=0.0, croce=True):
    c.aggiungi(*scatola(w + 0.16, 0.08, h + 0.16), telaio, M=T((x, y - 0.03, z)), contorno=False)
    c.aggiungi(*scatola(w, 0.04, h), vetro, M=T((x, y - 0.06, z)), contorno=False)
    if croce:
        c.aggiungi(*scatola(0.05, 0.03, h), telaio, M=T((x, y - 0.085, z)), contorno=False)
        c.aggiungi(*scatola(w, 0.03, 0.05), telaio, M=T((x, y - 0.088, z + h * 0.12)), contorno=False)
    if persiane:
        for s in (-1, 1):
            c.aggiungi(*scatola(w * 0.46, 0.05, h + 0.06), persiane, M=T((x + s * (w * 0.75 + 0.06), y - 0.045, z)), contorno=False)
    c.aggiungi(*scatola(w + 0.30, 0.18, 0.07), telaio, M=T((x, y - 0.08, z - h / 2 - 0.09)), contorno=False)


def _panno(c, tipo, x, z, k, m, y):
    """Un panno steso: maglietta, lenzuolo, calzini."""
    if tipo == "maglia":
        p = [(-0.20, -0.55), (0.20, -0.55), (0.20, -0.17), (0.32, -0.25), (0.40, -0.10), (0.20, 0.0), (0.08, 0.0), (0, -0.05), (-0.08, 0.0), (-0.20, 0.0), (-0.40, -0.10), (-0.32, -0.25), (-0.20, -0.17)]
    elif tipo == "telo":
        p = [(-0.42, -0.62), (-0.14, -0.67), (0.14, -0.60), (0.42, -0.66), (0.42, 0.0), (-0.42, 0.0)]
    else:
        p = [(-0.06, -0.24), (0.0, -0.33), (0.15, -0.33), (0.16, -0.24), (0.06, -0.20), (0.06, 0.0), (-0.06, 0.0)]
    c.aggiungi(*prisma([(a * k, b * k) for a, b in p], 0.03), m, M=T((x, y, z)), contorno=False)


def fondale_casa():
    """Casa di ringhiera: facciata rosa antico, due ballatoi, panni stesi, portone."""
    c = Costruttore()
    ro, rc, rs = mat("rosa", 0.9), mat("rosa_ch", 0.9), mat("rosa_sc", 0.9)
    fe, bi, ve, me, li = mat("ferro"), mat("rosa_ch"), mat("vetro", 0.3), mat("menta", 0.8), mat("lilla")
    _cielo(c, "pervinca", 10.0, 1.3, ((-4.3, 8.6, 1.0), (3.6, 9.0, 0.9)))
    H = 7.6
    c.aggiungi(*scatola(LARGO, 0.4, H), ro, M=T((0, 0.2, H / 2)), contorno=False)
    c.aggiungi(*scatola(LARGO, 0.06, 0.55), rs, M=T((0, -0.03, 0.275)), contorno=False)
    # tetto con la gronda
    c.aggiungi(*scatola(LARGO + 0.3, 1.0, 0.16), rs, M=T((0, -0.1, H + 0.05)), contorno=False)
    # piano terra: portone ad arco e finestre
    arco = [(-0.62, 0), (0.62, 0), (0.62, 1.45)] + [(0.62 * math.cos(rad(a)), 1.45 + 0.55 * math.sin(rad(a))) for a in range(20, 161, 20)] + [(-0.62, 1.45)]
    c.aggiungi(*prisma([(x * 1.16, z * 1.06) for x, z in arco], 0.10), rc, M=T((-3.9, -0.03, 0)), contorno=False)
    c.aggiungi(*prisma(arco, 0.08), li, M=T((-3.9, -0.07, 0)), contorno=False)
    c.aggiungi(*scatola(0.04, 0.03, 1.95), mat("ferro"), M=T((-3.9, -0.115, 0.98)), contorno=False)
    for x in (-1.7, 0.3, 2.3, 4.6):
        _finestrella(c, x, 1.40, 0.70, 0.95, bi, ve, me)
    # ballatoi: soletta, mensole, ringhiera, porte e finestre
    for z in (2.65, 5.10):
        c.aggiungi(*scatola(LARGO, 0.95, 0.14), rc, M=T((0, -0.47, z)), contorno=False)
        c.aggiungi(*scatola(LARGO, 0.03, 0.05), rs, M=T((0, -0.96, z - 0.02)), contorno=False)
        for k in range(7):
            c.aggiungi(*prisma([(0, 0), (0.5, 0.35), (0, 0.35)], 0.10), rs, M=T((-5.4 + 1.8 * k, 0, z - 0.42)) @ Rz(-90), contorno=False)
        for zz in (z + 0.16, z + 0.92):
            c.aggiungi(*scatola(LARGO, 0.045, 0.045), fe, M=T((0, -0.88, zz)), contorno=False)
        for k in range(61):
            c.aggiungi(*scatola(0.028, 0.028, 0.80), fe, M=T((-6 + 0.2 * k, -0.88, z + 0.52)), contorno=False)
    for z, por, fin in ((2.72, (-4.6, 0.95, 4.8), (-2.6, 2.9)), (5.17, (-2.9, 2.4), (-4.8, -0.4, 4.7))):
        for x in por:
            c.aggiungi(*scatola(0.98, 0.08, 1.85), bi, M=T((x, -0.03, z + 0.925)), contorno=False)
            c.aggiungi(*scatola(0.82, 0.05, 1.77), li, M=T((x, -0.06, z + 0.885)), contorno=False)
            c.aggiungi(*scatola(0.50, 0.03, 0.55), ve, M=T((x, -0.085, z + 1.35)), contorno=False)
        for x in fin:
            _finestrella(c, x, z + 1.15, 0.66, 0.85, bi, ve, me)
    # panni stesi davanti al primo e al secondo ballatoio
    for z, y, x0, x1, roba in ((4.93, -1.04, -5.8, -1.3, (("maglia", -5.2, "celeste"), ("telo", -4.2, "bianco"), ("calza", -3.45, "lilla"), ("calza", -3.15, "lilla"), ("maglia", -2.4, "limone_p"))),
                               (4.93, -1.04, 1.3, 5.8, (("telo", 2.0, "rosa_ch"), ("maglia", 3.0, "menta"), ("calza", 3.7, "bianco"), ("calza", 4.0, "bianco"), ("telo", 4.8, "lilla_chiaro")))):
        c.aggiungi(*tubo([(x0, y, z), ((x0 + x1) / 2, y, z - 0.07), (x1, y, z)], 0.012, 4), bi, contorno=False)
        for t, x, m in roba:
            _panno(c, t, x, z - 0.03, 1.0, materiale("limone_p", "#FBEBA0") if m == "limone_p" else mat(m), y)
    # vasi sui ballatoi
    for x, z in ((-1.6, 2.72), (3.9, 2.72), (-1.5, 5.17), (1.2, 5.17)):
        c.aggiungi(*tornio([(0, 0.10), (0.20, 0.14)], 8), mat("legno"), M=T((x, -0.55, z)), contorno=False)
        tondo(c, (x, -0.55, z + 0.33), (0.20, 0.18, 0.18), mat("verde_ch"), seg=8, anelli=6, contorno=False)
    # pluviale
    c.aggiungi(*tubo([(5.75, -0.10, 0.1), (5.75, -0.10, 7.4)], 0.06, 6), rs, contorno=False)
    return c


def fondale_scuola():
    """Scuola: muro celeste, finestre alte, orologio sopra la porta, campanella, aiuola."""
    c = Costruttore()
    mu, bi, ve = mat("muro_scuola", 0.9), mat("bianco"), mat("vetro", 0.3)
    _cielo(c, "pervinca", 9.0, 1.3, ((-3.6, 7.0, 1.0), (4.2, 7.3, 0.8)))
    H = 5.4
    c.aggiungi(*scatola(LARGO, 0.4, H), mu, M=T((0, 0.2, H / 2)), contorno=False)
    c.aggiungi(*scatola(LARGO, 0.10, 0.70), mat("pervinca", 0.9), M=T((0, -0.05, 0.35)), contorno=False)
    c.aggiungi(*scatola(LARGO, 0.14, 0.10), bi, M=T((0, -0.05, 0.75)), contorno=False)
    c.aggiungi(*scatola(LARGO + 0.2, 0.7, 0.20), bi, M=T((0, 0.0, H)), contorno=False)
    # timpano con l'orologio
    c.aggiungi(*prisma([(-1.7, 0), (1.7, 0), (1.7, 0.5), (0, 1.35), (-1.7, 0.5)], 0.5), mu, M=T((0, 0.0, H - 0.3)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * 1.85, -0.05, H + 0.15), (0, -0.05, H + 1.08)], 0.10, 5), bi, contorno=False)
    Mo = T((0, -0.27, H - 0.25))
    c.aggiungi(*cilindro(20, 0.62, None, 0.10), mat("viola"), M=Mo @ Rx(90), contorno=False)
    c.aggiungi(*cilindro(20, 0.52, None, 0.12), bi, M=Mo @ Rx(90), contorno=False)
    for k in range(12):
        c.aggiungi(*scatola(0.035, 0.02, 0.10), mat("notte"), M=Mo @ T((0, -0.065, 0)) @ Ry(30 * k) @ T((0, 0, 0.43)), contorno=False)
    for a, l in ((-125, 0.26), (0, 0.38)):
        c.aggiungi(*scatola(0.05, 0.02, l), mat("notte"), M=Mo @ T((0, -0.075, 0)) @ Ry(a) @ T((0, 0, l / 2 - 0.03)), contorno=False)
    # porta a due battenti con i gradini e la campanella
    c.aggiungi(*scatola(1.90, 0.12, 2.55), bi, M=T((0, -0.06, 1.275)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*scatola(0.80, 0.08, 2.35), mat("turchese", 0.8), M=T((s * 0.42, -0.10, 1.175)), contorno=False)
        c.aggiungi(*scatola(0.50, 0.04, 0.95), ve, M=T((s * 0.42, -0.15, 1.60)), contorno=False)
    c.aggiungi(*scatola(2.5, 0.75, 0.14), mat("asfalto_ch"), M=T((0, -0.37, 0.07)), contorno=False)
    c.aggiungi(*tornio([(0, 0.15), (0.05, 0.13), (0.16, 0.10), (0.22, 0.0)], 9), mat("rosa_sc", 0.4), M=T((1.32, -0.25, 2.25)), contorno=False)
    c.aggiungi(*tubo([(1.32, 0, 2.53), (1.32, -0.25, 2.53), (1.32, -0.25, 2.44)], 0.03, 5), mat("ferro"), contorno=False)
    # finestre alte, con i disegni dei bambini attaccati ai vetri
    for i, x in enumerate((-4.9, -3.4, -1.9, 1.9, 3.4, 4.9)):
        _finestrella(c, x, 2.75, 1.0, 2.5, bi, ve)
        c.aggiungi(*scatola(1.0, 0.03, 0.05), bi, M=T((x, -0.088, 2.1)), contorno=False)
        c.aggiungi(*scatola(0.30, 0.02, 0.36), mat(("rosa", "limone_scuro", "verde_ch")[i % 3]) if i % 3 != 1 else materiale("limone_p", "#FBEBA0"), M=T((x - 0.24 + 0.12 * (i % 2), -0.10, 1.80)) @ Ry(6 - 5 * (i % 3)), contorno=False)
    # aiuole coi fiori
    for s in (-1, 1):
        c.aggiungi(*scatola(3.9, 0.62, 0.24), mat("rosa_ch"), M=T((s * 3.65, -0.45, 0.12)), contorno=False)
        for k in range(8):
            x = s * (1.95 + 0.48 * k)
            tondo(c, (x, -0.45, 0.36), (0.30, 0.24, 0.20 + 0.04 * (k % 2)), mat("verde_ch"), seg=8, anelli=5, contorno=False)
            for j in (-1, 1):
                tondo(c, (x + j * 0.11, -0.66, 0.42 + 0.05 * j), (0.06, 0.05, 0.06), mat(("rosa", "bianco", "lilla")[(k + j) % 3]), seg=6, anelli=4, contorno=False)
    return c


def fondale_spiaggia():
    """Spiaggia: cabine a righe, mare verde menta, vele, una fila di bandierine."""
    c = Costruttore()
    bi, me = mat("bianco"), mat("menta", 0.4)
    _cielo(c, "pervinca", 9.0, 2.6, ((-3.2, 5.6, 1.2), (3.4, 6.3, 1.0), (0.4, 4.4, 0.6)))
    c.aggiungi(*scatola(LARGO + 4, 0.08, 2.35), me, M=T((0, 2.45, 1.175)), contorno=False)
    c.aggiungi(*scatola(LARGO + 4, 0.10, 0.30), materiale("menta_2", "#C4F0DF", 0.4), M=T((0, 2.42, 1.05)), contorno=False)
    for k in range(9):
        c.aggiungi(*scatola(0.9, 0.05, 0.05), bi, M=T((-5.6 + 1.4 * k, 2.38, 1.55 + 0.22 * (k % 3))), contorno=False)
    for x, k in ((-0.9, 0.8), (1.4, 0.55)):       # vele lontane
        c.aggiungi(*prisma([(0.05, 0.2), (0.75, 0.2), (0.05, 1.35)], 0.03), bi, M=T((x, 2.30, 2.15)) @ Sc(k), contorno=False)
        c.aggiungi(*prisma([(-0.05, 0.2), (-0.05, 1.15), (-0.48, 0.2)], 0.03), mat("rosa"), M=T((x, 2.30, 2.15)) @ Sc(k), contorno=False)
        c.aggiungi(*prisma([(-0.45, 0), (0.55, 0), (0.75, 0.16), (-0.6, 0.16)], 0.05), mat("lilla"), M=T((x, 2.30, 2.15)) @ Sc(k), contorno=False)
    tinte = ("rosa", "celeste", "lilla", "menta", "rosa", "lilla")
    for i, x in enumerate((-5.1, -3.55, -2.0, 2.0, 3.55, 5.1)):
        m = mat(tinte[i], 0.8)
        for k in range(7):
            c.aggiungi(*scatola(0.19, 1.0, 2.05), bi if k % 2 else m, M=T((x - 0.57 + 0.19 * k, 0.5, 1.12)), contorno=False)
        c.aggiungi(*prisma([(-0.665, 0), (0.665, 0), (0, 0.55)], 1.0), m, M=T((x, 0.5, 2.145)), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*scatola(0.98, 1.25, 0.07), bi, M=T((x + s * 0.38, 0.45, 2.44)) @ Ry(s * 39.6), contorno=False)
        c.aggiungi(*scatola(0.66, 0.05, 1.55), bi, M=T((x, -0.01, 0.92)), contorno=False)
        c.aggiungi(*scatola(0.55, 0.05, 1.44), m, M=T((x, -0.03, 0.92)), contorno=False)
        c.aggiungi(*cilindro(10, 0.13, None, 0.04), bi, M=T((x, -0.06, 1.35)) @ Rx(90), contorno=False)
        c.aggiungi(*scatola(1.35, 0.30, 0.12), mat("legno"), M=T((x, -0.1, 0.06)), contorno=False)
    # salvagente e ombrellone chiuso fra le cabine
    c.aggiungi(*anello_tubo(0.26, 0.085, 16, 6), mat("rosa_sc"), M=T((-1.0, -0.05, 0.33)) @ Rx(75), contorno=False)
    # ombrellone aperto al centro, lontano
    v, f = tornio([(0, 1.05), (0.28, 0.62), (0.42, 0.0)], 12)
    for par, m in ((0, bi), (1, mat("rosa"))):
        c.aggiungi(v, [fa for i, fa in enumerate(f[1:]) if (i % 12) % 2 == par], m, M=T((0.35, 0.9, 1.75)) @ Ry(10), contorno=False)
    c.aggiungi(*tubo([(0.28, 0.9, 0), (0.42, 0.9, 2.15)], 0.03, 6), bi, contorno=False)
    return c


def fondale_tetto():
    """Tetto di sera: comignoli, antenne, case lontane con le finestre accese, lucine a sfera."""
    c = Costruttore()
    _cielo(c, "sera", 9.0, 3.2, ((-3.8, 6.3, 1.0), (2.6, 7.3, 0.8), (4.6, 5.2, 0.7)))
    lu = materiale("lucina", "lucina", 0.5, emis=2.6)
    fi = materiale("finestra_accesa", "#FFE3A8", 0.8, emis=0.7)
    c.aggiungi(*cilindro(20, 0.62, None, 0.04), materiale("luna", "#FFF6D8", 0.9, emis=0.8), M=T((3.5, 3.0, 6.3)) @ Rx(90), contorno=False)
    rn = random.Random(4)
    for strato, (y, m, h0) in enumerate(((2.8, "sera_sc", 2.6), (1.9, "tetto", 1.7))):   # case lontane
        x = -7.0
        while x < 7.0:
            w, h = rn.uniform(1.1, 1.9), h0 + rn.uniform(-0.45, 0.75)
            t = rn.uniform(0.3, 0.6)
            c.aggiungi(*prisma([(0, 0), (w, 0), (w, h), (w / 2, h + t), (0, h)], 0.5), mat(m, 0.9), M=T((x, y, 0)), contorno=False)
            for i in range(2):
                for j in range(2):
                    if rn.random() < 0.55:
                        c.aggiungi(*scatola(0.17, 0.02, 0.24), fi, M=T((x + w * (0.3 + 0.4 * i), y - 0.26, h - 0.35 - 0.55 * j)), contorno=False)
            x += w
    # parapetto coi coppi
    c.aggiungi(*scatola(LARGO, 0.35, 0.85), mat("tetto_ch", 0.9), M=T((0, 0.17, 0.42)), contorno=False)
    for k in range(20):
        c.aggiungi(*tornio([(-0.27, 0.16), (0.27, 0.13)], 6), mat("comignolo", 0.8), M=T((-5.7 + 0.6 * k, 0.14, 0.86)) @ Ry(90), contorno=False)
    # comignoli
    for x, h, w in ((-4.6, 2.1, 0.8), (4.3, 2.5, 0.95), (1.0, 1.55, 0.6)):
        c.aggiungi(*scatola(w, 0.7, h), mat("comignolo", 0.9), M=T((x, 0.75, h / 2)), contorno=False)
        c.aggiungi(*scatola(w + 0.2, 0.9, 0.16), mat("rosa_sc", 0.9), M=T((x, 0.75, h)), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*tornio([(0, 0.13), (0.34, 0.10), (0.36, 0.15), (0.44, 0.15)], 8), mat("rosa_sc"), M=T((x + s * w * 0.24, 0.75, h + 0.06)), contorno=False)
    # antenne
    for x, h in ((-2.5, 3.3), (2.7, 3.0)):
        c.aggiungi(*tubo([(x, 0.5, 0), (x, 0.5, h)], 0.03, 5), mat("notte"), contorno=False)
        for k in range(4):
            c.aggiungi(*tubo([(x - 0.45 + 0.07 * k, 0.5, h - 0.1 - 0.17 * k), (x + 0.45 - 0.07 * k, 0.5, h - 0.1 - 0.17 * k)], 0.018, 4), mat("notte"), contorno=False)
    # due pali e le lucine a sfera su tre campate
    for x in (-5.8, -2.0, 2.0, 5.8):
        c.aggiungi(*tubo([(x, -0.15, 0), (x, -0.15, 3.75)], 0.045, 6), mat("asfalto_sc"), contorno=False)
    for x0, x1 in ((-5.8, -2.0), (-2.0, 2.0), (2.0, 5.8)):
        p = [(x0 + (x1 - x0) * k / 10, -0.15, 3.70 - 0.75 * (1 - (2 * k / 10 - 1) ** 2)) for k in range(11)]
        c.aggiungi(*tubo(p, 0.014, 4), mat("notte"), contorno=False)
        for q in p[1:-1]:
            c.aggiungi(*sfera(6, 4, 0.095), lu, M=T((q[0], q[1], q[2] - 0.11)), contorno=False)
    return c


FONDALI = {"casa": fondale_casa, "scuola": fondale_scuola, "spiaggia": fondale_spiaggia, "tetto": fondale_tetto}


def fetta_di_terra():
    """La fetta di terra vista nel cortile: la lente che la corda spazza nei 40 gradi buoni."""
    c = Costruttore()
    oro = materiale("oro_segno", "#F5B62A", 0.8, emis=0.12)
    k = math.tan(rad(FETTA / 2)) * RAGGIO_CORDA
    xs = [-1 + 2 * i / 24 for i in range(25)]
    sopra = [(x * (MEZZA_CORDA - 0.18), k * (1 - abs(x) ** PANCIA)) for x in xs]
    sotto = [(x, -y) for x, y in reversed(sopra)][1:-1]
    c.aggiungi(*lenzuolo([(x, -y) for x, y in sopra] + [(x, y) for x, y in reversed(sopra)][1:-1], 0.0), materiale("oro_velo", "oro", 0.8, alfa=0.30), contorno=False)
    c.aggiungi(*tratto(sopra + sotto, 0.065, 0.004, True), oro, contorno=False)
    return c


def _terreno_base(tinta, striscia, rough=0.4, bande=()):
    """Piano, strisce di tono diverso verso chi gioca, striscia chiara della fila, fetta di terra."""
    c = Costruttore()
    L = LARGO / 2 + 1
    c.aggiungi(*scatola(2 * L, DIETRO - DAVANTI, 0.10), mat(tinta, rough), M=T((0, (DIETRO + DAVANTI) / 2, -0.05)), contorno=False)
    for y0, y1, m in bande:
        c.aggiungi(*lenzuolo([(-L, y0), (L, y0), (L, y1), (-L, y1)], 0.003), mat(m, rough), contorno=False)
    n = 16                                       # bordo della striscia un po' irregolare, come consumato
    rn = random.Random(3)
    giu = [(-2.75 + 5.5 * i / n, -0.62 + rn.uniform(-0.03, 0.03)) for i in range(n + 1)]
    su = [(-2.75 + 5.5 * i / n, 0.62 + rn.uniform(-0.03, 0.03)) for i in range(n + 1)]
    c.aggiungi(*lenzuolo(giu + su[::-1], 0.006), mat(striscia, rough), contorno=False)
    c.unisci(fetta_di_terra(), T((0, 0, 0.012)))
    return c


def terreno_casa():
    """Asfalto lilla lucido dopo il temporale: rappezzi, tombino, crepe e pozzanghere."""
    c = _terreno_base("asfalto", "asfalto_ch", 0.38)
    for x, y, w, h in ((-3.6, -1.9, 1.3, 0.8), (2.9, -3.4, 1.6, 0.9), (4.2, 1.2, 1.2, 0.7)):
        c.aggiungi(*lenzuolo([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2 + 0.05), (x + w / 2 - 0.05, y + h / 2), (x - w / 2 + 0.05, y + h / 2)], 0.005), mat("asfalto_sc", 0.4), contorno=False)
    for x, y, sx, sy, s in ((-1.70, 1.45, 0.75, 0.36, 1), (1.55, -1.28, 0.80, 0.36, 2), (-1.75, -2.25, 0.72, 0.42, 5), (3.9, -1.1, 0.8, 0.4, 7), (-4.3, 0.4, 0.8, 0.4, 9), (1.8, 1.9, 0.7, 0.3, 4)):
        c.unisci(pozzanghera(s, sx, sy), T((x, y, 0.008)))
    c.aggiungi(*lenzuolo(cerchio(0.34, 20, 3.6, -2.2), 0.007), mat("ferro", 0.4), contorno=False)
    c.aggiungi(*tratto(cerchio(0.27, 18, 3.6, -2.2), 0.03, 0.009, True), mat("asfalto_sc"), contorno=False)
    for p in ([(-5.5, -0.9), (-4.7, -1.1), (-4.2, -0.85), (-3.6, -1.05)], [(0.4, 2.4), (0.9, 2.1), (1.0, 1.6)], [(-3.6, -4.2), (-3.0, -3.9), (-2.7, -4.3), (-2.1, -4.2)]):
        c.aggiungi(*tratto(p, 0.035, 0.005), mat("asfalto_sc"), contorno=False)
    return c


def terreno_scuola():
    """Cortile di scuola: mattonelle lilla, righe del campo, campana e disegni di gesso."""
    c = _terreno_base("asfalto_ch", "lilla_chiaro", 0.55, ((-9.0, -4.0, "asfalto"),))
    for y in (-0.95, 0.95):
        c.aggiungi(*tratto([(-7, y), (7, y)], 0.07, 0.005), mat("bianco"), contorno=False)
    c.aggiungi(*tratto(cerchio(1.5, 32, 0, -3.1, ry=1.2), 0.07, 0.005, True), mat("bianco"), contorno=False)
    c.unisci(campana(0.40), T((-3.6, -3.4, 0.008)))
    c.unisci(disegni(), T((3.1, -2.2, 0.008)) @ Sc(1.5))
    c.unisci(pozzanghera(2, 0.65, 0.3), T((-1.4, 1.9, 0.008)))
    return c


def terreno_spiaggia():
    """Sabbia chiara: dune piatte, conchiglie, secchiello, riga di pietruzze."""
    c = _terreno_base("sabbia", "sabbia_ch", 0.95)
    chiara = materiale("duna", "#F2D9A8", 0.95)
    for x, y, sx, sy, s in ((-3.6, -1.7, 1.5, 0.35, 3), (3.4, -2.3, 1.7, 0.40, 6), (-0.6, -3.7, 2.0, 0.45, 8), (4.4, 0.9, 1.1, 0.25, 2), (-4.4, 1.7, 1.2, 0.25, 5), (0.7, 1.9, 1.3, 0.22, 1)):
        c.aggiungi(*lenzuolo([(x + a * 1.0, y + b) for a, b in cerchio(sx, 18, ry=sy)], 0.005), chiara, contorno=False)
    rn = random.Random(12)
    for k in range(16):                           # conchiglie e sassolini
        x, y = rn.uniform(-5.5, 5.5), rn.choice((rn.uniform(-4.5, -1.0), rn.uniform(1.0, 2.6)))
        tondo(c, (x, y, 0.02), (0.06, 0.05, 0.035), mat(("rosa", "bianco", "lilla_chiaro")[k % 3]), seg=7, anelli=4, contorno=False)
    v, f = tornio([(0, 0.13), (0.27, 0.19)], 10)
    c.aggiungi(v, f, mat("turchese"), M=T((-2.9, -1.45, 0)), contorno=False)
    c.aggiungi(*lenzuolo(cerchio(0.165, 10), 0.272), mat("sabbia"), M=T((-2.9, -1.45, 0)), contorno=False)
    c.aggiungi(*tornio([(0, 0.22), (0.20, 0.15), (0.21, 0.0)], 9), chiara, M=T((-2.45, -1.65, 0)), contorno=False)
    return c


def terreno_tetto():
    """Terrazza di sera: mattonelle viola a scacchi, un tappeto, vasetti."""
    c = _terreno_base("tetto", "tetto_ch", 0.45)
    for i in range(14):
        for j in range(12):
            if (i + j) % 2:
                x, y = -7 + i, DAVANTI + j
                c.aggiungi(*lenzuolo([(x + 0.02, y + 0.02), (x + 0.98, y + 0.02), (x + 0.98, y + 0.98), (x + 0.02, y + 0.98)], 0.003), materiale("tetto_2", "#8775BE", 0.45), contorno=False)
    for x, y in ((-3.3, -1.3), (3.4, -1.5), (3.0, 2.2), (-2.6, 2.2)):
        c.aggiungi(*tornio([(0, 0.15), (0.26, 0.21)], 9), mat("comignolo"), M=T((x, y, 0)), contorno=False)
        tondo(c, (x, y, 0.44), (0.27, 0.25, 0.25), mat("verde_ch"), seg=9, anelli=6, contorno=False)
        for k in range(5):
            a = 72 * k
            tondo(c, (x + 0.17 * math.cos(rad(a)), y - 0.12 + 0.12 * math.sin(rad(a)), 0.58), (0.05, 0.05, 0.05), mat("rosa"), seg=6, anelli=4, contorno=False)
    c.unisci(pozzanghera(5, 0.7, 0.3), T((1.3, -1.7, 0.008)))
    return c


TERRENI = {"casa": terreno_casa, "scuola": terreno_scuola, "spiaggia": terreno_spiaggia, "tetto": terreno_tetto}

PEZZI = {
    "bettolina-braccio": braccio, "ombra": ombra, "ombra-oro": (lambda: ombra(True)), "polvere": polvere, "stelline": stelline,
    "segno-pollice": segno_pollice, "fetta-di-terra": fetta_di_terra, "pozzanghera": pozzanghera,
    **{"corda-" + t: (lambda t=t: testa_corda(t)) for t in TESTE},
    "pane-marmellata": pane_marmellata, "borraccia": borraccia, **{"cartella-" + k: (lambda k=k: cartella(k)) for k in COLORI_CARTELLA},
    "gessi": gessi, "campana": campana, "disegni-gesso": disegni,
    **{"cortile-%s-fondale" % n: f for n, f in FONDALI.items()}, **{"cortile-%s-terreno" % n: f for n, f in TERRENI.items()},
}
# modelli con le pose (shape key): nome -> (funzione della posa, elenco delle pose)
CON_POSE = {
    "bettolina": (bettolina, POSE_BETTOLINA), "paletto": (paletto, ["dritto", "storto"]),
    **{n: (f, POSE_ANIMALI[n]) for n, f in ANIMALI.items()},
    "finestra-mamma": (finestra, ["chiama", "mestolo"]),
    "spruzzo": ((lambda p: spruzzo(int(p[-1]))), ["fase_1", "fase_2", "fase_3"]),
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
    sc.cycles.transparent_max_bounces = 24
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2 if PROVA else 4
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    return sc


def svuota_scena():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for gruppo in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras):
        for x in list(gruppo):
            gruppo.remove(x)
    return bpy.context.scene


def mondo(sc, colore, forza):
    w = bpy.data.worlds.new("mondo")
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lineare(colore)
    bg.inputs["Strength"].default_value = forza
    sc.world = w


def oggetto(me, M=I4, nome=None):
    ob = bpy.data.objects.new(nome or me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = M
    return ob


def metti(c, x=0, y=0, z=0, rz=0, k=1.0, M=I4):
    """Mette in scena un Costruttore."""
    return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k) @ M)


def luce(nome, forza, colore="#FFFFFF", direzione=(0, 0, -1), ang=5):
    ld = bpy.data.lights.new(nome, "SUN")
    ld.energy, ld.color, ld.angle = forza, lineare(colore)[:3], rad(ang)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(sc, pos, guarda, orto=None, gradi_y=30):
    cd = bpy.data.cameras.new("camera")
    if orto:
        cd.type, cd.ortho_scale = "ORTHO", orto
    else:
        cd.sensor_fit = "VERTICAL"
        cd.angle_y = rad(gradi_y)
    cd.clip_start, cd.clip_end = 0.1, 200
    ob = bpy.data.objects.new("camera", cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(guarda) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    return ob


def rendi(sc, percorso, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = (100 if "--grande" in sys.argv else 60) if PROVA else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso, flush=True)


def braccio_verso(sc_M, mano):
    """Matrice del braccio con la spalla di Bettolina in sc_M @ SPALLA e il pugno verso «mano»."""
    sp = sc_M @ SPALLA
    d = Vector(mano) - sp
    return T(sp) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali, su ripiani
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#F2F0F6", 0.52)
    # ripiani: ogni fila sta su un gradino più alto e più indietro
    righe = [0.0, 0.90, 1.70, 2.76, 4.36, 5.76, 7.22]       # altezza della base di ogni fila
    fondo = [0.0, 1.0, 2.1, 3.4, 4.7, 5.8, 7.4]
    g = Costruttore()
    for z, y in zip(righe, fondo):
        g.aggiungi(*scatola(40, 6.0, 12), materiale("vetrina", "#DEDAE8", rough=1.0), M=T((0, y - 0.62 + 3.0, z - 6)), contorno=False)
    g.aggiungi(*scatola(40, 0.1, 40), materiale("vetrina", "#DEDAE8", rough=1.0), M=T((0, 10.2, 10)), contorno=False)
    oggetto(g.mesh("ripiani"))

    def fila(i, cose, x0=-5.0, x1=5.0):
        """cose = [(costruttore, larghezza, giro, scala, inclinazione)], distribuite da x0 a x1."""
        spazio = (x1 - x0 - sum(q[1] for q in cose)) / max(1, len(cose) - 1)
        x = x0
        for c, w, rz, k, inc in cose:
            M = T((x + w / 2, fondo[i], righe[i])) @ Rx(inc) @ Rz(rz) @ Sc(k)
            if inc:                               # gli oggetti piatti si mostrano inclinati verso la camera
                z = min((M @ Vector(p)).z for p in c.v)
                M = T((0, 0, righe[i] + 0.02 - z)) @ M
            oggetto(c.mesh("m"), M)
            x += w + spazio

    # 6. i quattro cortili, come plastici
    for i, n in enumerate(FONDALI):
        k = 0.190
        x = -3.93 + 2.62 * i
        t = TERRENI[n]()
        t.v = [(max(-6, min(6, p[0])), max(-4.4, p[1]), p[2]) for p in t.v]
        f = FONDALI[n]()
        f.v = [(max(-6, min(6, p[0])), min(1.3, p[1]) if n == "casa" else p[1], min(p[2], 7.1 if n in ("spiaggia", "tetto") else 8.2)) for p in f.v]
        B = Rx(24) @ Sc(k)
        B = T((x, fondo[6] + 0.45, righe[6] + 0.02 - min((B @ Vector(p)).z for p in t.v))) @ B
        oggetto(t.mesh("t"), B)
        oggetto(f.mesh("f"), B @ T((0, DIETRO, 0)))
    # 5. Bettolina, braccio, paletto, finestra
    cose = []
    for p, rz in zip(POSE_BETTOLINA, (42, 25, 25, 12)):
        b = bettolina(p)
        b.trasforma(Rz(rz))
        if p != "annodata":
            a = {"attenta": (0.45, -0.22, 0.78), "esulta": (-0.50, -0.25, 1.20), "bocca_coperta": (0.30, -0.30, 0.50)}[p]
            b.unisci(braccio(), braccio_verso(Rz(rz), a))
        cose.append((b, 0.85, 0, 1.0, 0))
    br = braccio().trasforma(Ry(-28))
    br.appoggia()
    cose += [(br, 0.35, 0, 1.0, 0), (paletto("dritto"), 0.5, -14, 1.0, 0), (paletto("storto"), 0.6, -14, 1.0, 0)]
    for p in ("chiama", "mestolo"):
        w = finestra(p).trasforma(T((0, 0, 0.13)))
        cose.append((w, 1.78, 0, 0.78, 0))
    fila(5, cose, -5.05, 5.05)
    # 4-3-2. i saltatori
    def animale(n, larghezze, rz):
        return [(ANIMALI[n](p), l, rz if p != "gambe_aria" else rz * 0.5, 1.0, 0) for p, l in zip(POSE_ANIMALI[n], larghezze)]
    fila(4, animale("capra", (0.80, 0.80, 0.85, 0.80), 38) + animale("rana", (0.75, 0.80, 0.85, 0.80), 16), -5.05, 5.05)
    fila(3, animale("ippopotamo", (1.40, 1.55, 1.70, 1.50), 20) + animale("tartaruga", (0.80, 0.85, 0.85, 0.80), 24), -5.10, 5.10)
    fila(2, animale("coniglio", (0.60, 0.65, 0.75, 0.70, 0.55), 18) + animale("papera", (0.55, 0.55, 0.75, 0.65, 0.65), 28), -5.0, 5.0)
    # 1. corde, merendine, segnali in piedi
    fila(1, [(testa_corda(t), 0.40, 0, 1.0, 0) for t in TESTE] + [(pane_marmellata(), 0.45, 14, 1.25, 0), (borraccia(), 0.3, 0, 1.25, 0)]
         + [(cartella(k), 0.55, 16, 1.15, 0) for k in COLORI_CARTELLA] + [(gessi(), 0.4, 0, 1.6, 32), (stelline(), 0.65, 0, 1.0, 0), (polvere(), 0.7, 0, 1.0, 0)], -4.95, 4.95)
    # 0. segni a terra, inclinati; quelli di gesso su una lastra d'asfalto perché si leggano
    def su_asfalto(c, sx, sy, cx=0.0, cy=0.0, M=I4):
        c.aggiungi(*piastra([(cx - sx, cy - sy), (cx + sx, cy - sy), (cx + sx, cy + sy), (cx - sx, cy + sy)], -0.05, -0.012), mat("asfalto", 0.8), M=M, contorno=False)
        return c
    fila(0, [(spruzzo(i), 0.55 + 0.15 * i, 0, 0.95, 0) for i in (1, 2, 3)]
         + [(ombra(), 0.62, 0, 0.58, 58), (ombra(True), 0.80, 0, 0.58, 58), (pozzanghera(), 1.05, 0, 0.72, 58), (su_asfalto(campana(0.125), 0.165, 0.405, 0, 0.365), 0.36, 0, 1.0, 58),
            (su_asfalto(disegni(), 0.97, 0.36, -0.03, 0.0), 1.36, 0, 0.70, 58), (su_asfalto(fetta_di_terra(), 2.0, 0.42), 1.28, 0, 0.32, 58),
            (su_asfalto(segno_pollice(), 1.25, 1.25, M=T((0, 0.02, 1.16)) @ Rx(90)), 0.92, 0, 0.37, 0)], -5.0, 5.0)
    luce("principale", 2.3, "#FFF4E6", direzione=(0.45, 0.80, -0.95), ang=8)
    luce("riempimento", 0.55, "#DDE3FF", direzione=(-0.8, 0.7, -0.3), ang=30)
    a = 9
    C = Vector((0, 0, 5.18))
    camera(sc, C + Vector((0, -math.cos(rad(a)), math.sin(rad(a)))) * 40, C, orto=10.95)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Tutti in aria nello stesso istante e la corda che striscia sotto le zampe, dentro la fetta di
    terra; in basso il segno del pollice con la perla sul giallo; la mamma aspetta alla finestra."""
    sc = svuota_scena()
    mondo(sc, "#CDD5FA", 0.85)
    metti(terreno_casa())
    metti(fondale_casa(), y=DIETRO)
    metti(finestra("chiama"), -1.02, DIETRO - 0.02, 3.62, k=1.0)
    # i due capi della corda
    MB = T((-2.24, 0.05, 0)) @ Rz(48)
    A, B = Vector((-1.90, -0.12, 0.74)), Vector((1.93, 0, ALTO_GANCIO))
    oggetto(bettolina("attenta").mesh("bettolina"), MB)
    oggetto(braccio().mesh("braccio"), braccio_verso(MB, A))
    metti(paletto(), 2.09, 0, 0, rz=-14)
    # i saltatori in aria, ognuno sopra la sua ombra
    for n, x, y, z, rz in (("rana", -1.36, 0.0, 0.66, 16), ("papera", -0.72, -0.05, 0.50, 26), ("ippopotamo", 0.30, 0.05, 0.40, 10), ("coniglio", 1.38, 0.0, 0.60, -14)):
        metti(ANIMALI[n]("in_aria"), x, y, z, rz)
        d = {"rana": 0.62, "papera": 0.46, "ippopotamo": 1.05, "coniglio": 0.50}[n]
        metti(ombra(n == "rana"), x, y, 0.020 + 0.002 * abs(x), k=d)
    # la corda striscia nella fetta di terra, con la scia di dove è passata
    oggetto(corda(A, B, RAGGIO_CORDA, 4, r=0.036, scia=-46).mesh("corda"))
    metti(spruzzo(2), 1.42, -1.20, 0.01, k=0.75)
    # contorno: merendine, cartelle, campana, gessi
    metti(cartella("turchese"), -2.15, 1.55, rz=14, k=1.15)
    metti(cartella("viola"), -1.62, 1.72, rz=-10, k=1.15)
    metti(borraccia(), -2.12, -1.28, k=1.15)
    metti(pane_marmellata(), -1.70, -1.36, rz=14, k=1.15)
    metti(campana(0.33), 1.46, -4.30, 0.012, rz=-3)
    metti(gessi(), 1.62, -2.18, 0.01, k=1.4)
    luce("sole", 2.9, "#FFF1DC", direzione=(0.30, 0.62, -1.0), ang=6)
    luce("riempimento", 1.0, "#FFF0F2", direzione=(-0.35, 1.0, -0.25), ang=30)
    cam = camera(sc, (-0.03, -12.2, 5.9), (-0.03, 0, 0.50), gradi_y=39)
    # il segno del pollice è dell'interfaccia: sta sul piano della camera, nella metà bassa
    bpy.context.view_layer.update()
    k = 0.40
    ob = oggetto(segno_pollice().mesh("pollice"), cam.matrix_world @ T((0, -1.05, -6.0)) @ Rx(-90) @ Sc(k) @ T((0, 0, -1.16)))
    ob.visible_shadow = False
    ob.visible_glossy = False
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def con_shape_key(nome, base, pose):
    """Oggetto con le pose come shape key (stessa topologia della posa di base)."""
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v) and cp.f == base.f and cp.m == base.m, (nome, np)
            k = ob.shape_key_add(name=np, from_mix=False)
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta(nome):
    """Esporta la scena in <nome>.glb e restituisce i triangoli (contorno compreso)."""
    bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True, export_yup=True,
                              export_animations=False, export_morph=True, export_materials="EXPORT")
    return sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)


def esporta_tutto():
    rep = {}
    for nome, f in PEZZI.items():
        svuota_scena()
        con_shape_key(nome, f(), None)
        rep[nome] = esporta(nome)
    for nome, (f, pose) in CON_POSE.items():
        svuota_scena()
        tutte = {p: f(p) for p in pose}
        con_shape_key(nome, tutte[pose[0]], {p: tutte[p] for p in pose[1:]})
        rep[nome] = esporta(nome)
    print("TRIANGOLI:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000}, flush=True)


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
