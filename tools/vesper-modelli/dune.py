# Arenia, the planet of the dunes (the sixth world of Approdo su Vesper), modelled in Blender:
#   wormH    the head of the sand worm: an armoured snout with a round mouth full of teeth (origin at the neck, mouth along +z)
#   wormS    one segment of its body (along z, the game strings them along a curve out of the sand)
#   scorp    the dune scorpion: the sciamino's skeleton (body, head, six legs), with two big pincers on the head
#   scorpT   its tail, on its own (origin at the root, it curls up over the back): the game raises it and strikes with it
#   mirror   a solar mirror: a stand half buried in the sand, with a fork on top where the dish turns
#   mirrorP  the dish of the mirror (origin at the pivot, facing +z; white face: the game tints it and lights it)
#   hoodoo   a rock umbrella: a thin pillar of layered rock under a wide cap (white: the rock colour; magenta: the dark layers)
#   dplant   a desert plant: three ribbed barrels with spines and glowing flowers
#   rib      a giant rib bone, arching from the sand up and down again (the game lines them up into a ribcage)
#   skull    the skull of a giant beast, with horns, half sunk in the sand
#   dvH      the Divoradune, the worm of the dunes: its head, an armoured cone with a mouth ring and amber eyes (origin at the neck, +z)
#   dvJ      one of the three jaws of its mouth (origin at the hinge, along +z, on the +y side): the game turns and opens them
#   dvS      a segment of its body: armoured rings and spikes on the back
#   dvSac    an amber sac on its back (white: coloured and lit by the game)
#   dvC      the glowing gullet at the back of its mouth (white: coloured and lit by the game)
#   b_tent   (camp) a shade tent: four poles and a striped awning
#   b_smirror (camp) a small solar mirror on a post that turns sunlight into energy
# Usage: python3 dune.py [names...] [preview]   (no names = all of them)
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
        preview(D + 'du_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def finish(name, target, ao=0.4, prev=None):
    """A piece of the camp (same rules as base.py)."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'base_' + name + '.png', views=p.get('views', ((0.6, 0.35), (2.6, 0.3))), dist=p.get('dist', 5), target=p.get('target', (0, 0.8, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def ring_of(name, z, r, n, h, m, base_r=0.05, lean=0.0, y0=0.0, skip=None):
    """n small cones (teeth or spikes) around the z axis at depth z, radius r, pointing inwards by lean."""
    for k in range(n):
        a = k / n * 2 * math.pi
        if skip and skip(a): continue
        c = Vector((math.cos(a) * r, math.sin(a) * r + y0, z)); tip = c + Vector((-math.cos(a) * lean, -math.sin(a) * lean, h))
        smooth(cyl('%s%d' % (name, k), tuple(c), tuple(tip), base_r, 0.0, m, seg=4), 0)

# =====================================================================
# the sand worm
def worm_mats():
    return (mat('wmA', '#c89a64', rough=0.55), mat('wmD', '#7a5a3a', rough=0.6), mat('wmM', '#8a2e3a', rough=0.5), mat('wmT', '#f4ecd8', rough=0.3),
            mat('wmE', '#ffb040', emit=2.2), mat('wmG', '#ffd27a', emit=0.9))
if want('wormH'):
    reset(); A_, D_, M_, T_, E_, G_ = worm_mats()
    # an armoured snout: plates that grow wider towards the mouth, the mouth a ring with teeth pointing in
    smooth(lathe('snout', [(0.36, -0.15), (0.42, 0.1), (0.48, 0.4), (0.52, 0.7), (0.5, 0.9), (0.44, 1.0), (0.32, 1.02)], A_, seg=14, axis='Z'), 50)
    for k in range(3):
        keep(smooth(torus('band%d' % k, (0, 0, 0.12 + k * 0.28), 0.44 + k * 0.035, 0.05, D_, seg=14, rseg=4, axis='Z'), 180))
    smooth(lathe('maw', [(0.3, 1.0), (0.22, 0.86), (0.12, 0.7), (0.0, 0.62)], M_, seg=12, axis='Z'), 180)
    ring_of('tA', 0.98, 0.32, 10, 0.02, T_, base_r=0.045, lean=0.2)
    ring_of('tB', 0.86, 0.22, 8, 0.02, T_, base_r=0.035, lean=0.13)
    # four little eyes on the sides, a glowing seam on top
    for s in (-1, 1):
        for k in range(2): smooth(ellipsoid('eye%d%d' % (s, k), (0.43 * s, 0.14 - k * 0.12, 0.72 + k * 0.08), (0.045, 0.045, 0.045), E_, seg=6, rings=4), 180)
    for k in range(3): smooth(ellipsoid('sp%d' % k, (0, 0.46 + k * 0.02, 0.2 + k * 0.26), (0.06, 0.08, 0.1), D_, seg=6, rings=4), 180)
    smooth(box('seam', (0, 0.44, 0.55), (0.04, 0.03, 0.6), G_), 0)
    rigid('wormH', 700, ao=0.35, prev={'dist': 2.6, 'target': (0, 0, 0.5)})
if want('wormS'):
    reset(); A_, D_, M_, T_, E_, G_ = worm_mats()
    smooth(lathe('seg', [(0.34, -0.36), (0.42, -0.25), (0.44, 0.0), (0.42, 0.25), (0.34, 0.36)], A_, seg=12, axis='Z'), 50)
    keep(smooth(torus('band', (0, 0, 0.0), 0.44, 0.045, D_, seg=12, rseg=4, axis='Z'), 180))
    smooth(ellipsoid('sp', (0, 0.46, 0.0), (0.06, 0.09, 0.12), D_, seg=6, rings=4), 180)
    for s in (-1, 1): smooth(ellipsoid('gl%d' % s, (0.4 * s, 0.12, 0.0), (0.03, 0.08, 0.14), G_, seg=6, rings=3), 180)
    rigid('wormS', 220, ao=0.3, prev={'dist': 2, 'target': (0, 0, 0)})

# =====================================================================
# the dune scorpion, on the sciamino's skeleton
def sc_leg(name, M, bone, col, tip):
    """A thin scorpion leg in the leg's own space: out along +x, a high knee, a pointed foot."""
    n0 = len(OBJS)
    smooth(tube(name, [(0, 0, 0), (0.22, 0.16, 0), (0.42, 0.24, 0), (0.56, 0.02, 0), (0.64, -0.38, 0)], [0.06, 0.055, 0.045, 0.035, 0.012], col, sides=5, sub=2, bone=bone), 180)
    smooth(cyl(name + 't', (0.63, -0.32, 0), (0.66, -0.46, 0.02), 0.025, 0.0, tip, seg=4, bone=bone), 0)
    for o in OBJS[n0:]: place(o, M)
def sc_mats():
    return (mat('scA', '#9a6a32', rough=0.35), mat('scD', '#4a3018', rough=0.4), mat('scL', '#d8a050', rough=0.35), mat('scE', '#ffe070', emit=2.4),
            mat('scK', '#1a120a'), mat('scG', '#ffb050', emit=1.2))
if want('scorp'):
    reset(); P = POSE['swarm']
    Mb, Mh = P[0]['M'], P[1]['M']
    A_, D_, L_, E_, K_, G_ = sc_mats()
    # the body: overlapping plates that narrow towards the tail, a glowing line down the middle
    for k in range(5):
        z = 0.12 - k * 0.17; w = 0.34 - k * 0.035
        smooth(displace(ellipsoid('pl%d' % k, (0, 0.05 + k * 0.01, z), (w, 0.13, 0.13), A_ if k % 2 == 0 else L_, seg=12, rings=6, bone='body'), 0.01, 0.1, k), 180)
    smooth(ellipsoid('belly', (0, -0.05, -0.15), (0.28, 0.08, 0.42), D_, seg=10, rings=5, bone='body'), 180)
    smooth(box('line', (0, 0.18, -0.2), (0.03, 0.03, 0.7), G_, bone='body'), 0)
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # the head: a flat shield with eyes, and two big pincers forward
    smooth(displace(ellipsoid('hd', (0, 0.0, -0.02), (0.3, 0.12, 0.24), A_, seg=12, rings=6, bone='head'), 0.012, 0.12, 4), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.08 * s, 0.1, 0.12), (0.035, 0.035, 0.035), E_, seg=6, rings=4, bone='head'), 180)
        smooth(ellipsoid('eyeS%d' % s, (0.2 * s, 0.06, 0.08), (0.025, 0.025, 0.025), E_, seg=6, rings=4, bone='head'), 180)
        smooth(tube('arm%d' % s, [(0.2 * s, -0.02, 0.1), (0.36 * s, 0.02, 0.25), (0.36 * s, 0.04, 0.45)], [0.06, 0.055, 0.05], D_, sides=6, sub=2, bone='head'), 180)
        smooth(ellipsoid('claw%d' % s, (0.34 * s, 0.05, 0.58), (0.11, 0.09, 0.17), L_, seg=10, rings=6, bone='head'), 180)
        smooth(cyl('fA%d' % s, (0.29 * s, 0.05, 0.7), (0.27 * s, 0.05, 0.9), 0.05, 0.01, K_, seg=5, bone='head'), 0)
        smooth(cyl('fB%d' % s, (0.4 * s, 0.05, 0.7), (0.35 * s, 0.05, 0.88), 0.045, 0.01, K_, seg=5, bone='head'), 0)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        sc_leg('leg%d' % i, P[2 + i]['M'], 'leg%d' % i, D_ if i % 2 else A_, K_); legs.append('leg%d' % i)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.2), (0, 0, -0.6))}, {"name": "head", "M": Mh, "seg": seg_of(Mh, (0, 0, 0), (0, 0, 0.3))}]
    bones += [{"name": n, "M": P[2 + i]['M'], "seg": seg_of(P[2 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    if PREVIEW:
        apply_budget(1600); preview(D + 'du_scorp.png', views=((0.6, 0.35), (2.4, 0.3), (0, 0.1)), dist=3.4, target=(0, 0.5, 0.1), size=(420, 340))
    else:
        export(D + 'scorp.json', {"bones": bones, "pairs": [], "blend": 0.06, "ao": 0.3, "target": 1600})
if want('scorpT'):
    reset(); A_, D_, L_, E_, K_, G_ = sc_mats()
    # beads along a curve that goes back and then up and forward over the back; the sting at the end
    pts = [(0, 0, 0), (0, 0.12, -0.28), (0, 0.42, -0.46), (0, 0.78, -0.4), (0, 1.02, -0.16), (0, 1.08, 0.12)]
    for k in range(len(pts) - 1):
        a, b = Vector(pts[k]), Vector(pts[k + 1]); c = (a + b) / 2; r = 0.11 - k * 0.012
        o = ellipsoid('bd%d' % k, (0, 0, 0), (r, r, (b - a).length * 0.62), A_ if k % 2 == 0 else L_, seg=8, rings=5)
        q = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
        for v in o.data.vertices: v.co = q @ v.co + c
        smooth(o, 180)
    smooth(ellipsoid('bulb', (0, 1.04, 0.22), (0.1, 0.1, 0.13), G_, seg=8, rings=6), 180)
    smooth(cyl('sting', (0, 1.0, 0.3), (0, 0.84, 0.46), 0.05, 0.0, K_, seg=5), 0)
    rigid('scorpT', 360, ao=0.25, prev={'dist': 2.6, 'target': (0, 0.5, -0.1)})

# =====================================================================
# the solar mirror and its dish
if want('mirror'):
    reset(); S_ = mat('miS', '#b89a74', rough=0.8); M_ = mat('miM', '#6a6a72', rough=0.35); D_ = mat('miD', '#3a3a44', rough=0.4)
    C_ = mat('miC', '#ffb040', emit=1.2); W_ = mat('miW', '#ffffff', emit=0.8)
    o = lathe('sand', [(2.2, -0.3), (2.0, 0.1), (1.3, 0.5), (0.6, 0.75), (0.0, 0.8)], S_, seg=14); smooth(displace(o, 0.06, 0.6, 3), 60)
    smooth(box('base', (0, 0.9, 0), (1.0, 0.5, 1.0), D_, bevel=0.06, taper=(0.8, 0.8)), 35)
    smooth(cyl('post', (0, 1.1, 0), (0, 2.25, 0), 0.16, 0.12, M_, seg=10), 40)
    keep(smooth(torus('gear', (0, 1.3, 0), 0.34, 0.06, M_, seg=14, rseg=4), 180))
    for k in range(10): smooth(box('cog%d' % k, (math.cos(k * 0.628) * 0.4, 1.3, math.sin(k * 0.628) * 0.4), (0.08, 0.1, 0.08), M_), 0)
    for s in (-1, 1):
        smooth(box('fork%d' % s, (1.25 * s, 2.45, 0), (0.12, 0.6, 0.18), M_, bevel=0.02), 35)
        smooth(ellipsoid('pin%d' % s, (1.25 * s, 2.6, 0), (0.09, 0.09, 0.09), C_, seg=6, rings=4), 180)
    smooth(box('yoke', (0, 2.2, 0), (2.6, 0.14, 0.2), M_, bevel=0.02), 35)
    for k in range(4): smooth(box('lt%d' % k, (0, 0.9, 0.51), (0.12, 0.08, 0.02), W_), 0); xform(OBJS[-1], loc=(-0.3 + k * 0.2, 0, 0))
    rigid('mirror', 700, ao=0.45, prev={'dist': 7, 'target': (0, 1.4, 0)})
if want('mirrorP'):
    reset(); F_ = mat('mpF', '#ffffff', emit=0.4, rough=0.05); D_ = mat('mpD', '#3a3a44', rough=0.4); C_ = mat('mpC', '#ffb040', emit=1.0)
    # a hexagonal dish of six facets, slightly concave, with a frame and a sensor in the middle
    R = 1.1
    for k in range(6):
        a0, a1 = k * math.pi / 3, (k + 1) * math.pi / 3
        import bmesh
        bm = bmesh.new(); c = bm.verts.new((0, 0, -0.05)); p0 = bm.verts.new((math.cos(a0) * R, math.sin(a0) * R, 0.06)); p1 = bm.verts.new((math.cos(a1) * R, math.sin(a1) * R, 0.06))
        b0 = bm.verts.new((0, 0, -0.12)); q0 = bm.verts.new((math.cos(a0) * R, math.sin(a0) * R, -0.02)); q1 = bm.verts.new((math.cos(a1) * R, math.sin(a1) * R, -0.02))
        bm.faces.new((c, p0, p1)); bm.faces.new((b0, q1, q0)); bm.faces.new((p0, q0, q1, p1))
        smooth(from_bm('fac%d' % k, bm, F_), 0)
    keep(smooth(torus('frame', (0, 0, 0.02), R * 0.97, 0.07, D_, seg=6, rseg=4, axis='Z'), 0))
    smooth(cyl('hub', (0, 0, -0.1), (0, 0, 0.18), 0.12, 0.1, D_, seg=8), 40)
    smooth(ellipsoid('eye', (0, 0, 0.2), (0.07, 0.07, 0.07), C_, seg=6, rings=4), 180)
    smooth(cyl('axle', (-1.25, 0, -0.05), (1.25, 0, -0.05), 0.06, 0.06, D_, seg=6), 40)
    rigid('mirrorP', 300, ao=0.2, prev={'dist': 4, 'target': (0, 0, 0)})

# =====================================================================
# scenery
if want('hoodoo'):
    reset(); W_ = mat('hdW', '#ffffff', rough=0.85); M_ = mat('hdM', '#ff00ff', rough=0.85)
    prof = [(0.75, -0.4), (0.62, 0.4), (0.5, 1.2), (0.42, 2.0), (0.4, 2.8), (0.5, 3.3), (0.6, 3.6)]
    o = lathe('stem', prof, W_, seg=10); smooth(displace(o, 0.06, 0.4, 5), 40)
    for k, (y, r) in enumerate([(0.5, 0.64), (1.3, 0.52), (2.1, 0.44), (2.8, 0.43)]):
        keep(smooth(torus('ly%d' % k, (0, y, 0), r, 0.06, M_, seg=10, rseg=3), 0))
    o = lathe('cap', [(0.5, 3.5), (1.9, 3.55), (2.5, 3.75), (2.45, 4.05), (1.8, 4.3), (0.8, 4.4), (0.0, 4.42)], W_, seg=14); smooth(displace(o, 0.12, 0.6, 9), 40)
    keep(smooth(torus('capL', (0, 3.85, 0), 2.45, 0.08, M_, seg=14, rseg=3), 0))
    for k in range(5):
        a = k * 1.256 + 0.3
        o = ellipsoid('rk%d' % k, (math.cos(a) * 1.1, 0.0, math.sin(a) * 1.1), (0.35, 0.22, 0.3), W_, seg=6, rings=4); smooth(displace(o, 0.05, 0.2, k), 40)
    rigid('hoodoo', 600, ao=0.5, prev={'dist': 10, 'target': (0, 2.2, 0)})
if want('dplant'):
    reset(); G_ = mat('dpG', '#6a9a5a', rough=0.6); R_ = mat('dpR', '#4a7044', rough=0.6); S_ = mat('dpS', '#f0e8c8', rough=0.4); F_ = mat('dpF', '#ff70b0', emit=1.4)
    for k, (x, z, h, r) in enumerate([(0, 0, 1.1, 0.32), (0.38, 0.12, 0.7, 0.24), (-0.3, 0.25, 0.55, 0.2)]):
        o = lathe('bar%d' % k, [(r * 0.8, 0), (r, h * 0.3), (r * 0.95, h * 0.75), (r * 0.6, h * 0.95), (0, h)], G_, seg=10, c=(x, 0, z)); smooth(o, 40)
        for j in range(5):
            a = j * 1.2566
            smooth(box('rib%d%d' % (k, j), (x + math.cos(a) * r * 0.95, h * 0.5, z + math.sin(a) * r * 0.95), (0.05, h * 0.7, 0.05), R_), 0)
            smooth(cyl('spn%d%d' % (k, j), (x + math.cos(a) * r, h * 0.62, z + math.sin(a) * r), (x + math.cos(a) * (r + 0.12), h * 0.7, z + math.sin(a) * (r + 0.12)), 0.012, 0.0, S_, seg=3), 0)
        smooth(ellipsoid('fl%d' % k, (x, h + 0.02, z), (0.09, 0.06, 0.09), F_, seg=6, rings=4), 180)
    rigid('dplant', 420, ao=0.35, prev={'dist': 3, 'target': (0, 0.5, 0)})
if want('rib'):
    reset(); B_ = mat('rbB', '#e8dcc0', rough=0.6); D_ = mat('rbD', '#b8a888', rough=0.7)
    # from the spine high over the middle down to the sand on one side, bending outwards: the game mirrors it for the other side
    pts = [(0.0, 5.0, 0), (1.4, 4.7, 0), (2.6, 3.8, 0), (3.3, 2.4, 0), (3.5, 1.0, 0), (3.3, -0.6, 0)]
    smooth(tube('bone', pts, [0.3, 0.27, 0.24, 0.2, 0.18, 0.16], B_, sides=7, sub=3), 120)
    smooth(ellipsoid('knob', (0, 5.05, 0), (0.45, 0.4, 0.5), D_, seg=8, rings=5), 180)
    rigid('rib', 300, ao=0.4, prev={'dist': 9, 'target': (1.5, 2.5, 0)})
if want('skull'):
    reset(); B_ = mat('skB', '#e8dcc0', rough=0.6); D_ = mat('skD', '#2a2018', rough=0.9); H_ = mat('skH', '#b8a888', rough=0.6)
    o = ellipsoid('cran', (0, 1.0, -0.4), (1.3, 1.0, 1.4), B_, seg=14, rings=9); smooth(displace(o, 0.05, 0.5, 2), 60)
    o = ellipsoid('snout', (0, 0.6, 1.2), (0.8, 0.6, 1.3), B_, seg=12, rings=8); smooth(displace(o, 0.04, 0.4, 3), 60)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.75 * s, 1.15, 0.45), (0.35, 0.32, 0.3), D_, seg=8, rings=6), 180)
        smooth(tube('horn%d' % s, [(0.9 * s, 1.7, -0.5), (1.8 * s, 2.3, -0.9), (2.4 * s, 2.0, -0.1), (2.5 * s, 2.6, 0.6)], [0.32, 0.24, 0.15, 0.04], H_, sides=7, sub=3), 120)
        for k in range(4): smooth(cyl('tooth%d%d' % (s, k), (0.45 * s, 0.25, 1.4 + k * 0.3), (0.45 * s, -0.15, 1.45 + k * 0.3), 0.08, 0.0, H_, seg=4), 0)
    smooth(ellipsoid('nose', (0, 0.85, 2.3), (0.3, 0.18, 0.12), D_, seg=8, rings=4), 180)
    rigid('skull', 900, ao=0.5, prev={'dist': 8, 'target': (0, 1, 0.3)})

# =====================================================================
# the Divoradune, the worm of the dunes
def dv_mats():
    return (mat('dvA', '#b07a48', rough=0.45), mat('dvD', '#5a3a22', rough=0.5), mat('dvL', '#e0b070', rough=0.45), mat('dvM', '#7a1e2e', rough=0.5),
            mat('dvT', '#f4ecd8', rough=0.3), mat('dvE', '#ffb040', emit=2.4), mat('dvG', '#ffd27a', emit=1.0))
if want('dvH'):
    reset(); A_, D_, L_, M_, T_, E_, G_ = dv_mats()
    smooth(displace(lathe('head', [(1.35, -0.4), (1.45, 0.2), (1.55, 0.9), (1.58, 1.5), (1.45, 2.0), (1.25, 2.25)], A_, seg=18, axis='Z'), 0.04, 0.5, 2), 50)
    for k in range(4): keep(smooth(torus('pl%d' % k, (0, 0, 0.0 + k * 0.55), 1.47 + k * 0.03, 0.09, D_, seg=18, rseg=4, axis='Z'), 180))
    smooth(lathe('rim', [(1.28, 2.2), (1.32, 2.4), (1.15, 2.5), (1.0, 2.35)], L_, seg=18, axis='Z'), 60)
    smooth(lathe('throat', [(1.0, 2.35), (0.8, 2.0), (0.5, 1.6), (0.0, 1.45)], M_, seg=14, axis='Z'), 180)
    ring_of('tth', 2.32, 0.95, 14, 0.05, T_, base_r=0.09, lean=0.4)
    # eyes in a ring around the head, a crest of spikes on top
    for k in range(6):
        a = math.pi / 2 + (k - 2.5) * 0.42
        smooth(ellipsoid('eye%d' % k, (math.cos(a) * 1.5, math.sin(a) * 1.5, 1.55), (0.12, 0.12, 0.12), E_, seg=8, rings=5), 180)
    for k in range(4): smooth(cyl('cr%d' % k, (0, 1.45, 0.1 + k * 0.5), (0, 2.1 - k * 0.1, -0.1 + k * 0.5), 0.2, 0.02, D_, seg=5), 0)
    for s in (-1, 1): smooth(box('seam%d' % s, (0.9 * s, 1.15, 0.8), (0.06, 0.06, 1.2), G_), 0); xform(OBJS[-1], rot=(0, 0, -0.65 * s), pivot=(0.9 * s, 1.15, 0.8))
    rigid('dvH', 1600, ao=0.45, prev={'dist': 9, 'target': (0, 0, 1)})
if want('dvJ'):
    reset(); A_, D_, L_, M_, T_, E_, G_ = dv_mats()
    import bmesh
    # a curved plate covering a third of the mouth: thin, wider at the root, a row of teeth on the inside
    bm = bmesh.new(); rows = []
    for i in range(6):
        t = i / 5; z = t * 1.5; R = 1.2 - t * 0.55; span = 1.0 - t * 0.45
        row = []
        for j in range(7):
            a = math.pi / 2 + (j / 6 - 0.5) * span * 2
            row.append((bm.verts.new((math.cos(a) * R, math.sin(a) * R, z)), bm.verts.new((math.cos(a) * (R - 0.14), math.sin(a) * (R - 0.14), z))))
        rows.append(row)
    for i in range(5):
        for j in range(6):
            bm.faces.new((rows[i][j][0], rows[i][j + 1][0], rows[i + 1][j + 1][0], rows[i + 1][j][0]))
            bm.faces.new((rows[i][j][1], rows[i + 1][j][1], rows[i + 1][j + 1][1], rows[i][j + 1][1]))
    for i in range(5):
        for j in (0, 6):
            a, b = rows[i][j], rows[i + 1][j]
            bm.faces.new((a[0], b[0], b[1], a[1]) if j == 0 else (a[0], a[1], b[1], b[0]))
    for j in range(6):
        a, b = rows[5][j], rows[5][j + 1]; bm.faces.new((a[0], a[1], b[1], b[0]))
    smooth(from_bm('plate', bm, A_), 40)
    for j in range(5):
        a = math.pi / 2 + (j / 4 - 0.5) * 1.2
        for i, z in enumerate((0.4, 0.9)):
            R = 1.2 - z / 1.5 * 0.55 - 0.14
            c = Vector((math.cos(a) * R, math.sin(a) * R, z)); tip = c + Vector((-math.cos(a) * 0.3, -math.sin(a) * 0.3, 0.12))
            smooth(cyl('t%d%d' % (j, i), tuple(c), tuple(tip), 0.07, 0.0, T_, seg=4), 0)
    smooth(box('vein', (0, 1.25, 0.6), (0.05, 0.04, 1.0), G_), 0); xform(OBJS[-1], rot=(-0.33, 0, 0), pivot=(0, 1.2, 0.0))
    rigid('dvJ', 420, ao=0.3, prev={'dist': 5, 'target': (0, 0.6, 0.7)})
if want('dvS'):
    reset(); A_, D_, L_, M_, T_, E_, G_ = dv_mats()
    smooth(displace(lathe('seg', [(1.15, -0.85), (1.38, -0.6), (1.45, 0.0), (1.38, 0.6), (1.15, 0.85)], A_, seg=16, axis='Z'), 0.03, 0.4, 5), 50)
    for z in (-0.45, 0.45): keep(smooth(torus('b%d' % int(z * 10), (0, 0, z), 1.42, 0.08, D_, seg=16, rseg=4, axis='Z'), 180))
    for k in range(3):
        a = math.pi / 2 + (k - 1) * 0.55
        smooth(cyl('sp%d' % k, (math.cos(a) * 1.3, math.sin(a) * 1.3, 0), (math.cos(a) * 2.0, math.sin(a) * 2.0, -0.35), 0.18, 0.0, D_, seg=5), 0)
    for s in (-1, 1): smooth(ellipsoid('gl%d' % s, (1.36 * s, 0.25, 0), (0.06, 0.2, 0.38), G_, seg=6, rings=3), 180)
    smooth(ellipsoid('belly', (0, -1.05, 0), (0.9, 0.42, 0.8), L_, seg=10, rings=5), 180)
    rigid('dvS', 600, ao=0.4, prev={'dist': 7, 'target': (0, 0, 0)})
if want('dvSac'):
    reset(); W_ = mat('dsW', '#ffffff', emit=1.0); R_ = mat('dsR', '#5a3a22', rough=0.5)
    smooth(displace(ellipsoid('sac', (0, 0.32, 0), (0.55, 0.45, 0.6), W_, seg=12, rings=8), 0.04, 0.2, 3), 180)
    keep(smooth(torus('lip', (0, 0.05, 0), 0.55, 0.12, R_, seg=12, rseg=4), 180))
    for k in range(5):
        a = k * 1.2566
        smooth(tube('vn%d' % k, [(math.cos(a) * 0.15, 0.7, math.sin(a) * 0.15), (math.cos(a) * 0.45, 0.45, math.sin(a) * 0.45), (math.cos(a) * 0.55, 0.12, math.sin(a) * 0.55)], [0.035, 0.03, 0.02], R_, sides=4, sub=2), 180)
    rigid('dvSac', 300, ao=0.2, prev={'dist': 3, 'target': (0, 0.3, 0)})
if want('dvC'):
    reset(); W_ = mat('dcW', '#ffffff', emit=1.3); R_ = mat('dcR', '#7a1e2e', rough=0.5)
    smooth(displace(ellipsoid('c', (0, 0, 0), (0.55, 0.55, 0.45), W_, seg=12, rings=8), 0.05, 0.15, 4), 180)
    for k in range(6):
        a = k * math.pi / 3
        smooth(tube('rv%d' % k, [(math.cos(a) * 0.5, math.sin(a) * 0.5, -0.1), (math.cos(a) * 0.7, math.sin(a) * 0.7, -0.35), (math.cos(a) * 0.8, math.sin(a) * 0.8, -0.7)], [0.08, 0.06, 0.03], R_, sides=4, sub=2), 180)
    rigid('dvC', 300, ao=0.15, prev={'dist': 3, 'target': (0, 0, 0)})

# =====================================================================
# the camp: shade tent and solar mirror (same style as the base: white panels, orange stripes, cyan lights)
def bmats():
    return (mat('hull', '#d8dee8', rough=0.4), mat('stripe', '#ff8a3a', rough=0.45), mat('dark', '#3a4250'), mat('metal', '#5a6676', rough=0.35),
            mat('cyan', '#7ef0d8', emit=1.3), mat('cloth', '#f2e6cc', rough=0.7), mat('mirror', '#c8e8ff', emit=0.4, rough=0.05))
if want('b_tent'):
    reset(); H_, S_, K_, M_, C_, W_, R_ = bmats()
    for sx in (-1, 1):
        for sz in (-1, 1):
            h = 2.5 if sz > 0 else 2.1
            smooth(cyl('pole%d%d' % (sx, sz), (sx * 1.6, -0.2, sz * 1.6), (sx * 1.6, h, sz * 1.6), 0.06, 0.05, M_, seg=6), 40)
            smooth(cyl('peg%d%d' % (sx, sz), (sx * 2.2, -0.2, sz * 2.2), (sx * 2.2, 0.2, sz * 2.2), 0.05, 0.03, K_, seg=4), 40)
            smooth(cyl('rope%d%d' % (sx, sz), (sx * 1.6, h, sz * 1.6), (sx * 2.2, 0.15, sz * 2.2), 0.015, 0.015, K_, seg=3), 0)
    import bmesh
    bm = bmesh.new(); n = 6; grid = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            x = -1.75 + 3.5 * i / n; z = -1.75 + 3.5 * j / n; y = 2.15 + 0.4 * (j / n) - 0.12 * math.sin(i / n * math.pi) * math.sin(j / n * math.pi)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(n):
        for j in range(n): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    smooth(from_bm('awning', bm, W_), 180)
    for k in range(3): smooth(box('str%d' % k, (-1.17 + k * 1.17, 2.37, 0), (0.25, 0.03, 3.5), S_), 0); xform(OBJS[-1], rot=(math.atan2(0.4, 3.5), 0, 0), pivot=(-1.17 + k * 1.17, 2.35, 0))
    smooth(box('mat', (0, 0.04, 0), (2.4, 0.06, 2.4), S_, bevel=0.02), 35)
    smooth(ellipsoid('lamp', (0, 2.0, 0), (0.1, 0.1, 0.1), C_, seg=6, rings=4), 180)
    finish('b_tent', 320, ao=0.4, prev={'dist': 7, 'target': (0, 1.2, 0)})
if want('b_smirror'):
    reset(); H_, S_, K_, M_, C_, W_, R_ = bmats()
    smooth(box('box', (0, 0.4, 0), (1.0, 0.7, 0.9), H_, bevel=0.06), 35)
    smooth(box('str', (0, 0.3, 0.46), (0.8, 0.08, 0.02), S_), 0)
    smooth(ellipsoid('led', (0.3, 0.6, 0.46), (0.05, 0.05, 0.02), C_, seg=6, rings=4), 180)
    smooth(cyl('post', (0, 0.75, 0), (0, 1.9, 0), 0.08, 0.06, M_, seg=8), 40)
    smooth(box('frame', (0, 2.2, 0.1), (1.5, 1.1, 0.08), K_, bevel=0.02), 35); xform(OBJS[-1], rot=(-0.6, 0, 0), pivot=(0, 2.0, 0))
    smooth(box('face', (0, 2.2, 0.15), (1.38, 0.98, 0.03), R_), 0); xform(OBJS[-1], rot=(-0.6, 0, 0), pivot=(0, 2.0, 0))
    smooth(cyl('coll', (0, 0.8, 0.5), (0, 1.5, 1.1), 0.03, 0.03, M_, seg=4), 0)
    smooth(ellipsoid('cup', (0, 1.55, 1.15), (0.1, 0.1, 0.1), mat('amb', '#ffb040', emit=1.4), seg=6, rings=4), 180)
    finish('b_smirror', 260, ao=0.35, prev={'dist': 5, 'target': (0, 1.2, 0)})
