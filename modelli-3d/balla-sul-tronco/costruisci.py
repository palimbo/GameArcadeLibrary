"""
Balla sul Tronco - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
+X è la destra dello schermo, +Z l'alto, il davanti dei modelli guarda verso -Y. Nel gioco la camera è
ortografica e guarda dall'alto di 40 gradi (ALZO). Origine alla base, al centro: per i personaggi è il punto
del tronco su cui stanno i piedi, così le pose si scambiano senza spostare lo sprite; solo il tuffo sta per aria.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto(c).mesh(nome)):
    persona(nome, posa, **opz)   NOMI: berengario, castoro, gemelli, orsa, fornaia, postino, nonna
                                 pose in POSE_DI[nome]; opz: mutandoni="rossi|righe|stelle|dorati" (Berengario),
                                 coda=0..1 (castoro: 0 bassa, 1 alzata), espr="..." per cambiare faccia
    bottoni(posa, accesi)        i tre bottoni d'ottone di Berengario, nella stessa origine del corpo
    punti_bottoni(posa)          i loro centri nello spazio, se si preferisce disegnarli nel canvas
    tronco(tipo, fot)            tipo "grosso" | "sottile", fot 0..7: gli 8 fotogrammi del giro, che si ripete da solo
                                 (il disegno torna uguale ogni 120 gradi). Avanti = il tronco gira verso il fondo
    freccia(tipo, fot, verso)    la freccia bianca da sola: verso 1 = verso il fondo, -1 = verso di noi
    macchia_ghiaccio(tipo, angolo)   la lastra azzurra del Laghetto ghiacciato
    spruzzo(0..2), cerchi(0..2), corteccia(0..2), papera(posa), boa(tipo), cartello(nome), medaglia(), barchetta(posa)
    riva(nome)                   -> dizionario di strati: lontano, medio, vicino (visti di fronte, larghi 10,4)
    pubblico(posa)               "fermo" | "braccia_alzate": striscia di sagome da mettere fra medio e vicino

Stile: facce piatte, palette «Sagra del fiume», contorno inchiostro sottile (Solidify a normali invertite) su
personaggi e oggetti, niente contorno sulle rive. Il bianco puro è solo nella freccia e negli spruzzi.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Parametri generali (main() li cambia secondo gli argomenti)
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = QUI
PROVA = False
CAMPIONI = 48
THREAD = 0
rad = math.radians
ALZO = 40              # gradi della camera di gioco sopra l'orizzonte

# Palette «Sagra del fiume»
COL = {
    "acqua": "#4E7F78", "acqua_scura": "#2C4F4E", "abete": "#2F5D46", "larice": "#E0A02F", "ruggine": "#B8502A", "corteccia": "#6B4630",
    "legno": "#E3BE86", "cielo": "#FBE3B0", "rosso": "#C8372D", "inchiostro": "#1E2A26", "bianco": "#FFFFFF",
    # personaggi
    "baffi": "#B5522B", "berretto": "#4E8A50", "berretto_scuro": "#3B6E40", "crema": "#F7EBD0", "rosso_scuro": "#A32A24", "oro": "#E2AE3C", "oro_scuro": "#B98327",
    "ottone": "#D9A441", "ottone_chiaro": "#FFD36B", "ottone_spento": "#7C5A45",
    "castoro": "#7A4A2B", "castoro_chiaro": "#B9855A", "castoro_scuro": "#52301D", "cammello": "#C79A5B", "cammello_scuro": "#A67B42",
    "orsa": "#5B3A29", "orsa_chiara": "#B98A63", "lilla": "#C3A4DE", "lilla_chiaro": "#DCC8EE", "lilla_scuro": "#9A78BD",
    "pesca": "#E08F62", "farina": "#EFE6D6", "blu": "#35609C", "blu_scuro": "#24457A", "cuoio": "#9A5E34", "cuoio_scuro": "#74431F",
    "prugna": "#8A4F7D", "prugna_scuro": "#6B3A61", "capelli_grigi": "#CFCDC6", "capelli_neri": "#33251F", "capelli_mori": "#4A2E22",
    "pelle_chiara": "#F2C7A5", "pelle_rosa": "#EDB08F", "pelle_bruna": "#A26B47", "pelle_oliva": "#D9A277", "pelle_nonna": "#F0CDB4",
    "occhio": "#FFF6E4", "bocca": "#5A2224", "lingua": "#E2807F", "guancia": "#E58C78", "palpebra": "#D99C7C",
    # natura
    "corteccia_scura": "#4B2F20", "corteccia_2": "#7D553A", "corteccia_3": "#5E3C29", "muschio": "#7C9A3E", "muschio_2": "#93B04E",
    "scorticato": "#D9A867", "scorticato_2": "#C9944F", "anello": "#C99A5C", "ghiaccio": "#A9DDEE", "ghiaccio_2": "#D3F0F5",
    "abete_2": "#3B7055", "abete_3": "#274C3A", "larice_2": "#EDB94E", "larice_3": "#C98427", "prato": "#8E9A48", "prato_2": "#A8A855", "terra": "#8C6A42",
    "colle": "#B9AF6C", "colle_2": "#CDBB79", "pietra": "#9C9A88", "pietra_2": "#B5B19B", "canna": "#B98F4A",
    "neve": "#E9F0EF", "neve_2": "#CFDFE4", "abete_neve": "#4A7A72", "colle_neve": "#BBD0D8",
    "notte": "#22395A", "notte_2": "#2C4A6E", "notte_3": "#1B2D49", "prato_notte": "#34506A", "luna": "#FFF0C2", "lanterna": "#FFB25A", "lanterna_2": "#F07B4E", "lanterna_3": "#FFD98A",
    "folla_1": "#5C6B4A", "folla_2": "#8A5A3C", "folla_3": "#4B5F63", "folla_4": "#A0763F", "folla_5": "#6E4A52",
    "papera": "#F0C24B", "becco": "#E0782F", "schiuma": "#D6E8E0", "onda": "#5D8E86", "onda_2": "#447069",
    "contorno": "#1E2A26",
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
    em.inputs["Color"].default_value = lineare("contorno")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare("contorno")
    _MAT[nome] = m
    return m


def materiale_contorno_glb():
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb", "contorno", rough=1.0)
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

    def aggiungi_misti(self, verts, facce, nomi, M=None, contorno=True):
        """Come aggiungi, ma con il nome di un colore per ogni faccia (righe, scaglie)."""
        self.aggiungi(verts, facce, mat(nomi[0]), M, contorno)
        for i, n in enumerate(nomi):
            m = mat(n)
            if m not in self.mats:
                self.mats.append(m)
            self.m[len(self.m) - len(facce) + i] = self.mats.index(m)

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
        vs = [v.co.copy() for v in em.vertices]
        orig = [Vector(self.v[i]) for i in uso]
        for k in range(len(orig), len(vs)):   # sugli spigoli molto acuti lo spessore uniforme farebbe degli aghi: si accorciano
            d = vs[k] - orig[k - len(orig)]
            if d.length > spess * 2.2:
                vs[k] = orig[k - len(orig)] + d.normalized() * spess * 2.2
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


# ---------------------------------------------------------------------------
# Aiuti
# ---------------------------------------------------------------------------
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



# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
I4 = Matrix.Identity(4)
SPESS = 0.012          # spessore del contorno
FINITURE = {"ottone": (0.32, 0.35), "ottone_chiaro": (0.30, 0.30), "ottone_spento": (0.6, 0.2), "oro": (0.36, 0.30), "oro_scuro": (0.4, 0.3),
            "crema": (0.5, 0.0), "acqua": (0.55, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.7, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        c.contorna(spess)
        c.contornato = True
    return c


def E(c, x, y, z, rx, ry, rz, col, R=I4, seg=10, an=7, cont=True, M=I4):
    """Ellissoide."""
    c.aggiungi(*sfera(seg, an), mat(col), M=M @ T((x, y, z)) @ R @ Sc(rx, ry, rz), contorno=cont)


def Tu(c, pti, r, col, lati=6, cont=True, M=I4):
    """Tubetto lungo una polilinea."""
    c.aggiungi(*tubo(pti, r, lati), mat(col), M=M, contorno=cont)


def B(c, x, y, z, sx, sy, sz, col, b=0.02, R=I4, cont=True, M=I4):
    """Blocco smussato con il centro in (x, y, z); con b = 0 resta un semplice parallelepipedo."""
    c.aggiungi(*(blocco(sx, sy, sz, b) if b else scatola(sx, sy, sz)), mat(col), M=M @ T((x, y, z)) @ R, contorno=cont)


FRONTE = Rx(90)       # porta l'asse z di un tornio verso la camera (-Y)


def D(c, x, y, z, r, spess, col, seg=16, cont=True, M=I4, r2=None):
    """Disco rivolto alla camera: faccia posteriore in y, anteriore in y - spess."""
    r2 = r * 0.93 if r2 is None else r2
    c.aggiungi(*tornio([(0, r), (spess * 0.6, r), (spess, r2)], seg), mat(col), M=M @ T((x, y, z)) @ FRONTE, contorno=cont)


def toro(R, r, seg=20, lati=8):
    """Anello nel piano xz (visto di fronte)."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(lati):
            b = 2 * math.pi * (k + 0.5) / lati
            q = R + r * math.cos(b)
            v.append((q * math.cos(a), r * math.sin(b), q * math.sin(a)))
    for i in range(seg):
        for k in range(lati):
            i2, k2 = (i + 1) % seg, (k + 1) % lati
            f.append([i * lati + k, i * lati + k2, i2 * lati + k2, i2 * lati + k])
    return v, f


def ellisse(rx, rz, n=12, a0=0.0, a1=360.0, x=0.0, z=0.0):
    tutto = abs(a1 - a0) >= 359.9
    k = n if tutto else n - 1
    return [(x + rx * math.cos(rad(a0 + (a1 - a0) * i / k)), z + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


# --- superfici su cui si appoggiano i lineamenti: ("sfera", cx, cy, cz, rx, ry, rz) o ("piano", y) ---
def sup(H, x, z, h=0.0):
    """Punto della superficie davanti (x, z), staccato di h lungo la normale."""
    if H[0] == "piano":
        return Vector((x, H[1] - h, z))
    _, cx, cy, cz, rx, ry, rz = H
    u, w = (x - cx) / rx, (z - cz) / rz
    q = math.hypot(u, w)
    if q > 0.95:
        u, w = u * 0.95 / q, w * 0.95 / q
    v = -math.sqrt(1 - u * u - w * w)
    n = Vector((u / rx, v / ry, w / rz)).normalized()
    return Vector((cx + u * rx, cy + v * ry, cz + w * rz)) + n * h


def decal(c, H, poli, x, z, col, h=0.012, gira=0.0, M=I4, anelli=(0.5, 1.0)):
    """Macchia di colore che segue la superficie: poligono (u, v) stellato rispetto al suo centro."""
    if gira:
        a = rad(gira)
        poli = [(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)) for u, v in poli]
    n = len(poli)
    mu, mv = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    v, f = [sup(H, x + mu, z + mv, h)], []
    for k in anelli:
        v += [sup(H, x + mu + (p[0] - mu) * k, z + mv + (p[1] - mv) * k, h) for p in poli]
    v += [sup(H, x + p[0], z + p[1], -0.03) for p in poli]
    f += [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for a in range(len(anelli)):
        o = 1 + a * n
        f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, mat(col), M=M, contorno=False)


def tratto(c, H, pti, r, col="inchiostro", h=0.012, M=I4, lati=5):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati), mat(col), M=M, contorno=False)


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)


def Mi(c, pti, r, colori, lati=7, cont=True, M=I4):
    """Tubetto a righe: un colore per ogni tratto, a rotazione."""
    v, f = tubo(pti, r, lati)
    nomi = [colori[(i // lati) % len(colori)] for i in range(len(f) - 2)] + [colori[0], colori[(len(pti) - 2) % len(colori)]]
    c.aggiungi_misti(v, f, nomi, M, cont)


def Gi(c, prof, seg, colori, M=I4, cont=True):
    """Tornio a fasce: un colore per ogni anello, a rotazione."""
    v, f = tornio(prof, seg)
    nomi = []
    for fa in f:
        z = min(v[i][2] for i in fa)
        k = max([i for i, (q, _) in enumerate(prof) if q <= z + 1e-6] or [0])
        nomi.append(colori[k % len(colori)])
    c.aggiungi_misti(v, f, nomi, M, cont)


def raggio(prof, z):
    """Raggio del profilo di un tornio alla quota z."""
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return prof[-1][1] if z > prof[-1][0] else prof[0][1]


def su_corpo(prof, sy, a, z, h=0.0):
    """Punto sul busto: a = gradi dal davanti (positivi a destra), z = quota, h = distacco."""
    r = raggio(prof, z) + h
    return Vector((r * math.sin(rad(a)), -sy * r * math.cos(rad(a)) - h * .3, z))


def toppa(c, prof, sy, z0, z1, largo, col, M=I4, h=.014, na=6, nz=6, centro=0.0, cont=False):
    """Stoffa che segue il busto da z0 a z1; largo = mezza ampiezza in gradi, o funzione di t (0 in basso, 1 in alto)."""
    v, f = [], []
    for j in range(nz + 1):
        t = j / nz
        w = largo(t) if callable(largo) else largo
        ce = centro(t) if callable(centro) else centro
        for i in range(na + 1):
            v.append(su_corpo(prof, sy, ce - w + 2 * w * i / na, z0 + (z1 - z0) * t, h))
    for j in range(nz):
        f += [[j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i] for i in range(na)]
    # orlo che rientra nel corpo: la stoffa ha spessore
    giro = list(range(na + 1)) + [j * (na + 1) + na for j in range(1, nz + 1)] + [nz * (na + 1) + i for i in range(na - 1, -1, -1)] + [j * (na + 1) for j in range(nz - 1, 0, -1)]
    o = len(v)
    v += [Vector(v[i]) * 1.0 + Vector((-v[i][0] * .12, -v[i][1] * .12, 0)) for i in giro]
    n = len(giro)
    f += [[giro[(i + 1) % n], giro[i], o + i, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, mat(col), M=M, contorno=cont)


# ---------------------------------------------------------------------------
# Facce: occhi, sopracciglia e bocca appoggiati sulla testa
# ---------------------------------------------------------------------------
# occhi: apertura, pupilla (x, z, grandezza), palpebra; ciglia: (alza, inclina: + = arrabbiato, - = preoccupato); bocca
ESPR = {
    "calma": dict(ap=1.0, pup=(.15, -.05, .52), lid=.22, cig=(.0, 9), bocca="sorriso"),
    "giu": dict(ap=.95, pup=(0, -.52, .50), lid=.46, cig=(-.02, 4), bocca="lingua"),
    "felice": dict(arco=True, cig=(.05, -6), bocca="sorrisone"),
    "sforzo": dict(ap=.95, pup=(.10, .10, .42), lid=.26, cig=(-.03, 24), bocca="denti"),
    "ansia": dict(ap=1.12, pup=(0, -.25, .34), lid=0, cig=(.04, -22), bocca="onda"),
    "panico": dict(ap=1.30, pup=(0, 0, .24), lid=0, cig=(.08, -26), bocca="urlo"),
    "tuffo": dict(stretti=True, cig=(.0, 20), bocca="urlo"),
    "trionfo": dict(arco=True, cig=(.06, -4), bocca="sorrisone"),
    "stufo": dict(ap=.9, pup=(.35, .1, .48), lid=.42, cig=(-.03, 16), bocca="broncio"),
}


def volto(c, K, V, espr):
    """V: H superficie degli occhi, Hb della bocca, ex/ez/er occhi, bz/bl bocca, cig colore, pelle_lid."""
    e = ESPR[espr]
    H, Hb = V["H"], V.get("Hb", V["H"])
    er = V["er"]
    for s in (-1, 1):
        x, z = s * V["ex"], V["ez"]
        if e.get("arco"):
            tratto(c, H, arco(x, z - er * .35, er * .85, er * .95, 165, 15, 6), er * .21, h=.012, M=K)
        elif e.get("stretti"):
            tratto(c, H, [(x + s * er * .8, z + er * .6), (x - s * er * .6, z), (x + s * er * .8, z - er * .6)], er * .20, h=.012, M=K)
        else:
            k = er * e["ap"]
            decal(c, H, ellisse(k * 1.17, k * 1.32, 12), x, z, "inchiostro", h=.007, M=K, anelli=(1.0,))
            decal(c, H, ellisse(k, k * 1.15, 12), x, z, "occhio", h=.013, M=K, anelli=(1.0,))
            px, pz, pk = e["pup"]
            decal(c, H, ellisse(er * pk, er * pk * 1.12, 9), x + px * er, z + pz * er, "inchiostro", h=.019, M=K, anelli=(1.0,))
            if e["lid"]:
                t = math.degrees(math.asin(max(-1, min(1, 1 - 2 * e["lid"]))))
                decal(c, H, ellisse(k * 1.10, k * 1.25, 9, t, 180 - t), x, z, V.get("lid", "palpebra"), h=.024, M=K, anelli=(1.0,))
        if V.get("cig"):
            al, inc = e["cig"]
            zc = z + er * 1.62 + al
            w, d = er * .95, er * .95 * math.tan(rad(inc))
            r = V.get("cig_r", er * .26)
            tratto(c, H, [(x + s * w, zc + d * .5), (x, zc + er * .12), (x - s * w, zc - d * .8)], [r * .7, r, r * .9], V["cig"], h=.02, M=K)
        if V.get("guance", True):
            decal(c, H, ellisse(er * .62, er * .42, 8), s * (V["ex"] + er * 1.05), z - er * 1.75, "guancia", h=.006, M=K, anelli=(1.0,))
    b, l, z = e["bocca"], V["bl"], V["bz"]
    x0 = V.get("bx", 0)
    if b == "sorriso":
        tratto(c, Hb, arco(x0, z + l * .30, l, l * .55, 200, 340, 7), l * .11, "bocca", h=.01, M=K)
    elif b == "broncio":
        tratto(c, Hb, arco(x0, z - l * .5, l * .8, l * .55, 155, 25, 6), l * .12, "bocca", h=.01, M=K)
    elif b == "lingua":
        tratto(c, Hb, [(x0 - l * .8, z), (x0, z + l * .05), (x0 + l * .8, z)], l * .11, "bocca", h=.01, M=K)
        decal(c, Hb, ellisse(l * .26, l * .36, 7, 180, 360), x0 + l * .38, z, "lingua", h=.016, M=K, anelli=(1.0,))
    elif b == "sorrisone":
        decal(c, Hb, ellisse(l * 1.05, l * .95, 11, 180, 360), x0, z + l * .35, "bocca", h=.010, M=K, anelli=(1.0,))
        decal(c, Hb, ellisse(l * .55, l * .30, 8), x0, z - l * .30, "lingua", h=.016, M=K, anelli=(1.0,))
        decal(c, Hb, [(-l * .85, 0), (l * .85, 0), (l * .75, -l * .24), (-l * .75, -l * .24)], x0, z + l * .33, "occhio", h=.017, M=K, anelli=(1.0,))
    elif b == "denti":
        w, a = l * .95, l * .42
        decal(c, Hb, [(-w * 1.1, -a), (-w * .8, -a * 1.35), (w * .8, -a * 1.35), (w * 1.1, -a), (w * 1.1, a), (w * .8, a * 1.35), (-w * .8, a * 1.35), (-w * 1.1, a)], x0, z, "bocca", h=.009, M=K, anelli=(1.0,))
        decal(c, Hb, [(-w * .92, -a), (w * .92, -a), (w * .92, a), (-w * .92, a)], x0, z, "occhio", h=.016, M=K, anelli=(1.0,))
        tratto(c, Hb, [(x0 - w * .92, z), (x0 + w * .92, z)], l * .05, "bocca", h=.018, M=K, lati=4)
        for q in (-.46, 0, .46):
            tratto(c, Hb, [(x0 + q * w, z - a), (x0 + q * w, z + a)], l * .045, "bocca", h=.018, M=K, lati=4)
    elif b == "onda":
        tratto(c, Hb, [(x0 + l * q, z + l * .22 * (1 if i % 2 else -1)) for i, q in enumerate((-1, -.5, 0, .5, 1))], l * .13, "bocca", h=.012, M=K)
    elif b == "urlo":
        decal(c, Hb, ellisse(l * .92, l * 1.10, 12), x0, z - l * .18, "bocca", h=.011, M=K, anelli=(.5, 1.0))
        decal(c, Hb, ellisse(l * .55, l * .42, 8), x0, z - l * .75, "lingua", h=.017, M=K, anelli=(1.0,))
        decal(c, Hb, [(-l * .58, 0), (l * .58, 0), (l * .46, -l * .24), (-l * .46, -l * .24)], x0, z + l * .62, "occhio", h=.018, M=K, anelli=(1.0,))


# ---------------------------------------------------------------------------
# Pose. Angoli in gradi; lean + = verso di noi. Le braccia: gomito e mano in lunghezze di braccio dalla
# spalla, come (in fuori, davanti, su). I piedi: (avanti, su, inclina la punta: + = punta giù);
# apre = quanto si allarga la gamba destra. crouch = quanto si piegano le ginocchia.
# ---------------------------------------------------------------------------
GIU_FIANCO = ((.42, .05, -.38), (.12, .42, -.62), "pugno")               # mano sul fianco
SUL_GINOCCHIO = ((.52, .20, -.30), (.30, .55, -.72), "pugno")
F0 = (0, 0, 0)
POSE = {
    "guarda_piedi": dict(lean=5, crouch=.10, testa=(-3, 0, 0), espr="giu", bs=((.50, .05, -.22), (.92, .22, -.32), "aperta"), bd=((.50, .05, -.22), (.92, .22, -.32), "aperta")),
    "saluta": dict(lean=-3, crouch=0, testa=(-30, 0, 7), roll=4, espr="felice", bs=GIU_FIANCO, bd=((.38, .05, .42), (.42, .10, 1.0), "aperta")),
    "spinge_fondo": dict(lean=7, crouch=.42, largo=1.35, testa=(-20, 12, 0), espr="sforzo", bs=SUL_GINOCCHIO, bd=((.40, -.38, .22), (.74, -.80, .45), "indica")),
    "spinge_noi": dict(lean=2, crouch=.42, largo=1.35, testa=(-20, -8, 0), espr="sforzo", bs=SUL_GINOCCHIO, bd=((.42, .40, -.08), (.72, .92, -.22), "indica")),
    "pende_noi": dict(lean=23, crouch=.05, testa=(-32, 0, 0), espr="ansia", ps=(-.04, .0, 14), pd=(-.04, .0, 14),
                      bs=((.52, -.18, .10), (.95, -.42, .28), "aperta"), bd=((.52, -.18, .10), (.95, -.42, .28), "aperta")),
    "pende_fondo": dict(lean=-22, crouch=.05, testa=(-6, 0, 0), espr="ansia", ps=(.04, .04, -26), pd=(.04, .04, -26),
                        bs=((.45, .42, .10), (.62, .92, .16), "aperta"), bd=((.45, .42, .10), (.62, .92, .16), "aperta")),
    "mulinello": dict(lean=27, crouch=.04, roll=17, testa=(-44, 0, -16), espr="panico", ps=(-.04, .0, 20), pd=(.10, .26, -24), apre=.30,
                      bs=((.50, .05, -.18), (.92, .30, -.50), "aperta"), bd=((.42, -.10, .40), (.70, -.15, .95), "aperta")),
    "tuffo": dict(lean=0, crouch=.0, testa=(-24, 0, 0), espr="tuffo", largo=1.5, ps=(.10, .20, -10), pd=(-.10, .06, 20), via=118,
                  bs=((.45, .15, .30), (.80, .25, .72), "aperta"), bd=((.45, .15, .30), (.80, .25, .72), "aperta")),
    # solo Berengario
    "passo_a": dict(lean=3, crouch=.08, roll=-4, testa=(-20, 0, 3), espr="calma", ps=(-.06, 0, 0), pd=(.06, .20, -8),
                    bs=((.50, .05, .02), (.92, .20, .22), "aperta"), bd=((.50, .05, -.24), (.90, .22, -.34), "aperta")),
    "molto_noi": dict(lean=44, crouch=.06, roll=4, testa=(-52, 0, 0), espr="panico", ps=(-.05, .0, 26), pd=(-.42, .24, 48),
                      bs=((.52, -.15, .30), (.78, -.45, .85), "aperta"), bd=((.55, .05, -.15), (1.0, .10, -.30), "aperta")),
    "molto_fondo": dict(lean=-40, crouch=.04, roll=-4, testa=(20, 0, 0), espr="panico", ps=(.05, .06, -38), pd=(.46, .34, -40),
                        bs=((.50, .25, -.10), (.92, .55, -.22), "aperta"), bd=((.42, .20, .40), (.70, .45, .90), "aperta")),
    "trionfo": dict(lean=-6, crouch=0, testa=(-24, 0, 0), espr="trionfo", largo=1.15, bs=((.42, .05, .38), (.52, .10, .98), "pugno"), bd=((.42, .05, .38), (.52, .10, .98), "pugno")),
}


def _specchio(p):
    q = dict(p)
    q["bs"], q["bd"] = p["bd"], p["bs"]
    q["ps"], q["pd"] = p.get("pd", F0), p.get("ps", F0)
    q["roll"] = -p.get("roll", 0)
    q["testa"] = (p["testa"][0], -p["testa"][1], -p["testa"][2])
    return q


POSE["passo_b"] = _specchio(POSE["passo_a"])
POSE_BERENGARIO = ["passo_a", "passo_b", "pende_noi", "molto_noi", "pende_fondo", "molto_fondo", "tuffo", "trionfo"]
POSE_AVVERSARIO = ["guarda_piedi", "saluta", "spinge_fondo", "spinge_noi", "pende_noi", "pende_fondo", "mulinello", "tuffo"]
AVVERSARI = ["castoro", "gemelli", "orsa", "fornaia", "postino", "nonna"]
NOMI = ["berengario"] + AVVERSARI
POSE_DI = {n: POSE_BERENGARIO if n == "berengario" else POSE_AVVERSARIO for n in NOMI}

# ---------------------------------------------------------------------------
# Personaggi: misure del corpo. prof = busto (quota sopra l'anca, raggio), sy = schiacciamento davanti-dietro
# anca quota, dx distanza delle anche, px dei piedi, sp spalla (x, z), br lunghezza braccio, rb raggio, collo, rt raggio testa
# ---------------------------------------------------------------------------
CORPI = {
    "berengario": dict(anca=.40, dx=.16, px=.25, sp=(.33, .50), br=.66, rb=.105, collo=.60, rt=.33, sy=.82, rg=.135, manica="rosso", gamba="rosso", mano="pelle_chiara",
                       prof=[(-.13, .20), (-.05, .35), (.12, .43), (.32, .41), (.48, .36), (.58, .24), (.64, .13)]),
    "castoro": dict(anca=.24, dx=.15, px=.24, sp=(.29, .42), br=.48, rb=.080, collo=.50, rt=.29, sy=.86, rg=.115, manica="castoro", gamba="castoro", mano="castoro_scuro",
                    prof=[(-.12, .22), (-.04, .36), (.12, .42), (.30, .36), (.44, .27), (.54, .16)]),
    "gemelli": dict(anca=.24, dx=.10, px=.17, sp=(.25, 1.22), br=.64, rb=.085, collo=1.33, rt=.25, sy=.86, rg=.075, manica="cammello", gamba="capelli_neri", mano="pelle_chiara",
                    prof=[(-.06, .40), (.0, .405), (.25, .37), (.55, .335), (.85, .31), (1.08, .31), (1.24, .25), (1.32, .13)]),
    "orsa": dict(anca=.50, dx=.18, px=.27, py=.12, sp=(.38, .60), br=.68, rb=.125, collo=.70, rt=.36, sy=.84, rg=.155, manica="orsa", gamba="orsa", mano="orsa",
                 prof=[(-.15, .24), (-.05, .42), (.14, .46), (.34, .43), (.54, .40), (.68, .27), (.74, .16)]),
    "fornaia": dict(anca=.42, dx=.14, px=.19, py=.10, sp=(.30, .50), br=.56, rb=.085, collo=.60, rt=.28, sy=.86, rg=.085, manica="pesca", gamba="crema", mano="pelle_bruna",
                    prof=[(-.16, .42), (.0, .42), (.18, .37), (.30, .33), (.44, .35), (.55, .24), (.62, .12)]),
    "postino": dict(anca=.72, dx=.09, px=.15, sp=(.21, .56), br=.66, rb=.065, collo=.68, rt=.235, sy=.80, rg=.080, manica="blu", gamba="blu_scuro", mano="pelle_oliva",
                    prof=[(-.10, .19), (-.02, .245), (.15, .225), (.40, .235), (.55, .22), (.63, .13), (.70, .08)]),
    "nonna": dict(anca=.36, dx=.09, px=.14, py=.08, sp=(.20, .34), br=.42, rb=.060, collo=.42, rt=.235, sy=.88, rg=.062, manica="prugna", gamba="crema", mano="pelle_nonna",
                  prof=[(-.12, .285), (.0, .285), (.14, .25), (.28, .24), (.38, .17), (.44, .09)]),
}
MUTANDONI = ["rossi", "righe", "stelle", "dorati"]


def giunti(nome, posa):
    """Matrici della posa: U busto (origine all'anca), K testa (origine al centro), piedi, e la posa stessa."""
    S, P = CORPI[nome], POSE[posa]
    L, h = P["lean"], S["anca"] * (1 - P.get("crouch", 0))
    if nome == "gemelli":
        L *= .80                                                            # più alti: la stessa inclinazione sembrerebbe troppa
    U = T((0, -math.sin(rad(L * .85)) * h + (.10 * S["anca"] if P.get("crouch", 0) > .3 else 0), math.cos(rad(L * .85)) * h)) @ Ry(P.get("roll", 0)) @ Rx(L)
    tx, tz, ty = P["testa"]
    if nome in ("gemelli", "postino", "fornaia") and tx > -20:
        tx -= 9                                                             # con la tesa e la visiera gli occhi sparirebbero
    K = U @ T((0, 0, S["collo"])) @ Rx(tx) @ Rz(tz) @ Ry(ty) @ T((0, -.02, S["rt"] * .86))
    piedi = {}
    for s, k in ((-1, "ps"), (1, "pd")):
        av, su, inc = P.get(k, F0)
        piedi[s] = T((s * S["px"] * P.get("largo", 1.0) + (P.get("apre", 0) if s == 1 else 0), -av - S.get("py", 0), su)) @ Rz(s * 16) @ Rx(inc)
    return S, P, U, K, piedi


def mano(c, p, d, r, col, modo, lato, M=I4):
    """Mano tozza: palmo, dita secondo il modo («aperta», «pugno», «indica»)."""
    d = Vector(d).normalized()
    p = Vector(p) + d * r * .7
    E(c, *p, r * 1.05, r * .95, r * 1.05, col, seg=7, an=5, M=M)
    if modo == "aperta":
        rif = Vector((0, 1, 0)) if abs(d.y) < .8 else Vector((0, 0, 1))
        w = d.cross(rif).normalized()
        for a in (-.95, 0, .95):
            q = p + w * a * r * .7 + d * r * .3
            Tu(c, [tuple(q), tuple(q + (d + w * a * .45).normalized() * r * 1.35)], [r * .44, r * .36], col, 4, M=M)
        Tu(c, [tuple(p), tuple(p - w * lato * r * 1.55 + d * r * .35)], [r * .40, r * .32], col, 5, M=M)
    elif modo == "indica":
        Tu(c, [tuple(p), tuple(p + d * r * 2.7)], [r * .52, r * .38], col, 6, M=M)
        Tu(c, [tuple(p), tuple(p + Vector((0, 0, r * 1.5)) + d * r * .2)], [r * .40, r * .32], col, 5, M=M)


def braccio(c, S, s, b, M, colore=None, nudo=None, righe=None, polsino=None):
    """Braccio curvo dalla spalla. colore: manica; nudo: colore dell'avambraccio scoperto; righe: colori alternati."""
    g, m, modo = b
    col = colore or S["manica"]
    a = Vector((s * S["sp"][0], 0, S["sp"][1]))
    G = a + Vector((s * g[0], -g[1], g[2])) * S["br"]
    Z = a + Vector((s * m[0], -m[1], m[2])) * S["br"]
    G2 = G + (G - (a + Z) / 2) * .4
    r = S["rb"]

    def q(t):
        return a * (1 - t) ** 2 + G2 * 2 * t * (1 - t) + Z * t * t
    tt = (0, .16, .32, .48, .64, .82, 1)
    rr = [r * 1.18, r * 1.14, r * 1.07, r * 1.0, r * .95, r * .86, r * .76]
    pti = [tuple(q(t)) for t in tt]
    E(c, *a, r * 1.23, r * 1.14, r * 1.18, col, seg=8, an=5, cont=False, M=M)
    if righe:
        Mi(c, pti, rr, righe, 6, M=M)
    elif nudo:
        Tu(c, pti[:4], [k * 1.10 for k in rr[:4]], col, 7, M=M)
        Tu(c, pti[3:], rr[3:], nudo, 7, M=M)
    else:
        Tu(c, pti, rr, col, 6, M=M)
    d = (Z - q(.85)).normalized()
    if polsino:
        Tu(c, [tuple(Z - d * r * .45), tuple(Z + d * r * .12)], r * 1.02, polsino, 7, M=M)
    mano(c, Z, d, r * S.get("km", .98), S["mano"], modo, s, M)
    return Z, d


def gamba(c, S, s, U, F, colori=None, r=None, alto=.07, polsino=None):
    """Gamba dall'anca al piede, col ginocchio in avanti."""
    r = r or S["rg"]
    a = U @ Vector((s * S["dx"], 0, 0))
    b = F @ Vector((0, .02, alto))
    l = (a - b).length
    piega = max(0.0, S["anca"] * 1.06 - l) * 1.1 + .03
    k = (a + b) / 2 + Vector((s * piega * .7, -piega, 0))
    n = 8 if colori else 4                                                  # più tratti = righe più fitte
    pti = [tuple(a * (1 - t / n) ** 2 + k * 2 * (t / n) * (1 - t / n) + b * (t / n) ** 2) for t in range(n + 1)]
    rr = [r * (1.12 - .36 * t / n) for t in range(n + 1)]
    if colori:
        Mi(c, pti, rr, colori, 7)
    else:
        Tu(c, pti, rr, S["gamba"], 7)
    if polsino:
        q = Vector(pti[-1 - n // 4]).lerp(Vector(pti[-1]), .55)
        Tu(c, [tuple(q), pti[-1]], r * .92, polsino, 7)


def piede(c, nome, F):
    """Piede con l'origine sotto la caviglia e la punta verso -Y."""
    if nome == "berengario":                                               # enorme e nudo, col ditone
        E(c, 0, -.10, .062, .125, .215, .068, "pelle_rosa", seg=8, an=5, M=F)
        for x, y, r in ((-.092, -.255, .040), (-.045, -.292, .040), (.005, -.305, .044), (.057, -.296, .048), (.112, -.262, .062)):
            E(c, x, y, .055, r, r * 1.05, r * .95, "pelle_rosa", seg=5, an=4, M=F)
    elif nome == "castoro":                                                # palmato
        v = [(0, .10, .05), (-.14, -.25, .02), (-.075, -.215, .02), (0, -.30, .02), (.075, -.215, .02), (.14, -.25, .02)]
        v = v + [(x, y, 0) for x, y, _ in v]
        f = [[0, 1, 2, 3, 4, 5], [11, 10, 9, 8, 7, 6]] + [[i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6] for i in range(6)]
        c.aggiungi(v, f, mat("castoro_scuro"), M=F)
        E(c, 0, -.03, .055, .085, .12, .06, "castoro_scuro", seg=7, an=5, M=F)
    elif nome == "orsa":                                                   # scarpette da ballo
        E(c, 0, -.08, .075, .125, .21, .085, "lilla_scuro", seg=9, an=6, M=F)
        for a, b in (((-.12, .02, .10), (.10, .0, .24)), ((.12, .02, .10), (-.10, .0, .24))):
            Tu(c, [a, (0, -.13, .165), b], .018, "lilla_chiaro", 5, cont=False, M=F)
        E(c, 0, -.235, .14, .05, .03, .035, "lilla_chiaro", seg=6, an=4, M=F)
    elif nome == "nonna":                                                  # pantofole col pompon
        E(c, 0, -.055, .05, .085, .145, .058, "ruggine", seg=9, an=6, M=F)
        E(c, 0, -.15, .10, .042, .042, .042, "crema", seg=6, an=4, M=F)
    else:
        col, k = {"gemelli": ("cuoio_scuro", .82), "fornaia": ("cuoio_scuro", .95), "postino": ("inchiostro", 1.0)}[nome]
        E(c, 0, -.075 * k, .055 * k, .088 * k, .175 * k, .068 * k, col, seg=9, an=6, M=F)
        if nome == "gemelli":
            Tu(c, [(-.07, -.10, .085), (0, -.115, .115), (.07, -.10, .085)], .014, "crema", 4, cont=False, M=F)


def _capelli_calotta(c, K, rx, ry, rz, col, dy=.03, dz=.05, k=1.07, inclina=-18):
    """Calotta di capelli dietro e sopra la testa."""
    prof = [(-.15, 1.0), (.10, 1.04), (.45, .92), (.80, .58), (1.0, 0)]
    c.aggiungi(*tornio(prof, 10), mat(col), M=K @ T((0, dy, dz)) @ Rx(inclina) @ Sc(rx * k, ry * k, rz * k))


# ---------------------------------------------------------------------------
# Teste (origine al centro). Servono anche ai cartelli, col ritratto dell'avversario
# ---------------------------------------------------------------------------
def testa(c, nome, K, espr):
    S = CORPI[nome]
    r = S["rt"]
    if nome == "berengario":
        R = (r * 1.04, r * .96, r * 1.0)
        H = ("sfera", 0, 0, 0, *R)
        E(c, 0, 0, 0, *R, "pelle_chiara", seg=12, an=9, M=K)
        for s in (-1, 1):
            E(c, s * R[0] * 1.0, .02, -.01, .05, .055, .075, "pelle_rosa", seg=7, an=5, M=K)
            E(c, s * R[0] * .93, .01, -.10, .055, .10, .10, "baffi", seg=7, an=5, M=K)          # basette
        volto(c, K, dict(H=H, ex=.125, ez=.055, er=.078, bz=-.245, bl=.105, cig="baffi", cig_r=.034, lid="pelle_rosa"), espr)
        E(c, 0, -R[1] - .02, -.045, .078, .075, .066, "pelle_rosa", seg=9, an=7, M=K)
        for s in (-1, 1):                                                  # baffoni a manubrio
            pti = [(s * .012, -R[1] - .008, -.115), (s * .12, -R[1] - .010, -.150), (s * .235, -R[1] + .055, -.165), (s * .335, -R[1] + .13, -.115), (s * .375, -R[1] + .15, -.025), (s * .345, -R[1] + .13, .035)]
            Tu(c, pti, [.040, .058, .062, .050, .034, .012], "baffi", 6, M=K)
        N = K @ T((0, .02, .14)) @ Rx(-12)                                 # berretto di lana
        Gi(c, [(-.005, R[0] * 1.03), (.09, R[0] * 1.03), (.17, R[0] * .90), (.25, R[0] * .60), (.29, 0)], 14, ["berretto"], M=N @ Sc(1, .95, 1))
        v, f = tornio([(-.055, R[0] * 1.0), (-.045, R[0] * 1.13), (.045, R[0] * 1.13), (.055, R[0] * 1.0)], 16)
        nomi = [("berretto_scuro" if i % 2 else "berretto") for i in range(len(f))]
        c.aggiungi_misti(v, f, nomi, N @ Sc(1, .95, 1))
        c.aggiungi(*ico(1, .085), mat("crema"), M=N @ T((0, 0, .34)))
    elif nome == "castoro":
        R = (r * 1.05, r * .95, r * .95)
        H = ("sfera", 0, 0, 0, *R)
        Hb = ("sfera", 0, -R[1] * .66, -.085, .165, .135, .115)
        E(c, 0, 0, 0, *R, "castoro", seg=12, an=9, M=K)
        for s in (-1, 1):
            E(c, s * R[0] * .74, .03, R[2] * .80, .072, .04, .075, "castoro", seg=8, an=5, M=K)
            E(c, s * R[0] * .74, .0, R[2] * .80, .042, .03, .045, "castoro_chiaro", seg=6, an=4, cont=False, M=K)
            E(c, s * R[0] * .72, -R[1] * .45, -.10, .10, .09, .085, "castoro", seg=8, an=5, M=K)
        V = dict(H=H, Hb=Hb, ex=.115, ez=.055, er=.074, bz=-.125, bl=.055, cig="castoro_scuro", lid="castoro_chiaro", guance=False)
        E(c, *Hb[1:], "castoro_chiaro", seg=10, an=7, M=K)
        volto(c, K, V, espr)
        E(c, 0, -R[1] * 1.12, -.018, .062, .045, .042, "inchiostro", seg=8, an=5, M=K)
        apre = ESPR[espr]["bocca"] in ("urlo", "sorrisone")                # dentoni
        for s in (-1, 1):
            B(c, s * .031, -R[1] * .66 - .128, -.150 - (.012 if apre else 0), .056, .035, .105, "crema", .010, M=K)
        # fascia da atleta
        N = K @ T((0, 0, .135)) @ Rx(-8)
        Gi(c, [(-.045, R[0] * .98), (-.015, R[0] * 1.0), (.015, R[0] * .985), (.045, R[0] * .95)], 16, ["larice", "ruggine", "larice"], M=N @ Sc(1, .93, 1))
        E(c, 0, .02, R[2] * 1.0, .035, .035, .06, "castoro", Ry(18), seg=6, an=4, M=K)
    elif nome == "gemelli":
        _testa_gemello(c, K, r, espr, True)
    elif nome == "orsa":
        R = (r * 1.06, r * .94, r * .94)
        H = ("sfera", 0, 0, 0, *R)
        Hb = ("sfera", 0, -R[1] * .66, -.095, .175, .165, .125)
        E(c, 0, 0, 0, *R, "orsa", seg=12, an=9, M=K)
        for s in (-1, 1):
            E(c, s * R[0] * .76, .03, R[2] * .78, .115, .06, .115, "orsa", seg=9, an=6, M=K)
            E(c, s * R[0] * .76, -.02, R[2] * .78, .068, .04, .068, "orsa_chiara", seg=7, an=5, cont=False, M=K)
        E(c, *Hb[1:], "orsa_chiara", seg=11, an=8, M=K)
        volto(c, K, dict(H=H, Hb=Hb, ex=.145, ez=.07, er=.078, bz=-.150, bl=.070, cig="inchiostro", cig_r=.018, lid="lilla"), espr)
        E(c, 0, -R[1] * .66 - .150, -.035, .066, .045, .045, "inchiostro", seg=8, an=5, M=K)
        for s in (-1, 1):                                                  # fiocco
            v, f = tornio([(0, .022), (.05, .055), (.13, .085), (.16, .05)], 7)
            c.aggiungi(v, f, mat("lilla"), M=K @ T((.0, -.04, R[2] * 1.06)) @ Ry(s * 74) @ Sc(1, .6, 1))
        E(c, 0, -.05, R[2] * 1.06, .045, .045, .045, "lilla_scuro", seg=7, an=5, M=K)
    elif nome == "fornaia":
        R = (r * 1.06, r * .96, r * .98)
        H = ("sfera", 0, 0, 0, *R)
        E(c, 0, 0, 0, *R, "pelle_bruna", seg=13, an=9, M=K)
        _capelli_calotta(c, K, *R, "capelli_neri", dz=-.02, inclina=-26)
        for s in (-1, 1):                                                  # due trecce
            for k in range(3):
                E(c, s * (R[0] * .98 + .015 * k), -.02 - .02 * k, -.10 - .085 * k, .058 - .006 * k, .055, .056, "capelli_neri", seg=7, an=5, M=K)
            E(c, s * (R[0] * .98 + .035), -.07, -.335, .034, .034, .030, "ruggine", seg=6, an=4, M=K)
        volto(c, K, dict(H=H, ex=.105, ez=.02, er=.070, bz=-.150, bl=.075, cig="capelli_neri", lid="capelli_mori"), espr)
        E(c, 0, -R[1] - .01, -.060, .046, .046, .040, "pelle_bruna", seg=7, an=5, M=K)
        decal(c, H, [(-.05, .01), (-.02, .035), (.03, .03), (.055, 0), (.02, -.03), (-.03, -.025)], .165, -.085, "farina", h=.011, M=K, anelli=(1.0,))
        N = K @ T((0, .02, .125)) @ Rx(-14)                                # cuffia da fornaia
        c.aggiungi(*tornio([(0, R[0] * .98), (.05, R[0] * 1.22), (.15, R[0] * 1.32), (.25, R[0] * 1.08), (.32, R[0] * .55), (.34, 0)], 13), mat("crema"), M=N @ Sc(1, .95, 1))
        c.aggiungi(*tornio([(-.045, R[0] * .96), (-.035, R[0] * 1.06), (.035, R[0] * 1.06), (.045, R[0] * .96)], 14), mat("farina"), M=N @ Sc(1, .95, 1))
    elif nome == "postino":
        R = (r * .92, r * .92, r * 1.14)
        H = ("sfera", 0, 0, 0, *R)
        E(c, 0, 0, 0, *R, "pelle_oliva", seg=12, an=9, M=K)
        for s in (-1, 1):
            E(c, s * R[0] * 1.0, .02, -.02, .035, .045, .06, "pelle_oliva", seg=6, an=5, M=K)
        _capelli_calotta(c, K, R[0], R[1], R[2] * .9, "capelli_mori", dz=.02, inclina=-20)
        volto(c, K, dict(H=H, ex=.088, ez=.015, er=.062, bz=-.175, bl=.060, cig="capelli_mori", lid="pelle_rosa"), espr)
        c.aggiungi(*tubo([(0, -R[1] + .03, .0), (0, -R[1] - .085, -.055), (0, -R[1] + .02, -.080)], [.022, .040, .020], 6), mat("pelle_rosa"), M=K)
        for s in (-1, 1):                                                  # baffetti a punta
            Tu(c, [(s * .008, -R[1] - .005, -.115), (s * .07, -R[1] + .008, -.125), (s * .135, -R[1] + .05, -.095)], [.020, .020, .006], "capelli_mori", 5, M=K)
        N = K @ T((0, .01, .125)) @ Rx(-10)                                # berretto con visiera
        c.aggiungi(*tornio([(-.03, R[0] * 1.10), (.05, R[0] * 1.10)], 13), mat("blu_scuro"), M=N)
        c.aggiungi(*tornio([(.05, R[0] * 1.10), (.12, R[0] * 1.38), (.16, R[0] * 1.30), (.18, 0)], 13), mat("blu"), M=N)
        v = [(.21 * math.sin(rad(a)), -.19 * math.cos(rad(a)) - k * .145 * math.cos(rad(a * .9)), -.025 - k * .035 + dz) for dz in (0, -.022) for k in (0, 1) for a in range(-75, 76, 25)]
        n = 7
        f = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)] + [[2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1] for i in range(n - 1)]
        f += [[n + i, n + i + 1, 3 * n + i + 1, 3 * n + i] for i in range(n - 1)]
        c.aggiungi(v, f, mat("inchiostro"), M=N, contorno=False)
        D(c, 0, -R[1] * 1.22, .085, .055, .03, "oro", 10, M=N)
        B(c, 0, -R[1] * 1.22 - .034, .085, .055, .008, .036, "crema", .003, cont=False, M=N)
    elif nome == "nonna":
        R = (r * 1.04, r * .96, r * .98)
        H = ("sfera", 0, 0, 0, *R)
        E(c, 0, 0, 0, *R, "pelle_nonna", seg=13, an=9, M=K)
        _capelli_calotta(c, K, *R, "capelli_grigi", k=1.10, inclina=-24)
        for a in (-62, -31, 0, 31, 62):                                    # ricciolini sulla fronte
            E(c, R[0] * 1.02 * math.sin(rad(a)), -R[1] * .92 * math.cos(rad(a)), .135 - .0006 * abs(a), .052, .045, .046, "capelli_grigi", seg=7, an=5, M=K)
        E(c, 0, .02, R[2] * 1.28, .115, .11, .10, "capelli_grigi", seg=9, an=6, M=K)
        Tu(c, [(-.17, -.02, R[2] * 1.22), (.17, -.0, R[2] * 1.38)], .013, "ruggine", 5, M=K)
        for s in (-1, 1):
            E(c, s * .17, 0, R[2] * (1.30 + s * .08), .026, .026, .026, "oro", seg=6, an=4, M=K)
            E(c, s * R[0] * 1.0, .0, -.04, .035, .04, .05, "pelle_nonna", seg=6, an=5, M=K)
        volto(c, K, dict(H=H, ex=.094, ez=.0, er=.064, bz=-.145, bl=.060, cig="capelli_grigi", lid="pelle_rosa"), espr)
        for s in (-1, 1):                                                  # occhialoni
            c.aggiungi(*toro(.088, .013, 14, 5), mat("oro_scuro"), M=K @ T((s * .096, -R[1] * .985, .0)) @ Rz(s * 20), contorno=False)
        Tu(c, [(-.02, -R[1] - .03, .01), (.02, -R[1] - .03, .01)], .013, "oro_scuro", 5, cont=False, M=K)
        E(c, 0, -R[1] - .018, -.058, .036, .036, .032, "pelle_rosa", seg=7, an=5, M=K)


def _testa_gemello(c, K, r, espr, cappello):
    """Uno dei due gemelli: lentiggini e ciuffo. Quello di sopra ha cappello e baffi finti."""
    R = (r * 1.05, r * .95, r * .98)
    H = ("sfera", 0, 0, 0, *R)
    E(c, 0, 0, 0, *R, "pelle_chiara", seg=11, an=8, M=K)
    for s in (-1, 1):
        E(c, s * R[0] * 1.0, .02, -.02, .05, .035, .06, "pelle_chiara", seg=6, an=5, M=K)
        for dx, dz in ((0, 0), (.035, .012), (.018, -.022)):
            decal(c, H, ellisse(.0095, .0095, 5), s * (.115 + dx), -.075 + dz, "ruggine", h=.010, M=K, anelli=(1.0,))
    _capelli_calotta(c, K, *R, "ruggine", inclina=-22)
    volto(c, K, dict(H=H, ex=.095, ez=.02, er=.066, bz=-.150, bl=.066, cig="ruggine", lid="pelle_rosa", guance=False), espr)
    E(c, 0, -R[1] - .008, -.045, .034, .034, .030, "pelle_rosa", seg=6, an=5, M=K)
    if cappello:
        for s in (-1, 1):                                                  # baffi finti, un po' storti
            Tu(c, [(s * .004, -R[1] - .012, -.088), (s * .06, -R[1] + .0, -.100 - s * .008), (s * .125, -R[1] + .045, -.085 - s * .02)], [.022, .026, .008], "capelli_neri", 5, M=K)
        N = K @ T((0, .02, .135)) @ Rx(-13)
        c.aggiungi(*tornio([(-.012, R[0] * .9), (-.018, R[0] * 1.62), (.012, R[0] * 1.66), (.022, R[0] * .95)], 16), mat("cuoio"), M=N)
        c.aggiungi(*tornio([(.01, R[0] * 1.02), (.08, R[0] * 1.00)], 13), mat("cuoio_scuro"), M=N, contorno=False)
        c.aggiungi(*tornio([(.0, R[0] * 1.0), (.10, R[0] * .97), (.20, R[0] * .84), (.225, R[0] * .55), (.205, 0)], 13), mat("cuoio"), M=N)
    else:
        for a, h in ((-35, .10), (0, .13), (35, .10)):
            c.aggiungi(*cilindro(5, .05, 0, h * 1.2), mat("ruggine"), M=K @ T((R[0] * .4 * math.sin(rad(a)), -.08, R[2] * 1.05)) @ Ry(a) @ Rx(24))


# ---------------------------------------------------------------------------
# Il personaggio intero
# ---------------------------------------------------------------------------
def punti_bottoni(posa):
    """Centri e normali dei tre bottoni di Berengario (dal basso) nella posa data, prima dell'eventuale tuffo."""
    S, P, U, K, F = giunti("berengario", posa)
    out = []
    for z in (.13, .285, .44):
        p = su_corpo(S["prof"], S["sy"], 0, z, .022)
        q = su_corpo(S["prof"], S["sy"], 0, z + .02, .022) - su_corpo(S["prof"], S["sy"], 0, z - .02, .022)
        out.append(U @ T(p) @ Rx(-math.degrees(math.atan2(q.y, q.z))))
    G = _giro_tuffo("berengario", posa)
    return [G @ m for m in out]


def bottoni(posa, accesi=3):
    """I tre bottoni del fiato: accesi (lucidi) dal basso, gli altri spenti."""
    c = Costruttore()
    for i, M in enumerate(punti_bottoni(posa)):
        acceso = i < accesi
        D(c, 0, 0, 0, .062, .030, "ottone_chiaro" if acceso else "ottone_spento", 12, M=M, r2=.050)
        for a in (-.018, .018):
            E(c, a, -.031, 0, .009, .005, .009, "cuoio_scuro", seg=5, an=3, cont=False, M=M)
    return c


def _giro_tuffo(nome, posa):
    """Nel tuffo il corpo vola di lato a testa in giù, con la faccia verso di noi."""
    if "via" not in POSE[posa]:
        return I4
    S = CORPI[nome]
    h = S["anca"] + S["collo"] * .55
    return T((0, 0, .95 if nome != "gemelli" else 1.15)) @ Rx(-34) @ Ry(POSE[posa]["via"]) @ Rx(4) @ T((0, 0, -h))


def persona(nome, posa="saluta", mutandoni="rossi", coda=None, espr=None):
    c = Costruttore()
    S, P, U, K, F = giunti(nome, posa)
    S = dict(S)
    prof, sy = S["prof"], S["sy"]
    espr = espr or P["espr"]
    N = U @ Sc(1, sy, 1)
    bs, bd = P["bs"], P["bd"]

    if nome == "berengario":
        due = {"rossi": ("rosso",), "righe": ("rosso", "crema"), "stelle": ("blu",), "dorati": ("oro",)}[mutandoni]
        scuro = {"rossi": "rosso_scuro", "righe": "rosso_scuro", "stelle": "blu_scuro", "dorati": "oro_scuro"}[mutandoni]
        S["manica"] = S["gamba"] = due[0]
        if len(due) > 1:
            fitto = [(-.13, .20)] + [(z / 100, raggio(prof, z / 100)) for z in range(-5, 64, 8)] + [(.64, .13)]
            Gi(c, fitto, 14, due, M=N)
        else:
            c.aggiungi(*tornio(prof, 12), mat(due[0]), M=N)
        toppa(c, prof, sy, .02, .57, lambda t: 11 + 3 * t, scuro, U, h=.010, na=2, nz=6)
        c.aggiungi(*tornio([(-.03, .19), (.0, .225), (.04, .19)], 12), mat("crema"), M=U @ T((0, 0, .585)) @ Sc(1, sy, 1))
        if mutandoni == "stelle":
            st = [(.055 * (1 if i % 2 == 0 else .42) * math.sin(rad(36 * i)), .055 * (1 if i % 2 == 0 else .42) * math.cos(rad(36 * i))) for i in range(10)]
            for a, z in ((-38, .10), (38, .10), (-62, .26), (62, .26), (-34, .40), (34, .40), (-80, .06), (80, .06)):
                p = su_corpo(prof, sy, a, z, .012)
                c.aggiungi(*prisma([(x * 1.15, y * 1.15) for x, y in st], .014), mat("larice_2"), M=U @ T(p) @ Rz(a), contorno=False)
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U, polsino="crema", righe=due if len(due) > 1 else None)
            gamba(c, S, s, U, F[s], colori=due if len(due) > 1 else None, polsino="crema")
    elif nome == "castoro":
        c.aggiungi(*tornio(prof, 12), mat("castoro"), M=N)
        toppa(c, prof, sy, -.04, .44, lambda t: 46 * math.sqrt(max(.06, 1 - (2 * t - 1) ** 2 * .92)), "castoro_chiaro", U, h=.010, na=6, nz=7)
        al = coda if coda is not None else (1.0 if posa.startswith("spinge") else (.55 if posa in ("mulinello", "tuffo") else 0.0))
        _coda(c, U, al)
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U)
            gamba(c, S, s, U, F[s])
    elif nome == "gemelli":
        c.aggiungi(*tornio(prof, 12), mat("cammello"), M=N)
        c.aggiungi(*tornio([(-.07, .422), (-.01, .418)], 12), mat("cammello_scuro"), M=N)
        toppa(c, prof, sy, .70, 1.24, lambda t: 5 + 26 * t, "crema", U, h=.008, na=4, nz=4)
        toppa(c, prof, sy, .78, 1.22, 5, "ruggine", U, h=.016, na=2, nz=3)
        for s in (-1, 1):                                                  # risvolti
            toppa(c, prof, sy, .66, 1.26, lambda t: 3 + 11 * t, "cammello_scuro", U, h=.022, na=2, nz=4, centro=lambda t, s=s: s * (6 + 30 * t))
        c.aggiungi(*tornio([(-.03, .19), (.02, .20), (.06, .14)], 11), mat("cammello_scuro"), M=U @ T((0, 0, 1.27)) @ Sc(1, sy, 1))
        # l'apertura con il gemello di sotto che sbuca
        y = -raggio(prof, .36) * sy
        E(c, 0, y + .10, .37, .27, .17, .29, "inchiostro", seg=10, an=6, cont=False, M=U)
        v, f = toro(.265, .035, 14, 5)
        c.aggiungi(v, f, mat("cammello_scuro"), M=U @ T((0, y - .035, .37)) @ Rx(-5) @ Sc(1.02, 1, 1.12))
        sotto = {"saluta": "stufo", "guarda_piedi": "stufo", "spinge_fondo": "sforzo", "spinge_noi": "sforzo", "pende_noi": "panico", "pende_fondo": "panico", "mulinello": "panico", "tuffo": "panico"}.get(posa, "calma")
        _testa_gemello(c, U @ T((0, y - .02, .37)) @ Rx(-14) @ Sc(.86, .86, .86), S["rt"], sotto, False)
        for s in (-1, 1):                                                  # le mani del gemello di sotto
            agita = posa in ("mulinello", "tuffo", "pende_noi", "pende_fondo")
            a = (s * .30, y - .0, .20)
            m = (s * (.50 if agita else .36), y - .20, .34 if agita else .13)
            Tu(c, [(s * .25, y + .08, .20), a, m], [.06, .058, .05], "berretto_scuro", 6, M=U)
            mano(c, m, Vector(m) - Vector(a), .058, "pelle_chiara", "aperta" if agita else "pugno", s, U)
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U, polsino="cammello_scuro")
            gamba(c, S, s, U, F[s])
    elif nome == "orsa":
        c.aggiungi(*tornio(prof, 12), mat("orsa"), M=N)
        toppa(c, prof, sy, .10, .56, lambda t: 178 - 118 * max(0, t - .55) / .45, "lilla", U, h=.016, na=18, nz=5)
        for s in (-1, 1):                                                  # spalline
            Tu(c, [tuple(su_corpo(prof, sy, s * 38, .54, .02)), tuple(su_corpo(prof, sy, s * 44, .64, .035)), (s * .20, .0, .725)], .024, "lilla_scuro", 5, cont=False, M=U)
        for z, r, col, alza, fase in ((.075, .70, "lilla_scuro", -.02, .5), (.115, .65, "lilla", .05, 0), (.15, .55, "lilla_chiaro", .09, .5)):   # tutù a tre veli
            n, v = 22, []
            for dz in (0, -.022):
                for q, (rr, zz) in enumerate(((.40, 0), (r * .8, alza * .5), (r, alza))):
                    for k in range(n):
                        a = 2 * math.pi * (k + fase) / n
                        o = (.035 if k % 2 else -.035) * q / 2
                        v.append((rr * math.cos(a), rr * .90 * math.sin(a), z + zz + o + dz))
            f = []
            for q in range(2):
                f += [[q * n + k, (q + 1) * n + k, (q + 1) * n + (k + 1) % n, q * n + (k + 1) % n][::-1] for k in range(n)]
                o = 3 * n
                f += [[o + q * n + k, o + (q + 1) * n + k, o + (q + 1) * n + (k + 1) % n, o + q * n + (k + 1) % n] for k in range(n)]
            f += [[2 * n + k, 5 * n + k, 5 * n + (k + 1) % n, 2 * n + (k + 1) % n][::-1] for k in range(n)]
            c.aggiungi(v, f, mat(col), M=U, contorno=z < .08)
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U)
            gamba(c, S, s, U, F[s])
    elif nome == "fornaia":
        c.aggiungi(*tornio(prof, 12), mat("pesca"), M=N)
        c.aggiungi(*tornio([(-.175, .41), (-.165, .435), (-.12, .435), (-.11, .41)], 14), mat("crema"), M=N)
        toppa(c, prof, sy, -.13, .27, lambda t: 58 - 10 * t, "crema", U, h=.018, na=7, nz=4)
        toppa(c, prof, sy, .27, .50, lambda t: 34 - 4 * t, "crema", U, h=.020, na=4, nz=3)
        c.aggiungi(*tornio([(.255, .345), (.262, .365), (.305, .362), (.312, .345)], 14), mat("farina"), M=N, contorno=False)
        for a, z, q in ((-30, .0, 1.2), (22, .10, 1.0), (30, -.06, .8), (-8, .40, .9)):      # ditate di farina
            p = su_corpo(prof, sy, a, z, .032)
            c.aggiungi(*cilindro(7, .050 * q, .044 * q, .010), mat("cammello"), M=U @ T(p) @ Rz(a) @ Rx(90), contorno=False)
        c.aggiungi(*tornio([(-.03, .15), (.0, .20), (.035, .14)], 11), mat("ruggine"), M=U @ T((0, 0, .575)) @ Sc(1, sy, 1))
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U, nudo="pelle_bruna")
            gamba(c, S, s, U, F[s])
    elif nome == "postino":
        c.aggiungi(*tornio(prof, 12), mat("blu"), M=N)
        toppa(c, prof, sy, .0, .56, 4, "blu_scuro", U, h=.010, na=2, nz=4)
        for z in (.12, .26, .40):
            E(c, *su_corpo(prof, sy, 0, z, .022), .026, .016, .026, "oro", seg=7, an=4, cont=False, M=U)
        c.aggiungi(*tornio([(-.025, .13), (.0, .155), (.03, .11)], 11), mat("crema"), M=U @ T((0, 0, .655)) @ Sc(1, sy, 1))
        c.aggiungi(*tornio([(-.075, .20), (-.07, .258), (-.02, .258), (-.01, .23)], 13), mat("cuoio_scuro"), M=N, contorno=False)
        # tracolla e borsa delle lettere sul fianco
        Tu(c, [tuple(su_corpo(prof, sy, a, z, .024)) for a, z in ((62, .60), (30, .46), (0, .30), (-32, .14), (-62, .02))], .024, "cuoio_scuro", 5, cont=False, M=U)
        G = U @ T((-.32, -.06, -.06)) @ Rz(-18) @ Ry(6)
        for x, a in ((-.07, -8), (.0, 5), (.07, 12)):
            B(c, x, .01, .17, .13, .014, .14, "crema", .004, Ry(a), M=G, cont=False)
        B(c, 0, 0, 0, .33, .17, .28, "cuoio", .03, M=G)
        B(c, 0, -.092, .045, .345, .03, .19, "cuoio_scuro", .012, M=G, cont=False)
        B(c, 0, -.112, -.04, .05, .02, .05, "oro", .006, M=G, cont=False)
        for s, b in ((-1, bs), (1, bd)):
            Z, d = braccio(c, S, s, b, U, polsino="blu_scuro")
            gamba(c, S, s, U, F[s])
            if s == 1:                                                     # orologione al polso
                q = Z - d * .06
                Q = U @ T(q) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
                c.aggiungi(*tornio([(-.024, .068), (.024, .068)], 9), mat("cuoio_scuro"), M=Q, contorno=False)
                lato = (Vector((0, -1, .8)) - d * d.dot(Vector((0, -1, .8)))).normalized()
                W = U @ T(q + lato * .055) @ lato.to_track_quat("Z", "Y").to_matrix().to_4x4()
                c.aggiungi(*tornio([(0, .072), (.03, .072), (.04, .062)], 12), mat("oro"), M=W)
                c.aggiungi(*tornio([(.03, .054), (.046, .054)], 12), mat("crema"), M=W, contorno=False)
                Tu(c, [(0, .035, .05), (0, 0, .05), (.025, 0, .05)], .007, "inchiostro", 4, cont=False, M=W)
    elif nome == "nonna":
        c.aggiungi(*tornio(prof, 12), mat("prugna"), M=N)
        c.aggiungi(*tornio([(-.135, .275), (-.125, .30), (-.09, .30), (-.08, .275)], 13), mat("prugna_scuro"), M=N)
        for a, z in ((-34, .02), (0, -.03), (34, .02), (-62, -.04), (62, -.04)):
            E(c, *su_corpo(prof, sy, a, z, .006), .022, .012, .022, "larice_2", seg=6, an=4, cont=False, M=U)
        c.aggiungi(*tornio([(.20, .275), (.215, .29), (.33, .235), (.41, .13)], 13), mat("lilla_chiaro"), M=N)     # scialle
        for s in (-1, 1):
            Tu(c, [tuple(su_corpo(prof, sy, s * 30, .37, .035)), tuple(su_corpo(prof, sy, s * 17, .24, .055)), tuple(su_corpo(prof, sy, 0, .12, .035))], .016, "rosso", 5, cont=False, M=U)
        p = su_corpo(prof, sy, 0, .075, .02)                               # medaglia
        D(c, p.x, p.y, p.z, .085, .028, "oro", 12, M=U)
        D(c, p.x, p.y - .026, p.z, .052, .010, "oro_scuro", 10, M=U, cont=False)
        for s, b in ((-1, bs), (1, bd)):
            braccio(c, S, s, b, U, polsino="crema")
            gamba(c, S, s, U, F[s], colori=("crema", "ruggine"))
    testa(c, nome, K, espr)
    for s in (-1, 1):
        piede(c, nome, F[s])
    G = _giro_tuffo(nome, posa)
    if G != I4:
        c.trasforma(G)
    return c


def _coda(c, U, al):
    """Coda piatta del castoro: al = 0 pende dietro di lato, 1 ritta sopra la spalla."""
    M = U @ T((-.12 - .10 * al, .30, .02 + .20 * al)) @ Ry(-74 + 36 * al) @ Rx(-6)
    pro = [(.0, .05), (.12, .075), (.24, .14), (.40, .19), (.56, .185), (.68, .12), (.73, 0)]
    if al < .5:
        M = M @ Sc(1, 1, .92)
    c.aggiungi(*tornio(pro, 10), mat("castoro_scuro"), M=M @ Sc(1, .28, 1))
    for z in (.26, .38, .50, .62):                                         # reticolo di squame
        r = raggio(pro, z)
        for s in (-1, 1):
            Tu(c, [(-s * r * .8, -.06 * r / .19, z - .04), (0, -.058 * r / .19, z), (s * r * .8, -.03 * r / .19, z + .05)], .009, "castoro", 4, cont=False, M=M)


# ---------------------------------------------------------------------------
# Il tronco: cilindro lungo l'asse x, origine sotto. L'angolo a si misura dal davanti (-Y) verso l'alto e poi
# verso il fondo: farlo crescere vuol dire far girare il tronco verso il fondo (scorri in su).
# ---------------------------------------------------------------------------
LUNGO = 4.5
RAGGI = {"grosso": .45, "sottile": .30}
FOTOGRAMMI = 8
PASSO = 120 / FOTOGRAMMI               # il disegno si ripete tre volte in un giro: 8 fotogrammi e ricomincia


def _su_tronco(R, x, a, dr=0.0):
    r = R + dr
    return Vector((x, -r * math.cos(rad(a)), RAGGI_Z(R) + r * math.sin(rad(a))))


def RAGGI_Z(R):
    return R


def _placca(c, R, x0, x1, a0, a1, alto, col, na=2, cont=True, sm=.03):
    """Scaglia che segue la curva del tronco, sporgente di alto."""
    v, n = [], na + 1
    for dr, q in ((-.03, 0), (alto, sm)):
        for x in (x0 + q, x1 - q):
            for i in range(n):
                a = a0 + (a1 - a0) * i / na
                a += (q / R * 57) * (1 if i == 0 else (-1 if i == na else 0)) * .6
                v.append(_su_tronco(R, x, a, dr))
    f = []
    for i in range(na):
        f.append([2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1])       # sopra
    f += [[i, 2 * n + i, 2 * n + i + 1, i + 1] for i in range(na)]            # testate
    f += [[n + i, n + i + 1, 3 * n + i + 1, 3 * n + i] for i in range(na)]
    f += [[0, n, 3 * n, 2 * n], [n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1]]
    c.aggiungi(v, f, mat(col), contorno=cont)


def tronco(tipo="grosso", fot=0):
    """Il tronco senza freccia. fot: fotogramma del giro (0..7)."""
    c = Costruttore()
    R = RAGGI[tipo]
    rng = random.Random(7 if tipo == "grosso" else 21)
    base = fot * PASSO
    l = LUNGO / 2
    grosso = tipo == "grosso"
    corpo = "corteccia_scura" if grosso else "scorticato"
    ruota = T((0, 0, R)) @ Rx(-base) @ Ry(90)
    # anima, con le estremità smussate a legno chiaro e gli anelli
    prof = [(-l + .20, R * .955), (-l * .33, R * .955), (l * .33, R * .955), (l - .20, R * .955)]
    v, f = tornio(prof, 18)
    c.aggiungi(v, f[1:-1], mat(corpo), M=ruota)
    for s in (-1, 1):
        pr = [(l - .20, R * .955), (l - .13, R * .86), (l - .07, R * .74), (l, R * .60), (l, R * .44), (l, R * .28), (l, R * .12), (l, 0)]
        v, f, nomi = [], [], []
        for x, r in pr[:-1]:
            v += [(r * math.cos(2 * math.pi * (k + .5) / 18), r * math.sin(2 * math.pi * (k + .5) / 18), x) for k in range(18)]
        v.append((0, 0, l))
        for j in range(len(pr) - 2):
            f += [[j * 18 + k, j * 18 + (k + 1) % 18, (j + 1) * 18 + (k + 1) % 18, (j + 1) * 18 + k] for k in range(18)]
            nomi += [("legno", "anello")[j % 2]] * 18
        o = (len(pr) - 2) * 18
        f += [[o + k, o + (k + 1) % 18, len(v) - 1] for k in range(18)]
        nomi += ["corteccia_2"] * 18
        c.aggiungi_misti(v, f, nomi, ruota if s == 1 else T((0, 0, R)) @ Rx(-base) @ Rz(180) @ Ry(90))
    # scaglie (o fibre del legno) su sei file, ripetute tre volte
    passo = 20.0
    for k in range(6):
        if grosso:
            x = -l + .20 + rng.uniform(0, .05)
            while x < l - .32:
                w = min(rng.uniform(.55, 1.05), l - .20 - x)
                if l - .20 - x - w < .3:
                    w = l - .20 - x
                col = rng.choice(["corteccia", "corteccia", "corteccia_2", "corteccia_3"])
                alto = rng.uniform(.0, .035)
                for g in range(3):
                    a = base + g * 120 + k * passo
                    _placca(c, R, x + .012, x + w - .012, a + 1.2, a + passo - 1.2, alto, col)
                x += w
        else:
            for q in range(3):
                x = rng.uniform(-l + .3, l - 1.2)
                w = rng.uniform(.5, 1.1)
                for g in range(3):
                    a = base + g * 120 + k * passo + 6
                    _placca(c, R * .955, x, min(x + w, l - .25), a, a + 6, .006, "scorticato_2", 1, cont=False, sm=.015)
            if k in (1, 4):                                                # ultimi pezzi di corteccia attaccati
                x = (-1.9, 1.15)[k // 4]
                for g in range(3):
                    a = base + g * 120 + k * passo
                    _placca(c, R, x, x + .55, a, a + 30, .015, "corteccia", 2)
    # muschio e un nodo
    for x, a, w, da in ((-1.72, 28, .46, 26), (-1.46, 48, .30, 18), (1.42, 86, .52, 24), (1.80, 70, .26, 16)) if grosso else ():
        for g in range(3):
            A = base + g * 120 + a
            _placca(c, R, x, x + w, A, A + da, .055, "muschio", 2, sm=.05)
            _placca(c, R, x + w * .25, x + w * .7, A + da * .25, A + da * .75, .085, "muschio_2", 1, cont=False, sm=.03)
    for g in range(3):
        for x, a in ((.78, 20), (-.80, 82)):
            p = _su_tronco(R, x, base + g * 120 + a, .0)
            M = T(p) @ Rx(90 - (base + g * 120 + a))
            c.aggiungi(*tornio([(0, .085), (.045, .07), (.05, .0)], 8), mat("corteccia_scura" if grosso else "corteccia_2"), M=M, contorno=grosso)
            c.aggiungi(*tornio([(0, .045), (.056, .040), (.057, .0)], 7), mat("anello"), M=M, contorno=False)
    return c


def freccia(tipo="grosso", fot=0, verso=1, x=0.0):
    """Freccia di vernice bianca (tre volte sul giro): verso 1 indica il fondo, -1 noi."""
    c = Costruttore()
    R = RAGGI[tipo]
    alto = .045 if tipo == "grosso" else .02
    k = 1.0 if tipo == "grosso" else .85
    for bordo, col, dr in ((.045, "inchiostro", 0), (0, "bianco", .010)):
        b = bordo * 57 / R
        for g in range(3):
            # t da 0 (coda) a 1 (punta), mezza larghezza
            sez = [(-b / 74, .10 + bordo), (.25, .10 + bordo), (.5 - b / 74, .10 + bordo), (.5 - b / 74, .27 + bordo * 1.8), (.75, .135 + bordo * 1.4), (1 + b / 50, .012)]
            v, f = [], []
            for t, w in sez:
                a = fot * PASSO + g * 120 + 40 + verso * (t - .5) * 74
                v += [_su_tronco(R, x + q * w * k, a, alto + dr) for q in (-1, 0, 1)]
            for j in range(len(sez) - 1):
                f += [[j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3] for i in range(2)]
            if verso < 0:
                f = [fa[::-1] for fa in f]
            c.aggiungi(v, f, materiale("vernice", "bianco", rough=.6, emis=.18) if col == "bianco" else mat(col), contorno=False)
    return c


def macchia_ghiaccio(tipo="grosso", angolo=40.0, x=0.0):
    """Lastra di ghiaccio aderente al tronco: gira con lui, angolo = centro della macchia."""
    c = Costruttore()
    R = RAGGI[tipo]
    giro = [(1.0, 0), (.86, .5), (.40, .95), (-.15, .80), (-.62, 1.0), (-1.0, .35), (-.88, -.35), (-.45, -.95), (.1, -.78), (.62, -1.0), (.95, -.55)]
    n = len(giro)
    for kk, dr, col in ((1.0, .055, "ghiaccio"), (.62, .070, "ghiaccio_2")):
        v = [_su_tronco(R, x, angolo, dr)]
        for q in (.5, 1.0):
            v += [_su_tronco(R, x + u * .42 * kk * q, angolo + w * 32 * kk * q, dr) for u, w in giro]
        v += [_su_tronco(R, x + u * .46 * kk, angolo + w * 35 * kk, -.02) for u, w in giro]
        f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        for j in range(2):
            f += [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for i in range(n)]
        c.aggiungi(v, f, materiale(col, col, rough=.15), contorno=kk == 1.0)
    return c


# ---------------------------------------------------------------------------
# Acqua e oggetti
# ---------------------------------------------------------------------------
def _schiuma():
    return materiale("spruzzo", "bianco", rough=.7, emis=.12)


def _goccia(c, x, y, z, r, inc=0.0):
    c.aggiungi(*tornio([(-r, 0), (-r * .55, r * .78), (r * .15, r * .8), (r * 1.7, 0)], 6), _schiuma(), M=T((x, y, z)) @ Ry(inc))


def spruzzo(k=0):
    """Tonfo in tre fotogrammi: 0 corona che nasce, 1 colonna alta, 2 ricade."""
    c = Costruttore()
    rng = random.Random(3 + k)
    r, alto, n, inc = [(.52, .60, 9, 24), (.66, 1.25, 11, 20), (.92, .42, 13, 42)][k]
    # base ad anello
    c.aggiungi(*tornio([(0, r * 1.12), (.09, r * 1.02), (.10, r * .72), (.02, r * .6)], 16), mat("schiuma"))
    for i in range(n):
        a = 360 * i / n + rng.uniform(-6, 6)
        h = alto * (1.0 if i % 2 else .62) * rng.uniform(.88, 1.12)
        M = Rz(a) @ T((r * .82, 0, .03)) @ Ry(inc)
        w = .16 if k != 1 else .19
        c.aggiungi(*tornio([(0, w * .9), (h * .30, w), (h * .68, w * .62), (h, 0)], 6), _schiuma(), M=M @ Sc(.62, 1, 1))
        if k > 0 or i % 2:
            p = M @ Vector((.02, 0, h * 1.22))
            _goccia(c, p.x, p.y, p.z, rng.uniform(.045, .085), 0 if k < 2 else 180)
    if k == 1:
        c.aggiungi(*tornio([(0, .42), (.35, .30), (.80, .26), (1.15, .30), (1.38, .20), (1.55, 0)], 9), _schiuma())
        for i in range(6):
            a = 60 * i + 20
            _goccia(c, .42 * math.cos(rad(a)), .42 * math.sin(rad(a)), 1.45 + .22 * (i % 3), .085)
    elif k == 0:
        c.aggiungi(*tornio([(0, .34), (.22, .24), (.44, .12), (.56, 0)], 8), _schiuma())
    else:
        for i in range(5):
            a = 72 * i
            _goccia(c, .40 * math.cos(rad(a)), .40 * math.sin(rad(a)), .55 + .12 * (i % 2), .07, 180)
    return c


def cerchi(k=1):
    """Onde ad anello che si allargano (piatte, a pelo d'acqua)."""
    c = Costruttore()
    for i in range(k + 1):
        r = .45 + .42 * i
        w = .045 - .008 * i
        v, f, n = [], [], 28
        for q, z in ((r - w, .008), (r, .022), (r + w, .008)):
            v += [(q * math.cos(2 * math.pi * j / n), q * math.sin(2 * math.pi * j / n), z) for j in range(n)]
        for j in range(2):
            f += [[j * n + a, (j + 1) * n + a, (j + 1) * n + (a + 1) % n, j * n + (a + 1) % n] for a in range(n)]
        c.aggiungi(v, f, mat("schiuma" if i % 2 == 0 else "onda"), contorno=False)
    return c


def corteccia(k=0):
    """Pezzo di corteccia che salta via, in tre forme."""
    c = Costruttore()
    giro = [[(-.17, -.07), (.02, -.10), (.19, -.05), (.15, .06), (-.03, .10), (-.19, .05)], [(-.11, -.10), (.10, -.12), (.13, .04), (.02, .14), (-.13, .07)],
            [(-.22, -.03), (.0, -.065), (.23, -.02), (.20, .05), (-.02, .035), (-.21, .06)]][k]
    n = len(giro)
    v = [(x, y, .02 + .28 * x * x) for x, y in giro] + [(x * .9, y * .85, .065 + .28 * x * x) for x, y in giro]
    f = [list(range(n))[::-1], [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    c.aggiungi_misti(v, f, ["legno", "corteccia"] + ["corteccia_2"] * n)
    return c.appoggia()


POSE_PAPERA = ["curiosa", "spaventata"]


def papera(posa="curiosa"):
    c = Costruttore()
    sp = posa == "spaventata"
    E(c, 0, 0, .15, .27, .19, .16, "papera", seg=11, an=7)
    E(c, .24, 0, .24, .10, .08, .06, "papera", Ry(-35), seg=7, an=5)
    zt = .52 if sp else .42
    Tu(c, [(-.12, 0, .20), (-.16, 0, zt - .08)], [.10, .085], "papera", 8)
    K = T((-.18, -.01, zt)) @ Ry(0 if sp else 16) @ Rx(-14) @ Rz(-28)
    H = ("sfera", 0, 0, 0, .135, .13, .13)
    E(c, 0, 0, 0, .135, .13, .13, "papera", seg=11, an=8, M=K)
    B(c, 0, -.155, -.030, .13, .11, .026, "becco", .010, M=K)
    B(c, 0, -.145, -.075 if sp else -.052, .11, .09, .022, "becco", .008, Rx(14 if sp else 0), M=K)
    for s in (-1, 1):
        k = 1.25 if sp else 1.0
        decal(c, H, ellisse(.036 * k, .042 * k, 9), s * .060, .042, "occhio", h=.008, M=K, anelli=(1.0,))
        decal(c, H, ellisse(.016 if sp else .023, .018 if sp else .027, 7), s * .057, .038, "inchiostro", h=.013, M=K, anelli=(1.0,))
        if sp:
            Tu(c, [(.02, s * .15, .20), (.06, s * .32, .33), (.10, s * .44, .30)], [.06, .075, .03], "larice", 6)
        else:
            E(c, .05, s * .175, .18, .13, .035, .08, "larice", Ry(-14), seg=8, an=5, cont=False)
    for a in (-22, 0, 22):
        c.aggiungi(*cilindro(4, .022, 0, .11), mat("larice"), M=K @ T((.05 * math.sin(rad(a)), .02, .155)) @ Ry(a), contorno=False)
    return c.appoggia()


def boa(tipo="tonda"):
    """Due boe: «tonda» a spicchi e «alta» con la bandierina."""
    c = Costruttore()
    if tipo == "tonda":
        v, f = sfera(10, 8)
        nomi = []
        for fa in f:
            a = math.degrees(math.atan2(sum(v[i][1] for i in fa), sum(v[i][0] for i in fa))) % 360
            nomi.append("ruggine" if int(a // 72) % 2 == 0 else "crema")
        c.aggiungi_misti(v, f, nomi, T((0, 0, .24)) @ Sc(.27, .27, .25))
        Tu(c, [(0, 0, .46), (0, 0, .54)], .06, "corteccia", 7)
        c.aggiungi(*toro(.055, .018, 10, 5), mat("corteccia_2"), M=T((0, 0, .59)))
    else:
        Gi(c, [(0, .20), (.10, .24), (.24, .20), (.40, .15), (.56, .10), (.64, .07)], 10, ["larice", "larice", "abete", "larice", "larice"])
        Tu(c, [(0, 0, .60), (0, 0, 1.0)], .020, "corteccia", 6)
        c.aggiungi(*prisma([(.0, .98), (.30, .88), (.0, .78)], .022), mat("ruggine"))
    return c


def cartello(nome="castoro"):
    """Cartello di legno col ritratto (scolpito in bassorilievo) dell'avversario che arriva."""
    c = Costruttore()
    Tu(c, [(0, .06, 0), (0, .06, 1.0)], .055, "corteccia", 7)
    B(c, 0, 0, 1.12, 1.02, .07, 1.0, "legno", .03)
    for z in (.90, 1.20):
        B(c, 0, -.037, z, .96, .006, .012, "anello", .002, cont=False)
    for x, z, sx, sz in ((0, .62, 1.14, .09), (0, 1.62, 1.14, .09), (-.53, 1.12, .09, 1.0), (.53, 1.12, .09, 1.0)):
        B(c, x, -.02, z, sx, .11, sz, "corteccia_2", .02)
    for x, s in ((-.53, -1), (.53, 1)):                                    # foglie agli angoli
        E(c, x, -.09, 1.62, .11, .03, .055, "larice", Ry(s * 40), seg=6, an=4)
        E(c, x + s * .02, -.10, 1.55, .10, .03, .05, "ruggine", Ry(-s * 25), seg=6, an=4, cont=False)
    k = {"gemelli": .98, "orsa": .84, "postino": 1.08}.get(nome, 1.0) * .80 * .33 / CORPI[nome]["rt"]
    dz = {"nonna": -.08, "fornaia": -.10, "gemelli": -.06, "postino": -.06, "orsa": -.05}.get(nome, -.02)
    t = Costruttore()
    testa(t, nome, I4, "felice" if nome in ("fornaia", "nonna") else ("sforzo" if nome in ("orsa", "castoro") else "calma"))
    c.unisci(t, T((0, -.075, 1.12 + dz)) @ Sc(k, k * .42, k) @ Rx(-8))
    return c


def medaglia():
    """Medaglia di legno: rondella di tronco con la corteccia, un'onda e una stella, nastro ruggine."""
    c = Costruttore()
    for s in (-1, 1):
        c.aggiungi(*prisma([(s * .03, .52), (s * .17, .52), (s * .34, 1.10), (s * .18, 1.10)][::s], .03), mat("ruggine"), M=T((0, .03 + .012 * s, 0)))
        c.aggiungi(*prisma([(s * .085, .52), (s * .115, .52), (s * .275, 1.10), (s * .245, 1.10)][::s], .034), mat("crema"), M=T((0, .028 + .012 * s, 0)), contorno=False)
    D(c, 0, .05, .36, .36, .12, "corteccia", 16)
    for r, col, y in ((.31, "legno", -.068), (.27, "anello", -.074), (.25, "legno", -.080)):
        D(c, 0, y + .01, .36, r, .014, col, 16, cont=False, r2=r)
    st = [(.15 * (1 if i % 2 == 0 else .45) * math.sin(rad(36 * i)), .42 + .15 * (1 if i % 2 == 0 else .45) * math.cos(rad(36 * i))) for i in range(10)]
    c.aggiungi(*prisma(st, .05), mat("larice"), M=T((0, -.095, 0)))
    Tu(c, [(-.17, -.095, .215), (-.10, -.10, .245), (-.03, -.10, .205), (.04, -.10, .245), (.11, -.10, .205), (.17, -.095, .235)], .018, "abete", 5, cont=False)
    return c


POSE_BARCHETTA = ["attesa", "gong"]


def barchetta(posa="attesa"):
    """La barchetta del giudice: omino col cappello piumato, mazzuolo e gong appeso."""
    c = Costruttore()
    n, v, f = 16, [], []
    def giro(lx, ly, z, su=0.0):
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = math.cos(a), math.sin(a)
            out.append((lx * x, ly * y * (1 - .35 * abs(x) ** 3), z + su * abs(x) ** 2.5))
        return out
    anelli = [giro(.72, .22, 0), giro(1.02, .38, .24, .14), giro(1.06, .41, .27, .15), giro(.96, .34, .27, .14), giro(.80, .24, .10)]
    for a in anelli:
        v += a
    f.append(list(range(n))[::-1])
    nomi = ["corteccia"]
    for j in range(4):
        f += [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for k in range(n)]
        nomi += [("ruggine", "larice", "larice", "corteccia_2")[j]] * n
    f.append([4 * n + k for k in range(n)])
    nomi.append("corteccia_2")
    c.aggiungi_misti(v, f, nomi)
    # gong sul telaio
    for x in (.12, .78):
        Tu(c, [(x, 0, .12), (x, 0, 1.08)], .035, "corteccia", 6)
    Tu(c, [(.02, 0, 1.08), (.88, 0, 1.08)], .042, "corteccia_2", 6)
    M = T((.45, 0, .70)) @ Rx(0 if posa == "attesa" else -16)
    D(c, 0, .03, 0, .27, .06, "oro", 16, M=M)
    D(c, 0, -.035, 0, .16, .012, "oro_scuro", 14, M=M, cont=False)
    D(c, 0, -.045, 0, .075, .03, "ottone_chiaro", 10, M=M, cont=False)
    for x in (-.14, .14):
        Tu(c, [(.45 + x, 0, 1.06), (.45 + x, 0, .90)], .010, "crema", 4, cont=False)
    # il giudice
    J = T((-.38, 0, .16)) @ Ry(0 if posa == "attesa" else 9)
    prof = [(0, .24), (.14, .27), (.34, .23), (.48, .15), (.54, .08)]
    c.aggiungi(*tornio(prof, 11), mat("abete"), M=J)
    toppa(c, prof, 1.0, .02, .46, 13, "crema", J, h=.008, na=2, nz=3)
    K = J @ T((0, -.01, .70)) @ Rx(-20) @ Rz(16)
    H = ("sfera", 0, 0, 0, .20, .19, .20)
    E(c, 0, 0, 0, .20, .19, .20, "pelle_rosa", seg=11, an=8, M=K)
    volto(c, K, dict(H=H, ex=.075, ez=.03, er=.046, bz=-.07, bl=.04, cig="capelli_grigi"), "calma" if posa == "attesa" else "felice")
    E(c, 0, -.10, -.13, .14, .11, .13, "capelli_grigi", seg=8, an=6, M=K)
    E(c, 0, -.20, -.025, .035, .035, .03, "pelle_rosa", seg=6, an=5, M=K)
    c.aggiungi(*tornio([(.10, .17), (.095, .30), (.12, .31), (.13, .19)], 13), mat("ruggine"), M=K @ Rx(-8))
    c.aggiungi(*tornio([(.12, .19), (.30, .13), (.32, 0)], 11), mat("ruggine"), M=K @ Rx(-8))
    Tu(c, [(.15, -.08, .16), (.21, -.05, .32), (.17, .0, .46)], [.018, .040, .006], "larice_2", 5, M=K @ Rx(-8))
    sp = {-1: ((-.20, 0, .38), (-.32, -.12, .24), (-.18, -.24, .20)), 1: ((.20, 0, .38), (.32, -.14, .36), (.30, -.22, .56)) if posa == "attesa" else ((.20, 0, .38), (.38, -.10, .48), (.54, -.14, .52))}
    for s, p in sp.items():
        Tu(c, p, [.075, .065, .055], "abete", 6, M=J)
        E(c, *p[2], .058, .055, .058, "pelle_rosa", seg=6, an=4, M=J)
    q = Vector(sp[1][2])
    e = q + (Vector((-.05, -.02, .34)) if posa == "attesa" else Vector((.17, -.02, .10)))
    Tu(c, [tuple(q - (e - q) * .25), tuple(e)], .018, "legno", 5, M=J)
    E(c, *e, .075, .075, .075, "crema", seg=7, an=5, M=J)
    return c


# ---------------------------------------------------------------------------
# Rive: tre strati bassi visti di fronte (x da -5,2 a 5,2; z = 0 a pelo d'acqua; y cresce verso il fondo)
# ---------------------------------------------------------------------------
RIVE = ["sagra", "segheria", "ghiaccio", "lanterne"]
MEZZA = 5.2
TINTE = {   # abeti, larici, prato davanti, prato dietro, colline
    "sagra": (("abete", "abete_2", "abete_3"), ("larice", "larice_2", "larice_3"), "prato", "prato_2", ("colle_2", "colle")),
    "segheria": (("abete", "abete_2", "abete_3"), ("larice", "larice_3", "ruggine"), "terra", "prato", ("colle_2", "colle")),
    "ghiaccio": (("abete_neve", "abete_2", "abete_neve"), ("abete_neve", "abete_2", "abete_neve"), "neve", "neve_2", ("colle_neve", "neve_2")),
    "lanterne": (("notte_2", "notte", "notte_2"), ("notte_2", "prato_notte", "notte"), "prato_notte", "notte_2", ("notte_3", "notte_3")),
}


def abete(c, x, y, z, h, cols, neve=False, larice=False, seg=7):
    """Conifera a tre palchi. I larici sono più stretti e chiari."""
    w = h * (.22 if larice else .29)
    Tu(c, [(x, y, z), (x, y, z + h * .25)], h * .035, "corteccia", 5, cont=False)
    for k, (z0, z1, r) in enumerate(((.12, .55, 1.0), (.36, .78, .76), (.60, 1.0, .50))):
        M = T((x, y, z + h * z0)) @ Rz(x * 97 + k * 25)
        c.aggiungi(*tornio([(0, w * r), (h * (z1 - z0), 0)], seg), mat(cols[k % len(cols)]), M=M, contorno=False)
        if neve:
            H = h * (z1 - z0)
            c.aggiungi(*tornio([(H * .46, w * r * .60), (H * 1.03, 0)], seg), mat("neve"), M=M, contorno=False)


def _colle(c, y, alto, onda, fase, col, base=-.6, n=22, spess=.25):
    """Striscia di terreno col bordo ondulato."""
    p = [(-MEZZA, base)] + [(MEZZA, base)] + [(MEZZA - 2 * MEZZA * i / n, alto + onda * math.sin(fase + i * .9) + onda * .5 * math.sin(fase * 2 + i * 2.1)) for i in range(n + 1)]
    c.aggiungi(*prisma(p, spess), mat(col), M=T((0, y, 0)), contorno=False)


def _bandierine(c, a, b, y, cala, n=9, colori=("rosso", "larice", "crema", "abete_2")):
    pt = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n - cala * math.sin(math.pi * i / n)) for i in range(n + 1)]
    Tu(c, [(x, y, z) for x, z in pt], .012, "corteccia_scura", 4, cont=False)
    for i in range(n):
        x, z = (pt[i][0] + pt[i + 1][0]) / 2, (pt[i][1] + pt[i + 1][1]) / 2
        c.aggiungi(*prisma([(x - .075, z), (x, z - .19), (x + .075, z)], .012), mat(colori[i % len(colori)]), M=T((0, y - .01, 0)), contorno=False)


def _lampioncino(c, x, y, z, r, col):
    m = materiale("luce_" + col, col, rough=.8, emis=.9)
    c.aggiungi(*tornio([(-r, r * .5), (-r * .6, r * .92), (0, r * 1.05), (r * .6, r * .92), (r, r * .5)], 7), m, M=T((x, y, z)), contorno=False)
    for q in (-1.06, 1.06):
        c.aggiungi(*cilindro(5, r * .45, None, r * .16), mat("corteccia_scura"), M=T((x, y, z + q * r)), contorno=False)


def _sassi(c, rng, y, z, n, cols=("pietra", "pietra_2"), r0=.10):
    for _ in range(n):
        r = r0 * rng.uniform(.7, 1.7)
        c.aggiungi(*ico(1, 1.0), mat(rng.choice(cols)), M=T((rng.uniform(-MEZZA + .2, MEZZA - .2), y + rng.uniform(-.1, .1), z)) @ Rz(rng.uniform(0, 90)) @ Sc(r * 1.4, r, r), contorno=False)


def _canne(c, x, y, z, k=1.0, col="canna", pan="corteccia_2"):
    for dx, h, a in ((-.12, .62, -8), (-.03, .85, -2), (.06, .70, 5), (.14, .52, 11)):
        e = Vector((dx + math.sin(rad(a)) * h, 0, h)) * k
        Tu(c, [(x + dx * k, y, z), (x + e.x, y, z + e.z)], .014 * k, col, 4, cont=False)
        Tu(c, [(x + e.x * .98, y, z + e.z - .12 * k), (x + e.x * 1.01, y, z + e.z + .06 * k)], .036 * k, pan, 5, cont=False)


def _palco(c):
    """Il palco della sagra, con tendone a spicchi e bandierine."""
    y = 1.9
    B(c, 0, y, .52, 2.5, .8, .34, "corteccia_2", 0, cont=False)
    for i in range(7):
        B(c, -1.08 + .36 * i, y - .41, .50, .30, .03, .28, ("legno", "anello")[i % 2], 0, cont=False)
    B(c, 0, y + .32, 1.22, 2.3, .06, 1.1, "ruggine", 0, cont=False)
    for x in (-1.15, 1.15):
        Tu(c, [(x, y - .33, .6), (x, y - .33, 1.80)], .045, "legno", 6, cont=False)
    n = 10                                                                 # tettoia a strisce con la frangia
    for i in range(n):
        x0, x1 = -1.35 + 2.7 * i / n, -1.35 + 2.7 * (i + 1) / n
        k = lambda x: x * .55
        v = [(x0, y - .55, 1.72), (x1, y - .55, 1.72), (k(x1), y + .1, 2.25), (k(x0), y + .1, 2.25), ((x0 + x1) / 2, y - .56, 1.56)]
        c.aggiungi(v, [[0, 1, 2, 3], [4, 1, 0]], mat(("rosso", "crema")[i % 2]), contorno=False)
    # sul fondale del palco, un tronco dipinto con due omini stilizzati
    Tu(c, [(-.62, y + .27, 1.02), (.62, y + .27, 1.02)], .085, "legno", 8, cont=False)
    for s in (-1, 1):
        Tu(c, [(s * .32, y + .26, 1.10), (s * .42, y + .26, 1.38)], .05, "larice_2", 6, cont=False)
        E(c, s * .45, y + .26, 1.47, .07, .04, .07, "larice_2", seg=7, an=5, cont=False)


def _segheria(c):
    """Capanna di assi col tetto di scandole, ruota ad acqua e cataste."""
    y = 2.0
    B(c, .3, y, .95, 2.4, .9, 1.2, "corteccia_2", 0, cont=False)
    for i in range(8):
        B(c, -.75 + .30 * i, y - .46, .95, .26, .03, 1.16, ("cuoio", "corteccia_2", "cuoio_scuro")[i % 3], 0, cont=False)
    B(c, .55, y - .48, .80, .62, .04, .86, "corteccia_scura", 0, cont=False)
    B(c, 1.15, y - .48, 1.12, .34, .04, .34, "larice_2", 0, cont=False)
    for r in range(5):                                                     # scandole
        z, yy = 1.52 + .16 * r, y - .66 + .15 * r
        for i in range(12):
            B(c, -1.08 + .25 * i + (.12 if r % 2 else 0), yy, z, .235, .10, .20, ("ruggine", "cuoio", "corteccia_2")[(i * 2 + r) % 3], 0, Rx(-40), cont=False)
    M = T((-1.45, y - .55, .62)) @ Rx(0)                                   # ruota
    for dy in (0, .30):
        c.aggiungi(*toro(.72, .060, 16, 4), mat("legno"), M=M @ T((0, dy, 0)), contorno=False)
    for k in range(8):
        a = 45 * k + 10
        d = Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
        Tu(c, [tuple(M @ Vector((0, 0, 0))), tuple(M @ (d * .72))], .03, "legno", 4, cont=False)
        B(c, *(M @ (d * .76) + Vector((0, .15, 0))), .24, .36, .035, "legno", 0, Ry(-a), cont=False)
    D(c, *(M @ Vector((0, -.02, 0))), .11, .06, "corteccia_scura", 9, cont=False)
    for x0, righe in ((3.0, 4), (-3.4, 3)):                                # cataste
        for r in range(righe):
            for i in range(righe - r + 1):
                x, z = x0 + (i - (righe - r) / 2) * .36, .44 + .31 * r
                c.aggiungi(*tornio([(0, .175), (.5, .175)], 9), mat("corteccia"), M=T((x, y + .1, z)) @ FRONTE, contorno=False)
                D(c, x, y - .39, z, .150, .012, "legno", 9, cont=False)
                D(c, x, y - .40, z, .075, .010, "anello", 8, cont=False)


def riva(nome="sagra"):
    """I tre strati di una delle quattro acque: {lontano, medio, vicino}."""
    ab, la, pr, pr2, col = TINTE[nome]
    rng = random.Random({"sagra": 5, "segheria": 11, "ghiaccio": 23, "lanterne": 31}[nome])
    neve = nome == "ghiaccio"
    lon, med, vic = Costruttore(), Costruttore(), Costruttore()
    # lontano: colline e bosco rado
    _colle(lon, 5.2, 1.70, .20, 1.0, col[0])
    _colle(lon, 4.6, 1.15, .16, 2.6, col[1])
    x = -MEZZA + .15
    while x < MEZZA:
        g = rng.random() < .35
        abete(lon, x, 4.2 + rng.uniform(-.2, .2), .75, rng.uniform(1.0, 1.55), la if g else ab, neve and rng.random() < .5, g, 6)
        x += rng.uniform(.42, .72)
    if nome == "lanterne":
        lon.aggiungi(*tornio([(0, .36), (.03, .36), (.05, .32)], 18), materiale("luna_piena", "luna", emis=1.0), M=T((1.25, 5.6, 2.06)) @ FRONTE, contorno=False)
        for dx, dz, r in ((-.12, .10, .085), (.14, -.05, .06), (-.02, -.18, .05)):
            D(lon, 1.25 + dx, 5.55, 2.06 + dz, r, .012, "lanterna_3", 9, cont=False)
    # medio: il luogo
    _colle(med, 2.6, .52, .07, .4, pr2)
    if nome == "sagra":
        _palco(med)
        for a, b in (((-4.9, 1.75), (-1.35, 2.05)), ((1.35, 2.05), (4.9, 1.75))):
            _bandierine(med, a, b, 1.5, .32, 11)
        for x in (-4.9, 4.9):
            Tu(med, [(x, 1.5, .3), (x, 1.5, 1.85)], .04, "legno", 5, cont=False)
        alberi = ((-4.3, 2.1, 1), (-3.3, 2.0, 0), (-2.2, 1.75, 1), (2.15, 1.85, 0), (3.2, 2.1, 1), (4.35, 1.8, 0))
    elif nome == "segheria":
        _segheria(med)
        alberi = ((-4.6, 2.0, 0), (-2.45, 2.1, 1), (2.1, 2.15, 0), (4.4, 1.9, 1))
    elif nome == "ghiaccio":
        alberi = ((-4.4, 2.0, 0), (-3.5, 1.5, 0), (-2.0, 2.2, 0), (-.9, 1.4, 0), (1.0, 1.7, 0), (2.0, 2.3, 0), (3.3, 1.5, 0), (4.4, 2.0, 0))
        B(med, .0, 1.9, .75, .9, .6, .62, "cuoio", 0, cont=False)         # capanno dei pescatori
        B(med, .0, 1.58, .70, .26, .04, .46, "corteccia_scura", 0, cont=False)
        med.aggiungi(*prisma([(-.62, 1.02), (.62, 1.02), (0, 1.55)], .85), mat("neve"), M=T((0, 1.9, 0)), contorno=False)
        med.aggiungi(*prisma([(-.42, 1.02), (.42, 1.02), (0, 1.38)], .02), mat("cuoio_scuro"), M=T((0, 1.46, 0)), contorno=False)
    else:
        alberi = ((-4.5, 2.0, 0), (-3.4, 1.7, 1), (-2.3, 2.2, 0), (-1.0, 1.5, 1), (.9, 2.1, 0), (2.4, 1.7, 1), (3.5, 2.2, 0), (4.6, 1.8, 0))
        for i, (a, b) in enumerate((((-4.9, 1.75), (-1.7, 1.95)), ((-1.7, 1.95), (1.7, 1.95)), ((1.7, 1.95), (4.9, 1.75)))):
            n = 8
            pt = [(a[0] + (b[0] - a[0]) * k / n, 1.4, a[1] + (b[1] - a[1]) * k / n - .38 * math.sin(math.pi * k / n)) for k in range(n + 1)]
            Tu(med, pt, .012, "crema", 4, cont=False)
            for k in range(1, n):
                _lampioncino(med, pt[k][0], 1.38, pt[k][2] - .17, .125, ("lanterna", "lanterna_2", "lanterna_3")[(k + i) % 3])
        for x in (-4.9, -1.7, 1.7, 4.9):
            Tu(med, [(x, 1.4, .3), (x, 1.4, 2.02)], .04, "corteccia", 5, cont=False)
    for x, h, g in alberi:
        abete(med, x, 2.35, .42, h, la if g else ab, neve, g and not neve)
    # vicino: sponda, sassi, erba
    _colle(vic, .30, .20, .035, 1.7, pr, base=-.25, spess=.6)
    _colle(vic, -.02, .055, .02, .3, {"sagra": "terra", "segheria": "corteccia_2", "ghiaccio": "ghiaccio_2", "lanterne": "notte_3"}[nome], base=-.25, spess=.10)
    _sassi(vic, rng, -.08, .05, 13, ("neve", "ghiaccio_2") if neve else (("notte_2", "prato_notte") if nome == "lanterne" else ("pietra", "pietra_2")))
    for x in (-4.6, -3.1, 2.7, 4.4) if nome != "sagra" else (-4.5, 3.6):
        _canne(vic, x, .0, .10, .95, "canna" if nome != "lanterne" else "prato_notte", "corteccia_2" if nome != "lanterne" else "corteccia_scura")
    if nome == "sagra":                                                    # zucche e staccionata bassa
        for x, r in ((-3.4, .17), (-3.05, .12), (2.9, .15), (4.5, .18)):
            for k in range(5):
                a = 72 * k
                E(vic, x + .5 * r * math.sin(rad(a)), -.05 - .4 * r * math.cos(rad(a)), .16 + r * .55, r * .62, r * .6, r * .72, "becco", seg=6, an=4, cont=False)
            Tu(vic, [(x, -.05, .16 + r), (x + .02, -.05, .16 + r * 1.7)], .02, "abete", 4, cont=False)
    elif nome == "segheria":
        for x in (-1.9, .6, 1.9, 3.6):                                     # ceppi con l'anello chiaro
            vic.aggiungi(*tornio([(.1, .17), (.34, .15)], 9), mat("corteccia"), M=T((x, .0, 0)), contorno=False)
            vic.aggiungi(*tornio([(.33, .125), (.35, .125)], 9), mat("legno"), M=T((x, .0, 0)), contorno=False)
    elif nome == "ghiaccio":
        for x, w in ((-3.9, .55), (-2.2, .35), (.4, .45), (2.0, .60), (3.7, .40)):   # lastre
            v = [(x + w * math.cos(rad(a)) * k, -.28 + .20 * math.sin(rad(a)) * k, .015 + dz) for dz in (0, .05) for a, k in ((0, 1), (55, .9), (110, 1.05), (180, .95), (235, 1.1), (300, .9))]
            f = [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]] + [[i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6] for i in range(6)]
            vic.aggiungi(v, f, mat("ghiaccio_2"), contorno=False)
    else:
        for i, x in enumerate((-3.8, -1.2, 1.5, 3.4)):                     # lanterne posate sulla sponda
            _lampioncino(vic, x, -.08, .32, .13, ("lanterna", "lanterna_3", "lanterna_2")[i % 3])
    return {"lontano": lon, "medio": med, "vicino": vic}


POSE_PUBBLICO = ["fermo", "braccia_alzate"]


def pubblico(posa="fermo", seme=4, notte=False):
    """Due file di sagome a tinte spente, larghe quanto la riva (y da 0,9 a 1,2)."""
    c = Costruttore()
    rng = random.Random(seme)
    cols = ("notte_3", "notte", "prato_notte", "notte_3", "folla_5") if notte else ("folla_1", "folla_2", "folla_3", "folla_4", "folla_5")
    for fila, (y, z, passo) in enumerate(((1.25, .55, .50), (.92, .22, .54))):
        x = -MEZZA + .25 + fila * .22
        while x < MEZZA - .1:
            h, col, tipo = rng.uniform(.46, .62), rng.choice(cols), rng.randrange(4)
            dx, al = rng.uniform(-.05, .05), rng.random()
            pelle = "prato_notte" if notte else ("pelle_oliva", "pelle_bruna", "pelle_rosa")[rng.randrange(3)]
            X = x + dx
            su = posa == "braccia_alzate"
            salto = .05 * al if su else 0
            c.aggiungi(*tornio([(-.12, .15), (h * .75, .13), (h, .05)], 6), mat(col), M=T((X, y, z + salto)) @ Sc(1, .7, 1), contorno=False)
            E(c, X, y - .01, z + salto + h + .08, .105, .10, .115, pelle, seg=6, an=4, cont=False)
            cap = rng.choice(cols)
            if tipo == 0:
                c.aggiungi(*tornio([(0, .19), (.02, .19), (.03, .10), (.12, .08), (.13, 0)], 8), mat(cap), M=T((X, y, z + salto + h + .13)), contorno=False)
            elif tipo == 1:
                c.aggiungi(*tornio([(0, .115), (.07, .09), (.12, 0)], 7), mat(cap), M=T((X, y, z + salto + h + .11)), contorno=False)
            for s in (-1, 1):
                if su:
                    p = [(X + s * .11, y, z + salto + h * .82), (X + s * (.17 + .05 * al), y, z + salto + h + .10 + .08 * al)]
                    Tu(c, p, [.045, .035], col, 4, cont=False)
                    c.aggiungi(*cilindro(4, .05, .035, .10), mat(pelle), M=T(p[1]), contorno=False)
                else:
                    Tu(c, [(X + s * .12, y, z + h * .82), (X + s * .15, y - .05, z + h * .35)], [.045, .035], col, 4, cont=False)
            x += passo * rng.uniform(.85, 1.1)
    return c


# ---------------------------------------------------------------------------
# Scena, luci e render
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
    if THREAD:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = THREAD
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
# Render 1: tutti i modelli, di fronte, come saranno gli sprite


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e tutte le pose, inclinati come li vede la camera di gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEF1EC", 0.60)
    L = 21.0
    v = Costruttore()
    v.aggiungi(*scatola(80, .1, 80), materiale("vetrina", "#DCDCCB", rough=1.0), M=T((L / 2, 3.2, L / 2)), contorno=False)
    oggetto(v.mesh("vetrina"))

    def metti(c, x, z, k=1.0, alzo=ALZO, rz=0, y=0.0):
        """Il modello con la base in (x, z), visto dall'alto di alzo gradi."""
        oggetto(pronto(c).mesh("m"), T((x, y, z)) @ Rx(alzo) @ Rz(rz) @ Sc(k, k, k))

    # 1. sette personaggi per otto pose
    for i, n in enumerate(NOMI):
        z = (19.25, 17.75, 15.80, 13.97, 12.30, 10.55, 9.25)[i]
        for j, p in enumerate(POSE_DI[n]):
            c = persona(n, p)
            if n == "berengario":
                c.unisci(bottoni(p, 3 - j % 3))
            metti(c, 1.10 + 1.94 * j, z, .84)
    # 2. colonna di destra: mutandoni, tronco, freccia
    for j, m in enumerate(MUTANDONI[1:]):
        c = persona("berengario", "passo_a", mutandoni=m)
        c.unisci(bottoni("passo_a", 3))
        metti(c, 16.85 + 1.64 * j, 19.25, .70)
    for i in range(4):
        for tipo, x in (("grosso", 17.10), ("sottile", 19.60)):
            c = tronco(tipo, i % 2 * 2)
            c.unisci(freccia(tipo, i % 2 * 2, 1 if i < 2 else -1))
            metti(c, x, 18.05 - .66 * i, .52)
    c = tronco("grosso", 1)
    c.unisci(macchia_ghiaccio("grosso", 48, .4))
    metti(c, 17.10, 15.41, .52)
    metti(medaglia(), 19.60, 14.90, .92, alzo=18)
    # 3. cartelli, barchetta, oggetti
    for i, n in enumerate(AVVERSARI):
        metti(cartello(n), 16.75 + 1.68 * (i % 3), 13.05 - 1.85 * (i // 3), 1.02, alzo=18)
    for i, p in enumerate(POSE_BARCHETTA):
        metti(barchetta(p), 17.10 + 2.48 * i, 9.72, 1.08)
    for i in range(3):
        metti(spruzzo(i), 1.20 + 2.15 * i, 7.62, .80)
        metti(cerchi(i), 7.35 + 1.75 * i + (.35 if i == 2 else 0), 7.75, .70)
        metti(corteccia(i), 13.0 + .75 * i, 8.30, 1.45)
    for i, p in enumerate(POSE_PAPERA):
        metti(papera(p), 13.15 + 1.35 * i, 7.35, 1.3)
    for i, t in enumerate(("tonda", "alta")):
        metti(boa(t), 16.05 + 1.0 * i, 7.35, 1.2)
    for i, p in enumerate(POSE_PUBBLICO):                                  # un pezzo delle due strisce di pubblico
        c = pubblico(p)
        o = Costruttore()
        fuori = {k for k, q in enumerate(c.v) if abs(q[0]) > .85}
        for fa, mi in zip(c.f, c.m):
            if not fuori.intersection(fa):
                o.aggiungi([c.v[k] for k in fa], [list(range(len(fa)))], c.mats[mi], contorno=False)
        metti(o, 18.0 + 1.95 * i, 7.35, .95, alzo=12)
    # 4. le quattro rive, col pubblico dove non nasconde il luogo
    for i, n in enumerate(RIVE):
        x, z, k = 5.32 + 10.36 * (i % 2), 4.10 - 3.62 * (i // 2), .975
        cielo = Costruttore()
        cielo.aggiungi(*scatola(2 * MEZZA, .1, 3.2), mat({"sagra": "cielo", "segheria": "cielo", "ghiaccio": "ghiaccio_2", "lanterne": "notte_3"}[n]), M=T((0, 7.0, .80)), contorno=False)
        cielo.aggiungi(*scatola(2 * MEZZA, .1, .42), mat({"lanterne": "notte"}.get(n, "acqua")), M=T((0, -.5, -.17)), contorno=False)
        pz = list(riva(n).values()) + [cielo]
        if n in ("sagra", "lanterne"):
            pz.append(pubblico("braccia_alzate" if n == "sagra" else "fermo", 4 + i, n == "lanterne"))
        for c in pz:
            metti(c, x, z, k, alzo=8, y=-3.5)
    luce("principale", 2.3, "#FFF0D6", direzione=(0.45, 1.0, -0.80), ang=6)
    luce("riempimento", 0.75, "#E4EEF0", direzione=(-0.7, 0.8, -0.1), ang=30)
    camera(sc, (L / 2, -60, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Berengario ha appena spinto verso il fondo mentre l'orsa salutava: il tronco gira, i piedi le scappano
    e lei pende verso di noi con le braccia a mulinello. Alla sponda il castoro aspetta il suo turno."""
    sc = svuota_scena()
    mondo(sc, "#F3E9D2", 0.62)
    LARGO = 4.92                            # le braccia aperte devono starci tutte
    ALTO = LARGO * 1280 / 720

    def metti(c, M):
        return oggetto(pronto(c).mesh("m"), M)

    def qui(c, x, y, z, k=1.0, rz=0, rx=0, ry=0):
        return metti(c, T((x, y, z)) @ Rz(rz) @ Rx(rx) @ Ry(ry) @ Sc(k, k, k))

    # acqua: un piano color tè, con pennellate leggere
    SPONDA = 3.55
    a = Costruttore()
    a.aggiungi([(-9, -9, 0), (9, -9, 0), (9, SPONDA + .05, 0), (-9, SPONDA + .05, 0)], [[0, 1, 2, 3]], mat("acqua"), contorno=False)
    rng = random.Random(12)
    for i in range(54):
        x, y, w = rng.uniform(-2.6, 2.6), rng.uniform(-4.6, SPONDA - .2), rng.uniform(.18, .55)
        if abs(y) < .75:
            continue
        s, h = rng.uniform(.020, .038), .004 + .0006 * i
        a.aggiungi([(x - w, y, h), (x - w * .3, y - s, h), (x + w * .5, y - s * .8, h), (x + w, y, h), (x + w * .4, y + s, h), (x - w * .4, y + s * .8, h)],
                   [[0, 1, 2, 3, 4, 5]], mat("onda" if rng.random() < .6 else "onda_2"), contorno=False)
    metti(a, I4)
    # riva: gli strati visti quasi di fronte, dietro la linea dell'acqua
    R0 = T((0, SPONDA, 0)) @ Rx(-(ALZO - 14)) @ Sc(.80, .80, .80)
    for c in riva("sagra").values():
        metti(c, R0)
    metti(pubblico("braccia_alzate", 9), R0)
    ci = Costruttore()
    ci.aggiungi(*scatola(24, .1, 9), materiale("cielo_scena", "cielo", rough=1.0, emis=.35), M=T((0, 8.5, 3.0)), contorno=False)
    metti(ci, R0)
    # il tronco, mezzo immerso
    giu = .30
    fot = 3
    metti(tronco("grosso", fot), T((0, 0, -giu)))
    metti(freccia("grosso", 0, 1), T((0, 0, -giu)))
    cima = 2 * RAGGI["grosso"] - giu
    k = .89
    b = persona("berengario", "passo_a")
    b.unisci(bottoni("passo_a", 2))
    qui(b, -1.27, 0, cima, k, rz=6)
    qui(persona("orsa", "mulinello"), 1.05, 0, cima, k, rz=-4)
    # trattini di movimento attorno alle braccia dell'orsa
    tr = Costruttore()
    for x, z, r, a0, a1 in ((1.90, 1.12, .24, 40, 140), (1.90, 1.12, .34, 56, 124), (.30, 1.52, .22, 90, 190), (.30, 1.52, .32, 106, 174)):
        Tu(tr, [(x + r * math.cos(rad(a)), -.55, z + r * math.sin(rad(a))) for a in range(a0, a1 + 1, 16)], [.012] + [.022] * ((a1 - a0) // 16 - 1) + [.010], "crema", 5, cont=False)
    metti(tr, I4)
    # schiuma lungo il tronco e schizzi dalla parte dove gira
    s = Costruttore()
    for i in range(15):
        x = -2.05 + .29 * i
        _goccia(s, x + rng.uniform(-.06, .06), -.62 - rng.uniform(0, .16), .10 + rng.uniform(0, .26), rng.uniform(.028, .055))
    for y0, w in ((-.52, .060), (.52, .045)):
        n = 30
        v = [(-2.4 + 4.8 * i / n, y0 + q * w * (1.0 + .5 * math.sin(i * 1.7)), .010) for q in (-1, 1) for i in range(n + 1)]
        s.aggiungi(v, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], mat("schiuma"), contorno=False)
    metti(s, I4)
    for i, (x, y, z, r) in enumerate(((-.42, -.95, .30, 30), (.42, -.72, .62, -40), (.10, -1.45, .02, 70))):
        qui(corteccia(i), x, y, z, 1.1, rz=r, rx=25 if z > .1 else 0)
    # il pontile col prossimo avversario, il giudice, la papera e la boa
    qui(barchetta("gong"), -1.10, 2.70, 0, .84, rz=4)
    p = Costruttore()
    for i in range(6):
        B(p, 1.70, 2.32 + .22 * i, .20, 1.15, .20, .07, ("legno", "anello")[i % 2], .012)
    for x in (1.20, 2.18):
        Tu(p, [(x, 2.26, -.3), (x, 2.26, .36)], .06, "corteccia", 7)
    metti(p, I4)
    qui(persona("castoro", "saluta"), 1.44, 2.62, .235, .66, rz=-6)
    qui(cartello("castoro"), 2.01, 2.95, .235, .58, rz=-8)
    qui(papera("curiosa"), -1.15, -1.75, 0, 1.15, rz=150)
    qui(cerchi(1), -1.15, -1.75, 0, .62)
    qui(boa("tonda"), 1.50, -2.35, -.05, 1.0, rz=20)
    qui(cerchi(1), 1.50, -2.35, 0, .62)
    luce("sole", 2.7, "#FFE2AE", direzione=(0.62, 0.62, -0.95), ang=3)
    luce("riempimento", 0.55, "#DCE8EE", direzione=(-0.6, 0.9, -0.5), ang=30)
    d = 40.0
    m = Vector((0, 1.40, 0))
    camera(sc, m + Vector((0, -d * math.cos(rad(ALZO)), d * math.sin(rad(ALZO)))), m, orto=ALTO)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def cataloghi():
    """Nome del file -> funzione che dà i pezzi {nome oggetto: Costruttore} (tutti con la stessa origine)."""
    out = {}
    for n in NOMI:
        for p in POSE_DI[n]:
            out["%s-%s" % (n, p.replace("_", "-"))] = lambda n=n, p=p: {n: persona(n, p), **({"bottoni": bottoni(p)} if n == "berengario" else {})}
    for m in MUTANDONI[1:]:
        out["berengario-mutandoni-" + m] = lambda m=m: {"berengario": persona("berengario", "passo_a", mutandoni=m), "bottoni": bottoni("passo_a")}
    out["tronco"] = lambda: {"tronco": tronco("grosso"), "freccia": freccia("grosso")}
    out["tronco-sottile"] = lambda: {"tronco": tronco("sottile"), "freccia": freccia("sottile")}
    out["macchia-ghiaccio"] = lambda: {"ghiaccio": macchia_ghiaccio()}
    for i in range(3):
        out["spruzzo-%d" % (i + 1)] = lambda i=i: {"spruzzo": spruzzo(i)}
        out["corteccia-%d" % (i + 1)] = lambda i=i: {"corteccia": corteccia(i)}
    out["cerchi"] = lambda: {"cerchi": cerchi(2)}
    for p in POSE_PAPERA:
        out["papera-" + p] = lambda p=p: {"papera": papera(p)}
    for t in ("tonda", "alta"):
        out["boa-" + t] = lambda t=t: {"boa": boa(t)}
    for n in AVVERSARI:
        out["cartello-" + n] = lambda n=n: {"cartello": cartello(n)}
    out["medaglia"] = lambda: {"medaglia": medaglia()}
    for p in POSE_BARCHETTA:
        out["barchetta-" + p] = lambda p=p: {"barchetta": barchetta(p)}
    for n in RIVE:
        out["riva-" + n] = lambda n=n: riva(n)
    for p in POSE_PUBBLICO:
        out["pubblico-" + p.replace("_", "-")] = lambda p=p: {"pubblico": pubblico(p)}
    return out


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        pulisci_oggetti()
        for n, c in f().items():
            oggetto(pronto(c).mesh(n, per_glb=True), nome=n)
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True, export_yup=True,
                                  export_animations=False, export_materials="EXPORT")
        rep[nome] = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
    print("TRIANGOLI:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    global USCITA, PROVA, CAMPIONI, THREAD
    a = sys.argv[1:]

    def valore(nome, base=None):
        return a[a.index(nome) + 1] if nome in a else base
    PROVA = "--prova" in a
    CAMPIONI = 16 if PROVA else 48
    THREAD = int(valore("--thread", 2 if PROVA else 0))
    USCITA = valore("--uscita", QUI)
    solo = valore("--solo")
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if solo in (None, "modelli"):
        render_modelli()
    if solo in (None, "scena"):
        render_scena()
    if solo == "glb" or (solo is None and not PROVA):
        esporta_tutto()


if __name__ == "__main__":
    main()
