"""
Tieni l'Ombrello! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera guarda verso +Y e
tutti i modelli hanno il davanti verso -Y. Origine alla base, al centro. Eccezioni, perché si agganciano
o girano: ombrello (origine nell'impugnatura, asta lungo +Z), lancetta (centro del perno).
Misure: la facciata è larga 4 come lo schermo in verticale (cinque colonne da 0,8), un piano è alto 1,2.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    ermengarda(posa)          posa in POSE_ERMENGARDA; il risultato ha .mano (punto dell'impugnatura) e
                              .inclina (gradi, positivi verso destra): matrice_ombrello(c) mette l'ombrello in mano
    ombrello(stato, fantasia) stato in STATI_OMBRELLO, fantasia in FANTASIE
    COSE[nome]()              brioche, giornale, lettera, geranio (contorno chiaro già pronto)
    vicino(nome, posa)        VICINI x POSE_VICINO; .mano = dove va disegnata la cosa offerta
    sagramoro(posa)           seduto: la stessa origine della panchina()
    filo(panno, piegato)      PANNI, dritto o piegato verso destra (a sinistra si specchia)
    vaso(grandezza)  piccioni(volo)  comignolo()  tenda_righe()  tendone(sfondato)  lancetta()  cesto()
    modulo(quartiere, tipo)   QUARTIERI x TIPI_MODULO; quadrante_grande() sta dietro la lancetta
    PIAZZA[nome]()            selciato, panchina, fontana, bancarella, orologio
    profilo_paese()           cielo() e ricciolo(), scie() servono solo alla scena: nel gioco li disegna il canvas.

Stile: facce piatte, palette «Alba a Borgo Appeso». Facciate senza contorno e quasi senza contrasto; ostacoli
con il contorno viola inchiostro più spesso; cose da prendere con un bordo chiaro. L'arancio #FF8A1F e il rosso
#E3262E non compaiono in nessun modello: sono riservati all'ombrello che sta per rovesciarsi (li tinge il canvas).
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

# Palette «Alba a Borgo Appeso»
COL = {
    "albicocca": "#FFCFA3", "cipria": "#F7C9C0", "lilla": "#CDB9EA", "burro": "#FBE6A9", "tegola": "#D9805F", "ombra": "#8FA9D6",
    "ottanio": "#1E6F78", "magenta": "#D6246E", "borsetta": "#F4C430", "inchiostro": "#3A2C52", "piccione": "#8E93B8",
    # personaggi
    "contorno": "#3A2C52", "contorno_chiaro": "#FFFDF4", "pelle": "#F6CDB4", "pelle_2": "#E9B596", "pelle_bruna": "#B07A56", "guancia": "#EE8F97",
    "bocca": "#6B2A44", "lingua": "#F08C96", "bianco": "#FFFFFF", "crema": "#FFF6E3", "argento": "#DAD6E6", "ottanio_scuro": "#15525B",
    "ottanio_chiaro": "#3C929A", "calze": "#E9D3D8", "cuoio": "#7A4A3C", "cuoio_scuro": "#55334A", "borsetta_scura": "#D29E1C",
    "bigodino": "#A98BD8", "vestaglia": "#8FC3BC", "corvino": "#4A3A5E", "rame": "#B96A48", "maglia": "#7FB0D8", "ottone": "#DDB04E",
    "violino": "#B4643C", "giacca": "#5C4B7C", "gilet": "#7C9A6A", "pantaloni": "#8C7A9C", "paglia": "#F0D58A", "nastro": "#5E8F88",
    # ombrello
    "magenta_2": "#E8508E", "magenta_scuro": "#9C1853", "manico": "#7A4A3C", "ferro": "#5B5470", "scorza": "#F9CB80", "scorza_scura": "#DDAE74", "polpa": "#FFDC9E", "polpa_2": "#FFE8BE",
    "corallo": "#EA7488", "corallo_scuro": "#AE4866", "pizzo": "#FFF7F0", "pizzo_2": "#EFE2F4", "pizzo_scuro": "#C6AEDD",
    # cose e ostacoli
    "crosta": "#E0A045", "crosta_2": "#C9812F", "carta": "#FBF3E0", "carta_2": "#E4D8C6", "ceralacca": "#B52A5C", "foglia": "#5E9E6E", "foglia_2": "#7DB97F",
    "fiore": "#F0628C", "coccio": "#C96F55", "coccio_2": "#DC8E70", "lenzuolo": "#F7F4FF", "righe": "#7FA6DE", "calzino_1": "#56A79C", "calzino_2": "#E9B93C",
    "calzino_3": "#A987D6", "mutandoni": "#F6A8BE", "corda": "#8A6A5A", "molletta": "#E9C06A", "petto": "#B3B7D6", "piccione_2": "#6D7199", "becco": "#EBC05C",
    "mattone": "#C4705A", "mattone_2": "#D68B70", "malta": "#A85A4C", "latta": "#AEB6CC", "latta_2": "#8D96B4", "tenda_1": "#5E9FA0", "tenda_2": "#FFF3DC",
    "tendone_1": "#6FAE7C", "lancetta": "#4A3C68", "vimini": "#D2A15E", "vimini_2": "#B7834A",
    # facciate: tinte vicine fra loro, perché lo sfondo non si confonda con gli ostacoli
    "cipria_2": "#F9D6CE", "cipria_3": "#EFBAB4", "cipria_4": "#E3AAB0", "fiorellino": "#EE9DB0", "verdino": "#BFCDB0", "verdino_2": "#AFC2A6",
    "burro_2": "#FDEFC6", "burro_3": "#F2D791", "burro_4": "#E5C684", "celestino": "#C9D8E4", "celestino_2": "#B7C9DC",
    "coppo": "#E59F82", "coppo_2": "#DF9276", "coppo_3": "#EBAE92", "calce": "#FBDCC6", "calce_2": "#FDE8D8", "calce_3": "#EEC3A8",
    "pietra": "#D3C3EC", "pietra_2": "#CBB9E7", "pietra_3": "#DBCEF0", "giunto": "#BBA7DC", "quadrante": "#F6EFFB", "vano": "#C3B2DA", "vano_2": "#D3C4E6",
    # piazza e lontananza
    "selce": "#EADFEA", "selce_2": "#DCCFE2", "selce_3": "#F3EAEF", "panca": "#4F9A78", "panca_2": "#3C7F63", "conchiglia": "#FBE3DC", "conchiglia_2": "#F0C9C6",
    "acqua": "#9FD0E8", "acqua_2": "#CDE8F4", "legno": "#C08F62", "legno_2": "#A5754D", "mela": "#D9667A", "limone": "#F6DC6A", "cavolo": "#8FC07C",
    "lontano": "#CDB9EA",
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


def materiale_contorno_render(nome="contorno"):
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
    em.inputs["Color"].default_value = lineare(nome)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare(nome)
    _MAT[nome] = m
    return m


def materiale_contorno_glb(nome="contorno"):
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale(nome + "_glb", nome, rough=1.0)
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

    def contorna(self, spess, colore="contorno", pari=True):
        """Contorno scuro: Solidify (offset +1, normali invertite, senza bordo) applicato
        alle sole facce marcate (colore «contorno» o «contorno_chiaro»); del risultato si tiene il guscio esterno."""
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
        mod.use_even_offset = pari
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
        self.aggiungi(vs2, fs2, materiale_contorno_render(colore), contorno=False)
        return self

    def mesh(self, nome, per_glb=False):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            if per_glb and m.name in ("contorno", "contorno_chiaro"):
                m = materiale_contorno_glb(m.name)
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
SPESS = 0.012          # contorno dei personaggi
SPESS_OSTACOLO = 0.020 # contorno degli ostacoli: si devono leggere per primi
FINITURE = {"ottone": (0.35, 0.3), "latta": (0.4, 0.25), "latta_2": (0.4, 0.25), "ferro": (0.5, 0.2), "acqua": (0.2, 0.0), "acqua_2": (0.2, 0.0),
            "ceralacca": (0.35, 0.0), "borsetta": (0.45, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.75, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def tinta_piatta(nome):
    """Colore pieno che non prende ombre (luminoso di suo): per le sagome lontane."""
    if nome not in _MAT:
        m = materiale(nome, nome, rough=1.0, emis=1.0)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Specular IOR Level"].default_value = 0
    return _MAT[nome]


def velo(nome, colore, alfa, emis=0.0):
    """Materiale semitrasparente (aria calda e scie della scena)."""
    if nome not in _MAT:
        m = materiale(nome, colore, rough=1.0, emis=emis)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alfa
    return _MAT[nome]


def pronto(c):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh().
    c.stile: None = personaggio, "ostacolo" = scuro spesso, "cosa" = scuro sottile più bordo chiaro, "sfondo" = niente."""
    if not getattr(c, "contornato", False):
        s = getattr(c, "stile", None)
        if s == "cosa":
            marcate, n = list(c.bordo), len(c.v)
            c.contorna(0.034, "contorno_chiaro")
            c.v[n:] = [(x, y + .06, z) for x, y, z in c.v[n:]]             # il bordo chiaro sta dietro a quello scuro
            c.bordo = marcate + [False] * (len(c.f) - len(marcate))
            c.contorna(0.010)
        elif s != "sfondo":
            c.contorna(SPESS_OSTACOLO if s == "ostacolo" else SPESS, pari=not getattr(c, "stoffa", False))
        c.contornato = True
    return c


def stile(c, s):
    c.stile = s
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



def attaccapezzo(c, M):
    """Trasforma tutto il pezzo, compresi i punti di aggancio (.mano) e l'inclinazione dell'ombrello."""
    c.trasforma(M)
    if getattr(c, "mano", None) is not None:
        c.mano = M @ Vector(c.mano)
    return c


def alla_base(c):
    """Origine alla base: abbassa il pezzo (e i suoi punti) finché la z minima è 0."""
    return attaccapezzo(c, T((0, 0, -c.zmin())))


def griglia(P, col, spess=.016, cont=True, colore=None, buco=None):
    """Guscio sottile chiuso da una griglia di punti P[riga][colonna] (righe dall'alto in basso, colonne da
    sinistra a destra viste di fronte). colore(riga, colonna) sceglie la tinta di ogni quadretto,
    buco(riga, colonna) dice quali quadretti mancano."""
    c = Costruttore()
    nr, nc = len(P), len(P[0])
    P = [[Vector(p) for p in r] for r in P]

    def normale(i, j):
        a = P[i][min(j + 1, nc - 1)] - P[i][max(j - 1, 0)]
        b = P[max(i - 1, 0)][j] - P[min(i + 1, nr - 1)][j]
        return a.cross(b).normalized()                                     # verso la camera (-Y)
    def manca(i, j):
        return not (0 <= i < nr - 1 and 0 <= j < nc - 1) or bool(buco and buco(i, j))
    v = [tuple(P[i][j] + normale(i, j) * spess / 2) for i in range(nr) for j in range(nc)]
    v += [tuple(P[i][j] - normale(i, j) * spess / 2) for i in range(nr) for j in range(nc)]
    o, gruppi = nr * nc, {}
    for i in range(nr - 1):
        for j in range(nc - 1):
            if manca(i, j):
                continue
            a, b, d, e = i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j
            q = gruppi.setdefault(colore(i, j) if colore else col, [])
            q.append([e, d, b, a])
            q.append([o + a, o + b, o + d, o + e])
            if manca(i - 1, j):
                q.append([a, b, o + b, o + a])
            if manca(i + 1, j):
                q.append([d, e, o + e, o + d])
            if manca(i, j - 1):
                q.append([e, a, o + a, o + e])
            if manca(i, j + 1):
                q.append([b, d, o + d, o + b])
    # un solo gruppo di vertici per tutte le tinte, così il contorno resta chiuso
    base = c.aggiungi(v, [], mat(col))
    for nome, facce in gruppi.items():
        m = mat(nome)
        if m not in c.mats:
            c.mats.append(m)
        for fa in facce:
            c.f.append([base + k for k in fa])
            c.m.append(c.mats.index(m))
            c.bordo.append(cont)
    return c


def stella(r1, r2, n=5):
    return [((r1 if k % 2 == 0 else r2) * math.sin(math.pi * k / n), (r1 if k % 2 == 0 else r2) * math.cos(math.pi * k / n)) for k in reversed(range(2 * n))]


# ---------------------------------------------------------------------------
# Volti: gli stessi lineamenti per tutti, grandi abbastanza da leggersi a 30 pixel
# ---------------------------------------------------------------------------
def viso(c, H, espr, M=I4, ciglio="argento", guance=True, dz=0.0, bz=0.0):
    """espr: serena, sforzo, urla, stordita, felice. H è la testa (sfera), dz sposta gli occhi, bz la bocca."""
    _, cx, _, cz, rx, _, rz = H
    k = rx / .20
    ex, ez, b = .082 * k, cz + .015 * k + dz, cz - .100 * k + bz
    for s in (-1, 1):
        x = cx + s * ex
        if espr == "serena":
            decal(c, H, ellisse(.026 * k, .036 * k, 9), x, ez, "inchiostro", M=M, anelli=(1.0,))
            decal(c, H, ellisse(.009 * k, .011 * k, 6), x + .009 * k, ez + .014 * k, "bianco", h=.018, M=M, anelli=(1.0,))
            tratto(c, H, arco(x, ez + .052 * k, .036 * k, .018 * k, 150, 30, 5), .009 * k, ciglio, M=M)
        elif espr == "sforzo":
            tratto(c, H, [(x + s * .034 * k, ez + .032 * k), (x - s * .026 * k, ez), (x + s * .034 * k, ez - .030 * k)], .012 * k, M=M)
            tratto(c, H, [(x + s * .045 * k, ez + .068 * k), (x - s * .030 * k, ez + .046 * k)], .011 * k, ciglio, M=M)
        elif espr == "urla":
            decal(c, H, ellisse(.056 * k, .062 * k, 12), x, ez + .008 * k, "bianco", M=M, anelli=(.5, 1.0))
            tratto(c, H, ellisse(.056 * k, .062 * k, 13, 0, 360.0 - .2, x, ez + .008 * k), .007 * k, M=M)
            decal(c, H, ellisse(.018 * k, .020 * k, 7), x - s * .008 * k, ez + .004 * k, "inchiostro", h=.020, M=M, anelli=(1.0,))
            tratto(c, H, arco(x, ez + .088 * k, .040 * k, .020 * k, 150, 30, 5), .010 * k, ciglio, M=M)
        elif espr == "stordita":
            for a in (-1, 1):
                tratto(c, H, [(x - .030 * k, ez - a * .030 * k), (x + .030 * k, ez + a * .030 * k)], .011 * k, M=M)
        elif espr == "felice":
            tratto(c, H, arco(x, ez - .012 * k, .036 * k, .036 * k, 165, 15, 6), .012 * k, M=M)
        if guance:
            q = 1.55 if espr == "sforzo" else 1.0
            decal(c, H, ellisse(.033 * k * q, .024 * k * q, 9), cx + s * .128 * k, cz - .062 * k, "guancia", h=.007, M=M, anelli=(.6, 1.0))
    if espr == "serena":
        tratto(c, H, arco(cx, b + .022 * k, .050 * k, .036 * k, 200, 340, 7), .010 * k, "bocca", M=M)
    elif espr == "sforzo":
        decal(c, H, ellisse(.022 * k, .018 * k, 8), cx, b, "bocca", M=M, anelli=(1.0,))
    elif espr in ("urla", "stordita"):
        q = 1.0 if espr == "urla" else .72
        decal(c, H, ellisse(.052 * k * q, .066 * k * q, 12), cx, b - .006 * k, "bocca", M=M, anelli=(.5, 1.0))
        decal(c, H, ellisse(.032 * k * q, .024 * k * q, 8), cx, b - .040 * k * q, "lingua", h=.018, M=M, anelli=(1.0,))
    elif espr == "felice":
        decal(c, H, ellisse(.062 * k, .070 * k, 10, 180, 360), cx, b + .030 * k, "bocca", M=M, anelli=(.5, 1.0))
        decal(c, H, ellisse(.034 * k, .020 * k, 8), cx, b - .022 * k, "lingua", h=.018, M=M, anelli=(1.0,))


def naso(c, H, r, col, z=None, M=I4):
    p = sup(H, H[1], H[3] - .030 * H[4] / .2 if z is None else z, r * .3)
    E(c, *p, r, r, r * .9, col, seg=8, an=6, M=M)


def braccio(c, spalla, gomito, mano, r, manica, pelle, M=I4, mano_r=None, fin=.80):
    """Manica curva dalla spalla al polso e mano tonda; fin = dove finisce la manica."""
    a, g, m = Vector(spalla), Vector(gomito), Vector(mano)
    g2 = g + (g - (a + m) / 2) * .5

    def q(t):
        return a * (1 - t) ** 2 + g2 * 2 * t * (1 - t) + m * t * t
    Tu(c, [q(fin * .9), q((1 + fin) / 2), q(1)], [r * .72, r * .68, r * .62], pelle, 7, M=M)
    Tu(c, [q(fin * t) for t in (0, .2, .4, .6, .8, 1)], [r * 1.05, r * 1.1, r, r * .96, r * .95, r * 1.08], manica, 7, M=M)
    hr = mano_r or r * 1.02
    E(c, *m, hr, hr * .92, hr, pelle, seg=7, an=5, M=M)


# ---------------------------------------------------------------------------
# Ermengarda (alta circa 1,2, testa un terzo del corpo)
# ---------------------------------------------------------------------------
# gambe e braccia: (gomito/ginocchio, mano/caviglia); punta = direzione della scarpa in gradi (0 = verso la camera, giù)
POSE = {
    # plana: braccio destro su, l'altro fa da bilanciere con la borsetta, piedini penzoloni
    "plana": dict(espr="serena", dx=((.335, -.06, .80), (.33, -.14, 1.02)), sx=((-.36, -.06, .56), (-.43, -.16, .62)), gambe=(((-.10, -.02, .14), (-.10, .00, .02)), ((.10, -.05, .15), (.115, .02, .05))),
                  piedi=(38, 52), testa=(0, -3), gonna=0, borsa=("sx", 8), inclina=-6, piuma=0),
    # plana sporta verso destra: corpo a pendolo, gambe che restano indietro
    "sporta": dict(espr="felice", dx=((.33, -.06, .82), (.30, -.14, 1.04)), sx=((-.37, -.05, .62), (-.47, -.12, .74)), gambe=(((-.14, -.02, .15), (-.21, .04, .05)), ((.04, -.05, .14), (-.03, .03, .02))),
                   piedi=(55, 55), testa=(0, 12), gonna=0, borsa=("sx", 26), ruota=(0, 17, 0), inclina=4, piuma=-34),
    # picchiata: tutta stretta, una mano sul manico e una sul cappello, gonna e piuma che vanno in su
    "picchiata": dict(espr="sforzo", dx=((.31, -.05, .82), (.285, -.12, 1.07)), sx=((-.33, -.08, .82), (-.215, -.15, 1.03)), gambe=(((-.055, -.02, .13), (-.05, -.01, -.02)), ((.055, -.02, .13), (.05, -.01, -.02))),
                      piedi=(82, 82), testa=(-4, 0), gonna=1, borsa=("alto", 0), inclina=0, piuma=70),
    # tulipano: a testa in giù, gambe all'aria, mutandoni in vista
    "tulipano": dict(espr="urla", dx=((.34, -.10, .74), (.50, -.16, .66)), sx=((-.37, -.10, .74), (-.52, -.14, .86)), gambe=(((-.20, -.14, .14), (-.36, -.05, .00)), ((.10, -.12, .10), (.06, -.20, -.10))),
                     piedi=(10, 60), testa=(-6, 6), gonna=.6, borsa=("sx", 0), ruota=(-14, 158, 0), inclina=-20, piuma=40),
    # capitombolo: raggomitolata, a mezza capriola
    "capitombolo": dict(espr="stordita", dx=((.35, -.10, .62), (.33, -.28, .40)), sx=((-.36, -.10, .60), (-.40, -.27, .74)), gambe=(((-.16, -.32, .27), (-.17, -.36, .06)), ((.16, -.34, .30), (.23, -.44, .14))),
                        piedi=(0, -20), testa=(10, -10), gonna=.3, borsa=("sx", 30), ruota=(0, 78, 0), inclina=118, piuma=25),
    # atterrata composta: ombrello chiuso come un bastone da passeggio
    "atterrata": dict(espr="felice", dx=((.33, -.03, .52), (.42, -.17, .60)), sx=((-.33, -.10, .50), (-.17, -.31, .52)), gambe=(((-.10, 0, .14), (-.10, 0, .06)), ((.10, 0, .14), (.10, 0, .06))),
                      piedi=(0, 0), testa=(0, -5), gonna=0, borsa=("sx", 0), inclina=128, piuma=0),
    # seduta nella fontana: gambe avanti, cappello bagnato, braccia larghe
    "fontana": dict(espr="stordita", dx=((.36, -.08, .62), (.47, -.18, .78)), sx=((-.37, -.08, .58), (-.47, -.20, .50)), gambe=(((-.15, -.34, .30), (-.20, -.52, .22)), ((.15, -.34, .30), (.20, -.52, .22))),
                    piedi=(-62, -62), testa=(6, 6), gonna=.15, borsa=("sx", 0), inclina=38, piuma=-60, bagnata=True),
}
POSE_ERMENGARDA = list(POSE)


def borsetta(c, M):
    """Borsetta con l'origine in cima ai manici."""
    v, f = prisma([(-.115, -.27), (.115, -.27), (.135, -.13), (.095, -.095), (-.095, -.095), (-.135, -.13)], .095)
    c.aggiungi(v, f, mat("borsetta"), M=M)
    c.aggiungi(*prisma([(-.126, -.165), (.126, -.165), (.130, -.13), (.092, -.092), (-.092, -.092), (-.130, -.13)], .110), mat("borsetta_scura"), M=M, contorno=False)
    E(c, 0, -.062, -.165, .024, .016, .024, "crema", seg=7, an=5, cont=False, M=M)
    Tu(c, [(-.075, 0, -.10), (-.062, 0, -.03), (0, 0, .0), (.062, 0, -.03), (.075, 0, -.10)], .015, "borsetta_scura", 6, M=M)


def ermengarda(posa="plana"):
    P = POSE[posa]
    c = Costruttore()
    g = P["gonna"]
    # gambe, dietro e sotto il cappottino
    for s, (gin, cav), a in zip((-1, 1), P["gambe"], P["piedi"]):
        anca = (s * .10, 0, .30)
        Tu(c, [anca, tuple((Vector(anca) + Vector(gin)) / 2), gin, cav], [.072, .068, .060, .050], "calze", 7)
        N = T(cav) @ Rx(a)
        c.aggiungi(*tornio([(-.01, .062), (.085, .066), (.10, .058)], 8), mat("cuoio"), M=N)
        E(c, 0, -.055, -.012, .066, .105, .050, "cuoio", seg=8, an=5, M=N)
        B(c, 0, -.05, -.052, .125, .20, .022, "cuoio_scuro", .008, M=N, cont=False)
    # mutandoni e sottogonna, visibili quando la gonna si alza
    if g:
        for s in (-1, 1):
            E(c, s * .105, 0, .285, .125, .125, .105, "lenzuolo", seg=8, an=5)
    # cappottino: la campana si apre verso l'alto quando cade
    r0, z0 = .285 + .075 * g, .20 + .13 * g
    prof = [(z0 + .035, 0), (z0, r0 - .03), (z0 - .002 + .01 * g, r0), (z0 + .055, r0 + .004 - .01 * g), (.42 + .04 * g, .262), (.54, .222), (.64, .165), (.70, .11), (.725, 0)]
    c.aggiungi(*tornio(prof, 14), mat("ottanio"), M=Sc(1, .88, 1))
    c.aggiungi(*tornio([(z0 + .012, r0 + .006), (z0 + .045, r0 + .008)], 14), mat("ottanio_chiaro"), M=Sc(1, .88, 1), contorno=False)
    for z, r in ((.33 + .05 * g, .285), (.44 + .03 * g, .262), (.55, .222)):
        E(c, 0, -.88 * r - .004, z, .024, .016, .024, "borsetta", seg=7, an=5, cont=False)
    c.aggiungi(*tornio([(.625, .165), (.65, .185), (.69, .165), (.71, .10)], 12), mat("crema"), M=Sc(1, .90, 1))
    # testa, tutta in un gruppo che si inclina
    t = Costruttore()
    H = ("sfera", 0, -.02, .865, .215, .195, .195)
    E(t, 0, .045, .895, .232, .185, .195, "argento", seg=10, an=6)
    E(t, *H[1:], "pelle", seg=14, an=10)
    for s in (-1, 1):
        E(t, s * .205, -.035, .885, .052, .07, .082, "argento", seg=7, an=4)
        E(t, s * .222, -.055, .775, .020, .020, .024, "borsetta", seg=6, an=5, cont=False)
    viso(t, H, P["espr"])
    naso(t, H, .036, "pelle_2")
    giu = -.02 if P.get("bagnata") else 0.0
    N = T((0, .005, 1.005 + giu)) @ Rx(-7) @ Ry(5)
    t.aggiungi(*tornio([(-.012, .20), (0, .238), (.018, .236), (.030, .19)], 14), mat("ottanio_scuro"), M=N)
    t.aggiungi(*tornio([(.02, .175), (.10, .168), (.138, .13), (.148, 0)], 12), mat("ottanio_scuro"), M=N)
    t.aggiungi(*tornio([(.026, .181), (.062, .178)], 12), mat("borsetta"), M=N, contorno=False)
    # piuma: foglia curva infilata nel nastro
    f = N @ T((-.135, -.10, .06)) @ Ry(-24 + P["piuma"] * (1 if posa != "fontana" else 1.6))
    foglia = [(.0, -.03), (.035, .05), (.048, .14), (.030, .23), (-.012, .29), (-.040, .21), (-.044, .11), (-.022, .03)]
    t.aggiungi(*prisma(foglia, .024), mat("burro"), M=f)
    t.aggiungi(*prisma([(-.006, -.02), (.008, -.02), (.004, .24), (-.006, .24)], .034), mat("borsetta_scura"), M=f, contorno=False)
    if P.get("bagnata"):
        for x, y, z, r in ((-.21, -.14, .97, .026), (.23, -.12, .93, .030), (.08, -.24, 1.03, .024)):
            t.aggiungi(*tornio([(-r, 0), (-r * .6, r * .8), (0, r), (r * .9, r * .6), (r * 2.1, 0)], 7), mat("acqua"), M=T((x, y, z)))
    c.unisci(t, attorno((0, 0, .70), Rx(P["testa"][0]) @ Ry(P["testa"][1])))
    # braccia, borsetta e punto dell'impugnatura
    braccio(c, (.185, -.01, .605), *P["dx"], .068, "ottanio", "pelle")
    braccio(c, (-.185, -.01, .605), *P["sx"], .068, "ottanio", "pelle")
    G = T((0, 0, .5)) @ Rx(P.get("ruota", (0, 0, 0))[0]) @ Ry(P.get("ruota", (0, 0, 0))[1]) @ T((0, 0, -.5))
    c.mano = Vector(P["dx"][1])
    attaccapezzo(c, G)
    dove, a = P["borsa"]
    b = Costruttore()
    if dove == "alto":                                                     # nella picchiata la borsetta svolazza in su
        borsetta(b, T((-.33, -.10, .84)) @ Ry(-20) @ Rx(180) @ Rz(180))
    else:
        el, m = Vector(P["sx"][0]), Vector(P["sx"][1])
        p = G @ (m + (el - m) * (.28 if posa != "atterrata" else .55))
        verso = {"tulipano": -128, "capitombolo": 100}.get(posa, a)
        borsetta(b, T(p + Vector((0, -.03, -.0))) @ Ry(verso))
    c.unisci(b)
    c.inclina = P["inclina"]
    if posa == "fontana":                                                  # seduta: l'origine è sotto il sedere
        c.v = [(x, y, z - .10) for x, y, z in c.v]
        c.mano = c.mano - Vector((0, 0, .10))
    return alla_base(c)


def stato_per(posa):
    """Lo stato dell'ombrello che va con ogni posa."""
    return {"plana": "aperto", "sporta": "aperto", "tulipano": "tulipano", "fontana": "tulipano", "capitombolo": "mezzo"}.get(posa, "chiuso")


def matrice_ombrello(c):
    """Dove va l'ombrello (origine nell'impugnatura) nella mano di una ermengarda() già costruita."""
    return T(c.mano) @ Ry(c.inclina) @ Rx(8 if abs(c.inclina) < 90 else 0)


# ---------------------------------------------------------------------------
# Ombrello: otto spicchi, largo 1,6 da aperto; quattro stati con la stessa topologia della cupola
# ---------------------------------------------------------------------------
STATI_OMBRELLO = ["chiuso", "mezzo", "aperto", "tulipano"]
FANTASIE = ["magenta", "arancia", "coccinella", "pizzo"]
# profilo della cupola dal bordo al puntale (raggio, z); (piega, alza) = come rientra la tela fra due stecche
CUPOLA = {
    "aperto": ([(.80, .44), (.765, .55), (.63, .68), (.43, .78), (.21, .845), (.028, .87)], .925, .045),
    "mezzo": ([(.44, .24), (.42, .37), (.335, .52), (.22, .67), (.105, .79), (.028, .87)], .74, .035),
    "chiuso": ([(.105, .17), (.125, .29), (.115, .45), (.090, .62), (.058, .77), (.022, .87)], .52, .03),
    "tulipano": ([(.66, 1.26), (.63, 1.10), (.52, .95), (.35, .83), (.17, .755), (.028, .73)], .90, -.09),
}


def ombrello(stato="aperto", fantasia="magenta"):
    c = Costruttore()
    prof, piega, alza = CUPOLA[stato]
    # manico a uncino e asta
    Tu(c, [(0, 0, -.02), (0, 0, prof[-1][1] - .02)], .017, "ferro", 6)
    Tu(c, [(0, 0, .13), (0, 0, -.09), (-.018, 0, -.135), (-.062, 0, -.160), (-.108, 0, -.140), (-.125, 0, -.095)], [.030, .030, .031, .032, .031, .026], "manico", 7)
    z_cima = prof[-1][1]
    if stato == "tulipano":
        Tu(c, [(0, 0, .70), (0, 0, 1.02)], [.017, .012], "ferro", 6)
    else:
        c.aggiungi(*tornio([(-.05, .036), (0, .034), (.03, .022), (.115, .010), (.12, 0)], 8), mat("ferro"), M=T((0, 0, z_cima)))
    # cupola: 16 colonne (stecca, mezzo spicchio, stecca...) per 6 anelli, più il guscio interno
    n, na = 16, len(prof)
    V = []
    for j, (r, z) in enumerate(prof):
        f = 1 - j / (na - 1)
        for k in range(n):
            a = rad(-90 + 22.5 + 22.5 * k)
            m = k % 2
            q = r * (1 - (1 - piega) * m * min(1, f * 1.6))
            V.append(Vector((q * math.cos(a), q * math.sin(a), z + alza * m * f ** 2)))
    F = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(na - 1) for k in range(n)]
    N = [Vector((0, 0, 0)) for _ in V]
    for q in F:
        w = (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]])
        for i in q:
            N[i] += w
    N = [w.normalized() if w.length else Vector((0, 0, 1)) for w in N]
    sp = .008 if stato == "chiuso" else .014
    inn = [v - w * sp for v, w in zip(V, N)]
    base = c.aggiungi([tuple(v) for v in V + inn], [], mat("ferro"))
    o = len(V)

    def tinta(j, k):
        spicchio = k // 2
        if fantasia == "magenta":
            return "magenta" if spicchio % 2 else "magenta_2"
        if fantasia == "arancia":
            return "scorza" if j == 0 else "crema" if j == 1 and stato != "chiuso" else "polpa" if spicchio % 2 else "polpa_2"
        if fantasia == "coccinella":
            return "inchiostro" if j == 4 else "corallo"
        return "pizzo_scuro" if j == 0 else "pizzo" if (j + k // 2) % 2 else "pizzo_2"
    dentro = {"magenta": "magenta_scuro", "arancia": "scorza_scura", "coccinella": "corallo_scuro", "pizzo": "pizzo_scuro"}[fantasia]

    def faccia(idx, nome):
        m = mat(nome)
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + i for i in idx])
        c.m.append(c.mats.index(m))
        c.bordo.append(True)
    rovescio = stato == "tulipano"
    for i, q in enumerate(F):
        j, k = i // n, i % n
        faccia(q, tinta(j, k))
        faccia([o + x for x in reversed(q)], dentro)
    for k in range(n):
        k2 = (k + 1) % n
        faccia([k2, k, o + k, o + k2], tinta(0, k))
        t = (na - 1) * n
        faccia([t + k, t + k2, o + t + k2, o + t + k], "ferro")
    # stecche: puntalini sul bordo e, quando si vedono, le bacchette
    for k in range(0, n, 2):
        p, w = V[k], N[k]
        d = (V[k] - V[k + n]).normalized()
        if stato != "chiuso":
            Tu(c, [tuple(p - d * .02), tuple(p + d * (.05 if not rovescio else .085))], .013, "crema", 5)
        if fantasia == "arancia" and stato != "chiuso":
            Tu(c, [tuple(V[k + n * j] + N[k + n * j] * .002) for j in range(1, na)], .012, "crema", 5, cont=False)
        if rovescio or stato == "mezzo":
            mezzo = V[k + 2 * n] - N[k + 2 * n] * .02
            Tu(c, [(0, 0, .52), tuple(mezzo)], .008, "ferro", 4, cont=False)
    if fantasia == "coccinella" and stato != "chiuso":
        for k in range(1, n, 2):
            for j, rr in ((1, .075), (3, .055)):
                if (k // 2 + j) % 4 != 3:
                    p, w = (V[k + n * j] + V[k + n * (j + 1)]) / 2, (N[k + n * j] + N[k + n * (j + 1)]).normalized()
                    M = T(p + w * .006) @ w.to_track_quat("Z", "Y").to_matrix().to_4x4()
                    c.aggiungi(*tornio([(-.01, rr), (.006, rr), (.012, rr * .8), (.013, 0)], 9), mat("inchiostro"), M=M, contorno=False)
    if fantasia == "pizzo" and stato != "chiuso":
        for k in range(1, n, 2):                                           # festone di perline sul bordo
            p = V[k]
            E(c, *(p + Vector((0, 0, -.012))), .030, .030, .030, "pizzo", seg=6, an=5, cont=False)
    if stato == "chiuso":
        Tu(c, [(.125 * math.cos(a), .125 * math.sin(a), .33) for a in [2 * math.pi * i / 12 for i in range(13)]], .014, "borsetta", 5, cont=False)
    return c


# ---------------------------------------------------------------------------
# Cose da prendere: larghe 0,35, con il bordo chiaro
# ---------------------------------------------------------------------------
def brioche():
    """Cornetto dorato a quattro giri."""
    c = Costruttore()
    for a, r, l in ((-88, .040, .050), (88, .040, .050), (-56, .066, .056), (56, .066, .056), (-27, .084, .058), (27, .084, .058), (0, .096, .062)):
        x, z = .125 * math.sin(rad(a)), .135 * math.cos(rad(a))
        E(c, x, -.02 * math.cos(rad(a)), z, l, r * .8, r, "crosta" if abs(a) in (0, 56) else "crosta_2", Ry(a), seg=10, an=7)
    for a in (-13, 14):                                                    # riflessi di burro
        E(c, .150 * math.sin(rad(a)), -.090, .160 * math.cos(rad(a)), .012, .008, .034, "burro", Ry(a), seg=6, an=4, cont=False)
    return stile(alla_base(c), "cosa")


def giornale():
    c = Costruttore()
    M = Ry(62)
    Tu(c, [(0, 0, -.17), (0, 0, .17)], .070, "carta", 9, M=M)
    Tu(c, [(0, 0, -.176), (0, 0, .176)], .042, "carta_2", 8, M=M, cont=False)
    c.aggiungi(*tubo([(0, 0, -.035), (0, 0, .035)], .077, 9), mat("ceralacca"), M=M, contorno=False)
    for z, l in ((-.115, .05), (-.08, .035), (.08, .05), (.115, .04)):     # righe stampate
        Tu(c, [(-l, -.068, z), (l, -.068, z)], .009, "inchiostro", 4, M=M, cont=False)
    return stile(alla_base(c), "cosa")


def lettera():
    c = Costruttore()
    M = Ry(-10)
    B(c, 0, 0, 0, .35, .045, .245, "carta", .014, M=M)
    for s in (-1, 1):
        Tu(c, [(s * .160, -.026, .108), (0, -.030, -.010)], .010, "ombra", 5, M=M, cont=False)
        Tu(c, [(s * .160, -.026, -.108), (s * .055, -.028, -.030)], .007, "carta_2", 5, M=M, cont=False)
    D(c, 0, -.024, -.012, .052, .028, "ceralacca", 10, M=M, cont=False)
    D(c, 0, -.050, -.012, .026, .008, "fiore", 8, M=M, cont=False)
    return stile(alla_base(c), "cosa")


def fiore(c, x, y, z, r, col, cuore="borsetta", M=I4, cont=True, petali=5):
    for k in range(petali):
        a = rad(360 / petali * k + 18)
        E(c, x + r * .62 * math.cos(a), y, z + r * .62 * math.sin(a), r * .46, r * .24, r * .46, col, seg=7, an=5, M=M, cont=cont)
    E(c, x, y - r * .16, z, r * .30, r * .22, r * .30, cuore, seg=7, an=5, M=M, cont=False)


def geranio():
    c = Costruttore()
    c.aggiungi(*tornio([(0, .070), (.105, .098), (.107, .112), (.145, .114), (.15, .09)], 10), mat("coccio"))
    for x, z, r, a in ((-.105, .19, .062, 30), (.105, .19, .062, -30), (0, .19, .070, 0)):
        E(c, x, -.03, z, r, .045, r * .75, "foglia", Ry(a), seg=8, an=5)
    fiore(c, 0, -.07, .295, .092, "fiore")
    fiore(c, -.115, -.05, .255, .058, "guancia", cont=True)
    fiore(c, .115, -.05, .260, .058, "guancia", cont=True)
    return stile(alla_base(c), "cosa")


COSE = {"brioche": brioche, "giornale": giornale, "lettera": lettera, "geranio": geranio}


# ---------------------------------------------------------------------------
# Vicini affacciati: mezzi busti alti circa 0,75 su un pezzo di davanzale largo 0,72
# ---------------------------------------------------------------------------
VICINI = ["bigodini", "barbiere", "bambino", "violinista"]
POSE_VICINO = ["offre", "esulta"]


def pennello(c, M):
    Tu(c, [(0, 0, -.06), (0, 0, .07)], [.022, .030], "manico", 7, M=M)
    c.aggiungi(*tornio([(.07, .032), (.13, .052), (.19, .060), (.23, .035), (.24, 0)], 9), mat("lenzuolo"), M=M)


def cannocchiale(c, M):
    Tu(c, [(0, 0, -.13), (0, 0, .0)], .034, "ottone", 8, M=M)
    Tu(c, [(0, 0, -.01), (0, 0, .13)], .046, "manico", 8, M=M)
    Tu(c, [(0, 0, .12), (0, 0, .16)], .056, "ottone", 8, M=M)


def violino(c, M):
    p = []
    for k in range(24):                                                    # sagoma a otto, stretta in vita
        a = 2 * math.pi * k / 24
        r = .098 + .030 * math.cos(2 * a) - .012 * math.sin(a)
        p.append((r * math.cos(a) * .82, r * math.sin(a) * 1.25))
    p = [(x * (.72 if abs(z) < .03 else 1.0), z) for x, z in p]
    c.aggiungi(*prisma(p, .055), mat("violino"), M=M)
    Tu(c, [(0, -.02, .08), (0, -.02, .30)], .018, "inchiostro", 5, M=M)
    E(c, 0, -.02, .32, .028, .028, .032, "violino", seg=7, an=5, M=M)
    Tu(c, [(0, -.045, -.10), (0, -.045, .28)], .006, "crema", 4, M=M, cont=False)
    for s in (-1, 1):
        Tu(c, [(s * .035, -.032, -.035), (s * .028, -.032, .015)], .006, "inchiostro", 4, M=M, cont=False)


def archetto(c, M):
    Tu(c, [(0, 0, -.05), (0, 0, .42)], .012, "manico", 5, M=M)
    Tu(c, [(.030, 0, -.02), (.026, 0, .38), (0, 0, .42)], .007, "crema", 4, M=M, cont=False)


def vicino(nome="bigodini", posa="offre"):
    """Il braccio che offre è a destra: per un vicino sul lato destro dello schermo si specchia lo sprite."""
    c = Costruttore()
    esulta = posa == "esulta"
    B(c, 0, -.05, .030, .72, .24, .060, "crema", .014)                     # davanzale
    pelle, vest = {"bigodini": ("pelle", "vestaglia"), "barbiere": ("pelle_2", "crema"), "bambino": ("pelle_bruna", "maglia"), "violinista": ("pelle", "giacca")}[nome]
    k = .90 if nome == "bambino" else 1.0
    largo = 1.12 if nome == "bigodini" else .92 if nome == "bambino" else 1.0
    b = Costruttore()
    b.aggiungi(*tornio([(0, .165), (.10, .185), (.20, .172), (.28, .115), (.33, .07)], 12), mat(vest), M=Sc(largo, .78, 1))
    H = ("sfera", 0, -.03, .465, .175, .160, .165)
    E(b, *H[1:], pelle, seg=13, an=9)
    scuro = pelle == "pelle_bruna"
    ciglio = {"bigodini": "rame", "barbiere": "corvino", "bambino": "corvino", "violinista": "argento"}[nome]
    viso(b, H, "felice" if esulta else "serena", ciglio=ciglio, bz=-.012 if nome == "barbiere" else 0)
    naso(b, H, .032 if nome != "barbiere" else .042, "pelle_2" if not scuro else pelle)
    if nome == "bigodini":
        E(b, 0, .035, .50, .185, .15, .155, "rame", seg=11, an=7)
        for a, z in ((-62, .555), (-30, .605), (0, .625), (30, .605), (62, .555)):
            x, y = .165 * math.sin(rad(a)), -.02 - .105 * math.cos(rad(a))
            t = Vector((math.cos(rad(a)), 0, -math.sin(rad(a)))) * .052
            p = Vector((x, y, z))
            Tu(b, [tuple(p - t), tuple(p + t)], .044, "bigodino", 7)
            Tu(b, [tuple(p - t * .35 + Vector((0, -.004, 0))), tuple(p + t * .35 + Vector((0, -.004, 0)))], .050, "rame", 7, cont=False)
        E(b, 0, .02, .665, .07, .06, .05, "bigodino", seg=8, an=6)
        for s in (-1, 1):                                                  # collo della vestaglia
            Tu(b, [(s * .10, -.06, .30), (s * .05, -.135, .20), (0, -.150, .10)], [.030, .032, .022], "crema", 6, cont=False)
    elif nome == "barbiere":
        E(b, 0, .035, .525, .182, .15, .130, "corvino", seg=11, an=7)
        E(b, .05, -.11, .605, .105, .06, .040, "corvino", Ry(12), seg=9, an=6)   # ciuffo impomatato
        for s in (-1, 1):                                                  # baffi a manubrio
            Tu(b, [(0, -.205, .400), (s * .055, -.198, .388), (s * .110, -.165, .400), (s * .135, -.140, .438)], [.022, .026, .018, .008], "corvino", 6)
        for z in (.10, .18):
            E(b, .03, -.150 + (.018 if z > .15 else 0), z, .015, .012, .015, "ombra", seg=6, an=4, cont=False)
        B(b, -.085, -.138, .165, .075, .02, .06, "ombra", .008, cont=False, R=Rz(-28))
    elif nome == "bambino":
        E(b, 0, .02, .515, .188, .165, .135, "corvino", seg=11, an=7)
        for a in (-50, -20, 12, 42):                                       # capelli dritti
            c0 = Vector((.15 * math.sin(rad(a)), -.03, .55 + .08 * math.cos(rad(a))))
            Tu(b, [tuple(c0), tuple(c0 + Vector((math.sin(rad(a)), -.1, math.cos(rad(a)))) * .085)], [.045, .006], "corvino", 5)
        for z in (.07, .15):
            b.aggiungi(*tornio([(z, .187 * largo), (z + .035, .188 * largo)], 12), mat("lenzuolo"), M=Sc(1, .80, 1), contorno=False)
    else:
        E(b, 0, .05, .50, .175, .14, .150, "argento", seg=11, an=7)
        for s in (-1, 1):                                                  # capelli da concerto
            for x, z, r in ((.165, .56, .070), (.195, .47, .065), (.115, .625, .065)):
                E(b, s * x, .01, z, r, r * .9, r, "argento", seg=8, an=6)
        b.aggiungi(*prisma([(-.055, .30), (0, .12), (.055, .30)], .03), mat("lenzuolo"), M=T((0, -.118, 0)) @ Rx(-14), contorno=False)
        for s in (-1, 1):
            b.aggiungi(*prisma([(0, -.012), (s * .062, -.040), (s * .062, .040), (0, .012)][::s], .03), mat("ceralacca"), M=T((0, -.140, .285)), contorno=False)
    r = .052
    sdx, ssx = (.140 * largo, -.02, .245), (-.140 * largo, -.02, .245)
    if esulta:
        dx, sx = ((.29, -.05, .36), (.265, -.10, .60)), ((-.29, -.05, .36), (-.265, -.10, .60))
    else:
        dx, sx = ((.25, -.13, .13), (.37, -.25, .27)), ((-.25, -.10, .10), (-.13, -.24, .10))
    braccio(b, sdx, *dx, r, vest, pelle)
    braccio(b, ssx, *sx, r, vest, pelle)
    if not esulta:                                                         # palmo aperto con il pollice
        m = Vector(dx[1])
        for q in ((.055, -.02, .010), (.050, -.045, .012), (.030, -.02, .055)):
            Tu(b, [tuple(m), tuple(m + Vector(q))], [.026, .018], pelle, 5)
    ms = Vector(sx[1])
    if nome == "barbiere":
        pennello(b, T(ms + Vector((0, -.03, 0))) @ Ry(-18 if esulta else -28))
    elif nome == "bambino":
        cannocchiale(b, T(ms + Vector((0, -.05, .02))) @ Ry(-35 if esulta else -62))
    elif nome == "violinista":
        violino(b, T(ms + Vector((-.02, -.05, .03))) @ Ry(-22 if esulta else -30))
        if esulta:
            archetto(b, T(Vector(dx[1]) + Vector((0, -.05, 0))) @ Ry(28))
    b.mano = Vector(dx[1]) + Vector((.03, -.04, .05))
    if k != 1.0:
        attaccapezzo(b, Sc(k, k, k))
    c.unisci(b, T((0, 0, .058)))
    c.mano = b.mano + Vector((0, 0, .058))
    return c


# ---------------------------------------------------------------------------
# Sagramoro e il cesto
# ---------------------------------------------------------------------------
POSE_SAGRAMORO = ["aspetta", "applaude", "si_ripara"]


def sagramoro(posa="aspetta"):
    """Vecchietto magro, seduto: il sedile della panchina è a z = 0,40."""
    c = Costruttore()
    rip, app = posa == "si_ripara", posa == "applaude"
    for s in (-1, 1):
        gin = (s * (.185 if not rip else .13), -.30, .45 if not rip else .58)
        cav = (s * (.125 if not rip else .11), -.33 if not rip else -.30, .07 if not rip else .30)
        Tu(c, [(s * .07, .0, .45), ((s * .07 + gin[0]) / 2, -.18, gin[2] + .02), gin, tuple((Vector(gin) + Vector(cav)) / 2), cav], [.074, .072, .070, .052, .048], "pantaloni", 7)
        E(c, cav[0], cav[1] - .05, cav[2] - .025, .055, .105, .045, "cuoio_scuro", seg=8, an=5)
    t = Costruttore()
    t.aggiungi(*tornio([(.40, .135), (.50, .150), (.66, .140), (.78, .115), (.84, .06), (.86, 0)], 11), mat("lenzuolo"), M=Sc(1, .75, 1))
    v, f = tornio([(.405, .145), (.50, .162), (.66, .152), (.77, .120)], 11)
    t.aggiungi(v, f, mat("gilet"), M=Sc(1, .76, 1))
    for z in (.52, .61, .70):
        E(t, 0, -.122, z, .015, .012, .015, "ottone", seg=6, an=4, cont=False)
    h = Costruttore()
    H = ("sfera", 0, -.02, 1.00, .150, .150, .180)
    Tu(h, [(0, 0, .80), (0, -.01, .90)], .055, "pelle_2", 7)
    E(h, *H[1:], "pelle_2", seg=12, an=9)
    viso(h, H, "felice" if app else "sforzo" if rip else "serena", dz=.030, bz=-.030)
    p = sup(H, 0, 1.00, .01)
    Tu(h, [(0, p.y + .02, 1.05), (0, p.y - .035, .985), (0, p.y + .01, .965)], [.020, .036, .022], "pelle_2", 6)
    for s in (-1, 1):
        Tu(h, [(0, p.y - .008, .945), (s * .05, p.y + .002, .935), (s * .105, p.y + .045, .905)], [.026, .032, .010], "argento", 6)
        E(h, s * .148, 0, 1.0, .028, .035, .045, "pelle_2", seg=7, an=5)
        E(h, s * .130, .03, 1.05, .035, .05, .05, "argento", seg=7, an=5)
    N = T((0, .0, 1.115)) @ Rx(-8)
    h.aggiungi(*tornio([(-.012, .235), (0, .275), (.018, .272), (.028, .20)], 14), mat("paglia"), M=N)
    h.aggiungi(*tornio([(.02, .155), (.12, .145), (.14, .11), (.145, 0)], 12), mat("paglia"), M=N)
    h.aggiungi(*tornio([(.026, .162), (.062, .160)], 12), mat("nastro"), M=N, contorno=False)
    t.unisci(h, attorno((0, 0, .82), Rx(22)) if rip else attorno((0, 0, .82), Rx(-7) @ Ry(-5)) if not app else None)
    sp = lambda s: (s * .125, 0, .755)
    if app:
        braccio(t, sp(-1), (-.26, -.12, .60), (-.040, -.31, .73), .046, "lenzuolo", "pelle_2")
        braccio(t, sp(1), (.26, -.12, .60), (.045, -.31, .76), .046, "lenzuolo", "pelle_2")
    elif rip:                                                              # tiene il cappello calcato con due mani
        braccio(t, sp(-1), (-.33, -.10, .90), (-.215, -.16, 1.13), .046, "lenzuolo", "pelle_2")
        braccio(t, sp(1), (.33, -.10, .90), (.215, -.16, 1.13), .046, "lenzuolo", "pelle_2")
    else:
        braccio(t, sp(-1), (-.24, -.16, .60), (-.035, -.40, .625), .046, "lenzuolo", "pelle_2")
        braccio(t, sp(1), (.24, -.16, .60), (.045, -.41, .64), .046, "lenzuolo", "pelle_2")
    c.unisci(t)
    if app or rip:                                                         # bastone appoggiato al sedile
        Tu(c, [(.24, -.30, 0), (.235, -.22, .42), (.232, -.19, .56), (.265, -.185, .61), (.31, -.18, .59)], .020, "manico", 6)
    else:
        Tu(c, [(0, -.44, 0), (0, -.42, .58), (.015, -.42, .63), (.06, -.42, .655), (.105, -.42, .62)], .021, "manico", 6)
    return alla_base(c)


def cesto():
    """Cesto di vimini con la corda, per risalire al terrazzo: largo 0,8, ci sta dentro Ermengarda."""
    c = Costruttore()
    n = 14
    for j in range(5):                                                     # giri di vimini sfalsati
        z0, z1 = .085 * j, .085 * j + .075
        r0, r1 = .30 + .022 * j, .315 + .022 * j
        c.aggiungi(*tornio([(z0, r0), (z0 + .02, r1 + .012), (z1 - .015, r1 + .012), (z1 + .012, r1 - .006)], n, sfasa=.5 * (j % 2)), mat("vimini" if j % 2 else "vimini_2"), M=Sc(1, .8, 1))
    v, f = toro(.405, .032, 18, 6)
    c.aggiungi(v, f, mat("vimini"), M=T((0, 0, .435)) @ Rx(90) @ Sc(1, 1, .8))
    c.aggiungi(*tornio([(.425, .385), (.43, .385), (.431, 0)], n), mat("cuoio_scuro"), M=Sc(1, .8, 1), contorno=False)
    for s in (-1, 1):
        Tu(c, [(s * .40, 0, .42), (s * .30, 0, .95), (s * .10, 0, 1.38), (0, 0, 1.47)], .020, "corda", 6)
        E(c, s * .405, -.02, .44, .040, .045, .045, "corda", seg=7, an=5)
    Tu(c, [(0, 0, 1.45), (0, 0, 2.0)], .024, "corda", 6)
    E(c, 0, 0, 1.47, .050, .045, .060, "corda", seg=8, an=6)
    return alla_base(c)


# ---------------------------------------------------------------------------
# Ostacoli: contorno scuro e spesso
# ---------------------------------------------------------------------------
PANNI = ["lenzuolo", "calzini", "mutandoni"]
Z_FILO = .86                                # quota del filo sopra la base del modello


def _altezza_filo(x):
    return Z_FILO - .045 * (1 - (x / .9) ** 2)


def _striscia(righe, col, nc=6, onda=.018, spess=.030, colore=None):
    """Pezzo di stoffa da righe (z, x0, x1), con un'onda leggera."""
    P = []
    for i, (z, x0, x1) in enumerate(righe):
        P.append([(x0 + (x1 - x0) * j / nc, -.02 - onda * math.sin(j * 1.9 + i * .5) * (i / max(1, len(righe) - 1)), z) for j in range(nc + 1)])
    return griglia(P, col, spess, colore=colore)


def filo(panno="lenzuolo", piegato=False):
    """Filo del bucato lungo 1,8 fra due ferri a muro, con il suo gruppo di panni."""
    c, p = Costruttore(), Costruttore()
    if panno == "lenzuolo":
        nr = 8
        righe = [(_altezza_filo(0) + .035 - .70 * i / nr, -.60, .60) for i in range(nr + 1)]
        p.unisci(_striscia(righe, "lenzuolo", 10, .030, colore=lambda i, j: "righe" if i in (5, 6) and i == 5 or i == 7 else "lenzuolo"))
        moll = (-.56, 0, .56)
    elif panno == "calzini":
        moll = (-.60, -.30, 0, .30, .60)
        for k, x in enumerate(moll):
            col = ("calzino_1", "calzino_2", "calzino_3", "calzino_2", "calzino_1")[k]
            z = _altezza_filo(x)
            s = 1
            pti = [(x, -.02, z + .03), (x, -.02, z - .12), (x, -.02, z - .24), (x + s * .010, -.03, z - .33), (x + s * .065, -.045, z - .395), (x + s * .135, -.05, z - .41)]
            v, f = tubo(pti, [.066, .064, .064, .070, .070, .052], 8)
            p.aggiungi(v, f, mat(col))
            for a, b in ((.02, -.045), (-.10, -.135), (-.18, -.215)):
                p.aggiungi(*tubo([(x, -.02, z + a), (x, -.02, z + b)], .071, 8), mat("lenzuolo"), contorno=False)
            E(p, x + s * .150, -.05, z - .41, .048, .055, .058, "lenzuolo", seg=8, an=6)
    else:
        moll = (-.62, -.26, .26, .62)
        for x, col in ((-.44, "mutandoni"), (.44, "lenzuolo")):
            z = _altezza_filo(x) + .03
            # righe: quota, mezza larghezza, mezzo spazio fra le gambe; la quarta colonna è il vuoto fra le due gambe
            righe = [(0, .20, .02), (.07, .205, .02), (.16, .235, .02), (.25, .26, .012), (.33, .262, .022), (.42, .258, .032), (.47, .225, .055), (.53, .265, .015)]
            P = [[(x + u, -.02 - .014 * math.sin(j * 2 + i) * i / 7, z - dz) for j, u in enumerate((-w, -(w * 2 + g) / 3, -(w + g * 2) / 3, -g, g, (w + g * 2) / 3, (w * 2 + g) / 3, w))] for i, (dz, w, g) in enumerate(righe)]
            p.unisci(griglia(P, col, .034, colore=lambda i, j: "calzino_3" if i == 5 else col, buco=lambda i, j: j == 3 and i >= 3))
            B(p, x, -.02, z - .015, .41, .055, .045, "calzino_3", .012, cont=False)
            if col == "mutandoni":                                         # pois
                for u, w in ((-.12, -.13), (.02, -.11), (.14, -.15), (-.15, -.30), (.13, -.31), (-.09, -.38), (.19, -.38), (-.03, -.20)):
                    D(p, x + u, -.030, z + w, .022, .020, "lenzuolo", 8, cont=False)
            else:
                for u, w in ((-.12, -.13), (.05, -.12), (.15, -.20), (-.14, -.32), (.13, -.34)):
                    D(p, x + u, -.030, z + w, .020, .020, "righe", 8, cont=False)
    if piegato:                                                            # il vento soffia verso destra: i panni si piegano e si alzano
        q = []
        for x, y, z in p.v:
            t = max(0.0, (_altezza_filo(x) - z) / .70)
            q.append((x + .46 * t ** 1.2, y - .03 * math.sin(t * 6 + x * 3) * t, z + .19 * t ** 1.6 + .022 * math.sin(x * 8) * t))
        p.v = q
    c.unisci(p)
    for x in moll:
        B(c, x, -.045, _altezza_filo(x) + .015, .038, .050, .105, "molletta", .010)
    n = 10
    Tu(c, [(-.90 + 1.8 * i / n, -.02, _altezza_filo(-.90 + 1.8 * i / n)) for i in range(n + 1)], .014, "corda", 5)
    for s in (-1, 1):                                                      # ferri a muro
        Tu(c, [(s * .90, .10, .74), (s * .90, .0, .80), (s * .90, -.03, Z_FILO + .05)], .022, "ferro", 6)
        E(c, s * .90, -.03, Z_FILO + .07, .038, .038, .038, "ferro", seg=7, an=5)
    c.stoffa = True                                                        # l'origine è la stessa dritto e piegato: il filo non salta
    return stile(c, "ostacolo")


def vaso(grandezza="piccolo"):
    """Vaso sporgente su mensola di ferro: «piccolo» (cactus tondo) o «grande» (pianta a ciuffo)."""
    c = Costruttore()
    g = grandezza == "grande"
    w, k = (.74, 1.35) if g else (.50, 1.0)
    z = .26 if g else .20
    B(c, 0, -.06, z, w, .26, .035, "ferro", .008)
    for s in (-1, 1):                                                      # riccioli di ferro battuto
        x = s * (w / 2 - .06)
        Tu(c, [(x, -.05, z - .02), (x * .98, -.05, z * .45), (x * .60, -.05, .045), (x * .30, -.05, .05), (x * .30, -.05, .13), (x * .52, -.05, .14)], .017, "ferro", 6)
    zz = z + .017
    c.aggiungi(*tornio([(0, .115), (.17, .160), (.172, .182), (.235, .186), (.24, .15)], 12), mat("coccio"), M=T((0, -.06, zz)) @ Sc(k, k * .85, k))
    c.aggiungi(*tornio([(.07, .137), (.11, .1475)], 12), mat("coccio_2"), M=T((0, -.06, zz)) @ Sc(k * 1.02, k * .87, k), contorno=False)
    if g:
        base = Vector((0, -.06, zz + .30))
        for i, (a, l) in enumerate(((-78, .34), (-50, .46), (-24, .50), (4, .56), (30, .49), (55, .45), (80, .33))):
            d = Vector((math.sin(rad(a)), -.18, math.cos(rad(a))))
            m, e = base + d * l * .55 + Vector((0, 0, .05)), base + d * l + Vector((0, 0, -.07 * abs(a) / 60))
            Tu(c, [tuple(base), tuple(m), tuple(e)], [.055, .078, .006], "foglia" if i % 2 else "foglia_2", 6)
        fiore(c, -.13, -.24, zz + .47, .085, "fiore")
        fiore(c, .15, -.24, zz + .42, .075, "fiore")
    else:
        E(c, 0, -.06, zz + .345, .150, .140, .155, "foglia", seg=10, an=8)
        for a in (-60, -28, 0, 28, 60):
            Tu(c, [(.153 * math.sin(rad(a)) * math.sin(t), -.06 - .143 * math.cos(rad(a)) * math.sin(t), zz + .345 + .158 * math.cos(t)) for t in (.5, 1.0, 1.57, 2.1)], .012, "crema", 4, cont=False)
        fiore(c, 0, -.10, zz + .52, .062, "fiore")
    return stile(alla_base(c), "ostacolo")


def _piccione(c, volo, M, gira=1, fase=0):
    """Un piccione tondo, visto di tre quarti; gira = 1 guarda a destra, -1 a sinistra."""
    N = M @ Rz(38 * gira)
    E(c, 0, .02, .155, .125, .175, .125, "piccione", Rx(16), seg=8, an=6, M=N)
    E(c, 0, -.095, .150, .090, .090, .092, "petto", seg=7, an=5, M=N)
    E(c, 0, -.115, .235, .072, .070, .060, "calzino_1", seg=8, an=4, M=N)
    E(c, 0, -.125, .325, .088, .088, .085, "piccione", seg=8, an=6, M=N)
    c.aggiungi(*cilindro(6, .030, 0, .075), mat("becco"), M=N @ T((0, -.235, .310)) @ Rx(98))
    for s in (-1, 1):
        E(c, s * .058, -.182, .345, .033, .028, .036, "bianco", seg=8, an=6, M=N, cont=False)
        E(c, s * .064, -.204, .343, .015, .014, .018, "inchiostro", seg=6, an=5, M=N, cont=False)
        if volo:
            su = 38 if (fase % 2 == 0) else -4
            W = N @ T((s * .095, .02, .20)) @ Ry(-s * su)
            for q, (l, dy) in enumerate(((.30, -.04), (.26, .035), (.20, .10))):
                E(c, s * l * .52, dy, .012 * q, l * .56, .060, .026, "piccione_2" if q else "piccione", Rz(s * 10 * q), seg=6, an=4, M=W)
        else:
            E(c, s * .110, .055, .160, .040, .150, .088, "piccione_2", Rx(20), seg=7, an=5, M=N)
            Tu(c, [(s * .040, -.02, .05), (s * .042, -.03, .0)], .013, "guancia", 5, M=N)
        if volo:
            Tu(c, [(s * .035, .03, .06), (s * .035, .09, .01)], .013, "guancia", 5, M=N)
    E(c, 0, .215, .125, .060, .105, .022, "piccione_2", Rx(-14), seg=8, an=5, M=N)


def piccioni(volo=False):
    """Tre piccioni in fila; da fermi stanno su un ferro lungo 1,25."""
    c = Costruttore()
    if volo:
        for i, (x, z, k) in enumerate(((-.50, .02, .82), (0, .20, .90), (.50, .06, .82))):
            _piccione(c, True, T((x, -.02 * i, z)) @ Sc(k, k, k), 1, i)
    else:
        Tu(c, [(-.62, 0, .10), (.62, 0, .10)], .026, "ferro", 6)
        for s in (-1, 1):
            Tu(c, [(s * .50, .0, .10), (s * .50, .03, .0)], .020, "ferro", 6)
            E(c, s * .63, 0, .10, .036, .036, .036, "ferro", seg=7, an=5)
        for x, g in ((-.385, 1), (0, 1), (.385, -1)):
            _piccione(c, False, T((x, 0, .125)), g)
    return stile(alla_base(c), "ostacolo")


def comignolo():
    """Comignolo di mattoni largo 0,6 con il cappuccio di latta."""
    c = Costruttore()
    B(c, 0, 0, .27, .48, .40, .54, "malta", .01)
    h = .108
    for j in range(5):
        for k in range(3 if j % 2 else 2):
            lar = .150 if not (j % 2 and k != 1) else .150
            x = (-.163 + .163 * k) if j % 2 else (-.12 + .24 * k)
            w = .150 if j % 2 else .222
            B(c, x, -.195, .055 + h * j, w, .045, h - .020, "mattone" if (j + k) % 2 else "mattone_2", .010, cont=False)
    B(c, 0, 0, .575, .60, .50, .080, "mattone_2", .014)
    Tu(c, [(0, 0, .60), (0, 0, .70)], .150, "inchiostro", 10)
    for s in (-1, 1):
        Tu(c, [(s * .13, -.09, .60), (s * .13, -.09, .75)], .018, "latta_2", 5)
    c.aggiungi(*tornio([(.735, .24), (.75, .27), (.775, .26), (.875, .045), (.90, .030), (.93, .034), (.945, 0)], 10), mat("latta"))
    return stile(alla_base(c), "ostacolo")


def _telo_righe(w, prof, h, strisce, cols, affossa=0.0, festone=.10):
    """Telo a righe in pendenza, con la mantovana a festoni. affossa > 0: il mezzo è sprofondato e strappato."""
    c = Costruttore()
    ns, sub, nr = strisce, 2, 6
    P = []
    for i in range(nr + 1):
        t = i / nr
        riga = []
        for j in range(ns * sub + 1):
            x = -w / 2 + w * j / (ns * sub)
            z = festone + h * (1 - t) ** 1.25
            if affossa:
                z -= affossa * math.exp(-(x / (w * .20)) ** 2) * (.35 + .65 * math.sin(math.pi * min(1, .15 + t * .8)))
            riga.append((x * (1 - (.10 * t if affossa else 0)), -prof * t, z))
        P.append(riga)
    # mantovana: i festoni seguono le strisce
    riga = []
    for j in range(ns * sub + 1):
        x, y, z = P[-1][j]
        riga.append((x, y - .012, z - (festone if j % sub else festone * .62)))
    P.append(riga)
    c.unisci(griglia(P, cols[0], .022, colore=lambda i, j: cols[(j // sub) % 2]))
    return c


def tenda_righe():
    """Tenda a righe che fa da tettoia (ostacolo largo 1,3)."""
    c = _telo_righe(1.30, .46, .26, 7, ("tenda_1", "tenda_2"))
    B(c, 0, .0, .372, 1.34, .05, .045, "ferro", .01)
    for s in (-1, 1):
        Tu(c, [(s * .60, .0, .02), (s * .60, -.40, .060)], .016, "ferro", 5)
    return stile(alla_base(c), "ostacolo")


def tendone(sfondato=False):
    """Tendone del fruttivendolo, largo 2: va sopra bancarella() (origine a z = 1,16)."""
    c = _telo_righe(2.0, .74, .30, 9, ("tendone_1", "tenda_2"), affossa=.52 if sfondato else 0.0, festone=.13)
    if sfondato:                                                           # strappo a stella, con i lembi e una mela che salta
        for k, a in enumerate((-60, -22, 20, 62)):
            c.aggiungi(*prisma([(-.05, 0), (.05, 0), (.012, .20)], .02), mat("tenda_2" if k % 2 else "tendone_1"), M=T((.115 * math.sin(rad(a)) * 1.4, -.60, .06)) @ Ry(a) @ Rx(18))
        c.aggiungi(*prisma(stella(.17, .09, 6), .02), mat("inchiostro"), M=T((0, -.50, .03)) @ Rx(-30), contorno=False)
        for x, z, col in ((-.42, .52, "mela"), (.36, .60, "limone"), (.08, .46, "mela")):
            E(c, x, -.4, z, .062, .062, .060, col, seg=8, an=6)
    return stile(c, "ostacolo")


def lancetta():
    """Lancetta della Torre, lunga 2,2 dal perno alla punta; origine nel perno, punta verso +Z."""
    c = Costruttore()
    c.aggiungi(*prisma([(-.055, -.42), (.055, -.42), (.075, 0), (.050, 1.45), (.17, 1.66), (.055, 1.86), (0, 2.20), (-.055, 1.86), (-.17, 1.66), (-.050, 1.45), (-.075, 0)], .06), mat("lancetta"))
    c.aggiungi(*prisma([(0, 1.54), (.085, 1.67), (0, 1.82), (-.085, 1.67)], .075), mat("ottone"), contorno=False)
    c.aggiungi(*toro(.115, .034, 14, 6), mat("lancetta"), M=T((0, 0, -.50)))
    D(c, 0, .03, 0, .145, .10, "ottone", 14)
    D(c, 0, -.06, 0, .060, .03, "lancetta", 10, cont=False)
    return stile(c, "ostacolo")


# ---------------------------------------------------------------------------
# Facciate: moduli larghi 4 e alti 1,2 (un piano), senza contorno e a basso contrasto. Il muro è in y = 0.
# ---------------------------------------------------------------------------
QUARTIERI = ["balconi", "panni", "tetti", "torre"]
TIPI_MODULO = ["finestra", "balcone", "liscio"]
LARGO, PIANO = 4.0, 1.2
# muro, cornicione, incorniciatura, persiane, ringhiera, vano
TINTE = {
    "balconi": ("cipria", "cipria_2", "cipria_2", "cipria_4", "cipria_4", "vano"),
    "panni": ("burro", "burro_2", "burro_2", "celestino", "burro_4", "vano_2"),
    "tetti": ("calce", "calce_2", "calce_2", "coppo_3", "coppo", "vano_2"),
    "torre": ("pietra", "pietra_3", "pietra_3", "pietra_2", "pietra_3", "vano"),
}


def _muro(c, q):
    m, cor = TINTE[q][:2]
    if q == "torre":                                                       # conci di pietra
        B(c, 0, .08, PIANO / 2, LARGO, .10, PIANO, "giunto", .0005, cont=False)
        for j in range(3):
            n = 5
            for k in range(n + (j % 2)):
                w = LARGO / n
                x0, x1 = -2 + w * k - (w / 2 if j % 2 else 0), -2 + w * (k + 1) - (w / 2 if j % 2 else 0)
                x0, x1 = max(-2, x0), min(2, x1)
                B(c, (x0 + x1) / 2, .04, .2 + .4 * j, x1 - x0 - .022, .10, .378, ("pietra", "pietra_2", "pietra_3")[(j * 2 + k * (3 + j)) % 3], .010, cont=False)
    else:
        c.aggiungi(*scatola(LARGO, .10, PIANO), mat(m), M=T((0, .05, PIANO / 2)), contorno=False)
        B(c, 0, -.015, .035, LARGO, .06, .050, cor, .006, cont=False)


def _finestra(c, x, q, z=.24, w=.60, h=.76, aperte=True, arco_=False):
    """Finestra spalancata con le persiane ai lati: davanti al vano ci sta un vicino()."""
    _, _, inc, per, _, vano = TINTE[q]
    B(c, x, -.004, z + h / 2, w, .02, h, vano, .002, cont=False)
    for s in (-1, 1):
        B(c, x + s * (w / 2 + .02), -.02, z + h / 2, .05, .06, h + .05, inc, .008, cont=False)
    B(c, x, -.02, z + h + .03, w + .14, .07, .06, inc, .008, cont=False)
    B(c, x, -.05, z - .02, w + .16, .12, .05, inc, .010, cont=False)
    if arco_:
        c.aggiungi(*prisma([(x + (w / 2 + .05) * math.cos(rad(a)), z + h + .02 + .20 * math.sin(rad(a))) for a in range(0, 181, 20)], .06), mat(inc), M=T((0, -.02, 0)), contorno=False)
    # tendina corta in cima al vano
    for k in range(4):
        E(c, x - w / 2 + w * (k + .5) / 4, -.015, z + h - .01, w / 8, .02, .075, inc, seg=8, an=5, cont=False)
    if aperte:
        for s in (-1, 1):
            xp = x + s * (w / 2 + .155)
            B(c, xp, -.025, z + h / 2, .21, .03, h, per, .006, cont=False)
            for k in range(6):
                B(c, xp, -.044, z + .10 + (h - .20) * k / 5, .155, .014, .035, inc, .003, cont=False)


def _ringhiera(c, x, z, w, prof, h, q):
    col = TINTE[q][4]
    B(c, x, -prof / 2, z, w, prof, .06, TINTE[q][1], .010, cont=False)
    if q == "torre":                                                       # balaustra di pietra
        for k in range(8):
            c.aggiungi(*tornio([(0, .035), (.06, .055), (.16, .030), (h - .06, .045)], 7), mat(col), M=T((x - w / 2 + w * (k + .5) / 8, -prof + .06, z + .03)), contorno=False)
        B(c, x, -prof + .06, z + h, w + .04, .12, .06, col, .010, cont=False)
        return
    n = round(w / .115)
    for k in range(n + 1):
        Tu(c, [(x - w / 2 + .02 + (w - .04) * k / n, -prof + .02, z), (x - w / 2 + .02 + (w - .04) * k / n, -prof + .02, z + h)], .011, col, 5, cont=False)
    B(c, x, -prof + .02, z + h, w + .02, .04, .035, col, .006, cont=False)
    for s in (-1, 1):
        Tu(c, [(x + s * (w / 2 - .02), -prof + .02, z + h), (x + s * (w / 2 - .02), 0, z + h)], .012, col, 5, cont=False)


def _fioriera(c, x, y, z, w, seme):
    rnd = random.Random(seme)
    B(c, x, y, z, w, .11, .10, "cipria_3", .012, cont=False)
    n = max(3, round(w / .13))
    for k in range(n):
        u = x - w / 2 + w * (k + .5) / n
        E(c, u, y - .01, z + .075, .075, .055, .055, "verdino" if k % 2 else "verdino_2", seg=7, an=5, cont=False)
        E(c, u + rnd.uniform(-.02, .02), y - .045, z + .115 + rnd.uniform(-.02, .02), .042, .030, .040, "fiorellino", seg=7, an=5, cont=False)


def _coppi(c, z0, righe, x0=-2.0, x1=2.0, seme=1, passo=.135, alto=.16):
    """File di tegole tonde sovrapposte, viste di fronte (falda in pendenza)."""
    rnd = random.Random(seme)
    pr = righe * .14
    c.aggiungi([(x0, -pr, z0), (x1, -pr, z0), (x1, 0, z0 + alto * righe), (x0, 0, z0 + alto * righe)], [[0, 1, 2, 3]], mat("coppo_2"), contorno=False)
    for j in range(righe):
        y0, y1 = -pr * (1 - j / righe) - .05, -pr * (1 - (j + 1) / righe) - .02
        n = round((x1 - x0) / passo)
        w = (x1 - x0) / n
        for k in range(n):
            x = x0 + w * (k + .5)
            col = ("coppo", "coppo_3", "coppo_2", "coppo")[rnd.randrange(4)]
            c.aggiungi(*tubo([(x, y0, z0 + alto * j - .01), (x, y1, z0 + alto * (j + 1) + .015)], [w * .50, w * .40], 7), mat(col), contorno=False)


def modulo(quartiere="balconi", tipo="finestra"):
    q = quartiere
    c = Costruttore()
    _muro(c, q)
    _, cor, inc, per, rin, vano = TINTE[q]
    if q == "tetti":                                                       # tegole in basso, muro calce e abbaini sopra
        righe = {"finestra": 2, "balcone": 2, "liscio": 4}[tipo]
        _coppi(c, .045, righe, seme=righe + len(tipo))
        if tipo == "finestra":
            for x in (-.8, .8):                                            # abbaini
                B(c, x, -.16, .60, .84, .36, .80, "calce_2", .012, cont=False)
                B(c, x, -.335, .60, .58, .03, .70, vano, .002, cont=False)
                for s in (-1, 1):
                    B(c, x + s * .31, -.35, .60, .05, .05, .74, "calce_3", .008, cont=False)
                B(c, x, -.37, .235, .74, .08, .05, "calce_2", .008, cont=False)
                c.aggiungi(*prisma([(x - .44, .97), (x + .44, .97), (x, 1.17)], .36), mat("calce_2"), M=T((0, -.16, 0)), contorno=False)
                for s in (-1, 1):
                    Tu(c, [(x + s * .50, -.36, .95), (x, -.36, 1.17)], .045, "coppo", 6, cont=False)
        elif tipo == "balcone":                                            # altana di legno sul tetto
            _finestra(c, -.8, q, .40, .60, .66, aperte=False)
            _ringhiera(c, -.8, .36, 1.55, .42, .34, q)
            _finestra(c, 1.2, q, .50, .50, .50, aperte=True)
        else:                                                              # falda intera con un lucernario
            B(c, 1.0, -.40, .43, .56, .10, .34, "calce_2", .012, cont=False)
            B(c, 1.0, -.455, .43, .44, .02, .24, "celestino", .006, cont=False)
            B(c, 0, -.02, .99, LARGO, .10, .10, "calce_2", .010, cont=False)
            for k in range(8):
                B(c, -1.75 + .5 * k, -.02, .90, .10, .08, .10, "calce_3", .008, cont=False)
        return stile(c, "sfondo")
    if tipo == "finestra":
        for x in (-.8, .8):
            _finestra(c, x, q, arco_=False, aperte=q != "torre")
            if q == "torre":                                               # bifora: archetti sopra il vano
                for s in (-1, 1):
                    c.aggiungi(*tubo([(x + s * .15 + .15 * math.cos(rad(a)), -.03, .80 + .15 * math.sin(rad(a))) for a in range(0, 181, 20)], .024, 5), mat("pietra_3"), contorno=False)
                    if s > 0:
                        Tu(c, [(x, -.03, .24), (x, -.03, .82)], .026, "pietra_3", 6, cont=False)
                    Tu(c, [(x + s * .42, -.05, .24), (x + s * .42, -.05, 1.0)], .05, "pietra_3", 7, cont=False)
        if q == "balconi":
            for x in (-.8, .8):
                _fioriera(c, x, -.09, .13, .60, int(x * 10))
        if q == "panni":
            for x in (-1.78, 1.78):                                        # lampioncini
                Tu(c, [(x, 0, .80), (x, -.12, .84)], .014, "burro_4", 5, cont=False)
                c.aggiungi(*tornio([(0, .035), (.10, .055), (.13, .02), (.15, 0)], 7), mat("burro_2"), M=T((x, -.13, .70)), contorno=False)
    elif tipo == "balcone":
        _finestra(c, -.8, q, .09, .62, .92, aperte=q != "torre")
        _ringhiera(c, -.8, .09, 1.55, .36, .40, q)
        _finestra(c, 1.2, q, .36, .46, .56, aperte=q != "torre")
        if q == "balconi":
            _fioriera(c, -1.18, -.40, .36, .62, 3)
            _fioriera(c, -.42, -.40, .36, .62, 4)
            _fioriera(c, 1.2, -.09, .25, .46, 5)
        if q == "panni":                                                   # tappeto steso alla ringhiera
            B(c, -.45, -.375, .34, .44, .03, .34, "celestino_2", .006, cont=False)
            for z in (.24, .30, .36):
                B(c, -.45, -.393, z, .44, .006, .025, "burro_2", .001, cont=False)
    else:
        if q == "balconi":                                                 # rampicante sul muro liscio
            rnd = random.Random(9)
            Tu(c, [(1.45, -.02, .05), (1.52, -.03, .45), (1.38, -.03, .80), (1.50, -.02, 1.19)], .016, "verdino_2", 5, cont=False)
            for k in range(26):
                z = .06 + 1.10 * k / 25
                x = 1.46 + .07 * math.sin(z * 7) + rnd.uniform(-.24, .24)
                E(c, x, -.03, z, .075, .03, .058, "verdino" if k % 2 else "verdino_2", Ry(rnd.uniform(-50, 50)), seg=7, an=4, cont=False)
                if k % 4 == 1:
                    E(c, x + .05, -.055, z + .02, .040, .025, .040, "fiorellino", seg=7, an=4, cont=False)
            for x, z, w in ((-1.3, .72, .40), (-1.05, .62, .30), (-.2, .40, .34)):    # mattoncini a vista, appena accennati
                B(c, x, -.002, z, w, .02, .09, "cipria_3", .006, cont=False)
        elif q == "panni":                                                 # imbocco di un vicolo ad arco
            c.aggiungi(*prisma([(-.40, .06), (.40, .06), (.40, .66)] + [(.40 * math.cos(rad(a)), .66 + .36 * math.sin(rad(a))) for a in range(20, 180, 20)] + [(-.40, .66)], .02), mat("vano_2"), M=T((-.8, -.004, 0)), contorno=False)
            for k in range(9):
                a = 180 * k / 8
                B(c, -.8 + .46 * math.cos(rad(a)), -.02, .66 + .42 * math.sin(rad(a)), .10, .05, .155, "burro_2" if k % 2 else "burro_3", .008, R=Ry(90 - a), cont=False)
            for s in (-1, 1):
                for k in range(3):
                    B(c, -.8 + s * .46, -.02, .16 + .18 * k, .10, .05, .165, "burro_3" if k % 2 else "burro_2", .008, cont=False)
            Tu(c, [(1.62, -.04, 0), (1.62, -.04, PIANO)], .045, "burro_3", 7, cont=False)            # grondaia
            B(c, 1.62, -.04, .60, .12, .11, .05, "burro_4", .008, cont=False)
        else:                                                              # quadrantino in rilievo
            D(c, .8, -.01, .62, .46, .05, "pietra_3", 22, cont=False)
            D(c, .8, -.055, .62, .37, .02, "quadrante", 22, cont=False)
            for k in range(12):
                a = rad(30 * k)
                B(c, .8 + .31 * math.sin(a), -.078, .62 + .31 * math.cos(a), .022, .012, .055, "giunto", .002, R=Ry(30 * k), cont=False)
            Tu(c, [(.8, -.085, .62), (.66, -.085, .72)], .016, "giunto", 5, cont=False)
            Tu(c, [(.8, -.085, .62), (.93, -.085, .82)], .012, "giunto", 5, cont=False)
            B(c, -1.0, -.02, .62, .13, .03, .60, "vano", .006, cont=False)       # feritoia
    return stile(c, "sfondo")


def quadrante_grande():
    """Il quadrante della Torre, tre piani di diametro: ci gira sopra la lancetta()."""
    c = Costruttore()
    D(c, 0, 0, 1.75, 1.75, .07, "pietra_3", 40, cont=False)
    D(c, 0, -.06, 1.75, 1.52, .03, "quadrante", 40, cont=False)
    for k in range(60):
        a, g = rad(6 * k), k % 5 == 0
        B(c, (1.30 if g else 1.42) * math.sin(a), -.092, 1.75 + (1.30 if g else 1.42) * math.cos(a), .075 if g else .022, .014, .26 if g else .07, "giunto", .003, R=Ry(6 * k), cont=False)
    c.aggiungi(*toro(.90, .020, 36, 5), mat("pietra"), M=T((0, -.09, 1.75)), contorno=False)
    c.aggiungi(*prisma(stella(.46, .20, 8), .02), mat("pietra"), M=T((0, -.092, 1.75)), contorno=False)
    return stile(c, "sfondo")


# ---------------------------------------------------------------------------
# Piazza in fondo e profilo del paese
# ---------------------------------------------------------------------------
def selciato():
    """Terreno largo 4 (si affianca), con il piano di calpestio a z = 0,40 e i ciottoli sul davanti."""
    c = Costruttore()
    c.aggiungi(*scatola(4.0, 1.7, .36), mat("selce_2"), M=T((0, -.25, .18)), contorno=False)
    rnd = random.Random(4)
    for j in range(3):
        n = 13
        w = 4.0 / n
        for k in range(n):
            x = -2 + w * (k + .5) + (w * .25 if j % 2 else -w * .25) * .9
            x = max(-2 + w / 2, min(2 - w / 2, x))
            B(c, x, -1.10, .065 + .115 * j, w - .035, .06, .095, ("selce", "selce_3", "selce")[rnd.randrange(3)], .030, cont=False)
    B(c, 0, -.27, .375, 4.0, 1.78, .05, "selce_3", .010, cont=False)
    return stile(c, "sfondo")


def panchina():
    """Panchina verde larga quanto l'ombrello (1,6)."""
    c = Costruttore()
    for z, y in ((.40, -.24), (.40, -.10), (.40, .04)):
        B(c, 0, y, z - .02, 1.60, .12, .045, "panca", .012)
    for z in (.58, .71, .84):
        B(c, 0, .13 + (z - .58) * .15, z, 1.60, .045, .105, "panca", .012)
    for s in (-1, 1):
        x = s * .66
        Tu(c, [(x, -.26, 0), (x, -.24, .36), (x, .10, .36), (x, .17, .90)], .032, "panca_2", 6)
        Tu(c, [(x, .20, 0), (x, .10, .36)], .032, "panca_2", 6)
        Tu(c, [(x * 1.12, .12, .62), (x * 1.12, -.22, .62), (x * 1.12, -.26, .55), (x * 1.12, -.25, .38)], .026, "panca_2", 6)
    return stile(alla_base(c), None)


def fontana():
    """Fontana a conchiglia larga 1,5: l'acqua è a z = 0,36."""
    c = Costruttore()
    # valva dietro, a costole
    n = 9
    for k in range(n):
        a = -72 + 144 * k / (n - 1)
        d = Vector((math.sin(rad(a)), 0, math.cos(rad(a))))
        L = .80 + .06 * math.cos(rad(a * 1.2))
        o = Vector((0, .30, .34))
        Tu(c, [tuple(o), tuple(o + d * L * .5 + Vector((0, .06, 0))), tuple(o + d * L * .92), tuple(o + d * L)], [.045, .095, .135, .085], "conchiglia" if k % 2 else "conchiglia_2", 7)
    E(c, 0, .24, .40, .17, .08, .13, "conchiglia", seg=9, an=6)
    # vasca smerlata
    m, V, F = 24, [], []
    prof = [(0, .42), (.10, .52), (.30, .70), (.42, .75), (.44, .70), (.33, .64)]
    for j, (z, r) in enumerate(prof):
        for k in range(m):
            q = r * (1 + (.035 if k % 2 else -.02) * (z / .42))
            a = 2 * math.pi * k / m
            V.append((q * math.cos(a), q * math.sin(a) * .62 - .05, z))
    F.append(list(reversed(range(m))))
    for j in range(len(prof) - 1):
        F += [[j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k] for k in range(m)]
    c.aggiungi(V, F, mat("conchiglia"))
    c.aggiungi(*tornio([(.34, .66), (.365, .66), (.366, 0)], m), mat("acqua"), M=T((0, -.05, 0)) @ Sc(1, .62, 1), contorno=False)
    # zampilli ad arco e acqua che trabocca dal bordo
    for s in (-1, 1):
        for x1, h in ((.24, .62), (.46, .42)):
            Tu(c, [(s * x1 * t, .16 - .26 * t, .46 + h * 4 * t * (1 - t) - .08 * t) for t in [i / 9 for i in range(10)]], [.018 + .012 * i / 9 for i in range(10)], "acqua", 6, cont=False)
            E(c, s * x1, -.12, .385, .080, .055, .035, "acqua_2", seg=9, an=5, cont=False)
    for x, l in ((-.42, .10), (-.14, .17), (.12, .11), (.40, .16)):
        y = lambda z: -.05 - .62 * (.745 - (.42 - z) * .55) * math.sqrt(max(0, 1 - (x / .75) ** 2)) - .012
        Tu(c, [(x, y(.42) + .05, .435), (x, y(.42), .425), (x, y(.42 - l * .5), .42 - l * .5), (x, y(.42 - l), .42 - l)], [.045, .052, .044, .034], "acqua", 6, cont=False)
    return alla_base(c)


def bancarella():
    """Banco del fruttivendolo largo 1,9; il tendone() va a z = 1,16 e y = 0,1."""
    c = Costruttore()
    B(c, 0, 0, .24, 1.70, .46, .48, "legno", .015)
    for k in range(6):
        B(c, -.70 + .28 * k, -.235, .24, .25, .03, .42, "legno" if k % 2 else "legno_2", .010, cont=False)
    for i, (x, col) in enumerate(((-.56, "mela"), (0, "limone"), (.56, "cavolo"))):
        N = T((x, -.10, .58)) @ Rx(28)
        B(c, 0, 0, 0, .52, .36, .12, "legno_2", .012, M=N)
        for a in range(4):
            for b in range(3 if a % 2 else 2):
                E(c, -.185 + .123 * a, -.09 + .085 * b + (.04 if a % 2 == 0 else 0), .085, .072, .068, .066, col, seg=7, an=5, M=N, cont=a % 3 == 0)
    for s in (-1, 1):
        Tu(c, [(s * .90, .10, 0), (s * .90, .10, 1.55)], .030, "legno_2", 6)
        Tu(c, [(s * .90, -.50, 0), (s * .90, -.50, 1.24)], .026, "legno_2", 6)
    return alla_base(c)


def orologio():
    """Orologio su palo, alto 2,2."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, .17), (.08, .17), (.12, .09), (.30, .060), (.34, .080), (.38, .050), (1.52, .042), (1.56, .075), (1.60, .05)], 9), mat("nastro"))
    M = T((0, 0, 1.88))
    c.aggiungi(*cilindro(20, .32, .32, .20), mat("nastro"), M=M @ Rx(90))
    D(c, 0, -.095, 0, .265, .025, "quadrante", 20, M=M, cont=False)
    for k in range(12):
        B(c, .215 * math.sin(rad(30 * k)), -.122, .215 * math.cos(rad(30 * k)), .018 if k % 3 else .030, .010, .045, "inchiostro", .002, R=Ry(30 * k), M=M, cont=False)
    Tu(c, [(0, -.130, 0), (-.085, -.130, .085)], .017, "inchiostro", 5, M=M, cont=False)
    Tu(c, [(0, -.130, 0), (.02, -.130, .175)], .013, "inchiostro", 5, M=M, cont=False)
    E(c, 0, -.135, 0, .026, .015, .026, "ottone", seg=8, an=5, M=M, cont=False)
    c.aggiungi(*tornio([(.30, .06), (.34, .085), (.40, .03), (.47, 0)], 8), mat("ottone"), M=M)
    return alla_base(c)


PIAZZA = {"selciato": selciato, "panchina": panchina, "fontana": fontana, "bancarella": bancarella, "orologio": orologio}


def profilo_paese():
    """Il paese lontano in una sola tinta lilla, largo 8: case, tetti, un campanile e una cupola."""
    c = Costruttore()
    rnd = random.Random(12)
    x, m = -4.0, tinta_piatta("lontano")
    i = 0
    while x < 3.95:
        w = min(rnd.uniform(.42, .85), 4.0 - x)
        h = .9 + 1.0 * math.exp(-((x + w / 2 - .4) / 1.7) ** 2) + rnd.uniform(-.18, .22)
        y = .002 * (i % 5)
        t = rnd.choice(("falda", "piana", "falda", "mezza"))
        cima = {"falda": [(x + w, h), (x + w / 2, h + .24), (x, h)], "mezza": [(x + w, h), (x, h + .20)], "piana": [(x + w, h), (x, h)]}[t]
        c.aggiungi(*prisma([(x, 0), (x + w, 0)] + cima, .1), m, M=T((0, y, 0)), contorno=False)
        if i % 3 == 1:
            c.aggiungi(*scatola(.09, .06, .50), m, M=T((x + w * .72, y + .01, h + .02)), contorno=False)
        x += w
        i += 1
    c.aggiungi(*prisma([(.30, 0), (.66, 0), (.66, 2.55), (.70, 2.55), (.48, 3.05), (.26, 2.55), (.30, 2.55)], .1), m, M=T((0, .02, 0)), contorno=False)
    c.aggiungi(*prisma([(-1.9, 0), (-1.1, 0), (-1.1, 1.6)] + [(-1.5 + .4 * math.cos(rad(a)), 1.6 + .46 * math.sin(rad(a))) for a in range(20, 180, 20)] + [(-1.9, 1.6)], .1), m, M=T((0, .02, 0)), contorno=False)
    return stile(c, "sfondo")


# ---------------------------------------------------------------------------
# Solo per la scena: cielo, aria calda e scie, che nel gioco disegna il canvas
# ---------------------------------------------------------------------------
def cielo(w, h, y):
    """Piano sfumato dall'albicocca (in basso) al lilla (in alto), luminoso di suo."""
    m = bpy.data.materials.new("cielo")
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out, em = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    geo, sep, rampa = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = h
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], div.inputs[0])
    nt.links.new(div.outputs[0], rampa.inputs["Fac"])
    e = rampa.color_ramp.elements
    e[0].position, e[0].color = 0.10, lineare("#FFD9AE")
    e[1].position, e[1].color = 0.95, lineare("lilla")
    k = rampa.color_ramp.elements.new(.52)
    k.color = lineare("#F6CDD0")
    nt.links.new(rampa.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    c = Costruttore()
    c.aggiungi(*scatola(w, .02, h), m, M=T((0, y, h / 2)), contorno=False)
    return stile(c, "sfondo")


def ricciolo(x, z, k=1.0, verso=1):
    """Un ricciolino d'aria calda: S che sale e si arrotola in cima."""
    c = Costruttore()
    pti = [(x + verso * .07 * k * math.sin(t * 5.2), 0, z + .62 * k * t) for t in [i / 10 for i in range(11)]]
    x0, z0 = pti[-1][0], pti[-1][2]
    for i in range(1, 11):
        a = rad(180 - 40 * i)
        r = .085 * k * (1 - i / 14)
        pti.append((x0 + verso * (.085 * k + r * math.cos(a)), 0, z0 + r * math.sin(a) + .02 * k))
    n = len(pti)
    c.aggiungi(*tubo(pti, [.010 * k + .020 * k * math.sin(math.pi * i / (n - 1)) for i in range(n)], 6), velo("aria", "#FFFFFF", .85, .7), contorno=False)
    return stile(c, "sfondo")


def scie(righe):
    """Trattini verticali sfumati: da dove Ermengarda è appena caduta."""
    c = Costruttore()
    for x, z0, z1, r in righe:
        c.aggiungi(*tubo([(x, 0, z0), (x, 0, (z0 + z1) / 2), (x, 0, z1)], [r, r * .8, r * .1], 6), velo("scia", "#FFFFFF", .75, .6), contorno=False)
    return stile(c, "sfondo")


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
def _mettitore():
    def metti(c, x, z, k=1.0, y=0.0, rz=0, ry=0, specchia=False):
        M = T((x, y, z)) @ Rz(rz) @ Ry(ry) @ Sc(-k if specchia else k, k, k)
        c = pronto(c)
        if specchia:                                                       # specchio vero: si rovesciano anche le facce
            c.v = [(-p[0], p[1], p[2]) for p in c.v]
            c.f = [list(reversed(f)) for f in c.f]
            M = T((x, y, z)) @ Rz(rz) @ Ry(ry) @ Sc(k, k, k)
        return oggetto(c.mesh("m"), M)
    return metti


def con_ombrello(metti, posa, x, z, k=1.0, y=0.0, stato=None, fantasia="magenta"):
    """Ermengarda e il suo ombrello, già in mano."""
    e = ermengarda(posa)
    M = matrice_ombrello(e)
    metti(e, x, z, k, y=y)
    o = ombrello(stato or stato_per(posa), fantasia)
    o.trasforma(M)
    metti(o, x, z, k, y=y)


def luci(forza=2.4):
    """Sole basso del mattino da sinistra e riempimento azzurro: ombre lunghe e fredde."""
    luce("sole", forza, "#FFEFDA", direzione=(0.62, 1.0, -0.62), ang=3)
    luce("riempimento", 0.7, "#C9D6F6", direzione=(-0.7, 0.8, -0.15), ang=30)


def riga(metti, gruppi, x0, x1, z, k=1.0):
    """Mette in fila i gruppi di pezzi fra x0 e x1 con spazi uguali, misurandone l'ingombro: niente si tocca.
    Un gruppo è un Costruttore o una lista di (Costruttore, x, y, z) che stanno insieme."""
    gruppi = [g if isinstance(g, list) else [(g, 0, 0, 0)] for g in gruppi]
    ing = []
    for g in gruppi:
        xs = [p[0] + x for c, x, y, zz in g for p in c.v]
        ing.append((min(xs) * k, max(xs) * k))
    vuoto = (x1 - x0 - sum(b - a for a, b in ing)) / max(1, len(gruppi) - 1)
    if vuoto < .05:
        print("ATTENZIONE: riga stretta a z =", z, "spazio", round(vuoto, 3))
    x = x0
    for g, (a, b) in zip(gruppi, ing):
        for c, dx, dy, dz in g:
            metti(c, x - a + dx * k, z + dz * k, k, y=dy * k)
        x += b - a + vuoto


def gruppo_ombrello(posa, fantasia="magenta"):
    e = ermengarda(posa)
    o = ombrello(stato_per(posa), fantasia)
    o.trasforma(matrice_ombrello(e))
    return [(e, 0, 0, 0), (o, 0, 0, 0)]


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E4E6F6", 0.60)
    L = 16.0
    c = Costruttore()
    c.aggiungi(*scatola(60, .1, 60), materiale("vetrina", "#DCD9E2", rough=1.0), M=T((L / 2, .60, L / 2)), contorno=False)
    oggetto(c.mesh("vetrina"))
    metti = _mettitore()
    a, b = .35, L - .35
    # 1. Ermengarda: sette pose, ognuna col suo ombrello
    riga(metti, [gruppo_ombrello(p) for p in POSE_ERMENGARDA], a, b, 13.20, 1.15)
    # 2. quattro stati per quattro fantasie
    riga(metti, [ombrello(s, f) for f in FANTASIE for s in STATI_OMBRELLO], a, b, 11.55, .80)
    # 3. vicini e cose da prendere
    riga(metti, [vicino(n, p) for n in VICINI for p in POSE_VICINO] + [f() for f in COSE.values()], a, b, 9.72, 1.22)
    # 4. la piazza, con Sagramoro
    riga(metti, [[(panchina(), 0, 0, 0), (sagramoro("aspetta"), 0, 0, 0)], sagramoro("applaude"), sagramoro("si_ripara"), fontana(),
                 [(bancarella(), 0, 0, 0), (tendone(False), 0, .1, 1.16)], [(bancarella(), 0, 0, 0), (tendone(True), 0, .1, 1.16)], orologio(), cesto()], a, b, 7.42, .92)
    # 5. ostacoli
    riga(metti, [filo(p, v) for p in PANNI for v in (False, True)], a, b, 5.98, 1.10)
    riga(metti, [vaso("piccolo"), vaso("grande"), piccioni(False), piccioni(True), comignolo(), tenda_righe(), tendone(False), tendone(True)], a, b, 4.62, 1.15)
    # 6. facciate, quadrante con la lancetta, selciato e profilo del paese
    for i, q in enumerate(QUARTIERI):
        for j, t in enumerate(TIPI_MODULO):
            metti(modulo(q, t), 1.85 + 3.08 * i, .32 + .87 * (2 - j), .725)
    metti(quadrante_grande(), 14.20, .28, .78)
    metti(lancetta(), 14.20, .28 + 1.75 * .78, .62, y=-.14, ry=38)
    metti(selciato(), 2.35, 3.40, .97, y=-.35)
    metti(profilo_paese(), 9.0, 3.16, .40)
    luci(2.0)
    camera(sc, (L / 2, -40, L / 2 + 40 * math.tan(rad(4))), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Ermengarda si è appena buttata (le scie) e ha riaperto l'ombrello sopra un incrocio: a sinistra il bucato
    piegato dal vento, a destra i piccioni, in mezzo il varco libero con la lettera, da sinistra la brioche del vicino."""
    sc = svuota_scena()
    mondo(sc, "#D9DDF8", 0.62)
    metti = _mettitore()
    alto = 4.0 * 16 / 9
    metti(cielo(9, alto + 1.2, 3.2), 0, -.5)
    metti(profilo_paese(), 1.24, -.45, 1.0, y=2.6)                         # il campanile cade nella striscia di cielo
    # facciata: la strada finisce a destra con una striscia di cielo
    X = -.62
    tipi = ("finestra", "liscio", "balcone", "finestra", "liscio", "finestra")
    for j, t in enumerate(tipi):
        metti(modulo("balconi", t), X, -.02 + PIANO * j, 1.0)
    c = Costruttore()                                                      # spigolo della casa
    B(c, X + 2.02, -.02, 3.7, .12, .12, 7.6, "cipria_2", .02, cont=False)
    metti(stile(c, "sfondo"), 0, 0)
    con_ombrello(metti, "sporta", .02, 4.42, 1.0, y=-.95)
    metti(scie(((-.30, 6.42, 7.0, .020), (.12, 6.55, 7.3, .022), (.62, 6.62, 7.2, .022), (1.06, 6.42, 6.98, .020), (.84, 6.50, 6.80, .014))), 0, 0, y=-.6)
    v = vicino("bigodini", "offre")
    p = v.mano
    metti(v, X - .8, 3.80, 1.05, y=-.12)
    metti(brioche(), X - .8 + p.x * 1.05 + .10, 3.80 + p.z * 1.05 + .02, 1.0, y=-.42)
    metti(filo("lenzuolo", True), -1.02, 2.42, 1.0, y=-.66)
    metti(piccioni(False), 1.30, 3.02, 1.0, y=-.40)
    metti(lettera(), .34, 2.30, 1.1, y=-.45)
    metti(vaso("grande"), -1.50, .62, 1.0, y=-.25)
    metti(comignolo(), 1.36, -.12, 1.18, y=-.35)
    for x, z, k, s in ((1.22, 1.12, .95, 1), (1.50, 1.42, .80, -1), (1.26, 1.92, .75, 1)):
        metti(ricciolo(x, z, k, s), 0, 0, y=-.45)
    w = vicino("violinista", "esulta")
    metti(w, X + .8, .20, 1.05, y=-.12)
    luci(2.2)
    camera(sc, (0, -30, alto / 2 + 30 * math.tan(rad(4))), (0, 0, alto / 2), orto=alto)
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
    """Nome del file -> funzione che costruisce il modello."""
    out = {"ermengarda-" + p: lambda p=p: ermengarda(p) for p in POSE_ERMENGARDA}
    for f in FANTASIE:
        for s in STATI_OMBRELLO:
            out["ombrello-%s%s" % (s, "" if f == "magenta" else "-" + f)] = lambda s=s, f=f: ombrello(s, f)
    out.update(COSE)
    out.update({"vicino-%s-%s" % (n, p): lambda n=n, p=p: vicino(n, p) for n in VICINI for p in POSE_VICINO})
    out.update({"sagramoro-" + p.replace("_", "-"): lambda p=p: sagramoro(p) for p in POSE_SAGRAMORO})
    out["cesto"] = cesto
    out.update({"filo-%s-%s" % (p, "piegato" if v else "dritto"): lambda p=p, v=v: filo(p, v) for p in PANNI for v in (False, True)})
    out.update({"vaso-" + g: lambda g=g: vaso(g) for g in ("piccolo", "grande")})
    out.update({"piccioni-fermi": piccioni, "piccioni-volo": lambda: piccioni(True), "comignolo": comignolo, "tenda-righe": tenda_righe,
                "tendone-dritto": tendone, "tendone-sfondato": lambda: tendone(True), "lancetta": lancetta})
    out.update({"facciata-%s-%s" % (q, t): lambda q=q, t=t: modulo(q, t) for q in QUARTIERI for t in TIPI_MODULO})
    out["quadrante-grande"] = quadrante_grande
    out.update(PIAZZA)
    out["profilo-paese"] = profilo_paese
    return out


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        pulisci_oggetti()
        oggetto(pronto(f()).mesh(nome, per_glb=True), nome=nome)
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
