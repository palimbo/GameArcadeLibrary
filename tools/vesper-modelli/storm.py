# Brontea, the planet of the storms (the third world of Approdo su Vesper), modelled in Blender:
#   beetle   the "scarabeo voltaico": a heavy beetle with two copper coils on its back that charge up and discharge;
#            it has the sciamino's skeleton (body, head, six legs), so it moves with the sciamino's clips
#   spark    the "scintilla": a small spiked ball of lightning (the game makes it flicker and glow)
#   rod      a lightning rod: plinth, mast with insulators and a spike on top (white parts: tinted by the game)
#   rodC     the coil ring of the rod, on its own: the game lights it up as the rod charges
#   shelter  a metal canopy where the lightning cannot reach
#   spire    a tall angular spire of metal (white: the rock colour of the zone; magenta: the copper bands)
#   coilT    an "antenna tree": a metal trunk that branches out into glowing knobs (white: tinted by the game)
#   plate    a broken slab of metal plating, half buried
#   puff     one puff of the storm cloud (the boss, the Nembo, is made of many of them)
#   nemC     a lightning core of the Nembo: a cluster of crystal shards (white: the game colours it)
# Usage: python3 storm.py [names...] [preview]   (no names = all of them)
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
        preview(D + 'st_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

# =====================================================================
# the voltaic beetle, on the sciamino's skeleton
def beetle_leg(name, M, bone, col, colK, tip):
    """A beetle leg in the leg's own space: out along +x, a high knee, a hooked foot."""
    n0 = len(OBJS)
    smooth(tube(name, [(0, 0, 0), (0.2, 0.12, 0), (0.38, 0.2, 0), (0.52, 0.02, 0), (0.6, -0.36, 0)], [0.075, 0.07, 0.06, 0.045, 0.015], col, sides=6, sub=2, bone=bone), 180)
    smooth(ellipsoid(name + 'k', (0.38, 0.2, 0), (0.075, 0.075, 0.075), colK, seg=8, rings=5, bone=bone), 180)
    smooth(cyl(name + 't', (0.59, -0.3, 0), (0.63, -0.44, 0.03), 0.03, 0.0, tip, seg=5, bone=bone), 0)
    for o in OBJS[n0:]: place(o, M)

if want('beetle'):
    reset(); P = POSE['swarm']
    Mb, Mh = P[0]['M'], P[1]['M']
    shell = mat('shB', '#2a3a5c', rough=0.25); shellD = mat('shD', '#161e34', rough=0.3); cop = mat('cop', '#c8703a', rough=0.3)
    glow = mat('glw', '#8ae8ff', emit=1.8); eye = mat('eyeB', '#e8f8ff', emit=2.4); tip = mat('tipB', '#0e0e18'); belly = mat('bel', '#4a4a5a', rough=0.5)
    # the two wing cases (elytra), a seam of light between them
    for s in (-1, 1):
        e = ellipsoid('ely%d' % s, (0.2 * s, 0.14, -0.12), (0.28, 0.24, 0.58), shell, seg=14, rings=9, bone='body'); smooth(displace(e, 0.02, 0.2, 3 + s), 180)
        for k in range(3): smooth(ellipsoid('rib%d%d' % (s, k), (0.27 * s, 0.3 - k * 0.04, 0.12 - k * 0.24), (0.05, 0.03, 0.1), shellD, seg=6, rings=4, bone='body'), 180)
    smooth(box('seam', (0, 0.34, -0.12), (0.03, 0.04, 1.0), glow, bone='body'), 0)
    smooth(ellipsoid('under', (0, -0.06, -0.1), (0.4, 0.14, 0.5), belly, seg=12, rings=6, bone='body'), 180)
    # two copper coils standing on the back, glowing caps on top
    for s in (-1, 1):
        x = 0.16 * s
        smooth(cyl('cst%d' % s, (x, 0.3, -0.35), (x, 0.72, -0.45), 0.045, 0.04, cop, seg=8, bone='body'), 0)
        for k in range(4): keep(smooth(torus('cl%d%d' % (s, k), (x, 0.38 + k * 0.09, -0.37 - k * 0.022), 0.085, 0.025, cop, seg=10, rseg=4, bone='body'), 180))
        smooth(ellipsoid('cap%d' % s, (x, 0.76, -0.46), (0.08, 0.08, 0.08), glow, seg=8, rings=5, bone='body'), 180)
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # head: a wide shovel, mandibles, eyes and two antennae
    smooth(displace(ellipsoid('hd', (0, 0.0, 0.0), (0.26, 0.15, 0.22), shellD, seg=12, rings=7, bone='head'), 0.015, 0.15, 5), 180)
    smooth(ellipsoid('shov', (0, -0.02, 0.18), (0.3, 0.06, 0.14), shell, seg=12, rings=5, bone='head'), 180)
    for s in (-1, 1):
        smooth(tube('man%d' % s, [(0.12 * s, -0.06, 0.2), (0.2 * s, -0.07, 0.36), (0.08 * s, -0.08, 0.48)], [0.05, 0.035, 0.008], cop, sides=5, sub=2, bone='head'), 180)
        smooth(ellipsoid('eye%d' % s, (0.17 * s, 0.06, 0.12), (0.05, 0.05, 0.05), eye, seg=8, rings=5, bone='head'), 180)
        smooth(tube('ant%d' % s, [(0.08 * s, 0.1, 0.1), (0.2 * s, 0.32, 0.22), (0.3 * s, 0.42, 0.42)], [0.018, 0.014, 0.01], cop, sides=4, sub=2, bone='head'), 180)
        smooth(ellipsoid('at%d' % s, (0.3 * s, 0.43, 0.43), (0.035, 0.035, 0.035), glow, seg=6, rings=4, bone='head'), 180)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        beetle_leg('leg%d' % i, P[2 + i]['M'], 'leg%d' % i, shellD if i % 2 else shell, cop, tip); legs.append('leg%d' % i)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.2), (0, 0, -0.6))}, {"name": "head", "M": Mh, "seg": seg_of(Mh, (0, 0, 0), (0, 0, 0.3))}]
    bones += [{"name": n, "M": P[2 + i]['M'], "seg": seg_of(P[2 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    if PREVIEW:
        apply_budget(1700); preview(D + 'st_beetle.png', views=((0.6, 0.35), (2.4, 0.3), (0, 0.1)), dist=3.4, target=(0, 0.5, 0.1), size=(420, 340))
    else:
        export(D + 'beetle.json', {"bones": bones, "pairs": [], "blend": 0.06, "ao": 0.3, "target": 1700})

# =====================================================================
# the spark: a core with spikes in every direction
if want('spark'):
    reset(); w = mat('spW', '#ffffff', emit=2.2); c = mat('spC', '#8ae8ff', emit=1.6)
    smooth(displace(ellipsoid('core', (0, 0, 0), (0.22, 0.22, 0.22), w, seg=10, rings=7), 0.03, 0.1, 2), 180)
    rnd = random.Random(7)
    for k in range(14):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); L = rnd.uniform(0.32, 0.5)
        smooth(cyl('sp%d' % k, tuple(d * 0.15), tuple(d * L), 0.06, 0.0, c, seg=4), 0)
    rigid('spark', 260, ao=0.0, prev={'dist': 1.6, 'target': (0, 0, 0)})

# =====================================================================
# the lightning rod and its coil
def rod_mats():
    return (mat('rW', '#ffffff', rough=0.35), mat('rM', '#ff00ff', rough=0.3), mat('rD', '#2a2e3a', rough=0.4), mat('rI', '#e8e0d0', rough=0.2))
if want('rod'):
    reset(); W_, M_, D_, I_ = rod_mats()
    smooth(lathe('plinth', [(1.1, 0.0), (1.1, 0.25), (0.9, 0.4), (0.6, 0.55), (0.45, 0.9)], D_, seg=8), 30)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        smooth(box('fin%d' % k, (math.cos(a) * 0.62, 0.42, math.sin(a) * 0.62), (0.12, 0.7, 0.42), W_, bevel=0.02), 30); xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.62, 0.42, math.sin(a) * 0.62))
    smooth(cyl('mast', (0, 0.8, 0), (0, 4.6, 0), 0.14, 0.1, W_, seg=8), 30)
    for k in range(4): smooth(lathe('ins%d' % k, [(0.0, -0.06), (0.32, -0.02), (0.32, 0.02), (0.0, 0.06)], I_, seg=10, c=(0, 1.3 + k * 0.42, 0)), 30)
    smooth(cyl('band', (0, 3.2, 0), (0, 3.4, 0), 0.17, 0.17, M_, seg=8), 30)
    smooth(cyl('spike', (0, 4.6, 0), (0, 5.6, 0), 0.1, 0.0, M_, seg=6), 0)
    for k in range(3):
        a = k * 2.094
        smooth(cyl('prong%d' % k, (0, 4.5, 0), (math.cos(a) * 0.35, 5.1, math.sin(a) * 0.35), 0.04, 0.0, M_, seg=4), 0)
    rigid('rod', 900, ao=0.4, prev={'dist': 9, 'target': (0, 2.6, 0)})
if want('rodC'):
    reset(); g = mat('rC', '#ffffff', emit=1.2)
    for k in range(3): keep(smooth(torus('coil%d' % k, (0, 3.75 + k * 0.17, 0), 0.42 - k * 0.06, 0.05, g, seg=14, rseg=4), 180))
    smooth(ellipsoid('ball', (0, 4.45, 0), (0.18, 0.18, 0.18), g, seg=8, rings=5), 180)
    rigid('rodC', 400, ao=0.0, prev={'dist': 3, 'target': (0, 4, 0)})

# =====================================================================
# scenery of Brontea
if want('shelter'):
    reset(); W_, M_, D_, I_ = rod_mats(); gl_ = mat('sG', '#8ae8ff', emit=1.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            smooth(box('leg%d%d' % (sx, sz), (1.8 * sx, 1.3 + 0.25 * sz, 1.6 * sz), (0.22, 2.6 + 0.5 * sz, 0.22), D_, bevel=0.03), 30)
            smooth(box('foot%d%d' % (sx, sz), (1.8 * sx, 0.1, 1.6 * sz), (0.5, 0.2, 0.5), D_, bevel=0.03), 30)
    # a slanted roof, higher at the back, with ribs and a glowing rim
    rf = box('roof', (0, 2.85, 0), (4.6, 0.18, 4.2), W_, bevel=0.04); xform(rf, rot=(-0.12, 0, 0), pivot=(0, 2.85, 0)); smooth(rf, 30)
    for k in range(5):
        rb = box('rib%d' % k, (-1.8 + k * 0.9, 3.0, 0), (0.12, 0.14, 4.3), M_, bevel=0.02); xform(rb, rot=(-0.12, 0, 0), pivot=(0, 2.85, 0)); smooth(rb, 30)
    ed = box('edge', (0, 2.6, 2.1), (4.6, 0.06, 0.06), gl_); xform(ed, rot=(-0.12, 0, 0), pivot=(0, 2.85, 0))
    smooth(cyl('pole', (0, 3.2, -1.4), (0, 4.4, -1.4), 0.05, 0.03, M_, seg=6), 0)
    rigid('shelter', 900, ao=0.5, prev={'dist': 9, 'target': (0, 1.6, 0)})
if want('spire'):
    reset(); W_ = mat('pW', '#ffffff', rough=0.35); M_ = mat('pM', '#ff00ff', rough=0.3)
    o = lathe('sp', [(0.9, 0.0), (0.8, 1.5), (0.62, 3.2), (0.42, 4.8), (0.2, 6.2), (0.0, 7.0)], W_, seg=5); smooth(displace(o, 0.05, 0.6, 4), 20)
    for k, y in enumerate((1.0, 2.7, 4.3)):
        r = 0.86 - y * 0.1
        smooth(lathe('bd%d' % k, [(r, y - 0.12), (r + 0.06, y), (r, y + 0.12)], M_, seg=5), 20)
    for k in range(3):
        a = k * 2.1 + 0.4
        smooth(box('fl%d' % k, (math.cos(a) * 0.8, 0.9, math.sin(a) * 0.8), (0.18, 1.8, 0.7), W_, bevel=0.02, taper=(0.4, 0.3)), 20); xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.8, 0.9, math.sin(a) * 0.8))
    rigid('spire', 500, ao=0.5, prev={'dist': 12, 'target': (0, 3.2, 0)})
if want('coilT'):
    reset(); W_ = mat('tW', '#ffffff', rough=0.3); G_ = mat('tG', '#ff00ff', emit=1.4)
    rnd = random.Random(11)
    smooth(tube('trunk', [(0, 0, 0), (0.1, 1.2, 0), (-0.05, 2.4, 0.05), (0, 3.0, 0)], [0.22, 0.17, 0.13, 0.11], W_, sides=6, sub=2), 30)
    for k in range(4):
        a = k * 1.57 + rnd.uniform(-0.3, 0.3); y0 = 2.2 + k * 0.2
        p1 = (math.cos(a) * 0.6, y0 + 0.6, math.sin(a) * 0.6); p2 = (math.cos(a) * 1.1, y0 + 1.5, math.sin(a) * 1.1)
        smooth(tube('br%d' % k, [(0, y0, 0), p1, p2], [0.08, 0.06, 0.04], W_, sides=5, sub=2), 30)
        smooth(ellipsoid('kn%d' % k, p2, (0.16, 0.16, 0.16), G_, seg=8, rings=5), 180)
        for j in range(3): keep(smooth(torus('ring%d%d' % (k, j), (0, 0.6 + j * 0.5 + k * 0.05, 0), 0.24 - j * 0.02, 0.03, W_, seg=10, rseg=3), 180)) if k == 0 else None
    smooth(ellipsoid('top', (0, 3.1, 0), (0.18, 0.2, 0.18), G_, seg=8, rings=5), 180)
    rigid('coilT', 600, ao=0.4, prev={'dist': 7, 'target': (0, 2.0, 0)})
if want('plate'):
    reset(); W_ = mat('lW', '#ffffff', rough=0.3); M_ = mat('lM', '#ff00ff', rough=0.35)
    pl = box('pl', (0, 0.2, 0), (2.4, 0.16, 1.6), W_, bevel=0.03); xform(pl, rot=(0.18, 0.3, 0.12)); smooth(pl, 30)
    for k in range(4): smooth(ellipsoid('rv%d' % k, (-0.9 + k * 0.6, 0.38 + k * 0.03, 0.6), (0.06, 0.04, 0.06), M_, seg=6, rings=3), 180)
    pb = box('pb', (0.9, 0.35, -0.3), (1.2, 0.12, 1.0), M_, bevel=0.02); xform(pb, rot=(-0.4, 0.8, 0.3), pivot=(0.9, 0.35, -0.3)); smooth(pb, 30)
    rigid('plate', 300, ao=0.4, prev={'dist': 5, 'target': (0, 0.3, 0)})
if want('puff'):
    reset(); W_ = mat('cW', '#ffffff', rough=0.9)
    o = ellipsoid('pf', (0, 0, 0), (1.0, 0.8, 1.0), W_, seg=14, rings=9); smooth(displace(o, 0.18, 0.5, 6), 180)
    for k in range(3):
        a = k * 2.1
        o = ellipsoid('pf%d' % k, (math.cos(a) * 0.55, 0.25, math.sin(a) * 0.55), (0.55, 0.5, 0.55), W_, seg=10, rings=7); smooth(displace(o, 0.1, 0.4, 7 + k), 180)
    rigid('puff', 700, ao=0.6, prev={'dist': 4, 'target': (0, 0, 0)})
if want('nemC'):
    reset(); W_ = mat('nW', '#ffffff', emit=1.6)
    rnd = random.Random(5)
    for k in range(9):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); L = rnd.uniform(0.6, 1.0)
        smooth(cyl('sh%d' % k, tuple(-d * 0.15), tuple(d * L), 0.18, 0.0, W_, seg=5), 0)
    smooth(ellipsoid('c', (0, 0, 0), (0.35, 0.35, 0.35), W_, seg=8, rings=5), 180)
    rigid('nemC', 400, ao=0.0, prev={'dist': 3, 'target': (0, 0, 0)})
