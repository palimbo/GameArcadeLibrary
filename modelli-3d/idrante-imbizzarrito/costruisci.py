"""
L'Idrante Imbizzarrito - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci (metà risoluzione, 2 thread)
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
La camera del gioco sta davanti alla piazza, 50 gradi sopra l'orizzonte: +X è la destra dello
schermo, +Y va verso le case (lontano), +Z è l'altezza. Tutti guardano verso -Y, col viso un po'
in su perché si legga dall'alto. Origine alla base; tubo, bocca e guantoni hanno l'asse del tubo
lungo Z (la bocca punta in su) e l'origine sull'asse.

Per il passo degli sprite:
    costruisci(nome, stato)   -> Costruttore del modello     MODELLI[nome] -> (funzione, stati)
    BOCCA_INCL, inclina(c, g) -> le 5 inclinazioni della bocca, da specchiare
    giostrina_montata(gradi, con_tetto) -> base e tettuccio insieme, a un certo angolo
    ANCORA_*                  -> dove si appoggia la parrucca (contessa, statua) o il gatto (campanile)
    QUOTE_PRESA               -> altezze delle tacche verde, gialla e rossa sul tratto finale
    manichetta(...)           -> prova della curva fatta ripetendo il segmento, come farà il canvas

Stile: facce piatte, palette «Mezzogiorno di sagra», contorno color carbone sottile (Solidify a
normali invertite). Il contorno BIANCO ce l'ha solo chi non va bagnato; l'azzurro ghiaccio è
riservato all'acqua.
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
PROVA = "--prova" in sys.argv
SOLO = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
USCITA = sys.argv[sys.argv.index("--uscita") + 1] if "--uscita" in sys.argv else QUI

CAMPIONI = 16 if PROVA else 56
rad = math.radians

# Palette «Mezzogiorno di sagra»
COL = {
    "mattone": "#B8623F", "ocra": "#D99A4E", "vermiglio": "#D8402B", "ottone": "#D8A032", "senape": "#E8B53A",
    "bottiglia": "#2F5D46", "vite": "#5C8F4A", "prugna": "#6E3B5E", "pietra": "#C9B79C", "tela": "#EADFC8",
    "cuoio": "#8A4B2A", "carbone": "#2C2326", "ghiaccio": "#BFEFFF", "argento": "#D9D3CC", "secca": "#B58A55",
    "gatto": "#7E7C86",
    # derivati
    "ombra": "#33222C", "bianco": "#FBF6EA", "pelle": "#F0BE94", "pelle_scura": "#A3673F", "naso": "#DE9470",
    "naso_scuro": "#84502F", "guance": "#E88F6E", "bocca": "#5A2230", "ottone_scuro": "#A87420", "ottone_chiaro": "#EDC25C",
    "vermiglio_scuro": "#A92E20", "prugna_chiara": "#8F5479", "prugna_bagnata": "#4E2843", "pietra_scura": "#A3917A",
    "pietra_chiara": "#DDCDB2", "cuoio_scuro": "#66351E", "cuoio_chiaro": "#A8643C", "terra": "#5B3A28", "terra_secca": "#A37C50", "tela_scura": "#CDBE9F",
    "vite_scura": "#44703A", "arancio": "#EC7A2C", "viola": "#8E5AA8", "salsiccia": "#A8442C", "brace": "#F2662B",
    "bruciato": "#3A2A28", "argento_scuro": "#B4ACA8", "gatto_chiaro": "#A9A7B0", "gatto_scuro": "#5C5A66", "carbone_chiaro": "#4A3E44",
    "fumo_chiaro": "#EDE6DC", "fumo_scuro": "#55484C", "ferro": "#6B6468", "paglia": "#E3BE66", "paglia_scura": "#C79A45",
    "ocra_chiara": "#E6B878", "ocra_scura": "#C98247", "tegola": "#A9502F", "tegola_scura": "#8E4128", "vetro": "#5F6E6A",
    "vite_bagnata": "#3F6A38", "tela_bagnata": "#C9BFAE", "rosa": "#EFA9A0", "capelli": "#5B3420", "acqua_scura": "#5FA9C9", "noce": "#6F4226",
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


def mescola(h1, h2, t):
    """Mescola due colori (nomi della palette o esadecimali)."""
    a, b = ([int(COL.get(h, h).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for h in (h1, h2))
    return "#" + "".join("%02X" % round(a[i] + (b[i] - a[i]) * t) for i in range(3))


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


def materiale_contorno_render(colore="ombra"):
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno_" + colore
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
    em.inputs["Color"].default_value = lineare(colore)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m


def materiale_contorno_glb(colore="ombra"):
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("glb_contorno_" + colore, colore, rough=1.0)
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
        lista = mat if isinstance(mat, list) else [mat] * len(facce)      # un materiale, o uno per faccia
        for fa, mm in zip(facce, lista):
            if mm not in self.mats:
                self.mats.append(mm)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mm))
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

    def bordo_bianco(self, spess, a_terra=True):
        """Contorno bianco solo sulla sagoma, per chi non va bagnato: è lo stesso guscio di contorna(), ma
        spinto lontano dalla camera (50 gradi) senza scendere sotto terra, così il corpo copre le righe interne.
        Vale per la camera del gioco, quindi nei .glb non c'è. a_terra=False per la parrucca, che sta in alto."""
        n, m = len(self.v), len(self.f)
        self.contorna(spess, "bianco")
        cy, cz = math.cos(rad(50)), math.sin(rad(50))
        for i in range(n, len(self.v)):
            x, y, z = self.v[i]
            d = min(0.45, (z - 0.008) / cz) if a_terra else 0.45
            self.v[i] = (x, y + cy * d, z - cz * d)
        return self

    def contorna(self, spess, colore="ombra"):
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
        mod.use_even_offset = colore != "bianco"      # niente punte sugli spigoli del contorno largo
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
        f, mi_ = self.f, self.m
        if per_glb and any(m.name == "contorno_bianco" for m in self.mats):     # il bianco è solo per la camera del gioco
            k = [m.name for m in self.mats].index("contorno_bianco")
            f, mi_ = zip(*[(a, b) for a, b in zip(f, mi_) if b != k])
        usati = sorted({i for fa in f for i in fa})
        dove = {i: n for n, i in enumerate(usati)}
        me.from_pydata([self.v[i] for i in usati], [], [[dove[i] for i in fa] for fa in f])
        for m in self.mats:
            if per_glb and m.name.startswith("contorno_"):
                m = materiale_contorno_glb(m.name.split("_", 1)[1])
            me.materials.append(m)
        for p, mi in zip(me.polygons, mi_):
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
    """Tubo chiuso lungo una polilinea (trasporto parallelo del riferimento). piatto < 1 schiaccia la sezione."""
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


def asta(a, b, r, lati=6):
    """Cilindretto da a a b (per barre, braccia, pali)."""
    return tubo([a, b], r, lati)


def anello(z0, r0, z1, r1, seg=8, sopra=False, sotto=False):
    """Tronco di cono aperto (fascia), con i tappi a richiesta."""
    v = [(r0 * math.cos(2 * math.pi * (k + .5) / seg), r0 * math.sin(2 * math.pi * (k + .5) / seg), z0) for k in range(seg)]
    v += [(r1 * math.cos(2 * math.pi * (k + .5) / seg), r1 * math.sin(2 * math.pi * (k + .5) / seg), z1) for k in range(seg)]
    f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
    if sotto:
        f.append(list(reversed(range(seg))))
    if sopra:
        f.append(list(range(seg, 2 * seg)))
    return v, f


# ---------------------------------------------------------------------------
# Aiuti propri di questo gioco
# ---------------------------------------------------------------------------
SPESS = 0.014          # spessore del contorno scuro
SPESS_BIANCO = 0.048   # contorno bianco di chi non va bagnato


def mat(nome, rough=0.7, metal=0.0):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=rough, metal=metal)


def met(c, forma, col, M=None, b=True):
    """Aggiunge una forma (vertici, facce) col colore della palette; b = ha il contorno."""
    c.aggiungi(*forma, [mat(q) for q in col] if isinstance(col, list) else mat(col), M=M, contorno=b)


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


def spicchi(profilo, seg, colori):
    """Solido di rotazione a spicchi verticali di colori alternati: (vertici, facce) e lista dei colori."""
    v, f = tornio(profilo, seg)
    lista = []
    for fa in f:
        if len(fa) == seg:
            lista.append(colori[0])
            continue
        x, y = sum(v[i][0] for i in fa), sum(v[i][1] for i in fa)
        k = int(round((math.atan2(y, x) / (2 * math.pi) * seg) % seg))
        lista.append(colori[k % len(colori)])
    return (v, f), lista


def raggio(profilo, z):
    """Raggio di un profilo di tornio alla quota z."""
    for (z0, r0), (z1, r1) in zip(profilo[:-1], profilo[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return profilo[-1][1]


def archetto(c, M, pti, r, col, lati=4, b=False):
    met(c, tubo([M @ Vector(p) for p in pti], r, lati), col, b=b)


def goccia(r=0.04):
    return tornio([(-r, 0), (-r * 0.55, r * 0.8), (0.1 * r, r * 0.9), (r * 1.1, r * 0.4), (r * 2.1, 0)], 6)


# ---------------------------------------------------------------------------
# VISI E BIRILLI: tutte le persone nascono da qui
# ---------------------------------------------------------------------------
def testa(c, M, r=0.24, pelle="pelle", ciglia=0, bocca=0.0, occhi=1.0, sguardo=(0, 0), col_ciglia="capelli",
          guance=True, naso=0.24, storta=0.0, semplice=False):
    """Testa tonda che guarda verso -Y. ciglia > 0: arrabbiato, < 0: preoccupato.
    bocca = 0: sorriso, > 0: aperta, < 0: all'ingiù. occhi < 0,3: chiusi. Restituisce la matrice del viso."""
    Mt = M @ Ry(storta) @ Rx(-24)
    met(c, sfera(*((9, 6) if semplice else (12, 8)), r), pelle, Mt)
    for s in (-1, 1):
        met(c, ico(1, r * 0.22), pelle, Mt @ T((s * r * 0.99, 0.02, -0.02)) @ Sc(0.6, 0.9, 1.1), not semplice)
        Mo = Mt @ T((s * r * 0.38, -r * 0.86, r * 0.12))
        if occhi < 0.3:
            archetto(c, Mo, [(-r * .22, -r * .07, 0), (0, -r * .14, r * .10), (r * .22, -r * .07, 0)], r * 0.06, "carbone")
        else:
            met(c, sfera(*((6, 4) if semplice else (8, 6)), r * 0.27), "bianco", Mo @ Sc(1, 0.6, 1.2 * occhi), False)
            met(c, sfera(6, 4, r * 0.15), "carbone", Mo @ T(((-s * 0.015 + sguardo[0]) * r, -r * 0.13, sguardo[1] * r)) @ Sc(1, 0.5, 1.15), False)
        met(c, scatola(r * 0.46, r * 0.14, r * 0.13), col_ciglia,
            Mt @ T((s * r * 0.40, -r * 0.90, r * (0.52 if occhi > 0.3 else 0.44))) @ Ry(-s * ciglia), False)
        if guance:
            met(c, ico(1, r * 0.17), "guance", Mt @ T((s * r * 0.66, -r * 0.72, -r * 0.24)) @ Sc(1, 0.4, 0.8), False)
    met(c, ico(1, r * naso), "naso" if pelle == "pelle" else "naso_scuro", Mt @ T((0, -r * 1.02, -r * 0.10)))
    if bocca > 0:
        met(c, sfera(8, 4, r * 0.26), "bocca", Mt @ T((0, -r * 0.83, -r * 0.48)) @ Sc(1.1, 0.5, 0.3 + 0.75 * bocca), False)
    else:
        k = -0.12 if bocca == 0 else 0.12
        archetto(c, Mt, [(-r * .30, -r * .86, -r * .46), (-r * .14, -r * .88, -r * (.46 - k)), (r * .14, -r * .88, -r * (.46 - k)), (r * .30, -r * .86, -r * .46)], r * 0.055, "bocca")
    return Mt


def braccio(c, M, spalla, mano, r, manica, pelle="pelle", fuori=0.06, giu=0.03, lati=6):
    """Braccio a due segmenti con la mano tonda; fuori/giu spostano il gomito."""
    a, b = Vector(spalla), Vector(mano)
    s = 1 if a.x >= 0 else -1
    g = (a + b) / 2 + Vector((s * fuori, 0, -giu))
    met(c, tubo([M @ a, M @ g, M @ b], [r * 1.1, r, r * 0.9], lati), manica)
    met(c, sfera(lati + 2 if lati > 5 else 6, lati - 1, r * 1.22), pelle, M @ T(b + (b - g).normalized() * r * 0.5))


def piedi(c, M, x=0.10, passo=0.0, col="carbone", apre=12, l=0.10):
    """Due scarpe tonde; passo > 0 manda avanti la destra e indietro la sinistra (lungo la marcia, +X)."""
    for s in (-1, 1):
        met(c, sfera(8, 5, 1), col, M @ T((s * x + s * passo * 0.6, -0.07 - s * passo * 0.25, 0.045)) @ Rz(s * apre) @ Sc(0.07, l, 0.048))


def gocciola(c, pti, r=0.028):
    """Gocce ghiaccio che cadono dai vestiti inzuppati."""
    for i, p in enumerate(pti):
        met(c, goccia(r * (1 + 0.25 * (i % 2))), "ghiaccio", T(p), False)


def pozza(c, rx, ry, seme=1, cx=0.0):
    """Pozzanghera piatta sotto chi è zuppo."""
    rnd = random.Random(seme)
    poli = [(rx * math.cos(a) * k, ry * math.sin(a) * k) for a, k in ((2 * math.pi * i / 11, rnd.uniform(0.86, 1.1)) for i in range(11))]
    v, f = [(cx + x, y, 0.006) for x, y in poli], [list(range(11))]
    met(c, (v, f), "ghiaccio", None, False)


# --- contessa -------------------------------------------------------------------------------------
ANCORA_PARRUCCA = {"cammina": (0.02, 0.05, 1.03), "zuppa": (0.0, 0.05, 1.01)}    # dove poggia la parrucca (testa della contessa)


def contessa(stato="cammina"):
    """Abito prugna a campana e testa quasi pelata: la parrucca è un modello a parte."""
    c = Costruttore()
    zup = stato == "zuppa"
    if zup:
        prof = [(0.03, .25), (0.07, .27), (0.20, .19), (0.34, .165), (0.44, .125), (0.55, .155), (0.62, .13), (0.67, .06)]
        M, col, orlo = Matrix.Identity(4), "prugna_bagnata", "prugna"
        pozza(c, 0.42, 0.30, 3)
    else:
        prof = [(0.03, .36), (0.09, .37), (0.24, .30), (0.36, .20), (0.44, .145), (0.55, .175), (0.62, .14), (0.67, .06)]
        M, col, orlo = Ry(3), "prugna", "prugna_chiara"
    v, f = tornio(prof, 14)
    met(c, (v, f), [orlo if 0 < i <= 14 else col for i in range(len(f))], M)
    piedi(c, M, 0.10, 0.06 if not zup else 0, "carbone", l=0.10)
    r = 0.225
    Mt = testa(c, M @ T((0, 0, 0.84)), r, ciglia=20 if zup else -8, bocca=0.9 if zup else 0, occhi=1.05 if zup else 0.62, col_ciglia="carbone_chiaro", naso=0.20)
    # cuffietta sotto la parrucca e tre peli ribelli
    met(c, tornio([(r * 0.40, r * 0.95), (r * 0.66, r * 0.80), (r * 0.95, r * 0.42), (r * 1.06, 0)], 12), "tela" if not zup else "tela_bagnata", Mt @ Rx(-10))
    met(c, anello(r * 0.34, r * 0.99, r * 0.44, r * 0.98, 12, True, True), "vermiglio", Mt @ Rx(-10), False)
    for s in (-1, 0, 1):
        archetto(c, Mt, [(s * .03, .02, r * 1.0), (s * .06, .02, r * 1.25), (s * .13, 0, r * (1.35 if not zup else 1.1))], 0.009, "carbone_chiaro")
    # rossetto, orecchini, collana di perle
    for s in (-1, 1):
        met(c, ico(1, 0.032), "ottone", Mt @ T((s * r * 1.02, -0.01, -r * 0.42)))
    for k in range(9):
        a = rad(-90 + (k - 4) * 26)
        met(c, ico(1, 0.026), "bianco", M @ T((0.125 * math.cos(a), 0.125 * math.sin(a), 0.645 - 0.03 * math.cos(rad((k - 4) * 26)))), False)
    if zup:
        braccio(c, M, (-.14, 0, .57), (-.36, -.06, .46), .042, col)
        braccio(c, M, (.14, 0, .57), (.36, -.06, .46), .042, col)
        gocciola(c, [(-.38, -.08, .30), (.38, -.08, .33), (.22, -.16, .13), (-.21, -.17, .10), (.24, -.12, .66), (-.25, -.12, .70)])
    else:
        # ventaglio vermiglio in una mano, l'altra sul fianco
        braccio(c, M, (-.15, 0, .57), (-.19, -.10, .38), .045, col, fuori=.10)
        braccio(c, M, (.15, 0, .57), (.30, -.16, .60), .045, col, fuori=.04, giu=.08)
        n = 7
        vv = [(0, 0, 0)] + [(0.20 * math.sin(rad(-65 + 130 * i / n)), 0.012 * (-1) ** i, 0.20 * math.cos(rad(-65 + 130 * i / n))) for i in range(n + 1)]
        v2 = vv + [(x, y + 0.018, z) for x, y, z in vv]
        k = len(vv)
        ff = [[0, i, i + 1] for i in range(1, n + 1)] + [[k, k + i + 1, k + i] for i in range(1, n + 1)]
        ff += [[i, i + k, i + 1 + k, i + 1] for i in range(1, n + 1)] + [[0, k, k + 1, 1], [0, n + 1, k + n + 1, k]]
        met(c, (v2, [fa[::-1] for fa in ff]), "vermiglio", M @ T((.34, -.21, .63)) @ Ry(18) @ Rx(-18))
    c.contorna(0.011)
    c.bordo_bianco(SPESS_BIANCO)
    return c


def parrucca(bordo=True):
    """Torre di boccoli argento con fiocco vermiglio e un uccellino d'ottone in cima. Origine: dove tocca la testa.
    bordo=False quando è già volata via (sulla statua): non c'è più niente da proteggere."""
    c = Costruttore()
    ar, sc = "argento", "argento_scuro"
    met(c, tornio([(-0.07, .215), (0.0, .25), (0.07, .235), (0.13, .19)], 12), ar)
    met(c, tornio([(0.10, .17), (0.17, .215), (0.25, .205), (0.31, .15)], 12), ar)
    met(c, tornio([(0.29, .13), (0.36, .175), (0.43, .16), (0.49, .10), (0.52, 0)], 12), ar)
    # boccoli a rotolo sui lati, con l'occhiello più scuro
    for s in (-1, 1):
        for z, x, r in ((-0.05, .225, .075), (0.09, .215, .065), (0.22, .19, .058), (0.36, .155, .050)):
            Mr = T((s * x, -.07, z)) @ Rx(90)
            met(c, cilindro(8, r, None, .13), ar, Mr)
            met(c, cilindro(6, r * .45, None, .135), sc, Mr, False)
    # riccio centrale e fiocco
    for i, z in enumerate((0.075, 0.27)):
        archetto(c, Matrix.Identity(4), [(-.15, -.165, z), (-.05, -.205, z + .02), (.05, -.205, z + .02), (.15, -.165, z)], .013, sc)
    Mf = T((0, -.245, 0.165)) @ Rx(-10)
    for s in (-1, 1):
        met(c, tubo([Mf @ Vector((0, 0, 0)), Mf @ Vector((s * .07, 0, .015)), Mf @ Vector((s * .13, 0, .02))], [.018, .05, .055], 6, 0.5), "vermiglio")
    met(c, ico(1, .033), "vermiglio_scuro", Mf @ T((0, -.015, 0)))
    # uccellino
    Mu = T((0.02, 0, .56))
    met(c, sfera(8, 5, .055), "ottone", Mu @ Sc(1.25, .9, .9))
    met(c, ico(1, .038), "ottone", Mu @ T((-.055, -.01, .05)))
    met(c, cilindro(4, .016, 0, .045), "vermiglio", Mu @ T((-.105, -.012, .05)) @ Ry(-90))
    met(c, prisma([(0.04, 0), (.13, .05), (.12, -.01)], .03), "ottone_scuro", Mu)
    c.contorna(0.011)
    if bordo:
        c.bordo_bianco(SPESS_BIANCO, a_terra=False)
    return c


# --- gelataio -------------------------------------------------------------------------------------
def gelataio(stato="cammina"):
    """Gelataio a righe verdi che spinge il carretto verso destra."""
    c = Costruttore()
    zup = stato == "zuppo"
    M = T((-0.40, 0.05, 0)) @ Ry(8 if not zup else 0)
    k = 0.74 if zup else 1.0
    prof = [(0.05, .17 * k), (0.12, .215 * k), (0.28, .225 * k), (0.44, .20 * k), (0.57, .16 * k), (0.64, .06)]
    verde, chiaro = ("vite_bagnata", "tela_bagnata") if zup else ("vite", "bianco")
    forma, cols = spicchi(prof, 16, [verde, chiaro])
    met(c, forma, cols, M)
    if zup:
        pozza(c, 0.36, 0.26, 5, -0.40)
    piedi(c, M, 0.09, 0.0 if zup else 0.10, "cuoio")
    r = 0.225
    Mt = testa(c, M @ T((0, 0, 0.82)), r, pelle="pelle_scura", ciglia=-24 if zup else -6, bocca=0.7 if zup else 0, occhi=1.0, sguardo=(0.05, 0), col_ciglia="carbone", guance=False)
    # baffetti e bustina di carta
    for s in (-1, 1):
        met(c, tubo([Mt @ Vector((0, -r * 1.0, -r * .30)), Mt @ Vector((s * r * .30, -r * 1.0, -r * .34)), Mt @ Vector((s * r * .52, -r * .86, -r * (.22 if not zup else .55)))], [.028, .03, .008], 5), "carbone", b=False)
    met(c, tornio([(r * .30, r * 1.0), (r * .62, r * .86), (r * .86, r * .5), (r * .92, 0)], 12), "carbone", Mt @ T((0, r * .12, 0)) @ Rx(-14))
    Mc = Mt @ T((0, 0, r * .72)) @ (Rx(-26) @ Ry(14) if zup else Ry(6))
    forma, cols = spicchi([(0, r * .80), (0.12 if not zup else 0.05, r * .72), (0.13 if not zup else 0.055, 0)], 12, ["bianco", verde])
    met(c, forma, cols, Mc @ Sc(1, .72, 1))
    Mk = T((0.36, 0, 0))
    if zup:
        braccio(c, M, (-.13, 0, .55), (-.30, -.08, .34), .045, verde)
        braccio(c, M, (.13, 0, .55), (.27, -.10, .36), .045, verde)
        gocciola(c, [(-.72, -.10, .20), (-.12, -.16, .22), (-.55, -.18, .07), (-.62, -.14, .62)])
    else:
        braccio(c, M, (-.14, -.03, .55), (.20, -.17, .42), .048, verde, fuori=0.0, giu=.08)
        braccio(c, M, (.15, 0, .55), (.26, .06, .46), .048, verde, fuori=.02, giu=.05)
    # carretto: cassa tela a fasce, due ruote, manubrio, coperchi e cono gigante
    met(c, blocco(.62, .40, .34, .03), "tela", Mk @ T((0, 0, .40)))
    met(c, blocco(.64, .42, .08, .01), "vite", Mk @ T((0, 0, .28)), True)
    met(c, blocco(.68, .46, .05, .015), "ottone", Mk @ T((0, 0, .59)))
    for x in (-.15, .13):
        met(c, tornio([(0, .10), (.03, .10), (.07, .06), (.085, 0)], 10), "argento", Mk @ T((x, -.04, .613)), True)
        met(c, ico(1, .025), "vermiglio", Mk @ T((x, -.04, .705)), False)
    for x in (-.17, .17):
        met(c, cilindro(12, .17, None, .05), "vermiglio", Mk @ T((x, -.235, .17)) @ Rx(90))
        met(c, cilindro(10, .115, None, .056), "tela", Mk @ T((x, -.235, .17)) @ Rx(90), False)
        met(c, cilindro(6, .04, None, .07), "ottone", Mk @ T((x, -.235, .17)) @ Rx(90), False)
    met(c, tubo([Mk @ Vector(p) for p in ((-.29, -.12, .50), (-.42, -.12, .47), (-.42, .12, .47), (-.29, .12, .50))], .02, 5), "cuoio")
    # insegna a cono gelato sul davanti della cassa
    Mg = Mk @ T((0, -.215, .43)) @ Rx(-6)
    met(c, prisma([(-.055, .0), (0, -.11), (.055, .0)], .03), "secca", Mg, False)
    for x, z, col in ((-.035, .025, "rosa"), (.035, .025, "vite"), (0, .065, "bianco")):
        met(c, ico(1, .045), col, Mg @ T((x, -.005, z)) @ Sc(1, .5, 1), False)
    # cono in piedi in un angolo; da zuppo il gelato è colato
    Mg = Mk @ T((.26, .13, .61))
    met(c, cilindro(8, .02, .075, .20), "secca", Mg @ T((0, 0, .10)))
    if zup:
        met(c, sfera(8, 5, .085), "rosa", Mg @ T((0, 0, .19)) @ Sc(1.2, 1.2, .45))
        met(c, tubo([Mg @ Vector((0, -.09, .20)), Mg @ Vector((.0, -.105, .10)), Mg @ Vector((0, -.09, .02))], [.03, .025, .03], 6), "rosa")
    else:
        met(c, sfera(8, 6, .09), "rosa", Mg @ T((0, 0, .24)))
        met(c, sfera(8, 6, .07), "bianco", Mg @ T((0, 0, .35)))
        met(c, ico(1, .028), "vermiglio", Mg @ T((0, 0, .43)))
    c.contorna(0.011)
    c.bordo_bianco(SPESS_BIANCO)
    return c


# --- sposi ----------------------------------------------------------------------------------------
def sposi(stato="in_posa"):
    """Un blocco solo: lui in carbone col cilindro, lei in bianco col velo e il mazzo."""
    c = Costruttore()
    zup = stato == "zuppi"
    k = 0.76 if zup else 1.0
    if zup:
        pozza(c, 0.58, 0.32, 8)
    # lui
    M = T((-0.24, 0.03, 0)) @ Ry(4 if not zup else -5)
    prof = [(0.05, .14 * k), (0.14, .185 * k), (0.30, .19 * k), (0.46, .20 * k), (0.60, .16 * k), (0.68, .06)]
    met(c, tornio(prof, 12), "carbone" if zup else "carbone_chiaro", M)
    v, f = tornio([(z, q + .006) for z, q in prof[2:5]], 12)
    met(c, (v, [fa for fa in f if len(fa) == 4 and sum(v[i][1] for i in fa) / 4 < -.17 * k * .9]), "bianco", M, False)
    met(c, prisma([(-.07, .035), (0, .008), (.07, .035), (.07, -.035), (0, -.008), (-.07, -.035)], .03), "vermiglio", M @ T((0, -.165 * k, .60)) @ Rx(-14), False)
    piedi(c, M, .08)
    r = .215
    Mt = testa(c, M @ T((0, 0, .86)), r, ciglia=-22 if zup else -4, bocca=.8 if zup else 0, sguardo=(.05, 0))
    met(c, tornio([(r * .28, r * 1.02), (r * .62, r * .88), (r * .92, r * .4), (r * .98, 0)], 12), "capelli", Mt @ T((0, r * .14, 0)) @ Rx(-10))
    if not zup:
        Mh = Mt @ T((-.02, .03, r * .80)) @ Ry(-8)
        met(c, tornio([(0, .20), (.018, .20), (.019, .125), (.17, .135), (.171, 0)], 12), "carbone", Mh)
        met(c, anello(.022, .131, .055, .133, 12), "prugna_chiara", Mh, False)
    # lei
    N = T((0.24, -0.02, 0)) @ Ry(-4 if not zup else 5)
    bia = "tela_bagnata" if zup else "bianco"
    if zup:
        prof = [(0.03, .22), (0.08, .24), (0.20, .17), (0.40, .12), (0.52, .145), (0.62, .06)]
    else:
        prof = [(0.03, .32), (0.09, .33), (0.22, .27), (0.40, .13), (0.52, .155), (0.62, .06)]
    v, f = tornio(prof, 14)
    met(c, (v, f), [("tela" if 0 < i <= 14 else bia) for i in range(len(f))], N)
    met(c, anello(.385, .137 if not zup else .13, .42, .14 if not zup else .134, 14), "rosa", N, False)
    Mt = testa(c, N @ T((0, 0, .80)), .21, pelle="pelle_scura", ciglia=-20 if zup else -8, bocca=.9 if zup else 0, sguardo=(-.05, 0), col_ciglia="carbone", guance=False)
    r = .21
    met(c, tornio([(r * .25, r * 1.04), (r * .60, r * .92), (r * .95, r * .45), (r * 1.02, 0)], 12), "carbone", Mt @ T((0, r * .15, 0)) @ Rx(-12))
    for s in (-1, 1):
        met(c, tubo([Mt @ Vector((s * r * .9, .02, r * .30)), Mt @ Vector((s * r * 1.02, .03, -r * .25)), Mt @ Vector((s * r * .85, .04, -r * .80))], [.05, .055, .03], 6), "carbone")
    # velo: mantello dietro la testa, floscio da zuppa
    a, b_ = (.20, .36) if not zup else (.17, .20)
    vv, ff = [], []
    livelli = [(.97, .10, .02), (.90, a, .10), (.62, a + .03, .15), (.30, b_, .22 if not zup else .17)]
    for z, l, y in livelli:
        for i in range(5):
            t = -1 + i / 2
            vv.append((t * l, y * (1 - .55 * t * t) + .06, z))
    n = len(vv)
    vv += [(x, y + .02, z) for x, y, z in vv]
    for j in range(3):
        for i in range(4):
            q = j * 5 + i
            ff += [[q, q + 5, q + 6, q + 1], [n + q, n + q + 1, n + q + 6, n + q + 5]]
    met(c, (vv, ff), "tela" if zup else "bianco", N, False)
    for i in range(5):
        met(c, ico(1, .034), ["arancio", "rosa", "senape"][i % 3], Mt @ T(((i - 2) * .07, -.07 + .02 * abs(i - 2), r * (1.0 - .09 * abs(i - 2)))))
    # braccia: a braccetto, mazzo davanti; da zuppi allargate
    if zup:
        braccio(c, M, (-.13, 0, .57), (-.30, -.10, .40), .043, "carbone")
        braccio(c, M, (.13, 0, .57), (.20, -.14, .36), .043, "carbone")
        braccio(c, N, (.12, 0, .52), (.30, -.10, .36), .036, "pelle_scura", "pelle_scura")
        gocciola(c, [(-.56, -.12, .22), (.56, -.12, .20), (-.12, -.20, .12), (.32, -.24, .07), (-.46, -.12, .66), (.50, -.12, .60)])
        Mz = N @ T((.33, -.13, .27)) @ Rx(150)
    else:
        braccio(c, M, (-.15, 0, .57), (-.18, -.13, .38), .046, "carbone_chiaro", fuori=.09)
        braccio(c, M, (.15, 0, .57), (.27, -.12, .47), .046, "carbone_chiaro", fuori=.0)
        braccio(c, N, (.13, 0, .52), (.10, -.20, .42), .036, "pelle_scura", "pelle_scura", fuori=.09)
        Mz = N @ T((.05, -.24, .44)) @ Rx(22)
    met(c, cilindro(6, .02, .05, .12), "vite", Mz @ T((0, 0, -.05)))
    for i in range(7):
        a = 2 * math.pi * i / 6
        q = (0, 0, .06) if i == 6 else (.06 * math.cos(a), .06 * math.sin(a), .03)
        met(c, ico(1, .042), ["arancio", "viola", "rosa"][i % 3], Mz @ T(q), i % 2 == 0)
    c.contorna(0.011)
    c.bordo_bianco(SPESS_BIANCO)
    return c


# --- parroco --------------------------------------------------------------------------------------
def parroco(stato="agitato"):
    """Tondo, in tonaca carbone col cappello a tesa larga. È il padrone della griglia: si può bagnare."""
    c = Costruttore()
    ag = stato == "agitato"
    M = Ry(-6) if ag else Matrix.Identity(4)
    prof = [(0.03, .27), (0.10, .30), (0.26, .315), (0.42, .285), (0.55, .20), (0.62, .08)]
    met(c, tornio(prof, 14), "carbone_chiaro", M)
    piedi(c, M, .12, .05 if ag else 0, "cuoio")
    for z in (.14, .24, .34, .44, .53):
        met(c, ico(1, .022), "vermiglio", M @ T((0, -raggio(prof, z) - .004, z)), False)
    met(c, anello(.40, raggio(prof, .40) + .008, .455, raggio(prof, .455) + .010, 14), "vermiglio", M, False)
    met(c, anello(.565, .185, .625, .15, 12, True, True), "bianco", M, False)
    r = .24
    Mt = testa(c, M @ T((0, 0, .82)), r, ciglia=-26 if ag else -4, bocca=1.0 if ag else 0, occhi=1.1 if ag else .1, col_ciglia="argento_scuro", naso=.27)
    for s in (-1, 1):
        met(c, ico(1, r * .30), "argento", Mt @ T((s * r * .88, r * .20, r * .16)))
    Mh = Mt @ T((0, .035, r * .66)) @ Rx(-8) @ (Ry(14) if ag else Ry(0))
    met(c, tornio([(0, .10), (.004, .31), (.03, .32), (.034, .155), (.10, .15), (.13, .09), (.135, 0)], 14), "carbone", Mh)
    met(c, anello(.036, .160, .062, .158, 14), "vermiglio", Mh, False)
    if ag:
        braccio(c, M, (-.22, 0, .52), (-.38, -.10, .82), .055, "carbone_chiaro", fuori=.10, giu=.06)
        braccio(c, M, (.22, 0, .52), (.38, -.10, .82), .055, "carbone_chiaro", fuori=.10, giu=.06)
        # forchettone con la salsiccia bruciata
        Mf = M @ T((.41, -.14, .86)) @ Ry(16)
        met(c, asta((0, 0, -.12), (0, 0, .20), .014, 5), "ferro", Mf)
        met(c, tubo([Mf @ Vector(p) for p in ((-.10, 0, .24), (-.03, 0, .215), (.05, 0, .225), (.11, 0, .27))], [.03, .042, .042, .03], 6), "bruciato")
    else:
        braccio(c, M, (-.22, 0, .52), (-.12, -.31, .36), .055, "carbone_chiaro", fuori=.14)
        braccio(c, M, (.22, 0, .52), (.31, -.22, .74), .055, "carbone_chiaro", fuori=.08, giu=.08)
        for x in (-.018, .022):
            met(c, asta((.315 + x, -.235, .78), (.32 + x, -.245, .90), .019, 5), "pelle", M)
    c.contorna(SPESS)
    return c


# --- sindaco --------------------------------------------------------------------------------------
def fascia(c, M, prof, larga=.045):
    """Fascia tricolore di traverso: tre strisce che girano attorno al corpo dalla spalla al fianco."""
    for j, col in enumerate(("vite", "bianco", "vermiglio")):
        dentro, fuori = [], []
        for i in range(17):
            a = 2 * math.pi * i / 16
            for q, lst in ((0, dentro), (1, fuori)):
                z = .385 - .155 * math.cos(a) + (1 - j - q + .5) * larga
                ra = raggio(prof, z) + .012
                lst.append((ra * math.cos(a), ra * math.sin(a), z))
        n = 17
        met(c, (dentro + fuori, [[i + n, i + 1 + n, i + 1, i] for i in range(16)]), col, M, False)


def sindaco(stato="applaude"):
    """Giacca verde bottiglia, fascia tricolore, baffoni. Applaude, o chiude l'acqua alla ruota."""
    c = Costruttore()
    ch = stato == "chiude"
    M = Ry(5) if ch else Matrix.Identity(4)
    prof = [(0.05, .16), (0.12, .215), (0.28, .245), (0.44, .23), (0.58, .17), (0.65, .07)]
    v, f = tornio(prof, 14)
    met(c, (v, f), ["cuoio" if i <= 14 else "bottiglia" for i in range(len(f))], M)
    piedi(c, M, .10, 0, "carbone")
    fascia(c, M, prof)
    met(c, prisma([(-.055, .06), (.055, .06), (0, -.07)], .03), "bianco", M @ T((0, -.185, .575)) @ Rx(-24), False)
    r = .24
    Mt = testa(c, M @ T((0, 0, .84)), r, ciglia=24 if ch else -8, bocca=-1 if ch else .5, occhi=.8 if ch else 1, sguardo=(.10, -.05) if ch else (0, 0), col_ciglia="argento")
    for s in (-1, 1):
        met(c, tubo([Mt @ Vector((0, -r * 1.0, -r * .24)), Mt @ Vector((s * r * .32, -r * 1.02, -r * .32)), Mt @ Vector((s * r * .72, -r * .84, -r * .16))], [.03, .042, .010], 6), "argento", b=False)
        met(c, ico(1, r * .32), "argento", Mt @ T((s * r * .88, r * .14, r * .10)))
    # bombetta
    Mh = Mt @ T((0, .03, r * .62)) @ Rx(-6)
    met(c, tornio([(0, .10), (.004, .245), (.03, .255), (.034, .185), (.10, .175), (.155, .11), (.175, 0)], 14), "bottiglia", Mh)
    met(c, anello(.036, .190, .066, .186, 14), "ottone", Mh, False)
    if ch:
        # colonnina con la ruota vermiglia
        met(c, tornio([(0, .10), (.05, .10), (.06, .055), (.34, .055), (.35, .08), (.40, .08), (.41, 0)], 8), "ottone", T((.40, -.16, 0)))
        Mr = T((.40, -.20, .46)) @ Rx(28)
        a = [2 * math.pi * k / 12 for k in range(13)]
        met(c, tubo([Mr @ Vector((.15 * math.cos(q), .15 * math.sin(q), 0)) for q in a], .024, 6), "vermiglio")
        for q in (20, 80, 140):
            met(c, asta((-.14, 0, 0), (.14, 0, 0), .014, 4), "vermiglio_scuro", Mr @ Rz(q), False)
        met(c, asta((0, 0, -.08), (0, 0, .02), .03, 6), "ottone_scuro", Mr)
        braccio(c, M, (-.17, -.02, .55), (.21, -.30, .47), .052, "bottiglia", fuori=0, giu=.05)
        braccio(c, M, (.19, 0, .55), (.42, -.06, .53), .052, "bottiglia", fuori=.04, giu=0)
    else:
        braccio(c, M, (-.18, 0, .55), (-.055, -.33, .56), .052, "bottiglia", fuori=.13, giu=.06)
        braccio(c, M, (.18, 0, .55), (.055, -.33, .58), .052, "bottiglia", fuori=.13, giu=.06)
        for s, z in ((-1, .76), (1, .74), (0, .80)):       # trattini del battito
            met(c, scatola(.016, .012, .07), "senape", T((s * .11, -.38, z - .02 * abs(s))) @ Ry(s * 38), False)
    c.contorna(SPESS)
    return c


# --- tavolata dei pompieri ------------------------------------------------------------------------
def tavolata(portata="antipasto"):
    """Tre pompieri col tovagliolo dietro una tavola larga 2; cambia quello che c'è nei piatti."""
    c = Costruttore()
    # tovaglia a quadri tela e vermiglio: piano a scacchi e balza davanti
    met(c, blocco(2.0, .66, .05, .01), "tela", T((0, 0, .47)))
    nx, ny = 10, 3
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2 == 0:
                x, y = -.96 + 1.92 * (i + .5) / nx, -.30 + .60 * (j + .5) / ny
                met(c, scatola(1.92 / nx, .60 / ny, .004), "vermiglio", T((x, y, .498)), False)
        x = -.96 + 1.92 * (i + .5) / nx
        met(c, scatola(1.92 / nx, .016, .20), "vermiglio" if i % 2 else "tela", T((x, -.335, .365)), i % 2 == 0)
    for x in (-.85, .85):
        for y in (-.24, .24):
            met(c, asta((x, y, 0), (x, y, .45), .035, 5), "cuoio")
    for i, x in enumerate((-.64, 0, .64)):
        M = T((x, .50, .20)) @ Rx(6 if i != 1 else 10)
        met(c, tornio([(0, .20), (.12, .225), (.28, .20), (.40, .08)], 8), "senape", M)
        pelle = "pelle_scura" if i == 1 else "pelle"
        r = .215
        fine = portata == "dolce"
        Mt = testa(c, M @ T((0, -.03, .55)), r, pelle=pelle, ciglia=-10, bocca=(.8 if not fine else 0), occhi=.1 if (fine and i != 1) else .9,
                   sguardo=(0, -.10), guance=i != 1, storta=(-6, 0, 7)[i], semplice=True, col_ciglia="carbone")
        if i != 1:
            for s in (-1, 1):
                met(c, tubo([Mt @ Vector((0, -r, -r * .28)), Mt @ Vector((s * r * .4, -r * .98, -r * .36)), Mt @ Vector((s * r * .62, -r * .80, -r * .30))], [.026, .03, .01], 5), "capelli" if i == 0 else "arancio", b=False)
        # elmo vermiglio con cresta e scudetto d'ottone
        Mh = Mt @ T((0, .03, r * .56)) @ Rx(-12)
        met(c, tornio([(0, .10), (.004, .285), (.025, .29), (.04, .225), (.12, .20), (.19, .12), (.215, 0)], 9), "vermiglio", Mh)
        met(c, tubo([Mh @ Vector(p) for p in ((0, -.20, .13), (0, -.12, .215), (0, .02, .245), (0, .16, .17))], .022, 4), "ottone", b=False)
        met(c, prisma([(-.05, .05), (.05, .05), (.045, -.02), (0, -.06), (-.045, -.02)], .03), "ottone", Mh @ T((0, -.225, .075)) @ Rx(-16), False)
        # tovagliolo al collo
        met(c, prisma([(-.12, .10), (.12, .10), (0, -.13)], .03), "bianco", M @ T((0, -.205, .30)) @ Rx(-16))
        for s in (-1, 1):
            braccio(c, M, (s * .17, -.02, .30), (s * .21, -.27, .345), .045, "senape", pelle, fuori=.05, giu=.05, lati=5)
        for s, u in ((-1, "forchetta"), (1, "coltello")):
            if not fine:
                q = M @ Vector((s * .215, -.30, .345))
                met(c, asta(q, q + Vector((s * .02, -.02, .17)), .012, 3), "argento", b=False)
        # piatto con la portata
        P = T((x, -.13, .50))
        met(c, tornio([(0, .10), (.02, .155), (.032, .16), (.022, .10), (.021, 0)], 9), "bianco", P, False)
        if portata == "antipasto":
            for k in range(4):
                a = rad(90 * k + 20 * i)
                met(c, cilindro(6, .045, None, .014), "vermiglio_scuro", P @ T((.06 * math.cos(a), .06 * math.sin(a), .035 + .006 * k)) @ Rx(12), False)
            met(c, ico(1, .028), "vite", P @ T((0, 0, .06)), False)
        elif portata == "primo":
            met(c, tornio([(.01, .11), (.05, .10), (.10, .05), (.115, 0)], 9, torsione=.5), "senape", P, False)
            met(c, tornio([(.075, .075), (.105, .06), (.14, .025), (.145, 0)], 8), "vermiglio", P, False)
            met(c, ico(1, .026), "vite", P @ T((0, -.01, .15)), False)
        elif portata == "secondo":
            for k in (-1, 0, 1):
                met(c, tubo([P @ Vector((-.08, k * .055, .05)), P @ Vector((0, k * .055 - .015, .055)), P @ Vector((.08, k * .055, .05))], [.02, .032, .02], 5), "salsiccia", b=False)
        else:
            met(c, prisma([(-.09, 0), (.09, 0), (.09, .09), (-.09, .09)], .12), "secca", P @ T((0, 0, .025)))
            met(c, scatola(.19, .13, .025), "bianco", P @ T((0, 0, .125)), False)
            met(c, ico(1, .032), "vermiglio", P @ T((0, 0, .16)), False)
    # al centro: pane e fiasco; col dolce, le tazzine del caffè
    if portata == "dolce":
        for x in (-.36, .30, .94):
            met(c, tornio([(0, .035), (.05, .055), (.055, .04), (.04, 0)], 8), "tela", T((x - .02, -.20, .50)))
    else:
        for x in (-.32, .32):
            met(c, tornio([(0, .06), (.02, .075), (.10, .07), (.15, .025), (.24, .022), (.245, 0)], 6), "bottiglia", T((x, .12, .50)))
            met(c, anello(.02, .080, .09, .078, 8), "paglia_scura", T((x, .12, .50)), False)
    c.contorna(0.011)
    return c


# --- gatto ----------------------------------------------------------------------------------------
def gatto(stato="aggrappato"):
    """Gatto grigio: aggrappato al cornicione (visto da dietro, si gira), seduto fiero sul getto, a terra che si scrolla."""
    c = Costruttore()
    g, ch, sc = "gatto", "gatto_chiaro", "gatto_scuro"

    def capo(Mt, occhi, ciglia, bocca):
        met(c, sfera(10, 7, .15), g, Mt @ Sc(1.12, .92, .95))
        for s in (-1, 1):
            met(c, cilindro(4, .065, .004, .12), g, Mt @ T((s * .095, .0, .145)) @ Ry(s * 14) @ Rz(45) @ Sc(1, .7, 1))
            met(c, cilindro(4, .035, .003, .07), "rosa", Mt @ T((s * .092, -.022, .138)) @ Ry(s * 14) @ Rz(45), False)
            met(c, ico(1, .050), ch, Mt @ T((s * .035, -.125, -.045)), False)
            Mo = Mt @ T((s * .066, -.122, .025))
            if occhi < .3:
                archetto(c, Mo, [(-.04, -.012, 0), (0, -.022, .018 if occhi > .05 else -.018), (.04, -.008, 0)], .010, "carbone")
            else:
                met(c, sfera(8, 5, .046), "senape", Mo @ Sc(1, .5, 1.1 * occhi), False)
                met(c, sfera(6, 4, .030), "carbone", Mo @ T((0, -.016, 0)) @ Sc(.8, .5, 1.15), False)
            for k in (-1, 1):
                met(c, asta((s * .07, -.14, -.045), (s * .20, -.12, -.045 + k * .022), .005, 3), "bianco", Mt, False)
        met(c, ico(1, .022), "naso", Mt @ T((0, -.172, -.018)), False)
        if bocca:
            met(c, sfera(6, 4, .036), "bocca", Mt @ T((0, -.145, -.088)) @ Sc(1, .5, 1.1), False)
        for x in (-.05, 0, .05):
            met(c, scatola(.016, .07, .012), sc, Mt @ T((x, -.045, .137)) @ Rx(26), False)

    if stato == "aggrappato":
        # appeso al cornicione: zampe alte, corpo che penzola, coda gonfia per la paura
        met(c, tubo([(0, 0, .16), (0, -.01, .24), (0, -.01, .40), (0, 0, .54)], [.09, .125, .11, .07], 8), g)
        for z, r in ((.27, .118), (.36, .112), (.45, .098)):
            met(c, anello(z - .016, r + .008, z + .016, r + .005, 10), sc, T((0, -.01, 0)), False)
        for s in (-1, 1):
            met(c, tubo([(s * .07, .0, .50), (s * .13, .01, .62), (s * .14, .05, .76)], [.05, .042, .04], 6), g)
            met(c, sfera(6, 5, .05), ch, T((s * .14, .04, .79)) @ Sc(1, .9, .8))
            met(c, tubo([(s * .07, .0, .22), (s * .12, -.03, .13), (s * .09, .0, .04)], [.05, .04, .032], 6), g)
            met(c, sfera(6, 4, .042), ch, T((s * .09, -.01, .03)) @ Sc(1, 1.2, .7))
        met(c, tubo([(0, .03, .17), (.10, .03, .10), (.22, .02, .10), (.31, .01, .20), (.34, .01, .33)], [.035, .06, .075, .07, .03], 7), sc)
        capo(T((0, -.10, .60)) @ Rx(-20), 1.25, 0, True)
    elif stato == "seduto":
        # seduto dritto come su un trono
        met(c, tornio([(0, .14), (.06, .175), (.17, .165), (.30, .12), (.40, .07)], 10), g, T((0, .02, 0)))
        met(c, sfera(8, 6, .085), ch, T((0, -.085, .24)) @ Sc(.9, .55, 1.4), False)
        for s in (-1, 1):
            met(c, tubo([(s * .055, -.07, .26), (s * .06, -.12, .12), (s * .055, -.13, .03)], [.045, .038, .034], 6), g)
            met(c, sfera(6, 4, .045), ch, T((s * .055, -.15, .025)) @ Sc(1, 1.3, .65))
            met(c, sfera(8, 5, .085), g, T((s * .13, -.02, .07)) @ Sc(.8, 1.2, .9))
        met(c, tubo([(.08, .14, .04), (.22, .12, .05), (.30, .02, .10), (.31, -.02, .22), (.27, -.02, .31)], [.035, .038, .038, .035, .018], 6), g)
        capo(T((0, -.05, .50)) @ Rx(-20), .2, 0, False)
    else:
        # a terra sulle quattro zampe, di tre quarti, col pelo dritto e le gocce che volano
        M = Rz(-28)
        spina = [(.26, 0, .24), (.18, 0, .26), (.02, 0, .27), (-.12, 0, .27), (-.20, 0, .29)]
        met(c, tubo([M @ Vector(p) for p in spina], [.06, .12, .135, .12, .07], 8), g)
        for x in (-.13, .19):
            for y in (-.075, .075):
                met(c, tubo([M @ Vector((x, y, .20)), M @ Vector((x * 1.12, y * 1.4, .10)), M @ Vector((x * 1.22, y * 1.6, .03))], [.05, .038, .034], 6), g)
                met(c, sfera(6, 4, .042), ch, M @ T((x * 1.22 - .015, y * 1.6, .025)) @ Sc(1.25, 1, .65))
        rnd = random.Random(4)
        for i in range(16):                 # ciuffi di pelo
            a, x = rad(rnd.uniform(-70, 70)), rnd.uniform(-.14, .22)
            d = Vector((0, math.sin(a), math.cos(a)))
            met(c, tubo([M @ (Vector((x, 0, .27)) + d * .10), M @ (Vector((x + .03, 0, .27)) + d * .19)], [.032, .004], 4), sc if i % 3 == 0 else g)
        met(c, tubo([M @ Vector(p) for p in ((.28, 0, .26), (.36, .02, .34), (.34, -.03, .43), (.42, .03, .50), (.40, -.01, .58))], [.04, .05, .052, .045, .015], 6), sc)
        capo(T(M @ Vector((-.25, -.02, .40))) @ Rz(-22) @ Ry(-22) @ Rx(-16), .02, 0, True)
        for i in range(11):
            a = rad(-20 + 220 * i / 10)
            r = .42 + .07 * (i % 3)
            met(c, goccia(.024 + .006 * (i % 2)), "ghiaccio", T((r * math.cos(a), -.10, .30 + r * .85 * math.sin(a))) @ Ry(90 - math.degrees(a)) @ Rx(180), False)
        pozza(c, .34, .24, 6)
    c.contorna(0.013)
    return c


# ---------------------------------------------------------------------------
# MANICHETTA, BOCCA, GUANTONI, IDRANTE
# ---------------------------------------------------------------------------
R_TUBO = 0.15                      # raggio del tubo (largo 0,3)
L_SEGMENTO = 0.35                  # passo del segmento da ripetere
L_PRESA = 1.6                      # lunghezza del tratto finale con le tacche
L_BOCCA = 0.8
ALTO_GUANTI = 0.82                 # i guantoni occupano il tubo da z = 0 a qui
QUOTE_PRESA = {"verde": (0.0, 0.80), "gialla": (0.80, 1.36), "rossa": (1.36, 1.60)}    # 50%, 35% e 15% della presa
BOCCA_INCL = (0, 22, 45, 67, 90)   # gradi dalla verticale verso destra: gli altri si specchiano
STILI_BOCCA = ("cobra", "papera", "drago", "trombone")


def inclina(c, gradi):
    """Bocca (o altro pezzo) inclinata verso destra attorno all'attacco col tubo."""
    return c.trasforma(Ry(gradi))


def segmento(colore="tela"):
    """Un pezzo di tubo da ripetere lungo la curva: panna con la riga rossa davanti e una costa in rilievo.
    Un po' bombato, così due pezzi piegati fra loro non lasciano buchi. Asse Z, base a z = 0."""
    c = Costruttore()
    l, r = L_SEGMENTO, R_TUBO
    v, f = tornio([(-.02, 0), (-.02, r * .86), (.03, r * .97), (l * .5, r), (l - .03, r * .97), (l + .02, r * .86), (l + .02, 0)], 12)
    met(c, (v, f), colore)
    met(c, anello(l * .5 - .02, r + .010, l * .5 + .02, r + .010, 12, True, True), "tela_scura" if colore == "tela" else colore, None, False)
    # riga rossa: due strisce ai lati della mezzeria, larghe quanto basta a 17 punti
    for a in (-120, -60):
        A = rad(a)
        met(c, scatola(.045, .02, l + .02), "vermiglio" if colore == "tela" else "bianco", T((r * .97 * math.cos(A), r * .97 * math.sin(A), l / 2)) @ Rz(a + 90), False)
    c.contorna(SPESS)
    return c


def tratto_presa():
    """Ultimo tratto, dritto, con le tacche verde, gialla e rossa separate da anelli carbone."""
    c = Costruttore()
    r = R_TUBO
    met(c, tornio([(-.02, 0), (-.02, r * .9), (0, r), (L_PRESA, r), (L_PRESA, 0)], 12), "tela")
    for col, (a, b) in zip(("vite", "senape", "vermiglio"), QUOTE_PRESA.values()):
        met(c, anello(a + .02, r + .012, b - .02, r + .012, 12, True, True), col, None, True)
        n = max(1, round((b - a) / .2))
        for k in range(1, n):
            z = a + (b - a) * k / n
            met(c, anello(z - .008, r + .018, z + .008, r + .018, 12), "bianco", None, False)
    for z in (0.0, .80, 1.36):
        met(c, anello(z - .022, r + .022, z + .022, r + .022, 12, True, True), "carbone", None, False)
    c.contorna(SPESS)
    return c


def bocca(espressione="dispettosa", stile="ottone"):
    """Bocca d'ottone con occhietti e sopracciglia. Asse Z, attacco a z = 0, punta a z = 0,8.
    espressione: dispettosa o domata. stile: ottone, cobra, papera, drago, trombone (solo estetica)."""
    c = Costruttore()
    c1, c2, c3 = {"ottone": ("ottone", "ottone_scuro", "ottone_chiaro"), "cobra": ("vite", "bottiglia", "senape"),
                  "papera": ("senape", "paglia_scura", "arancio"), "drago": ("vermiglio", "vermiglio_scuro", "ottone"),
                  "trombone": ("ottone_chiaro", "ottone_scuro", "ottone")}[stile]
    # ghiera d'attacco, tronco di cono, labbro spesso con il buco scuro
    met(c, tornio([(0, .17), (.02, .205), (.12, .205), (.14, .17)], 12), c2)
    for k in range(6):
        a = rad(60 * k + 30)
        met(c, scatola(.05, .05, .09), c3, T((.20 * math.cos(a), .20 * math.sin(a), .07)) @ Rz(60 * k + 30), False)
    met(c, tornio([(.13, .185), (.20, .200), (.40, .185), (.62, .135), (.64, .10)], 12), c1)
    if stile == "trombone":
        met(c, tornio([(.58, .13), (.64, .17), (.72, .27), (.78, .39), (.80, .40), (.79, .36), (.73, .23), (.66, .12), (.60, 0)], 16), c1)
        met(c, tornio([(.665, .12), (.735, .225), (.70, 0)], 16), "bocca", T((0, 0, .008)), False)
    else:
        met(c, tornio([(.60, .13), (.625, .20), (.68, .225), (.75, .215), (.80, .165), (.79, .12), (.70, .10), (.69, 0)], 12), c2 if stile in ("cobra", "drago") else c3)
        met(c, tornio([(.695, .118), (.785, .128), (.70, 0)], 12), "bocca", T((0, 0, .003)), False)
    # occhi a bottone sporgenti e sopracciglia
    dis = espressione == "dispettosa"
    for s in (-1, 1):
        Mo = T((s * .098, -.165, .40)) @ Rx(-14)
        met(c, sfera(8, 6, .088), "bianco", Mo @ Sc(1, .75, 1.12))
        met(c, sfera(8, 5, .050), "carbone", Mo @ T((-s * .016, -.050, .012 if dis else .034)) @ Sc(1, .6, 1.1), False)
        met(c, ico(1, .015), "bianco", Mo @ T((-s * .016 + .016, -.080, .034 if dis else .056)), False)
        if dis:
            met(c, blocco(.17, .06, .05, .012), "carbone", Mo @ T((-s * .006, -.045, .088)) @ Ry(-s * 24), False)
        else:
            met(c, blocco(.13, .05, .036, .010), "carbone", Mo @ T((s * .010, -.030, .128)) @ Ry(s * 24), False)
            met(c, sfera(8, 5, .092), c2, Mo @ T((0, .004, -.050)) @ Sc(1, .78, .55), False)      # palpebra di sotto: occhioni languidi
    # sorrisetto storto, o boccuccia tonda
    if dis:
        archetto(c, Matrix.Identity(4), [(-.09, -.180, .245), (-.02, -.212, .215), (.06, -.205, .225), (.115, -.170, .275)], .014, "bocca")
    else:
        archetto(c, Matrix.Identity(4), [(-.05, -.200, .225), (0, -.210, .245), (.05, -.200, .225)], .012, "bocca")
    # --- bocche estetiche
    if stile == "cobra":
        # cappuccio largo dietro gli occhi, con le macchie chiare
        cont = [(-.12, .10), (-.30, .24), (-.40, .44), (-.33, .62), (-.12, .70), (.12, .70), (.33, .62), (.40, .44), (.30, .24), (.12, .10)]
        met(c, prisma(cont, .09), c1, T((0, .06, 0)))
        met(c, prisma([(x * .80, .40 + (z - .40) * .80) for x, z in cont], .02), c3, T((0, .008, 0)), False)
        for s in (-1, 1):
            for z in (.32, .44, .56):
                met(c, scatola(.09, .012, .035), c2, T((s * .245, -.006, z)) @ Ry(-s * 14), False)
    elif stile == "papera":
        # becco piatto attorno al labbro, ciuffo e alette
        met(c, prisma([(-.15, 0), (-.27, .13), (-.25, .24), (-.10, .28), (.10, .28), (.25, .24), (.27, .13), (.15, 0)], .10), "arancio", T((0, -.17, .59)) @ Rx(-6))
        for x in (-.06, .06):
            met(c, ico(1, .016), "cuoio", T((x, -.232, .73)), False)
        for s in (-1, 1):
            met(c, tubo([(s * .17, .02, .28), (s * .28, .03, .26), (s * .37, .04, .34)], [.05, .075, .02], 6, .5), c2)
        for k in (-1, 0, 1):
            met(c, tubo([(k * .03, .15, .50), (k * .08, .24, .60), (k * .14, .25, .70)], [.03, .03, .008], 5), c1)
    elif stile == "drago":
        for s in (-1, 1):
            met(c, tubo([(s * .13, .06, .46), (s * .25, .10, .56), (s * .28, .10, .72)], [.05, .04, .006], 6), "tela")
            met(c, tubo([(s * .16, .02, .28), (s * .30, .05, .30), (s * .38, .06, .40)], [.035, .055, .006], 5, .4), c3)
            met(c, ico(1, .045), c1, T((s * .09, -.215, .72)))
            met(c, ico(1, .020), "bocca", T((s * .09, -.255, .73)), False)
        for z, k in ((.22, .8), (.36, 1.0), (.50, .8)):
            met(c, prisma([(0, -.07 * k), (.16 * k, .03), (0, .07 * k)], .04), c3, T((0, .16, z)) @ Rz(90))
    elif stile == "trombone":
        # la coulisse ai lati
        for s in (-1, 1):
            met(c, tubo([(s * .17, .06, .20), (s * .29, .06, .22), (s * .31, .06, .30), (s * .31, .06, .52), (s * .27, .06, .60), (s * .14, .05, .58)], .028, 6), "ottone")
        met(c, anello(.60, .150, .645, .185, 12, True, True), "vermiglio", None, False)
    c.contorna(SPESS)
    return c


def guantoni(posa="stretti"):
    """Coppia di guantoni da pompiere chiusi sul tubo (asse Z, che passa per l'origine).
    stretti: pugni pieni, uno sopra l'altro. scivolano: dita aperte e goccioline di fatica."""
    c = Costruttore()
    st = posa == "stretti"
    for s, z in ((-1, .19), (1, .62)):        # sinistro sotto, destro sopra
        M = T((0, 0, z)) @ Ry(s * (5 if st else 12))
        # palmo di lato, quattro dita ben staccate che girano davanti al tubo, pollice in su
        met(c, sfera(10, 7, 1), "cuoio", M @ T((s * .21, .02, -.01)) @ Sc(.125, .18, .185))
        for k in range(4):
            zz = -.129 + .086 * k
            giro = (152 if st else 118) - 7 * abs(k - 1.5)
            pti = []
            for i in range(6):
                a = rad(-6 - giro * i / 5)
                q = R_TUBO + (.050 if st else .056 + .030 * i / 5)
                pti.append(M @ Vector((s * q * math.cos(a), q * math.sin(a), zz + (0 if st else (k - 1.5) * .030 * i / 5))))
            met(c, tubo(pti, [.044, .047, .047, .046, .045, .040], 7), "cuoio_chiaro")
            met(c, sfera(7, 5, .043), "cuoio_chiaro", T(pti[-1]))
        met(c, tubo([M @ Vector((s * .22, -.10, .10)), M @ Vector((s * .19, -.19, .20)), M @ Vector((s * (.10 if st else .16), -.21, .25 if st else .31))], [.055, .055, .042], 7), "cuoio")
        # polsino giallo svasato, che scende verso chi gioca
        d = Vector((s * .80, -.18, -.62)).normalized()
        Mp = M @ T((s * .27, -.0, -.08)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        met(c, tornio([(-.02, .095), (.08, .105), (.09, .135), (.30, .185), (.31, .15), (.22, 0)], 10), "senape", Mp)
        met(c, anello(.15, .158, .205, .172, 10), "bianco", Mp, False)
        met(c, tornio([(.295, .15), (.296, 0)], 10), "cuoio_scuro", Mp, False)
    if not st:
        for x, z, a in ((-.36, .52, 35), (-.30, .66, 20), (.40, .80, -35), (.28, .90, -18)):
            met(c, scatola(.018, .018, .10), "bianco", T((x, -.18, z)) @ Ry(-a), False)
    c.contorna(SPESS)
    return c


def idrante(stato="normale"):
    """Idrante tozzo alto 1,2. Gonfio: pancia larga, cupola sollevata, bocchettoni tesi (stessa topologia)."""
    g = stato == "gonfio"
    c = Costruttore()
    k, dz = (1.40, .06) if g else (1.0, 0.0)
    met(c, tornio([(0, .34), (.07, .35), (.10, .28)], 12), "vermiglio_scuro")
    for i in range(6):
        a = rad(60 * i + 30)
        met(c, cilindro(6, .032, None, .05), "ottone", T((.31 * math.cos(a), .31 * math.sin(a), .095)), False)
    met(c, tornio([(.09, .245), (.18, .25 * (1 + (k - 1) * .5)), (.36, .26 * k), (.54, .26 * k), (.70, .25 * (1 + (k - 1) * .5)), (.76, .245)], 12), "vermiglio")
    for z in (.30, .60):
        met(c, anello(z - .018, .262 * k * (.985 if g else 1), z + .018, .262 * k * (.985 if g else 1), 12, True, True), "vermiglio_scuro", None, False)
    met(c, tornio([(.75 + dz, .30), (.82 + dz, .31), (.84 + dz, .27)], 12), "ottone")
    met(c, tornio([(.83 + dz, .27), (.93 + dz, .25 + (.02 if g else 0)), (1.03 + dz, .17 + (.03 if g else 0)), (1.09 + dz, .07), (1.095 + dz, 0)], 12), "vermiglio")
    met(c, cilindro(5, .055, None, .11), "ottone", T((0, 0, 1.14 + dz)) @ Ry(6 if g else 0))
    # bocchettoni laterali e tappo davanti con la catenella
    for s in (-1, 1):
        x = .30 * (1.16 if g else 1)
        met(c, cilindro(10, .115, .125, .16), "vermiglio", T((s * x, 0, .50)) @ Ry(s * 90))
        met(c, cilindro(10, .145 * (1.08 if g else 1), None, .07), "ottone", T((s * (x + .10), 0, .50)) @ Ry(s * 90))
        met(c, cilindro(6, .05, None, .05), "ottone_scuro", T((s * (x + .15), 0, .50)) @ Ry(s * 90), False)
    y = -.265 * k
    met(c, cilindro(10, .13, None, .07), "ottone", T((0, y, .47)) @ Rx(90))
    met(c, cilindro(5, .055, None, .06), "ottone_scuro", T((0, y - .06, .47)) @ Rx(90), False)
    # raggi di pressione quando è gonfio (schiacciati a zero quando è normale)
    for i in range(5):
        a = rad(-60 + 30 * i)
        q = 1.0 if g else 1e-3
        met(c, scatola(.035 * q, .03 * q, .13 * q), "bianco", T((.50 * math.sin(a), -.02, .84 + .50 * math.cos(a))) @ Ry(math.degrees(a)), False)
    c.contorna(SPESS)
    return c


def lungo_curva(punti, passo):
    """Punti e direzioni a passo costante lungo una Catmull-Rom."""
    P = [Vector(p) for p in punti]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    fitti = []
    for i in range(1, len(P) - 2):
        a, b, c_, d = P[i - 1:i + 3]
        for k in range(40):
            t = k / 40
            fitti.append(.5 * ((2 * b) + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3))
    fitti.append(P[-2])
    out, resto = [(fitti[0], (fitti[1] - fitti[0]).normalized())], passo
    for a, b in zip(fitti[:-1], fitti[1:]):
        l = (b - a).length
        while l >= resto:
            a = a + (b - a).normalized() * resto
            l -= resto
            resto = passo
            out.append((a, (b - a).normalized()))
        resto -= l
    return out


def asse_a(p, d, fronte=(0, -1, 0)):
    """Matrice che porta l'asse Z lungo d nel punto p, tenendo il davanti (-Y) verso la camera."""
    z = Vector(d).normalized()
    y = -(Vector(fronte) - z * Vector(fronte).dot(z)).normalized()
    x = y.cross(z)
    return T(p) @ Matrix((x, y, z)).transposed().to_4x4()


# ---------------------------------------------------------------------------
# RICHIESTE DA ESAUDIRE
# ---------------------------------------------------------------------------
def lingua(r, h, piega=0.0):
    """Fiamma: goccia appuntita e un po' storta."""
    v, f = tornio([(0, 0), (h * .10, r * .75), (h * .28, r), (h * .55, r * .62), (h * .80, r * .25), (h, 0)], 6)
    return [(x + piega * (z / h) ** 2, y, z) for x, y, z in v], f


def griglia(stato="fuma"):
    """Mezzo bidone sulle zampe con le salsicce: fuma, in fiamme (fuoco), spenta col vapore."""
    c = Costruttore()
    n, r, l = 8, .30, 1.0
    # mezzo cilindro cavo, asse X
    vv, ff = [], []
    for x in (-l / 2, l / 2):
        for q in (r, r - .035):
            for i in range(n + 1):
                a = math.pi + math.pi * i / n
                vv.append((x, q * math.cos(a), .72 + q * math.sin(a)))
    m = n + 1
    for i in range(n):
        ff += [[i + 1, i, i + 2 * m, i + 1 + 2 * m], [m + i, m + i + 1, m + i + 1 + 2 * m, m + i + 2 * m]]
    ff += [[0, m, 3 * m, 2 * m], [n + m, n, n + 2 * m, n + 3 * m]]
    ff += [list(range(m)), list(reversed(range(2 * m, 3 * m)))]
    met(c, (vv, ff), "vermiglio_scuro" if stato != "spenta" else "ferro")
    for x in (-.25, .25):
        a = [math.pi + math.pi * i / 8 for i in range(9)]
        met(c, tubo([(x, (r + .006) * math.cos(q), .72 + (r + .006) * math.sin(q)) for q in a], .016, 4), "carbone", b=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            met(c, asta((sx * .36, sy * .16, .52), (sx * .44, sy * .24, 0), .026, 5), "carbone")
        met(c, tubo([(sx * .5, -.09, .60), (sx * .58, -.08, .62), (sx * .58, .08, .62), (sx * .5, .09, .60)], .018, 5), "cuoio")
    # braci o cenere bagnata, sbarre, salsicce
    met(c, scatola(.94, .50, .02), {"fuma": "brace", "fuoco": "senape", "spenta": "carbone"}[stato], T((0, 0, .635)), False)
    for i in range(9):
        met(c, asta((-.44 + .11 * i, -.29, .725), (-.44 + .11 * i, .29, .725), .011, 4), "carbone", b=False)
    for i, x in enumerate((-.34, -.12, .10, .32)):
        for y in (-.11, .12):
            Ms = T((x, y, .765)) @ Rz(14 if (i + (y > 0)) % 2 else -12)
            met(c, tubo([Ms @ Vector(p) for p in ((-.095, 0, .008), (-.05, 0, 0), (.05, 0, 0), (.095, 0, .008))], [.022, .044, .044, .022], 6), {"fuma": "salsiccia", "fuoco": "bruciato", "spenta": "salsiccia"}[stato])
    if stato == "fuma":
        for x, y, z, q in ((-.20, 0, .92, .09), (-.12, .02, 1.05, .12), (.18, .02, .95, .08), (.24, .03, 1.09, .11), (.0, .05, 1.22, .08)):
            met(c, ico(1, q), "fumo_chiaro", T((x, y, z)))
    elif stato == "fuoco":
        for x, y, h, q, p in ((-.34, .02, .50, .13, -.06), (-.10, .06, .78, .18, .05), (.16, .05, .62, .16, -.05), (.36, .02, .44, .12, .07)):
            met(c, lingua(q, h, p), "vermiglio", T((x, y, .74)))
            met(c, lingua(q * .68, h * .68, p * .6), "arancio", T((x, y - .085, .745)), False)
            met(c, lingua(q * .42, h * .42, p * .3), "senape", T((x, y - .145, .75)), False)
        for x, z, q in ((-.24, 1.48, .11), (.12, 1.56, .14), (.0, 1.74, .10)):
            met(c, ico(1, q), "fumo_scuro", T((x, .10, z)))
    else:
        for x, z, q in ((-.26, .95, .075), (-.22, 1.10, .10), (.06, .98, .08), (.12, 1.15, .11), (.34, .95, .065)):
            met(c, ico(1, q), "bianco", T((x, .04, z)), True)
        gocciola(c, [(-.42, -.27, .38), (-.10, -.30, .30), (.30, -.29, .36)])
        pozza(c, .56, .36, 12)
    c.contorna(SPESS)
    return c


def tulipano(c, M, col, h, apre=1.0):
    met(c, asta((0, 0, 0), (0, 0, h), .014, 4), "vite_scura", M, False)
    met(c, tornio([(h - .02, 0), (h + .01, .055 * apre), (h + .07, .075 * apre), (h + .13, .060 * apre), (h + .09, 0)], 6), col, M)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        met(c, cilindro(4, .035, 0, .07), col, M @ T((.045 * math.cos(a), .045 * math.sin(a), h + .150)), False)
    for s in (-1, 1):
        met(c, tubo([M @ Vector((0, 0, .02)), M @ Vector((s * .06, -.02, h * .40)), M @ Vector((s * .10, -.03, h * .72))], [.02, .035, .004], 4, .4), "vite", b=False)


def aiuola(stato="secca"):
    """Cassetta di mattoni larga 1: stecchi giallini che pendono, o tulipani arancio e viola."""
    c = Costruttore()
    fio = stato == "fiorita"
    met(c, blocco(.98, .50, .24, .02), "mattone", T((0, 0, .12)))
    for z, sf in ((.075, 0), (.165, .5)):            # fughe chiare fra i mattoni
        for i in range(5):
            x = -.40 + .20 * (i + sf * .9)
            if abs(x) < .46:
                met(c, scatola(.012, .006, .075), "ocra_chiara", T((x, -.2515, z)), False)
    met(c, scatola(.93, .006, .010), "ocra_chiara", T((0, -.2515, .12)), False)
    met(c, blocco(1.06, .58, .06, .02), "ocra_scura", T((0, 0, .26)))
    met(c, scatola(.90, .42, .02), "terra" if fio else "terra_secca", T((0, 0, .288)), False)
    if fio:
        for i, (x, y, h) in enumerate(((-.38, .08, .34), (-.22, -.08, .26), (-.13, .12, .40), (.02, -.06, .30), (.14, .12, .38), (.27, -.08, .27), (.38, .08, .35))):
            tulipano(c, T((x, y, .29)) @ Ry((x * 24)) @ Rx(6), "arancio" if i % 2 == 0 else "viola", h, 1.15)
    else:
        for x in (-.30, .02, .31):                    # crepe nella terra
            met(c, scatola(.16, .012, .004), "terra", T((x, -.10, .300)) @ Rz(25 if x else -30), False)
        for i, (x, y) in enumerate(((-.36, .06), (-.14, .02), (.08, .08), (.30, .03))):
            s = -1 if i % 2 else 1
            M = T((x, y, .29))
            met(c, tubo([M @ Vector(p) for p in ((0, 0, 0), (s * .02, 0, .16), (s * .07, -.02, .27), (s * .15, -.05, .26), (s * .18, -.06, .17))], [.020, .018, .016, .014, .012], 5), "secca")
            met(c, tornio([(-.10, 0), (-.05, .045), (0, .038), (.03, 0)], 6), "cuoio", M @ T((s * .185, -.06, .13)))
            met(c, tubo([M @ Vector((0, 0, .06)), M @ Vector((-s * .07, -.03, .12)), M @ Vector((-s * .13, -.05, .05))], [.02, .032, .004], 4, .4), "secca")
    c.contorna(SPESS)
    return c


FONTANA = {"r_dentro": 0.66, "fondo": 0.10, "colmo": 0.34}     # per il livello d'acqua disegnato dal canvas


def fontana(stato="vuota"):
    """Vasca ottagonale di pietra con la colonna e la coppa; vuota ha il fondo screpolato e le foglie."""
    c = Costruttore()
    pie = stato == "piena"
    met(c, tornio([(0, .84), (.07, .84), (.08, .77), (.32, .77), (.33, .84), (.42, .84), (.42, .67), (.10, .64), (.10, 0)], 8), "pietra")
    met(c, anello(.075, .775, .10, .775, 8), "pietra_scura", None, False)
    for k in range(8):                                 # specchi sui lati
        a = 45 * k + 45
        met(c, scatola(.36, .012, .13), "pietra_chiara", Rz(a) @ T((0, -.717, .205)), False)
    met(c, tornio([(.09, .19), (.15, .19), (.18, .10), (.44, .085), (.52, .13), (.56, .13)], 8), "pietra")
    met(c, tornio([(.55, .10), (.62, .30), (.67, .33), (.70, .33), (.68, .27), (.63, 0)], 8), "pietra_chiara")
    met(c, tornio([(.62, .06), (.74, .05), (.78, .09), (.86, .10), (.94, .05), (.98, 0)], 8), "ottone")
    if pie:
        met(c, cilindro(8, .665, None, .02), "ghiaccio", T((0, 0, .335)) @ Rz(22.5), False)
        met(c, cilindro(8, .27, None, .02), "ghiaccio", T((0, 0, .672)) @ Rz(22.5), False)
        for r in (.50, .36):
            met(c, anello(.349, r, .350, r + .025, 14), "bianco", None, False)
        for k in range(8):
            a = rad(45 * k)
            d = Vector((math.cos(a), math.sin(a), 0))
            met(c, tubo([d * .06 + Vector((0, 0, .90)), d * .17 + Vector((0, 0, 1.06)), d * .30 + Vector((0, 0, .95)), d * .40 + Vector((0, 0, .66)), d * .44 + Vector((0, 0, .35))], [.018, .024, .026, .024, .03], 5), "ghiaccio", b=False)
            met(c, ico(1, .045), "bianco", T(d * .45 + Vector((0, 0, .36))) @ Sc(1, 1, .6), False)
    else:
        for x, y, g in ((-.36, -.28, 20), (-.24, -.40, -40), (.38, -.24, 60), (.28, -.38, 10)):
            met(c, scatola(.17, .014, .004), "pietra_scura", T((x, y, .104)) @ Rz(g), False)
        for i, (x, y, col) in enumerate(((-.42, -.12, "arancio"), (.18, -.46, "senape"), (.46, -.02, "vermiglio"), (-.12, -.44, "senape"))):
            met(c, tornio([(0, .01), (.006, .055), (.012, 0)], 5), col, T((x, y, .112)) @ Rz(40 * i) @ Sc(1.4, .8, 1), False)
        # segno del livello rimasto sulla coppa asciutta
        met(c, anello(.671, .20, .672, .27, 8), "pietra_scura", None, False)
    c.contorna(SPESS)
    return c


GIOSTRA = {"asse": 1.22, "alto": 1.62}


def cavallino(c, M, manto, sella):
    """Cavallino di legno che guarda verso +X locale, sul suo palo d'ottone."""
    met(c, asta((0, 0, 0), (0, 0, 1.02), .018, 5), "ottone", M, False)
    Mc = M @ T((0, 0, .42))
    met(c, tubo([Mc @ Vector(p) for p in ((-.18, 0, .02), (-.12, 0, .03), (.06, 0, .0), (.15, 0, .03))], [.055, .095, .088, .06], 7), manto)
    met(c, tubo([Mc @ Vector(p) for p in ((.10, 0, .03), (.18, 0, .15), (.20, 0, .22))], [.075, .058, .05], 6), manto)
    met(c, tubo([Mc @ Vector(p) for p in ((.17, 0, .235), (.25, 0, .20), (.32, 0, .15))], [.062, .058, .042], 6), manto)
    for s in (-1, 1):
        met(c, cilindro(4, .022, 0, .06), manto, Mc @ T((.175, s * .035, .31)), False)
        met(c, ico(1, .016), "carbone", Mc @ T((.245, s * .052, .225)), False)
    met(c, tubo([Mc @ Vector(p) for p in ((.17, 0, .30), (.115, 0, .22), (.075, 0, .11))], [.02, .036, .02], 5), "senape", b=False)
    met(c, tubo([Mc @ Vector(p) for p in ((-.17, 0, .05), (-.26, 0, .03), (-.28, 0, -.10))], [.024, .038, .01], 5), "senape")
    for x, d in ((.10, .12), (-.12, -.10)):
        for s in (-1, 1):
            met(c, tubo([Mc @ Vector((x, s * .05, -.04)), Mc @ Vector((x + d * .8, s * .055, -.13)), Mc @ Vector((x + d * (.9 if s > 0 else 1.4), s * .055, -.22))], [.034, .027, .024], 5), manto)
    met(c, blocco(.13, .19, .05, .02), sella, Mc @ T((-.03, 0, .085)), False)


def giostrina_base():
    """Pedana, palo centrale e tre cavallini: gira tutta insieme, sotto il tettuccio."""
    c = Costruttore()
    forma, cols = spicchi([(0, .70), (.10, .74), (.14, .74), (.141, 0)], 18, ["tela", "vermiglio"])
    met(c, forma, cols)
    met(c, tornio([(.13, .70), (.155, .70), (.156, 0)], 18), "ocra", None, False)
    met(c, tornio([(.15, .16), (.24, .13), (1.05, .10), (GIOSTRA["asse"], .10)], 9), "tela")
    for z in (.45, .80):
        met(c, anello(z, .124, z + .06, .122, 9, True, True), "vermiglio", None, False)
    for k, (m, s) in enumerate((("bianco", "vermiglio"), ("cuoio", "vite"), ("gatto_chiaro", "prugna"))):
        cavallino(c, Rz(120 * k) @ T((0, -.46, .15)), m, s)
    c.contorna(0.012)
    return c


def giostrina_tetto():
    """Tettuccio a spicchi con la balza e la bandierina. Origine: attacco sul palo."""
    c = Costruttore()
    forma, cols = spicchi([(-.10, .72), (-.02, .78), (.0, .78), (.16, .44), (.27, .12), (.30, 0)], 12, ["vermiglio", "tela"])
    met(c, forma, cols)
    for k in range(12):
        a = rad(30 * k + 15)
        met(c, ico(1, .042), "ottone", T((.765 * math.cos(a), .765 * math.sin(a), -.09)), False)
    met(c, ico(1, .06), "ottone", T((0, 0, .32)))
    met(c, asta((0, 0, .32), (0, 0, .56), .012, 5), "ottone_scuro", None, False)
    met(c, prisma([(0, .06), (.20, 0), (0, -.06)], .02), "vite", T((.01, 0, .49)))
    c.contorna(0.012)
    return c


def giostrina_montata(gradi=0, con_tetto=True):
    c = Costruttore()
    c.unisci(giostrina_base(), Rz(gradi))
    if con_tetto:
        c.unisci(giostrina_tetto(), T((0, 0, GIOSTRA["asse"])) @ Rz(gradi * .5))
    return c


ANCORA_STATUA = (0.03, 0.0, 1.64)       # testa del fondatore: ci si posa la parrucca


def statua():
    """Il fondatore di Borgo Fumetto a cavallo di un'oca, col mestolo sguainato."""
    c = Costruttore()
    p, ch, sc = "pietra", "pietra_chiara", "pietra_scura"
    met(c, blocco(1.0, .66, .12, .02), sc, T((0, 0, .06)))
    met(c, blocco(.82, .50, .36, .02), p, T((0, 0, .29)))
    met(c, blocco(.94, .60, .08, .02), sc, T((0, 0, .50)))
    met(c, blocco(.40, .03, .16, .01), "ottone", T((0, -.255, .30)))
    for z in (.33, .27):
        met(c, scatola(.26, .01, .018), "ottone_scuro", T((0, -.275, z)), False)
    # oca verso sinistra: zampe, corpo, ali, collo a esse, becco
    M = T((.04, 0, .54))
    for y in (-.08, .08):
        met(c, asta((.0, y, .02), (.0, y, .16), .025, 5), sc, M)
        met(c, blocco(.17, .09, .035, .01), sc, M @ T((-.03, y, .02)))
    met(c, tubo([M @ Vector(q) for q in ((.40, 0, .36), (.28, 0, .30), (.08, 0, .27), (-.14, 0, .29), (-.24, 0, .34))], [.03, .13, .19, .17, .09], 9), ch)
    met(c, tubo([M @ Vector(q) for q in ((-.20, 0, .34), (-.31, 0, .42), (-.33, 0, .56), (-.28, 0, .68), (-.31, 0, .78))], [.10, .075, .062, .058, .06], 8), ch)
    met(c, sfera(8, 6, .092), ch, M @ T((-.335, 0, .81)) @ Sc(1.15, .95, .95))
    met(c, cilindro(6, .055, .018, .15), "ottone", M @ T((-.48, 0, .795)) @ Ry(-90) @ Sc(.7, 1, 1))
    for s in (-1, 1):
        met(c, ico(1, .018), "carbone_chiaro", M @ T((-.365, s * .083, .835)), False)
        met(c, tubo([M @ Vector((-.08, s * .17, .30)), M @ Vector((.10, s * .215, .29)), M @ Vector((.32, s * .17, .35))], [.05, .10, .015], 6, .6), p)
    # il fondatore: gambe a cavalcioni, giubba, testa (nuda, apposta), braccio col mestolo
    F = M @ T((.02, 0, .40))
    for s in (-1, 1):
        met(c, tubo([F @ Vector((0, s * .06, .05)), F @ Vector((-.06, s * .22, -.02)), F @ Vector((-.02, s * .235, -.19))], [.07, .065, .05], 6), p)
        met(c, sfera(6, 5, .06), sc, F @ T((-.05, s * .24, -.21)) @ Sc(1.4, .9, .8))
    met(c, tornio([(0, .13), (.10, .15), (.24, .14), (.33, .10), (.38, .05)], 10), p, F)
    r = .165
    Mt = F @ T((-.02, -.01, .51)) @ Rz(-22) @ Rx(-20)
    met(c, sfera(10, 7, r), ch, Mt)
    for s in (-1, 1):
        met(c, ico(1, .022), "carbone_chiaro", Mt @ T((s * .06, -.148, .03)), False)
        met(c, scatola(.08, .03, .024), sc, Mt @ T((s * .062, -.155, .08)) @ Ry(s * 12), False)
        met(c, tubo([Mt @ Vector((0, -.165, -.05)), Mt @ Vector((s * .07, -.165, -.065)), Mt @ Vector((s * .15, -.125, -.01))], [.024, .032, .006], 5), sc, b=False)
        met(c, ico(1, .05), sc, Mt @ T((s * .15, .03, .02)))
    met(c, ico(1, .038), p, Mt @ T((0, -.168, -.012)))
    met(c, tubo([F @ Vector((.10, .02, .28)), F @ Vector((.22, .02, .34)), F @ Vector((.27, .0, .50))], [.05, .045, .04], 6), p)
    met(c, ico(1, .055), ch, F @ T((.275, 0, .53)))
    met(c, asta((.27, 0, .46), (.33, 0, .86), .018, 5), "ottone", F)
    met(c, tornio([(-.07, 0), (-.05, .05), (0, .075), (.01, .06), (-.03, 0)], 8), "ottone", F @ T((.335, -.05, .89)) @ Rx(50))
    met(c, tubo([F @ Vector((-.10, -.04, .28)), F @ Vector((-.20, -.09, .20)), F @ Vector((-.26, -.03, .24))], [.045, .04, .04], 6), p)
    c.contorna(SPESS)
    return c


FUMETTI = ("griglia", "aiuola", "fontana", "giostrina", "gatto")


def fumetto(icona="griglia"):
    """Nuvoletta con l'icona della richiesta. Sta in piedi, davanti verso -Y; la punta è l'origine."""
    c = Costruttore()
    cont, rx, rz, q = [], .36, .30, .14
    for cx, cz, a0 in ((rx - q, rz - q, 0), (-rx + q, rz - q, 90), (-rx + q, -rz + q, 180), (rx - q, -rz + q, 270)):
        for k in range(4):
            a = rad(a0 + 30 * k)
            cont.append((cx + q * math.cos(a), .46 + cz + q * math.sin(a)))
        if a0 == 180:
            cont += [(-.10, .16), (.0, .0), (.08, .16)]
    v, f = prisma(cont, .06)
    met(c, (v, [list(reversed(fa)) for fa in f]), "bianco")
    D = T((0, -.035, .46))

    def piatto_(poli, col, y=0.0, M=Matrix.Identity(4)):
        """Sagoma sottile appoggiata sulla nuvoletta."""
        met(c, prisma(poli, .02), col, D @ T((0, -.006 - y, 0)) @ M, False)

    def tondo(r, n=12, sx=1.0, sz=1.0):
        return [(r * sx * math.cos(2 * math.pi * k / n), r * sz * math.sin(2 * math.pi * k / n)) for k in range(n)]
    if icona == "griglia":
        fi = [(-.15, -.06), (-.17, .04), (-.10, .10), (-.09, .02), (-.02, .20), (.05, .08), (.09, .13), (.16, .02), (.13, -.08)]
        piatto_(fi, "vermiglio")
        piatto_([(x * .60, z * .55 - .025) for x, z in fi], "senape", .012)
        piatto_([(-.22, -.07), (.22, -.07), (.15, -.19), (-.15, -.19)], "carbone", .02)
    elif icona == "aiuola":
        piatto_([(-.014, -.20), (.014, -.20), (.014, .04), (-.014, .04)], "vite_scura")
        for s in (-1, 1):
            piatto_([(0, -.17), (s * .07, -.13), (s * .15, -.01), (s * .05, -.06)][::s], "vite", .003 * (s + 2))
        piatto_([(-.05, -.01), (.05, -.01), (.11, .07), (.12, .20), (.055, .13), (0, .22), (-.055, .13), (-.12, .20), (-.11, .07)], "arancio", .014)
    elif icona == "fontana":
        go = [(0, .24), (.055, .13), (.085, .07), (.055, .005), (0, -.012), (-.055, .005), (-.085, .07), (-.055, .13)]
        for dx, k in ((0, 1.0), (-.15, .6), (.15, .6)):        # tre gocce ghiaccio col bordo più scuro, che stacchi dal bianco
            piatto_([(dx + x * k, z * k + .02) for x, z in go], "acqua_scura", .004)
            piatto_([(dx + x * k * .62, .02 + (.075 + (z - .075) * .66) * k) for x, z in go], "ghiaccio", .012)
        piatto_([(-.23, -.05), (.23, -.05), (.20, -.11), (.10, -.14), (.07, -.20), (-.07, -.20), (-.10, -.14), (-.20, -.11)], "pietra_scura", .012)
    elif icona == "giostrina":
        piatto_([(-.13, -.19), (.10, -.19), (.09, -.07), (.05, .0), (.13, -.06), (.20, -.03), (.19, .05), (.10, .13), (.04, .22), (.01, .15), (-.09, .09), (-.15, -.04)], "cuoio")
        piatto_([(-.13, -.19), (-.19, -.10), (-.17, .03), (-.10, .13), (.01, .20), (.01, .13), (-.08, .06), (-.11, -.05)], "senape", .010)
        piatto_([(x + .085, z + .055) for x, z in tondo(.018, 6)], "bianco", .014)
        piatto_([(-.13, -.17), (.10, -.17), (.10, -.21), (-.13, -.21)], "vermiglio", .014)
    else:
        for s in (-1, 1):
            piatto_([(s * .15, .22), (s * .02, .11), (s * .17, .02)][::-s], "gatto", .002 * (s + 2))
        piatto_(tondo(.175, 14, 1.05, .88), "gatto", .010)
        for s in (-1, 1):
            piatto_([(x + s * .075, z + .03) for x, z in tondo(.042, 8, 1, 1.2)], "senape", .018)
            piatto_([(x + s * .075, z + .03) for x, z in tondo(.020, 6, .8, 1.6)], "carbone", .024)
            piatto_([(x + s * .035, z - .06) for x, z in tondo(.045, 8, 1, .8)], "gatto_chiaro", .015 + .001 * s)
        piatto_([(x, z - .035) for x, z in tondo(.022, 6)], "naso", .024)
    c.contorna(0.016)
    return c


# ---------------------------------------------------------------------------
# LE QUATTRO PIAZZE: terreno, fondale di case, campanile, arredi
# ---------------------------------------------------------------------------
PIAZZE = ("sagra", "mercato", "matrimonio", "falo")
LARGA, FONDA = 12.0, 12.4          # il terreno: abbastanza anche per lo schermo in orizzontale


def tinta(col, piazza, quanto=0.52):
    """Di notte tutto vira al prugna."""
    if piazza != "falo":
        return mat(col)
    return materiale("notte_" + col, mescola(col, "#3B2550", quanto))


def terreno(piazza="sagra"):
    """Selciato a spina larga (mattoni 0,84 x 0,42) con pochissimo contrasto. Origine: a metà del bordo vicino."""
    c = Costruttore()
    rnd = random.Random(11)
    base = {"sagra": "#B8623F", "mercato": "#B8623F", "matrimonio": "#BE6C49", "falo": "#5E3550"}[piazza]
    toni = [materiale("sel_%s_%d" % (piazza, i), mescola(base, h, q), rough=.9) for i, (h, q) in enumerate((("#D99A4E", .0), ("#D99A4E", .09), ("#6E3B5E", .07), ("#EADFC8", .05)))]
    fuga = materiale("fuga_" + piazza, mescola(base, "#6E3B5E", .30), rough=.95)
    c.aggiungi([(-LARGA / 2, 0, -.02), (LARGA / 2, 0, -.02), (LARGA / 2, FONDA, -.02), (-LARGA / 2, FONDA, -.02)], [[0, 1, 2, 3]], fuga, contorno=False)
    w, g = .42, .012
    nx, ny = int(LARGA / w) + 2, int(FONDA / w) + 2
    for n in range(-2, ny):
        for m in range(-(ny // 4) - 3, nx // 4 + 3):
            for x, y, sx, sy in (((n + 4 * m) * w, n * w, 2 * w, w), ((n + 4 * m + 3) * w, n * w, w, 2 * w)):
                x0, x1 = max(x, 0) + g, min(x + sx, LARGA) - g
                y0, y1 = max(y, 0) + g, min(y + sy, FONDA) - g
                if x1 - x0 < .03 or y1 - y0 < .03:
                    continue
                z = rnd.uniform(0, .003)
                c.aggiungi([(x0 - LARGA / 2, y0, z), (x1 - LARGA / 2, y0, z), (x1 - LARGA / 2, y1, z), (x0 - LARGA / 2, y1, z)], [[0, 1, 2, 3]],
                           toni[rnd.choices(range(4), (6, 2, 2, 1))[0]], contorno=False)
    # qualcosa per terra, solo verso i bordi e le case: foglie, petali, paglia, cenere
    cols = {"sagra": ("arancio", "senape", "vermiglio"), "mercato": ("vite", "tela_scura", "arancio"), "matrimonio": ("rosa", "bianco", "bianco"), "falo": ("brace", "senape", "carbone")}[piazza]
    for i in range(70):
        lato = rnd.random()
        x, y = (rnd.uniform(-5.9, 5.9), rnd.uniform(FONDA - 1.2, FONDA - .1)) if lato < .55 else (rnd.choice((-1, 1)) * rnd.uniform(3.0, 5.9), rnd.uniform(.2, FONDA))
        k = rnd.uniform(.05, .09)
        M = T((x, y, .008)) @ Rz(rnd.uniform(0, 360)) @ Sc(k * 1.5, k * .8, 1)
        c.aggiungi([(-1, 0, 0), (-.2, -.8, 0), (1, 0, 0), (-.2, .8, 0)], [[0, 1, 2, 3]], mat(cols[i % 3]), M=M, contorno=False)
    return c


H_CASE = 3.5


def fondale(piazza="sagra"):
    """Cornice di case ocra con le persiane verde bottiglia. Origine: a metà, sul filo delle facciate."""
    c = Costruttore()
    q = lambda col, k=.52: tinta(col, piazza, k)
    notte = piazza == "falo"
    acceso = materiale("finestra_accesa", "#FFD27A", emis=1.4) if notte else mat("vetro")
    larghe = [2.0, 2.3, 1.7, 2.2, 1.8, 2.0]
    toni = ["ocra", "ocra_chiara", "ocra_scura", "ocra", "ocra_chiara", "ocra_scura"]
    x = -LARGA / 2
    for i, (l, col) in enumerate(zip(larghe, toni)):
        h = H_CASE + (0, .22, -.12, .12, .28, 0)[i]
        cx = x + l / 2
        A = lambda forma, m, M: c.aggiungi(*forma, m, M=M, contorno=False)
        A(scatola(l - .01, .8, h), q(col), T((cx, .4, h / 2)))
        A(scatola(l, .05, .26), q("pietra_scura"), T((cx, -.02, .13)))
        A(scatola(l, .04, .07), q("pietra_chiara"), T((cx, -.015, 1.72)))
        # gronda di coppi
        A(scatola(l + .04, .42, .06), q("cuoio"), T((cx, -.10, h + .02)))
        n = int(l / .2)
        for k in range(n):
            xx = x + l * (k + .5) / n
            A(tubo([(xx, -.34, h + .06), (xx, .80, h + .62)], l / n * .52, 3), q("tegola" if k % 2 else "tegola_scura"), None)
        # piano di sopra: finestre con persiane e davanzale fiorito
        nf = 2 if l > 1.75 else 1
        for k in range(nf):
            fx = cx + (k - (nf - 1) / 2) * l * .48
            A(scatola(.46, .05, .84), q("tela"), T((fx, -.005, 2.45)))
            A(scatola(.36, .05, .74), acceso if (i + k) % 3 else q("vetro"), T((fx, -.016, 2.45)))
            A(scatola(.025, .05, .74), q("tela"), T((fx, -.022, 2.45)))
            A(scatola(.36, .05, .025), q("tela"), T((fx, -.022, 2.50)))
            for s in (-1, 1):
                A(scatola(.23, .04, .82), q("bottiglia"), T((fx + s * .345, -.03, 2.45)) @ Rz(s * 7))
                for z in (2.28, 2.62):
                    A(scatola(.17, .02, .05), q("vite_scura"), T((fx + s * .345, -.055, z)) @ Rz(s * 7))
            A(blocco(.56, .15, .07, .015), q("mattone"), T((fx, -.08, 1.99)))
            for j in range(4):
                A(ico(1, .065), q(("arancio", "vite", "viola", "vite")[(j + i) % 4]), T((fx - .2 + .133 * j, -.09, 2.07)))
        # pianterreno: porta ad arco e vetrina o finestrella
        s = -1 if i % 2 else 1
        px = cx + s * l * .24
        arco = [(-.27, 0), (.27, 0), (.27, .95)] + [(.27 * math.cos(rad(a)), .95 + .27 * math.sin(rad(a))) for a in (36, 72, 108, 144)] + [(-.27, .95)]
        A(prisma([(xx * 1.22, z * 1.05) for xx, z in arco], .05), q("pietra"), T((px, -.01, 0)))
        A(prisma(arco, .06), q("bottiglia" if i % 2 else "cuoio"), T((px, -.02, 0)))
        A(ico(1, .03), q("ottone"), T((px + .17, -.07, .62)))
        vx = cx - s * l * .22
        A(scatola(.72, .05, .70), q("tela"), T((vx, -.01, .95)))
        A(scatola(.62, .05, .60), acceso if i % 2 else q("vetro"), T((vx, -.02, .95)))
        A(scatola(.03, .05, .60), q("tela"), T((vx, -.026, .95)))
        # tende dei negozi: solo al mercato e alla sagra, una sì e una no
        if (piazza == "mercato") or (piazza == "sagra" and i % 2 == 0):
            nn = 6
            for k in range(nn):
                xx = vx - .45 + .9 * (k + .5) / nn
                A(([(xx - .075, 0, 1.55), (xx + .075, 0, 1.55), (xx + .075, -.42, 1.34), (xx - .075, -.42, 1.34), (xx - .075, -.42, 1.24), (xx + .075, -.42, 1.24)], [[0, 3, 2, 1], [3, 4, 5, 2]]),
                  mat(("vite", "vermiglio", "senape")[i % 3] if k % 2 else "tela"), None)
        x += l
    # ghirlande da una casa all'altra
    if piazza != "mercato":
        cols = {"sagra": ("arancio", "vite", "senape", "vermiglio"), "matrimonio": ("bianco", "rosa", "bianco", "vite"), "falo": ("lume",) * 4}[piazza]
        for k in range(5):
            x0 = -LARGA / 2 + .3 + k * (LARGA - .6) / 5
            x1 = x0 + (LARGA - .6) / 5
            pti = [Vector((x0 + (x1 - x0) * t, -.36, 1.92 - .42 * (1 - (2 * t - 1) ** 2))) for t in [j / 8 for j in range(9)]]
            c.aggiungi(*tubo(pti, .014, 3), q("cuoio_scuro"), contorno=False)
            for j in range(8):
                p = pti[j].lerp(pti[j + 1], .5)
                if piazza == "falo":
                    c.aggiungi(*tornio([(-.08, 0), (0, .07), (.07, 0)], 5), materiale("lume", "#FFC65A", emis=2.2), M=T(p + Vector((0, 0, -.07))), contorno=False)
                else:
                    c.aggiungi(*tornio([(-.012, 0), (0, .085), (.012, 0)], 5), mat(cols[(j + k) % 4]), M=T(p + Vector((0, -.01, -.06))) @ Rx(90) @ Rz(36 * j) @ Sc(.8, 1.3, 1), contorno=False)
    return c


ANCORA_CAMPANILE = (0.0, -0.88, 1.31)       # dove sta il gatto aggrappato (le zampe arrivano al filo del cornicione)


def campanile():
    """Campanile largo 1,3: cornicione sporgente a 2,1 per il gatto, cella con la campana, cuspide di coppi."""
    c = Costruttore()
    met(c, blocco(1.40, 1.40, .30, .02), "pietra_scura", T((0, 0, .15)))
    met(c, scatola(1.24, 1.24, 1.80), "ocra_scura", T((0, 0, 1.15)))
    for s in (-1, 1):
        for k in range(5):
            met(c, scatola(.24 if k % 2 else .16, .05, .20), "pietra", T((s * (.54 if k % 2 else .58), -.625, .50 + .33 * k)), False)
    met(c, prisma([(-.20, 0), (.20, 0), (.20, .42), (.10, .56), (-.10, .56), (-.20, .42)], .05), "cuoio", T((0, -.63, .30)), False)
    met(c, blocco(1.52, 1.52, .10, .02), "pietra", T((0, 0, 2.06)))
    met(c, blocco(1.68, 1.68, .10, .02), "pietra_chiara", T((0, 0, 2.16)))
    # cella campanaria: quattro pilastri, architrave, campana
    met(c, scatola(1.06, 1.06, .06), "cuoio_scuro", T((0, 0, 2.24)), False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            met(c, blocco(.26, .26, 1.10, .02), "ocra", T((sx * .46, sy * .46, 2.76)))
    met(c, blocco(1.26, 1.26, .20, .02), "ocra", T((0, 0, 3.38)))
    met(c, tornio([(2.42, .30), (2.48, .29), (2.62, .20), (2.86, .16), (2.96, .08), (2.98, 0)], 10), "ottone")
    met(c, asta((0, 0, 2.95), (0, 0, 3.3), .03, 5), "cuoio", None, False)
    met(c, ico(1, .07), "ottone_scuro", T((0, 0, 2.40)))
    met(c, blocco(1.46, 1.46, .09, .02), "pietra", T((0, 0, 3.52)))
    met(c, tornio([(3.56, .98), (4.45, .30), (4.90, 0)], 4), "tegola")
    met(c, ico(1, .07), "ottone", T((0, 0, 4.93)))
    met(c, asta((0, 0, 4.9), (0, 0, 5.25), .016, 5), "ottone_scuro", None, False)
    met(c, prisma([(0, .05), (.22, .03), (.16, 0), (.22, -.03), (0, -.05)], .02), "vermiglio", T((0, 0, 5.18)))
    c.contorna(SPESS)
    return c


def festone():
    """Due pali con un festone di foglie di vite, largo 2,2."""
    c = Costruttore()
    for s in (-1, 1):
        met(c, asta((s * 1.05, 0, 0), (s * 1.05, 0, 1.55), .035, 6), "cuoio")
        met(c, ico(1, .06), "ottone", T((s * 1.05, 0, 1.58)))
        met(c, tornio([(0, .13), (.08, .10), (.09, 0)], 8), "pietra_scura", T((s * 1.05, 0, 0)))
    pti = [Vector((-1.05 + 2.1 * i / 12, -.02, 1.48 - .45 * (1 - (2 * i / 12 - 1) ** 2))) for i in range(13)]
    met(c, tubo(pti, .022, 4), "vite_scura")
    for i in range(12):
        p = pti[i].lerp(pti[i + 1], .5)
        met(c, tornio([(-.014, 0), (0, .115), (.014, 0)], 5), ("arancio", "vite", "senape", "vermiglio")[i % 4], T(p + Vector((0, -.03, -.07))) @ Rx(80) @ Rz(36 * (i % 2)) @ Sc(.9, 1.15, 1), False)
    for i in (3, 6, 9):
        for k in range(3):
            met(c, ico(1, .042), "viola", T(pti[i] + Vector(((k % 2 - .5) * .06 * (k < 2), -.07, -.10 - .055 * (k // 2) - .02 * k))))
    c.contorna(SPESS)
    return c


def balla_paglia():
    c = Costruttore()
    met(c, cilindro(12, .36, None, .62), "paglia", T((0, 0, .36)) @ Ry(90))
    for x in (-.15, .15):
        met(c, cilindro(12, .368, None, .035), "cuoio", T((x, 0, .36)) @ Ry(90), False)
    for s in (-1, 1):
        for r in (.27, .15):
            met(c, cilindro(10, r, None, .622 + .008 * (r < .2)), "paglia_scura" if r > .2 else "paglia", T((0, 0, .36)) @ Ry(90), False)
    rnd = random.Random(2)
    for i in range(12):
        a, x = rad(rnd.uniform(-30, 210)), rnd.uniform(-.28, .28)
        met(c, tubo([(x, .34 * math.cos(a), .36 + .34 * math.sin(a)), (x + rnd.uniform(-.05, .05), .43 * math.cos(a), .36 + .43 * math.sin(a))], [.012, .004], 3), "paglia", None, False)
    c.contorna(SPESS)
    return c


def tettoia(c, col, l, d, z0, z1, n=8, colma=False):
    """Telo a righe tela/colore, inclinato in avanti, con la balza a smerli."""
    for k in range(n):
        x0, x1 = -l / 2 + l * k / n, -l / 2 + l * (k + 1) / n
        cc = col if k % 2 == 0 else "tela"
        if colma:                      # a due falde: l'acqua cola ai lati
            met(c, ([(x0, -d / 2, z0), (x1, -d / 2, z0), (x1, 0, z1), (x0, 0, z1), (x1, d / 2, z0), (x0, d / 2, z0)], [[0, 1, 2, 3], [3, 2, 4, 5]]), cc)
            ys = (-d / 2,)
        else:
            met(c, ([(x0, -d / 2, z0), (x1, -d / 2, z0), (x1, d / 2, z1), (x0, d / 2, z1)], [[0, 1, 2, 3]]), cc)
            ys = (-d / 2,)
        for y in ys:
            xm = (x0 + x1) / 2
            met(c, ([(x0, y, z0), (x0, y - .01, z0 - .10), (xm, y - .01, z0 - .16), (x1, y - .01, z0 - .10), (x1, y, z0)], [[0, 1, 2, 3, 4]]), cc)


def banco_salsicce():
    """Banco della sagra: bancone di legno, salsicce appese, tettoia vermiglia."""
    c = Costruttore()
    met(c, blocco(1.7, .50, .60, .02), "ocra_scura", T((0, 0, .30)))
    for x in (-.56, 0, .56):
        met(c, scatola(.50, .02, .40), "ocra", T((x, -.255, .30)), False)
    met(c, blocco(1.84, .64, .07, .02), "cuoio", T((0, 0, .635)))
    for sx in (-1, 1):
        for y, h in ((-.26, 1.42), (.28, 1.62)):
            met(c, asta((sx * .84, y, .1), (sx * .84, y, h), .028, 5), "cuoio_scuro")
    tettoia(c, "vermiglio", 1.95, .80, 1.42, 1.72, 9)
    met(c, asta((-.84, -.02, 1.40), (.84, -.02, 1.40), .018, 5), "ferro")
    for i, x in enumerate((-.60, -.30, 0, .30, .60)):         # grappoli di salsicce
        for j in range(3 if i % 2 else 2):
            z = 1.32 - .13 * j
            met(c, tubo([(x - .07, -.04, z + .02), (x, -.05, z - .02), (x + .07, -.04, z + .02)], [.020, .036, .020], 6), "salsiccia")
    met(c, tornio([(0, .17), (.03, .22), (.04, .18), (.03, 0)], 12), "bianco", T((-.45, -.08, .67)))
    for k in range(3):
        met(c, tubo([(-.55, -.15 + .07 * k, .73), (-.45, -.16 + .07 * k, .74), (-.35, -.15 + .07 * k, .73)], [.022, .036, .022], 6), "salsiccia")
    for k, x in enumerate((.20, .42, .62)):
        met(c, sfera(8, 5, .10), "secca", T((x, -.06, .71)) @ Sc(1.2, .9, .7))
    met(c, tornio([(0, .06), (.12, .06), (.17, .025), (.20, .02), (.205, 0)], 8), "senape", T((.0, -.12, .67)))
    c.contorna(SPESS)
    return c


COLORI_TENDONE = ("vermiglio", "vite", "senape")


def tendone(colore="vermiglio"):
    """Tendone del mercato, da mettere in campo: ferma il getto e lo fa colare dalle due falde."""
    c = Costruttore()
    for sx in (-1, 1):
        for sy in (-1, 1):
            met(c, asta((sx * .72, sy * .40, 0), (sx * .72, sy * .40, 1.02), .030, 5), "cuoio")
    met(c, blocco(1.44, .62, .08, .02), "ocra_scura", T((0, 0, .46)))
    for x in (-.5, .5):
        met(c, scatola(.07, .5, .42), "cuoio", T((x, 0, .21)))
    # cassette di roba
    roba = {"vermiglio": ("vermiglio", "arancio"), "vite": ("vite", "viola"), "senape": ("senape", "secca")}[colore]
    for i, x in enumerate((-.46, 0, .46)):
        met(c, blocco(.40, .40, .11, .015), "cuoio", T((x, -.08, .55)))
        for k in range(6):
            met(c, ico(1, .072), roba[i % 2], T((x - .11 + .11 * (k % 3), -.16 + .15 * (k // 3), .625)), k < 3)
    tettoia(c, colore, 1.70, 1.10, 1.02, 1.36, 8, colma=True)
    for s in (-1, 1):
        met(c, ico(1, .05), "ottone", T((s * .85, 0, 1.37)))
    c.contorna(SPESS)
    return c


def arco_fiori():
    """Arco del matrimonio, largo 1,9 e alto 1,9."""
    c = Costruttore()
    pti = [Vector((-.80, 0, 0)), Vector((-.80, 0, .60))] + [Vector((.80 * math.cos(rad(a)), 0, 1.0 + .74 * math.sin(rad(a)))) for a in range(180, -1, -20)] + [Vector((.80, 0, .60)), Vector((.80, 0, 0))]
    met(c, tubo(pti, .05, 6), "bianco")
    rnd = random.Random(9)
    fitti = lungo_curva(pti, .135)
    for i, (p, d) in enumerate(fitti[1:]):
        o = Vector((rnd.uniform(-.05, .05), -.05, rnd.uniform(-.04, .04)))
        if i % 2:
            met(c, ico(1, rnd.uniform(.080, .105)), "vite" if i % 4 == 1 else "vite_scura", T(p + o))
        else:
            met(c, ico(1, rnd.uniform(.085, .115)), ("bianco", "rosa", "arancio", "viola")[(i // 2) % 4], T(p + o * 1.6))
            met(c, ico(1, .035), "senape", T(p + o * 1.6 + Vector((0, -.09, .05))), False)
    for s in (-1, 1):
        met(c, tornio([(0, .12), (.20, .17), (.21, 0)], 8), "ocra_scura", T((s * .80, 0, 0)))
        met(c, tubo([(s * .74, -.06, 1.40), (s * .62, -.08, 1.15), (s * .70, -.08, .85)], [.03, .07, .02], 5, .35), "tela")
    c.contorna(SPESS)
    return c


def sedia():
    """Sedia bianca del matrimonio, col fiocco rosa sullo schienale."""
    c = Costruttore()
    met(c, blocco(.42, .42, .05, .015), "tela", T((0, 0, .40)))
    for sx in (-1, 1):
        met(c, asta((sx * .17, -.17, 0), (sx * .17, -.17, .39), .024, 5), "bianco")
        met(c, asta((sx * .17, .18, 0), (sx * .17, .22, .92), .024, 5), "bianco")
    for z in (.62, .75, .88):
        met(c, blocco(.36, .03, .055, .01), "bianco", T((0, .205, z)))
    for s in (-1, 1):
        met(c, tubo([(0, .17, .80), (s * .07, .16, .82), (s * .12, .16, .80)], [.014, .045, .045], 6, .5), "rosa")
    met(c, ico(1, .028), "naso", T((0, .15, .80)), False)
    c.contorna(SPESS)
    return c


def lanterna():
    """Lampione basso con la lanterna accesa per la notte dei falò."""
    c = Costruttore()
    met(c, tornio([(0, .15), (.06, .14), (.10, .06), (.95, .035), (.96, 0)], 8), "carbone_chiaro")
    met(c, tubo([(0, 0, .93), (0, 0, 1.10), (.10, 0, 1.18), (.22, 0, 1.14), (.22, 0, 1.06)], .022, 5), "carbone_chiaro")
    M = T((.22, 0, .72))
    met(c, tornio([(0, .09), (.03, .11), (.04, .085)], 6), "ottone", M)
    c.aggiungi(*tornio([(.035, .085), (.15, .115), (.26, .085)], 6), materiale("lume", "#FFC65A", emis=2.2), M=M, contorno=False)
    for k in range(6):
        a = rad(60 * k + 30)
        met(c, tubo([M @ Vector((q * math.cos(a), q * math.sin(a), z)) for z, q in ((.035, .088), (.15, .119), (.26, .088))], .010, 4), "carbone", None, False)
    met(c, tornio([(.255, .12), (.28, .125), (.36, .03), (.37, 0)], 6), "ottone", M)
    c.contorna(SPESS)
    return c


def falo():
    """Braciere della notte: cerchio di sassi, ceppi incrociati e braci accese."""
    c = Costruttore()
    for k in range(9):
        a = 2 * math.pi * k / 9
        met(c, ico(1, .11), "pietra_scura" if k % 2 else "pietra", T((.42 * math.cos(a), .42 * math.sin(a), .06)) @ Rz(40 * k) @ Sc(1.15, .9, .8))
    met(c, cilindro(12, .36, .30, .07), "carbone", T((0, 0, .035)), False)
    rnd = random.Random(3)
    for k in range(10):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(.05, .28)
        c.aggiungi(*ico(1, .05), materiale("brace_viva", "#FF7A2E", emis=1.6), M=T((r * math.cos(a), r * math.sin(a), .085)), contorno=False)
    for k in range(5):
        a = 2 * math.pi * k / 5 + .3
        met(c, asta((.30 * math.cos(a), .30 * math.sin(a), .07), (-.05 * math.cos(a), -.05 * math.sin(a), .46), .052, 6), "noce" if k % 2 else "cuoio_scuro")
    for x, y, h, r in ((0, .02, .72, .17), (-.14, 0, .46, .11), (.15, -.02, .50, .12)):
        for k, col, em in ((1, "#D8402B", .7), (.66, "#EC7A2C", 1.0), (.40, "#FFD27A", 1.4)):
            c.aggiungi(*lingua(r * k, h * k, .04), materiale("fiamma_viva_%d" % int(k * 100), col, emis=em), M=T((x, y - .11 * (1 - k) * 2, .16)), contorno=k == 1)
    c.contorna(SPESS)
    return c


# ---------------------------------------------------------------------------
# ELENCO DEI MODELLI: nome -> (funzione, stati). Con un solo stato None il file è <nome>.glb,
# altrimenti <nome>-<stato>.glb. L'idrante ha i due stati nello stesso file come shape key.
# ---------------------------------------------------------------------------
MODELLI = {
    "bocca": (lambda s: bocca(s) if s in ("dispettosa", "domata") else bocca("dispettosa", s), ("dispettosa", "domata") + STILI_BOCCA),
    "segmento-tubo": (lambda s: segmento(), (None,)),
    "tratto-presa": (lambda s: tratto_presa(), (None,)),
    "guantoni": (guantoni, ("stretti", "scivolano")),
    "idrante": (idrante, ("normale", "gonfio")),
    "contessa": (contessa, ("cammina", "zuppa")),
    "parrucca": (lambda s: parrucca(), (None,)),
    "gelataio": (gelataio, ("cammina", "zuppo")),
    "sposi": (sposi, ("in_posa", "zuppi")),
    "parroco": (parroco, ("agitato", "benedicente")),
    "sindaco": (sindaco, ("applaude", "chiude")),
    "tavolata": (tavolata, ("antipasto", "primo", "secondo", "dolce")),
    "gatto": (gatto, ("aggrappato", "seduto", "scrolla")),
    "griglia": (griglia, ("fuma", "fuoco", "spenta")),
    "aiuola": (aiuola, ("secca", "fiorita")),
    "fontana": (fontana, ("vuota", "piena")),
    "giostrina-base": (lambda s: giostrina_base(), (None,)),
    "giostrina-tettuccio": (lambda s: giostrina_tetto(), (None,)),
    "statua": (lambda s: statua(), (None,)),
    "fumetto": (fumetto, FUMETTI),
    "terreno": (terreno, PIAZZE),
    "fondale": (fondale, PIAZZE),
    "campanile": (lambda s: campanile(), (None,)),
    "festone": (lambda s: festone(), (None,)),
    "balla-paglia": (lambda s: balla_paglia(), (None,)),
    "banco-salsicce": (lambda s: banco_salsicce(), (None,)),
    "tendone": (tendone, COLORI_TENDONE),
    "arco-fiori": (lambda s: arco_fiori(), (None,)),
    "sedia": (lambda s: sedia(), (None,)),
    "lanterna": (lambda s: lanterna(), (None,)),
    "falo": (lambda s: falo(), (None,)),
}
CON_SHAPE_KEY = ("idrante",)


def costruisci(nome, stato=None):
    f, stati = MODELLI[nome]
    return f(stato if stato is not None else stati[0])


def manichetta(punti, bocca_c, guanti_c, presa=0.5, scala=1.0):
    """Prova della curva: segmenti ripetuti, poi il tratto con le tacche, la bocca e i guantoni.
    presa: 1 = guanti in fondo al verde, 0 = alla bocca. I punti sono già in scala; il tratto finale
    prosegue dritto nella direzione dell'ultimo pezzo."""
    c = Costruttore()
    K = Sc(scala, scala, scala)
    # mezzo passo, col segmento accorciato: nelle curve strette non si vedono gli spigoli.
    # La riga rossa guarda la camera (con -Y salterebbe di lato quando il tubo va verso il fondo)
    passi = lungo_curva(punti, L_SEGMENTO * scala / 2)
    seg, vista = segmento(), (0, -math.cos(rad(CAMERA_SU)), math.sin(rad(CAMERA_SU)))
    for p, d in passi[:-1]:
        c.unisci(seg, asse_a(p, d, vista) @ K @ Sc(1, 1, .5))
    p, d = passi[-1]
    A = asse_a(p, d) @ K
    c.unisci(tratto_presa(), A)
    c.unisci(bocca_c, A @ T((0, 0, L_PRESA)))
    c.unisci(guanti_c, A @ T((0, 0, (1 - presa) * L_PRESA - ALTO_GUANTI)))
    return c, A @ Vector((0, 0, L_PRESA + L_BOCCA)), (A.to_3x3() @ Vector((0, 0, 1))).normalized()


# ---------------------------------------------------------------------------
# Scena, luci, camera, render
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
    sc.cycles.transparent_max_bounces = 16
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2 if PROVA else 4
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


CAMERA_SU = 50          # gradi sopra l'orizzonte, come nel gioco


def inquadra(sc, centro, larghezza, w, h):
    """Camera ortografica a 50 gradi: larghezza in unità del lato orizzontale."""
    c = Vector(centro)
    pos = c + Vector((0, -math.cos(rad(CAMERA_SU)), math.sin(rad(CAMERA_SU)))) * 45
    return camera(sc, pos, c, orto=larghezza * max(1.0, h / w))


# ---------------------------------------------------------------------------
# Acqua, fumo e bagnato della scena (nel gioco li disegna il canvas: qui solo per il render)
# ---------------------------------------------------------------------------
def acqua(nome="acqua", col="#BFEFFF", em=0.55):
    return materiale(nome, col, rough=.25, emis=em)


def getto(p0, d0, p1, alto):
    """Getto d'acqua a parabola da p0 a p1, che si allarga, con l'anima bianca e gli schizzi."""
    c = Costruttore()
    p0, p1 = Vector(p0), Vector(p1)
    pc = p0 + Vector(d0).normalized() * alto
    curva = [p0 * (1 - t) ** 2 + pc * 2 * t * (1 - t) + p1 * t * t for t in [i / 16 for i in range(17)]]
    c.aggiungi(*tubo(curva, [.12 + .06 * i / 16 for i in range(17)], 8), acqua())
    su = Vector((0, -math.cos(rad(CAMERA_SU)), math.sin(rad(CAMERA_SU))))
    c.aggiungi(*tubo([p + su * .10 + Vector((-.02, 0, 0)) for p in curva], [.05 + .03 * i / 16 for i in range(17)], 6), acqua("acqua_bianca", "#FFFFFF", .7), contorno=False)
    rnd = random.Random(5)
    for i in range(26):
        t = rnd.uniform(.12, .97)
        p = p0 * (1 - t) ** 2 + pc * 2 * t * (1 - t) + p1 * t * t
        c.aggiungi(*ico(1, rnd.uniform(.025, .06)), acqua(), M=T(p + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (.16 + .16 * t)), contorno=False)
    for i in range(26):                      # corona di spruzzi all'arrivo
        a = rnd.uniform(0, 2 * math.pi)
        r, h = rnd.uniform(.20, .75), rnd.uniform(.0, .45)
        c.aggiungi(*goccia(rnd.uniform(.035, .07)), acqua(), M=T(p1 + Vector((r * math.cos(a), r * .7 * math.sin(a) - .15, h))) @ Ry(60 * math.cos(a)), contorno=False)
    for i in range(7):
        a = 2 * math.pi * i / 7
        c.aggiungi(*ico(1, .10), acqua("acqua_bianca", "#FFFFFF", .7), M=T(p1 + Vector((.20 * math.cos(a), .15 * math.sin(a) - .08, .02))), contorno=False)
    c.contorna(.018, "acqua_scura")
    return c


def macchia_a_terra(rx, ry, colore, z=.012, seme=1, anello_=0.0):
    """Bagnato sul selciato, oppure l'anello d'ombra che mostra dove cade l'acqua."""
    rnd = random.Random(seme)
    n = 28
    if anello_:
        v = [(rx * k * math.cos(2 * math.pi * i / n), ry * k * math.sin(2 * math.pi * i / n), z) for k in (1, 1 - anello_) for i in range(n)]
        f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    else:
        v = [(rx * k * math.cos(2 * math.pi * i / n), ry * k * math.sin(2 * math.pi * i / n), z) for i, k in ((i, rnd.uniform(.88, 1.08)) for i in range(n))]
        f = [list(range(n))]
    c = Costruttore()
    c.aggiungi(v, f, materiale("terra_" + colore, colore, rough=.35), contorno=False)
    return c


def colonna_fumo(M, n=9, seme=2):
    """Fumo nero che sale dalla griglia, più chiaro in alto."""
    c = Costruttore()
    rnd = random.Random(seme)
    for i in range(n):
        t = i / (n - 1)
        q = .11 + .09 * t
        c.aggiungi(*ico(2, q), materiale("fumo_%d" % i, mescola("#54464C", "#B9ABA8", t)),
                   M=M @ T((.17 * math.sin(i * 2.3) - .15 * t, .05, .27 * i)) @ Rz(rnd.uniform(0, 90)))
    return c


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def _testina():
    """Supporto da parrucchiere su cui mostrare la parrucca da sola."""
    c = Costruttore()
    met(c, tornio([(0, .16), (.04, .15), (.06, .04), (.30, .04), (.38, .13), (.50, .16), (.58, .10), (.60, 0)], 10), "cuoio")
    c.contorna(SPESS)
    return c


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#DCD3E0", 0.60)
    c = Costruttore()
    c.aggiungi(*scatola(160, 160, 0.1), materiale("vetrina", "#CFC6BD", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))
    sin_, cos_ = math.sin(rad(CAMERA_SU)), math.cos(rad(CAMERA_SU))
    L = 19.0                                      # lato inquadrato; (u, v) = posizione sul foglio, dal basso a sinistra

    def metti(c, u, v, rz=0, k=1.0, z=0.0, rx=0):
        return oggetto(c.mesh("m"), T((u - L / 2, (v - z * cos_) / sin_, z)) @ Rx(rx) @ Rz(rz) @ Sc(k, k, k))

    def fila(voci, v, u0, u1):
        """Mette in fila (costruttore, larghezza, scala, giro, dv) fra u0 e u1 con lo stesso spazio in mezzo."""
        sp = (u1 - u0 - sum(x[1] for x in voci)) / max(1, len(voci) - 1)
        u, dove = u0, []
        for c, l, k, rz, dv in voci:
            metti(c, u + l / 2, v + dv, rz, k)
            dove.append(u + l / 2)
            u += l + sp
        return dove

    # 1. le quattro piazze in scala ridotta (terreno e fondale), il campanile col gatto, il falò e la lanterna
    k = .30
    for i, p in enumerate(PIAZZE):
        u = 2.1 + 3.72 * i
        metti(terreno(p), u, 14.95, 0, k, .03)
        metti(fondale(p), u, 14.95 + FONDA * k * sin_, 0, k, .03)
    kc, u, v = .78, 16.15, 15.35
    metti(campanile(), u, v, 0, kc)
    metti(gatto("aggrappato"), u, v + (ANCORA_CAMPANILE[1] * sin_ + ANCORA_CAMPANILE[2] * cos_) * kc, 0, kc, ANCORA_CAMPANILE[2] * kc)
    metti(lanterna(), 17.35, 15.3, 0, 1.15)
    metti(falo(), 18.25, 16.9, 0, 1.1)
    metti(balla_paglia(), 18.25, 15.3, 20, 1.05)
    # 2. arredi e statua
    fila([(banco_salsicce(), 2.0, 1, 0, 0), (festone(), 2.3, 1, 0, .2)] + [(tendone(q), 1.75, 1, 0, .1) for q in COLORI_TENDONE] +
         [(arco_fiori(), 2.0, 1, 0, .1), (sedia(), .55, 1.2, 20, .1), (statua(), 1.2, 1.15, 0, .1)], 12.5, .35, 18.65)
    # 3. richieste da esaudire
    fila([(griglia(q), 1.3, 1.15, 0, 0) for q in ("fuma", "fuoco", "spenta")] + [(aiuola(q), 1.2, 1.12, 0, 0) for q in ("secca", "fiorita")] +
         [(fontana(q), 1.72, 1, 0, .1) for q in ("vuota", "piena")] +
         [(giostrina_montata(20), 1.6, 1, 0, 0), (giostrina_base(), 1.5, 1, 20, 0), (giostrina_tetto().trasforma(T((0, 0, .12))), 1.6, 1, 0, .2)], 10.0, .3, 18.7)
    # 4. gente: chi non va bagnato ha il contorno bianco
    q = 1.38
    v = 7.55
    dove = fila([(contessa("cammina"), 1.05, q, 0, 0), (contessa("zuppa"), 1.05, q, 0, 0), (_testina(), .8, q, 0, .1), (gelataio("cammina"), 1.85, q, 0, 0), (gelataio("zuppo"), 1.85, q, 0, 0),
                 (sposi("in_posa"), 1.45, q, 0, 0), (sposi("zuppi"), 1.45, q, 0, 0), (parroco("agitato"), 1.25, q, 0, 0), (parroco("benedicente"), 1.0, q, 0, 0),
                 (sindaco("applaude"), .85, q, 0, 0), (sindaco("chiude"), 1.1, q, 0, 0)], v, .30, 18.55)
    x, y, z = ANCORA_PARRUCCA["cammina"]
    metti(parrucca(), dove[2], v + .1 + .55 * cos_ * q, 0, q, .55 * q)
    metti(parrucca(), dove[0] + (x + .05) * q, v + (y * sin_ + z * cos_) * q, 0, q, z * q)
    for u, s in ((10.15, "aggrappato"), (11.30, "seduto"), (12.55, "scrolla")):
        metti(gatto(s), u, .75, 0, 1.35)
    # 5. tavolate, fumetti, idrante normale e gonfio
    dove = fila([(tavolata(s), 2.1, 1.02, 0, 0) for s in MODELLI["tavolata"][1]], 5.15, .3, 9.4)
    for i, s in enumerate(FUMETTI):
        metti(fumetto(s), 10.25 + 1.12 * i, 5.15, 0, 1.30, .02, -40)
    metti(idrante("normale"), 16.35, 5.15, 0, 1.15)
    metti(idrante("gonfio"), 18.0, 5.15, 0, 1.15)
    # 6. bocche: espressioni e stili; tubo, tacche, guantoni
    kb = 1.42
    fila([(bocca("dispettosa"), .7, kb, 0, 0), (bocca("domata"), .7, kb, 0, 0)] +
         [(bocca("dispettosa", s), 1.2, kb, 0, 0) for s in STILI_BOCCA], 2.95, .45, 9.2)
    metti(segmento(), 10.15, 3.05, 0, kb, .03)
    metti(tratto_presa(), 11.1, 2.85, 0, 1.15, .03)
    for i, s in enumerate(("stretti", "scivolano")):
        u = 12.95 + 2.35 * i
        metti(guantoni(s), u, 3.35, 0, 1.5, .55)
        c = Costruttore()
        for j in range(4):
            c.unisci(segmento(), T((0, 0, L_SEGMENTO * j)))
        metti(c, u, 3.35 - .25 * cos_, 0, 1.5, .30)
    # 7. le cinque inclinazioni della bocca, e la manichetta intera agguantata
    for i, g in enumerate(BOCCA_INCL):
        metti(inclina(bocca("dispettosa"), g), .9 + 1.75 * i, .75, 0, kb, .32)
    c, _, _ = manichetta([(0, 0, .16), (1.1, -.25, .16), (2.3, -.1, .17), (3.3, .15, .42), (3.6, .25, .85)], bocca("dispettosa"), guantoni("stretti"), .62)
    metti(c, 13.75, .55)
    luce("principale", 2.5, "#FFE9C8", direzione=(0.50, 0.45, -0.95), ang=4)
    luce("riempimento", 0.65, "#D9C8EA", direzione=(-0.7, 0.5, -0.5), ang=25)
    inquadra(sc, (0, (L / 2) / sin_, 0), L, 1080, 1080)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
LARGA_SCENA = 6.4        # unità visibili in larghezza col telefono in verticale


def render_scena():
    """I guanti sono quasi in fondo al rosso, il getto sta spegnendo la griglia del parroco, la contessa
    passa a un soffio dall'acqua, un'aiuola è ancora secca, il gatto aspetta sul campanile."""
    sc = svuota_scena()
    mondo(sc, "#AE97C2", 0.68)
    sin_, cos_ = math.sin(rad(CAMERA_SU)), math.cos(rad(CAMERA_SU))
    H = LARGA_SCENA * 16 / 9

    def metti(c, x, v, rz=0, k=1.0, z=0.0, rx=0):
        """x in unità dal centro, v = altezza sullo schermo (0 in basso, 11,4 in alto) del punto d'appoggio a terra."""
        return oggetto(c.mesh("m"), T((x, v / sin_, z)) @ Rx(rx) @ Rz(rz) @ Sc(k, k, k))

    v_case = H * .815
    y_case = v_case / sin_
    oggetto(terreno("sagra").mesh("t"), T((0, y_case - FONDA, 0)))
    t2 = terreno("sagra")                          # un secondo pezzo di selciato sotto, fuori dal bordo vicino
    oggetto(t2.mesh("t2"), T((0, y_case - 2 * FONDA, 0)))
    oggetto(fondale("sagra").mesh("f"), T((-.35, y_case, 0)))
    # campanile a sinistra col gatto
    yc = y_case - .10
    oggetto(campanile().mesh("c"), T((-2.30, yc, 0)))
    kg = 1.15
    oggetto(gatto("aggrappato").mesh("g"), T((-2.30, yc - .92, 2.12 - .80 * kg)) @ Sc(kg, kg, kg))
    oggetto(fumetto("gatto").mesh("fg"), T((-1.22, y_case - .75, 1.45)) @ Rx(-40))
    k = 1.22
    # fila lontana: tavolata, statua con la parrucca di una vittima precedente
    metti(tavolata("primo"), 2.02, v_case - .62, 0, 1.0)
    metti(statua(), .10, v_case - .80, 0, 1.12)
    a = ANCORA_STATUA
    oggetto(parrucca(False).mesh("p"), T((.10 + a[0] * 1.12, (v_case - .80) / sin_, a[2] * 1.12 - .02)) @ Ry(-12) @ Sc(.80, .80, .80))
    metti(balla_paglia(), -1.32, v_case - .42, 15, .95)
    # fila di mezzo: fontana a metà, giostrina ferma
    metti(fontana("vuota"), -2.05, 7.15, 0, 1.05)
    liv = Costruttore()
    liv.aggiungi(*cilindro(8, .64, None, .02), acqua())
    metti(liv, -2.05, 7.15, 22.5, 1.05, .25)
    metti(giostrina_montata(25), 2.20, 6.62, 0, 1.08)
    metti(fumetto("giostrina"), 1.18, 7.05, 0, .95, .62, -40)
    # fila vicina: la griglia sotto il getto, il parroco disperato, le aiuole (due già fiorite)
    gx, gv = -1.95, 4.95
    metti(griglia("fuoco"), gx, gv, 0, 1.2)
    oggetto(colonna_fumo(T((gx - .30, gv / sin_ + .1, 1.95)), 5).mesh("fumo"))
    metti(parroco("agitato"), -.82, 5.55, 8, k)
    for i, s in enumerate(("fiorita", "fiorita", "secca")):
        metti(aiuola(s), .24 + 1.13 * i, 4.72, 0, 1.05)
    # la contessa attraversa la piazza col contorno bianco
    cx, cv = .52, 5.95
    metti(contessa("cammina"), cx, cv, 0, k)
    x, y, z = ANCORA_PARRUCCA["cammina"]
    oggetto(parrucca().mesh("p2"), T((cx + (x + .05) * k, cv / sin_ + y * k, z * k)) @ Ry(3) @ Sc(k, k, k))
    # manichetta: sbuca dal basso, i guantoni sono sul rosso, l'idrante la guarda
    bagn = macchia_a_terra(.95, .80, "#8A4432", .010, 4)
    metti(bagn, gx + .05, gv - .28)
    metti(macchia_a_terra(.80, .66, "#4A2C3E", .016, 1, .14), gx + .05, gv - .28)
    ks = 1.42
    pti = [(.55, -.6, .24), (1.25, .35, .24), (1.78, 1.15, .27), (1.80, 1.78, .42), (1.45, 2.21, .706), (1.05, 2.45, 1.05)]
    m, punta, d = manichetta(pti, bocca("dispettosa"), guantoni("scivolano"), .17, ks)
    oggetto(m.mesh("manichetta"))
    oggetto(getto(punta - d * .12, d, (gx + .10, gv / sin_ - .28, .95), 2.1).mesh("getto"))
    metti(idrante("normale"), -2.35, .62, 12, 1.35)
    luce("sole", 3.0, "#FFD9A0", direzione=(0.55, 0.42, -0.95), ang=2.5)
    luce("riempimento", 0.55, "#B9A0DC", direzione=(-0.6, 0.6, -0.6), ang=30)
    inquadra(sc, (0, (H / 2) / sin_, 0), LARGA_SCENA, 720, 1280)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def con_shape_key(nome, base, pose):
    """Oggetto con le pose come shape key (stessa topologia della posa di base)."""
    ob = oggetto(base.mesh(nome, per_glb=True), nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v) and cp.f == base.f, (nome, np)
            k = ob.shape_key_add(name=np, from_mix=False)
            k.value = 0.0
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta(nome):
    """Esporta tutti gli oggetti della scena in <nome>.glb e restituisce i triangoli del modello."""
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", export_apply=True, export_yup=True,
                              export_animations=False, export_morph=True, export_materials="EXPORT")
    return sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)


def esporta_tutto():
    svuota_scena()
    rep = {}
    for nome, (f, stati) in MODELLI.items():
        if nome in CON_SHAPE_KEY:
            pulisci_oggetti()
            con_shape_key(nome, f(stati[0]), {s: f(s) for s in stati[1:]})
            rep[nome] = esporta(nome)
            continue
        for s in stati:
            pulisci_oggetti()
            file_ = nome if s is None else "%s-%s" % (nome, s.replace("_", "-"))
            con_shape_key(file_, costruisci(nome, s), None)
            rep[file_] = esporta(file_)
    print("TRIANGOLI (%d file):" % len(rep), rep)
    print("SOPRA 5000:", {k: v for k, v in rep.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena()
    if SOLO in (None, "glb"):
        esporta_tutto()


if __name__ == "__main__":
    main()
