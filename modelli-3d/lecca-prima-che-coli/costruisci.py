"""
Lecca Prima che Coli - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                 # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova         # render piccoli e veloci
    python costruisci.py --uscita DIR    # scrive in DIR invece che accanto allo script
    python costruisci.py --solo modelli  # solo modelli.png (oppure: scena, glb)
    python costruisci.py --posto NOME    # la scena in un altro posto: lungomare, lunapark, rifugio, festa

Si modella in unità di gioco: 1 unità = 100 punti dello schermo 360 x 640 (l'inquadratura è 3,6 x 6,4).
z è l'altezza, chi guarda sta dalla parte di -y. Il cono ha la punta in (0, 0, 0); lingua, sole, mano e
gelataio guardano verso -y, gli animali verso +x.

Ogni funzione di modello (cono, pallina, lingua, mano, ottavio, vespa, ...) restituisce un Costruttore:
.mesh(nome) ne fa una mesh. Le pose dello stesso modello hanno la stessa topologia e nei .glb diventano
shape key; ciò che in una posa non si vede è ridotto a un punto dentro il corpo.
Importando il file non parte nessun lavoro: tutto sta sotto main().
"""

import bpy
import bmesh
import math
import os
import random
import sys
from mathutils import Matrix, Vector, noise

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))


def _opzione(nome, normale=None):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else normale


PROVA = "--prova" in sys.argv
USCITA = _opzione("--uscita", QUI)
SOLO = _opzione("--solo")
POSTO = _opzione("--posto", "lungomare")
CAMPIONI = 16 if PROVA else 64
FILI = 2
rad = math.radians

# Palette «Ferragosto alle tre»
COL = {
    "mare": "#5FD3D0", "cielo": "#FFD9BF", "panna": "#FFF9EC", "corallo": "#FF6B7A",
    "fragola": "#FF8FA8", "pistacchio": "#A9D47F", "limone": "#FFF07A", "menta": "#7FE0C8",
    "crema": "#FFE2A8", "stracciatella": "#FFF9EC", "cioccolato": "#5A3A2E",
    "cialda": "#E3A857", "solco": "#B87A33", "mollica": "#F6CF8C",
    "caramello": "#A85B2E", "orecchie": "#7A3D1E", "lavanda": "#A79AD6", "inchiostro": "#34304A",
    "allarme": "#FF8A3D", "pelle": "#F0B48A", "pelle_scura": "#D99A6C", "unghia": "#FFDCC4",   # più chiara: resa dalla luce torna #D99A6C
    "sole": "#FFD84A", "raggi": "#FFB938", "nuvola": "#FFFDF8", "vespa": "#FFC21A",
    "turchese": "#2FB8B5", "becco": "#F6C044", "lente": "#3F78E0", "notte": "#2E3F8F", "bianco": "#FFFFFF",
    "legno": "#C08A5A", "sabbia": "#FFE9C4", "ghiaccio": "#CDEBFF",
}


def lineare(h):
    """Da colore esadecimale sRGB a RGBA lineare (quello che vuole il Principled)."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mescola(h1, h2, t):
    """Colore a metà strada (t da 0 a 1) fra due colori, dati per nome o in esadecimale."""
    h1, h2 = COL.get(h1, h1), COL.get(h2, h2)
    a = [int(h1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(h2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02X" % round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# Velo dei fondali: (colore, quanto). I pezzi dietro si stingono verso il cielo, così il cono si stacca.
VELO = [None]


def mat(col, rough=0.6, emis=0.0, metal=0.0):
    """Materiale Principled a colore pieno, riusato quando esiste già."""
    h = COL.get(col, col)
    if VELO[0]:
        h = mescola(h, *VELO[0])
        emis = emis or 0.22                 # i pezzi lontani sono quasi senza ombre
    nome = "%s_%d_%d_%d" % (h.lstrip("#"), rough * 100, emis * 100, metal * 100)
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lineare(h)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = lineare(h)
        b.inputs["Emission Strength"].default_value = emis
    m.diffuse_color = lineare(h)
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh e solidi di base
# ---------------------------------------------------------------------------
class Costruttore:
    """Accumula vertici e facce colorate; .mesh() ne fa una mesh sola."""

    def __init__(self):
        self.v, self.f, self.m, self.liscio = [], [], [], []

    def agg(self, solido, materiale, M=None, liscio=False):
        """Aggiunge un solido (vertici, facce). materiale: nome di colore, materiale, o lista (uno per faccia)."""
        verts, facce = solido
        o = len(self.v)
        self.v += [tuple(M @ Vector(p)) if M is not None else tuple(p) for p in verts]
        for i, fa in enumerate(facce):
            self.f.append([o + k for k in fa])
            m = materiale[i] if isinstance(materiale, list) else materiale
            self.m.append(mat(m) if isinstance(m, str) else m)
            self.liscio.append(liscio)
        return self

    def unisci(self, altro, M=Matrix.Identity(4)):
        o = len(self.v)
        self.v += [tuple(M @ Vector(p)) for p in altro.v]
        self.f += [[o + k for k in fa] for fa in altro.f]
        self.m += altro.m
        self.liscio += altro.liscio
        return self

    def base(self):
        return min(p[2] for p in self.v)

    def appoggia(self):
        """Porta l'origine alla base: z minima = 0."""
        z = self.base()
        self.v = [(p[0], p[1], p[2] - z) for p in self.v]
        return self

    def triangoli(self):
        return sum(len(f) - 2 for f in self.f)

    def mesh(self, nome):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        mats = list(dict.fromkeys(self.m))
        for m in mats:
            me.materials.append(m)
        for p, m, l in zip(me.polygons, self.m, self.liscio):
            p.material_index = mats.index(m)
            p.use_smooth = l
        bm = bmesh.new()                       # normali verso l'esterno, isola per isola
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.update()
        return me


def da_bm(bm):
    bm.verts.index_update()
    v = [tuple(x.co) for x in bm.verts]
    f = [[x.index for x in fa.verts] for fa in bm.faces]
    bm.free()
    return v, f


def sfera(seg=8, anelli=6, r=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anelli, radius=r)
    return da_bm(bm)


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


def scatola(sx, sy, sz, smusso=0.0, seg=1):
    """Parallelepipedo centrato nell'origine, con smusso facoltativo."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if smusso > 0:
        bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=smusso,
                        segments=seg, profile=0.5, affect="EDGES")
    return da_bm(bm)


def tornio(profilo, seg=8, sfasa=0.5):
    """Solido di rotazione attorno a z. profilo = [(z, r)], primo e ultimo r = 0 (poli)."""
    v, f = [], []
    anelli = []
    for z, r in profilo:
        if r == 0:
            anelli.append([len(v)])
            v.append((0, 0, z))
        else:
            idx = []
            for k in range(seg):
                a = 2 * math.pi * (k + sfasa) / seg
                idx.append(len(v))
                v.append((r * math.cos(a), r * math.sin(a), z))
            anelli.append(idx)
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
    return v, f


def prisma(contorno, spess, retro=True, senza_lato=None):
    """Estrude un contorno 2D (x, z) lungo y, centrato in y = 0 (faccia davanti a -y).
    retro=False toglie la faccia dietro, senza_lato toglie un fianco (per le parti nascoste)."""
    n = len(contorno)
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    f = [list(range(n))]
    if retro:
        f.append(list(reversed(range(n, 2 * n))))
    for i in range(n):
        if i == senza_lato:
            continue
        j = (i + 1) % n
        f.append([i, j, j + n, i + n])
    return v, f


def orienta(direzione):
    """Matrice di rotazione che porta l'asse z sulla direzione data."""
    return Vector((0, 0, 1)).rotation_difference(Vector(direzione).normalized()).to_matrix().to_4x4()


T = Matrix.Translation


def Sc(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def Rx(g):
    return Matrix.Rotation(rad(g), 4, "X")


def Ry(g):
    return Matrix.Rotation(rad(g), 4, "Y")


def Rz(g):
    return Matrix.Rotation(rad(g), 4, "Z")


def tubo(percorso, raggi, lati=7):
    """Tubo lungo una polilinea, con le punte arrotondate da una piccola calotta."""
    pts = [Vector(p) for p in percorso]
    raggi = list(raggi)
    d0, d1 = (pts[0] - pts[1]).normalized(), (pts[-1] - pts[-2]).normalized()
    pts = [pts[0] + d0 * raggi[0] * 0.6] + pts + [pts[-1] + d1 * raggi[-1] * 0.6]
    raggi = [raggi[0] * 0.62] + raggi + [raggi[-1] * 0.62]
    n = len(pts)
    dirz = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    rif = Vector((0, -1, 0)) if abs(dirz[0].y) < 0.9 else Vector((1, 0, 0))
    N = (rif - dirz[0] * rif.dot(dirz[0])).normalized()
    v, f = [], []
    for i in range(n):
        if i:
            N = dirz[i - 1].rotation_difference(dirz[i]) @ N
            N = (N - dirz[i] * N.dot(dirz[i])).normalized()
        B = dirz[i].cross(N)
        for k in range(lati):
            a = 2 * math.pi * k / lati
            v.append(tuple(pts[i] + (N * math.cos(a) + B * math.sin(a)) * raggi[i]))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
    f.append(list(reversed(range(lati))))
    f.append([(n - 1) * lati + k for k in range(lati)])
    return v, f


def nastro(percorso, larghezze, spessori, norm=(0, -1, 0), lati=8, solco=0.0):
    """Striscia bombata lungo una polilinea: il lato largo è perpendicolare a norm.
    solco > 0 incava la linea di mezzo sul davanti (la lingua)."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    v, f = [], []
    lato0 = None
    for i in range(n):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        lato = d.cross(Vector(norm))
        lato = lato.normalized() if lato.length > 1e-3 else lato0
        if lato0 is not None and lato.dot(lato0) < 0:
            lato = -lato
        lato0 = lato
        su = lato.cross(d).normalized()
        for k in range(lati):
            a = 2 * math.pi * k / lati + math.pi / 2
            s = spessori[i] * (1 - solco if k == 0 else 1)
            v.append(tuple(pts[i] + lato * math.cos(a) * larghezze[i] + su * math.sin(a) * s))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
    f.append(list(reversed(range(lati))))
    f.append([(n - 1) * lati + k for k in range(lati)])
    return v, f


def anello(R, r, seg=16, lati=5):
    """Ciambella nel piano xy."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(lati):
            b = 2 * math.pi * k / lati
            q = R + r * math.cos(b)
            v.append((q * math.cos(a), q * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        for k in range(lati):
            j, l = (i + 1) % seg, (k + 1) % lati
            f.append([i * lati + k, j * lati + k, j * lati + l, i * lati + l])
    return v, f


def disco(r, n=12, spess=0.02, rx=1.0, rz=1.0):
    """Disco sottile nel piano xz, con la faccia verso -y."""
    return prisma([(r * rx * math.cos(2 * math.pi * k / n), r * rz * math.sin(2 * math.pi * k / n))
                   for k in range(n)], spess)


def spicchi(profilo, seg, colori, passo=1, sfasa=0.0):
    """Solido di rotazione con i colori che si alternano ogni `passo` spicchi: (solido, lista colori)."""
    v, f = tornio(profilo, seg, sfasa)
    cols = []
    for i in range(len(f)):
        cols.append(colori[((i % seg) // passo) % len(colori)])
    return (v, f), cols


def goccia_solida(r=0.1, lati=8):
    """Goccia con la punta in alto, centro della pancia nell'origine."""
    return tornio([(-r, 0), (-r * 0.75, r * 0.65), (0, r), (r * 0.7, r * 0.72), (r * 1.5, r * 0.28), (r * 2.1, 0)], lati)


NULLA = Sc(1e-4, 1e-4, 1e-4)      # riduce a un punto ciò che una posa non mostra


# ---------------------------------------------------------------------------
# CONO, PALLINE, GUARNIZIONI
# ---------------------------------------------------------------------------
ALTO_CONO, R_ORLO, R_PUNTA = 2.4, 0.65, 0.13


def raggio_cono(z):
    return R_PUNTA + (R_ORLO - 0.03 - R_PUNTA) * z / ALTO_CONO


def _cialda():
    """Parete a rombi incisi: 16 facce, il disegno si ripete ogni 45 gradi. Chiusa, per poterla mordere."""
    LIV = 14
    q = (raggio_cono(ALTO_CONO - 0.12) / R_PUNTA) ** (1 / LIV)
    alt = [(R_PUNTA * q ** j - R_PUNTA) / (raggio_cono(1) - R_PUNTA) for j in range(LIV + 1)]

    def punto(u, z, su=0.0):
        a, r = rad(22.5 * u), raggio_cono(z) + su
        return Vector((r * math.cos(a), r * math.sin(a), z))

    c = Costruttore()
    for j in range(LIV + 1):
        for i in range(16):
            if (i + j) % 2:
                continue
            su, giu = min(j + 1, LIV), max(j - 1, 0)
            uv = [(i, alt[giu]), (i + 1, alt[j]), (i, alt[su]), (i - 1, alt[j])]
            cu, cz = i, (alt[giu] + alt[su]) / 2
            giro = []
            for t, h in ((1.0, 0.0), (0.84, 0.0), (0.72, 0.035)):
                giro.append([punto(cu + (u - cu) * t, cz + (z - cz) * t, h) for u, z in uv])
            v = [tuple(p) for g in giro for p in g]
            f, col = [], []
            for a in range(2):
                for k in range(4):
                    l = (k + 1) % 4
                    f.append([a * 4 + k, a * 4 + l, a * 4 + 4 + l, a * 4 + 4 + k])
                    col.append("solco" if a == 0 else "cialda")
            f += [[8, 9, 10], [8, 10, 11]]
            col += ["cialda", "cialda"]
            c.agg((v, f), col)
    return c


def cono(morso=False):
    """Cono di cialda alto 2,4. Il disegno si ripete ogni 45 gradi: bastano le rotazioni 0 e 22,5."""
    c = _cialda()
    z1 = ALTO_CONO - 0.12
    r1 = raggio_cono(z1)
    # orlo spesso, conca interna e punta: un solo pezzo rivoltato, chiuso
    prof = [(z1, r1), (z1 + 0.0, R_ORLO), (ALTO_CONO, R_ORLO + 0.02), (ALTO_CONO, R_ORLO - 0.07),
            (1.0, raggio_cono(1.0) - 0.07), (0.9, 0)]
    v, f = tornio(prof, 16, 0.0)
    c.agg((v, f), ["cialda"] * 48 + ["solco"] * (len(f) - 48))
    v, f = [(R_PUNTA * math.cos(rad(22.5 * k)), R_PUNTA * math.sin(rad(22.5 * k)), 0) for k in range(16)], [list(range(16))]
    c.agg((v, f), "solco")
    if morso:
        c = _mordi(c)
    # tovagliolino: otto punte, una ogni 45 gradi
    v, f = [], []
    for k in range(16):
        a = rad(22.5 * k)
        for z, s in ((0.0, 0.058), (0.75, 0.060), (1.42 if k % 2 == 0 else 1.12, 0.068)):
            r = raggio_cono(z) + s
            v.append((r * math.cos(a), r * math.sin(a), z))
    for k in range(16):
        l = (k + 1) % 16
        for h in range(2):
            f.append([k * 3 + h, l * 3 + h, l * 3 + h + 1, k * 3 + h + 1])
    c.agg((v, f), ["panna" if (k // 2) % 2 == 0 else "bianco" for k in range(32)])
    return c


def _mordi(c):
    """Toglie il morso dall'orlo con tre sfere (booleana), poi rilegge la mesh nel Costruttore."""
    me = c.mesh("intero")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("intero", me)
    den = Costruttore()
    for x, y, z, r in ((0.62, -0.35, 2.36, 0.40), (0.20, -0.62, 2.28, 0.40), (-0.25, -0.68, 2.46, 0.36), (0.72, 0.1, 2.5, 0.3)):
        den.agg(ico(2, r), "mollica", T((x, y, z)))
    od = bpy.data.objects.new("denti", den.mesh("denti"))
    sc = bpy.context.scene
    sc.collection.objects.link(ob)
    sc.collection.objects.link(od)
    m = ob.modifiers.new("morso", "BOOLEAN")
    m.object, m.operation, m.solver = od, "DIFFERENCE", "EXACT"
    m.use_self = True
    m.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get()
    ris = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    out = Costruttore()
    out.v = [tuple(v.co) for v in ris.vertices]
    for p in ris.polygons:
        out.f.append(list(p.vertices))
        out.m.append(ris.materials[p.material_index] or mat("mollica"))
        out.liscio.append(False)
    for o in (ob, od):
        bpy.data.objects.remove(o)
    return out


GUSTI = ("limone", "crema", "pistacchio", "stracciatella", "fragola", "menta")


def pallina(gusto="pistacchio", scavi=(), colore=None):
    """Pallina larga 1,5: sfera schiacciata con la gonna irregolare, base a z = 0.
    scavi: [(gradi, quanto 0-1)], solo per la scena (nel gioco gli scavi li fa il canvas)."""
    seme = list(GUSTI).index(gusto) * 7.3 if gusto in GUSTI else 50.0
    rnd = random.Random(int(seme * 10) + 5)
    col = colore or COL[gusto]
    SEG, FASCE = 30, 13
    granita = gusto == "menta"
    asp = 0.055 if granita else 0.016
    v, f = [], []
    sup = {}

    def r_z(a, t):
        """t da 0 (cima) a 1 (sotto): raggio e altezza lungo il profilo, con la gonna dove t vale 0,68-0,85."""
        n1 = noise.noise(Vector((math.cos(a) * 1.7 + seme, math.sin(a) * 1.7, 0.3)))
        n2 = noise.noise(Vector((math.cos(a) * 4.2 + seme, math.sin(a) * 4.2, 3.0)))
        if t <= 0.68:
            fi = t / 0.68 * rad(104)
            r, z = 0.665 * math.sin(fi), 0.50 + 0.66 * math.cos(fi)
        else:
            s = (t - 0.68) / 0.32
            r0, z0 = 0.665 * math.sin(rad(104)), 0.50 + 0.66 * math.cos(rad(104))
            P = [(r0, z0), (0.735, 0.27), (0.755, 0.15), (0.66, 0.055), (0.30, 0.0)]
            x = s * 4
            i = min(int(x), 3)
            r = P[i][0] + (P[i + 1][0] - P[i][0]) * (x - i)
            z = P[i][1] + (P[i + 1][1] - P[i][1]) * (x - i)
            peso = math.sin(math.pi * min(1, s * 1.1)) if s < 0.9 else 0
            r += peso * (0.035 * n2 * 2 + 0.02)
            z += peso * (0.10 * n1 + 0.09 * n2)
        r *= 1 + 0.035 * n1
        for g, q in scavi:
            d = abs((math.degrees(a) - g + 180) % 360 - 180)
            if d < 50 and 0.12 < t < 0.95:
                r *= 1 - 0.42 * q * math.cos(rad(d * 1.8)) ** 0.7 * math.sin(math.pi * (t - 0.12) / 0.83) ** 0.6
        return r, z

    v.append((0, 0, r_z(0, 0)[1]))
    for i in range(1, FASCE + 1):
        t = i / FASCE
        for k in range(SEG):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / SEG
            r, z = r_z(a, t)
            r += rnd.uniform(-asp, asp)
            z += rnd.uniform(-asp, asp) * (0.6 if t < 0.95 else 0)
            v.append((r * math.cos(a), r * math.sin(a), max(0, z)))
            sup[(i, k)] = Vector(v[-1])
    for k in range(SEG):
        f.append([0, 1 + k, 1 + (k + 1) % SEG])
    for i in range(1, FASCE):
        A, B = 1 + (i - 1) * SEG, 1 + i * SEG
        for k in range(SEG):
            l = (k + 1) % SEG
            if i % 2:
                f += [[A + k, B + k, B + l], [A + k, B + l, A + l]]
            else:
                f += [[A + k, B + k, A + l], [A + l, B + k, B + l]]
    f.append([1 + (FASCE - 1) * SEG + k for k in range(SEG)])
    # la gonna è un filo più chiara e il gelato scavato mostra il cuore più chiaro
    cols = []
    chiaro, cuore = mescola(col, "#FFFFFF", 0.22), mescola(col, "#FFFFFF", 0.5)
    for fa in f:
        p = sum((Vector(v[i]) for i in fa), Vector()) / len(fa)
        g = math.degrees(math.atan2(p.y, p.x))
        dentro = any(abs((g - gs + 180) % 360 - 180) < 38 * q and 0.2 < p.z < 0.95 for gs, q in scavi)
        c1 = cuore if dentro else (chiaro if p.z < 0.24 or (granita and rnd.random() < 0.3) else col)
        cols.append(mat(c1, 0.35 if granita else 0.5))
    c = Costruttore()
    c.agg((v, f), cols, liscio=False)

    # pezzetti del gusto, appoggiati sulla superficie
    def pezzi(n, solido, colori, incasso=0.0, rmin=2, rmax=8):
        for _ in range(n):
            i, k = rnd.randint(rmin, rmax), rnd.randrange(SEG)
            p = sup[(i, k)]
            nv = (p - Vector((0, 0, 0.48))).normalized()
            M = T(p + nv * incasso) @ orienta(nv) @ Rz(rnd.uniform(0, 360))
            c.agg(solido(), rnd.choice(colori), M)
    if gusto == "pistacchio":
        pezzi(20, lambda: ico(1, rnd.uniform(0.035, 0.055)), ["#6E9A48", "#8A5A3C", "#7FB053"])
    elif gusto == "stracciatella":
        pezzi(26, lambda: scatola(rnd.uniform(0.09, 0.19), 0.045, 0.045), ["cioccolato"])
    elif gusto == "fragola":
        pezzi(14, lambda: ico(1, rnd.uniform(0.04, 0.065)), ["#E8486A", "#F0607E"], -0.008)
        pezzi(16, lambda: scatola(0.045, 0.02, 0.03), ["limone"])
    elif gusto == "limone":
        pezzi(18, lambda: scatola(rnd.uniform(0.07, 0.11), 0.022, 0.03), ["#F2C93A", "#FFFBD0"])
    elif gusto == "crema":
        pezzi(16, lambda: ico(1, 0.017), ["#A8743A"])
    elif gusto == "menta":
        pezzi(26, lambda: da_scala(ico(1, 0.075), (0.7, 0.7, 1.15)), ["#D8FFF4", "#A9F2E0", "#5CCDB4"], -0.01)
    return c


def da_scala(solido, s):
    v, f = solido
    return [(x * s[0], y * s[1], z * s[2]) for x, y, z in v], f


def pallina_spiaccicata():
    """Pallina caduta: una frittella con gli schizzi, bianca da tingere col colore del gusto."""
    rnd = random.Random(4)
    SEG = 26
    v, f = [(0, 0, 0.42)], []
    prof = [(0.28, 0.40), (0.50, 0.30), (0.68, 0.16), (0.95, 0.09), (0.98, 0.0)]
    for i, (r, z) in enumerate(prof):
        for k in range(SEG):
            a = 2 * math.pi * k / SEG
            lobo = 1 + (0.22 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1))) + 0.10 * math.cos(5 * a)) * (i / 3)
            v.append((r * lobo * math.cos(a), r * lobo * math.sin(a), max(0, z + rnd.uniform(-.015, .015) * (i < 4))))
    f += [[0, 1 + k, 1 + (k + 1) % SEG] for k in range(SEG)]
    for i in range(len(prof) - 1):
        for k in range(SEG):
            a, b = 1 + i * SEG + k, 1 + i * SEG + (k + 1) % SEG
            f.append([a, a + SEG, b + SEG, b])
    f.append([1 + (len(prof) - 1) * SEG + k for k in range(SEG)])
    c = Costruttore().agg((v, f), "bianco")
    for g, d, r in ((20, 1.25, .1), (75, 1.18, .07), (150, 1.3, .09), (200, 1.2, .06), (262, 1.28, .1), (320, 1.32, .07)):
        c.agg(ico(2, r), "bianco", T((d * math.cos(rad(g)), d * math.sin(rad(g)), r * 0.35)) @ Sc(1, 1, 0.5))
    return c


def ombrellino():
    """Ombrellino di carta da cocktail."""
    c = Costruttore()
    s, cols = spicchi([(0.78, 0), (0.70, 0.16), (0.50, 0.42), (0.47, 0.42), (0.74, 0)], 12, ["corallo", "panna"])
    c.agg(s, cols)
    for k in range(12):
        a = rad(30 * k)
        c.agg(ico(1, 0.022), "limone", T((0.425 * math.cos(a), 0.425 * math.sin(a), 0.485)))
    c.agg(cilindro(6, 0.02, h=0.85), "legno", T((0, 0, 0.425)))
    c.agg(ico(1, 0.045), "limone", T((0, 0, 0.82)))
    return c


def ciliegia():
    c = Costruttore()
    c.agg(tornio([(0, 0), (0.03, 0.10), (0.14, 0.19), (0.27, 0.17), (0.33, 0.08), (0.30, 0)], 12), mat("#E2304A", 0.25))
    c.agg(tubo([(0, 0, 0.29), (0.02, 0, 0.42), (0.09, 0, 0.55), (0.2, 0, 0.64)], [0.016] * 4, 5), "#6E8A3C")
    c.agg(nastro([(0.17, 0, 0.62), (0.28, -0.02, 0.66), (0.40, -0.03, 0.60)], [0.01, 0.075, 0.005], [0.01] * 3), "pistacchio")
    c.agg(ico(2, 0.035), "bianco", T((-0.085, -0.135, 0.23)) @ Sc(1, 0.4, 1.3))
    return c


def cialdina():
    """Cialdina arrotolata a strisce, da infilare nella pallina."""
    c = Costruttore()
    n, seg = 14, 12
    v, f, cols = [], [], []
    for i in range(n + 1):
        for k in range(seg):
            a = 2 * math.pi * k / seg + rad(17 * i)
            v.append((0.09 * math.cos(a), 0.09 * math.sin(a), 0.07 * i))
    for i in range(n):
        for k in range(seg):
            l = (k + 1) % seg
            f.append([i * seg + k, i * seg + l, i * seg + seg + l, i * seg + seg + k])
            cols.append("cioccolato" if k % 4 == 0 else "cialda")
    f += [list(range(seg)), [n * seg + k for k in range(seg)]]
    cols += ["solco", "solco"]
    c.agg((v, f), cols)
    c.agg(cilindro(10, 0.05, h=0.012), "cioccolato", T((0, 0, 0.98)))
    return c


# ---------------------------------------------------------------------------
# LINGUA E MANO
# ---------------------------------------------------------------------------
POSE_LINGUA = ("dritta", "arricciata", "gonfia")


def lingua(posa="dritta"):
    """Punta della lingua, larga 0,5 e rivolta in alto. In basso si attacca al nastro disegnato dal canvas."""
    N = 11
    pts, lar, spe = [], [], []
    y, z, piega = 0.0, 0.0, 0.0
    for i in range(N):
        t = i / (N - 1)
        pts.append((0, y, z))
        w = 0.25 if t < 0.55 else 0.25 * math.sqrt(max(0.0, 1 - ((t - 0.55) / 0.45) ** 2.2))
        s = 0.075 if t < 0.6 else 0.075 * math.sqrt(max(0.0, 1 - ((t - 0.6) / 0.4) ** 2.5))
        if posa == "gonfia":
            g = 0.55 + 0.75 * math.sin(math.pi * min(1, t * 0.95 + 0.1))
            w, s = w * (0.62 + 0.75 * g), s * (0.8 + 2.3 * g)
        lar.append(max(w, 0.05))
        spe.append(max(s, 0.03))
        if posa == "arricciata" and t > 0.35:
            piega += 26
        elif posa == "dritta" and t > 0.5:
            piega += 5
        passo = 0.07
        y -= passo * math.sin(rad(piega))
        z += passo * math.cos(rad(piega))
    c = Costruttore()
    lati = 12
    v, f = nastro(pts, lar, spe, lati=lati, solco=0.45)
    cols = [mat("#E34F63" if i % lati in (0, lati - 1) and i < (N - 3) * lati else "corallo", 0.32) for i in range(len(f))]
    c.agg((v, f), cols)
    # bozzi della puntura: solo nella posa gonfia
    for i, (x, zz, r) in enumerate(((-0.17, 0.42, 0.05), (0.15, 0.28, 0.06), (0.13, 0.50, 0.04))):
        M = T((x, -0.225, zz)) if posa == "gonfia" else T((x * 0.5, 0, 0.3)) @ NULLA
        c.agg(ico(2, r), "#FFB1B8", M)
    return c


def mano(sporca=False):
    """Pugno abbronzato che regge il cono, nelle coordinate del cono (la punta del cono è in z = 0)."""
    c = Costruttore()
    pel, scu = mat("pelle", 0.6), mat("pelle_scura", 0.6)
    # braccio, palmo e cuscinetto del pollice, a destra del cono
    c.agg(tubo([(0.46, 0.30, -1.75), (0.43, 0.27, -0.9), (0.38, 0.20, -0.25), (0.35, 0.14, 0.12)],
               [0.30, 0.27, 0.22, 0.27], 10), pel)
    c.agg(ico(3, 1), pel, T((0.31, 0.14, 0.58)) @ Ry(-4) @ Sc(0.34, 0.36, 0.58))
    c.agg(ico(3, 1), pel, T((0.45, -0.09, 0.56)) @ Ry(-8) @ Sc(0.20, 0.27, 0.42))
    # quattro dita sovrapposte: girano da dietro, passano a sinistra e chiudono davanti con l'unghia in vista
    dita = []
    for i, (z, r, fine) in enumerate(((0.95, 0.140, 288), (0.69, 0.145, 296), (0.43, 0.140, 293), (0.195, 0.120, 286))):
        pts, rag = [], []
        n = 9
        for k in range(n):
            t = k / (n - 1)
            a = 140 + (fine - 140) * t
            R = raggio_cono(z) + r * 0.80 + 0.05
            g = 0.075 * math.exp(-((a - 205) / 22) ** 2)           # nocca sporgente
            pts.append(((R + g) * math.cos(rad(a)), (R + g * 0.6) * math.sin(rad(a)), z + 0.03 * math.sin(math.pi * t)))
            rag.append(r * (1.0 if t < 0.8 else 1.0 - 0.20 * (t - 0.8) / 0.2))
        c.agg(tubo(pts, rag, 9), pel)
        p, d = Vector(pts[-1]), (Vector(pts[-1]) - Vector(pts[-2])).normalized()
        fuori = Vector((pts[-1][0], pts[-1][1], 0)).normalized()
        base = Matrix(((*d, 0), (0, 0, 1, 0), (*fuori, 0), (0, 0, 0, 1))).transposed()
        c.agg(ico(2, 1), "unghia", T(p + fuori * r * 0.74 + d * 0.015) @ base @ Sc(0.080, 0.062, 0.028))
        dita.append((pts, r))
    # pollice: parte dal cuscinetto e si chiude sopra l'indice
    pol = [(0.52, -0.08, 0.62), (0.53, -0.26, 0.90), (0.36, -0.47, 1.12), (0.10, -0.60, 1.20), (-0.13, -0.60, 1.21)]
    c.agg(tubo(pol, [0.15, 0.155, 0.145, 0.138, 0.115], 9), pel)
    c.agg(ico(2, 1), "unghia", T((-0.13, -0.70, 1.235)) @ Rz(4) @ Sc(0.085, 0.025, 0.062))
    # braccialetto della spiaggia
    c.agg(anello(0.235, 0.035, 18, 5), "turchese", T((0.392, 0.215, -0.38)) @ orienta((-0.07, -0.09, 0.6)))
    for k in range(5):
        a = rad(-150 + 30 * k)
        c.agg(ico(1, 0.05), ["corallo", "limone", "panna"][k % 3],
              T((0.392 + 0.25 * math.cos(a), 0.215 + 0.25 * math.sin(a), -0.40 - 0.01 * k)))
    # macchie di gelato: colate sulle dita e gocce appese (solo nella mano appiccicosa)
    macchie = ((0, 4.6, "fragola", 1.2), (0, 6.6, "pistacchio", 0.95), (1, 3.6, "limone", 1.0), (1, 5.8, "menta", 1.2),
               (2, 4.6, "fragola", 1.0), (2, 6.9, "limone", 0.8), (3, 3.4, "pistacchio", 1.0), (3, 5.4, "fragola", 0.9))
    for d, k, col, s in macchie if sporca else ():
        pts, r = dita[d]
        i = int(k)
        p = Vector(pts[i]).lerp(Vector(pts[i + 1]), k - i)
        fuori = Vector((p.x, p.y, 0)).normalized()
        m = mat(col, 0.25)
        c.agg(ico(2, 1), m, T(p + fuori * r * 0.80 + Vector((0, 0, 0.045))) @ orienta(fuori) @ Sc(0.10 * s, 0.13 * s, 0.05))
        a = p + fuori * (r + 0.015)
        c.agg(tubo([a + Vector((0, 0, 0.03)), a - Vector((0, 0, 0.08 * s)), a - Vector((0, 0, 0.17 * s))], [0.035 * s, 0.032 * s, 0.045 * s], 7), m)
    return c


# ---------------------------------------------------------------------------
# OTTAVIO IL BASSOTTO (guarda verso +x)
# ---------------------------------------------------------------------------
# schiena: punti (x, z) dalla coda al collo; testa: (x, z) e gradi verso l'alto; bocca: gradi di apertura;
# zampe: per davanti e dietro (attacco x, z, piede x, z); orecchie: verso in cui cadono; coda: due punti
_SEDUTO = dict(schiena=[(-0.44, 0.21), (-0.30, 0.31), (-0.13, 0.50), (0.0, 0.70), (0.06, 0.88)],
               testa=(0.10, 1.04), davanti=(0.03, 0.55, 0.16, 0.05), dietro=(-0.30, 0.20, 0.02, 0.05),
               coscia=1.0, coda=[(-0.72, 0.09), (-0.98, 0.20)])
POSE_OTTAVIO = {
    "seduto": dict(_SEDUTO, su=32, bocca=5, orecchie=(-0.28, -1.0), occhi="su"),
    "bocca-aperta": dict(_SEDUTO, su=56, bocca=52, orecchie=(-0.45, -1.0), occhi="su", lingua="fuori",
                         coda=[(-0.70, 0.18), (-0.86, 0.46)]),
    "salto": dict(schiena=[(-0.52, 0.42), (-0.30, 0.52), (-0.04, 0.68), (0.20, 0.88), (0.33, 1.02)],
                  testa=(0.42, 1.18), davanti=(0.18, 0.76, 0.52, 0.80), dietro=(-0.46, 0.36, -0.84, 0.10),
                  coscia=0.72, coda=[(-0.78, 0.62), (-0.92, 0.86)], su=38, bocca=40, orecchie=(-1.0, 0.15), occhi="su", lingua="fuori"),
    "pallina-in-testa": dict(_SEDUTO, su=2, bocca=8, orecchie=(-0.10, -1.0), occhi="sorpreso", pallina=1),
    "beato": dict(schiena=[(-0.62, 0.36), (-0.35, 0.38), (0.0, 0.36), (0.30, 0.40), (0.44, 0.54)],
                  testa=(0.50, 0.68), davanti=(0.26, 0.30, 0.28, 0.05), dietro=(-0.56, 0.28, -0.56, 0.05),
                  coscia=0.75, coda=[(-0.84, 0.56), (-0.90, 0.80)], su=6, bocca=6, orecchie=(-0.20, -1.0), occhi="chiusi", lingua="naso"),
}


def ottavio(posa="seduto"):
    p = POSE_OTTAVIO[posa]
    c = Costruttore()
    pelo, scuro, chiaro = mat("caramello", 0.65), mat("orecchie", 0.65), mat("#D08A52", 0.65)
    # corpo a salsiccia
    c.agg(tubo([(x, 0, z) for x, z in p["schiena"]], [0.19, 0.215, 0.205, 0.195, 0.14], 10), pelo)
    a, b = Vector((p["schiena"][3][0], 0, p["schiena"][3][1])), Vector((p["schiena"][2][0], 0, p["schiena"][2][1]))
    petto = (a - b).normalized()
    pancia = Vector((petto.z, 0, -petto.x))
    c.agg(ico(2, 1), chiaro, T(a.lerp(b, 0.35) + pancia * 0.075) @ orienta(petto) @ Sc(0.15, 0.13, 0.19))
    # coda
    x0, z0 = p["schiena"][0]
    c.agg(tubo([(x0 - 0.10, 0, z0), (p["coda"][0][0], 0, p["coda"][0][1]), (p["coda"][1][0], 0, p["coda"][1][1])], [0.075, 0.05, 0.022], 6), pelo)
    # zampe
    for s in (-1, 1):
        ax, az, px, pz = p["davanti"]
        c.agg(tubo([(ax, s * 0.12, az), (ax * 0.45 + px * 0.55, s * 0.135, az * 0.45 + pz * 0.55), (px, s * 0.13, pz + 0.03)], [0.09, 0.072, 0.062], 7), pelo)
        c.agg(ico(2, 1), chiaro, T((px + 0.045, s * 0.13, pz + 0.015)) @ Sc(0.105, 0.075, 0.062))
        ax, az, px, pz = p["dietro"]
        k = p["coscia"]
        c.agg(ico(2, 1), pelo, T((ax, s * 0.15, az)) @ Sc(0.20 * k, 0.10, 0.185 * k))
        c.agg(tubo([(ax, s * 0.17, az - 0.06), (px - 0.02, s * 0.18, pz + 0.02)], [0.075, 0.062], 7), pelo)
        c.agg(ico(2, 1), chiaro, T((px + 0.045, s * 0.18, pz + 0.015)) @ Sc(0.11, 0.075, 0.062))
    # collare con medaglietta
    n0, n1 = Vector((p["schiena"][3][0], 0, p["schiena"][3][1])), Vector((p["schiena"][4][0], 0, p["schiena"][4][1]))
    asse = (n1 - n0).normalized()
    pc = n0.lerp(n1, 0.62)
    c.agg(da_scala(anello(0.168, 0.036, 14, 5), (1, 1, 1.3)), mat("turchese", 0.4), T(pc) @ orienta(asse))
    av = Vector((asse.z, 0, -asse.x))
    c.agg(ico(1, 0.055), mat("sole", 0.3), T(pc + av * 0.215 - Vector((0, 0, 0.03))))
    # testa, nel suo riferimento: il muso va verso +x
    H = T((p["testa"][0], 0, p["testa"][1])) @ Ry(-p["su"])
    c.agg(ico(2, 1), pelo, H @ Sc(0.215, 0.185, 0.18))
    c.agg(tubo([(0.08, 0, -0.005), (0.24, 0, -0.03), (0.40, 0, -0.035)], [0.125, 0.092, 0.068], 8), pelo, H)
    c.agg(ico(2, 1), chiaro, H @ T((0.36, 0, -0.055)) @ Sc(0.115, 0.082, 0.045))
    c.agg(ico(2, 1), mat("inchiostro", 0.25), H @ T((0.475, 0, 0.015)) @ Sc(0.052, 0.06, 0.045))
    B = H @ T((0.06, 0, -0.085)) @ Ry(p["bocca"])
    c.agg(tubo([(0, 0, -0.015), (0.15, 0, -0.02), (0.29, 0, -0.012)], [0.075, 0.064, 0.046], 7), chiaro, B)
    c.agg(ico(2, 1), "#8E2F3A", B @ T((0.13, 0, 0.028)) @ Sc(0.17, 0.052, 0.025))
    if p.get("lingua") == "naso":       # la lingua che arriva a leccare il naso
        c.agg(nastro([(0.36, -0.03, -0.10), (0.47, -0.05, -0.09), (0.545, -0.055, 0.0), (0.53, -0.05, 0.07)],
                     [0.045, 0.055, 0.052, 0.03], [0.02] * 4, norm=(0.6, -1, 0)), mat("corallo", 0.3), H)
    else:
        M = B if p.get("lingua") else B @ T((0.1, 0, 0)) @ NULLA
        c.agg(nastro([(0.10, 0, 0.05), (0.27, 0, 0.055), (0.38, 0, 0.0), (0.41, 0, -0.12)],
                     [0.045, 0.055, 0.055, 0.03], [0.02] * 4, norm=(0, 0, 1)), mat("corallo", 0.3), M)
    for s in (-1, 1):
        # occhi: aperti (bianco, pupilla, riflesso) oppure chiusi (archetto)
        chiusi = p["occhi"] == "chiusi"
        k = 1.25 if p["occhi"] == "sorpreso" else 1.0
        E = H @ T((0.115, s * 0.115, 0.080))
        c.agg(ico(2, 0.062 * k), mat("bianco", 0.3), E @ (NULLA if chiusi else Sc(1, 0.8, 1.1)))
        v = Vector((0.55, s * 0.75, 0.55 if p["occhi"] == "sorpreso" else 0.28)).normalized()
        c.agg(ico(2, 0.038), mat("inchiostro", 0.2), E @ (NULLA if chiusi else T(v * 0.036 * k)))
        c.agg(ico(1, 0.012), mat("bianco", 0.2, 0.6), E @ (NULLA if chiusi else T(v * 0.07 * k + Vector((0, 0, 0.018)))))
        arco = tubo([(0.055 * math.cos(rad(g)), 0, 0.045 * math.sin(rad(g))) for g in (0, 45, 90, 135, 180)], [0.012] * 5, 5)
        c.agg(arco, "inchiostro", E @ (T((0.0, s * 0.030, 0.0)) if chiusi else NULLA))
        # orecchie lunghe: cadono nella direzione della posa, non con la testa
        q = H @ Vector((-0.045, s * 0.155, 0.085))
        d = Vector((p["orecchie"][0], 0, p["orecchie"][1])).normalized()
        fuori = Vector((0, s, 0))
        pts = [q - d * 0.04 - fuori * 0.03, q + fuori * 0.045 + d * 0.05, q + fuori * 0.07 + d * 0.18, q + fuori * 0.065 + d * 0.31, q + fuori * 0.05 + d * 0.40]
        c.agg(nastro(pts, [0.04, 0.085, 0.115, 0.115, 0.055], [0.025, 0.032, 0.032, 0.028, 0.02], norm=fuori), scuro)
    # pallina in testa, con la cialda storta
    M = T(H @ Vector((-0.09, 0, 0.115))) if p.get("pallina") else H @ NULLA
    rnd = random.Random(3)
    v, f = tornio([(0.40, 0), (0.37, 0.15), (0.24, 0.265), (0.10, 0.29), (0.02, 0.31), (0.0, 0.18), (0.02, 0)], 14)
    v = [(x * (1 + rnd.uniform(-.06, .06)), y * (1 + rnd.uniform(-.06, .06)), z + (rnd.uniform(-.05, .02) if z < .08 else 0)) for x, y, z in v]
    c.agg((v, f), mat("pistacchio", 0.45), M)
    for g, l in ((-105, 0.17), (-62, 0.05), (-150, 0.13), (110, 0.15), (0, 0.02)):
        x, y = 0.275 * math.cos(rad(g)), 0.275 * math.sin(rad(g))
        c.agg(tubo([(x, y, 0.06), (x * 1.03, y * 1.03, -l * 0.5), (x, y, -l)], [0.045, 0.036, 0.045], 6), mat("pistacchio", 0.45), M)
    return c


# ---------------------------------------------------------------------------
# VESPA, GABBIANO, GELATAIO
# ---------------------------------------------------------------------------
def vespa(posa="ali-su"):
    """Vespa larga 0,35, col vitino e l'addome appuntito, con gli occhiali da sole (guarda verso +x)."""
    c = Costruttore()
    g, n = mat("vespa", 0.45), mat("inchiostro", 0.4)
    v, f = tornio([(-0.30, 0), (-0.235, 0.050), (-0.165, 0.092), (-0.095, 0.105), (-0.035, 0.078), (0.005, 0.038), (0.055, 0.092), (0.11, 0.088), (0.14, 0)], 12)
    fasce = [n, n, g, n, g, g, g, g]        # addome appuntito a righe, vitino e torace: una vespa, non un'ape
    c.agg((v, f), [fasce[min(i // 12, 7)] for i in range(len(f))], T((0, 0, 0.20)) @ Ry(90))
    c.agg(tubo([(-0.29, 0, 0.198), (-0.35, 0, 0.18)], [0.018, 0.005], 5), n)
    H = T((0.17, 0, 0.235))
    c.agg(ico(2, 0.105), g, H)
    for s in (-1, 1):
        c.agg(disco(0.052, 10, 0.02, rz=0.85), n, H @ T((0.09, s * 0.05, 0.02)) @ Rz(90 - s * 14))
        c.agg(disco(0.018, 6, 0.004), "#8FA8E8", H @ T((0.103, s * 0.05 - 0.016, 0.035)) @ Rz(90 - s * 14))
        c.agg(tubo([(0.17 + 0.03, s * 0.04, 0.32), (0.24, s * 0.07, 0.40), (0.30, s * 0.085, 0.41)], [0.009] * 3, 4), n)
        c.agg(ico(1, 0.02), n, T((0.305, s * 0.085, 0.41)))
        # ali: una coppia grande e una piccola
        su = 58 if posa == "ali-su" else -4
        for x, l, w in ((0.02, 0.32, 0.075), (-0.07, 0.22, 0.055)):
            d = Vector((-0.35, s * math.cos(rad(su)), math.sin(rad(su)))).normalized()
            o = Vector((x + 0.045, s * 0.045, 0.278))
            nn = d.cross(Vector((1, 0, 0)))
            c.agg(nastro([o, o + d * l * 0.45, o + d * l * 0.8, o + d * l], [w * 0.35, w * 0.9, w, w * 0.45], [0.008] * 4, norm=nn), mat("#EAF6FF", 0.2, 0.25))
        for x in (0.02, 0.06, 0.10):
            c.agg(tubo([(x, s * 0.05, 0.135), (x * 1.6 - 0.05, s * 0.115, 0.03)], [0.011, 0.009], 4), n)
    c.agg(anello(0.014, 0.005, 8, 4), n, H @ T((0.105, 0, 0.025)) @ Ry(90))
    c.agg(tubo([(0.262, -0.035, 0.185), (0.272, 0, 0.172), (0.262, 0.035, 0.185)], [0.007] * 3, 4), n)
    return c


POSE_GABBIANO = ("appostato", "in-volo", "col-cono")


def gabbiano(posa="appostato"):
    """Gabbiano bianco lungo 0,9 (guarda verso +x)."""
    c = Costruttore()
    vola = posa != "appostato"
    b, gr, n = mat("nuvola", 0.6), mat("#C6C3DC", 0.6), mat("inchiostro", 0.45)
    A = T((0, 0, 0.42)) @ Ry(4 if vola else -14)
    c.agg(tubo([(-0.30, 0, 0.0), (-0.14, 0, -0.005), (0.06, 0, 0.0), (0.20, 0, 0.05)], [0.075, 0.145, 0.165, 0.115], 9), b, A)
    c.agg(nastro([(-0.28, 0, 0.01), (-0.42, 0, 0.0), (-0.50, 0, -0.01)], [0.05, 0.10, 0.12], [0.022, 0.016, 0.012], norm=(0, 0, 1)), gr, A)
    hx, hz = (0.33, 0.56) if vola else (0.24, 0.71)
    c.agg(tubo([(0.16, 0, 0.47), (hx - 0.03, 0, hz - 0.04)], [0.12, 0.095], 8), b)
    c.agg(ico(2, 0.118), b, T((hx, 0, hz)))
    c.agg(tubo([(hx + 0.08, 0, hz - 0.005), (hx + 0.19, 0, hz - 0.01), (hx + 0.245, 0, hz - 0.045)], [0.046, 0.036, 0.014], 6), mat("becco", 0.4))
    c.agg(tubo([(hx + 0.08, 0, hz - 0.045), (hx + 0.18, 0, hz - 0.075 if posa == "col-cono" else hz - 0.05)], [0.032, 0.016], 6), mat("#D9962E", 0.4))
    for s in (-1, 1):
        c.agg(ico(2, 0.032), mat("bianco", 0.3), T((hx + 0.055, s * 0.088, hz + 0.035)))
        c.agg(ico(1, 0.02), n, T((hx + 0.072, s * 0.108, hz + 0.036)))
        c.agg(scatola(0.09, 0.02, 0.018), n, T((hx + 0.055, s * 0.105, hz + 0.075)) @ Ry(18))      # sopracciglio furbo
        # ala: chiusa lungo il fianco o aperta
        if vola:
            su = 0.34 if posa == "in-volo" else 0.16
            pts = [(0.06, s * 0.10, 0.50), (0.08, s * 0.32, 0.50 + su * 0.75), (0.0, s * 0.56, 0.50 + su), (-0.16, s * 0.80, 0.50 + su * 0.72)]
            nor, w = (0, -s * 0.3, 1), [0.13, 0.135, 0.11, 0.03]
        else:
            pts = [(0.15, s * 0.145, 0.50), (-0.02, s * 0.175, 0.45), (-0.24, s * 0.13, 0.36), (-0.46, s * 0.06, 0.27)]
            nor, w = (0, s, 0.25), [0.07, 0.115, 0.085, 0.02]
        v, f = nastro(pts, w, [0.03, 0.028, 0.02, 0.012], norm=nor)
        c.agg((v, f), [n if 16 <= i < 24 or i == 25 else gr for i in range(len(f))])
        # zampe
        if vola:
            c.agg(tubo([(-0.08, s * 0.06, 0.32), (-0.20, s * 0.06, 0.29), (-0.30, s * 0.06, 0.29)], [0.016, 0.014, 0.014], 5), mat("becco", 0.4))
            M = T((-0.33, s * 0.06, 0.29)) @ Ry(-20)
        else:
            c.agg(tubo([(0.02, s * 0.06, 0.30), (0.01, s * 0.07, 0.15), (0.02, s * 0.07, 0.03)], [0.016, 0.014, 0.014], 5), mat("becco", 0.4))
            M = T((0.05, s * 0.07, 0.012))
        c.agg(da_scala(cilindro(3, 0.075, h=0.022), (1, 0.8, 1)), mat("becco", 0.4), M @ Rz(180))
    # il cono rubato, nel becco
    M = T((hx + 0.27, 0, hz - 0.165)) @ Ry(14) if posa == "col-cono" else T((0.05, 0, 0.42)) @ NULLA
    v, f = tornio([(-0.42, 0), (-0.41, 0.022), (0.0, 0.115), (0.0, 0)], 8)
    c.agg((v, f), ["cialda" if (i + i // 8) % 2 else "solco" for i in range(len(f))], M)
    c.agg(ico(2, 0.135), mat("fragola", 0.45), M @ T((0, 0, 0.055)) @ Sc(1, 1, 0.85))
    return c


def gelataio(posa="normale"):
    """Gelataio a mezzo busto: baffi, bustina bianca, giacca a righe (guarda verso -y)."""
    c = Costruttore()
    pelle, baffo = mat("#EDB48A", 0.6), mat("cioccolato", 0.6)
    s, cols = spicchi([(0.0, 0), (0.0, 0.40), (0.25, 0.44), (0.50, 0.40), (0.66, 0.24), (0.70, 0)], 20, ["corallo", "panna"])
    c.agg(s, cols, Sc(1, 0.72, 1))
    # grembiule, colletto e papillon
    c.agg(prisma([(-0.17, 0), (0.17, 0), (0.14, 0.36), (-0.14, 0.36)], 0.03), "bianco", T((0, -0.325, 0.02)) @ Rx(-4))
    c.agg(cilindro(10, 0.13, h=0.14), pelle, T((0, 0, 0.70)))
    for k in (-1, 1):
        c.agg(prisma([(0, 0), (0.12, 0.065), (0.12, -0.065)], 0.045), "turchese", T((0, -0.215, 0.635)) @ (Matrix.Identity(4) if k > 0 else Rz(180)))
    c.agg(ico(1, 0.035), "turchese", T((0, -0.23, 0.635)))
    # testa
    c.agg(ico(3, 1), pelle, T((0, 0, 0.98)) @ Sc(0.265, 0.25, 0.27))
    c.agg(ico(2, 0.07), mat("#E79A78", 0.6), T((0, -0.265, 0.965)))
    felice = posa == "applauso"
    for k in (-1, 1):
        c.agg(ico(2, 0.06), pelle, T((k * 0.265, 0, 0.97)) @ Sc(0.5, 0.8, 1.1))
        c.agg(ico(1, 0.045), "#F59A8C", T((k * 0.155, -0.20, 0.915)) @ Sc(1, 0.5, 0.8))
        c.agg(ico(2, 0.032), mat("inchiostro", 0.25), T((k * 0.095, -0.226, 1.045)) @ (NULLA if felice else Sc(1, 0.5, 1.25)))
        arco = tubo([(0.04 * math.cos(rad(g)), 0, 0.035 * math.sin(rad(g))) for g in (0, 60, 120, 180)], [0.011] * 4, 5)
        c.agg(arco, "inchiostro", T((k * 0.095, -0.235, 1.03)) @ (Matrix.Identity(4) if felice else NULLA))
        c.agg(tubo([(k * 0.05, -0.235, 1.128 + 0.012 * felice), (k * 0.145, -0.212, 1.098 + 0.012 * felice)], [0.018, 0.012], 5), baffo)
        c.agg(tubo([(k * 0.015, -0.275, 0.895), (k * 0.10, -0.275, 0.87), (k * 0.19, -0.245, 0.885), (k * 0.255, -0.215, 0.95)],
                   [0.040, 0.050, 0.034, 0.012], 7), baffo)
    c.agg(ico(2, 1), "#8E2F3A", T((0, -0.232, 0.825)) @ Sc(0.055, 0.03, 0.05 if felice else 0.018))
    # bustina: barchetta bianca con bordo corallo
    prof = [(-0.29, 0.0), (0.29, 0.0), (0.25, 0.10), (0.10, 0.19), (-0.10, 0.19), (-0.25, 0.10)]
    v, f = prisma(prof, 0.36)
    v = [(x, y * (1.0 if z < 0.05 else 0.62 if z < 0.15 else 0.2) * (1 - (abs(x) / 0.29) ** 3 * 0.45), z) for x, y, z in v]
    c.agg((v, f), "bianco", T((0, 0.0, 1.145)) @ Ry(-6))
    v, f = prisma([(-0.30, 0), (0.30, 0), (0.297, 0.05), (-0.297, 0.05)], 0.385)
    v = [(x, y * (1 - (abs(x) / 0.30) ** 3 * 0.42), z) for x, y, z in v]
    c.agg((v, f), "corallo", T((0, 0.0, 1.135)) @ Ry(-6))
    # braccia: normale = una sul banco e una che alza la paletta; applauso = mani giunte davanti al petto
    for k in (-1, 1):
        if felice:
            pts = [(k * 0.34, 0, 0.55), (k * 0.52, -0.16, 0.36), (k * 0.10, -0.50, 0.58)]
            m = Vector((k * 0.065, -0.54, 0.62))
            giro = Ry(k * -14) @ Rx(28)
        elif k > 0:
            pts = [(0.34, 0, 0.55), (0.62, -0.10, 0.52), (0.64, -0.20, 0.86)]
            m, giro = Vector((0.64, -0.215, 0.93)), Ry(0)
        else:
            pts = [(-0.34, 0, 0.55), (-0.52, -0.10, 0.28), (-0.36, -0.40, 0.10)]
            m, giro = Vector((-0.32, -0.45, 0.075)), Ry(80)
        c.agg(tubo(pts, [0.115, 0.095, 0.075], 8), "panna")
        d = (Vector(pts[2]) - Vector(pts[1])).normalized()
        c.agg(cilindro(9, 0.092, h=0.06), "corallo", T(Vector(pts[2]) - d * 0.01) @ orienta(d))
        c.agg(ico(2, 1), pelle, T(m) @ giro @ Sc(0.05 if felice else 0.075, 0.085, 0.10))
        for j in range(3):
            c.agg(tubo([(0, 0.035 - 0.035 * j, 0.06), (0, 0.045 - 0.045 * j, 0.15)], [0.024, 0.02], 5), pelle, T(m) @ giro)
    # porzionatore con la pallina
    M = T((0.64, -0.24, 0.95)) if not felice else T((0, 0, 0.3)) @ NULLA
    c.agg(tubo([(0, 0, -0.10), (0, 0, 0.22)], [0.022, 0.022], 6), "turchese", M)
    c.agg(ico(2, 0.115), mat("#C9CEDA", 0.3, 0, 0.6), M @ T((0, 0, 0.30)) @ Sc(1, 1, 0.8))
    c.agg(ico(2, 0.112), "fragola", M @ T((0, 0, 0.36)))
    return c


# ---------------------------------------------------------------------------
# SOLE, NUVOLA, SEGNALI
# ---------------------------------------------------------------------------
STATI_SOLE = ("rosa", "freddo", "congelato")


def occhiali(stato="rosa"):
    """Occhialoni blu larghi 1: nelle lenti si riflette la faccia del giocatore, rosa, fredda o congelata."""
    c = Costruttore()
    n = mat("inchiostro", 0.35)
    len_, faccia = {"rosa": ("lente", "#FFB3B0"), "freddo": ("#4F8DEB", "#A9CDF7"), "congelato": ("#86BCF5", "#EAF7FF")}[stato]
    for s in (-1, 1):
        L = T((s * 0.265, 0, 0))
        c.agg(disco(0.255, 18, 0.07, rz=0.93), n, L)
        c.agg(disco(0.215, 18, 0.03, rz=0.93), mat(len_, 0.15, 0.15), L @ T((0, -0.035, 0)))
        F = L @ T((0, -0.055, -0.015))
        c.agg(disco(0.150, 16, 0.02), mat(faccia, 0.5, 0.25), F)
        for e in (-1, 1):
            if stato == "congelato":            # occhi a croce
                for g in (45, -45):
                    c.agg(scatola(0.062, 0.014, 0.017), n, F @ T((e * 0.06, -0.012, 0.035)) @ Ry(g))
            else:
                c.agg(disco(0.022, 8, 0.012, rz=1.3), n, F @ T((e * 0.055, -0.012, 0.035)))
                gota = "#FF7F92" if stato == "rosa" else "#6F9FE6"
                c.agg(disco(0.024, 8, 0.008), gota, F @ T((e * 0.098, -0.010, -0.02)))
        if stato == "rosa":                      # sorriso con la lingua fuori
            c.agg(prisma([(-0.055, 0), (0.055, 0), (0.035, -0.045), (-0.035, -0.045)], 0.012), "#8E2F3A", F @ T((0, -0.012, -0.03)))
            c.agg(disco(0.033, 10, 0.012, rz=1.2), "corallo", F @ T((0, -0.018, -0.078)))
        else:                                    # denti che battono
            c.agg(scatola(0.13, 0.012, 0.045), n, F @ T((0, -0.012, -0.06)))
            for k in range(3):
                c.agg(scatola(0.032, 0.008, 0.031), "bianco", F @ T((-0.039 + 0.039 * k, -0.02, -0.06)))
        c.agg(prisma([(-0.02, -0.05), (0.012, -0.05), (0.045, 0.05), (0.013, 0.05)], 0.008), mat("bianco", 0.3, 0.5), L @ T((-0.155, -0.057, 0.09)))
        c.agg(tubo([(s * 0.50, 0.0, 0.05), (s * 0.60, 0.16, 0.06)], [0.03, 0.025], 5), n)
        if stato == "congelato":
            gh = mat("ghiaccio", 0.12, 0.2)
            for k, l in enumerate((0.10, 0.20, 0.13, 0.24, 0.12)):
                x = -0.18 + 0.09 * k
                z = -0.237 * math.sqrt(1 - (x / 0.27) ** 2)
                c.agg(tornio([(0, 0), (l, 0.035), (l + 0.03, 0)], 6), gh, L @ T((x, -0.02, z - l + 0.01)))
            for k in range(5):
                a = rad(40 + 25 * k)
                c.agg(ico(2, 0.07), "bianco", L @ T((0.235 * math.cos(a), 0, 0.225 * math.sin(a))) @ Sc(1.2, 0.9, 0.7))
    c.agg(tubo([(-0.05, 0, 0.05), (0, -0.01, 0.075), (0.05, 0, 0.05)], [0.032] * 3, 6), n)
    return c


def sole(stato="rosa"):
    """Sole a 20 facce con raggi a cono e gli occhiali. Largo circa 1,5."""
    c = Costruttore()
    giallo = {"rosa": "sole", "freddo": "#FFE07A", "congelato": "#FFE9A8"}[stato]
    c.agg(ico(1, 0.50), mat(giallo, 0.6, 0.30), Rz(18) @ Rx(12))
    for k in range(12):
        l = 0.36 if k % 2 == 0 else 0.27
        if stato == "congelato":
            l *= 0.7
        c.agg(cilindro(5, 0.12, 0.0, l), mat("raggi", 0.6, 0.35), Ry(30 * k) @ T((0, 0.02, 0.41 + l / 2)))
    c.unisci(occhiali(stato), T((0, -0.47, 0.07)) @ Sc(0.92, 1, 0.92))
    if stato != "congelato":
        c.agg(tubo([(-0.12, -0.42, -0.24), (0, -0.44, -0.29), (0.12, -0.42, -0.24)], [0.02] * 3, 5), "inchiostro")
    else:
        c.agg(tubo([(-0.12, -0.40, -0.29), (-0.05, -0.42, -0.26), (0.03, -0.42, -0.30), (0.11, -0.40, -0.27)], [0.018] * 4, 5), "inchiostro")
    return c


def nuvola(blocco=1):
    """Nuvola soffice in due blocchi: 1 = grande, davanti; 2 = piccolo, da far scorrere accanto."""
    c = Costruttore()
    palle = {1: ((-0.62, 0, 0.26, 0.30), (-0.25, -0.05, 0.44, 0.42), (0.22, 0.02, 0.50, 0.46), (0.62, 0, 0.32, 0.34), (0.0, -0.12, 0.24, 0.32), (0.36, -0.12, 0.22, 0.28)),
             2: ((-0.30, 0, 0.20, 0.23), (0.02, 0, 0.32, 0.31), (0.33, 0, 0.21, 0.23))}[blocco]
    for x, y, z, r in palle:
        c.agg(ico(2, r), mat("nuvola", 0.9, 0.12), T((x, y, max(z, r * 0.72))) @ Rz(x * 90) @ Sc(1, 0.8, 0.86))
    c.v = [(x, y, max(0.0, z - 0.05)) for x, y, z in c.v]           # sotto è piatta
    return c


def stellina():
    pts = []
    for k in range(10):
        a, r = rad(90 + 36 * k), 0.30 if k % 2 == 0 else 0.14
        pts.append((r * math.cos(a), r * math.sin(a)))
    v = [(x, 0, z) for x, z in pts] + [(0, -0.10, 0), (0, 0.10, 0)]
    f = [[k, (k + 1) % 10, 10] for k in range(10)] + [[(k + 1) % 10, k, 11] for k in range(10)]
    c = Costruttore()
    c.agg((v, f), [mat("sole" if k % 2 else "#FFE98A", 0.4, 0.2) for k in range(20)])
    return c


def scaglia():
    """Scaglia di cioccolato della stracciatella."""
    v, f = prisma([(-0.20, -0.06), (0.02, -0.11), (0.21, -0.02), (0.12, 0.10), (-0.10, 0.08)], 0.05)
    v = [(x, y - 0.4 * x * x, z) for x, y, z in v]
    c = Costruttore().agg((v, f), mat("cioccolato", 0.35))
    c.agg(scatola(0.13, 0.012, 0.018), "#8A6250", T((0.03, -0.03, 0.045)) @ Ry(-12))
    return c


def schizzo(fase=1):
    """Schizzo di goccia in tre fotogrammi, bianco da tingere."""
    c = Costruttore()
    b = mat("bianco", 0.35)
    if fase == 1:
        c.agg(tornio([(0, 0), (0, 0.14), (0.05, 0.16), (0.10, 0.10), (0.16, 0.12), (0.13, 0.05), (0.10, 0)], 10), b)
    n, r0, alt, r = {1: (6, 0.17, 0.17, 0.035), 2: (8, 0.27, 0.24, 0.048), 3: (9, 0.40, 0.17, 0.036)}[fase]
    if fase > 1:
        c.agg(tornio([(0, 0), (0, 0.22 if fase == 2 else 0.20), (0.03, 0.20), (0.04 if fase == 2 else 0.025, 0)], 12), b)
    for k in range(n):
        a = 2 * math.pi * k / n + 0.3
        h = alt * (1 if k % 2 else 0.6)
        d = Vector((math.cos(a), math.sin(a), 0))
        if fase == 2:
            c.agg(tubo([d * 0.17, d * 0.23 + Vector((0, 0, h * 0.5)), d * r0 + Vector((0, 0, h))], [0.04, 0.025, 0.03], 6), b)
        inc = Vector((d.x, d.y, 1.0 if fase < 3 else -0.4)).normalized()
        c.agg(goccia_solida(r * (1.1 if k % 2 else 0.85), 7), b, T(d * r0 + Vector((0, 0, h + 0.02))) @ orienta(-inc if fase == 3 else inc))
    return c


# ---------------------------------------------------------------------------
# I QUATTRO POSTI: pezzi dei fondali
# ---------------------------------------------------------------------------
def ringhiera(largo=4.8):
    """Balaustra bianca in primo piano: è il posto del pollice. Alta 1, si affianca senza stacchi."""
    c = Costruttore()
    c.agg(scatola(largo, 0.44, 0.10, 0.025), "bianco", T((0, 0, 0.95)))
    c.agg(scatola(largo, 0.30, 0.07), "#F1ECFA", T((0, 0, 0.865)))
    c.agg(scatola(largo, 0.36, 0.12, 0.02), "bianco", T((0, 0, 0.06)))
    n = round(largo / 0.40)
    for k in range(n):
        x = -largo / 2 + (k + 0.5) * largo / n
        c.agg(tornio([(0.10, 0), (0.12, 0.085), (0.17, 0.07), (0.22, 0.095), (0.36, 0.115), (0.56, 0.062), (0.70, 0.052), (0.74, 0.08), (0.84, 0.085), (0.84, 0)], 10), "bianco", T((x, 0, 0)))
    return c


def _smerlo(c, x0, x1, z, y, colori, n, alto=0.16):
    """Fila di lembi a semicerchio."""
    w = (x1 - x0) / n
    for k in range(n):
        p = [(w / 2, 0.02), (-w / 2, 0.02)] + [(w / 2 * math.cos(rad(g)), alto * math.sin(rad(g))) for g in (180, 216, 252, 288, 324, 360)]
        c.agg(prisma(p, 0.04), colori[k % len(colori)], T((x0 + (k + 0.5) * w, y, z)))


def chiosco():
    """Chiosco turchese largo 2,4 col tettuccio smerlato. Il gelataio sta dietro il banco, base a z = 0,95."""
    c = Costruttore()
    c.agg(scatola(2.1, 1.0, 0.92, 0.03), "turchese", T((0, 0, 0.46)))
    for k in range(5):
        c.agg(scatola(0.30, 0.04, 0.62), "#6FD0CC", T((-0.80 + 0.40 * k, -0.50, 0.46)))
    c.agg(scatola(2.3, 1.2, 0.09, 0.02), "panna", T((0, -0.04, 0.965)))
    c.agg(scatola(2.0, 0.06, 1.35), "#BDEBE6", T((0, 0.45, 1.65)))
    for x in (-0.98, 0.98):
        c.agg(scatola(0.10, 0.10, 1.35), "panna", T((x, -0.42, 1.65)))
        c.agg(scatola(0.08, 0.92, 1.35), "#8FDAD6", T((x, 0.03, 1.65)))
    # tettuccio a strisce spiovente
    n = 10
    for k in range(n):
        x = -1.25 + 2.5 * (k + 0.5) / n
        v, f = prisma([(-0.125, 0), (0.125, 0), (0.125, 0.05), (-0.125, 0.05)], 1.55)
        c.agg((v, f), "turchese" if k % 2 == 0 else "panna", T((x, -0.12, 2.46)) @ Rx(20))
    _smerlo(c, -1.25, 1.25, 2.21, -0.86, ["turchese", "panna"], n)
    # insegna a forma di cono
    c.agg(tornio([(0, 0), (0.55, 0.20), (0.55, 0)], 10), "cialda", T((0, 0.1, 2.52)))
    c.agg(ico(2, 0.27), "fragola", T((0, 0.1, 3.18)))
    c.agg(ico(2, 0.21), "panna", T((0.02, 0.1, 3.46)))
    # vaschette
    for k, g in enumerate(("limone", "fragola", "pistacchio")):
        c.agg(ico(2, 0.15), g, T((0.28 + 0.27 * k, -0.40, 1.04)) @ Sc(1, 0.8, 0.8))
    return c


def cabina(colore="corallo"):
    """Cabina da spiaggia a righe verticali, col tetto a punta."""
    c = Costruttore()
    n = 8
    for k in range(n):
        c.agg(scatola(1.1 / n, 0.9, 1.45), colore if k % 2 == 0 else "panna", T((-0.55 + 1.1 * (k + 0.5) / n, 0, 0.85)))
    c.agg(prisma([(-0.55, 0), (0.55, 0), (0, 0.42)], 0.9), "panna", T((0, 0, 1.57)))
    for s in (-1, 1):
        c.agg(scatola(0.80, 1.06, 0.07), colore, T((s * 0.31, 0, 1.80)) @ Ry(s * 37.4))
    c.agg(scatola(0.50, 0.05, 1.05), "panna", T((0, -0.46, 0.66)))
    c.agg(scatola(0.40, 0.03, 0.95), "turchese", T((0, -0.49, 0.65)))
    c.agg(disco(0.09, 10, 0.03), "panna", T((0, -0.51, 0.90)))
    c.agg(ico(1, 0.03), "sole", T((0.14, -0.52, 0.62)))
    c.agg(disco(0.10, 10, 0.03), colore, T((0, -0.46, 1.74)))
    c.agg(scatola(1.2, 1.0, 0.10), "legno", T((0, 0, 0.10)))
    for x in (-0.5, 0.5):
        c.agg(scatola(0.10, 0.9, 0.10), "legno", T((x, 0, 0.05)))
    return c


def ombrellone(colore="corallo"):
    c = Costruttore()
    c.agg(cilindro(7, 0.03, h=1.75), "panna", T((0, 0, 0.875)))
    s, cols = spicchi([(1.90, 0), (1.82, 0.30), (1.60, 0.66), (1.40, 0.85), (1.36, 0.83), (1.72, 0)], 16, [colore, "panna"], 2)
    c.agg(s, cols)
    c.agg(ico(1, 0.05), colore, T((0, 0, 1.92)))
    return c


def molo(largo=4.0):
    """Molo di pali visto di fianco, con la casetta in fondo."""
    c = Costruttore()
    n = 9
    for k in range(n):
        x = -largo / 2 + 0.15 + (largo - 0.3) * k / (n - 1)
        for y in (-0.25, 0.25):
            c.agg(cilindro(7, 0.055, h=0.80), "legno", T((x, y, 0.40)))
        c.agg(scatola(0.05, 0.05, 0.32), "panna", T((x, -0.30, 1.02)))
        if k < n - 1:
            d = (largo - 0.3) / (n - 1)
            c.agg(scatola(math.hypot(d, 0.45), 0.03, 0.045), "#A97A50", T((x + d / 2, -0.25, 0.42)) @ Ry(math.degrees(math.atan2(0.45, d)) * (1 if k % 2 else -1)))
    c.agg(scatola(largo, 0.70, 0.08), "#D9AE7C", T((0, 0, 0.82)))
    c.agg(scatola(largo, 0.05, 0.05), "panna", T((0, -0.30, 1.17)))
    c.agg(scatola(0.75, 0.55, 0.60), "panna", T((largo / 2 - 0.55, 0, 1.16)))
    c.agg(cilindro(4, 0.62, 0.0, 0.38), "corallo", T((largo / 2 - 0.55, 0, 1.65)) @ Rz(45))
    c.agg(scatola(0.22, 0.03, 0.38), "turchese", T((largo / 2 - 0.55, -0.28, 1.06)))
    return c


def ruota_panoramica():
    c = Costruttore()
    R, z0 = 1.45, 1.85
    for y in (-0.16, 0.16):
        c.agg(anello(R, 0.045, 24, 5), "panna", T((0, y, z0)) @ Rx(90))
        c.agg(anello(R * 0.62, 0.025, 24, 4), "fragola", T((0, y, z0)) @ Rx(90))
        for s in (-1, 1):
            c.agg(tubo([(0, y * 1.9, z0), (s * 0.85, y * 2.4, 0.03)], [0.055, 0.065], 6), "lavanda")
    for k in range(12):
        a = rad(30 * k)
        x, z = R * math.cos(a), z0 + R * math.sin(a)
        for y in (-0.16, 0.16):
            c.agg(tubo([(0, y, z0), (x, y, z)], [0.018, 0.018], 4), "panna")
        g = ("corallo", "limone", "menta", "fragola")[k % 4]
        c.agg(tornio([(-0.32, 0), (-0.30, 0.13), (-0.14, 0.17), (-0.14, 0)], 8), g, T((x, 0, z)))
        c.agg(tornio([(-0.04, 0), (-0.03, 0.18), (0.07, 0)], 8), "panna", T((x, 0, z)))
        for s in (-1, 1):
            c.agg(scatola(0.02, 0.02, 0.14), "panna", T((x + s * 0.12, 0, z - 0.09)))
    c.agg(cilindro(10, 0.16, h=0.66), "corallo", T((0, 0, z0)) @ Rx(90))
    c.agg(scatola(2.1, 0.9, 0.08), "lavanda", T((0, 0, 0.04)))
    return c


def tendone(colore="fragola"):
    """Tendone da luna park a righe confetto."""
    c = Costruttore()
    s, cols = spicchi([(0, 0), (0, 0.85), (0.80, 0.80), (0.80, 0)], 16, [colore, "panna"])
    c.agg(s, cols)
    s, cols = spicchi([(0.76, 0), (0.76, 0.98), (1.10, 0.48), (1.62, 0.05), (1.64, 0)], 16, ["panna", colore])
    c.agg(s, cols)
    for k in range(16):
        a = 22.5 * (k + 0.5)
        c.agg(prisma([(0.18, 0.02), (-0.18, 0.02), (0, -0.17)], 0.03), "limone" if k % 2 else "menta",
              Rz(a + 90) @ T((0, -0.955, 0.77)))
    c.agg(cilindro(6, 0.022, h=0.40), "legno", T((0, 0, 1.80)))
    c.agg(prisma([(0, 0), (0.32, -0.09), (0, -0.18)], 0.02), "corallo", T((0.02, 0, 1.98)))
    c.agg(prisma([(-0.20, 0), (0.20, 0), (0.0, 0.62)], 0.05), "inchiostro", T((0, -0.83, 0.0)))
    return c


def monti():
    """Tre cime celesti con la neve, larghe 5."""
    c = Costruttore()
    for x, y, r, h, s in ((-1.35, 0.2, 1.35, 2.1, 1), (0.35, 0.5, 1.75, 2.9, 2), (1.75, 0.0, 1.15, 1.6, 3)):
        rnd = random.Random(s)
        SEG = 9
        prof = [(0.0, 1.0), (0.35, 0.68), (0.66, 0.33), (1.0, 0.0)]
        v, f, cols = [], [], []
        for q, w in prof[:-1]:
            for k in range(SEG):
                a = 2 * math.pi * k / SEG + s
                j = 1 + rnd.uniform(-0.15, 0.15)
                v.append((x + r * w * j * math.cos(a), y + r * w * j * math.sin(a) * 0.45, h * (q + (rnd.uniform(-0.09, 0.06) if q > 0 else 0))))
        v.append((x, y, h))
        for i in range(2):
            for k in range(SEG):
                l = (k + 1) % SEG
                f.append([i * SEG + k, i * SEG + l, i * SEG + SEG + l, i * SEG + SEG + k])
                cols.append("#8FB4DC" if i == 0 else "#A5C6E8")
        for k in range(SEG):
            f.append([2 * SEG + k, 2 * SEG + (k + 1) % SEG, 3 * SEG])
            cols.append("bianco")
        f.append(list(range(SEG)))
        cols.append("#8FB4DC")
        c.agg((v, f), cols)
    return c


def larice(seme=1):
    c = Costruttore()
    rnd = random.Random(seme)
    c.agg(cilindro(6, 0.07, h=0.5), "legno", T((0, 0, 0.25)))
    for i, (z, r, h) in enumerate(((0.35, 0.52, 0.62), (0.75, 0.43, 0.58), (1.12, 0.33, 0.52), (1.47, 0.22, 0.52))):
        v, f = tornio([(-0.06, 0), (0.0, r), (h, 0)], 9)
        v = [(x * (1 + rnd.uniform(-.12, .12)), y * (1 + rnd.uniform(-.12, .12)), q + (rnd.uniform(-.05, .04) if q == 0 else 0)) for x, y, q in v]
        c.agg((v, f), "#7DB37A" if i % 2 else "#8CC285", T((0, 0, z)) @ Rz(20 * i))
    return c


def panca():
    """Panca di legno del rifugio."""
    c = Costruttore()
    for k in range(3):
        c.agg(scatola(1.6, 0.14, 0.055, 0.012), "legno", T((0, -0.16 + 0.16 * k, 0.48)))
    for k in range(2):
        c.agg(scatola(1.6, 0.05, 0.14, 0.012), "#CF9A68", T((0, 0.29 + 0.03 * k, 0.70 + 0.18 * k)))
    for x in (-0.62, 0.62):
        c.agg(scatola(0.09, 0.40, 0.45), "#9A6A40", T((x, 0, 0.225)))
        c.agg(scatola(0.09, 0.06, 0.62), "#9A6A40", T((x, 0.26, 0.66)) @ Rx(-8))
    c.agg(prisma([(0, 0.025), (0.035, 0.05), (0.06, 0.02), (0, -0.05), (-0.06, 0.02), (-0.035, 0.05)], 0.02), "corallo", T((0, 0.275, 0.88)))
    return c


def lampadine(largo=4.8, n=11):
    """Filo di lampadine appeso fra due ganci, base al punto più basso."""
    c = Costruttore()
    pts = []
    for k in range(2 * n + 1):
        t = k / (2 * n)
        pts.append((-largo / 2 + largo * t, 0, 0.55 - 0.42 * math.sin(math.pi * t) + 0.12))
    c.agg(tubo(pts, [0.016] * len(pts), 5), "inchiostro")
    for k in range(n):
        x, _, z = pts[2 * k + 1]
        g = ("limone", "fragola", "menta", "crema")[k % 4]
        c.agg(cilindro(7, 0.035, h=0.07), "inchiostro", T((x, 0, z - 0.04)))
        c.agg(ico(2, 0.10), mat(g, 0.3, 0.7), T((x, 0, z - 0.16)) @ Sc(1, 1, 1.2))
    return c


def faro_pista(stato="rosa"):
    """Faro da pista della Festa di notte: fa da sole e porta gli stessi occhiali."""
    c = Costruttore()
    n = mat("#4B4668", 0.5)
    c.agg(cilindro(14, 0.60, 0.50, 0.50), n, T((0, 0.10, 0)) @ Rx(90))
    c.agg(cilindro(14, 0.50, 0.28, 0.30), n, T((0, 0.48, 0)) @ Rx(-90))
    c.agg(disco(0.54, 18, 0.05), mat("limone", 0.3, 0.7), T((0, -0.17, 0)))
    for k in range(4):                                         # alette attaccate al bordo, aperte in avanti
        v, f = scatola(1, 0.035, 0.34)
        v = [(x * (0.62 if z < 0 else 0.92), y, z + 0.17) for x, y, z in v]
        c.agg((v, f), "inchiostro", Ry(90 * k) @ T((0, -0.13, 0.51)) @ Rx(48))
    for s in (-1, 1):                                          # forcella
        c.agg(scatola(0.06, 0.14, 0.75), "lavanda", T((s * 0.66, 0.12, 0.33)))
        c.agg(cilindro(10, 0.09, h=0.08), "sole", T((s * 0.70, 0.12, 0)) @ Ry(90))
    c.agg(scatola(1.38, 0.14, 0.07), "lavanda", T((0, 0.12, 0.72)))
    c.agg(cilindro(8, 0.05, h=0.22), "lavanda", T((0, 0.12, 0.85)))
    c.unisci(occhiali(stato), T((0, -0.26, 0.03)) @ Sc(0.92, 1, 0.92))
    return c


# --- composizione dei fondali ------------------------------------------------
INCLINA = 8.0                         # la camera guarda un po' dall'alto
LARGO, ALTO = 3.6, 6.4                # inquadratura verticale


def sch(x, zs, y=0.0):
    """Punto del mondo che si vede in (x, zs): zs è l'altezza sullo schermo, da 0 a 6,4."""
    return Vector((x, y, (zs - y * math.sin(rad(INCLINA))) / math.cos(rad(INCLINA))))


# strisce di cielo e mare: (altezza sullo schermo, colore); due altezze quasi uguali fanno un bordo netto
CIELI = {
    "lungomare": [(0, "#FFEBCB"), (1.55, "#FFEFD6"), (1.56, "#C9F1EA"), (2.0, "#9FE4DE"), (3.05, "#86DCD8"), (3.06, "#FFF0E0"), (4.4, "#FFE2CC"), (6.4, "#FFD9BF")],
    "lunapark": [(0, "#F7DDE6"), (1.55, "#FBE6EA"), (1.56, "#BDEBE6"), (2.3, "#A9E4E0"), (2.31, "#FFF1E6"), (4.4, "#FFE0D6"), (6.4, "#FFCFD0")],
    "rifugio": [(0, "#CFE6B8"), (1.7, "#DDEEC8"), (1.71, "#E9F4F4"), (3.6, "#E3F3F6"), (6.4, "#C4E6F0")],
    "festa": [(0, "#4A4B8F"), (1.55, "#5558A0"), (1.56, "#3B55A6"), (3.05, "#2E3F8F"), (3.06, "#6A5DAE"), (4.4, "#4C4A9A"), (6.4, "#343678")],
}
VELI = {"lungomare": ("#FFF0E0", 0.50), "lunapark": ("#FFF0EC", 0.46), "rifugio": ("#EEF6F6", 0.42), "festa": ("#5A58A4", 0.45)}
POSTI = tuple(CIELI)


def fondale(posto="lungomare"):
    """Pezzi di un posto già al loro posto: lista di (Costruttore, matrice). Stinti dal velo, tranne la ringhiera."""
    VELO[0] = VELI[posto]
    out = []

    def metti(c, x, zs, k, y=7.0, rz=0):
        out.append((c, T(sch(x, zs, y)) @ Rz(rz) @ Sc(k, k, k)))
    if posto == "lungomare":
        metti(molo(), 1.25, 2.62, 0.48, 9)
        metti(cabina("corallo"), -1.42, 1.42, 0.62, 7, 12)
        metti(cabina("corallo"), -0.72, 1.46, 0.60, 7.4, 8)
        metti(ombrellone("corallo"), 0.80, 1.38, 0.50, 6.6)
        metti(chiosco(), 1.42, 1.30, 0.40, 7, -10)
        metti(gelataio("applauso"), 1.40, 1.68, 0.36, 7, -10)
    elif posto == "lunapark":
        metti(ruota_panoramica(), -0.95, 1.55, 0.72, 9)
        metti(tendone("fragola"), 0.65, 1.42, 0.55, 7.5)
        metti(tendone("lavanda"), 1.55, 1.35, 0.52, 7)
        metti(tendone("menta"), -1.45, 1.35, 0.42, 7)
        metti(lampadine(4.8), 0, 3.35, 0.85, 8)
    elif posto == "rifugio":
        metti(monti(), 0.0, 1.60, 0.92, 10)
        for i, (x, zs, k) in enumerate(((-1.62, 1.45, 0.62), (-1.15, 1.55, 0.48), (1.62, 1.42, 0.66), (1.12, 1.55, 0.46), (0.75, 1.62, 0.36))):
            metti(larice(i), x, zs, k, 7.5 - i * 0.1)
        metti(panca(), -1.2, 1.12, 0.62, 5.5, 14)
    else:
        metti(molo(), 1.0, 2.62, 0.50, 9)
        metti(chiosco(), 1.42, 1.30, 0.40, 7, -10)
        metti(ombrellone("lavanda"), -1.35, 1.35, 0.55, 7)
        metti(ombrellone("corallo"), -0.62, 1.42, 0.45, 7.4)
        VELO[0] = None
        metti(lampadine(4.8), 0, 4.0, 0.85, 8)
        metti(lampadine(4.8, 9), 0.5, 3.35, 0.9, 7.5)
    VELO[0] = None
    metti(ringhiera(), 0, 0.02, 1.0, -0.9)
    return out


# ---------------------------------------------------------------------------
# Scena, luci e render
# ---------------------------------------------------------------------------
def nuova_scena():
    """Scena vuota, Cycles su CPU, colori della palette senza curve (Standard)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = CAMPIONI
    sc.cycles.max_bounces = 4
    sc.cycles.seed = 7
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        sc.cycles.use_denoising = False
    sc.render.threads_mode = "FIXED"
    sc.render.threads = FILI
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    return sc


def svuota():
    for raccolta in (bpy.data.objects, bpy.data.lights, bpy.data.cameras, bpy.data.meshes):
        for x in list(raccolta):
            raccolta.remove(x)
    return bpy.context.scene


def oggetto(me, M=Matrix.Identity(4), nome=None):
    ob = bpy.data.objects.new(nome or me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = M
    return ob


def mondo(colore, forza):
    w = bpy.data.worlds.new("mondo")
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lineare(colore)
    bg.inputs["Strength"].default_value = forza
    bpy.context.scene.world = w


def luce(nome, forza, colore, direzione, ang=6):
    ld = bpy.data.lights.new(nome, "SUN")
    ld.energy, ld.color, ld.angle = forza, lineare(colore)[:3], rad(ang)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def luci_ferragosto(k=1.0):
    """Sole forte da destra in alto e ombre color lavanda: la stessa luce per scena e sprite."""
    mondo("#D6CDF2", 0.64 * k)
    luce("sole", 2.9 * k, "#FFF3DC", (-0.62, 0.62, -0.72))
    luce("riempimento", 0.8 * k, "#FFF0E6", (0.75, 0.75, -0.15), 30)


def camera(centro, inclina, orto):
    """Camera ortografica che guarda `centro` da davanti, inclinata verso il basso."""
    cd = bpy.data.cameras.new("camera")
    cd.type, cd.ortho_scale = "ORTHO", orto
    cd.clip_start, cd.clip_end = 0.1, 300
    ob = bpy.data.objects.new("camera", cd)
    sc = bpy.context.scene
    sc.collection.objects.link(ob)
    d = Vector((0, math.cos(rad(inclina)), -math.sin(rad(inclina))))
    ob.location = Vector(centro) - d * 60
    ob.rotation_euler = (rad(90 - inclina), 0, 0)
    sc.camera = ob
    return ob


def rendi(nome, w, h):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if PROVA else 100
    sc.render.filepath = os.path.join(USCITA, nome)
    bpy.ops.render.render(write_still=True)
    print("render:", nome, flush=True)


# ---------------------------------------------------------------------------
# modelli.png: tutti i modelli e le pose principali
# ---------------------------------------------------------------------------
def render_modelli():
    svuota()
    IN = 24.0
    L = 21.6                                           # unità inquadrate, in largo e in alto
    c = Costruttore().agg(scatola(200, 200, 0.1), mat("#E6E2EC", 1.0), T((0, 0, -0.05)))
    oggetto(c.mesh("piano"))

    def fila(zs, pezzi, x0=-10.2, x1=10.2):
        """Allinea i pezzi (Costruttore, scala, rotazione) con lo stesso spazio fra uno e l'altro."""
        rett = []
        for c, k, rz in pezzi:
            M = Rz(rz) @ Sc(k, k, k)
            xs = [(M @ Vector(p)).x for p in c.appoggia().v]
            rett.append((min(xs), max(xs), M))
        libero = (x1 - x0) - sum(b - a for a, b, _ in rett)
        passo = libero / max(1, len(pezzi) - 1)
        print("fila %.1f: spazio %.2f" % (zs, passo))
        x = x0
        for (c, _, _), (a, b, M) in zip(pezzi, rett):
            oggetto(c.mesh("m"), T((x - a, zs / math.sin(rad(IN)), 0)) @ M)
            x += b - a + passo

    fila(17.75, [(ruota_panoramica(), 0.92, 0), (tendone("fragola"), 0.95, 0), (cabina(), 1.1, -14), (chiosco(), 0.92, -10), (monti(), 0.82, 0), (larice(1), 1.1, 0), (larice(2), 0.85, 0), (faro_pista(), 1.15, 0)])
    fila(15.0, [(ombrellone(), 0.95, 0), (molo(), 0.95, 0), (lampadine(4.0, 8), 1.05, 0), (panca(), 1.2, -16), (ringhiera(4.0), 1.0, 0)])
    fila(11.25, [(cono(), 1.15, 0), (cono(), 1.15, 22.5), (cono(True), 1.15, 0), (mano(), 0.92, 0), (mano(True), 0.92, 0)]
         + [(sole(s), 1.35, 0) for s in STATI_SOLE] + [(nuvola(1), 1.2, 0), (nuvola(2), 1.2, 0)])
    fila(8.65, [(pallina(g), 1.3, 0) for g in GUSTI] + [(pallina_spiaccicata(), 0.95, 0)])
    fila(5.55, [(ottavio(p), 1.55, -32) for p in POSE_OTTAVIO])
    fila(2.95, [(gabbiano("appostato"), 1.7, -35), (gabbiano("in-volo"), 1.5, -40), (gabbiano("col-cono"), 1.5, -40),
                (vespa("ali-su"), 3.0, -50), (vespa("ali-giu"), 3.0, -50), (gelataio("normale"), 1.45, 0), (gelataio("applauso"), 1.45, 0)])
    fila(0.75, [(lingua(p), 2.0, 0) for p in POSE_LINGUA] + [(ombrellino(), 1.6, 0), (ciliegia(), 2.0, 0), (cialdina(), 1.45, 0),
                (stellina(), 2.0, 0), (scaglia(), 2.6, 0)] + [(schizzo(i), 1.9, 0) for i in (1, 2, 3)])
    mondo("#DDD6F4", 0.55)
    luce("sole", 2.35, "#FFF3DC", (-0.50, 0.72, -0.80), 8)
    luce("riempimento", 0.6, "#EDE8FF", (0.75, 0.75, -0.3), 30)
    y0 = L / 2 / math.sin(rad(IN))
    camera((0, y0, 0), IN, L)
    rendi("modelli.png", 1080, 1080)


# ---------------------------------------------------------------------------
# scena.png: un momento di gioco
# ---------------------------------------------------------------------------
def cielo(posto):
    """Quinta di cielo e mare a colore pieno, che non prende luce."""
    m = bpy.data.materials.new("cielo_" + posto)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    el = ramp.color_ramp.elements
    st = CIELI[posto]
    el[0].position, el[0].color = 0, lineare(st[0][1])
    el[1].position, el[1].color = 1, lineare(st[-1][1])
    for z, h in st[1:-1]:
        el.new(z / ALTO).color = lineare(h)
    c = Costruttore().agg(([(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [[0, 1, 2, 3]]), m)
    ob = oggetto(c.mesh("cielo"), T(sch(0, 3.2, 14)))
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False


def sul_cono(gradi, z, su=0.0):
    a, r = rad(gradi), raggio_cono(z) + 0.035 + su
    return Vector((r * math.cos(a), r * math.sin(a), z))


def render_scena(posto="lungomare"):
    svuota()
    cielo(posto)
    for c, M in fondale(posto):
        oggetto(c.mesh("fondo"), M)
    notte = posto == "festa"

    # cono e mano
    C = T(sch(0.10, 0.72))
    oggetto(cono().mesh("cono"), C @ Rz(22.5))
    oggetto(mano().mesh("mano"), C)

    # torre: leccata sempre a destra, pende a sinistra. Ogni pallina scivola un po' più di quella sotto
    # (gradi dello scavo: 0 = destra, -90 = davanti)
    torre = [("fragola", -0.03, 2.27, -2, 0.5), ("limone", -0.20, 3.00, -9, 0.75), ("pistacchio", -0.50, 3.76, -17, 0.8)]
    fissi = []
    for g, x, z, inc, q in torre:
        M = C @ T((x, 0, z)) @ Ry(inc)
        oggetto(pallina(g, [(-32, q)]).mesh(g), M)
        fissi.append(M)
    oggetto(ombrellino().mesh("ombrellino"), fissi[2] @ T((-0.12, -0.05, 0.92)) @ Ry(-24) @ Sc(0.62, 0.62, 0.62))

    # colature e gocce sullo spicchio (nel gioco le disegna il canvas)
    def cola(g, colore, z0, z1, r=0.095):
        c = Costruttore()
        m = mat(colore, 0.18, 0.18)
        n = 6
        pts = [sul_cono(g + 2 * math.sin(k * 1.7), z0 + (z1 - z0) * k / (n - 1), 0.02) for k in range(n)]
        c.agg(tubo(pts, [r * 0.85, r * 0.62, r * 0.5, r * 0.46, r * 0.5, r * 0.8], 8), m, liscio=True)
        p = sul_cono(g, z1 - 0.03, 0.035)
        c.agg(goccia_solida(r * 1.35, 12), m, T(p) @ Sc(1, 0.8, 1), liscio=True)
        fuori = Vector((p.x, p.y, 0)).normalized()
        lato = Vector((-0.4, -1, 0.35)).normalized()
        c.agg(ico(2, r * 0.32), mat("bianco", 0.3, 0.9), T(p + (fuori * 0.3 + lato).normalized() * r * 1.18 + Vector((0, 0, r * 0.45))) @ Sc(0.8, 0.5, 1.4))
        oggetto(c.mesh("goccia"), C)
    cola(-158, "limone", 2.34, 1.98, 0.085)
    cola(-118, "allarme", 2.34, 1.50, 0.115)           # quella urgente: quasi sulla mano
    cola(-90, "limone", 2.34, 2.06, 0.085)
    cola(-58, "fragola", 2.34, 2.06, 0.10)
    cola(-22, "fragola", 2.34, 2.02, 0.09)

    # lingua: nastro da in basso a destra fino allo spicchio davanti
    O = C.translation
    arrivo = O + sul_cono(-34, 1.40, 0.24)
    A = arrivo - Vector((0, 0, 0))
    P = [sch(1.50, -0.30, -1.75), sch(1.44, 0.10, -1.65), sch(1.33, 0.50, -1.48), sch(1.17, 0.94, -1.24), sch(0.96, 1.42, -1.00), A + Vector((0.066, -0.05, -0.26)), A, A + Vector((-0.022, 0.012, 0.09))]
    fitto = []
    for i in range(len(P) - 1):                       # Catmull-Rom
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for s in range(5):
            t = s / 5
            fitto.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    fitto.append(P[-1])
    n = len(fitto)
    v, f = nastro(fitto, [0.31 - 0.062 * i / (n - 1) for i in range(n)], [0.085 - 0.013 * i / (n - 1) for i in range(n)], lati=12, solco=0.45)
    c = Costruttore().agg((v, f), [mat("#E34F63" if i % 12 in (0, 11) else "corallo", 0.32) for i in range(len(f))])
    oggetto(c.mesh("nastro"))
    oggetto(lingua("dritta").mesh("lingua"), T(A) @ Ry(-13) @ Rx(1))

    # Ottavio sotto la torre, seduto sulla ringhiera a bocca aperta; la vespa in arrivo
    oggetto(ottavio("bocca-aperta").appoggia().mesh("ottavio"), T(sch(-1.07, 0.98, -0.86)) @ Rz(-28) @ Sc(0.90, 0.90, 0.90))
    oggetto(vespa("ali-su").mesh("vespa"), T(sch(1.36, 3.42, -0.8)) @ Rz(-128) @ Sc(1.25, 1.25, 1.25))
    # gocce di pistacchio che stanno per cadere sul bassotto
    c = Costruttore()
    for x, zs, r in ((-0.95, 3.72, 0.085), (-0.84, 2.98, 0.07)):
        c.agg(goccia_solida(r, 10), mat("pistacchio", 0.2), T(sch(x, zs, -0.5)), liscio=True)
    oggetto(c.mesh("gocce"))
    # sole con gli occhiali (di notte il faro da pista) e nuvola che si avvicina
    astro = faro_pista("rosa") if notte else sole("rosa")
    oggetto(astro.mesh("sole"), T(sch(1.14, 5.42, 3.0)) @ Rz(-12) @ Sc(0.80, 0.80, 0.80))
    if not notte:
        oggetto(nuvola(1).mesh("nuvola"), T(sch(-1.22, 5.86, 4.5)) @ Sc(0.56, 0.56, 0.56))
        oggetto(nuvola(2).mesh("nuvola2"), T(sch(1.45, 4.45, 4.5)) @ Sc(0.55, 0.55, 0.55))
    luci_ferragosto(0.92 if notte else 1.0)
    camera(sch(0, 3.2), INCLINA, ALTO)
    rendi("scena.png" if posto == "lungomare" else "scena-%s.png" % posto, 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione .glb
# ---------------------------------------------------------------------------
def catalogo():
    """Nome del file -> (funzione del modello base, {nome posa: funzione}). Le pose diventano shape key."""
    d = {"cono": (cono, {}), "cono-morso": (lambda: cono(True), {})}
    for g in GUSTI:
        d["pallina-" + g] = ((lambda g=g: pallina(g)), {})
    d["pallina-spiaccicata"] = (pallina_spiaccicata, {})
    d["lingua"] = (lingua, {p: (lambda p=p: lingua(p)) for p in POSE_LINGUA[1:]})
    d["mano"], d["mano-appiccicosa"] = (mano, {}), (lambda: mano(True), {})
    d["ombrellino"], d["ciliegia"], d["cialdina"] = (ombrellino, {}), (ciliegia, {}), (cialdina, {})
    d["ottavio"] = (ottavio, {p: (lambda p=p: ottavio(p)) for p in list(POSE_OTTAVIO)[1:]})
    d["vespa"] = (vespa, {"ali-giu": lambda: vespa("ali-giu")})
    d["gabbiano"] = (gabbiano, {p: (lambda p=p: gabbiano(p)) for p in POSE_GABBIANO[1:]})
    d["gelataio"] = (gelataio, {"applauso": lambda: gelataio("applauso")})
    for s in STATI_SOLE:
        d["sole-" + s] = ((lambda s=s: sole(s)), {})
    d["nuvola-1"], d["nuvola-2"] = (lambda: nuvola(1), {}), (lambda: nuvola(2), {})
    d["stellina"], d["scaglia"] = (stellina, {}), (scaglia, {})
    for i in (1, 2, 3):
        d["schizzo-%d" % i] = ((lambda i=i: schizzo(i)), {})
    for n, fu in (("ringhiera", ringhiera), ("chiosco", chiosco), ("cabina", cabina), ("ombrellone", ombrellone), ("molo", molo),
                  ("ruota-panoramica", ruota_panoramica), ("tendone", tendone), ("monti", monti), ("larice", larice), ("panca", panca),
                  ("lampadine", lampadine), ("faro-pista", faro_pista)):
        d[n] = (fu, {})
    return d


def esporta_tutto():
    tri = {}
    for nome, (base, pose) in catalogo().items():
        svuota()
        c = base().appoggia()
        ob = oggetto(c.mesh(nome), nome=nome)
        if pose:
            ob.shape_key_add(name="Base", from_mix=False)
            for np, fu in pose.items():
                cp = fu().appoggia()
                assert len(cp.v) == len(c.v) and cp.f == c.f, "topologia diversa: %s %s" % (nome, np)
                k = ob.shape_key_add(name=np, from_mix=False)
                k.value = 0.0
                for i, p in enumerate(cp.v):
                    k.data[i].co = p
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", use_selection=True,
                                  export_apply=False, export_yup=True, export_animations=False, export_morph=True,
                                  export_materials="EXPORT")
        tri[nome] = c.triangoli()
    print("TRIANGOLI:", tri)
    print("SOPRA 5000:", {k: v for k, v in tri.items() if v > 5000})


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    if SOLO in (None, "modelli"):
        render_modelli()
    if SOLO in (None, "scena"):
        render_scena(POSTO)
    if SOLO in (None, "glb"):
        esporta_tutto()


if __name__ == "__main__":
    main()
