# Limora, the planet of the swamps (the fourth world of Approdo su Vesper), modelled in Blender:
#   plantH   the head of the carnivorous plant: two jaws with teeth and a glowing throat (origin at the stem, mouth along +z)
#   plantS   one segment of its stem (the game strings them along a curve out of the mud)
#   toad     the spitting toad: squat body, throat sac, big eyes (rigid: the game squashes and tilts it to hop)
#   bulb     a miasma bulb: a pulsing sac on roots, with vents (white parts: tinted by the game)
#   pod      an air pod: a stalk with a clear bubble of breathable air (white: the game colours it)
#   deadT    a dead swamp tree, twisted, with hanging moss (white trunk tinted by the game, magenta moss)
#   reeds    a clump of reeds with seed heads
#   lily     a floating leaf with a glowing flower
#   spore    a cluster of spore mushrooms (white caps tinted by the game, glowing dots)
#   log      a rotten log, half sunk
#   gorH     the Gorgo, lord of the mud: head and shoulders out of the mud (origin at the mud line, snout along +z)
#   gorJ     its lower jaw, hinged at the back (origin at the hinge)
#   gorS     a gas sac on its back (white: the game colours it and makes it glow)
# Usage: python3 swamp.py [names...] [preview]   (no names = all of them)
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
POSE = json.load(open(os.path.join(QUI, 'ossa.json')))
def want(n): return not ARGS or n in ARGS
def keep(o): o["keep"] = True; return o

def Mx(M): return Matrix([M[0:4], M[4:8], M[8:12], M[12:16]]).transposed()
def bake(o):
    if not o.modifiers: return o
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    return o
def place(o, M):
    bake(o); o.data.transform(Mx(M))
    if Mx(M).determinant() < 0: o.data.flip_normals()
    return o
def seg_of(M, a=(0, 0, 0), b=(0, 0.3, 0)):
    m = Mx(M); return [tuple(m @ Vector(a)), tuple(m @ Vector(b))]

def rigid(name, target, ao=0.4, prev=None):
    """One rigid piece ("obj" bone), placed by the game as it is."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'sw_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

# =====================================================================
# the carnivorous plant
def plant_mats():
    return (mat('plG', '#3a7a3a', rough=0.5), mat('plR', '#a8283a', rough=0.4), mat('plT', '#f0ead0'), mat('plE', '#d8ff40', emit=1.8), mat('plD', '#1e4a22', rough=0.6))
if want('plantH'):
    reset(); G_, R_, T_, E_, D_ = plant_mats()
    for s in (-1, 1):
        # a jaw: half a pod, open upward/downward, teeth along the rim
        j = ellipsoid('jaw%d' % s, (0, 0.18 * s, 0.55), (0.42, 0.2, 0.55), G_, seg=14, rings=8); xform(j, rot=(-0.35 * s, 0, 0), pivot=(0, 0, 0.05)); smooth(displace(j, 0.02, 0.2, 3 + s), 180)
        smooth(ellipsoid('in%d' % s, (0, 0.1 * s, 0.55), (0.36, 0.08, 0.48), R_, seg=12, rings=6), 180); xform(OBJS[-1], rot=(-0.35 * s, 0, 0), pivot=(0, 0, 0.05))
        for k in range(7):
            a = -1.2 + k * 0.4; x = math.sin(a) * 0.38; z = 0.55 + math.cos(a) * 0.46
            t = cyl('t%d%d' % (s, k), (x, 0.04 * s, z), (x * 0.96, -0.14 * s, z), 0.04, 0.0, T_, seg=4); xform(t, rot=(-0.35 * s, 0, 0), pivot=(0, 0, 0.05)); smooth(t, 0)
        for k in range(3):
            sp = cyl('sp%d%d' % (s, k), (0, 0.34 * s, 0.3 + k * 0.25), (0, 0.55 * s, 0.25 + k * 0.25), 0.05, 0.0, D_, seg=4); xform(sp, rot=(-0.35 * s, 0, 0), pivot=(0, 0, 0.05)); smooth(sp, 0)
    smooth(ellipsoid('throat', (0, 0, 0.25), (0.16, 0.16, 0.12), E_, seg=8, rings=5), 180)
    smooth(ellipsoid('base', (0, 0, 0.0), (0.26, 0.26, 0.22), D_, seg=10, rings=6), 180)
    for k in range(4):
        a = k * 1.57 + 0.4
        smooth(skin('lf%d' % k, [(0, 0, -0.05), (math.cos(a) * 0.35, math.sin(a) * 0.35, -0.2), (math.cos(a) * 0.55, math.sin(a) * 0.55, -0.45)], [(0, 1), (1, 2)], [(0.12, 0.015), (0.16, 0.015), (0.03, 0.01)], G_, subsurf=1), 180)
    rigid('plantH', 900, ao=0.3, prev={'dist': 2.6, 'target': (0, 0, 0.4)})
if want('plantS'):
    reset(); G_, R_, T_, E_, D_ = plant_mats()
    smooth(cyl('st', (0, 0, -0.5), (0, 0, 0.5), 0.17, 0.15, D_, seg=8), 180)
    for k in range(2): smooth(cyl('th%d' % k, (0, 0.12, -0.2 + k * 0.4), (0, 0.3, -0.25 + k * 0.4), 0.05, 0.0, G_, seg=4), 0)
    rigid('plantS', 200, ao=0.2, prev={'dist': 2, 'target': (0, 0, 0)})

# =====================================================================
# the toad
if want('toad'):
    reset()
    sk = mat('tdS', '#6a8a2a', rough=0.45); bl = mat('tdB', '#d8d090', rough=0.5); sp = mat('tdP', '#c8ff30', emit=1.2); ey = mat('tdE', '#ffb020', emit=1.6); pu = mat('tdU', '#1a1a10'); wa = mat('tdW', '#4a6020', rough=0.6)
    b = ellipsoid('body', (0, 0.45, 0), (0.55, 0.38, 0.6), sk, seg=14, rings=9); smooth(displace(b, 0.03, 0.15, 4), 180)
    smooth(ellipsoid('belly', (0, 0.32, 0.12), (0.45, 0.26, 0.46), bl, seg=12, rings=6), 180)
    smooth(ellipsoid('sac', (0, 0.3, 0.42), (0.28, 0.2, 0.18), sp, seg=10, rings=6), 180)
    smooth(ellipsoid('head', (0, 0.62, 0.38), (0.42, 0.24, 0.34), sk, seg=12, rings=7), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.22 * s, 0.82, 0.42), (0.11, 0.11, 0.11), ey, seg=8, rings=5), 180)
        smooth(ellipsoid('pup%d' % s, (0.25 * s, 0.84, 0.51), (0.04, 0.06, 0.03), pu, seg=6, rings=4), 180)
        smooth(tube('leg%d' % s, [(0.4 * s, 0.4, -0.2), (0.7 * s, 0.35, -0.1), (0.6 * s, 0.08, 0.1), (0.7 * s, 0.02, 0.3)], [0.14, 0.12, 0.08, 0.06], sk, sides=6, sub=2), 180)
        smooth(tube('arm%d' % s, [(0.32 * s, 0.35, 0.3), (0.42 * s, 0.15, 0.45), (0.45 * s, 0.02, 0.55)], [0.08, 0.06, 0.05], sk, sides=5, sub=2), 180)
        for k in range(3): smooth(ellipsoid('wt%d%d' % (s, k), (0.2 * s + k * 0.08 * s, 0.75 - k * 0.04, -0.1 - k * 0.15), (0.07, 0.05, 0.07), wa, seg=6, rings=4), 180)
    for k in range(5): smooth(ellipsoid('spot%d' % k, (math.sin(k * 1.3) * 0.3, 0.78, -0.25 + k * 0.08), (0.05, 0.03, 0.05), sp, seg=6, rings=3), 180)
    rigid('toad', 900, ao=0.35, prev={'dist': 3, 'target': (0, 0.4, 0)})

# =====================================================================
# the miasma bulb and the air pod
if want('bulb'):
    reset(); W_ = mat('bW', '#ffffff', emit=0.6); M_ = mat('bM', '#ff00ff', rough=0.5); V_ = mat('bV', '#d8ff40', emit=1.6)
    o = ellipsoid('sac', (0, 1.4, 0), (1.15, 1.3, 1.15), W_, seg=16, rings=11); smooth(displace(o, 0.08, 0.5, 3), 180)
    for k in range(6):
        a = k * 1.047
        smooth(tube('rt%d' % k, [(math.cos(a) * 0.5, 0.6, math.sin(a) * 0.5), (math.cos(a) * 1.2, 0.2, math.sin(a) * 1.2), (math.cos(a) * 1.8, -0.1, math.sin(a) * 1.8)], [0.22, 0.14, 0.05], M_, sides=6, sub=2), 180)
        smooth(ellipsoid('vein%d' % k, (math.cos(a + 0.5) * 1.0, 1.5, math.sin(a + 0.5) * 1.0), (0.12, 0.7, 0.12), M_, seg=6, rings=5), 180)
    for k in range(3):
        a = k * 2.1
        smooth(lathe('vent%d' % k, [(0.0, 0.0), (0.22, 0.0), (0.26, 0.25), (0.16, 0.38)], M_, seg=10, c=(math.cos(a) * 0.5, 2.45, math.sin(a) * 0.5)), 180)
        smooth(ellipsoid('vg%d' % k, (math.cos(a) * 0.5, 2.78, math.sin(a) * 0.5), (0.13, 0.06, 0.13), V_, seg=8, rings=4), 180)
    rigid('bulb', 1200, ao=0.4, prev={'dist': 6, 'target': (0, 1.3, 0)})
if want('pod'):
    reset(); W_ = mat('pW', '#ffffff', emit=0.8); S_ = mat('pS', '#5a8a4a', rough=0.5); L_ = mat('pL', '#3a6a3a', rough=0.5)
    smooth(tube('stalk', [(0, 0, 0), (0.08, 0.5, 0), (-0.04, 1.0, 0.03), (0, 1.3, 0)], [0.08, 0.07, 0.06, 0.05], S_, sides=6, sub=2), 180)
    for k in range(4):
        a = k * 1.57 + 0.3
        smooth(skin('lf%d' % k, [(0, 0.05, 0), (math.cos(a) * 0.35, 0.2, math.sin(a) * 0.35), (math.cos(a) * 0.6, 0.05, math.sin(a) * 0.6)], [(0, 1), (1, 2)], [(0.1, 0.015), (0.18, 0.015), (0.04, 0.01)], L_, subsurf=1), 180)
    smooth(ellipsoid('bub', (0, 1.75, 0), (0.48, 0.5, 0.48), W_, seg=14, rings=9), 180)
    smooth(lathe('cup', [(0.0, 1.2), (0.2, 1.25), (0.3, 1.4), (0.26, 1.48)], S_, seg=10), 180)
    rigid('pod', 600, ao=0.2, prev={'dist': 3, 'target': (0, 1.1, 0)})

# =====================================================================
# scenery of the swamp
if want('deadT'):
    reset(); W_ = mat('dW', '#ffffff', rough=0.7); M_ = mat('dM', '#ff00ff', rough=0.8)
    smooth(displace(tube('trunk', [(0, -0.5, 0), (0.2, 1.5, 0.1), (-0.2, 3.2, 0), (0.1, 4.6, -0.1), (0.4, 5.6, 0)], [0.45, 0.32, 0.25, 0.18, 0.1], W_, sides=7, sub=3), 0.04, 0.3, 4), 60)
    for k in range(4):
        a = k * 1.7 + 0.3; y = 2.4 + k * 0.8
        p1 = (math.cos(a) * 0.9, y + 0.5, math.sin(a) * 0.9); p2 = (math.cos(a) * 1.8, y + 0.4, math.sin(a) * 1.8)
        smooth(tube('br%d' % k, [(0, y, 0), p1, p2], [0.14, 0.08, 0.03], W_, sides=5, sub=2), 60)
        for j in range(2):
            q = (p1[0] * (0.6 + j * 0.6), y + 0.4, p1[2] * (0.6 + j * 0.6))
            smooth(skin('moss%d%d' % (k, j), [q, (q[0], q[1] - 0.6, q[2]), (q[0] + 0.05, q[1] - 1.2, q[2])], [(0, 1), (1, 2)], [(0.1, 0.02), (0.08, 0.02), (0.02, 0.01)], M_, subsurf=1), 180)
    for k in range(3):
        a = k * 2.1
        smooth(tube('root%d' % k, [(0, 0.3, 0), (math.cos(a) * 0.7, 0.1, math.sin(a) * 0.7), (math.cos(a) * 1.2, -0.4, math.sin(a) * 1.2)], [0.2, 0.12, 0.05], W_, sides=5, sub=2), 60)
    rigid('deadT', 900, ao=0.4, prev={'dist': 10, 'target': (0, 2.8, 0)})
if want('reeds'):
    reset(); G_ = mat('rG', '#5a7a3a', rough=0.6); B_ = mat('rB', '#6a4a2a', rough=0.7)
    rnd = random.Random(3)
    for k in range(9):
        x, z = rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4); h = rnd.uniform(1.2, 2.0); lean = rnd.uniform(-0.25, 0.25)
        smooth(tube('r%d' % k, [(x, 0, z), (x + lean * 0.5, h * 0.6, z), (x + lean, h, z + lean * 0.3)], [0.03, 0.025, 0.01], G_, sides=4, sub=1), 60)
        if k % 2 == 0: smooth(ellipsoid('h%d' % k, (x + lean * 0.8, h * 0.85, z + lean * 0.2), (0.05, 0.16, 0.05), B_, seg=6, rings=4), 180)
    rigid('reeds', 400, ao=0.3, prev={'dist': 3.5, 'target': (0, 1, 0)})
if want('lily'):
    reset(); G_ = mat('lG', '#3a7a4a', rough=0.4); F_ = mat('lF', '#ff80d0', emit=1.2); Y_ = mat('lY', '#ffe060', emit=1.6)
    o = lathe('pad', [(0.0, 0.0), (0.7, 0.01), (0.75, 0.04), (0.0, 0.05)], G_, seg=16); smooth(o, 30)
    for k in range(6):
        a = k * 1.047
        smooth(ellipsoid('pt%d' % k, (math.cos(a) * 0.12, 0.16, math.sin(a) * 0.12), (0.1, 0.06, 0.05), F_, seg=6, rings=4), 180); xform(OBJS[-1], rot=(0, -a, 0.6), pivot=(math.cos(a) * 0.12, 0.16, math.sin(a) * 0.12))
    smooth(ellipsoid('c', (0, 0.2, 0), (0.06, 0.06, 0.06), Y_, seg=6, rings=4), 180)
    rigid('lily', 300, ao=0.2, prev={'dist': 2.4, 'target': (0, 0.1, 0)})
if want('spore'):
    reset(); W_ = mat('sW', '#ffffff', rough=0.5); S_ = mat('sS', '#d8d0b0', rough=0.6); D_ = mat('sD', '#d8ff40', emit=1.6)
    for k, (x, z, h, r) in enumerate([(0, 0, 1.1, 0.5), (0.5, 0.2, 0.7, 0.32), (-0.35, 0.35, 0.55, 0.26), (0.15, -0.45, 0.85, 0.36)]):
        smooth(cyl('st%d' % k, (x, 0, z), (x, h, z), r * 0.28, r * 0.22, S_, seg=7), 60)
        smooth(lathe('cap%d' % k, [(0.0, h + r * 0.45), (r * 0.6, h + r * 0.4), (r, h + r * 0.1), (r * 0.9, h - 0.02), (0.0, h + 0.03)], W_, seg=12, c=(x, 0, z)), 60)
        for j in range(4):
            a = j * 1.57 + k
            smooth(ellipsoid('d%d%d' % (k, j), (x + math.cos(a) * r * 0.55, h + r * 0.33, z + math.sin(a) * r * 0.55), (0.04, 0.03, 0.04), D_, seg=5, rings=3), 180)
    rigid('spore', 600, ao=0.35, prev={'dist': 3, 'target': (0, 0.6, 0)})
if want('log'):
    reset(); B_ = mat('gB', '#5a3a24', rough=0.8); M_ = mat('gM', '#4a6a2a', rough=0.8); I_ = mat('gI', '#8a6a44', rough=0.7)
    o = cyl('log', (-1.6, 0.2, 0), (1.6, 0.25, 0), 0.38, 0.32, B_, seg=10); smooth(displace(o, 0.04, 0.3, 5), 40)
    smooth(cyl('ring', (1.6, 0.25, 0), (1.62, 0.25, 0), 0.31, 0.31, I_, seg=10), 40)
    for k in range(4): smooth(ellipsoid('ms%d' % k, (-1.2 + k * 0.8, 0.58, 0.05), (0.3, 0.08, 0.22), M_, seg=8, rings=4), 180)
    smooth(tube('stub', [(0.4, 0.5, 0), (0.6, 0.9, 0.1), (0.7, 1.1, 0.1)], [0.1, 0.07, 0.03], B_, sides=5, sub=1), 60)
    rigid('log', 400, ao=0.4, prev={'dist': 5, 'target': (0, 0.3, 0)})

# =====================================================================
# the Gorgo, lord of the mud
def gor_mats():
    return (mat('goB', '#4a4a2a', rough=0.7), mat('goD', '#2e2c1a', rough=0.75), mat('goM', '#6a5a3a', rough=0.8), mat('goE', '#ffd020', emit=2.4),
            mat('goT', '#e8e0c0'), mat('goG', '#c8ff30', emit=1.2), mat('goW', '#8a2a3a', emit=0.3))
if want('gorH'):
    reset(); B_, D_, M_, E_, T_, G_, W_ = gor_mats()
    # a huge toad-like head and hump coming out of the mud (y = 0 is the mud line)
    hump = ellipsoid('hump', (0, 0.4, -1.8), (3.0, 2.6, 2.8), B_, seg=20, rings=12); smooth(displace(hump, 0.18, 0.9, 3), 180)
    hd = ellipsoid('head', (0, 1.2, 1.1), (2.4, 1.3, 2.0), B_, seg=18, rings=11); smooth(displace(hd, 0.12, 0.7, 5), 180)
    smooth(ellipsoid('lip', (0, 0.75, 2.4), (2.0, 0.35, 1.1), D_, seg=16, rings=8), 180)
    rng = random.Random(9)
    for k in range(14):
        x, z = rng.uniform(-2.4, 2.4), rng.uniform(-3.8, 1.5); y = 2.2 + rng.uniform(0, 0.8) - abs(x) * 0.3
        smooth(displace(ellipsoid('wart%d' % k, (x, y, z), (0.3, 0.2, 0.3), M_, seg=8, rings=5), 0.04, 0.2, k), 180)
    for s in (-1, 1):
        smooth(ellipsoid('brow%d' % s, (1.15 * s, 2.25, 1.4), (0.6, 0.45, 0.55), D_, seg=12, rings=7), 180)
        smooth(ellipsoid('eye%d' % s, (1.2 * s, 2.35, 1.75), (0.38, 0.36, 0.36), E_, seg=12, rings=8), 180)
        smooth(ellipsoid('pup%d' % s, (1.25 * s, 2.38, 2.08), (0.12, 0.26, 0.06), mat('goP', '#120c04'), seg=8, rings=5), 180)
        for k in range(5): smooth(cyl('tu%d%d' % (s, k), (s * (0.4 + k * 0.32), 0.7, 2.6 - k * 0.22), (s * (0.4 + k * 0.32), 0.35, 2.62 - k * 0.22), 0.1, 0.0, T_, seg=5), 0)
        smooth(tube('arm%d' % s, [(2.4 * s, 0.6, 0.0), (3.3 * s, 0.2, 0.8), (3.6 * s, -0.3, 1.8)], [0.7, 0.55, 0.45], B_, sides=8, sub=2), 180)
        for k in range(3): smooth(cyl('cl%d%d' % (s, k), (3.6 * s + (k - 1) * 0.3, -0.2, 2.0), (3.65 * s + (k - 1) * 0.35, -0.3, 2.6), 0.14, 0.0, T_, seg=5), 0)
    # the sockets of the three gas sacs on the hump
    for k, (x, z) in enumerate(((-1.4, -1.6), (1.4, -1.6), (0, -3.1))):
        keep(smooth(torus('sock%d' % k, (x, 2.55 - abs(x) * 0.25 - (0.3 if k == 2 else 0), z), 0.55, 0.14, D_, seg=14, rseg=5), 180))
    rigid('gorH', 3600, ao=0.6, prev={'dist': 12, 'target': (0, 1.2, 0)})
if want('gorJ'):
    reset(); B_, D_, M_, E_, T_, G_, W_ = gor_mats()
    # the lower jaw, hinged at the back (origin), reaching along +z; the tongue lies inside
    smooth(displace(ellipsoid('jaw', (0, -0.3, 1.2), (2.0, 0.45, 1.4), D_, seg=16, rings=8), 0.06, 0.5, 2), 180)
    smooth(ellipsoid('mouth', (0, 0.0, 1.2), (1.7, 0.2, 1.2), W_, seg=14, rings=6), 180)
    smooth(ellipsoid('tongue', (0, 0.15, 1.1), (0.7, 0.18, 0.9), mat('goTo', '#d04060', emit=0.5), seg=12, rings=6), 180)
    for s in (-1, 1):
        for k in range(5): smooth(cyl('tl%d%d' % (s, k), (s * (0.4 + k * 0.3), 0.05, 2.35 - k * 0.22), (s * (0.4 + k * 0.3), 0.35, 2.37 - k * 0.22), 0.09, 0.0, T_, seg=5), 0)
    rigid('gorJ', 900, ao=0.4, prev={'dist': 7, 'target': (0, 0, 1.2)})
if want('gorS'):
    reset(); W_ = mat('gsW', '#ffffff', emit=1.0); R_ = mat('gsR', '#d0c8a0', rough=0.5)
    o = ellipsoid('sac', (0, 0.5, 0), (0.55, 0.6, 0.55), W_, seg=12, rings=8); smooth(displace(o, 0.04, 0.25, 4), 180)
    for k in range(3): keep(smooth(torus('rib%d' % k, (0, 0.25 + k * 0.3, 0), 0.5 - abs(k - 1) * 0.12, 0.04, R_, seg=12, rseg=4), 180))
    rigid('gorS', 400, ao=0.2, prev={'dist': 2.5, 'target': (0, 0.5, 0)})
