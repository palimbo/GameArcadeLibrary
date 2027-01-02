"""
L'Ora la Dico Io - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci, senza .glb
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo modelli|scena|glb   # un passo solo
    python costruisci.py --foglio forno,molo        # con --uscita: solo questi modelli, grandi, su foglio.png
    python costruisci.py --thread N     # limita i thread del render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.

LA VISTA. Il porto si guarda dall'alto: camera ortografica alta ELEV = 50 gradi. 1 unità = 100 punti del canvas
(360 x 640 = 3,6 x 6,4). +X è la destra dello schermo, +Y si allontana, +Z è l'altezza; tutto ha il davanti verso -Y.
Gli abitanti sono alti 1 e nel porto si mettono in scala K_GENTE, rovesciati all'indietro con IN_PIEDI (così si
vede la faccia e non il cappello); l'orologio guarda la camera con DI_FRONTE.

Per il passo degli sprite (ogni funzione restituisce un Costruttore, da passare a pronto() e poi a .mesh(nome)):
  GLI ABITANTI sono strati con la stessa origine (fra i piedi): a parità di posa si sovrappongono e basta.
    corpo(posa, giacca, gatto)     POSE = fermo, passo1, passo2, balla1, balla2, sdraiato; giacca = colore da tingere
    testa(nome, posa, coperta)     ABITANTI (dodici); coperta=True toglie il cappello suo, per le ORE in COPRE
    faccia(tipo, posa, pelle)      FACCE = su, convinto, scuote, dorme
    costume(ora, posa)             ORE = colazione, lavoro, pranzo, siesta, gelato, passeggio, ballo, notte
    orologino(ora, posa)           ora=None: quadrantino vuoto, il disegno lo mette il canvas
    abitante(nome, ora, posa, faccia)   tutto insieme. VERSI = fronte, fianco (guarda a sinistra), schiena
    MANO[posa]                     dove sta la mano che regge le cose
  L'OROLOGIO   quadrante() origine alla base, centro in PERNO; lancetta() origine nel perno, a mezzogiorno punta in su;
               gradi(ora) quanto girarla (in senso orario: Ry(gradi)); solino() da mettere a RAGGIO_SOLINO dal perno;
               ingranaggio(grande)  torre(w, h)  orologiaio()  icona(ora) il disegno di un'ora, largo circa 1
  IL PORTO     porto(verso)        verso = verticale | orizzontale: lista di (nome, Costruttore, Matrix) già a posto
               LUOGHI[verso][nome] il centro di ogni luogo; posti(verso, nome) i quattro punti dove ci si ferma;
               posti_foto(verso)   gli otto posti della foto in piazzetta
               ogni luogo anche da solo: terreno(verso) forno() botteghe() trattoria() panchine() chiosco() molo()
               piazzetta() casa(n) barca() lenza() lampione(acceso)
  OGGETTI      brioche, sedia, cuscino, giornale, grammofono, lampada: oggetto_posato(nome)
Raggi, linee tratteggiate, scintille degli incontri e veli di luce nel gioco li disegna il canvas: qui servono solo alla scena.

Stile: facce piatte, palette «Cartolina dal porto», contorno ardesia scuro (Solidify a normali invertite).
L'avorio e l'ottone sono solo dell'orologio, degli orologini e dei raggi; il viola solo di chi crede che sia notte.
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
SCALA_RENDER = 100
ELEV = 50              # gradi di cui la camera del gioco guarda dall'alto
K_GENTE = .62          # scala degli abitanti nel porto
rad = math.radians

# Palette «Cartolina dal porto»
COL = {
    "acqua": "#4FB3A9", "rosa": "#E8A598", "sabbia": "#F1DDB4", "persiana": "#2E6E62", "limone": "#F0CB45", "rosso": "#C8463C", "ardesia": "#56616B",
    "avorio": "#FFF8E6", "ottone": "#B98A2F",                                # solo orologio e sguardi
    "viola": "#7A6BB5",                                                      # solo chi crede che sia notte
    # derivati
    "contorno": "#2B3A44", "inchiostro": "#2A3842",
    "acqua_2": "#3F9F97", "acqua_3": "#8FD3C8", "schiuma": "#E4F3EC",
    "rosa_2": "#F0BCAE", "rosa_scuro": "#CF8578", "pesca": "#F2CFA6", "celeste": "#B9D9DC", "calce": "#E9ECE6", "calce_2": "#D3DAD6",
    "sabbia_2": "#E4CA98", "sabbia_3": "#F7E9CC", "selciato": "#D9C7A6", "selciato_2": "#E6D6B8", "pietra": "#9AA5A8", "pietra_2": "#B4BDBD", "pietra_3": "#7F8B90",
    "persiana_2": "#3F8577", "persiana_scura": "#22534A", "limone_2": "#DDB02F", "limone_chiaro": "#F8E08A", "rosso_2": "#DB6A5C", "rosso_scuro": "#9C332C", "rosso_lucido": "#D2392F",
    "ardesia_2": "#677480", "ardesia_3": "#48535D", "ardesia_scura": "#37434E", "vetro": "#3E5A68", "vetro_caldo": "#FFD98A",
    "avorio_2": "#F3E6C6", "ottone_2": "#D2A548", "ottone_scuro": "#8B6420", "oro": "#FFD257",
    "viola_2": "#A99DD6", "viola_3": "#CFC7EA",
    "noce": "#8A5E40", "noce_2": "#6F4A33", "noce_3": "#A67850", "asse": "#C29A6C", "asse_2": "#B48B5E", "asse_3": "#CFA97C",
    "pino": "#4E8C69", "pino_2": "#3F7759", "pino_3": "#64A07A", "prato": "#A8C495", "prato_2": "#97B686",
    "crosta": "#D1863C", "crosta_2": "#E2A458", "paglia": "#EBCB7C", "paglia_2": "#D9B561", "cialda": "#DFA65C", "cialda_2": "#C4873F",
    "fragola": "#EE8FA0", "pistacchio": "#A5CE8C", "sugo": "#C23B2C", "bianco": "#FFFFFF",
    "pelle_1": "#F5C4A2", "pelle_2": "#D09468", "pelle_3": "#F9D3B9", "pelle_4": "#A56A46", "guancia": "#EC8C78", "bocca": "#7C2B33", "lingua": "#E5786C",
    "pelo_bruno": "#5B3A2A", "pelo_rame": "#B2552B", "pelo_nero": "#33323C", "pelo_grigio": "#B9C0C4", "pelo_bianco": "#EEF1F0", "pelo_carota": "#E0762F", "pelo_castano": "#7A4A2E",
    "gatto": "#E59245", "gatto_2": "#C36F2C", "gatto_3": "#F8DDBA", "blu": "#3E6C95", "blu_scuro": "#2E5072", "marino": "#3A4F66", "cerata": "#EBBE3A",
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
# Aiuti di disegno: primitive con materiale e contorno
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


FINITURE = {"ottone": (0.34, 0.35), "ottone_2": (0.34, 0.35), "ottone_scuro": (0.4, 0.3), "acqua": (0.30, 0.0), "rosso_lucido": (0.15, 0.0), "ardesia_lucida": (.25, .3)}
LACCATI = ("rosso", "rosso_scuro", "rosso_2", "limone", "limone_2", "persiana", "persiana_2", "cerata", "sugo")


def mat(nome):
    """Materiale con lo stesso nome del suo colore nella palette; lacche un po' lucide, intonaci, stoffa e pelle opachi."""
    if not isinstance(nome, str):                                           # è già un materiale (luminoso, velato)
        return nome
    r, m = FINITURE.get(nome, (0.50 if nome in LACCATI else 0.85, 0.0))
    return materiale(nome, nome, rough=r, metal=m)


def luminoso(nome, forza=0.8):
    """Colore che manda un po' di luce propria (finestre di notte, lampade, raggi)."""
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
    """Colore trasparente che splende un poco: l'alone dei lampioni accesi."""
    m = materiale(nome + "_velo", nome, rough=.6, emis=forza)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alfa
    return m


def pronto(c, spess=None):
    """Aggiunge il contorno (una volta sola) a un modello finito: da chiamare prima di .mesh().
    Chi nel gioco si vede rimpicciolito (gli abitanti) ha in c.spess un contorno più grosso."""
    if not getattr(c, "contornato", False):
        c.contorna(spess or getattr(c, "spess", SPESS))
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


def stoffa(c, pti, raggi, colori, piatto=.7, lati=10, n=5, passo=1, cont=True, M=I4):
    """Pezzo di corpo morbido lungo una curva, a strisce di «passo» anelli se i colori sono più di uno."""
    p, r = liscia(pti, raggi, n)
    v, f = tubo(p, r, lati, piatto)
    base = len(c.v)
    c.aggiungi(v, [], mat(colori[0]), M=M)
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


def braccio(c, pti, maniche, pelle, r=.044, mano_r=.050, passo=1, polso=None, M=I4):
    """Braccio morbido dalla spalla al polso, con la mano in fondo: la manica arriva fin dentro la mano."""
    P = [M @ Vector(p) for p in pti]
    d = (P[-1] - P[-2]).normalized()
    fine = P[-1] - d * min(mano_r * .75, (P[-1] - P[-2]).length * .6)
    stoffa(c, P[:-1] + [fine], [r * 1.12] + [r] * (len(P) - 1), maniche, 1.0, 6, 3 if len(maniche) > 1 else 2, passo)
    if polso:
        Tu(c, [fine - d * .030, fine + d * .004], r * 1.22, polso, 7)
IN_PIEDI = Rx(-28)     # gli abitanti nel porto stanno rovesciati all'indietro: si vedono come da 22 gradi
DI_FRONTE = Rx(-ELEV)  # quello che guarda dritto la camera (orologio, segni)


# ---------------------------------------------------------------------------
# Le otto ore e i loro disegni
# ---------------------------------------------------------------------------
ORE = ["colazione", "lavoro", "pranzo", "siesta", "gelato", "passeggio", "ballo", "notte"]


def gradi(ora):
    """Di quanto è girata la lancetta su un'ora, in senso orario da mezzogiorno: il pranzo sta in cima, il ballo in fondo."""
    return (ORE.index(ora) - 2) * 45


def icona(ora, k=1.0, M=I4, cont=True):
    """Il disegno di un'ora, di fronte e in rilievo, centrato nell'origine e largo circa k. Ognuno ha una sagoma tutta sua."""
    c = Costruttore()
    M = M @ Sc(k, k, k)
    p = lambda poli, col, y=0.0, s=.10, ct=cont: pannello(c, poli, y, s, col, ct, M)
    if ora == "colazione":
        An(c, .30, -.04, -.10, .125, .050, "rosso", 12, 5, cont=cont, M=M)
        p([(-.30, -.36), (.16, -.36), (.27, -.22), (.30, .12), (-.44, .12), (-.41, -.22)], "rosso")
        p(ellisse(.33, .05, 16, x=-.07, z=.12), "noce_2", -.085, .04, False)
        p(ellisse(.44, .055, 18, x=-.05, z=-.40), "persiana", -.01, .11)
        for x in (-.20, .06):
            Tu(c, [(x, -.05, .22), (x + .05, -.05, .29), (x - .02, -.05, .37), (x + .03, -.05, .46)], .030, "ardesia_2", 5, False, M)
    elif ora == "lavoro":
        R = Ry(38)
        pannello(c, ret(-.065, .065, -.50, .30), 0, .10, "noce_3", cont, M @ R)
        pannello(c, [(-.30, .18), (.22, .18), (.30, .24), (.30, .40), (.22, .46), (-.12, .46), (-.34, .40), (-.36, .30)], -.03, .13, "ardesia", cont, M @ R)
        pannello(c, ret(-.09, .09, .18, .46), -.15, .02, "ardesia_3", False, M @ R)
    elif ora == "pranzo":
        p(ellisse(.47, .47, 20), "celeste", 0, .07)
        p(ellisse(.36, .36, 16), "calce", -.06, .03, False)
        for x, z, r in ((-.10, -.06, .17), (.10, -.07, .17), (0, .08, .18), (0, -.02, .17)):
            p(ellisse(r, r, 12, x=x, z=z), "limone", -.08, .05, False)
        for R0, x, z in ((.10, -.08, -.08), (.11, .09, -.06), (.09, .01, .13)):
            An(c, x, -.135, z, R0, .018, "limone_2", 9, 4, cont=False, M=M)
        p(ellisse(.13, .11, 10, x=.0, z=.03), "sugo", -.13, .05, False)
        p(ellisse(.045, .03, 7, x=.05, z=.06), "pino_3", -.175, .02, False)
    elif ora == "siesta":
        p(ellisse(.31, .30, 18, x=0, z=-.16), "pelle_1", 0, .08)
        H = ("piano", -.08)
        tratto(c, H, arco(0, -.22, .13, .11, 205, 335, 8), .024, h=.01, M=M)
        for s in (-1, 1):
            p(ellisse(.05, .035, 8, x=s * .20, z=-.20), "guancia", -.08, .012, False)
        p(ellisse(.29, .34, 18, 0, 180, 0, .10), "paglia", -.04, .10)
        p([(-.295, .11), (.295, .11), (.275, .23), (-.275, .23)], "rosso", -.13, .02, False)
        p(ellisse(.50, .12, 20, x=0, z=.06), "paglia", -.10, .08)
    elif ora == "gelato":
        p([(0, -.50), (.21, .04), (-.21, .04)], "cialda", 0, .10)
        for a, b in (((-.12, -.02), (.05, -.36)), ((.0, .0), (.10, -.22)), ((.12, -.02), (-.05, -.36)), ((.0, .0), (-.10, -.22))):
            Tu(c, [(a[0], -.105, a[1]), (b[0], -.105, b[1])], .014, "cialda_2", 4, False, M)
        E(c, 0, -.04, .10, .25, .10, .19, "pistacchio", seg=10, an=6, cont=cont, M=M)
        E(c, .01, -.05, .32, .20, .10, .18, "fragola", seg=10, an=6, cont=cont, M=M)
        E(c, .03, -.06, .50, .06, .06, .06, "rosso", seg=7, an=5, cont=cont, M=M)
    elif ora == "passeggio":
        p([(-.40, -.30), (.44, -.30), (.46, -.16), (.36, -.04), (.14, .04), (.04, .14), (.02, .42), (-.36, .42), (-.34, .10)], "persiana_2")
        p([(-.43, -.42), (.48, -.42), (.49, -.28), (-.20, -.28), (-.22, -.32), (-.43, -.30)], "noce_2", .005, .12)
        p([(-.38, .32), (.05, .32), (.06, .46), (-.40, .46)], "limone", .005, .12)
        for i in range(3):
            Tu(c, [(-.06 + .09 * i, -.105, .20 - .085 * i), (.07 + .09 * i, -.105, .12 - .075 * i)], .024, "calce", 5, False, M)
    elif ora == "ballo":
        for x in (-.24, .20):
            E(c, x, -.05, -.30 + (.06 if x > 0 else 0), .17, .06, .125, "rosso", R=Ry(-20), seg=10, an=6, cont=cont, M=M)
        p([(-.14, -.30), (-.07, -.30), (-.07, .22), (-.14, .22)], "rosso")
        p([(.30, -.24), (.37, -.24), (.37, .32), (.30, .32)], "rosso")
        p([(-.14, .18), (.37, .30), (.37, .50), (-.14, .38)], "rosso", -.01, .11)
    else:
        R, r, x0 = .46, .37, .19                                            # falce fra due cerchi che si tagliano nelle punte
        xi = (R * R - r * r + x0 * x0) / (2 * x0)
        a, b = math.degrees(math.acos(xi / R)), math.degrees(math.acos((xi - x0) / r))
        P = ellisse(R, R, 20, a, 360 - a) + ellisse(r, r, 16, 360 - b, b, x0)[1:-1]
        p([(x + .06, z) for x, z in P], "viola")
        S = []
        for i in range(10):
            r, a = (.17 if i % 2 == 0 else .075), rad(90 + 36 * i)
            S.append((.27 + r * math.cos(a), .04 + r * math.sin(a)))
        p(S, "limone", -.01, .09)
    return c


# ---------------------------------------------------------------------------
# L'orologio della torre
# ---------------------------------------------------------------------------
PERNO = Vector((0, -.14, 1.5))                                               # il centro del quadrante, dove gira la lancetta
RAGGIO_SOLINO = 1.44
R_DISEGNI = 1.05


def spicchio(r0, r1, a0, a1, n=5):
    """Settore di corona (x, z); gli angoli vanno in senso orario da mezzogiorno."""
    P = [(r1 * math.sin(rad(a0 + (a1 - a0) * i / n)), r1 * math.cos(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return P + [(r0 * math.sin(rad(a1 - (a1 - a0) * i / n)), r0 * math.cos(rad(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]


def quadrante(disegni=True):
    """Disco d'avorio largo 3 con la ghiera d'ottone e otto spicchi in rilievo, ognuno con il suo disegno. Origine alla base."""
    c = Costruttore()
    c.spess = .016
    G = T((0, 0, 1.5)) @ Rx(90)                                             # il tornio guarda la camera: z del profilo = verso -Y
    To(c, [(-.12, 1.40), (-.12, 1.485), (.05, 1.50), (.12, 1.465), (.12, 1.40), (.07, 1.345)], "ottone", 36, G)
    To(c, [(.0, 1.37), (.045, 1.36)], "ottone_scuro", 36, G, cont=False)
    for i in range(8):
        pannello(c, spicchio(.27, 1.33, 45 * i - 21.6, 45 * i + 21.6), -.03, .06, "avorio" if i % 2 == 0 else "avorio_2", False, T((0, 0, 1.5)))
    for i in range(24):                                                     # chiodini sulla ghiera: tre tacche per ogni ora
        if i % 3:
            a = rad(15 * i)
            E(c, 1.425 * math.sin(a), -.125, 1.5 + 1.425 * math.cos(a), .024, .018, .024, "ottone_scuro", seg=6, an=4, cont=False)
        else:
            a = 15 * i
            pannello(c, [(-.030, 1.37), (.030, 1.37), (.018, 1.47), (-.018, 1.47)], -.115, .03, "avorio", False, T((0, 0, 1.5)) @ Ry(a + 22.5))
    To(c, [(.05, .25), (.10, .25), (.115, .20)], "ottone", 24, G, cont=False)
    if disegni:
        for o in ORE:
            a = rad(gradi(o))
            c.unisci(icona(o, .52), T((R_DISEGNI * math.sin(a), -.092, 1.5 + R_DISEGNI * math.cos(a))))
    return c


def lancetta():
    """La mano che segna l'ora: indice teso, lunga 1,2 in tutto, punta verso l'alto. L'origine è il perno, non la base."""
    c = Costruttore()
    c.spess = .016
    m = "rosso"
    # la coda col contrappeso, l'asta, il polsino
    An(c, 0, -.05, -.285, .060, .026, "ottone", 14, 6)
    pannello(c, [(-.030, -.22), (.030, -.22), (.050, .0), (.066, .24), (-.066, .24), (-.050, .0)], -.02, .06, "ardesia_3")
    To(c, [(-.02, .13), (.035, .13), (.060, .10), (.075, .0)], "ottone", 20, T((0, -.07, 0)) @ Rx(90))
    pannello(c, [(-.085, .22), (.085, .22), (.105, .31), (-.105, .31)], -.01, .09, "ottone")
    # la mano: palmo, pollice in fuori, tre dita piegate e l'indice teso
    E(c, .020, -.050, .410, .145, .055, .115, m, seg=14, an=8)
    Tu(c, [(-.085, -.055, .345), (-.150, -.065, .410), (-.165, -.070, .500)], [.044, .038, .026], m, 7)
    Tu(c, [(-.050, -.060, .43), (-.040, -.066, .58), (-.012, -.066, .74), (.0, -.066, .835)], [.050, .047, .042, .030], m, 9)
    E(c, .0, -.066, .838, .030, .030, .032, m, seg=8, an=6)
    for x, z in ((.045, .440), (.105, .415), (.155, .375)):
        E(c, x, -.095, z, .034, .036, .062, "rosso_2", seg=9, an=7)
    return c


def solino():
    """Il sole piccolo che corre sulla ghiera e segna l'ora vera. Origine al centro."""
    c = Costruttore()
    c.spess = .014
    R = []
    for i in range(20):
        r, a = (.235 if i % 2 == 0 else .165), rad(18 * i + 90)
        R.append((r * math.cos(a), r * math.sin(a)))
    pannello(c, R, 0, .05, "ottone_2")
    To(c, [(.03, .150), (.085, .145), (.105, .11), (.112, 0)], luminoso("oro", .35), 18, Rx(90))
    H = ("piano", -.112)
    occhi(c, H, 0, .022, .050, .80, "felici")
    bocca(c, H, 0, -.040, .80, "sorriso")
    guance(c, H, 0, -.018, .092, .7)
    return c


def ingranaggio(grande=True):
    """Ruota dentata d'ottone che gira piano ai lati del quadrante. Origine al centro: si gira con Ry."""
    c = Costruttore()
    c.spess = .014
    R, n = (.46, 14) if grande else (.32, 10)
    P = []
    for i in range(n):
        a = 360 / n * i
        for da, r in ((-.32, R - .065), (-.20, R), (.20, R), (.32, R - .065)):
            q = rad(a + da * 360 / n)
            P.append((r * math.cos(q), r * math.sin(q)))
    pannello(c, P, .03, .08, "ottone")
    pannello(c, ellisse(R - .11, R - .11, 28), -.045, .008, "ottone_2", False)
    k = 5 if grande else 4
    for i in range(k):                                                      # le finestrelle fra i raggi
        pannello(c, spicchio(R * .32, R - .15, 360 / k * i + 11, 360 / k * (i + 1) - 11, 4), -.050, .008, "ardesia_scura", False)
    To(c, [(0, R * .24), (.05, R * .24), (.07, R * .17)], "ottone_scuro", 14, T((0, -.045, 0)) @ Rx(90), cont=False)
    return c


def torre(w=3.9, h=1.75, arco_=True):
    """Il muro della torre dietro il quadrante: conci d'ardesia e, sopra, la cornice. Origine in basso al centro, davanti in y = 0."""
    c = Costruttore()
    rnd = random.Random(4)
    pannello(c, ret(-w / 2, w / 2, 0, h), .22, .20, "ardesia_3", False)
    righe = max(1, round(h / .25))
    for j in range(righe):
        z0, n = h * j / righe, max(2, round(w / .56))
        for i in range(-1, n + 1):
            x0 = -w / 2 + w / n * (i + (.5 if j % 2 else 0))
            a, b = max(-w / 2, x0) + .010, min(w / 2, x0 + w / n) - .010
            if b - a > .05:
                B(c, (a + b) / 2, .0, z0 + h / righe / 2, b - a, .07 + rnd.uniform(0, .03), h / righe - .022, rnd.choice(("ardesia", "ardesia", "ardesia_2", "ardesia_3")), .016, cont=False)
    B(c, 0, -.03, h + .035, w, .30, .09, "pietra", .02)
    B(c, 0, -.01, h - .035, w, .22, .07, "pietra_3", .02)
    return c


def orologiaio():
    """Mezzo busto dell'orologiaio, lente all'occhio e cacciavite: arriva quando la fiducia è finita. Alto circa 1,45."""
    c = Costruttore()
    c.spess = .016
    p = "pelle_1"
    To(c, [(0, .30), (.02, .40), (.20, .41), (.42, .36), (.55, .25), (.62, .13)], lambda j, i: ("celeste", "calce")[i % 2], 16, Sc(1, .72, 1))
    # grembiule col taschino
    P = [[Vector(((-.25 + .125 * i) * (1 - .25 * j / 4), -.315 + .10 * (abs(i - 2) / 2) ** 2 + .05 * (j / 4) ** 2, .02 + .115 * j)) for j in range(5)] for i in range(5)]
    foglio(c, P, .03, "persiana", "persiana_scura")
    for s in (-1, 1):
        Tu(c, [(s * .17, -.255, .47), (s * .20, -.20, .56), (s * .15, -.02, .61)], .026, "persiana", 5)
    B(c, .0, -.345, .20, .22, .03, .15, "persiana_2", .01)
    Tu(c, [(.05, -.35, .22), (.05, -.365, .36)], .016, "limone", 6)
    Tu(c, [(-.04, -.35, .22), (-.05, -.365, .33)], .014, "rosso", 6)
    To(c, [(.58, .15), (.62, .17), (.66, .13)], "calce", 14)
    pannello(c, [(0, .60), (-.12, .655), (-.12, .545)], -.15, .04, "rosso")
    pannello(c, [(0, .60), (.12, .655), (.12, .545)], -.15, .04, "rosso")
    G = T((0, 0, .62)) @ Ry(5) @ Rx(6) @ T((0, 0, -.62))
    TH = ("sfera", 0, 0, .93, .315, .29, .30)
    E(c, 0, 0, .93, .315, .29, .30, p, seg=14, an=10, M=G)
    for s in (-1, 1):
        E(c, s * .31, .01, .91, .055, .04, .075, p, seg=8, an=6, M=G)
        for dx, dz, r in ((.285, .03, .10), (.30, .12, .09), (.255, -.07, .085)):   # ciuffi sopra le orecchie
            E(c, s * dx, .07, .95 + dz, r, r, r, "pelo_bianco", seg=7, an=5, M=G)
        stoffa(c, [(0, -.30, .855), (s * .11, -.315, .825), (s * .20, -.27, .855), (s * .24, -.23, .92)], [.040, .058, .040, .012], ["pelo_bianco"], .8, 7, 2, M=G)
    E(c, 0, -.315, .915, .062, .060, .056, "guancia", seg=10, an=7, M=G)
    guance(c, TH, 0, .915, .21, 1.4, M=G)
    # un occhio stretto, l'altro nella lente
    tratto(c, TH, arco(-.125, .985, .060, .045, 15, 165, 7), .016, h=.010, M=G)
    tratto(c, TH, [(-.20, 1.075), (-.13, 1.10), (-.06, 1.075)], .022, "pelo_grigio", h=.014, M=G)
    L = G @ T((.125, -.24, .985)) @ Rz(8) @ Rx(90)
    To(c, [(0, .095), (.03, .085), (.17, .070), (.18, .092), (.215, .092), (.215, .070), (.19, .065)], lambda j, i: "ottone" if j >= 2 else "ardesia_scura", 14, L)
    To(c, [(.19, .068), (.205, .060)], luminoso("celeste", .35), 14, L, cont=False)
    Tu(c, [(.21, -.20, 1.03), (.315, -.02, 1.06), (.25, .22, 1.04)], .018, "ardesia_scura", 5, M=G)
    # le braccia: cacciavite a destra, rotellina a sinistra
    man = ["celeste", "calce"]
    braccio(c, [(.30, 0, .47), (.50, -.10, .33), (.50, -.25, .58)], man, p, .070, .090, 1, "rosso")
    braccio(c, [(-.30, 0, .47), (-.50, -.10, .33), (-.47, -.26, .55)], man, p, .070, .090, 1, "rosso")
    S = T((.50, -.27, .60)) @ Ry(14)
    To(c, [(-.10, .035), (-.08, .045), (.10, .040), (.13, .025)], "rosso", 9, S)
    To(c, [(.12, .016), (.36, .016)], "pietra", 7, S)
    pannello(c, [(-.016, .34), (.016, .34), (.030, .41), (.026, .45), (-.026, .45), (-.030, .41)], .008, .016, "pietra_2", M=S)
    c.unisci(ingranaggio(False), T((-.50, -.33, .72)) @ Sc(.48, .48, .48))
    return c


# ---------------------------------------------------------------------------
# Gli abitanti: un corpo solo, dodici teste, tre facce, otto costumi. Strati con la stessa origine, fra i piedi
# ---------------------------------------------------------------------------
VERSI = {"fronte": I4, "fianco": Rz(-72), "schiena": Rz(180)}
SPESS_GENTE = .020
FACCE = ["su", "convinto", "scuote", "dorme"]
COPRE = ("lavoro", "siesta", "notte")                                        # ore che portano un copricapo loro: la testa va «coperta»

# piedi = (x, y, z, inclinazione) di ciascuno; dx e sx = spalla, gomito, mano (a destra e a sinistra di chi guarda)
_BRACCIO_DX = [(.12, 0, .465), (.235, -.06, .375), (.270, -.175, .415)]
POSE = {
    "fermo": dict(piedi=[(-.090, -.02, 0, 0), (.090, -.02, 0, 0)], busto=I4, testa=Ry(-2), dx=_BRACCIO_DX, sx=[(-.12, 0, .465), (-.235, -.01, .375), (-.250, -.06, .27)]),
    "passo1": dict(piedi=[(-.085, -.15, .015, -14), (.085, .10, .03, 22)], busto=Rx(4), testa=Ry(2), dx=_BRACCIO_DX, sx=[(-.12, 0, .465), (-.235, .05, .385), (-.250, .11, .29)]),
    "passo2": dict(piedi=[(-.085, .10, .03, 22), (.085, -.15, .015, -14)], busto=Rx(4), testa=Ry(-4), dx=_BRACCIO_DX, sx=[(-.12, 0, .465), (-.230, -.07, .375), (-.225, -.17, .33)]),
    "balla1": dict(piedi=[(-.040, -.02, 0, 0), (.245, -.06, .085, -18)], busto=Ry(-7), testa=Ry(9), dx=[(.12, 0, .465), (.265, -.05, .49), (.330, -.09, .65)], sx=[(-.12, 0, .465), (-.270, -.05, .40), (-.370, -.09, .48)]),
    "balla2": dict(piedi=[(-.245, -.06, .085, -18), (.040, -.02, 0, 0)], busto=Ry(7), testa=Ry(-9), dx=[(.12, 0, .465), (.270, -.05, .40), (.370, -.09, .48)], sx=[(-.12, 0, .465), (-.265, -.05, .49), (-.330, -.09, .65)]),
    "sdraiato": dict(piedi=[(-.075, .0, 0, 0), (.075, .0, 0, 0)], busto=I4, testa=Ry(-4), dx=[(.12, 0, .465), (.225, -.03, .36), (.235, -.06, .24)], sx=[(-.12, 0, .465), (-.225, -.03, .36), (-.235, -.06, .24)]),
}
DISTESO = T((.50, 0, .215)) @ Rx(-14) @ Ry(-88)                              # testa a sinistra, faccia un po' girata verso chi guarda


def _posa(posa):
    """(matrice di tutto, del busto, della testa) di una posa."""
    d = POSE[posa]
    tutto = DISTESO if posa == "sdraiato" else I4
    busto = tutto @ attorno((0, 0, .15), d["busto"])
    return tutto, busto, busto @ attorno((0, 0, .56), d["testa"])


MANO = {k: tuple(_posa(k)[1] @ Vector(v["dx"][-1])) for k, v in POSE.items()}


def _gente():
    c = Costruttore()
    c.spess = SPESS_GENTE
    return c


_BUSTO = [(.120, .150), (.135, .200), (.200, .208), (.300, .190), (.400, .160), (.490, .125), (.545, .080), (.560, .050)]
_SC_BUSTO = Sc(1, .88, 1)


def corpo(posa="fermo", giacca="persiana", gatto=False, pelle="pelle_1", pantaloni="marino"):
    """Il corpo a pedina: scarpe, calzoni, giacca svasata (da tingere) e braccia. gatto=True: zampe, coda e gilet."""
    c = _gente()
    d = POSE[posa]
    A, Bu, _ = _posa(posa)
    gambe, scarpe, mani = ("gatto", "gatto_3", "gatto_3") if gatto else (pantaloni, "noce_2", pelle)
    for (x, y, z, g), s in zip(d["piedi"], (-1, 1)):
        Tu(c, [A @ Vector((s * .070, 0, .17)), A @ Vector((x, y * .7, z + .05))], .055, gambe, 7)
        E(c, x, y - .030, z + .040, .068, .098, .044, scarpe, R=Rx(g), seg=9, an=6, M=A)
    To(c, _BUSTO, lambda j, i: (giacca if j > 0 else pantaloni), 16, Bu @ _SC_BUSTO)
    To(c, [(.515, .100), (.550, .112), (.580, .085)], "gatto_3" if gatto else "calce", 12, Bu @ _SC_BUSTO, cont=False)
    if gatto:                                                               # petto chiaro e maniche di pelo
        foglio(c, [[Vector((x, -math.sqrt(max(0, 1 - (x / r) ** 2)) * r * .88 - .006, z)) for z, r in ((.15, .206), (.25, .200), (.36, .175), (.47, .134))] for x in (-.055, 0, .055)], .012, "gatto_3", "gatto_3", False, Bu)
        stoffa(c, [(.03, .15, .18), (.16, .30, .20), (.33, .26, .30), (.35, .16, .46), (.27, .13, .56)] if posa != "sdraiato" else [(.03, .10, .18), (.14, .10, .06), (.19, .0, -.10), (.14, -.05, -.22)], [.045, .045, .045, .042, .030], ["gatto", "gatto_2"], 1, 7, 4, 3)
    else:
        for z in (.22, .17):
            E(c, 0, -.188, z, .016, .012, .016, "calce", seg=7, an=5, cont=False, M=Bu)
    man = ["gatto"] if gatto else [giacca]
    for k in ("dx", "sx"):
        braccio(c, d[k], man, mani, .047, .056, 1, M=Bu)
    return c


TH = ("sfera", 0, 0, .755, .222, .205, .208)                                 # la superficie del viso, uguale per tutti

# nome: (pelle, giacca, pantaloni, colore del naso)
ABITANTI = {
    "berto": ("pelle_1", "persiana_2", "marino", "guancia"),
    "ines": ("pelle_3", "rosso", "rosso_scuro", "guancia"),
    "sagrestano": ("pelle_3", "ardesia_3", "ardesia_scura", "rosso_2"),
    "maestra": ("pelle_2", "pino_3", "pino_2", "pelle_2"),
    "pescatore": ("pelle_1", "cerata", "blu_scuro", "guancia"),
    "gelataia": ("pelle_4", "fragola", "calce_2", "pelle_4"),
    "gemello-rosso": ("pelle_3", "rosso_2", "blu_scuro", "guancia"),
    "gemello-verde": ("pelle_3", "persiana_2", "blu_scuro", "guancia"),
    "postino": ("pelle_1", "blu", "blu_scuro", "guancia"),
    "nonna": ("pelle_3", "rosa_scuro", "ardesia", "guancia"),
    "dottore": ("pelle_2", "calce", "ardesia", "pelle_2"),
    "gatto": ("gatto", "blu", "gatto", "fragola"),
}


def _calotta(c, col, M, giu=.0, seg=14):
    """I capelli di base: un guscio spostato indietro, che lascia libera la fronte."""
    E(c, 0, .052, .795 - giu, .232, .205, .196, col, seg=seg, an=9, M=M)


def _occhiali(c, M, col, r=.066, z=.758, dx=.088):
    for s in (-1, 1):
        An(c, s * dx, -.215, z, r, .012, col, 14, 5, cont=False, M=M, R0=Rz(s * 16))
        Tu(c, [(s * (dx + r), -.195, z), (s * .225, -.03, z + .02)], .010, col, 4, False, M)
    Tu(c, [(-.024, -.225, z + .006), (.024, -.225, z + .006)], .011, col, 4, False, M)


def testa(nome="berto", posa="fermo", coperta=False):
    """Una delle dodici teste, senza occhi né bocca (li dà faccia()). coperta=True: senza il cappello e quello che spunta in cima."""
    c = _gente()
    M = _posa(posa)[2]
    pelle, giacca, _, naso = ABITANTI[nome]
    E(c, *TH[1:], pelle, seg=16, an=12, M=M)
    if nome != "gatto":
        for s in (-1, 1):
            E(c, s * .218, .01, .745, .036, .028, .046, pelle, seg=7, an=5, M=M)
        k = {"berto": 1.35, "sagrestano": 1.5, "postino": 1.25, "pescatore": 1.3}.get(nome, 1.0)
        E(c, 0, -.215, .728, .034 * k, .034 * k, .030 * k, naso, seg=8, an=6, cont=False, M=M)
    if nome == "berto":                                                     # coppola e baffoni
        for s in (-1, 1):
            stoffa(c, [(s * .005, -.222, .695), (s * .085, -.222, .672), (s * .170, -.185, .690), (s * .225, -.150, .745)], [.030, .050, .036, .008], ["pelo_bruno"], .8, 8, 4, M=M)
        _calotta(c, "pelo_bruno", M, .035)
        if not coperta:
            P = M @ T((0, 0, .90)) @ Rx(-4) @ T((0, 0, -.90))
            To(c, [(.865, .215), (.885, .262), (.930, .262), (.975, .190), (1.0, .07), (1.003, 0)], "ardesia_2", 14, P @ T((0, .015, 0)))
            E(c, 0, -.205, .868, .165, .120, .024, "ardesia_3", R=Rx(8), seg=14, an=6, M=P)
            E(c, 0, .01, 1.005, .028, .028, .016, "ardesia_3", seg=8, an=5, M=P, cont=False)
    elif nome == "ines":                                                    # la treccia davanti alla spalla
        _calotta(c, "pelo_rame", M)
        for s in (-1, 1):
            stoffa(c, [(s * .01, -.165, .925), (s * .11, -.185, .880), (s * .205, -.100, .790), (s * .215, -.02, .70)], [.040, .050, .045, .030], ["pelo_rame"], .8, 7, 3, M=M)
        for i, (x, y, z, r) in enumerate(((-.205, -.02, .640, .062), (-.235, -.06, .565, .064), (-.248, -.10, .485, .060), (-.245, -.13, .408, .054))):
            E(c, x, y, z, r, r * .9, r * .82, "pelo_rame", seg=8, an=6, R=Ry(24 if i % 2 else -24), M=M)
        To(c, [(-.018, .034), (.018, .034)], "limone", 8, M @ T((-.240, -.145, .352)))
        E(c, -.236, -.150, .305, .042, .038, .048, "pelo_rame", seg=8, an=6, M=M)
        if not coperta:
            for s in (-1, 1):
                pannello(c, [(0, 0), (s * .105, .055), (s * .105, -.055)], .02, .045, "limone", M=M @ T((-.12, -.09, .975)) @ Ry(-22))
            E(c, -.12, -.095, .975, .026, .030, .026, "limone_2", seg=7, an=5, M=M)
    elif nome == "sagrestano":                                              # zucchetto, ciuffi grigi ai lati, sopracciglia
        for s in (-1, 1):
            for x, y, z, r in ((.205, .03, .800, .062), (.212, .06, .730, .066), (.185, .09, .665, .058)):
                E(c, s * x, y, z, r, r, r, "pelo_grigio", seg=8, an=6, M=M)
        if not coperta:
            To(c, [(.900, .165), (.915, .172), (.955, .135), (.980, .06), (.984, 0)], "ardesia_scura", 14, M @ T((0, .02, .0)))
            E(c, 0, .02, .990, .022, .022, .022, "rosso", seg=7, an=5, M=M)
    elif nome == "maestra":                                                 # crocchia con la matita, occhiali tondi
        _calotta(c, "pelo_castano", M)
        stoffa(c, [(-.19, -.11, .85), (-.05, -.185, .905), (.10, -.170, .900), (.20, -.09, .84)], [.03, .045, .045, .03], ["pelo_castano"], .8, 7, 3, M=M)
        _occhiali(c, M, "rosso")
        if not coperta:
            E(c, 0, .03, 1.035, .105, .100, .090, "pelo_castano", seg=11, an=8, M=M)
            Tu(c, [(-.17, -.02, .985), (.155, .0, 1.085)], .019, "limone", 6, M=M)
            Tu(c, [(.155, .0, 1.085), (.190, .002, 1.096)], .014, "fragola", 6, M=M)
    elif nome == "pescatore":                                               # cerata gialla e barba bianca
        for x, y, z, r in ((0, -.155, .610, .078), (-.095, -.135, .630, .070), (.095, -.135, .630, .070), (-.165, -.085, .680, .060), (.165, -.085, .680, .060)):
            E(c, x, y, z, r, r * .9, r, "pelo_bianco", seg=9, an=6, M=M)
        for s in (-1, 1):
            stoffa(c, [(s * .004, -.228, .695), (s * .075, -.225, .678), (s * .14, -.19, .665)], [.026, .036, .012], ["pelo_bianco"], .8, 7, 3, M=M)
        if coperta:
            _calotta(c, "pelo_bianco", M, .03)
        else:
            To(c, [(.845, .235), (.815, .325), (.825, .335), (.870, .245)], "limone_2", 16, M @ T((0, .03, .012)) @ attorno((0, 0, .84), Rx(-9)))
            To(c, [(.850, .242), (.930, .222), (.985, .140), (1.005, .05), (1.008, 0)], "cerata", 14, M @ T((0, .02, .015)))
    elif nome == "gelataia":                                                # ricci neri e bustina a righe
        for i in range(9):
            a = rad(-25 + 230 / 8 * i)
            E(c, .205 * math.cos(a), .10, .765 + .175 * math.sin(a), .080, .085, .080, "pelo_nero", seg=8, an=6, M=M)
        _calotta(c, "pelo_nero", M)
        for s in (-1, 1):
            E(c, s * .235, -.03, .680, .024, .024, .024, "limone", seg=7, an=5, M=M)
            E(c, s * .15, -.125, .885, .062, .055, .055, "pelo_nero", seg=8, an=6, M=M)
        if not coperta:
            for i in range(6):
                x = -.19 + .063 * (i + .5)
                h = .105 - .05 * ((i - 2.5) / 2.5) ** 2
                B(c, x, -.03, .965 + h / 2, .0635, .19, h + .03, ("fragola", "calce")[i % 2], .010, M=M)
    elif nome.startswith("gemello"):                                        # uguali in tutto: cambiano il ciuffo e il berretto
        s0 = 1 if nome.endswith("rosso") else -1
        col, col2 = ("rosso", "calce") if s0 > 0 else ("persiana", "limone")
        _calotta(c, "pelo_carota", M)
        for x, z in ((-.135, .700), (-.105, .682), (-.160, .676), (.135, .700), (.105, .682), (.160, .676)):
            decal(c, TH, ellisse(.010, .010, 6), x, z, "pelo_rame", .012, M=M)
        for i in range(3):
            stoffa(c, [(s0 * (.02 + .05 * i), -.165, .915 - .01 * i), (s0 * (.09 + .05 * i), -.220, .890 - .02 * i), (s0 * (.135 + .045 * i), -.215 + .03 * i, .835)], [.040, .038, .008], ["pelo_carota"], .8, 7, 3, M=M)
        if not coperta:
            G = M @ attorno((0, 0, .90), Rx(-7))
            To(c, [(.885, .228), (.890, .248), (.940, .246), (.945, .226)], col2, 14, G @ T((0, .02, 0)))
            To(c, [(.938, .226), (1.000, .185), (1.045, .100), (1.058, 0)], lambda j, i: (col, col2)[i % 2] if j < 0 else col, 12, G @ T((0, .02, 0)))
            E(c, 0, .02, 1.075, .052, .052, .048, col2, seg=8, an=6, M=G)
    elif nome == "postino":                                                 # chepì col corno di posta, basette
        _calotta(c, "pelo_castano", M, .03)
        for s in (-1, 1):
            E(c, s * .190, -.065, .715, .030, .040, .062, "pelo_castano", seg=7, an=6, M=M)
        if not coperta:
            To(c, [(.880, .226), (.885, .238), (.930, .238)], "rosso", 16, M @ T((0, .01, 0)))
            To(c, [(.925, .236), (1.055, .262), (1.075, .235), (1.080, 0)], "blu", 16, M @ T((0, .01, 0)) @ attorno((0, 0, .93), Rx(-5)))
            E(c, 0, -.215, .885, .155, .115, .022, "ardesia_scura", R=Rx(12), seg=14, an=6, M=M)
            pannello(c, [(-.065, -.042), (.065, -.042), (.065, .042), (-.065, .042)], -.235, .02, "calce", M=M @ T((0, 0, .995)))
            Tu(c, [(-.06, -.262, 1.032), (0, -.262, .990), (.06, -.262, 1.032)], .010, "rosso", 4, False, M)
    elif nome == "nonna":                                                   # fazzoletto a pois annodato sotto il mento
        _calotta(c, "pelo_grigio", M)
        for s in (-1, 1):
            stoffa(c, [(0, -.170, .918), (s * .11, -.180, .875), (s * .195, -.10, .795)], [.04, .05, .03], ["pelo_grigio"], .8, 7, 3, M=M)
        _occhiali(c, M, "ardesia_3", .050, .738, .080)
        if not coperta:
            E(c, 0, .075, .790, .262, .215, .232, "rosso", seg=16, an=11, M=M)
            for s in (-1, 1):
                stoffa(c, [(s * .05, -.100, .985), (s * .190, -.090, .900), (s * .245, -.065, .760), (s * .175, -.105, .600), (s * .02, -.170, .550)], [.040, .045, .045, .040, .030], ["rosso"], .7, 7, 3, M=M)
                stoffa(c, [(0, -.185, .550), (s * .075, -.215, .505)], [.030, .045], ["rosso"], .7, 7, 2, M=M)
            for x, y, z in ((-.13, -.04, 1.0), (.10, -.03, 1.015), (-.01, .02, 1.035), (.215, -.02, .915), (-.225, -.02, .880), (.02, .18, .99), (-.14, .22, .90), (.15, .22, .88), (0, .28, .82), (-.13, .25, .74), (.14, .25, .74)):
                n = Vector((x, y - .075, z - .79)).normalized()
                P = Vector((n.x * .262, .075 + n.y * .215, .79 + n.z * .232))
                E(c, *P, .024, .024, .024, "calce", seg=7, an=5, cont=False, M=M)
    elif nome == "dottore":                                                 # riga in mezzo, pizzetto, specchietto sulla fronte
        _calotta(c, "pelo_nero", M)
        for s in (-1, 1):
            stoffa(c, [(s * .01, -.155, .940), (s * .115, -.180, .885), (s * .205, -.085, .800)], [.030, .055, .030], ["pelo_nero"], .8, 7, 3, M=M)
            stoffa(c, [(s * .004, -.222, .692), (s * .050, -.222, .684), (s * .085, -.205, .670)], [.014, .020, .006], ["pelo_nero"], .8, 6, 2, M=M)
        To(c, [(-.085, 0), (-.045, .035), (0, .050), (.03, .035)], "pelo_nero", 8, M @ T((0, -.165, .590)) @ Rx(-10))
        if not coperta:
            To(c, [(.870, .238), (.905, .232)], "ardesia", 16, M @ T((0, .012, 0)))
            To(c, [(0, .085), (.02, .090), (.03, .078)], "pietra_2", 14, M @ T((.03, -.235, .930)) @ Rx(68))
            To(c, [(.022, .066), (.030, .060)], luminoso("schiuma", .3), 14, M @ T((.03, -.235, .930)) @ Rx(68), cont=False)
            To(c, [(.030, .020), (.038, .016)], "ardesia_3", 8, M @ T((.03, -.235, .930)) @ Rx(68), cont=False)
    else:                                                                   # il gatto del porto
        for s in (-1, 1):
            pannello(c, [(-.085, 0), (.085, 0), (.035, .19), (.0, .19)] if s > 0 else [(-.085, 0), (.085, 0), (0, .19), (-.035, .19)], .05, .07, "gatto", M=M @ T((s * .130, 0, .895)) @ Ry(s * 14))
            pannello(c, [(-.045, .02), (.045, .02), (.012, .135)] if s > 0 else [(-.045, .02), (.045, .02), (-.012, .135)], -.020, .010, "fragola", False, M=M @ T((s * .130, 0, .895)) @ Ry(s * 14))
            E(c, s * .048, -.190, .680, .066, .050, .048, "gatto_3", seg=9, an=6, cont=False, M=M)
            for dz in (-.018, .018):
                Tu(c, [(s * .085, -.220, .690 + dz * .5), (s * .285, -.190, .700 + dz * 2)], .008, "calce", 4, False, M)
            Tu(c, [(s * .215, -.06, .800), (s * .160, -.155, .790)], .018, "gatto_2", 5, False, M)
            Tu(c, [(s * .222, -.03, .745), (s * .180, -.13, .738)], .018, "gatto_2", 5, False, M)
        for x in (-.055, 0, .055):
            stoffa(c, [(x, -.100, .945), (x * .9, -.165, .885), (x * .8, -.185, .855 if x == 0 else .870)], [.016, .020, .008], ["gatto_2"], .7, 5, 2, cont=False, M=M)
        pannello(c, [(-.028, .014), (.028, .014), (0, -.022)], -.225, .018, "fragola", False, M @ T((0, 0, .722)))
    return c


def faccia(tipo="convinto", posa="fermo", pelle="pelle_1"):
    """Occhi, bocca, sopracciglia e guance da mettere su una testa. La pelle serve alle palpebre."""
    c = _gente()
    M = _posa(posa)[2]
    z, d, k = .772, .088, 1.15
    guance(c, TH, 0, .700, .150, 1.15, M=M)
    if tipo == "su":                                                        # guarda la torre: pupille in alto, bocca aperta
        occhi(c, TH, 0, z, d, k, "stupiti", M, guarda=(0, .017))
        bocca(c, TH, 0, .642, 1.05, "o", M)
        for s in (-1, 1):
            tratto(c, TH, arco(s * d, z + .070, .042, .022, 20, 160, 6), .011, h=.012, M=M)
    elif tipo == "convinto":                                                # sopracciglia alte e mezzo sorriso: ha ragione lui
        occhi(c, TH, 0, z - .004, d, k, "aperti", M, guarda=(.007, .002))
        bocca(c, TH, .012, .648, 1.25, "sorriso", M)
        for s in (-1, 1):
            tratto(c, TH, arco(s * (d + .004), z + .066, .046, .030, 25, 155, 6), .012, h=.014, M=M)
    elif tipo == "scuote":                                                  # non ci crede: occhi strizzati, bocca storta
        for s in (-1, 1):
            tratto(c, TH, [(s * (d + .040), z + .028), (s * (d - .036), z), (s * (d + .040), z - .026)], .012, h=.010, M=M)
            tratto(c, TH, [(s * (d + .050), z + .088), (s * (d - .050), z + .046)], .015, h=.014, M=M)
        bocca(c, TH, 0, .648, 1.0, "onda", M)
    else:
        occhi(c, TH, 0, z, d, k, "chiusi", M)
        bocca(c, TH, .02, .645, .85, "o", M)
    return c


def orologino(ora=None, posa="fermo", r=.150):
    """Il quadrantino che ognuno ha sul petto, con il disegno della sua ora."""
    c = _gente()
    M = _posa(posa)[1]
    y = -.178
    for s in (-1, 1):
        Tu(c, [(s * .085, -.075, .555), (s * .085, -.145, .500), (s * .070, y, .455)], .013, "ottone", 5, False, M)
    G = M @ T((0, y + .012, .335)) @ Rx(-6)
    To(c, [(0, r), (.030, r), (.040, r * .90)], "ottone", 20, G @ Rx(90))
    To(c, [(.040, r * .87), (.046, r * .85)], "avorio", 20, G @ Rx(90), cont=False)
    if ora:
        c.unisci(icona(ora, r * 1.42, cont=False), G @ T((0, -.046, 0)))
    return c


def costume(ora, posa="fermo"):
    """Il pezzo che dice a che ora crede di vivere chi lo porta. Stessa origine e stessa posa del corpo."""
    c = _gente()
    d = POSE[posa]
    A, Bu, Te = _posa(posa)
    m = Vector(d["dx"][-1])
    Ma = Bu @ T(m)
    if ora == "colazione":                                                  # tovagliolo annodato al collo, biscotto col morso
        r = lambda z: .125 + (.54 - z) * .30
        P = []
        for i in range(7):
            x0, riga = -1 + i / 3, []
            for j in range(6):
                z = .535 - .062 * j - (.03 if j == 5 and i % 2 else 0)
                x = x0 * (.085 + .030 * j)
                R = r(z)
                riga.append(Vector((x, -math.sqrt(max(.0001, 1 - min(.95, (x / R) ** 2))) * R * .88 - .022, z)))
            P.append(riga)
        quadri = lambda i, j: ("rosso_2", "calce")[(i + j) % 2]
        foglio(c, P, .014, quadri, quadri, M=Bu)
        for s in (-1, 1):
            pannello(c, [(0, 0), (s * .11, .065), (s * .13, -.025)], .0, .03, "calce", M=Bu @ T((s * .095, .03, .555)))
        B_ = []
        for i in range(18):
            a = rad(20 * i)
            q = .105 if not 2 <= i <= 4 else .066
            B_.append((q * math.cos(a), q * math.sin(a)))
        pannello(c, B_, .02, .04, "crosta_2", M=Ma @ T((.02, -.05, .085)))
        for x, z in ((-.05, .03), (.02, -.04), (-.02, -.005), (-.055, -.045), (.055, -.01), (.0, .065)):
            E(c, x, -.022, z, .014, .010, .014, "pelo_bruno", seg=6, an=5, cont=False, M=Ma @ T((.02, -.05, .085)))
    elif ora == "lavoro":                                                   # cappello di giornale da muratore, martello e cintura
        M = Te @ T((0, 0, .885))
        for s in (-1, 1):
            G = M @ T((0, s * .155 + .02, 0)) @ Rx(-s * 24)
            pannello(c, [(-.245, -.02), (.245, -.02), (.255, .095), (-.255, .095)], .015, .030, "calce_2", M=G)
            pannello(c, [(-.235, .06), (.235, .06), (.07, .245), (-.07, .245)], .012, .024, "calce", M=G @ T((0, s * .012, 0)))
            if s < 0:
                for z, a, b in ((.065, -.21, .02), (.065, .05, .21), (.035, -.20, -.05), (.035, -.02, .20), (.005, -.20, .10)):
                    Tu(c, [(a, -.022, z), (b, -.022, z)], .007, "ardesia_2", 4, False, G)
        E(c, 0, .02, .095, .215, .125, .07, "calce_2", seg=12, an=7, M=M)
        H = Ma @ T((0, -.015, 0)) @ Ry(16)
        Tu(c, [(0, 0, -.13), (0, 0, .24)], .024, "noce_3", 7, M=H)
        B(c, .01, 0, .255, .19, .085, .090, "ardesia", .016, M=H)
        Tu(c, [(-.085, 0, .262), (-.150, 0, .235)], .024, "ardesia", 6, M=H)
        To(c, [(.175, .216), (.215, .214)], "noce", 16, Bu @ _SC_BUSTO)
        B(c, -.135, -.160, .170, .10, .05, .10, "noce_2", .012, R=Rz(-35), M=Bu)
        Tu(c, [(-.150, -.17, .19), (-.160, -.19, .28)], .016, "rosso", 6, M=Bu)
        Tu(c, [(-.115, -.18, .19), (-.110, -.20, .26)], .014, "limone", 6, M=Bu)
    elif ora == "pranzo":                                                   # il piatto di spaghetti che fuma
        H = Ma @ T((-.005, -.10, .045)) @ Rx(26)
        To(c, [(0, .09), (.012, .11), (.045, .200), (.055, .195), (.035, .10)], "celeste", 18, H)
        E(c, 0, 0, .065, .145, .145, .065, "limone", seg=14, an=8, M=H)
        for i in range(5):
            a = 1.26 * i
            An(c, .065 * math.cos(a), .065 * math.sin(a), .105, .060, .013, "limone_2", 12, 4, cont=False, M=H, R0=Rx(90 + 8))
        E(c, 0, -.01, .125, .080, .075, .035, "sugo", seg=10, an=6, M=H, cont=False)
        E(c, -.03, -.03, .155, .030, .030, .026, "rosso_scuro", seg=7, an=5, M=H, cont=False)
        E(c, .04, .0, .155, .030, .016, .010, "pino_3", seg=7, an=5, M=H, cont=False)
        Tu(c, [(.085, .02, .10), (.125, .05, .33)], .014, "pietra_2", 5, M=H)
        for s in (-1, 1):
            Tu(c, [(s * .045 - .03, -.11, .24), (s * .045, -.11, .31), (s * .045 - .035, -.11, .38), (s * .045, -.11, .46)], [.014, .020, .018, .006], luminoso("calce", .4), 5, False, Ma)
    elif ora == "siesta":                                                   # paglia calata sugli occhi
        M = Te @ T((0, -.005, .872)) @ Rx(16)
        To(c, [(.0, .215), (-.012, .340), (.004, .350), (.030, .225)], "paglia", 20, M)
        To(c, [(.022, .222), (.085, .215)], "rosso", 18, M)
        To(c, [(.080, .212), (.160, .190), (.190, .140), (.180, .0)], "paglia", 18, M)
        for r_ in (.26, .30):
            An(c, 0, 0, .0125, r_, .007, "paglia_2", 20, 4, cont=False, M=M, R0=Rx(90))
    elif ora == "gelato":                                                   # cono a due gusti, e un baffo di crema
        H = Ma @ T((.01, -.02, .02)) @ Ry(9)
        To(c, [(-.13, 0), (-.06, .038), (.10, .080)], "cialda", 10, H)
        for z, q in ((-.02, .062), (.04, .072)):
            An(c, 0, 0, z, q - .006, .008, "cialda_2", 10, 4, cont=False, M=H, R0=Rx(90))
        E(c, 0, 0, .135, .115, .110, .095, "pistacchio", seg=12, an=8, M=H)
        E(c, .01, -.005, .255, .098, .095, .090, "fragola", seg=12, an=8, M=H)
        E(c, .02, -.01, .350, .032, .032, .032, "rosso", seg=8, an=6, M=H)
        decal(c, TH, ellisse(.040, .020, 9), .068, .672, "fragola", .016, M=Te)
    elif ora == "passeggio":                                                # bastone e fiore all'occhiello
        q = Vector((m.x + .03, m.y - .05, 0))
        Tu(c, [Bu @ q, Ma @ Vector((.005, -.02, .03))], .023, "noce_2", 7)
        P, r_ = liscia([(.005, -.02, .02), (.005, -.02, .09), (.045, -.02, .145), (.100, -.02, .115), (.105, -.02, .060)], [.024, .026, .026, .026, .022], 3)
        Tu(c, P, .026, "noce_2", 7, M=Ma)
        To(c, [(0, .030), (.05, .028)], "pietra_2", 7, Bu @ T(q))
        F = Bu @ T((-.135, -.150, .485)) @ Rz(-26)
        for i in range(6):
            a = rad(60 * i)
            E(c, .058 * math.cos(a), 0, .058 * math.sin(a), .044, .024, .044, "rosso", seg=8, an=5, M=F)
        E(c, 0, -.018, 0, .036, .024, .036, "limone", seg=8, an=5, M=F)
        E(c, -.03, .005, -.095, .050, .016, .026, "pino_3", R=Ry(40), seg=7, an=5, M=F)
    elif ora == "ballo":                                                    # scarpe lucide, farfallino e coriandoli
        for x, y, z, g in d["piedi"]:
            E(c, x, y - .040, z + .046, .080, .118, .056, "rosso_lucido", R=Rx(g), seg=10, an=7, M=A)
            E(c, x - .025, y - .105, z + .085, .018, .030, .010, "bianco", R=Rx(g + 24), seg=6, an=4, cont=False, M=A)
        for s in (-1, 1):
            pannello(c, [(0, -.018), (s * .125, -.070), (s * .135, .0), (s * .125, .070), (0, .018)], -.135, .04, "rosso", M=Bu @ T((0, 0, .552)))
        E(c, 0, -.165, .552, .030, .026, .030, "rosso_scuro", seg=7, an=5, M=Bu)
        rnd = random.Random(7)
        col = ["rosso", "limone", "acqua", "fragola", "pino_3", "calce"]
        for i in range(16):
            a = rad(-25 + 230 / 15 * i)
            q = rnd.uniform(.40, .52)
            x, z = q * math.cos(a) * .95, .70 + q * math.sin(a) * .92
            if z < .2:
                continue
            B(c, x, -.05 + rnd.uniform(-.1, .1), z, .050, .012, .036, col[i % 6], .002, R=Ry(rnd.uniform(0, 180)) @ Rx(rnd.uniform(-40, 40)), cont=False, M=A)
    else:                                                                   # pigiama a righe e berretto col pompon
        righe = lambda j, i: ("viola", "viola_2")[i % 2]
        To(c, [(z, q + .020) for z, q in _BUSTO[:-1]] + [(.560, .090)], righe, 20, Bu @ _SC_BUSTO)
        for (x, y, z, g), s in zip(d["piedi"], (-1, 1)):
            Tu(c, [A @ Vector((s * .070, 0, .17)), A @ Vector((x, y * .7, z + .07))], .068, "viola", 8)
            E(c, x, y - .030, z + .040, .078, .112, .050, "viola_3", R=Rx(g), seg=9, an=6, M=A)
        for k in ("dx", "sx"):
            P = [Bu @ Vector(p) for p in d[k]]
            stoffa(c, [P[0], P[1], P[2] - (P[2] - P[1]).normalized() * .055], [.066, .062, .064], ["viola", "viola_2"], 1, 8, 4, 1)
        for s in (-1, 1):
            pannello(c, [(0, .0), (s * .10, .045), (s * .11, -.030), (s * .03, -.065)], -.115, .022, "viola_3", M=Bu @ T((0, 0, .548)))
        M = Te @ T((0, .025, .0))
        To(c, [(.868, .225), (.872, .255), (.925, .255), (.930, .225)], "viola_3", 16, M)
        stoffa(c, [(0, 0, .905), (.0, .01, 1.010), (.09, .0, 1.105), (.22, -.03, 1.075), (.305, -.06, .950)], [.232, .185, .120, .075, .035], ["viola", "viola_2"], 1, 12, 3, 2, M=M)
        E(c, .320, -.065, .900, .058, .058, .058, "viola_3", seg=9, an=7, M=M)
    return c


def abitante(nome="berto", ora=None, posa="fermo", tipo="convinto", orologio=True):
    """Tutti gli strati insieme, nell'ordine in cui si sovrappongono."""
    pelle, giacca, calzoni, _ = ABITANTI[nome]
    c = corpo(posa, giacca, nome == "gatto", pelle, calzoni)
    c.unisci(testa(nome, posa, ora in COPRE))
    c.unisci(faccia(tipo, posa, pelle))
    if ora:
        c.unisci(costume(ora, posa))
    if orologio:
        c.unisci(orologino(ora, posa))
    return c


# ---------------------------------------------------------------------------
# Il porto: sette luoghi, case, acqua. Ogni luogo ha l'origine al centro della base e il davanti verso -Y
# ---------------------------------------------------------------------------
ACQUA = -.13                                                                 # quota dell'acqua: la banchina sta a zero


def _falde(c, w, d, h, alt, muro, M=I4, col=("ardesia", "ardesia_2", "ardesia_3"), n=4, seme=1):
    """Tetto a due falde col colmo lungo x; quella davanti è a file di tegole."""
    rnd = random.Random(seme)
    l, m = w / 2 + .05, d / 2 + .06
    v = [(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (w / 2, d / 2, h), (-w / 2, d / 2, h), (-w / 2, 0, h + alt), (w / 2, 0, h + alt)]
    c.aggiungi(v, [[0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]], mat(muro), M=M, contorno=False)
    ang, lung = math.degrees(math.atan2(alt, d / 2)), math.hypot(m, alt * m / (d / 2))
    G = M @ T((0, 0, h + alt + .012))
    c.aggiungi(*blocco(2 * l, lung, .045, .008), mat(col[0]), M=G @ Rx(-ang) @ T((0, lung / 2, 0)))
    c.aggiungi(*blocco(2 * l, lung, .045, .008), mat(col[2]), M=G @ Rx(ang) @ T((0, -lung / 2, 0)))
    for i in range(n):                                                      # tegole: righe sfalsate e un po' sollevate in fondo
        y, k = -lung * (i + .5) / n, max(3, round(w / .16))
        for j in range(-1, k + 1):
            a, b = max(-l, -l + 2 * l / k * (j + (.5 if i % 2 else 0))) + .004, min(l, -l + 2 * l / k * (j + 1 + (.5 if i % 2 else 0))) - .004
            if b - a > .02:
                c.aggiungi(*scatola(b - a, lung / n + .012, .022), mat(rnd.choice((col[0], col[0], col[1]))), M=G @ Rx(ang) @ T(((a + b) / 2, y, .024)) @ Rx(-5), contorno=False)
    Tu(c, [(-l - .01, 0, .030), (l + .01, 0, .030)], .030, col[1], 6, M=G)


def _finestra(c, x, y, z, w=.13, h=.17, M=I4, accesa=False, scuri=True, fiori=False):
    """Finestra sul muro davanti (faccia in y) con le persiane aperte."""
    B(c, x, y, z, w + .035, .022, h + .035, "calce", .002, cont=False, M=M)
    B(c, x, y - .008, z, w, .022, h, luminoso("vetro_caldo", .7) if accesa else "vetro", .002, cont=False, M=M)
    B(c, x, y - .014, z, .014, .020, h, "calce", .002, cont=False, M=M)
    if scuri:
        for s in (-1, 1):
            B(c, x + s * (w / 2 + .050), y - .012, z, .070, .024, h + .04, "persiana", .004, M=M)
            for i in range(3):
                B(c, x + s * (w / 2 + .050), y - .027, z + (i - 1) * h * .30, .048, .008, .014, "persiana_2", .001, cont=False, M=M)
    if fiori:
        B(c, x, y - .035, z - h / 2 - .025, w + .03, .05, .04, "noce", .004, M=M)
        for i, col in enumerate(("rosso", "fragola", "rosso")):
            E(c, x + (i - 1) * .05, y - .045, z - h / 2 + .010, .028, .025, .024, col, seg=7, an=5, cont=False, M=M)


def _porta(c, x, y, w=.17, h=.34, col="persiana", M=I4):
    P = ret(-w / 2, w / 2, 0, h - w / 2)[:2] + ellisse(w / 2, w / 2, 8, 0, 180, 0, h - w / 2)
    k = 1.22
    pannello(c, [(u * k, v * 1.06) for u, v in P], .006, .016, "calce_2", False, M @ T((x, y, 0)))
    pannello(c, P, -.006, .016, col, False, M @ T((x, y, 0)))
    E(c, x + w * .28, y - .028, h * .42, .012, .012, .012, "limone", seg=6, an=4, cont=False, M=M)


def _tendalino(c, x, y, z, w, prof, colori, n=7, M=I4, ang=27):
    """Tenda da sole a strisce, attaccata al muro in y."""
    k = w / n
    for i in range(n):
        col = colori[i % len(colori)]
        G = M @ T((x - w / 2 + k * (i + .5), y, z)) @ Rx(ang)
        c.aggiungi(*scatola(k + .001, prof, .022), mat(col), M=G @ T((0, -prof / 2, 0)))
        R = G @ T((0, -prof + .004, 0)) @ Rx(-ang)
        pannello(c, [(-k / 2, .006), (k / 2, .006), (k / 2, -.030), (k * .3, -.058), (-k * .3, -.058), (-k / 2, -.030)], .008, .016, col, M=R)


def _insegna(c, x, y, z, r, ora=None, M=I4, fondo="persiana"):
    """Insegna tonda sul tetto, girata verso chi guarda dalla torre. Porta il disegno dell'ora che si passa lì."""
    G = M @ T((x, y, z)) @ Rx(-34)
    Tu(c, [(x, y + .02, z - r - .12), (x, y + .02, z - .05)], .020, "ardesia_3", 5, M=M)
    To(c, [(-.02, r), (.02, r), (.03, r * .92)], "calce_2", 20, G @ Rx(90))
    To(c, [(.03, r * .86), (.036, r * .84)], fondo, 20, G @ Rx(90), cont=False)
    if ora:
        c.unisci(icona(ora, r * 1.34, cont=False), G @ T((0, -.036, 0)))


def _muri(c, w, d, h, col, M=I4, zoccolo="pietra"):
    B(c, 0, 0, h / 2, w, d, h, col, .012, M=M)
    if zoccolo:
        B(c, 0, 0, .035, w + .022, d + .022, .07, zoccolo, .004, cont=False, M=M)


def casa(n=1, accesa=False):
    """Casette di contorno: 1 rosa, 2 pesca alta e stretta, 3 celeste."""
    c = Costruttore()
    w, d, h, alt, col = {1: (.74, .36, .78, .17, "rosa"), 2: (.54, .36, .96, .16, "pesca"), 3: (.66, .36, .70, .16, "celeste")}[n]
    _muri(c, w, d, h, col)
    _falde(c, w, d, h, alt, col, seme=n)
    y = -d / 2
    _porta(c, {1: -.20, 2: -.10, 3: .17}[n], y - .004, .14, .29, ("persiana", "rosso_scuro", "blu")[n - 1])
    if n == 2:
        for x in (-.11, .13):
            _finestra(c, x, y, .76, .09, .16, scuri=x > 0, accesa=accesa)
        _finestra(c, .13, y, .36, .10, .16, accesa=accesa)
    else:
        _finestra(c, -.19 if n == 1 else -.15, y, h - .19, .11, .17, fiori=n == 3, accesa=accesa)
        _finestra(c, .17, y, h - .19, .11, .17, fiori=n == 1, accesa=accesa)
    B(c, w * .28, .07, h + alt * .8, .10, .10, .22, "rosa_scuro", .006)
    B(c, w * .28, .07, h + alt * .8 + .12, .13, .13, .03, "pietra_3", .004)
    return c


def _brioche(c, M, k=1.0):
    """Cornetto dorato a spicchi, steso: le punte verso chi guarda."""
    M = M @ Sc(k, k, k)
    for i in range(7):
        a = rad(180 - 30 * i)
        r = (.040, .066, .088, .100, .088, .066, .040)[i]
        E(c, .135 * math.cos(a), .105 * math.sin(a), r * .8, r * .78, r * .95, r * .85, ("crosta", "crosta_2")[i % 2], R=Rz(math.degrees(a) + 90), seg=9, an=6, M=M)


def forno():
    """Il forno: dove si fa colazione. Cornetto gigante sul tetto, tenda limone, pane in vetrina."""
    c = Costruttore()
    w, d, h = .84, .38, .76
    _muri(c, w, d, h, "rosa")
    _falde(c, w, d, h, .18, "rosa", seme=3)
    y = -d / 2
    _porta(c, -.25, y - .004, .18, .36, "noce")
    B(c, .13, y, .27, .40, .03, .25, "noce_2", .006, cont=False)
    B(c, .13, y - .012, .27, .36, .03, .21, luminoso("vetro_caldo", .35), .002, cont=False)
    B(c, .13, y - .035, .175, .40, .08, .028, "noce_3", .004)
    for i, x in enumerate((.01, .12, .24)):
        E(c, x, y - .045, .215, .050, .030, .030, ("crosta", "crosta_2", "crosta")[i], seg=8, an=6, cont=False)
    for x in (.03, .15, .24):
        E(c, x, y - .028, .315, .035, .012, .028, "crosta", seg=8, an=5, cont=False)
    _tendalino(c, 0, y - .005, .56, w - .02, .19, ("limone", "calce"), 9)
    B(c, .28, .06, .96, .14, .14, .34, "rosa_scuro", .008)                  # il camino, col fumo del forno
    B(c, .28, .06, 1.14, .18, .18, .045, "pietra_3", .006)
    for x, z, r in ((.29, 1.21, .050), (.33, 1.29, .062), (.31, 1.39, .048)):
        E(c, x, .08, z, r, r, r * .9, "calce", seg=8, an=6, cont=False)
    _brioche(c, T((-.10, -.13, .955)) @ Rx(38), 1.5)
    B(c, -.10, -.07, .89, .10, .14, .10, "noce", .006, cont=False)
    return c


def botteghe():
    """Le botteghe: dove si lavora. Due officine attaccate col martello per insegna."""
    c = Costruttore()
    d, y = .36, -.18
    for x, w, h, muro, s in ((-.27, .56, .80, "pesca", 5), (.28, .54, .70, "celeste", 6)):
        G = T((x, 0, 0))
        _muri(c, w, d, h, muro, G)
        _falde(c, w, d, h, .17, muro, G, seme=s)
        _finestra(c, 0, y, h - .145, .12, .13, G, scuri=s == 6)
    # a sinistra il falegname: portone aperto e asse sui cavalletti
    B(c, -.27, y, .19, .36, .03, .37, "noce_2", .004, cont=False)
    B(c, -.27, y - .006, .18, .31, .03, .34, "ardesia_scura", .002, cont=False)
    for x in (-.37, -.30, -.22):
        Tu(c, [(x, y - .03, .02), (x + .02, y - .03, .30)], .016, "asse", 5, False)
    _tendalino(c, -.27, y - .005, .50, .50, .16, ("rosso", "calce"), 5)
    # a destra il fabbro: bancone, incudine, attrezzi appesi
    _porta(c, .42, y - .004, .15, .31, "persiana")
    B(c, .22, y, .27, .22, .03, .18, "noce", .004, cont=False)
    for i, (x, col) in enumerate(((.15, "rosso"), (.22, "limone"), (.29, "acqua"))):
        Tu(c, [(x, y - .025, .22), (x, y - .025, .30)], .012, "noce_3", 5, False)
        B(c, x, y - .025, .32, .05, .025, .035, col, .002, cont=False)
    _tendalino(c, .28, y - .005, .45, .48, .15, ("persiana", "calce"), 5)
    # fuori: barile e incudine
    To(c, [(0, .070), (.08, .088), (.16, .070)], "noce", 10, T((-.58, y - .05, 0)))
    An(c, 0, 0, .08, .084, .010, "ardesia_3", 12, 4, cont=False, M=T((-.58, y - .05, 0)), R0=Rx(90))
    B(c, .60, y - .04, .05, .10, .09, .10, "noce_2", .008)
    B(c, .60, y - .04, .125, .17, .08, .05, "ardesia_3", .012)
    _insegna(c, .0, -.06, 1.08, .20, "lavoro", fondo="limone_chiaro")
    return c


def tavolino(c, x, y, k=1.0, M=I4):
    """Tavolino tondo da trattoria con la tovaglia a quadri."""
    G = M @ T((x, y, 0)) @ Sc(k, k, k)
    To(c, [(0, .07), (.03, .07), (.05, .025), (.20, .025)], "ardesia_3", 10, G)
    To(c, [(.155, .165), (.225, .160), (.240, .155)], lambda j, i: ("rosso", "calce")[i % 2], 16, G, sfasa=0)
    To(c, [(.240, .150), (.246, .148)], "calce", 16, G, cont=False)
    for i in range(5):
        for j in range(5):
            if (i + j) % 2 == 0 and math.hypot(i - 2, j - 2) < 2.4:
                B(c, (i - 2) * .054, (j - 2) * .054, .246, .052, .052, .008, "rosso_2", .001, cont=False, M=G)


def trattoria():
    """La trattoria: dove si pranza. Casa pesca col pergolato e tre tavoli davanti."""
    c = Costruttore()
    w, d, h = .84, .36, .76
    G = T((0, .20, 0))
    _muri(c, w, d, h, "pesca", G)
    _falde(c, w, d, h, .18, "pesca", G, seme=8)
    y = .20 - d / 2
    _porta(c, .0, y - .004, .18, .34, "rosso_scuro")
    for x in (-.25, .25):
        _finestra(c, x, y, .62, .11, .15)
        _finestra(c, x, y, .26, .11, .16, scuri=False)
    for x in (-.40, .40):                                                   # il pergolato
        Tu(c, [(x, y - .24, 0), (x, y - .24, .46)], .020, "noce", 6)
    Tu(c, [(-.46, y - .24, .47), (.46, y - .24, .47)], .020, "noce_3", 6)
    for i in range(7):
        x = -.42 + .14 * i
        Tu(c, [(x, y, .50), (x, y - .29, .48)], .014, "noce_3", 5, False)
    rnd = random.Random(2)
    for i in range(15):
        x, yy = -.43 + .0615 * i, y - .05 - .19 * rnd.random()
        r = .060 + .02 * rnd.random()
        E(c, x, yy, .515, r, r, .035, ("pino_3", "pino", "prato_2")[i % 3], seg=7, an=5, cont=False)
    for x, yy in ((-.30, y - .22), (.10, y - .27), (.31, y - .20)):
        for dz in (0, .04, .075):
            E(c, x, yy, .46 - dz, .032 - dz * .18, .03, .026, "rosso_scuro", seg=6, an=4, cont=False)
    for x, yy in ((-.42, -.34), (.0, -.46), (.42, -.34)):
        tavolino(c, x, yy)
    _insegna(c, 0, .12, 1.06, .20, "pranzo")
    return c


def _pino(c, x, y, h=.85, k=1.0, seme=1, M=I4):
    """Pino da ombrello: tronco storto e chioma larga e piatta."""
    rnd = random.Random(seme)
    dx = .10 * (1 if seme % 2 else -1)
    stoffa(c, [(x, y, 0), (x + dx * .6, y, h * .5), (x + dx, y, h)], [.050 * k, .038 * k, .034 * k], ["noce"], 1, 6, 3, M=M)
    for s in (-1, 1):
        Tu(c, [(x + dx * .8, y, h * .72), (x + dx + s * .17 * k, y, h + .02)], .020 * k, "noce", 5, False, M)
    for i in range(6):
        a = 1.047 * i + seme
        q = .25 * k
        E(c, x + dx + q * math.cos(a), y + q * .7 * math.sin(a), h + .05 + .02 * rnd.random(), .20 * k, .17 * k, .095 * k, ("pino", "pino_2", "pino")[i % 3], seg=8, an=5, M=M)
    E(c, x + dx, y, h + .12 * k, .27 * k, .22 * k, .11 * k, "pino_3", seg=9, an=6, M=M)


SEDILE = .17                                                                  # a che altezza ci si sdraia sulle panchine


def _panca(c, x, y, M=I4):
    G = M @ T((x, y, 0))
    for s in (-1, 1):
        B(c, s * .27, 0, .075, .045, .17, .15, "ardesia_3", .006, M=G)
        Tu(c, [(s * .27, .085, .12), (s * .27, .135, .33)], .018, "ardesia_3", 5, M=G)
    for i in range(3):
        B(c, 0, -.065 + .065 * i, .158, .70, .055, .024, ("asse", "asse_3", "asse")[i], .004, M=G)
    for i in range(2):
        B(c, 0, .112 + .018 * i, .235 + .070 * i, .70, .022, .055, ("asse_3", "asse")[i], .004, R=Rx(-14), M=G)


PANCHE = [(-.36, -.34), (.38, -.34), (.02, .02)]                              # tre panchine, rispetto al centro del luogo


def panchine():
    """Le panchine sotto i pini: dove si dorme, di pomeriggio e di notte."""
    c = Costruttore()
    lastra(c, [(x * (1 + .05 * math.sin(7 * i)), y) for i, (x, y) in enumerate(ellisse(.88, .74, 20, x=0, z=-.05))], -.004, .016, "prato")
    lastra(c, ellisse(.55, .42, 14, x=.08, z=-.02), .010, .006, "prato_2")
    for x, y in PANCHE:
        _panca(c, x, y)
    _pino(c, -.66, .20, .90, 1.0, 1)
    _pino(c, .10, .46, 1.0, 1.08, 2)
    _pino(c, .60, .26, .84, .90, 3)
    for x, y in ((-.80, -.20), (.02, -.56), (.58, -.56), (-.62, -.58)):
        for dx, dz in ((-.03, .04), (0, .07), (.03, .045)):
            Tu(c, [(x, y, .01), (x + dx, y, dz + .01)], .010, "pino_3", 4, False)
    return c


def chiosco():
    """Il chiosco dei gelati, limone, con un cono gigante in cima."""
    c = Costruttore()
    To(c, [(0, .27), (.04, .27), (.05, .25)], "pietra_2", 12)
    To(c, [(.04, .235), (.27, .235)], lambda j, i: ("limone", "limone_chiaro")[i % 2], 16)
    To(c, [(.26, .275), (.30, .275), (.305, .26)], "calce", 16)
    To(c, [(.30, .17), (.50, .17)], "ardesia_scura", 12, cont=False)
    for i in range(6):
        a = rad(30 + 60 * i)
        Tu(c, [(.225 * math.cos(a), .225 * math.sin(a), .29), (.225 * math.cos(a), .225 * math.sin(a), .52)], .016, "calce", 5)
    for i, col in enumerate(("fragola", "pistacchio", "calce", "limone")):  # le vaschette
        E(c, -.12 + .08 * i, -.235 + .03 * abs(i - 1.5) ** 2 * .6, .315, .036, .032, .028, col, seg=8, an=5, cont=False)
    To(c, [(.475, .335), (.500, .345), (.640, .10), (.655, 0)], lambda j, i: ("limone", "calce")[i % 2] if j else "limone_2", 16)
    for i in range(16):
        a = rad(360 / 16 * (i + .0) + 11.25)
        E(c, .338 * math.cos(a), .338 * math.sin(a), .472, .060, .030, .036, ("calce", "limone")[(i + 1) % 2], R=Rz(math.degrees(a) + 90), seg=7, an=5, cont=False)
    G = T((0, -.02, .64)) @ Rx(-16) @ Sc(.88, .88, .88)
    To(c, [(0, .030), (.06, .050), (.25, .115)], "cialda", 10, G)
    for z, r in ((.10, .066), (.17, .090)):
        An(c, 0, 0, z, r, .009, "cialda_2", 10, 4, cont=False, M=G, R0=Rx(90))
    E(c, 0, 0, .30, .150, .145, .115, "pistacchio", seg=12, an=8, M=G)
    E(c, .01, 0, .44, .120, .115, .105, "fragola", seg=12, an=8, M=G)
    E(c, .02, -.01, .55, .038, .038, .038, "rosso", seg=8, an=6, M=G)
    # un banchetto davanti, di lato
    To(c, [(0, .045), (.02, .045), (.03, .018), (.13, .018)], "ardesia_3", 8, T((.38, -.10, 0)))
    To(c, [(.13, .075), (.16, .075), (.17, .065)], "rosso", 12, T((.38, -.10, 0)))
    return c


MOLO = (.98, .20)                                                             # mezza larghezza e mezza profondità del pontile


def molo():
    """Il pontile di legno: dove si passeggia. La passerella in alto lo unisce alla banchina."""
    c = Costruttore()
    a, b = MOLO
    for x in (-a + .05, -.34, .34, a - .05):
        for y in (-b + .02, b - .04):
            Tu(c, [(x, y, ACQUA - .10), (x, y, .085)], .034, "noce_2", 7)
            To(c, [(.080, .038), (.100, .038), (.108, .02)], "calce_2", 7, T((x, y, 0)), cont=False)
    n = 15
    for i in range(n):
        B(c, -a + 2 * a / n * (i + .5), 0, -.012, 2 * a / n - .010, 2 * b, .040, ("asse", "asse_2", "asse_3")[(i * 2) % 3], .005, cont=False)
    c.aggiungi(*scatola(2 * a - .006, 2 * b - .02, .034), mat("noce"), M=T((0, 0, -.018)))
    for i in range(5):
        B(c, 0, b + .035 + .066 * i, -.006, .44, .058, .036, ("asse_3", "asse", "asse_2")[i % 3], .004, cont=False)
    c.aggiungi(*scatola(.43, .33, .030), mat("noce"), M=T((0, b + .165, -.014)))
    for x in (-.64, .64):                                                   # bitte col cavo arrotolato
        To(c, [(.0, .040), (.05, .032), (.065, .048), (.085, .045), (.09, .02)], "ardesia_scura", 9, T((x, -b + .07, .005)))
    for r in (.050, .034):
        An(c, 0, 0, 0, r, .011, "sabbia_2", 12, 4, cont=False, M=T((.80, .08, .018)), R0=Rx(90))
    return c


def barca():
    """Barca rossa da pesca, lunga circa 0,8, vista galleggiare. Origine al centro, sul pelo dell'acqua."""
    c = Costruttore()
    n, A_, B_, C_ = 9, [], [], []
    for i in range(n):
        t = -1 + 2 * i / (n - 1)
        q = math.cos(t * 1.28) ** .72 if t < 0 else math.cos(t * 1.50) ** .85
        x, z = .40 * t, .10 + .055 * t * t
        A_.append((x, .155 * q, z)), B_.append((x * .84, .095 * q, -.03)), C_.append((x * .92, .125 * q, z - .012))
    for s in (-1, 1):
        f = lambda P: [(x, s * y, z) for x, y, z in P]
        v = f(A_) + f(B_)
        fa = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
        c.aggiungi(v, fa if s < 0 else [list(reversed(q)) for q in fa], mat("rosso"))
        v = f(C_) + [(x, s * y * .8, .03) for x, y, _ in B_]
        c.aggiungi(v, [list(reversed(q)) for q in fa] if s < 0 else fa, mat("noce_3"), contorno=False)
        Tu(c, f(A_), .027, "rosso", 6)
        Tu(c, [(x * .97, y * .88, z + .018) for x, y, z in f(A_)], .012, "calce", 4, False)
        Tu(c, [(x * .95, s * y * 1.09, z * .45 + .01) for x, y, z in A_[1:-1]], .010, "calce", 4, False)
    lastra(c, [(x, -y * .8) for x, y, _ in B_] + [(x, y * .8) for x, y, _ in reversed(B_)], .022, .010, "asse", False)
    for x in (-.16, .08):
        B(c, x, 0, .085, .075, .245, .020, "asse_3", .004)
    Tu(c, [(-.30, .05, .15), (.10, -.19, .13), (.26, -.28, .10)], .012, "asse_3", 5)
    E(c, .28, -.30, .095, .060, .030, .012, "asse", R=Rz(-30), seg=8, an=5)
    return c


def piazzetta():
    """La piazzetta tonda con la pedana da ballo: dove si balla e si fa la foto."""
    c = Costruttore()
    for i, (r, col) in enumerate(((.64, "pietra_2"), (.61, "selciato"), (.50, "selciato_2"))):
        lastra(c, ellisse(r, r * .92, 32), -.002 + .005 * i, .012, col, False)
    for i in range(20):                                                     # raggi del selciato
        a = rad(18 * i)
        Tu(c, [(.52 * math.cos(a), .48 * math.sin(a), .012), (.61 * math.cos(a), .56 * math.sin(a), .012)], .009, "pietra_2", 4, False)
    To(c, [(0, .46), (.045, .46), (.055, .445)], "noce", 24, Sc(1, .90, 1))
    for i in range(9):                                                      # assi della pedana
        x0, x1 = -.44 + .88 / 9 * i + .004, -.44 + .88 / 9 * (i + 1) - .004
        P = [(x, s * .385 * math.sqrt(max(0, 1 - (x / .445) ** 2))) for s in (-1, 1) for x in ((x0, x1) if s < 0 else (x1, x0))]
        lastra(c, P, .052, .010, ("asse", "asse_3", "asse_2")[(i * 2) % 3], False)
    return c


QUOTA = {"piazzetta": .062}                                                   # quanto è alto il pavimento dei luoghi


def lampione(acceso=False, h=.62):
    """Lampione da lungomare; spento di giorno, acceso la sera."""
    c = Costruttore()
    To(c, [(0, .050), (.03, .050), (.06, .024), (h - .10, .017), (h - .09, .034), (h - .07, .034)], "ardesia_3", 8)
    To(c, [(h - .07, .034), (h + .045, .056)], luminoso("oro", 2.2) if acceso else "schiuma", 8)
    To(c, [(h + .045, .072), (h + .060, .072), (h + .10, .020), (h + .125, .012)], "ardesia_scura", 8)
    if acceso:
        E(c, 0, 0, h - .01, .125, .125, .125, velato("oro", .22, .9), seg=12, an=8, cont=False)
    return c


def lenza(larga=.90):
    """Panni stesi fra due pali. Niente pigiami: il viola vuol dire un'altra cosa."""
    c = Costruttore()
    L = larga / 2
    for s in (-1, 1):
        Tu(c, [(s * L, 0, 0), (s * L, 0, .60)], .018, "noce", 6)
        Tu(c, [(s * L - .05, 0, .56), (s * L + .05, 0, .56)], .014, "noce", 5)
    z = lambda x: .575 - .05 * math.cos(math.pi * x / larga)
    Tu(c, [(-L + larga * i / 10, 0, z(-L + larga * i / 10)) for i in range(11)], .007, "ardesia_3", 4, False)
    maglia = [(-.07, 0), (.07, 0), (.12, -.05), (.095, -.085), (.065, -.06), (.065, -.19), (-.065, -.19), (-.065, -.06), (-.095, -.085), (-.12, -.05)]
    calzoni = [(-.065, 0), (.065, 0), (.075, -.21), (.015, -.21), (0, -.07), (-.015, -.21), (-.075, -.21)]
    telo = [(-.085, 0), (.085, 0), (.080, -.15), (.03, -.165), (-.03, -.15), (-.085, -.165)]
    u = larga / .9
    for x, P, col in ((-.30, maglia, "rosso_2"), (-.07, telo, "calce"), (.12, calzoni, "celeste"), (.31, telo, "limone")):
        pannello(c, P, .008, .014, col, M=T((x * u, 0, z(x * u))) @ Ry(3 * (1 if x > 0 else -1)))
        for s in (-1, 1):
            B(c, (x * u) + s * .05, -.012, z(x * u) + .006, .014, .020, .036, "noce_3", .001, cont=False)
    return c


# --- sei cose da posare nei luoghi -----------------------------------------
OGGETTI = ["brioche", "sedia", "cuscino", "giornale", "grammofono", "lampada"]


def oggetto_posato(nome):
    """Oggetti larghi 0,3-0,45 (nella scala del porto), origine alla base."""
    c = Costruttore()
    if nome == "brioche":
        To(c, [(0, .10), (.012, .12), (.030, .185), (.038, .18), (.024, .10)], "celeste", 18)
        _brioche(c, T((0, -.02, .030)), .95)
    elif nome == "sedia":                                                   # sedia impagliata da trattoria
        for sx in (-1, 1):
            Tu(c, [(sx * .095, -.085, 0), (sx * .090, -.080, .19)], .016, "persiana", 6)
            Tu(c, [(sx * .095, .095, 0), (sx * .090, .085, .19), (sx * .092, .120, .42)], .016, "persiana", 6)
        B(c, 0, 0, .20, .225, .215, .030, "paglia", .008)
        for z in (.28, .375):
            B(c, 0, .100 + (z - .19) * .12, z, .19, .018, .045, "persiana_2", .004, R=Rx(-8))
        Tu(c, [(-.09, -.08, .09), (.09, -.08, .09)], .010, "persiana", 5, False)
    elif nome == "cuscino":
        E(c, 0, 0, .065, .185, .125, .068, "rosa", seg=14, an=8)
        for s in (-1, 1):
            for t in (-1, 1):
                E(c, s * .145, t * .088, .060, .045, .036, .026, "rosa_2", R=Rz(s * t * 35), seg=7, an=5)
        for x in (-.07, .0, .07):
            stoffa(c, [(x, -.112, .070), (x, -.060, .125), (x, .0, .137), (x, .06, .125)], [.010, .014, .014, .010], ["rosso_2"], 1, 5, 3, cont=False)
    elif nome == "giornale":
        for s in (-1, 1):
            G = T((0, 0, .012)) @ Ry(-s * 9)
            lastra(c, ret(0, .17, -.115, .115) if s > 0 else ret(-.17, 0, -.115, .115), 0, .016, "calce", True, G)
            B(c, s * .085, .078, .018, .12, .030, .006, "ardesia_3", .001, cont=False, M=G)
            for i in range(4):
                B(c, s * (.052 if i < 3 else .085), .030 - .034 * i, .018, .052 if i < 3 else .12, .012, .005, "pietra", .001, cont=False, M=G)
            B(c, s * .122, -.004, .018, .055, .075, .005, "acqua" if s > 0 else "rosa", .001, cont=False, M=G)
    elif nome == "grammofono":
        B(c, 0, 0, .060, .25, .23, .12, "noce", .012)
        B(c, 0, 0, .012, .28, .26, .024, "noce_2", .006)
        To(c, [(.120, .105), (.134, .105), (.138, .10)], "ardesia_scura", 18)
        To(c, [(.138, .038), (.142, .036)], "limone", 12, cont=False)
        P, r = liscia([(.02, .10, .14), (.03, .13, .28), (.03, .06, .37), (.02, -.04, .38)], [.020, .022, .034, .060], 3)
        Tu(c, P, r, "rosso_scuro", 8)
        To(c, [(0, .050), (.05, .075), (.10, .125), (.125, .180), (.120, .172), (.085, .10), (.05, .05), (.045, 0)], lambda j, i: ("rosso", "rosso_2")[i % 2] if j < 4 else "rosso_scuro", 12, T((.02, -.02, .385)) @ Rx(68))
        Tu(c, [(.125, 0, .06), (.175, 0, .06), (.175, -.04, .10)], .011, "ardesia", 5)
    else:                                                                   # lampada a olio da comodino, accesa
        To(c, [(0, .085), (.02, .085), (.035, .040), (.06, .030)], "ardesia_3", 12)
        To(c, [(.05, .030), (.075, .075), (.115, .080), (.145, .040), (.16, .034)], "rosso", 12)
        To(c, [(.16, .042), (.215, .070), (.27, .062), (.33, .034)], luminoso("oro", 1.1), 12)
        To(c, [(.33, .040), (.345, .040), (.35, .03)], "ardesia_3", 10)
        Tu(c, [(.080, 0, .10), (.120, 0, .12), (.105, 0, .065), (.082, 0, .075)], .010, "ardesia_3", 5)
    return c


# --- il terreno e tutto il porto messo insieme -----------------------------
LUOGHI = {   # centro di ogni luogo (x, y); nel disegno verticale il quadrante sta sotto, in quello orizzontale a sinistra
    "verticale": {"panchine": (-1.02, 3.36), "botteghe": (.16, 3.52), "trattoria": (1.27, 3.34), "forno": (-1.30, 2.02), "piazzetta": (.06, 1.94), "chiosco": (1.32, 1.80), "molo": (.0, .66)},
}
SPOSTA = 1.47                                                                 # in orizzontale il paese sta a destra del quadrante
LUOGHI["orizzontale"] = {k: (SPOSTA + x * .95, y * .97 + .05) for k, (x, y) in LUOGHI["verticale"].items()}
RIVA = {
    "verticale": [(-2.6, .40), (-1.95, .55), (-1.60, .98), (-1.10, 1.15), (-.40, 1.17), (.45, 1.17), (1.02, 1.12), (1.48, .92), (1.88, .48), (2.6, .30)],
    "orizzontale": [(-3.9, -.2), (-2.6, .10), (-1.2, .55), (-.35, .98), (.25, 1.17), (1.1, 1.19), (2.0, 1.19), (2.55, 1.12), (3.0, .92), (3.35, .48), (4.1, .25)],
}
_POSTI = {   # i quattro punti dove ci si ferma, rispetto al centro del luogo: i primi due affiancati davanti
    "forno": [(-.24, -.52), (.22, -.52), (.48, -.34), (-.02, -.72)], "botteghe": [(-.26, -.50), (.22, -.50), (-.02, -.68), (.50, -.58)],
    "trattoria": [(-.22, -.52), (.22, -.52), (-.44, -.62), (.44, -.62)], "chiosco": [(-.24, -.42), (.20, -.42), (-.44, -.18), (-.02, -.60)],
    "molo": [(-.28, .02), (.28, .02), (-.72, .02), (.72, .02)], "piazzetta": [(-.21, -.06), (.21, -.06), (.0, .18), (.0, -.26)], "panchine": PANCHE + [(.02, -.62)],
}


def posti(verso, nome):
    """I quattro punti (x, y, z) dove si fermano le persone in un luogo. Sulle prime tre panchine ci si sdraia."""
    x, y = LUOGHI[verso][nome]
    return [Vector((x + a, y + b, SEDILE if nome == "panchine" and i < 3 else QUOTA.get(nome, .012))) for i, (a, b) in enumerate(_POSTI[nome])]


def posti_foto(verso):
    """Otto posti in due file per la foto dell'ora sbagliata, in piazzetta."""
    x, y = LUOGHI[verso]["piazzetta"]
    return [Vector((x + (i - 1.5) * .42, y + .26, .0)) for i in range(4)] + [Vector((x + (i - 1.5) * .42, y - .30, .0)) for i in range(4)]


def terreno(verso="verticale"):
    """L'acqua, la banchina, la sabbia e le strade. In verticale è largo 4,4, in orizzontale 7,4."""
    c = Costruttore()
    x0, x1, y0, y1 = (-2.2, 2.2, -2.2, 5.1) if verso == "verticale" else (-3.7, 3.7, -2.2, 5.1)
    rnd = random.Random(12)
    lastra(c, ret(x0, x1, y0, y1), ACQUA - .05, .05, "acqua", False)
    riva, _ = liscia([(x, y, 0) for x, y in RIVA[verso]], [0] * len(RIVA[verso]), 5)
    riva = [(max(x0, min(x1, p.x)), p.y) for p in riva]
    riva = [p for i, p in enumerate(riva) if i == 0 or p != riva[i - 1]]
    poli = riva + [(x1, y1), (x0, y1)]
    for d, col, z in ((.20, "acqua_3", ACQUA + .002), (.085, "schiuma", ACQUA + .006)):   # la risacca
        lastra(c, [(x, y - d * (1 + .25 * math.sin(i * 1.7))) for i, (x, y) in enumerate(riva)] + [(x1, 2), (x0, 2)], z, .003, col, False)
    lastra(c, poli, ACQUA, -ACQUA - .005, "pietra", False)
    lastra(c, [(x, y + .03) for x, y in riva] + [(x1, y1), (x0, y1)], -.02, .022, "pietra_2", False)
    lastra(c, [(x, y + .11) for x, y in riva] + [(x1, y1), (x0, y1)], -.01, .016, "sabbia", False)
    L = LUOGHI[verso]
    px, py = L["piazzetta"]

    def strada(pti, r, col="sabbia_3", z=.0065):
        P, rr = liscia([(x, y, 0) for x, y in pti], [r] * len(pti), 6)
        sx, dx = [], []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            n = Vector((-t.y, t.x, 0))
            sx.append(tuple((p + n * r)[:2])), dx.append(tuple((p - n * r)[:2]))
        lastra(c, sx + list(reversed(dx)), z, .003, col, False)
    strade = [[(px, py + .5), (px + .02, py + .9), (L["botteghe"][0], L["botteghe"][1] - .3)], [(px, 1.3), (px - .03, py - .4)],
              [(px - .5, py), (L["forno"][0] + .5, L["forno"][1] - .45), (L["forno"][0], L["forno"][1] - .5)], [(px + .5, py), (L["chiosco"][0] - .3, L["chiosco"][1] - .25), (L["chiosco"][0], L["chiosco"][1] - .4)],
              [(L["panchine"][0] + .3, L["panchine"][1] - .75), (px - .6, py + .95), (px, py + .97), (L["trattoria"][0] - .5, L["trattoria"][1] - .45), (L["trattoria"][0] + .2, L["trattoria"][1] - .5)]]
    for i, s in enumerate(strade):
        strada(s, .17, z=.0065 + .0007 * i)
    for _ in range(46):                                                     # sassolini e lastre sparse, chiari
        x, y = rnd.uniform(x0, x1), rnd.uniform(1.4, 3.3)
        lastra(c, ellisse(rnd.uniform(.02, .045), rnd.uniform(.012, .025), 6, x=x, z=y), .0095, .002, rnd.choice(("sabbia_2", "selciato")), False)
    for _ in range(40 if verso == "verticale" else 70):                     # ondine
        x, y = rnd.uniform(x0 + .2, x1 - .2), rnd.uniform(-1.6, 1.0)
        k = rnd.uniform(.05, .10)
        if y < min(q[1] for q in riva if abs(q[0] - x) < .45) - .22:
            Tu(c, [(x - k, y, ACQUA), (x - k * .5, y + .022, ACQUA), (x, y, ACQUA), (x + k * .5, y + .022, ACQUA), (x + k, y, ACQUA)], .009, rnd.choice(("acqua_3", "acqua_2")), 4, False)
    return c


def porto(verso="verticale", acceso=False):
    """Tutto il porto senza nessuno: lista di (nome, Costruttore, Matrix). acceso=True: lampioni e finestre di notte."""
    L = LUOGHI[verso]
    o = verso == "orizzontale"
    sx = lambda x: SPOSTA + x * .95 if o else x
    out = [("terreno-" + verso, terreno(verso), I4)]
    for nome, f in (("panchine", panchine), ("botteghe", botteghe), ("trattoria", trattoria), ("forno", forno), ("piazzetta", piazzetta), ("chiosco", chiosco), ("molo", molo)):
        out.append((nome, f(), T((*L[nome], 0))))
    case = [(2, -.66, 4.32, 1.0), (3, .02, 4.42, 1.0), (1, .78, 4.40, 1.0), (3, 1.58, 4.36, 1.05), (1, -1.50, 4.62, 1.0)]
    if o:
        case += [(2, -2.35, 4.20, 1.0), (3, -3.1, 4.35, 1.05), (1, -3.9, 4.25, 1.0), (1, -2.45, 3.05, 1.0), (2, -3.15, 2.95, 1.0), (3, -3.85, 3.0, 1.0), (3, 2.02, 4.4, 1.0)]
    for n, x, y, k in case:
        out.append(("casa-%d" % n, casa(n, acceso), T((sx(x), y, 0)) @ Sc(k, k, k)))
    for x, y in ((-.40, 1.36), (.75, 1.24), (-.36, 2.86), (.74, 2.74)):
        out.append(("lampione-acceso" if acceso else "lampione-spento", lampione(acceso), T((sx(x), y, 0))))
    out.append(("lenza", lenza(), T((sx(-.58), 3.92, .30))))
    out.append(("barca", barca(), T((sx(-1.36), .36, ACQUA + .02)) @ Rz(-24)))
    out.append(("barca", barca(), T((sx(1.36), .32, ACQUA + .02)) @ Rz(200)))
    return out


def catalogo_porto():
    out = {n: (f, 50) for n, f in (("forno", forno), ("botteghe", botteghe), ("trattoria", trattoria), ("panchine", panchine), ("chiosco", chiosco), ("molo", molo), ("piazzetta", piazzetta), ("barca", barca))}
    for i in (1, 2, 3):
        out["casa-%d" % i] = (lambda i=i: casa(i), 50)
    out["lenza"], out["lampione-spento"], out["lampione-acceso"] = (lenza, 30), (lampione, 30), (lambda: lampione(True), 30)
    for v in ("verticale", "orizzontale"):
        out["terreno-" + v] = (lambda v=v: terreno(v), 50)
    out.update({n: (lambda n=n: oggetto_posato(n), 32) for n in OGGETTI})
    return out


# ---------------------------------------------------------------------------
# Cataloghi: nome del file .glb -> (funzione, gradi da cui si guarda nelle prove e in modelli.png)
# ---------------------------------------------------------------------------
def cataloghi():
    G = 22
    out = {"quadrante": (quadrante, 4), "lancetta": (lancetta, 4), "solino": (solino, 4), "ingranaggio-grande": (lambda: ingranaggio(True), 4),
           "ingranaggio-piccolo": (lambda: ingranaggio(False), 4), "orologiaio": (orologiaio, 12), "torre": (torre, 20)}
    for p in POSE:
        out["corpo-" + p] = (lambda p=p: corpo(p), G)
    out["corpo-gatto"] = (lambda: corpo("fermo", "blu", True), G)
    for n in ABITANTI:
        out["testa-" + n] = (lambda n=n: testa(n), G)
    for f in FACCE:
        out["faccia-" + f] = (lambda f=f: faccia(f), G)
    for o in ORE:
        out["costume-" + o] = (lambda o=o: costume(o, "balla1" if o == "ballo" else "fermo"), G)
    for o in ORE:
        out["orologino-" + o] = (lambda o=o: orologino(o), G)
    out.update(catalogo_porto())
    # composti, solo per le prove con --foglio (il nome comincia con «=»)
    for n in ABITANTI:
        out["=" + n] = (lambda n=n: abitante(n), G)
    for i, o in enumerate(ORE):
        out["=ora-" + o] = (lambda o=o, i=i: abitante(list(ABITANTI)[i], o, "balla1" if o == "ballo" else "fermo"), G)
        out["=gia-" + o] = (lambda o=o, i=i: abitante(list(ABITANTI)[(i + 5) % 12], o, "sdraiato", "dorme"), 40)
    for f in FACCE:
        out["=fac-" + f] = (lambda f=f: abitante("gemello-rosso", None, "fermo", f), G)
    return out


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
    sc.render.resolution_percentage = SCALA_RENDER
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


def _luci(forza=1.0, tinta="#FFF0D8"):
    luce("principale", 2.7 * forza, tinta, direzione=(0.62, 0.62, -0.85), ang=5)
    luce("riempimento", 0.5 * forza, "#D5ECF5", direzione=(-0.7, 0.7, -0.35), ang=35)


def foglio_prova(nomi, colonne=None):
    """Solo i modelli chiesti, grandi, per guardarli da vicino."""
    sc = svuota_scena()
    mondo(sc, "#E8EDF6", 0.62)
    bg = Costruttore()
    pannello(bg, ret(-60, 60, -60, 60), 9, .1, luminoso_colore("#C9D3D3"), False)
    oggetto(bg.mesh("vetrina")).visible_shadow = False
    cat = cataloghi()
    fuori = []
    for n in nomi:
        trovati = [k for k in cat if k == n] or [k for k in cat if k.startswith(n)]
        for k in trovati:
            f, vista = cat[k]
            c = pronto(f())
            P = [Rx(vista) @ Vector(p) for p in c.v]
            fuori.append((k, c, vista, min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P)))
    n = len(fuori)
    col = colonne or max(1, math.ceil(math.sqrt(n)))
    lato = max(max(f[4] - f[3], f[6] - f[5]) for f in fuori) * 1.08
    righe = math.ceil(n / col)
    for i, (k, c, vista, x0, x1, z0, z1) in enumerate(fuori):
        cx, cz = (i % col + .5) * lato, (righe - 1 - i // col + .5) * lato
        oggetto(c.mesh(k), T((cx - (x0 + x1) / 2, 0, cz - (z0 + z1) / 2)) @ Rx(vista))
    _luci()
    W, Hh = col * lato, righe * lato
    camera(sc, (W / 2, -60, Hh / 2), (W / 2, 0, Hh / 2), orto=max(W, Hh))
    r = 1100 / max(W, Hh)
    sc.render.resolution_percentage = 100
    rendi(sc, os.path.join(USCITA, "foglio.png"), round(W * r), round(Hh * r))


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli, ognuno visto più o meno come nel gioco
# ---------------------------------------------------------------------------
def orologio_completo(ora="notte", vera="gelato", angolo=None):
    """Quadrante, lancetta e solino montati: lista di (Costruttore, Matrix) con l'origine nella base del quadrante."""
    C = T((0, 0, 1.5))
    v = rad(gradi(vera))
    return [(quadrante(), I4), (lancetta(), C @ T((0, -.16, 0)) @ Ry(gradi(ora) if angolo is None else angolo)),
            (solino(), C @ T((RAGGIO_SOLINO * math.sin(v), -.15, RAGGIO_SOLINO * math.cos(v))))]


def _insieme(pezzi):
    """Una lista di (Costruttore, Matrix) fusa in uno solo, già contornato."""
    c = Costruttore()
    for q, M in pezzi:
        c.unisci(pronto(q), M)
    c.contornato = True
    return c


def render_modelli():
    sc = svuota_scena()
    mondo(sc, "#E8EDF6", 0.62)
    L = 11.2
    bg = Costruttore()
    pannello(bg, ret(-30, 45, -30, 45), 9, .1, luminoso_colore("#C9D3D3"), False)
    oggetto(bg.mesh("vetrina")).visible_shadow = False

    def riga(z, pezzi, x0=.18, x1=L - .18):
        """Mette in fila i pezzi (Costruttore, scala, gradi di vista) con gli spazi uguali; z è la base della riga.
        Una pila [(pezzo, scala, gradi), ...] sta in una colonna sola, dal basso in alto."""
        conti = []
        for voce in pezzi:
            pila = voce if isinstance(voce, list) else [voce]
            col = []
            for q, k, vista in pila:
                pronto(q)
                P = [Rx(vista) @ Vector(p) * k for p in q.v]
                col.append((q, k, vista, min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P)))
            conti.append((col, max(u[4] - u[3] for u in col)))
        vuoto = (x1 - x0 - sum(w for _, w in conti)) / max(1, len(conti) - 1)
        alta = max(sum(u[6] - u[5] for u in col) + .12 * (len(col) - 1) for col, _ in conti)
        print("riga a %.2f: spazio %.3f, arriva a %.2f" % (z, vuoto, z + alta))
        x = x0
        for col, w in conti:
            zz = z
            for q, k, vista, a, b, u, v in col:
                oggetto(q.mesh("m"), T((x + w / 2 - (a + b) / 2, 0, zz - u)) @ Rx(vista) @ Sc(k, k, k))
                zz += v - u + .12
            x += w + vuoto

    G = 22
    nomi = list(ABITANTI)
    # 1. il porto nei due versi, l'orologio, l'orologiaio
    riga(8.62, [(_insieme([(c, M) for _, c, M in porto("verticale")]), .40, 50), (_insieme([(c, M) for _, c, M in porto("orizzontale", True)]), .40, 50),
                (_insieme(orologio_completo()), .76, 4), [(ingranaggio(True), .8, 4), (ingranaggio(False), .8, 4), (solino(), 1.1, 4)], (lancetta(), 1.25, 4), [(torre(3.9, 1.1), .36, 20), (orologiaio(), .92, 12)]])
    # 2. gli abitanti
    riga(7.28, [(abitante(n, None, "fermo", ("convinto", "su", "scuote")[i % 3]), 1.0, G) for i, n in enumerate(nomi)])
    # 3. le ore addosso, i versi e i passi
    chi = ["postino", "pescatore", "dottore", "berto", "gemello-rosso", "sagrestano", "ines", "nonna"]
    versi = []
    for posa, v, n in (("passo1", "fianco", "maestra"), ("passo2", "fianco", "maestra"), ("passo1", "schiena", "maestra"), ("balla2", "fronte", "gelataia")):
        q = abitante(n, None if n == "maestra" else "ballo", posa)
        versi.append((q.trasforma(VERSI[v]), 1.0, G))
    riga(5.92, [(abitante(n, o, "balla1" if o == "ballo" else "fermo"), 1.0, G) for n, o in zip(chi, ORE)] + versi)
    # 4. i costumi da soli, chi dorme
    riga(4.86, [(costume(o, "balla1" if o == "ballo" else "fermo"), .80, G) for o in ORE] + [(abitante("gatto", "siesta", "sdraiato", "dorme"), .9, 40), (abitante("berto", "notte", "sdraiato", "dorme"), .9, 40)])
    # 5. orologini e oggetti
    riga(4.06, [(orologino(o), 1.15, G) for o in ORE] + [(oggetto_posato(n), 1.25, 30) for n in OGGETTI])
    # 6. i sette luoghi
    riga(1.64, [(forno(), 1.50, 50), (botteghe(), 1.50, 50), (trattoria(), 1.44, 50), (panchine(), 1.20, 50), (chiosco(), 1.6, 50)])
    riga(.17, [(molo(), 1.15, 50), (piazzetta(), 1.10, 50), (barca(), 1.2, 50)] + [(casa(i), 1.2, 50) for i in (1, 2, 3)] + [(lenza(), 1.2, 30), (lampione(), 1.5, 30), (lampione(True), 1.5, 30)])
    _luci()
    camera(sc, (L / 2, -60, L / 2), (L / 2, 0, L / 2), orto=L)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco
# ---------------------------------------------------------------------------
# Il porto comincia PORTO_SU sopra il bordo basso dello schermo; il quadrante ha il centro in QUADRO (dal centro dello schermo) e questa scala
IMPAGINA = {"verticale": dict(w=3.6, h=6.4, porto=(0, 2.62), quadro=(0, 1.44), k=.93), "orizzontale": dict(w=6.4, h=3.6, porto=(0, -.06), quadro=(-1.64, 1.72), k=1.0)}


def schermo(verso, sx, sy, su=0.0):
    """Dal punto dello schermo (sx dal centro, sy dal bordo basso) al punto del suolo che si vede lì, avvicinato di su alla camera."""
    a = rad(ELEV)
    giu = sy - IMPAGINA[verso]["porto"][1]
    return Vector((sx, giu / math.sin(a), 0)) + Vector((0, -math.cos(a), math.sin(a))) * su


def sullo_schermo(verso, p):
    """Il contrario: dove si vede un punto del mondo."""
    a = rad(ELEV)
    return p.x, p.y * math.sin(a) + p.z * math.cos(a) + IMPAGINA[verso]["porto"][1]


def render_scena(verso="verticale", file="scena.png"):
    """Ore di Gelato (il solino), ma la lancetta dice Notte. Berto passeggia sul molo e sta alzando gli occhi: il raggio lo unisce
    alla torre, la linea tratteggiata dice che andrà a dormire sulla panchina. In piazzetta Ines balla accanto al dottore che pranza."""
    sc = svuota_scena()
    mondo(sc, "#E4EEF6", 0.58)
    I = IMPAGINA[verso]

    def metti(c, M, ombra=True, contorno=True):
        ob = oggetto((pronto(c) if contorno else c).mesh("m"), M)
        ob.visible_shadow = ombra
        return ob

    for _, c, M in porto(verso):
        metti(c, M)

    def gente(nome, ora, luogo, i, posa="fermo", tipo="convinto", dx=0, dy=0, specchia=False):
        p = posti(verso, luogo)[i] + Vector((dx, dy, 0))
        R = (T((-.02, .02, .01)) @ Rx(-8)) if posa == "sdraiato" else IN_PIEDI
        M = T(p) @ R @ Sc(K_GENTE * (-1 if specchia else 1), K_GENTE, K_GENTE)
        metti(abitante(nome, ora, posa, tipo), M)
        return M

    gente("ines", "ballo", "piazzetta", 0, "balla2")
    gente("dottore", "pranzo", "piazzetta", 1)
    gente("postino", "colazione", "forno", 1)
    gente("gemello-rosso", "gelato", "chiosco", 1, dx=-.05)
    gente("nonna", "notte", "chiosco", 0, dx=-.05)
    gente("gatto", "siesta", "panchine", 0, "sdraiato", "dorme", dx=.05)
    B_ = gente("berto", "passeggio", "molo", 2, "fermo", "su")
    for nome, luogo, x, y, k in (("grammofono", "piazzetta", .50, -.38, .80), ("sedia", "trattoria", -.20, -.30, .9), ("sedia", "trattoria", .22, -.30, .9), ("cuscino", "panchine", PANCHE[1][0] + .22, PANCHE[1][1], .70), ("brioche", "forno", -.30, -.44, .8)):
        a, b = LUOGHI[verso][luogo]
        metti(oggetto_posato(nome), T((a + x, b + y, SEDILE if nome == "cuscino" else .012)) @ Sc(k, k, k))

    # l'orologio, davanti a tutto
    qx, qy = I["quadro"]
    k, su = I["k"], 1.75
    Q = T(schermo(verso, qx, qy, su)) @ DI_FRONTE @ Sc(k, k, k) @ T((0, 0, -1.5))
    for c, M in orologio_completo("notte", "gelato"):
        metti(c, Q @ M)
    if verso == "verticale":
        Q0 = T(schermo(verso, qx, qy, su)) @ DI_FRONTE                      # il piano del quadrante: il muro sta mezza unità più indietro
        metti(torre(3.9, 1.24), Q0 @ T((0, .58, -1.47)) @ Rx(12))
        for s in (-1, 1):
            metti(ingranaggio(s < 0), Q0 @ T((s * (1.38 if s < 0 else 1.44), .20, -1.02 if s < 0 else -1.08)) @ Ry(7) @ Sc(.86, .86, .86))

    # quello che nel gioco disegna il canvas: raggio, linea tratteggiata, destinazione, scintilla dell'incontro
    segni = Costruttore()
    F = lambda sx, sy, su_=2.2: T(schermo(verso, sx, sy, su_)) @ DI_FRONTE
    occhi_ = sullo_schermo(verso, B_ @ Vector((0, -.2, .78)))
    cima = (qx - .02, qy + 1.42 * k) if verso == "verticale" else (qx + 1.28 * k, qy - .62 * k)
    lato = 1 if cima[0] > occhi_[0] else -1                                  # il raggio parte dalla tempia, non copre la faccia
    a, b = schermo(verso, occhi_[0] + .17 * lato, occhi_[1] - .06, 2.1), schermo(verso, *cima, 2.1)
    Tu(segni, [a, b], [.012, .060], luminoso("ottone_2", .5), 6, False)
    Tu(segni, [a + Vector((0, 0, .03)), b + Vector((0, 0, .03))], [.006, .038], luminoso("avorio", 1.0), 6, False)
    E(segni, *b, .085, .085, .085, luminoso("avorio", 1.0), seg=10, an=7)
    meta = sullo_schermo(verso, posti(verso, "panchine")[1])
    P, _ = liscia([(occhi_[0] - .02, 0, occhi_[1] + .34), (occhi_[0] + .05, 0, occhi_[1] + .75), (meta[0] + .12, 0, meta[1] - .45), (meta[0] + .04, 0, meta[1] + .0)], [0] * 4, 24)
    lung = [0]
    for p, q in zip(P[:-1], P[1:]):
        lung.append(lung[-1] + (q - p).length)
    passo = .125
    for i in range(int(lung[-1] / passo)):
        tr = [p for p, l in zip(P, lung) if i * passo <= l <= i * passo + .075]
        if len(tr) > 1:
            Tu(segni, [schermo(verso, p.x, p.z, 1.9) for p in tr], .020, luminoso("calce", .9), 6)
    M = F(meta[0] + .02, meta[1] + .36)
    To(segni, [(0, .215), (.02, .215)], luminoso("viola_2", .3), 24, M @ Rx(90))
    To(segni, [(.02, .182), (.026, .18)], luminoso("avorio", .5), 24, M @ Rx(90), cont=False)
    segni.unisci(icona("notte", .30, cont=False), M @ T((0, -.03, 0)))
    metti(segni, I4, ombra=False)
    # la scintilla fra i due che vivono a ore diverse
    sx, sy = sullo_schermo(verso, Vector((*LUOGHI[verso]["piazzetta"], .0)))
    lampo = Costruttore()
    S = []
    for i in range(28):
        r, an = (1.0 if i % 2 == 0 else .78), 2 * math.pi * i / 28
        S.append((.62 * r * math.cos(an), .50 * r * math.sin(an)))
    G = T((LUOGHI[verso]["piazzetta"][0], LUOGHI[verso]["piazzetta"][1] + .22, .36)) @ DI_FRONTE
    pannello(lampo, S, 0, .012, luminoso_colore("#FFC93C"), False, G)
    pannello(lampo, [(x * .87, z * .87) for x, z in S], -.014, .012, luminoso_colore("#FFF3B8"), False, G)
    metti(lampo, I4, ombra=False)
    stelline = Costruttore()
    for x, z, r in ((.0, .80, .12), (-.20, .90, .065), (.21, .92, .075)):
        P = []
        for i in range(8):
            q, an = (r if i % 2 == 0 else r * .38), rad(45 * i + 90)
            P.append((q * math.cos(an), q * math.sin(an)))
        pannello(stelline, P, 0, .03, luminoso_colore("#FFD83F"), True, F(sx + x, sy + z, 1.4))
    metti(stelline, I4, ombra=False)

    _luci(1.0)
    g = schermo(verso, 0, I["h"] / 2)
    an = rad(ELEV)
    camera(sc, g + Vector((0, -30 * math.cos(an), 30 * math.sin(an))), g, orto=max(I["w"], I["h"]))
    w, h = (720, 1280) if verso == "verticale" else (1280, 720)
    rendi(sc, os.path.join(USCITA, file), w, h)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def esporta_tutto():
    rep = {}
    for nome, (f, _) in cataloghi().items():
        if nome.startswith("="):
            continue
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
    global USCITA, PROVA, CAMPIONI, THREAD, SCALA_RENDER
    a = sys.argv[1:]

    def valore(nome, base=None):
        return a[a.index(nome) + 1] if nome in a else base
    PROVA = "--prova" in a
    CAMPIONI = 16 if PROVA else 48
    SCALA_RENDER = int(valore("--scala", 50 if PROVA else 100))
    THREAD = int(valore("--thread", 2 if PROVA else 0))
    USCITA = valore("--uscita", QUI)
    solo = valore("--solo")
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if "--foglio" in a:
        foglio_prova(valore("--foglio").split(","))
        return
    if solo in (None, "modelli"):
        render_modelli()
    if solo == "scena-orizzontale":                                         # solo per prova: il telefono in orizzontale
        render_scena("orizzontale", "scena-orizzontale.png")
    if solo in (None, "scena"):
        render_scena()
    if solo == "glb" or (solo is None and not PROVA):
        esporta_tutto()


if __name__ == "__main__":
    main()
