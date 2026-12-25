"""
Biscotti col Bungee - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci (2 thread)
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb            # un passo solo
    python costruisci.py --prova --guarda "savoiardo:tuffo,nonno,tazza-te"   # provino.png coi soli modelli nominati
                                        # (con --grande il provino è a piena risoluzione)

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di lato: +X è la destra dello schermo, +Z l'alto, la camera sta verso -Y e i personaggi
guardano verso di lei. 1 unità = l'altezza di un biscotto. Origine alla base, al centro della pianta.

Per il passo degli sprite:
    BISCOTTI[nome](posa)          -> Costruttore, pose in POSE_BISCOTTI   attacco(nome, posa) -> nodo dell'elastico
    cintura(nome, posa)           -> quota della cintura (il segno dell'inzuppo perfetto)
    CLIENTI[nome](posa)           -> pose in POSE_CLIENTI                 bocca(nome) -> dove mira il biscotto
    medardo(posa)                 -> pose in POSE_MEDARDO
    tazza(nome, parte)            -> parte: "dietro", "liquido", "davanti"; TAZZE[nome] ha livello e misure
    panna(altezza), schizzo(fase), PEZZI[nome](), FONDALI[nome]()
Le tazze sono aperte sul piano y = 0: dietro c'è il guscio in sezione col liquido, davanti una parete
trasparente a parte. Il biscotto si immerge a y = 0 e resta visibile.

Le pose hanno la stessa topologia, così nei .glb diventano shape key (morph target).
Stile: facce piatte, palette «Bar delle sette», contorno scuro sottile (Solidify a normali invertite).
Il rosso segna l'imbracatura e la cintura; il bianco pieno resta libero per le crepe, che disegna il gioco.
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


def _opzione(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else None


PROVA = "--prova" in sys.argv
SOLO_RENDER = "--solo-render" in sys.argv
SOLO = _opzione("--solo")
GUARDA = _opzione("--guarda")
USCITA = _opzione("--uscita") or QUI
CAMPIONI = 20 if PROVA else 56
SPESS = 0.012          # spessore del contorno scuro
rad = math.radians

# Palette «Bar delle sette»
COL = {
    "espresso": "#2A1712", "noce": "#4A2A1C", "cioccolata": "#6B3A24", "caramello": "#B87333",
    "biscotto": "#E8B873", "crema": "#FBEFD9", "marmo": "#E6D3B8", "ottone": "#D8A24A",
    "ambra": "#FFC46B", "bordeaux": "#7A2233", "bottiglia": "#3F5B4C", "rosso": "#C8323C",
    # biscotti
    "savoiardo": "#F0C987", "frollino": "#D99A54", "cantuccio": "#B87333", "mandorla": "#F5E3C3",
    "wafer_chiaro": "#E8B873", "wafer_scuro": "#5A2E1C", "zenzero": "#A65E2E", "occhio": "#E9BE80",
    "frollino_scuro": "#B4743A", "savoiardo_scuro": "#D9A862", "buccia": "#8A4E24",
    # tazze, gente, bar
    "salvia": "#7E9B76", "salvia_scura": "#5F7B5A", "acciaio": "#C9C3BA", "blu": "#34435E", "blu_scuro": "#232E44",
    "rossi": "#B5522B", "caffellatte": "#CBA078", "te": "#C4702A", "latte": "#F6EAD6", "densa": "#4E2417",
    "ombra": "#2A1712", "rosa": "#D9776A", "pelle_a": "#EFBE9A", "pelle_b": "#8C5A3C", "pelle_c": "#F2C6A2",
    "pelle_d": "#DDA27C", "grigio": "#B9ADA0", "pelliccia": "#D9BE98", "senape": "#D59A35",
    "noce_chiaro": "#6A402A", "marmo_scuro": "#C9AF8E", "bordeaux_scuro": "#591826", "neve": "#AEBBCB",
    "notte": "#27344A", "muro_bar": "#3E241A", "muro_te": "#33483D", "tronco": "#533220", "tronco_2": "#48291A",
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


def materiale(nome, colore, rough=0.65, metal=0.0, emis=0.0, alfa=1.0):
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
METALLI = {"ottone": (0.32, 0.55), "acciaio": (0.28, 0.6)}
NULLO = Matrix.Diagonal((0.0005, 0.0005, 0.0005, 1.0))     # per nascondere un pezzo senza cambiare topologia


def mat(nome, rough=0.62):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = METALLI.get(nome, (rough, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def lucido(nome, rough=0.22):
    return materiale(nome + "_lucido", nome, rough=rough)


def acceso(nome, forza=2.5):
    return materiale(nome + "_acceso", nome, emis=forza)


def vetro(nome="crema", alfa=0.16):
    return materiale("vetro_%s_%d" % (nome, round(alfa * 100)), nome, rough=0.08, alfa=alfa)


_BLOCCHI = [0]


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo smussato, centrato nell'origine. Ognuno è un filo più piccolo del precedente:
    due facce esattamente sullo stesso piano in Cycles verrebbero nere."""
    _BLOCCHI[0] = (_BLOCCHI[0] + 1) % 11
    d = 0.0004 * _BLOCCHI[0]
    sx, sy, sz = sx - d, sy - d, sz - d
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    return da_bm(bm)


def raddrizza(v, f):
    """Rimette le normali verso l'esterno."""
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in v]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    return da_bm(bm)


def cerchio(r, n, cx=0.0, cz=0.0, rz=None, sfasa=0.0):
    rz = r if rz is None else rz
    return [(cx + r * math.cos(2 * math.pi * (i + sfasa) / n), cz + rz * math.sin(2 * math.pi * (i + sfasa) / n)) for i in range(n)]


def curva(punti, k=3, chiusa=True):
    """Catmull-Rom per i punti di controllo: k segmenti per tratto."""
    n, out = len(punti), []
    P = [Vector(p) for p in punti]
    for i in range(n if chiusa else n - 1):
        a, b, c, d = ((P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]) if chiusa else
                      (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]))
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not chiusa:
        out.append(tuple(P[-1]))
    return out


def sposta(poli, d):
    """Poligono antiorario allargato di d (o ristretto, se negativo)."""
    n, out = len(poli), []
    for i in range(n):
        a, b, q = Vector(poli[i - 1]), Vector(poli[i]), Vector(poli[(i + 1) % n])
        u, w = (b - a).normalized(), (q - b).normalized()
        nu, nw = Vector((u.y, -u.x)), Vector((w.y, -w.x))
        m = nu + nw
        m = m.normalized() if m.length > 1e-6 else nu
        out.append(tuple(b + m * (d / max(m.dot(nu), 0.5))))
    return out


def anelli_chiusi(anelli, tappi=(False, False)):
    """Pelle fra anelli di punti 3D con lo stesso numero di punti."""
    n = len(anelli[0])
    v = [tuple(p) for a in anelli for p in a]
    f = []
    for j in range(len(anelli) - 1):
        for i in range(n):
            k = (i + 1) % n
            f.append([j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k])
    if tappi[0]:
        f.append(list(range(n)))
    if tappi[1]:
        f.append([(len(anelli) - 1) * n + i for i in reversed(range(n))])
    return v, f


def antiorario(p):
    """La stessa sagoma, girata in senso antiorario se serve."""
    a = sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(p, p[1:] + p[:1]))
    return p if a > 0 else p[::-1]


def pane(cont, spess, smusso=0.04, y=0.0):
    """Sagoma (x, z) vista dalla camera, estrusa in y con gli spigoli smussati."""
    cont = antiorario(cont)
    dentro, s = sposta(cont, -smusso * 0.9), spess / 2
    an = [[(x, y - s, z) for x, z in dentro], [(x, y - s + smusso, z) for x, z in cont],
          [(x, y + s - smusso, z) for x, z in cont], [(x, y + s, z) for x, z in dentro]]
    return anelli_chiusi(an, (True, True))


def figura(cont, y, sp=0.012):
    """Decalcomania sottile rivolta verso la camera."""
    cont = antiorario(cont)
    return anelli_chiusi([[(x, y - sp, z) for x, z in cont], [(x, y, z) for x, z in cont]], (True, False))


def ciambella(R, r, seg=12, lati=5):
    """Toro con l'asse lungo y (occhialini, manici, anelli)."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(lati):
            b = 2 * math.pi * k / lati
            q = R + r * math.cos(b)
            v.append((q * math.cos(a), r * math.sin(b), q * math.sin(a)))
    for i in range(seg):
        for k in range(lati):
            j, l = (i + 1) % seg, (k + 1) % lati
            f.append([i * lati + k, i * lati + l, j * lati + l, j * lati + k])
    return v, f


def estremi(cont, z):
    """Ascisse sinistra e destra della sagoma alla quota z, attorno a x = 0."""
    xs = []
    for (x0, z0), (x1, z1) in zip(cont, cont[1:] + cont[:1]):
        if (z0 > z) != (z1 > z):
            xs.append(x0 + (x1 - x0) * (z - z0) / (z1 - z0))
    return max(x for x in xs if x < 0), min(x for x in xs if x > 0)


def fascia(cont, spess, z0, z1, sporge=0.018):
    """Nastro che gira attorno al biscotto fra le quote z0 e z1."""
    def giro(z, s):
        a, b = estremi(cont, z)
        a, b, d, k = a - s, b + s, spess / 2 + s, 0.05
        return [(a + k, -d, z), (b - k, -d, z), (b, -d + k, z), (b, d - k, z), (b - k, d, z), (a + k, d, z), (a, d - k, z), (a, -d + k, z)]
    v, f = anelli_chiusi([giro(z0, -0.02), giro(z0, sporge), giro(z1, sporge), giro(z1, -0.02)])
    return v, [list(reversed(x)) for x in f]


def mezzo_tornio(sezione, a0=0.0, a1=180.0, seg=10):
    """Solido di rotazione parziale: sezione = poligono chiuso [(r, z)]; i due tagli sono chiusi."""
    n, v, f = len(sezione), [], []
    for j in range(seg + 1):
        a = rad(a0 + (a1 - a0) * j / seg)
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in sezione]
    for j in range(seg):
        for i in range(n):
            k = (i + 1) % n
            if sezione[i][0] < 1e-6 and sezione[k][0] < 1e-6:
                continue
            f.append([j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i])
    f += [list(range(n)), [seg * n + i for i in reversed(range(n))]]
    bm = bmesh.new()
    vv = [bm.verts.new(p) for p in v]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    return da_bm(bm)


def cuore(k=1.0, n=16):
    p = []
    for i in range(n):
        t = 2 * math.pi * i / n
        p.append((k * 0.0625 * 16 * math.sin(t) ** 3, k * 0.0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    return p[::-1]


def macchia(poli, sup, sp=0.016):
    """Decalcomania che segue una superficie: sup(x, z) -> y. Ventaglio con un anello intermedio."""
    n, poli = len(poli), antiorario(poli)
    cx, cz = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    v = []
    for k, d in ((1.0, -0.004), (1.0, sp), (0.5, sp)):
        for x, z in poli:
            X, Z = cx + (x - cx) * k, cz + (z - cz) * k
            v.append((X, sup(X, Z) - d, Z))
    v.append((cx, sup(cx, cz) - sp, cz))
    f = []
    for i in range(n):
        q = (i + 1) % n
        f += [[n + i, i, q, n + q], [n + i, n + q, 2 * n + q, 2 * n + i], [2 * n + i, 2 * n + q, 3 * n]]
    return v, f


def bocca_poli(largo, curva_, apre, n=7):
    """Contorno della bocca (x, z), antiorario: curva_ > 0 sorride, apre = apertura al centro."""
    giu, su = [], []
    for i in range(n):
        s = -1 + 2 * i / (n - 1)
        base = curva_ * (s * s - 0.5)
        g = math.sqrt(max(1 - s * s, 0.0))
        t = 0.004 + 0.009 * g
        giu.append((s * largo, base - t - apre * g))
        su.append((s * largo, base + t + apre * 0.25 * g))
    return giu + su[::-1]


# ---------------------------------------------------------------------------
# Biscotti temerari
# ---------------------------------------------------------------------------
POSE_BISCOTTI = ["pronto", "tuffo", "felice", "molle"]
H_CINTURA = 0.085      # altezza del nastro della cintura
R_FILO = 0.024         # braccia e gambe


def _sagoma(nome):
    if nome == "savoiardo":
        return curva([(0.02, 0.0), (0.17, 0.03), (0.245, 0.13), (0.225, 0.25), (0.195, 0.37), (0.215, 0.50), (0.255, 0.64), (0.20, 0.77), (0.03, 0.825),
                      (-0.15, 0.795), (-0.25, 0.68), (-0.225, 0.52), (-0.19, 0.39), (-0.235, 0.24), (-0.24, 0.10), (-0.14, 0.02)], 2)
    if nome == "frollino":
        n = 14                                               # orlo a festoni tondi
        def r(a):
            return 0.338 + 0.044 * math.sqrt(abs(math.cos(n * a / 2)))
        return [(r(a) * math.sin(a), 0.38 - r(a) * math.cos(a)) for a in (2 * math.pi * i / (n * 4) for i in range(n * 4))]
    if nome == "cantuccio":
        return curva([(-0.06, 0.0), (0.12, 0.02), (0.215, 0.14), (0.24, 0.36), (0.27, 0.58), (0.20, 0.72), (0.04, 0.735),
                      (-0.14, 0.66), (-0.25, 0.48), (-0.27, 0.28), (-0.20, 0.07)], 2)
    if nome == "wafer":
        return [(-0.25, 0.0), (0.25, 0.0), (0.25, 0.70), (-0.25, 0.70)]
    if nome == "zenzero":
        meta = [(0.0, 0.055), (0.07, 0.0), (0.17, 0.01), (0.215, 0.09), (0.19, 0.20), (0.20, 0.285), (0.33, 0.27), (0.395, 0.345),
                (0.34, 0.43), (0.19, 0.435), (0.26, 0.51), (0.29, 0.63), (0.23, 0.77), (0.10, 0.845)]
        return curva(meta + [(0.0, 0.865)] + [(-x, z) for x, z in meta[:0:-1]], 2)
    if nome == "occhio-di-bue":
        return cerchio(0.375, 24, 0, 0.375, sfasa=-6)
    raise KeyError(nome)


# spessore, quota del centro della cintura, quota della bocca, spalle
DATI = {
    "savoiardo": dict(sp=0.27, cint=0.29, bocca=0.445, spalla=0.42),
    "frollino": dict(sp=0.22, cint=0.225, bocca=0.345, spalla=0.36),
    "cantuccio": dict(sp=0.25, cint=0.215, bocca=0.36, spalla=0.36),
    "wafer": dict(sp=0.30, cint=0.21, bocca=0.345, spalla=0.35),
    "zenzero": dict(sp=0.18, cint=0.205, bocca=0.485, spalla=0.35),
    "occhio-di-bue": dict(sp=0.26, cint=0.155, bocca=0.365, spalla=0.37),
}


def _corpo(c, nome):
    """Il biscotto senza faccia né arti, con la base a z = 0."""
    cont, sp = _sagoma(nome), DATI[nome]["sp"]
    y = -sp / 2
    caso = random.Random(7)
    if nome == "savoiardo":
        c.aggiungi(*pane(cont, sp, 0.075), mat("savoiardo"))
        for x0, z0, x1, z1 in ((-0.13, 0.13, -0.02, 0.18), (0.03, 0.07, 0.15, 0.12), (-0.15, 0.40, -0.09, 0.44), (0.09, 0.37, 0.15, 0.41), (-0.08, 0.755, 0.03, 0.775)):
            c.aggiungi(*tubo([(x0, y + 0.002, z0), ((x0 + x1) / 2, y - 0.004, (z0 + z1) / 2 + 0.012), (x1, y + 0.002, z1)], [0.004, 0.011, 0.004], 5), mat("savoiardo_scuro"), contorno=False)
        for i in range(30):                                  # granelli di zucchero, lontani dalla faccia
            z = caso.choice([caso.uniform(0.05, 0.22), caso.uniform(0.71, 0.77), caso.uniform(0.35, 0.55)])
            a, b = estremi(cont, z)
            x = caso.uniform(a + 0.07, b - 0.07) if z < 0.24 or z > 0.7 else caso.choice([a + 0.055, b - 0.055])
            k = caso.uniform(0.016, 0.025)
            c.aggiungi(*ico(1, k), mat("crema"), M=T((x, y + (0.012 if z < 0.24 or z > 0.7 else 0.03), z)), contorno=False)
    elif nome == "frollino":
        c.aggiungi(*pane(cont, sp, 0.05), mat("frollino"))
        c.aggiungi(*figura(cerchio(0.295, 28, 0, 0.38), y, 0.012), mat("biscotto"), contorno=False)
        for a in list(range(200, 341, 20)) + [20, 45, 70, 90, 110, 135, 160]:
            p = (0.255 * math.cos(rad(a)), 0.38 + 0.255 * math.sin(rad(a)))
            c.aggiungi(*figura(cerchio(0.016, 6, *p), y - 0.012, 0.004), mat("frollino_scuro"), contorno=False)
    elif nome == "cantuccio":
        c.aggiungi(*pane(cont, sp, 0.045), mat("cantuccio"))
        c.aggiungi(*figura(sposta(cont, -0.055), y, 0.010), materiale("mollica", "#CC8A48"), contorno=False)
        for x, z, g, k in ((-0.13, 0.09, 30, 1.0), (0.10, 0.095, -35, 1.05), (0.195, 0.385, 70, 0.9), (-0.205, 0.36, 100, 0.9),
                           (0.125, 0.665, 15, 0.95), (-0.015, 0.10, 80, 0.6)):
            v, f = pane([(px * 0.060 * k, pz * 0.036 * k) for px, pz in curva([(1.15, 0), (0.3, 0.95), (-0.8, 0.75), (-1, 0), (-0.8, -0.75), (0.3, -0.95)], 1)], 0.05, 0.012)
            c.aggiungi(v, f, mat("mandorla"), M=T((x, y - 0.005, z)) @ Ry(-g), contorno=False)
            c.aggiungi(*figura([(px * 0.030 * k, pz * 0.006) for px, pz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0), mat("buccia"),
                       M=T((x, y - 0.026, z)) @ Ry(-g), contorno=False)
    elif nome == "wafer":
        x = -0.25                                            # cinque strati affiancati: si vedono sopra e sotto la cintura
        for i in range(5):
            chiaro = i % 2 == 0
            w = 0.112 if chiaro else 0.082
            z0, z1 = (0.0, 0.70) if chiaro else (0.022, 0.678)
            lati = [(x + w - 0.002, z0 + (z1 - z0) * k / 6) for k in range(7)]
            r = [(x + 0.002, z0)] + lati + [(x + 0.002, z1 - (z1 - z0) * k / 6) for k in range(6)]
            c.aggiungi(*pane(r, sp if chiaro else sp - 0.05, 0.014), mat("wafer_chiaro" if chiaro else "wafer_scuro"))
            if chiaro:                                       # quadretti della cialda
                for k in range(8):
                    z = 0.045 + 0.087 * k
                    c.aggiungi(*figura([(x + 0.02, z - 0.007), (x + w - 0.02, z - 0.007), (x + w - 0.02, z + 0.007), (x + 0.02, z + 0.007)], y, 0.006),
                               mat("frollino_scuro"), contorno=False)
            x += w
    elif nome == "zenzero":
        c.aggiungi(*pane(cont, sp, 0.045), mat("zenzero"))
        for z in (0.40, 0.315):                              # bottoni di glassa
            c.aggiungi(*sfera(8, 4, 0.030), mat("crema"), M=T((0, y, z)) @ Rx(90) @ Sc(1, 1, 0.6), contorno=False)
        for s in (-1, 1):                                    # glassa a zig zag su polsi e caviglie
            pz = [(s * 0.315, y - 0.004, 0.30 + 0.03 * k) for k in range(5)]
            c.aggiungi(*tubo([(p[0] + s * 0.018 * (-1) ** k, p[1], p[2]) for k, p in enumerate(pz)], 0.011, 5), mat("crema"), contorno=False)
            c.aggiungi(*tubo([(s * (0.065 + 0.028 * k), y - 0.004, 0.075 + 0.016 * (-1) ** k) for k in range(5)], 0.011, 5), mat("crema"), contorno=False)
        c.aggiungi(*tubo([(-0.11 + 0.036 * k, y - 0.002, 0.800 + 0.016 * (-1) ** k - 0.9 * (-0.11 + 0.036 * k) ** 2) for k in range(7)], 0.012, 5), mat("crema"), contorno=False)
    elif nome == "occhio-di-bue":
        zc = 0.375
        c.aggiungi(*pane(cont, sp / 2 - 0.012, 0.035, y=sp / 4 + 0.006), mat("occhio"))
        c.aggiungi(*pane(cerchio(0.35, 24, 0, zc, sfasa=-6), 0.05, 0.01), lucido("rosso"))
        # disco davanti con il buco: corona smussata, marmellata sul fondo
        def giro(r, yy):
            return [(x, yy, z) for x, z in cerchio(r, 24, 0, zc, sfasa=-6)]
        y1, y0 = -0.018, y
        an = [giro(0.195, y1), giro(0.195, y0 + 0.02), giro(0.215, y0), giro(0.345, y0), giro(0.375, y0 + 0.035), giro(0.375, y1 - 0.03), giro(0.345, y1)]
        c.aggiungi(*anelli_chiusi(an + [an[0]]), mat("occhio"))
        c.aggiungi(*sfera(16, 6, 0.196), lucido("rosso"), M=T((0, y + 0.055, zc)) @ Rx(90) @ Sc(1, 1, 0.24), contorno=False)
        for a in (12, 35, 145, 168, 200, 340, 222, 318):     # zucchero a velo
            c.aggiungi(*figura(cerchio(0.016, 6, 0.29 * math.cos(rad(a)), zc + 0.29 * math.sin(rad(a))), y, 0.005), mat("crema"), contorno=False)
    return cont


# espressioni: occhi felici, palpebre calate, bocca (larghezza, curva, apertura)
FACCE = {
    "pronto": dict(felice=0, palp=0.0, bocca=(0.060, 0.030, 0.0)),
    "tuffo": dict(felice=0, palp=0.0, bocca=(0.066, 0.012, 0.070)),
    "felice": dict(felice=1, palp=0.0, bocca=(0.082, 0.034, 0.060)),
    "molle": dict(felice=0, palp=0.52, bocca=(0.058, -0.038, 0.0)),
}


# occhi: distanza dal centro e quota; quota degli occhialini alzati sulla fronte
OCCHI = {"savoiardo": (0.100, 0.578, 0.726), "frollino": (0.120, 0.488, 0.644), "cantuccio": (0.110, 0.488, 0.632),
         "wafer": (0.194, 0.474, 0.612), "zenzero": (0.110, 0.630, 0.768), "occhio-di-bue": (0.166, 0.580, 0.700)}
RX_OCCHIO, RZ_OCCHIO = 0.041, 0.060


def _ovale(rx, rz, n=12, a0=0.0, a1=360.0):
    m = n if a1 - a0 >= 360 else n + 1
    return [(rx * math.cos(rad(a0 + (a1 - a0) * i / n)), rz * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(m)]


def _faccia(c, nome, posa):
    """Faccia da biscotto: occhi a goccia di cioccolato, guance e bocca. Gli occhialini da aviatore stanno
    alzati sulla fronte, così la faccia resta un biscotto e non una maschera."""
    d, e = DATI[nome], dict(FACCE[posa])
    dx, zo, zf = OCCHI[nome]
    y = -d["sp"] / 2 - 0.012
    paura = nome == "zenzero"                                 # occhi spalancati, pupille a spillo
    if paura and posa in ("pronto", "tuffo"):
        e.update(bocca=(0.052, -0.022, 0.026) if posa == "pronto" else (0.062, 0.0, 0.078))
    cont = _sagoma(nome)
    # occhialini alzati: cinturino, due lenti verdi cerchiate d'ottone, ponticello
    c.aggiungi(*fascia(cont, d["sp"], zf - 0.022, zf + 0.022, 0.012), mat("noce"), contorno=False)
    R = 0.056
    for s in (-1, 1):
        O = T((s * 0.069, y - 0.004, zf))
        c.aggiungi(*pane(cerchio(R, 12), 0.05, 0.01), mat("noce"), M=O, contorno=False)
        c.aggiungi(*ciambella(R, 0.016, 12, 5), mat("ottone"), M=O @ T((0, -0.028, 0)))
        c.aggiungi(*figura(cerchio(R * 0.92, 12), -0.026, 0.004), lucido("bottiglia"), M=O, contorno=False)
        c.aggiungi(*tubo([(-0.026, -0.032, 0.004), (-0.014, -0.032, 0.024), (0.006, -0.032, 0.030)], [0.004, 0.008, 0.004], 4), mat("crema"), M=O, contorno=False)
    c.aggiungi(*blocco(0.036, 0.03, 0.020, 0.005), mat("ottone"), M=T((0, y - 0.032, zf)), contorno=False)
    # occhi: ogni forma c'è sempre, quella che non serve si annulla (la topologia non cambia fra le pose)
    si = lambda cond: Matrix.Identity(4) if cond else NULLO
    tipo = "felice" if e["felice"] else "molle" if e["palp"] else "aperto"
    k = 1.0 if posa != "tuffo" else 1.12
    for s in (-1, 1):
        O = T((s * dx, y, zo))
        if paura:
            c.aggiungi(*figura(_ovale(0.080, 0.092), 0.002, 0.006), mat("espresso"), M=O @ si(tipo == "aperto"), contorno=False)
            c.aggiungi(*figura(_ovale(0.070, 0.082), -0.006, 0.004), mat("crema"), M=O @ si(tipo == "aperto"), contorno=False)
            c.aggiungi(*figura(_ovale(0.024, 0.030), -0.011, 0.004), mat("espresso"), M=O @ T((-s * 0.010, 0, -0.012 if posa == "pronto" else 0.014)) @ si(tipo == "aperto"), contorno=False)
        else:
            c.aggiungi(*figura(_ovale(RX_OCCHIO * k, RZ_OCCHIO * k), 0.002, 0.012), mat("espresso"), M=O @ si(tipo == "aperto"), contorno=False)
            c.aggiungi(*figura(_ovale(0.014, 0.019, 8), -0.012, 0.004), mat("crema"), M=O @ T((-0.012, 0, 0.024)) @ si(tipo == "aperto"), contorno=False)
        m = mat("espresso" if not paura else "crema")
        # felice: archetto all'insù; molle: palpebra calata, metà occhio e una riga pesante
        c.aggiungi(*tubo([(x, -0.006, z - 0.022) for x, z in _ovale(0.050, 0.052, 6, 175, 5)], 0.014, 5), m, M=O @ si(tipo == "felice"), contorno=False)
        c.aggiungi(*figura(_ovale(0.042, 0.044, 8, 180, 360), 0.002, 0.010), m, M=O @ si(tipo == "molle"), contorno=False)
        c.aggiungi(*tubo([(-s * 0.056, -0.006, 0.012), (0, -0.008, 0.006), (s * 0.058, -0.006, -0.014)], 0.012, 5), m, M=O @ si(tipo == "molle"), contorno=False)
        # guance
        a, b = estremi(cont, zo - 0.085)
        gx = min(dx + 0.048, (b if s > 0 else -a) - 0.045)
        c.aggiungi(*figura(_ovale(0.030, 0.021, 10), 0.002, 0.005), mat("rosa"), M=T((s * gx, y, zo - 0.085)), contorno=False)
    # bocca e lingua
    l, k, a = e["bocca"]
    yb = y - (0.0 if nome != "occhio-di-bue" else -0.012)
    B = T((0, yb, d["bocca"]))
    c.aggiungi(*figura(bocca_poli(l, k, a), 0.004, 0.016), mat("espresso"), M=B, contorno=False)
    ling = [(x * 0.55, z * 0.42 - a * 0.66 - k * 0.3) for x, z in cerchio(l, 10, rz=a * 0.62 + 1e-4)]
    c.aggiungi(*figura(ling, -0.012, 0.004), mat("rosa"), M=B @ (Matrix.Identity(4) if a > 0.03 else NULLO), contorno=False)


def _imbraco(c, nome):
    """Cintura rossa, cosciali e fibbia d'ottone. La cintura è il segno da raggiungere."""
    d, cont = DATI[nome], _sagoma(nome)
    zc, h = d["cint"], H_CINTURA / 2
    c.aggiungi(*fascia(cont, d["sp"], zc - h, zc + h, 0.024), mat("rosso"))
    y = -d["sp"] / 2 - 0.024
    for s in (-1, 1):
        zb = 0.03 if nome != "zenzero" else 0.075
        c.aggiungi(*tubo([(s * 0.085, y + 0.004, zc - h * 0.6), (s * 0.062, y + 0.006, (zc + zb) / 2), (s * 0.028, y + 0.016, zb)], 0.021, 5), mat("rosso"), contorno=False)
    c.aggiungi(*ciambella(0.036, 0.013, 10, 5), mat("ottone"), M=T((0, y - 0.012, zc)))


def _arto(c, A, C, polo, l, r, m):
    """Filo di ferro piegato: spalla-gomito-mano o anca-ginocchio-piede."""
    B, C2 = ik(A, C, l, l, polo)
    A = Vector(A)
    P = [A, A.lerp(B, 0.7), B.lerp((A + C2) / 2, 0.12), C2.lerp(B, 0.7), C2]
    c.aggiungi(*tubo(P, r, 6), m)
    return C2


def _piega_fn(H, gradi):
    """Piegatura del corpo nel piano dello schermo: la testa casca verso destra."""
    N, tab = 40, [(0.0, 0.0, 0.0)]
    for i in range(N):
        th = rad(gradi) * ((i + 0.5) / N) ** 1.25
        x, z, _ = tab[-1]
        tab.append((x + math.sin(th) * H / N, z + math.cos(th) * H / N, rad(gradi) * ((i + 1) / N) ** 1.25))

    def fn(p):
        x, y, z = p
        t = min(max(z / H, 0.0), 1.0) * N
        i = min(int(t), N - 1)
        k = t - i
        cx, cz, th = (tab[i][j] * (1 - k) + tab[i + 1][j] * k for j in range(3))
        ecc = z - min(max(z, 0.0), H)
        return (cx + x * math.cos(th) + ecc * math.sin(th), y, cz - x * math.sin(th) + ecc * math.cos(th))
    return fn


# pose: altezza del corpo da terra, inclinazione, piedi (x, y, z) e mani (scarto dalla spalla), piega
POSE_ = {
    "pronto": dict(su=0.185, incl=-4, piedi=[(-0.075, -0.02, 0), (0.085, -0.03, 0)], mani=[(-0.21, 0.05, -0.17), (0.21, 0.05, -0.17)], polo=[(-0.6, 0, 0.8), (0.6, 0, 0.8)]),
    "tuffo": dict(su=0.27, incl=0, piedi=[(-0.045, 0, 0), (0.045, 0, 0)], mani=[(-0.15, -0.03, 0.28), (0.15, -0.03, 0.28)], polo=[(-1, 0, -0.3), (1, 0, -0.3)]),
    "felice": dict(su=0.26, incl=7, piedi=[(-0.06, -0.02, 0), (0.23, -0.05, 0.12)], mani=[(-0.19, -0.03, 0.27), (0.20, -0.03, 0.27)], polo=[(-1, 0, -0.2), (1, 0, -0.2)]),
    "molle": dict(su=0.13, incl=-6, piedi=[(-0.15, -0.04, 0), (0.12, -0.05, 0)], mani=[(-0.09, -0.04, -0.27), (0.10, -0.05, -0.27)], polo=[(-1, 0, 0), (1, 0, 0)], piega=62),
}


def _biscotto(nome, posa):
    d, p = DATI[nome], dict(POSE_[posa])
    if nome == "zenzero" and posa == "pronto":               # si aggrappa e batte le ginocchia
        p.update(mani=[(-0.03, -0.20, 0.06), (0.03, -0.20, 0.06)], polo=[(-1, -0.3, -0.6), (1, -0.3, -0.6)])
    c = Costruttore()
    cont = _corpo(c, nome)
    _imbraco(c, nome)
    _faccia(c, nome, posa)
    H = max(z for _, z in cont)
    fn = _piega_fn(H, p.get("piega", 0)) if p.get("piega") else (lambda q: tuple(q))
    c.v = [fn(q) for q in c.v]
    Mb = T((0, 0, p["su"])) @ Ry(p["incl"])
    c.trasforma(Mb)
    fili = mat("crema")
    caviglie = []
    for i, s in enumerate((-1, 1)):
        zs = d["spalla"]
        xs = estremi(cont, zs)[i]
        A = Mb @ Vector(fn((xs - s * 0.03, 0, zs)))
        q = Vector(p["mani"][i])
        C2 = _arto(c, A, A + q, p["polo"][i], 0.17, R_FILO, fili)
        c.aggiungi(*sfera(8, 5, 0.046), fili, M=T(C2))
        # gambe
        F = Vector(p["piedi"][i]) + Vector((0, 0, 0.035))
        An = Mb @ Vector(fn((s * 0.085, 0, 0.05 if nome != "zenzero" else 0.03)))
        ginocchio = (s * 0.9, -0.6, 0) if not (nome == "zenzero" and posa == "pronto") else (-s, -0.6, 0)
        C2 = _arto(c, An, F, ginocchio, 0.145, R_FILO, fili)
        gira = Matrix.Identity(4) if posa != "tuffo" else Rx(55)
        c.aggiungi(*sfera(8, 5, 1.0), mat("cioccolata"), M=T(C2) @ gira @ T((s * 0.008, -0.026, 0)) @ Sc(0.046, 0.072, 0.036))
        dirz = (An - C2).normalized()
        K = C2 + dirz * 0.062
        c.aggiungi(*cilindro(8, 0.040, 0.040, 0.045), mat("rosso"), M=T(K) @ Vector((0, 0, 1)).rotation_difference(dirz).to_matrix().to_4x4())
        caviglie.append(K)
    # anello a cui è annodato l'elastico
    An = (caviglie[0] + caviglie[1]) / 2 if posa == "tuffo" else caviglie[0] + Vector((-0.045, 0, 0))
    if posa == "tuffo":
        An = An - Vector((0, 0, 0.055))
    c.aggiungi(*ciambella(0.032, 0.010, 8, 4), mat("ottone"), M=T(An))
    segni = {"attacco": An, "cintura": Mb @ Vector(fn((0, 0, d["cint"])))}
    if posa == "tuffo":
        G = Ry(180)
        c.trasforma(G)
        segni = {k: G @ v for k, v in segni.items()}
    z = c.zmin()
    c.appoggia()
    segni = {k: v - Vector((0, 0, z)) for k, v in segni.items()}
    return c.contorna(SPESS), segni


def biscotto(nome, posa="pronto"):
    return _biscotto(nome, posa)[0]


def attacco(nome, posa="tuffo"):
    """Punto a cui è annodato l'elastico."""
    return _biscotto(nome, posa)[1]["attacco"]


def cintura(nome, posa="tuffo"):
    """Quota della cintura: nel tuffo è la distanza fra il punto più basso e il segno dell'inzuppo."""
    return _biscotto(nome, posa)[1]["cintura"].z


BISCOTTI = {n: (lambda posa="pronto", n=n: biscotto(n, posa)) for n in DATI}


# ---------------------------------------------------------------------------
# Tazze (aperte sul piano y = 0), schiuma, panna e pericoli
# ---------------------------------------------------------------------------
# fuori e dentro: profili (r, z) dal basso verso l'orlo; livello = quota del liquido (schiuma compresa)
TAZZE = {
    "tazza-cappuccino": dict(fuori=[(0.34, 0.06), (0.36, 0.12), (0.56, 0.22), (0.72, 0.45), (0.79, 0.72), (0.80, 0.95)], dentro=[(0.30, 0.16), (0.50, 0.27), (0.65, 0.48), (0.72, 0.73), (0.735, 0.95)],
                             colore="crema", interno="crema", liquido="caffellatte", schiuma=True, livello=0.80, filo="rosso", piattino=0.98, manico=(0.80, 0.55, 0.20)),
    "tazza-te": dict(fuori=[(0.30, 0.06), (0.32, 0.13), (0.52, 0.20), (0.66, 0.42), (0.73, 0.66), (0.82, 0.86)], dentro=[(0.27, 0.16), (0.47, 0.25), (0.60, 0.45), (0.665, 0.67), (0.76, 0.86)],
                     colore="salvia", interno="crema", liquido="te", schiuma=False, livello=0.72, filo="ottone", piattino=0.95, manico=(0.72, 0.53, 0.17), fiori=True),
    "bicchiere-latte": dict(fuori=[(0.40, 0.05), (0.41, 0.12), (0.45, 0.70), (0.50, 1.32)], dentro=[(0.35, 0.14), (0.39, 0.70), (0.44, 1.32)],
                            colore="vetro", interno="vetro", liquido="latte", schiuma=False, livello=1.10, filo=None, piattino=0.65),
    "tazzona-cioccolata": dict(fuori=[(0.66, 0.0), (0.76, 0.08), (0.82, 0.40), (0.80, 0.75), (0.86, 1.02)], dentro=[(0.58, 0.12), (0.68, 0.18), (0.73, 0.42), (0.71, 0.76), (0.77, 1.02)],
                               colore="cioccolata", interno="marmo", liquido="densa", schiuma=False, livello=0.84, filo="ambra", piattino=None, manico=(0.82, 0.52, 0.26)),
    "tazza-treno": dict(fuori=[(0.62, 0.0), (0.69, 0.05), (0.70, 0.45), (0.70, 0.88)], dentro=[(0.58, 0.07), (0.64, 0.12), (0.645, 0.45), (0.645, 0.88)],
                        colore="bottiglia", interno="crema", liquido="caffellatte", schiuma=True, livello=0.75, filo="crema", piattino=None, manico=(0.70, 0.46, 0.22)),
}


def _r_a(prof, z):
    """Raggio del profilo alla quota z."""
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return prof[0][0] if z < prof[0][1] else prof[-1][0]


def _fiorellino(c, M, k=1.0):
    for i in range(5):
        a = 72 * i + 90
        c.aggiungi(*figura(cerchio(0.030 * k, 6, 0.036 * k * math.cos(rad(a)), 0.036 * k * math.sin(rad(a))), 0, 0.008), mat("crema"), M=M, contorno=False)
    c.aggiungi(*figura(cerchio(0.022 * k, 6), -0.008, 0.006), mat("ottone"), M=M, contorno=False)


def tazza(nome, parte="dietro"):
    d = TAZZE[nome]
    c = Costruttore()
    fu, de, lv = d["fuori"], d["dentro"], d["livello"]
    e_vetro = d["colore"] == "vetro"
    zt = fu[-1][1]
    if parte == "dietro":
        m = vetro("crema", 0.30) if e_vetro else lucido(d["colore"], 0.35)
        if e_vetro or d["interno"] == d["colore"]:
            c.aggiungi(*mezzo_tornio([(0, fu[0][1])] + fu + de[::-1] + [(0, de[0][1])]), m)
        else:                                                # smalto fuori, chiaro dentro e nel taglio
            fm = [(r - 0.022, z + (0.022 if i == 0 else 0)) for i, (r, z) in enumerate(fu)]
            c.aggiungi(*mezzo_tornio([(0, fu[0][1])] + fu + fm[::-1] + [(0, fm[0][1])]), m)
            fm = [(r - 0.023, z + (0.023 if i == 0 else 0)) for i, (r, z) in enumerate(fu)]
            c.aggiungi(*mezzo_tornio([(0, fm[0][1])] + fm + de[::-1] + [(0, de[0][1])]), lucido(d["interno"], 0.35))
        if d["filo"]:                                        # orlo e filo colorato
            for z, h in ((zt - 0.02, 0.045), (zt - 0.115, 0.022)):
                r = _r_a(fu, z)
                c.aggiungi(*mezzo_tornio([(r - 0.02, z - h / 2), (r + 0.010, z - h / 2), (_r_a(fu, z + h / 2) + 0.010, z + h / 2), (r - 0.02, z + h / 2)]), mat(d["filo"]), contorno=False)
        if e_vetro:
            c.aggiungi(*mezzo_tornio([(0.43, zt - 0.012), (0.505, zt - 0.012), (0.505, zt + 0.014), (0.43, zt + 0.014)]), materiale("orlo_vetro", "#DDE6EA", rough=0.1, alfa=0.75), contorno=False)
        if d.get("piattino"):
            R = d["piattino"]
            mm = mat("caramello") if e_vetro else lucido(d["colore"], 0.35)
            prof = [(0.0, 0.0), (0.0, R), (0.045, R), (0.05, R - 0.03), (0.05, 0)] if e_vetro else [(0.0, 0), (0.0, R * 0.55), (0.075, R), (0.10, R), (0.055, R * 0.56), (0.055, 0)]
            c.aggiungi(*tornio(prof, 24), mm)
            if d["filo"]:
                c.aggiungi(*tornio([(0.086, R - 0.045), (0.107, R - 0.012), (0.107, R + 0.008), (0.080, R + 0.008)], 24)[:1], [[k + 24 * j, (k + 1) % 24 + 24 * j, (k + 1) % 24 + 24 * (j + 1), k + 24 * (j + 1)][::-1] for j in range(3) for k in range(24)], mat(d["filo"]), contorno=False)
        if d.get("manico"):
            r, z, k = d["manico"]
            P = curva([(r - 0.10, z + k * 0.95), (r + k * 0.75, z + k * 1.05), (r + k * 1.55, z + k * 0.45), (r + k * 1.25, z - k * 0.55), (r - 0.16, z - k * 1.05)], 3, chiusa=False)
            c.aggiungi(*tubo([(x, 0.05, zz) for x, zz in P], [0.05 + 0.012 * abs(i / (len(P) - 1) - 0.5) for i in range(len(P))], 6), lucido(d["colore"], 0.35))
        if d.get("fiori"):
            for a in (-150, -90, -30):                       # fiorellini sul piattino: la parete davanti è trasparente
                M = T((0.80 * math.cos(rad(a)), 0.80 * math.sin(rad(a)), 0.092)) @ Rz(a + 90) @ Rx(-78)
                _fiorellino(c, M, 1.1)
            for a in (22, 158, 60, 120):
                r = _r_a(de, 0.80) - 0.012
                M = T((r * math.cos(rad(a)), r * math.sin(rad(a)), 0.795)) @ Rz(a - 90)
                _fiorellino(c, M, 0.75)
        return c.contorna(SPESS)
    if parte == "liquido":
        zs = lv - (0.10 if d["schiuma"] else 0.0)
        q = 0.006
        pr = [(r - q, z + q) for r, z in de if z < zs] + [(_r_a(de, zs) - q, zs)]
        c.aggiungi(*mezzo_tornio([(0, pr[0][1])] + pr + [(0, zs)]), lucido(d["liquido"], 0.18 if d["liquido"] == "densa" else 0.3), contorno=False)
        if not d["schiuma"]:                                 # filo di luce sul pelo del liquido
            tinta = {"te": "ottone", "latte": "crema", "densa": "cioccolata"}[d["liquido"]]
            r = _r_a(de, zs) - q
            c.aggiungi(*mezzo_tornio([(0, zs - 0.03), (r, zs - 0.03), (r, zs + 0.004), (0, zs + 0.004)]), materiale("pelo_" + tinta, tinta, rough=0.2), M=T((0, -0.004, 0)), contorno=False)
        else:
            r0, r1 = _r_a(de, zs) - q, _r_a(de, lv) - q
            c.aggiungi(*mezzo_tornio([(0, zs + 0.001), (r0, zs + 0.001), (r1, lv - 0.02), (r1 - 0.05, lv), (0, lv + 0.015)], seg=12), mat("crema", 0.8), M=T((0, -0.006, 0)), contorno=False)
            for i, (a, k) in enumerate(((12, 1.0), (38, 0.8), (68, 1.1), (100, 0.85), (131, 1.05), (165, 0.95))):
                c.aggiungi(*ico(1, 0.085 * k), mat("crema", 0.8), M=T(((r1 - 0.09) * math.cos(rad(a)), 0.02 + (r1 - 0.09) * math.sin(rad(a)), lv - 0.01)) @ Sc(1.25, 1, 0.5), contorno=False)
            h = [(x * 0.21, z * 0.21) for x, z in cuore()]
            c.aggiungi(*pane(h, 0.02, 0.006), mat("cioccolata"), M=T((0, 0.37, lv + 0.022)) @ Rx(-90) @ Sc(1.25, 1, 1), contorno=False)
        return c
    if parte == "davanti":
        g = vetro("latte", 0.06) if e_vetro else vetro(d["colore"] if d["colore"] != "cioccolata" else "caramello", 0.07)
        c.aggiungi(*mezzo_tornio(fu + de[::-1], 180.5, 359.5), g, contorno=False)
        return c
    raise KeyError(parte)


def tazza_intera(nome):
    c = Costruttore()
    for p in ("dietro", "liquido", "davanti"):
        c.unisci(tazza(nome, p))
    return c


def schiuma():
    """Disco di schiuma intero con il cuore di cacao, per il menu e le viste dall'alto."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, 0.62), (0.07, 0.70), (0.12, 0.66), (0.14, 0)], 20), mat("crema", 0.8))
    for i in range(11):
        a = 2 * math.pi * i / 11
        c.aggiungi(*ico(1, 0.10 + 0.02 * (i % 3)), mat("crema", 0.8), M=T((0.60 * math.cos(a), 0.60 * math.sin(a), 0.10)) @ Sc(1.1, 1.1, 0.6))
    c.aggiungi(*pane([(x * 0.34, z * 0.34) for x, z in cuore()], 0.03, 0.008), mat("cioccolata"), M=T((0, -0.02, 0.148)) @ Rx(-90), contorno=False)
    return c.appoggia().contorna(SPESS)


ALTEZZE_PANNA = {"bassa": 0.42, "media": 0.72, "alta": 1.05}


def panna(altezza="media"):
    """Ciuffo di panna montata: cordone a spirale con sei costole, tre altezze."""
    H = ALTEZZE_PANNA[altezza]
    c = Costruttore()
    G, S = 4, 11                                             # giri, passi per giro
    P, R = [], []
    for i in range(G * S + 1):
        t = i / (G * S)
        a = 2 * math.pi * G * t
        r = 0.055 + 0.305 * (1 - t) ** 0.8
        P.append((r * math.cos(a), r * math.sin(a), 0.10 + (H - 0.18) * t ** 0.9))
        R.append(0.135 * (1 - 0.72 * t))
    c.aggiungi(*tubo(P, R, 7), mat("crema", 0.8))
    x, y, z = P[-1]                                          # la punta arricciata, senza contorno: è troppo sottile
    c.aggiungi(*tubo([(x, y, z - 0.03), (x, y, z + 0.03), (x + 0.02, y, z + 0.075), (x + 0.05, y, z + 0.09)], [0.040, 0.034, 0.018, 0.005], 6), mat("crema", 0.8), contorno=False)
    c.aggiungi(*tornio([(0.0, 0), (0.0, 0.40), (0.55 * H, 0.17), (0.8 * H, 0.0)], 10), mat("crema", 0.8), contorno=False)
    return c.appoggia().contorna(SPESS)


def cucchiaino():
    """In piedi, la paletta in basso: gira nella tazza e va evitato."""
    c = Costruttore()
    m = mat("acciaio")
    c.aggiungi(*sfera(12, 6, 1.0), m, M=T((0, 0, 0.17)) @ Sc(0.115, 0.045, 0.17))
    c.aggiungi(*sfera(12, 6, 1.0), materiale("acciaio_conca", "#9C958B", rough=0.3, metal=0.6), M=T((0, -0.028, 0.175)) @ Sc(0.088, 0.024, 0.135), contorno=False)
    c.aggiungi(*tubo([(0, 0, 0.30), (0, 0.012, 0.45), (0, 0.012, 1.00), (0, 0, 1.22)], [0.034, 0.024, 0.026, 0.042], 6), m)
    c.aggiungi(*sfera(8, 6, 0.062), m, M=T((0, 0, 1.25)) @ Sc(1, 0.55, 1.15))
    c.aggiungi(*pane([(x * 0.034, z * 0.034) for x, z in cuore()], 0.02, 0.004), mat("rosso"), M=T((0, -0.036, 1.25)), contorno=False)
    return c.appoggia().contorna(SPESS)


def carrellino():
    """Carrellino di ottone su cui passa una tazza."""
    c = Costruttore()
    m = mat("ottone")
    c.aggiungi(*blocco(2.0, 0.95, 0.07, 0.02), mat("noce_chiaro"), M=T((0, 0, 0.30)))
    for s in (-1, 1):
        c.aggiungi(*blocco(2.06, 0.04, 0.10, 0.012), m, M=T((0, s * 0.485, 0.31)))
        c.aggiungi(*blocco(0.04, 1.0, 0.10, 0.012), m, M=T((s * 1.02, 0, 0.31)))
        for x in (-0.68, 0.68):
            R = T((x, s * 0.42, 0.15))
            c.aggiungi(*cilindro(14, 0.15, 0.15, 0.06), mat("noce"), M=R @ Rx(90))
            c.aggiungi(*ciambella(0.125, 0.022, 14, 5), m, M=R @ T((0, s * 0.03, 0)), contorno=False)
            for k in range(3):
                c.aggiungi(*blocco(0.22, 0.02, 0.022, 0.004), m, M=R @ T((0, s * 0.035, 0)) @ Ry(60 * k), contorno=False)
    # maniglia arcuata
    P = curva([(1.0, 0.36), (1.10, 0.60), (1.18, 0.86), (1.32, 0.92)], 3, chiusa=False)
    for s in (-0.34, 0.34):
        c.aggiungi(*tubo([(x, s, z) for x, z in P], 0.024, 6), m)
    c.aggiungi(*asta((1.32, -0.40, 0.92), (1.32, 0.40, 0.92), 0.036, 8), mat("bordeaux"))
    return c.appoggia().contorna(SPESS)


def lapide():
    """Zolletta-lapide: due zollette, la sagoma di un biscotto e due granelli."""
    c = Costruttore()
    m = mat("crema", 0.85)
    c.aggiungi(*blocco(0.42, 0.24, 0.10, 0.02), m, M=T((0, 0, 0.05)))
    cont = [(-0.15, 0.09), (0.15, 0.09), (0.15, 0.30)] + [(0.15 * math.cos(rad(a)), 0.30 + 0.12 * math.sin(rad(a))) for a in (30, 60, 90, 120, 150)] + [(-0.15, 0.30)]
    c.aggiungi(*pane(cont, 0.13, 0.018), m)
    c.aggiungi(*figura(cerchio(0.072, 12, 0, 0.27), -0.065, 0.006), mat("caramello"), contorno=False)
    for s in (-1, 1):                                        # occhi a crocetta
        for g in (45, -45):
            c.aggiungi(*figura([(-0.020, -0.005), (0.020, -0.005), (0.020, 0.005), (-0.020, 0.005)], 0, 0.004), mat("espresso"), M=T((s * 0.028, -0.071, 0.285)) @ Ry(g), contorno=False)
    c.aggiungi(*blocco(0.17, 0.012, 0.016, 0.003), mat("marmo_scuro"), M=T((0, -0.066, 0.155)), contorno=False)
    caso = random.Random(3)
    for i in range(12):
        c.aggiungi(*blocco(0.026, 0.026, 0.026, 0.005), m, M=T((caso.uniform(-0.25, 0.25), -0.12 - caso.uniform(0, 0.07), 0.013)) @ Rz(caso.uniform(0, 90)), contorno=False)
    return c.appoggia().contorna(SPESS)


POSE_SCHIZZO = ["fase_1", "fase_2", "fase_3", "fase_4"]


def schizzo(fase=1):
    """PLUF: corona di caffellatte e gocce. Origine sul pelo del liquido."""
    c = Costruttore()
    k = fase - 1
    r0, r1, h, pt = [(0.24, 0.30, 0.16, 0.10), (0.30, 0.48, 0.34, 0.30), (0.38, 0.62, 0.22, 0.18), (0.50, 0.66, 0.05, 0.03)][k]
    N = 24
    est, som = [], []
    for i in range(N):
        a = 2 * math.pi * i / N
        punta = [1.0, 0.15, 0.45, 0.15][i % 4]
        z, r = h + pt * punta, r1 + 0.10 * punta * (k > 0)
        est.append((r0 * math.cos(a), r0 * math.sin(a), 0.0))
        som.append((r * math.cos(a), r * math.sin(a), z))
    int_ = [(x * 0.90, y * 0.90, z * 0.97 - 0.01) for x, y, z in som]
    base = [(x * 0.84, y * 0.84, 0.01) for x, y, z in est]
    v, f = anelli_chiusi([est, som, int_, base], (False, True))
    c.aggiungi(v, [list(reversed(x)) for x in f], lucido("caffellatte", 0.3), contorno=False)
    for i in range(0, N, 2):                                 # le punte finiscono in una goccia
        x, y, z = som[i]
        g = [0.030, 0.050, 0.044, 0.026][k] * (1.0 if i % 4 == 0 else 0.7)
        c.aggiungi(*ico(1, 1.0), lucido("caffellatte", 0.3), M=T((x * 0.96, y * 0.96, z)) @ Sc(g, g, g * 1.15), contorno=False)
    caso = random.Random(11)
    for i in range(16):
        a = 2 * math.pi * (i + caso.uniform(-0.3, 0.3)) / 16
        vr, vz, g = caso.uniform(0.35, 0.75), caso.uniform(0.55, 1.05), caso.uniform(0.030, 0.055)
        t = [0.18, 0.55, 1.0, 1.45][k]
        x = 0.28 + vr * t * 0.55
        z = max(0.10 + vz * t - 0.62 * t * t, 0.02)
        g *= [0.5, 1.0, 1.0, 0.75][k]
        c.aggiungi(*ico(1, 1.0), lucido("caffellatte" if i % 3 else "crema", 0.3), M=T((x * math.cos(a), x * math.sin(a), z)) @ Sc(g, g, g * [1.0, 1.35, 1.0, 1.3][k]), contorno=False)
    return c


def vapore():
    """Ricciolo di vapore, chiaro e semitrasparente."""
    c = Costruttore()
    P = curva([(0.0, 0.0), (0.12, 0.22), (-0.10, 0.48), (0.10, 0.76), (0.02, 0.98), (-0.13, 0.94), (-0.11, 0.80)], 4, chiusa=False)
    n = len(P)
    c.aggiungi(*tubo([(x, 0, z) for x, z in P], [0.012 + 0.050 * math.sin(math.pi * min(i / (n - 1) * 0.95 + 0.03, 1)) for i in range(n)], 7, 1.0),
               materiale("vapore", "crema", rough=0.9, emis=0.25, alfa=0.38), contorno=False)
    return c.appoggia()


# ---------------------------------------------------------------------------
# Clienti e barista
# ---------------------------------------------------------------------------
POSE_CLIENTI = ["bocca_chiusa", "bocca_aperta", "soddisfatto"]
POSE_MEDARDO = ["lucida", "applaude", "cappello"]


class Testa:
    """Testa ovale con la mandibola che scende: sup(x, z) dà la superficie davanti, su cui si posano
    occhi, bocca e guance."""

    def __init__(self, rx, ry, rz, mascella=0.0, guance=0.0):
        self.rx, self.ry, self.rz, self.j, self.g = rx, ry, rz, mascella, guance

    def deforma(self, p):
        x, y, z = p
        if z < 0:
            z *= 1 + self.j
        t = max(0.0, 1 - ((z + 0.12) / 0.16) ** 2)
        return (x * (1 + self.g * t), y, z)

    def sup(self, x, z):
        z0 = z / (1 + self.j) if z < 0 else z
        t = max(0.0, 1 - ((z + 0.12) / 0.16) ** 2)
        x0 = x / (1 + self.g * t)
        return -self.ry * math.sqrt(max(1 - (x0 / self.rx) ** 2 - (z0 / self.rz) ** 2, 0.02))

    def pelle(self):
        v, f = sfera(16, 12, 1.0)
        return [self.deforma((x * self.rx, y * self.ry, z * self.rz)) for x, y, z in v], f


def _viso(c, M, t, posa, pelle, occhi=0.115, zo=0.06, assonnato=0.0, bocca_z=-0.145, labbra=None, sopr="espresso", naso=0.055, apre_occhi=1.0):
    """Occhi, naso, bocca nelle tre espressioni, con la stessa topologia."""
    aperta, sodd = posa == "bocca_aperta", posa in ("soddisfatto", "applaude")
    dorme = posa == "cappello"
    U = Matrix.Identity(4)
    for s in (-1, 1):
        chiusi = sodd or dorme
        o = U if not chiusi else NULLO
        ez = 0.078 * apre_occhi * (1.12 if aperta else 1.0)
        c.aggiungi(*macchia(cerchio(0.062, 12, s * occhi, zo, ez), t.sup, 0.012), mat("crema"), M=M if not chiusi else M @ o, contorno=False)
        gz = 0.012 if aperta else -0.012
        c.aggiungi(*macchia(cerchio(0.032, 10, s * occhi - s * 0.012, zo + gz, 0.040), t.sup, 0.022), mat("espresso"), M=M @ o, contorno=False)
        c.aggiungi(*macchia(cerchio(0.010, 6, s * occhi - s * 0.012 - 0.012, zo + gz + 0.016), t.sup, 0.030), mat("crema"), M=M @ o, contorno=False)
        segno = 1 if sodd else -1
        arco = [(s * occhi + dx, zo - 0.01 + segno * 0.034 * (1 - (dx / 0.06) ** 2) - segno * 0.012) for dx in (-0.06, -0.034, 0, 0.034, 0.06)]
        c.aggiungi(*tubo([(x, t.sup(x, z) - 0.010, z) for x, z in arco], 0.013, 5), mat("espresso"), M=M @ (U if chiusi else NULLO), contorno=False)
        # palpebra mezza chiusa per chi ha sonno
        pal = assonnato * (0.45 if aperta else 1.0)
        a0 = math.asin(1 - 2 * max(pal, 0.02))
        pa = [(s * occhi + 0.069 * math.cos(a0 + (math.pi - 2 * a0) * i / 8), zo + (ez + 0.008) * math.sin(a0 + (math.pi - 2 * a0) * i / 8)) for i in range(9)]
        scura = materiale(pelle + "_palpebra", "#" + "".join("%02X" % int(int(COL[pelle][i:i + 2], 16) * 0.82) for i in (1, 3, 5)))
        c.aggiungi(*macchia(pa, t.sup, 0.034), scura, M=M @ (U if pal and not chiusi else NULLO), contorno=False)
        zs = zo + ez + (0.055 if aperta else 0.035 if not dorme else 0.03) + (0.012 if assonnato else 0.0)
        inc = {"bocca_aperta": 0.012, "soddisfatto": 0.0, "applaude": 0.0, "cappello": 0.030}.get(posa, 0.018 if assonnato else 0.0)
        sp = [(s * (occhi - 0.055), zs + inc), (s * occhi, zs + 0.012), (s * (occhi + 0.060), zs - 0.012 - inc)]
        c.aggiungi(*tubo([(x, t.sup(x, z) - 0.006, z) for x, z in sp], [0.012, 0.018, 0.010], 5), mat(sopr), M=M, contorno=False)
        c.aggiungi(*macchia(cerchio(0.052, 10, s * (occhi + 0.075), zo - 0.125, 0.040), t.sup, 0.006), mat("rosa"), M=M @ (U if sodd else NULLO), contorno=False)
        c.aggiungi(*sfera(8, 5, 1.0), mat(pelle), M=M @ T((s * t.rx * 0.99, 0.02, zo - 0.03)) @ Sc(0.045, 0.055, 0.075))
    zn = zo - 0.085
    c.aggiungi(*sfera(8, 6, 1.0), mat(pelle), M=M @ T((0, t.sup(0, zn) - naso * 0.55, zn)) @ Sc(naso, naso * 1.1, naso * 0.95))
    # bocca: enorme quando aspetta il biscotto
    if aperta:
        zb, w, h = -0.215, 0.165, 0.165
        poli = cerchio(w, 16, 0, zb, h)
    else:
        zb = bocca_z
        poli = [(x, z + zb) for x, z in bocca_poli(0.105 if sodd else 0.075, 0.05 if sodd else (-0.02 if dorme else 0.006), 0.0, 8)]
    if labbra:
        c.aggiungi(*macchia(sposta(poli, 0.020), t.sup, 0.008), mat(labbra), M=M, contorno=False)
    c.aggiungi(*macchia(poli, t.sup, 0.014), mat("espresso"), M=M, contorno=False)
    B = M if aperta else M @ NULLO
    c.aggiungi(*macchia(cerchio(0.105, 12, 0, -0.300, 0.062), t.sup, 0.024), mat("rosa"), M=B, contorno=False)
    denti = [(-0.115, -0.105), (-0.095, -0.135), (0.095, -0.135), (0.115, -0.105), (0.060, -0.072), (-0.060, -0.072)]
    c.aggiungi(*macchia(denti, t.sup, 0.026), mat("crema"), M=B, contorno=False)
    # briciole felici all'angolo della bocca
    for x, z, k in ((0.13, -0.17, 0.016), (0.155, -0.125, 0.012), (-0.14, -0.165, 0.013)):
        c.aggiungi(*ico(1, k), mat("caramello"), M=M @ (T((x, t.sup(x, z) - 0.006, z)) if posa == "soddisfatto" else NULLO), contorno=False)


def _busto(c, colore, larg=1.0, prof=0.66, alto=0.52, collo="pelle_a"):
    k = larg
    pr = [(0.0, 0.44 * k), (0.18, 0.46 * k), (0.32, 0.45 * k), (0.42, 0.37 * k), (alto - 0.03, 0.22 * k), (alto, 0.13)]
    c.aggiungi(*tornio(pr, 16), mat(colore), M=Sc(1, prof, 1))
    c.aggiungi(*cilindro(10, 0.12, 0.11, 0.18), mat(collo), M=T((0, 0, alto + 0.02)), contorno=False)
    return lambda x, z: -prof * math.sqrt(max(_r_a([(r, zz) for zz, r in pr], z) ** 2 - x * x, 1e-4))


def _calotta(c, m, M, t, zmin, gonfia=1.08, tira=1.0, fronte=None, contorno=True):
    """Capelli o cuffia: guscio sopra la quota zmin, con la fronte scoperta (fronte = quota davanti)."""
    v, f, seg = [], [], 16
    for j in range(7):
        u = j / 6
        for i in range(seg):
            a = 2 * math.pi * i / seg
            dav = max(0.0, -math.sin(a))
            zb = zmin + ((fronte if fronte is not None else zmin) - zmin) * min(1.0, dav * 1.7) ** 0.8
            el = math.asin(max(min(zb / (t.rz * gonfia), 0.98), -0.98))
            e = el + (math.pi / 2 - el) * u * 0.995
            v.append((t.rx * gonfia * math.cos(e) * math.cos(a), t.ry * gonfia * math.cos(e) * math.sin(a), t.rz * gonfia * tira * math.sin(e)))
    for j in range(6):
        for i in range(seg):
            k = (i + 1) % seg
            f.append([j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i])
    f.append([6 * seg + i for i in range(seg)])
    f.append(list(reversed(range(seg))))
    c.aggiungi(v, f, m, M=M, contorno=contorno)


def _testa_cliente(posa, z=0.80, rx=0.335, ry=0.315, rz=0.355):
    aperta = posa == "bocca_aperta"
    t = Testa(rx, ry, rz, 0.26 if aperta else 0.0, 0.10 if posa == "soddisfatto" else 0.0)
    M = T((0, 0, z + (0.045 if aperta else 0.0))) @ Rx(-10 if aperta else (4 if posa == "soddisfatto" else 0)) @ Ry(5 if posa == "soddisfatto" else 0)
    return t, M


def signora(posa="bocca_chiusa"):
    """Colletto di pelliccia finta e cappellino verde con la piuma."""
    c = Costruttore()
    _busto(c, "bordeaux", 0.98)
    t, M = _testa_cliente(posa)
    for i in range(13):                                      # colletto
        a = 2 * math.pi * i / 13
        c.aggiungi(*ico(1, 0.105 + 0.014 * (i % 2)), mat("pelliccia", 0.95), M=T((0.27 * math.cos(a), 0.20 * math.sin(a) - 0.02, 0.465 + 0.035 * math.sin(a))) @ Rz(40 * i))
    c.aggiungi(*pane(cerchio(0.045, 8), 0.03, 0.01), mat("ottone"), M=T((0.0, -0.345, 0.38)))
    c.aggiungi(*t.pelle(), mat("pelle_a"), M=M)
    _viso(c, M, t, posa, "pelle_a", labbra="rosso", sopr="cioccolata", naso=0.045)
    _calotta(c, mat("grigio"), M, t, -0.12, 1.09, fronte=0.21)
    for s in (-1, 1):                                        # riccioli e orecchini
        for z, k in ((0.02, 0.085), (-0.10, 0.095), (-0.205, 0.075)):
            c.aggiungi(*ico(1, k), mat("grigio"), M=M @ T((s * 0.325, 0.04, z)))
        c.aggiungi(*ico(1, 0.030), mat("ottone"), M=M @ T((s * 0.345, -0.075, -0.17)), contorno=False)
    H = M @ T((0.03, -0.01, 0.255)) @ Ry(9)                  # cappellino
    c.aggiungi(*tornio([(0.0, 0.0), (-0.01, 0.37), (0.03, 0.385), (0.045, 0.27), (0.17, 0.235), (0.20, 0.15), (0.205, 0.0)], 16), mat("bottiglia"), M=H)
    c.aggiungi(*anello(0.045, 0.282, 0.10, 0.268, 16), mat("ottone"), M=H, contorno=False)
    c.aggiungi(*pane([(0.0, 0.0), (0.07, 0.10), (0.085, 0.25), (0.02, 0.40), (-0.045, 0.24), (-0.04, 0.09)], 0.03, 0.008), mat("rosso"), M=H @ T((0.20, -0.17, 0.06)) @ Ry(28))
    return c.contorna(SPESS)


def vigile(posa="bocca_chiusa"):
    """Vigile notturno: divisa blu, berretto con visiera, palpebre pesanti."""
    c = Costruttore()
    sup = _busto(c, "blu", 1.08, collo="pelle_b")
    t, M = _testa_cliente(posa, rx=0.325, rz=0.365)
    for s in (-1, 1):                                        # baveri, cravatta, spalline, bottoni
        c.aggiungi(*macchia([(s * 0.02, 0.28), (s * 0.13, 0.36), (s * 0.115, 0.455), (s * 0.04, 0.44)][::s], sup, 0.025), mat("blu_scuro"), contorno=False)
        c.aggiungi(*blocco(0.20, 0.13, 0.035, 0.012), mat("ottone"), M=T((s * 0.33, 0, 0.435)) @ Ry(s * 38), contorno=False)
    c.aggiungi(*macchia([(0, 0.25), (0.045, 0.30), (0.03, 0.47), (-0.03, 0.47), (-0.045, 0.30)], sup, 0.03), mat("crema"), contorno=False)
    c.aggiungi(*macchia([(0, 0.27), (0.024, 0.31), (0.016, 0.46), (-0.016, 0.46), (-0.024, 0.31)], sup, 0.045), mat("espresso"), contorno=False)
    for z in (0.20, 0.09):
        for s in (-1, 1):
            c.aggiungi(*sfera(8, 4, 0.026), mat("ottone"), M=T((s * 0.10, sup(0.10, z) - 0.006, z)), contorno=False)
    c.aggiungi(*t.pelle(), mat("pelle_b"), M=M)
    _viso(c, M, t, posa, "pelle_b", zo=0.035, assonnato=0.50, sopr="espresso", naso=0.065)
    _calotta(c, mat("espresso"), M, t, -0.06, 1.04, fronte=0.24)
    H = M @ T((0, 0.0, 0.225)) @ Rx(-4)                      # berretto
    c.aggiungi(*anello(0.0, 0.345, 0.11, 0.355, 16, sotto=True, sopra=True), mat("blu_scuro"), M=H)
    c.aggiungi(*tornio([(0.10, 0.0), (0.10, 0.35), (0.19, 0.455), (0.235, 0.42), (0.27, 0.0)], 16), mat("blu"), M=H)
    vis = [(0.33 * math.cos(rad(a)), 0.33 * math.sin(rad(a)), 0.012) for a in range(200, 341, 20)]
    est = [(0.36 * math.cos(rad(a)), 0.36 * math.sin(rad(a)) - 0.17 * math.sin(rad(a - 180)), -0.035) for a in range(200, 341, 20)]
    n = len(vis)
    v = vis + est + [(x, y, z - 0.03) for x, y, z in vis] + [(x, y, z - 0.025) for x, y, z in est]
    f = [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)] + [[2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i] for i in range(n - 1)]
    f += [[n + i, 3 * n + i, 3 * n + i + 1, n + i + 1] for i in range(n - 1)] + [[0, 2 * n, 3 * n, n], [n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]]
    c.aggiungi(v, f, lucido("espresso"), M=H)
    c.aggiungi(*pane([(0, -0.055), (0.05, -0.01), (0.045, 0.05), (0, 0.035), (-0.045, 0.05), (-0.05, -0.01)], 0.03, 0.008), mat("ottone"), M=H @ T((0, -0.41, 0.155)) @ Rx(-25))
    return c.contorna(SPESS)


def ragazzina(posa="bocca_chiusa"):
    """Capelli rossi in due codini, lentiggini, felpa e zaino."""
    c = Costruttore()
    sup = _busto(c, "senape", 0.88, collo="pelle_c")
    c.aggiungi(*blocco(0.62, 0.26, 0.52, 0.09), mat("bottiglia"), M=T((0, 0.34, 0.29)))     # zaino
    for s in (-1, 1):
        P = [(s * 0.21, 0.05), (s * 0.215, 0.18), (s * 0.205, 0.32), (s * 0.185, 0.41)]
        P3 = [(x, sup(x, z) - 0.012, z) for x, z in P] + [(s * 0.17, -0.03, 0.485), (s * 0.18, 0.20, 0.46)]
        c.aggiungi(*tubo(P3, 0.042, 6, 0.6), mat("bottiglia"))
        c.aggiungi(*asta((s * 0.05, sup(0.05, 0.42) - 0.02, 0.42), (s * 0.055, sup(0.05, 0.28) - 0.025, 0.28), 0.010, 5), mat("crema"), contorno=False)
    c.aggiungi(*tornio([(0.42, 0.20), (0.46, 0.27), (0.51, 0.25), (0.50, 0.15)], 14)[:1], [[k + 14 * j, (k + 1) % 14 + 14 * j, (k + 1) % 14 + 14 * (j + 1), k + 14 * (j + 1)] for j in range(3) for k in range(14)], mat("senape"), M=Sc(1, 0.85, 1))
    t, M = _testa_cliente(posa, rx=0.345, rz=0.345)
    c.aggiungi(*t.pelle(), mat("pelle_c"), M=M)
    _viso(c, M, t, posa, "pelle_c", occhi=0.125, sopr="rossi", naso=0.036, apre_occhi=1.12)
    for x, z in ((0.17, -0.045), (0.21, -0.075), (0.235, -0.035), (0.185, -0.095)):
        for s in (-1, 1):
            c.aggiungi(*macchia(cerchio(0.010, 5, s * x, z), t.sup, 0.012), mat("rossi"), M=M, contorno=False)
    _calotta(c, mat("rossi"), M, t, -0.10, 1.10, fronte=0.19)
    for i, x in enumerate((-0.15, -0.05, 0.06, 0.16)):        # frangia
        c.aggiungi(*sfera(8, 5, 1.0), mat("rossi"), M=M @ T((x, t.sup(x, 0.21) - 0.012, 0.225)) @ Ry(-22 + 15 * i) @ Sc(0.062, 0.035, 0.085), contorno=False)
    for s in (-1, 1):                                        # codini
        K = M @ T((s * 0.36, 0.04, 0.10))
        c.aggiungi(*ciambella(0.045, 0.022, 8, 5), mat("rosso"), M=K @ Rz(90), contorno=False)
        c.aggiungi(*tubo([(0, 0, 0), (s * 0.10, 0, 0.03), (s * 0.17, 0, -0.10), (s * 0.16, -0.01, -0.26), (s * 0.20, -0.01, -0.36)], [0.035, 0.085, 0.10, 0.075, 0.012], 7), mat("rossi"), M=K)
    return c.contorna(SPESS)


def nonno(posa="bocca_chiusa"):
    """Pelato, sopracciglia folte e gran baffi: quando ha mangiato sono sporchi di schiuma."""
    c = Costruttore()
    sup = _busto(c, "caramello", 1.04, collo="pelle_d")
    c.aggiungi(*macchia([(0, 0.18), (0.10, 0.36), (0.09, 0.47), (-0.09, 0.47), (-0.10, 0.36)], sup, 0.02), mat("crema"), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * x, sup(x, z) - 0.018, z) for x, z in ((0.0, 0.02), (0.01, 0.16), (0.105, 0.35), (0.12, 0.45))], 0.026, 5), mat("cioccolata"), contorno=False)
        c.aggiungi(*pane([(0, 0), (s * 0.10, 0.045), (s * 0.10, -0.045)][::s], 0.04, 0.008), mat("bottiglia"), M=T((0, sup(0, 0.44) - 0.045, 0.435)), contorno=False)
    for z in (0.12, 0.04):
        c.aggiungi(*sfera(6, 4, 0.020), mat("ottone"), M=T((0.035, sup(0.03, z) - 0.02, z)), contorno=False)
    t, M = _testa_cliente(posa, rx=0.33, rz=0.36)
    c.aggiungi(*t.pelle(), mat("pelle_d"), M=M)
    _viso(c, M, t, posa, "pelle_d", bocca_z=-0.195, sopr="crema", naso=0.075)
    for s in (-1, 1):                                        # capelli ai lati, sopracciglia, baffi
        for y, z, k in ((0.10, 0.02, 0.10), (0.02, 0.10, 0.075), (0.16, -0.09, 0.085)):
            c.aggiungi(*ico(1, k), mat("crema", 0.9), M=M @ T((s * 0.315, y, z)))
        dz = 0.028 if posa == "bocca_aperta" else 0.0
        zs = [(0.012, -0.085 + dz), (0.085, -0.090 + dz), (0.175, -0.115 + dz * 0.6), (0.250, -0.075 + dz), (0.275, -0.015 + dz)]
        c.aggiungi(*tubo([(s * x, t.sup(x, z) - 0.045, z) for x, z in zs], [0.040, 0.056, 0.047, 0.026, 0.007], 7), mat("grigio", 0.9), M=M)
        for x, z, k in ((0.05, -0.105, 0.040), (0.12, -0.125, 0.044), (0.19, -0.120, 0.034)):
            c.aggiungi(*ico(1, k), mat("crema", 0.9), M=M @ (T((s * x, t.sup(x, z) - 0.085, z)) if posa == "soddisfatto" else NULLO), contorno=False)
        c.aggiungi(*tubo([(s * (0.115 + dx), t.sup(0.115 + dx, 0.16) - 0.03, 0.175 + (0.05 if posa == "bocca_aperta" else 0.0) - 6 * dx * dx) for dx in (-0.055, 0, 0.06)], [0.018, 0.030, 0.014], 5), mat("crema", 0.9), M=M, contorno=False)
    return c.contorna(SPESS)


CLIENTI = {"signora": signora, "vigile": vigile, "ragazzina": ragazzina, "nonno": nonno}


def bocca(nome="signora"):
    """Centro della bocca spalancata: lì deve arrivare il biscotto."""
    t, M = _testa_cliente("bocca_aperta")
    return M @ Vector((0, t.sup(0, -0.215), -0.215))


def medardo(posa="lucida"):
    """Il barista, dalla vita in su: alto, gilet bordeaux, papillon, strofinaccio in spalla."""
    c = Costruttore()
    camicia, gilet, pelle = mat("crema"), mat("bordeaux"), "pelle_d"
    pr = [(0.0, 0.255), (0.20, 0.245), (0.55, 0.315), (0.80, 0.335), (0.92, 0.27), (0.985, 0.14), (1.0, 0.09)]
    c.aggiungi(*tornio(pr, 16), camicia, M=Sc(1, 0.62, 1))
    pv = [(z, r + 0.036) for z, r in pr[:5]]
    sup = lambda x, z: -0.62 * math.sqrt(max(_r_a([(r, zz) for zz, r in pv], z) ** 2 - x * x, 1e-4))
    # gilet: guscio attorno al busto con la scollatura a V davanti
    seg, v, f = 24, [], []
    for j, k in enumerate((0.0, 0.25, 0.5, 0.75, 1.0)):
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5) / seg - math.pi / 2
            av = abs(((a + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)     # distanza dal davanti
            top = 0.50 + 0.38 * min(1.0, av / 0.55)
            z = top * k
            r = _r_a([(r, zz) for zz, r in pv], z)
            v.append((r * math.cos(a), 0.62 * r * math.sin(a), z))
    for j in range(4):
        for i in range(seg):
            q = (i + 1) % seg
            f.append([j * seg + i, j * seg + q, (j + 1) * seg + q, (j + 1) * seg + i])
    c.aggiungi(v, f, gilet)
    for z in (0.12, 0.26, 0.40):
        c.aggiungi(*sfera(8, 4, 0.020), mat("ottone"), M=T((0, sup(0, z) - 0.006, z)), contorno=False)
    c.aggiungi(*tubo([(0.02, sup(0.02, 0.27) - 0.012, 0.27), (0.09, sup(0.09, 0.22) - 0.012, 0.225), (0.16, sup(0.16, 0.27) - 0.012, 0.27)], 0.008, 4), mat("ottone"), contorno=False)
    c.aggiungi(*tornio([(-0.005, 0.275), (0.10, 0.272)], 16)[:1], [[k, (k + 1) % 16, 16 + (k + 1) % 16, 16 + k] for k in range(16)], mat("noce"), M=Sc(1, 0.63, 1), contorno=False)
    # testa
    sodd, triste = posa == "applaude", posa == "cappello"
    c.aggiungi(*cilindro(10, 0.085, 0.080, 0.22), mat(pelle), M=T((0, 0, 1.05)), contorno=False)
    t = Testa(0.215, 0.215, 0.285, 0.0, 0.06 if sodd else 0.0)
    M = T((0, -0.02, 1.335 - (0.03 if triste else 0))) @ Rx(14 if triste else 0) @ Ry({"lucida": -6, "applaude": 5}.get(posa, 7))
    c.aggiungi(*t.pelle(), mat(pelle), M=M)
    _viso(c, M, t, posa, pelle, occhi=0.080, zo=0.045, bocca_z=-0.155, naso=0.052, apre_occhi=0.8)
    for s in (-1, 1):                                        # baffetti sottili, basette
        c.aggiungi(*tubo([(s * x, t.sup(x, z) - 0.010, z) for x, z in ((0.006, -0.098), (0.055, -0.102), (0.105, -0.092), (0.128, -0.062))], [0.016, 0.018, 0.012, 0.004], 5), mat("espresso"), M=M, contorno=False)
    _calotta(c, mat("espresso"), M, t, -0.03, 1.05, fronte=0.175)
    for s in (-1, 1):                                        # papillon
        c.aggiungi(*pane([(0, -0.02), (s * 0.115, -0.065), (s * 0.115, 0.065), (0, 0.02)][::s], 0.05, 0.010), mat("bottiglia"), M=T((0, -0.165, 0.985)))
    c.aggiungi(*blocco(0.045, 0.06, 0.055, 0.012), mat("bottiglia"), M=T((0, -0.175, 0.985)), contorno=False)
    # strofinaccio sulla spalla
    P = [(0.215, -0.235, 0.60), (0.225, -0.235, 0.78), (0.215, -0.13, 0.93), (0.215, 0.05, 0.955), (0.225, 0.19, 0.85), (0.225, 0.22, 0.70)]
    w, n = 0.085, len(P)
    a = [Vector((x - w, y, z)) for x, y, z in P]
    b = [Vector((x + w, y, z)) for x, y, z in P]
    giu = [Vector((p.x, p.y * 0.93, p.z - 0.018)) for p in a + b]
    v = [tuple(p) for p in a + b + giu]
    f = [[j, n + j, n + j + 1, j + 1] for j in range(n - 1)] + [[2 * n + j, 2 * n + j + 1, 3 * n + j + 1, 3 * n + j] for j in range(n - 1)]
    f += [[j, j + 1, 2 * n + j + 1, 2 * n + j] for j in range(n - 1)] + [[n + j, 3 * n + j, 3 * n + j + 1, n + j + 1] for j in range(n - 1)]
    f += [[0, 2 * n, 3 * n, n], [n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]]
    c.aggiungi(v, f, mat("marmo"))
    for z in (0.64, 0.69):
        c.aggiungi(*blocco(0.172, 0.012, 0.018, 0.003), mat("rosso"), M=T((0.218, -0.238, z)), contorno=False)
    # braccia
    mani = {"lucida": [(-0.115, -0.38, 0.66), (0.075, -0.40, 0.70)], "applaude": [(-0.052, -0.42, 0.80), (0.052, -0.42, 0.82)],
            "cappello": [(-0.10, -0.33, 0.60), (0.335, -0.10, 0.22)]}[posa]
    for i, s in enumerate((-1, 1)):
        A, C = Vector((s * 0.285, 0, 0.86)), Vector(mani[i])
        polo = (s * 1.0, 0.25, -0.45)
        B, C2 = ik(A, C, 0.36, 0.34, polo)
        c.aggiungi(*tubo([A, A.lerp(B, 0.5), B, B.lerp(C2, 0.55)], [0.092, 0.080, 0.072, 0.062], 8), camicia)
        c.aggiungi(*tubo([B.lerp(C2, 0.50), B.lerp(C2, 0.62)], 0.075, 8), camicia)
        c.aggiungi(*tubo([B.lerp(C2, 0.58), C2], [0.045, 0.040], 7), mat(pelle))
        d = (C2 - B).normalized()
        R = Vector((0, 0, 1)).rotation_difference(d if posa != "applaude" else Vector((0, -0.35, 1))).to_matrix().to_4x4()
        k = (0.066, 0.066, 0.072) if posa != "applaude" else (0.040, 0.075, 0.105)
        c.aggiungi(*sfera(8, 6, 1.0), mat(pelle), M=T(C2 + d * 0.03) @ R @ Sc(*k))
    # bicchiere e strofinaccio in mano
    G = T((0.0, -0.47, 0.70)) @ Ry(18) if posa == "lucida" else NULLO
    c.aggiungi(*tornio([(-0.11, 0.0), (-0.11, 0.060), (0.13, 0.088), (0.13, 0.074), (-0.08, 0.050), (-0.08, 0.0)], 12), materiale("bicchiere", "#C7D6DC", rough=0.08, alfa=0.72), M=G, contorno=False)
    c.aggiungi(*tubo([(0.06, -0.02, 0.13), (0.05, -0.06, 0.02), (0.09, -0.05, -0.10), (0.13, 0.0, -0.22)], [0.05, 0.065, 0.055, 0.02], 6, 0.7), mat("marmo"), M=G)
    # bustina da barista: in testa, oppure sul cuore per gli affogati
    K = M @ T((0.0, 0.0, 0.215)) @ Ry(-8) if not triste else T((-0.105, -0.405, 0.665)) @ Rz(8) @ Rx(18)
    base, cima = [], []
    for i in range(16):
        a = 2 * math.pi * i / 16
        base.append((0.232 * math.cos(a), 0.225 * math.sin(a), 0.0))
        cima.append((0.225 * math.cos(a), 0.10 * math.sin(a), 0.155 + 0.03 * math.cos(a) ** 2))
    v, f = anelli_chiusi([base, cima], (True, True))
    c.aggiungi(v, [list(reversed(x)) for x in f], mat("crema"), M=K)
    fa = [[(x * 1.03, y * 1.03, z) for x, y, z in base], [(x * 1.03, y * 0.85, 0.055) for x, y, z in base]]
    v, f = anelli_chiusi(fa)
    c.aggiungi(v, [list(reversed(x)) for x in f], mat("bordeaux"), M=K, contorno=False)
    return c.contorna(SPESS)


# ---------------------------------------------------------------------------
# Bar: mensola, asta, arredi, bancone
# ---------------------------------------------------------------------------
PASSO_POSTI = 0.78     # distanza fra i sei posti sulla mensola


def mensola():
    """Noce con bordo d'ottone e sei posti numerati a pallini. Il piano è a z = 0.62, davanti a y = -0.42."""
    c = Costruttore()
    L = PASSO_POSTI * 6 + 0.16
    c.aggiungi(*blocco(L, 0.84, 0.13, 0.02), mat("noce_chiaro"), M=T((0, 0, 0.555)))
    c.aggiungi(*blocco(L + 0.04, 0.05, 0.085, 0.012), mat("ottone"), M=T((0, -0.43, 0.56)))
    c.aggiungi(*blocco(L - 0.1, 0.60, 0.05, 0.01), mat("noce"), M=T((0, 0.08, 0.47)))
    for i in range(6):
        x = (i - 2.5) * PASSO_POSTI
        c.aggiungi(*tornio([(0.0, 0.25), (0.018, 0.25), (0.024, 0.22), (0.024, 0.0)], 14), mat("bordeaux"), M=T((x, -0.05, 0.62)), contorno=False)
        c.aggiungi(*sfera(8, 4, 0.024), mat("noce"), M=T((x, -0.455, 0.56)) @ Rx(90) @ Sc(1, 1, 0.5), contorno=False)
    for s in (-1, 1):                                        # mensole a ricciolo
        P = curva([(0.30, 0.02), (0.28, 0.24), (0.05, 0.36), (-0.24, 0.44)], 3, chiusa=False)
        c.aggiungi(*tubo([(s * (L / 2 - 0.45), y, z) for y, z in P], 0.035, 6), mat("ottone"))
        c.aggiungi(*blocco(0.12, 0.05, 0.48, 0.015), mat("ottone"), M=T((s * (L / 2 - 0.45), 0.34, 0.24)))
    return c.appoggia().contorna(SPESS)


def _elemento(c, a, b, largo, m):
    a, b = Vector(a), Vector(b)
    d = b - a
    R = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    c.aggiungi(*blocco(largo, largo * 0.8, d.length, 0.012), m, M=T((a + b) / 2) @ R)


PUNTA_ASTA = Vector((-0.46, -0.52, 1.42))     # gancio da cui scende l'elastico, rispetto alla base dell'asta


def asta_snodata():
    """Asta a due bracci con snodi d'ottone, carrucola e gancio: l'elastico scende da PUNTA_ASTA."""
    c = Costruttore()
    m, o = mat("bordeaux"), mat("ottone")
    c.aggiungi(*tornio([(0, 0.17), (0.05, 0.17), (0.09, 0.09), (0.14, 0.06), (0.14, 0)], 12), o)
    A, B, D = Vector((0, 0, 0.12)), Vector((0.20, -0.10, 0.92)), Vector((-0.36, -0.48, 1.58))
    _elemento(c, A, B, 0.085, m)
    _elemento(c, B, D, 0.072, m)
    for p, r in ((B, 0.085), (D, 0.070), (A + Vector((0, 0, 0.03)), 0.075)):
        c.aggiungi(*cilindro(12, r, r, 0.13), o, M=T(p) @ Rx(90))
        c.aggiungi(*cilindro(6, r * 0.45, r * 0.45, 0.17), mat("noce"), M=T(p) @ Rx(90), contorno=False)
    # molla fra i due bracci
    q0, q1 = A.lerp(B, 0.62) + Vector((-0.05, -0.03, 0)), B.lerp(D, 0.36) + Vector((-0.02, 0, -0.05))
    asse = (q1 - q0).normalized()
    n1 = asse.cross(Vector((0, 1, 0))).normalized()
    n2 = asse.cross(n1)
    c.aggiungi(*tubo([q0.lerp(q1, i / 36) + (n1 * math.cos(i * math.pi / 3) + n2 * math.sin(i * math.pi / 3)) * 0.030 for i in range(37)], 0.009, 4), mat("acciaio"), contorno=False)
    # carrucola e gancio
    R = D + Vector((-0.10, -0.04, -0.03))
    c.aggiungi(*tornio([(-0.05, 0.0), (-0.05, 0.115), (-0.018, 0.075), (0.018, 0.075), (0.05, 0.115), (0.05, 0.0)], 14), o, M=T(R) @ Rx(90))
    c.aggiungi(*ciambella(0.032, 0.012, 10, 5), o, M=T(PUNTA_ASTA))
    return c.contorna(SPESS)


def elastico(a, b, giri=None, r=0.024):
    """Elastico intrecciato crema e rosso fra due punti (serve alla scena: nel gioco lo disegna il canvas)."""
    c = Costruttore()
    a, b = Vector(a), Vector(b)
    n = giri or max(4, int((b - a).length / 0.13))
    for i in range(n):
        c.aggiungi(*tubo([a.lerp(b, i / n), a.lerp(b, (i + 1) / n)], r, 6), mat("rosso" if i % 2 else "crema"))
    return c


def zuccheriera():
    c = Costruttore()
    s = lucido("crema", 0.35)
    c.aggiungi(*tornio([(0, 0.20), (0.04, 0.22), (0.07, 0.17), (0.16, 0.30), (0.32, 0.36), (0.46, 0.33), (0.52, 0.28), (0.52, 0)], 16), s)
    c.aggiungi(*anello(0.30, 0.367, 0.36, 0.364, 16), mat("rosso"), contorno=False)
    for i, (x, y, z, g) in enumerate(((-0.12, -0.08, 0.55, 20), (0.10, -0.10, 0.56, -25), (0.0, 0.08, 0.57, 50), (-0.02, -0.03, 0.66, 10), (0.15, 0.08, 0.55, 70), (-0.15, 0.10, 0.55, 5))):
        c.aggiungi(*blocco(0.14, 0.14, 0.13, 0.015), mat("crema", 0.9), M=T((x, y, z)) @ Rz(g) @ Rx(12 * (i % 3)))
    for s_ in (-1, 1):
        c.aggiungi(*tubo([(s_ * x, 0, z) for x, z in ((0.33, 0.42), (0.47, 0.44), (0.50, 0.32), (0.35, 0.24))], 0.030, 6), s)
    # molletta d'ottone infilata
    for d in (-0.035, 0.035):
        c.aggiungi(*tubo([(0.10 + d, -0.02, 0.60), (0.20 + d * 1.6, -0.02, 0.82), (0.27, -0.02, 0.96)], 0.016, 5), mat("ottone"))
    return c.appoggia().contorna(SPESS)


def _cornetto(c, M, k=1.0):
    n = 9
    P, R = [], []
    for i in range(n):
        a = rad(200 + 140 * i / (n - 1))
        P.append((0.17 * k * math.cos(a), 0.10 * k * math.sin(a), 0.06 * k))
        R.append(k * (0.018 + 0.052 * math.sin(math.pi * i / (n - 1)) + (0.008 if i % 2 else 0)))
    c.aggiungi(*tubo(P, R, 7), mat("caramello"), M=M)


def vetrina():
    """Vetrina dei dolci: due ripiani con cornetti, ciambelle e una torta."""
    c = Costruttore()
    o, n = mat("ottone"), mat("noce")
    W, P, H = 1.7, 0.72, 1.25
    c.aggiungi(*blocco(W, P, 0.14, 0.02), n, M=T((0, 0, 0.07)))
    c.aggiungi(*blocco(W, P, 0.10, 0.02), n, M=T((0, 0, H)))
    c.aggiungi(*blocco(W - 0.06, 0.03, H - 0.16, 0.005), mat("bordeaux_scuro"), M=T((0, P / 2 - 0.03, H / 2 + 0.05)), contorno=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.aggiungi(*blocco(0.045, 0.045, H - 0.12, 0.008), o, M=T((sx * (W / 2 - 0.03), sy * (P / 2 - 0.03), H / 2 + 0.02)))
    c.aggiungi(*blocco(W - 0.08, P - 0.10, 0.03, 0.005), mat("marmo"), M=T((0, 0, 0.66)))
    c.aggiungi(*blocco(W - 0.03, 0.03, 0.045, 0.008), o, M=T((0, -P / 2 + 0.02, 0.66)))
    for i in range(3):
        _cornetto(c, T((-0.52 + 0.36 * i, -0.02 + 0.04 * (i % 2), 0.675)) @ Rz(180 + 12 * i), 1.0)
    for i in range(2):                                       # ciambelle glassate
        M = T((0.44 + 0.17 * i, 0.04 - 0.10 * i, 0.745 + 0.0 * i)) @ Rx(90 - 65)
        c.aggiungi(*ciambella(0.085, 0.045, 12, 6), mat("biscotto"), M=M)
        c.aggiungi(*ciambella(0.085, 0.038, 12, 6), mat("rosa" if i else "cioccolata"), M=M @ T((0, -0.016, 0)), contorno=False)
    c.aggiungi(*tornio([(0, 0.0), (0.0, 0.12), (0.03, 0.05), (0.12, 0.04), (0.14, 0.33), (0.16, 0.33), (0.16, 0)], 18), lucido("crema"), M=T((-0.38, 0, 0.14)))
    c.aggiungi(*tornio([(0, 0.27), (0.09, 0.27), (0.09, 0.0)], 18), mat("cioccolata"), M=T((-0.38, 0, 0.30)))
    c.aggiungi(*tornio([(0.09, 0.275), (0.10, 0.285), (0.17, 0.27), (0.18, 0.24), (0.18, 0.0)], 18), mat("crema", 0.8), M=T((-0.38, 0, 0.30)))
    for i in range(8):
        a = 2 * math.pi * i / 8
        c.aggiungi(*ico(1, 0.034), mat("rosso"), M=T((-0.38 + 0.19 * math.cos(a), 0.19 * math.sin(a), 0.50)), contorno=False)
    for i, (x, y) in enumerate(((0.22, -0.10), (0.42, -0.08), (0.62, -0.10), (0.32, 0.10), (0.52, 0.10))):   # pasticcini
        c.aggiungi(*tornio([(0, 0.055), (0.07, 0.082), (0.07, 0)], 10), mat("caramello"), M=T((x, y, 0.14)))
        c.aggiungi(*tornio([(0.06, 0.075), (0.10, 0.055), (0.14, 0.0)], 8), mat("crema" if i % 2 else "rosa"), M=T((x, y, 0.14)), contorno=False)
    c.aggiungi(*blocco(W - 0.10, 0.012, H - 0.20, 0.002), vetro("neve", 0.10), M=T((0, -P / 2 + 0.02, H / 2 + 0.03)), contorno=False)
    return c.appoggia().contorna(SPESS)


H_BANCO = 2.10         # altezza del piano del bancone


def bancone(largo=5.6):
    """Bancone di marmo caldo, pannelli di noce e barra d'ottone. Il piano è a H_BANCO."""
    c = Costruttore()
    n = max(2, round(largo / 1.4))
    c.aggiungi(*blocco(largo, 1.70, 0.20, 0.03), lucido("marmo", 0.3), M=T((0, 0, H_BANCO - 0.10)))
    c.aggiungi(*blocco(largo - 0.02, 1.60, 0.07, 0.012), mat("ottone"), M=T((0, 0, H_BANCO - 0.235)))
    c.aggiungi(*blocco(largo - 0.02, 1.46, H_BANCO - 0.26, 0.02), mat("noce"), M=T((0, 0, (H_BANCO - 0.26) / 2)))
    pw = largo / n
    for i in range(n):
        x = -largo / 2 + pw * (i + 0.5)
        c.aggiungi(*blocco(pw - 0.16, 0.06, 1.24, 0.025), mat("noce_chiaro"), M=T((x, -0.74, 1.08)))
        c.aggiungi(*blocco(pw - 0.40, 0.05, 1.00, 0.03), mat("noce"), M=T((x, -0.765, 1.08)), contorno=False)
        r = [(0, -0.20), (0.13, 0), (0, 0.20), (-0.13, 0)]
        c.aggiungi(*pane(r, 0.04, 0.012), mat("bordeaux"), M=T((x, -0.795, 1.08)), contorno=False)
        c.aggiungi(*sfera(8, 5, 0.05), mat("ottone"), M=T((-largo / 2 + pw * i + 0.04 * (i == 0), -0.98, 0.26)), contorno=False)
    c.aggiungi(*asta((-largo / 2 + 0.01, -0.98, 0.26), (largo / 2 - 0.01, -0.98, 0.26), 0.036, 8), mat("ottone"))
    caso = random.Random(5)                                  # venature e un velo di macchie sul marmo
    for i in range(9):
        x, y = caso.uniform(-largo / 2 + 0.4, largo / 2 - 0.5), caso.uniform(-0.6, 0.6)
        P = [(x + 0.16 * k, y + caso.uniform(-0.05, 0.05), H_BANCO + 0.001) for k in range(4)]
        c.aggiungi(*tubo(P, [0.002, 0.007, 0.006, 0.002], 4), mat("marmo_scuro"), contorno=False)
    return c.contorna(SPESS)


# ---------------------------------------------------------------------------
# Fondali: larghi 5,6 e alti 7,6, parete a y = 0, scuri perché la tazza resti la cosa più luminosa
# ---------------------------------------------------------------------------
LF, HF = 5.6, 7.6


def _parete(c, m, zoccolo, h=2.3, m2=None):
    c.aggiungi(*blocco(LF, 0.16, HF, 0.01), m, M=T((0, 0.08, HF / 2)), contorno=False)
    c.aggiungi(*blocco(LF, 0.10, h, 0.01), zoccolo, M=T((0, -0.03, h / 2)), contorno=False)
    c.aggiungi(*blocco(LF, 0.18, 0.10, 0.02), m2 or mat("noce_chiaro"), M=T((0, -0.05, h)), contorno=False)
    c.aggiungi(*blocco(LF, 0.22, 0.22, 0.03), m2 or mat("noce_chiaro"), M=T((0, -0.05, HF - 0.11)), contorno=False)


def _globo(c, x, z, r=0.30, y=-0.75):
    """Lampada a globo appesa al soffitto."""
    c.aggiungi(*asta((x, y, z + r), (x, y, HF), 0.016, 5), mat("ottone"), contorno=False)
    c.aggiungi(*tornio([(0, 0.13), (0.05, 0.12), (0.11, 0.03), (0.11, 0)], 10), mat("ottone"), M=T((x, y, z + r * 0.92)), contorno=False)
    c.aggiungi(*sfera(14, 9, r), acceso("ambra", 2.2), M=T((x, y, z)), contorno=False)


def _bottiglia(c, x, z, y, col, h=0.62, r=0.09):
    c.aggiungi(*tornio([(0, r), (h * 0.55, r), (h * 0.72, r * 0.38), (h, r * 0.36), (h, 0)], 8), lucido(col), M=T((x, y, z)), contorno=False)
    c.aggiungi(*anello(h * 0.18, r * 1.03, h * 0.42, r * 1.03, 8), mat("marmo_scuro"), M=T((x, y, z)), contorno=False)


def fondale_bar():
    c = Costruttore()
    _parete(c, mat("muro_bar"), mat("noce"), 2.5)
    # scaffali con bottiglie e tazzine
    caso = random.Random(4)
    for z in (4.15, 5.10):
        c.aggiungi(*blocco(3.0, 0.36, 0.07, 0.01), mat("noce_chiaro"), M=T((1.05, -0.18, z)), contorno=False)
        c.aggiungi(*blocco(3.0, 0.02, 0.03, 0.004), mat("ottone"), M=T((1.05, -0.37, z)), contorno=False)
        for i in range(9):
            x = -0.27 + 0.33 * i
            if (i + int(z * 2)) % 4 == 3:
                c.aggiungi(*tornio([(0, 0.05), (0.04, 0.06), (0.16, 0.11), (0.16, 0)], 8), mat("marmo"), M=T((x, -0.2, z + 0.035)), contorno=False)
            else:
                _bottiglia(c, x, z + 0.035, -0.2, caso.choice(["bottiglia", "bordeaux", "caramello", "cioccolata"]), caso.uniform(0.5, 0.72))
    # specchio ovale con cornice d'ottone
    c.aggiungi(*pane(cerchio(0.62, 20, rz=0.85), 0.08, 0.02), mat("ottone"), M=T((-1.65, -0.06, 4.75)), contorno=False)
    c.aggiungi(*pane(cerchio(0.53, 20, rz=0.76), 0.08, 0.01), materiale("specchio", "#6E5546", rough=0.25), M=T((-1.65, -0.08, 4.75)), contorno=False)
    # macchina del caffè cromata, su un mobile
    c.aggiungi(*blocco(3.3, 0.85, 1.55, 0.03), mat("noce"), M=T((-0.9, -0.45, 0.80)), contorno=False)
    c.aggiungi(*blocco(3.4, 0.95, 0.10, 0.02), mat("marmo_scuro"), M=T((-0.9, -0.48, 1.62)), contorno=False)
    X, Z = -1.0, 1.67
    cr = mat("acciaio")
    c.aggiungi(*blocco(2.1, 0.62, 0.16, 0.03), cr, M=T((X, -0.48, Z + 0.10)))
    c.aggiungi(*blocco(1.9, 0.34, 0.75, 0.03), mat("bordeaux"), M=T((X, -0.30, Z + 0.50)))
    c.aggiungi(*pane(curva([(-1.05, 0), (1.05, 0), (1.08, 0.28), (0.9, 0.46), (-0.9, 0.46), (-1.08, 0.28)], 2), 0.66, 0.04), cr, M=T((X, -0.48, Z + 0.80)))
    c.aggiungi(*blocco(2.0, 0.55, 0.05, 0.01), mat("ottone"), M=T((X, -0.48, Z + 1.29)))
    for i in range(5):
        c.aggiungi(*tornio([(0, 0.07), (0.17, 0.13), (0.17, 0)], 8), mat("crema"), M=T((X - 0.76 + 0.38 * i, -0.48, Z + 1.32)), contorno=False)
    for s in (-0.5, 0.5):
        c.aggiungi(*cilindro(10, 0.15, 0.15, 0.16), cr, M=T((X + s, -0.62, Z + 0.72)))
        c.aggiungi(*asta((X + s, -0.70, Z + 0.68), (X + s, -1.0, Z + 0.62), 0.035, 6), mat("espresso"))
        c.aggiungi(*tornio([(0, 0.07), (0.16, 0.12), (0.16, 0)], 8), mat("crema"), M=T((X + s, -0.58, Z + 0.18)), contorno=False)
    c.aggiungi(*pane(cerchio(0.11, 12), 0.05, 0.01), mat("crema"), M=T((X, -0.83, Z + 1.02)), contorno=False)
    c.aggiungi(*blocco(0.014, 0.01, 0.09, 0.002), mat("rosso"), M=T((X + 0.02, -0.865, Z + 1.04)) @ Ry(35), contorno=False)
    # macinacaffè
    c.aggiungi(*blocco(0.36, 0.36, 0.55, 0.05), mat("espresso"), M=T((0.45, -0.45, 1.95)))
    c.aggiungi(*tornio([(0, 0.10), (0.42, 0.25), (0.45, 0.25), (0.50, 0.08), (0.50, 0)], 10), mat("caramello"), M=T((0.45, -0.45, 2.22)))
    # mobile basso a destra con torri di tazzine
    c.aggiungi(*blocco(1.6, 0.6, 1.5, 0.03), mat("noce_chiaro"), M=T((1.85, -0.32, 0.78)), contorno=False)
    for i in range(3):
        for k in range(3 - i % 2):
            c.aggiungi(*tornio([(0, 0.09), (0.05, 0.10), (0.20, 0.17), (0.20, 0)], 8), mat("marmo"), M=T((1.4 + 0.42 * i, -0.35, 1.54 + 0.17 * k)), contorno=False)
    for x, z in ((-1.75, 6.35), (0.0, 6.70), (1.75, 6.35)):
        _globo(c, x, z)
    return c


def _teiera(c, M, col):
    c.aggiungi(*tornio([(0, 0.18), (0.05, 0.24), (0.22, 0.34), (0.40, 0.28), (0.46, 0.16), (0.50, 0.15), (0.55, 0.04), (0.55, 0)], 12), lucido(col), M=M)
    c.aggiungi(*sfera(8, 5, 0.05), mat("ottone"), M=M @ T((0, 0, 0.59)), contorno=False)
    c.aggiungi(*tubo([(-0.30, 0, 0.16), (-0.44, 0, 0.24), (-0.50, 0, 0.42)], [0.07, 0.05, 0.035], 6), lucido(col), M=M)
    c.aggiungi(*tubo([(0.28, 0, 0.38), (0.46, 0, 0.42), (0.48, 0, 0.22), (0.31, 0, 0.13)], 0.030, 6), lucido(col), M=M)


def fondale_te():
    c = Costruttore()
    _parete(c, mat("muro_te"), mat("noce"), 1.9)
    for i in range(9):                                       # carta da parati a righe e fiorellini
        x = -2.55 + 0.64 * i
        c.aggiungi(*blocco(0.20, 0.012, HF - 2.2, 0.002), materiale("riga_te", "#3C5446"), M=T((x, -0.004, (HF + 2.0) / 2)), contorno=False)
        for k in range(5):
            _z = 2.6 + 1.0 * k + 0.5 * (i % 2)
            if _z < HF - 0.3 and i < 8:
                c.aggiungi(*figura(cerchio(0.075, 4, x + 0.32, _z), -0.002, 0.008), materiale("fiore_te", "#8E6E4A"), contorno=False)
    # credenza con il servizio da tè
    c.aggiungi(*blocco(3.5, 0.75, 1.85, 0.05), mat("noce"), M=T((-0.6, -0.40, 0.95)), contorno=False)
    c.aggiungi(*blocco(3.65, 0.85, 0.10, 0.02), mat("noce_chiaro"), M=T((-0.6, -0.42, 1.90)), contorno=False)
    for i in range(3):
        c.aggiungi(*blocco(1.0, 0.04, 1.35, 0.03), mat("noce_chiaro"), M=T((-1.72 + 1.12 * i, -0.79, 0.95)), contorno=False)
        c.aggiungi(*sfera(8, 5, 0.04), mat("ottone"), M=T((-1.35 + 1.12 * i, -0.83, 1.0)), contorno=False)
    c.aggiungi(*tornio([(0, 0.0), (0, 0.62), (0.05, 0.70), (0.05, 0)], 18), mat("ottone"), M=T((-1.0, -0.42, 1.95)) @ Sc(1.35, 0.55, 1), contorno=False)
    _teiera(c, T((-1.25, -0.42, 2.0)) @ Sc(1.15, 1.0, 1.15), "salvia")
    for x in (-0.55, -0.12):
        c.aggiungi(*tornio([(0, 0.08), (0.03, 0.17), (0.04, 0.17), (0.05, 0.08), (0.09, 0.10), (0.22, 0.17), (0.22, 0)], 10), mat("marmo"), M=T((x, -0.45, 2.0)), contorno=False)
    # lampada con le frange
    c.aggiungi(*tornio([(0, 0.17), (0.05, 0.16), (0.10, 0.04), (0.62, 0.035), (0.62, 0)], 10), mat("ottone"), M=T((0.62, -0.42, 1.95)), contorno=False)
    c.aggiungi(*tornio([(0.55, 0.40), (0.62, 0.41), (0.95, 0.20), (0.95, 0)], 14), acceso("ambra", 1.6), M=T((0.62, -0.42, 1.95)), contorno=False)
    # quadri
    for x, z, w, h, col in ((-1.55, 4.5, 1.0, 1.3, "bordeaux"), (-0.15, 4.95, 0.8, 0.8, "bottiglia"), (-0.15, 3.85, 0.8, 0.65, "caramello")):
        c.aggiungi(*blocco(w, 0.08, h, 0.03), mat("ottone"), M=T((x, -0.05, z)), contorno=False)
        c.aggiungi(*blocco(w - 0.16, 0.08, h - 0.16, 0.01), materiale("tela", "#8C7355"), M=T((x, -0.065, z)), contorno=False)
        c.aggiungi(*pane(cerchio(w * 0.24, 12, rz=h * 0.27), 0.03, 0.008), mat(col), M=T((x, -0.11, z - 0.02)), contorno=False)
    # tenda e finestra scura a destra
    c.aggiungi(*blocco(1.35, 0.08, 3.3, 0.02), mat("noce_chiaro"), M=T((1.85, -0.04, 4.35)), contorno=False)
    c.aggiungi(*blocco(1.15, 0.08, 3.1, 0.01), mat("notte"), M=T((1.85, -0.06, 4.35)), contorno=False)
    c.aggiungi(*blocco(0.06, 0.08, 3.1, 0.01), mat("noce_chiaro"), M=T((1.85, -0.08, 4.35)), contorno=False)
    for s, x0 in ((-1, 1.20), (1, 2.40)):
        for k in range(4):
            x = x0 + s * (-0.30 + 0.16 * k)
            c.aggiungi(*tubo([(x, -0.22, 6.2), (x + s * 0.03, -0.22, 4.4), (x + s * 0.12, -0.22, 3.6), (x + s * 0.02, -0.22, 2.4)], [0.10, 0.11, 0.075, 0.12], 6), mat("bordeaux" if k % 2 else "bordeaux_scuro"), contorno=False)
    c.aggiungi(*asta((0.85, -0.22, 6.25), (2.78, -0.22, 6.25), 0.04, 8), mat("ottone"), contorno=False)
    # poltrona a destra in basso
    c.aggiungi(*blocco(1.35, 0.85, 1.0, 0.15), mat("bordeaux_scuro"), M=T((1.95, -0.55, 0.55)), contorno=False)
    c.aggiungi(*blocco(1.35, 0.35, 1.95, 0.16), mat("bordeaux"), M=T((1.95, -0.30, 1.05)), contorno=False)
    _globo(c, -1.9, 6.45, 0.24)
    _globo(c, 0.3, 6.6, 0.24)
    return c


def fondale_rifugio():
    c = Costruttore()
    for i in range(16):                                      # parete di tronchi
        c.aggiungi(*tubo([(-LF / 2, 0.05, 0.24 + 0.475 * i), (LF / 2, 0.05, 0.24 + 0.475 * i)], 0.262, 10), mat("tronco" if i % 2 else "tronco_2"), contorno=False)
    # finestra innevata
    X, Z, W, H = -1.25, 4.45, 1.9, 1.9
    c.aggiungi(*blocco(W + 0.3, 0.20, H + 0.3, 0.03), mat("noce_chiaro"), M=T((X, -0.22, Z)), contorno=False)
    c.aggiungi(*blocco(W, 0.10, H, 0.01), acceso("notte", 0.35), M=T((X, -0.30, Z)), contorno=False)
    c.aggiungi(*pane([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -0.15), (0.55, 0.30), (0.25, -0.05), (-0.25, 0.55), (-0.62, 0.05), (-W / 2, 0.25)], 0.03, 0.004), materiale("montagna", "#566A85"), M=T((X, -0.36, Z)), contorno=False)
    c.aggiungi(*pane([(-0.47, 0.25), (-0.30, 0.14), (-0.20, 0.28), (-0.06, 0.18), (0.04, 0.24), (-0.25, 0.55)], 0.03, 0.004), mat("neve"), M=T((X, -0.385, Z)), contorno=False)
    c.aggiungi(*pane(curva([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -0.62), (0.4, -0.50), (-0.1, -0.68), (-0.6, -0.48), (-W / 2, -0.55)], 1), 0.05, 0.01), mat("neve"), M=T((X, -0.39, Z)), contorno=False)
    caso = random.Random(8)
    for i in range(18):
        c.aggiungi(*ico(1, caso.uniform(0.014, 0.030)), mat("neve"), M=T((X + caso.uniform(-0.9, 0.9), -0.42, Z + caso.uniform(-0.4, 0.9))), contorno=False)
    c.aggiungi(*blocco(0.07, 0.10, H, 0.01), mat("noce_chiaro"), M=T((X, -0.40, Z)), contorno=False)
    c.aggiungi(*blocco(W, 0.10, 0.07, 0.01), mat("noce_chiaro"), M=T((X, -0.405, Z)), contorno=False)
    c.aggiungi(*blocco(W + 0.5, 0.42, 0.10, 0.02), mat("noce_chiaro"), M=T((X, -0.36, Z - H / 2 - 0.15)), contorno=False)
    for i in range(6):                                       # neve sul davanzale
        c.aggiungi(*ico(1, 1.0), mat("neve"), M=T((X - 0.85 + 0.34 * i, -0.42, Z - H / 2 - 0.08)) @ Sc(0.24, 0.13, 0.085 + 0.02 * (i % 2)), contorno=False)
    # stube di maiolica
    S = T((1.45, -0.55, 0))
    c.aggiungi(*blocco(2.1, 1.1, 0.30, 0.04), mat("noce"), M=S @ T((0, 0, 0.15)), contorno=False)
    c.aggiungi(*blocco(1.85, 0.95, 2.35, 0.05), mat("bottiglia"), M=S @ T((0, 0, 1.45)))
    c.aggiungi(*blocco(2.0, 1.05, 0.14, 0.03), mat("ottone"), M=S @ T((0, 0, 2.66)), contorno=False)
    c.aggiungi(*blocco(1.35, 0.75, 1.70, 0.05), mat("bottiglia"), M=S @ T((0, 0.05, 3.55)))
    c.aggiungi(*blocco(1.5, 0.85, 0.14, 0.03), mat("ottone"), M=S @ T((0, 0.05, 4.45)), contorno=False)
    for i in range(3):
        for k in range(3):
            if k != 1 or i != 1:
                c.aggiungi(*blocco(0.50, 0.05, 0.62, 0.03), materiale("piastrella", "#4E6E5D"), M=S @ T((-0.58 + 0.58 * i, -0.49, 0.75 + 0.72 * k)), contorno=False)
    for i in range(2):
        for k in range(2):
            c.aggiungi(*blocco(0.55, 0.05, 0.68, 0.03), materiale("piastrella", "#4E6E5D"), M=S @ T((-0.31 + 0.62 * i, -0.34, 3.15 + 0.78 * k)), contorno=False)
    c.aggiungi(*blocco(0.62, 0.08, 0.66, 0.05), mat("espresso"), M=S @ T((0, -0.50, 1.47)), contorno=False)
    c.aggiungi(*blocco(0.44, 0.08, 0.46, 0.03), acceso("caramello", 1.2), M=S @ T((0, -0.525, 1.47)), contorno=False)
    for x, h in ((-0.12, 0.26), (0.02, 0.36), (0.13, 0.24)):
        c.aggiungi(*pane([(x - 0.07, -0.20), (x + 0.07, -0.20), (x + 0.05, -0.05), (x, -0.20 + h), (x - 0.06, -0.06)], 0.02, 0.004), acceso("ambra", 2.2), M=S @ T((0, -0.58, 1.47)), contorno=False)
    # panca con cuscini e sci appesi
    c.aggiungi(*blocco(2.5, 0.65, 0.14, 0.03), mat("noce_chiaro"), M=T((-1.4, -0.55, 1.0)), contorno=False)
    c.aggiungi(*blocco(2.5, 0.10, 0.9, 0.03), mat("noce_chiaro"), M=T((-1.4, -0.28, 0.5)), contorno=False)
    for x, col in ((-2.2, "bordeaux"), (-1.5, "ottone"), (-0.8, "bordeaux")):
        c.aggiungi(*blocco(0.58, 0.24, 0.55, 0.11), mat(col), M=T((x, -0.45, 1.36)) @ Ry(8), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.09, 0.05, 2.1, 0.02), mat("ottone"), M=T((1.45, -0.32, 6.1)) @ Ry(s * 38), contorno=False)
    # lanterne appese
    for x, z in ((-2.0, 6.55), (0.05, 6.35)):
        c.aggiungi(*asta((x, -0.75, z + 0.3), (x, -0.75, HF), 0.016, 5), mat("espresso"), contorno=False)
        c.aggiungi(*tornio([(0.22, 0.24), (0.34, 0.10), (0.36, 0)], 8), mat("espresso"), M=T((x, -0.75, z)), contorno=False)
        c.aggiungi(*tornio([(-0.24, 0), (-0.24, 0.17), (0.22, 0.20), (0.22, 0)], 8), acceso("ambra", 2.0), M=T((x, -0.75, z)), contorno=False)
    return c


def fondale_treno():
    c = Costruttore()
    _parete(c, mat("bordeaux_scuro"), mat("noce"), 1.9, mat("ottone"))
    for i in range(4):                                       # pannelli di legno
        c.aggiungi(*blocco(1.22, 0.05, 1.45, 0.04), mat("noce_chiaro"), M=T((-2.07 + 1.38 * i, -0.09, 1.0)), contorno=False)
    # grande finestra con le colline di notte
    X, Z, W, H = 0.0, 3.75, 3.9, 2.4
    ang = [(-W / 2, -H / 2 + 0.25), (-W / 2 + 0.25, -H / 2), (W / 2 - 0.25, -H / 2), (W / 2, -H / 2 + 0.25), (W / 2, H / 2 - 0.25), (W / 2 - 0.25, H / 2), (-W / 2 + 0.25, H / 2), (-W / 2, H / 2 - 0.25)]
    c.aggiungi(*pane(sposta(ang, 0.15), 0.16, 0.03), mat("ottone"), M=T((X, -0.05, Z)), contorno=False)
    c.aggiungi(*pane(ang, 0.10, 0.005), acceso("notte", 0.4), M=T((X, -0.10, Z)), contorno=False)
    c.aggiungi(*pane(cerchio(0.24, 14), 0.02, 0.004), acceso("marmo", 0.7), M=T((X + 0.75, -0.16, Z + 0.62)), contorno=False)
    c.aggiungi(*pane(curva([(-1.88, -0.85), (1.88, -0.85), (1.88, -0.05), (1.0, 0.18), (0.2, -0.18), (-0.8, 0.22), (-1.88, -0.10)], 2), 0.02, 0.003), materiale("collina_a", "#31473F"), M=T((X, -0.165, Z)), contorno=False)
    c.aggiungi(*pane([(-1.70, -1.15), (1.70, -1.15), (1.90, -0.92), (1.90, -0.45), (0.9, -0.62), (-0.1, -0.35), (-1.1, -0.62), (-1.90, -0.42), (-1.90, -0.92)], 0.02, 0.003), materiale("collina_b", "#22332E"), M=T((X, -0.185, Z)), contorno=False)
    for x, z in ((-1.2, -0.50), (-0.95, -0.47), (0.35, -0.42), (1.35, -0.42)):
        c.aggiungi(*blocco(0.07, 0.02, 0.07, 0.005), acceso("ambra", 2.0), M=T((X + x, -0.21, Z + z)), contorno=False)
    # tendine raccolte e mantovana
    for s in (-1, 1):
        for k in range(4):
            x = s * (1.98 - 0.17 * k)
            q = s * (1.98 - 0.05 * k)
            c.aggiungi(*tubo([(x, -0.34, 5.05), (x * 0.99, -0.34, 4.2), (q, -0.34, 3.35), (x * 1.0, -0.34, 2.55)], [0.10, 0.105, 0.06, 0.11], 6), mat("marmo_scuro" if k % 2 else "caramello"), contorno=False)
        c.aggiungi(*ciambella(0.16, 0.03, 10, 5), mat("ottone"), M=T((s * 1.95, -0.34, 3.35)) @ Rx(90), contorno=False)
    c.aggiungi(*asta((-2.4, -0.34, 5.12), (2.4, -0.34, 5.12), 0.045, 8), mat("ottone"), contorno=False)
    for i in range(9):
        c.aggiungi(*pane([(-0.24, 0.28), (-0.24, 0.05), (0, -0.10), (0.24, 0.05), (0.24, 0.28)], 0.05, 0.01), mat("bordeaux"), M=T((-1.92 + 0.48 * i, -0.42, 5.02)), contorno=False)
    # soffitto curvo con le nervature e il portabagagli
    for x in (-2.5, -1.25, 0.0, 1.25, 2.5):
        P = [(x, -0.10, 5.6), (x, -0.16, 6.4), (x, -0.45, 7.0), (x, -1.0, 7.45)]
        c.aggiungi(*tubo(P, 0.06, 6), mat("noce_chiaro"), contorno=False)
    for y in (-0.20, -0.45, -0.70):
        c.aggiungi(*asta((-2.75, y, 5.85), (2.75, y, 5.85), 0.024, 6), mat("ottone"), contorno=False)
    for x, w, h, col in ((-1.7, 1.0, 0.55, "caramello"), (-0.55, 0.8, 0.45, "bottiglia"), (1.55, 1.15, 0.6, "cioccolata")):
        c.aggiungi(*blocco(w, 0.45, h, 0.05), mat(col), M=T((x, -0.45, 5.90 + h / 2)), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*blocco(0.07, 0.47, h + 0.01, 0.01), mat("ottone"), M=T((x + s * w * 0.28, -0.45, 5.90 + h / 2)), contorno=False)
    # tavolini apparecchiati e lampade
    for s in (-1, 1):
        c.aggiungi(*blocco(1.7, 0.75, 0.08, 0.02), mat("marmo_scuro"), M=T((s * 1.75, -0.55, 1.85)), contorno=False)
        c.aggiungi(*blocco(1.72, 0.03, 0.42, 0.01), mat("marmo_scuro"), M=T((s * 1.75, -0.92, 1.66)), contorno=False)
        c.aggiungi(*tornio([(0, 0.13), (0.04, 0.12), (0.08, 0.03), (0.40, 0.03), (0.40, 0)], 8), mat("ottone"), M=T((s * 1.35, -0.6, 1.89)), contorno=False)
        c.aggiungi(*tornio([(0.36, 0.26), (0.40, 0.27), (0.66, 0.13), (0.66, 0)], 12), acceso("ambra", 2.0), M=T((s * 1.35, -0.6, 1.89)), contorno=False)
        c.aggiungi(*blocco(0.9, 0.25, 1.5, 0.10), mat("bottiglia"), M=T((s * 2.35, -0.25, 1.35)), contorno=False)
    c.aggiungi(*pane(cerchio(0.27, 14), 0.10, 0.02), mat("ottone"), M=T((0.45, -0.14, 6.45)), contorno=False)
    c.aggiungi(*pane(cerchio(0.21, 14), 0.10, 0.01), mat("marmo"), M=T((0.45, -0.17, 6.45)), contorno=False)
    for g, l in ((0, 0.15), (115, 0.11)):
        c.aggiungi(*blocco(0.022, 0.012, l, 0.003), mat("espresso"), M=T((0.45, -0.23, 6.45)) @ Ry(g) @ T((0, 0, l / 2)), contorno=False)
    return c


FONDALI = {"fondale-bar": fondale_bar, "fondale-te": fondale_te, "fondale-rifugio": fondale_rifugio, "fondale-treno": fondale_treno}
PEZZI = {
    "schiuma": schiuma, "cucchiaino": cucchiaino, "carrellino": carrellino, "zolletta-lapide": lapide, "vapore": vapore,
    "mensola": mensola, "asta-snodata": asta_snodata, "zuccheriera": zuccheriera, "vetrina-dolci": vetrina, "bancone": bancone,
}
# modelli con le pose (shape key): nome -> (funzione della posa, elenco delle pose)
CON_POSE = {
    **{n: (f, POSE_BISCOTTI) for n, f in BISCOTTI.items()},
    **{n: (f, POSE_CLIENTI) for n, f in CLIENTI.items()},
    "medardo": (medardo, POSE_MEDARDO),
    "panna": (panna, list(ALTEZZE_PANNA)),
    "schizzo": ((lambda p: schizzo(int(p[-1]))), POSE_SCHIZZO),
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
    sc.render.resolution_percentage = 50 if PROVA and "--grande" not in sys.argv else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


def lampada(sc, nome, tipo, pos, energia, colore, raggio=0.5, guarda=None):
    """Luce puntiforme (POINT) o pannello (AREA) rivolto verso «guarda»."""
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy, ld.color = energia, lineare(colore)[:3]
    if tipo == "AREA":
        ld.size = raggio
    else:
        ld.shadow_soft_size = raggio
    ob = bpy.data.objects.new(nome, ld)
    ob.location = pos
    if guarda is not None:
        ob.rotation_euler = (Vector(guarda) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(ob)
    return ob


def metti(c, x=0.0, y=0.0, z=0.0, rz=0, k=1.0):
    return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k, k, k))


def prendi(voce):
    """«nome» o «nome:posa» -> Costruttore (tazze intere)."""
    n, _, p = voce.partition(":")
    if n in CON_POSE:
        return CON_POSE[n][0](p or CON_POSE[n][1][0])
    if n in TAZZE:
        return tazza_intera(n)
    return {**PEZZI, **FONDALI}[n]()


def luci_vetrina(sc):
    mondo(sc, "#F2EEE6", 0.62)
    luce("principale", 2.3, "#FFF1DC", direzione=(0.55, 0.75, -0.75), ang=5)
    luce("riempimento", 0.55, "#E9EEF5", direzione=(-0.8, 0.6, -0.2), ang=30)


def render_guarda(voci):
    """Provino: i modelli nominati in fila, da vicino."""
    sc = svuota_scena()
    luci_vetrina(sc)
    x, alto = 0.0, 0.0
    for voce in voci:
        c = prendi(voce)
        a, b = min(p[0] for p in c.v), max(p[0] for p in c.v)
        metti(c, x - a)
        x += b - a + 0.12
        alto = max(alto, max(p[2] for p in c.v))
        print(voce, "triangoli", c.triangoli(), "alto %.2f largo %.2f" % (max(p[2] for p in c.v), b - a))
    p = Costruttore()
    p.aggiungi(*scatola(200, 200, 0.1), materiale("vetrina_fondo", "#CFC9BE", rough=1.0), M=T((0, 0, -0.052)), contorno=False)
    oggetto(p.mesh("piano"))
    L = x + 0.1
    h = alto * 1.12 + 0.35
    b = Vector((x / 2 - 0.06, 0, alto / 2 - 0.05))
    camera(sc, b + Vector((0, -math.cos(rad(12)), math.sin(rad(12)))) * 40, b, orto=max(L, h))
    w = 1400 if L > h else int(1400 * L / h)
    rendi(sc, os.path.join(USCITA, "provino.png"), w, int(w * h / L))


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali, su ripiani neutri
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    luci_vetrina(sc)
    LARGO = 17.4
    c = Costruttore()
    c.aggiungi(*scatola(80, 0.1, 80), materiale("vetrina_fondo", "#D9D3C8", rough=1.0), M=T((0, 1.75, 0)), contorno=False)
    oggetto(c.mesh("parete"))

    def ripiano(z, prof=1.6):
        r = Costruttore()
        r.aggiungi(*blocco(LARGO - 0.4, prof + 0.7, 0.10, 0.02), materiale("vetrina_ripiano", "#EFEAE0", rough=0.9), M=T((0, 1.75 - (prof + 0.7) / 2, -0.055)), contorno=False)
        oggetto(r.mesh("ripiano"), T((0, 0, z)))

    def fila(voci, z, prof=1.6, y=0.0, margine=0.35):
        """Distribuisce i modelli su tutta la larghezza, con lo stesso spazio fra l'uno e l'altro."""
        ripiano(z, prof)
        pezzi = []
        for v in voci:
            v, k = v if isinstance(v, tuple) else (v, 1.0)
            m = prendi(v)
            xs = [q[0] * k for q in m.v]
            pezzi.append((m, k, min(xs), max(xs), v))
        libero = LARGO - 2 * margine - 0.4 - sum(b - a for _, _, a, b, _ in pezzi)
        assert libero > 0, ("fila troppo lunga", voci, libero)
        s = libero / (len(pezzi) - 1)
        x = -LARGO / 2 + 0.2 + margine
        for m, k, a, b, v in pezzi:
            zz = z + (0.16 if v == "schizzo:fase_4" else 0.0)
            metti(m, x - a, y, zz - min(q[2] for q in m.v) * k if v in FONDALI else z, 0, k)
            x += b - a + s

    nomi = list(BISCOTTI)
    fila([(n, 0.47) for n in FONDALI] + [("medardo:" + p, 1.35) for p in POSE_MEDARDO], 12.95, y=0.6)
    fila([(n + ":" + p, 1.24) for n in nomi[:3] for p in POSE_BISCOTTI], 11.10)
    fila([(n + ":" + p, 1.24) for n in nomi[3:] for p in POSE_BISCOTTI], 9.25)
    fila([(n + ":" + p, 1.17) for n in CLIENTI for p in POSE_CLIENTI], 7.20)
    fila(list(TAZZE) + ["schiuma", "carrellino"], 5.30)
    fila(["panna:" + p for p in ALTEZZE_PANNA] + ["cucchiaino", "zolletta-lapide"] + ["schizzo:" + p for p in POSE_SCHIZZO] + ["vapore", "zuccheriera", "asta-snodata"], 3.05)
    fila([("bancone", 0.95), "mensola", "vetrina-dolci"], 0.35)
    alz = 10
    b = Vector((0, 0, 8.05))
    camera(sc, b + Vector((0, -math.cos(rad(alz)), math.sin(rad(alz)))) * 60, b, orto=LARGO - 0.1)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def inzuppato(quota):
    """Materiale del frollino bagnato fino alla quota (nella scena: nel gioco il colore lo stende il canvas)."""
    def cambia(m):
        n = m.copy()
        nt = n.node_tree
        bs = nt.nodes.get("Principled BSDF")
        col = tuple(bs.inputs["Base Color"].default_value)
        geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
        mr, mix = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = quota - 0.09, quota + 0.02
        mix.data_type = "RGBA"
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
        s = lineare("#8F4A1A")
        mix.inputs[6].default_value = (col[0] * 0.2 + s[0] * 0.8, col[1] * 0.2 + s[1] * 0.8, col[2] * 0.2 + s[2] * 0.8, 1)
        mix.inputs[7].default_value = col
        nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
        return n
    return cambia


def render_scena():
    """Il frollino è nel cappuccino fino alla cintura: corda tesa, schizzo, gli altri aspettano sulla mensola,
    il nonno a bocca spalancata è pronto a mangiarlo."""
    sc = svuota_scena()
    mondo(sc, "#6A4A38", 0.36)
    X0 = -0.39                                               # la verticale del salto
    ZT = 0.0                                                 # piano del bancone
    metti(bancone(6.6), 0, -0.22, ZT - H_BANCO)
    metti(fondale_bar(), 0.15, 2.9, ZT - 1.55, 0, 1.06)
    # tazza e biscotto immerso fino alla cintura
    liv = TAZZE["tazza-cappuccino"]["livello"]
    for p in ("dietro", "liquido", "davanti"):
        metti(tazza("tazza-cappuccino", p), X0, 0, ZT)
    zb = ZT + liv - cintura("frollino")
    b = biscotto("frollino", "tuffo")
    cambia = inzuppato(ZT + liv + 0.01)
    b.mats = [cambia(m) if m.name in ("frollino", "biscotto", "frollino_scuro") else m for m in b.mats]
    metti(b, X0, 0, zb)
    s = schizzo(2)                                           # la metà davanti della corona coprirebbe il biscotto
    n = s.mats.index(lucido("caffellatte", 0.3))
    tieni = [i for i, fa in enumerate(s.f) if s.m[i] != n or sum(s.v[j][1] for j in fa) / len(fa) > -0.02
             or max(math.hypot(s.v[j][0], s.v[j][1]) for j in fa) > 0.62]
    s.f, s.m, s.bordo = [s.f[i] for i in tieni], [s.m[i] for i in tieni], [s.bordo[i] for i in tieni]
    metti(s, X0, 0.0, ZT + liv - 0.02, 8, 0.98)
    # mensola in alto, con il posto vuoto di chi è saltato
    ZM = 3.62
    metti(mensola(), 0, 0.62, ZM - 0.62)
    fila = [(-2.5, "savoiardo", "pronto"), (-1.5, "occhio-di-bue", "pronto"), (0.5, "zenzero", "pronto"), (1.5, "wafer", "pronto"), (2.5, "cantuccio", "pronto")]
    for i, n, p in fila:
        metti(biscotto(n, p), i * PASSO_POSTI, 0.42, ZM + 0.024, 0, 0.9)
    base = Vector((X0, 0.66, ZM)) - Vector((PUNTA_ASTA.x, 0, 0))
    y_corda = 0.0
    metti(asta_snodata(), base.x, y_corda - PUNTA_ASTA.y, ZM)
    a = attacco("frollino") + Vector((X0, 0, zb))
    metti(elastico(Vector((X0, y_corda, ZM + PUNTA_ASTA.z)), a))
    # il cliente aspetta a destra, Medardo applaude dietro il bancone
    metti(nonno("bocca_aperta"), 1.66, 0.15, ZT, -34, 1.18)
    metti(medardo("applaude"), -1.48, 1.45, ZT - 0.20, 20, 1.22)
    metti(zuccheriera(), -1.80, -0.10, ZT, 0, 0.80)
    metti(lapide(), 0.86, -0.35, ZT, -8, 0.9)
    for dx, dy, k in ((-0.52, 0.55, 0.9), (0.42, 0.6, 1.1)):
        metti(vapore(), X0 + dx, dy, ZT + 1.05, 0, k)
    # luce bassa e ambrata da sinistra, controluce dai globi, un pannello sulla tazza
    lampada(sc, "chiave", "AREA", (-4.6, -4.2, 2.6), 430, "#FFCB8A", 1.8, (0.1, 0.2, 1.2))
    lampada(sc, "tazza", "AREA", (-0.6, -4.6, 3.0), 125, "#FFE9CC", 1.2, (X0, 0, 0.5))
    lampada(sc, "mensola", "AREA", (1.2, -5.2, 5.6), 170, "#FFDDB0", 2.2, (0.2, 0.4, 4.0))
    lampada(sc, "bordo", "AREA", (3.4, 1.6, 3.2), 90, "#FFB35C", 1.2, (0.6, 0.2, 0.7))
    lampada(sc, "globi", "POINT", (0.2, 1.7, 4.7), 34, "#FFC46B", 0.5)
    guarda = Vector((0, 0, 1.92))
    cam = camera(sc, guarda + Vector((0, -math.cos(rad(7)), math.sin(rad(7)))) * 17, guarda, lente=100)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = 2 * math.atan(8.6 / 2 / 17)
    cam.data.dof.use_dof = True                              # il fondo sfocato tiene l'occhio sulla tazza
    cam.data.dof.focus_distance = 16.8
    cam.data.dof.aperture_fstop = 0.16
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
    for nome, f in {**PEZZI, **FONDALI}.items():
        pulisci_oggetti()
        con_shape_key(nome, f(), None)
        rep[nome] = esporta(nome)
    for nome in TAZZE:                                       # tre oggetti: guscio dietro, liquido, parete davanti
        pulisci_oggetti()
        for p in ("dietro", "liquido", "davanti"):
            con_shape_key(p, tazza(nome, p), None)
        rep[nome] = esporta(nome)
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
    sc = nuova_scena()
    if PROVA:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = 2
    if GUARDA:
        render_guarda(GUARDA.split(","))
        return
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if SOLO == "glb" or (SOLO is None and not SOLO_RENDER):
        esporta_tutto()


if __name__ == "__main__":
    main()
