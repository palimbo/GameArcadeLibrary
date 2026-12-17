# Zefira, the planet of the floating islands (the fifth world of Approdo su Vesper), modelled in Blender:
#   ray      the sky ray: a flat body with a long tail, eyes and glowing stripes (origin at the middle, head along +z)
#   rayW     one of its wings, the right one (origin at the hinge, wing along +x): the game mirrors it and flaps it
#   puffer   the "soffione": a floating ball of fluffy spines with one eye and a blowing snout along +z
#   anchor   a sky anchor: a carved standing stone with a ring and runes (white runes: the game lights them)
#   vent     a wind vent: a ring of stones around a grate (white core: the game makes it glow)
#   sailT    a sail tree: a thin trunk with big sail-like leaves (white leaves: tinted by the game)
#   windF    a clump of pinwheel flowers
#   skyRk    a small floating rock: grassy top, a cone of rock underneath, hanging roots (white rock: tinted by the game)
#   velB     the Velara, the queen of the winds: a giant sky manta, body and head (origin at the middle, head along +z)
#   velW     its right wing (origin at the hinge, along +x), mirrored and flapped by the game
#   velC     its heart, a crystal under the belly (white: coloured and lit by the game)
#   velL     a lantern at the tip of a wing (white: coloured and lit by the game)
# Usage: python3 sky.py [names...] [preview]   (no names = all of them)
import sys, json, math, random
import os
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *
from mathutils import Matrix, Vector

D = OUT
ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
PREVIEW = 'preview' in sys.argv
ARGS = [a for a in sys.argv[1:] if a != 'preview']
def want(n): return not ARGS or n in ARGS
def keep(o): o["keep"] = True; return o

def rigid(name, target, ao=0.4, prev=None):
    """One rigid piece ("obj" bone), placed by the game as it is."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'sk_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def wing(name, span, chord, thick, m, edge=None, tipm=None, seg=10):
    """A flat wing from the hinge (x = 0) to the tip (x = span): a swept leaf shape, thick at the root."""
    import bmesh
    bm = bmesh.new(); top, bot = [], []
    n = seg
    for i in range(n + 1):
        t = i / n; x = span * t
        c = chord * (1 - t * 0.82) * (1 - 0.15 * t * t); sweep = -t * t * chord * 0.9
        zf, zb = sweep + c * 0.45, sweep - c * 0.55; th = thick * (1 - t * 0.85)
        y = math.sin(t * math.pi * 0.5) * span * 0.06
        top.append((bm.verts.new((x, y + th, zf)), bm.verts.new((x, y + th * 1.2, (zf + zb) / 2)), bm.verts.new((x, y + th * 0.6, zb))))
        bot.append((bm.verts.new((x, y - th * 0.3, zf)), bm.verts.new((x, y - th * 0.8, (zf + zb) / 2)), bm.verts.new((x, y - th * 0.2, zb))))
    for i in range(n):
        for j in range(2):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
        bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]))
        bm.faces.new((top[i][2], top[i + 1][2], bot[i + 1][2], bot[i][2]))
    bm.faces.new((top[0][0], top[0][1], top[0][2], bot[0][2], bot[0][1], bot[0][0]))
    bm.faces.new((bot[n][0], bot[n][1], bot[n][2], top[n][2], top[n][1], top[n][0]))
    o = from_bm(name, bm, m)
    return o

# =====================================================================
# the sky ray
def ray_mats():
    return (mat('ryB', '#4a6aa8', rough=0.4), mat('ryU', '#d8e0f0', rough=0.5), mat('ryS', '#80f0ff', emit=1.6), mat('ryE', '#ffe070', emit=2.0), mat('ryD', '#283a68', rough=0.5))
if want('ray'):
    reset(); B_, U_, S_, E_, D_ = ray_mats()
    smooth(ellipsoid('body', (0, 0, 0.05), (0.62, 0.22, 0.95), B_, seg=16, rings=9), 180)
    smooth(ellipsoid('belly', (0, -0.08, 0.1), (0.52, 0.14, 0.8), U_, seg=14, rings=7), 180)
    smooth(ellipsoid('head', (0, 0.04, 0.85), (0.38, 0.16, 0.3), B_, seg=12, rings=7), 180)
    for s in (-1, 1):
        smooth(cyl('horn%d' % s, (0.22 * s, 0.02, 1.05), (0.3 * s, 0.0, 1.45), 0.07, 0.02, D_, seg=6), 180)
        smooth(ellipsoid('eye%d' % s, (0.27 * s, 0.12, 0.9), (0.08, 0.08, 0.08), E_, seg=8, rings=5), 180)
        for k in range(3): smooth(ellipsoid('st%d%d' % (s, k), (0.28 * s, 0.17, 0.35 - k * 0.3), (0.16, 0.03, 0.05), S_, seg=6, rings=3), 180)
    smooth(tube('tail', [(0, 0, -0.8), (0, 0.05, -1.5), (0, 0.15, -2.2), (0, 0.3, -2.8)], [0.12, 0.07, 0.04, 0.015], D_, sides=6, sub=3), 180)
    smooth(ellipsoid('tip', (0, 0.3, -2.8), (0.12, 0.03, 0.14), S_, seg=6, rings=4), 180)
    for k in range(4): smooth(ellipsoid('sp%d' % k, (0, 0.19, 0.4 - k * 0.3), (0.05, 0.06, 0.1), S_, seg=6, rings=3), 180)
    rigid('ray', 900, ao=0.3, prev={'dist': 4, 'target': (0, 0, 0)})
if want('rayW'):
    reset(); B_, U_, S_, E_, D_ = ray_mats()
    smooth(wing('w', 1.7, 1.3, 0.1, B_), 50)
    for k in range(3):
        x = 0.35 + k * 0.42
        smooth(ellipsoid('ln%d' % k, (x, 0.13 + x * 0.04, -0.05 - x * x * 0.25), (0.14, 0.02, 0.05), S_, seg=6, rings=3), 180)
    rigid('rayW', 400, ao=0.2, prev={'dist': 3, 'target': (0.8, 0, 0)})

# =====================================================================
# the puffer ("soffione")
if want('puffer'):
    reset(); C_ = mat('pfC', '#c8a8e0', rough=0.5); F_ = mat('pfF', '#ffffff', emit=0.4); S_ = mat('pfS', '#8a6aa8', rough=0.5); E_ = mat('pfE', '#ff60a0', emit=1.8); P_ = mat('pfP', '#1a1020')
    smooth(displace(ellipsoid('core', (0, 0, 0), (0.55, 0.55, 0.55), C_, seg=14, rings=9), 0.03, 0.2, 2), 180)
    smooth(lathe('snout', [(0.22, 0.0), (0.2, 0.25), (0.15, 0.42), (0.2, 0.5), (0.12, 0.52)], S_, seg=10, c=(0, 0, 0.42), axis='Y'), 180)
    xform(OBJS[-1], rot=(math.pi / 2, 0, 0), pivot=(0, 0, 0.42))
    smooth(ellipsoid('eye', (0, 0.28, 0.42), (0.17, 0.15, 0.1), E_, seg=10, rings=6), 180)
    smooth(ellipsoid('pup', (0, 0.28, 0.51), (0.06, 0.1, 0.03), P_, seg=6, rings=4), 180)
    rnd = random.Random(5)
    for k in range(26):
        u = (k + 0.5) / 26; th = math.acos(1 - 2 * u); ph = k * 2.39996
        d = Vector((math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)))
        if d.z > 0.6: continue
        L = rnd.uniform(0.9, 1.15)
        smooth(cyl('sp%d' % k, tuple(d * 0.45), tuple(d * L), 0.035, 0.01, S_, seg=4), 0)
        smooth(ellipsoid('fz%d' % k, tuple(d * (L + 0.08)), (0.13, 0.13, 0.13), F_, seg=6, rings=4), 180)
    rigid('puffer', 1100, ao=0.3, prev={'dist': 3.6, 'target': (0, 0, 0)})

# =====================================================================
# the anchor and the vent
if want('anchor'):
    reset(); S_ = mat('anS', '#a8a0b8', rough=0.7); D_ = mat('anD', '#6a6478', rough=0.8); W_ = mat('anW', '#ffffff', emit=1.0); M_ = mat('anM', '#5a8a4a', rough=0.7)
    smooth(displace(box('base', (0, 0.25, 0), (1.9, 0.5, 1.9), D_, bevel=0.08), 0.04, 0.3, 3), 40)
    o = box('stone', (0, 2.0, 0), (0.95, 3.2, 0.75), S_, bevel=0.1, taper=(0.65, 0.65)); smooth(displace(o, 0.04, 0.4, 5), 40)
    smooth(cyl('top', (0, 3.6, 0), (0, 4.3, 0), 0.32, 0.0, S_, seg=6), 0)
    keep(smooth(torus('ring', (0, 3.0, 0), 0.75, 0.08, D_, seg=18, rseg=5, axis='Z'), 180))
    for s in (-1, 1):
        for k in range(4): smooth(box('rn%d%d' % (s, k), (0, 0.9 + k * 0.6, 0.38 * s), (0.3 - k * 0.04, 0.12, 0.04), W_), 0)
    for k in range(5):
        a = k * 1.25
        smooth(ellipsoid('ms%d' % k, (math.cos(a) * 0.85, 0.52, math.sin(a) * 0.85), (0.3, 0.08, 0.25), M_, seg=8, rings=4), 180)
    smooth(ellipsoid('gem', (0, 3.0, 0), (0.22, 0.3, 0.22), W_, seg=8, rings=6), 0)
    rigid('anchor', 900, ao=0.45, prev={'dist': 7, 'target': (0, 2, 0)})
if want('vent'):
    reset(); S_ = mat('vnS', '#a8a0b8', rough=0.7); D_ = mat('vnD', '#4a4658', rough=0.8); W_ = mat('vnW', '#ffffff', emit=1.2); C_ = mat('vnC', '#80e0ff', emit=0.8)
    smooth(lathe('rim', [(1.6, -0.2), (1.75, 0.15), (1.55, 0.3), (1.2, 0.25), (1.1, 0.0)], D_, seg=20), 40)
    smooth(lathe('core', [(0.0, 0.02), (1.1, 0.02)], W_, seg=20), 0)
    for k in range(6):
        a = k * math.pi / 3
        smooth(box('bar%d' % k, (math.cos(a) * 0.55, 0.12, math.sin(a) * 0.55), (1.05, 0.08, 0.12), D_), 0); xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.55, 0.12, math.sin(a) * 0.55))
    for k in range(5):
        a = k * 1.2566 + 0.3; h = 0.9 + (k % 2) * 0.5
        o = box('st%d' % k, (math.cos(a) * 1.95, h / 2 - 0.1, math.sin(a) * 1.95), (0.42, h, 0.36), S_, bevel=0.05, taper=(0.7, 0.7)); smooth(displace(o, 0.03, 0.3, k), 40)
        smooth(box('gl%d' % k, (math.cos(a) * 1.73, h * 0.6, math.sin(a) * 1.73), (0.18, 0.08, 0.03), C_), 0); xform(OBJS[-1], rot=(0, -a + math.pi / 2, 0), pivot=(math.cos(a) * 1.73, h * 0.6, math.sin(a) * 1.73))
    rigid('vent', 800, ao=0.4, prev={'dist': 6, 'target': (0, 0.3, 0)})

# =====================================================================
# scenery
if want('sailT'):
    reset(); B_ = mat('stB', '#7a6a5a', rough=0.7); W_ = mat('stW', '#ffffff', emit=0.25, rough=0.5); M_ = mat('stM', '#ff00ff', emit=0.25, rough=0.6)
    smooth(tube('trunk', [(0, -0.3, 0), (0.15, 1.2, 0), (-0.1, 2.6, 0.1), (0.1, 3.8, 0)], [0.22, 0.16, 0.12, 0.08], B_, sides=6, sub=3), 120)
    for k in range(5):
        a = k * 1.2566 + 0.2; y = 2.6 + k * 0.25
        tip = (math.cos(a) * 1.6, y + 0.9, math.sin(a) * 1.6)
        smooth(tube('br%d' % k, [(0, y, 0), (math.cos(a) * 0.6, y + 0.4, math.sin(a) * 0.6), tip], [0.06, 0.04, 0.02], B_, sides=4, sub=2), 120)
        o = ellipsoid('sail%d' % k, (math.cos(a) * 1.1, y - 0.1, math.sin(a) * 1.1), (0.42, 1.05, 0.06), W_ if k % 2 else M_, seg=8, rings=7)
        xform(o, rot=(0.25, -a + math.pi / 2, 0.15), pivot=(math.cos(a) * 1.0, y + 0.2, math.sin(a) * 1.0)); smooth(o, 180)
    rigid('sailT', 700, ao=0.08, prev={'dist': 8, 'target': (0, 2.5, 0)})
if want('windF'):
    reset(); G_ = mat('wfG', '#5a8a4a', rough=0.6); P_ = mat('wfP', '#ffb0d8', emit=0.5); Y_ = mat('wfY', '#fff080', emit=1.2)
    for k, (x, z, h) in enumerate([(0, 0, 0.7), (0.3, 0.2, 0.5), (-0.25, 0.25, 0.55), (0.1, -0.3, 0.6)]):
        smooth(tube('s%d' % k, [(x, 0, z), (x + 0.03, h * 0.5, z), (x, h, z)], [0.02, 0.018, 0.015], G_, sides=4, sub=1), 60)
        for j in range(4):
            a = j * math.pi / 2 + k
            smooth(box('pt%d%d' % (k, j), (x + math.cos(a) * 0.09, h, z + math.sin(a) * 0.09), (0.16, 0.02, 0.07), P_), 0); xform(OBJS[-1], rot=(0.5, -a, 0), pivot=(x + math.cos(a) * 0.09, h, z + math.sin(a) * 0.09))
        smooth(ellipsoid('c%d' % k, (x, h + 0.01, z), (0.035, 0.035, 0.035), Y_, seg=5, rings=3), 180)
    rigid('windF', 300, ao=0.2, prev={'dist': 2, 'target': (0, 0.4, 0)})
if want('skyRk'):
    reset(); W_ = mat('srW', '#ffffff', rough=0.8); G_ = mat('srG', '#6a9a4a', rough=0.7); R_ = mat('srR', '#6a5a44', rough=0.8)
    o = lathe('cone', [(0.0, -3.2), (0.5, -2.4), (1.2, -1.2), (1.9, -0.35), (2.1, 0.0)], W_, seg=12); smooth(displace(o, 0.25, 0.7, 4), 40)
    o = lathe('top', [(2.15, -0.05), (2.1, 0.12), (1.4, 0.2), (0.0, 0.22)], G_, seg=12); smooth(displace(o, 0.06, 0.5, 6), 60)
    for k in range(5):
        a = k * 1.2566 + 0.4; r = 1.4 + (k % 2) * 0.4
        smooth(tube('rt%d' % k, [(math.cos(a) * r, -0.6, math.sin(a) * r), (math.cos(a) * r * 1.05, -1.6, math.sin(a) * r * 1.05), (math.cos(a) * r * 0.95, -2.6 - k * 0.15, math.sin(a) * r * 0.95)], [0.07, 0.05, 0.015], R_, sides=4, sub=2), 120)
    rigid('skyRk', 500, ao=0.4, prev={'dist': 9, 'target': (0, -1, 0)})

# =====================================================================
# the Velara, queen of the winds
def vel_mats():
    return (mat('veB', '#3a4a8a', rough=0.35), mat('veU', '#e0e8f8', rough=0.4), mat('veS', '#80f0ff', emit=1.8), mat('veE', '#ffd040', emit=2.4),
            mat('veD', '#1e2850', rough=0.5), mat('veG', '#c0a0ff', emit=0.6))
if want('velB'):
    reset(); B_, U_, S_, E_, D_, G_ = vel_mats()
    b = ellipsoid('body', (0, 0, 0), (2.6, 0.9, 4.0), B_, seg=24, rings=12); smooth(displace(b, 0.06, 0.9, 2), 180)
    smooth(ellipsoid('belly', (0, -0.35, 0.2), (2.2, 0.6, 3.4), U_, seg=20, rings=9), 180)
    smooth(ellipsoid('head', (0, 0.15, 3.6), (1.7, 0.7, 1.4), B_, seg=18, rings=9), 180)
    smooth(ellipsoid('crest', (0, 0.95, 0.6), (0.35, 0.6, 2.6), D_, seg=12, rings=8), 180)
    for k in range(6): smooth(cyl('fin%d' % k, (0, 1.0, 2.2 - k * 0.8), (0, 1.9 - k * 0.12, 1.8 - k * 0.8), 0.18, 0.02, D_, seg=5), 0)
    for s in (-1, 1):
        smooth(tube('cephal%d' % s, [(1.0 * s, 0.0, 4.4), (1.4 * s, -0.1, 5.3), (1.2 * s, -0.4, 6.0)], [0.35, 0.25, 0.1], D_, sides=7, sub=3), 180)
        smooth(ellipsoid('eye%d' % s, (1.15 * s, 0.45, 4.0), (0.3, 0.28, 0.3), E_, seg=12, rings=8), 180)
        smooth(ellipsoid('pup%d' % s, (1.3 * s, 0.47, 4.15), (0.08, 0.2, 0.08), mat('veP', '#120c04'), seg=6, rings=4), 180)
        for k in range(5): smooth(ellipsoid('st%d%d' % (s, k), (1.4 * s, 0.7, 2.0 - k * 0.9), (0.5, 0.07, 0.14), S_, seg=6, rings=3), 180)
        for k in range(4): smooth(ellipsoid('gill%d%d' % (s, k), (0.9 * s - k * 0.08 * s, -0.75, 2.4 - k * 0.4), (0.4, 0.04, 0.06), G_, seg=6, rings=3), 180)
    smooth(tube('tail', [(0, 0.1, -3.6), (0, 0.3, -5.5), (0, 0.6, -7.6), (0, 1.1, -9.5)], [0.6, 0.35, 0.18, 0.05], D_, sides=8, sub=3), 180)
    for k in range(5): smooth(ellipsoid('ts%d' % k, (0, 0.45 + k * 0.12, -4.2 - k * 1.1), (0.12, 0.1, 0.3), S_, seg=6, rings=4), 180)
    keep(smooth(torus('sock', (0, -0.95, 0.4), 0.85, 0.2, D_, seg=18, rseg=6), 180))
    rigid('velB', 4000, ao=0.5, prev={'dist': 18, 'target': (0, 0, 0)})
if want('velW'):
    reset(); B_, U_, S_, E_, D_, G_ = vel_mats()
    smooth(wing('w', 9.0, 6.5, 0.55, B_, seg=14), 50)
    for k in range(5):
        x = 1.6 + k * 1.5; t = x / 9.0
        smooth(ellipsoid('ln%d' % k, (x, 0.6 * (1 - t * 0.85) + math.sin(t * math.pi * 0.5) * 0.54 + 0.05, -t * t * 6.5 * 0.9 + 0.2), (0.55, 0.05, 0.12), S_, seg=6, rings=3), 180)
    for k in range(3): smooth(tube('bone%d' % k, [(0.3, 0.3, 0.5 - k * 1.2), (4.0, 0.45, -0.5 - k * 1.0), (8.4, 0.5, -5.0 - k * 0.3)], [0.18, 0.1, 0.03], D_, sides=5, sub=3), 180)
    rigid('velW', 1600, ao=0.3, prev={'dist': 16, 'target': (4.5, 0, -2)})
if want('velC'):
    reset(); W_ = mat('vcW', '#ffffff', emit=1.2); R_ = mat('vcR', '#8a90b8', rough=0.4)
    o = ellipsoid('c', (0, 0, 0), (0.6, 0.75, 0.6), W_, seg=6, rings=4); smooth(o, 0)
    for k in range(6):
        a = k * math.pi / 3
        smooth(cyl('sh%d' % k, (math.cos(a) * 0.3, 0, math.sin(a) * 0.3), (math.cos(a) * 0.75, -0.35, math.sin(a) * 0.75), 0.12, 0.0, W_, seg=4), 0)
    keep(smooth(torus('r', (0, 0.25, 0), 0.62, 0.07, R_, seg=14, rseg=4), 180))
    rigid('velC', 400, ao=0.15, prev={'dist': 3, 'target': (0, 0, 0)})
if want('velL'):
    reset(); W_ = mat('vlW', '#ffffff', emit=1.2); R_ = mat('vlR', '#1e2850', rough=0.5)
    smooth(ellipsoid('g', (0, 0, 0), (0.55, 0.45, 0.55), W_, seg=10, rings=7), 180)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        smooth(ellipsoid('lf%d' % k, (math.cos(a) * 0.45, -0.1, math.sin(a) * 0.45), (0.3, 0.12, 0.18), R_, seg=6, rings=4), 180); xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.45, -0.1, math.sin(a) * 0.45))
    rigid('velL', 300, ao=0.2, prev={'dist': 3, 'target': (0, 0, 0)})
