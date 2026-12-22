# The objects of Approdo su Vesper, modelled in Blender: the ship (whole and crashed), the mining drone,
# the beacon, the pylon, the four ship pieces, the crate and the pieces of the ancient ruins.
# They do not move by themselves: each one is a single piece ("obj" bone) that the game places as it is.
# Usage: python3 oggetti.py [names...] [preview]   (no names = all of them)
import sys, json, math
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

def keep(o): o["keep"] = True; return o

def finish(name, target, ao=0.4, prev=None):
    """Exports the object as one rigid piece, or renders its preview."""
    for o in OBJS: o["bone"] = "obj"
    if PREVIEW:
        apply_budget(target); p = prev or {}
        preview(D + 'obj_' + name + '.png', views=p.get('views', ((0.6, 0.3), (2.6, 0.25))), dist=p.get('dist', 4), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (480, 400)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def mats():
    global hull, hullD, stripe, glass, dark, metal, cyan, amber, white, glowC
    hull = mat('hull', '#d8dee8', rough=0.4); hullD = mat('hullD', '#9aa4b4', rough=0.4); stripe = mat('stripe', '#ff8a3a', rough=0.45)
    glass = mat('glass', '#2a4a6a', emit=0.15, rough=0.1); dark = mat('dark', '#3a4250'); metal = mat('metal', '#5a6676', rough=0.35)
    cyan = mat('cyan', '#7ef0d8', emit=1.2); amber = mat('amber', '#ffb040', emit=0.9); white = mat('white', '#e0fff8', emit=2.0)
    glowC = mat('engine', '#7ef0ff', emit=1.5)

def want(n): return not ARGS or n in ARGS

# =====================================================================
# the ship: fuselage along +z (nose forward), wings along x; the game lifts it on its legs
def ship(broken):
    reset(); mats()
    burnt = mat('burnt', '#3a2a2a'); soot = mat('soot', '#5a5058')
    # fuselage: a lathe from the engines to the nose, slightly flattened
    prof = [(0.0, -2.9), (0.9, -2.85), (1.25, -2.5), (1.55, -1.6), (1.62, -0.2), (1.5, 1.2), (1.25, 2.4), (0.85, 3.6), (0.4, 4.6), (0.0, 5.2)]
    f = lathe('fus', [(r, h) for r, h in prof], hull, seg=20, axis='Y', scale=(1, 0.82))
    xform(f, rot=(math.pi / 2, 0, 0)); smooth(f, 40)
    # belly plate and a stripe along the side
    b = ellipsoid('belly', (0, -0.62, 0.4), (1.25, 0.5, 3.2), hullD, seg=16, rings=8); smooth(b, 180)
    for s in (-1, 1):
        smooth(box('stripe%d' % s, (1.5 * s, 0.15, 0.6), (0.12, 0.22, 3.6), stripe, bevel=0.05, seg=2), 40)
        # wings: swept, thin, with a stripe and a wingtip light
        if broken and s == 1:
            stub = box('wstub', (2.2, -0.35, -0.4), (1.6, 0.22, 2.3), hullD, bevel=0.06, seg=2); smooth(stub, 35)
            smooth(box('wburn', (3.0, -0.35, -0.4), (0.25, 0.24, 2.0), burnt, bevel=0.06, seg=1), 35)
            # the broken-off wing lies on the ground beside the ship
            w = box('wlost', (0, 0, 0), (3.0, 0.22, 2.0), hullD, bevel=0.06, seg=2, taper=(1, 1)); smooth(w, 35)
            smooth(box('wlostS', (0, 0.12, 0.2), (2.6, 0.05, 0.4), stripe), 35)
            for o in OBJS[-2:]: xform(o, rot=(0.3, 0.6, 1.1)); xform(o, loc=(5.8, -1.2, 0.6))
            continue
        wing = box('wing%d' % s, (2.7 * s, -0.35, -0.5), (3.4, 0.22, 2.4), hullD, bevel=0.06, seg=2, taper=(1, 1))
        for v in wing.data.vertices:
            t = abs(v.co.x) / 4.4; v.co.z += -t * 1.0 + (0.5 if v.co.z > -0.5 else 0) * t * 0.4; v.co.y += t * 0.15
        smooth(wing, 35)
        smooth(box('wstripe%d' % s, (2.9 * s, -0.2, -0.55), (2.6, 0.05, 0.45), stripe), 35)
        for v in OBJS[-1].data.vertices: v.co.z += -abs(v.co.x) / 4.4 * 1.0
        smooth(box('wtip%d' % s, (4.4 * s, -0.25, -1.3), (0.3, 0.5, 1.6), hull, bevel=0.06, seg=2), 35)
        smooth(ellipsoid('wlight%d' % s, (4.45 * s, 0.05, -0.6), (0.08, 0.08, 0.12), red if False else mat('nav%d' % s, '#ff5a4a' if s < 0 else '#5aff8a', emit=0 if broken else 2.0), seg=8, rings=4), 180)
    # cockpit canopy and frame
    c = ellipsoid('canopy', (0, 0.72, 2.3), (0.82, 0.55, 1.35), glass, seg=16, rings=8); smooth(c, 180)
    keep(torus('cframe', (0, 0, 0), 0.86, 0.06, hullD, seg=20, rseg=4, axis='X')); xform(OBJS[-1], scale=(1, 0.66, 1.6)); xform(OBJS[-1], loc=(0, 0.72, 2.3)); smooth(OBJS[-1], 180)
    if broken: smooth(box('crack', (0.3, 1.1, 2.4), (0.5, 0.04, 0.04), mat('crackC', '#c8e0f0', emit=0.4)), 0)
    # tail fin
    fin = box('fin', (0, 1.35, -2.1), (0.2, 1.6, 1.5), hull, bevel=0.05, seg=2)
    for v in fin.data.vertices:
        if v.co.y > 1.4: v.co.z -= 0.6
    smooth(fin, 35)
    smooth(box('finS', (0, 1.75, -2.4), (0.22, 0.4, 0.9), stripe, bevel=0.04, seg=1), 35)
    # engines: two nacelles with glowing (or dead) nozzles
    for s in (-1, 1):
        n = lathe('nac%d' % s, [(0.0, 0.0), (0.55, 0.05), (0.72, 0.4), (0.8, 1.2), (0.62, 1.6), (0.5, 1.62)], metal, seg=14)
        xform(n, rot=(-math.pi / 2, 0, 0)); xform(n, loc=(1.0 * s, 0, -2.1)); smooth(n, 40)
        noz = lathe('noz%d' % s, [(0.45, 0.0), (0.62, 0.0), (0.5, 0.35), (0.3, 0.35)], dark, seg=14)
        xform(noz, rot=(-math.pi / 2, 0, 0)); xform(noz, loc=(1.0 * s, 0, -3.7)); smooth(noz, 40)
        g = ellipsoid('glow%d' % s, (1.0 * s, 0, -3.72), (0.45, 0.45, 0.08), burnt if broken else glowC, seg=12, rings=4); smooth(g, 180)
        if not broken:   # landing legs
            smooth(tube('leg%d' % s, [(1.0 * s, -0.7, 1.2), (1.5 * s, -1.0, 1.0), (1.75 * s, -1.4, 0.9)], [0.1, 0.08, 0.07], dark, sides=6, sub=2), 180)
            smooth(cyl('foot%d' % s, (1.75 * s, -1.38, 0.9), (1.75 * s, -1.48, 0.9), 0.28, 0.3, metal, seg=10), 40)
            smooth(tube('legB%d' % s, [(0.6 * s, -0.7, -1.4), (1.1 * s, -1.0, -1.6), (1.3 * s, -1.4, -1.7)], [0.1, 0.08, 0.07], dark, sides=6, sub=2), 180)
            smooth(cyl('footB%d' % s, (1.3 * s, -1.38, -1.7), (1.3 * s, -1.48, -1.7), 0.28, 0.3, metal, seg=10), 40)
    # hatch, panel lines, antenna
    smooth(box('hatch', (-1.45, -0.05, -0.6), (0.08, 0.9, 1.1), hullD, bevel=0.03, seg=1), 35)
    for k in range(3):
        smooth(box('vent%d' % k, (0, 0.95, -0.4 - k * 0.35), (0.7, 0.05, 0.12), dark), 0)
    smooth(cyl('ant', (0.4, 1.0, 0.6), (0.5, 1.8, 0.4), 0.03, 0.01, metal, seg=5), 180)
    smooth(ellipsoid('antL', (0.5, 1.82, 0.4), (0.06, 0.06, 0.06), mat('antC', '#ff8a3a', emit=0.4 if broken else 1.8), seg=6, rings=4), 180)
    if broken:   # soot marks and a bent nose panel
        for k, (x, y, z, r) in enumerate(((1.1, 0.4, 1.5, 0.6), (-0.9, 0.6, -0.8, 0.5), (0.2, 0.9, 3.4, 0.4))):
            smooth(ellipsoid('soot%d' % k, (x, y, z), (r, r * 0.25, r * 1.2), soot, seg=8, rings=4), 180)
        xform(OBJS[-1], rot=(0, 0, 0.2), pivot=(0.2, 0.9, 3.4))
    name = 'shipK' if broken else 'ship'
    finish(name, 2400, ao=1.2, prev={'dist': 20, 'target': (0, 0, 0), 'views': ((0.7, 0.35), (2.5, 0.3)), 'size': (560, 400)})

if want('ship'): ship(False)
if want('shipK'): ship(True)

# =====================================================================
# the mining drone: a ball with a cutting laser in front, a rotor ring and a camera eye
if want('drone'):
    reset(); mats()
    body = ellipsoid('body', (0, 0, 0), (0.45, 0.4, 0.45), hull, seg=18, rings=12); smooth(body, 180)
    smooth(ellipsoid('cap', (0, 0.2, -0.04), (0.4, 0.22, 0.4), hullD, seg=16, rings=6), 180)
    keep(torus('ring', (0, 0, 0), 0.72, 0.05, stripe, seg=24, rseg=4)); smooth(OBJS[-1], 180)
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        smooth(cyl('arm%d' % k, (math.cos(a) * 0.4, 0, math.sin(a) * 0.4), (math.cos(a) * 0.7, 0, math.sin(a) * 0.7), 0.04, 0.04, metal, seg=6), 180)
        smooth(ellipsoid('fan%d' % k, (math.cos(a) * 0.72, 0.02, math.sin(a) * 0.72), (0.2, 0.025, 0.2), dark, seg=10, rings=3), 180)
    smooth(ellipsoid('eyeR', (0, 0.06, 0.4), (0.19, 0.19, 0.08), dark, seg=12, rings=5), 180)
    smooth(ellipsoid('eye', (0, 0.06, 0.45), (0.13, 0.13, 0.06), cyan, seg=12, rings=5), 180)
    smooth(cyl('laser', (0, -0.22, 0.3), (0, -0.3, 0.62), 0.07, 0.04, metal, seg=8), 40)
    smooth(ellipsoid('laserT', (0, -0.3, 0.63), (0.04, 0.04, 0.03), mat('laserC', '#ff5a4a', emit=2.0), seg=6, rings=4), 180)
    smooth(cyl('ant', (0, -0.35, 0), (0, -0.6, 0), 0.025, 0.015, dark, seg=5), 180)
    smooth(ellipsoid('antL', (0, -0.62, 0), (0.04, 0.04, 0.04), amber, seg=6, rings=4), 180)
    finish('drone', 900, ao=0.3, prev={'dist': 2.6, 'target': (0, 0, 0)})

# =====================================================================
# the beacon: a mast on a tripod base; the lamp on top stays the game's (it changes colour)
if want('beacon'):
    reset(); mats()
    base = lathe('base', [(0.0, 0.0), (0.6, 0.0), (0.62, 0.12), (0.46, 0.35), (0.2, 0.42), (0.0, 0.42)], dark, seg=8); smooth(base, 30)
    for k in range(3):
        a = k / 3 * 2 * math.pi + 0.5
        smooth(tube('foot%d' % k, [(math.cos(a) * 0.3, 0.3, math.sin(a) * 0.3), (math.cos(a) * 0.75, 0.12, math.sin(a) * 0.75), (math.cos(a) * 0.95, 0.0, math.sin(a) * 0.95)], [0.07, 0.06, 0.05], metal, sides=6, sub=2), 180)
        smooth(cyl('pad%d' % k, (math.cos(a) * 0.95, 0.0, math.sin(a) * 0.95), (math.cos(a) * 0.95, 0.06, math.sin(a) * 0.95), 0.12, 0.1, dark, seg=8), 40)
    mast = cyl('mast', (0, 0.35, 0), (0, 2.6, 0), 0.12, 0.08, mat('mastC', '#aeb8c4', rough=0.35), seg=10); smooth(mast, 40)
    for k in range(4):
        keep(torus('band%d' % k, (0, 0.7 + k * 0.5, 0), 0.12 - k * 0.01, 0.025, dark, seg=10, rseg=3)); smooth(OBJS[-1], 180)
    smooth(box('arm', (0, 2.55, 0), (0.8, 0.08, 0.08), metal, bevel=0.02, seg=1), 35)
    for s in (-1, 1):
        smooth(ellipsoid('armL%d' % s, (0.42 * s, 2.55, 0), (0.05, 0.05, 0.05), mat('armLC', '#ff8a3a', emit=1.6), seg=6, rings=4), 180)
    smooth(lathe('cup', [(0.08, 0.0), (0.25, 0.08), (0.3, 0.2), (0.26, 0.22)], metal, seg=8, c=(0, 2.6, 0)), 30)
    # the console with its orange screen, facing +z
    smooth(box('box', (0, 0.85, 0.16), (0.34, 0.46, 0.14), metal, bevel=0.03, seg=2), 35)
    smooth(box('screen', (0, 0.9, 0.235), (0.24, 0.28, 0.02), mat('scr', '#ff8a3a', emit=0.9)), 0)
    smooth(tube('cable', [(0.1, 0.65, 0.12), (0.2, 0.5, 0.1), (0.18, 0.38, 0.05)], 0.02, dark, sides=4, sub=2), 180)
    finish('beacon', 1100, ao=0.5, prev={'dist': 5, 'target': (0, 1.4, 0)})

# =====================================================================
# the pylon: a square obelisk turned 45°, chamfered corners where the game's glowing strips sit
if want('pylon'):
    reset(); mats()
    stone = mat('pyS', '#5a5068', rough=0.5); stoneD = mat('pyD', '#3a3448'); metalP = mat('pyM', '#6a6080', rough=0.3)
    smooth(lathe('base', [(0.0, 0.0), (1.2, 0.0), (1.2, 0.25), (1.0, 0.35), (0.95, 0.6), (0.0, 0.6)], stoneD, seg=8), 30)
    for k in range(4):
        a = k / 4 * 2 * math.pi
        smooth(box('step%d' % k, (math.cos(a) * 1.05, 0.15, math.sin(a) * 1.05), (0.5, 0.3, 0.5), stoneD, bevel=0.05, seg=1), 35)
    # the shaft: 8 sides, alternating wide faces and narrow chamfers on the diagonals
    prof = []
    bm = bmesh.new(); rows = []
    for j, (y, r) in enumerate(((0.6, 0.6), (1.2, 0.56), (4.0, 0.36), (4.4, 0.33), (4.8, 0.0))):
        row = []
        for i in range(8):
            a = i / 8 * 2 * math.pi + math.pi / 8 * (1 if i % 2 else -1) * 0.35 + math.pi / 4 * (i // 2) * 0
            ang = (i // 2) * math.pi / 2 + math.pi / 4 + (0.22 if i % 2 else -0.22)
            if r == 0: row = [bm.verts.new((0, y, 0))]; break
            row.append(bm.verts.new((math.cos(ang) * r, y, math.sin(ang) * r)))
        rows.append(row)
    for k in range(len(rows) - 1):
        A, B = rows[k], rows[k + 1]
        for i in range(8):
            if len(B) == 1: bm.faces.new((A[i], A[(i + 1) % 8], B[0]))
            else: bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))
    sh = from_bm('shaft', bm, stone); smooth(sh, 25)
    for k in range(3):
        keep(torus('band%d' % k, (0, 1.4 + k * 1.2, 0), 0.56 - k * 0.07, 0.05, metalP, seg=8, rseg=3)); smooth(OBJS[-1], 0)
    # the cradle at the top holding the game's glowing orb
    for k in range(4):
        a = k / 4 * 2 * math.pi
        smooth(tube('claw%d' % k, [(math.cos(a) * 0.2, 4.35, math.sin(a) * 0.2), (math.cos(a) * 0.55, 4.7, math.sin(a) * 0.55), (math.cos(a) * 0.45, 5.15, math.sin(a) * 0.45), (math.cos(a) * 0.25, 5.3, math.sin(a) * 0.25)], [0.08, 0.07, 0.05, 0.02], metalP, sides=5, sub=2), 180)
    # glyphs carved on the base
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        smooth(box('glyph%d' % k, (math.cos(a) * 1.0, 0.45, math.sin(a) * 1.0), (0.3, 0.08, 0.04), mat('glyphC', '#b89aff', emit=0.6)), 0)
        xform(OBJS[-1], rot=(0, -a + math.pi / 2, 0), pivot=(math.cos(a) * 1.0, 0.45, math.sin(a) * 1.0))
    finish('pylon', 1200, ao=0.8, prev={'dist': 9, 'target': (0, 2.5, 0)})

# =====================================================================
# the four ship pieces, each a different machine, about 1 m across, centred (they float and turn)
if want('piece0'):   # the stabilizer: a gyroscope with two rings
    reset(); mats()
    smooth(ellipsoid('core', (0, 0, 0), (0.22, 0.22, 0.22), white, seg=14, rings=10), 180)
    keep(torus('r1', (0, 0, 0), 0.42, 0.045, stripe, seg=24, rseg=5, axis='Z')); smooth(OBJS[-1], 180)
    keep(torus('r2', (0, 0, 0), 0.52, 0.04, hullD, seg=24, rseg=5, axis='X')); smooth(OBJS[-1], 180)
    for s in (-1, 1):
        smooth(cyl('axle%d' % s, (0.2 * s, 0, 0), (0.52 * s, 0, 0), 0.05, 0.05, metal, seg=8), 40)
        smooth(box('cap%d' % s, (0.0, 0.48 * s, 0), (0.18, 0.08, 0.18), hull, bevel=0.03, seg=1), 35)
        smooth(cyl('pin%d' % s, (0, 0.2 * s, 0), (0, 0.44 * s, 0), 0.04, 0.04, metal, seg=8), 40)
    finish('piece0', 900, ao=0.2, prev={'dist': 2.2, 'target': (0, 0, 0)})

if want('piece1'):   # the fusion cell: a glass canister with a glowing core and fins
    reset(); mats()
    smooth(lathe('can', [(0.0, -0.45), (0.25, -0.45), (0.3, -0.38), (0.3, -0.3), (0.3, 0.3), (0.3, 0.38), (0.25, 0.45), (0.0, 0.45)], hull, seg=16), 35)
    smooth(ellipsoid('glassC', (0, 0, 0), (0.31, 0.26, 0.31), mat('glassG', '#9af0ff', emit=0.5, rough=0.1), seg=16, rings=8), 180)
    smooth(ellipsoid('plasma', (0, 0, 0), (0.17, 0.22, 0.17), mat('plasma', '#ffe080', emit=2.4), seg=12, rings=8), 180)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        smooth(box('fin%d' % k, (math.cos(a) * 0.32, 0, math.sin(a) * 0.32), (0.04, 0.7, 0.04), dark, bevel=0.01, seg=1), 35)
    for s in (-1, 1):
        keep(torus('band%d' % s, (0, 0.33 * s, 0), 0.31, 0.03, stripe, seg=16, rseg=4)); smooth(OBJS[-1], 180)
        smooth(cyl('plug%d' % s, (0, 0.45 * s, 0), (0, 0.55 * s, 0), 0.09, 0.07, metal, seg=8), 40)
    finish('piece1', 900, ao=0.2, prev={'dist': 2.2, 'target': (0, 0, 0)})

if want('piece2'):   # the phased antenna: a small dish with a feed horn and three glowing emitters
    reset(); mats()
    smooth(lathe('dish', [(0.0, 0.0), (0.2, 0.01), (0.38, 0.06), (0.5, 0.16), (0.48, 0.18), (0.36, 0.09), (0.18, 0.04), (0.0, 0.03)], hull, seg=20, c=(0, -0.1, 0)), 40)
    keep(torus('rim', (0, 0.07, 0), 0.49, 0.025, stripe, seg=20, rseg=4)); smooth(OBJS[-1], 180)
    for k in range(3):
        a = k / 3 * 2 * math.pi
        smooth(cyl('strut%d' % k, (math.cos(a) * 0.42, 0.06, math.sin(a) * 0.42), (0, 0.42, 0), 0.02, 0.02, metal, seg=5), 180)
        smooth(ellipsoid('emit%d' % k, (math.cos(a + 1) * 0.25, 0.0, math.sin(a + 1) * 0.25), (0.06, 0.03, 0.06), cyan, seg=8, rings=4), 180)
    smooth(cyl('horn', (0, 0.35, 0), (0, 0.5, 0), 0.05, 0.1, metal, seg=10), 40)
    smooth(ellipsoid('hornL', (0, 0.5, 0), (0.08, 0.02, 0.08), white, seg=10, rings=3), 180)
    smooth(box('box', (0, -0.22, 0), (0.3, 0.2, 0.3), dark, bevel=0.03, seg=1), 35)
    finish('piece2', 900, ao=0.2, prev={'dist': 2.2, 'target': (0, 0.1, 0)})

if want('piece3'):   # the route core: a faceted crystal held in a metal cage
    reset(); mats()
    cr = ellipsoid('crys', (0, 0, 0), (0.2, 0.36, 0.2), mat('route', '#b08aff', emit=1.6), seg=6, rings=4); smooth(cr, 0)
    for s in (-1, 1):
        smooth(lathe('cupC%d' % s, [(0.0, 0.0), (0.22, 0.0), (0.28, 0.06), (0.2, 0.12), (0.0, 0.12)], hull, seg=8, c=(0, 0.34 * s - (0.12 if s > 0 else 0), 0)), 30)
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        smooth(tube('bar%d' % k, [(math.cos(a) * 0.22, -0.3, math.sin(a) * 0.22), (math.cos(a) * 0.32, 0, math.sin(a) * 0.32), (math.cos(a) * 0.22, 0.3, math.sin(a) * 0.22)], 0.025, stripe, sides=5, sub=3), 180)
    keep(torus('mid', (0, 0, 0), 0.33, 0.03, metal, seg=16, rseg=4)); smooth(OBJS[-1], 180)
    finish('piece3', 900, ao=0.2, prev={'dist': 2.2, 'target': (0, 0, 0)})

# =====================================================================
# the upgrade crate: 1.2 x 0.8 x 0.8, standing on the ground, the glowing panel facing +z
if want('crate'):
    reset(); mats()
    smooth(box('body', (0, 0.4, 0), (1.18, 0.76, 0.78), metal, bevel=0.05, seg=2), 35)
    smooth(box('lid', (0, 0.84, 0), (1.24, 0.12, 0.84), stripe, bevel=0.03, seg=2), 35)
    smooth(box('foot', (0, 0.05, 0), (1.26, 0.1, 0.86), dark, bevel=0.02, seg=1), 35)
    for s in (-1, 1):
        smooth(box('rib%d' % s, (0.45 * s, 0.42, 0), (0.08, 0.76, 0.82), dark, bevel=0.02, seg=1), 35)
        smooth(tube('handle%d' % s, [(0.6 * s, 0.45, -0.18), (0.66 * s, 0.5, -0.1), (0.66 * s, 0.5, 0.1), (0.6 * s, 0.45, 0.18)], 0.025, dark, sides=4, sub=2), 180)
    smooth(box('panel', (0, 0.42, 0.395), (0.5, 0.2, 0.02), cyan), 0)
    smooth(box('panelF', (0, 0.42, 0.39), (0.58, 0.28, 0.02), dark), 0)
    for s in (-1, 1):
        smooth(box('latch%d' % s, (0.3 * s, 0.76, 0.4), (0.1, 0.1, 0.04), hullD, bevel=0.01, seg=1), 35)
    finish('crate', 700, ao=0.3, prev={'dist': 3, 'target': (0, 0.4, 0)})

# =====================================================================
# the ancient ruins: the sanctuary door, the inscribed tablet, the pedestal of a pad, the brazier,
# and the round portal of the sanctuary with its three rings of symbols (the game turns them)
if want('door') or want('tablet') or want('pedestal') or want('brazier') or want('portal') or any(want('portalR%d' % k) for k in range(3)):
    def rmats():
        global stone, stoneD, stoneL, gold
        stone = mat('stone', '#b8a080', rough=0.8); stoneD = mat('stoneD', '#8a7050', rough=0.8); stoneL = mat('stoneL', '#c8b090', rough=0.8)
        gold = mat('gold', '#ffd080', emit=0.8)

if want('door'):   # 7.2 wide, 6 high, 1 deep, centred on x, from the ground up; the glyph faces +z
    reset(); mats(); rmats()
    for s in (-1, 1):
        smooth(box('leaf%d' % s, (1.8 * s, 3.0, 0), (3.56, 5.9, 0.9), stone, bevel=0.06, seg=1), 30)
        for k in range(3):
            smooth(box('pan%d%d' % (s, k), (1.8 * s, 1.0 + k * 1.7, 0.47), (2.8, 1.3, 0.06), stoneD, bevel=0.03, seg=1), 30)
    smooth(box('lintel', (0, 6.0, 0.05), (7.6, 0.5, 1.15), stoneL, bevel=0.06, seg=1), 30)
    smooth(box('sill', (0, 0.1, 0.05), (7.6, 0.2, 1.15), stoneD, bevel=0.04, seg=1), 30)
    keep(torus('ring', (0, 2.2, 0.5), 1.1, 0.06, cyan, seg=24, rseg=3, axis='Z')); smooth(OBJS[-1], 180)
    keep(torus('ring2', (0, 2.2, 0.5), 0.7, 0.04, cyan, seg=20, rseg=3, axis='Z')); smooth(OBJS[-1], 180)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        smooth(box('ray%d' % k, (math.cos(a) * 0.9, 2.2 + math.sin(a) * 0.9, 0.5), (0.06, 0.32, 0.04), cyan), 0)
        xform(OBJS[-1], rot=(0, 0, a + math.pi / 2), pivot=(math.cos(a) * 0.9, 2.2 + math.sin(a) * 0.9, 0.5))
    smooth(box('seam', (0, 3.0, 0.46), (0.05, 5.8, 0.04), mat('seamC', '#3a2a1a')), 0)
    smooth(box('frieze', (0, 4.6, 0.5), (5, 0.3, 0.1), stoneD, bevel=0.02, seg=1), 30)
    for k in range(9):
        smooth(box('fr%d' % k, (-2.0 + k * 0.5, 4.6, 0.56), (0.18, 0.18, 0.04), gold), 0)
    finish('door', 900, ao=1.0, prev={'dist': 12, 'target': (0, 3, 0)})

if want('tablet'):   # 1.4 wide, 1.5 high, the inscription faces +z
    reset(); mats(); rmats()
    t = box('slab', (0, 0.75, 0), (1.4, 1.5, 0.3), stone, bevel=0.05, seg=1, taper=(0.9, 0.9))
    for v in t.data.vertices:
        if v.co.y > 1.4: v.co.y += 0.12 * math.cos(v.co.x * 2.2)
    smooth(t, 30)
    smooth(box('base', (0, 0.1, 0), (1.6, 0.2, 0.5), stoneD, bevel=0.04, seg=1), 30)
    smooth(box('plate', (0, 0.85, 0.16), (0.9, 0.55, 0.04), stoneD, bevel=0.01, seg=1), 30)
    for r in range(3):
        for k in range(5):
            if (r * 5 + k) % 3 == 2: continue
            smooth(box('gl%d%d' % (r, k), (-0.32 + k * 0.16, 1.02 - r * 0.17, 0.185), (0.1, 0.08, 0.02), gold), 0)
    finish('tablet', 500, ao=0.4, prev={'dist': 3.5, 'target': (0, 0.8, 0)})

if want('pedestal'):   # octagon, radius 1.3 at the bottom, 0.25 high (the game's glyph glows on top)
    reset(); mats(); rmats()
    p = lathe('ped', [(0.0, 0.0), (1.32, 0.0), (1.3, 0.12), (1.18, 0.2), (1.15, 0.26), (0.0, 0.26)], stone, seg=8); xform(p, rot=(0, 0.2 + math.pi / 8, 0)); smooth(p, 0)
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2
        smooth(box('stud%d' % k, (math.cos(a) * 1.22, 0.14, math.sin(a) * 1.22), (0.12, 0.08, 0.12), stoneD, bevel=0.02, seg=1), 30)
    finish('pedestal', 300, ao=0.3, prev={'dist': 4, 'target': (0, 0.1, 0)})

if want('brazier'):   # a column 2.6 high with a bowl on top (the game's flame sits at 3.0)
    reset(); mats(); rmats()
    smooth(lathe('col', [(0.0, 0.0), (0.5, 0.0), (0.5, 0.2), (0.38, 0.3), (0.32, 0.5), (0.28, 2.3), (0.36, 2.45), (0.36, 2.6), (0.0, 2.6)], stoneL, seg=10), 35)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        smooth(box('flute%d' % k, (math.cos(a) * 0.3, 1.4, math.sin(a) * 0.3), (0.05, 1.7, 0.05), stoneD), 30)
    smooth(lathe('bowl', [(0.15, 2.55), (0.4, 2.62), (0.62, 2.85), (0.66, 3.0), (0.55, 3.0), (0.36, 2.8), (0.0, 2.78)], mat('bronze', '#8a6040', rough=0.4), seg=12), 40)
    smooth(ellipsoid('coals', (0, 2.88, 0), (0.48, 0.1, 0.48), mat('coal', '#ff7a30', emit=1.4), seg=10, rings=4), 180)
    finish('brazier', 600, ao=0.5, prev={'dist': 5, 'target': (0, 1.6, 0)})

# the portal: 7.6 wide, two pillars and a round stone frame (radius 2.9, centre at y 3.4) facing +z;
# a gold pointer at the top of the frame marks where each ring's chosen symbol must stand
if want('portal'):
    reset(); mats(); rmats()
    smooth(box('plinth', (0, 0.15, 0), (7.6, 0.3, 1.6), stoneD, bevel=0.05, seg=1), 30)
    smooth(box('step', (0, 0.35, 0.55), (4.2, 0.1, 0.7), stone, bevel=0.03, seg=1), 30)
    for s in (-1, 1):
        smooth(box('pil%d' % s, (3.25 * s, 3.4, 0), (0.95, 6.2, 1.0), stone, bevel=0.06, seg=1, taper=(0.9, 0.9)), 30)
        smooth(box('cap%d' % s, (3.25 * s, 6.6, 0), (1.25, 0.35, 1.25), stoneL, bevel=0.05, seg=1), 30)
        for k in range(3):
            smooth(box('band%d%d' % (s, k), (3.25 * s, 1.4 + k * 1.8, 0.51), (0.7, 0.12, 0.04), gold), 0)
    keep(torus('frame', (0, 3.4, 0), 2.9, 0.38, stone, seg=40, rseg=6, axis='Z')); smooth(OBJS[-1], 40)
    keep(torus('frameL', (0, 3.4, 0.32), 2.9, 0.08, stoneD, seg=40, rseg=4, axis='Z')); smooth(OBJS[-1], 180)
    smooth(box('lintel', (0, 6.55, 0), (5.6, 0.5, 1.1), stoneL, bevel=0.05, seg=1), 30)
    p = box('ptr', (0, 6.05, 0.45), (0.5, 0.45, 0.12), gold, seg=1)
    for v in p.data.vertices:
        if v.co.y < 6.0: v.co.x *= 0.1
    smooth(p, 0)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        smooth(box('stud%d' % k, (math.cos(a) * 2.9, 3.4 + math.sin(a) * 2.9, 0.38), (0.14, 0.14, 0.06), gold), 0)
    finish('portal', 1400, ao=0.9, prev={'dist': 13, 'target': (0, 3.2, 0)})

# the three rings of the portal (radius 2.25, 1.55, 0.85, centred on the origin, facing +z), each with
# four round sockets at 0, 90, 180 and 270 degrees where the game draws the symbols
for k, (R, sr) in enumerate(((2.25, 0.32), (1.55, 0.27), (0.85, 0.22))):
    if not want('portalR%d' % k): continue
    reset(); mats(); rmats()
    keep(torus('ring', (0, 0, 0), R, 0.13, stoneL, seg=36, rseg=5, axis='Z')); smooth(OBJS[-1], 40)
    keep(torus('rim', (0, 0, 0.1), R, 0.04, mat('bronzeR', '#8a6040', rough=0.4), seg=36, rseg=3, axis='Z')); smooth(OBJS[-1], 180)
    for j in range(4):
        a = j / 4 * 2 * math.pi
        cyl('sock%d' % j, (math.cos(a) * R, math.sin(a) * R, -0.08), (math.cos(a) * R, math.sin(a) * R, 0.16), sr, sr * 0.95, stoneD, seg=12)
        smooth(OBJS[-1], 40)
    finish('portalR%d' % k, 700, ao=0.4, prev={'dist': 6, 'target': (0, 0, 0)})
