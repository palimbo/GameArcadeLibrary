"""
Toc Toc, Sei Sveglio? - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera sta verso -Y (ortografica).
Le misure sono quelle della scheda: l'uovo in cui si sta è alto 6 e largo 4,4; con 72 punti del canvas per
unità lo schermo verticale è 5,0 x 8,89. Ogni modello ha l'origine alla base (z = 0), al centro in x.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome),
oppure un dizionario di Costruttori con la stessa origine, dal più lontano al più vicino):
    protagonista(posa)       POSE = fermo, becco (toc), ala (fru), zampa (grat), schiena (tum); alto 1,2, ciuffo a parte
    fratello(faccia)         FACCE = sicuro, dubbioso, confuso, spaventato, felice, dorme; alto 0,8, SENZA ciuffo
    ciuffo(posa)             CIUFFI = dritto, storto, floscio; si monta in ANCORA_CIUFFO
    accessorio(carattere)    CARATTERI = fifone, sognatore, testardo, chiacchierone, poeta; stessa origine del fratello
    abbraccio()              i due fuori dall'uovo, all'alba
    guscio(largo)            {"fondo", "vene", "bordo"}: l'interno dell'uovo (6 x 4,4, o 4,6 x 5,8 se largo)
    crepa(n, largo)          n = 1..4 (5 per Facile), stessa origine del guscio: si sovrappongono; superficie(x, z, largo) dà la y
    uovo(tipo)               {"retro", "fronte"}: tipo = fratello | cuculo; il pulcino va in mezzo (z = 0,10)
    mezzo_guscio(parte, tipo)   parte = sotto | sopra; tipo = fratello | mio | cuculo
    ombra(chi)               sagome scure con i bordi sfumati (alfa per vertice), falco e gatto con le punte
    figurina(chi)            {"figurina", "punte"}: le stesse, nitide, avorio; dove(lato) l'ovetto sinistra | sopra | destra
    tavoletta(righe)         corteccia larga 3, righe x 3 colonne; caselle(righe) dà i centri
    ramo()  serpente(posa)   ramo con cinque tacche: TACCHE dà le altezze; POSE_SERPENTE = ascolta, sale, scivola
    nuvoletta(chi, verso, giu)   chi = fratello | serpente; verso = -1 | 1, da che parte vanno le bollicine; giu = sotto o sopra
    nido(alba)               {"retro", "fronte"}; quello che ci sta dentro va in mezzo (y = 0, z = 0,34)
    fondale_notte()  fondale_alba()   sfondi 10 x 9: si tagliano in verticale e in orizzontale
    albero(pagina)           pagina = radici | seguito (si ripete in altezza ogni PASSO_ALBERO); posatoi(pagina) dà i dodici posti
    uccellino(tinta, posa)   TINTE = sei colori, POSE_UCCELLINO = zitto, canta
Specchiare: Sc(-1, 1, 1). I segni dei colpi (cerchio, ventaglio, graffi, onda) nel gioco li disegna il canvas:
segno(colpo) qui serve solo alla scena.

Stile: facce piatte, palette «Dentro l'ambra», contorno bruno sottile (Solidify a normali invertite). Verde solo per
chi ascolta di nascosto (serpente e cuculo), celeste e pesca solo per l'alba.
"""

import bpy
import bmesh
import math
import os
import random
import sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

# ---------------------------------------------------------------------------
# Parametri generali (main() li cambia secondo gli argomenti)
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = QUI
PROVA = False
CAMPIONI = 48
THREAD = 0
rad = math.radians

# Palette «Dentro l'ambra»
COL = {
    "ambra": "#F0A24A", "miele": "#E3A653", "cannella": "#A8622E", "guscio": "#7A3A14", "ombra": "#3B1A0C", "lume": "#FFE3B3",
    "avorio": "#FFF6E3", "crepa": "#FFF1CF", "celeste": "#BFE3EA", "pesca": "#FFC9A0", "oliva": "#3E4A1E", "cuculo": "#B9A24A",
    "rametti": "#8C6B4A", "salvia": "#9DB08A",
    # derivati
    "contorno": "#2E1308", "inchiostro": "#24100A",
    "cannella_2": "#C07A3E", "cannella_3": "#8A4A20", "cannella_pancia": "#D79A5C",
    "miele_2": "#F2C078", "miele_3": "#C98A3C", "miele_pancia": "#FBDDA2",
    "becco": "#E2761B", "becco_2": "#B95812", "gola": "#6E2414", "lingua": "#E08A6A", "guancia": "#E58A55", "zampe": "#D9782A",
    "bordo_guscio": "#C9803E", "vena": "#A9541F", "macchia": "#8A4518", "dentro": "#FFEFD2",
    "oliva_2": "#59682C", "oliva_3": "#7E8C42", "oliva_nube": "#333D18",
    "cuculo_2": "#8E7B33", "cuculo_macchia": "#6B5D26",
    "corteccia": "#6A4526", "corteccia_2": "#8A5E36", "corteccia_3": "#4C2F18", "legno": "#D9A96A", "legno_2": "#B98549", "scavo": "#3F2412",
    "rametti_2": "#A98660", "rametti_3": "#6B4E34", "muschio_notte": "#5A4326", "muschio": "#8FA36A",
    "nube": "#7A3F1A", "nube_bordo": "#FFE3B3",
    "salvia_2": "#B4C4A0", "salvia_3": "#7F946E", "tronco": "#9A7350", "tronco_2": "#B08A64", "tronco_3": "#7A5839",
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




def colorato(nome, emis=0.0, alfa=False, rough=0.8, piatto=False):
    """Materiale che prende il colore (e l'alfa) dai vertici, attributo «Col». emis: quanta luce propria dello
    stesso colore; nei .glb si usa la versione senza luce propria (lì l'emissione per vertice non esiste).
    piatto: solo luce propria, il colore esce identico (per i fondali)."""
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    if piatto:
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        bsdf.inputs["Specular IOR Level"].default_value = 0
        emis = 1.0
    else:
        nt.links.new(at.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emis:
        nt.links.new(at.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emis
    if alfa:
        nt.links.new(at.outputs["Alpha"], bsdf.inputs["Alpha"])
    _MAT[nome] = m
    m["alfa"] = alfa
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici (con colore facoltativo), facce e materiali
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self, spess=None):
        self.v, self.c, self.f, self.m, self.mats, self.bordo, self.liscio = [], [], [], [], [], [], []
        self.spess = SPESS if spess is None else spess

    def aggiungi(self, verts, facce, mat, M=None, contorno=True, colori=None, liscio=False):
        """colori: un colore RGBA lineare per vertice (per i materiali colorato())."""
        o = len(self.v)
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
        self.c += list(colori) if colori is not None else [(1, 1, 1, 1)] * len(verts)
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        gira = M is not None and M.determinant() < 0        # uno specchio rovescia le facce
        for fa in facce:
            fa = [o + i for i in fa]
            self.f.append(fa[::-1] if gira else fa)
            self.m.append(mi)
            self.bordo.append(contorno)
            self.liscio.append(liscio)
        return o

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore (con i suoi materiali, i colori e i flag di contorno)."""
        o = len(self.v)
        gira = M is not None and M.determinant() < 0
        for p in altro.v:
            self.v.append(tuple(M @ Vector(p)) if M is not None else tuple(p))
        self.c += altro.c
        for fa, mi, b, l in zip(altro.f, altro.m, altro.bordo, altro.liscio):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            fa = [o + i for i in fa]
            self.f.append(fa[::-1] if gira else fa)
            self.m.append(self.mats.index(mat))
            self.bordo.append(b)
            self.liscio.append(l)
        return self

    def trasforma(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        if M.determinant() < 0:
            self.f = [f[::-1] for f in self.f]
        return self

    def zmin(self):
        return min(p[2] for p in self.v)

    def appoggia(self, dz=None):
        """Porta l'origine alla base: z minima = 0 (o sposta di -dz se dato)."""
        z = self.zmin() if dz is None else dz
        self.v = [(p[0], p[1], p[2] - z) for p in self.v]
        return self

    def contorna(self, spess, materiale_=None, quali=True):
        """Contorno scuro: Solidify (offset +1, normali invertite, senza bordo) applicato
        alle sole facce marcate; del risultato si tiene il guscio esterno, materiale «contorno»."""
        idx = [i for i, b in enumerate(self.bordo) if b == quali]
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
            elif per_glb and "alfa" in m:
                m = colorato(m.name + "_glb", 0.0, bool(m["alfa"]))
            me.materials.append(m)
        if any("alfa" in m for m in self.mats):
            at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            at.data.foreach_set("color", [x for c in self.c for x in c])
        for p, mi, l in zip(me.polygons, self.m, self.liscio):
            p.material_index = mi
            p.use_smooth = l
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
I4 = Matrix.Identity(4)
SPESS = 0.013                 # spessore del contorno
FR = Rx(90)                   # quello che è steso (x, y, spessore in su) si alza in piedi, davanti verso -Y
FINITURE = {"inchiostro": 0.10, "becco": 0.45, "becco_2": 0.5, "oliva": 0.45, "oliva_2": 0.45, "avorio": 0.6}


FINE = 2                      # contorno a metà spessore, per le piumette: da lontano non fanno rumore


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=FINITURE.get(nome, 0.75))


def piatto(nome):
    """Colore pieno che non prende né luce né ombra: esce identico alla palette (fondali)."""
    chiave = "piatto_" + nome.strip("#")
    if chiave not in _MAT:
        m = materiale(chiave, "#000000", rough=1.0)
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Specular IOR Level"].default_value = 0
        b.inputs["Emission Color"].default_value = lineare(nome)
        b.inputs["Emission Strength"].default_value = 1.0
    return _MAT[chiave]


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (occhi, crepe, segni)."""
    return materiale(nome + "_luce", nome, emis=forza)


def _m(col):
    return mat(col) if isinstance(col, str) else col


def pronto(c):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        if c.spess:
            c.contorna(c.spess)
            c.contorna(c.spess * .5, quali=FINE)
        c.contornato = True
    return c


def E(c, p, r, col, R=I4, seg=10, an=7, cont=True, M=I4):
    """Ellissoide di centro p e raggi r."""
    c.aggiungi(*sfera(seg, an), _m(col), M=M @ T(p) @ R @ Sc(*r), contorno=cont)


def Tu(c, pti, r, col, lati=6, cont=True, M=I4, piatto=1.0):
    """Tubetto lungo una polilinea."""
    c.aggiungi(*tubo(pti, r, lati, piatto), _m(col), M=M, contorno=cont)


def lastra(c, poli, z, spess, col, cont=False, M=I4):
    """Poligono (x, y) spesso, steso: base in z, faccia di sopra in z + spess. Regge anche i contorni concavi."""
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
    c.aggiungi(*da_bm(bm, False), _m(col), M=M @ T((0, 0, z)), contorno=cont)


def ellisse(rx, rz, n=12, a0=0.0, a1=360.0, x=0.0, z=0.0):
    k = n if abs(a1 - a0) >= 359.9 else n - 1
    return [(x + rx * math.cos(rad(a0 + (a1 - a0) * i / k)), z + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


def curva(pti, n=5):
    """Curva morbida (Catmull-Rom) che passa per i punti dati; ogni punto può avere quante coordinate si vuole."""
    P = [tuple(p) for p in pti]
    P = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + P + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                             for p, q, r, s in zip(a, b, c, d)))
    out.append(P[-2])
    return out


def sfuma(tappe, t):
    """Colore RGB sRGB fra tappe [(t, nome)], reso lineare."""
    t = min(max(t, tappe[0][0]), tappe[-1][0])
    for (t0, a), (t1, b) in zip(tappe[:-1], tappe[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            h = [COL.get(q, q).lstrip("#") for q in (a, b)]
            v = [int(h[0][i:i + 2], 16) * (1 - k) + int(h[1][i:i + 2], 16) * k for i in (0, 2, 4)]
            return lineare("#%02X%02X%02X" % tuple(int(round(x)) for x in v))[:3]


def gradino(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------
# Sagome: forme disegnate con le distanze, da cui escono contorni, sfumature e punte
# ---------------------------------------------------------------------------
def _cerchio(X, Z, x, z, rx, rz=None, gira=0.0):
    rz = rx if rz is None else rz
    ca, sa = math.cos(rad(gira)), math.sin(rad(gira))
    u, w = (X - x) * ca + (Z - z) * sa, -(X - x) * sa + (Z - z) * ca
    return (np.sqrt((u / rx) ** 2 + (w / rz) ** 2) - 1) * min(rx, rz)


def _fuso(X, Z, a, b, r1, r2):
    """Capsula che si assottiglia da a (raggio r1) a b (raggio r2)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(X - a[0] - t * dx, Z - a[1] - t * dz) - (r1 + (r2 - r1) * t)


def _poli(X, Z, P):
    """Distanza con segno da un poligono (negativa dentro)."""
    d = np.full(np.shape(X), 1e9)
    dentro = np.zeros(np.shape(X), bool)
    n = len(P)
    for i in range(n):
        ax, az = P[i]
        bx, bz = P[(i + 1) % n]
        dx, dz = bx - ax, bz - az
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / max(dx * dx + dz * dz, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - t * dx, Z - az - t * dz))
        if az != bz:
            dentro ^= ((az > Z) != (bz > Z)) & (X < (bx - ax) * (Z - az) / (bz - az) + ax)
    return np.where(dentro, -d, d)


def _catena(X, Z, pti, n=5):
    """Fusi in fila lungo una curva di punti (x, z, raggio)."""
    q = curva(pti, n)
    d = None
    for a, b in zip(q[:-1], q[1:]):
        e = _fuso(X, Z, a, b, a[2], b[2])
        d = e if d is None else np.minimum(d, e)
    return d


def _fondi(k, *ds):
    """Unione morbida: i pezzi si raccordano invece di fare spigolo."""
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(.5 + .5 * (e - d) / k, 0, 1)
        d = e * (1 - h) + d * h - k * h * (1 - h)
    return d


def _falco(X, Z):
    """In picchiata, visto da sotto: ali a falce appuntite, coda a ventaglio, becco adunco di profilo a destra."""
    ds = [_cerchio(X, Z, .02, .02, .17, .36, 8), _cerchio(X, Z, .06, .46, .155)]
    for s in (-1, 1):
        ala = [(s * .06, .14), (s * .32, .34), (s * .62, .40), (s * 1.0, .10), (s * .79, .11), (s * .75, -.04), (s * .60, .02), (s * .54, -.14), (s * .40, -.05), (s * .32, -.20), (s * .10, -.12)]
        ds.append(_poli(X, Z, ala))
    coda = [(-.08, -.22), (-.26, -.62), (-.12, -.55), (-.05, -.66), (.03, -.55), (.13, -.63), (.14, -.24)]
    becco = [(.14, .57), (.34, .49), (.33, .33), (.26, .41), (.14, .39)]
    return np.minimum(_fondi(.05, *ds, _poli(X, Z, coda)), _poli(X, Z, becco))


def _gatto(X, Z):
    """Di profilo verso destra, schiena inarcata, coda dritta a uncino."""
    ds = [_catena(X, Z, [(-.36, .52, .19), (-.12, .64, .19), (.16, .58, .20), (.34, .54, .18)]), _cerchio(X, Z, .56, .74, .205, .185)]
    for x, d in ((-.46, -.05), (-.28, .05), (.24, -.04), (.42, .06)):
        ds.append(_catena(X, Z, [(x, .46, .10), (x + d * .4, .26, .062), (x + d, .05, .052), (x + d + .06, .045, .045)]))
    ds.append(_catena(X, Z, [(-.44, .56, .09), (-.62, .76, .07), (-.62, 1.02, .062), (-.54, 1.20, .056), (-.40, 1.26, .045), (-.33, 1.18, .03)]))
    d = _fondi(.05, *ds)
    for x in (.42, .64):
        d = np.minimum(d, _poli(X, Z, [(x - .09, .84), (x + (-.02 if x < .5 else .05), 1.07), (x + .10, .86)]))
    return np.minimum(d, _poli(X, Z, [(.70, .76), (.80, .70), (.70, .62)]))


def _mamma(X, Z):
    """Di fronte, tonda, le ali aperte e tonde come un abbraccio, il ciuffo dei suoi piccoli."""
    ds = [_cerchio(X, Z, 0, .48, .33, .38), _cerchio(X, Z, 0, .93, .21)]
    for s in (-1, 1):
        ds.append(_catena(X, Z, [(s * .18, .60, .15), (s * .46, .80, .13), (s * .70, .98, .10)]))
        for x, z, a in ((.88, .92, .085), (.80, .74, .095), (.66, .58, .10), (.50, .46, .10)):
            ds.append(_fuso(X, Z, (s * .48, .78), (s * x, z), .09, a))
    d = _fondi(.05, *ds)
    for a, b in (((0, 1.10), (-.02, 1.30)), ((-.02, 1.10), (-.13, 1.25)), ((.02, 1.10), (.10, 1.26))):
        d = np.minimum(d, _fuso(X, Z, a, b, .05, .022))
    for s in (-1, 1):
        d = np.minimum(d, _fuso(X, Z, (s * .12, .16), (s * .14, .02), .035, .03))
        d = np.minimum(d, _fuso(X, Z, (s * .06, .02), (s * .22, .02), .025, .025))
    return d


def _goccia(X, Z, x, z, k, gira=24):
    ca, sa = math.cos(rad(gira)), math.sin(rad(gira))
    p = [(x + k * (.17 * math.cos(a) * (1 if math.sin(a) < 0 else 1 - math.sin(a) ** 1.4)), z + k * (.17 * math.sin(a) if math.sin(a) < 0 else .42 * math.sin(a)))
         for a in (2 * math.pi * i / 28 for i in range(28))]
    return _poli(X, Z, [(x + (q[0] - x) * ca - (q[1] - z) * sa, z + (q[0] - x) * sa + (q[1] - z) * ca) for q in p])


def _pioggia(X, Z):
    return np.minimum(np.minimum(_goccia(X, Z, -.34, .56, 1.0, -24), _goccia(X, Z, .08, .22, 1.12, -24)), _goccia(X, Z, .38, .74, .92, -24))


def _luna(X, Z):
    return np.maximum(_cerchio(X, Z, 0, .5, .5), -_cerchio(X, Z, .25, .60, .42))


def _civetta(X, Z):
    """Di fronte sul suo rametto, ciuffetti a punta e due occhi che bucano l'ombra."""
    d = _fondi(.06, _cerchio(X, Z, 0, .50, .34, .42), _cerchio(X, Z, 0, .90, .33, .27))
    for s in (-1, 1):
        d = np.minimum(d, _poli(X, Z, [(s * .10, 1.10), (s * .33, 1.32), (s * .33, .92)]))
        d = np.minimum(d, _fuso(X, Z, (s * .30, .66), (s * .36, .26), .10, .05))
        d = np.minimum(d, _fuso(X, Z, (s * .13, .14), (s * .13, .03), .05, .05))
        d = np.maximum(d, -np.maximum(_cerchio(X, Z, s * .135, .93, .095), -_cerchio(X, Z, s * .125, .925, .042)))
    d = np.minimum(d, _poli(X, Z, [(-.045, .86), (.045, .86), (0, .75)]))
    return np.minimum(d, _catena(X, Z, [(-.62, .02, .05), (-.2, .035, .055), (.3, .02, .05), (.62, .07, .035)]))


SAGOME = {"falco": _falco, "gatto": _gatto, "mamma": _mamma, "pioggia": _pioggia, "luna": _luna, "civetta": _civetta}
CHI = ("falco", "gatto", "mamma", "pioggia", "luna")
LARGHEZZA_OMBRA = {"falco": 1.70, "gatto": 1.25, "mamma": 1.75, "pioggia": 1.05, "luna": .86, "civetta": 1.15}     # senza punte
PERICOLI = ("falco", "gatto")


def _livello(F, xs, zs, liv):
    """Contorni chiusi della griglia F al livello dato (marching squares), come liste di punti (x, z)."""
    G = F - liv
    G = np.where(G == 0, 1e-9, G)
    seg = {}
    nz, nx = G.shape

    def taglio(i0, j0, i1, j1):
        t = G[i0, j0] / (G[i0, j0] - G[i1, j1])
        return ((i0, j0, i1, j1), (xs[j0] + t * (xs[j1] - xs[j0]), zs[i0] + t * (zs[i1] - zs[i0])))
    punti = {}
    for i in range(nz - 1):
        for j in range(nx - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            s = [G[a] < 0 for a in q]
            if all(s) or not any(s):
                continue
            tagli = []
            for k in range(4):
                a, b = q[k], q[(k + 1) % 4]
                if s[k] != s[(k + 1) % 4]:
                    chiave, p = taglio(*min(a, b), *max(a, b))
                    punti[chiave] = p
                    tagli.append((chiave, s[k]))        # vero = si esce dalla forma
            for k, (ch, esce) in enumerate(tagli):      # la forma resta sempre dallo stesso lato
                if esce:
                    seg[ch] = tagli[(k + 1) % len(tagli)][0]
    out = []
    while seg:
        inizio = min(seg)
        giro, k = [], inizio
        while k in seg:
            giro.append(punti[k])
            k = seg.pop(k)
        if len(giro) > 5:
            out.append(giro)
    return out


def _sfoltisci(P, eps):
    """Douglas-Peucker su un contorno chiuso."""
    def dp(a, b):
        if b - a < 2:
            return []
        ax, az = P[a % n]
        bx, bz = P[b % n]
        L = math.hypot(bx - ax, bz - az) or 1e-9
        k, m = max(((abs((bx - ax) * (P[i % n][1] - az) - (bz - az) * (P[i % n][0] - ax)) / L, i) for i in range(a + 1, b)), key=lambda q: q[0])
        return dp(a, m) + [m] + dp(m, b) if k > eps else []
    n = len(P)
    lon = max(range(n), key=lambda i: math.dist(P[0], P[i]))
    return [P[i % n] for i in [0] + dp(0, lon) + [lon] + dp(lon, n)]


_SAG = {}


def sagoma(chi):
    """(griglia x, griglia z, distanze vere, contorni) della sagoma, nella misura finale e con la base in z = 0."""
    if chi in _SAG:
        return _SAG[chi]
    f, passo = SAGOME[chi], .012
    xs, zs = np.arange(-1.25, 1.25, passo), np.arange(-1.0, 1.6, passo)
    X, Z = np.meshgrid(xs, zs)
    giri = _livello(f(X, Z), xs, zs, 0.0)
    x0, x1 = min(p[0] for g in giri for p in g), max(p[0] for g in giri for p in g)
    z0 = min(p[1] for g in giri for p in g)
    k = LARGHEZZA_OMBRA[chi] / (x1 - x0)
    giri = [_sfoltisci([((x - (x0 + x1) / 2) * k, (z - z0) * k) for x, z in g], .006) for g in giri]
    alto = max(p[1] for g in giri for p in g)
    lar = LARGHEZZA_OMBRA[chi] / 2 + .5
    xs, zs = np.arange(-lar, lar, .025), np.arange(-.5, alto + .5, .025)
    X, Z = np.meshgrid(xs, zs)
    D, est = None, []
    for g in giri:                                   # contorni esterni (antiorari) e buchi (orari)
        e = _poli(X, Z, g)
        pos = _area(g) > 0
        est.append(pos)
        if pos:
            D = e if D is None else np.minimum(D, e)
    for g, pos in zip(giri, est):
        if not pos:
            D = np.maximum(D, -_poli(X, Z, g))
    for g, pos in zip(giri, est):                    # isole dentro i buchi (le pupille della civetta)
        if pos and any(not q and _poli(np.array(g[0][0]), np.array(g[0][1]), h) < 0 for h, q in zip(giri, est)):
            D = np.minimum(D, _poli(X, Z, g))
    _SAG[chi] = (xs, zs, D, [g for g, p in zip(giri, est) if p])
    return _SAG[chi]


def _area(P):
    return .5 * sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))


def _passi_uguali(P, passo):
    """Punti a distanza regolare lungo un contorno chiuso, con la direzione verso fuori."""
    lun = [math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
    tot = sum(lun)
    n = max(3, int(round(tot / passo)))
    out, i, fatto = [], 0, 0.0
    verso = 1 if _area(P) > 0 else -1
    for k in range(n):
        s = tot * k / n
        while fatto + lun[i] < s:
            fatto += lun[i]
            i += 1
        a, b = P[i], P[(i + 1) % len(P)]
        t = (s - fatto) / max(lun[i], 1e-9)
        d = ((b[0] - a[0]) / max(lun[i], 1e-9), (b[1] - a[1]) / max(lun[i], 1e-9))
        out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), d[1] * verso, -d[0] * verso))
    return out


def _punte(chi, distanza=.15, passo=.15, lung=.15):
    """Triangolini attorno alla sagoma, che guardano in fuori: il segno del pericolo."""
    xs, zs, D, _ = sagoma(chi)
    # l'anello segue una distanza ammorbidita, così nelle rientranze le punte non si accavallano
    A = D.copy()
    for _i in range(45):
        A = (np.roll(A, 1, 0) + np.roll(A, -1, 0) + np.roll(A, 1, 1) + np.roll(A, -1, 1) + A) / 5
    giro = max(_livello(A, xs, zs, distanza), key=lambda g: abs(_area(g)))
    out = []
    for i, (x, z, nx, nz) in enumerate(_passi_uguali(giro, passo)):
        l, b = lung * (1.0 if i % 2 else .72), .052
        out.append([(x - nz * b, z + nx * b), (x + nz * b, z - nx * b), (x + nx * l, z + nz * l)])
    return out


def ombra(chi, punte=None):
    """Ombra sul guscio: scura al centro, già sfumata ai bordi con l'alfa dei vertici."""
    c = Costruttore(0)
    xs, zs, D, giri = sagoma(chi)
    largo, dentro = .075, -.055
    pti = []
    for liv in (-.055, -.02, .015, .045, .075):
        for g in _livello(D, xs, zs, liv):
            pti += [Vector(p) for p in _sfoltisci(g, .004)]
    for i in range(len(zs)):                         # fitti nella fascia che sfuma, radi dove l'ombra è piena
        for j in range(len(xs)):
            q = 7 if D[i, j] < -.09 else 2
            if D[i, j] < .07 and i % q == 0 and j % q == 0:
                pti.append(Vector((xs[j], zs[i])))
    v, _, f, *_r = delaunay_2d_cdt(pti, [], [], 0, .004)

    def dist(p):
        j, i = (p[0] - xs[0]) / .025, (p[1] - zs[0]) / .025
        a, b = int(i), int(j)
        a, b = min(max(a, 0), len(zs) - 2), min(max(b, 0), len(xs) - 2)
        u, w = i - a, j - b
        return (D[a, b] * (1 - w) + D[a, b + 1] * w) * (1 - u) + (D[a + 1, b] * (1 - w) + D[a + 1, b + 1] * w) * u
    ds = [dist(p) for p in v]
    col = lineare("ombra")[:3]
    alfa = [.90 * (1 - gradino(dentro, largo, d)) for d in ds]
    f = [t for t in f if max(alfa[i] for i in t) > .02 and all(dist((v[t[i - 1]] + v[t[i]]) / 2) < largo + .008 for i in range(len(t)))]
    f = [t if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in map(list, f)]
    usati = sorted({i for t in f for i in t})
    ri = {i: k for k, i in enumerate(usati)}
    m = colorato("ombra_sfumata", alfa=True, rough=1.0)
    c.aggiungi([(v[i][0], 0, v[i][1]) for i in usati], [[ri[i] for i in t] for t in f], m, contorno=False, colori=[(*col, alfa[i]) for i in usati])
    if chi in PERICOLI if punte is None else punte:
        for t in _punte(chi):
            c.aggiungi([(p[0], 0, p[1]) for p in t], [[0, 1, 2] if _area(t) > 0 else [0, 2, 1]], m, contorno=False, colori=[(*col, .92), (*col, .92), (*col, .70)])
    return c.appoggia()


def figurina(chi, col="avorio"):
    """La stessa sagoma nitida e spessa, per la tavoletta e le nuvolette, con un occhio o una piega che aiuta."""
    c, p = Costruttore(.016), Costruttore(.012)
    giri = sagoma(chi)[3]
    for g in giri:
        lastra(c, _sfoltisci(g, .010), 0, .07, col, cont=True, M=FR)
    k = LARGHEZZA_OMBRA[chi]

    def occhio(x, z, r=.035):
        c.aggiungi(*tornio([(0, r), (.012, r * .8)], 8), mat("inchiostro"), M=FR @ T((x, z, .07)), contorno=False)

    def piega(pti, r=.013):
        Tu(c, [(x, -.074, z) for x, z in pti], r, "macchia", 4, cont=False, piatto=.5)
    if chi == "falco":
        occhio(.085, .955)
        for s in (-1, 1):
            piega(curva([(s * .18, .62), (s * .34, .76), (s * .54, .80)], 3))
    elif chi == "gatto":
        occhio(.52, .63, .034)
        piega(curva([(-.20, .52), (-.10, .40), (-.14, .30)], 3))
        piega(curva([(.12, .52), (.20, .42), (.18, .30)], 3))
    elif chi == "mamma":
        for s in (-1, 1):
            occhio(s * .09, .90)
            piega(curva([(s * .28, .72), (s * .46, .74), (s * .62, .84)], 3))
        lastra(c, [(-.05, .84), (0, .75), (.05, .84)], .07, .03, "becco", M=FR)
    elif chi == "luna":
        for x, z, r in ((-.25, .42, .05), (-.16, .24, .035), (-.29, .60, .028)):
            c.aggiungi(*tornio([(0, r), (.006, r * .8)], 8), mat("miele_2"), M=FR @ T((x, z, .07)), contorno=False)
    elif chi == "pioggia":
        for g in giri:
            cx, cz = sum(q[0] for q in g) / len(g), min(q[1] for q in g)
            piega(curva([(cx - .085, cz + .20), (cx - .06, cz + .11), (cx + .0, cz + .065)], 3), .016)
    if chi in PERICOLI:
        for t in _punte(chi, .11, .17, .13):
            lastra(p, t, 0, .05, col, cont=True, M=FR)
        z = min(c.zmin(), p.zmin())
        c.appoggia(z), p.appoggia(z)
    else:
        c.appoggia()
    return {"figurina": c, "punte": p} if p.v else {"figurina": c}


LATI = ("sinistra", "sopra", "destra")


def dove(lato):
    """Ovetto d'avorio con la parte in ombra segnata: dice da che parte passa l'ombra."""
    c = Costruttore(.016)
    W, H = .50, .66
    P = [uovo_pt(rad(360 / 20 * i), W, H) for i in range(20)]
    lastra(c, P, 0, .05, "avorio", cont=True, M=FR)
    a = {"sinistra": 180, "sopra": 90, "destra": 0}[lato]
    ap = 52 if lato != "sopra" else 60
    est = [uovo_pt(rad(a - ap + 2 * ap * i / 8), W * .90, H * .90) for i in range(9)]
    est = [(x, z + H * .05) for x, z in est]
    inn = [(x * .30 + est[0][0] * .35 + est[-1][0] * .35, z * .30 + est[0][1] * .35 + est[-1][1] * .35) for x, z in est]
    lastra(c, est + inn[::-1][1:-1], .05, .02, "guscio", M=FR)
    return c.appoggia()


# ---------------------------------------------------------------------------
# Uova e gusci
# ---------------------------------------------------------------------------
def uovo_pt(t, W, H, k=.10):
    """Punto del contorno di un uovo (più stretto in alto), base in z = 0."""
    s = math.sin(t)
    return (W / 2 * math.cos(t) * (1 - k * s) / (1 + k * k / 2), H / 2 + H / 2 * s)


MISURE = {False: (4.4, 6.0, 1.5), True: (5.8, 4.6, 1.5)}       # larghezza, altezza, profondità della conca


def _raggio(x, z, W, H, k=.10):
    """0 al centro dell'uovo, 1 sul bordo."""
    u, w = abs(x) / (W / 2) * (1 + k * k / 2), (z - H / 2) / (H / 2)
    r = max(math.hypot(u, w), 1e-6)
    for _ in range(8):
        r = max(math.hypot(u / (1 - k * max(min(w / r, 1), -1)), w), 1e-6)
    return r


def superficie(x, z, largo=False, h=0.0):
    """La y della parete interna del guscio in (x, z), spostata di h verso chi guarda."""
    W, H, D = MISURE[largo]
    r = min(_raggio(x, z, W, H), 1.0)
    return D * math.sqrt(1 - r * r) - h


def _conca(W, H, D, anelli, seg, verso=1):
    """Mezzo uovo: vertici per anelli (rho, t); verso = 1 conca dietro (y > 0), -1 pancia davanti."""
    v, f, dati = [(0, verso * D, H / 2)], [], [(0.0, 0.0)]
    for r in anelli:
        for j in range(seg):
            t = 2 * math.pi * j / seg
            x, z = uovo_pt(t, W, H)
            v.append((x * r, verso * D * math.sqrt(max(0, 1 - r * r)), H / 2 + (z - H / 2) * r))
            dati.append((r, t))
    for j in range(seg):
        f.append([0, 1 + j, 1 + (j + 1) % seg])
    for i in range(len(anelli) - 1):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        for j in range(seg):
            q = (j + 1) % seg
            f.append([a + j, b + j, b + q, a + q])
    return v, f, dati


def guscio(largo=False):
    """L'interno dell'uovo visto da dentro, tagliato come una conca: parete liscia in controluce, vene, bordo."""
    W, H, D = MISURE[largo]
    fondo, vene, bordo = Costruttore(0), Costruttore(0), Costruttore(.03)
    v, f, _ = _conca(W, H, D, [math.sin(math.pi / 2 * i / 15) for i in range(1, 16)], 48)
    # la luna sta dietro, un poco in alto: lì il guscio è più chiaro
    lx, lz = .06 * W, H * .56
    tappe = [(0, "#FFC274"), (.30, "#F5AC54"), (.52, "ambra"), (.78, "#CC7A34"), (.93, "#96501F"), (1.04, "guscio")]
    colori = []
    for x, y, z in v:
        r = _raggio(x, z, W, H)
        d = math.hypot((x - lx) / (W / 2), (z - lz) / (H / 2))
        colori.append((*sfuma(tappe, .62 * r ** 1.6 + .38 * d), 1))
    fondo.aggiungi(v, f, colorato("ambra_viva", .48, rough=.55), contorno=False, colori=colori, liscio=True)
    # vene: partono dal bordo, si dividono e si perdono verso il centro
    rng = random.Random(11)

    def vena(r, t, dt, dr, larg, passi, prof):
        P = []
        for i in range(passi):
            x, z = uovo_pt(t, W, H)
            x, z = x * r, H / 2 + (z - H / 2) * r
            P.append((x, superficie(x, z, largo, .004), z))
            t += dt + rng.uniform(-.045, .045)
            r -= dr * rng.uniform(.7, 1.3)
            if prof and i in (2, 4) and r > .3:
                vena(r, t, dt * .5 + rng.choice((-1, 1)) * .07, dr * .8, larg * .62, max(3, passi - 3), prof - 1)
        Tu(vene, P, [larg * (1 - .75 * i / (len(P) - 1)) for i in range(len(P))], "vena", 3, cont=False, piatto=.45)
    for i, t in enumerate((25, 72, 118, 160, 205, 248, 300, 340)):
        vena(.985, rad(t + rng.uniform(-8, 8)), rng.choice((-1, 1)) * .035, .085, .030, 7, 2 if i % 2 else 1)
    # bordo: lo spessore del guscio tagliato, chiaro, e l'orlo di fuori
    n = 48
    P = [uovo_pt(2 * math.pi * j / n, W, H) for j in range(n)]
    v, f = [], []
    for g, y in ((1.0, 0), (1.0, -.05), (1.045, -.05), (1.055, .10)):
        for x, z in P:
            v.append((x * (1 + (g - 1) * 1.25), y, H / 2 + (z - H / 2) * g))
    for i in range(3):
        for j in range(n):
            q = (j + 1) % n
            f.append([i * n + j, (i + 1) * n + j, (i + 1) * n + q, i * n + q][::-1])
    bordo.aggiungi(v, f, mat("bordo_guscio"))
    return {"fondo": fondo, "vene": vene, "bordo": bordo}


# da dove parte ogni crepa (gradi sul bordo), quanto va avanti, quanti rami
_CREPE = {1: (38, .42, 2, .080), 2: (196, .52, 3, .090), 3: (322, .58, 4, .100), 4: (118, .74, 6, .115), 5: (238, .46, 3, .090)}


def crepa(n, largo=False):
    """Una crepa del guscio: ritaglio chiaro (fuori c'è la luna) con l'orlo scuro. Si sovrappongono da 1 a n."""
    W, H, _ = MISURE[largo]
    c = Costruttore(0)
    a, lung, rami, larg = _CREPE[n]
    rng = random.Random(70 + n)
    k = min(W, H) / 2

    def fessura(p, d, L, w, prof):
        """Zigzag da p in direzione d (radianti), lungo L, largo w alla base."""
        m = max(3, int(L / .18))
        P, s = [p], rng.choice((-1, 1))
        for i in range(m):
            q = d + s * rng.uniform(.35, .75)
            s = -s
            P.append((P[-1][0] + math.cos(q) * L / m, P[-1][1] + math.sin(q) * L / m))
            if prof and 0 < i < m - 1 and len(fatti) < rami:
                fatti.append(1)
                fessura(P[-1], d - s * rng.uniform(.6, 1.0), L * rng.uniform(.34, .52), w * .62, prof - 1)
        for h, extra, col in ((.012, .022, mat("macchia")), (.020, 0, luminoso("crepa", 1.0))):
            v, f = [], []
            for i, (x, z) in enumerate(P):
                a_, b_ = P[max(i - 1, 0)], P[min(i + 1, m)]
                t = math.atan2(b_[1] - a_[1], b_[0] - a_[0]) + math.pi / 2
                g = w * (1 - i / m) ** .7 / 2 * (1.7 if i == 0 else 1.25 if i % 2 else .85) + extra
                if i == m:
                    x, z, g = x + math.cos(d) * extra, z + math.sin(d) * extra, .002
                for s_ in (1, -1):
                    x1, z1 = x + s_ * g * math.cos(t), z + s_ * g * math.sin(t)
                    v.append((x1, superficie(x1, z1, largo, h), z1))
            for i in range(m):
                f.append([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2])
            c.aggiungi(v, f, col, contorno=False)
    fatti = []
    x, z = uovo_pt(rad(a), W, H)
    x, z = x * .995, H / 2 + (z - H / 2) * .995
    fessura((x, z), math.atan2(H / 2 - z, -x) + rng.uniform(-.25, .25), lung * k, larg, 2)
    return c


UOVO_W, UOVO_H, UOVO_D = 1.24, 1.60, .62


def _macchie(tipo):
    """Macchioline sul guscio: (rho, gradi, misura)."""
    rng = random.Random({"fratello": 5, "cuculo": 9, "mio": 3}[tipo])
    n = {"fratello": 15, "cuculo": 11, "mio": 0}[tipo]
    k = 1.0 if tipo == "fratello" else 1.45
    return [(rng.uniform(.66, .93), 360 / n * i + rng.uniform(-9, 9), k * rng.uniform(.028, .058)) for i in range(n)]


TAPPE_UOVO = {"fratello": [(0, "#FFC878"), (.45, "ambra"), (.80, "#C9772F"), (1, "guscio")],
              "mio": [(0, "#F6B05A"), (.45, "#D98B3E"), (.80, "cannella"), (1, "guscio")],
              "cuculo": [(0, "#E2CF7A"), (.45, "cuculo"), (.80, "#94823A"), (1, "#5C5226")]}


def uovo(tipo="fratello"):
    """Uovo visto da fuori, in trasparenza: «retro» è la parete dietro, «fronte» quella davanti con le macchioline.
    In mezzo ci sta il fratello (z = 0,10)."""
    retro, fronte = Costruttore(0), Costruttore(0)
    anelli = [.25, .5, .7, .85, .95, 1.0]
    tappe = TAPPE_UOVO[tipo]
    v, f, dati = _conca(UOVO_W, UOVO_H, UOVO_D, anelli, 28)
    retro.aggiungi(v, f, colorato("ambra_viva", .48, rough=.55), contorno=False, colori=[(*sfuma(tappe, r ** 1.5), 1) for r, t in dati], liscio=True)
    v, f, dati = _conca(UOVO_W, UOVO_H, UOVO_D, anelli, 28, -1)
    velo = colorato("velo", .12, alfa=True, rough=.4)
    fronte.aggiungi(v, [q[::-1] for q in f], velo, contorno=False, liscio=True, colori=[(*sfuma(tappe, .25 + .6 * r), .03 + .69 * r ** 6) for r, t in dati])
    scura = lineare("cuculo_macchia" if tipo == "cuculo" else "macchia")[:3]
    rng = random.Random(4)
    for r, g, k in _macchie(tipo):
        x, z = uovo_pt(rad(g), UOVO_W, UOVO_H)
        x, z = x * r, UOVO_H / 2 + (z - UOVO_H / 2) * r
        P = []
        for i in range(7):
            q = 2 * math.pi * i / 7
            m = k * rng.uniform(.8, 1.2)
            px, pz = x + m * math.cos(q), z + m * math.sin(q)
            rr = min(_raggio(px, pz, UOVO_W, UOVO_H), .999)
            P.append((px, -UOVO_D * math.sqrt(1 - rr * rr) - .012, pz))
        fronte.aggiungi(P, [list(range(7))], velo, contorno=False, colori=[(*scura, .85)] * 7)
    # riflesso della luna e orlo
    P = [uovo_pt(rad(a), UOVO_W * .80, UOVO_H * .80) for a in range(112, 159, 9)]
    P = [(x, -UOVO_D * .72, z + UOVO_H * .10) for x, z in P]
    n = len(P)
    Tu(fronte, P, [.028 * math.sin(math.pi * (i + .6) / (n + .2)) + .004 for i in range(n)], luminoso("lume", .8), 5, cont=False, piatto=.4)
    m = 32
    giro = [uovo_pt(2 * math.pi * j / m, UOVO_W, UOVO_H) for j in range(m)]
    v, f = [], []
    for j, (x, z) in enumerate(giro):
        a, b = giro[j - 1], giro[(j + 1) % m]
        t = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2
        for u, w in ((.026, 0), (0, -.02), (-.014, 0), (0, .02)):
            v.append((x + math.cos(t) * u, w, z + math.sin(t) * u))
    for j in range(m):
        q = (j + 1) % m
        for i in range(4):
            f.append([j * 4 + i, j * 4 + (i + 1) % 4, q * 4 + (i + 1) % 4, q * 4 + i])
    fronte.aggiungi(v, f, mat("cuculo_macchia" if tipo == "cuculo" else "guscio"), contorno=False)
    return {"retro": retro, "fronte": fronte}


def mezzo_guscio(parte="sotto", tipo="fratello"):
    """Mezzo guscio rotto, con l'orlo a zigzag, chiaro dentro. «sopra» è il cappuccio, appoggiato sulla rottura."""
    c = Costruttore(.014)
    seg = 18
    rng = random.Random(21 if parte == "sotto" else 22)
    orlo = [(.10 if j % 2 else -.07) + rng.uniform(-.035, .035) for j in range(seg)]
    lon = [math.pi * i / 12 for i in range(13)]
    if parte == "sotto":
        ts = [-math.pi / 2 + math.pi / 2 * q for q in (.18, .38, .58, .78, .95)]
        taglio = .74
    else:
        ts = [math.pi / 2 - math.pi / 2 * q for q in (.18, .38, .58, .78, .92)]
        taglio = .84
    est, inn = [], []
    for gruppo, s in ((est, 1.0), (inn, .93)):
        for t in ts:
            x, z = uovo_pt(t, UOVO_W, UOVO_H)
            gruppo.append([(x * s * math.cos(2 * math.pi * j / seg), x * s * math.sin(2 * math.pi * j / seg), UOVO_H / 2 + (z - UOVO_H / 2) * s) for j in range(seg)])
        fila = []
        for j in range(seg):
            z = taglio + orlo[j] * (1 if parte == "sotto" else -1)
            t = math.asin(max(-1, min(1, (z - UOVO_H / 2) / (UOVO_H / 2))))
            x, _ = uovo_pt(t, UOVO_W, UOVO_H)
            fila.append((x * s * math.cos(2 * math.pi * j / seg), x * s * math.sin(2 * math.pi * j / seg), z))
        gruppo.append(fila)
    polo = 0 if parte == "sotto" else UOVO_H
    fuori = {"fratello": "miele", "mio": "cannella_2", "cuculo": "cuculo"}[tipo]
    for gruppo, s, col, rov in ((est, 1.0, fuori, False), (inn, .93, "dentro", True)):
        v = [(0, 0, UOVO_H / 2 + (polo - UOVO_H / 2) * s)] + [p for g in gruppo for p in g]
        f = [[0, 1 + (j + 1) % seg, 1 + j] for j in range(seg)]
        for i in range(len(gruppo) - 1):
            for j in range(seg):
                q = (j + 1) % seg
                f.append([1 + i * seg + j, 1 + i * seg + q, 1 + (i + 1) * seg + q, 1 + (i + 1) * seg + j])
        if rov != (parte == "sopra"):
            f = [q[::-1] for q in f]
        c.aggiungi(v, f, mat(col), contorno=not rov)
    v = est[-1] + inn[-1]
    f = [[j, (j + 1) % seg, seg + (j + 1) % seg, seg + j] for j in range(seg)]
    c.aggiungi(v, f if parte == "sotto" else [q[::-1] for q in f], mat("avorio"), contorno=False)
    # macchioline
    rng = random.Random(8)
    for i in range({"fratello": 12, "mio": 0, "cuculo": 9}[tipo]):
        g = 2 * math.pi * (i + rng.uniform(.2, .8)) / 9
        z = rng.uniform(.22, .58) if parte == "sotto" else rng.uniform(1.0, 1.42)
        t = math.asin((z - .8) / .8)
        x, _ = uovo_pt(t, UOVO_W, UOVO_H)
        k = rng.uniform(.03, .055)
        F = T((x * math.cos(g), x * math.sin(g), z)) @ Vector((math.cos(g) * math.cos(t), math.sin(g) * math.cos(t), math.sin(t) * .78)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        c.aggiungi(*tornio([(-.01, k), (.008, k * .8)], 7), mat("cuculo_macchia" if tipo == "cuculo" else "cannella_3"), M=F, contorno=False)
    return c.appoggia()


# ---------------------------------------------------------------------------
# I due pulcini
# ---------------------------------------------------------------------------
POSE = ("fermo", "becco", "ala", "zampa", "schiena")
FACCE = ("sicuro", "dubbioso", "confuso", "spaventato", "felice", "dorme")
CIUFFI = ("dritto", "storto", "floscio")
CARATTERI = ("fifone", "sognatore", "testardo", "chiacchierone", "poeta")
TINTE_MIE = ("cannella", "cannella_2", "cannella_3", "cannella_pancia")
TINTE_SUE = ("miele", "miele_2", "miele_3", "miele_pancia")
TESTA_SUA = ((0, -.02, .52), (.335, .29, .28))            # centro e raggi della testa del fratello
ANCORA_CIUFFO = (0, -.05, .775)


def piuma(c, p, d, lung, larg, col, fuori=(0, -1, 0), M=I4, cont=True, curva_=.18, costa=.28, largo_a=.45):
    """Piumetta a foglia che parte da p in direzione d; «fuori» è il verso della sua faccia."""
    d, n = Vector(d).normalized(), Vector(fuori)
    n = (n - d * n.dot(d))
    n = n.normalized() if n.length > 1e-4 else d.orthogonal().normalized()
    s = d.cross(n)
    p = Vector(p)
    m = p + d * lung * largo_a + n * lung * curva_
    v = [p, m + s * larg / 2, m + n * larg * costa, m - s * larg / 2, m - n * larg * .22, p + d * lung]
    f = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]]
    c.aggiungi(v, f, _m(col), M=M, contorno=cont)


def _piumaggio(c, M, r, righe, tinte, giu=.9, seme=1, salta=None):
    """Ciuffetti umidi a righe attorno a un ellissoide. righe = [(altezza da -1 a 1, quanti, lunghezza, larghezza)]."""
    rng = random.Random(seme)
    for i, (h, n, lu, la) in enumerate(righe):
        q = math.sqrt(1 - h * h)
        for j in range(n):
            a = 2 * math.pi * (j + (.5 if i % 2 else 0)) / n + rng.uniform(-.08, .08)
            if salta and salta(h, math.degrees(math.atan2(math.sin(a), math.cos(a)))):
                continue
            p = Vector((r[0] * q * math.sin(a), -r[1] * q * math.cos(a), r[2] * h))
            nn = Vector((p.x / r[0] ** 2, p.y / r[1] ** 2, p.z / r[2] ** 2)).normalized()
            d = nn * .34 + Vector((0, 0, -giu))
            piuma(c, p * .94, d, lu * rng.uniform(.85, 1.15), la, tinte[1 if rng.random() < .28 else 0], nn, M=M, cont=FINE, curva_=.10, costa=.16, largo_a=.24)


def _su(M, r, az, el, h=0.0):
    """Riferimento appoggiato sull'ellissoide di raggi r: -Y locale esce dalla superficie, Z locale va in su.
    az = 0 è il davanti, positivo verso +X."""
    a, e = rad(az), rad(el)
    p = Vector((r[0] * math.sin(a) * math.cos(e), -r[1] * math.cos(a) * math.cos(e), r[2] * math.sin(e)))
    n = Vector((p.x / r[0] ** 2, p.y / r[1] ** 2, p.z / r[2] ** 2)).normalized()
    y = -n
    z = (Vector((0, 0, 1)) - y * y.z).normalized()
    x = y.cross(z)
    R = Matrix((x, y, z)).transposed().to_4x4()
    return M @ T(p + n * h) @ R


def _palpebra(c, F, rx, rz, quanto, gira, col, ry=.045, sotto=False):
    """Mezza calotta che copre l'occhio dall'alto (quanto: 0 aperto, 1 chiuso), con il taglio inclinato."""
    z0 = 1 - 2 * quanto
    prof = [(z, math.sqrt(max(0, 1 - z * z))) for z in (z0, z0 + (1 - z0) * .45, z0 + (1 - z0) * .8)] + [(1, 0)]
    c.aggiungi(*tornio(prof, 10), _m(col), M=F @ Ry(gira) @ Sc(rx, ry, -rz if sotto else rz))


def _occhio(c, F, k=1.0, col="inchiostro", sguardo=(0, 0), luci=True):
    """Occhio lucido, tondo, con il riflesso della luna."""
    E(c, (0, 0, 0), (.066 * k, .036 * min(1, k), .080 * k), col, seg=12, an=8, cont=False, M=F)
    if luci:
        E(c, (-.022 * k + sguardo[0], -.034 * min(1, k), .032 * k + sguardo[1]), (.021 * k, .010, .025 * k), luminoso("avorio", 1.0), seg=8, an=5, cont=False, M=F)
        E(c, (.024 * k + sguardo[0], -.034 * min(1, k), -.030 * k + sguardo[1]), (.011 * k, .007, .013 * k), luminoso("miele_2", .8), seg=6, an=4, cont=False, M=F)


def _occhio_bianco(c, F, k=1.0, sguardo=(0, 0), pupilla=.030):
    """Occhio sgranato: bianco grande e pupilla piccola."""
    E(c, (0, 0, 0), (.092 * k, .040, .102 * k), "avorio", seg=12, an=8, M=F)
    E(c, (sguardo[0], -.034, sguardo[1]), (pupilla, .012, pupilla * 1.1), "inchiostro", seg=8, an=6, cont=False, M=F)
    E(c, (sguardo[0] - pupilla * .3, -.045, sguardo[1] + pupilla * .4), (pupilla * .35, .005, pupilla * .35), luminoso("avorio", 1.0), seg=6, an=4, cont=False, M=F)


def _arco_occhio(c, F, su=True, k=1.0):
    """Occhio chiuso: arco che ride (su) o che dorme (giù)."""
    s = 1 if su else -1
    P = [(.070 * k * math.cos(rad(a)), -.022 * min(1, k), s * (.062 * k * math.sin(rad(a)) - .022)) for a in range(10, 171, 20)]
    Tu(c, P, .0155 * min(1, k) ** .5, "contorno", 5, cont=False, M=F)


def _becco(c, F, k=1.0, apertura=0.0, gira=0.0):
    """Becco a due valve; apertura in gradi per valva."""
    F = F @ Ry(gira) @ Sc(k, k, k)
    if apertura:
        E(c, (0, -.030, -.004), (.062, .050, .045 + apertura * .0008), "gola", seg=8, an=6, cont=False, M=F)
        E(c, (0, -.062, -.024 - apertura * .0004), (.034, .040, .014), "lingua", seg=8, an=5, cont=False, M=F)
    v = [(-.080, .02, -.004), (.080, .02, -.004), (0, .02, .062), (0, -.030, .046), (0, -.135, -.018)]
    c.aggiungi(v, [[0, 3, 2], [2, 3, 1], [0, 4, 3], [3, 4, 1], [0, 1, 4]], mat("becco"), M=F @ Rx(-apertura))
    v = [(-.062, .02, -.004), (.062, .02, -.004), (0, .02, -.050), (0, -.095, -.026)]
    c.aggiungi(v, [[0, 3, 1], [0, 2, 3], [2, 1, 3]], mat("becco_2"), M=F @ Rx(apertura * 1.3))


def _ala_chiusa(c, M, lato, k, tinte):
    """Ala ripiegata sul fianco: spalla tonda e tre penne che scendono dietro."""
    s = lato
    E(c, (0, 0, -.16 * k), (.075 * k, .16 * k, .21 * k), tinte[2], R=Rx(-14) @ Ry(s * 8), seg=8, an=6, M=M)
    for i, (y, z, a) in enumerate(((-.06, -.24, -4), (.03, -.24, -20), (.11, -.20, -38))):
        piuma(c, (s * .02 * k, y * k, z * k), (s * .10, -math.sin(rad(a)), -math.cos(rad(a))), .22 * k, .12 * k, tinte[(i + 1) % 2], (s, 0, 0), M=M)


def _ala_aperta(c, M, lato, k, tinte, gira=0.0, apre=1.0):
    """Ala spiegata nel piano dello schermo: braccio e ventaglio di penne. gira = 0 orizzontale."""
    s = lato
    M = M @ Sc(s * k, k, k) @ Ry(-gira)
    E(c, (.15, 0, .02), (.19, .055, .085), tinte[2], R=Ry(-8), seg=8, an=6, M=M)
    for i in range(6):
        a = 24 - 24 * i * apre
        x = .30 - .052 * i
        piuma(c, (x, .012 * (i % 2), .02), (math.cos(rad(a)), 0, math.sin(rad(a))), .40 - .028 * i, .135, tinte[i % 2], (0, -1, 0), M=M, curva_=.02)
    for i in range(3):
        a = -20 - 28 * i
        piuma(c, (.24 - .08 * i, -.05, .03), (math.cos(rad(a)), 0, math.sin(rad(a))), .20, .10, tinte[(i + 1) % 2], (0, -1, 0), M=M, curva_=.04)


def _zampa(c, anca, piede, avanti, k=1.0, apre=32, su=(0, 0, 1), lati=5):
    """Zampetta: stecco, tre dita davanti e uno dietro. avanti è il verso delle dita, su la normale della pianta."""
    a, p = Vector(anca), Vector(piede)
    ginocchio = (a + p) / 2 - Vector(avanti) * .02
    Tu(c, [a, ginocchio, p], [.034 * k, .026 * k, .024 * k], "zampe", lati)
    u = Vector(su).normalized()
    d = (Vector(avanti) - u * Vector(avanti).dot(u)).normalized()
    for g, l in ((-apre, .15), (0, .17), (apre, .15), (180, .08)):
        q = Matrix.Rotation(rad(g), 3, u) @ d
        Tu(c, [p, p + q * l * .6 * k + u * .018 * k, p + q * l * k], [.024 * k, .022 * k, .008 * k], "zampe", lati)


def ciuffo(posa="dritto", tinte=TINTE_SUE, k=1.0):
    """Tre penne in cima alla testa: dicono quanto è sicuro. L'origine è l'attaccatura."""
    c = Costruttore(.012)
    if posa == "dritto":
        pp = [((-.02, .02, 0), (-.05, .03, .15), (-.10, .02, .27)), ((0, 0, 0), (0, 0, .18), (.02, -.01, .36)), ((.02, .02, 0), (.055, .02, .14), (.115, .01, .25))]
    elif posa == "storto":
        pp = [((-.02, .02, 0), (-.03, .02, .13), (.03, .01, .24)), ((0, 0, 0), (.02, -.01, .17), (.16, -.02, .26)), ((.02, .01, 0), (.08, 0, .11), (.22, -.01, .13))]
    else:
        pp = [((-.02, .01, 0), (-.08, -.06, .055), (-.19, -.12, -.02)), ((0, 0, 0), (.05, -.10, .08), (.15, -.235, -.01)), ((.03, .01, 0), (.13, -.03, .06), (.26, -.06, -.05))]
    for i, p in enumerate(pp):
        P = curva(p, 4)
        n = len(P)
        r = [(.030 + .030 * math.sin(math.pi * min(1, j / (n - 1) * 1.15))) * (1 if j < n - 1 else .15) for j in range(n)]
        Tu(c, P, r, tinte[(1, 0, 2)[i]], 5, piatto=.8, M=Sc(k, k, k))
    E(c, (0, .01, -.005), (.062, .055, .030), tinte[0], seg=8, an=5, M=Sc(k, k, k))
    return c


def _faccia(c, M, r, faccia, largo_occhi=31, k=1.0, pelle="miele_3"):
    """Occhi, palpebre, becco e guance su una testa ellissoidale."""
    fo = {s: _su(M, r, s * largo_occhi, 3, -.004) for s in (-1, 1)}
    fb = _su(M, r, 0, -11, -.012)
    if faccia == "sicuro":
        for s in (-1, 1):
            _occhio(c, fo[s], 1.06 * k)
            Tu(c, [(-.075 * s, -.03, .120), (0, -.036, .128), (.072 * s, -.022, .098)], [.010, .017, .008], "cannella_3", 5, cont=False, M=fo[s])
        _becco(c, fb, k)
    elif faccia == "dubbioso":
        _occhio(c, fo[-1], 1.0 * k, sguardo=(.014, .010))
        _palpebra(c, fo[-1], .084, .098, .50, 8, pelle)
        _occhio(c, fo[1], 1.10 * k, sguardo=(.014, .012))
        Tu(c, [(-.07, -.03, .125), (0, -.036, .160), (.075, -.022, .140)], [.010, .018, .008], "cannella_3", 5, cont=False, M=fo[1])
        _becco(c, fb, k * .95, gira=-14)
    elif faccia == "confuso":
        _occhio_bianco(c, fo[-1], 1.12 * k, (.034, -.022), .034)
        _occhio_bianco(c, fo[1], .82 * k, (-.026, .030), .026)
        Tu(c, [(-.07, -.03, .150), (-.02, -.036, .128), (.03, -.036, .152), (.075, -.03, .130)], .012, "cannella_3", 5, cont=False, M=fo[1])
        _becco(c, fb, k * .92, 9, 12)
    elif faccia == "spaventato":
        for s in (-1, 1):
            _occhio_bianco(c, fo[s], 1.22 * k, (0, .006), .024)
            Tu(c, [(-.085 * s, -.03, .175), (0, -.036, .160), (.080 * s, -.022, .120)], [.009, .016, .008], "cannella_3", 5, cont=False, M=fo[s])
        _becco(c, fb, k * .92, 24)
    elif faccia == "felice":
        for s in (-1, 1):
            _arco_occhio(c, fo[s], True, 1.1 * k)
        _becco(c, fb, k * 1.05, 20)
    elif faccia == "dorme":
        for s in (-1, 1):
            _arco_occhio(c, fo[s], False, 1.05 * k)
        _becco(c, fb, k * .92)
    if faccia in ("sicuro", "felice", "dorme"):
        for s in (-1, 1):
            E(c, (0, .004, 0), (.052, .014, .034), "guancia", seg=10, an=5, cont=False, M=_su(M, r, s * (largo_occhi + 17), -15))


def fratello(faccia="sicuro"):
    """Il fratello rannicchiato, di fronte. Il ciuffo è a parte (ANCORA_CIUFFO)."""
    c = Costruttore()
    t = TINTE_SUE
    r = (.375, .32, .27)
    E(c, (0, .02, .275), r, t[0], seg=14, an=9)
    E(c, (0, -.055, .245), (.27, .275, .205), t[3], seg=12, an=8, cont=False)
    _piumaggio(c, T((0, .02, .275)), r, [(-.10, 13, .15, .13), (-.55, 11, .13, .12)], t, seme=3, salta=lambda h, a: abs(a) < 34)
    for x, z in ((-.10, .30), (0, .27), (.10, .30), (-.055, .20), (.055, .20)):
        piuma(c, (x, -.30, z), (0, -.12, -1), .085, .075, "miele_2", (0, -1, 0), cont=False)
    for s in (-1, 1):
        _ala_chiusa(c, T((s * .345, -.03, .42)), s, .82, t)
        _zampa(c, (s * .12, -.16, .10), (s * .135, -.29, .028), (s * .12, -1, 0), .92)
    ce, rt = TESTA_SUA
    giu = -.02 if faccia == "dorme" else 0
    M = T((ce[0], ce[1], ce[2] + giu))
    E(c, (0, 0, 0), rt, t[0], seg=16, an=10, M=M)
    _piumaggio(c, M, rt, [(-.12, 14, .12, .11), (-.52, 12, .10, .10)], t, seme=6, salta=lambda h, a: abs(a) < 62)
    _faccia(c, M, rt, faccia)
    return c.appoggia(0)


def accessorio(carattere):
    """Il segno del carattere, da sovrapporre al fratello (stessa origine)."""
    c = Costruttore(.012)
    ce, rt = TESTA_SUA
    M = T(ce)
    if carattere == "fifone":                       # guscetto calcato in testa, il ciuffo esce davanti dal buco
        seg = 16
        rng = random.Random(2)
        P = lambda e, j, s: (1.06 * s * rt[0] * math.cos(rad(e)) * math.sin(2 * math.pi * j / seg), -1.06 * s * rt[1] * math.cos(rad(e)) * math.cos(2 * math.pi * j / seg), 1.08 * s * rt[2] * math.sin(rad(e)))
        giri = [[P(25 + (7 if j % 2 else -6) + rng.uniform(-2, 2), j, 1) for j in range(seg)], [P(44, j, 1.01) for j in range(seg)], [P(60, j, 1.01) for j in range(seg)],
                [P(72 + (4 if j % 2 else -3), j, 1.0) for j in range(seg)]]
        inn = [[tuple(q * .95 for q in p) for p in g] for g in (giri[0], giri[1], giri[2], giri[3])]
        v = [p for g in giri + inn for p in g]
        f = []
        for i in range(3):
            for j in range(seg):
                q = (j + 1) % seg
                f.append([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j])
                f.append([(4 + i) * seg + j, (5 + i) * seg + j, (5 + i) * seg + q, (4 + i) * seg + q])
        for j in range(seg):
            q = (j + 1) % seg
            f.append([j, 4 * seg + j, 4 * seg + q, q])
            f.append([3 * seg + j, 3 * seg + q, 7 * seg + q, 7 * seg + j])
        c.aggiungi(v, f, mat("dentro"), M=M @ Rx(5))
        for a, e, k in ((-38, 44, .024), (14, 52, .030), (48, 46, .020), (-8, 40, .017), (100, 48, .028), (-100, 45, .026)):
            E(c, (0, 0, 0), (k, .008, k * .85), "cannella_2", seg=7, an=4, cont=False, M=_su(M @ Rx(5), tuple(q * 1.075 for q in rt), a, e))
    elif carattere == "sognatore":                  # palpebre a mezz'asta e occhiaie
        for s in (-1, 1):
            F = _su(M, rt, s * 31, 3, .0)
            _palpebra(c, F, .096, .108, .56, 0, "miele_3", .064)
            Tu(c, [(-.070, -.040, -.082), (0, -.046, -.108), (.070, -.036, -.082)], [.010, .017, .010], "cannella_3", 5, cont=False, M=F)
            Tu(c, [(-.045, -.034, -.122), (0, -.036, -.136), (.045, -.030, -.122)], [.006, .011, .006], "cannella_2", 5, cont=False, M=F)
    elif carattere == "testardo":                   # sopracciglia folte e aggrottate
        for s in (-1, 1):
            F = _su(M, rt, s * 29, 22, .012)
            for i, (x, z, a) in enumerate(((-.095, -.046, 34), (-.045, -.022, 24), (.010, .004, 16), (.060, .020, 2))):
                piuma(c, (s * x, -.012 - .003 * i, z), (s * math.cos(rad(a)), -.10, math.sin(rad(a))), .115, .070, "cannella_3" if i % 2 else "guscio", (0, -1, .1), M=F)
    elif carattere == "chiacchierone":              # becco spalancato, più grande: copre quello chiuso
        _becco(c, _su(M, rt, 0, -13, -.004), 1.34, 30)
    elif carattere == "poeta":                      # piumino arricciato sul petto
        P = curva([(-.10, -.33, .13, .008), (.02, -.37, .115, .026), (.115, -.385, .17, .034), (.12, -.385, .27, .031), (.03, -.385, .305, .027), (-.035, -.385, .25, .022),
                   (-.005, -.385, .195, .018), (.045, -.385, .215, .012)], 3)
        Tu(c, [p[:3] for p in P], [p[3] for p in P], "avorio", 6)
        for s in (-1, 1):
            piuma(c, (s * .02, -.31, .325), (s * 1.0, -.25, .10), .17, .09, "dentro", (0, -1, 0))
    return c


def protagonista(posa="fermo", con_ciuffo=True):
    """Il pulcino che si comanda, di schiena davanti al suo guscio (che sta verso +Y). Il becco, l'ala e la zampa
    vanno a sinistra, a destra e a sinistra in basso; con «schiena» si gira di profilo e spinge a sinistra."""
    c = Costruttore(.016)
    t = TINTE_MIE
    rb, rt = (.40, .37, .42), (.31, .30, .285)
    # corpo: (giro attorno a z, inclinazione nello schermo, centro); testa: (giro, inclinazione, beccheggio, centro)
    corpo, testa = {
        "fermo": ((180, 0, (0, 0, .50)), (103, 0, 0, (.01, .04, .955))),
        "becco": ((180, -13, (0, 0, .50)), (-94, -14, 16, (-.20, .05, .985))),
        "ala": ((180, -7, (-.03, 0, .50)), (90, -6, 6, (-.05, .03, .955))),
        "zampa": ((180, 13, (.05, 0, .51)), (-102, 4, -14, (.13, .03, .955))),
        "schiena": ((62, -17, (-.06, 0, .46)), (55, -20, 4, (-.20, -.02, .905))),
    }[posa]
    MB = T(corpo[2]) @ Ry(corpo[1]) @ Rz(corpo[0])
    MT = T(testa[3]) @ Ry(testa[1]) @ Rz(testa[0]) @ Rx(testa[2])
    E(c, (0, 0, 0), rb, t[0], seg=14, an=10, M=MB)
    E(c, (0, -.060, -.03), (.30, .335, .33), t[3], seg=12, an=8, cont=False, M=MB)
    _piumaggio(c, MB, rb, [(.40, 9, .21, .17), (-.02, 11, .23, .18), (-.46, 10, .20, .17)], t, seme=4, salta=lambda h, a: abs(a) < 38)
    for i, (x, a) in enumerate(((-.07, -16), (.07, 16), (0, 0))):                 # codina
        piuma(c, (x, .31, -.17), (math.sin(rad(a)), .75, .62), .24, .13, t[(2, 2, 1)[i]], (0, .6, -.8), M=MB)
    E(c, (0, .01, -.13), (.20, .20, .16), t[0], seg=10, an=7, M=MT, cont=False)      # collo
    E(c, (0, 0, 0), rt, t[0], seg=14, an=10, M=MT)
    _piumaggio(c, MT, rt, [(-.02, 11, .15, .14), (-.45, 10, .15, .14)], t, seme=9, salta=lambda h, a: abs(a) < 70)
    # faccia, occhi più larghi: si vedono anche da dietro e di profilo
    for s in (-1, 1):
        F = _su(MT, rt, s * 47, 6, -.002)
        if posa == "schiena":
            _arco_occhio(c, F, True, 1.05)
        else:
            _occhio(c, F, 1.10)
        E(c, (0, .004, 0), (.048, .014, .032), "guancia", seg=8, an=5, cont=False, M=_su(MT, rt, s * 52, -18))
    _becco(c, _su(MT, rt, 0, -8, -.012), 1.28)
    # ali
    spalla = {s: MB @ T((s * .37, .02, .17)) for s in (-1, 1)}
    if posa == "ala":
        _ala_chiusa(c, spalla[1], 1, 1.0, t)
        _ala_aperta(c, T((.28, -.10, .66)), 1, 1.28, t, 30)
    elif posa == "zampa":
        _ala_chiusa(c, spalla[-1], -1, 1.0, t)
        _ala_chiusa(c, spalla[1], 1, 1.0, t)
    else:
        for s in (-1, 1):
            _ala_chiusa(c, spalla[s] @ (Ry(-s * 16) if posa == "becco" else I4), s, 1.0, t)
    # zampe: le dita vanno verso il guscio
    piedi = {
        "fermo": (((-.15, 0, .16), (-.16, .02, .028), (-.25, 1, 0)), ((.15, 0, .16), (.16, .02, .028), (.25, 1, 0))),
        "becco": (((-.12, 0, .17), (-.13, .04, .028), (-.6, 1, 0)), ((.18, 0, .17), (.22, .0, .028), (-.1, 1, 0))),
        "ala": (((-.16, 0, .16), (-.18, .02, .028), (-.3, 1, 0)), ((.12, 0, .16), (.14, .02, .028), (.5, 1, 0))),
        "schiena": (((.10, -.14, .18), (.30, -.18, .028), (1, -.35, 0)), ((.10, .10, .18), (.34, .10, .028), (1, .15, 0))),
    }.get(posa)
    if posa == "zampa":
        _zampa(c, (.14, 0, .17), (.13, .0, .028), (-.3, 1, 0), 1.15)
        _zampa(c, (-.20, -.05, .27), (-.50, -.10, .40), (-.85, -.1, .50), 1.35, 36, su=(.1, -1, .15))
    else:
        for p in piedi:
            _zampa(c, *p, 1.15)
    if con_ciuffo:
        P = MT @ Vector((0, .02, rt[2] * .94))
        c.unisci(ciuffo("dritto", t, .82), T(P) @ Ry(testa[1] * 1.2 + (14 if posa in ("fermo", "ala") else -16 if posa in ("becco", "zampa") else -22)))
    return c.appoggia(0)


def abbraccio():
    """All'alba, fuori dall'uovo, asciutti e gonfi: guancia a guancia, un'ala attorno all'altro."""
    c = Costruttore(.016)
    for s, t, k, dx, seme in ((-1, TINTE_MIE, 1.0, -.33, 4), (1, TINTE_SUE, .86, .36, 7)):
        rb, rt = (.40 * k, .37 * k, .42 * k), (.335 * k, .30 * k, .30 * k)
        MB = T((dx, .03 if s < 0 else -.03, .50 * k)) @ Ry(-s * 6)
        MT = T((dx - s * .055, -.03, .955 * k)) @ Ry(-s * 13)
        E(c, (0, 0, 0), rb, t[0], seg=12, an=8, M=MB)
        E(c, (0, -.06 * k, -.03), (.30 * k, .335 * k, .33 * k), t[3], seg=10, an=7, cont=False, M=MB)
        _piumaggio(c, MB, rb, [(-.12, 11, .24 * k, .19 * k)], t, seme=seme, salta=lambda h, a: abs(a) < 40 or abs(a) > 125)
        E(c, (0, 0, 0), rt, t[0], seg=14, an=9, M=MT)
        _piumaggio(c, MT, rt, [(-.25, 12, .16 * k, .15 * k)], t, seme=seme + 1, salta=lambda h, a: abs(a) < 64 or abs(a) > 125)
        _faccia(c, MT, rt, "felice", 30, 1.05 * k)
        c.unisci(ciuffo("dritto", t, .95 * k), MT @ T((0, -.02, rt[2] * .95)))
        for q in (-1, 1):
            _zampa(c, (dx + q * .14 * k, 0, .16), (dx + q * .15 * k, -.10, .028), (q * .3, -1, 0), 1.15 * k, lati=4)
        _ala_chiusa(c, MB @ T((s * .37 * k, -.04, .17 * k)), s, k, t)
    # il più grande passa un'ala davanti al fratello e se lo tiene stretto
    _ala_aperta(c, T((-.12, -.36, .60)) @ Rz(-4), 1, .98, TINTE_MIE, -20, .62)
    return c.appoggia(0)


# ---------------------------------------------------------------------------
# Tavoletta, ramo, serpente, nuvolette
# ---------------------------------------------------------------------------
CASELLA = (.68, .60)                                      # passo delle caselle della tavoletta
COLONNE_X = (-.36, .34, 1.04)


def caselle(righe=5):
    """Centri delle caselle: {(riga, colonna): (x, z)}, più (riga, "chi") e ("dove", colonna) per le figurine."""
    out = {}
    for r in range(righe):
        z = .42 + CASELLA[1] * (righe - 1 - r)
        out[(r, "chi")] = (-1.08, z)
        for k in range(3):
            out[(r, k)] = (COLONNE_X[k], z)
    for k in range(3):
        out[("dove", k)] = (COLONNE_X[k], .42 + CASELLA[1] * righe - .02)
    return out


def tavoletta(righe=5):
    """Pezzo di corteccia largo 3: a sinistra le figurine dei chi, in alto gli ovetti dei dove, caselle scavate."""
    c = Costruttore(.022)
    rng = random.Random(14)
    H = .42 + CASELLA[1] * righe + .34
    # corteccia: contorno frastagliato, poi il legno chiaro dentro
    P = []
    for x0, z0, x1, z1, n in ((-1.40, .02, 1.40, .02, 9), (1.46, .10, 1.46, H - .10, 9), (1.40, H, -1.40, H, 9), (-1.46, H - .10, -1.46, .10, 9)):
        for i in range(n):
            t = i / (n - 1)
            s = rng.uniform(-.045, .045)
            P.append((x0 + (x1 - x0) * t + (s if x0 == x1 else 0), z0 + (z1 - z0) * t + (s if z0 == z1 else 0)))
    lastra(c, P, 0, .16, "corteccia", cont=True, M=FR)
    for i in range(14):                                   # scaglie di corteccia lungo l'orlo
        s = -1 if i % 2 else 1
        z = .12 + (H - .24) * (i // 2 + .5) / 7
        lastra(c, [(s * 1.49, z - .19), (s * 1.36, z - .15), (s * 1.38, z + .16), (s * 1.50, z + .20)], .05, .16 + .02 * (i % 3), ("corteccia_2", "corteccia_3")[i // 2 % 2], M=FR)
    lastra(c, [(-1.34, .12), (1.34, .10), (1.36, H - .12), (-1.33, H - .10)], .16, .02, "legno", M=FR)
    for i in range(6):                                    # venature
        z = .20 + (H - .4) * i / 5 + rng.uniform(-.04, .04)
        Tu(c, [(-1.30, -.182, z), (-.4, -.182, z + rng.uniform(-.04, .04)), (.5, -.182, z + rng.uniform(-.04, .04)), (1.31, -.182, z)], .010, "legno_2", 4, cont=False, piatto=.4)
    for (r, k), (x, z) in caselle(righe).items():
        if r == "dove":
            c.unisci(dove(LATI[k]), T((x, -.17, z - .20)) @ Sc(.60, .60, .60))
        elif k == "chi":
            chi = CHI[r]
            g = figurina(chi, "avorio")["figurina"]
            q = min(.52 / LARGHEZZA_OMBRA[chi], .44 / max(p[2] for p in g.v))
            c.unisci(g, T((x, -.17, z - max(p[2] for p in g.v) * q / 2)) @ Sc(q, 1, q))
        else:
            w, h, s = .30, .255, .05
            Q = [(x - w + s, z - h), (x + w - s, z - h), (x + w, z - h + s), (x + w, z + h - s), (x + w - s, z + h), (x - w + s, z + h), (x - w, z + h - s), (x - w, z - h + s)]
            lastra(c, Q, .18, .006, "scavo", M=FR)
            Q2 = [(x + (a - x) * .93, z + (b - z) * .90 - .012) for a, b in Q]
            lastra(c, Q2, .186, .004, "legno_2", M=FR)
    return c.appoggia(0)


TACCHE = tuple(.95 + .74 * i for i in range(5))
R_RAMO = .17
SOTTO_TACCA = .30             # la base del serpente sta questo tanto sotto la sua tacca


def ramo():
    """Ramo dritto con cinque tacche chiare e, in fondo, due rondelle lisce: lì si disegnano i due colpi che il
    serpente sente (centri in RONDELLE)."""
    c = Costruttore(.018)
    H = 4.75
    rng = random.Random(3)
    asse = lambda z: .045 * math.sin(1.7 * z) + .02 * math.sin(4.1 * z)
    P = [(asse(z), 0, z) for z in (H * i / 16 for i in range(17))]
    Tu(c, P, [R_RAMO * (1.16 - .30 * i / 16) * rng.uniform(.90, 1.08) for i in range(17)], "corteccia", 9)
    for i in range(12):                                   # solchi della corteccia
        a, z = rng.uniform(-1.3, 1.3), .5 + i * .34
        r = R_RAMO * 1.02
        Tu(c, [(r * math.sin(a), -r * math.cos(a), z), (r * math.sin(a + .08), -r * math.cos(a + .08) - .004, z + .15), (r * math.sin(a), -r * math.cos(a), z + .28)], [.004, .014, .004], "corteccia_3", 4, cont=False)
    for z in TACCHE:
        x = asse(z)                                       # intaglio a mandorla, legno chiaro e taglio scuro
        for (w, h, y, col) in ((.185, .080, -R_RAMO * .80, "legno"), (.150, .022, -R_RAMO * .80 - .052, "corteccia_3")):
            m = [(x - w, z + .02), (x - w * .5, z + h * .8), (x + w * .1, z + h), (x + w * .6, z + h * .7), (x + w, z - .02), (x + w * .5, z - h * .8), (x - w * .1, z - h), (x - w * .6, z - h * .7)]
            lastra(c, m, -y, .05, col, cont=col == "legno", M=FR)
    for x, z in RONDELLE:
        c.aggiungi(*tornio([(0, .185), (.06, .185), (.07, .165)], 14), mat("corteccia_2"), M=FR @ T((x, z, R_RAMO * .8)))
        c.aggiungi(*tornio([(0, .150), (.012, .145)], 14), mat("legno"), M=FR @ T((x, z, R_RAMO * .8 + .065)), contorno=False)
    # rametti spezzati e foglie
    for x, z, s, l in ((-.10, 2.06, -1, .30), (.10, 3.56, 1, .26), (0, 4.60, -1, .34)):
        Tu(c, [(x, 0, z), (x + s * l * .6, -.03, z + .13), (x + s * l, -.05, z + .20)], [.05, .035, .022], "corteccia", 6)
        for g, k in ((60, 1.0), (5, .85)):
            _foglia(c, (x + s * l * .95, -.06, z + .20), (s * math.cos(rad(g)), -.05, math.sin(rad(g))), .34 * k, .17 * k, "corteccia_2")
    return c


RONDELLE = ((0, .16), (0, .55))


def _foglia(c, p, d, lung, larg, col, cont=True):
    """Foglia piegata lungo la nervatura."""
    d = Vector(d).normalized()
    s = d.cross(Vector((0, -1, 0))).normalized()
    p = Vector(p)
    n = Vector((0, -1, 0))
    v = [p, p + d * lung * .35 + s * larg / 2, p + d * lung * .72 + s * larg * .36, p + d * lung, p + d * lung * .72 - s * larg * .36, p + d * lung * .35 - s * larg / 2,
         p + d * lung * .35 + n * larg * .22, p + d * lung * .72 + n * larg * .16]
    f = [[0, 1, 6], [6, 1, 2, 7], [7, 2, 3], [0, 6, 5], [6, 7, 4, 5], [7, 3, 4], [0, 5, 4, 3, 2, 1]]
    c.aggiungi(v, f, _m(col), contorno=cont)


POSE_SERPENTE = ("ascolta", "sale", "scivola")


def serpente(posa="ascolta"):
    """Il serpente attorcigliato al ramo (che passa per x = y = 0). Guarda a destra, verso l'uovo."""
    c = Costruttore(.016)
    R = R_RAMO + .105

    def spira(a0, a1, z0, z1, n):
        return [(R * math.cos(rad(a0 + (a1 - a0) * i / (n - 1))), R * math.sin(rad(a0 + (a1 - a0) * i / (n - 1))), z0 + (z1 - z0) * i / (n - 1)) for i in range(n)]
    if posa == "ascolta":
        P = [(-.46, -.20, .28), (-.42, -.22, .12), (-.30, -.20, .06)] + spira(205, 205 + 710, .10, .66, 17)
        P += [(.33, -.16, .86), (.24, -.26, 1.04), (.30, -.32, 1.20), (.46, -.34, 1.27)]
        testa_p, dirz, rollio = (.55, -.35, 1.25), (1, -.18, -.30), -16
    elif posa == "sale":
        P = [(.10, -.30, -.12), (-.12, -.30, .0), (-.24, -.18, .10)] + spira(200, 200 + 560, .18, .92, 14)
        P += [(.29, -.10, 1.10), (.20, -.24, 1.30), (.12, -.28, 1.50), (.20, -.30, 1.66)]
        testa_p, dirz, rollio = (.27, -.31, 1.75), (.62, -.15, .62), 0
    else:
        P = [(.52, -.18, 1.48), (.40, -.22, 1.60), (.24, -.22, 1.50), (.22, -.16, 1.32)] + spira(-20, -20 - 540, 1.18, .44, 14)
        P += [(-.26, -.12, .34), (-.14, -.30, .30), (.10, -.34, .26), (.30, -.34, .16)]
        testa_p, dirz, rollio = (.40, -.35, .08), (.66, -.12, -.62), 0
    Q = curva(P, 3)
    n = len(Q)
    raggi = [.108 * min(1, .10 + i / (n * .38)) * (1 if i < n * .8 else 1 - .22 * (i / n - .8) / .2) for i in range(n)]
    Tu(c, Q, raggi, "oliva", 8)
    # macchie chiare sul dorso, solo dove si vedono
    for i in range(8, n - 4, 3):
        p, q = Vector(Q[i]), Vector(Q[i + 1])
        d = (q - p).normalized()
        fuori = Vector((p.x, p.y, 0)).normalized() * .6 + Vector((0, -1, .25))
        fuori = (fuori - d * fuori.dot(d)).normalized()
        s = d.cross(fuori)
        o = p + fuori * raggi[i] * .96
        k = raggi[i]
        v = [o - d * k * .62, o + s * k * .55 - fuori * k * .16, o + d * k * .62, o - s * k * .55 - fuori * k * .16]
        c.aggiungi([tuple(a + fuori * .010) for a in v], [[0, 1, 2, 3][::-1]], mat("oliva_2"), contorno=False)
    # testa: asse X locale in avanti, alto Z
    x = Vector(dirz).normalized()
    y = Vector((0, 1, 0))
    y = (y - x * y.dot(x)).normalized()
    M = T(testa_p) @ Matrix((x, y, x.cross(y))).transposed().to_4x4() @ Rx(rollio)
    E(c, (0, 0, 0), (.20, .135, .115), "oliva", seg=12, an=8, M=M)
    E(c, (.13, 0, -.020), (.135, .100, .070), "oliva", seg=10, an=7, M=M)
    E(c, (.05, -.02, -.055), (.17, .115, .055), "oliva_2", seg=10, an=6, cont=False, M=M)
    Tu(c, [(.255, -.035, -.030), (.17, -.108, -.042), (.05, -.140, -.036), (-.03, -.132, -.012)], .009, "contorno", 4, cont=False, M=M)       # bocca
    F = M @ T((.045, -.108, .055))
    if posa == "scivola":                                 # stordito: occhio tondo che gira
        E(c, (0, 0, 0), (.066, .036, .066), luminoso("lume", .9), seg=12, an=8, cont=False, M=F)
        S = [((.008 + .0052 * i) * math.cos(rad(55 * i)), -.038, (.008 + .0052 * i) * math.sin(rad(55 * i))) for i in range(9)]
        Tu(c, S, .0075, "contorno", 4, cont=False, M=F)
    else:                                                 # occhio socchiuso color lume, pupilla a fessura
        E(c, (0, 0, 0), (.068, .036, .060), luminoso("lume", .9), seg=12, an=8, cont=False, M=F)
        E(c, (.012, -.032, -.010), (.013, .010, .040), "contorno", seg=6, an=5, cont=False, M=F)
        _palpebra(c, F, .080, .072, .52 if posa == "ascolta" else .40, 10, "oliva_2", .050)
    a, b = (.262, 0, -.030), (.375, -.01, -.045)
    Tu(c, [a, b], [.013, .011], "lume", 4, M=M)
    for s in (-1, 1):
        Tu(c, [b, (.44, -.01, -.045 + s * .038)], [.011, .004], "lume", 4, M=M)
    return c.appoggia()


def nuvoletta(chi="fratello", verso=1, giu=True):
    """Nuvoletta dei pensieri larga 1,7: orlo a bozzi e dentro scuro, dove risaltano le figurine d'avorio.
    giu=False mette le bollicine in alto, per quando chi pensa sta sopra: allora il centro è a CENTRO_NUBE_SU."""
    c = Costruttore(.016)
    orlo, dentro = ("nube_bordo", "nube") if chi == "fratello" else ("oliva_3", "oliva_nube")
    n = 11
    for i in range(n):
        a = 2 * math.pi * i / n + .15
        k = .20 + .035 * math.sin(i * 2.6)
        E(c, (.62 * math.cos(a), 0, .40 * math.sin(a)), (k, .10, k), orlo, seg=10, an=7)
    P = []
    for i in range(44):                                   # il dentro ricalca i bozzi
        a = 2 * math.pi * i / 44 + .15
        r = 1 + .055 * abs(math.sin(a * n / 2 - .15 * n / 2)) - .03
        P.append((.66 * r * math.cos(a), .455 * r * math.sin(a)))
    lastra(c, P, .10, .025, dentro, M=FR)
    for x, z, k in ((.82, -.52, .105), (1.00, -.70, .068)):
        z = z if giu else -z
        E(c, (verso * x, 0, z), (k, k * .7, k), orlo, seg=10, an=7)
        c.aggiungi(*tornio([(0, k * .62), (.01, k * .6)], 10), mat(dentro), M=FR @ T((verso * x, z, k * .68)), contorno=False)
    return c.appoggia()


CENTRO_NUBE, CENTRO_NUBE_SU = .768, .62     # altezza del centro della nuvoletta sopra la sua base


# ---------------------------------------------------------------------------
# Nido, fondali, albero dei nati
# ---------------------------------------------------------------------------
def _penna(c, p, gira, lung, col, calamo):
    """Penna caduta: lama curva e sottile con il calamo, piatta verso chi guarda."""
    asse_ = [(t * lung, .16 * lung * math.sin(math.pi * .5 * t)) for t in (.12, .30, .52, .74, .90, 1.0)]
    larg = [.045, .105, .125, .110, .070, .012]
    P = [(x, z + l * lung) for (x, z), l in zip(asse_, larg)] + [(x, z - l * lung) for (x, z), l in zip(asse_, larg)][::-1]
    M = T(p) @ Ry(-gira) @ FR
    lastra(c, P, 0, .018, col, cont=FINE, M=M)
    Tu(c, [(-.06 * lung, 0, .012), (.30 * lung, .066 * lung, .020), (.88 * lung, .155 * lung, .020)], [.011, .009, .004], calamo, 4, cont=False, M=M)


def nido(alba=False):
    """Nido di rametti largo 2,4, muschio e piume. Di notte il muschio è bruno: il verde arriva con l'alba."""
    out = {"retro": Costruttore(.014), "fronte": Costruttore(.014)}
    rng = random.Random(12)
    out["retro"].aggiungi(*tornio([(.02, .55), (.12, .86), (.34, .94), (.51, .99), (.50, .88), (.28, .55), (.24, 0)], 20), mat("rametti_3" if alba else "corteccia_3"), contorno=False)
    for i in range(88):
        h = (i % 22) / 21
        a = 2 * math.pi * (i * .618034 % 1)
        r = .62 + .50 * h ** .62
        z = .04 + .54 * h
        am = rad(rng.uniform(20, 40))
        storto = rng.uniform(-.16, .16)
        P = []
        for j in range(4):
            t = (j - 1.5) / 1.5
            rr = r + .05 * t * t * rng.uniform(-.4, 1.8) + rng.uniform(-.02, .02)
            P.append((rr * math.cos(a + am * t), rr * math.sin(a + am * t), max(.02, z + t * storto + rng.uniform(-.02, .02))))
        k = rng.uniform(.027, .041)
        Tu(out["fronte" if math.sin(a) < 0 else "retro"], P, [k * .7, k, k, k * .45], rng.choice(("rametti", "rametti", "rametti_2", "rametti_3")), 3)
    mu = "muschio" if alba else "muschio_notte"
    for i in range(9):
        a = 2 * math.pi * (i + .35) / 9
        q = out["fronte" if math.sin(a) < 0 else "retro"]
        r, z = (1.10, .50) if i % 2 else (1.02, .24)
        for j in range(3):
            E(q, (r * math.cos(a + .10 * j), r * math.sin(a + .10 * j), z + .03 * (j % 2)), (.10, .09, .055), mu, seg=6, an=4, cont=j == 1)
    for a, z, g in ((-128, .52, 158), (-66, .58, 24), (-38, .36, 200), (148, .62, 150), (36, .64, 32)):
        q = out["fronte" if a < 0 else "retro"]
        p = (1.04 * math.cos(rad(a)), 1.10 * math.sin(rad(a)), z)
        _penna(q, (p[0], p[1] - .06, p[2]), g, .42, "avorio" if alba else "miele_3", "miele_2" if alba else "cannella")
    return out


FONDALE = (10.0, 9.0)


def _sfumatura(c, w, h, y, colore, nx=16, nz=18):
    v = [(-w / 2 + w * i / nx, y, h * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nz) for i in range(nx)]
    c.aggiungi(v, f, colorato("fondale", rough=1.0, piatto=True), contorno=False, liscio=True, colori=[(*colore(p[0], p[2]), 1) for p in v])


def _frasca(c, x, z, gira, k, tinta, y, seme=0):
    """Rametto con foglie piatte a più toni, per i fondali (senza contorno)."""
    rng = random.Random(seme)
    M = T((x, y, z)) @ Ry(-gira) @ Sc(k, 1, k)
    m = piatto(tinta)
    Tu(c, [(0, 0, 0), (.6, 0, .05), (1.25, 0, 0)], [.03, .024, .01], m, 4, cont=False, M=M, piatto=.4)
    q = Costruttore(0)
    for i in range(7):
        s = 1 if i % 2 else -1
        g = s * rng.uniform(38, 62) if i < 6 else 0
        _foglia(q, (.12 + .19 * i, 0, .03), (math.cos(rad(g)), 0, math.sin(rad(g))), rng.uniform(.42, .56), .24, m, cont=False)
    c.unisci(q, M)


def fondale_notte():
    """La notte fuori dal guscio: bruno, un alone di luna dietro l'uovo e fronde appena accennate."""
    c = Costruttore(0)
    _sfumatura(c, *FONDALE, 0, lambda x, z: sfuma([(0, "#7A4020"), (.45, "#4A2412"), (1, "#1F0C06")], math.hypot(x / 4.6, (z - 5.0) / 5.4)))
    for i, (x, z, g, k) in enumerate(((-2.7, 8.6, -38, 1.0), (2.9, 8.9, 215, 1.1), (-4.8, 5.4, 12, 1.2), (4.7, 6.2, 172, 1.2), (-2.9, 3.0, 40, .9), (2.9, 2.6, 140, 1.0), (-4.7, 1.2, 25, 1.2), (4.8, 1.0, 150, 1.2), (0, 9.2, -90, .8))):
        _frasca(c, x, z, g, k, "#2C140A" if i % 2 else "#351A0D", -.05 - .01 * i, i)
    return c


def fondale_alba():
    """Il primo cielo a colori: celeste in alto, pesca all'orizzonte, il sole, nuvole e chiome lontane."""
    c = Costruttore(0)
    _sfumatura(c, *FONDALE, 0, lambda x, z: sfuma([(0, "#FFB98C"), (.30, "pesca"), (.50, "#FFE6CC"), (.74, "celeste"), (1, "#A6D3E2")], z / 9))
    L = piatto
    for r, col, y in ((1.25, "#FFD9AE", .02), (.95, "#FFE7BE", .04), (.68, "crepa", .06)):
        COL.setdefault("sole_%d" % int(r * 100), col if col[0] == "#" else COL[col])
        lastra(c, ellisse(r, r, 28, x=1.25, z=3.35), 0, .01, L("sole_%d" % int(r * 100)), M=T((0, -y, 0)) @ FR)
    COL.setdefault("nuvola", "#FFF3E2")
    for x, z, k in ((-2.0, 6.4, 1.0), (2.3, 7.5, .8), (-4.0, 7.8, .9), (4.1, 5.8, 1.0), (.2, 8.3, .6)):
        for dx, dz, r in ((-.55, 0, .26), (-.15, .12, .36), (.30, .06, .30), (.68, -.03, .20)):
            lastra(c, ellisse(r * k * 1.25, r * k * .8, 12, x=x + dx * k, z=z + dz * k), 0, .01, L("nuvola"), M=T((0, -.05 - .004 * dx, 0)) @ FR)
    for riga, (z0, col, amp, y) in enumerate(((2.35, "#C6CFA8", .30, .10), (1.55, "#A9BC92", .34, .14), (.75, "salvia_3", .36, .18))):
        COL.setdefault("chioma_%d" % riga, COL.get(col, col))
        P = [(-5, 0)] + [(-5 + 10 * i / 60, z0 + amp * abs(math.sin(i * .42 + riga * 1.3)) + .16 * math.sin(i * .17 + riga)) for i in range(61)] + [(5, 0)]
        lastra(c, P, 0, .01, L("chioma_%d" % riga), M=T((0, -y, 0)) @ FR)
    return c


PASSO_ALBERO = 7.2
PAGINE = ("radici", "seguito")


def posatoi(pagina="radici"):
    """I dodici posti della pagina: (x, z) del piano del ramo; a sinistra x è negativa."""
    return [((-1 if i % 2 == 0 else 1) * 1.42, .95 + .54 * i) for i in range(12)]


def albero(pagina="radici"):
    """Albero dei nati: tronco largo e dodici rami a mensola. «seguito» si impila sopra ogni PASSO_ALBERO."""
    c = Costruttore(.022)
    r = lambda z: .56 + (.34 * max(0, 1 - z / .9) ** 2 if pagina == "radici" else 0)
    zz = [0, .15, .35, .6, .9] if pagina == "radici" else [0, .9]
    zz += [1.8, 2.7, 3.6, 4.5, 5.4, 6.3, PASSO_ALBERO]
    v, f = [], []
    for i, z in enumerate(zz):
        for j in range(12):
            a = 2 * math.pi * (j + .5) / 12
            k = r(z) * (1.06 if j % 2 else .95) * (1 + (.035 * math.sin(2 * math.pi * z / PASSO_ALBERO * 2 + j) if 0 < z < PASSO_ALBERO else 0))
            v.append((k * math.cos(a), k * .75 * math.sin(a), z))
    for i in range(len(zz) - 1):
        for j in range(12):
            q = (j + 1) % 12
            f.append([i * 12 + j, i * 12 + q, (i + 1) * 12 + q, (i + 1) * 12 + j])
    c.aggiungi(v, f, mat("tronco"))
    rng = random.Random(31)
    for i in range(34):                                   # corteccia: scaglie lunghe a due toni, strette in cima e in fondo
        x = -.50 + 1.0 * ((i * .618034) % 1)
        z, l = .55 + 6.0 * (i + .5) / 34, rng.uniform(.45, .85)
        z1 = min(PASSO_ALBERO - .03, z + l)
        w = rng.uniform(.045, .085)
        y = lambda q: -.42 * 1.06 * math.sqrt(max(0, 1 - (q / .595) ** 2)) - .015
        m = z * .45 + z1 * .55
        q = [(x - w * .2, y(x), z), (x + w, y(x + w), m - .1), (x + w * .5, y(x), z1), (x - w, y(x - w), m)]
        c.aggiungi(q + [(x + w * .1, y(x) - .035, m)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mat(("tronco_2", "tronco_3")[i % 2]), contorno=False)
    for x, z, k in ((.16, 2.05, .13), (-.18, 4.75, .11)):  # nodi del legno
        for h, g, col in ((0, 1.0, "tronco_2"), (.05, .66, "tronco_3"), (.075, .34, "corteccia_3")):
            c.aggiungi(*tornio([(0, k * g), (.03, k * g * .9)], 9), mat(col), M=T((x, -.43 - h, z)) @ FR @ Sc(1, 1.25, 1), contorno=h == 0)
    if pagina == "radici":
        for g in (200, 236, 270, 304, 340):
            a = rad(g)
            Tu(c, [(.55 * math.cos(a), .45 * math.sin(a), .42), (.95 * math.cos(a), .62 * math.sin(a), .12), (1.45 * math.cos(a), .80 * math.sin(a), .035)], [.20, .13, .04], "tronco", 6)
    for i, (x, z) in enumerate(posatoi(pagina)):
        s = 1 if x > 0 else -1
        Tu(c, [(s * .40, -.10, z - .34), (s * .80, -.16, z - .13), (s * 1.40, -.20, z - .075), (s * 2.12, -.18, z - .045)], [.15, .115, .090, .045], ("tronco_2", "tronco")[i // 2 % 2], 6)
        for j in range(6):                                # foglie in punta e sotto
            px = (2.10, 2.02, 1.90, 1.74, 1.10, .92)[j]
            g = (12, -46, 58, -88, -104, -70)[j] + rng.uniform(-12, 12)
            _foglia(c, (s * px, -.24 - .02 * j, z - (.05 if j != 2 else .02) - (.05 if j > 2 else 0)), (s * math.cos(rad(g)), -.05, math.sin(rad(g))), rng.uniform(.34, .44), .21, ("salvia", "salvia_2", "salvia_3")[(i + j) % 3])
    return c


TINTE = {"cannella": ("#A8622E", "#8A4A20", "#E7B77E"), "miele": ("#E3A653", "#C98A3C", "#FBE3B0"), "ruggine": ("#C4532F", "#9C3D22", "#F4B48E"),
         "crema": ("#F1DDB4", "#D3B98A", "#FFF8E8"), "celeste": ("#8FC3D4", "#6DA3B8", "#E6F4F4"), "pesca": ("#F2A285", "#D67F66", "#FFE0CC")}
POSE_UCCELLINO = ("zitto", "canta")


def uccellino(tinta="miele", posa="zitto"):
    """Uno dei nati, cresciuto: un corpo solo, sei tinte, alto circa 0,6. Guarda a destra di tre quarti."""
    c = Costruttore(.012)
    nomi = []
    for i, h in enumerate(TINTE[tinta]):
        COL["uc_%s_%d" % (tinta, i)] = h
        nomi.append("uc_%s_%d" % (tinta, i))
    a, b, p = nomi
    canta = posa == "canta"
    M = Rz(38)
    C_ = T((0, 0, .27)) @ Rx(18 if canta else 26)
    E(c, (0, 0, 0), (.165, .225, .175), a, seg=12, an=8, M=M @ C_)
    E(c, (0, -.055, -.035), (.135, .180, .135), p, seg=10, an=7, cont=False, M=M @ C_)
    H = T((0, -.125, .455 + (.025 if canta else 0))) @ Rx(-24 if canta else 0)
    r = (.140, .135, .130)
    E(c, (0, 0, 0), r, a, seg=12, an=8, M=M @ H)
    for s in (-1, 1):
        F = _su(M @ H, r, s * 42, 8, -.002)
        if canta:
            _arco_occhio(c, F, True, .52)
        else:
            _occhio(c, F, .50, luci=s < 0)           # l'occhio lontano sporge appena dal profilo: senza riflesso
        E(c, (0, .004, 0), (.028, .010, .018), "guancia", seg=8, an=4, cont=False, M=_su(M @ H, r, s * 46, -22))
        W = M @ C_ @ T((s * .150, .02, .05)) @ (Ry(-s * 38) if canta else I4)
        E(c, (0, .03, -.02), (.035, .125, .085), b, R=Rx(-14), seg=8, an=6, M=W)
        piuma(c, (s * .012, .10, -.03), (0, 1, -.28), .17, .09, b, (s, 0, 0), M=W)
        Tu(c, [(s * .055, -.02, .13), (s * .06, -.035, .012)], .014, "zampe", 4, M=M)
        Tu(c, [(s * .06, .025, .014), (s * .06, -.10, .012)], [.013, .010], "zampe", 4, M=M)
    _becco(c, _su(M @ H, r, 0, -6, -.008), .70, 24 if canta else 0)
    for x, g in ((-.03, -8), (.03, 8), (0, 0)):
        piuma(c, (x, .17, .0), (math.sin(rad(g)), 1, .10), .25, .09, b, (0, 0, 1), M=M @ C_, curva_=.03)
    for g, l in ((-30, .10), (0, .13), (32, .10)):
        piuma(c, (0, .01, .115), (math.sin(rad(g)), .35, math.cos(rad(g))), l, .05, a, (0, -1, 0), M=M @ H)
    return c.appoggia(0)


# ---------------------------------------------------------------------------
# Segni dei colpi (nel gioco li disegna il canvas: qui solo per la scena)
# ---------------------------------------------------------------------------
def segno(colpo, col="crepa", r=.028):
    """cerchio (toc), ventaglio (fru), graffi (grat), onda (tum): larghi circa 0,7, centrati nell'origine."""
    c = Costruttore(0)
    m = luminoso(col, 1.0)

    def tr(P, k=1.0, chiuso=False):
        if chiuso:
            P = P + P[:2]
        Tu(c, [(x, 0, z) for x, z in P], r * k, m, 5, cont=False, piatto=.5)
    if colpo == "cerchio":
        tr(ellisse(.30, .30, 22), 1.1, True)
        tr(ellisse(.14, .14, 14), .9, True)
    elif colpo == "ventaglio":
        for g in (30, 60, 90, 120, 150):
            tr([(.10 * math.cos(rad(g)), -.24 + .10 * math.sin(rad(g))), (.52 * math.cos(rad(g)), -.24 + .52 * math.sin(rad(g)))], 1.1)
    elif colpo == "graffi":
        for x in (-.20, 0, .20):
            tr(curva([(x + .10, .28), (x - .02, .02), (x - .10, -.28)], 3), 1.1)
    else:
        for z in (.12, -.12):
            tr([(-.42 + .84 * i / 18, z + .09 * math.sin(i / 18 * 4 * math.pi)) for i in range(19)], 1.1)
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
# Render 1: tutti i modelli, di fronte come nel gioco
# ---------------------------------------------------------------------------
def fratello_intero(faccia="sicuro", ciuffo_="dritto", carattere=None):
    """Fratello, ciuffo e accessorio montati (tutti con l'origine del fratello)."""
    d = {"fratello": fratello(faccia), "ciuffo": Costruttore(.012).unisci(ciuffo(ciuffo_), T(ANCORA_CIUFFO))}
    if carattere:
        d["accessorio"] = accessorio(carattere)
    return d


CIUFFO_DI = {"sicuro": "dritto", "dubbioso": "storto", "confuso": "floscio", "spaventato": "floscio", "felice": "dritto", "dorme": "floscio"}


def _metti(d, x, z, k=1.0, y=0.0, M=I4, ombra_=True):
    """Mette in scena un Costruttore, o tutti quelli di un dizionario, con la base in (x, z)."""
    out = []
    for n, c in (d if isinstance(d, dict) else {"modello": d}).items():
        ob = oggetto(pronto(c).mesh(n), T((x, y, z)) @ M @ Sc(k, k, k))
        ob.visible_shadow = ombra_
        out.append(ob)
    return out


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EFE9E2", .62)
    L = 18.0
    c = Costruttore(0)
    lastra(c, [(-20, -20), (40, -20), (40, 40), (-20, 40)], -1.0, .1, materiale("vetrina", "#CDBFAF", rough=1.0), M=FR)
    oggetto(c.mesh("vetrina"))
    m = _metti
    # 1. il guscio da dentro, in piedi con una crepa in più per volta, e largo
    for i in range(5):
        x = 1.24 + 2.36 * i
        m(guscio(), x, 14.72, .52)
        for n in range(1, i + 1):
            m(crepa(n), x, 14.72, .52, y=-.02)
    m({**guscio(True), **{"crepa%d" % n: crepa(n, True) for n in (1, 3, 5)}}, 13.62, 15.10, .51)
    # 2. uova chiuse e mezzi gusci
    for i, t_ in enumerate(("fratello", "cuculo")):
        m(uovo(t_), 15.98 + 1.28 * i, 16.32, .92)
    for i, t_ in enumerate(("fratello", "mio", "cuculo")):
        m(mezzo_guscio("sotto", t_), 15.72 + .92 * i, 15.62, .68)
        m(mezzo_guscio("sopra", t_), 15.72 + .92 * i, 14.76, .68)
    # 3. il protagonista, le facce e i caratteri del fratello
    for i, p in enumerate(POSE):
        m(protagonista(p), (.95, 2.72, 4.35, 6.95, 8.65)[i], 12.35, 1.36)
    for i, f in enumerate(FACCE):
        m(fratello_intero(f, CIUFFO_DI[f]), .86 + 1.56 * i, 10.42, 1.46)
    for i, q in enumerate(CARATTERI):
        m(fratello_intero("sicuro", "dritto", q), .86 + 1.56 * i, 8.52, 1.46)
    for i, q in enumerate(CIUFFI):
        m(ciuffo(q), 8.60 + (0, .25, 0)[i], 9.62 - .52 * i, 1.35)
    # 4. ombre e figurine
    xs = (1.12, 3.17, 5.05, 6.62, 7.72, 8.83)
    for i, q in enumerate(SAGOME):
        m(ombra(q), xs[i], 6.98, .96, ombra_=False)
    for i, q in enumerate(CHI):
        m(figurina(q), xs[i], 5.32, .92)
    for i, q in enumerate(LATI):
        m(dove(q), 8.62 + (0, .56, .28)[i], 6.10 - (0, 0, .78)[i], .98)
    # 5. serpente, ramo, tavoletta, nuvolette
    for i, q in enumerate((None,) + POSE_SERPENTE):
        x = (10.15, 11.20, 12.42, 13.62)[i]
        m(ramo(), x, 9.45, 1.0)
        if q:
            m(serpente(q), x, 9.45 + TACCHE[2] - SOTTO_TACCA, 1.0)
    m(tavoletta(), 16.28, 9.72, 1.18)
    m(nuvoletta("fratello", 1), 14.75, 8.02, .92)
    m(nuvoletta("serpente", -1), 16.85, 8.02, .92)

    # 6. la notte, e l'alba: l'unica immagine colorata
    def quadro(f, x, z, w, h, k):
        """Ritaglio del fondale largo w e alto h."""
        q = f()
        q.v = [(min(max(p[0], -w / 2 / k), w / 2 / k), p[1], min(max(p[2], .9), .9 + h / k)) for p in q.v]
        m(q, x, z - .9 * k, k, y=.85, ombra_=False)
    quadro(fondale_notte, 11.62, 3.55, 3.76, 5.35, .66)
    quadro(fondale_alba, 15.80, .22, 4.16, 7.35, .91)
    m(nido(False), 11.62, 3.75, 1.36)
    n = nido(True)
    m(n["retro"], 15.80, .60, 1.55)
    m(n["fronte"], 15.80, .60, 1.55, y=-.3)
    m(abbraccio(), 15.80, 1.18, 1.62)
    m(mezzo_guscio("sotto", "mio"), 14.55, 1.36, .84, y=.5, M=Ry(-20))
    m(mezzo_guscio("sopra", "fratello"), 17.10, 1.34, .84, y=.5, M=Ry(24))
    # 7. albero dei nati e uccellini
    for i, p in enumerate(PAGINE):
        m(albero(p), 1.62 + 3.28 * i, .20, .66)
    for i, (x, z) in enumerate(posatoi()):
        if i in (1, 2, 5, 6, 9, 10):
            m(uccellino(list(TINTE)[i % 6], POSE_UCCELLINO[i // 2 % 2]), 1.62 + x * .66, .20 + z * .66, .66, y=-.13, M=Sc(1 if x < 0 else -1, 1, 1))
    for j, p in enumerate(POSE_UCCELLINO):
        for i, q in enumerate(TINTE):
            m(uccellino(q, p), 7.35 + 1.16 * i, 1.95 - 1.68 * j, 1.75)
    luce("principale", 1.8, "#FFF3E0", direzione=(.32, 1.0, -.50), ang=8)
    luce("riempimento", .5, "#FFE9D0", direzione=(-.6, .8, -.1), ang=30).data.use_shadow = False
    camera(sc, (L / 2, -40, L / 2), (L / 2, 0, L / 2), orto=L + .45)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
SCHERMO = (5.0, 8.889)                    # unità dello schermo verticale: 72 punti del canvas per unità


def _faro(nome, pos, verso, forza, col, lato):
    ld = bpy.data.lights.new(nome, "AREA")
    ld.energy, ld.color, ld.size = forza, lineare(col)[:3], lato
    ob = bpy.data.objects.new(nome, ld)
    ob.location = pos
    ob.rotation_euler = (Vector(verso) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render_scena():
    """Il falco passa a destra del mio guscio: ho battuto ala e becco, il fratello ha capito «falco, a destra».
    Il serpente, salito alla terza tacca, ha sentito un colpo solo e pensa alla luna."""
    sc = svuota_scena()
    mondo(sc, "#FFDDB0", .30)
    m = _metti
    m(fondale_notte(), 0, 0, 1.0, y=4.0, ombra_=False)
    ux, uz = .22, .62                                               # il mio uovo
    m(guscio(), ux, uz, 1.0)
    m(crepa(4), ux, uz, 1.0, y=-.01, ombra_=False)
    m(ombra("falco"), ux + .90, uz + 3.30, 1.04, y=.10, ombra_=False)
    # i due colpi scritti sul guscio, e quello appena battuto
    m(segno("ventaglio"), ux - 1.05, uz + 3.86, .84, y=.1, ombra_=False)
    m(segno("cerchio"), ux - .35, uz + 3.84, .84, y=.1, ombra_=False)
    k = 1.62
    px, pz = ux + .62, uz + .32
    m(protagonista("becco"), px, pz, k, y=-.55)
    for r in (.20, .32, .44):                                       # le onde del colpo di becco
        q = Costruttore(0)
        P = ellisse(r, r, 9, 112, 248)
        Tu(q, [(x, 0, z) for x, z in P], .030 - .03 * r, luminoso("crepa", 1.0), 5, cont=False, piatto=.5)
        m(q, px - .47 * k, pz + .81 * k, y=-.6, ombra_=False)
    # il fratello, nel suo uovo, e quello che ha capito
    fx, fz, fk = 1.52, 6.78, 1.12
    u = uovo("fratello")
    m(u["retro"], fx, fz, fk, y=-1.6)
    m(fratello_intero("sicuro"), fx, fz + .13, fk * .92, y=-1.6)
    m(u["fronte"], fx, fz, fk, y=-1.75, ombra_=False)
    nx, nz, nk = -.98, 6.90, 1.30
    m(nuvoletta("fratello", 1), nx, nz, nk, y=-1.7)
    zc = nz + CENTRO_NUBE * nk
    m(figurina("falco"), nx - .27, zc - .38, .58, y=-1.95)
    m(dove("destra"), nx + .56, zc - .27, .84, y=-1.95)
    # il ramo col serpente in ascolto
    rx, rz = -2.00, .42
    m(ramo(), rx, rz, 1.0, y=-1.9)
    m(serpente("ascolta"), rx, rz + TACCHE[2] - SOTTO_TACCA, 1.0, y=-1.9)
    gx, gz, gk = -1.02, 1.42, .70
    m(nuvoletta("serpente", -1, False), gx, gz, gk, y=-1.8)
    m(figurina("luna"), gx, gz + CENTRO_NUBE_SU * gk - .20, .46, y=-1.95)
    # il nido in primo piano
    m(nido(False), 0, -.62, 2.45, y=-1.2)
    _faro("sul_fratello", (fx - .5, -4.2, fz + 1.7), (fx, -1.6, fz + .6), 26, "#FFF0D8", .6)
    luce("luna", 1.0, "#FFE9C4", direzione=(-.35, .8, -.75), ang=6)
    _faro("contro_d", (ux + 1.4, -.45, uz + 3.2), (px, -.55, pz + 1.0), 48, "#FFE3B3", 1.0)
    _faro("contro_s", (ux - 1.2, -.45, uz + 3.2), (px, -.55, pz + 1.2), 32, "#FFD08A", .8)
    luce("davanti", .75, "#FFEBCF", direzione=(.15, 1, -.25), ang=30).data.use_shadow = False
    camera(sc, (0, -30, SCHERMO[1] / 2), (0, 0, SCHERMO[1] / 2), orto=SCHERMO[1])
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

    def uno(nome, pezzo, f, *a):
        def g():
            r = f(*a)
            return r if isinstance(r, dict) else {pezzo: r}
        out[nome] = g
    for p in POSE:
        uno("protagonista-" + p, "protagonista", protagonista, p)
    for p in FACCE:
        uno("fratello-" + p, "fratello", fratello, p)
    for p in CIUFFI:
        uno("ciuffo-" + p, "ciuffo", ciuffo, p)
    for p in CARATTERI:
        uno("carattere-" + p, "accessorio", accessorio, p)
    uno("abbraccio", "abbraccio", abbraccio)
    for nome, largo in (("guscio", False), ("guscio-largo", True)):
        uno(nome, "guscio", guscio, largo)
        for n in range(1, 6):
            uno(nome.replace("guscio", "crepa") + "-%d" % n, "crepa", crepa, n, largo)
    for p in ("fratello", "cuculo"):
        uno("uovo-" + p, "uovo", uovo, p)
    for p in ("fratello", "mio", "cuculo"):
        for q in ("sotto", "sopra"):
            uno("mezzo-guscio-%s-%s" % (p, q), "mezzo_guscio", mezzo_guscio, q, p)
    for p in SAGOME:
        uno("ombra-" + p, "ombra", ombra, p)
    for p in CHI:
        uno("figurina-" + p, "figurina", figurina, p)
    for p in LATI:
        uno("dove-" + p, "dove", dove, p)
    uno("tavoletta", "tavoletta", tavoletta)
    uno("ramo", "ramo", ramo)
    for p in POSE_SERPENTE:
        uno("serpente-" + p, "serpente", serpente, p)
    for p in ("fratello", "serpente"):
        uno("nuvoletta-" + p, "nuvoletta", nuvoletta, p)
    uno("nido-notte", "nido", nido, False)
    uno("nido-alba", "nido", nido, True)
    uno("fondale-notte", "fondale", fondale_notte)
    uno("fondale-alba", "fondale", fondale_alba)
    for p in PAGINE:
        uno("albero-" + p, "albero", albero, p)
    for p in TINTE:
        for q in POSE_UCCELLINO:
            uno("uccellino-%s-%s" % (p, q), "uccellino", uccellino, p, q)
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
