"""
Sottile, per Favore! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera guarda verso +Y (4 gradi
sopra l'orizzonte) e tutti i modelli hanno il davanti verso -Y. Origine alla base, al centro; fanno eccezione i
pezzi che girano o si agganciano: lama, carrello e volano (centro), mano (centro della manopola), fette viste
dall'alto e in volo (centro della fetta).

MISURE DELLA MACCHINA (unità del modello, origine alla base): il taglio è a z = TAGLIO, il salume scende lungo
(ASSE_X, ASSE_Y); un'unità di gioco di spessore vale U_SPESSORE; il volano sta in VOLANO; la lama scorre da
-CORSA a +CORSA. Sotto il taglio c'è posto per 28 unità di spessore, davanti a un pannello crema.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto(c).mesh(nome)):
    macchina()   lama(fotogramma 0-3)   carrello()   righello()   mano(posa)
    VOLANI[nome]()                      volano: rosso, ottone, margherita, pizza
    salume(tipo)  spago(tipo)           sprite lungo da tagliare alla quota della lama, e l'anello di spago
    fetta_profilo(tipo, spessore)       spessore in unità di gioco (SPESSORI: velo, giusta, bistecca)
    fetta_alto(tipo, posa)  fetta_volo(tipo, posa)  scarto(tipo)
    carta(posa)                         aperta, sfondata, pacchetto
    corpo(cliente), faccia(cliente, espressione)   stessa origine: si sovrappongono e basta
    etto(posa)   orsolina(posa)   fondale(nome) -> dizionario di pezzi   banco()   saracinesca()
    fascia(...) e sagome(...) servono solo alla scena: nel gioco li disegna il canvas.

Stile: facce piatte, palette «Mezzogiorno in bottega», contorno scuro sottile (Solidify a normali invertite).
Il giallo senape c'è solo nella fascia dello spessore (e nella sagoma dell'ordine che le corrisponde).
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

# Palette «Mezzogiorno in bottega»
COL = {
    "smalto": "#C62828", "crema": "#FFF3DC", "marmo": "#F3F1EC", "vena": "#D5D3CE", "marmo_piano": "#DDDCDA", "vena_piano": "#BDBBB7", "mortadella": "#F2A7A0", "salame": "#9E2B3A",
    "verde": "#1F4D3A", "ottone": "#C9983F", "acciaio": "#D5DDE2", "ghisa": "#3A3F45", "senape": "#F5B700",
    # salumi, spago e carta
    "grasso": "#F4D9CF", "pistacchio": "#8DB255", "speck": "#B5483F", "speck_scuro": "#5A2A22", "salame_scuro": "#74202E", "mortadella_scura": "#D9857F",
    "coppa": "#C05A66", "coppa_scura": "#8E3644", "spago": "#E8D3A0", "carta": "#F7EED8", "carta_2": "#E9DBBB", "carta_ombra": "#BFAE8B",
    # personaggi
    "pelle_chiara": "#F4CBAA", "pelle_pallida": "#F6D9C6", "pelle_rosata": "#F0B79A", "pelle_bruna": "#A46C49", "pelle_oliva": "#D9A273", "pelle_nonna": "#F0CDB4",
    "scottata": "#E88A74", "lilla": "#B79CCB", "lilla_2": "#CDB8DC", "grigio_capelli": "#B9BCC0", "bruno": "#5B3A2B", "rame": "#B5582F", "nero": "#2D2B33", "biondo": "#DDB169",
    "blu": "#34507C", "azzurro": "#8FB6CF", "paglia": "#E6CC90", "paglia_2": "#CDAE6B", "barba": "#C99B7C", "pelo": "#C98B4A", "pelo_scuro": "#9C6530",
    # derivati
    "contorno": "#2E262B", "inchiostro": "#2E262B", "smalto_scuro": "#8E1B1F", "crema_2": "#EFDFBF", "ottone_chiaro": "#E3BC6A", "ottone_scuro": "#94702C",
    "acciaio_2": "#AEBBC3", "acciaio_3": "#8C9AA3", "ghisa_2": "#565D65", "bianco": "#FFFFFF", "verde_medio": "#3E7A5E", "basilico": "#4F8F4A", "formaggio": "#F6E2AE",
    "pomodoro": "#D8472F", "crosta": "#CF9A55", "bocca": "#5B2430", "lingua": "#E58A8E", "guancia": "#EC948A", "rossore": "#DB5F55",
    # fondali, chiari e poco contrastati
    "piastrella": "#FBFAF6", "piastrella_2": "#F5F3ED", "fuga": "#E3E0D8", "piastrella_rossa": "#D9776F", "parete": "#F3E9D6", "ombra_salame": "#C9A29B", "ombra_salame_2": "#D8B3A8",
    "ombra_ferro": "#B9AE9D", "ferro": "#7DA08F", "ferro_2": "#9DB9AA", "cielo": "#DCEBEE", "vetrata": "#EDF4F1", "pannello_verde": "#C9DAD0", "telo_rosso": "#E9B3A8", "telo_crema": "#FBF1DF",
    "legno": "#E3C79C", "legno_2": "#D3B283", "legno_3": "#C29B69", "fieno": "#E7D29A", "fieno_2": "#D3B974", "prato": "#C5D6A4", "prato_2": "#A9C391", "tenda": "#D98E86",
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
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(contorno, list(contorno[1:]) + [contorno[0]])) > 0:
        contorno = list(reversed(contorno))                                # in senso orario: le normali guardano fuori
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


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
I4 = Matrix.Identity(4)
SPESS = 0.012          # spessore del contorno
FINITURE = {"smalto": (.22, 0.0), "smalto_scuro": (.3, 0.0), "ottone": (.32, .35), "ottone_chiaro": (.30, .30), "ottone_scuro": (.4, .3), "acciaio": (.25, .25),
            "acciaio_2": (.3, .3), "acciaio_3": (.35, .3), "ghisa": (.5, .1), "ghisa_2": (.5, .1), "bianco": (.4, 0.0)}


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


# --- superfici su cui si appoggiano i disegni: ("sfera", cx, cy, cz, rx, ry, rz), ("piano", y) o ("cil", cx, cy, rx, ry) ---
def sup(H, x, z, h=0.0):
    """Punto della superficie davanti a (x, z), staccato di h lungo la normale."""
    if H[0] == "piano":
        return Vector((x, H[1] - h, z))
    if H[0] == "cil":
        _, cx, cy, rx, ry = H
        u = max(-.985, min(.985, (x - cx) / rx))
        v = -math.sqrt(1 - u * u)
        n = Vector((u / rx, v / ry, 0)).normalized()
        return Vector((cx + u * rx, cy + v * ry, z)) + n * h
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




# ---------------------------------------------------------------------------
# L'affettatrice
# ---------------------------------------------------------------------------
TAGLIO = 1.95                       # quota della lama nella macchina
ASSE_X, ASSE_Y = 0.0, -.25          # dove scende il salume
U_SPESSORE = .05                    # un'unità di gioco di spessore
VOLANO = (1.24, -.74, 1.00)         # centro del volano
Y_LAMA, CORSA = -.45, 1.30          # la lama scorre da -CORSA a +CORSA
INCLINA = 16                        # la lama è inclinata verso chi guarda, così si vede che è tonda
M_LAMA = Rx(INCLINA)
Y_PANNELLO = .40                    # faccia del pannello crema dietro la fetta


def macchina():
    """Telaio: base di ghisa, corpo rosso, pannello crema, guida, tramoggia aperta davanti."""
    c = Costruttore()
    for s in (-1, 1):                                                      # piedini
        c.aggiungi(*tornio([(0, .15), (.05, .17), (.10, .12)], 10), mat("ghisa_2"), M=T((s * 1.05, -.45, 0)))
    B(c, 0, -.05, .16, 2.60, 1.30, .15, "ghisa", .04)
    B(c, 0, -.05, .385, 2.44, 1.16, .32, "smalto", .09)
    for z in (.30, .475):                                                  # filetti crema sul davanti
        B(c, 0, -.632, z, 2.16, .012, .022, "crema", .004, cont=False)
    D(c, 0, -.625, .388, .115, .03, "ottone", 20)                          # stemma: una margherita d'ottone
    for k in range(8):
        a = rad(45 * k)
        D(c, .058 * math.sin(a), -.655, .388 + .058 * math.cos(a), .026, .012, "crema", 8, cont=False)
    D(c, 0, -.655, .388, .034, .02, "ottone_chiaro", 10, cont=False)
    for s in (-1, 1):
        for x in (.28, .40, .52):
            E(c, s * x, -.632, .388, .018, .012, .018, "ottone_chiaro", seg=7, an=4, cont=False)
    # pannello dietro la fetta: cornice rossa, fondo crema
    zp = TAGLIO - .10
    B(c, 0, .50, (.50 + zp) / 2, 2.16, .14, zp - .50, "smalto", .06)
    B(c, 0, Y_PANNELLO + .02, (.58 + zp) / 2 - .01, 1.92, .03, zp - .70, "crema", .012, cont=False)
    # guida orizzontale della lama, con le teste d'ottone
    Tu(c, [(-1.22, .56, TAGLIO + .07), (1.22, .56, TAGLIO + .07)], .055, "acciaio", 10)
    for s in (-1, 1):
        Tu(c, [(s * 1.20, .56, TAGLIO + .07), (s * 1.30, .56, TAGLIO + .07)], .085, "ottone", 10)
        B(c, s * 1.00, .62, TAGLIO + .06, .16, .14, .60, "smalto", .04)     # montanti fra pannello e tramoggia
    # tramoggia: schiena, due sponde che si aprono in alto, bordi d'ottone
    z0, z1 = TAGLIO + .30, 3.0
    B(c, 0, .52, (z0 + z1) / 2, 1.72, .12, z1 - z0, "smalto_scuro", .03)
    B(c, 0, .455, (z0 + z1) / 2 + .01, 1.44, .02, z1 - z0 - .08, "crema_2", .008, cont=False)
    for s in (-1, 1):
        q = [(.76, z0), (.90, z0), (.98, z1 - .22), (1.10, z1), (.92, z1), (.84, z1 - .20)]
        if s < 0:
            q = [(-x, z) for x, z in reversed(q)]
        c.aggiungi(*prisma(q, 1.00), mat("smalto"), M=T((0, .02, 0)))
        Tu(c, [(s * .83, -.50, z0 + .01), (s * .91, -.50, z1 - .21), (s * 1.01, -.50, z1 + .01)], .036, "ottone", 8)
        Tu(c, [(s * .83, -.545, z0 + .10), (s * .885, -.545, z1 - .30)], .010, "crema", 5, cont=False)
        E(c, s * 1.01, -.50, z1 + .03, .055, .055, .055, "ottone_chiaro", seg=9, an=6)
    # colonnina e asse del volano
    x, y, z = VOLANO
    B(c, x - .06, -.10, .78, .30, .52, .62, "smalto", .08)
    c.aggiungi(*cilindro(14, .17, .17, .60), mat("smalto"), M=T((x, y + .42, z)) @ Rx(90))
    c.aggiungi(*cilindro(12, .075, .075, .30), mat("ottone_scuro"), M=T((x, y + .10, z)) @ Rx(90))
    # rotellina della regolazione, a sinistra
    D(c, -.98, -.625, .388, .085, .06, "ottone", 12)
    D(c, -.98, -.682, .388, .045, .02, "ghisa", 10, cont=False)
    return c


def lama(k=0):
    """Disco d'acciaio di diametro 1,7, centro nell'origine, piatto (asse z). k = 0-3: il riflesso avanza di un
    ottavo di giro per volta; dopo quattro fotogrammi il disegno torna uguale, quindi il ciclo è continuo."""
    c = Costruttore()
    n = 32
    prof = [(.0, .85), (.022, .845), (.045, .70), (.050, .66), (.050, .30), (.055, .27)]

    def riga(z, r):
        return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    # sotto e filo
    v = riga(-.02, .70) + riga(0, .85)
    c.aggiungi(v, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(reversed(range(n)))], mat("acciaio_3"))
    for j in range(len(prof) - 1):
        (za, ra), (zb, rb) = prof[j], prof[j + 1]
        v = riga(za, ra) + riga(zb, rb)
        for i in range(n):
            g = (i - 4 * k) % 16                                           # due settori di riflesso opposti
            if j <= 1:
                col = "bianco" if g in (1, 2, 3) else ("acciaio" if j else "acciaio_2")
            elif j == 2:
                col = "acciaio_3"
            else:
                col = "bianco" if g in (1, 2, 3) else ("acciaio_2" if g in (8, 9, 10, 11) else "acciaio")
            c.aggiungi(v, [[i, (i + 1) % n, (i + 1) % n + n, i + n]], mat(col), contorno=True)
    c.aggiungi(riga(.055, .27), [list(range(n))], mat("acciaio_3"))
    return _salda(c)


def _salda(c):
    """Fonde i vertici doppi (serve al contorno, che altrimenti si apre fra una faccia e l'altra)."""
    ri, nuovi, m = [], [], {}
    for p in c.v:
        q = tuple(round(x, 5) for x in p)
        if q not in m:
            m[q] = len(nuovi)
            nuovi.append(p)
        ri.append(m[q])
    c.v, c.f = nuovi, [[ri[i] for i in f] for f in c.f]
    return c


def carrello():
    """Il carrello che porta la lama: stessa origine e stessa corsa della lama. Cupola, braccio e slitta sulla guida."""
    c = Costruttore()
    d = Costruttore()
    d.aggiungi(*tornio([(.055, .24), (.09, .25), (.17, .20), (.21, .12), (.22, 0)], 16), mat("smalto"))
    d.aggiungi(*tornio([(.058, .262), (.085, .262)], 16), mat("ottone"), contorno=False)
    d.aggiungi(*tornio([(.20, .07), (.25, .065), (.27, .03), (.28, 0)], 10), mat("ottone_chiaro"))
    c.unisci(d, M_LAMA)
    y1 = .56 - Y_LAMA
    Tu(c, [(0, .10, .19), (0, .45, .30), (0, y1 - .10, .20), (0, y1, .10)], [.075, .07, .07, .08], "ghisa_2", 8)
    B(c, 0, y1, .07, .56, .24, .20, "smalto", .05)
    for s in (-1, 1):
        B(c, s * .24, y1 - .02, .07, .06, .26, .215, "ottone", .015)
    return c


def righello():
    """Righello d'ottone da mettere accanto alla fetta: 28 tacche, la cima è alla quota della lama."""
    c = Costruttore()
    h = 28 * U_SPESSORE
    B(c, 0, 0, h / 2, .15, .035, h, "ottone_chiaro", .01)
    for i in range(1, 28):
        l = .10 if i % 5 == 0 else .055
        B(c, .068 - l / 2, -.022, h - i * U_SPESSORE, l, .012, .012 if i % 5 else .017, "inchiostro", .002, cont=False)
    for z in (.035, h - .035):
        E(c, -.045, -.02, z, .014, .012, .014, "ottone_scuro", seg=6, an=4, cont=False)
    return c


# --- volani: diametro 1,2, centro nell'origine, girano attorno a y; la manopola è a M_MANOPOLA ---
R_VOLANO = .60
P_MANOPOLA = (.33, -.20, -.33)      # centro della manopola con il volano fermo


def _manopola(c):
    x, y, z = P_MANOPOLA
    Tu(c, [(x, -.02, z), (x, y + .05, z)], .035, "ottone", 8)
    E(c, x, y, z, .085, .095, .085, "crema", seg=10, an=7)


def _razze(c, col, r0=.10, r1=.52, curva=.07):
    for k in range(5):
        R = Ry(72 * k)
        pti = [(curva * math.sin(math.pi * t), 0, r0 + (r1 - r0) * t) for t in (0, .25, .5, .75, 1)]
        Tu(c, pti, [.060, .048, .042, .044, .056], col, 8, M=R)


def volano_rosso(corpo="smalto", filo="crema", mozzo="ottone"):
    c = Costruttore()
    c.aggiungi(*toro(.535, .065, 30, 8), mat(corpo))
    c.aggiungi(*toro(.535, .014, 30, 5), mat(filo), M=T((0, -.064, 0)), contorno=False)
    _razze(c, corpo)
    D(c, 0, .06, 0, .15, .13, corpo, 16)
    D(c, 0, -.07, 0, .105, .035, mozzo, 14)
    D(c, 0, -.105, 0, .045, .03, "ottone_chiaro", 8, cont=False)
    _manopola(c)
    return c


def volano_ottone():
    return volano_rosso("ottone", "ottone_chiaro", "smalto")


def volano_margherita():
    """Il cerchio è di petali bianchi, il mozzo è il bottone della margherita."""
    c = Costruttore()
    c.aggiungi(*toro(.42, .045, 26, 7), mat("verde_medio"), M=T((0, .05, 0)))
    _razze(c, "verde_medio", .10, .44, .05)
    for k in range(10):                                                    # petali lunghi: 5 grandi davanti, 5 dietro
        gr = k % 2 == 0
        E(c, 0, -.02 if gr else .03, .385, .105, .035, .215, "bianco" if gr else "crema_2", seg=10, an=7, M=Ry(36 * k))
    E(c, 0, -.05, 0, .19, .09, .19, "ottone_chiaro", seg=14, an=8)
    for k in range(12):
        a, r = rad(k * 137.5), .15 * math.sqrt((k + .5) / 12)
        E(c, r * math.sin(a), -.132 + r * .18, r * math.cos(a), .016, .012, .016, "ottone_scuro", seg=5, an=4, cont=False)
    _manopola(c)
    return c


def volano_pizza():
    """Pizza intera con cinque tagli al posto delle razze."""
    c = Costruttore()
    c.aggiungi(*toro(.525, .072, 28, 8), mat("crosta"))
    D(c, 0, .04, 0, .52, .06, "pomodoro", 28)
    n = 30
    q = [(.445 + .035 * math.sin(i * 2.1)) for i in range(n)]
    c.aggiungi(*prisma([(q[i] * math.cos(2 * math.pi * i / n), q[i] * math.sin(2 * math.pi * i / n)) for i in range(n)], .03), mat("formaggio"), M=T((0, -.03, 0)), contorno=False)
    H = ("piano", -.045)
    for k in range(5):
        R = Ry(72 * k)
        B(c, 0, -.046, .25, .018, .010, .46, "crosta", .003, M=R, cont=False)
        R2 = Ry(72 * k + 36)
        D(c, .0, -.045, .33, .078, .016, "salame", 12, M=R2, cont=False)
        for x, z in ((-.03, .35), (.03, .32), (0, .295)):
            D(c, x, -.060, z, .012, .005, "grasso", 6, M=R2, cont=False)
        decal(c, H, ellisse(.028, .055, 8), .07 if k % 2 else -.07, .175, "basilico", h=.016, gira=30, M=R2, anelli=(1.0,))
    D(c, 0, -.04, 0, .085, .05, "ottone", 14)
    _manopola(c)
    return c


VOLANI = {"rosso": volano_rosso, "ottone": volano_ottone, "margherita": volano_margherita, "pizza": volano_pizza}
POSE_MANO = ["ferma", "spinta"]


def mano(posa="ferma"):
    """Mano destra di Orsolina col guanto bianco. L'origine è il centro della manopola del volano."""
    c = Costruttore()
    sp = posa == "spinta"
    # dorso appoggiato dietro la manopola, dita che la avvolgono da sinistra
    R = Ry(18 if sp else 0)
    E(c, .075, -.10, -.075, .150, .10, .165, "bianco", Ry(-38), seg=11, an=8, M=R)
    for i in range(4):
        t = i / 3
        a = Vector((.02 + .115 * t, -.17 + .01 * i, .045 - .045 * t + .02))
        if sp:                                                             # dita tese, che spingono
            pti = [a, a + Vector((-.10, -.02, .055)), a + Vector((-.20, .02, .085 - .02 * i))]
        else:                                                              # dita chiuse sulla manopola
            pti = [a, a + Vector((-.085, -.05, .035)), a + Vector((-.135, .015, -.035)), a + Vector((-.10, .06, -.075))]
        pti = [p + Vector((0, 0, -.075 * i)) for p in pti]
        Tu(c, [tuple(p) for p in pti], [.046, .046, .040] + ([] if sp else [.034]), "bianco", 7, M=R)
    Tu(c, [(.10, -.14, .03), (.075, -.17, .12), (.015, -.15, .165) if not sp else (.045, -.15, .21)], [.055, .050, .040], "bianco", 7, M=R)
    for i in range(3):                                                     # le tre cuciture del guanto
        tratto(c, ("piano", -.195), [(.055 + .045 * i, -.045 - .035 * i), (.10 + .045 * i, -.105 - .035 * i)], .008, "acciaio_2", h=.004, M=R)
    d = Vector((.62, .02, -.78)) if not sp else Vector((.80, .02, -.60))
    d.normalize()
    p0 = Vector((.15, -.09, -.17)) if not sp else Vector((.12, -.09, -.19))
    Tu(c, [tuple(p0), tuple(p0 + d * .11)], [.120, .135], "bianco", 10)
    Tu(c, [tuple(p0 + d * .10), tuple(p0 + d * .14)], .143, "smalto", 10)
    Tu(c, [tuple(p0 + d * .13), tuple(p0 + d * .42), tuple(p0 + d * .75)], [.118, .145, .155], "azzurro", 10)
    return c


# ---------------------------------------------------------------------------
# Salumi, fette e spago
# ---------------------------------------------------------------------------
SALUMI = ["salame", "mortadella", "speck", "coppa"]
SPESSORI = {"velo": 5.5, "giusta": 11.0, "bistecca": 20.0}
LUNGO = 4.0
KY = .80                             # i salumi sono un po' schiacciati in profondità
DATI = {   # mezza larghezza, polpa, buccia
    "salame": (.45, "salame", "salame_scuro"), "mortadella": (.70, "mortadella", "mortadella_scura"),
    "speck": (.35, "speck", "speck_scuro"), "coppa": (.40, "coppa", "coppa_scura"),
}


def profondo(tipo):
    r = DATI[tipo][0]
    return r * (.62 if tipo == "mortadella" else KY)


def _sezione(tipo, n=18):
    """Contorno (x, y) della sezione del salume, con mezza larghezza r e mezza profondità profondo(tipo)."""
    r, ry = DATI[tipo][0], profondo(tipo)
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        co, si = math.cos(a), math.sin(a)
        if tipo == "speck":                                                # squadrato: superellisse
            q = (abs(co) ** 5 + abs(si) ** 5) ** (-1 / 5)
            out.append((r * q * co, ry * q * si))
        else:
            out.append((r * co / math.cos(math.pi / n), ry * si))
    return out


def _macchie(c, tipo, z0, z1, seme, H, x_max):
    """La grana del salume disegnata sul davanti, fra z0 e z1."""
    rnd = random.Random(seme)
    alto = z1 - z0
    if tipo == "speck":
        # crosta scura ai lati, faccia rossa, venatura di grasso
        r = DATI[tipo][0]
        w = r * .74
        n = max(2, int(alto / .16) + 1)
        zz = [z0 + .012 + (alto - .024) * i / (n - 1) for i in range(n)]
        def nastro(xa, xb, col, h, onda=0.0):
            v, f = [], []
            for i, z in enumerate(zz):
                o = onda * math.sin(z * 5.3 + 1.0) + onda * .5 * math.sin(z * 11)
                v += [sup(H, xa + o, z, h), sup(H, xb + o * .6, z, h), sup(H, xb + o * .6, z, -.02), sup(H, xa + o, z, -.02)]
            for i in range(n - 1):
                a, b = i * 4, i * 4 + 4
                f += [[a, a + 1, b + 1, b], [a + 1, a + 2, b + 2, b + 1], [a + 3, a, b, b + 3]]
            f += [[3, 2, 1, 0], [(n - 1) * 4 + k for k in range(4)]]
            c.aggiungi(v, f, mat(col), contorno=False)
        nastro(-w, w, "speck", .006)
        nastro(-w * .62, -w * .22, "grasso", .013, .028)
        nastro(w * .42, w * .56, "grasso", .013, .02)
        return
    fatte = []
    area = 2 * x_max * alto
    quante = int(area * {"salame": 24, "mortadella": 10, "coppa": 13}[tipo]) + 2
    for _ in range(quante * 6):
        if len(fatte) >= quante:
            break
        x, z = rnd.uniform(-x_max * .90, x_max * .90), rnd.uniform(z0, z1)
        k = math.sqrt(1 - (x / x_max * .92) ** 2)                          # di lato le macchie si stringono
        if tipo == "salame":
            a, b = rnd.uniform(.022, .048), rnd.uniform(.022, .040)
            col = "grasso"
        elif tipo == "mortadella":
            if rnd.random() < .42:
                a, b, col = rnd.uniform(.040, .058), rnd.uniform(.030, .042), "pistacchio"
            else:
                a, b, col = rnd.uniform(.050, .085), rnd.uniform(.045, .070), "grasso"
        else:
            a, b, col = rnd.uniform(.022, .040), rnd.uniform(.10, .20), "grasso"
        m = max(a, b) * 1.1
        if z - m < z0 + .008 or z + m > z1 - .008:
            if alto > 2 * m + .03:
                continue
            b = min(b, alto * .32)
            z = (z0 + z1) / 2 + rnd.uniform(-.2, .2) * max(0, alto - 2 * b)
        if any(abs(x - p) < (a + q) * 1.25 and abs(z - s) < (b + t) * 1.2 for p, s, q, t in fatte):
            continue
        fatte.append((x, z, a, b))
        n = 7
        q = [(a * k * rnd.uniform(.82, 1.12) * math.cos(2 * math.pi * i / n), b * rnd.uniform(.82, 1.12) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        gira = rnd.uniform(-22, 22) if tipo == "coppa" else rnd.uniform(0, 60) * (alto > .4)
        decal(c, H, q, x, z, col, h=.013, gira=gira, anelli=(1.0,))


def _pezzo(tipo, h, seme, cima=False):
    """Tratto di salume alto h, asse z, base piatta in z = 0. cima = True: punta tonda in alto."""
    c = Costruttore()
    r, polpa, buccia = DATI[tipo]
    ry = profondo(tipo)
    sez = _sezione(tipo)
    n = len(sez)
    zz = [(0, .985), (min(.02, h * .1), 1.0)]
    if cima:
        zz += [(h - r * .75, 1.0), (h - r * .42, .90), (h - r * .16, .66), (h, .28)]
    else:
        zz += [(h - min(.02, h * .1), 1.0), (h, .985)]
    v, f = [], []
    for z, k in zz:
        v += [(x * k, y * k, z) for x, y in sez]
    for j in range(len(zz) - 1):
        f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    f += [list(reversed(range(n))), [(len(zz) - 1) * n + i for i in range(n)]]
    if tipo == "speck":
        c.aggiungi(v, f, mat("speck_scuro"))
    else:                                                                  # le facce di lato sono di buccia: il pezzo sembra tondo
        lato = [len(set(fa)) == 4 and abs(sum(v[i][0] for i in fa[:2]) / 2) > r * .80 for fa in f]
        c.aggiungi(v, [fa for fa, s in zip(f, lato) if not s], mat(polpa))
        c.aggiungi(v, [fa for fa, s in zip(f, lato) if s], mat(buccia))
        _salda(c)
    H = ("cil", 0, 0, r, ry) if tipo != "speck" else ("piano", -ry * .985)
    _macchie(c, tipo, 0, h - (r * .75 if cima else 0), seme, H, r)
    return c


def salume(tipo):
    """Il salume lungo 4 che scende: il canvas lo taglia alla quota della lama."""
    c = _pezzo(tipo, LUNGO, 11, cima=True)
    r = DATI[tipo][0]
    z = LUNGO
    c.aggiungi(*tornio([(-.05, .10 + r * .06), (.02, .085), (.07, .11), (.10, .05)], 9), mat(DATI[tipo][2]), M=T((0, 0, z)))
    D(c, 0, -.10, z + .0, .05, .03, "ottone", 8)
    return c


def spago(tipo, M=I4):
    """Giro di spago attorno al salume, con il nodo davanti: origine al centro dell'anello."""
    c = Costruttore()
    ry = profondo(tipo) + .022
    n = 26
    pti = []
    for x, y in _sezione(tipo, n):
        k = 1 + .022 / math.hypot(x, y)
        pti.append(Vector((x * k, y * k, 0)))
    v, f, lati = [], [], 6
    for i, p in enumerate(pti):
        e = Vector((p.x, p.y, 0)).normalized()
        for k in range(lati):
            a = 2 * math.pi * k / lati
            v.append(tuple(p + e * .032 * math.cos(a) + Vector((0, 0, .036 * math.sin(a) + .012 * math.sin(i * 1.1)))))
    for i in range(n):
        for k in range(lati):
            i2, k2 = (i + 1) % n, (k + 1) % lati
            f.append([i * lati + k, i2 * lati + k, i2 * lati + k2, i * lati + k2])
    c.aggiungi(v, f, mat("spago"))
    y = -ry - .03
    E(c, 0, y - .01, 0, .055, .045, .048, "spago", seg=8, an=6)
    for s in (-1, 1):
        c.aggiungi(*tubo([(0, y, 0), (s * .09, y - .02, .055), (s * .155, y - .01, .02), (s * .10, y - .02, -.015), (0, y, 0)], .021, 5), mat("spago"))
        Tu(c, [(0, y, 0), (s * .055, y - .02, -.07), (s * .085, y - .01, -.13)], [.021, .02, .016], "spago", 5)
    if M != I4:
        c.trasforma(M)
    return c


def fetta_profilo(tipo, spessore=11.0, seme=3):
    """Fetta vista di profilo, alla stessa scala della macchina. Il velo è un po' imbarcato."""
    h = spessore * U_SPESSORE
    c = _pezzo(tipo, h, seme + int(spessore * 2))
    if spessore < 8:
        r = DATI[tipo][0]
        c.v = [(x, y, z - .075 * (x / r) ** 2 + .035 * (x / r)) for x, y, z in c.v]
        c.appoggia()
    return c


def scarto(tipo):
    """Lo scarto col suo spago, il premio di Etto."""
    c = _pezzo(tipo, .42, 5)
    c.unisci(spago(tipo), T((0, 0, .21)))
    return c


# --- fette viste dall'alto: un disco morbido che si può piegare ---
def _contorno_fetta(tipo, n=22):
    r = DATI[tipo][0]
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        co, si = math.cos(a), math.sin(a)
        if tipo == "speck":
            q = (abs(co) ** 4 + abs(si) ** 4) ** (-1 / 4)
            out.append((r * q * co, r * .80 * q * si))
        elif tipo == "coppa":
            q = 1 + .07 * math.sin(2 * a + .6) + .045 * math.sin(3 * a)
            out.append((r * q * co, r * q * si))
        else:
            out.append((r * co, r * si))
    return out


def _foglio_fetta(tipo, seme=1, spess=.045):
    """Fetta piana nel piano xz, rivolta alla camera, a maglia abbastanza fitta da poterla piegare."""
    c = Costruttore()
    r, polpa, buccia = DATI[tipo]
    q = _contorno_fetta(tipo)
    n = len(q)
    anelli = (.30, .60, .88, 1.0)
    for lato, y in ((1, -spess / 2), (-1, spess / 2)):
        v = [(0, y, 0)] + [(x * k, y, z * k) for k in anelli for x, z in q]
        f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        for j in range(3):
            o = 1 + j * n
            f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
        if lato < 0:
            f = [list(reversed(x)) for x in f]
        k = n + 2 * n
        c.aggiungi(v, f[:k], mat(polpa))
        c.aggiungi(v, f[k:], mat(buccia))
    v = [(x, -spess / 2, z) for x, z in q] + [(x, spess / 2, z) for x, z in q]
    c.aggiungi(v, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], mat(buccia))
    _salda(c)
    rnd = random.Random(seme * 17 + len(tipo))
    for y, h0 in ((-spess / 2, 1), (spess / 2, -1)):                       # la grana, davanti e dietro
        fatte = []
        quante = {"salame": 15, "mortadella": 14, "speck": 0, "coppa": 7}[tipo]
        for _ in range(200):
            if len(fatte) >= quante:
                break
            a, d = rnd.uniform(0, 360), math.sqrt(rnd.random()) * r * .74
            x, z = d * math.cos(rad(a)), d * math.sin(rad(a))
            if tipo == "mortadella":
                pis = len(fatte) % 5 < 2
                s, t, col = (rnd.uniform(.038, .055), rnd.uniform(.032, .042), "pistacchio") if pis else (rnd.uniform(.05, .08), rnd.uniform(.045, .07), "grasso")
            elif tipo == "salame":
                s, t, col = rnd.uniform(.025, .05), rnd.uniform(.022, .042), "grasso"
            else:
                s, t, col = rnd.uniform(.02, .032), rnd.uniform(.07, .13), "grasso"
            if any(math.hypot(x - p, z - w) < (max(s, t) + e) * 1.12 for p, w, e in fatte):
                continue
            fatte.append((x, z, max(s, t)))
            _macchia_piana(c, x, z, s, t, rnd.uniform(0, 180), y, h0, col)
        if tipo == "speck":
            for x, l, w in ((-.13, .19, .045), (.15, .16, .022)):
                for z in (-.5, .5):
                    _macchia_piana(c, x + z * .05, z * l, w, l * .62, 10, y, h0, "grasso")
    return c


def _macchia_piana(c, x, z, a, b, gira, y, lato, col, n=8):
    g = rad(gira)
    p = [(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p = [(x + u * math.cos(g) - w * math.sin(g), z + u * math.sin(g) + w * math.cos(g)) for u, w in p]
    f = [0] + list(range(1, n))
    c.aggiungi([(u, y - lato * .007, w) for u, w in p], [f if lato > 0 else list(reversed(f))], mat(col), contorno=False)


def arrotola(p, z0, ro, g=0.0):
    """Arriccia verso la camera la parte del foglio oltre z0 (nella direzione g, in gradi)."""
    x, y, z = p
    a = rad(g)
    u, w = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
    if w > z0:
        t = (w - z0) / ro
        y, w = -ro + (ro + y) * math.cos(t), z0 + (ro + y) * math.sin(t)
    return (u * math.cos(a) + w * math.sin(a), y, -u * math.sin(a) + w * math.cos(a))


POSE_FETTA = ["piana", "arricciata"]


def fetta_alto(tipo, posa="piana", seme=1):
    """Fetta vista dall'alto (rivolta alla camera), centro nell'origine."""
    c = _foglio_fetta(tipo, seme)
    r = DATI[tipo][0]
    if posa == "arricciata":
        c.v = [arrotola(arrotola(p, r * .22, r * .24, 28), r * .62, r * .30, 215) for p in c.v]
    else:                                                                  # appena ondulata
        c.v = [(x, y - .035 * math.sin(x / r * 3.0 + 1) * (abs(z) / r), z) for x, y, z in c.v]
    return c


def fetta_volo(tipo, posa=0):
    """Fetta che plana come un tappeto volante, 2 pose con l'onda opposta. Centro nell'origine."""
    c = _foglio_fetta(tipo, 4)
    r = DATI[tipo][0]
    s = -1 if posa else 1
    c.v = [(x * .97, y - s * .17 * r * math.sin(x / r * 3.6 + .5) + .12 * r * s * (z / r) ** 2, z) for x, y, z in c.v]
    c.trasforma(Ry(s * 9) @ Rx(-58))
    return c


# ---------------------------------------------------------------------------
# Carta oleata
# ---------------------------------------------------------------------------
POSE_CARTA = ["aperta", "sfondata", "pacchetto"]
CARTA_W, CARTA_H = 2.7, 1.9


def carta(posa="aperta"):
    """Carta da banco nel piano xz, rivolta alla camera, origine al centro del bordo basso."""
    c = Costruttore()
    if posa == "pacchetto":
        B(c, 0, 0, .42, 1.30, .42, .80, "carta", .13)
        for s in (-1, 1):                                                  # i lembi piegati ai lati
            q = [(.60, .08), (.60, .76), (.82, .62), (.86, .42), (.82, .22)]
            c.aggiungi(*prisma([(s * x, z) for x, z in (q if s > 0 else reversed(q))], .20), mat("carta_2"))
        H = ("piano", -.212)
        tratto(c, H, [(-.52, .60), (.0, .44), (.52, .60)], .009, "carta_ombra", h=.0)
        Tu(c, [(0, -.225, .02), (0, -.235, .42), (0, -.225, .815), (0, 0, .835)], .024, "spago", 6)
        Tu(c, [(-.655, -.10, .42), (-.60, -.225, .42), (0, -.24, .42), (.60, -.225, .42), (.655, -.10, .42)], .024, "spago", 6)
        E(c, 0, -.27, .42, .055, .045, .05, "spago", seg=8, an=6)
        for s in (-1, 1):
            c.aggiungi(*tubo([(0, -.27, .42), (s * .12, -.30, .53), (s * .23, -.29, .50), (s * .16, -.29, .41), (0, -.27, .42)], .022, 5), mat("spago"))
            Tu(c, [(0, -.27, .42), (s * .08, -.29, .30), (s * .15, -.28, .20)], .021, "spago", 5)
        D(c, .36, -.212, .22, .10, .008, "smalto", 14, cont=False)          # bollino della bottega
        D(c, .36, -.221, .22, .06, .006, "crema", 12, cont=False)
        return c
    # foglio: griglia con i bordi mossi e gli angoli che si alzano
    nx, nz = 15, 11
    w, h = CARTA_W, CARTA_H
    cx, cz, bx, bz = 0, h * .50, .68, .52                                  # il buco della carta sfondata

    def punto(u, t):
        x, z = (u - .5) * w, t * h
        x += .02 * math.sin(z * 9) * (abs(u - .5) * 2) ** 3
        z += .025 * math.sin(x * 7 + 1) * (abs(t - .5) * 2) ** 3
        ang = max(0, abs(u - .5) + abs(t - .5) - .82)
        y = -ang * 1.3 - .02 * math.sin(x * 3) * math.cos(z * 4)
        return x, y, z
    v, f = [], []
    for j in range(nz):
        for i in range(nx):
            v.append(punto(i / (nx - 1), j / (nz - 1)))
    m = nx * nz
    dentro = set()
    if posa == "sfondata":
        for k, (x, y, z) in enumerate(v):
            if ((x - cx) / bx) ** 2 + ((z - cz) / bz) ** 2 < 1:
                dentro.add(k)
        for k in dentro:                                                   # il buco affonda verso il banco
            x, y, z = v[k]
            v[k] = (x, y + .0, z)
    retro = [(x, y + .02, z) for x, y, z in v]
    strisce = {0: "smalto", nz - 2: "smalto"}
    for j in range(nz - 1):
        for i in range(nx - 1):
            q = [j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i]
            if all(k in dentro for k in q):
                continue
            f.append(q)
            f.append([m + k for k in reversed(q)])
    # bordo aperto: cuce davanti e dietro dove uno spigolo ha una sola faccia
    conta = {}
    for fa in f:
        if fa[0] < m:
            for a, b in zip(fa, fa[1:] + fa[:1]):
                conta[(a, b)] = 1
    f += [[b, a, a + m, b + m] for (a, b) in conta if (b, a) not in conta]
    c.aggiungi(v + retro, f, mat("carta"))
    for z in (.10, h - .10):                                               # filetto rosso stampato
        pti = [punto(i / 24, z / h) for i in range(1, 24)]
        Tu(c, [(x, y - .012, zz) for x, y, zz in pti], .013, "piastrella_rossa", 4, cont=False)
    if posa == "sfondata":
        q = [(bx * (1.14 if i % 2 else 1.0) * math.cos(2 * math.pi * i / 22), bz * (1.14 if i % 2 else 1.0) * math.sin(2 * math.pi * i / 22)) for i in range(22)]
        c.aggiungi(*prisma(q, .02), mat("ghisa_2"), M=T((cx, -.03, cz)), contorno=False)
        rnd = random.Random(4)
        for i in range(11):                                                # strappi arricciati attorno al buco
            a = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / 11
            e, t = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            p = Vector((cx, -.045, cz)) + Vector((e.x * bx, 0, e.z * bz)) * 1.10
            l, s = rnd.uniform(.26, .36), rnd.uniform(.17, .23)
            vv = [p - t * s, p + t * s, p - e * l * .45 + t * s * .55 - Vector((0, .11, 0)), p - e * l * .45 - t * s * .55 - Vector((0, .11, 0)), p - e * l * .35 - Vector((0, .24, 0))]
            vv += [q + Vector((0, .018, 0)) + e * .006 for q in vv]
            ff = [[0, 1, 2, 3], [3, 2, 4], [6, 5, 8, 7], [7, 8, 9], [1, 0, 5, 6], [2, 1, 6, 7], [4, 2, 7, 9], [3, 4, 9, 8], [0, 3, 8, 5]]
            bm = bmesh.new()
            bv = [bm.verts.new(q) for q in vv]
            for fa in ff:
                bm.faces.new([bv[k] for k in fa])
            c.aggiungi(*da_bm(bm), mat("carta_2"))
        for a in (20, 75, 130, 200, 250, 320):                             # crepe
            e = Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
            p = Vector((cx + e.x * bx * 1.05, -.03, cz + e.z * bz * 1.05))
            Tu(c, [tuple(p), tuple(p + e * .10 + Vector((.03, 0, .02))), tuple(p + e * .24)], [.012, .010, .004], "carta_ombra", 4, cont=False)
    return c


# ---------------------------------------------------------------------------
# Clienti: mezzi busti alti circa 1,3 (il bambino spunta appena)
# ---------------------------------------------------------------------------
CLIENTI = ["contessa", "muratore", "gemelle", "bambino", "farmacista", "nonna", "turista", "vigile"]
ESPRESSIONI = ["attesa", "felice", "offeso"]
# H: testa; ex, ez, er: occhi; bz, bl: bocca; gx, gz: guance; naso: quota e raggio; ciglio: colore delle sopracciglia
VOLTI = {
    "contessa": dict(H=("sfera", 0, 0, .80, .235, .235, .29), ex=.095, ez=.845, er=.054, gz=.735, gx=.150, bz=.660, bl=.060, pelle="pelle_pallida", naso=(.780, .034), ciglia=True, ciglio="lilla"),
    "muratore": dict(H=("sfera", 0, 0, .77, .30, .27, .29), ex=.112, ez=.825, er=.056, gz=.710, gx=.200, bz=.600, bl=.085, pelle="pelle_oliva", naso=(.755, .060), ciglio="nero", spesso=.019),
    "gemelle": dict(H=("sfera", 0, 0, .80, .205, .20, .23), ex=.080, ez=.825, er=.048, gz=.735, gx=.130, bz=.690, bl=.055, pelle="pelle_chiara", naso=(.765, .024), ciglio="rame"),
    "bambino": dict(H=("sfera", 0, 0, .50, .265, .25, .26), ex=.100, ez=.525, er=.062, gz=.420, gx=.175, bz=.375, bl=.070, pelle="pelle_chiara", naso=(.460, .028), ciglio="biondo"),
    "farmacista": dict(H=("sfera", 0, 0, .79, .245, .24, .30), ex=.098, ez=.830, er=.050, gz=.700, gx=.165, bz=.625, bl=.062, pelle="pelle_bruna", naso=(.755, .042), ciglio="nero"),
    "nonna": dict(H=("sfera", 0, -.02, .74, .265, .25, .27), ex=.100, ez=.775, er=.052, gz=.665, gx=.175, bz=.615, bl=.070, pelle="pelle_nonna", naso=(.705, .042), ciglio="grigio_capelli"),
    "turista": dict(H=("sfera", 0, 0, .77, .275, .255, .28), ex=.108, ez=.810, er=.057, gz=.695, gx=.185, bz=.630, bl=.085, pelle="pelle_rosata", naso=(.745, .046), ciglio="rame"),
    "vigile": dict(H=("sfera", 0, 0, .77, .265, .255, .29), ex=.104, ez=.815, er=.053, gz=.695, gx=.180, bz=.590, bl=.070, pelle="pelle_rosata", naso=(.745, .050), ciglio="bruno", spesso=.016),
    "orsolina": dict(H=("sfera", 0, -.02, .98, .30, .275, .30), ex=.112, ez=1.020, er=.055, gz=.900, gx=.195, bz=.845, bl=.090, pelle="pelle_rosata", naso=(.940, .046), ciglia=True, ciglio="grigio_capelli"),
}
X_GEMELLE = .235                     # le due teste stanno a -X e +X


def _testa_base(c, nome, M=I4, orecchie=True, collo=True):
    v = VOLTI[nome]
    H, pelle = v["H"], v["pelle"]
    sg, an = (10, 8) if nome == "gemelle" else (12, 9)                     # le gemelle hanno due teste
    E(c, *H[1:], pelle, seg=sg, an=an, M=M)
    nz, nr = v["naso"]
    p = sup(H, 0, nz, nr * .35)
    E(c, *p, nr, nr, nr * .9, pelle, seg=8, an=6, M=M)
    if orecchie:
        for s in (-1, 1):
            E(c, s * (H[4] + .005), .02, H[3] - .02, .042, .05, .065, pelle, seg=7, an=5, M=M)
    if collo:
        Tu(c, [(0, .02, H[3] - H[6] - .16), (0, .01, H[3] - H[6] * .5)], [.12, .105], pelle, 9, M=M)


def _chioma(c, H, col, k=1.05, su=.07, dietro=.03, M=I4, seg=12, an=8):
    """Calotta di capelli: un ellissoide spostato in alto e indietro, che lascia libera la fronte."""
    E(c, H[1], H[2] + dietro, H[3] + su, H[4] * k, H[5] * k, H[6] * .98, col, seg=seg, an=an, M=M)


def _busto(c, col, w=1.0, M=I4, alto=.52, d=.66):
    """Busto vestito, con le spalle tonde."""
    k = alto / .52
    c.aggiungi(*tornio([(0, .37), (.16 * k, .385), (.31 * k, .39), (.41 * k, .345), (.48 * k, .235), (.52 * k, .13)], 14), mat(col), M=M @ Sc(w, d, 1))


def _hb(w=1.0, d=.66):
    """Superficie davanti del busto, per appoggiarci bottoni e disegni."""
    return ("cil", 0, 0, .39 * w, .39 * d)


def _mani_sul_banco(c, manica, pelle, x=.40, r=.085, z=.36, mz=.09, xm=.16, polso=None):
    """Braccia piegate con le mani posate sul ripiano, davanti."""
    for s in (-1, 1):
        braccio(c, (s * x, 0, z), (s * (x + .10), -.12, .13), (s * xm, -.36, mz), r, manica, guanto=pelle)
        if polso:
            E(c, s * (xm + .055), -.352, mz + .004, r * .62, r * .82, r * .82, polso, seg=8, an=5, cont=False)


def corpo(nome):
    """Mezzo busto completo (testa compresa), senza lineamenti."""
    c = Costruttore()
    v = VOLTI[nome]
    H, p = v["H"], v["pelle"]
    if nome == "contessa":
        _busto(c, "verde", .92)
        _mani_sul_banco(c, "verde", "crema", .33, .066)
        _testa_base(c, nome)
        for i in range(11):                                                # collo di pelliccia lilla
            a = rad(-160 + 32 * i + 90 - 90)
            x, y = .285 * math.sin(a), -.215 * math.cos(a)
            c.aggiungi(*ico(1), mat("lilla" if i % 2 else "lilla_2"), M=T((x, y, .465 - .03 * math.cos(a))) @ Rz(i * 40) @ Sc(.115, .105, .100))
        E(c, 0, -.275, .355, .05, .03, .06, "ottone_chiaro", seg=8, an=6)
        _chioma(c, H, "grigio_capelli", 1.10, .08, .04)
        E(c, 0, .05, 1.10, .20, .18, .13, "grigio_capelli", seg=11, an=7)
        for s in (-1, 1):
            E(c, s * .225, -.03, .86, .07, .09, .10, "grigio_capelli", seg=8, an=6)
            E(c, s * .240, -.06, .700, .026, .026, .034, "crema", seg=6, an=5)
        c.aggiungi(*tornio([(0, .19), (.02, .20), (.085, .175), (.10, .0)], 12), mat("verde_medio"), M=T((.05, -.02, 1.16)) @ Ry(12) @ Rx(-6))
        c.aggiungi(*tornio([(.015, .205), (.045, .200)], 12), mat("crema"), M=T((.05, -.02, 1.16)) @ Ry(12) @ Rx(-6), contorno=False)
        Tu(c, [(.17, -.14, 1.20), (.24, -.13, 1.30), (.21, -.12, 1.39), (.12, -.11, 1.42)], [.022, .045, .042, .008], "lilla_2", 6)
        c.aggiungi(*toro(.074, .010, 16, 5), mat("ottone"), M=T((v["ex"], -.232, v["ez"])) @ Rz(20), contorno=False)   # monocolo con catenella
        Tu(c, [(.165, -.19, .80), (.20, -.19, .70), (.19, -.22, .58)], .007, "ottone", 4, cont=False)
    elif nome == "muratore":
        _busto(c, "bianco", 1.20)
        Hb = _hb(1.20)
        for z in (.10, .19, .28):                                          # canottiera a costine
            tratto(c, Hb, [(x, z) for x in (-.30, -.15, 0, .15, .30)], .008, "vena", h=.004)
        _mani_sul_banco(c, p, p, .43, .105, .36, .105, .21)
        for s in (-1, 1):
            E(c, s * .36, -.03, .395, .115, .14, .085, p, seg=9, an=6)
        _testa_base(c, nome)
        Tu(c, [(-.17, -.10, .50), (-.10, -.21, .455), (0, -.24, .435), (.10, -.21, .455), (.17, -.10, .50)], .045, "smalto", 7)    # fazzoletto al collo
        for s in (-1, 1):
            Tu(c, [(0, -.25, .43), (s * .05, -.29, .36), (s * .08, -.29, .31)], [.035, .04, .015], "smalto", 6)
        decal(c, H, [(-.235, .06), (-.20, -.10), (-.10, -.165), (.10, -.165), (.20, -.10), (.235, .06), (.12, .055), (-.12, .055)], 0, .640, "barba", h=.005, anelli=(.4, .75, 1.0))
        for s in (-1, 1):                                                  # baffoni
            Tu(c, [(0, -.285, .690), (s * .09, -.292, .682), (s * .165, -.262, .655)], [.040, .040, .010], "nero", 6)
        _chioma(c, H, "nero", 1.03, .05, .04)
        # cappello di carta di giornale: barchetta rovesciata
        q = [(-.36, .0), (.36, .0), (.31, .12), (.12, .15), (0, .31), (-.12, .15), (-.31, .12)]
        c.aggiungi(*prisma(q, .36), mat("carta"), M=T((0, -.02, .985)) @ Rx(-6))
        c.aggiungi(*prisma([(-.375, -.01), (.375, -.01), (.325, .115), (-.325, .115)], .43), mat("bianco"), M=T((0, -.02, .985)) @ Rx(-6))
        for z, l in ((.030, .30), (.055, .29), (.080, .28)):               # righe di giornale
            for a, b in ((-1, -.38), (-.28, .18), (.30, 1)):
                B(c, (a + b) / 2 * l, -.222, z, (b - a) * l, .012, .011, "acciaio_3", .002, cont=False, M=T((0, -.02, .985)) @ Rx(-6))
    elif nome == "gemelle":
        # un solo cappotto a quadri per due
        n, w, d = 24, 1.42, .62
        prof = [(0, .40), (.09, .405), (.18, .41), (.27, .405), (.36, .37), (.44, .29), (.49, .18)]
        for j in range(len(prof) - 1):
            (za, ra), (zb, rb) = prof[j], prof[j + 1]
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                q = [(ra * w * math.cos(a0), ra * d * math.sin(a0), za), (ra * w * math.cos(a1), ra * d * math.sin(a1), za), (rb * w * math.cos(a1), rb * d * math.sin(a1), zb), (rb * w * math.cos(a0), rb * d * math.sin(a0), zb)]
                r1, r2 = i % 3 == 0, j % 3 == 1
                c.aggiungi(q, [[0, 1, 2, 3]], mat("verde" if r1 and r2 else "verde_medio" if r1 or r2 else "crema_2"))
        v2 = [(prof[-1][1] * w * math.cos(2 * math.pi * i / n), prof[-1][1] * d * math.sin(2 * math.pi * i / n), .49) for i in range(n)]
        c.aggiungi(v2, [list(range(n))], mat("crema_2"))
        c.aggiungi([(.40 * w * math.cos(2 * math.pi * i / n), .40 * d * math.sin(2 * math.pi * i / n), 0) for i in range(n)], [list(reversed(range(n)))], mat("crema_2"))
        _salda(c)
        for z in (.12, .25, .38):
            E(c, 0, -.262 + .10 * max(0, z - .27), z, .032, .02, .032, "ottone_chiaro", seg=6, an=4, cont=False)
        for s in (-1, 1):                                                  # una mano ciascuna
            braccio(c, (s * .50, 0, .32), (s * .60, -.12, .12), (s * .24, -.38, .085), .080, "verde_medio", guanto=p)
            M = T((s * X_GEMELLE, 0, 0))
            _testa_base(c, nome, M, orecchie=False)
            Tu(c, [(s * X_GEMELLE - .13, -.06, .525), (s * X_GEMELLE, -.15, .50), (s * X_GEMELLE + .13, -.06, .525)], .045, "crema", 7)
            _chioma(c, H, "rame", 1.09, .055, .035, M, 10, 7)
            for t in (-1, 1):                                              # caschetto con le punte in fuori
                Tu(c, [(t * .195, .0, .88), (t * .215, -.015, .76), (t * .245, -.03, .66)], [.06, .06, .025], "rame", 5, M=M)
            E(c, 0, -.03, 1.06, .035, .035, .035, "smalto", seg=6, an=4, M=M)   # fiocco
            for t in (-1, 1):
                E(c, t * .075, -.03, 1.075, .062, .03, .045, "smalto", Ry(-t * 18), seg=6, an=4, M=M)
    elif nome == "bambino":
        c.aggiungi(*tornio([(0, .27), (.10, .28), (.20, .23), (.27, .11)], 12), mat("smalto"), M=Sc(1, .68, 1))
        for z in (.055, .145):
            c.aggiungi(*tornio([(z - .02, .284), (z + .02, .284 if z < .1 else .27)], 12), mat("crema"), M=Sc(1, .68, 1), contorno=False)
        _testa_base(c, nome, collo=False)
        for s in (-1, 1):                                                  # le dita aggrappate al bordo del banco
            E(c, s * .36, -.30, .075, .085, .07, .07, p, seg=9, an=6)
            for k in range(4):
                x = s * .36 + (k - 1.5) * .042
                Tu(c, [(x, -.33, .11), (x, -.385, .085), (x, -.39, .02)], .025, p, 6)
            Tu(c, [(s * .30, -.05, .10), (s * .36, -.22, .07)], .07, "smalto", 7)
        _chioma(c, H, "biondo", 1.07, .05, .04)
        for x, a in ((-.10, -28), (0, 0), (.10, 25)):                      # ciuffo ribelle
            Tu(c, [(x * .6, -.05, .77), (x * 1.0, -.06, .85), (x * 1.6 + .03, -.06, .90)], [.055, .04, .008], "biondo", 6)
        for s in (-1, 1):
            for x, z in ((.10, .445), (.145, .455), (.12, .415)):          # lentiggini
                decal(c, H, ellisse(.010, .010, 5), s * x, z, "pelo_scuro", h=.006, anelli=(1.0,))
    elif nome == "farmacista":
        _busto(c, "bianco", 1.02)
        Hb = _hb(1.02)
        decal(c, Hb, [(-.085, .16), (.085, .16), (.0, -.16)], 0, .345, "azzurro", h=.010, anelli=(.5, 1.0))
        for s in (-1, 1):                                                  # risvolti del camice
            decal(c, Hb, [(.02, -.15), (.10, .17), (.175, .13), (.15, .01)] if s > 0 else [(-.02, -.15), (-.15, .01), (-.175, .13), (-.10, .17)], 0, .33, "vena", h=.018, anelli=(.5, 1.0))
        Tu(c, [(0, -.255, .47), (0, -.292, .40), (0, -.292, .27)], [.032, .024, .034], "verde", 6, cont=False)
        _mani_sul_banco(c, "bianco", p, .37, .080)
        for w2, h2 in ((.10, .035), (.035, .10)):                          # croce verde
            B(c, .245, -.225, .315, w2, .03, h2, "verde_medio", .004, cont=False)
        _testa_base(c, nome)
        _chioma(c, H, "nero", 1.07, .065, .035)
        E(c, .06, -.09, 1.06, .20, .15, .055, "nero", Ry(10), seg=10, an=6)
        for s in (-1, 1):
            Tu(c, [(0, -.250, .690), (s * .05, -.245, .688), (s * .10, -.222, .690)], [.012, .016, .005], "nero", 5, cont=False)
            c.aggiungi(*toro(.074, .010, 16, 5), mat("inchiostro"), M=T((s * v["ex"], -.240, v["ez"])) @ Rz(s * 16), contorno=False)
        Tu(c, [(-.026, -.262, .84), (0, -.268, .85), (.026, -.262, .84)], .009, "inchiostro", 5, cont=False)
    elif nome == "nonna":
        _busto(c, "blu", 1.02)
        c.aggiungi(*tornio([(.20, .415), (.30, .42), (.42, .37), (.50, .24), (.53, .15)], 14), mat("lilla"), M=Sc(1.04, .70, 1))   # scialle
        for k in range(9):
            a = rad(-72 + 18 * k)
            E(c, .425 * math.sin(a), -.29 * math.cos(a), .195, .035, .03, .035, "lilla_2", seg=6, an=4, cont=False)
        _mani_sul_banco(c, "blu", p, .33, .072)
        _testa_base(c, nome, orecchie=False)
        # fazzoletto annodato sotto il mento, a pallini
        _chioma(c, H, "smalto", 1.13, .055, .045)
        E(c, 0, .02, 1.00, .055, .05, .05, "smalto", seg=7, an=5)
        for s in (-1, 1):
            Tu(c, [(s * .245, -.05, .86), (s * .270, -.07, .73), (s * .205, -.13, .57), (s * .06, -.215, .475)], [.070, .075, .060, .035], "smalto", 7)
            Tu(c, [(0, -.235, .475), (s * .07, -.27, .42), (s * .12, -.28, .36)], [.03, .042, .015], "smalto", 6)
        E(c, 0, -.245, .475, .045, .04, .04, "smalto", seg=7, an=5)
        Hf = ("sfera", 0, .025, .795, .265 * 1.13, .25 * 1.13, .265)
        for x, z in ((0, 1.005), (-.10, .985), (.10, .985), (-.19, .935), (.19, .935)):
            decal(c, Hf, ellisse(.017, .015, 7), x, z, "crema", h=.010, anelli=(1.0,))
        for s in (-1, 1):
            E(c, s * .09, -.200, .925, .105, .05, .045, "grigio_capelli", Ry(s * 16), seg=8, an=5)
            c.aggiungi(*toro(.074, .009, 14, 5), mat("ottone"), M=T((s * v["ex"], -.262, v["ez"])) @ Rz(s * 16), contorno=False)
        Tu(c, [(-.026, -.284, .785), (0, -.29, .795), (.026, -.284, .785)], .009, "ottone", 5, cont=False)
    elif nome == "turista":
        _busto(c, "azzurro", 1.08)
        Hb = _hb(1.08)
        for x, z, col in ((-.28, .13, "crema"), (-.16, .30, "smalto"), (-.10, .08, "smalto"), (.12, .10, "crema"), (.18, .31, "crema"), (.29, .17, "smalto"), (-.30, .31, "crema")):   # camicia a fiori
            for k in range(5):
                a = rad(72 * k)
                decal(c, Hb, ellisse(.021, .021, 5), x + .026 * math.sin(a), z + .026 * math.cos(a), col, h=.010, anelli=(1.0,))
        _mani_sul_banco(c, p, p, .39, .080)
        for s in (-1, 1):
            E(c, s * .41, -.015, .355, .125, .125, .10, "azzurro", seg=9, an=6)
            Tu(c, [(s * .14, -.14, .50), (s * .13, -.235, .36), (s * .07, -.30, .24)], .013, "ghisa", 5, cont=False)
        B(c, 0, -.33, .19, .22, .11, .145, "ghisa", .02)                   # macchina fotografica
        D(c, 0, -.38, .185, .055, .05, "acciaio_2", 10)
        D(c, 0, -.432, .185, .034, .008, "blu", 10, cont=False)
        _testa_base(c, nome)
        E(c, *sup(H, 0, .745, .022), .047, .047, .042, "scottata", seg=8, an=6)       # naso scottato dal sole
        _chioma(c, H, "rame", 1.06, .03, .05)
        for s in (-1, 1):
            E(c, s * .255, -.02, .74, .035, .07, .09, "rame", seg=7, an=5)
        N = T((0, .0, .955)) @ Rx(-8)                                      # cappello di paglia
        c.aggiungi(*tornio([(-.03, .47), (-.015, .49), (.02, .46), (.045, .27), (.05, .0)], 20), mat("paglia"), M=N @ Sc(1, .72, 1))
        c.aggiungi(*tornio([(.03, .275), (.10, .27), (.24, .235), (.29, .15), (.30, 0)], 14), mat("paglia"), M=N @ Sc(1, .90, 1))
        c.aggiungi(*tornio([(.045, .285), (.115, .278)], 14), mat("smalto"), M=N @ Sc(1, .90, 1), contorno=False)
        for r in (.33, .41):
            c.aggiungi(*tornio([(-.024, r), (-.020, r + .012)], 20), mat("paglia_2"), M=N @ Sc(1, .72, 1) @ T((0, 0, -.006)), contorno=False)
    elif nome == "vigile":
        _busto(c, "blu", 1.06)
        Hb = _hb(1.06)
        _mani_sul_banco(c, "blu", "bianco", .38, .082, polso="bianco")
        for z in (.08, .18, .28):
            for s in (-1, 1):
                decal(c, Hb, ellisse(.018, .018, 7), s * .07, z, "ottone_chiaro", h=.016, anelli=(1.0,))
        for s in (-1, 1):                                                  # spalline
            B(c, s * .33, -.02, .425, .17, .20, .035, "ottone", .012, Ry(s * 32))
        Tu(c, [(-.36, -.10, .40), (-.18, -.262, .30), (0, -.285, .20), (.18, -.262, .10)], .028, "bianco", 6, cont=False)   # bandoliera
        _testa_base(c, nome)
        c.aggiungi(*tornio([(.44, .165), (.52, .155)], 12), mat("blu"), M=Sc(1, .9, 1))
        for s in (-1, 1):                                                  # baffi a manubrio
            Tu(c, [(0, -.268, .672), (s * .075, -.275, .652), (s * .145, -.25, .668), (s * .165, -.235, .705)], [.026, .030, .018, .005], "bruno", 6)
        _chioma(c, H, "bruno", 1.04, .03, .04)
        N = T((0, -.005, .945)) @ Rx(-8)                                   # berretto bianco con la visiera
        c.aggiungi(*tornio([(0, .275), (.09, .28)], 16), mat("blu"), M=N @ Sc(1, .97, 1))
        c.aggiungi(*tornio([(.085, .285), (.17, .365), (.215, .345), (.255, .18), (.26, 0)], 16), mat("bianco"), M=N @ Sc(1, .95, 1))
        n = 11
        v1 = [(.275 * math.sin(rad(a)), -.265 * math.cos(rad(a)), .02) for a in [-72 + 144 * i / (n - 1) for i in range(n)]]
        v2 = [(.31 * math.sin(rad(a)), -.265 * math.cos(rad(a)) - .13 * math.cos(rad(a * 1.2)), -.035) for a in [-72 + 144 * i / (n - 1) for i in range(n)]]
        vv = v1 + v2 + [(x, y, z - .018) for x, y, z in v1 + v2]
        ff = [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)] + [[2 * n + i + 1, 3 * n + i + 1, 3 * n + i, 2 * n + i] for i in range(n - 1)] + [[n + i, 3 * n + i, 3 * n + i + 1, n + i + 1] for i in range(n - 1)]
        c.aggiungi(vv, ff, mat("nero"), M=N)
        D(c, 0, -.305, 1.03, .045, .02, "ottone_chiaro", 10, cont=False)
        Tu(c, [(-.13, -.17, .47), (-.10, -.27, .34), (-.02, -.30, .27)], .009, "smalto", 5, cont=False)     # fischietto al collo
        Tu(c, [(.02, -.30, .27), (.02, -.35, .27)], .038, "ottone_chiaro", 8)
        B(c, -.035, -.325, .29, .09, .04, .032, "ottone_chiaro", .008)
    return c


def _occhio(c, H, v, s, x, ez, er, espr, M):
    cig = v.get("ciglio", "inchiostro")
    if espr == "felice":
        tratto(c, H, arco(x, ez - er * .35, er * 1.10, er * 1.0, 165, 15, 8), .0130, M=M)
        ang, e0 = (25, 55), er * 1.05
    else:
        k = 1.12
        schiaccia = .72 if espr == "offeso" else 1.12
        decal(c, H, ellisse(er * k * 1.14, er * k * schiaccia * 1.16, 14), x, ez, "inchiostro", h=.009, M=M)
        decal(c, H, ellisse(er * k * .97, er * k * schiaccia * .98, 14), x, ez, "bianco", h=.014, M=M)
        pr = er * .50
        dx, dz = (er * .28, -er * .22) if espr == "attesa" else (0, 0)
        decal(c, H, ellisse(pr, pr * 1.12, 9), x + dx, ez + dz, "inchiostro", h=.021, anelli=(1.0,), M=M)
        decal(c, H, ellisse(pr * .30, pr * .30, 6), x + dx + pr * .30, ez + dz + pr * .38, "bianco", h=.026, anelli=(1.0,), M=M)
        ang, e0 = (28, 56), er * k * 1.1
    if v.get("ciglia"):
        for a in ang:
            q = rad(180 - a if s < 0 else a)
            zz = ez - (er * .35 if espr == "felice" else 0)
            tratto(c, H, [(x + e0 * math.cos(q), zz + e0 * math.sin(q)), (x + (e0 + .035) * math.cos(q), zz + (e0 + .035) * math.sin(q))], .007, lati=4, M=M)
    top = ez + er * {"attesa": 1.95, "felice": 1.65, "offeso": 1.15}[espr]
    inc = {"attesa": .006, "felice": .0, "offeso": -.030}[espr]
    sp = v.get("spesso", .011)
    tratto(c, H, [(x + s * er * 1.0, top - inc), (x, top + .012), (x - s * er * .85, top + inc)], sp, cig, h=.016, M=M)


def _lineamenti(c, nome, espr, M=I4, fetta="salame", lato=-1):
    v = VOLTI[nome]
    H = v["H"]
    ex, ez, er, bz, bl = v["ex"], v["ez"], v["er"], v["bz"], v["bl"]
    baffi = nome in ("muratore", "vigile")
    for s in (-1, 1):
        k = 1.25 if espr == "offeso" else 1.0
        decal(c, H, ellisse(.044 * k, .030 * k, 9), s * v["gx"], v["gz"], "rossore" if espr == "offeso" else "guancia", h=.006, M=M)
        if espr == "offeso" and s == lato:
            continue                                                       # quest'occhio è sotto la fetta
        _occhio(c, H, v, s, s * ex, ez, er, espr, M)
    # --- bocca ---
    if espr == "attesa":
        if nome == "contessa":                                             # labbra strette, sufficienza
            decal(c, H, [(-.035, 0), (-.012, .016), (0, .010), (.012, .016), (.035, 0), (0, -.018)], 0, bz, "smalto", h=.012, M=M)
        elif nome == "bambino":                                            # acquolina
            decal(c, H, ellisse(bl * .55, bl * .50, 11), 0, bz, "bocca", h=.012, M=M)
            tratto(c, H, [(-bl * .25, bz - bl * .30), (0, bz - bl * .42), (bl * .25, bz - bl * .30)], .016, "lingua", h=.016, M=M)
        elif nome == "vigile":                                             # fischietto in bocca
            y = sup(H, 0, bz).y
            Tu(c, [(.0, y + .01, bz), (.0, y - .06, bz - .005)], [.016, .018], "ottone_chiaro", 7, M=M)
            Tu(c, [(-.025, y - .085, bz - .015), (.025, y - .085, bz - .015)], .034, "ottone_chiaro", 9, M=M)
        else:
            tratto(c, H, arco(0, bz + bl * .30, bl * .62, bl * .40, 200, 340, 7), .010, h=.012, M=M)
    elif espr == "felice":
        q = ellisse(bl, bl * (.72 if baffi else .92), 11, 180, 360) + [(bl * .5, -.008), (0, -.012), (-bl * .5, -.008)]
        decal(c, H, q, 0, bz + bl * .40, "bocca", h=.012, M=M)
        decal(c, H, ellisse(bl * .52, bl * .24, 9), 0, bz - bl * (.10 if baffi else .24), "lingua", h=.018, M=M)
        if not baffi:
            decal(c, H, [(-bl * .72, -.004), (-bl * .5, -bl * .22), (bl * .5, -bl * .22), (bl * .72, -.004), (0, -.008)], 0, bz + bl * .34, "bianco", h=.018, anelli=(1.0,), M=M)
    else:                                                                  # offeso: bocca storta in giù
        q = [(-bl * .95, -bl * .42), (-bl * .55, bl * .10), (0, bl * .24), (bl * .55, bl * .10), (bl * .95, -bl * .42), (bl * .5, -bl * .22), (0, -bl * .12), (-bl * .5, -bl * .22)]
        decal(c, H, q, 0, bz - .002, "bocca", h=.012, M=M)
        # la fetta spiaccicata sull'occhio, con un lembo che cola
        r = max(.150, H[4] * .58)
        x, z = lato * ex * 1.02, ez + .012
        pol, buc = {"salame": ("salame", "salame_scuro"), "mortadella": ("mortadella", "mortadella_scura")}[fetta]
        n = 18
        forma = []
        for i in range(n):
            a = 2 * math.pi * i / n
            k = 1 + (.22 if math.sin(a) < -.6 else 0) + .035 * math.sin(3 * a)
            forma.append((r * k * math.cos(a), r * k * math.sin(a)))
        decal(c, H, forma, x, z, buc, h=.040, anelli=(.35, .7, 1.0), M=M)
        decal(c, H, [(u * .87, w * .87) for u, w in forma], x, z, pol, h=.052, anelli=(.35, .7, 1.0), M=M)
        for u, w, a, b, col in ((-.35, .30, .20, .16, "grasso"), (.30, .42, .15, .13, "grasso"), (.10, -.05, .17, .15, "pistacchio"), (.45, -.20, .15, .13, "grasso"), (-.42, -.28, .14, .16, "grasso"),
                                (.05, -.55, .16, .13, "grasso"), (-.05, .62, .12, .10, "pistacchio")):
            if fetta == "salame":
                col, a, b = "grasso", a * .72, b * .72
            decal(c, H, ellisse(r * a, r * b, 7), x + u * r, z + w * r, col, h=.062, anelli=(1.0,), M=M)


def faccia(nome, espr="attesa"):
    """Solo i lineamenti (occhi, sopracciglia, bocca, guance, fetta in faccia), da sovrapporre a corpo(nome)."""
    c = Costruttore()
    if nome == "gemelle":
        for s in (-1, 1):
            _lineamenti(c, nome, espr, T((s * X_GEMELLE, 0, 0)), "mortadella" if s > 0 else "salame", s)
    else:
        _lineamenti(c, nome, espr, I4, "mortadella" if nome in ("contessa", "vigile", "farmacista") else "salame", 1 if nome == "muratore" else -1)
    return c


# ---------------------------------------------------------------------------
# Orsolina
# ---------------------------------------------------------------------------
POSE_ORSOLINA = ["applauso", "braccia_conserte", "saracinesca"]


def orsolina(posa="braccia_conserte"):
    """La padrona, a mezzo busto: robusta, chignon grigio, grembiule crema, guanti bianchi."""
    c = Costruttore()
    v = VOLTI["orsolina"]
    H, p = v["H"], v["pelle"]
    c.aggiungi(*tornio([(0, .46), (.16, .50), (.34, .49), (.50, .46), (.62, .38), (.70, .24), (.75, .14)], 14), mat("azzurro"), M=Sc(1.06, .72, 1))
    # grembiule con pettorina e filetto rosso
    Hb = ("cil", 0, 0, .50 * 1.06, .50 * .72)
    q = [(-.44, -.30), (.44, -.30), (.42, -.06), (.25, -.03), (.23, .22), (-.23, .22), (-.25, -.03), (-.42, -.06)]
    decal(c, Hb, q, 0, .312, "crema", h=.020, anelli=(.35, .7, 1.0))
    tratto(c, Hb, [(-.22, .505), (0, .505), (.22, .505)], .013, "smalto", h=.026)
    for s in (-1, 1):
        Tu(c, [(s * .215, -.325, .52), (s * .235, -.27, .63), (s * .20, -.12, .715)], .032, "crema", 6, cont=False)
    _testa_base(c, "orsolina")
    _chioma(c, H, "grigio_capelli", 1.07, .07, .035)
    E(c, 0, .03, 1.355, .155, .145, .125, "grigio_capelli", seg=11, an=8)
    c.aggiungi(*tornio([(-.02, .125), (.02, .125)], 12), mat("smalto"), M=T((0, .03, 1.262)), contorno=False)
    Tu(c, [(-.19, -.06, 1.42), (.19, -.06, 1.30)], .011, "ottone", 5)
    E(c, -.20, -.06, 1.423, .028, .028, .028, "smalto", seg=7, an=5)
    for s in (-1, 1):
        E(c, s * .315, -.04, .895, .026, .026, .034, "ottone_chiaro", seg=6, an=5)
    _lineamenti(c, "orsolina", "felice" if posa == "applauso" else "attesa")
    if posa != "applauso":                                                 # sopracciglia severe
        for s in (-1, 1):
            tratto(c, H, [(s * .17, 1.150), (s * .055, 1.118)], .016, "grigio_capelli", h=.024)
    man = "azzurro"
    if posa == "braccia_conserte":
        braccio(c, (-.44, 0, .56), (-.60, -.18, .28), (.10, -.46, .36), .115, man, guanto="bianco")
        braccio(c, (.44, 0, .56), (.60, -.22, .26), (-.12, -.55, .30), .115, man, guanto="bianco")
    elif posa == "applauso":
        braccio(c, (-.44, 0, .56), (-.64, -.14, .30), (-.075, -.50, .58), .112, man, guanto="bianco")
        braccio(c, (.44, 0, .56), (.64, -.14, .30), (.075, -.50, .58), .112, man, guanto="bianco")
        for s in (-1, 1):                                                  # dita tese
            for k in range(3):
                Tu(c, [(s * .055, -.52 - .045 * (k - 1), .64), (s * .035, -.53 - .045 * (k - 1), .765)], [.036, .028], "bianco", 6)
        for a in (-62, -32, 32, 62):
            Tu(c, [(.24 * math.sin(rad(a)), -.60, .62 + .24 * math.cos(rad(a))), (.34 * math.sin(rad(a)), -.60, .62 + .34 * math.cos(rad(a)))], .014, "smalto", 5, cont=False)
    else:                                                                  # tira giù la saracinesca con il gancio
        braccio(c, (-.44, 0, .56), (-.70, -.16, .34), (-.40, -.36, .20), .112, man, guanto="bianco")
        braccio(c, (.44, 0, .58), (.74, -.14, .80), (.66, -.30, 1.22), .112, man, guanto="bianco", dita=False)
        Tu(c, [(.70, -.32, .86), (.655, -.32, 1.66)], .024, "legno_3", 7)
        Tu(c, [(.655, -.32, 1.64), (.655, -.32, 1.74), (.70, -.32, 1.79), (.75, -.32, 1.75), (.74, -.32, 1.70)], .020, "ghisa_2", 6)
    c.v = [(x, y, max(z, 0.0)) for x, y, z in c.v]
    return c


# ---------------------------------------------------------------------------
# Etto, il cane sotto il banco
# ---------------------------------------------------------------------------
POSE_ETTO = ["spera", "salta", "mastica", "pancia"]


def _testa_etto(c, M, espr):
    """Muso rivolto alla camera; origine al centro della testa."""
    H = ("sfera", 0, 0, 0, .235, .205, .205)
    E(c, *H[1:], "pelo", seg=13, an=9, M=M)
    decal(c, H, ellisse(.090, .105, 12), .095, .035, "crema", h=.006, M=M)   # macchia bianca su un occhio
    guance = 1.35 if espr == "mastica" else 1.0
    Hm = ("sfera", 0, -.165, -.075, .135 * guance, .110, .090)
    E(c, *Hm[1:], "crema", seg=12, an=8, M=M)
    E(c, 0, -.262, -.030, .048, .035, .036, "nero", seg=8, an=6, M=M)
    for s in (-1, 1):
        x = s * .092
        if espr in ("spera", "salta"):
            decal(c, H, ellisse(.050, .058, 12), x, .058, "inchiostro", h=.011, M=M)
            decal(c, H, ellisse(.042, .050, 12), x, .058, "bianco", h=.016, M=M)
            decal(c, H, ellisse(.030, .036, 10), x - .006, .068, "inchiostro", h=.022, anelli=(1.0,), M=M)
            decal(c, H, ellisse(.011, .011, 6), x + .004, .082, "bianco", h=.028, anelli=(1.0,), M=M)
        else:
            tratto(c, H, arco(x, .035, .046, .040, 165, 15, 7), .012, h=.014, M=M)
        tratto(c, H, [(x + s * .035, .122 if espr != "spera" else .112), (x - s * .025, .128 if espr != "spera" else .142)], .010, "pelo_scuro", h=.014, M=M)
    if espr in ("salta", "pancia"):                                        # bocca aperta con la lingua
        E(c, 0, -.205, -.140, .075, .055, .060, "bocca", seg=9, an=6, M=M)
        Tu(c, [(0, -.225, -.145), (.01, -.270, -.165), (.025, -.275, -.235)], [.040, .042, .030], "lingua", 7, M=M)
    elif espr == "spera":
        tratto(c, Hm, [(-.075, -.100), (-.035, -.128), (0, -.108), (.035, -.128), (.075, -.100)], .009, h=.006, M=M)
        Tu(c, [(.030, -.262, -.118), (.032, -.268, -.165)], [.022, .016], "lingua", 6, M=M)
    else:
        tratto(c, Hm, [(-.10, -.095), (-.05, -.125), (0, -.108), (.05, -.125), (.10, -.095)], .009, h=.006, M=M)
    # orecchio dritto e orecchio piegato
    c.aggiungi(*tubo([(-.135, .02, .125), (-.185, .02, .235), (-.205, .01, .325)], [.080, .062, .010], 7, .5), mat("pelo_scuro"), M=M)
    c.aggiungi(*tubo([(.135, .02, .125), (.195, .01, .225), (.245, -.045, .215), (.275, -.075, .125)], [.080, .070, .062, .012], 7, .5), mat("pelo_scuro"), M=M)


def _zampa(c, pti, r=.062, col="pelo", M=I4):
    Tu(c, pti, [r * 1.15, r, r * .92], col, 7, M=M)
    x, y, z = pti[-1]
    E(c, x, y - .02, z, r * 1.25, r * 1.4, r * .95, "crema", seg=8, an=6, M=M)


def etto(posa="spera"):
    """Bastardino tozzo color miele, lungo circa 1,1."""
    c = Costruttore()
    if posa in ("spera", "mastica"):
        Hc = ("sfera", 0, .02, .30, .275, .235, .31)
        E(c, *Hc[1:], "pelo", seg=13, an=9)
        decal(c, Hc, ellisse(.135, .175, 13), 0, .33, "crema", h=.008, anelli=(.35, .7, 1.0))
        for s in (-1, 1):
            E(c, s * .235, -.03, .13, .125, .17, .125, "pelo", seg=9, an=7)
            E(c, s * .255, -.19, .05, .090, .13, .055, "crema", seg=9, an=6)
        c.aggiungi(*tornio([(-.032, .185), (.032, .185)], 14), mat("smalto"), M=T((0, .0, .555)) @ Rx(-6))
        D(c, 0, -.175, .515, .042, .02, "ottone_chiaro", 9)
        Tu(c, [(.20, .16, .12), (.36, .14, .20), (.44, .12, .34), (.40, .10, .44)], [.055, .052, .046, .012], "pelo_scuro", 7)
        if posa == "spera":                                                # zampe giunte, muso all'insù
            for s in (-1, 1):
                Tu(c, [(s * .17, -.13, .43), (s * .15, -.29, .36), (s * .055, -.35, .45)], [.068, .060, .055], "pelo", 7)
                E(c, s * .05, -.365, .475, .055, .055, .065, "crema", seg=8, an=6)
            _testa_etto(c, T((-.02, -.02, .755)) @ Ry(-9) @ Rx(-13), "spera")
        else:
            for s in (-1, 1):
                _zampa(c, [(s * .13, -.13, .38), (s * .13, -.19, .20), (s * .125, -.20, .05)], .064)
            M = T((0, -.03, .745)) @ Ry(5)
            _testa_etto(c, M, "mastica")
            f = fetta_alto("salame", "piana", 7)                           # la fetta che spunta dalla bocca
            f.v = [arrotola(q, .1, .3, 180) for q in f.v]
            c.unisci(f, M @ T((.015, -.255, -.245)) @ Ry(12) @ Sc(.40, .40, .40))
            for x, z, r in ((-.24, -.17, .016), (.25, -.14, .018), (.21, -.22, .012)):
                E(c, x, -.25, z, r, r, r, "salame", seg=5, an=4, cont=False, M=M)
    elif posa == "salta":                                                  # in volo verso la fetta, di tre quarti
        Tu(c, [(.44, .04, .30), (.30, .03, .38), (.10, .01, .54), (-.06, 0, .74), (-.12, 0, .86)], [.12, .205, .225, .205, .14], "pelo", 12)
        E(c, .02, -.155, .575, .115, .085, .19, "crema", Ry(38), seg=10, an=7, cont=False)
        for s, dy in ((-1, -.10), (1, .14)):
            _zampa(c, [(.38, dy, .30), (.50, dy, .16), (.60 - .05 * s, dy, .05)], .068)
        for x1, z1, dy in ((-.44, .80, -.13), (-.36, .64, .10)):
            _zampa(c, [(-.12, dy, .66), (-.27, dy - .02, .68), (x1, dy - .03, z1)], .062)
        c.aggiungi(*tornio([(-.032, .185), (.032, .185)], 14), mat("smalto"), M=T((-.115, .0, .84)) @ Ry(-24))
        Tu(c, [(.50, .06, .36), (.62, .06, .46), (.64, .06, .60), (.57, .06, .68)], [.055, .052, .044, .012], "pelo_scuro", 7)
        _testa_etto(c, T((-.19, -.04, 1.02)) @ Ry(-18) @ Rx(-10), "salta")
    else:                                                                  # pancia all'aria, satollo
        E(c, .08, 0, .215, .40, .26, .215, "pelo", seg=13, an=9)
        E(c, .10, -.03, .300, .285, .225, .185, "crema", seg=12, an=8)     # pancione
        tratto(c, ("sfera", .10, -.03, .300, .285, .225, .185), [(.085, .355), (.115, .355)], .008, "pelo_scuro", h=.004)
        for x, a in ((-.17, -14), (.36, 16)):
            for dy in (-.15, .13):
                _zampa(c, [(x, dy, .34), (x + .004 * a, dy - .01, .46), (x + .010 * a + (.08 if dy > 0 else 0), dy - .03, .56)], .060)
        Tu(c, [(.44, .05, .16), (.58, .02, .11), (.68, -.02, .15), (.72, -.04, .24)], [.055, .05, .044, .012], "pelo_scuro", 7)
        c.aggiungi(*tornio([(-.032, .175), (.032, .175)], 14), mat("smalto"), M=T((-.235, -.01, .235)) @ Ry(-84) @ Sc(1, 1, 1))
        _testa_etto(c, T((-.42, -.08, .26)) @ Ry(-62) @ Rx(8), "pancia")
    c.v = [(x, y, max(z, 0.0)) for x, y, z in c.v]
    return c


# ---------------------------------------------------------------------------
# Bottega: banco comune, quattro fondali, saracinesca
# ---------------------------------------------------------------------------
POSTI = ["salumeria", "mercato", "sagra", "vagone"]
LARGO, ALTO = 4.9, 8.2               # un po' più del campo inquadrato (4,5 x 8)
Z_BANCO, Y_BANCO = 2.50, -1.20       # spigolo fra il piano inclinato, dove lavora il pollice, e il ripiano della macchina
PENDENZA = 50                        # gradi del piano in primo piano
Z_RIPIANO, Y_RIPIANO = 5.32, .62     # l'alzata dietro la macchina, dove si appoggiano i clienti
Y_MURO = 2.3
Y_ALZATA = .84


def sul_banco(x, s, h=0.0):
    """Matrice per posare sul piano inclinato un modello che sta nel piano xz: s = distanza dallo spigolo alto."""
    g = rad(PENDENZA)
    p = Vector((x, Y_BANCO - s * math.cos(g), Z_BANCO - s * math.sin(g)))
    n = Vector((0, -math.sin(g), math.cos(g)))
    return T(p + n * h) @ Rx(-(90 - PENDENZA))


def banco():
    """Il marmo in primo piano, uguale in tutti i posti: piano inclinato verso chi guarda e ripiano per la macchina."""
    c = Costruttore()
    g, w = rad(PENDENZA), LARGO / 2
    lung = (Z_BANCO + .25) / math.sin(g)
    y1, z1 = Y_BANCO - lung * math.cos(g), -.25
    v = [(-w, y1, z1), (w, y1, z1), (w, Y_BANCO, Z_BANCO), (-w, Y_BANCO, Z_BANCO), (w, Y_ALZATA, Z_BANCO), (-w, Y_ALZATA, Z_BANCO)]
    c.aggiungi(v, [[0, 1, 2, 3], [3, 2, 4, 5]], mat("marmo_piano"), contorno=False)
    Tu(c, [(-w, Y_BANCO, Z_BANCO - .02), (w, Y_BANCO, Z_BANCO - .02)], .035, "vena", 8, cont=False)
    # vene grigie larghe e rade, sul piano
    M = sul_banco(0, 0)
    H = ("piano", 0)
    for pti, r in (([(-2.4, -.55), (-1.7, -.80), (-1.2, -1.35), (-.5, -1.60), (.1, -2.15), (.5, -2.9), (1.1, -3.4)], .020), ([(-1.2, -1.35), (-1.35, -1.9), (-1.9, -2.4), (-2.4, -2.55)], .013),
                   ([(2.4, -.95), (1.8, -1.25), (1.35, -1.15), (.75, -1.75), (.1, -2.15)], .014), ([(1.35, -1.15), (1.1, -.6), (.6, -.25)], .010), ([(2.4, -2.2), (1.8, -2.45), (1.5, -3.0), (1.1, -3.4)], .016)):
        v, f = [], []
        for i, (x, z) in enumerate(pti):
            s = r * (1.0 if i % 2 else 2.4)
            v += [(x, -.004, z - s), (x + s * .4, -.004, z + s)]
        c.aggiungi(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(pti) - 1)], mat("vena_piano"), M=M, contorno=False)
    return c


def _quadro(c, x0, x1, z0, z1, y, col):
    """Rettangolo piatto rivolto alla camera."""
    c.aggiungi([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [[0, 1, 2, 3]], mat(col), contorno=False)


def _piastrelle(c, x0, x1, z0, z1, y, passo, rosse=(), a="piastrella", b="piastrella_2", rossa="piastrella_rossa"):
    """Piastrelle con le fughe: rosse = indici delle righe rosse contate dall'alto."""
    _quadro(c, x0, x1, z0, z1, y, "fuga")
    nx, nz, f = round((x1 - x0) / passo), int((z1 - z0) / passo + .99), .018
    for j in range(nz):
        for i in range(nx):
            za, zb = max(z0, z1 - (j + 1) * passo), z1 - j * passo
            col = rossa if j in rosse else (a if (i * 7 + j * 3) % 5 else b)
            _quadro(c, x0 + i * passo + f / 2, x0 + (i + 1) * passo - f / 2, za + f / 2, zb - f / 2, y - .004, col)


def _alzata(c, col_ripiano="marmo", filo="ottone"):
    """Ripiano su cui si appoggiano i clienti."""
    B(c, 0, Y_RIPIANO + .22, Z_RIPIANO - .06, LARGO, .56, .12, col_ripiano, .025)
    B(c, 0, Y_RIPIANO + .03, Z_RIPIANO - .155, LARGO, .06, .05, filo, .012, cont=False)


def _salamino(c, x, z, l, r, col, y=2.02, col2=None):
    """Salume appeso, in ombra: serve solo da sfondo."""
    Tu(c, [(x, y, z), (x, y, z - .16)], .012, "ombra_ferro", 4, cont=False)
    c.aggiungi(*tornio([(-l, .0), (-l + .05, r * .6), (-l + .16, r), (-.12, r), (-.02, r * .5), (.03, .03)], 9), mat(col), M=T((x, y, z - .18)), contorno=False)
    if col2:
        for k in range(3):
            c.aggiungi(*tornio([(-.014, r * 1.03), (.014, r * 1.03)], 9), mat(col2), M=T((x, y, z - .18 - l * (.25 + .25 * k))), contorno=False)


def ventilatore():
    """Ventilatore da soffitto: origine al centro del mozzo, le pale girano attorno a z."""
    c = Costruttore()
    Tu(c, [(0, 0, .10), (0, 0, .85)], .03, "ombra_ferro", 6)
    c.aggiungi(*tornio([(-.10, .05), (-.06, .13), (.06, .14), (.12, .06)], 12), mat("ferro_2"))
    E(c, 0, 0, -.12, .075, .075, .06, "piastrella", seg=9, an=6)
    for k in range(4):
        a = 90 * k + 28
        c.aggiungi(*blocco(.66, .20, .025, .01), mat("legno"), M=Rz(a) @ T((.46, 0, 0)) @ Rx(24))
    return c


def balla(k=1.0):
    """Balla di paglia."""
    c = Costruttore()
    B(c, 0, 0, .24, .86, .46, .48, "fieno", .05)
    for x in (-.22, .22):
        B(c, x, -.002, .24, .045, .475, .49, "fieno_2", .01, cont=False)
    rnd = random.Random(8)
    for _ in range(14):
        x, z = rnd.uniform(-.38, .38), rnd.uniform(.07, .42)
        Tu(c, [(x, -.236, z), (x + rnd.uniform(-.07, .07), -.245, z + rnd.uniform(-.03, .03))], .010, "fieno_2", 4, cont=False)
    c.trasforma(Sc(k, k, k))
    return c


def _festone(c, x0, x1, z, cala, y, n, colori):
    """Filo di bandierine."""
    def p(t):
        return Vector((x0 + (x1 - x0) * t, y, z - cala * 4 * t * (1 - t)))
    Tu(c, [tuple(p(i / 14)) for i in range(15)], .012, "ombra_ferro", 4, cont=False)
    for i in range(n):
        a, b = p((i + .12) / n), p((i + .88) / n)
        m = (a + b) / 2 - Vector((0, 0, .27))
        c.aggiungi([tuple(a), tuple(b), tuple(m)], [[2, 1, 0]], mat(colori[i % len(colori)]), M=T((0, -.01, 0)), contorno=False)


def campagna():
    """Per il vagone: striscia di campagna larga il doppio, che scorre dietro i finestrini (il disegno si ripete ogni LARGO)."""
    c = Costruttore()
    z0, L = 5.55, LARGO
    _quadro(c, -L, L, z0, 8.05, 0, "cielo")
    n = 40
    for giro, (base, amp, col, freq, y) in enumerate(((1.05, .22, "prato", 2, -.02), (.62, .13, "prato_2", 3, -.04))):
        v, f = [], []
        for i in range(n + 1):
            x = -L + 2 * L * i / n
            v += [(x, y, z0), (x, y, z0 + base + amp * math.sin(2 * math.pi * freq * x / L + giro))]
        c.aggiungi(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(n)], mat(col), contorno=False)
    for x0 in (-L, 0):
        for x, z, k in ((.55, 1.02, 1.0), (1.05, .90, .8), (3.3, 1.10, .9), (4.2, .85, 1.1)):         # cipressi
            c.aggiungi(*tornio([(0, .05), (.12, .11), (.38, .09), (.62, 0)], 7), mat("ferro"), M=T((x0 + x, -.10, z0 + z)) @ Sc(k, .3, k), contorno=False)
        x = x0 + 2.35                                                      # un casolare
        B(c, x, -.10, z0 + 1.02, .46, .05, .30, "telo_crema", .01, cont=False)
        c.aggiungi(*prisma([(-.29, 0), (0, .19), (.29, 0)], .06), mat("telo_rosso"), M=T((x, -.10, z0 + 1.16)), contorno=False)
    return c


def fondale(nome):
    """Pezzi del posto, tutti con l'origine alla base della schermata tranne «ventilatore» (posizione in POSTO_VENTILATORE)."""
    w = LARGO / 2
    m, a, out = Costruttore(), Costruttore(), {}
    if nome == "salumeria":
        _piastrelle(a, -w, w, Z_BANCO, Z_RIPIANO - .1, Y_ALZATA, LARGO / 12, rosse=(1,))
        _alzata(a)
        _quadro(m, -w, w, 5.0, ALTO, Y_MURO, "parete")
        _piastrelle(m, -w, w, 5.0, 6.55, Y_MURO - .02, LARGO / 12, rosse=(0,), rossa="telo_rosso")
        B(m, 0, Y_MURO - .06, 6.60, LARGO, .10, .07, "piastrella", .015, cont=False)
        Tu(m, [(-w, 2.02, 7.72), (w, 2.02, 7.72)], .030, "ombra_ferro", 6, cont=False)      # ganci con i salumi in ombra
        for x, l, r, col, c2 in ((-2.05, .78, .13, "ombra_salame", None), (-1.62, 1.02, .15, "ombra_salame_2", "parete"), (-1.20, .62, .11, "ombra_salame", None), (1.22, .70, .12, "ombra_salame", None)):
            _salamino(m, x, 7.70, l, r, col, col2=c2)
        out["ventilatore"] = ventilatore()
    elif nome == "mercato":
        _quadro(a, -w, w, Z_BANCO, Z_RIPIANO - .1, Y_ALZATA, "pannello_verde")
        for i in range(6):                                                 # specchiature di ferro
            x = -w + LARGO * (i + .5) / 6
            for x0, x1, z0, z1 in ((-.33, .33, 4.98, 5.02), (-.33, .33, 2.78, 2.82), (-.35, -.31, 2.78, 5.02), (.31, .35, 2.78, 5.02)):
                _quadro(a, x + x0, x + x1, z0, z1, Y_ALZATA - .006, "ferro_2")
        _alzata(a, "marmo", "verde_medio")
        _quadro(m, -w, w, 5.0, ALTO, Y_MURO, "vetrata")
        for k in range(9):                                                 # lucernario
            x = -w + LARGO * k / 8
            _quadro(m, x - .015, x + .015, 5.0, ALTO, Y_MURO - .01, "pannello_verde")
        for z in (6.0, 6.75, 7.5):
            _quadro(m, -w, w, z - .015, z + .015, Y_MURO - .01, "pannello_verde")
        for cx in (-w / 2, w / 2):                                           # due arcate di ferro
            R = 1.14
            for q, r in ((R, .055), (R - .26, .03)):
                Tu(m, [(cx + q * math.cos(rad(t)), 2.05, 6.35 + q * math.sin(rad(t))) for t in range(0, 181, 15)], r, "ferro", 7)
            for t in range(8, 180, 15):
                for d in (-7, 7):
                    p1 = (cx + (R - .02) * math.cos(rad(t)), 2.05, 6.35 + (R - .02) * math.sin(rad(t)))
                    p2 = (cx + (R - .24) * math.cos(rad(t + d)), 2.05, 6.35 + (R - .24) * math.sin(rad(t + d)))
                    Tu(m, [p1, p2], .014, "ferro", 4, cont=False)
        for x in (-w + .06, 0, w - .06):
            Tu(m, [(x, 2.0, 5.0), (x, 2.0, 6.35)], .075, "ferro", 8)
            c0 = [(0, .14), (.06, .15), (.12, .10)]
            m.aggiungi(*tornio(c0, 8), mat("ferro"), M=T((x, 2.0, 6.30)))
    elif nome == "sagra":
        n = 12
        for i in range(n):                                                 # assi di legno
            x0 = -w + LARGO * i / n
            _quadro(a, x0, x0 + LARGO / n, Z_BANCO, Z_RIPIANO - .1, Y_ALZATA, ("legno", "crema_2")[i % 2] if i % 5 else "legno")
            _quadro(a, x0 - .012, x0 + .012, Z_BANCO, Z_RIPIANO - .1, Y_ALZATA - .004, "legno_2")
        _alzata(a, "legno", "smalto")
        _quadro(m, -w, w, 5.0, ALTO, Y_MURO, "cielo")
        v = [(-w, Y_MURO - .05, 5.0)] + [(-w + LARGO * i / 12, Y_MURO - .05, 6.05 + .14 * math.sin(i * .9)) for i in range(13)] + [(w, Y_MURO - .05, 5.0)]
        m.aggiungi(v, [list(reversed(range(len(v))))], mat("prato"), contorno=False)
        ns = 14                                                            # tendone a righe con la smerlatura
        for i in range(ns):
            a0, a1 = -w * 1.0 + LARGO * i / ns, -w + LARGO * (i + 1) / ns
            t0, t1 = a0 * .45, a1 * .45
            col = "telo_rosso" if i % 2 else "telo_crema"
            m.aggiungi([(a0, 1.55, 7.30), (a1, 1.55, 7.30), (t1, 2.2, ALTO), (t0, 2.2, ALTO)], [[0, 1, 2, 3]], mat(col), contorno=False)
            mid = (a0 + a1) / 2
            q = [(a0, 7.30)] + [(mid - LARGO / ns / 2 * math.cos(rad(b)), 7.16 - .10 * math.sin(rad(b))) for b in range(0, 181, 30)] + [(a1, 7.30)]
            m.aggiungi([(x, 1.54, z) for x, z in q], [list(range(len(q)))], mat(col), contorno=False)
        for s in (-1, 1):
            _quadro(m, s * (w - .08) - .05, s * (w - .08) + .05, 5.0, 7.3, 1.75, "legno_2")
        _festone(m, -w, -.05, 7.02, .28, 1.50, 7, ["telo_rosso", "ferro_2", "fieno"])
        _festone(m, .05, w, 7.02, .28, 1.50, 7, ["ferro_2", "fieno", "telo_rosso"])
        for x, y, z, k in ((1.62, 1.75, 5.05, 1.35), (1.42, 1.75, 5.68, 1.0), (-1.75, 1.85, 5.05, 1.25)):
            m.unisci(balla(k), T((x, y, z)))
    else:
        _quadro(a, -w, w, Z_BANCO, Z_RIPIANO - .1, Y_ALZATA, "legno")
        for i in range(5):
            x = -w + LARGO * (i + .5) / 5
            B(a, x, Y_ALZATA, 3.92, .80, .04, 2.10, "crema_2", .015, cont=False)
            B(a, x, Y_ALZATA - .016, 3.92, .68, .04, 1.98, "legno", .015, cont=False)
        _alzata(a, "marmo", "ottone")
        # parete di legno con due finestrini: si costruisce attorno ai buchi, dietro scorre la campagna
        y, z0, z1 = Y_MURO - .25, 5.78, 7.42
        xx = (.30, 2.02)
        _quadro(m, -w, w, 5.0, z0, y, "legno")
        _quadro(m, -w, w, z1, ALTO, y, "crema_2")
        _quadro(m, -xx[0], xx[0], z0, z1, y, "legno")
        for s in (-1, 1):
            _quadro(m, *sorted((s * xx[1], s * w)), z0, z1, y, "legno")
            cx, lx = s * (xx[0] + xx[1]) / 2, xx[1] - xx[0]
            for dx, dz, sx, sz in ((0, -(z1 - z0) / 2, lx + .16, .10), (0, (z1 - z0) / 2, lx + .16, .10), (-lx / 2, 0, .10, z1 - z0), (lx / 2, 0, .10, z1 - z0), (0, .34, lx, .05)):
                B(m, cx + dx, y - .03, (z0 + z1) / 2 + dz, sx, .10, sz, "legno_3", .02)
            for d in (-1, 1):                                              # tendine raccolte
                x0 = cx + d * (lx / 2 - .05)
                q = [(x0, z1 - .05), (x0 - d * .46, z1 - .05), (x0 - d * .36, 6.95), (x0 - d * .13, 6.58), (x0 - d * .20, 6.05), (x0, 6.05)]
                m.aggiungi(*prisma(q, .05), mat("tenda"), M=T((0, y - .10, 0)))
                B(m, x0 - d * .08, y - .15, 6.58, .20, .05, .055, "ottone_chiaro", .01, cont=False)
        B(m, 0, y - .04, 7.62, LARGO, .10, .07, "ottone_chiaro", .015, cont=False)
        Tu(m, [(0, y - .06, 6.55), (0, y - .28, 6.55), (0, y - .30, 6.72)], .028, "ottone", 7)   # lampada d'ottone
        D(m, 0, y - .01, 6.55, .085, .05, "ottone", 12)
        m.aggiungi(*tornio([(0, .22), (.03, .22), (.24, .10), (.27, .05)], 12), mat("ottone_chiaro"), M=T((0, y - .30, 6.70)))
        E(m, 0, y - .30, 6.70, .085, .085, .075, "crema", seg=9, an=6, cont=False)
        cp = campagna()
        cp.trasforma(T((0, Y_MURO + .1, 0)))
        out["campagna"] = cp
    out["muro"], out["alzata"] = m, a
    return out


POSTO_VENTILATORE = (1.62, 1.55, 7.42)


def saracinesca():
    """Saracinesca del finale, larga quanto il campo: origine alla base della barra."""
    c = Costruttore()
    w, h, n = LARGO, 5.4, 27
    v, f = [], []
    prof = []
    for i in range(n):                                                     # doghe ondulate
        z = .16 + (h - .16) * i / n
        d = (h - .16) / n
        prof += [(-.010, z), (-.055, z + d * .30), (-.055, z + d * .62), (-.010, z + d * .92)]
    prof.append((-.01, h))
    for y, z in prof:
        v += [(-w / 2, y, z), (w / 2, y, z)]
    tutte = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(prof) - 1)]
    c.aggiungi(v, [q for i, q in enumerate(tutte) if i % 4 != 3], mat("acciaio"), contorno=False)
    c.aggiungi(v, [q for i, q in enumerate(tutte) if i % 4 == 3], mat("acciaio_3"), contorno=False)
    B(c, 0, .0, h / 2, w, .02, h, "acciaio_2", .005)
    B(c, 0, -.04, .09, w, .16, .18, "smalto", .03)
    B(c, 0, -.125, .09, w - .2, .012, .025, "crema", .004, cont=False)
    for s in (-1, 1):                                                      # maniglie
        Tu(c, [(s * .85 - .16, -.12, .10), (s * .85 - .14, -.22, .12), (s * .85 + .14, -.22, .12), (s * .85 + .16, -.12, .10)], .028, "ottone", 7)
    D(c, 0, -.06, 3.0, .62, .04, "crema", 26)                              # insegna: una fetta di salame sorridente
    D(c, 0, -.10, 3.0, .50, .04, "salame_scuro", 24, cont=False)
    D(c, 0, -.125, 3.0, .45, .04, "salame", 24, cont=False)
    H = ("piano", -.165)
    for x, z, r in ((-.27, .15, .05), (.05, .32, .045), (.29, .10, .055), (-.20, -.24, .045), (.22, -.26, .05), (0, .12, .04), (-.34, -.06, .035), (.36, -.12, .03), (-.12, .29, .03)):
        decal(c, H, ellisse(r, r * .85, 8), x, 3.0 + z, "grasso", h=.004, anelli=(1.0,))
    for s in (-1, 1):
        tratto(c, H, arco(s * .13, 3.0 - .02, .055, .05, 165, 15, 7), .016, h=.012)
    tratto(c, H, arco(0, 3.0 - .08, .13, .10, 200, 340, 8), .016, h=.012)
    return c


# ---------------------------------------------------------------------------
# Solo per la scena: fascia e sagome dell'ordine (nel gioco le disegna il canvas)
# ---------------------------------------------------------------------------
def piatto(nome, colore=None, forza=.85):
    """Colore quasi pieno, come lo disegnerebbe il canvas."""
    chiave = "piatto_" + nome
    if chiave not in _MAT:
        m = materiale(chiave, colore or nome, rough=1.0, emis=forza)
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    return _MAT[chiave]


def fascia(da, a, x0=-.93, x1=.93, righe=False):
    """Fascia dello spessore, nel sistema della macchina: da e a in unità di gioco sotto il taglio."""
    c = Costruttore()
    z1, z0 = TAGLIO - da * U_SPESSORE, TAGLIO - a * U_SPESSORE
    y = Y_PANNELLO - .02
    c.aggiungi(*scatola(x1 - x0, .02, z1 - z0), piatto("senape", forza=1.0), M=T(((x0 + x1) / 2, y, (z0 + z1) / 2)))
    if righe:
        n = 9
        for i in range(n):
            x, d = x0 + (x1 - x0) * i / n, (x1 - x0) / n * .45
            c.aggiungi([(x, y - .013, z0), (x + d, y - .013, z0), (x + d * 1.4, y - .013, z1), (x + d * .4, y - .013, z1)], [[0, 1, 2, 3]], piatto("crema"), contorno=False)
    for z in (z0, z1):
        c.aggiungi(*scatola(x1 - x0, .02, .022), piatto("inchiostro"), M=T(((x0 + x1) / 2, y - .008, z)), contorno=False)
    return c


def sagome(spessori, fatte, colore="salame", passo=.40, k=1.0):
    """L'ordine disegnato sulla carta: le fette chieste di profilo, quelle fatte piene, quella di adesso gialla, le altre vuote."""
    c = Costruttore()
    n = len(spessori)
    for i, s in enumerate(spessori):
        h, w = max(.05, s * U_SPESSORE * .42) * k, .29 * k
        x = (i - (n - 1) / 2) * passo
        B(c, x, -.03, h / 2, w + .036, .012, h + .036, "inchiostro", .004, cont=False)
        m = mat(colore) if i < fatte else piatto("senape", forza=1.0) if i == fatte else mat("carta")
        c.aggiungi(*scatola(w, .012, h), m, M=T((x, -.042, h / 2)), contorno=False)
        if i < fatte:                                                      # segno di spunta
            tratto(c, ("piano", -.05), [(x - .06, h + .10), (x - .015, h + .055), (x + .085, h + .17)], .016, "verde_medio")
    return c


# ---------------------------------------------------------------------------
# Scena, luci, camera
# ---------------------------------------------------------------------------
def nuova_scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    _BLOCCHI[0] = 0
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
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EEF1EC", 0.62)
    L = 16.0
    c = Costruttore()
    c.aggiungi(*scatola(60, .1, 60), materiale("vetrina", "#D3DAD6", rough=1.0), M=T((L / 2, 1.15, L / 2)), contorno=False)
    oggetto(c.mesh("vetrina"))

    def metti(c, x, z, k=1.0, y=0.0, M=I4):
        oggetto(pronto(c).mesh("m"), T((x, y, z)) @ M @ Sc(k, k, k))

    # 1. clienti: una colonna ciascuno, una riga per espressione
    for i, n in enumerate(CLIENTI):
        for j, e in enumerate(ESPRESSIONI):
            x, z = .82 + 1.29 * i, 14.30 - 1.52 * j
            metti(corpo(n), x, z, .97)
            metti(faccia(n, e), x, z, .97)
    # 2. Orsolina ed Etto
    for i, p in enumerate(POSE_ORSOLINA):
        metti(orsolina(p), 11.42 + 1.72 * i, 13.85, 1.0)
    for i, p in enumerate(POSE_ETTO):
        metti(etto(p), (11.15, 12.28, 13.56, 15.02)[i], (12.05, 12.05, 12.05, 12.12)[i], 1.02)
    # 3. la macchina montata e i suoi pezzi
    x, z, k = 1.95, 6.85, 1.08
    metti(macchina(), x, z, k)
    metti(volano_rosso(), x + VOLANO[0] * k, z + VOLANO[2] * k, k, VOLANO[1] * k)
    metti(mano("ferma"), x + (VOLANO[0] + P_MANOPOLA[0]) * k, z + (VOLANO[2] + P_MANOPOLA[2]) * k, k, (VOLANO[1] + P_MANOPOLA[1]) * k)
    metti(lama(0), x - .70 * k, z + TAGLIO * k, k, Y_LAMA * k, M_LAMA)
    metti(carrello(), x - .70 * k, z + TAGLIO * k, k, Y_LAMA * k)
    metti(righello(), x - .85 * k, z + (TAGLIO - 28 * U_SPESSORE) * k, k, .32 * k)
    for i, n in enumerate(VOLANI):
        metti(VOLANI[n](), 4.95 + 1.45 * i, 9.72, 1.05)
    for i in range(4):
        metti(lama(i), 4.72 + 1.02 * i, 8.25, .56, 0, Rx(62))
    metti(carrello(), 8.88, 8.05, 1.15)
    metti(mano("ferma"), 4.95, 7.32, 1.05)
    metti(mano("spinta"), 5.98, 7.32, 1.05)
    metti(righello(), 6.98, 6.62, .9)
    for i, p in enumerate(POSE_CARTA):
        metti(carta(p), (8.04, 9.70)[i] if i < 2 else 9.60, 6.75 if i < 2 else 5.45, .58 if i < 2 else .95)
    # 4. salumi interi, con il giro di spago (coppa: due)
    for i, t in enumerate(SALUMI):
        x = (11.0, 12.36, 13.66, 14.86)[i]
        metti(salume(t), x, 7.05, 1.02)
        metti(spago(t), x, 8.55, 1.02)
        if t == "coppa":
            metti(spago(t), x, 9.75, 1.02)
    # 5. fette: un blocco per tipo
    for i, t in enumerate(SALUMI):
        x, k = .95 + 2.28 * i, .80 if t != "mortadella" else .64
        for j, s in enumerate(SPESSORI.values()):
            metti(fetta_profilo(t, s), x + (-.42, -.42, .58)[j], (5.98, 5.22, 5.30)[j], k)
        metti(scarto(t), x + .58, 6.32, .62)
        metti(fetta_alto(t, "piana"), x - .42, 4.55, k * .86)
        metti(fetta_alto(t, "arricciata"), x + .58, 4.55, k * .86)
        metti(fetta_volo(t, 0), x - .42, 3.76, k * .86)
        metti(fetta_volo(t, 1), x + .58, 3.76, k * .86)
    # 6. i quattro posti e la saracinesca
    k = .385
    for i, n in enumerate(POSTI):
        x, z = 1.22 + 2.05 * i, .14
        metti(banco(), x, z, k)
        for nome, pezzo in fondale(n).items():
            if nome == "ventilatore":
                metti(pezzo, x + POSTO_VENTILATORE[0] * k, z + POSTO_VENTILATORE[2] * k, k, POSTO_VENTILATORE[1] * k)
            elif nome == "campagna":                                       # si vede solo quel che sta nel fondale
                p = Costruttore()
                p.unisci(pezzo)
                p.v = [(max(-LARGO / 2, min(LARGO / 2, a)), b, c_) for a, b, c_ in p.v]
                metti(p, x, z, k)
            else:
                metti(pezzo, x, z, k)
    metti(saracinesca(), 9.72, .45, .42)
    metti(ventilatore(), 9.72, 3.35, .95)
    # 7. due montaggi: la fetta buona nella fascia e la carta con il ventaglio
    x, z, k = 13.20, .75, 1.10
    metti(macchina(), x, z, k)
    metti(volano_margherita(), x + VOLANO[0] * k, z + VOLANO[2] * k, k, VOLANO[1] * k)
    f = salume("mortadella")
    metti(f, x, z + (TAGLIO - 10.8 * U_SPESSORE) * k, k, ASSE_Y * k)
    metti(fascia(9, 13.5), x, z, k)
    metti(righello(), x - .86 * k, z + (TAGLIO - 28 * U_SPESSORE) * k, k, .30 * k)
    metti(lama(1), x + CORSA * .92 * k, z + TAGLIO * k, k, Y_LAMA * k, M_LAMA)
    metti(carrello(), x + CORSA * .92 * k, z + TAGLIO * k, k, Y_LAMA * k)
    luce("principale", 1.9, "#FFF4E2", direzione=(0.26, 1.0, -0.40), ang=12)      # quasi frontale: le ombre non cadono sui vicini
    luce("riempimento", 0.8, "#E4F0EE", direzione=(-0.7, 0.8, -0.1), ang=30)
    camera(sc, (L / 2, -40, L / 2 + 40 * math.tan(rad(4))), (L / 2, 0, L / 2), orto=L + .15)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
K_MACCHINA = 1.16


def ventaglio(metti, tipo, M, n=4, k=.70):
    """Fette buone aperte a ventaglio sulla carta."""
    for i in range(n):
        a = -40 + 80 * i / (n - 1)
        metti(fetta_alto(tipo, "piana", 1 + i % 2), M @ T((.52 * math.sin(rad(a)), -.05 - .045 * i, .34 * math.cos(rad(a)))) @ Ry(a) @ Sc(k, k, k))


def render_scena():
    """Il salame è sceso e il suo bordo è appena entrato nella fascia gialla: la lama sta arrivando da sinistra. Sulla carta
    ci sono le sagome dell'ordine e le fette già fatte, una plana giù. La contessa aspetta, Etto spera."""
    sc = svuota_scena()
    mondo(sc, "#F4F1EA", 0.60)

    def metti(c, M):
        return oggetto(pronto(c).mesh("m"), M)

    def qui(c, x, y, z, k=1.0, M=I4):
        return metti(c, T((x, y, z)) @ M @ Sc(k, k, k))

    for nome, pezzo in fondale("salumeria").items():
        metti(pezzo, T(POSTO_VENTILATORE) if nome == "ventilatore" else I4)
    metti(banco(), I4)
    # la macchina, con il salame sceso fin dentro la fascia
    k, zm, ym = K_MACCHINA, Z_BANCO + .01, -.35
    A = T((0, ym, zm)) @ Sc(k, k, k)
    metti(macchina(), A)
    metti(righello(), A @ T((-.86, Y_PANNELLO - .08, TAGLIO - 28 * U_SPESSORE)))
    metti(fascia(9.0, 13.5, x0=-.77), A)
    metti(salume("salame"), A @ T((ASSE_X, ASSE_Y, TAGLIO - 11.4 * U_SPESSORE)))
    metti(spago("salame"), A @ T((ASSE_X, ASSE_Y, TAGLIO + .86)))
    metti(volano_rosso(), A @ T(VOLANO) @ Ry(24))
    pm = Ry(24) @ Vector(P_MANOPOLA)
    metti(mano("ferma"), A @ T(Vector(VOLANO) + pm))
    xl = -.96
    metti(lama(0), A @ T((xl, Y_LAMA, TAGLIO)) @ M_LAMA)
    metti(carrello(), A @ T((xl, Y_LAMA, TAGLIO)))
    # clienti all'alzata
    for n, e, x, y, kc in (("contessa", "attesa", -1.56, 1.02, 1.22), ("muratore", "felice", 1.60, 1.10, 1.06)):
        qui(corpo(n), x, y, Z_RIPIANO - .02, kc)
        qui(faccia(n, e), x, y, Z_RIPIANO - .02, kc)
    # la carta sul marmo, con l'ordine e le fette
    kc = .98
    P = sul_banco(-.18, 2.28, .02) @ Sc(kc, kc, kc)
    metti(carta("aperta"), P)
    metti(sagome([5.5, 5.5, 5.5, 5.5, 11, 5.5], 4, passo=.40, k=1.25), P @ T((0, -.02, 1.38)))
    ventaglio(metti, "salame", P @ T((-.02, 0, .32)), 3, .86)
    # l'ultima fetta tagliata plana ancora, ed Etto la guarda
    qui(fetta_volo("salame", 0), 1.60, -3.2, 1.90, .92, Ry(-16))
    # Etto, seduto in basso a destra, tutto dentro il quadro
    qui(etto("spera"), 1.56, -4.2, .36, 1.05)
    luce("sole", 1.75, "#FFF6E8", direzione=(0.40, 1.0, -0.85), ang=5)
    luce("riempimento", 0.55, "#E6EEF2", direzione=(-0.7, 0.8, -0.1), ang=30)
    h = 8.0
    camera(sc, (0, -30, h / 2 + 30 * math.tan(rad(4))), (0, 0, h / 2), orto=h)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def _in_fila(pezzi, passo):
    """Mette i pezzi uno accanto all'altro: {nome: (Costruttore, spostamento)}."""
    n = len(pezzi)
    return {k: (c, ((i - (n - 1) / 2) * passo, 0, 0)) for i, (k, c) in enumerate(pezzi.items())}


def cataloghi():
    """Nome del file -> funzione che dà {nome oggetto: Costruttore}, oppure (Costruttore, posizione) per i gruppi in fila."""
    out = {"affettatrice": lambda: {"affettatrice": macchina()}, "carrello": lambda: {"carrello": carrello()}, "righello": lambda: {"righello": righello()}}
    out.update({"lama-%d" % k: lambda k=k: {"lama": lama(k)} for k in range(4)})
    out.update({"volano-" + n: lambda f=f: {"volano": f()} for n, f in VOLANI.items()})
    out.update({"mano-" + p: lambda p=p: {"mano": mano(p)} for p in POSE_MANO})
    for t in SALUMI:
        out["salume-" + t] = lambda t=t: {"salume": salume(t)}
        out["spago-" + t] = lambda t=t: {"spago": spago(t)}
        out["scarto-" + t] = lambda t=t: {"scarto": scarto(t)}
        out["fette-profilo-" + t] = lambda t=t: _in_fila({n: fetta_profilo(t, s) for n, s in SPESSORI.items()}, 1.7)
        for p in POSE_FETTA:
            out["fetta-%s-%s" % (t, p)] = lambda t=t, p=p: {"fetta": fetta_alto(t, p)}
        for p in (0, 1):
            out["fetta-%s-volo-%d" % (t, p + 1)] = lambda t=t, p=p: {"fetta": fetta_volo(t, p)}
    out.update({"carta-" + p: lambda p=p: {"carta": carta(p)} for p in POSE_CARTA})
    for n in CLIENTI:
        out["cliente-" + n] = lambda n=n: {"corpo": corpo(n), "faccia_attesa": faccia(n, "attesa")}
        out["facce-" + n] = lambda n=n: {e: faccia(n, e) for e in ESPRESSIONI}
    out.update({"etto-" + p: lambda p=p: {"etto": etto(p)} for p in POSE_ETTO})
    out.update({"orsolina-" + p.replace("_", "-"): lambda p=p: {"orsolina": orsolina(p)} for p in POSE_ORSOLINA})
    for n in POSTI:
        out["bottega-" + n] = lambda n=n: {k: ((c, POSTO_VENTILATORE) if k == "ventilatore" else c) for k, c in fondale(n).items()}
    out["banco"] = lambda: {"banco": banco()}
    out["saracinesca"] = lambda: {"saracinesca": saracinesca()}
    return out


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        pulisci_oggetti()
        for n, q in f().items():
            c, p = q if isinstance(q, tuple) else (q, (0, 0, 0))
            oggetto(pronto(c).mesh(n, per_glb=True), T(p), nome=n)
        bpy.context.view_layer.update()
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
