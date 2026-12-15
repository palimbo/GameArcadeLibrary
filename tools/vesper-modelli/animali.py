# The animals of the open planet of Approdo su Vesper, modelled in Blender: they do not fight, they live there.
#   grazer  the "brucatore": a long-necked four-legged grazer of the plains and the plateau, in small herds;
#           cream hide, a mauve crest and glowing spots along the back, fronds on the head that light up at night
#   jelly   the "lanterna del cielo": a jellyfish that floats a few metres above the jungle and the glaciers,
#           a glowing bell with a warm core and four long tentacles
# Each one has a skeleton (the bones the game moves, see animazioni.py for the clips), built here at rest:
# every bone is only translated, as in the game's code. Facing +z, feet on y = 0 (the jelly: centre at y = 0).
# Usage: python3 animali.py grazer|jelly [preview]
import sys, math, os
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *

which = sys.argv[1]
PREVIEW = 'preview' in sys.argv

def T(x, y, z): return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]
def bone(name, p, a, b): return {"name": name, "M": T(*p), "seg": [tuple(a), tuple(b)]}

BUDGET = {'grazer': 2200, 'jelly': 1400}
def finish(name, bones, prev):
    rig = {"bones": bones, "pairs": [], "blend": 0.06, "ao": 0.3, "aoK": 0.55, "target": BUDGET[name]}
    if PREVIEW:
        apply_budget(BUDGET[name])
        preview(OUT + name + '.png', views=prev.get('views', ((0.7, 0.3), (2.3, 0.25), (1.57, 0.05))), dist=prev['dist'], target=prev['target'], size=(480, 400))
    else:
        export(OUT + name + '.json', rig)

# grazer: legs numbered 0 right front, 1 right back, 2 left front, 3 left back (right = +x)
HIPS = [(0.3, 1.15, 0.55), (0.3, 1.15, -0.55), (-0.3, 1.15, 0.55), (-0.3, 1.15, -0.55)]
if which == 'grazer':
    reset()
    hide = mat('hide', '#e0d0b8', rough=0.7); belly = mat('belly', '#f4ead8', rough=0.75); crest = mat('crest', '#8a5a9a', rough=0.5)
    dark = mat('hoof', '#3a3040'); spot = mat('spot', '#7ef0d8', emit=1.2); eye = mat('eyeG', '#14101a', rough=0.1)
    frond = mat('frond', '#c890e8', emit=0.3); tip = mat('tipG', '#ffd27a', emit=1.6); snout = mat('snout', '#b89a8a', rough=0.6)
    # body: a long barrel with a pale belly, a shoulder hump, a crest of plates and two rows of glowing spots
    smooth(ellipsoid('body', (0, 1.3, -0.02), (0.42, 0.4, 0.86), hide, seg=16, rings=10, bone='body'), 180)
    smooth(ellipsoid('belly', (0, 1.12, 0), (0.34, 0.26, 0.7), belly, seg=12, rings=7, bone='body'), 180)
    smooth(ellipsoid('hump', (0, 1.52, 0.4), (0.3, 0.26, 0.34), hide, seg=12, rings=7, bone='body'), 180)
    for k in range(6):
        z = 0.5 - k * 0.2
        c = ellipsoid('plate%d' % k, (0, 1.72 - 0.03 * k - (0.05 if k == 0 else 0), z), (0.07, 0.15 - 0.015 * k, 0.13), crest, seg=6, rings=4, bone='body'); smooth(c, 180)
        for s in (-1, 1):
            smooth(ellipsoid('spot%d%d' % (k, s), (0.22 * s, 1.6 - 0.035 * k, z - 0.05), (0.06, 0.04, 0.08), spot, seg=6, rings=3, bone='body'), 180)
    for k in range(4):   # mauve stripes across the back, like a tabby
        z = 0.25 - k * 0.3
        st = ellipsoid('stripe%d' % k, (0, 1.3, z - 0.02), (0.44, 0.42, 0.06), crest, seg=14, rings=8, bone='body'); smooth(st, 180)
    # tail: a tapering tube with a glowing tuft
    smooth(tube('tail', [(0, 1.38, -0.78), (0, 1.25, -1.1), (0, 1.02, -1.38), (0, 0.85, -1.48)], [0.11, 0.07, 0.04, 0.025], hide, sides=6, sub=2, bone='tail'), 180)
    smooth(ellipsoid('tuft', (0, 0.82, -1.5), (0.07, 0.11, 0.07), frond, seg=6, rings=4, bone='tail'), 180)
    # neck and head: a long neck rising forward, a soft head with a broad snout, dark eyes, two fronds
    smooth(tube('neck', [(0, 1.42, 0.55), (0, 1.62, 0.82), (0, 1.92, 1.02), (0, 2.16, 1.16)], [0.22, 0.17, 0.14, 0.13], hide, sides=8, sub=2, bone='neck'), 180)
    for k in range(3): smooth(ellipsoid('ncrest%d' % k, (0, 1.78 + k * 0.17, 0.82 + k * 0.13), (0.035, 0.08, 0.07), crest, seg=6, rings=3, bone='neck'), 180)
    smooth(ellipsoid('head', (0, 2.24, 1.3), (0.17, 0.16, 0.27), hide, seg=12, rings=8, bone='neck'), 180)
    smooth(ellipsoid('snout', (0, 2.15, 1.53), (0.12, 0.1, 0.11), snout, seg=10, rings=6, bone='neck'), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.135 * s, 2.29, 1.4), (0.035, 0.045, 0.045), eye, seg=8, rings=5, bone='neck'), 180)
        smooth(ellipsoid('nos%d' % s, (0.05 * s, 2.18, 1.635), (0.02, 0.015, 0.01), dark, seg=6, rings=3, bone='neck'), 180)
        smooth(ellipsoid('ear%d' % s, (0.16 * s, 2.36, 1.2), (0.09, 0.03, 0.05), belly, seg=6, rings=3, bone='neck'), 180); xform(OBJS[-1], rot=(0, 0, 0.5 * s), pivot=(0.16 * s, 2.36, 1.2))
        smooth(tube('frond%d' % s, [(0.07 * s, 2.36, 1.26), (0.16 * s, 2.58, 1.18), (0.28 * s, 2.72, 1.02), (0.36 * s, 2.76, 0.88)], [0.03, 0.025, 0.018, 0.008], frond, sides=5, sub=2, bone='neck'), 180)
        smooth(ellipsoid('tip%d' % s, (0.37 * s, 2.76, 0.86), (0.045, 0.045, 0.045), tip, seg=6, rings=4, bone='neck'), 180)
    # legs: a thick thigh and a slim shin ending in a dark two-toed hoof
    for i, (x, y, z) in enumerate(HIPS):
        kz = z + 0.05 if z > 0 else z - 0.05
        smooth(tube('thigh%d' % i, [(x, y + 0.08, z), (x * 1.05, y - 0.25, z + 0.02), (x, 0.64, kz)], [0.16, 0.12, 0.085], hide, sides=7, sub=2, bone='thigh%d' % i), 180)
        smooth(ellipsoid('knee%d' % i, (x, 0.6, kz), (0.085, 0.085, 0.085), hide, seg=8, rings=5, bone='shin%d' % i), 180)
        smooth(tube('shin%d' % i, [(x, 0.6, kz), (x, 0.32, kz - 0.02), (x, 0.1, kz)], [0.07, 0.055, 0.05], belly, sides=6, sub=2, bone='shin%d' % i), 180)
        for t in (-1, 1): smooth(ellipsoid('hoof%d%d' % (i, t), (x + 0.035 * t, 0.06, kz + 0.03), (0.045, 0.06, 0.07), dark, seg=6, rings=4, bone='shin%d' % i), 180)
    bones = [bone('body', (0, 1.25, 0), (0, 1.3, 0.8), (0, 1.3, -0.8)), bone('neck', (0, 1.5, 0.75), (0, 1.5, 0.6), (0, 2.3, 1.5)), bone('tail', (0, 1.35, -0.8), (0, 1.35, -0.8), (0, 0.85, -1.5))]
    for i, (x, y, z) in enumerate(HIPS): bones.append(bone('thigh%d' % i, (x, y, z), (x, y, z), (x, 0.6, z)))
    for i, (x, y, z) in enumerate(HIPS): bones.append(bone('shin%d' % i, (x, 0.6, z), (x, 0.6, z), (x, 0, z)))
    finish('grazer', bones, {'dist': 7, 'target': (0, 1.3, 0)})

# jelly: tentacles 0-3 hang from the rim of the bell, at 45°, 135°, 225°, 315°
TENT = [(math.cos(a) * 0.3, -0.05, math.sin(a) * 0.3) for a in (0.785, 2.356, 3.927, 5.498)]
if which == 'jelly':
    reset()
    bell = mat('bellJ', '#ff8ad0', emit=0.55, rough=0.15); rim = mat('rimJ', '#7ef0ff', emit=1.2); core = mat('coreJ', '#fff0a8', emit=2.0)
    tent = mat('tentJ', '#e07ad8', emit=0.45, rough=0.3); bead = mat('beadJ', '#a8f8ff', emit=1.5); spotC = mat('spotJ', '#ffd0f0', emit=0.9)
    smooth(lathe('bell', [(0.0, 0.6), (0.22, 0.57), (0.42, 0.45), (0.56, 0.25), (0.63, 0.04), (0.6, -0.06), (0.5, -0.03), (0.3, 0.06), (0.0, 0.1)], bell, seg=16, bone='bell'), 180)
    smooth(ellipsoid('core', (0, 0.24, 0), (0.24, 0.2, 0.24), core, seg=10, rings=6, bone='bell'), 180)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        smooth(ellipsoid('frill%d' % k, (math.cos(a) * 0.6, -0.06, math.sin(a) * 0.6), (0.07, 0.05, 0.07), rim, seg=6, rings=3, bone='bell'), 180)
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2
        smooth(ellipsoid('spotJ%d' % k, (math.cos(a) * 0.4, 0.46, math.sin(a) * 0.4), (0.06, 0.03, 0.06), spotC, seg=6, rings=3, bone='bell'), 180)
    # three short frilled mouth arms in the middle, carried by the bell
    for k in range(3):
        a = k / 3 * 2 * math.pi
        smooth(tube('arm%d' % k, [(math.cos(a) * 0.06, 0.05, math.sin(a) * 0.06), (math.cos(a) * 0.12, -0.3, math.sin(a) * 0.12), (math.cos(a + 0.5) * 0.1, -0.6, math.sin(a + 0.5) * 0.1)], [0.06, 0.05, 0.02], bell, sides=5, sub=2, bone='bell'), 180)
    # long tentacles, gently wavy, with glowing beads
    for i, (x, y, z) in enumerate(TENT):
        pts = [(x, y, z)]
        for k in range(1, 6):
            w = 0.06 * math.sin(k * 1.4 + i)
            pts.append((x * (1 - 0.08 * k) + w, y - k * 0.38, z * (1 - 0.08 * k) - w))
        smooth(tube('tent%d' % i, pts, [0.05, 0.042, 0.034, 0.026, 0.018, 0.008], tent, sides=5, sub=2, bone='t%d' % i), 180)
        for k in (2, 4):
            p = pts[k]; smooth(ellipsoid('bead%d%d' % (i, k), p, (0.04, 0.04, 0.04), bead, seg=6, rings=3, bone='t%d' % i), 180)
    bones = [bone('bell', (0, 0, 0), (0, 0.6, 0), (0, -0.6, 0))]
    for i, p in enumerate(TENT): bones.append(bone('t%d' % i, p, p, (p[0], -1.9, p[2])))
    finish('jelly', bones, {'dist': 5.5, 'target': (0, -0.5, 0), 'views': ((0.7, 0.35), (2.3, 0.1), (1.0, 0.9))})
