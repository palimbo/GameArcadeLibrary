"""
I Buchi non si Tappano - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte, come una casa di bambola: +X è la destra dello schermo, +Z l'alto, la camera
sta a -Y, ortogonale e alzata di INCLINA gradi. 1 unità = 100 punti del canvas (360 x 640 = 3,6 x 6,4).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    nave(verso)                               verso = verticale | orizzontale; origine sotto la chiglia, al centro
    PIANI[verso], POSTI_NAVE[verso]           quote dei tre ponti e punto d'appoggio (x, z) di ogni posto; SCALA[verso]
                                              (in verticale pentolone e organetto si toccano: meglio non nello stesso viaggio)
    luci_nave(verso, M)                       le luci dei ponti, da accendere insieme a _luci()
    buco(misura, bordo)                       misura = piccolo | grande; bordo = BORDI oppure None (in mano); origine al centro
    posto(nome, stato)                        nome in POSTI; stato = pieno | vuoto (formaggio: 1, 2, 3); origine alla base
    FORO[nome]                                (x, y, z) dove si attacca il buco, rispetto all'origine del posto
    pompa(fase)  bandierine(accese)  bandierina(colore)   bandierine: le prime «accese» colorate, le altre spente
    capitana(posa)                            comanda | stupita | monete
    marinaio(tipo, posa, faccia, fase)        tipo 0-2; posa = pompa | canta | dorme; faccia = contenta | imbronciata
    picchio(posa)  topo(n)  gallina()  balena(faccia)  pirati(stato)  mongolfiera()  gabbiano()
    onda(n)                                   striscia ripetibile, larga ONDA_L, senza contorno ai capi
    nuvola(colore, bucata)  scoglio()  gorgo()  isola(nome)  luna()  stella()  carta(w, h)  mano()
Quello che resta in un posto (l'anello che si consuma), l'acqua, le monete, le note e i raggi li disegna il canvas.

Stile: facce piatte, palette «Latta sul mare verde», contorno petrolio scuro (Solidify a normali invertite).
Il nero #15100E è solo dei buchi: contorni, occhi e ombre usano sempre un blu o un petrolio più chiaro.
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
INCLINA = 11           # gradi di cui la camera del gioco guarda dall'alto
rad = math.radians

# Palette «Latta sul mare verde»
COL = {
    "vetro": "#1F8A7D", "vetro_2": "#156A63", "abisso": "#0E4A4A", "lacca": "#C43A31", "avorio": "#F5EBD3", "miele": "#D9A05B",
    "giacca": "#234E70", "formaggio": "#F4C542", "rame": "#B8693D", "balena": "#7FA7B5", "pergamena": "#EAD9B0",
    "nero": "#15100E",                                                      # riservato ai buchi
    # derivati
    "contorno": "#16363D", "inchiostro": "#1C3A4C", "lacca_scura": "#96281F", "lacca_chiara": "#DB5C4C", "avorio_2": "#DECFAE", "miele_2": "#CB8F4B", "miele_3": "#E3B06E",
    "noce": "#8A5A38", "noce_2": "#75492D", "noce_3": "#9E6A43", "giacca_2": "#2F658F", "giacca_scura": "#1B3E5A", "formaggio_2": "#E0A92C", "formaggio_3": "#FBDD7E", "crosta": "#D88B2C",
    "rame_2": "#D08A58", "rame_scuro": "#8F4C2A", "ottone": "#E0AE48", "ottone_scuro": "#B07F2B", "ferro": "#5C7079", "ferro_2": "#7A8F97", "vetro_chiaro": "#58B5A2", "schiuma": "#D5EFE3",
    "stiva_1": "#9C9468", "stiva_2": "#928A60", "stiva_3": "#A69E72", "costola": "#6F6A4C", "ponte_1": "#EBC58C", "ponte_2": "#E2B97C",
    "pelle_1": "#F3BE9C", "pelle_2": "#C98B62", "pelle_3": "#F7CDB2", "guancia": "#E98873", "bocca": "#7C2B33", "lingua": "#E5786C", "bianco": "#FFFFFF", "capelli": "#C4622F", "capelli_2": "#A64D22",
    "balena_2": "#A3C3CC", "balena_scura": "#5F8A9B", "tempesta": "#5B7089", "tempesta_2": "#6B819A", "tempesta_3": "#4D6078", "rosa": "#F2B5B4", "rosa_2": "#F8CDC6", "rosa_3": "#E79C9F",
    "oro": "#F7C948", "sole": "#FFE9A6", "vinaccia": "#6A3850", "vinaccia_2": "#7E4761", "vinaccia_3": "#512A3E", "piuma": "#3D3F5C", "piuma_2": "#4D5072", "topo": "#A79A94", "topo_2": "#C2B6AE",
    "roccia": "#7C8E8C", "roccia_2": "#91A3A0", "roccia_3": "#687A79", "erba": "#6DA567", "erba_2": "#5A9159", "sabbia": "#EBD3A0", "spento": "#A9A792", "arancia": "#EE8A3C", "luna": "#FBEFC4", "cielo": "#BFE3DC", "cielo_2": "#A5D5CF",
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


def materiale_contorno_render(nome="contorno", forza=1.0):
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
    em.inputs["Strength"].default_value = forza
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare(nome)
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

    def contorna(self, spess, materiale_=None):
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
        nb = len(me.vertices)
        for i, p in enumerate(vs):                  # agli angoli stretti il guscio non deve fare spuntoni
            b = me.vertices[i % nb].co
            if (p - b).length > 1.8 * spess:
                vs[i] = b + (p - b).normalized() * 1.8 * spess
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
        self.aggiungi(vs2, fs2, materiale_ or materiale_contorno_render(), contorno=False)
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


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco


_BLOCCHI = [0]
I4 = Matrix.Identity(4)
SPESS = 0.012          # spessore del contorno


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo con gli spigoli smussati, centrato nell'origine. Ogni blocco è più piccolo del
    precedente di qualche decimo di millimetro: due facce esattamente sullo stesso piano (o i loro
    contorni) in Cycles verrebbero nere."""
    _BLOCCHI[0] = (_BLOCCHI[0] + 1) % 11
    d = 0.0004 * _BLOCCHI[0]
    sx, sy, sz = sx - d, sy - d, sz - d
    if b <= .008:                                                           # pezzi minuti: niente smusso, metà dei triangoli
        return scatola(sx, sy, sz)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    return da_bm(bm)


FINITURE = {"ottone": (0.32, 0.45), "ottone_scuro": (0.35, 0.45), "rame": (0.32, 0.40), "rame_2": (0.32, 0.40), "rame_scuro": (0.4, 0.35), "ferro": (0.4, 0.3), "ferro_2": (0.4, 0.3)}
OPACHI = ("avorio", "avorio_2", "pergamena", "schiuma", "pelle_1", "pelle_2", "pelle_3", "guancia", "tempesta", "tempesta_2", "tempesta_3", "rosa", "rosa_2", "rosa_3", "sabbia", "erba", "erba_2",
          "stiva_1", "stiva_2", "stiva_3", "costola", "roccia", "roccia_2", "roccia_3", "piuma", "piuma_2", "topo", "topo_2", "vetro", "vetro_2", "abisso", "vetro_chiaro")


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette; legno e latta sono laccati, stoffa e pelle opache."""
    if not isinstance(nome, str):                                           # è già un materiale (luminoso, velato)
        return nome
    if nome == "nero":
        return materiale_nero()
    r, m = FINITURE.get(nome, (0.85 if nome in OPACHI else 0.42, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def materiale_nero():
    """Il buco: nero pieno uguale da tutte le parti, senza riflessi."""
    if "nero" in _MAT:
        return _MAT["nero"]
    m = materiale("nero", "#000000", rough=1.0)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Emission Color"].default_value = lineare("nero")
    b.inputs["Emission Strength"].default_value = 1.0
    m.diffuse_color = lineare("nero")
    return m


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (vetri della finestra, paralume acceso)."""
    return materiale(nome + "_luce", nome, emis=forza)


def luminoso_colore(esa, forza=1.0):
    """Colore pieno che non prende luce né ombre (il cielo della scena)."""
    if esa + "_luce" in _MAT:
        return _MAT[esa + "_luce"]
    m = materiale(esa + "_luce", esa, rough=1.0, emis=forza)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Specular IOR Level"].default_value = 0.0
    return m


def velato(nome, alfa=.5, forza=.35):
    """Colore trasparente che splende un poco: raggi di sole e acqua nella stiva."""
    m = materiale(nome + "_velo", nome, rough=.6, emis=forza)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alfa
    return m


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        c.contorna(spess)
        c.contornato = True
    return c


def E(c, x, y, z, rx, ry, rz, col, R=I4, seg=10, an=7, cont=True, M=I4):
    """Ellissoide."""
    c.aggiungi(*sfera(seg, an), mat(col), M=M @ T((x, y, z)) @ R @ Sc(rx, ry, rz), contorno=cont)


def Tu(c, pti, r, col, lati=6, cont=True, M=I4, piatto=1.0):
    """Tubetto lungo una polilinea."""
    c.aggiungi(*tubo(pti, r, lati, piatto), mat(col), M=M, contorno=cont)


def B(c, x, y, z, sx, sy, sz, col, b=0.02, R=I4, cont=True, M=I4):
    """Blocco smussato con il centro in (x, y, z)."""
    c.aggiungi(*blocco(sx, sy, sz, b), mat(col), M=M @ T((x, y, z)) @ R, contorno=cont)


def D(c, x, y, z, r, spess, col, seg=16, cont=True, M=I4, r2=None):
    """Disco steso: base in z, faccia di sopra in z + spess."""
    r2 = r * 0.93 if r2 is None else r2
    c.aggiungi(*tornio([(0, r), (spess * 0.6, r), (spess, r2)], seg), mat(col), M=M @ T((x, y, z)), contorno=cont)


def pannello(c, poli, y, spess, col, cont=True, M=I4):
    """Poligono (x, z) visto di fronte: il retro sta in y, la faccia davanti in y - spess. Regge i contorni concavi."""
    lastra(c, poli, 0, spess, col, cont, M @ T((0, y, 0)) @ Rx(90))


def lastra(c, poli, z, spess, col, cont=False, M=I4):
    """Poligono (x, y) spesso, steso: base in z, faccia di sopra in z + spess. Regge anche i contorni concavi."""
    materiale_ = col if not isinstance(col, str) else mat(col)
    bm = bmesh.new()
    a = [bm.verts.new((p[0], p[1], 0)) for p in poli]
    b = [bm.verts.new((p[0], p[1], spess)) for p in poli]
    n = len(poli)
    area = sum(poli[i][0] * poli[(i + 1) % n][1] - poli[(i + 1) % n][0] * poli[i][1] for i in range(n))
    if area < 0:
        a.reverse(), b.reverse()
    bm.faces.new(b)
    bm.faces.new(list(reversed(a)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.normal_update()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    c.aggiungi(*da_bm(bm, False), materiale_, M=M @ T((0, 0, z)), contorno=cont)


def ret(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ellisse(rx, rz, n=12, a0=0.0, a1=360.0, x=0.0, z=0.0):
    k = n if abs(a1 - a0) >= 359.9 else n - 1
    return [(x + rx * math.cos(rad(a0 + (a1 - a0) * i / k)), z + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


def arrotondato(w, h, r, n=5):
    """Rettangolo con gli angoli tondi, centrato."""
    out = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        out += ellisse(r, r, n, a, a + 90, sx * (w / 2 - r), sy * (h / 2 - r))
    return out


def anello(pti, r, lati=6, piatto=1.0):
    """Tubo chiuso ad anello lungo un contorno (x, y) steso: r in larghezza, r * piatto in altezza."""
    v, f, n = [], [], len(pti)
    for i in range(n):
        a, b, d = Vector(pti[i - 1]), Vector(pti[i]), Vector(pti[(i + 1) % n])
        t = (d - a).normalized()
        nn = Vector((t.y, -t.x))
        for k in range(lati):
            q = 2 * math.pi * (k + .5) / lati
            p = b + nn * math.cos(q) * r
            v.append((p.x, p.y, math.sin(q) * r * piatto))
    for i in range(n):
        for k in range(lati):
            j, l = (i + 1) % n, (k + 1) % lati
            f.append([i * lati + k, j * lati + k, j * lati + l, i * lati + l])
    return v, f


def foglio(c, P, spess, sopra, sotto, cont=True, M=I4):
    """Telo spesso da una griglia di punti P[i][j] (sopra può essere una funzione (i, j) -> colore); la faccia «sopra» sta dalla parte della normale."""
    n, m = len(P), len(P[0])
    Q = [[Vector(p) for p in r] for r in P]
    va, vb = [], []
    for i in range(n):
        for j in range(m):
            du = Q[min(i + 1, n - 1)][j] - Q[max(i - 1, 0)][j]
            dv = Q[i][min(j + 1, m - 1)] - Q[i][max(j - 1, 0)]
            k = du.cross(dv).normalized() * spess / 2
            va.append(Q[i][j] + k), vb.append(Q[i][j] - k)
    fa = [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)]
    fb = [list(reversed(f)) for f in fa]
    giro = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    idx = [i * m + j for i, j in giro]
    o = n * m
    # più colori sulla stessa pelle: i vertici sono in comune, così il contorno resta chiuso
    colore = sopra if callable(sopra) else (lambda i, j: sopra)
    base = c.aggiungi(va + vb, [], mat(colore(0, 0)), M=M, contorno=cont)
    for k, fac in enumerate(fa):
        ms = mat(colore(k // (m - 1), k % (m - 1)))
        if ms not in c.mats:
            c.mats.append(ms)
        c.f.append([base + i for i in fac]), c.m.append(c.mats.index(ms)), c.bordo.append(cont)
    sotto_f, sotto = sotto, sotto(0, 0) if callable(sotto) else sotto
    if mat(sotto) not in c.mats:
        c.mats.append(mat(sotto))
    ms = c.mats.index(mat(sotto))
    if callable(sotto_f):
        for k, fac in enumerate(fb):
            q = mat(sotto_f(k // (m - 1), k % (m - 1)))
            if q not in c.mats:
                c.mats.append(q)
            c.f.append([base + o + i for i in fac]), c.m.append(c.mats.index(q)), c.bordo.append(cont)
        fb = []
    extra = [[o + i for i in f] for f in fb] + [[idx[k], idx[(k + 1) % len(idx)], o + idx[(k + 1) % len(idx)], o + idx[k]] for k in range(len(idx))]
    for f in extra:
        c.f.append([base + i for i in f]), c.m.append(ms), c.bordo.append(cont)


def liscia(pti, raggi, n=5):
    """Curva morbida (Catmull-Rom) per i punti dati, con i raggi interpolati."""
    P = [Vector(p) for p in pti]
    out, r = [], []
    for i in range(len(P) - 1):
        a, b, d, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * b) + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
            s = t * t * (3 - 2 * t)
            r.append(raggi[i] * (1 - s) + raggi[i + 1] * s)
    return out + [P[-1]], r + [raggi[-1]]


def stoffa(c, pti, raggi, colori, piatto=.7, lati=10, n=5, passo=1, cont=True):
    """Pezzo di corpo morbido lungo una curva, a strisce di «passo» anelli se i colori sono più di uno."""
    p, r = liscia(pti, raggi, n)
    v, f = tubo(p, r, lati, piatto)
    base = len(c.v)
    c.aggiungi(v, [], mat(colori[0]))
    for i, fa in enumerate(f):
        m = mat(colori[(min(i // lati, len(p) - 2) // passo) % len(colori)])
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + k for k in fa]), c.m.append(c.mats.index(m)), c.bordo.append(cont)


# --- superfici su cui si appoggiano i lineamenti (disegnati di fronte): ("sfera", cx, cy, cz, rx, ry, rz) o ("piano", y) ---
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


def decal(c, H, poli, x, z, col, h=0.010, gira=0.0, M=I4, anelli=(0.5, 1.0)):
    """Macchia di colore che segue la superficie: poligono (u, v) stellato rispetto al suo centro."""
    if gira:
        a = rad(gira)
        poli = [(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)) for u, v in poli]
    n = len(poli)
    mu, mv = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    v, f = [sup(H, x + mu, z + mv, h)], []
    for k in anelli:
        v += [sup(H, x + mu + (p[0] - mu) * k, z + mv + (p[1] - mv) * k, h) for p in poli]
    v += [sup(H, x + p[0], z + p[1], -0.02) for p in poli]
    f += [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for a in range(len(anelli)):
        o = 1 + a * n
        f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, mat(col), M=M, contorno=False)


def tratto(c, H, pti, r, col="inchiostro", h=0.008, M=I4, lati=5):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati), mat(col), M=M, contorno=False)


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)




# ---------------------------------------------------------------------------
# Aiuti per latta, assi e facce
# ---------------------------------------------------------------------------
def toro(R, r, seg=20, lati=8, sx=1.0, sz=1.0):
    """Anello nel piano xz (visto di fronte); sx, sz lo schiacciano."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(lati):
            b = 2 * math.pi * (k + 0.5) / lati
            q = R + r * math.cos(b)
            v.append((q * math.cos(a) * sx, r * math.sin(b), q * math.sin(a) * sz))
    for i in range(seg):
        for k in range(lati):
            i2, k2 = (i + 1) % seg, (k + 1) % lati
            f.append([i * lati + k, i * lati + k2, i2 * lati + k2, i2 * lati + k])
    return v, f


def An(c, x, y, z, R, r, col, seg=20, lati=6, sx=1.0, sz=1.0, cont=True, M=I4, R0=I4):
    """Anello visto di fronte, col centro in (x, y, z)."""
    c.aggiungi(*toro(R, r, seg, lati, sx, sz), mat(col), M=M @ T((x, y, z)) @ R0, contorno=cont)


def To(c, prof, col, seg=12, M=I4, cont=True, sfasa=.5):
    """Solido al tornio attorno a z; col può essere una funzione (fascia, spicchio) -> colore."""
    v, f = tornio(prof, seg, sfasa)
    if not callable(col):
        c.aggiungi(v, f, mat(col), M=M, contorno=cont)
        return
    base = c.aggiungi(v, [], mat(col(0, 0)), M=M)
    k0 = 1 if prof[0][1] > 0 else 0
    for i, fa in enumerate(f):
        if i < k0:
            q = col(0, 0)
        else:
            j = min((i - k0) // seg, len(prof) - 2)
            q = col(j, (i - k0) % seg)
        m = mat(q)
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + k for k in fa]), c.m.append(c.mats.index(m)), c.bordo.append(cont)


def occhi(c, H, x, z, d, k, tipo, M=I4, pelle="pelle_1", guarda=(0, 0)):
    """Due occhi in x -+ d. tipo = aperti | stupiti | chiusi | felici | mezzi | cattivi."""
    for s in (-1, 1):
        ex = x + s * d
        if tipo == "chiusi":
            tratto(c, H, arco(ex, z + .012 * k, .042 * k, .034 * k, 200, 340, 6), .0105 * k, h=.008, M=M)
        elif tipo == "felici":
            tratto(c, H, arco(ex, z - .012 * k, .042 * k, .040 * k, 15, 165, 6), .0115 * k, h=.008, M=M)
        else:
            g = {"stupiti": 1.25}.get(tipo, 1.0)
            decal(c, H, ellisse(.040 * k * g, .050 * k * g, 12), ex, z, "bianco", .008, M=M)
            p = {"stupiti": .62}.get(tipo, .80)
            gx, gz = guarda[0] * k, guarda[1] * k
            decal(c, H, ellisse(.026 * k * p, .034 * k * p, 10), ex + gx, z - .004 * k + gz, "inchiostro", .013, M=M)
            decal(c, H, ellisse(.009 * k, .010 * k, 6), ex + gx + .008 * k, z + .012 * k + gz, "bianco", .018, M=M)
            if tipo == "mezzi":
                decal(c, H, [(-.048 * k, 0), (.048 * k, 0), (.044 * k, .036 * k), (.02 * k, .058 * k), (-.02 * k, .058 * k), (-.044 * k, .036 * k)], ex, z + .004 * k, pelle, .022, M=M)
                tratto(c, H, [(ex - .046 * k, z + .006 * k), (ex + .046 * k, z + .006 * k)], .009 * k, h=.022, M=M)
            if tipo == "cattivi":
                tratto(c, H, [(ex + s * .058 * k, z + .082 * k), (ex - s * .040 * k, z + .036 * k)], .015 * k, h=.020, M=M)


def bocca(c, H, x, z, k, tipo, M=I4):
    """tipo = sorriso | canto | o | broncio | onda | aperta."""
    if tipo == "sorriso":
        tratto(c, H, arco(x, z + .022 * k, .060 * k, .044 * k, 200, 340, 8), .0105 * k, h=.008, M=M)
    elif tipo == "broncio":
        tratto(c, H, arco(x, z - .030 * k, .052 * k, .040 * k, 25, 155, 7), .0115 * k, h=.008, M=M)
    elif tipo == "onda":
        tratto(c, H, [(x + (i - 3) * .022 * k, z + (.012 if i % 2 else -.012) * k) for i in range(7)], .0095 * k, h=.008, M=M)
    elif tipo == "aperta":                                                  # mezza luna che ride
        decal(c, H, [(-.062 * k, .020 * k), (.062 * k, .020 * k)] + ellisse(.062 * k, .058 * k, 7, 350, 190, 0, .016 * k), x, z, "bocca", .010, M=M)
        decal(c, H, ellisse(.030 * k, .016 * k, 8), x, z - .024 * k, "lingua", .015, M=M)
    else:
        rx, rz = (.052, .062) if tipo == "canto" else (.026, .034)
        decal(c, H, ellisse(rx * k, rz * k, 12), x, z, "bocca", .010, M=M)
        if tipo == "canto":
            decal(c, H, ellisse(rx * .62 * k, rz * .42 * k, 9), x, z - .028 * k, "lingua", .015, M=M)


def guance(c, H, x, z, d, k, col="guancia", M=I4):
    for s in (-1, 1):
        decal(c, H, ellisse(.034 * k, .024 * k, 9), x + s * d, z, col, .007, M=M)


def braccio(c, pti, maniche, pelle, r=.044, mano_r=.050, passo=1, polso=None, M=I4):
    """Braccio morbido dalla spalla al polso, con la mano in fondo: la manica arriva fin dentro la mano."""
    P = [M @ Vector(p) for p in pti]
    d = (P[-1] - P[-2]).normalized()
    fine = P[-1] - d * min(mano_r * .75, (P[-1] - P[-2]).length * .6)
    stoffa(c, P[:-1] + [fine], [r * 1.12] + [r] * (len(P) - 1), maniche, 1.0, 6, 3 if len(maniche) > 1 else 2, passo)
    if polso:
        Tu(c, [fine - d * .030, fine + d * .004], r * 1.22, polso, 7)
    E(c, *P[-1], mano_r, mano_r * .92, mano_r, pelle, seg=8, an=6)


# ---------------------------------------------------------------------------
# La nave in spaccato
# ---------------------------------------------------------------------------
PIANI = {   # (pavimento della stiva, della sottocoperta, della coperta, fine della murata)
    "verticale": (.28, 1.17, 2.14, 2.50), "orizzontale": (.24, .98, 1.78, 2.08)}
SCALA = {"verticale": 1.0, "orizzontale": .84}
FONDO = .80                                                                 # profondità della nave
SPONDA = {"verticale": .19, "orizzontale": .18}                             # quanto è grosso lo scafo tagliato
MASSIMO = {"verticale": .80, "orizzontale": .66}                            # quota della riga rossa
_PROFILO = {
    "verticale": [(-1.60, 2.98), (-1.68, 2.55), (-1.70, 2.14), (-1.69, 1.60), (-1.64, 1.05), (-1.50, .55), (-1.16, .17), (-.62, .02), (0, 0), (.62, .02), (1.18, .17), (1.51, .55), (1.65, 1.05), (1.69, 1.60), (1.69, 2.14), (1.66, 2.55), (1.56, 2.86)],
    "orizzontale": [(-2.52, 2.52), (-2.58, 2.12), (-2.57, 1.78), (-2.54, 1.34), (-2.44, .88), (-2.22, .44), (-1.75, .11), (-.9, .01), (0, 0), (.9, .01), (1.77, .11), (2.24, .43), (2.46, .88), (2.55, 1.34), (2.57, 1.78), (2.55, 2.12), (2.44, 2.42)]}
ALBERO = {"verticale": (0.0, 4.12), "orizzontale": (0.0, 3.36)}
POSTI_NAVE = {   # punto d'appoggio (x, z) di ogni posto; y = Y_POSTI
    "verticale": {"cannone": (-1.10, 2.14), "giacca": (-.52, 2.14), "cappello": (.0, 2.42), "catena": (1.21, 2.14), "vela": (0, 2.72),
                  "botte": (-1.08, 1.17), "amaca": (-.12, 1.17), "pentolone": (1.08, 1.17), "organetto": (.72, 1.17),
                  "cassa": (-.80, .28), "formaggio": (-.02, .28), "pavimento": (.78, .28), "pompa": (.51, 2.14)},
    "orizzontale": {"cannone": (-1.95, 1.78), "giacca": (-1.10, 1.78), "cappello": (.0, 1.98), "catena": (1.95, 1.78), "vela": (0, 2.18),
                    "botte": (-1.95, .98), "amaca": (-.85, .98), "pentolone": (.95, .98), "organetto": (1.80, .98),
                    "cassa": (-1.35, .24), "formaggio": (-.35, .24), "pavimento": (.60, .24), "pompa": (1.10, 1.78)}}
Y_POSTI = .38


def profilo_nave(verso, dentro=False):
    """Profilo liscio dello scafo da poppa a prua: quello di fuori o quello del taglio interno."""
    p, _ = liscia([(x, 0, z) for x, z in _PROFILO[verso]], [1] * len(_PROFILO[verso]), 3)
    pts = [(q.x, q.z) for q in p]
    if not dentro:
        return pts
    s, out = SPONDA[verso], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        q = s * (.62 + .38 * min(1, max(0, (PIANI[verso][2] + .1 - z) / .4)))   # la murata è più sottile
        out.append((x - t.y * q, z + t.x * q))
    return out


def largo(verso, z):
    """(x sinistra, x destra) dell'interno della nave alla quota z."""
    P = profilo_nave(verso, True)
    m = min(range(len(P)), key=lambda i: P[i][1])

    def x_a(Q):
        for a, b in zip(Q[:-1], Q[1:]):
            if min(a[1], b[1]) <= z <= max(a[1], b[1]) and a[1] != b[1]:
                return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
        return Q[0][0] if z > Q[0][1] else Q[-1][0]
    return x_a(P[:m + 1]), x_a(list(reversed(P[m:])))


def _parete(c, verso, z0, z1, y, passo, colori, seme):
    """Fasciame di fondo: corsi orizzontali di assi che seguono la curva dello scafo."""
    rnd = random.Random(seme)
    n = max(1, round((z1 - z0) / passo))
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        l0, r0 = largo(verso, a)
        l1, r1 = largo(verso, b)
        t = rnd.uniform(.25, .75)                                           # ogni corso ha una giunta
        g = .007
        m0, m1 = l0 + (r0 - l0) * t, l1 + (r1 - l1) * t
        for q in ([(l0 - .04, a + g), (m0 - g, a + g), (m1 - g, b - g), (l1 - .04, b - g)], [(m0 + g, a + g), (r0 + .04, a + g), (r1 + .04, b - g), (m1 + g, b - g)]):
            pannello(c, q, y, .03, rnd.choice(colori), cont=False)


def Ri(c, x, y, z, r, col="ottone"):
    """Ribattino visto di fronte: pochi triangoli."""
    c.aggiungi(*tornio([(0, r), (r * .7, 0)], 6), mat(col), M=T((x, y, z)) @ Rx(90), contorno=False)


def _finestrella(c, x, y, z, k=1.0):
    """Finestrella quadrata col mare chiaro: tonda sembrerebbe un buco."""
    B(c, x, y, z, .30 * k, .05, .30 * k, "ottone", .02)
    B(c, x, y - .02, z, .23 * k, .04, .23 * k, "cielo", .008, cont=False)
    pannello(c, [(x - .115 * k, z - .115 * k), (x + .115 * k, z - .115 * k), (x + .115 * k, z - .02 * k), (x + .03 * k, z - .05 * k), (x - .05 * k, z - .015 * k), (x - .115 * k, z - .04 * k)], y - .038, .008, "vetro_chiaro", False)
    B(c, x, y - .045, z, .018 * k, .02, .24 * k, "ottone", .004, cont=False)
    B(c, x, y - .045, z, .24 * k, .02, .018 * k, "ottone", .004, cont=False)


def _scaletta(c, x, z0, z1, y0=.70, y1=.60):
    for s in (-1, 1):
        Tu(c, [(x + s * .10, y1, z0), (x + s * .10, y0, z1)], .020, "noce", 6)
    n = int((z1 - z0) / .15)
    for i in range(n):
        t = (i + .6) / n
        Tu(c, [(x - .10, y1 + (y0 - y1) * t - .01, z0 + (z1 - z0) * t), (x + .10, y1 + (y0 - y1) * t - .01, z0 + (z1 - z0) * t)], .019, "noce_3", 5, False)


def nave(verso="verticale"):
    """La nave aperta come una casa di bambola: stiva fredda, sottocoperta color miele, coperta al sole.
    I posti, la pompa, la vela e le bandierine sono pezzi a parte."""
    c = Costruttore()
    zs, zm, zc, zf = PIANI[verso]
    k = SCALA[verso]
    fuori, dentro = profilo_nave(verso), profilo_nave(verso, True)
    # pareti di fondo, con un pannello scuro dietro alle fughe
    pannello(c, dentro[3:-3], FONDO, .015, "costola", False)
    _parete(c, verso, .10, zm - .05, FONDO - .02, .145, ["stiva_1", "stiva_2", "stiva_3"], 3)
    _parete(c, verso, zm - .05, zc - .05, FONDO - .02, .165, ["miele", "miele_2", "miele_3", "miele"], 7)
    l, r = largo(verso, zf)
    zz = zf - .05
    pannello(c, [(l - .05, zc - .05), (r + .05, zc - .05), (r + .05, zz), (l - .05, zz)], FONDO - .02, .05, "lacca")       # murata
    pannello(c, [(l - .02, zc + .15), (r + .02, zc + .15), (r + .02, zc + .24), (l - .02, zc + .24)], FONDO - .06, .02, "avorio", False)
    B(c, (l + r) / 2, FONDO - .05, zz + .02, r - l + .04, .12, .05, "noce", .015)
    n = round((r - l) / .22)
    for i in range(1, n):
        Ri(c, l + (r - l) * i / n, FONDO - .055, zc + .30, .016)
    # ordinate della stiva e riga rossa del livello massimo
    l, r = largo(verso, zs + .3)
    m = 5 if verso == "verticale" else 7
    for i in range(1, m):
        x = l + (r - l) * i / m
        B(c, x, FONDO - .07, (zs + zm) / 2 - .02, .055, .05, zm - zs, "costola", .008, cont=False)
    a, b = largo(verso, MASSIMO[verso])
    pannello(c, ret(a - .01, b + .01, MASSIMO[verso] - .014, MASSIMO[verso] + .014), FONDO - .095, .012, luminoso("lacca", .35), False)
    for i in range(0, 2 * m + 1):
        x = a + .06 + (b - a - .12) * i / (2 * m)
        pannello(c, [(x - .03, MASSIMO[verso] + .06), (x + .03, MASSIMO[verso] + .06), (x, MASSIMO[verso] + .016)], FONDO - .095, .012, luminoso("lacca", .35), False)
    # finestrelle, scalette
    for x in ((-.62, .42) if verso == "verticale" else (-1.42, .02, 1.36)):
        _finestrella(c, x, FONDO - .06, zm + .60 * k + .03, k)
    x = .98 if verso == "verticale" else 1.14
    _scaletta(c, x + .02, zs, zm - .08)
    # ponti: assi sopra, bordo avorio davanti
    for z, sp, cols in ((zs, .07, ("noce", "noce_3")), (zm, .07, ("miele", "miele_3")), (zc, .08, ("ponte_1", "ponte_2"))):
        l, r = largo(verso, z - .03)
        n = 5
        for i in range(n):
            y0, y1 = FONDO * i / n, FONDO * (i + 1) / n
            c.aggiungi(*blocco(r - l + .06, y1 - y0 - .008, sp, .006), mat(cols[i % 2]), M=T(((l + r) / 2, (y0 + y1) / 2, z - sp / 2)), contorno=False)
        if z > zs:
            B(c, (l + r) / 2, -.012, z - sp / 2, r - l + .02, .03, sp + .012, "avorio", .008)
            for i in range(1, 12):
                Ri(c, l + (r - l) * i / 12, -.026, z - sp / 2, .013)
    # riempimento sotto il pagliolo della stiva: zavorra
    l, r = largo(verso, zs - .06)
    P = [q for q in dentro if q[1] < zs - .05]
    pannello(c, [(l, zs - .06)] + P + [(r, zs - .06)], FONDO - .1, .55, "costola", False)
    # albero: scende fino alla stiva, dietro a tutto
    ax, at = ALBERO[verso]
    To(c, [(zs, .060), (zc, .056), (at - .10, .034), (at - .08, .034)], "noce_3", 8, T((ax, FONDO - .14, 0)))
    for z in (zc + .02, at - .30 * k):
        To(c, [(z, .078), (z + .05, .078)], "ottone", 8, T((ax, FONDO - .14, 0)))
    E(c, ax, FONDO - .14, at - .04, .055, .055, .055, "ottone", seg=8, an=6)
    # pennello sull'albero
    pannello(c, [(ax + .03, at - .10), (ax + .03, at - .29), (ax + .22, at - .22), (ax + .46, at - .27), (ax + .36, at - .19), (ax + .46, at - .11), (ax + .22, at - .06)], FONDO - .14, .025, "lacca")
    # scafo tagliato: fascia rossa laccata, filo avorio, ribattini
    pannello(c, fuori + list(reversed(dentro)), FONDO, FONDO, "lacca")
    Tu(c, [(x, -.004, z) for x, z in dentro], .021, "avorio", 4, False)
    n = len(fuori)
    lung = 0
    for i in range(n - 1):
        a, b = Vector(fuori[i]), Vector(fuori[i + 1])
        d = (b - a).length
        while lung < d:
            p = a + (b - a) * lung / d
            q = Vector(dentro[i]) + (Vector(dentro[i + 1]) - Vector(dentro[i])) * lung / d
            u = p * .56 + q * .44
            Ri(c, u.x, 0, u.y, .021)
            lung += .24
        lung -= d
    # chiglia
    P = [q for q in fuori if q[1] < .30]
    pannello(c, [(x, z - .065 * min(1, (.30 - z) / .2)) for x, z in P] + [(x, z + .03) for x, z in reversed(P)], FONDO * .75, FONDO * .55, "lacca_scura")
    # poppa: cassero a ricciolo e lanterna; prua: ricciolo dorato
    (px, pz), (qx, qz) = fuori[0], fuori[-1]
    B(c, px + .07, FONDO / 2, pz + .01, .26, FONDO + .06, .07, "avorio", .02)
    B(c, qx - .055, FONDO / 2, qz + .01, .24, FONDO + .06, .07, "avorio", .02)
    To(c, [(0, .055), (.03, .055), (.04, .025), (.09, .022), (.10, .070), (.12, .085), (.27, .105), (.29, .125), (.36, .05), (.36, .02), (.38, 0)],
       lambda j, i: luminoso_nome("sole") if j == 5 else "ottone", 8, T((px + .08, FONDO / 2, pz + .04)) @ Sc(k, k, k))
    P = [(.0, 0, 0), (.02, 0, .12), (-.02, 0, .24), (-.12, 0, .27), (-.17, 0, .19), (-.12, 0, .13), (-.07, 0, .17)]
    p, rr = liscia(P, [.075, .065, .055, .045, .038, .032, .028], 3)
    c.aggiungi(*tubo(p, rr, 7), mat("ottone"), M=T((qx - .02, FONDO / 2, qz + .03)) @ Sc(k, k, k))
    return c


def luminoso_nome(nome, forza=.9):
    """Registra il colore «nome_acceso» come materiale che splende e ne dà il nome (per To e foglio)."""
    n = nome + "_acceso"
    if n not in COL:
        COL[n] = COL[nome]
    if n not in _MAT:
        materiale(n, nome, emis=forza)
    return n


def vela(stato="pieno"):
    """Vela quadra col pennone; larga 2, alta 1,28. gonfia = pieno, floscia = vuoto. Il pennone sta sempre a z 1,24."""
    c = Costruttore()
    Tu(c, [(-1.06, 0, 1.24), (-.5, 0, 1.262), (.5, 0, 1.262), (1.06, 0, 1.24)], .042, "noce_3", 8)
    for s in (-1, 1):
        E(c, s * 1.07, 0, 1.24, .055, .055, .055, "ottone", seg=8, an=6)
    n, m = 12, 8
    P = []
    if stato == "pieno":
        for i in range(n + 1):
            u = i / n * 2 - 1
            riga = []
            for j in range(m + 1):
                w = j / m
                pancia = math.sin(math.pi * min(1, w * 1.02)) ** .8 * (1 - .55 * u * u)
                x = u * (.93 + .10 * math.sin(math.pi * w))
                z = 1.20 - w * (1.14 - .10 * (1 - u * u) * 1.4)
                riga.append((x, -.05 - .34 * pancia, z))
            P.append(riga)
        riga_rossa = lambda i, j: "lacca" if j in (2, 5) else "avorio"
        foglio(c, P, .03, lambda i, j: "lacca_chiara" if j in (2, 5) else "avorio_2", riga_rossa)
        for s in (-1, 1):
            Tu(c, [(s * .93, -.05, .08), (s * 1.0, .05, .0)], .016, "miele_2", 5)
    else:
        for i in range(n + 1):
            u = i / n * 2 - 1
            riga = []
            for j in range(m + 1):
                w = j / m
                stretta = 1 - .34 * math.sin(math.pi * w * .75)
                fest = .10 * w * abs(math.sin(u * math.pi * 1.5))
                x = u * .93 * stretta + .05 * w * math.sin(u * 5)
                z = 1.20 - w * (.98 - .20 * abs(u) ** 2) - fest
                y = -.05 - .075 * math.sin(u * math.pi * 3.5) * min(1, w * 2.2)
                riga.append((x, y, z))
            P.append(riga)
        foglio(c, P, .03, "avorio_2", lambda i, j: "lacca" if j in (2, 5) else "avorio")
        for s in (-1, 1):
            Tu(c, [(s * .66, -.03, .30), (s * .72, -.02, .16), (s * .66, -.02, .02)], .016, "miele_2", 5)
    for i in range(7):                                                      # legacci
        An(c, -.84 + .28 * i, 0, 1.245, .050, .014, "miele_2", 8, 5, cont=False, R0=Rz(90))
    return c


def bandierina(colore="lacca"):
    """Una bandierina sola (appesa: origine in alto al centro... la base è la punta, z = 0 in cima)."""
    c = Costruttore()
    pannello(c, [(-.095, 0), (.095, 0), (0, -.21)], .010, .02, colore)
    pannello(c, [(-.10, .012), (.10, .012), (.092, -.030), (-.092, -.030)], .006, .022, "avorio" if colore != "avorio" else "lacca", False)
    return c


FESTA = ["lacca", "formaggio", "vetro", "avorio", "rame", "giacca_2", "lacca"]


def bandierine(accese=7, larga=2.7):
    """La fila del contatore della festa: sette posti, sette bandierine. Origine al centro, all'altezza dei capi."""
    c = Costruttore()
    z = lambda x: -.20 * (1 - (2 * x / larga) ** 2)
    Tu(c, [(larga / 2 * u, 0, z(larga / 2 * u)) for u in [i / 10 for i in range(-10, 11)]], .013, "miele_2", 5)
    for i in range(7):
        x = (i - 3) * larga / 7.4
        g = math.degrees(math.atan(1.6 * x / larga / larga))
        col = FESTA[i] if i < accese else "spento"
        c.unisci(bandierina(col), T((x, -.012, z(x))) @ Ry(-g))
    for s in (-1, 1):
        E(c, s * larga / 2, 0, 0, .035, .035, .035, "ottone", seg=8, an=5)
    return c


# ---------------------------------------------------------------------------
# I buchi: un disco nero e sei bordi. Origine al centro del disco.
# ---------------------------------------------------------------------------
BORDI = ["legno", "stoffa", "metallo", "nuvola", "acqua", "formaggio"]
RAGGIO = {"piccolo": .175, "grande": .30}                                   # il nero è largo 0,35 e 0,60


def buco(misura="piccolo", bordo="legno"):
    """Buco un poco schiacciato, col bordo di quello che ha bucato. bordo = None: come sta in mano, con un filo chiaro."""
    c = Costruttore()
    R = RAGGIO[misura]
    q = .92
    n = 28
    rnd = random.Random(BORDI.index(bordo) * 7 + (3 if misura == "piccolo" else 5) if bordo else 1)
    k = R / .175 if misura == "piccolo" else R / .22
    pannello(c, ellisse(R, R * q, n), 0, .030, "nero", cont=False)
    if bordo is None:
        c.aggiungi(*toro(R + .012, .017, n, 6, 1, q), luminoso("avorio", .55), M=T((0, -.02, 0)))
    elif bordo == "legno":                                                  # assi spezzate: schegge tutto attorno
        c.aggiungi(*toro(R + .016, .026, n, 6, 1, q), mat("noce"), M=T((0, -.012, 0)))
        m = 13 if misura == "piccolo" else 17
        for i in range(m):
            a = 360 * i / m + rnd.uniform(-7, 7)
            L = rnd.uniform(.055, .105) * k
            w = .040 * k
            M = Ry(-a) @ T((R + .012, -.018, 0))
            rz = (R * q + .012) / (R + .012)
            pannello(c, [(-.022, -w), (L * .45, -w * .55), (L, rnd.uniform(-.3, .3) * w), (L * .4, w * .6), (-.022, w)], 0, .030, ("miele_3", "miele", "noce_3")[i % 3], M=Sc(1, 1, rz) @ M)
    elif bordo == "stoffa":                                                 # orlo sfilacciato e punti di cucito
        m = 26
        P = [((R + .030 + rnd.uniform(-.008, .012)) * math.cos(2 * math.pi * i / m), (R + .030 + rnd.uniform(-.008, .012)) * math.sin(2 * math.pi * i / m) * q) for i in range(m)]
        c.aggiungi(*anello(P, .040, 6, .6), mat("avorio"), M=T((0, -.014, 0)) @ Rx(90))
        for i in range(12):
            a = 2 * math.pi * (i + .5) / 12
            d = Vector((math.cos(a), 0, math.sin(a) * q))
            Tu(c, [d * (R + .012) + Vector((0, -.040, 0)), d * (R + .072) + Vector((0, -.036, 0))], .0105, "lacca", 5, False)
        for i in range(5):                                                  # fili che pendono
            a = rad(200 + 35 * i + rnd.uniform(-8, 8))
            d = Vector((math.cos(a), 0, math.sin(a) * q))
            p = d * (R + .04)
            Tu(c, [p + Vector((0, -.02, 0)), p + d * .05 + Vector((.012, -.02, -.03)), p + d * .07 + Vector((-.008, -.02, -.075))], .010, "avorio_2", 5, False)
    elif bordo == "metallo":                                                # latta aperta a petali, ribattini
        c.aggiungi(*toro(R + .036, .038, n, 6, 1, q), mat("ferro_2"), M=T((0, -.010, 0)))
        m = 9 if misura == "piccolo" else 12
        for i in range(m):
            a = 360 * i / m
            M = Sc(1, 1, q) @ Ry(-a) @ T((R + .006, -.030, 0)) @ Rz(-24)
            w = R * math.pi / m * .88
            pannello(c, [(-.012, -w), (.050 * k, -w * .75), (.082 * k, 0), (.050 * k, w * .75), (-.012, w)], 0, .016, "ferro" if i % 2 else "balena_2", M=M)
        for i in range(m):
            a = 2 * math.pi * (i + .5) / m
            E(c, (R + .056) * math.cos(a), -.045, (R + .056) * math.sin(a) * q, .016, .013, .016, "ottone", seg=6, an=4, cont=False)
    elif bordo == "nuvola":
        m = 11 if misura == "piccolo" else 14
        for i in range(m):
            a = 2 * math.pi * i / m
            r = rnd.uniform(.050, .070) * k ** .6
            E(c, (R + .038) * math.cos(a), -.012, (R + .038) * math.sin(a) * q, r, r * .7, r, "tempesta_2" if i % 3 else "balena_2", seg=8, an=6)
    elif bordo == "acqua":                                                  # mulinello: riccioli di schiuma
        c.aggiungi(*toro(R + .026, .034, n, 6, 1, q), mat("vetro_chiaro"), M=T((0, -.010, 0)))
        m = 8 if misura == "piccolo" else 11
        for i in range(m):
            a0 = 360 * i / m
            pti = []
            for t in range(6):
                a = rad(a0 + t * 10)
                r = R + .030 + .085 * k ** .5 * (t / 5) ** 1.5
                pti.append((r * math.cos(a), -.032, r * math.sin(a) * q))
            Tu(c, pti, [.026, .025, .022, .018, .014, .008], "schiuma" if i % 2 else "vetro", 6)
        for i in range(4):
            a = rad(45 + 90 * i)
            E(c, (R + .15 * k ** .5) * math.cos(a), -.03, (R + .15 * k ** .5) * math.sin(a) * q, .016, .014, .020, "schiuma", seg=6, an=5)
    elif bordo == "formaggio":                                              # morbido, con altri buchetti (gialli, non neri)
        c.aggiungi(*toro(R + .036, .046, n, 8, 1, q), mat("formaggio"), M=T((0, -.008, 0)))
        for i in range(7):
            a = rad(360 / 7 * i + 12)
            r = rnd.uniform(.014, .024) * k ** .5
            E(c, (R + .042) * math.cos(a), -.052, (R + .042) * math.sin(a) * q, r, .008, r, "crosta", seg=8, an=5, cont=False)
        E(c, -(R + .02) * .72, -.055, (R + .02) * .72 * q, .040 * k ** .5, .008, .014, "formaggio_3", R=Ry(-45), seg=8, an=5, cont=False)
    return c


# ---------------------------------------------------------------------------
# I posti di bordo: un oggetto ciascuno, pieno e vuoto. Origine alla base, davanti a -Y.
# ---------------------------------------------------------------------------
POSTI = ["formaggio", "botte", "cassa", "amaca", "cannone", "pentolone", "organetto", "cappello", "giacca", "catena", "pavimento", "vela"]
FORO = {   # dove si attacca il buco, rispetto all'origine del posto
    "formaggio": (0, -.32, .27), "botte": (0, -.33, .40), "cassa": (0, -.27, .27), "amaca": (0, -.30, .30), "cannone": (.02, -.24, .40), "pentolone": (0, -.33, .36),
    "organetto": (0, -.22, .52), "cappello": (0, -.20, .22), "giacca": (.115, -.24, .36), "catena": (0, -.25, .38), "pavimento": (0, -.26, .20), "vela": (0, -.44, .62)}


def _arancia(c, x, y, z, r=.075, col="arancia"):
    E(c, x, y, z, r, r, r, col, seg=8, an=6)
    E(c, x + .01, y - .01, z + r * .97, .016, .016, .010, "erba_2", seg=6, an=4, cont=False)


def formaggio(stato=1):
    """1 = forma intera, 2 = le manca uno spicchio, 3 = un avanzo rosicchiato. Quella intera porta tre buchi."""
    c = Costruttore()
    B(c, 0, 0, .025, .86, .60, .05, "noce", .015)                            # tagliere
    k0, k1 = {1: (0, 24), 2: (4, 24), 3: (10, 20)}[int(stato)]
    n = 24
    R, h = .40, .42
    prof = [(.0, R * .97), (.03, R), (h - .03, R), (h, R * .95)]

    def punto(k, r, z):
        a = rad(360 * k / n - 90 + 8)
        return (r * math.cos(a), r * math.sin(a) * .74, z + .05)
    v, f, mats = [], [], []
    K = list(range(k0, k1 + 1))
    chiuso = k1 - k0 == n
    if chiuso:
        K = K[:-1]
    for k in K:
        v += [punto(k, r, z) for z, r in prof] + [punto(k, 0, h), punto(k, 0, 0)]
    q = len(prof) + 2
    m = len(K)
    for i in range(m if chiuso else m - 1):
        a, b = i * q, ((i + 1) % m) * q
        for j in range(3):
            f.append([a + j, b + j, b + j + 1, a + j + 1]), mats.append("crosta" if j != 1 else "crosta")
        f.append([a + 3, b + 3, b + 4]), mats.append("formaggio")
        f.append([a, a + 5, b]), mats.append("formaggio_2")
    if not chiuso:                                                          # le due facce del taglio
        a, b = 0, (m - 1) * q
        f.append([a + 5, a + 0, a + 1, a + 2, a + 3, a + 4]), mats.append("formaggio_3")
        f.append([b + 4, b + 3, b + 2, b + 1, b + 0, b + 5]), mats.append("formaggio_3")
    base = c.aggiungi(v, [], mat("formaggio"))
    for fa, col in zip(f, mats):
        mm = mat("formaggio" if col == "crosta" else col)
        if mm not in c.mats:
            c.mats.append(mm)
        c.f.append([base + i for i in fa]), c.m.append(c.mats.index(mm)), c.bordo.append(True)
    # fascia di cera rossa e buchetti di suo, chiari
    rnd = random.Random(4)
    K2 = range(k0, k1 + (0 if chiuso else 1))
    for z in (.045, h - .035):
        P = [punto(k, R + .006, z) for k in K2]
        Tu(c, P + ([P[0]] if chiuso else []), .020, "crosta", 5, False)
    for i in range(9 if chiuso else 6):                                     # occhielli sopra
        a, r = rnd.uniform(k0 + 2, k1 - 2), rnd.uniform(.12, .30)
        x, y, z = punto(a, r, h)
        E(c, x, y, z, .034, .026, .008, "formaggio_2", seg=8, an=4, cont=False)
    for i, (k, z, r) in enumerate(((21.6, .13, .034), (22.6, .34, .026), (.2, .30, .030), (1.6, .12, .024), (2.9, .33, .034), (20.0, .31, .030), (.0, .11, .020), (4.2, .17, .030))):
        k = k % 24
        if (chiuso or k0 + .4 < k < k1 - .4) and not (stato == 3):
            a = 360 * k / n - 90 + 8
            x, y, zz = punto(k, R + .001, z)
            g = math.degrees(math.atan2(math.cos(rad(a)) * .74, -math.sin(rad(a))))
            E(c, x, y, zz, r, .007, r * .9, "formaggio_2", R=Rz(g), seg=9, an=5, cont=False)
    if not chiuso:                                                          # e sulle facce del taglio
        for k in (k0, k1):
            p0, p1 = Vector(punto(k, 0, 0)), Vector(punto(k, R, 0))
            d = p1 - p0
            g = math.degrees(math.atan2(d.y, d.x))
            for t, z, r in ((.30, .30, .036), (.62, .16, .042), (.80, .33, .026), (.25, .12, .026)):
                p = p0 + d * t
                E(c, p.x, p.y, .05 + z, r, .006, r * .9, "formaggio_2", R=Rz(g), seg=9, an=5, cont=False)
    if stato == 3:                                                          # briciole
        for i in range(7):
            E(c, rnd.uniform(-.38, .38), rnd.uniform(-.26, -.10), .062, .026, .022, .020, "formaggio_3", seg=6, an=4, cont=False)
    elif stato == 2:
        E(c, .16, -.24, .068, .032, .026, .022, "formaggio_3", seg=6, an=4, cont=False)
        E(c, .25, -.20, .064, .022, .020, .018, "formaggio_3", seg=6, an=4, cont=False)
    return c


def botte(stato="pieno"):
    """Botte cerchiata. Piena: schiuma fino all'orlo. Vuota: doghe allentate e cerchi scesi."""
    c = Costruttore()
    n = 14
    B(c, -.17, -.02, .035, .10, .46, .07, "noce", .015)
    B(c, .17, -.02, .035, .10, .46, .07, "noce", .015)
    r = lambda z: .245 + .075 * math.sin(math.pi * z)
    if stato == "pieno":
        prof = [(.06 + .68 * t, r(t)) for t in (0, .18, .36, .5, .64, .82, 1)] + [(.74, .215), (.70, .205)]
        To(c, prof, lambda j, i: ("lacca", "lacca_chiara")[i % 2] if j < 6 else "noce", n)
        for t in (.10, .32, .68, .90):
            To(c, [(.06 + .68 * t - .022, r(t) + .010), (.06 + .68 * t - .022, r(t) + .020), (.06 + .68 * t + .022, r(t) + .020), (.06 + .68 * t + .022, r(t) + .010)], "ottone", n)
        rnd = random.Random(2)                                              # schiuma che trabocca
        E(c, 0, 0, .735, .20, .20, .055, "avorio", seg=10, an=6)
        for i in range(8):
            a = rad(45 * i + 15)
            q = rnd.uniform(.060, .085)
            E(c, .17 * math.cos(a), .17 * math.sin(a), .765, q, q, q * .85, "avorio", seg=8, an=6)
        E(c, .03, 0, .815, .10, .09, .07, "avorio", seg=8, an=6)
        E(c, -.19, -.17, .69, .040, .040, .075, "avorio", seg=8, an=6)
    else:
        for i in range(n):                                                  # doghe una per una, aperte in alto
            a = 360 * i / n - 90
            ap = (3, 11, 5, 14, 4, 9, 6, 12, 4, 8, 13, 5, 10, 6)[i]
            zt = (.70, .66, .73, .64, .71, .67, .72, .65, .70, .73, .66, .71, .68, .72)[i]
            w = 2 * math.pi * .26 / n * .46
            P = []
            for t in (0, .2, .4, .6, .8, 1):
                q = .225 + .055 * math.sin(math.pi * t) + math.tan(rad(ap)) * max(0, t - .25) * .55
                P.append([(q, -w * (1 + .3 * math.sin(math.pi * t)), .06 + (zt - .06) * t), (q, w * (1 + .3 * math.sin(math.pi * t)), .06 + (zt - .06) * t)])
            foglio(c, P, .028, "noce_2", ("lacca_scura", "lacca")[i % 2], M=Rz(a))
        To(c, [(.06, .20), (.09, .20)], "noce_2", n)
        for z, g, q in ((.13, 0, .262), (.20, 9, .300)):                      # cerchi scivolati giù
            To(c, [(-.020, q), (-.020, q + .016), (.020, q + .016), (.020, q)], "ottone_scuro", n, T((0, 0, z)) @ Ry(g))
        c.aggiungi(*toro(.17, .016, 14, 5), mat("ottone_scuro"), M=T((.30, -.18, .035)) @ Rx(-72) @ Ry(20))
        E(c, .02, -.28, .035, .035, .030, .020, "avorio", seg=7, an=4, cont=False)
    return c


def cassa(stato="pieno"):
    """Cassa del carico. Piena: agrumi e stoffe fino in cima. Vuota: coperchio di traverso e un po' di paglia."""
    c = Costruttore()
    L, P, H = .66, .46, .46
    B(c, 0, 0, .035, L - .03, P - .03, .05, "noce_2", .01)
    for z in (.10, .235, .37):
        for y, rz in ((-P / 2 + .02, 0), (P / 2 - .02, 0)):
            B(c, 0, y, z, L - .04, .030, .118, "miele" if z != .235 else "miele_3", .008, cont=(z == .10))
        for s in (-1, 1):
            B(c, s * (L / 2 - .02), 0, z, .030, P - .05, .118, "miele_2", .008, cont=False)
    B(c, 0, -P / 2 + .02, .235, L - .04, .028, .39, "miele_2", .008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(c, sx * (L / 2 - .03), sy * (P / 2 - .02), .235, .085, .065, .47, "noce", .012)
    for s in (-1, 1):
        for z in (.05, .42):
            B(c, s * 0, -P / 2 - .008, z, L - .06, .030, .055, "noce", .010)
        for z in (.09, .38):
            E(c, s * (L / 2 - .03), -P / 2 - .016, z, .016, .010, .016, "ottone", seg=6, an=4, cont=False)
    # marchio dipinto: un'àncora
    y = -P / 2 - .003
    An(c, 0, y, .335, .026, .010, "giacca", 10, 5, cont=False)
    B(c, 0, y, .235, .022, .012, .17, "giacca", .004, cont=False)
    B(c, 0, y, .285, .11, .012, .020, "giacca", .004, cont=False)
    Tu(c, [(-.085, y, .205), (-.05, y, .160), (0, y, .145), (.05, y, .160), (.085, y, .205)], .012, "giacca", 5, False)
    if stato == "pieno":
        B(c, 0, .02, .42, L - .12, P - .12, .06, "lacca", .02, cont=False)
        for x, yy, z, col in ((-.20, -.06, .50, "arancia"), (-.06, -.09, .51, "formaggio"), (.08, -.06, .50, "arancia"), (-.13, .06, .55, "arancia"), (.0, .05, .59, "formaggio"), (.12, .08, .54, "arancia"), (-.03, -.02, .63, "arancia")):
            _arancia(c, x, yy, z, .078, col)
        stoffa(c, [(.17, -.12, .47), (.24, -.10, .56), (.27, -.16, .52), (.27, -.26, .40), (.26, -.27, .30)], [.05, .07, .065, .055, .045], ["vetro", "avorio"], .55, 8, 3, 3)
        To(c, [(0, .040), (.13, .044), (.17, .018), (.23, .018), (.24, .024), (.26, .020)], lambda j, i: "vetro_chiaro" if j < 3 else "avorio", 8, T((.22, .08, .46)) @ Ry(16))
    else:
        rnd = random.Random(8)
        for i in range(9):
            x, a = rnd.uniform(-.25, .25), rnd.uniform(-40, 40)
            y0 = rnd.uniform(-.18, .1)
            Tu(c, [(x, y0, .38), (x + .05 * math.sin(rad(a)), y0 - .01, .47), (x + .14 * math.sin(rad(a)), y0 - .04, .52)], .010, "formaggio_3" if i % 2 else "formaggio_2", 4, False)
        M = T((.30, .05, .30)) @ Ry(-24)                                     # coperchio appoggiato di traverso
        for i in range(4):
            B(c, .10, (i - 1.5) * .115, .13, .045, .105, .56, "miele" if i % 2 else "miele_3", .008, M=M)
        B(c, .13, 0, .30, .030, .44, .06, "noce", .008, M=M)
        B(c, .13, 0, -.04, .030, .44, .06, "noce", .008, M=M)
    return c


def amaca(stato="pieno"):
    """Amaca a righe fra due pali, larga 1,1. Il marinaio che dorme ci si appoggia dentro (z .34). Vuota: strappata a metà."""
    c = Costruttore()
    for s in (-1, 1):
        To(c, [(0, .060), (.03, .060), (.04, .032), (.74, .030), (.76, .046), (.80, .046), (.82, .02)], "noce", 8, T((s * .53, .05, 0)))
        An(c, s * .50, .02, .66, .030, .012, "ottone", 10, 5, cont=False)
    n, m = 16, 6

    def z(u):
        return .24 + .34 * abs(u) ** 1.9
    righe = lambda i, j: ("lacca", "avorio")[i // 2 % 2]
    def lembo(us, piega=0.0):
        P = []
        for u in us:
            riga = []
            for j in range(m + 1):
                w = j / m * 2 - 1
                largo_ = .25 * (1 - .45 * abs(u) ** 3)
                riga.append((u * .42, w * largo_, z(u) + .13 * w * w * (1 - .6 * abs(u))))
            P.append(riga)
        return P
    if stato == "pieno":
        us = [i / n * 2 - 1 for i in range(n + 1)]
        foglio(c, lembo(us), .026, righe, righe)
        capi = [(-1, .58), (1, .58)]
        for s in (-1, 1):
            for w in (-.12, 0, .12):
                Tu(c, [(s * .42, w, z(1) + .02), (s * .505, .02, .66)], .012, "miele_2", 5, False)
            Tu(c, [(s * .42, -.145, z(1) + .05), (s * .42, .145, z(1) + .05)], .022, "noce_3", 6)
        for i in range(9):                                                  # frangia dell'orlo davanti
            u = i / 4.5 * .9 - .9
            zz = z(u) + .13 * (1 - .6 * abs(u))
            Tu(c, [(u * .42, -.25 * (1 - .45 * abs(u) ** 3) - .01, zz - .03), (u * .42, -.27, zz - .10)], .012, "miele_2", 5, False)
    else:
        rnd = random.Random(6)
        for s in (-1, 1):                                                   # due metà che penzolano dai pali
            P = []
            L = .52 if s < 0 else .44
            for i in range(9):
                t = i / 8
                x = s * (.42 - .10 * math.sin(t * 2.2) - .05 * t)
                riga = []
                for j in range(m + 1):
                    w = j / m * 2 - 1
                    strappo = (rnd.uniform(-.05, .05) if i == 8 else 0)
                    riga.append((x + .05 * w * t * s + s * -.10 * t * (1 + .6 * w), -.03 + w * .12 * (1 - .2 * t) - .02 * math.sin(6 * w + i), .60 - L * t + strappo + .02 * math.cos(5 * w)))
                P.append(riga)
            # la stoffa pende girata verso chi guarda: la larghezza diventa x
            Q = [[(p[0] + (p[1] + .03) * 1.05 * -s, -.06 - .03 * math.sin(j * 1.9 + i * .4), p[2]) for j, p in enumerate(r)] for i, r in enumerate(P)]
            if s > 0:
                Q = [list(reversed(r)) for r in Q]
            Q = [list(reversed(r)) for r in Q]
            foglio(c, Q, .024, "avorio_2", lambda i, j: ("lacca", "avorio")[i // 2 % 2])
            for w in (-.10, .10):
                Tu(c, [(s * .42 + w * .9, -.06, .60), (s * .505, .02, .66)], .012, "miele_2", 5, False)
        for x, zz in ((-.10, .16), (.16, .26), (.02, .05)):
            Tu(c, [(x, -.10, zz), (x + .03, -.10, zz - .05), (x, -.10, zz - .10)], .009, "miele_2", 4, False)
        E(c, 0, -.04, .035, .16, .10, .035, "avorio", seg=10, an=6)          # il cuscino caduto
        E(c, .10, -.10, .035, .05, .05, .03, "lacca", seg=8, an=5, cont=False)
    return c


def cannone(stato="pieno"):
    """Cannone d'ottone tozzo sull'affusto rosso, puntato a sinistra. Vuoto: la canna si è seduta, sbuffa fumo."""
    c = Costruttore()
    for y in (-.17, .17):
        pannello(c, [(-.24, .10), (.30, .10), (.30, .20), (.18, .20), (.18, .28), (.02, .28), (.02, .36), (-.17, .36), (-.24, .26)], y + .025, .05, "lacca")
    B(c, .03, 0, .12, .50, .30, .05, "lacca_scura", .01)
    for x, r in ((-.15, .115), (.20, .095)):
        for y in (-.235, .235):
            To(c, [(-.028, r), (.028, r)], "noce", 12, T((x, y, r)) @ Rx(90))
            To(c, [(-.036, r * .72), (.036, r * .72)], "noce_3", 12, T((x, y, r)) @ Rx(90), cont=False)
            To(c, [(-.050, .030), (.050, .030)], "ottone", 8, T((x, y, r)) @ Rx(90), cont=False)
    su = stato == "pieno"
    M = T((-.04, 0, .40 if su else .37)) @ Ry(-74 if su else -112)              # la bocca è verso +z del tornio
    prof = [(-.34, 0), (-.33, .035), (-.30, .045), (-.275, .025), (-.255, .12), (-.22, .175), (-.17, .185), (.02, .165), (.20, .140), (.27, .138), (.29, .178), (.345, .185), (.36, .165), (.36, .115), (.25, .105)]
    To(c, prof, lambda j, i: "ottone" if j < 13 else "rame_scuro", 14, M)
    for z, r in ((-.14, .192), (.04, .175)):
        To(c, [(z - .02, r - .02), (z - .02, r), (z + .02, r), (z + .02, r - .02)], "rame_2", 14, M)
    if su:
        Tu(c, [(.17, -.02, .585), (.19, -.03, .64), (.165, -.03, .69)], .011, "avorio", 5)
        E(c, .165, -.03, .70, .026, .026, .034, luminoso_nome("arancia"), seg=7, an=5)
        for x, y, z in ((.47, -.10, .075), (.62, -.10, .075), (.545, .03, .075), (.545, -.06, .195)):
            E(c, x - .06, y, z, .075, .075, .075, "ferro", seg=9, an=7)
            E(c, x - .085, y - .055, z + .03, .018, .010, .014, "balena_2", seg=6, an=4, cont=False)
    else:
        for x, y, z, r in ((-.50, -.06, .24, .055), (-.56, -.06, .33, .045), (-.52, -.05, .41, .034)):
            E(c, x, y, z, r, r * .8, r, "avorio_2", seg=8, an=6)
        E(c, .44, -.10, .075, .075, .075, .075, "ferro", seg=9, an=7)
    return c


def pentolone(stato="pieno"):
    """Pentolone di rame sul fornelletto. Pieno: minestra con le carote e il mestolo. Vuoto: ammaccato, storto, cucchiaio fuori."""
    c = Costruttore()
    B(c, 0, 0, .045, .54, .42, .09, "ferro", .02)
    for i in range(5):
        a = rad(72 * i + 20)
        E(c, .15 * math.cos(a), .12 * math.sin(a) - .04, .105, .055, .05, .035, luminoso_nome("arancia") if stato == "pieno" else "ferro_2", seg=7, an=5, cont=False)
    for a in (210, 330, 90):
        Tu(c, [(.18 * math.cos(rad(a)), .16 * math.sin(rad(a)), .08), (.20 * math.cos(rad(a)), .18 * math.sin(rad(a)), .20)], .026, "ferro", 6)
    M = T((0, 0, .14)) if stato == "pieno" else T((.02, 0, .13)) @ Ry(13)
    prof = [(0, .14), (.03, .22), (.10, .295), (.20, .325), (.30, .31), (.40, .27), (.42, .30), (.455, .305), (.46, .285), (.43, .255), (.36, .26)]
    if stato != "pieno":
        prof = [(0, .14), (.03, .21), (.10, .28), (.18, .30), (.27, .275), (.36, .27), (.38, .30), (.41, .305), (.415, .285), (.385, .255), (.10, .20), (.09, 0)]
    To(c, prof, lambda j, i: ("rame", "rame_2")[j == 6 or j == 7] if j < 8 else "rame_scuro", 14, M)
    z = .36 if stato == "pieno" else .32
    for s in (-1, 1):
        c.aggiungi(*toro(.060, .020, 12, 6), mat("ottone"), M=M @ T((s * .325, 0, z)) @ Sc(1, 1, 1))
    if stato == "pieno":
        To(c, [(.40, .262), (.425, .255), (.43, 0)], "arancia", 12, M, cont=False)
        for x, y, g in ((-.10, -.10, 30), (.13, -.06, -50), (.02, .10, 10)):
            To(c, [(-.02, .040), (.02, .040)], "formaggio", 8, M @ T((x, y, .435)) @ Rz(g) @ Rx(20), cont=False)
        E(c, -.02, -.02, .43, .040, .035, .025, "erba", seg=7, an=5, cont=False, M=M)
        Tu(c, [(.06, .02, .42), (.15, .03, .60), (.21, .03, .72)], .018, "miele", 6, M=M)
        for x, zz, r in ((-.14, .56, .055), (-.10, .65, .045), (-.16, .725, .032)):
            E(c, x, 0, zz + .02, r, r * .8, r, "avorio", seg=8, an=6, M=M)
    else:
        for x, z_ in ((-.12, .20), (.10, .24)):                               # ammaccature
            E(c, x, -.265 + abs(x) * .1, z_, .045, .02, .035, "rame_scuro", seg=8, an=5, cont=False, M=M)
        Tu(c, [(.36, -.22, .02), (.47, -.16, .20), (.50, -.08, .36)], .017, "miele", 6)
        E(c, .345, -.235, .03, .050, .030, .040, "miele", seg=8, an=5)
        for x, y in ((-.36, -.15), (-.42, -.02)):
            E(c, x, y, .02, .030, .026, .014, "arancia", seg=7, an=4, cont=False)
    return c


def organetto(stato="pieno"):
    """Organetto rosso e verde acqua su uno sgabello. Pieno: mantice aperto a ventaglio. Vuoto: seduto e sgonfio."""
    c = Costruttore()
    To(c, [(.20, .22), (.21, .235), (.245, .235), (.255, .22)], "miele", 12)
    for a in (45, 135, 225, 315):
        Tu(c, [(.21 * math.cos(rad(a)), .19 * math.sin(rad(a)), 0), (.13 * math.cos(rad(a)), .12 * math.sin(rad(a)), .21)], .024, "noce", 6)
    es = [(rad(60 * i + 30)) for i in range(6)]

    def lato(M):
        """Una testata esagonale con bottoni e maniglia, faccia verso +x locale."""
        poli = [(.185 * math.cos(a), .185 * math.sin(a)) for a in es]
        pannello(c, poli, .035, .07, "lacca", M=M @ Rz(90))
        pannello(c, [(x * .74, z * .74) for x, z in poli], -.034, .012, "vetro_chiaro", False, M=M @ Rz(90))
        for q in ((-.05, .05), (.0, .07), (.05, .05), (-.05, -.04), (.0, -.02), (.05, -.04)):
            E(c, .050, q[0], q[1], .012, .015, .015, "avorio", seg=6, an=4, cont=False, M=M)
    su = stato == "pieno"
    ang = 24 if su else 9
    n = 11 if su else 7
    a_l = .60 if su else .42                                                # raggio del ventaglio
    zc = .47 - a_l if su else .345
    if su:
        P, r = [], []
        for i in range(2 * n + 1):
            g = -ang + 2 * ang * i / (2 * n)
            P.append((a_l * math.sin(rad(g)) * 1.0, 0, zc + a_l * math.cos(rad(g))))
            r.append(.165 if i % 2 else .125)
        # pieghe: solchi avorio, creste verde acqua
        v, f = tubo(P, r, 6)
        base = c.aggiungi(v, [], mat("vetro"))
        for i, fa in enumerate(f):
            m = mat(("vetro_chiaro", "avorio")[(i // 6) % 2] if i < 12 * n else "vetro")
            if m not in c.mats:
                c.mats.append(m)
            c.f.append([base + k for k in fa]), c.m.append(c.mats.index(m)), c.bordo.append(True)
        for s in (-1, 1):
            g = s * (ang + 3)
            lato(T((a_l * math.sin(rad(g)), 0, zc + a_l * math.cos(rad(g)))) @ Ry(g) @ (I4 if s > 0 else Rz(180)))
    else:
        for i in range(2 * n + 1):                                          # pieghe accasciate
            t = i / (2 * n) * 2 - 1
            r = (.165 if i % 2 else .13) * (1 - .30 * (1 - t * t))
            k = .50 + .26 * t * t
            poli = [(r * math.cos(a), r * k * math.sin(a)) for a in es]
            pannello(c, poli, .012, .024, ("avorio_2", "vetro_chiaro")[i % 2], M=T((t * .165, 0, .252 + r * k)) @ Ry(t * 26) @ Rz(90))
        for s in (-1, 1):
            lato(T((s * (.235 if s > 0 else .245), 0, .385 if s > 0 else .365)) @ Ry(s * (30 if s > 0 else 44)) @ (I4 if s > 0 else Rz(180)))
        Tu(c, [(.03, -.17, .33), (.06, -.26, .22), (.02, -.25, .10)], .020, "vetro_chiaro", 5)   # linguetta di mantice fuori posto
    return c


def _feluca(c, k=1.0, molle=False, M=I4):
    """Feluca del capitano: bicorno blu orlato d'avorio con la coccarda; molle = le punte cadono."""
    if molle:
        sopra = [(-.30, -.10), (-.33, .02), (-.24, .10), (-.13, .13), (0, .12), (.10, .15), (.22, .10), (.33, .00), (.31, -.12)]
        sotto = [(.24, -.02), (.14, .02), (0, .01), (-.14, .02), (-.23, -.01)]
    else:
        sopra = [(-.34, .05), (-.30, .10), (-.20, .13), (-.12, .21), (0, .255), (.12, .21), (.20, .13), (.30, .10), (.34, .05)]
        sotto = [(.24, .0), (.12, -.025), (0, -.03), (-.12, -.025), (-.24, .0)]
    S = M @ Sc(k, k, k)
    pannello(c, sopra + sotto, .075, .15, "giacca", M=S)
    for y in (-.080,):
        P = [(x * .985, y, z * .985) for x, z in sopra]
        Tu(c, P, .020, "avorio", 6, M=S)
    E(c, 0, -.085, .10 if not molle else .07, .048, .020, .048, "lacca", seg=10, an=6, M=S)
    E(c, 0, -.102, .10 if not molle else .07, .022, .012, .022, "ottone", seg=8, an=5, cont=False, M=S)
    if molle:
        stoffa(c, [S @ Vector(p) for p in ((.06, -.07, .10), (.17, -.10, .15), (.25, -.11, .06), (.27, -.12, -.08))], [.018 * k, .034 * k, .030 * k, .010 * k], ["lacca"], .5, 6, 3)
    else:
        stoffa(c, [S @ Vector(p) for p in ((.05, -.05, .16), (.10, -.06, .28), (.20, -.06, .35), (.30, -.06, .33))], [.018 * k, .040 * k, .036 * k, .012 * k], ["lacca"], .5, 6, 3)


def cappello(stato="pieno"):
    """Il cappello appeso al gancio. Pieno: ne spuntano carte e piani arrotolati. Vuoto: floscio, la piuma giù."""
    c = Costruttore()
    pannello(c, arrotondato_(.17, .13, .045, 0, .66), .10, .05, "noce_3")
    Tu(c, [(0, .06, .655), (0, -.03, .635), (0, -.04, .675)], .018, "ottone", 6)
    zf = .40 if stato == "pieno" else .47
    Tu(c, [(-.10, .0, zf), (-.015, -.02, .650), (.015, -.02, .650), (.10, .0, zf)], .011, "avorio_2", 5, False)
    if stato == "pieno":
        for x, g, L, col in ((-.15, -30, .27, "pergamena"), (-.055, -10, .31, "avorio"), (.07, 14, .27, "pergamena")):
            To(c, [(0, .040), (L, .040)], col, 9, T((x, .01, .24)) @ Ry(g))
            To(c, [(L * .60, .044), (L * .74, .044)], "lacca" if col == "avorio" else "vetro", 9, T((x, .01, .24)) @ Ry(g), cont=False)
        _feluca(c, 1.0, M=T((0, -.05, .16)))
        E(c, 0, -.04, .135, .20, .07, .035, "giacca_scura", seg=10, an=6)
    else:
        _feluca(c, 1.0, True, M=T((0, -.05, .34)))
        E(c, .02, -.04, .33, .17, .06, .03, "giacca_scura", seg=10, an=6)
    return c


def arrotondato_(w, h, r, x, z):
    return [(px + x, pz + z) for px, pz in arrotondato(w, h, r, 4)]


def giacca(stato="pieno"):
    """La giacca del capitano sul servo muto, col tascone. Pieno: gonfio di monete. Vuoto: floscio, fodera di fuori."""
    c = Costruttore()
    To(c, [(0, .17), (.03, .17), (.045, .05), (.10, .028), (.80, .026), (.82, .05), (.86, .05), (.885, .02)], "noce", 10, T((0, .04, 0)))
    Tu(c, [(-.17, .03, .73), (0, .03, .78), (.17, .03, .73)], .030, "noce", 6)
    # busto della giacca, un poco schiacciato
    prof = [(.14, .275), (.17, .280), (.30, .245), (.45, .215), (.60, .225), (.70, .215), (.755, .12), (.77, .08)]
    To(c, prof, "giacca", 14, Sc(1, .68, 1))
    H = ("sfera", 0, 0, .45, .25, .165, .42)
    pannello(c, [(-.035, .17), (.035, .17), (.055, .70), (.0, .60), (-.055, .70)], -.115, .06, "avorio", False)
    for s in (-1, 1):                                                       # risvolti, maniche, spalline
        pannello(c, [(s * .02, .57), (s * .06, .755), (s * .145, .72), (s * .10, .60)], -.125, .045, "lacca", cont=True)
        stoffa(c, [(s * .19, .0, .70), (s * .275, -.01, .60), (s * .305, -.02, .44), (s * .30, -.03, .30)], [.070, .075, .066, .062], ["giacca_2"], .9, 8, 3)
        To(c, [(0, .068), (.055, .074)], "avorio", 8, T((s * .30, -.03, .265)))
        E(c, s * .215, -.01, .725, .080, .075, .030, "ottone", seg=9, an=5)
        for i in range(3):
            E(c, s * .055, -.185 + .012 * (i == 2), .28 + .12 * i, .019, .013, .019, "ottone", seg=7, an=5, cont=False)
    # tascone
    if stato == "pieno":
        E(c, .115, -.165, .33, .135, .085, .125, "giacca_2", seg=12, an=8)
        P = [(.115 + .118 * math.cos(rad(a)), -.165 - .070 * abs(math.sin(rad(a))), .415) for a in range(180, 361, 30)]
        Tu(c, P, .020, "avorio", 6)
        rnd = random.Random(3)
        for i, (x, y, z, g) in enumerate(((.04, -.20, .445, 20), (.10, -.215, .46, -12), (.165, -.20, .45, 25), (.08, -.16, .50, -30), (.145, -.16, .505, 14))):
            To(c, [(-.012, .050), (.012, .050)], luminoso_nome("oro", .25) if i % 2 else "oro", 10, T((x, y, z)) @ Rz(g) @ Rx(74))
    else:
        pannello(c, [(.015, .42), (.215, .42), (.205, .26), (.165, .225), (.065, .225), (.025, .26)], -.165, .025, "giacca_2")
        Tu(c, [(.01, -.195, .42), (.115, -.215, .395), (.22, -.195, .42)], .017, "avorio", 6)
        pannello(c, [(.045, .40), (.185, .40), (.20, .30), (.165, .22), (.13, .255), (.095, .20), (.06, .25), (.035, .30)], -.198, .022, "avorio_2")   # fodera
        Tu(c, [(.10, -.225, .33), (.12, -.226, .29), (.105, -.226, .26)], .008, "lacca", 4, False)
    return c


def catena(stato="pieno"):
    """Argano con la catena dell'àncora. Pieno: catena avvolta stretta. Vuoto: srotolata a terra, l'àncora caduta."""
    c = Costruttore()
    for s in (-1, 1):
        pannello(c, [(-.17, 0), (.17, 0), (.10, .46), (-.10, .46)], .025, .05, "lacca", M=T((s * .27, 0, 0)) @ Rz(90))
        B(c, s * .27, 0, .02, .09, .44, .04, "noce", .01)
        To(c, [(-.045, .055), (.045, .055)], "ottone", 10, T((s * .27, 0, .38)) @ Ry(90))
    To(c, [(-.25, .055), (.25, .055)], "noce", 10, T((0, 0, .38)) @ Ry(90))
    # manovella
    Tu(c, [(.30, 0, .38), (.355, 0, .38), (.355, -.05, .53)], .020, "ferro", 6)
    Tu(c, [(.355, -.05, .53), (.45, -.05, .53)], .026, "miele", 7)

    def ancora(M, k=1.0):
        S = M @ Sc(k, k, k)
        An(c, 0, 0, .40, .040, .014, "ferro", 12, 6, M=S)
        Tu(c, [(0, 0, .36), (0, 0, .02)], .026, "ferro_2", 7, M=S)
        Tu(c, [(-.10, 0, .30), (.10, 0, .30)], .020, "ferro_2", 6, M=S)
        Tu(c, [(-.17, 0, .16), (-.15, 0, .06), (-.08, 0, .0), (0, 0, -.02), (.08, 0, .0), (.15, 0, .06), (.17, 0, .16)], [.016, .026, .030, .032, .030, .026, .016], "ferro_2", 7, M=S)
        for s in (-1, 1):
            pannello(c, [(s * .11, .12), (s * .22, .12), (s * .175, .215)], .014, .028, "ferro_2", M=S)

    def anelli(pti, r=.040):
        """Maglie alternate di fronte e di taglio lungo una linea di punti."""
        for i, (a, b) in enumerate(zip(pti[:-1], pti[1:])):
            a, b = Vector(a), Vector(b)
            d = b - a
            g = math.degrees(math.atan2(d.z, d.x))
            c.aggiungi(*toro(r * .72, r * .30, 8, 4, 1.45, 1), mat("ferro_2" if i % 2 else "ferro"), M=T((a + b) / 2) @ Ry(-g) @ Rx(0 if i % 2 else 68))
    if stato == "pieno":
        for j, z in enumerate((-.165, -.055, .055, .165)):                     # giri di catena sul tamburo
            To(c, [(-.045, .115), (-.030, .150), (.030, .150), (.045, .115)], "ferro_2" if j % 2 else "ferro", 12, T((z, 0, .38)) @ Ry(90))
            for i in range(5):
                a = rad(150 + 36 * i)
                E(c, z, .152 * math.cos(a) * .98 - .0, .38 + .152 * math.sin(a) * .98, .034, .020, .020, "balena_2" if j % 2 else "ferro_2", seg=7, an=5, cont=False)
        ancora(T((-.33, -.13, .06)) @ Ry(-5), .90)
        anelli([(-.165, -.16, .36), (-.21, -.19, .41), (-.28, -.19, .455), (-.355, -.16, .455)], .040)
    else:
        P = [(.02, -.10, .33), (.03, -.13, .26), (.02, -.15, .19), (.05, -.17, .12), (.00, -.20, .055), (-.08, -.22, .045), (-.16, -.19, .05), (-.17, -.20, .13), (-.10, -.18, .23)]
        anelli(P, .042)
        anelli([(.02, -.25, .04), (.10, -.27, .045), (.18, -.25, .04), (.24, -.20, .045), (.17, -.16, .08), (.09, -.15, .07)], .042)
        ancora(T((-.46, -.15, .20)) @ Ry(78), .95)
        To(c, [(-.09, .085), (.0, .082), (.09, .085)], "noce_3", 10, T((0, 0, .38)) @ Ry(90))
    return c


def pavimento(stato="pieno"):
    """Boccaporto del pavimento della stiva, inclinato verso chi guarda perché il buco si veda. Vuoto: assi fradice e pozza."""
    c = Costruttore()
    M = T((0, 0, .04)) @ T((0, -.17, 0)) @ Rx(40)
    B(c, 0, .23, -.02, .78, .54, .05, "noce_2", .012, M=M)
    n = 5
    for i in range(n):
        x = (i - 2) * .138
        if stato == "pieno":
            B(c, x, .23, .025, .130, .42, .035, ("miele", "miele_3")[i % 2], .008, M=M, cont=False)
        else:
            g = (-5, 3, -2, 6, -4)[i]
            L = (.40, .30, .41, .26, .38)[i]
            B(c, x, .23 - (.42 - L) / 2 + .01 * (i % 2), .022, .118, L, .030, ("costola", "stiva_2")[i % 2], .008, R=Rz(g), M=M)
    for y in (.0, .46):
        B(c, 0, y, .035, .80, .065, .07, "noce", .015, M=M)
    for s in (-1, 1):
        B(c, s * .375, .23, .035, .065, .50, .07, "noce", .015, M=M)
        for y in (.0, .46):
            E(c, s * .375, y, .074, .022, .022, .010, "ottone", seg=7, an=4, cont=False, M=M)
        pannello(c, [(-.20, 0), (.20, 0), (.20, .29), (-.16, .0)], .02, .04, "noce_2", M=T((s * .33, .0, .0)) @ Rz(90))
    if stato == "pieno":
        An(c, 0, 0, 0, .050, .014, "ottone", 12, 6, M=M @ T((0, .37, .055)) @ Rx(-90))
    else:
        for x, y, r in ((-.30, -.27, .10), (.05, -.30, .16), (.30, -.26, .08)):
            D(c, x, y, .004, r, .014, "vetro_chiaro", 12, cont=False)
        stoffa(c, [M @ Vector(p) for p in ((.12, .40, .06), (.17, .28, .07), (.11, .14, .07), (.17, .02, .09), (.14, -.05, .05))], [.02, .034, .030, .032, .012], ["erba_2"], .35, 6, 3)
    return c


def posto(nome, stato="pieno"):
    """Un posto di bordo per nome. Il formaggio ha tre stati (1, 2, 3); pieno e vuoto valgono 1 e 3."""
    if nome == "formaggio":
        return formaggio({"pieno": 1, "vuoto": 3}.get(stato, stato))
    return {"botte": botte, "cassa": cassa, "amaca": amaca, "cannone": cannone, "pentolone": pentolone, "organetto": organetto, "cappello": cappello,
            "giacca": giacca, "catena": catena, "pavimento": pavimento, "vela": vela}[nome](stato)


def pompa(fase=1):
    """Pompa a leva. La mano del marinaio sta in LEVA[fase], alla sinistra. fase 1 = leva su, 2 = leva giù."""
    c = Costruttore()
    To(c, [(0, .17), (.04, .17), (.05, .12), (.10, .10), (.32, .10), (.34, .125), (.40, .125), (.42, .06), (.44, .06)], lambda j, i: "ottone" if j in (0, 1, 5, 6) else "lacca", 12)
    To(c, [(.15, .112), (.20, .112)], "avorio", 12)
    Tu(c, [(.08, -.02, .27), (.20, -.03, .28), (.245, -.03, .24), (.245, -.03, .17)], [.045, .045, .045, .050], "ottone", 8)
    B(c, .03, 0, .46, .06, .07, .16, "lacca_scura", .012)
    p = Vector((.03, -.05, .51))
    E(c, *p, .030, .030, .030, "ottone", seg=8, an=5)
    h = Vector(LEVA[fase])
    d = (h - p).normalized()
    Tu(c, [p - d * .14, p, h], .024, "ferro_2", 7)
    Tu(c, [h - d * .055, h + d * .055], .032, "miele", 7)
    a = p - d * .10
    Tu(c, [(a.x, -.02, a.z), (.0, 0, .40)], .016, "ferro", 6)
    return c


LEVA = {1: (-.40, -.05, .60), 2: (-.40, -.05, .36)}


# ---------------------------------------------------------------------------
# L'equipaggio
# ---------------------------------------------------------------------------
def capitana(posa="comanda"):
    """Capitana tonda, giacca blu e tascone. comanda (indica la rotta) | stupita | monete (le conta contenta)."""
    c = Costruttore()
    for s in (-1, 1):
        Tu(c, [(s * .085, 0, .05), (s * .085, 0, .17)], .058, "avorio", 8)
        E(c, s * .095, -.035, .045, .070, .095, .045, "noce_2", seg=9, an=6)
    To(c, [(.12, .20), (.16, .245), (.27, .260), (.38, .230), (.47, .165), (.52, .10)], "giacca", 14, Sc(1, .88, 1))
    H = ("sfera", 0, 0, .29, .262, .232, .26)
    decal(c, H, [(-.055, -.13), (.055, -.13), (.075, .16), (0, .10), (-.075, .16)], 0, .33, "avorio", .012)
    for s in (-1, 1):
        for i in range(3):
            p = sup(H, s * .085, .22 + .085 * i, .014)
            E(c, *p, .017, .013, .017, "ottone", seg=7, an=5, cont=False)
        E(c, s * .165, 0, .475, .070, .070, .028, "ottone", seg=9, an=5)
    # tascone
    E(c, .150, -.165, .235, .085, .060, .080, "giacca_2", seg=10, an=7)
    Tu(c, [(.072, -.190, .285), (.150, -.225, .295), (.226, -.165, .285)], .016, "avorio", 6)
    if posa == "monete":
        for x, y, z in ((.12, -.205, .325), (.17, -.20, .33)):
            To(c, [(-.010, .040), (.010, .040)], "oro", 10, T((x, y, z)) @ Rx(78))
    # fazzoletto e testa
    M = {"comanda": T((0, 0, 0)), "stupita": T((0, .0, .012)), "monete": T((0, -.02, -.005))}[posa]
    giro = {"comanda": Ry(5), "stupita": Ry(-3), "monete": Ry(-6) @ Rx(6)}[posa]
    M = M @ T((0, 0, .55)) @ giro @ T((0, 0, -.55))
    To(c, [(.49, .125), (.53, .130), (.545, .09)], "lacca", 12)
    TH = ("sfera", 0, -.01, .69, .195, .180, .180)
    for x, y, z, rx, rz in ((0, .055, .69, .225, .19), (-.175, .02, .62, .085, .10), (.175, .02, .62, .085, .10), (-.195, .03, .53, .06, .065), (.195, .03, .53, .06, .065)):
        E(c, x, y, z, rx, rx * .8 if rx < .2 else .165, rz, "capelli" if abs(x) < .18 else "capelli_2", seg=8, an=6, M=M)
    E(c, 0, -.01, .69, .195, .180, .180, "pelle_1", seg=13, an=9, M=M)
    for s in (-1, 1):
        E(c, s * .19, -.02, .60, .020, .020, .024, "ottone", seg=7, an=5, cont=False, M=M)
    E(c, 0, -.195, .672, .034, .030, .030, "guancia", seg=8, an=6, cont=False, M=M)
    guance(c, TH, 0, .640, .115, 1.1, M=M)
    if posa == "comanda":
        occhi(c, TH, 0, .715, .075, .98, "aperti", M, guarda=(.010, .002))
        bocca(c, TH, .01, .612, 1.0, "aperta", M)
        for s in (-1, 1):
            tratto(c, TH, [(s * .045, .790 - .010), (s * .085, .800), (s * .115, .785)], .013, "capelli_2", .014, M)
    elif posa == "stupita":
        occhi(c, TH, 0, .720, .080, 1.05, "stupiti", M)
        bocca(c, TH, 0, .598, 1.25, "o", M)
        for s in (-1, 1):
            tratto(c, TH, [(s * .045, .812), (s * .085, .826), (s * .120, .806)], .013, "capelli_2", .014, M)
    else:
        occhi(c, TH, 0, .710, .078, 1.05, "felici", M)
        bocca(c, TH, 0, .615, 1.0, "aperta", M)
    _feluca(c, .80, M=M @ T((0, -.035, .842)) @ (Rx(0) if posa != "stupita" else T((0, 0, .045)) @ Ry(-7)))
    m, p = ["giacca_2"], "pelle_1"
    if posa == "comanda":
        braccio(c, [(.18, -.02, .45), (.31, -.05, .47), (.42, -.07, .52)], m, p, .052, .055, polso="avorio")
        Tu(c, [(.43, -.075, .525), (.525, -.085, .565)], [.026, .021], p, 6)
        braccio(c, [(-.18, -.02, .45), (-.32, -.02, .36), (-.24, -.13, .26)], m, p, .052, .055, polso="avorio")
    elif posa == "stupita":
        for s in (-1, 1):
            braccio(c, [(s * .18, -.02, .45), (s * .31, -.07, .42), (s * .265, -.13, .53), (s * .195, -.155, .615)], m, p, .048, .054, polso="avorio")
    else:
        braccio(c, [(-.18, -.02, .45), (-.30, -.10, .34), (-.17, -.25, .36)], m, p, .050, .055, polso="avorio")
        braccio(c, [(.18, -.02, .45), (.33, -.10, .40), (.23, -.24, .47)], m, p, .050, .055, polso="avorio")
        for i in range(5):                                                  # la pila sul palmo, l'altra moneta fra le dita
            To(c, [(0, .052), (.022, .052)], ("oro", "formaggio_2")[i % 2], 10, T((-.15 + .006 * (i % 2), -.265, .405 + .023 * i)))
        To(c, [(-.012, .052), (.012, .052)], "oro", 10, T((.185, -.285, .52)) @ Rz(-14) @ Rx(80))
    return c


PELLE = ["pelle_1", "pelle_2", "pelle_3"]


def _berretto(c, tipo, M):
    """0 = zuccotto di lana rosso col pompon, 1 = cerata gialla con la falda, 2 = basco verde acqua."""
    if tipo == 0:
        To(c, [(.655, .176), (.655, .192), (.710, .194), (.712, .180)], "lacca_chiara", 14, M @ Sc(1, .95, 1))
        To(c, [(.705, .178), (.765, .160), (.815, .110), (.840, .045), (.845, 0)], "lacca", 12, M @ Sc(1, .95, 1))
        E(c, 0, 0, .865, .050, .050, .048, "avorio", seg=9, an=6, M=M)
    elif tipo == 1:
        To(c, [(.672, .165), (.650, .285), (.640, .292), (.655, .295), (.700, .180)], "formaggio_2", 14, M @ T((0, .02, .045)) @ T((0, 0, .66)) @ Rx(-13) @ T((0, 0, -.66)) @ Sc(.90, .92, 1))
        To(c, [(.690, .182), (.765, .168), (.820, .115), (.845, .040), (.848, 0)], "formaggio", 12, M @ T((0, .01, .025)) @ Sc(1, .95, 1))
        for i in range(4):
            a = rad(45 + 90 * i)
            Tu(c, [(.185 * math.cos(a), .175 * math.sin(a), .70), (.150 * math.cos(a), .14 * math.sin(a), .785), (.0, .0, .857)], .011, "formaggio_2", 4, False, M=M @ T((0, .01, .025)))
    else:
        To(c, [(.665, .176), (.700, .180), (.705, .165)], "giacca", 14, M @ Sc(1, .95, 1))
        To(c, [(.700, .165), (.725, .235), (.755, .245), (.800, .190), (.822, .07), (.826, 0)], "vetro", 14, M @ T((.025, 0, 0)) @ T((0, 0, .70)) @ Ry(9) @ T((0, 0, -.70)))
        Tu(c, [(.035, 0, .815), (.050, 0, .862)], .017, "vetro_2", 6, M=M)
        for s in (0, 1):
            Tu(c, [(-.165, .04, .68), (-.235, .05, .63 - .03 * s), (-.245 - .02 * s, .05, .55 + .02 * s)], .016, "lacca", 5, M=M)


def marinaio(tipo=0, posa="canta", faccia="contenta", fase=1):
    """Tre marinai uguali di corpo, diversi di berretto. posa = pompa (tiene la leva di pompa(fase), che va messa A_POMPA più a
    destra di lui) | canta | dorme (sdraiato, testa a sinistra). faccia = contenta | imbronciata."""
    c = Costruttore()
    pelle = PELLE[tipo]
    giu = posa == "pompa" and fase == 2
    dz = -.045 if giu else 0
    maglia = ["avorio", "vetro"]
    for s in (-1, 1):
        ax = s * (.080 if posa != "pompa" else .110)
        Tu(c, [(ax, 0, .05), (ax * 1.15, -.02, .12 + dz / 2), (s * .070, 0, .22 + dz)], .055, "giacca", 7)
        E(c, ax, -.030, .038, .060, .088, .040, "noce_2", seg=8, an=6)
    pende = {"pompa": Ry(6 if fase == 1 else 14), "canta": I4, "dorme": I4}[posa]
    M = T((0, 0, dz)) @ T((0, 0, .20)) @ pende @ T((0, 0, -.20))
    To(c, [(.155, .115), (.18, .150), (.225, .155)], "giacca", 12, M @ Sc(1, .85, 1))
    To(c, [(.225, .152), (.262, .155), (.300, .152), (.338, .144), (.376, .130), (.414, .105), (.445, .07)], lambda j, i: maglia[j % 2], 12, M @ Sc(1, .85, 1))
    To(c, [(.418, .105), (.440, .112), (.462, .085)], "lacca", 10, M)
    pannello(c, [(-.012, .43), (.045, .43), (.060, .345), (.022, .37), (-.012, .335)], -.105, .025, "lacca", M=M)
    # testa
    G = M @ T((0, 0, .46)) @ {"canta": Ry(-7) @ Rx(-10), "pompa": Ry(-3), "dorme": Ry(4)}[posa] @ T((0, 0, -.46))
    TH = ("sfera", 0, -.01, .600, .182, .168, .165)
    E(c, 0, -.01, .600, .182, .168, .165, pelle, seg=14, an=10, M=G)
    for s in (-1, 1):
        E(c, s * .178, .0, .590, .032, .024, .040, pelle, seg=7, an=5, M=G)
    E(c, 0, -.185, .585, .036, .034, .032, "guancia", seg=8, an=6, cont=False, M=G)
    guance(c, TH, 0, .548, .112, 1.05, M=G, col="guancia")
    if posa == "dorme":
        occhi(c, TH, 0, .628, .075, 1.05, "chiusi", G)
        bocca(c, TH, .015, .518, .95, "o" if faccia == "contenta" else "broncio", G)
    elif faccia == "imbronciata":
        occhi(c, TH, 0, .622, .073, .95, "cattivi", G)
        bocca(c, TH, 0, .512, 1.05, "broncio", G)
    elif posa == "canta":
        occhi(c, TH, 0, .628, .075, 1.05, "felici", G)
        bocca(c, TH, 0, .510, 1.20, "canto", G)
    else:
        occhi(c, TH, 0, .626, .074, .95, "aperti", G, guarda=(.012, -.004))
        bocca(c, TH, .01, .512, 1.0, "sorriso", G)
    _berretto(c, tipo, G)
    pt = lambda p: tuple(M @ Vector(p))
    if posa == "canta" and faccia == "contenta":
        for s in (-1, 1):
            braccio(c, [(s * .115, 0, .39), (s * .23, -.05, .37), (s * .315, -.08, .47)], maglia, pelle, .042, .050, 2)
    elif posa == "canta":                                                   # muso lungo: braccia conserte
        braccio(c, [(.115, 0, .39), (.20, -.07, .29), (.06, -.185, .30), (-.075, -.185, .315)], maglia, pelle, .040, .046, 2)
        braccio(c, [(-.115, 0, .39), (-.20, -.07, .28), (-.06, -.225, .265), (.085, -.215, .275)], maglia, pelle, .040, .046, 2)
    elif posa == "pompa":
        h = Vector(LEVA[fase]) + Vector((A_POMPA, 0, 0))
        braccio(c, [pt((.115, 0, .39)), (h.x - .11, -.03, (h.z + .36) / 2 - .03), (h.x + .015, h.y - .03, h.z + .01)], maglia, pelle, .042, .050, 2)
        braccio(c, [pt((-.105, -.03, .39)), (.02, -.20, .36 + (.06 if fase == 1 else -.04)), (h.x - .055, h.y - .055, h.z - .01)], maglia, pelle, .042, .050, 2)
    else:
        braccio(c, [(.115, 0, .39), (.19, -.09, .30), (.03, -.17, .29)], maglia, pelle, .042, .048, 2)
        braccio(c, [(-.115, 0, .39), (-.18, .03, .28), (-.16, .02, .20)], maglia, pelle, .042, .048, 2)
        c.trasforma(Ry(-80))
        c.appoggia()
        xs = [p[0] for p in c.v]
        c.trasforma(T((-(min(xs) + max(xs)) / 2, 0, 0)))
    return c


A_POMPA = .74          # la pompa sta a questa distanza, a destra, dall'origine del marinaio che la muove


def picchio(posa="fermo"):
    """Picchio clandestino (rosso e blu notte: il nero è dei buchi), di profilo verso destra. fermo (col fagottino) | becca."""
    c = Costruttore()
    becca = posa == "becca"
    for s in (-1, 1):
        Tu(c, [(.0, s * .05, .14), (.01, s * .05, .03)], .014, "ottone_scuro", 5)
        for g in (-28, 0, 28):
            Tu(c, [(.01, s * .05, .015), (.01 + .06 * math.cos(rad(g)), s * .05 + .06 * math.sin(rad(g)), .012)], .011, "ottone_scuro", 5, False)
    M = T((0, 0, .12)) @ Ry(38 if becca else 4) @ T((0, 0, -.12))
    E(c, 0, 0, .235, .115, .105, .150, "piuma", seg=12, an=9, M=M)
    E(c, .040, -.018, .225, .085, .098, .115, "avorio", seg=10, an=8, M=M)
    foglio(c, [[(-.06, -.05, .20), (-.06, .05, .20)], [(-.14, -.045, .10), (-.14, .045, .10)], [(-.21, -.02, .005), (-.21, .02, .005)]], .035, "piuma_2", "piuma_2", M=M)      # coda
    pannello(c, [(-.055, .32), (.035, .29), (.03, .20), (-.03, .13), (-.115, .09), (-.085, .20)], -.088, .03, "piuma_2", M=M)
    pannello(c, [(-.030, .22), (.005, .21), (-.03, .155), (-.07, .13)], -.115, .010, "lacca", False, M=M)
    HM = M @ T((.03, 0, .40)) @ Ry(26 if becca else -4)
    TH = ("sfera", 0, 0, .0, .098, .092, .095)
    E(c, 0, 0, 0, .098, .092, .095, "lacca", seg=12, an=8, M=HM)
    E(c, .050, -.030, -.030, .060, .068, .052, "avorio", seg=9, an=7, M=HM)
    for i, (g, L) in enumerate(((-6, .13), (-34, .155), (-62, .14))):                # cresta
        stoffa(c, [HM @ Ry(g) @ Vector(p) for p in ((0, 0, .06), (-.01, 0, .06 + L * .55), (-.045, 0, .06 + L))], [.040, .030, .008], ["lacca_chiara" if i == 1 else "lacca"], .6, 6, 3)
    Tu(c, [(.085, 0, -.006), (.17, 0, -.012), (.265, 0, -.018)], [.034, .024, .006], "formaggio_2", 6, M=HM)
    decal(c, TH, ellisse(.034, .040, 12), .026, .022, "bianco", .010, M=HM)
    decal(c, TH, ellisse(.019, .024, 10), .036, .020, "inchiostro", .016, M=HM)
    decal(c, TH, ellisse(.007, .008, 6), .042, .032, "bianco", .021, M=HM)
    if becca:
        tratto(c, TH, [(-.012, .070), (.062, .050)], .011, "inchiostro", .018, HM)
        for g, L in ((-18, .10), (8, .12), (34, .10)):                               # colpo sul legno
            p = HM @ Vector((.30, -.01, -.02))
            d = Vector((math.cos(rad(g)), 0, math.sin(rad(g))))
            Tu(c, [p + d * .03, p + d * L], [.016, .006], luminoso_nome("oro"), 5, False)
    else:
        tratto(c, TH, [(-.004, .076), (.030, .086), (.058, .074)], .009, "inchiostro", .016, HM)
        Tu(c, [(.06, -.15, .16), (-.05, -.14, .27), (-.22, -.10, .42)], .013, "miele", 5)
        E(c, -.225, -.10, .375, .078, .070, .070, "formaggio", seg=10, an=7)
        for x, z in ((-.26, .39), (-.215, .345), (-.19, .40)):
            E(c, x, -.165, z, .014, .010, .014, "lacca", seg=6, an=4, cont=False)
        for s in (-1, 1):
            Tu(c, [(-.225, -.10, .435), (-.225 + s * .045, -.12, .475)], [.022, .010], "formaggio_2", 5)
        E(c, .055, -.140, .185, .040, .030, .035, "piuma_2", seg=8, an=5)
    return c


def topo(n=1):
    """1 = in piedi, rosicchia un pezzo di formaggio; 2 = addormentato, a palla."""
    c = Costruttore()
    if n == 1:
        for s in (-1, 1):
            E(c, s * .055, -.05, .018, .034, .055, .018, "rosa_3", seg=7, an=5)
        E(c, 0, 0, .125, .098, .088, .120, "topo", seg=12, an=9)
        E(c, 0, -.030, .115, .066, .066, .088, "topo_2", seg=10, an=8, cont=False)
        Tu(c, liscia([(.04, .07, .04), (.15, .08, .03), (.22, .05, .09), (.20, .04, .18), (.26, .04, .24)], [1] * 5, 3)[0], .011, "rosa_3", 5)
        for s in (-1, 1):
            To(c, [(-.014, .070), (.010, .078), (.014, .062)], lambda j, i: "topo", 12, T((s * .088, .015, .335)) @ Rz(s * 14) @ Rx(90))
            To(c, [(.012, .050), (.020, .048)], "rosa", 10, T((s * .088, .015, .335)) @ Rz(s * 14) @ Rx(90), cont=False)
        TH = ("sfera", 0, -.02, .265, .092, .088, .080)
        E(c, 0, -.02, .265, .092, .088, .080, "topo", seg=12, an=9)
        E(c, 0, -.090, .245, .050, .050, .038, "topo_2", seg=9, an=6)
        E(c, 0, -.142, .255, .018, .016, .015, "rosa_3", seg=7, an=5)
        occhi(c, TH, 0, .292, .040, .62, "aperti")
        pannello(c, [(-.075, -.045), (.075, -.035), (.040, .050)], 0, .05, "formaggio", M=T((0, -.135, .160)))
        for s in (-1, 1):
            Tu(c, [(s * .075, -.03, .175), (s * .085, -.10, .165)], .017, "topo", 5)
            E(c, s * .068, -.150, .160, .018, .020, .018, "rosa_3", seg=7, an=5)
    else:
        E(c, .03, 0, .085, .150, .115, .092, "topo", seg=12, an=9)
        Tu(c, liscia([(.16, .02, .05), (.20, -.06, .02), (.10, -.14, .018), (-.04, -.145, .018), (-.12, -.13, .018)], [1] * 5, 3)[0], .012, "rosa_3", 5)
        TH = ("sfera", -.115, -.045, .078, .082, .076, .068)
        E(c, -.115, -.045, .078, .082, .076, .068, "topo", seg=12, an=8)
        E(c, -.125, -.112, .062, .040, .036, .028, "topo_2", seg=8, an=6)
        E(c, -.128, -.148, .068, .014, .012, .012, "rosa_3", seg=6, an=4)
        for s in (-1, 1):
            To(c, [(-.012, .052), (.012, .056)], "topo", 10, T((-.115 + s * .070, .0, .145)) @ Rx(90) @ Rz(0))
            To(c, [(.012, .036), (.018, .034)], "rosa", 9, T((-.115 + s * .070, .0, .145)) @ Rx(90), cont=False)
            E(c, -.115 + s * .06, -.12, .014, .022, .030, .014, "rosa_3", seg=6, an=4)
        occhi(c, TH, -.115, .100, .034, .62, "chiusi")
    return c


def gallina():
    """La gallina di bordo, di tre quarti verso sinistra, col fazzoletto da marinaio."""
    c = Costruttore()
    for s in (-1, 1):
        Tu(c, [(s * .05, -.01, .10), (s * .05, -.02, .02)], .013, "ottone_scuro", 5)
        for g in (-30, 0, 30):
            Tu(c, [(s * .05, -.02, .014), (s * .05 + .045 * math.sin(rad(g)), -.02 - .05 * math.cos(rad(g)), .010)], .010, "ottone_scuro", 4, False)
    E(c, .03, 0, .185, .150, .125, .115, "avorio", seg=12, an=9)
    for i, g in enumerate((20, 45, 68)):                                     # coda
        stoffa(c, [Vector((.13, 0, .21)) + Vector((math.cos(rad(g)), 0, math.sin(rad(g)))) * L for L in (0, .08, .15)], [.045, .046, .014], ["avorio" if i % 2 else "avorio_2"], .5, 6, 3)
    E(c, .06, -.105, .185, .085, .030, .060, "avorio_2", seg=10, an=6)
    E(c, -.075, -.015, .275, .068, .066, .095, "avorio", seg=10, an=8)
    TH = ("sfera", -.085, -.025, .355, .072, .068, .070)
    E(c, -.085, -.025, .355, .072, .068, .070, "avorio", seg=12, an=8)
    for x, z, r in ((-.115, .430, .026), (-.080, .443, .030), (-.045, .430, .024)):
        E(c, x, -.01, z, r, .016, r * 1.1, "lacca", seg=7, an=5)
    Tu(c, [(-.110, -.085, .348), (-.135, -.150, .336)], [.026, .006], "formaggio_2", 6)
    E(c, -.112, -.098, .312, .016, .014, .026, "lacca", seg=7, an=5, cont=False)
    occhi(c, TH, -.092, .374, .032, .50, "aperti", guarda=(-.012, 0))
    To(c, [(.262, .078), (.285, .084), (.300, .066)], "vetro", 10, T((-.078, -.015, 0)))
    pannello(c, [(-.11, .275), (-.05, .275), (-.075, .21)], -.075, .02, "vetro")
    return c


# ---------------------------------------------------------------------------
# Chi passa fuori bordo
# ---------------------------------------------------------------------------
def balena(faccia="raffreddata"):
    """Balena larga 2,6 con la sciarpa, testa a sinistra. raffreddata | contenta. Lo sfiatatoio è in SFIATATOIO."""
    c = Costruttore()
    raffr = faccia == "raffreddata"
    p, r = liscia([(-.05, 0, .52), (.35, 0, .46), (.72, 0, .40), (1.02, 0, .46), (1.22, 0, .66), (1.30, 0, .80)], [.50, .46, .30, .175, .095, .060], 2)
    v, f = tubo(p, r, 12)
    c.aggiungi(v, f, mat("balena"))
    H = ("sfera", -.46, 0, .55, .80, .54, .54)
    E(c, -.46, 0, .55, .80, .54, .54, "balena", seg=16, an=10)
    E(c, -.42, -.030, .43, .745, .53, .42, "avorio", seg=16, an=10)              # pancia
    for i in range(5):                                                      # solchi della pancia
        z0 = .40 - .075 * i
        L = .60 - .085 * i
        PH = ("sfera", -.42, -.030, .43, .745, .53, .42)
        tratto(c, PH, [(-.44 + L * u, z0 - .05 * (1 - u * u)) for u in (-1, -.6, -.2, .2, .6, 1)], .011, "avorio_2", .006)
    # coda
    for s in (-1, 1):
        P = [(1.27, 0, .78), (1.27 + s * .10, 0, .90), (1.27 + s * .24, 0, .955), (1.27 + s * .33, 0, .93)]
        stoffa(c, P, [.075, .105, .085, .02], ["balena"], .45, 8, 3)
    stoffa(c, [(-.10, -.46, .36), (-.02, -.60, .22), (.12, -.64, .10), (.24, -.60, .05)], [.11, .125, .095, .025], ["balena_scura"], .45, 8, 3)       # pinna
    for x, z, q in ((-.10, .93, .05), (.10, .86, .035), (.02, .98, .03), (-.95, .86, .035), (.62, .60, .04), (.80, .52, .028)):       # macchie chiare
        S = H if x < 0 else ("sfera", .35, 0, .46, .62, .44, .46)
        decal(c, S, ellisse(q, q * .8, 9), x, min(z, .86), "balena_2", .016)
    # faccia
    ex = -.62
    FH = ("sfera", -.46, 0, .55, .80, .54, .54)
    if raffr:
        occhi(c, FH, ex, .735, .20, 1.9, "mezzi", pelle="balena_2")
        PH = ("sfera", -.42, -.030, .43, .745, .53, .42)
        bocca(c, PH, ex + .02, .455, 2.3, "onda")
        g = sup(FH, ex + .055, .535, .10)
        To(c, [(-.055, 0), (-.045, .024), (-.015, .034), (.015, .022), (.050, 0)], "cielo", 8, T(g) @ Sc(1.5, 1.5, 1.5))
    else:
        occhi(c, FH, ex, .735, .20, 2.0, "felici")
        PH = ("sfera", -.42, -.030, .43, .745, .53, .42)
        bocca(c, PH, ex, .470, 2.4, "aperta")
    E(c, *sup(FH, ex, .612, .03), .115, .085, .085, "lacca_chiara" if raffr else "balena_scura", seg=12, an=8)
    guance(c, FH, ex, .600, .30, 2.3, M=I4)
    # sfiatatoio
    c.aggiungi(*anello(ellisse(.135, .115, 14), .040, 7), mat("balena_scura"), M=T((-.40, -.12, 1.055)) @ Rx(12))
    # sciarpa: due giri e un capo che pende
    for k, x in ((0, .27), (1, .37)):
        P = [Vector((x + .03 * math.sin(2 * a), -math.cos(a) * (.50 - .055 * k), .475 + math.sin(a) * (.50 - .045 * k))) for a in [2 * math.pi * i / 20 for i in range(20)]]
        v, f = tubo(P + [P[0]], .085, 5, 1)
        base = c.aggiungi(v, [], mat("lacca"))
        for i, fa in enumerate(f):
            m = mat(("lacca", "avorio")[(i // 5 + k) // 2 % 2])
            if m not in c.mats:
                c.mats.append(m)
            c.f.append([base + q for q in fa]), c.m.append(c.mats.index(m)), c.bordo.append(True)
    stoffa(c, [(.32, -.52, .36), (.40, -.60, .22), (.38, -.60, .06), (.46, -.60, -.06)], [.075, .095, .10, .10], ["lacca", "avorio"], .35, 8, 4, 2)
    c.trasforma(T((-.03, 0, 0)) @ Sc(.94, .94, .94))
    c.appoggia()
    return c


SFIATATOIO = (-.41, -.12, 1.06)


def pirati(stato="feroce"):
    """Nave pirata piccola col capitano dal cappello enorme, larga 1,5. feroce | smemorato (cappello sgonfio, sguardo perso)."""
    c = Costruttore()
    fer = stato == "feroce"
    prof = [(-.72, .60), (-.70, .40), (-.58, .16), (-.35, .03), (0, 0), (.35, .03), (.60, .18), (.72, .40), (.80, .62), (.60, .47), (.30, .42), (-.30, .42), (-.44, .58)]
    pannello(c, prof, .26, .52, "vinaccia")
    for z, col, h in ((.35, "ottone", .035), (.24, "vinaccia_2", .05), (.12, "vinaccia_3", .05)):
        L = {.35: .66, .24: .60, .12: .46}[z]
        pannello(c, [(-L, z), (L + .02, z + .01), (L, z - h), (-L + .02, z - h)], -.258, .012, col, False)
    for x in (-.32, .02, .36):                                              # portelli con le bocche da fuoco (rame, non nere)
        B(c, x, -.27, .24, .15, .03, .13, "lacca", .012)
        To(c, [(0, .045), (.09, .038), (.10, .050), (.13, .050), (.13, .028)], "rame", 8, T((x, -.28, .235)) @ Rx(90))
    # albero e vela con la lisca
    Tu(c, [(.18, .08, .40), (.18, .08, 1.52)], .032, "noce_2", 7)
    P = [[(.18 + (i / 6 * 2 - 1) * .42 * (1 - .06 * abs(j - 2)), .03 - .15 * math.sin(math.pi * j / 4) * (1 - (i / 6 * 2 - 1) ** 2 * .5), 1.42 - .62 * j / 4) for j in range(5)] for i in range(7)]
    foglio(c, P, .025, "avorio" if fer else "avorio_2", "avorio_2")
    Tu(c, [(-.27, .05, 1.43), (.63, .05, 1.43)], .026, "noce_2", 6)
    y = -.150
    Tu(c, [(.02, y, 1.12), (.34, y, 1.12)], .013, "vinaccia", 5, False)
    for x, h in ((.10, .055), (.16, .070), (.22, .060), (.28, .045)):
        Tu(c, [(x - .015, y, 1.12 + h), (x, y - .004, 1.12), (x - .015, y, 1.12 - h)], .011, "vinaccia", 5, False)
    pannello(c, [(-.09, 1.12), (-.05, 1.19), (.03, 1.20), (.06, 1.12), (.03, 1.04), (-.05, 1.05)], y + .02, .02, "vinaccia", False)
    E(c, -.03, y - .012, 1.145, .020, .010, .022, "avorio", seg=7, an=5, cont=False)
    pannello(c, [(.33, 1.12), (.41, 1.19), (.385, 1.12), (.41, 1.05)], y + .02, .02, "vinaccia", False)
    # il capitano: baffi, uncino e un cappello più largo di lui
    M = T((-.22, -.06, .40))
    To(c, [(0, .13), (.10, .145), (.20, .12), (.26, .07)], "lacca", 10, M)
    TH = ("sfera", 0, 0, .37, .135, .125, .125)
    E(c, 0, 0, .37, .135, .125, .125, "pelle_1", seg=12, an=9, M=M)
    E(c, 0, -.130, .360, .032, .030, .028, "guancia", seg=8, an=6, cont=False, M=M)
    occhi(c, TH, 0, .405, .052, .78, "cattivi" if fer else "stupiti", M, guarda=(0, 0) if fer else (.004, .012))
    for s in (-1, 1):
        g = .015 if fer else -.045
        stoffa(c, [M @ Vector(p) for p in ((s * .008, -.130, .325), (s * .065, -.135, .312), (s * .125, -.115, .335 + g), (s * .165, -.10, .385 + g))], [.022, .034, .024, .007], ["capelli_2"], .8, 6, 3)
    if not fer:
        bocca(c, TH, 0, .280, .8, "o", M)
    if fer:
        sopra = [(-.44, .02), (-.40, .10), (-.24, .15), (-.15, .28), (0, .35), (.15, .28), (.24, .15), (.40, .10), (.44, .02), (.2, -.03), (-.2, -.03)]
    else:
        sopra = [(-.40, -.16), (-.43, -.04), (-.30, .08), (-.15, .10), (0, .07), (.13, .12), (.28, .08), (.43, -.05), (.40, -.18), (.24, -.02), (-.24, -.02)]
    hz = .485 if fer else .545
    pannello(c, sopra, .10, .22, "vinaccia_3", M=M @ T((0, -.02, hz)))
    Tu(c, [(x * .985, -.125, z * .985) for x, z in sopra[:9]], .020, "formaggio", 6, M=M @ T((0, -.02, hz)))
    z = .16 if fer else .02
    An(c, 0, -.135, z, .040, .018, "avorio", 10, 5, cont=False, M=M @ T((0, -.02, hz)))
    braccio(c, [(.11, 0, .20), (.21, -.05, .17), (.29, -.06, .26 if fer else .08)], ["lacca"], "pelle_1", .036, .034, M=M)
    if fer:
        Tu(c, [M @ Vector(q) for q in ((.29, -.06, .28), (.30, -.06, .34), (.345, -.06, .365), (.37, -.06, .325), (.35, -.06, .295))], .014, "ferro_2", 5)
    braccio(c, [(-.11, 0, .20), (-.20, -.06, .13), (-.13, -.15, .08)], ["lacca"], "pelle_1", .036, .040, M=M)
    return c


def mongolfiera():
    """Mongolfiera postale: spicchi rossi e avorio, busta sul pallone, cesta piena di lettere. Alta 1,6."""
    c = Costruttore()
    prof = [(.52, .09), (.62, .18), (.78, .33), (.96, .44), (1.14, .48), (1.32, .435), (1.46, .31), (1.54, .16), (1.57, 0)]
    To(c, prof, lambda j, i: ("lacca", "avorio")[i // 2 % 2], 16, sfasa=1.0)
    To(c, [(.50, .10), (.50, .115), (.55, .125), (.55, .10)], "ottone", 14)
    pannello(c, [(-.17, -.115), (.17, -.115), (.17, .115), (-.17, .115)], 0, .03, "pergamena", M=T((0, -.462, 1.12)) @ Rx(4))
    pannello(c, [(-.17, .115), (.17, .115), (0, -.025)], -.030, .012, "avorio", M=T((0, -.462, 1.12)) @ Rx(4))
    E(c, 0, -.515, 1.10, .035, .014, .035, "lacca", seg=9, an=5)
    To(c, [(0, .155), (.03, .165), (.10, .18), (.17, .19), (.20, .185), (.20, .16), (.12, .15)], lambda j, i: ("miele", "miele_2")[(j + i) % 2] if j < 4 else "noce", 12)
    for a in (45, 135, 225, 315):
        x, y = math.cos(rad(a)), math.sin(rad(a))
        Tu(c, [(.17 * x, .17 * y, .19), (.10 * x, .10 * y, .52)], .010, "noce_2", 5, False)
    for x, y, g, z in ((-.08, -.06, -16, .23), (.02, -.09, 8, .245), (.10, -.04, 24, .22), (-.02, .04, -4, .28)):
        B(c, x, y, z, .15, .018, .10, "avorio", .004, R=Ry(g))
        pannello(c, [(-.07, .045), (.07, .045), (0, -.012)], -.010, .005, "pergamena", False, M=T((x, y, z)) @ Ry(g))
    for s in (-1, 1):
        E(c, s * .19, -.04, .09, .042, .042, .062, "miele_3", seg=8, an=6)
    return c


def gabbiano():
    """Gabbiano postino in volo verso destra, con la lettera nel becco e la tracolla. Largo circa 0,8."""
    c = Costruttore()
    E(c, 0, 0, .16, .185, .095, .095, "avorio", seg=12, an=8, R=Ry(-10))
    foglio(c, [[(-.13, -.04, .14), (-.13, .04, .14)], [(-.29, -.075, .115), (-.29, .075, .115)]], .03, "balena_2", "balena_2")
    for s, y0 in ((-1, -.05), (1, .05)):
        su = 1.0 if s > 0 else .86
        P = []
        for i in range(6):
            t = i / 5
            y = y0 + s * .14 * t
            z = .19 + su * (.30 * math.sin(t * 2.0) - .02 * t)
            x = -.02 - .24 * t ** 1.5 + (0 if s < 0 else .10)
            q = .095 * (1 - t * .72)
            P.append([(x + q, y, z), (x - q * 1.1, y, z - .02)])
        foglio(c, P if s > 0 else [list(reversed(r)) for r in P], .028, lambda i, j: "balena_2" if i < 3 else "piuma_2", "avorio_2")
    TH = ("sfera", .185, 0, .235, .082, .076, .078)
    E(c, .185, 0, .235, .082, .076, .078, "avorio", seg=12, an=8)
    decal(c, TH, ellisse(.022, .026, 10), .205, .255, "inchiostro", .010)
    decal(c, TH, ellisse(.008, .009, 6), .212, .264, "bianco", .016)
    Tu(c, [(.250, -.005, .222), (.330, -.005, .208), (.352, -.005, .190)], [.028, .020, .006], "formaggio_2", 6)
    B(c, .335, -.012, .130, .17, .018, .115, "avorio", .004, R=Ry(10))
    pannello(c, [(-.078, .053), (.078, .053), (0, -.010)], -.010, .006, "pergamena", M=T((.335, -.012, .130)) @ Ry(10))
    E(c, .335, -.030, .128, .016, .010, .016, "lacca", seg=7, an=5, cont=False)
    B(c, -.02, -.105, .08, .16, .05, .11, "giacca", .015)
    B(c, -.02, -.135, .105, .165, .02, .05, "giacca_2", .008)
    Tu(c, [(-.07, -.10, .13), (.02, -.09, .23), (.11, -.05, .27)], .012, "noce", 5, False)
    c.appoggia()
    return c


# ---------------------------------------------------------------------------
# Mare, cielo, isole
# ---------------------------------------------------------------------------
ONDA_L = 3.6           # larghezza della striscia che si ripete
ONDE = {1: ("vetro", 6, .13, "vetro_chiaro"), 2: ("vetro_2", 5, .15, "vetro"), 3: ("abisso", 4, .17, "vetro_2")}


def _cresta(x, passo, alta):
    """Onda da teatrino: gobbe rovesciate con la punta piegata."""
    t = (x / passo) % 1.0
    return alta * (abs(2 * t - 1) ** 1.7)


def onda(n=1, alta=1.5):
    """Striscia di mare n = 1 (vicina al cielo, chiara), 2, 3 (davanti, scura), larga ONDA_L e ripetibile. z = 0 è il fondo."""
    c = Costruttore()
    col, k, h, chiaro = ONDE[n]
    passo = ONDA_L / k
    m = 10 * k
    xs = [-ONDA_L / 2 + ONDA_L * i / m for i in range(m + 1)]
    cima = [(x + .16 * _cresta(x + ONDA_L / 2, passo, h) ** 1.0 * (0 if i in (0, m) else 1), alta - h + _cresta(x + ONDA_L / 2, passo, h)) for i, x in enumerate(xs)]
    pannello(c, cima + [(ONDA_L / 2, 0), (-ONDA_L / 2, 0)], .05, .10, col, False)
    giu = [(x, z - .055 - .02 * (1 - _cresta(x + ONDA_L / 2, passo, 1))) for x, z in cima]
    pannello(c, cima + list(reversed(giu)), -.05, .015, chiaro, False)          # filo chiaro sulla cresta
    for r in range(max(1, min(3, int((alta - h - .10) / .24)))):              # riccioli di luce sotto, sfalsati e ripetibili
        for i in range(k):
            x = -ONDA_L / 2 + passo * (i + .5) + (passo * .25 if r % 2 else -passo * .12)
            z = alta - h - .16 - .24 * r
            L = passo * (.30 - .05 * r)
            pannello(c, [(x - L, z + .02), (x - L * .4, z - .012), (x + L * .3, z - .012), (x + L, z + .025), (x + L * .3, z - .035), (x - L * .4, z - .035)], -.05, .010, chiaro, False)
    return c


def nuvola(colore="nera", bucata=False, raggio=1.24):
    """Nuvola larga 1,4 (raggio = quanto scende la luce). nera (imbronciata) | rosa (contenta). bucata: il foro al centro, il raggio che scende, un'altra faccia."""
    c = Costruttore()
    A, B_, C_ = ("tempesta", "tempesta_2", "tempesta_3") if colore == "nera" else ("rosa", "rosa_2", "rosa_3")
    z0 = .34 if not bucata else raggio
    for x, y, z, r, col in ((-.50, .04, -.06, .20, C_), (-.32, .02, .08, .27, A), (-.02, .05, .20, .33, B_), (.30, .02, .10, .28, A), (.52, .04, -.05, .19, C_), (-.18, -.04, -.08, .24, A), (.15, -.04, -.08, .25, A)):
        E(c, x, y, z0 + z, r, r * .72, r, col, seg=12, an=9)
    H = ("sfera", 0, -.02, z0 + .02, .60, .27, .36)
    E(c, 0, -.02, z0 + .02, .60, .27, .33, A, seg=16, an=10, cont=False)
    fz = z0 + (.06 if not bucata else .17)
    if colore == "nera":
        if not bucata:
            occhi(c, H, 0, fz + .03, .17, 1.45, "cattivi")
            bocca(c, H, 0, fz - .14, 1.7, "broncio")
        else:
            occhi(c, H, 0, fz, .28, 1.35, "stupiti")
    else:
        occhi(c, H, 0, fz + .02, .17 if not bucata else .28, 1.5, "felici")
        if not bucata:
            bocca(c, H, 0, fz - .11, 1.5, "aperta")
        guance(c, H, 0, fz - .07 - (.03 if bucata else 0), .27 if not bucata else .36, 1.9, "rosa_3")
    if bucata:
        cx, cz = 0, z0 - .06
        R = RAGGIO["piccolo"]
        q = buco("piccolo", "nuvola")
        if colore != "nera":                                                # bordo rosa
            q.mats = [mat("rosa_2") if m.name == "tempesta_2" else mat("rosa_3") if m.name == "balena_2" else m for m in q.mats]
        c.unisci(q, T((cx, -.315, cz)))
        # raggio di sole (o di zucchero rosa) dal foro in giù, a tre strisce piatte
        ch, sc = ("sole", "oro") if colore == "nera" else ("rosa_2", "avorio")
        z1 = z0 - .10
        for u0, u1, col in ((-1, -.52, ch), (-.46, .30, sc), (.36, 1, ch)):
            pannello(c, [(u0 * .13, z1), (u1 * .13, z1), (u1 * .36, 0), (u0 * .36, 0)], .06, .02, velato(col, .32, .70), False)
    elif colore == "nera":
        for i, x in enumerate((-.34, -.12, .12, .34)):                        # chicchi di grandine
            E(c, x, -.05, -.10 + .05 * (i % 2), .035, .035, .038, "cielo", seg=7, an=5)
    c.appoggia(0 if bucata else None)
    return c


def scoglio():
    """Scoglio addormentato, largo 1,1, con la schiuma ai piedi e una stella marina."""
    c = Costruttore()
    rnd = random.Random(12)
    H = ("sfera", 0, 0, .28, .44, .34, .44)
    v, f = tornio([(.0, .47), (.10, .47), (.28, .43), (.46, .36), (.60, .25), (.69, .12), (.71, 0)], 11)
    v = [(x * rnd.uniform(.95, 1.05), y * .74 * rnd.uniform(.95, 1.04), z + rnd.uniform(-.018, .018) * (z > .05)) for x, y, z in v]
    c.aggiungi(v, f, mat("roccia"))
    E(c, .40, .05, .16, .20, .20, .20, "roccia_3", seg=7, an=5)
    E(c, -.42, .06, .12, .17, .18, .16, "roccia_2", seg=7, an=5)
    H = ("sfera", 0, 0, .30, .475, .385, .44)
    occhi(c, H, -.01, .43, .145, 1.9, "chiusi")
    E(c, -.01, -.355, .325, .075, .055, .060, "roccia_2", seg=9, an=7)
    bocca(c, H, .02, .205, 1.25, "o")
    for s in (-1, 1):
        stoffa(c, [(s * .070 - .01, -.335, .515), (s * .14 - .01, -.310, .540), (s * .22 - .01, -.265, .505)], [.016, .026, .012], ["erba_2"], .8, 6, 2)      # ciglia d'alga
    for x, y, z in ((-.14, .02, .66), (.02, -.03, .71), (.15, .02, .655)):
        stoffa(c, [(x, y, z - .05), (x + .03, y - .02, z + .02), (x - .01, y - .06, z + .07)], [.05, .036, .010], ["erba"], .7, 6, 2)
    for i in range(5):
        a = rad(72 * i + 90)
        Tu(c, [(.27, -.265, .20), (.27 + .062 * math.cos(a), -.275, .20 + .062 * math.sin(a))], [.028, .012], "lacca_chiara", 5)
    for i in range(12):
        a = 2 * math.pi * i / 12
        r = rnd.uniform(.055, .085)
        E(c, .56 * math.cos(a), .40 * math.sin(a), .030, r * 1.25, r, .042, "schiuma", seg=8, an=5)
    c.appoggia()
    return c


def gorgo():
    """Gorgo già visto di tre quarti (inclinato di 32 gradi verso la camera), largo 1,3: spirale chiara che scende nel nero."""
    c = Costruttore()
    M = Rx(32) @ Sc(1, 1, 1)
    n = 30
    prof = [(0, .66), (.05, .62), (.03, .54), (-.03, .45), (-.10, .35), (-.18, .25), (-.24, .18)]
    v, f = [], []
    for z, r in prof:
        v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    base = c.aggiungi(v, [], mat("vetro"), M=M)
    bande = ["vetro_chiaro", "vetro", "vetro_2", "vetro", "vetro_2", "abisso"]
    for j in range(len(prof) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            m = mat(bande[j])
            if m not in c.mats:
                c.mats.append(m)
            c.f.append([base + j * n + i, base + j * n + i2, base + (j + 1) * n + i2, base + (j + 1) * n + i]), c.m.append(c.mats.index(m)), c.bordo.append(j == 0)
    c.aggiungi(*tornio([(-.235, .185), (-.225, .185), (-.225, 0)], 20), mat("nero"), M=M, contorno=False)
    for b in range(3):                                                      # bracci di schiuma a spirale
        P, r = [], []
        for t in range(17):
            u = t / 16
            q = .60 - .42 * u
            a = rad(120 * b + 300 * u)
            z = .055 - .02 * u - .27 * max(0, u - .12) ** 1.1
            P.append((q * math.cos(a), q * math.sin(a), z + .03)), r.append(.040 * (1 - u) + .010)
        c.aggiungi(*tubo(P, r, 5, .6), mat("schiuma"), M=M, contorno=False)
    rnd = random.Random(5)
    for i in range(16):
        a = 2 * math.pi * i / 16
        r = rnd.uniform(.045, .075)
        E(c, .66 * math.cos(a), .66 * math.sin(a), .03, r * 1.2, r, r * .7, "schiuma", seg=7, an=5, M=M)
    c.appoggia()
    return c


ISOLE = ["campanile", "vulcanetto", "mulino", "faro", "mercato", "porto"]


def _base_isola(c, seme=1, col="erba", alta=.20):
    """Zoccolo comune: schiuma, spiaggia e prato; largo 1,6."""
    rnd = random.Random(seme)
    To(c, [(0, .80), (.025, .79), (.03, .60)], "schiuma", 22, Sc(1, .52, 1), cont=False)
    v, f = tornio([(.0, .70), (.06, .70), (.11, .60), (.12, 0)], 16)
    c.aggiungi([(x * rnd.uniform(.96, 1.03), y * .52, z) for x, y, z in v], f, mat("sabbia"))
    v, f = tornio([(.08, .56), (alta * .8, .52), (alta, .42), (alta + .03, 0)], 14)
    c.aggiungi([(x * rnd.uniform(.94, 1.05), y * .52, z) for x, y, z in v], f, mat(col))


def _alberello(c, x, y, z, k=1.0):
    Tu(c, [(x, y, z), (x, y, z + .10 * k)], .020 * k, "noce", 5)
    E(c, x, y, z + .17 * k, .075 * k, .070 * k, .090 * k, "erba_2", seg=8, an=6)


def _casetta(c, x, y, z, w, h, muro="avorio", tetto="lacca", d=None, fin=True):
    d = d or w * .8
    B(c, x, y, z + h / 2, w, d, h, muro, .010)
    pannello(c, [(-w * .62, 0), (w * .62, 0), (0, w * .55)], d / 2 + .02, d + .04, tetto, M=T((x, y, z + h - .005)))
    if fin:
        B(c, x, y - d / 2 - .004, z + h * .60, w * .26, .012, w * .26, "giacca_2", .003, cont=False)


def isola(nome="campanile"):
    """Isolette da teatrino, larghe 1,6. nome in ISOLE. Il campanile porta un buco nella campana: vedi FORO_CAMPANILE."""
    c = Costruttore()
    _base_isola(c, ISOLE.index(nome) + 2, "roccia" if nome == "vulcanetto" else "sabbia" if nome == "porto" else "erba")
    z = .20
    if nome == "campanile":
        B(c, 0, 0, z + .36, .30, .26, .74, "avorio", .015)
        for k in range(3):
            B(c, 0, 0, z + .06 + .26 * k, .325, .285, .035, "rame", .008, cont=False)
        for s in (-1, 1):
            B(c, s * .125, -.02, z + .87, .055, .22, .30, "avorio", .010)
        B(c, 0, 0, z + 1.03, .34, .30, .05, "rame", .010)
        To(c, [(0, .245), (.03, .245), (.34, 0)], "lacca", 4, T((0, 0, z + 1.055)))
        E(c, 0, 0, z + 1.41, .030, .030, .030, "ottone", seg=8, an=5)
        To(c, [(0, .095), (.02, .095), (.07, .070), (.13, .055), (.16, .025), (.18, 0)], "ottone", 12, T((0, -.02, z + .79)))
        E(c, 0, -.02, z + .785, .026, .026, .026, "ottone_scuro", seg=7, an=5)
        pannello(c, ret(-.05, .05, 0, .12) + [], -.13, .015, "noce", False, M=T((0, 0, z)))
        _casetta(c, -.34, .02, z - .02, .24, .19, "rosa_2", "rame")
        _casetta(c, .35, .0, z - .02, .26, .23, "pergamena", "lacca")
        _alberello(c, .16, -.14, z)
        _alberello(c, -.17, -.15, z, .8)
    elif nome == "vulcanetto":
        To(c, [(z - .05, .44), (z + .15, .34), (z + .40, .205), (z + .55, .150), (z + .56, .105), (z + .50, .085)], lambda j, i: "rame_scuro" if j >= 4 else ("roccia_3", "roccia")[i % 2], 11, T((0, .05, 0)) @ Sc(1, .75, 1))
        To(c, [(z + .515, .10), (z + .525, 0)], luminoso_nome("arancia"), 11, T((0, .05, 0)) @ Sc(1, .75, 1), cont=False)
        for x, L in ((-.07, .16), (.05, .26), (.11, .12)):
            stoffa(c, [(x, -.055, z + .56), (x * 1.5, -.115, z + .56 - L * .5), (x * 1.9, -.165, z + .56 - L)], [.030, .032, .020], [luminoso_nome("arancia")], .5, 6, 2)
        for x, zz, r in ((.02, .72, .075), (.10, .83, .10), (.05, .97, .080)):
            E(c, x, .05, z + zz, r, r * .8, r * .9, "avorio", seg=9, an=7)
        # panni stesi fra due pali
        for s in (-1, 1):
            Tu(c, [(s * .52, -.16, z - .08), (s * .52, -.16, z + .36)], .020, "noce", 6)
        P = [(.52 * u, -.17, z + .33 - .06 * (1 - u * u)) for u in (-1, -.5, 0, .5, 1)]
        Tu(c, P, .010, "avorio_2", 5, False)
        for x, col, w, h in ((-.36, "lacca", .13, .15), (-.18, "avorio", .15, .19), (.02, "vetro_chiaro", .13, .14), (.20, "formaggio", .12, .17), (.37, "avorio", .13, .14)):
            zz = z + .335 - .06 * (1 - (x / .52) ** 2)
            pannello(c, [(x - w / 2, zz), (x + w / 2, zz), (x + w / 2 + .012, zz - h), (x, zz - h - .012), (x - w / 2 + .008, zz - h)], -.165, .015, col)
    elif nome == "mulino":
        To(c, [(z - .03, .22), (z + .30, .175), (z + .62, .145), (z + .64, .170), (z + .68, .170)], lambda j, i: "lacca" if j >= 3 else "avorio", 12)
        To(c, [(z + .68, .160), (z + .80, .115), (z + .88, .035), (z + .90, 0)], "lacca", 12)
        M = T((0, -.21, z + .66))
        for i in range(4):
            R = M @ Ry(90 * i + 22)
            Tu(c, [(0, 0, 0), (0, 0, .46)], .016, "noce", 5, M=R)
            pannello(c, [(.012, .10), (.130, .12), (.130, .45), (.012, .45)], .004, .014, "pergamena", M=R)
            for q in (.21, .31):
                Tu(c, [(.0, -.016, q), (.13, -.016, q)], .007, "noce", 4, False, M=R)
        E(c, 0, -.225, z + .66, .038, .035, .038, "ottone", seg=8, an=6)
        pannello(c, [(-.055, 0), (.055, 0), (.055, .11), (0, .15), (-.055, .11)], -.195, .015, "noce", False, M=T((0, 0, z)))
        _alberello(c, -.36, -.06, z)
        _alberello(c, .37, .02, z, 1.15)
        for i in range(6):                                                  # campo a filari
            Tu(c, [(.24 + .055 * i, -.19 + .012 * i, z - .01), (.20 + .055 * i, -.05, z + .012)], .018, "formaggio", 5, False)
    elif nome == "faro":
        M = T((0, 0, z)) @ Ry(9)
        prof = [(-.03, .185), (.16, .168), (.33, .150), (.50, .134), (.67, .120)]
        To(c, prof, lambda j, i: ("lacca", "avorio")[j % 2], 12, M)
        To(c, [(.67, .175), (.71, .175), (.71, .11)], "ottone", 12, M)
        To(c, [(.71, .095), (.86, .095)], luminoso_nome("sole"), 10, M)
        for a in range(0, 360, 60):
            Tu(c, [(.10 * math.cos(rad(a)), .10 * math.sin(rad(a)), .71), (.10 * math.cos(rad(a)), .10 * math.sin(rad(a)), .86)], .009, "ottone", 4, False, M=M)
        To(c, [(.86, .145), (.88, .145), (.98, .05), (1.01, .02), (1.03, 0)], "lacca", 12, M)
        pannello(c, [(-.05, 0), (.05, 0), (.05, .11), (0, .145), (-.05, .11)], -.16, .015, "noce", False, M=M)
        Tu(c, [(.34, -.02, z - .03), (.17, -.03, z + .42)], .024, "noce_3", 6)                 # il puntello che lo tiene su
        _casetta(c, -.36, .0, z - .02, .26, .18, "pergamena", "vetro")
        for x, y, r in ((.42, -.12, .075), (.52, -.05, .055)):
            E(c, x, y, z - .02, r, r, r * .8, "roccia", seg=7, an=5)
    elif nome == "mercato":
        for x, col, y in ((-.36, "lacca", -.02), (.02, "vetro", .04), (.38, "formaggio", -.03)):
            for s in (-1, 1):
                Tu(c, [(x + s * .145, y - .10, z - .02), (x + s * .145, y - .10, z + .34)], .014, "noce", 5)
            B(c, x, y - .06, z + .09, .30, .16, .10, "miele", .010)
            for i in range(5):                                              # tenda a strisce col festone
                a = x - .175 + .07 * i
                q = col if i % 2 == 0 else "avorio"
                foglio(c, [[(a, y - .20, z + .30), (a, y + .06, z + .44)], [(a + .07, y - .20, z + .30), (a + .07, y + .06, z + .44)]], .018, q, q)
                pannello(c, [(a, z + .305), (a, z + .265), (a + .035, z + .245), (a + .07, z + .265), (a + .07, z + .305)], y - .195, .014, q, False)
            for i in range(4):
                E(c, x - .10 + .066 * i, y - .10, z + .165, .036, .036, .034, (("arancia", "formaggio"), ("lacca", "erba_2"), ("rosa_3", "vetro_chiaro"))[(col == "vetro") + 2 * (col == "formaggio")][i % 2], seg=7, an=5, cont=False)
        _casetta(c, -.20, .17, z, .26, .36, "rosa_2", "rame")
        _casetta(c, .22, .18, z, .24, .42, "avorio", "lacca")
        P = [(-.52 + 1.04 * i / 8, .06, z + .72 - .10 * math.sin(math.pi * i / 8)) for i in range(9)]
        for s in (-1, 1):
            Tu(c, [(s * .52, .06, z - .04), (s * .52, .06, z + .74)], .018, "noce", 6)
        Tu(c, P, .009, "avorio_2", 4, False)
        for i in range(1, 8):
            c.unisci(bandierina(FESTA[i % 6]), T((P[i][0], .05, P[i][2])) @ Sc(.55, .55, .55))
    else:
        _casetta(c, -.34, .08, z - .04, .28, .34, "avorio", "lacca")
        _casetta(c, -.02, .12, z - .04, .26, .46, "rosa_2", "giacca_2")
        _casetta(c, .28, .08, z - .04, .27, .30, "pergamena", "rame")
        for i in range(8):                                                  # il molo
            B(c, -.42 + .12 * i, -.33, .16, .105, .24, .030, ("miele", "miele_3")[i % 2], .006, cont=(i in (0, 7)))
        for x in (-.44, -.08, .28, .44):
            Tu(c, [(x, -.44, 0), (x, -.44, .22)], .026, "noce", 6)
        for s in (-1, 1):
            Tu(c, [(s * .56, -.20, .10), (s * .56, -.20, z + .60)], .020, "noce", 6)
        P = [(.56 * (i / 5 - 1), -.20, z + .57 - .13 * math.sin(math.pi * i / 10)) for i in range(11)]
        Tu(c, P, .009, "noce", 4, False)
        for i in (1, 3, 5, 7, 9):
            x, y, zz = P[i]
            To(c, [(-.105, .025), (-.095, .042), (-.055, .052), (-.020, .040), (-.010, .020)], luminoso_nome("sole") if i % 4 == 1 else luminoso_nome("arancia", .6), 8, T((x, y, zz)))
            To(c, [(-.012, .024), (.004, .024)], "ottone", 7, T((x, y, zz)), cont=False)
    return c


FORO_CAMPANILE = (0, -.13, .58)


def luna():
    """Luna sottile che dorme, alta 1,2."""
    c = Costruttore()
    n = 14
    fuori = [(.55 * math.cos(rad(a)), .55 * math.sin(rad(a))) for a in [62 + (298 - 62) * i / (2 * n) for i in range(2 * n + 1)]]
    a0, b0 = Vector(fuori[-1]), Vector(fuori[0])
    # il bordo interno passa per le due punte
    dentro = []
    cx = .30
    R = math.hypot(b0.x - cx, b0.y)
    g0 = math.degrees(math.atan2(b0.y, b0.x - cx))
    for i in range(1, 2 * n):
        a = 360 - g0 - (360 - 2 * g0) * i / (2 * n)
        dentro.append((cx + R * math.cos(rad(a)), R * math.sin(rad(a))))
    M = T((.20, 0, .56)) @ Ry(-14)
    pannello(c, fuori + dentro, .07, .14, luminoso("luna", .35), M=M)
    H = ("piano", -.07)
    tratto(c, H, arco(-.30, .10, .060, .045, 200, 340, 7), .013, M=M)
    tratto(c, H, arco(-.27, -.16, .055, .045, 200, 330, 7), .012, M=M)
    decal(c, H, ellisse(.050, .034, 10), -.375, -.035, "formaggio", .004, M=M)
    c.appoggia()
    return c


def stella():
    """La stella del posto che non è scritto, larga 0,5."""
    c = Costruttore()
    P = []
    for i in range(10):
        r = .27 if i % 2 == 0 else .145
        a = rad(90 + 36 * i)
        P.append((r * math.cos(a), r * math.sin(a)))
    v = [(0, -.085, .0)] + [(x, 0, z) for x, z in P] + [(0, .085, 0)]
    f = [[0, 1 + (i + 1) % 10, 1 + i] for i in range(10)] + [[11, 1 + i, 1 + (i + 1) % 10] for i in range(10)]
    c.aggiungi(v, f, mat(luminoso_nome("oro", .5)), M=T((0, 0, .27)))
    H = ("piano", -.066)
    occhi(c, H, 0, .285, .050, .75, "felici")
    bocca(c, H, 0, .225, .65, "sorriso")
    c.appoggia()
    return c


def carta(w=3.2, h=4.6):
    """Carta del mare in pergamena con cornice laccata; vuota al centro, per le isole e le rotte. Origine alla base."""
    c = Costruttore()
    rnd = random.Random(9)
    M = T((0, 0, h / 2))
    pannello(c, arrotondato(w, h, .10, 4), .10, .08, "lacca", M=M)
    pannello(c, arrotondato(w - .16, h - .16, .07, 4), .02, .03, "ottone", False, M=M)
    a, b = (w - .24) / 2, (h - .24) / 2
    P = []
    for (x0, z0), (x1, z1) in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))):
        n = max(4, round(math.hypot(x1 - x0, z1 - z0) / .22))
        for i in range(n):
            t = i / n
            j = rnd.uniform(0, .030)
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            P.append((x * (1 - j / max(a, .1)), z * (1 - j / max(b, .1))))
    pannello(c, P, -.01, .02, "pergamena", False, M=M)
    pannello(c, [(x * (1 - .10 / a), z * (1 - .10 / b)) for x, z in P[::1]], -.028, .008, "avorio_2", False, M=M)
    pannello(c, [(x * (1 - .125 / a), z * (1 - .125 / b)) for x, z in P[::1]], -.034, .006, "pergamena", False, M=M)
    y = -.045
    for r in range(int(h / .62)):                                            # ondine stampate, chiare
        z = -b + .42 + r * .62
        for i in range(int(w / .55)):
            x = -a + .42 + i * .62 + (.31 if r % 2 else 0)
            if abs(x) > a - .28 or z > b - .25 or (x > a - .95 and z < -b + .95):
                continue
            Tu(c, [(x - .10, y, z), (x - .05, y, z + .028), (x, y, z), (x + .05, y, z + .028), (x + .10, y, z)], .009, "avorio_2", 4, False, M=M)
    # rosa dei venti in basso a destra
    R = M @ T((a - .52, y, -b + .52))
    An(c, 0, 0, 0, .27, .014, "rame", 24, 5, cont=False, M=R)
    for i in range(8):
        L = .33 if i % 2 == 0 else .20
        for s, col in ((-1, "lacca" if i % 2 == 0 else "giacca"), (1, "lacca_scura" if i % 2 == 0 else "giacca_2")):
            pannello(c, [(0, 0), (s * .055, .075), (0, L)], 0, .012, col, False, M=R @ Ry(45 * i))
    E(c, 0, -.015, 0, .035, .015, .035, "ottone", seg=9, an=5, cont=False, M=R)
    for sx in (-1, 1):
        for sz in (-1, 1):
            E(c, sx * (w / 2 - .09), -.03, sz * (h / 2 - .09), .085, .035, .085, "ottone", seg=10, an=6, M=M)
    return c


def mano():
    """Mano di chi gioca, per la lezione: l'indice punta in alto e l'origine è la punta del dito (il buco ci sta sopra)."""
    c = Costruttore()
    p = "pelle_3"
    Tu(c, [(.0, 0, -.045), (.012, 0, -.20), (.03, .0, -.36)], [.050, .058, .064], p, 9)
    E(c, 0, -.004, -.050, .050, .050, .050, p, seg=9, an=7, cont=False)
    E(c, .085, 0, -.46, .165, .075, .150, p, seg=12, an=9)
    for i, (x, z) in enumerate(((.115, -.345), (.185, -.375), (.240, -.430))):
        Tu(c, [(x, .0, z - .06), (x + .004, -.075, z - .01), (x - .006, -.105, z - .085), (x - .02, -.07, z - .14)], [.046, .048, .044, .036], p, 8)
    Tu(c, [(-.045, -.02, -.50), (-.09, -.075, -.42), (.02, -.115, -.385)], [.056, .050, .040], p, 8)
    pannello(c, ellisse(.026, .034, 9, x=.002, z=-.052), -.040, .012, "rosa_2", False)
    To(c, [(-.72, .125), (-.60, .130), (-.585, .145), (-.56, .145), (-.55, .12)], lambda j, i: "avorio" if j >= 1 else "giacca", 12, T((.095, 0, 0)) @ Sc(1, .75, 1))
    To(c, [(-1.10, .150), (-.62, .135)], "giacca", 12, T((.105, 0, 0)) @ Sc(1, .75, 1))
    return c


# --- piccole cose che nel gioco disegna il canvas: servono alla scena ---
def moneta(g=0):
    c = Costruttore()
    To(c, [(-.012, .062), (.012, .062)], luminoso_nome("oro", .3), 12, Rz(g) @ Rx(82))
    An(c, 0, -.014, 0, .040, .008, "formaggio_2", 12, 4, cont=False, M=Rz(g))
    return c


def nota(tipo=0):
    c = Costruttore()
    m = luminoso_nome("avorio", .4)
    E(c, 0, 0, 0, .050, .025, .036, m, seg=9, an=6, R=Ry(-20))
    Tu(c, [(.042, 0, .01), (.042, 0, .19)], .013, m, 5)
    if tipo:
        E(c, .15, 0, .02, .050, .025, .036, m, seg=9, an=6, R=Ry(-20))
        Tu(c, [(.192, 0, .03), (.192, 0, .21)], .013, m, 5)
        pannello(c, [(.030, .16), (.205, .18), (.205, .225), (.030, .205)], .013, .026, m)
    else:
        stoffa(c, [(.042, 0, .185), (.085, 0, .155), (.105, 0, .10)], [.022, .022, .008], [m], .6, 5, 2)
    return c


def goccia(r=.04):
    c = Costruttore()
    To(c, [(-r, 0), (-r * .8, r * .6), (-r * .2, r * .85), (r * .5, r * .5), (r * 1.5, 0)], "vetro_chiaro", 8)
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

def _luci(forza=1.0):
    luce("principale", 2.4 * forza, "#FFF1DC", direzione=(0.50, 0.95, -0.80), ang=7)
    luce("riempimento", 0.55 * forza, "#D5ECF5", direzione=(-0.7, 0.8, -0.25), ang=35)


def luci_nave(verso="verticale", M=I4, forza=1.0):
    """Le luci dei ponti: lanterna calda in sottocoperta, verde acqua in stiva. Da accendere insieme al sole di _luci()."""
    zs, zm, zc, _ = PIANI[verso]
    l = largo(verso, zm)[1] * .55
    for x, y, z, col, w in ((-l, -.35, zm + .62, "#FFC477", 9), (l, -.35, zm + .62, "#FFC477", 9), (-l * .9, -.40, zs + .50, "#BFF0D2", 6.5), (l * .9, -.40, zs + .50, "#BFF0D2", 6.5)):
        ld = bpy.data.lights.new("ponte", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = w * forza, lineare(col)[:3], .30
        ob = bpy.data.objects.new("ponte", ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = M @ Vector((x, y, z))


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, visti come nel gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E8EDF6", 0.62)
    L = 13.0
    bg = Costruttore()
    pannello(bg, ret(-20, 35, -20, 35), 1.8, .1, luminoso_colore("#C3D0D4"), False)
    oggetto(bg.mesh("vetrina"))

    def riga(z, pezzi, x0=.22, x1=L - .22):
        """Mette in fila i pezzi (Costruttore o pila di Costruttori, scala) con gli spazi uguali; z è la base della riga."""
        conti = []
        for voce in pezzi:
            pila, k = (voce[0] if isinstance(voce[0], list) else [voce[0]]), voce[1]
            pila = [pronto(q) for q in pila]
            conti.append((pila, k, max(max(p[0] for p in q.v) - min(p[0] for p in q.v) for q in pila) * k))
        vuoto = (x1 - x0 - sum(w for _, _, w in conti)) / max(1, len(conti) - 1)
        if vuoto < .04:
            print("ATTENZIONE: riga stretta", z, round(vuoto, 3))
        x = x0
        for pila, k, w in conti:
            zz = z
            for q in pila:
                xs, zs = [p[0] for p in q.v], [p[2] for p in q.v]
                oggetto(q.mesh("m"), T((x + w / 2, 0, zz)) @ Sc(k, k, k) @ Rx(INCLINA) @ T((-(max(xs) + min(xs)) / 2, 0, -min(zs))))
                zz += (max(zs) - min(zs)) * k + .10
            x += w + vuoto

    # 1. le due navi, le vele, il mare, la carta
    riga(9.92, [(nave("verticale"), .70), (nave("orizzontale"), .74), ([vela("vuoto"), vela("pieno")], .80), ([onda(3, .75), onda(2, .75), onda(1, .75)], .60), (carta(), .60)])
    # 2. i posti: prima pieni e poi vuoti
    P = [p for p in POSTI if p not in ("vela", "formaggio")]
    riga(8.90, [(formaggio(1), .92), (formaggio(2), .92)] + [(posto(p, "pieno"), .92) for p in P] + [(pompa(1), .92)])
    riga(7.86, [(formaggio(3), .92)] + [(posto(p, "vuoto"), .92) for p in P] + [(pompa(2), .92), (mano(), .85)])
    # 3. i buchi
    riga(6.86, [(buco(m, b), .93) for m in ("piccolo", "grande") for b in BORDI + [None]] + [([bandierina("lacca"), stella()], .95), (bandierine(4), .80)])
    # 4. l'equipaggio
    riga(5.60, [(capitana(p), 1.0) for p in ("comanda", "stupita", "monete")] + [(marinaio(i, "canta"), 1.0) for i in range(3)] + [(marinaio(i, "canta", "imbronciata"), 1.0) for i in range(3)]
         + [(marinaio(1, "pompa", fase=1), 1.0), (marinaio(0, "pompa", fase=1), 1.0), (marinaio(2, "pompa", fase=2), 1.0), ([marinaio(1, "dorme"), marinaio(0, "dorme")], .92), (marinaio(2, "dorme"), .92)])
    # 5. bestiole e nuvole
    riga(3.76, [(picchio("fermo"), 1.1), (picchio("becca"), 1.1), ([topo(2), topo(1)], 1.05), (gallina(), 1.05), (gabbiano(), 1.1), (nuvola("nera"), 1.0), (nuvola("nera", True), 1.0), (nuvola("rosa"), 1.0), (nuvola("rosa", True), 1.0), (luna(), 1.0), (mongolfiera(), 1.0)])
    # 6. chi passa in mare
    riga(2.05, [(balena("raffreddata"), 1.0), (balena("contenta"), 1.0), (pirati("feroce"), 1.04), (pirati("smemorato"), 1.04), (scoglio(), 1.12), (gorgo(), 1.05)])
    # 7. le isole
    riga(.20, [(isola(n), 1.06) for n in ISOLE])
    _luci()
    for M, v in ((T((.22 + 1.71 * .70, 0, 9.97)) @ Sc(.7, .7, .7), "verticale"), (T((4.90, 0, 9.97)) @ Sc(.74, .74, .74), "orizzontale")):
        luci_nave(v, M, .75)
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Il buco staccato dalla stiva è in mano, sopra il dito, e sta per finire nell'organetto che si è acceso. Un altro buco
    fa ancora entrare acqua; quello nella botte fa cantare, quello nel tascone fa piovere monete, quello nella nuvola il sole."""
    sc = svuota_scena()
    mondo(sc, "#D6ECEE", 0.60)

    def metti(c, x, y, z, k=1.0, contorno=True, R=I4, ombra=True):
        ob = oggetto((pronto(c) if contorno else c).mesh("m"), T((x, y, z)) @ R @ Sc(k, k, k))
        ob.visible_shadow = ombra
        return ob

    # cielo a fasce, nuvolette lontane, mare a strisce
    fondo = Costruttore()
    for z0, z1, col in ((-3, 2.75, "#DDEFD9"), (2.75, 3.55, "#C6E6DA"), (3.55, 4.35, "#ABDAD3"), (4.35, 9, "#8FCCCB")):
        pannello(fondo, ret(-6, 6, z0, z1), 6.0 - z0 * .01, .1, luminoso_colore(col), False)
    oggetto(fondo.mesh("cielo")).visible_shadow = False
    lontane = Costruttore()
    for x, z, k in ((1.35, 3.55, .8), (-.2, 5.02, .9), (-1.6, 3.35, .7)):
        for dx, dz, r in ((-.24, 0, .13), (0, .05, .20), (.24, 0, .15), (.0, -.04, .16)):
            E(lontane, x + dx * k, 5.3, z + dz * k, r * k * 1.3, .05, r * k, "avorio", seg=12, an=8, cont=False)
    metti(lontane, 0, 0, 0, contorno=False, ombra=False)
    for n, x, y, cima in ((1, 0, 3.6, 2.12), (2, .2, 2.4, 1.55), (3, 0, 1.6, .85)):
        for s in (-1, 0, 1):
            metti(onda(n, 2.0), x + s * ONDA_L, y, cima - 2.0, contorno=False, ombra=False)
    metti(isola("campanile"), 1.42, 4.4, 1.92, .62)

    # la nave
    metti(nave("verticale"), 0, 0, 0)
    X = POSTI_NAVE["verticale"]
    metti(vela("pieno"), X["vela"][0], .52, X["vela"][1])
    metti(bandierine(3, 2.7), .02, .30, 4.38)

    def al_posto(c, nome, x=None, k=1.0, R=I4, y=Y_POSTI):
        px, pz = X[nome]
        px = px if x is None else x
        metti(c, px, y, pz, k, R=R)
        f = Vector(FORO[nome]) * k
        return Vector((px, y, pz)) + f

    p = al_posto(botte("pieno"), "botte", -1.13, .90, y=.33)               # un filo più piccoli: stanno sotto il ponte senza tagli
    metti(buco("piccolo", "legno"), *p, .95)
    metti(marinaio(2, "canta"), -.50, .28, 1.17, .88)
    al_posto(cannone("pieno"), "cannone", -1.13, .78)
    # la capitana col buco nel tascone
    metti(capitana("monete"), -.34, .32, 2.14)
    metti(buco("piccolo", "stoffa"), -.34 + .165, .32 - .285, 2.14 + .19, .86)
    for x, y, z, g in ((-.10, -.10, 2.14, 10), (-.22, -.14, 2.06, -30), (-.03, -.16, 1.98, 40), (-.16, -.16, 1.90, -12)):
        metti(moneta(g), x, y, z, .95)
    # il marinaio alla pompa
    metti(pompa(1), 1.06, .36, 2.14)
    metti(marinaio(1, "pompa", fase=1), 1.06 - A_POMPA, .36, 2.14)
    # l'organetto acceso: è qui che il buco sta per andare
    ox, oz = 1.09, 1.17
    metti(organetto("pieno"), ox, .36, oz)
    alone = Costruttore()
    for i in range(16):                                                     # raggi corti e un disco chiaro dietro
        a = rad(22.5 * i)
        r = .50 if i % 2 else .56
        pannello(alone, [(.36 * math.cos(a - .10), .33 * math.sin(a - .10)), (r * math.cos(a), r * .82 * math.sin(a)), (.36 * math.cos(a + .10), .33 * math.sin(a + .10))], .012, .01, luminoso_colore("#FFD95E"), False)
    pannello(alone, ellisse(.43, .37, 32), 0, .012, luminoso_colore("#FFD95E"), False)
    pannello(alone, ellisse(.39, .33, 32), -.012, .008, luminoso_colore("#FFF0B0"), False)
    metti(alone, ox, .66, oz + .38, contorno=False, ombra=False)
    # la stiva: formaggio col suo buco, topo, la falla, l'acqua
    fo = formaggio(1)
    metti(fo, -.98, .42, .28, .86)
    metti(buco("piccolo", "formaggio"), -.98, .42 - .30, .28 + .23, .92)
    metti(topo(1), -.98, .42, .28 + .47 * .86, .82)
    fx, fz = -.22, .70
    metti(buco("piccolo", "legno"), fx, FONDO - .10, fz)
    liv = .46
    acqua = Costruttore()
    l, r = largo("verticale", liv)
    P = [q for q in profilo_nave("verticale", True) if q[1] < liv]
    onde_ = [(l + (r - l) * i / 24, liv + .016 * math.sin(i * 1.9)) for i in range(25)]
    pannello(acqua, onde_ + list(reversed(P)), -.012, .04, velato("vetro_chiaro", .52), False)
    metti(acqua, 0, 0, 0, contorno=False, ombra=False)
    cresta = Costruttore()
    Tu(cresta, [(x, .02, z) for x, z in onde_], .012, "schiuma", 5, False)
    # lo zampillo che entra dalla falla
    getto = [(fx, .66, fz - .02), (fx + .06, .46, fz + .0), (fx + .12, .26, fz - .10), (fx + .15, .14, liv - .02)]
    stoffa(cresta, getto, [.085, .080, .075, .095], ["vetro_chiaro"], 1, 9, 4, cont=False)
    stoffa(cresta, [(x - .02, y - .06, z + .02) for x, y, z in getto], [.028, .030, .026, .030], ["schiuma"], 1, 6, 4, cont=False)
    for dx, dz, q in ((-.12, .03, .050), (.0, .05, .060), (.12, .04, .052), (.20, .01, .036), (-.20, .0, .034)):
        E(cresta, fx + .15 + dx, .05, liv + dz, q * 1.2, q, q, "schiuma", seg=8, an=6, cont=False)
    metti(cresta, 0, 0, 0, contorno=False, ombra=False)
    for x, z, k in ((fx + .36, liv + .17, 1.0), (fx - .13, liv + .15, .8)):
        metti(goccia(.042), x, -.02, z, k, ombra=False)
    # note che escono dalla botte
    for x, z, t, k, g in ((-1.36, 1.98, 1, .80, 8), (-.80, 1.92, 0, .85, -8), (.02, 1.70, 1, .80, 10), (-1.45, 1.50, 0, .70, 0)):
        metti(nota(t), x, -.14, z - .06, k, R=Ry(g), ombra=False)
    # il buco in mano, sopra il dito, e la strada che ha fatto
    hx, hz = .42, 1.60
    metti(buco("piccolo", None), hx, -.75, hz, 1.12, ombra=False)
    metti(mano(), hx + .02, -.75, hz - .23, 1.10, R=Ry(-24), ombra=False)
    sx, sz = .37, .62
    segno = Costruttore()
    for i in range(12):                                                     # il posto da cui è stato staccato: legno sano, tratteggiato
        a = rad(30 * i)
        b = rad(30 * i + 16)
        Tu(segno, [(sx + .19 * math.cos(a), FONDO - .12, sz + .175 * math.sin(a)), (sx + .19 * math.cos(b), FONDO - .12, sz + .175 * math.sin(b))], .016, luminoso("avorio", .7), 5, False)
    for i in range(5):                                                      # la strada che ha fatto: dalla stiva alla mano
        t = i / 4
        E(segno, .27 - .11 * math.sin(math.pi * t), -.60, .90 + .50 * t, .030, .030, .030, luminoso_nome("oro", .8), seg=8, an=6)
    metti(segno, 0, 0, 0, ombra=False)
    # cielo: la nuvola nera bucata, la mongolfiera, il gabbiano; davanti, l'ultima striscia di mare
    metti(nuvola("nera", True, 2.02), -1.02, -.10, 2.82, 1.0, ombra=False)
    metti(mongolfiera(), 1.22, 1.6, 3.98, .82, ombra=False)
    metti(gabbiano(), .22, 1.2, 4.62, .80, ombra=False)
    for n, x, y, cima in ((2, .5, -.45, .10), (3, 0, -.75, -.22)):
        for s in (-1, 0, 1):
            metti(onda(n, 2.0), x + s * ONDA_L, y, cima - 2.0, contorno=False, ombra=False)
    _luci(.95)
    luci_nave("verticale", I4, 1.0)
    a = rad(INCLINA)
    g = Vector((0, 0, 2.36))
    camera(sc, g + Vector((0, -30 * math.cos(a), 30 * math.sin(a))), g, orto=6.40)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


NOMI_MARINAI = ["berretto", "cerata", "basco"]


def cataloghi():
    """Nome del file .glb -> funzione che dà il modello."""
    out = {"nave-" + v: lambda v=v: nave(v) for v in PIANI}
    out["vela-gonfia"], out["vela-floscia"] = lambda: vela("pieno"), lambda: vela("vuoto")
    for f in (1, 2):
        out["pompa-%d" % f] = lambda f=f: pompa(f)
    out["bandierine"] = lambda: bandierine()
    out["bandierina"] = lambda: bandierina()
    for m in RAGGIO:
        for b in BORDI:
            out["buco-%s-%s" % (m, b)] = lambda m=m, b=b: buco(m, b)
        out["buco-%s-in-mano" % m] = lambda m=m: buco(m, None)
    for i in (1, 2, 3):
        out["formaggio-%d" % i] = lambda i=i: formaggio(i)
    for p in POSTI:
        if p not in ("formaggio", "vela"):
            for s in ("pieno", "vuoto"):
                out["%s-%s" % (p, s)] = lambda p=p, s=s: posto(p, s)
    for p in ("comanda", "stupita", "monete"):
        out["capitana-" + p] = lambda p=p: capitana(p)
    for i, n in enumerate(NOMI_MARINAI):
        out["marinaio-%s-pompa-1" % n] = lambda i=i: marinaio(i, "pompa", fase=1)
        out["marinaio-%s-pompa-2" % n] = lambda i=i: marinaio(i, "pompa", fase=2)
        out["marinaio-%s-canta" % n] = lambda i=i: marinaio(i, "canta")
        out["marinaio-%s-dorme" % n] = lambda i=i: marinaio(i, "dorme")
        out["marinaio-%s-imbronciato" % n] = lambda i=i: marinaio(i, "canta", "imbronciata")
    out["picchio-fermo"], out["picchio-becca"] = lambda: picchio("fermo"), lambda: picchio("becca")
    out["topo-1"], out["topo-2"], out["gallina"] = lambda: topo(1), lambda: topo(2), gallina
    out["balena-raffreddata"], out["balena-contenta"] = lambda: balena("raffreddata"), lambda: balena("contenta")
    out["pirati-feroce"], out["pirati-smemorato"] = lambda: pirati("feroce"), lambda: pirati("smemorato")
    out["mongolfiera"], out["gabbiano"] = mongolfiera, gabbiano
    for i in ONDE:
        out["onda-%d" % i] = lambda i=i: onda(i)
    for col in ("nera", "rosa"):
        out["nuvola-" + col] = lambda col=col: nuvola(col)
        out["nuvola-%s-bucata" % col] = lambda col=col: nuvola(col, True)
    out["scoglio"], out["gorgo"], out["luna"], out["stella"], out["carta-del-mare"], out["mano"] = scoglio, gorgo, luna, stella, carta, mano
    out.update({"isola-" + n: lambda n=n: isola(n) for n in ISOLE})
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
