# The scenery of Approdo su Vesper, modelled in Blender: rocks, crystals, plants, giant mushrooms,
# ice spikes, the columns, walls and trees of the ruins. The game scatters hundreds of them, so they are light.
# White parts take a colour chosen by the game (the zone's rock, a mushroom's cap...), magenta parts a second one.
# Usage: python3 scenario.py [names...] [preview]   (no names = all of them)
import sys, json, math, random
import os
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *
import bmesh
from mathutils import Matrix, Vector, noise

D = OUT
ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
PREVIEW = 'preview' in sys.argv
ARGS = [a for a in sys.argv[1:] if a != 'preview']
def want(n): return not ARGS or n in ARGS
def keep(o): o["keep"] = True; return o

def finish(name, target, ao=0.4, prev=None):
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'sc_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (360, 300)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def tints(eA=0.0, eB=0.0):
    """The two colours the game chooses: white (A) and magenta (B), with their emission."""
    return mat('tA%g' % eA, '#ffffff', emit=eA), mat('tB%g' % eB, '#ff00ff', emit=eB)

def two_tone(o, mB, below):
    """Faces lower than `below` take the second material (the darker strata of a rock)."""
    o.data.materials.append(mB)
    for p in o.data.polygons:
        if p.center.y < below: p.material_index = 1
    return o

def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o

# =====================================================================
# rocks: four faceted boulders, radius about 1, sitting on y = 0 (the game squashes and turns them)
for k in range(4):
    n = 'rock%d' % k
    if not want(n): continue
    reset(); A, B = tints()
    rnd = random.Random(10 + k)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        c = v.co.copy()
        # lumpy, flattened at the bottom, a few flat cut faces like broken stone
        d = 1 + 0.28 * noise.noise(c * 1.3 + Vector((k * 7.1, 0, 0))) + 0.12 * noise.noise(c * 3.1 + Vector((0, k * 3.3, 0)))
        c *= d
        for j in range(3):
            pn = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.2, 1), rnd.uniform(-1, 1))).normalized(); cut = rnd.uniform(0.72, 0.85)
            t = c.dot(pn)
            if t > cut: c -= pn * (t - cut)
        if c.y < -0.25: c.y = -0.25 + (c.y + 0.25) * 0.2
        v.co = Vector((c.x, c.y + 0.25, c.z))
    o = from_bm(n, bm, A); two_tone(o, B, 0.38 + 0.1 * (k % 2)); smooth(o, 0)
    finish(n, 400, ao=0.5, prev={'dist': 4.5, 'target': (0, 0.6, 0)})

# =====================================================================
# crystals: a faceted shard 2.4 high, radius 0.35 (white = the zone's crystal colour, glowing),
# and a cluster variant with two small side shards
def shard(name, base, h, r, tilt, yaw, m, seg=6):
    pts = [(r, 0.0), (r * 1.05, h * 0.08), (r * 0.9, h * 0.72), (0.0, h)]
    o = lathe(name, pts, m, seg=seg)
    # a slightly irregular cross section and a sharpened, off-centre tip
    for v in o.data.vertices:
        a = math.atan2(v.co.z, v.co.x); v.co.x *= 1 + 0.12 * math.sin(a * 3 + yaw); v.co.z *= 1 + 0.12 * math.cos(a * 2 + yaw)
    xform(o, rot=(tilt, yaw, 0)); xform(o, loc=base); smooth(o, 0); return o

for k in range(2):
    n = 'crys%d' % k
    if not want(n): continue
    reset(); A, B = tints(0.6)
    core = mat('crysCore', '#ffffff', emit=1.4)
    shard('s0', (0, -0.15, 0), 2.55, 0.35, 0, 0.2, A)
    if k == 1:
        shard('s1', (0.3, -0.1, 0.1), 1.2, 0.17, -0.5, 0.0, A, seg=5)
        shard('s2', (-0.25, -0.1, -0.15), 0.9, 0.14, 0.55, 1.7, A, seg=5)
    else:
        # a bright vein running up the main shard
        o = shard('vein', (0, 0.1, 0), 2.0, 0.08, 0, 0.6, core, seg=4); xform(o, scale=(1.0, 1.0, 1.0))
        for v in o.data.vertices: v.co.x += 0.28
    finish(n, 200, ao=0.2, prev={'dist': 5, 'target': (0, 1.1, 0)})

# =====================================================================
# the tube plant of the plain: a soft ringed stalk 1 high with a glowing bud (scaled by the game)
if want('tube'):
    reset()
    stalk = mat('tubeC', '#e05a3a'); ringC = mat('tubeR', '#a8402a'); bud = mat('bud', '#ffd040', emit=1.4)
    # rings are bulges of the stalk itself (a separate ring per plant would cost too much: there are hundreds)
    smooth(tube('stalk', [(0, 0, 0), (0.02, 0.25, 0), (0.03, 0.5, 0), (-0.01, 0.75, 0.01), (0.0, 0.95, 0)], [0.1, 0.085, 0.075, 0.07, 0.11], stalk, sides=5, sub=1), 180)
    smooth(ellipsoid('bud', (0, 1.02, 0), (0.1, 0.1, 0.1), bud, seg=6, rings=4), 180)
    finish('tube', 200, ao=0.2, prev={'dist': 2, 'target': (0, 0.5, 0)})

# =====================================================================
# giant mushroom of the jungle: a stem 1 high (stretched by the game) and the cap that sits on it.
# Cap: white = its colour (glowing), magenta = the darker gills underneath
if want('shroomS'):
    reset()
    stemC = mat('stem', '#d8d0c0', emit=0.05); stemD = mat('stemD', '#a8a090')
    s = lathe('stem', [(0.5, 0.0), (0.42, 0.06), (0.36, 0.3), (0.32, 0.7), (0.3, 1.0)], stemC, seg=10); smooth(s, 180)
    for v in s.data.vertices:
        a = math.atan2(v.co.z, v.co.x); v.co.x += 0.03 * math.sin(a * 5 + v.co.y * 6); v.co.z += 0.03 * math.cos(a * 4 + v.co.y * 5)
    for j in range(4):   # roots spreading on the ground
        a = j / 4 * 2 * math.pi + 0.4
        smooth(tube('root%d' % j, [(math.cos(a) * 0.3, 0.12, math.sin(a) * 0.3), (math.cos(a) * 0.6, 0.03, math.sin(a) * 0.6), (math.cos(a) * 0.85, -0.03, math.sin(a) * 0.85)], [0.12, 0.08, 0.03], stemD, sides=4, sub=1), 180)
    finish('shroomS', 300, ao=0.3, prev={'dist': 3, 'target': (0, 0.4, 0)})

if want('shroomC'):
    reset(); A, B = tints(0.75, 0.5)
    ring = mat('skirt', '#e8e0d0', emit=0.1); spot = mat('spot', '#fff4d0', emit=1.8)
    cap = lathe('cap', [(0.0, 1.15), (0.7, 1.08), (1.4, 0.85), (1.9, 0.45), (2.12, 0.1), (2.05, -0.02)], A, seg=12); smooth(cap, 180)
    for v in cap.data.vertices:
        a = math.atan2(v.co.z, v.co.x); v.co.y += 0.06 * math.sin(a * 5) * (math.hypot(v.co.x, v.co.z) / 2)
    gills = lathe('gills', [(2.05, -0.02), (1.5, -0.05), (0.9, -0.1), (0.38, -0.05)], B, seg=12); smooth(gills, 180)
    for v in gills.data.vertices:
        a = math.atan2(v.co.z, v.co.x); v.co.y += 0.05 * math.sin(a * 14)
    smooth(lathe('skirt', [(0.34, -0.05), (0.5, -0.35), (0.42, -0.4), (0.3, -0.12)], ring, seg=10), 180)
    rnd = random.Random(3)
    for j in range(7):
        a = rnd.uniform(0, 2 * math.pi); rd = rnd.uniform(0.3, 1.6); y = 1.15 - (rd / 2.1) ** 2 * 1.0
        smooth(ellipsoid('spot%d' % j, (math.cos(a) * rd, y, math.sin(a) * rd), (0.16, 0.07, 0.16), spot, seg=8, rings=3), 180)
    finish('shroomC', 500, ao=0.6, prev={'dist': 6, 'target': (0, 0.4, 0), 'views': ((0.6, 0.45), (2.6, -0.15))})

# small mushroom: stem and cap 0.6 high, the cap glowing in the game's colour
if want('mush'):
    reset(); A, B = tints(1.2, 0.6)
    stem = mat('mstem', '#e8e0d0')
    smooth(lathe('stem', [(0.07, 0.0), (0.06, 0.2), (0.05, 0.44)], stem, seg=6), 180)
    smooth(lathe('cap', [(0.0, 0.58), (0.16, 0.55), (0.26, 0.45), (0.28, 0.4)], A, seg=8), 180)
    smooth(lathe('under', [(0.28, 0.4), (0.15, 0.41), (0.05, 0.43)], B, seg=8), 180)
    finish('mush', 120, ao=0.2, prev={'dist': 1.4, 'target': (0, 0.3, 0)})

# fern of the jungle: four curled fronds (white = its green)
if want('fern'):
    reset(); A, B = tints()
    for j in range(5):
        a = j / 5 * 2 * math.pi + 0.3; L = 0.9 + 0.2 * (j % 2)
        pts = [(math.cos(a) * t * L, 0.85 * math.sin(t * 2.4) * (1 - t * 0.35), math.sin(a) * t * L) for t in (0.0, 0.3, 0.6, 0.85, 1.0)]
        # a flat leaf: a strip along the curve, wider in the middle
        bm = bmesh.new(); prev = None
        side = Vector((-math.sin(a), 0, math.cos(a)))
        for i, p in enumerate(pts):
            w = [0.02, 0.12, 0.13, 0.08, 0.01][i]
            l = bm.verts.new(Vector(p) - side * w); r = bm.verts.new(Vector(p) + side * w)
            if prev: bm.faces.new((prev[0], prev[1], r, l))
            prev = (l, r)
        o = from_bm('frond%d' % j, bm, A); smooth(o, 180)   # one-sided: the game draws both faces
    finish('fern', 160, ao=0.2, prev={'dist': 2.5, 'target': (0, 0.3, 0)})

# glowing bulb on a thin stalk
if want('bulb'):
    reset()
    stalk = mat('bstalk', '#2a6a5a'); bulbC = mat('bulbC', '#ffd060', emit=1.6); leaf = mat('bleaf', '#1a5a4a')
    smooth(tube('stalk', [(0, 0, 0), (0.04, 0.5, 0), (-0.02, 0.9, 0.02), (0, 1.08, 0)], [0.05, 0.04, 0.035, 0.03], stalk, sides=4, sub=1), 180)
    smooth(ellipsoid('bulb', (0, 1.17, 0), (0.17, 0.25, 0.17), bulbC, seg=8, rings=5), 180)
    for j in range(3):
        a = j / 3 * 2 * math.pi
        smooth(ellipsoid('sepal%d' % j, (math.cos(a) * 0.1, 1.02, math.sin(a) * 0.1), (0.1, 0.03, 0.05), leaf, seg=6, rings=3), 180)
        xform(OBJS[-1], rot=(0, -a, 0.6), pivot=(math.cos(a) * 0.1, 1.02, math.sin(a) * 0.1))
        smooth(ellipsoid('leaf%d' % j, (math.cos(a + 1) * 0.2, 0.08, math.sin(a + 1) * 0.2), (0.22, 0.02, 0.08), leaf, seg=6, rings=3), 180)
        xform(OBJS[-1], rot=(0, -(a + 1), 0.3), pivot=(math.cos(a + 1) * 0.2, 0.08, math.sin(a + 1) * 0.2))
    finish('bulb', 200, ao=0.2, prev={'dist': 2.5, 'target': (0, 0.6, 0)})

# =====================================================================
# ice spike of the caves (stalagmite; hung upside down it is a stalactite): radius 0.7, height 1 (stretched by the game).
# White = its icy colour; a lighter glassy rim
if want('stal'):
    reset(); A, B = tints(0, 0.3)
    o = lathe('spike', [(0.7, -0.2), (0.62, 0.0), (0.5, 0.2), (0.34, 0.45), (0.2, 0.7), (0.07, 0.92), (0.0, 1.0)], A, seg=7)
    for v in o.data.vertices:
        a = math.atan2(v.co.z, v.co.x); k = 1 + 0.15 * math.sin(a * 3 + v.co.y * 4); v.co.x *= k; v.co.z *= k
    two_tone(o, B, 0.35); smooth(o, 0)
    for j in range(3):
        a = j / 3 * 2 * math.pi + 0.5
        o = lathe('s%d' % j, [(0.22, -0.2), (0.16, 0.05), (0.0, 0.35)], B, seg=5); xform(o, rot=(0, 0, 0.35)); xform(o, rot=(0, a, 0)); xform(o, loc=(math.cos(a) * 0.5, 0, math.sin(a) * 0.5)); smooth(o, 0)
    finish('stal', 160, ao=0.3, prev={'dist': 3, 'target': (0, 0.4, 0)})

# =====================================================================
# the ruins: a column in three parts (base, shaft 1 high stretched by the game, capital), a broken top,
# a wall block (1 high, stretched), a fallen block, the entrance gate and the alien tree
def rmats():
    global stone, stoneD, stoneL, moss, gold
    stone = mat('stone', '#c8b090', rough=0.8); stoneD = mat('stoneD', '#a08868', rough=0.8); stoneL = mat('stoneL', '#d8c4a4', rough=0.8)
    moss = mat('moss', '#6a8a4a', rough=0.9); gold = mat('gold', '#ffd080', emit=0.7)

if want('colB'):
    reset(); rmats()
    smooth(lathe('base', [(0.0, 0.0), (1.0, 0.0), (1.0, 0.25), (0.92, 0.3), (0.85, 0.42), (0.75, 0.5), (0.0, 0.5)], stoneD, seg=8), 25)
    for j in range(5):
        a = j / 5 * 2 * math.pi + 0.3
        smooth(ellipsoid('moss%d' % j, (math.cos(a) * 0.95, 0.05, math.sin(a) * 0.95), (0.35, 0.08, 0.25), moss, seg=6, rings=3), 180)
        xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.95, 0.05, math.sin(a) * 0.95))
    finish('colB', 200, ao=0.4, prev={'dist': 3, 'target': (0, 0.2, 0)})

if want('colS'):   # shaft, radius 0.7 → 0.62, fluted
    reset(); rmats()
    seg = 16; bm = bmesh.new(); rows = []
    for y, r in ((0.0, 0.7), (0.5, 0.67), (1.0, 0.62)):
        rows.append([bm.verts.new((math.cos(i / seg * 2 * math.pi) * r * (0.92 if i % 2 else 1), y, math.sin(i / seg * 2 * math.pi) * r * (0.92 if i % 2 else 1))) for i in range(seg)])
    for k in range(2):
        for i in range(seg): bm.faces.new((rows[k][i], rows[k][(i + 1) % seg], rows[k + 1][(i + 1) % seg], rows[k + 1][i]))
    o = from_bm('shaft', bm, stone); smooth(o, 0)
    finish('colS', 100, ao=0.2, prev={'dist': 3, 'target': (0, 0.5, 0)})

if want('colT'):   # capital on top of the shaft
    reset(); rmats()
    smooth(lathe('neck', [(0.0, 0.0), (0.64, 0.0), (0.72, 0.1), (0.66, 0.16), (0.0, 0.16)], stoneD, seg=12), 30)
    smooth(lathe('echinus', [(0.66, 0.16), (0.85, 0.28), (0.95, 0.38), (0.0, 0.38)], stone, seg=12), 30)
    smooth(box('abacus', (0, 0.5, 0), (1.8, 0.26, 1.8), stoneL, bevel=0.04, seg=1), 30)
    for s in (-1, 1):
        smooth(box('band%d' % s, (0, 0.5, 0.91 * s), (1.5, 0.08, 0.04), gold), 0)
    finish('colT', 250, ao=0.4, prev={'dist': 3.5, 'target': (0, 0.3, 0)})

if want('colX'):   # broken top of a shaft: a jagged break with a chunk lying next to it
    reset(); rmats()
    o = lathe('break', [(0.62, 0.0), (0.6, 0.1), (0.0, 0.12)], stoneD, seg=10)
    for v in o.data.vertices:
        if v.co.y > 0.05: v.co.y += 0.25 * math.sin(math.atan2(v.co.z, v.co.x) * 3 + 0.6) + 0.12 * math.sin(math.atan2(v.co.z, v.co.x) * 7)
    smooth(o, 0)
    finish('colX', 150, ao=0.3, prev={'dist': 3, 'target': (0, 0.1, 0)})

if want('wall'):   # a block of the sanctuary wall: 3.6 x 1 x 1.4 on the ground (y from -0.5), courses of stones
    reset(); rmats()
    for r in range(3):
        y0 = -0.5 + r / 3 * 1.5
        n = 3 if r % 2 == 0 else 2; w = 3.6 / n
        for i in range(n):
            x = -1.8 + w * (i + 0.5) + (0.0 if r % 2 == 0 else 0.0)
            smooth(box('st%d%d' % (r, i), (x, y0 + 0.25, 0), (w - 0.05, 0.47, 1.4 - 0.06 * r), stone if (r + i) % 2 else stoneD, bevel=0.04, seg=1, taper=(0.98, 0.98)), 25)
    smooth(ellipsoid('moss', (0.4, 1.0, 0.1), (1.0, 0.08, 0.6), moss, seg=8, rings=3), 180)
    finish('wall', 400, ao=0.4, prev={'dist': 6, 'target': (0, 0.3, 0)})

if want('block'):   # a fallen stone block, 1 x 0.5 x 0.7 (white = its stone colour)
    reset(); A, B = tints()
    o = box('blk', (0, 0.15, 0), (1.0, 0.5, 0.7), A, bevel=0.06, seg=1, taper=(0.88, 0.88)); apply_mods(o)
    for v in o.data.vertices: v.co += Vector((0.03 * math.sin(v.co.z * 9), 0.025 * math.sin(v.co.x * 7), 0.03 * math.sin(v.co.y * 11)))
    smooth(o, 0)
    smooth(box('glyph', (0.1, 0.2, 0.355), (0.3, 0.18, 0.02), B), 0)
    finish('block', 150, ao=0.3, prev={'dist': 2.5, 'target': (0, 0.2, 0)})

if want('gate'):   # the lintel of the entrance: 11 wide at y 6..7.2 above two posts' tops, the crest on top
    reset(); rmats()
    smooth(box('lintel', (0, 6.6, 0), (11, 1.2, 1.4), stoneD, bevel=0.06, seg=1), 25)
    smooth(box('crest', (0, 7.6, 0), (6, 0.8, 1.2), stone, bevel=0.05, seg=1, taper=(0.8, 1.0)), 25)
    for s in (-1, 1):
        smooth(box('end%d' % s, (5.2 * s, 6.6, 0), (0.6, 1.4, 1.5), stoneL, bevel=0.04, seg=1), 25)
    keep(torus('sun', (0, 7.6, 0.62), 0.32, 0.05, gold, seg=16, rseg=3, axis='Z')); smooth(OBJS[-1], 180)
    for j in range(8):
        a = j / 8 * 2 * math.pi
        smooth(box('ray%d' % j, (math.cos(a) * 0.55, 7.6 + math.sin(a) * 0.22, 0.62), (0.16, 0.05, 0.03), gold), 0)
    for i in range(9):
        smooth(box('dent%d' % i, (-4 + i, 6.1, 0.72), (0.4, 0.3, 0.06), stoneL, bevel=0.01, seg=1), 25)
    finish('gate', 500, ao=0.8, prev={'dist': 14, 'target': (0, 6.5, 0)})

if want('tree'):   # alien tree: a bent trunk 3 high and a layered crown at 3.6 (white = the crown's green)
    reset(); A, B = tints(0.05, 0.05)
    bark = mat('bark', '#6a4a3a'); barkD = mat('barkD', '#4a3428')
    smooth(tube('trunk', [(0, -0.2, 0), (0.1, 1.0, 0), (-0.1, 2.2, 0.1), (0.05, 3.3, 0)], [0.3, 0.22, 0.2, 0.16], bark, sides=7, sub=3), 180)
    for j in range(3):
        a = j / 3 * 2 * math.pi + 0.3
        smooth(tube('root%d' % j, [(0, 0.3, 0), (math.cos(a) * 0.4, 0.05, math.sin(a) * 0.4), (math.cos(a) * 0.7, -0.1, math.sin(a) * 0.7)], [0.15, 0.1, 0.03], barkD, sides=5, sub=2), 180)
        smooth(tube('br%d' % j, [(0, 2.6, 0), (math.cos(a + 1) * 0.6, 3.1, math.sin(a + 1) * 0.6), (math.cos(a + 1) * 0.9, 3.4, math.sin(a + 1) * 0.9)], [0.1, 0.07, 0.04], bark, sides=5, sub=2), 180)
    for j, (y, r, h) in enumerate(((3.3, 1.6, 0.55), (3.8, 1.3, 0.5), (4.25, 0.85, 0.45))):
        o = ellipsoid('crown%d' % j, (0, y, 0), (r, h, r), A if j != 1 else B, seg=10, rings=5)
        for v in o.data.vertices:
            a = math.atan2(v.co.z, v.co.x); v.co.y -= 0.18 * (math.hypot(v.co.x, v.co.z) / r) ** 2; v.co.x *= 1 + 0.1 * math.sin(a * 5 + j); v.co.z *= 1 + 0.1 * math.sin(a * 5 + j)
        smooth(o, 0)
    finish('tree', 500, ao=0.6, prev={'dist': 9, 'target': (0, 2.6, 0)})

# =====================================================================
# mineral veins of the open planet: a boulder (white = the biome's rock) with ore breaking out of it
# (magenta = the mineral's colour, chosen by the game, a little glowing); two shapes, radius about 1.1
for k in range(2):
    n = 'vein%d' % k
    if not want(n): continue
    reset(); A, B = tints(0.0, 0.35)
    rnd = random.Random(40 + k)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        c = v.co.copy()
        c *= 1 + 0.14 * noise.noise(c * 1.2 + Vector((k * 5.3, 1.0, 0))) + 0.05 * noise.noise(c * 3.0)
        c.x *= 1.15; c.z *= 0.95; c.y *= 0.75
        if c.y < -0.35: c.y = -0.35 + (c.y + 0.35) * 0.3
        v.co = Vector((c.x, c.y + 0.3, c.z))
    o = from_bm(n, bm, A); smooth(o, 0)
    # the ore: faceted nuggets and short crystals sunk into the rock, more on top and on one side
    for j in range(9 if k == 0 else 7):
        a = rnd.uniform(0, 2 * math.pi) if j > 2 else 0.5 + j * 0.7; up = rnd.uniform(0.15, 0.85)
        d = Vector((math.cos(a) * (1 - up * 0.6), up, math.sin(a) * (1 - up * 0.6))).normalized()
        base = Vector((d.x * 1.0, 0.2 + d.y * 0.62, d.z * 0.9))
        if k == 0 or j % 2:   # crystals
            h = rnd.uniform(0.35, 0.7); r = rnd.uniform(0.09, 0.16)
            s = shard('ore%d' % j, (0, 0, 0), h, r, 0, rnd.uniform(0, 3), B, seg=5)
            tilt = math.acos(max(-1, min(1, d.y))); yaw = math.atan2(d.x, d.z)
            xform(s, rot=(tilt * 0.8, 0, 0)); xform(s, rot=(0, yaw, 0)); xform(s, loc=tuple(base * 0.92))
        else:                 # nuggets
            bm2 = bmesh.new(); bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=rnd.uniform(0.16, 0.26))
            for v in bm2.verts: v.co *= 1 + 0.25 * noise.noise(v.co * 4 + Vector((j, k, 0)))
            g = from_bm('nug%d' % j, bm2, B); smooth(g, 0); xform(g, loc=tuple(base * 0.97))
    finish(n, 700, ao=0.5, prev={'dist': 4.2, 'target': (0, 0.5, 0)})
