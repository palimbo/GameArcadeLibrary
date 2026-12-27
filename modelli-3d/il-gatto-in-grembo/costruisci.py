"""
Il Gatto in Grembo - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb   # un passo solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
La camera del gioco guarda verso +Y e in basso di 55 gradi (INCLINAZIONE), senza prospettiva:
+X è la destra dello schermo, +Y il fondo della stanza, +Z l'altezza. Origine alla base, al centro
della pianta; per le stanze è a metà del bordo davanti, sul pavimento; per la mano è al centro del
palmo (dita verso +Y); per l'orecchio è l'attaccatura. Schermo verticale 360 x 640 = 5,2 x 9,24 unità.

Per il passo degli sprite:
    gatto(posa, orecchio=True)   -> Budino nelle POSE_GATTO; orecchio=False toglie l'orecchio destro
    orecchio()                   -> l'orecchio destro da solo; ATTACCO_ORECCHIO[posa] è la sua matrice
    mano(posa)                   -> la mano di gomma, POSE_MANO
    braccio_sinistro(posa)       -> il braccio che accarezza, POSE_BRACCIO (origine della poltrona)
    seduta(posa_gatto, posa_braccio) -> poltrona, persona, gatto e braccio già montati
    FACCENDE[nome]()             -> oggetti della lista, col filo di luce sul bordo
    OSTACOLI[nome](caduto)       -> oggetti rumorosi in piedi e caduti     topo(posa)
    MOBILI[nome]()               -> mobili da girare                       tavolino()
    STANZE[nome](W, D)           -> stanza a scatola di qualunque misura   luci_stanza(sc, nome, W, D)
    manica(punti)                -> manica a righe lungo un percorso (nel gioco la disegna il canvas)

Le pose hanno la stessa topologia, così nei .glb diventano shape key (morph target).
Stile: facce piatte, palette «Sera di pioggia in poltrona», contorno scuro sottile; sugli oggetti
da prendere il contorno è chiaro. Il rosso #FF4D4D c'è solo nel cerchio del rumore.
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

CAMPIONI = 12 if PROVA else 48
INCLINAZIONE = 55
rad = math.radians

# Palette «Sera di pioggia in poltrona»
COL = {
    "finestra": "#2D4262", "ardesia": "#475872", "noce": "#7A5238", "muschio": "#5E7A4C",
    "ocra": "#C28F3E", "ambra": "#F4C67A", "crema": "#F1E3C6", "mattone": "#C8553D",
    "gatto": "#E08A3C", "turchese": "#4F8C8A", "lavanda": "#9C93AE", "ombra": "#231F2B",
    "rumore": "#FF4D4D",
    # derivati
    "righe": "#B9622A", "rosa": "#E59A94", "pelle": "#E2B08C", "pelle_scura": "#CF9672",
    "bordeaux": "#7A2436", "bordeaux_scuro": "#561827", "ottone": "#C79A45", "noce_scuro": "#573826",
    "noce_chiaro": "#94694A", "muschio_scuro": "#48603B", "muschio_chiaro": "#7C9A66", "salvia": "#9DB08E",
    "salvia_chiaro": "#B4C2A2", "coccio": "#B4653F", "terra": "#4A3428", "foglia": "#5F8F52",
    "foglia_scura": "#467043", "grigio": "#8E8C96", "ferro": "#4A4854", "lavanda_scuro": "#756C88",
    "turchese_chiaro": "#79B0AA", "pioggia": "#8FB0D0", "lampo": "#E6F0FF", "fuoco": "#FF9A3D",
    "ocra_scuro": "#A67831", "ocra_chiaro": "#D0A156", "biscotto": "#D79B55", "muro_salotto": "#6C6A7E",
    "muro_cucina": "#8A9A8C", "asse": "#8A6243", "asse_scura": "#74503A", "mattoncino": "#8C5445",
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


def materiale_contorno_render(tinta="ombra"):
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno_" + tinta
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
    em.inputs["Color"].default_value = lineare(tinta)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare(tinta)
    _MAT[nome] = m
    return m


def materiale_contorno_glb(tinta="ombra"):
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb_" + tinta, tinta, rough=1.0, emis=0.0 if tinta == "ombra" else 0.6)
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

    def contorna(self, spess=0.016, tinta="ombra"):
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
        # dove la mesh è degenere lo spessore «even» esplode in lunghe punte: si limita lo spostamento
        for i in range(len(uso), len(vs)):
            o = Vector(self.v[uso[(i - len(uso)) % len(uso)]])
            d = vs[i] - o
            if d.length > spess * 2.0:
                vs[i] = o + d.normalized() * spess * (1.0 if d.length > spess * 6 else 2.0)
        vs = [tuple(p) for p in vs]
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
        self.aggiungi(vs2, fs2, materiale_contorno_render(tinta), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            if per_glb and m.name.startswith("contorno_"):
                m = materiale_contorno_glb(m.name[9:])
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


def blocco(sx, sy, sz, b=0.03, seg=1):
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
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=0.5, affect="EDGES")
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


def fascia(z0, r0, z1, r1, seg=10):
    """Fascetta ad anello un poco sollevata, senza tappi."""
    return anello(z0, r0, z1, r1, seg)


def nastro(p, l, z):
    """Striscia piatta larga l lungo i punti (x, y) di p, a quota z (cuciture, righe, disegni)."""
    pts = [Vector(q) for q in p]
    n = len(pts)
    v, f = [], []
    for i in range(n):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        q = Vector((-d.y, d.x)) * l / 2
        v += [(pts[i].x - q.x, pts[i].y - q.y, z), (pts[i].x + q.x, pts[i].y + q.y, z)]
    for i in range(n - 1):
        f.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1])
    return v, f


def curva(punti, passi=6):
    """Catmull-Rom per i punti dati (estremi compresi)."""
    P = [Vector(p) for p in punti]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(passi):
            t = k / passi
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def fiore(c, M, r=0.09, col="crema", cuore="ocra", petali=5):
    """Fiorellino della stoffa: petali piatti e bottone, nel piano xy di M, sporgente verso +Z."""
    for i in range(petali):
        c.aggiungi(*cilindro(6, r * 0.42, None, 0.012), mat(col, 0.95), M=M @ Rz(360 * i / petali) @ T((r * 0.62, 0, 0.004)), contorno=False)
    c.aggiungi(*cilindro(6, r * 0.36, None, 0.02), mat(cuore, 0.95), M=M @ T((0, 0, 0.006)), contorno=False)


# ---------------------------------------------------------------------------
# BUDINO
# ---------------------------------------------------------------------------
POSE_GATTO = ["dorme", "sogna", "orecchio_dritto", "fessura", "mezzi_aperti", "sveglio", "offeso", "beato"]
R_TESTA = (0.315, 0.265, 0.255)            # semiassi della testa


def _cerchio_spina(a0, a1, n, r, z0, z1):
    out = []
    for i in range(n):
        a = rad(a0 + (a1 - a0) * i / (n - 1))
        out.append((r * math.cos(a) + 0.02, r * 0.88 * math.sin(a), z0 + (z1 - z0) * i / (n - 1)))
    return out


def _dati_gatto(posa):
    """Spina (dal sedere al petto), raggi, verso della pancia, testa (posto, giro, alza, piega), coda,
    zampe (attacco, piede), cosce, apertura degli occhi, orecchie (apre, avanti, lunghezza) sinistra e destra."""
    d = dict(spina=_cerchio_spina(-78, 165, 7, 0.285, 0.27, 0.27), raggi=[0.225, 0.275, 0.29, 0.29, 0.285, 0.265, 0.22],
             schiaccia=0.95, pancia=(-1, 0, 0), testa=((-0.235, -0.285, 0.36), -14, -30, -9),
             coda=[(0.16, -0.36, 0.13), (0.36, -0.44, 0.10), (0.16, -0.565, 0.09), (-0.10, -0.60, 0.085), (-0.33, -0.60, 0.085), (-0.50, -0.50, 0.09)],
             zampe=[((-0.36, -0.05, 0.22), (-0.50, -0.36, 0.17)), ((-0.12, -0.12, 0.20), (0.06, -0.44, 0.22)),
                    ((0.10, -0.2, 0.15), (0.12, -0.30, 0.10)), ((0.2, -0.2, 0.15), (0.2, -0.3, 0.10))],
             cosce=[(0.24, -0.24, 0.26), (0.18, -0.10, 0.22), (0.02, 0.0, 0.36)], occhi=0.0, arco=-1, orecchie=((22, -8, 0.92), (22, -8, 0.92)), bocca=0.0)
    if posa == "orecchio_dritto":
        d.update(orecchie=((40, -26, 0.85), (-6, 16, 1.85)))
    elif posa == "fessura":
        d.update(occhi=0.38, orecchie=((24, -6, 0.95), (-2, 12, 1.6)), testa=((-0.235, -0.285, 0.38), -10, -32, -5))
    elif posa == "mezzi_aperti":
        d.update(occhi=0.62, orecchie=((8, 6, 1.18), (8, 6, 1.18)), testa=((-0.22, -0.28, 0.45), -6, -34, 0))
    elif posa == "beato":
        d.update(arco=1, testa=((-0.02, -0.37, 0.36), 0, -34, 0), orecchie=((26, -8, 0.95), (26, -8, 0.95)), bocca=1.0,
                 coda=[(0.16, -0.32, 0.13), (0.40, -0.36, 0.10), (0.52, -0.42, 0.09), (0.46, -0.52, 0.085), (0.34, -0.57, 0.085), (0.22, -0.60, 0.09)],
                 zampe=[((-0.30, -0.1, 0.2), (-0.20, -0.58, 0.09)), ((0.1, -0.15, 0.2), (0.12, -0.60, 0.09)),
                        ((0.10, -0.2, 0.15), (0.12, -0.30, 0.10)), ((0.2, -0.2, 0.15), (0.2, -0.3, 0.10))])
    elif posa == "sogna":
        # sul fianco, la pancia verso di noi e le quattro zampe che corrono
        d.update(spina=[(0.40, 0.05, 0.25), (0.31, 0.10, 0.26), (0.18, 0.15, 0.27), (0.03, 0.16, 0.27), (-0.12, 0.14, 0.26), (-0.25, 0.09, 0.25), (-0.34, 0.03, 0.25)],
                 raggi=[0.17, 0.245, 0.275, 0.285, 0.27, 0.235, 0.19], pancia=(0, -1, 0.25),
                 testa=((-0.47, -0.03, 0.31), 4, -34, -24),
                 coda=[(0.46, 0.10, 0.2), (0.60, 0.20, 0.14), (0.70, 0.12, 0.10), (0.72, -0.04, 0.09), (0.66, -0.18, 0.09), (0.70, -0.32, 0.10)],
                 zampe=[((-0.22, -0.08, 0.27), (-0.40, -0.52, 0.22)), ((-0.12, -0.08, 0.18), (-0.06, -0.60, 0.10)),
                        ((0.26, -0.08, 0.27), (0.12, -0.50, 0.24)), ((0.34, -0.06, 0.18), (0.50, -0.55, 0.10))],
                 cosce=[(0.30, -0.05, 0.27), (0.32, -0.02, 0.20), (0.0, 0.16, 0.27)], orecchie=((14, -12, 0.95), (28, 6, 1.0)), bocca=1.0)
    elif posa == "sveglio":
        # la gobba dello stiracchiarsi, coda a punto interrogativo, occhi spalancati
        d.update(spina=[(0.36, 0.06, 0.40), (0.29, 0.08, 0.55), (0.17, 0.09, 0.67), (0.02, 0.09, 0.71), (-0.13, 0.08, 0.66), (-0.25, 0.05, 0.55), (-0.32, 0.02, 0.44)],
                 raggi=[0.16, 0.195, 0.205, 0.21, 0.205, 0.19, 0.16], schiaccia=1.0, pancia=(0.6, 0, -1),
                 testa=((-0.44, -0.17, 0.52), -8, -26, 0),
                 coda=[(0.42, 0.10, 0.50), (0.56, 0.14, 0.62), (0.62, 0.15, 0.80), (0.56, 0.15, 0.97), (0.42, 0.14, 1.02), (0.36, 0.12, 0.93)],
                 zampe=[((-0.30, -0.10, 0.38), (-0.36, -0.26, 0.05)), ((-0.20, 0.12, 0.40), (-0.14, 0.0, 0.05)),
                        ((0.32, -0.06, 0.38), (0.26, -0.22, 0.05)), ((0.36, 0.16, 0.38), (0.45, 0.06, 0.05))],
                 cosce=[(0.33, -0.04, 0.36), (0.36, 0.15, 0.36), (0.02, 0.09, 0.70)], occhi=1.0, orecchie=((10, 6, 1.22), (10, 6, 1.22)))
    elif posa == "offeso":
        # seduto di spalle, naso per aria: si vede solo una guancia
        d.update(spina=[(0, -0.06, 0.20), (0, -0.08, 0.30), (0, -0.06, 0.42), (0, -0.02, 0.54), (0, 0.03, 0.66), (0, 0.07, 0.76), (0, 0.10, 0.84)],
                 raggi=[0.34, 0.385, 0.375, 0.34, 0.29, 0.24, 0.19], schiaccia=0.95, pancia=(0, 1, 0),
                 testa=((0.0, 0.11, 0.98), 146, -14, 0),
                 coda=[(0.12, -0.36, 0.12), (0.34, -0.44, 0.09), (0.55, -0.36, 0.085), (0.66, -0.20, 0.09), (0.70, -0.03, 0.10), (0.62, 0.10, 0.12)],
                 zampe=[((-0.12, 0.2, 0.4), (-0.12, 0.38, 0.05)), ((0.12, 0.2, 0.4), (0.12, 0.38, 0.05)),
                        ((-0.22, 0.0, 0.2), (-0.30, 0.26, 0.05)), ((0.22, 0.0, 0.2), (0.30, 0.26, 0.05))],
                 cosce=[(-0.25, 0.02, 0.2), (0.25, 0.02, 0.2), (0, -0.06, 0.4)], orecchie=((38, -26, 0.95), (38, -26, 0.95)))
    return d


def _testa_gatto(posa):
    p, giro, alza, piega = _dati_gatto(posa)["testa"]
    return T(p) @ Rz(giro) @ Rx(alza) @ Ry(piega)


def _viso(x, z, fuori=0.0):
    """Punto della superficie della testa davanti (-Y) alla quota z e larghezza x."""
    a, b, h = R_TESTA
    k = max(1 - (x / a) ** 2 - (z / h) ** 2, 0.0)
    return Vector((x, -b * math.sqrt(k) - fuori, z))


def _sommo(x, y, fuori=0.0):
    a, b, h = R_TESTA
    return Vector((x, y, h * math.sqrt(max(1 - (x / a) ** 2 - (y / b) ** 2, 0.0)) + fuori))


def _un_orecchio(c, M, s):
    """Orecchio a punta, base nell'origine, rosa davanti (-Y). s = -1 sinistro, 1 destro."""
    l, h, p = 0.108, 0.215, 0.055
    base = [(-l, 0.0, -0.05), (0, -p, -0.04), (l, 0.0, -0.05), (0, p, -0.05)]
    meta = [(-l * 0.72, 0.0, h * 0.5), (0, -p * 0.35, h * 0.5), (l * 0.72, 0.0, h * 0.5), (0, p * 0.9, h * 0.5)]
    v = base + meta + [(s * 0.018, 0.0, h)]
    f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8], [3, 2, 1, 0]]
    c.aggiungi(v, f, mat("gatto", 0.85), M=M)
    q = 0.007
    v = [(-l * 0.66, -0.024 - q, 0.0), (0, -p - q + 0.004, 0.0), (l * 0.66, -0.024 - q, 0.0),
         (-l * 0.46, -0.014 - q, h * 0.5), (0, -p * 0.35 - q, h * 0.5), (l * 0.46, -0.014 - q, h * 0.5), (s * 0.014, -q, h * 0.84)]
    c.aggiungi(v, [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 6], [4, 5, 6]], mat("rosa", 0.85), M=M, contorno=False)


def _attacco(posa, s):
    apre, avanti, lungo = _dati_gatto(posa)["orecchie"][0 if s < 0 else 1]
    return _testa_gatto(posa) @ T((s * 0.175, 0.015, 0.195)) @ Ry(s * apre) @ Rx(avanti) @ Sc(1.0, 1.0, lungo)


ATTACCO_ORECCHIO = {p: _attacco(p, 1) for p in POSE_GATTO}


def orecchio():
    """L'orecchio destro da solo, da ruotare attorno all'attaccatura (origine)."""
    c = Costruttore()
    _un_orecchio(c, Matrix.Identity(4), 1)
    return c.contorna(0.013)


def gatto(posa="dorme", orecchio=True, parte=None, cambia=None):
    """parte: None = tutto, "corpo" = senza la testa, "testa" = solo la testa (per gli sprite a pezzi, stessa origine).
    cambia: dizionario che ritocca i dati della posa (zampe che corrono, zampata)."""
    c = Costruttore()
    d = _dati_gatto(posa)
    d.update(cambia or {})
    ro, sc, cr, ne = mat("gatto", 0.85), mat("righe", 0.85), mat("crema", 0.85), mat("ombra", 0.4)
    # corpo: anelli lungo la spina, col riferimento che tiene conto di dove sta la pancia
    pts, rr = [], []
    passi = (0.0, 0.62)
    for i in range(6):
        a, b = Vector(d["spina"][i]), Vector(d["spina"][i + 1])
        for t_ in passi:
            pts.append(a.lerp(b, t_))
            rr.append(d["raggi"][i] + (d["raggi"][i + 1] - d["raggi"][i]) * t_)
    pts.append(Vector(d["spina"][-1]))
    rr.append(d["raggi"][-1])
    n, lati = len(pts), 12
    v, f, mm = [], [], []
    B0 = -Vector(d["pancia"])
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if posa in ("dorme", "orecchio_dritto", "fessura", "mezzi_aperti", "beato"):
            B0 = t.cross(Vector((0, 0, 1)))                # nella ciambella la schiena sta in fuori
        B = (B0 - t * B0.dot(t)).normalized()
        N = B.cross(t)
        for k in range(lati):
            a = 2 * math.pi * (k + 0.5) / lati
            v.append(tuple(pts[i] + (N * math.cos(a) * d["schiaccia"] + B * math.sin(a)) * rr[i]))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
            pancia = k in (7, 8, 9)
            mm.append(2 if pancia else 1 if i % 2 == 1 and k not in (6, 10) else 0)
    v += [tuple(pts[0] + (pts[0] - pts[1]).normalized() * rr[0] * 0.42), tuple(pts[-1] + (pts[-1] - pts[-2]).normalized() * rr[-1] * 0.42)]
    for k in range(lati):
        f.append([(k + 1) % lati, k, n * lati])
        f.append([(n - 1) * lati + k, (n - 1) * lati + (k + 1) % lati, n * lati + 1])
        mm += [0, 2]
    c.aggiungi(v, f, ro)
    c.mats += [sc, cr]
    c.m = mm
    # coda a righe con la punta crema
    pc = curva(d["coda"], 2)
    v, f = tubo(pc, [0.095, 0.095, 0.095, 0.092, 0.09, 0.088, 0.085, 0.082, 0.078, 0.07, 0.045], 7)
    for k, m_ in enumerate((ro, ro, sc, ro, sc, ro, sc, ro, cr, cr)):
        c.aggiungi(v, f[k * 7:(k + 1) * 7] + ([f[-2]] if k == 0 else [f[-1]] if k == 9 else []), m_)
    # cosce, il cuscinetto che chiude il buco della ciambella, zampe coi calzini
    for i, p in enumerate(d["cosce"]):
        cuscino = i == 2 and posa in ("dorme", "orecchio_dritto", "fessura", "mezzi_aperti", "beato")
        # largo e basso, copre i contorni che si incrociano in mezzo alla ciambella
        M = T((0.02, 0.0, 0.43)) @ Sc(1.40, 1.40, 0.80) if cuscino else T(p)
        c.aggiungi(*sfera(8, 6, 0.17), ro, M=M, contorno=i != 2)
    for a, b in d["zampe"]:
        a, b = Vector(a), Vector(b)
        m = a.lerp(b, 0.55) + Vector((0, 0, 0.02))
        c.aggiungi(*tubo([a, m, b], [0.095, 0.078, 0.07], 7), ro)
        c.aggiungi(*sfera(8, 5, 0.085), cr, M=T(b + (b - a).normalized() * 0.02) @ Sc(1, 1.1, 0.82))
    if parte == "corpo":
        return c.contorna(0.016)
    if parte == "testa":
        c = Costruttore()
    # testa, guance, muso
    Mt = _testa_gatto(posa)
    c.aggiungi(*sfera(14, 9, 1.0), ro, M=Mt @ Sc(*R_TESTA))
    for s in (-1, 1):
        c.aggiungi(*sfera(9, 6, 0.13), ro, M=Mt @ T((s * 0.205, -0.07, -0.075)) @ Sc(1, 0.95, 0.85))
        c.aggiungi(*sfera(9, 6, 0.088), cr, M=Mt @ T((s * 0.062, -0.222, -0.088)) @ Sc(1.05, 0.8, 0.82), contorno=False)
        if s < 0 or orecchio:
            _un_orecchio(c, _attacco(posa, s), s)
        # baffi, strisce sulle guance
        for k in range(2):
            a = Vector((s * 0.12, -0.265, -0.085 - 0.03 * k))
            c.aggiungi(*tubo([a, a + Vector((s * 0.24, 0.02, 0.035 - 0.055 * k))], [0.0075, 0.004], 4), cr, M=Mt, contorno=False)
        for z in (0.03, -0.045):
            c.aggiungi(*tubo([_viso(s * 0.29, z, 0.0) + Vector((s * 0.0, 0.03, 0)), _viso(s * 0.255, z - 0.008, 0.004), _viso(s * 0.215, z - 0.014, -0.004)], [0.016, 0.02, 0.006], 5), sc, M=Mt, contorno=False)
    c.aggiungi(*sfera(8, 5, 0.06), cr, M=Mt @ T((0, -0.205, -0.15)) @ Sc(1.1, 0.8, 0.7), contorno=False)
    c.aggiungi(*sfera(6, 4, 0.036), mat("rosa", 0.5), M=Mt @ T((0, -0.292, -0.038)) @ Sc(1.15, 0.7, 0.75), contorno=False)
    # bocca: due archetti, più larghi quando sorride
    for s in (-1, 1):
        l = 0.05 + 0.028 * d["bocca"]
        q = [Vector((0, -0.302, -0.075)), Vector((s * l * 0.55, -0.305, -0.108)), Vector((s * l, -0.296, -0.092 + 0.012 * d["bocca"]))]
        c.aggiungi(*tubo(q, 0.0085, 4), ne, M=Mt, contorno=False)
    # strisce sulla fronte
    for x, l in ((-0.075, 0.12), (0.0, 0.17), (0.075, 0.12)):
        p = [_sommo(x, -0.17 + 0.02 * (x != 0), 0.002), _sommo(x * 1.05, -0.17 + l * 0.5, 0.006), _sommo(x * 1.1, -0.17 + l, 0.0)]
        c.aggiungi(*tubo(p, [0.010, 0.024, 0.008], 5), sc, M=Mt, contorno=False)
    # occhi: palpebra ad arco (chiusi) oppure iride con la palpebra che scende
    ap = d["occhi"]
    for s in (-1, 1):
        x0, z0, r = s * 0.118, 0.035, 0.066 * d.get("grandi", 1.0)
        chiuso = ap == 0.0
        arco = []
        for i in range(7):
            q = -1 + 2 * i / 6
            if chiuso:
                z = z0 + d["arco"] * (0.030 * (1 - q * q)) - d["arco"] * 0.012
            else:
                z = z0 - r + 2 * r * ap * (1 - 0.35 * q * q) + 0.012 * (1 - ap)
            arco.append(_viso(x0 + q * r * 1.08, z, 0.008 if chiuso else 0.020))
        c.aggiungi(*tubo(arco, [0.008, 0.013, 0.015, 0.016, 0.015, 0.013, 0.008], 5), ne, M=Mt, contorno=False)
        k = 0.02 if chiuso else 1.0
        c_occhio = _viso(x0, z0 - r * (1 - ap), 0.0)
        if chiuso:
            c_occhio = Vector((x0, -0.10, z0))
        Mo = Mt @ T(c_occhio) @ Rz(s * 22) @ Sc(k, k, k)
        c.aggiungi(*sfera(10, 7, r), materiale("iride", "#E8D26A", 0.25), M=Mo @ Sc(1.0, 0.42, max(ap, 0.1)), contorno=False)
        larga = 0.34 if ap < 0.9 else 0.62
        c.aggiungi(*sfera(8, 6, r), ne, M=Mo @ T((0, -0.016, 0)) @ Sc(larga, 0.34, max(ap, 0.1) * 0.88), contorno=False)
        c.aggiungi(*ico(1, 0.013), materiale("luccichio", "#FFFFFF", 0.2), M=Mo @ T((-0.014, -0.040, 0.024 * ap)) @ Sc(1, 0.5, max(ap, 0.1)), contorno=False)
    return c.contorna(0.016)


def quadri(i, j, base="mattone"):
    """Colore della casella (i, j) di una stoffa scozzese."""
    a, b = i % 4, j % 4
    if a == 1 and b == 1:
        return "crema"
    if a == 1 or b == 1:
        return "ocra"
    if a == 3 or b == 3:
        return "muschio"
    return base


def coperta_stesa():
    """La coperta a quadri già rimboccata sul gatto in posa «beato» (stessa origine del gatto)."""
    c = Costruttore()
    nx, ny = 22, 18
    x0, x1, y0, y1 = -0.86, 0.86, -0.20, 0.82

    def quota(x, y):
        r = math.hypot(x / 0.70, (y + 0.02) / 0.68)
        z = 0.625 * max(0.0, 1 - r ** 2.6) ** 0.5 if r < 1 else 0.0
        return max(z, 0.035 + 0.018 * math.sin(9 * x + 2) * math.cos(8 * y))
    v = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            r2 = (2 * i / nx - 1) ** 2, (2 * j / ny - 1) ** 2
            x, y = x * math.sqrt(1 - r2[1] / 3.2), (y - 0.31) * math.sqrt(1 - r2[0] / 4) + 0.31
            v.append((x, y, quota(x, y)))
    per = {}
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            per.setdefault(quadri(i, j), []).append([a, a + 1, a + nx + 2, a + nx + 1])
    for col, f in per.items():
        c.aggiungi(v, f, mat(col, 0.95))
    # risvolto color crema davanti, col bordo in ombra
    p = [(q[0], q[1], q[2] + 0.012) for q in v[:nx + 1]]
    c.aggiungi(*tubo(p, 0.042, 6), mat("crema", 0.95))
    return c.contorna(0.014)


# ---------------------------------------------------------------------------
# POLTRONA, PERSONA, BRACCIA
# ---------------------------------------------------------------------------
SEDUTA = 0.52            # altezza del cuscino
GREMBO = (0.0, 0.60, 0.80)   # dove si appoggia Budino, rispetto all'origine della poltrona


def _percorso_poltrona():
    """Dal bracciolo destro, dietro lo schienale, al sinistro: punti (x, y) e altezza del bordo."""
    p = [(0.88, 0.62), (0.88, 0.30), (0.88, -0.05), (0.88, -0.42)]
    p += [(0.88 * math.cos(rad(a)), -0.62 + 0.56 * math.sin(rad(a))) for a in (-22, -45, -67, -90, -113, -135, -158)]
    p += [(-x, y) for x, y in p[3::-1]]
    h = [0.78, 0.80, 0.82, 0.86, 0.92, 0.98, 1.02, 1.04, 1.02, 0.98, 0.92, 0.86, 0.82, 0.80, 0.78]
    return p, h


def poltrona():
    """Poltrona bassa a pozzetto, larga 2,2, verde muschio a fiori; il davanti guarda verso +Y."""
    c = Costruttore()
    ve, vs, vc = mat("muschio", 0.95), mat("muschio_scuro", 0.95), mat("muschio_chiaro", 0.95)
    p, h = _percorso_poltrona()
    n = len(p)
    sez = [(0.17, 0.10), (0.205, 0.40), (0.215, 0.80), (0.17, 0.94), (0.0, 1.0), (-0.17, 0.94), (-0.205, 0.80), (-0.19, 0.40), (-0.17, 0.10)]
    k = len(sez)
    v, f, norm = [], [], []
    for i in range(n):
        d = (Vector(p[min(i + 1, n - 1)]) - Vector(p[max(i - 1, 0)])).normalized()
        q = Vector((d.y, -d.x)) * -1                      # verso l'esterno: si gira in senso orario
        norm.append(q)
        for s, t in sez:
            v.append((p[i][0] + q.x * s, p[i][1] + q.y * s, h[i] * t))
    for i in range(n - 1):
        for j in range(k - 1):
            a, b = i * k + j, i * k + j + 1
            f.append([a, a + k, b + k, b])
        f.append([i * k + k - 1, (i + 1) * k + k - 1, (i + 1) * k, i * k])
    f += [list(range(k)), [(n - 1) * k + j for j in reversed(range(k))]]
    bm = bmesh.new()
    vv = [bm.verts.new(q) for q in v]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    c.aggiungi(*da_bm(bm), ve)
    # frontali tondi dei braccioli, base e cuscino
    for s in (-1, 1):
        c.aggiungi(*cilindro(12, 0.205, None, 0.10), vc, M=T((s * 0.88, 0.65, 0.60)) @ Rx(90))
        c.aggiungi(*cilindro(12, 0.10, None, 0.12), vs, M=T((s * 0.88, 0.655, 0.60)) @ Rx(90), contorno=False)
        for y in (0.45, -0.85):
            c.aggiungi(*cilindro(7, 0.05, 0.07, 0.12), mat("noce_scuro"), M=T((s * (0.86 if y > 0 else 0.6), y, 0.06)))
    c.aggiungi(*blocco(1.42, 1.50, 0.26, 0.04), vs, M=T((0, -0.12, 0.23)))
    c.aggiungi(*blocco(1.34, 1.40, 0.20, 0.08, 2), vc, M=T((0, -0.02, 0.43)))
    # fiori: fuori dallo schienale e sopra i braccioli
    for i, z, r, col in ((5, 0.40, 0.11, "crema"), (6, 0.68, 0.10, "mattone"), (7, 0.36, 0.13, "crema"), (8, 0.68, 0.10, "ocra"),
                         (9, 0.40, 0.11, "crema"), (4, 0.66, 0.09, "ocra"), (10, 0.66, 0.09, "mattone")):
        q = norm[i]
        M = Matrix.Identity(4)
        zz = Vector((q.x, q.y, 0.0))
        yy = Vector((0, 0, 1))
        xx = yy.cross(zz)
        for a, asse in enumerate((xx, yy, zz)):
            for b in range(3):
                M[b][a] = asse[b]
        sp = 0.205 + 0.01 * (z / h[i] - 0.4) / 0.4
        fiore(c, T((p[i][0] + q.x * sp, p[i][1] + q.y * sp, z)) @ M, r, col, "ocra" if col != "ocra" else "crema")
    for x, y, z, col in ((0.88, 0.40, 0.80, "crema"), (0.88, 0.02, 0.825, "mattone"), (-0.88, 0.40, 0.80, "mattone"), (-0.88, 0.02, 0.825, "crema")):
        fiore(c, T((x, y, z)), 0.085, col)
    return c.contorna(0.018)


def _pantofola(c, M):
    """Pantofola a forma di coniglio, punta verso +Y, muso verso chi guarda dall'alto."""
    la, cr = mat("lavanda", 0.95), mat("crema", 0.95)
    c.aggiungi(*sfera(10, 7, 0.17), la, M=M @ Sc(1.0, 1.35, 0.85))
    for s in (-1, 1):
        c.aggiungi(*sfera(7, 6, 0.055), la, M=M @ T((s * 0.095, 0.06, 0.24)) @ Ry(s * 24) @ Sc(1, 0.6, 2.5))
        c.aggiungi(*sfera(6, 5, 0.034), mat("rosa", 0.9), M=M @ T((s * 0.095, 0.032, 0.245)) @ Ry(s * 24) @ Sc(1, 0.6, 2.7), contorno=False)
        c.aggiungi(*ico(1, 0.022), mat("ombra", 0.4), M=M @ T((s * 0.066, -0.105, 0.112)), contorno=False)
    c.aggiungi(*sfera(7, 5, 0.05), cr, M=M @ T((0, -0.16, 0.075)) @ Sc(1.2, 0.8, 0.8), contorno=False)
    c.aggiungi(*ico(1, 0.02), mat("rosa", 0.6), M=M @ T((0, -0.20, 0.095)), contorno=False)


def _tubo_a_righe(c, punti, raggi, colori, lati=9, contorno=True, passo=1):
    """Tubo coi tratti di colore alternato (pigiama, maglia, manica di gomma)."""
    v, f = tubo(punti, raggi, lati)
    n = len(punti) - 1
    per = {}
    for i in range(n):
        per.setdefault(colori[(i // passo) % len(colori)], []).extend(f[i * lati:(i + 1) * lati])
    per[colori[0]].append(f[-2])
    per[colori[((n - 1) // passo) % len(colori)]].append(f[-1])
    for col, ff in per.items():
        c.aggiungi(v, ff, mat(col, 0.95), contorno=contorno)


SPALLA = (0.50, -0.60, 1.06)
FINE_BRACCIO = (0.90, 0.46, 0.93)     # qui comincia la manica disegnata dal canvas


def persona(piede=1.74):
    """Chi sta seduto: gambe in pigiama e pantofole, busto in maglia sdraiato sullo schienale, testa di
    spalle con la crocchia, attacco del braccio destro. Il sinistro è a parte. Origine della poltrona.
    piede: fin dove arrivano le gambe (negli sprite in orizzontale sono più raccolte)."""
    c = Costruttore()
    for s in (-1, 1):
        g = curva([(s * 0.22, -0.30, SEDUTA + 0.14), (s * 0.27, 0.35, SEDUTA + 0.13), (s * 0.29, 0.98 * piede / 1.74, SEDUTA + 0.12), (s * 0.29, 1.40 * piede / 1.74, 0.40), (s * 0.29, piede, 0.16)], 4)
        n = len(g)
        _tubo_a_righe(c, g, [0.20 - 0.075 * i / (n - 1) for i in range(n)], ["ardesia", "lavanda"], 9)
        _pantofola(c, T((s * 0.32, piede + 0.18, 0.15)) @ Rz(-s * 10) @ Rx(12))
    # busto a righe larghe
    b = curva([(0, -0.24, 0.62), (0, -0.40, 0.80), (0, -0.55, 0.98), (0, -0.64, 1.12), (0, -0.68, 1.20)], 2)
    rr = [0.36, 0.385, 0.40, 0.41, 0.415, 0.41, 0.38, 0.28, 0.13]
    v, f = tubo(b, rr, 12)
    cx = [q.x for q in b]
    v = [(p[0] * 1.32, p[1], p[2]) for p in v]
    per = {}
    for i in range(len(b) - 1):
        per.setdefault("mattone" if i % 2 == 0 else "crema", []).extend(f[i * 12:(i + 1) * 12])
    per["mattone"] += f[-2:]
    for col, ff in per.items():
        c.aggiungi(v, ff, mat(col, 0.95))
    # braccio destro fino al polsino, dove attacca la manica di gomma
    q = curva([SPALLA, (0.80, -0.32, 1.04), (0.92, 0.05, 0.96), FINE_BRACCIO], 4)
    _tubo_a_righe(c, q, [0.165] * 5 + [0.155] * 4 + [0.14] * 4, ["mattone", "crema"], 9)
    # testa di spalle, un poco reclinata: capelli raccolti e orecchie
    Mt = T((0, -0.93, 1.30)) @ Rx(18)
    ca = mat("noce_scuro", 0.8)
    c.aggiungi(*sfera(12, 8, 0.25), mat("pelle"), M=Mt @ T((0, 0.035, -0.02)) @ Sc(1, 1, 1.02))
    c.aggiungi(*sfera(12, 8, 0.275), ca, M=Mt @ T((0, -0.03, 0.02)) @ Sc(1.02, 0.98, 1.0))
    c.aggiungi(*sfera(10, 7, 0.135), ca, M=Mt @ T((0, -0.10, 0.31)))
    c.aggiungi(*tornio([(-0.03, 0.10), (-0.03, 0.135), (0.03, 0.135), (0.03, 0.10)], 10), mat("turchese"), M=Mt @ T((0, -0.07, 0.225)) @ Rx(12), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*sfera(7, 5, 0.07), mat("pelle"), M=Mt @ T((s * 0.275, 0.03, -0.03)) @ Sc(0.5, 0.8, 1))
    return c.contorna(0.017)


POSE_MANO = ["aperta", "stringe", "silenzio"]


def _dita(c, posa, M=Matrix.Identity(4), s=1):
    """Palmo e dita paffute viste dal dorso, verso +Y. s = 1 mano destra (pollice a sinistra)."""
    pe = mat("pelle", 0.75)
    c.aggiungi(*sfera(12, 8, 1.0), pe, M=M @ T((0, -0.01, 0.12)) @ Sc(0.175, 0.165, 0.10))
    piega = {"aperta": (0.0, 0.0, 0.0, 0.0), "stringe": (0.82, 0.86, 0.86, 0.80), "silenzio": (0.0, 1.0, 1.0, 1.0)}[posa]
    for i in range(4):
        x = (-0.125, -0.043, 0.043, 0.122)[i] * s
        lungo = (0.215, 0.235, 0.225, 0.185)[i] + (0.05 if posa == "silenzio" and i == 0 else 0.0)
        apre = rad((16, 5, -5, -17)[i] * s * (1.0 if posa == "aperta" else 0.25))
        k = piega[i]
        a = Vector((x, 0.085, 0.135))
        dirz = Vector((-math.sin(apre), math.cos(apre), 0))
        b = a + dirz * lungo * (0.5 - 0.10 * k) + Vector((0, 0, 0.012 + 0.02 * k))
        e = b + dirz * lungo * (0.5 - 0.42 * k) + Vector((0, 0, -0.02 - 0.085 * k))
        g = e + dirz * lungo * (0.22 - 0.5 * k) + Vector((0, 0, -0.02 - 0.03 * k))
        c.aggiungi(*tubo([a, b, e, g], [0.052, 0.055, 0.052, 0.034], 8), pe)
        # nocca un poco più scura
        c.aggiungi(*sfera(6, 4, 0.02), mat("pelle_scura"), M=M @ T(a.lerp(b, 0.25) + Vector((0, 0, 0.046))) @ Sc(1.1, 0.6, 0.4), contorno=False)
    a = Vector((-0.12 * s, -0.07, 0.11))
    if posa == "aperta":
        t = [a, a + Vector((-0.10 * s, 0.05, 0.0)), a + Vector((-0.165 * s, 0.13, -0.01)), a + Vector((-0.185 * s, 0.18, -0.015))]
    elif posa == "stringe":
        t = [a, a + Vector((-0.085 * s, 0.07, -0.01)), a + Vector((-0.07 * s, 0.17, -0.03)), a + Vector((-0.03 * s, 0.215, -0.04))]
    else:
        t = [a, a + Vector((-0.06 * s, 0.06, 0.01)), a + Vector((0.0, 0.13, 0.05)), a + Vector((0.05 * s, 0.15, 0.055))]
    c.aggiungi(*tubo(t, [0.058, 0.058, 0.054, 0.036], 8), pe)


def _polsino(c, M=Matrix.Identity(4)):
    """Polsino di maglia a coste, asse lungo Y, dal polso verso -Y."""
    M = M @ T((0, 0, 0.12)) @ Rx(90)
    prof = [(0.13, 0.10), (0.135, 0.135), (0.17, 0.148), (0.205, 0.148), (0.24, 0.14)]
    c.aggiungi(*tornio([(0.09, 0.085), (0.13, 0.085)], 12), mat("pelle", 0.75), M=M, contorno=False)
    for k, col in ((0, "crema"), (1, "mattone"), (2, "crema")):
        z = 0.125 + 0.048 * k
        c.aggiungi(*tornio([(z, 0.10), (z + 0.004, 0.138), (z + 0.026, 0.148), (z + 0.048, 0.138), (z + 0.052, 0.10)], 12), mat(col, 0.95), M=M)


def mano(posa="aperta"):
    """La mano destra di gomma, larga 0,5, vista dal dorso: dita verso +Y, polsino verso -Y."""
    c = Costruttore()
    _dita(c, posa)
    _polsino(c)
    return c.contorna(0.014)


POSE_BRACCIO = ["riposo", "carezza_1", "carezza_2"]


def braccio_sinistro(posa="carezza_1"):
    """Il braccio sinistro intero, dalla spalla: sul bracciolo oppure sulla schiena di Budino."""
    c = Costruttore()
    m, gomito, giro = {"riposo": ((-0.88, 0.36, 0.86), (-0.94, -0.22, 0.98), 4),
                       "carezza_1": ((-0.40, 0.80, 1.31), (-0.88, 0.02, 1.12), -28),
                       "carezza_2": ((-0.26, 1.02, 1.29), (-0.80, 0.18, 1.16), -16)}[posa]
    Mm = T(m) @ Rz(giro) @ T((0, 0, -0.10))
    fine = Mm @ Vector((0, -0.24, 0.12))
    prima = Mm @ Vector((0, -0.34, 0.12))
    q = curva([(-SPALLA[0], SPALLA[1], SPALLA[2]), gomito, prima, fine], 4)
    _tubo_a_righe(c, q, [0.165] * 4 + [0.155] * 4 + [0.14] * 5, ["mattone", "crema"], 9)
    d = Costruttore()
    _dita(d, "aperta", s=-1)
    _polsino(d)
    c.unisci(d, M=Mm)
    return c.contorna(0.015)


def manica(punti, r=0.115, passo=0.13, coda=0.0):
    """Manica a righe lungo un percorso 3D: nel gioco la disegna il canvas, qui serve alla scena."""
    q = curva(punti, 14)
    # punti equidistanti, così le righe hanno tutte lo stesso passo
    out, resto = [q[0]], passo
    for a, b in zip(q[:-1], q[1:]):
        l = (b - a).length
        s = resto
        while s < l:
            out.append(a.lerp(b, s / l))
            s += passo
        resto = s - l
    out.append(q[-1])
    c = Costruttore()
    _tubo_a_righe(c, out, r, ["mattone", "crema"], 9)
    return c.contorna(0.015)


def seduta(posa_gatto="dorme", posa_braccio="carezza_1"):
    """Poltrona, persona, Budino e braccio sinistro già montati."""
    c = Costruttore()
    c.unisci(poltrona())
    if posa_gatto == "offeso":
        c.unisci(gatto("offeso"), M=T((0, -0.1, SEDUTA)))
        return c
    c.unisci(persona())
    c.unisci(gatto(posa_gatto), M=T(GREMBO))
    if posa_gatto == "beato":
        c.unisci(coperta_stesa(), M=T(GREMBO))
    c.unisci(braccio_sinistro(posa_braccio))
    return c


# ---------------------------------------------------------------------------
# OGGETTI DELLA LISTA (contorno chiaro: è il filo di luce)
# ---------------------------------------------------------------------------
def _lista(c):
    return c.appoggia().contorna(0.017, "ambra")


def _sbuffo(c, punti, r=0.03, k=1.0):
    """Ricciolo di vapore."""
    q = curva(punti, 3)
    n = len(q)
    rr = [r * (0.35 + 0.65 * math.sin(math.pi * (i + 0.6) / (n + 0.2))) for i in range(n)]
    c.aggiungi(*tubo(q, rr, 6), materiale("vapore", "#EDEBF0", 0.9, emis=0.25), contorno=False)


def tazza():
    c = Costruttore()
    la, cr = mat("lavanda", 0.4), mat("crema", 0.5)
    c.aggiungi(*tornio([(0.0, 0.13), (0.03, 0.21), (0.045, 0.21), (0.03, 0.10)], 14), cr)
    c.aggiungi(*tornio([(0.04, 0.10), (0.08, 0.145), (0.26, 0.16), (0.26, 0.135), (0.22, 0.13), (0.22, 0)], 14), la)
    c.aggiungi(*fascia(0.13, 0.156, 0.18, 0.160, 14), cr, contorno=False)
    c.aggiungi(*cilindro(14, 0.132, None, 0.01), materiale("te", "#A4572B", 0.2), M=T((0, 0, 0.232)), contorno=False)
    c.aggiungi(*tubo([(0.15, 0, 0.22), (0.23, 0, 0.215), (0.25, 0, 0.15), (0.21, 0, 0.10), (0.145, 0, 0.10)], 0.022, 6), la)
    for x, y in ((-0.05, 0.02), (0.05, 0.0)):
        _sbuffo(c, [(x, y, 0.26), (x + 0.04, y, 0.34), (x - 0.03, y, 0.43), (x + 0.03, y, 0.53)], 0.024)
    return _lista(c)


def bollitore(fischia=False):
    c = Costruttore()
    cr, tu, no = mat("crema", 0.3), mat("turchese", 0.35), mat("noce_scuro")
    c.aggiungi(*tornio([(0.0, 0.20), (0.03, 0.235), (0.13, 0.25), (0.25, 0.20), (0.31, 0.12)], 14), cr)
    c.aggiungi(*fascia(0.03, 0.239, 0.10, 0.251, 14), tu, contorno=False)
    # coperchio: quando fischia balla sollevato
    M = T((0.015, 0, 0.36)) @ Ry(16) if fischia else T((0, 0, 0.31))
    c.aggiungi(*tornio([(0.0, 0.125), (0.02, 0.13), (0.06, 0.07), (0.07, 0)], 12), tu, M=M)
    c.aggiungi(*sfera(8, 5, 0.034), no, M=M @ T((0, 0, 0.09)))
    # beccuccio a sinistra, manico ad arco
    c.aggiungi(*tubo([(-0.19, 0, 0.12), (-0.29, 0, 0.20), (-0.35, 0, 0.30)], [0.06, 0.042, 0.034], 8), cr)
    arco = [(0.19 * math.cos(rad(a)), 0, 0.27 + 0.27 * math.sin(rad(a))) for a in (0, 30, 60, 90, 120, 150, 180)]
    c.aggiungi(*tubo(arco, 0.018, 6), mat("ferro", 0.4))
    c.aggiungi(*tubo(arco[2:5], 0.032, 7), no)
    if fischia:
        _sbuffo(c, [(-0.37, 0, 0.34), (-0.47, 0, 0.40), (-0.52, 0, 0.52), (-0.64, 0, 0.58)], 0.055)
        _sbuffo(c, [(-0.39, -0.02, 0.33), (-0.52, -0.02, 0.34), (-0.64, -0.02, 0.42)], 0.045)
        for p, r in (((-0.72, 0, 0.62), 0.05), ((-0.74, 0, 0.46), 0.04), ((0.14, 0, 0.55), 0.035)):
            c.aggiungi(*ico(1, r), materiale("vapore", "#EDEBF0", 0.9, emis=0.25), M=T(p), contorno=False)
    return _lista(c)


def telecomando():
    c = Costruttore()
    c.aggiungi(*blocco(0.21, 0.56, 0.075, 0.03, 2), mat("ardesia", 0.5), M=T((0, 0, 0.04)))
    c.aggiungi(*cilindro(10, 0.034, None, 0.03), mat("mattone", 0.5), M=T((0.05, 0.215, 0.082)), contorno=False)
    c.aggiungi(*scatola(0.05, 0.02, 0.02), mat("ambra"), M=T((-0.05, 0.215, 0.08)), contorno=False)
    for j in range(3):
        for i in range(3):
            c.aggiungi(*blocco(0.042, 0.042, 0.025, 0.008), mat("crema", 0.5), M=T((-0.058 + 0.058 * i, 0.125 - 0.062 * j, 0.083)), contorno=False)
    c.aggiungi(*cilindro(12, 0.068, None, 0.02), mat("turchese_chiaro", 0.5), M=T((0, -0.135, 0.082)), contorno=False)
    c.aggiungi(*cilindro(8, 0.026, None, 0.03), mat("crema", 0.5), M=T((0, -0.135, 0.084)), contorno=False)
    return _lista(c)


def telefono():
    """Telefono a disco bordeaux con la cornetta e il filo a molla."""
    c = Costruttore()
    bo, bs, cr = mat("bordeaux", 0.3), mat("bordeaux_scuro", 0.3), mat("crema", 0.4)
    v = [(-0.25, -0.20, 0), (0.25, -0.20, 0), (0.25, 0.20, 0), (-0.25, 0.20, 0), (-0.24, -0.19, 0.06), (0.24, -0.19, 0.06), (0.24, 0.19, 0.06), (-0.24, 0.19, 0.06),
         (-0.15, 0.03, 0.23), (0.15, 0.03, 0.23), (0.15, 0.15, 0.23), (-0.15, 0.15, 0.23)]
    f = [[3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 9, 8], [5, 6, 10, 9], [6, 7, 11, 10], [7, 4, 8, 11], [8, 9, 10, 11]]
    bm = bmesh.new()
    vv = [bm.verts.new(q) for q in v]
    for fa in f:
        bm.faces.new([vv[i] for i in fa])
    c.aggiungi(*da_bm(bm), bo)
    Md = T((0, -0.085, 0.147)) @ Rx(37.7)
    c.aggiungi(*cilindro(16, 0.115, None, 0.02), cr, M=Md @ T((0, 0, 0.01)), contorno=False)
    for i in range(10):
        a = rad(-50 + 31 * i)
        c.aggiungi(*cilindro(6, 0.0165, None, 0.006), bs, M=Md @ T((0.084 * math.cos(a), 0.084 * math.sin(a), 0.022)), contorno=False)
    c.aggiungi(*cilindro(10, 0.045, None, 0.012), mat("ottone", 0.4), M=Md @ T((0, 0, 0.024)), contorno=False)
    # cornetta
    for s in (-1, 1):
        c.aggiungi(*blocco(0.05, 0.08, 0.05, 0.01), bs, M=T((s * 0.10, 0.09, 0.25)), contorno=False)
        c.aggiungi(*tornio([(0.0, 0.055), (0.05, 0.07), (0.07, 0.05), (0.08, 0)], 10), bo, M=T((s * 0.235, 0.09, 0.25)))
    c.aggiungi(*tubo([(-0.23, 0.09, 0.30), (-0.12, 0.09, 0.345), (0.12, 0.09, 0.345), (0.23, 0.09, 0.30)], [0.032, 0.04, 0.04, 0.032], 8), bo)
    m = [(-0.25 - 0.06 * math.sin(math.pi * i / 22) + 0.022 * math.cos(i * 1.6), 0.10 - 0.16 * i / 22, 0.24 - 0.21 * i / 22 + 0.022 * math.sin(i * 1.6)) for i in range(23)]
    c.aggiungi(*tubo(m, 0.011, 5), bs, contorno=False)
    return _lista(c)


def biscotti():
    """Scatola di latta aperta coi biscotti, il coperchio appoggiato di sbieco."""
    c = Costruttore()
    tu, cr, bi = mat("turchese", 0.35), mat("crema", 0.6), mat("biscotto", 0.9)
    c.aggiungi(*tornio([(0, 0.24), (0.02, 0.25), (0.20, 0.25), (0.20, 0.23), (0.13, 0.225), (0.13, 0)], 16), tu)
    c.aggiungi(*fascia(0.06, 0.253, 0.13, 0.253, 16), cr, contorno=False)
    for x, y, z, a in ((-0.10, 0.02, 0.17, 14), (0.09, 0.05, 0.18, -12), (0.0, -0.10, 0.185, 8), (0.02, 0.13, 0.165, 0), (-0.02, 0.0, 0.215, 5)):
        M = T((x, y, z)) @ Ry(a) @ Rx(a * 0.6)
        c.aggiungi(*cilindro(10, 0.092, None, 0.035), bi, M=M, contorno=False)
        for i in range(4):
            c.aggiungi(*ico(1, 0.016), mat("noce_scuro"), M=M @ T((0.05 * math.cos(i * 1.7 + x * 20), 0.05 * math.sin(i * 1.7 + x * 20), 0.018)), contorno=False)
    M = T((0.255, 0.10, 0.135)) @ Rz(20) @ Ry(62)
    c.aggiungi(*tornio([(-0.05, 0.255), (0.0, 0.26), (0.012, 0.24), (0.012, 0)], 16), tu, M=M @ Sc(0.92, 0.92, 1))
    fiore(c, M @ T((0, 0, 0.012)), 0.11, "crema", "ocra")
    return _lista(c)


def occhiali():
    c = Costruttore()
    ma, le = mat("mattone", 0.35), materiale("lente", "#CFE3EA", 0.1, emis=0.15)
    for s in (-1, 1):
        M = T((s * 0.155, -0.05, 0.13)) @ Rx(62)
        r = [(0.118 * math.cos(2 * math.pi * i / 14), 0.118 * math.sin(2 * math.pi * i / 14), 0) for i in range(14)]
        v, f = [], []
        for i in range(14):
            q = Vector(r[i]).normalized()
            for k in range(6):
                a = 2 * math.pi * k / 6
                v.append(tuple(Vector(r[i]) + (q * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * 0.024))
        for i in range(14):
            for k in range(6):
                f.append([i * 6 + k, ((i + 1) % 14) * 6 + k, ((i + 1) % 14) * 6 + (k + 1) % 6, i * 6 + (k + 1) % 6])
        c.aggiungi(v, f, ma, M=M)
        c.aggiungi(*cilindro(14, 0.105, None, 0.008), le, M=M, contorno=False)
        c.aggiungi(*scatola(0.018, 0.13, 0.004), materiale("luccichio", "#FFFFFF", 0.2), M=M @ T((-0.02, 0.02, 0.006)) @ Rz(-35), contorno=False)
        c.aggiungi(*tubo([(s * 0.275, -0.03, 0.17), (s * 0.28, 0.16, 0.12), (s * 0.27, 0.28, 0.06), (s * 0.25, 0.33, 0.02)], 0.019, 6), ma)
    c.aggiungi(*tubo([(-0.05, -0.04, 0.155), (0, -0.03, 0.18), (0.05, -0.04, 0.155)], 0.018, 6), ma)
    return _lista(c)


def gomitolo():
    c = Costruttore()
    la, ls = mat("lavanda", 0.95), mat("lavanda_scuro", 0.95)
    c.aggiungi(*sfera(14, 9, 0.215), la, M=T((0, 0, 0.215)))
    for M in (Rx(20), Ry(68) @ Rx(12), Rx(74) @ Ry(20)):
        for z in (-0.07, 0.0, 0.07):
            r = math.sqrt(0.213 ** 2 - z * z)
            v, f = [], []
            for i in range(20):
                a = 2 * math.pi * i / 20
                v += [(r * math.cos(a), r * math.sin(a), z - 0.013), ((r + 0.007) * math.cos(a), (r + 0.007) * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z + 0.013)]
            for i in range(20):
                j = (i + 1) % 20
                f += [[3 * i, 3 * j, 3 * j + 1, 3 * i + 1], [3 * i + 1, 3 * j + 1, 3 * j + 2, 3 * i + 2]]
            c.aggiungi(v, f, ls, M=T((0, 0, 0.215)) @ M, contorno=False)
    filo = curva([(0.10, -0.17, 0.10), (0.22, -0.20, 0.022), (0.36, -0.10, 0.02), (0.30, 0.03, 0.02), (0.42, 0.08, 0.02), (0.50, -0.04, 0.02)], 4)
    c.aggiungi(*tubo(filo, 0.018, 5), la)
    return _lista(c)


def libro():
    """Libro aperto col segnalibro."""
    c = Costruttore()
    c.aggiungi(*blocco(0.68, 0.46, 0.035, 0.012), mat("muschio", 0.7), M=T((0, 0, 0.018)))
    for s in (-1, 1):
        prof = [(0.0, 0.05), (0.06, 0.095), (0.14, 0.105), (0.24, 0.09), (0.31, 0.06), (0.31, 0.035), (0.0, 0.035)]
        v = [(s * x, -0.205, z) for x, z in prof] + [(s * x, 0.205, z) for x, z in prof]
        n = len(prof)
        f = [list(range(n)), list(reversed(range(n, 2 * n)))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
        if s < 0:
            f = [list(reversed(q)) for q in f]
        bm = bmesh.new()
        vv = [bm.verts.new(q) for q in v]
        for fa in f:
            bm.faces.new([vv[i] for i in fa])
        c.aggiungi(*da_bm(bm), mat("crema", 0.9))
        for i in range(5):
            l = 0.17 if i < 4 else 0.10
            xa = 0.09
            c.aggiungi(*scatola(l, 0.017, 0.004), mat("lavanda"), M=T((s * (xa + l / 2) if s > 0 else -(0.265 - l / 2), 0.13 - 0.062 * i, 0.106)) @ Ry(s * 5), contorno=False)
    c.aggiungi(*blocco(0.05, 0.62, 0.012, 0.004), mat("mattone"), M=T((0.02, -0.04, 0.066)) @ Rz(3), contorno=False)
    return _lista(c)


def ombrello():
    """Ombrello chiuso coricato, manico a gancio."""
    c = Costruttore()
    M = T((0, 0, 0.09)) @ Rz(-38) @ Ry(90)
    prof = [(-0.36, 0.018), (-0.33, 0.02), (-0.30, 0.075), (0.0, 0.088), (0.10, 0.05), (0.13, 0.055)]
    v, f = tornio(prof, 10)
    c.aggiungi(v, [q for i, q in enumerate(f)], mat("mattone", 0.8), M=M)
    n0 = len(c.m)
    cr = mat("crema", 0.8)
    c.mats.append(cr)
    # spicchi alterni crema
    k = 1
    for j in range(len(prof) - 1):
        for q in range(10):
            if q % 2 == 0:
                c.m[k + j * 10 + q] = c.mats.index(cr)
    c.aggiungi(*tornio([(-0.02, 0.092), (0.02, 0.092), (0.02, 0.08)], 10), mat("ardesia"), M=M, contorno=False)
    c.aggiungi(*tubo([(0, 0, -0.42), (0, 0, -0.34)], 0.014, 6), mat("ottone", 0.4), M=M)
    c.aggiungi(*tubo([(0, 0, 0.12), (0, 0, 0.30), (0, -0.03, 0.36), (0, -0.09, 0.375), (0, -0.14, 0.34), (0, -0.14, 0.29)], 0.026, 7), mat("noce_chiaro"), M=M)
    return _lista(c)


def ciotola():
    """La ciotola di Budino, coi croccantini e una zampina sul bordo."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, 0.25), (0.02, 0.26), (0.17, 0.215), (0.17, 0.18), (0.11, 0.16), (0.11, 0)], 16), mat("ocra", 0.4))
    c.aggiungi(*fascia(0.045, 0.2555, 0.075, 0.248, 16), mat("crema", 0.5), contorno=False)
    r = random.Random(4)
    for i in range(16):
        a, q = r.uniform(0, 6.28), 0.14 * math.sqrt(r.random())
        c.aggiungi(*ico(1, 0.042), mat("righe" if i % 3 else "biscotto", 0.9), M=T((q * math.cos(a), q * math.sin(a), 0.135 + 0.055 * (1 - q / 0.14))), contorno=False)
    M = T((0, -0.232, 0.115)) @ Rx(78)
    c.aggiungi(*cilindro(8, 0.028, None, 0.012), mat("crema"), M=M, contorno=False)
    for x, y in ((-0.036, 0.022), (-0.013, 0.04), (0.013, 0.04), (0.036, 0.022)):
        c.aggiungi(*cilindro(6, 0.012, None, 0.012), mat("crema"), M=M @ T((x, y, 0)), contorno=False)
    return _lista(c)


def lettera():
    c = Costruttore()
    c.aggiungi(*blocco(0.60, 0.40, 0.03, 0.008), mat("crema", 0.9), M=T((0, 0, 0.015)))
    om = materiale("piega", "#CDB994", 0.9)
    c.aggiungi(*nastro([(-0.29, 0.19), (0.0, -0.05), (0.29, 0.19)], 0.014, 0.032), om, contorno=False)
    c.aggiungi(*nastro([(-0.29, -0.19), (-0.07, 0.0)], 0.010, 0.0318), om, contorno=False)
    c.aggiungi(*nastro([(0.29, -0.19), (0.07, 0.0)], 0.010, 0.0318), om, contorno=False)
    c.aggiungi(*tornio([(0.03, 0.062), (0.052, 0.056), (0.055, 0)], 9), mat("mattone", 0.4), M=T((0, -0.03, 0)), contorno=False)
    c.aggiungi(*cilindro(6, 0.025, None, 0.01), mat("ocra", 0.4), M=T((0, -0.03, 0.056)), contorno=False)
    return _lista(c.trasforma(Rz(-9)))


def coperta():
    """La coperta a quadri piegata, l'ultima faccenda."""
    c = Costruttore()
    for k in range(3):
        c.aggiungi(*blocco(0.68 - 0.02 * k, 0.50, 0.085, 0.035, 2), mat("mattone", 0.95), M=T((0.01 * (k % 2), 0, 0.045 + 0.083 * k)))
        # le righe che scendono sul davanti
        for x, l, col in ((-0.24, 0.05, "ocra"), (-0.12, 0.05, "muschio"), (0.0, 0.05, "ocra"), (0.12, 0.05, "muschio"), (0.24, 0.05, "ocra")):
            c.aggiungi(*scatola(l, 0.006, 0.05), mat(col, 0.95), M=T((x, -0.251, 0.045 + 0.083 * k)), contorno=False)
    z = 0.2545
    for x, col in ((-0.24, "ocra"), (-0.12, "muschio"), (0.0, "ocra"), (0.12, "muschio"), (0.24, "ocra")):
        c.aggiungi(*scatola(0.05, 0.43, 0.004), mat(col, 0.95), M=T((x, 0, z)), contorno=False)
    for y, col in ((-0.15, "ocra"), (-0.05, "muschio"), (0.05, "ocra"), (0.15, "muschio")):
        c.aggiungi(*scatola(0.60, 0.045, 0.004), mat(col, 0.95), M=T((0, y, z + 0.0015)), contorno=False)
        if col == "ocra":
            for x in (-0.24, 0.0, 0.24):
                c.aggiungi(*scatola(0.05, 0.045, 0.004), mat("crema", 0.95), M=T((x, y, z + 0.003)), contorno=False)
    return _lista(c)


FACCENDE = {"tazza": tazza, "bollitore": bollitore, "telecomando": telecomando, "telefono": telefono, "biscotti": biscotti,
            "occhiali": occhiali, "gomitolo": gomitolo, "libro": libro, "ombrello": ombrello, "ciotola": ciotola,
            "lettera": lettera, "coperta": coperta}


# ---------------------------------------------------------------------------
# OSTACOLI RUMOROSI
# ---------------------------------------------------------------------------
def coccio(c, x, y, r, col, giro=0.0, z=0.02, dentro=None):
    """Scheggia di ceramica appoggiata per terra."""
    p = [(r, 0.1 * r), (0.2 * r, 0.9 * r), (-0.8 * r, 0.35 * r), (-0.45 * r, -0.8 * r)]
    c.aggiungi(*lastra(p, 0, 0.03), mat(col, 0.35), M=T((x, y, z)) @ Rz(giro) @ Rx(14))
    if dentro:
        c.aggiungi(*piatto([(q[0] * 0.75, q[1] * 0.75) for q in p], 0.032), mat(dentro, 0.6), M=T((x, y, z)) @ Rz(giro) @ Rx(14), contorno=False)


def vaso(caduto=False):
    c = Costruttore()
    tu, cr = mat("turchese", 0.3), mat("crema", 0.4)
    prof = [(0.0, 0.15), (0.03, 0.17), (0.20, 0.255), (0.38, 0.265), (0.55, 0.19), (0.68, 0.105), (0.78, 0.10), (0.84, 0.15), (0.84, 0.125), (0.74, 0.07), (0.74, 0)]
    if not caduto:
        c.aggiungi(*tornio(prof, 14), tu)
        c.aggiungi(*fascia(0.24, 0.264, 0.29, 0.270, 14), cr, contorno=False)
        c.aggiungi(*fascia(0.42, 0.254, 0.46, 0.240, 14), cr, contorno=False)
        for i in range(14):
            a = 360 * i / 14
            c.aggiungi(*ico(1, 0.022), cr, M=Rz(a) @ T((0.268, 0, 0.355)), contorno=False)
        for a, l, col in ((40, 0.10, "ocra"), (170, 0.12, "crema"), (285, 0.09, "ocra")):   # spighe secche
            p = Rz(a) @ Vector((l, 0, 1.12))
            c.aggiungi(*tubo([(0, 0, 0.74), tuple(p.lerp(Vector((0, 0, 0.78)), 0.4)), tuple(p)], 0.011, 5), mat("noce_chiaro"), contorno=False)
            c.aggiungi(*sfera(6, 5, 0.045), mat(col), M=T(p) @ Sc(1, 1, 1.7))
    else:
        # il fondo ancora in piedi con l'orlo frastagliato, il collo rotolato, le schegge
        n = 14
        v = [(r * math.cos(2 * math.pi * (k + .5) / n), r * math.sin(2 * math.pi * (k + .5) / n), z + (0.10 * (k % 3 - 1) if j == 3 else 0))
             for j, (z, r) in enumerate(((0.0, 0.15), (0.03, 0.17), (0.17, 0.245), (0.25, 0.258))) for k in range(n)]
        f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)] + [list(reversed(range(n)))]
        M = T((-0.16, 0.10, 0.0)) @ Rz(30)
        c.aggiungi(v, f, tu, M=M)
        c.aggiungi(*cilindro(n, 0.20, None, 0.01), mat("ferro"), M=M @ T((0, 0, 0.11)), contorno=False)
        c.aggiungi(*tornio([(0.52, 0.19), (0.55, 0.19), (0.68, 0.105), (0.78, 0.10), (0.84, 0.15), (0.84, 0.125), (0.74, 0.07), (0.74, 0)], n), tu,
                   M=T((0.62, -0.02, 0.145)) @ Rz(-20) @ Ry(-90) @ T((0, 0, -0.30)))
        for i, (x, y, r, col) in enumerate(((-0.42, -0.20, 0.10, "turchese"), (-0.12, -0.30, 0.12, "turchese"), (0.12, -0.24, 0.08, "crema"), (0.34, -0.32, 0.09, "turchese"),
                                            (0.22, 0.30, 0.10, "turchese"), (-0.50, 0.12, 0.07, "crema"), (0.02, 0.42, 0.07, "turchese"))):
            coccio(c, x, y, r, col, 57 * i)
        for x, y, g in ((0.10, 0.05, 20), (0.16, -0.10, -35)):
            M = T((x, y, 0.03)) @ Rz(g)
            c.aggiungi(*tubo([(-0.2, 0, 0), (0.12, 0, 0.0)], 0.011, 5), mat("noce_chiaro"), M=M, contorno=False)
            c.aggiungi(*sfera(6, 5, 0.045), mat("ocra"), M=M @ T((0.18, 0, 0.02)) @ Sc(1.7, 1, 1))
    return c.appoggia().contorna(0.016)


def _volume(c, M, col, l=0.46, p=0.34, h=0.115):
    """Un libro chiuso: copertina, pagine, due nervature sul dorso (verso -Y)."""
    c.aggiungi(*blocco(l, p, h, 0.014), mat(col, 0.7), M=M @ T((0, 0, h / 2)))
    c.aggiungi(*scatola(l * 0.94, p, h * 0.66), mat("crema"), M=M @ T((0, 0.012, h / 2)), contorno=False)
    for x in (-0.13, 0.13):
        c.aggiungi(*scatola(0.03, 0.01, h * 0.9), mat("ottone", 0.5), M=M @ T((x, -p / 2, h / 2)), contorno=False)


def libri(caduto=False):
    """Pila di cinque libri storti; caduta, è un ventaglio per terra."""
    c = Costruttore()
    col = ["ardesia", "mattone", "muschio", "ocra", "lavanda_scuro"]
    if not caduto:
        z = 0
        for i, (x, y, g, l) in enumerate(((0, 0, 3, 0.52), (0.03, 0.01, -9, 0.48), (-0.03, 0.0, 12, 0.46), (0.045, 0.02, -5, 0.42), (-0.02, 0.0, 20, 0.38))):
            h = (0.13, 0.115, 0.125, 0.11, 0.10)[i]
            _volume(c, T((x, y, z)) @ Rz(g), col[i], l, 0.36 - 0.02 * i, h)
            z += h + 0.003
    else:
        for i, (x, y, z, g, r) in enumerate(((-0.34, 0.05, 0, 24, 0), (-0.02, 0.17, 0, -20, 0), (0.36, 0.08, 0.0, 48, 0), (0.12, -0.17, 0.08, -8, 16), (-0.20, -0.24, 0.05, -38, -14))):
            _volume(c, T((x, y, z)) @ Rz(g) @ Ry(r), col[i], 0.44, 0.32, 0.11)
    return c.appoggia().contorna(0.015)


def _foglia(c, M, l, w, col):
    """Foglia larga piegata sulla nervatura, attaccata nell'origine, verso +Y e arcuata in giù."""
    v = [(0, 0, 0), (-w * 0.75, l * 0.32, 0.075), (0, l * 0.32, 0.03), (w * 0.75, l * 0.32, 0.075), (-w, l * 0.62, 0.05), (0, l * 0.62, 0.0), (w, l * 0.62, 0.05), (0, l, -0.12)]
    f = [[0, 2, 1], [0, 3, 2], [1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 7], [5, 6, 7]]
    c.aggiungi(v + [(x, y, z - 0.012) for x, y, z in v], f + [[i + 8 for i in reversed(q)] for q in f], mat(col, 0.55), M=M)
    c.aggiungi(*tubo([(0, 0.02, 0.012), (0, l * 0.32, 0.040), (0, l * 0.62, 0.010), (0, l * 0.92, -0.085)], [0.012, 0.011, 0.009, 0.004], 4), mat("muschio_chiaro"), M=M, contorno=False)


def _vasetto(c, M):
    co = mat("coccio", 0.8)
    c.aggiungi(*tornio([(0, 0.15), (0.24, 0.215), (0.24, 0.24), (0.32, 0.25), (0.32, 0.205), (0.27, 0.20), (0.27, 0)], 12), co, M=M)
    c.aggiungi(*cilindro(12, 0.20, None, 0.02), mat("terra", 1.0), M=M @ T((0, 0, 0.282)), contorno=False)


def pianta(caduto=False):
    c = Costruttore()
    M = Matrix.Identity(4) if not caduto else T((-0.34, 0.02, 0.24)) @ Rz(-12) @ Ry(90)
    _vasetto(c, M)
    for i in range(9):
        a = 360 * i / 9 + (10 if i % 2 else 0)
        alza = 28 if i % 2 else 54
        l = 0.44 if i % 2 else 0.38
        schiaccia = 1.0
        if caduto:                                               # le foglie sotto si allargano per terra
            alza = 34 if i % 2 else 58
            l = 0.42
        _foglia(c, M @ T((0, 0, 0.27)) @ Rz(a) @ Rx(alza), l, 0.125, "foglia" if i % 3 else "foglia_scura")
    if caduto:
        r = random.Random(2)
        for i in range(12):
            c.aggiungi(*ico(1, r.uniform(0.03, 0.065)), mat("terra", 1.0), M=T((r.uniform(-0.12, 0.30), r.uniform(-0.34, -0.02), 0.03)) @ Sc(1.2, 1.1, 0.7))
    v = [(p[0], p[1], max(p[2], 0.004)) for p in c.v]          # niente sotto il pavimento
    c.v = v
    return c.contorna(0.015)


def campanello(caduto=False):
    """Campanello da portineria: cupola d'ottone, bottone, base di legno."""
    c = Costruttore()
    ot = mat("ottone", 0.28, 0.35)
    d = Costruttore()
    d.aggiungi(*tornio([(0, 0.30), (0.05, 0.30), (0.065, 0.28), (0.065, 0)], 16), mat("noce_scuro", 0.5))
    d.aggiungi(*tornio([(0.105, 0.215), (0.115, 0.23), (0.17, 0.222), (0.235, 0.185), (0.285, 0.12), (0.31, 0.05), (0.312, 0)], 16), ot)
    d.aggiungi(*tornio([(0.305, 0.026), (0.375, 0.026), (0.38, 0.075), (0.405, 0.07), (0.415, 0)], 10), mat("mattone", 0.4))
    d.aggiungi(*fascia(0.128, 0.234, 0.150, 0.231, 16), mat("crema", 0.4), contorno=False)
    d.aggiungi(*ico(2, 0.05), materiale("riflesso", "#FBEFC8", 0.3), M=T((-0.10, -0.085, 0.236)) @ Rz(40) @ Sc(1.3, 0.8, 0.8), contorno=False)
    c.unisci(d, M=T((0, 0, 0.27)) @ Rz(-25) @ Ry(72) if caduto else None)
    if caduto:
        c.appoggia()
    return c.appoggia().contorna(0.015)


def onde_suono():
    """Tre archetti di vibrazione da accendere sopra campanello, giradischi e pentole."""
    c = Costruttore()
    for s in (-1, 1):
        for k in range(3):
            r = 0.30 + 0.10 * k
            p = [(s * r * math.cos(rad(a)), 0, r * math.sin(rad(a))) for a in (-26, -13, 0, 13, 26)]
            c.aggiungi(*tubo(p, [0.008, 0.017, 0.02, 0.017, 0.008], 5), materiale("onda", "ambra", 0.6, emis=0.2))
    return c.appoggia().contorna(0.012)


def giradischi(caduto=False):
    """Giradischi a valigetta; disturbato: braccetto di traverso e disco saltato fuori."""
    c = Costruttore()
    ma, cr, ne = mat("ardesia", 0.6), mat("crema", 0.6), mat("ombra", 0.3)
    c.aggiungi(*blocco(0.72, 0.56, 0.17, 0.025), ma, M=T((0, 0, 0.09)))
    c.aggiungi(*scatola(0.67, 0.51, 0.012), cr, M=T((0, 0, 0.176)), contorno=False)
    # coperchio aperto dietro
    M = T((0, 0.28, 0.17)) @ Rx(-16)
    c.aggiungi(*blocco(0.72, 0.09, 0.50, 0.025), ma, M=M @ T((0, 0.05, 0.25)))
    c.aggiungi(*scatola(0.62, 0.012, 0.40), mat("lavanda"), M=M @ T((0, 0.004, 0.25)), contorno=False)
    fiore(c, M @ T((0, -0.004, 0.25)) @ Rx(90), 0.13, "crema", "mattone")
    for s in (-1, 1):
        c.aggiungi(*blocco(0.07, 0.03, 0.05, 0.008), mat("ottone", 0.35), M=T((s * 0.25, -0.285, 0.13)), contorno=False)
    c.aggiungi(*tubo([(-0.10, -0.28, 0.07), (-0.08, -0.33, 0.07), (0.08, -0.33, 0.07), (0.10, -0.28, 0.07)], 0.018, 6), mat("noce_scuro"))
    c.aggiungi(*cilindro(16, 0.215, None, 0.02), mat("ferro", 0.5), M=T((-0.09, 0, 0.19)), contorno=False)
    Md = T((0.34, -0.36, 0.115)) @ Rz(12) @ Rx(-24) if caduto else T((-0.09, 0, 0.207))
    c.aggiungi(*cilindro(20, 0.225, None, 0.016), ne, M=Md, contorno=caduto)
    for r in (0.12, 0.165, 0.20):
        c.aggiungi(*anello(0.0088, r, 0.0088, r + 0.008, 20), mat("ferro"), M=Md, contorno=False)
    c.aggiungi(*cilindro(12, 0.078, None, 0.02), mat("mattone"), M=Md, contorno=False)
    c.aggiungi(*cilindro(6, 0.014, None, 0.03), cr, M=Md, contorno=False)
    # braccetto
    b, e = Vector((0.27, 0.19, 0.25)), (Vector((0.05, -0.08, 0.235)) if not caduto else Vector((0.30, -0.20, 0.36)))
    c.aggiungi(*cilindro(10, 0.045, None, 0.07), mat("ottone", 0.35), M=T((0.27, 0.19, 0.21)))
    c.aggiungi(*tubo([b, b.lerp(e, 0.75) + Vector((0.03, 0, 0)), e], 0.016, 6), cr)
    c.aggiungi(*blocco(0.05, 0.07, 0.035, 0.008), mat("mattone"), M=T(e))
    for y in (-0.10, -0.19):
        c.aggiungi(*cilindro(9, 0.032, None, 0.03), mat("ottone", 0.35), M=T((0.27, y, 0.19)), contorno=False)
    return c.appoggia().contorna(0.015)


def _pentola(c, M, r, h, col, coperchio=False):
    c.aggiungi(*tornio([(0, r * 0.90), (0.02, r), (h, r), (h, r * 0.90), (0.03, r * 0.86), (0.03, 0)], 14), mat(col, 0.35), M=M)
    c.aggiungi(*fascia(h * 0.72, r + 0.004, h * 0.86, r + 0.004, 14), mat("crema", 0.5), M=M, contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * r * 0.98, -0.05, h * 0.7), (s * (r + 0.06), -0.045, h * 0.72), (s * (r + 0.06), 0.045, h * 0.72), (s * r * 0.98, 0.05, h * 0.7)], 0.016, 6), mat("ferro", 0.4), M=M)
    if coperchio:
        _coperchio(c, M @ T((0, 0, h)), r, col)


def _coperchio(c, M, r, col):
    c.aggiungi(*tornio([(0, r * 1.02), (0.015, r * 1.02), (0.055, r * 0.5), (0.06, 0)], 14), mat(col, 0.35), M=M)
    c.aggiungi(*sfera(8, 5, 0.034), mat("noce_scuro"), M=M @ T((0, 0, 0.085)))


def pentole(caduto=False):
    c = Costruttore()
    if not caduto:
        _pentola(c, Matrix.Identity(4), 0.27, 0.22, "ardesia")
        _pentola(c, T((0.02, 0, 0.20)) @ Ry(3) @ Rz(40), 0.215, 0.20, "mattone")
        _pentola(c, T((-0.01, 0.01, 0.385)) @ Ry(-5) @ Rz(-20), 0.165, 0.17, "ocra", True)
    else:
        _pentola(c, T((-0.36, 0.08, 0.27)) @ Rz(35) @ Rx(90) @ T((0, 0, -0.1)), 0.27, 0.22, "ardesia")
        _pentola(c, T((0.10, 0.20, 0.0)) @ Rz(40), 0.215, 0.20, "mattone")
        _pentola(c, T((0.10, -0.28, 0.165)) @ Rz(-40) @ Rx(90) @ T((0, 0, -0.08)), 0.165, 0.17, "ocra")
        _coperchio(c, T((0.48, -0.08, 0.04)) @ Rx(16), 0.165, "ocra")
    return c.appoggia().contorna(0.015)


OSTACOLI = {"vaso": vaso, "libri": libri, "pianta": pianta, "campanello": campanello, "giradischi": giradischi, "pentole": pentole}

POSE_TOPO = ["corre_1", "corre_2"]


def topo(posa="corre_1"):
    """Topo a molla, muso verso +Y: la chiave gira e la coda ondeggia fra le due pose."""
    c = Costruttore()
    la, ls, ro = mat("lavanda", 0.6), mat("lavanda_scuro", 0.6), mat("rosa", 0.6)
    k = posa == "corre_2"
    B = T((0, 0, 0.06)) @ Rx(4 if k else -4)
    v, f = tornio([(-0.24, 0), (-0.23, 0.09), (-0.14, 0.165), (0.0, 0.18), (0.14, 0.135), (0.25, 0.065), (0.29, 0)], 12)
    c.aggiungi(v, f, la, M=B @ T((0, 0, 0.10)) @ Rx(-90) @ Sc(1, 0.92, 1))
    c.aggiungi(*blocco(0.012, 0.34, 0.012, 0.003), ls, M=B @ T((0, -0.02, 0.265)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tornio([(-0.012, 0), (-0.012, 0.085), (0.012, 0.085), (0.012, 0)], 10), la, M=B @ T((s * 0.115, 0.10, 0.245)) @ Rz(-s * 14) @ Rx(68))
        c.aggiungi(*cilindro(10, 0.055, None, 0.006), ro, M=B @ T((s * 0.115, 0.10, 0.245)) @ Rz(-s * 14) @ Rx(68) @ T((0, 0, 0.015)), contorno=False)
        c.aggiungi(*ico(1, 0.024), mat("ombra", 0.3), M=B @ T((s * 0.072, 0.205, 0.165)), contorno=False)
        for y in (0.11, -0.13):
            c.aggiungi(*cilindro(9, 0.062, None, 0.045), mat("ottone", 0.4), M=T((s * 0.135, y, 0.062)) @ Ry(90))
    c.aggiungi(*ico(1, 0.034), ro, M=B @ T((0, 0.295, 0.10)), contorno=False)
    # chiave
    Mc = B @ T((0, -0.05, 0.27)) @ Rz(80 if k else 10)
    c.aggiungi(*tubo([(0, 0, 0), (0, 0, 0.13)], 0.018, 6), mat("ottone", 0.35), M=Mc)
    for s in (-1, 1):
        v, f = tornio([(-0.013, 0.02), (-0.013, 0.062), (0.013, 0.062), (0.013, 0.02)], 10)
        c.aggiungi(v, f, mat("ottone", 0.35), M=Mc @ T((s * 0.062, 0, 0.17)) @ Rx(90))
    s = -1 if k else 1
    q = curva([(0, -0.22, 0.13), (s * 0.06, -0.33, 0.09), (-s * 0.05, -0.44, 0.06), (s * 0.04, -0.56, 0.05)], 3)
    c.aggiungi(*tubo(q, [0.022] * 6 + [0.018, 0.016, 0.012, 0.009], 5), ro)
    return c.contorna(0.014)


# ---------------------------------------------------------------------------
# MOBILI SEPARATI
# ---------------------------------------------------------------------------
def tavolino():
    """Tavolino tondo accanto alla poltrona, col centrino: qui si accumulano le cose prese."""
    c = Costruttore()
    c.aggiungi(*tornio([(0.60, 0.40), (0.61, 0.45), (0.66, 0.45), (0.67, 0.43), (0.67, 0)], 18), mat("noce_chiaro", 0.6))
    c.aggiungi(*tornio([(0.671, 0.34), (0.678, 0.33), (0.678, 0)], 18), mat("crema", 0.95), contorno=False)
    for i in range(18):
        c.aggiungi(*cilindro(6, 0.035, None, 0.008), mat("crema", 0.95), M=Rz(20 * i) @ T((0.345, 0, 0.674)), contorno=False)
    c.aggiungi(*tornio([(0.10, 0.05), (0.25, 0.075), (0.40, 0.045), (0.60, 0.08)], 8), mat("noce", 0.6))
    for i in range(3):
        c.aggiungi(*tubo([Rz(120 * i + 30) @ Vector(p) for p in ((0.02, 0, 0.17), (0.20, 0, 0.12), (0.33, 0, 0.03))], [0.045, 0.04, 0.035], 6), mat("noce", 0.6))
    return c.contorna(0.016)


def divanetto():
    """Divanetto a due posti lavanda, davanti verso -Y."""
    c = Costruttore()
    la, ls = mat("lavanda", 0.95), mat("lavanda_scuro", 0.95)
    c.aggiungi(*blocco(1.75, 0.70, 0.26, 0.04), ls, M=T((0, 0, 0.25)))
    c.aggiungi(*blocco(1.75, 0.24, 0.68, 0.10, 2), la, M=T((0, 0.27, 0.52)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.24, 0.76, 0.46, 0.09, 2), la, M=T((s * 0.86, 0, 0.37)))
        c.aggiungi(*blocco(0.70, 0.52, 0.17, 0.06, 2), la, M=T((s * 0.365, -0.07, 0.43)))
        for y in (-0.28, 0.28):
            c.aggiungi(*cilindro(6, 0.035, 0.05, 0.12), mat("noce_scuro"), M=T((s * 0.8, y, 0.06)))
    c.aggiungi(*blocco(0.36, 0.13, 0.34, 0.055, 2), mat("ocra", 0.95), M=T((-0.48, 0.07, 0.67)) @ Rx(-18) @ Ry(12))
    c.aggiungi(*blocco(0.34, 0.13, 0.32, 0.055, 2), mat("turchese", 0.95), M=T((0.46, 0.07, 0.66)) @ Rx(-18) @ Ry(-9))
    return c.contorna(0.017)


def tavolo_te():
    """Tavolo da tè basso, con le riviste."""
    c = Costruttore()
    c.aggiungi(*blocco(1.05, 0.60, 0.07, 0.025), mat("noce_chiaro", 0.6), M=T((0, 0, 0.40)))
    c.aggiungi(*blocco(0.90, 0.46, 0.035, 0.012), mat("noce", 0.6), M=T((0, 0, 0.16)))
    for x in (-0.45, 0.45):
        for y in (-0.23, 0.23):
            c.aggiungi(*cilindro(7, 0.03, 0.045, 0.38), mat("noce_scuro", 0.6), M=T((x, y, 0.19)))
    c.aggiungi(*blocco(0.28, 0.36, 0.018, 0.004), mat("turchese"), M=T((-0.26, 0.0, 0.445)) @ Rz(14))
    c.aggiungi(*blocco(0.28, 0.36, 0.018, 0.004), mat("crema"), M=T((-0.23, 0.01, 0.464)) @ Rz(-8))
    c.aggiungi(*scatola(0.20, 0.12, 0.004), mat("mattone"), M=T((-0.22, 0.09, 0.475)) @ Rz(-8), contorno=False)
    return c.contorna(0.016)


def pouf():
    c = Costruttore()
    v, f = tornio([(0.0, 0.30), (0.04, 0.36), (0.17, 0.40), (0.30, 0.36), (0.36, 0.24), (0.365, 0)], 16)
    c.aggiungi(v, f, mat("mattone", 0.95))
    cr = mat("ocra", 0.95)
    c.mats.append(cr)
    for i in range(len(c.m)):
        if i >= 1 and (i - 1) % 16 % 4 < 2:
            c.m[i] = 1
    c.aggiungi(*tornio([(0.36, 0.05), (0.385, 0.045), (0.395, 0)], 9), mat("crema"), contorno=False)
    return c.contorna(0.016)


def attaccapanni():
    """Attaccapanni a stelo con la sciarpa, il cappello e l'impermeabile."""
    c = Costruttore()
    no = mat("noce", 0.6)
    c.aggiungi(*tubo([(0, 0, 0.08), (0, 0, 1.55)], 0.038, 7), no)
    c.aggiungi(*ico(1, 0.06), no, M=T((0, 0, 1.58)))
    for i in range(3):
        c.aggiungi(*tubo([Rz(120 * i + 30) @ Vector(p) for p in ((0, 0, 0.16), (0.18, 0, 0.10), (0.27, 0, 0.03))], 0.034, 6), no)
    for i in range(4):
        c.aggiungi(*tubo([Rz(90 * i + 45) @ Vector(p) for p in ((0, 0, 1.36), (0.15, 0, 1.40), (0.20, 0, 1.50))], [0.026, 0.024, 0.03], 6), no)
    # impermeabile ocra a destra, sciarpa a sinistra, cappello in cima
    c.aggiungi(*tornio([(0.50, 0.17), (0.52, 0.20), (0.95, 0.15), (1.25, 0.12), (1.38, 0.05), (1.38, 0)], 9), mat("ocra", 0.6), M=T((0.14, -0.10, 0)) @ Sc(1, 0.75, 1))
    c.aggiungi(*tubo([(0.27, -0.16, 1.24), (0.33, -0.18, 1.0), (0.32, -0.20, 0.78)], [0.06, 0.058, 0.055], 7), mat("ocra", 0.6))
    c.aggiungi(*blocco(0.10, 0.05, 0.62, 0.015), mat("turchese", 0.95), M=T((-0.17, -0.13, 1.13)) @ Ry(4))
    for z in (0.90, 1.0):
        c.aggiungi(*scatola(0.103, 0.056, 0.035), mat("crema", 0.95), M=T((-0.17 - 0.012, -0.13, z)) @ Ry(4), contorno=False)
    M = T((-0.04, -0.06, 1.55)) @ Ry(-12)
    c.aggiungi(*tornio([(0, 0.23), (0.02, 0.23), (0.03, 0.14), (0.15, 0.125), (0.17, 0)], 12), mat("ardesia", 0.9), M=M)
    c.aggiungi(*fascia(0.035, 0.145, 0.07, 0.142, 12), mat("mattone"), M=M, contorno=False)
    return c.contorna(0.015)


MOBILI = {"divanetto": divanetto, "tavolo-te": tavolo_te, "pouf": pouf, "attaccapanni": attaccapanni}


# ---------------------------------------------------------------------------
# STANZE: scatole senza parete davanti
# ---------------------------------------------------------------------------
ALTO = 1.9                 # altezza della parete di fondo
LARGA, FONDA = 5.2, 7.2    # misure predefinite; in orizzontale stanza(nome, 9.2, 5.0)


def _guscio(c, W, D, col, zoccolo="noce_scuro", colto="crema"):
    """Parete di fondo e bordi sottili ai lati (alti quanto lo zoccolo, non coprono niente)."""
    h = W / 2
    c.aggiungi(*scatola(W + 0.24, 0.12, ALTO), mat(col, 0.95), M=T((0, D + 0.06, ALTO / 2)), contorno=False)
    c.aggiungi(*scatola(W + 0.24, 0.16, 0.05), mat(colto), M=T((0, D + 0.05, ALTO + 0.02)), contorno=False)
    c.aggiungi(*scatola(W, 0.03, 0.14), mat(zoccolo), M=T((0, D - 0.015, 0.07)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*scatola(0.12, D, 0.50), mat(col, 0.95), M=T((s * (h + 0.06), D / 2, 0.25)), contorno=False)
        c.aggiungi(*scatola(0.12, D, 0.03), mat("noce_chiaro"), M=T((s * (h + 0.06), D / 2, 0.515)), contorno=False)


def _doghe(c, W, D, colori, largo=0.24, lungo=1.5, seme=1, fuga="noce_scuro", verticali=False):
    """Pavimento di doghe sfalsate, coi toni vicini fra loro."""
    r = random.Random(seme)
    c.aggiungi(*scatola(W, D, 0.06), mat(fuga), M=T((0, D / 2, -0.036)), contorno=False)
    A, B = (D, W) if verticali else (W, D)
    n = max(1, round(B / largo))
    l = B / n
    for j in range(n):
        x = -r.uniform(0, lungo * 0.8)
        while x < A:
            q = lungo * r.uniform(0.8, 1.15)
            a, b = max(x, 0) + 0.006, min(x + q, A) - 0.006
            if b - a > 0.02:
                if verticali:
                    pp = [(-W / 2 + j * l + 0.006, a), (-W / 2 + (j + 1) * l - 0.006, a), (-W / 2 + (j + 1) * l - 0.006, b), (-W / 2 + j * l + 0.006, b)]
                else:
                    pp = [(-W / 2 + a, j * l + 0.006), (-W / 2 + b, j * l + 0.006), (-W / 2 + b, (j + 1) * l - 0.006), (-W / 2 + a, (j + 1) * l - 0.006)]
                c.aggiungi(*piatto(pp, 0.0), r.choice(colori), contorno=False)
            x += q


def _finestra(c, x, y, z, w, h, tende=None, seme=1, montanti=2, gocce=16):
    """Finestra blu di sera con le gocce, incollata alla parete di fondo (davanti verso -Y)."""
    M = T((x, y, z))
    c.aggiungi(*blocco(w + 0.16, 0.07, h + 0.16, 0.012), mat("crema"), M=M @ T((0, -0.02, h / 2)))
    c.aggiungi(*scatola(w, 0.02, h), materiale("vetro_sera", "#39598A", 0.2, emis=0.75), M=M @ T((0, -0.055, h / 2)), contorno=False)
    c.aggiungi(*blocco(w + 0.26, 0.18, 0.05, 0.012), mat("crema"), M=M @ T((0, -0.09, -0.09)))
    for i in range(1, montanti):
        c.aggiungi(*scatola(0.045, 0.03, h), mat("crema"), M=M @ T((-w / 2 + w * i / montanti, -0.065, h / 2)), contorno=False)
    c.aggiungi(*scatola(w, 0.03, 0.04), mat("crema"), M=M @ T((0, -0.065, h * 0.62)), contorno=False)
    r = random.Random(seme)
    for i in range(gocce):
        gx, gz, l = r.uniform(-w / 2 + 0.05, w / 2 - 0.05), r.uniform(0.08, h - 0.12), r.uniform(0.05, 0.12)
        v = [(gx, -0.069, gz + l), (gx - 0.012, -0.069, gz), (gx, -0.069, gz - 0.02), (gx + 0.012, -0.069, gz)]
        c.aggiungi(v, [[0, 1, 2, 3]], materiale("goccia", "pioggia", 0.2, emis=0.9), M=M, contorno=False)
    if tende:
        c.aggiungi(*tubo([(-w / 2 - 0.32, -0.12, h + 0.14), (w / 2 + 0.32, -0.12, h + 0.14)], 0.022, 6), mat("ottone", 0.4), M=M)
        for s in (-1, 1):
            for k in range(4):
                c.aggiungi(*tubo([(s * (w / 2 + 0.22 - 0.085 * k), -0.12, h + 0.12), (s * (w / 2 + 0.23 - 0.07 * k), -0.11, h * 0.4), (s * (w / 2 + 0.22 - 0.08 * k), -0.12, -0.28)],
                                 [0.045, 0.045, 0.06], 6), mat(tende, 0.95), M=M, contorno=k == 0)


def _quadro(c, x, y, z, w, h, col):
    M = T((x, y, z))
    c.aggiungi(*blocco(w, 0.05, h, 0.01), mat("ottone", 0.5), M=M)
    c.aggiungi(*scatola(w - 0.08, 0.02, h - 0.08), mat("crema"), M=M @ T((0, -0.022, 0)), contorno=False)
    c.aggiungi(*scatola(w - 0.16, 0.02, h * 0.34), mat(col), M=M @ T((0, -0.026, -h * 0.16)), contorno=False)
    c.aggiungi(*cilindro(9, h * 0.11, None, 0.02), mat("ocra"), M=M @ T((w * 0.12, -0.026, h * 0.17)) @ Rx(90), contorno=False)


def _luce_morbida(nome, col, alfa, emis):
    """Materiale trasparente e luminoso per coni e chiazze di luce."""
    if nome in _MAT:
        return _MAT[nome]
    m = materiale(nome, col, 1.0, emis=emis)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alfa
    m.surface_render_method = "BLENDED"
    return m


def lampada(cono=True):
    """Lampada a stelo ambrata col suo cono di luce."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, 0.22), (0.03, 0.22), (0.06, 0.05), (0.06, 0)], 12), mat("noce_scuro"))
    c.aggiungi(*tubo([(0, 0, 0.05), (0, 0, 1.45)], 0.026, 7), mat("ottone", 0.35))
    v, f = anello(1.28, 0.33, 1.66, 0.19, 14, sopra=True)
    c.aggiungi(v, f, materiale("paralume", "ambra", 0.9, emis=0.45))
    c.aggiungi(*fascia(1.275, 0.334, 1.315, 0.322, 14), mat("mattone"), contorno=False)
    c.aggiungi(*ico(1, 0.035), mat("ottone", 0.35), M=T((0, 0, 1.69)))
    if cono:
        c.aggiungi(*anello(0.02, 0.95, 1.28, 0.32, 20), _luce_morbida("cono_luce", "ambra", 0.055, 0.5), contorno=False)
    return c.contorna(0.015)


def _libreria(c, x, y, w=1.5, h=1.62, p=0.34, seme=3):
    """Libreria piena di libri, contro la parete."""
    no, sc = mat("noce", 0.7), mat("noce_scuro", 0.8)
    M = T((x, y - p / 2, 0))
    c.aggiungi(*scatola(w - 0.02, 0.02, h - 0.02), sc, M=M @ T((0, p / 2 - 0.02, h / 2)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*blocco(0.07, p, h, 0.012), no, M=M @ T((s * (w / 2 - 0.035), 0, h / 2)))
    r = random.Random(seme)
    col = ["mattone", "ardesia", "muschio", "ocra", "lavanda", "turchese", "crema", "bordeaux"]
    ripiani = 3
    for k in range(ripiani + 1):
        z = 0.08 + (h - 0.115) * k / ripiani
        c.aggiungi(*blocco(w - 0.04, p, 0.06, 0.01), no, M=M @ T((0, 0, z)))
        if k == ripiani:
            break
        q = -w / 2 + 0.10
        while q < w / 2 - 0.15:
            l = r.uniform(0.06, 0.11)
            a = r.uniform(0.27, 0.41)
            if r.random() < 0.10:
                q += 0.12
                continue
            c.aggiungi(*scatola(l - 0.008, p * 0.62, a), mat(r.choice(col), 0.8), M=M @ T((q + l / 2, -0.02, z + 0.03 + a / 2)), contorno=False)
            q += l


def salotto(W=LARGA, D=FONDA):
    """Parquet noce, tappeto ovale ocra, libreria, finestra che gocciola, credenzina, lampada a stelo."""
    c = Costruttore()
    _guscio(c, W, D, "muro_salotto")
    _doghe(c, W, D, [mat("noce"), materiale("noce_b", "#805840"), materiale("noce_c", "#744D35")], seme=3)
    # tappeto ovale a anelli, poco contrastato, al centro del pavimento
    cx, cy = (W * 0.10 if W > D else 0.0), D * (0.50 if W > D else 0.60)
    a, b = min(W * 0.36, 2.6), min(D * 0.24, 1.55)
    for k, col, z in ((1.0, "ocra_scuro", 0.006), (0.93, "ocra", 0.010), (0.70, "ocra_chiaro", 0.013), (0.64, "ocra", 0.016), (0.34, "ocra_scuro", 0.019), (0.28, "ocra", 0.022)):
        c.aggiungi(*piatto([(cx + a * k * math.cos(2 * math.pi * i / 36), cy + b * k * math.sin(2 * math.pi * i / 36)) for i in range(36)], z), mat(col, 0.98), contorno=False)
    h = W / 2
    _libreria(c, -h + 0.92, D, 1.6)
    _finestra(c, h - 1.25, D, 0.62, 1.15, 0.98, "mattone", 5)
    # credenzina sotto la finestra con la radio
    c.aggiungi(*blocco(1.25, 0.30, 0.34, 0.02), mat("noce", 0.7), M=T((h - 1.25, D - 0.18, 0.23)))
    for s in (-1, 1):
        c.aggiungi(*scatola(0.54, 0.012, 0.23), mat("noce_chiaro"), M=T((h - 1.25 + s * 0.30, D - 0.335, 0.23)), contorno=False)
        c.aggiungi(*ico(1, 0.024), mat("ottone", 0.4), M=T((h - 1.25 + s * 0.08, D - 0.35, 0.25)), contorno=False)
    _quadro(c, -h + 2.12, D - 0.02, 1.22, 0.46, 0.56, "turchese")
    if W > 7:
        _libreria(c, -h + 3.4, D, 1.6, seme=8)
        _finestra(c, h - 3.4, D, 0.62, 1.15, 0.98, "mattone", 9)
    c.unisci(lampada(), M=T((-h + 0.42, D * 0.27 if W < D else D * 0.72, 0)))
    return c


def cucina(W=LARGA, D=FONDA):
    """Piastrelle salvia, credenza coi piatti, fornelli e lavello sotto la finestra, pentole appese."""
    c = Costruttore()
    _guscio(c, W, D, "muro_cucina", "muschio_scuro")
    nx, ny = max(2, round(W / 0.52)), max(2, round(D / 0.52))
    lx, ly = W / nx, D / ny
    c.aggiungi(*scatola(W, D, 0.06), materiale("fuga", "#87997B"), M=T((0, D / 2, -0.036)), contorno=False)
    for i in range(nx):
        for j in range(ny):
            x, y = -W / 2 + lx * (i + 0.5), ly * (j + 0.5)
            c.aggiungi(*piatto([(x - lx / 2 + 0.007, y - ly / 2 + 0.007), (x + lx / 2 - 0.007, y - ly / 2 + 0.007), (x + lx / 2 - 0.007, y + ly / 2 - 0.007), (x - lx / 2 + 0.007, y + ly / 2 - 0.007)], 0.0),
                       mat("salvia" if (i + j) % 2 else "salvia_chiaro", 0.5), contorno=False)
    # fila di piastrelle crema sulla parete
    for i in range(nx * 2):
        c.aggiungi(*scatola(lx / 2 - 0.014, 0.012, 0.22), mat("crema", 0.4), M=T((-W / 2 + lx / 2 * (i + 0.5), D - 0.006, 0.86)), contorno=False)
    h = W / 2
    # credenza
    M = T((-h + 0.80, D - 0.19, 0))
    c.aggiungi(*blocco(1.35, 0.38, 0.66, 0.02), mat("turchese", 0.6), M=M @ T((0, 0, 0.34)))
    c.aggiungi(*blocco(1.41, 0.42, 0.05, 0.012), mat("noce_chiaro"), M=M @ T((0, 0, 0.69)))
    c.aggiungi(*blocco(1.30, 0.24, 0.05, 0.012), mat("noce_chiaro"), M=M @ T((0, 0.06, 1.14)))
    c.aggiungi(*blocco(1.35, 0.26, 0.05, 0.012), mat("noce_chiaro"), M=M @ T((0, 0.06, 1.62)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.05, 0.24, 0.92, 0.012), mat("turchese", 0.6), M=M @ T((s * 0.64, 0.06, 1.17)))
        c.aggiungi(*scatola(0.56, 0.012, 0.46), mat("turchese_chiaro", 0.6), M=M @ T((s * 0.32, -0.193, 0.36)), contorno=False)
        c.aggiungi(*ico(1, 0.026), mat("ottone", 0.4), M=M @ T((s * 0.09, -0.21, 0.42)), contorno=False)
    for i in range(4):
        for z, r in ((0.90, 0.145), (1.36, 0.15)):
            Mp = M @ T((-0.45 + 0.30 * i, 0.07, z)) @ Rx(78)
            c.aggiungi(*cilindro(12, r, None, 0.03), mat("crema", 0.3), M=Mp, contorno=False)
            c.aggiungi(*cilindro(12, r * 0.6, None, 0.034), mat("lavanda" if i % 2 else "ocra", 0.3), M=Mp, contorno=False)
    # fornelli e piano col lavello
    F = T((h - 2.02, D - 0.27, 0))
    c.aggiungi(*blocco(0.78, 0.54, 0.74, 0.02), mat("crema", 0.4), M=F @ T((0, 0, 0.38)))
    c.aggiungi(*scatola(0.56, 0.015, 0.32), mat("ferro", 0.3), M=F @ T((0, -0.272, 0.32)), contorno=False)
    c.aggiungi(*scatola(0.44, 0.018, 0.20), materiale("forno", "fuoco", 0.5, emis=0.5), M=F @ T((0, -0.273, 0.31)), contorno=False)
    c.aggiungi(*tubo([(-0.26, -0.31, 0.53), (0.26, -0.31, 0.53)], 0.018, 6), mat("ottone", 0.4), M=F, contorno=False)
    for x in (-0.19, 0.19):
        for y in (-0.12, 0.13):
            c.aggiungi(*cilindro(12, 0.115, None, 0.02), mat("ferro"), M=F @ T((x, y, 0.76)), contorno=False)
            c.aggiungi(*cilindro(10, 0.06, None, 0.025), mat("ombra"), M=F @ T((x, y, 0.762)), contorno=False)
    L = T((h - 0.86, D - 0.27, 0))
    c.aggiungi(*blocco(1.46, 0.52, 0.68, 0.02), mat("turchese", 0.6), M=L @ T((0, 0, 0.35)))
    c.aggiungi(*blocco(1.50, 0.56, 0.06, 0.012), mat("noce_chiaro"), M=L @ T((0, 0, 0.72)))
    c.aggiungi(*blocco(0.66, 0.38, 0.03, 0.01), mat("grigio", 0.3), M=L @ T((0.22, 0, 0.755)), contorno=False)
    c.aggiungi(*scatola(0.54, 0.27, 0.01), mat("ferro", 0.3), M=L @ T((0.22, 0, 0.772)), contorno=False)
    c.aggiungi(*tubo([(0.22, 0.22, 0.75), (0.22, 0.22, 0.93), (0.22, 0.12, 0.95), (0.22, 0.07, 0.90)], 0.018, 6), mat("ottone", 0.35), M=L)
    for s in (-0.5, 0.0, 0.5):
        c.aggiungi(*scatola(0.44, 0.012, 0.48), mat("turchese_chiaro", 0.6), M=L @ T((s * 0.94, -0.262, 0.36)), contorno=False)
    _finestra(c, h - 0.80, D, 1.02, 0.95, 0.62, None, 6)
    # pentole appese alla sbarra
    c.aggiungi(*tubo([(h - 2.42, D - 0.10, 1.62), (h - 1.62, D - 0.10, 1.62)], 0.018, 6), mat("ottone", 0.35))
    for i, (r, col) in enumerate(((0.13, "ocra"), (0.105, "mattone"), (0.085, "ardesia"))):
        x = h - 2.30 + 0.28 * i
        c.aggiungi(*cilindro(12, r, None, 0.06), mat(col, 0.35), M=T((x, D - 0.08, 1.25 + (0.13 - r))) @ Rx(90))
        c.aggiungi(*scatola(0.035, 0.03, 0.24), mat("ferro", 0.4), M=T((x, D - 0.09, 1.49)), contorno=False)
    if W > 7:                                                  # in orizzontale la parete ha posto per un frigo e un'altra finestra
        c.aggiungi(*blocco(0.80, 0.50, 1.50, 0.08, 2), mat("crema", 0.35), M=T((-h + 2.1, D - 0.26, 0.76)))
        c.aggiungi(*scatola(0.78, 0.012, 0.02), mat("grigio"), M=T((-h + 2.1, D - 0.512, 1.02)), contorno=False)
        c.aggiungi(*blocco(0.04, 0.05, 0.28, 0.01), mat("ottone", 0.35), M=T((-h + 1.82, D - 0.53, 0.82)), contorno=False)
        _finestra(c, -h + 3.6, D, 0.72, 1.1, 0.85, "ocra", 11)
    # stuoia davanti al lavello
    c.aggiungi(*blocco(1.10, 0.46, 0.02, 0.008), mat("ocra", 0.95), M=T((h - 0.95, D - 0.86, 0.01)), contorno=False)
    for y in (-0.15, 0.15):
        c.aggiungi(*scatola(1.02, 0.03, 0.004), mat("crema", 0.95), M=T((h - 0.95, D - 0.86 + y, 0.022)), contorno=False)
    return c


def veranda(W=LARGA, D=FONDA, cesta=True):
    """Assi grigioazzurre, vetrata su tutta la parete, fili col bucato, fioriere, lampo in lontananza."""
    c = Costruttore()
    ce = mat("crema", 0.7)
    h = W / 2
    _doghe(c, W, D, [materiale("asse_a", "#77808C"), materiale("asse_b", "#7E8792"), materiale("asse_c", "#717A87")], 0.34, 2.4, 4, "ardesia", verticali=True)
    # muretto basso, vetri, montanti e architrave
    c.aggiungi(*scatola(W + 0.24, 0.12, 0.34), mat("lavanda_scuro"), M=T((0, D + 0.06, 0.17)), contorno=False)
    c.aggiungi(*scatola(W, 0.02, ALTO - 0.34), materiale("vetro_notte", "#30496F", 0.2, emis=0.7), M=T((0, D + 0.10, 0.34 + (ALTO - 0.34) / 2)), contorno=False)
    # colline e nuvole dietro il vetro
    hill = [(-h, 0.36)] + [(-h + W * i / 14, 0.62 + 0.14 * math.sin(i * 1.1) + 0.08 * math.sin(i * 2.3)) for i in range(15)] + [(h, 0.36)]
    c.aggiungi([(x, D + 0.085, z) for x, z in hill], [list(range(len(hill)))], materiale("colline", "#1F2E48", 0.9, emis=0.6), contorno=False)
    for x, z, r in ((-0.30, 1.62, 0.20), (-0.08, 1.70, 0.26), (0.18, 1.64, 0.20), (0.36, 1.70, 0.15)):
        c.aggiungi(*cilindro(12, r, None, 0.01), materiale("nuvola", "#5E7598", 0.9, emis=0.6), M=T((h - 1.25 + x, D + 0.082, min(z, ALTO - r))) @ Rx(90), contorno=False)
    # il lampo
    zz = [(0.02, 1.52), (-0.13, 1.18), (0.0, 1.18), (-0.10, 0.80), (0.17, 1.28), (0.05, 1.28), (0.16, 1.52)]
    c.aggiungi([(h - 1.25 + x, D + 0.072, z) for x, z in zz], [[0, 1, 2, 5, 6], [2, 3, 4, 5]], materiale("lampo", "lampo", 0.5, emis=3.0), contorno=False)
    n = max(4, round(W / 1.04))
    for i in range(n + 1):
        c.aggiungi(*scatola(0.08, 0.10, ALTO - 0.30), ce, M=T((-h + W * i / n, D + 0.05, 0.34 + (ALTO - 0.34) / 2)), contorno=False)
    c.aggiungi(*scatola(W + 0.24, 0.18, 0.08), ce, M=T((0, D + 0.05, ALTO)), contorno=False)
    c.aggiungi(*scatola(W + 0.24, 0.20, 0.06), ce, M=T((0, D + 0.03, 0.36)), contorno=False)
    r = random.Random(3)
    for i in range(int(16 * W)):
        x, z, l = r.uniform(-h + 0.05, h - 0.05), r.uniform(0.5, ALTO - 0.15), r.uniform(0.07, 0.15)
        c.aggiungi([(x, D + 0.07, z), (x + 0.012, D + 0.07, z), (x - l * 0.25 + 0.012, D + 0.07, z - l), (x - l * 0.25, D + 0.07, z - l)], [[0, 1, 2, 3]], materiale("goccia", "pioggia", 0.2, emis=0.9), contorno=False)
    for s in (-1, 1):                                             # bordi laterali: muretto col telaio
        c.aggiungi(*scatola(0.12, D, 0.34), mat("lavanda_scuro"), M=T((s * (h + 0.06), D / 2, 0.17)), contorno=False)
        c.aggiungi(*scatola(0.14, D, 0.05), ce, M=T((s * (h + 0.06), D / 2, 0.365)), contorno=False)
    # fili col bucato, vicini al fondo per lasciare libero il pavimento
    zf = 1.52
    y = D - 0.42
    for s in (-1, 1):
        c.aggiungi(*tubo([(s * (h - 0.14), y, 0), (s * (h - 0.14), y, zf + 0.06)], 0.035, 7), mat("noce", 0.7))
    c.aggiungi(*tubo([(-h + 0.14, y, zf), (0, y, zf - 0.05), (h - 0.14, y, zf)], 0.012, 5), mat("crema"), contorno=False)
    x = -h + 0.42
    k = 0
    col = [("crema", 0.62, 0.62), ("mattone", 0.44, 0.50), ("calzino", 0.14, 0.32), ("calzino", 0.14, 0.32), ("lavanda", 0.56, 0.56), ("ocra", 0.40, 0.44), ("calzino", 0.14, 0.32), ("turchese", 0.50, 0.58)]
    while x < h - 0.6 or k < 3:
        nome, l, a = col[k % len(col)]
        k += 1
        if x + l > h - 0.2:
            break
        M = T((x + l / 2, y, zf - 0.03))
        if nome == "calzino":
            c.aggiungi(*blocco(0.11, 0.03, a, 0.01), mat("ardesia"), M=M @ T((0, 0, -a / 2)))
            c.aggiungi(*blocco(0.17, 0.034, 0.10, 0.01), mat("ardesia"), M=M @ T((0.035, 0, -a + 0.04)))
            c.aggiungi(*scatola(0.115, 0.036, 0.05), mat("crema"), M=M @ T((0, 0, -0.05)), contorno=False)
        elif nome in ("mattone", "ocra"):                         # maglietta
            c.aggiungi(*blocco(l * 0.72, 0.03, a, 0.01), mat(nome, 0.95), M=M @ T((0, 0, -a / 2)))
            for s in (-1, 1):
                c.aggiungi(*blocco(l * 0.24, 0.028, 0.18, 0.01), mat(nome, 0.95), M=M @ T((s * l * 0.42, 0, -0.13)) @ Ry(s * 28))
        else:                                                     # lenzuolo coi bordi mossi
            m, v = 8, []
            for zz_ in (0.0, -a):
                for i in range(m + 1):
                    v.append((-l / 2 + l * i / m, 0.03 * math.sin(i * 1.7) * (1 if zz_ else 0.3), zz_))
            c.aggiungi(v, [[i, i + 1, i + m + 2, i + m + 1] for i in range(m)], mat(nome, 0.95), M=M)
            c.aggiungi(*scatola(l, 0.02, 0.05), mat("crema" if nome != "crema" else "lavanda"), M=M @ T((0, -0.028, -a + 0.09)), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*scatola(0.022, 0.05, 0.08), mat("noce_chiaro"), M=M @ T((s * l * 0.3, 0, 0.01)), contorno=False)
        x += l + 0.10
    # fioriere basse contro il muretto e cesta del bucato
    for x in (-h + 0.62, h - 0.66):
        c.aggiungi(*blocco(0.90, 0.22, 0.22, 0.02), mat("coccio", 0.8), M=T((x, D - 0.12, 0.11)))
        for i in range(5):
            _foglia(c, T((x - 0.34 + 0.17 * i, D - 0.12, 0.21)) @ Rz(160 + 40 * (i % 2)) @ Rx(48), 0.26, 0.075, "foglia" if i % 2 else "foglia_scura")
    if not cesta:                                                 # negli sprite del gioco ingombrerebbe il pavimento
        return c
    M = T((h - 0.42, D - 0.78, 0))
    c.aggiungi(*tornio([(0, 0.22), (0.26, 0.28), (0.26, 0.245), (0.12, 0.22), (0.12, 0)], 12), mat("ocra", 0.9), M=M)
    c.aggiungi(*sfera(8, 5, 0.19), mat("crema", 0.95), M=M @ T((-0.03, 0, 0.20)) @ Sc(1, 1, 0.55), contorno=False)
    c.aggiungi(*sfera(7, 5, 0.12), mat("lavanda", 0.95), M=M @ T((0.10, -0.06, 0.26)) @ Sc(1, 1, 0.6), contorno=False)
    return c


def baita(W=LARGA, D=FONDA):
    """Assi grezze, camino acceso di pietra, legna, sci alla parete, tappeto a quadri."""
    c = Costruttore()
    h = W / 2
    _guscio(c, W, D, "asse_scura", "noce_scuro", "noce_chiaro")
    # rivestimento a tronchi
    for k in range(7):
        c.aggiungi(*tubo([(-h, D - 0.0, 0.16 + 0.265 * k), (h, D - 0.0, 0.16 + 0.265 * k)], 0.125, 8, 0.75), mat("asse" if k % 2 else "asse_scura", 0.9), contorno=False)
    _doghe(c, W, D, [materiale("grezza_a", "#8A6748"), materiale("grezza_b", "#826044"), materiale("grezza_c", "#906D4E")], 0.36, 2.2, 8, "noce_scuro", verticali=True)
    # camino
    x = -h + 1.15
    M = T((x, D - 0.24, 0))
    pi, ps = mat("grigio", 0.9), materiale("pietra_scura", "#74727E", 0.9)
    c.aggiungi(*scatola(1.40, 0.44, 1.08), ps, M=M @ T((0, 0.02, 0.54)), contorno=False)
    r = random.Random(6)
    for z in range(4):                                             # pietre attorno alla bocca
        for i in range(5):
            px, pz = -0.56 + 0.28 * i + (0.05 if z % 2 else -0.05), 0.14 + 0.265 * z
            if abs(px) < 0.38 and pz < 0.75:
                continue
            c.aggiungi(*blocco(0.255, 0.10, 0.235, 0.035), pi if r.random() < 0.6 else mat("lavanda", 0.9), M=M @ T((max(-0.6, min(0.6, px)), -0.20, pz)), contorno=False)
    c.aggiungi(*scatola(0.72, 0.03, 0.70), mat("ombra"), M=M @ T((0, -0.205, 0.36)), contorno=False)
    c.aggiungi(*blocco(1.60, 0.56, 0.10, 0.02), mat("noce", 0.7), M=M @ T((0, -0.03, 1.13)))
    c.aggiungi(*scatola(0.92, 0.34, ALTO - 1.18), pi, M=M @ T((0, 0.06, 1.18 + (ALTO - 1.18) / 2)), contorno=False)
    for i in range(6):
        c.aggiungi(*blocco(0.28, 0.05, 0.20, 0.03), mat("lavanda" if i % 3 == 0 else "grigio", 0.9), M=M @ T((-0.29 + 0.29 * (i % 3), -0.12, 1.34 + 0.27 * (i // 3))), contorno=False)
    c.aggiungi(*blocco(1.50, 0.34, 0.07, 0.02), ps, M=M @ T((0, -0.40, 0.035)))
    for s, z in ((-1, 0.12), (1, 0.12), (0, 0.21)):
        c.aggiungi(*tubo([(-0.24 + 0.05 * s, -0.27 + 0.05 * s, z), (0.24 + 0.05 * s, -0.25 - 0.05 * s, z)], 0.055, 7), mat("noce_scuro"), M=M)
    for x_, l, col, em in ((-0.13, 0.32, "fuoco", 3.0), (0.12, 0.36, "fuoco", 3.0), (0.0, 0.48, "fuoco", 3.0), (0.02, 0.28, "ambra", 5.0)):
        c.aggiungi(*tornio([(0.0, 0.05), (0.12 * l / 0.4, 0.10), (0.6 * l, 0.055), (l, 0)], 7), materiale("fiamma_" + col, col, 0.8, emis=em), M=M @ T((x_, -0.27 - (0.05 if col == "ambra" else 0), 0.20)) @ Sc(1, 0.6, 1), contorno=False)
    # sulla mensola: orologio e candele
    c.aggiungi(*cilindro(12, 0.12, None, 0.08), mat("crema"), M=M @ T((0, -0.16, 1.31)) @ Rx(90))
    c.aggiungi(*scatola(0.015, 0.01, 0.075), mat("ombra"), M=M @ T((0, -0.205, 1.34)), contorno=False)
    c.aggiungi(*scatola(0.055, 0.01, 0.015), mat("ombra"), M=M @ T((0.025, -0.205, 1.31)), contorno=False)
    for s in (-1, 1):
        c.aggiungi(*cilindro(8, 0.04, None, 0.17), mat("crema"), M=M @ T((s * 0.58, -0.15, 1.265)), contorno=False)
        c.aggiungi(*sfera(6, 5, 0.032), materiale("fiamma_ambra", "ambra", 0.8, emis=5.0), M=M @ T((s * 0.58, -0.15, 1.39)) @ Sc(0.8, 0.8, 1.5), contorno=False)
    # sci incrociati e finestrella
    sx = h - 1.85
    for s in (-1, 1):
        Ms = T((sx, D - 0.16 - 0.03 * s, 0.92)) @ Ry(s * 13)
        c.aggiungi(*blocco(0.095, 0.035, 1.55, 0.012), mat("mattone", 0.5), M=Ms)
        c.aggiungi(*blocco(0.095, 0.035, 0.18, 0.012), mat("mattone", 0.5), M=Ms @ T((0, -0.045, 0.83)) @ Rx(28))
        c.aggiungi(*scatola(0.10, 0.04, 0.10), mat("crema"), M=Ms @ T((0, 0, 0.46)), contorno=False)
        c.aggiungi(*blocco(0.12, 0.07, 0.20, 0.015), mat("ombra"), M=Ms @ T((0, -0.03, -0.12)), contorno=False)
    _finestra(c, h - 0.78, D - 0.10, 0.72, 0.80, 0.78, "muschio", 7, gocce=10)
    if W > 7:
        _finestra(c, -h + 3.3, D - 0.10, 0.72, 0.80, 0.78, "muschio", 9, gocce=10)
        _libreria(c, h - 3.4, D - 0.12, 1.3, 1.2, seme=5)
    # catasta di legna bassa e tappeto a quadri
    for i, (px, z) in enumerate(((0, 0.10), (0.21, 0.10), (0.42, 0.10), (0.63, 0.10), (0.105, 0.275), (0.315, 0.275), (0.525, 0.275), (0.21, 0.45), (0.42, 0.45))):
        Ml = T((h - 1.15 + px, D - 0.32, z)) @ Rx(90)
        c.aggiungi(*cilindro(9, 0.10, None, 0.40), mat("noce", 0.9), M=Ml)
        c.aggiungi(*cilindro(9, 0.075, None, 0.405), mat("noce_chiaro", 0.9), M=Ml, contorno=False)
        c.aggiungi(*cilindro(8, 0.035, None, 0.41), mat("ocra_chiaro", 0.9), M=Ml, contorno=False)
    lx, ly = min(W * 0.52, 3.2), min(D * 0.32, 2.2)
    cy = D * 0.56 if W < D else D * 0.45
    n, m = 12, max(6, round(12 * ly / lx))
    c.aggiungi(*blocco(lx + 0.08, ly + 0.08, 0.014, 0.004), mat("bordeaux", 0.98), M=T((0, cy, 0.007)), contorno=False)
    for i in range(n):
        for j in range(m):
            tono = (i % 3 == 0) + (j % 3 == 0)
            mt = materiale("plaid_%d" % tono, ("#8E4A3E", "#A3604B", "#BC8A66")[tono], 0.98)
            x0, y0 = -lx / 2 + lx * i / n, cy - ly / 2 + ly * j / m
            c.aggiungi(*piatto([(x0, y0), (x0 + lx / n, y0), (x0 + lx / n, y0 + ly / m), (x0, y0 + ly / m)], 0.0165), mt, contorno=False)
    return c


STANZE = {"salotto": salotto, "cucina": cucina, "veranda": veranda, "baita": baita}


def stanza(nome, W=LARGA, D=FONDA):
    """Stanza col contorno solo sui mobili (pavimento e muri restano puliti)."""
    return STANZE[nome](W, D).contorna(0.014)


# modelli senza pose e modelli con le pose (shape key): nome -> (funzione della posa, pose)
PEZZI = {
    "orecchio": orecchio, "coperta-stesa": coperta_stesa, "poltrona": poltrona, "persona": persona,
    **FACCENDE, "bollitore-fischia": (lambda: bollitore(True)),
    **{n: f for n, f in OSTACOLI.items()},
    **{n + "-caduto": (lambda f=f: f(True)) for n, f in OSTACOLI.items()},
    "onde-suono": onde_suono, "tavolino": tavolino, "lampada": lampada, **MOBILI,
    **{"stanza-" + n: (lambda n=n: stanza(n)) for n in STANZE},
}
CON_POSE = {"budino": (gatto, POSE_GATTO), "mano": (mano, POSE_MANO), "braccio-sinistro": (braccio_sinistro, POSE_BRACCIO), "topo": (topo, POSE_TOPO)}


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


def luce_punto(nome, pos, forza, colore, raggio=0.25):
    ld = bpy.data.lights.new(nome, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = forza, lineare(colore)[:3], raggio
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    return ob


def luce_faro(nome, pos, verso, forza, colore, apertura=95, raggio=0.2):
    ld = bpy.data.lights.new(nome, "SPOT")
    ld.energy, ld.color, ld.shadow_soft_size = forza, lineare(colore)[:3], raggio
    ld.spot_size, ld.spot_blend = rad(apertura), 0.8
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(verso) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera_gioco(sc, x, y, alto):
    """Camera del gioco: ortografica, inclinata di 55 gradi, centrata sul punto (x, y) del pavimento;
    alto = quante unità entrano nel lato lungo dell'immagine."""
    g = rad(INCLINAZIONE)
    return camera(sc, (x, y - 30 * math.cos(g), 30 * math.sin(g)), (x, y, 0), orto=alto)


def luci_stanza(sc, nome, W, D):
    """Sera di pioggia: penombra azzurra dalle finestre, calda vicino alla poltrona."""
    mondo(sc, "#9AA0C2", 0.62)
    luce("sera", 1.35, "#AFC0EA", direzione=(-0.30, -0.42, -0.95), ang=12)
    calda = {"salotto": "#FFC47E", "cucina": "#FFD09A", "veranda": "#FFC98C", "baita": "#FFB067"}[nome]
    luce_punto("lampada_sopra", (-W * 0.28, D * 0.22, 3.0), 210, calda, 0.5)
    luce_punto("lampadario", (W * 0.05, D * 0.72, 3.6), 130, "#FFDDB4", 0.8)
    if nome == "baita":
        luce_punto("camino", (-W / 2 + 1.15, D - 0.95, 0.5), 45, "#FF9A50", 0.2)
    if nome == "veranda":
        luce_punto("lampo", (W / 2 - 1.25, D - 0.5, 2.4), 45, "#BFD4FF", 0.6)
    if nome == "cucina":
        luce_punto("cappa", (0.4, D - 1.0, 2.6), 55, calda, 0.4)


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEEEEA", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(200, 200, 0.1), materiale("vetrina", "#D6D4CE", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, y, rz=0, k=1.0, z=0.0):
        oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k, k, k))

    def fila(voci, x0, x1, y, k=1.0, rz=0):
        for i, v in enumerate(voci):
            metti(v, x0 + (x1 - x0) * i / max(1, len(voci) - 1), y, rz, k)

    # 1. le quattro stanze
    for i, n in enumerate(STANZE):
        metti(stanza(n), -8.4 + 5.6 * i, 7.5, 0, 0.88, 0.03)
    # 2. poltrona montata, poltrona e persona da sole, mobili
    metti(seduta("dorme"), -9.8, 3.9, 0, 1.15)
    metti(seduta("beato", "riposo"), -6.6, 3.9, 0, 1.15)
    metti(poltrona(), -3.5, 3.9, 0, 1.0)
    metti(persona(), -1.0, 3.7, 0, 1.0)
    metti(divanetto(), 1.75, 4.2, 0, 1.1)
    metti(tavolo_te(), 4.0, 4.2, 0, 1.1)
    metti(pouf(), 5.7, 4.2, 0, 1.1)
    metti(tavolino(), 7.2, 4.2, 0, 1.1)
    metti(attaccapanni(), 8.6, 4.2, 0, 1.0)
    metti(lampada(False), 10.2, 4.2, 0, 1.0)
    # 3. Budino: otto pose
    fila([gatto(p) for p in POSE_GATTO], -9.8, 9.9, 0.35, 1.62)
    # 4. mani, braccio che accarezza, orecchio, topo
    metti(mano("aperta"), -10.0, -2.5, 0, 2.5)
    metti(mano("stringe"), -8.2, -2.5, 0, 2.5)
    metti(mano("silenzio"), -6.5, -2.5, 0, 2.5)
    metti(braccio_sinistro("carezza_1"), -3.6, -3.05, 0, 1.4, -1.0)
    metti(orecchio(), -2.2, -2.75, 0, 3.6, 0.2)
    metti(topo("corre_1"), -0.4, -2.4, 145, 2.2)
    metti(topo("corre_2"), 1.5, -2.4, 145, 2.2)
    metti(onde_suono(), 3.5, -2.6, 0, 1.6)
    metti(coperta_stesa(), 5.8, -2.8, 0, 1.3)
    metti(manica([(7.6, -3.3, 0.2), (8.1, -2.4, 0.2), (9.0, -3.1, 0.2), (9.75, -2.35, 0.2)], 0.17, 0.19), 0, 0)
    metti(mano("aperta"), 10.0, -2.05, -42, 1.4)
    # 5. oggetti della lista
    nomi = list(FACCENDE)
    fila([FACCENDE[n]() for n in nomi[:7]] , -9.9, 9.9, -5.35, 2.75)
    fila([FACCENDE[n]() for n in nomi[7:]] + [bollitore(True)], -9.9, 9.6, -7.75, 2.75)
    # 6. ostacoli in piedi e caduti
    for i, f in enumerate(OSTACOLI.values()):
        metti(f(), -10.0 + 3.65 * i, -10.75, 0, 1.75)
        metti(f(True), -8.35 + 3.65 * i, -11.0, 0, 1.5)
    luce("principale", 2.3, "#FFF6EA", direzione=(0.45, 0.50, -0.95), ang=4)
    luce("riempimento", 0.7, "#EAF0F0", direzione=(-0.7, 0.5, -0.5), ang=25)
    camera_gioco(sc, 0, 1.35, 23.4)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def anello_piatto(x, y, r, l, z, mt, tratti=0):
    """Cerchio sul pavimento, pieno oppure a tratti (nel gioco lo disegna il canvas)."""
    c = Costruttore()
    n = tratti * 2 if tratti else 1
    for t in range(n):
        if tratti and t % 2:
            continue
        a0, a1 = 360 * t / n, 360 * (t + 1) / n
        m = 6 if tratti else 72
        p = [(x + r * math.cos(rad(a0 + (a1 - a0) * i / m)), y + r * math.sin(rad(a0 + (a1 - a0) * i / m))) for i in range(m + 1)]
        c.aggiungi(*nastro(p, l, z), mt, contorno=False)
    return c


def render_scena():
    """Il telefono è già in mano, ma si è corso troppo: il cerchio del rumore è rosso e fuori dalla
    soglia tratteggiata, il vaso dondola, Budino alza un orecchio e apre una fessura."""
    sc = svuota_scena()
    W, D = 5.0, 10.4

    def metti(c, x, y, rz=0, k=1.0, z=0.0, M=Matrix.Identity(4)):
        return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ Sc(k, k, k) @ M)

    luci_stanza(sc, "salotto", W, D)
    metti(stanza("salotto", W, D), 0, -0.4)
    # in basso: la poltrona
    px, py = 0.0, 2.0
    metti(seduta("fessura", "carezza_1"), px, py)
    metti(tavolino(), 1.88, 1.55)
    metti(tazza(), 1.74, 1.68, 0, 0.8, 0.68)
    metti(biscotti(), 2.04, 1.40, 0, 0.72, 0.68)
    # la manica gira attorno al vaso e ai libri, la mano stringe il telefono
    mx, my, giro = -0.45, 7.75, 40
    Mm = T((mx, my, 0.42)) @ Rz(giro)
    polso = Mm @ Vector((0, -0.22, 0.12))
    prima = Mm @ Vector((0, -0.62, 0.02))
    b = Vector(FINE_BRACCIO) + Vector((px, py, 0))
    metti(manica([tuple(b), (b.x + 0.12, b.y + 0.45, 0.62), (1.45, 4.05, 0.28), (1.78, 5.0, 0.22), (1.50, 5.85, 0.22), (0.80, 6.10, 0.22), (0.20, 6.45, 0.26), tuple(prima), tuple(polso)]), 0, 0)
    oggetto(mano("stringe").mesh("m"), Mm @ Sc(1.12, 1.12, 1.12))
    q = Mm @ Vector((0.0, 0.42, 0))
    metti(telefono(), q.x, q.y, 14, 1.15, 0.20)
    # rumore (rosso) oltre la soglia (tratteggiata)
    metti(anello_piatto(mx, my, 1.02, 0.055, 0.05, materiale("cerchio_rumore", "rumore", 0.8, emis=1.0)), 0, 0)
    metti(anello_piatto(mx, my, 0.70, 0.040, 0.055, materiale("cerchio_soglia", "crema", 0.8, emis=0.9), 14), 0, 0)
    # ostacoli: il vaso dondola accanto alla manica
    metti(vaso(), 0.88, 6.78, 0, 1.0, 0.0, attorno((0.15, 0, 0), Ry(13)))
    metti(libri(), 0.72, 5.05, 8)
    metti(campanello(), -1.75, 6.15)
    metti(topo("corre_1"), -0.80, 5.10, -62)
    metti(pianta(), -2.0, 8.75, 0, 1.0)
    metti(pouf(), 2.02, 7.0)
    # altre faccende in attesa
    metti(tavolo_te(), 1.45, 8.65, 180)
    metti(bollitore(True), 1.30, 8.65, 0, 0.95, 0.44)
    metti(gomitolo(), -1.80, 4.35, 0, 0.95)
    metti(telecomando(), 0.15, 5.75, 35, 0.95)
    camera_gioco(sc, 0, 5.60, 9.24)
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
    bpy.context.scene.render.threads_mode, bpy.context.scene.render.threads = "FIXED", 2          # la macchina è condivisa
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if SOLO == "glb" or (SOLO is None and not SOLO_RENDER):
        esporta_tutto()


if __name__ == "__main__":
    main()
