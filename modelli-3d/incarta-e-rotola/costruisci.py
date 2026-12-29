"""
Incarta e Rotola - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Assi: +X è la destra dello schermo, +Z l'alto, +Y si allontana; i personaggi guardano verso -Y.
Una casella del bancone ha lato 1. Origine alla base, al centro (il rocchetto ha l'origine sotto il mozzo).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto(...).mesh(nome)):
    carta(fantasia)            carta piana 1 x 1 stesa su z = 0 (fantasia = una di FANTASIE, oppure "cartone"):
                               vista a piombo è la trama per le facce del cubo disegnato dal canvas
    ritaglio(fantasia)         ritaglio dentellato con l'angolo arricciato
    pacco(facce, fiocco)       facce = dizionario su/giu/nord/sud/est/ovest -> fantasia (chi manca è cartone nudo)
    fiocco(stato)              "spento" | "acceso" | "annodato"         etichetta_oro()
    marmellata(1 | 2)          barattolo(tipo)     tappetino(verso)     trasportatore(0 | 1)     rocchetto(0..3)
    calogera(posa)             corriere(posa)      (faccia compresa)
    corpo(nome)  faccia(nome, "attesa" | "meraviglia")   clienti: stessa origine, si sovrappongono e basta
    SORPRESE[nome]()           mensola()           carrellino(pacchi)
    bancone(nome, nx, ny)      sfondo(nome)        cartellino(fantasia) è quello dell'anteprima

La scena usa una vista obliqua: ortografica dall'alto a INCLINA gradi, con le altezze spostate un po' di lato
(obliquo()), così le righe del bancone restano dritte e del cubo si vedono comunque tre facce.

Stile: grafica stampata, facce piatte, palette «Carta e cartone», contorno inchiostro sottile (Solidify a
normali invertite). Il viola marmellata sta solo nella macchia.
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

# Palette «Carta e cartone»
COL = {
    "kraft": "#C99A62", "kraft_chiaro": "#EBD3A9", "carta": "#FFFBF2", "cobalto": "#1F4FD8", "vermiglio": "#EF3E2D",
    "menta": "#3CCFA3", "rosa": "#FF8FB8", "oro": "#E9B320", "pino": "#1D6B4F", "inchiostro": "#1B1B2F",
    "marmellata": "#7A2E6B",
    # derivati
    "contorno": "#1B1B2F", "kraft_scuro": "#A0733F", "kraft_2": "#D6AB75", "kraft_3": "#E0C08F", "cobalto_scuro": "#173A9E",
    "vermiglio_scuro": "#B92C20", "vermiglio_spento": "#D9A28F", "nastro_spento": "#C48F7E", "menta_chiara": "#BDEBDC", "menta_media": "#93DCC5",
    "rosa_chiaro": "#FFC7DB", "rosa_scuro": "#E0608F", "oro_chiaro": "#F8D968", "oro_scuro": "#B98612", "foglia": "#8FD9A8",
    "marmellata_luce": "#A6508F", "bianco": "#FFFFFF", "grigio": "#C3C5CC", "grigio_scuro": "#8E919E", "metallo": "#B9C0CC",
    "azzurro": "#B4C6D8", "azzurro_scuro": "#8AA2BA", "azzurro_chiaro": "#D5E1EA", "rosato": "#DDA48F", "rosato_scuro": "#B97C68",
    "rosato_chiaro": "#EFC5B4", "ombra": "#A8788A", "ombra_2": "#96677B", "notte": "#C48FA0", "cielo": "#FFE7A8",
    # personaggi
    "pelle_calogera": "#F3C5A3", "pelle_bruna": "#9C6240", "pelle_oliva": "#D9A074", "pelle_chiara": "#F9D3B9", "pelle_rosata": "#F2B192",
    "pelle_scura": "#6E432F", "capelli_grigi": "#B9BCC8", "capelli_bruni": "#5B3527", "rame": "#C8602B", "guancia": "#F08A7A",
    "bocca": "#5C1F2B", "lingua": "#F07F86",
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
        for vi in usati:                       # niente aghi: nelle pieghe strette il guscio non si allontana troppo
            o = Vector(self.v[uso[vi % len(uso)]])
            d = Vector(vs[vi]) - o
            if d.length > spess * 2:
                vs[vi] = tuple(o + d.normalized() * spess * 2)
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




I4 = Matrix.Identity(4)
SPESS = 0.013          # spessore del contorno
FINITURE = {"oro": (0.45, 0.15), "metallo": (0.35, 0.35), "marmellata": (0.10, 0.0), "marmellata_luce": (0.15, 0.0), "carta": (0.8, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.75, 0.0))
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
    """Blocco smussato con il centro in (x, y, z)."""
    c.aggiungi(*blocco(sx, sy, sz, b), mat(col), M=M @ T((x, y, z)) @ R, contorno=cont)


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


# ---------------------------------------------------------------------------
# Carte: fantasie geometriche ritagliate sui triangoli di un foglio appena spiegazzato
# ---------------------------------------------------------------------------
def _cerchio(x, y, r, n=12):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _stella(x, y, r, gira=0.0):
    """Stella a cinque punte divisa in pezzi convessi: pentagono e cinque punte."""
    e = [(x + r * math.cos(rad(90 + gira + 72 * k)), y + r * math.sin(rad(90 + gira + 72 * k))) for k in range(5)]
    i = [(x + r * .46 * math.cos(rad(126 + gira + 72 * k)), y + r * .46 * math.sin(rad(126 + gira + 72 * k))) for k in range(5)]
    return [i] + [[e[k], i[k], i[k - 1]] for k in range(5)]


def _rigato():
    out = []
    for k in range(-4, 5):
        s, w = k * .30, .068
        out.append((("carta"), [(s - w - .8, -.8), (s + w - .8, -.8), (s + w + .8, .8), (s - w + .8, .8)]))
    return "cobalto", out


def _pallini():
    out = []
    for j in range(-2, 3):
        for i in range(-3, 4):
            out.append(("carta", _cerchio(i * .30 + (.15 if j % 2 else 0), j * .24, .082)))
    return "vermiglio", out


def _stelle():
    out = []
    for j in range(-1, 2):
        for i in range(-2, 3):
            out += [("carta", p) for p in _stella(i * .36 + (.18 if j % 2 else 0), j * .32, .155, 12 * (i + j))]
    return "menta", out


def _foglie():
    out = []
    for j in range(-1, 2):
        for i in range(-2, 3):
            x, y = i * .34 + (.17 if j % 2 else 0), j * .31
            a = rad(38 if (i + j) % 2 else -38)
            for s in (-1, 1):                                              # due mezze foglie con la nervatura in mezzo
                m = [(s * .012, -.15)] + [(s * (.012 + .078 * math.sin(math.pi * t / 6) ** .8), -.15 + .30 * t / 6) for t in range(1, 6)] + [(s * .012, .15)]
                p = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in m]
                out.append(("foglia", p if s > 0 else p[::-1]))
    return "pino", out


def _quadri():
    out, q = [], 1 / 6
    for i in range(6):
        for j in range(6):
            n = (i % 2) + (j % 2)
            if n:
                x, y = -.5 + i * q, -.5 + j * q
                out.append(("rosa_scuro" if n == 2 else "rosa", [(x, y), (x + q, y), (x + q, y + q), (x, y + q)]))
    return "carta", out


def _dorata():
    out = []
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, y = i * .30 + (.15 if j % 2 else 0), j * .19
            out.append(("carta" if j % 2 else "oro_scuro", [(x - .085, y), (x, y - .115), (x + .085, y), (x, y + .115)]))
    return "oro", out


FANTASIE = {"righe": _rigato, "pallini": _pallini, "stelle": _stelle, "foglie": _foglie, "quadri": _quadri, "oro": _dorata}
FACCE = {   # nome: (asse u, asse v, normale)
    "su": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "giu": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
    "sud": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "nord": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "est": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "ovest": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
}


def _area(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


def _taglia(poli, tri):
    """Parte del poligono convesso dentro un triangolo antiorario (Sutherland-Hodgman)."""
    p = poli if _area(poli) > 0 else poli[::-1]
    for i in range(3):
        (ax, ay), (bx, by) = tri[i], tri[(i + 1) % 3]
        d = [(bx - ax) * (y - ay) - (by - ay) * (x - ax) for x, y in p]
        q = []
        for k in range(len(p)):
            a, b, da, db = p[k - 1], p[k], d[k - 1], d[k]
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if db >= 0:
                q.append(b)
        p = q
        if len(p) < 3:
            return []
    return p if _area(p) > 2e-6 else []


def foglio(c, fantasia, punto, n=4, lato=.9, pieghe=.006, seme=1, M=I4, off=.004):
    """Foglio con la fantasia: griglia n x n di triangoli, ognuno piano; punto(u, v, h) lo porta nello spazio."""
    base, pezzi = FANTASIE[fantasia]()
    rnd = random.Random(seme)
    G = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = (i / n - .5) * lato, (j / n - .5) * lato
            dentro = 0 < i < n and 0 < j < n
            s = lato / n * .28 if dentro and pieghe else 0
            G.append((u + rnd.uniform(-s, s), v + rnd.uniform(-s, s), rnd.uniform(0, pieghe) if dentro else 0))
    pezzi = [(col, [(x * lato, y * lato) for x, y in p]) for col, p in pezzi]
    for j in range(n):
        for i in range(n):
            a, b, d, e = G[j * (n + 1) + i], G[j * (n + 1) + i + 1], G[(j + 1) * (n + 1) + i + 1], G[(j + 1) * (n + 1) + i]
            for tr in ((a, b, d), (a, d, e)):
                P = [Vector(punto(*q)) for q in tr]
                N = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
                c.aggiungi(P, [[0, 1, 2]], mat(base), M=M, contorno=False)
                t2 = [q[:2] for q in tr]
                ar = _area(t2)
                bb = [min(q[0] for q in t2), max(q[0] for q in t2), min(q[1] for q in t2), max(q[1] for q in t2)]
                for col, p in pezzi:
                    if max(q[0] for q in p) < bb[0] or min(q[0] for q in p) > bb[1] or max(q[1] for q in p) < bb[2] or min(q[1] for q in p) > bb[3]:
                        continue
                    r = _taglia(p, t2)
                    if r:
                        V = []
                        for q in r:
                            w0, w1 = _area([q, t2[1], t2[2]]) / ar, _area([t2[0], q, t2[2]]) / ar
                            V.append(P[0] * w0 + P[1] * w1 + P[2] * (1 - w0 - w1) + N * off)
                        c.aggiungi(V, [list(range(len(V)))], mat(col), M=M, contorno=False)
    return c


def _cartone_nudo(c, punto, lato=.96, M=I4):
    """Faccia di cartone: fessura fra le due falde, linguette alle estremità e righine del cartone ondulato."""
    def q(u0, u1, v0, v1, h, col):
        c.aggiungi([punto(u0, v0, h), punto(u1, v0, h), punto(u1, v1, h), punto(u0, v1, h)], [[0, 1, 2, 3]], mat(col), M=M, contorno=False)
    L = lato / 2
    for k in range(8):                                                     # onde del cartone
        v = -L * .84 + L * 1.68 * k / 7
        if abs(v) > .08:
            q(-L * .84, L * .84, v - .010, v + .010, .003, "kraft_2")
    q(-L * .95, L * .95, -.014, .014, .005, "kraft_scuro")
    for s in (-1, 1):                                                      # linguette che chiudono le falde
        a, b = s * L * .93, s * L * .48
        p = [(a, -.15), (b, -.10), (b, .10), (a, .15)]
        p = p if s < 0 else p[::-1]
        c.aggiungi([punto(u, v, .012) for u, v in p] + [punto(u, v, 0) for u, v in p], [[0, 1, 2, 3]] + [[i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4] for i in range(4)],
                   mat("kraft_3"), M=M, contorno=False)
        q(min(a, b) * 1 + (.05 if s > 0 else .03), max(a, b) - (.03 if s > 0 else .05), -.008, .008, .015, "kraft_scuro")


def carta(fantasia, lato=1.0):
    """Faccia piana 1 x 1 stesa su z = 0: vista a piombo è la trama per il canvas."""
    c = Costruttore()
    if fantasia == "cartone":
        L = lato / 2
        c.aggiungi([(-L, -L, 0), (L, -L, 0), (L, L, 0), (-L, L, 0)], [[0, 1, 2, 3]], mat("kraft"), contorno=False)
        return _cartone_nudo(c, lambda u, v, h=0: (u, v, h), lato) or c
    return foglio(c, fantasia, lambda u, v, h: (u, v, h), 5, lato, .035, 7)


def ritaglio(fantasia, lato=.86):
    """Ritaglio steso sulla casella: foglio bianco spesso e dentellato, fantasia sopra, angolo davanti a destra arricciato."""
    c = Costruttore()
    n, sp, t, r = 12, .035, .34, .115

    def su_foglio(u, v, h):
        d = (u - v) / math.sqrt(2)
        k = (u + v) / math.sqrt(2)
        e, N = Vector((1, -1, 0)) / math.sqrt(2), Vector((1, 1, 0)) / math.sqrt(2)
        if d <= t:
            return N * k + e * d + Vector((0, 0, h))
        a = (d - t) / r
        return N * k + e * (t + r * math.sin(a)) + Vector((0, 0, r * (1 - math.cos(a)))) + (Vector((0, 0, math.cos(a))) - e * math.sin(a)) * h
    v, f, w = [], [], n + 1
    for h in (0, sp):
        for j in range(w):
            for i in range(w):
                x, y = (i / n - .5) * lato, (j / n - .5) * lato
                if (i in (0, n) and j % 2) or (j in (0, n) and i % 2):     # dentelli delle forbici a zig-zag
                    x, y = x * (.94 if i in (0, n) else 1), y * (.94 if j in (0, n) else 1)
                v.append(su_foglio(x, y, h))
    o = w * w
    for j in range(n):
        for i in range(n):
            a, b, d, e = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
            f += [[o + a, o + b, o + d], [o + a, o + d, o + e], [a, d, b], [a, e, d]]
    bordo = [i for i in range(n)] + [j * w + n for j in range(n)] + [n * w + n - i for i in range(n)] + [(n - j) * w for j in range(n)]
    for k, a in enumerate(bordo):
        b = bordo[(k + 1) % len(bordo)]
        f.append([a, b, b + o, a + o])
    c.aggiungi(v, f, mat("carta"))
    foglio(c, fantasia, lambda x, y, h: su_foglio(x, y, sp + .009 + h), n, lato * .87, 0, 1, off=.005)
    return c


# ---------------------------------------------------------------------------
# Scatola, fiocco, cartellini
# ---------------------------------------------------------------------------
LATO = .96             # la scatola sta comoda nella casella da 1


def pacco(facce=None, con_fiocco=False):
    """Scatola cubica; facce = {"su": "stelle", ...}. Le facce che mancano sono di cartone nudo."""
    c = Costruttore()
    facce = facce or {}
    c.aggiungi(*blocco(LATO, LATO, LATO, .045), mat("kraft"), M=T((0, 0, LATO / 2)))
    for k, (n, (u, v, w)) in enumerate(FACCE.items()):
        u, v, w = Vector(u), Vector(v), Vector(w)

        def punto(a, b, h=0, u=u, v=v, w=w):
            return Vector((0, 0, LATO / 2)) + u * a + v * b + w * (LATO / 2 + h)
        if facce.get(n):
            foglio(c, facce[n], lambda a, b, h, p=punto: p(a, b, h + .008), 4, LATO * .925, .012, k + 3)
        else:
            _cartone_nudo(c, lambda a, b, h=0, p=punto: p(a, b, h + .002), LATO * .88)
    if con_fiocco:
        c.unisci(fiocco("annodato"))
    return c


def fettuccia(c, pti, larghi, lato, col, sp=.022, cont=True, M=I4, chiudi=True):
    """Striscia di nastro lungo pti: larghi = larghezza in ogni punto, lato = direzione della larghezza."""
    P = [Vector(p) for p in pti]
    n = len(P)
    if not hasattr(larghi, "__len__"):
        larghi = [larghi] * n
    v, f = [], []
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        L = Vector(lato)
        L = (L - t * L.dot(t)).normalized()
        N = t.cross(L)
        for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
            v.append(P[i] + L * a * larghi[i] + N * b * sp)
    for i in range(n - 1):
        for k in range(4):
            f.append([i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k])
    f += [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]
    c.aggiungi(v, f, mat(col), M=M, contorno=cont)


def _nodo(c, col, col2, M=I4):
    """Fiocco largo 1: due asole gonfie, due code e il nodo."""
    for s in (-1, 1):
        asola = [(0, 0, .13), (s * .14, 0, .25), (s * .30, 0, .31), (s * .43, 0, .28), (s * .49, 0, .20), (s * .44, 0, .12), (s * .28, 0, .075), (0, 0, .085)]
        fettuccia(c, asola, [.12, .22, .32, .37, .37, .34, .24, .12], (0, 1, 0), col, .026, M=M)
        coda = [(0, -.02, .10), (s * .13, -.16, .075), (s * .25, -.30, .045), (s * .33, -.43, .03)]
        fettuccia(c, coda, [.10, .15, .18, .20], (.75, s * .66, 0), col2, .022, M=M)
    B(c, 0, 0, .14, .17, .19, .16, col2, .045, M=M)


def fiocco(stato="acceso"):
    """La casella d'arrivo: spento (stinto), acceso (vermiglio con i raggi d'oro), annodato (da mettere sulla scatola)."""
    c = Costruttore()
    if stato == "annodato":
        h = LATO + .022
        for lato, d in (((0, 1, 0), (1, 0, 0)), ((1, 0, 0), (0, 1, 0))):
            d = Vector(d)
            q = LATO / 2 + .022
            z = Vector((0, 0, 1))
            sm = .035
            fettuccia(c, [d * -q + z * .01, d * -q + z * (h - sm), d * -(q - sm) + z * h, d * (q - sm) + z * h, d * q + z * (h - sm), d * q + z * .01], .15, lato, "vermiglio", .018)
        _nodo(c, "vermiglio", "vermiglio_scuro", T((0, 0, h - .02)))
        return c
    acceso = stato == "acceso"
    D3 = Matrix.Identity(4)
    c.aggiungi(*tornio([(0, .44), (.018, .44), (.018, 0)], 24), mat("oro" if acceso else "kraft_2"), M=D3, contorno=acceso)
    c.aggiungi(*tornio([(.016, .385), (.028, .385), (.028, 0)], 24), mat("carta" if acceso else "kraft_3"), contorno=False)
    if acceso:
        for k in range(12):                                                # raggi piatti attorno al disco
            c.aggiungi([(-.045, .455, .01), (.045, .455, .01), (0, .54, .01), (-.045, .455, .03), (.045, .455, .03), (0, .54, .03)],
                       [[3, 4, 5], [2, 1, 0], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], materiale("raggio", "oro_chiaro", .6, emis=.35), M=Rz(30 * k), contorno=False)
    _nodo(c, "vermiglio" if acceso else "vermiglio_spento", "vermiglio_scuro" if acceso else "nastro_spento", T((0, .06, .02)) @ (I4 if acceso else Sc(.86, .86, .62)))
    return c


def etichetta_oro():
    """Cartellino del livello difficile: la carta d'oro deve stare in su (quadretto d'oro e freccia)."""
    c = Costruttore()
    B(c, 0, 0, .34, .50, .04, .68, "carta", .03)
    foglio(c, "oro", lambda u, v, h: (u, -.028 - h, v + .23), 2, .34, 0, 1)
    c.aggiungi(*prisma([(-.05, .44), (.05, .44), (.05, .52), (.12, .52), (0, .63), (-.12, .52), (-.05, .52)], .02), mat("vermiglio"), M=T((0, -.026, 0)), contorno=False)
    return c


def cartellino(fantasia=None, k=.36):
    """Cartellino dell'anteprima, steso in un angolo della casella: mostra la faccia che si appoggerà lì."""
    c = Costruttore()
    B(c, 0, 0, .03, k, k, .06, "carta", .02)
    M = T((0, 0, .064))
    if fantasia:
        foglio(c, fantasia, lambda u, v, h: (u, v, h), 1, k * .80, 0, 1, M=M)
    else:
        q = k * .40
        c.aggiungi([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [[0, 1, 2, 3]], mat("kraft"), M=M, contorno=False)
        _cartone_nudo(c, lambda u, v, h=0: (u * k * .84, v * k * .84, h * .4 + .002), .96, M=M)
    return c


# ---------------------------------------------------------------------------
# Ostacoli del bancone
# ---------------------------------------------------------------------------
def marmellata(forma=1):
    """Macchia viola lucida larga una casella, con il cucchiaino."""
    c = Costruttore()
    rnd = random.Random(forma * 7)
    n = 26
    if forma == 1:
        raggi = [.40 + .055 * math.sin(3 * a + 1) + .035 * math.sin(5 * a) for a in (2 * math.pi * k / n for k in range(n))]
        gocce = [(-.41, .37, .06), (.42, -.33, .055), (-.40, -.36, .045)]
    else:
        raggi = [.375 + .085 * math.cos(2 * a + .6) + .045 * math.sin(4 * a + 2) for a in (2 * math.pi * k / n for k in range(n))]
        gocce = [(-.38, .34, .07), (.41, -.38, .05), (.18, -.43, .04)]
    v, f = [], []
    for z, k in ((0, .985), (.035, 1.0), (.07, .93), (.085, .72), (.075, .35)):
        for i, q in enumerate(raggi):
            a = 2 * math.pi * i / n
            v.append((q * k * math.cos(a), q * k * math.sin(a), z))
    for j in range(4):
        f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    f += [list(range(4 * n, 5 * n)), list(reversed(range(n)))]
    c.aggiungi(v, f, mat("marmellata"))
    for x, y, q in gocce:
        c.aggiungi(*tornio([(0, q), (.03, q), (.05, q * .6), (.055, 0)], 10), mat("marmellata"), M=T((x, y, 0)))
    for _ in range(4):                                                     # pezzettini di frutta
        a, q = rnd.uniform(0, 6.28), rnd.uniform(.05, .24)
        E(c, q * math.cos(a) - .05, q * math.sin(a), .078, .05, .042, .028, "marmellata_luce", seg=7, an=5, cont=False)
    # riflesso stampato, a virgola
    c.aggiungi(*tubo([(raggi[8 + k] * .70 * math.cos(2 * math.pi * (8 + k) / n), raggi[8 + k] * .70 * math.sin(2 * math.pi * (8 + k) / n), .082) for k in range(5)],
                     [.008, .020, .024, .020, .008], 6), mat("rosa_chiaro"), contorno=False)
    # cucchiaino: coppa affondata e manico che sporge
    S = T((.03, -.05, .10)) @ Rz(38 if forma == 1 else 128)
    c.aggiungi(*tornio([(-.030, 0), (-.022, .07), (.012, .105), (.022, .108), (.008, .08), (-.004, 0)], 12), mat("metallo"), M=S @ Sc(1.3, .95, 1))
    fettuccia(c, [(.12, 0, .018), (.22, 0, .055), (.36, 0, .085), (.47, 0, .09)], [.045, .04, .055, .085], (0, 1, 0), "metallo", .024, M=S)
    return c


def barattolo(tipo="colla"):
    """Barattolo che occupa una casella, alto al massimo 0,9."""
    c = Costruttore()
    if tipo == "colla":
        c.aggiungi(*tornio([(0, .33), (.03, .36), (.42, .36), (.48, .30), (.50, .30)], 16), mat("carta"))
        c.aggiungi(*tornio([(.49, .325), (.57, .325), (.57, .27), (.53, .25), (.53, 0)], 16), mat("vermiglio"))
        c.aggiungi(*tornio([(.535, .265), (.548, .18), (.55, 0)], 16), mat("bianco"), contorno=False)
        c.aggiungi(*tornio([(.09, .366), (.34, .366)], 16), mat("cobalto"), contorno=False)
        for k in range(16):                                                # goccia bianca sull'etichetta, tutt'attorno
            if k % 4 == 3:
                a = rad(22.5 * (k + 1))
                c.aggiungi(*prisma([(0, .11), (-.05, .02), (-.045, -.04), (0, -.07), (.045, -.04), (.05, .02)], .02), mat("carta"), M=Rz(math.degrees(a)) @ T((0, -.366, .21)), contorno=False)
        Tu(c, [(.10, 0, .52), (.16, .02, .66), (.21, .03, .80)], [.035, .030, .026], "oro", 7)
        E(c, .213, .031, .815, .030, .030, .03, "vermiglio", seg=7, an=5)
        for x, y, l in ((-.27, -.19, .16), (-.16, -.29, .24)):             # colature
            Tu(c, [(x, y, .57), (x * 1.09, y * 1.09, .50), (x * 1.10, y * 1.10, .50 - l)], [.03, .032, .036], "bianco", 6, cont=False)
    elif tipo == "matite":
        c.aggiungi(*tornio([(0, .30), (.02, .32), (.44, .35), (.47, .37), (.50, .37), (.50, .32), (.30, .30), (.30, 0)], 14), mat("menta"))
        c.aggiungi(*tornio([(.12, .331), (.20, .338)], 14), mat("carta"), contorno=False)
        c.aggiungi(*tornio([(.26, .343), (.34, .350)], 14), mat("carta"), contorno=False)
        for x, y, col, gx, gy, h in ((-.17, -.06, "vermiglio", -11, 5, .80), (.02, -.14, "oro", 2, 9, .74), (.18, .0, "cobalto", 12, 1, .82), (-.04, .14, "rosa", -4, -9, .84), (.13, .17, "pino", 9, -8, .76)):
            P = T((x, y, .30)) @ Ry(gx) @ Rx(gy)
            c.aggiungi(*cilindro(6, .058, .058, h - .40), mat(col), M=P @ T((0, 0, (h - .40) / 2)))
            c.aggiungi(*cilindro(6, .058, .018, .09), mat("kraft_chiaro"), M=P @ T((0, 0, h - .355)))
            c.aggiungi(*cilindro(6, .024, .004, .035), mat(col), M=P @ T((0, 0, h - .30)), contorno=False)
    elif tipo == "spago":
        c.aggiungi(*tornio([(0, .36), (.07, .38), (.10, .36), (.10, 0)], 16), mat("pino"))
        prof = [(.09, .20)]
        for k in range(8):                                                 # spire dello spago
            z = .11 + .066 * k
            q = .31 - .012 * abs(k - 3)
            prof += [(z, q), (z + .033, q + .022)]
        prof += [(.64, .26), (.66, .12)]
        c.aggiungi(*tornio(prof, 14), mat("oro"))
        for a in (0, 1, 2, 3):                                             # giri in diagonale
            pt = [(.345 * math.cos(rad(a * 90 + t * 60)), .345 * math.sin(rad(a * 90 + t * 60)), .16 + .42 * t) for t in (0, .2, .4, .6, .8, 1)]
            Tu(c, pt, .018, "oro_scuro", 5, cont=False)
        c.aggiungi(*tornio([(.64, .13), (.74, .13), (.74, .06), (.70, 0)], 12), mat("kraft_2"))
        Tu(c, [(.20, -.27, .50), (.30, -.33, .30), (.34, -.36, .10), (.28, -.42, .025), (.12, -.44, .025), (.02, -.41, .025)], .018, "oro", 5)
    else:                                                                  # forbici in un bicchiere
        c.aggiungi(*tornio([(0, .28), (.02, .30), (.40, .34), (.43, .36), (.46, .36), (.46, .31), (.28, .28), (.28, 0)], 14), mat("rosa"))
        for k in range(7):                                                 # quadrotti bianchi
            c.aggiungi(*prisma([(-.06, 0), (0, -.08), (.06, 0), (0, .08)], .015), mat("carta"), M=Rz(360 / 7 * k) @ T((0, -.318, .22)) @ Rx(-5), contorno=False)
        for s in (-1, 1):
            P = T((0, s * .012, .30)) @ Ry(s * 13)
            B(c, 0, 0, .08, .075, .022, .34, "metallo", .008, M=P)
            c.aggiungi(*toro(.125, .042, 14, 6), mat("vermiglio"), M=P @ T((s * .055, 0, .375)) @ Sc(.92, .9, 1.12))
        D(c, 0, -.02, .45, .032, .03, "oro", 8)
    return c


def tappetino(verso=1):
    """Tappetino girevole: disco basso con la freccia di un quarto di giro (verso = 1 antiorario, -1 orario)."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, .40), (.03, .42), (.03, 0)], 24), mat("inchiostro"))
    c.aggiungi(*tornio([(.03, .455), (.075, .465), (.09, .45), (.09, 0)], 28), mat("menta"))
    c.aggiungi(*tornio([(.085, .405), (.096, .405), (.096, 0)], 28), mat("carta"), contorno=False)
    c.aggiungi(*tornio([(.09, .10), (.108, .10), (.108, 0)], 16), mat("menta"), contorno=False)
    for g in (0, 180):
        a = [rad(g + verso * t) for t in range(-55, 36, 10)]
        r1, r2 = .20, .31
        v = [(r1 * math.cos(q), r1 * math.sin(q), .105) for q in a] + [(r2 * math.cos(q), r2 * math.sin(q), .105) for q in a]
        n = len(a)
        f = [[i, i + n, i + 1 + n, i + 1][::verso] for i in range(n - 1)]
        c.aggiungi(v, f, mat("cobalto"), contorno=False)
        q0, q1 = a[-1], a[-1] + verso * rad(34)
        tri = [(.135 * math.cos(q0), .135 * math.sin(q0), .106), (.375 * math.cos(q0), .375 * math.sin(q0), .106), (.265 * math.cos(q1), .265 * math.sin(q1), .106)]
        c.aggiungi(tri, [[0, 1, 2][::verso]], mat("cobalto"), contorno=False)
    return c


def trasportatore(fotogramma=0):
    """Nastro che porta avanti di una casella verso +Y; due fotogrammi: le frecce avanzano di mezzo passo."""
    c = Costruttore()
    for s in (-1, 1):
        B(c, s * .435, 0, .07, .09, .96, .14, "cobalto", .02)
        for y in (-.36, -.12, .12, .36):
            c.aggiungi(*tornio([(0, .022), (.012, .022), (.012, 0)], 8), mat("oro"), M=T((s * .435, y, .139)), contorno=False)
    Tu(c, [(-.39, -.43, .06), (.39, -.43, .06)], .055, "grigio_scuro", 10)
    Tu(c, [(-.39, .43, .06), (.39, .43, .06)], .055, "grigio_scuro", 10)
    B(c, 0, 0, .075, .76, .92, .09, "inchiostro", .03, cont=False)
    passo = .30
    for k in range(-2, 4):
        y0 = k * passo - .15 + fotogramma * passo / 2
        poli = [(-.24, y0 - .10), (0, y0 + .05), (.24, y0 - .10), (.24, y0 + .0), (0, y0 + .15), (-.24, y0)]
        for q in (poli[:2] + poli[4:], poli[1:5]):                         # due ali convesse
            t1 = _taglia(q, [(-2, -.42), (2, -.42), (0, 9)])
            t1 = t1 and _taglia(t1, [(-9, .42), (0, -9), (9, .42)])
            if t1:
                c.aggiungi([(x, y, .124) for x, y in t1], [list(range(len(t1)))], mat("oro_chiaro"), contorno=False)
    return c


ROCCHETTI = [.47, .38, .28, 0]


def rocchetto(stato=0):
    """Rocchetto di nastro visto di fronte, per il contatore: 0 pieno, 1, 2, 3 vuoto. Origine sotto il mozzo."""
    c = Costruttore()
    M = T((0, 0, .56))
    D(c, 0, .16, .56, .55, .05, "carta", 28)
    for k in range(8):                                                     # tacche sul bordo della flangia
        a = rad(45 * k + 22.5)
        D(c, .505 * math.sin(a), .112, .56 + .505 * math.cos(a), .022, .008, "cobalto", 8, cont=False)
    r = ROCCHETTI[stato]
    if r:
        D(c, 0, .11, .56, r, .22, "vermiglio", 28, r2=r * .985)
        for k in range(1, 6):                                              # giri del nastro
            q = .19 + .055 * k
            if q < r - .02:
                c.aggiungi(*toro(q, .008, 28, 4), mat("vermiglio_scuro"), M=T((0, -.112, .56)), contorno=False)
        # capo libero
        q = r * .99
        fettuccia(c, [(q, 0, .56), (q + .005, 0, .40), (q + .012, 0, .25), (q + .035, 0, .13), (q + .09, 0, .05), (q + .17, 0, .025), (q + .25, 0, .045), (q + .30, 0, .10)], .20, (0, 1, 0), "vermiglio", .030)
    D(c, 0, .11, .56, .175, .245, "kraft", 18)
    D(c, 0, -.137, .56, .115, .006, "kraft_scuro", 16, cont=False)
    if not r:                                                              # ultimo pezzetto di colla secca e l'etichetta storta
        D(c, 0, .108, .56, .27, .006, "kraft_2", 20, cont=False)
        fettuccia(c, [(.17, -.02, .60), (.24, -.02, .52), (.21, -.02, .43), (.28, -.02, .36)], .16, (0, 1, 0), "vermiglio", .02)
    return c


# ---------------------------------------------------------------------------
# Persone a mezzo busto (origine alla base del busto, alte circa 1,3-1,7)
# ---------------------------------------------------------------------------
CLIENTI = ["marinaio", "sposa", "bambino", "professore", "cuoco", "signora"]
ESPRESSIONI = ["attesa", "meraviglia"]
POSE_CALOGERA = ["guarda", "indica", "esulta", "mani_nei_capelli"]
POSE_CORRIERE = ["aspetta", "suona", "parte"]

# H: ellissoide della testa; ex, ez, er: occhi; bz, bl: bocca; gz, gx: guance; naso: quota, sporgenza, raggio
VOLTI = {
    "calogera": dict(H=("sfera", 0, 0, 1.12, .235, .23, .32), ex=.098, ez=1.16, er=.060, bz=.955, bl=.075, gz=1.03, gx=.145, naso=(1.08, .11, .036), pelle="pelle_calogera", ciglio="capelli_grigi"),
    "corriere": dict(H=("sfera", 0, 0, .92, .27, .26, .29), ex=.112, ez=.96, er=.062, bz=.765, bl=.085, gz=.84, gx=.175, naso=(.885, .05, .05), pelle="pelle_bruna", ciglio="inchiostro"),
    "marinaio": dict(H=("sfera", 0, 0, .92, .29, .27, .29), ex=.112, ez=.965, er=.062, bz=.755, bl=.080, gz=.87, gx=.19, naso=(.885, .06, .058), pelle="pelle_rosata", ciglio="rame"),
    "sposa": dict(H=("sfera", 0, 0, .92, .265, .255, .29), ex=.108, ez=.94, er=.068, bz=.775, bl=.070, gz=.845, gx=.175, naso=(.865, .035, .034), pelle="pelle_oliva", ciglio="capelli_bruni", ciglia=True),
    "bambino": dict(H=("sfera", 0, 0, .80, .31, .28, .28), ex=.118, ez=.81, er=.070, bz=.645, bl=.075, gz=.71, gx=.20, naso=(.735, .035, .034), pelle="pelle_chiara", ciglio="rame"),
    "professore": dict(H=("sfera", 0, 0, .96, .26, .26, .35), ex=.105, ez=.96, er=.060, bz=.755, bl=.075, gz=.85, gx=.165, naso=(.88, .065, .05), pelle="pelle_scura", ciglio="bianco"),
    "cuoco": dict(H=("sfera", 0, 0, .90, .34, .30, .30), ex=.120, ez=.945, er=.060, bz=.735, bl=.085, gz=.84, gx=.225, naso=(.87, .07, .062), pelle="pelle_chiara", ciglio="inchiostro"),
    "signora": dict(H=("sfera", 0, 0, .92, .27, .26, .29), ex=.108, ez=.95, er=.060, bz=.775, bl=.070, gz=.845, gx=.18, naso=(.87, .055, .036), pelle="pelle_rosata", ciglio="inchiostro", ciglia=True),
}


def volto(c, nome, espr):
    """Solo i lineamenti. attesa: palpebra a mezz'asta e sguardo di lato; meraviglia: occhi tondi e bocca aperta;
    in più per chi lavora in bottega: giu (guarda in basso), felice (occhi chiusi), panico, grido."""
    V = VOLTI[nome]
    H, ex, ez, er, bz, bl = V["H"], V["ex"], V["ez"], V["er"], V["bz"], V["bl"]
    aperti = espr in ("meraviglia", "panico")
    k = 1.22 if aperti else 1.0
    for s in (-1, 1):
        x = s * ex
        if espr == "felice":
            tratto(c, H, arco(x, ez - .02, er * .9, er * .85, 20, 160, 7), .013, h=.014)
        else:
            decal(c, H, ellisse(er * k, er * 1.12 * k, 14), x, ez, "bianco", h=.010)
            tratto(c, H, ellisse(er * k, er * 1.12 * k, 13, x=x, z=ez), .006, h=.010, lati=3)
            dx, dz = {"attesa": (.42, -.18), "giu": (.15, -.50), "panico": (0, 0), "grido": (.2, 0)}.get(espr, (0, .05))
            q = er * {"panico": .36, "meraviglia": .56}.get(espr, .52)
            decal(c, H, ellisse(q, q * 1.1, 10), x + dx * er, ez + dz * er, "inchiostro", h=.018, anelli=(1.0,))
            if espr != "panico":
                decal(c, H, ellisse(q * .32, q * .32, 7), x + dx * er + q * .3, ez + dz * er + q * .4, "bianco", h=.022, anelli=(1.0,))
            if espr in ("attesa", "giu"):                                  # palpebra
                a0, zl = (32, .62) if espr == "attesa" else (20, .42)
                p = ellisse(er * 1.06, er * 1.20, 9, a0, 180 - a0)
                decal(c, H, p, x, ez, V["pelle"], h=.021)
                tratto(c, H, [(x - er * .94, ez + er * zl), (x, ez + er * (zl - .03)), (x + er * .94, ez + er * zl)], .009, h=.024)
        if V.get("ciglia") and espr != "felice":
            for a in (20, 48):
                a = rad(a)
                p = [(x + s * er * k * q * math.cos(a), ez + er * 1.12 * k * q * math.sin(a)) for q in (1.0, 1.38)]
                tratto(c, H, p, .009, h=.012, lati=4)
        # sopracciglia
        su = {"meraviglia": .085, "panico": .080, "felice": .06, "grido": .06}.get(espr, .038)
        z0 = ez + er * 1.15 + su
        i, m, e = {"attesa": (.0, .010, .0), "panico": (.035, .012, -.03), "giu": (.0, .014, .0)}.get(espr, (-.005, .022, -.008))
        if espr == "attesa" and s > 0:
            i, m, e = .02, .045, .02
        w = er * 1.05
        tratto(c, H, [(x - s * w, z0 + i), (x, z0 + m), (x + s * w, z0 + e)], .017 if V["ciglio"] in ("inchiostro", "rame", "bianco") else .013, V["ciglio"], h=.014)
        decal(c, H, ellisse(.045, .032, 10), s * V["gx"], V["gz"], "guancia" if V["pelle"] not in ("pelle_bruna", "pelle_scura") else "vermiglio_scuro", h=.007, anelli=(1.0,))
    if espr in ("attesa", "giu"):
        q = [(-bl * .62, bz), (-bl * .1, bz - .008), (bl * .62, bz + .012)] if espr == "attesa" else arco(0, bz + .03, bl * .7, .04, 200, 340, 7)
        tratto(c, H, q, .012, h=.014)
        return
    if espr == "panico":                                                   # bocca a onda
        p = [(-bl, -.035), (-bl * .5, -.050), (0, -.035), (bl * .5, -.050), (bl, -.035), (bl * .95, .03), (bl * .45, .045), (0, .03), (-bl * .45, .045), (-bl * .95, .03)]
        decal(c, H, p, 0, bz, "bocca", h=.012)
        decal(c, H, [(-bl * .8, .012), (bl * .8, .012), (bl * .78, .030), (0, .022), (-bl * .78, .030)], 0, bz, "bianco", h=.018, anelli=(1.0,))
        return
    a = 1.0 if espr in ("meraviglia", "grido") else .8                     # sorriso spalancato
    p = [(bl * math.cos(rad(t)), .035 + .105 * a * math.sin(rad(t))) for t in range(180, 361, 18)]
    decal(c, H, p, 0, bz, "bocca", h=.012)
    decal(c, H, [(bl * .5 * math.cos(rad(t)), -.045 * a + .025 * math.sin(rad(t))) for t in range(0, 360, 36)], 0, bz, "lingua", h=.017, anelli=(1.0,))
    decal(c, H, [(-bl * .82, .032), (-bl * .70, .008), (bl * .70, .008), (bl * .82, .032)], 0, bz, "bianco", h=.018, anelli=(1.0,))


def _busto(c, col, w=1.0, fasce=None, M=I4):
    """Spalle e petto; fasce = colore alternato per la maglia a righe."""
    P = [(0, .315), (.07, .318), (.14, .322), (.21, .33), (.28, .34), (.35, .345), (.42, .32), (.49, .235), (.535, .14), (.55, .10)]
    S = M @ Sc(w, .68 * min(w, 1.15), 1)
    c.aggiungi(*tornio(P, 12), mat(col), M=S)
    if fasce:
        for z0 in (.05, .17, .29, .41):
            c.aggiungi(*tornio([(z, _raggio(P, z) + .006) for z in (z0, z0 + .06)], 12), mat(fasce), M=S, contorno=False)


def _raggio(P, z):
    for (a, ra), (b, rb) in zip(P, P[1:]):
        if a <= z <= b:
            return ra + (rb - ra) * (z - a) / (b - a)
    return P[-1][1]


def _capo(c, nome, orecchie=True):
    """Testa nuda, collo, orecchie e naso (senza lineamenti)."""
    V = VOLTI[nome]
    H, p = V["H"], V["pelle"]
    Tu(c, [(0, .01, .46), (0, .01, H[3] - H[6] * .55)], .085 if H[4] < .3 else .11, p, 9)
    E(c, *H[1:], p, seg=12, an=8)
    nz, nl, nr = V["naso"]
    q = sup(H, 0, nz, 0)
    if nl > .1:                                                            # naso lungo e appuntito
        E(c, q.x, q.y - nl * .42, nz + .012, nr, nl * .62, nr * .95, p, Rx(24), seg=9, an=7)
    else:
        E(c, q.x, q.y - nl * .35, q.z, nr, nl, nr * .9, p, seg=9, an=6)
    if orecchie:
        for s in (-1, 1):
            E(c, s * (H[4] + .012), .03, H[3] - .02, .045, .05, .072, p, seg=8, an=5)


def braccio(c, spalla, gomito, mano, r, manica, pelle, M=I4, dita=None, corta=False):
    """Braccio curvo con la mano; dita = "aperte" | "indice" | None (pugno); corta = avambraccio nudo."""
    a, g, m = Vector(spalla), Vector(gomito), Vector(mano)
    g2 = g + (g - (a + m) / 2) * .45
    pti = [a * (1 - t) ** 2 + g2 * 2 * t * (1 - t) + m * t * t for t in (0, .16, .32, .45, .58, .78, 1)]
    rr = [r * 1.04, r * 1.05, r, r * .97, r * .94, r * .86, r * .74]
    E(c, *a, r * 1.2, r * 1.1, r * 1.12, manica, seg=8, an=6, M=M)
    if corta:
        Tu(c, pti[3:], [q * .82 for q in rr[3:]], pelle, 7, M=M)
        Tu(c, pti[:4] + [pti[3].lerp(pti[4], .5)], [q * 1.05 for q in rr[:4]] + [r * 1.12], manica, 7, M=M)
    else:
        Tu(c, pti, rr, manica, 7, M=M)
    d = (m - pti[-2]).normalized()
    p = m + d * r * .55
    E(c, *p, r * .98, r * .85, r * .98, pelle, seg=8, an=5, M=M)
    lato = d.cross(Vector((0, 1, 0)))
    lato = lato.normalized() if lato.length > .05 else Vector((1, 0, 0))
    if dita == "aperte":
        for k in (-1.0, -.35, .3, .95):
            q = p + lato * k * r * .72
            Tu(c, [tuple(q), tuple(q + (d + lato * k * .35).normalized() * r * 1.6)], [r * .36, r * .28], pelle, 5, M=M)
        s = -1 if lato.x * m.x < 0 else 1
        Tu(c, [tuple(p), tuple(p - lato * s * r * 1.6 + d * r * .4)], [r * .42, r * .3], pelle, 5, M=M)
    elif dita == "indice":
        Tu(c, [tuple(p), tuple(p + d * r * 2.5)], [r * .42, r * .30], pelle, 7, M=M)
    return p


def _riccioli(c, palle, col, sud=1):
    for x, y, z, r in palle:
        c.aggiungi(*ico(sud), mat(col), M=T((x, y, z)) @ Rz(x * 90) @ Sc(r, r, r))


GIU_TESTA = .20        # di quanto la testa di Calogera scende verso le spalle: il collo resta lungo, ma non da giraffa


def calogera(posa="guarda"):
    """Calogera: magra e lunga, capelli grigi raccolti con una matita, occhiali tondi, grembiule cobalto."""
    c = Costruttore()
    pelle = "pelle_calogera"
    _busto(c, "carta", .84)
    # grembiule: pettorina, spalline, tasca con le forbicine
    c.aggiungi(*tornio([(0, .33), (.10, .335), (.16, .338)], 14), mat("cobalto"), M=Sc(.88, .62, 1))
    B(c, 0, -.215, .25, .34, .07, .34, "cobalto", .025, R=Rx(-3))
    for s in (-1, 1):
        fettuccia(c, [(s * .135, -.240, .39), (s * .15, -.205, .50), (s * .14, -.10, .565), (s * .10, .02, .59)], .055, (1, 0, 0), "cobalto", .02)
        c.aggiungi(*cilindro(8, .024, .024, .02), mat("oro"), M=T((s * .135, -.256, .385)) @ FRONTE, contorno=False)
    B(c, 0, -.262, .17, .21, .03, .12, "cobalto_scuro", .012, cont=False)
    Tu(c, [(-.045, -.272, .19), (-.04, -.274, .285)], .014, "oro", 6)
    Tu(c, [(.035, -.272, .19), (.05, -.274, .27)], .014, "vermiglio", 6)
    primo = len(c.v)
    _capo(c, "calogera")
    # capelli: calotta, frangia tirata, chignon e matita
    H = VOLTI["calogera"]["H"]
    E(c, 0, .045, H[3] + .055, .255, .235, .305, "capelli_grigi", seg=12, an=8)
    for s in (-1, 1):
        Tu(c, [(s * .015, -.175, 1.375), (s * .12, -.19, 1.335), (s * .205, -.12, 1.25), (s * .235, .0, 1.13)], [.030, .046, .046, .025], "capelli_grigi", 7)
    E(c, 0, .06, 1.49, .155, .145, .125, "capelli_grigi", seg=11, an=8)
    c.aggiungi(*toro(.115, .022, 14, 5), mat("grigio_scuro"), M=T((0, .05, 1.405)) @ Rx(90), contorno=False)
    P = T((0, -.01, 1.50)) @ Ry(68)
    c.aggiungi(*cilindro(6, .026, .026, .46), mat("oro"), M=P)
    c.aggiungi(*cilindro(6, .026, .004, .07), mat("kraft_chiaro"), M=P @ T((0, 0, .265)), contorno=False)
    c.aggiungi(*cilindro(6, .028, .028, .05), mat("rosa"), M=P @ T((0, 0, -.25)))
    c.aggiungi(*cilindro(6, .011, .002, .03), mat("inchiostro"), M=P @ T((0, 0, .290)), contorno=False)
    espr = {"guarda": "giu", "indica": "meraviglia", "esulta": "felice", "mani_nei_capelli": "panico"}[posa]
    volto(c, "calogera", espr)
    # occhiali tondi
    for s in (-1, 1):
        c.aggiungi(*toro(.088, .012, 16, 5), mat("vermiglio"), M=T((s * .100, -.250, 1.158)) @ Rz(s * 16), contorno=False)
        Tu(c, [(s * .185, -.228, 1.165), (s * .235, .02, 1.15)], .009, "vermiglio", 5, cont=False)
    Tu(c, [(-.018, -.266, 1.172), (0, -.272, 1.18), (.018, -.266, 1.172)], .011, "vermiglio", 5, cont=False)
    c.v[primo:] = [(x, y, z - GIU_TESTA) for x, y, z in c.v[primo:]]
    sp = [(-.27, 0, .43), (.27, 0, .43)]
    r = .062
    if posa == "guarda":                                                   # una mano al mento, l'altro braccio sotto
        braccio(c, sp[0], (-.40, -.10, .16), (.10, -.33, .20), r, "carta", pelle)
        braccio(c, sp[1], (.45, -.13, .22), (.14, -.31, .80 - GIU_TESTA), r, "carta", pelle, dita="indice")
    elif posa == "indica":                                                 # indica il bancone, in basso
        braccio(c, sp[0], (-.52, -.05, .34), (-.60, -.30, .12), r, "carta", pelle, dita="indice")
        braccio(c, sp[1], (.52, -.02, .24), (.27, -.26, .13), r, "carta", pelle)
    elif posa == "esulta":
        for s, p in ((-1, sp[0]), (1, sp[1])):
            braccio(c, p, (s * .50, -.05, .56), (s * .52, -.08, 1.05 if s < 0 else 1.12), r, "carta", pelle, dita="aperte")
    else:
        for s, p in ((-1, sp[0]), (1, sp[1])):
            braccio(c, p, (s * .56, -.08, .72), (s * .265, -.12, 1.30 - GIU_TESTA), r, "carta", pelle, dita="aperte")
        for s in (-1, 1):                                                  # ciocche scappate
            Tu(c, [(s * .10, .02, 1.58 - GIU_TESTA), (s * .20, .0, 1.66 - GIU_TESTA), (s * .27, .0, 1.62 - GIU_TESTA)], [.03, .022, .006], "capelli_grigi", 6)
    return c


def campanello(c, M=I4, suona=False):
    """Campanello d'ottone col manico; con suona=True anche i segni del trillo."""
    c.aggiungi(*tornio([(0, .150), (.02, .155), (.05, .125), (.13, .095), (.17, .055), (.185, 0)], 12), mat("oro"), M=M)
    c.aggiungi(*tornio([(.17, .022), (.24, .026), (.28, .034), (.31, .026), (.31, 0)], 8), mat("vermiglio"), M=M)
    E(c, 0, 0, -.005, .035, .035, .035, "oro_scuro", seg=7, an=5, M=M)
    if suona:
        for s in (-1, 1):
            for k, q in ((0, .23), (1, .31)):
                pt = [(s * q * math.cos(rad(a)), 0, .06 + q * math.sin(rad(a))) for a in (-32, -11, 11, 32)]
                Tu(c, pt, .014, "vermiglio", 5, M=M, cont=False)


def corriere(posa="aspetta"):
    """Il corriere: berretto menta, giacca verde pino, baffetti, tracolla e campanello."""
    c = Costruttore()
    pelle, giacca = "pelle_bruna", "pino"
    _busto(c, giacca, 1.0)
    for s in (-1, 1):                                                      # colletto
        c.aggiungi(*prisma([(0, .0), (s * .15, .06), (s * .10, -.09)][::s], .03), mat("menta"), M=T((0, -.175, .47)) @ Rx(-28))
    for z in (.10, .22, .34):
        D(c, .0, -.228, z, .020, .015, "oro", 8, cont=False)
    fettuccia(c, [(-.24, -.10, .49), (-.12, -.222, .38), (.06, -.256, .20), (.24, -.215, .03)], .075, (.75, 0, .66), "kraft", .02)
    _capo(c, "corriere")
    H = VOLTI["corriere"]["H"]
    E(c, 0, .055, .945, .285, .25, .27, "inchiostro", seg=12, an=8)        # capelli dietro
    # berretto con visiera
    N = T((0, .01, 1.06)) @ Rx(-10)
    c.aggiungi(*tornio([(-.01, .285), (.07, .295), (.15, .33), (.20, .32), (.245, .20), (.25, 0)], 16), mat("menta"), M=N)
    c.aggiungi(*tornio([(-.012, .297), (.055, .304)], 16), mat("pino"), M=N, contorno=False)
    v = [(.29 * math.cos(rad(a)), .29 * math.sin(rad(a)), 0) for a in range(200, 341, 20)] + [(.30 * math.cos(rad(a)) * .95, .30 * math.sin(rad(a)) - .15 * math.sin(math.pi * (a - 200) / 140), -.05) for a in range(340, 199, -20)]
    n = len(v)
    v += [(x, y, z + .025) for x, y, z in v]
    c.aggiungi(v, [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], mat("inchiostro"), M=N)
    c.aggiungi(*prisma([(-.055, -.035), (.055, -.035), (.055, .035), (-.055, .035)], .02), mat("oro"), M=N @ T((0, -.325, .125)) @ Rx(-10))   # placchetta a forma di pacco
    B(c, 0, -.338, .125, .016, .01, .07, "vermiglio", .002, M=N, cont=False)
    volto(c, "corriere", {"aspetta": "attesa", "suona": "grido", "parte": "felice"}[posa])
    for s in (-1, 1):                                                      # baffetti
        q = sup(H, s * .045, .823, .012)
        E(c, *q, .060, .022, .020, "inchiostro", Ry(s * 16), seg=8, an=5, cont=False)
    sp = [(-.33, 0, .40), (.33, 0, .40)]
    r = .075
    if posa == "aspetta":                                                  # guarda l'orologio al polso, campanello giù
        braccio(c, sp[0], (-.50, -.06, .16), (-.17, -.36, .33), r, giacca, pelle)
        Tu(c, [(-.275, -.315, .295), (-.235, -.335, .305)], .074, "oro", 9)
        D(c, -.262, -.40, .305, .050, .02, "carta", 12)
        braccio(c, sp[1], (.52, -.04, .30), (.52, -.20, .24), r, giacca, pelle)
        campanello(c, T((.50, -.26, -.0)) @ Ry(14))
    elif posa == "suona":
        braccio(c, sp[0], (-.52, -.04, .20), (-.30, -.24, .12), r, giacca, pelle)
        braccio(c, sp[1], (.58, -.06, .50), (.70, -.15, .92), r, giacca, pelle)
        campanello(c, T((.62, -.17, .80)) @ Ry(24), True)
    else:                                                                  # se ne va col pacco sotto braccio e saluta
        c.trasforma(Ry(7))
        braccio(c, (-.33, 0, .44), (-.56, -.05, .56), (-.52, -.10, .98), r, giacca, pelle, dita="aperte")
        P = T((.40, -.17, .08)) @ Ry(7) @ Rz(-14) @ Sc(.44, .44, .44)
        c.unisci(pacco({"sud": "stelle", "su": "stelle", "est": "stelle", "ovest": "stelle"}, True), P)
        braccio(c, (.32, .0, .36), (.70, -.02, .22), (.48, -.42, .19), r, giacca, pelle)
        for k, z in enumerate((.16, .38, .60)):                            # righe di corsa
            Tu(c, [(-.62 - .05 * (k % 2), 0, z), (-.86 - .10 * (k % 2), 0, z)], [.018, .004], "carta", 5)
    return c


def _pappagallo(c, M):
    E(c, 0, 0, .17, .10, .10, .16, "menta", Ry(-8), seg=8, an=6, M=M)
    E(c, 0, -.055, .13, .070, .06, .10, "oro_chiaro", seg=8, an=6, M=M, cont=False)
    E(c, .0, -.01, .36, .095, .095, .09, "vermiglio", seg=8, an=6, M=M)
    E(c, 0, -.115, .345, .034, .06, .046, "inchiostro", Rx(25), seg=7, an=5, M=M)
    for s in (-1, 1):
        E(c, s * .055, -.078, .375, .026, .018, .028, "bianco", seg=8, an=5, M=M, cont=False)
        E(c, s * .058, -.095, .375, .012, .010, .014, "inchiostro", seg=6, an=4, M=M, cont=False)
        E(c, s * .095, .02, .17, .035, .08, .13, "cobalto", Ry(s * 10), seg=7, an=5, M=M)
        Tu(c, [(s * .03, -.03, .03), (s * .035, -.07, .0)], .014, "oro", 5, M=M, cont=False)
    for k, (dx, col) in enumerate(((-.03, "vermiglio"), (.03, "cobalto"))):
        Tu(c, [(dx, .06, .08), (dx * 1.5, .10, -.16)], [.035, .015], col, 5, M=M)
    for dx in (-.03, 0, .03):
        Tu(c, [(dx * .5, 0, .43), (dx * 1.8, .03, .52)], [.02, .006], "oro", 5, M=M, cont=False)


def corpo(nome):
    """Cliente completo senza lineamenti."""
    c = Costruttore()
    V = VOLTI[nome]
    p, H = V["pelle"], V["H"]
    if nome == "marinaio":
        _busto(c, "carta", 1.05, "cobalto")
        _capo(c, nome)
        # barba e basette, cappello bianco col pon pon
        E(c, 0, -.035, .755, .235, .225, .185, "rame", seg=12, an=8)
        for s in (-1, 1):
            E(c, s * .235, -.05, .84, .055, .13, .12, "rame", seg=8, an=6)
            E(c, s * .070, -.285, .815, .085, .04, .035, "rame", Ry(s * 14), seg=8, an=5)
        E(c, 0, .06, .98, .285, .24, .24, "rame", seg=12, an=8)
        N = T((0, .0, 1.12)) @ Rx(-8)
        c.aggiungi(*tornio([(-.02, .27), (.075, .315), (.085, .27), (.10, .25), (.16, .22), (.19, 0)], 16), mat("carta"), M=N)
        c.aggiungi(*tornio([(-.022, .278), (.012, .295)], 16), mat("cobalto"), M=N, contorno=False)
        E(c, 0, 0, .215, .055, .055, .05, "vermiglio", seg=8, an=6, M=N)
        fettuccia(c, [(-.16, -.10, .535), (0, -.215, .475), (.16, -.10, .535)], .09, (0, -.4, 1), "vermiglio", .035)
        for s in (-1, 1):
            c.aggiungi(*prisma([(0, 0), (s * .09, -.15), (s * .01, -.17)][::-s], .025), mat("vermiglio"), M=T((0, -.255, .47)))
            braccio(c, (s * .36, 0, .39), (s * .53, -.07, .15), (s * .20, -.33, .16), .085, "carta", p)
    elif nome == "sposa":
        _busto(c, "carta", .92)
        E(c, 0, .07, .92, .305, .25, .31, "capelli_bruni", seg=12, an=8)
        _capo(c, nome)
        for s in (-1, 1):                                                  # due onde sulla fronte
            Tu(c, [(0, -.215, 1.14), (s * .13, -.215, 1.10), (s * .235, -.12, 1.01), (s * .275, -.01, .86), (s * .285, .02, .72)], [.035, .055, .058, .055, .03], "capelli_bruni", 7)
            E(c, s * .272, -.06, .80, .022, .022, .03, "carta", seg=7, an=5, cont=False)
        E(c, 0, .06, 1.25, .14, .13, .11, "capelli_bruni", seg=10, an=7)
        # velo dietro e coroncina di fiori
        v, f, n = [], [], 13
        for j, (z, q, y) in enumerate(((1.30, .10, .08), (1.20, .27, .12), (.95, .40, .16), (.60, .47, .18), (.25, .50, .18), (.0, .53, .18))):
            for i in range(n):
                a = math.pi * i / (n - 1)
                v.append((q * math.cos(a), y + q * .30 * math.sin(a) + (.02 if i % 2 else -.01) * (j > 1), z))
        for j in range(5):
            f += [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for i in range(n - 1)]
        o = len(v)
        v += [(x, y + .025, z) for x, y, z in v]
        f += [[q + o for q in reversed(fa)] for fa in f]
        c.aggiungi(v, f, mat("azzurro_chiaro"))
        for k, a in enumerate(range(-62, 63, 31)):
            x, y = .235 * math.sin(rad(a)), -.20 * math.cos(rad(a)) + .02
            E(c, x, y, 1.185 - .0005 * abs(a), .052, .045, .045, ("rosa", "carta")[k % 2], seg=7, an=5)
            E(c, x * 1.15, y * 1.22 - .005, 1.187 - .0005 * abs(a), .018, .018, .018, "oro", seg=6, an=4, cont=False)
        for s in (-1, 1):
            braccio(c, (s * .30, 0, .39), (s * .45, -.08, .15), (s * .08, -.32, .20), .062, "carta", p, corta=True)
        Tu(c, [(0, -.36, .06), (0, -.37, .24)], [.03, .045], "menta", 7)
        for k, (x, y, z) in enumerate(((-.11, -.37, .30), (.11, -.37, .30), (0, -.42, .29), (-.06, -.36, .38), (.07, -.36, .38), (0, -.40, .36))):
            c.aggiungi(*ico(1), mat(("vermiglio", "rosa", "carta")[k % 3]), M=T((x, y, z)) @ Rz(k * 25) @ Sc(.068, .068, .062))
    elif nome == "bambino":
        S = Sc(.80, .80, .84)
        k = Costruttore()
        _busto(k, "menta", 1.0, "carta")
        for s in (-1, 1):
            braccio(k, (s * .32, 0, .38), (s * .47, -.08, .20), (s * .22, -.35, .25), .085, "menta", p, corta=True)
        c.unisci(k, S)
        _capo(c, nome, False)
        for s in (-1, 1):
            E(c, s * .325, .02, .77, .075, .04, .095, p, seg=9, an=6)
            E(c, s * .328, -.018, .77, .045, .02, .06, "guancia", seg=8, an=5, cont=False)
        E(c, 0, .07, .84, .315, .25, .27, "rame", seg=12, an=8)
        for x, g in ((-.13, 22), (0, -8), (.12, -28)):                     # ciuffi sotto il berretto
            Tu(c, [(x, -.20, 1.00), (x + .02 * g / 20, -.262, .935)], [.055, .012], "rame", 6)
        N = T((0, .0, .97)) @ Rx(-6)
        c.aggiungi(*tornio([(-.01, .305), (.06, .30), (.14, .235), (.19, .12), (.205, 0)], 16), mat("vermiglio"), M=N)
        for a in range(0, 360, 90):                                        # spicchi d'oro
            v = []
            for z, q in ((.0, .308), (.06, .305), (.14, .241), (.19, .126)):
                for b in (-22.5, 0, 22.5):
                    v.append((q * math.cos(rad(a + b)), q * math.sin(rad(a + b)), z + .004))
            c.aggiungi(v, [[j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3] for j in range(3) for i in range(2)], mat("oro"), M=N, contorno=False)
        Tu(c, [(0, 0, .19), (0, 0, .29)], .014, "inchiostro", 6, M=N)
        for s in (-1, 1):
            E(c, s * .115, 0, .29, .115, .045, .014, "cobalto" if s > 0 else "carta", Rx(s * 22), seg=9, an=5, M=N)
        E(c, 0, 0, .30, .025, .025, .025, "oro", seg=7, an=5, M=N)
    elif nome == "professore":
        _busto(c, "kraft", 1.0)
        c.aggiungi(*prisma([(-.12, .24), (0, -.02), (.12, .24)], .03), mat("carta"), M=T((0, -.225, .27)) @ Rx(-9), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*prisma([(0, -.05), (s * .15, .20), (s * .16, .07), (s * .05, -.10)][::s], .035), mat("kraft_scuro"), M=T((0, -.235, .28)) @ Rx(-9))
        _capo(c, nome)
        for s in (-1, 1):                                                  # ciuffi bianchi ai lati, farfallino
            _riccioli(c, ((s * .27, .03, 1.02, .075), (s * .285, .05, .93, .07), (s * .24, .09, 1.10, .065), (s * .33, .07, .99, .055)), "bianco")
            c.aggiungi(*prisma([(0, -.02), (s * .13, -.065), (s * .13, .065), (0, .02)][::s], .04), mat("vermiglio"), M=T((0, -.215, .505)))
            q = sup(H, s * .062, .812, .015)
            E(c, *q, .085, .035, .032, "bianco", Ry(s * 20), seg=8, an=5)
        E(c, 0, -.235, .505, .03, .03, .032, "vermiglio_scuro", seg=7, an=5, cont=False)
        c.aggiungi(*toro(.082, .012, 16, 6), mat("oro"), M=T((.105, -.262, .962)) @ Rz(16), contorno=False)    # monocolo e catenella
        Tu(c, [(.185, -.235, .94), (.235, -.19, .78), (.20, -.22, .55), (.15, -.25, .40)], .008, "oro", 5, cont=False)
        braccio(c, (-.33, 0, .40), (-.49, -.07, .15), (-.18, -.33, .13), .078, "kraft", p)
        braccio(c, (.33, 0, .40), (.50, -.08, .15), (.16, -.31, .25), .078, "kraft", p)
        B(c, .06, -.345, .16, .24, .07, .32, "cobalto", .015, Ry(-10))     # libro
        B(c, .06, -.345, .16, .205, .078, .285, "carta", .008, Ry(-10), cont=False)
        B(c, .06, -.350, .16, .215, .078, .30, "cobalto", .012, Ry(-10), cont=False)
        braccio(c, (.33, 0, .40), (.50, -.08, .15), (.19, -.37, .16), .078, "kraft", p)
    elif nome == "cuoco":
        _busto(c, "carta", 1.24)
        for s in (-1, 1):
            for z in (.10, .21, .32):
                D(c, s * .085, -.278, z, .022, .018, "inchiostro", 8, cont=False)
        _capo(c, nome)
        E(c, 0, -.05, .675, .215, .19, .085, p, seg=11, an=6)
        E(c, 0, .08, .90, .325, .24, .24, "inchiostro", seg=12, an=8)
        fettuccia(c, [(-.19, -.08, .545), (0, -.27, .515), (.19, -.08, .545)], .10, (0, -.3, 1), "vermiglio", .035)
        c.aggiungi(*prisma([(-.05, 0), (.05, 0), (.075, -.13), (0, -.10), (-.075, -.13)], .025), mat("vermiglio"), M=T((0, -.295, .50)))
        N = T((0, .02, 1.08)) @ Rx(-7)
        c.aggiungi(*tornio([(0, .275), (.17, .285), (.17, 0)], 16), mat("carta"), M=N)
        for k in range(7):
            a = rad(360 / 7 * k)
            E(c, .165 * math.cos(a), .155 * math.sin(a), .265, .155, .15, .125, "carta", seg=8, an=6, M=N)
        E(c, 0, 0, .34, .20, .19, .11, "carta", seg=10, an=7, M=N)
        for s in (-1, 1):                                                  # baffi a manubrio
            q = [sup(H, s * x, z, .02) for x, z in ((.0, .815), (.08, .80), (.16, .815), (.20, .865))]
            Tu(c, [tuple(x) for x in q], [.030, .036, .026, .008], "inchiostro", 7, cont=False)
            braccio(c, (s * .43, 0, .39), (s * .62, -.07, .15), (s * .22, -.36, .13), .10, "carta", p)
    elif nome == "signora":
        _busto(c, "vermiglio", .96)
        E(c, 0, .06, .92, .30, .25, .30, "inchiostro", seg=10, an=7)
        _capo(c, nome)
        for s in (-1, 1):
            Tu(c, [(0, -.225, 1.12), (s * .13, -.215, 1.08), (s * .24, -.12, .99), (s * .285, -.03, .84), (s * .26, -.06, .74)], [.03, .05, .055, .055, .03], "inchiostro", 5)
            E(c, s * .275, -.09, .79, .028, .028, .034, "oro", seg=7, an=5)
        for k in range(8):                                                 # collana di perle
            a = rad(200 + 20 * k)
            E(c, .175 * math.cos(a), .155 * math.sin(a) - .045, .505 + .035 * abs(math.cos(a)), .028, .028, .028, "carta", seg=6, an=4, cont=False)
        N = T((0, .02, 1.12)) @ Ry(-7) @ Rx(-12)
        c.aggiungi(*tornio([(0, .20), (.0, .43), (.03, .45), (.045, .43), (.05, .20)], 12), mat("rosa"), M=N)
        c.aggiungi(*tornio([(.03, .25), (.17, .235), (.22, .18), (.23, 0)], 11), mat("rosa"), M=N)
        c.aggiungi(*tornio([(.045, .258), (.10, .254)], 11), mat("cobalto"), M=N, contorno=False)
        for x, z, g in ((-.17, .10, -25), (-.12, .16, -8)):                # piuma e fiore
            Tu(c, [(x, -.19, z), (x - .10, -.15, z + .20), (x - .22, -.10, z + .26), (x - .30, -.08, z + .18)], [.02, .055, .045, .008], "carta", 5, M=N)
        E(c, -.165, -.215, .10, .07, .04, .07, "oro", seg=9, an=6, M=N)
        E(c, -.168, -.25, .10, .03, .02, .03, "vermiglio", seg=8, an=5, M=N, cont=False)
        braccio(c, (-.31, 0, .40), (-.47, -.07, .15), (-.12, -.33, .19), .070, "vermiglio", p)
        braccio(c, (.31, 0, .40), (.50, -.07, .15), (.17, -.33, .13), .070, "vermiglio", p)
        B(c, .02, -.36, .09, .30, .09, .18, "oro", .03)                    # borsetta
        Tu(c, [(-.08, -.36, .17), (-.05, -.36, .25), (.09, -.36, .25), (.12, -.36, .17)], .014, "oro_scuro", 6)
        _pappagallo(c, T((.43, -.03, .50)) @ Rz(10))
    return c


def faccia(nome, espr="attesa"):
    c = Costruttore()
    volto(c, nome, espr)
    return c


# ---------------------------------------------------------------------------
# Le sedici sorprese (larghe e alte circa 0,9; origine alla base)
# ---------------------------------------------------------------------------
def papera():
    c = Costruttore()
    E(c, .06, 0, .27, .36, .27, .25, "oro", seg=12, an=8)
    Tu(c, [(.28, 0, .33), (.42, 0, .46), (.47, 0, .60)], [.15, .09, .02], "oro", 8)
    E(c, -.17, -.02, .62, .215, .20, .20, "oro", seg=12, an=8)
    for z, k in ((.605, 1.0), (.555, .82)):
        E(c, -.375, -.05, z, .125 * k, .10 * k, .030, "vermiglio", Ry(10 if k == 1 else -8), seg=9, an=5)
    E(c, .11, -.235, .30, .17, .07, .11, "oro_chiaro", Ry(-18), seg=9, an=6)
    H = ("sfera", -.17, -.02, .62, .215, .20, .20)
    decal(c, H, ellisse(.045, .052, 10), -.23, .67, "inchiostro", h=.008)
    decal(c, H, ellisse(.016, .016, 7), -.218, .69, "bianco", h=.014, anelli=(1.0,))
    for s in (-1, 1):
        c.aggiungi(*prisma([(0, -.02), (s * .11, -.06), (s * .11, .06), (0, .02)][::s], .05), mat("cobalto"), M=T((-.18, -.215, .435)))
    E(c, -.18, -.24, .435, .032, .03, .034, "cobalto_scuro", seg=7, an=5, cont=False)
    return c


def trombone():
    c = Costruttore()
    M = T((.02, 0, .33)) @ Ry(-32)
    Tu(c, [(-.42, 0, .26), (-.42, 0, .10), (-.39, 0, .03), (-.30, 0, .0), (.42, 0, .0)], .030, "oro", 8, M=M)
    Tu(c, [(-.42, 0, .20), (-.38, 0, .245), (.10, 0, .26), (.28, 0, .26)], [.030, .030, .036, .05], "oro", 8, M=M)
    c.aggiungi(*tornio([(0, .05), (.12, .075), (.22, .13), (.30, .25), (.31, .25), (.24, .12), (.18, .0)], 14), mat("oro"), M=M @ T((.26, 0, .26)) @ Ry(90))
    c.aggiungi(*tornio([(.215, .108), (.216, 0)], 14), mat("oro_scuro"), M=M @ T((.26, 0, .26)) @ Ry(90), contorno=False)
    # coulisse
    Tu(c, [(.42, 0, .0), (.47, 0, -.02), (.47, 0, -.11), (.42, 0, -.13), (-.26, 0, -.13)], .024, "metallo", 8, M=M)
    Tu(c, [(-.26, 0, -.13), (-.33, 0, -.13)], [.03, .045], "metallo", 8, M=M)
    for x in (-.05, .18):
        Tu(c, [(x, 0, -.13), (x, 0, 0)], .018, "metallo", 6, M=M)
    Tu(c, [(-.05, 0, 0), (-.05, 0, .25)], .018, "oro", 6, M=M)
    B(c, .06, 0, .025, .50, .30, .05, "cobalto", .02)                       # piedistallo
    Tu(c, [(.06, .03, .04), (.06, .03, .36)], .03, "cobalto", 7)
    return c


def cactus():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .19), (.02, .20), (.20, .25), (.20, .285), (.27, .285), (.27, .23), (.24, 0)], 12), mat("vermiglio"))
    c.aggiungi(*tornio([(.255, .22), (.258, 0)], 12), mat("kraft_scuro"), contorno=False)
    v, f, n = [], [], 16                                                   # fusto a coste
    prof = [(.24, .14), (.40, .175), (.62, .18), (.76, .145), (.84, .07)]
    for z, q in prof:
        for k in range(n):
            a = 2 * math.pi * k / n
            r = q * (1.0 if k % 2 else .84)
            v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        f += [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for k in range(n)]
    f.append(list(range((len(prof) - 1) * n, len(prof) * n)))
    c.aggiungi(v, f, mat("menta"))
    Tu(c, [(.13, 0, .46), (.30, 0, .47), (.35, 0, .54), (.35, 0, .70)], [.06, .068, .07, .05], "menta", 9)
    Tu(c, [(-.13, 0, .38), (-.27, 0, .39), (-.32, 0, .45), (-.32, 0, .57)], [.055, .06, .062, .045], "menta", 9)
    for a in range(0, 360, 60):
        E(c, .055 * math.cos(rad(a)), .055 * math.sin(rad(a)), .865, .05, .05, .035, "rosa", seg=7, an=5)
    E(c, 0, 0, .89, .035, .035, .03, "oro", seg=7, an=5, cont=False)
    for x, z in ((-.07, .42), (.06, .50), (-.05, .60), (.07, .68), (-.02, .74), (0, .34)):
        for g in (-35, 35):
            Tu(c, [(x, -.172, z), (x + .035 * math.sin(rad(g)), -.20, z + .035)], .007, "carta", 4, cont=False)
    return c


def dentiera():
    """Dentiera a molla: due arcate, chiave d'oro e piedini."""
    c = Costruttore()

    def arcata(M, su):
        n, r1, r2 = 11, .33, .16
        a = [rad(180 + 180 * k / (n - 1)) for k in range(n)]
        fuori = [(r1 * math.cos(t), .07 + r1 * .95 * math.sin(t)) for t in a]
        dentro = [(r2 * math.cos(t), .07 + r2 * .9 * math.sin(t)) for t in reversed(a)]
        p = fuori + dentro
        m = len(p)
        v = [(x, y, 0) for x, y in p] + [(x, y, .13) for x, y in p]
        f = [[i, i + 1, m - 2 - i, m - 1 - i][::-1] for i in range(n - 1)]
        f += [[q + m for q in reversed(fa)] for fa in f]
        f += [[i, (i + 1) % m, (i + 1) % m + m, i + m] for i in range(m)]
        c.aggiungi(v, f, mat("rosa"), M=M)
        for k in range(8):
            t = rad(191 + 158 * k / 7)
            B(c, .275 * math.cos(t), .07 + .27 * math.sin(t), .165, .095, .085, .12, "bianco", .02, R=Rz(math.degrees(t) + 90), M=M)
    arcata(T((0, .05, .13)), False)
    arcata(T((0, .12, .70)) @ Rx(-20) @ T((0, -.07, 0)) @ Sc(1, 1, -1), True)
    B(c, 0, .13, .36, .30, .10, .42, "cobalto", .02)
    for s in (-1, 1):
        Tu(c, [(s * .15, 0, .15), (s * .15, -.02, .06)], .035, "oro", 6)
        E(c, s * .16, -.07, .045, .085, .14, .045, "vermiglio", seg=9, an=5)
    Tu(c, [(.14, .13, .40), (.42, .13, .40)], .025, "oro", 6)
    for s in (-1, 1):
        c.aggiungi(*toro(.065, .022, 10, 5), mat("oro"), M=T((.46, .13, .40 + s * .075)))
    return c


def gnomo():
    c = Costruttore()
    for s in (-1, 1):
        E(c, s * .12, -.06, .06, .11, .16, .06, "inchiostro", seg=8, an=5)
    c.aggiungi(*tornio([(.06, .24), (.10, .26), (.30, .23), (.42, .17), (.44, 0)], 12), mat("cobalto"))
    c.aggiungi(*tornio([(.15, .262), (.20, .258)], 12), mat("inchiostro"), contorno=False)
    B(c, 0, -.262, .175, .08, .02, .07, "oro", .008, cont=False)
    for s in (-1, 1):
        braccio(c, (s * .19, 0, .36), (s * .30, -.05, .24), (s * .20, -.20, .20), .055, "cobalto", "pelle_rosata")
    E(c, 0, 0, .50, .17, .16, .15, "pelle_rosata", seg=11, an=8)
    c.aggiungi(*prisma([(-.17, .02), (-.18, -.07), (-.10, -.17), (0, -.27), (.10, -.17), (.18, -.07), (.17, .02), (.07, .0), (0, .035), (-.07, .0)], .10), mat("bianco"), M=T((0, -.125, .47)) @ Rx(-8))
    E(c, 0, -.20, .505, .05, .05, .045, "guancia", seg=8, an=6)
    for s in (-1, 1):
        E(c, s * .07, -.145, .555, .018, .018, .026, "inchiostro", seg=7, an=5, cont=False)
    Tu(c, [(0, .01, .58), (.0, .02, .74), (.03, .03, .88), (.10, .03, .97)], [.205, .13, .065, .012], "vermiglio", 12)
    c.aggiungi(*tornio([(.555, .20), (.57, .215), (.60, .205)], 12), mat("vermiglio_scuro"), M=T((0, .01, 0)), contorno=False)
    return c


def teiera():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .16), (.03, .18), (.05, .15), (.10, .25), (.24, .32), (.38, .29), (.47, .19), (.48, 0)], 14), mat("cobalto"))
    c.aggiungi(*tornio([(.465, .21), (.50, .205), (.55, .13), (.57, 0)], 14), mat("carta"))
    E(c, 0, 0, .60, .05, .05, .045, "vermiglio", seg=8, an=6)
    Tu(c, [(-.24, 0, .18), (-.36, 0, .24), (-.40, 0, .36), (-.49, 0, .47)], [.085, .065, .048, .042], "cobalto", 8)
    Tu(c, [(.24, 0, .38), (.38, 0, .42), (.46, 0, .33), (.42, 0, .20), (.27, 0, .14)], .034, "vermiglio", 7)
    H = ("sfera", 0, 0, .26, .325, .325, .27)
    for x, z in ((-.14, .33), (.14, .33), (0, .25), (-.20, .19), (.20, .19), (0, .41), (0, .10)):
        decal(c, H, ellisse(.040, .040, 9), x, z, "carta", h=.012, anelli=(1.0,))
    return c


def pattini():
    c = Costruttore()
    for M, col in ((T((.16, .22, 0)), "rosa_scuro"), (T((-.10, -.12, 0)), "rosa")):
        c.aggiungi(*prisma([(-.36, .20), (.24, .20), (.24, .74), (-.06, .74), (-.08, .46), (-.20, .40), (-.34, .38), (-.38, .30)], .24), mat(col), M=M)
        B(c, -.07, 0, .185, .66, .26, .05, "carta", .015, M=M)
        B(c, .09, 0, .73, .33, .27, .07, "carta", .025, M=M)
        for k in range(3):                                                 # lacci
            a = Vector((-.10 - .085 * k, -.128, .52 - .055 * k))
            Tu(c, [tuple(a), tuple(a + Vector((.13, 0, .03)))], .015, "carta", 5, M=M, cont=False)
        c.aggiungi(*prisma(_stella_piena(.085), .02), mat("oro"), M=M @ T((.12, -.125, .33)), contorno=False)
        for x in (-.24, .13):
            B(c, x, 0, .13, .10, .16, .08, "grigio_scuro", .01, M=M)
            for y in (-.10, .10):
                D(c, x, y + .045, .085, .085, .09, "menta", 12, M=M)
                D(c, x, y - .046, .085, .035, .008, "carta", 9, M=M, cont=False)
        B(c, -.40, 0, .13, .08, .13, .08, "vermiglio", .02, M=M)
    return c


def _stella_piena(r):
    return [(r * (1 if k % 2 == 0 else .46) * math.sin(rad(36 * k)), r * (1 if k % 2 == 0 else .46) * math.cos(rad(36 * k))) for k in range(10)][::-1]


def lampada():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .19), (.04, .20), (.07, .12), (.14, .06), (.20, .11), (.28, .13), (.36, .08), (.42, .035), (.56, .03)], 12), mat("menta"))
    v, f, n = [], [], 24                                                   # paralume a spicchi
    for z, q in ((.46, .36), (.90, .20)):
        v += [(q * math.cos(2 * math.pi * k / n), q * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for col, dispari in (("vermiglio", 0), ("carta", 1)):
        f = [[k, (k + 1) % n, (k + 1) % n + n, k + n] for k in range(n) if (k // 2) % 2 == dispari]
        c.aggiungi(v, f, mat(col))
    c.aggiungi([v[k] for k in range(n)] + [v[k + n] for k in range(n)], [list(reversed(range(n))), list(range(n, 2 * n))], mat("oro_chiaro"), contorno=False)
    Tu(c, [(.20, -.10, .46), (.20, -.10, .34)], .008, "inchiostro", 5, cont=False)
    E(c, .20, -.10, .32, .028, .028, .034, "oro", seg=7, an=5)
    E(c, 0, 0, .92, .04, .04, .04, "oro", seg=7, an=5)
    return c


def _vetro(alfa=.22):
    if "vetro" not in _MAT:
        m = materiale("vetro", "#DDF3FF", rough=.1)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alfa
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return _MAT["vetro"]


def palla_di_neve():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .31), (.03, .33), (.10, .31), (.17, .26), (.17, 0)], 16), mat("vermiglio"))
    c.aggiungi(*tornio([(.10, .318), (.13, .296)], 16), mat("oro"), contorno=False)
    q = .33
    prof = [(-.26, .20), (-.16, .29), (0, .33), (.16, .29), (.27, .19), (.33, 0)]
    c.aggiungi(*tornio(prof, 16), _vetro(), M=T((0, 0, .43)), contorno=False)
    # bordo stampato della boccia
    c.aggiungi(*toro(q * 1.0, .010, 28, 5), mat("inchiostro"), M=T((0, 0, .43)), contorno=False)
    c.aggiungi(*tornio([(.17, .23), (.22, .26), (.27, .18), (.29, 0)], 14), mat("bianco"), contorno=False)
    B(c, .07, -.02, .35, .17, .15, .15, "oro", .01, cont=False)
    c.aggiungi(*prisma([(-.13, 0), (.13, 0), (0, .13)], .20), mat("vermiglio"), M=T((.07, -.02, .425)), contorno=False)
    B(c, .07, -.10, .32, .05, .02, .09, "inchiostro", .004, cont=False)
    for z, r in ((.30, .10), (.37, .08), (.44, .055)):
        c.aggiungi(*cilindro(8, r, 0, .13), mat("pino"), M=T((-.14, -.04, z + .06)), contorno=False)
    rnd = random.Random(4)
    for _ in range(16):
        a, h = rnd.uniform(0, 6.28), rnd.uniform(.42, .70)
        w = math.sqrt(max(0, .29 ** 2 - (h - .43) ** 2)) * rnd.uniform(.3, .9)
        E(c, w * math.cos(a), w * math.sin(a), h, .016, .016, .016, "bianco", seg=5, an=4, cont=False)
    Tu(c, [(-.20, -.24, .56), (-.15, -.25, .63), (-.08, -.255, .68)], [.008, .018, .008], "bianco", 6, cont=False)
    return c


def ukulele():
    c = Costruttore()
    M = T((0, 0, .02)) @ T((.0, 0, .23)) @ Ry(20) @ T((0, 0, -.23))
    p = []
    for k in range(28):
        t = 2 * math.pi * k / 28
        z = .25 - .25 * math.cos(t)
        w = .168 - .042 * math.cos(4 * math.pi * z / .5) - .035 * (z / .5)
        p.append((w * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)), z))
    c.aggiungi(*prisma(p, .13), mat("rosa"), M=M)
    c.aggiungi(*prisma([(x * .86, .25 + (z - .25) * .90) for x, z in p], .012), mat("rosa_chiaro"), M=M @ T((0, -.068, 0)), contorno=False)
    D(c, 0, -.074, .30, .062, .006, "inchiostro", 14, M=M, cont=False)
    c.aggiungi(*toro(.068, .010, 14, 5), mat("oro"), M=M @ T((0, -.078, .30)), contorno=False)
    B(c, 0, -.075, .60, .075, .045, .42, "kraft_scuro", .01, M=M)
    c.aggiungi(*prisma([(-.045, 0), (.045, 0), (.065, .15), (.0, .13), (-.065, .15)], .05), mat("kraft_scuro"), M=M @ T((0, -.07, .80)))
    B(c, 0, -.09, .15, .13, .03, .035, "kraft_scuro", .008, M=M)
    for x in (-.021, -.007, .007, .021):
        Tu(c, [(x * 1.4, -.112, .15), (x, -.104, .82)], .0035, "carta", 4, M=M, cont=False)
    for s in (-1, 1):
        for z in (.85, .91):
            E(c, s * .085, -.07, z, .030, .02, .018, "oro", seg=6, an=4, M=M)
    return c


def sveglia():
    c = Costruttore()
    for s in (-1, 1):
        Tu(c, [(s * .17, 0, .16), (s * .27, 0, .02)], [.04, .03], "oro", 7)
        E(c, s * .19, 0, .74, .135, .10, .085, "oro", Ry(s * 32), seg=11, an=7)
    D(c, 0, .12, .40, .33, .22, "vermiglio", 22)
    D(c, 0, -.095, .40, .275, .016, "carta", 22, cont=False)
    for k in range(12):
        a = rad(30 * k)
        D(c, .225 * math.sin(a), -.111, .40 + .225 * math.cos(a), .020 if k % 3 == 0 else .011, .006, "inchiostro", 8, cont=False)
    B(c, -.05, -.122, .43, .028, .012, .13, "inchiostro", .004, R=Ry(-58), cont=False)
    B(c, .055, -.128, .465, .022, .012, .17, "cobalto", .004, R=Ry(40), cont=False)
    D(c, 0, -.125, .40, .03, .02, "vermiglio", 10, cont=False)
    Tu(c, [(-.05, 0, .72), (-.05, 0, .86), (.05, 0, .86), (.05, 0, .72)], .02, "metallo", 6)
    return c


def corona():
    c = Costruttore()
    n, v, f = 28, [], []
    for q in (.33, .29):
        for z in (0, 1):
            for k in range(n):
                a = 2 * math.pi * (k + .5) / n
                h = [.62, .43, .30, .43][k % 4] if z else 0.02
                r = q * (1.10 if z else .96)
                v.append((r * math.cos(a), r * math.sin(a), h))
    for k in range(n):
        k2 = (k + 1) % n
        f += [[k, k2, n + k2, n + k], [2 * n + k2, 2 * n + k, 3 * n + k, 3 * n + k2], [n + k, n + k2, 3 * n + k2, 3 * n + k], [k2, k, 2 * n + k, 2 * n + k2]]
    c.aggiungi(v, f, mat("oro"))
    for k in range(0, n, 4):
        a = 2 * math.pi * (k + .5) / n
        E(c, .345 * math.cos(a), .345 * math.sin(a), .655, .042, .042, .042, "carta", seg=7, an=5)
    for k, col in enumerate(("vermiglio", "cobalto", "menta") * 4):
        a = 2 * math.pi * (k + .5) / 12
        E(c, .338 * math.cos(a), .338 * math.sin(a), .15, .05, .05, .05, col, seg=8, an=6)
    for z in (.05, .24):
        c.aggiungi(*toro(.325 if z < .1 else .335, .020, 28, 5), mat("oro_scuro"), M=T((0, 0, z)) @ Rx(90), contorno=False)
    return c


def stivale():
    c = Costruttore()
    c.aggiungi(*tubo([(.12, 0, .06), (.12, 0, .30), (.11, 0, .55), (.12, 0, .82)], [.155, .165, .175, .20], 12), mat("menta"))
    E(c, -.08, 0, .16, .32, .165, .16, "menta", seg=12, an=8)
    c.aggiungi(*tornio([(.76, .205), (.86, .215), (.86, .175), (.80, 0)], 12), mat("pino"), M=T((.12, 0, 0)))
    c.aggiungi(*prisma([(-.41, 0), (.0, 0), (.02, .03), (.10, .03), (.12, 0), (.29, 0), (.29, .09), (-.40, .09), (-.43, .05)], .33), mat("pino"))
    for x, z in ((.02, .60), (.18, .68), (.14, .45), (.0, .38), (-.15, .22), (.17, .28)):        # pallini
        y = -math.sqrt(max(.0, .165 ** 2 - (x - .12) ** 2)) - .012 if x > -.04 else -.150
        D(c, x, y + .008, z, .038, .008, "carta", 9, cont=False)
    Tu(c, [(.31, -.04, .80), (.40, -.04, .74), (.33, -.04, .62)], .02, "pino", 6)
    return c


def trottola():
    c = Costruttore()
    M = T((0, 0, .02)) @ Ry(14)
    P = [(0, .0), (.10, .035), (.16, .10), (.26, .24), (.36, .36), (.42, .38), (.48, .35), (.56, .20), (.60, .08), (.72, .05), (.72, .0)]
    cols = ["metallo", "metallo", "vermiglio", "carta", "cobalto", "cobalto", "oro", "carta", "vermiglio", "vermiglio"]
    v, f = tornio(P, 18)
    k = 0
    for j in range(len(P) - 1):
        m = 18
        c.aggiungi(v, f[k:k + m], mat(cols[j]), M=M)
        k += m
    E(c, 0, 0, .76, .075, .075, .06, "vermiglio", seg=9, an=6, M=M)
    for s in (-1, 1):                                                      # segni del giro
        Tu(c, [(s * .44 + .06, -.12, .30), (s * .47 + .06, 0, .33), (s * .44 + .06, .12, .36)], [.004, .016, .004], "inchiostro", 5, cont=False)
    return c


def razzo():
    c = Costruttore()
    c.aggiungi(*tornio([(.18, .13), (.22, .17), (.40, .205), (.58, .185), (.68, .15)], 14), mat("carta"))
    c.aggiungi(*tornio([(.67, .160), (.78, .105), (.88, .04), (.92, 0)], 14), mat("vermiglio"))
    c.aggiungi(*tornio([(.255, .187), (.31, .198)], 14), mat("cobalto"), contorno=False)
    c.aggiungi(*tornio([(.08, .15), (.12, .15), (.19, .10), (.19, 0)], 12), mat("inchiostro"))
    for a in (0, 90, 180):
        c.aggiungi(*prisma([(.14, .20), (.34, .0), (.34, .16), (.19, .42)], .045), mat("vermiglio"), M=Rz(a))
    c.aggiungi(*toro(.085, .024, 14, 6), mat("oro"), M=T((0, -.19, .50)) @ Rx(-6))
    D(c, 0, -.175, .50, .08, .015, "cobalto", 14, cont=False)
    c.aggiungi([(-.045, -.195, .51), (-.015, -.195, .545), (-.005, -.195, .535), (-.035, -.195, .50)], [[0, 3, 2, 1]], mat("bianco"), contorno=False)
    return c


def fenicottero():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .24), (.03, .25), (.06, .19), (.07, 0)], 14), mat("pino"))
    for x in (-.02, .06):
        Tu(c, [(x, 0, .05), (x, 0, .42)], .015, "vermiglio", 6)
    E(c, .05, 0, .50, .25, .17, .145, "rosa", Ry(-12), seg=11, an=8)
    for k in range(3):
        Tu(c, [(.20, -.02 + .03 * k, .54), (.33, -.02 + .03 * k, .57 - .05 * k)], [.06, .01], "rosa_scuro", 6)
    E(c, .08, -.14, .51, .15, .045, .085, "rosa_scuro", Ry(-14), seg=9, an=6)
    Tu(c, [(-.12, 0, .52), (-.24, 0, .58), (-.25, 0, .70), (-.14, 0, .77), (-.12, 0, .87), (-.19, 0, .93)], [.075, .055, .046, .044, .045, .05], "rosa", 9)
    E(c, -.20, 0, .93, .085, .065, .065, "rosa", seg=9, an=7)
    Tu(c, [(-.26, 0, .93), (-.34, 0, .91), (-.37, 0, .85)], [.045, .035, .012], "carta", 7)
    Tu(c, [(-.345, 0, .895), (-.372, 0, .845)], [.032, .010], "inchiostro", 7, cont=False)
    E(c, -.21, -.060, .945, .017, .012, .020, "inchiostro", seg=7, an=5, cont=False)
    return c


SORPRESE = {"papera": papera, "trombone": trombone, "cactus": cactus, "dentiera": dentiera, "gnomo": gnomo, "teiera": teiera,
            "pattini": pattini, "lampada": lampada, "palla-di-neve": palla_di_neve, "ukulele": ukulele, "sveglia": sveglia, "corona": corona,
            "stivale": stivale, "trottola": trottola, "razzo": razzo, "fenicottero": fenicottero}


def mensola():
    """Mensola delle sorprese: sedici posti, quattro per quattro, larghi 1,1. posto_mensola(i) dice dove appoggiarle."""
    c = Costruttore()
    L, A = 1.12, 1.14
    B(c, 0, .33, 2 * A + .10, 4 * L + .20, .06, 4 * A + .20, "menta_chiara", .02)
    for i in range(5):
        B(c, 0, 0, .06 + i * A, 4 * L + .24, .66, .09, "kraft", .02)
        B(c, (i - 2) * L, .02, 2 * A + .06, .08, .62, 4 * A, "kraft_2", .015)
    for i in range(16):                                                    # etichettine bianche sul bordo
        x, _, z = posto_mensola(i)
        B(c, x, -.335, z - .045, .26, .015, .055, "carta", .004, cont=False)
    return c


def posto_mensola(i):
    return ((i % 4 - 1.5) * 1.12, -.02, .108 + (3 - i // 4) * 1.14)


def carrellino(pacchi=3):
    """Carrellino con i pacchi in attesa in fila; la scatola dopo è quella più a sinistra."""
    c = Costruttore()
    B(c, 0, 0, .27, 2.30, .72, .08, "vermiglio", .02)
    B(c, 0, -.37, .27, 2.34, .03, .035, "carta", .006, cont=False)
    for x in (-.82, .82):
        for y in (-.26, .26):
            D(c, x, y + .05, .13, .13, .10, "inchiostro", 14)
            D(c, x, y - .051, .13, .05, .012, "oro", 10, cont=False)
    Tu(c, [(1.12, .0, .29), (1.28, .0, .75), (1.32, .0, 1.05)], .035, "cobalto", 8)
    Tu(c, [(1.32, -.22, 1.05), (1.32, .22, 1.05)], .05, "inchiostro", 8)
    dati = [({"su": "righe", "sud": "quadri", "ovest": "foglie"}, -8, .60), ({"sud": "stelle"}, 5, .64), ({}, -4, .70)]
    for i in range(min(pacchi, 3)):
        f, g, k = dati[i]
        c.unisci(pacco(f), T((-.76 + .74 * i, 0, .312)) @ Rz(g) @ Sc(k, k, k))
    return c


# ---------------------------------------------------------------------------
# I quattro banconi (casella di lato 1, origine al centro sul piano delle caselle) e i loro fondali
# ---------------------------------------------------------------------------
BANCONI = ["bottega", "mercatino", "posta", "soffitta"]
PIANI = {   # caselle, incisione, bordo, fianco
    "bottega": ("kraft_chiaro", "kraft_3", "kraft", "kraft_scuro"),
    "mercatino": ("carta", "kraft_3", "vermiglio", "vermiglio_scuro"),
    "posta": ("azzurro", "azzurro_scuro", "cobalto", "cobalto_scuro"),
    "soffitta": ("rosato", "rosato_scuro", "ombra", "ombra_2"),
}


def bancone(nome="bottega", nx=5, ny=5):
    """Piano di nx x ny caselle appena incise, in tinta unita, con il bordo spesso. Le caselle hanno z = 0."""
    c = Costruttore()
    ca, inc, bo, fi = PIANI[nome]
    W, P, b = nx, ny, .24
    c.aggiungi(*scatola(W + .30, P + .30, .20), mat(inc), M=T((0, 0, -.13)), contorno=False)
    for i in range(nx):
        for j in range(ny):
            x, y = i - (nx - 1) / 2, j - (ny - 1) / 2
            c.aggiungi(*blocco(.972, .972, .06, .012), mat(ca), M=T((x, y, -.03)), contorno=False)
            if nome == "mercatino":                                        # assi: due venature per casella
                for d in (-.17, .17):
                    B(c, x, y + d, .001, .96, .012, .004, "kraft_chiaro", .001, cont=False)
    for s in (-1, 1):
        B(c, s * (W / 2 + b / 2 + .012), 0, -.13, b, P + 2 * b + .02, .36, bo, .035)
        B(c, 0, s * (P / 2 + b / 2 + .012), -.13, W + .02, b, .36, bo, .035)
        for t in (-1, 1):                                                  # borchie negli angoli
            c.aggiungi(*tornio([(0, .07), (.02, .07), (.035, .04), (.04, 0)], 10), mat("oro" if nome != "mercatino" else "carta"), M=T((s * (W / 2 + b / 2 + .01), t * (P / 2 + b / 2 + .01), .05)), contorno=False)
    y0 = -P / 2 - b / 2 - .012
    if nome == "bottega":                                                  # metro da sarta lungo il bordo davanti
        B(c, 0, y0, .058, W - .1, .15, .02, "oro_chiaro", .004)
        for k in range(nx * 4):
            x = -W / 2 + .15 + k * (W - .3) / (nx * 4 - 1)
            l = .10 if k % 4 == 0 else .055
            B(c, x, y0 + .070 - l / 2, .071, .018, l, .006, "inchiostro", .001, cont=False)
        for s in (-1, 1):
            B(c, s * (W / 2 - .03), y0, .060, .07, .17, .03, "metallo", .008)
    elif nome == "mercatino":                                              # bordo a scacchi
        for k in range(nx * 2):
            if k % 2:
                B(c, -W / 2 + .25 + k * .5, y0, .052, .48, .16, .012, "carta", .003, cont=False)
    elif nome == "posta":                                                  # timbri appoggiati e bordo da busta aerea
        for k in range(nx * 3):
            x = -W / 2 + .17 + k * (W - .34) / (nx * 3 - 1)
            c.aggiungi([(x - .10, y0 - .07, .058), (x + .02, y0 - .07, .058), (x + .10, y0 + .07, .058), (x - .02, y0 + .07, .058)], [[0, 1, 2, 3]],
                       mat("vermiglio" if k % 2 else "carta"), contorno=False)
    else:                                                                  # soffitta: matitate e un binario di legno
        for s in (-1, 1):
            B(c, 0, y0 + s * .045, .056, W - .2, .022, .014, "rosato_chiaro", .003, cont=False)
        for k in range(nx * 4):
            B(c, -W / 2 + .2 + k * (W - .4) / (nx * 4 - 1), y0, .053, .05, .15, .008, "rosato_chiaro", .002, cont=False)
    # fianco davanti
    B(c, 0, -P / 2 - b + .03, -.36, W + .40, .10, .20, fi, .02)
    return c


LARGO_SFONDO, ALTO_SFONDO = 6.6, 4.4


def _rotolo(c, x, y, z, r, col, col2, M=I4):
    """Rotolo di carta visto di testa."""
    D(c, x, y, z, r, .24, col, 12, M=M)
    c.aggiungi(*toro(r * .66, .010, 12, 3), mat(col2), M=M @ T((x, y - .242, z)), contorno=False)
    D(c, x, y - .238, z, r * .34, .008, "kraft", 8, M=M, cont=False)
    D(c, x, y - .246, z, r * .20, .004, "kraft_scuro", 8, M=M, cont=False)


def sfondo(nome="bottega"):
    """Parete dietro il bancone, dritta (piano xz, davanti verso -Y), larga 6,6 e alta 4,4. In basso resta calma: lì stanno le persone."""
    c = Costruttore()
    W, A = LARGO_SFONDO, ALTO_SFONDO
    if nome == "bottega":
        c.aggiungi(*scatola(W, .1, A), mat("menta_chiara"), M=T((0, .05, A / 2)), contorno=False)
        for z in (2.86, 3.64, 4.38):
            B(c, 0, -.15, z, W, .34, .09, "kraft", .015)
        rnd = random.Random(3)
        cop = [("vermiglio", "vermiglio_scuro"), ("cobalto", "cobalto_scuro"), ("oro", "oro_scuro"), ("rosa", "rosa_scuro"), ("carta", "kraft_chiaro"), ("menta", "pino"), ("pino", "menta")]
        for j, z in enumerate((2.90, 3.68)):
            for i in range(9):
                a, b = cop[(i * 3 + j * 2) % 7]
                r = .335 - .035 * rnd.random()
                _rotolo(c, -W / 2 + .37 + i * .733, -.02, z + r + .015, r, a, b)
        for i, (a, h) in enumerate((("rosa", 2.1), ("oro", 1.75), ("cobalto", 2.3))):      # rotoli in piedi nell'angolo
            Tu(c, [(2.62 + .27 * i, -.12, 0), (2.70 + .27 * i, -.06, h)], .125, a, 10)
            Tu(c, [(2.70 + .27 * i, -.06, h), (2.7005 + .27 * i, -.0596, h + .01)], .07, "kraft_scuro", 10, cont=False)
    elif nome == "mercatino":
        c.aggiungi(*scatola(W, .1, A), mat("oro_chiaro"), M=T((0, .05, A / 2)), contorno=False)
        n = 11
        for i in range(n):                                                 # tenda a righe con la balza tonda
            x0, w = -W / 2 + W * i / n, W / n
            col = "vermiglio" if i % 2 == 0 else "carta"
            c.aggiungi([(x0, -.05, 4.4), (x0 + w, -.05, 4.4), (x0 + w, -.75, 3.35), (x0, -.75, 3.35)], [[0, 3, 2, 1]], mat(col), contorno=False)
            p = [(x0, 3.36), (x0 + w, 3.36)] + [(x0 + w / 2 + w / 2 * math.cos(rad(t)), 3.12 + .22 * math.sin(rad(t))) for t in range(0, -181, -30)]
            p = [p[1], p[0]] + p[2:][::-1]
            c.aggiungi(*prisma(p, .04), mat(col), M=T((0, -.76, 0)))
        for s in (-1, 1):
            Tu(c, [(s * 3.12, -.55, 0), (s * 3.12, -.55, 3.4)], .07, "carta", 8)
        for k in range(8):                                                 # lampadine a festone
            x = -2.8 + .8 * k
            z = 2.86 - .10 * (k % 2)
            E(c, x, -.45, z, .06, .06, .075, "carta", seg=8, an=6)
        Tu(c, [(-3.1 + .4 * k, -.45, 2.98 - .08 * (k % 2)) for k in range(16)], .012, "inchiostro", 5, cont=False)
        for x, h, col in ((2.45, .62, "menta"), (-2.55, .5, "rosa")):      # cassette
            B(c, x, -.25, h / 2, .9, .4, h, "kraft", .02)
            for q in (-.26, 0, .26):
                E(c, x + q, -.30, h + .06, .15, .14, .15, col, seg=9, an=6)
    elif nome == "posta":
        c.aggiungi(*scatola(W, .1, A), mat("azzurro_chiaro"), M=T((0, .05, A / 2)), contorno=False)
        x0, x1, z0, z1, nn, m = -3.1, 1.5, 2.55, 4.35, 7, 3
        B(c, (x0 + x1) / 2, -.02, (z0 + z1) / 2, x1 - x0, .06, z1 - z0, "azzurro_scuro", .01)
        for i in range(nn + 1):
            B(c, x0 + (x1 - x0) * i / nn, -.18, (z0 + z1) / 2, .06, .34, z1 - z0 + .06, "carta", .01)
        for j in range(m + 1):
            B(c, (x0 + x1) / 2, -.18, z0 + (z1 - z0) * j / m, x1 - x0 + .06, .35, .06, "carta", .01)
        rnd = random.Random(8)
        for i in range(nn):
            for j in range(m):
                x, z = x0 + (x1 - x0) * (i + .5) / nn, z0 + (z1 - z0) * j / m + .04
                for k in range(rnd.randint(0, 3)):                         # buste
                    B(c, x - .15 + .12 * k, -.16, z + .19, .045, .20, .34 + .06 * rnd.random(), rnd.choice(("carta", "rosa", "oro_chiaro", "kraft_chiaro", "menta")), .006, R=Ry(rnd.uniform(-10, 10)), cont=False)
        D(c, 2.35, 0, 3.55, .52, .10, "cobalto", 24)                       # orologio
        D(c, 2.35, -.098, 3.55, .43, .012, "carta", 24, cont=False)
        for k in range(12):
            a = rad(30 * k)
            D(c, 2.35 + .36 * math.sin(a), -.11, 3.55 + .36 * math.cos(a), .022, .006, "inchiostro", 6, cont=False)
        B(c, 2.28, -.122, 3.62, .035, .012, .24, "inchiostro", .004, R=Ry(-45), cont=False)
        B(c, 2.44, -.128, 3.63, .028, .012, .30, "vermiglio", .004, R=Ry(48), cont=False)
        B(c, 2.55, -.28, 1.00, .92, .50, 2.00, "vermiglio", .08)           # buca delle lettere
        B(c, 2.55, -.54, 1.62, .58, .03, .09, "inchiostro", .01, cont=False)
        B(c, 2.55, -.54, 1.05, .50, .02, .40, "carta", .02, cont=False)
        c.aggiungi(*tubo([(2.35, -.555, 1.20), (2.55, -.555, 1.02), (2.75, -.555, 1.20)], .014, 5), mat("vermiglio"), contorno=False)
        for i, col in enumerate(("cobalto", "vermiglio", "pino")):         # timbri appesi
            c.aggiungi(*tornio([(0, .12), (.10, .12), (.13, .05), (.28, .045), (.34, .075), (.40, .05), (.42, 0)], 10), mat(col), M=T((-2.75 + .42 * i, -.20, 1.95)))
        B(c, -2.33, -.18, 1.90, 1.45, .36, .08, "carta", .015)
    else:
        c.aggiungi(*scatola(W, .1, A), mat("notte"), M=T((0, .05, A / 2)), contorno=False)
        for s in (-1, 1):                                                  # travi del tetto
            B(c, s * 2.28, -.12, 3.43, .20, .22, 2.62, "ombra_2", .02, R=Ry(-s * 42))
        B(c, 0, -.06, 2.42, W, .12, .12, "ombra_2", .02)
        # abbaino col cielo della sera
        B(c, 0, -.04, 3.48, 1.75, .10, 1.55, "rosato_chiaro", .03)
        c.aggiungi(*scatola(1.45, .04, 1.25), materiale("cielo_luce", "cielo", 1.0, emis=.45), M=T((0, -.085, 3.48)), contorno=False)
        D(c, .30, -.10, 3.72, .20, .01, "carta", 18, cont=False)
        B(c, 0, -.13, 3.48, .07, .06, 1.30, "rosato_chiaro", .01)
        B(c, 0, -.13, 3.48, 1.50, .06, .07, "rosato_chiaro", .01)
        B(c, 0, -.18, 2.70, 1.95, .26, .10, "rosato_chiaro", .02)
        o = "ombra"                                                        # giocattoli in ombra
        E(c, -2.6, -.25, .42, .36, .22, .42, o, seg=10, an=7)              # orsacchiotto
        E(c, -2.6, -.28, 1.02, .30, .24, .27, o, seg=10, an=7)
        for s in (-1, 1):
            E(c, -2.6 + s * .23, -.26, 1.25, .11, .08, .11, o, seg=8, an=6)
            E(c, -2.6 + s * .10, -.50, 1.06, .025, .02, .03, "notte", seg=6, an=4, cont=False)
        E(c, -2.6, -.50, .95, .10, .06, .07, "ombra_2", seg=8, an=5, cont=False)
        c.aggiungi(*prisma([(-.55, .12), (-.40, 0), (.40, 0), (.55, .12), (.38, .06), (-.38, .06)], .30), mat(o), M=T((2.45, -.25, 0)))   # cavallo a dondolo
        Tu(c, [(2.12, -.25, .06), (2.20, -.25, .50)], .06, o, 6)
        Tu(c, [(2.78, -.25, .06), (2.70, -.25, .50)], .06, o, 6)
        E(c, 2.45, -.25, .62, .42, .18, .20, o, seg=10, an=7)
        Tu(c, [(2.15, -.25, .70), (2.0, -.25, 1.05), (1.98, -.25, 1.20)], [.15, .12, .12], o, 8)
        Tu(c, [(2.02, -.25, 1.18), (1.78, -.25, 1.02)], [.13, .08], o, 8)
        c.aggiungi(*cilindro(5, .05, 0, .14), mat(o), M=T((2.05, -.25, 1.34)))
        for k, (z, w) in enumerate(((2.55, .30), (2.80, .24), (3.02, .18))):   # cubi impilati sulla trave
            B(c, 2.0 + .04 * k, -.2, z + .02, w, w * .8, w * .8, o, .02)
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


# Render 1: tutti i modelli, di fronte, come saranno gli sprite
# ---------------------------------------------------------------------------
ORDINE = ["righe", "pallini", "stelle", "foglie", "quadri", "oro"]
FINITO = {"su": "stelle", "sud": "pallini", "est": "oro", "ovest": "righe", "nord": "quadri", "giu": "foglie"}


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEF1F4", 0.62)
    L = 16.0
    c = Costruttore()
    c.aggiungi(*scatola(60, .1, 60), materiale("vetrina", "#CDD3DA", rough=1.0), M=T((L / 2, 2.3, L / 2)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, z, k=1.0, y=1.0, R=I4):
        oggetto(pronto(c).mesh("m"), T((x, y, z)) @ R @ Sc(k, k, k))

    # 1. persone
    for i, p in enumerate(POSE_CALOGERA):
        metti(calogera(p), (.95, 2.30, 3.75, 5.20)[i], 14.0, 1.0)
    for i, p in enumerate(POSE_CORRIERE):
        metti(corriere(p), (6.60, 7.95, 9.75)[i], 14.0, 1.08)
    for i, n in enumerate(CLIENTI):
        for j, e in enumerate(ESPRESSIONI):
            x, z = .95 + 1.72 * i, 12.30 - 1.66 * j
            metti(corpo(n), x, z, 1.0)
            metti(faccia(n, e), x, z, 1.0)
    # 2. mensola con le sedici sorprese
    k = .99
    metti(mensola(), 13.35, 10.75, k)
    for i, f in enumerate(SORPRESE.values()):
        x, y, z = posto_mensola(i)
        metti(f(), 13.35 + x * k, 10.75 + z * k, k * .92, y=1.0 + y * k)
    # 3. i quattro banconi col loro fondale
    k = .56
    for i, n in enumerate(BANCONI):
        x, z0 = 2.08 + 3.95 * i, 7.12
        metti(bancone(n), x, z0, k, y=.2, R=Rx(48))
        metti(sfondo(n), x, z0 + 2.98 * math.sin(rad(48)) * k - .12, k * .91, y=.2 + 3.02 * math.cos(rad(48)) * k)
    # 4. carte piane e ritagli
    for i, n in enumerate(["cartone"] + ORDINE):
        metti(carta(n), .68 + 1.10 * i, 4.86, .98, R=Rx(90))
    for i, n in enumerate(ORDINE):
        metti(ritaglio(n), 8.95 + 1.24 * i, 4.86, 1.18, R=Rx(52))
    # 5. ostacoli
    for i, m in enumerate((marmellata(1), marmellata(2), tappetino(1), trasportatore(0), trasportatore(1))):
        metti(m, .85 + 1.32 * i, 3.45, 1.18, R=Rx(52))
    for i, n in enumerate(("colla", "matite", "spago", "forbici")):
        metti(barattolo(n), 7.60 + 1.15 * i, 3.05, 1.12, R=Rx(18))
    metti(fiocco("spento"), 12.35, 3.45, 1.18, R=Rx(52))
    metti(fiocco("acceso"), 13.80, 3.45, 1.18, R=Rx(52))
    metti(etichetta_oro(), 15.10, 2.98, 1.3)
    # 6. scatole, rocchetti, cartellini, carrellino
    G = Rx(27) @ Rz(-33)
    for i, m in enumerate((pacco(), pacco({"su": "righe", "sud": "pallini"}), pacco(FINITO, True))):
        metti(m, 1.05 + 1.75 * i, .85, 1.12, R=G)
    for i in range(4):
        metti(rocchetto(i), 6.25 + 1.40 * i, .62, 1.10)
    for i, f in enumerate((None, "stelle")):
        metti(cartellino(f), 11.72, .95 + .75 * i, 1.4, R=Rx(70))
    metti(carrellino(), 13.75, .62, 1.05, R=Rx(12))
    luce("principale", 2.0, "#FFF6E8", direzione=(0.32, 1.0, -0.42), ang=6)
    luce("riempimento", 0.7, "#E6EEFF", direzione=(-0.7, 0.8, -0.1), ang=30)
    camera(sc, (L / 2, -40, L / 2 + 40 * math.tan(rad(4))), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
INCLINA = 55                               # gradi della camera sopra il piano del bancone
OBLIQUO = .17                              # quanto si spostano di lato le altezze: così si vede anche il fianco destro


def obliquo(c, k=OBLIQUO):
    """Vista obliqua: x diminuisce con l'altezza. Le caselle restano dritte e larghe uguali."""
    c.v = [(x - k * z, y, z) for x, y, z in c.v]
    return c


def ribalta(c, x, y, gradi):
    """La scatola della casella (x, y) che si ribalta verso destra attorno allo spigolo in basso."""
    q = LATO / 2
    return c.trasforma(T((x + q, y, 0)) @ Ry(gradi) @ T((-q, 0, 0)))


def render_scena():
    """La scatola si ribalta verso destra: il suo lato nudo sta per posarsi sul ritaglio a stelle. I cartellini
    negli angoli dicono che faccia si appoggerà; restano altri due ritagli, la marmellata è nel posto peggiore."""
    sc = svuota_scena()
    mondo(sc, "#EEF2F6", 0.62)

    def piano(c, x=0, y=0, z=0, k=1.0, rz=0):                              # cose del bancone
        c = pronto(c)
        c.trasforma(T((x, y, z)) @ Rz(rz) @ Sc(k, k, k))
        return oggetto(obliquo(c).mesh("m"))

    def dritto(c, x, y, z, k=1.0, R=I4):                                   # cose viste di fronte: la fascia alta e il fondo
        return oggetto(pronto(c).mesh("m"), T((0, y, z)) @ Rx(-(INCLINA - 9)) @ T((x, 0, 0)) @ R @ Sc(k, k, k))

    c = Costruttore()
    c.aggiungi(*scatola(30, 18, .1), mat("cobalto"), M=T((0, -5.95, -.62)), contorno=False)
    oggetto(c.mesh("fondo"))
    oggetto(pronto(bancone("bottega")).mesh("bancone"))
    # fascia alta: la parete dei rotoli, Calogera, la cliente e il corriere
    yb, zb = 3.02, -.10
    dritto(sfondo("bottega"), 0, yb + .8, zb - .62)
    c = Costruttore()
    c.aggiungi(*scatola(9, .1, 2.4), mat("menta_chiara"), M=T((0, .052, -1.2)), contorno=False)
    dritto(c, 0, yb + .8, zb - .62)                                        # la parete continua dietro il bancone
    dritto(calogera("indica"), -1.62, yb, zb - .10, 1.62)
    dritto(corpo("signora"), .06, yb + .10, zb - .15, 1.42)
    dritto(faccia("signora", "attesa"), .06, yb + .10, zb - .15, 1.42)
    dritto(corriere("suona"), 1.52, yb, zb - .10, 1.42)
    # il bancone: ritagli, marmellata, barattoli, fiocco
    piano(ritaglio("stelle"), 0, 0)
    piano(ritaglio("foglie"), 2, 1)
    piano(ritaglio("oro"), -1, -2)
    piano(marmellata(1), 0, -1, rz=10)
    piano(marmellata(2), 1, 2, rz=-15)
    piano(barattolo("matite"), -2, 1, rz=10)
    piano(barattolo("colla"), 2, -1)
    piano(barattolo("spago"), -1, 2)
    piano(fiocco("spento"), 2, -2)
    # la scatola a metà capriola
    s = ribalta(pronto(pacco({"sud": "pallini", "ovest": "quadri", "giu": "righe"})), -1, 0, 27)
    oggetto(obliquo(s).mesh("scatola"))
    # cartellini: la faccia che si appoggerebbe nelle caselle accanto
    for x, y, f in ((0, 0, None), (-2, 0, "quadri"), (-1, 1, None), (-1, -1, "pallini")):
        piano(cartellino(f, .33), x + (.31 if x == 0 else -.31), y + (.31 if x == 0 or y == 1 else -.31), .02)
    # segni del ribaltone
    c = Costruttore()
    for r, a0, a1 in ((1.52, 118, 138), (1.37, 129, 149), (1.23, 141, 159)):
        pt = [(-.52 + r * math.cos(rad(a)), -.30, r * math.sin(rad(a))) for a in [a0 + (a1 - a0) * t / 6 for t in range(7)]]
        Tu(c, pt, [.008, .025, .034, .038, .034, .025, .008], "carta", 6)
    oggetto(obliquo(pronto(c)).mesh("segni"))
    # fondo: il nastro che si srotola e i pacchi in fila
    dritto(rocchetto(1), -1.95, -4.62, -.50, 1.32)
    dritto(carrellino(), 1.05, -4.55, -.50, 1.18)
    luce("sole", 1.85, "#FFF5E4", direzione=(0.42, 0.42, -1.0), ang=5)
    luce("riempimento", 0.6, "#E3ECFF", direzione=(-0.5, 0.9, -0.5), ang=30)
    U = Vector((0, math.sin(rad(INCLINA)), math.cos(rad(INCLINA))))
    N = Vector((0, -math.cos(rad(INCLINA)), math.sin(rad(INCLINA))))
    g = U * .99
    camera(sc, tuple(g + N * 40), tuple(g), orto=10.67)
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
    for n in ["cartone"] + ORDINE:
        out["carta-" + n] = lambda n=n: {"carta": carta(n)}
    for n in ORDINE:
        out["ritaglio-" + n] = lambda n=n: {"ritaglio": ritaglio(n)}
    out["scatola"] = lambda: {"scatola": pacco()}
    out["pacco-finito"] = lambda: {"pacco": pacco(FINITO), "fiocco": fiocco("annodato")}
    for s in ("spento", "acceso", "annodato"):
        out["fiocco-" + s] = lambda s=s: {"fiocco": fiocco(s)}
    out["etichetta-oro"] = lambda: {"etichetta": etichetta_oro()}
    out["cartellino"] = lambda: {"cartellino": cartellino()}
    for k in (1, 2):
        out["marmellata-%d" % k] = lambda k=k: {"marmellata": marmellata(k)}
    for n in ("colla", "matite", "spago", "forbici"):
        out["barattolo-" + n] = lambda n=n: {"barattolo": barattolo(n)}
    out["tappetino"] = lambda: {"tappetino": tappetino()}
    for k in (0, 1):
        out["trasportatore-%d" % (k + 1)] = lambda k=k: {"trasportatore": trasportatore(k)}
    for k in range(4):
        out["rocchetto-%d" % (k + 1)] = lambda k=k: {"rocchetto": rocchetto(k)}
    for p in POSE_CALOGERA:
        out["calogera-" + p.replace("_", "-")] = lambda p=p: {"calogera": calogera(p)}
    for p in POSE_CORRIERE:
        out["corriere-" + p] = lambda p=p: {"corriere": corriere(p)}
    for n in CLIENTI:
        out["cliente-" + n] = lambda n=n: {"corpo": corpo(n), "faccia_attesa": faccia(n, "attesa")}
        out["faccia-meraviglia-" + n] = lambda n=n: {"faccia_meraviglia": faccia(n, "meraviglia")}
    for n, f in SORPRESE.items():
        out["sorpresa-" + n] = lambda f=f: {"sorpresa": f()}
    out["mensola"] = lambda: {"mensola": mensola()}
    out["carrellino"] = lambda: {"carrellino": carrellino(0)}
    for n in BANCONI:
        out["bancone-" + n] = lambda n=n: {"bancone": bancone(n)}
        out["sfondo-" + n] = lambda n=n: {"sfondo": sfondo(n)}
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
