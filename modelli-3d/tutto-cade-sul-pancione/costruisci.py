"""
Tutto Cade sul Pancione - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il cielo si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera guarda da -Y. 1 unità = 56,25 punti
del canvas, cioè lo schermo verticale 360 x 640 è 6,4 x 11,38. Chi sta seduto e gli oggetti in piedi si inclinano
di VISTA (12 gradi) verso la camera, così si vede un po' il sopra.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
  Ghiro
    ghiro(posa)            planata | palla | seduto | gonfio. In planata va verso il BASSO dello schermo (-Z): così il
                           muso si vede dritto quando il giù è in basso, e il canvas lo ruota. Origine nel punto di rotazione.
    coda(posa)             dritta | curva: origine nell'attaccatura, si allunga verso +Z
    guance(n)              1, 2, 3: ritaglio da sovrapporre alla testa, origine nel centro della testa
    ANCORE_GHIRO[posa]     {"testa": Matrix, "coda": Matrix}: dove montare guance e coda
  Animali (NOMI)           origine sul cuscino, nel punto dove si siedono; il peso li fa crescere solo nella pancia
    corpo(nome) pancia(nome) mano(nome) piede(nome) testa(nome, faccia)      FACCE = fame, sazio, dorme, sorpresa
    gobba()                secondo pezzo del cammello; proboscide(posa) giu | alzata, stessa origine della testa
    linguetta()            avviso del pitone, stessa origine della testa
    raggio(peso)           raggio della pancia: l'AREA cresce come il numero scritto sopra
    montaggio(nome, peso)  -> [(pezzo, Matrix)]: dove vanno corpo, pancia, mani, piedi e testa a quel peso
    animale(nome, peso, faccia) -> [(nome pezzo, Costruttore, Matrix)], tutto montato
    pancia() ha raggio 1: la si ingrandisce di raggio(peso); il numero va nel tondo crema al centro
  Cielo                    cuscino(tono, acceso) con la seduta a SEDUTA; impronta(); tana(); luna(faccia); fondo(verso)
  DETTAGLIO[0]             1 per render e sprite; esporta_tutto() lo abbassa file per file, così ogni .glb sta sotto i 5000 triangoli
  Cose che cadono          CADENTI: ghianda, biscotto, riccio, goccia, uovo, sedia, ombrellone, teiera, tazza, stellina;
                           origine nel centro (il canvas le ruota); alone(r, colore) è solo per i render, nel gioco lo fa il canvas

Il viola gelido con le punte bianche è solo dei ricci. Stile: forme gonfie e lisce, palette «Luna park nel buio»,
contorno prugna scurissimo (Solidify a normali invertite).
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
# Palette «Luna park nel buio»
COL = {
    "prugna": "#2C1840", "melanzana": "#4A2560", "lilla": "#B59AD8", "oro": "#FFC247", "burro": "#FFE9B0", "biscotto": "#E2A25F",
    "confetto": "#EE8FB0", "smeraldo": "#21B58A", "celeste": "#8FE0F2", "crema": "#FFF0DA",
    "riccio": "#7F5BD6", "riccio_scuro": "#5637A8", "punta": "#FFFFFF",                      # solo per i ricci
    # ghiro
    "perla": "#C9C3CF", "perla_2": "#A79FB2", "perla_3": "#E2DDE6", "orecchio": "#F4A9B8", "nero": "#1C1226", "foglia": "#7CC65C", "foglia_2": "#559E43",
    # animali
    "orsa": "#9A5F3C", "orsa_2": "#C08A5E", "oca": "#FFF8EC", "oca_2": "#E9DDD0", "becco": "#FF9A3D", "becco_2": "#E37B25",
    "tricheco": "#6E8FB5", "tricheco_2": "#A9C1DB", "colibri": "#21B58A", "colibri_2": "#7FE0BE", "colibri_3": "#138266",
    "cammello": "#E0B071", "cammello_2": "#F1D3A2", "cammello_3": "#B07C45", "pitone": "#9CCB3B", "pitone_2": "#D6EB8E", "pitone_3": "#5E9130",
    "elefantina": "#EE8FB0", "elefantina_2": "#FBC3D4", "elefantina_3": "#D96C93",
    # comuni
    "bianco": "#FFFFFF", "guancia": "#FF7F8E", "bocca": "#6B1F3A", "lingua": "#FF7C93", "inchiostro": "#2A1530", "contorno": "#170B24",
    "marrone": "#8A5232", "marrone_2": "#6B3D28", "cioccolato": "#5A2F24", "corallo": "#F2654F", "legno": "#A8683F", "legno_2": "#7B4730",
    "legno_chiaro": "#EBC48C", "legno_chiaro_2": "#CC9A60", "finestra": "#FFD98A", "lilla_2": "#C99AD0", "lilla_3": "#9E9FE0", "lilla_scuro": "#8E72B8", "lilla_acceso": "#CDB2EE",
    "burro_2": "#EBCB84", "perlato": "#FFF6EE", "perlato_2": "#F3D9D6", "porta": "#D9583F", "nuvola": "#3C2153", "nuvola_2": "#472861", "filo": "#6E4A86",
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
        self.v, self.f, self.m, self.mats, self.bordo, self.liscio = [], [], [], [], [], []

    def aggiungi(self, verts, facce, mat, M=None, contorno=True, liscio=False):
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
            self.liscio.append(liscio and len(fa) <= 4)
        return o

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore (con i suoi materiali e i flag di contorno)."""
        o = len(self.v)
        for p in altro.v:
            self.v.append(tuple(M @ Vector(p)) if M is not None else tuple(p))
        for fa, mi, b, li in zip(altro.f, altro.m, altro.bordo, altro.liscio):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mat))
            self.bordo.append(b)
            self.liscio.append(li)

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
        for p, mi, li in zip(me.polygons, self.m, self.liscio):
            p.material_index = mi
            p.use_smooth = li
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
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
_BLOCCHI = [0]
I4 = Matrix.Identity(4)
SPESS = 0.020          # spessore del contorno: poco più di un punto del canvas
VISTA = Rx(12)         # chi sta in piedi o seduto si inclina così verso la camera


DETTAGLIO = [1.0]      # 1 = pieno (render e sprite); i .glb lo abbassano quanto basta per stare sotto LIMITE triangoli
LIMITE = 5000


def lati_(n, minimo=5):
    """Quanti lati dare a una forma tonda, secondo il dettaglio."""
    return n if DETTAGLIO[0] >= 1 else max(min(n, minimo), round(n * DETTAGLIO[0]))


def blocco(sx, sy, sz, b=0.03):
    """Parallelepipedo smussato, centrato nell'origine. Ogni blocco è più piccolo del precedente di qualche
    decimo di millimetro: due facce esattamente sullo stesso piano in Cycles verrebbero nere."""
    _BLOCCHI[0] = (_BLOCCHI[0] + 1) % 11
    d = 0.0004 * _BLOCCHI[0]
    sx, sy, sz = sx - d, sy - d, sz - d
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    return da_bm(bm)


FINITURE = {"oro": (0.22, 0.25), "nero": (0.12, 0.0), "celeste": (0.15, 0.0), "perlato": (0.18, 0.0), "crema": (0.6, 0.0),
            "inchiostro": (0.5, 0.0), "bocca": (0.7, 0.0), "bianco": (0.35, 0.0), "riccio": (0.35, 0.0), "biscotto": (0.7, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette: feltro appena lucido, salvo le eccezioni."""
    r, m = FINITURE.get(nome, (0.48, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (lampadine, finestra, ghianda, luna)."""
    k = nome + "_luce_%d" % round(forza * 100)
    if k not in _MAT:                                                   # più luce propria, meno luce presa dalle altre: non si brucia
        m = materiale(k, nome, rough=.35, emis=forza)
        b = lineare(nome)
        m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*(q * max(.12, 1 - .7 * forza) for q in b[:3]), 1)
    return _MAT[k]


def _m(col):
    return mat(col) if isinstance(col, str) else col


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        c.contorna(getattr(c, "spess", spess))
        c.contornato = True
    return c


def E(c, x, y, z, rx, ry, rz, col, R=I4, seg=12, an=8, cont=True, M=I4):
    """Ellissoide liscio."""
    c.aggiungi(*sfera(lati_(seg, 6), lati_(an, 4)), _m(col), M=M @ T((x, y, z)) @ R @ Sc(rx, ry, rz), contorno=cont, liscio=True)


def Tu(c, pti, r, col, lati=7, cont=True, M=I4, piatto=1.0):
    """Tubetto lungo una polilinea."""
    c.aggiungi(*tubo(pti, r, lati_(lati, 4), piatto), _m(col), M=M, contorno=cont, liscio=True)


def B(c, x, y, z, sx, sy, sz, col, b=0.02, R=I4, cont=True, M=I4):
    """Blocco smussato con il centro in (x, y, z)."""
    c.aggiungi(*blocco(sx, sy, sz, b), _m(col), M=M @ T((x, y, z)) @ R, contorno=cont)


def To(c, profilo, seg, col, M=I4, cont=True, liscio=True, sfasa=.5):
    """Solido di rotazione attorno a z."""
    c.aggiungi(*tornio(profilo, lati_(seg, 6), sfasa), _m(col), M=M, contorno=cont, liscio=liscio)


def lastra(c, poli, y, spess, col, cont=False, M=I4):
    """Poligono (x, z) spesso, visto di fronte: faccia davanti in y, dietro in y + spess. Regge anche i contorni concavi."""
    bm = bmesh.new()
    a = [bm.verts.new((p[0], y, p[1])) for p in poli]
    b = [bm.verts.new((p[0], y + spess, p[1])) for p in poli]
    n = len(poli)
    area = sum(poli[i][0] * poli[(i + 1) % n][1] - poli[(i + 1) % n][0] * poli[i][1] for i in range(n))
    if area < 0:
        a.reverse(), b.reverse()
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([a[i], b[i], b[j], a[j]])
    bm.normal_update()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    c.aggiungi(*da_bm(bm, False), _m(col), M=M, contorno=cont)


def ret(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ellisse(rx, rz, n=12, a0=0.0, a1=360.0, x=0.0, z=0.0):
    giro = abs(a1 - a0) >= 359.9
    n = lati_(n, 7) if giro else n
    k = n if giro else n - 1
    return [(x + rx * math.cos(rad(a0 + (a1 - a0) * i / k)), z + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)


def stella(r, punte=5, q=.45, gira=90):
    return [((r if i % 2 == 0 else r * q) * math.cos(rad(gira + 180 * i / punte)), (r if i % 2 == 0 else r * q) * math.sin(rad(gira + 180 * i / punte))) for i in range(2 * punte)]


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


def morbido(c, pti, raggi, colori, piatto=1.0, lati=10, n=4, passo=1, cont=True, M=I4):
    """Pezzo di corpo morbido lungo una curva con le punte tonde, a strisce di «passo» anelli se i colori sono più di uno."""
    lati, n = lati_(lati, 6), lati_(n, 2)
    p, r = liscia(pti, raggi, n)
    for capo, d in ((0, 1), (-1, -1)):                          # punta tonda: due anelli che si stringono
        u = (p[capo] - p[capo + d]).normalized() * r[capo]
        a, b = (p[capo] + u * .55, r[capo] * .80), (p[capo] + u * .92, r[capo] * .34)
        if capo == 0:
            p, r = [b[0], a[0]] + p, [b[1], a[1]] + r
        else:
            p, r = p + [a[0], b[0]], r + [a[1], b[1]]
    colori = [colori] if isinstance(colori, str) else colori
    v, f = tubo(p, r, lati, piatto)
    base = c.aggiungi(v, [], _m(colori[0]), M=M)
    for i, fa in enumerate(f):
        m = _m(colori[(min(i // lati, len(p) - 2) // passo) % len(colori)])
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + k for k in fa]), c.m.append(c.mats.index(m)), c.bordo.append(cont), c.liscio.append(True)


# --- superfici su cui si appoggiano i lineamenti (disegnati di fronte):
#     ("sfera", cx, cy, cz, rx, ry, rz), ("cilindro", r) attorno a z, oppure ("piano", y) ---
def sup(H, x, z, h=0.0):
    """Punto della superficie davanti (x, z), staccato di h lungo la normale."""
    if H[0] == "piano":
        return Vector((x, H[1] - h, z))
    if H[0] == "cilindro":
        x = max(-.97 * H[1], min(.97 * H[1], x))
        n = Vector((x, -math.sqrt(H[1] ** 2 - x * x), 0)) / H[1]
        return n * (H[1] + h) + Vector((0, 0, z))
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
    if sum(poli[i][0] * poli[(i + 1) % len(poli)][1] - poli[(i + 1) % len(poli)][0] * poli[i][1] for i in range(len(poli))) < 0:
        poli = list(reversed(poli))
    n = len(poli)
    mu, mv = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    v, f = [sup(H, x + mu, z + mv, h)], []
    for k in anelli:
        v += [sup(H, x + mu + (p[0] - mu) * k, z + mv + (p[1] - mv) * k, h) for p in poli]
    f += [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for a in range(len(anelli) - 1):
        o = 1 + a * n
        f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, _m(col), M=M, contorno=False, liscio=True)
    giro = v[-n:] + [sup(H, x + p[0], z + p[1], -0.02) for p in poli]    # il bordo ha vertici suoi, così lo spigolo resta netto
    c.aggiungi(giro, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], _m(col), M=M, contorno=False)


def tratto(c, H, pti, r, col="inchiostro", h=0.008, M=I4, lati=6):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati_(lati, 3)), _m(col), M=M, contorno=False, liscio=True)


# ---------------------------------------------------------------------------
# IL GHIRO: alto 0,9, pelo grigio perla, zaino a foglia. Le guance sono un ritaglio a parte.
# ---------------------------------------------------------------------------
POSE_GHIRO = ["planata", "palla", "seduto", "gonfio"]
POSE_CODA = ["dritta", "curva"]
ANCORE_GHIRO = {
    "planata": {"testa": T((0, -.20, -.23)) @ Rx(-8), "coda": T((0, .06, .42))},
    "palla": {"testa": T((0, -.13, .02)) @ Rx(14), "coda": T((.30, .02, -.16)) @ Ry(20) @ Sc(-1, 1, 1)},
    "seduto": {"testa": T((0, -.04, .60)), "coda": T((.20, .16, .10)) @ Ry(48)},
    "gonfio": {"testa": T((0, -.30, .98)) @ Rx(8), "coda": T((.42, .25, .30)) @ Ry(62)},
}
HG = ("sfera", 0, 0, 0, .275, .245, .235)          # la testa del ghiro


def _testa_ghiro(c, M, occhi="aperti", orecchie=0.0):
    """Testa con l'origine nel centro. occhi: aperti | chiusi | fieri; orecchie = quanto sono tirate all'indietro (gradi)."""
    E(c, 0, 0, 0, .275, .245, .235, "perla", seg=16, an=11, M=M)
    for s in (-1, 1):                                                   # orecchie a cucchiaio
        A = M @ T((s * .185, .03, .17)) @ Ry(s * (28 + orecchie))
        E(c, 0, 0, .10, .105, .045, .135, "perla", seg=11, an=8, M=A)
        E(c, 0, -.028, .10, .070, .030, .096, "orecchio", seg=10, an=7, M=A, cont=False)
    E(c, 0, -.165, -.085, .125, .115, .085, "crema", seg=12, an=8, M=M)  # muso
    E(c, 0, -.283, -.050, .034, .026, .026, "guancia", seg=8, an=6, M=M)
    Hm = ("sfera", 0, -.165, -.085, .125, .115, .085)
    for s in (-1, 1):
        x = s * .125
        decal(c, HG, ellisse(.092, .096, 14), x, .032, "perla_2", h=.008, gira=s * 20, M=M)     # mascherina
        if occhi == "chiusi":
            tratto(c, HG, arco(x, .018, .060, .050, 160, 20), .0145, h=.016, M=M)
        else:
            E(c, *sup(HG, x, .030, .004), .066, .040, .072, "nero", seg=10, an=8, M=M, cont=False)
            E(c, *sup(HG, x - .018, .058, .050), .021, .010, .023, "bianco", seg=7, an=5, M=M, cont=False)
            E(c, *sup(HG, x + .022, .010, .046), .010, .008, .010, "bianco", seg=6, an=4, M=M, cont=False)
        if occhi == "fieri":
            tratto(c, HG, arco(x, .150, .042, .022, 150, 30, 5), .011, "inchiostro", h=.012, M=M)
        for k in (-1, 0, 1):                                            # baffi
            a = Vector((s * .10, -.215, -.080 + .016 * k))
            Tu(c, [a, a + Vector((s * .15, -.01, .012 + .040 * k))], [.007, .004], "bianco", 4, cont=False, M=M)
    if occhi == "aperti":
        decal(c, Hm, ellisse(.034, .026, 10), 0, -.125, "bocca", h=.010, M=M)
    else:
        tratto(c, Hm, arco(-.026, -.105, .026, .018, 200, 350, 5), .009, h=.006, M=M)
        tratto(c, Hm, arco(.026, -.105, .026, .018, 190, 340, 5), .009, h=.006, M=M)


def guance(n=2):
    """Guance piene di biscotti (1, 2, 3), da montare sul centro della testa."""
    c = Costruttore()
    r = {1: .088, 2: .128, 3: .178}[n]
    for s in (-1, 1):
        p = Vector((s * (.165 + r * .42), -.105, -.085 - r * .15))
        E(c, *p, r, r * .86, r * .88, "perla_3", seg=12, an=9)
        H = ("sfera", *p, r, r * .86, r * .88)
        decal(c, H, ellisse(r * .50, r * .40, 11), p.x + s * r * .08, p.z + r * .05, "orecchio", h=.010)
        if n == 3:                                                      # il bordo del biscotto che spinge
            tratto(c, H, arco(p.x + s * r * .05, p.z, r * .74, r * .70, 90 - s * 100, 90 - s * 20, 6), .008, "perla_2", h=.004)
    return c


def _foglia(c, M, k=1.0):
    """Zaino a foglia, visto da dietro: punta verso -Z locale, picciolo verso +Z; il guscio è bombato verso -Y."""
    n, v = 7, []
    F = []
    for i in range(n + 1):                                              # griglia a losanga con la nervatura in rilievo
        t = i / n
        w = .235 * math.sin(math.pi * t ** .80) ** .80 if 0 < t < 1 else 0
        for j in range(7):
            u = (j - 3) / 3
            v.append((u * w * k, (-.10 * (1 - u * u) * math.sin(math.pi * t) + .012 * (abs(j - 3) % 2)) * k, (.24 - .50 * t) * k))
    m = 7
    for i in range(n):
        for j in range(6):
            F.append([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1])
    dietro = [(x, .07 * k, z) for x, _, z in v]
    o = len(v)
    G = [list(reversed([o + q for q in fa])) for fa in F]
    lati = [[i * m, o + i * m, o + (i + 1) * m, (i + 1) * m] for i in range(n)] + [[(i + 1) * m + 6, o + (i + 1) * m + 6, o + i * m + 6, i * m + 6] for i in range(n)]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v + dietro]
    for fa in F + G + lati:
        bm.faces.new([vs[q] for q in fa])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    c.aggiungi(*da_bm(bm), mat("foglia"), M=M, contorno=True, liscio=True)
    Tu(c, [(0, -.045 * k, .20 * k), (0, -.108 * k, .08 * k), (0, -.108 * k, -.06 * k), (0, -.055 * k, -.19 * k)], [.012 * k, .015 * k, .012 * k, .006 * k], "foglia_2", 5, cont=False, M=M)
    for s in (-1, 1):
        for z in (.09, -.02):
            Tu(c, [(0, -.108 * k, z * k), (s * .15 * k, -.072 * k, (z - .055) * k)], [.010 * k, .005 * k], "foglia_2", 5, cont=False, M=M)
    Tu(c, [(0, -.03 * k, .23 * k), (.02 * k, -.05 * k, .30 * k), (.07 * k, -.06 * k, .34 * k)], [.018 * k, .016 * k, .022 * k], "foglia_2", 6, M=M)


def _dita(c, p, d, col="orecchio", r=.026, M=I4):
    """Tre ditini rosa in fondo a una zampa, nella direzione d (nel piano xz)."""
    d = Vector((d[0], 0, d[1])).normalized()
    n = Vector((-d.z, 0, d.x))
    for k in (-1, 0, 1):
        q = Vector(p) + d * (.030 - .010 * abs(k)) + n * k * r * 1.15
        E(c, *q, r, r * .9, r, col, seg=7, an=5, M=M)


def ghiro(posa="planata"):
    c = Costruttore()
    A = ANCORE_GHIRO[posa]["testa"]
    if posa == "planata":                                               # va verso -Z: testa in basso, coda in alto
        E(c, 0, .06, .15, .225, .19, .34, "perla", seg=14, an=10)
        for s in (-1, 1):
            morbido(c, [(s * .13, .02, -.03), (s * .33, -.01, -.05), (s * .50, -.05, -.13)], [.088, .075, .060], "perla", lati=9, n=3)
            _dita(c, (s * .535, -.07, -.165), (s * .7, -.7))
            morbido(c, [(s * .11, .06, .36), (s * .23, .04, .49), (s * .33, 0, .585)], [.105, .080, .060], "perla", lati=9, n=3)
            _dita(c, (s * .352, -.02, .618), (s * .70, .72))
            Tu(c, [(s * .10, -.13, .24), (s * .17, -.12, .10), (s * .19, -.10, -.02)], .018, "marrone", 5)
        _foglia(c, T((0, -.10, .235)) @ Rx(-6), 1.0)
        _testa_ghiro(c, A, "aperti", 26)
    elif posa == "palla":                                               # palla chiusa: centro nell'origine
        E(c, 0, .03, 0, .36, .34, .35, "perla", seg=16, an=12)
        decal(c, ("sfera", 0, .03, 0, .36, .34, .35), ellisse(.20, .10, 14), 0, -.27, "crema", h=.012)
        _foglia(c, T((0, .10, .30)) @ Rx(-100), .72)
        _testa_ghiro(c, A @ Sc(.94, .94, .94), "chiusi", 34)
        for s in (-1, 1):
            E(c, s * .125, -.285, -.215, .070, .060, .052, "perla_3", seg=9, an=7)               # zampine raccolte sotto il mento
            _dita(c, (s * .090, -.335, -.220), (-s * .8, .3), r=.020)
            E(c, s * .115, -.215, -.305, .085, .085, .046, "orecchio", seg=9, an=6)
    elif posa == "seduto":                                              # si pulisce il muso
        E(c, 0, .04, .27, .245, .215, .275, "perla", seg=14, an=10)
        decal(c, ("sfera", 0, .04, .27, .245, .215, .275), ellisse(.150, .19, 16), 0, .235, "crema", h=.012)
        for s in (-1, 1):
            E(c, s * .185, -.06, .115, .115, .135, .115, "perla", seg=10, an=7)
            E(c, s * .175, -.20, .050, .070, .105, .050, "orecchio", seg=9, an=6)
            morbido(c, [(s * .19, -.05, .40), (s * .25, -.20, .40), (s * .165, -.30, .475)], [.070, .062, .052], "perla", lati=8, n=3)
            _dita(c, (s * .150, -.325, .485), (-s * .7, .6), r=.022)
            Tu(c, [(s * .17, -.12, .41), (s * .205, -.06, .30)], .018, "marrone", 5)
        _foglia(c, T((-.02, .24, .36)) @ Rz(180) @ Rx(4), .95)
        _testa_ghiro(c, A, "chiusi", 0)
    else:                                                               # tondo gonfio: il giù è lui
        E(c, 0, 0, .56, .60, .53, .56, "perla", seg=20, an=14)
        Hp = ("sfera", 0, 0, .56, .60, .53, .56)
        decal(c, Hp, ellisse(.40, .37, 22), 0, .44, "crema", h=.014, anelli=(.35, .7, 1.0))
        tratto(c, Hp, [(0, .30), (.012, .335)], .013, "biscotto", h=.018)
        for s in (-1, 1):
            morbido(c, [(s * .52, -.12, .62), (s * .66, -.18, .66)], [.085, .066], "perla", lati=9, n=3)
            _dita(c, (s * .70, -.19, .675), (s, .25))
            E(c, s * .27, -.40, .085, .125, .11, .125, "orecchio", seg=11, an=8, R=Ry(s * 12))
            for k in (-1, 0, 1):
                E(c, s * .27 + k * .062, -.47, .175, .036, .040, .036, "perla_3", seg=7, an=5)
            Tu(c, [sup(Hp, s * .34, z, .012) for z in (.94, .84, .74, .64)], .020, "marrone", 5)
        _foglia(c, T((0, .50, .80)) @ Rz(180), 1.05)
        _testa_ghiro(c, A @ Sc(1.08, 1.08, 1.08), "fieri", 10)
    return c


def coda(posa="dritta"):
    """Coda a pennacchio, lunga 0,8: attaccatura nell'origine, si allunga verso +Z."""
    c = Costruttore()
    P = [(0, 0, 0), (.0, 0, .20), (.0, 0, .42), (.0, 0, .64)] if posa == "dritta" else [(0, 0, 0), (.10, 0, .17), (.06, -.02, .38), (-.13, -.03, .52)]
    p, r = liscia(P, [.055, .105, .145, .095], 5)
    morbido(c, P, [.055, .105, .145, .095], "perla", .85, 10, 5)
    for i in range(3, len(p), 2):                                       # ciuffi tondi e soffici sui bordi: niente punte, quelle sono dei ricci
        d = (p[min(i + 1, len(p) - 1)] - p[i - 1]).normalized()
        L = Vector((-d.z, 0, d.x))
        g = Ry(math.degrees(math.atan2(d.x, d.z)))
        for s in (-1, 1):
            E(c, *(p[i] + L * s * r[i] * .74), r[i] * .50, r[i] * .55, r[i] * .80, "perla", seg=9, an=6, R=g @ Ry(s * -22))
    for i in range(2, len(p) - 2, 3):                                   # ciocche chiare in mezzo
        d = (p[i + 1] - p[i - 1]).normalized()
        E(c, *(p[i] + Vector((0, -r[i] * .80, 0))), r[i] * .34, r[i] * .16, r[i] * .72, "perla_3", seg=8, an=6, R=Ry(math.degrees(math.atan2(d.x, d.z))), cont=False)
    d = (p[-1] - p[-3]).normalized()
    g = Ry(math.degrees(math.atan2(d.x, d.z)))
    for k, q, u in ((0, .105, .080), (-1, .045, .068), (1, .045, .068)):  # punta chiara
        E(c, *(p[-1] + d * q + Vector((-d.z, 0, d.x)) * k * .062), u, .070, u * 1.25, "perla_3", seg=9, an=7, R=g)
    return c


# ---------------------------------------------------------------------------
# I SETTE ANIMALI: corpo fermo, pancia che cresce col peso, testa con quattro facce. Seduti nell'origine, davanti -Y.
# ---------------------------------------------------------------------------
NOMI = ["orsa", "oca", "tricheco", "colibri", "cammello", "pitone", "elefantina"]
FACCE = ["fame", "sazio", "dorme", "sorpresa"]
# posto della testa, altezza del mento rispetto al centro della testa, mezza larghezza del corpo
POSTO = {"orsa": ((0, -.06, 1.20), .29, .48), "oca": ((0, -.06, 1.24), .22, .38), "tricheco": ((0, -.08, 1.02), .36, .54),
         "colibri": ((0, -.04, .74), .18, .22), "cammello": ((-.17, -.08, 1.30), .27, .44), "pitone": ((.12, -.10, 1.24), .20, .60),
         "elefantina": ((0, -.06, 1.12), .30, .46)}
PELLE = {"orsa": ("orsa", "orsa_2"), "oca": ("oca", "oca_2"), "tricheco": ("tricheco", "tricheco_2"), "colibri": ("colibri", "colibri_2"),
         "cammello": ("cammello", "cammello_2"), "pitone": ("pitone", "pitone_2"), "elefantina": ("elefantina", "elefantina_2")}


def raggio(peso):
    """Raggio della pancia: l'area cresce come il peso, così il numero si vede davvero (5 -> 0,37; 12 -> 0,57; 20 -> 0,74)."""
    return .165 * math.sqrt(max(peso, 1))


def pancia(nome="orsa"):
    """Pancia di raggio 1, quasi sferica, con il tondo crema impunturato per il numero. Origine nel centro."""
    c = Costruttore()
    base, chiaro = PELLE[nome]
    H = ("sfera", 0, 0, 0, 1, .9, .965)
    E(c, 0, 0, 0, 1, .9, .965, base, seg=30, an=18)
    decal(c, H, ellisse(.76, .73, 30), 0, -.04, chiaro, h=.034, anelli=(.3, .6, .85, 1.0))
    decal(c, H, ellisse(.62, .59, 28), 0, -.04, "crema", h=.052, anelli=(.3, .6, .85, 1.0))
    for i in range(18):                                                 # impuntura sul bordo
        a0, a1 = 20 * i, 20 * i + 11
        tratto(c, H, arco(0, -.04, .69, .66, a0, a1, 3), .017, base, h=.044, lati=5)
    c.spess = SPESS / raggio(7)                                         # si costruisce a raggio 1: il contorno va in proporzione
    return c


def corpo(nome="orsa"):
    c = Costruttore()
    b, ch = PELLE[nome]
    if nome == "orsa":
        E(c, 0, .05, .50, .50, .36, .54, b, seg=16, an=11)
        for s in (-1, 1):
            morbido(c, [(s * .36, .0, .80), (s * .53, -.06, .58), (s * .56, -.16, .38)], [.15, .15, .13], b, lati=10, n=3)
        E(c, .30, .36, .18, .11, .11, .11, b, seg=9, an=6)
    elif nome == "oca":
        E(c, 0, .07, .42, .40, .38, .42, b, seg=16, an=11)
        for k, x in enumerate((-.13, .0, .13)):                         # codino di penne
            Tu(c, [(x * .5, .36, .40), (x * 1.3, .56, .66 + .04 * (k % 2))], [.10, .022], "oca_2" if k % 2 else b, 7)
        morbido(c, [(0, .04, .62), (0, .0, .86), (0, -.05, 1.16)], [.21, .135, .125], b, lati=12, n=4)
        Tu(c, [(.150 * math.cos(rad(a)), -.02 + .150 * math.sin(rad(a)), .955) for a in range(0, 361, 30)], .042, "oro", 7)
        for s in (-1, 1):                                               # fiocco giallo
            E(c, s * .125, -.190, .955, .115, .045, .080, "oro", seg=9, an=7, R=Ry(-s * 18))
            Tu(c, [(s * .02, -.18, .94), (s * .075, -.21, .82)], [.030, .045], "oro", 6)
        E(c, 0, -.205, .950, .046, .040, .046, "becco", seg=8, an=6)
    elif nome == "tricheco":
        E(c, 0, .08, .50, .56, .42, .54, b, seg=16, an=11)
        E(c, 0, .02, .86, .43, .34, .30, b, seg=16, an=9)
        for s in (-1, 1):                                               # pinne di coda ai lati
            E(c, s * .50, .02, .10, .22, .16, .085, b, seg=10, an=7, R=Ry(s * 16))
            E(c, s * .67, -.04, .10, .11, .10, .055, ch, seg=9, an=6, R=Ry(s * 26))
    elif nome == "colibri":
        E(c, 0, .05, .34, .20, .19, .29, b, seg=13, an=9)
        Tu(c, [(0, .16, .24), (.0, .36, .10), (.0, .52, .02)], [.12, .10, .05], "colibri_3", 7, piatto=.4)
        for s in (-1, 1):                                               # ali alzate, tre penne ciascuna
            for k, (g, l, col) in enumerate(((22, .48, "colibri_2"), (48, .46, b), (74, .38, "colibri_3"))):
                A = T((s * .13, .10 + .03 * k, .46)) @ Ry(s * g)
                E(c, 0, 0, l * .55, .085, .030, l * .52, col, seg=9, an=8, M=A)
    elif nome == "cammello":
        E(c, 0, .08, .45, .48, .40, .46, b, seg=16, an=11)
        morbido(c, [(-.10, .02, .66), (-.24, -.05, .88), (-.20, -.06, 1.12)], [.22, .155, .135], b, lati=12, n=4)
        for k in range(5):                                              # crinierina sul collo
            E(c, -.335 - .012 * math.sin(k * 1.2), -.05, .76 + .095 * k, .065, .070, .070, "cammello_3", seg=8, an=6)
        for s in (-1, 1):
            E(c, s * .44, -.08, .16, .20, .26, .16, b, seg=10, an=8)
    elif nome == "pitone":                                              # due giri a ciambella, posati uno sull'altro
        for z, R, r, y in ((.20, .50, .205, .06), (.53, .40, .175, .08)):
            n = 26
            pti = [Vector((R * math.cos(2 * math.pi * i / n), y + R * .72 * math.sin(2 * math.pi * i / n), z + .02 * math.sin(4 * math.pi * i / n))) for i in range(n + 1)]
            Tu(c, pti, r, b, 11)
            for i in range(11):                                         # rombi scuri sulla schiena delle spire
                a = rad(188 + 16.4 * i)
                q = Vector((math.cos(a), .72 * math.sin(a), 0)).normalized()
                u = (q * .80 + Vector((0, 0, .60))).normalized()
                p = Vector((R * math.cos(a), y + R * .72 * math.sin(a), z)) + u * r * .985
                g = u.to_track_quat("Z", "Y").to_matrix().to_4x4()
                E(c, *p, .080, .066, .016, "pitone_3", seg=4, an=4, cont=False, R=g)
                E(c, *(p + u * .006), .040, .033, .016, "oro", seg=4, an=4, cont=False, R=g)
        morbido(c, [(.36, .14, .58), (.40, .06, .82), (.20, -.02, .98), (.12, -.07, 1.16)], [.165, .150, .140, .135], b, lati=11, n=4)
        morbido(c, [(-.46, -.18, .13), (-.66, -.24, .12), (-.80, -.20, .24)], [.12, .080, .030], [b], lati=8, n=4)
    else:
        E(c, 0, .06, .48, .49, .38, .50, b, seg=16, an=11)
        for s in (-1, 1):
            E(c, s * .34, .0, .78, .17, .16, .17, b, seg=10, an=8)
        Tu(c, [(.36, .34, .22), (.56, .36, .30), (.66, .34, .46)], [.045, .032, .024], b, 6)
        E(c, .67, .34, .50, .055, .05, .075, "elefantina_3", seg=8, an=6)
    return c


def gobba():
    """La gobba del cammello: base nell'origine, il canvas la gonfia quando tiene i biscotti."""
    c = Costruttore()
    To(c, [(-.10, .30), (.04, .315), (.18, .265), (.30, .175), (.375, .085), (.40, 0)], 14, "cammello", M=Sc(1, .85, 1))
    for x, y, r in ((0, -.02, .10), (-.085, -.05, .075), (.085, -.04, .078), (.0, -.10, .072)):   # ciuffo in cima
        E(c, x, y, .375 - abs(x) * .55 - (.03 if y < -.05 else 0), r, r * .9, r * .85, "cammello_3", seg=8, an=6)
    return c


ANCORA_GOBBA = (.25, .16, .74)


def mano(nome="orsa"):
    """Zampa destra dello schermo, appoggiata sul fianco della pancia (la sinistra si specchia). Origine nel centro."""
    c = Costruttore()
    b, ch = PELLE[nome]
    if nome == "orsa":
        E(c, 0, 0, 0, .155, .12, .130, b, seg=12, an=8, R=Ry(-25))
        for k in (-1, 0, 1):
            E(c, -.125 - .010 * (1 - abs(k)), -.03, .008 + .066 * k, .046, .046, .038, ch, seg=7, an=5)
    elif nome == "oca":                                                 # ala
        for g, l, z, col in ((-14, .40, 0, b), (-2, .36, -.02, "oca_2"), (12, .30, -.02, b)):
            E(c, 0, 0, -l * .40, .105, .052, l * .60, col, seg=9, an=8, M=T((0, .02 * abs(g + 2) / 12, z)) @ Ry(g + 180) @ Ry(180))
        E(c, .0, -.01, .06, .125, .085, .13, b, seg=10, an=8)
    elif nome == "tricheco":                                            # pinna
        E(c, -.02, 0, -.06, .125, .060, .235, b, seg=11, an=8, R=Ry(28))
        for k in (-1, 0, 1):
            E(c, -.125 + .062 * k, -.035, -.215 - .020 * k, .036, .030, .060, ch, seg=7, an=5, R=Ry(28))
    elif nome == "elefantina":
        E(c, 0, 0, 0, .135, .115, .155, b, seg=11, an=8, R=Ry(-50))
        for k in (-1, 0, 1):
            E(c, -.105 + .012 * abs(k), -.065, -.075 + .062 * k, .034, .030, .034, "crema", seg=7, an=5, cont=False)
    return c


def piede(nome="orsa"):
    """Piede destro dello schermo, che spunta sotto la pancia (il sinistro si specchia). Origine alla base, davanti -Y."""
    c = Costruttore()
    b, ch = PELLE[nome]
    if nome == "orsa":
        E(c, 0, 0, .145, .150, .13, .160, b, seg=12, an=9, R=Ry(14))
        H = ("sfera", 0, 0, .145, .150, .13, .160)
        decal(c, H, ellisse(.075, .062, 12), .012, .115, ch, h=.012)
        for k in (-1, 0, 1):
            decal(c, H, ellisse(.028, .028, 8), .035 + .062 * k, .225 - .012 * abs(k), ch, h=.012)
    elif nome == "oca":
        for k in (-1, 0, 1):
            Tu(c, [(0, .08, .05), (k * .105, -.14, .035)], [.040, .036], "becco", 6)
        Tu(c, [(0, .07, .04), (0, .07, .22)], .036, "becco", 6)
        lastra(c, [(-.105, .12), (0, -.05), (.105, .12)], 0, .035, "becco", cont=True, M=T((0, 0, .015)) @ Rx(90))
    elif nome == "tricheco":
        E(c, 0, 0, .06, .16, .17, .062, b, seg=11, an=7)
        for k in (-1, 0, 1):
            E(c, .062 * k, -.15, .055, .042, .055, .038, ch, seg=7, an=5)
    elif nome == "colibri":
        for k in (-1, 0, 1):
            Tu(c, [(0, .03, .035), (k * .05, -.075, .022)], [.020, .017], "becco", 5)
        Tu(c, [(0, .03, .03), (0, .03, .14)], .018, "becco", 5)
    elif nome == "cammello":
        E(c, 0, .02, .10, .135, .19, .105, b, seg=11, an=8)
        for s in (-1, 1):
            E(c, s * .056, -.15, .068, .064, .070, .066, "cammello_3", seg=8, an=6)
    elif nome == "elefantina":
        E(c, 0, 0, .135, .155, .14, .150, b, seg=12, an=9)
        H = ("sfera", 0, 0, .135, .155, .14, .150)
        decal(c, H, ellisse(.088, .080, 13), 0, .120, ch, h=.012)
        for k in (-1, 0, 1):
            decal(c, H, ellisse(.030, .026, 8), .062 * k, .228 - .014 * abs(k), "crema", h=.014)
    return c


# --- le teste -------------------------------------------------------------
# (larghezza, profondità, altezza) della testa; occhi: x, z, raggio; bocca: x, z, mezza larghezza
TESTA = {"orsa": (.37, .32, .325), "oca": (.255, .24, .25), "tricheco": (.42, .34, .37), "colibri": (.215, .20, .205),
         "cammello": (.25, .26, .27), "pitone": (.31, .27, .215), "elefantina": (.36, .31, .335)}
OCCHI = {"orsa": (.150, .055, .078), "oca": (.112, .055, .070), "tricheco": (.170, .095, .078), "colibri": (.098, .030, .066),
         "cammello": (.120, .085, .074), "pitone": (.150, .070, .078), "elefantina": (.165, .045, .078)}


def _occhi(c, nome, faccia, H, M=I4):
    ex, ez, er = OCCHI[nome]
    ciglio = {"orsa": "marrone_2", "oca": "becco_2", "tricheco": "inchiostro", "colibri": "colibri_3", "cammello": "cammello_3", "pitone": "pitone_3", "elefantina": "elefantina_3"}[nome]
    for s in (-1, 1):
        x = s * ex
        if faccia in ("fame", "sorpresa"):
            k = 1.0 if faccia == "fame" else 1.20
            decal(c, H, ellisse(er * k * 1.18, er * k * 1.24, 16), x, ez, "inchiostro", h=.010, M=M)
            decal(c, H, ellisse(er * k, er * k * 1.06, 16), x, ez, "bianco", h=.017, M=M)
            if faccia == "fame":                                        # occhioni in su, verso il biscotto
                decal(c, H, ellisse(er * .70, er * .74, 13), x, ez + er * .20, "nero", h=.024, M=M)
                decal(c, H, ellisse(er * .25, er * .25, 8), x - er * .20, ez + er * .46, "bianco", h=.031, M=M, anelli=(1.0,))
                decal(c, H, ellisse(er * .13, er * .13, 6), x + er * .24, ez + er * .02, "bianco", h=.031, M=M, anelli=(1.0,))
                tratto(c, H, [(x - s * er * .9, ez + er * 1.95), (x, ez + er * 1.80), (x + s * er * .9, ez + er * 1.38)], .017, ciglio, h=.012, M=M)
            else:
                decal(c, H, ellisse(er * .36, er * .38, 10), x, ez, "nero", h=.024, M=M)
                decal(c, H, ellisse(er * .13, er * .13, 6), x - er * .10, ez + er * .12, "bianco", h=.031, M=M, anelli=(1.0,))
                tratto(c, H, arco(x, ez + er * 1.65, er * .8, er * .42, 150, 30, 6), .017, ciglio, h=.012, M=M)
            if nome == "cammello":                                      # palpebra pesante e ciglia
                decal(c, H, arco(x, ez, er * k * 1.18, er * k * 1.24, 28, 152, 9), 0, 0, "cammello_3", h=.036, M=M)
                for a in (-.7, 0, .7):
                    tratto(c, H, [(x + s * er * (1.0 + .1 * a), ez + er * (.45 + .3 * a)), (x + s * er * (1.55 + .1 * a), ez + er * (.62 + .5 * a))], .009, h=.02, M=M)
        elif faccia == "sazio":
            tratto(c, H, arco(x, ez - er * .35, er * .95, er * .85, 165, 15), .0195, h=.012, M=M)
        else:
            tratto(c, H, arco(x, ez + er * .25, er * .98, er * .72, 195, 345), .0195, h=.012, M=M)
            for a in (205, 270, 335):
                p = (x + er * .98 * math.cos(rad(a)), ez + er * .25 + er * .72 * math.sin(rad(a)))
                tratto(c, H, [p, (p[0] + .030 * math.cos(rad(a)), p[1] - .026)], .009, h=.012, M=M)


def _gote(c, H, x, z, k, faccia, M=I4):
    q = k * (1.25 if faccia == "sazio" else 1.0)
    for s in (-1, 1):
        decal(c, H, ellisse(.066 * q, .044 * q, 12), s * x, z, "guancia", h=.009, M=M)


def _bocca(c, H, x, z, l, faccia, M=I4, h=.012):
    if faccia == "fame":                                                # aperta, con la lingua che si lecca i baffi
        decal(c, H, arco(x, z + l * .35, l, l * 1.05, 180, 360, 11), 0, 0, "bocca", h=h, M=M)
        decal(c, H, ellisse(l * .50, l * .36, 10), x + l * .18, z - l * .36, "lingua", h=h + .008, M=M)
        p = sup(H, x + l * .95, z - l * .30, .025)
        E(c, *p, .019, .016, .030, "celeste", seg=7, an=6, M=M, cont=False)
    elif faccia == "sazio":
        tratto(c, H, arco(x, z + l * .30, l * 1.05, l * .72, 195, 345, 9), .0170, h=h, M=M)
        for s in (-1, 1):
            tratto(c, H, arco(x + s * l * 1.06, z + l * .16, l * .22, l * .22, 40, 140, 4), .0125, h=h, M=M)
    elif faccia == "dorme":
        decal(c, H, ellisse(l * .32, l * .30, 10), x, z, "bocca", h=h, M=M)
    else:
        decal(c, H, ellisse(l * .50, l * .68, 12), x, z - l * .10, "bocca", h=h, M=M)
        decal(c, H, ellisse(l * .28, l * .20, 8), x, z - l * .44, "lingua", h=h + .008, M=M)


def _becco(c, larg, alt, lung, y, z, apre, col="becco", col2="becco_2"):
    """Becco dell'oca: due gusci schiacciati, aperti di «apre» gradi."""
    for segno, h, cc in ((1, alt, col), (-1, alt * .62, col2)):
        A = T((0, y, z)) @ Rx(-segno * apre / 2)
        E(c, 0, -lung * .45, segno * h * .35, larg, lung * .62, h * .62, cc, seg=12, an=8, M=A)
    if apre > 3:
        E(c, 0, y - lung * .35, z, larg * .82, lung * .52, alt * .42, "bocca", seg=10, an=6, cont=False)
        E(c, 0, y - lung * .50, z - alt * .20, larg * .50, lung * .42, alt * .24, "lingua", seg=8, an=6, cont=False)


def testa(nome="orsa", faccia="fame"):
    """Testa intera con la faccia: è il ritaglio che cambia. Origine nel centro. faccia=None: senza lineamenti."""
    c = Costruttore()
    rx, ry, rz = TESTA[nome]
    b, ch = PELLE[nome]
    H = ("sfera", 0, 0, 0, rx, ry, rz)
    E(c, 0, 0, 0, rx, ry, rz, b, seg=18, an=12)
    f = faccia
    if nome == "orsa":
        for s in (-1, 1):
            E(c, s * .29, .02, .235, .115, .075, .115, b, seg=11, an=8)
            E(c, s * .29, -.045, .235, .068, .030, .068, ch, seg=9, an=6, cont=False)
        E(c, 0, -.225, -.105, .175, .145, .125, ch, seg=13, an=9)
        E(c, 0, -.362, -.050, .058, .034, .040, "inchiostro", seg=9, an=7)
        E(c, -.016, -.392, -.034, .016, .008, .009, "bianco", seg=6, an=4, cont=False)
        # cuffia da notte: bordo di feltro, due spicchi a strisce e il pompon che pende
        To(c, [(-.045, .27), (-.02, .305), (.03, .305), (.055, .27)], 16, "crema", M=T((0, .02, .205)) @ Rx(8) @ Sc(1, .92, 1))
        morbido(c, [(0, .02, .25), (.02, .03, .36), (.13, .02, .46), (.29, -.01, .43), (.40, -.05, .28)], [.255, .215, .145, .090, .050], ["celeste", "crema"], .92, 12, 3, 2)
        E(c, .425, -.07, .185, .080, .080, .080, "crema", seg=9, an=7)
        if f:
            _bocca(c, ("sfera", 0, -.225, -.105, .175, .145, .125), 0, -.150, .072, f)
            _gote(c, H, .245, -.055, 1.0, f)
    elif nome == "oca":
        for k in (-1, 0, 1):                                            # ciuffetto
            Tu(c, [(.02 * k, .0, .22), (.045 * k, .0, .30), (.085 * k, -.02, .335 - .02 * abs(k))], [.032, .028, .012], b, 6)
        if f:
            _becco(c, .125, .085, .22, -.19, -.070, {"fame": 34, "sazio": 0, "dorme": 0, "sorpresa": 52}[f])
            if f in ("sazio", "dorme"):
                Hb = ("sfera", 0, -.19 - .099, -.055, .125, .136, .070)
                tratto(c, Hb, arco(0, -.050 if f == "sazio" else -.080, .085, .030, 200, 340), .010, "becco_2", h=.010)
            else:
                E(c, .070, -.375, -.150, .019, .016, .032, "celeste", seg=7, an=6, cont=False) if f == "fame" else None
            _gote(c, H, .185, -.045, .85, f)
    elif nome == "tricheco":
        for s in (-1, 1):                                               # zanne, sotto i cuscinetti dei baffi
            Tu(c, [(s * .100, -.285, -.18), (s * .115, -.325, -.32), (s * .100, -.350, -.45)], [.046, .040, .014], "crema", 8)
        if f:
            Hb = ("sfera", 0, -.10, -.10, .36, .24, .27)
            E(c, 0, -.10, -.10, .30, .24, .235, b, seg=14, an=9)
            Hb = ("sfera", 0, -.10, -.10, .30, .24, .235)
            _bocca(c, Hb, 0, -.265, .062, "dorme" if f == "sazio" else f, h=.012) if f != "sazio" else tratto(c, Hb, arco(0, -.235, .062, .045, 200, 340), .016, h=.012)
        for s in (-1, 1):
            E(c, s * .118, -.265, -.110, .145, .115, .112, "tricheco_2", seg=12, an=9)
            Hm = ("sfera", s * .118, -.265, -.110, .145, .115, .112)
            for dx, dz in ((-.03, .03), (.035, .035), (.0, -.015), (.065, -.01), (-.05, -.03)):
                decal(c, Hm, ellisse(.012, .012, 6), s * (.118 + dx), -.110 + dz, "tricheco", h=.010, anelli=(1.0,))
            for k in (-1, 0, 1):                                        # baffoni
                a = Vector((s * .225, -.31, -.110 + .038 * k))
                Tu(c, [a, a + Vector((s * .11, -.03, -.010 + .030 * k)), a + Vector((s * .20, .0, -.045 + .055 * k))], [.014, .011, .005], "crema", 5)
        E(c, 0, -.345, -.030, .070, .045, .050, "inchiostro", seg=10, an=7)
        E(c, -.020, -.384, -.012, .018, .008, .010, "bianco", seg=6, an=4, cont=False)
        if f:
            _gote(c, H, .305, .005, .9, f)
    elif nome == "colibri":
        decal(c, H, ellisse(.150, .075, 14), 0, -.115, "oro", h=.010)    # gola dorata
        for k in (-1, 0, 1):
            Tu(c, [(.01 * k, .02, .175), (.05 * k, .06, .29 - .02 * abs(k))], [.036, .012], "colibri_3" if k else "colibri_2", 6)
        apre = {"fame": 10, "sazio": 0, "dorme": 0, "sorpresa": 24}.get(f, 0)
        for segno in ((1, -1) if apre else (1,)):                        # becco sottile, di tre quarti perché si veda
            M = T((.0, -.18, -.035)) @ Rz(38) @ Rx(28 - segno * apre / 2)
            Tu(c, [(0, 0, 0), (0, -.16, .004), (0, -.40, 0)], [.042, .025, .008], "becco" if segno > 0 else "becco_2", 7, M=M)
        if f:
            _gote(c, H, .150, -.055, .72, f)
    elif nome == "cammello":
        for s in (-1, 1):
            Tu(c, [(s * .19, .04, .16), (s * .28, .02, .25), (s * .32, .0, .30)], [.050, .058, .016], b, 7)
        for x, z, r in ((0, .27, .105), (-.095, .235, .080), (.095, .235, .080), (.02, .215, .075)):   # ciuffo
            E(c, x, -.05 if z < .22 else .0, z, r, r * .9, r * .85, "cammello_3", seg=9, an=7)
        E(c, 0, -.255, -.110, .185, .205, .135, ch, seg=14, an=10)
        for s in (-1, 1):
            E(c, s * .055, -.443, -.055, .020, .012, .014, "inchiostro", seg=7, an=5, cont=False, R=Ry(s * 25))
        if f:
            _bocca(c, ("sfera", 0, -.255, -.110, .185, .205, .135), 0, -.165, .080, f)
            _gote(c, H, .195, -.045, .75, f)
    elif nome == "pitone":
        E(c, 0, -.10, -.070, .285, .245, .135, ch, seg=16, an=9)          # labbro chiaro
        for (x, z, r) in ((0, .165, .072), (-.10, .150, .042), (.10, .150, .042)):
            decal(c, H, [(0, r), (-r, 0), (0, -r), (r, 0)], x, z, "pitone_3", h=.012)
        decal(c, H, [(0, .036), (-.036, 0), (0, -.036), (.036, 0)], 0, .165, "oro", h=.020)
        Hb = ("sfera", 0, -.10, -.070, .285, .245, .135)
        for s in (-1, 1):
            decal(c, Hb, ellisse(.014, .010, 7), s * .040, -.015, "inchiostro", h=.010, anelli=(1.0,))
        if f:
            _bocca(c, Hb, 0, -.105, {"sazio": .135, "dorme": .085}.get(f, .100), f)
            _gote(c, H, .225, -.020, .8, f)
    else:
        for s in (-1, 1):                                               # orecchie grandi, un po' avanti
            A = T((s * .30, .04, .06)) @ Rz(s * 16) @ Ry(-s * 8)
            E(c, s * .22, 0, 0, .285, .060, .305, b, seg=14, an=10, M=A)
            E(c, s * .23, -.040, -.01, .205, .040, .225, "elefantina_2", seg=13, an=9, M=A, cont=False)
        for k in range(6):                                              # margherita dietro l'orecchio
            a = rad(60 * k)
            E(c, .235 + .062 * math.cos(a), -.205, .240 + .062 * math.sin(a), .044, .024, .044, "crema", seg=7, an=5)
        E(c, .235, -.235, .240, .040, .028, .040, "oro", seg=8, an=6, cont=False)
        if f:
            _bocca(c, H, -.105 if f != "sazio" else 0, -.200, .066 if f != "sazio" else .150, f)
            _gote(c, H, .245, -.080, 1.0, f)
    if f:
        _occhi(c, nome, f, H)
    return c


def proboscide(posa="giu"):
    """Proboscide dell'elefantina, stessa origine della testa: «giu» si arriccia di lato, «alzata» è lo starnuto."""
    c = Costruttore()
    if posa == "giu":
        P, r = [(0, -.24, -.035), (.0, -.41, -.13), (.05, -.45, -.29), (.17, -.45, -.35), (.265, -.45, -.255)], [.115, .100, .080, .066, .060]
    else:
        P, r = [(0, -.24, -.045), (-.05, -.42, -.13), (-.24, -.50, -.17), (-.43, -.50, -.02), (-.46, -.50, .22), (-.55, -.50, .40)], [.115, .098, .082, .074, .072, .088]
    p, rr = liscia(P, r, 4)
    morbido(c, P, r, "elefantina", lati=11, n=4)
    for i in range(3, len(p) - 2, 3):                                   # pieghe
        d = (p[i + 1] - p[i - 1]).normalized()
        c.aggiungi(*toro(rr[i] * .985, .011, 14, 4), mat("elefantina_3"), M=T(p[i]) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4(), contorno=False, liscio=True)
    d = (p[-1] - p[-2]).normalized()
    for s in (-1, 1):                                                   # narici
        q = p[-1] + d * rr[-1] * .84 + d.cross(Vector((0, 1, 0))).normalized() * s * .024 + Vector((0, -.022, 0))
        E(c, *q, .016, .016, .016, "elefantina_3", seg=7, an=5, cont=False)
    return c


def linguetta():
    """La lingua biforcuta del pitone, che avvisa prima dell'inghiottita. Stessa origine della testa."""
    c = Costruttore()
    Tu(c, [(0, -.32, -.09), (0, -.40, -.17), (0, -.42, -.27)], [.030, .028, .024], "lingua", 6, piatto=.6)
    for s in (-1, 1):
        Tu(c, [(0, -.42, -.265), (s * .035, -.43, -.33), (s * .085, -.42, -.375)], [.022, .018, .008], "lingua", 5)
    return c


def montaggio(nome, peso=7):
    """Dove vanno i pezzi a quel peso: [(pezzo, Matrix)]. La pancia poggia sul cuscino e cresce in su e di lato;
    quando arriva al mento solleva la testa e il corpo si allunga con lei. Mani e piedi seguono il bordo."""
    r = raggio(peso)
    (tx, ty, tz), mento, mezza = POSTO[nome]
    zc = .03 + r * .955
    yc = -.12 - r * .50
    su = max(0.0, zc + r * .90 - (tz - mento))
    out = [("corpo", Sc(max(1.0, .82 * r / mezza), 1, 1 + su / tz))]
    if nome == "cammello":
        out.append(("gobba", T((ANCORA_GOBBA[0] + max(0, r - .45) * .5, ANCORA_GOBBA[1], ANCORA_GOBBA[2] * (1 + su / tz)))))
    out.append(("pancia", T((0, yc, zc)) @ Sc(r, r, r)))
    Hp = ("sfera", 0, yc, zc, r, r * .9, r * .965)
    if nome in ("orsa", "oca", "tricheco", "elefantina"):
        for s in (1, -1):
            p = sup(Hp, r * .845, zc + r * {"orsa": .22, "oca": .20, "tricheco": .25, "elefantina": .30}[nome], .02)
            out.append(("mano", Sc(s, 1, 1) @ T(p)))
    if nome != "pitone":
        ap = {"colibri": .30, "cammello": .75}.get(nome, .56)
        for s in (1, -1):
            out.append(("piede", Sc(s, 1, 1) @ T((ap * r + (.02 if nome == "colibri" else .06), yc - r * (.40 if nome in ("oca", "colibri") else .62), {"oca": .02, "colibri": .015}.get(nome, .0))) @ Rz(12)))
    M = T((tx, min(ty, yc * .75 if su > 0 else ty) - (.04 if su > 0 else 0), tz + su))
    out.append(("testa", M))
    if nome == "elefantina":
        out.append(("proboscide", M))
    return out


def animale(nome="orsa", peso=7, faccia="fame", tromba="giu"):
    """L'animale montato: [(nome del pezzo, Costruttore, Matrix)]."""
    fare = {"corpo": lambda: corpo(nome), "gobba": gobba, "pancia": lambda: pancia(nome), "mano": lambda: mano(nome), "piede": lambda: piede(nome),
            "testa": lambda: testa(nome, faccia), "proboscide": lambda: proboscide(tromba)}
    out = [(p, fare[p](), M) for p, M in montaggio(nome, peso)]
    for p, c, _ in out:
        if p == "pancia":
            c.spess = SPESS / raggio(peso)
    return out


# ---------------------------------------------------------------------------
# CIELO, CUSCINI, TANA, LUNA
# ---------------------------------------------------------------------------
SEDUTA = .60           # altezza a cui si siedono gli animali, dalla base del cuscino
TONI = ["lilla", "lilla_2", "lilla_3"]


def _bordo_cuscino(th):
    """Smerlo a nuvola: otto spicchi, uno in cima."""
    return .83 + .17 * abs(math.cos(4 * (th - math.pi / 2))) ** .55


def _lampadina(c, p, r=.050, col="burro", accesa=True, d=(0, 0, 1)):
    """Lucina di festa con il suo attacco."""
    p, d = Vector(p), Vector(d)
    E(c, *p, r, r, r * 1.15, luminoso(col, .85) if accesa else mat(col), seg=8, an=6)


def cuscino(tono=0, acceso=False):
    """Cuscino di nuvola trapuntato, largo 1,8, con il bottone al centro. Origine al centro della base."""
    c = Costruttore()
    nt, nf = 48, 12
    v = [(0, -.30, .37)]
    for i in range(1, nf):
        ph = math.pi * i / nf
        for k in range(nt):
            th = 2 * math.pi * k / nt
            sm = abs(math.cos(4 * (th - math.pi / 2)))
            s = _bordo_cuscino(th)
            q = math.sin(ph) ** .72
            y = -.52 * math.cos(ph) * (1 - .42 * math.exp(-(ph / .50) ** 2)) * (.86 + .14 * sm ** .5 if ph < math.pi / 2 else 1)
            v.append((.90 * s * math.cos(th) * q, y, .37 + .37 * s * math.sin(th) * q))
    v.append((0, .50, .37))
    f = [[0, 1 + k, 1 + (k + 1) % nt] for k in range(nt)]
    for i in range(nf - 2):
        a, b = 1 + i * nt, 1 + (i + 1) * nt
        f += [[a + k, b + k, b + (k + 1) % nt, a + (k + 1) % nt] for k in range(nt)]
    a, u = 1 + (nf - 2) * nt, len(v) - 1
    f += [[a + k, u, a + (k + 1) % nt] for k in range(nt)]
    c.aggiungi(v, f, mat("lilla_acceso" if acceso else TONI[tono]), liscio=True)
    E(c, 0, -.325, .37, .075, .040, .060, "oro" if acceso else "crema", seg=10, an=7)
    if acceso:                                                          # bordo di lucine
        P = [(.90 * _bordo_cuscino(t) * math.cos(t) * .965, -.20, .37 + .37 * _bordo_cuscino(t) * math.sin(t) * .965) for t in [2 * math.pi * k / 64 for k in range(65)]]
        Tu(c, P, .012, "oro", 4, cont=False)
        for k in range(16):
            t = 2 * math.pi * (k + .5) / 16
            _lampadina(c, (.90 * _bordo_cuscino(t) * math.cos(t) * .985, -.235, .37 + .37 * _bordo_cuscino(t) * math.sin(t) * .985), .044, ("burro", "oro", "confetto")[k % 3] if k < 15 else "oro")
    return c


def impronta():
    """Impronta di ghiro da sovrapporre al cuscino dell'ultimo giù. Origine nel centro, davanti -Y."""
    c = Costruttore()
    lastra(c, ellisse(.075, .062, 14), -.01, .02, "melanzana")
    for x, z, r in ((-.092, .070, .030), (-.034, .112, .033), (.034, .112, .033), (.092, .070, .030)):
        lastra(c, ellisse(r, r * 1.15, 10, x=x, z=z), -.01, .02, "melanzana")
    return c


def tana():
    """La tana: un ceppo volante alto 1,4 con porticina, finestra accesa, radici penzoloni e una corda di lucine."""
    c = Costruttore()
    n = 24
    prof = [(.40, .36), (.46, .47), (.56, .485), (.80, .435), (1.06, .415), (1.20, .44), (1.25, .435)]
    v, f = [], []
    for z, r in prof:                                                   # corteccia a coste
        for k in range(n):
            a = 2 * math.pi * k / n
            q = r * (1 + (.050 if k % 2 else -.018))
            v.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(len(prof) - 1):
        f += [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for k in range(n)]
    f += [list(reversed(range(n))), [(len(prof) - 1) * n + k for k in range(n)]]
    c.aggiungi(v, f, mat("legno"))
    To(c, [(0, .395), (.030, .395), (.034, 0)], 20, "legno_chiaro", M=T((0, 0, 1.25)), liscio=False)
    for r in (.29, .19, .09):                                           # anelli del legno
        c.aggiungi(*toro(r, .011, 20, 4), mat("legno_chiaro_2"), M=T((0, 0, 1.283)) @ Rx(90), contorno=False)
    H = ("cilindro", .455)
    # porticina tonda in cima
    porta = [(-.115, .0), (.115, .0), (.115, .20)] + arco(0, .20, .115, .115, 15, 165, 7) + [(-.115, .20)]
    k = 1.24
    decal(c, H, [(x * k, (z - .15) * k) for x, z in porta], -.125, .655, "legno_2", h=.030)
    decal(c, H, [(x, z - .15) for x, z in porta], -.125, .650, "porta", h=.048)
    for dx in (-.04, .04):
        tratto(c, H, [(-.125 + dx, .52), (-.125 + dx, .77)], .008, "legno_2", h=.050)
    E(c, *sup(H, -.055, .650, .065), .020, .020, .020, "oro", seg=7, an=5, cont=False)
    B(c, -.130, -.50, .485, .34, .16, .045, "legno_chiaro_2", .015, R=Rz(-14))
    # finestra accesa
    decal(c, H, ellisse(.150, .150, 18), .165, .915, "legno_2", h=.030)
    decal(c, H, ellisse(.115, .115, 18), .165, .915, luminoso("finestra", 1.3), h=.044)
    tratto(c, H, [(.165, .80), (.165, 1.03)], .013, "legno_2", h=.050)
    tratto(c, H, [(.05, .915), (.28, .915)], .013, "legno_2", h=.050)
    # radici penzoloni
    for i, (a, l, g) in enumerate(((-168, .30, .10), (-138, .40, .05), (-106, .33, -.05), (-74, .44, .06), (-42, .34, -.04), (-10, .28, -.10), (60, .34, .04), (120, .36, .0))):
        x, y = .35 * math.cos(rad(a)), .35 * math.sin(rad(a))
        Tu(c, [(x, y, .50), (x * 1.12, y * 1.1, .50 - l * .42), (x * .92 + g * .6, y, .50 - l * .78), (x * 1.0 + g * 1.5, y, .46 - l)], [.085, .060, .038, .014], "legno_2" if i % 2 else "legno", 7)
    E(c, 0, 0, .40, .33, .33, .12, "legno_2", seg=12, an=7)
    # corda di lucine a spirale
    P = []
    for i in range(41):
        t = i / 40
        a, z = rad(-215 + 610 * t), .60 + .62 * t
        r = .445 + .035 * math.sin(t * math.pi) - .02 * t + .040
        P.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    Tu(c, P, .012, "filo", 4, cont=False)
    for i in range(1, 40, 2):
        p = P[i]
        q = Vector((p.x, p.y, 0)).normalized()
        _lampadina(c, p + q * .025 - Vector((0, 0, .035)), .040, ("oro", "confetto", "celeste", "burro")[(i // 2) % 4])
    # germoglio in cima e comignolo
    Tu(c, [(.24, .06, 1.24), (.27, .06, 1.38), (.24, .05, 1.47)], [.022, .018, .012], "foglia_2", 6)
    for s in (-1, 1):
        E(c, .24 + s * .075, .04, 1.49 + .015 * s, .085, .025, .045, "foglia", seg=8, an=6, R=Ry(-s * 28))
    To(c, [(0, .070), (.15, .070), (.15, .095), (.20, .095), (.20, 0)], 10, "corallo", M=T((-.18, .10, 1.24)), liscio=False)
    return c


FACCE_LUNA = ["assonnata", "sveglia", "sorride"]


def luna(faccia="assonnata"):
    """La luna color burro, tonda come una pancia. Origine nel centro."""
    c = Costruttore()
    R = .58
    H = ("sfera", 0, 0, 0, R, R * .8, R)
    E(c, 0, 0, 0, R, R * .8, R, luminoso("burro", .15), seg=26, an=16)
    for x, z, r in ((-.33, .27, .085), (.36, -.24, .095), (.24, .39, .060), (-.41, -.12, .050), (-.17, -.43, .060), (.44, .12, .040), (-.06, .46, .040)):
        decal(c, H, ellisse(r * 1.15, r * 1.15, 13), x, z, "burro_2", h=.008)
    for s in (-1, 1):
        x, z, er = s * .185, .055, .085
        if faccia == "sorride":
            tratto(c, H, arco(x, z - .03, .085, .070, 165, 15), .019, h=.012)
        else:
            k = 1.0 if faccia == "assonnata" else 1.18
            decal(c, H, ellisse(er * k * 1.16, er * k * 1.16, 16), x, z, "inchiostro", h=.010)
            decal(c, H, ellisse(er * k, er * k, 16), x, z, "bianco", h=.017)
            decal(c, H, ellisse(er * (.52 if k == 1 else .36), er * (.52 if k == 1 else .36), 11), x + (.012 if k == 1 else 0), z - (.030 if k == 1 else 0), "nero", h=.024)
            if faccia == "assonnata":                                   # palpebre a metà
                decal(c, H, arco(x, z, er * 1.17, er * 1.17, 4, 176, 12), 0, 0, "burro_2", h=.034)
                tratto(c, H, [(x - er * 1.12, z + .004), (x + er * 1.12, z + .004)], .013, h=.030)
            else:
                tratto(c, H, arco(x, z + .125, .070, .040, 150, 30, 6), .016, "biscotto", h=.012)
        decal(c, H, ellisse(.070, .046, 12), s * .315, -.075, "guancia", h=.009)
    if faccia == "assonnata":
        tratto(c, H, arco(.0, -.115, .055, .030, 200, 340), .016, h=.012)
    elif faccia == "sveglia":
        decal(c, H, ellisse(.045, .058, 12), 0, -.150, "bocca", h=.012)
    else:
        decal(c, H, arco(0, -.110, .100, .095, 180, 360, 11), 0, 0, "bocca", h=.012)
        decal(c, H, ellisse(.050, .028, 10), 0, -.172, "lingua", h=.020)
    return c


def _mescola(a, b, t):
    A, B_ = (COL.get(q, q).lstrip("#") for q in (a, b))
    return "#" + "".join("%02X" % round(int(A[i:i + 2], 16) * (1 - t) + int(B_[i:i + 2], 16) * t) for i in (0, 2, 4))


def _smalto(nome, colore):
    """Colore piatto che non prende luce, per il fondo."""
    m = materiale(nome, colore, rough=1.0, emis=1.0)
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0, 0, 0, 1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value = 0
    return m


SCHERMO = {"verticale": (6.4, 11.378), "orizzontale": (11.378, 6.4)}


def fondo(verso="verticale"):
    """Cielo prugna quasi piatto, con pochi festoni di lampadine agli angoli. Origine nel centro dello schermo; y = 0 è il cielo."""
    c = Costruttore()
    w, h = SCHERMO[verso]
    W, A = w / 2 + 1.2, h / 2 + 1.2                                     # un po' di margine per i telefoni lunghi
    n = 32
    for i in range(n):                                                  # sfumatura a fasce sottili: fra una e l'altra non si vede lo scalino
        z0, z1 = -A + 2 * A * i / n, -A + 2 * A * (i + 1) / n
        t = 1 - abs((i + .5) / n - .62) / .62
        c.aggiungi([(-W, 0, z0), (W, 0, z0), (W, 0, z1), (-W, 0, z1)], [[0, 1, 2, 3]], _smalto("cielo_%02d" % i, _mescola("prugna", "melanzana", max(0, t))), contorno=False)
    ran = random.Random(7)
    nubi = [(-w * .42, h * .02, 1.0), (w * .45, -h * .21, 1.15), (-w * .38, -h * .40, 1.3), (w * .30, h * .33, .8)] if verso == "verticale" else \
        [(-w * .16, h * .30, .9), (w * .19, -h * .10, 1.0), (-w * .30, -h * .43, 1.2), (w * .36, -h * .46, 1.2)]
    for k, (x, z, q) in enumerate(nubi):                                # nuvole lontane, appena più chiare
        for dx, dz, r in ((-.75, 0, .42), (-.25, .16, .55), (.35, .08, .50), (.85, -.04, .36)):
            c.aggiungi(*tornio([(0, 1), (.01, 0)], 20), _smalto("nuvola_%d" % (k % 2), ("nuvola", "nuvola_2")[k % 2]), M=T((x + dx * q, -.02 - .004 * k, z + dz * q)) @ Rx(90) @ Sc(r * q, r * q * .72, 1), contorno=False)
    for i in range(34 if verso == "verticale" else 30):                 # stelline spente
        x, z, r = ran.uniform(-w / 2, w / 2), ran.uniform(-h / 2, h / 2), ran.uniform(.018, .034)
        c.aggiungi([(x + a, -.05, z + b) for a, b in stella(r, 4, .38)], [list(range(8))], _smalto("stellina_fondo", "#8A67A6"), contorno=False)
    x1, z1 = w / 2, h / 2
    lun = 2.0 if verso == "verticale" else 2.5
    fest = [((-x1 - .2, z1 - 1.25), (-x1 + lun, z1 + .15)), ((x1 - lun, z1 + .15), (x1 + .2, z1 - 1.25))]
    fest += [((-x1 - .2, -z1 + .75), (-x1 + lun * .75, -z1 - .2)), ((x1 - lun * .75, -z1 - .2), (x1 + .2, -z1 + .75))]
    for j, (a, b) in enumerate(fest):
        P = []
        for i in range(15):
            t = i / 14
            P.append(Vector((a[0] + (b[0] - a[0]) * t, -.12, a[1] + (b[1] - a[1]) * t - .55 * math.sin(math.pi * t))))
        Tu(c, P, .016, "filo", 4, cont=False)
        for i in range(1, 14, 2):
            p = P[i]
            Tu(c, [p + Vector((0, 0, .01)), p - Vector((0, 0, .075))], .024, "filo", 6)
            _lampadina(c, p - Vector((0, 0, .135)), .062, ("oro", "confetto", "celeste", "burro", "smeraldo")[(i // 2 + j) % 5])
    return c


# ---------------------------------------------------------------------------
# COSE CHE CADONO: origine nel centro, il canvas le ruota
# ---------------------------------------------------------------------------
CADENTI = ["ghianda", "biscotto", "riccio", "goccia", "uovo", "sedia", "ombrellone", "teiera", "tazza", "stellina"]


def ghianda():
    c = Costruttore()
    To(c, [(-.225, 0), (-.215, .022), (-.175, .060), (-.10, .120), (0, .145), (.08, .140), (.10, .10)], 14, luminoso("oro", .55))
    To(c, [(.030, .135), (.045, .172), (.10, .170), (.155, .125), (.185, .060), (.19, 0)], 14, "marrone")
    for z, r, n, o in ((.075, .178, 11, 0), (.130, .148, 9, .5)):         # scaglie del cappuccio
        for k in range(n):
            a = 2 * math.pi * (k + o) / n
            E(c, r * math.cos(a), r * math.sin(a), z, .038, .038, .030, "marrone_2" if k % 2 else "marrone", seg=6, an=4, cont=False)
    Tu(c, [(0, 0, .18), (.012, 0, .225), (.040, 0, .255)], [.024, .020, .024], "marrone_2", 6)
    E(c, -.060, -.112, -.010, .024, .012, .052, "bianco", seg=8, an=6, cont=False, R=Ry(8))
    return c


def biscotto():
    c = Costruttore()
    n, v, f = 18, [], []
    for y, r in ((.045, .175), (.030, .212), (-.025, .216), (-.052, .180)):   # bordo un po' irregolare
        for k in range(n):
            a = 2 * math.pi * k / n
            q = r * (1 + .030 * math.sin(3 * a + 1) + .022 * math.sin(7 * a))
            v.append((q * math.cos(a), y, q * math.sin(a)))
    for i in range(3):
        f += [[i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n] for k in range(n)]
    f += [list(range(n)), list(reversed(range(3 * n, 4 * n)))]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    for fa in f:
        bm.faces.new([vs[q] for q in fa])
    c.aggiungi(*da_bm(bm), mat("biscotto"))
    for x, z, r in ((-.075, .070, .050), (.085, .035, .054), (-.010, -.090, .052)):
        To(c, [(0, r), (.022, r * .92), (.050, .012), (.054, 0)], 9, "cioccolato", M=T((x, -.050, z)) @ Rx(90), cont=False)
    for x, z in ((.02, .13), (-.13, -.04), (.12, -.08), (.03, .01), (-.07, -.03)):
        E(c, x, -.052, z, .013, .006, .013, "legno_chiaro_2", seg=6, an=4, cont=False)
    return c


def riccio():
    """Riccio di castagna: viola gelido, spine appuntite con la punta bianca. Il viola è solo suo."""
    c = Costruttore()
    c.spess = .015
    E(c, 0, 0, 0, .165, .165, .165, "riccio", seg=10, an=7)
    n = 28
    ran = random.Random(3)
    for i in range(n):                                                  # spine sparse sulla sfera (spirale aurea)
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        l = .335 * ran.uniform(.90, 1.06)
        Tu(c, [d * .10, d * (.10 + (l - .10) * .64)], [.070, .0265], "riccio", 5)
        c.aggiungi(*tornio([(0, .0270), (l - (.10 + (l - .10) * .64), 0)], 5), luminoso("punta", .25), M=T(d * (.10 + (l - .10) * .64)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), contorno=True)
    return c


def goccia():
    c = Costruttore()
    To(c, [(-.135, 0), (-.120, .065), (-.065, .118), (0, .125), (.06, .098), (.12, .055), (.175, .022), (.20, 0)], 13, "celeste")
    E(c, -.045, -.100, -.010, .022, .012, .046, "bianco", seg=8, an=6, cont=False, R=Ry(14))
    E(c, .040, -.105, -.065, .013, .010, .013, "bianco", seg=6, an=4, cont=False)
    return c


def uovo():
    c = Costruttore()
    P = [(-.33, 0), (-.315, .085), (-.255, .175), (-.15, .235), (-.02, .250), (.11, .220), (.22, .155), (.30, .075), (.33, 0)]
    To(c, P, 18, luminoso("perlato", .10))
    H = ("sfera", 0, 0, -.02, .250, .250, .33)
    for x, z, r in ((-.13, .10, .026), (.10, -.10, .034), (.05, .17, .020), (-.07, -.19, .030), (.16, .06, .022), (-.17, -.06, .018)):
        decal(c, H, ellisse(r, r * 1.1, 10), x, z, "confetto", h=.012)
    return c


def sedia():
    """Sedia pieghevole aperta, telo a righe."""
    c = Costruttore()
    K = Rz(28)
    for s in (-1, 1):
        x = s * .20
        Tu(c, [(x, .16, -.32), (x, -.14, .04), (x, -.17, .06)], .022, "legno_chiaro", 6, M=K)
        Tu(c, [(x * .86, -.17, -.32), (x * .86, .10, .02), (x * .86, .17, .34)], .022, "legno_chiaro", 6, M=K)
    for y, z in ((.11, -.26), (-.125, -.265), (.155, .30)):
        Tu(c, [(-.20, y, z), (.20, y, z)], .018, "legno_chiaro_2", 6, M=K)
    for i in range(5):                                                  # telo di seduta e schienale a strisce
        x = -.142 + .071 * i
        if i == 0:
            B(c, 0, -.02, .040, .36, .27, .020, "crema", .004, M=K)
            B(c, 0, .145, .235, .36, .020, .20, "crema", .004, R=Rx(-12), M=K)
        if i % 2 == 0:
            B(c, x, -.02, .040, .070, .276, .030, "corallo", .004, M=K, cont=False)
            B(c, x, .145, .235, .070, .030, .206, "corallo", .004, R=Rx(-12), M=K, cont=False)
    return c


def ombrellone():
    """Ombrellone da spiaggia a righe."""
    c = Costruttore()
    n = 20                                                              # due lati per spicchio, orlo a festoni
    v = [(0, 0, .325)]
    for z, r in ((.27, .160), (.17, .285), (.055, .340)):
        for k in range(n):
            a, fest = 2 * math.pi * k / n, (.024 if k % 2 and z < .1 else 0)
            v.append((r * math.cos(a), r * math.sin(a), z + fest))
    v.append((0, 0, .15))
    f = [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)]
    f += [[1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n] for i in range(2) for k in range(n)]
    sotto = [[1 + 2 * n + k, len(v) - 1, 1 + 2 * n + (k + 1) % n] for k in range(n)]
    base = c.aggiungi(v, [], mat("crema"))
    c.mats.append(mat("corallo"))
    for i, fa in enumerate(f):
        c.f.append([base + q for q in fa]), c.m.append((i % n) // 2 % 2), c.bordo.append(True), c.liscio.append(True)
    for fa in sotto:
        c.f.append([base + q for q in fa]), c.m.append(1), c.bordo.append(True), c.liscio.append(False)
    Tu(c, [(0, 0, -.36), (0, 0, .30)], .020, "legno_chiaro", 7)
    E(c, 0, 0, .345, .032, .032, .032, "oro", seg=8, an=6)
    return c


def teiera():
    c = Costruttore()
    E(c, 0, 0, -.03, .225, .215, .185, "confetto", seg=16, an=11)
    To(c, [(0, .13), (.03, .12), (.03, 0)], 14, "crema", M=T((0, 0, -.225)))
    To(c, [(0, .125), (.022, .125), (.055, .080), (.075, 0)], 14, "crema", M=T((0, 0, .125)))
    E(c, 0, 0, .222, .032, .032, .032, "oro", seg=8, an=6)
    morbido(c, [(.17, 0, -.08), (.275, 0, -.02), (.315, 0, .10)], [.065, .044, .032], "confetto", lati=9, n=4)
    Tu(c, [(-.19, 0, .06), (-.29, 0, .085), (-.335, 0, 0), (-.29, 0, -.09), (-.19, 0, -.11)], .026, "crema", 7)
    H = ("sfera", 0, 0, -.03, .225, .215, .185)
    for x, z in ((-.10, .03), (0, -.05), (.10, .03), (-.05, -.13), (.09, -.11), (0, .08)):
        decal(c, H, ellisse(.026, .026, 9), x, z, "crema", h=.010)
    return c


def tazza():
    c = Costruttore()
    To(c, [(-.13, 0), (-.13, .19), (-.108, .215), (-.095, .20), (-.10, 0)], 16, "crema")
    To(c, [(-.11, 0), (-.11, .085), (-.06, .135), (.03, .165), (.12, .175), (.132, .160), (.112, .148), (.112, 0)], 16, "celeste")
    To(c, [(.108, .140), (.118, .136), (.119, 0)], 16, "marrone", cont=False)
    Tu(c, [(.155, 0, .075), (.235, 0, .085), (.255, 0, .02), (.21, 0, -.035), (.135, 0, -.035)], .022, "celeste", 7)
    To(c, [(.012, .168), (.030, .172)], 16, "crema", cont=False)
    return c


def stellina(r=.10):
    """Una stellina della scia che punta verso il giù."""
    c = Costruttore()
    n, p = 10, stella(r, 5, .52)
    v = [(x, 0, z) for x, z in p] + [(0, -r * .32, 0), (0, r * .32, 0)]
    f = [[i, (i + 1) % n, n] for i in range(n)] + [[(i + 1) % n, i, n + 1] for i in range(n)]
    c.aggiungi(v, f, luminoso("burro", .9))
    return c


COSE = {"ghianda": ghianda, "biscotto": biscotto, "riccio": riccio, "goccia": goccia, "uovo": uovo, "sedia": sedia, "ombrellone": ombrellone, "teiera": teiera, "tazza": tazza, "stellina": stellina}


def alone(r=.45, colore="oro", forza=.55):
    """Alone sfumato, solo per i render: disco di fronte alla camera, trasparente verso il bordo."""
    nome = "alone_%s_%d" % (colore, forza * 100)
    if nome not in _MAT:
        m = bpy.data.materials.new(nome)
        if m.node_tree is None:
            m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        N = nt.nodes.new
        tc, gr, sep = N("ShaderNodeTexCoord"), N("ShaderNodeTexGradient"), N("ShaderNodeMath")
        gr.gradient_type = "SPHERICAL"
        sep.operation = "MULTIPLY"
        pot = N("ShaderNodeMath")
        pot.operation = "POWER"
        pot.inputs[1].default_value = 1.7
        sep.inputs[1].default_value = forza
        em, tr, mix, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
        em.inputs["Color"].default_value = lineare(colore)
        L = nt.links.new
        L(tc.outputs["Object"], gr.inputs["Vector"]), L(gr.outputs["Fac"], pot.inputs[0]), L(pot.outputs[0], sep.inputs[0]), L(sep.outputs[0], mix.inputs[0])
        L(tr.outputs[0], mix.inputs[1]), L(em.outputs[0], mix.inputs[2]), L(mix.outputs[0], out.inputs["Surface"])
        _MAT[nome] = m
    c = Costruttore()
    c.aggiungi(*tornio([(0, 1), (.0001, 0)], 28), _MAT[nome], M=Rx(90), contorno=False)
    c.contornato, c.scala = True, r
    return c


def numero(testo, alto=1.0):
    """Il peso da scrivere sulla pancia, con il carattere di serie di Blender: solo per i render, nel gioco lo scrive il canvas."""
    cu = bpy.data.curves.new("numero", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.offset, cu.resolution_u = str(testo), "CENTER", "CENTER", 1.38 * alto, .030 * alto, 4
    ob = bpy.data.objects.new("numero", cu)
    bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    c = Costruttore()
    c.aggiungi([tuple(v.co) for v in me.vertices], [list(p.vertices) for p in me.polygons], mat("inchiostro"), M=Rx(90), contorno=False)
    ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(ob)
    c.contornato = True
    return c


# ---------------------------------------------------------------------------
# Scena, luci, camera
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
    sc.cycles.transparent_max_bounces = 32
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


def in_scena(pezzi, x, z, k=1.0, inclina=True, gira=0.0, y=0.0, ombra=True):
    """Mette in scena un Costruttore o un elenco di pezzi montati, con il contorno; gira = gradi nel piano dello schermo."""
    A = T((x, y, z)) @ Ry(gira) @ (VISTA if inclina else I4) @ Sc(k, k, k)
    for n, c, M in (pezzi if isinstance(pezzi, list) else [("pezzo", pezzi, I4)]):
        ob = oggetto(pronto(c).mesh(n), A @ M)
        ob.visible_shadow = ombra
        s = getattr(c, "scala", None)
        if s:                                                           # l'alone è un disco di raggio 1: la sfumatura vuole la scala sull'oggetto
            ob.scale = (s, s, s)
            ob.visible_shadow = False


def col_numero(nome, peso, faccia, tromba="giu"):
    """Animale montato, con il peso scritto sulla pancia."""
    pz = animale(nome, peso, faccia, tromba)
    M = next(M for p, _, M in pz if p == "pancia")
    return pz + [("numero", numero(peso, .72), M @ T((0, -.985, -.05)))]


def ghiro_montato(posa="planata", n=2, coda_="dritta"):
    A = ANCORE_GHIRO[posa]
    return [("ghiro", ghiro(posa), I4), ("coda", coda(coda_), A["coda"]), ("guance", guance(n), A["testa"])]


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#D9D0EE", .72)
    L = 15.0
    c = Costruttore()
    c.aggiungi([(-20, 5, -20), (40, 5, -20), (40, 5, 40), (-20, 5, 40)], [[0, 1, 2, 3]], _velo("vetrina", "#77728A", 1.0), contorno=False)    # tinta piatta: non prende ombre a macchie
    oggetto(c.mesh("vetrina"))
    # 1. fondi in piccolo, luna, tana, cuscini
    in_scena(fondo("verticale"), 1.05, 13.45, .195, False, y=2)
    in_scena(fondo("orizzontale"), 3.60, 13.95, .195, False, y=2)
    for i, f in enumerate(FACCE_LUNA):
        in_scena(luna(f), 5.75 + 1.02 * i, 14.30, .80, False)
    in_scena(tana(), 5.78, 11.92, 1.18)
    for i in range(3):
        in_scena(cuscino(i), 7.45 + 1.40 * (i % 2), 12.95 - .85 * (i // 2), .72)
    in_scena(cuscino(0, True), 8.85, 12.10, .72)
    in_scena(impronta(), 3.60, 12.55, 1.25)
    for i, (n, k) in enumerate((("orsa", 3), ("orsa", 12), ("orsa", 20))):   # la pancia cresce col peso
        in_scena(col_numero(n, k, "fame" if k < 5 else "sazio"), 10.55 + (0, 1.55, 3.20)[i], 12.30, 1.0 if k < 20 else .98)
    # 2. i sette animali sul loro cuscino
    for i, n in enumerate(NOMI):
        x = 1.10 + 2.13 * i
        in_scena(cuscino(i % 3), x, 9.42)
        in_scena(col_numero(n, (9, 8, 12, 4, 7, 10, 9)[i], ("sazio", "fame", "sorpresa", "fame", "dorme", "fame", "sazio")[i]), x, 9.42 + SEDUTA - .05, y=-.05)
    # 3. ventotto facce
    lar = {"orsa": 1.04, "oca": .76, "tricheco": 1.12, "colibri": .80, "cammello": .86, "pitone": .86, "elefantina": 1.62}
    x = .10
    for n in NOMI:
        for j, f in enumerate(FACCE):
            q = [("testa", testa(n, f), I4)]
            if n == "elefantina":
                q.append(("proboscide", proboscide("alzata" if f == "sorpresa" else "giu"), I4))
            if n == "pitone" and f == "fame":
                q.append(("linguetta", linguetta(), I4))
            in_scena(q, x + lar[n] * (j % 2 + .5), 8.42 - 1.18 * (j // 2), .98)
        x += 2 * lar[n] + .09
    # 4. il ghiro, la coda, le guance
    for i, p in enumerate(POSE_GHIRO):
        x = (.95, 2.55, 4.05, 5.95)[i]
        in_scena(ghiro_montato(p, (1, 1, 2, 3)[i], "curva" if p in ("palla", "seduto") else "dritta"), x, (4.85, 4.85, 4.45, 4.38)[i], 1.12, i > 1)
    in_scena(ghiro("planata"), 8.15, 5.00, 1.12, False)
    for i, p in enumerate(POSE_CODA):
        in_scena(coda(p), 9.25 + .75 * i, 4.45, 1.12, False)
    for i in (1, 2, 3):
        in_scena(guance(i), 11.15 + 1.12 * (i - 1) + .10 * (i == 3), 4.95, 1.12, False)
    # 5. quello che cade
    for i, n in enumerate(CADENTI):
        x = .75 + 1.45 * i
        if n == "ghianda":
            in_scena(alone(.55, "oro", .45), x, 3.10, 1, False, y=1)
        in_scena(COSE[n](), x, 3.10, 1.45)
    # 6. pezzi separati: pance, mani, piedi, gobba, proboscidi
    for i, n in enumerate(NOMI):
        in_scena(pancia(n), .70 + 1.06 * i, 1.10, .46)
    for i, n in enumerate(("orsa", "oca", "tricheco", "elefantina")):
        in_scena(mano(n), 8.10 + .62 * i, 1.50, 1.15)
    for i, n in enumerate(("orsa", "oca", "tricheco", "colibri", "cammello", "elefantina")):
        in_scena(piede(n), 7.98 + .47 * i, .55, 1.05)
    in_scena(gobba(), 11.45, .85, 1.25)
    in_scena(linguetta(), 12.40, 1.45, 1.5)
    in_scena(proboscide("giu"), 13.15, 1.35, 1.35)
    in_scena(proboscide("alzata"), 14.55, 1.05, 1.35)
    luce("principale", 2.1, "#FFF1DC", direzione=(.5, 1.0, -.75), ang=8)
    luce("taglio", .6, "#C9B8FF", direzione=(-.7, .6, .2), ang=30)
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def _velo(nome, colore, forza):
    """Colore trasparente senza luce, per scie e tratteggi: solo per i render."""
    if nome not in _MAT:
        m = bpy.data.materials.new(nome)
        if m.node_tree is None:
            m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        em, tr, mix, out = (nt.nodes.new("ShaderNode" + q) for q in ("Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
        em.inputs["Color"].default_value = lineare(colore)
        mix.inputs[0].default_value = forza
        nt.links.new(tr.outputs[0], mix.inputs[1]), nt.links.new(em.outputs[0], mix.inputs[2]), nt.links.new(mix.outputs[0], out.inputs["Surface"])
        _MAT[nome] = m
    return _MAT[nome]


def render_scena():
    """Un biscotto al tricheco, la sua pancia passa quella dell'orsa e il giù diventa lui: il mucchio si stacca dall'orsa,
    attraversa il cielo di traverso, e quello che sta in basso cade verso l'alto. Il ghiro vola in mezzo alla valanga."""
    sc = svuota_scena()
    mondo(sc, "#C3B2EE", .62)
    in_scena(fondo("verticale"), 0, 0, 1, False, y=7)
    GIU = Vector((-1.88, 0, -.42))                                      # la pancia del tricheco: tutto va lì
    posti = [("oca", -1.98, 2.62, 6, "fame", 1), ("orsa", 1.92, 2.72, 11, "sorpresa", 0), ("colibri", 2.22, .52, 4, "fame", 2),
             ("elefantina", 1.62, -2.05, 8, "fame", 1), ("tricheco", -1.88, -1.75, 12, "sazio", 0)]
    in_scena(alone(2.0, "oro", .42), -1.88, -.55, 1, False, y=3)
    in_scena(alone(1.25, "burro", .40), .05, 4.72, 1, False, y=3.2)              # aloni mai sullo stesso piano: farebbero macchie
    for n, x, z, peso, f, tono in posti:
        in_scena(cuscino(tono, n == "tricheco"), x, z, 1.0)
        in_scena(col_numero(n, peso, f), x, z + SEDUTA - .05, 1.0, y=-.05)
    in_scena(impronta(), 1.92, 2.90, .95, y=-1.2)                       # l'orsa era il giù fino a un attimo fa
    in_scena(luna("sveglia"), .05, 4.72, .84, False, y=1)
    in_scena(alone(1.15, "finestra", .28), .42, .95, 1, False, y=3.4)
    in_scena(tana(), .42, .20, 1.0, gira=-6, y=.6)

    def verso(x, z):
        d = GIU - Vector((x, 0, z))
        return d.normalized(), math.degrees(math.atan2(-d.x, -d.z))     # Ry(g) porta -Z nella direzione della caduta

    fila = []

    def cade(cosa, x, z, k=1.0, giro=None, scia=.75, larga=.10, col="burro", y=-3.0):
        d, g = verso(x, z)
        fila.append(1)
        y -= .013 * len(fila)                                           # mai due veli trasparenti sullo stesso piano: farebbero macchie
        if cosa == "ghianda":
            in_scena(alone(.40, "oro", .50), x, z, 1, False, y=y + .6)
        if scia:
            c = Costruttore()
            lastra(c, [(-larga, 0), (larga, 0), (0, scia)], 0, .004, _velo("scia_" + col, col, .30 if col == "burro" else .20))
            c.contornato = True
            in_scena(c, x - d.x * .02, z - d.z * .02, 1, False, gira=g, y=y + .4, ombra=False)
        in_scena(COSE[cosa](), x, z, k, False, gira=g if giro is None else giro, y=y, ombra=False)

    # la valanga: un mucchio d'oro con due ricci in mezzo, fitta vicino all'orsa e sgranata verso il tricheco
    for x, z, k in ((1.02, 3.62, 1.0), (.82, 3.22, 1.05), (1.12, 3.02, .95), (.42, 3.50, 1.0), (.52, 2.92, 1.05), (.10, 3.10, .95), (.20, 2.58, 1.05), (-.32, 2.88, 1.0),
                    (-.22, 2.28, 1.05), (-1.62, 1.98, .95), (-.50, -.62, 1.0), (-1.98, 1.42, 1.0), (-2.52, .92, 1.0)):
        cade("ghianda", x, z, k)
    cade("riccio", -.72, 2.60, .84, giro=20, col="riccio")
    cade("riccio", .02, 1.98, .78, giro=70, col="riccio")
    # quello che stava in basso ora sale: ombrellone, sedia, teiera, tazza, gocce
    cade("ombrellone", .35, -2.75, 1.35, giro=205, scia=1.15, larga=.24, col="lilla")
    cade("teiera", -.55, -4.15, 1.15, giro=-28, scia=1.0, larga=.19, col="lilla")
    cade("sedia", 1.72, -4.25, 1.15, giro=34, scia=1.1, larga=.20, col="lilla")
    cade("tazza", -2.15, -3.75, 1.10, giro=18, scia=.9, larga=.16, col="lilla")
    cade("ghianda", -1.28, -3.05, 1.0)
    cade("ghianda", .78, -3.75, 1.0)
    cade("ghianda", -.02, -1.45, 1.0)
    cade("riccio", 2.62, -3.10, .80, giro=10, col="riccio")
    # il ghiro in planata verso il nuovo giù, con le guance ancora piene
    gx, gz = -1.02, 1.34
    d, g = verso(gx, gz)
    in_scena(alone(1.0, "perla_3", .30), gx, gz, 1, False, y=-3.2)
    in_scena(ghiro_montato("planata", 2, "dritta"), gx, gz, 1.0, False, gira=g, y=-4.5, ombra=False)
    # la scia di stelline punta il giù; il biscotto lanciato sta arrivando sulla pancia
    for x, z, r in ((-1.46, .86, .095), (-1.60, .62, .075)):
        in_scena(stellina(r), x + .10, z, 1, False, gira=g, y=-4, ombra=False)
    in_scena(biscotto(), -1.22, -.02, .95, False, gira=20, y=-3.4, ombra=False)
    for i in range(5):                                                  # tratti dell'arco del biscotto, dal ghiro alla pancia
        a = rad(16 - 15 * i)
        c = Costruttore()
        B(c, 0, 0, 0, .030, .01, .100, luminoso("crema", .8), .004, cont=False)
        c.contornato = True
        in_scena(c, -1.02 + .30 * math.sin(rad(28 + 28 * i)) + .06, .80 - .135 * i, 1, False, gira=math.degrees(a) * -1 + 180, y=-3.3, ombra=False)
    luce("principale", 2.0, "#FFE9CC", direzione=(.55, 1.0, -.80), ang=8)
    luce("taglio", .9, "#B79CFF", direzione=(-.8, .35, .25), ang=30)
    luce("controluce", .7, "#FFB6D0", direzione=(-.35, -.8, -.7), ang=20)
    camera(sc, (0, -40, 0), (0, 0, 0), orto=11.378)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def _uno(nome, c, base=True):
    """Un solo pezzo, con l'origine riportata alla base."""
    return [(nome, c.appoggia() if base else c, I4)]


def cataloghi():
    """Nome del file -> funzione che dà i pezzi [(nome, Costruttore, Matrix)]. Origine alla base, tranne i ritagli da
    sovrapporre (teste, guance, mani, proboscidi, linguetta), che tengono il loro punto di montaggio."""
    out = {"ghiro-" + p: lambda p=p: _uno("ghiro", ghiro(p)) for p in POSE_GHIRO}
    out.update({"ghiro-coda-" + p: lambda p=p: _uno("coda", coda(p), False) for p in POSE_CODA})
    out.update({"ghiro-guance-%d" % n: lambda n=n: _uno("guance", guance(n), False) for n in (1, 2, 3)})
    for n in NOMI:                                                      # l'animale montato a peso 7, a pezzi con i loro nomi
        out[n] = lambda n=n: animale(n, 7, "fame")
        out.update({"%s-testa-%s" % (n, f): lambda n=n, f=f: _uno("testa", testa(n, f), False) for f in FACCE})
    out["elefantina-proboscide-alzata"] = lambda: _uno("proboscide", proboscide("alzata"), False)
    out["pitone-linguetta"] = lambda: _uno("linguetta", linguetta(), False)
    out.update({"cuscino-%d" % (i + 1): lambda i=i: _uno("cuscino", cuscino(i)) for i in range(3)})
    out["cuscino-acceso"] = lambda: _uno("cuscino", cuscino(0, True))
    out["impronta"] = lambda: _uno("impronta", impronta())
    out["tana"] = lambda: _uno("tana", tana())
    out.update({"luna-" + f: lambda f=f: _uno("luna", luna(f)) for f in FACCE_LUNA})
    out.update({"fondo-" + v: lambda v=v: _uno("fondo", fondo(v)) for v in SCHERMO})
    out.update({n: lambda n=n: _uno(n, COSE[n]()) for n in CADENTI})
    return out


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        for d in (1.0, .9, .8, .7, .65, .6, .55, .5, .42, .35):                   # si alleggerisce finché sta sotto il limite
            DETTAGLIO[0], _BLOCCHI[0] = d, 0                              # stesso file anche se si esporta da solo
            pezzi = f()
            tot = sum(pronto(c).triangoli() for _, c, _ in pezzi)
            if tot < LIMITE:
                break
        DETTAGLIO[0] = 1.0
        pulisci_oggetti()
        for n, c, M in pezzi:
            oggetto(c.mesh(n, per_glb=True), M, nome=n)
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True, export_yup=True,
                                  export_animations=False, export_materials="EXPORT")
        rep[nome] = (tot, d)
    print("TRIANGOLI E DETTAGLIO:", rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v[0] >= LIMITE})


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
