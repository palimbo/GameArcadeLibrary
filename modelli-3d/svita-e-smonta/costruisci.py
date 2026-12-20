# -*- coding: utf-8 -*-
"""
Svita e Smonta - modelli 3D low-poly costruiti in modo procedurale.

Uso (Blender come modulo Python):
    python costruisci.py            # tutto: .glb, viti.json, modelli.png, scena.png
    python costruisci.py glb        # solo i .glb (anche: modelli, scena)

Lo script parte da una scena vuota e costruisce:
  - le viti colorate (sei colori con l'impronta diversa, arrugginita, grigia
    «coperta») e la scia del volo;
  - i giocattoli di legno da smontare (casetta per uccelli, trenino, orologio
    a cucù, mulino): ogni asse è un oggetto separato e nominato, le viti sono
    istanze (mesh condivise) figlie dell'asse in cui sono avvitate;
  - le scatolette di latta (con il coperchio a cerniera animato) e il cassetto
    di riserva con gli scomparti che si illuminano;
  - il banco da falegname, il cacciavite, la lampada snodata, l'orologio da
    comodino e la mensola.

Esporta un .glb per modello (in metri, modificatori applicati, origine alla
base), il file viti.json con la posizione di ogni vite dei giocattoli, e due
render: modelli.png (1080x1080) e scena.png (720x1280, verticale).

Le misure nel codice sono le «unità» della scheda del gioco; all'esportazione
1 unità = 10 cm (la casetta per uccelli è alta circa 24 cm, la vite ha la
testa di 4 cm, il banco è largo 90 cm).
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix, Euler

CARTELLA = os.path.dirname(os.path.abspath(__file__))
CAMPIONI = int(os.environ.get("CAMPIONI", "48"))
# per le prove: USCITA=<cartella> scrive render e .glb altrove
USCITA = os.environ.get("USCITA", CARTELLA)
TAU = math.tau
U = 0.1          # metri per unità di gioco
SP = 0.15        # spessore delle assi

# ---------------------------------------------------------------------------
# Palette «Tramonto low-poly» e tinte della scheda del gioco
# ---------------------------------------------------------------------------
PAL = {
    "crema": "#FFF4E0", "corallo": "#FF6F59", "sole": "#FFC93C",
    "salvia": "#7BC67E", "turchese": "#2EC4B6", "notte": "#1F3A5F",
    "viola": "#6C4AB6", "legno": "#B07A4A", "pietra": "#8C8C99",
    "ombra": "#2B2D42",
    # tinte proprie di Svita e Smonta
    "rosa": "#FFB5C2", "chiaro": "#E8C99A", "ruggine": "#B5651D",
    "argento": "#C9C9D3", "usura": "#9A6A40", "grigio": "#A7A7B2",
}
# i sei colori delle viti, ciascuno con la sua impronta (per chi distingue male i colori)
COLORI_VITI = ["corallo", "sole", "salvia", "turchese", "viola", "rosa"]
IMPRONTE = {"corallo": "croce", "sole": "taglio", "salvia": "stella",
            "turchese": "esagono", "viola": "quadro", "rosa": "cuore"}


def lineare(c):
    """Da sRGB (0-255) a lineare, perché i colori a schermo siano i #hex."""
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def esa(h):
    return PAL.get(h, h)


def rgb(h):
    h = esa(h)
    return tuple(lineare(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def mescola(h1, h2, t):
    """Colore esadecimale a metà strada fra due colori (in sRGB)."""
    a = [int(esa(h1)[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(esa(h2)[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02X" % round(x + (y - x) * t) for x, y in zip(a, b))


_MAT = {}


def mat(colore, rug=0.75, met=0.0, alfa=1.0, emis=0.0, spec=0.5, coat=0.0):
    """Materiale Principled a colore pieno (riusato se già creato)."""
    hexc = esa(colore)
    chiave = (hexc, rug, met, alfa, emis, spec, coat)
    if chiave in _MAT:
        return _MAT[chiave]
    nome = (colore if colore in PAL else hexc[1:]) + ("-lucido" if rug < 0.3 else "")
    if met > 0.5:
        nome += "-metallo"
    if emis > 0:
        nome += "-luce"
    if alfa < 1:
        nome += "-trasparente"
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    col = (*rgb(hexc), 1.0)
    bsdf.inputs["Base Color"].default_value = col
    if emis > 0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emis
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Metallic"].default_value = met
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.05
    if alfa < 1.0:
        bsdf.inputs["Alpha"].default_value = alfa
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    m.diffuse_color = (*rgb(hexc), alfa)
    _MAT[chiave] = m
    return m


def smalto(colore):
    """Smalto lucido delle teste delle viti e delle scatolette (riflesso bianco)."""
    return mat(colore, rug=0.18, spec=0.7, coat=0.6)


def metallo(colore="pietra"):
    return mat(colore, rug=0.35, met=0.85)


def legno(colore):
    return mat(colore, rug=0.8, spec=0.3)


# ---------------------------------------------------------------------------
# Costruttore di mesh: si sommano "pezzi" (vertici, facce, materiale)
# ---------------------------------------------------------------------------
class Pezzi:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, geo, materiale, M=None):
        v, f = geo[0], geo[1]
        if M is not None:
            v = [M @ Vector(p) for p in v]
        o = len(self.v)
        self.v += [tuple(p) for p in v]
        mats = materiale if isinstance(materiale, list) else [materiale] * len(f)
        # una lista di materiali più corta delle facce farebbe sparire facce (zip tronca)
        assert len(mats) >= len(f), "materiali %d < facce %d" % (len(mats), len(f))
        for faccia, mm in zip(f, mats):
            self.f.append([i + o for i in faccia])
            self.m.append(mm)
        return self

    def oggetto(self, nome, genitore=None):
        me = bpy.data.meshes.new(nome)
        riempi_mesh(me, self)
        ob = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(ob)
        if genitore is not None:
            ob.parent = genitore
        return ob


def riempi_mesh(me, pz):
    me.from_pydata(pz.v, [], pz.f)
    elenco = []
    for mm in pz.m:
        if mm not in elenco:
            elenco.append(mm)
    for mm in elenco:
        me.materials.append(mm)
    me.polygons.foreach_set("material_index", [elenco.index(mm) for mm in pz.m])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()


def aggiungi(ob, pz):
    """Aggiunge alla mesh di 'ob' i pezzi 'pz' (coordinate locali di ob)."""
    me = ob.data
    mats = list(me.materials)
    bm = bmesh.new()
    bm.from_mesh(me)
    vs = [bm.verts.new(p) for p in pz.v]
    nuove = []
    for fa, mm in zip(pz.f, pz.m):
        if mm not in mats:
            me.materials.append(mm)
            mats.append(mm)
        try:
            fc = bm.faces.new([vs[i] for i in fa])
            fc.material_index = mats.index(mm)
            nuove.append(fc)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=nuove)
    bm.to_mesh(me)
    bm.free()
    me.update()


# --------------------------- matrici e forme --------------------------------
def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix().to_4x4()


def S(x=1, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))


def rad(*g):
    return tuple(math.radians(x) for x in g)


def orienta(origine, z, y):
    """Matrice con l'origine data, l'asse locale Z lungo 'z' e Y (circa) lungo 'y'."""
    z = Vector(z).normalized()
    y = Vector(y)
    x = y.cross(z).normalized()
    y = z.cross(x).normalized()
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = Vector(origine)
    return M


def tornio_z(profilo, lati, fase=0.0, tappo_giu=True, tappo_su=True):
    """Solido di rotazione attorno a Z. profilo = [(raggio, z)] dal basso in alto."""
    v, anelli, f = [], [], []
    for r, z in profilo:
        if r <= 1e-9:
            anelli.append([len(v)])
            v.append((0.0, 0.0, z))
        else:
            idx = []
            for j in range(lati):
                a = TAU * j / lati + fase
                idx.append(len(v))
                v.append((r * math.cos(a), r * math.sin(a), z))
            anelli.append(idx)
    for a, b in zip(anelli, anelli[1:]):
        if len(a) == 1:
            f += [(a[0], b[(j + 1) % lati], b[j]) for j in range(lati)]
        elif len(b) == 1:
            f += [(a[j], a[(j + 1) % lati], b[0]) for j in range(lati)]
        else:
            f += [(a[j], a[(j + 1) % lati], b[(j + 1) % lati], b[j]) for j in range(lati)]
    if tappo_giu and len(anelli[0]) > 1:
        f.append(tuple(reversed(anelli[0])))
    if tappo_su and len(anelli[-1]) > 1:
        f.append(tuple(anelli[-1]))
    return v, f


def cilindro(r, h, lati=12, fase=0.0):
    return tornio_z([(r, 0), (r, h)], lati, fase)


def sfera(r, lati=8, anelli=5):
    prof = []
    for i in range(anelli + 1):
        phi = -math.pi / 2 + math.pi * i / anelli
        prof.append((r * math.cos(phi) if 0 < i < anelli else 0.0, r * math.sin(phi)))
    return tornio_z(prof, lati)


def scatola(sx, sy, sz):
    """Parallelepipedo centrato in x,y con la base a z=0."""
    x, y = sx / 2, sy / 2
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0),
         (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def prisma(poligono, h, z0=0.0, fondo=True):
    """Estrude un poligono 2D (x,y) da z0 a z0+h (fondo=False: senza la faccia sotto)."""
    n = len(poligono)
    v = [(x, y, z0) for x, y in poligono] + [(x, y, z0 + h) for x, y in poligono]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += ([tuple(reversed(range(n)))] if fondo else []) + [tuple(range(n, 2 * n))]
    return v, f


def toro(R0, r0, lati=12, sezione=4, fase=0.0):
    v, f = [], []
    for i in range(lati):
        a = TAU * i / lati
        for j in range(sezione):
            b = TAU * j / sezione + fase
            rr = R0 + r0 * math.cos(b)
            v.append((rr * math.cos(a), rr * math.sin(a), r0 * math.sin(b)))
    for i in range(lati):
        for j in range(sezione):
            a0 = i * sezione + j
            a1 = i * sezione + (j + 1) % sezione
            b0 = ((i + 1) % lati) * sezione + j
            b1 = ((i + 1) % lati) * sezione + (j + 1) % sezione
            f.append((a0, b0, b1, a1))
    return v, f


def rett(w, h, y0=None):
    """Rettangolo w x h centrato in x; in y da y0 (o centrato se y0 è None)."""
    if y0 is None:
        y0 = -h / 2
    return [(-w / 2, y0), (w / 2, y0), (w / 2, y0 + h), (-w / 2, y0 + h)]


def poligono_regolare(n, r, fase=0.0):
    return [(r * math.cos(TAU * i / n + fase), r * math.sin(TAU * i / n + fase)) for i in range(n)]


def contorno_stella(n=5, r1=0.1, r2=0.045):
    return [((r1 if i % 2 == 0 else r2) * math.cos(TAU * i / (2 * n) + math.pi / 2),
             (r1 if i % 2 == 0 else r2) * math.sin(TAU * i / (2 * n) + math.pi / 2)) for i in range(2 * n)]


def contorno_cuore(n=16, s=0.0075):
    pts = []
    for i in range(n):
        t = TAU * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * s, (y + 2) * s))
    return pts


# --------------------------- utilità oggetti --------------------------------
def nuovo_vuoto(nome, genitore=None):
    ob = bpy.data.objects.new(nome, None)
    ob.empty_display_size = 0.3
    bpy.context.scene.collection.objects.link(ob)
    if genitore is not None:
        ob.parent = genitore
    return ob


def applica_modificatori(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    vecchia = ob.data
    ob.modifiers.clear()
    ob.data = me
    me.name = ob.name
    if vecchia.users == 0:
        bpy.data.meshes.remove(vecchia)


def smussa(ob, larghezza, angolo=35):
    md = ob.modifiers.new("Smusso", "BEVEL")
    md.width = larghezza
    md.segments = 1
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angolo)
    applica_modificatori(ob)


def svuota_scena():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for c in list(bpy.data.curves):
        if c.users == 0:
            bpy.data.curves.remove(c)
    _TESTE.clear()


def gerarchia(radice):
    return [radice] + list(radice.children_recursive)


def triangoli(radice):
    n = 0
    for o in gerarchia(radice):
        if o.type == "MESH":
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def triangoli_unici(radice):
    viste, n = set(), 0
    for o in gerarchia(radice):
        if o.type == "MESH" and o.data.name not in viste:
            viste.add(o.data.name)
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def punti_mondo(radice):
    bpy.context.view_layer.update()
    pts = []
    for o in gerarchia(radice):
        if o.type == "MESH":
            mw = o.matrix_world
            pts += [mw @ v.co for v in o.data.vertices]
    return pts


def origine_alla_base(radice):
    """Sposta i figli perché l'origine della radice stia al centro della base."""
    radice.location = (0, 0, 0)
    radice.rotation_euler = (0, 0, 0)
    radice.scale = (1, 1, 1)
    pts = punti_mondo(radice)
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2
    cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    d = Vector((-cx, -cy, -min(p.z for p in pts)))
    if radice.type == "MESH":
        radice.data.transform(T(*d))
        for c in radice.children:
            c.location += d
    else:
        for c in radice.children:
            c.matrix_basis = T(*d) @ c.matrix_basis


def in_metri(radice, u=U):
    """Porta il modello in metri: scala le mesh (una volta sola se condivise) e le posizioni."""
    viste = set()
    for o in gerarchia(radice):
        if o.type == "MESH" and o.data.name not in viste:
            viste.add(o.data.name)
            o.data.transform(S(u))
        if o is not radice:
            o.location = o.location * u


# ---------------------------------------------------------------------------
# VITI
# ---------------------------------------------------------------------------
_TESTE = {}


def impronta(colore):
    """Poligoni 2D dell'impronta incisa sulla testa (diversa per colore)."""
    tipo = IMPRONTE[colore]
    if tipo == "croce":
        return [rett(0.2, 0.05), [(y, x) for x, y in rett(0.2, 0.05)]]
    if tipo == "taglio":
        return [rett(0.22, 0.055)]
    if tipo == "stella":
        return [contorno_stella(5, 0.105, 0.045)]
    if tipo == "esagono":
        return [poligono_regolare(6, 0.08)]
    if tipo == "quadro":
        return [rett(0.12, 0.12)]
    return [[(x, y - 0.005) for x, y in contorno_cuore(12, 0.0062)]]


def testa_vite(pz, colore, stato=""):
    """Testa a cupola schiacciata: diametro 0,4, altezza 0,12, 16 lati, da z=0 in su."""
    if stato == "grigio":
        mt = smalto("grigio")
    else:
        mt = smalto(colore)
    # cupola in due fasce; senza la faccia sotto (appoggia sull'asse o sul gambo)
    prof = [(0.2, 0.0), (0.188, 0.062), (0.125, 0.12)]
    v, f = tornio_z(prof, 16, tappo_giu=False)
    mats = [mt] * len(f)
    if stato == "ruggine":
        rnd = random.Random(7)
        for i in range(len(f) - 1):
            if rnd.random() < 0.38:
                mats[i] = mat("ruggine", 0.95)
    pz.add((v, f), mats)
    # impronta: una lastrina piatta color ombra appena sopra il piano della testa
    # (senza fianchi: da vicino non si vedono e così ogni vite costa una ventina di
    # triangoli in meno, che sui giocattoli da 30-34 viti fanno la differenza)
    for poly in impronta(colore):
        n = len(poly)
        pz.add(([(x, y, 0.1235) for x, y in poly], [tuple(range(n))]), mat("ombra", 0.6))
    if stato == "ruggine":
        # due macchie di ruggine anche sul piano della testa
        pz.add(prisma(poligono_regolare(5, 0.035, 0.3), 0.012, 0.112), mat("ruggine", 0.95),
               T(0.075, 0.02, 0))
        pz.add(prisma(poligono_regolare(5, 0.025, 1.0), 0.012, 0.112), mat("ruggine", 0.95),
               T(-0.06, -0.075, 0))


def gambo(pz, stato="", L=0.5, r=0.05, prof=0.017, spire=5, lati=8, passi=4):
    """Gambo filettato 0,1 x 0,5 con 5 spire a spigolo vivo, da z=0 in giù."""
    passo = L / spire
    n = spire * passi
    v, f = [], []
    for i in range(n + 1):
        z = -L * i / n
        for j in range(lati):
            a = TAU * j / lati
            fase = (-z / passo + j / lati) % 1.0
            onda = 1 - abs(2 * fase - 1)          # onda a triangolo: cresta tagliente
            rr = r - prof + prof * onda
            v.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(n):
        for j in range(lati):
            a0, a1 = i * lati + j, i * lati + (j + 1) % lati
            f.append((a0, a1, a1 + lati, a0 + lati))
    f.append(tuple(range(lati)))
    punta = len(v)
    v.append((0, 0, -L - 0.07))
    f += [((n * lati) + j, (n * lati) + (j + 1) % lati, punta) for j in range(lati)]
    mats = [metallo("pietra")] * len(f)
    if stato == "ruggine":
        rnd = random.Random(3)
        mats = [mat("ruggine", 0.95) if rnd.random() < 0.45 else m for m in mats]
    pz.add((v, f), mats)


def mesh_vite(colore, stato="", intera=False):
    """Mesh condivisa: solo la testa (per le viti avvitate nei giocattoli) o la vite intera."""
    chiave = (colore, stato, intera)
    if chiave not in _TESTE:
        pz = Pezzi()
        testa_vite(pz, colore, stato)
        if intera:
            gambo(pz, stato)
        nome = "vite-%s%s%s" % (colore, "-" + stato if stato else "", "" if intera else "-testa")
        me = bpy.data.meshes.new(nome)
        riempi_mesh(me, pz)
        _TESTE[chiave] = me
    return _TESTE[chiave]


def vite(colore, stato="", intera=True, nome=None, genitore=None):
    ob = bpy.data.objects.new(nome or "vite-" + colore, mesh_vite(colore, stato, intera))
    bpy.context.scene.collection.objects.link(ob)
    if genitore is not None:
        ob.parent = genitore
    return ob


def scia(nome="scia", lung=0.9, larg=0.34, colore=None):
    """Scia del volo: due nastri incrociati che si assottigliano, bianchi (o tinti col
    colore della vite, schiariti col crema) al 45%."""
    pz = Pezzi()
    tinta = "#FFFFFF" if colore is None else mescola(colore, "crema", 0.45)
    m = mat(tinta, 0.5, alfa=0.45, emis=0.4)
    for ang in (0, 90):
        v = []
        f = []
        n = 4
        for i in range(n + 1):
            t = i / n
            w = larg / 2 * (1 - t) ** 1.2
            v += [(-lung * t, -w, 0), (-lung * t, w, 0)]
        for i in range(n):
            f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        pz.add((v, f), m, R(x=ang))
    return pz.oggetto(nome)


# ---------------------------------------------------------------------------
# ASSI DI LEGNO
# ---------------------------------------------------------------------------
def asse_mesh(nome, poligono, colore, sp=SP, foro=None, smusso=0.028, strisce=True):
    """Asse = poligono estruso di 'sp' (da z=0 a z=sp, faccia esterna in alto),
    con 2-3 strisce di facce più scure come venature e i bordi smussati.
    foro = (x, y, raggio) per un buco passante."""
    col_chiaro = legno(colore)
    col_scuro = legno(mescola(colore, "#7A4A20", 0.22))
    bm = bmesh.new()
    giu = [bm.verts.new((x, y, 0)) for x, y in poligono]
    su = [bm.verts.new((x, y, sp)) for x, y in poligono]
    n = len(poligono)
    bm.faces.new(list(reversed(giu)))
    bm.faces.new(su)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((giu[i], giu[j], su[j], su[i]))
    xs = [p[0] for p in poligono]
    ys = [p[1] for p in poligono]
    lx, ly = max(xs) - min(xs), max(ys) - min(ys)
    # le venature corrono lungo il lato più lungo: tagli paralleli a quel lato
    lungo_x = lx >= ly
    lo, larg = (min(ys), ly) if lungo_x else (min(xs), lx)
    nstr = max(4, min(6, int(round(larg / 0.25))))
    if strisce:
        for k in range(1, nstr):
            c = lo + larg * k / nstr
            co = (0, c, 0) if lungo_x else (c, 0, 0)
            no = (0, 1, 0) if lungo_x else (1, 0, 0)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                   plane_co=co, plane_no=no)
        scure = {1, nstr // 2 + 1} if nstr < 6 else {1, 3, 4}
        for fc in bm.faces:
            if abs(fc.normal.z) > 0.9:
                cc = fc.calc_center_median()
                q = (cc.y if lungo_x else cc.x) - lo
                if int(q / larg * nstr) in scure:
                    fc.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(col_chiaro)
    me.materials.append(col_scuro)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if foro:
        fx, fy, fr = foro
        cut = Pezzi().add(cilindro(fr, sp + 0.2, 12), col_chiaro, T(fx, fy, -0.1)).oggetto("_taglio")
        md = ob.modifiers.new("Foro", "BOOLEAN")
        md.object = cut
        md.operation = "DIFFERENCE"
        md.solver = "EXACT"
        applica_modificatori(ob)
        bpy.data.objects.remove(cut, do_unlink=True)
    if smusso:
        smussa(ob, smusso, 35)
    return ob


class Giocattolo:
    """Un giocattolo da smontare: radice vuota, assi figlie, viti figlie delle assi."""

    def __init__(self, nome, n_viti, colori, seme, ruggine=0):
        self.nome = nome
        self.radice = nuovo_vuoto(nome)
        self.n_viti = n_viti
        rnd = random.Random(seme)
        coda = [colori[i % len(colori)] for i in range(n_viti)]
        rnd.shuffle(coda)
        self.coda = coda
        self.arrugginite = set(rnd.sample(range(n_viti), ruggine)) if ruggine else set()
        self.rnd = rnd
        self.viti = []
        self.assi = {}           # nome logico -> oggetto (Blender aggiunge .001 se il nome è già preso)

    def asse(self, nome, poligono, colore, M, viti=(), **kw):
        ob = asse_mesh(nome, poligono, colore, sp=kw.pop("sp", SP), **kw)
        ob.parent = self.radice
        ob.matrix_basis = M
        self.assi[nome] = ob
        sp = max(v.co.z for v in ob.data.vertices)
        for vv in viti:
            coperta = vv[2] if len(vv) > 2 else None
            self.vite(ob, (vv[0], vv[1], sp), (0, 0, 1), coperta)
        return ob

    def pezzo(self, nome, pz, M=None, smusso=0.0):
        ob = pz.oggetto(nome, self.radice)
        self.assi[nome] = ob
        if smusso:
            smussa(ob, smusso, 35)
        if M is not None:
            ob.matrix_basis = M
        return ob

    def vite(self, asse, pos, normale, coperta=None):
        k = len(self.viti)
        col = self.coda[k]
        stato = "ruggine" if k in self.arrugginite else ""
        ob = vite(col, stato, intera=False, genitore=asse,
                  nome="%s-vite-%02d-%s" % (self.nome, k + 1, col))
        n = Vector(normale)
        su = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
        ob.matrix_basis = orienta(pos, n, su) @ R(z=self.rnd.uniform(0, 90))
        self.viti.append({"oggetto": ob, "colore": col, "arrugginita": bool(stato),
                          "asse": next(k for k, o in self.assi.items() if o == asse),
                          "coperta_da": coperta})
        return ob

    def fine(self):
        assert len(self.viti) == self.n_viti, "%s: %d viti invece di %d" % (
            self.nome, len(self.viti), self.n_viti)
        origine_alla_base(self.radice)
        return self.radice


def parete(o, n):
    """Asse verticale: faccia esterna verso n (orizzontale), locale Y verso l'alto."""
    return orienta(o, n, (0, 0, 1))


# --------------------------- casetta per uccelli -----------------------------
def casetta(seme=11):
    g = Giocattolo("casetta", 14, ["corallo", "sole", "salvia", "turchese"], seme)
    base = g.asse("base", rett(2.0, 2.0), mescola("chiaro", "legno", 0.45), T(0, 0, 0))
    timpano = [(-0.85, 0), (0.85, 0), (0.85, 1.35), (0, 2.05), (-0.85, 1.35)]
    fr = g.asse("parete-davanti", timpano, "sole", parete((0, -0.70, SP), (0, -1, 0)),
                viti=[(-0.6, 0.25), (0.6, 0.25), (-0.6, 1.2, "tetto-sinistro"),
                      (0.6, 1.2, "tetto-destro")], foro=(0, 1.0, 0.24))
    # posatoio: un piolo tondo sotto il foro, incollato alla parete
    aggiungi(fr, Pezzi().add(cilindro(0.055, 0.4, 8), legno("legno"), T(0, 0.55, SP - 0.02)))
    aggiungi(fr, Pezzi().add(cilindro(0.09, 0.05, 8), legno("legno"), T(0, 0.55, SP + 0.36)))
    g.asse("parete-dietro", timpano, "chiaro", parete((0, 0.70, SP), (0, 1, 0)),
           viti=[(-0.5, 0.7), (0.5, 0.7)])
    lato = rett(1.4, 1.35, 0)
    g.asse("parete-destra", lato, "turchese", parete((0.70, 0, SP), (1, 0, 0)),
           viti=[(-0.4, 0.68), (0.4, 0.68)])
    g.asse("parete-sinistra", lato, "salvia", parete((-0.70, 0, SP), (-1, 0, 0)),
           viti=[(-0.4, 0.68), (0.4, 0.68)])
    L = math.hypot(0.85, 0.70)
    for nome, s in (("tetto-destro", 1), ("tetto-sinistro", -1)):
        d = Vector((-0.85 * s, 0, 0.70)).normalized()
        nn = Vector((0.70 * s, 0, 0.85)).normalized()
        y1 = L + (0.16 if s > 0 else 0.0)
        # per la falda sinistra le X locali vanno al contrario: le viti restano davanti/dietro
        g.asse(nome, [(-1.02, -0.32), (1.02, -0.32), (1.02, y1), (-1.02, y1)], "corallo",
               orienta((0.85 * s, 0, 1.5), nn, d), viti=[(-0.62, 0.5), (0.62, 0.5)])
    return g.fine()


# ------------------------------- trenino -------------------------------------
def ruota(nome, g, r, centro, lato, viti=True):
    pz = Pezzi()
    pz.add(cilindro(r, SP, 12, fase=TAU / 24), legno("sole"))
    pz.add(cilindro(r * 0.45, 0.03, 8), legno(mescola("sole", "#7A4A20", 0.3)), T(0, 0, SP))
    M = orienta(centro, (0, lato, 0), (0, 0, 1))
    ob = g.pezzo(nome, pz, M, smusso=0.02)
    if viti:
        g.vite(ob, (0, 0, SP + 0.02), (0, 0, 1))
    return ob


def trenino(seme=23):
    g = Giocattolo("trenino", 22, ["corallo", "sole", "salvia", "turchese", "viola"], seme)
    zt = 0.42                                    # quota del telaio
    # --- locomotiva (3 x 1,2) ---
    for i, (x, s) in enumerate(((-0.95, -1), (-0.95, 1), (0.95, -1), (0.95, 1))):
        ruota("ruota-%d" % (i + 1), g, 0.34, (x, 0.5 * s, 0.34), s)
    tel = g.asse("telaio", rett(3.0, 1.0), "chiaro", T(-0.0, 0, zt), viti=[(-1.3, -0.28), (-1.3, 0.28)])
    # caldaia blu notte: cilindro lungo X, una faccia piatta in alto
    zc = zt + SP + 0.42
    pz = Pezzi()
    pz.add(tornio_z([(0.42, 0), (0.42, 1.6)], 12, fase=TAU / 24), legno("notte"))
    pz.add(tornio_z([(0.3, -0.06), (0.3, 0)], 12, fase=TAU / 24), legno("sole"))       # muso
    # in locale caldaia: Z lungo +X del mondo (0 = muso), Y in alto, X di lato
    cald = g.pezzo("caldaia", pz, orienta((-1.15, 0, zc), (1, 0, 0), (0, 0, 1)), smusso=0.02)
    # comignolo a imbuto
    aggiungi(cald, Pezzi().add(tornio_z([(0.13, 0), (0.13, 0.5), (0.24, 0.72), (0.24, 0.8)], 8),
                               legno("ombra"), T(0, 0.33, 0.3) @ R(x=-90)))
    for xx, ang in ((-0.45, 90), (0.05, 60), (0.05, 120)):
        a = math.radians(ang)
        rr = 0.42 * math.cos(TAU / 24)
        zl = xx + 1.15
        nloc = Vector((math.cos(a), math.sin(a), 0))
        g.vite(cald, Vector((nloc.x * rr, nloc.y * rr, zl)), nloc)
    # cabina corallo con i finestrini
    cab = g.asse("cabina", rett(1.0, 1.05, 0), "corallo", orienta((1.0, -0.6, zt + SP), (0, 1, 0), (0, 0, 1)),
                 sp=1.2, viti=[])
    for s in (0, 1):
        zf = 0.0 if s == 0 else 1.2
        dz = -0.02 if s == 0 else 0.02
        aggiungi(cab, Pezzi().add(scatola(0.55, 0.42, 0.04), mat("crema", 0.4),
                                  T(0.05, 0.68, zf + dz - 0.02)))
    g.vite(cab, (-0.22, 0.25, -0.0), (0, 0, -1))
    g.vite(cab, (0.22, 0.25, 1.2), (0, 0, 1))
    g.asse("tetto-cabina", rett(1.35, 1.45), "notte", T(1.0, 0, zt + SP + 1.05),
           viti=[(-0.3, 0), (0.3, 0)])
    # --- due vagoni ---
    for w, (x0, col, viti_testa) in enumerate(((2.3, "turchese", True), (4.6, "salvia", False))):
        pian = g.asse("vagone-%d-pianale" % (w + 1), rett(2.0, 1.0), "chiaro", T(x0, 0, zt), viti=[])
        for xr in (-0.6, 0.6):
            for s in (-1, 1):
                ruota_pz = Pezzi().add(cilindro(0.26, 0.12, 10), legno("sole"))
                aggiungi(pian, Pezzi().add((ruota_pz.v, ruota_pz.f), legno("sole"),
                                           orienta((xr, 0.5 * s, -0.16), (0, s, 0), (0, 0, 1))))
        # gancio fra i vagoni
        aggiungi(pian, Pezzi().add(scatola(0.4, 0.14, 0.1), metallo(), T(-1.1, 0, 0.02)))
        for s in (-1, 1):
            g.asse("vagone-%d-sponda-%s" % (w + 1, "davanti" if s < 0 else "dietro"), rett(2.0, 0.55, 0), col,
                   parete((x0, 0.35 * s, zt + SP), (0, s, 0)), viti=[(-0.5, 0.28), (0.5, 0.28)])
        testa = rett(0.7, 0.55, 0)
        if viti_testa:
            g.asse("vagone-%d-testata" % (w + 1), testa, mescola(col, "crema", 0.35),
                   parete((x0 - 0.85, 0, zt + SP), (-1, 0, 0)), viti=[(0, 0.28)])
        else:
            aggiungi(pian, Pezzi().add(prisma(testa, SP), legno(mescola(col, "crema", 0.35)),
                                       orienta((-0.85, 0, SP), (-1, 0, 0), (0, 0, 1))))
        aggiungi(pian, Pezzi().add(prisma(testa, SP), legno(mescola(col, "crema", 0.35)),
                                   orienta((0.85, 0, SP), (1, 0, 0), (0, 0, 1))))
    return g.fine()


# ---------------------------- orologio a cucù --------------------------------
def foglie_lungo(p0, p1, n, prof):
    """Punti di un bordo a foglie (dentellato) da p0 a p1, punte verso l'esterno."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    nrm = Vector((d.y, -d.x)).normalized() * prof
    pts = []
    for i in range(n):
        a = p0 + d * (i / n)
        m = p0 + d * ((i + 0.5) / n)
        pts += [tuple(a), tuple(m + nrm)]
    return pts


def pigna(pz, h=0.6, r=0.22):
    """Pendolo a pigna: anelli di squame sfalsati (tronchi di cono) e un cappuccio."""
    marr = legno("legno")
    scuro = legno(mescola("legno", "ombra", 0.3))
    n = 4                                             # quattro anelli di squame bastano
    for i in range(n):
        t0 = i / n
        z0 = h * t0
        rr = r * math.sin(math.pi * (0.15 + 0.85 * (i + 0.5) / n)) + 0.04
        # senza tappo sotto: è nascosto dall'anello precedente (o dalla punta)
        pz.add(tornio_z([(rr * 0.55, z0), (rr, z0 + h / n * 0.75), (rr * 0.7, z0 + h / n * 1.05)], 8,
                        fase=(i % 2) * TAU / 16, tappo_giu=False), marr if i % 2 else scuro)
    pz.add(tornio_z([(0.0, -0.08), (0.06, 0.0)], 8, tappo_giu=False), scuro)
    pz.add(cilindro(0.08, 0.06, 8), metallo("sole"), T(0, 0, h))


def orologio_cucu(seme=31):
    g = Giocattolo("orologio-cucu", 30, COLORI_VITI, seme)
    zc = 1.25                                        # quota del fondo della casetta (spazio per i pendoli)
    g.asse("piede", rett(1.8, 1.3), mescola("chiaro", "legno", 0.55), T(0, 0.05, 0),
           viti=[(-0.65, -0.42), (0.65, -0.42)])
    schien = [(-0.3, 0), (0.3, 0), (0.3, zc - SP), (0.8, zc - SP), (0.8, zc - SP + 1.7),
              (0, zc - SP + 2.5), (-0.8, zc - SP + 1.7), (-0.8, zc - SP)]
    g.asse("schienale", schien, "chiaro", parete((0, 0.30, SP), (0, 1, 0)),
           viti=[(0, 0.4), (-0.45, 1.55), (0.45, 1.55)])
    for s, nome in ((1, "fianco-destro"), (-1, "fianco-sinistro")):
        g.asse(nome, rett(0.6, 1.7, 0), "legno", parete((0.65 * s, 0, zc), (s, 0, 0)),
               viti=[(0, 0.38), (0, 0.85), (0, 1.32)])
    timpano = [(-0.8, 0), (0.8, 0), (0.8, 1.7), (0, 2.5), (-0.8, 1.7)]
    fr = g.asse("frontale", timpano, "chiaro", parete((0, -0.30, zc), (0, -1, 0)),
                viti=[(-0.6, 0.2, "fregio-foglie"), (0.6, 0.2, "fregio-foglie"),
                      (-0.63, 1.35, "tetto-sinistro"), (0.63, 1.35, "tetto-destro")])
    # quadrante crema con tacche e lancette
    pz = Pezzi()
    pz.add(cilindro(0.5, 0.1, 16), mat("crema", 0.5))
    pz.add(toro(0.5, 0.035, 16, 3), legno("sole"), T(0, 0, 0.1))
    for k in range(12):
        a = TAU * k / 12
        pz.add(scatola(0.03, 0.07 if k % 3 else 0.11, 0.015), mat("ombra", 0.6),
               T(0.42 * math.cos(a), 0.42 * math.sin(a), 0.1) @ R(z=math.degrees(a) - 90) @ T(0, 0, 0))
    pz.add(scatola(0.05, 0.22, 0.015), mat("ombra", 0.6), R(z=60) @ T(0, 0.1, 0.11))
    pz.add(scatola(0.035, 0.32, 0.015), mat("ombra", 0.6), R(z=-62) @ T(0, 0.15, 0.125))
    pz.add(cilindro(0.05, 0.03, 8), mat("ombra", 0.6), T(0, 0, 0.11))
    quad = g.pezzo("quadrante", pz, parete((0, -0.30 - SP, zc + 0.85), (0, -1, 0)) @ R(x=0))
    for ang in (90, 210, 330):
        a = math.radians(ang - 90)
        g.vite(quad, (0.3 * math.cos(a), 0.3 * math.sin(a) * 1.0, 0.1), (0, 0, 1))
    # porticina dell'uccellino, ad arco, nel timpano
    arco = [(-0.42, 0), (0.42, 0), (0.42, 0.3)] + \
           [(0.42 * math.cos(t), 0.3 + 0.25 * math.sin(t)) for t in [math.pi * k / 6 for k in range(1, 6)]] + \
           [(-0.42, 0.3)]
    g.asse("porticina", arco, "corallo", parete((0, -0.30 - SP, zc + 1.45), (0, -1, 0)),
           viti=[(-0.24, 0.24), (0.24, 0.24)])
    # tetto a foglie: due falde con i bordi dentellati
    L = math.hypot(0.8, 0.8)
    for nome, s in (("tetto-destro", 1), ("tetto-sinistro", -1)):
        d = Vector((-0.8 * s, 0, 0.8)).normalized()
        nn = Vector((0.8 * s, 0, 0.8)).normalized()
        y1 = L + (0.16 if s > 0 else 0.0)
        xa, xb = -0.68, 0.62                       # davanti / dietro (in X locale = Y mondo per s=1)
        if s < 0:
            xa, xb = -0.62, 0.68
        # bordo di gronda a foglie (punte verso il basso della falda)
        poly = [(xb, y1), (xa, y1)] + foglie_lungo((xa, -0.3), (xb, -0.3), 6, 0.16) + [(xb, -0.3)]
        g.asse(nome, poly, "salvia", orienta((0.8 * s, 0, zc + 1.7), nn, d),
               viti=[(-0.36, 0.55), (0.06, 0.55), (0.46, 0.55)] if s > 0 else
               [(0.36, 0.55), (-0.06, 0.55), (-0.46, 0.55)])
    # fregio di foglie davanti, staccato di 0,13 dal frontale: copre le due viti basse
    fregio = foglie_lungo((-0.75, -0.12), (0.75, -0.12), 7, 0.16) + \
        foglie_lungo((0.75, -0.12), (0.75, 0.25), 2, 0.1) + [(0.75, 0.25)] + \
        foglie_lungo((-0.75, 0.25), (-0.75, -0.12), 2, 0.1)
    fg = g.asse("fregio-foglie", fregio, mescola("salvia", "notte", 0.25),
                parete((0, -0.30 - SP - 0.13, zc), (0, -1, 0)), viti=[(-0.36, 0.06), (0.36, 0.06)],
                strisce=False)   # già dentellato e più scuro: le venature costavano 200 triangoli
    # distanziali che reggono il fregio
    for xx in (-0.36, 0.36):
        aggiungi(fg, Pezzi().add(cilindro(0.06, 0.14, 6), legno("legno"), T(xx, 0.06, -0.135)))
    # pendoli a pigna appesi a due catenelle sotto la casetta: pigne grandi (0,56 di
    # larghezza) e basse, così si vedono sotto il fregio e la vite non le copre tutte
    for i, xx in enumerate((-0.34, 0.34)):
        pz = Pezzi()
        hp, cat = 0.72, 0.25 + (0.06 if i else 0.0)    # altezza pigna, catenella (sfalsate)
        pigna(pz, hp, 0.28)
        pz.add(cilindro(0.022, cat, 6), metallo("sole"), T(0, 0, hp + 0.04))
        pd = g.pezzo("pendolo-%d" % (i + 1), pz, T(xx, 0.0, zc - hp - 0.04 - cat))
        g.vite(pd, (0, -0.22, 0.42), (0, -1, 0))
    # l'uccellino, chiuso dentro: a fine smontaggio esce dalla porticina (+0,7 verso -Y)
    g.uccellino = uccellino(g.radice)
    g.uccellino.location = (0, -0.05, zc + 1.47)
    return g.fine()


def uccellino(genitore=None):
    pz = Pezzi()
    pz.add(sfera(0.17, 8, 4), legno("sole"), S(1.0, 1.25, 0.9) @ T(0, 0, 0.17))
    pz.add(sfera(0.12, 8, 4), legno("sole"), T(0, -0.2, 0.32))
    pz.add(tornio_z([(0.05, 0), (0, 0.12)], 6), legno("corallo"), T(0, -0.3, 0.32) @ R(x=90))
    for s in (-1, 1):
        pz.add(sfera(0.028, 6, 3), mat("ombra", 0.3), T(0.08 * s, -0.27, 0.36))
        pz.add(scatola(0.03, 0.22, 0.12), legno("corallo"), T(0.17 * s, 0.02, 0.14) @ R(x=-15))
    pz.add(scatola(0.16, 0.2, 0.04), legno("corallo"), T(0, 0.24, 0.22) @ R(x=25))
    # asticella che spinge fuori l'uccellino (entra nella casetta)
    pz.add(cilindro(0.025, 0.36, 6), metallo("pietra"), T(0, 0.1, 0.12) @ R(x=-90))
    ob = pz.oggetto("uccellino", genitore)
    return ob


# -------------------------------- mulino -------------------------------------
def mulino(seme=47):
    g = Giocattolo("mulino", 34, COLORI_VITI, seme, ruggine=4)
    g.asse("base", poligono_regolare(8, 1.35 / math.cos(math.pi / 8), math.pi / 8), mescola("chiaro", "legno", 0.45),
           T(0, 0, 0), viti=[(0, -1.17)])
    a0, a1, H = 1.0, 0.72, 2.6                # apotema esterno in basso / in alto, altezza
    t = math.atan2(a0 - a1, H)
    lung = H / math.cos(t)
    for k in range(8):
        phi = -math.pi / 2 + k * math.pi / 4
        n = Vector((math.cos(phi) * math.cos(t), math.sin(phi) * math.cos(t), math.sin(t)))
        su = Vector((-math.cos(phi) * math.sin(t), -math.sin(phi) * math.sin(t), math.cos(t)))
        ain = a0 - SP
        o = Vector((ain * math.cos(phi), ain * math.sin(phi), SP))
        w0 = (a0 - SP / 2) * math.tan(math.pi / 8)
        w1 = (a1 - SP / 2) * math.tan(math.pi / 8)
        trap = [(-w0, 0), (w0, 0), (w1, lung), (-w1, lung)]
        if k == 0:
            viti = [(0, 0.45, "porta"), (0, 1.5), (0, 2.3)]
        else:
            viti = [(0, 0.5), (0, 1.35), (0, 2.2)]
        g.asse("parete-%d" % (k + 1), trap, "crema", orienta(o, n, su), viti=viti)
    # porta ad arco sulla parete davanti, staccata di 0,13 (copre una vite)
    ph = -math.pi / 2
    n0 = Vector((0, -math.cos(t), math.sin(t)))
    su0 = Vector((0, math.sin(t), math.cos(t)))
    o0 = Vector((0, -a0, SP)) + n0 * 0.13
    arco = [(-0.27, 0), (0.27, 0), (0.27, 0.55)] + \
           [(0.27 * math.cos(q), 0.55 + 0.27 * math.sin(q)) for q in [math.pi * k / 5 for k in range(1, 5)]] + \
           [(-0.27, 0.55)]
    porta = g.asse("porta", arco, "legno", orienta(o0, n0, su0), viti=[(0, 0.2), (0, 0.62)])
    aggiungi(porta, Pezzi().add(cilindro(0.05, 0.14, 6), legno("ombra"), T(0, 0.45, -0.135)))
    # tetto conico viola, 8 facce
    zt = SP + H
    rt = 0.98
    ht = 1.2
    pz = Pezzi().add(tornio_z([(rt, 0), (rt, 0.08), (0, ht)], 8, fase=math.pi / 8), legno("viola"))
    pz.add(sfera(0.1, 6, 4), legno("sole"), T(0, 0, ht))
    tetto = g.pezzo("tetto", pz, T(0, 0, zt - 0.04), smusso=0.015)
    inc = math.atan2(ht - 0.08, rt * math.cos(math.pi / 8))
    for phi in (-math.pi / 2 - math.pi / 4, -math.pi / 2 + math.pi / 4):
        rr = rt * math.cos(math.pi / 8) * 0.5
        nn = Vector((math.cos(phi) * math.sin(inc), math.sin(phi) * math.sin(inc), math.cos(inc)))
        g.vite(tetto, (rr * math.cos(phi), rr * math.sin(phi), 0.08 + (ht - 0.08) * 0.5), nn)
    # mozzo e pale a griglia
    zm = 2.25
    am = a0 - (a0 - a1) * (zm - SP) / H
    ym = -am
    pz = Pezzi()
    pz.add(cilindro(0.12, 0.65, 8), legno("ombra"), orienta((0, ym + 0.05, zm), (0, -1, 0), (0, 0, 1)))
    asse_m = g.pezzo("perno", pz)
    pz = Pezzi()
    pz.add(cilindro(0.3, SP, 10), legno("sole"))
    mozzo = g.pezzo("mozzo", pz, orienta((0, ym - 0.55, zm), (0, -1, 0), (0, 0, 1)), smusso=0.02)
    g.vite(mozzo, (0, 0, SP), (0, 0, 1))
    for k in range(4):
        ang = 45 + 90 * k
        pz = Pezzi()
        brun = legno("legno")
        chiaro = legno(mescola("legno", "chiaro", 0.35))
        pz.add(scatola(0.13, 2.05, 0.1), brun, T(0, 0.15 + 1.025, 0))        # antenna
        for yy in (0.6, 0.95, 1.3, 1.65, 2.0):                                # traversine
            pz.add(scatola(0.62, 0.06, 0.06), chiaro, T(0.31 - 0.03, yy, 0.02))
        pz.add(scatola(0.06, 1.46, 0.06), chiaro, T(0.6, 1.3, 0.02))          # listello esterno
        for xx in (0.2, 0.4):
            pz.add(scatola(0.03, 1.4, 0.03), chiaro, T(xx, 1.3, 0.035))       # griglia
        M = orienta((0, ym - 0.52, zm), (0, -1, 0), (0, 0, 1)) @ R(z=ang) @ R(x=180)
        pala = g.pezzo("pala-%d" % (k + 1), pz, M)
        g.vite(pala, (0, 0.62, 0.0), (0, 0, -1))
    return g.fine()


# ---------------------------------------------------------------------------
# SCATOLETTE, CASSETTO
# ---------------------------------------------------------------------------
def scatoletta(colore, aperta=True):
    """Cilindro basso 0,9 x 0,5, 12 lati, laccato; bordo argento; 3 incavi; coperchio a cerniera."""
    pz = Pezzi()
    lac = smalto(colore)
    dentro = mat(mescola(colore, "ombra", 0.35), 0.5)
    arg = metallo("argento")
    r, h, ri = 0.45, 0.5, 0.405
    v, f = tornio_z([(r, 0), (r, h), (ri, h), (ri, 0.09)], 12, tappo_su=False)
    mats = [lac] * 12 + [arg] * 12 + [dentro] * 12 + [lac]
    pz.add((v, f), mats)
    pz.add(tornio_z([(ri, 0.09), (0.0, 0.09)], 12, tappo_giu=False, tappo_su=False), dentro)
    pz.add(toro(0.43, 0.045, 12, 4, fase=TAU / 8), arg, T(0, 0, h))
    pz.add(toro(0.455, 0.025, 12, 4, fase=TAU / 8), arg, T(0, 0, 0.03))
    for ang in (90, 210, 330):
        a = math.radians(ang)
        pz.add(cilindro(0.08, 0.012, 8), mat("ombra", 0.7), T(0.2 * math.cos(a), 0.2 * math.sin(a), 0.09))
    # cerniera
    pz.add(scatola(0.26, 0.06, 0.06), arg, T(0, r + 0.01, h - 0.05))
    ob = pz.oggetto("scatoletta-" + colore)
    # coperchio: origine sulla cerniera, chiuso a rotazione 0
    pc = Pezzi()
    pc.add(cilindro(0.47, 0.05, 12), lac, T(0, -0.47, 0))
    pc.add(toro(0.465, 0.03, 12, 4, fase=TAU / 8), arg, T(0, -0.47, 0.025))
    pc.add(scatola(0.16, 0.08, 0.03), arg, T(0, -0.96, 0.01))               # linguetta
    pc.add(cilindro(0.06, 0.012, 8), mat("ombra", 0.7), T(0, -0.47, 0.05))   # bollino
    cop = pc.oggetto("coperchio-" + colore, ob)
    cop.location = (0, r + 0.02, h + 0.02)
    cop.rotation_euler = rad(-110 if aperta else 0, 0, 0)
    return ob


def anima(ob, nome, chiavi):
    """Traccia NLA 'nome' con chiavi = [(fotogramma, {proprietà: valore})]."""
    ad = ob.animation_data_create()
    ad.action = None
    riposo = {k: tuple(getattr(ob, k)) for _, d in chiavi for k in d}
    for fr, d in chiavi:
        for k, val in d.items():
            setattr(ob, k, val)
            ob.keyframe_insert(k, frame=fr)
    az = ad.action
    az.name = "%s-%s" % (ob.name, nome)
    traccia = ad.nla_tracks.new()
    traccia.name = nome
    striscia = traccia.strips.new(nome, int(chiavi[0][0]), az)
    striscia.extrapolation = "NOTHING"
    try:
        if ad.action_slot is not None:
            striscia.action_slot = ad.action_slot
    except Exception:
        pass
    ad.action = None
    for k, val in riposo.items():
        setattr(ob, k, val)


def anima_coperchio(cop):
    """Chiusura in 6 fotogrammi con un rimbalzo (clac)."""
    ang = [-110, -72, -28, 0, -12, 0]
    anima(cop, "chiudi", [(i + 1, {"rotation_euler": rad(a, 0, 0)}) for i, a in enumerate(ang)])


def cassetto(accesi=()):
    """Vassoio di legno 4 x 0,8 con 5 scomparti, maniglia d'ottone e luci coralline."""
    pz = Pezzi()
    br = legno("legno")
    sc = legno(mescola("legno", "#7A4A20", 0.25))
    L, P, H, s = 4.0, 0.8, 0.3, 0.08
    pz.add(scatola(L, P, s), sc)
    pz.add(scatola(L, s, H), br, T(0, -P / 2 + s / 2, 0))
    pz.add(scatola(L, s, H), br, T(0, P / 2 - s / 2, 0))
    pz.add(scatola(s, P, H), br, T(-L / 2 + s / 2, 0, 0))
    pz.add(scatola(s, P, H), br, T(L / 2 - s / 2, 0, 0))
    passo = (L - s) / 5
    for i in range(1, 5):
        pz.add(scatola(0.05, P - 2 * s, H * 0.85), br, T(-L / 2 + s / 2 + passo * i, 0, 0))
    # maniglia d'ottone sul davanti
    ott = metallo("sole")
    for xx in (-0.35, 0.35):
        pz.add(cilindro(0.04, 0.14, 6), ott, T(xx, -P / 2, H * 0.55) @ R(x=90))
    pz.add(tornio_z([(0.045, 0), (0.045, 0.8)], 6), ott, T(-0.4, -P / 2 - 0.14, H * 0.55) @ R(y=90))
    ob = pz.oggetto("cassetto")
    smussa(ob, 0.012, 40)
    # luci degli scomparti (il gioco le accende quando restano 1 o 0 posti)
    for i in range(5):
        x = -L / 2 + s / 2 + passo * (i + 0.5)
        lp = Pezzi().add(scatola(passo - 0.12, P - 2 * s - 0.06, 0.012),
                         mat("corallo", 0.5, emis=2.5)).oggetto("luce-%d" % (i + 1), ob)
        lp.location = (x, 0, s)
        if accesi != "tutti" and i not in accesi:
            lp.hide_render = True
    return ob


# ---------------------------------------------------------------------------
# BANCO E ACCESSORI
# ---------------------------------------------------------------------------
def truciolo(pz, rnd, M):
    """Truciolo a riccio: nastro avvolto a spirale."""
    v, f = [], []
    giri, n = rnd.uniform(1.3, 2.0), 14
    larg = rnd.uniform(0.08, 0.12)
    for i in range(n + 1):
        t = i / n
        a = TAU * giri * t
        r = 0.16 * (1 - 0.55 * t)
        x = r * math.cos(a)
        z = r * math.sin(a) + 0.16
        y = larg * 0.8 * t
        v += [(x, y - larg / 2, z), (x, y + larg / 2, z)]
    for i in range(n):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    pz.add((v, f), legno("chiaro"), M)


def banco(trucioli=True):
    """Piano 9 x 6 in assi visibili, gambe, morsa laterale, segni d'usura e trucioli."""
    pz = Pezzi()
    Hb = 3.0
    spp = 0.4
    rnd = random.Random(5)
    for i in range(6):
        y = -3 + 0.5 + i
        tinta = mescola("legno", "#FFFFFF" if i % 2 else "#7A4A20", 0.06)
        pz.add(scatola(9.0, 0.97, spp), legno(tinta), T(0, y, Hb - spp))
        # venature: due strisce scure sul piano
        for k, yy in enumerate((-0.22, 0.18)):
            pz.add(scatola(rnd.uniform(5, 8.6), 0.07, 0.006), legno(mescola("legno", "#7A4A20", 0.3)),
                   T(rnd.uniform(-0.2, 0.2), y + yy, Hb))
    pz.add(scatola(8.8, 5.8, 0.15), legno(mescola("legno", "ombra", 0.25)), T(0, 0, Hb - spp - 0.15))
    for x in (-4.0, 4.0):
        for y in (-2.5, 2.5):
            pz.add(scatola(0.5, 0.5, Hb - spp - 0.15), legno(mescola("legno", "ombra", 0.15)), T(x, y, 0))
    for y in (-2.5, 2.5):
        pz.add(scatola(7.6, 0.25, 0.3), legno(mescola("legno", "ombra", 0.15)), T(0, y, 0.6))
    # segni d'usura
    usura = legno("usura")
    for (x, y, r, k) in ((-2.6, 1.6, 0.55, 7), (2.9, -1.4, 0.45, 6), (1.2, 2.2, 0.35, 5),
                         (-3.6, -2.2, 0.3, 5), (3.4, 2.0, 0.4, 6)):
        poly = [(r * (0.7 + 0.3 * rnd.random()) * math.cos(TAU * j / k),
                 r * 0.6 * (0.7 + 0.3 * rnd.random()) * math.sin(TAU * j / k)) for j in range(k)]
        pz.add(prisma(poly, 0.008), usura, T(x, y, Hb) @ R(z=rnd.uniform(0, 180)))
    # morsa laterale (a sinistra, sul davanti)
    me = metallo("pietra")
    pz.add(scatola(1.4, 0.35, 0.7), me, T(-3.3, -3.18, Hb - 0.7))
    pz.add(scatola(1.4, 0.2, 0.7), me, T(-3.3, -3.0 + 0.08, Hb - 0.7))
    pz.add(tornio_z([(0.07, 0), (0.07, 0.6)], 8), me, T(-3.3, -3.35, Hb - 0.38) @ R(x=90))
    pz.add(tornio_z([(0.05, 0), (0.05, 1.0)], 6), me, T(-3.8, -3.9, Hb - 0.38) @ R(y=90))
    for xx in (-3.85, -2.75):
        pz.add(sfera(0.09, 6, 4), me, T(xx, -3.9, Hb - 0.38))
    # trucioli a riccio sparsi
    if trucioli:
        for (x, y) in ((-3.2, 0.4), (-2.4, -1.9), (3.6, 0.6), (2.2, 1.1), (-1.6, 2.4), (3.9, -2.4),
                       (-3.9, 2.3), (0.6, -2.5), (-2.9, -0.7)):
            truciolo(pz, rnd, T(x, y, Hb) @ R(z=rnd.uniform(0, 360)))
    return pz.oggetto("banco")


def cacciavite():
    """Cacciavite a croce lungo 1,8, manico a goccia corallo, coricato lungo X."""
    pz = Pezzi()
    prof = [(0.0, 0.0), (0.13, 0.02), (0.19, 0.16), (0.2, 0.32), (0.16, 0.6), (0.1, 0.78), (0.09, 0.82), (0.0, 0.84)]
    v, f = tornio_z(prof, 8)
    pz.add((v, f), smalto("corallo"))
    pz.add(tornio_z([(0.105, 0.7), (0.105, 0.84)], 8), metallo("argento"))
    pz.add(tornio_z([(0.045, 0.84), (0.045, 1.68), (0.0, 1.8)], 6), metallo("pietra"))
    for k in range(4):
        pz.add(scatola(0.014, 0.08, 0.11), metallo("pietra"), R(z=45 * (2 * k + 1)) @ T(0, 0.035, 1.66))
    ob = pz.oggetto("cacciavite")
    ob.data.transform(R(y=90))
    # coricato: il manico tocca il banco (raggio 0,2) e il gambo resta un po' sollevato
    ob.data.transform(R(y=-3.5))
    origine_alla_base(ob)
    return ob


def lampada(cono_luce=True):
    """Lampada da banco snodata turchese con il cono di luce calda al 20%."""
    pz = Pezzi()
    tq = smalto("turchese")
    me = metallo("argento")
    pz.add(tornio_z([(0.5, 0), (0.5, 0.08), (0.42, 0.14), (0.12, 0.16)], 12), tq)
    pz.add(sfera(0.09, 8, 4), me, T(0, 0, 0.18))
    # braccio basso inclinato all'indietro, gomito, braccio alto in avanti
    p0 = Vector((0, 0, 0.18))
    p1 = p0 + Vector((0.8, 0, 2.6))
    p2 = p1 + Vector((1.8, 0, -0.5))
    for a, b in ((p0, p1), (p1, p2)):
        d = b - a
        for off in (-0.05, 0.05):
            pz.add(cilindro(0.035, d.length, 6), tq, orienta(a + Vector((0, off, 0)), d, (0, 1, 0)))
    pz.add(sfera(0.08, 8, 4), me, T(*p1))
    pz.add(tornio_z([(0.04, 0), (0.04, 0.25)], 6), me, orienta(p1 + Vector((0, -0.12, 0)), (0, 1, 0), (0, 0, 1)))
    # molla sul braccio basso
    pz.add(cilindro(0.018, (p1 - p0).length * 0.7, 4), me,
           orienta(p0 + Vector((0.1, 0, 0.15)), p1 - p0, (0, 1, 0)))
    # paralume a cono, aperto verso il basso-avanti
    dir_luce = Vector((0.35, 0, -1)).normalized()
    pz.add(sfera(0.07, 6, 4), me, T(*p2))
    Mp = orienta(p2 + dir_luce * 0.05, -dir_luce, (0, 1, 0))
    pz.add(tornio_z([(0.42, -0.5), (0.36, -0.42), (0.14, -0.08), (0.1, 0.06), (0.0, 0.08)], 12), [tq] * 50, Mp)
    pz.add(sfera(0.13, 8, 4), mat("crema", 0.3, emis=4.0), Mp @ T(0, 0, -0.38))
    ob = pz.oggetto("lampada")
    if cono_luce:
        ap = p2 + dir_luce * 0.47
        lung = ap.z / -dir_luce.z            # il cono arriva fino al piano del banco
        cpz = Pezzi().add(tornio_z([(0.36, 0), (1.15, lung)], 16, tappo_giu=False, tappo_su=False),
                          mat("sole", 0.9, alfa=0.2, emis=0.15))
        cono = cpz.oggetto("cono-luce", ob)
        cono.matrix_basis = orienta(ap, dir_luce, (0, 1, 0))
    ob["direzione_luce"] = list(dir_luce)
    ob["testa_lampada"] = list(p2)
    return ob


def orologio_comodino():
    """Orologio tondo crema con le lancette (figlie, girano come timer)."""
    pz = Pezzi()
    cr = smalto("crema")
    r, prof = 0.55, 0.32
    pz.add(cilindro(r, prof, 16), cr, orienta((0, prof / 2, 0.68), (0, -1, 0), (0, 0, 1)))
    pz.add(toro(r, 0.045, 16, 4, fase=TAU / 8), smalto("corallo"),
           orienta((0, -prof / 2, 0.68), (0, -1, 0), (0, 0, 1)))
    pz.add(cilindro(r - 0.04, 0.01, 16), mat("#FFFBF2", 0.5), orienta((0, -prof / 2, 0.68), (0, -1, 0), (0, 0, 1)))
    for k in range(12):
        a = TAU * k / 12
        pz.add(scatola(0.035, 0.08 if k % 3 else 0.13, 0.015), mat("ombra", 0.6),
               orienta((0.43 * math.cos(a), -prof / 2 - 0.005, 0.68 + 0.43 * math.sin(a)), (0, -1, 0),
                       (math.cos(a), 0, math.sin(a))))
    # campanelle, martelletto e piedini
    for s in (-1, 1):
        Mb = T(0.33 * s, 0, 1.13) @ R(y=25 * s)
        pz.add(tornio_z([(0.2, 0), (0.18, 0.08), (0.1, 0.17), (0, 0.2)], 10), metallo("sole"), Mb)
        pz.add(cilindro(0.025, 0.12, 6), metallo("sole"), T(0.3 * s, 0, 1.08) @ R(y=25 * s))
        pz.add(sfera(0.08, 6, 4), mat("ombra", 0.5), T(0.32 * s, 0, 0.08))
        pz.add(cilindro(0.03, 0.12, 6), mat("ombra", 0.5), T(0.3 * s, 0, 0.1) @ R(y=-35 * s))
    pz.add(cilindro(0.02, 0.2, 6), metallo("sole"), T(0, 0, 1.2))
    pz.add(sfera(0.05, 6, 3), metallo("sole"), T(0, 0, 1.4))
    ob = pz.oggetto("orologio-comodino")
    for nome, l, w, ang in (("lancetta-ore", 0.27, 0.06, 300), ("lancetta-minuti", 0.4, 0.04, 30)):
        lp = Pezzi().add(scatola(w, l, 0.02), mat("ombra", 0.5), T(0, l / 2 - 0.05, 0))
        lp.add(cilindro(0.05, 0.025, 8), mat("ombra", 0.5))
        lo = lp.oggetto(nome, ob)
        lo.matrix_basis = orienta((0, -prof / 2 - 0.015 - (0.02 if "min" in nome else 0), 0.68),
                                  (0, -1, 0), (0, 0, 1)) @ R(z=-ang)
    return ob


def mensola(lung=6.0):
    pz = Pezzi()
    pz.add(scatola(lung, 0.9, SP), legno("legno"), T(0, 0, 0.6))
    for x in (-lung / 2 + 0.6, lung / 2 - 0.6):
        tri = [(0, 0), (0.0, 0.6), (0.75, 0.6)]
        pz.add(prisma(tri, 0.12), legno(mescola("legno", "ombra", 0.2)),
               orienta((x + 0.06, 0.37, 0), (-1, 0, 0), (0, 0, 1)))
    pz.add(scatola(lung, 0.08, 0.6), legno(mescola("legno", "ombra", 0.2)), T(0, 0.41, 0))
    ob = pz.oggetto("mensola")
    smussa(ob, 0.02)
    origine_alla_base(ob)
    return ob


# ---------------------------------------------------------------------------
# Esportazione glTF e posizioni delle viti
# ---------------------------------------------------------------------------
def esporta(radice, nome, animato=False):
    bpy.context.scene.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in gerarchia(radice):
        o.hide_render = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = radice
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=percorso, export_format="GLB", use_selection=True, export_apply=True,
        export_yup=True, export_animations=animato,
        export_animation_mode="NLA_TRACKS", export_optimize_animation_keep_anim_object=True,
        export_cameras=False, export_lights=False, export_materials="EXPORT")
    print("  %-18s %5d triangoli (%5d con le istanze)" % (nome, triangoli_unici(radice), triangoli(radice)))


def dati_viti(g):
    """Posizione (m, Y in alto come nel glTF), normale, colore e copertura di ogni vite."""
    bpy.context.view_layer.update()
    out = []
    for k, v in enumerate(g.viti):
        mw = v["oggetto"].matrix_world
        p = mw.translation
        n = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
        out.append({
            "id": k + 1, "nome": v["oggetto"].name, "colore": v["colore"],
            "impronta": IMPRONTE[v["colore"]], "arrugginita": v["arrugginita"],
            "asse": v["asse"], "coperta_da": v["coperta_da"],
            "posizione": [round(p.x, 4), round(p.z, 4), round(-p.y, 4)],
            "normale": [round(n.x, 3), round(n.z, 3), round(-n.y, 3)],
        })
    return out


def esporta_tutto():
    print("Esportazione dei modelli .glb")
    svuota_scena()
    # viti: i sei colori, l'arrugginita, la scia; animazioni svita (0,4 s) e volo
    rad_v = nuovo_vuoto("viti")
    viti_o = []
    for i, (col, st) in enumerate([(c, "") for c in COLORI_VITI] + [("corallo", "ruggine")]):
        ob = vite(col, st, True, nome="vite-" + (col if not st else "arrugginita"), genitore=rad_v)
        ob.location = (-1.8 + 0.6 * i, 0, 0)
        viti_o.append(ob)
    sc = scia()
    sc.parent = rad_v
    sc.location = (2.6, 0, 0.06)
    in_metri(rad_v)
    # animazioni (dopo il passaggio ai metri): svita = 180° e +0,2 in 0,4 s; volo = inclinata di 30°
    for ob in viti_o:
        p0 = ob.location.copy()
        su = Vector((0, 0, 0.2 * U))
        anima(ob, "svita", [(0, {"location": tuple(p0), "rotation_euler": (0, 0, 0)}),
                            (10, {"location": tuple(p0 + su), "rotation_euler": rad(0, 0, 180)})])
        anima(ob, "volo", [(0, {"location": tuple(p0 + su), "rotation_euler": rad(0, 0, 180)}),
                           (6, {"location": tuple(p0 + Vector((0, -0.6, 1.2)) * U),
                                "rotation_euler": rad(30, 0, 360)}),
                           (12, {"location": tuple(p0 + Vector((0, -1.2, 0.6)) * U),
                                 "rotation_euler": rad(30, 0, 540)})])
    esporta(rad_v, "vite", animato=True)
    svuota_scena()

    giochi = {}
    for nome, fabbrica in (("casetta-uccelli", casetta), ("trenino", trenino),
                           ("orologio-cucu", orologio_cucu), ("mulino", mulino)):
        svuota_scena()
        gioco = _ULTIMO_GIOCO.clear() or None
        radice = fabbrica()
        g = _giocattolo_di(radice)
        in_metri(radice)
        giochi[nome] = {"viti": dati_viti(g),
                        "assi": [o.name for o in radice.children if not o.name.startswith("uccellino")]}
        esporta(radice, nome)
    with open(os.path.join(USCITA, "viti.json"), "w", encoding="utf-8") as fh:
        json.dump({"nota": "metri, assi glTF (Y in alto, -Z verso il davanti); 'coperta_da' = asse che "
                           "copre la vite finché non cade; le viti sono figlie dell'asse 'asse'.",
                   "giocattoli": giochi}, fh, ensure_ascii=False, indent=1)
    print("  viti.json")

    svuota_scena()
    rad_s = nuovo_vuoto("scatolette")
    for i, col in enumerate(COLORI_VITI):
        ob = scatoletta(col)
        ob.parent = rad_s
        ob.location = (-2.75 + 1.1 * i, 0, 0)
        anima_coperchio(ob.children[0])
    in_metri(rad_s)
    esporta(rad_s, "scatoletta", animato=True)

    for nome, fabbrica in (("cassetto", lambda: cassetto(accesi="tutti")), ("banco", banco),
                           ("cacciavite", cacciavite), ("lampada", lampada),
                           ("orologio-comodino", orologio_comodino), ("mensola", mensola)):
        svuota_scena()
        ob = fabbrica()
        origine_alla_base(ob)
        in_metri(ob)
        esporta(ob, nome)
    svuota_scena()


# registro dei giocattoli costruiti (per ritrovare le viti dalla radice)
_ULTIMO_GIOCO = {}
_Giocattolo_fine = Giocattolo.fine


def _fine_registra(self):
    r = _Giocattolo_fine(self)
    _ULTIMO_GIOCO[r.name] = self
    return r


Giocattolo.fine = _fine_registra


def _giocattolo_di(radice):
    return _ULTIMO_GIOCO[radice.name]


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
def impostazioni_render(rx, ry):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = CAMPIONI
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"   # i colori #hex restano quelli
    sc.view_settings.look = "None"
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.render.image_settings.file_format = "PNG"


def mondo(colore, forza):
    w = bpy.data.worlds.get("Mondo") or bpy.data.worlds.new("Mondo")
    w.use_nodes = True
    bpy.context.scene.world = w
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*rgb(colore), 1)
    bg.inputs["Strength"].default_value = forza


def luce(nome, tipo, energia, colore, pos=None, dim=None, angolo=None, bersaglio=None):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = energia
    ld.color = rgb(colore)
    if dim is not None:
        if tipo == "SPOT":
            ld.shadow_soft_size = dim
        else:
            ld.size = dim
    if angolo is not None:
        if tipo == "SPOT":
            ld.spot_size = math.radians(angolo)
            ld.spot_blend = 0.6
        else:
            ld.angle = math.radians(angolo)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    if pos:
        ob.location = pos
    if bersaglio:
        punta(ob, bersaglio)
    return ob


def punta(ob, bersaglio):
    d = Vector(bersaglio) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(nome, pos, bersaglio, lente=50, orto=None):
    cd = bpy.data.cameras.new(nome)
    if orto:
        cd.type = "ORTHO"
        cd.ortho_scale = orto
    else:
        cd.lens = lente
    cd.clip_end = 500
    ob = bpy.data.objects.new(nome, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    punta(ob, bersaglio)
    bpy.context.scene.camera = ob
    return ob


def etichetta(testo, pos, dim, rot_x=0):
    cu = bpy.data.curves.new("et-" + testo, "FONT")
    cu.body = testo
    cu.align_x = "CENTER"
    cu.size = dim
    ob = bpy.data.objects.new("et-" + testo, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (math.radians(rot_x), 0, 0)
    ob.data.materials.append(mat("ombra", 1.0))
    return ob


def adatta(ob, misura):
    """Scala un modello perché la sua dimensione massima sia 'misura'."""
    ob.scale = (1, 1, 1)
    pts = punti_mondo(ob)
    dx = max(p.x for p in pts) - min(p.x for p in pts)
    dy = max(p.y for p in pts) - min(p.y for p in pts)
    dz = max(p.z for p in pts) - min(p.z for p in pts)
    k = misura / max(dx, dy * 0.8, dz)
    ob.scale = (k, k, k)
    return k


def colloca(ob, x, y, z=0.0):
    """Mette il modello con il centro dell'ingombro in (x, y) e appoggiato a z."""
    ob.location = (0, 0, 0)
    pts = punti_mondo(ob)
    cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2
    cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2
    ob.location = (x - cx, y - cy, z - min(p.z for p in pts))


def ruota_su_vite(asse, vite_ob, gradi):
    """Posa «dondola»: l'asse gira attorno all'unica vite rimasta."""
    bpy.context.view_layer.update()
    mw = vite_ob.matrix_world
    p = mw.translation.copy()
    n = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    Rm = Matrix.Rotation(math.radians(gradi), 4, n)
    pin = asse.parent.matrix_world.inverted() if asse.parent else Matrix()
    nuova = T(*p) @ Rm @ T(*(-p)) @ asse.matrix_world
    asse.matrix_basis = pin @ nuova


def togli_vite(g, vite_ob):
    """La vite è già stata svitata: tolta dal giocattolo."""
    bpy.data.objects.remove(vite_ob, do_unlink=True)


def grigia(vite_ob, colore):
    vite_ob.data = mesh_vite(colore, "grigio", False)


def render_modelli():
    """modelli.png: tutti i modelli in griglia, sfondo neutro, luce a tre punti."""
    svuota_scena()
    impostazioni_render(1080, 1080)
    mondo("#C4C4CC", 0.55)
    pav = Pezzi().add(scatola(80, 80, 0.01), mat("#D0D0D6", 1.0)).oggetto("pavimento")
    pav.location = (0, 0, -0.01)

    def vite_posa(col, posa):
        r = nuovo_vuoto("posa")
        v = vite(col, "ruggine" if posa == "ruggine" else "", True, genitore=r)
        if posa == "mezza":
            v.location = (0, 0, 0.2 + 0.57)
            v.rotation_euler = rad(0, 0, 180)
            # foro nel legno da cui esce la vite
            Pezzi().add(cilindro(0.3, 0.6, 12), legno("chiaro")).oggetto("legnetto", r)
        elif posa == "volo":
            v.location = (0, 0, 0.6)
            v.rotation_euler = rad(0, 30, 0)
            s = scia()
            s.parent = r
            s.location = (-0.12, 0, 0.66)
            s.rotation_euler = rad(0, -12, 0)
        else:
            v.location = (0, 0, 0.57)
        return r

    piccole = [(lambda c=c: vite_posa(c, "avvitata"), c) for c in COLORI_VITI]
    piccole += [(lambda: vite_posa("corallo", "ruggine"), "arrugginita"),
                (lambda: vite_posa("salvia", "mezza"), "mezza svitata"),
                (lambda: vite_posa("viola", "volo"), "in volo")]
    # quattro righe; ogni etichetta sta davanti al suo modello
    Y1, Y2, Y3, Y4 = 10.4, 4.0, -3.0, -10.2
    dy_et = 1.55

    def et(testo, x, y):
        etichetta(testo, (x, y - dy_et, 0.002), 0.34)

    # riga 1: le viti (sei colori, arrugginita, mezza svitata, in volo)
    for i, (fab, nome) in enumerate(piccole):
        ob = fab()
        x = -7.2 + 1.8 * i
        ob.scale = (2.1, 2.1, 2.1)
        colloca(ob, x, Y1)
        et(nome, x, Y1 + 0.5)
    # riga 2: i giocattoli
    toys = [(casetta, "casetta per uccelli", 3.2), (trenino, "trenino", 4.6),
            (orologio_cucu, "orologio a cucù", 3.5), (mulino, "mulino a vento", 3.8)]
    xs = [-6.3, -1.9, 2.4, 6.3]
    for (fab, nome, mis), x in zip(toys, xs):
        ob = fab()
        if nome == "orologio a cucù":
            g = _giocattolo_di(ob)
            g.uccellino.location.y -= 0.75          # l'uccellino fuori dalla porticina
        ob.rotation_euler.z = math.radians(-28 if nome != "trenino" else -18)
        adatta(ob, mis)
        colloca(ob, x, Y2)
        et(nome, x, Y2 - 1.2)
    # riga 3: scatolette (una chiusa), cassetto, orologio, cacciavite
    for i, col in enumerate(("corallo", "turchese", "rosa")):
        ob = scatoletta(col, aperta=(i != 1))
        ob.scale = (1.6, 1.6, 1.6)
        colloca(ob, -7.0 + 1.75 * i, Y3)
        if i == 0:
            for k, ang in enumerate((90, 210, 330)):
                a = math.radians(ang)
                v = vite("corallo", "", True, genitore=ob)
                v.location = (0.2 * math.cos(a), 0.2 * math.sin(a), 0.64)
                v.rotation_euler = (0.25 * math.sin(a), -0.25 * math.cos(a), k)
    et("scatolette di latta", -5.25, Y3 - 0.6)
    # 4 scomparti pieni su 5: resta un posto, quindi i pieni sono accesi in corallo
    cs = cassetto(accesi=(0, 1, 2, 3))
    for i in range(4):
        v = vite(["sole", "viola", "turchese", "rosa"][i], "", True, genitore=cs)
        v.location = (-1.25 + 0.784 * i, 0.0, 0.08 + 0.2)
        v.rotation_euler = rad(0, 76, 15 - 15 * i)
    cs.scale = (1.0, 1.0, 1.0)
    colloca(cs, -0.6, Y3)
    et("cassetto di riserva", -0.6, Y3 - 0.4)
    oc = orologio_comodino()
    oc.scale = (1.6, 1.6, 1.6)
    colloca(oc, 3.3, Y3)
    et("orologio", 3.3, Y3 - 0.4)
    cv = cacciavite()
    cv.rotation_euler.z = math.radians(-30)
    cv.scale = (1.4, 1.4, 1.4)
    colloca(cv, 6.6, Y3)
    et("cacciavite", 6.6, Y3 - 0.4)
    # riga 4: banco, lampada, mensola, pose delle assi
    bc = banco()
    adatta(bc, 4.6)
    colloca(bc, -6.0, Y4)
    et("banco da falegname", -6.0, Y4 - 1.2)
    lp = lampada()
    lp.rotation_euler.z = math.radians(-35)
    adatta(lp, 2.6)
    colloca(lp, -2.0, Y4)
    et("lampada", -2.0, Y4 - 1.2)
    ms = mensola()
    adatta(ms, 3.0)
    colloca(ms, 1.9, Y4)
    et("mensola", 1.9, Y4 - 1.2)
    # asse che dondola appesa a una vite sola (su un pannello) e asse caduta
    rr = nuovo_vuoto("pose-assi")
    pann = asse_mesh("pannello", rett(1.0, 2.0, 0), "chiaro")
    pann.parent = rr
    pann.matrix_basis = parete((-0.4, 0.3, 0), (0, -1, 0))
    a1 = asse_mesh("asse-dondola", rett(1.6, 0.55), "turchese")
    a1.parent = rr
    a1.matrix_basis = parete((-0.4 + 0.55, 0.3 - SP, 1.45), (0, -1, 0)) @ R(z=0)
    v1 = vite("sole", "", False, genitore=a1)
    v1.location = (-0.55, 0.0, SP)
    ruota_su_vite(a1, v1, -20)
    a2 = asse_mesh("asse-caduta", rett(1.6, 0.55), "corallo")
    a2.parent = rr
    a2.matrix_basis = T(0.9, -0.7, 0.0) @ R(z=15) @ T(0, 0, 0) @ R(y=6) @ T(0, 0, 0.08)
    rr.scale = (1.25, 1.25, 1.25)
    colloca(rr, 6.2, Y4)
    et("assi: dondola / caduta", 6.2, Y4 - 1.2)

    elev = 36
    d = 40
    tgt = (0, -0.6, 0.8)
    camera("CameraModelli", (0, tgt[1] - d * math.cos(math.radians(elev)), tgt[2] + d * math.sin(math.radians(elev))),
           tgt, orto=19.4)
    luce("Chiave", "AREA", 2600, "#FFF1DD", pos=(-11, -11, 15), dim=9, bersaglio=(0, 0, 0))
    luce("Riempimento", "AREA", 900, "#DDE6FF", pos=(13, -9, 7), dim=12, bersaglio=(0, 0, 0))
    luce("Controluce", "AREA", 1800, "#FFFFFF", pos=(2, 15, 11), dim=10, bersaglio=(0, 0, 0))
    bpy.context.scene.render.filepath = os.path.join(USCITA, "modelli.png")
    bpy.ops.render.render(write_still=True)
    print("render: modelli.png")


def render_scena():
    """scena.png: la partita vista sul telefono (720 x 1280, verticale)."""
    svuota_scena()
    impostazioni_render(720, 1280)
    mondo("#3A2F3F", 0.35)
    rnd = random.Random(4)
    # muro di fondo e pavimento
    muro = Pezzi().add(scatola(30, 0.3, 20), legno("#5B4A63")).oggetto("muro")
    muro.location = (0, 3.4, -6)
    pavimento = Pezzi().add(scatola(40, 40, 0.1), legno("#4A3B45")).oggetto("pavimento")
    pavimento.location = (0, 0, -3.1)
    bc = banco()
    bc.location = (0, -0.95, -3.0)                   # piano a z = 0; il bordo davanti regge il cassetto
    # mensola con i giocattoli già smontati (collezione)
    ms = mensola(7.0)
    ms.location = (0, 2.8, 3.1)
    ztop = 3.1 + 0.75
    for fab, x, k in ((casetta, -1.55, 0.42), (trenino, 1.05, 0.3)):
        t = fab()
        t.scale = (k, k, k)
        colloca(t, x, 2.85, ztop)
    # orologio da comodino (timer) a destra, lampada a sinistra
    oc = orologio_comodino()
    oc.location = (2.0, 1.9, 0)
    oc.rotation_euler.z = math.radians(-22)
    oc.scale = (0.8, 0.8, 0.8)
    lp = lampada()
    lp.location = (-3.7, 1.7, 0)
    lp.rotation_euler.z = math.radians(-24)
    # il giocattolo in gioco: orologio a cucù, a metà smontaggio
    cu = orologio_cucu()
    g = _giocattolo_di(cu)
    cu.location = (0.15, 0.35, 0)
    cu.rotation_euler.z = math.radians(-12)
    bpy.context.view_layer.update()
    per_asse = {}
    for v in g.viti:
        per_asse.setdefault(v["asse"], []).append(v)
    # la falda sinistra ha una vite sola: dondola
    falda = g.assi["tetto-sinistro"]
    vs = per_asse["tetto-sinistro"]
    for v in vs[1:]:
        togli_vite(g, v["oggetto"])
    ruota_su_vite(falda, vs[0]["oggetto"], 20)
    # il fregio è già caduto sul banco: le viti sotto si sono liberate
    fregio = g.assi["fregio-foglie"]
    for v in per_asse["fregio-foglie"]:
        togli_vite(g, v["oggetto"])
    mwf = fregio.matrix_world.copy()
    fregio.parent = None
    fregio.matrix_world = T(-1.85, 0.1, 0.0) @ R(z=-62) @ R(x=0)   # a sinistra, sotto la lampada
    bpy.context.view_layer.update()
    pts = [fregio.matrix_world @ vv.co for vv in fregio.data.vertices]
    fregio.location.z -= min(p.z for p in pts)
    # un paio di viti già tolte, una mezza svitata
    for nome in ("quadrante", "piede"):
        togli_vite(g, per_asse[nome][0]["oggetto"])
    mezza = per_asse["frontale"][2]["oggetto"]
    col_m = per_asse["frontale"][2]["colore"]
    mezza.data = mesh_vite(col_m, "", True)
    mezza.matrix_basis = mezza.matrix_basis @ T(0, 0, 0.2) @ R(z=180)
    # viti coperte (falda destra sopra il frontale): in grigio
    for v in g.viti:
        if v["coperta_da"] and v["coperta_da"] != "fregio-foglie":
            grigia(v["oggetto"], v["colore"])
    # scatolette in fondo allo schermo e coda a destra
    yS, zS = -2.15, 0.0
    tins = []
    for i, (col, piene) in enumerate((("corallo", 2), ("salvia", 1), ("viola", 0))):
        ob = scatoletta(col)
        ob.location = (-1.25 + 1.25 * i, yS, zS)
        ob.scale = (1.15, 1.15, 1.15)
        # coperchio ribaltato all'indietro (165°): non copre il giocattolo sopra
        for c in ob.children:
            if c.name.startswith("coperchio"):
                c.rotation_euler.x = math.radians(-165)
        tins.append(ob)
        for k in range(piene):
            a = math.radians((90, 210, 330)[k])
            v = vite(col, "", True, genitore=ob)
            v.location = (0.2 * math.cos(a), 0.2 * math.sin(a), 0.6)
            v.rotation_euler = (0.25 * math.sin(a), -0.25 * math.cos(a), k)
    for i, col in enumerate(("turchese", "sole")):
        q = scatoletta(col, aperta=False)
        q.scale = (0.55, 0.55, 0.55)
        q.location = (2.05, yS + 0.5 - 0.7 * i, 0)
    # cassetto di riserva davanti, quasi pieno: gli scomparti si illuminano
    cs = cassetto(accesi=(0, 1, 2, 3))
    cs.location = (0.0, -3.35, 0.0)
    cs.scale = (1.05, 1.05, 1.05)
    for i, col in enumerate(("rosa", "sole", "turchese", "rosa")):
        v = vite(col, "", True, genitore=cs)
        v.location = (-1.58 + 0.785 * i, 0.04, 0.14)
        v.rotation_euler = rad(90, 0, 25 + 37 * i)
    # vite in volo verso la scatoletta corallo, inclinata di 30°, con la scia dietro
    pv = Vector((-1.15, -1.95, 2.5))
    da = Vector((-0.45, -0.2, 3.3))                    # da dove è partita (il giocattolo)
    vv = vite("corallo", "", True)
    vv.location = pv
    vv.rotation_euler = rad(-30, -25, 0)
    sc = scia(lung=1.6, larg=0.26, colore="corallo")   # lunga e sottile: non sembra un aeroplanino
    sc.location = pv + Vector((0, 0, 0.06))
    sc.rotation_euler = (pv - da).to_track_quat("X", "Z").to_euler()
    # cacciavite appoggiato sul banco
    cv = cacciavite()
    cv.location = (2.6, -0.4, 0)
    cv.rotation_euler.z = math.radians(205)

    # luce calda della lampada da sinistra (sopra, morbida) + riempimento freddo
    tl = Vector(lp["testa_lampada"])
    Mw = lp.matrix_world
    pos_l = Mw @ tl
    luce("Lampada", "SPOT", 900, "#FFD9A0", pos=tuple(pos_l + Vector((0, 0, -0.35))), dim=0.6, angolo=110,
         bersaglio=(0.3, -0.6, 0))
    luce("Calda", "AREA", 900, "#FFD9A0", pos=(-7, -4, 8), dim=6, bersaglio=(0.5, -0.5, 0.5))
    luce("Riempimento", "AREA", 350, "#C8D4FF", pos=(8, -8, 5), dim=8, bersaglio=(0, 0, 0.5))
    luce("Controluce", "AREA", 300, "#FFE6C8", pos=(1, 6, 7), dim=6, bersaglio=(0, 0, 1))
    # camera isometrica, 30° dall'alto
    elev = 30
    d = 40
    tgt = Vector((0.2, 0.25, 2.2)) + 0.35 * Vector((0, 0.5, 0.866))
    camera("CameraGioco", tuple(tgt + Vector((0, -d * math.cos(math.radians(elev)), d * math.sin(math.radians(elev))))),
           tuple(tgt), orto=5.3)
    bpy.context.scene.camera.data.sensor_fit = "HORIZONTAL"
    bpy.context.scene.render.filepath = os.path.join(USCITA, "scena.png")
    bpy.ops.render.render(write_still=True)
    print("render: scena.png")


# ---------------------------------------------------------------------------
def principale():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    solo = [a for a in sys.argv[1:] if a in ("glb", "modelli", "scena")] or ["glb", "modelli", "scena"]
    if "glb" in solo:
        esporta_tutto()
    if "modelli" in solo:
        render_modelli()
    if "scena" in solo:
        render_scena()


if __name__ == "__main__":
    principale()
