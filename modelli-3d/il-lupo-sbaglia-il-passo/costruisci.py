"""
Il Lupo Sbaglia il Passo - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 100 punti del canvas (360 x 640 = 3,6 x 6,4) = l'altezza di una pecora.
Il gregge cammina verso -Y, cioè verso la camera; +X è la destra dello schermo, +Z l'alto. La camera è ortogonale:
in verticale guarda dall'alto di INCLINA gradi, in orizzontale di INCLINA_LATO (là il gregge cammina verso +X: Rz(90)).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome);
origine a terra, fra le zampe; il modello guarda -Y e si gira con Rz):
    pecora(tipo, posa, espr, lupo)     tipo in TIPI (o "capofila"); posa in POSE; lupo = () oppure un sottoinsieme di DETTAGLI
    corpo(tipo, posa)  testa(tipo, espr)   i due pezzi staccati; la testa ha l'origine nel collo, POSE[posa]["testa"] la mette a posto
    dettaglio_lupo(cosa, posa)         coda | zampa | sorriso da soli, già nel posto giusto: stessa origine della pecora
    VISTA[posa]                        di quanto girare il modello (Rz) perché la posa si legga; in cammino di tre quarti
    lupo(posa)                         lupo svelato: scoperto | fuga
    pelle(stato)                       pelle di pecora: vola | cade
    ritratto(muso, accessorio)         muso in MUSI, accessorio in ACCESSORI: dodici quadretti
    cosa(nome)                         nome in COSE: genziana, sasso, pozza, campana, spaventapasseri, fungo
    cartello(segno, ottone)            segno in SEGNI: arco, v, ricciolo, trattino
    cancello()  staccionata()  nebbia(n)  larice(tono)  festone()  arrivo()
    fondo(nome, verso)                 nome in FONDI; verso = verticale | orizzontale; origine al centro del modulo.
                                       In verticale è largo 3,6 e si ripete ogni MODULO in y (6,4 sullo schermo), in
                                       orizzontale è largo 6,4 e si ripete in x; centro(y) è la mezzeria del sentiero.
Il salto in alto, la piega dell'inchino e il giro li fa il canvas; suoi sono anche numeri sulla lavagna, ombre e segni volanti.

Stile: facce piatte, palette «Alpeggio nella nebbia», contorno bruno (Solidify a normali invertite).
L'ardesia #4A5563 è solo dei lupi: nessun'altra cosa la usa. L'ottone è di usanze, campana e campanaccio.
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
INCLINA = 35           # gradi di cui la camera guarda dall'alto, in verticale
INCLINA_LATO = 15      # e in orizzontale
rad = math.radians
MODULO = 6.4 / math.sin(rad(INCLINA))   # lunghezza di un fondo verticale: sullo schermo fa 6,4

# Palette «Alpeggio nella nebbia»
COL = {
    "nebbia": "#CBD3D2", "lana": "#ECE8DD", "prato": "#93A58F", "larice": "#55645F", "tortora": "#6B6560", "legno": "#8A7460",
    "ruggine": "#A8482E", "genziana": "#2F63C9", "fungo": "#C7372F", "muschio": "#8BAA5A",
    "ardesia": "#4A5563",                                                   # riservata ai lupi
    "ottone": "#C99A3A",                                                    # riservato alle usanze (e a chi le suona)
    # derivati
    "contorno": "#3B332E", "inchiostro": "#2A2522", "bianco": "#FFFFFF", "lana_2": "#DFD9CB", "lana_3": "#F5F2EA", "tortora_2": "#8A827B", "zoccolo": "#403A37",
    "macchia": "#57504B", "macchia_2": "#655D57", "rosa": "#C99C92", "ruggine_2": "#C05E40", "ruggine_scura": "#84361F", "paglia": "#D8BC7C", "paglia_2": "#C6A765", "corno": "#D6C7A3", "corno_2": "#BBA985",
    "ardesia_2": "#5E6B7C", "ardesia_3": "#7C899A", "ardesia_scura": "#39424E", "unghia": "#F3EEDF", "gola": "#7A3038", "ottone_2": "#DDB55C", "ottone_scuro": "#9C7427",
    "prato_2": "#9DAE97", "prato_3": "#889B85", "prato_scuro": "#74887A", "erba": "#7F966F", "erba_2": "#90A67C", "terra": "#B3AB9A", "terra_2": "#A8A08F", "terra_3": "#BDB6A7", "orlo": "#98987F",
    "sottobosco": "#7D8E7F", "sottobosco_2": "#748577", "sottobosco_3": "#869787", "ghiaia": "#A3A69F", "ghiaia_2": "#989C96", "ghiaia_3": "#AEB0A8", "pietra": "#8E9490", "pietra_2": "#9FA5A0", "pietra_3": "#7E8582",
    "acqua": "#9DB9BF", "acqua_2": "#B4CACD", "acqua_3": "#D9E6E5", "legno_2": "#9B856F", "legno_3": "#76624F", "legno_scuro": "#5E4D3E", "tavola": "#AB9579", "tavola_2": "#9F8B71",
    "genziana_2": "#4E80DC", "genziana_scura": "#21489A", "fungo_2": "#D9574B", "gambo": "#EDE3CF", "lavagna": "#3D4A45", "muro": "#E3DCCB", "muro_2": "#D5CCB8", "tetto": "#7D6A5B", "tetto_2": "#8C7868", "ciottolo": "#B5B0A3", "ciottolo_2": "#A9A497", "ciottolo_3": "#C2BDB0",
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


FINITURE = {"ottone": (0.34, 0.35), "ottone_2": (0.34, 0.35), "ottone_scuro": (0.38, 0.35), "acqua": (0.25, 0.0), "acqua_2": (0.25, 0.0), "fungo": (0.45, 0.0), "fungo_2": (0.45, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette (o un colore esadecimale): tutto opaco, come lana e legno vecchio."""
    if not isinstance(nome, str):                                           # è già un materiale (luminoso, velato)
        return nome
    assert nome != "contorno", "questo colore è del solo contorno"
    r, m = FINITURE.get(nome, (0.85, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def mischia(a, b, t):
    """Colore fra a e b (esadecimale): serve alle cose che si perdono nella nebbia."""
    a, b = COL.get(a, a).lstrip("#"), COL.get(b, b).lstrip("#")
    return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))


def luminoso_colore(esa, forza=1.0):
    """Colore pieno che non prende luce né ombre (sfondo, segni volanti)."""
    if esa + "_luce" in _MAT:
        return _MAT[esa + "_luce"]
    m = materiale(esa + "_luce", esa, rough=1.0, emis=forza)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Specular IOR Level"].default_value = 0.0
    return m


def velato(nome, alfa=.5, forza=.35):
    """Colore trasparente che splende un poco: i veli di nebbia."""
    m = materiale("%s_velo_%02d" % (nome, round(alfa * 100)), nome, rough=1.0, emis=forza)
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


# ---------------------------------------------------------------------------
# Il gregge
# ---------------------------------------------------------------------------
TIPI = ["ricciolo", "occhiali", "sorda", "corna", "frangia", "macchia", "agnello", "nasone", "paglia"]
DETTAGLI = ("coda", "zampa", "sorriso")
LANE = {  # colori dei grumi, per tipo: poche differenze, il gregge deve restare un corpo solo
    "capofila": ("lana", "lana_3", "lana"), "ricciolo": ("lana", "lana_2", "lana_3"), "occhiali": ("lana_2", "lana", "#D6D2C8"), "sorda": ("lana", "#E3DDD6", "lana"), "corna": ("#E6DCC6", "lana", "#DED2B9"),
    "frangia": ("lana", "lana_2", "lana"), "macchia": ("lana", "lana", "lana_2"), "agnello": ("lana_3", "lana", "lana_3"), "nasone": ("lana_2", "lana", "lana"), "paglia": ("lana", "#EADFCB", "lana")}

# corpo = matrice del corpo; zampe = davanti sx, davanti dx, dietro sx, dietro dx: (anca nel corpo, ginocchio, piede nel mondo);
# testa = (posto, giro attorno a z, inclinazione); coda = quanto si alza il codino.
_A = {"corpo": T((0, 0, .55)) @ Ry(3), "testa": ((.01, -.40, .76), 0, -13), "zampe": [((-.15, -.27, .18), (-.16, -.33, 0)), ((.15, -.14, .20), (.16, -.06, .05)), ((-.15, .20, .20), (-.15, .12, .03)), ((.15, .28, .17), (.16, .35, 0))], "occhi": "aperti"}
_ANCHE = [(-.15, -.20, -.14), (.15, -.20, -.14), (-.15, .22, -.14), (.15, .22, -.14)]


def _specchia(p):
    z = p["zampe"]
    s = lambda q: [(-a[0], a[1], a[2]) for a in q]
    (x, y, h), g, i = p["testa"]
    return dict(p, corpo=Sc(-1, 1, 1) @ p["corpo"] @ Sc(-1, 1, 1), testa=((-x, y, h), -g, i), zampe=[s(z[1]), s(z[0]), s(z[3]), s(z[2])])


POSE = {
    "passo-a": _A,
    "passo-b": _specchia(_A),
    "ferma": dict(_A, corpo=T((0, 0, .55)), testa=((0, -.40, .76), 0, -13), zampe=[((-.15, -.22, .18), (-.16, -.24, 0)), ((.15, -.22, .18), (.16, -.24, 0)), ((-.15, .24, .18), (-.15, .25, 0)), ((.15, .24, .18), (.15, .25, 0))]),
    "guarda": dict(_A, corpo=T((0, 0, .55)), testa=((.03, -.38, .78), 48, -10), occhi="stupiti", zampe=[((-.15, -.22, .18), (-.16, -.24, 0)), ((.15, -.22, .18), (.16, -.24, 0)), ((-.15, .24, .18), (-.15, .25, 0)), ((.15, .24, .18), (.15, .25, 0))]),
    # raccolta a mezz'aria: le zampe sotto la pancia, il muso in su
    "salto": dict(_A, corpo=T((0, 0, .45)) @ Rx(-13), testa=((0, -.40, .74), 0, -20), occhi="felici", zampe=[((-.16, -.47, .30), (-.16, -.33, .17)), ((.16, -.45, .32), (.16, -.31, .20)), ((-.17, .16, .14), (-.17, .32, .03)), ((.17, .16, .14), (.17, .32, .03))]),
    # una riverenza: davanti in ginocchio, una zampa tesa, dietro in piedi
    "inchino": dict(_A, corpo=T((0, .06, .47)) @ Rx(17), testa=((0, -.43, .44), 0, 24), occhi="chiusi", zampe=[((-.19, -.40, .10), (-.22, -.66, .0)), ((.17, -.34, .05), (.17, -.14, .02)), ((-.15, .28, .20), (-.16, .27, 0)), ((.15, .28, .20), (.16, .27, 0))]),
    # giravolta: in punta di una zampa, il corpo che pende, la testa che arriva prima
    "giro": dict(_A, corpo=T((0, .02, .63)) @ Ry(-9), testa=((.09, -.36, .86), 84, -12), occhi="felici", zampe=[((-.10, -.12, .24), (-.03, -.02, .02)), ((.20, -.24, .34), (.24, -.12, .26)), ((-.10, .12, .24), (-.03, .05, .0)), ((.18, .26, .32), (.26, .30, .18))]),
    # offesa: seduta, di spalle, il muso all'aria
    "offesa": dict(_A, corpo=T((0, .06, .47)) @ Rx(-26), testa=((0, -.24, .92), 88, -32), occhi="offesi", zampe=[((-.14, -.27, .24), (-.14, -.28, 0)), ((.14, -.27, .24), (.14, -.28, 0)), ((-.24, .10, .10), (-.27, -.08, .01)), ((.24, .10, .10), (.27, -.08, .01))]),
}
VISTA = {"passo-a": 28, "passo-b": 28, "ferma": 28, "guarda": 20, "salto": 28, "inchino": 32, "giro": 172, "offesa": 160}
K_AGNELLO = .76


def _grumi(n, rx, ry, rz, r, seme, zmin=-.55):
    """Posti dei grumi di lana: spirale di Fibonacci su un ellissoide, senza la pancia."""
    rnd = random.Random(seme)
    out = []
    for i in range(n):
        z = 1 - (1 - zmin) * (i + .5) / n
        a = i * 2.39996 + .4
        q = math.sqrt(max(0, 1 - z * z))
        out.append((rx * q * math.cos(a), ry * q * math.sin(a), rz * z, r * rnd.uniform(.88, 1.14), rnd))
    return out


def grumo(c, x, y, z, r, col, M=I4, rnd=None, k=1.0, an=5):
    """Un grumo di lana sfaccettato, girato a caso."""
    R = Matrix.Rotation(rnd.uniform(0, 6.28), 4, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .3)).normalized()) if rnd else I4
    c.aggiungi(*sfera(6, an), mat(col), M=M @ T((x, y, z)) @ R @ Sc(r * 1.03, r * 1.03, r * k))


def _zampa(c, anca, ginocchio, piede, r=.050, col="tortora", zoccolo="zoccolo", cont=True):
    a, g, p = Vector(anca), Vector(ginocchio), Vector(piede)
    alto = p + Vector((0, 0, .085)) + (g - p).normalized() * .01
    d = (p - g).normalized()
    if abs(d.z) < .6:                                                       # zampa piegata: lo zoccolo segue la gamba
        Tu(c, [a, g, p - d * .05 + Vector((0, 0, .05))], [r * 1.15, r, r * .92], col, 6, cont)
        Tu(c, [p - d * .06 + Vector((0, 0, .05)), p + d * .03 + Vector((0, 0, .05))], [r * 1.05, r * 1.15], zoccolo, 6, cont)
        return
    Tu(c, [a, g, alto], [r * 1.15, r, r * .92], col, 5, cont)
    To(c, [(0, r * 1.28), (.05, r * 1.18), (.10, r * 1.0)], zoccolo, 6, M=T((p.x, p.y, p.z)), cont=cont)


def corpo(tipo="ricciolo", posa="passo-a"):
    """Lana, codino e zampe, senza testa."""
    c = Costruttore()
    P = POSE[posa]
    M = P["corpo"]
    lane = LANE[tipo]
    E(c, 0, .01, 0, .29, .37, .25, lane[0], seg=8, an=6, M=M, cont=False)
    n, r = {"ricciolo": (23, .138), "agnello": (16, .160), "corna": (19, .152)}.get(tipo, (20, .150))
    semi = TIPI.index(tipo) + 3 if tipo in TIPI else 1
    for i, (x, y, z, q, rnd) in enumerate(_grumi(n, .245, .325, .20, r, semi)):
        col = lane[(i * 2 + i // 3) % 3]
        if tipo == "macchia" and (x > .02 and y < .06 and z > -.02 or x < -.02 and y > .12 and z > -.05):
            col = "macchia_2" if i % 2 else "macchia"
        grumo(c, x, y, z, q, col, M, rnd)
    if tipo == "frangia":                                                   # lana lunga che pende sui fianchi
        for i in range(12):
            a = rad(30 * i + 12)
            x, y = .30 * math.cos(a), .02 + .39 * math.sin(a)
            Tu(c, [(x * .86, y * .86, .02), (x * 1.02, y * 1.02, -.14), (x * .98, y * .98, -.29)], [.085, .075, .012], lane[i % 3], 5, M=M)
    rc = random.Random(7)
    grumo(c, 0, .40, .05, .095, lane[1], M, rc)                             # codino
    grumo(c, 0, .47, .0 if posa not in ("giro", "offesa") else .09, .065, lane[0], M, rc)
    for anca, (g, p) in zip(_ANCHE, P["zampe"]):
        _zampa(c, M @ Vector(anca), g, p)
    if tipo == "capofila":
        _campanaccio(c, P)
    if tipo == "agnello":
        c.trasforma(Sc(K_AGNELLO, K_AGNELLO, K_AGNELLO))
    return c


def _m_testa(posa, tipo=None):
    p, giro, inc = POSE[posa]["testa"]
    k = K_AGNELLO * 1.0 if tipo == "agnello" else 1.0
    return Sc(k, k, k) @ T(p) @ Rz(giro) @ Rx(inc)


def _campanaccio(c, P):
    """Collare ruggine e campanaccio d'ottone: pende sotto il mento, in vista."""
    p, giro, inc = P["testa"]
    v = Vector(p)
    M = T((v.x * .6, v.y - .075, v.z - .255)) @ Rz(giro * .35) @ Rx(min(0, inc) * .3)
    An(c, 0, .16, .05, .185, .032, "ruggine", 12, 5, M=M, R0=Rx(-62))
    To(c, [(-.155, .102), (-.140, .108), (-.05, .080), (-.005, .055), (.015, 0)], "ottone", 10, M=M @ T((0, -.05, 0)) @ Sc(1, .74, 1))
    To(c, [(-.120, .112), (-.100, .109)], "ottone_scuro", 10, M=M @ T((0, -.05, 0)) @ Sc(1, .76, 1), cont=False)
    E(c, 0, -.05, -.160, .030, .030, .030, "ottone_scuro", seg=7, an=5, M=M)


def _spirale(giri, r0, r1, n, y=0.0, verso=1, a0=0.0, sporge=0.0):
    return [((r0 + (r1 - r0) * i / (n - 1)) * math.cos(a0 + verso * giri * 2 * math.pi * i / (n - 1)), y - sporge * i / (n - 1), (r0 + (r1 - r0) * i / (n - 1)) * math.sin(a0 + verso * giri * 2 * math.pi * i / (n - 1))) for i in range(n)]


CRANIO = ("sfera", 0, 0, 0, .185, .180, .195)


def testa(tipo="ricciolo", espr="aperti", lupo=False):
    """Testa col muso verso -Y e l'origine al centro del cranio. espr = aperti | felici | chiusi | stupiti | offesi | furbi."""
    c = Costruttore()
    agn = tipo == "agnello"
    lane = LANE[tipo]
    pelo, muso = ("#CFC6B8", "#DED7CA") if tipo == "macchia" else ("tortora", "tortora_2")
    E(c, 0, 0, 0, .185, .180, .195, pelo, seg=10, an=7)
    lungo = tipo == "nasone"
    ym, zm, rm = (-.215, -.100, (.118, .190, .100)) if lungo else (-.145, -.080, (.118, .115, .092)) if agn else (-.150, -.085, (.128, .135, .105))
    E(c, 0, ym, zm, *rm, muso, seg=10, an=7)
    H = ("sfera", 0, ym, zm, *rm)
    if lungo:
        E(c, 0, ym - .175, zm + .015, .118, .095, .092, "#9B8F86", seg=10, an=7)   # un nasone tondo in punta
        H2 = ("sfera", 0, ym - .175, zm + .015, .118, .095, .092)
        for s in (-1, 1):
            decal(c, H2, ellisse(.018, .025, 7), s * .044, zm + .020, "inchiostro", .006)
    else:
        for s in (-1, 1):                                                   # narici a virgola
            decal(c, H, ellisse(.013, .021, 7), s * .037, zm + .022, "rosa" if agn else "inchiostro", .006, gira=s * 25)
    # bocca
    if lupo:
        _sorriso(c, H, zm)
    elif espr == "stupiti":
        decal(c, H, ellisse(.026, .032, 9), 0, zm - .045, "gola", .008)
    elif espr == "offesi":
        tratto(c, H, arco(0, zm - .085, .050, .038, 30, 150, 6), .010, "inchiostro")
    else:
        tratto(c, H, arco(0, zm - .012, .055, .044, 205, 335, 7), .0095, "inchiostro")
    # occhi
    k = 1.25 if agn else 1.12
    if tipo == "macchia":                                                   # la macchia nera attorno a un occhio
        decal(c, CRANIO, [(.088 * math.cos(rad(a)) * q, .112 * math.sin(rad(a)) * q) for a, q in zip(range(0, 360, 36), (1, 1.15, .95, 1.1, .95, 1.15, .95, 1.1, 1, .95))], .085, .050, "macchia", .003)
    if tipo != "frangia":
        _occhi(c, k, "furbi" if lupo else espr, "inchiostro" if tipo == "macchia" else "lana")
    # orecchie
    for s in (-1, 1):
        giu = {"felici": -14, "stupiti": -20, "offesi": 30}.get(espr, 14)
        col = "macchia" if tipo == "macchia" and s > 0 else pelo
        R = Ry(s * giu) @ Rx(-12)
        M = T((s * .165, .035, .055)) @ R
        E(c, s * .095, 0, 0, .125, .036, .060, col, seg=7, an=5, M=M)
        E(c, s * .105, -.026, -.002, .085, .016, .034, "rosa", seg=6, an=4, cont=False, M=M)
    # ciuffo di lana
    rnd = random.Random(len(tipo))
    if tipo == "agnello":
        for x, y, z, r in ((0, -.03, .20, .080), (-.06, .05, .18, .075), (.07, .04, .18, .070)):
            grumo(c, x, y, z, r, lane[0], rnd=rnd)
    elif tipo != "frangia":
        for i, (x, y, z, r) in enumerate(((0, -.055, .185, .095), (-.105, -.015, .165, .085), (.105, -.015, .165, .085), (0, .085, .175, .115), (-.10, .10, .12, .095), (.10, .10, .12, .095))):
            grumo(c, x, y, z, r, lane[i % 3], rnd=rnd, an=4)
    _accessorio(c, tipo, lane, rnd)
    return c


def _occhi(c, k, espr, riga="lana"):
    H = CRANIO
    for s in (-1, 1):
        x, z = s * .083, .048
        if espr == "chiusi":
            tratto(c, H, arco(x, z + .012, .042 * k, .032 * k, 200, 340, 6), .012, riga)
        elif espr == "felici":
            tratto(c, H, arco(x, z - .020, .042 * k, .044 * k, 12, 168, 7), .0135, riga)
        elif espr == "offesi":                                              # palpebre strette e sopracciglio su
            tratto(c, H, [(x - .042 * k, z), (x + .042 * k, z)], .0125, riga)
            tratto(c, H, [(x - s * .040 * k, z + .035), (x + s * .042 * k, z + .070)], .014, "inchiostro", h=.014)
        else:
            g = 1.22 if espr == "stupiti" else 1.0
            decal(c, H, ellisse(.045 * k * g, .054 * k * g, 12), x, z, "bianco", .007)
            p = .50 if espr == "stupiti" else .74
            dx, dz = {"furbi": (.012, -.004)}.get(espr, (-s * .006, -.004))
            decal(c, H, ellisse(.032 * k * p, .042 * k * p, 10), x + dx, z + dz, "inchiostro", .013, anelli=(1.0,))
            decal(c, H, ellisse(.009 * k, .010 * k, 6), x + dx + .010, z + .014, "bianco", .019, anelli=(1.0,))
            if espr == "furbi":                                             # palpebra a mezz'asta, tirata verso il naso
                decal(c, H, [(-.052 * k, .004 + s * .010), (.052 * k, .004 - s * .010), (.048 * k, .044 * k), (.02 * k, .066 * k), (-.02 * k, .066 * k), (-.048 * k, .044 * k)], x, z + .006, "ardesia", .024)


def _sorriso(c, H, zm):
    """Mezzo sorriso coi denti: sale da una parte sola (quella verso chi guarda)."""
    su, giu = [(.055, -.006), (.005, -.014), (-.048, -.002), (-.092, .034), (-.118, .084)], [(-.116, .030), (-.076, -.040), (-.014, -.068), (.040, -.046)]
    decal(c, H, su + giu, 0, zm - .008, "gola", .010)
    for i in range(4):                                                      # denti a sega, appesi al labbro di sopra
        (x0, z0), (x1, z1) = su[i], su[i + 1]
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        decal(c, H, [(x0 - mx, z0 - mz), (x1 - mx, z1 - mz), (-.004, -.046)], mx, mz + zm - .008, "unghia", .018, anelli=(1.0,))
    tratto(c, H, [(x, z + zm - .006) for x, z in su], .0085, "ardesia_scura", h=.014)


def _accessorio(c, tipo, lane, rnd):
    if tipo == "capofila":                                                  # fiocco ruggine fra le orecchie
        M = T((0, -.085, .285)) @ Rx(-14)
        for s in (-1, 1):
            c.aggiungi(*tornio([(-.01, .022), (.07, .070), (.155, .088), (.175, .060), (.16, 0)], 6), mat("ruggine"), M=M @ Ry(s * 78) @ Sc(1, .55, 1))
            E(c, s * .105, -.042, .012, .045, .010, .028, "ruggine_scura", seg=7, an=5, cont=False, M=M)
            Tu(c, [(s * .02, .01, -.01), (s * .075, .0, -.10), (s * .11, .0, -.15)], [.022, .032, .036], "ruggine", 5, M=M, piatto=.5)
        E(c, 0, -.02, 0, .042, .042, .046, "ruggine_2", seg=7, an=5, M=M)
    elif tipo == "ricciolo":
        M = T((0, -.165, .235))
        p = _spirale(1.45, .100, .018, 13, 0, -1, rad(120), .05)
        Tu(c, [(-.03, .09, -.02)] + p, [.030] + [.040 - .012 * i / 12 for i in range(13)], "lana_3", 6, M=M)
    elif tipo == "occhiali":
        for s in (-1, 1):
            An(c, s * .088, -.188, .046, .078, .0135, "ruggine", 14, 5, M=I4, R0=Rz(s * 12))
            Tu(c, [(s * .160, -.170, .060), (s * .195, -.04, .075), (s * .17, .06, .07)], .011, "ruggine", 5)
        Tu(c, [(-.018, -.200, .055), (0, -.208, .066), (.018, -.200, .055)], .012, "ruggine", 5)
    elif tipo == "sorda":
        M = T((0, .045, .112)) @ Rx(-9)                                     # cuffia coi pizzi, e il cornetto acustico all'orecchio
        To(c, [(.00, .222), (.07, .232), (.16, .205), (.225, .125), (.25, 0)], lambda j, k: "ruggine_2" if k % 5 == 0 else "#D8A08C", 10, M=M)
        for i in range(10):
            a = 2 * math.pi * i / 10
            E(c, .225 * math.cos(a), .225 * math.sin(a), .00, .076, .076, .042, "lana_3", seg=6, an=4, M=M)
        C = T((.215, -.06, .03)) @ Ry(58) @ Rx(18)
        To(c, [(.0, .022), (.13, .030), (.24, .056), (.315, .110), (.335, .128)], "corno", 10, M=C)
        To(c, [(.318, .112), (.338, .100), (.30, .0)], "legno_scuro", 10, M=C, cont=False)
        To(c, [(.215, .054), (.245, .064)], "legno", 10, M=C)
    elif tipo == "corna":
        for s in (-1, 1):
            p = [(s * .085, -.01, .20), (s * .150, .01, .295), (s * .235, .015, .305), (s * .285, -.02, .235), (s * .262, -.05, .170), (s * .215, -.06, .185)]
            q, r = liscia(p, [.052, .047, .041, .034, .025, .012], 2)
            Tu(c, q, r, "corno", 6)
            for i in (2, 4, 6):
                Tu(c, [q[i], q[i] + (q[i + 1] - q[i]).normalized() * .014], r[i] * 1.10, "corno_2", 6, cont=False)
    elif tipo == "frangia":
        for i, (x, y, z, r) in enumerate(((0, .02, .175, .125), (-.10, .06, .14, .11), (.10, .06, .14, .11))):
            grumo(c, x, y, z, r, lane[i % 3], rnd=rnd)
        for i, x in enumerate((-.165, -.11, -.055, 0, .055, .11, .165)):   # ciocche che coprono gli occhi
            y = -.19 * math.sqrt(max(0, 1 - (x / .215) ** 2))
            fz = (-.075, -.02, -.055, -.005, -.06, -.015, -.07)[i]
            Tu(c, [(x * .45, -.03, .245), (x * .90, y * .95, .165), (x * 1.05, y - .035, .06), (x * 1.08, y - .030, fz)], [.045, .050, .043, .010], lane[i % 2], 5)
    elif tipo == "paglia":
        M = T((.01, .01, .165)) @ Rx(7) @ Ry(5)
        To(c, [(-.005, .315), (.012, .335), (.030, .300), (.040, .17)], lambda j, k: "paglia" if k % 2 else "paglia_2", 14, M=M)
        To(c, [(.02, .178), (.10, .172), (.175, .140), (.20, 0)], "paglia", 12, M=M)
        To(c, [(.035, .186), (.085, .184)], "ruggine", 12, M=M, cont=False)
        E(c, .13, -.155, .065, .040, .022, .040, "fungo", seg=7, an=5, M=M)


def pecora(tipo="ricciolo", posa="passo-a", espr=None, lupo=()):
    """La pecora intera. lupo: quali dettagli da lupo spuntano (coda, zampa, sorriso)."""
    c = corpo(tipo, posa)
    c.unisci(testa(tipo, espr or POSE[posa]["occhi"], "sorriso" in lupo), _m_testa(posa, tipo))
    for d in lupo:
        if d != "sorriso":
            c.unisci(dettaglio_lupo(d, posa))
    return c


# ---------------------------------------------------------------------------
# I lupi
# ---------------------------------------------------------------------------
def _coda_lupo(c, pti, r=1.0, M=I4):
    """Coda a pennello ardesia con la punta chiara."""
    p, q = liscia(pti, [.045 * r, .085 * r, .125 * r, .110 * r, .012 * r], 4)
    v, f = tubo(p, q, 8)
    base = len(c.v)
    c.aggiungi(v, [], mat("ardesia"), M=M)
    for i, fa in enumerate(f):
        m = mat("ardesia_3" if i // 8 >= len(p) - 6 + (i % 2) and i < 8 * (len(p) - 1) else "ardesia" if (i // 8 + i) % 3 else "ardesia_2")
        if m not in c.mats:
            c.mats.append(m)
        c.f.append([base + k for k in fa]), c.m.append(c.mats.index(m)), c.bordo.append(True)


def dettaglio_lupo(cosa, posa="passo-a"):
    """Un solo dettaglio, con la stessa origine della pecora: si disegna sopra."""
    c = Costruttore()
    P = POSE[posa]
    if cosa == "coda":                                                      # esce da sotto il codino e sale di fianco
        _coda_lupo(c, [(.02, .34, -.05), (.16, .56, -.02), (.40, .60, .14), (.52, .50, .40), (.42, .42, .62)], 1.0, P["corpo"])
    elif cosa == "zampa":                                                   # una zampa davanti con le unghie fuori
        g, p = (Vector(q) for q in P["zampe"][0])
        a = P["corpo"] @ Vector(_ANCHE[0])
        Tu(c, [a + (g - a) * .25, g, p + Vector((0, 0, .09))], [.064, .068, .066], "ardesia", 7)
        E(c, p.x, p.y - .045, p.z + .050, .088, .110, .052, "ardesia_2", seg=9, an=6)
        for dx in (-.055, 0, .055):
            To(c, [(0, .020), (.030, .015), (.072, 0)], "unghia", 5, M=T((p.x + dx, p.y - .130 + abs(dx) * .35, p.z + .045)) @ Rz(dx * -250) @ Rx(112))
    else:
        t = Costruttore()
        zm = -.085
        H = ("sfera", 0, -.150, zm, .130, .137, .107)
        _sorriso(t, H, zm)
        _occhi(t, 1.13, "furbi")
        c.unisci(t, _m_testa(posa))
    return c


MUSI = ["lungo", "tozzo", "smilzo"]
ACCESSORI = ["cuffietta", "baffi", "monocolo", "sciarpa"]
CRANIO_L = ("sfera", 0, 0, 0, .165, .155, .160)


def testa_lupo(muso="lungo", espr="stupiti", guarda=(0, 0)):
    """Testa di lupo col muso verso -Y, origine al centro del cranio."""
    c = Costruttore()
    E(c, 0, 0, 0, .165, .155, .160, "ardesia", seg=11, an=8)
    ln, lg, al = {"lungo": (.30, .085, .075), "tozzo": (.19, .120, .092), "smilzo": (.37, .062, .058)}[muso]
    for s in (-1, 1):                                                       # guance a punta
        To(c, [(0, .085), (.10, .050), (.17, 0)], "ardesia_3", 5, M=T((s * .105, .0, -.065)) @ Ry(s * 112))
    Tu(c, [(0, -.05, -.030), (0, -.14, -.045), (0, -.10 - ln * .75, -.055), (0, -.10 - ln, -.055)], [.120, lg * 1.18, lg, lg * .72], "ardesia_2", 8)
    Tu(c, [(0, -.08, -.085), (0, -.10 - ln * .5, -.050 - al * 1.05), (0, -.08 - ln * .90, -.050 - al * .95)], [.085, lg * .80, lg * .55], "ardesia_3", 7)
    E(c, 0, -.115 - ln, -.030, lg * .55, .045, lg * .45, "inchiostro", seg=8, an=6)
    for s in (-1, 1):                                                       # denti che spuntano di lato
        for i in range(4):
            y = -.13 - ln * (.28 + .20 * i)
            To(c, [(0, .017), (.045, 0)], "unghia", 4, M=T((s * lg * (.98 - .05 * i), y, -.060)) @ Rx(180) @ Ry(s * 12), cont=False)
    for s in (-1, 1):                                                       # orecchie
        a = {"stupiti": 62, "paura": 62, "furbi": 20}.get(espr, 20)
        piega = muso == "smilzo" and s > 0
        M = T((s * .095, .03, .115)) @ Ry(s * a * .55) @ Rx(-10)
        if piega:                                                           # un'orecchia che casca
            Tu(c, [(0, 0, 0), (.005, 0, .09), (.045, -.02, .145), (.100, -.04, .110), (.125, -.05, .035)], [.070, .064, .060, .046, .006], "ardesia", 6, M=M, piatto=.5)
            continue
        To(c, [(0, .068), (.11, .050), (.235, 0)], "ardesia", 5, M=M @ Sc(1, .5, 1))
        To(c, [(.02, .042), (.10, .030), (.18, 0)], "rosa", 4, M=M @ T((0, -.022, 0)) @ Sc(1, .35, 1), cont=False)
    H = CRANIO_L
    for s in (-1, 1):
        x, z = s * .070, .052
        g = 1.25 if espr in ("stupiti", "paura") else 1.0
        decal(c, H, ellisse(.044 * g, .052 * g, 12), x, z, "bianco", .007)
        p = .50 if g > 1 else .70
        decal(c, H, ellisse(.032 * p, .040 * p, 9), x + guarda[0], z + guarda[1], "inchiostro", .013)
        if espr == "furbi":
            decal(c, H, [(-.050, .006 + s * .010), (.050, .006 - s * .010), (.046, .046), (.02, .064), (-.02, .064), (-.046, .046)], x, z + .004, "ardesia_scura", .020)
        else:
            tratto(c, H, [(x - s * .045, z + .090), (x, z + .098), (x + s * .045, z + .070)], .013, "ardesia_scura", h=.010)
    for x, y, z, r in ((0, .02, .165, .045), (-.05, .05, .150, .040), (.05, .06, .150, .040)):   # ciuffo
        To(c, [(0, r), (.10, 0)], "ardesia_scura", 4, M=T((x, y, z - .02)) @ Ry(x * 500) @ Rx(-18))
    return c


def _mano_lupo(c, p, d, r=.050):
    p, d = Vector(p), Vector(d).normalized()
    E(c, *p, r, r * .9, r, "ardesia_2", seg=8, an=6)
    Q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for a in (-32, 0, 32):
        To(c, [(.02, .020), (.055, .016), (.105, 0)], lambda j, k: "ardesia_2" if j == 0 else "unghia", 5, M=T(p) @ Q @ Ry(a))


def lupo(posa="scoperto"):
    """Il lupo senza pelle: magro, in mutande a pois. scoperto = ginocchia strette e mani sulle mutande; fuga = gambe in spalla."""
    c = Costruttore()
    if posa == "scoperto":
        bac, petto, col = (0, .02, .46), (0, .0, .72), (0, -.03, .88)
        gambe = [((-.075, .02, .40), (-.030, -.07, .22), (-.105, .0, .0)), ((.075, .02, .40), (.030, -.07, .22), (.105, .0, .0))]
        bracc = [((-.125, 0, .79), (-.235, -.06, .63), (-.070, -.175, .47)), ((.125, 0, .79), (.285, -.04, .74), (.255, -.11, .97))]
        MT = T((0, -.07, 1.02)) @ Rz(-12) @ Rx(-6)
        coda = [(0, .10, .44), (-.10, .22, .30), (-.26, .28, .20), (-.38, .24, .28), (-.42, .20, .42)]
        incl, Mm = "stupiti", T((0, .02, .455))
    else:
        bac, petto, col = (0, .06, .52), (0, -.14, .72), (0, -.25, .84)
        gambe = [((-.075, .04, .47), (-.085, -.24, .40), (-.085, -.34, .14)), ((.075, .08, .47), (.085, .24, .30), (.085, .48, .34))]
        bracc = [((-.12, -.16, .78), (-.21, .05, .70), (-.19, .10, .92)), ((.12, -.16, .78), (.20, -.33, .66), (.15, -.50, .82))]
        MT = T((0, -.33, .96)) @ Rz(38) @ Rx(-4)
        coda = [(0, .16, .56), (.02, .34, .66), (.05, .54, .70), (.03, .74, .62), (.0, .86, .68)]
        incl, Mm = "paura", T((0, .065, .525)) @ Rx(30)
    stoffa(c, [bac, petto, col], [.100, .135, .070], ["ardesia"], 1.0, 9, 3)
    d = Vector(petto) - Vector(bac)
    for i in range(3):                                                      # costole: è magro
        q = Vector(bac) + d * (.55 + .22 * i)
        for s in (-1, 1):
            Tu(c, [q + Vector((s * .035, -.120 + .012 * i, 0)), q + Vector((s * .085, -.095, .020))], .010, "ardesia_3", 4, cont=False)
    _coda_lupo(c, coda, .80)
    # mutande a pois
    E(c, 0, 0, 0, .158, .135, .105, "lana_3", seg=14, an=8, M=Mm)
    An(c, 0, 0, .072, .128, .020, "ruggine", 14, 5, M=Mm @ Sc(1, .86, 1), R0=Rx(90))
    Hm = ("sfera", 0, 0, 0, .158, .135, .105)
    for g_ in (0, 180):
        for x, z in ((-.095, .010), (-.035, -.030), (.030, .022), (.095, -.015), (-.060, .050) if g_ else (.045, -.060)):
            decal(c, Hm, ellisse(.021, .021, 8), x, z, "ruggine", .006, M=Mm @ Rz(g_), anelli=(1.0,))
    for (a, g, p), s in zip(gambe, (-1, 1)):
        a, g, p = Vector(a), Vector(g), Vector(p)
        u = (g - a).normalized()
        Tu(c, [a, a + u * .085], [.078, .084], "lana_3", 8)                 # gambale
        Tu(c, [a, g, p + (Vector((0, 0, .05)) if posa == "scoperto" else Vector((0, 0, 0)))], [.046, .040, .034], "ardesia", 6)
        if posa == "scoperto":
            pd, M = p, T((p.x, p.y, 0)) @ Rz(s * 14)
        else:
            M = T(p) @ Rx(-38 if s < 0 else 105) @ T((0, 0, -.045))
        E(c, 0, -.065, .038, .060, .115, .038, "ardesia_2", seg=8, an=6, M=M)
        for dx in (-.036, 0, .036):
            To(c, [(0, .014), (.050, 0)], "unghia", 4, M=M @ T((dx, -.160 + abs(dx) * .5, .030)) @ Rx(100))
    for a, g, p in bracc:
        Tu(c, [a, g, p], [.046, .036, .031], "ardesia", 6)
        _mano_lupo(c, p, Vector(p) - Vector(g))
    c.unisci(testa_lupo("lungo", incl, (0, 0)), MT @ Sc(.98, .98, .98))
    return c.appoggia()


def _maschera(c, M, rnd):
    """Il muso di pecora vuoto che faceva da cappuccio: due buchi per gli occhi, orecchie molli."""
    E(c, 0, 0, 0, .165, .075, .190, "tortora", seg=10, an=7, M=M)
    E(c, 0, -.055, -.095, .110, .055, .085, "tortora_2", seg=9, an=6, M=M)
    H = ("sfera", 0, 0, 0, .165, .075, .190)
    for s in (-1, 1):                                                       # due buchi per guardare fuori, orlati
        decal(c, H, ellisse(.046, .056, 11), s * .072, .045, "corno", .006, M=M, anelli=(1.0,))
        decal(c, H, ellisse(.031, .041, 11), s * .072, .045, "inchiostro", .012, M=M, anelli=(1.0,))
        E(c, s * .20, .01, .0, .050, .022, .110, "tortora", seg=7, an=5, M=M @ attorno((s * .15, 0, .08), Ry(s * -24)))
    for x, z, r in ((0, .18, .085), (-.10, .15, .075), (.10, .15, .075)):
        grumo(c, x, .02, z, r, "lana", M, rnd)


def pelle(stato="vola"):
    """La pelle di pecora: vola = spalancata per aria (vista di fronte), cade = mucchietto per terra."""
    c = Costruttore()
    rnd = random.Random(5)
    if stato == "vola":                                                     # nel piano xz: il rovescio liscio coi bottoni, la lana tutt'attorno
        M = T((0, .0, .56)) @ Ry(10)
        pti = [(.30 * math.cos(rad(a)) * q, .36 * math.sin(rad(a)) * q) for a, q in zip(range(0, 360, 30), (1, 1.05, .92, 1, .92, 1.05, 1, 1.05, 1, .92, 1, 1.05))]
        for i, (x, z) in enumerate(pti):
            grumo(c, x, .02, z, .118 * rnd.uniform(.9, 1.1), ("lana", "lana_2", "lana_3")[i % 3], M, rnd)
        for i in range(5):                                                  # la schiena di lana, dietro
            a = rad(72 * i)
            grumo(c, .15 * math.cos(a), .10, .17 * math.sin(a), .16, "lana_2", M, rnd)
        E(c, 0, -.005, 0, .27, .055, .33, "corno", seg=12, an=7, M=M)
        H = ("sfera", 0, -.005, 0, .27, .055, .33)
        tratto(c, H, [(.02, .20), (-.02, .05), (.01, -.10), (-.02, -.26)], .010, "corno_2", h=.004, M=M)
        for z in (.10, -.04, -.18):                                         # bottoni e asole
            decal(c, H, ellisse(.026, .026, 8), .055, z, "ruggine", .014, M=M, anelli=(1.0,))
            tratto(c, H, [(-.085, z), (-.035, z)], .008, "legno_scuro", h=.006, M=M)
        for a, g in ((-148, -20), (-32, 20), (150, 15), (30, -15)):         # le quattro maniche vuote
            d = Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
            p = d * .34
            e = p + Vector((d.x * .17, -.05, d.z * .10 + .05))
            f = e + Vector((d.x * .06, -.03, -.13))
            Tu(c, [p, e, f], [.062, .052, .060], "tortora", 6, M=M)
            To(c, [(0, .062), (.05, .064), (.07, .050)], "zoccolo", 6, M=M @ T(f + Vector((0, 0, -.045))))
        _maschera(c, M @ T((.05, -.14, .40)) @ Ry(14) @ Rx(-10), rnd)
        c.appoggia()
    else:
        for i, (x, y, z, q, r_) in enumerate(_grumi(17, .34, .28, .12, .125, 4, .0)):
            grumo(c, x, y, z + .05, q, ("lana", "lana_2", "lana_3")[i % 3], I4, r_, .85)
        E(c, 0, 0, .05, .34, .28, .10, "lana_2", seg=10, an=6, cont=False)
        for x, y, g in ((-.34, -.14, 200), (.30, -.22, -40), (.36, .12, 15)):
            d = Vector((math.cos(rad(g)), math.sin(rad(g)), 0))
            Tu(c, [(x, y, .07), Vector((x, y, .055)) + d * .16], [.060, .052], "tortora", 6)
            Tu(c, [Vector((x, y, .058)) + d * .15, Vector((x, y, .058)) + d * .22], [.058, .060], "zoccolo", 6)
        _maschera(c, T((-.06, -.33, .15)) @ Rz(-8) @ Rx(-52), rnd)
        c.appoggia()
    return c


def ritratto(muso="lungo", accessorio="cuffietta"):
    """Quadretto del Libro delle Usanze: un lupo ancora mezzo vestito da pecora. Visto di fronte, alto 1."""
    c = Costruttore()
    im = MUSI.index(muso)
    pannello(c, arrotondato(.84, 1.0, .12, 4), .06, .05, "legno_scuro")
    c2 = Costruttore()
    pannello(c2, arrotondato(.72, .88, .09, 4), .008, .010, ("#B9C6BE", "#C9C3B2", "#BFC6CC")[im], False)
    c.unisci(c2)
    n = 24                                                                  # cornice di larice tonda
    bordo = [Vector((p[0], 0, p[1])) for p in arrotondato(.80, .96, .12, 5)]
    for a, b in zip(bordo, bordo[1:] + bordo[:1]):
        if (b - a).length > .02:
            Tu(c, [a, b], .036, "legno_2", 5)
    rnd = random.Random(3 + im)
    # busto e cappuccio di lana
    Tu(c, [(0, -.06, -.36), (0, -.08, -.20), (0, -.12, .0)], [.150, .105, .090], "ardesia_scura", 8)
    E(c, 0, -.04, -.33, .27, .05, .10, "lana_2", seg=10, an=6, cont=False)
    for i in range(7):
        a = rad(196 + 148 * i / 6)
        grumo(c, .26 * math.cos(a), -.08, -.19 + .16 * math.sin(a), .108, ("lana", "lana_2")[i % 2], rnd=rnd)
    for i in range(9):
        a = rad(-25 + 230 * i / 8)
        grumo(c, .225 * math.cos(a), -.03, .06 + .235 * math.sin(a), .080, ("lana", "lana_2", "lana_3")[i % 3], rnd=rnd)
    M = T((0, -.17, .04)) @ Rz((24, -26, 30)[im]) @ Rx((8, 17, 8)[im]) @ Sc(.92, .92, .92)
    c.unisci(testa_lupo(muso, ("furbi", "aperti", "furbi")[im], ((.008, 0), (0, 0), (-.008, .0))[im]), M)
    if accessorio == "cuffietta":
        To(c, [(.0, .150), (.07, .155), (.14, .118), (.17, 0)], lambda j, k: "ruggine_2" if k % 3 == 0 else "#D8A08C", 12, M=M @ T((0, .035, .128)) @ Rx(-9))
        for i in range(11):
            a = 2 * math.pi * i / 11
            E(c, .152 * math.cos(a), .152 * math.sin(a), 0, .046, .046, .032, "lana_3", seg=6, an=4, M=M @ T((0, .035, .128)) @ Rx(-9))
    elif accessorio == "baffi":
        ln = {"lungo": .30, "tozzo": .20, "smilzo": .37}[muso]
        for s in (-1, 1):
            p, r = liscia([(0, 0, 0), (s * .08, -.01, -.025), (s * .17, .01, .0), (s * .205, .02, .065)], [.030, .042, .026, .006], 3)
            Tu(c, p, r, "legno_scuro", 6, M=M @ T((0, -.125 - ln, -.085)))
    elif accessorio == "monocolo":
        s = -1 if im != 1 else 1
        An(c, s * (.072 if im != 1 else .084), -.170 if im != 1 else -.150, .060, .070, .015, "paglia", 14, 5, M=M, R0=Rz(s * 20))
        Tu(c, [(s * .135, -.145, .02), (s * .19, -.10, -.10), (s * .17, -.07, -.24)], .009, "paglia", 4, M=M)
    else:
        for i, (z, r) in enumerate(((-.235, .215), (-.175, .180))):
            An(c, 0, -.13, z, r, .052, "ruggine" if i == 0 else "ruggine_2", 14, 6, R0=Rx(-70), sz=.9)
        Tu(c, [(.10, -.33, -.22), (.15, -.36, -.32), (.16, -.35, -.42)], [.045, .052, .056], "ruggine", 6, piatto=.5)
    c.trasforma(T((0, 0, .5)))
    return c


# ---------------------------------------------------------------------------
# Le cose del ciglio: le sole macchie di colore
# ---------------------------------------------------------------------------
COSE = ["genziana", "sasso", "pozza", "campana", "spaventapasseri", "fungo"]


def _filo(c, x, y, h, piega, r, col, M=I4, cont=False):
    """Filo d'erba: una punta a tre lati che si piega."""
    Tu(c, [(x, y, 0), (x + piega[0] * .35, y + piega[1] * .35, h * .6), (x + piega[0], y + piega[1], h)], [r, r * .75, .002], col, 3, cont, M)


def _erbetta(c, x, y, k=1.0, seme=0, cont=False, cols=("erba", "erba_2")):
    rnd = random.Random(seme)
    for i in range(4):
        a = rad(90 * i + 45 + rnd.uniform(-25, 25))
        _filo(c, x + .03 * k * math.cos(a), y + .03 * k * math.sin(a), k * rnd.uniform(.10, .17), (.07 * k * math.cos(a), .07 * k * math.sin(a)), .020 * k, cols[i % 2], cont=cont)


def sasso_(c, x, y, z, rx, ry, rz, col, seme=1, cont=True, seg=8, an=5, M=I4):
    """Sasso sfaccettato: sfera coi vertici spinti a caso, col fondo piatto."""
    rnd = random.Random(seme)
    v, f = sfera(seg, an)
    R = Rz(rnd.uniform(0, 360))
    w = []
    for p in v:
        q = R @ (Vector(p) * rnd.uniform(.86, 1.12))
        w.append((x + q.x * rx, y + q.y * ry, z + max(q.z, -.25) * rz))
    c.aggiungi(w, f, mat(col), M=M, contorno=cont)


def _genziana():
    c = Costruttore()
    for a, l in ((15, .30), (95, .26), (165, .30), (230, .28), (305, .30)): # rosetta di foglie larghe
        d = Vector((math.cos(rad(a)), math.sin(rad(a)), 0))
        v, f = sfera(7, 5)
        c.aggiungi(v, f, mat("erba" if a % 2 else "erba_2"), M=T(d * l * .55 + Vector((0, 0, .055))) @ Rz(a) @ Ry(-14) @ Sc(l * .58, .085, .030))
    for x, y, h, g, t, k in ((-.16, .05, .36, -18, 8, .88), (.17, .06, .42, 20, 8, .92), (.0, -.05, .52, 0, 24, 1.12)):
        p = Vector((x, y, h))
        Tu(c, [(x * .2, y * .3, .03), (x * .7, y * .8, h * .55), p], [.026, .024, .028], "erba", 6)
        M = T(p) @ Ry(g) @ Rx(t) @ Sc(k, k, k)
        To(c, [(-.02, .034), (.03, .060)], "erba_2", 6, M=M)
        To(c, [(.02, .050), (.11, .074), (.19, .098)], lambda j, q: "genziana" if q % 2 else "genziana_scura", 10, M=M)
        for i in range(5):                                                  # petali a punta, aperti
            a = rad(72 * i - 90)
            d = Vector((math.cos(a), math.sin(a), 0))
            n = Vector((-d.y, d.x, 0))
            b, e = d * .070 + Vector((0, 0, .185)), d * .205 + Vector((0, 0, .235))
            m = d * .135 + Vector((0, 0, .222))
            vs = [b - n * .050, b + n * .050, m + n * .068, e, m - n * .068, m + Vector((0, 0, .018))]
            vs += [q - Vector((0, 0, .020)) for q in vs[:5]]
            c.aggiungi(vs, [[0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 4, 5], [4, 0, 5], [6, 10, 9, 8, 7], [0, 6, 7, 1], [1, 7, 8, 2], [2, 8, 9, 3], [3, 9, 10, 4], [4, 10, 6, 0]], mat("genziana_2" if i % 2 else "genziana"), M=M)
        D(c, 0, 0, .188, .066, .012, "genziana_scura", 10, False, M)
        E(c, 0, 0, .215, .026, .026, .030, "gambo", seg=6, an=5, cont=False, M=M)
    return c


def _sasso():
    c = Costruttore()
    sasso_(c, 0, 0, .15, .36, .29, .40, "pietra_2", 4, seg=10, an=7)
    sasso_(c, .33, -.12, .05, .14, .12, .13, "pietra", 8)
    sasso_(c, -.34, -.10, .03, .10, .09, .09, "pietra_2", 9, seg=7)
    rnd = random.Random(3)
    for x, y, z, r in ((-.03, -.04, .505, .155), (.13, -.02, .46, .120), (-.17, -.06, .43, .125), (.02, -.17, .43, .120), (-.10, -.20, .33, .085), (.21, -.12, .35, .080)):
        grumo(c, x, y, z, r, "muschio" if r > .1 else "#9DBB69", rnd=rnd, k=.55)
    grumo(c, .33, -.13, .17, .075, "muschio", rnd=rnd, k=.5)
    for x, y in ((-.24, -.24), (.14, -.30)):
        _erbetta(c, x, y, .9, int(x * 100), True)
    return c


def _pozza():
    """Tonda come uno specchio, con l'orlo di sassolini, il riflesso e le canne."""
    c = Costruttore()
    n = 16
    f = lambda a: 1 + .07 * math.sin(3 * a + 1) + .05 * math.sin(2 * a)
    orlo = [(.50 * f(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n), .43 * f(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    lastra(c, orlo, 0, .030, "terra_2", True)
    lastra(c, [(x * .86, y * .86) for x, y in orlo], .030, .006, "#6FA3B8")
    lastra(c, [(x * .72 - .01, y * .70 + .02) for x, y in orlo], .036, .004, "#8FC0CF")
    for x0, w, d in ((-.20, .07, .30), (-.06, .035, .24)):                  # due strisce di luce di traverso
        lastra(c, [(x0, -d * .7), (x0 + w, -d * .7), (x0 + w + .16, d * .7), (x0 + .16, d * .7)], .040, .003, "#E6F3F3")
    for i in range(0, n, 2):
        x, y = orlo[i]
        if i != 4:
            sasso_(c, x * .97, y * .97, .03, .060, .052, .050, ("pietra_2", "pietra", "pietra_3")[i // 2 % 3], i + 2, seg=6, an=4)
    for x, y, h, g in ((.22, .33, .56, .05), (.32, .25, .44, .10), (.12, .37, .46, -.03)):
        Tu(c, [(x, y, 0), (x + g * .4, y, h * .6), (x + g, y, h)], [.016, .014, .010], "erba", 5)
        Tu(c, [(x + g * .85, y, h * .84), (x + g, y, h * 1.0), (x + g * 1.1, y, h * 1.12)], [.028, .034, .022], "legno_3", 6)
    _filo(c, .40, .20, .36, (.14, 0), .024, "erba_2", cont=True)
    _filo(c, .05, .38, .30, (-.12, .02), .024, "erba_2", cont=True)
    return c


def _campana():
    c = Costruttore()
    sasso_(c, -.02, .02, .03, .17, .15, .10, "pietra", 5, seg=7)
    B(c, -.24, .02, .56, .10, .10, 1.12, "legno", .022)
    B(c, -.24, .02, 1.13, .15, .15, .05, "legno_2", .014)
    B(c, .05, .02, 1.00, .66, .075, .075, "legno_2", .018)
    Tu(c, [(-.22, .02, .70), (.05, .02, .97)], .030, "legno", 6)
    sasso_(c, -.25, -.06, .03, .13, .11, .09, "pietra_2", 11, seg=7)
    M = T((.20, .0, .945)) @ Ry(-7)
    Tu(c, [(0, .02, .04), (0, .0, -.05)], .020, "legno_scuro", 5, M=M)
    To(c, [(-.46, .195), (-.435, .205), (-.37, .160), (-.24, .125), (-.12, .095), (-.07, .050), (-.055, 0)], lambda j, k: "ottone_2" if j == 0 else "ottone", 12, M=M)
    To(c, [(-.40, .176), (-.375, .168)], "ottone_scuro", 12, M=M, cont=False)
    To(c, [(-.17, .112), (-.145, .106)], "ottone_scuro", 12, M=M, cont=False)
    E(c, .02, 0, -.49, .050, .050, .052, "ottone_scuro", seg=8, an=6, M=M)
    Tu(c, [(.02, 0, -.52), (.05, -.01, -.60), (.03, -.01, -.69)], .012, "ruggine", 5, M=M)
    E(c, .03, -.01, -.70, .026, .026, .034, "ruggine", seg=6, an=5, M=M)
    _erbetta(c, -.10, -.10, 1, 4, True)
    return c


def _spaventapasseri():
    c = Costruttore()
    Tu(c, [(0, .03, 0), (0, .03, .95)], .036, "legno", 6)
    Tu(c, [(-.46, .03, .80), (.46, .03, .76)], .026, "legno_2", 6)
    # giacca: busto a campana e maniche larghe
    To(c, [(.38, .215), (.45, .205), (.70, .150), (.83, .135), (.87, .06)], lambda j, k: "ruggine" if (k + j) % 3 else "ruggine_2", 10, M=Sc(1, .72, 1) @ T((0, .03, 0)))
    for s, z in ((-1, .800), (1, .765)):
        Tu(c, [(s * .10, .02, .80), (s * .26, .01, z + .005), (s * .38, .0, z - .010)], [.088, .080, .088], "ruggine", 7)
        for i in range(5):                                                  # paglia dalle maniche
            _filo(c, 0, 0, .15, (.05 * (i - 2) * .6, .02 * (i % 2)), .018, "paglia" if i % 2 else "paglia_2", T((s * .37, 0, z - .010)) @ Ry(s * 100), True)
    for i in range(7):                                                      # paglia da sotto
        a = rad(360 * i / 7)
        _filo(c, .12 * math.cos(a), .03 + .08 * math.sin(a), .15, (.05 * math.cos(a), .04 * math.sin(a)), .020, "paglia" if i % 2 else "paglia_2", T((0, 0, .40)) @ Rx(180) @ T((0, -.06, 0)), True)
    B(c, .075, -.135, .55, .10, .02, .10, "paglia", .008, Rz(6) @ Ry(8))    # toppa
    for z in (.53, .64, .75):
        E(c, -.01, -.150 + (z - .53) * .12, z, .017, .012, .017, "lana", seg=6, an=4, cont=False)
    An(c, 0, .0, .875, .085, .030, "genziana", 10, 5, R0=Rx(90), cont=True)
    # testa di tela e cappello
    E(c, 0, 0, 1.0, .150, .135, .145, "paglia", seg=10, an=8)
    H = ("sfera", 0, 0, 1.0, .150, .135, .145)
    for s in (-1, 1):
        decal(c, H, ellisse(.019, .023, 8), s * .050, 1.015, "inchiostro", .006, anelli=(1.0,))
    tratto(c, H, arco(0, .975, .058, .040, 200, 340, 7), .008, "legno_scuro")
    for i in (-1, 0, 1):
        x = i * .036
        z = .935 + abs(i) * .012
        tratto(c, H, [(x, z - .014), (x, z + .014)], .006, "legno_scuro")
    To(c, [(0, .030), (.085, 0)], "ruggine_2", 5, M=T((0, -.125, 1.00)) @ Rx(92))
    M = T((.01, .03, 1.090)) @ Ry(9) @ Rx(-24)
    To(c, [(-.008, .215), (.010, .225), (.028, .13)], "legno_3", 11, M=M)
    To(c, [(.01, .130), (.07, .115), (.20, .050), (.235, 0)], lambda j, k: "legno" if k % 2 else "legno_3", 9, M=M)
    To(c, [(.030, .134), (.062, .126)], "ruggine", 9, M=M, cont=False)
    return c


def _fungo():
    c = Costruttore()

    def uno(x, y, k, g):
        M = T((x, y, 0)) @ Ry(g) @ Sc(k, k, k)
        To(c, [(0, .105), (.06, .115), (.20, .080), (.34, .085)], "gambo", 9, M=M)
        To(c, [(.215, .135), (.245, .125), (.262, .08)], "lana_3", 9, M=M)
        To(c, [(.285, .0), (.295, .20), (.300, .285), (.345, .295), (.45, .235), (.535, .130), (.565, 0)], lambda j, q: "lana_2" if j < 2 else "fungo" if (j + q) % 4 else "fungo_2", 12, M=M)
        H = lambda a, q: Vector((.30 * math.cos(q) * math.cos(a), .30 * math.cos(q) * math.sin(a), .315 + .255 * math.sin(q)))
        for a, q, r in ((-90, 38, .050), (-48, 20, .040), (-130, 18, .042), (-10, 42, .044), (180, 40, .046), (100, 50, .045), (-75, 72, .046), (40, 16, .035), (-165, 12, .030)):
            p = H(rad(a), rad(q))
            n = Vector((p.x, p.y, (p.z - .315) * 1.3)).normalized()
            E(c, 0, 0, 0, r, r, .018, "bianco", seg=7, an=4, M=M @ T(p * 1.0 + n * .002) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), cont=False)
    uno(0, 0, 1.12, -3)
    uno(.34, -.10, .56, 9)
    uno(-.33, -.06, .42, -10)
    for x, y, q in ((-.16, -.20, 1), (.17, -.24, 2), (.46, .02, 3)):
        _erbetta(c, x, y, .9, q, True)
    return c


def cosa(nome="genziana"):
    return {"genziana": _genziana, "sasso": _sasso, "pozza": _pozza, "campana": _campana, "spaventapasseri": _spaventapasseri, "fungo": _fungo}[nome]().appoggia(0)


# ---------------------------------------------------------------------------
# Cartelli, cancello, staccionata, nebbia, larici
# ---------------------------------------------------------------------------
SEGNI = ["arco", "v", "ricciolo", "trattino"]


def punti_segno(segno, k=1.0):
    """Il segno del gesto come linea (x, z): arco = saltello, v = inchino, ricciolo = giravolta, trattino = niente."""
    p = {"arco": [(x, .15 - 5.2 * x * x) for x in [(-.21 + .42 * i / 8) for i in range(9)]],
         "v": [(-.19, .13), (-.095, -.01), (0, -.14), (.095, -.01), (.19, .13)],
         "ricciolo": [(x, z) for x, _, z in _spirale(1.55, .035, .185, 16, 0, 1, rad(-40))],
         "trattino": [(-.18, 0), (-.06, 0), (.06, 0), (.18, 0)]}[segno]
    return [(x * k, z * k) for x, z in p]


def cartello(segno="arco", ottone=False):
    """Tavola di larice col segno; quando l'usanza è famosa ha la cornice d'ottone."""
    c = Costruttore()
    sasso_(c, -.07, -.02, .02, .10, .09, .07, "pietra", 3, seg=6, an=4)
    sasso_(c, .08, .0, .02, .08, .08, .06, "pietra_2", 6, seg=6, an=4)
    B(c, 0, .05, .34, .085, .075, .68, "legno_3", .018)
    zc = .78
    if ottone:
        pannello(c, [(x, z) for x, z in arrotondato(.74, .62, .07, 3)], .035, .060, "ottone", M=T((0, 0, zc)))
        pannello(c, arrotondato(.62, .50, .04, 3), -.025, .006, "tavola", False, T((0, 0, zc)))
        for s in (-1, 1):
            for t in (-1, 1):
                E(c, s * .315, -.030, zc + t * .255, .030, .020, .030, "ottone_2", seg=7, an=4)
        To(c, [(0, .05), (.05, .060), (.10, .030), (.13, 0)], "ottone_2", 7, M=T((0, .0, zc + .30)))
    else:
        for i, (z, w, g) in enumerate(((-.165, .66, 1.5), (.0, .70, -1), (.165, .64, 1))):   # tre assi storte
            B(c, .01 * (i - 1), .01 - .001 * i, zc + z, w, .050, .160, ("tavola", "tavola_2", "tavola")[i], .016, Ry(g))
        for s in (-1, 1):
            E(c, s * .27, -.022, zc, .016, .010, .016, "legno_scuro", seg=6, an=4, cont=False)
    y = -.042
    pti = [(x, y, z + zc - (.02 if segno == "arco" else 0)) for x, z in punti_segno(segno, 1.0)]
    Tu(c, pti, .030, "lana_3", 7)
    if segno == "arco":                                                     # puntini di partenza e d'arrivo: è un salto, non un arco
        for s in (-1, 1):
            E(c, s * .21, y, zc - .165, .032, .020, .032, "lana_3", seg=7, an=5)
    return c.appoggia(0)


def cancello():
    """Il cancello fra un tratto e l'altro: aperto, con la lavagna dei lupi appesa all'architrave. Il numero lo scrive il canvas."""
    c = Costruttore()
    for s in (-1, 1):
        B(c, s * 1.02, 0, .98, .17, .17, 1.96, "legno", .03)
        sasso_(c, s * 1.02, -.07, .03, .19, .15, .13, "pietra_2", 5 + s, seg=7)
        sasso_(c, s * 1.16, .05, .03, .13, .12, .10, "pietra", 8 + s, seg=7)
        M = T((s * .93, .03, 0)) @ Rz(-s * 62)                              # le ante spalancate all'indietro
        for z in (.24, .46, .68):
            B(c, -s * .38, 0, z, .74, .050, .085, "legno_2", .014, M=M)
        B(c, -s * .05, .0, .46, .075, .070, .66, "legno_3", .014, M=M)
        B(c, -s * .71, .0, .46, .075, .070, .66, "legno_3", .014, M=M)
        B(c, -s * .38, .035, .46, .76, .030, .065, "legno_3", .010, Ry(-s * 28), M=M)
    B(c, 0, 0, 1.94, 2.50, .15, .15, "legno_2", .03, Ry(.8))
    for s in (-1, 1):
        Tu(c, [(s * .92, 0, 1.60), (s * .66, 0, 1.88)], .040, "legno", 6)
        Tu(c, [(s * .32, -.09, 1.90), (s * .32, -.10, 1.72)], .014, "legno_scuro", 5)
    # lavagna (verde scuro: l'ardesia è dei lupi) col muso di lupo di gesso e lo spazio per il numero
    M = T((0, -.10, 1.50)) @ Ry(-1.5)
    B(c, 0, 0, 0, .92, .050, .50, "tavola", .018, M=M)
    B(c, 0, -.028, 0, .80, .010, .38, "lavagna", .003, M=M, cont=False)
    g = "lana_3"
    muso = [(-.100, .125), (-.064, .055), (.064, .055), (.100, .125), (.105, .000), (.045, -.085), (.0, -.120), (-.045, -.085), (-.105, .000), (-.100, .125)]
    Tu(c, [(x - .20, -.036, z) for x, z in muso], .0105, g, 4, False, M)
    for s in (-1, 1):
        E(c, -.20 + s * .040, -.036, .010, .013, .008, .018, g, seg=6, an=4, cont=False, M=M)
    E(c, -.20, -.036, -.095, .022, .008, .015, g, seg=6, an=4, cont=False, M=M)
    Tu(c, [(.03, -.036, -.03), (.09, -.036, .03)], .010, g, 4, False, M)    # per
    Tu(c, [(.03, -.036, .03), (.09, -.036, -.03)], .010, g, 4, False, M)
    B(c, .30, -.050, -.262, .12, .045, .022, "lana_3", .006, M=M)           # gessetto
    return c.appoggia(0)


STACCIONATA_L = 1.8


def staccionata():
    """Un tratto di staccionata lungo 1,8, da ripetere in fila: i correnti arrivano fino ai bordi."""
    c = Costruttore()
    for z, r in ((.26, -.6), (.50, .7)):
        B(c, 0, .02, z, STACCIONATA_L, .050, .095, "legno", .014, Ry(r))
    for i, (x, h) in enumerate(((-.60, .74), (0, .70), (.60, .76))):
        B(c, x, -.03, h / 2, .115, .070, h, ("legno_2", "legno", "legno_2")[i], .020, Ry((1.5, -1, .5)[i]))
        To(c, [(0, .082), (.07, 0)], "legno_2", 4, M=T((x, -.03, h - .01)) @ Sc(.95, .6, 1))
    for x, s in ((-.70, 1), (.48, 2), (.10, 3)):
        _erbetta(c, x, -.08, 1, s, True)
    return c.appoggia(0)


NEBBIA_L = 3.6


def nebbia(n=1):
    """Striscia di nebbia vista di fronte, larga 3,6 e ripetibile: veli sovrapposti, sempre più pieni in basso (1) o in alto e in basso sfumati (2)."""
    c = Costruttore()
    N = 24
    alti = (.95, .74, .54, .36) if n == 1 else (.62, .50, .38, .26)
    for q, h in enumerate(alti):
        f = lambda x: .075 * math.sin(2 * math.pi * (2 * x / NEBBIA_L) + q * 1.7) + .045 * math.sin(2 * math.pi * (3 * x / NEBBIA_L) + q * 2.9 + n)
        xs = [-NEBBIA_L / 2 + NEBBIA_L * i / N for i in range(N + 1)]
        su = [(x, h + f(x)) for x in xs]
        giu = [(x, 0) for x in xs] if n == 1 else [(x, -h - .7 * f(x + .9)) for x in xs]
        v = [(x, -.02 * q, z) for x, z in su] + [(x, -.02 * q, z) for x, z in giu]
        m = velato("nebbia", (.22, .26, .30, .34)[q], .45)
        c.aggiungi(v, [[i, N + 1 + i, N + 2 + i, i + 1] for i in range(N)], m, contorno=False)
    return c if n == 1 else c.appoggia()


TONI = {"vicino": 0.0, "mezzo": .45, "lontano": .70}


def _larice(c, x, y, k=1.0, t=0.0, seme=1, cont=True, tronco=.50, M=I4, palchi=5):
    """Larice: tronco sottile e palchi di rami spioventi; t = quanto è già nella nebbia."""
    rnd = random.Random(seme)
    Q = M @ T((x, y, 0)) @ Sc(k, k, k)
    Tu(c, [(0, 0, 0), (rnd.uniform(-.02, .02), 0, 1.0), (0, 0, 2.0)], [.085, .060, .02], mischia("legno_3", "nebbia", t), 6, cont, Q)
    a, b = mischia("larice", "nebbia", t), mischia("#62736B", "nebbia", t)
    for i in range(palchi):
        u = i / (palchi - 1)
        z = tronco + (1.72 - tronco) * u
        r = (.41 * (1 - u) + .14 * u) * rnd.uniform(.94, 1.06)
        h = .56 * (1 - u) + .46 * u
        n = 9
        v, f = tornio([(z - .05, r), (z + .05, r * .80), (z + h * .55, r * .34), (z + h, 0)], n, rnd.random())
        v = [(px * (1.13 if j % 2 and j < n else 1), py * (1.13 if j % 2 and j < n else 1), pz - (.085 if j % 2 and j < n else 0)) for j, (px, py, pz) in enumerate(v)]
        c.aggiungi(v, f, mat(a if i % 2 else b), M=Q, contorno=cont)


def larice(tono="vicino"):
    c = Costruttore()
    _larice(c, 0, 0, 1.0, TONI[tono], {"vicino": 2, "mezzo": 5, "lontano": 8}[tono], tono == "vicino")
    return c.appoggia(0)


def festone(largo=3.3):
    """Filo di bandierine da tirare sopra la strada del paese (sta davanti al gregge: è a parte). Origine al centro, in basso."""
    c = Costruttore()
    f = lambda x: 1.0 * (x / (largo / 2)) ** 2 * .30
    xs = [-largo / 2 + largo * i / 16 for i in range(17)]
    Tu(c, [(x, 0, f(x) + .26) for x in xs], .014, "legno_scuro", 5)
    for i in range(11):
        x = -largo / 2 + largo * (i + .5) / 11
        g = math.degrees(math.atan(2 * x / (largo / 2) ** 2 * .30))
        pannello(c, [(-.105, 0), (.105, 0), (0, -.25)], .008, .016, ("ruggine", "lana", "genziana", "lana")[i % 4], M=T((x, 0, f(x) + .255)) @ Ry(-g))
    return c.appoggia()


# ---------------------------------------------------------------------------
# I fondi: cinque tratti di sentiero a moduli ripetibili
# ---------------------------------------------------------------------------
FONDI = ["prato", "torrente", "bosco", "pietraia", "paese"]
LARGO_LATO = 6.4                                                            # modulo orizzontale
SUOLO = {  # erba (tre toni), sentiero (tre toni), orlo del sentiero
    "prato": (("prato", "prato_2", "prato_3"), ("terra", "terra_2", "terra_3"), "orlo"), "torrente": (("prato", "#8FA590", "prato_3"), ("terra", "terra_2", "terra_3"), "orlo"),
    "bosco": (("sottobosco", "sottobosco_2", "sottobosco_3"), ("#A3978A", "#998D80", "#ABA092"), "#877F70"), "pietraia": (("ghiaia", "ghiaia_2", "ghiaia_3"), ("#BDB6A8", "#B3AC9E", "#C6C0B3"), "#9A978D"),
    "paese": (("prato", "#8C9F8A", "prato_2"), ("ciottolo", "ciottolo_2", "ciottolo_3"), "#8F8A7E")}
SERPE = .30                                                                 # quanto serpeggia il sentiero in verticale
SENTIERO = 1.50                                                             # quanto è largo


def centro(y):
    """Mezzeria del sentiero verticale alla quota y del modulo (periodica)."""
    return SERPE * math.sin(2 * math.pi * y / MODULO)


def _terreno(c, x0, x1, y0, y1, nx, ny, colori, seme, period="y"):
    """Prato a triangoli di tre toni; i bordi che si ripetono hanno gli stessi vertici."""
    rnd = random.Random(seme)
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    v, tri = [], {k: [] for k in colori}
    for j in range(ny + 1):
        for i in range(nx + 1):
            bordo = i in (0, nx) or j in (0, ny)
            jx, jy = (0, 0) if bordo else (rnd.uniform(-.28, .28) * dx, rnd.uniform(-.28, .28) * dy)
            v.append((x0 + i * dx + jx, y0 + j * dy + jy, 0))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            q = [a, a + 1, a + nx + 2, a + nx + 1]
            for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if (i + j) % 2 else ([q[0], q[1], q[3]], [q[1], q[2], q[3]]):
                tri[rnd.choice((colori[0], colori[0], colori[1], colori[2]))].append(t)
    for k, f in tri.items():
        if f:
            c.aggiungi(v, f, mat(k), contorno=False)


def _nastro(c, mezzeria, a0, a1, larg, n, colori, z, seme, sfrangia=.06, per=None):
    """Nastro di strada lungo t da a0 a a1: mezzeria(t) -> (x, y). Il bordo è irregolare ma si ripete."""
    rnd = random.Random(seme)
    m = 4
    js = [[rnd.uniform(-sfrangia, sfrangia) if k in (0, m) else rnd.uniform(-.06, .06) for k in range(m + 1)] for _ in range(n)]
    js.append(js[0])
    v = []
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        p, q = Vector(mezzeria(t)), Vector(mezzeria(t + .01))
        d = (q - p).normalized()
        nn = Vector((d.y, -d.x))
        for k in range(m + 1):
            s = (k / m - .5) * larg + js[i][k]
            w = p + nn * s
            if i in (0, n):                                                 # ai capi il taglio è dritto, così i moduli combaciano
                w = Vector((p.x + s, p.y)) if abs(d.y) > abs(d.x) else Vector((p.x, p.y - s))
            v.append((w.x, w.y, z))
    f = {k: [] for k in colori}
    for i in range(n):
        for k in range(m):
            a = i * (m + 1) + k
            q = [a, a + m + 1, a + m + 2, a + 1]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                f[rnd.choice(colori)].append(list(t))
    for k, ff in f.items():
        if ff:
            # le facce devono guardare in su
            a, b, d = (Vector(v[i]) for i in ff[0])
            if (b - a).cross(d - a).z < 0:
                ff = [list(reversed(t)) for t in ff]
            c.aggiungi(v, ff, mat(k), contorno=False)


def _ciottolato(c, mezzeria, a0, a1, larg, n, z, seme):
    """Selciato: file di pietre sfalsate, appena staccate l'una dall'altra."""
    rnd = random.Random(seme)
    passo = (a1 - a0) / n
    for i in range(n):
        t = a0 + passo * (i + .5)
        p, q = Vector(mezzeria(t)), Vector(mezzeria(t + .01))
        d = (q - p).normalized()
        nn = Vector((d.y, -d.x))
        m = 5
        for k in range(m):
            s0, s1 = ((k + (.5 if i % 2 else 0)) / m - .5) * larg, ((k + 1 + (.5 if i % 2 else 0)) / m - .5) * larg
            s0, s1 = max(s0, -.5 * larg), min(s1, .5 * larg)
            if i % 2 and k == m - 1:
                s1 = .5 * larg
            g = .022
            a = [p + nn * s0 - d * passo / 2, p + nn * s1 - d * passo / 2, p + nn * s1 + d * passo / 2, p + nn * s0 + d * passo / 2]
            m0 = (a[0] + a[2]) / 2
            a = [m0 + (w - m0) * .90 + Vector((rnd.uniform(-g, g), rnd.uniform(-g, g))) for w in a]
            fa = [0, 1, 2, 3]
            if (a[1] - a[0]).cross(a[2] - a[0]) < 0:
                fa.reverse()
            c.aggiungi([(w.x, w.y, z) for w in a], [fa], mat(rnd.choice(("ciottolo", "ciottolo_2", "ciottolo_3"))), contorno=False)


def _casa(c, x, y, w, d, h, giro=0.0, seme=1, porta=True):
    """Casetta di montagna: zoccolo di pietra, muro chiaro, tetto di scandole, ballatoio."""
    M = T((x, y, 0)) @ Rz(giro)
    rnd = random.Random(seme)
    B(c, 0, 0, .14, w + .05, d + .05, .28, "pietra_2", .02, M=M)
    B(c, 0, 0, .14 + h / 2, w, d, h - .02, ("muro", "muro_2")[seme % 2], .02, M=M)
    sp, colmo = .16, h + .14 + w * .40
    for s in (-1, 1):                                                       # falde
        v = [(0, -d / 2 - sp, colmo), (s * (w / 2 + sp), -d / 2 - sp, h + .03), (s * (w / 2 + sp), d / 2 + sp, h + .03), (0, d / 2 + sp, colmo)]
        v += [(a, b, z + .07) for a, b, z in v]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        if s > 0:
            f = [list(reversed(q)) for q in f]
        c.aggiungi(v, f, mat("tetto" if s < 0 else "tetto_2"), M=M)
    c.aggiungi([(-w / 2, -d / 2 + .004, h + .10), (w / 2, -d / 2 + .004, h + .10), (0, -d / 2 + .004, colmo)], [[0, 1, 2]], mat("legno_2"), M=M, contorno=False)   # timpano
    yf = -d / 2
    if porta:
        B(c, -w * .20, yf - .010, .36, .22, .03, .46, "ruggine_scura", .010, M=M)
        B(c, w * .22, yf - .010, .46, .17, .02, .19, "#6F8790", .006, M=M)
    for s in (-1, 1):
        B(c, s * w * .22, yf - .010, h - .06, .15, .02, .17, "#6F8790", .006, M=M)
        B(c, s * w * .22 - .11, yf - .016, h - .06, .055, .02, .19, "ruggine", .006, M=M, cont=False)
        B(c, s * w * .22 + .11, yf - .016, h - .06, .055, .02, .19, "ruggine", .006, M=M, cont=False)
    B(c, w * .25, d * .18, colmo + .02, .13, .13, .30, "pietra_2", .012, M=M)


def _fontana(c, x, y, k=1.0, giro=0):
    """Fontana di pietra con la colonnina e il getto."""
    M = T((x, y, 0)) @ Rz(giro) @ Sc(k, k, k)
    To(c, [(0, .30), (.20, .33), (.24, .33)], "pietra_2", 8, M=M)
    D(c, 0, 0, .245, .265, .004, "#8FC0CF", 8, False, M, .265)
    B(c, 0, .20, .36, .15, .15, .72, "pietra", .02, M=M)
    B(c, 0, .20, .74, .21, .21, .06, "pietra_2", .015, M=M)
    Tu(c, [(0, .13, .58), (0, .05, .58), (0, .03, .55)], .020, "legno_scuro", 5, M=M)
    Tu(c, [(0, .03, .55), (0, -.01, .45), (0, -.02, .25)], [.016, .018, .024], "acqua_3", 5, False, M)


def _stradina(nome, verso):
    """Le misure del modulo: bordi del terreno, mezzeria del sentiero e da dove a dove va."""
    if verso == "verticale":
        return (-1.8, 1.8, -MODULO / 2, MODULO / 2), (lambda t: (centro(t), t)), (-MODULO / 2, MODULO / 2), 30
    return (-LARGO_LATO / 2, LARGO_LATO / 2, -1.35, 2.75), (lambda t: (t, -.15 + .07 * math.sin(2 * math.pi * t / LARGO_LATO))), (-LARGO_LATO / 2, LARGO_LATO / 2), 18


def fondo(nome="prato", verso="verticale"):
    """Un modulo di terreno col sentiero e quello che ci cresce. Le cose del ciglio, i cartelli e la nebbia sono a parte."""
    c = Costruttore()
    (x0, x1, y0, y1), mezz, (a0, a1), n = _stradina(nome, verso)
    vert = verso == "verticale"
    erba, terra, orlo = SUOLO[nome]
    seme = FONDI.index(nome) * 7 + (1 if vert else 4)
    rnd = random.Random(seme)
    larg = SENTIERO if vert else 1.05
    _terreno(c, x0, x1, y0, y1, 7 if vert else 13, 21 if vert else 8, erba, seme)
    if nome != "paese":
        _nastro(c, mezz, a0, a1, larg + .20, n, [orlo], .004, seme + 1, .05)
        _nastro(c, mezz, a0, a1, larg, n, list(terra), .008, seme + 2, .05)
    else:
        _nastro(c, mezz, a0, a1, larg + .24, n, [orlo], .004, seme + 1, .03)
        _ciottolato(c, mezz, a0, a1, larg + .12, 46 if vert else 30, .010, seme + 2)

    def libero(x, y, r=.0):
        """Vero se il punto è fuori dal sentiero di almeno r."""
        return abs(x - centro(y)) > SENTIERO / 2 + .08 + r if vert else abs(y + .15) > larg / 2 + .12 + r

    def sparsi(quanti, r, fai, xm=.0):
        """Mette in giro «quanti» oggetti fuori dal sentiero, lontani dai bordi che si ripetono."""
        fatti, prove = [], 0
        while len(fatti) < quanti and prove < 900:
            prove += 1
            x, y = rnd.uniform(x0 + r + xm, x1 - r - xm), rnd.uniform(y0 + r + .1, y1 - r - .1)
            if libero(x, y, r) and all((x - a) ** 2 + (y - b) ** 2 > (r * 1.9) ** 2 for a, b in fatti) and not (nome == "torrente" and abs((y if vert else x - .0) - 0) < 1.15 + r):
                fatti.append((x, y))
                fai(x, y, len(fatti))
        return fatti

    acqua = lambda s: [(-1.8 + 3.6 * i / 14, s * (.80 + .07 * math.sin(i * 1.9 + s))) for i in range(15)] if vert else [(s * (.85 + .07 * math.sin(i * 1.9 + s)), y0 + (y1 - y0) * i / 14) for i in range(15)]
    if nome == "prato":
        sparsi(26, .07, lambda x, y, i: _erbetta(c, x, y, rnd.uniform(1.0, 1.5), i, cols=("erba", "prato_scuro")))
        sparsi(9, .09, lambda x, y, i: sasso_(c, x, y, .02, .09, .075, .07, ("pietra_2", "pietra_3")[i % 2], i, seg=6, an=4))
        sparsi(16, .05, lambda x, y, i: [Tu(c, [(x, y, 0), (x, y, .11)], .008, "erba", 3, False), E(c, x, y, .125, .032, .032, .020, "lana_3", seg=6, an=4, cont=False)])
        sparsi(5, .16, lambda x, y, i: [grumo(c, x + a * .09, y, .05, .10 + .02 * (a == 0), "erba", rnd=rnd) for a in (-1, 0, 1)])
    elif nome == "torrente":
        A, Z = acqua(-1), acqua(1)
        riva = lambda P, s, q: [(x, y + s * q) for x, y in P] if vert else [(x + s * q, y) for x, y in P]
        lastra(c, riva(A, -1, .16) + list(reversed(riva(Z, 1, .16))), .012, .004, "#8E9A8C")
        lastra(c, A + list(reversed(Z)), .017, .004, "acqua")
        for i in range(16):                                                 # filetti di corrente
            t, s = rnd.uniform(-1.5, 1.2) if vert else rnd.uniform(y0 + .2, y1 - .5), rnd.uniform(-.66, .66)
            l, w = rnd.uniform(.22, .46), rnd.uniform(.016, .030)
            q = [(t, s - w), (t + l, s - w * .3), (t + l, s + w * .3), (t, s + w)]
            lastra(c, q if vert else [(b, a) for a, b in q], .0225, .002, ("acqua_2", "acqua_3")[i % 2])
        for i, (t, s, r) in enumerate(((-1.45, -.62, .15), (-1.2, .30, .12), (1.25, .55, .16), (1.5, -.25, .13), (-1.55, .66, .11), (1.15, -.68, .11)) if vert else ((2.3, .60, .18), (1.5, -.45, .15), (-1.05, .5, .16), (2.0, -.05, .12), (-1.1, -.55, .13), (1.1, .68, .12))):
            sasso_(c, *((t, s) if vert else (s, t)), .03, r, r * .85, r * .8, ("pietra_2", "pietra", "pietra_3")[i % 3], i + 3, seg=7)
        nass = 9                                                            # passerella
        for s in (-1, 1):
            p = (lambda u: (s * .56, u, .05)) if vert else (lambda u: (u, -.15 + s * .36, .05))
            Tu(c, [p(-1.15), p(1.15)], .050, "legno_3", 6)
        for i in range(nass):
            u = -1.06 + 2.12 * i / (nass - 1)
            R = Rz(rnd.uniform(-2, 2))
            if vert:
                B(c, 0, u, .115, 1.42 + .06 * (i % 2), .215, .050, ("legno_2", "tavola_2", "legno")[i % 3], .014, R)
            else:
                B(c, u, -.15, .115, .215, .98 + .05 * (i % 2), .050, ("legno_2", "tavola_2", "legno")[i % 3], .014, R)
        sparsi(18, .07, lambda x, y, i: _erbetta(c, x, y, rnd.uniform(1.0, 1.5), i, cols=("erba", "prato_scuro")))
        sparsi(8, .12, lambda x, y, i: sasso_(c, x, y, .02, .12, .10, .09, ("pietra_2", "pietra_3")[i % 2], i, seg=6, an=4))
    elif nome == "bosco":
        if vert:
            posti = [(-1.66, -4.5, 1.05, 0), (1.70, -3.2, 1.15, 0), (-1.72, -1.3, 1.1, 0), (1.64, .7, 1.05, 0), (-1.60, 2.1, 1.0, 0), (1.70, 3.6, 1.1, 0), (-1.72, 4.7, 1.05, 0)]
        else:
            posti = [(-2.7, 2.35, 1.15, .45), (-1.75, 1.35, 1.10, 0), (-.75, 2.45, 1.05, .55), (.25, 1.55, 1.15, .1), (1.2, 2.40, 1.1, .5), (2.25, 1.30, 1.12, 0), (2.85, 2.45, .95, .55)]
        for i, (x, y, k, t) in enumerate(posti):
            _larice(c, x, y, k * (.80 if vert else 1), t, i + 3, t < .2, .55, palchi=4)
        sparsi(9, .14, lambda x, y, i: [Tu(c, [(x, y, 0), (x + d * .10, y - .02, .16), (x + d * .21, y - .04, .10)], [.016, .014, .002], ("erba", "#7D9683")[i % 2], 3, False) for d in (-1, -.35, .35, 1)], .2)   # felci
        sparsi(5, .16, lambda x, y, i: [B(c, x, y, .05, .36, .10, .10, "legno_3", .03, Rz(i * 50)), E(c, x + .18 * math.cos(rad(i * 50)), y + .18 * math.sin(rad(i * 50)), .05, .02, .04, .04, "tavola", seg=6, an=4, cont=False)] if i < 3 else sasso_(c, x, y, .02, .14, .12, .11, "pietra_3", i, seg=6, an=4), .25)
        sparsi(22, .05, lambda x, y, i: lastra(c, [(x - .05, y), (x + .01, y - .03), (x + .06, y + .01), (x, y + .035)], .004, .004, ("#A68F68", "#948563")[i % 2]))   # aghi dorati
    elif nome == "pietraia":
        sparsi(11, .22, lambda x, y, i: sasso_(c, x, y, .06, rnd.uniform(.19, .29), rnd.uniform(.16, .22), rnd.uniform(.17, .30), ("pietra_2", "pietra", "pietra_3")[i % 3], i, seg=8))
        sparsi(20, .09, lambda x, y, i: sasso_(c, x, y, .02, .10, .085, .08, ("pietra_2", "pietra", "pietra_3")[i % 3], i + 20, seg=6, an=4))
        for x, y in (((1.34, -1.4), (-1.40, 3.2)) if vert else ((-1.6, 1.25), (2.0, 1.7))):   # ometti di pietra
            for j, r in enumerate((.20, .16, .125, .085)):
                sasso_(c, x + (.02 if j % 2 else -.01), y, .07 + j * .125, r, r * .9, .080, ("pietra_2", "ghiaia_3", "pietra", "pietra_2")[j], j + 2, seg=7, an=4)
        sparsi(7, .07, lambda x, y, i: _erbetta(c, x, y, 1.1, i, cols=("erba", "prato_scuro")))
    else:
        if vert:
            for i, (x, y, g, h) in enumerate(((-1.92, -3.9, 8, .95), (1.98, -1.9, -8, 1.05), (-1.98, 1.15, 6, 1.0), (1.94, 3.6, -7, .95))):
                _casa(c, x, y, .95, 1.1, h, g, i + 1)
            _fontana(c, -1.32, -1.35, .88)
            _fontana_vasi = ((1.28, .6), (-1.26, 4.0), (1.30, -4.4))
        else:
            for i, (x, y, h) in enumerate(((-2.35, 1.75, 1.0), (.10, 1.95, 1.15), (2.30, 1.70, .98))):
                _casa(c, x, y, 1.25, .95, h, 0, i + 1)
            _fontana(c, -1.12, 1.05, 1.0)
            _fontana_vasi = ((1.25, .95), (-3.0, .9), (2.95, .95))
        for x, y in _fontana_vasi:                                          # botti tagliate con l'erba
            To(c, [(0, .12), (.10, .145), (.20, .135)], "legno", 8, M=T((x, y, 0)))
            To(c, [(.085, .150), (.12, .152)], "legno_scuro", 8, M=T((x, y, 0)), cont=False)
            for k in range(4):
                grumo(c, x + .07 * math.cos(k * 1.57), y + .07 * math.sin(k * 1.57), .22, .075, ("erba", "erba_2")[k % 2], rnd=rnd)
        sparsi(10, .07, lambda x, y, i: _erbetta(c, x, y, 1.1, i, cols=("erba", "prato_scuro")), .25 if vert else 0)
    return c


def arrivo():
    """La piazza del paese con la chiesetta: dove finisce la processione."""
    c = Costruttore()
    lastra(c, [(1.72 * math.cos(rad(22.5 + 45 * i)), .15 + 1.25 * math.sin(rad(22.5 + 45 * i))) for i in range(8)], 0, .05, "ciottolo_2", True)
    for r, col, z in ((.86, "ciottolo", .05), (.62, "ciottolo_3", .054), (.36, "ciottolo_2", .058)):
        lastra(c, [(1.72 * r * math.cos(rad(22.5 + 45 * i)), .15 + 1.25 * r * math.sin(rad(22.5 + 45 * i))) for i in range(8)], z, .003, col)
    Z = T((0, 0, .05))
    # navata
    y = .62
    B(c, .18, y, .12, 1.20, 1.02, .22, "pietra_2", .02, M=Z)
    B(c, .18, y, .52, 1.12, .94, .84, "muro", .02, M=Z)
    yf = y - .47
    for s in (-1, 1):
        v = [(.18, yf - .12, 1.56), (.18 + s * .70, yf - .12, .88), (.18 + s * .70, y + .58, .88), (.18, y + .58, 1.56)]
        v += [(a, b, q + .08) for a, b, q in v]
        f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        c.aggiungi(v, [list(reversed(q)) for q in f] if s > 0 else f, mat("tetto" if s < 0 else "tetto_2"), M=Z)
    pannello(c, [(-.36, .90), (.72, .90), (.18, 1.48)], yf + .03, .03, "muro", M=Z)
    An(c, .18, yf - .01, 1.10, .11, .020, "pietra", 12, 5, M=Z)             # rosone
    pannello(c, ellisse(.10, .10, 12, x=.18, z=1.10), yf, .010, "#6F8790", False, Z)
    pannello(c, [(.03, .02), (.33, .02), (.33, .44)] + ellisse(.15, .15, 7, 0, 180, .18, .44) + [(.03, .44)], yf, .020, "ruggine_scura", M=Z)
    Tu(c, [(.18, yf - .025, .04), (.18, yf - .025, .56)], .010, "legno_scuro", 4, False, Z)
    for i in range(3):
        B(c, .18, yf - .08 - .09 * i, .10 - .035 * i, .56 + .12 * i, .10 + .01 * i, .07, "pietra_2", .010, M=Z)
    # campanile
    x = -.72
    B(c, x, y - .05, .12, .54, .54, .24, "pietra_2", .02, M=Z)
    B(c, x, y - .05, .82, .46, .46, 1.40, "muro_2", .02, M=Z)
    B(c, x, y - .05, 1.52, .54, .54, .07, "pietra_2", .014, M=Z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B(c, x + sx * .18, y - .05 + sy * .18, 1.73, .10, .10, .38, "muro", .010, M=Z)
    To(c, [(1.60, .135), (1.625, .14), (1.70, .095), (1.79, .07), (1.83, 0)], "ottone", 9, M=Z @ T((x, y - .05, 0)))
    B(c, x, y - .05, 1.94, .56, .56, .07, "pietra_2", .014, M=Z)
    To(c, [(1.97, .44), (2.02, .40), (2.72, .0)], "ruggine", 4, M=Z @ T((x, y - .05, 0)))
    E(c, x, y - .05, 2.74, .045, .045, .045, "ottone", seg=7, an=5, M=Z)
    B(c, x, y - .30, 1.00, .13, .03, .24, "#6F8790", .006, M=Z)
    # larici ai lati e vasi
    _larice(c, 1.22, .85, .72, 0, 3, True, .40, Z, 4)
    _larice(c, -1.32, .90, .58, 0, 6, True, .40, Z, 4)
    for s in (-1, 1):
        To(c, [(0, .09), (.16, .12)], "legno", 7, M=Z @ T((.18 + s * .46, yf - .12, 0)))
        grumo(c, .18 + s * .46, yf - .12, .22, .12, "erba_2", Z, random.Random(3))
        grumo(c, .18 + s * .46, yf - .16, .30, .05, "fungo", Z, random.Random(4))
    return c.appoggia(0)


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


def ambiente(sc):
    """Il cielo che rischiara le ombre: bianco freddo di nebbia."""
    mondo(sc, "#DCE6EA", 0.62)


def luci(forza=1.0):
    """Sole basso dell'alba da sinistra e riempimento freddo: le stesse per fogli, scena e sprite."""
    luce("principale", 2.5 * forza, "#FFEBD2", direzione=(0.62, 0.80, -0.85), ang=9)
    luce("riempimento", 0.5 * forza, "#CFE2EC", direzione=(-0.8, 0.6, -0.3), ang=35)


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, visti come nel gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    ambiente(sc)
    L = 12.3
    bg = Costruttore()
    pannello(bg, ret(-20, 35, -20, 35), 11, .1, luminoso_colore("#BCC7C2"), False)
    oggetto(bg.mesh("vetrina"))

    def riga(z, pezzi, x0=.20, x1=L - .20, indietro=0):
        """Mette in fila i pezzi (Costruttore o pila di Costruttori, scala, inclinazione, giro) con gli spazi uguali; z è la base della riga.
        indietro: le righe alte stanno più in là, così non fanno ombra su quelle di sotto."""
        conti = []
        for pila, k, inc, R in pezzi:
            pila = [pronto(q) for q in (pila if isinstance(pila, list) else [pila])]
            voci = []
            for q in pila:
                M = Sc(k, k, k) @ Rx(inc) @ R
                P = [M @ Vector(p) for p in q.v]
                voci.append((q, M, min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P)))
            conti.append((voci, max(v[3] - v[2] for v in voci)))
        vuoto = (x1 - x0 - sum(w for _, w in conti)) / max(1, len(conti) - 1)
        print("riga", z, "spazio", round(vuoto, 3), "alta", round(max(sum(v[5] - v[4] + .08 for v in voci) for voci, _ in conti), 2), "ATTENZIONE: stretta" if vuoto < .03 else "")
        x = x0
        for voci, w in conti:
            zz = z
            for q, M, a, b, g, h in voci:
                oggetto(q.mesh("m"), T((x + w / 2 - (a + b) / 2, indietro, zz - g)) @ M)
                zz += h - g + .08
            x += w + vuoto

    V, S = INCLINA, INCLINA_LATO
    # 1. i cinque tratti in verticale e la piazza
    riga(9.10, [(fondo(n), .385, V, I4) for n in FONDI] + [(arrivo(), .92, 20, I4)], indietro=5.5)
    # 2. gli stessi, di lato per l'orizzontale
    riga(7.70, [(fondo(n, "orizzontale"), .360, S, I4) for n in FONDI], indietro=2.0)
    # 3. la capofila in tutte le pose, e tre lupi che si tradiscono
    riga(5.98, [(pecora("capofila", p), .96, V, Rz(VISTA[p])) for p in POSE]
         + [(pecora("ricciolo", "ferma", lupo=DETTAGLI), .96, V, Rz(28)), (pecora("corna", "passo-b", lupo=DETTAGLI), .96, V, Rz(-28))])
    # 4. le nove teste, due girate di lato, la pelle
    riga(4.64, [(pecora(t, "passo-a" if i % 2 else "passo-b"), .96, V, Rz(28)) for i, t in enumerate(TIPI)] + [(pecora("paglia", "passo-a"), .96, S, Rz(90)), (pelle("vola"), .96, 8, I4)])
    # 5. lupi svelati, dettagli, legni, larici
    riga(2.76, [(lupo("scoperto"), 1.16, 20, Rz(24)), (lupo("fuga"), 1.10, 20, Rz(72)), (pelle("cade"), .96, V, Rz(14)), ([dettaglio_lupo("sorriso", "ferma"), dettaglio_lupo("zampa", "ferma"), dettaglio_lupo("coda", "ferma")], .9, V, Rz(20)),
                (cancello(), .78, V, I4), ([staccionata(), festone(2.2)], .90, 20, I4)] + [(larice(t), .78, 20, I4) for t in TONI])
    # 6. le cose del ciglio e i cartelli
    riga(1.30, [(cosa(n), .98, V - 10, I4) for n in COSE] + [(cartello(s, o), .80, 20, I4) for o in (False, True) for s in SEGNI])
    # 7. i ritratti del Libro e la nebbia
    riga(.16, [(ritratto(m, a), .935, 0, I4) for m in MUSI for a in ACCESSORI] + [([nebbia(1), nebbia(2)], .40, 0, I4)])
    luci()
    camera(sc, (L / 2, -30, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def render_scena():
    """Alla genziana si saltella: lo dice il cartello, l'ha appena fatto la capofila e lo rifà chi la segue. Uno solo, davanti
    alla genziana di mezzo, tira dritto con le zampe per terra: gli è spuntata la coda, e il dito lo ha già acceso.
    Sopra, un lupo scoperto prima scappa in mutande; in fondo, allo spaventapasseri si fa la giravolta."""
    sc = svuota_scena()
    ambiente(sc)
    a = rad(INCLINA)
    verso = Vector((0, -math.cos(a), math.sin(a)))                          # dalla scena alla camera

    def punto(sx, sy, avanti=0.0):
        """Punto a terra che sullo schermo cade in (sx, sy), contati dal centro in basso; avanti = quanto lo si porta verso la camera."""
        return Vector((sx, (sy - 3.2) / math.sin(a), 0)) + verso * avanti

    def metti(c, p, k=1.0, R=I4, alto=0.0, contorno=True, ombra=True, spess=SPESS):
        ob = oggetto((pronto(c, spess / k) if contorno else c).mesh("m"), T(Vector(p) + Vector((0, 0, alto))) @ R @ Sc(k, k, k))
        ob.visible_shadow = ombra
        return ob

    DY = 1.1                                                                # da dove si prende il modulo
    for s in (-1, 0, 1):
        metti(fondo("prato"), (0, DY + s * MODULO, 0))
    xs = lambda sy: centro(punto(0, sy).y - DY)

    def segno(nome, sx, sy, k=1.0, col="#FFFFFF"):
        """Il segno del gesto sospeso sopra chi lo fa: linea tonda rivolta alla camera."""
        c = Costruttore()
        pti = [(x, 0, z) for x, z in punti_segno(nome, k)]
        Tu(c, pti, .030 * k, luminoso_colore(col), 7)
        if nome == "arco":                                                  # con la punta: si salta di là
            x, z = pti[-1][0], pti[-1][2]
            for dx, dz in ((-.115, .035), (.035, .115)):
                Tu(c, [(x, 0, z), (x + dx * k, 0, z + dz * k)], .030 * k, luminoso_colore(col), 7)
        metti(c, punto(sx, sy, 4.0), 1, Rx(-INCLINA), ombra=False)

    # --- il gregge: (posto sullo schermo, grandezza, tipo, posa, giro, quanto è in aria) ---
    fila = [(-.12, .66, 1.24, "capofila", "salto", 20, .42), (.30, 2.08, .98, "occhiali", "passo-b", 20, 0), (-.30, 2.86, .92, "paglia", "salto", 26, .36),
            (.20, 3.66, .94, "ricciolo", "ferma", 24, 0), (-.36, 4.42, .80, "macchia", "guarda", -2, 0), (.16, 4.98, .72, "sorda", "passo-a", 22, 0),
            (-.30, 5.36, .66, "corna", "giro", 172, .05), (.20, 5.92, .58, "nasone", "passo-b", 20, 0)]
    for i, (x, sy, k, tipo, posa, giro, alto) in enumerate(fila):
        x += xs(sy)
        metti(pecora(tipo, posa, lupo=DETTAGLI if i == 3 else ()), punto(x, sy), k, Rz(giro), alto)
        if alto > .1:                                                       # l'ombra rimasta a terra e gli sbuffi dello stacco
            c = Costruttore()
            lastra(c, ellisse(.34, .42, 18), .016, .004, velato("inchiostro", .30, 0))
            for q in (-1, 1):
                for g, r in ((0, .085), (34, .060), (-30, .055)):
                    E(c, q * .46 * math.cos(rad(g)), .46 * math.sin(rad(g)), .05, r, r, r * .8, "lana_3", seg=7, an=5, cont=False)
            metti(c, punto(x, sy), k, contorno=False, ombra=False)
    lx, ly = fila[3][0] + xs(fila[3][1]), fila[3][1]
    segno("arco", -.98 + .10, 2.06, 1.0)
    segno("arco", fila[2][0] + xs(2.86) - .36, 4.12, .78)

    # --- il lupo sotto il dito: cerchio acceso per terra ---
    c = Costruttore()
    An(c, 0, 0, .02, .66, .030, luminoso_colore("#FFE08A"), 36, 6, R0=Rx(90))
    metti(c, punto(lx, ly + .08), 1, contorno=True, ombra=False)

    # --- le cose del ciglio coi loro cartelli ---
    metti(cosa("genziana"), punto(-1.30, .34), 1.15)
    metti(cartello("arco", True), punto(-1.34, .98), .95, Rz(8))
    metti(cosa("genziana"), punto(1.28, 3.16), 1.04)
    metti(cartello("arco", True), punto(1.34, 3.76), .86, Rz(-8))
    metti(cosa("spaventapasseri"), punto(1.06, 5.16), .74)
    metti(cartello("ricciolo"), punto(1.48, 4.92), .62, Rz(-8))
    metti(cosa("fungo"), punto(1.27, .92), .78)

    # --- quello di prima: la pelle vola e lui scappa per i prati in mutande ---
    metti(pelle("vola"), punto(-1.27, 2.94), .68, Rx(-18) @ Ry(-14), .18)
    metti(lupo("fuga"), punto(-1.26, 4.42), .80, Rz(-66), .06)

    # --- larici che si perdono, nebbia ---
    for x, sy, k, t in ((-1.66, 5.30, .62, "vicino"), (-1.14, 5.66, .58, "mezzo"), (1.70, 5.52, .62, "mezzo"), (.78, 5.84, .52, "lontano"), (-.62, 5.98, .50, "lontano"), (1.28, 5.98, .5, "lontano"), (-1.72, 6.05, .5, "lontano")):
        metti(larice(t), punto(x, sy), k, contorno=t == "vicino")
    for i, (sy, k, av) in enumerate(((6.44, 1.15, -2.2), (6.44, .62, 4.0))):  # una cala dietro i larici, l'altra davanti
        metti(nebbia(1), punto(.25 * i, sy, av), 1, Rx(-INCLINA) @ Ry(180) @ Sc(1.25, 1, k), contorno=False, ombra=False)
    metti(nebbia(2), punto(.3, 5.66, 0), 1, Rx(-INCLINA) @ Sc(1.3, 1, .24), contorno=False, ombra=False)   # un banco basso fra le zampe
    luci(.97)
    g = Vector((0, 0, 0))
    camera(sc, g + verso * 40, g, orto=6.40)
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
    """Nome del file .glb -> funzione che dà il modello. Le pecore sono intere; corpi e teste sono anche separati, da combinare."""
    out = {"capofila-" + p: lambda p=p: pecora("capofila", p) for p in POSE}
    out.update({"pecora-" + t: lambda t=t: pecora(t, "passo-a") for t in TIPI})
    out.update({"corpo-" + p: lambda p=p: corpo("ricciolo", p) for p in POSE})
    out.update({"testa-" + t: lambda t=t: testa(t).appoggia() for t in TIPI})
    out.update({"lupo-%s-%s" % (d, p): lambda d=d, p=p: dettaglio_lupo(d, p) for d in DETTAGLI for p in ("passo-a", "passo-b", "ferma")})
    out["lupo-travestito"] = lambda: pecora("occhiali", "ferma", lupo=DETTAGLI)
    out.update({"lupo-" + p: lambda p=p: lupo(p) for p in ("scoperto", "fuga")})
    out.update({"pelle-" + s: lambda s=s: pelle(s) for s in ("vola", "cade")})
    out.update({"ritratto-%s-%s" % (m, a): lambda m=m, a=a: ritratto(m, a) for m in MUSI for a in ACCESSORI})
    out.update({"cosa-" + n: lambda n=n: cosa(n) for n in COSE})
    for s in SEGNI:
        out["cartello-" + s] = lambda s=s: cartello(s)
        out["cartello-%s-ottone" % s] = lambda s=s: cartello(s, True)
    out["cancello"], out["staccionata"], out["festone"], out["arrivo"] = cancello, staccionata, festone, arrivo
    out["nebbia-1"], out["nebbia-2"] = lambda: nebbia(1), lambda: nebbia(2)
    out.update({"larice-" + t: lambda t=t: larice(t) for t in TONI})
    for n in FONDI:
        out["fondo-%s-verticale" % n] = lambda n=n: fondo(n)
        out["fondo-%s-orizzontale" % n] = lambda n=n: fondo(n, "orizzontale")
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
