"""
Polpo Ventosa - modelli 3D low-poly costruiti in modo procedurale con Blender (modulo bpy).

Uso:
    python costruisci.py            # costruisce, esporta i .glb e fa i due render
    python costruisci.py --prova    # come sopra ma render piccoli e veloci (in una cartella di prova)
    python costruisci.py --uscita DIR   # scrive i file in DIR invece che accanto allo script

Tutto parte da una scena vuota (read_factory_settings(use_empty=True)): niente file .blend.
Si modella in "unità di gioco" (il mantello del polpo è largo 1 unità, una parete è 9 x 16)
e all'esportazione si converte in metri con S = 0,2 m per unità.

Ogni modello è una sola mesh con più materiali (Principled, colori pieni della palette
«Tramonto low-poly»), facce piatte, origine alla base (z minima = 0) e pochi poligoni.
Le pose (polpo, gabbiano, spugna) hanno la stessa topologia della posa neutra, così nei .glb
diventano shape key (morph target) e nei render si usano come mesh separate.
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
USCITA = QUI
if "--uscita" in sys.argv:
    USCITA = sys.argv[sys.argv.index("--uscita") + 1]
os.makedirs(USCITA, exist_ok=True)

S = 0.2          # metri per unità di gioco
CAMPIONI = 16 if PROVA else 48     # con il denoiser OpenImageDenoise
rad = math.radians

# Palette «Tramonto low-poly» (+ i toni specifici del gioco)
COL = {
    "crema": "#FFF4E0", "corallo": "#FF6F59", "sole": "#FFC93C", "salvia": "#7BC67E",
    "turchese": "#2EC4B6", "notte": "#1F3A5F", "viola": "#6C4AB6", "legno": "#B07A4A",
    "pietra": "#8C8C99", "ombra": "#2B2D42",
    "macchia": "#E0503C", "ventosa": "#FFB5A0", "tentacolo_dietro": "#C9503C",
    "foro": "#E0A82C", "fuga": "#C9C9D3", "mattone2": "#9A6A40", "puntino": "#FF9F1C",
    "rosa": "#FFB5C2", "lilla": "#9B7FD4",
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
    a = [int(h1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join("%02X" % round(a[i] + (b[i] - a[i]) * t) for i in range(3))


_MAT = {}


def materiale(nome, colore, alpha=1.0, rough=0.6, metal=0.0, emis=0.0, coat=0.0):
    """Materiale Principled a colore pieno (riusato se esiste già)."""
    if nome in _MAT:
        return _MAT[nome]
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    hexc = COL.get(colore, colore)
    bsdf.inputs["Base Color"].default_value = lineare(hexc)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emis:
        bsdf.inputs["Emission Color"].default_value = lineare(hexc)
        bsdf.inputs["Emission Strength"].default_value = emis
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    m.diffuse_color = lineare(hexc)
    _MAT[nome] = m
    return m


# ---------------------------------------------------------------------------
# Costruttore di mesh: accumula vertici, facce, materiali e gruppi (per il rig)
# ---------------------------------------------------------------------------
class Costruttore:
    def __init__(self):
        self.v, self.f, self.m, self.g, self.mats, self.liscio = [], [], [], [], [], []

    def aggiungi(self, verts, facce, mat, gruppo="corpo", M=None, liscio=False):
        o = len(self.v)
        for p in verts:
            p = Vector(p)
            self.v.append(tuple(M @ p) if M is not None else tuple(p))
            self.g.append(gruppo)
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        for fa in facce:
            self.f.append([o + i for i in fa])
            self.m.append(mi)
            self.liscio.append(liscio)
        return o

    def appoggia(self):
        """Porta l'origine alla base: z minima = 0."""
        zmin = min(p[2] for p in self.v)
        self.v = [(p[0], p[1], p[2] - zmin) for p in self.v]
        return self

    def mesh(self, nome):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        lis = self.liscio + [False] * (len(self.f) - len(self.liscio))
        for p, mi, li in zip(me.polygons, self.m, lis):
            p.material_index = mi
            p.use_smooth = li
        # normali coerenti verso l'esterno, isola per isola
        bm = bmesh.new()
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


def calotta(r=1.0, seg=10, anelli=4, phimax=80):
    """Calotta sferica aperta (polo in alto, bordo a phimax gradi dal polo)."""
    v = [(0, 0, r)]
    f = []
    for i in range(1, anelli + 1):
        phi = rad(phimax) * i / anelli
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((r * math.sin(phi) * math.cos(a), r * math.sin(phi) * math.sin(a), r * math.cos(phi)))
    for k in range(seg):
        f.append([0, 1 + k, 1 + (k + 1) % seg])
    for i in range(anelli - 1):
        a0, a1 = 1 + i * seg, 1 + (i + 1) * seg
        for k in range(seg):
            f.append([a0 + k, a1 + k, a1 + (k + 1) % seg, a0 + (k + 1) % seg])
    return v, f


def ciotola(r=1.0, seg=10, anelli=3, phimax=80, spess=0.05):
    """Guscio spesso a forma di ciotola (apertura verso +z): esterno, interno e bordo."""
    ve, fe = calotta(r, seg, anelli, phimax)
    vi, fi = calotta(r - spess, seg, anelli, phimax)
    # rovescio: la calotta guarda in basso
    ve = [(x, y, -z) for x, y, z in ve]
    vi = [(x, y, -z) for x, y, z in vi]
    n = len(ve)
    v = ve + vi
    f = [list(reversed(x)) for x in fe] + [[i + n for i in x] for x in fi]
    b0 = 1 + (anelli - 1) * seg
    for k in range(seg):
        a, b = b0 + k, b0 + (k + 1) % seg
        f.append([a, b, b + n, a + n])
    return v, f


def tubo(percorso, raggi, lati=6, punta=0.0, rot0=0.0):
    """Tubo lungo una polilinea, con trasporto parallelo del riferimento.
    punta > 0: chiude la fine con un vertice a punta; altrimenti con un tappo piatto."""
    pts = [Vector(p) for p in percorso]
    n = len(pts)
    T = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, -1, 0)) if abs(T[0].y) < 0.9 else Vector((1, 0, 0))
    N = (ref - T[0] * ref.dot(T[0])).normalized()
    v, f = [], []
    for i in range(n):
        if i > 0:
            asse = T[i - 1].cross(T[i])
            if asse.length > 1e-6:
                N = Matrix.Rotation(T[i - 1].angle(T[i]), 3, asse.normalized()) @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        for k in range(lati):
            a = 2 * math.pi * k / lati + rot0
            v.append(tuple(pts[i] + (N * math.cos(a) + B * math.sin(a)) * raggi[i]))
    for i in range(n - 1):
        for k in range(lati):
            a, b = i * lati + k, i * lati + (k + 1) % lati
            f.append([a, b, b + lati, a + lati])
    f.append(list(reversed(range(lati))))
    ult = (n - 1) * lati
    if punta > 0:
        v.append(tuple(pts[-1] + T[-1] * punta))
        for k in range(lati):
            f.append([ult + k, ult + (k + 1) % lati, len(v) - 1])
    else:
        f.append([ult + k for k in range(lati)])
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


# ---------------------------------------------------------------------------
# OTTO IL POLPO
# ---------------------------------------------------------------------------
# Profilo della testa-mantello (z, raggio): goccia rovesciata larga 1 e alta 1,3.
# 8 spicchi x 4 fasce = 32 facce.
PROFILO_MANTELLO = [(0.0, 0.0), (0.3, 0.36), (0.8, 0.5), (1.17, 0.38), (1.3, 0.0)]
RAGGIO_OCCHIO = 0.14                               # sfere di 0,28 di diametro, come da scheda
KO = RAGGIO_OCCHIO / 0.19                          # scala dei dettagli dell'occhio
OCCHI = [(-0.175, 0.52), (0.175, 0.52)]           # (x, z) nel riferimento del mantello

# Pose: inclinazione (gradi, + = verso sinistra), scala del corpo, tentacoli attivi
# (angolo nel piano frontale, curvatura totale, allungamento) e tentacoli dietro.
DIETRO = {
    "appesi":   ([-120, -107, -96, -84, -73, -60], [-85, -65, -40, 40, 65, 85], 0.95),
    "raccolti": ([-100, -96, -92, -88, -84, -80], [12, 7, 3, -3, -7, -12], 1.0),
    "spalmati": ([-170, -148, -122, -58, -32, -10], [-30, -35, -30, 30, 35, 30], 1.0),
    "seduto":   ([-155, -132, -108, -72, -48, -25], [-45, -60, -70, 70, 60, 45], 1.0),
}
POSE_POLPO = {
    "neutra":     dict(tilt=0, sx=1, sz=1, L=(160, -55, 1.0), R=(20, 55, 1.0), dietro="appesi"),
    "presa_sx":   dict(tilt=15, sx=1, sz=1, L=(100, -10, 1.4), R=(-15, 45, 1.0), dietro="appesi"),
    "presa_dx":   dict(tilt=-15, sx=1, sz=1, L=(195, -45, 1.0), R=(80, 10, 1.4), dietro="appesi"),
    "balzo":      dict(tilt=0, sx=0.85, sz=1.3, L=(-102, 14, 1.0), R=(-78, -14, 1.0), dietro="raccolti"),
    "scivolata":  dict(tilt=0, sx=1.25, sz=0.7, L=(185, -25, 1.0), R=(-5, 25, 1.0), dietro="spalmati",
                       occhi_x=1.0, bocca="onda"),
    "inchiostro": dict(tilt=0, sx=1.06, sz=0.96, L=(205, -35, 1.0), R=(-25, 35, 1.0), dietro="appesi",
                       guance=1.0, bocca="o"),
    "seduto":     dict(tilt=0, sx=1.05, sz=0.92, L=(222, -42, 1.0), R=(-42, 42, 1.0), dietro="seduto",
                       palpebre=48, broncio=1.0, bocca="giu", pupille=(0, -0.3)),
    "schiaccia":  dict(tilt=0, sx=1.2, sz=0.7, L=(160, -55, 1.0), R=(20, 55, 1.0), dietro="appesi"),
    "allunga":    dict(tilt=0, sx=0.85, sz=1.3, L=(160, -55, 1.0), R=(20, 55, 1.0), dietro="appesi"),
}


def superficie_mantello(ang, z):
    """Punto e normale sulla superficie del mantello (angolo in gradi da +x, altezza z)."""
    P = PROFILO_MANTELLO
    for (z1, r1), (z2, r2) in zip(P[:-1], P[1:]):
        if z1 <= z <= z2:
            t = (z - z1) / (z2 - z1)
            r = (r1 + (r2 - r1) * t) * math.cos(math.pi / 8)  # distanza dalla faccia piatta
            dz, dr = z2 - z1, r2 - r1
            nl = Vector((dz, -dr)).normalized()
            a = rad(ang)
            p = Vector((r * math.cos(a), r * math.sin(a), z))
            n = Vector((nl.x * math.cos(a), nl.x * math.sin(a), nl.y))
            return p, n
    raise ValueError(z)


def percorso_tentacolo(start, theta, curva, lung, y_extra=0.0, punti=9):
    pts = [Vector(start)]
    passo = 1.1 * lung / (punti - 1)
    a = theta
    pesi = [i for i in range(1, punti)]          # la curva si concentra verso la punta (ricciolo)
    for i in range(1, punti):
        a += curva * pesi[i - 1] / sum(pesi)
        p = pts[-1] + Vector((math.cos(rad(a)), 0, math.sin(rad(a)))) * passo
        p.y = start[1] + y_extra * i / (punti - 1)
        pts.append(p)
    return pts


def polpo(nome_posa="neutra"):
    P = dict(occhi_x=0.0, guance=0.0, palpebre=-28, broncio=0.0, bocca="sorriso", pupille=(0, 0.1))
    P.update(POSE_POLPO[nome_posa])
    c = Costruttore()
    corallo = materiale("polpo_corallo", "corallo", rough=0.55)
    macchia = materiale("polpo_macchie", "macchia", rough=0.6)
    ventosa = materiale("polpo_ventose", "ventosa", rough=0.5)
    dietro = materiale("polpo_tentacoli_dietro", "tentacolo_dietro", rough=0.6)
    bianco = materiale("polpo_occhi", "crema", rough=0.25)
    pupilla = materiale("polpo_pupille", "ombra", rough=0.3)
    riflesso = materiale("polpo_riflessi", "#FFFFFF", rough=0.2, emis=1.5)

    base_h = 0.0
    B = T((0, 0, base_h)) @ Ry(-P["tilt"]) @ Sc(P["sx"], 1.0, P["sz"])   # corpo nel mondo
    info = {"percorsi": []}

    # --- mantello (32 facce), con la parte alta leggermente piegata all'indietro
    vm, fm = tornio(PROFILO_MANTELLO, seg=8, sfasa=0.5)
    vm = [(x, y + 0.12 * max(0.0, z - 0.5), z) for x, y, z in vm]
    c.aggiungi(vm, fm, corallo, "corpo", B)

    # --- macchioline sulla pelle
    for ang, z in [(-60, 1.0), (-122, 0.9), (-92, 1.12), (-28, 0.62), (-155, 0.72),
                   (-8, 0.98), (-172, 1.08), (60, 0.95), (130, 0.8), (-45, 0.3), (-140, 0.35)]:
        p, n = superficie_mantello(ang, z)
        p.y += 0.12 * max(0.0, z - 0.5)
        vs, fs = ico(1, 0.055)
        M = T(p - n * 0.008) @ orienta(n) @ Sc(1, 1, 0.3)
        c.aggiungi(vs, fs, macchia, "corpo", B @ M)

    # --- occhi grandi con pupille, due riflessi, palpebre e occhi a X (nascosti)
    for i, (ex, ez) in enumerate(OCCHI):
        lato = -1 if ex < 0 else 1
        ps, _ = superficie_mantello(-90, ez)
        ce = Vector((ex, ps.y - RAGGIO_OCCHIO * 0.45, ez))
        vs, fs = sfera(10, 7, RAGGIO_OCCHIO)
        c.aggiungi(vs, fs, bianco, "corpo", B @ T(ce))
        # pupilla: dischetto sulla superficie dell'occhio, guarda un po' in alto
        d = Vector((P["pupille"][0], -1.0, P["pupille"][1])).normalized()
        sp = 1.0 - P["occhi_x"] * 0.97
        vs, fs = sfera(8, 5, 0.1 * KO)
        M = T(ce + d * (RAGGIO_OCCHIO - 0.04 * KO) * sp) @ orienta(d) @ Sc(sp, sp, 0.5 * sp)
        c.aggiungi(vs, fs, pupilla, "corpo", B @ M)
        # due riflessi bianchi in alto a destra
        for off, rr in [((0.42, 0, 0.5), 0.035 * KO), ((0.05, 0, 0.62), 0.02 * KO)]:
            d2 = (Vector((0, -1, 0)) + Vector(off)).normalized()
            vs, fs = ico(0, rr)
            c.aggiungi(vs, fs, riflesso, "corpo", B @ T(ce + d2 * (RAGGIO_OCCHIO + 0.005)))
        # occhi a X: due stecche incrociate davanti all'occhio (in neutra sono minuscole e dentro)
        kx = max(P["occhi_x"], 0.02)
        for a in (45, -45):
            vs, fs = scatola(0.28 * KO, 0.04, 0.045)
            M = T(ce + Vector((0, -(RAGGIO_OCCHIO + 0.005) * kx, 0))) @ Sc(kx, kx, kx) @ Ry(a)
            c.aggiungi(vs, fs, pupilla, "corpo", B @ M)
        # palpebra: calotta poco più grande dell'occhio che ruota in avanti per chiudersi
        vs, fs = calotta(RAGGIO_OCCHIO * 1.1, 10, 3, 75)
        M = T(ce) @ Ry(-lato * 18 * P["broncio"]) @ Rx(P["palpebre"])
        c.aggiungi(vs, fs, corallo, "corpo", B @ M)

    # --- guance (in neutra rientrano nel mantello)
    for lato in (-1, 1):
        g = P["guance"]
        cen = Vector((lato * (0.24 + 0.1 * g), -0.2 - 0.1 * g, 0.33 + 0.02 * g))
        k = 0.3 + 0.85 * g
        vs, fs = sfera(8, 5, 0.14)
        c.aggiungi(vs, fs, corallo, "corpo", B @ T(cen) @ Sc(k, k, k))

    # --- bocca: tubicino a 5 punti
    xs = [-0.08, -0.04, 0.0, 0.04, 0.08]
    if P["bocca"] == "sorriso":
        zs, rr = [0.03 * (x / 0.08) ** 2 for x in xs], [0.016] * 5
    elif P["bocca"] == "giu":
        zs, rr = [-0.035 * (x / 0.08) ** 2 + 0.01 for x in xs], [0.016] * 5
    elif P["bocca"] == "onda":
        zs, rr = [0.0, 0.018, -0.012, 0.018, 0.0], [0.016] * 5
    else:  # "o": labbra a culo di gallina per lo sbuffo
        xs = [-0.03, -0.015, 0.0, 0.015, 0.03]
        zs, rr = [0, 0, 0, 0, 0], [0.025, 0.035, 0.04, 0.035, 0.025]
    zb = 0.3
    pts = []
    for x, z in zip(xs, zs):
        p, n = superficie_mantello(-90, zb + z)
        pts.append(Vector((x, p.y - 0.012, zb + z)))
    vs, fs = tubo(pts, rr, lati=5)
    c.aggiungi(vs, fs, pupilla, "corpo", B)

    # --- otto tentacoli conici (base 0,18, punta 0,04, lunghi 1,1) con le ventose
    attacchi = [("L", (-0.15, -0.14, 0.24)), ("R", (0.15, -0.14, 0.24))]
    xs_d = [-0.28, -0.17, -0.06, 0.06, 0.17, 0.28]
    for j, x in enumerate(xs_d):
        attacchi.append(("D%d" % j, (0.7 * x, 0.02 + 0.05 * abs(x) / 0.28, 0.2)))
    angs, curv, lung_d = DIETRO[P["dietro"]]
    raggi = [0.09 - (0.09 - 0.02) * i / 8 for i in range(9)]
    for nome, att in attacchi:
        start = B @ Vector(att)
        if nome in ("L", "R"):
            th, cu, ln = P[nome]
            ye, mat, nv = 0.0, corallo, (1, 7)
        else:
            j = int(nome[1])
            th, cu, ln = angs[j], curv[j], lung_d
            ye = 0.12 + 0.1 * abs(xs_d[j]) / 0.28 + (0.25 if P["dietro"] == "seduto" else 0.0)
            mat, nv = dietro, (2, 6)
        th += P["tilt"]
        pts = percorso_tentacolo(start, th, cu, ln, ye)
        info["percorsi"].append((nome, pts))
        vs, fs = tubo(pts, raggi, lati=6, punta=0.05)
        # gruppi: 2 segmenti di tubo per osso, 4 ossa per tentacolo
        gr = []
        for i in range(9):
            gr += ["%s_%d" % (nome, min(i // 2, 3))] * 6
        gr.append("%s_3" % nome)
        o = c.aggiungi(vs, fs, mat, "x")
        for k, gname in enumerate(gr):
            c.g[o + k] = gname
        # ventose: due file sul lato interno (quello verso cui il tentacolo si arriccia)
        segno = 1 if cu >= 0 else -1
        for i in range(nv[0], nv[1]):
            t = (pts[i + 1] - pts[i - 1]).normalized()
            dentro = Vector((-t.z, 0, t.x)) * segno           # ruotato di 90° verso il centro della curva
            fronte = Vector((0, -1, 0))
            nrm = (fronte * (0.75 if mat is corallo else 0.9) + dentro * (0.65 if mat is corallo else 0.4)).normalized()
            lato = t.cross(nrm).normalized()
            for fila in ((-1, 1) if mat is corallo else (1 if i % 2 else -1,)):
                rv = raggi[i]
                cen = pts[i] + nrm * rv * 0.82 + lato * fila * rv * 0.42 + t * (fila * 0.02)
                vs, fs = cilindro(6, 0.012 + 0.32 * rv, None, 0.025)
                o = c.aggiungi(vs, fs, ventosa, "%s_%d" % (nome, min(i // 2, 3)), T(cen) @ orienta(nrm))
    return c, info


# ---------------------------------------------------------------------------
# OSTACOLI
# ---------------------------------------------------------------------------
def spugna(posa="neutra"):
    """Spugna del custode 0,8 x 0,5 x 0,3 su un'asta di metallo lunga 2 (verso +x)."""
    c = Costruttore()
    giallo = materiale("spugna_gialla", "sole", rough=0.85)
    foro = materiale("spugna_fori", "foro", rough=0.9)
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    k = (0.8, 1.0, 1.18) if posa == "strizza" else (1.0, 1.0, 1.0)
    Ms = T((0, 0, 0.25 * k[2])) @ Sc(*k)
    vs, fs = scatola(0.8, 0.3, 0.5, smusso=0.07, seg=2)
    c.aggiungi(vs, fs, giallo, M=Ms)
    # fori a esagono sul davanti e sul dietro
    fori = [(-0.25, 0.1, 0.06), (0.0, 0.14, 0.045), (0.24, 0.06, 0.055), (-0.1, -0.08, 0.05),
            (0.16, -0.12, 0.04), (-0.28, -0.13, 0.035), (0.31, 0.15, 0.03)]
    for x, z, r in fori:
        for y, d in ((-0.151, -1), (0.151, 1)):
            vs, fs = cilindro(6, r, None, 0.012)
            c.aggiungi(vs, fs, foro, M=Ms @ T((x, y, z)) @ Rx(90) @ Rz(30))
    # morsetto e asta orizzontale
    vs, fs = scatola(0.12, 0.2, 0.2)
    c.aggiungi(vs, fs, metallo, M=T((0.4 * k[0] + 0.02, 0, 0.25 * k[2])))
    vs, fs = cilindro(8, 0.035, None, 2.0)
    c.aggiungi(vs, fs, metallo, M=T((0.4 * k[0] + 1.06, 0, 0.25 * k[2])) @ Ry(90))
    return c.appoggia()


def ugello():
    """Ugello a muro: flangia, gomito e boccaglio (cilindro di 0,3) con il getto di 5 coni."""
    c = Costruttore()
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    acqua = materiale("getto_acqua", "turchese", alpha=0.6, rough=0.1, emis=0.3)
    spruzzo = materiale("spruzzi", "turchese", alpha=0.75, rough=0.1, emis=0.3)
    zc = 0.25
    vs, fs = cilindro(8, 0.25, None, 0.06)                     # flangia contro il muro
    c.aggiungi(vs, fs, metallo, M=T((0, 0.03, zc)) @ Rx(90) @ Rz(22.5))
    for k in range(4):                                         # bulloni
        a = rad(45 + 90 * k)
        vs, fs = cilindro(6, 0.03, None, 0.03)
        c.aggiungi(vs, fs, scuro, M=T((0.18 * math.cos(a), -0.01, zc + 0.18 * math.sin(a))) @ Rx(90))
    vs, fs = cilindro(8, 0.09, None, 0.3)                      # tubo che esce dal muro
    c.aggiungi(vs, fs, metallo, M=T((0, -0.15, zc)) @ Rx(90))
    vs, fs = sfera(8, 6, 0.13)                                 # gomito
    c.aggiungi(vs, fs, metallo, M=T((0, -0.33, zc)))
    vs, fs = cilindro(8, 0.15, None, 0.35)                     # boccaglio (diametro 0,3)
    c.aggiungi(vs, fs, metallo, M=T((0.17, -0.33, zc)) @ Ry(90))
    vs, fs = cilindro(8, 0.15, 0.08, 0.1)                      # punta conica
    c.aggiungi(vs, fs, metallo, M=T((0.395, -0.33, zc)) @ Ry(90))
    # getto: 5 coni d'acqua al 60% che partono tutti dalla bocca e si aprono a ventaglio
    # (uno lungo al centro e quattro più corti attorno): profilo continuo, niente gradini
    bocca = Vector((0.44, -0.33, zc))
    for lung, r2, inc, gira in ((1.15, 0.2, 0, 0), (0.85, 0.15, 7, 0), (0.85, 0.15, 7, 180),
                                (0.75, 0.13, 7, 90), (0.75, 0.13, 7, 270)):
        vs, fs = cilindro(8, 0.075, r2, lung)
        d = Matrix.Rotation(rad(gira), 4, "X") @ Rz(inc)       # direzione: +x, aperta di inc gradi
        c.aggiungi(vs, fs, acqua, M=T(bocca) @ d @ Ry(90) @ T((0, 0, lung / 2)))
    for dx, dy, dz, r in ((1.62, 0.0, 0.2, 0.06), (1.68, -0.08, -0.02, 0.05), (1.55, 0.05, -0.2, 0.045)):
        vs, fs = ico(0, r)                                     # goccioline in fondo al getto
        c.aggiungi(vs, fs, spruzzo, M=T((dx, -0.33 + dy, zc + dz)))
    return c.appoggia()


def cartello():
    """Cartello «Vietato toccare»: 0,9 x 0,6 crema con il bordo corallo e la mano barrata."""
    c = Costruttore()
    crema = materiale("cartello_crema", "crema", rough=0.5)
    bordo = materiale("cartello_bordo", "corallo", rough=0.5)
    scuro = materiale("cartello_mano", "ombra", rough=0.5)
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    W, H, zc = 0.9, 0.6, 0.3
    vs, fs = scatola(W, 0.05, H)
    c.aggiungi(vs, fs, crema, M=T((0, 0, zc)))
    b = 0.06
    for sx, sz, x, z in [(W, b, 0, H / 2 - b / 2), (W, b, 0, -H / 2 + b / 2),
                         (b, H - 2 * b, -W / 2 + b / 2, 0), (b, H - 2 * b, W / 2 - b / 2, 0)]:
        vs, fs = scatola(sx, 0.07, sz)
        c.aggiungi(vs, fs, bordo, M=T((x, -0.01, zc + z)))
    # mano: palmo, quattro dita e pollice (pezzi estrusi davanti al cartello)
    y = -0.035
    palmo = [(-0.08, -0.15), (0.08, -0.15), (0.1, -0.1), (0.1, 0.02), (-0.1, 0.02), (-0.1, -0.1)]
    vs, fs = prisma(palmo, 0.02)
    c.aggiungi(vs, fs, scuro, M=T((0, y, zc)))
    for x, h in [(-0.075, 0.12), (-0.025, 0.15), (0.025, 0.155), (0.075, 0.13)]:
        dito = [(-0.02, 0.0), (0.02, 0.0), (0.02, h - 0.015), (0.0, h), (-0.02, h - 0.015)]
        vs, fs = prisma(dito, 0.02)
        c.aggiungi(vs, fs, scuro, M=T((x, y, zc + 0.01)))
    pollice = [(-0.02, 0.0), (0.02, 0.0), (0.02, 0.09), (0.0, 0.105), (-0.02, 0.09)]
    vs, fs = prisma(pollice, 0.02)
    c.aggiungi(vs, fs, scuro, M=T((-0.1, y, zc - 0.07)) @ Ry(-50))
    # barra diagonale con un filo crema attorno per staccarla dalla mano
    vs, fs = scatola(0.5, 0.012, 0.075)
    c.aggiungi(vs, fs, crema, M=T((0, -0.05, zc - 0.01)) @ Ry(35))
    vs, fs = scatola(0.48, 0.012, 0.045)
    c.aggiungi(vs, fs, scuro, M=T((0, -0.058, zc - 0.01)) @ Ry(35))
    for x in (-0.36, 0.36):                                    # viti
        vs, fs = cilindro(6, 0.02, None, 0.02)
        c.aggiungi(vs, fs, metallo, M=T((x, -0.05, zc + 0.23)) @ Rx(90))
    return c.appoggia()


def gabbiano(posa="planata"):
    """Gabbiano: corpo a fuso di 0,9 bianco, ali grigie con le punte scure, becco giallo."""
    c = Costruttore()
    bianco = materiale("gabbiano_bianco", "crema", rough=0.6)
    grigio = materiale("gabbiano_ali", "pietra", rough=0.6)
    punte = materiale("gabbiano_punte", "ombra", rough=0.6)
    becco = materiale("gabbiano_becco", "sole", rough=0.5)
    occhio = materiale("polpo_pupille", "ombra", rough=0.3)
    # corpo a fuso lungo x (coda a -x, testa a +x)
    xs = [-0.45, -0.34, -0.18, 0.0, 0.15, 0.27]
    zs = [0.02, 0.0, 0.0, 0.0, 0.02, 0.05]
    rr = [0.03, 0.08, 0.12, 0.14, 0.12, 0.09]
    vs, fs = tubo([(x, 0, z) for x, z in zip(xs, zs)], rr, lati=8, punta=0.03, rot0=math.pi / 8)
    c.aggiungi(vs, fs, bianco)
    vs, fs = sfera(8, 6, 0.11)                                  # testa
    c.aggiungi(vs, fs, bianco, M=T((0.33, 0, 0.1)))
    vs, fs = cilindro(6, 0.035, 0.0, 0.15)                      # becco
    c.aggiungi(vs, fs, becco, M=T((0.49, 0, 0.085)) @ Ry(95))
    for y in (-1, 1):                                           # occhi
        vs, fs = sfera(6, 4, 0.022)
        c.aggiungi(vs, fs, occhio, M=T((0.39, y * 0.08, 0.14)))
    coda = [(-0.0, -0.08), (0.0, 0.08), (-0.16, 0.13), (-0.2, 0.0), (-0.16, -0.13)]   # (x, y) in pianta
    vs, fs = prisma(coda, 0.025)
    c.aggiungi(vs, fs, grigio, M=T((-0.4, 0, 0.03)) @ Rx(90))
    # ciuffo spettinato (visibile solo nella posa «spennacchiato»)
    kc = 1.0 if posa == "spennacchiato" else 0.02
    for a in (-30, 0, 35):
        vs, fs = cilindro(4, 0.025, 0.0, 0.14)
        c.aggiungi(vs, fs, bianco, M=T((0.32, 0, 0.12)) @ Sc(kc, kc, kc) @ Ry(a) @ T((0, 0, 0.13)))
    # ali: parte interna grigia e punta scura, con perno alla spalla
    interna = [(0.0, 0.13), (0.55, 0.09), (0.55, -0.13), (0.0, -0.17)]     # (apertura u, corda v)
    esterna = [(0.55, 0.09), (0.98, -0.06), (0.92, -0.16), (0.55, -0.13)]
    pose = {"planata": (10, 10, 0, 0), "picchiata": (20, 20, 58, 58), "spennacchiato": (75, 48, -10, 15)}
    dsx, ddx, ssx, sdx = pose[posa]
    for lato, diedro, freccia in ((1, dsx, ssx), (-1, ddx, sdx)):
        M = T((0.05, lato * 0.08, 0.07)) @ Rx(lato * diedro) @ Rz(lato * freccia)
        for forma, mat in ((interna, grigio), (esterna, punte)):
            # u lungo ±y, v lungo x; prisma lavora in (x, z): lo ruoto per stenderlo in pianta
            vs, fs = prisma([(v, u) for u, v in forma], 0.025)
            vs = [(x, lato * z, -y) for x, y, z in vs]
            c.aggiungi(vs, fs, mat, M=M)
    return c.appoggia()


# ---------------------------------------------------------------------------
# OGGETTI DA RACCOGLIERE (in piedi nel piano xz, ruotano attorno a z)
# ---------------------------------------------------------------------------
def conchiglia():
    """Conchiglia a ventaglio di 0,3 con 7 coste: centro rosato, bordo crema."""
    c = Costruttore()
    crema = materiale("conchiglia_crema", "crema", rough=0.45)
    rosa = materiale("conchiglia_rosa", "ventosa", rough=0.45)
    R, na, nr = 0.3, 14, 4                   # disegnata a raggio 0,3, poi ridotta a 0,3 di larghezza
    angs = [rad(22 + (180 - 44) * i / na) for i in range(na + 1)]
    rs = [0.04 + (R - 0.04) * j / nr for j in range(nr + 1)]
    F, Bk = [], []
    for j, r in enumerate(rs):
        rowf, rowb = [], []
        for i, a in enumerate(angs):
            costa = 1.0 if i % 2 == 1 else 0.0
            t = r / R
            y = -(0.07 * t * (1.2 - t) + 0.028 * costa * t)
            rr = r * (1.0 + 0.04 * costa)
            rowf.append((rr * math.cos(a), y, rr * math.sin(a)))
            rowb.append((rr * math.cos(a), 0.015 + 0.2 * y, rr * math.sin(a)))
        F.append(rowf)
        Bk.append(rowb)
    v = [p for row in F for p in row] + [p for row in Bk for p in row]
    W = na + 1
    off = len(v) // 2
    idx = lambda j, i: j * W + i
    for j in range(nr):
        mat = rosa if j < 2 else crema
        for i in range(na):
            c.aggiungi([], [], mat)  # registra il materiale
    f_front, f_back, f_side = [], [], []
    for j in range(nr):
        for i in range(na):
            f_front.append(([idx(j, i), idx(j, i + 1), idx(j + 1, i + 1), idx(j + 1, i)], j))
            f_back.append(([off + idx(j, i), off + idx(j + 1, i), off + idx(j + 1, i + 1), off + idx(j, i + 1)], j))
    bordo = [(0, i) for i in range(W)] + [(j, W - 1) for j in range(1, nr + 1)] + \
            [(nr, i) for i in range(W - 2, -1, -1)] + [(j, 0) for j in range(nr - 1, 0, -1)]
    for a, b in zip(bordo, bordo[1:] + bordo[:1]):
        f_side.append(([idx(*a), off + idx(*a), off + idx(*b), idx(*b)], nr))
    o = len(c.v)
    c.v += v
    c.g += ["corpo"] * len(v)
    for fa, j in f_front + f_back + f_side:
        c.f.append([o + k for k in fa])
        c.m.append(c.mats.index(rosa if j < 2 else crema))
    # cerniera con le due "orecchiette"
    vs, fs = prisma([(-0.09, -0.02), (0.09, -0.02), (0.05, 0.05), (-0.05, 0.05)], 0.03)
    c.aggiungi(vs, fs, rosa, M=T((0, -0.01, 0.0)))
    c.v = [(0.5 * x, 0.5 * y, 0.5 * z) for x, y, z in c.v]      # ventaglio largo 0,3
    return c.appoggia()


def stella():
    """Stella marina a 5 punte arrotondate, spessa 0,08, con i puntini arancioni."""
    c = Costruttore()
    giallo = materiale("stella_gialla", "sole", rough=0.7)
    punt = materiale("stella_puntini", "puntino", rough=0.7)
    n = 40
    Rin, Rout = 0.1, 0.24
    cont = []
    for i in range(n):
        a = math.pi / 2 + 2 * math.pi * i / n
        r = Rin + (Rout - Rin) * (0.5 + 0.5 * math.cos(5 * (a - math.pi / 2))) ** 1.6
        cont.append((r * math.cos(a), r * math.sin(a)))
    v = [(x, -0.04, z) for x, z in cont]                      # bordo davanti
    v += [(x, 0.04, z) for x, z in cont]                      # bordo dietro
    v += [(0.55 * x, -0.068, 0.55 * z) for x, z in cont]      # anello rialzato davanti
    v += [(0, -0.08, 0), (0, 0.05, 0)]                        # centri
    cf, cb = 3 * n, 3 * n + 1
    f = []
    for i in range(n):
        j = (i + 1) % n
        f.append([i, j, n + j, n + i])                        # fianco
        f.append([2 * n + i, 2 * n + j, j, i])                # pendenza davanti
        f.append([cf, 2 * n + j, 2 * n + i])                  # cupola davanti
        f.append([n + i, n + j, cb])                          # retro
    c.aggiungi(v, f, giallo)
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * k / 5
        for rr, s in ((0.07, 0.018), (0.15, 0.015)):
            p = (rr * math.cos(a), -0.066 if rr < 0.1 else -0.056, rr * math.sin(a))
            vs, fs = ico(0, s)
            c.aggiungi(vs, fs, punt, M=T(p) @ Sc(1, 0.6, 1))
    vs, fs = ico(0, 0.02)
    c.aggiungi(vs, fs, punt, M=T((0, -0.08, 0)) @ Sc(1, 0.6, 1))
    c.v = [(0.7 * x, y, 0.7 * z) for x, y, z in c.v]           # larga ~0,33 come gli altri oggetti, spessa 0,08
    return c.appoggia()


def perla():
    """Perla (icosfera a 20 facce di 0,2) con riflesso rosa, dentro una conchiglia viola aperta."""
    c = Costruttore()
    viola = materiale("perla_conchiglia", "viola", rough=0.5)
    lilla = materiale("perla_madreperla", "rosa", rough=0.3)        # madreperla rosata (palette)
    crema = materiale("perla", "crema", rough=0.15, coat=1.0)
    rosa = materiale("perla_riflesso", "rosa", rough=0.2, emis=1.2)
    r = 0.22
    # valva sotto: ciotola con l'apertura in alto
    vs, fs = ciotola(r, 10, 3, 80, 0.035)
    c.aggiungi(vs, fs, viola, M=Sc(1, 1, 0.45) @ T((0, 0, r)))
    vs, fs = calotta(r - 0.04, 10, 3, 78)
    c.aggiungi([(x, y, -z) for x, y, z in vs], fs, lilla, M=Sc(1, 1, 0.45) @ T((0, 0, r + 0.003)))
    # valva sopra: ruotata attorno alla cerniera dietro, aperta e rivolta verso chi guarda
    hinge = Vector((0, r * 0.95, r * 0.45))
    Mtop = T(hinge) @ Rx(-100) @ T(-hinge) @ T((0, 0, r * 0.45)) @ Sc(1, 1, -0.45) @ T((0, 0, -r * 0.0))
    vs, fs = ciotola(r, 10, 3, 80, 0.035)
    c.aggiungi(vs, fs, viola, M=Mtop @ T((0, 0, 0)) @ T((0, 0, 0)))
    vs, fs = calotta(r - 0.04, 10, 3, 78)
    c.aggiungi([(x, y, -z) for x, y, z in vs], fs, lilla, M=Mtop @ T((0, 0, 0.003)))
    # perla appoggiata sul fondo della valva
    zc = 0.03 + 0.1
    vs, fs = ico(0, 0.1)
    c.aggiungi(vs, fs, crema, M=T((0, -0.02, zc)) @ Rz(12) @ Rx(8))     # 20 facce piatte: low-poly dichiarato
    vs, fs = ico(0, 0.026)
    d = Vector((-0.45, -0.75, 0.5)).normalized()
    c.aggiungi(vs, fs, materiale("perla_luce", "#FFFFFF", rough=0.2, emis=1.5), M=T(Vector((0, -0.02, zc)) + d * 0.096))
    return c.appoggia()


def goccia():
    """Goccia di fiato low-poly, alta 0,25, turchese."""
    c = Costruttore()
    turchese = materiale("goccia", "turchese", rough=0.15, emis=0.25)
    bianco = materiale("polpo_riflessi", "#FFFFFF", rough=0.2, emis=1.5)
    prof = [(0.0, 0.0), (0.025, 0.07), (0.075, 0.1), (0.13, 0.085), (0.185, 0.045), (0.25, 0.0)]
    vs, fs = tornio(prof, 8, 0.5)
    c.aggiungi(vs, fs, turchese)
    vs, fs = ico(0, 0.018)
    c.aggiungi(vs, fs, bianco, M=T((0.035, -0.08, 0.11)))
    return c.appoggia()


# ---------------------------------------------------------------------------
# PARETI MODULARI 9 x 16 (piano xz, davanti verso -y, base al centro in basso)
# ---------------------------------------------------------------------------
def parete_vetro():
    rnd = random.Random(1)
    c = Costruttore()
    fondo = materiale("vasca_fondo", "notte", rough=0.9)
    alghe = materiale("alghe", "salvia", rough=0.7)
    bolle = materiale("bolle", "crema", alpha=0.55, rough=0.1, emis=0.2)
    vetro = materiale("vetro_acquario", "turchese", alpha=0.4, rough=0.05)
    lucido = materiale("vetro_riflesso", "#FFFFFF", alpha=0.25, rough=0.1, emis=0.5)
    cornice = materiale("cornice", "notte", rough=0.5, metal=0.2)
    rivetti = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    vs, fs = scatola(9, 0.1, 16)
    c.aggiungi(vs, fs, fondo, M=T((0, 1.4, 8)))
    for k in range(7):                                         # alghe a nastro ondulato
        x0 = -3.6 + k * 1.2 + rnd.uniform(-0.3, 0.3)
        h = rnd.uniform(5, 13)
        pts = [(x0 + 0.35 * math.sin(i * 1.3 + k), 0.9 + 0.05 * k % 0.3, 0.4 + (h - 0.4) * i / 8) for i in range(9)]
        rr = [0.22 - 0.02 * i for i in range(9)]
        vs, fs = tubo(pts, rr, lati=4, punta=0.3)
        c.aggiungi(vs, fs, alghe, M=Sc(1, 0.35, 1) @ T((0, 2.0, 0)))
    for k in range(18):                                        # bolle
        r = rnd.uniform(0.08, 0.22)
        vs, fs = ico(1, r)
        c.aggiungi(vs, fs, bolle, M=T((rnd.uniform(-3.8, 3.8), 0.45, rnd.uniform(0.8, 15.5))))
    vs, fs = scatola(8.3, 0.06, 15.65)                          # vetro al 40%
    c.aggiungi(vs, fs, vetro, M=T((0, 0.0, 8.175)))
    for x, z in ((-1.5, 9.0), (2.4, 4.0)):                     # riflessi del vetro
        for w, dx in ((0.35, 0), (0.15, 0.55)):
            vs, fs = scatola(w, 0.01, 3.5)
            c.aggiungi(vs, fs, lucido, M=T((x + dx, -0.04, z)) @ Ry(-30))
    for x in (-4.325, 4.325):                                   # cornice blu notte
        vs, fs = scatola(0.35, 0.4, 16)
        c.aggiungi(vs, fs, cornice, M=T((x, 0.0, 8)))
        for z in range(1, 16, 2):
            vs, fs = ico(0, 0.06)
            c.aggiungi(vs, fs, rivetti, M=T((x, -0.2, z)))
    vs, fs = scatola(8.3, 0.4, 0.35)
    c.aggiungi(vs, fs, cornice, M=T((0, 0, 0.175)))
    return c


def parete_piastrelle():
    rnd = random.Random(2)
    c = Costruttore()
    fuga = materiale("fughe", "fuga", rough=0.9)
    crema = materiale("piastrella", "crema", rough=0.35)
    turc = materiale("piastrella_decorata", "turchese", rough=0.35)
    vs, fs = scatola(9, 0.08, 16)
    c.aggiungi(vs, fs, fuga, M=T((0, 0.04, 8)))
    for j in range(16):
        for i in range(9):
            deco = ((i + j * 2) % 7 == 0) or rnd.random() < 0.04
            vs, fs = scatola(0.92, 0.06, 0.92)
            c.aggiungi(vs, fs, turc if deco else crema, M=T((-4 + i, -0.03, 0.5 + j)))
            if deco:                                          # rombo crema in rilievo
                vs, fs = scatola(0.34, 0.03, 0.34)
                c.aggiungi(vs, fs, crema, M=T((-4 + i, -0.07, 0.5 + j)) @ Ry(45))
    return c


def mattoni_in(c, z0, z1, salta=None, seme=3):
    """Riempie di mattoni 1 x 0,5 la fascia z0..z1, a file sfalsate."""
    rnd = random.Random(seme)
    m1 = materiale("mattone", "legno", rough=0.85)
    m2 = materiale("mattone_scuro", "mattone2", rough=0.85)
    fila = 0
    z = z0
    while z + 0.5 <= z1 + 1e-6:
        sf = 0.5 if fila % 2 else 0.0
        x = -4.5 - sf
        while x < 4.5 - 1e-6:
            xa, xb = max(x, -4.5), min(x + 1.0, 4.5)
            pezzi = [(xa, xb)]
            if salta and z < salta[3] and z + 0.5 > salta[2]:
                # la fila passa dietro la finestra: il mattone si taglia sul bordo del telaio,
                # così non restano buchi di malta attorno alla finestra
                pezzi = [(a, b) for a, b in ((xa, min(xb, salta[0])), (max(xa, salta[1]), xb)) if b - a > 0.15]
            colore = m1 if rnd.random() < 0.6 else m2
            for a, b in pezzi:
                vs, fs = scatola(b - a - 0.07, 0.12, 0.43)
                c.aggiungi(vs, fs, colore, M=T(((a + b) / 2, -0.04, z + 0.25)))
            x += 1.0
        z += 0.5
        fila += 1


def tegole_in(c, z0, z1, passo=0.7):
    """Tegole a scaglia (bordo basso arrotondato), file sfalsate, inclinate in fuori."""
    t1 = materiale("tegola", "corallo", rough=0.7)
    t2 = materiale("tegola_scura", "macchia", rough=0.7)
    arco = [(0.45 * math.cos(rad(a)), 0.45 + 0.45 * math.sin(rad(a))) for a in (0, -45, -90, -135, -180)]
    forma = [(-0.45, 0.85), (0.45, 0.85)] + arco
    fila = 0
    z = z0
    while z + 0.85 <= z1 + 1e-6:          # nessuna tegola sporge oltre il modulo
        sf = 0.5 if fila % 2 else 0.0
        for i in range(10):
            xa, xb = max(-4.5 + i + sf - 0.5, -4.5), min(-4.5 + i + sf + 0.5, 4.5)
            if xb - xa < 0.2:
                continue
            k = (xb - xa) / 1.0
            vs, fs = prisma([(x * k, zz) for x, zz in forma], 0.08, retro=False, senza_lato=0)
            c.aggiungi(vs, fs, t1 if (i * 7 + fila * 3) % 5 else t2,
                       M=T(((xa + xb) / 2, -0.14, z)) @ Rx(-16) @ Sc(0.97, 1, 1))
        z += passo
        fila += 1


def parete_mattoni():
    c = Costruttore()
    malta = materiale("malta", "fuga", rough=0.95)
    crema = materiale("davanzale", "crema", rough=0.6)
    vetro = materiale("finestra_vetro", "notte", rough=0.2)
    vaso = materiale("vaso", "crema", rough=0.5)
    fiore = materiale("gerani", "corallo", rough=0.6)
    foglia = materiale("foglie", "salvia", rough=0.7)
    acqua = materiale("pozzanghera", "turchese", rough=0.05, emis=0.2)
    vs, fs = scatola(9, 0.08, 16)
    c.aggiungi(vs, fs, malta, M=T((0, 0.04, 8)))
    fin = (-1.6, 1.6, 10.0, 13.5)                               # finestra
    mattoni_in(c, 0, 16, salta=(fin[0] - 0.02, fin[1] + 0.02, fin[2], fin[3] - 0.05))
    vs, fs = scatola(3.0, 0.1, 3.3)
    c.aggiungi(vs, fs, vetro, M=T((0, -0.04, 11.75)))
    for sx, sz, x, z in [(3.3, 0.18, 0, 13.5), (0.18, 3.5, -1.56, 11.75), (0.18, 3.5, 1.56, 11.75),
                         (0.1, 3.3, 0, 11.75), (3.1, 0.1, 0, 11.9)]:
        vs, fs = scatola(sx, 0.16, sz)
        c.aggiungi(vs, fs, crema, M=T((x, -0.1, z)))
    vs, fs = scatola(3.8, 0.55, 0.2, smusso=0.03)               # davanzale
    c.aggiungi(vs, fs, crema, M=T((0, -0.22, 9.9)))
    vs, fs = cilindro(8, 0.5, None, 0.02)                       # pozzanghera
    c.aggiungi(vs, fs, acqua, M=T((0.2, -0.25, 10.01)) @ Sc(1, 0.42, 1))
    vs, fs = cilindro(8, 0.22, 0.3, 0.45)                       # vaso di gerani
    c.aggiungi(vs, fs, vaso, M=T((-1.1, -0.25, 10.225)))
    for k, (dx, dz, r) in enumerate([(-0.25, 0.65, 0.22), (0.1, 0.75, 0.25), (0.3, 0.6, 0.2),
                                     (-0.05, 0.95, 0.2), (-0.35, 0.9, 0.16)]):
        vs, fs = ico(1, r * 0.9)
        c.aggiungi(vs, fs, foglia, M=T((-1.1 + dx * 1.1, -0.25 - 0.05, 9.9 + dz - 0.1)))
        vs, fs = ico(1, r * 0.55)
        c.aggiungi(vs, fs, fiore, M=T((-1.1 + dx, -0.45, 9.9 + dz + 0.12)))
    return c


def parete_grondaia():
    c = Costruttore()
    malta = materiale("malta", "fuga", rough=0.95)
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    tegola = materiale("tegola", "corallo", rough=0.7)
    tegola2 = materiale("tegola_scura", "macchia", rough=0.7)
    vs, fs = scatola(9, 0.08, 16)
    c.aggiungi(vs, fs, materiale("sottotetto", "macchia", rough=0.9), M=T((0, 0.04, 8)))
    vs, fs = scatola(9, 0.06, 2.6)
    c.aggiungi(vs, fs, malta, M=T((0, 0.0, 1.3)))
    mattoni_in(c, 0, 2.5, seme=4)
    tegole_in(c, 2.95, 16.0)
    # grondaia orizzontale a canale con il bordo arrotondato
    vs, fs = cilindro(8, 0.24, None, 9.0)
    c.aggiungi(vs, fs, metallo, M=T((0, -0.42, 2.75)) @ Ry(90) @ Rz(22.5))
    vs, fs = scatola(9.0, 0.05, 0.28)
    c.aggiungi(vs, fs, metallo, M=T((0, -0.2, 2.75)))
    # pluviale che scende fino a terra, con le fascette
    vs, fs = cilindro(8, 0.15, None, 2.6)
    c.aggiungi(vs, fs, metallo, M=T((3.3, -0.3, 1.3)))
    for z in (0.6, 1.8):
        vs, fs = scatola(0.4, 0.35, 0.08)
        c.aggiungi(vs, fs, materiale("ugello_bulloni", "ombra", rough=0.5), M=T((3.3, -0.17, z)))
    return c


def parete_tetto():
    c = Costruttore()
    metallo = materiale("metallo", "pietra", rough=0.35, metal=0.6)
    tegola = materiale("tegola", "corallo", rough=0.7)
    tegola2 = materiale("tegola_scura", "macchia", rough=0.7)
    pesce = materiale("banderuola", "sole", rough=0.4, metal=0.3)
    scuro = materiale("ugello_bulloni", "ombra", rough=0.5)
    nuvola = materiale("nuvole", "crema", rough=0.9, emis=0.35)
    # cielo al tramonto a fasce: giallo sole in basso, viola in alto
    nb = 8
    for k in range(nb):
        col = mescola(COL["sole"], COL["viola"], k / (nb - 1))
        m = materiale("cielo_%d" % k, col, rough=1.0, emis=0.9)
        h = 16 / nb
        vs, fs = scatola(9, 0.05, h)
        c.aggiungi(vs, fs, m, M=T((0, 2.5, h * (k + 0.5))))
    for x, z, s in ((-2.5, 7.5, 1.0), (2.8, 10.5, 0.8), (-0.5, 13.8, 0.7)):     # nuvole
        for dx, dz, r in ((0, 0, 0.55), (0.6, -0.1, 0.4), (-0.6, -0.12, 0.42)):
            vs, fs = ico(1, r * s)
            c.aggiungi(vs, fs, nuvola, M=T((x + dx * s, 2.2, z + dz * s)) @ Sc(1.3, 0.5, 0.8))
    # falda del tetto (tegole) e colmo
    tegole_in(c, 0.03, 3.45)
    vs, fs = scatola(9, 1.0, 3.0)
    c.aggiungi(vs, fs, materiale("sottotetto", "macchia", rough=0.9), M=T((0, 0.5, 1.5)))
    vs, fs = cilindro(8, 0.28, None, 9.0)                       # colmo
    c.aggiungi(vs, fs, tegola2, M=T((0, -0.05, 3.05)) @ Ry(90) @ Rz(22.5))
    # antenna TV
    vs, fs = cilindro(6, 0.07, None, 8.0)
    c.aggiungi(vs, fs, metallo, M=T((-2.0, -0.05, 7.0)))
    vs, fs = scatola(2.4, 0.08, 0.08)
    c.aggiungi(vs, fs, metallo, M=T((-2.0, -0.05, 10.2)))
    for k in range(6):
        x = -3.0 + 0.4 * k
        h = 0.9 - 0.08 * k
        vs, fs = scatola(0.06, 0.06, h)
        c.aggiungi(vs, fs, metallo, M=T((x, -0.05, 10.2)))
    vs, fs = scatola(1.6, 0.06, 0.06)
    c.aggiungi(vs, fs, metallo, M=T((-2.0, -0.05, 9.0)))
    vs, fs = scatola(0.5, 0.4, 0.3)
    c.aggiungi(vs, fs, scuro, M=T((-2.0, -0.05, 3.3)))
    # banderuola a pesce su un'asta con la croce dei venti
    vs, fs = cilindro(6, 0.06, None, 10.0)
    c.aggiungi(vs, fs, metallo, M=T((2.4, -0.05, 8.0)))
    for a in (0, 90):
        vs, fs = scatola(1.4, 0.05, 0.05)
        c.aggiungi(vs, fs, metallo, M=T((2.4, -0.05, 11.8)) @ Rz(a + 30))
    for a in (0, 90, 180, 270):
        vs, fs = ico(0, 0.09)
        c.aggiungi(vs, fs, pesce, M=T((2.4 + 0.7 * math.cos(rad(a + 30)), -0.05 + 0.7 * math.sin(rad(a + 30)), 11.8)))
    contorno = [(1.0, 0.0), (0.75, 0.22), (0.3, 0.32), (-0.2, 0.25), (-0.55, 0.05),
                (-0.9, 0.35), (-0.85, 0.0), (-0.9, -0.35), (-0.55, -0.05), (-0.2, -0.25), (0.3, -0.32), (0.75, -0.22)]
    vs, fs = prisma(contorno, 0.06)
    c.aggiungi(vs, fs, pesce, M=T((2.4, -0.05, 13.3)) @ Sc(1.1, 1, 1.1))
    vs, fs = ico(0, 0.07)
    c.aggiungi(vs, fs, scuro, M=T((3.05, -0.1, 13.4)))
    vs, fs = cilindro(6, 0.12, 0.0, 0.3)
    c.aggiungi(vs, fs, metallo, M=T((2.4, -0.05, 13.0 + 0.0)) @ Rx(180) @ T((0, 0, 0.0)))
    return c


# ---------------------------------------------------------------------------
# Scena, luci, render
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
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    return sc


def mondo(sc, colore, forza):
    w = bpy.data.worlds.new("mondo")
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lineare(colore)
    bg.inputs["Strength"].default_value = forza
    sc.world = w


def collezione(nome):
    col = bpy.data.collections.new(nome)
    bpy.context.scene.collection.children.link(col)
    return col


def oggetto(me, M=Matrix.Identity(4), col=None, nome=None):
    ob = bpy.data.objects.new(nome or me.name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    ob.matrix_world = M
    return ob


def luce(tipo, nome, forza, colore="#FFFFFF", direzione=None, pos=None, ang=None, size=None):
    ld = bpy.data.lights.new(nome, tipo)
    ld.energy = forza
    ld.color = lineare(colore)[:3]
    if ang is not None:
        ld.angle = rad(ang)
    if size is not None:
        ld.size = size
    ob = bpy.data.objects.new(nome, ld)
    bpy.context.scene.collection.objects.link(ob)
    if pos is not None:
        ob.location = pos
    if direzione is not None:
        ob.rotation_euler = Vector(direzione).to_track_quat("-Z", "Y").to_euler()
    return ob


def camera(sc, pos, rot, orto, nome="camera"):
    cd = bpy.data.cameras.new(nome)
    cd.type = "ORTHO"
    cd.ortho_scale = orto
    cd.clip_start, cd.clip_end = 0.1, 200
    ob = bpy.data.objects.new(nome, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = [rad(a) for a in rot]
    sc.camera = ob
    return ob


def rendi(sc, percorso, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if PROVA else 100
    sc.render.filepath = percorso
    bpy.ops.render.render(write_still=True)
    print("render:", percorso)


def render_modelli(mesh):
    """Tutti i modelli affiancati su tre gradoni neutri, con luce a tre punti."""
    sc = nuova_scena_render()
    mondo(sc, "#E9E7EE", 0.55)
    c = Costruttore()
    pav = materiale("pavimento", "#E9E7EE", rough=0.9)
    gr = materiale("gradoni", "#DCD9E3", rough=0.9)
    vs, fs = scatola(80, 80, 0.1)
    c.aggiungi(vs, fs, pav, M=T((0, 0, -0.05)))
    vs, fs = scatola(13.5, 3.0, 1.2, smusso=0.04)                # gradone di mezzo
    c.aggiungi(vs, fs, gr, M=T((0.3, 0.9, 0.6)))
    vs, fs = scatola(13.5, 3.0, 3.3, smusso=0.04)                # gradone dietro
    c.aggiungi(vs, fs, gr, M=T((0.3, 3.9, 1.65)))
    oggetto(c.mesh("gradoni"))
    # gradone dietro: le cinque pareti in scala ridotta (x0,22)
    for i, n in enumerate(["parete-vetro", "parete-piastrelle", "parete-mattoni", "parete-grondaia", "parete-tetto"]):
        oggetto(mesh[n], T((-4.4 + 2.35 * i, 4.0, 3.3)) @ Sc(0.22, 0.22, 0.22))
    # gradone di mezzo: polpo, gabbiano, spugna, ugello
    z1 = 1.2
    oggetto(mesh["protagonista"], T((-4.6, 0.6, z1)))
    oggetto(mesh["gabbiano"], T((-1.9, 0.9, z1)) @ Rz(-60) @ Sc(1.5, 1.5, 1.5))
    oggetto(mesh["spugna"], T((0.5, 0.6, z1)))
    oggetto(mesh["ugello"], T((3.75, 1.0, z1)) @ Sc(1.3, 1.3, 1.3))
    # davanti, a terra: cartello, oggetti da raccogliere (ingranditi x2,5) e due pose del polpo
    k = 2.5
    oggetto(mesh["cartello"], T((-5.0, -1.4, 0)) @ Sc(1.5, 1.5, 1.5))
    oggetto(mesh["conchiglia"], T((-3.3, -1.4, 0)) @ Sc(2 * k, 2 * k, 2 * k))
    oggetto(mesh["stella"], T((-1.85, -1.4, 0)) @ Sc(1.4 * k, 1.4 * k, 1.4 * k))
    oggetto(mesh["perla"], T((-0.4, -1.75, 0)) @ Sc(k, k, k))
    oggetto(mesh["goccia"], T((0.95, -1.4, 0)) @ Sc(k, k, k))
    oggetto(mesh["polpo_balzo"], T((2.4, -1.2, 0)) @ Sc(0.62, 0.62, 0.62))
    oggetto(mesh["polpo_presa_sx"], T((3.9, -1.2, 0)) @ Sc(0.62, 0.62, 0.62))
    oggetto(mesh["polpo_scivolata"], T((5.5, -1.2, 0)) @ Sc(0.55, 0.55, 0.55))
    # luce a tre punti: principale da destra in alto, riempimento da sinistra, controluce
    luce("SUN", "principale", 3.0, "#FFF6EA", direzione=(-0.55, 0.75, -0.75), ang=8)
    luce("SUN", "riempimento", 1.1, "#E6F0FF", direzione=(0.8, 0.6, -0.35), ang=20)
    luce("SUN", "controluce", 1.8, "#FFFFFF", direzione=(0.15, -0.9, -0.45), ang=10)
    camera(sc, (0.3, -30, 3.95 + 30 * math.tan(rad(6))), (84, 0, 0), 12.4)
    rendi(sc, os.path.join(USCITA, "modelli.png"), 1080, 1080)


def nuova_scena_render():
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for l in list(bpy.data.lights):
        bpy.data.lights.remove(l)
    for cm in list(bpy.data.cameras):
        bpy.data.cameras.remove(cm)
    return sc


def render_scena(mesh):
    sc = nuova_scena_render()
    mondo(sc, "#C9D6E8", 0.45)
    # pareti: mattoni sotto (zona 3), grondaia sopra (zona 4)
    oggetto(mesh["parete-mattoni"], T((0, 0, -8)))
    oggetto(mesh["parete-grondaia"], T((0, 0, 8)))
    # Otto in presa sinistra sul muro, con il suo controluce turchese tutto per sé
    cp = collezione("polpo")
    px, pz, kp = -0.7, 4.2, 1.5     # il polpo è ingrandito x1,5 per leggerlo bene sul telefono
    py = -1.3
    oggetto(mesh["polpo_presa_sx"], T((px, py, pz)) @ Sc(kp, kp, kp), col=cp)
    # ostacoli
    oggetto(mesh["spugna_strizza"], T((2.75, -0.5, 8.3)) @ Sc(1.3, 1.3, 1.3))
    oggetto(mesh["goccia"], T((2.75, -0.6, 7.7)) @ Sc(2.0, 2.0, 2.0))        # goccia strizzata
    oggetto(mesh["ugello"], T((-3.3, 0.0, 1.0)) @ Sc(1.3, 1.3, 1.3))      # sotto il davanzale
    oggetto(mesh["cartello"], T((2.7, -0.1, 4.1)) @ Sc(1.3, 1.3, 1.3))
    oggetto(mesh["gabbiano_picchiata"], T((2.3, -1.6, 13.6)) @ Rz(-35) @ Ry(38) @ Sc(1.5, 1.5, 1.5))
    # oggetti da raccogliere (ingranditi x1,8 per leggerli sul telefono)
    k = 1.8
    for x, z in ((-2.9, 7.0), (-2.3, 7.7), (-1.7, 8.4)):
        oggetto(mesh["conchiglia"], T((x, -0.5, z)) @ Rz(-10) @ Sc(2 * k, 2 * k, 2 * k))
    oggetto(mesh["stella"], T((1.2, -0.5, 7.6)) @ Rz(-15) @ Sc(1.4 * k, 1.4 * k, 1.4 * k))
    oggetto(mesh["perla"], T((1.0, -0.42, 2.0)) @ Rz(-15) @ Sc(1.5 * k, 1.5 * k, 1.5 * k))   # appoggiata sul davanzale
    oggetto(mesh["goccia"], T((-0.4, -0.6, 9.6)) @ Sc(k, k, k))
    oggetto(mesh["goccia"], T((-3.2, -0.6, 5.6)) @ Sc(k, k, k))
    # righello laterale con la tacca del record
    leg = materiale("righello", "crema", rough=0.6)
    tac = materiale("righello_tacche", "ombra", rough=0.6)
    rec = materiale("righello_record", "corallo", rough=0.5, emis=0.3)
    c = Costruttore()
    vs, fs = scatola(0.4, 0.08, 16.4)
    c.aggiungi(vs, fs, leg, M=T((-4.3, -1.8, 8)))
    for k2 in range(33):
        z = k2 * 0.5
        vs, fs = scatola(0.18 if k2 % 2 == 0 else 0.1, 0.02, 0.04)
        c.aggiungi(vs, fs, tac, M=T((-4.3 + 0.2 - (0.09 if k2 % 2 == 0 else 0.05), -1.85, z)))
    vs, fs = prisma([(0, 0), (0.35, 0.16), (0.35, -0.16)], 0.06)
    c.aggiungi(vs, fs, rec, M=T((-4.1, -1.86, 12.0)))
    vs, fs = scatola(0.4, 0.03, 0.06)
    c.aggiungi(vs, fs, rec, M=T((-4.3, -1.85, 12.0)))
    oggetto(c.mesh("righello"))
    # luce morbida dall'alto a destra + controluce turchese solo sul polpo
    luce("SUN", "sole", 3.0, "#FFF4E0", direzione=(-0.45, 0.6, -0.65), ang=12)
    luce("SUN", "riempimento", 0.6, "#DDE8FF", direzione=(0.5, 0.8, -0.2), ang=30)
    rim = luce("AREA", "controluce_turchese", 400, "#2EC4B6", pos=(px - 2.6, py + 0.7, pz + 2.6), size=1.5)
    rim.rotation_euler = (Vector((px, py, pz + 1.3)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    rim.light_linking.receiver_collection = cp
    rim2 = luce("AREA", "controluce_turchese_2", 280, "#2EC4B6", pos=(px + 2.6, py + 0.7, pz + 2.2), size=1.5)
    rim2.rotation_euler = (Vector((px, py, pz + 1.3)) - rim2.location).to_track_quat("-Z", "Y").to_euler()
    rim2.light_linking.receiver_collection = cp
    camera(sc, (0, -40, 8), (90, 0, 0), 16)
    rendi(sc, os.path.join(USCITA, "scena.png"), 720, 1280)


# ---------------------------------------------------------------------------
# Esportazione glTF (.glb)
# ---------------------------------------------------------------------------
def pulisci_oggetti():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for a in list(bpy.data.armatures):
        bpy.data.armatures.remove(a)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for me in list(bpy.data.meshes):          # così i nomi nei .glb restano puliti (niente ".001")
        bpy.data.meshes.remove(me)


def esporta(oggetti, nome, anima=False):
    for ob in bpy.context.scene.objects:
        ob.select_set(False)
    for ob in oggetti:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    percorso = os.path.join(USCITA, nome + ".glb")
    bpy.ops.export_scene.gltf(filepath=percorso, export_format="GLB", use_selection=True,
                              export_apply=False, export_yup=True, export_animations=anima,
                              export_morph=True, export_skins=True, export_materials="EXPORT")
    tri = sum(len(p.vertices) - 2 for ob in oggetti if ob.type == "MESH" for p in ob.data.polygons)
    print("esportato %s.glb  (%d triangoli)" % (nome, tri))
    return tri


def con_shape_key(nome, base, pose):
    """Oggetto alla scala in metri con le pose come shape key."""
    me = base.mesh(nome)
    me.transform(Matrix.Scale(S, 4))
    ob = oggetto(me, nome=nome)
    if pose:
        ob.shape_key_add(name="Base", from_mix=False)
        for np, cp in pose.items():
            assert len(cp.v) == len(base.v), np
            k = ob.shape_key_add(name=np, from_mix=False)
            k.value = 0.0          # peso iniziale 0: nel motore si parte dalla posa neutra
            for i, p in enumerate(cp.v):
                k.data[i].co = Vector(p) * S
    return ob


def esporta_polpo(c, info, pose):
    """Polpo con armatura: osso «corpo» + catene di 4 ossa per ciascuno degli 8 tentacoli."""
    ob = con_shape_key("protagonista", c, pose)
    arm = bpy.data.armatures.new("rig_polpo")
    ar = oggetto(arm, nome="rig_polpo")
    bpy.context.view_layer.objects.active = ar
    bpy.ops.object.mode_set(mode="EDIT")
    corpo = arm.edit_bones.new("corpo")
    zmin = min(p[2] for p in c.v)  # già 0 dopo appoggia
    hbase = info["base"]
    corpo.head = Vector((0, 0, hbase)) * S
    corpo.tail = Vector((0, 0, hbase + 1.0)) * S
    for nome, pts in info["percorsi"]:
        padre = corpo
        for b in range(4):
            eb = arm.edit_bones.new("%s_%d" % (nome, b))
            eb.head = pts[2 * b] * S
            eb.tail = pts[2 * b + 2] * S
            eb.parent = padre
            eb.use_connect = b > 0
            padre = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    # gruppi di vertici (pesi rigidi: ogni vertice segue un solo osso)
    gruppi = {}
    for i, g in enumerate(c.g):
        gruppi.setdefault(g, []).append(i)
    for g, idx in gruppi.items():
        vg = ob.vertex_groups.new(name=g)
        vg.add(idx, 1.0, "REPLACE")
    ob.parent = ar
    mod = ob.modifiers.new("Armatura", "ARMATURE")
    mod.object = ar
    return esporta([ar, ob], "protagonista")


def esporta_rotante(c, nome):
    """Oggetto da raccogliere con l'animazione di rotazione su se stesso (24 fotogrammi)."""
    ob = con_shape_key(nome, c, None)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    ob.rotation_euler = (0, 0, 0)
    ob.keyframe_insert("rotation_euler", index=2, frame=0)
    ob.rotation_euler = (0, 0, 2 * math.pi)
    ob.keyframe_insert("rotation_euler", index=2, frame=24)
    if ob.animation_data and ob.animation_data.action:
        ob.animation_data.action.name = nome + "_ruota"
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 0, 24
    return esporta([ob], nome, anima=True)


# ---------------------------------------------------------------------------
# Programma principale
# ---------------------------------------------------------------------------
def main():
    sc = nuova_scena()

    # --- costruzione (in unità di gioco)
    pose_polpo = {}
    for nome in POSE_POLPO:
        cst, inf = polpo(nome)
        zmin = min(p[2] for p in cst.v)
        cst.appoggia()
        inf["base"] = -zmin
        for i, (n, pts) in enumerate(inf["percorsi"]):
            inf["percorsi"][i] = (n, [p - Vector((0, 0, zmin)) for p in pts])
        pose_polpo[nome] = (cst, inf)
    modelli = {
        "spugna": spugna(), "ugello": ugello(), "cartello": cartello(), "gabbiano": gabbiano(),
        "conchiglia": conchiglia(), "stella": stella(), "perla": perla(), "goccia": goccia(),
        "parete-vetro": parete_vetro(), "parete-piastrelle": parete_piastrelle(),
        "parete-mattoni": parete_mattoni(), "parete-grondaia": parete_grondaia(),
        "parete-tetto": parete_tetto(),
    }
    pose_extra = {
        "spugna_strizza": spugna("strizza"),
        "gabbiano_picchiata": gabbiano("picchiata"),
        "gabbiano_spennacchiato": gabbiano("spennacchiato"),
    }

    # --- mesh per i render
    mesh = {n: c.mesh(n) for n, c in modelli.items()}
    mesh.update({n: c.mesh(n) for n, c in pose_extra.items()})
    mesh["protagonista"] = pose_polpo["neutra"][0].mesh("protagonista")
    for n, (c, _) in pose_polpo.items():
        mesh["polpo_" + n] = c.mesh("polpo_" + n)

    render_modelli(mesh)
    render_scena(mesh)

    # --- esportazione in metri
    pulisci_oggetti()
    sc = bpy.context.scene
    report = {}
    cn, info = pose_polpo["neutra"]
    report["protagonista"] = esporta_polpo(cn, info, {n: c for n, (c, _) in pose_polpo.items() if n != "neutra"})
    pulisci_oggetti()
    report["gabbiano"] = esporta([con_shape_key("gabbiano", modelli["gabbiano"], {
        "picchiata": pose_extra["gabbiano_picchiata"], "spennacchiato": pose_extra["gabbiano_spennacchiato"]})], "gabbiano")
    pulisci_oggetti()
    report["spugna"] = esporta([con_shape_key("spugna", modelli["spugna"], {"strizza": pose_extra["spugna_strizza"]})], "spugna")
    for n in ("ugello", "cartello", "parete-vetro", "parete-piastrelle", "parete-mattoni",
              "parete-grondaia", "parete-tetto"):
        pulisci_oggetti()
        report[n] = esporta([con_shape_key(n, modelli[n], None)], n)
    for n in ("conchiglia", "stella", "perla", "goccia"):
        pulisci_oggetti()
        report[n] = esporta_rotante(modelli[n], n)
    print("TRIANGOLI:", report)


if __name__ == "__main__":
    main()
