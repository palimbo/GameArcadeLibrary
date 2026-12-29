# The base of Approdo su Vesper, modelled in Blender: the pieces the player builds on the open planet
# around the crashed ship (floor, wall, lamp, solar panel, generator, storage, refinery, workbench,
# extractor, greenhouse, turret, radar, teleporter, flag, door, and the furniture: cot, table, crates, plant; then battery,
# stable, ship workshop, frost and laser turrets, shock trap, the garage and its rover with the wheels apart;
# and the pieces of the camps on the other planets: stilt hut and tide pump (Nerea), camp lightning rod (Brontea),
# air filter and gas still (Limora), wind anchor and wind turbine with its rotor apart (Zefira); and for the base
# that grows: the upper floor (a 2 x 2 slab on four posts, walkable on top), the stairs and the badge of level II; the tower of the eras, one segment per era, and its top; more furniture: rug, floor lamp, picture of the planets, trophy case, ORA's antenna); and Bruno's workshop (a recycling press and a workbench with a welding arm); the posts of the lifeboat crew (Dario's command desk, Livia's map room, Irene's lab, Nico's kitchen). Same style as the ship: white panels, orange
# stripes, cyan lights. Each one is a single piece ("obj" bone); the turret head and the radar dish are
# separate pieces because the game turns them, and the door's two leaves are separate because they slide.
# Sizes: most machines stand on a 2 × 2 m square centred on the origin, facing +z.
# Usage: python3 base.py [names...] [preview]   (no names = all of them)
import sys, math
import os
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *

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
        preview(D + 'base_' + name + '.png', views=p.get('views', ((0.6, 0.35), (2.6, 0.3))), dist=p.get('dist', 5), target=p.get('target', (0, 0.8, 0)), size=p.get('size', (420, 340)))
    else:
        export(D + name + '.json', {"bones": [{"name": "obj", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": ao, "target": target})

def mats():
    global hull, hullD, stripe, glass, dark, metal, cyan, amber, green, white
    hull = mat('hull', '#d8dee8', rough=0.4); hullD = mat('hullD', '#9aa4b4', rough=0.4); stripe = mat('stripe', '#ff8a3a', rough=0.45)
    glass = mat('glass', '#3a6a8a', emit=0.2, rough=0.1); dark = mat('dark', '#3a4250'); metal = mat('metal', '#5a6676', rough=0.35)
    cyan = mat('cyan', '#7ef0d8', emit=1.3); amber = mat('amber', '#ffb040', emit=1.0); green = mat('leaf', '#4ac07a', emit=0.15)
    white = mat('lampW', '#fff4d8', emit=2.2)

def feet(w, d, m, h=0.18):
    """Four small feet at the corners of a w × d machine."""
    for sx in (-1, 1):
        for sz in (-1, 1):
            smooth(box('foot%d%d' % (sx, sz), (sx * (w / 2 - 0.12), h / 2 - 0.1, sz * (d / 2 - 0.12)), (0.22, h + 0.2, 0.22), m, bevel=0.03, seg=1), 35)

# =====================================================================
# floor tile: a 2 × 2 slab, top at y = 0.12, a skirt down to -0.6 to cover the slopes; white = the panel colour
if want('b_floor'):
    reset(); mats()
    smooth(box('slab', (0, -0.24, 0), (2.0, 0.72, 2.0), hullD, bevel=0.04, seg=1), 35)
    for k in range(2):   # four plates with a groove between them
        for j in range(2):
            smooth(box('plate%d%d' % (k, j), (-0.5 + k, 0.13, -0.5 + j), (0.94, 0.04, 0.94), hull, bevel=0.02, seg=1), 35)
    smooth(box('strip', (0, 0.155, 0.97), (1.6, 0.02, 0.05), stripe), 0)
    finish('b_floor', 160, ao=0.3, prev={'dist': 4, 'target': (0, 0, 0)})

# wall: 2 m wide along x, 2.4 m high, 0.25 thick, with a window and a stripe
if want('b_wall'):
    reset(); mats()
    smooth(box('base', (0, 0.15, 0), (2.0, 0.5, 0.36), metal, bevel=0.04, seg=1), 35)
    smooth(box('lower', (0, 0.9, 0), (1.96, 1.1, 0.26), hull, bevel=0.03, seg=1), 35)
    smooth(box('upper', (0, 2.05, 0), (1.96, 0.7, 0.26), hull, bevel=0.03, seg=1), 35)
    for s in (-1, 1): smooth(box('post%d' % s, (0.92 * s, 1.2, 0), (0.18, 2.4, 0.32), hullD, bevel=0.03, seg=1), 35)
    smooth(box('win', (0, 1.6, 0), (1.3, 0.34, 0.2), glass), 0)
    smooth(box('str', (0, 1.25, 0.14), (1.6, 0.07, 0.02), stripe), 0); smooth(box('str2', (0, 1.25, -0.14), (1.6, 0.07, 0.02), stripe), 0)
    smooth(box('cap', (0, 2.43, 0), (2.0, 0.08, 0.34), metal, bevel=0.02, seg=1), 35)
    finish('b_wall', 220, ao=0.4, prev={'dist': 5, 'target': (0, 1.2, 0)})

# lamp post: 3 m, a warm lamp under a hood
if want('b_lamp'):
    reset(); mats()
    smooth(lathe('base', [(0.0, 0.0), (0.4, 0.0), (0.42, 0.1), (0.25, 0.25), (0.0, 0.25)], dark, seg=8), 30)
    smooth(cyl('pole', (0, 0.2, 0), (0, 3.0, 0), 0.08, 0.06, hullD, seg=8), 40)
    smooth(box('arm', (0.25, 2.95, 0), (0.6, 0.08, 0.1), metal, bevel=0.02, seg=1), 35)
    smooth(lathe('hood', [(0.0, 0.18), (0.24, 0.12), (0.3, 0.0), (0.26, -0.02)], hull, seg=10, c=(0.5, 2.82, 0)), 30)
    smooth(ellipsoid('bulb', (0.5, 2.8, 0), (0.17, 0.09, 0.17), white, seg=8, rings=4), 180)
    smooth(box('band', (0, 1.2, 0), (0.18, 0.12, 0.18), stripe), 0)
    finish('b_lamp', 200, ao=0.3, prev={'dist': 5, 'target': (0, 1.5, 0)})

# solar panel: two tilted panels on a frame
if want('b_solar'):
    reset(); mats(); cell = mat('cell', '#1e3a7a', emit=0.12, rough=0.15)
    smooth(box('post', (0, 0.6, 0), (0.18, 1.2, 0.18), metal, bevel=0.03, seg=1), 35)
    smooth(box('foot', (0, 0.06, 0), (0.9, 0.12, 0.9), dark, bevel=0.03, seg=1), 35)
    for s in (-1, 1):
        p = box('panel%d' % s, (0.55 * s, 0, 0), (1.0, 0.06, 1.6), hullD, bevel=0.02, seg=1); smooth(p, 35)
        c = box('cells%d' % s, (0.55 * s, 0.035, 0), (0.92, 0.02, 1.5), cell); smooth(c, 0)
        for o in (p, c): xform(o, rot=(-0.45, 0, 0)); xform(o, loc=(0, 1.3, 0))
    smooth(box('hinge', (0, 1.3, 0), (0.3, 0.12, 0.3), stripe, bevel=0.02, seg=1), 35)
    finish('b_solar', 220, ao=0.4, prev={'dist': 4.5, 'target': (0, 1, 0)})

# generator: a drum with fins and a glowing core window
if want('b_gen'):
    reset(); mats()
    feet(1.6, 1.6, dark)
    smooth(box('body', (0, 0.75, 0), (1.5, 1.1, 1.5), hull, bevel=0.08, seg=2), 35)
    smooth(cyl('drum', (0, 1.3, 0), (0, 1.95, 0), 0.55, 0.45, hullD, seg=12), 40)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        smooth(box('fin%d' % k, (math.cos(a) * 0.55, 1.6, math.sin(a) * 0.55), (0.06, 0.5, 0.22), metal), 0); xform(OBJS[-1], rot=(0, -a, 0), pivot=(math.cos(a) * 0.55, 1.6, math.sin(a) * 0.55))
    smooth(cyl('core', (0, 1.9, 0), (0, 2.05, 0), 0.3, 0.25, cyan, seg=10), 40)
    smooth(box('win', (0, 0.85, 0.76), (0.8, 0.35, 0.04), amber), 0)
    smooth(box('str', (0, 0.4, 0.76), (1.3, 0.08, 0.03), stripe), 0)
    finish('b_gen', 340, ao=0.5, prev={'dist': 5, 'target': (0, 1, 0)})

# storage: a container with ribs and a door
if want('b_store'):
    reset(); mats()
    smooth(box('box', (0, 0.75, 0), (1.9, 1.4, 1.5), hullD, bevel=0.05, seg=1), 35)
    for k in range(5): smooth(box('rib%d' % k, (-0.8 + k * 0.4, 0.75, 0), (0.08, 1.42, 1.56), hull), 0)
    smooth(box('door', (0, 0.7, 0.77), (0.8, 1.1, 0.04), metal, bevel=0.02, seg=1), 35)
    smooth(box('handle', (0.25, 0.75, 0.8), (0.05, 0.3, 0.04), stripe), 0)
    smooth(box('lid', (0, 1.5, 0), (2.0, 0.1, 1.6), metal, bevel=0.02, seg=1), 35)
    smooth(box('lamp', (0.7, 1.35, 0.78), (0.12, 0.08, 0.03), cyan), 0)
    finish('b_store', 220, ao=0.5, prev={'dist': 5, 'target': (0, 0.8, 0)})

# refinery: a furnace with a chimney and a hopper
if want('b_refin'):
    reset(); mats()
    feet(1.8, 1.6, dark)
    smooth(box('body', (0, 0.7, 0), (1.7, 1.0, 1.5), hull, bevel=0.06, seg=2), 35)
    smooth(box('hopper', (-0.4, 1.45, 0), (0.8, 0.5, 0.9), hullD, bevel=0.03, seg=1, taper=(1.3, 1.3)), 35)
    smooth(cyl('chim', (0.5, 1.1, -0.3), (0.5, 2.6, -0.3), 0.18, 0.15, metal, seg=8), 40)
    smooth(torus('ring', (0.5, 2.3, -0.3), 0.18, 0.04, stripe, seg=10, rseg=4), 180)
    smooth(box('mouth', (0.3, 0.65, 0.76), (0.6, 0.35, 0.04), mat('fire', '#ff6a20', emit=1.6)), 0)
    smooth(box('str', (-0.45, 0.65, 0.76), (0.4, 0.08, 0.03), stripe), 0)
    finish('b_refin', 320, ao=0.5, prev={'dist': 5.5, 'target': (0, 1.1, 0)})

# workbench: a table with tools and a screen
if want('b_bench'):
    reset(); mats(); scr = mat('scr', '#7ef0d8', emit=0.9)
    smooth(box('top', (0, 0.95, 0), (1.9, 0.1, 0.9), hullD, bevel=0.02, seg=1), 35)
    for sx in (-1, 1):
        for sz in (-1, 1): smooth(box('leg%d%d' % (sx, sz), (sx * 0.85, 0.45, sz * 0.38), (0.08, 0.9, 0.08), metal), 0)
    smooth(box('shelf', (0, 0.3, 0), (1.8, 0.05, 0.8), dark), 0)
    smooth(box('board', (0, 1.55, -0.42), (1.8, 1.1, 0.06), hull, bevel=0.02, seg=1), 35)
    smooth(box('screen', (0.45, 1.6, -0.38), (0.6, 0.4, 0.02), scr), 0)
    smooth(box('vise', (-0.6, 1.06, 0.1), (0.25, 0.14, 0.2), stripe, bevel=0.02, seg=1), 35)
    smooth(cyl('tool', (-0.1, 1.02, 0.15), (0.3, 1.02, 0.05), 0.03, 0.03, metal, seg=5), 40)
    smooth(box('crate', (0.6, 0.45, 0.1), (0.4, 0.25, 0.4), stripe, bevel=0.02, seg=1), 35)
    finish('b_bench', 260, ao=0.5, prev={'dist': 4.5, 'target': (0, 1, 0)})

# extractor: a drilling tower on three legs, the drill bit going down into the ground
if want('b_extr'):
    reset(); mats()
    for k in range(3):
        a = k / 3 * 2 * math.pi + 0.3
        smooth(tube('leg%d' % k, [(math.cos(a) * 0.25, 2.2, math.sin(a) * 0.25), (math.cos(a) * 0.8, 1.0, math.sin(a) * 0.8), (math.cos(a) * 1.0, 0.0, math.sin(a) * 1.0)], [0.08, 0.07, 0.06], metal, sides=5, sub=1), 180)
        smooth(cyl('pad%d' % k, (math.cos(a) * 1.0, 0, math.sin(a) * 1.0), (math.cos(a) * 1.0, 0.08, math.sin(a) * 1.0), 0.16, 0.14, dark, seg=6), 40)
    smooth(box('head', (0, 2.3, 0), (0.7, 0.6, 0.7), hull, bevel=0.05, seg=1), 35)
    smooth(box('str', (0, 2.3, 0.36), (0.5, 0.1, 0.02), stripe), 0)
    smooth(cyl('shaft', (0, 2.0, 0), (0, 0.4, 0), 0.12, 0.12, hullD, seg=8), 40)
    smooth(cyl('bit', (0, 0.45, 0), (0, -0.4, 0), 0.22, 0.02, metal, seg=8), 40)
    smooth(box('tank', (0, 1.2, 0), (0.45, 0.6, 0.45), stripe, bevel=0.04, seg=1), 35)
    smooth(ellipsoid('lamp', (0, 2.66, 0), (0.1, 0.08, 0.1), cyan, seg=6, rings=3), 180)
    finish('b_extr', 300, ao=0.4, prev={'dist': 5.5, 'target': (0, 1.2, 0)})

# greenhouse: a glass dome on a ring, plants inside
if want('b_green'):
    reset(); mats(); dome = mat('dome', '#9ae8ff', emit=0.25, rough=0.05)
    smooth(lathe('ring', [(1.3, 0.0), (1.35, 0.3), (1.2, 0.35), (1.2, 0.0)], hull, seg=14), 30)
    smooth(lathe('dome', [(1.2, 0.33), (1.15, 0.8), (0.95, 1.3), (0.55, 1.68), (0.0, 1.8)], dome, seg=14), 180)
    for k in range(4):
        a = k / 4 * 2 * math.pi + 0.4
        keep(torus('rib%d' % k, (0, 0, 0), 1.2, 0.03, hullD, seg=12, rseg=3, axis='X')); xform(OBJS[-1], scale=(1, 1.5, 1)); xform(OBJS[-1], rot=(0, a, 0)); xform(OBJS[-1], loc=(0, 0.3, 0))
    for k in range(5):
        a = k / 5 * 2 * math.pi; r = 0.55 if k else 0.0
        smooth(cyl('stem%d' % k, (math.cos(a) * r, 0.3, math.sin(a) * r), (math.cos(a) * r, 0.75 + 0.1 * k, math.sin(a) * r), 0.04, 0.03, green, seg=4), 40)
        smooth(ellipsoid('leafs%d' % k, (math.cos(a) * r, 0.8 + 0.1 * k, math.sin(a) * r), (0.25, 0.16, 0.25), green, seg=6, rings=3), 180)
    smooth(box('door', (0, 0.5, 1.22), (0.6, 0.9, 0.08), stripe, bevel=0.02, seg=1), 35)
    finish('b_green', 520, ao=0.3, prev={'dist': 5.5, 'target': (0, 0.9, 0)})

# turret: the base (fixed) and the head (turned by the game), barrels along +z, pivot at y = 1.1
if want('b_turret'):
    reset(); mats()
    smooth(lathe('base', [(0.0, 0.0), (0.75, 0.0), (0.78, 0.15), (0.5, 0.5), (0.35, 0.9), (0.38, 1.05), (0.0, 1.05)], hullD, seg=10), 30)
    smooth(torus('ring', (0, 0.18, 0), 0.72, 0.05, stripe, seg=12, rseg=3), 180)
    finish('b_turret', 160, ao=0.4, prev={'dist': 4, 'target': (0, 0.6, 0)})
if want('b_turretH'):
    reset(); mats()
    smooth(box('head', (0, 0.15, -0.05), (0.75, 0.42, 0.85), hull, bevel=0.07, seg=2), 35)
    for s in (-1, 1):
        smooth(cyl('barrel%d' % s, (0.18 * s, 0.15, 0.3), (0.18 * s, 0.15, 1.05), 0.07, 0.06, metal, seg=8), 40)
        smooth(cyl('tip%d' % s, (0.18 * s, 0.15, 1.0), (0.18 * s, 0.15, 1.1), 0.08, 0.08, dark, seg=8), 40)
    smooth(box('eye', (0, 0.25, 0.38), (0.3, 0.1, 0.04), cyan), 0)
    smooth(box('str', (0, 0.37, -0.05), (0.5, 0.03, 0.7), stripe), 0)
    finish('b_turretH', 200, ao=0.3, prev={'dist': 3, 'target': (0, 0.2, 0)})

# radar: a mast (fixed) and the dish (turned by the game), dish pivot at y = 2.3
if want('b_radar'):
    reset(); mats()
    feet(1.2, 1.2, dark)
    smooth(box('cab', (0, 0.55, 0), (1.1, 0.8, 1.1), hull, bevel=0.05, seg=1), 35)
    smooth(cyl('mast', (0, 0.9, 0), (0, 2.3, 0), 0.1, 0.08, hullD, seg=8), 40)
    smooth(box('lamp', (0, 0.6, 0.56), (0.5, 0.12, 0.03), cyan), 0)
    finish('b_radar', 160, ao=0.4, prev={'dist': 5, 'target': (0, 1.2, 0)})
if want('b_radarD'):
    reset(); mats()
    d = lathe('dish', [(0.0, 0.0), (0.4, 0.05), (0.75, 0.2), (0.85, 0.3)], hull, seg=12); xform(d, rot=(math.pi / 2 - 0.35, 0, 0)); smooth(d, 180)
    smooth(cyl('feed', (0, 0, 0), (0, 0.25, 0.5), 0.03, 0.02, metal, seg=5), 40)
    smooth(ellipsoid('horn', (0, 0.27, 0.52), (0.06, 0.06, 0.06), amber, seg=6, rings=3), 180)
    finish('b_radarD', 140, ao=0.2, prev={'dist': 3, 'target': (0, 0.1, 0)})

# teleporter: a round pad with three arches and a glowing ring
if want('b_tele'):
    reset(); mats()
    smooth(lathe('pad', [(0.0, 0.25), (1.2, 0.25), (1.35, 0.1), (1.35, 0.0), (0.0, 0.0)], hullD, seg=16), 30)
    keep(torus('glow', (0, 0.27, 0), 0.9, 0.06, cyan, seg=16, rseg=3)); smooth(OBJS[-1], 180)
    smooth(cyl('core', (0, 0.25, 0), (0, 0.3, 0), 0.5, 0.5, mat('coreC', '#bff8ff', emit=0.8), seg=12), 40)
    for k in range(3):
        a = k / 3 * 2 * math.pi
        smooth(tube('arch%d' % k, [(math.cos(a) * 1.25, 0.2, math.sin(a) * 1.25), (math.cos(a) * 1.25, 1.6, math.sin(a) * 1.25), (math.cos(a) * 0.9, 2.4, math.sin(a) * 0.9), (math.cos(a) * 0.5, 2.6, math.sin(a) * 0.5)], [0.1, 0.09, 0.08, 0.06], hull, sides=5, sub=2), 180)
        smooth(ellipsoid('tipL%d' % k, (math.cos(a) * 0.45, 2.6, math.sin(a) * 0.45), (0.08, 0.08, 0.08), cyan, seg=6, rings=3), 180)
    finish('b_tele', 420, ao=0.4, prev={'dist': 6, 'target': (0, 1.2, 0)})

# flag: a pole with an orange banner and the ship's emblem
if want('b_flag'):
    reset(); mats()
    smooth(cyl('pole', (0, 0, 0), (0, 3.2, 0), 0.05, 0.04, hullD, seg=6), 40)
    smooth(ellipsoid('knob', (0, 3.22, 0), (0.07, 0.07, 0.07), amber, seg=6, rings=3), 180)
    f = box('banner', (0.55, 2.7, 0), (1.0, 0.65, 0.02), stripe); smooth(f, 0)
    for v in f.data.vertices: v.co.z += 0.08 * math.sin(v.co.x * 5)
    smooth(box('emb', (0.55, 2.7, 0.015), (0.3, 0.3, 0.01), hull), 0)
    smooth(lathe('base', [(0.0, 0.0), (0.3, 0.0), (0.25, 0.15), (0.0, 0.15)], dark, seg=8), 30)
    finish('b_flag', 120, ao=0.3, prev={'dist': 4.5, 'target': (0, 1.6, 0)})

# door: a wall piece (same size as the wall) with a 1.1 m opening; the two leaves are b_doorP
if want('b_door'):
    reset(); mats()
    for s in (-1, 1):
        smooth(box('base%d' % s, (0.775 * s, 0.15, 0), (0.45, 0.5, 0.36), metal, bevel=0.04, seg=1), 35)
        smooth(box('side%d' % s, (0.775 * s, 1.25, 0), (0.43, 2.0, 0.26), hull, bevel=0.03, seg=1), 35)
        smooth(box('post%d' % s, (0.92 * s, 1.2, 0), (0.18, 2.4, 0.32), hullD, bevel=0.03, seg=1), 35)
        smooth(box('jamb%d' % s, (0.56 * s, 1.05, 0), (0.08, 2.1, 0.34), metal, bevel=0.02, seg=1), 35)
        smooth(box('str%d' % s, (0.775 * s, 1.25, 0.14), (0.3, 0.07, 0.02), stripe), 0)
    smooth(box('lintel', (0, 2.25, 0), (1.2, 0.3, 0.3), hullD, bevel=0.03, seg=1), 35)
    smooth(box('sill', (0, 0.03, 0), (1.1, 0.06, 0.36), dark), 0)
    smooth(box('light', (0, 2.25, 0.16), (0.4, 0.08, 0.02), cyan), 0); smooth(box('light2', (0, 2.25, -0.16), (0.4, 0.08, 0.02), cyan), 0)
    smooth(box('cap', (0, 2.43, 0), (2.0, 0.08, 0.34), metal, bevel=0.02, seg=1), 35)
    finish('b_door', 240, ao=0.4, prev={'dist': 5, 'target': (0, 1.2, 0)})
# one leaf of the door: from x = 0 to 0.56, the game draws it twice (the second turned round) and slides them apart
if want('b_doorP'):
    reset(); mats()
    smooth(box('leaf', (0.28, 1.05, 0), (0.56, 2.06, 0.1), hull, bevel=0.02, seg=1), 35)
    smooth(box('win', (0.3, 1.5, 0), (0.3, 0.5, 0.12), glass), 0)
    smooth(box('edge', (0.03, 1.05, 0), (0.06, 2.06, 0.12), stripe), 0)
    smooth(box('kick', (0.28, 0.2, 0), (0.5, 0.3, 0.12), hullD), 0)
    finish('b_doorP', 80, ao=0.2, prev={'dist': 3, 'target': (0.3, 1, 0)})

# cot: a folding bed with a mattress, a pillow and a blanket, and a small lamp at the head
if want('b_bed'):
    reset(); mats(); cloth = mat('cloth', '#5a7a9a', rough=0.8); pil = mat('pillow', '#e8ecf2', rough=0.8)
    for sx in (-1, 1):
        smooth(box('rail%d' % sx, (sx * 0.42, 0.45, 0), (0.07, 0.07, 1.95), metal), 0)
        for sz in (-1, 1): smooth(box('leg%d%d' % (sx, sz), (sx * 0.4, 0.22, sz * 0.88), (0.06, 0.45, 0.06), metal), 0)
    smooth(box('mat', (0, 0.55, 0), (0.86, 0.14, 1.9), hullD, bevel=0.05, seg=2), 35)
    b = box('blanket', (0, 0.64, 0.25), (0.9, 0.08, 1.3), cloth, bevel=0.03, seg=1); smooth(b, 35)
    smooth(box('bstr', (0, 0.685, -0.25), (0.92, 0.04, 0.12), stripe), 0)
    smooth(ellipsoid('pil', (0, 0.68, -0.72), (0.32, 0.08, 0.18), pil, seg=8, rings=4), 180)
    smooth(box('head', (0, 0.75, -0.98), (0.9, 0.5, 0.06), hull, bevel=0.02, seg=1), 35)
    smooth(ellipsoid('lamp', (0.35, 1.05, -0.98), (0.07, 0.05, 0.07), white, seg=6, rings=3), 180)
    finish('b_bed', 200, ao=0.4, prev={'dist': 4, 'target': (0, 0.5, 0)})

# table: a round table on a pedestal with two stools
if want('b_table'):
    reset(); mats()
    smooth(cyl('top', (0, 0.76, 0), (0, 0.82, 0), 0.62, 0.62, hull, seg=14), 40)
    smooth(torus('rim', (0, 0.79, 0), 0.62, 0.035, stripe, seg=14, rseg=3), 180)
    smooth(cyl('ped', (0, 0.05, 0), (0, 0.76, 0), 0.08, 0.06, metal, seg=8), 40)
    smooth(lathe('foot', [(0.0, 0.0), (0.4, 0.0), (0.3, 0.08), (0.0, 0.1)], dark, seg=10), 30)
    smooth(cyl('cup', (0.2, 0.82, 0.15), (0.2, 0.92, 0.15), 0.05, 0.05, stripe, seg=6), 40)
    smooth(box('pad', (-0.2, 0.83, -0.1), (0.3, 0.02, 0.22), mat('scr', '#7ef0d8', emit=0.9)), 0)
    for k, a in enumerate((0.6, 0.6 + math.pi)):
        x, z = math.cos(a) * 0.95, math.sin(a) * 0.95
        smooth(cyl('seat%d' % k, (x, 0.44, z), (x, 0.5, z), 0.22, 0.22, hullD, seg=10), 40)
        smooth(cyl('sleg%d' % k, (x, 0, z), (x, 0.44, z), 0.05, 0.05, metal, seg=6), 40)
    finish('b_table', 260, ao=0.4, prev={'dist': 4.5, 'target': (0, 0.5, 0)})

# crates: two stacked cargo crates and a barrel
if want('b_crates'):
    reset(); mats()
    smooth(box('c1', (-0.2, 0.35, 0), (0.8, 0.7, 0.8), hullD, bevel=0.04, seg=1), 35)
    smooth(box('c2', (-0.15, 1.0, 0.05), (0.6, 0.6, 0.6), hull, bevel=0.04, seg=1), 35); xform(OBJS[-1], rot=(0, 0.3, 0), pivot=(-0.15, 1.0, 0.05))
    for k, y in enumerate((0.15, 0.55)): smooth(box('band%d' % k, (-0.2, y, 0), (0.82, 0.06, 0.82), stripe), 0)
    smooth(cyl('barrel', (0.55, 0, 0.25), (0.55, 0.85, 0.25), 0.26, 0.26, metal, seg=10), 40)
    for y in (0.2, 0.65): smooth(torus('hoop%.1f' % y, (0.55, y, 0.25), 0.265, 0.025, stripe, seg=10, rseg=3), 180)
    smooth(box('mark', (-0.15, 1.0, 0.36), (0.25, 0.25, 0.02), mat('cyanM', '#7ef0d8', emit=0.6)), 0); xform(OBJS[-1], rot=(0, 0.3, 0), pivot=(-0.15, 1.0, 0.05))
    finish('b_crates', 200, ao=0.5, prev={'dist': 4, 'target': (0, 0.6, 0)})

# plant: a pot with a Vesper plant, its bulbs glow
if want('b_plant'):
    reset(); mats(); leaf = mat('leafV', '#3aa88a', emit=0.1); bulb = mat('bulbV', '#ff9ae8', emit=1.4)
    smooth(lathe('pot', [(0.0, 0.0), (0.22, 0.0), (0.3, 0.45), (0.27, 0.47), (0.0, 0.45)], hull, seg=10), 30)
    smooth(torus('potr', (0, 0.42, 0), 0.29, 0.03, stripe, seg=10, rseg=3), 180)
    for k in range(5):
        a = k / 5 * 2 * math.pi; r = 0.12
        p0 = (math.cos(a) * 0.05, 0.42, math.sin(a) * 0.05); p1 = (math.cos(a) * r * 2, 0.9 + 0.12 * (k % 3), math.sin(a) * r * 2); p2 = (math.cos(a) * r * 3.2, 1.15 + 0.15 * (k % 3), math.sin(a) * r * 3.2)
        smooth(tube('stem%d' % k, [p0, p1, p2], [0.03, 0.025, 0.015], leaf, sides=4, sub=1), 180)
        smooth(ellipsoid('bulb%d' % k, p2, (0.07, 0.09, 0.07), bulb, seg=6, rings=3), 180)
        l = ellipsoid('leaf%d' % k, (math.cos(a + 0.6) * 0.2, 0.55, math.sin(a + 0.6) * 0.2), (0.16, 0.03, 0.07), leaf, seg=6, rings=3); xform(l, rot=(0, -(a + 0.6), 0.4), pivot=(math.cos(a + 0.6) * 0.2, 0.55, math.sin(a + 0.6) * 0.2)); smooth(l, 180)
    finish('b_plant', 260, ao=0.3, prev={'dist': 3, 'target': (0, 0.6, 0)})

# battery: a rack of three big cells; the charge gauge is b_battL, a bar 1 m high that the game scales to the charge
if want('b_batt'):
    reset(); mats()
    feet(1.5, 1.0, dark)
    smooth(box('plinth', (0, 0.2, 0), (1.5, 0.2, 1.0), metal, bevel=0.03, seg=1), 35)
    for k in range(3):
        x = -0.45 + k * 0.45
        smooth(cyl('cell%d' % k, (x, 0.3, 0), (x, 1.45, 0), 0.19, 0.19, hull, seg=10), 40)
        smooth(cyl('capT%d' % k, (x, 1.45, 0), (x, 1.55, 0), 0.15, 0.12, metal, seg=10), 40)
        smooth(torus('band%d' % k, (x, 0.85, 0), 0.195, 0.025, stripe, seg=10, rseg=3), 180)
    smooth(box('frame', (0, 1.6, 0), (1.5, 0.08, 0.5), hullD, bevel=0.02, seg=1), 35)
    for s in (-1, 1): smooth(box('side%d' % s, (0.72 * s, 0.95, 0), (0.06, 1.3, 0.5), hullD), 0)
    smooth(box('gauge', (0, 0.95, 0.46), (0.3, 1.2, 0.06), dark, bevel=0.02, seg=1), 35)
    smooth(tube('cable', [(-0.45, 1.55, 0), (0, 1.75, 0), (0.45, 1.55, 0)], [0.03, 0.03, 0.03], dark, sides=4, sub=2), 180)
    finish('b_batt', 300, ao=0.5, prev={'dist': 4, 'target': (0, 0.9, 0)})
if want('b_battL'):
    reset(); mats()
    smooth(box('bar', (0, 0.5, 0), (0.16, 1.0, 0.03), cyan), 0)
    finish('b_battL', 12, ao=0.0, prev={'dist': 2, 'target': (0, 0.5, 0)})

# stable: a roof on four posts over a hay trough, a low fence at the back and a water bucket; the grazers live around it
if want('b_pen'):
    reset(); mats(); hay = mat('hay', '#d8b860', rough=0.9); wood = mat('wood', '#8a6a4a', rough=0.8)
    for sx in (-1, 1):
        for sz in (-1, 1): smooth(box('post%d%d' % (sx, sz), (sx * 1.05, 1.15, sz * 0.75), (0.12, 2.3 if sz < 0 else 2.0, 0.12), hullD), 0)
    r = box('roof', (0, 2.3, -0.1), (2.5, 0.08, 1.9), hull, bevel=0.03, seg=1); xform(r, rot=(-0.16, 0, 0), pivot=(0, 2.3, -0.1)); smooth(r, 35)
    smooth(box('rstr', (0, 2.18, 0.85), (2.5, 0.08, 0.04), stripe), 0)
    for y in (0.35, 0.75): smooth(box('rail%.2f' % y, (0, y, -0.75), (2.1, 0.08, 0.06), wood), 0)
    for s in (-1, 1): smooth(box('srail%d' % s, (s * 1.05, 0.55, -0.3), (0.06, 0.08, 0.9), wood), 0)
    smooth(box('trough', (0, 0.3, -0.35), (1.5, 0.3, 0.45), metal, bevel=0.03, seg=1, taper=(1.15, 1.15)), 35)
    smooth(ellipsoid('hayT', (0, 0.5, -0.35), (0.68, 0.12, 0.18), hay, seg=8, rings=4), 180)
    smooth(box('bale', (0.75, 0.25, 0.45), (0.55, 0.45, 0.4), hay, bevel=0.05, seg=1), 35); xform(OBJS[-1], rot=(0, 0.3, 0), pivot=(0.75, 0.25, 0.45))
    smooth(box('baleB', (0.75, 0.25, 0.45), (0.57, 0.05, 0.42), wood), 0); xform(OBJS[-1], rot=(0, 0.3, 0), pivot=(0.75, 0.25, 0.45))
    smooth(cyl('bucket', (-0.75, 0, 0.35), (-0.75, 0.4, 0.35), 0.2, 0.24, stripe, seg=10), 40)
    smooth(cyl('water', (-0.75, 0.36, 0.35), (-0.75, 0.37, 0.35), 0.22, 0.22, mat('water', '#7ad8ff', emit=0.4), seg=10), 40)
    smooth(ellipsoid('lamp', (0, 2.2, 0.6), (0.1, 0.06, 0.1), white, seg=6, rings=3), 180)
    finish('b_pen', 320, ao=0.5, prev={'dist': 5, 'target': (0, 1.0, 0)})

# ship workshop: a gantry crane with a hook, a cradle for the parts and a tool cabinet
if want('b_shop'):
    reset(); mats()
    for s in (-1, 1):
        smooth(tube('legA%d' % s, [(s * 1.3, 0, -0.5), (s * 1.3, 2.9, 0)], [0.08, 0.07], hullD, sides=5, sub=1), 180)
        smooth(tube('legB%d' % s, [(s * 1.3, 0, 0.5), (s * 1.3, 2.9, 0)], [0.08, 0.07], hullD, sides=5, sub=1), 180)
        smooth(box('foot%d' % s, (s * 1.3, 0.05, 0), (0.3, 0.1, 1.3), dark, bevel=0.02, seg=1), 35)
    smooth(box('beam', (0, 3.0, 0), (2.9, 0.22, 0.26), stripe, bevel=0.03, seg=1), 35)
    smooth(box('trolley', (0.3, 2.8, 0), (0.35, 0.2, 0.34), metal, bevel=0.02, seg=1), 35)
    smooth(cyl('chain', (0.3, 2.7, 0), (0.3, 1.7, 0), 0.025, 0.025, dark, seg=4), 40)
    smooth(torus('hook', (0.3, 1.6, 0), 0.1, 0.03, metal, seg=8, rseg=3, axis='Z'), 180)
    smooth(box('cradle', (0, 0.35, 0), (1.4, 0.2, 0.8), metal, bevel=0.03, seg=1), 35)
    for s in (-1, 1): smooth(box('arm%d' % s, (s * 0.55, 0.6, 0), (0.12, 0.35, 0.7), hullD, bevel=0.02, seg=1), 35)
    smooth(box('cab', (-0.9, 0.6, -0.85), (0.6, 1.2, 0.4), hull, bevel=0.03, seg=1), 35)
    for k in range(3): smooth(box('drawer%d' % k, (-0.9, 0.3 + k * 0.33, -0.64), (0.5, 0.25, 0.03), hullD), 0)
    smooth(box('scr', (-0.9, 1.3, -0.66), (0.4, 0.22, 0.02), mat('scr', '#7ef0d8', emit=0.9)), 0)
    smooth(ellipsoid('warn', (0, 3.15, 0), (0.09, 0.06, 0.09), amber, seg=6, rings=3), 180)
    finish('b_shop', 380, ao=0.5, prev={'dist': 6, 'target': (0, 1.4, 0)})

# frost turret: the base (fixed) and the head (turned by the game) with a wide nozzle, pivot at y = 1.05
if want('b_frost'):
    reset(); mats(); ice = mat('ice', '#9ae0ff', emit=0.5, rough=0.1)
    smooth(lathe('base', [(0.0, 0.0), (0.8, 0.0), (0.8, 0.12), (0.45, 0.45), (0.38, 0.9), (0.42, 1.05), (0.0, 1.05)], hull, seg=10), 30)
    for k in range(4):
        a = k / 4 * 2 * math.pi + 0.4
        smooth(box('tank%d' % k, (math.cos(a) * 0.55, 0.35, math.sin(a) * 0.55), (0.22, 0.5, 0.22), ice, bevel=0.05, seg=1), 35)
    smooth(torus('ring', (0, 0.15, 0), 0.76, 0.05, ice, seg=12, rseg=3), 180)
    finish('b_frost', 200, ao=0.4, prev={'dist': 4, 'target': (0, 0.6, 0)})
if want('b_frostH'):
    reset(); mats(); ice = mat('ice', '#9ae0ff', emit=0.8, rough=0.1)
    smooth(ellipsoid('head', (0, 0.18, -0.05), (0.42, 0.3, 0.5), hull, seg=10, rings=6), 180)
    smooth(cyl('neck', (0, 0.18, 0.3), (0, 0.18, 0.7), 0.13, 0.11, hullD, seg=8), 40)
    smooth(cyl('nozzle', (0, 0.18, 0.7), (0, 0.18, 1.0), 0.11, 0.24, metal, seg=10, caps=False), 40)
    smooth(cyl('mouth', (0, 0.18, 0.96), (0, 0.18, 0.98), 0.21, 0.21, ice, seg=10), 40)
    for k in range(3): smooth(torus('fin%d' % k, (0, 0.18, 0.38 + k * 0.1), 0.15, 0.025, ice, seg=8, rseg=3, axis='Z'), 180)
    smooth(box('str', (0, 0.47, -0.05), (0.3, 0.03, 0.6), stripe), 0)
    finish('b_frostH', 220, ao=0.3, prev={'dist': 3, 'target': (0, 0.2, 0.3)})

# laser turret: a three-legged pedestal and a long single barrel with a red lens, pivot at y = 1.2
if want('b_laser'):
    reset(); mats()
    for k in range(3):
        a = k / 3 * 2 * math.pi
        smooth(tube('leg%d' % k, [(math.cos(a) * 0.85, 0, math.sin(a) * 0.85), (math.cos(a) * 0.5, 0.6, math.sin(a) * 0.5), (0, 1.0, 0)], [0.07, 0.07, 0.08], hullD, sides=5, sub=1), 180)
        smooth(cyl('pad%d' % k, (math.cos(a) * 0.85, 0, math.sin(a) * 0.85), (math.cos(a) * 0.85, 0.08, math.sin(a) * 0.85), 0.14, 0.12, dark, seg=6), 40)
    smooth(cyl('col', (0, 0.6, 0), (0, 1.2, 0), 0.2, 0.18, hull, seg=10), 40)
    smooth(torus('ring', (0, 1.0, 0), 0.21, 0.04, stripe, seg=10, rseg=3), 180)
    finish('b_laser', 200, ao=0.4, prev={'dist': 4, 'target': (0, 0.7, 0)})
if want('b_laserH'):
    reset(); mats(); red = mat('lens', '#ff3a4a', emit=2.0, rough=0.1)
    smooth(box('body', (0, 0.15, -0.1), (0.5, 0.4, 0.8), hull, bevel=0.08, seg=2), 35)
    smooth(cyl('barrel', (0, 0.17, 0.25), (0, 0.17, 1.35), 0.1, 0.08, hullD, seg=10), 40)
    for k in range(3): smooth(torus('coil%d' % k, (0, 0.17, 0.5 + k * 0.25), 0.12, 0.035, stripe, seg=10, rseg=3, axis='Z'), 180)
    smooth(cyl('lensH', (0, 0.17, 1.3), (0, 0.17, 1.42), 0.13, 0.13, dark, seg=10), 40)
    smooth(cyl('lens', (0, 0.17, 1.42), (0, 0.17, 1.44), 0.09, 0.09, red, seg=10), 40)
    smooth(box('fin', (0, 0.4, -0.25), (0.06, 0.2, 0.4), metal), 0)
    finish('b_laserH', 220, ao=0.3, prev={'dist': 3.2, 'target': (0, 0.2, 0.5)})

# shock trap: a low octagonal plate with four coils at the corners and a grid that glows when it is armed
if want('b_trap'):
    reset(); mats()
    smooth(lathe('plate', [(0.0, 0.12), (0.95, 0.12), (1.05, 0.05), (1.05, -0.3), (0.0, -0.3)], hullD, seg=8), 30)
    keep(torus('grid1', (0, 0.13, 0), 0.7, 0.03, cyan, seg=8, rseg=3)); smooth(OBJS[-1], 180)
    keep(torus('grid2', (0, 0.13, 0), 0.38, 0.03, cyan, seg=8, rseg=3)); smooth(OBJS[-1], 180)
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        smooth(box('spoke%d' % k, (math.cos(a) * 0.52, 0.13, math.sin(a) * 0.52), (0.04, 0.02, 0.36), cyan), 0); xform(OBJS[-1], rot=(0, -a + math.pi / 2, 0), pivot=(math.cos(a) * 0.52, 0.13, math.sin(a) * 0.52))
        x, z = math.cos(a) * 0.85, math.sin(a) * 0.85
        smooth(cyl('coil%d' % k, (x, 0.1, z), (x, 0.45, z), 0.09, 0.07, metal, seg=6), 40)
        for y in (0.2, 0.32): smooth(torus('w%d%.2f' % (k, y), (x, y, z), 0.095, 0.025, stripe, seg=6, rseg=3), 180)
        smooth(ellipsoid('tip%d' % k, (x, 0.5, z), (0.06, 0.06, 0.06), cyan, seg=6, rings=3), 180)
    finish('b_trap', 260, ao=0.3, prev={'dist': 3.5, 'target': (0, 0.2, 0)})

# garage: a shelter open at the front (+z), 3.6 wide and 4 deep, with a charging post; the rover parks inside
if want('b_garage'):
    reset(); mats()
    smooth(box('slab', (0, -0.15, 0), (3.6, 0.4, 4.0), hullD, bevel=0.03, seg=1), 35)
    smooth(box('back', (0, 1.4, -1.85), (3.6, 2.8, 0.25), hull, bevel=0.03, seg=1), 35)
    for s in (-1, 1):
        smooth(box('side%d' % s, (1.68 * s, 1.4, -0.4), (0.22, 2.8, 2.9), hull, bevel=0.03, seg=1), 35)
        smooth(box('post%d' % s, (1.68 * s, 1.4, 1.85), (0.26, 2.8, 0.26), hullD, bevel=0.03, seg=1), 35)
        smooth(box('sstr%d' % s, (1.8 * s, 1.5, -0.4), (0.02, 0.12, 2.7), stripe), 0)
        smooth(box('swin%d' % s, (1.68 * s, 1.9, -0.4), (0.26, 0.4, 1.6), glass), 0)
    smooth(box('roof', (0, 2.9, 0), (3.9, 0.2, 4.2), hull, bevel=0.04, seg=1), 35)
    smooth(box('rstr', (0, 2.9, 2.1), (3.9, 0.12, 0.04), stripe), 0)
    smooth(box('sign', (0, 2.55, 1.9), (1.4, 0.35, 0.06), dark), 0)
    smooth(box('signL', (0, 2.55, 1.94), (1.1, 0.12, 0.02), cyan), 0)
    smooth(box('charger', (-1.2, 0.7, -1.5), (0.5, 1.4, 0.4), metal, bevel=0.04, seg=1), 35)
    smooth(box('chL', (-1.2, 1.1, -1.29), (0.25, 0.25, 0.02), cyan), 0)
    smooth(tube('cable', [(-1.2, 0.5, -1.3), (-0.9, 0.1, -0.9), (-0.6, 0.1, -0.6)], [0.04, 0.04, 0.04], dark, sides=4, sub=2), 180)
    smooth(box('rack', (1.25, 1.3, -1.6), (0.7, 0.08, 0.3), metal), 0)
    smooth(box('tools', (1.25, 1.5, -1.62), (0.6, 0.3, 0.06), stripe), 0)
    for s in (-1, 1): smooth(ellipsoid('lamp%d' % s, (1.2 * s, 2.75, 1.7), (0.12, 0.05, 0.12), white, seg=6, rings=3), 180)
    finish('b_garage', 340, ao=0.6, prev={'dist': 9, 'target': (0, 1.4, 0), 'views': ((0.5, 0.3), (2.8, 0.3))})

# rover: a six-wheeled buggy with a glass cab at the front (+z); the wheels (b_wheel) are drawn by the game, which turns them
if want('b_rover'):
    reset(); mats(); light2 = mat('head', '#fff8e0', emit=2.5)
    smooth(box('chassis', (0, 0.7, 0), (1.7, 0.35, 3.4), metal, bevel=0.05, seg=1), 35)
    smooth(box('body', (0, 1.0, -0.2), (1.8, 0.4, 3.2), hull, bevel=0.08, seg=2), 35)
    for s in (-1, 1):
        smooth(box('fender%d' % s, (0.95 * s, 1.05, 0), (0.3, 0.12, 3.5), hullD, bevel=0.03, seg=1), 35)
        smooth(box('str%d' % s, (0.92 * s, 0.95, -0.2), (0.04, 0.1, 3.0), stripe), 0)
        smooth(ellipsoid('hl%d' % s, (0.55 * s, 1.05, 1.42), (0.14, 0.1, 0.06), light2, seg=8, rings=4), 180)
    smooth(ellipsoid('cab', (0, 1.25, 0.55), (0.8, 0.7, 0.95), glass, seg=12, rings=6), 180)
    keep(torus('cabF', (0, 0, 0), 0.82, 0.05, hullD, seg=14, rseg=3, axis='X')); xform(OBJS[-1], scale=(1, 0.86, 1.18)); xform(OBJS[-1], loc=(0, 1.25, 0.55)); smooth(OBJS[-1], 180)
    smooth(box('bed', (0, 1.3, -1.1), (1.6, 0.25, 1.2), hullD, bevel=0.03, seg=1), 35)
    smooth(box('crate', (0.3, 1.6, -1.1), (0.55, 0.4, 0.55), stripe, bevel=0.03, seg=1), 35)
    smooth(cyl('tank', (-0.45, 1.65, -1.5), (-0.45, 1.65, -0.7), 0.2, 0.2, hull, seg=8), 40)
    smooth(cyl('ant', (-0.6, 1.4, -1.6), (-0.65, 2.6, -1.7), 0.025, 0.015, metal, seg=5), 180)
    smooth(ellipsoid('antL', (-0.65, 2.62, -1.7), (0.05, 0.05, 0.05), amber, seg=6, rings=3), 180)
    smooth(box('bump', (0, 0.75, 1.75), (1.6, 0.22, 0.15), dark, bevel=0.03, seg=1), 35)
    smooth(box('bumpR', (0, 0.75, -1.75), (1.6, 0.22, 0.15), dark, bevel=0.03, seg=1), 35)
    for z in (-1.2, 0, 1.2):
        for s in (-1, 1): smooth(box('axle%d%.1f' % (s, z), (0.8 * s, 0.5, z), (0.4, 0.1, 0.12), dark), 0)
    finish('b_rover', 520, ao=0.5, prev={'dist': 6.5, 'target': (0, 0.9, 0)})
if want('b_wheel'):
    reset(); mats(); tire = mat('tire', '#2a2e36', rough=0.9)
    smooth(cyl('tire', (-0.17, 0, 0), (0.17, 0, 0), 0.45, 0.45, tire, seg=12), 40)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        t = box('tread%d' % k, (0, math.cos(a) * 0.45, math.sin(a) * 0.45), (0.36, 0.07, 0.1), tire); xform(t, rot=(-a, 0, 0), pivot=(0, math.cos(a) * 0.45, math.sin(a) * 0.45)); smooth(t, 0)
    for s in (-1, 1):
        smooth(cyl('hub%d' % s, (0.17 * s, 0, 0), (0.2 * s, 0, 0), 0.25, 0.22, hull, seg=10), 40)
        smooth(cyl('cap%d' % s, (0.2 * s, 0, 0), (0.22 * s, 0, 0), 0.08, 0.08, stripe, seg=8), 40)
    finish('b_wheel', 220, ao=0.3, prev={'dist': 2, 'target': (0, 0, 0)})

# ---------- the camps on the other planets ----------
# stilt hut (Nerea): a 2.8 m deck whose top is at y = 1.6, on stilts long enough to reach the sea floor, a roof on four posts
if want('b_stilt'):
    reset(); mats(); wood = mat('wood', '#8a6a4a', rough=0.8)
    for sx in (-1, 1):
        for sz in (-1, 1):
            smooth(cyl('stilt%d%d' % (sx, sz), (sx * 1.25, -1.6, sz * 1.25), (sx * 1.25, 1.5, sz * 1.25), 0.11, 0.1, hullD, seg=6), 40)
            smooth(box('rpost%d%d' % (sx, sz), (sx * 1.3, 2.75, sz * 1.3), (0.1, 2.3, 0.1), hullD), 0)
    smooth(box('brace', (0, 0.2, 0), (2.6, 0.08, 0.08), metal), 0); smooth(box('brace2', (0, 0.2, 0), (0.08, 0.08, 2.6), metal), 0)
    smooth(box('deck', (0, 1.5, 0), (2.9, 0.2, 2.9), hull, bevel=0.03, seg=1), 35)
    for k in range(4): smooth(box('plank%d' % k, (-1.05 + k * 0.7, 1.61, 0), (0.62, 0.02, 2.8), wood), 0)
    for s in (-1, 1):
        smooth(box('railS%d' % s, (1.38 * s, 2.15, 0), (0.06, 0.06, 2.8), metal), 0)
    smooth(box('railB', (0, 2.15, -1.38), (2.8, 0.06, 0.06), metal), 0)
    r = box('roof', (0, 3.9, 0), (3.3, 0.12, 3.3), stripe, bevel=0.03, seg=1); xform(r, rot=(0.12, 0, 0), pivot=(0, 3.9, 0)); smooth(r, 35)
    for k in range(5): smooth(box('step%d' % k, (0, 1.4 - k * 0.32, 1.6 + k * 0.18), (0.8, 0.06, 0.22), wood), 0)
    for s in (-1, 1): smooth(box('lad%d' % s, (0.42 * s, 0.75, 1.95), (0.06, 1.7, 0.06), metal), 0); xform(OBJS[-1], rot=(0.5, 0, 0), pivot=(0.42 * s, 0.75, 1.95))
    smooth(ellipsoid('lamp', (0, 3.75, 0), (0.12, 0.06, 0.12), white, seg=6, rings=3), 180)
    finish('b_stilt', 360, ao=0.5, prev={'dist': 8, 'target': (0, 1.5, 0)})

# tide pump (Nerea): a drum with a float on a rocker arm that the tide moves, and a glowing gauge
if want('b_tide'):
    reset(); mats(); sea = mat('sea', '#7ef0ff', emit=0.9)
    feet(1.4, 1.4, dark)
    smooth(cyl('drum', (0, 0.1, 0), (0, 1.2, 0), 0.6, 0.6, hull, seg=12), 40)
    smooth(torus('band', (0, 0.7, 0), 0.61, 0.04, stripe, seg=12, rseg=3), 180)
    smooth(cyl('mast', (0, 1.2, 0), (0, 2.2, 0), 0.12, 0.1, hullD, seg=8), 40)
    smooth(box('arm', (0.55, 2.25, 0), (1.5, 0.1, 0.12), metal, bevel=0.02, seg=1), 35); xform(OBJS[-1], rot=(0, 0, -0.25), pivot=(0, 2.25, 0))
    smooth(cyl('rod', (1.2, 2.05, 0), (1.2, 0.5, 0), 0.04, 0.04, metal, seg=5), 40)
    smooth(ellipsoid('float', (1.2, 0.4, 0), (0.28, 0.2, 0.28), stripe, seg=8, rings=4), 180)
    smooth(box('gauge', (0, 0.75, 0.6), (0.35, 0.5, 0.04), sea), 0)
    smooth(cyl('pipe', (-0.6, 0.4, 0), (-1.1, 0.1, 0), 0.08, 0.08, dark, seg=6), 40)
    finish('b_tide', 260, ao=0.4, prev={'dist': 5, 'target': (0.3, 1.0, 0)})

# camp lightning rod (Brontea): a 6 m mast with copper rings and a ball at the top
if want('b_brod'):
    reset(); mats(); cop = mat('copper', '#c87a40', rough=0.35); ball = mat('ball', '#bfe0ff', emit=0.6, rough=0.1)
    for k in range(3):
        a = k / 3 * 2 * math.pi
        smooth(tube('leg%d' % k, [(math.cos(a) * 0.7, 0, math.sin(a) * 0.7), (0, 1.6, 0)], [0.06, 0.05], hullD, sides=5, sub=1), 180)
    smooth(cyl('base', (0, 0, 0), (0, 0.3, 0), 0.4, 0.35, dark, seg=8), 40)
    smooth(cyl('mast', (0, 0.3, 0), (0, 5.8, 0), 0.09, 0.05, metal, seg=8), 40)
    for k in range(4): smooth(torus('ring%d' % k, (0, 3.0 + k * 0.6, 0), 0.16 - k * 0.02, 0.04, cop, seg=10, rseg=3), 180)
    smooth(ellipsoid('ball', (0, 5.9, 0), (0.22, 0.22, 0.22), ball, seg=10, rings=6), 180)
    smooth(box('str', (0, 1.0, 0), (0.24, 0.12, 0.24), stripe), 0)
    finish('b_brod', 220, ao=0.3, prev={'dist': 8, 'target': (0, 2.8, 0)})

# air filter (Limora): a cabinet with a big fan grille and three glowing filter cans
if want('b_filter'):
    reset(); mats(); fl = mat('filt', '#b8f060', emit=1.0)
    feet(1.4, 1.0, dark)
    smooth(box('body', (0, 0.85, 0), (1.3, 1.4, 0.9), hull, bevel=0.06, seg=2), 35)
    smooth(cyl('grille', (0, 1.05, 0.44), (0, 1.05, 0.5), 0.45, 0.45, dark, seg=12), 40)
    for k in range(4): smooth(box('blade%d' % k, (0, 1.05, 0.5), (0.8, 0.12, 0.03), metal), 0); xform(OBJS[-1], rot=(0, 0, k * math.pi / 4), pivot=(0, 1.05, 0.5))
    for k in range(3): smooth(cyl('can%d' % k, (-0.4 + k * 0.4, 1.55, -0.1), (-0.4 + k * 0.4, 2.0, -0.1), 0.13, 0.13, fl, seg=8), 40)
    smooth(box('str', (0, 0.3, 0.46), (1.1, 0.08, 0.02), stripe), 0)
    smooth(tube('hose', [(0.65, 1.2, 0), (1.0, 0.9, 0.2), (1.1, 0.3, 0.5)], [0.06, 0.06, 0.06], dark, sides=5, sub=2), 180)
    smooth(ellipsoid('mask', (1.1, 0.25, 0.55), (0.16, 0.12, 0.12), hullD, seg=8, rings=4), 180)
    finish('b_filter', 300, ao=0.5, prev={'dist': 5, 'target': (0, 1.0, 0)})

# gas still (Limora): a tank with a dome, a coiled pipe and a small blue flame
if want('b_still'):
    reset(); mats(); flame = mat('flame', '#8ad8ff', emit=2.0); gas = mat('gas', '#b8e060', emit=0.5, rough=0.1)
    feet(1.5, 1.5, dark)
    smooth(cyl('tank', (0, 0.15, 0), (0, 1.4, 0), 0.65, 0.65, hullD, seg=12), 40)
    smooth(ellipsoid('dome', (0, 1.4, 0), (0.65, 0.45, 0.65), gas, seg=12, rings=6), 180)
    smooth(torus('band', (0, 0.9, 0), 0.66, 0.04, stripe, seg=12, rseg=3), 180)
    pts = [(0.65 + 0.25 * math.cos(t * 0.8), 0.3 + t * 0.09, 0.25 * math.sin(t * 0.8)) for t in range(12)]
    smooth(tube('coil', pts, [0.04] * len(pts), metal, sides=4, sub=1), 180)
    smooth(cyl('burner', (-0.75, 0, 0.3), (-0.75, 0.25, 0.3), 0.15, 0.12, dark, seg=8), 40)
    smooth(ellipsoid('flame', (-0.75, 0.38, 0.3), (0.08, 0.15, 0.08), flame, seg=6, rings=3), 180)
    smooth(cyl('chim', (0.2, 1.7, -0.2), (0.2, 2.4, -0.2), 0.08, 0.06, metal, seg=6), 40)
    finish('b_still', 300, ao=0.4, prev={'dist': 5, 'target': (0, 1.0, 0)})

# wind anchor (Zefira): a heavy block pinned to the rock by four chained stakes, with a glowing ring
if want('b_wanchor'):
    reset(); mats(); rune = mat('rune', '#9af4ff', emit=1.4)
    smooth(box('block', (0, 0.55, 0), (1.1, 1.0, 1.1), hullD, bevel=0.12, seg=2, taper=(0.8, 0.8)), 35)
    smooth(torus('ring', (0, 1.2, 0), 0.45, 0.06, rune, seg=12, rseg=3), 180)
    smooth(cyl('post', (0, 1.0, 0), (0, 2.0, 0), 0.12, 0.08, metal, seg=8), 40)
    smooth(ellipsoid('top', (0, 2.05, 0), (0.15, 0.15, 0.15), rune, seg=8, rings=4), 180)
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4; x, z = math.cos(a) * 1.4, math.sin(a) * 1.4
        smooth(cyl('stake%d' % k, (x, -0.4, z), (x, 0.35, z), 0.08, 0.06, dark, seg=6), 40)
        smooth(tube('chain%d' % k, [(x, 0.3, z), (x * 0.7, 0.45, z * 0.7), (x * 0.4, 0.8, z * 0.4)], [0.035, 0.035, 0.035], metal, sides=4, sub=1), 180)
    smooth(box('str', (0, 0.55, 0.56), (0.7, 0.1, 0.02), stripe), 0)
    finish('b_wanchor', 260, ao=0.4, prev={'dist': 5, 'target': (0, 0.8, 0)})

# wind turbine (Zefira): a slim tower with a nacelle; the rotor (b_windR) turns round the z axis at y = 4.2, z = 0.55
if want('b_wind'):
    reset(); mats()
    smooth(cyl('foot', (0, 0, 0), (0, 0.3, 0), 0.55, 0.5, dark, seg=10), 40)
    smooth(cyl('tower', (0, 0.3, 0), (0, 4.1, 0), 0.22, 0.12, hull, seg=10), 40)
    smooth(torus('band', (0, 1.0, 0), 0.21, 0.04, stripe, seg=10, rseg=3), 180)
    smooth(ellipsoid('nacelle', (0, 4.2, 0), (0.25, 0.25, 0.55), hullD, seg=10, rings=6), 180)
    smooth(box('tail', (0, 4.35, -0.7), (0.04, 0.4, 0.4), stripe), 0)
    smooth(box('lamp', (0, 4.47, 0), (0.08, 0.05, 0.08), amber), 0)
    finish('b_wind', 200, ao=0.3, prev={'dist': 7, 'target': (0, 2.5, 0)})
if want('b_windR'):
    reset(); mats()
    smooth(ellipsoid('hub', (0, 0, 0.05), (0.14, 0.14, 0.2), stripe, seg=8, rings=4), 180)
    for k in range(3):
        a = k / 3 * 2 * math.pi
        b = box('blade%d' % k, (0, 0.85, 0), (0.18, 1.6, 0.03), hull, bevel=0.01, seg=1, taper=(0.5, 1))
        xform(b, rot=(0, 0.25, 0), pivot=(0, 0.85, 0)); xform(b, rot=(0, 0, a)); smooth(b, 35)
    finish('b_windR', 80, ao=0.1, prev={'dist': 4, 'target': (0, 0, 0)})

# ---------- the base that grows ----------
# upper floor: a 2 x 2 slab whose top is at y = 2.65 (just above the walls), on four slim posts, with a stripe on the edge
if want('b_roof'):
    reset(); mats()
    smooth(box('slab', (0, 2.52, 0), (2.0, 0.26, 2.0), hullD, bevel=0.03, seg=1), 35)
    for k in range(2):
        for j in range(2): smooth(box('plate%d%d' % (k, j), (-0.5 + k, 2.655, -0.5 + j), (0.94, 0.03, 0.94), hull, bevel=0.01, seg=1), 35)
    for s in (-1, 1): smooth(box('edge%d' % s, (0, 2.45, 1.0 * s), (2.0, 0.08, 0.04), stripe), 0)
    for sx in (-1, 1):
        for sz in (-1, 1): smooth(box('post%d%d' % (sx, sz), (sx * 0.92, 1.2, sz * 0.92), (0.1, 2.4, 0.1), metal), 0)
    finish('b_roof', 160, ao=0.3, prev={'dist': 5, 'target': (0, 1.5, 0)})

# stairs: a 2 m wide flight that climbs from the front edge (z = +1, ground) to the back edge (z = -1, y = 2.65), with a rail
if want('b_stairs'):
    reset(); mats()
    n = 9
    for k in range(n):
        z = 1.0 - (k + 0.5) * 2.0 / n; y = (k + 1) * 2.65 / n
        smooth(box('step%d' % k, (0, y - 0.06, z), (1.8, 0.12, 2.0 / n + 0.02), hull if k % 2 else hullD, bevel=0.01, seg=1), 35)
    for s in (-1, 1):
        st = box('string%d' % s, (0.92 * s, 1.3, 0), (0.08, 0.22, 3.3), metal); xform(st, rot=(0.92, 0, 0), pivot=(0.92 * s, 1.3, 0)); smooth(st, 0)
        rl = box('rail%d' % s, (0.95 * s, 2.25, 0), (0.05, 0.05, 3.3), stripe); xform(rl, rot=(0.92, 0, 0), pivot=(0.95 * s, 2.25, 0)); smooth(rl, 0)
        for z in (0.8, -0.1, -0.95): smooth(box('rp%d%.1f' % (s, z), (0.95 * s, 1.0 + (1 - z) * 1.32 * 0.5, z), (0.05, 0.9, 0.05), metal), 0)
    smooth(box('back', (0, 1.3, -0.95), (1.8, 2.6, 0.08), hullD), 0)
    finish('b_stairs', 200, ao=0.4, prev={'dist': 6, 'target': (0, 1.3, 0), 'views': ((0.8, 0.3), (2.4, 0.3))})

# the badge of a machine at level II: two gold chevrons
if want('b_lvl'):
    reset(); mats(); gold = mat('gold', '#ffd060', emit=1.2, rough=0.3)
    for k in range(2):
        for s in (-1, 1):
            c = box('chev%d%d' % (k, s), (0.11 * s, 0.1 + k * 0.17, 0), (0.26, 0.07, 0.05), gold); xform(c, rot=(0, 0, -0.6 * s), pivot=(0.11 * s, 0.1 + k * 0.17, 0)); smooth(c, 0)
    finish('b_lvl', 60, ao=0.0, prev={'dist': 1.5, 'target': (0, 0.2, 0)})

# ---------- the eras of the base ----------
# the tower of the base near the ship: one segment per era (1.4 m each, stacked), and the top with the beacon
if want('b_eraS'):
    reset(); mats(); ring = mat('ring', '#7ef0d8', emit=2.0, rough=0.3)
    smooth(lathe('core', [(0.0, 0.0), (0.62, 0.0), (0.62, 0.12), (0.5, 0.2), (0.46, 1.2), (0.56, 1.28), (0.56, 1.4), (0.0, 1.4)], hullD, seg=8), 35)
    smooth(torus('glow', (0, 0.72, 0), 0.47, 0.04, ring, seg=16, rseg=4), 0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        smooth(box('rib%d' % k, (math.cos(a) * 0.5, 0.7, math.sin(a) * 0.5), (0.1, 1.2, 0.1), metal), 0)
    finish('b_eraS', 160, ao=0.3, prev={'dist': 4, 'target': (0, 0.7, 0)})
if want('b_eraT'):
    reset(); mats(); beam = mat('beam', '#ffd060', emit=3.0, rough=0.2)
    smooth(cyl('neck', (0, 0, 0), (0, 0.4, 0), 0.45, 0.3, hull, seg=8), 35)
    smooth(cyl('mast', (0, 0.4, 0), (0, 1.6, 0), 0.06, 0.04, metal, seg=6), 0)
    smooth(ellipsoid('orb', (0, 1.75, 0), (0.18, 0.18, 0.18), beam, seg=10, rings=6), 60)
    for k in range(3):
        a = k * 2 * math.pi / 3
        st = box('fin%d' % k, (math.cos(a) * 0.25, 0.75, math.sin(a) * 0.25), (0.04, 0.7, 0.18), stripe); xform(st, rot=(0, -a, 0), pivot=(math.cos(a) * 0.25, 0.75, math.sin(a) * 0.25)); smooth(st, 0)
    finish('b_eraT', 100, ao=0.2, prev={'dist': 3, 'target': (0, 0.9, 0)})

# ---------- more furniture ----------
# rug: an oval rug lying on the floor, 2.2 × 1.4 m, with rings of colour
if want('b_rug'):
    reset(); mats(); wool = mat('wool', '#b05a48', rough=0.9); wool2 = mat('wool2', '#e8c090', rough=0.9); wool3 = mat('wool3', '#3a8a8a', rough=0.9)
    for k, (r, m, y) in enumerate(((1.0, wool, 0.02), (0.82, wool2, 0.03), (0.66, wool, 0.035), (0.42, wool3, 0.04), (0.18, wool2, 0.045))):  # stacked discs, each a little higher
        c = cyl('ring%d' % k, (0, 0, 0), (0, y, 0), r, r, m, seg=28); xform(c, scale=(1.1, 1, 0.7)); smooth(c, 0)
    finish('b_rug', 420, ao=0.1, prev={'dist': 3.5, 'target': (0, 0, 0), 'views': ((0.6, 0.6), (2.4, 0.5))})

# floor lamp: 1.7 m, a round foot, a thin pole and a warm shade
if want('b_flamp'):
    reset(); mats(); shade = mat('shade', '#ffe2b0', emit=0.9, rough=0.7)
    smooth(lathe('foot', [(0.0, 0.0), (0.3, 0.0), (0.3, 0.05), (0.1, 0.1), (0.0, 0.1)], dark, seg=12), 30)
    smooth(cyl('pole', (0, 0.1, 0), (0, 1.45, 0), 0.03, 0.025, metal, seg=6), 40)
    smooth(torus('band', (0, 0.8, 0), 0.035, 0.012, stripe, seg=8, rseg=3), 0)
    smooth(lathe('shade', [(0.14, 1.75), (0.3, 1.38), (0.28, 1.37), (0.12, 1.74)], shade, seg=14), 0)
    smooth(ellipsoid('bulb', (0, 1.5, 0), (0.08, 0.1, 0.08), white, seg=8, rings=4), 180)
    finish('b_flamp', 160, ao=0.2, prev={'dist': 3.5, 'target': (0, 0.9, 0)})

# picture of the planets: a frame on an easel, facing +z; the game paints the planets on the dark canvas
# (canvas centre at y 1.3, z 0.07, 1.0 × 0.7)
if want('b_paint'):
    reset(); mats(); wood = mat('woodF', '#8a5a3a', rough=0.6); canvas = mat('canvas', '#101a38', emit=0.15, rough=0.8)
    smooth(box('canvas', (0, 1.3, 0.04), (1.0, 0.7, 0.03), canvas), 0)
    for k, (c, s) in enumerate((((0, 1.68, 0.05), (1.16, 0.08, 0.08)), ((0, 0.92, 0.05), (1.16, 0.08, 0.08)), ((-0.54, 1.3, 0.05), (0.08, 0.84, 0.08)), ((0.54, 1.3, 0.05), (0.08, 0.84, 0.08)))):
        smooth(box('fr%d' % k, c, s, wood, bevel=0.015, seg=1), 35)
    smooth(box('gold', (0, 1.68, 0.095), (0.3, 0.03, 0.01), stripe), 0)
    for s in (-1, 1):
        smooth(cyl('leg%d' % s, (0.42 * s, 0, 0.12), (0.3 * s, 1.75, -0.06), 0.03, 0.025, wood, seg=6), 0)
    smooth(cyl('legB', (0, 0, -0.45), (0, 1.6, -0.05), 0.03, 0.025, wood, seg=6), 0)
    smooth(box('ledge', (0, 0.86, 0.1), (1.0, 0.04, 0.12), wood), 0)
    finish('b_paint', 180, ao=0.3, prev={'dist': 3.5, 'target': (0, 1.0, 0)})

# trophy case: a cabinet 1.6 m wide and 1.85 high, open at the front, with two shelves of four places
# (shelf tops at y 0.6 and 1.25, places at x -0.54, -0.18, 0.18, 0.54, z 0.05); the game puts the trophies there
if want('b_troph'):
    reset(); mats(); velvet = mat('velvet', '#5a2a48', rough=0.9)
    smooth(box('back', (0, 0.95, -0.22), (1.6, 1.8, 0.06), velvet), 0)
    for s in (-1, 1): smooth(box('side%d' % s, (0.78 * s, 0.95, 0), (0.08, 1.8, 0.5), hull, bevel=0.02, seg=1), 35)
    smooth(box('top', (0, 1.88, 0), (1.7, 0.08, 0.56), hullD, bevel=0.02, seg=1), 35)
    smooth(box('base', (0, 0.12, 0), (1.7, 0.24, 0.56), metal, bevel=0.02, seg=1), 35)
    for k, y in enumerate((0.58, 1.23)): smooth(box('shelf%d' % k, (0, y, 0), (1.5, 0.04, 0.44), glass), 0)
    smooth(box('strip', (0, 0.2, 0.285), (1.4, 0.05, 0.02), stripe), 0)
    for s in (-1, 1): smooth(box('light%d' % s, (0.72 * s, 1.6, 0.1), (0.03, 0.3, 0.03), cyan), 0)
    for k in range(4): smooth(cyl('plinth%d' % k, (-0.54 + 0.36 * k, 0.24, 0.05), (-0.54 + 0.36 * k, 0.3, 0.05), 0.1, 0.1, hullD, seg=8), 0)
    finish('b_troph', 220, ao=0.4, prev={'dist': 4, 'target': (0, 1.0, 0)})

# ORA's antenna: a console with a screen and a mast with a dish that looks at the sky
if want('b_ant'):
    reset(); mats(); scr = mat('scrA', '#7ef0d8', emit=1.4)
    smooth(box('desk', (0, 0.45, 0.25), (1.0, 0.9, 0.6), hull, bevel=0.04, seg=1), 35)
    smooth(box('scr', (0, 1.0, 0.38), (0.7, 0.4, 0.05), scr), 0); xform(OBJS[-1], rot=(-0.35, 0, 0), pivot=(0, 1.0, 0.38))
    smooth(box('scrF', (0, 1.0, 0.35), (0.8, 0.5, 0.05), dark), 0); xform(OBJS[-1], rot=(-0.35, 0, 0), pivot=(0, 1.0, 0.35))
    smooth(box('band', (0, 0.6, 0.555), (0.9, 0.06, 0.02), stripe), 0)
    smooth(cyl('mast', (0, 0, -0.3), (0, 3.4, -0.3), 0.08, 0.05, metal, seg=8), 40)
    for s in (-1, 1): smooth(cyl('brace%d' % s, (0.45 * s, 0, -0.5), (0, 1.6, -0.3), 0.025, 0.02, metal, seg=4), 0)
    d = lathe('dish', [(0.0, 0.0), (0.4, 0.06), (0.62, 0.2), (0.6, 0.22), (0.0, 0.03)], hull, seg=14, c=(0, 3.3, -0.3)); xform(d, rot=(0.7, 0, 0), pivot=(0, 3.3, -0.3)); smooth(d, 40)
    tip = cyl('feed', (0, 3.3, -0.3), (0, 3.75, -0.3), 0.02, 0.02, metal, seg=4); xform(tip, rot=(0.7, 0, 0), pivot=(0, 3.3, -0.3)); smooth(tip, 0)
    led = ellipsoid('led', (0, 3.78, -0.3), (0.05, 0.05, 0.05), amber, seg=6, rings=4); xform(led, rot=(0.7, 0, 0), pivot=(0, 3.3, -0.3)); smooth(led, 0)
    finish('b_ant', 240, ao=0.3, prev={'dist': 6, 'target': (0, 1.8, 0)})

# Bruno's workshop: a recycling press with a hopper on top and a chute that drops the sorted minerals into a tray,
# a workbench with a vise and a welding arm, a scrap bin and a sign with a gear; about 2.6 × 1.8 m, facing +z
if want('b_bruno'):
    reset(); mats(); scr = mat('scrB', '#7ef0d8', emit=1.0); hot = mat('weld', '#ffd070', emit=2.0)
    # the press (left): a body, the hopper, two rollers seen through a window, the chute and the tray
    smooth(box('press', (-0.75, 0.75, -0.1), (1.0, 1.5, 0.9), hull, bevel=0.04, seg=1), 35)
    smooth(box('pressS', (-0.75, 0.25, 0.36), (0.9, 0.08, 0.02), stripe), 0)
    smooth(box('hopper', (-0.75, 1.72, -0.1), (0.9, 0.45, 0.8), hullD, bevel=0.02, seg=1, taper=(1.25, 1.25)), 35)
    smooth(box('win', (-0.75, 1.05, 0.36), (0.6, 0.35, 0.02), dark), 0)
    for k in (-1, 1): smooth(cyl('roll%d' % k, (-1.0, 1.05 + 0.08 * k, 0.37), (-0.5, 1.05 + 0.08 * k, 0.37), 0.06, 0.06, metal, seg=8), 40)
    smooth(box('chute', (-0.75, 0.62, 0.5), (0.4, 0.06, 0.4), metal), 0); xform(OBJS[-1], rot=(0.5, 0, 0), pivot=(-0.75, 0.62, 0.5))
    smooth(box('tray', (-0.75, 0.2, 0.72), (0.6, 0.18, 0.4), dark, bevel=0.02, seg=1), 35)
    for k, (c, col) in enumerate((((-0.92, 0.33, 0.7), '#a8b4c4'), ((-0.75, 0.34, 0.78), '#f0904a'), ((-0.6, 0.33, 0.68), '#e888ff'))):
        smooth(ellipsoid('ore%d' % k, c, (0.08, 0.06, 0.08), mat('ore%d' % k, col, emit=0.25), seg=6, rings=3), 0)
    smooth(ellipsoid('lampP', (-0.75, 1.98, 0.25), (0.07, 0.05, 0.07), amber, seg=6, rings=3), 180)
    # the workbench (right): top, legs, shelf, a vise, a screen and the welding arm with a hot tip
    smooth(box('top', (0.65, 0.92, 0), (1.3, 0.1, 0.8), hullD, bevel=0.02, seg=1), 35)
    for sx in (0.05, 1.25):
        for sz in (-0.33, 0.33): smooth(box('leg%.0f%.0f' % (sx * 10, sz * 10), (sx, 0.44, sz), (0.08, 0.88, 0.08), metal), 0)
    smooth(box('shelf', (0.65, 0.28, 0), (1.2, 0.05, 0.7), dark), 0)
    smooth(box('vise', (1.05, 1.04, 0.15), (0.24, 0.14, 0.2), stripe, bevel=0.02, seg=1), 35)
    smooth(box('scrF', (0.45, 1.32, -0.33), (0.6, 0.42, 0.05), dark), 0)
    smooth(box('scr', (0.45, 1.32, -0.3), (0.5, 0.32, 0.02), scr), 0)
    smooth(cyl('armA', (0.95, 0.97, -0.25), (0.95, 1.6, -0.25), 0.04, 0.035, metal, seg=6), 40)
    smooth(cyl('armB', (0.95, 1.6, -0.25), (0.6, 1.35, 0.12), 0.035, 0.03, metal, seg=6), 40)
    smooth(ellipsoid('joint', (0.95, 1.6, -0.25), (0.07, 0.07, 0.07), stripe, seg=6, rings=4), 180)
    smooth(ellipsoid('tip', (0.58, 1.33, 0.14), (0.035, 0.035, 0.035), hot, seg=6, rings=3), 180)
    smooth(box('plate', (0.55, 0.99, 0.12), (0.35, 0.03, 0.25), metal), 0)
    for k in range(3): smooth(box('box%d' % k, (0.3 + k * 0.35, 0.4, 0.05), (0.28, 0.18, 0.4), (stripe, hull, hullD)[k], bevel=0.02, seg=1), 35)
    # the scrap bin (front right) and the sign with a gear on a pole (back)
    smooth(cyl('bin', (1.55, 0, 0.55), (1.55, 0.55, 0.55), 0.24, 0.27, dark, seg=10), 40)
    smooth(torus('binR', (1.55, 0.55, 0.55), 0.26, 0.03, stripe, seg=10, rseg=3), 180)
    for k in range(3): smooth(box('scrap%d' % k, (1.5 + 0.08 * k, 0.6, 0.5 + 0.05 * k), (0.25, 0.04, 0.1), metal), 0); xform(OBJS[-1], rot=(0.3 * k, 0.8 * k, 0.4), pivot=(1.5 + 0.08 * k, 0.6, 0.5 + 0.05 * k))
    smooth(cyl('pole', (0, 0, -0.62), (0, 2.5, -0.62), 0.05, 0.045, metal, seg=6), 40)
    smooth(torus('gear', (0, 2.55, -0.6), 0.28, 0.07, stripe, seg=16, rseg=4, axis='Z'), 180)
    for k in range(8):
        a = k / 8 * math.tau
        smooth(box('tooth%d' % k, (math.cos(a) * 0.37, 2.55 + math.sin(a) * 0.37, -0.6), (0.1, 0.1, 0.1), stripe), 0)
    smooth(ellipsoid('hub', (0, 2.55, -0.58), (0.09, 0.09, 0.06), amber, seg=8, rings=4), 180)
    finish('b_bruno', 520, ao=0.5, prev={'dist': 6, 'target': (0, 1.2, 0)})

# the posts of the four of the lifeboat, each about 2.4 × 1.8 m, facing +z
# Dario's command post: a desk with three screens, a radio set and a tall mast with a flag and a warning light
if want('b_cmd'):
    reset(); mats(); scr = mat('scrC', '#7ef0d8', emit=1.2); red = mat('alarm', '#ff4a3a', emit=1.6); flag = mat('flagC', '#ffb040', rough=0.8)
    smooth(box('desk', (0, 0.42, 0.1), (2.0, 0.84, 0.8), hull, bevel=0.04, seg=1), 35)
    smooth(box('deskS', (0, 0.6, 0.51), (1.8, 0.06, 0.02), stripe), 0)
    smooth(box('top', (0, 0.87, 0.1), (2.1, 0.06, 0.9), hullD, bevel=0.02, seg=1), 35)
    for k, x in enumerate((-0.68, 0, 0.68)):
        a = (-0.35, 0, 0.35)[k]
        f = box('scrF%d' % k, (x, 1.3, -0.2), (0.62, 0.44, 0.05), dark); xform(f, rot=(0, a, 0), pivot=(x, 1.3, -0.2)); smooth(f, 0)
        s = box('scr%d' % k, (x, 1.3, -0.17), (0.54, 0.36, 0.02), scr); xform(s, rot=(0, a, 0), pivot=(x, 1.3, -0.2)); smooth(s, 0)
        smooth(cyl('arm%d' % k, (x, 0.9, -0.2), (x, 1.1, -0.2), 0.03, 0.03, metal, seg=5), 40)
    smooth(box('radio', (0.7, 0.98, 0.3), (0.4, 0.16, 0.25), metal, bevel=0.02, seg=1), 35)
    for k in range(3): smooth(cyl('knob%d' % k, (0.58 + k * 0.12, 0.98, 0.43), (0.58 + k * 0.12, 0.98, 0.46), 0.025, 0.025, amber, seg=6), 0)
    smooth(cyl('mic', (-0.6, 0.9, 0.3), (-0.55, 1.15, 0.25), 0.012, 0.012, dark, seg=4), 0)
    smooth(ellipsoid('micH', (-0.55, 1.17, 0.25), (0.04, 0.05, 0.04), dark, seg=6, rings=3), 0)
    smooth(cyl('mast', (-1.15, 0, -0.4), (-1.15, 3.4, -0.4), 0.05, 0.04, metal, seg=6), 40)
    smooth(box('flag', (-0.85, 3.05, -0.4), (0.55, 0.36, 0.02), flag), 0)
    smooth(box('flagS', (-0.85, 3.05, -0.385), (0.55, 0.08, 0.01), stripe), 0)
    smooth(ellipsoid('beacon', (-1.15, 3.48, -0.4), (0.09, 0.09, 0.09), red, seg=8, rings=4), 180)
    smooth(box('chairS', (0, 0.48, 0.9), (0.5, 0.08, 0.45), dark, bevel=0.02, seg=1), 35)
    smooth(box('chairB', (0, 0.8, 1.1), (0.5, 0.55, 0.06), dark, bevel=0.02, seg=1), 35)
    smooth(cyl('chairP', (0, 0.05, 0.9), (0, 0.45, 0.9), 0.04, 0.04, metal, seg=6), 40)
    finish('b_cmd', 600, ao=0.5, prev={'dist': 6, 'target': (0, 1.2, 0)})

# Livia's map room: a round table with a glowing star map on top (the game turns the rings), a chart rack and a lamp
if want('b_maps'):
    reset(); mats(); holo = mat('holo', '#7ef0ff', emit=1.6); paper = mat('paper', '#f0e2b8', rough=0.9); wood = mat('woodM', '#8a5a3a', rough=0.6)
    smooth(cyl('ped', (0, 0, 0), (0, 0.8, 0), 0.3, 0.22, hullD, seg=12), 40)
    smooth(cyl('table', (0, 0.8, 0), (0, 0.92, 0), 0.85, 0.85, hull, seg=20), 40)
    smooth(torus('rim', (0, 0.92, 0), 0.85, 0.03, stripe, seg=24, rseg=3), 180)
    smooth(cyl('disk', (0, 0.93, 0), (0, 0.95, 0), 0.7, 0.7, dark, seg=20), 40)
    for k, r in enumerate((0.25, 0.42, 0.6)): smooth(torus('orbit%d' % k, (0, 0.97, 0), r, 0.008, holo, seg=24, rseg=3), 0)
    smooth(ellipsoid('star', (0, 1.15, 0), (0.1, 0.1, 0.1), mat('sun', '#ffe080', emit=2.2), seg=8, rings=5), 180)
    for k, (a, r) in enumerate(((0.4, 0.25), (2.1, 0.42), (3.9, 0.6), (5.2, 0.42), (1.2, 0.6))):
        smooth(ellipsoid('pl%d' % k, (math.cos(a) * r, 0.99, math.sin(a) * r), (0.04, 0.04, 0.04), holo, seg=6, rings=3), 0)
    smooth(box('rack', (1.15, 0.9, -0.5), (0.5, 1.8, 0.35), wood, bevel=0.02, seg=1), 35)
    for k in range(4): smooth(cyl('roll%d' % k, (0.95, 0.5 + k * 0.35, -0.28), (1.35, 0.5 + k * 0.35, -0.28), 0.05, 0.05, paper, seg=8), 40)
    smooth(cyl('lampP', (-1.05, 0, -0.5), (-1.05, 1.7, -0.5), 0.03, 0.025, metal, seg=6), 40)
    smooth(lathe('lampS', [(0.08, 1.85), (0.22, 1.6), (0.2, 1.59), (0.07, 1.84)], mat('shadeM', '#ffe2b0', emit=0.9), seg=12, c=(-1.05, 0, -0.5)), 0)
    smooth(ellipsoid('lampB', (-1.05, 1.68, -0.5), (0.06, 0.07, 0.06), white, seg=6, rings=3), 180)
    finish('b_maps', 600, ao=0.4, prev={'dist': 5.5, 'target': (0, 1.0, 0)})

# Irene's lab: a bench with a microscope and racks of glowing specimen jars, and a tall tank with a plant of Vesper
if want('b_lab'):
    reset(); mats(); jar = mat('jar', '#9af0c0', emit=0.8); tank = mat('tank', '#5ad0a8', emit=0.5, rough=0.1); leaf = mat('leafL', '#4ac07a', emit=0.4)
    smooth(box('bench', (0.2, 0.9, 0), (1.8, 0.08, 0.8), hull, bevel=0.02, seg=1), 35)
    smooth(box('cab', (0.2, 0.44, 0), (1.7, 0.86, 0.72), hullD, bevel=0.03, seg=1), 35)
    smooth(box('cabS', (0.2, 0.7, 0.37), (1.5, 0.05, 0.02), stripe), 0)
    smooth(box('mBase', (0.6, 0.97, 0.1), (0.25, 0.06, 0.3), dark), 0)
    smooth(cyl('mArm', (0.6, 0.97, -0.02), (0.6, 1.35, 0.05), 0.03, 0.03, dark, seg=6), 40)
    smooth(cyl('mTube', (0.6, 1.4, 0.05), (0.6, 1.12, 0.16), 0.04, 0.03, metal, seg=8), 40)
    smooth(cyl('mEye', (0.6, 1.4, 0.05), (0.6, 1.5, 0.0), 0.025, 0.025, dark, seg=6), 40)
    for k in range(5):
        smooth(cyl('jar%d' % k, (-0.45 + k * 0.14, 0.94, -0.25), (-0.45 + k * 0.14, 1.12, -0.25), 0.05, 0.05, jar, seg=8), 40)
        smooth(cyl('cap%d' % k, (-0.45 + k * 0.14, 1.12, -0.25), (-0.45 + k * 0.14, 1.15, -0.25), 0.055, 0.055, metal, seg=8), 40)
    smooth(box('shelf', (0.2, 1.65, -0.35), (1.6, 0.05, 0.3), metal), 0)
    for k in range(4): smooth(ellipsoid('spec%d' % k, (-0.3 + k * 0.32, 1.76, -0.35), (0.07, 0.1, 0.07), mat('spec%d' % k, ('#ff9ad8', '#9ad8ff', '#ffe08a', '#a8ff9a')[k], emit=0.9), seg=6, rings=4), 0)
    for s in (-1, 1): smooth(cyl('shelfP%d' % s, (0.2 + s * 0.75, 0.94, -0.42), (0.2 + s * 0.75, 1.7, -0.42), 0.02, 0.02, metal, seg=4), 0)
    smooth(cyl('tankB', (-1.0, 0, 0), (-1.0, 0.2, 0), 0.36, 0.36, dark, seg=12), 40)
    smooth(cyl('tank', (-1.0, 0.2, 0), (-1.0, 1.75, 0), 0.32, 0.32, tank, seg=12, caps=False), 40)
    smooth(cyl('tankT', (-1.0, 1.75, 0), (-1.0, 1.85, 0), 0.36, 0.36, metal, seg=12), 40)
    smooth(tube('stem', [(-1.0, 0.2, 0), (-0.95, 0.8, 0.05), (-1.05, 1.4, -0.02)], [0.04, 0.03, 0.02], leaf, sides=5, sub=2), 180)
    for k in range(3): smooth(ellipsoid('lf%d' % k, (-1.0 + (k - 1) * 0.12, 0.7 + k * 0.3, 0.02), (0.12, 0.03, 0.07), leaf, seg=6, rings=3), 0)
    smooth(ellipsoid('bulbL', (-1.05, 1.45, -0.02), (0.08, 0.08, 0.08), mat('bulbL', '#ff8ae8', emit=1.6), seg=6, rings=4), 180)
    finish('b_lab', 600, ao=0.4, prev={'dist': 5.5, 'target': (0, 1.0, 0)})

# Nico's kitchen: a stove with a pot that steams (the game adds the steam), a chimney, a counter with vegetables and a stool
if want('b_cook'):
    reset(); mats(); fire = mat('fireK', '#ff7a2a', emit=1.8); veg = mat('veg', '#7ac04a', rough=0.7); mush = mat('mushK', '#e8a8ff', emit=0.4); wood = mat('woodK', '#8a5a3a', rough=0.6)
    smooth(box('stove', (-0.55, 0.45, 0), (1.0, 0.9, 0.8), metal, bevel=0.04, seg=1), 35)
    smooth(box('door', (-0.55, 0.4, 0.41), (0.6, 0.4, 0.02), dark), 0)
    smooth(box('glow', (-0.55, 0.4, 0.425), (0.4, 0.2, 0.01), fire), 0)
    for k, x in enumerate((-0.78, -0.32)): smooth(torus('burn%d' % k, (x, 0.91, 0), 0.14, 0.02, fire, seg=12, rseg=3), 0)
    smooth(cyl('pot', (-0.78, 0.92, 0), (-0.78, 1.2, 0), 0.2, 0.22, hullD, seg=12), 40)
    smooth(torus('potR', (-0.78, 1.2, 0), 0.22, 0.02, metal, seg=12, rseg=3), 180)
    smooth(cyl('pan', (-0.32, 0.93, 0), (-0.32, 0.98, 0), 0.18, 0.18, dark, seg=12), 40)
    smooth(cyl('panH', (-0.32, 0.96, 0.18), (-0.32, 0.96, 0.45), 0.02, 0.02, dark, seg=4), 0)
    smooth(cyl('chim', (-0.55, 0.9, -0.3), (-0.55, 2.8, -0.3), 0.12, 0.1, metal, seg=8), 40)
    smooth(torus('chimR', (-0.55, 2.4, -0.3), 0.12, 0.03, stripe, seg=10, rseg=3), 180)
    smooth(box('counter', (0.65, 0.45, 0), (1.1, 0.9, 0.7), wood, bevel=0.03, seg=1), 35)
    smooth(box('ctop', (0.65, 0.92, 0), (1.2, 0.05, 0.78), hull, bevel=0.02, seg=1), 35)
    smooth(box('board', (0.5, 0.96, 0.1), (0.4, 0.03, 0.28), wood), 0)
    for k in range(3): smooth(ellipsoid('veg%d' % k, (0.95 + 0.08 * k, 1.0, -0.15 + 0.12 * k), (0.07, 0.06, 0.07), veg, seg=6, rings=3), 0)
    for k in range(3):
        smooth(cyl('mS%d' % k, (0.35 + 0.1 * k, 0.95, -0.2), (0.35 + 0.1 * k, 1.03, -0.2), 0.02, 0.02, white, seg=5), 0)
        smooth(ellipsoid('mC%d' % k, (0.35 + 0.1 * k, 1.04, -0.2), (0.05, 0.03, 0.05), mush, seg=6, rings=3), 0)
    smooth(box('bag', (1.0, 1.08, 0.18), (0.22, 0.28, 0.14), mat('bagK', '#a06a3a', rough=0.9), bevel=0.03, seg=1), 35)
    smooth(cyl('stool', (0.7, 0, 0.75), (0.7, 0.5, 0.75), 0.04, 0.04, metal, seg=6), 40)
    smooth(cyl('stoolS', (0.7, 0.5, 0.75), (0.7, 0.56, 0.75), 0.2, 0.2, stripe, seg=10), 40)
    finish('b_cook', 600, ao=0.5, prev={'dist': 5.5, 'target': (0, 1.1, 0)})
