"""
La Coperta è Corta - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede dall'alto a piombo: +X è la destra dello schermo, +Y l'alto (i cuscini), +Z viene verso
la camera. 1 unità = 100 punti del canvas verticale (360 x 640 = 3,6 x 6,4). Il lettone va da -1,5 a 1,5 in x
e da -1,8 a 1,8 in y, con il lenzuolo a z = 0,30 (ALTEZZA_LETTO).

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    coperta(fantasia)  lembo()                FANTASIE = patchwork, rombi, quadri, pecore, agrumi; origine al centro
    tronco(nome, posa)                        origine nel posto del dormiente: x del posto, y delle spalle da disteso
    braccia(nome, posa, freddo)               avambracci e mani, stessa origine del tronco; si tingono con le spalle
    spalle(nome, freddo)  piedi(nome, freddo) origine nel centro della parte, quello che conta per la coperta
    testa(nome, faccia)                       origine nel centro della testa; faccia = dorme | brivido | offeso | None
    ancore(nome, posa) -> {"spalle": (x, y, gradi), "piedi": (...), "testa": (...)} per montare i pezzi
    dormiente(nome, posa, faccia, freddo_spalle, freddo_piedi)   gli stessi pezzi già montati, in un dizionario
    arrivo(nome)  cane_arrivo()   mano(posa, chi)   starnuto(n)   sogno(cosa)
    letto(posto) e cornice(posto) -> dizionari di pezzi; finestra(posto, luce, onda)   POSTI = baita, tenda, nave, castello
    lampada(accesa)  stufa()  sveglia()  lanterna()  zaino(...)  in piedi (davanti verso -Y): sullo schermo
    si inclinano verso la camera con IN_PIEDI.
Posa specchiata: Sc(-1, 1, 1). Freddo da 0 (rosa) a 1 (azzurro), passando dal lilla: lilla e azzurro gelo
non si usano per nient'altro. I segnali della scena (tratteggi, bordini, brividi) nel gioco li disegna il canvas.

Stile: facce piatte, palette «Notte in baita», contorno blu inchiostro sottile (Solidify a normali invertite).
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

# Palette «Notte in baita»
COL = {
    "notte": "#16264D", "lenzuolo": "#3C5A94", "neve": "#CFE3F7", "larice": "#8A5A3B", "corallo": "#E8604C", "zafferano": "#F2B33D",
    "crema": "#FBEBD0", "petrolio": "#1F7A83", "pelle": "#F6B9A6", "alba": "#FFC49B", "lilla": "#A99BE0", "gelo": "#5FB4F0",
    # personaggi
    "calzini": "#5E8C61", "calzini_2": "#79A77B", "bigodini": "#F08A9B", "nocciola": "#B9804E", "nocciola_2": "#8E5D36", "nocciola_3": "#D9AA78",
    "bianco": "#FFFFFF", "baffi": "#F7F4EC", "castano": "#6E4230", "bruno": "#3B2A2E", "rame": "#C4622F",
    "guancia": "#EC8C80", "unghia": "#FBD3C6", "bocca": "#6B2C38", "mutandoni": "#D8D5CC",
    # derivati
    "contorno": "#111A36", "inchiostro": "#1B2342", "bordino": "#E4EFFB", "larice_2": "#A8734C", "larice_scuro": "#5E3C2C", "corallo_scuro": "#B9443A", "arancia": "#F28A4B",
    "zafferano_scuro": "#C98A22", "crema_2": "#EAD5B2", "petrolio_scuro": "#155A62", "petrolio_2": "#4FA0A3",
    "ghisa": "#3A4156", "ghisa_2": "#525B74", "ottone": "#D9A441", "ghiaccio": "#D6EAF6", "luna": "#FFF3D2",
    # posti
    "asse_1": "#4B3B45", "asse_2": "#443640", "asse_3": "#52414A", "tronchi": "#6B4838", "tronchi_2": "#5C3D32", "fondo": "#231F33",
    "lenzuolo_tenda": "#3A6684", "telo": "#D9762F", "telo_2": "#BF6126", "telo_3": "#9C4B20", "telo_terra": "#2C4A50", "telo_terra_2": "#284349", "muschio": "#5B7150",
    "lenzuolo_nave": "#34549A", "panna": "#D8CCB4", "panna_2": "#C4B69C", "ponte_1": "#3B4664", "ponte_2": "#36405C", "ponte_3": "#414D6C",
    "mare": "#24508C", "mare_2": "#1C3F73", "mare_alba": "#4C86A8", "mare_alba_2": "#3B7296",
    "lenzuolo_castello": "#43508C", "pietra": "#6C6F82", "pietra_2": "#626577", "pietra_3": "#767A8D", "pietra_fuga": "#474A5E", "prugna": "#74305A", "prugna_2": "#8E4170", "prugna_3": "#5B2447",
    "cielo_notte": "#1D3A78", "cielo_notte_2": "#2B4F96", "monte_notte": "#16264D", "cielo_alba": "#FFC49B", "cielo_alba_2": "#F9A184", "monte_alba": "#A8687A",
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


FINITURE = {"ottone": (0.35, 0.35), "ghisa": (0.5, 0.2), "ghisa_2": (0.45, 0.2), "ghiaccio": (0.15, 0.0), "bianco": (0.4, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.75, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (vetri della finestra, paralume acceso)."""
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


ST = Rx(-90)              # «stende»: quello che è disegnato di fronte (x, z, davanti -Y) finisce steso, visto dall'alto
IN_PIEDI = Rx(-62)        # gli oggetti in piedi, sullo schermo, si inclinano così verso la camera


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


def decal(c, H, poli, x, z, col, h=0.010, gira=0.0, M=ST, anelli=(0.5, 1.0)):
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


def tratto(c, H, pti, r, col="inchiostro", h=0.008, M=ST, lati=5):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati), mat(col), M=M, contorno=False)


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)


# ---------------------------------------------------------------------------
# La coperta: 2,2 x 1,8, spessa 0,08, una nappa per angolo
# ---------------------------------------------------------------------------
FANTASIE = ["patchwork", "rombi", "quadri", "pecore", "agrumi"]
LARGA, LUNGA, ALTA = 2.2, 1.8, .08
ORLO = .085


def _taglia(poli, w, h):
    """Ritaglia un poligono convesso sul rettangolo w x h centrato (Sutherland-Hodgman)."""
    for asse, s, lim in ((0, 1, w / 2), (0, -1, w / 2), (1, 1, h / 2), (1, -1, h / 2)):
        out = []
        for i in range(len(poli)):
            a, b = poli[i - 1], poli[i]
            da, db = lim - s * a[asse], lim - s * b[asse]
            if (da > 0) != (db > 0):
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if db > 0:
                out.append(b)
        poli = out
        if len(poli) < 3:
            return []
    return poli


def _pezza(c, poli, col, gonfia=.030):
    """Una pezza imbottita: gonfia al centro, bassa sulle cuciture."""
    poli = _taglia(poli, LARGA - 2 * ORLO + .02, LUNGA - 2 * ORLO + .02)
    n = len(poli)
    if n < 3:
        return
    area = abs(sum(poli[i - 1][0] * poli[i][1] - poli[i][0] * poli[i - 1][1] for i in range(n))) / 2
    if area < .0015:
        return
    cx, cy = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    gonfia *= min(1, math.sqrt(area) / .2)
    v, f = [(cx, cy, .052 + gonfia)], []
    for dist, z in ((.055, .048 + gonfia * .82), (.006, .050), (.006, .02)):
        for x, y in poli:
            q = math.hypot(x - cx, y - cy)
            k = max(.35, 1 - dist / max(q, 1e-6))
            v.append((cx + (x - cx) * k, cy + (y - cy) * k, z))
    if sum(poli[i - 1][0] * poli[i][1] - poli[i][0] * poli[i - 1][1] for i in range(n)) < 0:
        f_ = lambda q: list(reversed(q))
    else:
        f_ = lambda q: q
    f += [f_([0, 1 + i, 1 + (i + 1) % n]) for i in range(n)]
    for a in (0, 1):
        o = 1 + a * n
        f += [f_([o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n]) for i in range(n)]
    c.aggiungi(v, f, mat(col), contorno=False)


def _nappa(c, M, col="zafferano"):
    """Nappa grossa, lunga circa 0,36 lungo +Y a partire dall'angolo."""
    c.aggiungi(*sfera(7, 5), mat(col), M=M @ T((0, .05, .055)) @ Sc(.075, .075, .062))
    c.aggiungi(*tubo([(0, .10, .055), (0, .145, .055)], .050, 6), mat("corallo"), M=M)
    for i, a in enumerate((-26, -13, 0, 13, 26)):
        d = Vector((math.sin(rad(a)), math.cos(rad(a)), 0))
        p = Vector((math.sin(rad(a)) * .06, .13, .055))
        L = .235 - .012 * abs(i - 2)
        c.aggiungi(*tubo([p, p + d * L * .5 + Vector((0, 0, .008)), p + d * L], [.026, .040, .036], 5), mat(col if i % 2 == 0 else "zafferano_scuro"), M=M)


def _griglia(passo_x, passo_y, romb=False):
    """Celle rettangolari o a rombo che riempiono la coperta: dà (i, j, poligono)."""
    n, m = int(LARGA / passo_x) + 3, int(LUNGA / passo_y) + 3
    for i in range(-n, n + 1):
        for j in range(-m, m + 1):
            if romb:
                if (i + j) % 2:
                    continue
                x, y = i * passo_x / 2, j * passo_y / 2
                yield i, j, [(x + passo_x / 2, y), (x, y + passo_y / 2), (x - passo_x / 2, y), (x, y - passo_y / 2)]
            else:
                x, y = i * passo_x, j * passo_y
                yield i, j, ret(x - passo_x / 2, x + passo_x / 2, y - passo_y / 2, y + passo_y / 2)


def _pecorella(c, x, y, k, gira, z=.068, corpo="crema", muso="inchiostro"):
    """Pecora di stoffa cucita sulla coperta (o nella nuvola del sogno)."""
    M = T((x, y, z)) @ Rz(gira) @ Sc(k, k, k)
    for px, py in ((-.42, -.52), (-.12, -.58), (.16, -.58), (.42, -.52)):
        c.aggiungi(*cilindro(4, .07, .06, .34), mat(muso), M=M @ T((px, py, .02)) @ Rx(90), contorno=False)
    for i in range(7):
        a = rad(360 / 7 * i)
        c.aggiungi(*sfera(6, 3), mat(corpo), M=M @ T((.46 * math.cos(a), .30 * math.sin(a), .04)) @ Sc(.27, .25, .16), contorno=False)
    c.aggiungi(*sfera(8, 3), mat(corpo), M=M @ T((0, 0, .05)) @ Sc(.55, .40, .22), contorno=False)
    c.aggiungi(*sfera(7, 5), mat(muso), M=M @ T((.66, .16, .12)) @ Rz(-20) @ Sc(.25, .19, .15), contorno=False)
    c.aggiungi(*sfera(6, 4), mat(muso), M=M @ T((.50, .32, .16)) @ Rz(150) @ Sc(.15, .07, .06), contorno=False)
    c.aggiungi(*sfera(6, 4), mat(corpo), M=M @ T((.60, .32, .16)) @ Sc(.15, .11, .12), contorno=False)
    c.aggiungi(*sfera(6, 4), mat("bianco"), M=M @ T((.72, .20, .25)) @ Sc(.05, .05, .04), contorno=False)


def _agrume(c, x, y, r, buccia, polpa, gira=0, z=.055):
    """Fetta d'agrume con otto spicchi."""
    M = T((x, y, z)) @ Rz(gira)
    c.aggiungi(*tornio([(0, r), (.022, r), (.030, r * .93)], 14), mat(buccia), M=M, contorno=False)
    c.aggiungi(*tornio([(.02, r * .88), (.036, r * .86)], 14), mat("crema"), M=M, contorno=False)
    for i in range(8):
        a = rad(45 * i)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = [Vector((math.cos(a + q), math.sin(a + q), 0)) * r * .76 for q in (-.31, -.11, .11, .31)]
        p = [d * r * .13] + s
        lastra(c, [(q.x, q.y) for q in p], .030, .014, polpa, M=M)


def coperta(fantasia="patchwork", nappe=True, con_orlo=True):
    """La coperta, piatta e rigida: il canvas la sposta e la gira. Origine al centro, sotto. L'orlo è crema in tutte le fantasie."""
    c = Costruttore()
    fondo = {"patchwork": "crema", "rombi": "petrolio_scuro", "quadri": "crema", "pecore": "petrolio", "agrumi": "crema"}[fantasia]
    orlo = "crema"
    r = .10
    lastra(c, arrotondato(LARGA - .06, LUNGA - .06, r, 5), .004, .045, fondo, cont=True)
    v, f = anello(arrotondato(LARGA - ORLO, LUNGA - ORLO, r - .02, 5), ORLO / 2, 8, .92)
    if con_orlo:
        c.aggiungi(v, f, mat(orlo), M=T((0, 0, .041)))
    for sx in (-1, 1) if nappe else ():
        for sy in (-1, 1):
            _nappa(c, T((sx * (LARGA / 2 - .045), sy * (LUNGA / 2 - .045), 0)) @ Rz(-sx * 45 if sy > 0 else -sx * 135))
    if fantasia == "patchwork":
        colori = ["corallo", "zafferano", "crema", "petrolio"]
        for i, j, p in _griglia(.44, .52, True):
            _pezza(c, p, colori[((i + j) // 2 + 2 * ((i - j) // 2)) % 4])
    elif fantasia == "rombi":
        for i, j, p in _griglia(.52, .86, True):
            _pezza(c, p, "corallo" if j % 2 == 0 and (i // 2) % 2 == 0 else "crema" if j % 2 == 0 else "petrolio", .026)
        for i, j, p in _griglia(.52, .86, True):                       # il filo che incrocia i rombi, come sui calzettoni
            x, y = i * .26, j * .43
            for s in (-1, 1):
                a, b = (x - .13, y - s * .215), (x + .13, y + s * .215)
                if max(abs(a[0]), abs(b[0])) < 1.02 and max(abs(a[1]), abs(b[1])) < .82:
                    Tu(c, [(*a, .068), (x, y, .083), (*b, .068)], .011, "zafferano", 4, cont=False)
    elif fantasia == "quadri":
        for i, j, p in _griglia(.227, .204):
            a, b = i % 2, j % 2
            _pezza(c, p, "corallo" if a and b else "crema" if not a and not b else "zafferano", .022)
    elif fantasia == "pecore":
        for i, j, p in _griglia(.74, .74, True):
            _pezza(c, p, "petrolio", .022)
        for k, (x, y) in enumerate([(-.62, .50), (.12, .56), (.72, .20), (-.12, -.04), (-.70, -.44), (.36, -.52)]):
            _pecorella(c, x, y, .26, (8, -6, 12, -10, 6, -8)[k], z=.066)
    else:
        for i, j, p in _griglia(.509, .408):
            _pezza(c, p, "crema", .020)
        P = [(-.70, .48, .27, 0), (-.02, .56, .23, 1), (.66, .44, .29, 2), (-.34, -.02, .25, 2), (.30, -.06, .24, 0), (-.78, -.46, .25, 1), (-.08, -.56, .23, 0), (.68, -.46, .28, 1)]
        for k, (x, y, rr, t) in enumerate(P):
            _agrume(c, x, y, rr, ("corallo", "zafferano_scuro", "calzini")[t], ("arancia", "zafferano", "calzini_2")[t], 17 * k, z=.062)
    return c


def lembo():
    """Lembo alzato per lo strattone: un pezzo d'orlo che si solleva e si rovescia (si vede il rovescio crema).
    Origine a metà dell'orlo; la coperta sta dalla parte di +Y. Largo 0,95."""
    c = Costruttore()
    P = []
    prof = [(.20, .07), (.12, .10), (.02, .20), (-.08, .33), (-.06, .45), (.05, .50), (.19, .47), (.30, .40)]
    for i in range(11):
        x = -.475 + .095 * i
        k = math.sin(math.pi * i / 10) ** .6 if 0 < i < 10 else .02
        P.append([(x * (1 - .06 * k), y * k, .07 + (z - .07) * k + .002 * j) for j, (y, z) in enumerate(prof)])
    foglio(c, P, .035, "crema", "corallo")
    bordo = [P[i][-1] for i in range(1, 10)]
    Tu(c, [Vector(p) + Vector((0, .01, .005)) for p in bordo], [.02] + [.046] * 7 + [.02], "corallo", 7)
    for i in (3, 5, 7):                                                # pieghe del rovescio
        Tu(c, [Vector(P[i][j]) + Vector((0, 0, .02)) for j in (4, 5, 6)], [.006, .016, .010], "crema_2", 5, cont=False)
    return c


# ---------------------------------------------------------------------------
# I dormienti: tronco, spalle, piedi e testa sono pezzi separati
# ---------------------------------------------------------------------------
DORMIENTI = ["nonno", "zia", "papa", "bambina", "cane"]
POSE = ["disteso", "rannicchiato", "traverso"]
FACCE = ["dorme", "brivido", "offeso"]
LUNGHEZZA = {"nonno": 2.6, "zia": 2.1, "papa": 2.0, "bambina": 1.4, "cane": 1.2}
TAGLIA = {"nonno": .98, "zia": .98, "papa": 1.08, "bambina": .80, "cane": .84}      # scala di testa, spalle e piedi


def ancore(nome, posa="disteso"):
    """Dove stanno i centri di spalle, piedi e testa rispetto al posto del dormiente: (x, y, gradi).
    Sono gli stessi punti delle regole del gioco; da specchiare in x per le pose verso sinistra."""
    l, k = LUNGHEZZA[nome] * .8, TAGLIA[nome]
    if posa == "disteso":
        return {"spalle": (0, 0, 0), "piedi": (0, -l, 0), "testa": (0, .36 * k, 0)}
    if posa == "rannicchiato":
        g = min(.75, l * .5)
        return {"spalle": (0, -.15, 10), "piedi": (0, -.15 - g, 30), "testa": (.05, -.15 + .36 * k, -10)}
    return {"spalle": (0, 0, 14), "piedi": (.6, -l * .93, 30 if l < 1.3 else 20), "testa": (-.06, .36 * k, 10)}


def _mescola(a, b, t):
    A, B_ = (tuple(int(COL[q][i:i + 2], 16) for i in (1, 3, 5)) for q in (a, b))
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(A, B_))


def freddoloso(base, freddo):
    """Materiale di spalle e piedi: dal colore di partenza al lilla e poi all'azzurro gelo."""
    if freddo <= 0:
        return base
    f = min(1.0, freddo)
    nome = "%s_freddo_%02d" % (base, round(f * 99))
    if nome not in COL:
        COL[nome] = _mescola(base, "lilla", f / .5) if f < .5 else _mescola("lilla", "gelo", (f - .5) / .5)
    return nome


# Tutti a letto vestiti: camicie da notte e pigiami accollati, a maniche lunghe. manica = colori della stoffa di spalle e
# braccia (che col freddo si tinge insieme alle mani), colletto e polsini a contrasto, gamba = la stoffa alle caviglie.
PIGIAMA = {
    "nonno": {"manica": ["salvia"], "colletto": "crema", "polso": "crema"},
    "zia": {"manica": ["corallo"], "colletto": "crema", "polso": "crema"},
    "papa": {"manica": ["petrolio", "crema"], "colletto": "petrolio", "polso": "zafferano"},
    "bambina": {"manica": ["zafferano"], "colletto": "crema", "polso": "corallo"},
}
LARGHE = {"nonno": .285, "zia": .275, "papa": .315, "bambina": .29}      # mezza larghezza delle spalle, prima della taglia
COL.update({"salvia": "#7FB58A", "salvia_scuro": "#5E8C61"})


def spalle(nome, freddo=0.0):
    """Le spalle nel pigiama: maniche fino al gomito e colletto alto, viste dall'alto. Origine nel centro."""
    c, k = Costruttore(), TAGLIA[nome]
    if nome == "cane":                                                 # petto, con le due zampe davanti piegate
        n, n3 = freddoloso("nocciola", freddo), freddoloso("nocciola_3", freddo)
        E(c, 0, 0, .13, .235, .19, .12, n, seg=12, an=8)
        E(c, 0, -.02, .17, .13, .15, .10, n3, seg=10, cont=False)
        for s in (-1, 1):
            Tu(c, [(s * .14, .05, .18), (s * .24, .01, .24), (s * .20, -.08, .27)], [.055, .058, .05], n, 7)
            E(c, s * .19, -.10, .28, .068, .075, .05, n3)
            for i in (-1, 0, 1):
                E(c, s * .19 + i * .034, -.15, .285, .020, .024, .02, freddoloso("nocciola_2", freddo), seg=6, an=5, cont=False)
            for i in range(3):                                         # ciuffi di pelo
                a = rad(-35 + 30 * i)
                c.aggiungi(*tornio([(0, .045), (.10, 0)], 5), mat(n), M=T((s * .19, .02 + .05 * i, .10)) @ Rz(-s * 90 + s * math.degrees(a)) @ Rx(-90))
        return c
    P_ = PIGIAMA[nome]
    st = [freddoloso(q, freddo) for q in P_["manica"]]
    larghe, R = LARGHE[nome] * k, .115 * k
    for s in (-1, 1):                                                  # maniche fino al gomito
        stoffa(c, [Vector((s * larghe * .72, .005, .125)), Vector((s * (larghe + .035), -.11 * k, .12)), Vector((s * (larghe + .015), -.215 * k, .12))], [R * 1.0, R * .92, R * .86], st, 1, 9, 3, 2)
    stoffa(c, [Vector((-larghe, -.03, .12)), Vector((-larghe * .80, .02, .13)), Vector((-larghe * .35, .035, .135)), Vector((larghe * .35, .035, .135)), Vector((larghe * .80, .02, .13)), Vector((larghe, -.03, .12))],
           [R * .80, R * 1.14, R * 1.18, R * 1.18, R * 1.14, R * .80], st, .95, 10, 2, 2)
    col = freddoloso(P_["colletto"], freddo)                           # colletto alto, chiuso fin sotto il mento
    Tu(c, [(0, .015, .15), (0, .17 * k, .155)], [.150 * k, .118 * k], col, 11, piatto=.92)
    for s in (-1, 1):                                                  # le due punte del colletto e il bottone
        E(c, s * .085 * k, -.035 * k, .135 + R * .98, .092 * k, .060 * k, .022, col, R=Rz(s * 24), seg=10, an=6)
    E(c, 0, -.060 * k, .150 + R * 1.06, .024, .024, .016, freddoloso("zafferano" if nome in ("papa", "nonno") else "petrolio", freddo), seg=8, an=5, cont=False)
    return c


def piedi(nome, freddo=0.0):
    """Il paio di piedi, dita in giù. Origine nel centro."""
    c, k = Costruttore(), TAGLIA[nome]
    if nome == "cane":                                                 # zampe dietro coi polpastrelli, e la coda
        n, n3, pad = freddoloso("nocciola", freddo), freddoloso("nocciola_3", freddo), freddoloso("pelle", freddo)
        Tu(c, [(0, .05, .08), (.03, -.12, .08), (.11, -.24, .09), (.22, -.27, .10)], [.055, .05, .042, .02], freddoloso("nocciola_2", freddo), 7)
        for s in (-1, 1):
            E(c, s * .13, .05, .14, .105, .13, .10, n)
            E(c, s * .165, -.04, .22, .095, .11, .085, n3)
            E(c, s * .165, -.055, .285, .046, .045, .03, pad, seg=8, cont=False)
            for i in (-1, 0, 1):
                E(c, s * .165 + i * .048, .015 - abs(i) * .018, .285, .021, .024, .022, pad, seg=6, an=5, cont=False)
        return c
    p = freddoloso("calzini" if nome == "nonno" else "pelle", freddo)
    dita = freddoloso("pelle", freddo)
    for s in (-1, 1):
        M = T((s * .125 * k, 0, 0)) @ Rz(s * 13)
        if nome == "bambina":                                          # il pigiamone finisce in due zampone di stoffa con gli unghioni
            z = freddoloso("zafferano", freddo)
            Tu(c, [(0, .22 * k, .10), (0, .15 * k, .10)], [.112 * k, .118 * k], freddoloso("corallo", freddo), 10, M=M)
            E(c, 0, -.035 * k, .13, .152 * k, .185 * k, .12 * k, z, seg=12, an=8, M=M)
            E(c, 0, -.015 * k, .135 + .10 * k, .078 * k, .082 * k, .03, freddoloso("crema", freddo), seg=10, an=6, M=M, cont=False)
            for i in (-1, 0, 1):
                E(c, i * .088 * k, (-.205 + .035 * abs(i)) * k, .135, .052 * k, .058 * k, .055 * k, freddoloso("crema", freddo), seg=8, an=6, M=M)
            continue
        if nome != "nonno":                                            # il polsino del pigiama alla caviglia
            Tu(c, [(0, .145 * k, .10), (0, .235 * k, .10)], [.100 * k, .108 * k], freddoloso("petrolio" if nome == "papa" else "crema", freddo), 10, M=M)
        Tu(c, [(0, .21 * k, .10), (0, .08 * k, .11), (0, -.04 * k, .115), (0, -.13 * k, .10)], [.068 * k, .085 * k, .104 * k, .088 * k], p, 9, M=M, piatto=.95)
        if nome == "nonno":                                            # calzettone col risvolto a coste e l'alluce che spunta
            Tu(c, [(0, .17 * k, .10), (0, .25 * k, .10)], .110 * k, freddoloso("calzini_2", freddo), 10, M=M)
            for q in (.045, -.055):
                Tu(c, [(0, q * k + .012, .112), (0, q * k - .012, .112)], (.103 if q > 0 else .113) * k, freddoloso("crema", freddo), 10, M=M, cont=False)
            for i, (dx, dy, r) in enumerate(((-.052, -.175, .046), (.006, -.185, .036), (.052, -.168, .034))):
                E(c, -s * dx * k * -1, dy * k, .115, r * k, r * k * 1.1, r * k, dita if i == 0 else p, M=M @ Sc(1, 1, 1))
        else:
            for i in range(5):
                r = (.043, .031, .029, .027, .024)[i] * k
                x = (-.062, -.016, .022, .055, .082)[i] * k * s
                y = (-.185, -.190, -.180, -.160, -.133)[i] * k
                E(c, x, y, .115, r, r * 1.15, r, p, M=M, seg=8, an=6)
                E(c, x, y - .008, .115 + r * .72, r * .55, r * .62, r * .35, freddoloso("corallo", freddo) if nome == "zia" else freddoloso("unghia", freddo), M=M, seg=6, an=5, cont=False)
    return c


def _mano_molle(c, x, y, z, gira, k=1.0, pelle="pelle"):
    M = T((x, y, z)) @ Rz(gira) @ Sc(k, k, k)
    E(c, 0, 0, 0, .062, .068, .04, pelle, M=M)
    for i in (-1, 0, 1):
        Tu(c, [(i * .036, -.045, .0), (i * .042, -.105, -.005)], [.022, .019], pelle, 6, M=M)
    Tu(c, [(.05, .01, 0), (.092, -.04, 0)], [.022, .018], pelle, 6, M=M)


PETTO = {"nonno": .205, "zia": .205, "papa": .27, "bambina": .175}
PANCIA = {"nonno": .215, "zia": .22, "papa": .355, "bambina": .205}


def braccia(nome, posa="disteso", freddo=0.0):
    """Avambracci in manica lunga, polsini e mani: si tingono con le spalle. Stessa origine del tronco. Il cane non ne ha."""
    c, k = Costruttore(), TAGLIA[nome]
    if nome == "cane":
        return c
    an = ancore(nome, posa)
    S, F = Vector((*an["spalle"][:2], 0)), Vector((*an["piedi"][:2], 0))
    d, V = F - S, lambda x, y, z=0.0: Vector((x, y, z))
    pt, zc = (.66, .15) if nome != "papa" else (.62, .19)
    sopra = zc + PANCIA[nome] * pt
    if posa == "rannicchiato":
        mani = [(-1, S + V(.02 * k, -.30 * k, sopra + .03), 55), (1, S + V(.12 * k, -.17 * k, sopra + .06), -20)]
    else:
        meta = S + V(0 if posa == "disteso" else d.x * .10, d.y * .22)
        mani = [(-1, meta + V(-.05 * k, -d.y * .02, sopra + .035), 62)]
        mani.append((1, S + V(.42 * k, -.38 * k, .10), 24) if posa == "traverso" else (1, S + V(.35 * k, -.50 * k, .10), 4))
    P_ = PIGIAMA[nome]
    st, pelle = [freddoloso(q, freddo) for q in P_["manica"]], freddoloso("pelle", freddo)
    for s, p, g in mani:                                               # partono dai gomiti disegnati con le spalle
        go = S + (Rz(an["spalle"][2]) @ V(s * (LARGHE[nome] * k + .015), -.185 * k)) + V(0, 0, .135)
        _mano_molle(c, p.x, p.y, p.z, g, k * 1.08, pelle)
        t = (go - p).normalized()
        stoffa(c, [go, (go + p) / 2 + V(s * .025, -.015, .015), p + t * .075 * k], [.095 * k, .088 * k, .074 * k], st, 1, 9, 3, 2)
        Tu(c, [p + t * .092 * k, p + t * .040 * k], [.086 * k, .080 * k], freddoloso(P_["polso"], freddo), 9)
    return c


def tronco(nome, posa="disteso"):
    """Il corpo in pigiama, senza testa, spalle, braccia e piedi. Origine nel posto del dormiente (le spalle da disteso)."""
    c, k = Costruttore(), TAGLIA[nome]
    an = ancore(nome, posa)
    S, F = Vector((*an["spalle"][:2], 0)), Vector((*an["piedi"][:2], 0))
    giro = an["piedi"][2]
    if nome == "cane":
        n, n2, n3 = "nocciola", "nocciola_2", "nocciola_3"
        if posa == "rannicchiato":
            pti = [S + Vector((0, .02, .14)), S + Vector((-.17, -.22, .15)), F + Vector((0, .08, .14))]
        elif posa == "traverso":
            pti = [S + Vector((0, .02, .14)), S + Vector((.10, -.36, .15)), F + Vector((-.06, .10, .14))]
        else:
            pti = [S + Vector((0, .02, .14)), Vector((0, F.y * .5, .15)), F + Vector((0, .08, .14))]
        stoffa(c, pti, [.19, .215, .17], [n], .72, 10, 5)
        mg = [pti[0] + (pti[1] - pti[0]) * .30, pti[1], pti[2] + (pti[1] - pti[2]) * .50]                 # maglioncino di lana a righe
        stoffa(c, mg, [.222, .238, .212], ["bigodini", "crema"], .78, 11, 5, 2)
        for q, w, r in ((mg[0], mg[0] - pti[0], .228), (mg[2], pti[2] - mg[2], .220)):
            w = w.normalized() * .022
            Tu(c, [q - w, q + w], r, "corallo_scuro", 11, piatto=.80)
        p, _ = liscia(pti, [1] * 3, 6)
        for i in (1, 2, 11):                                                                            # ciuffi di pelo sui fianchi
            t = (p[i + 1] - p[i - 1]).normalized()
            nn = Vector((t.y, -t.x, 0))
            for s in (-1, 1):
                g = math.degrees(math.atan2((nn * s + t * .7).y, (nn * s + t * .7).x)) - 90
                c.aggiungi(*tornio([(0, .055), (.11, 0)], 5), mat(n2 if i % 2 else n), M=T(p[i] + nn * s * .150 + Vector((0, 0, -.03))) @ Rz(g) @ Rx(-90))
        return c

    gonna = nome == "zia"
    col = {"nonno": ["crema"], "zia": ["corallo"], "papa": ["petrolio", "crema"], "bambina": ["zafferano"]}[nome]
    gambe = {"nonno": ["crema", "salvia"], "zia": ["corallo"], "papa": ["petrolio", "crema"], "bambina": ["zafferano"]}[nome]
    petto, pancia = PETTO[nome], PANCIA[nome]
    anca = {"nonno": .225, "zia": .245, "papa": .275, "bambina": .195}[nome]
    gr = {"nonno": .088, "zia": .10, "papa": .115, "bambina": .098}[nome]
    pt = .66 if nome != "papa" else .62
    zc = .15 if nome != "papa" else .19
    d = F - S
    V = lambda x, y, z=0.0: Vector((x, y, z))
    if posa == "rannicchiato":
        lungo = {"nonno": 1.0, "zia": .85, "papa": .82, "bambina": .62}[nome]
        an_ = S + V(-.10 * lungo, d.y * .66)                             # sedere
        gi = S + V(.33 * lungo, d.y * .42)                               # ginocchia
        pti = [S + V(0, -.01, zc), S + V(-.07 * lungo, d.y * .36, zc), an_ + V(0, 0, zc)]
        stoffa(c, pti, [petto, pancia * .97, anca * .98], col, pt, 12, 6, 2)
        E(c, an_.x, an_.y, zc, anca * .97, anca * .80, anca * pt * .97, col[0], seg=12, an=8)
        for s, dz in ((0, .0), (1, .06)):
            g = gi + V(.02 * s, .10 * s, zc + dz)
            cav = F + (Rz(giro) @ V((-.125 + .25 * s) * k, .17 * k)) + V(0, 0, .115)
            stoffa(c, [g, (g + cav) / 2 + V(.02, 0), cav], [gr * 1.15, gr * 1.10, gr * .92], gambe, .88, 9, 4, 2)
            stoffa(c, [an_ + V(.02, .03 * s, zc + dz), (an_ + g) / 2 + V(0, .03, (zc + dz) / 2 + .02), g], [gr * 1.45, gr * 1.40, gr * 1.20], gambe, .85, 9, 4, 2)
            E(c, g.x, g.y, g.z, gr * 1.24, gr * 1.24, gr * 1.06, gambe[0], seg=10, an=7)
        if nome == "nonno":                                              # la camicia copre le cosce
            stoffa(c, [an_ + V(-.02, .05, zc + .03), an_ + (gi - an_) * .62 + V(0, .07, zc + .04)], [gr * 1.95, gr * 1.95], ["crema"], .85, 10, 4)
    else:
        if posa == "disteso":
            an_ = S + V(0, d.y * .43)
            meta = S + V(0, d.y * .22)
            gin = [an_ + V(s * .11 * k, d.y * .30) for s in (-1, 1)]
        else:
            an_ = S + V(d.x * .30, d.y * .43)
            meta = S + V(d.x * .10, d.y * .22)
            gin = [an_ + V(d.x * .28 - .16 * k, d.y * .27), an_ + V(d.x * .52 + .12 * k, d.y * .24)]
        q = F - an_
        if gonna:                                                       # camicia da notte lunga fino alle caviglie
            fine = F + V(-.05 * (d.x > 0), .22 * k)
            medio = an_ + (fine - an_) * .55 + V(.05 * (d.x > 0), 0)
            stoffa(c, [S + V(0, -.01, zc), meta + V(0, 0, zc), an_ + V(0, 0, zc), medio + V(0, 0, zc), fine + V(0, 0, zc - .01)], [petto, pancia * .93, anca, anca * 1.05, anca * 1.14], col, .60, 12, 4)
            t = (fine - medio).normalized()
            Tu(c, [fine + t * -.02 + V(0, 0, zc - .01), fine + t * .035 + V(0, 0, zc - .01)], anca * 1.17, "crema", 12, piatto=.60)
        else:
            gomito = []
            for s, g in zip((-1, 1), gin):
                R = Rz(giro) if posa != "disteso" else I4
                f = F + (R @ V(s * .125 * k, .19 * k))
                f.z = 0
                stoffa(c, [an_ + V(s * .10 * k, .04, zc - .02), g + V(0, 0, zc), f + V(0, 0, .115)], [gr * 1.38, gr * 1.18, gr * .95], gambe, .88, 9, 6, 2)
                gomito.append(f)
            stoffa(c, [S + V(0, -.01, zc), meta + V(0, 0, zc), an_ + V(0, 0, zc)], [petto, pancia, anca], col, pt, 12, 6, 2)
            if nome == "nonno":                                          # la camicia da notte scende oltre l'anca
                b = an_ + q * .24
                stoffa(c, [an_ + V(0, .05, zc), b + V(0, 0, zc)], [anca, anca * 1.12], ["crema"], .66, 12, 4)
                t = q.normalized()
                Tu(c, [b + t * -.02 + V(0, 0, zc), b + t * .03 + V(0, 0, zc)], anca * 1.15, "salvia", 12, piatto=.66)
    # davanti del pigiama: scollo, bottoni, ricami (su una curva appena sopra il tronco)
    alto = lambda f: S + (an_ - S) * f
    zt = lambda r: zc + r * pt
    if nome == "nonno":
        for f in (.32, .55, .78):
            E(c, *(alto(f) + V(0, 0, zt(pancia) - .002))[:], .024, .024, .014, "corallo", seg=8, an=5, cont=False)
    elif nome == "papa":
        for f in (.42, .74):
            E(c, *(alto(f) + V(0, 0, zt(pancia) - .004 if f < .6 else zt(anca) + .025))[:], .030, .030, .016, "zafferano", seg=8, an=5, cont=False)
    elif nome == "zia":
        rnd = random.Random(4)
        fin = F + V(0, .30) if posa != "rannicchiato" else an_
        for i in range(9 if posa != "rannicchiato" else 4):
            f = (i + .9) / (10.0 if posa != "rannicchiato" else 5)
            P_ = [S, meta, an_, fin] if posa != "rannicchiato" else [S, pti[1] + V(0, 0, -zc), an_]
            seg_ = f * (len(P_) - 1)
            j = min(int(seg_), len(P_) - 2)
            p = P_[j] + (P_[j + 1] - P_[j]) * (seg_ - j)
            x = .11 * (-1) ** i * (.6 + .4 * rnd.random())
            E(c, p.x + x, p.y, zt(anca) - .022 + (0 if posa != "rannicchiato" else .0), .028, .028, .012, "crema", seg=7, an=5, cont=False)
        Tu(c, [S + V(-.11, -.10, zt(petto) - .015), S + V(0, -.145, zt(petto) + .012), S + V(.11, -.10, zt(petto) - .015)], .022, "crema", 6, cont=False)
    elif nome == "bambina":
        p = alto(.62) + V(0, 0, zt(pancia) - .012)
        st = [((.085 if i % 2 == 0 else .038) * math.sin(rad(36 * i)), (.085 if i % 2 == 0 else .038) * math.cos(rad(36 * i))) for i in range(10)]
        lastra(c, st, 0, .020, "crema", M=T(p))
    return c


VOLTO = {"nonno": (.25, .20, .27), "zia": (.24, .20, .255), "papa": (.275, .21, .265), "bambina": (.265, .21, .26), "cane": (.215, .19, .225)}


def testa(nome, faccia="dorme"):
    """Testa vista dall'alto, sul cuscino, a faccia in su. Origine nel centro. faccia=None: senza lineamenti."""
    c = Costruttore()
    rx, ry, rz = VOLTO[nome]
    H = ("sfera", 0, 0, 0, rx, ry, rz)
    pelle = "nocciola" if nome == "cane" else "pelle"
    f = lambda x, z, y=0.0: (x, z, -y)                                  # da (x, su, profondità) alle coordinate stese
    E(c, 0, 0, 0, rx, rz, ry, pelle, seg=14, an=10)
    if nome != "cane":
        for s in (-1, 1):
            E(c, s * rx * .98, -.01, -.02, .045, .06, .04, pelle)
    if nome == "nonno":
        for s in (-1, 1):                                                # ciuffi bianchi ai lati
            for q in ((.225, .09, .055), (.25, .03, .045), (.235, -.055, .04)):
                E(c, s * q[0], q[1], -.02, q[2], q[2], .05, "baffi", seg=8, an=5)
        berretto = [Vector((0, .13, .03)), Vector((.02, .24, .05)), Vector((.12, .345, .05)), Vector((.27, .37, .02)), Vector((.37, .30, -.02))]
        stoffa(c, berretto, [.245, .20, .135, .08, .035], ["petrolio", "crema"], .85, 12, 3, 2)
        stoffa(c, [Vector((-.255, .105, .03)), Vector((-.15, .125, .165)), Vector((0, .135, .215)), Vector((.15, .125, .165)), Vector((.255, .105, .03))], [.045, .05, .052, .05, .045], ["petrolio"], 1, 8, 3)
        E(c, .40, .25, .0, .078, .078, .07, "zafferano", seg=8, an=6)
    elif nome == "zia":
        E(c, 0, .035, -.07, .275, .275, .17, "castano", seg=14, an=8)
        E(c, 0, .175, .02, .215, .11, .15, "castano", seg=12, an=7)
        for x, y, z, g in ((0, .235, .11, 0), (-.155, .195, .08, 32), (.155, .195, .08, -32), (-.265, .085, .0, 68), (.265, .085, .0, -68), (-.275, -.055, -.03, 95), (.275, -.055, -.03, -95)):
            M = T((x, y, z)) @ Rz(g) @ Ry(90)
            c.aggiungi(*tornio([(-.075, .048), (-.06, .060), (.06, .060), (.075, .048)], 9), mat("bigodini"), M=M)
            for q in (-.03, .03):
                c.aggiungi(*tornio([(q - .008, .064), (q + .008, .064)], 9), mat("crema"), M=M, contorno=False)
        for s in (-1, 1):
            E(c, s * rx * 1.0, -.095, .02, .024, .024, .024, "zafferano", seg=8, an=5)
    elif nome == "papa":
        E(c, 0, .06, -.07, .285, .25, .15, "bruno", seg=12, an=8)
        for x, y, r in ((-.19, .15, .085), (-.09, .215, .095), (.03, .225, .10), (.14, .19, .09), (.215, .115, .07)):   # ricci scomposti
            E(c, x, y, .05, r, r * .85, r * .8, "bruno", seg=8, an=6)
        Tu(c, [(.03, .28, .06), (.07, .34, .08), (.13, .35, .07)], [.03, .025, .008], "bruno", 6)
    elif nome == "bambina":
        E(c, 0, .02, -.10, .345, .345, .15, "zafferano", seg=16, an=8)   # il cappuccio del pigiamone, con due orecchie tonde
        for s in (-1, 1):
            E(c, s * .215, .295, -.07, .105, .115, .08, "zafferano", R=Rz(-s * 25), seg=10, an=7)
            E(c, s * .215, .300, .0, .058, .066, .03, "corallo", R=Rz(-s * 25), seg=9, an=6, cont=False)
        E(c, 0, .035, -.06, .28, .275, .17, "rame", seg=14, an=8)
        for s in (-1, 1):                                                # frangia con la riga in mezzo
            stoffa(c, [Vector((s * .01, .235, .07)), Vector((s * .11, .195, .135)), Vector((s * .215, .10, .09)), Vector((s * .262, -.01, .01))], [.045, .075, .062, .035], ["rame"], .8, 8, 4)
            for i in range(5):                                           # trecce sparse sul cuscino
                p = Vector((s * (.285 + .040 * i - .010 * i * i), -.075 - .078 * i, -.04 - .012 * i))
                E(c, *p, .062 - .004 * i, .052, .05, "rame", R=Rz(s * 25 * (1 if i % 2 else -1)), seg=7, an=4)
            p = Vector((s * .325, -.45, -.09))
            for q in (-1, 1):
                E(c, p.x + q * .052, p.y + .005, p.z + .02, .05, .036, .03, "petrolio", R=Rz(q * 25), seg=6, an=5)
            E(c, p.x, p.y, p.z + .035, .024, .024, .024, "petrolio_2", seg=6, an=5)
            Tu(c, [p + Vector((0, -.02, 0)), p + Vector((s * .012, -.10, 0))], [.036, .012], "rame", 6)
        for x, z in ((-.135, -.045), (-.105, -.075), (-.16, -.08), (.135, -.045), (.105, -.075), (.16, -.08)):
            decal(c, H, ellisse(.010, .010, 6), x, z, "rame", h=.007, anelli=(1.0,))
    else:
        for s in (-1, 1):                                                # orecchione sparse sul cuscino
            stoffa(c, [Vector((s * .15, .13, -.02)), Vector((s * .27, .10, -.01)), Vector((s * .33, -.04, -.03)), Vector((s * .33, -.17, -.05))], [.07, .095, .105, .05], ["nocciola_2"], .45, 8, 4)
        for x, y, g in ((-.05, .20, 18), (.02, .215, -4), (.08, .19, -26)):
            c.aggiungi(*tornio([(0, .05), (.12, 0)], 5), mat("nocciola_2"), M=T((x, y, .04)) @ Rz(g) @ Rx(-90))
        E(c, 0, -.12, .115, .115, .165, .105, "nocciola_3", seg=12, an=8)                                # musone lungo
        E(c, 0, -.235, .175, .058, .046, .046, "inchiostro", seg=10, an=7)
        E(c, -.018, -.222, .212, .014, .010, .008, "bianco", seg=6, an=4, cont=False)
        for s in (-1, 1):
            for z in (-.085, -.14):
                E(c, s * .115, z, .10, .055, .035, .03, "nocciola_3", R=Rz(-s * 20), seg=6, an=5)
    if faccia:
        _lineamenti(c, nome, faccia, H)
    return c


def _lineamenti(c, nome, faccia, H):
    ex, ez, er = {"nonno": (.098, .045, .050), "zia": (.098, .02, .052), "papa": (.108, .035, .052), "bambina": (.108, .005, .056), "cane": (.095, .055, .048)}[nome]
    cane, nonno = nome == "cane", nome == "nonno"
    bz = {"nonno": -.165, "zia": -.135, "papa": -.145, "bambina": -.135, "cane": 0}[nome]
    ciglio = {"nonno": "baffi", "zia": "castano", "papa": "bruno", "bambina": "rame", "cane": "nocciola_2"}[nome]
    # guance: rosse da caldo, lilla col brivido
    if not cane:
        for s in (-1, 1):
            decal(c, H, ellisse(.045, .032, 10), s * (ex + .062), ez - .085, "lilla" if faccia == "brivido" else "guancia", h=.006)
    for s in (-1, 1):
        x = s * ex
        if faccia == "dorme":
            tratto(c, H, arco(x, ez + .012, er * .95, er * .75, 200, 340), .0125)
            if nome in ("zia", "bambina"):                               # ciglia
                for a in (215, 325):
                    p = (x + er * .95 * math.cos(rad(a)), ez + .012 + er * .75 * math.sin(rad(a)))
                    tratto(c, H, [p, (p[0] + .022 * math.cos(rad(a)), p[1] - .018)], .008)
            if nonno:
                tratto(c, H, arco(x, ez + .045, .062, .035, 160, 20, 6), .021, ciglio)
            else:
                tratto(c, H, arco(x, ez + .060, .048, .022, 155, 25, 6), .012, ciglio)
        elif faccia == "brivido":                                        # occhi strizzati > <
            tratto(c, H, [(x + s * .045, ez + .034), (x - s * .035, ez), (x + s * .045, ez - .034)], .013)
            tratto(c, H, [(x - s * .045, ez + .082), (x + s * .05, ez + .058)], .021 if nonno else .013, ciglio)
        else:                                                            # sveglio e offeso
            decal(c, H, ellisse(er * 1.12, er * 1.18, 14), x, ez, "inchiostro", h=.006)
            decal(c, H, ellisse(er * .96, er * 1.02, 14), x, ez, "bianco", h=.011)
            decal(c, H, ellisse(er * .46, er * .50, 10), x + .010, ez - .012, "inchiostro", h=.016)
            decal(c, H, ellisse(er * .15, er * .15, 6), x + .002, ez + .004, "bianco", h=.021, anelli=(1.0,))
            # palpebra pesante e sopracciglio arrabbiato
            decal(c, H, arco(x, ez, er * 1.12, er * 1.18, 18 if s > 0 else -12, 192 if s > 0 else 162, 10), 0, 0, "nocciola_2" if cane else "palpebra", h=.022)
            tratto(c, H, [(x - s * .058, ez + .030), (x + s * .058, ez + .082)], .024 if nonno else .0165, ciglio, h=.02)
    if not cane:                                                         # naso
        r = {"nonno": .052, "zia": .032, "papa": .042, "bambina": .026}[nome]
        p = ST @ sup(H, 0, ez - .058, -.005)
        E(c, p.x, p.y, p.z, r, r * .9, r, "naso" if faccia != "brivido" else "naso_freddo", seg=9, an=7)
    if cane:                                                             # la bocca sta sotto il musone
        P = lambda x, y, z=.0: (x, y, z)
        if faccia == "dorme":
            E(c, .055, -.275, .10, .034, .050, .018, "guancia", seg=8, an=5)                             # lingua che scappa
        elif faccia == "brivido":
            pti = [(-.085 + .0243 * i, -.180 + (.012 if i % 2 else -.012), .195) for i in range(8)]
            Tu(c, pti, .010, "inchiostro", 5, cont=False)
            for s in (-1, 1):
                E(c, s * .15, -.02, .125, .036, .026, .02, "lilla", seg=8, an=5, cont=False)
        else:
            Tu(c, [(-.07, -.190, .180), (-.035, -.165, .205), (0, -.158, .212), (.035, -.165, .205), (.07, -.190, .180)], .011, "inchiostro", 5, cont=False)
    elif faccia == "dorme":
        if nonno or nome == "papa":                                      # russano
            decal(c, H, ellisse(.036, .034, 10), 0, bz - .008, "bocca", h=.010)
        else:
            tratto(c, H, arco(0, bz + .03, .045, .032, 205, 335), .011)
    elif faccia == "brivido":
        L, a = (.062, .026) if nonno else (.078, .032)
        decal(c, H, [(-L, -a), (L, -a), (L * 1.05, 0), (L, a), (-L, a), (-L * 1.05, 0)], 0, bz, "inchiostro", h=.008)
        decal(c, H, [(-L * .87, -a * .68), (L * .87, -a * .68), (L * .87, a * .68), (-L * .87, a * .68)], 0, bz, "bianco", h=.013)
        zz = [(-L * .87 + L * 1.74 * i / 7, bz + (a * .36 if i % 2 else -a * .36)) for i in range(8)]
        tratto(c, H, zz, .0065, h=.016)
    else:
        tratto(c, H, arco(0, bz - .036, .062, .042, 155, 25), .0135, h=.012)
        if nome in ("zia", "bambina"):
            tratto(c, H, arco(0, bz - .068, .024, .010, 200, 340, 5), .008, h=.010)
    if nonno:                                                            # baffoni bianchi
        su = {"dorme": 0, "brivido": .012, "offeso": -.018}[faccia]
        for s in (-1, 1):
            a = [sup(H, s * x, z, .012) for x, z in ((.012, -.078), (.075, -.092), (.140, -.105 + su * .5), (.195, -.075 + su))]
            stoffa(c, [ST @ p for p in a], [.034, .050, .040, .010], ["baffi"], .8, 8, 3)


COL.update({"palpebra": "#EBA594", "naso": "#F0A08F", "naso_freddo": "#C9A3CC"})


def dormiente(nome, posa="disteso", faccia="dorme", freddo_spalle=0.0, freddo_piedi=0.0):
    """I pezzi già al loro posto, con l'origine in comune: {"tronco", "braccia", "piedi", "spalle", "testa"}."""
    an = ancore(nome, posa)
    k = TAGLIA[nome]
    out = {"tronco": tronco(nome, posa)}
    if nome != "cane":
        out["braccia"] = braccia(nome, posa, freddo_spalle).trasforma(T((0, 0, .015)))
    for n, pezzo, z, kk in (("piedi", piedi(nome, freddo_piedi), 0, 1), ("spalle", spalle(nome, freddo_spalle), .015, 1), ("testa", testa(nome, faccia), .24 * k, k)):
        x, y, g = an[n]
        out[n] = pezzo.trasforma(T((x, y, z)) @ Rz(g) @ Sc(kk, kk, kk))
    return out


def cane_arrivo():
    """Il bassotto che arriva al letto con la sua copertina arrotolata in bocca, visto dall'alto; va verso +Y."""
    c = Costruttore()
    n, n2, n3 = "nocciola", "nocciola_2", "nocciola_3"
    for x, y, g in ((-.215, .14, 25), (.215, .26, -12), (-.20, -.46, 12), (.21, -.34, -25)):                 # zampe corte in corsa
        E(c, x, y, .07, .075, .115, .06, n3, R=Rz(g), seg=8, an=6)
    stoffa(c, [Vector((0, .30, .18)), Vector((.02, 0, .19)), Vector((-.02, -.30, .19)), Vector((0, -.52, .17))], [.16, .185, .185, .12], [n], .85, 10, 4)
    stoffa(c, [Vector((.005, .20, .19)), Vector((.02, 0, .195)), Vector((-.02, -.32, .195))], [.200, .212, .205], ["bigodini", "crema"], .86, 11, 4, 2)      # il maglioncino
    for y, x in ((.20, .005), (-.32, -.02)):
        Tu(c, [(x, y - .02, .19), (x, y + .02, .19)], .212, "corallo_scuro", 11, piatto=.88)
    for i in range(5):
        for s in (-1, 1):
            c.aggiungi(*tornio([(0, .055), (.11, 0)], 5), mat(n if i % 2 else n2), M=T((s * .15, .20 - .15 * i, .15)) @ Rz(-s * 125) @ Rx(-90))
    stoffa(c, [Vector((0, -.52, .18)), Vector((.07, -.66, .24)), Vector((.17, -.74, .28))], [.05, .042, .014], [n2], 1, 7, 4)
    E(c, 0, .43, .27, .175, .17, .15, n, seg=12, an=8)                                                   # testa vista da sopra
    for s in (-1, 1):
        stoffa(c, [Vector((s * .12, .48, .35)), Vector((s * .22, .43, .30)), Vector((s * .27, .30, .22)), Vector((s * .26, .20, .18))], [.05, .075, .085, .04], [n2], .5, 8, 3)
        E(c, s * .085, .53, .375, .036, .040, .030, "bianco", seg=8, an=6)
        E(c, s * .080, .548, .398, .021, .024, .016, "inchiostro", seg=7, an=5, cont=False)
    E(c, 0, .62, .25, .085, .13, .075, n3, seg=10, an=7)
    # la copertina arrotolata, di traverso in bocca
    M = T((0, .70, .20)) @ Ry(90)
    for i, col in enumerate(("corallo", "crema", "petrolio", "crema", "corallo")):
        z = -.30 + .12 * i
        c.aggiungi(*tornio([(z, .098), (z + .12, .098)], 10), mat(col), M=M)
    for s in (-1, 1):
        c.aggiungi(*tornio([(0, .075), (.012, .070)], 10), mat("crema_2"), M=T((s * .30, .70, .20)) @ Ry(s * 90), contorno=False)
        c.aggiungi(*tornio([(0, .040), (.020, .036)], 8), mat("corallo"), M=T((s * .30, .70, .20)) @ Ry(s * 90), contorno=False)
    E(c, 0, .735, .285, .046, .040, .036, "inchiostro", seg=8, an=6)
    return c


def arrivo(nome):
    """Chi arriva più tardi, visto da sopra mentre cammina in punta di piedi col cuscino in braccio; va verso +Y. Origine fra i piedi."""
    if nome == "cane":
        return cane_arrivo()
    c, k, P_ = Costruttore(), TAGLIA[nome], PIGIAMA[nome]
    V = Vector
    corpo = {"nonno": "crema", "zia": "corallo", "papa": "crema", "bambina": "zafferano"}[nome]
    largo = {"nonno": 1.0, "zia": 1.0, "papa": 1.16, "bambina": .98}[nome] * k
    piede = {"nonno": "calzini", "bambina": "zafferano"}.get(nome, "pelle")
    for s, y in ((-1, .20), (1, -.30)):                                  # un passo
        E(c, s * .12 * k, y, .06, .072 * k, .125 * k, .05, piede, seg=9, an=6)
    E(c, 0, -.10, .26, .235 * largo, .20 * k, .20, corpo, seg=12, an=8)
    if nome == "papa":
        for y in (-.20, -.06):
            stoffa(c, [V((-.20, y, .40)), V((0, y - .02, .465)), V((.20, y, .40))], [.02, .03, .02], ["petrolio"], .6, 6, 4, cont=False)
    st = P_["manica"]
    stoffa(c, [V((-.27 * largo, -.02, .36)), V((0, .01, .40)), V((.27 * largo, -.02, .36))], [.105 * k, .135 * k, .105 * k], st, .9, 10, 5, 2)
    for s in (-1, 1):
        stoffa(c, [V((s * .27 * largo, -.02, .36)), V((s * .31 * largo, .15, .36)), V((s * .20 * largo, .30, .38))], [.098 * k, .088 * k, .072 * k], st, 1, 9, 3, 2)
    _cuscino(c, 0, .36, .33, .60 * k ** .5, .30, .13, "bianco", 3)
    for s in (-1, 1):
        E(c, s * .17 * k, .335, .46, .065 * k, .058 * k, .04, "pelle", seg=9, an=6)
    z = .60
    rx, _, rz = VOLTO[nome]
    rx, rz = rx * k * .92, rz * k * .84
    E(c, 0, .06, z, rx, rz, .20, "pelle", seg=14, an=9)
    E(c, 0, .06 + rz * .98, z + .02, .045 * k, .055 * k, .045, "naso", seg=8, an=6)
    for s in (-1, 1):
        E(c, s * rx * .98, .05, z - .01, .040, .055, .05, "pelle", seg=8, an=6)
    if nome == "nonno":
        for s in (-1, 1):
            stoffa(c, [V((s * .02, .285 * k + .04, z)), V((s * .12, .27 * k + .04, z)), V((s * .19, .20 * k + .04, z - .02))], [.035, .045, .012], ["baffi"], .8, 7, 3)
        E(c, 0, .02, z + .05, rx * 1.10, rz * 1.02, .17, "petrolio", seg=14, an=8)
        stoffa(c, [V((0, .03, z + .16)), V((.05, -.12, z + .20)), V((.13, -.28, z + .12)), V((.17, -.40, z + .02))], [.20, .16, .095, .035], ["crema", "petrolio"], .8, 11, 3, 2)
        E(c, .18, -.44, z + .02, .072, .072, .07, "zafferano", seg=8, an=6)
    elif nome == "zia":
        E(c, 0, .02, z + .05, rx * 1.08, rz * 1.05, .17, "castano", seg=14, an=8)
        for x, y, h, g in ((0, .10, .20, 0), (0, -.02, .215, 0), (0, -.14, .17, 0), (-.165, .06, .14, 90), (.165, .06, .14, 90), (-.165, -.09, .13, 80), (.165, -.09, .13, 100)):
            M = T((x, y, z + h)) @ Rz(g) @ Ry(90)
            c.aggiungi(*tornio([(-.075, .044), (-.06, .055), (.06, .055), (.075, .044)], 9), mat("bigodini"), M=M)
            for q in (-.03, .03):
                c.aggiungi(*tornio([(q - .008, .059), (q + .008, .059)], 9), mat("crema"), M=M, contorno=False)
    elif nome == "papa":
        E(c, 0, .01, z + .05, rx * 1.06, rz * 1.02, .16, "bruno", seg=14, an=8)
        for x, y, r in ((-.13, .08, .09), (0, .11, .10), (.13, .07, .09), (-.10, -.07, .10), (.09, -.08, .10), (0, 0, .11)):
            E(c, x, y, z + .15, r, r * .9, r * .7, "bruno", seg=8, an=6)
        Tu(c, [(.02, -.03, z + .22), (.05, -.10, z + .27), (.12, -.13, z + .27)], [.03, .024, .008], "bruno", 6)
    else:
        E(c, 0, .13, z + .03, rx * .92, rz * .74, .17, "rame", seg=12, an=8)
        E(c, 0, -.01, z + .05, rx * 1.18, rz * 1.10, .18, "zafferano", seg=14, an=8)
        for s in (-1, 1):
            E(c, s * .15, -.02, z + .20, .070, .050, .07, "corallo", seg=9, an=6)
            for i in range(3):                                           # trecce che ballano
                E(c, s * (.235 + .055 * i), .10 - .045 * i, z - .05, .050 - .005 * i, .044, .04, "rame", R=Rz(s * 30), seg=7, an=5)
            E(c, s * .385, -.03, z - .05, .036, .030, .03, "petrolio", seg=6, an=5)
    return c


# ---------------------------------------------------------------------------
# Disturbi e segnali
# ---------------------------------------------------------------------------
POSE_MANO = ["prende", "tira"]
SOGNI = ["pecora", "dolce", "barca", "osso"]


def mano(posa="prende", chi=None):
    """Mano che afferra il lembo, vista dall'alto: il braccio arriva da +Y, le dita puntano a -Y.
    Origine dove la mano tocca la stoffa. «prende»: aperta, sta per afferrare. «tira»: pugno chiuso sulla stoffa."""
    c = Costruttore()
    if chi == "cane":                                                  # la zampona del bassotto
        stoffa(c, [Vector((.02, .80, .13)), Vector((0, .50, .14)), Vector((0, .22, .15))], [.15, .15, .165], ["nocciola"], .85, 10, 4)
        E(c, 0, .08, .16, .20, .185, .13, "nocciola_3", seg=12, an=8)
        for i in (-1, 0, 1):
            E(c, i * .115, (-.085 if posa == "prende" else -.045) + .03 * abs(i), .17, .070, .080 if posa == "prende" else .060, .075, "nocciola_3", seg=9, an=6)
            E(c, i * .115, (-.165 if posa == "prende" else -.100) + .03 * abs(i), .18, .024, .034, .026, "nocciola_2", seg=6, an=5)
        return c
    maniche, polso = (["crema", "petrolio"], "crema") if chi is None else (PIGIAMA[chi]["manica"], PIGIAMA[chi]["polso"])
    stoffa(c, [Vector((.02, .98, .13)), Vector((0, .72, .14)), Vector((0, .46, .14))], [.15, .16, .175], maniche, .85, 10, 4, 2)
    Tu(c, [(0, .49, .14), (0, .41, .14)], .185, polso, 12, piatto=.85)
    Tu(c, [(0, .43, .14), (0, .27, .14)], [.095, .10], "pelle", 9, piatto=.9)
    if posa == "prende":
        E(c, 0, .17, .14, .155, .165, .085, "pelle", seg=12, an=8)
        for i, (x, g, L) in enumerate(((-.115, -20, .20), (-.042, -7, .245), (.035, 6, .235), (.108, 20, .185))):
            M = T((x, .075, .15)) @ Rz(g)
            Tu(c, [(0, .02, 0), (0, -L * .5, .035), (0, -L, -.005)], [.047, .045, .038], "pelle", 8, M=M)
            E(c, 0, -L * .96, .030, .024, .030, .012, "unghia", seg=7, an=5, cont=False, M=M)
        Tu(c, [(.12, .20, .14), (.235, .13, .15), (.262, .035, .14)], [.056, .050, .040], "pelle", 8)
        E(c, .262, .045, .178, .024, .030, .012, "unghia", seg=7, an=5, cont=False)
    else:
        for i, (x, g) in enumerate(((-.16, 38), (-.055, 12), (.06, -10), (.165, -36))):                    # stoffa strizzata che esce dal pugno
            M = T((x * .5, -.015, .10)) @ Rz(-g)
            Tu(c, [(0, .03, .02), (0, -.10, .03), (0, -.25, 0)], [.045, .078, .050], "corallo" if i % 2 else "crema", 7, M=M)
        E(c, 0, .15, .15, .160, .150, .105, "pelle", seg=12, an=8)
        for i, x in enumerate((-.115, -.04, .038, .112)):
            Tu(c, [(x, .13, .235), (x * 1.04, .035, .262), (x * 1.04, -.040, .20), (x, -.045, .10)], [.044, .050, .046, .040], "pelle", 8)
        Tu(c, [(.14, .20, .16), (.185, .09, .21), (.09, .025, .275)], [.052, .050, .040], "pelle", 8)
        E(c, .095, .028, .312, .028, .022, .010, "unghia", seg=7, an=5, cont=False)
    return c


def starnuto(n=1):
    """Starnuto a fumetto, rivolto alla camera: 1 = lo sbuffo che parte, 2 = lo scoppio. Origine al centro."""
    c = Costruttore()
    if n == 1:
        st = [((.30 if i % 2 == 0 else .19) * math.sin(math.pi * i / 9), (.30 if i % 2 == 0 else .19) * math.cos(math.pi * i / 9)) for i in range(18)]
        lastra(c, st, 0, .05, "zafferano", cont=True)
        for x, y, r in ((0, 0, .13), (-.09, .05, .09), (.09, .05, .09), (-.07, -.07, .085), (.07, -.07, .085)):
            E(c, x, y, .07, r, r, .07, "crema", seg=9, an=6, cont=False)
        return c
    rnd = random.Random(7)
    for k, col, z in ((1.0, "corallo", 0), (.80, "zafferano", .04), (.58, "crema", .08)):
        st = []
        for i in range(24):
            r = (.62 + .07 * math.sin(i * 2.1) if i % 2 == 0 else .40) * k
            st.append((r * math.sin(math.pi * i / 12) * 1.08, r * math.cos(math.pi * i / 12) * .92))
        lastra(c, st, z, .05, col, cont=(k == 1.0))
    for x, y, r in ((0, .02, .17), (-.15, .06, .12), (.15, .05, .125), (-.08, -.10, .12), (.09, -.10, .11), (0, .14, .11)):
        E(c, x, y, .15, r, r, .09, "bianco", seg=9, an=6)
    for i in range(9):                                                   # goccioline che schizzano
        a = rad(40 * i + rnd.uniform(-8, 8))
        q = rnd.uniform(.70, .84)
        M = T((q * math.sin(a), q * math.cos(a) * .92, .04)) @ Rz(-math.degrees(a)) @ Rx(-90)
        c.aggiungi(*tornio([(-.055, 0), (-.035, .034), (0, .040), (.09, 0)], 7), mat("ghiaccio"), M=M)
    return c


def _ciambella(c, x, y, k):
    M = T((x, y, .13)) @ Rx(90) @ Sc(k, k, k)
    c.aggiungi(*toro(.62, .30, 16, 8), mat("larice_2"), M=M, contorno=False)
    c.aggiungi(*toro(.62, .25, 16, 7), mat("bigodini"), M=T((0, 0, .11 * k)) @ M, contorno=False)
    for i in range(9):
        a = rad(40 * i + 11)
        B(c, x + k * .62 * math.cos(a), y + k * .62 * math.sin(a), .13 + .36 * k, .19 * k, .07 * k, .05 * k, ("zafferano", "crema", "petrolio")[i % 3], .01, R=Rz(50 * i), cont=False)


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


def sogno(cosa="pecora"):
    """Bolla di sogno con il suo disegnino; origine nella bollicina più piccola, in basso a sinistra."""
    c = Costruttore()
    cx, cy = .46, .52
    for x, y, r in ((0, 0, .045), (.10, .13, .068)):
        E(c, x, y, .05, r, r, .04, "neve", seg=10, an=6)
    for i in range(9):                                                   # nuvola
        a = rad(40 * i)
        E(c, cx + .30 * math.cos(a), cy + .205 * math.sin(a), .05, .150, .135, .05, "neve", seg=10, an=6)
    E(c, cx, cy, .06, .36, .26, .055, "bianco", seg=16, an=7, cont=False)
    if cosa == "pecora":
        _pecorella(c, cx - .03, cy, .27, 0, z=.13, corpo="crema_2")
    elif cosa == "dolce":
        _ciambella(c, cx, cy, .165)
    elif cosa == "barca":
        lastra(c, [(cx - .20, cy - .05), (cx + .20, cy - .05), (cx + .13, cy - .15), (cx - .12, cy - .15)], .11, .04, "corallo")
        Tu(c, [(cx - .01, cy - .05, .14), (cx - .01, cy + .19, .14)], .012, "larice_scuro", 6, cont=False)
        lastra(c, [(cx + .015, cy - .02), (cx + .17, cy - .02), (cx + .015, cy + .18)], .11, .04, "zafferano")
        lastra(c, [(cx - .035, cy - .02), (cx - .14, cy - .02), (cx - .035, cy + .13)], .11, .04, "petrolio")
        for i in range(3):
            tr = [(cx - .19 + .13 * i + .013 * k, cy - .185 + .014 * math.sin(k * 1.05), .12) for k in range(9)]
            Tu(c, tr, .010, "petrolio_2", 5, cont=False)
    else:
        M = T((cx, cy, .13)) @ Rz(28)
        Tu(c, [(-.13, 0, 0), (.13, 0, 0)], .040, "crema_2", 8, cont=False, M=M)
        for s in (-1, 1):
            for q in (-1, 1):
                E(c, s * .155, q * .045, 0, .055, .052, .045, "crema_2", seg=9, an=6, cont=False, M=M)
    return c


# ---------------------------------------------------------------------------
# Oggetti in piedi: davanti verso -Y, origine alla base
# ---------------------------------------------------------------------------
def lampada(accesa=False):
    c = Costruttore()
    c.aggiungi(*tornio([(0, .17), (.03, .17), (.055, .13), (.07, .05), (.09, 0)], 12), mat("ottone"))
    c.aggiungi(*tornio([(.06, .03), (.12, .055), (.20, .11), (.28, .12), (.36, .07), (.42, .035), (.50, .03)], 12), mat("petrolio"))
    c.aggiungi(*tornio([(.245, .122), (.265, .122)], 12), mat("crema"), contorno=False)
    col = luminoso("luna", 1.3) if accesa else mat("crema_2")
    c.aggiungi(*tornio([(.44, .27), (.46, .275), (.76, .165), (.78, .15)], 14), col)
    for z, r in ((.45, .283), (.765, .172)):
        c.aggiungi(*tornio([(z - .015, r), (z + .015, r - .004)], 14), mat("corallo"), contorno=False)
    c.aggiungi(*tornio([(.78, .03), (.83, .03), (.85, 0)], 8), mat("ottone"))
    Tu(c, [(.12, -.10, .46), (.125, -.13, .32)], .008, "ottone", 5)
    E(c, .125, -.13, .30, .022, .022, .022, "corallo", seg=7, an=5)
    return c


def stufa():
    """Stufa di ghisa spenta, con la brina e i ghiaccioli."""
    c = Costruttore()
    for sx in (-1, 1):
        for sy in (-1, 1):
            Tu(c, [(sx * .25, sy * .16, .12), (sx * .30, sy * .20, 0)], [.045, .035], "ghisa", 6)
    B(c, 0, 0, .43, .66, .50, .62, "ghisa", .05)
    B(c, 0, 0, .77, .78, .60, .07, "ghisa_2", .025)
    B(c, 0, 0, .13, .72, .55, .06, "ghisa_2", .025)
    B(c, 0, -.255, .45, .44, .04, .38, "ghisa_2", .02)                    # sportello
    B(c, 0, -.280, .49, .30, .02, .19, "inchiostro", .008, cont=False)
    for x in (-.09, 0, .09):
        Tu(c, [(x, -.297, .40), (x, -.297, .58)], .011, "ghisa_2", 5, cont=False)
    c.aggiungi(*tornio([(0, .035), (.05, .028), (.06, 0)], 8), mat("ottone"), M=T((.17, -.27, .33)) @ Rx(90))
    c.aggiungi(*tornio([(.80, .13), (.84, .12), (.86, .10), (1.35, .10)], 10), mat("ghisa"), M=T((0, .08, 0)))
    for z in (1.02, 1.22):
        c.aggiungi(*tornio([(z, .118), (z + .045, .118)], 10), mat("ghisa_2"), M=T((0, .08, 0)))
    for x, y, r in ((-.26, -.12, .13), (-.10, -.18, .10), (.27, -.14, .11), (.27, .10, .12), (-.27, .12, .12)):     # neve sul piano
        E(c, x, y, .80, r, r * .8, .045, "neve", seg=9, an=6)
    for x, L in ((-.33, .20), (-.24, .32), (-.15, .17), (.20, .15), (.29, .28), (.35, .16)):              # ghiaccioli dal bordo
        c.aggiungi(*tornio([(-L, 0), (-L * .55, .022), (0, .045), (.02, .03)], 7), mat("ghiaccio"), M=T((x, -.30, .775)))
    return c


def sveglia():
    c = Costruttore()
    F = Rx(90)
    M = T((0, 0, .27))
    for s in (-1, 1):
        Tu(c, [(s * .13, 0, .10), (s * .19, 0, 0)], [.035, .028], "ottone", 6)
        N = M @ Ry(s * 34) @ T((0, 0, .235))                                # campanelle
        c.aggiungi(*tornio([(0, .115), (.025, .115), (.075, .085), (.10, .03), (.105, 0)], 11), mat("ottone"), M=N)
        c.aggiungi(*tornio([(.09, .022), (.13, .022), (.14, 0)], 7), mat("corallo"), M=N)
    c.aggiungi(*tornio([(-.09, .19), (-.07, .225), (.07, .225), (.09, .20)], 18), mat("corallo"), M=M @ F)
    c.aggiungi(*tornio([(.08, .182), (.100, .178)], 18), mat("crema"), M=M @ F, contorno=False)
    for i in range(12):
        a = rad(30 * i)
        L = .034 if i % 3 == 0 else .018
        B(c, .148 * math.sin(a), -.103, .27 + .148 * math.cos(a), .014 if i % 3 else .020, .008, L, "inchiostro", .002, R=Ry(30 * i), cont=False)
    for g, L, w in ((-55, .085, .020), (62, .125, .014)):
        B(c, L / 2 * math.sin(rad(g)), -.108, .27 + L / 2 * math.cos(rad(g)), w, .010, L, "inchiostro", .003, R=Ry(g), cont=False)
    E(c, 0, -.108, .27, .018, .012, .018, "corallo", seg=7, an=5, cont=False)
    Tu(c, [(0, 0, .49), (0, 0, .60)], .016, "ottone", 6)
    Tu(c, [(-.05, 0, .60), (.05, 0, .60)], .034, "ottone", 8)
    Tu(c, [(-.09, .02, .52), (-.07, .02, .68), (.07, .02, .68), (.09, .02, .52)], .014, "ottone", 6)
    return c


def lanterna(accesa=True):
    c = Costruttore()
    c.aggiungi(*tornio([(0, .14), (.05, .15), (.08, .11)], 10), mat("petrolio"))
    c.aggiungi(*tornio([(.08, .10), (.18, .125), (.30, .10)], 10), luminoso("luna", 1.0) if accesa else mat("ghisa_2"))
    c.aggiungi(*tornio([(.30, .13), (.33, .13), (.39, .06), (.42, .05), (.43, 0)], 10), mat("petrolio"))
    for i in range(4):
        a = rad(45 + 90 * i)
        Tu(c, [(.125 * math.cos(a), .125 * math.sin(a), .07), (.145 * math.cos(a), .145 * math.sin(a), .19), (.12 * math.cos(a), .12 * math.sin(a), .31)], .010, "ottone", 5)
    Tu(c, [(.12 * math.cos(rad(a)), 0, .38 + .17 * math.sin(rad(a))) for a in range(0, 181, 30)], .013, "ottone", 5)
    return c


def zaino(col="corallo", tasca="zafferano"):
    c = Costruttore()
    B(c, 0, 0, .29, .44, .28, .54, col, .08)
    B(c, 0, -.02, .53, .46, .32, .14, tasca, .05)
    B(c, 0, -.16, .19, .30, .10, .22, tasca, .035)
    for s in (-1, 1):
        B(c, s * .10, -.182, .43, .045, .02, .30, "crema", .006, cont=False)
        B(c, s * .10, -.195, .41, .06, .02, .05, "ottone", .006, cont=False)
        B(c, s * .245, 0, .17, .09, .18, .22, tasca, .03)
    M = T((-.33, -.02, .66)) @ Ry(90)                                      # materassino arrotolato sopra
    c.aggiungi(*tornio([(0, .10), (.66, .10)], 10), mat("petrolio"), M=M)
    for z in (.14, .50):
        c.aggiungi(*tornio([(z, .106), (z + .05, .106)], 10), mat("crema"), M=M, contorno=False)
    return c


def pantofola(col="corallo", tipo="pompon"):
    """Pantofola vista dall'alto, punta verso -Y (stesa: non va inclinata)."""
    c = Costruttore()
    lastra(c, [(x * .13 * (1.0 + .12 * (y < 0)), y * .24) for x, y in ellisse(1, 1, 16)], 0, .035, "larice_scuro", cont=True)
    lastra(c, [(x * .11, y * .215) for x, y in ellisse(1, 1, 16)], .03, .015, "crema")
    E(c, 0, -.10, .055, .15, .155, .085, col, seg=12, an=8)
    if tipo == "pompon":
        E(c, 0, -.10, .145, .055, .055, .045, "crema", seg=8, an=6)
    else:                                                                   # coniglietto
        for s in (-1, 1):
            Tu(c, [(s * .05, -.03, .12), (s * .075, .07, .13), (s * .09, .14, .10)], [.030, .038, .022], col, 7)
            E(c, s * .045, -.14, .122, .014, .016, .012, "inchiostro", seg=6, an=5, cont=False)
        E(c, 0, -.19, .108, .020, .016, .014, "corallo", seg=7, an=5, cont=False)
    return c


# ---------------------------------------------------------------------------
# Il lettone: 3 x 3,6, più testiera e pediera
# ---------------------------------------------------------------------------
POSTI = ["baita", "tenda", "nave", "castello"]
ALTEZZA_LETTO = .30
POSTI_LETTO = [-1.2, -.6, 0, .6, 1.2]


def _cuscino(c, x, y, z, w, h, s, col, gira=0):
    v, f = sfera(16, 7)
    q = lambda t, e: math.copysign(abs(t) ** e, t)
    out = []
    for px, py, pz in v:
        r = math.hypot(px, py)
        a = math.atan2(py, px)
        out.append((q(math.cos(a), .55) * r ** .75, q(math.sin(a), .55) * r ** .75, pz))
    c.aggiungi(out, f, mat(col), M=T((x, y, z)) @ Rz(gira) @ Sc(w / 2, h / 2, s))


def letto(posto="baita"):
    """Pezzi del letto con la stessa origine (centro del letto, a terra): telaio, lenzuolo, cuscini, testiera."""
    te, le, cu, ts = Costruttore(), Costruttore(), Costruttore(), Costruttore()
    lenz = {"baita": "lenzuolo", "tenda": "lenzuolo_tenda", "nave": "lenzuolo_nave", "castello": "lenzuolo_castello"}[posto]
    # lenzuolo liscio: una lastra sola col bordo bombato
    zt = ALTEZZA_LETTO
    prof = [(.10, .02), (zt - .06, .0), (zt - .02, .025), (zt, .075)]
    giri = [arrotondato(3.0 - 2 * d, 3.6 - 2 * d, .12, 5) for _, d in prof]
    n = len(giri[0])
    v = [(x, y, z) for (z, _), g in zip(prof, giri) for x, y in g]
    f = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(prof) - 1) for i in range(n)]
    f += [[(len(prof) - 1) * n + i for i in range(n)], list(reversed(range(n)))]
    le.aggiungi(v, f, mat(lenz))
    rnd = random.Random(3)
    for i, x in enumerate(POSTI_LETTO):
        _cuscino(cu, x, 1.44 + rnd.uniform(-.015, .015), zt + .05, .575, .50, .085, "crema", rnd.uniform(-5, 5))
    M = T((0, 1.84, .24)) @ Rx(30)                                         # la testiera è inclinata, così dall'alto si vede
    if posto == "tenda":
        for k, (z, r) in enumerate(((.10, .13), (.24, .10))):              # materasso gonfiabile: due salsicciotti
            a, g = anello(arrotondato(3.10 + .02 * k, 3.70 + .02 * k, .20, 5), r, 8)
            te.aggiungi(a, g, mat("muschio" if k == 0 else "calzini"), M=T((0, 0, z)))
        for i in range(7):
            x = -1.35 + .45 * i
            E(ts, x, .20, .08, .235, .24, .13, "calzini" if i % 2 else "calzini_2", M=M, seg=10, an=7)
        Tu(ts, [(-1.55, -.02, .04), (1.55, -.02, .04)], .08, "muschio", 8, M=M)
        c_ = te
        c_.aggiungi(*tornio([(0, .06), (.05, .06), (.07, .04), (.10, .04), (.11, 0)], 9), mat("corallo"), M=T((1.60, -1.60, .24)) @ Ry(50))
        return {"telaio": te, "lenzuolo": le, "cuscini": cu, "testiera": ts}
    legno, chiaro, scuro = {"baita": ("larice", "larice_2", "larice_scuro"), "nave": ("panna", "crema", "panna_2"), "castello": ("larice_scuro", "larice", "bruno")}[posto]
    for s in (-1, 1):                                                       # sponde
        B(te, s * 1.555, 0, .17, .11, 3.62, .24, legno, .03)
        B(te, s * 1.555, -1.88, .24, .19, .19, .48, chiaro, .04)            # gambe della pediera
        if posto == "baita":
            E(te, s * 1.555, -1.88, .52, .10, .10, .08, chiaro)
        elif posto == "castello":
            E(te, s * 1.555, -1.88, .53, .10, .10, .09, "ottone")
        else:
            E(te, s * 1.555, -1.88, .49, .07, .07, .06, "ottone")
    B(te, 0, -1.88, .22, 2.96, .13, .34, legno, .035)
    B(te, 0, -1.88, .40, 3.0, .17, .05, chiaro, .02)
    if posto == "baita":
        alto = [(-1.60, 0), (1.60, 0), (1.60, .34)] + [(1.40 - 2.8 * i / 16, .36 + .20 * math.sin(math.pi * i / 16) ** .8) for i in range(17)] + [(-1.60, .34)]
        lastra(ts, alto, 0, .09, legno, cont=True, M=M)
        bordo = [(p[0], p[1], .09) for p in alto[2:]]
        Tu(ts, bordo, .045, chiaro, 7, M=M)
        for x, k in ((0, .125), (-.52, .10), (.52, .10), (-1.0, .085), (1.0, .085)):       # cuori scolpiti
            y = .20 + .10 * math.sin(math.pi * (x + 1.4) / 2.8)
            lastra(ts, cuore(k * 1.22, x, y), .085, .022, chiaro, M=M)
            lastra(ts, cuore(k * .92, x, y), .105, .008, scuro, M=M)
        for s in (-1, 1):
            Tu(ts, [(s * 1.58, -.05, .05), (s * 1.58, .40, .05)], .085, chiaro, 8, M=M)
            E(ts, s * 1.58, .47, .05, .11, .11, .11, chiaro, M=M)
    elif posto == "nave":
        lastra(ts, [(-1.60, 0), (1.60, 0), (1.60, .40), (1.45, .48), (-1.45, .48), (-1.60, .40)], 0, .09, legno, cont=True, M=M)
        for i in range(7):
            B(ts, -1.35 + .45 * i, .22, .092, .018, .36, .012, scuro, .003, M=M, cont=False)
        Tu(ts, [(-1.58, .47, .08), (1.58, .47, .08)], .042, "ottone", 8, M=M)
        ts.aggiungi(*toro(.135, .050, 18, 8), mat("corallo"), M=M @ T((0, .22, .13)) @ Rx(90))
        for i in range(4):
            a = rad(45 + 90 * i)
            B(ts, .135 * math.cos(a), .22 + .135 * math.sin(a), .13, .11, .06, .108, "crema", .012, R=Rz(45 + 90 * i), M=M, cont=False)
        for s in (-1, 1):
            for x in (.62, 1.10):                                           # ancorette di ottone
                q = s * x
                Tu(ts, [(q, .10, .115), (q, .32, .115)], .015, "ottone", 5, M=M, cont=False)
                Tu(ts, [(q - .085, .18, .115), (q - .06, .115, .115), (q, .09, .115), (q + .06, .115, .115), (q + .085, .18, .115)], .015, "ottone", 5, M=M, cont=False)
                Tu(ts, [(q - .045, .28, .115), (q + .045, .28, .115)], .013, "ottone", 5, M=M, cont=False)
    else:
        punte = [(-1.60, 0), (1.60, 0), (1.60, .30), (1.30, .30), (1.18, .42), (1.0, .32), (.62, .36), (.38, .50), (.16, .44), (0, .58), (-.16, .44), (-.38, .50), (-.62, .36), (-1.0, .32), (-1.18, .42), (-1.30, .30), (-1.60, .30)]
        lastra(ts, punte, 0, .09, legno, cont=True, M=M)
        Tu(ts, [(p[0], p[1], .09) for p in punte[2:]], .034, "ottone", 7, M=M)
        for i in range(7):                                                  # imbottitura di velluto
            x = -1.23 + .41 * i
            E(ts, x, .17, .09, .19, .13, .05, "prugna_2", M=M, seg=10, an=6)
            E(ts, x, .17, .14, .026, .026, .02, "ottone", M=M, seg=7, an=5, cont=False)
        for x in (0, -1.18, 1.18):
            E(ts, x, .60 if x == 0 else .45, .09, .055, .055, .055, "corallo", M=M, seg=8, an=6)
    return {"telaio": te, "lenzuolo": le, "cuscini": cu, "testiera": ts}


# ---------------------------------------------------------------------------
# Finestre (l'orologio della notte) e cornici attorno al letto
# ---------------------------------------------------------------------------
LUCI = ["notte", "alba"]


def _fascia(c, x0, x1, basso, alto, z, spess, col, n=18):
    """Striscia fra due curve y = basso(x) e y = alto(x), saltando dove si toccano."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    su = [(x, max(alto(x), basso(x) + .001)) for x in xs]
    giu = [(x, basso(x)) for x in reversed(xs)]
    lastra(c, giu + su, z, spess, col)


def _fiocchi(c, dentro, z, n, seme, col):
    rnd = random.Random(seme)
    k = 0
    while k < n:
        x, y = rnd.uniform(-.5, .5), rnd.uniform(0, 1.0)
        if dentro(x, y):
            r = rnd.uniform(.010, .018)
            c.aggiungi(*tornio([(0, r), (.006, r * .8)], 6), col, M=T((x, y, z)), contorno=False)
            k += 1


def finestra(posto="baita", luce="notte", onda=0):
    """La finestra del posto, stesa come tutto il resto: origine a metà del davanzale, larga circa 0,95.
    notte e alba hanno la stessa forma, per la dissolvenza. onda (0, 1, 2) conta solo per l'oblò della nave."""
    c = Costruttore()
    al = luce == "alba"
    cielo, cielo2 = (luminoso("cielo_alba", .55), luminoso("cielo_alba_2", .5)) if al else (luminoso("cielo_notte", .5), luminoso("cielo_notte_2", .5))
    monte = luminoso("monte_alba", .4) if al else mat("monte_notte")
    astro = luminoso("bianco" if al else "luna", .9)
    neve = luminoso("neve", .35)
    if posto == "baita":
        w, h = .40, .56
        su, giu = (lambda x: h), (lambda x: 0.0)
        lastra(c, ret(-w, w, 0, h), .02, .02, cielo)
        _fascia(c, -w, w, giu, lambda x: .24 + .05 * math.sin(x * 6 + 1), .04, .006, cielo2)
        c.aggiungi(
            *tornio([(0, .062 if not al else .090), (.006, .060 if not al else .088)], 16), astro, M=T((.21 if not al else -.20, .42 if not al else .43, .048)), contorno=False)
        _fascia(c, -w, w, giu, lambda x: max(.24 - abs(x + .20) * .62, .20 - abs(x - .18) * .55, .07), .052, .008, monte, 24)
        _fascia(c, -w, w, giu, lambda x: .055 + .025 * math.sin(x * 9), .062, .008, neve)
        _fiocchi(c, lambda x, y: abs(x) < w - .03 and .10 < y < h - .03, .072, 14, 5, neve)
        for x in (-w - .03, w + .03):
            B(c, x, h / 2, .07, .09, h + .16, .12, "larice_2", .02)
        for y in (-.03, h + .03):
            B(c, 0, y, .072, 2 * w + .22, .09, .12, "larice_2", .02)
        B(c, 0, h / 2, .075, .035, h, .05, "larice_2", .01)
        B(c, 0, h * .55, .076, 2 * w, .035, .05, "larice_2", .01)
        for i, x in enumerate((-.34, -.18, -.02, .15, .31)):                # neve sul davanzale
            E(c, x, .005 + .012 * (i % 2), .11, .115, .055 + .012 * (i % 2), .055, "neve", seg=9, an=6)
        for s in (-1, 1):                                                   # tendine
            P = [[(s * (w + .16 - .10 * u), h + .06 - (h + .10) * t, .15 + .022 * (1 if (i % 2) else -1)) for t in (0, .5, 1)] for i, u in enumerate([k / 6 for k in range(7)])]
            foglio(c, P if s > 0 else list(reversed(P)), .02, "corallo", "corallo")
            B(c, s * (w + .115), .20, .175, .15, .05, .06, "crema", .015)
        Tu(c, [(-w - .24, h + .085, .17), (w + .24, h + .085, .17)], .022, "ottone", 7)
    elif posto == "tenda":
        w, h = .46, .66
        su = lambda x: h * (1 - abs(x) / w) + .001
        lastra(c, [(-w, 0), (w, 0), (0, h)], .02, .02, cielo)
        _fascia(c, -w, w, lambda x: 0, lambda x: min(su(x), .26 + .04 * math.sin(x * 7)), .04, .006, cielo2, 24)
        c.aggiungi(*tornio([(0, .055 if not al else .085), (.006, .052 if not al else .082)], 16), astro, M=T((.05 if not al else -.04, .38 if not al else .20, .046)), contorno=False)
        _fascia(c, -w, w, lambda x: 0, lambda x: min(su(x), .08 + .10 * abs(math.sin(x * 13 + .6))), .052, .008, monte, 40)      # abeti
        if not al:
            _fiocchi(c, lambda x, y: y > .22 and y < su(x) - .08, .062, 7, 9, neve)
        for s in (-1, 1):                                                   # lembi aperti e arrotolati
            Tu(c, [(s * .02, h + .03, .09), (s * w * .52, h * .50, .10), (s * (w + .03), .0, .09)], [.030, .055, .075], "telo_3", 8)
            Tu(c, [(s * w * .60, h * .50 - .02, .13), (s * w * .44, h * .43, .13)], .030, "crema", 6)
        Tu(c, [(-w - .10, -.02, .05), (w + .10, -.02, .05)], .035, "telo_3", 7)
    elif posto == "nave":
        R = .33
        cy = R
        su = lambda x: cy + math.sqrt(max(R * R - x * x, 0))
        giu = lambda x: cy - math.sqrt(max(R * R - x * x, 0))
        c.aggiungi(*tornio([(.02, R), (.04, R)], 24), cielo, M=T((0, cy, 0)), contorno=False)
        c.aggiungi(*tornio([(0, .055 if not al else .085), (.006, .052 if not al else .082)], 16), astro, M=T((-.10, cy + (.15 if not al else .08), .042)), contorno=False)
        a = (-.10, 0, .12)[onda]                                            # l'onda sale, e intanto cammina
        m1, m2 = (luminoso("mare_alba", .3), luminoso("mare_alba_2", .3)) if al else (luminoso("mare", .35), luminoso("mare_2", .35))
        o1 = lambda x: cy + a + .035 + .045 * math.sin(x * 11 + onda * 1.6)
        o2 = lambda x: cy + a - .075 + .040 * math.sin(x * 13 + 2 + onda * 2.0)
        taglia = lambda o: (lambda x: max(min(su(x), o(x)), giu(x)))
        _fascia(c, -R, R, giu, taglia(o1), .052, .008, m1, 32)
        cr = [(x, o1(x), .066) for x in [-.30 + .03 * i for i in range(21)] if abs(o1(x) - cy) < math.sqrt(R * R - x * x) - .02]
        Tu(c, cr, .013, "neve", 5, cont=False)
        _fascia(c, -R, R, giu, taglia(o2), .064, .008, m2, 32)
        c.aggiungi(*toro(R + .035, .060, 26, 8), mat("ottone"), M=T((0, cy, .07)) @ Rx(90))
        for i in range(8):
            b = rad(45 * i + 22)
            E(c, (R + .035) * math.cos(b), cy + (R + .035) * math.sin(b), .13, .022, .022, .016, "crema", seg=7, an=5, cont=False)
        B(c, R + .11, cy, .08, .10, .13, .08, "ottone", .02)
    else:
        w, h = .30, .74
        su = lambda x: .30 + math.sqrt(max(.36 - (abs(x) + .30) ** 2, 0)) * .85          # sesto acuto
        giu = lambda x: 0.0
        _fascia(c, -w, w, giu, su, .02, .02, cielo, 24)
        _fascia(c, -w, w, giu, lambda x: .26 + .03 * math.sin(x * 9), .04, .006, cielo2)
        c.aggiungi(*tornio([(0, .055 if not al else .080), (.006, .052 if not al else .078)], 16), astro, M=T((.11 if not al else -.10, .46 if not al else .25, .046)), contorno=False)
        _fascia(c, -w, w, giu, lambda x: .10 + (.10 if (int((x + 1) * 18) % 4 < 2) and x > .02 else 0) + .05 * max(0, 1 - abs(x + .15) * 8), .052, .008, monte, 40)
        arc = [(x, su(x)) for x in [-w + 2 * w * i / 14 for i in range(15)]]
        Tu(c, [(-w, 0, .07)] + [(x, y, .07) for x, y in arc] + [(w, 0, .07)], .052, "pietra_3", 7)
        for i in range(5):
            Tu(c, [(-w + .15 * i, .0, .068), (-w + .15 * (i + 1), .15 * .9, .068)], .008, "inchiostro", 4, cont=False) if i < 4 else None
            Tu(c, [(w - .15 * i, .0, .069), (w - .15 * (i + 1), .15 * .9, .069)], .008, "inchiostro", 4, cont=False) if i < 4 else None
        Tu(c, [(0, 0, .075), (0, su(0), .075)], .018, "inchiostro", 6, cont=False)
        B(c, 0, -.03, .08, 2 * w + .26, .09, .14, "pietra_3", .02)
        for s in (-1, 1):                                                   # imposta socchiusa: di qui entra lo spiffero
            lastra(c, [(s * (w + .06), .02), (s * (w + .20), .06), (s * (w + .20), .44), (s * (w + .06), .36)], .10, .03, "larice", cont=True)
    return c


def spiffero():
    """Tre riccioli d'aria del castello, lunghi circa 0,9 verso -Y. Origine alla finestra."""
    c = Costruttore()
    for x, L, k in ((-.16, .62, 1), (.02, .86, -1), (.20, .58, 1)):
        pti = [Vector((x + .05 * math.sin(i * .9), -L * i / 8, .05)) for i in range(9)]
        o = pti[-1]
        for i in range(1, 9):                                               # ricciolo in fondo
            a = rad(38 * i)
            r = .10 * (1 - .07 * i)
            pti.append(Vector((o.x + k * (.10 - r * math.cos(a)), o.y - r * math.sin(a), .05)))
        Tu(c, pti, [.014 + .024 * math.sin(math.pi * min(1, (i + 1) / 12)) for i in range(len(pti))], "neve", 6, cont=False)
    return c


def _assi(c, w, h, passo, colori, seme, lungo=1.6, z=0.0, M=I4):
    """Pavimento di assi verticali, sfalsate."""
    rnd = random.Random(seme)
    n = math.ceil(w / passo)
    for i in range(n):
        x0 = -w / 2 + i * w / n
        y = -h / 2
        L = rnd.uniform(.5, 1) * lungo
        while y < h / 2 - .01:
            y1 = min(h / 2, y + L)
            if h / 2 - y1 < .25:
                y1 = h / 2
            lastra(c, ret(x0 + .007, x0 + w / n - .007, y + .007, y1 - .007), z, .03, rnd.choice(colori), M=M)
            y, L = y1, lungo * rnd.uniform(.8, 1.2)


def cornice(posto="baita", larga=3.7, alta=6.5, letto_su=0.0, luci=True):
    """La stanza attorno al letto: {"pavimento", "parete", "oggetti"}. Origine al centro del letto.
    La parete col posto della finestra comincia a PARETE; larga e alta si cambiano per la vista orizzontale."""
    pav, par, ogg = Costruttore(), Costruttore(), Costruttore()
    y0, y1 = -alta / 2 - letto_su, alta / 2 - letto_su
    M = T((0, -letto_su, 0))
    lastra(pav, ret(-larga / 2, larga / 2, y0, y1), -.05, .05, {"baita": "fondo", "tenda": "fondo", "nave": "fondo", "castello": "pietra_fuga"}[posto])
    X = larga / 2
    rnd = random.Random(11)
    if posto == "baita":
        _assi(pav, larga, alta, .30, ["asse_1", "asse_2", "asse_3"], 2, M=M)
        k = 0
        y = PARETE
        while y < y1:                                                       # parete di tronchi
            Tu(par, [(-X, y + .10, .02), (X, y + .10, .02)], .115, "tronchi" if k % 2 else "tronchi_2", 8, cont=False)
            y, k = y + .20, k + 1
        B(par, 0, PARETE - .02, .04, larga, .07, .10, "larice_scuro", .015)
        yt = -2.62
        for rx, ry, col, z in ((.86, .42, "petrolio", .032), (.72, .34, "crema_2", .040), (.58, .27, "corallo_scuro", .048), (.42, .19, "crema_2", .056), (.28, .12, "petrolio", .064)):
            lastra(ogg, [(x * rx, yt + y * ry) for x, y in ellisse(1, 1, 24)], z, .012, col, cont=(rx > .8))
        ogg.unisci(pantofola("corallo", "pompon"), T((-.17, -2.58, .076)) @ Rz(14))
        ogg.unisci(pantofola("calzini_2", "coniglio"), T((.24, -2.66, .076)) @ Rz(-38))
    elif posto == "tenda":
        n = 9
        for i in range(n):                                                  # telo a terra, a bande
            a = y0 + (y1 - y0) * i / n
            lastra(pav, ret(-X, X, a + .004, a + (y1 - y0) / n - .004), 0, .03, "telo_terra" if i % 2 else "telo_terra_2")
        for i in range(8):                                                  # parete di fondo: spicchi del telo arancio
            a, b = -X + larga * i / 8, -X + larga * (i + 1) / 8
            lastra(par, [(a, PARETE), (b, PARETE), (b * .72, y1), (a * .72, y1)], .02, .05, "telo" if i % 2 else "telo_2")
        for s in (-1, 1):
            lastra(par, [(s * X, PARETE), (s * X, y1), (s * X * .72, y1)], .015, .05, "telo_3")
            P = [[(s * (X - .16 * (1 - math.cos(math.pi / 2 * j / 3)) - .04 + .02 * math.sin(i * 1.3)), PARETE + (y0 - PARETE) * i / 12, .32 * (1 - j / 3)) for j in range(4)] for i in range(13)]
            foglio(par, P if s < 0 else list(reversed(P)), .03, "telo_2", "telo_2")
            for i in range(5):                                              # occhielli e tiranti
                E(par, s * (X - .10), 1.9 - 1.05 * i, .26, .035, .035, .02, "ottone", seg=8, an=5, cont=False)
        Tu(par, [(-X, PARETE, .08), (X, PARETE, .08)], .045, "telo_3", 7)
        ogg.unisci(zaino("corallo", "zafferano"), T((-1.15, -2.72, .06)) @ Rz(16) @ IN_PIEDI)
        ogg.unisci(zaino("petrolio", "petrolio_2"), T((-.42, -2.80, .06)) @ Rz(-12) @ IN_PIEDI @ Sc(.85, .85, .85))
        if luci:
            ogg.unisci(lanterna(), T((1.22, -2.75, .06)) @ IN_PIEDI)
    elif posto == "nave":
        _assi(pav, larga, alta, .24, ["ponte_1", "ponte_2", "ponte_3"], 5, 2.4, M=M)
        lastra(par, ret(-X, X, PARETE, y1), .02, .05, "panna_notte")
        for s in (-1, 1):
            lastra(par, ret(*sorted((s * X, s * (X - .10))), y0, PARETE), .02, .10, "panna_2")
            for i in range(13):
                E(par, s * (X - .05), y0 + .2 + (PARETE - y0 - .3) * i / 12, .12, .022, .022, .016, "crema", seg=7, an=5, cont=False)
        for x in (-.92, .92):
            B(par, x, (PARETE + y1) / 2, .075, .05, y1 - PARETE, .03, "panna_2", .008, cont=False)
        for i in range(17):
            for y in (PARETE + .10, y1 - .07):
                E(par, -X + .12 + (larga - .24) * i / 16, y, .075, .022, .022, .014, "crema", seg=7, an=5, cont=False)
        B(par, 0, PARETE - .01, .06, larga, .07, .12, "corallo_scuro", .015)
        for i in range(4):                                                  # cima arrotolata
            r = .30 - .062 * i
            ogg.aggiungi(*anello(ellisse(r, r, 20), .034, 7), mat("crema_2" if i % 2 else "larice_2"), M=T((-1.05, -2.62, .07 + .004 * i)))
        Tu(ogg, [(-.76, -2.66, .07), (-.55, -2.80, .06), (-.30, -2.72, .06), (-.12, -2.86, .06)], .034, "larice_2", 7)
        ogg.unisci(pantofola("petrolio", "pompon"), T((.30, -2.60, .035)) @ Rz(-20))
        # secchio con lo straccio
        ogg.aggiungi(*tornio([(0, .16), (.30, .23), (.32, .245), (.34, .235)], 14), mat("corallo"), M=T((1.10, -2.75, .06)) @ IN_PIEDI)
        ogg.aggiungi(*tornio([(.325, .215), (.345, .20)], 14), mat("mare"), M=T((1.10, -2.75, .06)) @ IN_PIEDI, contorno=False)
        ogg.aggiungi(*tornio([(.12, .196), (.18, .208)], 14), mat("crema"), M=T((1.10, -2.75, .06)) @ IN_PIEDI, contorno=False)
    else:
        y, r = y0, 0
        while y < PARETE:                                                   # lastre di pietra
            x = -X - (.30 if r % 2 else 0)
            while x < X:
                L = .62 * rnd.uniform(.85, 1.15)
                a, b = max(-X, x), min(X, x + L)
                if b - a > .03:
                    lastra(pav, ret(a + .010, b - .010, y + .010, min(PARETE, y + .46) - .010), 0, .03, rnd.choice(["asse_c1", "asse_c2", "asse_c3"]))
                x += L
            y, r = y + .46, r + 1
        y, r = PARETE, 0
        lastra(par, ret(-X, X, PARETE, y1), .0, .03, "pietra_fuga")
        while y < y1 - .02:                                                 # muro a conci
            x = -X - (.22 if r % 2 else 0)
            while x < X:
                L = .46 * rnd.uniform(.85, 1.2)
                a, b = max(-X, x), min(X, x + L)
                if b - a > .04:
                    B(par, (a + b) / 2, y + (min(y1, y + .21) - y) / 2, .05, b - a - .014, min(y1, y + .21) - y - .014, .06, rnd.choice(["pietra", "pietra_2", "pietra"]), .012, cont=False)
                x += L
            y, r = y + .21, r + 1
        B(par, 0, PARETE - .02, .05, larga, .08, .12, "pietra_fuga", .015)
        # corsia di velluto e candeliere
        lastra(ogg, ret(-.62, .62, y0, -2.02), .032, .02, "ottone", cont=True)
        lastra(ogg, ret(-.54, .54, y0, -2.02), .040, .02, "prugna_3")
        for i in range(3):
            D(ogg, 0, -2.32 - .40 * i, .058, .10, .01, "prugna_2", 4, cont=False)
        # baldacchino: colonna e tenda di velluto legata a ognuno dei quattro angoli
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = sx * 1.60, sy * 1.90
                for i in range(7):
                    a = rad(360 / 7 * i)
                    r = .115 if i % 2 else .09
                    E(ogg, cx + .10 * math.cos(a), cy + .11 * math.sin(a), .55, r, r, .22, ("prugna", "prugna_2")[i % 2], seg=8, an=5)
                E(ogg, cx, cy, .72, .115, .115, .10, "ottone", seg=10, an=7)
                E(ogg, cx, cy, .82, .055, .055, .05, "corallo", seg=8, an=6)
    return {"pavimento": pav, "parete": par, "oggetti": ogg}


PARETE = 2.42
COL.update({"asse_c1": "#3F4259", "asse_c2": "#383B51", "asse_c3": "#464A62", "panna_notte": "#9A958F"})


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
# Render 1: tutti i modelli, visti dall'alto come nel gioco
# ---------------------------------------------------------------------------
def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E8EDF6", 0.62)
    L = 15.0
    c = Costruttore()
    lastra(c, ret(-20, 35, -20, 35), -.30, .1, materiale("vetrina", "#B9C3D4", rough=1.0))
    oggetto(c.mesh("vetrina"))

    def metti(c, x, y, k=1.0, z=0.0, rz=0, piedi_=False, sx=1):
        oggetto(pronto(c).mesh("m"), T((x, y, z)) @ Rz(rz) @ (IN_PIEDI if piedi_ else I4) @ Sc(k * sx, k, k))

    # 1. i quattro letti con la loro cornice
    k = .59
    for i, p in enumerate(POSTI):
        x, y = 1.22 + 2.30 * i, 12.95
        for q in list(cornice(p).values()) + list(letto(p).values()):
            metti(q, x, y, k)
        metti(finestra(p, "notte" if i % 2 == 0 else "alba", 1), x, y + 2.52 * k, k, z=.04)
        if p == "castello":
            metti(spiffero(), x + .1, y + 2.42 * k, k, z=.45)
    # 2. le coperte e il lembo
    for i, f in enumerate(FANTASIE):
        metti(coperta(f), (10.72, 13.42)[i % 2], 13.93 - 1.80 * (i // 2), .80)
    metti(lembo(), 13.42, 10.20, 1.45)
    # 3. spalle e piedi dal rosa al lilla all'azzurro, e i piedi degli altri
    for i, f in enumerate((0, .33, .66, 1.0)):
        metti(spalle("papa", f), .75 + 1.10 * i, 10.35, 1.15)
        metti(piedi("papa", f), .75 + 1.10 * i, 9.72, 1.15)
    for i, n in enumerate(("nonno", "zia", "bambina", "cane")):
        metti(spalle(n), 5.12 + 1.10 * i, 10.35, 1.15)
        metti(piedi(n), 5.12 + 1.10 * i, 9.72, 1.15)
    # 4. dormienti: quindici figure
    x = .50
    for i, n in enumerate(DORMIENTI):
        for j, p in enumerate(POSE):
            f = (0, .45, 1.0)[j]
            for q in dormiente(n, p, FACCE[j], f, f).values():
                metti(q, x, 7.95, .97)
            x += (.85, .91, 1.24)[j] * {"nonno": .98, "zia": .98, "papa": 1.04, "bambina": .90, "cane": .88}[n]
    # 5. teste grandi, le tre facce
    for i, n in enumerate(DORMIENTI):
        for j, f in enumerate(FACCE):
            metti(testa(n, f), .60 + .975 * (i * 3 + j), 4.80, 1.30 * TAGLIA[n] ** .5)
    # 6. disturbi e segnali
    for i, s in enumerate(SOGNI):
        metti(sogno(s), .20 + 1.17 * i, 2.62, 1.15)
    for i, p in enumerate(POSE_MANO):
        metti(mano(p), 5.55 + 1.05 * i, 2.82, 1.10)
    metti(starnuto(1), 7.75, 3.10, 1.1)
    metti(starnuto(2), 9.25, 3.10, 1.0)
    metti(cane_arrivo(), 10.95, 3.12, 1.05)
    for i, n in enumerate(DORMIENTI[:4]):
        metti(arrivo(n), 10.05 + 1.15 * i, 6.06, .85)
    metti(pantofola("corallo"), 12.00, 3.12, 1.25, rz=10)
    metti(pantofola("calzini_2", "coniglio"), 12.55, 3.12, 1.25, rz=-10)
    metti(spiffero(), 13.75, 3.75, 1.5)
    # 7. oggetti in piedi e finestre
    for f, x, kk in ((stufa(), .75, 1.15), (lampada(False), 1.90, 1.45), (lampada(True), 2.80, 1.45), (sveglia(), 3.75, 1.55), (lanterna(), 4.60, 1.55), (zaino(), 5.52, 1.25)):
        metti(f, x, .45, kk, piedi_=True, z=.2)
    for i, p in enumerate(("baita", "tenda", "castello")):
        for j, l in enumerate(LUCI):
            metti(finestra(p, l), 7.00 + 1.42 * (2 * i + j) - (0, .10, .25)[i], 1.22, .98)
    for i in range(6):
        metti(finestra("nave", LUCI[i // 3], i % 3), 6.85 + 1.35 * i, .20, 1.10)
    luce("principale", 2.3, "#FFF3E0", direzione=(0.55, -0.50, -1.0), ang=6)
    luce("riempimento", 0.5, "#DCE8FF", direzione=(-0.6, 0.5, -0.8), ang=30)
    camera(sc, (L / 2, L / 2, 40), (L / 2, L / 2, 0), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale
# ---------------------------------------------------------------------------
def _brividi(x, y, r, lati=(-1, 1)):
    """Virgolette di tremolio ai lati di una parte che gela."""
    c = Costruttore()
    for s in lati:
        for k in (0, 1):
            R = r + .075 * k
            c.aggiungi(*tubo([(x + s * R * math.cos(rad(a)), y + R * math.sin(rad(a)), 0) for a in (-24 + 6 * k, 0, 24 - 6 * k)], .016, 6), luminoso("bianco", .8), contorno=False)
    return c


def render_scena():
    """Notte in baita. La coperta, girata tirandola per una nappa, copre la bambina rannicchiata, il papà, il
    cane e le spalle del nonno lunghissimo: i suoi piedi gelano, e la zia è rimasta tutta fuori."""
    sc = svuota_scena()
    mondo(sc, "#A9BCE8", 0.58)
    su = .10                                                                # il letto sta un filo sopra il centro

    def metti(c, M, contorno=True):
        return oggetto((pronto(c) if contorno else c).mesh("m"), T((0, su, 0)) @ M)

    for q in cornice("baita", letto_su=su).values():
        metti(q, I4)
    for q in letto("baita").values():
        metti(q, I4)
    metti(finestra("baita", "notte"), T((0, 2.47, .13)))
    metti(stufa(), T((-1.32, -2.86, .08)) @ Rz(6) @ IN_PIEDI @ Sc(.92, .92, .92))
    com = Costruttore()                                                     # comodino visto dall'alto
    B(com, 0, 0, .16, .86, .56, .32, "larice", .04)
    B(com, 0, 0, .34, .94, .64, .06, "larice_2", .025)
    metti(com, T((1.28, -2.72, 0)))
    metti(lampada(False), T((1.45, -2.80, .38)) @ IN_PIEDI @ Sc(.80, .80, .80))
    metti(sveglia(), T((1.06, -2.86, .38)) @ Rz(8) @ IN_PIEDI @ Sc(.80, .80, .80))

    # chi dorme: (nome, posto, posa, specchio, faccia, freddo alle spalle, freddo ai piedi)
    chi = [("bambina", 0, "rannicchiato", 1, "dorme", 0, 0), ("papa", 1, "disteso", 1, "dorme", 0, 0), ("nonno", 2, "disteso", 1, "brivido", 0, 1.0),
           ("cane", 3, "disteso", 1, "dorme", 0, 0), ("zia", 4, "disteso", 1, "offeso", .52, .86)]
    zl = ALTEZZA_LETTO
    for nome, posto, posa, sp, faccia, fs, fp in chi:
        an = ancore(nome, posa)
        S = T((POSTI_LETTO[posto], 1.05, zl)) @ Sc(sp, 1, .85)
        for pezzo, c in dormiente(nome, posa, faccia, fs, fp).items():
            f = {"spalle": fs, "braccia": fs, "piedi": fp}.get(pezzo, 0)
            pronto(c)
            if f > 0:                                                       # bordino chiaro: questa parte è scoperta
                c.bordo = [m != c.mats.index(materiale_contorno_render()) for m in c.m]
                c.contorna(.034, materiale_contorno_render("bordino"))
            metti(c, S, False)
    # la coperta girata: più di così non copre
    ang = 7
    cx, cy = -.30, .19
    metti(coperta("patchwork"), T((cx, cy, zl + .40)) @ Rz(ang))
    luce("luna", 2.1, "#D3DEFF", direzione=(0.45, -0.55, -1.0), ang=5)
    for nome, pos, verso, forza, col, apertura, morb in (("porta", (3.4, -3.9, 2.6), (.2, .1, .2), 1500, "#FFC080", 40, .25),):
        ld = bpy.data.lights.new(nome, "SPOT")
        ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = forza, lineare(col)[:3], rad(apertura), .45, morb
        ob = bpy.data.objects.new(nome, ld)
        ob.location = pos
        ob.rotation_euler = (Vector(verso) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(ob)
    # sogno e brividi
    metti(sogno("pecora"), T((-1.42, 1.72, 1.0)) @ Sc(.95, .95, 1))
    xn, yn = POSTI_LETTO[2], 1.05 - LUNGHEZZA["nonno"] * .8
    for x, y, q in ((xn, yn, .33), (POSTI_LETTO[4], 1.05 - LUNGHEZZA["zia"] * .8, .30)):
        ob = metti(_brividi(x, y, q, (1,) if x > 1 else (-1, 1)), T((0, 0, .75)), False)
        ob.visible_shadow = False
    camera(sc, (0, 0, 30), (0, 0, 0), orto=6.40)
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
    out = {"coperta-" + f: lambda f=f: {"coperta": coperta(f)} for f in FANTASIE}
    out["lembo"] = lambda: {"lembo": lembo()}
    for n in DORMIENTI:
        for p in POSE:
            out["%s-%s" % (n, p)] = lambda n=n, p=p: {q: f for q, f in (("tronco", tronco(n, p)), ("braccia", braccia(n, p))) if f.v}
        out["spalle-" + n] = lambda n=n: {"spalle": spalle(n)}
        out["piedi-" + n] = lambda n=n: {"piedi": piedi(n)}
        for f in FACCE:
            out["testa-%s-%s" % (n, f)] = lambda n=n, f=f: {"testa": testa(n, f)}
    out["cane-arrivo"] = lambda: {"cane": cane_arrivo()}
    out.update({"arrivo-" + n: lambda n=n: {n: arrivo(n)} for n in DORMIENTI if n != "cane"})
    out.update({"mano-" + p: lambda p=p: {"mano": mano(p)} for p in POSE_MANO})
    out.update({"starnuto-%d" % i: lambda i=i: {"starnuto": starnuto(i)} for i in (1, 2)})
    out.update({"sogno-" + s: lambda s=s: {"sogno": sogno(s)} for s in SOGNI})
    out["lampada-spenta"] = lambda: {"lampada": lampada(False)}
    out["lampada-accesa"] = lambda: {"lampada": lampada(True)}
    out.update({n: lambda f=f, n=n: {n: f()} for n, f in (("stufa", stufa), ("sveglia", sveglia), ("lanterna", lanterna), ("zaino", zaino), ("spiffero", spiffero))})
    out["pantofola-pompon"] = lambda: {"pantofola": pantofola("corallo", "pompon")}
    out["pantofola-coniglio"] = lambda: {"pantofola": pantofola("calzini_2", "coniglio")}
    out["cuscini"] = lambda: {"cuscini": letto("baita")["cuscini"]}      # uguali in tutti i letti
    for p in POSTI:
        out["letto-" + p] = lambda p=p: {n: q for n, q in letto(p).items() if n != "cuscini"}
        out["cornice-" + p] = lambda p=p: {n: q for n, q in cornice(p).items() if n != "oggetti"}
        out["oggetti-" + p] = lambda p=p: {"oggetti": cornice(p)["oggetti"]}
        for l in LUCI:
            if p != "nave":
                out["finestra-%s-%s" % (p, l)] = lambda p=p, l=l: {"finestra": finestra(p, l)}
            else:
                out.update({"oblo-%s-onda-%d" % (l, i + 1): lambda l=l, i=i: {"oblo": finestra("nave", l, i)} for i in range(3)})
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
