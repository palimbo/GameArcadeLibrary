"""
Prurito! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Il gioco si vede di fronte: +X è la destra dello schermo, +Z l'alto, la camera guarda da -Y. Gli invitati stanno in fila
ogni PASSO = 1,30, con i piedi a z = 0, e sono alti circa 3 (il paggetto 2).

GLI INVITATI SONO MARIONETTE: nessuna sequenza di pose, i pezzi ruotano nel piano dello schermo attorno alle giunture.
Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
    gambe(nome)               origine a terra, fra i piedi; la giuntura con il busto è a z = dato(nome, "anca")
    busto(nome)               origine nella giuntura delle anche
    braccio(nome)             origine nella spalla, pende verso -Z ed è lungo L1 (per tutti e due i lati)
    avambraccio(nome, guanto) origine nel gomito, pende verso -Z ed è lungo L2; guanto=True: guanto lungo (Difficile)
    mano(posa, tinta)         origine nel polso, verso -Z; posa = regge | gratta; una per tutti, chiara, la tinge il canvas
    testa(nome, faccia)       origine alla base del collo, di tre quarti verso destra: per l'altro lato si specchia
                              FACCE = impettito, colpito, furioso, ridente (None = senza lineamenti)
    giunture(nome) -> anca, collo, spalla (x, z), scala delle braccia e della testa: dove attaccare i pezzi
    monta(nome, posa, faccia, cosa)   i pezzi già montati: [(nome, Costruttore, matrice)], con l'oggetto in mano
                              POSE = composto, vuoto, gratta_destro, gratta_sinistro, gratta_naso, starnuto, furia, salto, riso
    impermeabile(nome)        da mettere sopra il busto (stessa origine)
    fianco(nome, lato)  punta_naso(nome, verso)   i punti solleticosi, in coordinate dell'invitato
    prurito(faccia, misura)   faccia = corre | aspetta | spaventato, misura 1..4 (dalla più grande); origine al centro
    oggetto_mano(nome)        OGGETTI = brocca, calice, vaso, torta, calamaio, budino, tromba, petardo, ventaglio, piumino
                              origine alla base; PRESA[nome] = dove lo stringe la mano; FAMIGLIA[nome] = bagnato, sporco...
    schizzo(famiglia)         la macchia che resta addosso; origine al centro
    corona()  paletta()  vassoio()  valletto(posa)  giraffa_corpo()  giraffa_collo()  giraffa_testa(faccia)
    parete()  pavimento()     moduli larghi MODULO = 2,60 che si ripetono in orizzontale
    cornice()  macchina_foto()  banco_asta()  pedana()  leggio()  arco_bandierine()  trono()   giornale()
Pezzi specchiati: matrice Sc(-1, 1, 1). Fossette, cerchietto, braccio tratteggiato, stelline di chi è scosso e scie
nel gioco li disegna il canvas: qui ci sono solo dentro render_scena().

Stile: facce piatte, palette «Gala in rococò», contorno prugna sottile (Solidify a normali invertite).
Il rosso #E5262B è SOLO del prurito: labbra, guance, fiori e gemme usano altri colori.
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

# Palette «Gala in rococò»
COL = {
    "pistacchio": "#CFE0C6", "cipria": "#EBC1C0", "avorio": "#F8F1E4", "lilla": "#B9A3CF", "polvere": "#5D6B8A", "oro": "#C9A24A", "prugna": "#43304A", "carta": "#F4EBDA",
    # famiglie degli oggetti
    "acqua": "#4FA9D8", "cacao": "#7B4A32", "squillo": "#F3C22F", "fucsia": "#E77FC0",
    # riservato al prurito
    "prurito": "#E5262B", "prurito_2": "#F2493F", "prurito_3": "#B5161F",
    # derivati
    "contorno": "#3A2740", "inchiostro": "#33223A", "bianco": "#FFFFFF",
    "acqua_2": "#8CCBEA", "acqua_3": "#2F7FB0", "acqua_4": "#D3EDF8", "cacao_2": "#9C6546", "cacao_3": "#57301F", "caramello": "#D79A52",
    "squillo_2": "#FBDD78", "squillo_3": "#C98F17", "fucsia_2": "#F4ABD8", "fucsia_3": "#BE5497",
    "avorio_2": "#E9DEC9", "avorio_3": "#D5C6AC", "avorio_4": "#FBF8F0", "cipria_2": "#F5D9D6", "cipria_3": "#D69C9E", "lilla_2": "#D3C4E3", "lilla_3": "#8F78AC",
    "polvere_2": "#7F8DAA", "polvere_3": "#465270", "oro_2": "#E3C679", "oro_3": "#9A7630", "prugna_2": "#5E4768", "prugna_3": "#7C6488",
    "menta": "#8FD0B6", "menta_2": "#B9E4D2", "menta_3": "#5FA98D", "celeste": "#A9C3DE", "celeste_2": "#CADBEC", "celeste_3": "#7C9ABD",
    "albicocca": "#F2C08E", "albicocca_2": "#F9DDBB", "albicocca_3": "#D2965C", "salvia": "#AFC07C", "salvia_2": "#CBD8A4", "salvia_3": "#84974F",
    "foglia": "#7FA66B", "petalo": "#F6E7F0",
    # pelle e capelli
    "pelle": "#F6CFB6", "pelle_rosa": "#F8D9C8", "pelle_oliva": "#E2AC84", "pelle_bruna": "#A8704E", "pelle_scura": "#925F45", "mano": "#FBEFE6",
    "guancia": "#EBA397", "guancia_bruna": "#C5806A", "labbra": "#B85F77", "bocca": "#54283F", "lingua": "#DB8A9C",
    "parrucca": "#F1ECF3", "parrucca_2": "#D9D0E2", "castano": "#7A4E35", "bruno": "#3C2A33", "biondo": "#E8C46C", "argento": "#C3C4D2",
    # sala
    "parete": "#CFE0C6", "parete_2": "#DAE8D2", "parete_3": "#C0D4B7", "stucco": "#F3EFE0", "stucco_2": "#E4E2CF", "zoccolo": "#EBC9C6", "zoccolo_2": "#F1D8D4", "zoccolo_3": "#DDB4B2",
    "velluto": "#D9E1EA", "velluto_2": "#C9D4E0", "rombo_1": "#F1E9DC", "rombo_2": "#DDD9C6", "rombo_3": "#E9D6D0",
    # giraffa, cane, impermeabile
    "giraffa": "#EBD19B", "giraffa_2": "#C89A62", "giraffa_3": "#F7E9C8", "cane": "#F4EADB", "cane_2": "#C9AE8E", "cerata": "#DCE3EC", "cerata_2": "#B9C6D6",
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
        if M is not None and M.determinant() < 0:       # pezzo specchiato: le facce vanno rigirate
            facce = [list(reversed(fa)) for fa in facce]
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
        gira = M is not None and M.determinant() < 0
        o = len(self.v)
        for p in altro.v:
            self.v.append(tuple(M @ Vector(p)) if M is not None else tuple(p))
        for fa, mi, b in zip(altro.f, altro.m, altro.bordo):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            self.f.append([o + i for i in (reversed(fa) if gira else fa)])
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
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(contorno, list(contorno[1:]) + [contorno[0]])) < 0:
        contorno = list(reversed(contorno))             # sempre in senso antiorario: le normali guardano fuori
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    f = [list(range(n)), list(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        f.append([i, i + n, j + n, j])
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


FRONTE = Rx(90)       # porta l'asse z di un tornio verso la camera (-Y)


def D(c, x, y, z, r, spess, col, seg=16, cont=True, M=I4, r2=None):
    """Disco rivolto alla camera: faccia posteriore in y, anteriore in y - spess."""
    r2 = r * 0.93 if r2 is None else r2
    c.aggiungi(*tornio([(0, r), (spess * 0.6, r), (spess, r2)], seg), mat(col), M=M @ T((x, y, z)) @ FRONTE, contorno=cont)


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


def ellisse(rx, rz, n=12, a0=0.0, a1=360.0, x=0.0, z=0.0):
    tutto = abs(a1 - a0) >= 359.9
    k = n if tutto else n - 1
    return [(x + rx * math.cos(rad(a0 + (a1 - a0) * i / k)), z + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(n)]


# --- superfici su cui si appoggiano i disegni: ("sfera", cx, cy, cz, rx, ry, rz), ("piano", y) o
#     ("prof", profilo, kx, ky): il tornio di quel profilo, allargato di kx e ky ---
def raggio(prof, z):
    """Raggio e pendenza del profilo [(z, r)] alla quota z."""
    if z <= prof[0][0]:
        return prof[0][1], 0.0
    for (a, r0), (b, r1) in zip(prof[:-1], prof[1:]):
        if z <= b:
            t = (z - a) / max(1e-6, b - a)
            return r0 + (r1 - r0) * t, (r1 - r0) / max(1e-6, b - a)
    return prof[-1][1], 0.0


def sup(H, x, z, h=0.0):
    """Punto della superficie davanti a (x, z), staccato di h lungo la normale."""
    if H[0] == "piano":
        return Vector((x, H[1] - h, z))
    if H[0] == "prof":
        _, prof, kx, ky = H
        r, dr = raggio(prof, z)
        u = max(-.97, min(.97, x / max(1e-4, r * kx)))
        v = -math.sqrt(1 - u * u)
        n = Vector((u / kx, v / ky, -max(-1.5, min(1.5, dr)))).normalized()
        return Vector((u * r * kx, v * r * ky, z)) + n * h
    if H[0] == "cil":
        _, cx, cy, rx, ry = H
        u = max(-.985, min(.985, (x - cx) / rx))
        v = -math.sqrt(1 - u * u)
        n = Vector((u / rx, v / ry, 0)).normalized()
        return Vector((cx + u * rx, cy + v * ry, z)) + n * h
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
    n = len(poli)
    mu, mv = sum(p[0] for p in poli) / n, sum(p[1] for p in poli) / n
    v, f = [sup(H, x + mu, z + mv, h)], []
    for k in anelli:
        v += [sup(H, x + mu + (p[0] - mu) * k, z + mv + (p[1] - mv) * k, h) for p in poli]
    v += [sup(H, x + p[0], z + p[1], -0.03) for p in poli]
    f += [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for a in range(len(anelli)):
        o = 1 + a * n
        f += [[o + i, o + n + i, o + n + (i + 1) % n, o + (i + 1) % n] for i in range(n)]
    c.aggiungi(v, f, mat(col), M=M, contorno=False)


def tratto(c, H, pti, r, col="inchiostro", h=0.012, M=I4, lati=5):
    """Linea spessa disegnata sulla superficie."""
    c.aggiungi(*tubo([sup(H, x, z, h) for x, z in pti], r, lati), mat(col), M=M, contorno=False)


def arco(x, z, rx, rz, a0, a1, n=7):
    return ellisse(rx, rz, n, a0, a1, x, z)


FINITURE = {"oro": (.45, .22), "oro_2": (.5, .10), "oro_3": (.45, .22), "bianco": (.4, 0.0), "acqua": (.28, 0.0), "acqua_2": (.2, 0.0), "acqua_3": (.3, 0.0), "acqua_4": (.2, 0.0),
            "squillo": (.3, .12), "squillo_2": (.3, .1), "squillo_3": (.35, .15), "avorio_4": (.45, 0.0), "cacao_3": (.35, 0.0)}


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette."""
    r, m = FINITURE.get(nome, (0.75, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (i segnali della scena, che nel gioco disegna il canvas)."""
    return materiale(nome + "_luce", nome, emis=forza)


def pronto(c, spess=SPESS):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh()."""
    if not getattr(c, "contornato", False):
        if spess:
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


def To(c, prof, col, seg=14, cont=True, M=I4):
    """Solido di rotazione: prof = [(z, raggio)]."""
    c.aggiungi(*tornio(prof, seg), mat(col), M=M, contorno=cont)


def P(c, poli, y, spess, col, cont=True, M=I4):
    """Sagoma piatta rivolta alla camera: poligono (x, z), faccia davanti in y - spess."""
    c.aggiungi(*prisma(poli, spess), mat(col), M=M @ T((0, y - spess / 2, 0)), contorno=cont)


def curva(p, n=8):
    """Punti di una Bezier di qualunque grado."""
    p = [Vector(q) for q in p]
    out = []
    for i in range(n + 1):
        t, q = i / n, p[:]
        while len(q) > 1:
            q = [a.lerp(b, t) for a, b in zip(q[:-1], q[1:])]
        out.append(tuple(q[0]))
    return out




def balza(c, z0, r0, z1, r1, kx, ky, col, n=16, onda=.05, punte=.0, M=I4, cont=True):
    """Pizzo o volant: fascia a pieghe fra l'anello alto (z0, r0) e l'orlo (z1, r1), che ondeggia. z0 > z1."""
    v, f = [], []
    m = 2 * n
    for k in range(m):
        a = 2 * math.pi * k / m
        q = r1 * (1 + (onda if k % 2 else -onda))
        v.append((q * kx * math.cos(a), q * ky * math.sin(a), z1 - (punte if k % 2 else 0)))
    for k in range(m):
        a = 2 * math.pi * k / m
        v.append((r0 * kx * math.cos(a), r0 * ky * math.sin(a), z0))
    for k in range(m):
        k2 = (k + 1) % m
        f.append([k, k2, m + k2, m + k])
    c.aggiungi(v, f, mat(col), M=M, contorno=cont)


def fiocco(c, x, y, z, k, col, nodo=None, M=I4, code=True):
    """Fiocco di nastro visto di fronte."""
    N = M @ T((x, y, z)) @ Sc(k, k, k)
    for s in (-1, 1):
        P(c, [(0, .05), (s * .30, .22), (s * .40, .02), (s * .32, -.16), (0, -.05)], 0, .10, col, M=N)
        if code:
            P(c, [(0, .0), (s * .10, -.06), (s * .24, -.42), (s * .13, -.38), (s * .06, -.46)], .03, .07, col, M=N)
    E(c, 0, -.06, 0, .09, .08, .10, nodo or col, M=N, seg=7, an=5)


def fiore(c, x, y, z, r, col, cuore="oro_2", M=I4, petali=5, cont=True):
    """Fiorellino a petali piatti visto di fronte."""
    p = []
    for i in range(petali * 2):
        a = rad(90 + 180 * i / petali)
        q = r if i % 2 == 0 else r * .55
        p.append((x + q * math.cos(a), z + q * math.sin(a)))
    P(c, p, y, r * .45, col, M=M, cont=cont)
    D(c, x, y - r * .42, z, r * .32, r * .28, cuore, seg=6, cont=False, M=M)


# ---------------------------------------------------------------------------
# Il prurito: un batuffolo a stella, l'unica cosa rossa sullo schermo
# ---------------------------------------------------------------------------
FACCE_PRURITO = ["corre", "aspetta", "spaventato"]
MISURE = {1: .35, 2: .29, 3: .235, 4: .185}


def prurito(faccia="corre", misura=1):
    """Pallina con i ciuffi a punta. Rimpicciolendo perde ciuffi e gli occhi restano grandi. Origine al centro."""
    c = Costruttore()
    d = MISURE[misura]
    r = .5 * {1: .62, 2: .66, 3: .70, 4: .74}[misura]                       # raggio della pallina, con diametro 1 in tutto
    n = {1: 9, 2: 8, 3: 7, 4: 7}[misura]
    # stiramento secondo l'umore
    S = {"corre": Ry(14) @ Sc(1.10, 1, .92), "aspetta": Sc(1.05, 1, .94), "spaventato": Sc(.94, 1, 1.08)}[faccia]
    lung = {"corre": .5, "aspetta": .46, "spaventato": .56}[faccia]
    v, f = sfera(12, 8, r)
    c.aggiungi(v, f, mat("prurito"), M=S)
    for fila, (yy, k, sf) in enumerate(((.06, 1.0, 0.0), (-.05, .84, .5))):    # due corone di ciuffi: dietro lunghi, davanti corti
        for i in range(n):
            a = 2 * math.pi * (i + sf) / n + .25
            q = lung * (1.0 if i % 2 == 0 else .90) * k
            if faccia == "corre":                                           # corre verso destra: i ciuffi restano indietro
                a += .22 * math.sin(a)
                q *= 1 - .13 * math.cos(a)
            dx, dz = math.cos(a), math.sin(a)
            b = Vector((dx * r * .60, yy, dz * r * .60))
            p = Vector((dx * q, yy, dz * q))
            c.aggiungi(*tubo([b, b.lerp(p, .52), p], [r * .52, r * .36, .022], 6), mat("prurito" if fila == 0 else "prurito_2"), M=S)
    # il ciuffo in testa
    Tu(c, [(0, -.05, r * .8), (.05, -.06, r * 1.25), (.15, -.06, r * 1.46)], [r * .28, r * .20, .020], "prurito_2", 6, M=S)
    # il musetto: occhi furbi
    H = ("sfera", 0, -.10, 0, r * 1.12, r * 1.05, r * 1.12)
    er = {1: .118, 2: .126, 3: .138, 4: .152}[misura]
    M = S @ (Rz(9) if faccia == "corre" else I4)
    for s in (-1, 1):
        x, z = s * er * 1.10, .045
        if faccia == "corre":                                               # occhi a fessura, ghigno
            decal(c, H, ellisse(er * 1.06, er * 1.10, 12), x, z, "avorio_4", h=.030, M=M)
            decal(c, H, ellisse(er * .55, er * .62, 9), x + er * .28, z - er * .05, "inchiostro", h=.042, anelli=(1.0,), M=M)
            decal(c, H, ellisse(er * .18, er * .18, 6), x + er * .46, z + er * .22, "bianco", h=.050, anelli=(1.0,), M=M)
            decal(c, H, [(-er * 1.25, er * (.75 if s < 0 else .10)), (er * 1.25, er * (.10 if s < 0 else .75)), (er * 1.2, er * 1.35), (-er * 1.2, er * 1.35)], x, z, "prurito_3", h=.050, M=M)
        elif faccia == "aspetta":                                           # palpebre basse, aspetta la mano
            decal(c, H, ellisse(er * 1.06, er * 1.10, 12), x, z, "avorio_4", h=.030, M=M)
            decal(c, H, ellisse(er * .55, er * .62, 9), x + er * .05, z - er * .22, "inchiostro", h=.042, anelli=(1.0,), M=M)
            decal(c, H, ellisse(er * .17, er * .17, 6), x + er * .24, z - er * .02, "bianco", h=.050, anelli=(1.0,), M=M)
            decal(c, H, ellisse(er * 1.2, er * 1.15, 9, 0, 180), x, z + er * .12, "prurito_3", h=.050, M=M)
        else:                                                               # occhi sbarrati
            decal(c, H, ellisse(er * 1.18, er * 1.42, 12), x, z + er * .15, "avorio_4", h=.030, M=M)
            decal(c, H, ellisse(er * .30, er * .34, 8), x, z + er * .15, "inchiostro", h=.042, anelli=(1.0,), M=M)
    if faccia == "corre":
        decal(c, H, [(-.075, .02), (0, -.005), (.10, .045), (.085, -.02), (.02, -.055), (-.05, -.03)], .01, -.115, "bocca", h=.034, M=M)
        decal(c, H, [(.045, .022), (.075, .034), (.068, -.004)], .01, -.115, "avorio_4", h=.044, anelli=(1.0,), M=M)
    elif faccia == "aspetta":
        tratto(c, H, [(-.055, -.125), (0, -.140), (.055, -.128), (.085, -.100)], .012, "bocca", h=.030, M=M)
    else:
        decal(c, H, ellisse(.075, .052, 10), 0, -.165, "bocca", h=.034, M=M)
        tratto(c, H, [(-.045, -.165), (-.015, -.150), (.015, -.178), (.045, -.162)], .010, "avorio_4", h=.040, M=M)
    c.trasforma(Sc(d, d, d))
    return c


# ---------------------------------------------------------------------------
# Gli invitati: misure e giunture
# ---------------------------------------------------------------------------
PASSO = 1.30                          # distanza fra un invitato e l'altro
L1, L2 = .47, .42                     # braccio e avambraccio (fino al polso)
GIRO = 27                             # di quanto è voltata la testa
INVITATI = ["generale", "contessa", "vescovo", "soprano", "marchese", "sposa", "direttrice", "guardia", "paggetto", "zia"]
FACCE = ["impettito", "colpito", "furioso", "ridente"]
BASE = dict(anca=1.16, collo=.90, spalla=(.40, .77), kb=1.0, kt=1.0, w=1.0, fianco=.40, manica="mano", polso=None, rb=.108, pelle="mano", mano=None)
INV = {
    "base": {},
    "generale": dict(spalla=(.44, .77), w=1.14, fianco=.46, manica="polvere", polso="oro", rb=.118, pelle="pelle", mano="avorio_4"),
    "contessa": dict(spalla=(.35, .75), w=.92, fianco=.42, manica="cipria", polso="avorio", rb=.092, pelle="pelle_rosa"),
    "vescovo": dict(spalla=(.43, .75), w=1.22, fianco=.48, manica="lilla", polso="avorio", rb=.122, pelle="pelle_rosa"),
    "soprano": dict(spalla=(.41, .75), w=1.08, fianco=.44, manica="menta", polso="menta_2", rb=.112, pelle="pelle_bruna"),
    "marchese": dict(anca=1.20, spalla=(.34, .78), w=.84, fianco=.36, manica="oro", polso="avorio", rb=.090, pelle="pelle"),
    "sposa": dict(spalla=(.35, .75), w=.92, fianco=.38, manica="avorio", polso="cipria_2", rb=.090, pelle="pelle_oliva"),
    "direttrice": dict(spalla=(.37, .77), w=.94, fianco=.38, manica="prugna", polso="avorio", rb=.096, pelle="pelle", mano="avorio_4"),
    "guardia": dict(spalla=(.42, .78), w=1.06, fianco=.42, manica="celeste", polso="polvere", rb=.110, pelle="pelle_scura", mano="avorio_4"),
    "paggetto": dict(anca=.66, collo=.58, spalla=(.29, .48), kb=.70, kt=.86, w=.80, fianco=.33, manica="albicocca", polso="avorio", rb=.080, pelle="pelle_rosa"),
    "zia": dict(anca=1.10, collo=.86, spalla=(.41, .72), w=1.16, fianco=.46, manica="salvia", polso="salvia_2", rb=.112, pelle="pelle"),
}


def dato(nome, chiave):
    return INV[nome].get(chiave, BASE[chiave])


def pelle_mano(nome):
    """Colore della mano: guanto o pelle."""
    return dato(nome, "mano") or dato(nome, "pelle")


def giunture(nome):
    return {k: dato(nome, k) for k in ("anca", "collo", "spalla", "kb", "kt")}


def fianco(nome, lato=1):
    """Il punto solleticoso sul fianco (lato = 1 destro, -1 sinistro), in coordinate dell'invitato."""
    return (lato * dato(nome, "fianco") * .80, dato(nome, "anca") + (.16 if nome != "paggetto" else .10))


# profilo del busto: [(z, raggio)] con l'origine nelle anche
def prof_busto(nome):
    if nome in ("contessa", "sposa"):                                       # vita stretta e corpetto
        p = [(-.14, .20), (-.05, .31), (.05, .30), (.20, .27), (.38, .32), (.55, .385), (.70, .36), (.81, .24), (.88, .13)]
    elif nome == "soprano":                                                 # petto generoso
        p = [(-.14, .22), (-.05, .34), (.06, .34), (.20, .31), (.36, .38), (.52, .43), (.68, .38), (.80, .25), (.88, .13)]
    elif nome in ("vescovo", "zia"):                                        # pancia
        p = [(-.16, .24), (-.05, .37), (.12, .41), (.30, .405), (.50, .375), (.68, .345), (.80, .25), (.88, .13)]
    else:
        p = [(-.14, .22), (-.05, .33), (.10, .355), (.32, .35), (.55, .375), (.70, .365), (.81, .26), (.88, .13)]
    k = dato(nome, "collo") / .88
    return [(z * k, r) for z, r in p]


PROF_KY = .74


def _superficie_busto(nome):
    return ("prof", prof_busto(nome), dato(nome, "w"), dato(nome, "w") * PROF_KY)


def _falde(c, prof, w, col, orlo=None, n=16):
    """Falde della marsina: fascia svasata attorno alle anche."""
    To(c, prof, col, n, M=Sc(w, w * PROF_KY, 1))
    if orlo:
        z, r = prof[0]
        To(c, [(z - .015, r + .004), (z + .035, raggio(prof, z + .035)[0] + .012)], orlo, n, M=Sc(w, w * PROF_KY, 1), cont=False)


def _bottoni(c, H, xs, zs, col="oro", r=.022, M=I4):
    for x in xs:
        for z in zs:
            p = sup(H, x, z, .004)
            E(c, *p, r, r * .8, r, col, seg=6, an=4, cont=False, M=M)


def busto(nome):
    """Busto vestito, con l'origine nella giuntura delle anche. In basso è tondo: ruota sopra le gambe."""
    c = Costruttore()
    w = dato(nome, "w")
    H = _superficie_busto(nome)
    p0 = prof_busto(nome)
    K = Sc(w, w * PROF_KY, 1)
    sx, sz = dato(nome, "spalla")
    col = {"base": "mano", "generale": "polvere", "contessa": "cipria", "vescovo": "lilla", "soprano": "menta", "marchese": "oro", "sposa": "avorio",
           "direttrice": "prugna", "guardia": "celeste", "paggetto": "albicocca", "zia": "salvia"}[nome]
    To(c, p0, col, 16, M=K)
    if nome == "generale":
        _falde(c, [(-.30, .43), (-.14, .385), (.03, .352), (.12, .345)], w, "polvere", "oro")
        decal(c, H, [(-.15, .05), (.15, .05), (.24, .66), (.12, .76), (-.12, .76), (-.24, .66)], 0, 0, "avorio", h=.020, anelli=(.35, .7, 1.0))
        _bottoni(c, ("prof", [(z, r + .02) for z, r in p0], w, w * PROF_KY), (-.115, .115), (.16, .31, .46, .60), "oro", .026)
        To(c, [(.02, .372), (.11, .368)], "oro", 16, M=K)                    # cinturone
        P(c, [(-.06, .015), (.06, .015), (.06, .115), (-.06, .115)], sup(H, 0, .06).y - .02, .03, "oro_2")
        for i, (cn, cm) in enumerate((("lilla", "oro"), ("celeste", "avorio_4"), ("menta", "oro"))):   # medaglie
            x = .235 + .085 * i - .03
            y = sup(H, x, .56).y - .01
            P(c, [(x - .032, .60), (x + .032, .60), (x + .032, .50), (x, .475), (x - .032, .50)], y, .022, cn, cont=False)
            D(c, x, y - .004, .445, .040, .03, cm, seg=8, cont=False)
        for s in (-1, 1):                                                   # spalline con le frange
            E(c, s * sx, 0, sz + .085, .165, .16, .055, "oro", seg=12, an=6)
            balza(c, sz + .075, .155, sz - .01, .175, 1, .95, "oro_2", 9, .05, M=T((s * sx, 0, 0)))
        To(c, [(.80, .20), (.93, .165)], "oro", 12, M=Sc(1, .95, 1))
    elif nome == "contessa":
        To(c, [(.60, .381), (.70, .368), (.81, .247), (.89, .135)], "pelle_rosa", 16, M=K)     # scollatura
        balza(c, .645, .385, .575, .395, w, w * PROF_KY, "avorio", 12, .04, .015)
        decal(c, H, [(-.14, .56), (.14, .56), (.10, .25), (0, -.03), (-.10, .25)], 0, 0, "avorio", h=.016, anelli=(.35, .7, 1.0))
        for z, k in ((.46, .26), (.31, .22), (.17, .17)):
            fiocco(c, 0, sup(H, 0, z).y - .012, z, k, "lilla", code=False)
        To(c, [(.83, .140), (.875, .138)], "lilla", 10, cont=False)          # nastro al collo
        E(c, 0, -.145, .845, .030, .02, .036, "oro", seg=7, an=5, cont=False)
    elif nome == "vescovo":
        _falde(c, [(-.22, .43), (-.06, .425), (.08, .422)], w, "lilla")
        To(c, [(.56, .392), (.70, .372), (.82, .27), (.87, .16)], "avorio", 16, M=K)           # mozzetta
        balza(c, .60, .385, .50, .405, w, w * PROF_KY, "avorio", 14, .035, .02)
        for s in (-1, 1):                                                   # stola con i rombi d'oro
            decal(c, H, [(-.062, -.12), (.062, -.12), (.055, .74), (-.055, .74)], s * .155, 0, "avorio_4", h=.030, anelli=(.35, .7, 1.0))
            for z in (.02, .22, .42):
                decal(c, H, [(0, .052), (.036, 0), (0, -.052), (-.036, 0)], s * .155, z, "oro", h=.040, anelli=(1.0,))
        y = sup(H, 0, .44).y
        tratto(c, H, [(-.13, .74), (-.07, .55), (0, .47), (.07, .55), (.13, .74)], .012, "oro", h=.05)
        P(c, [(0, .50), (.045, .44), (0, .35), (-.045, .44)], y - .03, .035, "oro")
        To(c, [(.82, .17), (.90, .15)], "lilla_3", 10)
    elif nome == "soprano":
        To(c, [(.58, .418), (.69, .378), (.80, .257), (.89, .135)], "pelle_bruna", 16, M=K)
        balza(c, .635, .415, .54, .435, w, w * PROF_KY, "menta_2", 12, .045, .02)
        decal(c, H, [(0, .50), (.12, .40), (.05, .10), (0, -.04), (-.05, .10), (-.12, .40)], 0, 0, "menta_2", h=.016, anelli=(.35, .7, 1.0))
        for i in range(9):                                                  # filo di perle
            a = rad(205 + 130 * i / 8)
            p = sup(H, .21 * math.cos(a), .87 + .17 * math.sin(a), .012)
            E(c, *p, .028, .026, .028, "avorio_4", seg=6, an=5, cont=False)
        fiore(c, .20, sup(H, .20, .53).y - .02, .53, .085, "oro_2", "avorio_4", petali=6)
    elif nome == "marchese":
        _falde(c, [(-.42, .46), (-.20, .395), (.0, .345), (.12, .345)], w, "oro", "oro_3")
        decal(c, H, [(-.13, -.10), (.13, -.10), (.15, .70), (-.15, .70)], 0, 0, "avorio", h=.020, anelli=(.35, .7, 1.0))
        decal(c, ("prof", [(-.42, .465), (-.20, .405), (.0, .375), (.12, .36)], w, w * PROF_KY), [(-.02, .10), (.02, .10), (.13, -.40), (-.13, -.40)], 0, 0, "avorio_2", h=.012, anelli=(.5, 1.0))
        _bottoni(c, ("prof", [(z, r + .02) for z, r in p0], w, w * PROF_KY), (0,), (.05, .19, .33, .47), "oro_3", .024)
        for i, (z, r) in enumerate(((.80, .115), (.71, .13), (.61, .11))):   # jabot di pizzo
            P(c, [(-r * .75, z + .07), (r * .75, z + .07), (r * 1.05, z - .06), (r * .5, z - .035), (0, z - .085), (-r * .5, z - .035), (-r * 1.05, z - .06)], -.265 - .012 * i, .035, "avorio_4")
        To(c, [(.78, .19), (.92, .150)], "avorio_4", 10)
        for s in (-1, 1):
            tratto(c, H, [(s * .185, .02), (s * .205, .35), (s * .19, .66)], .012, "oro_2", h=.016)
    elif nome == "sposa":
        To(c, [(.62, .378), (.71, .36), (.81, .247), (.89, .135)], "pelle_oliva", 16, M=K)
        balza(c, .665, .378, .60, .388, w, w * PROF_KY, "avorio_4", 12, .04, .015)
        To(c, [(-.03, .318), (.07, .305), (.10, .298)], "cipria", 16, M=K)   # fascia in vita
        fiocco(c, .10, sup(H, .10, .03).y - .02, .03, .30, "cipria", "cipria_3")
        for x, z in ((-.12, .46), (.0, .42), (.12, .46), (-.07, .30), (.07, .30), (0, .20)):
            p = sup(H, x, z, .006)
            E(c, *p, .018, .014, .018, "avorio_3", seg=5, an=4, cont=False)
        for i in range(7):
            a = rad(215 + 110 * i / 6)
            p = sup(H, .16 * math.cos(a), .88 + .12 * math.sin(a), .010)
            E(c, *p, .021, .02, .021, "avorio_4", seg=6, an=4, cont=False)
    elif nome == "direttrice":
        _falde(c, [(-.20, .40), (-.05, .36), (.08, .345)], w, "prugna")
        decal(c, H, [(-.045, .06), (.045, .06), (.17, .70), (.10, .80), (-.10, .80), (-.17, .70)], 0, 0, "avorio_4", h=.020, anelli=(.35, .7, 1.0))
        for s in (-1, 1):                                                   # risvolti di raso
            decal(c, H, [(s * .035, .10), (s * .16, .74), (s * .25, .62), (s * .21, .50), (s * .24, .46)], 0, 0, "prugna_3", h=.030)
        _bottoni(c, ("prof", [(z, r + .02) for z, r in p0], w, w * PROF_KY), (0,), (.24, .38, .52), "prugna", .020)
        fiocco(c, 0, -.215, .775, .30, "lilla", code=False)
        To(c, [(.78, .17), (.90, .145)], "avorio_4", 10)
        decal(c, H, [(0, .045), (.04, .012), (.022, -.035), (-.022, -.035), (-.04, .012)], -.235, .55, "avorio", h=.040, anelli=(1.0,))
    elif nome == "guardia":
        _falde(c, [(-.22, .405), (-.06, .37), (.10, .362)], w, "celeste", "avorio")
        for s in (-1, 1):                                                   # bandoliere incrociate
            decal(c, H, [(s * .30, .05), (s * .22, .05), (-s * .27, .72), (-s * .17, .74)], 0, 0, "avorio_4", h=.018 + .008 * (s > 0), anelli=(.35, .7, 1.0))
        P(c, [(-.055, .34), (.055, .34), (.055, .46), (-.055, .46)], sup(H, 0, .40).y - .02, .03, "oro")
        To(c, [(.0, .374), (.085, .372)], "avorio_4", 16, M=K)
        P(c, [(-.05, -.005), (.05, -.005), (.05, .09), (-.05, .09)], sup(H, 0, .05).y - .02, .03, "oro")
        _bottoni(c, H, (0,), (.18, .56, .67), "oro", .024)
        for s in (-1, 1):
            E(c, s * sx, 0, sz + .08, .150, .15, .05, "polvere", seg=10, an=6)
        To(c, [(.79, .20), (.92, .165)], "polvere", 12)
    elif nome == "paggetto":
        _falde(c, [(-.10, .40), (-.02, .37), (.05, .355)], w, "albicocca", "avorio")
        for x in (-.17, 0, .17):
            tratto(c, H, [(x * .8, .02), (x, .20), (x * .95, .38)], .014, "albicocca_3", h=.006)
        _bottoni(c, ("prof", [(z, r + .01) for z, r in p0], w, w * PROF_KY), (.085,), (.10, .21, .32), "avorio_4", .020)
        for q, (z, r) in enumerate(((.49, .25), (.545, .23))):              # gorgiera a piegoline
            balza(c, z + .06, .13, z, r, 1, .92, "avorio_4", 13, .09)
            balza(c, z, r, z - .035, r * .8, 1, .92, "avorio_2", 13, -.07, cont=False)
    elif nome == "zia":
        _falde(c, [(-.18, .435), (-.04, .418), (.08, .42)], w, "salvia")
        rnd = random.Random(4)
        for i in range(17):                                                 # pallini
            x, z = -.33 + .11 * (i % 7) + (.055 if (i // 7) % 2 else 0), .10 + .20 * (i // 7) + rnd.uniform(-.02, .02)
            if abs(x) < .40:
                decal(c, H, ellisse(.026, .026, 7), x, z, "avorio_4", h=.010, anelli=(1.0,))
        To(c, [(.60, .372), (.70, .352), (.81, .262), (.86, .16)], "avorio", 16, M=K)          # colletto di pizzo
        balza(c, .635, .365, .55, .385, w, w * PROF_KY, "avorio", 13, .04, .02)
        E(c, 0, sup(H, 0, .60).y - .02, .62, .055, .03, .042, "lilla_3", seg=8, an=6)
        Tu(c, [(.27, -.20, .68), (.02, -.34, .36), (-.22, -.36, .06), (-.34, -.30, -.14)], .022, "cacao_2", 5)   # tracolla della borsa
        To(c, [(.80, .15), (.87, .14)], "avorio_4", 10)
    return c


def braccio(nome):
    """Dalla spalla (origine) al gomito, verso -Z. Tondo alle due giunture."""
    c = Costruttore()
    r, col = dato(nome, "rb"), dato(nome, "manica")
    l = L1 * dato(nome, "kb")
    E(c, 0, 0, 0, r * 1.16, r * 1.10, r * 1.14, col, seg=10, an=7)
    Tu(c, [(0, 0, 0), (0, 0, -l * .5), (0, 0, -l)], [r * 1.05, r, r * .90], col, 9)
    E(c, 0, 0, -l, r * .92, r * .92, r * .92, col, seg=9, an=6)
    if nome in ("sposa", "paggetto"):                                       # manica a sbuffo
        k = 1.75 if nome == "sposa" else 1.55
        E(c, 0, 0, -.06, r * k, r * k, r * k * .95, col, seg=12, an=7)
        balza(c, -.13, r * 1.35, -.20, r * 1.25, 1, 1, "avorio_3" if nome == "sposa" else "avorio", 7, .06)
        if nome == "paggetto":
            for a in (-60, 0, 60):
                q = [Rz(a) @ Vector((0, -r * k * math.cos(rad(t)) * 1.02, -.06 + r * k * .97 * math.sin(rad(t)))) for t in (-55, -20, 20, 55)]
                Tu(c, [tuple(x) for x in q], .013, "avorio", 4, cont=False)
    if nome == "contessa":
        balza(c, -l + .10, r * 1.05, -l - .06, r * 1.75, 1, 1, "avorio", 8, .07, .02)
    if nome == "soprano":
        balza(c, -l + .16, r * 1.05, -l - .04, r * 1.80, 1, 1, "menta_2", 8, .07, .02)
    return c


def avambraccio(nome, guanto=False):
    """Dal gomito (origine) al polso, verso -Z. guanto=True mette il guanto lungo di raso (Difficile)."""
    c = Costruttore()
    r, col = dato(nome, "rb"), dato(nome, "manica")
    l = L2 * dato(nome, "kb")
    nuda = nome in ("contessa", "soprano", "sposa")
    if nuda:
        col = dato(nome, "pelle")
    if guanto:
        col = "avorio_4"
    k = .84 if nuda or guanto else 1.0
    E(c, 0, 0, 0, r * .93 * k, r * .93 * k, r * .93 * k, col, seg=9, an=6)
    Tu(c, [(0, 0, 0), (0, 0, -l * .55), (0, 0, -l)], [r * .92 * k, r * .84 * k, r * .72 * k], col, 9)
    if guanto:
        balza(c, .035, r * 1.05, -.03, r * 1.12, 1, 1, "avorio_2", 7, .05)
        for z in (-.13, -.22):
            Tu(c, [(-r * .6, -r * .62, z), (0, -r * .90, z - .012), (r * .6, -r * .62, z)], .008, "avorio_3", 4, cont=False)
        return c
    p = dato(nome, "polso")
    if nome in ("generale", "guardia"):                                     # paramani
        To(c, [(-l + .0, r * 1.02), (-l + .15, r * 1.10)], p, 10)
        if nome == "generale":
            To(c, [(-l + .16, r * 1.02), (-l + .185, r * 1.02)], "oro_2", 10, cont=False)
    elif nome == "marchese":
        To(c, [(-l + .07, r * 1.15), (-l + .20, r * 1.25)], "oro_3", 10)
        balza(c, -l + .09, r * .95, -l - .05, r * 1.45, 1, 1, "avorio_4", 8, .09, .02)
    elif nome in ("vescovo", "direttrice", "paggetto"):
        balza(c, -l + .10, r * .85, -l - .015, r * 1.18, 1, 1, p, 8, .06, .01)
    elif nome == "zia":
        To(c, [(-l + .01, r * .95), (-l + .09, r * 1.0)], p, 10)
    elif nuda:                                                              # braccialetto
        To(c, [(-l + .05, r * .74), (-l + .09, r * .76)], "oro" if nome != "sposa" else "avorio_4", 9, cont=False)
    return c


def mano(posa="regge", tinta="mano"):
    """Mano da cartone, origine nel polso, verso -Z. regge = pugno attorno a un'impugnatura; gratta = dita a uncino."""
    c = Costruttore()
    To(c, [(-.02, .066), (.045, .072)], tinta, 9)
    if posa == "regge":
        E(c, 0, .01, -.105, .108, .085, .105, tinta, seg=10, an=7)
        for i in range(4):                                                  # le dita chiuse davanti, una sopra l'altra
            z = -.045 - .044 * i
            q = .078 if i in (0, 3) else .088
            Tu(c, [(-q, -.045, z), (-q * .5, -.105, z), (q * .55, -.108, z), (q, -.06, z)], [.022, .026, .026, .020], tinta, 6)
        Tu(c, [(-.080, -.03, -.055), (-.118, -.075, -.085), (-.085, -.120, -.115)], [.030, .029, .022], tinta, 6)
    else:
        E(c, 0, 0, -.09, .092, .062, .092, tinta, seg=10, an=7)
        for i, (x, l) in enumerate(((-.066, .105), (-.024, .130), (.022, .125), (.064, .100))):
            a = x * 1.55
            Tu(c, [(x * .9, -.005, -.135), (a, -.045, -.150 - l * .55), (a * 1.05, -.115, -.145 - l * .92), (a * 1.0, -.150, -.130 - l * .72)], [.028, .027, .026, .021], tinta, 6)
        Tu(c, [(-.070, -.01, -.055), (-.135, -.045, -.095), (-.148, -.095, -.150)], [.031, .029, .022], tinta, 6)
    return c


def _scarpa(c, s, x, col, fibbia=None, k=1.0, tacco=False):
    E(c, s * x, -.075 * k, .062 * k, .098 * k, .185 * k, .072 * k, col, R=Rz(s * 12), seg=10, an=6)
    if fibbia:
        P(c, [(s * x - .045, .08), (s * x + .045, .08), (s * x + .045, .135), (s * x - .045, .135)], -.12 * k, .03, fibbia, cont=False)


def _calzoni(c, anca, brache, calze, scarpa, fibbia=None, x=.165, r=.135, ginocchio=None, k=1.0):
    """Le due gambe unite: anche tonde, calzoni, calze, scarpe."""
    g = anca * .50 if ginocchio is None else ginocchio
    E(c, 0, 0, anca - .05, .31 * k, .23 * k, .17 * k, brache, seg=12, an=7)
    for s in (-1, 1):
        Tu(c, [(s * x * .85, 0, anca - .08), (s * x * .95, 0, (anca + g) / 2), (s * x, 0, g)], [r * 1.12, r * 1.02, r * .86], brache, 9)
        if calze:
            Tu(c, [(s * x, 0, g + .04), (s * x, .015, g * .62), (s * x, .01, .08)], [r * .74, r * .80, r * .52], calze, 9)
            To(c, [(g - .025, r * .92), (g + .03, r * .95)], fibbia or brache, 9, M=T((s * x, 0, 0)))
        _scarpa(c, s, x, scarpa, fibbia, k)


def _gonna(c, prof, kx, ky, col, seg=20, orlo=None):
    To(c, prof, col, seg, M=Sc(kx, ky, 1))
    if orlo:
        z, r = prof[0]
        balza(c, z + .13, raggio(prof, z + .13)[0] * 1.03, z + .01, r * 1.075, kx, ky, orlo, 16, .025, .0)
    return ("prof", prof, kx, ky)


def gambe(nome):
    """Gambe unite (o la gonna), origine a terra. In alto finiscono tonde alla quota delle anche."""
    c = Costruttore()
    a = dato(nome, "anca")
    if nome == "base":
        _calzoni(c, a, "mano", "mano", "mano")
    elif nome == "generale":
        _calzoni(c, a, "avorio", None, "prugna", x=.175, r=.15, ginocchio=.42)
        for s in (-1, 1):                                                   # stivali col risvolto
            Tu(c, [(s * .175, 0, .56), (s * .178, .01, .30), (s * .175, .0, .07)], [.150, .134, .090], "prugna", 10)
            To(c, [(.49, .166), (.60, .174)], "prugna_3", 10, M=T((s * .175, 0, 0)))
    elif nome == "guardia":
        _calzoni(c, a, "avorio", None, "prugna", x=.165, r=.14, ginocchio=.32)
        for s in (-1, 1):
            Tu(c, [(s * .165, 0, .40), (s * .168, .01, .24), (s * .165, 0, .07)], [.136, .124, .085], "prugna", 10)
            To(c, [(.35, .152), (.42, .158)], "prugna_3", 10, M=T((s * .165, 0, 0)))
            Tu(c, [(s * .245, -.06, a - .22), (s * .285, -.03, .70), (s * .262, -.02, .42)], .016, "celeste_3", 4, cont=False)
    elif nome == "marchese":
        _calzoni(c, a, "oro_3", "avorio_4", "prugna", "oro_2", x=.125, r=.110, k=.90)
    elif nome == "direttrice":
        _calzoni(c, a, "prugna", None, "prugna_3", x=.135, r=.128, ginocchio=.10, k=.92)
        for s in (-1, 1):
            Tu(c, [(s * .125, -.128, a - .25), (s * .135, -.118, .60), (s * .138, -.105, .16)], .012, "prugna_3", 4, cont=False)
    elif nome == "paggetto":
        _calzoni(c, a, "albicocca", "avorio_4", "prugna", "oro_2", x=.115, r=.092, k=.78, ginocchio=.34)
        for s in (-1, 1):                                                   # brache a palloncino
            E(c, s * .125, 0, .46, .165, .165, .135, "albicocca", seg=11, an=7)
            for q in (-35, 10, 50):
                v = [Vector((s * .125, 0, .46)) + Rz(q) @ Vector((0, -.169 * math.cos(rad(t)), .139 * math.sin(rad(t)))) for t in (-55, -20, 20, 55)]
                Tu(c, [tuple(x) for x in v], .012, "albicocca_3", 4, cont=False)
    elif nome == "contessa":                                                # panier largo e piatto
        H = _gonna(c, [(.03, .485), (.09, .50), (.45, .475), (.78, .43), (.98, .36), (1.10, .255), (1.19, .17)], 1.26, .86, "cipria", 22, "avorio")
        decal(c, H, [(-.09, 1.06), (.09, 1.06), (.25, .14), (-.25, .14)], 0, 0, "cipria_2", h=.014, anelli=(.35, .7, 1.0))
        for z, q in ((.86, .13), (.62, .17), (.36, .22)):
            tratto(c, H, [(-q, z + .05), (-q * .5, z - .02), (0, z - .035), (q * .5, z - .02), (q, z + .05)], .024, "avorio", h=.022)
        for s in (-1, 1):
            tratto(c, H, [(s * .09, 1.06), (s * .17, .62), (s * .255, .16)], .020, "avorio", h=.018)
            tratto(c, H, [(s * .20, .80), (s * .33, .66), (s * .47, .74), (s * .53, .82)], .026, "cipria_3", h=.014)
            fiocco(c, s * .205, sup(H, s * .205, .80).y - .02, .80, .28, "lilla")
        for s in (-1, 1):
            _scarpa(c, s, .12, "lilla_3", None, .8)
    elif nome == "vescovo":
        H = _gonna(c, [(.03, .43), (.10, .435), (.55, .42), (.90, .405), (1.06, .36), (1.17, .22)], 1.10, .82, "lilla", 18)
        To(c, [(.05, .448), (.13, .449)], "lilla_3", 18, M=Sc(1.10, .82, 1), cont=False)
        for s in (-1, 1):
            decal(c, H, [(-.066, .34), (.066, .34), (.062, 1.02), (-.062, 1.02)], s * .165, 0, "avorio_4", h=.022, anelli=(.35, .7, 1.0))
            decal(c, H, [(0, .06), (.042, 0), (0, -.06), (-.042, 0)], s * .165, .60, "oro", h=.032, anelli=(1.0,))
            for k in range(4):                                              # frangia della stola
                x = s * .165 - .051 + .034 * k
                q = [tuple(sup(H, x, z, .026)) for z in (.34, .26)]
                Tu(c, q, .013, "oro", 4, cont=False)
        _bottoni(c, H, (0,), (.24, .42, .60, .78, .96), "lilla_3", .024)
        for s in (-1, 1):
            _scarpa(c, s, .13, "prugna_3", None, .9)
    elif nome == "soprano":
        H = _gonna(c, [(.03, .50), (.09, .51), (.40, .465), (.75, .40), (1.0, .34), (1.10, .27), (1.18, .17)], 1.16, .90, "menta", 20, "menta_2")
        for z, r in ((.80, .400), (.50, .456)):                             # balze sovrapposte
            balza(c, z, r, z - .17, r * 1.13, 1.16, .90, "menta_2" if z > .6 else "menta", 13, .03, .035)
        for s in (-1, 1):
            _scarpa(c, s, .12, "menta_3", None, .8)
    elif nome == "sposa":
        H = _gonna(c, [(.03, .52), (.09, .53), (.35, .49), (.70, .41), (1.0, .32), (1.10, .26), (1.18, .17)], 1.10, .90, "avorio", 20, "avorio_4")
        for i, (z, n, q) in enumerate(((.72, 4, .36), (.42, 5, .46))):      # festoni di pizzo
            for k in range(n):
                x0, x1 = -q + 2 * q * k / n, -q + 2 * q * (k + 1) / n
                tratto(c, H, [(x0, z + .06), ((x0 * 3 + x1) / 4, z), ((x0 + x1) / 2, z - .022), ((x0 + x1 * 3) / 4, z), (x1, z + .06)], .017, "avorio_3", h=.010)
                if k:
                    p = sup(H, x0, z + .07, .02)
                    fiore(c, p.x, p.y + .02, p.z, .052, "cipria", "avorio_4", cont=False)
        for s in (-1, 1):
            _scarpa(c, s, .11, "avorio_3", None, .75)
    elif nome == "zia":
        H = _gonna(c, [(.16, .42), (.22, .435), (.60, .425), (.90, .40), (1.03, .33), (1.12, .20)], 1.14, .86, "salvia", 18, "salvia_2")
        for i in range(18):
            x, z = -.40 + .16 * (i % 6) + (.08 if (i // 6) % 2 else 0), .40 + .19 * (i // 6)
            if abs(x) < .43 and not (x < -.02 and z > .3):
                decal(c, H, ellisse(.028, .028, 7), x, z, "avorio_4", h=.010, anelli=(1.0,))
        for s in (-1, 1):
            Tu(c, [(s * .13, 0, .22), (s * .13, 0, .08)], [.065, .052], "avorio_4", 8)
            _scarpa(c, s, .13, "cacao_2", None, .9)
        _cagnolino(c, T((-.27, -.40, .52)))
    return c


def _cagnolino(c, M):
    """La borsa della zia, con il cagnolino che spunta."""
    c.aggiungi(*blocco(.40, .22, .27, .05), mat("cacao_2"), M=M @ T((0, 0, .02)))
    c.aggiungi(*blocco(.42, .24, .05, .02), mat("caramello"), M=M @ T((0, 0, .16)))
    D(c, 0, -.115, .03, .035, .03, "oro_2", seg=7, M=M, cont=False)
    Mt = M @ T((-.02, -.02, .30)) @ Rz(-14)
    E(c, 0, 0, 0, .135, .12, .125, "cane", M=Mt, seg=10, an=7)
    E(c, 0, -.10, -.035, .070, .065, .052, "cane", M=Mt, seg=8, an=6)
    E(c, 0, -.158, -.012, .026, .02, .020, "inchiostro", M=Mt, seg=6, an=5, cont=False)
    for s in (-1, 1):
        P(c, [(s * .05, .08), (s * .15, .06), (s * .185, -.10), (s * .12, -.08)], -.01, .05, "cane_2", M=Mt)
        E(c, s * .052, -.112, .030, .017, .012, .021, "inchiostro", M=Mt, seg=6, an=5, cont=False)
        E(c, s * .10 - .02, -.12, .175, .040, .045, .035, "cane", M=M, seg=7, an=5)
    fiocco(c, .02, -.06, .125, .20, "lilla", M=Mt, code=False)


def impermeabile(nome="generale"):
    """Mantella cerata da mettere sopra il busto (stessa origine): ci scivolano sopra acqua e torte."""
    c = Costruttore()
    w, k = dato(nome, "w"), dato(nome, "collo") / .88
    s = 1.05 if nome in ("contessa", "soprano", "sposa") else 1.0
    pr = [(-.30 * k, .56), (-.05 * k, .53), (.30 * k, .515), (.55 * k, .50), (.70 * k, .455), (.80 * k, .33), (.86 * k, .20)]
    To(c, pr, "cerata", 18, M=Sc(w * s, w * .92, 1))
    H = ("prof", pr, w * s, w * .92)
    To(c, [(-.32 * k, .57), (-.26 * k, .566)], "cerata_2", 18, M=Sc(w * s, w * .92, 1), cont=False)
    tratto(c, H, [(0, -.28 * k), (0, .2 * k), (0, .66 * k)], .010, "cerata_2", h=.010)
    for z in (-.12, .10, .32, .54):                                         # alamari
        p = sup(H, 0, z * k, .014)
        c.aggiungi(*tubo([(p.x - .06, p.y, p.z), (p.x + .06, p.y, p.z)], [.022, .022], 6), mat("oro"), contorno=False)
    for q, (x, z) in enumerate(((-.30, .30), (.26, .02), (.33, .46), (-.24, -.08), (-.13, .50))):       # goccioline che scivolano
        decal(c, H, [(0, .045), (.022, 0), (0, -.022), (-.022, 0)], x * w, z * k, "acqua_2", h=.014, anelli=(1.0,))
    To(c, [(.78 * k, .235), (.95 * k, .235), (.99 * k, .20)], "cerata_2", 14, M=Sc(1, .95, 1))
    return c


# ---------------------------------------------------------------------------
# Le teste: di tre quarti, con le facce che cambiano
# ---------------------------------------------------------------------------
VOLTI = {
    #            raggi della testa      occhi: distanza, quota, raggio; bocca: quota, larghezza; naso: (sporgenza, raggio)
    "base": dict(r=(.33, .32, .37)),
    "generale": dict(r=(.36, .33, .37), naso=(.075, .085), ciglio="avorio_4", spesso=.026, baffi=True),
    "contessa": dict(r=(.31, .31, .36), naso=(.050, .056), ciglio="lilla_3", ciglia=True, rossetto=True, spesso=.012),
    "vescovo": dict(r=(.37, .34, .355), naso=(.055, .078), ciglio="argento", spesso=.020),
    "soprano": dict(r=(.33, .32, .36), naso=(.050, .066), ciglio="bruno", ciglia=True, rossetto=True, guancia="guancia_bruna"),
    "marchese": dict(r=(.275, .29, .385), naso=(.130, .058), ciglio="castano", spesso=.011),
    "sposa": dict(r=(.31, .31, .355), naso=(.045, .055), ciglio="castano", ciglia=True, rossetto=True),
    "direttrice": dict(r=(.31, .31, .37), naso=(.075, .058), ciglio="prugna", spesso=.016),
    "guardia": dict(r=(.33, .32, .37), naso=(.060, .078), ciglio="bruno", spesso=.021, guancia="guancia_bruna", baffetti=True),
    "paggetto": dict(r=(.35, .33, .34), naso=(.035, .056), ciglio="biondo", er=.082, spesso=.014),
    "zia": dict(r=(.345, .325, .355), naso=(.055, .070), ciglio="cacao_2", ciglia=True, spesso=.014),
}


def _volto(nome):
    v = VOLTI[nome]
    rx, ry, rz = v["r"]
    zc = rz + .055
    return dict(H=("sfera", 0, 0, zc, rx, ry, rz), zc=zc, ex=v.get("ex", rx * .40), ez=zc + v.get("ez", .055), er=v.get("er", .074), bz=zc - rz * .52, bl=v.get("bl", .092),
                nz=zc - rz * .13, naso=v.get("naso", (.05, .06)), ciglio=v.get("ciglio", "inchiostro"), spesso=v.get("spesso", .014),
                ciglia=v.get("ciglia"), rossetto=v.get("rossetto"), guancia=v.get("guancia", "guancia"), baffi=v.get("baffi"), pelle=dato(nome, "pelle"))


def punta_naso(nome, verso=1):
    """La punta del naso in coordinate dell'invitato (x, z), con la testa diritta: verso = 1 guarda a destra."""
    v = _volto(nome)
    p = Rz(GIRO) @ (sup(v["H"], 0, v["nz"]) + Vector((0, -v["naso"][0], 0)))
    k = dato(nome, "kt")
    return (verso * p.x * k, dato(nome, "anca") + dato(nome, "collo") + p.z * k)


def _occhio(c, v, s, faccia):
    H, er, x, ez = v["H"], v["er"], s * v["ex"], v["ez"]
    top = ez + er * 1.75
    sp, cg = v["spesso"], v["ciglio"]
    e = "inchiostro"
    if faccia == "ridente":                                                 # occhi chiusi all'insù, con la lacrima
        tratto(c, H, arco(x, ez - er * .45, er * 1.05, er * 1.05, 168, 12, 8), .0155, e, h=.012)
        decal(c, H, [(0, .055), (.024, .005), (.016, -.022), (-.016, -.022), (-.024, .005)], x + s * er * 1.35, ez - er * .75, "acqua_2", h=.022, anelli=(1.0,))
        tratto(c, H, [(x - s * er * .9, top - .01), (x, top + .035), (x + s * er * 1.0, top)], sp, cg, h=.018)
    elif faccia == "impettito":                                             # palpebre a mezz'asta, sguardo dall'alto in basso
        decal(c, H, ellisse(er * 1.16, er * 1.14, 14), x, ez, e, h=.009)
        decal(c, H, ellisse(er * .98, er * .96, 14), x, ez, "bianco", h=.014)
        decal(c, H, ellisse(er * .50, er * .56, 9), x + er * .30, ez - er * .20, e, h=.021, anelli=(1.0,))
        decal(c, H, ellisse(er * .15, er * .15, 6), x + er * .46, ez - er * .02, "bianco", h=.027, anelli=(1.0,))
        decal(c, H, ellisse(er * 1.20, er * 1.16, 10, 0, 180), x, ez + er * .08, v["pelle"], h=.029)
        tratto(c, H, [(x - er * 1.16, ez + er * .06), (x, ez + er * .10), (x + er * 1.16, ez + er * .06)], .011, e, h=.030)
        su = .022 if s > 0 else 0                                           # un sopracciglio più alto dell'altro
        tratto(c, H, [(x - er, top - .012 + su), (x, top + .016 + su), (x + er, top - .004 + su)], sp, cg, h=.018)
    elif faccia == "colpito":                                               # occhi sbarrati
        k = 1.26
        decal(c, H, ellisse(er * k * 1.13, er * k * 1.13, 14), x, ez, e, h=.009)
        decal(c, H, ellisse(er * k * .98, er * k * .98, 14), x, ez, "bianco", h=.014)
        decal(c, H, ellisse(er * .32, er * .34, 8), x, ez, e, h=.021, anelli=(1.0,))
        tratto(c, H, [(x - s * er * .9, top + .055), (x, top + .068), (x + s * er * 1.05, top + .030)], sp, cg, h=.018)
    else:                                                                   # furioso: sopracciglia a V
        decal(c, H, ellisse(er * 1.14, er * 1.10, 14), x, ez, e, h=.009)
        decal(c, H, ellisse(er * .97, er * .93, 14), x, ez, "bianco", h=.014)
        decal(c, H, ellisse(er * .36, er * .42, 8), x - s * er * .10, ez - er * .12, e, h=.021, anelli=(1.0,))
        q = [(-s * er * 1.3, er * .02), (s * er * 1.3, er * .86), (s * er * 1.25, er * 1.35), (-s * er * 1.2, er * 1.20)]
        decal(c, H, q, x, ez, v["pelle"], h=.029)
        tratto(c, H, [(x - s * er * 1.2, ez + er * .22), (x, ez + er * .75), (x + s * er * 1.25, ez + er * 1.30)], sp * 1.25, cg, h=.034)
    if v["ciglia"] and faccia != "furioso":
        r0 = er * (1.45 if faccia == "colpito" else 1.12)
        for a in (18, 42):
            q = rad(180 - a if s < 0 else a)
            zz = ez - (er * .30 if faccia == "ridente" else 0)
            tratto(c, H, [(x + r0 * math.cos(q), zz + r0 * math.sin(q)), (x + (r0 + .04) * math.cos(q), zz + (r0 + .042) * math.sin(q))], .008, e, h=.020, lati=4)


def _bocca(c, v, faccia):
    H, bz, bl = v["H"], v["bz"], v["bl"]
    if v["baffi"]:
        bz -= .035
    if faccia == "impettito":
        if v["rossetto"]:
            decal(c, H, [(-.050, .004), (-.016, .022), (0, .013), (.016, .022), (.050, .004), (0, -.026)], 0, bz, "labbra", h=.012)
            tratto(c, H, [(-.045, bz + .002), (0, bz - .003), (.045, bz + .002)], .005, "bocca", h=.018)
        else:                                                               # bocca piatta, angoli in giù
            tratto(c, H, [(-bl * .62, bz - .020), (-bl * .3, bz + .004), (bl * .3, bz + .004), (bl * .62, bz - .020)], .012, "bocca", h=.012)
    elif faccia == "colpito":                                               # una O
        if v["rossetto"]:
            decal(c, H, ellisse(bl * .64, bl * .86, 12), 0, bz, "labbra", h=.010)
        decal(c, H, ellisse(bl * .48, bl * .66, 12), 0, bz, "bocca", h=.016)
        decal(c, H, ellisse(bl * .28, bl * .24, 8), 0, bz - bl * .34, "lingua", h=.022, anelli=(1.0,))
    elif faccia == "furioso":                                               # digrigna i denti
        q = [(-bl * 1.0, -bl * .50), (-bl * .85, bl * .10), (-bl * .35, bl * .38), (bl * .35, bl * .38), (bl * .85, bl * .10), (bl * 1.0, -bl * .50), (0, -bl * .36)]
        decal(c, H, q, 0, bz, "bocca", h=.012)
        decal(c, H, [(u * .84, w * .74 + bl * .0) for u, w in q], 0, bz, "avorio_4", h=.018)
        tratto(c, H, [(-bl * .72, bz - bl * .06), (0, bz + bl * .02), (bl * .72, bz - bl * .06)], .006, "bocca", h=.024, lati=4)
        for x in (-.42, 0, .42):
            tratto(c, H, [(x * bl, bz + bl * .26), (x * bl * 1.05, bz - bl * .30)], .006, "bocca", h=.024, lati=4)
    else:                                                                   # risata larga
        q = ellisse(bl * 1.10, bl * 1.02, 11, 180, 360) + [(bl * .55, .012), (0, .004), (-bl * .55, .012)]
        decal(c, H, q, 0, bz + bl * .42, "bocca", h=.012)
        decal(c, H, ellisse(bl * .56, bl * .28, 9), 0, bz - bl * .28, "lingua", h=.018, anelli=(1.0,))
        decal(c, H, [(-bl * .84, -.004), (-bl * .66, -bl * .26), (bl * .66, -bl * .26), (bl * .84, -.004), (0, -.002)], 0, bz + bl * .44, "avorio_4", h=.020, anelli=(1.0,))


def _calotta(c, v, col, k=1.06, su=.06, dietro=.045, seg=13, an=8):
    """Capelli: un ellissoide spostato in alto e indietro, che lascia libera la fronte."""
    _, _, _, zc, rx, ry, rz = v["H"]
    E(c, 0, dietro, zc + su, rx * k, ry * k, rz * .99, col, seg=seg, an=an)


def testa(nome, faccia="impettito"):
    """Testa con collo, voltata di tre quarti verso destra; origine nella giuntura del collo."""
    c = Costruttore()
    v = _volto(nome)
    H, zc, pelle = v["H"], v["zc"], v["pelle"]
    _, _, _, _, rx, ry, rz = H
    Tu(c, [(0, .02, -.07), (0, .01, .16)], [.115, .105], pelle, 10)
    E(c, 0, 0, zc, rx, ry, rz, pelle, seg=14, an=10)
    for s in (-1, 1):
        E(c, s * (rx + .010), .03, zc - .02, .045, .055, .075, pelle, seg=8, an=6)
    sp, nr = v["naso"]                                                      # il naso, uno dei punti solleticosi: ben in vista
    p = sup(H, 0, v["nz"])
    if nome == "marchese":                                                  # lungo e all'insù
        Tu(c, [(0, p.y + .06, p.z + .10), (0, p.y - .07, p.z + .02), (0, p.y - sp - .01, p.z + .005)], [.040, .054, .040], pelle, 8)
        E(c, 0, p.y - sp, p.z + .005, .046, .042, .046, pelle, seg=8, an=6)
    else:
        E(c, 0, p.y - sp * .45, p.z, nr, nr * .95, nr * .92, pelle, seg=9, an=7)
    if faccia:
        for s in (-1, 1):
            if faccia != "impettito" or nome != "marchese":
                k = 1.3 if faccia == "furioso" else 1.0
                decal(c, H, ellisse(.052 * k, .036 * k, 9), s * rx * .60, zc - rz * .24, v["guancia"], h=.007)
            _occhio(c, v, s, faccia)
        _bocca(c, v, faccia)
    # --- capelli, cappelli e ornamenti ---
    if nome == "generale":
        _calotta(c, v, "avorio_4", 1.04, .02, .06)
        E(c, 0, .02, zc + .16, rx * .96, ry * .97, rz * .72, pelle, seg=14, an=8)       # stempiato
        yb = sup(H, 0, zc - .13).y
        for s in (-1, 1):                                                   # baffoni a manubrio
            Tu(c, curva([(0, yb - .045, zc - .125), (s * .12, yb - .075, zc - .165), (s * .24, yb + .01, zc - .16), (s * .33, yb + .06, zc - .02)], 6), [.040, .062, .064, .056, .042, .028, .012], "avorio_4", 7)
        # bicorno di traverso, con galloni e coccarda
        q = [(-.50, .02), (-.44, .10), (-.27, .22), (-.10, .31), (.10, .31), (.27, .22), (.44, .10), (.50, .02), (.34, -.035), (0, -.055), (-.34, -.035)]
        M = T((0, -.03, zc + .30)) @ Rz(-14)
        P(c, q, .16, .30, "polvere_3", M=M)
        P(c, [(x * .97, z * .92) for x, z in q], -.13, .035, "polvere", M=M)
        Tu(c, [(x * .97, -.165, z * .95) for x, z in q[:8]], .020, "oro", 5, M=M, cont=False)
        D(c, .0, -.16, .14, .085, .04, "avorio_4", seg=10, M=M)
        D(c, .0, -.195, .14, .045, .03, "oro", seg=8, M=M, cont=False)
        for i in (-1, 0, 1):
            Tu(c, [(i * .02, -.02, .29), (i * .06, -.03, .42), (i * .11, -.03, .47)], [.035, .040, .015], "avorio_4", 6, M=M)
    elif nome == "contessa":
        _calotta(c, v, "parrucca", 1.10, .07, .05)
        E(c, 0, .05, zc + .38, .30, .28, .26, "parrucca", seg=13, an=8)
        E(c, 0, .05, zc + .62, .255, .24, .24, "parrucca", seg=12, an=8)
        E(c, 0, .05, zc + .82, .17, .16, .15, "parrucca", seg=11, an=7)
        for s in (-1, 1):                                                   # boccoli orizzontali
            for i, (z, r) in enumerate(((-.10, .070), (.05, .078), (.20, .082))):
                E(c, s * (rx + .035 + .012 * i), -.02, zc + z, r, .125, r, "parrucca_2" if i % 2 else "parrucca", seg=9, an=6)
            E(c, s * (rx + .03), -.06, zc - .215, .024, .022, .036, "oro", seg=6, an=5, cont=False)
        HP = ("sfera", 0, .05, zc + .44, .315, .29, .40)
        tratto(c, HP, [(-.24, zc + .34), (-.10, zc + .42), (.06, zc + .54), (.18, zc + .70)], .030, "lilla", h=.012, lati=6)     # nastro
        fiore(c, -.12, -.265, zc + .44, .075, "cipria", "avorio_4")
        fiore(c, .10, -.235, zc + .62, .070, "lilla_2", "avorio_4")
        Tu(c, curva([(0, .03, zc + .92), (.04, .02, zc + 1.10), (.20, .02, zc + 1.10)], 4), [.03, .055, .062, .045, .012], "cipria", 6)      # piuma
        decal(c, H, ellisse(.013, .013, 6), .125, v["bz"] + .02, "inchiostro", h=.012, anelli=(1.0,))
    elif nome == "vescovo":
        E(c, 0, -.04, zc - rz * .72, .24, .22, .12, pelle, seg=11, an=6)     # doppio mento
        _calotta(c, v, "argento", 1.05, .0, .06)
        E(c, 0, .01, zc + .14, rx * .97, ry * .98, rz * .74, pelle, seg=14, an=8)
        M = T((0, .02, zc + .235))                                          # mitra
        To(c, [(0, .325), (.09, .330)], "oro", 16, M=M @ Sc(1, .95, 1))
        q = [(-.315, .06), (-.335, .24), (-.22, .42), (0, .58), (.22, .42), (.335, .24), (.315, .06)]
        P(c, q, .24, .14, "avorio_2", M=M)
        P(c, q, -.03, .16, "avorio_4", M=M)
        Tu(c, [(x * .97, -.19, z * .985) for x, z in q], .018, "oro", 5, M=M, cont=False)
        P(c, [(-.035, .08), (.035, .08), (.035, .53), (-.035, .53)], -.185, .018, "oro", M=M, cont=False)
        P(c, [(0, .40), (.075, .30), (0, .20), (-.075, .30)], -.20, .035, "lilla", M=M)
    elif nome == "soprano":
        _calotta(c, v, "bruno", 1.09, .07, .06)
        E(c, 0, .06, zc + .43, .215, .20, .19, "bruno", seg=12, an=8)        # chignon altissimo
        E(c, 0, .06, zc + .62, .13, .12, .11, "bruno", seg=10, an=7)
        HT = ("sfera", 0, .03, zc + .10, rx * 1.10, ry * 1.10, rz * 1.02)
        for i in range(7):                                                  # diadema
            a = -54 + 18 * i
            x = .30 * math.sin(rad(a))
            z = zc + .335 - .09 * abs(a) / 54
            q = sup(HT, x, z, .0)
            h = .15 - .05 * abs(i - 3) / 1.5
            Tu(c, [tuple(q), (q.x * 1.05, q.y - .01, q.z + h)], [.030, .010], "oro_2", 5)
            E(c, q.x * 1.05, q.y - .01, q.z + h, .020, .02, .020, "avorio_4", seg=6, an=4, cont=False)
        for s in (-1, 1):
            Tu(c, curva([(s * rx * .95, .0, zc + .10), (s * (rx + .10), .0, zc - .08), (s * (rx + .03), -.03, zc - .25)], 4), [.05, .055, .045, .035, .012], "bruno", 6)
            E(c, s * (rx + .025), -.06, zc - .15, .032, .03, .045, "oro_2", seg=7, an=5, cont=False)
        decal(c, H, ellisse(.014, .014, 6), -.12, v["bz"] + .035, "inchiostro", h=.012, anelli=(1.0,))
    elif nome == "marchese":
        _calotta(c, v, "parrucca", 1.12, .075, .06)
        E(c, 0, .07, zc + .33, .20, .21, .17, "parrucca", seg=11, an=7)
        for s in (-1, 1):
            for z, r in ((.0, .068), (.135, .075)):
                E(c, s * (rx + .045), .01, zc + z, r, .12, r, "parrucca_2" if z else "parrucca", seg=9, an=6)
        Tu(c, [(-.06, .33, zc + .05), (-.12, .36, zc - .18), (-.12, .34, zc - .38)], [.09, .075, .03], "parrucca", 8)
        fiocco(c, -.13, .40, zc - .02, .36, "prugna", M=Rz(-20))
        for s in (-1, 1):                                                   # baffetti sottili
            tratto(c, H, [(s * .015, zc - .125), (s * .075, zc - .120), (s * .115, zc - .085)], .010, "castano", h=.014)
        x, z = v["ex"], v["ez"]                                             # monocolo con la catenella
        pm = sup(H, x, z, .035)
        c.aggiungi(*toro(.100, .012, 16, 5), mat("oro_3"), M=T(tuple(pm)) @ Rz(20), contorno=False)
        Tu(c, curva([(x + .09, pm.y + .04, z - .05), (x + .16, pm.y + .10, z - .22), (x + .07, pm.y + .12, z - .40)], 5), .008, "oro_3", 4, cont=False)
        decal(c, H, ellisse(.013, .013, 6), -.105, zc - .13, "inchiostro", h=.012, anelli=(1.0,))
    elif nome == "sposa":
        _calotta(c, v, "castano", 1.09, .07, .055)
        E(c, 0, .16, zc + .30, .18, .17, .15, "castano", seg=11, an=7)
        # velo: una campana aperta davanti, che scende dietro le spalle
        v_, f_ = [], []
        n = 11
        rr = [(zc + .43, .16), (zc + .30, .33), (zc + .05, .44), (zc - .25, .50), (zc - .55, .57)]
        for j, (z, r) in enumerate(rr):
            for i in range(n):
                a = rad(-18 + 216 * i / (n - 1))
                q = r * (1 + (.045 if (i % 2 and j > 1) else 0))
                v_.append((q * math.cos(a), .06 + q * .80 * math.sin(a), z - (.03 if (i % 2 and j == 4) else 0)))
        for j in range(len(rr) - 1):
            for i in range(n - 1):
                a, b = j * n + i, j * n + i + 1
                f_.append([a, b, b + n, a + n])
        c.aggiungi(v_, f_, mat("avorio_4"), contorno=False)
        bordo = [v_[j * n] for j in range(len(rr))]
        Tu(c, bordo, .014, "avorio_3", 5)
        Tu(c, [v_[j * n + n - 1] for j in range(len(rr))], .014, "avorio_3", 5)
        for i in range(7):                                                  # coroncina di fiori
            a = rad(-72 + 24 * i)
            q = Vector((.325 * math.sin(a), .04 - .325 * math.cos(a), zc + .245 + .05 * math.cos(a)))
            fiore(c, 0, 0, 0, .080 if i % 2 == 0 else .066, ("avorio_4", "lilla_2", "cipria")[i % 3], "oro_2", M=T(tuple(q)) @ Rz(math.degrees(a)) @ Rx(-14))
        for s in (-1, 1):
            E(c, s * (rx + .03), -.05, zc - .13, .022, .02, .030, "avorio_4", seg=6, an=5, cont=False)
    elif nome == "direttrice":
        _calotta(c, v, "argento", 1.12, .085, .05)
        for s in (-1, 1):                                                   # caschetto
            E(c, s * (rx + .005), .05, zc - .04, .085, .20, .25, "argento", seg=9, an=7)
        E(c, -.09, -.22, zc + .27, .22, .11, .085, "argento", R=Ry(-14), seg=9, an=6)
        for s in (-1, 1):                                                   # occhialini tondi
            pm = sup(H, s * v["ex"], v["ez"], .040)
            c.aggiungi(*toro(.112, .012, 16, 5), mat("oro_3"), M=T(tuple(pm)) @ Rz(s * 20), contorno=False)
        pm = sup(H, 0, v["ez"] + .02, .055)
        Tu(c, [(-.035, pm.y, pm.z), (.035, pm.y, pm.z)], .010, "oro_3", 4, cont=False)
        Tu(c, [(.40, -.14, zc - .10), (.10, -.14, zc + .52)], [.018, .007], "avorio_4", 6)      # la bacchetta infilata nei capelli
        E(c, .42, -.14, zc - .14, .032, .032, .050, "caramello", seg=7, an=6)
    elif nome == "guardia":
        _calotta(c, v, "bruno", 1.03, .0, .06)
        M = T((0, .02, zc + .20))                                           # colbacco
        To(c, [(-.03, .335), (.06, .372), (.28, .395), (.50, .365), (.64, .27), (.70, .10)], "prugna", 13, M=M)
        rnd = random.Random(7)
        for i in range(16):                                                 # ciuffi di pelo
            a, z = rad(-80 + 160 * (i % 6) / 5 + rnd.uniform(-8, 8)), .10 + .19 * (i // 6)
            r = .385
            b = Vector((r * math.sin(a), -r * math.cos(a), z))
            Tu(c, [tuple(M @ b), tuple(M @ (b * 1.02 + Vector((0, -.012, -.085))))], [.030, .006], "prugna_2", 4, cont=False)
        fiocco_z = zc + .44
        D(c, 0, -.35, fiocco_z, .075, .05, "oro_2", seg=9)
        Tu(c, [(.05, -.33, fiocco_z + .02), (.12, -.30, fiocco_z + .20), (.10, -.28, fiocco_z + .32)], [.03, .05, .015], "celeste_2", 6)
        Tu(c, [tuple(sup(H, x, z, .012)) for x, z in ((-.31, zc + .14), (-.30, zc - .10), (-.20, zc - .27), (0, zc - .345), (.20, zc - .27), (.30, zc - .10), (.31, zc + .14))], .017, "oro", 5, cont=False)
        yb = sup(H, 0, zc - .12).y
        for s in (-1, 1):
            Tu(c, [(0, yb - .035, zc - .118), (s * .075, yb - .035, zc - .132), (s * .13, yb + .0, zc - .105)], [.028, .032, .010], "bruno", 6)
    elif nome == "paggetto":
        _calotta(c, v, "biondo", 1.11, .06, .05)
        for i in range(5):                                                  # frangetta
            x = -.20 + .10 * i
            p = sup(H, x, zc + .175, .0)
            E(c, p.x, p.y - .005, p.z, .068, .05, .075, "biondo", seg=7, an=5)
        for s in (-1, 1):
            E(c, s * (rx + .0), .02, zc - .05, .075, .17, .17, "biondo", seg=8, an=6)
        E(c, -.05, .02, zc + .31, .36, .33, .115, "albicocca", R=Ry(-10), seg=13, an=7)         # berretto
        To(c, [(-.02, .335), (.05, .335)], "avorio", 14, M=T((0, .02, zc + .235)))
        Tu(c, curva([(.18, -.20, zc + .34), (.10, -.12, zc + .62), (-.18, .02, zc + .60)], 5), [.022, .055, .070, .066, .045, .012], "avorio_4", 7)
        for x, z in ((.10, -.02), (.145, -.045), (.10, -.07), (-.10, -.02), (-.145, -.045), (-.10, -.07)):
            decal(c, H, ellisse(.010, .010, 5), x, zc + z, "albicocca_3", h=.012, anelli=(1.0,))
        if faccia == "ridente":
            decal(c, H, [(-.018, 0), (.018, 0), (.018, -.028), (-.018, -.028)], .0, v["bz"] + .036, "bocca", h=.027, anelli=(1.0,))
    elif nome == "zia":
        _calotta(c, v, "castano", 1.10, .05, .055)
        for s in (-1, 1):
            for i, (z, r) in enumerate(((-.13, .080), (.02, .092), (.17, .090))):
                E(c, s * (rx + .03), .02, zc + z, r, .12, r, "castano", seg=8, an=6)
            E(c, s * (rx + .04), -.07, zc - .235, .024, .022, .034, "avorio_4", seg=6, an=5, cont=False)
        M = T((0, .0, zc + .285)) @ Rx(-5) @ Ry(-7)                         # cappello con i fiori
        To(c, [(-.03, .43), (.0, .46), (.03, .43), (.05, .27), (.20, .25), (.25, .16)], "avorio_2", 16, M=M @ Sc(1, .90, 1))
        To(c, [(.045, .285), (.115, .270)], "salvia_3", 16, M=M @ Sc(1, .90, 1), cont=False)
        for x, z, r, q in ((-.17, .13, .095, "lilla_2"), (.0, .17, .110, "avorio_4"), (.17, .12, .090, "cipria")):
            fiore(c, x, -.245 + abs(x) * .25, z, r, q, "oro_2", M=M)
        for s in (-1, 1):
            P(c, [(s * .20, .20), (s * .31, .30), (s * .33, .17), (s * .25, .10)], -.14, .03, "foglia", M=M)
    c.trasforma(Rz(GIRO) @ Sc(*(dato(nome, "kt"),) * 3))
    return c


# ---------------------------------------------------------------------------
# Gli oggetti da mano: il colore dice la famiglia
# ---------------------------------------------------------------------------
OGGETTI = ["brocca", "calice", "vaso", "torta", "calamaio", "budino", "tromba", "petardo", "ventaglio", "piumino"]
FAMIGLIE = ["bagnato", "sporco", "spavento", "solletico"]
FAMIGLIA = {"brocca": "bagnato", "calice": "bagnato", "vaso": "bagnato", "torta": "sporco", "calamaio": "sporco", "budino": "sporco",
            "tromba": "spavento", "petardo": "spavento", "ventaglio": "solletico", "piumino": "solletico"}
# dove lo stringe la mano: (x, z) nell'oggetto e quanto sporge davanti (y)
PRESA = {"brocca": (-.27, .34, -.02), "calice": (0, .15, -.03), "vaso": (0, .20, -.17), "torta": (0, .0, -.10), "calamaio": (0, .16, -.15), "budino": (0, .0, -.10),
         "tromba": (0, .30, -.04), "petardo": (0, .22, -.09), "ventaglio": (0, .08, -.04), "piumino": (0, .16, -.03)}


def oggetto_mano(nome, mosse=True):
    """Un oggetto da mano, origine alla base. mosse=False toglie i trattini del tremolio al budino."""
    c = Costruttore()
    if nome == "brocca":
        pr = [(0, .16), (.04, .185), (.16, .225), (.30, .215), (.44, .140), (.54, .120), (.64, .155), (.70, .175)]
        To(c, pr, "acqua", 14)
        To(c, [(.700, .150), (.712, .150)], "acqua_4", 12, cont=False)       # l'acqua a filo
        H = ("prof", pr, 1, 1)
        To(c, [(.215, .227), (.285, .223)], "avorio_4", 14, cont=False)
        for x in (-.13, 0, .13):
            decal(c, H, [(0, .055), (.035, 0), (0, -.055), (-.035, 0)], x, .125, "acqua_4", h=.010, anelli=(1.0,))
        P(c, [(.12, .56), (.27, .70), (.285, .735), (.10, .725)], .07, .14, "acqua")     # beccuccio
        Tu(c, curva([(-.12, 0, .60), (-.36, 0, .66), (-.36, 0, .26), (-.18, 0, .20)], 7), .034, "acqua_3", 7)
        To(c, [(-.005, .175), (.03, .185)], "oro", 14)
    elif nome == "calice":
        To(c, [(0, .15), (.02, .15), (.045, .05), (.07, .032), (.14, .032)], "oro", 12)
        E(c, 0, 0, .17, .052, .052, .045, "oro_2", seg=9, an=6)
        To(c, [(.18, .035), (.24, .040), (.28, .12), (.36, .175), (.46, .19), (.60, .175)], "acqua", 14)
        To(c, [(.575, .184), (.625, .182)], "oro_2", 14)
        To(c, [(.622, .155), (.634, .155)], "acqua_4", 12, cont=False)
        H = ("prof", [(.18, .035), (.24, .040), (.28, .12), (.36, .175), (.46, .19), (.60, .175)], 1, 1)
        for x in (-.10, 0, .10):
            decal(c, H, [(0, .06), (.028, 0), (0, -.05), (-.028, 0)], x, .47, "acqua_4", h=.008, anelli=(1.0,))
    elif nome == "vaso":
        pr = [(0, .13), (.03, .145), (.14, .195), (.28, .200), (.38, .130), (.44, .115), (.50, .165)]
        To(c, pr, "acqua", 14)
        H = ("prof", pr, 1, 1)
        To(c, [(.485, .172), (.52, .172)], "avorio_4", 14)
        tratto(c, H, [(-.16, .20), (-.08, .27), (0, .20), (.08, .27), (.16, .20)], .016, "avorio_4", h=.006)
        for x, z, gx in ((-.17, .70, -8), (.02, .82, 0), (.18, .68, 8), (-.08, .60, 0), (.10, .60, 0)):
            Tu(c, [(x * .3, .02, .46), (x * .8, .02, z)], .016, "foglia", 5)
        for s in (-1, 1):
            P(c, [(s * .05, .50), (s * .20, .60), (s * .32, .56), (s * .22, .49)], .03, .04, "foglia")
        for x, z, r, q in ((-.17, .72, .115, "avorio_4"), (.02, .83, .125, "acqua_2"), (.19, .70, .110, "lilla_2"), (-.05, .62, .095, "lilla_2"), (.10, .59, .090, "avorio_4")):
            fiore(c, x, -.03 - (.86 - z) * .22, z, r, q, "oro_2")
    elif nome == "torta":
        To(c, [(.0, .13), (.025, .20), (.05, .30), (.07, .30)], "avorio_4", 16)
        To(c, [(.07, .245), (.10, .255), (.27, .255), (.29, .24)], "cacao", 14)
        balza(c, .300, .235, .215, .272, 1, 1, "avorio", 9, .02, .035)
        To(c, [(.285, .262), (.305, .245)], "avorio", 14, cont=False)
        To(c, [(.30, .155), (.33, .160), (.48, .160), (.50, .145)], "cacao_2", 13)
        balza(c, .510, .145, .440, .176, 1, 1, "avorio", 7, .025, .035)
        To(c, [(.495, .168), (.515, .150)], "avorio", 13, cont=False)
        for i in range(7):
            a = rad(180 + 30 * i)
            E(c, .222 * math.cos(a), .222 * math.sin(a), .325, .034, .034, .034, "caramello", seg=7, an=5)
        for i in range(4):
            a = rad(195 + 50 * i)
            E(c, .10 * math.cos(a), .10 * math.sin(a), .535, .036, .036, .036, "avorio_4", seg=7, an=5)
        E(c, 0, 0, .575, .066, .066, .066, "cacao_3", seg=9, an=6)
        Tu(c, [(0, 0, .62), (.03, 0, .70)], [.012, .008], "foglia", 5)
    elif nome == "calamaio":
        To(c, [(0, .20), (.04, .215), (.22, .205), (.28, .12), (.31, .10), (.40, .10), (.42, .125), (.46, .125)], "cacao", 8)
        To(c, [(.455, .095), (.468, .095)], "cacao_3", 8, cont=False)
        P(c, [(-.095, .07), (.095, .07), (.095, .20), (-.095, .20)], -.185, .03, "avorio_4")
        tratto(c, ("piano", -.215), [(-.05, .115), (-.02, .16), (.01, .11), (.05, .155)], .009, "cacao_3", h=.002)
        Tu(c, [(-.095, -.075, .44), (-.10, -.115, .36), (-.105, -.160, .24)], [.030, .024, .030], "cacao_3", 6)       # l'inchiostro che cola
        Tu(c, [(.0, .0, .40), (.10, .0, .62), (.17, 0, .88)], [.014, .014, .008], "avorio_2", 5)                      # la penna d'oca
        P(c, [(.06, .56), (.06, .72), (.10, .84), (.20, .98), (.235, .84), (.22, .70), (.15, .59)], .0, .03, "avorio_4")
        tratto(c, ("piano", -.032), [(.085, .58), (.15, .78), (.195, .94)], .007, "avorio_3", h=.002)
    elif nome == "budino":
        To(c, [(.0, .13), (.025, .20), (.05, .29), (.07, .29)], "avorio_4", 16)
        n = 12                                                              # sformato a spicchi, un po' storto: tremola
        v, f = [], []
        for j, (z, r, dx) in enumerate(((.07, .235, 0), (.16, .232, .006), (.32, .190, .020), (.44, .150, .034), (.475, .115, .038))):
            for k in range(2 * n):
                a = math.pi * k / n
                q = r * (1.0 if k % 2 == 0 else .90)
                v.append((dx + q * math.cos(a), q * math.sin(a), z))
        for j in range(4):
            for k in range(2 * n):
                k2 = (k + 1) % (2 * n)
                f.append([j * 2 * n + k, j * 2 * n + k2, (j + 1) * 2 * n + k2, (j + 1) * 2 * n + k])
        f.append([4 * 2 * n + k for k in range(2 * n)])
        c.aggiungi(v, f, mat("cacao"))
        balza(c, .492, .125, .385, .195, 1, 1, "caramello", 7, .05, .05, M=T((.034, 0, 0)))
        To(c, [(.470, .150), (.496, .10)], "caramello", 12, M=T((.034, 0, 0)), cont=False)
        E(c, .040, 0, .525, .072, .072, .055, "avorio_4", seg=9, an=6)
        E(c, .045, 0, .585, .030, .030, .040, "avorio_4", seg=7, an=5)
        if mosse:                                                           # trattini del tremolio: staccati dal dolce, sopra un vestito sembrano schegge
            for s in (-1, 1):                                                   # i segni del tremolio
                tratto(c, ("piano", -.05), [(s * .30 + .01, .24), (s * .335 + .01, .31), (s * .30 + .01, .38)], .014, "cacao_2")
    elif nome == "tromba":
        Tu(c, [(0, 0, .03), (0, 0, .60)], [.030, .034], "squillo", 8)
        To(c, [(0, .050), (.03, .055), (.07, .026)], "squillo_3", 10)
        pr = [(.56, .036), (.68, .060), (.78, .110), (.86, .190), (.90, .235)]
        To(c, pr, "squillo", 16)
        To(c, [(.885, .235), (.915, .235)], "squillo_2", 16)
        To(c, [(.914, .20), (.918, .20)], "squillo_3", 14, cont=False)
        P_ = curva([(0, 0, .56), (.02, 0, .66), (.21, 0, .62), (.21, 0, .36), (.21, 0, .10), (.02, 0, .06), (0, 0, .16)], 11)
        Tu(c, P_, .026, "squillo", 7)
        for i in range(3):                                                  # i pistoni
            Tu(c, [(.10, -.01, .25 + .085 * i), (.17, -.01, .25 + .085 * i)], .030, "squillo_3", 7, cont=False)
            E(c, .10, -.01, .25 + .085 * i, .028, .036, .036, "avorio_4", seg=7, an=5, cont=False)
        fiocco(c, -.02, -.035, .55, .24, "lilla")
    elif nome == "petardo":
        To(c, [(0, .10), (.02, .115), (.50, .115), (.52, .10)], "squillo", 12)
        for z0, z1, q in ((.05, .11, "prugna_2"), (.41, .47, "prugna_2")):
            To(c, [(z0, .121), (z1, .121)], q, 12, cont=False)
        H = ("prof", [(0, .117), (.52, .117)], 1, 1)
        q = []
        for i in range(10):
            a, r = rad(90 + 36 * i), .068 if i % 2 == 0 else .030
            q.append((r * math.cos(a), r * math.sin(a)))
        decal(c, H, q, 0, .335, "avorio_4", h=.010, anelli=(1.0,))
        To(c, [(.50, .125), (.52, .130), (.68, .012)], "squillo_3", 12)
        Tu(c, curva([(.02, 0, .66), (.02, 0, .82), (.16, 0, .72), (.18, 0, .84)], 7), .014, "avorio_3", 5)
        q = []
        for i in range(14):                                                 # la scintilla
            a, r = rad(90 + 360 / 14 * i), .095 if i % 2 == 0 else .045
            q.append((.18 + r * math.cos(a), .86 + r * math.sin(a)))
        P(c, q, .0, .05, "squillo_2")
        E(c, .18, -.05, .86, .030, .02, .030, "avorio_4", seg=7, an=5, cont=False)
    elif nome == "ventaglio":
        for i in range(7):
            a = -48 + 16 * i
            M = T((0, .035 - .011 * abs(i - 3) + .004 * i, .10)) @ Ry(a)
            l = .66 - .012 * abs(i - 3) ** 2
            q = [(-.018, .10), (-.075, .26), (-.098, .42), (-.080, l - .09), (0, l), (.080, l - .09), (.098, .42), (.075, .26), (.018, .10)]
            P(c, q, -.004 * i, .034, "fucsia" if i % 2 == 0 else "fucsia_2", M=M)
            tratto(c, ("piano", -.037 - .004 * i), [(0, .14), (0, l - .10)], .008, "fucsia_3", h=.002, M=M)
            Tu(c, [(0, -.02, -.02), (0, -.025, .20)], .018, "avorio_4", 5, M=M, cont=False)
        D(c, 0, -.02, .10, .058, .06, "oro_2", seg=10)
        Tu(c, [(0, 0, .10), (0, 0, .0)], .034, "oro", 8)
        Tu(c, curva([(0, 0, .01), (-.02, -.01, -.03), (.03, -.01, -.05), (.01, -.01, -.0)], 4), .012, "fucsia_3", 5)
        c.trasforma(T((0, 0, .045)))
    elif nome == "piumino":
        Tu(c, [(0, 0, .02), (0, 0, .18), (0, 0, .36)], [.036, .028, .036], "oro", 8)
        E(c, 0, 0, .03, .045, .045, .042, "oro_2", seg=8, an=6)
        To(c, [(.33, .06), (.37, .075), (.41, .055)], "oro_2", 10)
        E(c, 0, 0, .66, .14, .13, .24, "fucsia", seg=11, an=8)
        for j, (z, r, n, k) in enumerate(((.47, .120, 7, 1.0), (.61, .150, 7, 1.08), (.75, .125, 6, 1.0), (.88, .070, 5, .85))):     # piume a ciuffi, morbide
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (j % 2)) / n + .2
                M = T((r * math.cos(a), r * math.sin(a), z)) @ Rz(math.degrees(a)) @ Ry(34)
                E(c, .02, 0, -.02, .058 * k, .070 * k, .118 * k, "fucsia_2" if (i + j) % 2 else "fucsia", R=I4, seg=7, an=6, M=M)
        E(c, .01, 0, .955, .050, .050, .060, "fucsia_2", seg=8, an=6)
    return c


def _goccia(c, x, z, r, col, y=0, gira=0, chiaro=None, spess=.05, M=I4):
    q = [(r * math.cos(rad(a)), r * math.sin(rad(a))) for a in range(150, 391, 24)] + [(r * .42, r * 1.15), (0, r * 2.0), (-r * .42, r * 1.15)]
    P(c, q, 0, spess, col, M=M @ T((x, y, z)) @ Ry(gira))
    if chiaro:
        P(c, ellisse(r * .26, r * .40, 7, x=-r * .40, z=.0), -spess * .9, .015, chiaro, M=M @ T((x, y, z)) @ Ry(gira), cont=False)


def _chiazza(n, r, seme, amp=.26):
    rnd = random.Random(seme)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        q = r * (1 + (amp if i % 2 == 0 else -amp * .75) + rnd.uniform(-.07, .07))
        out.append((q * math.cos(a), q * math.sin(a)))
    return out


def stella_piatta(c, x, y, z, r, col, spess=.05, punte=5, dentro=.46, gira=0, M=I4, cont=True):
    q = []
    for i in range(punte * 2):
        a, k = rad(90 + gira + 180 * i / punte), r if i % 2 == 0 else r * dentro
        q.append((x + k * math.cos(a), z + k * math.sin(a)))
    P(c, q, y, spess, col, M=M, cont=cont)


def schizzo(famiglia):
    """Quello che resta addosso fino alla fine dell'atto: piatto, rivolto alla camera, origine al centro."""
    c = Costruttore()
    if famiglia == "bagnato":
        P(c, [(x, z * .62 + .04) for x, z in _chiazza(16, .20, 5, .14)], 0, .035, "acqua_2")
        P(c, [(x * .62 - .02, z * .36 + .07) for x, z in _chiazza(12, .18, 8, .10)], -.030, .02, "acqua_4", cont=False)
        for x, z, r, g in ((-.19, -.18, .060, -6), (.0, -.27, .072, 0), (.18, -.16, .056, 6), (-.29, .10, .044, -40), (.30, .12, .048, 40), (.08, .25, .042, 14)):
            _goccia(c, x, z, r, "acqua", -.03, g, "acqua_4")
    elif famiglia == "sporco":
        P(c, _chiazza(18, .22, 11, .26), 0, .045, "cacao")
        for x, l, r in ((-.12, .27, .045), (.03, .36, .052), (.15, .24, .040)):       # colature
            Tu(c, [(x, -.03, -.05), (x, -.035, -l + .03), (x, -.035, -l)], [r * .80, r * .62, r * .80], "cacao", 7)
            E(c, x, -.036, -l, r, r * .8, r * 1.15, "cacao", seg=8, an=6)
        P(c, [(x * .52 - .04, z * .46 + .05) for x, z in _chiazza(12, .20, 13, .16)], -.040, .03, "avorio", cont=False)
        E(c, .09, -.05, .02, .045, .03, .040, "cacao_3", seg=7, an=5)
        for x, z, r in ((.31, .15, .036), (-.29, .20, .042), (.23, .29, .028), (-.31, -.12, .026)):
            E(c, x, -.02, z, r, .025, r, "cacao_2", seg=7, an=5)
    elif famiglia == "spavento":
        for x, z, r, g, q in ((0, .03, .165, 0, "squillo"), (-.24, .15, .095, 18, "squillo_2"), (.24, .17, .105, -14, "squillo"), (-.20, -.17, .085, -12, "squillo"), (.21, -.15, .078, 20, "squillo_2")):
            stella_piatta(c, x, 0, z, r, q, gira=g)
            stella_piatta(c, x, -.046, z, r * .45, "avorio_4", .016, gira=g, cont=False)
    else:
        for x, z, g, k, q in ((-.17, .06, -38, 1.0, "fucsia"), (.15, .11, 30, .95, "fucsia_2"), (.02, -.17, 74, .85, "fucsia"), (.26, -.17, 8, .55, "fucsia_2"), (-.27, -.19, -14, .55, "fucsia_2")):
            M = T((x, -.02 * k, z)) @ Ry(g) @ Sc(k, 1, k)
            P(c, [(0, -.20), (.055, -.11), (.085, .02), (.062, .14), (0, .22), (-.062, .14), (-.085, .02), (-.055, -.11)], 0, .035, q, M=M)
            Tu(c, [(0, -.040, -.26), (0, -.042, .14)], [.010, .006], "avorio_4", 4, M=M, cont=False)
            for s in (-1, 1):
                Tu(c, [(0, -.041, -.02), (s * .05, -.041, .03)], .006, "fucsia_3", 4, M=M, cont=False)
    return c


def corona():
    """La corona dell'incoronazione, origine alla base."""
    c = Costruttore()
    To(c, [(0, .215), (.02, .235), (.10, .235), (.12, .215)], "oro", 14)
    To(c, [(.035, .243), (.085, .243)], "oro_2", 14, cont=False)
    E(c, 0, 0, .19, .195, .195, .13, "lilla", seg=12, an=7)
    for i in range(8):
        a = rad(45 * i + 22.5)
        x, y = .222 * math.cos(a), .222 * math.sin(a)
        M = T((x, y, .10)) @ Rz(math.degrees(a) + 90)
        P(c, [(-.070, 0), (.070, 0), (.045, .10), (0, .21), (-.045, .10)], .018, .036, "oro", M=M)
        E(c, x * 1.0, y * 1.0, .335, .033, .033, .033, "avorio_4", seg=7, an=5)
    H = ("prof", [(0, .245), (.12, .245)], 1, 1)
    for x, q in ((-.15, "menta_3"), (0, "lilla_3"), (.15, "menta_3")):
        decal(c, H, [(0, .036), (.034, 0), (0, -.036), (-.034, 0)], x, .06, q, h=.014, anelli=(1.0,))
    return c


def paletta():
    """La paletta dell'asta, origine alla base del manico."""
    c = Costruttore()
    Tu(c, [(0, 0, 0), (0, 0, .36)], [.036, .030], "caramello", 8)
    D(c, 0, .03, .58, .235, .055, "prugna_3", seg=18)
    D(c, 0, -.018, .58, .195, .020, "avorio_4", seg=18, cont=False)
    Tu(c, [(-.055, -.045, .675), (.065, -.045, .675), (-.015, -.045, .485)], .021, "prugna", 5, cont=False)      # un 7
    Tu(c, [(-.035, -.046, .580), (.060, -.046, .580)], .015, "prugna", 5, cont=False)
    return c


def vassoio():
    """Vassoio d'argento con i manici, origine alla base."""
    c = Costruttore()
    K = Sc(1.25, .80, 1)
    To(c, [(0, .30), (.02, .34), (.05, .375), (.062, .375)], "argento", 18, M=K)
    To(c, [(.045, .380), (.070, .380)], "oro_2", 18, M=K, cont=False)
    To(c, [(.060, .335), (.076, .335)], "parrucca", 18, M=K, cont=False)
    To(c, [(.070, .215), (.080, .215)], "argento", 18, M=K, cont=False)
    for s in (-1, 1):
        Tu(c, curva([(s * .43, -.08, .05), (s * .58, -.09, .10), (s * .58, .09, .10), (s * .43, .08, .05)], 5), .020, "oro", 6)
    return c


# ---------------------------------------------------------------------------
# Il valletto, di spalle
# ---------------------------------------------------------------------------
POSE_VALLETTO = ["porta", "porge"]
VASSOIO_VALLETTO = {"porta": (.80, -.10, 1.98), "porge": (.86, -.30, 1.34)}


def valletto(posa="porta"):
    """Il valletto di spalle, con il vassoio (vuoto: gli oggetti ce li mette il canvas in VASSOIO_VALLETTO). Origine a terra."""
    c = Costruttore()
    for s in (-1, 1):
        Tu(c, [(s * .135, 0, .90), (s * .145, 0, .52)], [.145, .118], "prugna_3", 9)
        Tu(c, [(s * .145, 0, .54), (s * .148, -.02, .32), (s * .145, 0, .06)], [.090, .100, .064], "avorio_4", 9)
        E(c, s * .15, .06, .065, .092, .165, .068, "prugna", seg=8, an=5)
    M = I4
    if posa == "porge":                                                     # si inchina verso destra
        M = T((0, 0, .88)) @ Ry(13) @ T((0, 0, -.88))
    pr = [(.56, .44), (.75, .38), (.92, .32), (1.05, .30), (1.28, .33), (1.48, .345), (1.60, .25), (1.68, .13)]
    K = Sc(1.06, .76, 1)
    To(c, pr, "lilla_3", 14, M=M @ K)
    To(c, [(.555, .447), (.62, .433)], "oro", 16, M=M @ K, cont=False)
    H = ("prof", pr, 1.06, .76)
    tratto(c, H, [(0, .60), (0, .95)], .014, "prugna", h=.006, M=M)        # lo spacco delle falde
    for s in (-1, 1):
        tratto(c, H, [(s * .10, .98), (s * .13, 1.25), (s * .20, 1.52)], .014, "oro", h=.008, M=M)
        p = sup(H, s * .085, 1.0, .01)
        E(c, *p, .030, .024, .030, "oro_2", seg=7, an=5, cont=False, M=M)
        E(c, s * .345, 0, 1.52, .125, .12, .12, "lilla_3", seg=8, an=5, M=M)
    To(c, [(1.58, .19), (1.72, .155)], "avorio_4", 11, M=M)
    Mt = M @ T((0, 0, 1.98)) @ Ry(8 if posa == "porta" else -6)             # la nuca: parrucca con il codino
    Tu(c, [(0, 0, -.36), (0, 0, -.1)], .10, "pelle", 8, M=Mt)
    E(c, 0, .03, 0, .285, .28, .315, "pelle", seg=10, an=7, M=Mt, cont=False)
    E(c, 0, -.035, .055, .320, .305, .325, "parrucca", seg=12, an=7, M=Mt)
    for s in (-1, 1):
        E(c, s * .315, .02, -.02, .045, .06, .075, "pelle", seg=6, an=4, M=Mt)
        for z, r in ((-.09, .058), (.05, .062)):
            E(c, s * .325, -.03, z, r, .12, r, "parrucca_2", seg=7, an=5, M=Mt)
    Hn = ("sfera", 0, -.035, .055, .320, .305, .325)
    for x in (-.27, -.16, -.05, .05, .16, .27):                             # i capelli tirati verso il nastro
        tratto(c, Hn, [(x * .55, .33), (x, .15), (x * .75, .0), (x * .25, -.10)], .009, "parrucca_2", h=.005, M=Mt)
    Tu(c, [(0, -.33, -.10), (.0, -.42, -.30), (.05, -.42, -.56), (.03, -.38, -.80), (-.05, -.38, -.92)], [.085, .105, .090, .055, .015], "parrucca", 9, M=Mt)
    Tu(c, [(.03, -.500, -.30), (.05, -.500, -.55), (.02, -.44, -.80)], .008, "parrucca_2", 4, M=Mt, cont=False)
    fiocco(c, 0, -.42, -.13, .60, "prugna", M=Mt)
    # braccia
    S = [M @ Vector((s * .35, 0, 1.52)) for s in (-1, 1)]

    def arto(a, g, m, su=True):
        Tu(c, [tuple(a), tuple(Vector(a).lerp(Vector(g), .5)), tuple(g)], [.112, .105, .098], "lilla_3", 9)
        E(c, *g, .100, .100, .100, "lilla_3", seg=8, an=5)
        Tu(c, [tuple(g), tuple(m)], [.096, .080], "lilla_3", 9)
        d = (Vector(m) - Vector(g)).normalized()
        q = Vector(m) - d * .05
        Tu(c, [tuple(q - d * .06), tuple(q + d * .035)], [.108, .112], "oro", 9)
        p = Vector(m) + d * .10
        E(c, *p, .095, .080, .090, "avorio_4", seg=8, an=5)
        return p
    if posa == "porta":
        arto(S[1], (.72, -.04, 1.30), (.80, -.10, 1.76))
        c.unisci(vassoio(), T(VASSOIO_VALLETTO[posa]) @ Sc(.92, .92, .92))
        arto(S[0], (-.55, -.10, 1.22), (-.22, -.30, 1.04))                  # l'altra mano dietro la schiena
        E(c, -.12, -.33, 1.02, .090, .075, .080, "avorio_4", seg=8, an=5)
    else:
        arto(S[1], (.62, -.12, 1.18), (.84, -.24, 1.22))
        c.unisci(vassoio(), T(VASSOIO_VALLETTO[posa]) @ Ry(4) @ Sc(.92, .92, .92))
        arto(S[0], (-.40, -.10, 1.26), (-.10, -.32, 1.12))
        E(c, .0, -.34, 1.11, .090, .075, .080, "avorio_4", seg=8, an=5)
    return c


# ---------------------------------------------------------------------------
# La giraffa del marchese (La Stagione)
# ---------------------------------------------------------------------------
GIRAFFA_COLLO = (0, -.10, 1.62)          # dove si attacca il collo
GIRAFFA_TESTA = 3.0                      # quota della giuntura della testa, sul collo


def _macchie(c, H, punti, r, col="giraffa_2", seme=2):
    rnd = random.Random(seme)
    for x, z in punti:
        n = rnd.choice((5, 6))
        q = [(r * rnd.uniform(.80, 1.12) * math.cos(2 * math.pi * i / n + .4), r * 1.15 * rnd.uniform(.85, 1.12) * math.sin(2 * math.pi * i / n + .4)) for i in range(n)]
        decal(c, H, q, x, z, col, h=.010, anelli=(.5, 1.0))


def giraffa_corpo():
    """Petto e zampe della giraffa, di fronte, con il papillon da gala. Origine a terra."""
    c = Costruttore()
    for s, y in ((-1, .30), (1, .30), (-1, -.12), (1, -.12)):
        x = s * (.17 if y < 0 else .24)
        q = "giraffa" if y < 0 else "giraffa_2"
        Tu(c, [(x, y, 1.0), (x, y, .52), (x, y, .10)], [.12, .078, .066], q, 8)
        E(c, x, y, .53, .085, .085, .085, q, seg=8, an=6)
        To(c, [(0, .095), (.09, .080), (.10, .06)], "cacao_2", 8, M=T((x, y - .02, 0)))
    H = ("sfera", 0, .05, 1.25, .42, .46, .46)
    E(c, *H[1:], "giraffa", seg=14, an=9)
    _macchie(c, H, ((-.24, 1.38), (.23, 1.42), (.02, 1.12), (-.27, 1.08), (.26, 1.10), (.0, 1.42)), .095)
    fiocco(c, 0, -.44, 1.60, .52, "lilla", "lilla_3", code=False)
    return c


def giraffa_collo():
    """Il collo lungo 3, dritto: ci si corre sopra benissimo. Origine alla base, giuntura della testa a GIRAFFA_TESTA."""
    c = Costruttore()
    pr = [(-.10, .16), (0, .225), (.35, .205), (.9, .175), (1.6, .155), (2.4, .145), (2.92, .150), (3.02, .10)]
    To(c, pr, "giraffa", 12)
    H = ("prof", pr, 1, 1)
    _macchie(c, H, ((-.07, .28), (.09, .55), (-.07, .80), (.07, 1.06), (-.065, 1.30), (.06, 1.54), (-.055, 1.78), (.055, 2.02), (-.05, 2.26), (.05, 2.50), (-.04, 2.74)), .062, seme=5)
    for i in range(14):                                                     # criniera sul lato
        z = .30 + .195 * i
        E(c, -raggio(pr, z)[0] * .95, .05, z, .050, .07, .115, "giraffa_2", seg=6, an=5)
    return c


def giraffa_testa(faccia="impettito"):
    """Testa di tre quarti verso destra, origine nella giuntura con il collo. FACCE come gli invitati."""
    c = Costruttore()
    H = ("sfera", 0, 0, .20, .205, .23, .235)
    E(c, *H[1:], "giraffa", seg=12, an=8)
    E(c, 0, -.27, .085, .150, .20, .120, "giraffa_3", seg=11, an=7)
    for s in (-1, 1):
        P(c, [(s * .15, .27), (s * .30, .36), (s * .42, .33), (s * .33, .24), (s * .19, .20)], .05, .06, "giraffa")
        Tu(c, [(s * .085, .02, .38), (s * .10, .02, .56)], [.030, .024], "giraffa", 7)
        E(c, s * .10, .02, .58, .046, .046, .046, "cacao_2", seg=8, an=6)
        E(c, s * .055, -.455, .125, .016, .012, .022, "cacao_2", seg=6, an=4, cont=False)
        x, z, er = s * .10, .265, .056
        if faccia == "ridente":
            tratto(c, H, arco(x, z - er * .4, er * 1.05, er, 165, 15, 7), .013, h=.012)
        else:
            k = 1.25 if faccia == "colpito" else 1.0
            decal(c, H, ellisse(er * 1.18 * k, er * 1.18 * k, 12), x, z, "inchiostro", h=.009)
            decal(c, H, ellisse(er * k, er * k, 12), x, z, "bianco", h=.014)
            decal(c, H, ellisse(er * (.35 if faccia == "colpito" else .52), er * (.38 if faccia == "colpito" else .58), 8), x + .012, z - .008, "inchiostro", h=.022, anelli=(1.0,))
            if faccia == "impettito":
                decal(c, H, ellisse(er * 1.25, er * 1.2, 9, 0, 180), x, z + er * .10, "giraffa", h=.028)
            if faccia == "furioso":
                tratto(c, H, [(x - s * .06, z + .015), (x + s * .07, z + .080)], .020, "cacao_2", h=.034)
        for a in (20, 45):
            q = rad(180 - a if s < 0 else a)
            tratto(c, H, [(x + er * 1.1 * math.cos(q), z + er * 1.1 * math.sin(q)), (x + er * 1.9 * math.cos(q), z + er * 1.9 * math.sin(q))], .007, h=.018, lati=4)
    Hm = ("sfera", 0, -.27, .085, .150, .20, .120)
    if faccia == "impettito":
        tratto(c, Hm, [(-.075, .048), (0, .040), (.075, .048)], .009, "bocca", h=.008)
    elif faccia == "furioso":
        tratto(c, Hm, [(-.080, .030), (0, .058), (.080, .030)], .012, "bocca", h=.008)
    else:
        decal(c, Hm, ellisse(.045 if faccia == "colpito" else .075, .035, 9), 0, .045, "bocca", h=.010)
    c.trasforma(Rz(GIRO))
    return c


# ---------------------------------------------------------------------------
# Montaggio della marionetta
# ---------------------------------------------------------------------------
POSE = ["composto", "vuoto", "gratta_destro", "gratta_sinistro", "gratta_naso", "starnuto", "furia", "salto", "riso"]


def _punto(S, g, l):
    return (S[0] + l * math.sin(rad(g)), S[1] - l * math.cos(rad(g)))


def raggiungi(S, Q, l1, l2, piega=1):
    """Angoli di braccio e avambraccio (0 = giù, positivi verso +X) perché il polso arrivi in Q. piega: da che parte va il gomito."""
    dx, dz = Q[0] - S[0], Q[1] - S[1]
    d = max(abs(l1 - l2) + .01, min(l1 + l2 - .004, math.hypot(dx, dz)))
    base = math.degrees(math.atan2(dx, -dz))
    a = math.degrees(math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))))
    g1 = base + piega * a
    e = _punto(S, g1, l1)
    q = (S[0] + d * math.sin(rad(base)), S[1] - d * math.cos(rad(base)))
    return g1, math.degrees(math.atan2(q[0] - e[0], -(q[1] - e[1])))


def _posa(nome, posa, cosa, verso):
    """Per ogni posa: inclinazioni e braccia. Le braccia sono ("polso", (x, z), piega) oppure due angoli verso l'esterno."""
    a, k = dato(nome, "anca"), dato(nome, "kb")
    fx, fz = fianco(nome, 1)
    p = dict(busto=0, testa=0, su=0, dx=(9, 5), sx=(9, 5), gira=0, davanti=())
    if posa == "composto" and cosa:                                         # l'oggetto sta nello spazio fra due teste
        gx, gz, _ = PRESA[cosa]
        p.update(dx=("polso", (.60 + gx, a + dato(nome, "spalla")[1] - (.10 + (.10 if gz < .02 else 0)) * k), -1 if gx > -.1 else 1), davanti=("dx",))
    elif posa == "gratta_destro":
        p.update(dx=("polso", (fx + .16, fz + .10), 1), gira=74, busto=3, testa=8)
    elif posa == "gratta_sinistro":
        p.update(dx=("polso", (-fx - .06, fz + .13), 1), gira=-74, busto=-3, testa=-8, davanti=("dx",))
    elif posa == "gratta_naso":
        n = punta_naso(nome, verso)
        p.update(dx=("polso", (n[0] + .14 * k, n[1] - .17), 1), gira=-12, busto=-2, testa=6, davanti=("dx",))
    elif posa == "starnuto":                                                # piegato in avanti, braccia indietro
        p.update(busto=13 * verso, testa=17 * verso, sx=(62, 30), dx=(40, 80), gira=60)
    elif posa == "furia":                                                   # si volta e scaglia indietro, l'altro pugno in alto
        p.update(busto=-9 * verso, testa=-6 * verso, dx=(118, 168), sx=(48, -52), gira=0)
    elif posa == "salto":
        p.update(su=.26, dx=(128, 150), sx=(128, 150), gira=25)
    elif posa == "riso":                                                    # gomiti larghi
        p.update(busto=-3 * verso, testa=-13 * verso, dx=(70, -58), sx=(70, -58), gira=-20, davanti=("mani",))
    return p


def monta(nome, posa="composto", faccia="impettito", cosa=None, verso=1, guanti=False, cerata=False):
    """Mette insieme i pezzi come farà il canvas: solo rotazioni nel piano dello schermo. Restituisce [(nome, Costruttore, matrice)]."""
    p = _posa(nome, posa, cosa, verso)
    a, k = dato(nome, "anca"), dato(nome, "kb")
    SU = T((0, 0, p["su"]))
    out = [("gambe", gambe(nome), SU)]
    Mb = SU @ T((0, 0, a)) @ Ry(p["busto"])
    out.append(("busto", busto(nome), Mb))
    if cerata:
        out.append(("impermeabile", impermeabile(nome), Mb))
    Mt = Mb @ T((0, 0, dato(nome, "collo"))) @ Ry(p["testa"])
    out.append(("testa", testa(nome, faccia), Mt @ (Sc(-1, 1, 1) if verso < 0 else I4)))
    sx, sz = dato(nome, "spalla")
    for lato, s in (("sx", -1), ("dx", 1)):
        S3 = Mb @ Vector((s * sx, 0, sz))
        S = (S3.x, S3.z)
        q = p[lato]
        avanti = lato in p["davanti"]
        if q[0] == "polso":
            g1, g2 = raggiungi(S, q[1], L1 * k, L2 * k, q[2] * s)
        else:
            g1, g2 = s * q[0], s * q[1]
        y = -.50 if avanti else -.03
        y2 = -.46 if "mani" in p["davanti"] or (lato == "dx" and cosa and not avanti) else y
        if nome == "paggetto":
            y, y2 = y * .7, y2 * .7
        el = _punto(S, g1, L1 * k)
        po = _punto(el, g2, L2 * k)
        out.append(("braccio_" + lato, braccio(nome), T((S[0], y, S[1])) @ Ry(-g1)))
        out.append(("avambraccio_" + lato, avambraccio(nome, guanti), T((el[0], y2, el[1])) @ Ry(-g2)))
        ha = lato == "dx" and cosa
        km = 1.0 if k > .9 else .82
        Mm = T((po[0], y2, po[1])) @ Ry(-g2) @ Sc(s * km, km, km)
        out.append(("mano_" + lato, mano("gratta" if lato == "dx" and not cosa and posa.startswith("gratta") else "regge", "avorio_4" if guanti else pelle_mano(nome)), Mm))
        if ha:
            gx, gz, gy = PRESA[cosa]
            c3 = Mm @ Vector((0, 0, -.10))
            out.append(("oggetto", oggetto_mano(cosa), T((c3.x, y2 + .0 - gy, c3.z)) @ Ry(p["gira"]) @ T((-gx, 0, -gz))))
    return out


# ---------------------------------------------------------------------------
# Il salone: due moduli che si ripetono in orizzontale. Poco contrasto, niente contorni, niente rosso
# ---------------------------------------------------------------------------
MODULO = 2.60
Y_PARETE = 1.75
PENDENZA = .34                       # il pavimento è un piano inclinato: visto di fronte si apre come un tappeto


def suolo(y):
    """Quota del pavimento alla profondità y: gli invitati stanno a y = 0, z = 0."""
    return PENDENZA * y


def _specchiatura(c, x0, x1, z0, z1, y, r, col, rientro=.16):
    """Cornice di stucco con gli angoli rientranti."""
    p = []
    for (x, z, sx, sz) in ((x0, z0, 1, 1), (x0, z1, 1, -1), (x1, z1, -1, -1), (x1, z0, -1, 1)):
        a = [(x + sx * rientro, y, z), (x + sx * rientro * .92, y, z + sz * rientro * .55), (x + sx * rientro * .55, y, z + sz * rientro * .92), (x, y, z + sz * rientro)]
        if sx * sz < 0:
            a.reverse()
        p += a if (sx, sz) != (1, 1) else a
    # giro: basso-sinistra, alto-sinistra, alto-destra, basso-destra
    Tu(c, p + [p[0], p[1]], r, col, 5, cont=False)


def _ricciolo(c, x, z, y, k, s, col):
    """Voluta di stucco."""
    q = []
    for i in range(10):
        t = i / 9
        a = rad(200 - 380 * t)
        r = k * (.30 - .21 * t)
        q.append((x + s * (k * .30 + r * math.cos(a)), y, z + r * math.sin(a)))
    Tu(c, [(x - s * k * .55, y, z + k * .10)] + q, [k * .035] + [k * (.075 - .035 * i / 9) for i in range(10)], col, 5, cont=False)


def _conchiglia(c, x, z, y, k, col, col2):
    for i in range(7):
        a = -72 + 24 * i
        E(c, x + k * .30 * math.sin(rad(a)), y, z + k * .30 * math.cos(rad(a)), k * .075, k * .07, k * .24, col if i % 2 == 0 else col2, R=Ry(a), seg=7, an=5, cont=False)
    E(c, x, y - .02, z, k * .12, k * .09, k * .10, col, seg=8, an=6, cont=False)


def parete():
    """Un modulo di parete pistacchio con zoccolo, specchiature e stucchi. Origine al piede, faccia davanti a y = 0."""
    c = Costruttore()
    m = MODULO / 2
    c.aggiungi(*scatola(MODULO, .10, 7.0), mat("parete"), M=T((0, .05, 3.5)), contorno=False)
    # zoccolo cipria
    c.aggiungi(*scatola(MODULO, .10, .62), mat("zoccolo"), M=T((0, -.02, .31)), contorno=False)
    for z, h, d, q in ((.055, .11, .16, "zoccolo_3"), (.62, .06, .16, "stucco"), (.665, .03, .20, "stucco_2")):
        c.aggiungi(*scatola(MODULO, d, h), mat(q), M=T((0, -.02, z)), contorno=False)
    for x in (-.65, .65):
        c.aggiungi(*scatola(1.02, .03, .34), mat("zoccolo_2"), M=T((x, -.075, .36)), contorno=False)
    # lesene ai bordi: metà per modulo
    for s in (-1, 1):
        c.aggiungi(*scatola(.15, .08, 5.05), mat("parete_2"), M=T((s * (m - .075), -.03, 3.2)), contorno=False)
        c.aggiungi(*scatola(.19, .12, .10), mat("stucco"), M=T((s * (m - .095), -.05, 5.70)), contorno=False)
        c.aggiungi(*scatola(.19, .12, .08), mat("stucco"), M=T((s * (m - .095), -.05, .76)), contorno=False)
    # la specchiatura grande
    c.aggiungi(*scatola(1.72, .02, 4.36), mat("parete_2"), M=T((0, -.008, 3.20)), contorno=False)
    _specchiatura(c, -.96, .96, .93, 5.47, -.03, .036, "stucco", .22)
    _specchiatura(c, -.82, .82, 1.07, 5.33, -.025, .016, "stucco_2", .20)
    for s in (-1, 1):
        _ricciolo(c, s * .20, 5.40, -.05, .62, s, "stucco")
        _ricciolo(c, s * .18, 1.02, -.05, .44, s, "stucco")
    _conchiglia(c, 0, 5.36, -.05, .62, "stucco", "stucco_2")
    # festone di stucco, alto: dietro le teste non c'è niente che disturbi
    for s in (-1, 1):
        E(c, s * .60, -.04, 4.78, .06, .05, .06, "stucco", seg=8, an=6, cont=False)
        for i in range(3):
            Tu(c, [(s * .60, -.035, 4.76), (s * (.60 + .03 * (i - 1)), -.035, 4.50 - .05 * i)], [.030, .012], "stucco", 5, cont=False)
    for i in range(9):
        t = -1 + i / 4
        E(c, .56 * t, -.04, 4.50 + .24 * t * t, .075, .045, .060, "stucco" if i % 2 == 0 else "stucco_2", seg=8, an=5, cont=False)
    # cornicione
    for z, h, d, q in ((5.86, .10, .16, "stucco"), (5.96, .10, .26, "stucco_2"), (6.08, .14, .36, "stucco")):
        c.aggiungi(*scatola(MODULO, d, h), mat(q), M=T((0, -.05, z)), contorno=False)
    for i in range(10):
        c.aggiungi(*scatola(.13, .10, .09), mat("stucco"), M=T((-m + .13 + .26 * i, -.17, 5.94)), contorno=False)
    c.aggiungi(*scatola(MODULO, .06, .85), mat("parete_3"), M=T((0, -.02, 6.58)), contorno=False)
    return c


def pavimento(y0=-7.6):
    """Un modulo di pavimento a rombi, inclinato; origine sotto i piedi degli invitati (y = 0, z = 0)."""
    c = Costruttore()
    m = MODULO / 2
    a, b = y0, Y_PARETE

    def q(x, y, h=0.0):
        return (x, y, suolo(y) + h)
    c.aggiungi([q(-m, a), q(m, a), q(m, b), q(-m, b)], [[0, 1, 2, 3]], mat("rombo_1"), contorno=False)
    p = .95                                                                 # passo in profondità
    n = int((b - a) / p) + 1
    for j in range(n):
        for i in range(4):
            x, y = -m + .325 + .65 * i, b - .30 - p * j
            v = [q(x - .315, y, .004), q(x, max(a, y - p * .485), .004), q(x + .315, y, .004), q(x, min(b, y + p * .485), .004)]
            if y > a:
                c.aggiungi(v, [[0, 1, 2, 3]], mat("rombo_2" if (i + j) % 2 else "rombo_3"), contorno=False)
    return c


# ---------------------------------------------------------------------------
# I cinque pezzi grandi che cambiano la cerimonia
# ---------------------------------------------------------------------------
CERIMONIE = ["ritratto", "asta", "concerto", "parata", "incoronazione"]


def cornice(w=3.70, h=3.45):
    """La cornice da ritratto con il fondale di velluto, da appendere dietro la fila. Origine in basso al centro."""
    c = Costruttore()
    s = .17
    c.aggiungi(*scatola(w - .1, .05, h - .1), mat("velluto_2"), M=T((0, .02, h / 2)), contorno=False)
    # velluto a pieghe larghe
    n = 14
    for i in range(n):
        x = -(w - .3) / 2 + (w - .3) * (i + .5) / n
        E(c, x, .01, h * .5, (w - .3) / n * .42, .045, h * .47, "velluto", seg=6, an=6, cont=False)
    for z, d in ((0, .24), (h, .24)):
        c.aggiungi(*blocco(w + s, d, s, .05), mat("avorio_2"), M=T((0, -.06, z)))
    for x in (-w / 2, w / 2):
        c.aggiungi(*blocco(s, .23, h + s * .5, .05), mat("avorio_2"), M=T((x, -.06, h / 2)))
    i_ = s * .72
    Tu(c, [(-w / 2 + i_, -.13, i_), (-w / 2 + i_, -.13, h - i_), (w / 2 - i_, -.13, h - i_), (w / 2 - i_, -.13, i_), (-w / 2 + i_, -.13, i_), (-w / 2 + i_, -.13, i_ + .1)], .028, "oro_2", 5, cont=False)
    Tu(c, [(-w / 2, -.20, 0), (-w / 2, -.20, h), (w / 2, -.20, h), (w / 2, -.20, 0), (-w / 2, -.20, 0), (-w / 2, -.20, .1)], .026, "oro_2", 5, cont=False)
    for sx in (-1, 1):
        for z, v in ((0, -1), (h, 1)):                                      # gli angoli rocaille
            x = sx * w / 2
            E(c, x, -.16, z, .20, .10, .20, "oro_2", seg=10, an=6)
            for a in (0, 45, 90):
                E(c, x - sx * .22 * math.cos(rad(a)) * .9, -.17, z - v * .22 * math.sin(rad(a)) * .9, .13, .07, .055, "avorio", R=Ry(sx * v * a), seg=8, an=5, cont=False)
            E(c, x, -.25, z, .07, .05, .07, "avorio_4", seg=8, an=6, cont=False)
    # il cimiero
    for sx in (-1, 1):
        Tu(c, curva([(sx * .75, -.12, h + .04), (sx * .55, -.13, h + .32), (sx * .30, -.13, h + .10), (sx * .16, -.13, h + .22)], 8), [.03, .045, .055, .06, .06, .055, .05, .045, .04], "oro_2", 6)
    for i in range(7):
        a = -66 + 22 * i
        E(c, .21 * math.sin(rad(a)), -.14, h + .16 + .21 * math.cos(rad(a)), .055, .06, .17, "oro_2" if i % 2 == 0 else "avorio", R=Ry(a), seg=8, an=5)
    E(c, 0, -.19, h + .14, .10, .07, .09, "avorio_4", seg=9, an=6)
    return c.appoggia()


def macchina_foto():
    """La macchina a soffietto sul treppiede, con il panno. Guarda verso +X: si gira con Rz. Origine a terra."""
    c = Costruttore()
    for a in (90, 215, 325):
        p = Vector((.40 * math.cos(rad(a)), .40 * math.sin(rad(a)), .03))
        Tu(c, [tuple(p), (p.x * .12, p.y * .12, 1.22)], [.034, .045], "caramello", 6)
        E(c, p.x, p.y, .035, .045, .045, .035, "oro", seg=7, an=5)
    To(c, [(.60, .10), (.64, .12), (.68, .10)], "oro", 8)
    c.aggiungi(*blocco(.34, .30, .08, .02), mat("oro"), M=T((0, 0, 1.24)))
    c.aggiungi(*blocco(1.05, .26, .06, .02), mat("caramello"), M=T((.10, 0, 1.31)))
    c.aggiungi(*blocco(.30, .56, .58, .03), mat("caramello"), M=T((-.24, 0, 1.63)))
    n = 6                                                                   # soffietto
    v, f = [], []
    for i in range(2 * n + 1):
        t = i / (2 * n)
        q = (.24 - .07 * t) * (1.0 if i % 2 == 0 else .86)
        for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            v.append((-.08 + .48 * t, y * q, 1.63 + z * q))
    for i in range(2 * n):
        for k in range(4):
            f.append([i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k])
    f += [[3, 2, 1, 0], [8 * n + k for k in range(4)]]
    c.aggiungi(v, f, mat("prugna_3"))
    c.aggiungi(*blocco(.07, .46, .46, .02), mat("caramello"), M=T((.44, 0, 1.63)))
    M = T((.47, 0, 1.63)) @ Ry(90)
    To(c, [(0, .15), (.16, .15), (.18, .175), (.24, .175)], "oro", 13, M=M)
    To(c, [(.236, .13), (.25, .10)], "acqua_4", 12, M=M, cont=False)
    # il panno del fotografo, buttato sopra
    pan = [(-.54, .06), (-.58, .55), (-.50, .92), (-.38, 1.0), (-.12, .985), (-.10, .90), (-.16, .60), (-.20, .12), (-.30, .20), (-.42, .10)]
    for y, sp in ((-.325, .035), (.36, .035)):
        P(c, [(x, z + .97) for x, z in pan], y, sp, "polvere")
    c.aggiungi(*blocco(.42, .66, .05, .02), mat("polvere"), M=T((-.31, 0, 1.955)))
    c.aggiungi(*blocco(.05, .66, .84, .02), mat("polvere"), M=T((-.545, 0, 1.52)) @ Ry(3))
    for x in (-.46, -.30):
        Tu(c, [(x, -.37, 1.12), (x + .03, -.37, 1.80)], .014, "polvere_2", 4, cont=False)
    # la peretta per scattare
    Tu(c, curva([(.42, -.24, 1.46), (.30, -.46, 1.0), (.62, -.40, .92), (.58, -.36, 1.16)], 7), .012, "prugna", 5, cont=False)
    E(c, .58, -.36, 1.20, .052, .05, .068, "prugna_2", seg=8, an=6)
    return c


def banco_asta():
    """Il banco del banditore, con il martelletto e il cartellino del lotto. Origine a terra."""
    c = Costruttore()
    c.aggiungi(*blocco(1.34, .72, .12, .03), mat("cacao_2"), M=T((0, 0, .06)))
    c.aggiungi(*blocco(1.14, .58, 1.14, .04), mat("caramello"), M=T((0, 0, .68)))
    c.aggiungi(*blocco(1.40, .76, .10, .03), mat("cacao_2"), M=T((0, 0, 1.29)))
    c.aggiungi(*blocco(.86, .04, .82, .02), mat("avorio_2"), M=T((0, -.295, .68)), contorno=False)
    H = ("piano", -.32)
    q = []
    for x, z, sx, sz in ((-.36, .34, 1, 1), (-.36, 1.02, 1, -1), (.36, 1.02, -1, -1), (.36, .34, -1, 1)):
        q += [(x, -.325, z)]
    Tu(c, q + [q[0], q[1]], .020, "oro", 5, cont=False)
    M = T((0, -.33, .68)) @ Ry(-38) @ Sc(.80, .80, .80)                      # stemma: un martelletto
    c.aggiungi(*blocco(.34, .06, .17, .03), mat("prugna_3"), M=M @ T((0, 0, .17)), contorno=False)
    c.aggiungi(*blocco(.06, .05, .42, .02), mat("prugna_3"), M=M @ T((0, 0, -.12)), contorno=False)
    for s in (-1, 1):                                                       # drappo ai lati
        Tu(c, [(s * .60, -.30, 1.20), (s * .62, -.32, .80), (s * .60, -.30, .20)], [.075, .055, .085], "lilla", 7)
        E(c, s * .61, -.33, .84, .075, .06, .045, "oro", seg=8, an=5)
    To(c, [(0, .19), (.04, .20), (.07, .17)], "cacao", 12, M=T((.30, -.05, 1.34)))
    M = T((.30, -.05, 1.50)) @ Rz(24) @ Ry(12)
    c.aggiungi(*tornio([(-.17, .085), (-.12, .10), (-.10, .085), (.10, .085), (.12, .10), (.17, .085)], 11), mat("caramello"), M=M @ Ry(90))
    c.aggiungi(*tornio([(-.05, .092), (.05, .092)], 11), mat("oro"), M=M @ Ry(90), contorno=False)
    Tu(c, [(0, -.05, 0), (-.05, -.44, -.02)], [.028, .036], "caramello", 7, M=M)
    c.aggiungi(*blocco(.36, .03, .46, .02), mat("avorio_4"), M=T((-.34, -.02, 1.56)) @ Rx(-10))       # il cartellino del lotto
    Tu(c, [(-.42, -.06, 1.66), (-.42, -.085, 1.47)], .020, "prugna", 5, cont=False)
    Tu(c, [(-.34, -.05, 1.68), (-.25, -.05, 1.67), (-.25, -.065, 1.59), (-.33, -.075, 1.56), (-.34, -.088, 1.47), (-.25, -.088, 1.47)], .018, "prugna", 5, cont=False)
    return c


def leggio():
    """Leggio con lo spartito, origine a terra."""
    c = Costruttore()
    for a in (90, 210, 330):
        Tu(c, [(.26 * math.cos(rad(a)), .26 * math.sin(rad(a)), .02), (0, 0, .24)], .024, "oro", 5)
    Tu(c, [(0, 0, .20), (0, 0, 1.20)], .028, "oro", 7)
    E(c, 0, 0, .72, .050, .050, .045, "oro_2", seg=8, an=6)
    M = T((0, -.03, 1.36)) @ Rx(-18)
    P(c, [(-.36, -.22), (.36, -.22), (.40, .22), (.16, .27), (0, .33), (-.16, .27), (-.40, .22)], .03, .035, "oro_2", M=M)
    P(c, [(-.32, -.18), (0, -.20), (0, .20), (-.32, .22)], -.012, .02, "avorio_4", M=M, cont=False)
    P(c, [(.32, -.18), (0, -.20), (0, .20), (.32, .22)], -.010, .02, "avorio_4", M=M, cont=False)
    for s in (-1, 1):
        for z in (-.11, -.01, .09):
            Tu(c, [(s * .05, -.036, z), (s * .28, -.036, z + .012)], .006, "prugna_3", 4, M=M, cont=False)
        for x, z in ((.10, -.07), (.17, .02), (.24, .12)):
            E(c, s * x, -.036, z, .022, .010, .018, "prugna", seg=6, an=4, M=M, cont=False)
    c.aggiungi(*blocco(.76, .10, .04, .01), mat("oro"), M=M @ T((0, -.03, -.22)))
    return c


def pedana(leggii=True, w=3.60):
    """Pedana da concerto con due gradini, festoni e i leggii. Origine a terra, ci si cammina a z = 0,34."""
    c = Costruttore()
    c.aggiungi(*blocco(w, 1.20, .17, .03), mat("cipria"), M=T((0, -.05, .085)))
    c.aggiungi(*blocco(w - .34, .96, .17, .03), mat("cipria_2"), M=T((0, .05, .255)))
    for z, ww, y in ((.175, w, -.65), (.345, w - .34, -.43)):
        c.aggiungi(*blocco(ww + .03, .05, .035, .01), mat("oro_2"), M=T((0, y, z - .015)), contorno=False)
    n = 6
    for i in range(n):
        x0, x1 = -w / 2 + .10 + (w - .20) * i / n, -w / 2 + .10 + (w - .20) * (i + 1) / n
        Tu(c, [(x0 + (x1 - x0) * t / 6, -.675, .135 - .30 * t / 6 * (1 - t / 6)) for t in range(7)], .022, "avorio_4", 5, cont=False)
        E(c, x0, -.68, .135, .035, .03, .035, "oro", seg=7, an=5, cont=False)
    E(c, w / 2 - .10, -.68, .135, .035, .03, .035, "oro", seg=7, an=5, cont=False)
    if leggii:
        for s in (-1, 1):
            c.unisci(leggio(), T((s * (w / 2 - .62), 0, .34)) @ Rz(s * 14))
    return c


def arco_bandierine(w=3.40, h=4.30):
    """Arco da parata: due pali a strisce e tre fili di bandierine. Origine a terra."""
    c = Costruttore()
    for s in (-1, 1):
        x = s * w / 2
        To(c, [(0, .22), (.08, .22), (.12, .14), (.20, .10)], "avorio_2", 10, M=T((x, 0, 0)))
        zz = [.16 + (h - .50) * i / 9 for i in range(10)]
        for i in range(9):
            To(c, [(zz[i], .066), (zz[i + 1], .066)], "avorio_4" if i % 2 == 0 else "lilla", 9, M=T((x, 0, 0)))
        E(c, x, 0, h - .26, .115, .115, .115, "oro", seg=10, an=7)
        fiocco(c, x, -.08, h - .52, .55, "menta", "menta_3")
        P(c, [(x, h - .16), (x + .46, h - .02), (x + .34, h + .07), (x + .46, h + .19), (x, h + .17)], .02, .03, "celeste")
        Tu(c, [(x, 0, h - .2), (x, 0, h + .24)], .020, "oro", 6)
    q = ["celeste", "avorio_4", "menta", "cipria", "lilla", "oro_2"]
    for f, (z0, cala, y) in enumerate(((h - .42, .50, 0), (h - .30, -.42, .03))):
        n = 11
        pt = [(-w / 2 + w * i / n, y, z0 - cala * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        Tu(c, pt, .014, "oro_3", 5, cont=False)
        for i in range(n):
            a, b = Vector(pt[i]), Vector(pt[i + 1])
            m = (a + b) / 2
            a2, b2 = a.lerp(b, .10), a.lerp(b, .90)
            P(c, [(a2.x, a2.z), (b2.x, b2.z), (m.x, m.z - .30)], y - .005, .022, q[(i * 5 + f * 2) % 6])
    return c


def trono():
    """Il trono con il baldacchino. Origine a terra; il cuscino è a z = 0,98."""
    c = Costruttore()
    c.aggiungi(*blocco(2.10, 1.20, .14, .03), mat("cipria_2"), M=T((0, .05, .07)))
    c.aggiungi(*blocco(1.70, 1.00, .14, .03), mat("cipria"), M=T((0, .12, .21)))
    # tendaggio dietro
    for i in range(9):
        x = -.76 + .19 * i
        E(c, x, .50, 1.80, .115, .07, 1.62, "lilla_2" if i % 2 else "lilla", seg=6, an=6, cont=False)
    # sedia
    for s in (-1, 1):
        Tu(c, [(s * .44, -.28, .28), (s * .42, -.28, .80)], [.050, .060], "oro", 6)
        E(c, s * .44, -.30, .32, .075, .08, .06, "oro", seg=7, an=4)
        Tu(c, [(s * .46, .22, 1.34), (s * .50, -.10, 1.36), (s * .50, -.32, 1.30)], [.050, .055, .065], "oro", 6)
        E(c, s * .50, -.36, 1.30, .080, .075, .080, "oro_2", seg=8, an=5)
        Tu(c, [(s * .49, -.27, .92), (s * .50, -.28, 1.30)], .042, "oro", 6)
    c.aggiungi(*blocco(1.00, .66, .16, .04), mat("oro"), M=T((0, .0, .84)))
    E(c, 0, -.04, .96, .44, .34, .11, "lilla_3", seg=12, an=5)
    q = [(-.44, .86), (-.50, 1.40), (-.46, 1.90), (-.30, 2.14), (-.12, 2.18), (0, 2.34), (.12, 2.18), (.30, 2.14), (.46, 1.90), (.50, 1.40), (.44, .86)]
    P(c, q, .34, .14, "oro")
    P(c, [(x * .76, 1.02 + (z - .86) * .76) for x, z in q], .19, .06, "lilla_3")
    for x, z in ((-.16, 1.30), (.16, 1.30), (0, 1.52), (-.16, 1.74), (.16, 1.74)):
        E(c, x, .12, z, .032, .025, .032, "oro_2", seg=6, an=4, cont=False)
    E(c, 0, .15, 2.24, .075, .05, .085, "avorio_4", seg=9, an=6)
    # baldacchino
    To(c, [(3.42, .98), (3.52, 1.02), (3.62, .98)], "oro", 16, M=T((0, .20, 0)) @ Sc(1, .62, 1))
    To(c, [(3.60, .94), (3.78, .72), (3.95, .34), (4.12, .16), (4.20, .10)], "lilla", 14, M=T((0, .20, 0)) @ Sc(1, .62, 1))
    E(c, 0, .20, 4.27, .12, .12, .12, "oro_2", seg=10, an=7)
    for i in range(7):                                                      # mantovana
        a = rad(180 + 30 * i)
        x, y = .96 * math.cos(a), .20 + .60 * math.sin(a)
        E(c, x, y, 3.34, .20, .10, .19, "lilla_3" if i % 2 else "lilla", seg=8, an=5)
        E(c, x, y - .02, 3.12, .035, .035, .05, "oro_2", seg=6, an=4, cont=False)
    for s in (-1, 1):                                                       # le tende raccolte
        Tu(c, curva([(s * .90, .06, 3.34), (s * .98, .04, 2.60), (s * .60, .06, 2.30), (s * .98, .10, 1.75)], 6), [.16, .15, .13, .11, .09, .08, .075], "lilla", 6)
        Tu(c, [(s * .96, .10, 1.80), (s * .98, .10, 1.10), (s * .96, .10, .34)], [.075, .13, .17], "lilla", 6)
        E(c, s * .97, .05, 1.78, .105, .11, .055, "oro", seg=9, an=6)
    return c


FOTO_GIORNALE = (0, 1.30, 1.72, 1.06)    # x del centro, z del centro, larghezza, altezza: qui va la foto della fila


def giornale():
    """La prima pagina, larga 2,2 e alta 3. Origine in basso al centro. Testata e titolo li scrive il canvas negli spazi vuoti."""
    c = Costruttore()
    P(c, [(-1.12, .02), (1.08, -.02), (1.12, 2.98), (-1.08, 3.02)], .06, .05, "avorio_3")
    P(c, [(-1.10, 0), (1.10, 0), (1.10, 3.0), (-1.10, 3.0)], 0, .05, "carta")
    y = -.056
    for z, sp in ((2.88, .012), (2.46, .012), (2.43, .006)):
        c.aggiungi(*scatola(1.96, .012, sp * 2), mat("prugna"), M=T((0, y, z)), contorno=False)
    for s in (-1, 1):                                                       # fregi della testata
        E(c, s * .88, y, 2.67, .075, .012, .075, "oro_3", seg=10, an=5, cont=False)
        stella_piatta(c, s * .88, y - .010, 2.67, .055, "carta", .010, cont=False)
    x, z, w, h = FOTO_GIORNALE
    c.aggiungi(*blocco(w + .14, .05, h + .14, .015), mat("prugna_2"), M=T((x, y, z)), contorno=False)
    c.aggiungi(*scatola(w, .05, h), mat("avorio_2"), M=T((x, y - .012, z)), contorno=False)
    for sx in (-1, 1):                                                      # angolini della foto
        for sz in (-1, 1):
            X, Z = x + sx * (w / 2 + .02), z + sz * (h / 2 + .02)
            P(c, [(X, Z), (X - sx * .20, Z), (X, Z - sz * .20)], y - .036, .012, "oro_2", cont=False)
    rnd = random.Random(12)
    for col in range(3):                                                    # tre colonne di righe grigie
        for i in range(8):
            lw = .56 if i not in (7,) else .30 + .08 * col
            c.aggiungi(*scatola(lw, .010, .028), mat("argento"), M=T((-.68 + .68 * col - (.56 - lw) / 2, y, .60 - .066 * i)), contorno=False)
        if col:
            c.aggiungi(*scatola(.008, .010, .50), mat("prugna_3"), M=T((-.68 + .68 * col - .34, y, .37)), contorno=False)
    c.aggiungi(*scatola(1.96, .012, .012), mat("prugna"), M=T((0, y, .08)), contorno=False)
    return c


# ---------------------------------------------------------------------------
# Segnali che nel gioco disegna il canvas (servono solo a render_scena)
# ---------------------------------------------------------------------------
def tratteggio(pti, r, col, pieno=.11, vuoto=.08, y=0.0):
    """Linea tratteggiata lungo una polilinea (x, z)."""
    c = Costruttore()
    m = luminoso(col, .55)
    s, q, acc = [], [Vector((x, y, z)) for x, z in pti], 0
    lung = [0]
    for a, b in zip(q[:-1], q[1:]):
        lung.append(lung[-1] + (b - a).length)

    def a_(d):
        d = max(0, min(lung[-1], d))
        for i in range(len(q) - 1):
            if d <= lung[i + 1]:
                return q[i].lerp(q[i + 1], (d - lung[i]) / max(1e-6, lung[i + 1] - lung[i]))
        return q[-1]
    d = 0
    while d < lung[-1] - .02:
        e = min(lung[-1], d + pieno)
        s = [tuple(a_(d)), tuple(a_((d + e) / 2)), tuple(a_(e))]
        c.aggiungi(*tubo(s, r, 6), m)
        d = e + vuoto
    return c


def cerchietto(r, quanto, spess=.022):
    """Il cerchietto che si riempie: anello chiaro sotto, arco rosso sopra."""
    c = Costruttore()
    c.aggiungi(*toro(r, spess, 28, 6), luminoso("avorio_4", .45))
    n = max(3, int(26 * quanto))
    q = [(r * math.sin(2 * math.pi * quanto * i / n), -.035, r * math.cos(2 * math.pi * quanto * i / n)) for i in range(n + 1)]
    c.aggiungi(*tubo(q, spess * 1.05, 7), luminoso("prurito", .45), contorno=False)
    return c


def fossetta(r=.062):
    c = Costruttore()
    D(c, 0, 0, 0, r, .02, "prugna_2", seg=14, cont=False)
    D(c, 0, -.018, 0, r * .66, .012, "avorio_4", seg=12, cont=False)
    D(c, 0, -.028, 0, r * .34, .012, "prugna_2", seg=9, cont=False)
    return c


def stelline(rx=.52, rz=.13):
    """Le stelline attorno alla testa di chi è scosso."""
    c = Costruttore()
    for i in range(6):
        a = rad(60 * i + 12)
        k = 1 - .28 * math.sin(a)
        stella_piatta(c, rx * math.cos(a), rz * math.sin(a) * 0 - .30 * (1 if math.sin(a) < 0 else -.9), rz * math.sin(a), .085 * k, "oro_2", .04, gira=15 * i)
    return c


def getto(a, b, colmo, n=9, seme=1):
    """Lo schizzo d'acqua dalla brocca al vicino: nastro e gocce lungo un arco che passa sotto il punto colmo (x, z)."""
    c = Costruttore()
    A, B_ = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
    p = curva([tuple(A), (colmo[0], 0, colmo[1]), tuple(B_)], n)
    r = [.045 + .075 * (i / n) for i in range(n + 1)]
    c.aggiungi(*tubo(p, r, 7), mat("acqua"))
    c.aggiungi(*tubo([(x, -.075 - .05 * i / n, z + .02 + .02 * i / n) for i, (x, _, z) in enumerate(p)][1:-1], [q * .35 for q in r][1:-1], 5), mat("acqua_4"), contorno=False)
    P(c, [(x + b[0] + .02, z + b[1]) for x, z in _chiazza(16, .165, 5, .38)], -.02, .10, "acqua")
    P(c, [(x * .5 + b[0], z * .5 + b[1]) for x, z in _chiazza(12, .165, 8, .20)], -.12, .03, "acqua_4", cont=False)
    rnd = random.Random(seme)
    for i in range(8):
        a_ = rad(-70 + 40 * i)
        q = rnd.uniform(.26, .36)
        _goccia(c, b[0] + q * math.cos(a_), b[1] + q * math.sin(a_), rnd.uniform(.028, .046), "acqua", -.05, 90 - math.degrees(a_), "acqua_4")
    return c


# ---------------------------------------------------------------------------
# Scena, luci, camera
# ---------------------------------------------------------------------------
def nuova_scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    _BLOCCHI[0] = 0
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
# Render 1: tutti i modelli, di fronte, come saranno gli sprite
# ---------------------------------------------------------------------------
IN_MANO = dict(zip(INVITATI, ["brocca", "calice", "budino", "vaso", "ventaglio", "torta", "piumino", "tromba", "petardo", "calamaio"]))


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#F2EFF6", .66)
    lato = 15.6                                                             # unità in larghezza e in altezza
    f = Costruttore()
    f.aggiungi(*scatola(60, .1, 60), materiale("sfondo", "#D9DDE6"), contorno=False)
    oggetto(f.mesh("sfondo"), T((0, 1.9, 0)))

    def metti(c, x, z, k=1.0, M=I4, y=0.0):
        oggetto(pronto(c, SPESS / max(k, .55) * .95).mesh("m"), T((x, y, z)) @ Sc(k, k, k) @ M)

    def figura(x, z, k, *a, **kw):
        for _, c, M in monta(*a, **kw):
            metti(c, x, z, k, M)
    x0 = -lato / 2
    # 1. i dieci invitati e la giraffa
    z = 11.35
    for i, n in enumerate(INVITATI):
        figura(x0 + .72 + 1.335 * i, z, .98, n, "composto", "impettito", IN_MANO[n])
    k = .70
    metti(giraffa_corpo(), x0 + 14.72, z, k)
    metti(giraffa_collo(), x0 + 14.72, z, k, T(GIRAFFA_COLLO))
    metti(giraffa_testa("impettito"), x0 + 14.72, z, k, T(GIRAFFA_COLLO) @ T((0, 0, GIRAFFA_TESTA)))
    # 2. le pose della marionetta, la cerata, il valletto, il corpo base a pezzi
    z, k = 8.05, .80
    pose = [("generale", "gratta_destro", "impettito", "brocca"), ("guardia", "gratta_naso", "impettito", "tromba"), ("direttrice", "gratta_sinistro", "impettito", "piumino"),
            ("contessa", "starnuto", "colpito", None), ("vescovo", "furia", "furioso", None), ("soprano", "salto", "colpito", None), ("marchese", "riso", "ridente", None)]
    for x, p in zip((.80, 2.20, 3.62, 4.92, 7.08, 8.80, 10.18), pose):
        figura(x0 + x, z, k, *p)
    figura(x0 + 11.40, z, k, "zia", "vuoto", "furioso", None, cerata=True)
    metti(valletto("porta"), x0 + 12.55, z, .84)
    metti(valletto("porge"), x0 + 14.35, z, .84)
    # 3. le altre tre facce di ogni testa
    k = .86
    for i, n in enumerate(INVITATI):
        for j, e in enumerate(FACCE[1:]):
            q = i * 3 + j
            metti(testa(n, e), x0 + .58 + 1.032 * (q % 15), 6.50 - 1.42 * (q // 15), k)
    # 4. il prurito (tre facce per quattro misure), le mani, il guanto lungo, gli schizzi, il corpo base a pezzi
    z = 4.12
    for j, e in enumerate(FACCE_PRURITO):
        for i, m in enumerate(MISURE):
            metti(prurito(e, m), x0 + .50 + 2.42 * j + (0, .72, 1.32, 1.84)[i], z + .02, 1.75)
    metti(mano("regge"), x0 + 7.75, z + .28, 1.9)
    metti(mano("gratta"), x0 + 8.40, z + .28, 1.9)
    metti(avambraccio("sposa", True), x0 + 9.0, z + .33, 1.5)
    for i, f_ in enumerate(FAMIGLIE):
        metti(schizzo(f_), x0 + 9.95 + 1.08 * i, z, 1.25)
    k = .27
    # 5. gli oggetti
    z = 2.62
    for i, o in enumerate(OGGETTI):
        metti(oggetto_mano(o), x0 + .60 + 1.03 * i, z, .98)
    metti(corona(), x0 + 10.95, z, 1.0)
    metti(paletta(), x0 + 11.75, z, .95)
    metti(vassoio(), x0 + 12.72, z, .95, Rx(28))
    xb, kb = x0 + 14.62, .62                                                # corpo base smontato
    metti(gambe("base"), xb, z - .10, kb)
    metti(busto("base"), xb, z - .10 + 1.24 * kb, kb)
    metti(testa("base", None), xb, z - .10 + 2.24 * kb, kb)
    for s in (-1, 1):
        metti(braccio("base"), xb + s * .52 * kb, z - .10 + 2.06 * kb, kb)
        metti(avambraccio("base"), xb + s * .58 * kb, z - .10 + 1.42 * kb, kb)
        metti(mano("gratta"), xb + s * .60 * kb, z - .10 + .88 * kb, kb, Sc(s, 1, 1))
    # 6. il salone e i pezzi delle cerimonie
    z = .30
    k = .235
    for i in range(3):
        xm = x0 + .52 + MODULO * k * i
        metti(parete(), xm, z + .42 + suolo(Y_PARETE) * k, k, y=1.3)
        metti(pavimento(-4.0), xm, z + .42, k, y=.9)
    k = .47
    metti(cornice(), x0 + 3.28, z, k)
    metti(macchina_foto(), x0 + 4.92, z, .64)
    metti(banco_asta(), x0 + 6.05, z, .70)
    metti(pedana(), x0 + 7.75, z, .49)
    metti(arco_bandierine(), x0 + 9.90, z, .47)
    metti(trono(), x0 + 12.0, z, .46)
    metti(giornale(), x0 + 13.55, z, .62)
    figura(x0 + 14.88, z, .56, "paggetto", "vuoto", "ridente", None, guanti=True)
    luce("sole", 1.65, "#FFF7EC", direzione=(0.42, 1.0, -0.75), ang=22)
    luce("riempimento", 0.50, "#E6E4F4", direzione=(-0.7, 0.8, -0.1), ang=30)
    camera(sc, (0, -40, lato / 2), (0, 0, lato / 2), orto=lato)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: un momento di gioco
# ---------------------------------------------------------------------------
def render_scena():
    """Il ritratto di famiglia. Il generale si è grattato il fianco destro con la brocca in mano: l'acqua ha preso la contessa, che
    starnutisce in avanti e fa partire la torta verso il vescovo. Il prurito intanto è già sul naso del vescovo: il cerchietto è quasi
    pieno, e il tratteggio dice che strada farà la mano con la tromba."""
    sc = svuota_scena()
    mondo(sc, "#F3EFF4", .62)

    def metti(c, M=I4, spess=SPESS):
        return oggetto(pronto(c, spess).mesh("m"), M)

    def figura(x, *a, **kw):
        for _, c, M in monta(*a, **kw):
            metti(c, T((x, 0, 0)) @ M)
    for i in (-1, 0, 1):
        metti(parete(), T((MODULO * i, Y_PARETE, suolo(Y_PARETE))))
        metti(pavimento(), T((MODULO * i, 0, 0)))
    metti(cornice(3.80, 3.45), T((.06, Y_PARETE - .22, .82)))
    xg, xc, xv = -PASSO, 0.0, PASSO
    figura(xg, "generale", "gratta_destro", "impettito", "brocca")
    figura(xc, "contessa", "starnuto", "colpito", None)
    figura(xv, "vescovo", "composto", "impettito", "tromba")
    # l'acqua addosso alla contessa e la torta in volo
    metti(getto((-.36, 1.04), (-.06, 1.80), (-.46, 2.16)), T((0, -.62, 0)))
    metti(oggetto_mano("torta"), T((.80, -.95, 1.50)) @ Ry(34) @ Sc(1.0, 1.0, 1.0))
    # i punti solleticosi
    for n, x in (("generale", xg), ("contessa", xc), ("vescovo", xv)):
        for s in (-1, 1):
            if (n, s) in (("generale", 1), ("contessa", -1)):
                continue
            a = dato(n, "anca")
            q = T((x, 0, a)) @ Ry(13 if n == "contessa" else 3 if n == "generale" else 0) @ T((-x, 0, -a)) @ Vector((x + fianco(n, s)[0], 0, fianco(n, s)[1]))
            metti(fossetta(.066), T((q.x, -.75, q.z)), 0)
    # il prurito che aspetta sul naso, e la strada della mano
    nx, nz = punta_naso("vescovo")
    metti(prurito("aspetta", 1), T((xv + nx, -1.4, nz)) @ Sc(1.08, 1.08, 1.08), SPESS * 1.1)
    metti(cerchietto(.265, .82), T((xv + nx, -1.2, nz)))
    strada = [(p[0], p[2]) for p in curva([(xv + .60, 0, 1.98), (xv + .56, 0, 2.18), (xv + nx + .20, 0, nz - .04)], 8)]
    metti(tratteggio(strada, .030, "avorio_4", .075, .055), T((0, -1.6, 0)), SPESS * 1.3)
    metti(stelline(.50, .13), T((.42, -.70, 3.10)) @ Ry(14))
    # in primo piano la macchina del fotografo e il valletto di spalle, con gli oggetti di ricambio
    y = -5.6
    metti(macchina_foto(), T((-1.42, y, suolo(y))) @ Rz(38) @ Sc(1.0, 1.0, 1.0))
    y, kv = -5.9, .98
    V = T((1.52, y, suolo(y))) @ Sc(-kv, kv, kv)
    metti(valletto("porta"), V)
    vx, vy, vz = VASSOIO_VALLETTO["porta"]
    for o, dx in (("vaso", -.17), ("budino", .24)):
        metti(oggetto_mano(o, False), T((1.52 - kv * (vx + dx), y + vy, suolo(y) + kv * (vz + .06))) @ Sc(.80, .80, .80))
    luce("sole", 1.75, "#FFF4E4", direzione=(0.42, 1.0, -0.80), ang=6)
    luce("riempimento", 0.45, "#E8E4F6", direzione=(-0.7, 0.8, -0.1), ang=30)
    larga = 4.40
    h = larga * 16 / 9
    camera(sc, (.06, -40, -2.28 + h / 2), (.06, 0, -2.28 + h / 2), orto=h)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def _braccia(nome, guanto=False):
    """Braccio e avambraccio uno accanto all'altro, ognuno con la sua giuntura in alto."""
    k = dato(nome, "kb")
    return {"braccio": (braccio(nome), (-.25, 0, L1 * k + .14)), "avambraccio": (avambraccio(nome, guanto), (.25, 0, L2 * k + .06))}


def cataloghi():
    """Nome del file -> funzione che dà {nome oggetto: Costruttore}, oppure (Costruttore, posizione) per i gruppi in fila."""
    out = {"prurito-%s-%d" % (e, m): lambda e=e, m=m: {"prurito": prurito(e, m)} for e in FACCE_PRURITO for m in MISURE}
    for n in ["base"] + INVITATI:
        t = "corpo-base" if n == "base" else n
        out[t + "-gambe"] = lambda n=n: {"gambe": gambe(n)}
        out[t + "-busto"] = lambda n=n: {"busto": busto(n)}
        out[t + "-braccia"] = lambda n=n: _braccia(n)
        for e in FACCE if n != "base" else [None]:
            out[t + "-testa" + ("-" + e if e else "")] = lambda n=n, e=e: {"testa": testa(n, e)}
    out.update({"mano-" + p: lambda p=p: {"mano": mano(p)} for p in ("regge", "gratta")})
    out["guanto-lungo"] = lambda: {"avambraccio": avambraccio("base", True)}
    out["impermeabile"] = lambda: {"impermeabile": impermeabile()}
    out.update({"oggetto-" + o: lambda o=o: {o: oggetto_mano(o)} for o in OGGETTI})
    out.update({"schizzo-" + f: lambda f=f: {"schizzo": schizzo(f)} for f in FAMIGLIE})
    out.update({"corona": lambda: {"corona": corona()}, "paletta-asta": lambda: {"paletta": paletta()}, "vassoio": lambda: {"vassoio": vassoio()}})
    out.update({"valletto-" + p: lambda p=p: {"valletto": valletto(p)} for p in POSE_VALLETTO})
    out.update({"giraffa-corpo": lambda: {"corpo": giraffa_corpo()}, "giraffa-collo": lambda: {"collo": giraffa_collo()}})
    out.update({"giraffa-testa-" + e: lambda e=e: {"testa": giraffa_testa(e)} for e in FACCE})
    out.update({"sala-parete": lambda: {"parete": parete()}, "sala-pavimento": lambda: {"pavimento": pavimento()}})
    out.update({"ritratto-cornice": lambda: {"cornice": cornice()}, "ritratto-macchina-foto": lambda: {"macchina": macchina_foto()}, "asta-banco": lambda: {"banco": banco_asta()},
                "concerto-pedana": lambda: {"pedana": pedana(False)}, "concerto-leggio": lambda: {"leggio": leggio()}, "parata-arco": lambda: {"arco": arco_bandierine()},
                "incoronazione-trono": lambda: {"trono": trono()}, "giornale": lambda: {"giornale": giornale()}})
    return out


# pezzi con l'origine in una giuntura (o al centro): non si appoggiano a terra
GIUNTURA = ("-busto", "-testa", "mano-", "guanto-", "impermeabile", "prurito-", "schizzo-", "giraffa-collo", "sala-pavimento")


def esporta_tutto():
    rep = {}
    for nome, f in cataloghi().items():
        pulisci_oggetti()
        _BLOCCHI[0] = 0                       # ogni .glb esce uguale, da solo o insieme agli altri
        for n, q in f().items():
            c, p = q if isinstance(q, tuple) else (q, (0, 0, 0))
            oggetto(pronto(c).mesh(n, per_glb=True), T(p), nome=n)
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", export_apply=True, export_yup=True,
                                  export_animations=False, export_materials="EXPORT")
        rep[nome] = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons)
        if not any(g in nome for g in GIUNTURA):
            z = min((o.matrix_world @ v.co).z for o in bpy.context.scene.objects for v in o.data.vertices)
            if abs(z) > .06:
                print("BASE:", nome, round(z, 3))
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
    CAMPIONI = 16 if PROVA else 56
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
