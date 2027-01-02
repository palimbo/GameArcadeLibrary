"""
Cado Dopo - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il palazzo si vede di fronte, in spaccato, come una casa di bambola: +X è la destra dello schermo, +Z l'alto, la
camera sta a -Y, ortogonale e alzata di INCLINA gradi. 1 unità = 1 mattonella = 40 punti del canvas in verticale
(7 mattonelle + un passo di cornicione per lato = 9 unità = 360 punti); un piano è alto PIANO = 2 unità.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    ortensia(posa)                  posa in POSE: passo-a | passo-b | vuoto | sguardo | uovo | seduta | posa. Guarda a destra
                                    (a sinistra si specchia). Alta 1: nel palazzo rende meglio a SCALA_ORTENSIA.
    ZAMPA[posa], ETICHETTA[posa]    centro del cartellino che pende dalla zampa (x, y, z) e la sua larghezza: lì vanno le cifre
    cartellino()  orma()  stella()  cartellino grande da solo, orma sospesa (girata verso chi guarda), stellina
    corvo(posa)                     scende | presenta; BIGLIETTO_CORVO = centro del foglio che presenta
    solaio(tipo, stato, lati)       tipo in SOLAI; stato = intero | spezzato; lati = "sd" | "s" | "d": quali monconi restano (fra
                                    due mattonelle rotte vicine non ne resta nessuno). Base in z = 0, piano di calpestio in SOLAI[tipo]
    scheggia(n)                     n da 0 a 5
    mobile(nome)                    nome in MOBILI; il lampadario ha l'origine in basso, il gancio sta a ALTO_LAMPADARIO
    dormiente(chi, faccia)          chi in DORMIENTI; faccia = dorme | occhio (ne apre uno)
    portinaia(posa)                 ascolta | indica;  campanelle(n, rimaste): asse con n campanelle, le ultime già perse
    stanza(zona, variante)          zona in ZONE: solo la parete di fondo, 7 x 2, origine in basso al centro
    facciata(lato, finestra)        striscia di facciata larga 1 (lato -1 | 1);  cornicione()  tetto()  ascensore()
    caveau()  grotta()  citta(larga)   larga = CITTA_V (verticale) | CITTA_O (orizzontale)
    specchia(modello)               lo gira verso sinistra
    linea(z0, z1, sicura, punta)  sagoma(posa)  linea di caduta e sagoma dove si atterra
Cifre, costi, luce sui solai che si romperanno, polvere e mattonelle bagnate li disegna il canvas.

Stile: facce piatte, palette «Calce e carta da parati», contorno inchiostro (Solidify a normali invertite).
Il rosso mattone #B8432F è solo di chi dorme (e della linea di caduta pericolosa): non usarlo altrove.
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
INCLINA = 8            # gradi di cui la camera del gioco guarda dall'alto
PIANO = 2.0            # da un piano di calpestio a quello sotto
PROF = .95             # profondità dei solai: da y = -PROF/2 a y = PROF/2
MURO = .50             # y della parete di fondo
rad = math.radians

# Palette «Calce e carta da parati»
COL = {
    "calce": "#F7F1E6", "cielo": "#8FD0EA", "celeste": "#A9D3DC", "cotto": "#C4583C", "legno": "#C98F4E", "senape": "#E0A526",
    "verde": "#1F6B57", "salvia": "#A8BFA0", "marmo": "#E9E6DE", "ferro": "#6E7680", "inchiostro": "#2A2D34",
    "biscotto": "#C9996B", "ardesia": "#4B5560",
    "mattone": "#B8432F",                                                   # riservato a chi dorme e alla caduta pericolosa
    # derivati
    "contorno": "#2A2D34", "calce_2": "#E6DBC8", "calce_3": "#D3C5AE", "biscotto_2": "#B58355", "biscotto_3": "#DDB48A", "ardesia_2": "#657080",
    "celeste_2": "#BFE0E6", "celeste_3": "#7FB7C4", "cotto_2": "#CF7A52", "cotto_3": "#A84A33", "legno_2": "#DBA566", "legno_3": "#A87238", "noce": "#8A5A36", "noce_2": "#734828",
    "senape_2": "#EDBE52", "senape_3": "#F2CF7E", "senape_4": "#EFC566", "senape_s": "#BC8618", "verde_2": "#2C8269", "verde_3": "#17513F", "verde_4": "#57A588",
    "salvia_2": "#BACDB2", "salvia_3": "#8CA685", "vena": "#BBBBB8", "marmo_2": "#D7D3C9", "ferro_2": "#8A929C", "ferro_3": "#565D66", "ghisa": "#474B53", "ghisa_2": "#5A5F69",
    "corvo": "#2F323B", "corvo_2": "#434856", "ottone": "#D9A83E", "ottone_2": "#B58427", "brace": "#F6A13A",
    "cantina": "#9A7461", "cantina_2": "#A98270", "cantina_3": "#876352", "ombra": "#5F4A46", "ombra_2": "#4E3E3D",
    "pelle": "#F1C09C", "pelle_2": "#D59A72", "pelle_3": "#F6CFB4", "guancia": "#E9917A", "bocca": "#7A3038", "lingua": "#E88C7C", "bianco": "#FFFFFF",
    "grigio": "#B9B6B4", "grigio_2": "#9C999A", "capelli": "#6B4630", "capelli_2": "#D08A3E", "cane": "#B98352", "cane_2": "#8D5F39", "lilla": "#8B86A8",
    "acqua": "#6FC3D6", "acqua_2": "#A5E0E8", "schiuma": "#F4FBFB", "pesce": "#F08A3C", "foglia": "#5E9C6E",
    "roccia": "#7E8792", "roccia_2": "#949DA6", "roccia_3": "#666E7A", "grotta": "#3F5866", "grotta_2": "#4E6B78", "cassaforte": "#8C97A3", "cassaforte_2": "#A2ACB6", "cassaforte_3": "#737E8B",
    "casa_1": "#E9E4D6", "casa_2": "#E6D9C2", "casa_3": "#DCE2DD", "casa_4": "#D2E1E0", "tetto_1": "#E0B09E", "tetto_2": "#D9B7AC", "cipresso": "#9CC2B8", "finestra_c": "#9DB9C2",   # la città è velata dalla distanza
    "panno": "#257660", "contorno_s": "#4E8FA2", "velo": "#E4F4F8",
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
# Aiuti e materiali di questo gioco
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


FINITURE = {"ottone": (.32, .45), "ottone_2": (.35, .45), "ferro": (.45, .25), "ferro_2": (.45, .25), "ferro_3": (.5, .25), "ghisa": (.45, .25), "ghisa_2": (.45, .25),
            "verde": (.35, 0), "verde_2": (.35, 0), "marmo": (.30, 0), "marmo_2": (.30, 0), "acqua": (.20, 0), "cassaforte": (.4, .25), "cassaforte_2": (.4, .25), "cassaforte_3": (.4, .25)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette: calce e stoffa opache, legno verniciato e metalli più lucidi."""
    if not isinstance(nome, str):                                           # è già un materiale (luminoso, velato)
        return nome
    r, m = FINITURE.get(nome, (.78, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (vetri, lampade)."""
    return materiale(nome + "_luce", nome, emis=forza)


def vetro(nome):
    """Vetro o fondale che si vede del suo colore esatto, senza luci né ombre."""
    return luminoso_colore(COL[nome])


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
# La capra Ortensia
# ---------------------------------------------------------------------------
POSE = ["passo-a", "passo-b", "vuoto", "sguardo", "uovo", "seduta", "posa"]
SCALA_ORTENSIA = 1.50      # nel palazzo: più grande delle mattonelle, così si legge anche su un telefono piccolo
ETICHETTA = {p: .38 for p in POSE}
ZAMPA = {}                 # riempito da ortensia(): centro del cartellino di ogni posa


def verso_(d):
    """Rotazione che porta l'asse z sulla direzione d."""
    return Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4()


def specchia(c):
    """Lo stesso modello girato verso sinistra (da chiamare prima di pronto())."""
    c.trasforma(Sc(-1, 1, 1))
    c.f = [list(reversed(f)) for f in c.f]
    return c


def cassetta(sx, sy, sz, b):
    """Scatola dagli spigoli ben tondi (due passi di smusso), centrata."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=2, profile=.5, affect="EDGES")
    return da_bm(bm)


def _targhetta(c, M, k=1.0, cont=True):
    """Cartellino di carta (x, z) con l'occhiello a sinistra, centrato: la faccia bianca è per le cifre."""
    w, h = .19 * k, .115 * k
    pannello(c, [(-w, -h * .55), (-w * .70, -h), (w, -h), (w, h), (-w * .70, h), (-w, h * .55)], .010, .022, "calce", cont, M)
    An(c, -w * .74, -.016, 0, .020 * k, .009 * k, "ottone", 10, 5, cont=False, M=M)


def cartellino():
    """Il cartellino «mi devi» da solo, grande, con lo spago: per il conto in alto sullo schermo."""
    c = Costruttore()
    _targhetta(c, T((0, 0, .32)) @ Sc(1, 1, 1), 2.4)
    Tu(c, [(-.330, -.045, .33), (-.43, -.05, .41), (-.53, -.01, .46), (-.60, .0, .40), (-.59, .0, .29), (-.50, .0, .25), (-.42, .02, .29), (-.35, .03, .32)], .018, "legno_3", 5)
    return c.appoggia()


def _testa(c, M, occhio="aperti", guarda=(0, 0), labbra="calma", orecchie=14, k=1.0):
    """Testa di capra che guarda verso -Y nel suo riferimento; M la porta al suo posto."""
    H = ("sfera", 0, 0, 0, .165, .155, .170)
    E(c, 0, 0, 0, .165, .155, .170, "calce", seg=12, an=9, M=M)
    c.aggiungi(*cassetta(.172, .200, .140, .045), mat("biscotto"), M=M @ T((0, -.165, -.060)))
    E(c, 0, -.262, -.022, .040, .018, .020, "ardesia", seg=8, an=5, cont=False, M=M)               # naso
    for s in (-1, 1):
        E(c, s * .225, .020, .020, .100, .028, .050, "biscotto_2", R=Ry(s * orecchie), seg=8, an=5, M=M)
        E(c, s * .225, -.006, .018, .070, .014, .030, "guancia", R=Ry(s * orecchie), seg=6, an=4, cont=False, M=M)
        stoffa(c, [M @ Vector(p) for p in ((s * .060, .0, .120), (s * .078, .030, .215), (s * .098, .105, .275), (s * .108, .165, .262))], [.046, .038, .026, .008], ["ardesia", "ardesia_2"], 1, 6, 2, 1)
        if labbra == "calma":                                               # un angolo della bocca appena in su
            Tu(c, [(0, -.268, -.090), (s * .050, -.266, -.098), (s * .088, -.225, -.094), (s * .091, -.170, -.074)], .0095, "inchiostro", 5, False, M)
    E(c, 0, -.050, .158, .062, .060, .040, "calce", seg=8, an=6, M=M)        # ciuffo
    E(c, .030, -.095, .130, .034, .034, .030, "calce", seg=7, an=5, cont=False, M=M)
    stoffa(c, [M @ Vector(p) for p in ((0, -.190, -.110), (0, -.215, -.190), (.012, -.190, -.255))], [.044, .034, .008], ["calce"], .8, 6, 2)
    zx, zz = .082, .040
    if occhio in ("aperti", "stupiti", "mezzi"):                            # bordo scuro: il bianco degli occhi non si perda nel pelo
        g = 1.42 * k * (1.25 if occhio == "stupiti" else 1.0)
        for s in (-1, 1):
            decal(c, H, ellisse(.0475 * g, .0580 * g, 12), s * zx, zz, "ardesia", .004, M=M)
    occhi(c, H, 0, zz, zx, 1.42 * k, occhio, M, pelle="calce_2", guarda=guarda)
    for s in (-1, 1):
        decal(c, H, ellisse(.030, .020, 9), s * .128, -.030, "guancia", .008, M=M)
    if labbra == "sorriso":
        for s in (-1, 1):
            Tu(c, [(0, -.268, -.100), (s * .050, -.266, -.104), (s * .090, -.220, -.086), (s * .093, -.160, -.050)], .011, "inchiostro", 5, False, M)
    elif labbra == "o":
        decal(c, ("piano", -.268), ellisse(.024, .026, 10), 0, -.092, "bocca", .006, M=M)
    elif labbra == "gonfie":                                                # trattiene il fiato
        for s in (-1, 1):
            E(c, s * .088, -.150, -.075, .060, .070, .058, "biscotto_3", seg=8, an=6, M=M)
        Tu(c, [(-.030, -.268, -.088), (.030, -.268, -.088)], .010, "inchiostro", 5, False, M)
    elif labbra == "onda":
        Tu(c, [((i - 3) * .020, -.270, -.092 + (.012 if i % 2 else -.010)) for i in range(7)], .009, "inchiostro", 5, False, M)


def _zampa(c, pti, zoccolo=(0, 0, -1), anca=.090):
    """Zampa: pelo sull'anca, gamba biscotto, zoccolo in fondo girato verso «zoccolo»."""
    P = [Vector(p) for p in pti]
    if anca:
        E(c, *P[0], anca, anca * .80, anca * 1.15, "calce", seg=8, an=5)
    r = [.062, .050, .050, .050][:len(P)] if len(P) > 2 else [.060, .050]
    d = Vector(zoccolo).normalized()
    Tu(c, P[:-1] + [P[-1] - d * .05], r, "biscotto", 6)
    M = T(P[-1]) @ verso_(-d)
    To(c, [(0, .066), (.050, .062), (.078, .046)], "ardesia", 7, M)
    Tu(c, [(.0, -.066, .002), (.0, -.060, .060)], .008, "inchiostro", 4, False, M)                # lo zoccolo è spaccato in due


def _foulard(c, p, d, coda):
    """Foulard attorno al collo nel punto p, asse d; «coda» = le due punte al vento (liste di punti)."""
    M = T(p) @ verso_(d)
    To(c, [(-.050, .125), (-.030, .158), (.025, .156), (.050, .120)], "verde", 12, M)
    for i, punti in enumerate(coda):
        P = [Vector(q) for q in punti]
        griglia = []
        for j, q in enumerate(P):
            w = (.030, .070, .085, .055)[min(j, 3)]
            griglia.append([tuple(q + Vector((0, -.006 * j, w))), tuple(q + Vector((0, -.006 * j, -w)))])
        foglio(c, griglia, .022, "verde_2" if i else "verde", "verde_2" if i else "verde")
    E(c, *coda[0][0], .046, .040, .046, "verde_2", seg=8, an=6)


def _appeso(c, posa, zampa, centro, gira=0.0, k=1.0):
    """Lo spago annodato alla zampa e il cartellino che pende davanti."""
    a, b = Vector(zampa), Vector(centro)
    M = T(b) @ Ry(gira)
    An(c, 0, 0, 0, .062, .012, "legno_3", 8, 4, M=T(a) @ Rx(90), cont=False)
    capo = M @ Vector((-.14 * k, -.020, 0))
    Tu(c, [a + Vector((0, -.062, 0)), (a + capo) / 2 + Vector((0, -.03, -.025)), capo], .010, "legno_3", 5, False)
    _targhetta(c, M, k)
    ZAMPA[posa] = tuple(.90 * x for x in b)


def ortensia(posa="passo-a"):
    """Capra a cassetta di tre quarti, verso destra, alta 1 corna comprese. L'origine sta fra gli zoccoli (o sotto il sedere)."""
    c = Costruttore()
    if posa in ("passo-a", "passo-b", "vuoto", "sguardo"):
        pend = {"vuoto": 5, "sguardo": 1}.get(posa, 0)
        su = .012 if posa == "passo-b" else 0
        MB = T((0, 0, .475 + su)) @ Ry(pend)
        c.aggiungi(*cassetta(.62, .36, .345, .10), mat("calce"), M=MB)
        for s, z, r in ((-1, .10, .05), (0, .125, .055), (1, .10, .05)):    # riccioli di pelo lungo la schiena
            E(c, s * .15 - .06, -.06, .060 + z, .085, .09, r, "calce", seg=8, an=6, cont=False, M=MB)
        stoffa(c, [MB @ Vector(p) for p in ((-.29, 0, .08), (-.37, 0, .15), (-.39, 0, .235))], [.045, .045, .012], ["calce"], .8, 6, 2)
        an = lambda x, y: tuple(MB @ Vector((x, y, -.12)))
        if posa == "passo-a":
            _zampa(c, [an(.20, .10), (.13, .10, .20), (.06, .10, .035)], (-.25, 0, -1))
            _zampa(c, [an(-.20, .10), (-.13, .10, .20), (-.10, .10, 0)])
            _zampa(c, [an(-.20, -.10), (-.27, -.10, .20), (-.34, -.10, .030)], (-.45, 0, -1))
            _zampa(c, [an(.20, -.10), (.28, -.10, .22), (.32, -.10, 0)])
            _appeso(c, posa, (-.27, -.10, .20), (-.035, -.20, .165), -4)
        elif posa == "passo-b":
            _zampa(c, [an(.20, .10), (.29, .10, .22), (.33, .10, .035)], (.2, 0, -1))
            _zampa(c, [an(-.20, .10), (-.27, .10, .21), (-.34, .10, 0)], (-.2, 0, -1))
            _zampa(c, [an(-.20, -.10), (-.14, -.10, .21), (-.09, -.10, 0)])
            _zampa(c, [an(.20, -.10), (.17, -.10, .22), (.10, -.10, .030)], (-.3, 0, -1))
            _appeso(c, posa, (-.14, -.10, .215), (.005, -.20, .150), 5)
        elif posa == "vuoto":                                               # tre zampe ferme, la quarta tasta l'aria; occhi chiusi: guai a guardare giù
            _zampa(c, [an(.20, .10), (.20, .10, .20), (.17, .10, 0)])
            _zampa(c, [an(-.20, .10), (-.15, .10, .20), (-.12, .10, 0)])
            _zampa(c, [an(-.20, -.10), (-.26, -.10, .20), (-.28, -.10, 0)])
            _zampa(c, [an(.22, -.10), (.40, -.11, .30), (.535, -.11, .075)], (.45, 0, -1))
            _appeso(c, posa, (-.26, -.10, .20), (-.030, -.20, .160), 2)
        else:                                                               # zampa alzata, legge quanto deve
            _zampa(c, [an(.20, .10), (.20, .10, .20), (.19, .10, 0)])
            _zampa(c, [an(-.20, .10), (-.14, .10, .20), (-.11, .10, 0)])
            _zampa(c, [an(-.20, -.10), (-.25, -.10, .20), (-.28, -.10, 0)])
            _zampa(c, [an(.22, -.11), (.36, -.15, .29), (.47, -.17, .40)], (.75, 0, .45))
            _appeso(c, posa, (.415, -.16, .345), (.50, -.25, .195), -4)
        collo, testa = MB @ Vector((.22, -.01, .12)), {"passo-a": (.345, -.05, .790), "passo-b": (.345, -.05, .810), "vuoto": (.335, -.05, .825), "sguardo": (.345, -.07, .775)}[posa]
        testa = Vector(testa)
        Tu(c, [collo - Vector((.04, 0, .05)), testa], [.145, .110], "calce", 9)
        giro = {"passo-a": Rz(36) @ Ry(3), "passo-b": Rz(36) @ Ry(-3), "vuoto": Rz(34) @ Rx(-9), "sguardo": Rz(30) @ Rx(15) @ Ry(-5)}[posa]
        M = T(testa) @ giro
        _testa(c, M, {"passo-a": "aperti", "passo-b": "aperti", "vuoto": "chiusi", "sguardo": "stupiti"}[posa], {"sguardo": (.014, -.014), "vuoto": (.010, 0)}.get(posa, (.010, .002)),
               {"sguardo": "o", "vuoto": "sorriso"}.get(posa, "calma"), {"passo-b": 2, "sguardo": 24}.get(posa, 14), .84 if posa == "sguardo" else 1.0)
        d = (testa - collo).normalized()
        q = collo + (testa - collo) * .42
        n = q + Vector((-.11, -.12, .0))
        onda_ = .018 if posa == "passo-b" else -.01
        _foulard(c, q, d, [[n, n + Vector((-.10, -.04, .010 + onda_)), n + Vector((-.20, -.05, .002 + onda_ * 2)), n + Vector((-.29, -.05, .01 + onda_ * 3))],
                           [n, n + Vector((-.07, -.05, -.07)), n + Vector((-.13, -.06, -.14 + onda_)), n + Vector((-.17, -.06, -.20))]])
    elif posa == "uovo":                                                    # raggomitolata, orecchie e foulard all'insù
        E(c, 0, 0, .330, .285, .255, .315, "calce", seg=14, an=10)
        for s in (-1, 1):
            _zampa(c, [(s * .17, -.13, .20), (s * .215, -.27, .30), (s * .10, -.31, .085)], (0, -.35, -1), .105)
            _zampa(c, [(s * .19, -.10, .46), (s * .26, -.25, .36), (s * .06, -.345, .30)], (-s, 0, -.1), .08)
        stoffa(c, [(-.24, .10, .22), (-.31, .10, .30), (-.33, .10, .39)], [.045, .045, .012], ["calce"], .8, 6, 2)
        M = T((.02, -.09, .680)) @ Rz(16) @ Rx(6)
        _testa(c, M, "chiusi", labbra="gonfie", orecchie=-42)
        _foulard(c, (.01, -.04, .565), (.05, -.10, 1), [[(-.17, -.10, .60), (-.25, -.08, .71), (-.235, -.06, .83), (-.285, -.06, .94)], [(-.17, -.10, .60), (-.31, -.07, .66), (-.36, -.05, .76), (-.42, -.05, .84)]])
        _appeso(c, posa, (.235, -.245, .345), (.400, -.24, .520), -72, .92)
    elif posa == "seduta":                                                  # seduta di botto, gambe larghe, stelline in giro
        MB = T((-.06, .02, .295)) @ Ry(-68)
        c.aggiungi(*cassetta(.52, .36, .37, .11), mat("calce"), M=MB)
        for s, x in ((-1, -.24), (1, .25)):
            _zampa(c, [(x * .55, -.13, .115), (x * 1.1, -.30, .095), (x * 1.55, -.40, .075)], (s * .5, -1, .25), .115)
        _zampa(c, [(-.17, -.10, .40), (-.24, -.22, .24), (-.13, -.30, .09)], (.2, -.3, -1), .075)
        _zampa(c, [(.10, -.10, .40), (.18, -.22, .24), (.07, -.30, .09)], (-.2, -.3, -1), .075)
        M = T((.02, -.10, .700)) @ Rz(18) @ Ry(13) @ Rx(4)
        H = ("sfera", 0, 0, 0, .165, .155, .170)
        _testa(c, M, "nessuno", labbra="onda", orecchie=34)
        for s in (-1, 1):                                                   # occhi a girella
            decal(c, H, ellisse(.068, .074, 12), s * .084, .040, "bianco", .008, M=M)
            tratto(c, H, [(s * .084 + .0052 * i * math.cos(.66 * i), .040 + .0057 * i * math.sin(.66 * i)) for i in range(1, 12)], .0068, "inchiostro", .016, M)
        _foulard(c, (-.01, -.03, .560), (.08, -.15, 1), [[(-.17, -.10, .56), (-.24, -.13, .50), (-.27, -.15, .42), (-.28, -.15, .36)], [(-.17, -.10, .56), (-.27, -.10, .56), (-.35, -.10, .53), (-.42, -.10, .49)]])
        for i in range(5):
            a = rad(72 * i + 20)
            _stella(c, T((.03 + .29 * math.cos(a), -.04 + .18 * math.sin(a), 1.055 + .06 * math.sin(a))) @ Ry(20 * i), .062)
        _appeso(c, posa, (.355, -.385, .085), (.46, -.47, .10), 8, .95)
    else:                                                                   # conto esatto: in piedi su una zampa, braccia al cielo
        MB = T((0, 0, .435)) @ Ry(-84)
        c.aggiungi(*cassetta(.48, .34, .35, .11), mat("calce"), M=MB)
        stoffa(c, [(-.14, .06, .26), (-.25, .06, .28), (-.31, .05, .37)], [.045, .045, .012], ["calce"], .8, 6, 2)
        _zampa(c, [(-.075, 0, .24), (-.090, 0, .12), (-.085, 0, 0)], anca=.10)
        _zampa(c, [(.085, -.04, .25), (.240, -.08, .215), (.345, -.08, .090)], (.55, 0, -1), .10)
        _zampa(c, [(-.13, -.04, .59), (-.29, -.08, .67), (-.39, -.08, .82)], (-.45, 0, 1), .075)
        _zampa(c, [(.13, -.05, .59), (.30, -.10, .645), (.42, -.10, .79)], (.5, 0, 1), .075)
        M = T((.0, -.06, .825)) @ Rz(16) @ Rx(-10)
        _testa(c, M, "felici", labbra="sorriso", orecchie=-6)
        _foulard(c, (0, -.03, .675), (.02, -.12, 1), [[(-.15, -.13, .66), (-.19, -.18, .585), (-.17, -.20, .50), (-.20, -.20, .43)], [(-.15, -.13, .66), (-.25, -.15, .60), (-.30, -.17, .53), (-.38, -.17, .49)]])
        _appeso(c, posa, (.355, -.10, .70), (.465, -.18, .585), 6)
    k = .90
    c.trasforma(Sc(k, k, k))
    z = c.zmin()
    x, y, h = ZAMPA[posa]
    ZAMPA[posa] = (x, y, h - z)
    return c.appoggia(z)


def _stella(c, M, r=.07, col="senape_2", spess=.030, cont=True):
    pannello(c, [((r if i % 2 == 0 else r * .46) * math.cos(rad(90 + 36 * i)), (r if i % 2 == 0 else r * .46) * math.sin(rad(90 + 36 * i))) for i in range(10)], spess / 2, spess, col, cont, M)


def stella():
    c = Costruttore()
    _stella(c, T((0, 0, .14)), .15, spess=.06)
    return c.appoggia()


def orma():
    """Orma sospesa: le due unghie dello zoccolo su un dischetto d'aria chiara, girata verso chi guarda perché si legga di fronte."""
    c = Costruttore()
    M = T((0, 0, .10)) @ Rx(38)
    lastra(c, ellisse(.215, .165, 20), 0, .030, "calce", True, M)
    for s in (-1, 1):
        goccia_ = [(.016, -.095), (.060, -.100), (.088, -.050), (.078, .020), (.040, .110), (.018, .090)]
        lastra(c, [(s * (x + .006), y) for x, y in goccia_], .030, .010, "verde", False, M)
    return c.appoggia()


# ---------------------------------------------------------------------------
# Il corvo esattore
# ---------------------------------------------------------------------------
BIGLIETTO_CORVO = (.345, -.30, .34)


def _ala(c, M, aperta=1.0):
    """Ala vista di fronte: braccio verso +x, penne a dita verso il basso."""
    penne = [(0, .05), (.16, .15), (.34, .17), (.50, .10), (.56, .0), (.475, .005), (.47, -.095), (.385, -.06), (.365, -.165), (.28, -.11), (.245, -.215), (.165, -.14), (.115, -.21), (.03, -.13)]
    pannello(c, [(x * aperta, z) for x, z in penne], .02, .045, "corvo", M=M)
    pannello(c, [(x * aperta, z) for x, z in [(.01, .045), (.16, .125), (.33, .140), (.45, .085), (.36, .03), (.25, .01), (.15, -.03), (.03, -.07)]], -.022, .016, "corvo_2", False, M=M)


def corvo(posa="scende"):
    """Corvo esattore alto 0,7 con occhialini a molla e borsa a tracolla. scende (ali aperte) | presenta (porge il conto)."""
    c = Costruttore()
    G = Rz(24)
    E(c, 0, 0, .285, .165, .150, .205, "corvo", seg=12, an=9, M=G)
    E(c, 0, -.055, .260, .115, .110, .150, "corvo_2", seg=10, an=8, cont=False, M=G)
    foglio(c, [[(-.07, .08, .20), (.07, .08, .20)], [(-.10, .17, .10), (.10, .17, .10)], [(-.08, .25, .01), (.08, .25, .01)]], .035, "corvo_2", "corvo_2", M=G)
    for s in (-1, 1):                                                       # zampette
        if posa == "scende":
            Tu(c, [(s * .07, 0, .11), (s * .085, .04, .03), (s * .080, .0, -.03)], .017, "ottone_2", 5, M=G)
            for g in (-30, 0, 30):
                Tu(c, [(s * .080, 0, -.03), (s * .080 + .05 * math.sin(rad(g)), -.045, -.065)], .013, "ottone_2", 5, False, M=G)
        else:
            Tu(c, [(s * .07, 0, .11), (s * .075, 0, .015)], .017, "ottone_2", 5, M=G)
            for g in (-32, 0, 32):
                Tu(c, [(s * .075, 0, .014), (s * .075 + .075 * math.sin(rad(g)), -.075 * math.cos(rad(g)), .012)], .014, "ottone_2", 5, False, M=G)
    TH = ("sfera", 0, 0, 0, .145, .135, .135)
    M = T((.01, -.02, .545)) @ Rz(22) @ (Rx(12) if posa == "scende" else Rx(2) @ Ry(-5))
    E(c, 0, 0, 0, .145, .135, .135, "corvo", seg=13, an=9, M=M)
    Tu(c, [(0, -.10, -.030), (0, -.20, -.045), (0, -.315, -.085)], [.062, .046, .008], "ottone", 7, M=M)
    for x, y, z in ((-.03, .02, .17), (.02, .03, .18), (.06, .05, .155)):
        Tu(c, [(x * .5, .0, .11), (x, y, z)], [.030, .008], "corvo_2", 5, M=M)
    for s in (-1, 1):                                                       # occhialini tondi
        p = M @ T((s * .062, -.128, .030)) @ Rz(s * 16)
        c.aggiungi(*tornio([(0, .050), (.012, .050)], 14), mat("bianco"), M=p @ Rx(90))
        An(c, 0, -.014, 0, .053, .011, "ottone", 16, 6, M=p)
        lastra(c, ellisse(.020, .024, 9), .013, .006, "inchiostro", False, p @ T((.006, 0, -.006)) @ Rx(90))
        Tu(c, [(s * -.046, -.018, .040 + (.016 if posa == "presenta" else 0)), (s * .046, -.018, .050)], .010, "corvo", 5, False, M=p)
    Tu(c, [(-.016, -.150, .034), (0, -.158, .044), (.016, -.150, .034)], .010, "ottone", 5, False, M=M)
    Tu(c, [(.115, -.10, .030), (.165, -.06, -.06), (.155, -.01, -.16)], .007, "ottone", 5, False, M=M)
    # borsa da esattore a tracolla, con le ricevute che spuntano
    Tu(c, [(.13, -.05, .42), (.05, -.155, .36), (-.08, -.160, .26), (-.165, -.10, .19)], .016, "legno_2", 5, False)
    B(c, -.175, -.15, .150, .220, .100, .165, "legno_3", .022, Ry(4))
    B(c, -.175, -.205, .185, .228, .020, .095, "legno", .008, Ry(4))
    E(c, -.172, -.218, .140, .018, .012, .018, "ottone", seg=7, an=5, cont=False)
    for x, g in ((-.215, -14), (-.150, 10)):
        pannello(c, ret(-.038, .038, 0, .115), -.148, .010, "calce", M=T((x, 0, .205)) @ Ry(g))
    if posa == "scende":
        _ala(c, T((.10, .01, .39)) @ Ry(-26), .92)
        _ala(c, T((-.10, .01, .39)) @ Ry(26) @ Sc(-1, 1, 1), .92)
    else:
        _ala(c, T((-.11, .03, .40)) @ Ry(-62) @ Sc(-1, 1, 1), .62)
        stoffa(c, [(.12, -.03, .40), (.22, -.15, .33), (.245, -.25, .345)], [.060, .058, .038], ["corvo"], .7, 7, 3)
        x, y, z = BIGLIETTO_CORVO                                           # il conto lungo lungo, arrotolato in fondo
        M = T((x, y, z)) @ Ry(5)
        pannello(c, ret(-.120, .120, -.190, .215), .008, .016, "calce", M=M)
        pannello(c, ret(-.120, .120, .150, .215), -.008, .006, "senape_2", False, M=M)
        Tu(c, [(-.125, -.020, -.195), (.125, -.020, -.195)], .030, "calce_2", 7, M=M)
        for s, zz in ((-1, .06), (1, .02)):
            E(c, x - .125, y - .015, z + zz, .026, .020, .026, "corvo_2", seg=6, an=5, cont=False)
    return c.appoggia()


# ---------------------------------------------------------------------------
# Solai: una mattonella larga 1, spessa secondo quello che costa
# ---------------------------------------------------------------------------
SOLAI = {"legno": .15, "cotto": .25, "marmo": .35, "ferro": .20}
# profilo del moncone sinistro, in frazioni: (sporgenza, altezza da 0 a 1); il destro è un altro, così non sembrano lo stesso timbro
_ROTTO = {
    "legno": ([(.10, 0), (.17, .22), (.12, .42), (.235, .62), (.15, .80), (.19, 1)], [(.08, 0), (.20, .25), (.13, .50), (.16, .72), (.25, .90), (.20, 1)]),
    "cotto": ([(.09, 0), (.13, .28), (.10, .45), (.19, .70), (.17, 1)], [(.12, 0), (.09, .30), (.17, .48), (.15, .75), (.22, 1)]),
    "marmo": ([(.06, 0), (.11, .25), (.16, .34), (.14, .62), (.20, .80), (.17, 1)], [(.10, 0), (.07, .30), (.15, .55), (.20, .66), (.18, 1)]),
}


def _mattonella(c, tipo, x0, x1, bordo0=None, bordo1=None):
    """Pezzo di solaio da x0 a x1; bordo0/bordo1 = profilo spezzato a sinistra/destra (x, frazione d'altezza)."""
    h, yb, prof = SOLAI[tipo], PROF / 2, PROF

    def fascia(z0, z1, col, davanti=0.0, cont=True):
        """Strato orizzontale del solaio, col bordo rotto che segue il profilo."""
        def lato(bordo, x):
            if not bordo:
                return [(x, z0), (x, z1)]
            def a(z):
                for (xa, fa), (xb, fb) in zip(bordo, bordo[1:]):
                    if fa * h <= z <= fb * h + 1e-6:
                        t = (z - fa * h) / max(1e-6, (fb - fa) * h)
                        return xa + (xb - xa) * t
                return bordo[-1][0]
            return [(a(z0), z0)] + [(x_, f * h) for x_, f in bordo if z0 < f * h < z1] + [(a(z1), z1)]
        d, s = lato(bordo1, x1), lato(bordo0, x0)
        pannello(c, d + list(reversed(s)), yb, prof + davanti, col, cont)

    if tipo == "legno":                                                     # assito chiaro su un travetto scuro
        fascia(0, .068, "legno_3", -.03)
        fascia(.060, h, "legno", 0)
        for x in (-.17, .17):
            if x0 < x < x1:
                B(c, x, -.0, h, .010, PROF - .02, .006, "legno_3", 0, cont=False)
                B(c, x, -PROF / 2 - .004, .107, .012, .010, .080, "legno_3", 0, cont=False)
        for x in (-.44, .44):
            if x0 < x < x1:
                E(c, x, -PROF / 2, .107, .015, .012, .015, "noce", seg=6, an=4, cont=False)
    elif tipo == "cotto":                                                   # pianelle sopra, mattone forato sotto
        fascia(0, .175, "cotto", 0)
        fascia(.170, h, "cotto_2", .028)
        for x in (-.25, 0, .25):
            if x0 < x < x1:
                B(c, x, .0, h, .014, PROF, .006, "cotto_3", 0, cont=False)
                B(c, x, -PROF / 2 - .029, .212, .014, .010, .070, "cotto_3", 0, cont=False)
        B(c, (x0 + x1) / 2, -PROF / 2 - .003, .165, x1 - x0 - .01, .010, .016, "cotto_3", 0, cont=False) if not (bordo0 or bordo1) else None
    elif tipo == "marmo":                                                   # lastra spessa con la cornice e le vene grigie
        fascia(0, .265, "marmo", 0)
        fascia(.255, h, "marmo", .050)
        H, H2 = ("piano", -PROF / 2), ("piano", -PROF / 2 - .050)
        for pti in ([(-.47, .22), (-.38, .15), (-.30, .17), (-.22, .07), (-.14, .03)], [(-.38, .15), (-.36, .06), (-.31, .02)], [(.47, .07), (.40, .13), (.31, .11), (.24, .20), (.17, .235)], [(.31, .11), (.27, .03)]):
            pti = [p for p in pti if x0 + .02 < p[0] < x1 - .02]
            if len(pti) > 1:
                tratto(c, H, [(p.x, p.z) for p in liscia([(x, 0, z) for x, z in pti], [1] * len(pti), 4)[0]], .008, "vena", .001, lati=4)
        for pti in ([(-.10, .345), (-.04, .30), (.02, .315), (.06, .262)],):
            pti = [p for p in pti if x0 + .02 < p[0] < x1 - .02]
            if len(pti) > 1:
                tratto(c, H2, [(p.x, p.z) for p in liscia([(x, 0, z) for x, z in pti], [1] * len(pti), 4)[0]], .007, "vena", .001, lati=4)
        if not (bordo0 or bordo1):
            for pti in ([(-.40, -.38), (-.20, -.10), (-.24, .12), (-.05, .42)], [(.10, -.44), (.22, -.15), (.40, .02), (.36, .40)]):
                Tu(c, liscia([(x, y, h) for x, y in pti], [1] * len(pti), 4)[0], .008, "vena", 4, False)


def solaio(tipo="legno", stato="intero", lati="sd"):
    """Mattonella intera o spezzata; origine in basso al centro. Spezzata restano due monconi, uno per lato (lati = "sd", "s", "d")."""
    c = Costruttore()
    if tipo == "ferro":
        return _lastra_ferro(c, stato, lati)
    if stato == "intero":
        _mattonella(c, tipo, -.5, .5)
        return c
    a, b = _ROTTO[tipo]
    h = SOLAI[tipo]
    if "s" in lati:
        _mattonella(c, tipo, -.5, -.30, bordo1=[(-.5 + x, f) for x, f in a])
    if "d" in lati:
        _mattonella(c, tipo, .30, .5, bordo0=[(.5 - x, f) for x, f in b])
    if tipo == "legno":                                                     # schegge lunghe che pendono
        for s, x, z, g in ((-1, -.34, .06, 40), (1, .33, .03, -52)):
            if ("s" if s < 0 else "d") in lati:
                B(c, x + s * .02, -.34, z - .035, .030, .05, .17, "legno_2", .004, Ry(g))
    else:                                                                   # ferri dell'armatura che spuntano piegati
        for s, pti in ((-1, [(-.42, -.25, h * .5), (-.29, -.25, h * .5), (-.24, -.25, h * .5 - .075)]), (1, [(.42, -.1, h * .42), (.28, -.1, h * .42), (.245, -.1, h * .42 - .06)])):
            if ("s" if s < 0 else "d") in lati:
                Tu(c, pti, .014, "ferro_3", 5)
    return c


def _lastra_ferro(c, stato, lati):
    """Lastra degli inquilini arrabbiati: bulloni e un biglietto di protesta appiccicato sul bordo."""
    h, y = SOLAI["ferro"], -PROF / 2

    def biglietto(M):
        pannello(c, ret(-.125, .125, -.105, .105), .006, .010, "calce", M=M)
        for z, w in ((.040, .080), (.0, .085), (-.040, .055)):
            B(c, (w - .085), -.007, z, w * 2, .006, .016, "ardesia", 0, cont=False, M=M)
        pannello(c, ret(-.050, .050, .080, .130), -.004, .008, "senape_2", False, M=M)
    if stato == "intero":
        B(c, 0, 0, h / 2, 1.0, PROF, h, "ferro", .018)
        B(c, 0, 0, h + .010, .86, PROF - .16, .030, "ferro_2", .008, cont=False)
        for x in (-.42, .42):
            E(c, x, y - .004, h / 2, .034, .022, .034, "ferro_2", seg=7, an=5, cont=False)
            for yy in (-.36, .36):
                To(c, [(0, .045), (.030, .040), (.034, 0)], "ferro_2", 7, T((x, yy, h)), cont=False)
        biglietto(T((.14, y - .008, .075)) @ Ry(-6))
        return c
    for s in (-1, 1):                                                       # squarciata: i lembi si piegano in giù
        if ("s" if s < 0 else "d") not in lati:
            continue
        pannello(c, [(s * .5, 0), (s * .5, h), (s * .36, h), (s * .27, h - .035), (s * .215, h - .13), (s * .195, -.10), (s * .235, -.02), (s * .29, .0), (s * .36, 0)], PROF / 2, PROF, "ferro")
        E(c, s * .43, y - .004, h / 2, .034, .022, .034, "ferro_2", seg=7, an=5, cont=False)
        for yy in (-.36, .36):
            To(c, [(0, .045), (.030, .040), (.034, 0)], "ferro_2", 7, T((s * .42, yy, h)), cont=False)
    if "s" in lati:
        biglietto(T((-.31, y - .016, -.060)) @ Ry(16) @ Sc(.9, 1, .9))
    return c


def scheggia(n=0):
    """Sei calcinacci da far volare: due cotti, legno, marmo, calce con un pezzo di carta da parati, mattone di cantina."""
    c = Costruttore()
    if n == 0:
        pannello(c, [(-.12, -.06), (.02, -.10), (.13, -.02), (.08, .09), (-.05, .07)], .07, .14, "cotto")
        pannello(c, [(-.115, .0), (-.05, .065), (.08, .085), (.128, -.015), (.06, .02), (-.03, .0)], -.070, .012, "cotto_2", False)
    elif n == 1:
        pannello(c, [(-.08, -.07), (.07, -.06), (.05, .08), (-.03, .05)], .05, .10, "cotto_2")
    elif n == 2:
        pannello(c, [(-.19, -.035), (.10, -.045), (.20, -.005), (.12, .010), (.17, .040), (-.10, .045), (-.14, .012)], .04, .08, "legno", M=Ry(-12))
        B(c, 0, -.042, .005, .20, .008, .010, "legno_3", 0, R=Ry(-12), cont=False)
    elif n == 3:
        pannello(c, [(-.13, -.08), (.06, -.11), (.14, .0), (.03, .11), (-.10, .07)], .08, .16, "marmo")
        tratto(c, ("piano", -.08), [(-.09, -.03), (-.02, .02), (.04, .0), (.09, .035)], .009, "vena", .001)
    elif n == 4:
        pannello(c, [(-.12, -.04), (-.02, -.11), (.11, -.06), (.10, .07), (-.04, .11)], .045, .09, "calce")
        pannello(c, [(-.085, -.025), (-.01, -.075), (.08, -.04), (.07, .045), (-.025, .075)], -.045, .012, "celeste", False)
    else:
        B(c, 0, 0, 0, .17, .11, .10, "cantina_2", .018, Ry(20))
        B(c, .075, .0, .045, .07, .09, .06, "cantina_3", .016, Ry(50))
    return c.appoggia()


# ---------------------------------------------------------------------------
# Mobili: larghi al massimo una mattonella
# ---------------------------------------------------------------------------
MOBILI = ["pianoforte", "armadio", "stufa", "letto-molle-teso", "letto-molle-compresso", "vasca-piena", "vasca-rotta", "lampadario", "acquario", "credenza"]
ALTO_LAMPADARIO = .92


def pianoforte():
    c = Costruttore()
    B(c, 0, .08, .50, .96, .30, .94, "verde", .025)
    B(c, 0, .06, .985, 1.02, .38, .050, "verde_3", .016)
    B(c, 0, -.10, .405, .98, .26, .090, "verde", .020)                      # mensola della tastiera
    B(c, 0, -.120, .462, .84, .20, .030, "calce", .006)
    for i in range(1, 12):
        B(c, -.42 + .07 * i, -.222, .458, .007, .008, .036, "ardesia", 0, cont=False)
    for i in (1, 2, 4, 5, 6, 8, 9, 11):
        B(c, -.42 + .07 * i, -.090, .486, .034, .120, .026, "inchiostro", 0, cont=False)
    for s in (-1, 1):
        B(c, s * .455, -.120, .470, .070, .235, .085, "verde_3", .016)
        To(c, [(0, .050), (.03, .050), (.06, .032), (.22, .030), (.30, .046), (.36, .046)], "verde_3", 8, T((s * .42, -.170, .0)))
        B(c, s * .30, -.074, .72, .26, .016, .30, "verde_2", .010, cont=False)
        Tu(c, [(s * .385, -.07, .74), (s * .385, -.15, .72), (s * .385, -.16, .77)], .012, "ottone", 5, False)      # candelieri
        To(c, [(0, .038), (.016, .038)], "ottone", 8, T((s * .385, -.16, .765)), cont=False)
        To(c, [(0, .018), (.085, .018)], "calce", 6, T((s * .385, -.16, .780)))
        E(c, s * .385, -.16, .892, .014, .014, .026, luminoso("brace", 1.2), seg=6, an=5, cont=False)
    pannello(c, ret(-.155, -.006, .55, .765), -.100, .014, "calce", M=Rx(0))
    pannello(c, ret(.006, .155, .55, .765), -.100, .014, "calce")
    for s in (-1, 1):
        for i in range(3):
            B(c, s * .082, -.118, .595 + .055 * i, .110, .006, .010, "ardesia_2", 0, cont=False)
    B(c, 0, -.115, .545, .36, .060, .020, "ottone", .006, cont=False)
    for x in (-.06, .06):                                                   # pedali
        B(c, x, -.120, .035, .050, .12, .020, "ottone", .006, cont=False)
    B(c, 0, .08, .030, .98, .33, .060, "verde_3", .014)
    return c.appoggia()


def armadio():
    c = Costruttore()
    B(c, 0, .06, .53, .80, .34, .84, "senape", .022)
    B(c, 0, .05, .965, .90, .42, .060, "senape_s", .018)
    B(c, 0, .05, .100, .86, .39, .070, "senape_s", .016)
    for s in (-1, 1):
        B(c, s * .192, -.118, .535, .355, .022, .73, "senape_2", .012, cont=False)
        for z, h in ((.70, .32), (.335, .22)):
            B(c, s * .192, -.131, z, .25, .016, h, "senape_s", .006, cont=False)
            B(c, s * .192, -.138, z, .21, .016, h - .045, "senape", .006, cont=False)
        E(c, s * .040, -.150, .50, .021, .021, .021, "ottone_2", seg=7, an=5, cont=False)
        E(c, s * .34, -.08, .035, .055, .055, .045, "senape_s", seg=8, an=5)
    B(c, 0, -.131, .535, .012, .010, .74, "noce", 0, cont=False)
    To(c, [(0, .14), (.10, .145), (.11, .155), (.145, .155), (.15, .14)], lambda j, i: "celeste" if j < 2 else "calce", 12, T((.16, .05, .99)))      # cappelliera
    B(c, -.20, .05, 1.030, .30, .20, .085, "legno_3", .016)                 # valigia
    for x in (-.29, -.11):
        B(c, x, .05, 1.030, .026, .212, .092, "noce", .004, cont=False)
    return c.appoggia()


def stufa():
    c = Costruttore()
    for s in (-1, 1):
        for y in (-.10, .14):
            stoffa(c, [(s * .15, y, .17), (s * .22, y * 1.2, .10), (s * .20, y * 1.2, .02)], [.035, .030, .038], ["ghisa"], 1, 6, 2)
    To(c, [(.13, .14), (.16, .225), (.28, .27), (.44, .265), (.56, .205), (.60, .225), (.635, .225), (.65, .13)], lambda j, i: "ghisa_2" if j in (1, 4, 5) else "ghisa", 14, T((0, .03, 0)))
    To(c, [(0, .075), (.18, .070), (.19, .088), (.22, .088), (.23, .070), (.36, .070)], "ghisa_2", 9, T((.0, .07, .64)))
    M = T((0, -.235, .345))
    pannello(c, arrotondato(.27, .21, .05), .03, .040, "ghisa_2", M=M)
    pannello(c, arrotondato(.20, .14, .04), -.012, .010, luminoso("brace", 1.3), False, M=M)
    for x in (-.05, 0, .05):
        B(c, x, -.028, 0, .016, .014, .15, "ghisa", 0, M=M, cont=False)
    E(c, .155, -.05, 0, .018, .022, .030, "ottone", seg=7, an=5, M=M, cont=False)
    B(c, 0, -.20, .205, .22, .10, .022, "ghisa_2", .006)
    K = T((-.125, -.10, .655))                                              # bollitore
    To(c, [(0, .070), (.03, .090), (.09, .078), (.12, .040), (.125, 0)], "ottone", 10, K)
    Tu(c, [(-.06, 0, .05), (-.13, -.01, .08), (-.155, -.01, .125)], [.026, .020, .016], "ottone", 6, M=K)
    Tu(c, [(.0 + .075 * math.cos(rad(a)), 0, .10 + .085 * math.sin(rad(a))) for a in (10, 50, 90, 130, 170)], .012, "noce", 5, M=K)
    return c.appoggia()


def _molla(c, x, y, z0, z1, giri=3, R=.060, r=.016):
    n = giri * 8
    Tu(c, [(x + R * math.cos(2 * math.pi * i / 8), y + R * math.sin(2 * math.pi * i / 8), z0 + (z1 - z0) * i / n) for i in range(n + 1)], r, "ferro_2", 4)


def letto_molle(stato="teso"):
    """Letto vuoto a molle: teso (pronto a lanciare) | compresso (schiacciato dal peso)."""
    c = Costruttore()
    z = .40 if stato == "teso" else .215
    for s, alto in ((-1, .74), (1, .56)):
        for y in (-.24, .26):
            Tu(c, [(s * .455, y, 0), (s * .455, y, alto)], .026, "ottone", 7)
            E(c, s * .455, y, alto + .02, .040, .040, .040, "ottone", seg=8, an=6)
        Tu(c, [(s * .455, -.24, alto - .10), (s * .455, .26, alto - .10)], .020, "ottone", 6)
        Tu(c, [(s * .455, .01, alto - .10), (s * .455, .01, .14)], .016, "ottone", 5)
    for y in (-.24, .26):
        Tu(c, [(-.455, y, .11), (.455, y, .11)], .024, "ottone_2", 6)
    for x in (-.30, 0, .30):
        _molla(c, x, -.15, .12, z - .02, 3 if stato == "teso" else 2, R=.068 if stato == "teso" else .088)
    B(c, 0, .12, (.12 + z) / 2, .74, .10, z - .14, "ardesia", 0, cont=False)
    righe = ["calce", "celeste"]
    def mat_z(x):                                                           # il materasso si imbarca se è compresso
        return z + (.055 if stato == "teso" else -.055) * (1 - (x / .42) ** 2)
    pti = [-.42 + .84 * i / 12 for i in range(13)]
    for i in range(12):
        a, b = pti[i], pti[i + 1]
        za, zb = mat_z(a), mat_z(b)
        pannello(c, [(a, za), (b + .001, zb), (b + .001, zb + .13), (a, za + .13)], .24, .50, righe[i % 2], False)
    guscio = [(x, mat_z(x)) for x in pti] + [(x, mat_z(x) + .13) for x in reversed(pti)]
    pannello(c, [(x * .999, zz * .999 + .0005) for x, zz in guscio], .238, .496, "calce")
    E(c, -.29, 0, mat_z(-.29) + .165, .115, .18, .055, "calce", seg=9, an=6, R=Ry(-10 if stato != "teso" else 6))
    if stato == "teso":
        for x in (-.02, .20):                                               # due guizzi: qui si salta
            pannello(c, [(x - .05, .70), (x, .76), (x + .05, .70), (x + .05, .74), (x, .80), (x - .05, .74)], -.10, .02, "senape_2")
    return c.appoggia()


def vasca(stato="piena"):
    """Vasca coi piedini: piena (con la schiuma) | rotta (spaccata in due, l'acqua esce)."""
    c = Costruttore()
    prof = [(-.44, .58), (-.46, .47), (-.42, .28), (-.30, .15), (.30, .15), (.40, .26), (.44, .42), (.46, .52)]
    if stato == "piena":
        pannello(c, prof, .24, .48, "calce")
        pannello(c, [(x * .98, z * .985) for x, z in prof][1:-1], -.236, .012, "celeste", False)
        Tu(c, [(-.47, -.23, .59), (-.30, -.245, .545), (.30, -.245, .52), (.49, -.23, .535)], .032, "calce", 7)
        Tu(c, [(-.47, .23, .59), (-.30, .245, .545), (.30, .245, .52), (.49, .23, .535)], .032, "calce", 7)
        lastra(c, ret(-.43, .44, -.21, .21), .515, .02, "acqua", False)
        for x, y, z, r in ((-.24, -.07, .575, .095), (-.08, -.10, .575, .11), (.08, -.06, .570, .10), (.24, -.10, .560, .085), (0, .05, .60, .10), (-.16, .06, .60, .09), (.18, .06, .590, .09)):
            E(c, x, y, z, r, r * .9, r * .85, "schiuma", seg=8, an=6)
        E(c, .335, -.08, .585, .062, .05, .045, "senape_2", seg=8, an=6)      # paperella
        E(c, .365, -.09, .645, .038, .036, .036, "senape_2", seg=8, an=6)
        Tu(c, [(.395, -.10, .640), (.430, -.11, .636)], [.016, .008], "brace", 5, False)
        Tu(c, [(-.49, .05, .36), (-.49, .05, .74), (-.44, .03, .80), (-.35, .0, .80), (-.335, .0, .745)], .022, "ottone", 6)
        for s in (-1, 1):
            stoffa(c, [(s * .30, -.17, .20), (s * .37, -.20, .10), (s * .33, -.20, .02)], [.045, .032, .045], ["ottone"], 1, 6, 2)
            stoffa(c, [(s * .30, .17, .20), (s * .37, .18, .10), (s * .33, .18, .02)], [.045, .032, .045], ["ottone"], 1, 6, 2)
        return c.appoggia()
    for s, g, dx in ((-1, -11, -.05), (1, 13, .06)):                          # le due metà si aprono
        M = T((dx, 0, .0)) @ attorno((s * .30, 0, .05), Ry(g))
        meta = [(-.44, .58), (-.46, .47), (-.42, .28), (-.30, .15), (-.05, .15), (.01, .24), (-.07, .31), (.0, .40), (-.06, .53)]
        if s > 0:
            meta = [(.46, .52), (.44, .42), (.40, .26), (.30, .15), (.05, .15), (-.01, .26), (.06, .33), (-.01, .42), (.03, .52)]
        pannello(c, meta, .24, .48, "calce", M=M)
        pannello(c, [(x * .96 if abs(x) > .1 else x, z * .97) for x, z in meta][1:-1], -.236, .012, "celeste", False, M=M)
        fine = -.06 if s < 0 else .03
        for y in (-.24, .24):
            Tu(c, [(s * .48, y, .585 if s < 0 else .53), (fine, y, .54)], .032, "calce", 7, M=M)
        stoffa(c, [M @ Vector(p) for p in ((s * .30, -.17, .20), (s * .37, -.20, .10), (s * .33, -.20, .02))], [.045, .032, .045], ["ottone"], 1, 6, 2)
    lastra(c, [(.56 * math.cos(rad(a)) * (1 + .10 * math.sin(3 * rad(a))), -.08 + .32 * math.sin(rad(a)) * (1 + .12 * math.cos(2 * rad(a)))) for a in range(0, 360, 18)], 0, .020, "acqua", True)
    stoffa(c, [(.0, .0, .30), (.01, -.12, .22), (.02, -.24, .09), (.03, -.33, .02)], [.11, .12, .13, .17], ["acqua_2"], .6, 9, 3)
    for x, y, z, r in ((-.16, -.26, .05, .060), (.18, -.28, .05, .066), (.06, -.34, .05, .050), (.32, -.20, .04, .045)):
        E(c, x, y, z, r, r * .9, r * .8, "schiuma", seg=8, an=6)
    for x, z, r in ((-.14, .76, .030), (.03, .84, .036), (.17, .74, .026)):
        To(c, [(-r, .0), (-r * .5, r * .9), (r * .2, r * .8), (r * 2, 0)], "acqua", 8, T((x, -.1, z)))
    return c.appoggia()


def lampadario():
    """Lampadario d'ottone e gocce: l'origine è la punta in basso, il gancio sta a ALTO_LAMPADARIO."""
    c = Costruttore()
    Tu(c, [(0, 0, .55), (0, 0, .86)], .014, "ottone_2", 6)
    for z in (.66, .74, .82):
        E(c, 0, 0, z, .024, .024, .030, "ottone", seg=6, an=5, cont=False)
    To(c, [(.86, .030), (.89, .085), (.92, .090)], "ottone", 10)
    To(c, [(.13, 0), (.17, .045), (.22, .060), (.27, .035), (.34, .050), (.44, .095), (.50, .070), (.56, .020)], "ottone", 10)
    To(c, [(0, 0), (.055, .036), (.13, .004)], "celeste_2", 6)
    for i in range(6):
        a = rad(60 * i + 30)
        u, w = math.cos(a), math.sin(a)
        p = lambda r, z: (r * u, r * w, z)
        stoffa(c, [p(.05, .30), p(.20, .20), p(.36, .26), p(.38, .36)], [.018, .018, .016, .016], ["ottone"], 1, 5, 3)
        To(c, [(0, .050), (.018, .056)], "ottone", 8, T(p(.38, .355)), cont=False)
        To(c, [(0, .024), (.11, .024)], "calce", 6, T(p(.38, .372)))
        E(c, *p(.38, .515), .022, .022, .038, luminoso("brace", 1.4), seg=6, an=5, cont=False)
        To(c, [(-.085, 0), (-.045, .024), (0, .004)], "celeste_2", 5, T(p(.30, .215)))
    return c


def acquario():
    c = Costruttore()
    for s in (-1, 1):
        for y in (-.15, .15):
            Tu(c, [(s * .36, y, 0), (s * .33, y, .32)], [.022, .030], "noce", 6)
    B(c, 0, 0, .335, .84, .42, .055, "legno_3", .012)
    B(c, 0, .0, .400, .80, .38, .070, "senape_2", .008, cont=False)         # sabbia
    B(c, 0, .03, .625, .80, .32, .400, "celeste_3", .010)
    pannello(c, ret(-.385, .385, .435, .775), -.132, .004, luminoso("acqua", .22), False)
    for s in (-1, 1):
        B(c, s * .402, -.02, .625, .030, .40, .46, "ferro_3", .006)
    B(c, 0, -.02, .855, .86, .42, .050, "ferro_3", .010)
    B(c, 0, -.19, .385, .84, .030, .040, "ferro_3", .006)
    for x, h in ((-.30, .26), (-.235, .19), (.32, .22)):
        foglio(c, [[(x - .022 + .025 * math.sin(i * 1.5), -.160, .43 + h * i / 5), (x + .022 + .025 * math.sin(i * 1.5), -.160, .43 + h * i / 5)] for i in range(6)], .012, "foglia", "foglia", cont=False)
    for x, z, k, g, col in ((-.06, .665, 1.0, 1, "pesce"), (.17, .555, .8, -1, "senape")):
        M = T((x, -.165, z)) @ Sc(g * k, k, k)
        E(c, 0, 0, 0, .105, .035, .070, col, seg=9, an=6, M=M)
        pannello(c, [(-.085, 0), (-.165, .060), (-.145, 0), (-.165, -.060)], .012, .024, col, M=M)
        pannello(c, [(-.03, .055), (.045, .060), (-.02, .105)], .010, .018, col, False, M=M)
        B(c, .015, -.034, 0, .022, .010, .105, "calce", 0, cont=False, M=M)
        lastra(c, ellisse(.020, .020, 8), 0, .004, "bianco", False, M @ T((.062, -.032, .014)) @ Rx(90))
        lastra(c, ellisse(.011, .011, 7), 0, .004, "inchiostro", False, M @ T((.066, -.037, .014)) @ Rx(90))
    for x, z, r in ((.06, .73, .014), (.075, .685, .010), (.05, .765, .010)):
        E(c, x, -.16, z, r, r * .5, r, "bianco", seg=6, an=5, cont=False)
    return c.appoggia()


def credenza():
    c = Costruttore()
    B(c, 0, .05, .25, .90, .36, .44, "legno", .018)
    B(c, 0, .03, .490, .98, .44, .045, "legno_3", .012)
    for s in (-1, 1):
        B(c, s * .215, -.138, .235, .39, .022, .34, "legno_2", .010, cont=False)
        B(c, s * .215, -.151, .235, .28, .014, .23, "legno", .006, cont=False)
        E(c, s * .050, -.170, .27, .020, .020, .020, "ottone", seg=7, an=5, cont=False)
        B(c, s * .425, .10, .74, .050, .20, .46, "legno", .010)
        B(c, s * .40, .05, .025, .09, .30, .050, "legno_3", .010)
    B(c, 0, .19, .74, .84, .020, .46, "calce_3", 0, cont=False)
    B(c, 0, .09, .975, .98, .26, .050, "legno_3", .012)
    B(c, 0, .10, .730, .84, .18, .030, "legno_3", .006)
    for z, col in ((.845, "calce"), (.610, "calce")):                       # piatti in piedi
        for i, x in enumerate((-.265, 0, .265)):
            M = T((x, .06, z)) @ Rx(90)
            To(c, [(0, .060), (.018, .105), (.026, .105)], col, 14, M)
            lastra(c, ellisse(.080, .080, 14), .024, .008, "celeste" if (i + (z > .7)) % 2 else "verde_4", False, M)
            lastra(c, ellisse(.050, .050, 12), .030, .008, "calce", False, M)
    To(c, [(0, .05), (.03, .075), (.09, .070), (.12, .035), (.125, 0)], "celeste", 10, T((-.30, -.06, .512)))
    Tu(c, [(-.235, -.06, .56), (-.185, -.06, .60)], [.016, .010], "celeste", 5, False)
    return c.appoggia()


def mobile(nome):
    """Uno dei mobili di MOBILI."""
    if nome.startswith("letto-molle"):
        return letto_molle(nome.split("-")[-1])
    if nome.startswith("vasca"):
        return vasca(nome.split("-")[-1])
    return {"pianoforte": pianoforte, "armadio": armadio, "stufa": stufa, "lampadario": lampadario, "acquario": acquario, "credenza": credenza}[nome]()


# ---------------------------------------------------------------------------
# Chi dorme e chi ascolta
# ---------------------------------------------------------------------------
DORMIENTI = ["bigodini", "berretto", "cane", "neonato", "baffi", "gemelli"]


def _faccia(c, H, z, d, k, faccia, M, pelle, occhio_solo=1, bocca_z=-.075):
    """dorme: occhi chiusi e boccuccia; occhio: ne apre uno, seccato."""
    for s in (-1, 1):
        x = H[1] + s * d
        if faccia == "dorme" or s != occhio_solo:
            tratto(c, H, arco(x, z + .014 * k, .046 * k, .036 * k, 200, 340, 6), .0120 * k, h=.009, M=M)
        else:
            decal(c, H, ellisse(.052 * k, .058 * k, 12), x, z, "bianco", .009, M=M)
            decal(c, H, ellisse(.025 * k, .030 * k, 10), x - .010 * k, z - .006 * k, "inchiostro", .015, M=M)
            decal(c, H, [(-.060 * k, .010 * k), (.060 * k, .010 * k), (.052 * k, .046 * k), (.02 * k, .066 * k), (-.02 * k, .066 * k), (-.052 * k, .046 * k)], x, z + .006 * k, pelle, .022, M=M)
            tratto(c, H, [(x - .060 * k, z + .094 * k), (x + .050 * k, z + .070 * k)], .012 * k, h=.012, M=M)
    if bocca_z is not None:
        if faccia == "dorme":
            bocca(c, H, H[1] + .010, H[3] + bocca_z, .95 * k, "o", M)
        else:
            bocca(c, H, H[1], H[3] + bocca_z, .85 * k, "broncio", M)


def _capo(c, chi, faccia, M):
    """Testa di chi dorme, rivolta a -Y, centro nell'origine di M."""
    H = ("sfera", 0, 0, 0, .185, .165, .175)
    if chi == "gemelli":
        for s, col in ((-1, "capelli_2"), (1, "capelli_2")):
            N = M @ T((s * .128 + .03, -.01 * s, .012 * s)) @ Ry(s * -7) @ Sc(.74, .78, .80)
            E(c, 0, 0, 0, .185, .165, .175, "pelle_3", seg=12, an=9, M=N)
            To(c, [(.015, .178), (.03, .196), (.11, .170), (.175, .09), (.195, 0)], col, 11, N @ T((0, .030, .015)) @ Rx(-18))
            _faccia(c, H, .0, .078, 1.2, "dorme" if (faccia == "dorme" or s < 0) else "occhio", N, "pelle_3", 1, -.090)
            guance(c, H, 0, -.055, .115, 1.3, M=N)
        return
    if chi == "cane":
        E(c, 0, 0, 0, .180, .165, .165, "cane", seg=13, an=9, M=M)
        E(c, 0, -.125, -.050, .105, .095, .075, "calce", seg=10, an=7, M=M)
        E(c, 0, -.212, -.015, .042, .026, .030, "inchiostro", seg=8, an=6, cont=False, M=M)
        for s in (-1, 1):
            stoffa(c, [M @ Vector(p) for p in ((s * .125, .0, .125), (s * .225, -.02, .07), (s * .235, -.05, -.06))], [.050, .070, .045], ["cane_2"], .5, 7, 3)
        decal(c, H, ellisse(.062, .070, 11), .080, .045, "cane_2", .005, M=M)
        _faccia(c, H, .045, .080, 1.15, faccia, M, "cane", 1, None)
        if faccia == "dorme":                                               # lingua di fuori
            stoffa(c, [M @ Vector(p) for p in ((.045, -.190, -.085), (.055, -.215, -.125), (.060, -.205, -.160))], [.026, .030, .022], ["lingua"], .5, 7, 2)
        else:
            Tu(c, [(-.06, -.205, -.088), (0, -.222, -.072), (.06, -.205, -.088)], .010, "inchiostro", 5, False, M)
        return
    k = .86 if chi == "neonato" else 1.0
    M = M @ Sc(k, k, k)
    pelle = {"bigodini": "pelle", "berretto": "pelle_2", "neonato": "pelle_3", "baffi": "pelle"}[chi]
    E(c, 0, 0, 0, .185, .165, .175, pelle, seg=14, an=10, M=M)
    for s in (-1, 1):
        E(c, s * .182, .01, -.010, .030, .024, .040, pelle, seg=7, an=5, M=M)
    if chi != "neonato":
        E(c, 0, -.170, -.022, .036, .032, .032, "guancia", seg=8, an=6, cont=False, M=M)
    guance(c, H, 0, -.055, .115, 1.15, M=M)
    _faccia(c, H, .022, .078, 1.15, faccia, M, pelle, 1, None if chi in ("baffi", "neonato") else -.090)
    if chi == "bigodini":
        E(c, 0, .035, .050, .192, .155, .160, "lilla", seg=12, an=9, M=M)
        for x, z, g, y in ((-.150, .115, 58, -.03), (-.055, .175, 18, -.06), (.055, .175, -18, -.06), (.150, .115, -58, -.03), (0, .225, 0, .05), (-.11, .205, 35, .06), (.11, .205, -35, .06)):
            N = M @ T((x, y, z)) @ Ry(90 - g)
            To(c, [(-.050, .030), (-.046, .044), (.046, .044), (.050, .030)], "celeste" if int(x * 100) % 2 == 0 else "senape_3", 8, N)
    elif chi == "berretto":
        N = M @ T((0, .02, .045)) @ Rx(-10)
        To(c, [(.02, .185), (.03, .203), (.075, .203), (.085, .180)], "calce", 12, N)
        p = [N @ Vector(q) for q in ((0, 0, .07), (.01, .0, .17), (.10, -.01, .255), (.22, -.03, .215), (.285, -.05, .10))]
        stoffa(c, p, [.172, .140, .085, .050, .022], ["celeste", "calce"], 1, 10, 3, 2)
        E(c, *p[-1], .050, .050, .050, "senape_2", seg=8, an=6)
    elif chi == "neonato":
        stoffa(c, [M @ Vector(p) for p in ((0, -.06, .165), (.035, -.09, .215), (.01, -.10, .245), (-.025, -.09, .220))], [.022, .020, .018, .008], ["capelli_2"], 1, 6, 3)
        N = M @ T((0, -.168, -.072))                                        # ciuccio
        lastra(c, ellisse(.066, .046, 12), 0, .018, "verde_4", True, N @ Rx(90))
        An(c, 0, -.030, -.020, .032, .009, "senape", 12, 5, M=N, cont=False)
        E(c, 0, -.020, 0, .020, .020, .020, "senape", seg=7, an=5, cont=False, M=N)
    else:                                                                   # pelata e gran baffi grigi
        for s in (-1, 1):
            stoffa(c, [M @ Vector(p) for p in ((s * .010, -.178, -.062), (s * .075, -.180, -.085), (s * .150, -.140, -.075), (s * .190, -.120, -.030))], [.034, .040, .026, .008], ["grigio"], .9, 7, 3)
            E(c, s * .165, .045, .010, .046, .075, .070, "grigio", seg=8, an=6, M=M)
            tratto(c, H, [(s * .045, .098), (s * .085, .108), (s * .120, .092)], .016, "grigio", .012, M)


def dormiente(chi="bigodini", faccia="dorme"):
    """Letto occupato: coperta rosso mattone, sempre; sotto il corpo è uguale per tutti, cambia la testa."""
    c = Costruttore()
    for s, alto in ((-1, .60), (1, .40)):
        B(c, s * .470, .02, alto / 2 + .03, .060, .56, alto, "noce", .016)
        B(c, s * .470, .02, alto + .045, .085, .60, .045, "noce_2", .014)
        for y in (-.24, .28):
            B(c, s * .470, y, .03, .075, .075, .060, "noce_2", .010)
    B(c, 0, .02, .165, .90, .50, .100, "noce", .010)
    B(c, 0, .01, .265, .88, .54, .130, "calce", .030)
    E(c, -.275, .03, .375, .190, .235, .085, "calce", seg=11, an=7, R=Ry(-8))             # cuscino
    # la coperta: cade dal materasso e copre la pancia e i piedi
    griglia = []
    for i in range(10):
        x = -.085 + .525 * i / 9
        gonfio = .135 * math.exp(-((x - .08) / .17) ** 2) + (.110 * math.exp(-((x - .375) / .062) ** 2))
        riga = []
        for y, z in ((-.295, .135), (-.305, .27), (-.255, .345 + gonfio * .45), (-.12, .360 + gonfio), (.02, .365 + gonfio * 1.05), (.16, .360 + gonfio * .9), (.27, .340 + gonfio * .3)):
            riga.append((x, y - (.010 * math.sin(x * 34) if z < .3 else 0), z + (.008 * math.sin(x * 22) if z < .2 else 0)))
        griglia.append(riga)
    foglio(c, griglia, .030, "mattone", "mattone")
    for i in (3, 6):                                                        # due righe di cucitura, tono su tono
        Tu(c, [(p[0], p[1] - .012, p[2] + .016) for p in griglia[i][:6]], .008, "cotto_2", 4, False)
    foglio(c, [[(x, y - .030, z + .022) for _, y, z in griglia[0][1:-1]] for x in (-.135, -.060, .012)], .030, "calce", "calce")                      # risvolto del lenzuolo
    if chi != "cane":
        for x in (-.03, .10):
            E(c, x, -.265, .405, .044, .036, .032, {"berretto": "pelle_2", "neonato": "pelle_3"}.get(chi, "pelle"), seg=8, an=6)
    else:
        for x in (-.03, .09):
            E(c, x, -.265, .405, .050, .048, .034, "cane", seg=8, an=6)
    _capo(c, chi, faccia, T((-.265, -.075, .530)) @ Ry(-13) @ Rx(-6))
    return c.appoggia()


def _campanella(c, M, viva=True):
    """Campanella appesa: il gancio sta nell'origine di M."""
    col, sc = ("ottone", "ottone_2") if viva else ("grigio", "grigio_2")
    An(c, 0, 0, -.020, .020, .008, "ferro_3", 8, 5, M=M, cont=False)
    N = M if viva else M @ Ry(24)
    To(c, [(-.205, .082), (-.190, .088), (-.155, .066), (-.085, .052), (-.050, .030), (-.038, 0)], lambda j, i: sc if j == 0 else col, 10, N)
    E(c, 0, 0, -.212, .020, .020, .022, "noce", seg=7, an=5, cont=False, M=N)
    if not viva:                                                            # muta: un nastro la lega
        Tu(c, [(-.060, -.062, -.130), (0, -.080, -.125), (.060, -.062, -.130)], .014, "ardesia_2", 5, False, M=N)


def campanelle(n=5, rimaste=5):
    """L'asse della portinaia: n campanelle (4, 5 o 7), suonano ancora solo le prime «rimaste»."""
    c = Costruttore()
    w = .235 * n + .10
    B(c, 0, .02, .330, w, .055, .090, "legno", .016)
    B(c, 0, -.010, .330, w - .07, .010, .012, "legno_3", 0, cont=False)
    for s in (-1, 1):
        E(c, s * w / 2, .02, .330, .035, .045, .060, "verde", seg=8, an=6)
    for i in range(n):
        _campanella(c, T(((i - (n - 1) / 2) * .235, -.030, .290)), i < rimaste)
    return c.appoggia()


def portinaia(posa="ascolta"):
    """Portinaia tonda col grembiule a quadretti celesti. ascolta (mano all'orecchio) | indica (fuori, a destra)."""
    c = Costruttore()
    ind = posa == "indica"
    for s in (-1, 1):
        Tu(c, [(s * .10, 0, .05), (s * .10, 0, .18)], .060, "pelle", 8)
        E(c, s * .11, -.045, .050, .078, .110, .050, "celeste_3", seg=9, an=6)
        E(c, s * .11, -.135, .075, .034, .030, .030, "calce", seg=7, an=5, cont=False)
    corpo = [(.13, .26), (.16, .315), (.32, .335), (.46, .300), (.60, .215), (.68, .13)]
    To(c, corpo, "panno", 14, Sc(1, .90, 1))
    H = ("sfera", 0, 0, .33, .345, .312, .33)
    griglia = [[tuple(sup(H, x * (1.0 if z < .5 else .8), z, .022)) for z in (.150, .202, .254, .306, .358, .410, .462, .510)] for x in (-.216, -.162, -.108, -.054, 0, .054, .108, .162, .216)]
    foglio(c, griglia, .022, lambda i, j: "calce" if (i + j) % 2 else ("celeste" if i % 2 else "celeste_3"), "calce")
    Tu(c, [tuple(sup(H, x, .515, .020)) for x in (-.27, -.16, 0, .16, .27)], .022, "calce", 6)
    for s in (-1, 1):
        Tu(c, [tuple(sup(H, s * .14, .51, .020)), (s * .135, -.155, .60), (s * .12, -.06, .69)], .020, "calce", 5)
    B(c, .11, -.318, .30, .13, .030, .11, "calce", .014, R=Rz(20) @ Rx(-4))
    giro = Ry(-4) @ Rz(14) if ind else Ry(13) @ Rz(-10)
    M = T((0, -.02, .70)) @ giro @ T((0, 0, .165))
    To(c, [(-.215, .125), (-.19, .145), (-.165, .145), (-.14, .11)], "calce", 12, M)
    TH = ("sfera", 0, 0, 0, .205, .185, .190)
    E(c, 0, .050, .045, .220, .170, .185, "grigio", seg=10, an=8, M=M)
    E(c, 0, .040, .250, .105, .095, .085, "grigio", seg=10, an=7, M=M)       # crocchia
    An(c, 0, .040, .185, .080, .016, "senape", 12, 5, M=M @ T((0, .0, 0)) @ attorno((0, .04, .185), Rx(90)), cont=False)
    E(c, 0, 0, 0, .205, .185, .190, "pelle", seg=12, an=9, M=M)
    for s in (-1, 1):
        E(c, s * .205, .010, -.010, .034, .026, .046, "pelle", seg=7, an=5, M=M)
        E(c, s * .210, -.010, -.070, .016, .016, .020, "ottone", seg=6, an=5, cont=False, M=M)
        E(c, s * .105, -.100, .140, .105, .055, .048, "grigio", seg=9, an=6, R=Ry(s * 26), M=M)          # frangia
    E(c, 0, -.195, -.030, .042, .036, .036, "guancia", seg=8, an=6, cont=False, M=M)
    guance(c, TH, 0, -.065, .125, 1.25, M=M)
    if ind:
        occhi(c, TH, 0, .030, .080, 1.10, "cattivi", M, guarda=(.010, 0))
        bocca(c, TH, 0, -.118, 1.15, "broncio", M)
    else:
        occhi(c, TH, 0, .025, .080, 1.15, "aperti", M, guarda=(.014, .012))
        bocca(c, TH, 0, -.105, 1.2, "o", M)
        for s, dz in ((-1, .0), (1, .018)):
            tratto(c, TH, [(s * .045, .100 + dz), (s * .085, .114 + dz), (s * .125, .098 + dz)], .013, "grigio_2", .014, M)
    m, p = ["panno"], "pelle"
    if ind:
        braccio(c, [(.20, -.02, .59), (.38, -.06, .60), (.53, -.10, .64)], m, p, .062, .064, polso="calce")
        Tu(c, [(.55, -.105, .645), (.680, -.120, .680)], [.030, .024], p, 6)
        braccio(c, [(-.20, -.02, .59), (-.40, -.04, .47), (-.30, -.17, .36)], m, p, .062, .064, polso="calce")
    else:
        o = M @ Vector((.285, -.050, .005))
        braccio(c, [(.20, -.02, .59), (.42, -.10, .62), tuple(o)], m, p, .060, .062, polso="calce")
        for i, g in enumerate((-28, -4, 20)):                               # la mano a conchetta dietro l'orecchio
            d = Vector((math.sin(rad(g - 25)), 0, math.cos(rad(g - 25))))
            Tu(c, [o, o + d * .100], [.024, .019], p, 6)
        braccio(c, [(-.20, -.02, .59), (-.39, -.06, .46), (-.24, -.27, .40)], m, p, .060, .062, polso="calce")
    return c.appoggia()


# ---------------------------------------------------------------------------
# Il palazzo in spaccato
# ---------------------------------------------------------------------------
ZONE = ["attico", "appartamenti", "albergo", "uffici", "cantine"]
LARGO = 7.0


def _quadretto(c, x, y, z, w, h, col):
    """Rettangolino di due triangoli rivolto a chi guarda (finestre lontane, etichette)."""
    c.aggiungi([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [[0, 1, 2, 3]], mat(col), contorno=False)


class _Muro:
    """Roba piatta appesa alla parete di fondo: ogni strato sta un pelo davanti al precedente."""
    def __init__(self, c, y=MURO):
        self.c, self.y = c, y

    def p(self, poli, col, h=.006, s=.006, cont=False, M=I4):
        pannello(self.c, poli, self.y - h + s, s, col, cont, M)

    def r(self, x0, x1, z0, z1, col, h=.006, cont=False):
        self.p(ret(x0, x1, z0, z1), col, h, cont=cont)

    def b(self, x, z, w, h, sp, col, b=.008, cont=False, y=0.0):
        B(self.c, x, self.y - sp / 2 - y, z, w, sp, h, col, b, cont=cont)


def _finestra_stanza(m, x, z, w=.80, h=.95, tende="calce", cielo="cielo"):
    """Finestra vista da dentro, con la luce del giorno e le tende."""
    m.b(x, z, w + .12, h + .12, .05, "calce", .010, True)
    m.r(x - w / 2, x + w / 2, z - h / 2, z + h / 2, vetro(cielo), .056)
    m.p([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z - h * .30), (x + w * .15, z - h * .18), (x - w * .15, z - h * .33), (x - w / 2, z - h * .22)], vetro("celeste_2"), .060, .004)
    m.b(x, z, .035, h, .070, "calce", 0)
    m.b(x, z + .04, w, .035, .072, "calce", 0)
    m.b(x, z - h / 2 - .075, w + .24, .050, .12, "calce", .010, True)
    if tende:
        for s in (-1, 1):
            m.p([(x + s * (w / 2 + .10), z + h / 2 + .09), (x + s * .07, z + h / 2 + .09), (x + s * (w / 2 - .18), z), (x + s * (w / 2 - .06), z - h / 2 + .04), (x + s * (w / 2 + .10), z - h / 2 + .04)], tende, .095, .020)
        Tu(m.c, [(x - w / 2 - .16, m.y - .10, z + h / 2 + .10), (x + w / 2 + .16, m.y - .10, z + h / 2 + .10)], .022, "ottone", 6, False)


def _quadro(m, x, z, w, h, dentro, cornice="legno"):
    """Quadretto: dentro = paese | nave | capra | tondo."""
    m.b(x, z, w, h, .045, cornice, .010, True)
    m.r(x - w / 2 + .04, x + w / 2 - .04, z - h / 2 + .04, z + h / 2 - .04, "calce", .050)
    if dentro == "paese":
        m.p([(x - w / 2 + .05, z - h / 2 + .05), (x + w / 2 - .05, z - h / 2 + .05), (x + w / 2 - .05, z - .02), (x + .05, z + .06), (x - .06, z - .03), (x - w / 2 + .05, z + .03)], "verde_4", .055)
        m.p(ellisse(.035, .035, 10, x=x + w * .2, z=z + h * .2), "senape_2", .055)
    elif dentro == "nave":
        m.r(x - w / 2 + .05, x + w / 2 - .05, z - h / 2 + .05, z - .04, "celeste_3", .055)
        m.p([(x - .09, z - .04), (x + .09, z - .04), (x + .06, z - .09), (x - .06, z - .09)], "legno_3", .060)
        m.p([(x, z + .12), (x + .08, z - .02), (x, z - .02)], "cotto_2", .060)
    elif dentro == "capra":                                                 # una parente di Ortensia
        m.p(ellisse(w * .24, h * .24, 12, x=x, z=z - .01), "calce_3", .055)
        for s in (-1, 1):
            m.p([(x + s * .02, z + h * .18), (x + s * .05, z + h * .18), (x + s * .08, z + h * .34)], "ardesia", .058)
            m.p(ellisse(.010, .014, 6, x=x + s * .035, z=z + .01), "inchiostro", .061)
        m.p(ellisse(w * .13, h * .09, 10, x=x, z=z - h * .14), "biscotto", .058)


def stanza(zona="appartamenti", variante=0):
    """Parete di fondo di un piano, 7 x 2: colori tenui, perché davanti ci stanno Ortensia e i mobili."""
    c = Costruttore()
    m = _Muro(c)
    V = variante % 2
    fondo = {"attico": "calce_2", "appartamenti": "celeste", "albergo": "senape_4", "uffici": "salvia", "cantine": "ombra"}[zona]
    alto = 1.66 if zona == "attico" else PIANO                               # l'attico in alto è aperto: dai buchi del tetto si vede il cielo
    pannello(c, ret(-3.5, 3.5, 0, alto), MURO + .08, .08, fondo, False)
    ss = -1 if V else 1
    if zona == "attico":                                                    # vetrate sul cielo fra le travi
        for i in range(7):                                                  # perlinato
            m.r(-3.5 + i, -3.49 + i, 0, .55, "calce_3", .005)
        m.b(0, .58, 7, .07, .06, "legno", 0)
        m.b(0, .035, 7, .07, .035, "calce_3", 0)
        for x in (-2.35, 0, 2.35):
            m.r(x - .88, x + .88, .68, 1.56, vetro("cielo"), .008)
            m.p(ellisse(.26, .085, 12, x=x - .30 * ss, z=1.24), vetro("calce"), .014)
            m.p(ellisse(.17, .10, 12, x=x - .20 * ss, z=1.30), vetro("calce"), .0145)
            for dx in (-.30, .30):
                m.b(x + dx, 1.12, .035, .90, .035, "calce", 0)
            m.b(x, 1.12, 1.76, .035, .037, "calce", 0)
            for z in (.66, 1.58):
                m.b(x, z, 1.90, .06, .05, "calce", 0)
        for x in (-1.175, 1.175):                                           # travi; quelle ai capi reggono il tetto
            m.b(x, .83, .16, 1.66, .10, "legno", .010, True)
        for s in (-1, 1):
            m.b(s * 3.42, .925, .16, 1.85, .10, "legno", .010, True)
            B(c, s * 3.22, MURO - .05, 1.62, .09, .08, .56, "legno_2", .008, Ry(-s * 45))
        m.b(0, 1.665, 7, .06, .11, "calce_2", .008, True)
    elif zona == "appartamenti":
        rng = random.Random(7)
        for r_ in range(5):                                                 # fiori di carta da parati, sfalsati
            for i in range(14):
                x, z = -3.28 + i * .5 + (.25 if r_ % 2 else 0), .66 + r_ * .27
                if x > 3.4:
                    continue
                g = rng.uniform(0, 70)
                if (r_ + i) % 2:
                    m.p([(x + (.066 if k % 2 else .034) * math.cos(rad(g + 36 * k)), z + (.066 if k % 2 else .034) * math.sin(rad(g + 36 * k))) for k in range(10)], "calce_2", .006)
                    m.p(ellisse(.020, .020, 6, x=x, z=z), "senape_2", .010)
                else:
                    m.p([(x - .05, z - .02), (x, z + .055), (x + .05, z - .02), (x, z - .04)], "celeste_2", .006)
        m.r(-3.5, 3.5, 0, .46, "calce", .010)                               # boiserie
        m.b(0, .48, 7, .06, .045, "calce", .006, True)
        for i in range(9):
            x = -3.10 + i * .775
            m.r(x - .30, x + .30, .12, .38, "calce_2", .014)
            m.r(x - .27, x + .27, .145, .355, "calce", .017)
        m.b(0, .035, 7, .07, .035, "calce_2", .004)
        m.b(0, 1.60, 7, .030, .030, "celeste_2", 0)
        _finestra_stanza(m, -1.55 * ss, 1.18, tende="senape_3" if V else "calce")
        _quadro(m, .35 * ss, 1.28, .46, .56, "nave" if V else "capra", "ottone")
        _quadro(m, 1.02 * ss, 1.12, .42, .34, "paese", "legno")
        _quadro(m, 2.65 * ss, 1.24, .40, .50, "capra" if V else "nave", "legno_3")
    elif zona == "albergo":
        for i in range(14):
            m.r(-3.38 + i * .5, -3.14 + i * .5, .40, 2.0, "senape_2", .005)
        m.r(-3.5, 3.5, 0, .40, "verde", .010)
        m.b(0, .41, 7, .05, .045, "legno_2", .006, True)
        m.b(0, .035, 7, .07, .035, "verde_3", .004)
        m.b(0, 1.62, 7, .030, .030, "senape_3", 0)
        for x in (-2.35, 0, 2.35):                                          # porte delle camere
            m.b(x, .78, .84, 1.56, .050, "calce", .010, True)
            m.b(x, .75, .70, 1.48, .062, "legno_3", .006)
            for z, h in ((1.12, .50), (.42, .52)):
                m.r(x - .25, x + .25, z - h / 2, z + h / 2, "noce", .066)
                m.r(x - .22, x + .22, z - h / 2 + .03, z + h / 2 - .03, "legno_3", .070)
            E(c, x + .27, MURO - .09, .76, .032, .032, .032, "ottone", seg=7, an=5, cont=False)
            m.p(ellisse(.075, .055, 12, x=x, z=1.435), "ottone", .068)
        for x in (-1.175, 1.175):                                           # applique
            m.b(x, 1.14, .09, .18, .035, "ottone", .010)
            To(c, [(0, .070), (.02, .075), (.17, .125), (.18, .115)], luminoso("senape_3", .9), 10, T((x, MURO - .13, 1.20)))
        if V:
            m.b(1.175, .30, .30, .06, .2, "legno_2", .010, True)
    elif zona == "uffici":
        m.r(-3.5, 3.5, 0, .62, "salvia_2", .006)
        m.b(0, .635, 7, .035, .030, "salvia_3", 0)
        m.b(0, .035, 7, .07, .035, "salvia_3", .004)
        m.b(0, 1.72, 7, .030, .030, "salvia_2", 0)
        x = -2.3 * ss                                                       # finestra con la veneziana
        m.b(x, 1.22, 1.42, 1.02, .05, "calce", .010, True)
        m.r(x - .64, x + .64, .77, 1.67, vetro("cielo"), .056)
        for i in range(8):
            m.b(x, 1.64 - .068 * i, 1.28, .036, .085, "calce", 0)
        Tu(c, [(x + .56, MURO - .1, 1.66), (x + .56, MURO - .1, .86)], .010, "calce_3", 4, False)
        To(c, [(0, .21), (.035, .215), (.05, .19)], "legno_3", 16, T((-.75 * ss, MURO, 1.46)) @ Rx(90))                                   # orologio
        m.p(ellisse(.165, .165, 16, x=-.75 * ss, z=1.46), "calce", .060)
        for g, L in ((60, .09), (-20, .13)):
            m.p([(-.75 * ss - .010, 1.46), (-.75 * ss + L * math.cos(rad(g)), 1.455 + L * math.sin(rad(g))), (-.75 * ss + .010, 1.475)], "inchiostro", .066)
        x = .55 * ss                                                        # bacheca di foglietti
        m.b(x, 1.24, 1.06, .74, .045, "legno", .010, True)
        m.r(x - .47, x + .47, .93, 1.55, "biscotto_3", .050)
        for dx, dz, g, col in ((-.30, .13, 5, "calce"), (-.02, .15, -6, "celeste_2"), (.28, .12, 4, "calce"), (-.20, -.16, -5, "senape_3"), (.12, -.15, 6, "calce"), (.34, -.17, -8, "celeste_2")):
            m.p(ret(-.095, .095, -.115, .115), col, .056, M=T((x + dx, 0, 1.24 + dz)) @ Ry(g))
        x = 2.45 * ss                                                       # schedario a muro
        m.b(x, .78, 1.30, 1.56, .07, "ferro_2", .012, True)
        for i in range(3):
            for j in range(4):
                xx, zz = x - .42 + .42 * i, .24 + .36 * j
                m.r(xx - .19, xx + .19, zz - .155, zz + .155, "ferro", .076)
                m.r(xx - .09, xx + .09, zz + .02, zz + .085, "calce", .081)
                m.b(xx, zz - .055, .13, .028, .10, "calce_3", 0)
    else:                                                                   # cantine: mattoni in ombra, nicchie, tubi
        rng = random.Random(11)
        for r_ in range(10):
            for i in range(15):
                x = -3.5 + i * .5 + (.25 if r_ % 2 else 0) - .25
                a, b = max(x + .012, -3.5), min(x + .488, 3.5)
                if b - a > .06:
                    m.r(a, b, r_ * .2 + .012, r_ * .2 + .188, rng.choice(["cantina", "cantina", "cantina_2", "cantina_3"]), .012)
        for x in (-2.2 * ss, 2.35 * ss):                                    # volta di pietra con dentro il buio
            arcata = [(x - .62, 0), (x + .62, 0)] + ellisse(.62, .55, 13, 0, 180, x, .95)
            m.p(arcata, "calce_3", .030, .018, True)
            m.p([(x - .48, .0), (x + .48, .0)] + ellisse(.48, .42, 13, 0, 180, x, .95), "ombra_2", .036)
        x = -2.2 * ss                                                       # bottiglie coricate
        for i in range(3):
            for j in range(4 - i):
                To(c, [(0, .095), (.05, .095), (.055, .05)], "verde" if (i + j) % 2 else "verde_3", 9, T((x - .30 + .20 * j + .10 * i, MURO - .02, .12 + .172 * i)) @ Rx(90))
        To(c, [(0, .34), (.10, .38), (.12, .38), (.16, .30)], "legno_3", 16, T((2.35 * ss, MURO + .01, .44)) @ Rx(90))                    # fondo di botte
        An(c, 2.35 * ss, MURO - .13, .44, .345, .030, "ferro_3", 18, 5)
        for dx in (-.13, .13):
            m.b(2.35 * ss + dx, .44, .012, .56, .170, "noce_2", 0)
        Tu(c, [(-3.5, MURO - .09, 1.76), (3.5, MURO - .09, 1.76)], .050, "ferro", 7)
        for x in (-1.1, 1.1):
            Tu(c, [(x, MURO - .09, 1.70), (x, MURO - .09, 1.82)], .070, "ferro_2", 7)
        Tu(c, [(.55, MURO - .09, 1.76), (.55, MURO - .09, .0)], .045, "ferro", 7)
        An(c, .55, MURO - .17, .95, .095, .020, "ottone", 12, 5)
        To(c, [(0, .05), (.09, .05), (.10, .02)], "ottone", 8, T((.55, MURO - .10, .95)) @ Rx(90))
    return c


def facciata(lato=1, finestra="persiane", muretto=True):
    """Striscia della facciata bianca accanto alle stanze: larga 1, alta un piano, origine in basso al centro; il taglio del muro
    sta dalla parte delle stanze. finestra = persiane | fiori | chiusa."""
    c = Costruttore()
    m = _Muro(c)
    pannello(c, ret(-.5, .5, 0, PIANO), MURO + .08, .08, "calce", False)
    m.b(0, .05, 1.0, .10, .030, "calce_2", 0)
    for z in (.45, .85, 1.25, 1.65):                                        # bugnato d'angolo, dalla parte di fuori
        m.b(lato * .44, z, .12, .30, .025, "calce_2", 0)
    if muretto:
        B(c, -lato * .47, MURO - .17, 1.0, .060, .34, PIANO, "calce_3", 0, cont=False)
    x, z = -lato * .04, 1.06
    m.b(x, z, .46, .90, .035, "calce_2", .008, True)
    if finestra != "chiusa":
        m.r(x - .165, x + .165, z - .38, z + .38, "finestra_c", .040)
        m.p([(x - .165, z + .02), (x - .165, z + .38), (x + .10, z + .38)], "celeste_2", .044)
        m.b(x, z, .024, .76, .052, "calce", 0)
        m.b(x, z + .08, .33, .024, .053, "calce", 0)
        for s in (-1, 1):
            m.b(x + s * .255, z, .165, .84, .050, "verde", .006, True)
            for i in range(7):
                m.b(x + s * .255, z - .33 + .11 * i, .120, .030, .062, "verde_2", 0)
    else:
        for s in (-1, 1):
            m.b(x + s * .088, z, .165, .80, .050, "verde", .006, True)
            for i in range(7):
                m.b(x + s * .088, z - .32 + .107 * i, .120, .030, .062, "verde_2", 0)
    m.b(x, z - .49, .60, .055, .13, "calce", .010, True)
    m.b(x, z + .50, .58, .055, .09, "calce", .010, True)
    if finestra == "fiori":
        m.b(x, z - .415, .40, .11, .12, "biscotto_2", .012, True)
        for dx, col in ((-.14, "senape_2"), (-.05, "calce"), (.05, "senape_2"), (.14, "calce")):
            E(c, x + dx, MURO - .10, z - .33, .062, .05, .055, "foglia", seg=7, an=5, cont=False)
            E(c, x + dx, MURO - .14, z - .285, .034, .026, .034, col, seg=6, an=5)
    return c


def cornicione():
    """Il passo di fuori: mensola di calce larga 1, con lo stesso piano di calpestio dei solai (alta .20)."""
    c = Costruttore()
    B(c, 0, .02, .165, 1.0, PROF - .05, .070, "calce", .012)
    B(c, 0, .08, .095, 1.0, PROF - .22, .080, "calce_2", .010)
    for x in (-.32, .0, .32):
        B(c, x, .10, .035, .11, PROF - .34, .070, "calce", .012)
    return c.appoggia()


def tetto():
    """Il terrazzo in cima: solo quello che sta dietro (comignolo, antenna, panni stesi), largo 7. Niente parapetto: dove il tetto
    è bucato, dietro gli zoccoli di Ortensia ci dev'essere solo cielo."""
    c = Costruttore()
    for x in (-3.44, 3.44):
        B(c, x, .22, .18, .18, .20, .36, "calce", .014)
        E(c, x, .22, .43, .10, .10, .10, "cotto_2", seg=9, an=7)
    B(c, 2.45, MURO + .35, .62, .62, .40, 1.24, "calce", .016)               # comignolo
    B(c, 2.45, MURO + .35, 1.26, .74, .50, .09, "cotto_2", .012)
    for s in (-1, 1):
        B(c, 2.45 + s * .22, MURO + .35, 1.38, .10, .36, .16, "calce", .008)
    pannello(c, [(2.02, 1.45), (2.88, 1.45), (2.45, 1.70)], MURO + .60, .50, "cotto_2")
    X = -3.05                                                               # antenna
    Tu(c, [(X, MURO + .2, 0), (X, MURO + .2, 1.62)], .022, "ferro_3", 6)
    for z, w in ((1.56, .28), (1.42, .36), (1.28, .22)):
        Tu(c, [(X - w, MURO + .2, z), (X + w, MURO + .2, z)], .016, "ferro_3", 5)
    Tu(c, [(X + .0, MURO + .2, 1.05), (X + .72, MURO + .2, .94), (X + 1.42, MURO + .2, 1.08)], .012, "calce_3", 4, False)                     # filo dei panni
    Tu(c, [(X + 1.42, MURO + .2, 0), (X + 1.42, MURO + .2, 1.16)], .022, "legno_3", 6)
    for x, w, h, col in ((X + .26, .26, .38, "celeste"), (X + .66, .24, .32, "calce"), (X + 1.07, .30, .42, "senape_2")):
        z = .985
        foglio(c, [[(x - w / 2 + w * i / 4, MURO + .17 + .02 * math.sin(i * 2.2), z - .012), (x - w / 2 + w * i / 4 + .01, MURO + .16 + .03 * math.sin(i * 2.2 + 1), z - h)] for i in range(5)], .018, col, col)
        for s in (-1, 1):
            B(c, x + s * w * .38, MURO + .15, z + .005, .024, .03, .07, "legno", .004, cont=False)
    return c


def ascensore():
    """Gabbia dell'ascensore in ferro battuto: larga 1, alta 1,9 con la puleggia."""
    c = Costruttore()
    pannello(c, ret(-.41, .41, .06, 1.56), .36, .03, "calce_2")
    pannello(c, ret(-.33, .33, .85, 1.40), .325, .012, "celeste_2", False)     # specchio
    pannello(c, [(-.33, 1.10), (-.33, 1.40), (-.10, 1.40)], .310, .006, "calce", False)
    B(c, 0, .31, .74, .74, .05, .05, "ottone", .010, cont=False)
    B(c, 0, .0, .045, 1.0, .78, .09, "verde_3", .014)
    B(c, 0, .0, .096, .84, .66, .012, "senape_3", 0, cont=False)
    B(c, 0, .0, 1.60, 1.0, .78, .09, "verde_3", .014)
    pannello(c, [(-.48, 1.64), (.48, 1.64), (.30, 1.74), (-.30, 1.74)], .10, .20, "verde")
    for s in (-1, 1):
        for y in (-.34, .34):
            B(c, s * .455, y, .82, .060, .060, 1.50, "verde", .010)
        Tu(c, [(s * .455, 0, .1), (s * .455, 0, 1.56)], .014, "ottone", 5, False)
        for i in range(2):                                                  # il cancelletto a soffietto, ripiegato ai lati
            x = s * (.385 - .075 * i)
            Tu(c, [(x, -.34, .09), (x, -.34, 1.56)], .013, "ottone", 5)
        for z in (.30, .62, .94, 1.26):
            Tu(c, [(s * .42, -.35, z - .10), (s * .300, -.35, z + .10)], .010, "ottone", 4, False)
            Tu(c, [(s * .42, -.355, z + .10), (s * .300, -.355, z - .10)], .010, "ottone", 4, False)
        stoffa(c, [(s * .44, -.34, 1.54), (s * .30, -.34, 1.50), (s * .25, -.34, 1.42), (s * .31, -.34, 1.39)], [.016, .016, .014, .010], ["ottone"], 1, 5, 3)
    An(c, 0, 0, 1.87, .115, .030, "ottone", 16, 6)
    for g in (0, 60, 120):
        Tu(c, [(-.10 * math.cos(rad(g)), 0, 1.87 - .10 * math.sin(rad(g))), (.10 * math.cos(rad(g)), 0, 1.87 + .10 * math.sin(rad(g)))], .012, "ottone", 5, False)
    for s in (-1, 1):
        Tu(c, [(s * .115, 0, 1.87), (s * .115, 0, 1.70)], .012, "ferro_3", 5)
    return c.appoggia()


def _mucchio(c, x, w, h, seme):
    """Mucchio di vecchi cartellini: conti mai pagati."""
    rng = random.Random(seme)
    n = int(w * 11)
    To(c, [(0, w * .52), (h * .30, w * .46), (h * .62, w * .30), (h * .80, w * .12), (h * .84, 0)], "calce_2", 12, T((x, .20, 0)) @ Sc(1, .50, 1), cont=False)
    for i in range(n):
        u = rng.uniform(-1, 1)
        alto = h * (1 - u * u) * rng.uniform(.0, .95)
        k = rng.uniform(.88, 1.1)
        M = T((x + u * w / 2, .12 - .36 * (1 - alto / h) - .002 * i, .085 + alto * .86)) @ Ry(rng.uniform(-50, 50)) @ Rx(-16)
        a, b = .19 * k, .115 * k
        pannello(c, [(-a * .65, -b), (a, -b), (a, b), (-a * .65, b), (-a, 0)], .008, .014, ("calce", "calce", "calce_2", "senape_3")[i % 4], True, M)
        c.aggiungi([(-a * .72 + u, -.0095, w_) for u, w_ in ((-.016, 0), (0, -.016), (.016, 0), (0, .016))], [[0, 1, 2, 3]], mat("ottone_2"), M, False)


def caveau():
    """In fondo al palazzo: porta tonda di cassaforte, cassette e mucchi di cartellini. 7 x 2."""
    c = Costruttore()
    m = _Muro(c)
    pannello(c, ret(-3.5, 3.5, 0, PIANO), MURO + .08, .08, "cassaforte_3", False)
    for s in (-1, 1):
        for i in range(4):
            for j in range(4):
                x, z = s * (1.55 + .52 * i), .28 + .46 * j
                if x * s < 3.4:
                    m.b(x, z, .46, .40, .030, "cassaforte" if (i + j) % 2 else "cassaforte_2", .004)
                    m.b(x - .12, z, .035, .12, .055, "ottone", 0)
                    _quadretto(c, x + .065, MURO - .036, z + .09, .17, .06, "calce")
    M = T((0, MURO, .98)) @ Rx(90)
    To(c, [(0, 1.00), (.10, 1.00), (.13, .93)], "ferro_3", 20, M)
    To(c, [(.05, .86), (.24, .86), (.30, .78), (.31, .60)], "cassaforte_2", 20, M)
    To(c, [(.30, .60), (.34, .58), (.35, .30)], "cassaforte", 20, M, cont=False)
    for i in range(12):
        a = rad(30 * i + 15)
        E(c, .71 * math.cos(a), MURO - .32, .98 + .71 * math.sin(a), .045, .030, .045, "ottone", seg=6, an=4, cont=False)
    for g in (0, 60, 120):                                                  # volante
        d = Vector((math.cos(rad(g + 15)), 0, math.sin(rad(g + 15))))
        p = Vector((0, MURO - .47, .98))
        Tu(c, [p - d * .36, p + d * .36], .026, "ottone", 6)
        for s in (-1, 1):
            E(c, *(p + d * s * .385), .050, .050, .050, "ottone", seg=7, an=5)
    An(c, 0, MURO - .47, .98, .25, .028, "ottone", 18, 6)
    To(c, [(.33, .11), (.50, .11), (.53, .07)], "ottone_2", 12, M)
    for z in (.55, 1.41):
        B(c, 1.0, MURO - .14, z, .34, .12, .17, "ferro_3", .016)
    _mucchio(c, -2.25, 1.9, .62, 3)
    _mucchio(c, 2.35, 1.6, .50, 5)
    c.v = [(x, y, max(z, .0004 * (i % 7))) for i, (x, y, z) in enumerate(c.v)]                   # niente sotto il pavimento
    return c


def grotta():
    """Sotto la cantina: grotta col laghetto. 7 x 2."""
    c = Costruttore()
    pannello(c, ret(-3.5, 3.5, 0, PIANO), MURO + .08, .08, "grotta", False)
    rng = random.Random(5)
    pannello(c, ellisse(2.45, 1.02, 22, 0, 180, 0, .45) + [(-2.45, .2), (2.45, .2)], MURO - .002, .01, "grotta_2", False)
    pannello(c, ellisse(1.35, .80, 18, 0, 180, .1, .22) + [(-1.25, .1), (1.45, .1)], MURO - .014, .01, vetro("celeste_3"), False)
    lastra(c, [(-2.9, -.47), (2.9, -.47), (2.7, .45), (-2.7, .45)], .10, .03, luminoso("acqua", .30), False)
    for x, z, w in ((-.9, .22, .55), (.6, .17, .8), (1.5, .24, .4), (-1.7, .16, .5), (.1, .28, .5)):
        B(c, x, (z - .2) * 3, .135, w, .025, .008, "schiuma", 0, cont=False)
    for s in (-1, 1):                                                       # sponde e massi
        for x, y, z, rx, rz, col in ((3.15, .1, .12, .62, .34, "roccia"), (2.55, .25, .10, .42, .22, "roccia_2"), (3.35, .3, .7, .38, .55, "roccia_3"), (3.2, .2, 1.75, .62, .42, "roccia"), (2.4, .3, 1.95, .55, .26, "roccia_3")):
            E(c, s * x, y, z, rx, .24, rz, col, seg=7, an=5, R=Ry(s * 12))
    for x, l, r in ((-2.0, .55, .15), (-1.35, .34, .12), (-.55, .24, .10), (.45, .42, .13), (1.15, .26, .10), (1.85, .62, .16)):
        To(c, [(0, 0), (l * .55, r * .45), (l, r)], rng.choice(["roccia", "roccia_2"]), 7, T((x, .32, 2.0 - l)))
    B(c, 0, .36, 1.96, 7, .20, .10, "roccia_3", .02)
    B(c, 0, .0, .045, 7, PROF, .09, "roccia_3", .02)
    for x, z, k in ((-2.55, .36, 1.0), (-2.35, .33, .7), (2.62, .33, .9)):      # funghi che fanno luce
        To(c, [(0, .030), (.12, .024)], "calce_2", 6, T((x, -.02, z - .05)) @ Sc(k, k, k))
        To(c, [(.11, .085), (.15, .080), (.20, .035), (.205, 0)], luminoso("senape_3", .7), 8, T((x, -.02, z - .05)) @ Sc(k, k, k))
    # barchetta di carta fatta con un conto
    pannello(c, [(-.26, .25), (.26, .25), (.17, .12), (-.17, .12)], -.05, .05, "calce", M=T((.15, 0, .05)))
    pannello(c, [(-.11, .25), (.11, .25), (0, .44)], -.03, .03, "calce_2", M=T((.15, 0, .05)))
    c.v = [(max(-3.5 + .002 * (i % 5), min(3.5 - .002 * (i % 5), p[0])), p[1], max(0, min(PIANO, p[2]))) for i, p in enumerate(c.v)]                       # i massi non escono dal modulo
    return c


CITTA_V, CITTA_O = 9.0, 30.0


def citta(larga=CITTA_V):
    """Striscia di città bassa da mettere dietro il terrazzo o ai lati: tenue, senza contorni, origine in basso al centro."""
    c = Costruttore()
    rng = random.Random(21)
    for piano, (y, alto, tinte) in enumerate(((1.2, 1.55, ["casa_3", "casa_4"]), (.6, 1.05, ["casa_1", "casa_2", "casa_3"]))):
        x = -larga / 2
        i = 0
        while x < larga / 2 - .05:
            w = min(rng.choice([.55, .70, .85, 1.0]), larga / 2 - x)
            h = alto * rng.uniform(.68, 1.05)
            col = tinte[i % len(tinte)]
            B(c, x + w / 2, y, h / 2, w, .40, h, col, 0, cont=False)
            tipo = rng.randrange(4)
            if tipo < 2 and w > .5:                                         # tetto a due falde
                pannello(c, [(x - .04, h), (x + w + .04, h), (x + w / 2, h + w * .30)], y + .22, .46, "tetto_1" if piano else "tetto_2", False)
            elif tipo == 2:
                B(c, x + w / 2, y, h + .03, w + .06, .44, .06, "tetto_1", 0, cont=False)
            else:
                B(c, x + w / 2, y, h + .03, w + .04, .44, .05, "calce", 0, cont=False)
            for r_ in range(int(h / .34)):
                for j in range(max(1, int(w / .26))):
                    q = x + w * (j + .5) / max(1, int(w / .26))
                    _quadretto(c, q, y - .206, h - .22 - .32 * r_, .085, .14, "finestra_c")
            if rng.random() < .28 and piano:
                E(c, x + w, y - .25, .42, .11, .08, .46, "cipresso", seg=7, an=6, cont=False)
            x += w
            i += 1
    for x in [-3.1 + 9.4 * k for k in range(-3, 4)]:                         # un campanile ogni tanto
        if abs(x) > larga / 2 - .4:
            continue
        B(c, x, 1.5, 1.20, .42, .40, 2.40, "casa_1", 0, cont=False)
        pannello(c, [(x - .10, 1.85), (x + .10, 1.85)] + ellisse(.10, .10, 7, 0, 180, x, 2.10), 1.295, .01, "finestra_c", False)
        B(c, x, 1.5, 2.43, .52, .48, .07, "calce", 0, cont=False)
        To(c, [(2.46, .33), (2.90, 0)], "tetto_1", 4, T((x, 1.5, 0)), cont=False)
    return c


# ---------------------------------------------------------------------------
# La linea di caduta e la sagoma
# ---------------------------------------------------------------------------
def linea(z0, z1, sicura=True, punta=True):
    """Trattini dall'alto (z0) al basso (z1) con o senza punta di freccia; non sicura = rosso mattone (c'è chi dorme)."""
    c = Costruttore()
    col = luminoso("calce", .9) if sicura else luminoso("mattone", .5)
    z = z0
    while z > z1 + .34:
        pannello(c, arrotondato(.105, .20, .050, 3), 0, .03, col, True, T((0, 0, z - .10)))
        z -= .31
    if punta:
        pannello(c, [(-.19, .20), (-.085, .20), (0, .115), (.085, .20), (.19, .20), (0, 0)], 0, .03, col, True, T((0, 0, z1)))
    return c


def sagoma(posa="posa"):
    """Dove atterrerà: la stessa Ortensia sbiancata, senza luci né ombre e col bordo azzurro (il canvas la può velare)."""
    c = ortensia(posa)
    a = Vector(lineare("velo")[:3])
    for i, m in enumerate(c.mats):
        b = Vector(lineare(m.name.split("_luce")[0])[:3])
        q = a * .70 + b * .30
        nome = "velo_" + m.name
        if nome not in _MAT:
            n = materiale(nome, "velo", rough=1.0, emis=.72)
            p = n.node_tree.nodes.get("Principled BSDF")
            p.inputs["Base Color"].default_value = (*(q * .30), 1.0)
            p.inputs["Emission Color"].default_value = (*q, 1.0)
            p.inputs["Specular IOR Level"].default_value = 0.0
        c.mats[i] = _MAT[nome]
    c.contorna(SPESS * 1.3, materiale_contorno_render("contorno_s"))
    c.contornato = True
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


def _luci(forza=1.0):
    """Sole pieno da sinistra in alto, rimbalzo azzurro da destra."""
    luce("principale", 2.25 * forza, "#FFF0D6", direzione=(0.42, 0.95, -0.72), ang=6)
    luce("riempimento", 0.60 * forza, "#D3EAF6", direzione=(-0.7, 0.8, -0.20), ang=35)


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, visti come nel gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EAF0F6", 0.62)
    L = 20.0
    bg = Costruttore()
    pannello(bg, ret(-30, 50, -30, 50), 3.2, .1, luminoso_colore("#BFCBD0"), False)
    oggetto(bg.mesh("vetrina"))

    def riga(z, pezzi, x0=.35, x1=L - .35):
        """Mette in fila i pezzi (Costruttore o pila di Costruttori, scala) con gli spazi uguali; z è la base della riga.
        Una terza voce dà il passo fisso fra un pezzo della pila e quello sopra, così le pile vicine restano allineate."""
        conti = []
        for voce in pezzi:
            pila, k = (voce[0] if isinstance(voce[0], list) else [voce[0]]), voce[1]
            pila = [pronto(q) for q in pila]
            conti.append((pila, k, max(max(p[0] for p in q.v) - min(p[0] for p in q.v) for q in pila) * k, voce[2] if len(voce) > 2 else 0))
        vuoto = (x1 - x0 - sum(voce[2] for voce in conti)) / max(1, len(conti) - 1)
        if vuoto < .08:
            print("ATTENZIONE: riga stretta", z, round(vuoto, 3))
        x = x0
        for pila, k, w, passo in conti:
            zz = z
            for q in pila:
                xs, zs = [p[0] for p in q.v], [p[2] for p in q.v]
                oggetto(q.mesh("m"), T((x + w / 2, 0, zz)) @ Sc(k, k, k) @ Rx(INCLINA) @ T((-(max(xs) + min(xs)) / 2, 0, -min(zs))))
                zz += passo or (max(zs) - min(zs)) * k + .22
            x += w + vuoto

    riga(17.95, [(stanza("attico"), .89), (stanza("appartamenti"), .89), (stanza("albergo"), .89)])
    riga(15.90, [(stanza("uffici"), .89), (stanza("cantine"), .89), (caveau(), .89)])
    riga(13.72, [(grotta(), .89), (tetto(), .86), (facciata(-1, "persiane"), .86), (facciata(1, "fiori"), .86), (facciata(1, "chiusa"), .86), (ascensore(), .96)])
    riga(11.22, [(ortensia(p), 1.95) for p in POSE] + [(corvo("scende"), 1.9), (corvo("presenta"), 1.9)])
    riga(9.20, [([solaio(t, "spezzato"), solaio(t)], 1.50, 1.02) for t in SOLAI] + [([cartellino(), cornicione()], 1.35)] + [([scheggia(i), scheggia(i + 3)], 2.3, .85) for i in range(3)] + [([orma(), stella()], 2.1), ([campanelle(7, 7), campanelle(5, 3)], 1.45, .85), (linea(1.25, 0), 1.3)])
    riga(6.98, [(mobile(n), 1.68) for n in MOBILI])
    riga(2.62, [([dormiente(d, "occhio"), dormiente(d, "dorme")], 1.92, 2.0) for d in DORMIENTI] + [(portinaia("ascolta"), 2.45), (portinaia("indica"), 2.45)])
    riga(.28, [(citta(CITTA_O), .632)])
    _luci()
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Seconda discesa. Ortensia è uscita dal terrazzo e cammina sul vuoto: le orme restano appese e il conto pende dalla zampa.
    Sotto di lei la linea attraversa i tre solai che romperà, il pianoforte che verrà giù con lei, e finisce sulla sagoma dove
    atterrerà. A sinistra il pozzo della discesa di prima; dal cielo scende il corvo. (Le zone qui sono alte un piano solo.)"""
    sc = svuota_scena()
    mondo(sc, "#DCEFF8", 0.62)

    def metti(c, x, y, z, k=1.0, contorno=True, R=I4, ombra=True):
        ob = oggetto((pronto(c) if contorno else c).mesh("m"), T((x, y, z)) @ R @ Sc(k, k, k))
        ob.visible_shadow = ombra
        return ob

    # cielo a fasce, sole, nuvole, città
    fondo = Costruttore()
    for z0, z1, col in ((-14, .9, "#CDEAF0"), (.9, 1.9, "#B9E1EE"), (1.9, 2.9, "#A4D9EC"), (2.9, 12, "#8FD0EA")):
        pannello(fondo, ret(-12, 12, z0, z1), 9.0 - z0 * .01, .1, luminoso_colore(col), False)
    pannello(fondo, ellisse(.62, .62, 28, x=-2.9, z=2.75), 8.5, .05, luminoso_colore("#FFF3CC"), False)
    oggetto(fondo.mesh("cielo")).visible_shadow = False
    nuvole = Costruttore()
    for x, z, k in ((-2.3, 2.45, .95), (.6, 3.35, .75), (4.1, 1.9, .7)):
        for dx, dz, r in ((-.55, 0, .26), (-.12, .13, .40), (.38, .05, .32), (.78, -.02, .20)):
            E(nuvole, x + dx * k, 7.5, z + dz * k, r * k * 1.25, .05, r * k, luminoso("calce", .55), seg=12, an=8, cont=False)
    metti(nuvole, 0, 0, 0, contorno=False, ombra=False)
    metti(citta(CITTA_V + 1), 0, 3.0, -.92, .86, contorno=False, ombra=False)

    # il palazzo
    metti(tetto(), 0, 0, 0)
    for i, (zona, v) in enumerate((("attico", 0), ("appartamenti", 0), ("albergo", 0), ("uffici", 0), ("cantine", 0), ("cantine", 1))):
        metti(stanza(zona, v), 0, 0, -PIANO * (i + 1), contorno=True)
        for s in (-1, 1):
            metti(facciata(s, ("persiane", "fiori", "chiusa")[(i * 2 + (s > 0)) % 3]), s * 4.0, 0, -PIANO * (i + 1))
            metti(cornicione(), s * 4.0, 0, -PIANO * i - .20)
    # solai: l = legno, c = cotto, m = marmo, f = ferro; minuscola intera, maiuscola spezzata; il ferro è la lastra che gli inquilini hanno messo su un buco
    nomi = {"l": "legno", "c": "cotto", "m": "marmo", "f": "ferro"}
    righe = ["llLLLLl", "ccCCccc", "llLflll", "ccCCccc", "mmmmmmm", "ccccccc"]
    for i, r in enumerate(righe):
        for j, t in enumerate(r):
            tipo, rotto = nomi[t.lower()], t.isupper()
            lati = ("" if j > 0 and r[j - 1].isupper() else "s") + ("" if j < 6 and r[j + 1].isupper() else "d")
            if rotto and not lati:
                continue
            metti(solaio(tipo, "spezzato" if rotto else "intero", lati if rotto else "sd"), j - 3, 0, -PIANO * i - SOLAI[tipo])

    # mobili e gente (x, piano)
    def arredo(c, x, piano, k=1.2, y=.14, dz=0.0):
        metti(c, x, y, -PIANO * piano + dz, k)
    arredo(mobile("armadio"), -2.75, 1)
    arredo(mobile("pianoforte"), 1.0, 1, 1.22)
    arredo(mobile("stufa"), 2.75, 1)
    arredo(mobile("credenza"), -2.65, 2)
    arredo(dormiente("bigodini", "dorme"), 2.7, 2, 1.28)
    arredo(dormiente("baffi", "occhio"), -2.7, 3, 1.28)
    arredo(mobile("vasca-piena"), 2.75, 3, 1.2)
    arredo(mobile("acquario"), -2.7, 4)
    arredo(mobile("letto-molle-teso"), 2.75, 4, 1.22)
    metti(mobile("lampadario"), 0, .05, -PIANO * 3 + 1.75 - ALTO_LAMPADARIO * .92, .92)

    # il pozzo della volta scorsa: calcinacci in fondo
    rng = random.Random(4)
    for i in range(11):
        metti(scheggia(i % 6), -1.0 + rng.uniform(-.50, .50), rng.uniform(-.34, .20), -PIANO * 4 + (.0 if i < 7 else .13), rng.uniform(.95, 1.35), R=Rz(rng.uniform(-60, 60)))

    # Ortensia nel vuoto, le orme appese dietro
    X = 1.0
    metti(ortensia("vuoto"), X - .08, -.18, 0, SCALA_ORTENSIA)
    for x in (-1.28, -.70, -.12):
        metti(orma(), x, -.25, -.16, 1.05, ombra=False)
    # la linea, i solai che si romperanno, la sagoma
    metti(linea(-.30, -PIANO * 4 + 1.50, punta=False), X, -.72, 0, 1, ombra=False)
    metti(sagoma("posa"), X, -.20, -PIANO * 4, SCALA_ORTENSIA, ombra=False)
    for i, t in ((1, "cotto"), (2, "legno"), (3, "cotto")):
        h, z = SOLAI[t], -PIANO * i
        segno = Costruttore()
        o = luminoso("senape_2", .8)
        y = -PROF / 2 - .07
        for a in (ret(-.53, .53, .015, .060), ret(-.53, .53, -h - .060, -h - .015), ret(-.545, -.50, -h - .060, .060), ret(.50, .545, -h - .060, .060)):
            pannello(segno, a, y, .02, o, False)
        for s, q in ((-1, [(-.20, 0), (-.26, -h * .35), (-.17, -h * .6), (-.25, -h)]), (1, [(.20, 0), (.15, -h * .4), (.25, -h * .65), (.19, -h)])):
            Tu(segno, [(x, y + .03, zz) for x, zz in q], .016, "inchiostro", 5, False)
        metti(segno, X, 0, z, contorno=False, ombra=False)
    # il corvo scende con la borsa; giù in portineria qualcuno sta già con l'orecchio teso
    metti(specchia(corvo("scende")), 3.10, -.40, 2.05, 1.85, ombra=False)
    arredo(portinaia("ascolta"), -.55, 5, 1.16, y=.0)
    metti(campanelle(5, 4), 1.28, .20, -PIANO * 4 - 1.02, .92)
    arredo(ascensore(), 2.85, 5, .88, y=.05)
    _luci(.95)
    a = rad(INCLINA)
    g = Vector((0, 0, -2.95))
    camera(sc, g + Vector((0, -30 * math.cos(a), 30 * math.sin(a))), g, orto=16.0)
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
    """Nome del file .glb -> funzione che dà il modello."""
    out = {"ortensia-" + p: lambda p=p: ortensia(p) for p in POSE}
    out.update({"corvo-" + p: lambda p=p: corvo(p) for p in ("scende", "presenta")})
    out["cartellino"], out["orma"], out["stella"] = cartellino, orma, stella
    for t in SOLAI:
        for s in ("intero", "spezzato"):
            out["solaio-%s-%s" % (t, s)] = lambda t=t, s=s: solaio(t, s)
    out.update({"scheggia-%d" % (i + 1): lambda i=i: scheggia(i) for i in range(6)})
    out.update({n: lambda n=n: mobile(n) for n in MOBILI})
    for d in DORMIENTI:
        for f in ("dorme", "occhio"):
            out["dormiente-%s-%s" % (d, f)] = lambda d=d, f=f: dormiente(d, f)
    out.update({"portinaia-" + p: lambda p=p: portinaia(p) for p in ("ascolta", "indica")})
    out.update({"campanelle-%d" % n: lambda n=n: campanelle(n, n) for n in (4, 5, 7)})
    out["campanelle-5-ne-restano-2"] = lambda: campanelle(5, 2)
    out.update({"stanza-" + z: lambda z=z: stanza(z) for z in ZONE})
    out.update({"facciata-" + f: lambda f=f: facciata(1, f) for f in ("persiane", "fiori", "chiusa")})
    out["cornicione"], out["tetto"], out["ascensore"], out["caveau"], out["grotta"] = cornicione, tetto, ascensore, caveau, grotta
    out["citta-verticale"], out["citta-orizzontale"] = lambda: citta(CITTA_V), lambda: citta(CITTA_O)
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
