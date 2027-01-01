"""
Sotto il Pollice - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --foglio gallina,topo      # con --uscita: solo queste cose, grandi, su foglio.png
    python costruisci.py --thread N     # limita i thread del render (--campioni N cambia i campioni, di base 48)

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.

LA VISTA. Il davanzale si guarda dall'alto a tre quarti: camera ortografica alta ELEV gradi sull'orizzonte.
1 unità = 100 punti del canvas verticale (360 x 640 = 3,6 x 6,4). +X è la destra dello schermo, +Y va verso la
finestra e sullo schermo si accorcia di sin(ELEV), +Z è l'altezza e si accorcia di cos(ELEV). Le cose hanno il
davanti verso -Y e l'origine al centro della base; quelle in piedi stanno appena rovesciate all'indietro
(posa(nome): Rx(-PENDE)), così la faccia guarda il giocatore; quelle piatte (PIATTE) no.
    schermo(sx, sy, su)   da un punto dello schermo (centro = 0, 0) al punto del davanzale, alzato di su verso la camera
    AL_VETRO, DI_FRONTE   girano verso la camera un modello steso (il disco) o uno in piedi (i pezzetti, i segni)

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    cosa(nome)            una delle 46 cose dell'erbario; nomi in COSE (= PIANTE + OGGETTI + CREATURE)
    pezzetto(nome)        i pezzi che spuntano dal bordo del disco (PEZZETTI); origine nel punto da cui spuntano
    segno(nome)           tiepido, dolce, bagnato (SEGNI)
    disco()  piattino()  anelli(n)  clessidra(sabbia)   sabbia=None: vetro vuoto, la sabbia la disegna il canvas
    cassetto(n, colonna)  cornice_cassetto()    colonna=True per il telefono in orizzontale
    davanzale(largo)      finestra(larga, alta, nx, ny)   tenda()   sfondo(tempo, larga, alta)   TEMPI
    gerani()  gomitolo()  nido()  davanzale_casa()  pollice()
    SGUARDO               "" avanti, "chiusi", "sx" o "dx": gli occhi di tutte le creature costruite da lì in poi
    c.strati              dove comincia nel modello ogni parte che il canvas muove da sola (ali, fiamma, fumo, scintille)
Gli anelli attorno ai piattini, i piattini accesi, il bordo rosso e gli aloni dei segni nel gioco li fa il canvas:
anelli() e il piattino acceso qui servono solo alla scena.

Stile: facce piatte, palette «Mattino sul davanzale», contorno verde nerastro sottile (Solidify a normali invertite).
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

ELEV = 52                  # altezza della camera sull'orizzonte, in gradi
PENDE = 20                 # quanto si rovesciano all'indietro le cose in piedi

# Palette «Mattino sul davanzale»
COL = {
    "pietra": "#D8D6C8", "venatura": "#BDBBAA", "salvia": "#8FA98B", "foglia": "#6FAF5B", "acqua": "#7CC8E0", "terracotta": "#C67B52",
    "noce": "#6E4A33", "petalo": "#F28CA6", "pulcino": "#FFD75E", "velluto": "#16241F", "ottone": "#C8A24B",
    # le cose
    "secco": "#B08A4E", "quercia": "#4E8C4A", "mela": "#D94B3D", "fungo": "#E07B39", "sasso": "#A9ADA3", "muschio": "#7FB35A", "ghiaccio": "#CDEFF5",
    "candela": "#F0D28A", "formaggio": "#F2C14E", "miele": "#E8A02C", "gallina": "#F6F1E4", "bruco": "#8CC152", "falena": "#B8B2A7", "farfalla": "#3BB3B8",
    "rana": "#5BAA57", "topo": "#9C968F", "gufo": "#8A6243", "orso": "#B9783F", "drago": "#2FA37C", "fenice": "#F2703D",
    "piuma": "#F4EDE0", "ala": "#B9A6E0", "fumo": "#A9ACA8", "scintilla": "#FFD75E", "carta": "#E8DCC2", "vetro": "#DDEFE6", "sabbia": "#E9C97A",
    # derivati
    "contorno": "#22322B", "nero": "#1A211E", "bianco": "#FFFFFF", "venatura_2": "#D1CFC0", "pietra_2": "#DEDCD0", "pietra_3": "#C6C4B5",
    "salvia_2": "#A6BDA1", "salvia_3": "#728C70", "foglia_2": "#93C976", "foglia_3": "#558C49", "acqua_2": "#A9DEEE", "acqua_3": "#5AAECB",
    "terracotta_2": "#D8946C", "terracotta_3": "#A6623F", "acceso": "#F3BE8C", "acceso_2": "#FFDDAE", "noce_2": "#855C41", "noce_3": "#543726", "petalo_2": "#F8B4C4", "petalo_3": "#D96A88",
    "velluto_2": "#1E302A", "velluto_3": "#263B34", "terra": "#6A4B3A", "terra_2": "#7D5B46",
    "secco_2": "#CBA765", "secco_3": "#8A693A", "quercia_2": "#6AA85C", "quercia_3": "#3C7040", "corteccia": "#7E5A41", "corteccia_2": "#96704F", "buco": "#2E211B",
    "guscio": "#F1E6CF", "guscio_2": "#D9BE94", "oro": "#EDBB3F", "oro_2": "#FFDD7A", "oro_3": "#C48F27", "becco": "#F0933A", "cresta": "#D94B3D",
    "gallina_2": "#E0D8C6", "guancia": "#F2A09A", "bruco_2": "#B0D873", "bruco_3": "#6B9C3E", "seta": "#EFEBE0", "seta_2": "#D9D3C4", "falena_2": "#948D82", "falena_3": "#DCD6CA",
    "farfalla_2": "#1F6F78", "farfalla_3": "#8FDDD8", "girino": "#5F8069", "girino_2": "#8DAE90", "rana_2": "#C9E3A0", "rana_3": "#438743",
    "marcio": "#8F6540", "marcio_2": "#6B4830", "muffa": "#A9B98A", "fungo_2": "#F6E8D0", "fungo_3": "#C2622A", "sasso_2": "#C0C4BA", "sasso_3": "#8D9188", "muschio_2": "#9CCB6E",
    "ghiaccio_2": "#EEFBFD", "ghiaccio_3": "#A3D8E6", "candela_2": "#F9E6B4", "candela_3": "#D9B566", "fiamma": "#FF9A3C", "fiamma_2": "#FFE27A", "brace": "#FF6A2B", "stoppino": "#3A322C",
    "cenere": "#9A9B97", "cenere_2": "#B9BAB5", "cenere_3": "#777975", "latte": "#FBFAF4", "stagnola": "#7CA6D8", "formaggio_2": "#D99A2E", "formaggio_3": "#F9DB84",
    "topo_2": "#B8B2AA", "rosa_topo": "#EBA7A2", "ape_nero": "#3A2F28", "ala_ape": "#DDF1F5", "miele_2": "#F6BE55", "gufo_2": "#A67C57", "gufo_3": "#6C4A32", "crema": "#F0E0C0",
    "gufone": "#6A5145", "gufone_2": "#8A6E5E", "gufone_3": "#4D3A32", "orso_2": "#E2B07A", "orso_3": "#94592B", "lucciola": "#6B4A56", "lucciola_2": "#F2C9A0", "lucciola_3": "#4A3340", "luce": "#F4F27A",
    "pelle": "#F2B898", "pelle_2": "#E39E80", "unghia": "#FBDCCB", "barba": "#F4F1E8", "tunica": "#5E8FA3", "tunica_2": "#8A6AA8", "tunica_3": "#6F9F58", "drago_2": "#A9E3B4", "drago_3": "#1E7A5E",
    "fenice_2": "#FFB23E", "fenice_3": "#D64B2B", "lino": "#EFE7D3", "lino_2": "#DCD2B9", "geranio": "#E2554B", "lana": "#C98AA8", "lana_2": "#DDA9C0", "lana_3": "#A96A8A", "paglia": "#C9A25E", "paglia_2": "#A98246",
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
        self.strati = []                            # (prima faccia, nome): vedi strato()
        self.v, self.f, self.m, self.mats, self.bordo = [], [], [], [], []
        self.tinte = {}                             # vertice -> colore lineare (solo per gli sfondi sfumati)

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
        self.tinte.update({o + i: t for i, t in altro.tinte.items()})
        return self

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
        if self.tinte:
            at = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
            for i in range(len(self.v)):
                at.data[i].color = self.tinte.get(i, (1, 1, 1, 1))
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
SPESS = 0.012          # spessore del contorno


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


FINITURE = {"ottone": (0.32, 0.45), "oro": (0.30, 0.45), "oro_2": (0.30, 0.45), "oro_3": (0.32, 0.45), "acqua": (0.12, 0.0), "acqua_2": (0.12, 0.0), "acqua_3": (0.15, 0.0),
            "ghiaccio": (0.12, 0.0), "ghiaccio_2": (0.12, 0.0), "ghiaccio_3": (0.12, 0.0), "miele": (0.18, 0.0), "miele_2": (0.18, 0.0), "latte": (0.25, 0.0), "mela": (0.3, 0.0),
            "nero": (0.25, 0.0), "bianco": (0.4, 0.0), "velluto": (0.95, 0.0), "velluto_2": (0.95, 0.0), "velluto_3": (0.95, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    if not isinstance(nome, str):
        return nome
    r, m = FINITURE.get(nome, (0.75, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def trasparente(nome, alfa=0.3, emis=0.0):
    """Vetri: colore pieno con l'alfa, senza rifrazione (costa poco e si esporta bene)."""
    m = materiale(nome + "_vetro", nome, rough=0.08, emis=emis)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alfa
    return m


def sfumato(forza=0.28):
    """Materiale che prende il colore dai vertici: gli sfondi dietro il vetro nascono già fuori fuoco."""
    if "sfumato" in _MAT:
        return _MAT["sfumato"]
    m = materiale("sfumato", "bianco", rough=1.0)
    nt = m.node_tree
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Color"
    b = nt.nodes["Principled BSDF"]
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = forza
    return m


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (fiamme, braci, la pancia della lucciola)."""
    return materiale(nome + "_luce", nome, emis=forza)


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        c.contorna(spess)
        c.contornato = True
    return c


def E(c, x, y, z, rx, ry, rz, col, R=I4, seg=10, an=7, cont=True, M=I4):
    """Ellissoide."""
    c.aggiungi(*sfera(seg, an), mat(col), M=M @ T((x, y, z)) @ R @ Sc(rx, ry, rz), contorno=cont)


def strato(c, nome=""):
    """Da qui in poi le facce sono di una parte che sprite.py renderizza a sé; "" = di nuovo il corpo."""
    c.strati.append((len(c.f), nome))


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


RITTO = Rx(90)            # rizza una lastra: quello che è disegnato in (x, y) finisce in (x, z) con la faccia verso -Y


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


def cuore(k, x=0.0, y=0.0, n=16):
    """Contorno a cuore, alto circa 2k."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append((x + k * math.sin(a) ** 3 * 1.05, y + k / 16 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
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
    """Telo spesso da una griglia di punti P[i][j]; la faccia «sopra» sta dalla parte della normale."""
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
    # due colori sulla stessa pelle: i vertici sono in comune, così il contorno resta chiuso
    base = c.aggiungi(va + vb, fa, mat(sopra), M=M, contorno=cont)
    if mat(sotto) not in c.mats:
        c.mats.append(mat(sotto))
    ms = c.mats.index(mat(sotto))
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


def tratto(c, H, pti, r, col="nero", h=0.008, M=I4, lati=5):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati), mat(col), M=M, contorno=False)


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)


def dipingi(c, v, f, colori, M=None, cont=True):
    """Una pelle sola con un colore per faccia: i vertici restano in comune e il contorno resta chiuso."""
    o = c.aggiungi(v, [], mat(colori[0]), M=M)
    for fa, col in zip(f, colori):
        m = mat(col) if isinstance(col, str) else col
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([o + i for i in fa]), c.m.append(c.mats.index(m)), c.bordo.append(cont)


def a_spicchi(c, prof, seg, colori, M=I4, cont=True, sfasa=0.5):
    """Solido di rotazione (r = 0 ai due poli) con i colori che girano a spicchi."""
    v, f = tornio(prof, seg, sfasa)
    dipingi(c, v, f, [colori[(i % seg) % len(colori)] for i in range(len(f))], M, cont)


def a_fasce(c, prof, seg, colori, M=I4, cont=True):
    """Solido di rotazione (r = 0 ai due poli) con un colore per fascia, dal basso in alto."""
    v, f = tornio(prof, seg)
    dipingi(c, v, f, [colori[(i // seg) % len(colori)] for i in range(len(f))], M, cont)


def a_luce(c, v, f, chiaro, medio, scuro, M=I4, cont=True, su=.55, giu=-.15):
    """Tre toni secondo quanto la faccia guarda in su: chiome, ghiaccio, sassi."""
    w = [M @ Vector(p) for p in v]
    col = []
    for fa in f:
        n = (w[fa[1]] - w[fa[0]]).cross(w[fa[2]] - w[fa[0]]).normalized().z
        col.append(chiaro if n > su else scuro if n < giu else medio)
    dipingi(c, v, f, col, M, cont)


def To(c, prof, seg, col, M=I4, cont=True):
    """Tornito di un colore solo. prof = [(z, r)]."""
    c.aggiungi(*tornio(prof, seg), mat(col) if isinstance(col, str) else col, M=M, contorno=cont)


def Sa(c, poli, spess, col, M=I4, cont=True):
    """Sagoma ritta disegnata in (x, z): la faccia davanti sta a y = -spess."""
    lastra(c, poli, 0, spess, col, cont, M=M @ RITTO)


def foglia(c, M, L, W, sopra="foglia", sotto=None, piega=.25, curva=.15, largo=.45, n=5, punta=.04, cont=True, spess=.014):
    """Foglia, petalo o penna: parte dall'origine e cresce lungo +Z guardando -Y. largo = dove sta la larghezza
    massima (0-1), curva = quanto la punta cade in avanti, piega = quanto i bordi vengono in avanti."""
    P = []
    for i in range(n + 1):
        t = i / n
        q = .5 * t / largo if t < largo else .5 + .5 * (t - largo) / (1 - largo)
        w = max(W / 2 * math.sin(math.pi * q) ** .8, W * punta)
        P.append([(j * w, -curva * L * t * t - piega * abs(j) * w, t * L) for j in (1, 0, -1)])
    foglio(c, P, spess, sopra, sotto or sopra, cont, M)


def stella(R, r, n=4, x=0.0, z=0.0):
    """Contorno a stella: scintille e cristalli."""
    return [(x + (r if i % 2 else R) * math.sin(math.pi * i / n), z + (r if i % 2 else R) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def scintille(c, dove, col="scintilla"):
    """Lucine a quattro punte (x, y, z, raggio) che guardano il giocatore."""
    for x, y, z, r in dove:
        lastra(c, stella(r, r * .28), 0, .012, luminoso(col, .8), M=T((x, y, z)) @ RITTO)


SGUARDO = ""
DOVE = {"sx": -1, "dx": 1}


def _verso(q):
    """Di quanto si spostano le pupille con lo sguardo di adesso."""
    return q * DOVE.get(SGUARDO, 0)


def occhi(c, H, dx, z, r=.026, x=0.0, alt=1.25, M=I4):
    """Due occhi neri semplici con il loro puntino di luce."""
    if SGUARDO == "chiusi":
        for s in (-1, 1):
            tratto(c, H, arco(x + s * dx, z + r * .2, r * 1.25, r * .9, 200, 340, 6), .0105, M=M)
        return
    x += _verso(.022)
    for s in (-1, 1):
        decal(c, H, ellisse(r, r * alt, 10), x + s * dx, z, "nero", h=.010, M=M)
        decal(c, H, ellisse(r * .36, r * .40, 6), x + s * dx - r * .30, z + r * .48, "bianco", h=.016, M=M, anelli=(1.0,))


def occhi_chiusi(c, H, dx, z, r=.04, x=0.0, su=True, M=I4, spess=.010):
    """Occhi chiusi ad arco: su = contenti, giù = sonno."""
    for s in (-1, 1):
        tratto(c, H, arco(x + s * dx, z, r, r * .7, 20, 160) if su else arco(x + s * dx, z, r, r * .6, 200, 340), spess, "nero", M=M)


def guance(c, H, dx, z, r=.028, x=0.0, col="guancia", M=I4):
    for s in (-1, 1):
        decal(c, H, ellisse(r, r * .72, 8), x + s * dx, z, col, h=.008, M=M)


def fiamma(c, x, y, z, h=.2, k=1.0):
    """Fiammella: goccia arancio con il cuore chiaro."""
    M = T((x, y, z)) @ Sc(k, k, 1)
    p = [(0, 0), (.10 * h, .22 * h), (.32 * h, .32 * h), (.58 * h, .20 * h), (.80 * h, .09 * h), (h, 0)]
    c.aggiungi(*tornio(p, 8), luminoso("fiamma", .75), M=M)
    c.aggiungi(*tornio([(a * .62, b * .60) for a, b in p], 8), luminoso("fiamma_2", 1.0), M=M @ T((0, -.17 * h, .05 * h)), contorno=False)


def fumata(c, pti, r, col="fumo"):
    """Filo di fumo: palline che crescono salendo."""
    for i, (x, y, z) in enumerate(pti):
        q = r * (.55 + .45 * i / max(1, len(pti) - 1))
        E(c, x, y, z, q, q, q * .9, col, seg=7, an=5)


def _uovo(h, r, n=8):
    """Profilo d'uovo, più largo in basso."""
    out = [(0, 0)]
    for i in range(1, n):
        a = math.pi * i / n
        out.append((h * (1 - math.cos(a)) / 2, r * math.sin(a) * (1 + .16 * math.cos(a))))
    return out + [(h, 0)]


def _terra(c, r=.23, h=.10):
    To(c, [(0, r), (h * .45, r * .93), (h * .85, r * .55), (h, 0)], 9, "terra")
    for a, q, s in ((40, .80, .030), (150, .85, .026), (255, .78, .034), (320, .9, .024)):
        E(c, r * q * math.cos(rad(a)), r * q * math.sin(rad(a)), h * .45, s, s, s * .8, "terra_2", seg=6, an=4, cont=False)


def _chioma(c, palle, toni=("quercia_2", "quercia", "quercia_3"), seme=3):
    """Chioma a palle sfaccettate, chiara sopra e scura sotto."""
    rnd = random.Random(seme)
    for x, y, z, r in palle:
        v, f = ico(2 if r > .15 else 1, r)
        v = [tuple(Vector(p) * rnd.uniform(.93, 1.06)) for p in v]
        a_luce(c, v, f, *toni, M=T((x, y, z)) @ Rz(rnd.uniform(0, 60)) @ Sc(1, 1, .92))


def _girato(c, g):
    """Il modello già girato di g gradi: davanti verso destra se g > 0."""
    return Costruttore().unisci(c, Rz(g))


def _zampe(c, dx, y=-.15, col="becco", k=1.0):
    """Zampette d'uccello a tre dita."""
    for s in (-1, 1):
        for a in (-32, 0, 32):
            Tu(c, [(s * dx, y, .022), (s * dx + .085 * k * math.sin(rad(a)), y - .085 * k * math.cos(rad(a)), .014)], .017 * k, col, 5)
        Tu(c, [(s * dx, y, .02), (s * dx, y + .03, .11)], .016 * k, col, 5)


def _becco(c, x, y, z, k=1.0, col="becco", M=I4):
    c.aggiungi(*cilindro(6, .046 * k, .004, .10 * k), mat(col), M=M @ T((x, y, z)) @ Rx(100))


# ---------------------------------------------------------------------------
# PIANTE
# ---------------------------------------------------------------------------
def seme():
    c = Costruttore()
    _terra(c)
    a_spicchi(c, [(0, 0), (.05, .055), (.15, .118), (.25, .118), (.35, .062), (.42, 0)], 12, ["secco_3", "secco_3", "piuma"], T((-.03, -.02, .06)) @ Ry(16) @ Sc(1, .66, 1))
    return c


def germoglio():
    c = Costruttore()
    _terra(c)
    p, r = liscia([(0, 0, .06), (.03, 0, .18), (0, -.01, .32)], [.026, .023, .020], 4)
    Tu(c, p, r, "foglia_2", 6)
    foglia(c, T((0, -.01, .31)) @ Ry(-58), .28, .19, "foglia", "foglia_3", curva=.10)
    foglia(c, T((0, -.01, .31)) @ Ry(48), .24, .17, "foglia_2", "foglia_3", curva=.10)
    return c


def _corolla(c, M, L, W, sopra, sotto, n=5, bottone="pulcino", rb=.07, curva=.05, gira=0):
    for i in range(n):
        foglia(c, M @ Ry(gira + 360 / n * i) @ T((0, 0, rb * .35)), L, W, sopra, sotto, piega=.12, curva=curva, largo=.62, punta=.16)
    E(c, 0, -.03, 0, rb, rb * .6, rb, bottone, seg=9, an=6, M=M)


def fiore():
    c = Costruttore()
    _terra(c, .20, .09)
    Tu(c, [(0, 0, .05), (.03, .01, .20), (.01, .01, .36), (0, 0, .54)], .022, "foglia", 6)
    foglia(c, T((.02, 0, .16)) @ Ry(62), .24, .14, "foglia", "foglia_3")
    foglia(c, T((.02, 0, .22)) @ Ry(-58), .20, .12, "foglia_2", "foglia_3")
    _corolla(c, T((0, -.04, .60)) @ Rx(-14), .235, .22, "petalo", "petalo_3", gira=0)
    return c


def secco():
    c = Costruttore()
    _terra(c, .20, .09)
    p, r = liscia([(.02, 0, .05), (.07, 0, .24), (.05, 0, .46), (-.05, -.03, .56), (-.15, -.06, .48)], [.022, .020, .019, .018, .017], 4)
    Tu(c, p, r, "secco_3", 6)
    M = T((-.17, -.08, .46)) @ Ry(20)
    for i in range(5):                                                      # petali accartocciati che pendono
        a = -72 + 36 * i
        foglia(c, M @ T((0, .02 - .02 * (i % 2), 0)) @ Ry(180 + a), .20, .12, "secco" if i % 2 else "secco_2", "secco_3", piega=.5, curva=-.25, largo=.6, punta=.12)
    E(c, 0, -.02, .02, .068, .05, .06, "terra", seg=8, an=6, M=M)
    foglia(c, T((.06, 0, .26)) @ Ry(118), .20, .10, "secco", "secco_3", piega=.6, curva=.3)
    foglia(c, T((.06, -.24, .03)) @ Rz(40) @ Rx(-78), .16, .10, "secco_2", "secco", piega=.4, curva=.2, largo=.6)
    return c


def ghianda():
    c = Costruttore()
    M = T((.04, 0, .05)) @ Ry(-20)
    To(c, [(-.03, 0), (0, .035), (.06, .115), (.16, .155), (.26, .150), (.30, .12)], 11, "secco", M)
    To(c, [(.245, .150), (.27, .185), (.33, .175), (.39, .115), (.42, 0)], 11, "corteccia", M)
    for j, (z, r) in enumerate(((.295, .182), (.355, .150))):               # squamette del cappuccio
        for i in range(11):
            a = 2 * math.pi * (i + .5 * j) / 11
            E(c, r * math.cos(a), r * math.sin(a), z, .024, .024, .020, "secco_3", seg=5, an=4, M=M, cont=False)
    Tu(c, [(0, 0, .40), (.01, 0, .47), (.045, 0, .51)], .020, "noce", 6, M=M)
    decal(c, ("sfera", 0, 0, .15, .155, .155, .18), ellisse(.018, .055, 8), -.07, .17, "candela_2", M=M, gira=8)
    foglia(c, T((.10, -.20, .025)) @ Rz(62) @ Rx(-82), .24, .14, "foglia", "foglia_3", curva=.1)
    return c


def alberello():
    c = Costruttore()
    _terra(c)
    Tu(c, [(0, 0, .05), (.015, 0, .25), (0, 0, .45)], [.034, .028, .020], "corteccia_2", 6)
    Tu(c, [(.01, 0, .24), (.10, 0, .34)], .015, "corteccia_2", 5)
    _chioma(c, [(0, .01, .55, .175), (.13, 0, .38, .085), (-.05, 0, .74, .10)], ("foglia_2", "foglia", "foglia_3"), 5)
    return c


def _radici(c, r, col="corteccia"):
    for a in (-100, -30, 40, 120, 200):
        x, y = math.cos(rad(a)), math.sin(rad(a))
        Tu(c, [(x * r * .5, y * r * .5, .10), (x * r * 1.05, y * r * 1.05, .04), (x * r * 1.6, y * r * 1.6, .015)], [.045, .035, .014], col, 5)


def quercia():
    c = Costruttore()
    To(c, [(0, .12), (.10, .085), (.30, .075), (.45, .095), (.5, 0)], 8, "corteccia")
    _radici(c, .12)
    Tu(c, [(.03, 0, .30), (.16, 0, .46)], [.04, .03], "corteccia", 6)
    _chioma(c, [(0, .05, .66, .25), (-.21, 0, .52, .165), (.22, .01, .53, .170), (.02, -.13, .52, .155), (.05, .02, .86, .14)], seme=7)
    for x, y, z in ((-.22, -.155, .50), (.06, -.285, .50), (.25, -.155, .58)):
        E(c, x, y, z, .022, .022, .030, "secco_2", seg=6, an=4, cont=False)
        E(c, x, y, z + .024, .024, .024, .014, "corteccia", seg=6, an=4, cont=False)
    return c


def cava():
    c = Costruttore()
    To(c, [(0, .24), (.10, .185), (.30, .170), (.48, .185), (.60, .20), (.64, 0)], 10, "corteccia_2")
    _radici(c, .20, "corteccia_2")
    A = [(x, z) for x, z in ellisse(.112, .145, 14)]                        # il buco: ovale scuro con il labbro di corteccia
    MM = T((.0, -.165, .33)) @ Rx(-3)
    E(c, 0, .01, 0, .112, .035, .145, "buco", seg=14, an=6, M=MM, cont=False)
    c.aggiungi(*anello(A, .026, 6), mat("corteccia"), M=MM @ RITTO)
    H = ("sfera", 0, 0, .3, .19, .19, .9)
    for x, z0, z1 in ((-.135, .08, .26), (.13, .10, .22), (-.03, .07, .15), (.14, .44, .56), (-.13, .46, .54)):
        tratto(c, H, [(x, z0), (x * .97, z1)], .009, "corteccia")
    Tu(c, [(-.12, 0, .52), (-.27, -.02, .60), (-.31, -.02, .70)], [.055, .04, .025], "corteccia_2", 6)
    _chioma(c, [(.04, .05, .76, .21), (-.27, .0, .74, .115), (.24, .02, .66, .13)], seme=11)
    return c


def mela():
    c = Costruttore()
    To(c, [(.02, 0), (0, .07), (.05, .145), (.17, .195), (.28, .175), (.345, .10), (.33, .04), (.30, 0)], 11, "mela")
    Tu(c, [(0, 0, .30), (.01, 0, .38), (.04, 0, .44)], .016, "noce", 5)
    foglia(c, T((.015, 0, .39)) @ Ry(62), .20, .12, "foglia", "foglia_3", curva=.1)
    H = ("sfera", 0, 0, .18, .195, .195, .19)
    decal(c, H, ellisse(.026, .055, 8), -.10, .23, "petalo_2", gira=-24)
    return c


def marcia():
    c = Costruttore()
    M = T((0, 0, 0)) @ Ry(8) @ Sc(1.08, 1.08, .84)
    v, f = tornio([(.02, 0), (0, .08), (.05, .165), (.16, .195), (.26, .165), (.32, .095), (.30, .04), (.27, 0)], 11)
    rnd = random.Random(4)
    v = [tuple(Vector(p) * rnd.uniform(.92, 1.03)) for p in v]
    dipingi(c, v, f, [rnd.choice(("marcio", "marcio", "marcio", "secco_3", "fenice_3")) for _ in f], M)
    Tu(c, [(0, 0, .26), (-.01, 0, .34), (-.06, 0, .37)], .016, "noce_3", 5, M=M)
    foglia(c, M @ T((0, 0, .32)) @ Ry(100), .17, .10, "secco", "secco_3", piega=.5, curva=.3)
    H = ("sfera", 0, 0, .165, .205, .205, .17)
    decal(c, H, ellisse(.062, .050, 9), .055, .15, "marcio_2", M=M)
    for x, z, r in ((-.095, .19, .040), (-.055, .235, .026), (-.115, .135, .024), (.055, .15, .030)):
        decal(c, H, ellisse(r, r * .9, 7), x, z, "muffa", M=M, h=.014)
    for x, z in ((-.10, .20), (-.085, .18), (.05, .155), (.065, .14)):
        decal(c, H, ellisse(.008, .008, 5), x, z, "piuma", M=M, h=.020, anelli=(1.0,))
    return c


def _funghetto(c, M, col="fungo", puntini=True):
    To(c, [(0, .075), (.06, .085), (.20, .055), (.34, .055), (.36, 0)], 8, "fungo_2", M)
    To(c, [(.30, .05), (.285, .19), (.31, .215), (.40, .195), (.49, .125), (.54, 0)], 11, col, M)
    To(c, [(.283, .055), (.279, .175)], 11, "fungo_2", M, cont=False)
    if puntini:
        H = ("sfera", 0, 0, .31, .215, .215, .232)
        for x, z, r in ((-.02, .455, .036), (-.125, .39, .030), (.115, .405, .032), (.03, .355, .022), (-.055, .345, .018), (.165, .34, .016)):
            decal(c, H, ellisse(r, r * .8, 8), x, z, "fungo_2", M=M, h=.010)


def fungo():
    c = Costruttore()
    _funghetto(c, T((-.05, .03, 0)))
    _funghetto(c, T((.20, -.12, 0)) @ Ry(8) @ Sc(.52, .52, .52), puntini=False)
    foglia(c, T((-.18, -.16, .01)) @ Ry(-25), .14, .06, "muschio", "foglia_3")
    foglia(c, T((-.15, -.17, .01)) @ Ry(10), .11, .05, "foglia_2", "foglia_3")
    return c


# ---------------------------------------------------------------------------
# OGGETTI: pietra, acqua, cera, latte, miele, bozzoli
# ---------------------------------------------------------------------------
def _masso(c):
    rnd = random.Random(9)
    v, f = ico(2, 1.0)
    v = [tuple(Vector(p) * rnd.uniform(.90, 1.05)) for p in v]
    a_luce(c, v, f, "sasso_2", "sasso", "sasso_3", T((0, .02, .15)) @ Rz(20) @ Sc(.27, .21, .19), su=.6, giu=0)
    a_luce(c, *ico(1, 1.0), "sasso_2", "sasso", "sasso_3", T((.20, -.15, .06)) @ Sc(.10, .09, .08), su=.6, giu=0)


def pietra():
    c = Costruttore()
    _masso(c)
    return c.appoggia()


def muschio():
    c = Costruttore()
    _masso(c)
    rnd = random.Random(2)
    for x, y, z, r in ((-.10, .02, .29, .125), (.08, .03, .285, .115), (-.01, -.07, .27, .10), (-.20, -.03, .20, .075), (.19, -.03, .20, .065), (.20, -.15, .115, .070)):
        v, f = ico(1, 1.0)
        v = [tuple(Vector(p) * rnd.uniform(.9, 1.08)) for p in v]
        a_luce(c, v, f, "muschio_2", "muschio", "foglia_3", T((x, y, z)) @ Rz(rnd.uniform(0, 70)) @ Sc(r, r, r * .55), su=.5, giu=-.1)
    for x, y, z, h in ((-.08, 0, .34, .15), (-.02, -.02, .33, .20), (.10, .02, .33, .13)):
        Tu(c, [(x, y, z), (x + .01, y, z + h)], .010, "foglia_3", 5)
        E(c, x + .01, y, z + h, .024, .024, .034, "secco_2", seg=6, an=5)
    return c.appoggia()


def ghiaccio():
    c = Costruttore()
    lastra(c, [(x * (1 + .12 * math.sin(3 * i)), y * (1 + .10 * math.cos(2.3 * i))) for i, (x, y) in enumerate(ellisse(.31, .27, 14))], 0, .018, "acqua_2", cont=True)
    for x, y, g, s, z in ((-.03, .05, 24, .36, .01), (.21, -.17, -18, .15, .012)):
        v, f = blocco(s, s, s, s * .13)
        a_luce(c, v, f, "ghiaccio_2", "ghiaccio", "ghiaccio_3", T((x, y, z + s / 2)) @ Rz(g), su=.8)
        M = T((x, y, z + s / 2)) @ Rz(g)
        for a, b, w in ((-.30, .26, .055), (-.12, .30, .035)):              # riflessi sulla faccia davanti
            Tu(c, [(a * s, -s * .505, (b - .34) * s), (a * s + .22 * s, -s * .505, b * s)], w * s, "bianco", 5, cont=False, M=M)
        Tu(c, [(-.28 * s, -.02 * s, s * .502), (.10 * s, .26 * s, s * .502)], .045 * s, "bianco", 5, cont=False, M=M)
        Tu(c, [(s * .505, -.20 * s, -.10 * s), (s * .505, .10 * s, .24 * s)], .035 * s, "bianco", 5, cont=False, M=M)
    return c


def _macchia(rx, ry, seme, n=18, forza=.10):
    rnd = random.Random(seme)
    a, b = rnd.uniform(0, 6), rnd.uniform(0, 6)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1 + forza * math.sin(3 * t + a) + forza * .6 * math.sin(5 * t + b)
        out.append((rx * k * math.cos(t), ry * k * math.sin(t)))
    return out


def pozza():
    c = Costruttore()
    lastra(c, _macchia(.31, .29, 3), 0, .030, "acqua", cont=True)
    lastra(c, [(x * .80, y * .78) for x, y in _macchia(.31, .29, 3)], .031, .004, "acqua_2")
    lastra(c, [(x * .62 + .02, y * .60 - .03) for x, y in _macchia(.31, .29, 3)], .036, .004, "acqua")
    Tu(c, [(-.16, .12, .044), (-.10, .165, .044), (-.02, .175, .044)], .014, "bianco", 6, cont=False, piatto=.4)
    E(c, .055, .165, .042, .017, .015, .006, "bianco", seg=7, an=4, cont=False)
    return c


def stagno():
    c = Costruttore()
    lastra(c, ellisse(.33, .33, 16), 0, .06, "acqua_3")
    lastra(c, [(x * .70 + .03, y * .66 - .02) for x, y in _macchia(.33, .33, 8)], .061, .004, "acqua")
    rnd = random.Random(12)
    for i in range(13):                                                     # sassi tutt'intorno
        a = rad(360 / 13 * i + rnd.uniform(-5, 5))
        s = rnd.uniform(.075, .098)
        a_luce(c, *ico(1, 1.0), "sasso_2", "sasso", "sasso_3", T((.345 * math.cos(a), .345 * math.sin(a), .062)) @ Rz(rnd.uniform(0, 90)) @ Sc(s, s * .82, .065))
    lastra(c, [(0, 0)] + ellisse(.125, .125, 13, 20, 335), .068, .014, "foglia", cont=True, M=T((-.10, -.10, 0)) @ Rz(200))
    lastra(c, [(0, 0)] + ellisse(.075, .075, 10, 20, 335), .068, .014, "foglia_2", cont=True, M=T((.13, -.16, 0)) @ Rz(60))
    M = T((-.10, -.10, .085))
    for i in range(6):
        foglia(c, M @ Rz(60 * i) @ Rx(48), .12, .075, "petalo_2", "petalo", largo=.5, curva=-.2)
    E(c, 0, 0, .035, .034, .034, .034, "pulcino", seg=7, an=5, M=M)
    for x, y, h, g in ((.13, .22, .50, 5), (.20, .16, .38, 12), (.05, .25, .40, -6)):  # tife
        MM = T((x, y, .04)) @ Ry(g)
        Tu(c, [(0, 0, 0), (0, 0, h)], .012, "foglia_3", 5, M=MM)
        To(c, [(h - .13, 0), (h - .12, .030), (h - .01, .030), (h, 0)], 7, "corteccia", MM)
    foglia(c, T((.16, .21, .05)) @ Ry(24), .34, .05, "foglia", "foglia_3")
    foglia(c, T((.08, .23, .05)) @ Ry(-22), .30, .05, "foglia_2", "foglia_3")
    return c


def _cera(c, r, h, seme, colate):
    """Cilindro di cera con il bordo morbido e le colate."""
    To(c, [(0, r * 1.06), (.03, r), (h - .03, r), (h, r * .86), (h - .012, r * .55), (h - .02, 0)], 11, "candela")
    rnd = random.Random(seme)
    for a, L in colate:
        x, y = r * math.cos(rad(a)), r * math.sin(rad(a))
        Tu(c, [(x * .86, y * .86, h - .005), (x * 1.04, y * 1.04, h - .04), (x * 1.05, y * 1.05, h - L)], [.030, .032, .026], "candela_2", 6)
        E(c, x * 1.05, y * 1.05, h - L, .034, .034, .040, "candela_2", seg=7, an=5)


def candela():
    c = Costruttore()
    lastra(c, _macchia(.20, .19, 6), 0, .03, "candela_3", cont=True)
    _cera(c, .125, .50, 1, ((-110, .22), (-62, .13), (-15, .19), (160, .16), (70, .12)))
    Tu(c, [(0, 0, .47), (.005, 0, .56)], .012, "stoppino", 5)
    strato(c, "fiamma")
    fiamma(c, .005, 0, .535, .26, .95)
    return c


def mozzicone():
    c = Costruttore()
    lastra(c, _macchia(.29, .26, 21, forza=.14), 0, .035, "candela_3", cont=True)
    lastra(c, [(x * .84, y * .84) for x, y in _macchia(.29, .26, 21, forza=.14)], .036, .012, "candela")
    _cera(c, .135, .155, 2, ((-120, .10), (-55, .12), (10, .10), (150, .10)))
    Tu(c, [(0, 0, .13), (.01, 0, .20), (.045, -.01, .235)], .013, "stoppino", 5)
    E(c, .045, -.01, .238, .019, .019, .019, luminoso("brace", 1.0), seg=6, an=4, cont=False)
    strato(c, "fumo")
    fumata(c, [(.05, 0, .30), (.02, 0, .38), (.06, 0, .47), (.02, 0, .57)], .058)
    return c


def cenere():
    c = Costruttore()
    rnd = random.Random(5)
    v, f = tornio([(0, .32), (.035, .31), (.075, .245), (.125, .15), (.175, .06), (.19, 0)], 11)
    v = [tuple(Vector(p) * rnd.uniform(.92, 1.05)) for p in v]
    a_luce(c, v, f, "cenere_2", "cenere", "cenere_3", T((0, .02, 0)), su=.86)
    for x, y, z, r in ((-.12, -.17, .078, .042), (.09, -.20, .070, .036), (.03, -.10, .130, .036), (.19, -.07, .085, .028), (-.05, -.02, .162, .026)):
        c.aggiungi(*ico(1, r), luminoso("brace", .9), M=T((x, y, z)), contorno=False)
    for x, y, z, g in ((-.21, -.17, .06, 30), (.20, -.19, .06, 80), (-.02, -.26, .055, 10)):
        B(c, x, y, z, .09, .045, .03, "cenere_3", .008, Rz(g) @ Rx(12))
    strato(c, "fumo")
    fumata(c, [(.01, .03, .26), (.06, .03, .35), (.0, .03, .45), (.06, .03, .57)], .062, "cenere_2")
    return c


def latte():
    c = Costruttore()
    To(c, [(0, .13), (.03, .15), (.30, .15), (.40, .115), (.47, .075), (.50, 0)], 11, "latte")
    To(c, [(.46, .078), (.50, .072), (.60, .072), (.605, 0)], 11, "vetro")
    To(c, [(.575, .080), (.585, .092), (.635, .092), (.655, .075), (.66, 0)], 11, "stagnola")
    H = ("sfera", 0, 0, .18, .153, .153, .9)
    decal(c, H, arrotondato(.17, .15, .03, 3), 0, .17, "stagnola", h=.006)
    # una mucchetta stilizzata: musetto rosa e due macchie
    decal(c, H, ellisse(.050, .036, 9), 0, .148, "petalo_2", h=.014)
    decal(c, H, ellisse(.046, .042, 9), 0, .200, "bianco", h=.012)
    for s in (-1, 1):
        decal(c, H, ellisse(.009, .011, 6), s * .020, .205, "nero", h=.020, anelli=(1.0,))
        decal(c, H, ellisse(.008, .010, 6), s * .018, .148, "petalo_3", h=.020, anelli=(1.0,))
    Tu(c, [(-.113, -.108, .32), (-.113, -.108, .10)], .010, "bianco", 5, cont=False)
    return c


def formaggio():
    c = Costruttore()
    P = [(-.30, -.15), (.30, -.15), (.33, .06), (.12, .23)]
    h = .26
    lastra(c, P, 0, h, "formaggio", cont=True)
    lastra(c, [(x * .97, y * .95) for x, y in P], h + .001, .004, "formaggio_3")
    H = ("piano", -.15)
    for x, z, r in ((-.09, .165, .042), (.07, .095, .055), (.205, .185, .036), (-.055, .062, .026), (.225, .055, .022)):
        decal(c, H, ellisse(r, r, 10), x, z, "formaggio_2", h=.004)
        decal(c, H, ellisse(r * .72, r * .72, 9), x + r * .12, z + r * .14, "secco_3", h=.008, anelli=(1.0,))
    for x, y, r in ((.13, .06, .045), (.0, -.04, .030), (.22, -.06, .028)):
        lastra(c, ellisse(r, r, 10, x=x, z=y), h + .006, .003, "formaggio_2")
        lastra(c, ellisse(r * .70, r * .70, 9, x=x + r * .1, z=y - r * .12), h + .010, .003, "secco_3")
    return c


def _esagono(r):
    return [(r * math.sin(rad(60 * i)), r * math.cos(rad(60 * i))) for i in range(6)]


def _vasetto(c, M=I4, coperto=True):
    To(c, [(0, .14), (.03, .175), (.26, .175), (.31, .14), (.33, .14)], 12, "miele", M)
    if coperto:
        To(c, [(.255, .205), (.30, .178), (.315, .150), (.36, .155), (.40, .13), (.415, 0)], 12, "piuma", M)
        c.aggiungi(*anello(ellisse(.152, .152, 12), .018, 6), mat("mela"), M=M @ T((0, 0, .315)))
    else:
        To(c, [(.32, .150), (.335, .165), (.36, .165), (.37, .145), (.345, .125), (.34, 0)], 12, "miele_2", M)
    H = ("sfera", 0, 0, .15, .177, .177, .9)
    decal(c, H, _esagono(.085), 0, .145, "piuma", h=.006, M=M)
    decal(c, H, _esagono(.052), 0, .145, "miele", h=.012, M=M)
    Tu(c, [(-.128, -.128, .24), (-.128, -.128, .10)], .012, "miele_2", 5, cont=False, M=M)


def miele():
    c = Costruttore()
    _vasetto(c)
    M = T((.22, -.17, .045)) @ Rz(35) @ Ry(78)                               # il cucchiaio per il miele
    Tu(c, [(0, 0, .02), (0, 0, .28)], .013, "corteccia_2", 5, M=M)
    To(c, [(-.06, 0), (-.05, .028), (-.035, .040), (-.02, .030), (-.005, .044), (.01, .032), (.025, .040), (.04, 0)], 8, "miele_2", M)
    return c


def _rametto(c):
    p, r = liscia([(-.24, .03, .02), (-.20, .03, .30), (-.10, .02, .60), (.10, 0, .68)], [.034, .028, .024, .018], 4)
    Tu(c, p, r, "corteccia_2", 6)
    Tu(c, [(-.20, .03, .30), (-.30, .03, .40)], .016, "corteccia_2", 5)
    foglia(c, T((.09, 0, .68)) @ Ry(58), .19, .11, "foglia", "foglia_3")
    foglia(c, T((-.29, .03, .39)) @ Ry(-38), .15, .09, "foglia_2", "foglia_3")
    To(c, [(0, .13), (.05, .11), (.08, 0)], 8, "terra", T((-.22, .03, 0)))


def _bozzolo(c, a, b, filo):
    M = T((.03, -.03, .03)) @ Ry(-5)
    To(c, [(.60, .018), (.66, .012)], 5, filo, M)
    prof = [(0, 0), (.03, .075), (.10, .140), (.16, .152), (.22, .165), (.29, .166), (.35, .150), (.42, .135), (.49, .100), (.56, .060), (.61, 0)]
    a_fasce(c, prof, 11, [a, a, b], M)
    H = ("sfera", 0, 0, .27, .172, .172, .33)
    for x0, z0, x1, z1 in ((-.13, .14, .13, .26), (-.14, .30, .12, .40), (-.13, .24, .14, .17)):
        tratto(c, H, [(x0, z0), ((x0 + x1) / 2, (z0 + z1) / 2 + .02), (x1, z1)], .008, filo, M=M)


def bozzolo():
    c = Costruttore()
    _rametto(c)
    _bozzolo(c, "seta", "seta_2", "falena")
    return c


def bozzoloro():
    c = Costruttore()
    _rametto(c)
    _bozzolo(c, "oro", "oro_2", "oro_3")
    strato(c, "scintille")
    scintille(c, [(.26, -.16, .50, .070), (-.14, -.20, .13, .050), (.20, -.20, .18, .036)])
    return c


# ---------------------------------------------------------------------------
# CREATURE
# ---------------------------------------------------------------------------
def uovo():
    c = Costruttore()
    M = T((0, 0, 0)) @ Ry(-6)
    To(c, _uovo(.48, .175), 12, "guscio", M)
    H = ("sfera", 0, 0, .23, .178, .178, .25)
    for x, z, r in ((-.06, .30, .020), (.05, .35, .014), (.09, .22, .022), (-.10, .18, .016), (.0, .17, .013), (.02, .27, .011), (-.03, .40, .012)):
        decal(c, H, ellisse(r, r * .85, 7), x, z, "guscio_2", M=M, h=.012, anelli=(1.0,))
    _paglia(c)
    return c


def _paglia(c, col=("paglia", "paglia_2")):
    """Ciuffo di paglia che tiene in piedi l'uovo."""
    rnd = random.Random(8)
    for i in range(12):
        a = 360 / 12 * i + rnd.uniform(-8, 8)
        r, L = .185 + .02 * (i % 2), .13
        d = Vector((-math.sin(rad(a + rnd.uniform(-22, 22))), math.cos(rad(a + rnd.uniform(-22, 22))), rnd.uniform(-.12, .16)))
        p = Vector((r * math.cos(rad(a)), r * math.sin(rad(a)), .045 + .02 * (i % 3)))
        Tu(c, [p - d * L, p, p + d * L], .019, col[i % 2], 5)


def uovoro():
    c = Costruttore()
    To(c, _uovo(.54, .200), 12, "oro")
    H = ("sfera", 0, 0, .26, .203, .203, .28)
    for x, z, r in ((-.09, .36, .030), (.08, .30, .036), (-.045, .21, .034), (.10, .17, .024), (.02, .43, .024)):
        decal(c, H, stella(r, r * .45, 5), x, z, "oro_2", h=.010, anelli=(1.0,))
    _paglia(c)
    strato(c, "scintille")
    scintille(c, [(-.25, -.14, .50, .075), (.26, -.14, .22, .055), (.20, -.10, .56, .045)])
    return c


def pulcino():
    c = Costruttore()
    E(c, 0, .02, .21, .195, .185, .175, "pulcino")
    E(c, 0, -.03, .42, .175, .165, .155, "pulcino")
    c.aggiungi(*cilindro(5, .05, .004, .12), mat("pulcino"), M=T((0, .20, .24)) @ Rx(-55))
    for a, L, y in ((-34, .13, 0), (-8, .17, .01), (18, .14, -.01), (44, .11, .02)):   # il ciuffo spettinato
        c.aggiungi(*cilindro(5, .030, .003, L), mat("pulcino"), M=T((0, y, .55)) @ Ry(a) @ T((0, 0, L / 2 - .01)))
    for s in (-1, 1):
        E(c, s * .185, -.01, .22, .045, .10, .085, "oro_2", R=Ry(s * 24), seg=8, an=6)
    H = ("sfera", 0, -.03, .42, .175, .165, .155)
    occhi(c, H, .070, .425, .026)
    for s in (-1, 1):                                                       # arrabbiato
        tratto(c, H, [(s * .105, .500), (s * .035, .468)], .011)
    guance(c, H, .118, .375, .024)
    _becco(c, 0, -.215, .385, .85)
    _zampe(c, .075, -.12, k=.95)
    return c


def _cresta(c, x, y, z, k=1.0, M=I4):
    for dy, dz, r in ((-.055, -.01, .040), (.005, .015, .050), (.065, -.005, .040)):
        E(c, x, y + dy * k, z + dz * k, .026 * k, r * k, r * 1.15 * k, "cresta", seg=7, an=5, M=M)


def _bargigli(c, y, z, k=1.0):
    for s in (-1, 1):
        E(c, s * .024 * k, y, z, .020 * k, .016 * k, .038 * k, "cresta", seg=6, an=5)


def gallina():
    c = Costruttore()
    E(c, 0, .06, .30, .215, .27, .205, "gallina", seg=11, an=8)
    Tu(c, [(0, -.05, .38), (0, -.09, .50), (0, -.10, .60)], [.165, .125, .105], "gallina", 10)
    E(c, 0, -.11, .645, .118, .118, .112, "gallina")
    for a, L in ((-26, .30), (0, .34), (26, .30)):                          # coda ritta
        foglia(c, T((0, .27, .36)) @ Rz(a) @ Rx(-30), L, .16, "gallina", "gallina_2", largo=.65, punta=.2, curva=-.2)
    for s in (-1, 1):
        E(c, s * .205, .06, .31, .045, .165, .115, "gallina_2", R=Rx(14), seg=9, an=6)
        for i in range(3):
            E(c, s * .215, .16 + .035 * i, .27 + .035 * i, .035, .06, .035, "gallina_2", seg=6, an=4, cont=False)
    H = ("sfera", 0, -.11, .645, .118, .118, .112)
    occhi(c, H, .058, .665, .021)
    _becco(c, 0, -.245, .640, .85)
    _bargigli(c, -.225, .572)
    _cresta(c, 0, -.09, .765, 1.05)
    _zampe(c, .085, -.06, k=1.1)
    return _girato(c, 32)


def grassa():
    c = Costruttore()
    To(c, [(0, .22), (.05, .32), (.20, .385), (.34, .345), (.47, .22), (.56, .14), (.60, 0)], 12, "gallina", Sc(1, .90, 1))
    E(c, 0, -.05, .615, .140, .130, .120, "gallina")
    H = ("sfera", 0, -.05, .615, .140, .130, .120)
    occhi_chiusi(c, H, .068, .625, .032, su=True)
    guance(c, H, .092, .582, .024)
    _becco(c, 0, -.195, .600, .80)
    _bargigli(c, -.180, .535, .9)
    _cresta(c, .012, -.03, .745, 1.0, M=attorno((0, 0, .70), Ry(14)))
    HC = ("sfera", 0, 0, .20, .385, .3465, .36)
    decal(c, HC, ellisse(.20, .15, 14), 0, .20, "latte", h=.004)
    for s in (-1, 1):                                                       # ali posate sulla pancia piena
        E(c, s * .245, -.215, .26, .135, .060, .075, "gallina_2", R=Rz(s * 30) @ Ry(s * 28), seg=9, an=6)
    for a, L in ((-20, .22), (20, .22)):
        foglia(c, T((0, .28, .34)) @ Rz(a) @ Rx(-30), L, .15, "gallina", "gallina_2", largo=.65, punta=.2)
    for s in (-1, 1):                                                       # zampe distese in avanti
        for a in (-30, 0, 30):
            Tu(c, [(s * .13, -.33, .06), (s * .13 + .07 * math.sin(rad(a)), -.355, .06 + .075 * math.cos(rad(a)))], .018, "becco", 5)
    return c


def _antenne(c, x, y, z, dx=.06, h=.12, col="nero", pallina="nero", r=.010, rp=.020):
    for s in (-1, 1):
        Tu(c, [(x + s * dx * .4, y, z), (x + s * dx * .8, y - .01, z + h * .6), (x + s * dx * 1.35, y - .02, z + h)], r, col, 5)
        E(c, x + s * dx * 1.35, y - .02, z + h, rp, rp, rp, pallina, seg=6, an=5)


def bruco():
    c = Costruttore()
    P = [(.29, .08, .075, .072), (.205, .06, .140, .090), (.10, .035, .185, .100), (-.01, .01, .130, .102), (-.10, -.02, .185, .105)]
    for i, (x, y, z, r) in enumerate(P):
        E(c, x, y, z, r, r, r, ("bruco", "bruco_2")[i % 2], seg=9, an=6)
        if i in (0, 1, 3):
            for s in (-1, 1):
                E(c, x - .01, y + s * r * .62, .030 + (z - r > .06) * .06, .024, .024, .034, "bruco_3", seg=5, an=4)
    hx, hy, hz, r = -.15, -.07, .345, .135
    E(c, hx, hy, hz, r, r, r * .96, "bruco")
    H = ("sfera", hx, hy, hz, r, r, r * .96)
    occhi(c, H, .054, hz + .012, .025, x=hx)
    guance(c, H, .085, hz - .040, .021, x=hx)
    tratto(c, H, arco(hx, hz - .028, .028, .022, 200, 340, 6), .007)
    _antenne(c, hx, hy, hz + .11, .055, .11, "bruco_3", "pulcino")
    return c


def baco():
    c = Costruttore()
    P = [(.30, .10, .120, .115), (.19, .07, .165, .155), (.04, .03, .185, .180), (-.10, -.02, .185, .175)]
    for i, (x, y, z, r) in enumerate(P):
        E(c, x, y, z, r, r, r, ("bruco_2", "bruco")[i % 2], seg=10, an=7)
        if i < 3:                                                           # bottoni gialli sul dorso
            E(c, x - .01, y - r * .72, z + r * .70, .026, .026, .026, "pulcino", seg=6, an=4, cont=False)
        for q in (-1, 1):
            E(c, x + q * .05, y - r * .80, .030, .028, .028, .034, "bruco_3", seg=5, an=4)
    hx, hy, hz, r = -.15, -.13, .385, .165
    E(c, hx, hy, hz, r * 1.08, r, r * .94, "bruco")
    H = ("sfera", hx, hy, hz, r * 1.08, r, r * .94)
    occhi(c, H, .070, hz + .030, .024, x=hx)
    guance(c, H, .112, hz - .020, .034, x=hx)
    _antenne(c, hx, hy, hz + .13, .055, .09, "bruco_3", "pulcino")
    foglia(c, T((hx + .01, hy - r * .98, hz - .055)) @ Ry(108), .19, .13, "foglia_3", "foglia", curva=.05)   # la foglia in bocca
    return c


def _specchia(poli, s):
    return [(s * x, z) for x, z in poli]


def falena():
    c = Costruttore()
    A = [(.03, .47), (.12, .52), (.24, .44), (.37, .24), (.40, .10), (.33, .07), (.27, .11), (.20, .05), (.10, .08), (.03, .20)]
    strato(c, "ali")
    for s in (-1, 1):
        g = lambda k, x0=.03, z0=.36: _specchia([(x0 + (x - x0) * k, z0 + (z - z0) * k) for x, z in A], s)
        Sa(c, g(1), .022, "falena_2", T((0, .05, 0)))
        Sa(c, g(.84), .012, "falena", T((0, .027, 0)), cont=False)
        for x, z, r, col, y in ((.215, .29, .066, "piuma", .014), (.215, .29, .040, "falena_2", .006), (.215, .29, .018, "nero", -.002), (.285, .155, .030, "piuma", .014), (.13, .42, .022, "falena_2", .014)):
            Sa(c, ellisse(r, r, 10, x=s * x, z=z), .008, col, T((0, y, 0)), cont=False)
    strato(c)
    E(c, 0, 0, .23, .085, .080, .165, "falena_3", seg=9, an=8)
    for z in (.14, .20, .26):
        c.aggiungi(*anello(ellisse(.080, .076, 10), .010, 5), mat("falena_2"), M=T((0, 0, z)), contorno=False)
    E(c, 0, -.03, .435, .115, .108, .105, "falena")
    H = ("sfera", 0, -.03, .435, .115, .108, .105)
    occhi(c, H, .052, .440, .027)
    guance(c, H, .075, .393, .016)
    for i in range(7):                                                      # collo di pelliccia
        a = rad(-165 + 25 * i)
        E(c, .085 * math.cos(a), .075 * math.sin(a), .345, .040, .040, .036, "piuma", seg=6, an=5, cont=False)
    for s in (-1, 1):                                                       # antenne a pettine
        p, r = liscia([(s * .035, -.05, .52), (s * .085, -.06, .60), (s * .175, -.07, .645)], [.012, .010, .007], 4)
        Tu(c, p, r, "falena_2", 5)
        for k in (2, 4, 6):
            x, y, z = p[k]
            for q, w in ((.040, .035), (.045, -.030)):
                Tu(c, [(x, y, z), (x + s * q * (.35 if w > 0 else 1), y - .004, z + w)], .008, "falena_2", 4)
    return c


def farfalla():
    c = Costruttore()
    A = [(.03, .33), (.10, .56), (.26, .74), (.38, .73), (.42, .59), (.35, .40), (.20, .30)]
    BB = [(.03, .30), (.20, .29), (.33, .22), (.34, .09), (.24, .03), (.12, .08), (.04, .20)]
    strato(c, "ali")
    for s in (-1, 1):
        for P, (cx, cz) in ((A, (.25, .54)), (BB, (.20, .18))):
            g = lambda k: _specchia([(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in P], s)
            Sa(c, g(1), .022, "farfalla_2", T((0, .05, 0)))
            Sa(c, g(.76), .014, "farfalla", T((0, .029, 0)), cont=False)
        for x, z, r in ((.285, .60, .050), (.20, .47, .032), (.225, .165, .040)):
            Sa(c, ellisse(r, r, 9, x=s * x, z=z), .008, "farfalla_3", T((0, .014, 0)), cont=False)
        for x, z in ((.385, .665), (.375, .575), (.305, .10)):
            Sa(c, ellisse(.016, .016, 7, x=s * x, z=z), .008, "piuma", T((0, .027, 0)), cont=False)
    strato(c)
    E(c, 0, 0, .21, .058, .058, .175, "farfalla_2", seg=8, an=7)
    E(c, 0, -.03, .435, .105, .100, .098, "farfalla")
    H = ("sfera", 0, -.03, .435, .105, .100, .098)
    occhi(c, H, .046, .442, .024)
    guance(c, H, .070, .398, .017)
    tratto(c, H, arco(0, .412, .022, .016, 200, 340, 6), .006)
    _antenne(c, 0, -.02, .52, .055, .14, "farfalla_2", "pulcino")
    return c


def girino():
    c = Costruttore()
    lastra(c, _macchia(.33, .30, 14), 0, .030, "acqua", cont=True)
    lastra(c, [(x * .82, y * .80) for x, y in _macchia(.33, .30, 14)], .031, .004, "acqua_2")
    p, r = liscia([(.04, .06, .16), (.17, .13, .17), (.25, .12, .27), (.31, .10, .40)], [.10, .065, .045, .012], 4)
    Tu(c, p, r, "girino", 7)
    foglia(c, T((.20, .125, .17)) @ Ry(24), .32, .17, "girino_2", "girino_2", piega=0, curva=0)      # la pinna
    E(c, -.05, -.02, .19, .195, .175, .165, "girino", seg=11, an=8)
    H = ("sfera", -.05, -.02, .19, .195, .175, .165)
    decal(c, H, ellisse(.115, .070, 12), -.05, .125, "girino_2", h=.006)
    for s in (-1, 1):
        decal(c, H, ellisse(.044, .052, 10), -.05 + s * .082, .245, "piuma", h=.008)
    occhi(c, ("sfera", -.05, -.02, .19, .203, .183, .173), .080, .240, .029, x=-.05)
    tratto(c, H, arco(-.05, .165, .034, .026, 200, 340, 7), .008)
    guance(c, H, .125, .180, .022, x=-.05)
    for x, y, z, q in ((-.27, -.10, .30, .026), (-.31, -.06, .40, .018)):
        E(c, x, y, z, q, q, q, "acqua_2", seg=7, an=5)
    return c


def _rana(c, guancia="guancia"):
    E(c, 0, .05, .19, .200, .195, .180, "rana", seg=11, an=8)
    HB = ("sfera", 0, .05, .19, .200, .195, .180)
    decal(c, HB, ellisse(.125, .110, 12), 0, .160, "rana_2", h=.008)
    for s in (-1, 1):
        E(c, s * .205, .05, .105, .085, .155, .095, "rana", R=Rz(s * 24), seg=9, an=6)
        E(c, s * .235, -.10, .025, .065, .085, .024, "rana_3", R=Rz(s * 18), seg=8, an=4)
        Tu(c, [(s * .115, -.10, .22), (s * .125, -.155, .10), (s * .105, -.18, .025)], [.042, .034, .030], "rana", 6)
        for a in (-28, 4, 36):
            Tu(c, [(s * .105, -.175, .022), (s * .105 + s * .07 * math.sin(rad(a)), -.175 - .07 * math.cos(rad(a)), .015)], .017, "rana_3", 5)
    E(c, 0, -.04, .375, .205, .170, .130, "rana", seg=11, an=8)
    H = ("sfera", 0, -.04, .375, .205, .170, .130)
    for s in (-1, 1):
        E(c, s * .115, -.055, .480, .068, .062, .068, "rana", seg=9, an=6)
        HO = ("sfera", s * .115, -.055, .480, .068, .062, .068)
        if SGUARDO == "chiusi":
            tratto(c, HO, arco(s * .115, .486, .042, .026, 195, 345, 7), .0105)
            continue
        q = s * .112 + _verso(.016)
        decal(c, HO, ellisse(.046, .046, 10), s * .115, .484, "piuma", h=.007)
        decal(c, HO, ellisse(.027, .034, 9), q, .482, "nero", h=.013)
        decal(c, HO, ellisse(.010, .011, 6), q - .009, .498, "bianco", h=.019, anelli=(1.0,))
    tratto(c, H, arco(0, .400, .115, .068, 205, 335, 9), .010, "rana_3")
    guance(c, H, .148, .365, .028, col=guancia)
    for s in (-1, 1):
        decal(c, H, ellisse(.007, .008, 5), s * .022, .415, "rana_3", h=.010, anelli=(1.0,))
    for x, y, z in ((.12, .19, .26), (-.10, .21, .27), (.0, .22, .30)):
        E(c, x, y, z, .032, .032, .018, "rana_3", seg=6, an=4, cont=False)


def rana():
    c = Costruttore()
    _rana(c)
    return c


def principe():
    c = Costruttore()
    _rana(c, "petalo")
    M = T((0, -.035, .490)) @ Rx(-6)                                        # la coroncina
    n = 10
    v = [(.082 * math.cos(2 * math.pi * i / n), .082 * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    v += [(.094 * math.cos(2 * math.pi * i / n), .094 * math.sin(2 * math.pi * i / n), .13 if i % 2 else .065) for i in range(n)]
    v += [(.074 * math.cos(2 * math.pi * i / n), .074 * math.sin(2 * math.pi * i / n), .12 if i % 2 else .060) for i in range(n)]
    f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i] for i in range(n)]
    f += [[2 * n + i, 2 * n + (i + 1) % n, (i + 1) % n, i] for i in range(n)]
    c.aggiungi(v, f, mat("oro"), M=M)
    for i in range(1, n, 2):
        a = 2 * math.pi * i / n
        E(c, .088 * math.cos(a), .088 * math.sin(a), .137, .019, .019, .019, "petalo", seg=6, an=5, M=M)
    E(c, 0, -.092, .035, .020, .012, .022, "mela", seg=6, an=5, M=M, cont=False)
    for s in (-1, 1):                                                       # ciglia
        for a in (12, 42):
            x, z = s * .115 + s * .045 * math.cos(rad(a)), .484 + .045 * math.sin(rad(a))
            Tu(c, [(x, -.112, z), (x + s * .032, -.112, z + .022)], .008, "nero", 4, cont=False)
    for i in range(7):                                                      # colletto di petali
        a = rad(-150 + 20 * i)
        foglia(c, T((.155 * math.cos(a), -.01 + .155 * math.sin(a), .270)) @ Rz(math.degrees(a) + 90) @ Rx(125), .10, .085, "petalo", "petalo_3", largo=.6, punta=.2)
    return c


def ape():
    c = Costruttore()
    strato(c, "ali")
    for s in (-1, 1):
        foglia(c, T((s * .06, .10, .32)) @ Rz(s * 10) @ Ry(s * 52), .34, .20, "ala_ape", "acqua_2", largo=.62, punta=.2, piega=.05, curva=0)
        foglia(c, T((s * .07, .11, .27)) @ Rz(s * 10) @ Ry(s * 88), .24, .14, "ala_ape", "acqua_2", largo=.62, punta=.2, piega=.05, curva=0)
    strato(c)
    a_fasce(c, [(.02, 0), (.05, .095), (.11, .155), (.17, .180), (.23, .182), (.29, .160), (.35, .110), (.40, 0)], 11,
            ["ape_nero", "pulcino", "ape_nero", "pulcino", "ape_nero", "pulcino", "pulcino"], T((0, .04, 0)) @ Sc(1, .95, 1))
    E(c, 0, -.04, .465, .165, .150, .140, "pulcino")
    H = ("sfera", 0, -.04, .465, .165, .150, .140)
    occhi(c, H, .066, .478, .028)
    guance(c, H, .108, .428, .025)
    tratto(c, H, arco(0, .435, .028, .022, 200, 340, 7), .008)
    _antenne(c, 0, -.04, .59, .070, .11, "ape_nero", "ape_nero", .012, .024)
    for s in (-1, 1):
        Tu(c, [(s * .13, -.09, .25), (s * .10, -.19, .22)], .020, "ape_nero", 5)
        E(c, s * .070, -.065, .045, .044, .062, .038, "ape_nero", seg=7, an=5)
    return c


def topo():
    c = Costruttore()
    E(c, 0, .06, .18, .175, .175, .180, "topo", seg=11, an=8)
    decal(c, ("sfera", 0, .06, .18, .175, .175, .180), ellisse(.105, .110, 11), 0, .160, "topo_2", h=.008)
    p, r = liscia([(.08, .20, .06), (.26, .16, .05), (.33, .02, .06), (.29, -.12, .10)], [.030, .024, .018, .010], 4)
    Tu(c, p, r, "rosa_topo", 6)
    for s in (-1, 1):                                                       # orecchie
        M = T((s * .135, -.02, .500)) @ Rz(s * 14) @ Ry(s * 12)
        E(c, 0, 0, 0, .098, .030, .100, "topo", seg=11, an=6, M=M)
        E(c, 0, -.022, -.004, .066, .016, .068, "rosa_topo", seg=10, an=5, M=M, cont=False)
        E(c, s * .092, -.100, .036, .048, .078, .036, "rosa_topo", R=Rz(s * 14), seg=7, an=5)
        Tu(c, [(s * .125, -.06, .24), (s * .10, -.15, .20), (s * .045, -.175, .22)], [.034, .028, .024], "topo", 6)
        E(c, s * .038, -.180, .222, .025, .025, .025, "rosa_topo", seg=6, an=5)
    E(c, 0, -.05, .375, .155, .150, .130, "topo", seg=11, an=8)
    E(c, 0, -.185, .335, .062, .070, .050, "topo_2", seg=8, an=6)
    E(c, 0, -.252, .352, .024, .020, .020, "petalo_3", seg=7, an=5)
    H = ("sfera", 0, -.05, .375, .155, .150, .130)
    occhi(c, H, .068, .398, .026)
    for s in (-1, 1):                                                       # baffi
        for dz in (.018, -.014):
            Tu(c, [(s * .05, -.205, .335 + dz * .6), (s * .175, -.205, .335 + dz * 2)], .006, "contorno", 4, cont=False)
        Tu(c, [(s * .014, -.235, .306), (s * .014, -.240, .284)], .012, "bianco", 4, cont=False)
    return _girato(c, -10)


def _gufo(c, piume, petto, ali, k_occhio=.098, chevron=True, anello_=None):
    To(c, [(0, .13), (.05, .20), (.20, .245), (.38, .235), (.52, .215), (.62, .160), (.66, 0)], 12, piume, Sc(1, .88, 1))
    HB = ("sfera", 0, 0, .28, .250, .220, .40)
    decal(c, HB, ellisse(.150, .165, 13), 0, .190, petto, h=.004)
    if chevron:
        for x, z in ((-.065, .27), (.065, .27), (0, .215), (-.07, .165), (.07, .165), (0, .105)):
            tratto(c, HB, [(x - .024, z + .012), (x, z - .012), (x + .024, z + .012)], .008, ali, h=.012)
    for s in (-1, 1):
        E(c, s * .235, .01, .27, .050, .135, .195, ali, R=Ry(s * 6), seg=9, an=7)
        y = -.185
        M = T((s * .092, y, .475)) @ Rz(s * 20) @ Rx(-6)
        E(c, 0, 0, 0, k_occhio, .035, k_occhio, petto, seg=13, an=6, M=M)
        q = _verso(.020)
        if SGUARDO == "chiusi":
            Tu(c, [(x, -.036, z) for x, z in arco(0, .012, k_occhio * .62, k_occhio * .42, 200, 340, 7)], .012, "nero", 5, cont=False, M=M)
        else:
            if anello_:
                E(c, q * .5, -.018, 0, k_occhio * .70, .026, k_occhio * .70, anello_, seg=12, an=6, M=M, cont=False)
            E(c, q, -.026, 0, k_occhio * .50, .026, k_occhio * .54, "nero", seg=11, an=6, M=M, cont=False)
            E(c, q - .018, -.050, .024, .014, .008, .016, "bianco", seg=6, an=4, M=M, cont=False)
        for a in (-30, 0, 30):
            Tu(c, [(s * .085, -.17, .025), (s * .085 + .07 * math.sin(rad(a)), -.17 - .07 * math.cos(rad(a)), .018)], .021, "becco", 5)
    c.aggiungi(*cilindro(5, .034, .004, .095), mat("becco"), M=T((0, -.235, .415)) @ Rx(158))


def gufo():
    c = Costruttore()
    _gufo(c, "gufo", "crema", "gufo_3")
    for s in (-1, 1):
        c.aggiungi(*cilindro(5, .055, .006, .10), mat("gufo_3"), M=T((s * .115, -.02, .655)) @ Ry(s * 22))
    foglia(c, T((0, -.10, .665)) @ Rx(28), .10, .10, "gufo_2", "gufo_2")
    return c


def gufone():
    """Il gran gufo: più grande, scuro, i ciuffi lunghi, le sopracciglia bianche e gli occhi d'oro, su un ceppo."""
    c = Costruttore()
    To(c, [(0, .30), (.05, .27), (.10, .26), (.115, .23), (.116, 0)], 11, "corteccia_2")
    To(c, [(.117, .20), (.121, 0)], 11, "paglia", cont=False)
    g = Costruttore()
    _gufo(g, "gufone", "crema", "gufone_3", .110, anello_="oro")
    for s in (-1, 1):                                                       # sopracciglia che diventano ciuffi
        p, r = liscia([(s * .012, -.225, .520), (s * .10, -.205, .590), (s * .18, -.13, .665), (s * .235, -.07, .765)], [.020, .030, .030, .005], 4)
        Tu(g, p, r, "piuma", 6)
        foglia(g, T((s * .165, -.03, .625)) @ Ry(s * 24), .29, .17, "gufone_2", "gufone_3", largo=.35)
    for i in range(7):                                                      # collare di penne chiare
        a = rad(-162 + 24 * i)
        foglia(g, T((.225 * math.cos(a), .195 * math.sin(a), .385)) @ Rz(math.degrees(a) + 90) @ Rx(172), .11, .10, "gufone_2", "gufone_3", largo=.5, punta=.12)
    c.unisci(g, T((0, 0, .115)) @ Sc(1.05, 1.05, 1.0))
    return c


def orsetto():
    c = Costruttore()
    E(c, 0, .06, .20, .215, .190, .205, "orso", seg=11, an=8)
    for s in (-1, 1):
        E(c, s * .150, .0, .620, .066, .036, .066, "orso", seg=9, an=6)
        E(c, s * .150, -.022, .618, .040, .022, .040, "orso_2", seg=8, an=5, cont=False)
        E(c, s * .185, -.135, .070, .070, .080, .070, "orso", seg=8, an=6)
        E(c, s * .195, -.208, .075, .040, .018, .042, "orso_2", seg=8, an=5, cont=False)
        Tu(c, [(s * .175, .02, .27), (s * .205, -.12, .24), (s * .125, -.215, .185)], [.060, .056, .050], "orso", 7)
    E(c, 0, -.03, .490, .195, .170, .165, "orso", seg=12, an=9)
    H = ("sfera", 0, -.03, .490, .195, .170, .165)
    occhi(c, H, .080, .520, .026)
    E(c, 0, -.185, .425, .085, .070, .066, "orso_2", seg=10, an=7)
    E(c, 0, -.252, .455, .034, .022, .025, "nero", seg=8, an=6)
    guance(c, H, .135, .455, .024, col="guancia")
    _vasetto(c, T((0, -.235, .040)) @ Sc(.80, .80, .80), coperto=False)     # il vasetto tenuto con le zampe
    for x, z, r in ((-.052, .425, .024), (.060, .400, .020)):               # miele sul muso
        decal(c, ("sfera", 0, -.185, .425, .085, .070, .066), ellisse(r, r, 7), x, z, "miele_2", h=.008)
    E(c, .035, -.262, .425, .020, .014, .030, "miele", seg=6, an=5, cont=False)
    return c


def lucciola():
    c = Costruttore()
    strato(c, "ali")
    for s in (-1, 1):                                                       # elitre aperte e ali
        foglia(c, T((s * .05, .11, .36)) @ Rz(s * 8) @ Ry(s * 60), .30, .15, "ala_ape", "acqua_2", largo=.62, punta=.2, piega=.05, curva=0)
        foglia(c, T((s * .07, .07, .40)) @ Rz(s * 14) @ Ry(s * 128), .34, .19, "lucciola", "lucciola_3", largo=.45, piega=-.2, curva=0)
    strato(c)
    v, f = tornio([(.03, 0), (.05, .09), (.12, .165), (.20, .180), (.28, .155), (.34, .10), (.37, 0)], 11)
    dipingi(c, v, f, [luminoso("luce", .9) if i // 11 < 4 else mat("lucciola") for i in range(len(f))], T((0, 0, 0)))
    for z, r in ((.12, .167), (.205, .182)):
        c.aggiungi(*anello(ellisse(r, r, 11), .010, 5), mat("oro"), M=T((0, 0, z)), contorno=False)
    E(c, 0, -.03, .460, .155, .142, .130, "lucciola_2")
    E(c, 0, .025, .535, .150, .130, .085, "lucciola", seg=11, an=7)
    H = ("sfera", 0, -.03, .460, .155, .142, .130)
    HH = ("sfera", 0, -.032, .458, .158, .146, .130)
    occhi(c, HH, .062, .450, .027)
    guance(c, H, .100, .405, .022)
    tratto(c, H, arco(0, .410, .026, .020, 200, 340, 7), .007)
    _antenne(c, 0, -.02, .60, .065, .13, "lucciola_3", "luce", .011, .022)
    for s in (-1, 1):
        Tu(c, [(s * .12, -.09, .30), (s * .15, -.18, .25)], .018, "lucciola_3", 5)
        E(c, s * .070, -.075, .045, .042, .060, .036, "lucciola_3", seg=7, an=5)
    return c


def _gnomo(c, M=I4, veste="tunica", cappello="fungo", leggero=False):
    """Gnomo con il cappello di fungo. leggero = meno facce, per la tavolata."""
    s_ = 8 if leggero else 10
    To(c, [(0, .165), (.03, .180), (.20, .140), (.36, .105), (.40, 0)], s_, veste, M)
    if not leggero:
        c.aggiungi(*anello(ellisse(.163, .163, 10), .017, 5), mat("noce"), M=M @ T((0, 0, .135)), contorno=False)
        B(c, 0, -.178, .135, .055, .018, .050, "ottone", .008, M=M, cont=False)
        for s in (-1, 1):
            E(c, s * .075, -.145, .030, .058, .080, .036, "noce_3", seg=8, an=5, M=M)
    for s in (-1, 1):
        Tu(c, [(s * .10, .0, .315), (s * .165, -.05, .225), (s * .125, -.13, .180)], [.045, .042, .036], veste, 6, M=M)
        E(c, s * .120, -.145, .178, .035, .035, .033, "pelle", seg=6, an=5, M=M)
    E(c, 0, -.02, .430, .130, .120, .110, "pelle", seg=s_, an=6, M=M)
    Sb = [(-.125, .425), (-.115, .30), (-.05, .19), (0, .165), (.05, .19), (.115, .30), (.125, .425), (.05, .385), (-.05, .385)]
    Sa(c, Sb, .05, "barba", M @ T((0, -.105, 0)) @ Rx(4))
    H = ("sfera", 0, -.02, .430, .130, .120, .110)
    E(c, 0, -.165, .418, .034, .030, .030, "pelle_2", seg=7, an=5, M=M)
    occhi(c, H, .054, .455, .020 if not leggero else .024, M=M)
    MC = M @ T((0, .035, .022)) @ attorno((0, 0, .47), Rx(-20))                # il cappello sta indietro: si vedono gli occhi
    To(c, [(.480, .10), (.470, .200), (.500, .222), (.58, .205), (.68, .135), (.735, 0)], s_ + 1, cappello, MC)
    if not leggero:
        To(c, [(.468, .11), (.466, .188)], 11, "fungo_2", MC, cont=False)
    HC = ("sfera", 0, 0, .50, .222, .222, .235)
    for x, z, r in ((-.02, .665, .036), (-.135, .600, .032), (.125, .610, .036), (.02, .565, .024)):
        decal(c, HC, ellisse(r, r * .8, 7), x, z, "fungo_2", h=.012, M=MC, anelli=(1.0,) if leggero else (.5, 1.0))


def gnomo():
    c = Costruttore()
    _gnomo(c)
    return c


def festa():
    """La festa degli gnomi: tre gnomi a tavola, la torta e la lanterna accesa in mezzo."""
    c = Costruttore()
    for x, y, g, v, h in ((-.27, .10, 14, "tunica_2", "petalo"), (.27, .10, -14, "tunica_3", "pulcino"), (0, .20, 0, "tunica", "fungo")):
        _gnomo(c, T((x, y, .05)) @ Rz(g) @ Sc(.62, .62, .72), v, h, True)
    lastra(c, arrotondato(.80, .30, .10, 3), .225, .035, "noce_2", cont=True, M=T((0, -.17, 0)))
    lastra(c, arrotondato(.34, .315, .02, 2), .262, .006, "piuma", cont=True, M=T((0, -.17, 0)))
    Sa(c, [(-.17, .262), (-.17, .155), (-.085, .115), (0, .155), (.085, .115), (.17, .155), (.17, .262)], .010, "piuma", T((0, -.327, 0)))
    for x in (-.32, .32):
        for y in (-.28, -.06):
            Tu(c, [(x, y, 0), (x, y, .23)], .026, "noce", 5)
    # la lanterna
    M = T((0, -.17, .268))
    To(c, [(0, .062), (.018, .062), (.03, 0)], 8, "ottone", M)
    c.aggiungi(*tornio([(.02, .040), (.05, .052), (.11, .052), (.14, .036)], 8), luminoso("fiamma_2", 1.1), M=M)
    To(c, [(.135, .062), (.155, .058), (.19, .018), (.20, 0)], 8, "ottone", M)
    # torta e boccali
    To(c, [(.262, .070), (.315, .070), (.320, 0)], 9, "petalo_2", T((-.25, -.18, 0)))
    To(c, [(.318, .073), (.335, .066), (.340, 0)], 9, "bianco", T((-.25, -.18, 0)))
    E(c, -.25, -.18, .350, .018, .018, .018, "mela", seg=6, an=5)
    for x, y in ((.21, -.22), (.32, -.14)):
        To(c, [(.262, .032), (.330, .034), (.345, .026), (.350, 0)], 7, "ottone", T((x, y, 0)))
        E(c, x, y, .348, .032, .032, .016, "bianco", seg=7, an=4, cont=False)
    return c


def _guscio(c, r=.23, h=.21, col="oro", dentro="oro_2", n=14):
    """Mezzo guscio rotto con l'orlo a zig zag."""
    v, f = [], []
    for j, (z, q) in enumerate(((0, .10), (.35, .72), (.72, .96), (1.0, 1.0))):
        for i in range(n):
            a = 2 * math.pi * i / n
            zz = z * h + ((.045 if i % 2 else -.025) if j == 3 else 0)
            v.append((r * q * math.cos(a), r * q * math.sin(a), max(zz, 0)))
    for j in range(3):
        f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    f.append(list(reversed(range(n))))
    o = len(v)                                                              # pelle di dentro
    v += [(x * .90, y * .90, z) for x, y, z in v[3 * n:4 * n]] + [(x * .85, y * .85, z + .02) for x, y, z in v[n:2 * n]]
    f2 = [[3 * n + i, 3 * n + (i + 1) % n, o + (i + 1) % n, o + i] for i in range(n)] + [[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)]
    f2.append([o + n + i for i in range(n)])
    dipingi(c, v, f + f2, [col] * len(f) + [dentro] * len(f2))


def drago():
    c = Costruttore()
    _guscio(c)
    strato(c, "ali")
    for s in (-1, 1):                                                       # alucce
        A = [(.06, .30), (.17, .50), (.33, .54), (.30, .44), (.34, .36), (.25, .35), (.23, .27), (.15, .29)]
        Sa(c, _specchia(A, s), .024, "drago_3", T((0, .12, 0)) @ Rz(s * 12))
        Sa(c, _specchia([(.17 + (x - .17) * .66, .39 + (z - .39) * .66) for x, z in A], s), .012, "drago_2", T((0, .097, 0)) @ Rz(s * 12), cont=False)
    strato(c)
    E(c, 0, .02, .275, .155, .145, .165, "drago")
    decal(c, ("sfera", 0, .02, .275, .155, .145, .165), ellisse(.085, .090, 10), 0, .270, "drago_2", h=.008)
    E(c, 0, -.03, .540, .190, .165, .155, "drago", seg=12, an=9)
    E(c, 0, -.155, .480, .115, .095, .075, "drago", seg=10, an=7)
    H = ("sfera", 0, -.03, .540, .190, .165, .155)
    occhi(c, H, .092, .565, .030)
    HM = ("sfera", 0, -.155, .480, .115, .095, .075)
    for s in (-1, 1):
        decal(c, HM, ellisse(.010, .012, 6), s * .036, .512, "drago_3", h=.008, anelli=(1.0,))
        p, r = liscia([(s * .085, .0, .655), (s * .125, .02, .755), (s * .115, .02, .840)], [.036, .026, .006], 4)
        Tu(c, p, r, "oro", 6)
        E(c, s * .195, .01, .560, .055, .022, .040, "drago_3", R=Ry(s * -30), seg=7, an=5)       # orecchie
        E(c, s * .115, -.215, .222, .040, .038, .034, "drago", seg=7, an=5)                      # zampine sull'orlo
    tratto(c, HM, arco(0, .475, .062, .030, 200, 340, 8), .008, "drago_3")
    guance(c, H, .150, .505, .024)
    Tu(c, [(.030, -.238, .452), (.030, -.244, .428)], .013, "bianco", 4, cont=False)
    for i, (y, z) in enumerate(((-.10, .700), (-.02, .715), (.06, .700))):  # crestina
        c.aggiungi(*cilindro(4, .032, .003, .08), mat("oro_2"), M=T((0, y, z)) @ Rx(-14 * i + 12))
    E(c, .29, -.13, .020, .06, .045, .018, "oro", R=Rx(12) @ Rz(20), seg=5, an=4)
    return c


def fenice():
    c = Costruttore()
    To(c, [(0, .26), (.035, .22), (.055, 0)], 11, "cenere")
    for x, y in ((-.18, -.12), (.17, -.14), (.05, -.20)):
        c.aggiungi(*ico(1, .024), luminoso("brace", .9), M=T((x, y, .035)), contorno=False)
    strato(c, "ali")
    for a, L, col in ((-46, .46, "fenice_3"), (-23, .56, "fenice"), (0, .60, "fenice_2"), (23, .56, "fenice"), (46, .46, "fenice_3")):   # coda a ventaglio
        foglia(c, T((0, .13, .22)) @ Ry(a), L, .17, col, "fenice_3", largo=.70, punta=.08, curva=0)
        E(c, math.sin(rad(a)) * L * .72, .085, .22 + math.cos(rad(a)) * L * .72, .030, .012, .040, "pulcino" if col != "fenice_2" else "fenice_3", R=Ry(a), seg=7, an=5, cont=False)
    for s in (-1, 1):                                                       # ali alzate, a tre penne
        for a, L, col in ((104, .27, "fenice_2"), (80, .33, "fenice"), (56, .35, "fenice_3")):
            foglia(c, T((s * .11, .04, .27)) @ Ry(s * a), L, .13, col, "fenice_3", largo=.6, curva=.05)
    strato(c)
    E(c, 0, .0, .225, .155, .140, .165, "fenice", seg=11, an=8)
    decal(c, ("sfera", 0, 0, .225, .155, .140, .165), ellisse(.095, .100, 11), 0, .215, "fenice_2", h=.008)
    E(c, 0, -.04, .455, .145, .135, .130, "fenice", seg=11, an=8)
    H = ("sfera", 0, -.04, .455, .145, .135, .130)
    occhi(c, H, .062, .465, .027)
    guance(c, H, .100, .420, .022, col="fenice_2")
    _becco(c, 0, -.195, .435, .85, "oro_2")
    for a, L in ((-24, .13), (0, .19), (24, .13)):                          # cresta di fiamma
        c.aggiungi(*tornio([(0, .012), (.25 * L, .036), (.6 * L, .022), (L, 0)], 6), luminoso("fiamma_2" if a == 0 else "fiamma", .7), M=T((0, -.03, .565)) @ Ry(a))
    _zampe(c, .070, -.09, "oro_2", .9)
    return c


PIANTE = {"seme": seme, "germoglio": germoglio, "fiore": fiore, "fiore-secco": secco, "ghianda": ghianda, "alberello": alberello, "quercia": quercia, "quercia-cava": cava,
          "mela": mela, "mela-marcia": marcia, "fungo": fungo}
OGGETTI = {"pietra": pietra, "pietra-muschio": muschio, "ghiaccio": ghiaccio, "pozza": pozza, "stagno": stagno, "candela": candela, "mozzicone": mozzicone, "cenere": cenere,
           "latte": latte, "formaggio": formaggio, "miele": miele, "bozzolo": bozzolo, "bozzolo-d-oro": bozzoloro}
CREATURE = {"uovo": uovo, "uovo-d-oro": uovoro, "pulcino": pulcino, "gallina": gallina, "gallina-sazia": grassa, "bruco": bruco, "bruco-grasso": baco, "falena": falena, "farfalla": farfalla,
            "girino": girino, "rana": rana, "rana-principessa": principe, "ape": ape, "topo": topo, "gufo": gufo, "gran-gufo": gufone, "orsetto": orsetto, "lucciola": lucciola,
            "gnomo": gnomo, "festa-gnomi": festa, "draghetto": drago, "fenice": fenice}
COSE = {**PIANTE, **OGGETTI, **CREATURE}
PIATTE = {"pozza", "stagno", "ghiaccio", "pietra", "pietra-muschio", "cenere", "girino", "formaggio"}


def cosa(nome):
    return COSE[nome]()


AVANTI = {"falena": .15, "farfalla": .15, "candela": .10, "bozzolo": .08, "bozzolo-d-oro": .08, "ape": .10, "lucciola": .10, "bruco": .08, "bruco-grasso": .04, "fiore": .08, "ghianda": .02,
          "gallina-sazia": 0, "gran-gufo": .02, "orsetto": .02, "rana": .02, "rana-principessa": .02, "festa-gnomi": .02}


def posa(nome):
    """Come sta sul piattino: le cose in piedi appena rovesciate all'indietro e un filo in avanti, così sullo schermo
    restano al centro del piattino; quelle piatte dritte, alzate quel tanto che lascia vedere il contorno di sotto."""
    return T((0, 0, .014)) if nome in PIATTE else T((0, -AVANTI.get(nome, .06), 0)) @ Rx(-PENDE)


# ---------------------------------------------------------------------------
# DISCO, PIATTINO, CLESSIDRA, CASSETTO
# ---------------------------------------------------------------------------
def velluto(nome):
    """Il velluto del disco: quasi nero, con la peluria che prende luce di taglio."""
    m = mat(nome)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Sheen Weight"].default_value, b["Sheen Roughness"].default_value = .55, .35
    b["Sheen Tint"].default_value = lineare("salvia")
    return m


def disco(uguali=False):
    """Il disco d'ombra, steso: diametro 1,2. Un cuscinetto di velluto a pieghe chiuso al centro da un bottone, dentro una
    ghiera d'ottone larga 0,05 con dodici tacchette come un orologio (uguali = tutte corte: nel gioco la ghiera
    scatta di una tacca e deve ricadere su sé stessa)."""
    c = Costruttore()
    n, pieghe = 96, 12
    raggi = (.05, .09, .14, .20, .27, .34, .41, .47, .52, .556)
    v, f = [(0, 0, .016)], []
    for r in raggi:
        q = r / .556
        alto = .014 + .060 * math.sin(math.pi * min(1, q ** .75) * .92)
        for i in range(n):
            a = 2 * math.pi * i / n
            solco = abs(math.sin(a * pieghe / 2)) ** .6                     # i solchi stretti delle pieghe
            v.append((r * math.cos(a), r * math.sin(a), alto - .034 * (1 - solco) * math.sin(math.pi * min(1, q * .96))))
    f += [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for j in range(len(raggi) - 1):
        o = 1 + j * n
        f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, velluto("velluto"), contorno=False)
    E(c, 0, 0, .030, .060, .060, .026, velluto("velluto_2"), seg=20, an=8, cont=False)
    c.aggiungi(*anello(ellisse(.066, .066, 28), .008, 5), mat("oro_3"), M=T((0, 0, .030)), contorno=False)
    strato(c, "ghiera")
    v, f = [], []                                                           # la ghiera
    n = 96
    for k, (r, z) in enumerate(((.60, 0), (.60, .040), (.590, .056), (.577, .056), (.574, .050), (.570, .056), (.560, .056), (.550, .040), (.550, .0))):
        for i in range(n):
            v.append((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))
    for j in range(9):
        k = (j + 1) % 9
        f += [[j * n + i, j * n + (i + 1) % n, k * n + (i + 1) % n, k * n + i] for i in range(n)]
    c.aggiungi(v, f, mat("ottone"))
    for i in range(12):
        L = .052 if uguali or i % 3 else .085
        B(c, .552 - L / 2, 0, .062, L, .020, .012, "ottone", .004, cont=False, M=Rz(30 * i))
    return c


def piattino(acceso=False):
    """Piattino di terracotta, diametro 0,8. acceso = come lo mostra il canvas quando è sotto il disco."""
    a, b, d = ("acceso", "acceso_2", "terracotta_2") if acceso else ("terracotta", "terracotta_2", "terracotta_3")
    c = Costruttore()
    To(c, [(0, .27), (.02, .30), (.055, .385), (.080, .400), (.090, .385), (.066, .335), (.052, .315), (.050, 0)], 24, a)
    c.aggiungi(*anello(ellisse(.392, .392, 24), .012, 4), mat(b), M=T((0, 0, .088)), contorno=False)
    c.aggiungi(*anello(ellisse(.22, .22, 20), .008, 4, .6), mat(d), M=T((0, 0, .050)), contorno=False)
    return c


ORLO_PIATTINO = .050       # l'altezza del fondo del piattino: lì si appoggiano le cose


def anelli(n):
    """Gli anelli d'età attorno al piattino, come in un tronco tagliato (nel gioco li disegna il canvas)."""
    c = Costruttore()
    passo = min(.030, .115 / max(1, n - 1))
    s = min(.0085, passo * .30)
    for i in range(n):
        r = .432 + passo * i
        c.aggiungi(*anello(ellisse(r, r, 36), s, 4, .8), mat("ottone"), M=T((0, 0, .006)), contorno=False)
    return c


def clessidra(sabbia=None, colonne=(90, 197, 343)):
    """Clessidra d'ottone alta 1. sabbia da 0 (finita) a 1 (piena); None = vetro vuoto, la sabbia la disegna il canvas."""
    c = Costruttore()
    for z0, su in ((0, 1), (1.0, -1)):
        M = T((0, 0, z0)) @ Sc(1, 1, su)
        v, f = tornio([(0, .27), (.03, .285), (.06, .27), (.075, .20), (.10, .185), (.105, 0)], 16)
        if su < 0:
            f = [list(reversed(x)) for x in f]
        c.aggiungi(v, f, mat("ottone"), M=M)
    for a in colonne:                                                # le colonnine: una dietro e due ai lati, il vetro resta libero
        x, y = .225 * math.cos(rad(a)), .225 * math.sin(rad(a))
        To(c, [(.06, .022), (.30, .016), (.47, .020), (.50, .034), (.53, .020), (.70, .016), (.94, .022)], 7, "ottone", T((x, y, 0)))
    prof = [(.10, .09), (.13, .150), (.22, .172), (.32, .150), (.42, .075), (.485, .026), (.515, .026), (.58, .075), (.68, .150), (.78, .172), (.87, .150), (.90, .09)]
    c.aggiungi(*tornio(prof, 14), trasparente("vetro", .32), contorno=False)
    c.aggiungi(*anello(ellisse(.030, .030, 10), .014, 5), mat("ottone"), M=T((0, 0, .50)), contorno=False)
    for z in (.105, .895):
        c.aggiungi(*anello(ellisse(.125, .125, 14), .022, 5), mat("ottone"), M=T((0, 0, z)), contorno=False)
    if sabbia is not None:
        k = lambda z: next(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if a[0] <= z <= b[0]) * .90
        su = .53 + .33 * sabbia
        To(c, [(.505, 0)] + [(z, k(z)) for z in (.52, .58, .68, .78) if z < su - .02] + [(su, k(su)), (su - .02, 0)], 12, "sabbia", cont=False)
        giu = .115 + .24 * (1 - sabbia)
        To(c, [(.105, k(.105))] + [(z, k(z)) for z in (.13, .22) if z < giu] + [(giu, k(giu)), (giu + .045, 0)], 12, "sabbia", cont=False)
        Tu(c, [(0, 0, giu), (0, 0, .52)], .008, "sabbia", 5, cont=False)
    for z in (.70, .23):                                                    # riflessi del vetro
        Tu(c, [(-.105, -.120, z + .03), (-.115, -.128, z + .13)], .010, "bianco", 5, cont=False)
    return c


def cassetto(n=4, colonna=False, misura=None):
    """Cassetto di noce con n scomparti foderati di carta e il pomello tondo: largo 3,4 in verticale (n in fila),
    a colonna per il telefono in orizzontale. misura = (larghezza, profondità, altezza) se serve un'altra taglia. Origine al centro della base."""
    lx, ly = misura[:2] if misura else (1.05, 4.32) if colonna else (3.4, 1.16)
    h, b = misura[2] if misura else .30, .07
    largo = lx + (.02 if misura else .10)
    c = Costruttore()
    B(c, 0, 0, .03, lx - .04, ly - .04, .06, "noce_3", .01)
    for s in (-1, 1):
        B(c, s * (lx - b) / 2, 0, h / 2 + .01, b, ly - .02, h, "noce_2", .015)
    B(c, 0, (ly - b) / 2, h / 2 + .01, lx - .02, b, h - .01, "noce_2", .015)
    B(c, 0, -(ly - .09) / 2, h / 2 + .02, largo, .09, h + .06, "noce_2", .02)   # il frontale
    a0, a1 = (-(ly / 2) + .09, ly / 2 - b) if colonna else (-(lx / 2) + b, lx / 2 - b)
    d = .05
    p = (a1 - a0 + d) / n
    corto = (lx - 2 * b) if colonna else (ly - b - .09)
    fuori = 0 if colonna else .01
    for i in range(n):
        q = a0 + p * i + (p - d) / 2
        w, k = (corto, p - d) if colonna else (p - d, corto)
        x, y = (0, q) if colonna else (q, fuori)
        lastra(c, arrotondato(w - .015, k - .015, .05, 3), .065, .012, "carta", M=T((x, y, 0)))
        lastra(c, arrotondato(w - .13, k - .13, .04, 3), .078, .003, "piuma", M=T((x, y, 0)))
        if i:
            t = a0 + p * i - d / 2
            B(c, 0 if colonna else t, t if colonna else fuori, h / 2, corto if colonna else d, d if colonna else corto, h - .06, "noce", .012, cont=False)
    M = T((0, -(ly / 2) - .0, h / 2 + (.075 if misura else .04)))
    lastra(c, arrotondato(lx - .10 if not colonna else lx - .16, h - .08, .03, 2), 0, .012, "noce", M=M @ RITTO)
    To(c, [(0, .045), (.05, .035), (.075, .075), (.125, .085), (.165, .055), (.175, 0)], 12, "ottone", M @ Rx(90))
    return c


def cornice_cassetto(larga=4.0, fonda=1.75):
    """Il ripiano di noce in cui scorre il cassetto, con il listello chiaro che lo separa dalla pietra. Origine al centro del bordo dietro."""
    c = Costruttore()
    B(c, 0, -fonda / 2, -.10, larga, fonda, .10, "noce_3", .01, cont=False)
    for i in range(1, 5):
        B(c, 0, -fonda / 5 * i, -.046, larga, .012, .008, "terra", .002, cont=False)
    B(c, 0, -.07, .03, larga, .14, .22, "noce_2", .03)
    B(c, 0, -.07, .145, larga, .06, .03, "ottone", .01, cont=False)
    return c


# ---------------------------------------------------------------------------
# PEZZETTI che spuntano dal bordo, SEGNI
# ---------------------------------------------------------------------------
def pezzetto(nome):
    """Un pezzetto della cosa nuova: cresce dall'origine verso +Z e guarda -Y."""
    c = Costruttore()
    if nome == "piuma":
        foglia(c, Ry(8), .44, .17, "piuma", "gallina_2", piega=.15, curva=-.12, largo=.60)
        Tu(c, [(0, -.004, 0), (.03, -.026, .20), (.058, .0, .41)], .009, "falena", 5, cont=False)
        for z, s in ((.17, -1), (.27, 1), (.33, -1)):                       # intaccature
            Tu(c, [(.02 + .055 * (z / .4), -.030, z), (.02 + .055 * (z / .4) + s * .055, -.034, z + .045)], .006, "falena", 4, cont=False)
    elif nome == "foglia":
        foglia(c, Ry(-10), .38, .20, "foglia", "foglia_3", piega=.25, curva=.08)
        Tu(c, [(0, -.004, 0), (-.030, -.012, .18), (-.060, -.028, .34)], .009, "foglia_2", 5, cont=False)
    elif nome == "petalo":
        foglia(c, Ry(6), .32, .25, "petalo", "petalo_3", piega=.2, curva=-.1, largo=.66, punta=.12)
        foglia(c, Ry(6) @ T((0, -.026, .05)), .17, .09, "petalo_2", piega=.2, curva=-.1, largo=.6, cont=False, spess=.008)
    elif nome == "ala":
        Sa(c, [(-.03, 0), (.03, 0), (.12, .12), (.23, .28), (.20, .39), (.10, .42), (-.01, .33), (-.05, .15)], .024, "ala", T((0, .012, 0)))
        for a, b in (((.02, .06), (.17, .33)), ((.0, .06), (.07, .35)), ((-.02, .06), (.0, .29))):
            Tu(c, [(a[0], -.014, a[1]), (b[0], -.014, b[1])], .009, "piuma", 4, cont=False)
    elif nome == "fumo":
        fumata(c, [(0, 0, .05), (.055, 0, .14), (-.01, 0, .24), (.06, 0, .35)], .10)
    elif nome == "goccia":
        To(c, [(.02, 0), (.045, .075), (.10, .115), (.16, .112), (.23, .065), (.31, .020), (.35, 0)], 10, "acqua", Sc(1, .8, 1))
        Tu(c, [(-.055, -.078, .15), (-.045, -.074, .19)], .014, "bianco", 5, cont=False)
    elif nome == "baffo":
        E(c, 0, .02, .07, .14, .07, .12, "topo", seg=11, an=7)
        for s in (-1, 1):
            E(c, s * .048, -.045, .105, .060, .045, .050, "topo_2", seg=9, an=6)
            for dz, z1 in ((.030, .235), (.010, .145), (-.012, .060)):
                Tu(c, [(s * .075, -.080, .105 + dz), (s * .16, -.080, (.105 + dz + z1) / 2 + .012), (s * .25, -.075, z1)], .008, "contorno", 4, cont=False)
        E(c, 0, -.090, .155, .036, .028, .027, "petalo_3", seg=8, an=6)
        c.appoggia()
    elif nome == "scintilla":
        lastra(c, stella(.18, .052, 4), 0, .024, luminoso("scintilla", .7), cont=True, M=T((0, .012, .19)) @ RITTO)
        lastra(c, stella(.075, .024, 4), 0, .020, luminoso("scintilla", .7), cont=True, M=T((.155, .012, .335)) @ RITTO)
        E(c, 0, -.014, .19, .026, .010, .026, "bianco", seg=8, an=4, cont=False)
    return c


PEZZETTI = ["piuma", "foglia", "petalo", "ala", "fumo", "goccia", "baffo", "scintilla"]
SEGNI = ["tiepido", "dolce", "bagnato"]
COL.update({"alone_tiepido": "#FFE3B0", "alone_dolce": "#FBD3DD", "alone_bagnato": "#CDEBF5", "ambra": "#F2A03A"})


def segno(nome):
    """Il segno che una creatura prende dai vicini: un dischetto pallido con la figurina, ritto verso -Y e centrato nell'origine."""
    c = Costruttore()
    lastra(c, ellisse(.15, .15, 18), 0, .018, luminoso("alone_" + nome, .35), cont=True, M=T((0, .012, 0)) @ RITTO)
    col = {"tiepido": "ambra", "dolce": "petalo", "bagnato": "acqua"}[nome]
    c.aggiungi(*anello(ellisse(.138, .138, 18), .012, 4), mat(col), M=T((0, -.008, 0)) @ RITTO, contorno=False)
    if nome == "tiepido":
        P = [(0, -.095), (.05, -.082), (.074, -.040), (.062, .010), (.030, .040), (.028, .080), (-.012, .108), (-.022, .050), (-.058, .020), (-.074, -.035), (-.050, -.082)]
        Sa(c, P, .026, "ambra", T((0, -.006, 0)), cont=False)
        Sa(c, [(x * .52, -.040 + (z + .040) * .52 - .012) for x, z in P], .008, luminoso("fiamma_2", .8), T((0, -.032, 0)), cont=False)
    elif nome == "dolce":
        Sa(c, cuore(.082, 0, .006, 20), .030, "petalo", T((0, -.006, 0)), cont=False)
        Tu(c, [(-.046, -.040, .030), (-.030, -.040, .048)], .012, "bianco", 5, cont=False)
    else:
        P = [(.072 * math.cos(rad(a)), -.030 + .066 * math.sin(rad(a))) for a in range(-200, 21, 22)] + [(.030, .055), (0, .108), (-.030, .055)]
        Sa(c, P, .030, "acqua_3", T((0, -.006, 0)), cont=False)
        Tu(c, [(-.036, -.040, -.040), (-.028, -.040, -.004)], .012, "bianco", 5, cont=False)
    return c


# ---------------------------------------------------------------------------
# DAVANZALE, FINESTRA, SFONDI
# ---------------------------------------------------------------------------
SPESSORE = .34


def davanzale(largo=False, misura=None, liscio=False):
    """Lastra di pietra chiara con il bordo smussato, 4 x 5 (6 x 4 per l'orizzontale). Qui l'origine è al centro della
    faccia di sopra (z = 0 = piano dei piattini): nel .glb lo spostamento alla base lo fa cataloghi().
    misura = (larghezza, profondità, spessore) se serve un'altra taglia; liscio = poche venature chiare e niente
    chiazze, come lo vuole il gioco."""
    w, d, sp = misura or ((6.0, 4.0, SPESSORE) if largo else (4.0, 5.0, SPESSORE))
    c = Costruttore()
    v, f = blocco(w, d, sp, .07)
    c.aggiungi(v, f, mat("pietra"), M=T((0, 0, -sp / 2)))
    zt = -.0002 * 3
    rnd = random.Random(31 if largo else 17)

    def dentro(p):
        return (max(-w / 2 + .09, min(w / 2 - .09, p[0])), max(-d / 2 + .09, min(d / 2 - .09, p[1])))
    for i in range(0 if liscio else 7 if not largo else 9):                                  # chiazze appena più chiare o più scure
        x, y = rnd.uniform(-w / 2, w / 2), rnd.uniform(-d / 2, d / 2)
        P = [dentro((x + a, y + b)) for a, b in _macchia(rnd.uniform(.5, .9), rnd.uniform(.35, .7), i, 14, .16)]
        lastra(c, P, zt + .0012 * i, .001, "pietra_2" if i % 2 else "venatura_2")
    for i in range(5 if liscio else 6 if not largo else 8):                                  # venature sottili, in diagonale
        x, y = rnd.uniform(-w / 2, w / 2 - .6), -d / 2 + d / (5 if liscio else 6 if not largo else 8) * (i + rnd.uniform(.2, .8))
        a, q, su = rad(rnd.uniform(12, 42)), [], []
        for k in range(rnd.randint(5, 8)):
            q.append((x, y))
            a += rad(rnd.uniform(-26, 26))
            x, y = x + .34 * math.cos(a), y + .34 * math.sin(a)
        n = len(q)
        for j, (px, py) in enumerate(q):
            su.append(.016 * math.sin(math.pi * (j + .3) / n) + .003)
        P = [dentro((px, py + s)) for (px, py), s in zip(q, su)] + [dentro((px, py - s)) for (px, py), s in reversed(list(zip(q, su)))]
        lastra(c, P, .004 + .0016 * i, .001, "venatura_2" if liscio else "venatura")
    return c


TEMPI = ["sole", "pioggia", "nebbia", "gelo"]
_CIELI = {  # alto, basso, foglie, quante
    "sole": ("#CFEFD8", "#F7F3C4", ("#6FAF5B", "#93C976", "#4E8C4A", "#FFF3B0"), 26),
    "pioggia": ("#8FB3BE", "#B5CFCB", ("#5E8F6B", "#4F7F78", "#7FA9A0", "#C5E4EC"), 24),
    "nebbia": ("#E4E8E2", "#C9D2C9", ("#AFC0AE", "#BECABB", "#9DB3A2", "#F1F2EC"), 18),
    "gelo": ("#BFE0EE", "#EAF7FA", ("#8FC0D2", "#D4EEF6", "#7FAFBF", "#FFFFFF"), 24),
}


def sfondo(tempo="sole", larga=3.7, alta=1.7):
    """Quello che si vede fuori: una griglia con i colori ai vertici, così le foglie nascono già fuori fuoco.
    Ritto, davanti verso -Y, origine al centro del lato basso."""
    alto, basso, foglie, quante = _CIELI[tempo]
    A, Bb = Vector(lineare(alto)[:3]), Vector(lineare(basso)[:3])
    rnd = random.Random(TEMPI.index(tempo) + 40)
    macchie = []
    for i in range(quante):
        x, z = rnd.uniform(-.05, 1.05), rnd.choice((rnd.uniform(-.1, .45), rnd.uniform(-.1, .45), rnd.uniform(.7, 1.1)))
        macchie.append((x * larga, z * alta, rnd.uniform(.16, .34) * min(1.0, max(larga, alta) / 3), Vector(lineare(foglie[i % 3])[:3]), .85))
    for i in range(9):                                                      # luccichii tondi
        macchie.append((rnd.uniform(0, 1) * larga, rnd.uniform(.25, .9) * alta, rnd.uniform(.07, .13), Vector(lineare(foglie[3])[:3]), .70))
    if tempo == "sole":
        macchie.append((.80 * larga, .80 * alta, .42, Vector(lineare("#FFF6C8")[:3]), .95))
    nx, nz = max(8, round(larga / .075)), max(8, round(alta / .075))
    c = Costruttore()
    v, tinte = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, z = larga * i / nx, alta * j / nz
            col = Bb.lerp(A, j / nz)
            for mx, mz, r, m, f in macchie:
                q = math.hypot(x - mx, z - mz) / r
                if q < 1.3:                                                 # tondo quasi pieno con il bordo sfumato, come un vero fuori fuoco
                    t = min(1, max(0, (1.3 - q) / .75))
                    col = col.lerp(m, f * t * t * (3 - 2 * t))
            if tempo == "pioggia":                                          # righe di pioggia sfocate
                s = math.sin((x + z * .28) * 34)
                col = col.lerp(Vector(lineare("#DDF0F4")[:3]), max(0, s) ** 3 * .30)
            v.append((x - larga / 2, 0, z)), tinte.append((*col, 1.0))
    f = [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(nz) for i in range(nx)]
    o = c.aggiungi(v, f, sfumato(), contorno=False)
    c.tinte.update({o + i: t for i, t in enumerate(tinte)})
    return c


def finestra(larga=4.0, alta=2.0, nx=4, ny=1, vetri=True):
    """Cornice verde salvia con il vetro a quattro riquadri. Ritta, davanti verso -Y, origine al centro del lato basso.
    In verticale è una striscia larga (4 x 1), in orizzontale una striscia alta: finestra(1.5, 4.4, 1, 4)."""
    c = Costruttore()
    b, m, s = .15, .085, .16
    B(c, 0, 0, b / 2, larga, s + .06, b, "salvia", .025)
    B(c, 0, 0, alta - b / 2, larga, s + .02, b, "salvia", .025)
    for q in (-1, 1):
        B(c, q * (larga - b) / 2, 0, alta / 2, b, s, alta - .04, "salvia", .025)
    W, H = larga - 2 * b, alta - 2 * b
    for i in range(1, nx):
        B(c, -W / 2 + W / nx * i, 0, alta / 2, m, s - .05, H + .06, "salvia", .02)
    for j in range(1, ny):
        B(c, 0, 0, b + H / ny * j, W + .06, s - .05, m, "salvia", .02)
    B(c, 0, -.085, b * .5, larga - .10, .03, b * .35, "salvia_2", .01, cont=False)
    B(c, 0, -.055, alta - b * .5, larga - .10, .03, b * .35, "salvia_2", .01, cont=False)
    if vetri:
        c.aggiungi([(-W / 2, .02, b), (W / 2, .02, b), (W / 2, .02, alta - b), (-W / 2, .02, alta - b)], [[0, 1, 2, 3]], trasparente("vetro", .10), contorno=False)
        pw, ph = W / nx, H / ny
        L = min(pw, ph)
        for i in range(nx):                                                 # riflessi in diagonale
            for j in range(ny):
                x, z = -W / 2 + pw * (i + .5), b + ph * (j + .5)
                for dx, w in ((-.10, .075), (.07, .032)):
                    P = [(x + dx * L - .22 * L, z - .30 * L), (x + dx * L - .22 * L + w * L * 1.6, z - .30 * L), (x + dx * L + .22 * L + w * L * 1.6, z + .30 * L), (x + dx * L + .22 * L, z + .30 * L)]
                    c.aggiungi([(px, .012, pz) for px, pz in P], [[0, 1, 2, 3]], trasparente("bianco", .28, .3), contorno=False)
    if nx > 1:                                                              # maniglia
        B(c, 0, -.075, alta * .46, .055, .05, .22, "ottone", .015)
        Tu(c, [(0, -.10, alta * .50), (.13, -.125, alta * .50)], .026, "ottone", 6)
    return c


def tenda(larga=.95, alta=1.55):
    """Tendina di lino corta, raccolta di lato da un nastro, con il suo bastone. Ritta, origine in basso al centro."""
    c = Costruttore()
    n, m = 9, 16
    P = []
    for i in range(n):
        t = i / (n - 1)                                                     # dall'alto in basso
        k = 1 - .60 * math.exp(-((t - .62) / .20) ** 2)                     # stretta al nastro
        P.append([(-larga / 2 + (j / m) * larga * k, -.055 * math.cos(j * math.pi / 2) * (.5 + .5 * k) - .03, alta - .06 - (alta - .10) * t + .035 * math.sin(j * .9) * t) for j in range(m + 1)])
    foglio(c, P, .022, "lino", "lino_2")
    q = 1 - .60
    zt = alta - .06 - (alta - .10) * .62
    Tu(c, [(-larga / 2 - .02, -.02, zt), (-larga / 2 + larga * q * .5, -.135, zt - .02), (-larga / 2 + larga * q + .03, -.03, zt + .03)], .036, "salvia_3", 6)
    Tu(c, [(-larga / 2 - .08, -.03, alta - .03), (larga / 2 + .10, -.03, alta - .03)], .024, "noce_2", 7)
    E(c, larga / 2 + .11, -.03, alta - .03, .045, .045, .045, "noce_2", seg=8, an=6)
    for i in range(5):
        c.aggiungi(*anello(ellisse(.045, .045, 9), .010, 4), mat("ottone"), M=T((-larga * .44 + larga * .22 * i, -.03, alta - .035)) @ Ry(90), contorno=False)
    return c


# ---------------------------------------------------------------------------
# DAVANZALE DI CASA
# ---------------------------------------------------------------------------
def gerani():
    c = Costruttore()
    To(c, [(0, .20), (.03, .22), (.30, .28), (.31, .31), (.40, .32), (.41, .28), (.37, 0)], 14, "terracotta")
    c.aggiungi(*anello(ellisse(.258, .258, 14), .012, 4), mat("terracotta_2"), M=T((0, 0, .19)), contorno=False)
    To(c, [(.375, .275), (.40, 0)], 12, "terra", cont=False)
    rnd = random.Random(6)
    for i in range(10):                                                     # foglie tonde
        a, r = rad(36 * i + rnd.uniform(-8, 8)), rnd.uniform(.16, .30)
        z = .48 + rnd.uniform(-.04, .12)
        lastra(c, [(x * (1 + .10 * math.cos(6 * k)), y * (1 + .10 * math.cos(6 * k))) for k, (x, y) in enumerate(ellisse(.120, .120, 10))], 0, .018, ("foglia", "quercia", "foglia_2")[i % 3], cont=True,
               M=T((r * math.cos(a), r * math.sin(a), z)) @ Rz(math.degrees(a) + 90) @ Rx(38))
    for x, y, z, r in ((-.16, -.10, .80, .12), (.15, -.06, .86, .125), (.0, .10, .96, .115), (-.02, -.20, .68, .085)):
        Tu(c, [(x * .3, y * .3, .38), (x * .8, y * .8, z - .15), (x, y, z)], .015, "foglia_3", 5)
        a_luce(c, *ico(1, r * .82), "geranio", "geranio", "mela", T((x, y, z)), cont=False)
        for k in range(7):
            a, b = rad(51 * k + 13 * (k % 3)), (0, .5, .8)[k % 3]
            q = math.sqrt(1 - b * b)
            E(c, x + r * .86 * q * math.cos(a), y + r * .86 * q * math.sin(a), z + r * .86 * b, r * .36, r * .36, r * .30, ("geranio", "petalo", "geranio")[k % 3], seg=5, an=4, cont=False)
    return c


def gomitolo():
    c = Costruttore()
    r = .24
    E(c, 0, 0, r, r, r, r, "lana", seg=12, an=8)
    for k, (gx, gy, col) in enumerate(((20, 0, "lana_2"), (-35, 40, "lana_3"), (75, 20, "lana_2"))):
        for d in (-.09, -.03, .03, .09):
            q = math.sqrt(r * r - d * d) + .004
            c.aggiungi(*anello(ellisse(q, q, 14), .017, 3), mat(col), M=T((0, 0, r)) @ Rx(gx) @ Ry(gy) @ T((0, 0, d)), contorno=False)
    p, rr = liscia([(.10, -.20, .03), (.28, -.26, .02), (.40, -.12, .02), (.54, -.20, .02), (.66, -.10, .02)], [.018] * 5, 3)
    Tu(c, p, rr, "lana_2", 4)
    return c


def nido():
    c = Costruttore()
    To(c, [(0, .20), (.04, .28), (.14, .34), (.20, .33), (.19, .26), (.10, .19), (.07, 0)], 14, "paglia_2")
    rnd = random.Random(3)
    for i in range(27):
        a = rad(360 / 27 * i + rnd.uniform(-6, 6))
        z = (.06, .12, .18)[i % 3] + rnd.uniform(-.02, .03)
        r = (.31, .345, .33)[i % 3]
        L, g = rnd.uniform(.10, .17), rnd.uniform(-.45, .45)
        p = Vector((r * math.cos(a), r * math.sin(a), z))
        d = Vector((-math.sin(a) , math.cos(a), g)).normalized() * L
        n = Vector((math.cos(a), math.sin(a), 0)) * -.02
        Tu(c, [p - d + n, p, p + d + n], .014, ("paglia", "paglia_2", "corteccia_2")[i % 3], 4, cont=False)
    foglia(c, T((.02, -.02, .085)) @ Rz(30) @ Rx(-85), .20, .08, "piuma", "gallina_2", largo=.6)
    return c


def davanzale_casa():
    """Il davanzale di casa, vuoto: la stessa lastra con un vaso di gerani, un gomitolo e un nido."""
    c = davanzale()
    c.unisci(gerani(), T((-1.48, 1.95, 0)) @ Sc(1.15, 1.15, 1.15))
    c.unisci(nido(), T((1.42, 1.88, 0)) @ Sc(1.15, 1.15, 1.15))
    c.unisci(gomitolo(), T((1.10, -2.02, 0)))
    return c


def pollice():
    """Il pollice del giocatore: serve alla lezione e alle copertine, non alla partita. Steso, visto dal dorso, con la punta
    verso +Y; l'origine sta sotto il polpastrello."""
    c = Costruttore()
    # largo e corto, piegato all'indietro, con la vita alla nocca e la base che si allarga nel palmo: se no pare un indice
    P = [(-.05, .31, .20), (-.04, .25, .21), (-.02, .11, .23), (0, -.12, .25), (.03, -.46, .27), (.04, -.78, .29), (.03, -1.20, .31), (.0, -1.85, .32), (.02, -3.9, .32)]
    p, r = liscia(P, [.13, .24, .335, .365, .330, .345, .375, .43, .54], 3)
    c.aggiungi(*tubo(p, r, 14, .66), mat("pelle"))
    U = arrotondato(.44, .45, .16, 5)                                       # unghia larga e bombata
    v, f = [], []
    n = len(U)
    for k, (q, z) in enumerate(((1.0, .0), (.96, .035), (.60, .062))):
        for x, y in U:
            v.append((x * q, y * q + .035, .455 + z - 1.15 * (x * q) ** 2 - .55 * max(0, y * q) ** 2))
    v.append((0, .035, .52))
    for k in range(2):
        f += [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for i in range(n)]
    f += [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]
    c.aggiungi(v, f, mat("unghia"), contorno=False)
    for y, w in ((-.46, .16), (-.53, .20), (-.60, .15)):                    # pieghe della nocca
        Tu(c, [(x * w + .015, y - .02 * (1 - x * x), .274 + .72 * math.sqrt(.302 ** 2 - (x * w) ** 2)) for x in (-1, -.5, 0, .5, 1)], .011, "pelle_2", 5, cont=False)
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


def lampada(nome, forza, colore="#FFFFFF", direzione=(0, 0, -1), ang=5):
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
# La vista a tre quarti
# ---------------------------------------------------------------------------
SE, CE = math.sin(rad(ELEV)), math.cos(rad(ELEV))
AL_VETRO = Rx(90 - ELEV)            # un modello steso guarda la camera (il disco d'ombra è tondo sullo schermo)
DI_FRONTE = Rx(-ELEV)               # un modello ritto guarda la camera (pezzetti, segni)
COLONNE = (-1.05, 0.0, 1.05)                    # i dodici posti, in punti dello schermo / 100
FILE = (1.36, .43, -.50, -1.43)


def schermo(sx, sy, su=0.0):
    """Dal punto dello schermo al punto del piano dei piattini, avvicinato alla camera di su (non si sposta nell'immagine)."""
    return Vector((sx, sy / SE - su * CE, su * SE))


def camera_gioco(sc, orto, cx=0.0, cy=0.0):
    p = Vector((cx, cy / SE, 0))
    return camera(sc, p + Vector((0, -CE, SE)) * 40, p, orto=orto)


def luci_mattino():
    """Sole basso e fresco da sinistra, cielo verde chiaro: le ombre cadono in basso a destra."""
    lampada("sole", 2.35, "#FFF6E0", direzione=(.62, -.12, -1.0), ang=7)
    lampada("cielo", .55, "#DDF3E6", direzione=(-.35, .75, -.75), ang=40)


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E9F1EA", .60)
    L = 14.4
    c = Costruttore()
    lastra(c, ret(-20, 20, -24, 24), -.11, .1, materiale("vetrina", "#C9D1C6", rough=1.0))
    oggetto(c.mesh("vetrina"))

    def metti(c, x, y, k=1.0, G=I4, su=0.0):
        return oggetto(pronto(c).mesh("m"), T(schermo(x, y, su)) @ G @ Sc(k, k, k))

    # 1. in alto: davanzali, finestre, sfondi, cassetti
    G = DI_FRONTE
    metti(davanzale(), -6.08, 5.80, .50, su=.35)
    metti(davanzale(True), -3.55, 5.98, .43, su=.35)
    metti(davanzale_casa(), -.98, 5.72, .50, su=.35)
    for i, t in enumerate(TEMPI):
        metti(sfondo(t, 3.7, 1.7), 1.30 + 1.86 * (i % 2), 6.00 - .92 * (i // 2), .46, G, .05)
    metti(sfondo("sole", 3.8, 1.8), 5.70, 5.83, .60, G, .05)
    metti(finestra(), 5.70, 5.77, .60, G, .20)
    metti(tenda(), 5.05, 4.47, .66, G, .15)
    metti(sfondo("nebbia", 1.3, 4.2), 6.45, 3.35, .48, G, .05)
    metti(finestra(1.5, 4.4, 1, 4), 6.45, 3.32, .48, G, .20)
    metti(cornice_cassetto(), -6.08, 4.12, .50, su=.35)
    metti(cassetto(), -3.55, 3.86, .72)
    metti(cassetto(3), -.80, 3.86, .72)
    metti(cassetto(4, True), 1.02, 3.95, .50)
    metti(clessidra(.62), 1.95, 3.42, 1.05, Rx(-PENDE))
    metti(clessidra(), 2.75, 3.42, 1.05, Rx(-PENDE))
    metti(pollice(), 3.80, 4.62, .42, AL_VETRO, 1.15)
    metti(disco(), 5.05, 3.72, .85, AL_VETRO, .80)
    # 2. pezzetti, segni, piattini, cose del davanzale di casa
    y = 2.12
    for i, n in enumerate(PEZZETTI):
        metti(pezzetto(n), -6.75 + .72 * i, y, 1.20, G, .10)
    for i, n in enumerate(SEGNI):
        metti(segno(n), -.98 + .58 * i, y + .27, 1.55, G, .22)
    for i, n in enumerate((None, 1, 5, 10)):
        x = 1.05 + 1.0 * i
        metti(piattino(n == 5), x, y + .22, .85)
        if n:
            metti(anelli(n), x, y + .22, .85)
    metti(gerani(), 4.85, y + .02, .80, Rx(-8))
    metti(gomitolo(), 5.55, y + .08, .72)
    metti(nido(), 6.60, y + .20, .88)
    # 3. le 46 cose, ognuna sul suo piattino
    nomi, k, y = list(COSE), 1.27, .28
    for q in (12, 12, 11, 11):
        for i in range(q):
            n = nomi.pop(0)
            M = T(schermo((i - (q - 1) / 2) * 14.0 / q, y)) @ Sc(k, k, k)
            oggetto(pronto(piattino()).mesh("p"), M)
            oggetto(pronto(cosa(n)).mesh(n), M @ T((0, 0, ORLO_PIATTINO)) @ posa(n) @ Sc(1.08, 1.08, 1.08))
        y -= 2.07
    luci_mattino()
    camera_gioco(sc, L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Mattina di sole. Il pollice copre la candela e la falena: dal bordo del disco escono fumo, un'ala e scintille, sta
    nascendo una lucciola. Attorno, storie già lunghe: più anelli ha il piattino, più incontri ci sono dietro."""
    sc = svuota_scena()
    mondo(sc, "#DDEBE2", .56)

    def metti(c, M, contorno=True, ombra=True):
        ob = oggetto((pronto(c) if contorno else c).mesh("m"), M)
        ob.visible_shadow = ombra
        return ob

    y0 = 2.06 / SE                                                   # bordo dietro del davanzale
    metti(davanzale(), T((0, y0 - 2.5, 0)))
    # la finestra
    F = T((0, y0 + .10, -.04)) @ Rx(-10)
    metti(sfondo("sole", 3.9, 2.3), F @ T((0, .30, .02)), ombra=False)
    metti(finestra(4.0, 2.35), F, ombra=False)
    metti(tenda(.95, 1.75), F @ T((-1.42, -.16, .46)), ombra=False)
    metti(clessidra(.62), T(schermo(1.45, 2.14, 1.2)) @ Rx(-PENDE) @ Sc(.90, .90, .90))
    # il cassetto con quattro cose fra cui scegliere
    yb = y0 - 5.0
    zc = -.30
    metti(cornice_cassetto(4.2, 2.2), T((0, yb - .02, zc)))
    ycas = yb - .73
    metti(cassetto(), T((0, ycas, zc - .04)))
    for x, n in zip((-1.23, -.41, .41, 1.23), ("uovo", "bruco", "ghianda", "ghiaccio")):
        metti(cosa(n), T((x, ycas - .10, zc + .05)) @ posa(n) @ Sc(.98, .98, .98))
    # il davanzale: (colonna, fila, cosa, anelli)
    tavola = [(0, 0, "quercia-cava", 3), (1, 0, "gran-gufo", 7), (2, 0, "fungo", 1),
              (0, 1, "ape", 4), (1, 1, "candela", 1), (2, 1, "falena", 2),
              (0, 2, "fiore", 1), (1, 2, "pulcino", 1), (2, 2, None, 0),
              (0, 3, "stagno", 2), (1, 3, "rana", 5), (2, 3, None, 0)]
    for i, j, n, an in tavola:
        P = T(schermo(COLONNE[i], FILE[j]))
        coperto = j == 1 and i > 0
        metti(piattino(coperto), P)
        if an:
            metti(anelli(an), P, False)
        if n:
            metti(cosa(n), P @ T((0, 0, ORLO_PIATTINO)) @ posa(n) @ Sc(1.12, 1.12, 1.12))
    # il disco sotto il pollice, fra la candela e la falena
    dx, dy = (COLONNE[1] + COLONNE[2]) / 2, FILE[1] + .08
    metti(disco(), T(schermo(dx, dy, 3.0)) @ AL_VETRO @ Sc(.98, .98, .98))
    for n, a, k in (("fumo", -15, .86), ("ala", 13, .95), ("scintilla", 44, .95)):
        x, y = dx + .53 * math.sin(rad(a)), dy + .53 * math.cos(rad(a))
        metti(pezzetto(n), T(schermo(x, y, 2.8)) @ DI_FRONTE @ Ry(a * .8) @ Sc(k, k, k), ombra=False)
    metti(pollice(), T(schermo(dx + .06, dy - .20, 3.3)) @ AL_VETRO @ Rz(37) @ Sc(1.0, 1.0, 1.0))
    luci_mattino()
    camera_gioco(sc, 6.40)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


def render_foglio(nomi):
    """Controllo: poche cose, grandi. Un nome può essere anche pezzetto:piuma, segno:dolce o una funzione (clessidra)."""
    sc = svuota_scena()
    mondo(sc, "#E9F1EA", .60)
    q = math.ceil(math.sqrt(len(nomi)))
    righe = math.ceil(len(nomi) / q)
    c = Costruttore()
    lastra(c, ret(-20, 20, -24, 24), -.1, .1, materiale("vetrina", "#C9D1C6", rough=1.0))
    oggetto(c.mesh("vetrina"))
    for i, n in enumerate(nomi):
        x, y = (i % q - (q - 1) / 2) * 1.08, -(i // q - (righe - 1) / 2) * 1.12 - .22
        P = T(schermo(x, y))
        if n in COSE:
            oggetto(pronto(piattino()).mesh("p"), P)
            m, M = cosa(n), P @ T((0, 0, ORLO_PIATTINO)) @ posa(n)
        elif ":" in n:
            m, M = globals()[n.split(":")[0]](n.split(":")[1]), T(schermo(x, y, .5)) @ DI_FRONTE
        else:
            m, M = globals()[n](), P
        oggetto(pronto(m).mesh(n), M)
        print("%-18s %5d triangoli  alto %.2f" % (n, m.triangoli(), max(p[2] for p in m.v)))
    luci_mattino()
    camera_gioco(sc, max(1.10 * q, 1.14 * righe))
    rendi(sc, os.path.join(USCITA, "foglio.png"), 1400, round(1400 * 1.14 * righe / (1.10 * q)) if righe <= q else 1400)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def cataloghi():
    """Nome del file -> funzione che dà il modello. In tutti l'origine è alla base."""
    out = {n: f for n, f in COSE.items()}
    out.update({"disco": disco, "piattino": piattino, "clessidra": clessidra, "pollice": lambda: pollice().appoggia(),
                "cassetto": cassetto, "cassetto-tre": lambda: cassetto(3), "cassetto-orizzontale": lambda: cassetto(4, True), "cornice-cassetto": lambda: cornice_cassetto().appoggia(),
                "davanzale": lambda: davanzale().appoggia(-SPESSORE), "davanzale-orizzontale": lambda: davanzale(True).appoggia(-SPESSORE), "davanzale-di-casa": lambda: davanzale_casa().appoggia(-SPESSORE),
                "finestra": finestra, "finestra-orizzontale": lambda: finestra(1.5, 4.4, 1, 4), "tenda": tenda, "gerani": gerani, "gomitolo": gomitolo, "nido": nido})
    out.update({"sfondo-" + t: lambda t=t: sfondo(t) for t in TEMPI})
    out.update({"pezzetto-" + n: lambda n=n: pezzetto(n) for n in PEZZETTI})
    out.update({"segno-" + n: lambda n=n: segno(n).appoggia() for n in SEGNI})
    return out


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        pulisci_oggetti()
        c = pronto(f())
        rep[nome] = c.triangoli()
        oggetto(c.mesh(nome, per_glb=True), nome=nome)
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True, export_yup=True,
                                  export_animations=False, export_materials="EXPORT")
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
    CAMPIONI = int(valore("--campioni", 16 if PROVA else 48))
    THREAD = int(valore("--thread", 2 if PROVA else 0))
    USCITA = valore("--uscita", QUI)
    solo = valore("--solo")
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if "--foglio" in a:
        render_foglio(valore("--foglio").split(","))
        return
    if solo in (None, "modelli"):
        render_modelli()
    if solo in (None, "scena"):
        render_scena()
    if solo == "glb" or (solo is None and not PROVA):
        esporta_tutto()


if __name__ == "__main__":
    main()
