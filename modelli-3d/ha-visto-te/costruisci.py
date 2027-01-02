"""
Ha Visto Te - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il salotto si vede dall'alto a tre quarti: +X è la destra dello schermo, +Y il fondo della stanza, +Z l'alto; la camera
è ortogonale, sta a -Y ed è alzata di INCLINA gradi. 1 unità = 88 punti del canvas in verticale (360 punti = 4,09).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    sagoma(nome, gonfia)            una delle diciotto cose (SAGOME[forma]), in grigio; origine alla base
    strato(nome, pelle, gonfia)     solo lo strato di pelle da sovrapporre: dura | morbida | pelosa
    tingi(c, colore)                blu | giallo | rosso | verde: moltiplica i grigi come farà il canvas (#D9D9D9 -> il colore)
    ancora(nome, che, gonfia)       dove vanno gli «occhi» e il «segno»: (x, y, z) sulla superficie vista dal giocatore
    occhietti(tipo) bocca_cosa(t)   aperti | chiusi;  triste | stupita | contenta
    ummo(posa)                      guarda | capisce | porta | fiero | saluta;  M_OCCHIO[posa] è la matrice dell'occhio
    ummo_palpebra() occhiali(tipo)  da disegnare con M_OCCHIO[posa];  tipo = colore | forma | pelle
    PRESA                           dove Ummo tiene l'attrezzo nella posa «porta»
    zia_corpo() zia_dettagli() zia_testa(faccia)   il corpo si tinge, il resto no; stessa origine per tutti e tre
    gatto(posa)                     steso | offeso (si tinge anche lui)
    attrezzo(nome)  voglia(nome)    nome in ATTREZZI / VOGLIE
    gettone(nome)                   i segni dei tratti: blu giallo rosso verde, tonda lunga quadrata, morbida dura pelosa
    cartellino()  berrettino()      CASELLE dà i centri delle caselle del cartellino
    pavimento(larga) parete(larga) finestra(luce) mensola_contenti(larga) mensola_attrezzi(larga) credenza() astronave() ricordo(n)
    cosa(nome, colore, pelle, gonfia, occhi_, bocca_)   la pila completa: lista di (modello, matrice)
    idea(attrezzo, tratti, esempi)  il cartellino pieno, come lista di (modello, matrice)
I modelli «piatti» (PIATTI: nuvolette, gettoni, cartellino, mano, occhietti) stanno in piedi sul piano xz e nel gioco
guardano dritto la camera: per metterli in scena si girano con FRONTE.

Stile: facce piatte, palette «Salotto del '74», contorno bruno televisore (Solidify a normali invertite).
Il malva #8E5C9E è solo di Ummo e delle sue idee.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------------------
# Parametri generali (main() li cambia secondo gli argomenti)
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = QUI
PROVA = False
CAMPIONI = 48
THREAD = 0
INCLINA = 45           # gradi di cui la camera del gioco guarda dall'alto
rad = math.radians

# Palette «Salotto del '74»
COL = {
    "moquette": "#C8612B", "senape": "#D79A2B", "avocado": "#7C8B3A", "legno": "#7A4A2B", "crema": "#F4E3C1", "bruno": "#3D2A20",
    "blu": "#2F7FB8", "giallo": "#F2C230", "rosso": "#D93A32", "verde": "#3F9B57", "malva": "#8E5C9E",
    # i grigi da tingere: g2 è la base
    "g1": "#F2F2F2", "g2": "#D9D9D9", "g3": "#AEAEAE", "g4": "#5E5E5E",
    # derivati
    "contorno": "#3D2A20", "inchiostro": "#33211A", "malva_2": "#A876B8", "malva_3": "#744884", "malva_ch": "#CDA6D8", "moquette_2": "#D97A3A", "moquette_3": "#AE4E22", "moquette_4": "#E59A4E",
    "senape_2": "#E2AE48", "senape_3": "#C78922", "senape_4": "#ECC877", "avocado_2": "#94A34C", "avocado_3": "#63702C", "legno_2": "#93603A", "legno_3": "#5E3720", "legno_4": "#AD7748", "crema_2": "#E3CC9F", "crema_3": "#FBF1DA",
    "pelle_1": "#F2BF9E", "guancia": "#E58A74", "bocca": "#7A2B2E", "lingua": "#E0736A", "bianco": "#FFFFFF", "labbra": "#C9473F", "capelli": "#C9BBA9", "capelli_2": "#B3A38F",
    "acciaio": "#9AA5A8", "acciaio_2": "#C3CBCB", "ottone": "#E0AE48", "setola": "#D9B98A", "cera": "#F1D89A", "arancio": "#E8823A", "blu_2": "#4F9BCF", "blu_3": "#22628F", "ghiaccio": "#A9D8EA", "polvere": "#A89A86", "polvere_2": "#C4B7A1",
    "rosa": "#EBA690", "notte": "#1F2A4D", "notte_2": "#2E3C68", "stella": "#FBE9A8", "prato": "#8FAE5A", "prato_2": "#6F9247",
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


OPACHI = ("crema", "crema_2", "crema_3", "moquette", "moquette_2", "moquette_3", "moquette_4", "senape", "senape_2", "senape_3", "senape_4", "malva", "malva_2", "malva_3", "malva_ch", "pelle_1", "guancia",
          "rosa", "capelli", "capelli_2", "polvere", "polvere_2", "setola", "arancio", "contorno", "inchiostro", "prato", "prato_2")
FINITURE = {"ottone": (.34, .4), "acciaio": (.35, .35), "acciaio_2": (.35, .35)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore: legno e latta sono laccati, stoffa e pelle opache."""
    if not isinstance(nome, str):
        return nome
    r, m = FINITURE.get(nome, (.9 if nome in OPACHI else .5, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def moltiplica(grigio, colore):
    """Il colore che il canvas ottiene tingendo un grigio: #D9D9D9 dà proprio il colore pieno."""
    a, b = COL[grigio].lstrip("#"), COL[colore].lstrip("#")
    return "#" + "".join("%02X" % min(255, round(int(b[i:i + 2], 16) * int(a[i:i + 2], 16) / 0xD9)) for i in (0, 2, 4))


def tingi(c, colore, lucido=False):
    """Sostituisce i materiali grigi con quelli del colore-tratto; lucido = pelle dura."""
    for i, m in enumerate(c.mats):
        if m.name in ("g1", "g2", "g3", "g4"):
            n = "%s_%s%s" % (m.name, colore, "_lucido" if lucido else "")
            c.mats[i] = materiale(n, moltiplica(m.name, colore) if colore else COL[m.name], rough=.16 if lucido else .85)
    return c


def asse_x(M=I4):
    """Porta l'asse del tornio lungo x."""
    return M @ Ry(90)


def asse_y(M=I4):
    """Porta l'asse del tornio lungo -y (verso chi guarda)."""
    return M @ Rx(90)


FRONTE = Rx(-INCLINA)                                                        # gira i modelli piatti verso la camera
VERSO = Vector((0, math.cos(rad(INCLINA)), -math.sin(rad(INCLINA))))        # dove guarda la camera
SU = Vector((0, math.sin(rad(INCLINA)), math.cos(rad(INCLINA))))            # l'alto dello schermo


# ---------------------------------------------------------------------------
# Le cose del salotto: diciotto sagome, normali e gonfie
# ---------------------------------------------------------------------------
SAGOME = {"tonda": ["zucca", "cuscino", "mappamondo", "teiera", "pouf", "gomitolo"],
          "lunga": ["ficus", "lampada", "salsicciotto", "ombrello", "chitarra", "pendolo"],
          "quadrata": ["radio", "televisore", "valigia", "libro", "tostapane", "poltroncina"]}
TUTTE = [n for f in SAGOME.values() for n in f]


class Forma(Costruttore):
    """Costruttore che sa gonfiare: con g=True ogni pezzo diventa un palloncino e alla fine tutta la sagoma si arrotonda."""

    def __init__(self, g=False):
        super().__init__()
        self.g = g

    def E(self, x, y, z, rx, ry, rz, col, R=I4, seg=10, an=7, cont=True):
        E(self, x, y, z, rx, ry, rz, col, R, seg, an, cont)

    def B(self, x, y, z, sx, sy, sz, col, b=.03, R=I4, cont=True):
        if not self.g:
            return B(self, x, y, z, sx, sy, sz, col, b, R, cont)
        piccolo = max(sx, sy, sz) < .16
        v, f = sfera(8 if piccolo else 14, 6 if piccolo else 9)
        k = .62
        v = [(math.copysign(abs(p[0]) ** k, p[0]) * sx * .54, math.copysign(abs(p[1]) ** k, p[1]) * sy * .56, math.copysign(abs(p[2]) ** k, p[2]) * sz * .54) for p in v]
        self.aggiungi(v, f, mat(col), M=T((x, y, z)) @ R, contorno=cont)

    def To(self, prof, col, seg=12, M=I4, cont=True, sfasa=.5):
        if self.g:                                                          # profilo più fitto e più panciuto
            fitto = []
            for (z0, r0), (z1, r1) in zip(prof[:-1], prof[1:]):
                n = max(1, round(math.hypot(z1 - z0, r1 - r0) / .09))
                fitto += [(z0 + (z1 - z0) * i / n, r0 + (r1 - r0) * i / n) for i in range(n)]
            prof = [(z, r * 1.18 + (.012 if r else 0)) for z, r in fitto + [prof[-1]]]
        To(self, prof, col, seg, M, cont, sfasa)

    def Tu(self, pti, r, col, lati=6, cont=True):
        if self.g:
            rr = list(r) if hasattr(r, "__len__") else [r] * len(pti)
            p, rr = liscia(pti, rr, 3)
            Tu(self, p, [q * 1.7 for q in rr], col, lati, cont)
        else:
            Tu(self, pti, r, col, lati, cont)

    def fine(self, tondo=0.0, R=.43):
        """tondo = quanto le scatole si arrotondano (0 per chi è già tondo)."""
        if self.g:
            lo = [min(p[i] for p in self.v) for i in range(3)]
            hi = [max(p[i] for p in self.v) for i in range(3)]
            c = [(a + b) / 2 for a, b in zip(lo, hi)]
            m = [(b - a) / 2 for a, b in zip(lo, hi)]
            n = [q + (R - q) * .58 for q in m]
            out = []
            for p in self.v:
                u = Vector([(p[i] - c[i]) / m[i] for i in range(3)])
                q = max(abs(t) for t in u) / max(u.length, 1e-6)           # porta il cubo sulla palla
                u *= 1 + (q - 1) * tondo
                out.append(tuple(c[i] + u[i] * n[i] for i in range(3)))
            self.v = out
            self.appoggia()
            # la valvola: si vede subito che è stata pompata
            p = self._tocca()
            d = Vector((.55, -.75, -.1)).normalized()
            Tu(self, [p - d * .03, p + d * .050], [.040, .026], "g2", 7)
            Tu(self, [p + d * .040, p + d * .090], [.030, .066], "g1", 8)
        return self.appoggia()

    def _tocca(self):
        """Un punto in basso a destra che chi gioca vede di sicuro."""
        t = BVHTree.FromPolygons([Vector(p) for p in self.v], self.f)
        for x in (.20, .17, .14, .11, .08, .05, .0):
            p, _ = _raggio(t, x, .07)
            if p is not None:
                return p
        return Vector((0, -.2, .1))


def _zucca(c):
    R, seg, an = .37, 32, 9
    v, f = sfera(seg, an)
    out = []
    for x, y, z in v:
        a = math.atan2(y, x)
        q = math.hypot(x, y)
        r = R * (.86 + .14 * abs(math.cos(4 * a)) ** .6)
        dz = -.10 * math.exp(-(q / .35) ** 2) if z > 0 else .06 * math.exp(-(q / .35) ** 2)
        out.append((x * r, y * r, z * .27 + dz))
    base = c.aggiungi(out, [], mat("g2"))
    for k, fa in enumerate(f):
        g = math.degrees(math.atan2(sum(out[i][1] for i in fa), sum(out[i][0] for i in fa)))
        m = mat("g1" if int((g + 382.5) // 45) % 2 else "g2")                # spicchi alterni
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + i for i in fa]), c.m.append(c.mats.index(m)), c.bordo.append(True)
    c.Tu([(0, 0, .14), (.01, -.01, .28), (.07, -.02, .36)], [.060, .042, .050], "g3", 7)
    c.E(-.13, -.05, .255, .12, .07, .022, "g3", Ry(-16) @ Rz(20), 8, 5)


def _cuscino(c):
    M = T((0, 0, .30)) @ Rx(-38)
    s = 2.0 if c.g else 1.0                                                  # gonfio diventa quasi una palla
    To(c, [(-.13 * s, 0), (-.11 * s, .17), (-.05 * s, .32), (0, .36), (.05 * s, .32), (.115 * s, .18), (.10 * s, .04), (.09 * s, 0)], lambda j, i: "g1" if i % 4 < 2 else "g2", 24, asse_y(M))
    c.aggiungi(*toro(.355, .026, 24, 6), mat("g3"), M=M)
    p = M @ Vector((0, -.115 * s, 0))
    c.E(*p, .055, .055, .055, "g3", seg=9, an=6)


def _mappamondo(c):
    R, M = .27, T((0, 0, .46)) @ Ry(18)
    c.To([(0, .20), (.035, .20), (.06, .12), (.10, .045), (.20, .035)], "g3", 14)
    E(c, 0, 0, 0, R, R, R, "g1", seg=18, an=12, M=M)
    H = ("sfera", 0, 0, 0, R, R, R)
    A = M @ Rx(-38)
    for poli, x, z in (([(-.10, .07), (-.02, .11), (.06, .08), (.04, .02), (.00, .00), (.03, -.05), (-.02, -.12), (-.06, -.04), (-.11, .01)], -.09, .02),
                       ([(-.05, .09), (.04, .10), (.09, .04), (.05, -.02), (.04, -.10), (-.02, -.06), (-.06, .01)], .14, .03),
                       ([(-.05, .01), (.02, .03), (.05, 0), (0, -.03)], -.01, .20), ([(-.04, .02), (.04, .03), (.03, -.03), (-.03, -.03)], .10, -.17)):
        decal(c, H, poli, x, z, "g3", .012, M=A)
    An(c, 0, 0, 0, R + .05, .018, "g4", 24, 5, M=M)
    for s in (-1, 1):
        E(c, 0, 0, s * (R + .05), .032, .032, .032, "g4", seg=8, an=5, M=M)


def _teiera(c):
    c.To([(0, .15), (.03, .17)], "g3", 12)
    c.To([(.02, .14), (.08, .25), (.19, .295), (.30, .26), (.38, .16), (.40, .14)], lambda j, i: "g1" if j == 2 else "g2", 16)
    c.To([(.375, .165), (.40, .17), (.445, .10), (.46, .04)], "g3", 14)
    c.E(0, 0, .495, .048, .048, .045, "g1", seg=9, an=6)
    c.Tu([(-.22, 0, .13), (-.34, 0, .20), (-.38, 0, .32), (-.46, 0, .38)], [.085, .060, .044, .046], "g2", 8)
    c.Tu([(.22, 0, .32), (.36, 0, .37), (.43, 0, .27), (.37, 0, .15), (.24, 0, .11)], .030, "g3", 7)


def _pouf(c):
    for a in range(4):
        c.To([(0, .035), (.07, .045)], "g4", 7, T((.23 * math.cos(rad(45 + 90 * a)), .23 * math.sin(rad(45 + 90 * a)), 0)))
    c.To([(.05, .30), (.08, .345), (.22, .385), (.36, .345), (.39, .31), (.425, .18), (.415, 0)], lambda j, i: ("g1" if i % 6 < 3 else "g2"), 24)
    c.aggiungi(*anello(ellisse(.335, .335, 24), .022), mat("g3"), M=T((0, 0, .385)))
    c.aggiungi(*anello(ellisse(.315, .315, 24), .020), mat("g3"), M=T((0, 0, .075)))
    c.E(0, 0, .42, .060, .060, .034, "g1", seg=10, an=5)


def _gomitolo(c):
    R, z = .30, .30
    c.E(0, 0, z, R, R, R, "g2", seg=16, an=11)
    for k, (gx, gz, off) in enumerate(((20, 0, 0), (32, 8, .10), (8, -8, -.10), (70, 50, .02), (76, 62, .12), (64, 40, -.09), (62, -55, .16), (80, -40, .22))):
        r = math.sqrt(R * R - off * off)
        c.aggiungi(*toro(r, .024, 20, 4), mat("g1" if k % 3 else "g3"), M=T((0, 0, z)) @ Rz(gz) @ Rx(gx - 40) @ T((0, off, 0)), contorno=k % 2 == 0)
    Tu(c, liscia([(.16, -.20, .05), (.30, -.28, .025), (.40, -.18, .025), (.36, -.04, .025), (.46, .04, .025)], [1] * 5, 4)[0], .024, "g3", 6)
    for s in (-1, 1):
        c.Tu([(s * .02, .10, .42), (s * .25, .12, .78)], [.016, .018], "g4", 6)
        c.E(s * .25, .12, .79, .036, .036, .036, "g1", seg=8, an=5)


def _ficus(c):
    c.To([(0, .13), (.20, .185), (.205, .21), (.265, .21), (.265, .17)], "g3", 14)
    c.To([(.24, .17), (.255, 0)], "g4", 12, cont=False)
    Tu(c, [(0, .03, .22), (.02, .05, .45), (-.01, .07, .62)], [.030, .026, .018], "g4", 6)
    # foglie larghe a ventaglio, girate verso chi guarda: due metà di tono diverso lungo la costola
    for k, (a, x, z, L) in enumerate(((90, 0, .60, .34), (38, .01, .56, .33), (142, -.01, .56, .33), (-4, .02, .44, .36), (184, -.02, .44, .36), (62, .0, .40, .27), (118, .0, .40, .27))):
        M = T((x, .06 - .030 * k, z)) @ Rx(-30) @ Rx(90) @ Rz(a) @ Ry(8)
        for s in (-1, 1):
            pts = [(0, 0), (.16 * L, s * .22 * L), (.42 * L, s * .36 * L), (.72 * L, s * .28 * L), (.95 * L, s * .09 * L), (1.06 * L, 0)]
            if s < 0:
                pts.reverse()
            v = [(p[0], p[1], h + .22 * abs(p[1]) - .35 * p[0] ** 2) for h in (-.016, .016) for p in pts]
            n = len(pts)
            f = [[n + i for i in reversed(range(n))], list(range(n))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
            c.aggiungi(*_dritte(v, f), mat("g1" if s * math.cos(rad(a)) > .1 or (abs(math.cos(rad(a))) < .1 and s < 0) else "g2"), M=M)


def _dritte(v, f):
    """Rimette a posto le normali di un pezzetto chiuso."""
    bm = bmesh.new()
    bv = [bm.verts.new(p) for p in v]
    for q in f:
        bm.faces.new([bv[i] for i in q])
    return da_bm(bm)


def _lampada(c):
    c.To([(0, .19), (.03, .19), (.055, .08), (.07, .03)], "g3", 14)
    c.To([(.06, .020), (.62, .020)], "g4", 7)
    c.To([(.53, .215), (.545, .245), (.57, .245), (.84, .135), (.86, .12), (.86, 0)], lambda j, i: "g3" if j == 1 else ("g1" if i % 4 < 2 else "g2"), 16)
    c.E(0, 0, .885, .028, .028, .030, "g4", seg=7, an=5)
    c.Tu([(.13, -.13, .56), (.13, -.13, .44)], .008, "g4", 5)
    c.E(.13, -.13, .425, .026, .026, .030, "g3", seg=7, an=5)


def _salsicciotto(c):
    """Paraspifferi: un lungo salame di stoffa a toppe, legato ai due capi e un po' piegato."""
    P = [(-.42, .05, .17), (-.24, -.04, .17), (0, -.08, .17), (.24, -.04, .17), (.42, .05, .17)]
    stoffa(c, P, [.10, .165, .170, .165, .10], ["g2", "g1", "g2", "g3"], 1.0, 12, 4, 2)
    for s in (-1, 1):
        d = Vector((s * .9, .45, 0)).normalized()
        a = Vector((s * .42, .05, .17))
        Tu(c, [a - d * .02, a + d * .035], .062, "g4", 9)
        Tu(c, [a + d * .03, a + d * .07, a + d * .12], [.045, .085, .105], "g1", 9)
    B(c, .0, -.215, .24, .13, .05, .13, "g3", .01, Rx(-35))


def _ombrello(c):
    M = Ry(9) @ Rx(-24)
    seg = 16
    v, f = [], []
    prof = [(.05, .018), (.09, .050), (.30, .135), (.50, .215), (.58, .195), (.63, .03)]
    for z, r in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            q = r * (1.0 if k % 2 else .62)
            zz = z - (.05 if (z == .60 and k % 2) else 0)
            v.append((q * math.cos(a), q * math.sin(a), zz))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            f.append([a, b, b + seg, a + seg])
    f += [list(reversed(range(seg))), [(len(prof) - 1) * seg + k for k in range(seg)]]
    base = c.aggiungi([tuple(M @ Vector(p)) for p in v], [], mat("g2"))
    for i, q in enumerate(f):
        m = mat("g1" if i % 4 < 2 else "g2")
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + k for k in q]), c.m.append(c.mats.index(m)), c.bordo.append(True)
    c.aggiungi(*tornio([(.30, .140), (.315, .160), (.365, .182), (.38, .165)], 16), mat("g4"), M=M)
    c.Tu([M @ Vector(p) for p in ((0, 0, .0), (0, 0, .10))], .017, "g4", 6)
    c.Tu([M @ Vector(p) for p in ((0, 0, .60), (0, 0, .78), (.03, 0, .865), (.11, 0, .89), (.18, 0, .84), (.185, 0, .74))], [.028, .030, .036, .038, .038, .036], "g3", 8)


def _chitarra(c):
    M = Rx(-22)
    if c.g:
        c.aggiungi(*sfera(16, 11), mat("g2"), M=M @ T((0, 0, .24)) @ Sc(.27, .14, .25))
        c.aggiungi(*sfera(14, 9), mat("g2"), M=M @ T((0, 0, .46)) @ Sc(.20, .13, .17))
        y = -.13
    else:
        poli = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            z = .30 - .30 * math.cos(a)
            t = z / .60
            w = .225 * math.sin(math.pi * min(1, t * 1.0)) ** .55 * (1.12 - .42 * t) - .055 * math.exp(-((t - .62) / .13) ** 2)
            poli.append(((1 if math.sin(a) >= 0 else -1) * max(.0, w), z))
        poli = [p for i, p in enumerate(poli) if i not in (0, 18)]
        pannello(c, poli, .08, .15, "g2", M=M)
        pannello(c, [(x * .86, .30 + (z - .30) * .90) for x, z in poli], -.071, .010, "g1", False, M)
        y = -.085
    pannello(c, ellisse(.068, .068, 14, x=0, z=.38), y + .004, .012, "g4", False, M)
    c.aggiungi(*blocco(.17, .03, .035, .01), mat("g4"), M=M @ T((0, y - .008, .17)))
    c.aggiungi(*blocco(.065, .05, .36, .012), mat("g3"), M=M @ T((0, y + .005, .63)))
    c.aggiungi(*blocco(.125, .055, .135, .02), mat("g4"), M=M @ T((0, y + .012, .845)))
    for s in (-1, 1):
        for z in (.81, .87):
            E(c, s * .083, y + .01, z, .024, .020, .018, "g1", seg=7, an=5, M=M)
    for x in (-.018, 0, .018):
        Tu(c, [(x, y - .030, .17), (x, y - .030, .80)], .0035, "g1", 4, False, M)


def _pendolo(c):
    c.B(0, 0, .065, .37, .27, .13, "g3", .025)
    c.B(0, 0, .34, .26, .21, .50, "g2", .025)
    c.B(0, 0, .69, .35, .26, .28, "g2", .03)
    c.B(0, 0, .845, .39, .29, .05, "g3", .015)
    c.E(0, 0, .870, .14, .10, .055, "g3", seg=10, an=6)
    for s in (-1, 1):
        c.E(s * .155, -.06, .89, .030, .030, .035, "g1", seg=7, an=5)
    d = .03 if c.g else 0
    To(c, [(0, .118), (.02, .118), (.026, .10)], "g1", 18, asse_y(T((0, -.125 - d, .695))))
    for a, L, r in ((125, .060, .011), (35, .085, .009)):
        Tu(c, [(0, -.160 - d, .695), (L * math.cos(rad(a)), -.160 - d, .695 + L * math.sin(rad(a)))], r, "g4", 5, False)
    c.B(0, -.098, .33, .165, .03, .38, "g4", .02, cont=False)
    Tu(c, [(0, -.125 - d, .46), (.035, -.125 - d, .25)], .009, "g1", 5, False)
    To(c, [(0, .052), (.014, .052)], "g1", 12, asse_y(T((.037, -.122 - d, .235))), cont=False)


def _radio(c):
    c.B(0, 0, .25, .70, .27, .40, "g2", .055)
    for s in (-1, 1):
        c.E(s * .25, 0, .03, .045, .07, .035, "g4", seg=8, an=5)
    c.B(-.14, -.135, .25, .34, .03, .28, "g4", .02, cont=False)
    for i in range(5):
        c.B(-.14, -.155, .145 + .052 * i, .31, .02, .024, "g1", .004, cont=False)
    To(c, [(0, .095), (.024, .095), (.03, .08)], "g1", 16, asse_y(T((.20, -.13, .31))))
    Tu(c, [(.20, -.170, .31), (.25, -.170, .36)], .011, "g4", 5, False)
    for x in (.15, .25):
        To(c, [(0, .036), (.035, .032)], "g4", 9, asse_y(T((x, -.13, .145))))
    c.Tu([(-.24, 0, .43), (-.22, 0, .53), (0, 0, .56), (.22, 0, .53), (.24, 0, .43)], .024, "g3", 7)
    c.Tu([(.30, .08, .43), (.36, .08, .76)], .011, "g4", 5)
    c.E(.36, .08, .77, .024, .024, .024, "g1", seg=7, an=5)


def _televisore(c):
    for x in (-1, 1):
        for y in (-1, 1):
            c.Tu([(x * .22, y * .12, .17), (x * .29, y * .16, .0)], [.034, .020], "g4", 6)
    c.B(0, 0, .39, .72, .42, .48, "g2", .07)
    c.B(-.075, -.205, .395, .47, .03, .37, "g3", .035, cont=False)
    E(c, -.075, -.205, .395, .205, .055, .155, "g4", seg=16, an=9, cont=False)
    decal(c, ("sfera", -.075, -.205, .395, .205, .055, .155), [(-.10, .03), (-.03, .09), (.01, .09), (-.07, .01)], -.03, .03, "g1", .006)
    for z in (.50, .40):
        To(c, [(0, .040), (.04, .036)], "g1", 10, asse_y(T((.255, -.20, z))))
    for i in range(3):
        c.B(.255, -.212, .24 + .035 * i, .09, .02, .014, "g4", .003, cont=False)
    c.E(0, .05, .635, .07, .06, .03, "g3", seg=9, an=5)
    for s in (-1, 1):
        c.Tu([(0, .05, .64), (s * .19, .07, .87)], .012, "g4", 5)
        c.E(s * .19, .07, .88, .030, .030, .030, "g1", seg=7, an=5)


def _valigia(c):
    c.B(0, 0, .26, .74, .28, .48, "g2", .05)
    c.B(0, 0, .26, .755, .05, .495, "g4", .02)
    for s in (-1, 1):
        c.B(s * .20, 0, .26, .075, .30, .50, "g3", .012)
        c.B(s * .20, -.155, .36, .060, .03, .060, "g1", .01)
        for z in (.06, .46):
            c.E(s * .345, -.10, z, .060, .070, .060, "g4", seg=8, an=5)
    c.Tu([(-.11, 0, .49), (-.10, 0, .57), (.10, 0, .57), (.11, 0, .49)], .026, "g4", 7)
    c.B(0, -.142, .20, .17, .02, .11, "g1", .01, Ry(-6), cont=False)


def _libro(c):
    M = Rz(-24)
    def b(x, y, z, sx, sy, sz, col, bb=.01, cont=True):
        p = M @ Vector((x, y, z))
        c.B(p.x, p.y, p.z, sx, sy, sz, col, bb, M, cont)
    b(.01, 0, .32, .47, .20, .58, "g1", .01)
    for z in range(4):
        b(.018, 0, .14 + .12 * z, .472, .165, .010, "g3", .002, False)
    b(0, -.115, .32, .52, .045, .64, "g2", .015)
    b(0, .115, .32, .52, .045, .64, "g2", .015)
    b(-.25, 0, .32, .06, .25, .64, "g3", .025)
    b(.03, -.143, .40, .30, .016, .22, "g1", .01, False)
    b(.03, -.150, .43, .20, .016, .026, "g4", .003, False)
    b(.03, -.150, .375, .13, .016, .020, "g4", .003, False)
    b(.03, -.143, .15, .30, .016, .03, "g3", .004, False)
    p = [M @ Vector(q) for q in ((.10, -.02, .62), (.10, -.05, .67), (.12, -.10, .60))]
    c.Tu(p, [.022, .024, .026], "g4", 5)


def _tostapane(c):
    for s in (-1, 1):
        c.B(s * .22, 0, .03, .10, .28, .06, "g4", .015)
    c.B(0, 0, .23, .66, .38, .36, "g2", .09)
    c.B(0, 0, .10, .68, .40, .07, "g3", .03)
    for y, z, g in ((-.075, .50, 4), (.085, .47, -3)):
        B(c, 0, y, .405, .46, .085, .02, "g4", .006, cont=False) if not c.g else None
        c.B(-.01, y, z - .02, .36, .055, .20, "g1", .03, Ry(g))
        c.B(-.01, y - .028, z - .015, .28, .014, .13, "g3", .004, Ry(g), False)
    c.B(.335, -.02, .26, .03, .05, .17, "g4", .01, cont=False)
    c.B(.365, -.02, .30, .07, .10, .045, "g3", .015)
    To(c, [(0, .050), (.03, .046)], "g1", 12, asse_y(T((.16, -.19 - (.03 if c.g else 0), .25))))
    for i in range(2):
        c.B(-.10, -.192, .22 + .055 * i, .22, .02, .020, "g3", .004, cont=False)


def _poltroncina(c):
    for x in (-1, 1):
        for y in (-1, 1):
            c.Tu([(x * .25, y * .18, .10), (x * .28, y * .21, 0)], [.036, .022], "g4", 6)
    c.B(0, 0, .18, .66, .52, .17, "g3", .04)
    c.B(0, .20, .44, .66, .17, .52, "g2", .07)
    c.B(0, -.05, .30, .44, .42, .12, "g1", .05)
    for s in (-1, 1):
        c.B(s * .29, -.03, .31, .16, .50, .30, "g2", .06)
    for x in (-.13, .13):
        c.E(x, .110, .52, .024, .018, .024, "g4", seg=7, an=5, cont=False)


_FATTE = {}


def sagoma(nome, gonfia=False):
    """Una delle diciotto cose, in grigi da tingere."""
    c = Forma(gonfia)
    globals()["_" + nome](c)
    return c.fine(.75 if nome in SAGOME["quadrata"] else .45 if nome == "pendolo" else 0.0, {"cuscino": .36, "zucca": .47}.get(nome, .43))


def _albero(nome, gonfia):
    if (nome, gonfia) not in _FATTE:
        c = sagoma(nome, gonfia)
        _FATTE[nome, gonfia] = (c, BVHTree.FromPolygons([Vector(p) for p in c.v], c.f))
    return _FATTE[nome, gonfia]


def _raggio(albero, x, w):
    """Punto e normale visti dalla camera alle coordinate di schermo (x, w)."""
    h = albero.ray_cast(Vector((x, 0, 0)) + SU * w - VERSO * 5, VERSO)
    if h[0] is None:
        return None, None
    n = h[1] if h[1].dot(VERSO) < 0 else -h[1]
    return h[0], n


# dove stanno gli occhi e il segno del colore: (x, z) di un punto sulla mezzeria della cosa
ANCORE = {"zucca": ((0, .20), (.20, .05)), "cuscino": ((0, .42), (.17, .17)), "mappamondo": ((0, .50), (.12, .05)), "teiera": ((0, .30), (.13, .10)), "pouf": ((0, .24), (.20, .07)), "gomitolo": ((0, .34), (.17, .12)),
          "ficus": ((0, .56), (.08, .12)), "lampada": ((0, .70), (.08, .02)), "salsicciotto": ((-.18, .21), (.22, .15)), "ombrello": ((.07, .54), (.05, .22)), "chitarra": ((0, .25), (.12, .06)), "pendolo": ((0, .33), (.09, .05)),
          "radio": ((-.13, .30), (.25, .06)), "televisore": ((-.075, .42), (.25, .18)), "valigia": ((0, .38), (.20, .10)), "libro": ((.0, .42), (.14, .10)), "tostapane": ((0, .30), (.21, .08)), "poltroncina": ((0, .52), (.22, .14))}


def ancora(nome, che="occhi", gonfia=False):
    """Punto della superficie dove il canvas appoggia gli occhietti o il segno del colore."""
    c, t = _albero(nome, gonfia)
    if gonfia:
        h = max(p[2] for p in c.v)
        x, z = (0, h * .60) if che == "occhi" else (.17, h * .20)
    else:
        x, z = ANCORE[nome][0 if che == "occhi" else 1]
    p, n = _raggio(t, x, Vector((x, 0, z)).dot(SU))
    return (p if p is not None else Vector((x, 0, z))) - VERSO * .14


# --- i tre strati di pelle ---
def strato(nome, pelle="dura", gonfia=False):
    """Lo strato da sovrapporre alla sagoma: dura = riflesso lucido, morbida = maglia, pelosa = pelo."""
    base, t = _albero(nome, gonfia)
    return _strato(base, t, pelle)


def _strato(base, t, pelle):
    c = Costruttore()
    xs = [p[0] for p in base.v]
    ws = [Vector(p).dot(SU) for p in base.v]
    x0, x1, w0, w1 = min(xs), max(xs), min(ws), max(ws)

    def bordi(w):
        q = [x0 + (x1 - x0) * i / 60 for i in range(61) if _raggio(t, x0 + (x1 - x0) * i / 60, w)[0] is not None]
        return (q[0], q[-1]) if q else None

    if pelle == "dura":
        m = luminoso_colore("#FFFFFF", .95)
        for a, b, r0 in ((.50, .80, .030), (.36, .41, .026)):              # colpo di luce lungo il fianco sinistro
            pt = []
            for i in range(7):
                w = w0 + (w1 - w0) * (a + (b - a) * i / 6)
                lr = bordi(w)
                if lr is None:
                    continue
                L = lr[1] - lr[0]
                p, n = _raggio(t, lr[0] + max(.030, L * .17), w)
                if p is not None and (not pt or (p - pt[-1]).length < .16):
                    pt.append(p + n * .004)
            if len(pt) > 1:
                rr = [r0 * (.35 + .65 * math.sin(math.pi * (i + .5) / len(pt))) for i in range(len(pt))]
                c.aggiungi(*tubo(pt, rr, 6), m, contorno=False)
        w = w0 + (w1 - w0) * .72                                            # scintilla a quattro punte a destra
        lr = bordi(w)
        x = lr[1] - (lr[1] - lr[0]) * .12
        p, n = _raggio(t, x, w)
        if p is not None:
            stella = []
            for i in range(8):
                r = .125 if i % 2 == 0 else .032
                stella.append((r * math.sin(math.pi * i / 4), r * math.cos(math.pi * i / 4)))
            pannello(c, stella, 0, .012, m, False, T(p - VERSO * .07) @ FRONTE)
    elif pelle == "morbida":                                                # maglia: file di V, chiare, e una riga scura fra colonna e colonna
        px, pw, aperto = .088, .074, .036
        for i in range(-8, 9):
            for j in range(40):
                x, w = i * px, w0 + .02 + j * pw
                if w > w1:
                    break
                for s in (-1, 1):
                    q = []
                    for dx, dw in ((s * aperto, .040), (s * aperto, .006), (s * .003, -.036), (s * .003, -.002)):
                        p, n = _raggio(t, x + dx, w + dw)
                        if p is None or n.dot(VERSO) > -.28:
                            q = None
                            break
                        q.append(p + n * .010 - VERSO * .004)
                    if not q or max((q[k] - q[k - 1]).length for k in range(4)) > .12:
                        continue
                    if s > 0:
                        q.reverse()
                    c.aggiungi(q, [[0, 1, 2, 3]], mat("g1" if s < 0 else "g3"), contorno=False)
    else:                                                                   # pelo: ciuffetti su tutto quello che si vede e sul contorno
        rnd = random.Random(7)
        tri = []
        tot = 0
        for f in base.f:
            for k in range(1, len(f) - 1):
                a, b, d = (Vector(base.v[f[i]]) for i in (0, k, k + 1))
                n = (b - a).cross(d - a)
                ar = n.length / 2
                if ar < 1e-7:
                    continue
                n.normalize()
                if n.dot(VERSO) > .15:
                    continue
                tot += ar
                tri.append((tot, a, b, d, n))
        presi = []
        for _ in range(2600):
            k = rnd.random() * tot
            lo, hi = 0, len(tri) - 1
            while lo < hi:
                mm = (lo + hi) // 2
                if tri[mm][0] < k:
                    lo = mm + 1
                else:
                    hi = mm
            _, a, b, d, n = tri[lo]
            u, v = rnd.random(), rnd.random()
            if u + v > 1:
                u, v = 1 - u, 1 - v
            p = a + (b - a) * u + (d - a) * v
            if any((p - q).length < .060 for q, _ in presi):
                continue
            h = t.ray_cast(p - VERSO * 3, VERSO)
            if h[0] is not None and (h[0] - p).dot(VERSO) < -.05:          # coperto da un altro pezzo
                continue
            presi.append((p, n))
            if len(presi) >= 230:
                break
        for p, n in presi:
            d = (n * .85 + Vector((rnd.uniform(-.25, .25), rnd.uniform(-.2, .2), -.55))).normalized()
            L = rnd.uniform(.066, .094)
            b = p - n * .012
            piega = b + d * L * .55 + n * .012
            punta = b + d * L + Vector((0, 0, -.022))
            lato = d.cross(n)
            lato = lato.normalized() if lato.length > .01 else Vector((1, 0, 0))
            r = .025
            v = [b + lato * r, b - lato * r, b + n * r * 1.1, piega + lato * r * .75, piega - lato * r * .75, piega + n * r * .9, punta]
            fs = [[0, 2, 5, 3], [2, 1, 4, 5], [1, 0, 3, 4], [3, 5, 6], [5, 4, 6], [4, 3, 6]]
            bm = bmesh.new()
            bv = [bm.verts.new(q) for q in v]
            for q in fs + [[0, 1, 2]]:
                bm.faces.new([bv[i] for i in q])
            c.aggiungi(*da_bm(bm), mat(rnd.choice(("g1", "g2", "g2", "g3"))), contorno=abs(n.dot(VERSO)) < .30)
    return c


# --- occhietti, bocche e segni (piatti, di fronte) ---
def occhietti(tipo="aperti", d=.085, k=1.25):
    c = Costruttore()
    for s in (-1, 1):
        if tipo == "chiusi":
            Tu(c, [(s * d + .050 * k * math.cos(rad(a)), -.01, .018 * k - .036 * k * math.sin(rad(a))) for a in range(0, 181, 30)], .0125 * k, "inchiostro", 5, False)
        else:
            pannello(c, ellisse(.056 * k, .064 * k, 14, x=s * d), 0, .012, luminoso_colore("#FFFFFF", .95))
            pannello(c, ellisse(.032 * k, .040 * k, 12, x=s * d, z=-.006), -.012, .008, "inchiostro", False)
            pannello(c, ellisse(.012 * k, .012 * k, 7, x=s * d + .012, z=.012), -.020, .006, luminoso_colore("#FFFFFF", .95), False)
    return c


def bocca_cosa(tipo="contenta", k=1.15):
    c = Costruttore()
    if tipo == "contenta":
        pannello(c, [(-.066 * k, .020 * k), (.066 * k, .020 * k)] + ellisse(.066 * k, .060 * k, 9, 350, 190, 0, .016 * k), 0, .012, "bocca")
        pannello(c, ellisse(.032 * k, .018 * k, 8, z=-.024 * k), -.012, .006, "lingua", False)
    elif tipo == "stupita":
        pannello(c, ellisse(.026 * k, .032 * k, 11), 0, .012, "bocca")
    else:
        Tu(c, [(.052 * k * math.cos(rad(a)), -.01, -.030 * k + .038 * k * math.sin(rad(a))) for a in range(20, 161, 20)], .0125 * k, "inchiostro", 5, False)
    return c


def _goccia(r, n=16, x=0, z=0):
    out = ellisse(r * .78, r * .78, n, -205, 25, 0, -r * .28)
    return [(x + a, z + b) for a, b in out + [(0, r * 1.15)]]


def _cuore(r, x=0, z=0):
    out = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        out.append((x + r * .066 * 16 * math.sin(t) ** 3, z + r * .066 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + .04 * r))
    return out


def _foglia(r, x=0, z=0):
    a = [(r * .62 * math.sin(math.pi * i / 8), -r * .85 + 2.0 * r * i / 8) for i in range(9)]
    return [(x + p, z + q) for p, q in a + [(-p, q) for p, q in reversed(a[1:-1])]]


def _raggiera(r0, r1, n, x=0, z=0):
    return [(x + (r1 if i % 2 else r0) * math.sin(math.pi * i / n), z + (r1 if i % 2 else r0) * math.cos(math.pi * i / n)) for i in range(2 * n)]


def gettone(nome):
    """Bottone rotondo col segno di un tratto, raggio .15: si cuce sulle cose (i colori) e si legge nelle idee."""
    c = Costruttore()
    To(c, [(0, .150), (.022, .150), (.034, .136)], "crema_3", 22, asse_y())
    y, s = -.030, .014
    if nome == "blu":
        pannello(c, _goccia(.085, z=-.005), y, s, "blu", False)
        pannello(c, ellisse(.014, .024, 7, x=-.026, z=-.030), y - s, .004, "crema_3", False)
    elif nome == "giallo":
        pannello(c, _raggiera(.082, .118, 10), y, s, "giallo", False)
        pannello(c, ellisse(.056, .056, 16), y - s, .006, "senape_2", False)
    elif nome == "rosso":
        pannello(c, _cuore(.100), y, s, "rosso", False)
    elif nome == "verde":
        pannello(c, [(a * .77 - b * .64, a * .64 + b * .77) for a, b in _foglia(.105)], y, s, "verde", False)
        Tu(c, [(.072, y - s, -.088), (-.045, y - s, .055)], .008, "crema_3", 4, False)
    elif nome == "tonda":
        pannello(c, ellisse(.085, .085, 20), y, s, "malva", False)
    elif nome == "lunga":
        pannello(c, [(a * .77 - b * .64, a * .64 + b * .77) for a, b in arrotondato(.085, .235, .042, 4)], y, s, "malva", False)
    elif nome == "quadrata":
        pannello(c, arrotondato(.145, .145, .015, 2), y, s, "malva", False)
    elif nome == "morbida":                                                 # due V di maglia
        for dz in (-.050, .025):
            for q in (-1, 1):
                pannello(c, [(q * .085, dz + .060), (q * .085, dz + .018), (0, dz - .045), (0, dz - .003)], y, s, "malva", False)
    elif nome == "dura":                                                    # gemma che luccica
        pannello(c, [(-.055, .070), (.055, .070), (.095, .020), (0, -.095), (-.095, .020)], y, s, "malva", False)
        pannello(c, [(-.055, .060), (-.010, .060), (-.030, .016), (-.078, .016)], y - s, .004, "malva_ch", False)
    else:                                                                   # pelosa: palla di ciuffi
        pannello(c, _raggiera(.062, .108, 11), y, s, "malva", False)
    return c



# ---------------------------------------------------------------------------
# Ummo: mezzo uovo e mezzo sofà
# ---------------------------------------------------------------------------
POSE = ("guarda", "capisce", "porta", "fiero", "saluta")
PRESA = (0.0, -.56, .50)                                                    # dove tiene l'attrezzo nella posa «porta»
_PROFILO = [(.22, 0), (.23, .22), (.28, .34), (.38, .415), (.50, .445), (.64, .440), (.78, .415), (.90, .375), (1.02, .315), (1.12, .245), (1.20, .165), (1.26, .085), (1.285, 0)]
_SCHIACCIA = .90
R_OCCHIO = .235
# quanto si piega il corpo in ogni posa e dove guarda l'occhio
_PIEGA = {"guarda": Ry(5) @ Rx(7), "capisce": Ry(-3) @ Rx(-5), "porta": Rx(3), "fiero": Rx(-8), "saluta": Ry(-4)}
_MIRA = {"guarda": (.060, -.045), "capisce": (.0, .010), "porta": (.0, -.050), "fiero": (.0, .015), "saluta": (.015, .0)}
_CORPO = {p: T((0, 0, .25)) @ _PIEGA[p] @ T((0, 0, -.25)) for p in POSE}
M_OCCHIO = {p: _CORPO[p] @ T((0, -.215, .955)) @ Rx(-34) for p in POSE}


def _raggio_uovo(z):
    for (z0, r0), (z1, r1) in zip(_PROFILO[:-1], _PROFILO[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.0


def _sull_uovo(g, z, h=0.0):
    r = _raggio_uovo(z) + h
    return Vector((r * math.cos(rad(g)), r * _SCHIACCIA * math.sin(rad(g)), z))


def _bottoni_sofa():
    righe = [(1.17, [-90 + 72 * k + 36 for k in range(5)]), (1.00, [-28, 20, 68, 112, 160, 208]), (.78, [-8, 42, 90, 138, 188]), (.58, [-32, 15, 65, 115, 165, 212])]
    return [[_sull_uovo(g, z) for g in gg] for z, gg in righe]


def _uovo(c, M):
    """Il corpo imbottito: un uovo con i bottoni da divano che tirano la stoffa."""
    righe = _bottoni_sofa()
    bot = [b for q in righe for b in q]
    pieghe = [(a, b) for q0, q1 in zip(righe[:-1], righe[1:]) for a in q0 for b in q1 if (a - b).length < .40]
    fitto = []
    for (z0, r0), (z1, r1) in zip(_PROFILO[:-1], _PROFILO[1:]):
        n = 2 if z1 - z0 > .13 else 1
        fitto += [(z0 + (z1 - z0) * i / n, r0 + (r1 - r0) * i / n) for i in range(n)]
    fitto.append(_PROFILO[-1])
    v, f = tornio(fitto, 24)
    out = []
    for p in v:
        p = Vector((p[0], p[1] * _SCHIACCIA, p[2]))
        g = .012
        for b in bot:
            g -= .050 * math.exp(-((p - b).length / .070) ** 2)
        q = min((((p - a) - (b - a) * max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared))).length for a, b in pieghe), default=1)
        g -= .020 * math.exp(-(q / .035) ** 2)
        k = Vector((p.x, p.y, (p.z - .65) * .6))
        out.append(tuple(p + k.normalized() * g) if k.length > .01 else tuple(p))
    c.aggiungi(out, f, mat("malva"), M=M)
    for b in bot:
        k = Vector((b.x, b.y, (b.z - .65) * .6)).normalized()
        if b.y < .12 or b.z > 1.1:                                          # quelli sulla schiena non si vedono mai: resta la fossetta
            E(c, *(b - k * .024), .034, .034, .034, "malva_ch", seg=6, an=3, M=M, cont=False)


def _gamba(c, x, y):
    To(c, [(0, .034), (.035, .052), (.065, .030), (.14, .068), (.25, .050)], "legno_2", 7, T((x, y, 0)))


def _mano_ummo(c, p, d, k=1.0, dito=False):
    """Manina a muffola con tre dita corte; d = verso delle dita."""
    p, d = Vector(p), Vector(d).normalized()
    lato = d.cross(Vector((0, -1, .35))).normalized()
    E(c, *p, .078 * k, .070 * k, .078 * k, "malva_2", seg=7, an=5)
    if dito:                                                                # pugno chiuso, indice su e pollice di lato
        a = p + lato * .030 * k + d * .030 * k
        Tu(c, [a, a + d * .175 * k], [.040 * k, .032 * k], "malva_2", 6)
        a = p - lato * .045 * k
        Tu(c, [a, a + (d * .5 - lato).normalized() * .085 * k], [.036 * k, .030 * k], "malva_2", 6)
        return
    for i in (-1, 0, 1):
        a = p + lato * i * .046 * k + d * .035 * k
        L = .075
        Tu(c, [a, a + (d + lato * i * .25).normalized() * L * k], [.034 * k, .028 * k], "malva_2", 5)


def _braccio_ummo(c, pti, d, dito=False, M=I4):
    p, r = liscia([M @ Vector(q) for q in pti], [.075] + [.058] * (len(pti) - 1), 3)
    Tu(c, p, r, "malva_2", 6)
    _mano_ummo(c, p[-1], d, dito=dito)


def ummo(posa="guarda", occhio=True):
    """L'ospite. Le zampe e i braccioli stanno fermi, l'uovo si piega e le braccia molli fanno la posa."""
    c = Costruttore()
    M = _CORPO[posa]
    for x in (-1, 1):
        for y in (-1, 1):
            _gamba(c, x * .40, y * .22 + .04)
    # il sofà: fusto, due braccioli a rotolo col bottone davanti
    B(c, 0, .05, .31, 1.00, .56, .17, "malva_3", .06, cont=False)
    for s in (-1, 1):
        B(c, s * .47, .04, .39, .19, .56, .22, "malva", .05)
        To(c, [(-.30, .10), (-.28, .125), (.28, .125), (.30, .10)], "malva_2", 12, T((s * .475, .04, .515)) @ Rx(90))
        To(c, [(.295, .088), (.312, .075)], "malva_3", 14, T((s * .475, .04, .515)) @ Rx(90), cont=False)
        E(c, s * .475, -.275, .515, .036, .022, .036, "crema", seg=9, an=5, cont=False)
    _uovo(c, M)
    # cordoncino e nappa in cima
    Tu(c, [(0, 0, 1.27), (.01, 0, 1.33)], [.035, .028], "malva_3", 7, M=M)
    E(c, .012, 0, 1.355, .050, .050, .042, "crema", seg=9, an=6, M=M)
    # pancia
    H = ("sfera", 0, 0, .54, .462, .462 * _SCHIACCIA, .62)
    if posa == "capisce":
        decal(c, H, ellisse(.280, .190, 18), 0, .420, "malva_ch", .012, M=M, anelli=(.5, 1))
        decal(c, H, ellisse(.250, .162, 18), 0, .420, luminoso_colore("#FFF1CC", 1.0), .022, M=M, anelli=(.5, 1))
    else:
        decal(c, H, ellisse(.265, .195, 18), 0, .440, "malva_2", .012, M=M, anelli=(.5, 1))
    # bocca, sotto l'occhio
    k = 1.35
    if posa == "guarda":
        bocca(c, H, .02, .675, k * .95, "o", M)
    elif posa == "porta":
        tratto(c, H, arco(0, .700, .060, .035, 205, 335, 7), .014, h=.014, M=M)
    else:
        bocca(c, H, 0, .690, k * (1.15 if posa == "capisce" else 1.0), "aperta", M)
    for s in (-1, 1):
        decal(c, H, ellisse(.052, .034, 8), s * .215, .700, "rosa", .016, M=M)
    if occhio:
        c.unisci(_occhio(posa), M_OCCHIO[posa])
    if posa == "guarda":                                                    # una mano al mento, l'altra abbandonata sul bracciolo
        _braccio_ummo(c, [M @ Vector(q) for q in ((.38, -.06, .74), (.56, -.20, .60), (.44, -.40, .58), (.235, -.43, .60))], (-.55, 0, .85))
        _braccio_ummo(c, [M @ Vector(q) for q in ((-.38, -.06, .74), (-.60, -.12, .70), (-.68, -.24, .52), (-.60, -.34, .38))], (.2, -.3, -.9))
    elif posa == "capisce":                                                 # dito alzato: ha capito
        _braccio_ummo(c, [M @ Vector(q) for q in ((.38, -.04, .76), (.58, -.10, .72), (.68, -.14, .92), (.62, -.16, 1.10))], (-.05, .1, 1), True)
        _braccio_ummo(c, [M @ Vector(q) for q in ((-.38, -.04, .76), (-.60, -.10, .66), (-.72, -.18, .80), (-.68, -.24, .96))], (-.3, 0, 1))
    elif posa == "porta":
        for s in (-1, 1):
            _braccio_ummo(c, [(s * .38, -.08, .72), (s * .52, -.26, .58), (s * .42, -.46, .47), (s * .25, -.54, .44)], (-s * .7, -.5, .45))
    elif posa == "fiero":                                                   # mani sui fianchi
        for s in (-1, 1):
            _braccio_ummo(c, [M @ Vector(q) for q in ((s * .38, -.04, .78), (s * .64, -.10, .80), (s * .74, -.18, .64), (s * .54, -.30, .56))], (-s * .9, -.1, -.3))
    else:
        _braccio_ummo(c, [M @ Vector(q) for q in ((-.38, -.04, .76), (-.60, -.10, .78), (-.74, -.14, .96), (-.72, -.16, 1.14))], (-.2, .1, 1))
        _braccio_ummo(c, [M @ Vector(q) for q in ((.38, -.06, .72), (.58, -.16, .64), (.68, -.26, .50), (.68, -.30, .40))], (0, 0, -1))
        _valigetta(c, T((.68, -.30, .05)))
    return c


def _valigetta(c, M):
    B(c, 0, 0, .13, .36, .15, .24, "senape", .035, M=M)
    B(c, 0, 0, .13, .37, .025, .25, "legno", .01, M=M)
    for s in (-1, 1):
        B(c, s * .11, -.005, .13, .035, .165, .255, "legno_2", .006, M=M)
    Tu(c, [(-.07, 0, .25), (-.06, 0, .30), (.06, 0, .30), (.07, 0, .25)], .018, "legno", 6, M=M)
    c.unisci(_stella_mare(), M @ T((0, -.088, .13)))


def _stella_mare():
    c = Costruttore()
    pannello(c, _raggiera(.030, .066, 5), 0, .010, "crema", False)
    return c


def _palpebra(a0, a1, r, n=4, seg=12):
    """Spicchio di sfera attorno all'asse x, da a0 ad a1 gradi sopra la linea dello sguardo (-y)."""
    v, f = [], []
    for i in range(n + 1):
        a = rad(a0 + (a1 - a0) * i / n)
        for k in range(seg + 1):
            u = math.pi * (k / seg - .5)
            q = r * math.cos(u) + .004
            v.append((r * math.sin(u), -q * math.cos(a), q * math.sin(a)))
    for i in range(n):
        for k in range(seg):
            p = i * (seg + 1) + k
            f.append([p, p + 1, p + seg + 2, p + seg + 1])
    return v, f


def _occhio(posa):
    """L'occhio solo, enorme, centrato nell'origine e rivolto a -y."""
    c = Costruttore()
    R = R_OCCHIO
    E(c, 0, 0, 0, R, R, R, "crema_3", seg=16, an=10, cont=False)
    H = ("sfera", 0, 0, 0, R, R, R)
    gx, gz = _MIRA[posa]
    g = 1.10 if posa == "capisce" else 1.0
    decal(c, H, ellisse(.128 * g, .128 * g, 16), gx, gz, "avocado", .006, anelli=(.5, 1))
    decal(c, H, ellisse(.104 * g, .104 * g, 16), gx, gz, "avocado_2", .011, anelli=(.5, 1))
    decal(c, H, ellisse(.070 * g, .070 * g, 14), gx, gz, "inchiostro", .016, anelli=(.5, 1))
    m = luminoso_colore("#FFFFFF", .95)
    decal(c, H, ellisse(.032, .036, 10), gx - .040, gz + .050, m, .022)
    decal(c, H, ellisse(.015, .015, 8), gx + .040, gz - .035, m, .022)
    su, giu = {"guarda": (48, None), "capisce": (74, None), "porta": (36, None), "fiero": (30, -36), "saluta": (52, -52)}[posa]
    v, f = _palpebra(su, 175, R * 1.07)
    c.aggiungi(v, [list(reversed(q)) for q in f], mat("malva_2"))
    _orlo(c, su, R * 1.08)
    if giu:
        v, f = _palpebra(-165, giu, R * 1.07)
        c.aggiungi(v, [list(reversed(q)) for q in f], mat("malva_2"))
        _orlo(c, giu, R * 1.08)
    return c


def _orlo(c, a, r, col="malva_3", s=.013):
    Tu(c, [(r * math.sin(u), -r * math.cos(u) * math.cos(rad(a)), r * math.cos(u) * math.sin(rad(a))) for u in [math.pi * (k / 14 - .5) * .97 for k in range(0, 15, 2)]], s, col, 5, False)


def ummo_palpebra():
    """Occhi chiusi: il ritaglio da mettere sull'occhio di qualunque posa."""
    c = Costruttore()
    R = R_OCCHIO * 1.14
    v, f = _palpebra(-28, 175, R, 8)
    c.aggiungi(v, [list(reversed(q)) for q in f], mat("malva_2"))
    v, f = _palpebra(-165, -28, R * .995, 6)
    c.aggiungi(v, [list(reversed(q)) for q in f], mat("malva"))
    _orlo(c, -28, R * 1.01, "inchiostro", .017)
    for u in (-50, -25, 0, 25, 50):                                         # ciglia
        d = Vector((math.sin(rad(u)), -math.cos(rad(u)) * math.cos(rad(28)), -math.cos(rad(u)) * math.sin(rad(28))))
        Tu(c, [d * R, d * (R + .055) + Vector((0, 0, -.035))], [.013, .007], "inchiostro", 5, False)
    return c


def occhiali(tipo="colore"):
    """Gli occhiali dicono a che cosa bada Ummo: spicchi colorati, triangolo e cerchio, montatura di pelo."""
    c = Costruttore()
    y, R = -.085, .275
    if tipo == "colore":
        v, f = toro(R, .046, 32, 8)
        for i, col in enumerate(("blu", "giallo", "rosso", "verde")):
            q = [k for k in range(32) if ((k + 4) // 8) % 4 == i]
            uso = [list(f[k * 8 + j]) for k in q for j in range(8)]
            c.aggiungi(v, uso, mat(col), M=T((0, y, 0)))
        for a in (45, 135, 225, 315):
            E(c, R * math.cos(rad(a)), y, R * math.sin(rad(a)), .052, .052, .052, "crema", seg=8, an=6)
    elif tipo == "forma":
        An(c, 0, y, 0, R - .012, .030, "crema", 26, 7)
        L = .60
        tri = [(L * math.sin(rad(a)), L * math.cos(rad(a)) - .02) for a in (0, 120, 240)]
        for i in range(3):
            a, b = Vector(tri[i]), Vector(tri[(i + 1) % 3])
            Tu(c, [(a.x, y - .02, a.y), (b.x, y - .02, b.y)], .038, "arancio", 8)
        for p in tri:
            E(c, p[0], y - .02, p[1], .052, .052, .052, "arancio", seg=9, an=6)
    else:
        rnd = random.Random(3)
        An(c, 0, y, 0, R, .050, "legno_2", 24, 7)
        for giro, rr, L in ((0, .05, .10), (1, .0, .09), (2, -.035, .055)):
            for k in range(22):
                a = 2 * math.pi * (k + .33 * giro) / 22 + rnd.uniform(-.05, .05)
                d = Vector((math.cos(a), 0, math.sin(a)))
                p = d * (R + rr) + Vector((0, y - .030 - .012 * giro, 0))
                e = (d * (1 if giro < 2 else -.45) + Vector((rnd.uniform(-.25, .25), -.45, rnd.uniform(-.3, .05)))).normalized()
                Tu(c, [p - e * .02, p + e * L * .6, p + e * L + Vector((0, 0, -.015))], [.034, .024, .003], ("legno_4", "legno_2", "legno_4")[giro], 5, giro == 0)
    for s in (-1, 1):                                                       # stanghette
        if tipo != "forma":
            Tu(c, [(s * (R + .02), y + .01, .0), (s * (R + .035), .20, -.02)], .018, {"colore": "crema", "pelle": "legno"}[tipo], 5)
    return c


def berrettino():
    """Il berretto da notte: sull'idea che stasera dorme (e sulla testa di Ummo). Origine al centro dell'orlo."""
    c = Costruttore()
    An(c, 0, 0, 0, .165, .042, "crema_3", 18, 7, M=Rx(90))
    stoffa(c, [(0, 0, .0), (.005, 0, .12), (.05, 0, .24), (.16, 0, .30), (.27, -.01, .22)], [.165, .150, .115, .070, .028], ["malva", "crema"], 1, 12, 4, 3)
    E(c, .285, -.01, .180, .058, .058, .058, "crema_3", seg=10, an=7)
    return c


# ---------------------------------------------------------------------------
# Zia Ottavia e il gatto
# ---------------------------------------------------------------------------
def zia_corpo():
    """Solo la vestaglia, in grigio: si tinge come le altre cose."""
    c = Costruttore()
    To(c, [(.05, .27), (.07, .30), (.20, .285), (.36, .27), (.44, .24)], lambda j, i: "g1" if i % 4 < 2 else "g2", 18, T((0, -.13, 0)) @ Sc(1, .72, 1))
    E(c, 0, -.08, .43, .275, .27, .12, "g2", seg=14, an=8)
    To(c, [(.40, .20), (.50, .225), (.64, .215), (.74, .175), (.80, .09)], "g2", 14, T((0, .05, 0)) @ Sc(1, .82, 1))
    c.aggiungi(*anello(ellisse(.216, .180, 18), .024), mat("g4"), M=T((0, .05, .52)))
    for s in (-1, 1):                                                       # bavero e maniche larghe
        Tu(c, [(s * .11, -.02, .81), (s * .10, -.13, .70), (s * .02, -.165, .54)], [.045, .050, .024], "g1", 7)
        p, r = liscia([(s * .19, .04, .72), (s * .32, -.04, .58), (s * .25, -.20, .535), (s * .13, -.27, .565)], [.075, .078, .080, .082], 3)
        Tu(c, p, r, "g2", 9)
        Tu(c, [p[-1] - (p[-1] - p[-2]).normalized() * .01, p[-1] + (p[-1] - p[-2]).normalized() * .025], .092, "g1", 9)
    for z in (.20, .30):
        E(c, .0, -.345 + .02 * (z > .25), z, .024, .016, .024, "g4", seg=7, an=5, cont=False)
    return c


def zia_dettagli():
    """La sedia, le mani con la tazzina, le pantofole: non si tingono."""
    c = Costruttore()
    for x in (-1, 1):
        for y in (-1, 1):
            Tu(c, [(x * .22, y * .18 + .06, .34), (x * .26, y * .22 + .06, 0)], [.030, .020], "legno", 6)
    B(c, 0, .06, .345, .56, .46, .06, "legno_2", .02)
    for s in (-1, 1):
        Tu(c, [(s * .24, .27, .34), (s * .26, .31, .86)], [.026, .022], "legno", 6)
    B(c, 0, .30, .72, .54, .05, .26, "legno_2", .02, Rx(-5))
    for s in (-1, 1):                                                       # pantofole col pompon
        E(c, s * .11, -.36, .050, .078, .115, .050, "moquette_2", seg=10, an=6)
        E(c, s * .11, -.43, .095, .036, .036, .034, "crema_3", seg=8, an=5)
        E(c, s * .105, -.31, .575, .052, .050, .048, "pelle_1", seg=9, an=6)
    To(c, [(.0, .10), (.012, .125), (.022, .125)], "crema_3", 14, T((0, -.345, .570)))
    To(c, [(.02, .045), (.05, .072), (.10, .085), (.10, .070), (.085, .070), (.085, 0)], lambda j, i: "legno_3" if j >= 4 else ("arancio" if j == 1 else "crema_3"), 14, T((0, -.345, .570)))
    return c


_TESTA = T((0, -.02, .97)) @ Rx(-34)


def zia_testa(faccia="serena"):
    """serena | perplessa | offesa | commossa; stessa origine del corpo."""
    c = Costruttore()
    M = _TESTA @ {"serena": Ry(0), "perplessa": Ry(9), "offesa": Ry(-4) @ Rx(-4), "commossa": Ry(-7)}[faccia]
    Tu(c, [(0, .03, .76), (0, .0, .88)], .070, "pelle_1", 8)
    TH = ("sfera", 0, 0, 0, .215, .195, .200)
    E(c, 0, .045, .035, .240, .200, .215, "capelli", seg=12, an=7, M=M)
    E(c, 0, 0, 0, .215, .195, .200, "pelle_1", seg=14, an=9, M=M)
    for s in (-1, 1):
        E(c, s * .215, .0, -.02, .034, .030, .045, "pelle_1", seg=8, an=6, M=M)
        E(c, s * .222, -.02, -.085, .024, .024, .028, "ottone", seg=7, an=5, M=M)
    # bigodini: una fila sulla fronte, due sopra, uno per lato
    for x, y, z, g, L in ((0, -.085, .215, 0, .150), (-.155, -.055, .165, 38, .125), (.155, -.055, .165, -38, .125), (-.085, .075, .265, 12, .140), (.085, .075, .265, -12, .140), (-.235, .040, .055, 82, .120), (.235, .040, .055, -82, .120)):
        R = M @ T((x, y, z)) @ Ry(-g)
        To(c, [(-L / 2, .060), (L / 2, .060)], "capelli", 9, asse_x(R))
        for q in (-1, 1):
            To(c, [(-.016, .074), (.016, .074)], "arancio", 9, asse_x(R @ T((q * L * .36, 0, 0))), cont=False)
    # occhi, occhiali a mezzaluna, naso, bocca
    tipo = {"serena": "felici", "perplessa": "aperti", "offesa": "cattivi", "commossa": "aperti"}[faccia]
    occhi(c, TH, 0, .015, .085, 1.15 if faccia != "commossa" else 1.35, tipo, M, guarda={"perplessa": (-.012, -.006), "offesa": (.012, 0)}.get(faccia, (0, 0)))
    for s in (-1, 1):
        p = sup(TH, s * .088, .010, .030)
        An(c, *p, .070, .010, "ottone", 14, 4, sz=.92, cont=False, M=M)
    Tu(c, [sup(TH, -.022, .012, .034), sup(TH, .022, .012, .034)], .010, "ottone", 5, False, M)
    E(c, 0, -.200, -.045, .034, .032, .030, "guancia", seg=8, an=6, cont=False, M=M)
    guance(c, TH, 0, -.065, .125, 1.25, M=M)
    if faccia == "serena":
        bocca(c, TH, 0, -.100, 1.15, "sorriso", M)
    elif faccia == "perplessa":
        bocca(c, TH, .01, -.108, .80, "onda", M)
        tratto(c, TH, [(-.135, .088), (-.085, .102), (-.040, .090)], .012, "capelli_2", .018, M)
        tratto(c, TH, [(.040, .112), (.085, .138), (.135, .122)], .012, "capelli_2", .018, M)
    elif faccia == "offesa":
        bocca(c, TH, 0, -.112, 1.10, "broncio", M)
    else:
        bocca(c, TH, 0, -.100, 1.10, "aperta", M)
        for s in (-1, 1):                                                   # lacrimoni
            p = sup(TH, s * .135, -.035, .020)
            E(c, *p, .020, .014, .028, "ghiaccio", seg=8, an=6, cont=False, M=M)
            tratto(c, TH, [(s * .045, .108), (s * .085, .112), (s * .130, .088)], .012, "capelli_2", .018, M)
    return c


def zia(faccia="serena", colore=None):
    """La zia intera, per la scena e per il .glb."""
    c = tingi(zia_corpo(), colore) if colore else zia_corpo()
    c.unisci(zia_dettagli())
    c.unisci(zia_testa(faccia))
    return c


def gatto(posa="steso"):
    """Il gatto lungo, di traverso sul suo posto: steso (sonnecchia) | offeso (testa alta, coda gonfia). In grigio, si tinge."""
    c = Costruttore()
    P = [(-.20, .0, .15), (-.05, .035, .155), (.12, .035, .155), (.28, .0, .145), (.37, -.04, .12)]
    stoffa(c, P, [.120, .135, .140, .145, .090], ["g2", "g2", "g3"], .95, 12, 4, 1)
    for x, s in ((-.26, -1), (-.14, 1)):                                    # zampe davanti allungate
        Tu(c, [(x + .06, -.05, .09), (x, -.17, .055), (x - .03, -.24, .050)], [.055, .046, .050], "g1" if s < 0 else "g2", 8)
    E(c, .25, -.11, .085, .11, .070, .070, "g2", seg=10, an=7)
    E(c, .19, -.175, .045, .070, .038, .036, "g1", seg=9, an=6)
    if posa == "steso":
        Tu(c, *liscia([(.38, .02, .10), (.50, -.08, .06), (.46, -.24, .05), (.30, -.30, .045), (.20, -.27, .045)], [.050, .046, .042, .040, .034], 4)[0:2], "g3", 7)
        H0 = T((-.33, -.09, .225)) @ Rz(-12) @ Rx(-16) @ Ry(-8)
    else:
        Tu(c, *liscia([(.38, .02, .12), (.49, .06, .24), (.46, .06, .42), (.52, .05, .56)], [.050, .066, .085, .030], 4)[0:2], "g3", 8)
        H0 = T((-.31, -.05, .33)) @ Rz(-8) @ Rx(-20)
        Tu(c, [(-.20, .0, .17), (-.29, -.03, .28)], [.105, .085], "g2", 9)
    TH = ("sfera", 0, 0, 0, .165, .140, .135)
    E(c, 0, 0, 0, .165, .140, .135, "g2", seg=14, an=10, M=H0)
    for s in (-1, 1):
        g = 24 if posa == "steso" else 50
        M = H0 @ T((s * .100, .01, .095)) @ Ry(s * g)
        c.aggiungi(*tornio([(0, .060), (.060, .038), (.118, 0)], 5), mat("g3"), M=M @ Sc(1, .6, 1))
        E(c, s * .040, -.125, -.045, .048, .034, .036, "g1", seg=9, an=6, cont=False, M=H0)
        for dz in (-.012, .012):
            Tu(c, [(s * .085, -.120, -.040 + dz), (s * .235, -.125, -.030 + dz * 2.6)], .0055, "g4", 4, False, H0)
    for x in (-.045, 0, .045):                                              # righe sulla fronte
        tratto(c, TH, [(x * .8, .075), (x, .118)], .012, "g3", .006, H0)
    E(c, 0, -.150, -.022, .020, .016, .014, "g4", seg=7, an=5, cont=False, M=H0)
    occhi(c, TH, 0, .030, .070, .95, "chiusi" if posa == "steso" else "cattivi", H0)
    if posa == "offeso":
        bocca(c, TH, 0, -.082, .62, "broncio", H0)
    return c


# ---------------------------------------------------------------------------
# Attrezzi (larghi 0,7) e nuvolette delle voglie
# ---------------------------------------------------------------------------
ATTREZZI = ("annaffiatoio", "coperta", "pompa", "pennello", "cera")
VOGLIE = {"annaffiatoio": "sete", "coperta": "freddo", "pompa": "sgonfia", "pennello": "sbiadita", "cera": "impolverata"}


def attrezzo(nome):
    c = Costruttore()
    globals()["_a_" + nome](c)
    return c


def _a_annaffiatoio(c):
    """Becco a sinistra, in (-.42, 0, .44): da lì esce l'acqua."""
    To(c, [(0, .175), (.03, .195), (.25, .165), (.27, .175), (.295, .175), (.295, .145), (.27, .145), (.27, 0)], lambda j, i: "blu_3" if j in (0, 5, 6) else ("blu_2" if j in (2, 3) else "blu"), 16, T((.06, 0, 0)))
    Tu(c, [(-.06, 0, .09), (-.24, 0, .22), (-.35, 0, .36)], [.058, .040, .034], "blu", 8)
    R = T((-.36, 0, .375)) @ Ry(-48)
    To(c, [(0, .034), (.045, .080), (.062, .080), (.062, 0)], lambda j, i: "ottone" if j >= 2 else "blu_2", 12, R)
    for a in range(5):
        E(c, .042 * math.cos(rad(72 * a)), .042 * math.sin(rad(72 * a)), .064, .010, .010, .006, "legno_3", seg=5, an=4, cont=False, M=R)
    Tu(c, *liscia([(.20, 0, .26), (.34, 0, .30), (.36, 0, .17), (.23, 0, .07)], [.022] * 4, 4)[0:2], "blu_3", 7)
    Tu(c, *liscia([(-.08, 0, .27), (-.02, 0, .41), (.14, 0, .41), (.20, 0, .27)], [.020] * 4, 4)[0:2], "blu_3", 7)
    An(c, .06, 0, .15, .186, .012, "blu_2", 18, 5, cont=False, M=T((.06, 0, .15)) @ Rx(90) @ T((-.06, 0, -.15)))


def _a_coperta(c):
    """Coperta a quadri piegata in quattro, con la frangia e un angolo che ricade."""
    L, P = .66, .46
    for z, k in ((.045, 1.0), (.115, .985)):
        B(c, 0, 0, z, L * k, P * k, .075, "crema" if z < .1 else "arancio", .030)
    n, m = 9, 7
    def q(i, j):
        x, y = -L / 2 + L * i / (n - 1), -P / 2 + P * j / (m - 1)
        giu = .05 * max(0, (abs(x) - L * .40) / (L * .1)) ** 2 + .05 * max(0, (-y - P * .36) / (P * .14)) ** 2
        return (x * 1.02, y * 1.03, .185 + .010 * math.sin(i * 1.5) * math.cos(j * 1.3) - giu)
    foglio(c, [[q(i, j) for j in range(m)] for i in range(n)], .05, lambda i, j: (("moquette", "arancio"), ("arancio", "crema"))[i % 2][j % 2], "moquette_3")
    for i in range(12):                                                     # frangia
        x = -L / 2 + .03 + (L - .06) * i / 11
        Tu(c, [(x, -P / 2 - .005, .115), (x + .006, -P / 2 - .040, .050), (x, -P / 2 - .050, .008)], [.017, .015, .010], "crema_3", 5)


def _a_pompa(c):
    """Pompa da bicicletta con il tubo arrotolato."""
    B(c, -.06, 0, .025, .44, .14, .05, "legno_3", .015)
    To(c, [(.03, .075), (.06, .085), (.09, .068), (.42, .068), (.43, .085), (.475, .085), (.49, .04)], lambda j, i: "ottone" if j in (0, 1, 4) else ("crema" if j in (2,) else "ottone"), 14, T((-.06, 0, 0)))
    for z in (.16, .30):
        To(c, [(z, .072), (z + .035, .072)], "moquette", 14, T((-.06, 0, 0)), cont=False)
    To(c, [(.47, .022), (.66, .022)], "acciaio_2", 8, T((-.06, 0, 0)))
    for s in (-1, 1):
        To(c, [(0, .030), (.03, .040), (.14, .042), (.17, .030)], "legno_2", 9, T((-.06, 0, .675)) @ Ry(s * 90))
    E(c, -.06, 0, .675, .045, .045, .045, "ottone", seg=9, an=6)
    p, r = liscia([(.0, -.02, .10), (.14, -.06, .07), (.30, -.05, .16), (.34, .0, .32), (.22, .02, .42), (.14, -.03, .32), (.22, -.10, .22), (.36, -.13, .24)], [.026] * 8, 4)
    Tu(c, p, r, "bruno", 7)
    d = (p[-1] - p[-2]).normalized()
    Tu(c, [p[-1], p[-1] + d * .07], [.036, .024], "ottone", 7)


def _a_pennello(c):
    """Barattolo di vernice gialla col pennello appoggiato sopra."""
    To(c, [(0, .185), (.02, .195), (.27, .195), (.285, .210), (.305, .210), (.305, .180), (.285, .180), (.285, 0)], lambda j, i: "giallo" if j >= 6 else ("acciaio" if j in (0, 3, 4, 5) else "crema_3"), 18, T((.08, 0, 0)))
    To(c, [(.08, .200), (.20, .200)], "giallo", 18, T((.08, 0, 0)), cont=False)
    for a, L in ((-60, .10), (-95, .17), (-120, .08), (-35, .06)):          # colature
        p = Vector((.08 + .203 * math.cos(rad(a)), .203 * math.sin(rad(a)), .30))
        Tu(c, [p, p - Vector((0, 0, L))], [.022, .026], "giallo", 6, False)
    Tu(c, *liscia([(-.11, 0, .27), (-.16, -.16, .16), (.08, -.25, .10), (.32, -.16, .16), (.27, 0, .27)], [.009] * 5, 4)[0:2], "acciaio", 5)
    M = T((.02, -.04, .345)) @ Rz(14) @ Ry(-4)                              # pennello di traverso, setole a sinistra
    To(c, [(.02, .032), (.10, .046), (.30, .034), (.40, .046), (.44, .020)], "legno_2", 9, asse_x(M))
    B(c, -.045, 0, 0, .14, .150, .060, "acciaio_2", .01, M=M)
    stoffa(c, [M @ Vector(p) for p in ((-.11, 0, 0), (-.22, 0, -.005), (-.27, 0, -.01))], [.070, .082, .078], ["setola"], .42, 8, 2)
    stoffa(c, [M @ Vector(p) for p in ((-.25, 0, -.006), (-.33, 0, -.014), (-.39, 0, -.022))], [.090, .084, .040], ["giallo"], .48, 8, 2)


def _a_cera(c):
    """Scatola tonda di cera aperta, col coperchio appoggiato dietro."""
    To(c, [(0, .225), (.015, .240), (.12, .240), (.135, .225), (.135, .205), (.115, .200), (.125, 0)], lambda j, i: "cera" if j >= 5 else ("ottone" if j in (0, 3, 4) else "moquette_3"), 20, T((-.08, -.06, 0)))
    To(c, [(.045, .245), (.09, .245)], "crema", 20, T((-.08, -.06, 0)), cont=False)
    E(c, -.13, -.08, .128, .09, .07, .022, "crema_3", seg=10, an=5, cont=False)
    M = T((.17, .10, .215)) @ Rz(-12) @ Rx(-24)                             # coperchio in piedi col lustro disegnato
    To(c, [(-.05, .235), (.0, .240), (.03, .225)], lambda j, i: "moquette_3" if j < 1 else "ottone", 22, asse_y(M))
    To(c, [(.028, .190), (.036, .185)], "crema", 22, asse_y(M), cont=False)
    c.unisci(_quattropunte(.150, "moquette"), M @ T((-.01, -.042, .0)))
    c.unisci(_quattropunte(.065, "moquette"), M @ T((.095, -.042, .085)))
    stoffa(c, [(.06, -.25, .05), (.20, -.24, .07), (.34, -.20, .045)], [.055, .085, .050], ["senape_4", "crema_3"], .55, 9, 3, 2)   # lo straccio


def _quattropunte(r, col):
    c = Costruttore()
    pannello(c, [((r if i % 2 == 0 else r * .25) * math.sin(math.pi * i / 4), (r if i % 2 == 0 else r * .25) * math.cos(math.pi * i / 4)) for i in range(8)], 0, .010, col, False)
    return c


def voglia(nome):
    """Nuvoletta con la voglia disegnata dentro; il codino punta in basso a sinistra, origine sulla sua punta."""
    c = Costruttore()
    M = T((.17, 0, .34))
    poli = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        k = 1 + .085 * abs(math.cos(4 * a + .4)) ** .7
        poli.append((.255 * k * math.cos(a), .215 * k * math.sin(a)))
    pannello(c, poli, 0, .03, "crema_3", M=M)
    pannello(c, ellisse(.052, .045, 12, x=-.125, z=-.262), 0, .03, "crema_3", M=M)
    pannello(c, ellisse(.028, .025, 10, x=-.165, z=-.322), 0, .03, "crema_3", M=M)
    y = -.032
    if nome == "sete":
        pannello(c, _goccia(.135, z=-.010), y, .020, "blu", M=M)
        pannello(c, ellisse(.022, .038, 8, x=-.045, z=-.055), y - .020, .005, "ghiaccio", False, M)
    elif nome == "freddo":
        for a in (0, 60, 120):
            R = M @ Ry(a)
            Tu(c, [(0, y - .015, -.160), (0, y - .015, .160)], .018, "blu_2", 6, M=R)
            for s in (-1, 1):
                for q in (-1, 1):
                    Tu(c, [(0, y - .015, s * .085), (q * .048, y - .015, s * .135)], .013, "blu_2", 5, False, R)
    elif nome == "sgonfia":                                                 # ruota a terra: il copertone si spancia in basso
        gomma = [(.135 * math.sin(rad(a)), .015 + .135 * math.cos(rad(a))) for a in range(-125, 126, 14)] + [(.165, -.105), (.150, -.135), (-.150, -.135), (-.165, -.105)]
        pannello(c, gomma, y, .020, "bruno", M=M)
        pannello(c, [(.088 * math.sin(rad(a)), .018 + .088 * math.cos(rad(a))) for a in range(0, 360, 20)], y - .020, .006, "crema_2", False, M)
        for a in (0, 60, 120):
            Tu(c, [(.084 * math.sin(rad(a)), y - .028, .018 + .084 * math.cos(rad(a))), (-.084 * math.sin(rad(a)), y - .028, .018 - .084 * math.cos(rad(a)))], .007, "acciaio", 4, False, M)
        pannello(c, ellisse(.024, .024, 10, z=.018), y - .030, .010, "moquette", False, M)
        for s in (-1, 1):                                                   # l'aria che scappa
            Tu(c, [M @ Vector((s * q, y - .01, z)) for q, z in ((.165, -.06), (.190, -.045), (.205, -.065))], .010, "acciaio", 5, False)
    elif nome == "sbiadita":                                                # una pennellata che si perde
        for i, col in enumerate(("giallo", "#F7DC86", "#F4E7BE")):
            pannello(c, [(-.165 + .105 * i, -.085), (-.060 + .105 * i, -.085), (-.045 + .105 * i, .085), (-.150 + .105 * i, .085)], y - .001 * i, .020, _colore(col), i == 0, M)
        for i in range(4):
            pannello(c, [(.120 + (i % 2) * .03, -.085 + .043 * i), (.215 - (i % 2) * .025, -.070 + .043 * i), (.120 + (i % 2) * .03, -.050 + .043 * i)], y - .004, .020, _colore("#F4E7BE"), False, M)
        Tu(c, [(-.115, y - .01, -.08), (-.118, y - .01, -.145)], [.022, .026], "giallo", 6, False, M)
    else:                                                                   # sbuffi di polvere
        for x, z, r, col in ((-.075, -.035, .080, "polvere"), (.070, -.045, .088, "polvere"), (.0, .030, .092, "polvere_2"), (-.120, .050, .030, "polvere_2"), (.130, .065, .034, "polvere"), (.055, .140, .020, "polvere_2")):
            E(c, x, y - .02, z, r, .030, r * .88, col, seg=12, an=7, M=M, cont=r > .05)
    return c


def _colore(esa):
    if esa in COL:
        return mat(esa)
    return materiale("c" + esa, esa, rough=.9)


# ---------------------------------------------------------------------------
# Il cartellino dell'idea
# ---------------------------------------------------------------------------
CASELLE = {"attrezzo": (-.42, .17), "tratto": (.40, .17), "esempio-1": (-.19, -.33), "esempio-2": (.19, -.33), "berretto": (.56, .52)}


def cartellino(codino=True):
    """Cartellino malva: attrezzo, freccia, tratto; sotto, le due caselle degli esempi. Piatto, centrato nell'origine."""
    c = Costruttore()
    w, h = 1.50, 1.12
    poli = arrotondato(w, h, .16, 6)
    pannello(c, poli, 0, .05, "malva")
    if codino:
        pannello(c, [(-.24, -h / 2 + .03), (.02, -h / 2 + .03), (-.20, -h / 2 - .20)], .004, .045, "malva")
    pannello(c, arrotondato(w - .09, h - .09, .125, 6), -.050, .008, "malva_2", False)
    x, z = CASELLE["attrezzo"]
    pannello(c, ellisse(.285, .285, 28, x=x, z=z), -.058, .012, "crema_3", False)
    x, z = CASELLE["tratto"]
    pannello(c, [(x + a, z + b) for a, b in arrotondato(.46, .46, .10, 5)], -.058, .012, "crema_3", False)
    pannello(c, [(-.095, .135), (.03, .135), (.03, .075), (.135, .17), (.03, .265), (.03, .205), (-.095, .205)], -.058, .018, "crema", False)
    for n in ("esempio-1", "esempio-2"):
        x, z = CASELLE[n]
        pannello(c, [(x + a, z + b) for a, b in arrotondato(.33, .33, .06, 4)], -.058, .012, "crema", False)
    return c


# ---------------------------------------------------------------------------
# Il salotto
# ---------------------------------------------------------------------------
PASSO = (.96, .93)
POSTI = [[(-1.44 + .96 * i, 1.24 - .93 * j) for i in range(4)] for j in range(4)]   # POSTI[riga][colonna]: la riga 0 è quella in fondo
MOQUETTE = (-2.62, 1.76)                                                    # dove comincia e finisce in profondità
Y_PARETE = 2.86
LARGO = {False: 4.40, True: 7.90}
Z_MENSOLA = 2.98


def pavimento(larga=False, posti=True):
    """Moquette a cerchi larghi coi sedici tondini crema, e la fascia di parquet davanti alla parete."""
    c = Costruttore()
    W = LARGO[larga]
    y0, y1 = MOQUETTE
    lastra(c, ret(-W / 2, W / 2, y0, y1), -.10, .10, "moquette")

    def piatto(poli, z, col):                                               # solo la faccia di sopra
        c.aggiungi([(a, b, z) for a, b in poli], [list(range(len(poli)))], mat(col), contorno=False)
    passo, n = 1.92, 4 if larga else 2
    for i in range(-n, n + 1):
        for j in range(-1, 2):
            cx, cy = i * passo / 2, .31 - .465 + j * passo * .97
            if (i + j) % 2:
                continue
            for k, (r, col) in enumerate(((.93, "moquette_3"), (.80, "moquette_2"), (.62, "moquette"), (.44, "moquette_4"), (.27, "moquette_3"))):
                p = [(max(-W / 2, min(W / 2, a)), max(y0, min(y1, b))) for a, b in ellisse(r, r, 36, x=cx, z=cy)]
                lisci = [q for a, q in enumerate(p) if (Vector(q) - Vector(p[a - 1])).length > 1e-4]
                if len(lisci) > 3:
                    piatto(lisci, .002 + .0015 * k, col)
    if posti:
        for riga in POSTI:
            for x, y in riga:
                v, f = tornio([(.0, .405), (.022, .395)], 26)
                c.aggiungi(v, f[1:], mat("crema_2"), M=T((x, y, 0)), contorno=False)
                piatto(ellisse(.335, .335, 26, x=x, z=y), .026, "crema")
    # parquet: doghe lunghe
    Y = [y1, y1 + .28, y1 + .56, y1 + .84, Y_PARETE + .05]
    for a, (q0, q1) in enumerate(zip(Y[:-1], Y[1:])):
        x = -W / 2 - .5 * (a % 2)
        b = a
        while x < W / 2:
            x2 = x + 1.3
            lastra(c, ret(max(x, -W / 2), min(x2, W / 2), q0, q1 - .008), -.10, .092, ("legno_4", "legno_2")[b % 2] if a % 2 else ("legno_2", "legno_4")[b % 2])
            x, b = x2, b + 1
    lastra(c, ret(-W / 2, W / 2, y1, Y_PARETE), -.10, .085, "legno_3")
    B(c, 0, y1, .012, W, .045, .024, "ottone", .004, cont=False)
    return c


def parete(larga=False, alta=4.15):
    """Pannelli di legno in basso, carta a onde senape sopra."""
    c = Costruttore()
    W, y = LARGO[larga], Y_PARETE
    pannello(c, ret(-W / 2, W / 2, 0, alta), y + .12, .10, "senape")
    H = .98
    n = round(W / .44)
    for i in range(n):
        x = -W / 2 + W * (i + .5) / n
        B(c, x, y, H / 2, W / n - .022, .05, H, "legno" if i % 2 else "legno_2", .012, cont=False)
    B(c, 0, y - .02, .06, W, .07, .12, "legno_3", .012, cont=False)
    B(c, 0, y - .03, H + .02, W, .10, .07, "legno_4", .02, cont=False)
    # onde: fasce sinuose una sull'altra
    def onda(z, k):
        m = int(W / .11)
        return [(-W / 2 + W * i / m, z + .085 * math.sin(2 * math.pi * (-W / 2 + W * i / m) / .88 + k)) for i in range(m + 1)]
    z, k = H + .14, 0
    for col, h in [("senape_2", .15), ("crema_2", .045), ("senape_3", .17), ("senape", .10)] * 9:
        if z + h > alta - .1:
            break
        if col != "senape":
            a, b = onda(z, 0), onda(z + h, 0)
            v = [(p[0], y + .012, p[1]) for p in a] + [(p[0], y + .012, p[1]) for p in b]
            o = len(a)
            c.aggiungi(v, [[i, i + 1, o + i + 1, o + i] for i in range(o - 1)], mat(col), contorno=False)
        z += h
    return c


LUCI_FINESTRA = {"mattina": ["#BFE3E6", "#DDF0E2", "#FBF0CF"], "sera": ["#C65A4A", "#EE8F4E", "#FBC766"], "notte": ["#1F2A4D", "#2E3C68", "#465684"]}


def finestra(luce_="mattina"):
    """Finestra con gli angoli tondi e le tende; origine al centro del davanzale, la parete è a y = 0."""
    c = Costruttore()
    w, h = 1.16, .98
    z0 = .06
    cielo = LUCI_FINESTRA[luce_]
    dentro = [(a, z0 + h / 2 + b) for a, b in arrotondato(w, h, .20, 6)]
    pannello(c, dentro, -.01, .02, luminoso_colore(cielo[0], 1.0), False)

    def taglia(z):
        """La parte del vetro sotto la quota z."""
        return [(a, min(b, z)) for a, b in dentro]
    for i, z in enumerate((z0 + h * .66, z0 + h * .38)):
        q = []
        for p in taglia(z):
            if not q or (Vector(p) - Vector(q[-1])).length > 1e-4:
                q.append(p)
        x0 = max(a for a, b in dentro if b <= z)
        q = [p for p in q if not (abs(p[1] - z) < 1e-6 and abs(p[0]) > x0 + 1e-6)]
        pannello(c, q, -.030 - .002 * i, .004, luminoso_colore(cielo[i + 1], 1.0), False)
    scuro = luce_ == "notte"
    for cx, r, col in ((-.34, .42, "#4D6B52" if scuro else "#A9C26E"), (.30, .50, "#3E5A48" if scuro else "#8FAE5A")):
        poli = [(max(-w / 2 + .03, min(w / 2 - .03, cx + r * math.cos(rad(a)))), z0 + .05 + r * .42 * math.sin(rad(a))) for a in range(0, 181, 15)]
        pannello(c, poli, -.036 - .002 * (cx > 0), .004, luminoso_colore(col, .9 if luce_ != "sera" else .72), False)
    if luce_ == "mattina":
        pannello(c, _raggiera(.090, .130, 12, .27, z0 + .74), -.036, .004, luminoso_colore("#F7C948", 1.0), False)
        pannello(c, ellisse(.082, .082, 18, x=.27, z=z0 + .74), -.041, .004, luminoso_colore("#FFE28A", 1.0), False)
        for x, z, r in ((-.30, .76, .075), (-.20, .79, .095), (-.09, .76, .070)):
            pannello(c, ellisse(r * 1.2, r * .75, 12, x=x, z=z0 + z), -.040, .004, luminoso_colore("#FFFFFF", .95), False)
    elif luce_ == "sera":
        pannello(c, ellisse(.17, .17, 22, x=-.05, z=z0 + .34), -.0345, .0008, luminoso_colore("#FFE7A0", 1.0), False)
    else:
        for x, z, r in ((-.38, .80, .045), (-.12, .88, .030), (.10, .74, .040), (.36, .84, .050), (-.30, .58, .026), (.42, .60, .028)):
            pannello(c, [(x + a, z0 + z + b) for a, b in _raggiera(r, r * .35, 4)], -.040, .004, luminoso_colore("#FBE9A8", 1.0), False)
        c.unisci(astronave(12), T((.02, -.05, z0 + .10)) @ Sc(.42, .10, .42))
    # telaio, traversa, davanzale
    bordo = [(a, z0 + h / 2 + b) for a, b in arrotondato(w, h, .20, 6)]
    v, f = anello(bordo, .048, 8)
    c.aggiungi([(p[0], -.05 - p[2], p[1]) for p in v], f, mat("crema"))
    Tu(c, [(0, -.055, z0 + .02), (0, -.055, z0 + h - .02)], .022, "crema", 6)
    B(c, 0, -.10, z0 - .03, w + .22, .20, .06, "crema", .02)
    # bastone e tende raccolte
    Tu(c, [(-w / 2 - .22, -.15, z0 + h + .10), (w / 2 + .22, -.15, z0 + h + .10)], .022, "legno", 7)
    for s in (-1, 1):
        E(c, s * (w / 2 + .23), -.15, z0 + h + .10, .038, .038, .038, "ottone", seg=8, an=6)
        P = []
        for i, t in enumerate((0, .25, .5, .66, .82, 1)):
            riga = []
            stretta = {0: 1.0, .25: .86, .5: .62, .66: .44, .82: .60, 1: .72}[t]
            for j in range(9):
                u = j / 8
                riga.append((s * (w / 2 + .19 - u * .42 * stretta), -.125 - .030 * (j % 2), z0 + h + .09 - t * (h + .12)))
            P.append(riga if s < 0 else list(reversed(riga)))
        foglio(c, P, .022, lambda i, j: "moquette_2" if j % 2 else "arancio", "moquette_3")
        Tu(c, [(s * (w / 2 + .22), -.17, z0 + h * .27), (s * (w / 2 - .01), -.19, z0 + h * .24)], .026, "crema_3", 6)
    return c


def mensola_contenti(larga=False):
    """La mensola in alto, dove vanno le cose contente: origine al centro del ripiano, contro la parete."""
    c = Costruttore()
    L = 5.2 if larga else 3.95
    B(c, 0, -.17, -.035, L, .36, .07, "legno_2", .025)
    B(c, 0, -.355, -.035, L - .02, .012, .030, "ottone", .004, cont=False)
    for s in (-1, 1):
        pannello(c, [(0, -.07), (0, -.30), (-.05, -.30), (-.24, -.07)], .02, .04, "legno", M=T((s * L * .36, 0, 0)) @ Rz(90) @ T((0, 0, 0)))
    for i in range(7 if not larga else 9):                                  # una ghirlanda di cuoricini che pende
        n = 6 if not larga else 8
        x = -L / 2 + .18 + (L - .36) * i / n
        Tu(c, [(x, -.36, -.06), (x, -.36, -.13)], .007, "ottone", 4, False)
        pannello(c, _cuore(.060, x, -.175), -.355, .016, "crema_3")
    return c


def credenza():
    """Credenza laccata avocado, per i ricordi degli Ummo ospitati."""
    c = Costruttore()
    for x in (-1, 1):
        for y in (-1, 1):
            Tu(c, [(x * .44, y * .12, .17), (x * .50, y * .15, 0)], [.034, .020], "legno", 7)
    B(c, 0, 0, .40, 1.16, .40, .50, "avocado", .05)
    B(c, 0, -.01, .665, 1.22, .45, .05, "legno_2", .018)
    for s in (-1, 1):
        B(c, s * .275, -.200, .40, .50, .025, .38, "avocado_2", .035)
        To(c, [(0, .105), (.012, .105)], "avocado_3", 18, asse_y(T((s * .275, -.212, .40))), cont=False)
        To(c, [(.010, .070), (.022, .070)], "senape_2", 18, asse_y(T((s * .275, -.212, .40))), cont=False)
        E(c, s * .275, -.245, .40, .030, .024, .030, "ottone", seg=9, an=6)
    return c


def mensola_attrezzi(larga=False):
    """Mensola degli attrezzi: in verticale una fila di cinque posti, in orizzontale una colonna. Origine al centro, di sopra."""
    c = Costruttore()
    n = 5
    if not larga:
        B(c, 0, 0, -.06, 4.02, .86, .12, "legno_2", .05)
        B(c, 0, -.02, -.20, 3.90, .80, .18, "legno_3", .03)
        posti = [(-1.56 + .78 * i, .0) for i in range(n)]
    else:
        B(c, 0, 0, -.06, 1.05, 4.55, .12, "legno_2", .05)
        B(c, 0, -.03, -.20, .95, 4.45, .18, "legno_3", .03)
        posti = [(0, 1.76 - .88 * i) for i in range(n)]
    for x, y in posti:
        To(c, [(.0, .345), (.010, .340)], "legno_3", 24, T((x, y, 0)), cont=False)
        To(c, [(.010, .315), (.016, .310)], "crema_2", 24, T((x, y, 0)), cont=False)
    return c


POSTI_ATTREZZI = [(-1.56 + .78 * i, .0) for i in range(5)]


def astronave(spicchi=20):
    """L'astronave parcheggiata in giardino: una poltrona a uovo col vetro."""
    c = Costruttore()
    for a in range(3):
        g = rad(-90 + 120 * a)
        Tu(c, [(.26 * math.cos(g), .26 * math.sin(g), .20), (.44 * math.cos(g), .44 * math.sin(g), .03)], [.034, .026], "ottone", 6)
        E(c, .44 * math.cos(g), .44 * math.sin(g), .03, .060, .060, .030, "ottone", seg=8, an=5)
    To(c, [(.14, .12), (.18, .34), (.27, .60), (.33, .63), (.39, .58), (.47, .36)], lambda j, i: "malva_2" if j == 2 else ("malva_3" if j < 2 else "malva"), spicchi)
    for a in range(10):
        g = rad(36 * a + 18)
        E(c, .625 * math.cos(g), .625 * math.sin(g), .33, .046, .046, .046, luminoso("stella", .8), seg=8 if spicchi > 12 else 5, an=6 if spicchi > 12 else 4, cont=spicchi > 12)
    To(c, [(.44, .33), (.56, .31), (.68, .23), (.75, .12), (.775, 0)], luminoso("ghiaccio", .25), 16)
    To(c, [(.43, .36), (.48, .36)], "ottone", 18)
    Tu(c, [(0, 0, .77), (0, 0, .90)], .014, "ottone", 5)
    E(c, 0, 0, .92, .042, .042, .042, "moquette_2", seg=8, an=6)
    return c


def ricordo(n=1):
    """I regali lasciati sulla credenza: 1 uovo di velluto sul cuscinetto, 2 sasso spaziale col bottone, 3 cartolina in cornice."""
    c = Costruttore()
    if n == 1:
        E(c, 0, 0, .05, .15, .12, .05, "crema", seg=12, an=6)
        E(c, 0, 0, .19, .095, .095, .125, "malva", seg=12, an=9)
        for g in (-150, -90, -30):
            E(c, .088 * math.cos(rad(g)), .088 * math.sin(rad(g)), .21, .018, .018, .018, "crema", seg=6, an=5, cont=False)
    elif n == 2:
        To(c, [(0, .12), (.035, .12), (.045, .10)], "legno", 12)
        for x, h, r, g in ((0, .26, .060, 0), (-.06, .18, .046, -18), (.065, .16, .044, 20)):
            To(c, [(.03, r), (h * .7, r * 1.1), (h, 0)], "malva_ch", 6, T((x, 0, 0)) @ Ry(g))
    else:
        M = Rx(-14)
        B(c, 0, .0, .15, .34, .035, .27, "ottone", .012, M=M)
        B(c, 0, -.018, .15, .285, .012, .215, "ghiaccio", .004, cont=False, M=M)
        pannello(c, ellisse(.135, .075, 12, 0, 180, 0, .045), -.026, .006, "avocado_2", False, M)
        pannello(c, [(a, .135 + b) for a, b in ellisse(.045, .058, 12)], -.032, .006, "malva", False, M)
        pannello(c, [(a, .150 + b) for a, b in ellisse(.020, .020, 9)], -.038, .006, "crema_3", False, M)
    return c


# ---------------------------------------------------------------------------
# La mano di chi gioca e i segni che nel gioco disegna il canvas
# ---------------------------------------------------------------------------

def mano():
    """Mano di chi gioca, per la lezione: l'indice punta in alto e l'origine è la punta del dito (il buco ci sta sopra)."""
    c = Costruttore()
    p = "pelle_1"
    Tu(c, [(.0, 0, -.045), (.012, 0, -.20), (.03, .0, -.36)], [.050, .058, .064], p, 9)
    E(c, 0, -.004, -.050, .050, .050, .050, p, seg=9, an=7, cont=False)
    E(c, .085, 0, -.46, .165, .075, .150, p, seg=12, an=9)
    for i, (x, z) in enumerate(((.115, -.345), (.185, -.375), (.240, -.430))):
        Tu(c, [(x, .0, z - .06), (x + .004, -.075, z - .01), (x - .006, -.105, z - .085), (x - .02, -.07, z - .14)], [.046, .048, .044, .036], p, 8)
    Tu(c, [(-.045, -.02, -.50), (-.09, -.075, -.42), (.02, -.115, -.385)], [.056, .050, .040], p, 8)
    pannello(c, ellisse(.026, .034, 9, x=.002, z=-.052), -.040, .012, "rosa", False)
    To(c, [(-.72, .125), (-.60, .130), (-.585, .145), (-.56, .145), (-.55, .12)], lambda j, i: "crema" if j >= 1 else "avocado", 12, T((.095, 0, 0)) @ Sc(1, .75, 1))
    To(c, [(-1.10, .150), (-.62, .135)], "avocado", 12, T((.105, 0, 0)) @ Sc(1, .75, 1))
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
    """Sole basso dalla finestra a sinistra, riempimento caldo."""
    luce("principale", 2.5 * forza, "#FFF0DA", direzione=(.55, .70, -.95), ang=9)
    luce("riempimento", .50 * forza, "#FFE3C4", direzione=(-.8, .6, -.45), ang=35)



# ---------------------------------------------------------------------------
# Composizioni comode: una cosa completa, un'idea completa
# ---------------------------------------------------------------------------
def cosa(nome, colore=None, pelle=None, gonfia=False, occhi_=None, bocca_=None, segno=True):
    """Lista di (modello, matrice): sagoma + pelle + segno del colore + faccina. È quello che nel gioco compone il canvas."""
    luc = pelle == "dura"
    out = [(tingi(sagoma(nome, gonfia), colore, luc) if colore else sagoma(nome, gonfia), I4)]
    if pelle:
        s = strato(nome, pelle, gonfia)
        out.append((tingi(s, colore, luc) if colore else s, I4))
    if occhi_:
        A = T(ancora(nome, "occhi", gonfia)) @ FRONTE @ Sc(.86, .86, .86)
        out.append((occhietti(occhi_), A))
        if bocca_:
            out.append((bocca_cosa(bocca_), A @ T((0, 0, -.135))))
    if colore and segno:
        out.append((gettone(colore), T(ancora(nome, "segno", gonfia)) @ FRONTE @ Sc(.66, .66, .66)))
    return out


def idea(attrezzo_, tratti, esempi):
    """Cartellino pieno. tratti = nomi di gettoni; esempi = (nome, colore) delle cose mostrate. Piatto, come cartellino()."""
    out = [(cartellino(), I4)]
    x, z = CASELLE["attrezzo"]
    a = attrezzo(attrezzo_)
    xs, zs = [p[0] for p in a.v], [Vector(p).dot(SU) for p in a.v]
    k = .46 / max(max(xs) - min(xs), max(zs) - min(zs))
    cx, cz = (max(xs) + min(xs)) / 2, (max(zs) + min(zs)) / 2
    out.append((a, T((x, -.45, z)) @ Sc(k, k, k) @ Rx(INCLINA) @ T(-(Vector((cx, 0, 0)) + SU * cz))))
    for i, t in enumerate(tratti):
        x, z = CASELLE["tratto"]
        q = 1.35 if len(tratti) == 1 else .78
        out.append((gettone(t), T((x + (.105 * (2 * i - 1) if len(tratti) > 1 else 0), -.075, z)) @ Sc(q, q, q)))
    for i, (n, col) in enumerate(esempi):
        x, z = CASELLE["esempio-%d" % (i + 1)]
        s = tingi(sagoma(n), col)
        xs, zs = [p[0] for p in s.v], [Vector(p).dot(SU) for p in s.v]
        k = .28 / max(max(xs) - min(xs), max(zs) - min(zs))
        out.append((s, T((x, -.35, z)) @ Sc(k, k, k) @ Rx(INCLINA) @ T(-(Vector(((max(xs) + min(xs)) / 2, 0, 0)) + SU * ((max(zs) + min(zs)) / 2)))))
    return out


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, visti come nel gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#FFF3E0", .62)
    L = 13.0
    bg = Costruttore()
    pannello(bg, ret(-20, 35, -20, 35), 9.0, .1, luminoso_colore("#D9CFBF"), False)
    oggetto(bg.mesh("vetrina")).visible_shadow = False
    VISTA = Rx(INCLINA)

    quota = [.22]                                                           # le righe si impilano dal basso

    def riga(pezzi, sopra=.24, x0=.20, x1=L - .20):
        """Mette in fila i pezzi con gli spazi uguali. pezzo = (modello | lista di (modello, matrice), scala, piatto?);
        una lista di pezzi fa una colonna."""
        conti, z = [], quota[0]
        for voce in pezzi:
            col = []
            for p in (voce if isinstance(voce, list) else [voce]):
                parti, k, piatto = p if len(p) == 3 else (*p, False)
                parti = parti if isinstance(parti, list) else [(parti, I4)]
                G = Sc(k, k, k) @ (I4 if piatto else VISTA)
                pts = [G @ M @ Vector(v) for c, M in parti for v in c.v]
                col.append((parti, G, min(v.x for v in pts), max(v.x for v in pts), min(v.z for v in pts), max(v.z for v in pts)))
            conti.append((col, max(q[3] - q[2] for q in col)))
        vuoto = (x1 - x0 - sum(w for _, w in conti)) / max(1, len(conti) - 1)
        if vuoto < .05:
            print("ATTENZIONE: riga stretta", z, round(vuoto, 3))
        x, alto = x0, 0
        for col, w in conti:
            zz = z
            for parti, G, a, b, lo, hi in col:
                for c, M in parti:
                    oggetto(pronto(c).mesh("m"), T((x + w / 2 - (a + b) / 2, 0, zz - lo)) @ G @ M)
                zz += hi - lo + .10
            alto = max(alto, zz - z - .10)
            x += w + vuoto
        quota[0] = z + alto + sopra
        print("riga", round(z, 2), "alta", round(alto, 2), "spazio", round(vuoto, 2))

    SG = [(n, g) for g in (False, True) for n in TUTTE]
    # dal basso. 1: come si compongono colore, pelle, segno e faccina
    mix = [("zucca", "rosso", "dura"), ("cuscino", "giallo", "morbida"), ("mappamondo", "verde", "dura"), ("gomitolo", "blu", "pelosa"), ("ficus", "verde", "dura"), ("lampada", "rosso", "pelosa"),
           ("salsicciotto", "blu", "morbida"), ("pendolo", "giallo", "dura"), ("radio", "verde", "pelosa"), ("televisore", "blu", "dura"), ("libro", "giallo", "pelosa"), ("poltroncina", "rosso", "morbida")]
    riga([(cosa(n, c, p, i in (3, 8), "chiusi" if i == 7 else "aperti", ("contenta", "triste", "stupita")[i % 3]), 1.08) for i, (n, c, p) in enumerate(mix)])
    # 2-4: le trentasei sagome da tingere, normali e gonfie
    for r in (2, 1, 0):
        riga([(sagoma(n, g), 1.04) for n, g in SG[12 * r:12 * r + 12]], .16 if r else .26)
    # 5: attrezzi, voglie, segni dei tratti
    G = ["blu", "giallo", "rosso", "verde", "tonda", "lunga", "quadrata", "morbida", "dura", "pelosa"]
    riga([(attrezzo(a), 1.05) for a in ATTREZZI] + [(voglia(VOGLIE[a]), 1.05, True) for a in ATTREZZI] + [[(gettone(G[i + 5]), 1.15, True), (gettone(G[i]), 1.15, True)] for i in range(5)])
    # 6: la zia, il gatto, i pezzi sciolti di Ummo
    chiusi = [(ummo("porta"), I4), (ummo_palpebra(), M_OCCHIO["porta"]), (attrezzo("coperta"), T(PRESA) @ T((0, 0, -.06)))]
    riga([(zia(f, col), 1.10) for f, col in zip(("serena", "perplessa", "offesa", "commossa"), ("verde", None, "blu", "rosso"))]
         + [[(tingi(gatto("steso"), "giallo"), 1.1), (gatto("offeso"), 1.1)], (chiusi, 1.08), [(occhiali("colore"), 1.0), (occhiali("forma"), .8)], [(occhiali("pelle"), 1.0), (ummo_palpebra(), .95)],
            [(berrettino(), 1.1), (bocca_cosa("triste"), 1.5, True), (bocca_cosa("stupita"), 1.5, True), (bocca_cosa("contenta"), 1.5, True), (occhietti("aperti"), 1.3, True), (occhietti("chiusi"), 1.3, True)],
            [(ricordo(i), 1.15) for i in (1, 2, 3)], (mano(), 1.15, True)])
    # 7: Ummo
    def con(tipo):
        return [(ummo("guarda"), I4), (occhiali(tipo), M_OCCHIO["guarda"])]
    riga([(ummo(p), 1.03) for p in POSE] + [(con(t), 1.03) for t in ("colore", "forma", "pelle")], .30)
    # 8: il salotto nelle due misure, le tre finestre, i mobili
    def stanza(larga):
        return [(pavimento(larga), I4), (parete(larga), I4)]
    k = min(.46, (L - .15 - quota[0]) / 6.75)
    riga([(stanza(False), k), (stanza(True), k),
          [(mensola_contenti(), .50), (finestra("sera"), .90), (finestra("mattina"), .90)], [(mensola_attrezzi(), .50), (finestra("notte"), .90), (credenza(), .95)],
          [(astronave(), .78), (idea("annaffiatoio", ["verde"], [("ficus", "verde")]) + [(berrettino(), T((.56, -.12, .46)) @ Ry(20))], .92, True)]])
    print("in cima:", round(quota[0] - .24, 2), "su", L)
    _luci()
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Chi gioca annaffia il ficus, che è verde. Ummo ha capito: «si annaffia ciò che è verde». E nel salotto si accendono la
    teiera, la poltrona e la zia Ottavia in vestaglia verde: stasera toccherà anche a loro."""
    sc = svuota_scena()
    mondo(sc, "#FFEFD8", .60)

    def metti(parti, M=I4, ombra=True):
        for c, Q in (parti if isinstance(parti, list) else [(parti, I4)]):
            ob = oggetto(pronto(c).mesh("m"), M @ Q)
            ob.visible_shadow = ombra

    def schermo(x, w, davanti=3.0):
        """Matrice per un modello piatto messo alle coordinate di schermo (x, w), davanti a tutto."""
        return T(Vector((x, 0, 0)) + SU * w - VERSO * davanti) @ FRONTE

    oggetto(pavimento().mesh("pavimento"))
    oggetto(parete().mesh("parete"))
    sotto = Costruttore()                                                   # sotto la mensola degli attrezzi niente vuoto
    lastra(sotto, ret(-4, 4, -6, MOQUETTE[0]), -.10, .05, "legno_3")
    oggetto(sotto.mesh("sotto"))
    Y = Y_PARETE
    metti(finestra("mattina"), T((.86, Y - .04, 1.30)))
    metti(credenza(), T((1.36, Y - .26, 0)))
    metti(ricordo(1), T((1.02, Y - .28, .69)) @ Sc(.95, .95, .95))
    metti(ricordo(2), T((1.42, Y - .24, .69)) @ Sc(.95, .95, .95))
    metti(ricordo(3), T((1.76, Y - .24, .69)) @ Sc(.80, .80, .80))
    metti(mensola_contenti(), T((0, Y - .02, Z_MENSOLA)))
    for x, n, col, p, g in ((-1.55, "pouf", "blu", "morbida", False), (-.88, "lampada", "giallo", "dura", False), (-.18, "zucca", "giallo", "dura", True), (.55, "tostapane", "blu", "dura", False), (1.25, "gomitolo", "blu", "pelosa", False)):
        metti(cosa(n, col, p, g, "chiusi", "contenta", segno=False), T((x, Y - .20, Z_MENSOLA)) @ Sc(.66, .66, .66))

    # Ummo ha capito: pancia accesa, occhiali a spicchi (bada ai colori) e l'idea sopra la testa
    U = T((-1.03, 2.26, 0)) @ Sc(1.15, 1.15, 1.15)
    metti([(ummo("capisce"), I4), (occhiali("colore"), M_OCCHIO["capisce"])], U)
    metti(idea("annaffiatoio", ["verde"], [("ficus", "verde")]), schermo(-1.18, 3.39, 2.2) @ Sc(.96, .96, .96), ombra=False)
    raggi = Costruttore()                                                   # la pancia splende sul parquet
    for a in (122, 151, 180, 209, 238):
        d = Vector((math.sin(rad(a)), 0, math.cos(rad(a))))
        pannello(raggi, [(d.x * r * 1.15 + q * d.z, d.z * r - q * d.x) for r, q in ((.33, -.014), (.33, .014), (.47, .030), (.47, -.030))], 0, .01, luminoso_colore("#FFF1CC"), True)
    metti(raggi, schermo(-1.03, 1.72, 1.6), ombra=False)
    ld = bpy.data.lights.new("pancia", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 11, lineare("#FFE2A0")[:3], .25
    ob = bpy.data.objects.new("pancia", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (-1.03, 1.50, .50)

    # il salotto: (riga, colonna, nome, colore, pelle, voglia, bocca, accesa?)
    roba = [(0, 1, "mappamondo", "blu", "dura", None, "stupita", 0), (0, 2, "poltroncina", "verde", "morbida", "freddo", "triste", 1),
            (1, 0, "teiera", "verde", "dura", "sete", "stupita", 1), (2, 0, "cuscino", "giallo", "morbida", None, "contenta", 0), (2, 1, "ficus", "verde", "dura", None, "contenta", 2),
            (2, 3, "radio", "blu", "pelosa", None, "stupita", 0), (3, 0, "libro", "blu", "dura", None, "stupita", 0), (3, 1, "salsicciotto", "rosso", "pelosa", "sbiadita", "triste", 0), (3, 3, "televisore", "rosso", "dura", None, "contenta", 0)]
    acceso = luminoso_colore("#D9A6EE", 1.0)
    alone = luminoso_colore("#FBE9FF", 1.0)

    def accendi(x, y, su):
        """Il posto acceso in malva e il contrassegno dell'idea che arriverà."""
        c = Costruttore()
        c.aggiungi(*anello(ellisse(.425, .425, 32), .040, 6, .6), acceso, M=T((0, 0, .03)), contorno=True)
        c.aggiungi([(a, b, .034) for a, b in ellisse(.40, .40, 32)], [list(range(32))], alone, contorno=False)
        metti(c, T((x, y, 0)), ombra=False)
        if su is not None:
            g = Costruttore()
            To(g, [(0, .215), (.03, .215), (.04, .200)], "malva", 24, asse_y())
            To(g, [(.040, .175), (.046, .175)], "crema_3", 24, asse_y(), cont=False)
            m = attrezzo("annaffiatoio")
            M = schermo(su[0], su[1], 2.4)
            metti(g, M, ombra=False)
            metti([(m, T((-.01, -.25, -.075)) @ Sc(.38, .38, .38) @ Rx(INCLINA))], M, ombra=False)

    for r, k, n, col, p, v, b, acc in roba:
        x, y = POSTI[r][k]
        metti(cosa(n, col, p, False, "aperti", b), T((x, y, .026)) @ Sc(.98, .98, .98))
        h = Vector((0, y, 0)).dot(SU)
        if v:
            cima = max(Vector(p).dot(SU) for p in _albero(n, False)[0].v if .14 < p[0] < .34)
            metti(voglia(v), schermo(x + .24, h + cima - .04, 1.9) @ Sc(.72, .72, .72), ombra=False)
        if acc:
            accendi(x, y, (x - .30, h + (.58 if n == "teiera" else .68)) if acc == 1 else None)
    gx, gy = POSTI[1][3]
    metti(tingi(gatto("steso"), "giallo"), T((gx, gy + .02, .026)) @ Sc(.94, .94, .94))
    zx, zy = POSTI[0][3]
    metti(zia("perplessa", "verde"), T((zx, zy + .05, .026)) @ Sc(.84, .84, .84))
    metti(gettone("verde"), schermo(zx + .17, zy * SU.y + .13, 1.9) @ Sc(.66, .66, .66), ombra=False)
    accendi(zx, zy, (zx + .37, zy * SU.y + .90))

    # la mano con l'annaffiatoio, e l'acqua sul ficus
    fx, fy = POSTI[2][1]
    base = fy * SU.y
    A = Vector((fx + .66, 0, 0)) + SU * (base + .80) - VERSO * 2.6
    metti([(attrezzo("annaffiatoio"), Ry(-16))], T(A), ombra=False)
    metti(mano(), schermo(fx + .76, base + .76, 2.4) @ Ry(-20) @ Sc(1.12, 1.12, 1.12), ombra=False)
    acqua = Costruttore()
    m = luminoso_colore("#6FC0EA", 1.0)
    for i, (x, w, k) in enumerate(((.14, .93, .8), (.05, .97, .9), (-.03, .88, 1.0), (.09, .80, 1.0), (.01, .74, .9), (-.10, .78, .8), (.15, .70, .8), (-.05, .62, .9))):
        pannello(acqua, _goccia(.042 * k, 10, x, w), 0, .012, m)
    metti(acqua, schermo(fx, base, 2.3), ombra=False)

    # la mensola degli attrezzi: manca l'annaffiatoio, che è in mano
    Ma = T((0, -2.86, .0))
    metti(mensola_attrezzi(), Ma)
    for i, a in enumerate(ATTREZZI):
        if a != "annaffiatoio":
            dx = {"pompa": -.06, "cera": .03}.get(a, 0)
            metti(attrezzo(a), Ma @ T((POSTI_ATTREZZI[i][0] + dx, -.02, .016)) @ Sc(.86, .86, .86))
    _luci(.96)
    g = SU * 1.235
    camera(sc, g - VERSO * 20, g, orto=7.27)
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
    """Nome del file .glb -> funzione che dà il modello. Gli strati di pelle sono di ogni sagoma: qui ce n'è un esempio per tipo."""
    out = {"ummo-" + p: lambda p=p: ummo(p) for p in POSE}
    out["ummo-occhi-chiusi"] = ummo_palpebra
    out.update({"occhiali-" + t: lambda t=t: occhiali(t) for t in ("colore", "forma", "pelle")})
    out["berrettino"] = berrettino
    for n in TUTTE:
        out[n] = lambda n=n: sagoma(n)
        out[n + "-gonfio"] = lambda n=n: sagoma(n, True)
    out.update({"strato-%s-poltroncina" % p: lambda p=p: strato("poltroncina", p) for p in ("dura", "morbida", "pelosa")})
    out["occhietti"], out["occhietti-chiusi"] = occhietti, lambda: occhietti("chiusi")
    out.update({"bocca-" + b: lambda b=b: bocca_cosa(b) for b in ("triste", "stupita", "contenta")})
    for a in ATTREZZI:
        out[a] = lambda a=a: attrezzo(a)
        out["voglia-" + VOGLIE[a]] = lambda a=a: voglia(VOGLIE[a])
    out.update({"segno-" + g: lambda g=g: gettone(g) for g in ("blu", "giallo", "rosso", "verde", "tonda", "lunga", "quadrata", "morbida", "dura", "pelosa")})
    out["zia-vestaglia"], out["zia-sedia-e-mani"] = zia_corpo, zia_dettagli
    out.update({"zia-testa-" + f: lambda f=f: zia_testa(f) for f in ("serena", "perplessa", "offesa", "commossa")})
    out.update({"gatto-" + p: lambda p=p: gatto(p) for p in ("steso", "offeso")})
    out["cartellino"], out["mano"], out["credenza"], out["astronave"] = cartellino, mano, credenza, astronave
    for v, l in (("verticale", False), ("orizzontale", True)):
        out["pavimento-" + v] = lambda l=l: pavimento(l)
        out["parete-" + v] = lambda l=l: parete(l)
        out["mensola-contenti-" + v] = lambda l=l: mensola_contenti(l)
        out["mensola-attrezzi-" + v] = lambda l=l: mensola_attrezzi(l)
    out.update({"finestra-" + l: lambda l=l: finestra(l) for l in LUCI_FINESTRA})
    out.update({"ricordo-%d" % i: lambda i=i: ricordo(i) for i in (1, 2, 3)})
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

