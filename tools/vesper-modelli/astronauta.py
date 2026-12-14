import sys, json, math
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *

D = OUT
pose = json.load(open(os.path.join(QUI, 'ossa.json')))['astro']
reset()
suit = mat('suit', '#e9edf2', rough=0.55); suitD = mat('suitD', '#c3cad4'); orange = mat('orange', '#ff8a3a', rough=0.45)
dark = mat('dark', '#3a4250'); boot = mat('boot', '#4a5262'); sole = mat('sole', '#262c36'); glove = mat('glove', '#5a6270')
teal = mat('teal', '#5af0e0', emit=1.4); red = mat('red', '#ff5a4a', emit=1.8); pack = mat('pack', '#b8c2ce'); metal = mat('metal', '#8a96a6', rough=0.3)

LEGS = ['pelvis', 'thighL', 'shinL', 'thighR', 'shinR']
ALL = ['pelvis', 'thighL', 'shinL', 'thighR', 'shinR', 'torso', 'head', 'upperL', 'foreL', 'upperR', 'foreR']

# ---- the suit: one continuous body ----
P = [(0, 0.93, 0), (-0.13, 0.86, 0), (-0.14, 0.52, 0.01), (-0.14, 0.17, 0.0),
     (0.13, 0.86, 0), (0.14, 0.52, 0.01), (0.14, 0.17, 0.0),
     (0, 1.12, 0), (0, 1.36, 0.01), (0, 1.54, 0), (0, 1.70, 0.0),
     (-0.27, 1.57, 0), (-0.41, 1.26, 0), (-0.45, 0.97, 0),
     (0.27, 1.57, 0), (0.41, 1.26, 0), (0.45, 0.97, 0)]
E = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (0, 7), (7, 8), (8, 9), (9, 10), (9, 11), (11, 12), (12, 13), (9, 14), (14, 15), (15, 16)]
R = [(0.19, 0.15), (0.125, 0.125), (0.105, 0.11), (0.092, 0.092), (0.125, 0.125), (0.105, 0.11), (0.092, 0.092),
     (0.19, 0.15), (0.235, 0.165), (0.24, 0.16), (0.11, 0.11),
     (0.115, 0.115), (0.088, 0.088), (0.07, 0.07), (0.115, 0.115), (0.088, 0.088), (0.07, 0.07)]
body = smooth(skin('suit', P, E, R, suit, subsurf=1, bones=ALL), 180)

# boots, soles, knee pads
for s, side in ((-1, 'L'), (1, 'R')):
    x = 0.14 * s
    smooth(box('boot' + side, (x, 0.085, 0.045), (0.2, 0.16, 0.32), boot, bevel=0.045, seg=2, taper=(0.92, 0.85), bone='shin' + side), 35)
    smooth(box('sole' + side, (x, 0.02, 0.045), (0.215, 0.04, 0.335), sole, bevel=0.015, seg=1, bone='shin' + side), 35)
    smooth(box('toe' + side, (x, 0.09, 0.19), (0.16, 0.05, 0.04), orange, bevel=0.012, seg=1, bone='shin' + side), 35)
    smooth(ellipsoid('knee' + side, (x, 0.53, 0.085), (0.085, 0.09, 0.045), orange, seg=10, rings=6, bone='shin' + side), 180)
    smooth(torus('cuffLeg' + side, (x, 0.19, 0.0), 0.1, 0.022, orange, seg=10, rseg=3, bone='shin' + side), 180)
    # gloves and cuffs
    gx = 0.455 * s
    smooth(ellipsoid('glove' + side, (gx, 0.885, 0.01), (0.072, 0.095, 0.078), glove, seg=10, rings=7, bone='fore' + side), 180)
    smooth(ellipsoid('thumb' + side, (gx - 0.03 * s, 0.9, 0.06), (0.025, 0.045, 0.025), glove, seg=6, rings=4, bone='fore' + side), 180)
    smooth(torus('cuff' + side, (0.452 * s, 0.965, 0.0), 0.078, 0.022, orange, seg=10, rseg=3, bone='fore' + side), 180)
    # shoulder pads
    sp = ellipsoid('pad' + side, (0.345 * s, 1.62, 0), (0.13, 0.08, 0.14), orange, seg=12, rings=6, bone='upper' + side)
    for v in sp.data.vertices:
        if v.co.y < 1.585: v.co.y = 1.585 + (v.co.y - 1.585) * 0.25
    smooth(sp, 50)
    smooth(torus('elbow' + side, (0.41 * s, 1.27, 0.0), 0.085, 0.018, suitD, seg=10, rseg=3, bones=['upper' + side, 'fore' + side]), 180)

# belt, chest, collar
smooth(torus('belt', (0, 1.0, 0.0), 0.2, 0.032, suitD, seg=14, rseg=4, bone='pelvis'), 180)
smooth(box('buckle', (0, 1.0, 0.175), (0.13, 0.08, 0.04), orange, bevel=0.012, seg=1, bone='pelvis'), 35)
smooth(box('chest', (0, 1.42, 0.165), (0.3, 0.2, 0.06), orange, bevel=0.025, seg=2, bone='torso'), 35)
smooth(box('chestPanel', (0, 1.43, 0.195), (0.22, 0.12, 0.02), dark, bevel=0.008, seg=1, bone='torso'), 35)
smooth(box('chestLight', (-0.04, 1.43, 0.207), (0.1, 0.028, 0.012), teal, bone='torso'), 0)
for i in range(3):
    smooth(ellipsoid('btn%d' % i, (0.045 + i * 0.03, 1.43, 0.207), (0.011, 0.011, 0.008), [red, orange, teal][i], seg=6, rings=3, bone='torso'), 180)
smooth(torus('collar', (0, 1.665, 0.0), 0.185, 0.045, suitD, seg=14, rseg=4, bone='torso'), 180)
smooth(torus('collar2', (0, 1.70, 0.0), 0.2, 0.022, orange, seg=14, rseg=3, bone='torso'), 180)

# helmet (the dark visor and the lamp lens are separate pieces)
hy = 1.95
hel = ellipsoid('helmet', (0, hy, 0.0), (0.3, 0.285, 0.3), suit, seg=20, rings=12, bone='head')
smooth(hel, 180)
import bmesh as B
def visor_cap(off=(0, 0, 0), with_rim=False):
    R0, A, Bb, N, K = 0.31, 0.235, 0.19, 32, 6
    onS = lambda x, y, r: (x, hy + y, math.sqrt(max(0.0, r * r - x * x - y * y)))
    bm = B.new(); rows = []
    for k in range(1, K + 1):
        f = k / K; row = []
        for i in range(N):
            t = i / N * 2 * math.pi
            row.append(bm.verts.new(onS(A * f * math.cos(t), Bb * f * math.sin(t) - 0.01, R0)))
        rows.append(row)
    c = bm.verts.new(onS(0, -0.01, R0))
    for i in range(N): bm.faces.new((c, rows[0][i], rows[0][(i + 1) % N]))
    for k in range(K - 1):
        for i in range(N): bm.faces.new((rows[k][i], rows[k + 1][i], rows[k + 1][(i + 1) % N], rows[k][(i + 1) % N]))
    vz = from_bm('visor', bm, mat('glass', '#1c3448', rough=0.1))
    if with_rim:
        pts = [onS(A * 1.02 * math.cos(i / N * 2 * math.pi), Bb * 1.02 * math.sin(i / N * 2 * math.pi) - 0.01, R0 + 0.004) for i in range(N)]
        rim = skin('visorRim', pts, [(i, (i + 1) % N) for i in range(N)], [(0.026, 0.026)] * N, orange, subsurf=1, bone='head')
        smooth(rim, 180); xform(rim, rot=(0.16, 0, 0), pivot=(0, hy, 0))
    xform(vz, rot=(0.16, 0, 0), pivot=(0, hy, 0)); xform(vz, loc=off); smooth(vz, 180); vz["bone"] = "visor"
    return vz
_v = visor_cap(with_rim=True); OBJS.remove(_v); bpy.data.objects.remove(_v)
for s in (-1, 1):
    smooth(cyl('ear%d' % s, (0.27 * s, hy, 0), (0.315 * s, hy, 0), 0.085, 0.07, suitD, seg=14, bone='head'), 40)
    smooth(cyl('earC%d' % s, (0.31 * s, hy, 0), (0.322 * s, hy, 0), 0.05, 0.04, orange, seg=12, bone='head'), 40)
smooth(box('lampBox', (0.235, 2.01, 0.15), (0.08, 0.08, 0.12), dark, bevel=0.015, seg=1, bone='head'), 35)
smooth(box('helmTop', (0, hy + 0.27, -0.02), (0.08, 0.04, 0.3), suitD, bevel=0.015, seg=1, bone='head'), 35)

# backpack
smooth(box('pack', (0, 1.4, -0.275), (0.44, 0.54, 0.2), pack, bevel=0.05, seg=3, taper=(0.96, 1), bone='pack'), 35)
smooth(box('packTop', (0, 1.68, -0.275), (0.46, 0.06, 0.22), orange, bevel=0.02, seg=2, bone='pack'), 35)
for s in (-1, 1):
    smooth(cyl('tank%d' % s, (0.13 * s, 1.17, -0.425), (0.13 * s, 1.6, -0.425), 0.075, 0.075, suit, seg=14, caps=False, bone='pack'), 180)
    smooth(ellipsoid('tankT%d' % s, (0.13 * s, 1.6, -0.425), (0.075, 0.05, 0.075), suit, seg=12, rings=4, bone='pack'), 180)
    smooth(ellipsoid('tankB%d' % s, (0.13 * s, 1.17, -0.425), (0.075, 0.05, 0.075), suit, seg=12, rings=4, bone='pack'), 180)
    smooth(box('strip%d' % s, (0.13 * s, 1.39, -0.497), (0.035, 0.26, 0.012), teal, bone='pack'), 0)
    smooth(torus('band%d' % s, (0.13 * s, 1.25, -0.425), 0.077, 0.012, orange, seg=10, rseg=3, bone='pack'), 180)
smooth(box('packLight', (0, 1.47, -0.38), (0.11, 0.11, 0.02), orange, emit=0, bone='pack') if False else box('packLight', (0, 1.47, -0.378), (0.1, 0.1, 0.02), mat('orangeL', '#ff8a3a', emit=0.9), bone='pack'), 0)
smooth(cyl('antenna', (0.17, 1.7, -0.3), (0.17, 2.04, -0.3), 0.012, 0.009, dark, seg=6, bone='pack'), 40)
smooth(ellipsoid('bulb', (0.17, 2.05, -0.3), (0.03, 0.03, 0.03), red, seg=8, rings=5, bone='pack'), 180)
smooth(cyl('nozzle', (0, 1.13, -0.28), (0, 1.07, -0.28), 0.06, 0.08, metal, seg=12, bone='pack'), 40)

def M_of(i): return pose[i]['M']
seg = {
    'pelvis': [(0, 0.98, 0), (0, 0.86, 0)], 'thighL': [(-0.14, 0.94, 0), (-0.14, 0.52, 0)], 'shinL': [(-0.14, 0.52, 0), (-0.14, 0.1, 0.02)],
    'thighR': [(0.14, 0.94, 0), (0.14, 0.52, 0)], 'shinR': [(0.14, 0.52, 0), (0.14, 0.1, 0.02)], 'torso': [(0, 1.1, 0), (0, 1.6, 0)],
    'pack': [(0, 1.14, -0.29), (0, 1.6, -0.29)], 'head': [(0, 1.74, 0.02), (0, 2.1, 0.02)],
    'upperL': [(-0.33, 1.6, 0), (-0.41, 1.26, 0)], 'foreL': [(-0.41, 1.26, 0), (-0.455, 0.88, 0)],
    'upperR': [(0.33, 1.6, 0), (0.41, 1.26, 0)], 'foreR': [(0.41, 1.26, 0), (0.455, 0.88, 0)],
}
idx = {'pelvis': 0, 'thighL': 1, 'shinL': 2, 'thighR': 3, 'shinR': 4, 'torso': 5, 'pack': 6, 'head': 7, 'upperL': 10, 'foreL': 12, 'upperR': 14, 'foreR': 16}
order = ['pelvis', 'thighL', 'shinL', 'thighR', 'shinR', 'torso', 'pack', 'head', 'upperL', 'foreL', 'upperR', 'foreR']
rig = {"bones": [{"name": n, "M": M_of(idx[n]), "seg": seg[n]} for n in order],
       "pairs": [['pelvis', 'thighL'], ['thighL', 'shinL'], ['pelvis', 'thighR'], ['thighR', 'shinR'], ['pelvis', 'torso'], ['torso', 'head'],
                 ['torso', 'upperL'], ['upperL', 'foreL'], ['torso', 'upperR'], ['upperR', 'foreR']],
       "blend": 0.07, "ao": 0.35, "target": 2800}
def visor_unused(off=(0, 0, 0)):
    vz = ellipsoid('visor', (0, hy, 0), (0.296, 0.296, 0.296), mat('glass', '#1c3448', rough=0.1), seg=24, rings=14)
    me = vz.data
    import bmesh as B
    bm = B.new(); bm.from_mesh(me)
    B.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < VZ - 0.004], context='VERTS')
    bm.to_mesh(me); bm.free()
    xform(vz, scale=(1.0, 0.82, 1), pivot=(0, hy, 0)); xform(vz, rot=(0.16, 0, 0), pivot=(0, hy, 0))
    xform(vz, loc=off); smooth(vz, 180); vz["bone"] = "visor"; return vz

if 'preview' in sys.argv:
    apply_budget(2800); visor_cap()
    preview(D + 'astro.png', views=((0.5, 0.15), (2.7, 0.2), (1.57, 0.05)), dist=4.2, target=(0, 1.15, 0), size=(480, 560))
    sys.exit()
if 'noexport' not in sys.argv: export(D + 'astro.json', rig)

HEAD = (0, -1.68, -0.02)   # head bone origin, to model the separate pieces in its local space
ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
reset(); visor_cap(HEAD)
export(D + 'visor.json', {"bones": [{"name": "visor", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": 0.01, "aoK": 0})
reset()
lamp = box('lamp', (0.235, 0.33, 0.215), (0.06, 0.06, 0.012), mat('lampL', '#fff4d8', emit=2.2), bone='lamp'); smooth(lamp, 0)
export(D + 'lamp.json', {"bones": [{"name": "lamp", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": 0.01, "aoK": 0})
# the blaster, in its own space: barrel along +z, grip down
reset()
gB = mat('gunB', '#3a4454', rough=0.4); gM = mat('gunM', '#5a6676', rough=0.3); gT = mat('gunT', '#5af0e0', emit=1.4); gO = mat('gunO', '#ff8a3a'); gD = mat('gunD', '#262c36')
smooth(box('body', (0, 0, 0.1), (0.12, 0.14, 0.42), gB, bevel=0.02, seg=2, bone='gun'), 35)
smooth(box('top', (0, 0.085, 0.06), (0.07, 0.04, 0.26), gO, bevel=0.01, seg=1, bone='gun'), 35)
smooth(cyl('barrel', (0, 0.035, 0.3), (0, 0.035, 0.66), 0.042, 0.036, gM, seg=10, bone='gun'), 40)
smooth(cyl('muzzle', (0, 0.035, 0.6), (0, 0.035, 0.68), 0.052, 0.052, gD, seg=10, bone='gun'), 40)
for k in range(3): smooth(torus('fin%d' % k, (0, 0.035, 0.38 + k * 0.06), 0.05, 0.011, gD, seg=10, rseg=3, axis='Z', bone='gun'), 180)
smooth(cyl('cell', (0, -0.02, -0.02), (0, -0.02, 0.2), 0.062, 0.062, gT, seg=10, bone='gun'), 40)
smooth(box('grip', (0, -0.13, -0.02), (0.06, 0.17, 0.08), gD, bevel=0.015, seg=1, bone='gun'), 35)
xform(OBJS[-1], rot=(0.25, 0, 0), pivot=(0, -0.06, -0.02))
smooth(box('stock', (0, -0.01, -0.17), (0.09, 0.1, 0.1), gB, bevel=0.015, seg=1, bone='gun'), 35)
if 'gunpreview' in sys.argv: preview(D + 'gun.png', views=((0.9, 0.3), (2.6, 0.2)), dist=1.6, target=(0, 0, 0.2), size=(400, 300))
export(D + 'gun.json', {"bones": [{"name": "gun", "M": ID, "seg": [(0, 0, 0), (0, 0, 1)]}], "ao": 0.12})
