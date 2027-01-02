"""
Chi Corre Dietro a Chi - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il pavimento è il piano xy, +Z è l'alto, la camera sta a -Y, ortogonale e alzata di INCLINA = 55 gradi.
1 unità = 100 punti del canvas (360 x 640 = 3,6 x 6,4). Ogni modello guarda verso -Y, cioè verso chi gioca.

LE BESTIE si guardano da un po' più in basso del pavimento (VISTA_BESTIE = 30 gradi), altrimenti si vedrebbero solo
le teste: nella piazza stanno «sdraiate» all'indietro di INCLINA - VISTA_BESTIE gradi (in_piedi() lo fa da sé).
Sono alte da 0,7 a 1,2 e nel gioco rimpiccioliscono di SCALA_BESTIE; arredi, arco e banda si rimpiccioliscono un po' di più
(le scale sono in piazza()); piazza, fontana, case e festone invece sono già nella misura giusta.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    bestia(nome, posa)          nome in BESTIE; posa = passo1 (falcata) | passo2 (raccolto) | broncio | abbraccio
    VERSI                       fronte | fianco | schiena -> gradi da dare a Rz; il fianco guarda a destra, l'altro si specchia
    ABBRACCIO[nome]             quanto sta dietro al punto d'incontro: la coppia è A a x = -d girata a destra e B a x = +d girata
                                a sinistra, qualunque siano le due bestie (vedi coppia())
    PETTO[nome]                 (y, z) del petto, dove il canvas appoggia il cuore con la cifra
    sagoma(nome)                la bestia come ombra che aspetta sotto l'arco
    cuore(misura, stato)        misura = piccolo (1-3) | medio (4-6) | grande (7-9); stato = pieno | trema | spezzato
    CIFRA[misura]               altezza della cifra che ci sta sopra; origine alla punta in basso
    punta(colore)               rosa | oro | grigia; l'origine è la punta, che guarda in su: si gira con Ry
    due_di_picche()  dischetto(fatte)  scia()  lampada(accesa)  festone(accese, larga)
    banda(posa)                 suona | valzer
    arco_ingresso(ombre)        ombre = () oppure due nomi di bestia
    panchina()  lampione(acceso)  tavolino()  carretto()  luna()  luna_riflessa()  fontana()
    selciato(verso, margine)  casa(tipo)  tetti(larga)        verso = verticale | orizzontale
    piazza(verso)               elenco di (Costruttore, matrice) con tutto il fondo fermo; luci_piazza(verso) le sue luci
    render_piazza(verso, file, larga)   l'immagine del fondo, inquadrata come nel gioco
    VELO_ALBA                   colore e opacità del velo dell'alba: lo stende il canvas sull'immagine della notte
Fili, trattini del filo grigio, cifre, sospiri e cuoricini che volano li disegna il canvas.

Stile: facce piatte, palette «Luminarie in blu notte», contorno blu notte (Solidify a normali invertite).
Il rosa acceso #FF5C93 è solo delle cotte, cioè di fili e cuori: guance, orecchie e fiori usano un corallo spento.
"""

import bpy
import bmesh
import math
import os
import random
import sys
import tempfile
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Parametri generali (main() li cambia secondo gli argomenti)
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = QUI
PROVA = False
CAMPIONI = 48
THREAD = 0
INCLINA = 55           # gradi di cui la camera del gioco guarda dall'alto
VISTA_BESTIE = 30      # quelli con cui si vedono le bestie
SCALA_BESTIE = .84     # dalla misura dei modelli a quella della piazza
VELO_ALBA = ("#FFB98F", .30)
rad = math.radians

# Palette «Luminarie in blu notte»
COL = {
    "selciato": "#16203A", "riflesso": "#2B3B63", "pietra": "#6F7C99", "spenta": "#394566", "ambra": "#FFB347", "crema": "#EBDCC3",
    "corallo": "#F2A48E", "oliva": "#7E9B57", "lilla": "#A79BD0", "cotta": "#FF5C93",
    "gufo": "#8C6A4F", "gatto": "#8F98A8", "istrice": "#4D5668", "orso": "#A9693F",
    # derivati
    "contorno": "#0D1428", "inchiostro": "#1A2340", "bianco": "#FFFFFF", "guancia": "#E58E78", "bocca": "#6B2A38", "lingua": "#DE7F72",
    "selciato_2": "#1B2745", "selciato_3": "#222F53", "fuga": "#0B1122", "pietra_2": "#8792AE", "pietra_3": "#566382", "pietra_scura": "#424E6E",
    "oliva_2": "#93AF69", "oliva_scura": "#667F45", "guscio": "#80694A", "guscio_2": "#A68A56", "guscio_bordo": "#D9C48C", "piastrone": "#E6D79E",
    "crema_2": "#D8C5A6", "crema_3": "#F7EEDD", "pesca": "#E3A58F", "corallo_2": "#DF8671", "corallo_3": "#F8C3B0", "becco": "#F3E4CC", "becco_nero": "#2B2F45",
    "lilla_2": "#BFB5E0", "lilla_scuro": "#8377B4", "chiocciola": "#6C6199", "chiocciola_2": "#E2CFA6", "gufo_2": "#73543D", "gufo_3": "#A98462", "piuma": "#E4CFAB",
    "gatto_2": "#737D90", "gatto_3": "#D9DEE6", "istrice_2": "#3C4456", "muso": "#C6B59C", "aculeo": "#EFE6D2", "aculeo_scuro": "#6C7488",
    "orso_2": "#8D5431", "orso_3": "#D6A272", "zampa": "#E0A832", "topo": "#A9A3AE", "topo_2": "#CFC9CF", "topo_rosa": "#E0A79A",
    "ottone": "#D9A441", "ottone_scuro": "#A87729", "legno": "#7A5A48", "legno_2": "#68493B", "legno_3": "#8F6C55", "ferro": "#36415F", "ferro_2": "#4C5978",
    "vetro": "#A9C9D6", "vino": "#8A3A55", "acqua": "#1D5B66", "acqua_2": "#2E7F86", "acqua_3": "#5FB5B2", "luna": "#F6EBC8", "luna_2": "#E3D3A4",
    "muro_1": "#3B4A74", "muro_2": "#475685", "muro_3": "#33426A", "muro_4": "#51608A", "cornice": "#8792B3", "persiana": "#2F5560", "persiana_2": "#5A4A72", "persiana_3": "#3A5A50", "buio": "#141C35",
    "tegola": "#2C3A62", "tegola_2": "#35446E", "tegola_3": "#253256", "tenda": "#4F6A8E", "grigio": "#8A92A6", "grigio_2": "#B3B9C7", "ombra": "#1C2747", "picche": "#232D52",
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
# Blocchi, palette dei materiali, pezzi elementari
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
    if b <= .008:                                                           # pezzi minuti: niente smusso, metà dei triangoli
        return scatola(sx, sy, sz)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(b, sx * 0.45, sy * 0.45, sz * 0.45)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=1, affect="EDGES")
    return da_bm(bm)


FINITURE = {"ottone": (0.32, 0.45), "ottone_scuro": (0.35, 0.45), "ferro": (0.4, 0.3), "ferro_2": (0.4, 0.3), "acqua": (0.08, 0.0), "acqua_2": (0.10, 0.0), "vetro": (0.1, 0.0),
            "selciato": (0.20, 0.0), "selciato_2": (0.17, 0.0), "selciato_3": (0.15, 0.0), "riflesso": (0.13, 0.0), "lilla": (0.5, 0.0), "fuga": (0.5, 0.0)}
OPACHI = ("crema", "crema_2", "crema_3", "corallo", "corallo_2", "corallo_3", "gufo", "gufo_2", "gufo_3", "piuma", "gatto", "gatto_2", "gatto_3", "istrice", "istrice_2", "muso", "orso", "orso_2", "orso_3",
          "topo", "topo_2", "topo_rosa", "guancia", "pesca", "muro_1", "muro_2", "muro_3", "muro_4", "cornice", "tegola", "tegola_2", "tegola_3", "tenda", "buio", "pietra", "pietra_2", "pietra_3", "pietra_scura", "ombra")


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette; il selciato è bagnato, pelo e muri sono opachi."""
    if not isinstance(nome, str):                                           # è già un materiale (luminoso, velato)
        return nome
    r, m = FINITURE.get(nome, (0.85 if nome in OPACHI else 0.45, 0.0))
    nuovo = nome not in _MAT
    m_ = materiale(nome, nome, rough=r, metal=m)
    if nuovo and (nome.startswith("selciato") or nome == "riflesso"):         # velo d'acqua: specchia le luminarie più della pietra asciutta
        m_.node_tree.nodes.get("Principled BSDF").inputs["IOR"].default_value = 2.15
    return m_


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (lampade, finestre, cuori)."""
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
    """Colore trasparente che splende un poco: aloni dei fili e delle lampade."""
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


def I(c, x, y, z, rx, ry, rz, col, R=I4, seg=8, an=6, M=I4):
    """Ellissoide senza contorno: pance, musetti, interni delle orecchie."""
    E(c, x, y, z, rx, ry, rz, col, R=R, seg=seg, an=an, cont=False, M=M)


def pancia(c, H, z, rx, rz, col):
    """Macchia chiara sul petto: segue la superficie del corpo, così l'orlo resta pulito."""
    decal(c, H, ellisse(rx, rz, 14), 0, z, col, .007, anelli=(.35, .68, 1.0))


# ---------------------------------------------------------------------------
# Le otto bestie. Tutte guardano verso -Y, con l'origine a terra in mezzo ai piedi.
# Ogni bestia è fatta di gambe (ferme a terra) e di un «sopra» che si piega tutto insieme secondo la posa.
# ---------------------------------------------------------------------------
BESTIE = ["tartaruga", "lepre", "fenicottero", "lumaca", "gufo", "gatto", "istrice", "orso"]
POSE = ["passo1", "passo2", "broncio", "abbraccio"]
VERSI = {"fronte": 0, "fianco": 90, "schiena": 180}
VOLTA = 34
ALTE = {"tartaruga": .80, "lepre": 1.12, "fenicottero": 1.18, "lumaca": .70, "gufo": .84, "gatto": .86, "istrice": .76, "orso": 1.16}
ABBRACCIO = {"tartaruga": .25, "lepre": .25, "fenicottero": .33, "lumaca": .36, "gufo": .24, "gatto": .24, "istrice": .26, "orso": .34}
PETTO = {"tartaruga": (-.17, .32), "lepre": (-.15, .36), "fenicottero": (-.15, .55), "lumaca": (-.30, .20), "gufo": (-.20, .28), "gatto": (-.15, .30), "istrice": (-.18, .28), "orso": (-.26, .46)}


def piega(posa, anca, seduta=0.0, k=1.0):
    """Matrice del «sopra»: si sporge in avanti correndo, scende a terra e si tira indietro col broncio."""
    if posa == "passo1":
        return T((0, -.01, -.010 * k)) @ attorno((0, 0, anca), Rx(11))
    if posa == "passo2":
        return T((0, 0, .030 * k)) @ attorno((0, 0, anca), Rx(5))
    if posa == "broncio":
        return T((0, .03, -seduta)) @ attorno((0, 0, anca), Rx(-5))
    return T((0, 0, .012)) @ attorno((0, 0, anca), Rx(7))


_VOLTA = [0]            # gradi di cui la testa è voltata verso chi guarda, quando la bestia è di fianco (lo imposta bestia())


def testa(posa, x, y, z, su=0):
    """Matrice della testa: il muso sta un po' alzato perché chi gioca guarda dall'alto; imbronciata si volta dall'altra parte."""
    R = {"passo1": Rx(-15 - su), "passo2": Rx(-9 - su), "broncio": Rz(30) @ Rx(-2 - su), "abbraccio": Rx(-12 - su) @ Ry(9)}[posa]
    return T((x, y, z)) @ Rz(_VOLTA[0]) @ R


def gambe(c, dx, anca, r, col, piede, posa, k=1.0, p=(.06, .085, .042)):
    """Due gambe corte col piede. passo1 = falcata, passo2 = un ginocchio su; il canvas specchia per alternare."""
    def una(s, y, z, inc, gy=None):
        x = s * dx
        if gy is None:
            gy = y * .45
        Tu(c, [(x * .9, y * .10, anca), (x, gy, (anca + z) * .52), (x, y, z + p[2] * .6)], [r * 1.15, r, r * .9], col, 6)
        E(c, x, y - p[1] * .30, z + p[2] * .9, *p, piede, R=Rx(inc), seg=8, an=5)
    if posa == "passo1":
        una(1, -.17 * k, .035 * k, -22)
        una(-1, .19 * k, .075 * k, 48)
    elif posa == "passo2":
        una(1, .02 * k, 0, 0)
        una(-1, -.05 * k, .11 * k, 18, -.10 * k)
    elif posa == "broncio":                                                 # seduta, gambe dritte davanti e piante in vista
        for s in (-1, 1):
            Tu(c, [(s * dx, -.02, r * 1.1), (s * dx * 1.25, -.17 * k, r)], [r * 1.15, r], col, 6)
            E(c, s * dx * 1.3, -.20 * k, p[1] * .80, p[0], p[2], p[1], piede, R=Rx(-14) @ Ry(s * 14), seg=8, an=5)
    else:                                                                   # in punta di piedi, con una gamba all'indietro
        una(1, .0, 0, 0)
        una(-1, .20 * k, .12 * k, 62, .03)


def braccia(c, x, z, L, r, col, posa, fy, mano_=None, y=0.0, cala=0.0):
    """Due braccia dalla spalla (±x, y, z). fy = quanto sporge la pancia: il broncio le incrocia lì davanti.
    cala = di quanto si abbassano le mani nell'abbraccio, per chi è alto."""
    mano_ = mano_ or col

    def uno(P):
        P = [Vector(p) for p in P]
        P, R = liscia(P, [r * 1.15] + [r] * (len(P) - 1), 3)
        Tu(c, P, R, col, 6)
        E(c, *P[-1], r * 1.25, r * 1.25, r * 1.25, mano_, seg=7, an=5)
    if posa == "passo1":
        uno([(x, y, z), (x * 1.45, y - L * .45, z - .05), (x * 1.25, y - L * .95, z + .03)])
        uno([(-x, y, z), (-x * 1.55, y + L * .35, z - .05), (-x * 1.6, y + L * .75, z + .01)])
    elif posa == "passo2":
        uno([(x, y, z), (x * 1.6, y - L * .15, z - .08), (x * 1.45, y - L * .60, z - .05)])
        uno([(-x, y, z), (-x * 1.5, y - L * .40, z - .03), (-x * 1.15, y - L * .85, z + .07)])
    elif posa == "broncio":
        uno([(x, y, z), (x * 1.35, -fy * .75, z - .085), (-x * .35, -fy - .022, z - .045)])
        uno([(-x, y, z), (-x * 1.35, -fy * .75, z - .095), (x * .35, -fy - .055, z - .085)])
    else:
        uno([(x, y, z), (x * 1.55, y - L * .65, z + .01 - cala * .6), (x * .75, y - L * 1.45, z + .07 - cala)])
        uno([(-x, y, z), (-x * 1.45, y - L * .65, z - .05 - cala * .6), (-x * .75, y - L * 1.45, z - .05 - cala)])


def faccia(c, H, M, posa, d, ez, k, bz, bk, pelle, HB=None, guancia_=None, dg=None):
    """Occhi, bocca e guance secondo la posa. HB = superficie del muso, se la bocca sta lì sopra."""
    HB = HB or H
    if posa == "broncio":
        occhi(c, H, 0, ez, d, k, "mezzi", M=M, pelle=pelle, guarda=(.007, -.008))
        for s in (-1, 1):
            tratto(c, H, [(s * (d + .052 * k), ez + .088 * k), (s * (d - .040 * k), ez + .046 * k)], .0125 * k, h=.026, M=M)
        bocca(c, HB, 0, bz - .008, bk * 1.05, "broncio", M=M)
    elif posa == "abbraccio":
        occhi(c, H, 0, ez, d, k * 1.1, "felici", M=M)
        bocca(c, HB, 0, bz, bk * .9, "o", M=M)
    else:
        occhi(c, H, 0, ez, d, k, "aperti", M=M, guarda=(0, .002))
        bocca(c, HB, 0, bz, bk, "aperta" if posa == "passo2" else "sorriso", M=M)
    if guancia_:
        guance(c, H, 0, bz + .012, dg or d * 1.55, k * .95, guancia_, M=M)


def tartaruga(posa):
    c, s = Costruttore(), Costruttore()
    gambe(c, .095, .17, .050, "oliva", "oliva_2", posa, .95, (.062, .080, .042))
    E(s, 0, 0, .300, .160, .125, .185, "oliva", seg=10, an=7)
    HP = ("sfera", 0, 0, .300, .160, .125, .185)
    pancia(s, HP, .280, .112, .135, "piastrone")
    for z in (.235, .315):
        tratto(s, HP, [(-.085, z), (-.03, z - .005), (.03, z - .005), (.085, z)], .006, "guscio_2", h=.009)
    G = T((0, .045, .325)) @ Rx(-96) @ Sc(.96, 1.10, 1)                      # il guscio a spicchi, sulla schiena
    To(s, [(-.040, .195), (-.022, .232), (.018, .236), (.034, .215)], "guscio_bordo", 14, G)
    To(s, [(.020, .212), (.085, .186), (.140, .128), (.168, .060)], lambda j, i: ("guscio", "guscio_2")[(i // 2) % 2], 12, G, sfasa=0)
    To(s, [(.150, .078), (.180, .066), (.192, .030)], "guscio_bordo", 7, G, cont=False)
    Tu(s, [(0, .02, .42), (0, -.045, .55)], [.075, .070], "oliva", 8)
    braccia(s, .125, .37, .20, .036, "oliva", posa, .145, "oliva_2")
    M = testa(posa, 0, -.055, .625)
    E(s, 0, 0, 0, .172, .158, .152, "oliva", seg=12, an=9, M=M)
    H = ("sfera", 0, 0, 0, .172, .158, .152)
    for x, z, r in ((-.055, .125, .026), (.045, .132, .022), (.0, .105, .020)):
        decal(s, H, ellisse(r, r * .8, 7), x, z, "oliva_scura", .003, M=M)
    faccia(s, H, M, posa, .070, .030, 1.06, -.058, 1.0, "oliva_scura", guancia_="guancia")
    c.unisci(s, piega(posa, .16, .115))
    return c


def _orecchio(c, x, z, lungo, largo, R, fuori, dentro, M):
    """Orecchio a foglia che nasce in (x, 0, z) e cresce lungo R·z."""
    Q = M @ T((x, 0, z)) @ R
    E(c, 0, 0, lungo * .46, largo, .026, lungo * .54, fuori, seg=8, an=7, M=Q)
    I(c, 0, -.018, lungo * .46, largo * .58, .014, lungo * .40, dentro, seg=7, an=6, M=Q)


def lepre(posa):
    c, s = Costruttore(), Costruttore()
    gambe(c, .080, .18, .046, "crema", "crema_3", posa, 1.10, (.052, .120, .038))
    E(s, 0, .005, .320, .140, .125, .180, "crema", seg=10, an=7)
    pancia(s, ("sfera", 0, .005, .320, .140, .125, .180), .295, .090, .115, "bianco")
    E(s, 0, .150, .250, .062, .058, .062, "crema_3", seg=8, an=6)
    braccia(s, .110, .400, .22, .033, "crema", posa, .135, "crema_3")
    M = testa(posa, 0, -.040, .620)
    R = {"passo1": (Rx(-46) @ Ry(-7), Rx(-38) @ Ry(9)), "passo2": (Rx(-4) @ Ry(-13), Rx(-10) @ Ry(14)),
         "broncio": (Rx(-12) @ Ry(-62), Rx(-12) @ Ry(58)), "abbraccio": (Rx(-28) @ Ry(-12), Rx(-20) @ Ry(13))}[posa]
    for q, x in zip(R, (-.060, .060)):
        _orecchio(s, x, .115, .40, .056, q, "crema", "pesca", M)
    E(s, 0, 0, 0, .168, .155, .150, "crema", seg=12, an=9, M=M)
    H, HB = ("sfera", 0, 0, 0, .168, .155, .150), ("sfera", 0, -.105, -.050, .070, .060, .048)
    I(s, 0, -.105, -.050, .070, .060, .048, "crema_3", seg=9, an=6, M=M)
    I(s, 0, -.160, -.022, .020, .014, .014, "guancia", seg=7, an=5, M=M)
    faccia(s, H, M, posa, .068, .036, 1.06, -.066, .72, "crema_2", HB, "guancia", .118)
    c.unisci(s, piega(posa, .17, .125))
    return c


def fenicottero(posa):
    c, s = Costruttore(), Costruttore()
    # gambe sottili col ginocchio all'indietro
    def stelo(x, P, inc=0, z=0):
        Tu(c, [(x, *p) for p in P], [.020, .017, .024, .017, .016][:len(P)], "corallo_2", 5)
        E(c, x, P[-1][0] - .035, P[-1][1] + .006, .050, .062, .018, "corallo_2", R=Rx(inc), seg=7, an=4)
    if posa == "passo1":
        stelo(.055, [(-.02, .47), (-.05, .36), (-.10, .25), (-.19, .14), (-.25, .05)], -22)
        stelo(-.055, [(.02, .47), (.10, .37), (.19, .29), (.24, .19), (.28, .08)], 55)
    elif posa == "passo2":
        stelo(.055, [(0, .50), (.01, .38), (.03, .26), (.01, .13), (.0, .02)])
        stelo(-.055, [(0, .50), (-.10, .40), (-.15, .31), (-.06, .24), (.02, .20)], 30)
    elif posa == "broncio":
        for q in (-1, 1):
            Tu(c, [(q * .05, -.05, .10), (q * .11, -.20, .17), (q * .13, -.37, .04)], [.020, .022, .017], "corallo_2", 5)
            E(c, q * .135, -.385, .055, .046, .016, .058, "corallo_2", R=Rx(-12) @ Ry(q * 14), seg=7, an=4)
    else:
        stelo(.055, [(0, .48), (.01, .37), (.03, .25), (.01, .13), (.0, .02)])
        stelo(-.055, [(.02, .48), (.0, .38), (.0, .27), (.13, .27), (.24, .28)], 70)
    E(s, 0, .045, .570, .150, .205, .135, "corallo", R=Rx(-12), seg=11, an=8)
    for g, x in ((-22, -.05), (0, 0), (22, .05)):                            # coda a ciuffo
        E(s, x, .255, .625, .040, .100, .030, "corallo_3" if g == 0 else "corallo_2", R=Rz(-g) @ Rx(28), seg=7, an=5)
    for q in (-1, 1):                                                       # ali
        if posa == "abbraccio":
            E(s, q * .130, -.175, .590, .030, .175, .075, "corallo_2", R=Rz(q * 20) @ Rx(-10), seg=8, an=6)
            I(s, q * .112, -.305, .610, .020, .060, .040, "becco_nero", R=Rz(q * 20) @ Rx(-10), M=I4)
        elif posa == "broncio":
            E(s, q * .085, -.110, .575, .110, .032, .070, "corallo_2", R=Rz(q * 24) @ Ry(q * 20), seg=8, an=6)
        else:
            a = {"passo1": 34, "passo2": 8}[posa]
            E(s, q * (.150 + a * .0012), .060, .585 + a * .0006, .032, .155, .085, "corallo_2", R=Ry(-q * a) @ Rx(-16), seg=8, an=6)
            E(s, q * (.160 + a * .0016), .160, .600 + a * .001, .026, .085, .050, "corallo_3", R=Ry(-q * a) @ Rx(-16), seg=7, an=5)
    hy = {"passo1": -.225, "passo2": -.165, "broncio": -.10, "abbraccio": -.225}[posa]
    collo = [(0, -.090, .600), (0, -.190, .690), (0, -.170, .800), (0, hy + .065, .890), (0, hy + .02, .985)]
    stoffa(s, collo, [.078, .056, .048, .046, .050], ["corallo"], 1, 8, 3)
    M = testa(posa, 0, hy, 1.030, -4)
    E(s, 0, 0, 0, .122, .120, .110, "corallo", seg=12, an=8, M=M)
    Tu(s, [(0, .00, .09), (0, .04, .15), (0, .10, .17)], [.030, .024, .006], "corallo_3", 5, M=M)
    Tu(s, [(0, -.085, -.030), (0, -.155, -.035), (0, -.200, -.065)], [.052, .044, .036], "becco", 7, M=M)
    Tu(s, [(0, -.190, -.055), (0, -.222, -.095), (0, -.222, -.135)], [.037, .032, .010], "becco_nero", 7, M=M)
    H = ("sfera", 0, 0, 0, .122, .120, .110)
    d, k = .066, .86
    if posa == "broncio":
        occhi(s, H, 0, .030, d, k, "mezzi", M=M, pelle="corallo_2", guarda=(.007, -.008))
        for q in (-1, 1):
            tratto(s, H, [(q * .104, .088), (q * .034, .060)], .0115, h=.022, M=M)
    else:
        occhi(s, H, 0, .030, d, k * (1.15 if posa == "abbraccio" else 1), "felici" if posa == "abbraccio" else "aperti", M=M)
    guance(s, H, 0, -.020, .096, .75, "guancia", M=M)
    c.unisci(s, piega(posa, .48, .440))
    return c


def _spirale(c, s, x, y, z, rx, r, col, M=I4, giri=2.1):
    """Ricciolo sul fianco s (±1) della chiocciola."""
    P = []
    for i in range(17):
        t = i / 16
        q = r * .80 * (1 - t) ** .9 + .010
        a = rad(200 + 360 * giri * t)
        P.append((x + s * (rx * math.sqrt(max(0, 1 - (q / r) ** 2)) + .004), y + q * math.cos(a), z + q * math.sin(a)))
    Tu(c, P, [.017 - .006 * i / 16 for i in range(17)], col, 4, False, M=M)


def lumaca(posa):
    c = Costruttore()
    L = {"passo1": 1.16, "passo2": .84, "broncio": .84, "abbraccio": 1.0}[posa]   # lunga e distesa, poi corta e raccolta
    h = {"passo1": -.030, "passo2": .035, "broncio": -.045, "abbraccio": .02}[posa]
    P = [(0, .40 * L, .020), (0, .24 * L, .050), (0, .02, .075), (0, -.14 * L, .100), (0, -.215 * L, .210 + h), (0, -.205 * L, .330 + h)]
    stoffa(c, P, [.018, .080, .125, .125, .105, .090], ["lilla"], 1, 9, 3)
    c.v = [(x, y, max(z, .004)) for x, y, z in c.v]                          # la suola è piatta
    for s in (-1, 1):                                                       # orlo della suola
        Tu(c, [(s * .020, .38 * L, .016), (s * .095, .22 * L, .018), (s * .138, .0, .020), (s * .115, -.15 * L, .020), (s * .045, -.24 * L, .022)], [.012, .024, .028, .024, .014], "lilla_2", 5)
    zc = .295 if posa != "passo1" else .280
    R = T((0, .115 * L, zc)) @ Rx({"passo1": 8, "passo2": -6, "broncio": 14, "abbraccio": 0}[posa])
    E(c, 0, 0, 0, .150, .215, .215, "chiocciola", seg=12, an=9, M=R)
    for s in (-1, 1):
        _spirale(c, s, 0, 0, 0, .150, .215, "chiocciola_2", M=R)
    # il bordo della chiocciola, che si vede da dietro: una fascia chiara lungo il dorso
    Tu(c, [(0, .219 * math.cos(rad(a)), .219 * math.sin(rad(a))) for a in range(-10, 171, 20)], .016, "chiocciola_2", 5, False, M=R)
    M = testa(posa, 0, -.225 * L, .400 + h)
    E(c, 0, 0, 0, .138, .128, .120, "lilla", seg=12, an=8, M=M)
    H = ("sfera", 0, 0, 0, .138, .128, .120)
    guance(c, H, 0, -.018, .098, 1.0, "guancia", M=M)
    bocca(c, H, 0, -.030, 1.0, {"passo1": "sorriso", "passo2": "aperta", "broncio": "broncio", "abbraccio": "o"}[posa], M=M)
    for s in (-1, 1):                                                       # gli occhi stanno in cima alle antenne
        if posa == "abbraccio":                                             # le antenne si piegano a cuore
            A = [(s * .050, 0, .09), (s * .105, 0, .17), (s * .098, -.01, .235)]
        elif posa == "broncio":
            A = [(s * .055, 0, .08), (s * .100, -.02, .13), (s * .125, -.05, .145)]
        else:
            q = .05 if posa == "passo1" else -.01
            A = [(s * .050, 0, .09), (s * .070, q * .5, .16), (s * .080, q, .215)]
        Tu(c, A, [.030, .024, .024], "lilla", 6, M=M)
        x, y, z = A[-1]
        E(c, x, y, z + .020, .062, .058, .060, "lilla_2", seg=9, an=7, M=M)
        HO = ("sfera", x, y, z + .020, .062, .058, .060)
        if posa == "abbraccio":
            tratto(c, HO, arco(x, z + .005, .036, .034, 15, 165, 6), .0105, h=.006, M=M)
        else:
            decal(c, HO, ellisse(.044, .046, 11), x, z + .022, "bianco", .004, M=M)
            decal(c, HO, ellisse(.024, .029, 9), x + (.008 if posa == "broncio" else 0), z + (.010 if posa == "broncio" else .022), "inchiostro", .009, M=M)
            decal(c, HO, ellisse(.009, .010, 6), x + .010, z + .034, "bianco", .014, M=M)
            if posa == "broncio":
                decal(c, HO, [(-.050, 0), (.050, 0), (.042, .034), (.018, .052), (-.018, .052), (-.042, .034)], x, z + .024, "lilla_scuro", .016, M=M)
                tratto(c, HO, [(x + s * .050, z + .046), (x - s * .046, z + .012)], .010, h=.022, M=M)
    if posa == "abbraccio":                                                 # due manine corte, solo per abbracciare
        for s in (-1, 1):
            Tu(c, [(s * .09, -.22, .245), (s * .135, -.32, .250), (s * .085, -.44, .275)], [.036, .034, .030], "lilla", 6)
    return c


def gufo(posa):
    c, s = Costruttore(), Costruttore()
    alto = {"passo1": .110, "passo2": .090, "broncio": 0, "abbraccio": .040}[posa]     # vola basso: i piedi non toccano
    for q in (-1, 1):
        y = {"passo1": .10, "passo2": .03, "broncio": -.085, "abbraccio": 0}[posa]
        z = {"passo1": .03, "passo2": .01, "broncio": .02, "abbraccio": -.03}[posa]
        for g in (-1, 0, 1):
            E(s, q * .080 + g * .026, y - .026, z + .018, .015, .038, .016, "zampa", R=Rz(g * 14) @ Rx(38 if posa == "passo1" else 0), seg=6, an=4)
    E(s, 0, 0, .330, .205, .175, .305, "gufo", seg=12, an=10)
    HP = ("sfera", 0, 0, .330, .205, .175, .305)
    pancia(s, HP, .215, .125, .135, "piuma")
    for z, n in ((.265, 3), (.205, 4), (.145, 3)):                           # piumette sul petto
        for i in range(n):
            x = (i - (n - 1) / 2) * .060
            tratto(s, HP, [(x - .018, z + .014), (x, z), (x + .018, z + .014)], .0065, "gufo_3", h=.010)
    E(s, 0, .165, .110, .080, .075, .040, "gufo_2", R=Rx(24), seg=8, an=5)   # coda
    for q in (-1, 1):                                                       # ciuffi
        E(s, q * .125, -.030, .640, .036, .036, .085, "gufo_2", R=Ry(q * 30), seg=6, an=5)
    for q in (-1, 1):                                                       # ali
        if posa == "passo1":
            W = T((q * .175, .02, .400)) @ Ry(-q * 62) @ Rx(-12)
        elif posa == "passo2":
            W = T((q * .185, .02, .430)) @ Ry(-q * 128) @ Rx(-10)
        elif posa == "broncio":
            W = T((q * .175, -.040, .390)) @ Ry(q * 34) @ Rx(-46)
        else:
            W = T((q * .170, -.040, .390)) @ Ry(-q * 4) @ Rx(-72)
        if posa == "broncio":
            E(s, 0, 0, -.120, .042, .070, .155, "gufo_2", seg=8, an=6, M=W)
        elif posa == "abbraccio":
            E(s, 0, 0, -.150, .034, .082, .190, "gufo_2", seg=8, an=6, M=W)
        else:                                                               # aperta: larga, con tre penne in fondo
            E(s, 0, 0, -.140, .034, .100, .170, "gufo_2", seg=8, an=6, M=W)
            for g in (-1, 0, 1):
                E(s, 0, g * .062, -.265 + abs(g) * .030, .022, .036, .085, "gufo_3" if g == 0 else "gufo", R=Rx(g * 16), seg=6, an=5, M=W)
    V = attorno((0, 0, .45), Rz(_VOLTA[0]))
    M = V @ {"broncio": attorno((0, 0, .45), Rz(20)), "abbraccio": attorno((0, 0, .45), Ry(7) @ Rx(-4))}.get(posa, attorno((0, 0, .45), Rx(-7)))
    H = ("sfera", 0, 0, .330, .205, .175, .305)
    HO = ("sfera", 0, 0, .470, .212, .190, .175)
    E(s, 0, 0, .470, .210, .180, .172, "gufo", seg=12, an=8, M=M)
    for q in (-1, 1):                                                       # dischi chiari attorno agli occhi
        decal(s, HO, ellisse(.090, .092, 14), q * .082, .492, "piuma", .002, M=M)
    Tu(s, [(0, -.180, .462), (0, -.222, .440), (0, -.222, .405)], [.030, .024, .006], "zampa", 6, M=M)
    if posa == "broncio":
        occhi(s, HO, 0, .495, .082, 1.20, "mezzi", M=M, pelle="gufo_2", guarda=(.007, -.008))
        for q in (-1, 1):
            tratto(s, HO, [(q * .160, .602), (q * .030, .545)], .017, h=.030, M=M)
    else:
        occhi(s, HO, 0, .495, .082, 1.28, "felici" if posa == "abbraccio" else "aperti", M=M)
    guance(s, HO, 0, .415, .135, 1.0, "guancia", M=M)
    s.trasforma(T((0, 0, alto)) if posa != "abbraccio" else T((0, 0, .035)))
    c.unisci(s, piega(posa, .25, 0))
    return c


def gatto(posa):
    c, s = Costruttore(), Costruttore()
    gambe(c, .078, .17, .042, "gatto", "gatto_3", posa, 1.05, (.052, .074, .040))
    E(s, 0, .005, .300, .130, .118, .170, "gatto", seg=10, an=7)
    pancia(s, ("sfera", 0, .005, .300, .130, .118, .170), .275, .076, .105, "gatto_3")
    for z in (.27, .36):
        for q in (-1, 1):                                                   # righe sui fianchi
            tratto(s, ("sfera", 0, .005, .300, .130, .118, .170), [(q * .095, z + .01), (q * .128, z - .005)], .012, "gatto_2", h=.002)
    coda = {"passo1": [(0, .10, .22), (0, .25, .26), (.02, .33, .40), (.06, .30, .54), (.10, .34, .62)],
            "passo2": [(0, .10, .22), (.02, .22, .24), (.05, .27, .38), (.02, .25, .54), (-.05, .28, .62)],
            "broncio": [(0, .10, .20), (.16, .16, .175), (.25, .02, .17), (.22, -.14, .17), (.13, -.20, .18)],
            "abbraccio": [(0, .10, .22), (0, .23, .24), (-.05, .30, .38), (.03, .28, .52), (-.02, .29, .66)]}[posa]
    stoffa(s, coda, [.034, .034, .034, .034, .030], ["gatto", "gatto", "gatto_2"], 1, 6, 3)
    braccia(s, .105, .385, .20, .031, "gatto", posa, .130, "gatto_3")
    M = testa(posa, 0, -.035, .595)
    for q in (-1, 1):                                                       # orecchie a punta
        g = {"broncio": 52, "passo1": 26}.get(posa, 20)
        O = M @ T((q * .105, .01, .095)) @ Ry(q * g) @ Sc(1, .55, 1)
        To(s, [(-.02, .074), (.03, .062), (.135, .004)], "gatto", 6, O)
        To(s, [(.0, .050), (.03, .044), (.105, .003)], "pesca", 6, O @ T((0, -.034, 0)), cont=False)
    E(s, 0, 0, 0, .188, .160, .148, "gatto", seg=12, an=9, M=M)
    H, HB = ("sfera", 0, 0, 0, .188, .160, .148), ("sfera", 0, -.110, -.052, .076, .062, .048)
    I(s, 0, -.110, -.052, .076, .062, .048, "gatto_3", seg=10, an=6, M=M)
    I(s, 0, -.168, -.024, .021, .014, .014, "guancia", seg=7, an=5, M=M)
    for x in (-.045, 0, .045):
        tratto(s, H, [(x, .140), (x * .85, .100 - abs(x) * .2)], .013, "gatto_2", h=.003, M=M)
    for q in (-1, 1):
        for a in (-.012, .016):
            Tu(s, [(q * .110, -.120, -.045 + a), (q * .225, -.110, -.045 + a * 2.6)], .0055, "crema_3", 4, False, M=M)
    faccia(s, H, M, posa, .078, .032, 1.08, -.066, .74, "gatto_2", HB, "guancia", .138)
    c.unisci(s, piega(posa, .16, .125))
    return c


def istrice(posa):
    c, s = Costruttore(), Costruttore()
    gambe(c, .080, .15, .044, "istrice", "muso", posa, .95, (.054, .076, .040))
    E(s, 0, .020, .300, .165, .145, .185, "istrice", seg=10, an=8)
    pancia(s, ("sfera", 0, .020, .300, .165, .145, .185), .265, .100, .118, "muso")
    braccia(s, .125, .350, .19, .032, "istrice", posa, .145, "muso")
    M = testa(posa, 0, -.055, .545, 2)
    E(s, 0, .010, .010, .172, .155, .150, "istrice", seg=12, an=9, M=M)
    I(s, 0, -.035, -.015, .148, .130, .122, "muso", seg=11, an=8, M=M)
    Tu(s, [(0, -.110, -.035), (0, -.195, -.030), (0, -.238, -.015)], [.070, .042, .022], "muso", 8, M=M)
    E(s, 0, -.248, -.008, .029, .025, .025, "inchiostro", seg=7, an=5, M=M)
    for q in (-1, 1):
        E(s, q * .148, -.030, .070, .042, .022, .044, "muso", seg=8, an=5, M=M)
    H, HB = ("sfera", 0, -.035, -.015, .148, .130, .122), ("sfera", 0, -.120, -.050, .090, .080, .055)
    faccia(s, H, M, posa, .066, .024, 1.0, -.075, .60, "istrice_2", HB, "guancia", .112)
    # aculei a raggiera su schiena e testa: base scura, punta chiara
    rnd = random.Random(4)
    su = {"passo1": 1.0, "passo2": 1.06, "broncio": 1.25, "abbraccio": .72}[posa]   # imbronciato li rizza, innamorato li abbassa
    centro = Vector((0, .005, .400))
    for riga, (el, n, apre) in enumerate(((82, 3, 180), (58, 7, 118), (34, 9, 112), (10, 9, 104), (-16, 8, 96), (-40, 5, 80))):
        for i in range(n):
            az = (-apre + 2 * apre * (i + .5) / n) + rnd.uniform(-5, 5)
            e = el + rnd.uniform(-5, 5)
            d = Vector((math.cos(rad(e)) * math.sin(rad(az)), math.cos(rad(e)) * math.cos(rad(az)), math.sin(rad(e))))
            p = centro + Vector((d.x * .135, d.y * .120, d.z * .250))
            L = (.215 + rnd.uniform(-.02, .02)) * su
            verso = (d + Vector((0, .28, .10))).normalized()
            Q = T(p) @ verso.to_track_quat("Z", "X").to_matrix().to_4x4()
            To(s, [(0, .024), (L * .50, .021), (L, .001)], lambda j, i: "aculeo_scuro" if j == 0 else "aculeo", 4, Q, cont=False)
    c.unisci(s, piega(posa, .15, .105))
    return c


def orso(posa):
    c, s = Costruttore(), Costruttore()
    gambe(c, .125, .22, .078, "orso", "orso_2", posa, 1.35, (.088, .112, .056))
    E(s, 0, .010, .430, .245, .205, .275, "orso", seg=12, an=9)
    pancia(s, ("sfera", 0, .010, .430, .245, .205, .275), .395, .145, .175, "orso_3")
    E(s, 0, .215, .300, .058, .050, .055, "orso_2", seg=8, an=5)
    braccia(s, .200, .570, .29, .058, "orso", posa, .225, "orso_2", cala=.17)
    M = testa(posa, 0, -.045, .880)
    for q in (-1, 1):
        E(s, q * .165, .010, .150, .078, .045, .078, "orso", seg=9, an=6, M=M)
        I(s, q * .165, -.032, .150, .048, .018, .048, "orso_3", seg=8, an=5, M=M)
    E(s, 0, 0, 0, .235, .205, .195, "orso", seg=12, an=9, M=M)
    H, HB = ("sfera", 0, 0, 0, .235, .205, .195), ("sfera", 0, -.160, -.060, .104, .088, .074)
    E(s, 0, -.160, -.060, .104, .088, .074, "orso_3", seg=10, an=7, M=M)
    I(s, 0, -.240, -.018, .036, .024, .024, "inchiostro", seg=8, an=5, M=M)
    faccia(s, H, M, posa, .100, .050, 1.20, -.085, .95, "orso_2", HB, "guancia", .172)
    c.unisci(s, piega(posa, .21, .145))
    return c


def bestia(nome, posa="passo1", volta=0):
    """Una delle otto bestie, che guarda verso -Y. posa in POSE; volta = gradi di cui gira solo la testa."""
    _VOLTA[0] = volta
    c = globals()[nome](posa)
    _VOLTA[0] = 0
    return c


def giro(nome, verso="fronte", posa="passo1"):
    """La bestia già girata nel verso chiesto; di fianco volta un po' il muso verso chi guarda, così si vedono gli occhi."""
    return bestia(nome, posa, -VOLTA if verso == "fianco" else 0).trasforma(Rz(VERSI[verso]))


def in_piedi(x, y, k=SCALA_BESTIE, gira=0, z=0.0):
    """Matrice per mettere una bestia (o un arredo) nella piazza, inclinata verso chi guarda."""
    return T((x, y, z)) @ Rx(VISTA_BESTIE - INCLINA) @ Sc(k, k, k) @ Rz(gira)


def coppia(a, b):
    """Due bestie qualunque che si abbracciano: a viene da sinistra, b da destra, l'origine è il punto d'incontro."""
    c = Costruttore()
    c.unisci(bestia(a, "abbraccio", -VOLTA), T((-ABBRACCIO[a], .012, 0)) @ Rz(90))
    c.unisci(bestia(b, "abbraccio", VOLTA), T((ABBRACCIO[b], -.012, 0)) @ Rz(-90))
    return c


def sagoma(nome):
    """La bestia che aspetta sotto l'arco: tutta ombra, con gli occhi che brillano."""
    c = bestia(nome, "passo2")
    via = {"guancia", "bocca", "lingua", "pesca", "crema_2", "crema_3", "chiocciola_2"}   # nell'ombra non si vedono
    tieni = [i for i, m in enumerate(c.m) if c.mats[m].name not in via]
    c.f, c.m = [c.f[i] for i in tieni], [c.m[i] for i in tieni]
    chiari = {"bianco", "inchiostro"}
    nuovi = []
    for m in c.mats:
        nuovi.append(luminoso("ambra", 1.0) if m.name == "bianco" else mat("fuga") if m.name in chiari else mat("ombra"))
    c.mats = nuovi
    c.bordo = [False] * len(c.f)                                               # nero su nero il contorno non si vedrebbe
    return c


# ---------------------------------------------------------------------------
# Cuori, fili e luminarie. Stanno in piedi, di fronte a -Y.
# ---------------------------------------------------------------------------
CUORI = {"piccolo": .25, "medio": .34, "grande": .45}                        # larghezza
CIFRA = {k: v * .56 for k, v in CUORI.items()}


def contorno_cuore(w, n=36):
    """Contorno di un cuore largo w con la punta in (0, 0), in senso antiorario a partire dalla punta."""
    out = []
    for i in range(n):
        t = math.pi + 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((-x * w / 32, (y + 17) * w / 32))
    return out


def gonfio(c, poli, spess, col, y=0.0, M=I4, cont=True, centro=None, anelli=((1, 0), (.93, .55), (.78, .88), (.50, 1.0))):
    """Cuscinetto: il contorno (x, z) visto di fronte, gonfiato davanti e dietro. Il centro resta quasi piano: ci sta la cifra."""
    cx, cz = centro or (sum(p[0] for p in poli) / len(poli), sum(p[1] for p in poli) / len(poli))
    n = len(poli)
    v, f = [], []
    for verso in (-1, 1):
        for k, h in anelli[(0 if verso < 0 else 1):]:
            v += [(cx + (p[0] - cx) * k, y + verso * h * spess / 2, cz + (p[1] - cz) * k) for p in poli]
    m = len(anelli)
    a, b = len(v), len(v) + 1
    v += [(cx, y - spess / 2, cz), (cx, y + spess / 2, cz)]
    idx_d = [[r * n + i for i in range(n)] for r in range(m)]                 # davanti
    idx_r = [idx_d[0]] + [[(m + r) * n + i for i in range(n)] for r in range(m - 1)]
    for r in range(m - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append([idx_d[r][i], idx_d[r][j], idx_d[r + 1][j], idx_d[r + 1][i]])
            f.append([idx_r[r][j], idx_r[r][i], idx_r[r + 1][i], idx_r[r + 1][j]])
    for i in range(n):
        j = (i + 1) % n
        f.append([idx_d[-1][i], idx_d[-1][j], a])
        f.append([idx_r[-1][j], idx_r[-1][i], b])
    c.aggiungi(v, f, mat(col), M=M, contorno=cont)


def cuore(misura="medio", stato="pieno"):
    """Il cuore che si porta sul petto. trema = quello da 9, con l'orlo chiaro e le scintille; spezzato = grigio, in due pezzi."""
    c = Costruttore()
    w = CUORI[misura]
    P = contorno_cuore(w, 32)
    C0 = (0, w * .56)
    if stato == "spezzato":
        zig = [(0, w * .78), (-.085 * w, w * .62), (.070 * w, w * .50), (-.070 * w, w * .34), (.045 * w, w * .20), (0, 0)]
        destra = [p for p in P if p[0] > w * .012]
        sinistra = [p for p in P if p[0] < -w * .012]
        for lato, pezzo, gr, dx in ((1, destra, 9, .050), (-1, sinistra, -9, -.050)):
            # dalla punta in su lungo il bordo, e poi giù lungo la crepa
            bordo = sorted(pezzo, key=lambda p: math.atan2((p[1] - w * .5), lato * p[0]))
            poli = [(0, 0)] + bordo + [(0, w * .78)] + zig[1:-1]
            if lato < 0:
                poli = list(reversed(poli))
            Q = T((dx * w * 1.6, 0, 0)) @ Ry(gr)
            pannello(c, poli, w * .14, w * .28, "grigio", M=Q)
            picc = [(lato * w * .24 + (p[0] - lato * w * .24) * .72, w * .60 + (p[1] - w * .60) * .66) for p in poli]
            pannello(c, picc, -w * .14, w * .03, "grigio_2", False, M=Q)
        return c
    if stato == "trema":
        fuori = [(p[0] * 1.17, C0[1] + (p[1] - C0[1]) * 1.17) for p in P]
        pannello(c, fuori, w * .10, w * .10, luminoso("crema_3", .55))
    gonfio(c, P, w * .46, luminoso("cotta", .32), centro=C0, cont=stato != "trema", y=-.02 if stato == "trema" else 0)
    y = -w * .17 - (.02 if stato == "trema" else 0)
    stoffa(c, [(-w * .36, y, w * .66), (-w * .335, y, w * .77), (-w * .245, y, w * .835)], [w * .020, w * .036, w * .020], [luminoso("bianco", .5)], .7, 6, 3, cont=False)
    if stato == "trema":                                                    # trattini di tremito tutt'attorno
        for a in (28, 62, 118, 152, 205, 335):
            d = Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
            o = Vector((0, 0, C0[1]))
            Tu(c, [o + d * w * .74, o + d * w * .90], w * .030, luminoso("crema_3", .55), 5)
    c.appoggia()
    return c


TRATTI_CIFRE = {   # cifre a tratto in un riquadro 0..1 x 0..1,6: nel gioco le scrive il canvas, qui servono alla scena
    1: [[(.22, 1.25), (.58, 1.6), (.58, 0)]],
    2: [[(.05, 1.25), (.22, 1.55), (.60, 1.58), (.90, 1.30), (.82, .92), (.05, .03), (.98, .03)]],
    3: [[(.08, 1.45), (.40, 1.60), (.82, 1.45), (.85, 1.05), (.42, .86), (.90, .66), (.90, .22), (.50, 0), (.05, .15)]],
    4: [[(.72, 0), (.72, 1.6), (.02, .48), (1.0, .48)]],
    5: [[(.90, 1.58), (.18, 1.58), (.10, .88), (.55, 1.0), (.92, .74), (.90, .28), (.50, 0), (.05, .15)]],
    6: [[(.82, 1.52), (.40, 1.45), (.08, .80), (.12, .25), (.50, 0), (.90, .25), (.90, .68), (.50, .92), (.12, .62)]],
    7: [[(.04, 1.58), (.95, 1.58), (.35, 0)]],
    8: [[(.50, .86), (.15, 1.10), (.18, 1.48), (.50, 1.6), (.82, 1.48), (.85, 1.10), (.50, .86), (.08, .60), (.10, .18), (.50, 0), (.90, .18), (.92, .60), (.50, .86)]],
    9: [[(.15, .08), (.60, .18), (.92, .80), (.88, 1.35), (.50, 1.6), (.10, 1.35), (.10, .92), (.50, .68), (.88, .98)]],
}


def cifra(n, h, col="bianco", y=0.0):
    """La cifra n alta h, centrata in (0, y, 0)."""
    c = Costruttore()
    k = h / 1.6
    for P in TRATTI_CIFRE[n]:
        Tu(c, [((x - .5) * k, y, (z - .8) * k) for x, z in P], .130 * k, luminoso(col, .9), 6, piatto=1)
    return c


def punta(colore="rosa"):
    """Punta di freccia: la cima sta nell'origine e guarda in su. L'oro porta un cuoricino rosa, la grigia è scheggiata:
    si distinguono anche senza i colori."""
    c = Costruttore()
    m = {"rosa": luminoso("cotta", .40), "oro": luminoso("ambra", .55), "grigia": mat("grigio")}[colore]
    P = [(0, 0), (-.125, -.215), (-.050, -.185), (0, -.160), (.050, -.185), (.125, -.215)]
    if colore == "grigia":
        P = [(0, 0), (-.060, -.105), (-.030, -.120), (-.085, -.150), (-.125, -.215), (-.050, -.185), (0, -.160), (.050, -.185), (.125, -.215)]
    gonfio(c, P, .075, m, centro=(0, -.125), anelli=((1, 0), (.80, .70), (.45, 1.0)))
    if colore == "oro":
        gonfio(c, [(x, z - .172) for x, z in contorno_cuore(.100, 18)], .03, luminoso("cotta", .32), y=-.040, cont=False)
    return c


def _seme(c, x, z, k, y, M=I4):
    """Il seme di picche: un cuore rovesciato col gambo."""
    P = [(x - p[0] * k, z + (.95 - p[1]) * k) for p in contorno_cuore(.95, 24)]
    pannello(c, P, y, .008, "picche", False, M=M)
    pannello(c, [(x - .18 * k, z - .18 * k), (x + .18 * k, z - .18 * k), (x + .04 * k, z + .35 * k), (x - .04 * k, z + .35 * k)], y - .0005, .008, "picche", False, M=M)


def due_di_picche():
    """La carta che salta fuori quando si raggiunge chi non ci ama. Alta 0,62."""
    c = Costruttore()
    w, h = .44, .62
    M = T((0, 0, h / 2))
    pannello(c, arrotondato(w, h, .055, 4), .012, .024, "crema_3", M=M)
    for g in (0, 180):
        _seme(c, 0, .060, .185, -.012, M @ Ry(g))
    for g in (0, 180):
        Q = M @ Ry(g)
        P = [(-.190 + .066 * x, -.016, .172 + .066 * z) for x, z in TRATTI_CIFRE[2][0]]
        Tu(c, P, .011, "picche", 5, False, M=Q)
    return c


def lampada(accesa=True, k=1.0):
    """Una lampadina della luminaria, appesa: l'origine è dove si attacca."""
    c = Costruttore()
    Tu(c, [(0, 0, .004), (0, 0, -.040 * k)], .026 * k, "ottone" if accesa else "pietra_3", 6, False)
    To(c, [(-.190 * k, 0), (-.176 * k, .040 * k), (-.125 * k, .068 * k), (-.075 * k, .058 * k), (-.034 * k, .026 * k)], luminoso("ambra", 1.7) if accesa else "spenta", 8)
    if accesa:
        I(c, -.014 * k, -.050 * k, -.110 * k, .018 * k, .020 * k, .026 * k, luminoso("crema_3", 1.6), seg=6, an=4)
    return c


def appigli(larga=3.4, archi=5):
    """Dove pendono le dieci lampade del festone, da sinistra a destra: (x, z)."""
    a = larga / archi
    return [(-larga / 2 + a * i + a * t, .135) for i in range(archi) for t in (.25, .75)]


def festone(accese=10, larga=3.4, archi=5):
    """Luminaria da festa di paese: archetti di legno dipinto con dieci lampade. Si accendono le prime «accese» da sinistra."""
    c = Costruttore()
    a = larga / archi
    for i in range(archi):
        x = -larga / 2 + a * (i + .5)
        Tu(c, [(p[0], 0, p[1]) for p in ellisse(a * .47, .235, 11, 0, 180, x, 0)], .019, "cornice", 5)
        Tu(c, [(p[0], 0, p[1]) for p in ellisse(a * .30, .130, 8, 0, 180, x, 0)], .012, "pietra_3", 4, False)
        for g in (35, 62, 90, 118, 145):                                    # raggi fra i due archi
            p, q = ellisse(a * .30, .130, 2, g, g + 1, x, 0)[0], ellisse(a * .47, .235, 2, g, g + 1, x, 0)[0]
            Tu(c, [(p[0], 0, p[1]), (q[0], 0, q[1])], .008, "pietra_3", 4, False)
        gonfio(c, [(x + .055 * math.cos(rad(g)), .285 + .055 * math.sin(rad(g))) for g in range(90, 450, 45)], .05, "crema_2", anelli=((1, .3), (.7, 1)))
    Tu(c, [(-larga / 2 - .02, 0, 0), (larga / 2 + .02, 0, 0)], .020, "cornice", 6)
    for i in range(archi + 1):
        x = -larga / 2 + a * i
        gonfio(c, [(x + .040 * math.cos(rad(g)), .040 * math.sin(rad(g)) + .005) for g in range(0, 360, 60)], .07, "cornice", anelli=((1, .3), (.7, 1)))
    for i, (x, z) in enumerate(appigli(larga, archi)):
        c.unisci(lampada(i < accese, .95), T((x, -.030, z)))
        Tu(c, [(x, -.022, z), (x, -.005, z + .075)], .007, "pietra_3", 4, False)
    return c


def dischetto(fatte=()):
    """Il dischetto delle coppie: sette posti in cerchio; fatte = coppie (i, j) già baciate, con il filo acceso fra i due posti."""
    c = Costruttore()
    M = T((0, 0, .36))
    pannello(c, ellisse(.36, .36, 28), .03, .06, "ottone", M=M)
    pannello(c, ellisse(.325, .325, 28), -.030, .010, "buio", False, M=M)
    posti_ = [(.245 * math.sin(2 * math.pi * i / 7), .245 * math.cos(2 * math.pi * i / 7)) for i in range(7)]
    for i in range(7):
        for j in range(i + 1, 7):
            p, q = posti_[i], posti_[j]
            su = (i, j) in fatte or (j, i) in fatte
            Tu(c, [(p[0], -.046 if su else -.041, p[1]), (q[0], -.046 if su else -.041, q[1])], .013 if su else .0055, luminoso("cotta", .5) if su else "spenta", 4, False, M=M)
    for x, z in posti_:
        I(c, x, -.045, z, .048, .030, .048, "crema", seg=10, an=6, M=M)
    return c


def scia():
    """Un metro di bava di lumaca, lucida: si ripete lungo y (di lunghezza 1). Stesa a terra."""
    c = Costruttore()
    n = 16
    bordo = lambda s, i: (.050 * math.sin(2 * math.pi * i / n) + s * (.105 + .018 * math.sin(6 * math.pi * i / n + s)), i / n)
    lastra(c, [bordo(1, i) for i in range(n + 1)] + [bordo(-1, i) for i in range(n, -1, -1)], .002, .014, "lilla_scuro", True)
    k = lambda s, i: (.050 * math.sin(2 * math.pi * i / n) + s * .062 + .0, i / n)
    lastra(c, [k(1, i) for i in range(n + 1)] + [k(-1, i) for i in range(n, -1, -1)], .016, .006, luminoso("lilla_2", .25), False)
    for i, x in ((3, -.05), (8, .02), (12, .05)):
        q = .050 * math.sin(2 * math.pi * i / n)
        lastra(c, ellisse(.016, .045, 8, x=q + x, z=i / n), .022, .006, luminoso("bianco", .6), False)
    return c


# ---------------------------------------------------------------------------
# La banda e gli arredi (nella misura delle bestie)
# ---------------------------------------------------------------------------
def topolino(strumento, posa="suona"):
    """Un musicista alto 0,66. strumento = fisarmonica | tromba | grancassa; posa = suona | valzer."""
    c, s = Costruttore(), Costruttore()
    v = posa == "valzer"
    giacca = {"fisarmonica": "vino", "tromba": "oliva_scura", "grancassa": "tenda"}[strumento]
    lato = {"fisarmonica": 1, "tromba": -1, "grancassa": 1}[strumento]
    for q in (-1, 1):
        I(c, q * .055, -.030, .020, .044, .064, .026, "topo_rosa", seg=7, an=4)
    E(s, 0, 0, .170, .108, .092, .145, giacca, seg=8, an=6)
    M = T((0, -.020, .385)) @ Rx(-10) @ Ry(lato * (13 if v else -5))
    for q in (-1, 1):
        O = M @ T((q * .115, .020, .085)) @ Rz(q * 12)
        E(s, 0, 0, 0, .075, .022, .075, "topo", seg=8, an=4, M=O)
        I(s, 0, -.016, 0, .050, .012, .050, "topo_rosa", seg=7, an=3, M=O)
    E(s, 0, 0, 0, .122, .112, .104, "topo", seg=9, an=6, M=M)
    Tu(s, [(0, -.080, -.030), (0, -.160, -.034)], [.058, .024], "topo_2", 7, M=M)
    I(s, 0, -.170, -.030, .020, .018, .018, "inchiostro", seg=6, an=4, M=M)
    H = ("sfera", 0, 0, 0, .122, .112, .104)
    occhi(s, H, 0, .022, .050, .78, "felici" if v or strumento == "tromba" else "aperti", M=M)
    To(s, [(.072, .096), (.085, .100), (.130, .086), (.138, .060)], lambda j, i: "ottone" if j == 0 else giacca, 8, M @ T((0, .012, 0)))   # berretto da banda
    I(s, 0, -.096, .082, .062, .042, .012, "inchiostro", seg=6, an=3, M=M)
    def mano_(p, q):
        Tu(s, [(q * .085, 0, .235), (q * .135, -.050, .190), p], [.032, .028, .026], giacca, 4)
        E(s, *p, .030, .030, .030, "topo_2", seg=5, an=3)
    if strumento == "fisarmonica":
        a = .215 if v else .135
        n = 7
        for q in (-1, 1):
            B(s, q * (a + .022), -.155, .185 + (.012 * q if v else 0), .045, .090, .165, "crema", .010, R=Ry(q * (14 if v else 3)))
            mano_((q * (a + .060), -.150, .195), q)
        for i in range(n):                                                  # mantice a soffietto
            t = (i + .5) / n * 2 - 1
            B(s, t * a, -.155, .185 + (.030 * (1 - t * t) if v else 0), 2 * a / n * .96, .080 if i % 2 else .066, .155 if i % 2 else .130, "corallo_2" if i % 2 else "crema_2", .004, cont=True)
    elif strumento == "tromba":
        su = 38 if v else 4
        Q = T((0, -.145, .345)) @ Rz(-38) @ Rx(-su)
        Tu(s, [(0, -.02, 0), (0, -.19, 0)], .016, "ottone", 6, M=Q)
        To(s, [(0, .018), (.060, .030), (.100, .060), (.118, .088)], "ottone", 9, Q @ T((0, -.18, 0)) @ Rx(90))
        I(s, 0, -.301, 0, .066, .006, .066, "ottone_scuro", seg=10, an=3, M=Q)
        Tu(s, [(0, -.06, -.008), (0, -.07, -.055), (0, -.14, -.055), (0, -.15, -.008)], .012, "ottone_scuro", 4, False, M=Q)
        for q, y in ((1, -.10), (-1, -.06)):
            mano_(Q @ Vector((q * .02, y, -.035)), q)
    else:
        D_ = T((0, -.150, .185))
        To(s, [(-.055, .165), (-.045, .178), (.045, .178), (.055, .165)], "corallo_2", 12, D_ @ Rx(90))
        To(s, [(.050, .158), (.060, .150)], "crema_3", 12, D_ @ Rx(90), cont=False)
        pannello(s, [(p[0] * .8, p[1] * .8) for p in ellisse(.075, .075, 10, 50, 310)] + [(.012, .030), (.0, 0), (.012, -.030)], -.215, .004, "ambra", False, M=T((0, 0, .185)))
        for q in (-1, 1):
            alta = (q > 0) != v
            p = (q * .205, -.120, .350 if alta else .215)
            mano_(p, q)
            d = Vector((-q * .10, -.09, .10)) if alta else Vector((-q * .075, -.125, .0))
            e = Vector(p) + d
            Tu(s, [p, e], .010, "legno", 4)
            E(s, *e, .030, .030, .030, "crema_3", seg=6, an=3)
    c.unisci(s, attorno((0, 0, .03), Ry(lato * (7 if v else 0))) @ T((0, 0, .02)))
    return c


def palchetto():
    """Palco di legno basso con la balza a festoni, largo 1,62."""
    c = Costruttore()
    for i in range(4):
        B(c, 0, -.255 + .17 * i, .165, 1.62, .162, .045, ("legno", "legno_3")[i % 2], .006)
    B(c, 0, .010, .075, 1.54, .62, .150, "legno_2", .006)
    n = 9
    for i in range(n):                                                      # balza a lune
        x = -.77 + 1.54 * (i + .5) / n
        pannello(c, [(x - .084, .140)] + ellisse(.084, .085, 5, 180, 360, x, .085) + [(x + .084, .140)], -.312, .012, "corallo" if i % 2 else "crema_2", False)
    return c


def banda(posa="suona"):
    """Tre topolini sul palchetto: fisarmonica, tromba, grancassa."""
    c = palchetto()
    for x, nome in ((-.52, "fisarmonica"), (.0, "tromba"), (.50, "grancassa")):
        c.unisci(topolino(nome, posa), T((x, .05 if nome == "tromba" else -.01, .190)))
    return c


def _portale():
    """L'arco di pietra da cui entrano le bestie nuove. Largo 1,9 e alto 1,7, col vano largo 1,3 (misura delle bestie)."""
    c = Costruttore()
    for q in (-1, 1):
        B(c, q * .80, 0, .07, .34, .40, .14, "pietra_3", .03)
        for i in range(4):
            B(c, q * .80, 0, .245 + .215 * i, .27, .32, .212, ("pietra", "pietra_2")[i % 2], .025)
        B(c, q * .80, 0, 1.03, .34, .40, .07, "pietra_2", .02)
    n = 9
    for i in range(n):                                                      # conci dell'arco
        a0, a1 = 180 * i / n + .8, 180 * (i + 1) / n - .8
        r0, r1 = .655, .930 if i != n // 2 else 1.0
        kz = .68
        P = [(r0 * math.cos(rad(a0)), r0 * kz * math.sin(rad(a0))), (r1 * math.cos(rad(a0)), r1 * .76 * math.sin(rad(a0))),
             (r1 * math.cos(rad(a1)), r1 * .76 * math.sin(rad(a1))), (r0 * math.cos(rad(a1)), r0 * kz * math.sin(rad(a1)))]
        pannello(c, P, .14, .28, ("pietra", "pietra_2")[i % 2] if i != n // 2 else "crema_2", M=T((0, 0, 1.065)))
    for q in (-1, 1):                                                       # lanternine
        To(c, [(.0, .030), (.02, .055), (.11, .062), (.125, .040)], luminoso("ambra", 1.3), 7, T((q * .80, -.235, .80)))
        To(c, [(.125, .066), (.165, .020)], "ferro", 7, T((q * .80, -.235, .80)))
    return c


def arco_ingresso(ombre=("gatto", "lumaca")):
    """L'arco d'ingresso; con due nomi, sotto aspettano le loro ombre."""
    c = _portale()
    pannello(c, [(-.66, .0), (.66, .0), (.66, 1.06)] + ellisse(.655, .445, 9, 0, 180, 0, 1.065)[1:-1] + [(-.66, 1.06)], .30, .02, "fuga", False)
    for nome, x in zip(ombre, (-.315, .315)):
        k = min(1.0, .98 / ALTE[nome])
        c.unisci(sagoma(nome), T((x, .06, 0)) @ Sc(k, k, k) @ Rz(-12 if x > 0 else 12))
    return c


def panchina():
    """Panchina di ghisa e doghe, larga 1,15."""
    c = Costruttore()
    for q in (-1, 1):
        x = q * .46
        Tu(c, [(x, -.17, 0), (x, -.15, .24), (x, .10, .25), (x, .17, .62)], .026, "ferro_2", 6)
        Tu(c, [(x, .10, .25), (x, .20, 0)], .026, "ferro_2", 6)
        Tu(c, [(x, -.15, .24), (x, -.18, .40), (x, .11, .42)], .020, "ferro_2", 5)
    for i, y in enumerate((-.150, -.050, .050)):
        B(c, 0, y, .275, 1.15, .085, .035, ("legno_3", "legno")[i % 2], .010)
    for i, z in enumerate((.38, .48, .58)):
        B(c, 0, .115 + (z - .30) * .17, z, 1.15, .035, .080, ("legno_3", "legno")[i % 2], .010, R=Rx(-10))
    return c


def lampione(acceso=True):
    """Lampione di ghisa alto 1,7."""
    c = Costruttore()
    To(c, [(0, .135), (.05, .135), (.09, .090), (.16, .065), (.20, .040)], "ferro_2", 8)
    Tu(c, [(0, 0, .18), (0, 0, 1.24)], [.032, .024], "ferro_2", 7)
    for z in (.62, 1.18):
        To(c, [(z - .025, .035), (z, .050), (z + .025, .035)], "ferro_2", 8)
    To(c, [(1.24, .030), (1.27, .085), (1.29, .090), (1.30, .070)], "ferro_2", 6)
    To(c, [(1.30, .075), (1.50, .125), (1.51, .110)], luminoso("ambra", 1.9) if acceso else "spenta", 6)
    for i in range(6):
        a = 2 * math.pi * (i + .5) / 6
        Tu(c, [(.078 * math.cos(a), .078 * math.sin(a), 1.30), (.130 * math.cos(a), .130 * math.sin(a), 1.505)], .010, "ferro_2", 4, False)
    To(c, [(1.50, .150), (1.525, .155), (1.60, .070), (1.64, .030), (1.69, .030), (1.72, 0)], "ferro_2", 6)
    return c


def tavolino():
    """Tavolino tondo con la tovaglia e due bicchieri con due cannucce: il posto di due che ancora non si sono trovati."""
    c = Costruttore()
    To(c, [(0, .17), (.03, .16), (.05, .04)], "ferro_2", 9)
    Tu(c, [(0, 0, .04), (0, 0, .46)], .032, "ferro_2", 6)
    To(c, [(.455, .285), (.485, .300), (.500, .290)], "crema", 14)
    v, n = Costruttore(), 16                                                 # bordo della tovaglia che ricade a onde
    To(v, [(.360, .300), (.480, .304)], "crema_2", n)
    v.v = [(x * (1 + (.06 if (i % 2) else -.02)), y * (1 + (.06 if (i % 2) else -.02)), z) if z < .4 else (x, y, z) for i, (x, y, z) in enumerate(v.v)]
    c.unisci(v)
    for x, y, col, g in ((-.115, -.03, "corallo", 16), (.120, .05, "oliva_2", -18)):
        To(c, [(.500, .045), (.508, .045), (.512, .012), (.580, .012), (.600, .040), (.700, .068), (.702, .058)], "vetro", 9, T((x, y, 0)))
        To(c, [(.620, .050), (.706, .064)], col, 9, T((x, y, 0)), cont=False)
        Tu(c, [(x, y, .66), (x + .09 * math.sin(rad(g)), y, .84)], .010, "crema_3", 4)
    return c


def carretto():
    """Il carretto dei lupini, chiuso per la notte: ribaltina abbassata, tendalino a righe, barattolo di lupini sul tetto."""
    c = Costruttore()
    B(c, 0, 0, .40, .98, .50, .36, "oliva_scura", .025)
    B(c, 0, 0, .235, 1.04, .56, .05, "legno", .012)
    B(c, 0, -.262, .41, .84, .030, .25, "oliva", .010)                        # ribaltina
    for x in (-.28, 0, .28):
        B(c, x, -.282, .41, .018, .012, .25, "oliva_scura", .004, cont=False)
    E(c, 0, -.300, .41, .050, .028, .060, "ottone", seg=7, an=5)              # lucchetto
    for q in (-1, 1):
        Tu(c, [(q * .44, .0, .56), (q * .44, .0, .96)], .020, "legno_2", 6)
    n = 7
    for i in range(n):                                                      # tendalino
        x = -.56 + 1.12 * (i + .5) / n
        w = 1.12 / n
        col = "crema" if i % 2 else "corallo_2"
        lastra(c, ret(x - w / 2, x + w / 2, -.37, .0), 0, .030, col, True, T((0, 0, 1.06)) @ Rx(20))
        lastra(c, ret(x - w / 2, x + w / 2, .0, .33), 0, .030, col, True, T((0, 0, 1.06)) @ Rx(-20))
        pannello(c, [(x - w / 2, 0)] + ellisse(w / 2, .055, 5, 180, 360, x, -.025) + [(x + w / 2, 0)], -.340, .016, col, M=T((0, 0, .945)))
    for x in (-.34, .34):                                                   # ruote
        for y in (-.300,):
            An(c, x, y, .165, .135, .026, "legno_2", 14, 6)
            for g in (0, 60, 120):
                Tu(c, [(x - .13 * math.cos(rad(g)), y, .165 - .13 * math.sin(rad(g))), (x + .13 * math.cos(rad(g)), y, .165 + .13 * math.sin(rad(g)))], .014, "legno_3", 4, False)
            E(c, x, y - .01, .165, .036, .030, .036, "ottone", seg=7, an=5)
    Tu(c, [(.50, -.10, .30), (.80, -.12, .26)], .022, "legno_3", 6)
    return c


def _viso_luna(c, H, M=I4, k=1.0):
    """Il viso della luna: occhi socchiusi, sorriso di chi la sa lunga."""
    for s in (-1, 1):
        tratto(c, H, arco(s * .105 * k, .040 * k, .052 * k, .036 * k, 200, 340, 7), .0115 * k, "gufo", M=M)
        decal(c, H, ellisse(.042 * k, .028 * k, 9), s * .160 * k, -.045 * k, "corallo", .005, M=M)
    tratto(c, H, arco(0, -.045 * k, .070 * k, .050 * k, 205, 335, 7), .0115 * k, "gufo", M=M)


def luna():
    """Luna piena con un viso, diametro 0,7."""
    c = Costruttore()
    M = T((0, 0, .35))
    m = luminoso("luna", .22)
    E(c, 0, 0, 0, .35, .20, .35, m, seg=20, an=12, M=M)
    H = ("sfera", 0, 0, 0, .35, .20, .35)
    for x, z, r in ((-.20, .17, .045), (.19, .19, .035), (.22, -.15, .050), (-.12, -.24, .040)):
        decal(c, H, ellisse(r, r * .85, 9), x, z, luminoso("luna_2", .15), .003, M=M)
    _viso_luna(c, H, M)
    return c


def luna_riflessa(k=.46):
    """La luna nell'acqua della fontana: stesa (+Z in su), tagliata a strisce dalle increspature. Diametro 0,7 · k."""
    c = Costruttore()
    m = luminoso_colore("#F0DFA8", .95)                                     # colore pieno: sotto il chiaro di luna non si brucia
    R = .35
    fasce = [(-.35, -.235, .030), (-.220, -.120, -.022), (-.105, .190, 0), (.205, .285, .018), (.300, .350, -.020)]
    for z0, z1, dx in fasce:
        su = [(dx + math.sqrt(max(0, R * R - z * z)), z) for z in [z0 + (z1 - z0) * i / 6 for i in range(7)]]
        giu = [(2 * dx - x, z) for x, z in reversed(su)]
        P = [p for i, p in enumerate(su + giu) if i == 0 or (Vector(p) - Vector((su + giu)[i - 1])).length > .004]
        if (Vector(P[0]) - Vector(P[-1])).length < .004:
            P.pop()
        lastra(c, [(x * k, z * k) for x, z in P], 0, .006, m, False)
    M = T((0, 0, .008)) @ Rx(-90) @ Sc(k, k, k)
    _viso_luna(c, ("piano", 0), M, 1.15)
    return c


# ---------------------------------------------------------------------------
# La piazza (già nella sua misura: 1 unità = 100 punti)
# ---------------------------------------------------------------------------
PIAZZA = {"verticale": (3.4, 4.6), "orizzontale": (4.6, 3.4)}                # larga x profonda
SCHERMO = {"verticale": (3.6, 6.4, .35), "orizzontale": (6.4, 3.6, .33)}     # inquadratura: larga, alta, centro in su


def fontana():
    """Fontana tonda, diametro 1. L'acqua sta in z = ACQUA; la luna riflessa va davanti allo zampillo."""
    c = Costruttore()
    n = 20
    To(c, [(0, .500), (.045, .500), (.060, .478), (.060, .455)], "pietra_3", n)
    To(c, [(.055, .452), (.170, .446), (.185, .476), (.215, .490), (.245, .486), (.258, .466), (.256, .415), (.240, .402), (.10, .398)],
       lambda j, i: ("pietra", "pietra_2")[i % 2] if j in (0, 1) else ("pietra_2", "pietra")[i % 2] if j < 6 else "pietra_scura", n)
    lastra(c, ellisse(.405, .405, n), ACQUA - .010, .010, "acqua", False)
    for r, a0, a1 in ((.33, 20, 120), (.33, 200, 265), (.24, 95, 200), (.35, 300, 345), (.20, -30, 40)):   # increspature
        Tu(c, [(p[0], p[1], ACQUA + .003) for p in ellisse(r, r, 9, a0, a1)], .0065, "acqua_2", 4, False)
    # colonnina con la ciotola, un po' indietro: davanti resta posto per la luna
    M = T((0, .13, 0))
    To(c, [(.12, .075), (.24, .060), (.30, .045), (.40, .040), (.43, .060)], "pietra", 8, M)
    To(c, [(.42, .055), (.455, .130), (.485, .160), (.500, .158), (.492, .135), (.478, .0)], "pietra_2", 12, M)
    To(c, [(.470, .130), (.487, .0)], "acqua_2", 12, M, cont=False)
    for g in (10, 90, 170):                                                # tre fili d'acqua
        d = Vector((math.cos(rad(g)), math.sin(rad(g)), 0))
        Tu(c, [M @ (d * .06 + Vector((0, 0, .50))), M @ (d * .135 + Vector((0, 0, .525))), M @ (d * .195 + Vector((0, 0, .44))), M @ (d * .225 + Vector((0, 0, ACQUA)))], [.010, .014, .015, .018], "acqua_3", 5, False)
        I(c, *(M @ (d * .225 + Vector((0, 0, ACQUA)))), .032, .032, .010, "acqua_3", seg=8, an=4)
    return c


ACQUA = .195
LUNA_IN_ACQUA = (.02, -.20, ACQUA + .004)


def _sasso(v, f, m, pti, z, rnd, col, pend):
    """Una pietra del selciato: una faccia sola, appena storta, così ognuna riflette le luci a modo suo."""
    a, b = rnd.uniform(-pend, pend), rnd.uniform(-pend, pend)
    cx, cy = sum(p[0] for p in pti) / len(pti), sum(p[1] for p in pti) / len(pti)
    o = len(v)
    v += [(p[0], p[1], z + (p[0] - cx) * a + (p[1] - cy) * b) for p in pti]
    f.append([o + i for i in range(len(pti))]), m.append(col)


def selciato(verso="verticale", margine=0.0, seme=3):
    """Selciato a ventaglio bagnato con l'orlo di lastre. Con «margine» continua oltre l'orlo a file dritte, per riempire lo schermo."""
    L, D_ = PIAZZA[verso]
    c = Costruttore()
    rnd = random.Random(seme)
    X, Y = L / 2, D_ / 2
    b = .10                                                                 # larghezza dell'orlo
    v, f, m = [], [], []
    tinte = ["selciato", "selciato", "selciato_2", "selciato_2", "selciato_2", "selciato_3", "selciato_3", "riflesso"]
    R, anelli = .46, 5
    dr = R / anelli
    for j in range(-1, int(2 * Y / R) + 3):
        for i in range(-1, int(X / R) + 2):
            cx = -X + (2 * i + (j % 2)) * R
            cy = -Y + j * R
            for k in range(anelli):
                r0, r1 = R - (k + 1) * dr + .006, R - k * dr - .006
                if k == anelli - 1:
                    r0 = .008
                n = max(4, round(2 * math.pi * (r0 + r1) / 2 / .108))
                for h in range(n):
                    a0 = 2 * math.pi * (h + .5 * (k % 2)) / n
                    a1 = a0 + 2 * math.pi / n
                    am, rm = (a0 + a1) / 2, (r0 + r1) / 2
                    px, py = cx + rm * math.cos(am), cy + rm * math.sin(am)
                    if any(math.hypot(px - cx - s * R, py - cy + R) < R for s in (-1, 1)):
                        continue                                            # lo copre il ventaglio davanti
                    if abs(px) > X - b - .03 or abs(py) > Y - b - .03:
                        continue
                    g0, g1 = .006 / max(r0, .05), .006 / r1
                    pti = [(r0, a0 + g0), (r1, a0 + g1), (r1, a1 - g1), (r0, a1 - g0)]
                    pti = [(min(max(cx + r * math.cos(a), b - X), X - b), min(max(cy + r * math.sin(a), b - Y), Y - b)) for r, a in pti]
                    _sasso(v, f, m, pti, 0, rnd, "riflesso" if k == 0 and rnd.random() < .55 else rnd.choice(tinte), .055)
    for lato in range(4):                                                   # l'orlo di lastre chiare
        lungo = 2 * X if lato % 2 == 0 else 2 * Y - 2 * b
        n = round(lungo / .24)
        for i in range(n):
            u0, u1 = -lungo / 2 + lungo * i / n + .005, -lungo / 2 + lungo * (i + 1) / n - .005
            if lato % 2 == 0:
                q = (-Y + .004, -Y + b - .008) if lato == 0 else (Y - b + .008, Y - .004)
                pti = [(u0, q[0]), (u1, q[0]), (u1, q[1]), (u0, q[1])]
            else:
                q = (-X + .004, -X + b - .008) if lato == 1 else (X - b + .008, X - .004)
                pti = [(q[0], u0), (q[1], u0), (q[1], u1), (q[0], u1)]
            _sasso(v, f, m, pti, .006, rnd, rnd.choice(("spenta", "spenta", "ferro")), .012)
    if margine:
        h, j = .125, 0
        y = -Y - margine
        while y < Y + margine:
            w = .21
            x = -X - margine - (w / 2 if j % 2 else 0)
            while x < X + margine:
                if not (abs(x + w / 2) < X + w / 2 - .02 and abs(y + h / 2) < Y + h / 2 - .01):
                    _sasso(v, f, m, [(x + .005, y + .005), (x + w - .005, y + .005), (x + w - .005, y + h - .005), (x + .005, y + h - .005)], 0, rnd, rnd.choice(tinte[:6]), .03)
                x += w
            y += h
            j += 1
    for col in sorted(set(m)):
        c.aggiungi(v, [q for q, mm in zip(f, m) if mm == col], mat(col), contorno=False)
    # vertici in comune fra i colori: si tengono solo quelli usati
    usati = sorted({i for q in c.f for i in q})
    nuovo = {i: k for k, i in enumerate(usati)}
    c.v, c.f = [c.v[i] for i in usati], [[nuovo[i] for i in q] for q in c.f]
    e = margine
    c.aggiungi([(-X - e, -Y - e, -.014), (X + e, -Y - e, -.014), (X + e, Y + e, -.014), (-X - e, Y + e, -.014)], [[0, 1, 2, 3]], mat("fuga"), contorno=False)
    return c


def _finestra(c, x, z, w, h, accesa, pers, y=0.0, aperte=True, fiori=False):
    """Finestra con le persiane, davanzale e, se serve, la cassetta dei fiori."""
    pannello(c, ret(x - w / 2 - .020, x + w / 2 + .020, z - .020, z + h + .020), y - .002, .016, "cornice", False)
    pannello(c, ret(x - w / 2, x + w / 2, z, z + h), y - .016, .006, luminoso("ambra", 1.1) if accesa else "buio", False)
    for a, b in ((ret(x - .006, x + .006, z, z + h), 0), (ret(x - w / 2, x + w / 2, z + h * .58, z + h * .58 + .012), 0)):
        pannello(c, a, y - .020, .008, "cornice", False)
    lw = w * .54 if aperte else w * .5
    for s in (-1, 1):
        cx = x + s * ((w / 2 + lw / 2 + .012) if aperte else w / 4)
        yy = y - .012 if aperte else y - .030
        pannello(c, ret(cx - lw / 2, cx + lw / 2, z - .006, z + h + .006), yy, .022, pers, True)
        for i in range(4):
            zz = z + h * (i + .5) / 4
            pannello(c, ret(cx - lw * .36, cx + lw * .36, zz - h * .035, zz + h * .035), yy - .021, .006, "buio", False)
    B(c, x, y - .035, z - .030, w + .07, .07, .025, "cornice", .006, cont=False)
    if fiori:
        B(c, x, y - .075, z + .005, w + .02, .070, .060, "persiana_2", .010)
        for i in range(5):
            I(c, x + (i - 2) * w * .22, y - .080, z + .055 + .012 * (i % 2), .030, .030, .028, ("oliva", "corallo", "oliva_2", "crema_2", "oliva")[i], seg=6, an=4)


CASE = {   # larghezza, altezza, muro, persiane, piani, finestre accese, tipo di porta
    "alta": (.92, 1.72, "muro_1", "persiana", 2, {(1, 0)}, "porta"),
    "stretta": (.80, 1.56, "muro_2", "persiana_2", 2, {(0, 1), (1, 1)}, "bottega"),
    "larga": (1.06, 1.66, "muro_3", "persiana_3", 2, {(1, 1)}, "porta"),
    "bassa": (.90, 1.02, "muro_4", "persiana", 1, {(0, 0)}, "porta"),
}


def casa(tipo="alta"):
    """Facciata di paese di notte, col tetto che scende verso la piazza. Origine alla base della facciata, al centro."""
    w, h, muro, pers, piani, accese, porta = CASE[tipo]
    c = Costruttore()
    B(c, 0, .35, h / 2, w, .70, h, muro, .012)
    B(c, 0, .33, .055, w + .016, .72, .11, "pietra_scura", .008)
    B(c, 0, .33, h - .03, w + .030, .74, .045, "cornice", .008)
    t = .52                                                                 # altezza del piano terra
    if piani == 2:
        B(c, 0, .33, t + .10, w + .008, .708, .022, "cornice", .004, cont=False)
    px = -w * .22
    if porta == "porta":
        pannello(c, [(px - .125, 0), (px + .125, 0), (px + .125, .36)] + ellisse(.125, .10, 7, 0, 180, px, .36)[1:-1] + [(px - .125, .36)], -.002, .020, "cornice", False)
        pannello(c, [(px - .100, 0), (px + .100, 0), (px + .100, .36)] + ellisse(.100, .078, 7, 0, 180, px, .36)[1:-1] + [(px - .100, .36)], -.018, .010, "legno_2")
        pannello(c, ret(px - .004, px + .004, 0, .42), -.028, .004, "buio", False)
        I(c, px + .030, -.036, .20, .014, .014, .014, "ottone", seg=6, an=4)
        _finestra(c, w * .25, .20, .15, .24, (0, 0) in accese, pers)
    else:                                                                   # bottega con la serranda giù e il tendalino
        pannello(c, ret(-w * .38, w * .38, .0, .42), -.002, .020, "pietra_scura", False)
        for i in range(6):
            pannello(c, ret(-w * .35, w * .35, .01 + .066 * i, .068 + .066 * i), -.018, .010, "ferro_2" if i % 2 else "ferro", False)
        n = 6
        for i in range(n):
            x = -w * .42 + w * .84 * (i + .5) / n
            lastra(c, ret(x - w * .07, x + w * .07, -.20, 0), 0, .018, "crema_2" if i % 2 else "persiana_2", True, T((0, 0, .53)) @ Rx(24))
    righe = [t + .24] if piani == 2 and h < 1.6 else [t + .22]
    if piani == 2:
        if h > 1.6:
            righe = [t + .20, t + .74]
        for r, z in enumerate(righe):
            for k, x in enumerate((-w * .25, w * .25)):
                acc = (1, k) in accese if r == 0 else (k == 0 and tipo == "larga")
                hh = .34 if r == 0 else .26
                _finestra(c, x, z, .145, hh, acc, pers, aperte=acc or (r + k) % 2 == 0, fiori=(r == 0 and k == 1))
    else:
        pannello(c, ellisse(.07, .07, 12, x=0, z=h - .20), -.002, .020, "cornice", False)
        pannello(c, ellisse(.052, .052, 12, x=0, z=h - .20), -.018, .008, luminoso("ambra", 1.1), False)
    # tetto: falda verso la piazza, a file di tegole
    g, falda, sp = 24, .60, .030
    M = T((0, -.10, h - .004)) @ Rx(g)
    file_ = 5
    for i in range(file_):
        y0 = falda * i / file_
        B(c, 0, y0 + falda / file_ / 2, .018 + .005 * i, w + .10, falda / file_ + .03, sp, ("tegola", "tegola_2", "tegola_3")[(i * 2 + len(tipo)) % 3], .008, M=M, R=Rx(-4))
    n = int(w / .13)
    for k in range(n + 1):                                                  # coppi
        x = -w / 2 - .02 + (w + .04) * k / n
        Tu(c, [M @ Vector((x, -.02, .030)), M @ Vector((x, falda, .062))], .016, "tegola_3", 4, False)
    B(c, 0, .0, 0, w + .10, .09, .07, "tegola_2", .018, M=M @ T((0, falda + .01, .04)))
    return c


def comignolo():
    c = Costruttore()
    B(c, 0, 0, .13, .15, .13, .26, "muro_2", .010)
    B(c, 0, 0, .27, .19, .17, .035, "cornice", .008)
    for s in (-1, 1):
        To(c, [(.285, .032), (.35, .028)], "tegola_2", 7, T((s * .038, 0, 0)))
    return c


def tetti(larga=3.8, seme=5):
    """I tetti delle case dalla parte di chi guarda: si vedono da dietro, con comignoli e un abbaino acceso. Origine sotto il colmo."""
    c = Costruttore()
    rnd = random.Random(seme)
    x, k = -larga / 2, 0
    while x < larga / 2 - .05:
        w = min(rnd.choice((.84, .98, 1.10)), larga / 2 - x)
        if larga / 2 - x - w < .35:
            w = larga / 2 - x
        h = (.52, .64, .57)[k % 3]
        M = T((x + w / 2, 0, h)) @ Rx(23)                                   # la falda scende verso chi guarda
        L, file_ = 1.0, 7
        for i in range(file_):
            y = -L * (i + .5) / file_
            B(c, 0, y, -.012 - .005 * i, w - .012, L / file_ + .03, .034, ("tegola", "tegola_2", "tegola_3")[(i * 2 + k) % 3], .008, M=M, R=Rx(4))
        n = int(w / .15)
        for q in range(n + 1):
            xx = -w / 2 + .02 + (w - .04) * q / n
            Tu(c, [M @ Vector((xx, 0, .012)), M @ Vector((xx, -L, -.030))], .016, "tegola_3", 4, False)
        B(c, 0, 0, .015, w, .11, .075, "tegola_2", .020, M=M)
        B(c, x + w / 2, .03, h / 2 - .03, w - .03, .05, h - .04, ("muro_1", "muro_2", "muro_3")[k % 3], .008, cont=False)
        if k == 1:                                                          # abbaino acceso
            A = T((x + w * .5, -.50, h - .20))
            B(c, 0, .05, .09, .26, .28, .22, "muro_2", .010, M=A)
            pannello(c, ret(-.08, .08, .03, .17), -.092, .010, luminoso("ambra", 1.1), False, M=A)
            pannello(c, ret(-.006, .006, .03, .17), -.102, .004, "cornice", False, M=A)
            for s in (-1, 1):
                B(c, s * .085, .03, .235, .21, .36, .028, "tegola_3", .006, M=A, R=Ry(s * 32))
        else:
            c.unisci(comignolo(), T((x + w * (.26 if k % 2 else .74), -.22, h - .15)))
        x += w
        k += 1
    return c


def palo(h=1.5):
    """Palo della luminaria."""
    c = Costruttore()
    To(c, [(0, .060), (.05, .055), (.08, .030)], "pietra_3", 7)
    Tu(c, [(0, 0, .05), (0, 0, h)], .022, "cornice", 6)
    return c


def su_schermo(u, v, d=0.0):
    """Matrice per quello che sta di fronte allo schermo (festone, fili, cuori): u a destra, v in su, d verso la camera."""
    a = rad(INCLINA)
    return T(Vector((u, 0, 0)) + Vector((0, math.sin(a), math.cos(a))) * v + Vector((0, -math.cos(a), math.sin(a))) * d) @ Rx(-INCLINA)


def a_schermo(x, y, z=0.0):
    """Dove cade sullo schermo un punto della piazza."""
    a = rad(INCLINA)
    return x, y * math.sin(a) + z * math.cos(a)


def piazza(verso="verticale", accese=10, posa="suona", ombre=("gatto", "lumaca"), margine=.85):
    """Tutto il fondo fermo: elenco di (Costruttore, matrice). Gli arredi stanno ai bordi, in mezzo c'è solo la fontana."""
    out = [(selciato(verso, margine + (.15 if verso == "orizzontale" else 0)), I4), (fontana(), I4), (luna_riflessa(), T(LUNA_IN_ACQUA))]

    def arredo(c, x, y, q, g=0):
        out.append((c, in_piedi(x, y, q, g)))
    if verso == "verticale":
        y = 2.46
        for tipo, x, dy in (("alta", -1.44, 0), ("bassa", -.35, .62), ("stretta", .68, .0), ("larga", 1.62, 0)):
            out.append((casa(tipo), T((x, y + dy, 0)) @ (Sc(1.35, 1, 1.25) if tipo == "bassa" else I4)))
        arredo(arco_ingresso(ombre), -.36, 2.42, .62)
        arredo(banda(posa), 1.10, 2.04, .70)
        arredo(lampione(), -1.56, 2.14, .60)
        for x in (-1.72, 1.72):
            out.append((palo(1.96), T((x, 2.30, 0))))
        out.append((festone(accese, 3.44), su_schermo(0, 2.98, .9)))
        arredo(tavolino(), -1.44, -2.36, .56)
        arredo(panchina(), -.72, -2.34, .54, 180)
        arredo(carretto(), .98, -2.40, .56)
        arredo(lampione(), 1.64, -2.34, .60)
        out.append((tetti(3.8), T((0, -2.98, 0))))
    else:
        y = 1.86
        for tipo, x in (("larga", -2.72), ("bassa", -1.72), ("stretta", -.86), ("alta", .02), ("bassa", .95), ("larga", 1.95), ("stretta", 2.90)):
            out.append((casa(tipo), T((x, y, 0))))
        arredo(arco_ingresso(ombre), -2.76, 1.10, .44)
        arredo(banda(posa), 2.77, .95, .50)
        arredo(lampione(), -2.52, -.30, .56)
        arredo(tavolino(), -2.84, -.55, .54)
        arredo(panchina(), -2.78, -1.42, .50, 180)
        arredo(carretto(), 2.72, -.55, .54)
        arredo(lampione(), 2.56, -1.45, .56)
        for x in (-3.08, 3.08):
            out.append((palo(.9), T((x, 1.74, 0))))
        out.append((festone(accese, 6.16), su_schermo(0, 1.80, .9)))
    return out


def luci_piazza(verso="verticale", M=I4, forza=1.0, accese=10):
    """Luce calda sotto le luminarie accese, sotto i lampioni e sul palco; il chiaro di luna lo fa _luci()."""
    punti = []
    if verso == "verticale":
        for i in range(5):
            if accese > 2 * i:
                punti.append((-1.36 + .68 * i, 1.75, 1.15, 5.5))
        punti += [(-1.56, 1.85, .80, 3.5), (1.55, -2.0, .75, 5.0)]
    else:
        for i in range(5):
            if accese > 2 * i:
                punti.append((-2.44 + 1.22 * i, 1.25, .95, 6.0))
        punti += [(-2.45, -.6, .75, 4.0), (2.45, -1.6, .75, 4.0)]
    k = M.to_scale()[0]
    for x, y, z, w in punti:
        ld = bpy.data.lights.new("calda", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = w * forza * k * k, lineare("#FFB05A")[:3], .22 * k
        ob = bpy.data.objects.new("calda", ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = M @ Vector((x, y, z))


def mano():
    """Mano di chi gioca: l'indice punta in alto e l'origine è la punta del dito (il filo ci sta sopra)."""
    c = Costruttore()
    p, m = "corallo_3", "persiana_2"
    Tu(c, [(.0, 0, -.045), (.012, 0, -.20), (.03, .0, -.36)], [.050, .058, .064], p, 9)
    I(c, 0, -.004, -.050, .050, .050, .050, p, seg=9, an=7)
    E(c, .085, 0, -.46, .165, .075, .150, p, seg=12, an=9)
    for x, z in ((.115, -.345), (.185, -.375), (.240, -.430)):
        Tu(c, [(x, .0, z - .06), (x + .004, -.075, z - .01), (x - .006, -.105, z - .085), (x - .02, -.07, z - .14)], [.046, .048, .044, .036], p, 8)
    Tu(c, [(-.045, -.02, -.50), (-.09, -.075, -.42), (.02, -.115, -.385)], [.056, .050, .040], p, 8)
    pannello(c, ellisse(.026, .034, 9, x=.002, z=-.052), -.040, .012, "crema_3", False)
    To(c, [(-.72, .125), (-.60, .130), (-.585, .145), (-.56, .145), (-.55, .12)], lambda j, i: "crema" if j >= 1 else m, 12, T((.095, 0, 0)) @ Sc(1, .75, 1))
    To(c, [(-1.10, .150), (-.62, .135)], m, 12, T((.105, 0, 0)) @ Sc(1, .75, 1))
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


def _luci(forza=1.0):
    """Chiaro di luna davanti da sinistra; il controluce freddo, da dietro, fa brillare qua e là le pietre bagnate."""
    luce("luna", 2.8 * forza, "#E9EEFF", direzione=(0.34, 0.68, -0.80), ang=6)
    luce("controluce", .75 * forza, "#9DB4FF", direzione=(-0.26, -0.55, -0.80), ang=5)


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli
# ---------------------------------------------------------------------------
def render_piazza(verso, percorso, larga, accese=10):
    """Il fondo fermo del gioco, inquadrato come sullo schermo."""
    sc = svuota_scena()
    mondo(sc, "#4C63AE", .42)
    for c, M in piazza(verso, accese=accese):
        oggetto(pronto(c).mesh("m"), M)
    _luci(.85)
    luci_piazza(verso, accese=accese)
    W, H, centro = SCHERMO[verso]
    camera(sc, su_schermo(0, centro, 30).translation, su_schermo(0, centro, 0).translation, orto=max(W, H))
    rendi(sc, percorso, larga, round(larga * H / W))


def quadro(percorso, w, h):
    """Rettangolo verticale con sopra un'immagine, a colori pieni."""
    me = bpy.data.meshes.new("quadro")
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [[0, 1, 2, 3]])
    uv = me.uv_layers.new(name="uv")
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = p
    m = bpy.data.materials.new("quadro")
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t, e, o = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    t.image = bpy.data.images.load(percorso)
    t.image.pack()
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    me.materials.append(m)
    return me


def render_modelli():
    foto = {}
    with tempfile.TemporaryDirectory() as prov:                             # le due piazze si rendono a parte e si appendono in vetrina
        for verso, larga in (("verticale", 300), ("orizzontale", 900)):
            foto[verso] = os.path.join(prov, verso + ".png")
            render_piazza(verso, foto[verso], larga)
        _vetrina(foto)


def _vetrina(foto):
    sc = svuota_scena()
    mondo(sc, "#DDE4F4", 0.62)
    L = 13.0
    bg = Costruttore()
    pannello(bg, ret(-20, 35, -20, 35), 9.0, .1, luminoso_colore("#A3ACBF"), False)
    oggetto(bg.mesh("vetrina"))

    def riga(z, pezzi, x0=.20, x1=L - .20, vista=VISTA_BESTIE):
        """Mette in fila i pezzi (Costruttore o pila di Costruttori, scala[, vista]) con gli spazi uguali; z è la base della riga."""
        conti = []
        for voce in pezzi:
            pila, k = (voce[0] if isinstance(voce[0], list) else [voce[0]]), voce[1]
            pila = [pronto(q) for q in pila]
            conti.append((pila, k, max(max(p[0] for p in q.v) - min(p[0] for p in q.v) for q in pila) * k, voce[2] if len(voce) > 2 else vista))
        vuoto = (x1 - x0 - sum(w[2] for w in conti)) / max(1, len(conti) - 1)
        if vuoto < .03:
            print("ATTENZIONE: riga stretta", z, round(vuoto, 3))
        x = x0
        for pila, k, w, g in conti:
            zz = z
            for q in pila:
                R = Rx(g)
                alti = [(R @ Vector(p)).z for p in q.v]
                xs = [p[0] for p in q.v]
                oggetto(q.mesh("m"), T((x + w / 2, 0, zz)) @ Sc(k, k, k) @ T((-(max(xs) + min(xs)) / 2, 0, -min(alti))) @ R)
                zz += (max(alti) - min(alti)) * k + .08
            x += w + vuoto

    # 1. le bestie, due per riga: fronte, fianco nei due passi, schiena, broncio; in fondo una coppia abbracciata
    for r, (a, b, k) in enumerate((("tartaruga", "lepre", 1.36), ("fenicottero", "gufo", 1.26), ("gatto", "lumaca", 1.34), ("istrice", "orso", 1.25))):
        pezzi = []
        for n in (a, b):
            pezzi += [(giro(n, "fronte", "passo1"), k), (giro(n, "fronte", "passo2"), k), (giro(n, "fianco", "passo1"), k), (giro(n, "fianco", "passo2"), k), (giro(n, "schiena", "passo1"), k), (giro(n, "fronte", "broncio"), k)]
        pezzi.append((coppia(a, b), k))
        riga((11.22, 9.56, 8.20, 6.70)[r], pezzi)
    # 2. cuori, punte, carta, lampade, dischetto, scia, luna
    riga(5.74, [(cuore(m), 1.5, 0) for m in CUORI] + [(cuore("grande", "trema"), 1.35, 0), (cuore("grande", "spezzato"), 1.35, 0)] + [([punta("oro"), punta("rosa")], 1.5, 0), (punta("grigia"), 1.5, 0)]
         + [(due_di_picche(), 1.2, 0), (lampada(True), 2.3, 0), (lampada(False), 2.3, 0), (dischetto(), 1.0, 0), (dischetto([(0, 1), (1, 3), (0, 4), (2, 5)]), 1.0, 0), (scia(), .82, 70), (luna_riflessa(.9), 1.2, 75), (luna(), 1.1, 0), (mano(), .72, 0)])
    # 3. banda e arredi
    riga(4.28, [(banda("suona"), .98), (banda("valzer"), .98), (arco_ingresso(()), .77), (arco_ingresso(("gatto", "lumaca")), .77), (panchina(), .86), (lampione(False), .84), (lampione(True), .84), (tavolino(), .96), (carretto(), .96)])
    # 4. case, tetti, fontana
    riga(2.76, [(casa(t), .72, 30) for t in CASE] + [(tetti(3.0), .98, 42), (fontana(), 1.25, 42)])
    # 5. le due piazze montate, viste come nel gioco, e il festone che si spegne
    for verso, x, z, k in (("orizzontale", 2.38, 1.42, .672), ("verticale", 5.42, 1.42, .378)):
        W, H = SCHERMO[verso][0] * k, SCHERMO[verso][1] * k
        bordo = Costruttore()
        pannello(bordo, ret(-W / 2 - .03, W / 2 + .03, -H / 2 - .03, H / 2 + .03), .05, .04, "contorno", False)
        oggetto(bordo.mesh("bordo"), T((x, 0, z)))
        oggetto(quadro(foto[verso], W, H), T((x, 0, z)))
    riga(.30, [([festone(0), festone(7), festone(10)], 1.66, 0)], 6.5, 12.8)
    _luci(1.12)
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def curva(a, b, freccia, n=26):
    """Arco da a a b (u, v sullo schermo); freccia = quanto si gonfia a sinistra del verso di marcia."""
    a, b = Vector(a), Vector(b)
    d = b - a
    m = (a + b) / 2 + Vector((-d.y, d.x)).normalized() * freccia * 2
    return [(a * (1 - t) ** 2 + m * 2 * t * (1 - t) + b * t * t) for t in [i / n for i in range(n + 1)]]


def filo(a, b, freccia, colore="rosa", r=.022, k=1.0):
    """Il filo di una cotta con la sua punta, sul piano dello schermo. rosa | oro | grigia (tratteggiato)."""
    c = Costruttore()
    P = curva(a, b, freccia)
    d = (P[-1] - P[-3]).normalized()
    corpo = [Vector((p.x, 0, p.y)) for p in P if (p - P[-1]).length > .17 * k]
    if colore == "grigia":
        for i in range(0, len(corpo) - 2, 4):
            Tu(c, corpo[i:i + 3], r * .9, luminoso("grigio_2", .35), 6)
    else:
        col = "cotta" if colore == "rosa" else "ambra"
        Tu(c, [p + Vector((0, .03, 0)) for p in corpo], r * 2.9, velato(col, .22, .9), 8, False)
        Tu(c, corpo, r, luminoso(col, .75), 8)
        Tu(c, [p + Vector((-.005, -r * .8, .006)) for p in corpo], r * .32, luminoso("crema_3", .7), 5, False)
    c.unisci(punta(colore), T((P[-1].x, -.02, P[-1].y)) @ Sc(k, k, k) @ Ry(math.degrees(math.atan2(d.x, d.y))))
    return c


def render_scena():
    """La tartaruga insegue la lepre, la lepre insegue il gufo che passa sopra la fontana. Il dito tira il filo al contrario, dalla
    lepre alla tartaruga: è d'oro, perché stanno per ricambiarsi. Sullo sfondo una coppia si bacia e l'istrice, respinto, tiene il broncio."""
    sc = svuota_scena()
    mondo(sc, "#4C63AE", .42)
    k = SCALA_BESTIE
    for c, M in piazza("verticale", accese=7):
        oggetto(pronto(c).mesh("m"), M)

    def metti(nome, x, y, posa="passo1", verso="fianco", z=0.0, specchio=False, q=k):
        c = pronto(giro(nome, verso, posa))
        M = in_piedi(x, y, q, 0, z)
        if specchio:                                                        # il fianco sinistro è quello destro allo specchio
            c.v = [(-p[0], p[1], p[2]) for p in c.v]
            c.f = [list(reversed(f)) for f in c.f]
        oggetto(c.mesh(nome), M)
        v = Rx(VISTA_BESTIE) @ Vector((0, 0, ALTE[nome] * q / 2))            # centro sullo schermo
        u0, v0 = a_schermo(x, y, z)
        return u0, v0 + v.z

    def davanti(c, u, v, q=1.0, d=3.0, R=I4, contorno=True):
        """Roba che sta sopra a tutto, sul piano dello schermo; niente ombra, che cadrebbe lontano."""
        ob = oggetto((pronto(c) if contorno else c).mesh("m"), su_schermo(u, v, d) @ R @ Sc(q, q, q))
        ob.visible_shadow = False
        return ob

    def petto(u, v, misura, n, q=.74):
        davanti(cuore(misura), u, v, q, 3.2)
        w = CUORI[misura]
        davanti(cifra(n, CIFRA[misura]), u, v + w * .56 * q, q, 3.2 + w * .30 * q, contorno=False)

    # chi insegue e chi scappa
    tu, tv = metti("tartaruga", -.66, -1.20)
    lu, lv = metti("lepre", .98, -1.04)
    gu, gv = metti("gufo", .88, .74, "passo1", "fronte", z=.10)
    petto(tu + .13, tv - .31, "grande", 8, .66)
    petto(lu + .04, lv - .30, "medio", 6)
    petto(gu, gv - .30, "piccolo", 2, .9)
    davanti(filo((tu + .32, tv + .22), (lu - .34, lv + .10), .10), 0, 0)
    davanti(filo((lu + .16, lv + .40), (gu + .16, gv - .36), -.10), 0, 0)
    # il filo d'oro, che finisce sopra il dito
    davanti(filo((lu - .14, lv - .34), (tu + .30, tv - .24), -.15, "oro", .032, 1.30), 0, 0, d=3.5)
    davanti(mano(), tu + .36, tv - .38, 1.15, 3.8, R=Ry(-30))
    for (u, v), q, g in (((tu - .46, tv - .02), .36, -14), ((tu - .66, tv - .12), .28, 10), ((tu - .82, tv - .02), .21, -6)):   # sospiri
        davanti(cuore("medio"), u, v, q, R=Ry(g))
    # la coppia che si bacia: orso e fenicottero
    cx, cy = -.84, .92
    oggetto(pronto(coppia("orso", "fenicottero")).mesh("coppia"), in_piedi(cx, cy))
    cu, cv = a_schermo(cx, cy)
    davanti(cuore("grande", "trema"), cu + .02, cv + .98, .66)
    for dx, dz, q, g in ((-.40, .94, .48, -18), (.42, 1.06, .44, 16), (-.28, 1.24, .30, -10), (.30, 1.30, .28, 12), (.64, .78, .30, 22), (-.62, .70, .26, -24)):
        davanti(cuore("medio"), cu + dx, cv + dz, q, R=Ry(g))
    # l'istrice col broncio: la fenicottera non lo ricambia
    iu, iv = metti("istrice", -1.22, -.26, "broncio", "fronte")
    davanti(cuore("grande", "spezzato"), iu, iv + .36, .58)
    davanti(filo((iu + .36, iv + .12), (cu + .32, cv - .06), -.10, "grigia", .022, 1.0), 0, 0)
    davanti(dischetto([(0, 1), (1, 3), (0, 4), (2, 5), (3, 6)]), -1.38, -2.80, .78, 5.0)
    _luci(1.45)
    luci_piazza("verticale", accese=7)
    _, alto, centro = SCHERMO["verticale"]
    camera(sc, su_schermo(0, centro, 30).translation, su_schermo(0, centro, 0).translation, orto=alto)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):                                        # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def cataloghi():
    """Nome del file .glb -> funzione che dà il modello."""
    out = {}
    for n in BESTIE:
        for p, file_ in zip(POSE, ("passo-1", "passo-2", "broncio", "abbraccio")):
            out["%s-%s" % (n, file_)] = lambda n=n, p=p: bestia(n, p)
    for m in CUORI:
        out["cuore-" + m] = lambda m=m: cuore(m)
    out["cuore-trema"], out["cuore-spezzato"] = lambda: cuore("grande", "trema"), lambda: cuore("grande", "spezzato")
    for p in ("rosa", "oro", "grigia"):
        out["punta-" + p] = lambda p=p: punta(p)
    out["due-di-picche"], out["dischetto"], out["scia"] = due_di_picche, dischetto, scia
    out["lampada-accesa"], out["lampada-spenta"] = lambda: lampada(True), lambda: lampada(False)
    out["festone-acceso"], out["festone-spento"] = lambda: festone(10), lambda: festone(0)
    out["banda-suona"], out["banda-valzer"] = lambda: banda("suona"), lambda: banda("valzer")
    out["arco"], out["arco-con-ombre"] = lambda: arco_ingresso(()), lambda: arco_ingresso()
    out["panchina"], out["tavolino"], out["carretto"] = panchina, tavolino, carretto
    out["lampione-acceso"], out["lampione-spento"] = lambda: lampione(True), lambda: lampione(False)
    out["luna"], out["luna-riflessa"], out["fontana"], out["mano"], out["tetti"] = luna, luna_riflessa, fontana, mano, tetti
    for v in PIAZZA:
        out["selciato-" + v] = lambda v=v: selciato(v)
    for t in CASE:
        out["casa-" + t] = lambda t=t: casa(t)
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
