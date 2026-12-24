"""
Etciù, Zenzero! - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py                # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova        # render piccoli e veloci
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script
    python costruisci.py --solo-render  # salta l'esportazione dei .glb
    python costruisci.py --solo-glb     # salta i render

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
1 unità = 1 m di gioco: Zenzero è alto 1,2, una corte del bazar è larga 9 e alta 8.
Assi: +X a destra, +Z in alto, i personaggi guardano verso -Y, dove sta la camera del gioco.
I muri delle corti hanno la faccia davanti in y = 0; gli appoggi sporgono verso -Y.

Le pose hanno tutte la stessa topologia, così nei .glb diventano shape key (morph target):
le parti che in una posa non servono (tazza, occhi strizzati, corda...) sono ridotte a un punto.
La proboscide di Zenzero è un modello a parte, con l'origine nel perno; zenzero() restituisce
un Costruttore con l'attributo «perno», la matrice che la porta al suo posto sul muso.

Funzioni utili a chi importa questo file (per esempio lo script degli sprite):
    nuova_scena(), costruisci_tutto(), zenzero(posa, fazzoletti), proboscide(posa),
    zenzero_intero(posa, angolo, fazzoletti), POSE_ZENZERO, APPOGGIO (quota del piano d'appoggio)
"""

import bpy
import bmesh
import math
import os
import random
import sys
from functools import lru_cache
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

# ---------------------------------------------------------------------------
# Parametri generali
# ---------------------------------------------------------------------------
QUI = os.path.dirname(os.path.abspath(__file__))
PROVA = "--prova" in sys.argv
SOLO_RENDER = "--solo-render" in sys.argv
SOLO_GLB = "--solo-glb" in sys.argv
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]

CAMPIONI = 20 if PROVA else 64
rad = math.radians

# Palette «Notte di spezie»
COL = {
    "cielo": "#1B1464", "blu": "#3F51B5", "prugna": "#7A2E65", "terracotta": "#6B2D3C",
    "magenta": "#D6336C", "zafferano": "#F6A821", "curcuma": "#F9C22E", "paprica": "#E4461F",
    "turchese": "#1FA6A0", "crema": "#FFF0D9", "vimini": "#C68B4E", "zenzero": "#8FA8C8",
    "pancia": "#C3D2E4", "orecchio": "#F2A7B5", "naso": "#F0523D", "bordo": "#FFD98A",
    "pepe_rosa": "#F28AA5", "pepe": "#4A3B45", "pepe_chiaro": "#8C7A80", "nocciola": "#9C6238",
    # sfumature di servizio, ricavate dalla palette
    "unghia": "#FFF0D9", "scuro": "#2A1B3D", "ottone": "#D9A441", "legno": "#8A5630",
    "legno_scuro": "#5A3426", "nicchia": "#241A5E", "terracotta_chiara": "#87404C",
    "terracotta_scura": "#4F2032", "vimini_scuro": "#9A6433", "zenzero_scuro": "#7B94B6",
    "nonna": "#A9A3C6", "nonna_scura": "#948DB4", "indaco": "#3F51B5", "bianco": "#FFFFFF",
}


def lineare(h):
    """Da colore esadecimale sRGB a RGBA lineare (quello che vuole il Principled)."""
    h = COL.get(h, h).lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mescola(h1, h2, t):
    """Colore esadecimale a metà strada fra due colori (t = 0 il primo, 1 il secondo)."""
    a, b = COL.get(h1, h1).lstrip("#"), COL.get(h2, h2).lstrip("#")
    return "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t)
                         for i in (0, 2, 4))


_MAT = {}


def materiale(nome, colore=None, rough=0.65, metal=0.0, emis=0.0, coat=0.0):
    """Materiale Principled a colore pieno (riusato se esiste già)."""
    if nome in _MAT:
        return _MAT[nome]
    colore = colore or nome
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = lineare(colore)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.12
    if emis:
        b.inputs["Emission Color"].default_value = lineare(colore)
        b.inputs["Emission Strength"].default_value = emis
    m.diffuse_color = lineare(colore)
    _MAT[nome] = m
    return m


def bordo():
    """Il bordo chiaro che segna sempre dove si può atterrare (si illumina un poco da solo)."""
    return materiale("bordo_appoggio", "bordo", rough=0.5, emis=0.45)


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce e materiali
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.mats = [], [], [], []
        self.perno = None

    def metti(self, forma, mat, M=None):
        """Aggiunge una forma (vertici, facce). mat: un materiale, un nome di colore della palette
        oppure una funzione indice_faccia -> materiale."""
        verts, facce = forma
        o = len(self.v)
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
        for k, fa in enumerate(facce):
            mm = mat(k) if callable(mat) else mat
            if isinstance(mm, str):
                mm = materiale(mm)
            if mm not in self.mats:
                self.mats.append(mm)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mm))
        return self

    def unisci(self, altro, M=None):
        """Aggiunge un altro Costruttore con i suoi materiali."""
        o = len(self.v)
        self.v += [tuple(M @ Vector(p)) if M is not None else tuple(p) for p in altro.v]
        for fa, mi in zip(altro.f, altro.m):
            mat = altro.mats[mi]
            if mat not in self.mats:
                self.mats.append(mat)
            self.f.append([o + i for i in fa])
            self.m.append(self.mats.index(mat))
        return self

    def trasforma(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        if self.perno is not None:
            self.perno = M @ self.perno
        return self

    def zmin(self):
        return min(p[2] for p in self.v)

    def appoggia(self, dz=None):
        """Porta l'origine alla base: z minima = 0 (o sposta di -dz se dato)."""
        return self.trasforma(T((0, 0, -(self.zmin() if dz is None else dz))))

    def mesh(self, nome):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        for p, mi in zip(me.polygons, self.m):
            p.material_index = mi
            p.use_smooth = False
        me.update()
        return me

    def triangoli(self):
        return sum(len(fa) - 2 for fa in self.f)


# ---------------------------------------------------------------------------
# Forme di base: ognuna restituisce (vertici, facce)
# Quelle fatte con bmesh si tengono in memoria: l'ordine delle facce che dà bmesh può cambiare da una
# chiamata all'altra, e le pose devono avere tutte la stessa topologia. Non vanno modificate sul posto.
# ---------------------------------------------------------------------------
def da_bm(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    v = [tuple(x.co) for x in bm.verts]
    f = [[x.index for x in fa.verts] for fa in bm.faces]
    bm.free()
    # ordine fisso di vertici e facce, così due esecuzioni danno gli stessi file
    ordine = sorted(range(len(v)), key=lambda i: tuple(round(q, 5) for q in (v[i][2], v[i][1], v[i][0])))
    nuovo = {i: k for k, i in enumerate(ordine)}
    f = [[nuovo[i] for i in fa] for fa in f]
    f = sorted(fa[fa.index(min(fa)):] + fa[:fa.index(min(fa))] for fa in f)
    return [v[i] for i in ordine], f


@lru_cache(maxsize=None)
def sfera(seg=8, anelli=6, r=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anelli, radius=r)
    return da_bm(bm)


@lru_cache(maxsize=None)
def ico(sud=1, r=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sud, radius=r)
    return da_bm(bm)


@lru_cache(maxsize=None)
def cilindro(seg=8, r1=1.0, r2=None, h=1.0):
    """Cilindro/cono lungo z, centrato nell'origine."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r1, radius2=r1 if r2 is None else r2, depth=h)
    return da_bm(bm)


@lru_cache(maxsize=None)
def scatola(sx, sy, sz):
    """Parallelepipedo centrato nell'origine."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return da_bm(bm)


def tornio(profilo, seg=8, sfasa=0.5):
    """Solido di rotazione attorno a z. profilo = [(z, r)], r = 0 ai poli."""
    v, f, anelli = [], [], []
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
        for k in range(seg):
            q = (k + 1) % seg
            if len(A) == 1:
                f.append([A[0], B[q], B[k]])
            elif len(B) == 1:
                f.append([A[k], A[q], B[0]])
            else:
                f.append([A[k], A[q], B[q], B[k]])
    if len(anelli[0]) > 1:
        f.append(list(reversed(anelli[0])))
    if len(anelli[-1]) > 1:
        f.append(list(anelli[-1]))
    return v, f


def tubo(percorso, raggi, lati=6, piatto=1.0):
    """Tubo chiuso lungo una polilinea; prima le facce laterali, poi i due tappi."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    if not hasattr(raggi, "__len__"):
        raggi = [raggi] * n
    T_ = []
    for i in range(n):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        T_.append(d.normalized() if d.length > 1e-9 else Vector((0, 0, 1)))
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


def toro(R, r, seg=12, lati=6, rx=1.0, ry=1.0):
    """Anello disteso nel piano XY."""
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(lati):
            b = 2 * math.pi * (k + 0.5) / lati
            q = R + r * math.cos(b)
            v.append((q * math.cos(a) * rx, q * math.sin(a) * ry, r * math.sin(b)))
    for i in range(seg):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            c, d = ((i + 1) % seg) * lati + k, ((i + 1) % seg) * lati + (k + 1) % lati
            f.append([a, c, d, b])
    return v, f


def prisma(contorno, spess):
    """Estrude un contorno 2D (x, z) lungo y, centrato in y = 0 (tappi triangolati)."""
    n = len(contorno)
    v = [(x, -spess / 2, z) for x, z in contorno] + [(x, spess / 2, z) for x, z in contorno]
    tri = tessellate_polygon([[Vector((x, z, 0)) for x, z in contorno]])
    f = []
    for t in tri:
        (ax, az), (bx, bz), (cx, cz) = (contorno[i] for i in t)
        if (bx - ax) * (cz - az) - (bz - az) * (cx - ax) < 0:
            t = (t[0], t[2], t[1])
        f.append(list(t))
        f.append([t[0] + n, t[2] + n, t[1] + n])
    for i in range(n):
        j = (i + 1) % n
        f.append([i, i + n, j + n, j])
    return v, f


def griglia(fn, nu, nv, spess=0.0):
    """Superficie fn(u, v) -> punto, u e v da 0 a 1. Facce in ordine di u, poi di v."""
    v = [tuple(fn(i / nu, j / nv)) for i in range(nu + 1) for j in range(nv + 1)]
    f = []
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            f.append([a, a + 1, a + nv + 2, a + nv + 1])
    return v, f


T = Matrix.Translation


def Sc(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1.0))


def Rx(g):
    return Matrix.Rotation(rad(g), 4, "X")


def Ry(g):
    return Matrix.Rotation(rad(g), 4, "Y")


def Rz(g):
    return Matrix.Rotation(rad(g), 4, "Z")


def attorno(p, R):
    """Rotazione R attorno al punto p."""
    return T(Vector(p)) @ R @ T(-Vector(p))


def ell(x, y, z, rx, ry=None, rz=None):
    """Matrice di un ellissoide: posizione e raggi."""
    return T((x, y, z)) @ Sc(rx, ry, rz)


NULLA = Sc(1e-4)          # riduce a un punto le parti che in una posa non si vedono


def visibile(si, dove=(0, 0, 0)):
    return Matrix.Identity(4) if si else T(Vector(dove)) @ NULLA


def sul(x, z, R, fuori=0.0):
    """Punto sulla faccia davanti (-Y) di un ellissoide di raggi R, nel punto (x, z)."""
    q = max(0.0, 1 - (x / R[0]) ** 2 - (z / R[2]) ** 2)
    return Vector((x, -R[1] * math.sqrt(q) - fuori, z))


# ---------------------------------------------------------------------------
# Pezzi in comune fra i personaggi
# ---------------------------------------------------------------------------
LINEE_OCCHIO = {          # palpebre chiuse, disegnate con cinque punti (occhio a destra di chi guarda)
    "strizzati": [(1, .62), (.1, .34), (-.85, 0), (.1, -.34), (1, -.62)],
    "felici": [(-1, -.35), (-.6, .25), (0, .5), (.6, .25), (1, -.35)],
    "chiusi": [(-1, .3), (-.6, -.15), (0, -.35), (.6, -.15), (1, .3)],
}


def occhi(c, H, R, x, z, r, tipo="aperti", sguardo=(0, 0), ciglia=0.0, sopracc=None):
    """Due occhi su una testa ellissoidale di raggi R (nel riferimento H).
    tipo: aperti, stupiti, socchiusi, strizzati, felici, chiusi."""
    aperti = tipo in ("aperti", "stupiti", "socchiusi")
    kz = {"stupiti": 1.18, "socchiusi": 0.62}.get(tipo, 1.0)
    linea = LINEE_OCCHIO.get(tipo, LINEE_OCCHIO["felici"])
    for s in (-1, 1):
        p = sul(s * x, z, R)
        piega = Rz(math.degrees(math.atan2(p.x / R[0] ** 2, -p.y / R[1] ** 2)) * 0.75)
        V = H @ T(p) @ piega @ visibile(aperti, (0, 0.1, 0))
        c.metti(sfera(8, 6), materiale("occhio_bianco", "bianco", rough=0.3), V @ Sc(r, r * 0.42, r * 1.2 * kz))
        pu = 0.62 if tipo != "stupiti" else 0.45
        c.metti(sfera(8, 6), materiale("pupilla", "scuro", rough=0.2),
                V @ T((sguardo[0] * r * 0.32 - s * r * 0.1, -r * 0.24, sguardo[1] * r * 0.4)) @ Sc(r * pu, r * 0.3, r * pu * 1.25 * min(kz, 1)))
        c.metti(ico(1), materiale("luccichio", "bianco", rough=0.2, emis=0.6),
                V @ T((sguardo[0] * r * 0.32 - r * 0.22, -r * 0.52, r * (0.3 * min(kz, 1) + sguardo[1] * 0.4))) @ Sc(r * 0.2))
        pts = []
        for lx, lz in linea:
            q = sul(s * x + s * lx * r * 0.85, z + lz * r, R, r * 0.12)
            pts.append(q)
        c.metti(tubo(pts, r * 0.17, 5), materiale("tratto", "scuro", rough=0.6), H @ visibile(not aperti, sul(s * x, z, R, -0.1)))
        if sopracc is not None:                       # sopracciglio: quota e inclinazione
            dz, inc = sopracc
            a = sul(s * (x - r * 0.65), z + r * (1.45 + dz - inc), R, r * 0.1)
            b = sul(s * (x + r * 0.75), z + r * (1.45 + dz + inc), R, r * 0.1)
            c.metti(tubo([a, (a + b) / 2 + Vector((0, 0, r * 0.12)), b], [r * 0.12, r * 0.17, r * 0.1], 5),
                    materiale("tratto", "scuro", rough=0.6), H)


def bocca(c, H, R, z, larg, aperta=0.0, curva=0.4):
    """Bocca: una linea che sorride (curva > 0) e un ovale scuro che si apre."""
    pts = []
    for i in range(5):
        t = i / 2 - 1
        pts.append(sul(t * larg, z + (t * t - 0.5) * larg * curva, R, 0.004))
    c.metti(tubo(pts, larg * 0.13, 5), materiale("tratto", "scuro", rough=0.6), H @ visibile(aperta <= 0, sul(0, z, R, -0.1)))
    p = sul(0, z, R)
    ap = max(aperta, 1e-4)
    M = H @ T(p) @ visibile(aperta > 0, (0, 0.1, 0)) @ Rx(-25)
    c.metti(sfera(8, 6), materiale("bocca_dentro", "#7A2038", rough=0.5), M @ Sc(larg * 0.75, 0.025, larg * ap))
    c.metti(sfera(6, 4), materiale("lingua", "orecchio", rough=0.5), M @ T((0, -0.012, -larg * ap * 0.45)) @ Sc(larg * 0.45, 0.02, larg * ap * 0.4))


def zampa(c, A, B, r0, r1, davanti, mat, unghie=True, runghia=0.034, lati=8):
    """Zampa tozza da A a B, con il piede arrotondato e tre unghie rivolte verso «davanti»."""
    A, B, f = Vector(A), Vector(B), Vector(davanti)
    d = (B - A).normalized()
    f = (f - d * f.dot(d)).normalized()
    c.metti(tubo([A, A.lerp(B, 0.55), B - d * r1 * 0.25, B + d * r1 * 0.35, B + d * r1 * 0.6],
                 [r0, (r0 + r1) / 2, r1, r1 * 0.92, r1 * 0.6], lati), mat)
    lato = d.cross(f)
    for a in (-42, 0, 42):
        q = f * math.cos(rad(a)) + lato * math.sin(rad(a))
        c.metti(sfera(6, 4), "unghia", T(B + d * r1 * 0.22 + q * r1 * 0.9) @ (Sc(runghia) if unghie else NULLA))


def orecchio_elefante(lung=0.42, alt=0.52, spess=0.05):
    """Orecchio a ventaglio nel piano XZ, attaccato in x = 0 e aperto verso +X: (bordo, interno rosa)."""
    prof = [(0, .30), (.30, .50), (.66, .56), (.93, .36), (1.0, .05), (.90, -.26), (.66, -.50), (.38, -.50), (.12, -.30), (0, -.18)]
    est = [(x * lung, z * alt) for x, z in prof]
    cx, cz = 0.5 * lung, 0.02 * alt
    inn = [(cx + (x - cx) * 0.74, cz + (z - cz) * 0.74) for x, z in est]
    v = [(x, 0, z) for x, z in est] + [(x, -spess, z) for x, z in inn] + [(cx, spess * 1.2, cz)]
    n = len(est)
    f = []
    for i in range(n):
        j = (i + 1) % n
        f.append([i, i + n, j + n, j])                # smusso davanti
        f.append([i, j, 2 * n])                       # dietro, bombato
    fuori = (v, f)
    cd = (cx * 1.05, -spess * 0.35, cz)               # centro incavato
    dentro = ([(x, -spess, z) for x, z in inn] + [cd], [[i, n, (i + 1) % n] for i in range(n)])
    return fuori, dentro


def orecchie(c, H, x, z, scala, indietro, giu, mat, y=0.02, copri=0.0):
    """Le due orecchie. indietro: gradi verso la schiena; giu: rotazione nel piano dello schermo;
    copri: da 0 a 1 le piega davanti agli occhi."""
    est, inn = orecchio_elefante()
    for s in (-1, 1):
        S = H @ Sc(s, 1, 1)                           # a sinistra si specchia
        M = S @ T((x + 0.02 * copri, y - 0.27 * copri, z + 0.02 * copri)) @ Rz(indietro) @ Ry(giu) @ Sc(scala)
        dietro = materiale("orecchio_dietro", mescola("zenzero", "scuro", 0.12)) if mat.name == "pelle" else mat
        for forma, m in ((est, lambda k: dietro if k % 2 else mat), (inn, "orecchio")):
            if s < 0:                                 # specchiando si rovesciano anche le facce
                forma = (forma[0], [list(reversed(q)) for q in forma[1]])
            c.metti(forma, m, M)


def fazzoletto(c, M, col, lato=0.19, onda=0.0):
    """Fazzoletto a quadretti annodato: nodo, due orecchiette e la punta che pende (verso -Z)."""
    chiaro, scuro = materiale("crema"), materiale(col)
    n = 3

    def fn(u, v):
        a, b = (u - 0.5) * lato, (v - 0.5) * lato
        x, z = (a - b) * 0.72, -(a + b) * 0.9 - lato * 0.78
        return Vector((x + onda * z * 0.5, 0.022 * math.sin(9 * (u + v) + 2 * onda) - 0.01, z))
    c.metti(griglia(fn, n, n), lambda k: scuro if (k // n + k % n) % 2 == 0 else chiaro, M)
    c.metti(ico(1), scuro, M @ Sc(0.042, 0.042, 0.036))
    for s in (-1, 1):
        c.metti(([(0, 0, 0), (s * 0.10, -0.02, 0.065), (s * 0.11, 0.0, -0.005), (s * 0.03, 0.03, 0.02)],
                 [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]]), chiaro if s > 0 else scuro, M)


# ---------------------------------------------------------------------------
# ZENZERO (1,2 di altezza; guarda verso -Y, origine a terra al centro)
# ---------------------------------------------------------------------------
CENTRO_ZENZERO = Vector((0, 0, 0.60))      # attorno a questo punto ruota in volo
R_TESTA = (0.37, 0.34, 0.34)


def _posa(**k):
    """Posa di Zenzero: valori di base e differenze."""
    p = dict(gonf=1.0, guance=1.0, schiaccia=1.0, occhi="aperti", sguardo=(0, 0), sopracc=(0, 0),
             testa=(0, 0, 0), incl=(0, 0), orecchie=(18, 0), copri=0.0,
             mani=((-0.47, -0.16, 0.36), (0.47, -0.16, 0.36)), piedi=((-0.23, -0.17, 0.085), (0.23, -0.17, 0.085)),
             piede_su=False, bocca=0.0, curva=0.45, sciarpa=(-80, -96, -86), coda=0.0, tazza=False, pepe=False,
             ruota=0.0, tromba=("puntata", -90), scala_or=1.0, stelle=False)
    p.update(k)
    return p


def _gonfio(i):
    """Cinque gradi di gonfiore: 0 = a riposo, 4 = pieno (corpo e guance x1,4)."""
    t = i / 4
    return _posa(gonf=1 + 0.4 * t, guance=1 + 0.95 * t, occhi="aperti" if i < 3 else "stupiti",
                 sguardo=(0, 0.25 * t), sopracc=(0.25 * t, -0.18 * t), orecchie=(18 - 26 * t, -14 * t), curva=0.35 - 0.6 * t,
                 mani=((-0.47 - 0.17 * t, -0.16, 0.36 + 0.24 * t), (0.47 + 0.17 * t, -0.16, 0.36 + 0.24 * t)),
                 piedi=((-0.23 - 0.03 * t, -0.17 - 0.05 * t, 0.085), (0.23 + 0.03 * t, -0.17 - 0.05 * t, 0.085)),
                 sciarpa=(-80 + 10 * t, -96 + 30 * t, -86 + 30 * t), coda=0.35 * t, tromba=("puntata", -55))


def _volo(k):
    """Volo in otto inclinazioni di 45°: 0 = in su, poi in senso orario. Le zampe scalciano."""
    q = 1 if k % 2 else -1
    return _posa(gonf=1.08, guance=1.15, occhi="stupiti" if k in (3, 4, 5) else "aperti", sopracc=(0.35, -0.12), sguardo=(0, 0.35),
                 orecchie=(26, 26 + 5 * q), bocca=0.75, piede_su=True,
                 mani=((-0.60, -0.14, 0.62 + 0.06 * q), (0.60, -0.14, 0.62 - 0.06 * q)),
                 piedi=((-0.27, -0.20 - 0.10 * q, -0.02 + 0.04 * q), (0.27, -0.20 + 0.10 * q, -0.02 - 0.04 * q)),
                 sciarpa=(-125, -112 + 10 * q, -100 - 14 * q), coda=-0.55, ruota=45 * k, tromba=("puntata", -90 - 45 * k))


POSE_ZENZERO = {
    "seduto": _posa(testa=(0.0, -0.03, -0.10), incl=(6, 6), occhi="socchiusi", sguardo=(0.2, -0.4), sopracc=(0.05, -0.28), orecchie=(26, 20),
                    schiaccia=0.93, mani=((-0.30, -0.42, 0.40), (0.30, -0.42, 0.30)),
                    piedi=((-0.31, -0.50, 0.13), (0.31, -0.50, 0.13)), piede_su=True, curva=-0.5, tromba=("rilassata", 0)),
    "gonfio_0": _gonfio(0), "gonfio_1": _gonfio(1), "gonfio_2": _gonfio(2), "gonfio_3": _gonfio(3), "gonfio_4": _gonfio(4),
    "starnuto": _posa(gonf=0.94, guance=0.95, testa=(0, -0.09, -0.02), incl=(12, 0), occhi="strizzati", sopracc=(-0.25, -0.30),
                      orecchie=(58, -12), bocca=1.15, mani=((-0.52, 0.10, 0.62), (0.52, 0.10, 0.62)), sciarpa=(155, 170, 160), coda=0.6,
                      tromba=("puntata", -40)),
    **{"volo_%d" % k: _volo(k) for k in range(8)},
    "atterraggio": _posa(schiaccia=0.70, gonf=1.10, testa=(0, -0.05, -0.05), occhi="strizzati", sopracc=(-0.2, -0.2), orecchie=(10, -34),
                         mani=((-0.62, -0.26, 0.16), (0.62, -0.26, 0.16)), piedi=((-0.36, -0.26, 0.085), (0.36, -0.26, 0.085)),
                         sciarpa=(178, 160, 150), coda=0.7, curva=-0.4, tromba=("puntata", -20)),
    "stordito": _posa(schiaccia=0.93, testa=(0.02, -0.03, -0.09), incl=(0, 12), occhi="chiusi", orecchie=(-150, -16), copri=1.0, scala_or=0.80, stelle=True, bocca=0.55,
                      mani=((-0.44, -0.30, 0.22), (0.44, -0.30, 0.22)), piedi=((-0.33, -0.48, 0.13), (0.33, -0.48, 0.13)),
                      piede_su=True, curva=-0.5, tromba=("rilassata", 0)),
    "impolverato": _posa(gonf=1.12, guance=1.45, testa=(0, -0.02, 0), incl=(-6, -5), occhi="strizzati", sopracc=(0.1, -0.35), orecchie=(30, 10),
                         pepe=True, mani=((-0.54, -0.18, 0.60), (0.54, -0.18, 0.60)), curva=-0.6, tromba=("puntata", 60)),
    "felice": _posa(testa=(0, 0, 0.0), incl=(-4, -5), occhi="felici", sopracc=(0.05, 0), orecchie=(6, -10), tazza=True, curva=0.9, schiaccia=0.95,
                    mani=((-0.17, -0.55, 0.42), (0.17, -0.55, 0.42)), piedi=((-0.33, -0.48, 0.13), (0.33, -0.48, 0.13)),
                    piede_su=True, coda=0.4, tromba=("puntata", 35)),
}


def zenzero(posa="gonfio_0", fazzoletti=2):
    """L'elefantino senza proboscide. c.perno è la matrice che porta la proboscide sul muso."""
    P = POSE_ZENZERO[posa] if isinstance(posa, str) else posa
    c = Costruttore()
    pelle = materiale("pelle", "zenzero", rough=0.6)
    s, sz = P["gonf"], P["gonf"] * P["schiaccia"]
    sl = s * (1 + (1 - P["schiaccia"]) * 0.55)                # schiacciato si allarga
    cz = 0.04 + 0.38 * sz                                      # centro del corpo
    # corpo e pancia
    c.metti(sfera(12, 8), pelle, ell(0, 0, cz, 0.40 * sl, 0.36 * sl, 0.38 * sz))
    c.metti(sfera(10, 7), materiale("pancia"), ell(0, -0.185 * sl, cz - 0.045 * sz, 0.30 * sl, 0.215 * sl, 0.285 * sz))
    # zampe: braccia e gambe
    for i, x in enumerate((-1, 1)):
        spalla = (x * 0.27 * sl, -0.10 * sl, cz + 0.13 * sz)
        zampa(c, spalla, P["mani"][i], 0.10, 0.092, (x * 0.35, -1, 0.1), pelle, runghia=0.028)
        anca = (x * 0.17 * sl, -0.06 * sl, cz - 0.16 * sz)
        zampa(c, anca, P["piedi"][i], 0.13, 0.13, (0, -1, 0.05) if not P["piede_su"] else (x * 0.1, -0.25, 1), pelle, runghia=0.036)
    # coda che gira di lato, con i fazzoletti annodati (segnano gli starnuti rimasti)
    cd = P["coda"]
    a = Vector((0.24 * sl, 0.20 * sl, cz - 0.16 * sz))
    p1 = Vector((0.46 * sl, 0.20, cz - 0.17 * sz + 0.02 * cd))
    p2 = Vector((0.46 * sl + 0.17, 0.12, cz - 0.10 * sz + 0.12 * cd))
    p3 = Vector((0.46 * sl + 0.33, 0.08, cz + 0.05 * sz + 0.24 * cd))
    p4 = Vector((0.46 * sl + 0.40, 0.07, cz + 0.22 * sz + 0.34 * cd))
    c.metti(tubo([a, p1, p2, p3, p4], [0.05, 0.036, 0.028, 0.024, 0.02], 6), pelle)
    c.metti(ico(1), "zenzero_scuro", T(p4) @ Sc(0.042, 0.042, 0.06))
    for i, (p, col) in enumerate(((p1.lerp(p2, 0.35), "magenta"), (p3.lerp(p4, 0.45), "turchese"))):
        fazzoletto(c, T(p + Vector((0, -0.03, 0))) @ Ry(-8 + 16 * i - 25 * min(cd, 0)) @ visibile(i < fazzoletti), col)
    # testa
    hs = 1 + 0.30 * (P["gonf"] - 1)
    tx, ty, tz = P["testa"]
    H = (T((tx, -0.12 - 0.22 * (s - 1) + ty, cz + 0.375 * sz + tz)) @ Rx(P["incl"][0]) @ Ry(P["incl"][1]) @ Sc(hs))
    # sciarpa: anello di lana attorno al collo e coda di tre segmenti
    zs = cz + 0.165 * sz
    lana, lana2 = materiale("sciarpa", "zafferano", rough=0.9), materiale("sciarpa_scura", mescola("zafferano", "paprica", 0.35), rough=0.9)
    c.metti(toro(0.355 * sl, 0.075, 14, 6, 1.0, 0.98), lambda k: lana if (k // 6) % 2 else lana2, T((0, -0.045 * sl, zs)) @ Rx(6))
    p = Vector((-0.235 * sl, -0.36 * sl, zs - 0.03))
    c.metti(ico(1), lana2, T(p) @ Sc(0.075, 0.06, 0.075))
    q = p.copy()
    for i, ang in enumerate(P["sciarpa"]):
        d = Vector((math.cos(rad(ang)), -0.10 if i == 0 else 0.0, math.sin(rad(ang)))).normalized()
        q2 = q + d * 0.145
        c.metti(tubo([q, q2], [0.072 + 0.006 * i, 0.078 + 0.008 * i], 4), lana if i % 2 == 0 else lana2)
        q = q2
    c.metti(tubo([q, q + d * 0.05], [0.07, 0.10], 4), materiale("frangia", "crema", rough=0.9))
    c.metti(sfera(12, 8), pelle, H @ Sc(*R_TESTA))
    g = P["guance"]
    for x in (-1, 1):
        M = H @ T((x * (0.205 + 0.035 * g), -0.17 - 0.015 * g, -0.115)) @ Sc(g)
        c.metti(sfera(8, 6), pelle, M @ Sc(0.125, 0.115, 0.11))
        c.metti(sfera(8, 5), materiale("guancia", mescola("orecchio", "naso", 0.25), rough=0.6), M @ T((x * 0.035, -0.075, 0.005)) @ Rz(x * 28) @ Sc(0.075, 0.05, 0.062))
    occhi(c, H, R_TESTA, 0.178, 0.085, 0.088, P["occhi"], P["sguardo"], sopracc=P["sopracc"])
    bocca(c, H, R_TESTA, -0.215, 0.085, P["bocca"], P["curva"])
    orecchie(c, H, 0.29, 0.09 + 0.10 * P["copri"], P["scala_or"], P["orecchie"][0], P["orecchie"][1], pelle, copri=P["copri"])
    for x, l in ((-0.05, 0.09), (0.0, 0.13), (0.05, 0.09)):    # ciuffo
        c.metti(tubo([(x * 0.6, 0, 0.32), (x * 1.3, -0.01, 0.35 + l * 0.6), (x * 2.2 + 0.02, -0.04, 0.33 + l)], [0.03, 0.022, 0.006], 5), "zenzero_scuro", H)
    c.perno = H @ T((0, -0.335, -0.03))
    # tazza di brodo fra le mani, con il fumo
    V = visibile(P["tazza"], (0, -0.2, 0.4)) @ T((0, -0.56, 0.36))
    c.metti(tornio([(0, 0), (0, 0.075), (0.03, 0.06), (0.06, 0.12), (0.15, 0.155), (0.15, 0.135), (0.13, 0)], 10), "turchese", V)
    c.metti(cilindro(10, 0.135, None, 0.02), materiale("brodo", "zafferano", rough=0.25, coat=0.5), V @ T((0, 0, 0.135)))
    for x, z, r in ((-0.05, 0.22, 0.028), (0.03, 0.29, 0.036), (-0.02, 0.37, 0.026)):
        c.metti(ico(1), materiale("vapore", "bianco", rough=1.0, emis=0.25), V @ T((x, -0.03, z)) @ Sc(r))
    # macchie e granelli di pepe
    rnd = random.Random(5)
    pe, pc = materiale("pepe", "pepe", rough=0.9), materiale("pepe_chiaro", "pepe_chiaro", rough=0.9)
    for i in range(44):
        testa_ = i % 2 == 0
        R = R_TESTA if testa_ else (0.40 * sl, 0.36 * sl, 0.38 * sz)
        x, z = rnd.uniform(-0.8, 0.8) * R[0], rnd.uniform(-0.6, 0.85) * R[2]
        if (x / R[0]) ** 2 + (z / R[2]) ** 2 > 0.85:
            x, z = x * 0.7, z * 0.7
        p = sul(x, z, R, 0.0 if testa_ else 0.05 * sl)
        r = rnd.uniform(0.02, 0.036) if i % 5 else 0.075
        M = (H if testa_ else T((0, 0, cz))) @ T(p) @ visibile(P["pepe"], (0, 0.1, 0)) @ Sc(r, r * 0.6, r)
        c.metti(ico(1), pc if i % 5 == 0 or i % 3 == 0 else pe, M)
    # stelline che girano sopra la testa di chi è stordito
    punte = [((0.085 if j % 2 == 0 else 0.038) * math.sin(math.pi * j / 5), 0, (0.085 if j % 2 == 0 else 0.038) * math.cos(math.pi * j / 5)) for j in range(10)]
    stella = (punte + [(0, -0.035, 0), (0, 0.035, 0)], [[j, (j + 1) % 10, 10] for j in range(10)] + [[(j + 1) % 10, j, 11] for j in range(10)])
    for i, (x, y, z) in enumerate(((-0.34, -0.12, 0.40), (0.0, -0.30, 0.50), (0.35, -0.10, 0.43))):
        c.metti(stella, materiale("stellina", "curcuma", rough=0.5, emis=0.35), H @ T((x, y, z)) @ Ry(-18 + 20 * i) @ visibile(P["stelle"], (-x, 0.1 - y, -z)))
    if P["ruota"]:
        c.trasforma(attorno(CENTRO_ZENZERO, Ry(P["ruota"])))
    return c


def proboscide(posa="puntata"):
    """Proboscide con l'origine nel perno. «puntata» è dritta verso +X (il gioco la ruota nello
    schermo), «rilassata» pende e arriccia la punta."""
    c = Costruttore()
    if posa == "puntata":
        pts = [(-0.02, 0.03, 0), (0.05, -0.07, 0), (0.17, -0.12, 0), (0.32, -0.13, 0), (0.48, -0.13, 0), (0.60, -0.13, 0), (0.71, -0.13, 0), (0.755, -0.13, 0)]
    else:
        pts = [(0, 0.03, 0.0), (0, -0.08, -0.03), (0.0, -0.155, -0.12), (0.01, -0.175, -0.23), (0.05, -0.18, -0.33), (0.13, -0.18, -0.395), (0.215, -0.18, -0.38), (0.245, -0.18, -0.35)]
    rag = [0.125, 0.122, 0.108, 0.097, 0.09, 0.092, 0.112, 0.10]
    pelle, piega, naso = materiale("pelle", "zenzero", rough=0.6), materiale("zenzero_scuro"), materiale("naso", "naso", rough=0.35, coat=0.4)
    n = 10

    def mat(k):
        i = k // n
        if i >= 7:                                     # tappi: dietro pelle, davanti naso
            return pelle if k == 7 * n else naso
        return naso if i >= 5 else (piega if i in (2, 4) else pelle)
    c.metti(tubo(pts, rag, n), mat)
    a, b = Vector(pts[-2]), Vector(pts[-1])
    d = (b - a).normalized()
    lato = Vector((0, 1, 0))
    alto = d.cross(lato)
    for s in (-1, 1):                                   # narici
        c.metti(sfera(6, 4), materiale("narice", "#7A2038", rough=0.6), T(b + d * 0.002 + alto * s * 0.042) @ Sc(0.024))
    return c


def zenzero_intero(posa="gonfio_0", angolo=None, fazzoletti=2):
    """Zenzero con la proboscide montata. angolo: direzione sullo schermo in gradi (0 = destra, 90 = su)."""
    P = POSE_ZENZERO[posa] if isinstance(posa, str) else posa
    c = zenzero(posa, fazzoletti)
    tipo, ang = P["tromba"]
    if angolo is not None:
        ang, tipo = angolo, "puntata"
    if tipo == "puntata":
        M = T(c.perno.to_translation()) @ Ry(-ang)      # l'angolo è assoluto sullo schermo
    else:
        M = c.perno
    c.unisci(proboscide(tipo), M)
    return c


# ---------------------------------------------------------------------------
# COSE DA SOFFIARE
# ---------------------------------------------------------------------------
APPOGGIO = {}             # quota del piano d'appoggio di ogni piattaforma, dall'origine alla base
ONDE_TENDA = {"sgonfia": -0.35, "mezza_1": 0.15, "mezza_2": 0.62, "gonfia": 1.0}


def tenda(posa="sgonfia", colore="magenta"):
    """Tenda a strisce larga 2,4. Sgonfia fa la pancia in giù, gonfia è una cupola che rimbalza."""
    g = ONDE_TENDA[posa]
    c = Costruttore()
    a, b = materiale(colore, rough=0.75), materiale("crema", rough=0.75)
    L, P, ZA, ZB = 2.4, 1.15, 0.95, 0.52          # larghezza, sporgenza, quota al muro e davanti
    nu, nv = 16, 6

    def fn(u, v):
        x = (u - 0.5) * L
        campana = math.sin(math.pi * u) ** 0.7 * math.sin(math.pi * (0.10 + 0.86 * v)) ** 0.8 if 0 < u < 1 else 0.0
        onda = 0.025 * math.cos(math.pi * 8 * u) * (1 - max(g, 0))
        return Vector((x * (1 + 0.03 * max(g, 0)), -P * v, ZA + (ZB - ZA) * v + (0.85 if g > 0 else 0.45) * g * campana + onda + 0.32 * min(g, 0) * v * math.sin(math.pi * u)))
    c.metti(griglia(fn, nu, nv), lambda k: a if (k // nv // 2) % 2 == 0 else b)

    # balza smerlata davanti, che si alza un poco quando la tenda è piena
    alza = max(g, 0)
    for s in range(8):
        u0, u1 = s / 8, (s + 1) / 8
        A, B = fn(u0, 1), fn(u1, 1)
        pts = [A, B] + [A.lerp(B, t) + Vector((0, -0.10 * alza - 0.02, -h * (1 - 0.25 * alza))) for t, h in ((1, .15), (.75, .22), (.5, .245), (.25, .22), (0, .15))]
        retro = [q + Vector((0, 0.02, 0)) for q in pts]
        n = len(pts)
        c.metti((pts + retro, [list(range(n)), list(reversed(range(n, 2 * n)))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]),
                a if s % 2 == 0 else b)
    # bordo chiaro che si legge anche al buio
    c.metti(tubo([fn(i / 16, 1) + Vector((0, -0.015, 0.012)) for i in range(17)], 0.034, 5), bordo())
    # telaio di legno: staffe laterali e listello al muro
    for s in (-1, 1):
        x = s * L / 2
        c.metti(tubo([(x, -0.02, 0.05), (x, -P, ZB - 0.03)], 0.028, 5), "legno")
        c.metti(tubo([(x, 0, ZA), (x, -P, ZB - 0.02)], 0.028, 5), "legno")
        c.metti(scatola(0.09, 0.08, 1.0), "legno", T((x, 0.0, 0.5)))
    c.metti(scatola(L + 0.12, 0.09, 0.09), "legno", T((0, 0, ZA + 0.01)))
    return c


def girandola_ruota():
    """Ruota a sei pale di carta, diametro 1, origine nel mozzo; gira attorno a Y."""
    c = Costruttore()
    for k, col in enumerate(("magenta", "curcuma", "turchese") * 2):
        M = Ry(-60 * k)
        # pala: un triangolo aperto e la punta ripiegata verso il mozzo
        c.metti(([(0, 0, 0), (0.50, 0, 0.03), (0.40, -0.015, 0.29), (0.20, -0.10, 0.25), (0.03, -0.13, 0.04)],
                 [[0, 1, 2], [0, 2, 3], [0, 3, 4]]), lambda i, col=col: materiale(col) if i == 0 else materiale(col + "_piega", mescola(col, "crema", 0.45)), M)
    c.metti(cilindro(8, 0.075, None, 0.10), "ottone", T((0, -0.13, 0)) @ Rx(90))
    c.metti(cilindro(6, 0.025, None, 0.30), "legno", T((0, 0.05, 0)) @ Rx(90))
    return c


def girandola_piattaforma(sola=False):
    """Pedana di legno appesa alla corda: larga 1,5; origine alla base."""
    c = Costruttore()
    for i in range(4):
        c.metti(scatola(0.355, 0.66, 0.09), "legno" if i % 2 else materiale("legno_chiaro", mescola("legno", "vimini", 0.5)), T((-0.555 + 0.37 * i, 0, 0.12)))
    c.metti(scatola(1.52, 0.10, 0.07), "legno_scuro", T((0, 0.18, 0.04)))
    c.metti(scatola(1.52, 0.10, 0.07), "legno_scuro", T((0, -0.18, 0.04)))
    c.metti(scatola(1.52, 0.05, 0.10), bordo(), T((0, -0.35, 0.12)))
    corda = materiale("corda", "#D8B98A", rough=0.95)
    for s in (-1, 1):
        c.metti(tubo([(s * 0.66, 0.12, 0.16), (0, 0.12, 0.95)], 0.02, 5), corda)
    c.metti(toro(0.055, 0.018, 8, 5), "ottone", T((0, 0.12, 0.98)) @ Rx(90))
    c.metti(tubo([(0, 0.12, 1.02), (0, 0.12, 2.35)], 0.02, 5), corda)
    return c


def girandola_sostegno():
    """Palo a muro con la carrucola: la corda della pedana ci passa sopra."""
    c = Costruttore()
    c.metti(scatola(0.12, 0.10, 1.1), "legno", T((0, 0.10, 0.55)))
    c.metti(tubo([(0, 0.08, 1.0), (0.98, 0.08, 1.0)], 0.04, 6), "legno")
    c.metti(tubo([(0, 0.08, 0.55), (0.45, 0.08, 1.0)], 0.03, 6), "legno")
    c.metti(cilindro(10, 0.13, None, 0.07), "ottone", T((0.98, 0.05, 1.0)) @ Rx(90))
    c.metti(cilindro(10, 0.05, None, 0.10), "legno_scuro", T((0.98, 0.05, 1.0)) @ Rx(90))
    c.metti(tubo([(0.0, 0.02, 1.04), (0.5, 0.02, 1.10), (0.98, 0.02, 1.13)], 0.02, 5), materiale("corda", "#D8B98A", rough=0.95))
    return c


def _vimini(k, seg, fila):
    return "vimini" if (k % seg + fila) % 2 == 0 else "vimini_scuro"


def cesto(coperchio=False):
    """Cesto di vimini da 0,7, intrecciato a due toni."""
    c = Costruttore()
    seg = 14
    prof = [(0, 0.25), (0.09, 0.29), (0.18, 0.32), (0.27, 0.338), (0.36, 0.342), (0.45, 0.33)]
    c.metti(tornio(prof + [(0.45, 0.28), (0.10, 0.22)], seg), lambda k: _vimini(k, seg, k // seg) if k < 5 * seg else "vimini_scuro")
    c.metti(toro(0.325, 0.036, 14, 6), "vimini", T((0, 0, 0.46)))
    c.metti(toro(0.262, 0.03, 14, 5), "vimini_scuro", T((0, 0, 0.025)))
    for s in (-1, 1):
        c.metti(tubo([(s * 0.33, -0.08, 0.36), (s * 0.41, -0.05, 0.40), (s * 0.41, 0.05, 0.40), (s * 0.33, 0.08, 0.36)], 0.024, 5), "vimini_scuro")
    if coperchio:
        c.metti(tornio([(0.47, 0.35), (0.53, 0.33), (0.60, 0.18), (0.62, 0)], seg), lambda k: _vimini(k, seg, k // seg))
        c.metti(sfera(6, 4), "vimini_scuro", T((0, 0, 0.64)) @ Sc(0.055))
    return c


def pila_cesti():
    """Tre cesti uno sull'altro, quello in cima col coperchio."""
    c = Costruttore()
    c.unisci(cesto(), T((0, 0, 0)))
    c.unisci(cesto(), T((0.05, 0, 0.47)) @ Rz(25) @ Ry(3))
    c.unisci(cesto(True), T((-0.03, 0, 0.95)) @ Rz(60) @ Ry(-4))
    return c


def cesto_pezzi():
    """Pezzi sparsi del cesto crollato: spicchi di parete, fondo, coperchio e manico."""
    c = Costruttore()
    rnd = random.Random(3)
    for i, (x, z, a) in enumerate(((-0.55, 0.12, 20), (0.45, 0.16, -35), (0.05, 0.30, 100), (-0.15, 0.02, 0), (0.75, 0.03, 60))):
        def fn(u, v, i=i):
            t = rad(-38 + 76 * u)
            r = 0.27 + 0.07 * v
            irr = 0.05 * (1 if int(u * 4) % 2 else 0) if v == 1 else 0
            return Vector((r * math.sin(t), -r * math.cos(t) + 0.27, 0.42 * v + irr))
        c.metti(griglia(fn, 4, 4), lambda k: _vimini(k // 4 + k % 4, 99, 0), T((x, -0.12 * (i % 3), z)) @ Ry(a) @ Rx(-20 - 12 * i))
    c.metti(tornio([(0, 0.35), (0.06, 0.33), (0.13, 0.18), (0.15, 0)], 14), lambda k: _vimini(k, 14, k // 14), T((0.35, -0.25, 0.02)) @ Rx(12))
    c.metti(tubo([(-0.10, 0, 0), (-0.05, 0, 0.09), (0.05, 0, 0.09), (0.10, 0, 0)], 0.024, 5), "vimini_scuro", T((-0.35, -0.32, 0.04)) @ Ry(20))
    for i in range(9):
        x, z, a = rnd.uniform(-0.9, 0.9), rnd.uniform(0.03, 0.55), rnd.uniform(0, 180)
        c.metti(tubo([(-0.09, 0, 0), (0, 0, 0.015), (0.09, 0, 0)], 0.014, 4), "vimini_scuro" if i % 2 else "vimini", T((x, rnd.uniform(-0.35, 0.1), z)) @ Ry(a))
    return c.appoggia()


SPEZIE = {"curcuma": "curcuma", "paprica": "paprica", "indaco": "indaco"}


def mucchio_spezia(nome="curcuma"):
    """Cono di spezia da 0,8 su un piatto d'ottone con il piede."""
    c = Costruttore()
    ott = materiale("ottone_lucido", "ottone", rough=0.3, metal=0.7)
    c.metti(tornio([(0, 0.20), (0.03, 0.18), (0.06, 0.08), (0.10, 0.08), (0.13, 0.30), (0.18, 0.44), (0.20, 0.44), (0.16, 0.36), (0.15, 0)], 14), ott)
    rnd = random.Random(8)
    v, f = tornio([(0.15, 0.37), (0.27, 0.325), (0.42, 0.22), (0.56, 0.115), (0.66, 0.035), (0.68, 0)], 11)
    v = [(x * rnd.uniform(0.93, 1.06), y * rnd.uniform(0.93, 1.06), z) for x, y, z in v]
    chiaro = materiale(nome + "_chiara", mescola(SPEZIE[nome], "crema", 0.28), rough=0.95)
    mm = materiale("spezia_" + nome, SPEZIE[nome], rough=0.95, emis=0.12)
    c.metti((v, f), lambda k: chiaro if (k * 7) % 5 == 0 else mm)
    for i in range(7):
        a = 2.4 * i
        c.metti(ico(1), mm, T((0.36 * math.cos(a), 0.36 * math.sin(a), 0.19)) @ Sc(0.03))
    return c


def pepe_rosa():
    """Barattolo di pepe rosa: ricarica gli starnuti."""
    c = Costruttore()
    smalto = materiale("smalto_rosa", "pepe_rosa", rough=0.25, coat=0.6, emis=0.10)
    c.metti(tornio([(0, 0.17), (0.04, 0.21), (0.20, 0.25), (0.33, 0.22), (0.40, 0.155), (0.45, 0.155), (0.47, 0.18), (0.50, 0.18), (0.50, 0.14), (0.45, 0.13), (0.45, 0)], 12), smalto)
    c.metti(toro(0.242, 0.018, 12, 5), "crema", T((0, 0, 0.25)))
    # fiocchetto di decorazione: un grano di pepe grande sul davanti
    c.metti(sfera(8, 5), "crema", ell(0, -0.215, 0.17, 0.085, 0.03, 0.07))
    c.metti(sfera(8, 5), materiale("grano_rosa", "#D94F78", rough=0.4), ell(0, -0.24, 0.17, 0.05, 0.03, 0.045))
    grano, grano2 = materiale("grano_rosa", "#D94F78", rough=0.4), materiale("grano_chiaro", "#FFC2D1", rough=0.4)
    for i in range(13):
        a, r = 2.4 * i, 0.034 * math.sqrt(i) * 1.05
        c.metti(ico(1), grano if i % 3 else grano2, T((r * math.cos(a), r * math.sin(a), 0.50 + 0.06 * (1 - r / 0.13))) @ Sc(0.042))
    return c


def candita(nome):
    """Frutta candita da 0,35: lucida, chiara, con il contorno di zucchero."""
    c = Costruttore()

    def luc(n, col, e=0.18):
        return materiale("candita_" + n, col, rough=0.18, coat=0.8, emis=e)
    zuc = materiale("zucchero", "bianco", rough=0.35, emis=0.25)
    if nome == "arancia":                             # spicchio visto di fronte, buccia in basso
        def arco(r, n=12, z0=0.0):
            return [(r * math.cos(math.pi + math.pi * i / n), z0 + r * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)]
        c.metti(prisma(arco(0.20), 0.13), luc("buccia", "#FF9A1F"), T((0, 0, 0.20)))
        c.metti(prisma(arco(0.175), 0.15), luc("albedo", "crema"), T((0, 0, 0.198)))
        for i in range(4):
            a0, a1 = 180 + 45 * i + 4, 180 + 45 * (i + 1) - 4
            p = [(0.022 * math.cos(rad(180 + 45 * i + 22.5)), 0.022 * math.sin(rad(180 + 45 * i + 22.5)))]
            p += [(0.158 * math.cos(rad(a0 + (a1 - a0) * t / 3)), 0.158 * math.sin(rad(a0 + (a1 - a0) * t / 3))) for t in range(4)]
            c.metti(prisma(p, 0.17), luc("polpa", "#FFB52E"), T((0, 0, 0.196)))
    elif nome == "ciliegia":
        for x, z in ((-0.095, 0.10), (0.095, 0.115)):
            c.metti(sfera(9, 7), luc("ciliegia", "#F0355A"), T((x, 0, z)) @ Sc(0.10))
            c.metti(tubo([(x, 0, z + 0.085), (x * 0.75, 0, z + 0.17), (0.01, 0, 0.345)], 0.012, 5), "vimini_scuro")
            c.metti(ico(1), zuc, T((x - 0.035, -0.082, z + 0.04)) @ Sc(0.02))
        c.metti(prisma([(0, 0), (0.06, 0.04), (0.14, 0.03), (0.17, -0.01), (0.10, -0.045), (0.03, -0.03)], 0.02), luc("foglia", "#7CC96B"), T((0.01, 0, 0.33)))
    elif nome == "dattero":
        c.metti(sfera(9, 7), luc("dattero", "#C9702F"), T((0, 0, 0.13)) @ Ry(62) @ Sc(0.105, 0.10, 0.19))
        c.metti(sfera(8, 5), luc("mandorla", "crema"), T((0.01, -0.075, 0.155)) @ Ry(62) @ Sc(0.045, 0.045, 0.125))
        for i in range(6):
            a = -0.13 + 0.052 * i
            c.metti(ico(1), zuc, T((a, -0.09 if i % 2 else -0.075, 0.06 + 0.055 * i * 0.6 - (0.02 if i % 2 else -0.035))) @ Sc(0.014))
    else:                                             # stella di cedro
        def stella(r1, r2):
            return [((r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / 5), (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / 5)) for i in range(10)]
        c.metti(prisma(stella(0.20, 0.105), 0.10), luc("cedro", "#B9DB4A"), T((0, 0, 0.17)))
        c.metti(prisma(stella(0.145, 0.072), 0.125), luc("cedro_chiaro", "#E9F2A0"), T((0, 0, 0.17)))
        for i in range(5):
            a = 2 * math.pi * i / 5
            c.metti(ico(1), zuc, T((0.10 * math.sin(a), -0.066, 0.17 + 0.10 * math.cos(a))) @ Sc(0.014))
    return c


def nuvola_starnuto(k=0):
    """Sbuffo dello starnuto in sei fotogrammi: parte dall'origine verso +X. Neutra, la colora il gioco."""
    t = k / 5
    c = Costruttore()
    rnd = random.Random(21)
    m, m2 = materiale("nuvola_neutra", "bianco", rough=1.0, emis=0.10), materiale("nuvola_ombra", "#D9D9E3", rough=1.0)
    for i in range(16):
        f = (i + 0.7) / 16                            # distanza dalla bocca
        ang = rnd.uniform(-1, 1) * 24 * (0.4 + 0.6 * f)
        r0 = 0.06 + 0.20 * f * rnd.uniform(0.75, 1.15)
        corsa = 0.15 + 1.45 * (1 - (1 - t) ** 2)
        d = corsa * (0.22 + 0.78 * f) if t < 0.65 else corsa * (0.22 + 0.78 * f) * (1 + 0.12 * (t - 0.65))
        r = r0 * (0.45 + 1.0 * min(1, t * 1.9)) * (1 if t < 0.55 else max(0.0, 1 - ((t - 0.55) / 0.62) * (1.25 - 0.55 * f)))
        gi = rnd.uniform(-0.12, 0.12)
        c.metti(ico(1), m if i % 3 else m2, T((d * math.cos(rad(ang)), gi, d * math.sin(rad(ang)) + 0.10 * t * t)) @ Rz(40 * i) @ Sc(max(r, 1e-4)))
    for i in range(9):                                # goccioline veloci
        ang = rnd.uniform(-26, 26)
        d = (0.25 + 1.75 * (1 - (1 - t) ** 2.4)) * rnd.uniform(0.75, 1.05)
        r = 0.034 * (1 - 0.75 * t)
        c.metti(ico(1), m, T((d * math.cos(rad(ang)), -0.12, d * math.sin(rad(ang)) - 0.10 * t * t)) @ Sc(r * 1.8, r, r))
    return c


def nuvola_spezia(k=0):
    """Esplosione di spezia in otto fotogrammi: grappolo di sfere sfaccettate, neutro da colorare."""
    t = k / 7
    c = Costruttore()
    rnd = random.Random(33)
    m = materiale("nuvola_neutra", "bianco", rough=1.0, emis=0.10)
    m2 = materiale("nuvola_ombra", "#D9D9E3", rough=1.0)
    apre = 1 - (1 - t) ** 2.6
    for i in range(24):
        z = 1 - 2 * (i + 0.5) / 24
        a = 2.399 * i
        q = math.sqrt(1 - z * z)
        d = Vector((q * math.cos(a), q * math.sin(a) * 0.55, z))
        R = (0.10 + 0.62 * apre) * rnd.uniform(0.72, 1.08)
        r = rnd.uniform(0.17, 0.27) * (0.5 + 0.75 * min(1, t * 2.4))
        if t > 0.45:                                  # si sfalda: ogni sbuffo rimpicciolisce a modo suo
            r *= max(0.0, 1 - ((t - 0.45) / 0.62) * rnd.uniform(0.85, 1.15))
        c.metti(ico(1), m if i % 4 else m2, T(d * R + Vector((0, 0, 0.75 + 0.22 * t))) @ Rz(33 * i) @ Sc(max(r, 1e-4)))
    for i in range(14):
        a = 2.399 * i + 1
        d = (0.2 + 1.05 * apre) * rnd.uniform(0.8, 1.1)
        c.metti(ico(1), m, T((d * math.cos(a), -0.2, 0.75 + d * math.sin(a) * 0.85 - 0.25 * t * t)) @ Sc(0.045 * (1 - 0.8 * t)))
    return c


LARG_PEPE = 4.5           # passo di ripetizione del fronte di pepe


def fronte_pepe():
    """Fronte della nuvola di pepe: striscia che si ripete ogni 4,5 unità in orizzontale.
    Volute tonde con un ricciolo di fumo ciascuna e una codina in cresta: polvere che ribolle, non sassi."""
    c = Costruttore()
    rnd = random.Random(12)
    toni = [materiale("pepe_nube", "pepe", rough=1.0), materiale("pepe_nube_media", mescola("pepe", "pepe_chiaro", 0.30), rough=1.0, emis=0.04),
            materiale("pepe_nube_chiara", mescola("pepe", "pepe_chiaro", 0.70), rough=1.0, emis=0.08)]
    p = materiale("pepe_puntino", mescola("pepe_chiaro", "crema", 0.45), rough=0.9, emis=0.15)
    n = 4
    for i in range(n):                                # quattro volute, alte e basse
        x = LARG_PEPE * (i + 0.5) / n
        R = 0.52 + 0.08 * (i % 2)
        z = 0.60 + 0.20 * (i % 2)
        c.metti(ico(2), toni[0], T((x, -0.05, z)) @ Sc(R, R * 0.8, R))
        for k in range(7):                            # corona di sbuffi tondi sul profilo, più chiari in alto
            a = rad(192 - 34 * k)
            r = R * (0.40 + 0.08 * math.sin(1.9 * k + i))
            c.metti(ico(2), toni[1], T((x + math.cos(a) * R * 0.88, 0.05 - 0.10 * (k % 2), z + math.sin(a) * R * 0.88)) @ Rz(37 * k) @ Sc(r))
        # ricciolo di fumo: un nastro a spirale che si stringe verso il centro
        verso = 1 if i % 2 else -1
        pts, rag = [], []
        for k in range(15):
            t = k / 14
            a, d = rad(215 - 560 * t), R * (0.92 - 0.76 * t)
            pts.append((x + verso * math.cos(a) * d, -0.42 - 0.20 * t, z + 0.04 + math.sin(a) * d))
            rag.append(R * (0.03 + 0.13 * math.sin(math.pi * (0.10 + 0.72 * t))))
        c.metti(tubo(pts, rag, 6), toni[2])
        # codina che si stacca dalla cresta
        q = [(x + verso * dx * R, -0.05, z + dz * R) for dx, dz in ((0.10, 1.05), (0.22, 1.45), (0.10, 1.75), (-0.10, 1.80), (-0.16, 1.62))]
        c.metti(tubo(q, [0.13, 0.10, 0.075, 0.05, 0.015], 6), toni[1])
    # corpo pieno sotto gli sbuffi, così la striscia non ha buchi
    c.metti(scatola(LARG_PEPE, 0.80, 0.90), toni[0], T((LARG_PEPE / 2, -0.05, 0.30)))
    for i in range(44):                               # puntini di pepe, dentro e sopra la nuvola
        s = rnd.uniform(0.016, 0.034)
        c.metti(cilindro(5, s, s * 0.6, s), p, T((LARG_PEPE * (i + rnd.random()) / 52, -0.74, rnd.uniform(0.10, 1.75))) @ Rx(90))
    return c


def fazzoletto_solo():
    """Un fazzoletto sciolto (quello che la scimmietta molla)."""
    c = Costruttore()
    fazzoletto(c, Matrix.Identity(4), "magenta", 0.26, 0.4)
    return c.appoggia()


# ---------------------------------------------------------------------------
# ABITANTI DEL BAZAR
# ---------------------------------------------------------------------------
POSE_NONNA = ("affacciata", "saluta", "cala_corda", "abbraccio")


def nonna(posa="affacciata", con_pentola=True):
    """La nonna elefante, 1,8 di altezza: scialle, occhialini, mestolo e pentola di brodo."""
    c = Costruttore()
    pelle = materiale("pelle_nonna", "nonna", rough=0.6)
    veste = materiale("veste_nonna", mescola("turchese", "cielo", 0.35), rough=0.8)
    scialle, frangia = materiale("scialle", "prugna", rough=0.9), materiale("frangia_scialle", mescola("prugna", "orecchio", 0.45), rough=0.9)
    av = {"affacciata": 14, "cala_corda": 9}.get(posa, 0)
    B = Matrix.Identity(4)                             # il busto si sporge in avanti senza alzare l'orlo
    B[1][2] = -math.tan(rad(av))
    c.metti(tornio([(0, 0.56), (0.05, 0.60), (0.40, 0.54), (0.75, 0.45), (1.02, 0.33), (1.10, 0.15)], 14), veste, B)
    c.metti(sfera(10, 7), materiale("grembiule", "crema", rough=0.85), B @ ell(0, -0.27, 0.46, 0.36, 0.33, 0.42))
    c.metti(toro(0.605, 0.035, 14, 5), materiale("orlo_veste", "curcuma", rough=0.7), B @ T((0, 0, 0.05)))
    for x in (-0.2, 0.2):
        c.metti(sfera(8, 5), pelle, ell(x, -0.52, 0.09, 0.15, 0.17, 0.10))
        for a in (-0.07, 0, 0.07):
            c.metti(sfera(6, 4), "unghia", ell(x + a, -0.67 + abs(a) * 0.3, 0.07, 0.034, 0.03, 0.034))
    # braccia: la destra (x < 0 sullo schermo) tiene il mestolo
    mani = {"affacciata": ((-0.62, -0.50, 0.86), (0.60, -0.55, 0.62)), "saluta": ((-0.66, -0.36, 0.62), (0.80, -0.22, 1.44)),
            "cala_corda": ((-0.17, -0.74, 0.78), (0.17, -0.70, 0.98)), "abbraccio": ((-0.88, -0.42, 1.02), (0.88, -0.42, 1.02))}[posa]
    for i, x in enumerate((-1, 1)):
        zampa(c, B @ Vector((x * 0.32, -0.05, 0.90)), mani[i], 0.135, 0.12, (0, -1, 0.1) if posa != "abbraccio" else (0, -1, 0.3), pelle, runghia=0.032)
    # scialle sulle spalle, con la punta davanti e la frangia
    c.metti(tornio([(0.70, 0.52), (0.72, 0.535), (0.90, 0.46), (1.06, 0.34), (1.16, 0.20)], 14), scialle, B)
    for k in range(14):
        a = 2 * math.pi * (k + 0.5) / 14
        c.metti(prisma([(-0.10, 0), (0.10, 0), (0, -0.13)], 0.03), frangia, B @ T((0.515 * math.cos(a), 0.515 * math.sin(a), 0.72)) @ Rz(math.degrees(a) + 90))
    c.metti(ico(1), materiale("spilla", "curcuma", rough=0.3, coat=0.5), B @ T((0, -0.40, 1.0)) @ Sc(0.055))
    # testa
    R = (0.39, 0.36, 0.36)
    inc = {"affacciata": (10, -5), "saluta": (0, 8), "cala_corda": (14, 0), "abbraccio": (-3, -4)}[posa]
    H = B @ T((0, -0.12, 1.36)) @ Rx(inc[0]) @ Ry(inc[1])
    c.metti(sfera(12, 8), pelle, H @ Sc(*R))
    orecchie(c, H, 0.31, 0.03, 1.02, 14 if posa != "abbraccio" else -4, 16 if posa != "abbraccio" else 0, pelle)
    for x in (-1, 1):
        c.metti(sfera(8, 5), materiale("guancia", mescola("orecchio", "naso", 0.25), rough=0.6), H @ T((x * 0.25, -0.25, -0.10)) @ Rz(x * 38) @ Sc(0.075, 0.03, 0.06))
    occhi(c, H, R, 0.165, 0.055, 0.062, {"affacciata": "aperti", "saluta": "felici", "cala_corda": "aperti", "abbraccio": "felici"}[posa],
          (0, -0.6) if posa in ("affacciata", "cala_corda") else (0, 0), sopracc=(0.75, 0.05))
    # occhialini tondi
    oro = materiale("ottone_lucido", "ottone", rough=0.3, metal=0.7)
    for x in (-1, 1):
        p = sul(x * 0.165, 0.045, R, 0.055)
        c.metti(toro(0.098, 0.013, 14, 5), oro, H @ T(p) @ Rz(x * 20) @ Rx(90))
        c.metti(tubo([p + Vector((x * 0.09, 0.03, 0)), (x * 0.36, -0.05, 0.07)], 0.011, 4), oro, H)
    c.metti(tubo([(-0.075, -0.415, 0.06), (0, -0.43, 0.075), (0.075, -0.415, 0.06)], 0.012, 5), oro, H)
    bocca(c, H, R, -0.235, 0.09, 0.0, 0.6)
    # capelli raccolti
    cap = materiale("capelli_nonna", "#F3EDF7", rough=0.9)
    c.metti(sfera(10, 6), cap, H @ ell(0, 0.05, 0.20, 0.31, 0.31, 0.205))
    c.metti(sfera(8, 6), cap, H @ ell(0, 0.05, 0.46, 0.145, 0.145, 0.125))
    c.metti(tubo([(-0.24, 0.0, 0.50), (0.24, 0.0, 0.43)], [0.018, 0.012], 5), oro, H)
    # proboscide corta, morbida
    su = 1.0 if posa in ("saluta", "abbraccio") else 0.0
    pts = [(0, -0.30, -0.03), (0, -0.43, -0.07), (0.01, -0.50, -0.17), (0.04, -0.53, -0.27), (0.10, -0.55, -0.345 + 0.03 * su), (0.17, -0.55, -0.35 + 0.06 * su), (0.225, -0.55, -0.31 + 0.09 * su)]
    pieg = materiale("nonna_scura")
    c.metti(tubo(pts, [0.12, 0.115, 0.10, 0.088, 0.08, 0.078, 0.082], 9), lambda k: pieg if (k // 9) in (1, 3) else (materiale("naso_nonna", "orecchio") if k // 9 == 5 or k == 6 * 9 + 1 else pelle), H)
    # mestolo nella mano destra
    m = Vector(mani[0])
    leg = materiale("legno_chiaro", mescola("legno", "vimini", 0.5))
    Me = visibile(posa != "cala_corda", m) @ T(m + Vector((0, -0.10, 0.02))) @ Ry({"affacciata": -28, "saluta": -40, "abbraccio": -30}.get(posa, 0))
    c.metti(tubo([(0, 0, -0.18), (0, 0, 0.42)], 0.024, 6), leg, Me)
    c.metti(tornio([(0, 0), (0.02, 0.07), (0.08, 0.10), (0.08, 0.08), (0.03, 0)], 9), leg, Me @ T((0, -0.06, 0.42)) @ Rx(28))
    # corda calata giù: passa fra le mani e pende davanti
    a, b = Vector(mani[0]), Vector(mani[1])
    cor = [b + Vector((0.12, 0.14, 0.10)), b + Vector((0, -0.10, 0)), a + Vector((0.04, -0.14, -0.02)), a + Vector((0.10, -0.24, -0.35)), a + Vector((0.13, -0.26, -0.95)), a + Vector((0.13, -0.26, -1.65))]
    V = visibile(posa == "cala_corda", (0, 0, 0.6))
    c.metti(tubo(cor, 0.032, 6), materiale("corda", "#D8B98A", rough=0.95), V)
    c.metti(ico(1), "vimini", V @ T(cor[-1]) @ Sc(0.075, 0.075, 0.10))
    # la pentola accanto a lei, che fuma
    if con_pentola:
        c.unisci(pentola(), T((-0.98, -0.12, 0)) @ Sc(0.85))
    return c


def pentola():
    """Pentola di rame con il brodo fumante."""
    c = Costruttore()
    rame = materiale("rame", "#C8663A", rough=0.35, metal=0.55)
    c.metti(tornio([(0, 0.24), (0.05, 0.31), (0.22, 0.34), (0.40, 0.32), (0.42, 0.36), (0.46, 0.36), (0.46, 0.29), (0.38, 0.28), (0.38, 0)], 12), rame)
    c.metti(cilindro(12, 0.285, None, 0.03), materiale("brodo", "zafferano", rough=0.25, coat=0.5), T((0, 0, 0.405)))
    for i in range(5):
        a = 1.26 * i
        c.metti(ico(1), "paprica" if i % 2 else materiale("verdurina", "#7CC96B"), T((0.15 * math.cos(a), 0.15 * math.sin(a), 0.42)) @ Sc(0.045, 0.045, 0.025))
    for s in (-1, 1):
        c.metti(tubo([(s * 0.33, -0.07, 0.33), (s * 0.42, -0.05, 0.36), (s * 0.42, 0.05, 0.36), (s * 0.33, 0.07, 0.33)], 0.025, 5), "ottone")
    for x, z, r in ((-0.08, 0.60, 0.07), (0.07, 0.74, 0.09), (-0.05, 0.92, 0.075), (0.06, 1.07, 0.05)):
        c.metti(ico(1), materiale("vapore", "bianco", rough=1.0, emis=0.25), T((x, 0, z)) @ Sc(r))
    return c


POSE_SCIMMIA = ("appesa", "corre", "sorpresa")


def scimmietta(posa="appesa"):
    """Scimmietta ladra, 0,6: gilet turchese e coda lunga."""
    c = Costruttore()
    pelo, viso = materiale("pelo", "nocciola", rough=0.85), materiale("viso_scimmia", "#E8B98C", rough=0.7)
    gilet = materiale("turchese")
    D = dict(
        appesa=dict(M=T((0, 0, 0.02)), mani=((-0.10, 0, 0.88), (0.24, -0.16, 0.34)), piedi=((-0.15, -0.10, 0.10), (0.13, -0.14, 0.14)),
                    coda=[(0, 0.10, 0.24), (0.16, 0.14, 0.14), (0.32, 0.12, 0.20), (0.36, 0.10, 0.34), (0.28, 0.10, 0.40)], occhi="aperti", guarda=(0.4, -0.2), testa=(0, 10)),
        corre=dict(M=Ry(10), mani=((-0.27, -0.10, 0.27), (0.30, -0.10, 0.56)), piedi=((-0.24, 0.02, 0.10), (0.22, -0.12, 0.045)),
                   coda=[(0, 0.10, 0.22), (-0.18, 0.14, 0.24), (-0.34, 0.12, 0.34), (-0.38, 0.10, 0.48), (-0.29, 0.10, 0.52)], occhi="aperti", guarda=(-0.5, 0.1), testa=(0, -6)),
        sorpresa=dict(M=T((0, 0, 0.02)), mani=((-0.32, -0.10, 0.60), (0.32, -0.10, 0.60)), piedi=((-0.15, -0.10, 0.045), (0.15, -0.10, 0.045)),
                      coda=[(0, 0.10, 0.22), (0.18, 0.14, 0.24), (0.28, 0.12, 0.38), (0.24, 0.10, 0.52), (0.30, 0.10, 0.64)], occhi="stupiti", guarda=(0, 0), testa=(-4, 0)))[posa]
    B = D["M"]
    c.metti(tornio([(0.09, 0.09), (0.12, 0.135), (0.22, 0.14), (0.32, 0.105), (0.36, 0.05)], 10), pelo, B)
    c.metti(tornio([(0.155, 0.152), (0.24, 0.152), (0.33, 0.118), (0.36, 0.06)], 10), lambda k: viso if k // 10 < 2 and k % 10 == 7 else gilet, B)
    c.metti(toro(0.15, 0.014, 10, 5), "curcuma", B @ T((0, 0, 0.158)))
    for i, x in enumerate((-1, 1)):
        a, b = B @ Vector((x * 0.10, -0.02, 0.31)), Vector(D["mani"][i])
        g = (a + b) / 2 + Vector((x * 0.05, 0, -0.03 if b.z < 0.7 else 0.0))
        c.metti(tubo([a, g, b], [0.036, 0.032, 0.03], 6), pelo)
        c.metti(sfera(7, 5), viso, T(b) @ Sc(0.043))
        a, b = B @ Vector((x * 0.07, -0.02, 0.13)), Vector(D["piedi"][i])
        g = (a + b) / 2 + Vector((x * 0.04, -0.04, 0.02))
        c.metti(tubo([a, g, b], [0.045, 0.038, 0.034], 6), pelo)
        c.metti(sfera(7, 5), viso, T(b + Vector((0, -0.025, -0.01))) @ Sc(0.045, 0.065, 0.033))
    c.metti(tubo(D["coda"], [0.026, 0.024, 0.022, 0.02, 0.016], 6), pelo, B)
    H = B @ T((0, -0.03, 0.46)) @ Rx(D["testa"][0]) @ Ry(D["testa"][1])
    R = (0.155, 0.14, 0.14)
    c.metti(sfera(10, 7), pelo, H @ Sc(*R))
    for x in (-1, 1):
        c.metti(sfera(8, 5), pelo, H @ ell(x * 0.165, 0.0, 0.01, 0.055, 0.03, 0.06))
        c.metti(sfera(7, 5), viso, H @ ell(x * 0.17, -0.02, 0.008, 0.035, 0.02, 0.04))
        c.metti(sfera(8, 6), viso, H @ ell(x * 0.052, -0.095, 0.035, 0.066, 0.058, 0.066))
    c.metti(sfera(9, 6), viso, H @ ell(0, -0.10, -0.052, 0.088, 0.075, 0.062))
    c.metti(ico(1), materiale("tratto", "scuro", rough=0.6), H @ ell(0, -0.178, -0.030, 0.017, 0.012, 0.012))
    occhi(c, H, (0.155, 0.158, 0.14), 0.053, 0.038, 0.033, D["occhi"], D["guarda"], sopracc=(0.3 if posa != "sorpresa" else 0.9, 0))
    bocca(c, H, (0.1, 0.18, 0.12), -0.07, 0.034, 1.0 if posa == "sorpresa" else 0, 0.8)
    for x in (-0.03, 0.0, 0.03):
        c.metti(tubo([(x, 0, 0.12), (x * 1.6, -0.02, 0.17), (x * 2.2, -0.035, 0.20)], [0.02, 0.014, 0.004], 5), pelo, H)
    # il fazzoletto rubato sventola dietro
    fazzoletto(c, visibile(posa == "corre", (0, 0, 0.3)) @ T(Vector((0.33, -0.12, 0.60))) @ Ry(-55), "magenta", 0.20, 0.5)
    return c


def testa_tonda(c, H, R, carn, tipo, sguardo=(0, 0), aperta=0.0, sopracc=(0.3, 0)):
    """Testa tonda e gentile degli abitanti del bazar."""
    c.metti(sfera(12, 8), carn, H @ Sc(*R))
    for x in (-1, 1):
        c.metti(sfera(7, 5), carn, H @ ell(x * R[0] * 0.98, 0.02, -0.01, 0.045, 0.035, 0.06))
        c.metti(sfera(8, 5), materiale("guancia_calda", mescola("naso", "orecchio", 0.45), rough=0.7),
                H @ T(sul(x * R[0] * 0.60, -R[2] * 0.22, R, -0.012)) @ Rz(x * 38) @ Sc(0.052, 0.022, 0.04))
    c.metti(sfera(8, 6), carn, H @ ell(0, -R[1] - 0.005, -0.025, 0.042, 0.045, 0.04))
    occhi(c, H, R, R[0] * 0.38, R[2] * 0.14, 0.046, tipo, sguardo, sopracc=sopracc)
    bocca(c, H, R, -R[2] * 0.42, 0.058, aperta, 0.6)


POSE_MERCANTE = ("dorme", "respira", "sveglio", "tira")


def turbante(R=0.44):
    """Turbante zafferano largo quanto le spalle, avvolto a fasce; origine alla base."""
    c = Costruttore()
    t1, t2 = materiale("turbante", "zafferano", rough=0.85), materiale("turbante_piega", mescola("zafferano", "paprica", 0.28), rough=0.85)
    for i, (z, r, s, inc) in enumerate(((0.10, 0.66, 0.31, 7), (0.23, 0.60, 0.28, -9), (0.34, 0.40, 0.27, 6))):
        c.metti(toro(R * r, R * s, 14, 7), lambda k, i=i: t2 if (k // 7 + i) % 3 == 0 else t1, T((0, 0, z)) @ Ry(inc))
    c.metti(sfera(10, 6), t1, ell(0, 0, 0.32, R * 0.48, R * 0.48, 0.16))
    c.metti(ico(1), materiale("gemma", "turchese", rough=0.15, coat=0.8, emis=0.25), T((0, -R * 0.97, 0.17)) @ Sc(0.065, 0.04, 0.08))
    c.metti(tubo([(0, -R * 0.86, 0.22), (0.02, -R * 0.88, 0.40), (0.07, -R * 0.80, 0.55)], [0.02, 0.055, 0.008], 5, 0.4), "crema")
    return c


def cuscino(col="magenta"):
    """Cuscino imbottito da 0,75 con le nappe: tirato, diventa un appoggio."""
    c = Costruttore()
    n = 6

    def fn(s):
        def g(u, v):
            a, b = 2 * u - 1, 2 * v - 1
            h = 0.115 * ((1 - a ** 4) * (1 - b ** 4)) ** 0.6
            k = 1 - 0.06 * (abs(a) < 0.7) * (abs(b) > 0.99) - 0.06 * (abs(b) < 0.7) * (abs(a) > 0.99)
            return Vector((a * 0.36 * k, b * 0.26 * k, 0.12 + s * h))
        return g
    m1, m2 = materiale(col, rough=0.8), materiale(col + "_scuro", mescola(col, "scuro", 0.3), rough=0.85)
    c.metti(griglia(fn(1), n, n), lambda k: "curcuma" if k // n in (2, 3) else m1)
    c.metti(griglia(lambda u, v: fn(-1)(1 - u, v), n, n), m2)
    per = [fn(0)(i / 8, 0) for i in range(8)] + [fn(0)(1, i / 8) for i in range(8)] + [fn(0)(1 - i / 8, 1) for i in range(8)] + [fn(0)(0, 1 - i / 8) for i in range(9)]
    c.metti(tubo(per, 0.022, 5), bordo())
    for x in (-1, 1):
        for y in (-1, 1):
            c.metti(cilindro(6, 0.045, 0.012, 0.11), "curcuma", T((x * 0.385, y * 0.275, 0.10)) @ Ry(x * -35))
    return c.appoggia()


def mercante(posa="dorme"):
    """Mercante tondo sul tappeto: dorme (con il respiro), si sveglia, tira il cuscino."""
    c = Costruttore()
    P = dict(dorme=dict(r=1.0, tz=0.0, inc=(3, 9), occhi="chiusi", ap=0.0, mani=((-0.16, -0.60, 0.40), (0.16, -0.62, 0.34)), tur=(0, 0, 0, 0)),
             respira=dict(r=1.07, tz=0.035, inc=(-2, 7), occhi="chiusi", ap=0.7, mani=((-0.17, -0.66, 0.44), (0.17, -0.68, 0.38)), tur=(0, 0, 0.02, 2)),
             sveglio=dict(r=1.0, tz=0.04, inc=(-4, 0), occhi="stupiti", ap=1.0, mani=((-0.70, -0.22, 0.74), (0.70, -0.22, 0.74)), tur=(0.10, 0, 0.34, 20)),
             tira=dict(r=1.0, tz=0.03, inc=(0, -8), occhi="aperti", ap=0.0, mani=((-0.62, -0.34, 0.42), (0.72, -0.14, 1.12)), tur=(-0.03, 0, 0.03, -10)))[posa]
    # tappeto
    tap = [materiale("paprica"), materiale("crema"), materiale("blu"), materiale("curcuma")]
    c.metti(griglia(lambda u, v: Vector(((u - 0.5) * 2.0, (v - 0.55) * 1.15, 0.035)), 10, 5),
            lambda k: tap[(0, 0, 1, 2, 3)[(min(k // 5, 9 - k // 5)) % 5] if k % 5 in (1, 2, 3) else 0])
    c.metti(scatola(2.0, 1.15, 0.034), "terracotta_chiara", T((0, -0.0575, 0.017)))
    for s in (-1, 1):
        for i in range(8):
            c.metti(scatola(0.09, 0.03, 0.015), "crema", T((s * 1.04, -0.56 + 0.143 * i, 0.012)))
    r = P["r"]
    veste, cam = materiale("veste_mercante", "#3E8E6B", rough=0.8), materiale("camicia", "crema", rough=0.85)
    c.metti(tornio([(0.035, 0.50), (0.12, 0.58), (0.34, 0.575), (0.58, 0.45), (0.78, 0.29), (0.84, 0.12)], 14), veste, Sc(r, r, 1 + (r - 1) * 0.5))
    c.metti(sfera(10, 7), cam, ell(0, -0.27 * r, 0.40, 0.31 * r, 0.35 * r, 0.33))
    c.metti(toro(0.572 * r, 0.05, 14, 6), "magenta", T((0, 0, 0.26)))
    carn = materiale("carnagione_mercante", "#D9A074", rough=0.7)
    for i, x in enumerate((-1, 1)):
        a, b = Vector((x * 0.33, -0.05, 0.68)), Vector(P["mani"][i])
        g = (a + b) / 2 + Vector((x * 0.16, -0.05, -0.04))
        c.metti(tubo([a, g, b], [0.12, 0.13, 0.115], 8), veste)
        c.metti(sfera(8, 6), carn, T(b + (b - g).normalized() * 0.05) @ Sc(0.085))
        # babbucce a punta
        c.metti(sfera(8, 6), "magenta", ell(x * 0.24, -0.60, 0.13, 0.10, 0.17, 0.09))
        c.metti(tubo([(x * 0.24, -0.72, 0.13), (x * 0.24, -0.80, 0.17), (x * 0.24, -0.79, 0.24)], [0.05, 0.03, 0.008], 6), "magenta")
    R = (0.27, 0.25, 0.25)
    H = T((0, -0.08, 1.0 + P["tz"])) @ Rx(P["inc"][0]) @ Ry(P["inc"][1])
    testa_tonda(c, H, R, carn, P["occhi"], (0.3, -0.2) if posa == "tira" else (0, 0), P["ap"], (0.3 if posa != "sveglio" else 1.0, -0.15 if posa == "tira" else 0.05))
    bar = materiale("barba", "#5B3A2E", rough=0.9)    # barbetta corta e tonda sotto il mento
    c.metti(sfera(9, 6), bar, H @ ell(0, -0.10, -0.225, 0.135, 0.12, 0.085))
    tx, ty, tz, tr = P["tur"]
    c.unisci(turbante(), H @ T((tx, 0.02 + ty, 0.115 + tz)) @ Rx(-8) @ Ry(tr))
    b = Vector(P["mani"][1])
    c.unisci(cuscino("turchese"), visibile(posa == "tira", (0, 0, 0.5)) @ T(b + Vector((0.02, -0.02, 0.06))) @ Ry(-24) @ Rx(65) @ Sc(0.8))
    return c


POSE_TESSITRICE = ("tesse", "saluta")
FILI = ("magenta", "turchese", "curcuma", "paprica", "blu")


def rocchetto(col):
    c = Costruttore()
    c.metti(cilindro(9, 0.095, None, 0.03), "legno", T((0, 0, 0.015)))
    c.metti(tornio([(0.03, 0.055), (0.05, 0.082), (0.17, 0.082), (0.19, 0.055)], 9), materiale(col))
    c.metti(cilindro(9, 0.095, None, 0.03), "legno", T((0, 0, 0.205)))
    return c


def tessitrice(posa="tesse"):
    """Tessitrice al balcone: ringhiera con i rocchetti colorati e una striscia di stoffa che scende."""
    c = Costruttore()
    veste, velo = materiale("veste_tessitrice", mescola("magenta", "prugna", 0.35), rough=0.85), materiale("velo", "curcuma", rough=0.85)
    carn = materiale("carnagione_tessitrice", "#A86E48", rough=0.7)
    c.metti(tornio([(0.12, 0.46), (0.35, 0.44), (0.70, 0.34), (0.95, 0.22), (1.02, 0.10)], 12), veste, T((0, 0.10, 0)))
    H = T((0, 0.02, 1.20)) @ Rx(6 if posa == "tesse" else -2) @ Ry(-7 if posa == "saluta" else 4)
    R = (0.245, 0.225, 0.235)
    c.metti(sfera(12, 8), velo, H @ ell(0, 0.055, 0.035, 0.29, 0.25, 0.285))
    c.metti(sfera(8, 6), velo, H @ ell(0.0, 0.17, -0.20, 0.20, 0.16, 0.22))
    testa_tonda(c, H, R, carn, "aperti" if posa == "tesse" else "felici", (0, -0.7), 0.0, (0.35, 0.04))
    c.metti(tubo([sul(-0.20, 0.11, R, 0.03), sul(0, 0.17, R, 0.035), sul(0.20, 0.11, R, 0.03)], 0.028, 6), "crema", H)
    mani = ((-0.20, -0.42, 0.86), (0.18, -0.46, 0.90)) if posa == "tesse" else ((-0.26, -0.38, 0.80), (0.52, -0.14, 1.36))
    for i, x in enumerate((-1, 1)):
        a, b = Vector((x * 0.24, 0.06, 0.86)), Vector(mani[i])
        g = (a + b) / 2 + Vector((x * 0.12, 0, -0.08))
        c.metti(tubo([a, g, b], [0.085, 0.095, 0.075], 7), veste)
        c.metti(sfera(8, 6), carn, T(b + (b - g).normalized() * 0.03) @ Sc(0.062))
    # balcone suo: pavimento, colonnine e corrimano
    leg, sc_ = materiale("legno"), materiale("legno_scuro")
    c.metti(scatola(1.9, 0.95, 0.12), leg, T((0, -0.10, 0.06)))
    for i in range(9):
        x = -0.88 + 0.22 * i
        c.metti(tornio([(0, 0.035), (0.12, 0.05), (0.25, 0.03), (0.38, 0.05), (0.52, 0.03)], 6), leg if i % 4 == 0 else sc_, T((x, -0.52, 0.12)))
    c.metti(scatola(1.94, 0.15, 0.07), leg, T((0, -0.52, 0.675)))
    for i, (x, col) in enumerate(((-0.80, "turchese"), (-0.56, "curcuma"), (0.56, "paprica"), (0.80, "blu"))):
        c.unisci(rocchetto(col), T((x, -0.52, 0.71)))
    # stoffa a strisce appena tessuta, che pende dal corrimano
    c.metti(griglia(lambda u, v: Vector(((u - 0.5) * 0.52, -0.615 - 0.02 * math.sin(7 * v + 3 * u), 0.73 - 0.62 * v)), 4, 7), lambda k: materiale(FILI[(k % 7) % 5]))
    c.metti(scatola(0.56, 0.17, 0.03), "crema", T((0, -0.525, 0.725)))
    c.metti(tubo([mani[0], (0, -0.52, 0.80), mani[1] if posa == "tesse" else (0.10, -0.54, 0.76)], 0.010, 4), "magenta")
    return c


COMPAGNI = ("topolino", "upupa", "tartaruga")
POSE_COMPAGNI = ("seduto", "in_volo")


def compagno(chi="topolino", posa="seduto"):
    """Compagni di viaggio da 0,3: siedono sulla schiena di Zenzero, in volo aprono le zampe."""
    c = Costruttore()
    v = posa == "in_volo"
    tr = materiale("tratto", "scuro", rough=0.6)
    if chi == "topolino":
        pelo, chi_ = materiale("pelo_topo", "#D9C6BE", rough=0.85), materiale("orecchio")
        c.metti(sfera(9, 6), pelo, ell(0, 0, 0.085, 0.085, 0.08, 0.085))
        c.metti(sfera(8, 5), "crema", ell(0, -0.045, 0.075, 0.055, 0.045, 0.06))
        H = T((0, -0.02, 0.195))
        c.metti(sfera(9, 6), pelo, H @ Sc(0.085, 0.082, 0.078))
        for x in (-1, 1):
            c.metti(sfera(8, 5), pelo, H @ ell(x * 0.082, 0.015, 0.065, 0.058, 0.018, 0.058))
            c.metti(sfera(8, 5), chi_, H @ ell(x * 0.082, 0.002, 0.065, 0.04, 0.014, 0.04))
            m = Vector((x * 0.17, -0.03, 0.19)) if v else Vector((x * 0.045, -0.10, 0.10))
            c.metti(tubo([(x * 0.06, -0.01, 0.12), m], [0.022, 0.017], 5), pelo)
            c.metti(ico(1), chi_, T(m) @ Sc(0.02))
            p = Vector((x * 0.15, -0.04, 0.0)) if v else Vector((x * 0.055, -0.09, 0.022))
            c.metti(tubo([(x * 0.045, -0.01, 0.05), p], [0.026, 0.02], 5), pelo)
            c.metti(sfera(6, 4), chi_, T(p) @ Sc(0.026, 0.036, 0.02))
        c.metti(sfera(7, 5), "crema", H @ ell(0, -0.07, -0.018, 0.036, 0.04, 0.028))
        c.metti(ico(1), "naso", H @ T((0, -0.112, -0.008)) @ Sc(0.014))
        occhi(c, H, (0.085, 0.082, 0.078), 0.036, 0.016, 0.02, "stupiti" if v else "aperti")
        cd = [(0, 0.07, 0.04), (0.10, 0.09, 0.03), (0.16, 0.07, 0.08), (0.19, 0.06, 0.15)] if not v else [(0, 0.07, 0.04), (0.02, 0.09, -0.04), (-0.03, 0.08, -0.12), (0.03, 0.08, -0.18)]
        c.metti(tubo(cd, [0.014, 0.012, 0.01, 0.006], 5), chi_)
    elif chi == "upupa":
        pm, cre = materiale("piuma", "#EDA36B", rough=0.8), materiale("cresta", "#F5822A", rough=0.75)
        nero, bia = materiale("penna_scura", "#3A2A4A"), materiale("crema")
        c.metti(sfera(9, 6), pm, T((0, 0, 0.105)) @ Rx(-12) @ Sc(0.075, 0.075, 0.095))
        c.metti(sfera(8, 5), bia, ell(0, -0.04, 0.085, 0.05, 0.05, 0.06))
        H = T((0, -0.025, 0.215))
        c.metti(sfera(9, 6), pm, H @ Sc(0.062, 0.062, 0.06))
        c.metti(cilindro(6, 0.016, 0.003, 0.13), nero, H @ T((0, -0.115, -0.012)) @ Rx(100))
        occhi(c, H, (0.062, 0.062, 0.06), 0.032, 0.012, 0.017, "stupiti" if v else "aperti")
        ap = 34 if v else 20                           # cresta a ventaglio
        for i in range(5):
            M = H @ T((0, 0.0, 0.035)) @ Ry((i - 2) * ap)
            c.metti(prisma([(-0.012, 0), (0.012, 0), (0.026, 0.075), (-0.026, 0.075)], 0.012), cre, M)
            c.metti(prisma([(-0.026, 0.075), (0.026, 0.075), (0, 0.115)], 0.013), nero, M)
        for x in (-1, 1):
            ang = (12 if v else 74)
            M = Sc(x, 1, 1) @ T((0.06, 0.01, 0.135)) @ Ry(ang) @ Rz(0 if v else 20)
            l = 1.0 if v else 0.62
            for i in range(4):
                fo = prisma([(0.055 * i * l, 0.035), (0.055 * (i + 1) * l + 0.002, 0.03 - 0.004 * i), (0.055 * (i + 1) * l + 0.002, -0.075 + 0.012 * i), (0.055 * i * l, -0.065)], 0.014)
                if x < 0:
                    fo = (fo[0], [list(reversed(q)) for q in fo[1]])
                c.metti(fo, (pm, nero, bia, nero)[i], M)
            p = Vector((x * 0.07, -0.05, -0.015)) if v else Vector((x * 0.035, -0.045, 0.012))
            c.metti(tubo([(x * 0.03, -0.01, 0.04), p], 0.009, 5), nero)
            c.metti(sfera(6, 4), nero, T(p) @ Sc(0.022, 0.032, 0.01))
        c.metti(prisma([(-0.02, 0), (0.02, 0), (0.045, -0.15), (-0.045, -0.15)], 0.014), nero, T((0, 0.07, 0.06)) @ Rx(50 if not v else 15))
    else:
        gu, gu2 = materiale("guscio", "#4E8A5A", rough=0.7), materiale("guscio_chiaro", "#8CBF6A", rough=0.7)
        pe = materiale("pelle_tartaruga", "#B7CF7A", rough=0.75)
        B = T((0, 0, 0.0)) if not v else T((0, 0, 0.02))
        c.metti(tornio([(0.045, 0.13), (0.065, 0.145), (0.115, 0.125), (0.165, 0.07), (0.18, 0)], 10), lambda k: gu2 if k % 3 == 0 and k >= 10 else gu, B @ T((0, 0.02, 0)))
        c.metti(cilindro(10, 0.125, None, 0.03), "crema", B @ T((0, 0.02, 0.04)))
        H = B @ T((0, -0.15, 0.155 if not v else 0.165))
        c.metti(tubo([(0, -0.09, 0.075), (0, -0.14, 0.12)], [0.04, 0.036], 6), pe, B)
        c.metti(sfera(9, 6), pe, H @ Sc(0.068, 0.066, 0.062))
        occhi(c, H, (0.068, 0.066, 0.062), 0.033, 0.014, 0.019, "stupiti" if v else "socchiusi")
        bocca(c, H, (0.068, 0.066, 0.062), -0.026, 0.02, 0, 0.7)
        for x in (-1, 1):
            for y, dy in ((-0.08, -0.03), (0.10, 0.03)):
                p = Vector((x * 0.21, y + 2 * dy, 0.075 + (0.05 if y < 0 else -0.02))) if v else Vector((x * 0.12, y + dy, 0.022))
                c.metti(tubo([(x * 0.09, y, 0.055), p], [0.034, 0.03], 6), pe, B)
                c.metti(sfera(6, 4), pe, B @ T(p) @ Sc(0.036, 0.036, 0.024))
        c.metti(cilindro(5, 0.018, 0.002, 0.06), pe, B @ T((0, 0.18, 0.045)) @ Rx(-100))
    return c


# ---------------------------------------------------------------------------
# PEZZI DI APPOGGIO: il bordo chiaro #FFD98A dice dove si può atterrare
# (dietro toccano il muro in y = 0, sporgono verso -Y)
# ---------------------------------------------------------------------------
def balcone():
    """Balcone di legno traforato, largo 2,6: il traforo sta sotto il piano, i piedi restano liberi."""
    c = Costruttore()
    L, P, Z = 2.6, 1.05, 0.72
    leg, chi, scu = materiale("legno"), materiale("legno_chiaro", mescola("legno", "vimini", 0.5)), materiale("legno_scuro")
    for i in range(6):
        c.metti(scatola(L / 6 - 0.015, P, 0.09), leg if i % 2 else chi, T((-L / 2 + L / 12 + L / 6 * i, -P / 2, Z - 0.045)))
    c.metti(scatola(L + 0.10, 0.07, 0.12), bordo(), T((0, -P - 0.02, Z - 0.05)))
    # pannello traforato: archetti con dentro il buio
    n = 7
    w = L / n
    for i in range(n):
        x0 = -L / 2 + w * i
        fuori = [(x0, 0.16), (x0 + w / 2, 0.04), (x0 + w, 0.16), (x0 + w, Z - 0.10), (x0, Z - 0.10)]
        rx, cx = w * 0.30, x0 + w / 2
        buco = [(cx - rx, 0.27), (cx, 0.17), (cx + rx, 0.27), (cx + rx, 0.42), (cx + rx * 0.7, 0.49), (cx, 0.56), (cx - rx * 0.7, 0.49), (cx - rx, 0.42)]
        c.metti(lastra_forata(fuori, [buco], 0.06), chi if i % 2 else leg, T((0, -P + 0.03, 0)))
        c.metti(cilindro(4, 0.045, None, 0.05), "ottone", T((cx, -P + 0.03, 0.365)) @ Rx(90))
    c.metti(scatola(L - 0.08, 0.03, 0.45), scu, T((0, -P + 0.22, 0.40)))
    for s in (-1, 1):                                  # mensole di sostegno
        c.metti(tubo([(s * (L / 2 - 0.15), -0.02, 0.0), (s * (L / 2 - 0.15), -P + 0.15, Z - 0.12)], 0.06, 5), scu)
        c.metti(tornio([(0, 0.05), (0.16, 0.06), (0.30, 0.04), (0.42, 0.065), (0.48, 0)], 6), leg, T((s * (L / 2), -0.08, Z)))
    APPOGGIO["balcone"] = Z
    return c


def lastra_forata(fuori, buchi, spess):
    """Lastra nel piano XZ con dei fori (contorni antiorari di punti x, z), centrata in y = 0."""
    anelli = [[Vector((x, z, 0)) for x, z in a] for a in [fuori] + buchi]
    tri = tessellate_polygon(anelli)
    p = [q for a in [fuori] + buchi for q in a]
    n = len(p)
    v = [(x, -spess / 2, z) for x, z in p] + [(x, spess / 2, z) for x, z in p]
    f = []
    for t in tri:
        (ax, az), (bx, bz), (cx, cz) = (p[i] for i in t)
        if (bx - ax) * (cz - az) - (bz - az) * (cx - ax) < 0:
            t = (t[0], t[2], t[1])
        f.append(list(t))
        f.append([t[0] + n, t[2] + n, t[1] + n])
    o = 0
    for k, a in enumerate([fuori] + buchi):
        m = len(a)
        for i in range(m):
            q = [o + i, o + i + n, o + (i + 1) % m + n, o + (i + 1) % m]
            f.append(q if k == 0 else list(reversed(q)))
        o += m
    return v, f


def vaso(c, M, h, r, col, fiori=None):
    c.metti(tornio([(0, r * 0.55), (h * 0.25, r * 0.95), (h * 0.5, r), (h * 0.78, r * 0.5), (h * 0.9, r * 0.5), (h, r * 0.72), (h, r * 0.45), (h * 0.85, 0)], 9), col, M)
    c.metti(toro(r * 0.97, r * 0.09, 9, 4), "crema", M @ T((0, 0, h * 0.42)))
    if fiori:
        for i in range(4):
            a = 1.7 * i
            p = Vector((0.10 * math.cos(a), 0.06 * math.sin(a), h + 0.13 + 0.05 * (i % 2)))
            c.metti(tubo([(0, 0, h * 0.9), p], 0.012, 4), materiale("gambo", "#4E8A5A"), M)
            c.metti(ico(1), fiori, M @ T(p) @ Sc(0.05))


def mensola_vasi():
    """Mensola larga 2,2: i vasi stanno in fondo, davanti c'è posto per atterrare."""
    c = Costruttore()
    Z = 0.42
    c.metti(scatola(2.2, 0.95, 0.10), "legno", T((0, -0.475, Z - 0.05)))
    c.metti(scatola(2.28, 0.07, 0.12), bordo(), T((0, -0.965, Z - 0.05)))
    for x in (-0.8, 0.0, 0.8):
        c.metti(prisma([(-0.05, 0.0), (0.05, 0.0), (0.07, Z - 0.1), (-0.07, Z - 0.1)], 0.09), "legno_scuro", T((x, -0.10, 0)))
        c.metti(tubo([(x, -0.08, 0.05), (x, -0.75, Z - 0.13)], 0.045, 5), "legno_scuro")
    vaso(c, T((-0.86, -0.26, Z)), 0.50, 0.17, materiale("ceramica_blu", "blu", rough=0.35, coat=0.4))
    vaso(c, T((-0.48, -0.22, Z)), 0.32, 0.14, materiale("ceramica_turchese", "turchese", rough=0.35, coat=0.4), "magenta")
    vaso(c, T((0.55, -0.22, Z)), 0.36, 0.15, materiale("ceramica_magenta", "magenta", rough=0.35, coat=0.4))
    vaso(c, T((0.90, -0.26, Z)), 0.46, 0.15, materiale("ceramica_crema", "crema", rough=0.35, coat=0.4), "paprica")
    APPOGGIO["mensola-vasi"] = Z
    return c


def cassa():
    """Cassa di legno da un metro."""
    c = Costruttore()
    leg, chi = materiale("legno"), materiale("legno_chiaro", mescola("legno", "vimini", 0.5))
    c.metti(scatola(0.92, 0.80, 0.84), "legno_scuro", T((0, -0.45, 0.45)))
    for i in range(4):
        c.metti(scatola(0.90, 0.05, 0.19), chi if i % 2 else leg, T((0, -0.86, 0.13 + 0.215 * i)))
    for s in (-1, 1):
        c.metti(scatola(0.12, 0.08, 0.90), chi, T((s * 0.44, -0.875, 0.45)))
        c.metti(scatola(0.05, 0.84, 0.90), leg, T((s * 0.475, -0.45, 0.45)))
        c.metti(scatola(0.12, 0.07, 1.02), chi, T((0, -0.89 - 0.01 * s, 0.43)) @ Ry(s * 43) @ Sc(0.85, 1, 1))
    c.metti(cilindro(6, 0.07, None, 0.06), "ottone", T((0, -0.94, 0.43)) @ Rx(90))
    c.metti(scatola(1.04, 0.94, 0.08), leg, T((0, -0.45, 0.93)))
    c.metti(scatola(1.06, 0.06, 0.11), bordo(), T((0, -0.93, 0.93)))
    APPOGGIO["cassa"] = 0.97
    return c


def tappeto_teso():
    """Tappeto largo 2,6 teso fra due corde: si imbarca appena al centro."""
    c = Costruttore()
    L, Z = 2.6, 0.62

    def fn(u, v):
        x = (u - 0.5) * L
        return Vector((x, -0.12 - 0.85 * v, Z - 0.20 * math.sin(math.pi * u)))
    cols = ["paprica", "crema", "magenta", "curcuma", "blu", "curcuma", "magenta", "crema", "paprica"]
    c.metti(griglia(fn, 18, 4), lambda k: cols[k // 4 // 2] if k % 4 in (1, 2) or (k // 4) % 2 else "paprica")
    c.metti(griglia(lambda u, v: fn(1 - u, v) - Vector((0, 0, 0.05)), 18, 1), "terracotta")
    # fianco frontale con le losanghe e il bordo chiaro
    c.metti(tubo([fn(i / 18, 1) + Vector((0, -0.01, -0.012)) for i in range(19)], 0.050, 5), bordo())
    for i in range(17):                                # frangia
        p = fn((i + 1) / 18, 1)
        c.metti(prisma([(-0.055, 0), (0.055, 0), (0, -0.17)], 0.02), cols[(i + 1) // 2], T(p + Vector((0, 0.0, -0.05))))
    corda = materiale("corda", "#D8B98A", rough=0.95)
    for s in (-1, 1):
        for y in (-0.12, -0.97):
            c.metti(tubo([(s * L / 2, y, Z), (s * (L / 2 + 0.42), y * 0.6 - 0.05, Z + 0.62)], 0.024, 5), corda)
        c.metti(tubo([(s * L / 2, -0.08, Z), (s * L / 2, -1.02, Z)], 0.05, 6), "legno")
        c.metti(toro(0.07, 0.02, 8, 5), "ottone", T((s * (L / 2 + 0.44), -0.35, Z + 0.66)) @ Rx(90))
    APPOGGIO["tappeto-teso"] = Z - 0.17 - c.zmin()        # al centro, dove si imbarca
    return c.appoggia()


def tettoia_canne():
    """Tettoia di canne larga 2,4, appena inclinata."""
    c = Costruttore()
    L, P, ZA, ZB = 2.4, 1.1, 0.78, 0.60
    can, can2 = materiale("canna", "#D9B36A", rough=0.9), materiale("canna_scura", "#B98F4C", rough=0.9)
    for i in range(20):
        x = -L / 2 + L * (i + 0.5) / 20
        spo = 0.05 * ((i * 7) % 3)
        c.metti(tubo([(x, 0, ZA), (x, -P - spo, ZB - spo * 0.16)], 0.062, 6), can if i % 3 else can2)
    for y, z in ((-0.25, ZA), (-0.80, ZB + 0.08)):
        c.metti(tubo([(-L / 2, y, z + 0.045), (L / 2, y, z + 0.045)], 0.03, 5), "legno_scuro")
    c.metti(tubo([(-L / 2 - 0.03, -P + 0.03, ZB + 0.075), (L / 2 + 0.03, -P + 0.03, ZB + 0.075)], 0.055, 6), bordo())
    for s in (-1, 1):
        x = s * (L / 2 - 0.12)
        c.metti(tubo([(x, -0.02, 0), (x, -P + 0.12, ZB - 0.08)], 0.045, 5), "legno_scuro")
        c.metti(scatola(0.10, 0.08, 0.85), "legno_scuro", T((x, -0.02, 0.42)))
    APPOGGIO["tettoia-canne"] = 0.70
    return c


def cupoletta():
    """Cupoletta blu dei tetti, larga 2, con l'anello chiaro su cui si atterra."""
    c = Costruttore()
    a, b = materiale("cupola", "blu", rough=0.45, coat=0.3), materiale("cupola_chiara", mescola("blu", "crema", 0.22), rough=0.45, coat=0.3)
    y = -0.55
    c.metti(tornio([(0, 0.88), (0.28, 0.88), (0.34, 0.95), (0.40, 0.95)], 16), "terracotta_chiara", T((0, y, 0)) @ Sc(1, 0.62, 1))
    for i in range(7):                                 # archetti del tamburo
        an = rad(-90 + 24 * (i - 3))
        c.metti(prisma([(-0.07, 0.04), (0.07, 0.04), (0.07, 0.16), (0, 0.24), (-0.07, 0.16)], 0.03), materiale("finestrella", "curcuma", emis=0.6),
                T((0.885 * math.cos(an), y + 0.885 * 0.62 * math.sin(an), 0)) @ Rz(math.degrees(math.atan2(math.sin(an) / 0.62, math.cos(an))) + 90))
    c.metti(tornio([(0.40, 0.90), (0.58, 0.93), (0.78, 0.86), (0.96, 0.68), (1.06, 0.50)], 16), lambda k: a if k % 2 else b, T((0, y, 0)) @ Sc(1, 0.62, 1))
    c.metti(toro(0.53, 0.052, 16, 6), bordo(), T((0, y, 1.07)) @ Sc(1.12, 0.72, 1))
    c.metti(tornio([(1.05, 0.52), (1.10, 0.40), (1.12, 0)], 16), b, T((0, y, 0)) @ Sc(1.08, 0.68, 1))
    APPOGGIO["cupoletta"] = 1.11
    return c


# ---------------------------------------------------------------------------
# ARREDI: lampade, stoffe, vasche, scale
# ---------------------------------------------------------------------------
VETRI = {"blu": "#5B74F0", "magenta": "#F04A86", "zafferano": "#FFB52E", "turchese": "#2FD0C4"}


def lampada(col="zafferano", accesa=True):
    """Lampada di vetro sfaccettato appesa alla catenella (origine alla base, gancio in alto a 1,15)."""
    c = Costruttore()
    if accesa:
        v1 = materiale("vetro_%s_acceso" % col, VETRI[col], rough=0.15, emis=1.0)
        v2 = materiale("vetro_%s_cuore" % col, mescola(VETRI[col], "crema", 0.40), rough=0.15, emis=1.0)
    else:
        v1 = materiale("vetro_%s_spento" % col, mescola(VETRI[col], "cielo", 0.55), rough=0.15, coat=0.6)
        v2 = materiale("vetro_%s_spento2" % col, mescola(VETRI[col], "cielo", 0.38), rough=0.15, coat=0.6)
    c.metti(tornio([(0.10, 0.07), (0.20, 0.20), (0.34, 0.255), (0.48, 0.20), (0.58, 0.09)], 10), lambda k: v2 if (k + k // 10) % 2 else v1)
    ott = "ottone"
    c.metti(tornio([(0, 0), (0.05, 0.035), (0.08, 0.02), (0.11, 0.085), (0.13, 0.085)], 8), ott)
    c.metti(tornio([(0.565, 0.115), (0.60, 0.115), (0.66, 0.05), (0.70, 0.04), (0.72, 0)], 8), ott)
    c.metti(toro(0.257, 0.016, 10, 4), ott, T((0, 0, 0.34)) @ Rz(18))
    for i in range(5):
        c.metti(toro(0.03, 0.010, 6, 4), ott, T((0, 0, 0.75 + 0.085 * i)) @ Rz(90 * (i % 2)) @ Rx(90) @ Sc(1, 1.5, 1))
    return c


def corda_stoffe():
    """Corda larga 7 con cinque stoffe tinte stese ad asciugare."""
    c = Costruttore()
    L = 7.0

    def filo(x):
        return 2.0 - 0.45 * (1 - (2 * x / L) ** 2)
    c.metti(tubo([(-L / 2 + L * i / 14, 0, filo(-L / 2 + L * i / 14)) for i in range(15)], 0.025, 5), materiale("corda", "#D8B98A", rough=0.95))
    for x, w, h, col in ((-2.55, 0.85, 1.25, "magenta"), (-1.35, 1.0, 0.95, "turchese"), (0.0, 1.15, 1.35, "zafferano"), (1.35, 0.95, 1.05, "blu"), (2.55, 0.85, 1.20, "paprica")):
        m1, m2 = materiale("stoffa_" + col, col, rough=0.9), materiale("stoffa_%s_orlo" % col, mescola(col, "crema", 0.4), rough=0.9)

        def fn(u, v, x=x, w=w, h=h):
            px = x + (u - 0.5) * w * (1 - 0.06 * v)
            return Vector((px, -0.035 - 0.07 * v * math.sin(6.5 * u + 5 * v + x), filo(x + (u - 0.5) * w) - h * v + 0.05 * v * math.sin(5 * u + x)))
        c.metti(griglia(fn, 6, 6), lambda k: m2 if k % 6 == 5 or k % 6 == 0 and k // 6 % 2 else m1)
        for u in (0.08, 0.92):
            c.metti(scatola(0.05, 0.10, 0.12), "legno", T(fn(u, 0) + Vector((0, 0.02, 0.0))))
    for s in (-1, 1):
        c.metti(toro(0.07, 0.022, 8, 5), "ottone", T((s * L / 2, 0, 2.0)) @ Rx(90))
    return c.appoggia()


def vasca_tintori(col="turchese"):
    """Vasca dei tintori vista di lato, con la stoffa a mollo e il bastone."""
    c = Costruttore()
    leg, scu = materiale("legno"), materiale("legno_scuro")
    n = 18
    c.metti(tornio([(0, 0.78), (0.35, 0.86), (0.72, 0.92), (0.72, 0.82), (0.55, 0.80), (0.55, 0)], n), lambda k: (leg if k % 2 else materiale("legno_chiaro", mescola("legno", "vimini", 0.5))) if k < 2 * n else scu, T((0, -0.62, 0)) @ Sc(1, 0.66, 1))
    for z, r in ((0.12, 0.815), (0.56, 0.905)):
        c.metti(toro(r, 0.028, n, 5), "ottone", T((0, -0.62, z)) @ Sc(1, 0.665, 1))
    tin = materiale("tinta_" + col, col, rough=0.15, coat=0.6, emis=0.12)
    c.metti(cilindro(n, 0.815, None, 0.03), tin, T((0, -0.62, 0.66)) @ Rz(10) @ Sc(1, 0.66, 1))
    for i, x in enumerate((-0.60, -0.46, 0.52, 0.66)):  # colature sul bordo
        y = -0.62 - 0.665 * math.sqrt(max(0.0, 0.92 ** 2 - x * x)) - 0.01
        c.metti(tubo([(x, y + 0.03, 0.73), (x, y - 0.012, 0.66), (x * 0.985, y + 0.02, 0.52 - 0.10 * (i % 2))], [0.05, 0.045, 0.028], 5), tin)
    st = materiale("stoffa_" + col, col, rough=0.9)
    c.metti(griglia(lambda u, v: Vector((-0.10 + (u - 0.5) * 0.55, (-0.62 - 0.30) if v < 0.2 else -1.245 - 0.03 * math.sin(8 * u) + 0.05 * (v - 0.2), 0.70 if v < 0.2 else (0.79 if v < 0.3 else 0.79 - 0.62 * (v - 0.3) + 0.03 * math.sin(6 * u)))), 5, 6), st)
    c.metti(tubo([(0.25, -0.75, 0.62), (0.62, -0.45, 1.45)], 0.032, 6), "legno")
    return c


def scala_pioli():
    """Scala a pioli decorativa: più scura, perché non serve per salire."""
    c = Costruttore()
    m = materiale("scala_scura", mescola("legno_scuro", "terracotta_scura", 0.45), rough=0.9)
    for s in (-1, 1):
        c.metti(tubo([(s * 0.29, -0.30, 0), (s * 0.25, -0.05, 3.6)], 0.045, 5), m)
    for i in range(9):
        z = 0.28 + 0.38 * i
        y = -0.30 + 0.25 * z / 3.6
        c.metti(tubo([(-0.31, y, z), (0.31, y, z)], 0.032, 5), m)
    return c


def terrazzo_nonna():
    """Terrazzo della nonna, largo 5,4: tappeto, cuscini, lucine e la pentola fumante sul braciere."""
    c = Costruttore()
    L, P, Z = 5.4, 1.7, 0.85
    c.metti(scatola(L, P, 0.22), "terracotta_chiara", T((0, -P / 2, Z - 0.11)))
    c.metti(scatola(L + 0.12, 0.09, 0.16), bordo(), T((0, -P - 0.02, Z - 0.075)))
    n = 9                                               # fascia di piastrelle sotto il bordo
    for i in range(n):
        x = -L / 2 + L * (i + 0.5) / n
        c.metti(scatola(L / n - 0.05, 0.05, 0.34), "turchese" if i % 2 else "blu", T((x, -P + 0.03, Z - 0.36)))
        c.metti(cilindro(4, 0.115, None, 0.04), "curcuma" if i % 2 else "crema", T((x, -P - 0.01, Z - 0.36)) @ Rx(90))
        c.metti(prisma([(-L / n / 2, 0), (L / n / 2, 0), (0, -0.30)], 0.12), "terracotta_chiara", T((x, -P + 0.06, Z - 0.53)))
    c.metti(scatola(L, 0.10, 0.36), "terracotta", T((0, -P + 0.10, Z - 0.38)))
    tap = ["magenta", "curcuma", "prugna", "crema", "prugna", "curcuma", "magenta"]     # tappeto
    c.metti(griglia(lambda u, v: Vector((-0.1 + (u - 0.5) * 2.7, -P + 0.12 + 1.15 * (1 - v), Z + 0.012)), 14, 3), lambda k: tap[(k // 3) // 2] if k % 3 == 1 else "magenta")
    for x, col, inc in ((-1.02, "turchese", -12), (1.35, "magenta", 10), (1.95, "zafferano", -6)):   # cuscini contro il parapetto
        c.metti(sfera(8, 6), materiale(col), T((x, -0.42, Z + 0.24)) @ Ry(inc) @ Rx(-14) @ Sc(0.30, 0.13, 0.25))
        c.metti(ico(1), "crema", T((x, -0.55, Z + 0.24)) @ Sc(0.04))
    c.metti(scatola(L, 0.12, 0.10), "legno", T((0, -0.12, Z + 0.72)))                # parapetto dietro
    for i in range(13):
        c.metti(tornio([(0, 0.04), (0.2, 0.06), (0.36, 0.03), (0.52, 0.06), (0.68, 0.04)], 6), "legno", T((-L / 2 + 0.15 + (L - 0.3) * i / 12, -0.12, Z)))
    for s in (-1, 1):                                   # pali con le lucine
        c.metti(tubo([(s * (L / 2 - 0.12), -0.25, Z), (s * (L / 2 - 0.12), -0.25, Z + 2.55)], 0.055, 6), "legno")
        c.metti(sfera(6, 5), "ottone", T((s * (L / 2 - 0.12), -0.25, Z + 2.6)) @ Sc(0.09))
    fil = [Vector((-L / 2 + 0.12 + (L - 0.24) * i / 14, -0.25, Z + 2.5 - 0.42 * (1 - (i / 7 - 1) ** 2))) for i in range(15)]
    c.metti(tubo(fil, 0.014, 4), "legno_scuro")
    for i in range(1, 14, 2):
        col = ("zafferano", "magenta", "turchese", "blu")[(i // 2) % 4]
        c.metti(ico(1), materiale("vetro_%s_acceso" % col, VETRI[col], rough=0.15, emis=1.0), T(fil[i] - Vector((0, 0, 0.11))) @ Sc(0.085, 0.085, 0.11))
    for k in range(3):                                  # braciere e pentola
        a = rad(90 + 120 * k)
        c.metti(tubo([(-1.95 + 0.30 * math.cos(a), -0.95 + 0.30 * math.sin(a), Z), (-1.95 + 0.17 * math.cos(a), -0.95 + 0.17 * math.sin(a), Z + 0.24)], 0.03, 5), "legno_scuro")
    for k in range(6):
        c.metti(ico(1), materiale("brace", "#FF7A2E", emis=1.0), T((-1.95 + 0.15 * math.cos(k), -0.95 + 0.15 * math.sin(k), Z + 0.07)) @ Sc(0.075))
    c.unisci(pentola(), T((-1.95, -0.95, Z + 0.22)))
    APPOGGIO["terrazzo-nonna"] = Z - c.zmin()
    return c.appoggia()


# ---------------------------------------------------------------------------
# LE CORTI: moduli larghi 9 e alti 8, che si ripetono in altezza
# ---------------------------------------------------------------------------
CORTI = ("cesti", "tintori", "lampade", "tetti")


def arco(cx, z0, w, h, punta=0.35):
    """Contorno di un arco a sesto acuto: base in z0, larghezza w, altezza h."""
    zi = z0 + h - w * (0.5 + punta * 0.5)               # quota d'imposta
    p = [(cx - w / 2, z0), (cx + w / 2, z0), (cx + w / 2, zi)]
    alto = z0 + h - zi
    for t in (0.25, 0.5, 0.75):
        p.append((cx + w / 2 * math.cos(t * math.pi / 2) ** 0.85, zi + alto * math.sin(t * math.pi / 2) ** (1 + 0.25 * punta) * 0.94))
    p.append((cx, z0 + h))
    for t in (0.75, 0.5, 0.25):
        p.append((cx - w / 2 * math.cos(t * math.pi / 2) ** 0.85, zi + alto * math.sin(t * math.pi / 2) ** (1 + 0.25 * punta) * 0.94))
    p.append((cx - w / 2, zi))
    return p


def parete(c, archi, muro="terracotta", z1=8.0, fondo="nicchia"):
    """Muro largo 9 con le nicchie ad arco: lastra forata, fondo indaco e cornici appena più chiare."""
    c.metti(lastra_forata([(-4.5, 0), (4.5, 0), (4.5, z1), (-4.5, z1)], archi, 0.5), muro, T((0, 0.25, 0)))
    c.metti(griglia(lambda u, v: Vector((-4.5 + 9 * u, 0.5, z1 * v)), 1, 1), fondo)
    for a in archi:                                     # cornice: tubo piatto lungo l'arco
        giro = a[1:] + a[:1]
        c.metti(tubo([(x, -0.02, z) for x, z in giro], 0.075, 4), "terracotta_chiara")
        x0, x1, z0 = min(p[0] for p in a), max(p[0] for p in a), a[0][1]
        c.metti(scatola(x1 - x0 + 0.26, 0.16, 0.10), "terracotta_chiara", T(((x0 + x1) / 2, -0.03, z0 - 0.05)))


def fascia(c, z, h=0.42):
    """Fregio di rombi fra un piano e l'altro, poco contrastato."""
    c.metti(scatola(9, 0.14, h), "terracotta_scura", T((0, -0.02, z)))
    r1, r2 = materiale("fregio_blu", mescola("blu", "terracotta_scura", 0.62)), materiale("fregio_oro", mescola("zafferano", "terracotta_scura", 0.72))
    for i in range(15):
        c.metti(prisma([(-0.24, 0), (0, -h * 0.36), (0.24, 0), (0, h * 0.36)], 0.05), r1 if i % 2 else r2, T((-4.2 + 0.6 * i, -0.10, z)))
    for s in (-1, 1):
        c.metti(scatola(9, 0.22, 0.07), "terracotta_chiara", T((0, -0.03, z + s * h / 2)))


def pilastri(c, z1=8.0):
    """Lesene ai lati: chiudono la corte e nascondono la ripetizione."""
    for s in (-1, 1):
        c.metti(scatola(0.42, 0.34, z1), "terracotta_scura", T((s * 4.29, -0.05, z1 / 2)))
        for z in (0.55, 3.45, 4.55, 7.45):
            c.metti(scatola(0.52, 0.44, 0.14), "terracotta_chiara", T((s * 4.27, -0.06, z)))


def scuro_di(col, t=0.55):
    """Versione spenta di un colore, per ciò che sta nel fondo e non deve distrarre."""
    return materiale("fondo_%s_%d" % (col, round(t * 100)), mescola(col, "cielo", t), rough=0.95)


def corte(tipo="cesti"):
    """Un modulo di corte 9 x 8. Faccia del muro in y = 0, origine in basso al centro."""
    c = Costruttore()
    if tipo == "cesti":
        archi = [arco(x, z, 1.75, 2.55) for z in (0.75, 4.75) for x in (-2.55, 0, 2.55)]
        parete(c, archi)
        for i, a in enumerate(archi):                   # cesti in penombra sui ripiani delle nicchie
            cx, z0 = a[0][0] + 0.875, a[0][1]
            for j, (dx, h, r) in enumerate((((-0.42, 0.62, 0.32), (0.30, 0.42, 0.36)), ((0.0, 0.50, 0.40), (0.55, 0.75, 0.22)), ((0.38, 0.55, 0.34), (-0.40, 0.36, 0.30)))[i % 3]):
                c.metti(tornio([(0, r * 0.75), (h * 0.6, r), (h, r * 0.92), (h, 0)], 8), scuro_di("vimini", 0.58 if j else 0.50), T((cx + dx, 0.26, z0)) @ Sc(1, 0.6, 1))
            if i % 2 == 0:
                c.metti(scatola(1.7, 0.30, 0.07), scuro_di("legno", 0.45), T((cx, 0.34, z0 + 1.35)))
                for dx in (-0.45, 0.05, 0.50):
                    c.metti(tornio([(0, 0.12), (0.18, 0.17), (0.30, 0.10), (0.34, 0)], 7), scuro_di(("turchese", "magenta", "vimini")[(i + int(dx * 10)) % 3], 0.62), T((cx + dx, 0.32, z0 + 1.385)))
    elif tipo == "tintori":
        archi = [arco(-2.2, 0.75, 3.0, 2.6, 0.1), arco(2.2, 0.75, 3.0, 2.6, 0.1), arco(-2.9, 4.75, 1.5, 2.5), arco(0, 4.75, 2.6, 2.6, 0.2), arco(2.9, 4.75, 1.5, 2.5)]
        parete(c, archi)
        for i, a in enumerate(archi):                   # pezze stese in ombra dentro gli archi
            x0, w, z0 = a[0][0], a[1][0] - a[0][0], a[0][1]
            n = 4 if w > 2 else 2
            zf = z0 + 1.72
            c.metti(tubo([(x0, 0.30, zf), (x0 + w, 0.30, zf)], 0.03, 4), scuro_di("legno", 0.45))
            for j in range(n):
                col = ("magenta", "turchese", "zafferano", "blu", "paprica")[(i * 2 + j) % 5]
                ww, xx, hh = w / n * 0.80, x0 + w * (j + 0.5) / n, 1.05 + 0.22 * ((i + j) % 3)
                c.metti(griglia(lambda u, v: Vector((xx + (u - 0.5) * ww, 0.28 + 0.05 * math.sin(7 * u + j), zf - hh * v)), 5, 2), scuro_di(col, 0.60))
    elif tipo == "lampade":
        archi = [arco(x, z, 1.15, 1.75, 0.5) for z in (0.62, 4.62) for x in (-3.0, -1.5, 0, 1.5, 3.0)] + \
                [arco(x, z, 0.62, 0.85, 0.5) for z in (2.75, 6.75) for x in (-2.25, -0.75, 0.75, 2.25)]
        parete(c, archi)
        for i, a in enumerate(archi):                   # lumini lontani dentro le nicchie
            cx, z0, h = a[0][0] + (a[1][0] - a[0][0]) / 2, a[0][1], a[6][1] - a[0][1]
            col = ("zafferano", "magenta", "turchese", "blu")[(i * 3 + i // 5) % 4]
            k = 0.62 if i < 10 else 0.42
            m = materiale("lumino_" + col, mescola(VETRI[col], "cielo", 0.35), rough=0.4, emis=0.7)
            zc = z0 + h * 0.46
            c.metti(tornio([(-0.24, 0), (-0.14, 0.17), (0, 0.24), (0.14, 0.17), (0.24, 0.06), (0.28, 0)], 8), m, T((cx, 0.30, zc)) @ Sc(k))
            c.metti(tubo([(cx, 0.30, zc + 0.2 * k), (cx, 0.30, z0 + h * 0.97)], 0.012, 4), scuro_di("ottone", 0.5))
    else:
        return corte_tetti()
    fascia(c, 0.21)
    fascia(c, 4.0)
    pilastri(c)
    return c


def cupola(c, x, y, z, r, a, b, giro=14, alta=1.0, mezzaluna=True):
    """Cupola a cipolla a spicchi, con il puntale e la mezzaluna."""
    c.metti(tornio([(0, r * 0.90), (r * 0.22, r * 1.02), (r * 0.55, r), (r * 0.95, r * 0.74), (r * 1.25, r * 0.38), (r * 1.48, r * 0.10), (r * 1.60, 0)], giro),
            lambda k: a if k % 2 else b, T((x, y, z)) @ Sc(1, 0.75, alta))
    zp = z + r * 1.55 * alta
    ott = scuro_di("zafferano", 0.18)
    c.metti(tubo([(x, y, zp), (x, y, zp + 0.42 * r)], 0.05 * r, 5), ott)
    if mezzaluna:
        c.metti(prisma(falce(0.19 * r), 0.05 * r), ott, T((x, y, zp + 0.58 * r)) @ Ry(-50))


def falce(r, n=10):
    """Contorno di una mezzaluna di raggio r, con la gobba verso -X."""
    p = [(r * math.cos(rad(60 + 240 * i / n)), r * math.sin(rad(60 + 240 * i / n))) for i in range(n + 1)]
    q = [(0.46 * r + 0.87 * r * math.cos(rad(-92 - 176 * i / n)), 0.87 * r * math.sin(rad(-92 - 176 * i / n))) for i in range(1, n)]
    return p + q


def corte_tetti():
    """Tetti sotto le stelle: torrette, merli e cupole blu; sopra resta il cielo (non c'è muro)."""
    c = Costruttore()
    a, b = materiale("cupola_fondo", mescola("blu", "cielo", 0.35), rough=0.6), materiale("cupola_fondo2", mescola("blu", "cielo", 0.12), rough=0.6)
    luce_f = materiale("finestra_tetti", mescola("zafferano", "terracotta", 0.30), rough=0.6, emis=0.8)

    def torre(x, y, z0, w, h, col="terracotta"):
        c.metti(scatola(w, w * 0.6, h), col, T((x, y, z0 + h / 2)))
        c.metti(scatola(w + 0.16, w * 0.6 + 0.16, 0.13), "terracotta_chiara", T((x, y, z0 + h - 0.02)))
        n = 1 if w < 1.3 else 2 if w < 2.2 else 3
        for i in range(n):
            xx = x + (i - (n - 1) / 2) * w / n
            c.metti(prisma(arco(0, 0, 0.34, 0.72, 0.5), 0.05), luce_f if (i + round(x)) % 2 == 0 else "nicchia", T((xx, y - w * 0.3 - 0.01, z0 + h - 1.15)))
    # piano basso: terrazza merlata e tre cupole
    c.metti(scatola(9, 0.9, 0.95), "terracotta", T((0, 0.75, 0.475)))
    c.metti(scatola(9, 1.0, 0.10), "terracotta_chiara", T((0, 0.75, 0.95)))
    for i in range(12):
        c.metti(prisma([(-0.20, 0), (0.20, 0), (0.20, 0.22), (0, 0.40), (-0.20, 0.22)], 0.16), "terracotta_chiara", T((-4.12 + 0.75 * i, 0.38, 0.98)))
    torre(-2.9, 1.6, 0.9, 2.3, 1.7)
    cupola(c, -2.9, 1.6, 2.6, 1.0, a, b)
    torre(2.55, 1.9, 0.9, 2.9, 1.1, "terracotta_scura")
    cupola(c, 2.55, 1.9, 2.0, 1.3, a, b, 16)
    torre(0.1, 1.3, 0.9, 0.95, 2.7, "terracotta_scura")
    cupola(c, 0.1, 1.3, 3.6, 0.48, b, a, 10, 1.15)
    # piano alto: due minareti sottili ai lati, lasciano libero il cielo in mezzo
    torre(-4.05, 1.0, 0.9, 0.8, 5.0)
    cupola(c, -4.05, 1.0, 5.9, 0.46, a, b, 10, 1.2)
    torre(4.1, 1.0, 0.9, 0.7, 5.6)
    cupola(c, 4.1, 1.0, 6.5, 0.40, b, a, 10, 1.2)
    return c


def luna():
    """Falce di luna di diametro 1,6."""
    c = Costruttore()
    c.metti(prisma(falce(0.8, 14), 0.08), materiale("luna", "#FFF3C4", rough=0.8, emis=0.55), Ry(-28))
    return c.appoggia()


def sfondo_finestre():
    """Primo strato di sfondo: case lontane, larghe 9 e alte 8, con le finestrelle accese."""
    c = Costruttore()
    rnd = random.Random(4)
    m = [materiale("casa_lontana_%d" % i, mescola("cielo", t, k), rough=1.0) for i, (t, k) in enumerate((("prugna", 0.22), ("blu", 0.16), ("terracotta", 0.32)))]
    acc = [materiale("finestra_lontana_%s" % n, mescola(n, "cielo", 0.42), emis=0.55) for n in ("zafferano", "curcuma", "magenta")]
    spe = materiale("finestra_spenta", "#120E48", rough=1.0)
    x, i = -4.5, 0
    while x < 4.5 - 1e-6:
        w = min(rnd.choice((1.2, 1.5, 1.8)), 4.5 - x)
        if 4.5 - x - w < 0.8:
            w = 4.5 - x
        h = rnd.uniform(5.2, 7.4)
        y = 0.2 * (i % 2)
        c.metti(scatola(w, 0.3, h), m[i % 3], T((x + w / 2, y, h / 2)))
        if i % 3 == 0:
            c.metti(tornio([(0, w * 0.42), (w * 0.25, w * 0.42), (w * 0.5, w * 0.22), (w * 0.68, 0)], 9), m[(i + 1) % 3], T((x + w / 2, y, h)) @ Sc(1, 0.3, 1))
        else:
            for k in range(3):
                c.metti(scatola(w / 5, 0.3, 0.22), m[i % 3], T((x + w * (0.18 + 0.32 * k), y, h + 0.10)))
        nx = 2 if w < 1.6 else 3
        for r in range(int(h / 0.95)):
            for k in range(nx):
                on = rnd.random()
                c.metti(prisma(arco(0, 0, 0.20, 0.38, 0.5), 0.03), acc[int(on * 30) % 3] if on < 0.42 else spe,
                        T((x + w * (k + 0.5) / nx, y - 0.165, 0.32 + 0.95 * r)))
        x += w
        i += 1
    return c


def sfondo_cielo():
    """Secondo strato: cielo indaco 9 x 8 con stelle a quattro punte."""
    c = Costruttore()
    fas = [materiale("cielo_%d" % i, mescola("cielo", "#2A1F7A", i / 3), rough=1.0) for i in range(4)]
    c.metti(griglia(lambda u, v: Vector((-4.5 + 9 * u, 0, 8 * v)), 1, 4), lambda k: fas[(0, 1, 1, 0)[k]])
    rnd = random.Random(9)
    st = [materiale("stella_%d" % i, col, emis=e) for i, (col, e) in enumerate((("crema", 1.2), ("#B9C4FF", 0.9), ("curcuma", 1.0)))]
    for i in range(64):
        r = rnd.choice((0.03, 0.035, 0.045, 0.07)) if i % 9 else 0.13
        p = []
        for k in range(8):
            q = r if k % 2 == 0 else r * 0.34
            p.append((q * math.cos(math.pi * k / 4), q * math.sin(math.pi * k / 4)))
        c.metti(prisma(p, 0.02), st[i % 3], T((rnd.uniform(-4.35, 4.35), -0.02, rnd.uniform(0.15, 7.85))))
    return c


# ---------------------------------------------------------------------------
# Scena, luci, camera, render
# ---------------------------------------------------------------------------
def nuova_scena(campioni=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = campioni or CAMPIONI
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 4
    sc.cycles.sample_clamp_indirect = 3.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    return sc


def svuota_scena():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for gruppo in (bpy.data.lights, bpy.data.cameras, bpy.data.meshes):
        for d in list(gruppo):
            gruppo.remove(d)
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


def sole(nome, forza, colore="#FFFFFF", direzione=(0, 0, -1), ang=5):
    ld = bpy.data.lights.new(nome, "SUN")
    ld.energy, ld.color, ld.angle = forza, lineare(colore)[:3], rad(ang)
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def lume(pos, forza, colore, raggio=0.25):
    """Punto luce (lampade, braciere, luce calda da sotto le tende)."""
    ld = bpy.data.lights.new("lume", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = forza, lineare(colore)[:3], raggio
    ob = bpy.data.objects.new("lume", ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    ob.visible_camera = False
    return ob


def camera(sc, bersaglio, alzata, dist, orto=None, lente=50):
    """Camera di fronte alla corte, alzata di «alzata» gradi."""
    cd = bpy.data.cameras.new("camera")
    if orto:
        cd.type, cd.ortho_scale = "ORTHO", orto
    else:
        cd.lens = lente
    cd.clip_start, cd.clip_end = 0.1, 300
    ob = bpy.data.objects.new("camera", cd)
    sc.collection.objects.link(ob)
    b = Vector(bersaglio)
    ob.location = b + Vector((0, -math.cos(rad(alzata)), math.sin(rad(alzata)))) * dist
    ob.rotation_euler = (b - ob.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    return ob


def rendi(sc, percorso, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 60 if PROVA else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


# ---------------------------------------------------------------------------
# Elenco dei modelli
# ---------------------------------------------------------------------------
def costruisci_tutto():
    """Restituisce tre dizionari: modelli semplici {nome: Costruttore}, modelli con pose
    {nome: {posa: Costruttore}} e modelli in più parti {nome: {parte: (Costruttore, matrice)}}."""
    semplici = {
        "cesto": cesto(), "pila-cesti": pila_cesti(), "cesto-pezzi": cesto_pezzi(),
        "pepe-rosa": pepe_rosa(), "fazzoletto": fazzoletto_solo(), "fronte-pepe": fronte_pepe().appoggia(),
        "cuscino": cuscino(), "turbante": turbante().appoggia(), "pentola": pentola(),
        "balcone": balcone(), "mensola-vasi": mensola_vasi(), "cassa": cassa(), "tappeto-teso": tappeto_teso(),
        "tettoia-canne": tettoia_canne(), "cupoletta": cupoletta(), "corda-stoffe": corda_stoffe(),
        "vasca-tintori": vasca_tintori(), "scala-pioli": scala_pioli(), "terrazzo-nonna": terrazzo_nonna(),
        "luna": luna(), "sfondo-finestre": sfondo_finestre(), "sfondo-cielo": sfondo_cielo(),
    }
    for n in SPEZIE:
        semplici["spezia-" + n] = mucchio_spezia(n)
    for n in ("arancia", "ciliegia", "dattero", "cedro"):
        semplici["candita-" + n] = candita(n).appoggia()
    for n in VETRI:
        semplici["lampada-" + n] = lampada(n, True)
        semplici["lampada-%s-spenta" % n] = lampada(n, False)
    for n in CORTI:
        semplici["corte-" + n] = corte(n)
    con_pose = {
        "zenzero": {p: zenzero(p) for p in ["gonfio_0"] + [q for q in POSE_ZENZERO if q != "gonfio_0"]},
        "proboscide": {p: proboscide(p) for p in ("puntata", "rilassata")},
        "tenda-magenta": {p: tenda(p, "magenta") for p in ONDE_TENDA},
        "tenda-turchese": {p: tenda(p, "turchese") for p in ONDE_TENDA},
        "nonna": {p: nonna(p) for p in POSE_NONNA},
        "scimmietta": {p: scimmietta(p) for p in POSE_SCIMMIA},
        "mercante": {p: mercante(p) for p in POSE_MERCANTE},
        "tessitrice": {p: tessitrice(p) for p in POSE_TESSITRICE},
        "nuvola-starnuto": {"f%d" % k: nuvola_starnuto(k) for k in range(6)},
        "nuvola-spezia": {"f%d" % k: nuvola_spezia(k) for k in range(8)},
    }
    for chi in COMPAGNI:
        con_pose[chi] = {p: compagno(chi, p) for p in POSE_COMPAGNI}
    a_parti = {"girandola": {"sostegno": (girandola_sostegno(), Matrix.Identity(4)),
                             "ruota": (girandola_ruota(), T((0, -0.16, 1.0))),
                             "piattaforma": (girandola_piattaforma(), T((1.10, -0.10, -1.35)))}}
    return semplici, con_pose, a_parti


# ---------------------------------------------------------------------------
# Render 1: tutti i modelli e le pose, in file su mensole neutre
# ---------------------------------------------------------------------------
def render_modelli(semplici, con_pose, a_parti):
    sc = svuota_scena()
    mondo(sc, "#E2E0E8", 0.72)
    S = lambda n, k=1.0: (n, semplici[n], k)                          # noqa: E731
    P = lambda n, p, k=1.0: (n + "_" + p, con_pose[n][p], k)          # noqa: E731

    def Z(p):
        return ("zenz_" + p, zenzero_intero(p), 1.12)
    gir = Costruttore()
    for c, M in a_parti["girandola"].values():
        gir.unisci(c, M)
    file_ = [
        [S("corte-" + n, 0.335) for n in CORTI] + [S("sfondo-finestre", 0.335), S("sfondo-cielo", 0.335)],
        [Z(p) for p in ("seduto", "gonfio_0", "gonfio_1", "gonfio_2", "gonfio_3", "gonfio_4", "starnuto", "atterraggio", "stordito")],
        [Z("volo_%d" % k) for k in range(8)] + [Z("impolverato"), Z("felice")],
        [P("nonna", p) for p in ("affacciata", "saluta", "abbraccio", "cala_corda")] + [P("mercante", p) for p in POSE_MERCANTE],
        [P("tessitrice", p) for p in POSE_TESSITRICE] + [P("scimmietta", p, 1.45) for p in POSE_SCIMMIA] +
        [P(a, b, 1.9) for a in COMPAGNI for b in POSE_COMPAGNI] + [P("proboscide", "puntata", 1.2), P("proboscide", "rilassata", 1.2), S("fazzoletto", 1.4), S("terrazzo-nonna", 0.58)],
        [P("tenda-magenta", p, 0.8) for p in ONDE_TENDA] + [P("tenda-turchese", "gonfia", 0.8), ("girandola", gir, 0.62), S("vasca-tintori", 0.8), S("cupoletta", 0.8), S("luna", 0.6), S("corda-stoffe", 0.38)],
        [S("balcone", 0.8), S("mensola-vasi", 0.8), S("cassa", 0.8), S("tappeto-teso", 0.8), S("tettoia-canne", 0.8), S("cesto", 0.9), S("pila-cesti", 0.8), S("cesto-pezzi", 0.8), S("scala-pioli", 0.40)],
        [S("lampada-" + n + s, 0.95) for n in VETRI for s in ("", "-spenta")] + [S("spezia-" + n, 1.05) for n in SPEZIE] + [S("pepe-rosa", 1.25)] +
        [S("candita-" + n, 1.7) for n in ("arancia", "ciliegia", "dattero", "cedro")] + [S("cuscino", 0.95), S("turbante", 0.95), S("pentola", 0.75)],
        [P("nuvola-starnuto", "f%d" % k, 0.55) for k in range(6)] + [P("nuvola-spezia", "f%d" % k, 0.50) for k in range(8)] + [S("fronte-pepe", 0.50)],
    ]
    W = 20.6                                             # larghezza utile della tavola
    muro, men = materiale("vetrina", "#BDBAC6", rough=1.0), materiale("vetrina_mensola", "#A9A6B5", rough=1.0)
    # altezza di ogni fila (quello che scende sotto lo zero, come la corda, non conta)
    alt = []
    for fila in file_:
        alt.append(max((max(v[2] for v in c.v) - _base(n, c)) * k for n, c, k in fila) + 0.16)
    tot = sum(alt) + 0.20 * len(alt)
    scala = tot / W
    z = tot
    for fila, h in zip(file_, alt):
        z -= h + 0.20
        est = [(min(v[0] for v in c.v) * k, max(v[0] for v in c.v) * k) for _, c, k in fila]
        larg = sum(b - a for a, b in est)
        vuoto = (W * max(1, scala) * 0.985 - larg) / len(fila)
        if vuoto < 0:
            print("attenzione: fila troppo larga", fila[0][0], vuoto)
        x = -W * max(1, scala) * 0.985 / 2
        for (n, c, k), (a, b) in zip(fila, est):
            oggetto(c.mesh("v_" + n), T((x + vuoto / 2 - a, -0.25 if not n.startswith(("corte", "sfondo")) else 0.05, z - _base(n, c) * k + 0.01)) @ Sc(k))
            x += vuoto + b - a
        m = Costruttore().metti(scatola(60, 1.9, 0.10), men, T((0, 0.40, z - 0.05)))
        oggetto(m.mesh("mensola"))
    m = Costruttore().metti(scatola(60, 0.1, 60), muro, T((0, 1.35, tot / 2)))
    oggetto(m.mesh("vetrina"))
    sole("principale", 1.9, "#FFF4E6", (0.40, 0.95, -0.28), 8)
    sole("riempimento", 0.8, "#DDE4FF", (-0.7, 0.7, -0.1), 25)
    camera(sc, (0, 0, tot / 2 - 0.05), 7, 60, orto=max(W, tot) * 1.012)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


def _base(nome, c):
    """Quota da posare sulla mensola: la corda della nonna può penzolare di sotto."""
    return 0.0 if nome.startswith("nonna") else c.zmin()


# ---------------------------------------------------------------------------
# Render 2: la scena di gioco in verticale, come sul telefono
# ---------------------------------------------------------------------------
def render_scena(semplici, con_pose):
    sc = svuota_scena()
    mondo(sc, "#6E68C8", 0.42)
    mm = {}

    def metti(n, c, x, y, z, k=1.0, R=Matrix.Identity(4)):
        if n not in mm:
            mm[n] = c.mesh("s_" + n)
        return oggetto(mm[n], T((x, y, z)) @ R @ Sc(k))

    def s(n, *a, **k):
        return metti(n, semplici[n], *a, **k)

    def p(n, posa, *a, **k):
        return metti(n + posa, con_pose[n][posa], *a, **k)
    # fondo: cielo, case lontane, luna; poi i muri della corte
    for i in (-1, 0, 1):
        s("sfondo-cielo", 9 * i, 6.0, 7.2)
    s("sfondo-finestre", -1.0, 3.0, 4.4)
    s("luna", -2.55, 4.0, 11.3, k=0.8)
    s("corte-cesti", 0, 0, -6.9)
    s("corte-lampade", 0, 0, 1.1)
    m = Costruttore().metti(scatola(9, 0.7, 0.16), "terracotta_chiara", T((0, 0.2, 9.14)))
    oggetto(m.mesh("cimasa"))
    # in cima il terrazzo con la nonna che si affaccia
    s("terrazzo-nonna", 1.35, 0.15, 9.35)
    metti("nonna_sola", nonna("affacciata", con_pentola=False), 1.35, -0.75, 9.35 + APPOGGIO["terrazzo-nonna"])
    # appoggi: balcone, tappeto con la scimmietta, tettoia col mercante, tenda gonfia
    s("balcone", -2.35, 0, 6.55)
    s("pepe-rosa", -2.62, -0.55, 6.55 + APPOGGIO["balcone"])
    s("spezia-curcuma", -3.28, -0.55, 6.55 + APPOGGIO["balcone"], k=0.85)
    s("tappeto-teso", 2.05, 0, 6.35)
    p("scimmietta", "corre", 2.0, -0.65, 6.35 + APPOGGIO["tappeto-teso"], k=1.15)
    s("tettoia-canne", -2.55, 0, 2.55)
    p("mercante", "dorme", -2.55, -0.55, 2.55 + APPOGGIO["tettoia-canne"], k=0.95)
    p("tenda-magenta", "gonfia", 2.15, 0, 2.25)
    # Zenzero spinto in alto a sinistra dallo starnuto, che intanto gonfia la tenda
    posa = dict(_volo(7), gonf=1.22, guance=1.45, occhi="aperti", sguardo=(-0.2, 0.7), ruota=-27)
    cx, cy, cz = -0.45, -1.55, 5.45
    k = 1.28
    Mz = T((cx, cy, cz)) @ Sc(k) @ T(-CENTRO_ZENZERO)
    ang = -44
    corpo = zenzero(posa)
    oggetto(zenzero_intero(posa, ang).mesh("zenzero"), Mz)
    punta = (Mz @ corpo.perno).to_translation() + Vector((math.cos(rad(ang)), 0, math.sin(rad(ang)))) * 0.72 * k + Vector((0, -0.12, 0))
    oggetto(con_pose["nuvola-starnuto"]["f2"].mesh("sbuffo"), T(punta) @ Ry(-ang) @ Sc(0.86, 0.86, 0.80))
    # il primo tratto del volo a puntini, e la frutta candita lungo la strada
    v0, g = Vector((-1.55, 0, 3.6)), 2.1
    parti = Vector((cx - 0.50, cy, cz + 1.05))
    pt = materiale("puntini", "crema", emis=0.8)
    c = Costruttore()
    for i in range(7):
        t = 0.10 + 0.115 * i
        c.metti(ico(1), pt, T(parti + v0 * t + Vector((0, 0, -g * t * t))) @ Sc(0.080 - 0.005 * i))
    oggetto(c.mesh("puntini"))
    for n, x, z, r in (("arancia", -0.45, 7.05, 12), ("ciliegia", 0.0, 7.85, -8), ("cedro", 0.70, 8.50, 14)):
        s("candita-" + n, x, -1.0, z, k=1.35, R=Ry(r))
    # lampade e stoffe
    lamp = ((-3.05, 9.0, "magenta"), (-0.95, 8.75, "turchese"), (3.15, 8.55, "zafferano"), (-3.2, 5.35, "zafferano"), (3.3, 4.75, "turchese"), (-0.70, 2.9, "blu"))
    for x, z, col in lamp:
        s("lampada-" + col, x, -0.45, z - 0.55)
        oggetto(Costruttore().metti(tubo([(x, -0.45, z + 0.55), (x, 0.0, z + 1.1)], 0.012, 4), "ottone").mesh("catena"))
        lume((x, -0.80, z - 0.25), 16, VETRI[col], 0.3)
    # il fronte di pepe che sale
    for i in range(-2, 2):
        s("fronte-pepe", LARG_PEPE * i, -2.0, 0.55)
        s("fronte-pepe", LARG_PEPE * i + 1.3, -2.6, -0.35)
        s("fronte-pepe", LARG_PEPE * i + 2.9, -3.2, -1.25)
    # luci: luna fredda da sinistra, calda da sotto le tende, riflesso che stacca Zenzero dal fondo
    sole("luna", 1.5, "#C8CCFF", (0.55, 0.75, -0.55), 6)
    sole("festa", 1.15, "#FFD9A6", (-0.35, 0.9, 0.12), 25)
    lume((1.9, -1.0, 2.75), 30, "#FFB35C", 0.4)
    lume((0.4, -3.0, 3.6), 48, "#FFC27A", 0.6)
    lume((-1.4, -0.55, 6.0), 26, "#FFD9A0", 0.4)
    lume((-0.6, -1.3, 10.9), 22, "#FFB35C", 0.4)
    lume((2.6, -1.6, 11.9), 26, "#FFD9A0", 0.4)
    lume((-2.6, -2.2, 4.4), 22, "#FFD9A0", 0.4)
    lume((-0.9, -4.0, 6.6), 60, "#EAF0FF", 0.5)          # luce morbida sul protagonista
    for x in (-2.6, 0.2, 3.0):                           # il pepe prende un riflesso rosato dalle lampade
        lume((x, -4.2, 2.6), 20, "#F2A7B5", 0.5)
    cam = camera(sc, (0, -0.8, 6.55), 6, 34)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = 2 * math.atan(6.6 / 34)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def esporta(oggetti, nome):
    for o in bpy.context.scene.objects:
        o.select_set(o in oggetti)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(USCITA, nome + ".glb"), export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True, export_animations=False, export_morph=True,
                              export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for ob in oggetti for p in ob.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def con_shape_key(nome, pose):
    """Oggetto con le pose come shape key: la prima è la forma di base."""
    nomi = list(pose)
    base = pose[nomi[0]]
    ob = oggetto(base.mesh(nome), nome=nome)
    if len(nomi) > 1:
        ob.shape_key_add(name=nomi[0], from_mix=False)
        for n in nomi[1:]:
            assert len(pose[n].v) == len(base.v) and pose[n].f == base.f, (nome, n)
            k = ob.shape_key_add(name=n, from_mix=False)
            k.value = 0.0
            k.data.foreach_set("co", [x for p in pose[n].v for x in p])
    return ob


def esporta_tutto(semplici, con_pose, a_parti):
    conto = {}
    for nome, c in semplici.items():
        svuota_scena()
        conto[nome] = esporta([con_shape_key(nome, {"base": c})], nome)
    for nome, pose in con_pose.items():
        svuota_scena()
        conto[nome] = esporta([con_shape_key(nome, pose)], nome)
    for nome, parti in a_parti.items():
        svuota_scena()
        zm = min((M @ Vector(p)).z for c, M in parti.values() for p in c.v)     # origine alla base
        conto[nome] = esporta([oggetto(c.mesh("%s_%s" % (nome, n)), T((0, 0, -zm)) @ M) for n, (c, M) in parti.items()], nome)
    return conto


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    os.makedirs(USCITA, exist_ok=True)
    nuova_scena()
    semplici, con_pose, a_parti = costruisci_tutto()
    if not SOLO_GLB:
        render_modelli(semplici, con_pose, a_parti)
        render_scena(semplici, con_pose)
    if not SOLO_RENDER:
        conto = esporta_tutto(semplici, con_pose, a_parti)
        print("MODELLI: %d, il più pesante %s" % (len(conto), max(conto.items(), key=lambda q: q[1])))


if __name__ == "__main__":
    main()
