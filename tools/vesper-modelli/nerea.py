# Nerea, the planet of the tides (the second world of Approdo su Vesper), modelled in Blender:
#   crab     the "chela": a crab with a wide carapace and two big claws held in front like a shield; it has the
#            sciamino's skeleton (body, head, six legs), so it moves with the sciamino's clips; the claws are on the head
#   eelH     the head of the "anguilla di marea" (open jaws, glowing eyes, a fin crest), facing +z
#   eelS     one segment of its body (the game strings six of them, smaller and smaller, out of the water)
#   levH     the head of the Leviathan of the tides: armoured skull, four eyes, open jaws with teeth, horns and barbels
#   levS     one armoured segment of its neck (plates, spikes on the back, a glowing stripe on each side)
#   levG     a gill sac (white: the game colours it and makes it glow)
#   levC     the pearl in the crest of the head, the weak spot of the second and third phase
#   kelp     a tall alga with wide leaves (white: tinted by the game)
#   coral0   a branching coral (white, glowing a little at the tips)
#   coral1   a fan coral (magenta: the second colour of the game)
#   palm     a palm tree of the islands, curved trunk and drooping fronds (white leaves, magenta trunk)
#   shellB   the lower valve of a giant clam (the pearl inside is drawn by the game)
#   shellL   the upper valve, hinged at the back (origin at the hinge): the game opens it at low tide
# Usage: python3 nerea.py [names...] [preview]   (no names = all of them)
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
        preview(D + 'ne_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

# =====================================================================
# the crab, on the sciamino's skeleton
def crab_leg(name, M, bone, col, colK, tip):
    """A crab leg in the leg's own space: out along +x, a high knee, a pointed foot."""
    n0 = len(OBJS)
    smooth(tube(name, [(0, 0, 0), (0.17, 0.1, 0), (0.36, 0.17, 0), (0.5, 0.0, 0), (0.58, -0.38, 0)], [0.07, 0.065, 0.055, 0.04, 0.012], col, sides=6, sub=2, bone=bone), 180)
    smooth(ellipsoid(name + 'k', (0.36, 0.17, 0), (0.07, 0.07, 0.07), colK, seg=8, rings=5, bone=bone), 180)
    smooth(cyl(name + 't', (0.57, -0.32, 0), (0.59, -0.46, 0), 0.025, 0.0, tip, seg=5, bone=bone), 0)
    for o in OBJS[n0:]: place(o, M)

if want('crab'):
    reset(); P = POSE['swarm']
    Mb, Mh = P[0]['M'], P[1]['M']
    shell = mat('shellC', '#d0603e', rough=0.35); shellD = mat('shellD', '#8a3028', rough=0.4); pale = mat('pale', '#f0d8b0', rough=0.6)
    spot = mat('spotC', '#5ff0e0', emit=1.4); eye = mat('eyeC', '#ffd040', emit=2.0); tip = mat('tipC', '#2a1a1a')
    # carapace (body space): wide and flat, with a ridge, knobs and spines along the front edge
    cp = ellipsoid('cara', (0, 0.06, -0.05), (0.62, 0.24, 0.48), shell, seg=18, rings=9, bone='body'); smooth(displace(cp, 0.04, 0.22, 5), 180)
    smooth(ellipsoid('under', (0, -0.08, -0.05), (0.52, 0.12, 0.4), pale, seg=12, rings=6, bone='body'), 180)
    smooth(ellipsoid('ridge', (0, 0.22, -0.08), (0.12, 0.1, 0.34), shellD, seg=10, rings=6, bone='body'), 180)
    for k in range(5):
        a = -0.9 + k * 0.45
        smooth(cyl('spn%d' % k, (math.sin(a) * 0.58, 0.08, math.cos(a) * 0.42 - 0.05), (math.sin(a) * 0.74, 0.12, math.cos(a) * 0.52 - 0.05), 0.05, 0.0, shellD, seg=5, bone='body'), 0)
    for s in (-1, 1):
        for k in range(3):
            smooth(ellipsoid('kn%d%d' % (s, k), (0.22 * s + 0.08 * k * s, 0.24 - 0.03 * k, 0.05 - 0.17 * k), (0.06, 0.04, 0.06), spot, seg=6, rings=4, bone='body'), 180)
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # head space: the mouth plates, eyes on stalks and the two big claws held in front
    smooth(ellipsoid('mouth', (0, -0.02, -0.08), (0.2, 0.12, 0.12), shellD, seg=10, rings=6, bone='head'), 180)
    for s in (-1, 1):
        smooth(tube('stalk%d' % s, [(0.09 * s, 0.0, -0.1), (0.12 * s, 0.15, -0.06), (0.14 * s, 0.26, -0.04)], [0.03, 0.025, 0.02], shellD, sides=5, sub=2, bone='head'), 180)
        smooth(ellipsoid('eye%d' % s, (0.14 * s, 0.29, -0.03), (0.05, 0.05, 0.05), eye, seg=8, rings=5, bone='head'), 180)
        # arm, wrist, the big palm and two fingers that close in front
        smooth(tube('arm%d' % s, [(0.16 * s, -0.05, -0.15), (0.42 * s, 0.02, -0.05), (0.5 * s, 0.05, 0.16)], [0.08, 0.07, 0.07], shell, sides=6, sub=2, bone='head'), 180)
        pm = ellipsoid('palm%d' % s, (0.44 * s, 0.08, 0.36), (0.17, 0.16, 0.26), shell, seg=12, rings=8, bone='head'); smooth(displace(pm, 0.02, 0.15, 7 + s), 180)
        smooth(tube('fing%d' % s, [(0.5 * s, 0.14, 0.55), (0.42 * s, 0.16, 0.74), (0.3 * s, 0.12, 0.82)], [0.075, 0.05, 0.01], shellD, sides=5, sub=2, bone='head'), 180)
        smooth(tube('thum%d' % s, [(0.36 * s, 0.0, 0.55), (0.32 * s, -0.02, 0.7), (0.24 * s, 0.03, 0.78)], [0.06, 0.04, 0.01], pale, sides=5, sub=2, bone='head'), 180)
        smooth(ellipsoid('cs%d' % s, (0.5 * s, 0.2, 0.3), (0.05, 0.03, 0.05), spot, seg=6, rings=4, bone='head'), 180)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        crab_leg('leg%d' % i, P[2 + i]['M'], 'leg%d' % i, shell if i % 2 else shellD, pale, tip); legs.append('leg%d' % i)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.2), (0, 0, -0.6))}, {"name": "head", "M": Mh, "seg": seg_of(Mh, (0, 0, 0), (0, 0, 0.3))}]
    bones += [{"name": n, "M": P[2 + i]['M'], "seg": seg_of(P[2 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    if PREVIEW:
        apply_budget(1600); preview(D + 'ne_crab.png', views=((0.6, 0.35), (2.4, 0.3), (0, 0.1)), dist=3.4, target=(0, 0.4, 0.1), size=(420, 340))
    else:
        export(D + 'crab.json', {"bones": bones, "pairs": [], "blend": 0.06, "ao": 0.3, "target": 1600})

# =====================================================================
# the eel of the tides: head and one body segment, facing +z
def eel_mats():
    return (mat('eelB', '#1d3a5c', rough=0.3), mat('eelP', '#7ac8c0', rough=0.45), mat('eelS', '#5ff8ff', emit=1.6),
            mat('eelE', '#ffe040', emit=2.4), mat('tooth', '#f4eee0'), mat('maw', '#5a1830', emit=0.3))
if want('eelH'):
    reset(); B_, Pl, Sp, Ey, To, Mw = eel_mats()
    smooth(displace(ellipsoid('skull', (0, 0.08, 0.15), (0.32, 0.26, 0.55), B_, seg=14, rings=9), 0.02, 0.2, 3), 180)
    smooth(ellipsoid('snout', (0, 0.05, 0.62), (0.2, 0.13, 0.25), B_, seg=10, rings=6), 180)
    jaw = ellipsoid('jaw', (0, -0.14, 0.42), (0.24, 0.09, 0.42), Pl, seg=12, rings=6); xform(jaw, rot=(0.35, 0, 0), pivot=(0, -0.05, 0.05)); smooth(jaw, 180)
    smooth(ellipsoid('maw', (0, -0.06, 0.5), (0.17, 0.07, 0.3), Mw, seg=10, rings=5), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.21 * s, 0.17, 0.45), (0.07, 0.07, 0.08), Ey, seg=8, rings=5), 180)
        for k in range(4):
            smooth(cyl('tu%d%d' % (s, k), (0.13 * s, 0.0, 0.42 + k * 0.1), (0.12 * s, -0.09, 0.42 + k * 0.1), 0.025, 0.0, To, seg=4), 0)
            smooth(cyl('tl%d%d' % (s, k), (0.13 * s, -0.12, 0.4 + k * 0.08), (0.12 * s, -0.02, 0.38 + k * 0.08), 0.022, 0.0, To, seg=4), 0)
        smooth(ellipsoid('gl%d' % s, (0.28 * s, 0.0, -0.05), (0.04, 0.1, 0.12), Sp, seg=6, rings=4), 180)
        smooth(tube('whisk%d' % s, [(0.16 * s, -0.02, 0.7), (0.32 * s, -0.12, 0.8), (0.45 * s, -0.3, 0.72)], [0.02, 0.012, 0.004], Pl, sides=4, sub=2), 180)
    # a fin crest along the top of the head
    smooth(skin('crest', [(0, 0.3, 0.3), (0, 0.42, 0.0), (0, 0.38, -0.3)], [(0, 1), (1, 2)], [(0.02, 0.12), (0.02, 0.16), (0.02, 0.05)], Sp, subsurf=1), 180)
    rigid('eelH', 700, ao=0.3, prev={'dist': 2.4, 'target': (0, 0.05, 0.25)})
if want('eelS'):
    reset(); B_, Pl, Sp, Ey, To, Mw = eel_mats()
    smooth(ellipsoid('seg', (0, 0, 0), (0.3, 0.28, 0.48), B_, seg=12, rings=8), 180)
    smooth(ellipsoid('bel', (0, -0.12, 0), (0.22, 0.16, 0.4), Pl, seg=10, rings=6), 180)
    smooth(skin('fin', [(0, 0.26, 0.3), (0, 0.42, 0.0), (0, 0.3, -0.35)], [(0, 1), (1, 2)], [(0.015, 0.06), (0.015, 0.12), (0.015, 0.04)], Sp, subsurf=1), 180)
    for s in (-1, 1):
        for k in range(2): smooth(ellipsoid('sp%d%d' % (s, k), (0.28 * s, 0.05, 0.18 - k * 0.32), (0.03, 0.06, 0.07), Sp, seg=6, rings=4), 180)
    rigid('eelS', 300, ao=0.25, prev={'dist': 2.0, 'target': (0, 0, 0)})

# =====================================================================
# the Leviathan of the tides
def lev_mats():
    return (mat('levB', '#1e4a52', rough=0.35), mat('levP', '#2f747a', rough=0.3), mat('levU', '#d8c8a8', rough=0.55),
            mat('levG', '#7ef0ff', emit=1.8), mat('levE', '#ffb040', emit=2.6), mat('levT', '#f4eee0'), mat('levM', '#4a1028', emit=0.4), mat('levH', '#c8b890', rough=0.4))
if want('levH'):
    reset(); Bd, Pt, Un, Gl, Ey, To, Mw, Hn = lev_mats()
    # skull: origin at the neck joint, the head reaches out along +z
    sk = ellipsoid('skull', (0, 0.35, 1.5), (1.15, 0.9, 1.8), Bd, seg=18, rings=11); smooth(displace(sk, 0.08, 0.6, 4), 180)
    for k in range(4):
        pl = ellipsoid('pl%d' % k, (0, 0.85 - k * 0.05, 2.4 - k * 0.6), (0.85 - k * 0.05, 0.38, 0.45), Pt, seg=12, rings=6); smooth(displace(pl, 0.05, 0.4, 10 + k), 180)
    smooth(ellipsoid('snout', (0, 0.25, 3.1), (0.7, 0.5, 0.75), Bd, seg=14, rings=8), 180)
    jw = ellipsoid('jaw', (0, -0.55, 2.2), (0.95, 0.38, 1.45), Un, seg=14, rings=8); xform(jw, rot=(0.32, 0, 0), pivot=(0, -0.3, 0.6)); smooth(jw, 180)
    smooth(ellipsoid('maw', (0, -0.25, 2.5), (0.7, 0.3, 1.0), Mw, seg=12, rings=6), 180)
    for s in (-1, 1):
        for k in range(6):
            z = 2.0 + k * 0.28; x = (0.68 - k * 0.06) * s
            smooth(cyl('tu%d%d' % (s, k), (x, 0.05, z), (x * 0.96, -0.4, z + 0.05), 0.09, 0.0, To, seg=5), 0)
            smooth(cyl('tl%d%d' % (s, k), (x * 0.95, -0.85, z - 0.25), (x * 0.92, -0.42, z - 0.15), 0.08, 0.0, To, seg=5), 0)
        # two pairs of eyes, a horn sweeping back and two long barbels
        smooth(ellipsoid('eye%d' % s, (0.85 * s, 0.6, 2.35), (0.18, 0.16, 0.2), Ey, seg=10, rings=6), 180)
        smooth(ellipsoid('eye2%d' % s, (0.95 * s, 0.4, 1.8), (0.11, 0.1, 0.12), Ey, seg=8, rings=5), 180)
        smooth(tube('horn%d' % s, [(0.6 * s, 0.9, 1.2), (0.9 * s, 1.4, 0.4), (1.0 * s, 1.6, -0.6), (0.9 * s, 1.5, -1.3)], [0.24, 0.17, 0.08, 0.01], Hn, sides=6, sub=2), 180)
        smooth(tube('barb%d' % s, [(0.55 * s, -0.1, 3.3), (1.0 * s, -0.5, 3.4), (1.5 * s, -1.2, 3.0), (1.7 * s, -2.0, 2.4)], [0.08, 0.06, 0.04, 0.01], Gl, sides=5, sub=2), 180)
        for k in range(3): smooth(ellipsoid('gs%d%d' % (s, k), (1.08 * s, 0.1, 1.0 - k * 0.35), (0.06, 0.22, 0.09), Gl, seg=6, rings=4), 180)
    # the socket of the pearl on the crest: a ring of horn
    keep(smooth(torus('sock', (0, 1.05, 1.5), 0.38, 0.1, Hn, seg=14, rseg=5), 180))
    rigid('levH', 3200, ao=0.6, prev={'dist': 8, 'target': (0, 0.3, 1.6)})
if want('levS'):
    reset(); Bd, Pt, Un, Gl, Ey, To, Mw, Hn = lev_mats()
    smooth(displace(ellipsoid('seg', (0, 0, 0), (1.25, 1.15, 1.35), Bd, seg=16, rings=10), 0.06, 0.6, 2), 180)
    smooth(ellipsoid('bel', (0, -0.55, 0), (0.95, 0.65, 1.15), Un, seg=12, rings=7), 180)
    for k in range(2):
        pl = ellipsoid('pl%d' % k, (0, 0.62, 0.45 - k * 0.8), (1.05, 0.55, 0.55), Pt, seg=12, rings=6); xform(pl, rot=(-0.25, 0, 0), pivot=(0, 0.6, 0.45 - k * 0.8)); smooth(displace(pl, 0.05, 0.4, 7 + k), 180)
        smooth(cyl('spk%d' % k, (0, 1.05, 0.4 - k * 0.8), (0, 1.75, -0.05 - k * 0.8), 0.22, 0.0, Hn, seg=6), 0)
    for s in (-1, 1):
        smooth(tube('str%d' % s, [(1.2 * s, 0.05, 0.9), (1.3 * s, 0.0, 0.0), (1.2 * s, 0.05, -0.9)], [0.06, 0.08, 0.06], Gl, sides=5, sub=2), 180)
    rigid('levS', 1100, ao=0.5, prev={'dist': 6, 'target': (0, 0.2, 0)})
if want('levG'):
    reset()
    w = mat('gw', '#ffffff', emit=1.0); r = mat('gr', '#d0c0b0', rough=0.5)
    smooth(ellipsoid('sac', (0, 0, 0), (0.55, 0.7, 0.6), w, seg=12, rings=8), 180)
    for k in range(4): keep(smooth(torus('rib%d' % k, (0, -0.45 + k * 0.3, 0), 0.5 - abs(k - 1.5) * 0.12, 0.05, r, seg=12, rseg=4), 180))
    rigid('levG', 500, ao=0.2, prev={'dist': 3, 'target': (0, 0, 0)})
if want('levC'):
    reset()
    w = mat('pw', '#e8fcff', emit=1.6)
    o = ellipsoid('pearl', (0, 0, 0), (0.42, 0.42, 0.42), w, seg=14, rings=9); smooth(displace(o, 0.03, 0.2, 3), 180)
    rigid('levC', 300, ao=0.1, prev={'dist': 2, 'target': (0, 0, 0)})

# =====================================================================
# scenery of the islands
if want('kelp'):
    reset(); A = mat('kA', '#ffffff'); Bm = mat('kB', '#ff00ff')
    smooth(tube('stem', [(0, 0, 0), (0.15, 1.0, 0.05), (-0.1, 2.0, 0.1), (0.1, 3.0, -0.05), (0, 3.8, 0)], [0.07, 0.06, 0.05, 0.04, 0.02], Bm, sides=5, sub=2), 180)
    for k in range(7):
        y = 0.5 + k * 0.48; a = k * 2.3; L = 0.9 - k * 0.06
        lf = skin('lf%d' % k, [(0, y, 0), (math.cos(a) * L * 0.5, y + 0.25, math.sin(a) * L * 0.5), (math.cos(a) * L, y + 0.1, math.sin(a) * L)], [(0, 1), (1, 2)], [(0.2, 0.015), (0.34, 0.015), (0.06, 0.01)], A, subsurf=1)
        smooth(lf, 180)
    smooth(ellipsoid('blad', (0, 3.85, 0), (0.12, 0.18, 0.12), A, seg=8, rings=5), 180)
    rigid('kelp', 520, ao=0.3, prev={'dist': 6, 'target': (0, 1.9, 0)})
if want('coral0'):
    reset(); A = mat('cA', '#ffffff', emit=0.0); Ae = mat('cAe', '#ffffff', emit=0.8)
    rnd = random.Random(4)
    def branch(p, d, L, r, depth):
        q = (p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L)
        smooth(tube('b', [p, ((p[0] + q[0]) / 2 + rnd.uniform(-0.05, 0.05), (p[1] + q[1]) / 2, (p[2] + q[2]) / 2), q], [r, r * 0.85, r * 0.7], A, sides=5, sub=1), 180)
        if depth == 0: smooth(ellipsoid('tip', q, (r * 1.1, r * 1.1, r * 1.1), Ae, seg=6, rings=4), 180); return
        for k in range(2):
            a = rnd.uniform(0, 6.28); nd = Vector((d[0] + math.cos(a) * 0.6, d[1], d[2] + math.sin(a) * 0.6)).normalized()
            branch(q, tuple(nd), L * 0.72, r * 0.7, depth - 1)
    for k in range(3):
        a = k * 2.1; branch((0, 0, 0), tuple(Vector((math.cos(a) * 0.4, 1, math.sin(a) * 0.4)).normalized()), 0.55, 0.09, 2)
    rigid('coral0', 700, ao=0.3, prev={'dist': 3, 'target': (0, 0.6, 0)})
if want('coral1'):
    reset(); Bm = mat('fB', '#ff00ff'); Be = mat('fBe', '#ff00ff', emit=0.5)
    o = lathe('fan', [(0.0, 0.0), (0.12, 0.1), (0.5, 0.6), (0.9, 1.1), (1.05, 1.4), (0.85, 1.68), (0.45, 1.82), (0.0, 1.86)], Bm, seg=14, scale=(1, 0.12))
    smooth(displace(o, 0.05, 0.25, 9), 180)
    for k in range(5):
        a = -0.8 + k * 0.4
        smooth(tube('rib%d' % k, [(0, 0.05, 0), (math.sin(a) * 0.5, 0.6, 0.06), (math.sin(a) * 1.0, 1.3, 0.08)], [0.04, 0.03, 0.02], Be, sides=4, sub=2), 180)
    rigid('coral1', 500, ao=0.3, prev={'dist': 3.5, 'target': (0, 0.7, 0), 'views': ((0.2, 0.2), (2.6, 0.25))})
if want('palm'):
    reset(); A = mat('pA', '#ffffff'); Bm = mat('pB', '#ff00ff')
    pts = [(0, 0, 0), (0.3, 1.5, 0), (0.9, 3.0, 0), (1.7, 4.2, 0)]
    smooth(tube('trunk', pts, [0.28, 0.22, 0.18, 0.15], Bm, sides=7, sub=3), 180)
    top = Vector((1.7, 4.2, 0))
    for k in range(7):
        a = k / 7 * 6.28 + 0.2; d = Vector((math.cos(a), 0, math.sin(a)))
        p1 = top + d * 1.0 + Vector((0, 0.45, 0)); p2 = top + d * 2.0 + Vector((0, 0.1, 0)); p3 = top + d * 2.7 + Vector((0, -0.6, 0))
        smooth(skin('fr%d' % k, [tuple(top), tuple(p1), tuple(p2), tuple(p3)], [(0, 1), (1, 2), (2, 3)], [(0.05, 0.02), (0.32, 0.02), (0.26, 0.02), (0.03, 0.01)], A, subsurf=1), 180)
    for k in range(3): smooth(ellipsoid('nut%d' % k, (1.7 + math.cos(k * 2.1) * 0.2, 4.0, math.sin(k * 2.1) * 0.2), (0.16, 0.18, 0.16), mat('nut', '#ffd27a', emit=0.6), seg=8, rings=5), 180)
    rigid('palm', 900, ao=0.4, prev={'dist': 9, 'target': (1, 2.5, 0)})
def valve(name, up, m, rim):
    """A giant clam valve: a scalloped dome, hinge at z = -1 (y up for the lid, down for the base)."""
    bm_o = lathe(name, [(0.0, 0.0), (0.45, 0.06), (0.8, 0.2), (1.05, 0.42), (1.15, 0.55)], m, seg=24, scale=(1, 0.85))
    # ribs: push the surface in and out around the circle (the scallops), then flip for the base
    for v in bm_o.data.vertices:
        a = math.atan2(v.co.z, v.co.x); r = math.hypot(v.co.x, v.co.z)
        k = 1 + 0.06 * math.cos(a * 11) * min(1, r)
        v.co.x *= k; v.co.z *= k; v.co.y = (0.55 - v.co.y) * (1 if up else -1) * 1.1
    if not up: bm_o.data.flip_normals()
    smooth(bm_o, 180)
    keep(smooth(torus(name + 'r', (0, 0, 0), 1.1, 0.07, rim, seg=24, rseg=4), 180)); xform(OBJS[-1], scale=(1, 1, 0.85))
    for o in OBJS: xform(o, loc=(0, 0, 1.0 * 0.85))   # hinge at z = 0
if want('shellB'):
    reset(); m = mat('clam', '#c8b8d8', rough=0.35); rim = mat('clamR', '#7ef0d8', emit=1.0); inner = mat('clamI', '#f4e8f0', rough=0.2)
    valve('lo', False, m, rim)
    smooth(ellipsoid('inner', (0, 0.0, 0.85), (0.95, 0.12, 0.8), inner, seg=14, rings=6), 180)
    for o in OBJS: xform(o, loc=(0, 0.62, 0))
    rigid('shellB', 900, ao=0.4, prev={'dist': 4, 'target': (0, 0.4, 0.8)})
if want('shellL'):
    reset(); m = mat('clam', '#c8b8d8', rough=0.35); rim = mat('clamR', '#7ef0d8', emit=1.0)
    valve('up', True, m, rim)
    rigid('shellL', 700, ao=0.4, prev={'dist': 4, 'target': (0, 0.3, 0.8)})
