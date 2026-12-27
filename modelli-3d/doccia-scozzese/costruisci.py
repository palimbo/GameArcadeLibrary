"""
Doccia Scozzese - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera guarda verso +Y e
tutti i modelli hanno il davanti verso -Y. Origine alla base, al centro; fanno eccezione i pezzi che
girano o si agganciano: manopole (centro del mozzo), tubi (centro dell'imbocco di partenza),
soffione (centro della rosetta).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a .mesh(nome)):
    corpo(nome, variante)     -> mezzo busto senza lineamenti    faccia(nome, espressione) -> solo i lineamenti,
                                 nella stessa origine del corpo: si sovrappongono e basta
    fila(nome), faccia_fila(nome, espressione), cartello(fascia) -> la fila in accappatoio
    MANOPOLE[nome]()          TUBI[nome](parti)  parti = "tutto" | "vetro" | "ottone"
    soffione()                caldaia(posa)      lavatrice(posa)     padrona(posa)
    OGGETTI[nome]()           bagno(nome)        -> dizionario di pezzi: muro, pavimento, tenda, corridoio, vasca
    acqua(...), getto(...), vapore(...), termometro(...) servono solo alla scena: nel gioco li disegna il canvas.

Stile: facce piatte, palette «Pensione Tubi Storti», contorno verde inchiostro sottile (Solidify a
normali invertite). Il blu gelo e il rosso bollore ci sono solo nell'acqua, il verde vivo solo nella fascia.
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

# Palette «Pensione Tubi Storti»
COL = {
    "giada": "#9CCDB4", "piastrella": "#4F8F7B", "rosa": "#EDB9B4", "crema": "#FAF3E3", "zucchero": "#6F93A8",
    "ottone": "#C9983F", "lilla": "#C5B5DC", "pino": "#C99B6B", "inchiostro": "#24403C",
    "gelo": "#2E7BD6", "bollore": "#E5402F", "fascia": "#37C46B",
    # personaggi
    "becco": "#F2A03D", "barba": "#D9743A", "lana": "#F4EFE3", "latta": "#A9B8BD", "latta_scura": "#7F9197",
    "pelle_chiara": "#F2C7A5", "pelle_rosata": "#EFB597", "pelle_bruna": "#9A6444", "pelle_oliva": "#D39A6C",
    "pelle_nonna": "#F0CDB4", "muso": "#C99C86", "notte": "#2B3F4C", "capelli_bruni": "#5A3A2C", "capelli_grigi": "#C9CCCB",
    # derivati
    "contorno": "#24403C", "giada_2": "#90C3A9", "rosa_scuro": "#D98F8C", "rosa_2": "#E6ABA6", "lilla_scuro": "#9A85BD", "lilla_2": "#B9A8D3",
    "ottone_chiaro": "#E3BC6A", "ottone_scuro": "#9A7029", "pino_scuro": "#9E7347", "crema_2": "#EDE3CD", "zucchero_scuro": "#4C6C80",
    "fuga": "#7FB49A", "fuga_lilla": "#A493C0", "fuga_nave": "#CDBF9F", "marmo": "#EFEAE2", "marmo_2": "#E2DAD0", "fuga_marmo": "#CFC5B8",
    "bianco": "#FFFFFF", "bocca": "#5B2B33", "lingua": "#E58A8E", "guancia": "#E88F86", "scotta": "#DB6A57", "freddo": "#A9CBE6",
    "goccia": "#CFE6EE", "brace": "#F0A24A", "oblo": "#BFD9DC", "interno": "#5F7F7A", "spugna": "#F0CD6B", "giallo": "#F4C84E",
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


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco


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
FINITURE = {"ottone": (0.32, 0.35), "ottone_chiaro": (0.30, 0.30), "ottone_scuro": (0.4, 0.3), "latta": (0.38, 0.25), "latta_scura": (0.4, 0.25),
            "crema": (0.42, 0.0), "zucchero": (0.35, 0.0), "bianco": (0.35, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.7, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def vetro():
    """Vetro del tubo: Principled quasi trasparente, così passa uguale nel .glb."""
    if "vetro" not in _MAT:
        m = materiale("vetro", "#E9FBF6", rough=0.12)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Alpha"].default_value = 0.08
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return _MAT["vetro"]


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        c.contorna(spess)
        c.contornato = True
    return c


def velo(nome, colore, alfa, emis=0.0):
    """Materiale semitrasparente (vapore e getto della scena)."""
    if nome not in _MAT:
        m = materiale(nome, colore, rough=1.0, emis=emis)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alfa
    return _MAT[nome]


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
# Clienti: mezzi busti con la cuffia (alti circa 1,2)
# ---------------------------------------------------------------------------
CLIENTI = ["pinguino", "cuoca", "cantante", "vichingo", "nonna", "pecora", "robot", "sub"]
ESPRESSIONI = ["gelata", "beata", "bollente", "urla"]
ESPRESSIONI_DI = {n: ESPRESSIONI + (["occhi_chiusi"] if n == "sub" else []) for n in CLIENTI}

# H: superficie degli occhi; Hb: superficie della bocca; ex, ez, er: occhi; bz, bl: bocca; naso: centro e raggio
VOLTI = {
    "pinguino": dict(H=("sfera", 0, 0, .72, .36, .33, .38), ex=.125, ez=.80, er=.075, gz=.675, gx=.19, bz=.66, bl=.1, pelle="notte"),
    "cuoca": dict(H=("sfera", 0, 0, .78, .34, .30, .31), ex=.125, ez=.83, er=.066, gz=.70, gx=.215, bz=.645, bl=.105, pelle="pelle_rosata", naso=(.745, .055)),
    "cantante": dict(H=("sfera", 0, 0, .79, .28, .27, .30), ex=.115, ez=.83, er=.070, gz=.72, gx=.185, bz=.665, bl=.09, pelle="pelle_bruna", naso=(.755, .036), ciglia=True),
    "vichingo": dict(H=("sfera", 0, 0, .82, .31, .28, .28), Hb=("sfera", 0, -.07, .60, .31, .27, .27), ex=.115, ez=.87, er=.062, gz=.775, gx=.21, bz=.575, bl=.105,
                     pelle="pelle_chiara", naso=(.80, .062), ciglio="barba"),
    "nonna": dict(H=("sfera", 0, 0, .76, .27, .25, .28), ex=.105, ez=.79, er=.056, gz=.675, gx=.175, bz=.635, bl=.075, pelle="pelle_nonna", naso=(.715, .042), ciglio="capelli_grigi"),
    "pecora": dict(H=("sfera", 0, -.10, .76, .235, .25, .30), ex=.10, ez=.83, er=.062, gz=.68, gx=.155, bz=.615, bl=.075, pelle="muso"),
    "robot": dict(H=("piano", -.245), ex=.135, ez=.84, er=.072, gz=.70, gx=.215, bz=.67, bl=.125, pelle="latta"),
    "sub": dict(H=("piano", -.355), Hb=("sfera", 0, 0, .76, .28, .27, .30), Hg=("sfera", 0, 0, .76, .28, .27, .30), ex=.115, ez=.83, er=.066, gz=.645, gx=.185, bz=.60, bl=.085, pelle="pelle_oliva"),
}
# cuffia: colore, colore dei pallini, gonfiezza, quota del bordo
CUFFIE = {
    "pinguino": ("lilla", "crema", .30, .93), "cuoca": ("crema", "rosa_scuro", .40, .94), "cantante": ("giallo", "crema", .33, .95),
    "vichingo": ("zucchero", "crema", .29, .96), "nonna": ("rosa", "crema", .30, .94), "pecora": ("piastrella", "crema", .28, .96),
    "robot": ("rosa_scuro", "crema", .27, 1.0), "sub": ("lilla_scuro", "crema", .30, .95),
}


def cuffia(c, nome, M=I4):
    """Cuffia da doccia gonfia, a pallini, con il bordo arricciato e un po' più alto davanti."""
    col, pal, alta, z0 = CUFFIE[nome]
    H = VOLTI[nome]["H"] if VOLTI[nome]["H"][0] == "sfera" else VOLTI[nome].get("Hg", ("sfera", 0, 0, .8, .30, .27, .3))
    rx, ry, cy = max(H[4], .25) * 1.0, max(H[5], .24) * 1.02, H[2]
    N = M @ T((0, cy, z0)) @ Rx(-9)
    g = 1.16 if nome == "cuoca" else 1.09
    prof = [(-.02, .95), (.03, 1.0 * g), (alta * .30, 1.10 * g), (alta * .55, 1.02 * g), (alta * .78, .78 * g), (alta * .94, .42 * g), (alta, 0)]
    c.aggiungi(*tornio(prof, 14), mat(col), M=N @ Sc(rx, ry, 1))
    # bordo arricciato
    n, v, f = 24, [], []
    for dz, dr in ((-.045, .04), (-.045, .11), (.03, .10), (.03, .02)):
        for k in range(n):
            a = 2 * math.pi * k / n
            q = 1.0 + dr + (.045 if k % 2 else 0) * (1 if dr > .05 else 0)
            v.append((rx * q * math.cos(a), ry * q * math.sin(a), dz))
    for j in range(4):
        j2 = (j + 1) % 4
        f += [[j * n + k, j * n + (k + 1) % n, j2 * n + (k + 1) % n, j2 * n + k] for k in range(n)]
    c.aggiungi(v, f, mat(col), M=N)
    # pallini sulla parte davanti
    Hc = ("sfera", 0, 0, alta * .34, rx * 1.09 * g, ry * 1.09 * g, alta * .66)
    for x, z, r in ((0, .36, .040), (-.50, .33, .038), (.50, .33, .038), (-.26, .62, .036), (.27, .62, .036), (-.72, .60, .031), (.72, .60, .031), (0, .84, .032), (-.92, .30, .03), (.92, .30, .03)):
        decal(c, Hc, ellisse(r, r * .85, 8), x * rx, z * alta, pal, h=.012, M=N, anelli=(1.0,))


def braccio(c, spalla, gomito, mano, r, col, M=I4, guanto=None, dita=False):
    a, g, m = Vector(spalla), Vector(gomito), Vector(mano)
    g2 = g + (g - (a + m) / 2) * .45                                       # curva morbida che sfiora il gomito
    pti = [a * (1 - t) ** 2 + g2 * 2 * t * (1 - t) + m * t * t for t in (0, .16, .32, .45, .58, .78, 1)]
    E(c, *a, r * 1.22, r * 1.1, r * 1.12, col, seg=9, an=7, M=M)           # spalla tonda
    Tu(c, pti, [r * 1.02, r * 1.05, r, r * .96, r * .92, r * .82, r * .68], col, 7, M=M)
    d = (m - g).normalized()
    p = Vector(mano) + d * r * .6
    E(c, *p, r * 1.0, r * .85, r * 1.0, guanto or col, seg=8, an=5, M=M)
    if dita:
        lato = d.cross(Vector((0, 1, 0))).normalized()
        for a in (-1.0, -.35, .3, .95):
            q = p + lato * a * r * .75
            e = q + (d + lato * a * .35).normalized() * r * 1.55
            Tu(c, [tuple(q), tuple(e)], [r * .36, r * .28], col, 5, M=M)
        Tu(c, [tuple(p), tuple(p - lato * r * 1.9 + d * r * .5)], [r * .4, r * .3], col, 5, M=M)


def _torso(c, col, w=1.0, telo=None, M=I4):
    """Busto nudo; telo: colore dell'asciugamano annodato sul petto."""
    c.aggiungi(*tornio([(0, .34), (.14, .37), (.30, .40), (.40, .37), (.47, .27), (.52, .15), (.60, .12)], 12), mat(col), M=M @ Sc(w, .66 * min(w, 1.1), 1))
    if telo:
        c.aggiungi(*tornio([(0, .375), (.14, .405), (.27, .425), (.30, .41)], 12), mat(telo), M=M @ Sc(w, .70 * min(w, 1.1), 1))
        B(c, .13 * w, -.30 * min(w, 1.1), .25, .10, .05, .10, "crema", .015, Ry(20), M=M)


def testa(nome, M=I4, gonfia=False):
    """Testa con la cuffia, senza lineamenti, nelle stesse coordinate del mezzo busto."""
    c = Costruttore()
    v = VOLTI[nome]
    pelle = v["pelle"]
    H = v["H"] if v["H"][0] == "sfera" else v.get("Hg")
    if H:
        E(c, *H[1:], pelle, seg=14, an=10)
    if v.get("naso"):
        nz, nr = v["naso"]
        p = sup(H, 0, nz, nr * .35)
        E(c, *p, nr, nr, nr * .9, pelle, seg=8, an=6)
    if nome not in ("pinguino", "pecora", "robot"):
        for s in (-1, 1):
            E(c, s * (H[4] + .01), .02, H[3] - .02, .045, .05, .07, pelle, seg=7, an=5)
    if nome == "pinguino":
        for s in (-1, 1):
            decal(c, H, ellisse(.155, .165, 14), s * .125, .765, "crema", h=.006, anelli=(.35, .7, 1.0))
        decal(c, H, ellisse(.23, .12, 14), 0, .60, "crema", h=.004, anelli=(.35, .7, 1.0))
    elif nome == "cuoca":
        E(c, 0, -.07, .555, .19, .17, .075, pelle, seg=10, an=6)          # doppio mento
        for s in (-1, 1):
            for k in range(2):
                E(c, s * (.31 - .035 * k), -.08 - .10 * k, .90 + .012 * k, .06, .06, .055, "capelli_bruni", seg=7, an=5)
    elif nome == "cantante":
        for s in (-1, 1):
            E(c, s * .295, -.02, .66, .038, .038, .045, "ottone_chiaro", seg=6, an=5)
            Tu(c, [(s * .06, -.262, .955), (s * .19, -.225, .925), (s * .285, -.08, .88), (s * .30, .02, .80)], [.02, .034, .034, .02], "capelli_bruni", 5)
        decal(c, H, ellisse(.012, .012, 6), .125, .705, "inchiostro", h=.008, anelli=(1.0,))
    elif nome == "vichingo":
        Hb = v["Hb"]
        E(c, *Hb[1:], "barba", seg=12, an=8)
        for s in (-1, 1):
            E(c, s * .115, -.31, .715, .135, .06, .055, "barba", Ry(s * 22), seg=9, an=6)
            E(c, s * .26, -.05, .74, .09, .14, .13, "barba", seg=8, an=6)
            Tu(c, [(s * .13, -.27, .46), (s * .17, -.31, .34), (s * .16, -.33, .20)], [.075, .065, .045], "barba", 6)
            Tu(c, [(s * .163, -.325, .25), (s * .16, -.33, .215)], .062, "ottone", 7, cont=False)
            E(c, s * .16, -.335, .15, .045, .045, .06, "barba", seg=6, an=4)
    elif nome == "nonna":
        for k, a in enumerate((-78, -47, -16, 16, 47, 78)):               # bigodini sotto il bordo della cuffia
            x, y = .285 * math.sin(rad(a)), -.265 * math.cos(rad(a))
            z = .915 - .035 * (abs(a) > 60)
            t = Vector((math.cos(rad(a)), math.sin(rad(a)), 0)) * .066
            Tu(c, [tuple(Vector((x, y, z)) - t), tuple(Vector((x, y, z)) + t)], .048, "capelli_grigi", 7)
            Tu(c, [tuple(Vector((x, y - .004, z)) - t * .5), tuple(Vector((x, y - .004, z)) + t * .5)], .055, "lilla_scuro", 7, cont=False)
        for s in (-1, 1):                                                  # occhiali tondi
            c.aggiungi(*toro(.082, .011, 14, 5), mat("ottone"), M=T((s * .105, -.262, .79)) @ Rz(s * 18), contorno=False)
        Tu(c, [(-.026, -.288, .80), (0, -.296, .81), (.026, -.288, .80)], .010, "ottone", 5, cont=False)
    elif nome == "pecora":
        for s in (-1, 1):
            E(c, s * .30, -.05, .80, .12, .035, .055, pelle, Ry(s * 22), seg=8, an=5)
        palle = [(0, -.24, .985, .085), (-.12, -.20, .965, .085), (.12, -.20, .965, .085), (-.21, -.02, .93, .10), (.21, -.02, .93, .10)]
        if gonfia:
            palle += [(-.27, .02, .66, .17), (.27, .02, .66, .17), (-.23, .0, 1.0, .13), (.23, .0, 1.0, .13), (0, -.23, 1.0, .12)]
        else:
            palle += [(-.20, .06, .64, .13), (.20, .06, .64, .13)]
        for x, y, z, r in palle:
            c.aggiungi(*ico(1), mat("lana"), M=T((x, y, z)) @ Sc(r, r, r))
        for s in (-1, 1):                                                  # narici
            decal(c, H, ellisse(.014, .010, 6), s * .035, .685, "inchiostro", h=.008, gira=s * 25, anelli=(1.0,))
    elif nome == "robot":
        B(c, 0, 0, .80, .58, .48, .46, "latta", .05)
        B(c, 0, -.225, .84, .47, .03, .20, "latta_scura", .012, cont=False)
        for s in (-1, 1):
            Tu(c, [(s * .28, 0, .80), (s * .36, 0, .80)], .075, "ottone", 8)
            for z in (.62, .98):
                E(c, s * .24, -.24, z, .018, .012, .018, "latta_scura", seg=6, an=4, cont=False)
        Tu(c, [(0, 0, .50), (0, 0, .60)], .12, "latta_scura", 10)
    elif nome == "sub":
        p = [(-.235, .02), (-.215, .10), (-.13, .125), (.13, .125), (.215, .10), (.235, .02), (.20, -.08), (.10, -.095), (.055, -.055),
             (-.055, -.055), (-.10, -.095), (-.20, -.08)]
        c.aggiungi(*prisma([(x * 1.06, z * 1.12) for x, z in p], .17), mat("becco"), M=T((0, -.245, .835)))
        c.aggiungi(*prisma([(x * .9, z * .86) for x, z in p], .03), mat("oblo"), M=T((0, -.335, .835)), contorno=False)
        E(c, 0, -.29, .755, .062, .07, .062, "becco", seg=8, an=6)
        c.aggiungi(*toro(.285, .022, 18, 5), mat("inchiostro"), M=T((0, 0, .84)) @ Rx(90) @ Sc(1, 1, .97), contorno=False)
        Tu(c, [(.20, -.27, .575), (.30, -.21, .575), (.345, -.12, .66), (.355, -.10, .85), (.365, -.08, 1.12)], .034, "becco", 7)
        Tu(c, [(.363, -.082, 1.06), (.367, -.078, 1.15)], .042, "inchiostro", 7, cont=False)
        E(c, .185, -.275, .575, .035, .03, .042, "inchiostro", seg=7, an=5, cont=False)
    if nome == "robot":
        Tu(c, [(0, .02, 1.2), (0, .02, 1.36)], .012, "latta_scura", 5)
        E(c, 0, .02, 1.37, .035, .035, .035, "ottone_chiaro", seg=7, an=5)
    cuffia(c, nome)
    if nome == "vichingo":
        for s in (-1, 1):
            Tu(c, [(s * .27, -.02, 1.05), (s * .40, -.03, 1.07), (s * .47, -.04, 1.16), (s * .47, -.05, 1.27)], [.065, .058, .040, .008], "crema", 6)
            Tu(c, [(s * .275, -.02, 1.05), (s * .32, -.024, 1.055)], .075, "ottone", 7, cont=False)
    if M != I4:
        c.trasforma(M)
    return c


def corpo(nome, variante="normale"):
    """Mezzo busto completo (testa compresa), senza lineamenti. variante: «gonfia» solo per la pecora."""
    c = Costruttore()
    v = VOLTI[nome]
    p = v["pelle"]
    if nome == "pinguino":
        E(c, 0, 0, .30, .43, .35, .44, "notte", seg=14, an=10)
        decal(c, ("sfera", 0, 0, .30, .43, .35, .44), ellisse(.30, .27, 16), 0, .27, "crema", h=.008, anelli=(.3, .6, .85, 1.0))
        for s in (-1, 1):
            E(c, s * .43, -.06, .32, .075, .13, .27, "notte", Ry(-s * 28), seg=8, an=7)
        # la base del busto resta piatta
        c.v = [(x, y, max(z, 0.0)) for x, y, z in c.v]
    elif nome == "cuoca":
        _torso(c, p, 1.24, "rosa")
        braccio(c, (-.42, 0, .38), (-.60, -.10, .16), (-.34, -.36, .22), .105, p)
        braccio(c, (.42, 0, .38), (.62, -.08, .22), (.57, -.20, .50), .105, p)
        Tu(c, [(.57, -.25, .40), (.575, -.25, .95)], .022, "pino", 6)          # cucchiaio di legno per grattarsi la schiena
        E(c, .577, -.26, 1.02, .075, .03, .10, "pino", seg=9, an=6)
    elif nome == "cantante":
        _torso(c, p, .92, "lilla")
        braccio(c, (.31, 0, .40), (.52, -.06, .52), (.56, -.12, .80), .068, p, dita=True)
        braccio(c, (-.31, 0, .39), (-.46, -.08, .15), (-.17, -.34, .30), .068, p)
    elif nome == "vichingo":
        _torso(c, p, 1.22)
        for s in (-1, 1):
            braccio(c, (s * .43, 0, .38), (s * .58, -.10, .12), (s * .30, -.33, .10), .11, p)
            for x, y, z, a in ((.40, -.10, .50, 20), (.50, -.06, .46, 45), (.55, -.12, .36, 70), (.46, -.14, .42, 40)):   # spalle pelose
                c.aggiungi(*cilindro(5, .035, 0, .10), mat("barba"), M=T((s * x, y, z)) @ Ry(s * a) @ Rx(20), contorno=False)
    elif nome == "nonna":
        _torso(c, p, .80, "giallo")
        for s in (-1, 1):
            braccio(c, (s * .27, 0, .39), (s * .40, -.08, .14), (s * .10, -.31, .27), .058, p)
        c.aggiungi(*toro(.15, .028, 12, 6), mat("crema"), M=T((0, -.03, .50)) @ Rx(70), contorno=False)   # filo di perle
    elif nome == "pecora":
        g = variante == "gonfia"
        k = 1.28 if g else 1.0
        E(c, 0, 0, .26, .36 * k, .28 * k, .32, "lana", seg=10, an=7)
        r0 = .155 * k
        for x, y, z in ((-.30, -.08, .12), (-.33, -.05, .33), (-.18, -.22, .23), (0, -.27, .12), (0, -.26, .35), (.18, -.22, .23),
                        (.30, -.08, .12), (.33, -.05, .33), (-.18, -.12, .46), (.18, -.12, .46)):
            c.aggiungi(*ico(1), mat("lana"), M=T((x * k, y * k, max(z * (.82 if g and z > .3 else 1), r0 * .8))) @ Rz(x * 90) @ Sc(r0, r0, r0))
        for s in (-1, 1):
            Tu(c, [(s * .30 * k, -.22 * k, .30), (s * .20 * k, -.38 * k, .37)], .05, "muso", 7)
            E(c, s * .185 * k, -.41 * k, .385, .055, .05, .055, "inchiostro", seg=7, an=5)
        c.v = [(x, y, max(z, 0.0)) for x, y, z in c.v]
    elif nome == "robot":
        B(c, 0, 0, .255, .80, .52, .51, "latta", .06)
        D(c, 0, -.25, .26, .19, .05, "ottone", 18)
        D(c, 0, -.295, .26, .155, .012, "crema", 18, cont=False)
        for k in range(8):
            a = rad(45 * k)
            D(c, .12 * math.sin(a), -.306, .26 + .12 * math.cos(a), .014, .006, "inchiostro", 6, cont=False)
        B(c, .035, -.318, .30, .022, .012, .13, "inchiostro", .004, Ry(35), cont=False)
        D(c, 0, -.306, .26, .025, .022, "ottone_scuro", 8, cont=False)
        for s in (-1, 1):
            E(c, s * .43, 0, .40, .10, .11, .11, "ottone", seg=9, an=6)
            Tu(c, [(s * .45, 0, .38), (s * .56, -.05, .24), (s * .50, -.22, .14), (s * .40, -.34, .16)], .05, "latta_scura", 7)
            for d in (-1, 1):
                Tu(c, [(s * .40, -.34, .16), (s * .36 + d * .05, -.38, .20), (s * .34 + d * .025, -.40, .27)], [.035, .03, .02], "ottone", 5)
            for z in (.06, .45):
                E(c, s * .34, -.262, z, .018, .012, .018, "latta_scura", seg=6, an=4, cont=False)
    elif nome == "sub":
        _torso(c, p, .98)
        for s in (-1, 1):
            braccio(c, (s * .34, 0, .39), (s * .50, -.08, .14), (s * .27, -.32, .10), .078, p)
    c.unisci(testa(nome, gonfia=variante == "gonfia"))
    return c


def _denti_stretti(c, H, z, l, h=.012):
    """Bocca che batte i denti."""
    a = l * .56
    q = [(-l, -a * .7), (-l * .8, -a), (l * .8, -a), (l, -a * .7), (l, a * .7), (l * .8, a), (-l * .8, a), (-l, a * .7)]
    decal(c, H, q, 0, z, "inchiostro", h)
    decal(c, H, [(u * .86, w * .78) for u, w in q], 0, z, "bianco", h + .006)
    n = 8
    tratto(c, H, [(-l * .84 + l * 1.68 * i / n, z + (.013 if i % 2 else -.013)) for i in range(n + 1)], .006, h=h + .012, lati=4)
    for x in (-.42, 0, .42):
        tratto(c, H, [(x * l, z - a * .74), (x * l, z + a * .74)], .0045, h=h + .010, lati=4)


def _becco(c, apre):
    """Becco del pinguino: apre = 0 chiuso, 1 spalancato."""
    y, z = -.30, .685
    if apre > .3:
        E(c, 0, y - .02, z - .05 * apre, .085, .06, .035 + .075 * apre, "bocca", seg=10, an=7, cont=False)
        E(c, 0, y - .07, z - .085 * apre - .01, .05, .05, .025, "lingua", seg=8, an=5, cont=False)
    E(c, 0, y - .06, z + .015 + .03 * apre, .115, .15, .042, "becco", Rx(-22 * apre), seg=10, an=7)
    E(c, 0, y - .04, z - .025 - .13 * apre, .092, .12, .032, "becco", Rx(26 * apre), seg=10, an=6)


def faccia(nome, espr="beata"):
    """Solo i lineamenti (occhi, sopracciglia, bocca, guance, brina o sudore), da sovrapporre a corpo(nome)."""
    c = Costruttore()
    v = VOLTI[nome]
    H, Hb = v["H"], v.get("Hb", v["H"])
    Hg = v.get("Hg", H)
    ex, ez, er, bz, bl = v["ex"], v["ez"], v["er"], v["bz"], v["bl"]
    cig = v.get("ciglio", "inchiostro")
    robot = nome == "robot"
    # --- guance ---
    gc = {"gelata": "freddo", "bollente": "scotta", "urla": "guancia"}.get(espr, "guancia")
    kg = {"bollente": 1.3, "gelata": 1.1}.get(espr, 1.0) * (1.2 if nome == "cuoca" else 1.0)
    if espr != "occhi_chiusi":
        for s in (-1, 1):
            decal(c, Hg, ellisse(.052 * kg, .036 * kg, 9), s * v["gx"], v["gz"], gc, h=.013 if nome == "pinguino" else .005)
    if v.get("naso") and espr in ("gelata", "bollente"):
        nz, nr = v["naso"]
        p = sup(H, 0, nz, nr * .35)
        E(c, p.x, p.y - nr * .25, p.z, nr * .86, nr * .86, nr * .78, gc, seg=8, an=6, cont=False)
        if espr == "gelata":                                               # il ghiacciolo sotto il naso
            c.aggiungi(*cilindro(5, .016, 0, .07), mat("goccia"), M=T((0, p.y - nr * .7, p.z - nr * .8 - .03)) @ Rx(180), contorno=False)
    # --- occhi ---
    for s in (-1, 1):
        x = s * ex
        if espr in ("gelata", "urla"):
            k = 1.25 if espr == "urla" else 1.08
            decal(c, H, ellisse(er * k * 1.12, er * k * 1.27, 14), x, ez, "inchiostro", h=.009)
            decal(c, H, ellisse(er * k * .97, er * k * 1.12, 14), x, ez, "bianco", h=.014)
            pr = er * (.34 if espr == "urla" else .42)
            decal(c, H, ellisse(pr, pr * 1.1, 9), x * (.93 if espr == "urla" else .85), ez - (.012 if espr == "gelata" else 0), "inchiostro", h=.022, anelli=(1.0,))
            if v.get("ciglia"):
                for a in (30, 58, 86):
                    q = 180 - a if s < 0 else a
                    e0, e1 = er * k * 1.1, er * k * 1.1 + .045
                    tratto(c, H, [(x + e0 * math.cos(rad(q)), ez + e0 * 1.12 * math.sin(rad(q))), (x + e1 * math.cos(rad(q)), ez + e1 * 1.12 * math.sin(rad(q)))], .007, lati=4)
        elif espr == "beata":
            tratto(c, H, arco(x, ez - er * .35, er * 1.05, er * .95, 165, 15, 8), .0135)
            if v.get("ciglia"):
                for a in (25, 55):
                    q = 180 - a if s < 0 else a
                    a0 = (x + er * 1.05 * math.cos(rad(q)), ez - er * .35 + er * .95 * math.sin(rad(q)))
                    tratto(c, H, [a0, (a0[0] + s * .038, a0[1] + .022)], .007, lati=4)
        elif espr == "occhi_chiusi":
            tratto(c, H, arco(x, ez + er * .3, er * 1.0, er * .6, 195, 345, 7), .013)
        else:                                                              # bollente: strizzati, > <
            tratto(c, H, [(x + s * er * .95, ez + er * .75), (x - s * er * .75, ez), (x + s * er * .95, ez - er * .75)], .0145)
            if v.get("ciglia"):
                tratto(c, H, [(x + s * er * .95, ez + er * .75), (x + s * (er * .95 + .04), ez + er * .75 + .03)], .007, lati=4)
        # --- sopracciglia ---
        if nome not in ("pinguino", "sub") and espr != "occhi_chiusi":
            top = ez + er * {"gelata": 1.75, "urla": 1.95, "beata": 1.35, "bollente": 1.35}[espr]
            inc = {"gelata": .028, "urla": .022, "beata": .0, "bollente": -.034}[espr]
            if robot:
                top = min(top, .985)
            elif H[0] == "sfera":
                top = min(top, CUFFIE[nome][3] - .02)
            sp = .018 if nome == "vichingo" else .012
            if not robot:
                tratto(c, H, [(x + s * er * .95, top - inc), (x, top + .012), (x - s * er * .75, top + inc)], sp, cig, h=.016)
    # --- bocca ---
    if nome == "pinguino":
        _becco(c, {"gelata": .12, "beata": 0.0, "bollente": .45, "urla": 1.0}[espr])
    elif espr == "gelata":
        _denti_stretti(c, Hb, bz, bl * 1.05)
    elif espr == "beata":
        q = ellisse(bl, bl * .85, 11, 180, 360) + [(bl * .5, -.008), (0, -.014), (-bl * .5, -.008)]
        decal(c, Hb, q, 0, bz + bl * .35, "bocca", h=.012)
        decal(c, Hb, ellisse(bl * .52, bl * .24, 9), 0, bz - bl * .24, "lingua", h=.018)
        if v.get("ciglia"):
            tratto(c, Hb, arco(0, bz + bl * .35, bl, bl * .85, 180, 360, 9), .012, "rosa_scuro", h=.014)
    elif espr == "occhi_chiusi":
        tratto(c, Hb, arco(0, bz + .025, bl * .6, bl * .4, 200, 340, 6), .011)
    elif espr == "bollente":
        q = ellisse(bl * .95, bl * .60, 14)
        decal(c, Hb, q, 0, bz, "bocca", h=.012)
        decal(c, Hb, [(-bl * .7, bl * .12), (bl * .7, bl * .12), (bl * .55, bl * .46), (-bl * .55, bl * .46)], 0, bz, "bianco", h=.018, anelli=(1.0,))
        # lingua di fuori, dal caldo
        p = [sup(Hb, 0, bz - bl * .15, .02), sup(Hb, 0, bz - bl * .55, .035), sup(Hb, 0, bz - bl * 1.05, .035)]
        c.aggiungi(*tubo(p, [bl * .34, bl * .38, bl * .26], 7), mat("lingua"), contorno=False)
    else:                                                                  # urla
        a = {"vichingo": 1.35, "robot": 1.05, "nonna": 1.45, "pecora": 1.35}.get(nome, 1.30)
        bl = bl * {"robot": 1.1, "pecora": 1.25}.get(nome, 1.15)
        z = bz - bl * (.0 if robot else .10)
        decal(c, Hb, ellisse(bl * 1.05, bl * a, 16), 0, z, "bocca", h=.014)
        decal(c, Hb, [(-bl * .72, bl * a * .48), (bl * .72, bl * a * .48), (bl * .5, bl * a * .82), (0, bl * a * .92), (-bl * .5, bl * a * .82)], 0, z, "bianco", h=.020, anelli=(1.0,))
        decal(c, Hb, ellisse(bl * .62, bl * a * .38, 10), 0, z - bl * a * .5, "lingua", h=.020)
        if v.get("ciglia"):
            tratto(c, Hb, ellisse(bl * 1.05, bl * a, 16, 0, 359, 0, z), .012, "rosa_scuro", h=.016)
    # --- gocce di sudore ---
    if espr == "bollente":
        for x, z, k in ((-.30, .90, 1.0), (.33, .80, 1.15), (-.35, .70, .8)):
            x *= H[4] / .28 if H[0] == "sfera" else 1.08
            prof = [(-.034, 0), (-.026, .018), (-.006, .026), (.014, .018), (.052, 0)]
            c.aggiungi(*tornio(prof, 7), mat("goccia"), M=T((x, -.25, z)) @ Sc(k, k, k), contorno=False)
    return c


# ---------------------------------------------------------------------------
# La fila in accappatoio
# ---------------------------------------------------------------------------
M_FILA = T((0, .0, .50)) @ Sc(.92, .92, .92)      # dove va la testa del mezzo busto sull'accappatoio


def accappatoio():
    """La sagoma comune: accappatoio, cintura, ciabatte e mani che reggono il cartello."""
    c = Costruttore()
    c.aggiungi(*tornio([(.10, .335), (.14, .345), (.50, .27), (.66, .275), (.84, .29), (.96, .22), (1.02, .13)], 12), mat("crema"), M=Sc(1, .75, 1))
    c.aggiungi(*tornio([(.50, .292), (.57, .292)], 12), mat("rosa"), M=Sc(1, .77, 1))
    Tu(c, [(-.02, -.10, 1.04), (-.12, -.215, .92), (-.05, -.235, .74), (.04, -.225, .60)], .035, "rosa", 6, cont=False)
    Tu(c, [(.02, -.10, 1.04), (.12, -.215, .92), (.06, -.23, .74)], .035, "rosa", 6, cont=False)
    for s in (-1, 1):
        Tu(c, [(s * .22, 0, .88), (s * .36, -.05, .68), (s * .33, -.22, .56)], [.095, .10, .085], "crema", 8)
        Tu(c, [(s * .345, -.17, .58), (s * .325, -.24, .55)], .092, "rosa", 8, cont=False)
        E(c, s * .315, -.29, .54, .055, .05, .06, "pelle_chiara", seg=7, an=5)
        E(c, s * .13, -.08, .05, .10, .17, .055, "lilla", seg=9, an=6)
    c.v = [(x, y, max(z, 0.0)) for x, y, z in c.v]
    return c


def fila(nome):
    c = accappatoio()
    c.unisci(testa(nome, M=M_FILA))
    return c


def faccia_fila(nome, espr="beata"):
    return faccia(nome, espr).trasforma(M_FILA)


def cartello(fascia=(46, 60)):
    """Cartello con il termometro; fascia = (da, a) in gradi di pensione, None per il cartello vuoto."""
    c = Costruttore()
    B(c, 0, -.36, .56, .60, .03, .46, "pino", .012)
    B(c, 0, -.378, .56, .54, .014, .40, "crema", .008, cont=False)
    x0, l = -.20, .42
    Tu(c, [(x0, -.392, .55), (x0 + l, -.392, .55)], .050, "inchiostro", 8, cont=False)
    E(c, x0 - .015, -.392, .55, .068, .05, .068, "inchiostro", seg=10, an=6, cont=False)
    Tu(c, [(x0, -.410, .55), (x0 + l - .008, -.410, .55)], .039, "bianco", 8, cont=False)
    E(c, x0 - .015, -.408, .55, .052, .05, .052, "bianco", seg=10, an=6, cont=False)
    for k in range(5):
        B(c, x0 + .05 + k * .09, -.389, .645, .012, .008, .05 if k % 2 == 0 else .03, "inchiostro", .002, cont=False)
    if fascia:
        a, b = (x0 + .04 + (l - .05) * g / 100 for g in fascia)
        Tu(c, [(a, -.416, .55), (b, -.416, .55)], .046, "fascia", 8, cont=False)
    return c


FASCE = {"pinguino": (10, 28), "cuoca": (72, 90), "cantante": (60, 78), "vichingo": (0, 26), "nonna": (46, 60), "pecora": (40, 58), "robot": (30, 48), "sub": (30, 48)}


# ---------------------------------------------------------------------------
# Manopole: larghe 2,2, viste di fronte, origine al centro del mozzo
# ---------------------------------------------------------------------------
def _punta(c, y, z, k=1.0):
    """Freccia che segna dove punta la manopola."""
    c.aggiungi(*prisma([(-.10 * k, -.07 * k), (.10 * k, -.07 * k), (0, .12 * k)], .03), mat("inchiostro"), M=T((0, y, z)), contorno=False)


def _pomello(c, r=.36, y=-.28):
    """Pomello di ceramica con il filetto d'ottone."""
    D(c, 0, y, 0, r * 1.16, .10, "ottone_chiaro", 20)
    E(c, 0, y - .09, 0, r, .13, r, "crema", seg=18, an=8)


def manopola():
    """Manopola d'ottone a cinque razze arrotondate; la razza con la freccia ha la punta di ceramica."""
    c = Costruttore()
    D(c, 0, .0, 0, .46, .30, "ottone_scuro", 20, r2=.40)
    for k in range(5):
        M = Ry(72 * k)
        pti = [(0, -.17, .20), (0, -.18, .45), (0, -.18, .66), (0, -.18, .80)]
        c.aggiungi(*tubo(pti, [.21, .135, .13, .16], 10), mat("ottone"), M=M)
        E(c, 0, -.19, .885, .225, .20, .215, "crema" if k == 0 else "ottone", seg=14, an=9, M=M)
        c.aggiungi(*tornio([(.70, .175), (.76, .195), (.80, .175)], 12), mat("ottone_chiaro"), M=M @ T((0, -.18, 0)), contorno=False)
        if k:
            E(c, -.07, -.36, .94, .05, .03, .035, "ottone_chiaro", seg=7, an=5, cont=False, M=M)
    _punta(c, -.385, .885, 1.05)
    _pomello(c)
    _punta(c, -.515, .02, 1.25)
    return c


def timone():
    """Timone di pino con otto impugnature."""
    c = Costruttore()
    c.aggiungi(*toro(.66, .10, 32, 8), mat("pino"), M=T((0, -.16, 0)))
    c.aggiungi(*toro(.66, .035, 32, 6), mat("ottone"), M=T((0, -.255, 0)), contorno=False)
    for k in range(8):
        M = Ry(45 * k)
        c.aggiungi(*tornio([(.15, .05), (.55, .055), (.76, .055), (.80, .075), (.92, .082), (1.04, .065), (1.10, .03)], 8), mat("crema" if k == 0 else "pino_scuro"), M=M @ T((0, -.16, 0)))
    _pomello(c, .24, -.18)
    _punta(c, -.415, .0, .95)
    _punta(c, -.29, .66, .75)
    return c


def ciambella():
    """Ciambella glassata: un morso segna la direzione, con la freccia di zucchero."""
    c = Costruttore()
    c.aggiungi(*toro(.70, .36, 30, 10), mat("pino"), M=T((0, -.20, 0)) @ Sc(1, .75, 1))
    # glassa con il bordo a onde
    n, v, f = 40, [], []
    prof = ((-.98, .22), (-.85, .55), (-.52, .86), (0, 1.0), (.52, .86), (.85, .55), (.98, .22))
    for i in range(n):
        a = 2 * math.pi * i / n
        w = .02 * math.sin(a * 7) + .015 * math.sin(a * 11)
        for u, h in prof:
            q = .70 + u * (.33 + (w if abs(u) > .9 else 0))
            v.append((q * math.cos(a), -.21 - .33 * h, q * math.sin(a)))
    m = len(prof)
    for i in range(n):
        for j in range(m - 1):
            i2 = (i + 1) % n
            f.append([i * m + j, i2 * m + j, i2 * m + j + 1, i * m + j + 1])
    c.aggiungi(v, f, mat("rosa"), contorno=False)
    rnd = random.Random(4)
    for k in range(34):
        a, q = 360 * k / 34 + rnd.uniform(-4, 4), rnd.uniform(.50, .90)
        if abs((a + 180) % 360 - 180) < 16:
            continue
        x, z = q * math.sin(rad(a)), q * math.cos(rad(a))
        B(c, x, -.21 - .33 * math.sqrt(max(0, 1 - ((q - .70) / .36) ** 2)) - .005, z, .035, .03, .12, ("crema", "giallo", "lilla_scuro", "piastrella")[k % 4], .012, Ry(rnd.uniform(0, 180)), cont=False)
    E(c, 0, -.49, .71, .20, .09, .20, "crema", seg=14, an=7)
    _punta(c, -.585, .705, 1.1)
    D(c, 0, -.02, 0, .30, .14, "ottone", 16)
    return c


def girasole():
    """Girasole: due giri di petali e il cuore a semi."""
    c = Costruttore()
    for giro, (n, r, l, w, y, col) in enumerate(((14, .74, .36, .15, -.10, "ottone"), (14, .66, .36, .15, -.17, "giallo"))):
        for k in range(n):
            M = Ry(360 * (k + .5 * giro) / n)
            primo = giro == 1 and k == 0
            E(c, 0, y, r, w, .05, l, "crema" if primo else col, seg=7 if giro else 6, an=5, M=M)
    D(c, 0, -.10, 0, .50, .20, "pino_scuro", 20)
    E(c, 0, -.27, 0, .43, .10, .43, "capelli_bruni", seg=18, an=8, cont=False)
    H = ("sfera", 0, -.27, 0, .43, .10, .43)
    for k in range(26):                                                    # semi a spirale, come nei girasoli veri
        q, a = .36 * math.sqrt((k + .5) / 26), rad(137.5 * k)
        p = sup(H, q * math.cos(a), q * math.sin(a), .004)
        E(c, *p, .034, .018, .034, "ottone", seg=5, an=4, cont=False)
    _punta(c, -.235, .84, .85)
    return c


def volante():
    """Volante da corsa d'epoca: corona inchiostro, tre razze d'ottone, clacson di ceramica."""
    c = Costruttore()
    c.aggiungi(*toro(.98, .115, 36, 9), mat("inchiostro"), M=T((0, -.18, 0)))
    for a in (90, 210, 330):
        M = Ry(a - 90 + 180)
        B(c, 0, -.15, .56, .20, .07, .80, "ottone", .025, M=M)
        for z in (.48, .66):
            D(c, 0, -.182, z, .052, .012, "ottone_scuro", 10, cont=False, M=M)
    for k in range(-1, 2):
        c.aggiungi(*tornio([(-.075, .118), (-.07, .124), (.07, .124), (.075, .118)], 10), mat("crema"), M=Ry(k * 11) @ T((0, -.18, .98)) @ Ry(90), contorno=False)
    _pomello(c, .30, -.16)
    _punta(c, -.395, .02, 1.2)
    return c


def rosone():
    """Piastra fissa dietro la manopola: tacche, un fiocco dalla parte del freddo e bollicine da quella del caldo."""
    c = Costruttore()
    D(c, 0, 0, 0, 1.26, .05, "crema", 40, r2=1.23)
    c.aggiungi(*toro(1.24, .03, 40, 6), mat("ottone"), M=T((0, -.04, 0)), contorno=False)
    for k in range(-6, 7):
        if abs(k) == 6:
            continue
        B(c, 0, -.056, 1.155, .022, .01, .10 if k % 3 == 0 else .055, "inchiostro", .003, cont=False, M=Ry(k * 20))
    M = Ry(-128) @ T((0, -.056, 1.10)) @ Ry(128)
    for a in (0, 60, 120):
        B(c, 0, 0, 0, .018, .012, .15, "zucchero_scuro", .003, Ry(a), cont=False, M=M)
    M = Ry(128) @ T((0, -.056, 1.10)) @ Ry(-128)
    for x, z, r in ((-.03, -.03, .04), (.045, .0, .03), (0, .055, .025)):
        D(c, x, 0, z, r, .012, "rosa_scuro", 10, cont=False, M=M)
    return c


MANOPOLE = {"manopola": manopola, "timone": timone, "ciambella": ciambella, "girasole": girasole, "volante": volante}


# ---------------------------------------------------------------------------
# Tubi di vetro: larghi 0,5; imbocco di partenza nell'origine, l'acqua sale verso +Z
# ---------------------------------------------------------------------------
R_VETRO, R_RACC = .185, .25
RAGGIO_CURVA = .5


def _fascia_tubo(pti, r, col, lati=14):
    """Solo la superficie laterale, senza tappi."""
    v, f = tubo(pti, r, lati)
    return v, f[:-2]


def _raccordo(c, M):
    """Mezzo raccordo d'ottone: due pezzi vicini formano l'anello intero."""
    c.aggiungi(*tornio([(-.001, .21), (0, R_RACC), (.055, R_RACC), (.075, .222), (.115, .222), (.125, .19)], 14), mat("ottone"), M=M)
    c.aggiungi(*tornio([(.076, .226), (.10, .226)], 14), mat("ottone_chiaro"), M=M, contorno=False)


def _riflesso(c, pti, lato=-1):
    """Filo bianco sul davanti del vetro."""
    c.aggiungi(*tubo(pti, .014, 5), materiale("riflesso", "#FFFFFF", rough=.3, emis=.6), contorno=False)


def _bordo(c, pti):
    """Filo scuro lungo il profilo del vetro: il tubo resta leggibile su ogni muro."""
    c.aggiungi(*tubo(pti, .010, 4), mat("contorno"), contorno=False)


def tubo_dritto(parti="tutto", l=1.0):
    c = Costruttore()
    if parti != "ottone":
        v, f = _fascia_tubo([(0, 0, .02), (0, 0, l - .02)], R_VETRO, None)
        c.aggiungi(v, f, vetro(), contorno=False)
        for s in (-1, 1):
            _bordo(c, [(s * R_VETRO, 0, .05), (s * R_VETRO, 0, l - .05)])
        _riflesso(c, [(-.105, -.155, .17), (-.105, -.155, l - .17)])
        _riflesso(c, [(-.06, -.177, .22), (-.06, -.177, min(.36, l - .2))])
    if parti != "vetro":
        _raccordo(c, I4)
        _raccordo(c, T((0, 0, l)) @ Rx(180))
    return c


def _arco_curva(R=RAGGIO_CURVA, n=9, dr=0.0, y=0.0, a0=0, a1=90):
    """Punti della curva: da (0, 0, 0) verso l'alto a (R, 0, R) verso destra."""
    out = []
    for i in range(n):
        a = rad(a0 + (a1 - a0) * i / (n - 1))
        out.append((R - (R + dr) * math.cos(a), y, (R + dr) * math.sin(a)))
    return out


def tubo_curva(parti="tutto"):
    """Curva a 90 gradi: entra dal basso, esce a destra. Le altre si ottengono girandola."""
    c = Costruttore()
    if parti != "ottone":
        v, f = _fascia_tubo(_arco_curva(), R_VETRO, None)
        c.aggiungi(v, f, vetro(), contorno=False)
        for s in (-1, 1):
            _bordo(c, _arco_curva(dr=s * R_VETRO, a0=6, a1=84))
        _riflesso(c, _arco_curva(dr=.105, y=-.155, n=7, a0=20, a1=70))
    if parti != "vetro":
        _raccordo(c, I4)
        _raccordo(c, T((.5, 0, .5)) @ Ry(-90))
    return c


def volantino(c, M=I4, r=.20):
    """Volantino della valvola, visto di fronte."""
    c.aggiungi(*toro(r, .032, 16, 6), mat("rosa_scuro"), M=M)
    for a in (0, 60, 120):
        Tu(c, [(-r, 0, 0), (r, 0, 0)], .020, "ottone_chiaro", 5, M=M @ Ry(a), cont=False)
    D(c, 0, .03, 0, .062, .075, "ottone", 10, M=M)


def tubo_valvola(parti="tutto"):
    """Pezzo dritto con la camicia d'ottone e il volantino: due spie di vetro lasciano vedere l'acqua."""
    c = Costruttore()
    if parti != "ottone":
        v, f = _fascia_tubo([(0, 0, .02), (0, 0, .98)], R_VETRO, None)
        c.aggiungi(v, f, vetro(), contorno=False)
        for s in (-1, 1):
            _bordo(c, [(s * R_VETRO, 0, .05), (s * R_VETRO, 0, .95)])
        for z in (.16, .72):
            _riflesso(c, [(-.105, -.155, z + .02), (-.105, -.155, z + .10)])
    if parti != "vetro":
        _raccordo(c, I4)
        _raccordo(c, T((0, 0, 1)) @ Rx(180))
        c.aggiungi(*tornio([(.30, .19), (.31, .235), (.40, .27), (.60, .27), (.69, .235), (.70, .19)], 14), mat("ottone"))
        Tu(c, [(0, -.22, .5), (0, -.36, .5)], .07, "ottone_scuro", 8)
        volantino(c, T((0, -.40, .5)))
        for s in (-1, 1):                                                 # attacchi della lavatrice e della caldaia
            Tu(c, [(s * .24, 0, .5), (s * .36, 0, .5)], .075, "ottone_scuro", 8)
    return c


def percorso_spirale(giri=3, H=2.0, R=.42):
    """Mezzeria della spirale, dall'imbocco in basso a quello in alto (serve anche a disegnare l'acqua)."""
    pti, n = [(0, 0, 0), (0, 0, .12)], giri * 12
    for i in range(n + 1):
        a = 2 * math.pi * giri * i / n
        pti.append((R * math.sin(a), -R * .55 * (1 - math.cos(a)), .28 + (H - .56) * i / n))
    return pti + [(0, 0, H - .12), (0, 0, H)]


def tubo_spirale(parti="tutto", giri=3):
    """La spirale della Nave: sale girando attorno a un'asta d'ottone; stessi imbocchi dei pezzi dritti."""
    c = Costruttore()
    H, pti = 2.0, percorso_spirale(giri)
    if parti != "ottone":
        v, f = _fascia_tubo(pti, .13, None, 10)
        c.aggiungi(v, f, vetro(), contorno=False)
        for s in (-1, 1):
            _bordo(c, [(x, y - .02, z + s * .125) for x, y, z in pti[3:-3]])
        for g in range(giri):
            q = [pti[2 + g * 12 + k] for k in range(4, 9)]
            _riflesso(c, [(x, y - .125, z + .045) for x, y, z in q])
    if parti != "vetro":
        _raccordo(c, I4)
        _raccordo(c, T((0, 0, H)) @ Rx(180))
        Tu(c, [(0, -.22, .10), (0, -.22, H - .10)], .05, "ottone", 8)
    return c


TUBI = {"tubo-dritto": tubo_dritto, "tubo-curva": tubo_curva, "tubo-valvola": tubo_valvola, "tubo-spirale": tubo_spirale}


def soffione():
    """Soffione a girasole largo 1, inclinato verso il basso; il gambo sale e si aggancia al tubo."""
    c = Costruttore()
    R = Rx(38)
    for giro, (n, r, col, y) in enumerate(((12, .345, "ottone", .03), (12, .32, "ottone_chiaro", -.01))):
        for k in range(n):
            E(c, 0, y, r, .080, .028, .155, col, seg=7, an=5, M=R @ Ry(360 * (k + .5 * giro) / n))
    D(c, 0, .08, 0, .27, .14, "ottone_scuro", 18, M=R)
    D(c, 0, -.055, 0, .225, .03, "crema", 18, cont=False, M=R)
    for q, n in ((.0, 1), (.09, 6), (.165, 11)):
        for k in range(n):
            a = 2 * math.pi * k / n
            D(c, q * math.cos(a), -.082, q * math.sin(a), .020, .008, "inchiostro", 6, cont=False, M=R)
    c.aggiungi(*tornio([(0, .20), (.12, .12), (.17, .08)], 12), mat("ottone"), M=R @ T((0, .07, 0)) @ Rx(-90))
    p = R @ Vector((0, .22, 0))
    Tu(c, [tuple(p), (0, p.y + .02, .34), (0, p.y + .02, .50)], .065, "ottone", 8)
    return c


# ---------------------------------------------------------------------------
# Caldaia, lavatrice, padrona
# ---------------------------------------------------------------------------
POSE_CALDAIA = ["tranquilla", "guance_gonfie", "rutta"]


def nuvola(c, palle, col="crema", M=I4, cont=True, materiale_=None):
    for x, y, z, r in palle:
        c.aggiungi(*ico(1), materiale_ or mat(col), M=M @ T((x, y, z)) @ Rz(70 * x + 30) @ Sc(r, r, r), contorno=cont)


def caldaia(posa="tranquilla"):
    """Caldaia a pancia tonda alta 1,6: due manometri per occhi e lo sportello per bocca."""
    c = Costruttore()
    g = {"tranquilla": 1.0, "guance_gonfie": 1.13, "rutta": .96}[posa]
    a = {"tranquilla": 1.0, "guance_gonfie": 1.02, "rutta": .97}[posa]
    M = Sc(1, 1, a)
    c.aggiungi(*tornio([(.14, .30), (.20, .42), (.40, .53 * g), (.66, .56 * g), (.90, .50 * g), (1.10, .43), (1.24, .30), (1.31, .16)], 16), mat("zucchero"), M=M @ Sc(1, .8, 1))
    for z, r in ((.235, .475), (1.09, .452)):
        c.aggiungi(*tornio([(-.03, r - .01), (-.025, r + .015), (.025, r + .015), (.03, r - .01)], 16), mat("ottone"), M=M @ T((0, 0, z)) @ Sc(1, .8, 1), contorno=False)
    for s in (-1, 1):
        Tu(c, [(s * .24, -.12, .20), (s * .30, -.18, .0)], [.075, .055], "ottone_scuro", 7)
    c.aggiungi(*tornio([(1.28, .15), (1.36, .11), (1.50, .11), (1.51, .15), (1.60, .15)], 12), mat("ottone"), M=M)
    # manometri-occhi
    for s in (-1, 1):
        x, z = s * .20, .95 * a
        N = T((x, -.36, z)) @ Rz(s * 10)
        D(c, 0, .06, 0, .165, .14, "ottone", 16, M=N)
        D(c, 0, -.078, 0, .135, .012, "crema", 16, cont=False, M=N)
        for k in range(-2, 3):
            B(c, 0, -.092, .108, .012, .006, .03, "inchiostro", .002, cont=False, M=N @ Ry(k * 42))
        if posa == "rutta":                                                # strizzati
            Tu(c, [(s * .07, -.10, .055), (-s * .06, -.10, 0), (s * .07, -.10, -.055)], .017, "inchiostro", 5, cont=False, M=N)
        else:
            ang = -40 if posa == "tranquilla" else 75
            B(c, 0, -.094, .045, .020, .010, .09, "inchiostro", .003, cont=False, M=N @ Ry(ang))
            D(c, 0, -.09, 0, .045 if posa == "tranquilla" else .032, .02, "inchiostro", 10, cont=False, M=N)
        inc = {"tranquilla": 8, "guance_gonfie": -22, "rutta": -18}[posa]
        B(c, 0, -.05, .19, .24, .05, .04, "zucchero_scuro", .012, Ry(-s * inc), M=N)
    # guance
    if posa == "guance_gonfie":
        for s in (-1, 1):
            E(c, s * .40, -.30, .60, .25, .20, .23, "zucchero", seg=12, an=8)
            E(c, s * .43, -.46, .60, .12, .07, .10, "rosa", seg=10, an=6, cont=False)
    else:
        for s in (-1, 1):
            E(c, s * .40, -.335, .66, .075, .04, .055, "rosa", Rz(s * 35), seg=9, an=5, cont=False)
    # sportello-bocca
    y = -.42 * (1.10 if posa == "guance_gonfie" else 1.0)
    if posa == "tranquilla":
        q = ellisse(.24, .20, 11, 180, 360) + [(.18, .045), (-.18, .045)]
        c.aggiungi(*prisma([(u * 1.18, w * 1.2) for u, w in q], .10), mat("ottone"), M=T((0, y, .56)))
        c.aggiungi(*prisma(q, .03), mat("bocca"), M=T((0, y - .045, .56)), contorno=False)
        nuvola(c, [(-.09, y - .05, .47, .045), (.0, y - .05, .445, .055), (.09, y - .05, .47, .045)], "brace", cont=False)
        for x in (-.12, -.04, .04, .12):
            Tu(c, [(x, y - .065, .59), (x, y - .065, .40 + abs(x) * .3)], .012, "ottone_scuro", 5, cont=False)
    elif posa == "guance_gonfie":
        D(c, 0, y + .02, .53, .115, .12, "ottone", 12)
        D(c, 0, y - .10, .53, .060, .014, "bocca", 10, cont=False)
        nuvola(c, [(.0, y - .20, .54, .05), (.10, y - .22, .58, .035)], "crema")
    else:
        c.aggiungi(*prisma([(u * 1.17, w * 1.17) for u, w in ellisse(.23, .20, 16)], .10), mat("ottone"), M=T((0, y, .48)))
        c.aggiungi(*prisma(ellisse(.23, .20, 16), .03), mat("bocca"), M=T((0, y - .045, .48)), contorno=False)
        c.aggiungi(*prisma(ellisse(.13, .07, 10), .02), mat("brace"), M=T((0, y - .065, .39)), contorno=False)
        nuvola(c, [(.10, y - .16, .50, .10), (.26, y - .24, .56, .14), (.46, y - .28, .66, .17), (.62, y - .26, .82, .13), (.42, y - .30, .86, .10)], "crema")
        nuvola(c, [(.02, 0, 1.62, .09), (.10, 0, 1.76, .12)], "crema")
    return c


POSE_LAVATRICE = ["ferma", "lampeggia", "balla"]


def finestrella():
    """Finestrella nel muro della vicina: cornice di pino e davanzale. La lavatrice sta dietro, alla stessa origine."""
    c = Costruttore()
    B(c, 0, .30, .62, 1.10, .04, 1.16, "interno", .01, cont=False)
    for s in (-1, 1):
        B(c, s * .56, -.02, .62, .10, .18, 1.28, "pino", .02)
    B(c, 0, -.02, 1.24, 1.24, .20, .10, "pino", .02)
    B(c, 0, -.12, .0, 1.34, .36, .09, "pino", .02)
    for s in (-1, 1):                                                      # tendine
        c.aggiungi(*_telo(.30, .26, 4, .025, 10), mat("rosa"), M=T((s * .36 - .15, -.05, .95)), contorno=False)
    return c


def lavatrice(posa="ferma"):
    """Lavatrice bianca con oblò. lampeggia: spie accese; balla: storta, con la schiuma che esce."""
    c = Costruttore()
    B(c, 0, 0, .46, .82, .56, .80, "bianco", .05)
    B(c, 0, -.27, .755, .74, .04, .14, "zucchero", .015, cont=False)
    acceso = posa != "ferma"
    for k, x in enumerate((-.28, -.18, -.08)):
        D(c, x, -.285, .755, .032, .02, "giallo" if acceso and k != 1 or posa == "lampeggia" else "crema_2", 10, cont=False)
    D(c, .20, -.285, .755, .052, .035, "crema", 12, cont=False)
    B(c, .20, -.325, .775, .014, .01, .04, "inchiostro", .002, cont=False)
    D(c, 0, -.26, .40, .27, .07, "latta", 20)
    D(c, 0, -.325, .40, .215, .012, "oblo" if not acceso else "giallo" if posa == "lampeggia" else "oblo", 20, cont=False)
    H = ("piano", -.342)
    if posa == "ferma":                                                    # l'oblò dorme
        for s in (-1, 1):
            tratto(c, H, arco(s * .08, .43, .045, .03, 200, 340, 6), .010, h=0)
        tratto(c, H, arco(0, .345, .04, .02, 200, 340, 5), .009, h=0)
    else:
        k = 1.0 if posa == "lampeggia" else 1.2
        for s in (-1, 1):
            decal(c, H, ellisse(.038 * k, .050 * k, 10), s * .08, .44, "inchiostro", h=.0, anelli=(1.0,))
            decal(c, H, ellisse(.012, .014, 6), s * .08 + .012, .46, "bianco", h=.01, anelli=(1.0,))
        decal(c, H, ellisse(.045 * k, .035 * k * k, 10), 0, .325, "bocca", h=0, anelli=(1.0,))
    for s in (-1, 1):
        B(c, s * .30, 0, .03, .10, .40, .06, "inchiostro", .01, cont=False)
    if posa == "lampeggia":
        for s in (-1, 1):                                                  # raggi della spia
            for a in (20, 50, 80):
                Tu(c, [(s * (.05 + .10 * math.cos(rad(a))), -.1, .90 + .10 * math.sin(rad(a))), (s * (.05 + .20 * math.cos(rad(a))), -.1, .90 + .20 * math.sin(rad(a)))], .016, "giallo", 5)
    if posa == "balla":
        c.trasforma(T((0, 0, .055)) @ Ry(9))
        nuvola(c, [(-.33, -.36, .20, .09), (-.22, -.38, .12, .11), (-.08, -.38, .09, .08), (-.40, -.33, .09, .08), (.42, -.30, .93, .06), (.33, -.28, 1.0, .045)], "bianco")
        for s in (-1, 1):                                                  # trattini di movimento
            for k, z in enumerate((.35, .50, .65)):
                Tu(c, [(s * (.50 + .02 * (k == 1)), -.1, z), (s * (.58 + .03 * (k == 1)), -.1, z + .02 * s)], .014, "inchiostro", 5, cont=False)
    return c


POSE_PADRONA = ["braccia_conserte", "chiude_rubinetto", "applauso"]


def _chiave(c, M):
    """Chiave inglese: manico lungo z, ganasce in cima."""
    B(c, 0, 0, .20, .055, .035, .42, "latta_scura", .012, M=M)
    c.aggiungi(*prisma([(-.09, .40), (.09, .40), (.13, .50), (.12, .60), (.055, .62), (.045, .50), (-.03, .50), (-.045, .60), (-.11, .58), (-.12, .48)], .05), mat("latta"), M=M)
    D(c, 0, -.015, .445, .03, .02, "ottone", 8, cont=False, M=M)


def padrona(posa="braccia_conserte"):
    """La signora Tubina: alta e stretta, grembiule a fiori, chiave inglese."""
    c = Costruttore()
    pelle = "pelle_chiara"
    chiude, appl = posa == "chiude_rubinetto", posa == "applauso"
    for s in (-1, 1):                                                      # calze e scarpe
        Tu(c, [(s * .085, 0, .05), (s * .085, 0, .40)], [.04, .055], "crema_2", 7)
        E(c, s * .095, -.07, .045, .065, .13, .05, "inchiostro", seg=8, an=5)
    t = Costruttore()                                                      # dal vestito in su: si inclina tutto insieme
    t.aggiungi(*tornio([(.30, .25), (.34, .255), (.62, .20), (.86, .145), (1.05, .155), (1.22, .165), (1.30, .12), (1.34, .06)], 12), mat("lilla_scuro"), M=Sc(1, .8, 1))
    t.aggiungi(*tornio([(.30, .262), (.335, .262)], 12), mat("crema"), M=Sc(1, .8, 1), contorno=False)
    # grembiule: guscio davanti alla gonna, con pettorina e fiori
    def riga(z):
        for (z0, r0), (z1, r1) in zip(((.36, .262), (.62, .214), (.86, .160), (1.05, .166), (1.20, .174)), ((.62, .214), (.86, .160), (1.05, .166), (1.20, .174), (9, .17))):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return .262
    v, f, zz = [], [], [.38, .50, .62, .74, .86, .96, 1.06, 1.16]
    for z in zz:
        ap = 68 if z < .87 else 42
        for k in range(7):
            a = rad(-ap + 2 * ap * k / 6)
            v.append(((riga(z) + .016) * math.sin(a), -.8 * (riga(z) + .022) * math.cos(a), z))
    for j in range(len(zz) - 1):
        f += [[j * 7 + k, j * 7 + k + 1, j * 7 + k + 8, j * 7 + k + 7] for k in range(6)]
    t.aggiungi(v, f, mat("crema"), contorno=False)
    for x, z, k, col in ((-.10, .52, 1.1, "rosa_scuro"), (.09, .47, 1.1, "giallo"), (.0, .66, 1.1, "rosa_scuro"), (-.14, .72, .8, "giallo"), (.11, .74, .9, "rosa_scuro"), (0, 1.10, .7, "giallo")):
        r = riga(z) + .02
        y = -.8 * math.sqrt(max(r * r - x * x, .001)) - .012
        N = T((x, y, z)) @ Rz(math.degrees(math.asin(max(-.95, min(.95, x / r)))) * .9) @ Sc(k, k, k)
        for a in range(5):
            D(t, .030 * math.sin(rad(72 * a)), 0, .030 * math.cos(rad(72 * a)), .021, .008, col, 7, cont=False, M=N)
        D(t, 0, -.004, 0, .015, .010, "crema" if col == "giallo" else "ottone", 6, cont=False, M=N)
    t.aggiungi(*tornio([(.845, .165), (.885, .165)], 12), mat("rosa"), M=Sc(1, .82, 1), contorno=False)
    # collo e testa
    Tu(t, [(0, 0, 1.28), (0, -.01, 1.46)], [.055, .050], pelle, 8)
    H = ("sfera", 0, -.02, 1.60, .135, .135, .185)
    E(t, *H[1:], pelle, seg=11, an=8)
    p = sup(H, 0, 1.60, .02)
    t.aggiungi(*tubo([(0, p.y + .03, 1.64), (0, p.y - .03, 1.595), (0, p.y + .02, 1.565)], [.018, .028, .018], 6), mat(pelle), contorno=False)
    E(t, 0, .02, 1.70, .155, .15, .125, "barba", seg=10, an=6)
    E(t, 0, .02, 1.86, .085, .085, .080, "barba", seg=8, an=6)
    t.aggiungi(*tornio([(-.03, .150), (-.02, .165), (.02, .162), (.03, .145)], 14), mat("rosa"), M=T((0, .0, 1.735)) @ Rx(-14), contorno=False)
    for s in (-1, 1):
        E(t, s * .05, -.135, 1.79, .05, .02, .035, "rosa", Ry(-s * 25), seg=7, an=5, cont=False)
        E(t, s * .145, -.02, 1.55, .018, .018, .026, "ottone_chiaro", seg=6, an=5, cont=False)
        x = s * .052
        if appl:
            tratto(t, H, arco(x, 1.61, .028, .026, 165, 15, 6), .007, h=.008)
        else:
            decal(t, H, ellisse(.026, .030, 10), x, 1.622, "bianco", h=.007, anelli=(1.0,))
            decal(t, H, ellisse(.012, .015, 7), x + (.008 if chiude else 0), 1.615, "inchiostro", h=.012, anelli=(1.0,))
            tratto(t, H, [(x - .03, 1.640), (x + .03, 1.640)], .007, h=.012, lati=4)
        inc = -.014 if not appl else .004
        tratto(t, H, [(x + s * .035, 1.668), (x - s * .025, 1.668 + inc)], .007, h=.012, lati=4)
        decal(t, H, ellisse(.024, .016, 7), s * .082, 1.548, "guancia", h=.005, anelli=(1.0,))
    if appl:
        decal(t, H, ellisse(.045, .040, 9, 180, 360) + [(0, -.004)], 0, 1.525, "bocca", h=.009)
    elif chiude:
        tratto(t, H, [(-.04, 1.50), (-.013, 1.513), (.013, 1.500), (.04, 1.513)], .008, "bocca", h=.009)
    else:
        tratto(t, H, arco(0, 1.488, .038, .020, 160, 20, 6), .008, "bocca", h=.009)
    # braccia
    man, r = "lilla_scuro", .045

    def br(s, gom, mano):
        sp = (s * .155, 0, 1.225)
        A, G, Z = Vector(sp), Vector(gom), Vector(mano)
        G = G + (G - (A + Z) / 2) * .5                                     # curva morbida al gomito

        def q(u):
            return A * (1 - u) ** 2 + G * 2 * u * (1 - u) + Z * u * u
        Tu(t, [q(u) for u in (0, .14, .28, .40)], [.060, .064, .062, .058], man, 7)
        Tu(t, [q(u) for u in (.34, .48, .62, .80, 1)], [r, r, r * .95, r * .85, r * .72], pelle, 7)
        E(t, *mano, .048, .042, .052, pelle, seg=7, an=5)

    if posa == "braccia_conserte":
        _chiave(t, T((-.19, -.27, .98)) @ Ry(-24))
        br(-1, (-.30, -.10, .97), (.12, -.25, 1.05))
        br(1, (.30, -.10, .97), (-.17, -.265, .99))
        c.unisci(t)
    elif appl:
        br(-1, (-.33, -.12, 1.05), (-.045, -.30, 1.27))
        br(1, (.33, -.12, 1.05), (.045, -.30, 1.27))
        for a in (-118, -88, -60, 60, 88, 118):
            Tu(t, [(.12 * math.sin(rad(a)), -.30, 1.29 + .10 * math.cos(rad(a))), (.19 * math.sin(rad(a)), -.30, 1.29 + .17 * math.cos(rad(a)))], .011, "giallo", 5)
        _chiave(t, T((.13, -.235, .40)) @ Ry(14) @ Rx(-6))
        c.unisci(t)
    else:                                                                  # tutta protesa sul volantino
        br(-1, (.05, -.22, 1.02), (.42, -.24, .98))
        br(1, (.36, -.10, 1.02), (.60, -.22, .88))
        _chiave(t, T((-.10, -.235, .40)) @ Ry(-14) @ Rx(-6))
        c.unisci(t, attorno((0, 0, .35), Ry(9)))
        x, z = .66, .84
        Tu(c, [(x, -.02, 0), (x, -.02, z + .02)], .055, "ottone", 8)
        D(c, x, .02, z, .10, .10, "ottone_scuro", 10)
        volantino(c, T((x, -.17, z)), .17)
    return c


# ---------------------------------------------------------------------------
# Oggettini del bagno
# ---------------------------------------------------------------------------
def paperella():
    c = Costruttore()
    E(c, 0, 0, .17, .24, .19, .17, "giallo", seg=12, an=8)
    E(c, .21, 0, .27, .08, .07, .07, "giallo", Ry(-35), seg=8, an=6)
    E(c, -.12, -.02, .40, .145, .14, .14, "giallo", seg=12, an=8)
    E(c, -.27, -.05, .375, .075, .06, .028, "becco", seg=8, an=5)
    E(c, .05, -.17, .20, .11, .035, .075, "ottone_chiaro", Ry(-12), seg=9, an=6, cont=False)
    H = ("sfera", -.12, -.02, .40, .145, .14, .14)
    for x in (-.175, -.075):
        decal(c, H, ellisse(.020, .026, 8), x, .43, "inchiostro", h=.006, anelli=(1.0,))
    return c


def saponetta():
    c = Costruttore()
    B(c, 0, 0, .035, .56, .34, .07, "latta", .02)
    c.aggiungi(*tornio([(0, .85), (.04, .98), (.10, 1.0), (.15, .92), (.17, .75)], 14), mat("rosa"), M=T((0, 0, .06)) @ Sc(.23, .14, 1))
    nuvola(c, [(-.16, -.10, .23, .06), (-.05, -.12, .25, .045), (.17, -.08, .22, .045), (.21, -.08, .30, .025)], "bianco")
    return c


def spugna():
    c = Costruttore()
    B(c, 0, 0, .15, .50, .26, .30, "spugna", .05)
    B(c, 0, 0, .325, .49, .25, .06, "piastrella", .02)
    for x, z, r in ((-.16, .10, .030), (-.05, .19, .022), (.08, .09, .034), (.17, .20, .024), (-.17, .23, .018), (.02, .06, .015)):
        D(c, x, -.128, z, r, .004, "ottone_scuro", 8, cont=False)
    return c


def asciugamano():
    """Asciugamano arrotolato: si vede la spirale sul davanti."""
    c = Costruttore()
    v, f = tornio([(-.25, .165), (-.24, .18), (.24, .18), (.25, .165)], 14)
    c.aggiungi(v, f, mat("lilla"), M=T((0, 0, .18)) @ Ry(90))
    for x in (-.14, .14):
        c.aggiungi(*tornio([(-.025, .184), (.025, .184)], 14), mat("crema"), M=T((x, 0, .18)) @ Ry(90), contorno=False)
    c.trasforma(Rz(38))
    M = Rz(38) @ T((-.252, 0, .18)) @ Rz(-90)
    sp = [((.02 + .13 * i / 26) * math.cos(i * .72), 0, (.02 + .13 * i / 26) * math.sin(i * .72)) for i in range(27)]
    Tu(c, sp, .010, "lilla_scuro", 4, cont=False, M=M)
    return c


OGGETTI = {"paperella": paperella, "saponetta": saponetta, "spugna": spugna, "asciugamano": asciugamano}


# ---------------------------------------------------------------------------
# Bagni: 4,3 x 7,6 (tutto lo schermo verticale), pavimento della stanza a quota PIANO.
# Sopra c'è il bagno, sotto il muro tecnico dove corre il tubo; a destra si apre il corridoio.
# ---------------------------------------------------------------------------
LARGO, ALTO, PIANO = 4.3, 7.6, 4.45
VARCO = (1.08, 2.15, 6.85)                # corridoio: da x, a x, quota dell'architrave
BAGNI = ["pensione", "palestra", "nave", "terme"]
STILI = {
    "pensione": dict(a="giada", b="giada_2", fuga="fuga", listello="rosa", passo=.36, cornice="crema", pav="crema", pav2="rosa", tenda="crema", tenda2="rosa", corr="rosa", passatoia="piastrella"),
    "palestra": dict(a="lilla", b="lilla_2", fuga="fuga_lilla", listello="lilla_scuro", passo=.48, cornice="crema", pav="latta", pav2="crema_2", tenda="giallo", tenda2="crema", corr="crema_2", passatoia="zucchero"),
    "nave": dict(a="crema", b="crema", fuga="fuga_nave", listello="zucchero", passo=1.075, cornice="ottone", pav="pino", pav2="pino_scuro", tenda="zucchero", tenda2="crema", corr="zucchero", passatoia="pino"),
    "terme": dict(a="marmo", b="marmo_2", fuga="fuga_marmo", listello="ottone", passo=.72, cornice="marmo", pav="marmo_2", pav2="rosa", tenda="rosa_2", tenda2="ottone", corr="rosa", passatoia="crema"),
}


def _telo(w, h, pieghe=5, amp=.05, n=20, stringi=0.0):
    """Tenda a pieghe: larga w, alta h, origine nell'angolo in basso a sinistra."""
    v, f, m = [], [], 5
    for j in range(m + 1):
        t = j / m
        s = 1 - stringi * math.sin(math.pi * min(1, (1 - t) * 1.25)) if stringi else 1
        for i in range(n + 1):
            u = i / n
            v.append((w * u * s, amp * math.cos(2 * math.pi * pieghe * u) * (1.15 - .4 * t), h * t))
    for j in range(m):
        f += [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for i in range(n)]
    return v, f


def _rett(c, x0, x1, z0, z1, y, col, cont=False):
    c.aggiungi([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [[0, 1, 2, 3]], mat(col), contorno=cont)


def _delfino(c, x, z, k, y, col="zucchero"):
    """Delfino di mosaico, in un pezzo solo; k negativo lo specchia."""
    s = abs(k)
    p = [(-.50, -.16), (-.36, -.07), (-.24, .06), (-.04, .16), (.02, .27), (.11, .16), (.26, .08), (.38, -.02), (.50, -.05), (.38, -.11), (.20, -.09),
         (.10, -.12), (.04, -.24), (-.02, -.09), (-.20, -.08), (-.36, -.20), (-.42, -.33), (-.45, -.20), (-.58, -.20)]
    p = [(x + u * k, z + w * s) for u, w in p]
    if k < 0:
        p.reverse()
    c.aggiungi([(u, y, w) for u, w in p], [list(range(len(p)))], mat(col), contorno=False)
    D(c, x + .30 * k, y, z - .01 * s, .018 * s, .004, "crema", 7, cont=False)


def muro(nome):
    s = STILI[nome]
    c = Costruttore()
    X0, X1 = -LARGO / 2, LARGO / 2
    vx0, vx1, vz = VARCO
    rnd = random.Random(7)
    zone = [(X0, X1, 0, PIANO), (X0, vx0, PIANO, ALTO), (vx0, vx1, vz, ALTO)]
    for x0, x1, z0, z1 in zone:
        c.aggiungi(*scatola(x1 - x0, .10, z1 - z0), mat(s["fuga"]), M=T(((x0 + x1) / 2, .055, (z0 + z1) / 2)), contorno=False)
        nx, nz = max(1, round((x1 - x0) / s["passo"])), max(1, round((z1 - z0) / s["passo"]))
        dx, dz, g = (x1 - x0) / nx, (z1 - z0) / nz, .016
        for i in range(nx):
            for j in range(nz):
                col = s["b"] if rnd.random() < .38 else s["a"]
                _rett(c, x0 + i * dx + g, x0 + (i + 1) * dx - g, z0 + j * dz + g, z0 + (j + 1) * dz - g, -.004, col)
                if nome == "nave" and dx > .5:                              # rivetti
                    for a in (.09, dx - .09):
                        for b in (.09, dz - .09):
                            c.aggiungi([(x0 + i * dx + a + u, -.010, z0 + j * dz + b + w) for u, w in ellisse(.026, .026, 8)], [list(range(8))], mat("ottone_scuro"), contorno=False)
    # listelli: uno a mezza altezza del bagno e uno in cima al muro tecnico
    for z, x1 in ((PIANO + 1.45, vx0 - .06), (.16, X1)):
        B(c, (X0 + x1) / 2, -.012, z, x1 - X0, .04, .15, s["listello"], .012, cont=False)
        if nome == "pensione":
            for k in range(int((x1 - X0) / .3)):
                D(c, X0 + .16 + k * .3, -.03, z, .035, .010, "crema", 8, cont=False)
    # cornice del varco
    B(c, vx0 - .03, -.03, (PIANO + vz) / 2, .11, .14, vz - PIANO, s["cornice"], .02)
    B(c, (vx0 + vx1) / 2 - .04, -.03, vz + .05, vx1 - vx0 + .17, .16, .12, s["cornice"], .02)
    if nome == "pensione":                                                 # scaldasalviette
        x, z0 = .72, PIANO + 1.75
        for a in (-.20, .20):
            Tu(c, [(x + a, -.07, z0), (x + a, -.07, z0 + 1.0)], .026, "ottone", 7)
        for k in range(5):
            Tu(c, [(x - .20, -.07, z0 + .08 + .21 * k), (x + .20, -.07, z0 + .08 + .21 * k)], .020, "ottone", 6, cont=False)
        B(c, x, -.12, z0 + .50, .31, .05, .46, "lilla", .015)
        B(c, x, -.15, z0 + .36, .31, .01, .05, "crema", .003, cont=False)
    elif nome == "palestra":                                               # armadietti
        for k in range(4):
            x = -1.90 + .44 * k
            B(c, x, -.10, PIANO + 2.35, .41, .20, 1.0, "zucchero" if k % 2 == 0 else "crema", .02)
            for q in range(3):
                B(c, x, -.205, PIANO + 2.68 - .06 * q, .22, .01, .022, "inchiostro", .003, cont=False)
            D(c, x + .12, -.20, PIANO + 2.32, .026, .03, "ottone", 8, cont=False)
        B(c, .45, -.05, PIANO + 2.5, .62, .05, .62, "crema", .02)            # tabellone con il cronometro
        D(c, .45, -.07, PIANO + 2.5, .22, .03, "ottone", 18)
        D(c, .45, -.10, PIANO + 2.5, .18, .01, "bianco", 18, cont=False)
        B(c, .45, -.115, PIANO + 2.56, .02, .01, .13, "inchiostro", .003, cont=False)
        B(c, .49, -.115, PIANO + 2.50, .09, .01, .02, "inchiostro", .003, cont=False)
    elif nome == "nave":                                                   # oblò
        for x in (-1.35, .30):
            z = PIANO + 2.25
            D(c, x, -.01, z, .42, .07, "ottone", 22)
            D(c, x, -.075, z, .32, .012, "oblo", 22, cont=False)
            c.aggiungi(*prisma(ellisse(.315, .315, 12, 190, 350), .01), mat("piastrella"), M=T((x, -.094, z - .02)), contorno=False)
            for k in range(8):
                D(c, x + .37 * math.sin(rad(45 * k)), -.078, z + .37 * math.cos(rad(45 * k)), .025, .015, "ottone_scuro", 6, cont=False)
        c.aggiungi(*toro(.20, .055, 20, 7), mat("crema"), M=T((-.53, -.06, PIANO + 2.75)))    # salvagente
        for a in (45, 135, 225, 315):
            B(c, 0, 0, .20, .10, .13, .13, "rosa_scuro", .02, cont=False, M=T((-.53, -.06, PIANO + 2.75)) @ Ry(a))
    else:                                                                  # terme: mosaico con i delfini e colonnine
        z = PIANO + 2.15
        B(c, -.55, -.02, z, 2.72, .05, .98, "ottone", .015, cont=False)
        _rett(c, -1.86, .76, z - .44, z + .44, -.049, "crema")
        rnd = random.Random(3)
        for i in range(26):
            for j in range(9):
                if rnd.random() < .55:
                    a, b = -1.84 + i * .1, z - .43 + j * .097
                    _rett(c, a, a + .085, b, b + .082, -.052, rnd.choice(["crema_2", "marmo", "goccia"]))
        _delfino(c, -1.25, z + .10, .92, -.056)
        _delfino(c, .13, z + .10, -.92, -.056)
        for x in (-1.98, .93):
            c.unisci(_colonna(2.75), T((x, -.10, PIANO)))
    return c


def _colonna(h):
    """Colonnina scanalata."""
    c = Costruttore()
    B(c, 0, 0, .05, .32, .22, .10, "marmo", .015)
    v, f, n = [], [], 16
    for z, k in ((.10, 1.0), (h - .14, .86)):
        for i in range(n):
            a = 2 * math.pi * i / n
            r = (.115 if i % 2 else .095) * k
            v.append((r * math.cos(a), r * .8 * math.sin(a), z))
    f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    c.aggiungi(v, f, mat("marmo"))
    B(c, 0, 0, h - .05, .34, .24, .10, "ottone", .015)
    return c


def pavimento(nome):
    """Solaio visto quasi di taglio: a sinistra lascia passare il tubo che sale al soffione."""
    s = STILI[nome]
    c = Costruttore()
    x0, x1, y0, sp = -1.62, LARGO / 2, -1.25, .15
    B(c, (x0 + x1) / 2, (y0 + .02) / 2, PIANO - sp / 2, x1 - x0, -y0 + .02, sp, s["pav"], .02)
    n = 12
    dx = (x1 - x0 - .06) / n
    for i in range(n):                                                     # riquadri sul bordo e sopra
        if i % 2 == 0:
            a = x0 + .03 + i * dx
            _rett(c, a + .01, a + dx - .01, PIANO - sp + .035, PIANO - .035, y0 - .004, s["pav2"])
        for j in range(4):
            if (i + j) % 2 == 0:
                a, b = x0 + .03 + i * dx, y0 + .04 + j * .29
                c.aggiungi([(a, b, PIANO + .002), (a + dx, b, PIANO + .002), (a + dx, b + .29, PIANO + .002), (a, b + .29, PIANO + .002)], [[0, 1, 2, 3]], mat(s["pav2"]), contorno=False)
    return c


def corridoio(nome):
    """Il corridoio della fila, incassato dietro il varco."""
    s = STILI[nome]
    c = Costruttore()
    x0, x1, z1 = VARCO
    P = 1.3
    X1 = x1
    c.aggiungi([(x0, 0, PIANO), (X1, 0, PIANO), (X1, P, PIANO), (x0, P, PIANO)], [[0, 1, 2, 3]], mat("pino"), contorno=False)
    _rett(c, x0 - .05, X1, PIANO - .1, z1 + .4, P, s["corr"])
    c.aggiungi([(x0, 0, PIANO), (x0, P, PIANO), (x0, P, z1), (x0, 0, z1)], [[0, 1, 2, 3]], mat(s["corr"]), contorno=False)
    c.aggiungi([(x0, 0, z1), (X1, 0, z1), (X1, P, z1), (x0, P, z1)], [[3, 2, 1, 0]], mat("crema"), contorno=False)
    c.aggiungi([(x0 + .1, 0, PIANO + .006), (X1, 0, PIANO + .006), (X1, P - .3, PIANO + .006), (x0 + .1, P - .3, PIANO + .006)], [[0, 1, 2, 3]], mat(s["passatoia"]), contorno=False)
    B(c, (x0 + X1) / 2, P - .02, PIANO + .08, X1 - x0, .04, .16, "crema", .01, cont=False)
    # lampada a palla e un gancio con l'asciugamano, o l'arredo del bagno
    xl = (x0 + x1) / 2
    Tu(c, [(xl, .6, z1), (xl, .6, z1 - .14)], .015, "ottone", 5, cont=False)
    c.aggiungi(*sfera(10, 7), materiale("lampada", "#FFE9BE", emis=1.0), M=T((xl, .6, z1 - .24)) @ Sc(.12, .12, .12), contorno=False)
    if nome == "nave":
        D(c, xl + .1, P - .01, PIANO + 1.75, .24, .05, "ottone", 18)
        D(c, xl + .1, P - .055, PIANO + 1.75, .18, .01, "oblo", 18, cont=False)
    elif nome == "palestra":
        for k in range(3):
            B(c, x0 + .22 + .38 * k, P - .08, PIANO + 1.0, .35, .12, 1.7, "zucchero" if k % 2 else "crema", .02)
    elif nome == "terme":
        for x in (x0 + .25, x1 - .12):
            c.unisci(_colonna(z1 - PIANO), T((x, P - .15, PIANO)))
    else:
        B(c, xl + .05, P - .02, PIANO + 1.78, .46, .04, .34, "ottone", .015)
        B(c, xl + .05, P - .045, PIANO + 1.78, .38, .01, .26, "crema", .004, cont=False)
        c.aggiungi(*prisma([(-.15, -.09), (.15, -.09), (.05, .05), (0, 0), (-.06, .08)], .01), mat("piastrella"), M=T((xl + .05, P - .055, PIANO + 1.78)), contorno=False)
    return c


def _scafo(c, prof, col, a=1.12, b=.50, n=22, M=I4, esp=2.6, cont=True):
    """Vasca: anelli superellittici; prof = [(z, scala)]."""
    v, f = [], []
    for z, k in prof:
        for i in range(n):
            t = 2 * math.pi * (i + .5) / n
            x, y = math.cos(t), math.sin(t)
            v.append((a * k * math.copysign(abs(x) ** (2 / esp), x), b * k * math.copysign(abs(y) ** (2 / esp), y), z))
    for j in range(len(prof) - 1):
        f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    f.append(list(reversed(range(n))))
    c.aggiungi(v, f, mat(col), M=M, contorno=cont)
    return v, n


def vasca(nome):
    """Dove sta il cliente: vasca a zampe di leone, parapetto della palestra, tinozza, conca di marmo.
    Origine alla base; il cliente ci sta dentro con la base a quota 0,35 e y = 0."""
    c = Costruttore()
    h = .75
    if nome == "palestra":
        B(c, 0, -.38, .36, 2.30, .16, .72, "crema", .03)
        B(c, 0, -.38, .74, 2.38, .24, .07, "lilla_scuro", .02)
        for k in range(6):
            _rett(c, -1.08 + .365 * k, -1.08 + .365 * k + .335, .10, .60, -.464, "lilla" if k % 2 else "marmo")
        B(c, 0, .05, .06, 2.30, .80, .12, "latta", .03)
        return c
    if nome == "nave":
        n = 24
        _scafo(c, [(.0, .84), (.02, .86), (h, 1.0), (h, .93), (h - .18, .90)], "pino", 1.02, .52, n, esp=2.0)
        for i in range(n):                                                 # doghe
            t = 2 * math.pi * (i + .5) / n
            if math.sin(t) < .2:
                Tu(c, [(1.02 * .862 * math.cos(t), .52 * .862 * math.sin(t), .03), (1.021 * math.cos(t), .521 * math.sin(t), h - .02)], .008, "pino_scuro", 4, cont=False)
        for z, k in ((.14, .892), (.56, .972)):
            _scafo(c, [(z - .035, k - .004), (z + .035, k + .008)], "ottone", 1.02 * 1.012, .52 * 1.02, n, esp=2.0, cont=False)
    elif nome == "terme":
        _scafo(c, [(.0, .55), (.10, .55), (.16, .42), (.28, .46), (.40, .84), (.62, .98), (.66, 1.03), (h, 1.03), (h, .93), (h - .18, .88)], "marmo", 1.08, .50, esp=2.2)
        _scafo(c, [(.635, 1.0), (.655, 1.045)], "ottone", 1.08, .50, esp=2.2, cont=False)
        for x in (-.55, 0, .55):
            y = -.50 * .92 * math.sqrt(max(.05, 1 - (x / 1.0) ** 2)) - .03
            D(c, x, y + .03, .52, .085, .04, "ottone", 12)
    else:
        _scafo(c, [(.13, .60), (.18, .74), (.34, .90), (.56, .97), (.68, 1.0), (h, 1.07), (h + .035, 1.05), (h + .03, .97), (h - .15, .92)], "crema")
        for s in (-1, 1):                                                  # zampe di leone
            Tu(c, [(s * .66, -.26, .26), (s * .74, -.36, .15), (s * .70, -.40, .06)], [.085, .075, .055], "ottone", 7)
            for d in (-1, 0, 1):
                E(c, s * .70 + d * .055, -.45, .035, .035, .06, .035, "ottone", seg=6, an=5)
        for s in (-1, 1):                                                  # rose dipinte
            D(c, s * .42, -.468, .47, .045, .012, "rosa", 9, cont=False)
        D(c, 0, -.485, .47, .06, .012, "rosa", 9, cont=False)
    z = h - .16
    k, a, b, e = {"nave": (.90, 1.02, .52, 2.0), "terme": (.88, 1.08, .50, 2.2), "pensione": (.92, 1.12, .50, 2.6)}[nome]
    q = []
    for i in range(22):
        t = 2 * math.pi * (i + .5) / 22
        q.append((a * k * math.copysign(abs(math.cos(t)) ** (2 / e), math.cos(t)), b * k * math.copysign(abs(math.sin(t)) ** (2 / e), math.sin(t)), z))
    c.aggiungi(q, [list(range(22))], mat("interno"), contorno=False)
    return c


def tenda(nome):
    """Tenda raccolta a sinistra e anello che la regge; origine sul pavimento, sotto il centro dell'anello."""
    s = STILI[nome]
    c = Costruttore()
    h, a, b = 2.62, 1.12, .46
    pt = [(a * math.cos(2 * math.pi * i / 28), b * math.sin(2 * math.pi * i / 28), h + .06) for i in range(29)]
    Tu(c, pt, .024, "ottone", 6)
    w = .46
    v, f = _telo(w, h - .20, 5, .06, 26, .22)
    c.aggiungi(v, f, mat(s["tenda"]), M=T((-a - .02, -.16, .22)))
    n = 27
    for i in range(5):
        x = -a - .02 + w * (i + .5) / 5
        c.aggiungi(*toro(.030, .008, 8, 4), mat("ottone_chiaro"), M=T((x, -.20, h + .035)) @ Rz(60), contorno=False)
    # orlo colorato e fiocco che la raccoglie
    v, f = _telo(w * 1.01, .10, 5, .07, 26)
    c.aggiungi(v, f, mat(s["tenda2"]), M=T((-a - .022, -.162, .215)), contorno=False)
    B(c, -a + .16, -.17, 1.22, .42, .20, .07, s["tenda2"], .02, cont=False)
    E(c, -a + .16, -.29, 1.22, .055, .04, .055, "ottone", seg=8, an=5)
    return c


def bagno(nome):
    """Pezzi separati del bagno, nel sistema del bagno (origine alla base del muro) tranne vasca e tenda (origine propria)."""
    return {"muro": muro(nome), "pavimento": pavimento(nome), "corridoio": corridoio(nome), "vasca": vasca(nome), "tenda": tenda(nome)}


X_VASCA, Y_VASCA = -.42, -.62             # dove vanno vasca e tenda nel bagno


# ---------------------------------------------------------------------------
# Solo per la scena: acqua, getto, vapore, termometro (nel gioco li disegna il canvas)
# ---------------------------------------------------------------------------
def tinta(t):
    """Colore dell'acqua da 0 (gelo) a 1 (bollore), passando per il panna."""
    def rgb(h):
        h = COL[h].lstrip("#")
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    a, m, b = rgb("gelo"), rgb("crema"), rgb("bollore")
    p, q, k = (a, m, t * 2) if t < .5 else (m, b, t * 2 - 1)
    k = max(0.0, min(1.0, k))
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * k) for x, y in zip(p, q))


def materiale_acqua(t):
    t = round(t * 20) / 20
    m = materiale("acqua_%02d" % round(t * 20), tinta(t), rough=.9, emis=.12)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def acqua(pti, gradi, r):
    """Colonna d'acqua lungo pti; gradi(f) dà la temperatura (0-1) alla frazione f del percorso.
    Fiocchi dove è fredda, bollicine dove è calda, niente dove è tiepida."""
    c = Costruttore()
    pts = [Vector(p) for p in pti]
    lung = [0]
    for a, b in zip(pts, pts[1:]):
        lung.append(lung[-1] + (b - a).length)
    v, f = tubo(pti, r, 10)
    f = f[:-2]
    for i in range(len(pts) - 1):
        t = gradi((lung[i] + lung[i + 1]) / 2 / lung[-1])
        c.aggiungi(v[i * 10:(i + 2) * 10], [[k, (k + 1) % 10, (k + 1) % 10 + 10, k + 10] for k in range(10)], materiale_acqua(t), contorno=False)
    rnd, s, i = random.Random(5), .10, 0
    chiaro = materiale("trama", "#FFFFFF", rough=.6, emis=.5)
    while s < lung[-1] - .05:
        while lung[i + 1] < s:
            i += 1
        d = (pts[i + 1] - pts[i]).normalized()
        p = pts[i] + d * (s - lung[i])
        lato = Vector((d.z, 0, -d.x)) * rnd.uniform(-.42, .42) * r
        t = gradi(s / lung[-1])
        N = T(p + lato + Vector((0, -r * 1.0, 0)))
        if t < .30:
            for a in (0, 60, 120):
                c.aggiungi(*scatola(.016, .012, r * .62), chiaro, M=N @ Ry(a + rnd.uniform(-9, 9)), contorno=False)
            s += .17
        elif t > .70:
            q = r * rnd.uniform(.13, .30)
            c.aggiungi(*sfera(8, 5, q), chiaro, M=N, contorno=False)
            s += .095
        else:
            s += .08
    return c


def getto(col_t, largo, z0, z1, seme=2):
    """Getto del soffione: fili d'acqua e goccioloni che rimbalzano in fondo (z1 < z0)."""
    c = Costruttore()
    rnd = random.Random(seme)
    m, m2 = materiale_acqua(col_t), materiale_acqua(max(0, col_t - .15))
    for k in range(9):
        a = -1 + 2 * k / 8
        x0, x1 = a * largo * .42, a * largo * .60
        y = rnd.uniform(-.12, .10)
        fine = z1 + abs(a) ** 2 * -.42 * (z0 - z1) + rnd.uniform(0, .04)
        t = 0.0
        while t < .92:                                                     # tratti spezzati: si legge che scorre
            q = min(1.0, t + rnd.uniform(.28, .5))
            c.aggiungi(*tubo([(x0 + (x1 - x0) * w, y, z0 + (fine - z0) * w) for w in (t, q)], [.020, .028], 6), m if k % 2 else m2, contorno=False)
            t = q + .06
    for k in range(12):                                                    # goccioloni che rimbalzano sulla cuffia
        a = rnd.uniform(-1, 1)
        q = rnd.uniform(.022, .042)
        c.aggiungi(*sfera(7, 5, q), m if k % 3 else m2, M=T((a * largo * .72, -.15, z1 + .16 - .45 * a * a + rnd.uniform(-.03, .10))), contorno=False)
    return c


def vapore(palle, seme=1):
    c = Costruttore()
    for x, y, z, r in palle:
        c.aggiungi(*ico(2), velo("vapore", "#FFFFFF", .42, .25), M=T((x, y, z)) @ Rz(x * 90) @ Sc(r, r, r * .85), contorno=False)
    return c


def termometro(fascia, goccia, h=1.15):
    """Termometro corto accanto al cliente: fascia verde (da, a) e goccia, in gradi da 0 a 100."""
    c = Costruttore()
    Tu(c, [(0, 0, 0), (0, 0, h)], .105, "crema", 10)
    Tu(c, [(0, -.05, .02), (0, -.05, h - .02)], .075, "zucchero_scuro", 10, cont=False)
    a, b = (h * g / 100 for g in fascia)
    c.aggiungi(*tubo([(0, -.075, a), (0, -.075, b)], .070, 10), materiale("fascia", "fascia", emis=.25), contorno=False)
    g = h * goccia / 100
    prof = [(-.10, 0), (-.08, .055), (-.02, .085), (.04, .06), (.14, 0)]
    c.aggiungi(*tornio(prof, 10), materiale_acqua(goccia / 100), M=T((-.17, -.10, g)) @ Ry(90), contorno=True)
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


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, di fronte, come saranno gli sprite
# ---------------------------------------------------------------------------
def _posa_cliente(metti, nome, espr, x, z, k=1.0, variante="normale", rz=0):
    metti(corpo(nome, variante), x, z, k, rz=rz)
    metti(faccia(nome, espr), x, z, k, rz=rz)


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEF1EC", 0.62)
    L = 15.0
    c = Costruttore()
    c.aggiungi(*scatola(60, .1, 60), materiale("vetrina", "#D9DDD4", rough=1.0), M=T((L / 2, .74, L / 2)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, z, k=1.0, y=0.0, rz=0, ry=0):
        oggetto(pronto(c).mesh("m"), T((x, y, z)) @ Rz(rz) @ Ry(ry) @ Sc(k, k, k))

    # 1. clienti: una colonna ciascuno, una riga per espressione
    for i, n in enumerate(CLIENTI):
        for j, e in enumerate(ESPRESSIONI):
            _posa_cliente(metti, n, e, .85 + 1.30 * i, 13.42 - 1.36 * j, .98, "gonfia" if n == "pecora" and e == "bollente" else "normale")
    # 2. a destra: padrona, caldaia, lavatrice
    for i, p in enumerate(POSE_PADRONA):
        metti(padrona(p), (11.35, 12.50, 14.10)[i], 12.80, .98)
    for i, p in enumerate(POSE_CALDAIA):
        metti(caldaia(p), (11.40, 12.70, 13.85)[i], 11.02, .82)
    for i, p in enumerate(POSE_LAVATRICE):
        if i == 0:
            metti(finestrella(), 11.45, 9.50, .92, y=.2)
        metti(lavatrice(p), (11.45, 12.85, 14.12)[i], 9.56, .92, y=.10 if i == 0 else 0)
    # 3. i quattro bagni montati, a mezza scala
    k = .485
    for i, n in enumerate(BAGNI):
        x, z = 1.32 + 2.27 * i, 5.30
        q = bagno(n)
        for nome, pezzo in q.items():
            if nome in ("vasca", "tenda"):
                metti(pezzo, x + X_VASCA * k, z + PIANO * k, k, y=Y_VASCA * k)
            else:
                metti(pezzo, x, z, k)
        if n == "palestra":                                                # due docce sullo stesso tubo
            for dx in (-.65, .65):
                metti(soffione(), x + (X_VASCA + dx) * k, z + 6.30 * k, k * .8, y=Y_VASCA * k)
        else:
            metti(soffione(), x + X_VASCA * k, z + 6.75 * k, k, y=Y_VASCA * k)
        if n == "nave":
            metti(tubo_spirale(), x, z + 1.0 * k, k * 1.3, y=-.3)
            metti(acqua(percorso_spirale(), lambda f: .95 - .9 * f, .10), x, z + 1.0 * k, k * 1.3, y=-.3)
    # 4. manopole
    for n, x, z, kk in (("manopola", 10.75, 7.80, 1.0), ("timone", 13.25, 8.22, .62), ("ciambella", 14.10, 7.05, .62), ("girasole", 12.72, 6.80, .62), ("volante", 13.75, 5.75, .62)):
        metti(MANOPOLE[n](), x, z, kk, y=-.1)
    metti(rosone(), 10.75, 7.80, 1.0, y=.05)
    # 5. tubi e soffione
    metti(tubo_dritto(), 9.75, 5.25, 1.0)
    metti(tubo_curva(), 10.35, 5.25, 1.0)
    metti(tubo_valvola(), 11.55, 5.25, 1.0)
    metti(soffione(), 12.62, 5.28, 1.0)
    # 6. la fila in accappatoio, con i cartelli
    for i, n in enumerate(CLIENTI):
        x = .75 + 1.10 * i
        metti(fila(n), x, 3.20, 1.0)
        metti(faccia_fila(n, "beata" if i % 3 else "gelata"), x, 3.20, 1.0)
        metti(cartello(FASCE[n]), x, 3.20, 1.0)
    # 7. varianti e oggettini
    metti(tubo_spirale(), 9.85, 2.75, .98)                                 # con l'acqua dentro, per capire come si legge
    metti(acqua(percorso_spirale(), lambda f: .05 + .9 * f, .10), 9.85, 2.75, .98)
    for i, (n, f) in enumerate(OGGETTI.items()):
        metti(f(), 11.05 + 1.10 * i, 3.55, 1.35)
    _posa_cliente(metti, "pecora", "beata", 1.0, 1.35, 1.15, "gonfia")
    _posa_cliente(metti, "sub", "occhi_chiusi", 2.75, 1.35, 1.15)
    for i, n in enumerate(BAGNI):
        metti(vasca(n), 4.75 + 1.95 * i, 1.55, .78)
    metti(tenda("palestra"), 13.35, .55, .92)
    luce("principale", 2.2, "#FFF4E2", direzione=(0.45, 1.0, -0.75), ang=6)
    luce("riempimento", 0.8, "#E4F0EE", direzione=(-0.7, 0.8, -0.1), ang=30)
    camera(sc, (L / 2, -40, L / 2 + .2 + 40 * math.tan(rad(4))), (L / 2, 0, L / 2 + .2), orto=L + .1)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
K_TUBO = .72                               # scala dei tubi nella scena


def monta_tubo(metti, y=-.30):
    """Il tubo a serpentina, dalla manopola al soffione: mette i pezzi e restituisce il percorso dell'acqua."""
    k, R = K_TUBO, K_TUBO * RAGGIO_CURVA
    x, z, d = 0.0, 2.36, 0                  # d: verso di marcia in gradi (0 = su, 90 = destra, -90 = sinistra, 180 = giù)
    pti = [(x, y, z)]

    def verso(d):
        return math.sin(rad(d)), math.cos(rad(d))

    def dritto(l, f=tubo_dritto):
        nonlocal x, z
        u, w = verso(d)
        metti(f(l=l / k) if f is tubo_dritto else f(), T((x, y, z)) @ Ry(d) @ Sc(k, k, k))
        for i in range(1, max(2, round(l / .06)) + 1):
            q = l * i / max(2, round(l / .06))
            pti.append((x + u * q, y, z + w * q))
        x, z = x + u * l, z + w * l

    def curva(s):
        """s = 1 gira a destra, -1 a sinistra."""
        nonlocal x, z, d
        M = T((x, y, z)) @ Ry(d) @ Sc(k * s, k, k)
        metti(tubo_curva(), M)
        for p in _arco_curva(n=9)[1:]:
            pti.append(tuple(M @ Vector(p)))
        x, _, z = pti[-1]
        d += 90 * s

    curva(-1), dritto(.86), curva(1), curva(1)
    dritto(.86), dritto(k, tubo_valvola), dritto(.86)
    curva(-1), curva(-1), dritto(1.40), dritto(1.40), curva(1)
    dritto(1.22), dritto(1.22), curva(1), dritto(.76), curva(1)
    return pti, (x, z)


def render_scena():
    """Il vichingo ha gridato «più calda!» e adesso gli arriva la lava: la manopola è già sul freddo, ma il
    blu è appena partito e nel tubo c'è ancora del rosso in viaggio. Dietro aspetta il pinguino col cartello."""
    sc = svuota_scena()
    mondo(sc, "#E9F2EA", 0.60)

    def metti(c, M):
        return oggetto(pronto(c).mesh("m"), M)

    def qui(c, x, y, z, k=1.0, rz=0, ry=0):
        return metti(c, T((x, y, z)) @ Rz(rz) @ Ry(ry) @ Sc(k, k, k))

    b = bagno("pensione")
    for n in ("muro", "pavimento", "corridoio"):
        metti(b[n], I4)
    qui(b["vasca"], X_VASCA, Y_VASCA, PIANO)
    qui(b["tenda"], X_VASCA, Y_VASCA, PIANO, 1.0)
    # il cliente
    kc = 1.34
    qui(corpo("vichingo"), X_VASCA, Y_VASCA + .22, PIANO + .36, kc)
    qui(faccia("vichingo", "urla"), X_VASCA, Y_VASCA + .22, PIANO + .36, kc)
    # il tubo e l'acqua che ci viaggia dentro
    pti, (xs, zs) = monta_tubo(metti)

    def gradi(f):
        if f < .30:
            return .03
        if f < .56:
            return .03 + (f - .30) / .26 * .94
        return .97
    metti(acqua(pti, gradi, .118), I4)
    qui(soffione(), xs, -.55, zs + .02, .84)
    metti(getto(1.0, .80, zs - .10, PIANO + 2.06), T((xs, -.85, 0)))
    metti(vapore([(-1.02, -.9, 5.95, .17), (-.88, -.95, 6.22, .12), (.28, -.9, 5.88, .15), (.40, -.95, 6.18, .20), (.22, -.9, 6.52, .13), (-1.12, -.9, 6.52, .15)]), I4)
    # termometro del cliente
    qui(termometro((0, 26), 92, 1.18), .74, -.75, PIANO + .92, .92)
    # la fila nel corridoio
    qui(fila("nonna"), 1.99, .85, PIANO + .03, 1.12, rz=-8)
    qui(faccia_fila("nonna", "beata"), 1.99, .85, PIANO + .03, 1.12, rz=-8)
    qui(fila("pinguino"), 1.46, .22, PIANO, 1.08)
    qui(faccia_fila("pinguino", "gelata"), 1.46, .22, PIANO, 1.08)
    qui(cartello(FASCE["pinguino"]), 1.46, .22, PIANO, 1.08)
    # la manopola, già girata sul freddo
    qui(rosone(), 0, -.02, 1.22, .91)
    qui(manopola(), 0, -.10, 1.22, .92, ry=-48)
    # innesto sopra la manopola, e i tubicini che portano lavatrice e caldaia alla valvola
    ot = Costruttore()
    Tu(ot, [(0, -.30, 2.27), (0, -.30, 2.40)], .20, "ottone", 12)
    zv = 3.44
    for s, z0 in ((-1, 1.30), (1, 1.50)):
        Tu(ot, [(s * 1.66, -.08, z0), (s * 1.66, -.08, zv - .36), (s * 1.60, -.08, zv - .30), (s * .46, -.08, zv - .30), (s * .40, -.10, zv - .24), (s * .40, -.12, zv - .06), (s * .34, -.2, zv), (s * .24, -.3, zv)], .05, "ottone_scuro", 7)
    metti(ot, I4)
    qui(finestrella(), -1.63, -.10, .42, .82)
    qui(lavatrice("lampeggia"), -1.63, -.02, .47, .80)
    qui(caldaia("tranquilla"), 1.60, -.42, .22, .86, rz=-6)
    # oggettini sul bordo
    qui(paperella(), .36, Y_VASCA - .50, PIANO + .77, .62)
    qui(spugna(), .86, -.95, PIANO, .62, rz=15)
    luce("sole", 2.1, "#FFF0D8", direzione=(0.42, 1.0, -0.80), ang=5)
    luce("riempimento", 0.55, "#DDEFEA", direzione=(-0.7, 0.8, -0.1), ang=30)
    ld = bpy.data.lights.new("corridoio", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 14, lineare("#FFDFA8")[:3], 0.2
    ob = bpy.data.objects.new("corridoio", ld)
    ob.location = (1.45, .25, PIANO + 2.25)
    sc.collection.objects.link(ob)
    h = ALTO
    camera(sc, (0, -30, h / 2 + 30 * math.tan(rad(4))), (0, 0, h / 2 - .02), orto=h - .06)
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
    for n in CLIENTI:
        out["cliente-" + n] = lambda n=n: {"corpo": corpo(n), "faccia_beata": faccia(n, "beata")}
        out["facce-" + n] = lambda n=n: {e: faccia(n, e) for e in ESPRESSIONI_DI[n]}
        out["fila-" + n] = lambda n=n: {"corpo": fila(n), "faccia_beata": faccia_fila(n, "beata")}
    out["cliente-pecora-gonfia"] = lambda: {"corpo": corpo("pecora", "gonfia")}
    out["cartello"] = lambda: {"cartello": cartello()}
    out.update({(n if n == "manopola" else "manopola-" + n): lambda f=f: {"manopola": f()} for n, f in MANOPOLE.items()})
    out["rosone"] = lambda: {"rosone": rosone()}
    out.update({n: lambda f=f: {"ottone": f("ottone"), "vetro": f("vetro")} for n, f in TUBI.items()})
    out["soffione"] = lambda: {"soffione": soffione()}
    for gruppo, f, pose in (("caldaia", caldaia, POSE_CALDAIA), ("lavatrice", lavatrice, POSE_LAVATRICE), ("padrona", padrona, POSE_PADRONA)):
        for p in pose:
            out["%s-%s" % (gruppo, p.replace("_", "-"))] = lambda f=f, p=p, g=gruppo: {g: f(p)}
    out["finestrella"] = lambda: {"finestrella": finestrella()}
    out.update({n: lambda f=f, n=n: {n: f()} for n, f in OGGETTI.items()})
    out.update({"bagno-" + n: lambda n=n: bagno(n) for n in BAGNI})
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
