"""
Tutti a Letto al Grand Hotel - modelli 3D low-poly costruiti in modo procedurale con Blender (bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo modelli|scena|glb   # una cosa sola

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 metro. +X è la destra dello schermo, +Y il fondo del corridoio (il verso dell'onda),
+Z l'altezza. Personaggi, porte e oggetti hanno il davanti verso -Y, cioè verso la camera; nel gioco
Ambrogio va girato di 180 gradi (guarda il corridoio). Origine alla base, al centro della pianta;
per le porte al centro della soglia; per pareti, tappeti e pavimenti sul bordo vicino (y = 0).

Per il passo degli sprite:
    ambrogio(posa, berretto)  POSE_AMBROGIO, BERRETTI     ospite(nome, posa)   OSPITI, POSE_OSPITI
    porta(stato)              STATI_PORTA                 targa(simbolo)       SIMBOLI
    tappeto(stile, lunghezza, quota, onda)  TAPPETI       parete(stile, lato, porte)  ALI
    fondo(stile), ascensore(aperto), lampadario(posa), quadro_portiere(accese), PEZZI[nome]()
    onda(altezza) e lembo(altezza) sono le funzioni di quota che deformano il tappeto.
    camera_gioco(sc)          la camera del gioco: 55 gradi, prospettiva leggera
Le pose di uno stesso personaggio hanno la stessa topologia: nei .glb sono shape key.
Stile: facce piatte, palette «Dopo il veglione», contorno scuro sottile (Solidify a normali
invertite). Oro per tacche, simboli, cornici e cresta dell'onda; verde menta solo nella freccia «stanza».
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
PROVA = "--prova" in sys.argv
SOLO_RENDER = "--solo-render" in sys.argv
SOLO = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
USCITA = sys.argv[sys.argv.index("--uscita") + 1] if "--uscita" in sys.argv else QUI

CAMPIONI = 16 if PROVA else 56
rad = math.radians

FILA = 1.35            # distanza fra una fila e l'altra
LARGO = 3.2            # larghezza del tappeto

# Palette «Dopo il veglione»
COL = {
    "rosso": "#A3263A", "bordeaux": "#7A1F35", "noce": "#4A2A2C", "petrolio": "#1F5E63",
    "blu": "#27386E", "malva": "#9A6BA8", "cipria": "#E8B7B0", "avorio": "#F6E9D2",
    "ambra": "#F2B866", "nero": "#21161B", "oro": "#D9AE55", "menta": "#8FE3B5",
    "palma": "#2F6B57", "oro_spento": "#B08A45", "baffi": "#3B2430", "ombra": "#21161B",
    # derivati
    "pelle": "#EDBE9B", "pelle_r": "#E8A98C", "pelle_s": "#9A6246", "guancia": "#E08D80",
    "celeste": "#8FBFD6", "celeste_scuro": "#3F6E93", "noce_chiaro": "#74443F", "bianco": "#FFF8EA",
    "biondo": "#D99A4E", "castano": "#6B3B2C", "grigio": "#B9AFAE", "ottone": "#C2923F",
    "malva_scuro": "#6F4A80", "frac": "#3A2C38", "acciaio": "#9AA3AD", "acciaio_scuro": "#626B78",
    "petrolio_chiaro": "#2F7F82", "cipria_scura": "#CF8F8C", "boccascura": "#5A2330",
    "foglia": "#3F8A5F", "spia_spenta": "#4B3036", "spia_accesa": "#FF5A3C",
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


def materiale_contorno_render():
    """Contorno per Cycles: scuro solo dove la camera vede il retro del guscio
    (le facce del guscio hanno le normali verso l'interno), trasparente altrove e per le ombre."""
    nome = "contorno"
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
    em.inputs["Color"].default_value = lineare("ombra")
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lineare("ombra")
    _MAT[nome] = m
    return m


def materiale_contorno_glb():
    """Contorno per i .glb: Principled scuro a una sola faccia (doubleSided = false)."""
    m = materiale("contorno_glb", "ombra", rough=1.0)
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

    def contorna(self, spess):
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
        self.aggiungi(vs2, fs2, materiale_contorno_render(), contorno=False)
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


def quad(a, b, c, d):
    return [a, b, c, d], [[0, 1, 2, 3]]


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


def ik(A, C, l1, l2, polo):
    """Due segmenti (spalla-gomito-mano, anca-ginocchio-piede): posizione del gomito/ginocchio."""
    A, C, polo = Vector(A), Vector(C), Vector(polo)
    d = (C - A).length
    d = max(min(d, (l1 + l2) * 0.999), 1e-4)
    dirz = (C - A).normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    n = polo - dirz * polo.dot(dirz)
    n = n.normalized() if n.length > 1e-6 else Vector((0, 1, 0))
    B = A + dirz * a + n * h
    C2 = A + dirz * d
    return B, C2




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



SPESS = 0.014          # spessore del contorno scuro


def mat(nome, rough=0.7, metal=0.0):
    """Materiale con lo stesso nome del suo colore nella palette."""
    return materiale(nome, nome, rough=rough, metal=metal)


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


def lastra(poli, z0, z1):
    """Estrude in altezza un poligono (x, y) in senso antiorario."""
    n = len(poli)
    v = [(x, y, z0) for x, y in poli] + [(x, y, z1) for x, y in poli]
    f = [list(reversed(range(n))), list(range(n, 2 * n))]
    f += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    return v, f


def piatto(poli, z):
    return [(x, y, z) for x, y in poli], [list(range(len(poli)))]


def cerchio(r, n, cx=0.0, cy=0.0, a0=0.0, a1=360.0):
    """Punti di un cerchio (o di un arco, estremi compresi)."""
    tutto = abs(a1 - a0) >= 359.9
    k = n if tutto else n - 1
    return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / k)), cy + r * math.sin(rad(a0 + (a1 - a0) * i / k)))
            for i in range(n)]


def _vertici_non_contorno(c):
    """Vertici delle facce che non sono contorno (per appoggiare a terra la parte visibile)."""
    out = []
    for fa, mi in zip(c.f, c.m):
        if c.mats[mi].name != "contorno":
            for i in fa:
                out.append((c.v[i], fa))
    return out



# ---------------------------------------------------------------------------
# PERSONAGGI: un solo manichino con misure, pose e accessori diversi
# ---------------------------------------------------------------------------
# anca: altezza del bacino; gamba e braccio: lunghezza di UN segmento; torso: profilo (z, raggio)
AMBROGIO = dict(anca=0.62, gamba=0.285, rg=0.062, passo=0.085, torso=[(-0.07, .135), (0.03, .155), (0.20, .150), (0.36, .180), (0.46, .165), (0.54, .08)],
                piatto=0.80, sx=0.205, sz=0.44, braccio=0.27, rb=0.062, testa=0.155, tz=0.70, tx=0.92, collo=0.55,
                pelle="pelle", busto=("noce", "petrolio"), manica="petrolio", avamb="petrolio", mano="bianco", calz="noce", polp="noce", scarpe="nero", km=1.45)

OSPITI = {
    # leggeri: stretti
    "bambino": dict(anca=0.19, gamba=0.085, rg=0.042, passo=0.050, torso=[(-0.04, .085), (0.02, .098), (0.09, .092), (0.16, .090), (0.21, .072), (0.24, .04)],
                    piatto=0.85, sx=0.095, sz=0.19, braccio=0.085, rb=0.034, testa=0.130, tz=0.335, tx=1.0, collo=0.23,
                    pelle="pelle", busto=("celeste_scuro", "celeste"), manica="celeste", avamb="celeste", mano="pelle", calz="celeste_scuro", polp="pelle", scarpe="nero", km=1.15),
    "ballerina": dict(anca=0.30, gamba=0.145, rg=0.033, passo=0.040, torso=[(-0.04, .072), (0.02, .070), (0.08, .058), (0.15, .072), (0.20, .062), (0.235, .03)],
                      piatto=0.82, sx=0.080, sz=0.185, braccio=0.115, rb=0.024, testa=0.108, tz=0.32, tx=0.95, collo=0.23,
                      pelle="pelle_s", busto=("cipria", "cipria"), manica="pelle_s", avamb="pelle_s", mano="pelle_s", calz="avorio", polp="avorio", scarpe="cipria_scura", km=1.2),
    # medi
    "contessa": dict(anca=0.34, gamba=0.16, rg=0.055, passo=0.075, torso=[(-0.06, .16), (0.03, .155), (0.12, .130), (0.23, .175), (0.32, .150), (0.38, .06)],
                     piatto=0.86, sx=0.170, sz=0.30, braccio=0.150, rb=0.046, testa=0.150, tz=0.50, tx=1.0, collo=0.38,
                     pelle="pelle", busto=("malva", "malva"), manica="malva", avamb="bianco", mano="bianco", calz="avorio", polp="avorio", scarpe="malva_scuro", km=1.2),
    "cuoco": dict(anca=0.28, gamba=0.125, rg=0.068, passo=0.085, torso=[(-0.06, .175), (0.03, .200), (0.13, .205), (0.24, .190), (0.32, .150), (0.37, .07)],
                  piatto=0.86, sx=0.180, sz=0.285, braccio=0.140, rb=0.056, testa=0.145, tz=0.47, tx=1.05, collo=0.37,
                  pelle="pelle_r", busto=("petrolio_chiaro", "bianco"), manica="bianco", avamb="bianco", mano="pelle_r", calz="petrolio_chiaro", polp="petrolio_chiaro", scarpe="noce", km=1.2),
    # pesanti: a botte
    "baritono": dict(anca=0.36, gamba=0.155, rg=0.105, passo=0.150, torso=[(-0.10, .270), (0.02, .375), (0.18, .425), (0.36, .390), (0.50, .290), (0.58, .12)],
                     piatto=0.86, sx=0.345, sz=0.42, braccio=0.195, rb=0.092, testa=0.200, tz=0.735, tx=1.06, collo=0.58,
                     pelle="pelle_s", busto=("frac", "frac"), manica="frac", avamb="frac", mano="pelle_s", calz="frac", polp="frac", scarpe="nero", km=1.15),
    "generale": dict(anca=0.30, gamba=0.130, rg=0.110, passo=0.160, torso=[(-0.12, .270), (0.00, .400), (0.17, .455), (0.34, .410), (0.47, .300), (0.55, .12)],
                     piatto=0.88, sx=0.360, sz=0.40, braccio=0.185, rb=0.095, testa=0.200, tz=0.70, tx=1.10, collo=0.55,
                     pelle="pelle_r", busto=("avorio", "bordeaux"), manica="bordeaux", avamb="bordeaux", mano="bianco", calz="avorio", polp="nero", scarpe="nero", km=1.15),
}
PESI = {"bambino": 1, "ballerina": 1, "contessa": 2, "cuoco": 2, "baritono": 3, "generale": 3}
SIMBOLO_DI = {"bambino": "stella", "ballerina": "goccia", "contessa": "luna", "cuoco": "foglia", "baritono": "quadri", "generale": "corona"}

# mani e piedi: spostamento da spalla e anca in lunghezze d'arto (x verso l'esterno, -y in avanti);
# con un quarto valore "a" le coordinate sono assolute, in metri
POSE_OSPITI = {
    "disteso": dict(mani=((0.80, -0.12, 0.42), (-0.42, -0.95, -0.42)), piedi=((0.10, 0.0, -0.98), (0.55, -0.15, -0.74)), rollio=-10, girata=0, alza=4),
    "in_volo": dict(mani=((0.84, -0.10, 0.50), (0.90, -0.10, 0.36)), piedi=((0.66, -0.05, -0.74), (0.60, -0.10, -0.78)), rollio=12, girata=0, alza=8),
    "appeso": dict(mani=((0.20, -0.10, 0.97), (0.24, -0.10, 0.95)), piedi=((0.10, 0.10, -0.96), (0.18, -0.30, -0.88)), rollio=20, girata=0, alza=2),
}
POSE_AMBROGIO = {
    "bordo_basso": dict(lean=38, bac=(0.10, 0.90), mani=((0.40, -0.48, 0.40, "a"),) * 2, piedi=((0.13, 0.12, 0.0, "a"), (0.13, -0.08, 0.0, "a")), alza=22, girata=-60),
    "bordo_mezzo": dict(lean=12, bac=(0.05, 0.96), mani=((0.42, -0.42, 0.86, "a"),) * 2, piedi=((0.14, 0.14, 0.0, "a"), (0.12, -0.10, 0.0, "a")), alza=8, girata=-62),
    "bordo_alto": dict(lean=-7, bac=(0.0, 1.0), mani=((0.40, -0.26, 1.42, "a"),) * 2, piedi=((0.13, 0.10, 0.0, "a"), (0.15, -0.12, 0.0, "a")), alza=10, girata=-58, ciglia=14),
    "ribaltato": dict(disteso=True, mani=((0.92, -0.10, 0.25), (0.88, -0.20, 0.40)), piedi=((0.42, -0.90, 0.05), (0.60, -0.72, -0.40)), alza=-30, girata=0, ciglia=-22, bocca=1.0),
    "silenzio": dict(lean=2, bac=(0.0, 1.0), mani=((0.10, 0.14, 0.62, "a"), "labbra"), piedi=((0.09, 0.0, 0.0, "a"), (0.13, -0.05, 0.0, "a")), alza=6, girata=0, rollio=8, ciglia=-10, bocca=0.0, furbo=True),
}


def _arto(q, base, s, lung):
    """Traduce una mano o un piede della tabella delle pose in un punto nello spazio."""
    v = Vector((q[0] * s, q[1], q[2]))
    return v if len(q) == 4 else base + v * lung


def manichino(t, p, sonno, accessori, contorno=0.014):
    """Personaggio in posa: guarda verso -Y, bacino all'altezza t['anca']."""
    c = Costruttore()
    pelle = mat(t["pelle"])
    G, A = 2 * t["gamba"], 2 * t["braccio"]
    by, bz = p.get("bac", (0.0, 1.0))
    Mb = T((0, by, t["anca"] * bz)) @ Rx(p.get("lean", 0))
    Msq = Mb @ Sc(1, t["piatto"], 1)
    tr = t["torso"]
    for i in range(len(tr) - 1):
        m = mat(t["busto"][0 if i == 0 else 1])
        c.aggiungi(*anello(tr[i][0], tr[i][1], tr[i + 1][0], tr[i + 1][1], 12, sotto=(i == 0), sopra=(i == len(tr) - 2)), m, M=Msq)
    r = t["testa"]
    c.aggiungi(*cilindro(8, r * 0.45, None, r * 0.8), pelle, M=Mb @ T((0, 0, t["collo"])))
    # --- testa: un po' in avanti, girata e inclinata secondo la posa
    Mt = Mb @ T((0, -r * 0.12, t["tz"])) @ Rz(p.get("girata", 0)) @ Rx(-p.get("alza", 0)) @ Ry(p.get("rollio", 0))
    c.aggiungi(*sfera(12, 8, r), pelle, M=Mt @ Sc(t["tx"], 1, 1.04))
    ciglia = mat("baffi", 0.6)
    for s in (-1, 1):
        c.aggiungi(*ico(1, r * 0.24), pelle, M=Mt @ T((s * r * t["tx"], 0, -0.02 * r)) @ Sc(0.6, 0.9, 1.2))
        if sonno:
            # palpebra chiusa: mezzaluna rivolta in giù, spessa, da leggere anche da lontano
            pti = []
            for a in [math.pi * k / 5 for k in range(6)]:
                x, z = r * (s * 0.42 + 0.27 * math.cos(a)), r * (0.17 - 0.18 * math.sin(a))
                pti.append((x, -math.sqrt(r * r - (x / t["tx"]) ** 2 - z * z) - r * 0.02, z))
            c.aggiungi(*tubo([Mt @ Vector(q) for q in pti], r * 0.062, 5), ciglia, contorno=False)
        else:
            Mo = Mt @ T((s * r * 0.40, -r * 0.84, r * 0.14))
            c.aggiungi(*sfera(8, 6, r * 0.25), mat("bianco", 0.4), M=Mo @ Sc(1, 0.6, 1.0), contorno=False)
            c.aggiungi(*sfera(6, 4, r * 0.13), mat("nero", 0.4), M=Mo @ T((0, -r * 0.13, -r * 0.02)) @ Sc(1, 0.5, 1.1), contorno=False)
            # palpebra pesante sopra e borsa violacea sotto
            c.aggiungi(*sfera(8, 6, r * 0.28), pelle, M=Mo @ T((0, r * 0.02, r * 0.15)) @ Sc(1, 0.68, 0.62), contorno=False)
            c.aggiungi(*sfera(8, 4, r * 0.24), materiale("borse", "#A9728A"), M=Mo @ T((0, r * 0.03, -r * 0.27)) @ Sc(1, 0.42, 0.42), contorno=False)
        c.aggiungi(*scatola(r * 0.44, r * 0.13, r * 0.11), ciglia if t.get("sopracc") is None else mat(t["sopracc"]),
                   M=Mt @ T((s * r * 0.42, -r * 0.90, r * (0.50 if not sonno else 0.44))) @ Ry(s * p.get("ciglia", -8)), contorno=False)
        c.aggiungi(*ico(1, r * 0.19), mat("guancia"), M=Mt @ T((s * r * 0.64, -r * 0.72, -r * 0.20)) @ Sc(1, 0.45, 0.8), contorno=False)
    c.aggiungi(*ico(1, r * t.get("naso", 0.20)), materiale("naso_" + t["pelle"], {"pelle": "#E09F7F", "pelle_r": "#D98770", "pelle_s": "#824E37"}[t["pelle"]]),
               M=Mt @ T((0, -r * 1.05, -r * 0.08)))
    b = p.get("bocca", 0.55 if sonno else 0.2)
    c.aggiungi(*sfera(8, 4, r * 0.20), mat("boccascura"), M=Mt @ T((0, -r * 0.84, -r * 0.50)) @ Sc(1.0, 0.45, 0.22 + 0.9 * b), contorno=False)
    # --- gambe e scarpe
    for i, s in enumerate((-1, 1)):
        anca = Mb @ Vector((s * t["passo"], 0, -0.02))
        q = p["piedi"][i]
        pie = _arto(q, anca, s, G)
        if len(q) == 4:
            pie.z += 0.05
        polo = Vector((s * 0.45, -1, 0.15))
        gin, pie = ik(anca, pie, t["gamba"], t["gamba"], polo)
        rg = t["rg"]
        c.aggiungi(*tubo([anca, gin], [rg * 1.08, rg], 8), mat(t["calz"]))
        c.aggiungi(*tubo([gin, pie], [rg, rg * 0.82], 8), mat(t["polp"]))
        if len(q) == 4:
            Ms = T(pie)
        else:
            d = (pie - gin).normalized()       # la punta della scarpa sta in avanti rispetto allo stinco
            Ms = T(pie) @ Vector((0, 0, -1)).rotation_difference(d).to_matrix().to_4x4()
        lun = rg * 3.0
        c.aggiungi(*blocco(rg * 1.75, lun, rg * 1.35, rg * 0.45), mat(t["scarpe"]), M=Ms @ T((s * 0.004, -lun * 0.22, -0.004)))
    # --- braccia e mani
    mani = []
    for i, s in enumerate((-1, 1)):
        spalla = Mb @ Vector((s * t["sx"], 0, t["sz"]))
        q = p["mani"][i]
        polo = Vector((s, 0.45, -0.5))
        if q == "labbra":
            mano = Mt @ Vector((s * r * 0.34, -r * 1.38, -r * 1.55))
            polo = Vector((s, -0.1, -0.9))
        else:
            mano = _arto(q, spalla, s, A)
        gom, mano = ik(spalla, mano, t["braccio"], t["braccio"], polo)
        rb = t["rb"]
        c.aggiungi(*ico(1, rb * 1.28), mat(t["manica"]), M=T(spalla))
        c.aggiungi(*tubo([spalla, gom], [rb * 1.12, rb], 8), mat(t["manica"]))
        c.aggiungi(*tubo([gom, mano], [rb, rb * 0.80], 8), mat(t["avamb"]))
        d = (mano - gom).normalized()
        Mm = T(mano + d * rb * 0.5) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4()
        k = rb * t["km"]
        c.aggiungi(*sfera(8, 6, k), mat(t["mano"]), M=Mm @ Sc(1, 1.1, 0.85))
        c.aggiungi(*ico(1, k * 0.40), mat(t["mano"]), M=Mm @ T((-s * k * 0.9, k * 0.25, 0.0)))
        if q == "labbra":                      # il dito sulle labbra: su, davanti alla bocca
            base, punta = mano + Vector((0, 0, k * 0.4)), Mt @ Vector((0, -r * 1.16, -r * 0.12))
        else:                                  # nelle altre pose il dito è chiuso nel pugno
            base, punta = mano, mano + d * k * 0.6
        c.aggiungi(*tubo([base, punta], k * 0.30, 6), mat(t["mano"]))
        mani.append((mano, Mm))
    accessori(c, t, p, Mb, Msq, Mt, r, mani)
    return c.contorna(contorno)


def _davanti(t, z):
    """Quota y (negativa) della superficie del busto davanti, all'altezza z."""
    tr = t["torso"]
    for (z0, r0), (z1, r1) in zip(tr, tr[1:]):
        if z0 <= z <= z1:
            return -(r0 + (r1 - r0) * (z - z0) / (z1 - z0)) * 0.98
    return -tr[-1][1]


def _bottoni(c, t, Msq, punti, k, m):
    for x, z in punti:
        c.aggiungi(*ico(1, k), m, M=Msq @ T((x, _davanti(t, z) * math.sqrt(max(0.05, 1 - (x / abs(_davanti(t, z))) ** 2)), z)) @ Sc(1, 0.6, 1), contorno=False)


def _pettorina(c, t, Msq, z0, z1, l0, l1, m, su=0.006, n=5):
    """Striscia aderente al davanti del busto da z0 a z1, larga l0 in basso e l1 in alto."""
    v, f = [], []
    zz = sorted({z0, z1} | {z for z, _ in t["torso"] if z0 < z < z1})
    for z in zz:
        k = (z - z0) / (z1 - z0)
        w, ry = (l0 + (l1 - l0) * k) / 2, abs(_davanti(t, z)) / 0.98
        for j in range(n):
            x = -w + 2 * w * j / (n - 1)
            v.append((x, -math.sqrt(max(ry * ry - x * x, 0.0001)) - su, z))
    for i in range(len(zz) - 1):
        for j in range(n - 1):
            a = i * n + j
            f.append([a, a + 1, a + n + 1, a + n])
    c.aggiungi(v, f, m, M=Msq, contorno=False)


def _capelli(c, Mt, r, col, k=1.06, dy=0.18, dz=0.20):
    """Calotta di capelli: una sfera spostata indietro e in alto."""
    c.aggiungi(*sfera(12, 8, r * k), mat(col), M=Mt @ T((0, r * dy, r * dz)) @ Sc(1.03, 0.98, 0.98))


# --- berretti di Ambrogio: origine alla base, da posare sulla testa -------------------------------
def berretto(tipo="tamburello", r=0.165):
    c = Costruttore()
    ot = mat("ottone", 0.4, 0.2)
    if tipo == "tamburello":
        c.aggiungi(*anello(0.0, r * 0.74, 0.085, r * 0.82, 12, sotto=True, sopra=True), mat("petrolio"))
        c.aggiungi(*anello(-0.004, r * 0.77, 0.022, r * 0.79, 12, sotto=True, sopra=True), ot, contorno=False)
        c.aggiungi(*anello(0.072, r * 0.83, 0.092, r * 0.84, 12, sotto=True, sopra=True), ot, contorno=False)
        c.aggiungi(*anello(0.0915, r * 0.60, 0.096, r * 0.58, 12, sopra=True), mat("petrolio_chiaro"), contorno=False)
        c.aggiungi(*ico(1, 0.020), ot, M=T((0, 0, 0.100)))
    elif tipo == "turbante":                    # Terme: asciugamano arrotolato
        sp = mat("bianco")
        for z, k, col in ((0.03, 0.92, "bianco"), (0.075, 0.80, "celeste"), (0.115, 0.58, "bianco")):
            n = 12
            c.aggiungi(*tubo([(r * k * 0.80 * math.cos(2 * math.pi * i / n), r * k * 0.80 * math.sin(2 * math.pi * i / n), z + 0.012 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], 0.040, 6), mat(col))
        c.aggiungi(*cilindro(10, r * 0.78, r * 0.40, 0.13), sp, M=T((0, 0, 0.065)))
        c.aggiungi(*sfera(8, 6, 0.045), mat("celeste"), M=T((0, -r * 0.55, 0.12)))
    elif tipo == "marinaio":                    # Transatlantico: berretto bianco con pompon e nastri
        c.aggiungi(*anello(0.0, r * 0.84, 0.05, r * 0.88, 12, sotto=True, sopra=True), mat("blu"))
        c.aggiungi(*tornio([(0.045, r * 0.90), (0.075, r * 1.18), (0.105, r * 1.12), (0.120, 0)], 14), mat("bianco"))
        c.aggiungi(*ico(1, 0.036), mat("rosso"), M=T((0, 0, 0.140)))
        for s in (-1, 1):
            c.aggiungi(*tubo([(s * 0.02, r * 0.84, 0.03), (s * 0.05, r * 1.10, -0.04), (s * 0.06, r * 1.12, -0.13)], 0.020, 4, piatto=0.35), mat("blu"))
    else:                                       # Castello: elmo con la piuma
        ac = mat("acciaio", 0.35, 0.4)
        c.aggiungi(*tornio([(-0.02, r * 1.06), (0.05, r * 1.02), (0.11, r * 0.78), (0.15, r * 0.40), (0.165, 0)], 12), ac)
        c.aggiungi(*anello(-0.035, r * 1.10, 0.0, r * 1.10, 12, sotto=True, sopra=True), ot)
        c.aggiungi(*tubo([(0, -r * 0.9, 0.07), (0, -r * 0.45, 0.155), (0, r * 0.2, 0.17), (0, r * 0.8, 0.10)], 0.014, 5), ot)
        c.aggiungi(*tubo([(0, 0.0, 0.16), (0, 0.02, 0.26), (0, 0.10, 0.31), (0, 0.19, 0.26), (0, 0.22, 0.17)], [0.018, 0.045, 0.055, 0.045, 0.012], 6), mat("rosso"))
    return c


BERRETTI = ("tamburello", "turbante", "marinaio", "elmo")


def ambrogio(posa="bordo_basso", cappello="tamburello"):
    """Il facchino: magro e lungo, giacca corta con i bottoni d'oro, guanti bianchi."""
    p = POSE_AMBROGIO[posa]

    def acc(c, t, p, Mb, Msq, Mt, r, mani):
        ot = mat("ottone", 0.4, 0.2)
        _capelli(c, Mt, r, "baffi", 1.0, 0.24, 0.26)
        for s in (-1, 1):                       # baffetti sottili all'insù
            pti = [(0, -r * 1.00, -r * 0.27), (s * r * 0.36, -r * 0.98, -r * 0.36), (s * r * 0.70, -r * 0.80, -r * 0.28), (s * r * 0.92, -r * 0.70, -r * 0.06)]
            c.aggiungi(*tubo([Mt @ Vector(q) for q in pti], [r * 0.10, r * 0.13, r * 0.09, r * 0.03], 6), mat("baffi"))
        # giacca corta: falda, alamari, colletto, spalline
        c.aggiungi(*anello(-0.012, .178, 0.035, .166, 12, sotto=True, sopra=True), mat("petrolio"), M=Msq)
        c.aggiungi(*anello(-0.014, .182, 0.004, .180, 12, sotto=True, sopra=True), ot, M=Msq, contorno=False)
        c.aggiungi(*anello(0.485, .115, 0.545, .098, 12, sopra=True), mat("rosso"), M=Msq)
        _bottoni(c, t, Msq, [(s * 0.055, z) for s in (-1, 1) for z in (0.10, 0.20, 0.30, 0.40)], 0.018, ot)
        for z in (0.14, 0.28):                  # martingala sulla schiena: il verso si legge da dietro
            c.aggiungi(*ico(1, 0.018), ot, M=Msq @ T((0, 0.150 if z < 0.2 else 0.165, z)), contorno=False)
        c.aggiungi(*blocco(0.17, 0.02, 0.035, 0.006), ot, M=Msq @ T((0, 0.156, 0.06)), contorno=False)
        for s in (-1, 1):
            c.aggiungi(*blocco(0.095, 0.10, 0.022, 0.008), ot, M=Mb @ T((s * 0.190, 0, 0.505)) @ Ry(s * 14))
        for mano, Mm in mani:                   # polsini
            c.aggiungi(*anello(-0.115, .066, -0.075, .070, 8, sotto=True, sopra=True), ot, M=Mm @ Rx(-90), contorno=False)
        if cappello:
            c.unisci(berretto(cappello, r), M=Mt @ T((0, r * 0.12, r * (0.78 if cappello == "tamburello" else 0.62))) @ Rx(-10) @ Ry(7))

    t = AMBROGIO
    c = manichino(t, p, False, acc, 0.015)
    if p.get("disteso"):
        c.trasforma(Rx(-78))
        vv = [q for q, _ in _vertici_non_contorno(c)]
        c.trasforma(T((0, -(min(q[1] for q in vv) + max(q[1] for q in vv)) / 2, 0)))
    return base(c)


def base(c):
    """Porta a quota zero la parte visibile (senza contare il contorno)."""
    z = min(q[2] for q, _ in _vertici_non_contorno(c))
    return c.trasforma(T((0, 0, -z)))


# --- accessori degli ospiti ----------------------------------------------------------------------
def _acc_bambino(c, t, p, Mb, Msq, Mt, r, mani):
    bi = mat("bianco")
    _capelli(c, Mt, r, "biondo", 1.05, 0.20, 0.20)
    for x, a in ((-0.35, 20), (0.10, 0), (0.45, -20)):   # ciuffo
        c.aggiungi(*ico(1, r * 0.34), mat("biondo"), M=Mt @ T((x * r, -r * 0.62, r * 0.74)) @ Ry(a) @ Sc(1, 0.7, 0.8))
    # collettone alla marinara, fiocco rosso, righe
    c.aggiungi(*anello(0.165, .122, 0.215, .070, 10, sotto=True, sopra=True), bi, M=Msq)
    c.aggiungi(*anello(0.162, .126, 0.176, .117, 10), mat("celeste_scuro"), M=Msq, contorno=False)
    for s in (-1, 1):
        c.aggiungi(*tornio([(0, 0.010), (0.045, 0.026), (0.048, 0)], 6), mat("rosso"), M=Msq @ T((0, -0.108, 0.165)) @ Ry(s * 115), contorno=False)
    # berretto tondo da marinaretto, sulla nuca
    c.aggiungi(*tornio([(0.0, r * 0.80), (0.025, r * 1.02), (0.05, r * 0.95), (0.06, 0)], 12), bi, M=Mt @ T((0, r * 0.42, r * 0.86)) @ Rx(-30))
    c.aggiungi(*anello(-0.022, r * 0.80, 0.006, r * 0.83, 12, sotto=True, sopra=True), mat("celeste_scuro"), M=Mt @ T((0, r * 0.42, r * 0.86)) @ Rx(-30), contorno=False)


def _acc_ballerina(c, t, p, Mb, Msq, Mt, r, mani):
    _capelli(c, Mt, r, "nero", 1.05, 0.18, 0.18)
    c.aggiungi(*sfera(8, 6, r * 0.46), mat("nero"), M=Mt @ T((0, r * 0.35, r * 1.18)))
    c.aggiungi(*tubo([Mt @ Vector((r * 0.44 * math.cos(a), r * 0.30 + r * 0.44 * math.sin(a), r * 0.92)) for a in [math.pi * k / 4 for k in range(9)]], r * 0.10, 5), mat("cipria"), contorno=False)
    # tutù: due dischi increspati, il bordo ondeggia
    n = 16
    for z0, rr, col in ((-0.005, 0.185, "cipria_scura"), (0.018, 0.165, "cipria")):
        v = [(0.055 * math.cos(2 * math.pi * k / n), 0.050 * math.sin(2 * math.pi * k / n), z0 + 0.018) for k in range(n)]
        v += [(rr * math.cos(2 * math.pi * k / n), rr * 0.9 * math.sin(2 * math.pi * k / n), z0 + (0.014 if k % 2 else -0.014)) for k in range(n)]
        v += [(q[0], q[1], q[2] - 0.012) for q in v]
        f = [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)]
        f += [[2 * n + (k + 1) % n, 3 * n + (k + 1) % n, 3 * n + k, 2 * n + k] for k in range(n)]
        f += [[n + k, 3 * n + k, 3 * n + (k + 1) % n, n + (k + 1) % n] for k in range(n)]
        c.aggiungi(v, [fa[::-1] for fa in f], mat(col), M=Mb)
    for s in (-1, 1):
        c.aggiungi(*asta((s * 0.045, -0.052, 0.14), (s * 0.05, -0.01, 0.215), 0.009, 4), mat("cipria"), M=Mb, contorno=False)


def _acc_contessa(c, t, p, Mb, Msq, Mt, r, mani):
    ma, ot = mat("malva"), mat("ottone", 0.35, 0.3)
    _capelli(c, Mt, r, "castano", 1.07, 0.18, 0.18)
    for x, y, z, k in ((0, 0.45, 1.05, 0.56), (-0.95, 0.15, -0.15, 0.36), (0.95, 0.15, -0.15, 0.36)):   # chignon e boccoli
        c.aggiungi(*ico(1, r * k), mat("castano"), M=Mt @ T((x * r, y * r, z * r)))
    # diadema: cerchietto con cinque punte e una pietra
    arco = [Mt @ Vector((r * 1.04 * math.sin(a), -r * 0.74 * math.cos(a), r * 0.80)) for a in [rad(-80 + 20 * k) for k in range(9)]]
    c.aggiungi(*tubo(arco, r * 0.075, 5), ot)
    for a, h in ((-50, .26), (-25, .36), (0, .52), (25, .36), (50, .26)):
        c.aggiungi(*tornio([(0, r * 0.13), (r * h, 0)], 5), ot, M=Mt @ T((r * 1.04 * math.sin(rad(a)), -r * 0.74 * math.cos(rad(a)), r * 0.82)), contorno=False)
    c.aggiungi(*ico(1, r * 0.13), mat("rosso", 0.3), M=Mt @ T((0, -r * 0.84, r * 0.90)), contorno=False)
    # gonna a campana con la balza, collana di perle, stola
    c.aggiungi(*tornio([(-0.275, 0.17), (-0.27, 0.275), (-0.14, 0.235), (0.0, 0.17), (0.07, 0.145)], 14), ma, M=Msq)
    v, f = anello(-0.278, 0.282, -0.215, 0.266, 14)
    c.aggiungi(v, f[::2], mat("cipria"), M=Msq, contorno=False)
    c.aggiungi(v, f[1::2], mat("malva_scuro"), M=Msq, contorno=False)
    c.aggiungi(*anello(0.045, .152, 0.095, .140, 12), mat("malva_scuro"), M=Msq, contorno=False)
    for k in range(7):
        a = rad(-60 + 20 * k)
        c.aggiungi(*ico(1, 0.018), mat("bianco", 0.3), M=Msq @ T((0.118 * math.sin(a), -0.155 * math.cos(a) - 0.012, 0.325 - 0.05 * math.cos(a))), contorno=False)


def _acc_cuoco(c, t, p, Mb, Msq, Mt, r, mani):
    bi = mat("bianco")
    _capelli(c, Mt, r, "castano", 1.03, 0.22, 0.02)
    # cappello alto a pieghe, un po' floscio
    Mh = Mt @ T((0, r * 0.10, r * 0.66)) @ Rx(-8)
    c.aggiungi(*anello(0.0, r * 0.82, 0.075, r * 0.80, 12, sotto=True, sopra=True), bi, M=Mh)
    c.aggiungi(*anello(-0.004, r * 0.85, 0.016, r * 0.85, 12), mat("petrolio_chiaro"), M=Mh, contorno=False)
    n = 12
    v, f = tornio([(0.07, r * 0.80), (0.13, r * 1.16), (0.19, r * 1.20), (0.235, r * 0.85), (0.245, 0)], n)
    v = [(q[0] * (1 - 0.10 * (i % 2)) + 0.25 * max(q[2] - 0.08, 0), q[1] * (1 - 0.10 * (i % 2)), q[2]) for i, q in enumerate(v)]
    c.aggiungi(v, f, bi, M=Mh)
    for s in (-1, 1):                           # baffoni a spazzola
        c.aggiungi(*tubo([Mt @ Vector(q) for q in ((0, -r * 1.02, -r * 0.28), (s * r * 0.40, -r * 0.98, -r * 0.40), (s * r * 0.78, -r * 0.74, -r * 0.50))], [r * 0.15, r * 0.20, r * 0.06], 6), mat("castano"))
    _bottoni(c, t, Msq, [(s * 0.06, z) for s in (-1, 1) for z in (0.09, 0.17, 0.25)], 0.016, mat("petrolio"))
    c.aggiungi(*anello(0.325, .145, 0.385, .105, 10, sopra=True), mat("rosso"), M=Msq)      # fazzoletto
    # grembiule
    _pettorina(c, t, Msq, -0.05, 0.05, 0.26, 0.30, mat("grigio"), 0.010)


def _acc_baritono(c, t, p, Mb, Msq, Mt, r, mani):
    bi, ne = mat("bianco"), mat("nero")
    _capelli(c, Mt, r, "nero", 1.04, 0.22, 0.12)
    _pettorina(c, t, Msq, 0.075, 0.52, 0.30, 0.30, bi, 0.008, 7)     # sparato teso sulla pancia
    for s in (-1, 1):                           # risvolti lucidi, code del frac, papillon, baffi a manubrio
        pti = [(s * 0.17, _davanti(t, z) * 0.93, z) for z in (0.06, 0.18, 0.36, 0.50)]
        c.aggiungi(*tubo([Msq @ Vector(q) for q in pti], [0.018, 0.040, 0.050, 0.030], 5, piatto=0.6), ne)
        c.aggiungi(*tubo([Msq @ Vector(q) for q in ((s * 0.14, 0.33, 0.05), (s * 0.15, 0.34, -0.06), (s * 0.13, 0.27, -0.16))], [0.10, 0.095, 0.05], 6, piatto=0.4), mat("frac"))
        c.aggiungi(*tornio([(0, 0.022), (0.095, 0.058), (0.10, 0)], 6), mat("rosso"), M=Msq @ T((0, _davanti(t, 0.53) - 0.03, 0.535)) @ Ry(s * 90))
        pti = [(0, -r * 1.02, -r * 0.27), (s * r * 0.42, -r * 0.98, -r * 0.40), (s * r * 0.86, -r * 0.72, -r * 0.34), (s * r * 1.02, -r * 0.60, -r * 0.02)]
        c.aggiungi(*tubo([Mt @ Vector(q) for q in pti], [r * 0.13, r * 0.17, r * 0.11, r * 0.03], 6), ne)
    _bottoni(c, t, Msq, [(0, z) for z in (0.12, 0.25, 0.38)], 0.020, mat("nero"))
    # fascia in vita
    c.aggiungi(*anello(-0.03, .362, 0.045, .395, 12), mat("rosso"), M=Msq, contorno=False)


def _acc_generale(c, t, p, Mb, Msq, Mt, r, mani):
    ot, gr = mat("ottone", 0.35, 0.3), mat("grigio")
    _capelli(c, Mt, r, "grigio", 1.03, 0.24, 0.02)
    # feluca con coccarda, di traverso
    Mh = Mt @ T((0, r * 0.10, r * 0.80)) @ Rx(-10)
    cont = [(-1.45, -0.05), (-0.8, -0.16), (0.8, -0.16), (1.45, -0.05), (0.75, 0.42), (0, 0.72), (-0.75, 0.42)]
    c.aggiungi(*prisma([(x * r, z * r) for x, z in cont], r * 0.55), mat("blu"), M=Mh)
    for s in (-1, 1):
        c.aggiungi(*tubo([Mh @ Vector((x * r, -r * 0.29, z * r)) for x, z in ((0, 0.74), (s * 0.75, 0.44), (s * 1.42, -0.03))], r * 0.07, 5), ot, contorno=False)
        # favoriti e baffoni bianchi
        c.aggiungi(*tubo([Mt @ Vector(q) for q in ((0, -r * 1.02, -r * 0.27), (s * r * 0.45, -r * 0.98, -r * 0.42), (s * r * 0.95, -r * 0.62, -r * 0.52))], [r * 0.16, r * 0.24, r * 0.12], 6), gr)
        c.aggiungi(*ico(1, r * 0.32), gr, M=Mt @ T((s * r * 0.92, -r * 0.22, -r * 0.34)) @ Sc(0.7, 1, 1.2))
        # spalline con le frange
        c.aggiungi(*tornio([(-0.03, 0.125), (0.0, 0.130), (0.035, 0.095), (0.045, 0)], 10), ot, M=Mb @ T((s * 0.345, 0, 0.485)) @ Ry(s * 22))
    c.aggiungi(*cilindro(10, r * 0.20, None, r * 0.10), mat("rosso"), M=Mh @ T((0, -r * 0.30, r * 0.26)) @ Rx(90), contorno=False)
    # fascia azzurra di traverso, medaglie, bottoni, cintura
    v, f = [], []
    for k in range(9):
        z = -0.0 + 0.46 * k / 8
        ry = abs(_davanti(t, z)) / 0.98
        xm = 0.26 - 0.50 * k / 8
        for x in (xm - 0.055, xm + 0.055):
            v.append((x, -math.sqrt(max(ry * ry - x * x, 0.01)) - 0.012, z))
    f = [[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(8)]
    c.aggiungi(v, f, mat("celeste"), M=Msq, contorno=False)
    for x, z, col in ((0.13, 0.36, "ottone"), (0.21, 0.33, "bianco"), (0.17, 0.25, "ottone")):
        y = -math.sqrt(_davanti(t, z) ** 2 - x * x)
        c.aggiungi(*cilindro(8, 0.036, None, 0.025), mat(col), M=Msq @ T((x, y - 0.012, z)) @ Rx(90))
    _bottoni(c, t, Msq, [(0, z) for z in (0.06, 0.16, 0.26, 0.37)], 0.020, ot)
    c.aggiungi(*anello(-0.055, .355, 0.005, .408, 12), ot, M=Msq, contorno=False)


_ACCESSORI = {"bambino": _acc_bambino, "ballerina": _acc_ballerina, "contessa": _acc_contessa,
              "cuoco": _acc_cuoco, "baritono": _acc_baritono, "generale": _acc_generale}
OSPITI["generale"]["sopracc"] = "grigio"
OSPITI["bambino"]["sopracc"] = "biondo"


def ospite(nome, posa="disteso"):
    """Ospite addormentato. disteso: di traverso sul tappeto, testa a sinistra, un po' girato verso la
    camera; in_volo: a stella, pancia alla camera; appeso: per le mani, dritto."""
    c = manichino(OSPITI[nome], POSE_OSPITI[posa], True, _ACCESSORI[nome], 0.010 if PESI[nome] == 1 else 0.013)
    if posa == "disteso":
        c.trasforma(Rx(26) @ Rz(90) @ Rx(-90))
    elif posa == "in_volo":
        c.trasforma(Rx(-50))
    else:                                       # dondola: i piedi vengono verso la camera
        c.trasforma(attorno((0, 0, OSPITI[nome]["anca"] + OSPITI[nome]["tz"]), Rx(-26)))
    vv = [p for p, _ in _vertici_non_contorno(c)]
    if posa != "appeso":                        # pianta centrata; da appeso resta sull'asse delle mani
        dx = (min(p[0] for p in vv) + max(p[0] for p in vv)) / 2
        dy = (min(p[1] for p in vv) + max(p[1] for p in vv)) / 2
        c.trasforma(T((-dx, -dy, 0)))
    return base(c)


def altezza(c):
    return max(p[2] for p, _ in _vertici_non_contorno(c))


# ---------------------------------------------------------------------------
# SIMBOLI, targhe, frecce e piccoli segni
# ---------------------------------------------------------------------------
SIMBOLI = {   # colore del tondo, colore del simbolo
    "luna": ("blu", "oro"), "stella": ("rosso", "oro"), "quadri": ("cipria", "bordeaux"),
    "foglia": ("palma", "oro"), "corona": ("malva_scuro", "oro"), "goccia": ("avorio", "petrolio"),
}


def forma_simbolo(nome):
    """Contorni (x, y) del simbolo, dentro un cerchio di raggio 1."""
    if nome == "luna":
        a = [(0.78 * math.cos(rad(g)) - 0.02, 0.78 * math.sin(rad(g))) for g in range(50, 311, 20)]
        b = [(0.62 * math.cos(rad(g)) + 0.28, 0.62 * math.sin(rad(g))) for g in range(285, 74, -21)]
        return [a + b]
    if nome == "stella":
        return [[((0.84 if k % 2 == 0 else 0.37) * math.sin(math.pi * k / 5), (0.84 if k % 2 == 0 else 0.37) * math.cos(math.pi * k / 5)) for k in range(10)][::-1]]
    if nome == "quadri":
        return [[(0, -0.80), (0.56, 0), (0, 0.80), (-0.56, 0)]]
    if nome == "foglia":
        s = [(0, 0.82), (-0.30, 0.55), (-0.48, 0.15), (-0.40, -0.25), (-0.09, -0.52), (-0.09, -0.85)]
        return [s + [(-x, y) for x, y in s[::-1][:-1]]]
    if nome == "corona":
        return [[(-0.62, -0.55), (0.62, -0.55), (0.72, 0.42), (0.34, 0.02), (0, 0.66), (-0.34, 0.02), (-0.72, 0.42)]]
    return [[(0, 0.86), (-0.26, 0.36), (-0.50, -0.08), (-0.50, -0.36), (-0.30, -0.66), (0, -0.76), (0.30, -0.66), (0.50, -0.36), (0.50, -0.08), (0.26, 0.36)]]


def targa(simbolo="luna", r=0.23):
    """Targa tonda, distesa: il simbolo guarda verso +Z (da raddrizzare con Rx(90) per la porta).
    La stessa forma, più piccola, fa da distintivo sul pigiama."""
    c = Costruttore()
    fondo_, seg = SIMBOLI[simbolo]
    c.aggiungi(*cilindro(20, r, None, 0.05), mat("oro", 0.45), M=T((0, 0, 0.025)))
    c.aggiungi(*cilindro(20, r * 0.86, None, 0.02), mat(fondo_), M=T((0, 0, 0.052)), contorno=False)
    for poli in forma_simbolo(simbolo):
        c.aggiungi(*lastra([(x * r * 0.80, y * r * 0.80) for x, y in poli], 0.05, 0.085), mat(seg, 0.45), contorno=False)
    if simbolo == "foglia":
        c.aggiungi(*scatola(r * 0.07, r * 0.85, 0.01), mat(fondo_), M=T((0, 0, 0.086)), contorno=False)
    return c.contorna(0.012)


def freccia(tipo="stanza"):
    """Freccetta che anticipa l'effetto dell'onda, distesa: stanza (menta), avanti, indietro, lampadario."""
    c = Costruttore()
    m = {"stanza": mat("menta", 0.4), "avanti": mat("avorio"), "indietro": mat("avorio"), "lampadario": mat("rosso")}[tipo]
    fre = [(-0.10, -0.28), (0.10, -0.28), (0.10, 0.02), (0.25, 0.02), (0, 0.30), (-0.25, 0.02), (-0.10, 0.02)]
    if tipo == "stanza":                        # freccia che piega verso la porta
        fre = [(-0.28, -0.28), (-0.10, -0.28), (-0.10, -0.02), (0.04, -0.02), (0.04, -0.18), (0.32, 0.07), (0.04, 0.32), (0.04, 0.16), (-0.28, 0.16)]
    c.aggiungi(*lastra(fre, 0.0, 0.05), m)
    if tipo == "lampadario":                    # tre gocce sopra la punta
        for x, y in ((-0.20, 0.36), (0, 0.42), (0.20, 0.36)):
            c.aggiungi(*cilindro(8, 0.05, None, 0.05), mat("ambra"), M=T((x, y, 0.025)))
    if tipo == "indietro":
        c.trasforma(Rz(180))
    return c.contorna(0.014)


def tacca(accesa=True):
    """Una delle tre tacche dorate dell'altezza."""
    c = Costruttore()
    c.aggiungi(*lastra([(-0.25, -0.045), (0.17, -0.045), (0.25, 0), (0.17, 0.045), (-0.25, 0.045)], 0, 0.04), mat("oro", 0.4) if accesa else mat("noce_chiaro"))
    return c.contorna(0.012)


def zeta():
    """Una Z del russare, distesa."""
    c = Costruttore()
    c.aggiungi(*lastra([(-0.12, -0.14), (0.12, -0.14), (0.12, -0.075), (-0.02, -0.075), (0.12, 0.075), (0.12, 0.14), (-0.12, 0.14), (-0.12, 0.075), (0.02, 0.075), (-0.12, -0.075)], 0, 0.035), mat("avorio"))
    return c.contorna(0.012)


def vapore():
    """Sbuffo di vapore delle Terme."""
    c = Costruttore()
    for x, y, z, k in ((0, 0, 0.16, 0.17), (-0.20, 0.02, 0.12, 0.12), (0.19, 0.0, 0.13, 0.13), (0.06, 0.02, 0.33, 0.13), (-0.09, 0.0, 0.31, 0.10), (0.0, 0.02, 0.48, 0.08)):
        c.aggiungi(*ico(2 if k > 0.12 else 1, k), mat("bianco"), M=T((x, y, z)))
    return base(c)


# ---------------------------------------------------------------------------
# PORTE a due battenti con la cornice a ventaglio
# ---------------------------------------------------------------------------
STATI_PORTA = ("chiusa", "aperta", "occupata")
PORTA_L, PORTA_H, PORTA_P = 0.84, 1.60, 0.44       # luce della porta e profondità della nicchia


def _piumone(c, M, col="malva", alto=1.0):
    """Letto visto dai piedi: testiera, cuscino e piumone gonfio a spicchi trapuntati."""
    c.aggiungi(*blocco(0.80, 0.05, 0.62, 0.03), mat("cipria"), M=M @ T((0, 0.34, 0.31)))
    c.aggiungi(*blocco(0.78, 0.36, 0.30, 0.04), mat("bianco"), M=M @ T((0, 0.14, 0.15)))
    c.aggiungi(*sfera(10, 6, 1.0), mat("bianco"), M=M @ T((0, 0.24, 0.40)) @ Sc(0.30, 0.12, 0.11))
    n, k = 12, 8
    v, f = [], []
    for j in range(k + 1):
        b = math.pi / 2 * j / k
        for i in range(n):
            a = 2 * math.pi * i / n
            q = 1.0 if (i + j) % 2 else 0.93
            v.append((0.395 * math.cos(a) * math.cos(b) ** 0.55 * (q if 0 < j < k else 1), -0.02 + 0.22 * math.sin(a) * math.cos(b) ** 0.55 * (q if 0 < j < k else 1), 0.30 + 0.52 * alto * math.sin(b)))
    for j in range(k):
        for i in range(n):
            i2 = (i + 1) % n
            f.append([j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i])
    a, b = mat(col), materiale("piumone_chiaro", "#B78CC4")
    c.aggiungi(v, [fa for q, fa in enumerate(f) if (q // n + q) % 2], a, M=M)
    c.aggiungi(v, [fa for q, fa in enumerate(f) if not (q // n + q) % 2], b, M=M, contorno=False)


def porta(stato="chiusa", simbolo=None):
    """Porta di noce con nicchia, lesene e ventaglio d'oro; con un simbolo mette anche la targa."""
    c = Costruttore()
    no, oro, nc = mat("noce"), mat("oro", 0.45, 0.1), mat("noce_chiaro")
    L, H, P = PORTA_L, PORTA_H, PORTA_P
    # lesene, architrave, soglia
    for s in (-1, 1):
        c.aggiungi(*blocco(0.10, 0.16, H + 0.02, 0.015), no, M=T((s * (L / 2 + 0.055), 0.0, H / 2)))
        c.aggiungi(*blocco(0.035, 0.02, H - 0.1, 0.005), oro, M=T((s * (L / 2 + 0.055), -0.085, H / 2)), contorno=False)
        c.aggiungi(*blocco(0.13, 0.19, 0.12, 0.015), oro, M=T((s * (L / 2 + 0.055), 0.0, 0.06)))
    c.aggiungi(*blocco(L + 0.26, 0.19, 0.08, 0.015), oro, M=T((0, 0, H + 0.04)))
    c.aggiungi(*blocco(L, 0.18, 0.025, 0.006), nc, M=T((0, 0, 0.0125)))
    # ventaglio: spicchi alternati su un fondo scuro
    cx, cz, R = 0.0, H + 0.08, 0.52
    semi = [(R * math.cos(rad(a)), cz + R * 0.86 * math.sin(rad(a))) for a in range(0, 181, 15)]
    c.aggiungi(*prisma(semi[::-1], 0.12), no)
    for k in range(9):
        a0, a1 = 180 * (k + 0.10) / 9, 180 * (k + 0.90) / 9
        pti = [(q * R * math.cos(rad(a)), cz + q * R * 0.86 * math.sin(rad(a))) for q, a in ((0.42, a0), (0.93, a0), (1.03, (a0 + a1) / 2), (0.93, a1), (0.42, a1))]
        c.aggiungi(*prisma(pti[::-1], 0.03), oro if k % 2 == 0 else mat("ambra"), M=T((0, -0.07, 0)), contorno=False)
    if simbolo:
        c.unisci(targa(simbolo, 0.235), M=T((0, -0.13, cz + 0.17)) @ Rx(58))
    # nicchia: fondo, fianchi e soffitto; calda se la porta è aperta
    chiusa = stato == "chiusa"
    lu = mat("noce") if chiusa else materiale("stanza_luce", "ambra", rough=1.0, emis=1.1)
    fi = mat("noce") if chiusa else materiale("stanza_fianco", "#D98F4A", rough=1.0, emis=0.6)
    c.aggiungi(*scatola(L + 0.04, 0.04, H), lu, M=T((0, P, H / 2)))
    for s in (-1, 1):
        c.aggiungi(*scatola(0.04, P, H), fi, M=T((s * (L / 2 + 0.02), P / 2, H / 2)))
    c.aggiungi(*scatola(L + 0.08, P, 0.04), no, M=T((0, P / 2, H + 0.0)))
    c.aggiungi(*scatola(L, P, 0.02), lu, M=T((0, P / 2, 0.01)), contorno=False)
    # battenti con le specchiature a raggi
    for s in (-1, 1):
        g = 0 if chiusa else 97
        Ma = T((s * L / 2, 0.02, 0.02)) @ Rz(-s * g)
        w = L / 2 - 0.006
        c.aggiungi(*blocco(w, 0.05, H - 0.04, 0.008), no if not chiusa else materiale("battente", "#5E3535"), M=Ma @ T((-s * w / 2, 0, H / 2 - 0.02)))
        for z0, z1 in ((0.12, 0.66), (0.80, 1.44)):
            zc, hz = (z0 + z1) / 2, z1 - z0
            c.aggiungi(*blocco(w * 0.70, 0.02, hz, 0.012), nc, M=Ma @ T((-s * w / 2, -0.026, zc)), contorno=False)
            c.aggiungi(*blocco(w * 0.44, 0.02, hz * 0.72, 0.012), no, M=Ma @ T((-s * w / 2, -0.034, zc)), contorno=False)
        c.aggiungi(*ico(1, 0.040), oro, M=Ma @ T((-s * (w - 0.055), -0.065, 0.73)))
    if stato == "aperta":                       # il letto rifatto, basso
        _piumone(c, T((0, 0.05, 0)), "malva", 0.16)
    elif stato == "occupata":
        _piumone(c, T((0, 0.02, 0)), "malva", 1.05)
        for x in (-0.13, 0.13):                 # la punta dei piedi sotto la coperta
            c.aggiungi(*ico(1, 0.085), mat("malva"), M=T((x, -0.12, 0.66)) @ Sc(0.9, 0.8, 1.2))
    return c.contorna(0.014)


def ascensore(aperto=False):
    """Porta dell'ascensore con le ante a freccia, freccette di chiamata; larga 1,25, alta 1,95."""
    c = Costruttore()
    oro, pe, no = mat("oro", 0.45, 0.1), mat("petrolio"), mat("noce")
    L, H = 0.96, 1.62
    for s in (-1, 1):
        c.aggiungi(*blocco(0.14, 0.16, H + 0.06, 0.015), no, M=T((s * (L / 2 + 0.07), 0, (H + 0.06) / 2)))
        c.aggiungi(*blocco(0.04, 0.02, H - 0.1, 0.005), oro, M=T((s * (L / 2 + 0.07), -0.085, H / 2)), contorno=False)
        ap = 0.30 if aperto else 0.0
        w = L / 2 - 0.004
        ww = w - ap                             # l'anta aperta rientra nel fianco: se ne vede un pezzo
        xc = s * (L / 2 - ww / 2)
        c.aggiungi(*blocco(ww, 0.05, H - 0.02, 0.006), pe, M=T((xc, 0.03, H / 2)))
        for z in (0.30, 0.66, 1.02, 1.38):      # le freccie a V
            x0, x1 = s * (L / 2 - ww + 0.02), s * (L / 2 - 0.02)
            alt = 0.20 * (ww / w)
            c.aggiungi(*prisma([(x0, z), (x1, z - alt), (x1, z - alt + 0.055), (x0, z + 0.055)][:: 1 if s > 0 else -1], 0.02), oro, M=T((0, -0.002, 0)), contorno=False)
    # frontone a gradoni con la lancetta dei piani
    for i, (l, z) in enumerate(((1.28, 0.0), (0.98, 0.09), (0.66, 0.18))):
        c.aggiungi(*blocco(l, 0.17 - 0.02 * i, 0.10, 0.012), no if i % 2 else pe, M=T((0, 0, H + 0.10 + z)))
    qu = [(0.20 * math.cos(rad(a)), H + 0.10 + 0.20 * math.sin(rad(a))) for a in range(0, 181, 20)]
    c.aggiungi(*prisma(qu[::-1], 0.03), mat("avorio"), M=T((0, -0.09, 0)))
    c.aggiungi(*asta((0, -0.115, H + 0.11), (0.09, -0.115, H + 0.25), 0.012, 4), mat("rosso"), contorno=False)
    if aperto:
        c.aggiungi(*scatola(L, 0.04, H), materiale("stanza_luce", "ambra", rough=1.0, emis=1.1), M=T((0, 0.55, H / 2)))
        for s in (-1, 1):
            c.aggiungi(*scatola(0.04, 0.5, H), materiale("stanza_fianco", "#D98F4A", rough=1.0, emis=0.6), M=T((s * (L / 2 - 0.01), 0.30, H / 2)))
        c.aggiungi(*scatola(L, 0.5, 0.02), mat("bordeaux"), M=T((0, 0.30, 0.01)), contorno=False)
        c.aggiungi(*scatola(L, 0.5, 0.03), no, M=T((0, 0.30, H)))
        c.aggiungi(*tubo([(-0.38, 0.48, 0.85), (0.38, 0.48, 0.85)], 0.022, 6), oro)
    else:
        c.aggiungi(*scatola(0.012, 0.02, H - 0.04), mat("nero"), M=T((0, 0.002, H / 2)), contorno=False)
    return c.contorna(0.014)


# ---------------------------------------------------------------------------
# OGGETTI
# ---------------------------------------------------------------------------
def lampadario(posa="normale"):
    """Lampadario a gocce, largo 1,4. Origine sotto la goccia più bassa; il gancio è in cima, a 1,25.
    piegato: tutto inclinato, con il braccio di destra che cede sotto il peso dell'ospite."""
    c = Costruttore()
    oro, ve = mat("oro", 0.35, 0.2), materiale("cristallo", "#FFE9C4", 0.15, emis=0.08)
    fi = materiale("fiamma", "#FFD27A", emis=1.6)
    k = 1.0 if posa == "piegato" else 0.0
    c.aggiungi(*tubo([(0, 0, 1.05), (0, 0, 0.72), (0, 0, 0.42)], [0.022, 0.05, 0.075], 8), oro)
    c.aggiungi(*tornio([(0.30, 0), (0.34, 0.10), (0.42, 0.15), (0.48, 0.06)], 10), oro)
    n = 8
    # corona larga e corona piccola con le gocce appese
    for R, z, g, m in ((0.60, 0.40, 16, 0.135), (0.27, 0.80, 8, 0.10)):
        def p(a, dr=0.0, dz=0.0):
            x, y = (R + dr) * math.cos(a), (R + dr) * math.sin(a)
            giu = k * 0.20 * max(0.0, x / 0.6) ** 2
            return Vector((x, y, z + dz - giu))
        c.aggiungi(*tubo([p(2 * math.pi * i / 16) for i in range(17)], 0.021, 5), oro)
        for i in range(g):
            a = 2 * math.pi * (i + 0.5) / g
            q = p(a)
            c.aggiungi(*tornio([(-m * 1.7, 0), (-m * 1.1, m * 0.46), (-m * 0.3, 0.008)], 6), ve, M=T((q.x, q.y, q.z - 0.02)), contorno=False)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a), math.sin(a)
        giu = k * 0.20 * max(0.0, x) ** 2
        c.aggiungi(*tubo([(0.06 * x, 0.06 * y, 0.46), (0.32 * x, 0.32 * y, 0.30 - giu * 0.3), (0.60 * x, 0.60 * y, 0.40 - giu)], 0.013, 4), oro)
        M = T((0.64 * x, 0.64 * y, 0.42 - giu)) @ Ry(k * 25 * max(0.0, x))
        c.aggiungi(*tornio([(0, 0.03), (0.02, 0.062), (0.035, 0.03)], 8), oro, M=M, contorno=False)
        c.aggiungi(*cilindro(8, 0.022, None, 0.11), mat("avorio"), M=M @ T((0, 0, 0.09)))
        c.aggiungi(*tornio([(0, 0.014), (0.04, 0.038), (0.13, 0)], 6), fi, M=M @ T((0, 0, 0.145)), contorno=False)
        for h, k2 in ((0.30, 0.033), (0.55, 0.038), (0.80, 0.043)):   # festoni di cristalli
            e = 0.27 + 0.33 * h
            c.aggiungi(*ico(1, k2), ve, M=T((e * x, e * y, 0.80 - 0.40 * h - 0.07 * math.sin(math.pi * h) - giu * h)), contorno=False)
    # coppa di cristallo, goccia centrale e catena
    c.aggiungi(*tornio([(0.17, 0), (0.20, 0.14), (0.29, 0.27), (0.36, 0.30), (0.40, 0.12), (0.41, 0)], 12), ve)
    c.aggiungi(*tornio([(0.02, 0), (0.09, 0.05), (0.18, 0.012)], 8), ve)
    for i in range(3):
        c.aggiungi(*tubo([(0.035 * math.cos(b) * (1 if i % 2 else 0), 0.035 * math.cos(b) * (0 if i % 2 else 1), 1.07 + 0.075 * i + 0.045 * math.sin(b)) for b in [math.pi * q / 3 for q in range(7)]], 0.012, 4), oro)
    c.contorna(0.012)
    if posa == "piegato":
        c.trasforma(attorno((0, 0, 1.25), Ry(13)))
    return c.trasforma(T((0, 0, -0.02)))


def cloche(c, M):
    ac = mat("acciaio", 0.25, 0.35)
    c.aggiungi(*cilindro(14, 0.21, None, 0.02), ac, M=M @ T((0, 0, 0.01)))
    c.aggiungi(*tornio([(0.02, 0.17), (0.07, 0.165), (0.13, 0.12), (0.165, 0.05), (0.17, 0)], 14), ac, M=M)
    c.aggiungi(*ico(1, 0.028), mat("oro", 0.4), M=M @ T((0, 0, 0.19)))


def carrello():
    """Carrello delle colazioni con le cloche, la caffettiera e la tovaglia."""
    c = Costruttore()
    ot = mat("ottone", 0.4, 0.2)
    for x in (-0.42, 0.42):
        for y in (-0.22, 0.22):
            c.aggiungi(*asta((x, y, 0.08), (x, y, 0.62), 0.018), ot)
            c.aggiungi(*cilindro(10, 0.065, None, 0.035), mat("nero"), M=T((x, y, 0.065)) @ Rx(90))
    c.aggiungi(*blocco(0.92, 0.50, 0.035, 0.01), mat("noce_chiaro"), M=T((0, 0, 0.20)))
    c.aggiungi(*blocco(0.98, 0.56, 0.05, 0.015), mat("bianco"), M=T((0, 0, 0.63)))
    n = 9                                       # orlo smerlato della tovaglia, davanti e di lato
    for k in range(n):
        x = -0.44 + 0.88 * k / (n - 1)
        c.aggiungi(*prisma([(x - 0.055, 0.63), (x - 0.055, 0.50), (x, 0.45), (x + 0.055, 0.50), (x + 0.055, 0.63)], 0.015), mat("avorio" if k % 2 else "cipria"), M=T((0, -0.285, 0)))
    c.aggiungi(*tubo([(0.49, -0.20, 0.62), (0.62, -0.20, 0.80), (0.62, 0.20, 0.80), (0.49, 0.20, 0.62)], 0.020, 6), ot)
    cloche(c, T((-0.24, 0.03, 0.655)))
    cloche(c, T((0.17, 0.10, 0.655)) @ Sc(0.72, 0.72, 0.8))
    c.aggiungi(*tornio([(0, 0.055), (0.05, 0.075), (0.13, 0.045), (0.16, 0.05), (0.18, 0)], 10), mat("petrolio_chiaro"), M=T((0.38, -0.08, 0.655)))
    c.aggiungi(*tubo([(0.31, -0.08, 0.72), (0.26, -0.08, 0.76), (0.24, -0.08, 0.81)], [0.018, 0.014, 0.010], 5), mat("petrolio_chiaro"))
    for x, y in ((0.10, -0.17), (0.24, -0.19)):  # cornetti
        c.aggiungi(*tubo([(x - 0.055, y + 0.03, 0.68), (x, y - 0.01, 0.69), (x + 0.055, y + 0.03, 0.68)], [0.012, 0.034, 0.012], 6), mat("biondo"))
    for x in (-0.2, 0.1):                       # asciugamani sul ripiano sotto
        c.aggiungi(*blocco(0.24, 0.32, 0.12, 0.03), mat("celeste" if x < 0 else "cipria"), M=T((x, 0, 0.28)))
    return c.contorna(0.013)


def palma():
    """Vaso art déco con la palma."""
    c = Costruttore()
    c.aggiungi(*tornio([(0, 0.14), (0.04, 0.17), (0.28, 0.23), (0.33, 0.23)], 10), mat("petrolio"))
    c.aggiungi(*anello(0.30, 0.238, 0.345, 0.242, 10, sopra=True, sotto=True), mat("ottone", 0.4, 0.2))
    c.aggiungi(*piatto(cerchio(0.20, 10), 0.348), mat("noce"), contorno=False)
    for k in range(5):
        c.aggiungi(*prisma([(-0.022, 0.06), (0.022, 0.06), (0.030, 0.27), (-0.030, 0.27)], 0.012), mat("ottone", 0.4, 0.2), M=Rz(72 * k) @ T((0, -0.205, 0)) @ Rx(14) @ T((0, 0.006, 0)), contorno=False)
    c.aggiungi(*tubo([(0, 0, 0.33), (0.02, 0, 0.55), (0.0, 0, 0.72)], [0.045, 0.035, 0.03], 6), mat("noce_chiaro"))
    for k in range(9):
        a, su = 40 * k + (12 if k % 2 else 0), (0.30 if k % 2 else 0.14)
        lu = 0.46 if k % 2 == 0 else 0.38
        pti = [Vector((0, 0, 0.70)), Vector((lu * 0.35, 0, 0.72 + su)), Vector((lu * 0.75, 0, 0.72 + su * 0.75)), Vector((lu, 0, 0.62 + su * 0.2))]
        v, f = [], []
        for i, (q, w) in enumerate(zip(pti, (0.02, 0.085, 0.075, 0.006))):
            v += [(q.x, -w, q.z - w * 0.5), (q.x, 0, q.z + 0.012), (q.x, w, q.z - w * 0.5), (q.x, 0, q.z - 0.012)]
        for i in range(3):
            for j in range(4):
                o, j2 = i * 4, (j + 1) % 4
                f.append([o + j, o + j2, o + 4 + j2, o + 4 + j])
        f += [[3, 2, 1, 0], [12, 13, 14, 15]]
        bm = bmesh.new()
        vs = [bm.verts.new(q) for q in v]
        for fa in f:
            bm.faces.new([vs[i] for i in fa])
        c.aggiungi(*da_bm(bm), mat("foglia" if k % 2 else "palma"), M=Rz(a))
    return c.contorna(0.007)


def armatura():
    """Armatura del Castello, alta 1,6, appoggiata all'alabarda."""
    c = Costruttore()
    ac, sc, ot = mat("acciaio", 0.35, 0.35), mat("acciaio_scuro", 0.4, 0.3), mat("ottone", 0.4, 0.2)
    c.aggiungi(*blocco(0.60, 0.46, 0.10, 0.02), mat("noce"), M=T((0, 0, 0.05)))
    for s in (-1, 1):
        c.aggiungi(*blocco(0.12, 0.24, 0.08, 0.03), sc, M=T((s * 0.11, -0.04, 0.14)))
        c.aggiungi(*tubo([(s * 0.11, 0, 0.16), (s * 0.11, 0, 0.42)], [0.055, 0.070], 8), ac)
        c.aggiungi(*ico(1, 0.075), ot, M=T((s * 0.11, -0.02, 0.44)))
        c.aggiungi(*tubo([(s * 0.11, 0, 0.46), (s * 0.10, 0, 0.72)], [0.070, 0.090], 8), ac)
        c.aggiungi(*sfera(8, 6, 0.125), ac, M=T((s * 0.25, 0, 1.12)) @ Sc(1, 1, 0.8))
        g, m = Vector((s * 0.33, -0.02, 0.88)), Vector((s * (0.27 if s < 0 else 0.34), -0.16, 0.78))
        c.aggiungi(*tubo([(s * 0.26, 0, 1.08), g], [0.06, 0.055], 8), sc)
        c.aggiungi(*tubo([g, m], [0.058, 0.050], 8), ac)
        c.aggiungi(*ico(1, 0.062), sc, M=T(m))
    c.aggiungi(*tornio([(0.68, 0.16), (0.76, 0.17), (0.80, 0.145), (0.98, 0.20), (1.10, 0.19), (1.18, 0.09)], 12), ac, M=Sc(1, 0.82, 1))
    c.aggiungi(*anello(0.755, 0.182, 0.80, 0.165, 12, sotto=True, sopra=True), mat("noce_chiaro"), M=Sc(1, 0.82, 1))
    c.aggiungi(*tornio([(1.16, 0.10), (1.24, 0.125), (1.36, 0.12), (1.45, 0.06), (1.47, 0)], 10), ac)
    c.aggiungi(*prisma([(-0.095, 1.29), (0.095, 1.29), (0.095, 1.335), (-0.095, 1.335)], 0.05), mat("nero"), M=T((0, -0.108, 0)), contorno=False)
    for x in (-0.05, 0, 0.05):
        c.aggiungi(*scatola(0.014, 0.02, 0.05), mat("nero"), M=T((x, -0.121, 1.225)), contorno=False)
    c.aggiungi(*tubo([(0, 0.0, 1.45), (0, 0.03, 1.56), (0, 0.12, 1.60), (0, 0.20, 1.48)], [0.02, 0.05, 0.05, 0.01], 6), mat("rosso"))
    c.aggiungi(*asta((0.36, -0.17, 0.10), (0.36, -0.17, 1.55), 0.018), mat("noce_chiaro"))
    c.aggiungi(*tornio([(1.55, 0.03), (1.74, 0)], 6), sc, M=T((0.36, -0.17, 0)))
    c.aggiungi(*prisma([(0, 1.36), (0.16, 1.30), (0.19, 1.44), (0.16, 1.58), (0, 1.50)], 0.02), sc, M=T((0.36, -0.17, 0)))
    return c.contorna(0.013)


def salvagente():
    """Salvagente del Transatlantico, disteso: anello a spicchi con la cima."""
    c = Costruttore()
    n, l, R, r = 24, 8, 0.30, 0.095
    v = [((R + r * math.cos(2 * math.pi * j / l)) * math.cos(2 * math.pi * i / n), (R + r * math.cos(2 * math.pi * j / l)) * math.sin(2 * math.pi * i / n), r + r * math.sin(2 * math.pi * j / l)) for i in range(n) for j in range(l)]
    f = [[i * l + j, ((i + 1) % n) * l + j, ((i + 1) % n) * l + (j + 1) % l, i * l + (j + 1) % l] for i in range(n) for j in range(l)]
    ross = lambda q: ((q // l) + 1) % 6 < 2
    c.aggiungi(v, [fa for q, fa in enumerate(f) if not ross(q)], mat("bianco"))
    c.aggiungi(v, [fa for q, fa in enumerate(f) if ross(q)], mat("rosso"))
    for k in range(4):
        a = [rad(90 * k + g) for g in (0, 22, 45, 68, 90)]
        c.aggiungi(*tubo([((R + r + d) * math.cos(q), (R + r + d) * math.sin(q), r) for q, d in zip(a, (0.0, 0.045, 0.06, 0.045, 0.0))], 0.014, 5), mat("biondo"))
    return c.contorna(0.012)


def spia(accesa=False):
    """Una spia del quadro, distesa."""
    c = Costruttore()
    c.aggiungi(*cilindro(12, 0.085, None, 0.03), mat("oro", 0.45), M=T((0, 0, 0.015)))
    c.aggiungi(*tornio([(0.03, 0.064), (0.06, 0.052), (0.078, 0)], 10), materiale("spia_accesa", "spia_accesa", 0.4, emis=1.6) if accesa else mat("spia_spenta", 0.3), contorno=False)
    return c.contorna(0.010)


def quadro_portiere(accese=0):
    """Quadro del portiere di notte: tavoletta di noce, cinque spie, campanello e chiavi. In piedi."""
    c = Costruttore()
    cont = [(-0.62, 0), (0.62, 0), (0.62, 0.52), (0.42, 0.52), (0.42, 0.62), (0.20, 0.62), (0.20, 0.70), (-0.20, 0.70), (-0.20, 0.62), (-0.42, 0.62), (-0.42, 0.52), (-0.62, 0.52)]
    c.aggiungi(*prisma(cont, 0.09), mat("noce"))
    c.aggiungi(*prisma([(x * 0.94, 0.02 + z * 0.94) for x, z in cont], 0.02), mat("oro", 0.45), M=T((0, -0.045, 0)), contorno=False)
    c.aggiungi(*prisma([(x * 0.90, 0.034 + z * 0.90) for x, z in cont], 0.02), materiale("battente", "#5E3535"), M=T((0, -0.053, 0)), contorno=False)
    for i in range(5):
        c.unisci(spia(i < accese), M=T((-0.46 + 0.23 * i, -0.062, 0.37)) @ Rx(90) @ Sc(1.12, 1.12, 1))
        x = -0.46 + 0.23 * i                    # chiavi con il pomello colorato
        c.aggiungi(*ico(1, 0.018), mat("oro", 0.4), M=T((x, -0.075, 0.235)), contorno=False)
        c.aggiungi(*asta((x, -0.078, 0.23), (x, -0.078, 0.13), 0.010, 5), mat("ottone", 0.4), contorno=False)
        c.aggiungi(*tornio([(0, 0), (0.02, 0.030), (0.06, 0.022), (0.065, 0)], 8), mat(("blu", "rosso", "palma", "malva", "cipria")[i]), M=T((x, -0.085, 0.07)), contorno=False)
    c.aggiungi(*tornio([(0, 0.075), (0.02, 0.07), (0.055, 0.035), (0.06, 0)], 10), mat("oro", 0.35), M=T((0, -0.055, 0.585)) @ Rx(90))
    return c.contorna(0.013)


def orologio():
    """Orologio tondo da parete, in piedi: le tre meno dieci."""
    c = Costruttore()
    R = 0.26
    M = T((0, 0, R + 0.02)) @ Rx(90)
    for k in range(12):
        a = 30 * k
        c.aggiungi(*prisma([(-0.02, R * 0.9), (0.02, R * 0.9), (0, R * 1.22)], 0.03), mat("oro", 0.45), M=T((0, 0, R + 0.02)) @ Ry(a), contorno=False)
    c.aggiungi(*cilindro(20, R, None, 0.07), mat("noce"), M=M @ T((0, 0, 0.0)))
    c.aggiungi(*cilindro(20, R * 0.90, None, 0.02), mat("oro", 0.45), M=M @ T((0, 0, 0.035)), contorno=False)
    c.aggiungi(*cilindro(20, R * 0.80, None, 0.02), mat("avorio"), M=M @ T((0, 0, 0.042)), contorno=False)
    for k in range(12):
        c.aggiungi(*scatola(0.016, 0.045 if k % 3 == 0 else 0.022, 0.01), mat("noce"), M=M @ Rz(30 * k) @ T((0, R * 0.68, 0.054)), contorno=False)
    for a, l, w in ((-85, 0.105, 0.024), (60, 0.155, 0.016)):
        c.aggiungi(*scatola(w, l, 0.01), mat("nero"), M=M @ Rz(-a) @ T((0, l * 0.42, 0.058)), contorno=False)
    c.aggiungi(*ico(1, 0.018), mat("rosso"), M=M @ T((0, 0, 0.06)), contorno=False)
    return base(c.contorna(0.013))


def conchiglia(accesa=True):
    """Applique a conchiglia, da parete: la base è a quota zero, il muro è y = 0."""
    c = Costruttore()
    lu = materiale("applique", "ambra", rough=0.8, emis=0.55) if accesa else mat("avorio")
    l2 = materiale("applique_costola", "#FFDDA0", rough=0.8, emis=0.75) if accesa else mat("grigio")
    n = 8
    for k in range(n):
        a0, a1 = rad(10 + 160 * k / n), rad(10 + 160 * (k + 1) / n)
        am = (a0 + a1) / 2
        def p(q, a, y):
            return (q * math.cos(a), y, 0.05 + q * math.sin(a))
        v = [p(0.03, a0, 0), p(0.03, a1, 0), p(0.17, a0, -0.05), p(0.17, a1, -0.05), p(0.23, am, -0.035), p(0.05, am, -0.09), p(0.17, am, -0.10),
             p(0.17, a0, 0.0), p(0.17, a1, 0.0), p(0.23, am, 0.0)]
        c.aggiungi(v, [[0, 2, 6, 5], [5, 6, 3, 1], [2, 4, 6], [6, 4, 3], [0, 5, 1], [2, 7, 9, 4], [4, 9, 8, 3]], lu if k % 2 else l2, contorno=False)
        c.aggiungi(v, [[0, 7, 2], [1, 3, 8]], lu, contorno=False)
    c.aggiungi(*tornio([(0, 0), (0.02, 0.045), (0.06, 0.06), (0.09, 0.03)], 8), mat("ottone", 0.4, 0.2), M=T((0, -0.03, -0.01)))
    return c.contorna(0.010)


# ---------------------------------------------------------------------------
# TAPPETI: un rettangolo da deformare, motivo a ventagli tenue, bordo d'oro
# ---------------------------------------------------------------------------
TAPPETI = {   # fondo, ventagli, chiaro (sulla cresta), rovescio
    "rosso": ("rosso", "#B0334A", "#DB6A74", "bordeaux"),
    "verde": ("palma", "#3B7A66", "#62AE93", "#1F4B3C"),
    "blu": ("blu", "#34467F", "#5F78BC", "#1A2750"),
    "oro": ("oro_spento", "#BE9A57", "#E6CB92", "#7E6230"),
}
ALTEZZE_ONDA = {1: 0.20, 2: 0.36, 3: 0.52, 4: 0.68}      # bassa, media, alta, sommata (metri)
ALTEZZE_LEMBO = {1: 0.42, 2: 0.88, 3: 1.44}              # il bordo alle tre tacche, come le mani di Ambrogio


def onda(altezza, y0=0.0, lungo=1.30):
    """Quota del tappeto per un'onda con la cresta in y0 (il davanti è più ripido della coda)."""
    h = ALTEZZE_ONDA.get(altezza, altezza)

    def q(x, y):
        d = (y - y0) / (lungo * (0.42 if y > y0 else 0.58))
        return h * (0.5 + 0.5 * math.cos(math.pi * d)) if abs(d) < 1 else 0.0
    return q


def lembo(altezza, lungo=1.15):
    """Quota del bordo tenuto da Ambrogio: alto al centro, dove lo stringono le mani, e molle ai lati."""
    h = ALTEZZE_LEMBO.get(altezza, altezza)

    def q(x, y):
        if y > lungo:
            return 0.0
        d = max(y, 0) / lungo
        lato = max(0.0, abs(x) - 0.45) / (LARGO / 2 - 0.45)
        return h * (1 - d) ** 1.7 * (1 - 0.72 * lato ** 1.5)
    return q


def mescola(a, b, k):
    """Colore esadecimale a metà strada fra due (k = 0 il primo, 1 il secondo)."""
    a, b = (COL.get(q, q).lstrip("#") for q in (a, b))
    return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k) for i in (0, 2, 4))


def tappeto(stile="rosso", lunghezza=2 * FILA, quota=None, y0=0.0, bordo_vicino=False, cresta=None):
    """Striscia di tappeto da y0 a y0 + lunghezza. quota(x, y) la deforma; cresta = altezza dell'onda:
    il tappeto si schiarisce salendo e la cima diventa dorata."""
    c = Costruttore()
    fondo_, vent, chiaro, sotto = TAPPETI[stile]
    mf, mv, mc, ms = mat(fondo_, 0.95), materiale("ventaglio_" + stile, vent, 0.95), materiale("chiaro_" + stile, chiaro, 0.9), materiale("rovescio_" + stile, sotto, 0.95)
    # salendo sull'onda il colore passa per gradi dal fondo al chiaro
    gradi_ = [mf] + [materiale("grado%d_%s" % (k, stile), mescola(fondo_, chiaro, k / 6), 0.92) for k in range(1, 6)] + [mc]
    oro = mat("oro", 0.6)
    q = quota or (lambda x, y: 0.0)
    S = 0.03
    passo = 0.045 if quota else lunghezza
    ny = max(1, round(lunghezza / passo))
    W = LARGO / 2
    xs = [-W, -W + 0.09, -W + 0.15, -W + 0.18] + ([-1.1, -0.8, -0.45, -0.2, 0.2, 0.45, 0.8, 1.1] if quota else []) + [W - 0.18, W - 0.15, W - 0.09, W]
    nx = len(xs)
    ys = [y0 + lunghezza * j / ny for j in range(ny + 1)]
    v = [(x, y, q(x, y) + S) for y in ys for x in xs] + [(x, y, q(x, y)) for y in ys for x in xs]
    o = nx * (ny + 1)
    h = ALTEZZE_ONDA.get(cresta, cresta) if cresta else None
    gr = {}
    for j in range(ny):
        for i in range(nx - 1):
            a = j * nx + i
            m = oro if i in (0, 2, nx - 2, nx - 4) else mf
            if h and m is mf:
                z = sum(q((xs[i] + xs[i + 1]) / 2, yy) for yy in (ys[j], ys[j + 1])) / 2 / h
                m = oro if z > 0.93 else gradi_[min(6, int(7 * max(0.0, z - 0.10) / 0.83))]
            if bordo_vicino and quota and j < 2:
                m = oro
            gr.setdefault(m.name, (m, []))[1].append([a, a + 1, a + nx + 1, a + nx])
    for m, f in gr.values():
        c.aggiungi(v, f, m, contorno=False)
    # spessore e rovescio
    f = [[o + j * nx + i + nx, o + j * nx + i + nx + 1, o + j * nx + i + 1, o + j * nx + i] for j in range(ny) for i in range(nx - 1)] if quota else [[o, o + ny * nx, o + ny * nx + nx - 1, o + nx - 1]]
    c.aggiungi(v, f, ms, contorno=False)
    f = []
    for j in range(ny):
        a, b = j * nx, j * nx + nx - 1
        f += [[a, a + nx, o + a + nx, o + a], [b + nx, b, o + b, o + b + nx]]
    for i in range(nx - 1):
        f.append([i + 1, i, o + i, o + i + 1])
        a = ny * nx + i
        f.append([a, a + 1, o + a + 1, o + a])
    c.aggiungi(v, f, oro, contorno=False)
    if bordo_vicino and not quota:              # orlo d'oro del capo del tappeto
        c.aggiungi(*scatola(LARGO, 0.09, 0.012), oro, M=T((0, y0 + 0.045, S + 0.003)), contorno=False)
    # ventagli: semicerchi di petali a file sfalsate, in passo con la fila (si ripetono senza stacchi)
    dy, dx, R = FILA / 3, 0.70, 0.36
    v, f = [], []
    j0, j1 = math.floor(y0 / dy) - 1, math.ceil((y0 + lunghezza) / dy) + 1
    for j in range(j0, j1):
        for i in range(-3, 4):
            cx, cy = i * dx + (dx / 2 if j % 2 else 0), j * dy + 0.03
            if abs(cx) > W - 0.18 - R * 0.9:
                continue
            for k in range(5):
                a0, a1 = rad(14 + 152 * (k + 0.12) / 5), rad(14 + 152 * (k + 0.88) / 5)
                giri = [(0.10, a0, a1), (0.18, a0, a1), (0.27, a0, a1), (0.33, a0 * 0.75 + a1 * 0.25, a0 * 0.25 + a1 * 0.75)]
                for (r0, a, b), (r1, a2, b2) in zip(giri, giri[1:]):
                    pti = [(cx + r0 * math.cos(b), cy + r0 * math.sin(b)), (cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a2), cy + r1 * math.sin(a2)), (cx + r1 * math.cos(b2), cy + r1 * math.sin(b2))]
                    if min(p[1] for p in pti) < y0 + (0.09 if bordo_vicino else 0) or max(p[1] for p in pti) > y0 + lunghezza:
                        continue
                    if h and max(q(px, py) for px, py in pti) / h > 0.20:
                        continue
                    n = len(v)
                    v += [(px, py, q(px, py) + S + (0.013 if quota else 0.004)) for px, py in pti]
                    f.append([n, n + 1, n + 2, n + 3])
    c.aggiungi(v, f, mv, contorno=False)
    return c


# ---------------------------------------------------------------------------
# CORRIDOI: pareti a zigzag (ogni porta guarda verso la camera), pavimenti, fondo
# ---------------------------------------------------------------------------
ALI = {
    "corridoio": dict(muro="#3A2530", muro2="#472E3A", zocc="noce", scacchi=("#2E1F27", "#3B2932")),
    "terme": dict(muro="#2B555A", muro2="#3A6C6F", zocc="petrolio", scacchi=("#2C4F54", "#3D6769")),
    "transatlantico": dict(muro="#2A3560", muro2="#36447A", zocc="noce_chiaro", scacchi=("#4A3230", "#573B37")),
    "castello": dict(muro="#4C4652", muro2="#5B5562", zocc="#3A3540", scacchi=("#35303A", "#423C48")),
}
X_MURO, GIRO = 2.20, 32                         # dove sta il centro delle porte, di quanto guardano verso il centro
MODULO = 2 * FILA


def posto_porta(fila, lato):
    """Matrice della porta accanto a una fila (la fila 0 è la più vicina ad Ambrogio)."""
    return T((lato * X_MURO, FILA * (fila + 0.5) - 0.05, 0)) @ Rz(-lato * GIRO)


def y_fila(fila):
    """Centro della fila sul tappeto."""
    return FILA * (fila + 0.5)


def pannello(stile="corridoio", largo=1.10):
    """Tratto di parete largo quanto una porta: boiserie, applique a conchiglia e il tocco dell'ala."""
    c = Costruttore()
    s = ALI[stile]
    m1, m2, zo = materiale("muro_" + stile, s["muro"], 0.95), materiale("muro2_" + stile, s["muro2"], 0.95), mat(s["zocc"]) if s["zocc"] in COL else materiale("zocc_" + stile, s["zocc"])
    ot = mat("ottone", 0.5, 0.1)
    H = 1.28
    c.aggiungi(*blocco(largo, 0.10, H, 0.01), m1, M=T((0, 0.05, H / 2)))
    c.aggiungi(*blocco(largo + 0.02, 0.15, 0.05, 0.01), zo, M=T((0, 0.05, H + 0.015)))
    if stile == "castello":                     # conci di pietra sfalsati
        for j in range(5):
            for i in range(4):
                x = -largo / 2 + (i + (0.0 if j % 2 else 0.5)) * largo / 3.0
                a, b = max(x - largo / 6 + 0.012, -largo / 2 + 0.01), min(x + largo / 6 - 0.012, largo / 2 - 0.01)
                if b - a > 0.05:
                    c.aggiungi(*blocco(b - a, 0.03, H / 5 - 0.024, 0.01), m2 if (i + j) % 3 else m1, M=T(((a + b) / 2, 0.0, H / 5 * (j + 0.5))), contorno=False)
    elif stile == "terme":                      # piastrelle
        n, k = 7, 8
        for j in range(k):
            for i in range(n):
                m = mat("celeste") if j == k - 2 and i % 2 else m2 if (i + j) % 2 else materiale("piastrella", "#4C8484", 0.35)
                c.aggiungi(*scatola(largo / n - 0.018, 0.02, H / k - 0.018), m, M=T((-largo / 2 + largo * (i + 0.5) / n, -0.004, H * (j + 0.5) / k)), contorno=False)
    else:
        c.aggiungi(*blocco(largo, 0.05, 0.10, 0.01), zo, M=T((0, -0.01, 0.05)))
        c.aggiungi(*scatola(largo, 0.03, 0.025), ot, M=T((0, -0.01, 0.60)), contorno=False)
        for i in range(3):                      # specchiature della boiserie
            x = largo * (i - 1) / 3
            c.aggiungi(*blocco(largo / 3 - 0.06, 0.03, 0.40, 0.012), zo, M=T((x, -0.006, 0.35)), contorno=False)
    if stile == "transatlantico":               # oblò sul mare di notte, salvagente sotto no: è un pezzo a parte
        for x in (-0.36, 0.36):
            M = T((x, 0.0, 0.90)) @ Rx(90)
            c.aggiungi(*cilindro(14, 0.155, None, 0.05), ot, M=M)
            c.aggiungi(*cilindro(14, 0.115, None, 0.02), materiale("vetro_notte", "#4E7FB8", 0.2, emis=0.25), M=M @ T((0, 0, 0.022)), contorno=False)
            c.aggiungi(*prisma([(-0.105, -0.045), (0.105, -0.045), (0.108, 0.0), (0.05, 0.02), (0, 0), (-0.05, 0.02), (-0.108, 0)], 0.012), mat("celeste_scuro"), M=T((x, -0.034, 0.90)), contorno=False)
    if stile == "castello":                     # stendardi ai lati della lampada
        for x, col in ((-0.37, "bordeaux"), (0.37, "petrolio")):
            c.aggiungi(*prisma([(x - 0.115, 1.18), (x - 0.115, 0.42), (x, 0.52), (x + 0.115, 0.42), (x + 0.115, 1.18)][::-1], 0.02), mat(col), M=T((0, -0.045, 0)))
            c.aggiungi(*asta((x - 0.15, -0.05, 1.18), (x + 0.15, -0.05, 1.18), 0.016, 5), ot)
            c.aggiungi(*prisma([(x, 0.70), (x + 0.06, 0.80), (x, 0.90), (x - 0.06, 0.80)], 0.01), mat("oro", 0.5), M=T((0, -0.06, 0)), contorno=False)
    c.contorna(0.012)
    c.unisci(conchiglia(), M=T((0, -0.025 if stile == "castello" else -0.005, 0.80)))
    return c


def parete(stile="corridoio", lato=-1, porte=(True, False)):
    """Striscia ripetibile lunga due file. Dove porte[i] è vero resta il posto per porta(...), messa con
    posto_porta(i, lato); altrove c'è un pannello con l'applique. lato -1 = sinistra, 1 = destra."""
    c = Costruttore()
    s = ALI[stile]
    zo = mat(s["zocc"]) if s["zocc"] in COL else materiale("zocc_" + stile, s["zocc"])
    c.aggiungi(*scatola(1.34, MODULO, 0.02), materiale("dietro_" + stile, "nero", 1.0), M=T((lato * (1.72 + 0.67), MODULO / 2, -0.016)), contorno=False)
    for i in range(len(porte)):
        M = posto_porta(i, lato)
        if not porte[i]:
            c.unisci(pannello(stile), M=M)
        # zoccolo basso che chiude lo zigzag dietro ogni tratto
        a = M @ Vector((-lato * 0.56, 0.05, 0))
        b = posto_porta(i + 1, lato) @ Vector((lato * 0.56, 0.05, 0))
        d = b - a
        c.aggiungi(*blocco(d.length, 0.06, 0.10, 0.01), zo, M=T(((a.x + b.x) / 2, (a.y + b.y) / 2, 0.05)) @ Rz(math.degrees(math.atan2(d.y, d.x))), contorno=False)
    return c


def pavimento(stile="corridoio", lunghezza=MODULO, largo=5.4):
    """Pavimento a scacchi appena visibile (Transatlantico: doghe del ponte)."""
    c = Costruttore()
    a, b = (materiale("scacco%d_%s" % (i, stile), col, 0.6) for i, col in enumerate(ALI[stile]["scacchi"]))
    if stile == "transatlantico":
        n, k = round(largo / 0.18), 2
    else:
        n, k = round(largo / 0.45), round(lunghezza / 0.45)
    sx, sy = largo / n, lunghezza / k
    for j in range(k):
        for i in range(n):
            x, y = -largo / 2 + sx * i, sy * j
            c.aggiungi(*quad((x, y, 0), (x + sx, y, 0), (x + sx, y + sy, 0), (x, y + sy, 0)), a if (i + j) % 2 else b, contorno=False)
    return c


def fondo(stile="corridoio", aperto=False):
    """Fondo del corridoio, da y = 0: ascensore a sinistra, orologio, pianerottolo e scale che scendono
    a destra (dove rotola chi supera l'ultima fila)."""
    c = Costruttore()
    s = ALI[stile]
    m1, m2 = materiale("muro_" + stile, s["muro"], 0.95), materiale("muro2_" + stile, s["muro2"], 0.95)
    zo = mat(s["zocc"]) if s["zocc"] in COL else materiale("zocc_" + stile, s["zocc"])
    a, b = (materiale("scacco%d_%s" % (i, stile), col, 0.6) for i, col in enumerate(s["scacchi"]))
    ot, H, Y = mat("ottone", 0.5, 0.1), 2.15, 0.90
    for j in range(2):                          # pianerottolo
        for i in range(12):
            x = -2.7 + 0.45 * i
            c.aggiungi(*scatola(0.45, 0.45, 0.04), a if (i + j) % 2 else b, M=T((x + 0.225, 0.225 + 0.45 * j, -0.02)), contorno=False)
    # muro di sinistra, con il vano dell'ascensore
    xa = -0.95
    for x0, x1, z0, z1 in ((-2.7, xa - 0.60, 0, H), (xa + 0.60, 0.42, 0, H), (xa - 0.60, xa + 0.60, 1.75, H)):
        c.aggiungi(*blocco(x1 - x0, 0.12, z1 - z0, 0.01), m1, M=T(((x0 + x1) / 2, Y + 0.06, (z0 + z1) / 2)))
    c.aggiungi(*blocco(3.14, 0.18, 0.06, 0.01), zo, M=T((-1.14, Y + 0.05, H + 0.02)))
    for x0, x1 in ((-2.7, xa - 0.66), (xa + 0.66, 0.42)):
        c.aggiungi(*blocco(x1 - x0, 0.05, 0.62, 0.01), zo, M=T(((x0 + x1) / 2, Y - 0.01, 0.31)))
        c.aggiungi(*scatola(x1 - x0, 0.07, 0.025), ot, M=T(((x0 + x1) / 2, Y - 0.01, 0.63)), contorno=False)
    # scale che scendono, muro di fondo e ringhiera
    n = 6
    for i in range(n):
        z = -0.15 * (i + 1)
        c.aggiungi(*scatola(1.96, 0.27, 0.10), mat("noce_chiaro") if i % 2 == 0 else mat("noce"), M=T((1.44, Y + 0.27 * (i + 0.5), z - 0.05)), contorno=False)
        c.aggiungi(*scatola(1.96, 0.035, 0.02), ot, M=T((1.44, Y + 0.27 * i + 0.02, z + 0.006)), contorno=False)
        c.aggiungi(*scatola(1.10, 0.272, 0.02), mat("rosso"), M=T((1.44, Y + 0.27 * (i + 0.5), z + 0.004)), contorno=False)
    c.aggiungi(*scatola(1.96, 0.03, 0.17), mat("noce"), M=T((1.44, Y - 0.012, -0.10)), contorno=False)
    yf = Y + 0.27 * n
    c.aggiungi(*blocco(2.1, 0.10, H + 1.0, 0.01), m2, M=T((1.44, yf + 0.05, (H - 1.0) / 2)))
    for x in (0.42, 2.47):
        c.aggiungi(*blocco(0.09, yf - Y, H + 1.0 - 0.6 * (x > 1), 0.01), m1, M=T((x, (Y + yf) / 2 + 0.06, (H - 1.0) / 2 - 0.3 * (x > 1))))
        c.aggiungi(*tubo([(x + (0.10 if x < 1 else -0.10), Y - 0.02, 0.86), (x + (0.10 if x < 1 else -0.10), yf - 0.1, 0.0)], 0.028, 6), ot)
        c.aggiungi(*asta((x + (0.10 if x < 1 else -0.10), Y - 0.02, 0.0), (x + (0.10 if x < 1 else -0.10), Y - 0.02, 0.90), 0.03), ot)
    c.contorna(0.013)
    c.unisci(ascensore(aperto), M=T((xa, Y - 0.02, 0)))
    c.unisci(orologio(), M=T((0.045, Y - 0.05, 1.18)))
    return c


# ---------------------------------------------------------------------------
# Elenchi per l'esportazione
# ---------------------------------------------------------------------------
def _lembo_glb(k):
    return lambda: tappeto("rosso", FILA, lembo(k), bordo_vicino=True)


def _onda_glb(k):
    return lambda: tappeto("rosso", 1.35, onda(k, 0.75), cresta=k)


PEZZI = {
    **{"porta-" + s: (lambda s=s: porta(s)) for s in STATI_PORTA},
    **{"targa-" + s: (lambda s=s: targa(s)) for s in SIMBOLI},
    **{"freccia-" + s: (lambda s=s: freccia(s)) for s in ("stanza", "avanti", "indietro", "lampadario")},
    **{"berretto-" + s: (lambda s=s: berretto(s)) for s in BERRETTI},
    "tacca": tacca, "zeta": zeta, "vapore": vapore,
    "carrello-colazioni": carrello, "vaso-palma": palma, "armatura": armatura, "salvagente": salvagente,
    "quadro-portiere": quadro_portiere, "quadro-portiere-acceso": lambda: quadro_portiere(5),
    "spia-spenta": spia, "spia-accesa": lambda: spia(True),
    "orologio": orologio, "applique": conchiglia,
    "ascensore-chiuso": ascensore, "ascensore-aperto": lambda: ascensore(True),
    **{"tappeto-" + s: (lambda s=s: tappeto(s)) for s in TAPPETI},
    **{"onda-%d" % k: _onda_glb(k) for k in ALTEZZE_ONDA},
    **{"lembo-%d" % k: _lembo_glb(k) for k in ALTEZZE_LEMBO},
    **{"parete-" + s: (lambda s=s: parete(s)) for s in ALI},
    **{"pavimento-" + s: (lambda s=s: pavimento(s)) for s in ALI},
    **{"fondo-" + s: (lambda s=s: fondo(s)) for s in ALI},
}
CON_POSE = {
    "ambrogio": (ambrogio, list(POSE_AMBROGIO)),
    **{n: ((lambda p, n=n: ospite(n, p)), list(POSE_OSPITI)) for n in OSPITI},
    "lampadario": (lampadario, ["normale", "piegato"]),
}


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
    sc.render.threads_mode, sc.render.threads = "FIXED", 2
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)




# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def _metti(c, x, y, rz=0, k=1.0, z=0.0, M=None):
    return oggetto(c.mesh("m"), T((x, y, z)) @ Rz(rz) @ (M or Matrix.Identity(4)) @ Sc(k, k, k))


INCL = 55                                       # inclinazione della camera del gioco


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#EDE6DF", 0.55)
    c = Costruttore()
    c.aggiungi(*scatola(120, 120, 0.1), materiale("vetrina", "#D3C6BD", rough=1.0), M=T((0, 0, -0.05)), contorno=False)
    oggetto(c.mesh("vetrina"))
    giu = Rx(90 - INCL)                         # un pezzo disteso, con la faccia verso la camera
    # 1. fondo con le scale (rialzato: i gradini scendono) e le quattro ali di parete con la porta
    _metti(fondo("corridoio", True), -7.0, 9.0, 0, 0.95, 1.0)
    k = 1.25
    for i, (s, st) in enumerate((("corridoio", "chiusa"), ("terme", "aperta"), ("transatlantico", "occupata"), ("castello", "chiusa"))):
        sim = ("luna", "goccia", "stella", "corona")[i]
        x = -2.55 + 3.35 * i
        _metti(pavimento(s, MODULO, 1.35), x + 1.12 * k, 8.9, 0, k, 0.012)
        _metti(parete(s), x + 2.4 * k, 8.9, 0, k, 0.03)
        oggetto(porta(st, sim).mesh("m"), T((x + 2.4 * k, 8.9, 0.03)) @ Sc(k, k, k) @ posto_porta(0, -1))
    # 2. tappeti piatti, onde (bassa, media, alta, sommata) e lembi alle tre tacche
    for i, s in enumerate(TAPPETI):
        _metti(tappeto(s, MODULO, bordo_vicino=True), -8.65 + 2.47 * i, 5.75, 0, 0.72)
    for i, h in enumerate(ALTEZZE_ONDA):
        _metti(tappeto("rosso", 1.35, onda(h, 0.75), cresta=h), 1.25 + 2.47 * i, 7.0, 0, 0.72)
        if h in ALTEZZE_LEMBO:
            _metti(tappeto("rosso", FILA, lembo(h), bordo_vicino=True), 1.25 + 2.47 * i, 5.45, 0, 0.72)
    # 3. Ambrogio: le tre tacche da dietro, a tre quarti, e le altre pose; i lampadari, uno con la contessa
    for i, (p, rz) in enumerate((("bordo_basso", 150), ("bordo_mezzo", 150), ("bordo_alto", 150), ("bordo_mezzo", 25), ("ribaltato", 165), ("silenzio", 12))):
        _metti(ambrogio(p), (-8.8, -6.55, -4.25, -1.9, 0.75, 3.1)[i], 3.1 if p == "ribaltato" else 2.5, rz, 1.65)
    _metti(lampadario("normale"), 5.7, 2.6, 0, 1.3)
    _metti(lampadario("piegato"), 8.25, 3.0, 0, 1.3, 1.0)
    g = ospite("contessa", "appeso")
    _metti(g, 8.85, 2.75, 0, 1.4, 1.40 - altezza(g) * 1.4)
    # 4. ospiti: disteso, in volo, appeso (leggeri, medi, pesanti)
    for i, n in enumerate(("bambino", "contessa", "baritono", "ballerina", "cuoco", "generale")):
        for j, p in enumerate(POSE_OSPITI):
            x = ((-9.0, -7.1, -5.4), (-3.4, -1.0, 1.1), (3.6, 6.35, 8.8))[i % 3][j]
            _metti(ospite(n, p), x, -0.35 if i < 3 else -3.2, 0, 1.5 if i % 3 else 1.7)
    # 5. oggetti grandi
    y, k = -6.2, 1.3
    _metti(carrello(), -8.9, y, -18, 1.4)
    _metti(palma(), -6.75, y, 0, 1.45)
    _metti(armatura(), -4.8, y - 0.1, 0, 1.25)
    _metti(salvagente(), -2.95, y, 0, 1.5, 0.05, giu)
    _metti(ascensore(False), -0.95, y, 0, 1.2)
    _metti(ascensore(True), 1.05, y, 0, 1.2)
    for i, st in enumerate(STATI_PORTA):
        _metti(porta(st, ("quadri", "foglia", "corona")[i]), 3.35 + 2.15 * i, y, 0, k)
    # 6. oggetti piccoli
    y = -8.75
    _metti(quadro_portiere(0), -8.75, y + 0.05, 0, 1.5)
    _metti(quadro_portiere(3), -6.6, y + 0.05, 0, 1.5)
    _metti(orologio(), -4.95, y, 0, 1.6)
    _metti(conchiglia(), -3.75, y + 0.1, 0, 2.0)
    for i, b in enumerate(BERRETTI):
        _metti(berretto(b), -2.65 + 0.95 * i, y + 0.1, 0, 2.0)
    _metti(vapore(), 1.65, y + 0.1, 0, 1.5)
    for i, s in enumerate(SIMBOLI):
        _metti(targa(s), 2.75 + 0.95 * (i % 3), y + 0.62 - 0.95 * (i // 3), 0, 1.7, 0.12, giu)
    for i, s in enumerate(("stanza", "avanti", "indietro", "lampadario")):
        _metti(freccia(s), 5.75 + 0.95 * i, y + 0.5, 0, 1.35, 0.12, giu)
    for i in range(3):
        _metti(tacca(i < 2), 5.95 + 0.9 * i, y - 0.55, 0, 1.4, 0.1, giu)
    _metti(zeta(), 8.6, y - 0.55, 0, 1.7, 0.1, giu)
    luce("principale", 2.3, "#FFF3E4", direzione=(0.45, 0.50, -0.95), ang=4)
    luce("riempimento", 0.7, "#EAE6F4", direzione=(-0.7, 0.5, -0.5), ang=25)
    b = Vector((0, 1.75, 0))
    camera(sc, b + Vector((0, -math.cos(rad(INCL)), math.sin(rad(INCL)))) * 40, b, orto=20.2)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def camera_gioco(sc, centro=(0, 3.62, 0), dist=17.0, alto=10.6):
    """Camera del gioco: 55 gradi, prospettiva leggera (l'ultima fila resta sopra il 75% della prima)."""
    b = Vector(centro)
    pos = b + Vector((0, -math.cos(rad(INCL)), math.sin(rad(INCL)))) * dist
    cam = camera(sc, pos, b)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = 2 * math.atan(alto / 2 / dist)
    return cam


def lampada_punto(nome, pos, forza, colore="ambra", raggio=0.15):
    ld = bpy.data.lights.new(nome, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = forza, lineare(colore)[:3], raggio
    ob = bpy.data.objects.new(nome, ld)
    ob.location = pos
    bpy.context.scene.collection.objects.link(ob)
    return ob


# lato della porta accanto a ogni fila, stato e simbolo nella scena
PORTE_SCENA = [(-1, "chiusa", "stella"), (1, "occupata", "foglia"), (-1, "aperta", "luna"),
               (1, "chiusa", "quadri"), (-1, "chiusa", "goccia"), (1, "chiusa", "corona")]


def _buio():
    """Il buio oltre le pareti."""
    c = Costruttore()
    c.aggiungi(*scatola(60, 60, 0.02), materiale("buio", "nero", 1.0), contorno=False)
    return c.mesh("buio")


def render_scena():
    """L'onda di Ambrogio è arrivata sotto la contessa e la lancia, sempre russando, nella sua stanza."""
    sc = svuota_scena()
    mondo(sc, "#8A6A7E", 0.62)
    oggetto(pavimento("corridoio", 6 * FILA + MODULO + 1.15, 5.4).mesh("p"), T((0, -MODULO - 1.0, -0.004)))
    for j in range(-1, 3):
        for lato in (-1, 1):
            if j < 0:
                oggetto(parete("corridoio", lato, (False, False)).mesh("m"), T((0, j * MODULO, 0)))
            else:
                oggetto(parete("corridoio", lato, (lato < 0, lato > 0)).mesh("m"), T((0, j * MODULO, 0)))
    for i, (lato, stato, sim) in enumerate(PORTE_SCENA):
        oggetto(porta(stato, sim).mesh("m"), posto_porta(i, lato))
        if stato != "chiusa":
            p = posto_porta(i, lato) @ Vector((0, -0.35, 0.9))
            lampada_punto("stanza%d" % i, p, 16)
    oggetto(fondo("corridoio", True).mesh("m"), T((0, 6 * FILA + 0.15, 0)))
    oggetto(_buio(), T((0, 4, -1.3)))
    # tappeto: il lembo ancora alto nelle mani di Ambrogio, l'onda sotto la contessa
    fila_c, YC = 2, y_fila(2)
    le, on = lembo(3), onda(0.62, YC - 0.05)
    oggetto(tappeto("rosso", 1.8, le, 0.0, True).mesh("lembo"))
    oggetto(tappeto("rosso", 1.8, on, 1.8 + 0.6, False, 0.62).mesh("onda"))
    oggetto(tappeto("rosso", 0.6, None, 1.8).mesh("piano1"))
    oggetto(tappeto("rosso", 6 * FILA + 0.10 - 4.2, None, 4.2).mesh("piano2"))
    a = ambrogio("bordo_alto")
    _metti(a, 0.0, -0.28, 180)

    def dorme(nome, x, fila, flip=False, dy=0.0):
        o = _metti(ospite(nome, "disteso"), x, y_fila(fila) + dy, 0, 1.12, 0.03, Sc(-1, 1, 1) if flip else None)
        # distintivo sulla pancia, girato verso la camera
        r = {1: 0.125, 2: 0.15, 3: 0.175}[PESI[nome]]
        z, yy = {"bambino": (0.24, -0.09), "ballerina": (0.22, -0.09), "baritono": (0.80, -0.27), "generale": (0.80, -0.27), "cuoco": (0.46, -0.16)}[nome]
        xx = {"bambino": 0.12, "ballerina": 0.05, "baritono": 0.12, "generale": 0.10, "cuoco": 0.1}[nome] * (-1 if flip else 1)
        oggetto(targa(SIMBOLO_DI[nome], r).mesh("d"), T((x + xx, y_fila(fila) + dy + yy, z)) @ Rx(90 - INCL))
        for i, (ax, az, k) in enumerate(((0.0, 0.0, 0.6), (0.13, 0.16, 0.8), (0.30, 0.32, 1.05))):
            s = 1 if flip else -1
            oggetto(zeta().mesh("z"), T((x + s * (0.55 + 0.25 * PESI[nome] / 3 + ax * 0.8), y_fila(fila) + 0.22 + az, 0.62)) @ Rx(90 - INCL) @ Rz(-8 * s) @ Sc(k, k, k))
        return o

    dorme("bambino", 0.75, 1, True, -0.05)
    dorme("baritono", 0.42, 3, True, 0.10)
    dorme("ballerina", -0.50, 4, False, 0.35)
    # la contessa in volo verso la porta con la luna, con la scia
    d0, d1 = Vector((0.50, YC - 0.05, 0.72)), posto_porta(2, -1) @ Vector((0, -0.25, 0.75))

    def arco(k):
        q = d0.lerp(d1, k)
        q.z += 0.85 * 4 * k * (1 - k)
        return q
    co = ospite("contessa", "in_volo")
    q = arco(0.52)
    oggetto(co.mesh("contessa"), T(q) @ Rx(90 - INCL) @ Rz(38) @ Rx(INCL - 90) @ T((0, 0, -0.45)) @ Sc(1.2, 1.2, 1.2))
    oggetto(targa("luna", 0.15).mesh("d"), T(q + Vector((0.02, -0.34, 0.24))) @ Rx(90 - INCL))
    pt = Costruttore()
    for i in range(7):
        k = 0.0 + 0.045 * i
        pt.aggiungi(*ico(1, 0.030 + 0.004 * i), materiale("scia", "avorio", emis=0.5), M=T(arco(k)), contorno=False)
    for i in range(3):
        pt.aggiungi(*ico(1, 0.045 - 0.006 * i), materiale("scia", "avorio", emis=0.5), M=T(arco(0.86 + 0.06 * i)), contorno=False)
    oggetto(pt.mesh("scia"))
    # il cuoco, che ha preso un'onda troppo alta, sta appeso al lampadario
    LX, LY, LZ = 0.45, 6.35, 1.55
    _metti(lampadario("piegato"), LX, LY, 0, 1.0, LZ)
    g = ospite("cuoco", "appeso")
    _metti(g, LX + 0.42, LY - 0.35, 8, 1.1, LZ + 0.20 - altezza(g) * 1.1)
    lampada_punto("lampadario", (LX, LY - 0.2, LZ + 0.9), 26, "#FFD79A", 0.4)
    # oggetti ai margini, fuori dal tappeto
    _metti(palma(), 1.32, -1.30, 20, 1.0)
    ba = Costruttore()
    ba.aggiungi(*blocco(1.45, 0.55, 0.50, 0.03), mat("noce_chiaro"), M=T((0, 0, 0.25)))
    ba.aggiungi(*blocco(1.55, 0.65, 0.06, 0.02), mat("oro", 0.5), M=T((0, 0, 0.52)))
    ba.contorna(SPESS)
    _metti(ba, -0.98, -1.55, 8, 0.92)
    _metti(quadro_portiere(2), -0.98, -1.55, 8, 0.97, 0.52, Rx(-28))
    lampada_punto("banco", (-1.0, -2.1, 1.7), 22)
    lampada_punto("scale", (1.45, 9.5, 1.3), 40)
    lampada_punto("Ambrogio", (0.6, -1.6, 2.4), 28, "#FFE2BC", 0.4)
    for j in range(-1, 6):                      # luce delle applique
        for lato in (-1, 1):
            if j < 0 or PORTE_SCENA[j][0] != lato:
                lampada_punto("applique", posto_porta(j, lato) @ Vector((0, -0.45, 1.05)), 15)
    luce("sera", 2.1, "#FFE2BC", direzione=(0.28, 0.75, -1.0), ang=3)
    luce("fresca", 0.45, "#A9B4E8", direzione=(-0.6, 0.5, -0.7), ang=25)
    camera_gioco(sc)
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
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p)
    return ob


def esporta(nome):
    """Esporta tutti gli oggetti della scena in <nome>.glb e restituisce i triangoli del modello."""
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", export_apply=True, export_yup=True,
                              export_animations=False, export_morph=True, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri



def esporta_tutto():
    rep = {}
    for nome, f in PEZZI.items():
        pulisci_oggetti()
        con_shape_key(nome, f(), None)
        rep[nome] = esporta(nome)
    for nome, (f, pose) in CON_POSE.items():
        pulisci_oggetti()
        tutte = {p: f(p) for p in pose}
        con_shape_key(nome, tutte[pose[0]], {p: tutte[p] for p in pose[1:]})
        rep[nome] = esporta(nome)
    print("TRIANGOLI:", rep)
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
    if (SOLO is None and not SOLO_RENDER) or SOLO == "glb":
        esporta_tutto()


if __name__ == "__main__":
    main()
