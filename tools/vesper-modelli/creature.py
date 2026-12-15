import sys, json, math
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
OUT = os.path.join(QUI, '..', '..', '.prove', 'vesper-modelli') + os.sep   # intermediate files, not in the repository
os.makedirs(OUT, exist_ok=True)
from vlib import *
from mathutils import Matrix, Vector

D = OUT
POSE = json.load(open(os.path.join(QUI, 'ossa.json')))
ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
which = sys.argv[1]
PREVIEW = 'preview' in sys.argv

def Mx(M): return Matrix([M[0:4], M[4:8], M[8:12], M[12:16]]).transposed()
def bake(o):
    """Applies the modifiers (skin radii, subdivision...) so that a later transform scales them too."""
    if not o.modifiers: return o
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    return o
def place(o, M):
    """Moves an object designed in a bone's own space to where that bone is at rest."""
    bake(o); o.data.transform(Mx(M))
    if Mx(M).determinant() < 0: o.data.flip_normals()
    return o
def seg_of(M, a=(0, 0, 0), b=(0, 0.3, 0)):
    m = Mx(M); return [tuple(m @ Vector(a)), tuple(m @ Vector(b))]

def reset2():
    global chit, chitD, chitL, eye, horn, cry
    reset()
    chit = mat('chit', '#5a2a7a', rough=0.35); chitD = mat('chitD', '#2e163e', rough=0.4); chitL = mat('chitL', '#7a3aa0', rough=0.35)
    eye = mat('eye', '#ffb040', emit=2.2); horn = mat('horn', '#d8c8a0'); cry = mat('cry', '#ff6ad5', emit=0.8)
reset2()

def bug_leg(name, M, bone, col=None, colK=None, r=(0.055, 0.045, 0.012), knee=(0.36, 0.13, 0), foot=(0.74, -0.38, 0), seg=1, spike=True):
    """A jointed leg in its own space (hip at the origin, reaching out along +x), then placed:
    a curved thigh, a knee joint with a small spike, a thinner shin and a hooked claw."""
    col = col or chitD; colK = colK or chitL
    kx, ky, _ = knee; fx, fy, _ = foot; k = fx / 0.74   # small details grow with the leg
    mid = (kx + (fx - kx) * 0.55 + 0.02, ky + (fy - ky) * 0.5, 0)
    n0 = len(OBJS)
    smooth(tube(name, [(0, 0, 0), (kx * 0.5, ky * 0.85, 0), knee, mid, (fx - 0.02 * k, fy + 0.06 * k, 0), foot],
                [r[0], r[0] * 0.9, r[1], r[1] * 0.75, r[2] * 1.4, r[2]], col, sides=6 if r[0] > 0.1 else 5, sub=3 if r[0] > 0.1 else 2, bone=bone), 180)
    smooth(ellipsoid(name + 'k', knee, (r[1] * 1.3, r[1] * 1.3, r[1] * 1.3), colK, seg=8, rings=5, bone=bone), 180)
    smooth(ellipsoid(name + 'h', (0.02 * k, 0, 0), (r[0] * 1.25, r[0] * 1.25, r[0] * 1.25), colK, seg=8, rings=5, bone=bone), 180)
    if spike:
        smooth(cyl(name + 's', (kx, ky + r[1] * 0.8, 0), (kx - 0.03 * k, ky + r[1] * 0.8 + 0.1 * k, 0), r[1] * 0.45, 0.0, horn, seg=5, bone=bone), 0)
    smooth(tube(name + 'c', [(fx - 0.06 * k, fy + 0.1 * k, 0), (fx - 0.06 * k, fy, 0.03 * k), (fx - 0.08 * k, fy - 0.03 * k, 0.06 * k)], [r[2] * 1.2, r[2], r[2] * 0.3], horn, sides=4, sub=2, bone=bone), 180)
    for o in OBJS[n0:]: place(o, M)
    return OBJS[n0]

BUDGET = {'swarm': 1200, 'armor': 2400, 'spit': 1800, 'nest': 1800, 'fly': 2400, 'boss': 7000}
def finish(name, bones, pairs=(), blend=0.06, ao=0.4, prev=None):
    rig = {"bones": bones, "pairs": list(pairs), "blend": blend, "ao": ao, "target": BUDGET[name]}
    if PREVIEW:
        apply_budget(BUDGET[name])
        p = prev or {}
        preview(D + name + '.png', views=p.get('views', ((0.6, 0.35), (2.4, 0.3), (1.57, 0.1))), dist=p.get('dist', 3), target=p.get('target', (0, 0.5, 0)), size=p.get('size', (480, 400)))
    else:
        export(D + name + '.json', rig)

# =====================================================================
if which == 'swarm':
    reset2(); P = POSE['swarm']
    Mb, Mh = P[0]['M'], P[1]['M']
    # body, in its own space (origin at the body joint)
    th = ellipsoid('thorax', (0, 0.02, 0.12), (0.27, 0.22, 0.3), chit, seg=14, rings=9, bone='body'); smooth(displace(th, 0.03, 0.25, 2), 180)
    ab = ellipsoid('abd', (0, 0.08, -0.42), (0.36, 0.3, 0.46), chit, seg=16, rings=10, bone='body'); smooth(displace(ab, 0.04, 0.3, 3), 180)
    for k in range(3):
        b = torus('band%d' % k, (0, 0.08, -0.25 - k * 0.17), 0.33 - k * 0.04, 0.035, chitD, seg=12, rseg=3, axis='Z', bone='body')
        xform(b, scale=(1, 0.86, 1), pivot=(0, 0.08, 0)); smooth(b, 180); b["keep"] = True
    for k in range(3):
        c = cyl('spk%d' % k, (0, 0.28 + 0.02 * k, -0.1 - k * 0.2), (0, 0.58 - 0.07 * k, -0.28 - k * 0.22), 0.07 - k * 0.012, 0.0, cry, seg=5, bone='body'); smooth(c, 0)
    for s in (-1, 1):
        smooth(ellipsoid('vent%d' % s, (0.3 * s, 0.07, -0.42), (0.06, 0.12, 0.2), mat('veg', '#ff7a30', emit=0.9), seg=6, rings=4, bone='body'), 180)["keep"] = True
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # head, in its own space
    hd = ellipsoid('head', (0, 0, 0.02), (0.24, 0.2, 0.25), chitD, seg=14, rings=9, bone='head'); smooth(hd, 180)
    smooth(ellipsoid('brow', (0, 0.1, 0.08), (0.22, 0.07, 0.18), chit, seg=12, rings=6, bone='head'), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.12 * s, 0.06, 0.2), (0.07, 0.07, 0.06), eye, seg=10, rings=6, bone='head'), 180)
        smooth(ellipsoid('eyeS%d' % s, (0.07 * s, 0.13, 0.22), (0.035, 0.035, 0.03), eye, seg=8, rings=4, bone='head'), 180)
        mand = skin('mand%d' % s, [(0.09 * s, -0.08, 0.2), (0.12 * s, -0.12, 0.34), (0.04 * s, -0.15, 0.44)], [(0, 1), (1, 2)], [(0.035, 0.035), (0.025, 0.025), (0.004, 0.004)], horn, subsurf=1, bone='head'); smooth(mand, 180)
        ant = skin('ant%d' % s, [(0.08 * s, 0.15, 0.12), (0.18 * s, 0.34, 0.2), (0.3 * s, 0.42, 0.12)], [(0, 1), (1, 2)], [(0.015, 0.015), (0.01, 0.01), (0.004, 0.004)], chitD, subsurf=1, bone='head'); smooth(ant, 180)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        bug_leg('leg%d' % i, P[2 + i]['M'], 'leg%d' % i); legs.append('leg%d' % i)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.2), (0, 0, -0.6))}, {"name": "head", "M": Mh, "seg": seg_of(Mh, (0, 0, 0), (0, 0, 0.3))}]
    bones += [{"name": n, "M": P[2 + i]['M'], "seg": seg_of(P[2 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    finish('swarm', bones, ao=0.3, prev={'dist': 4.2, 'target': (0, 0.35, -0.1)})

# =====================================================================
if which == 'armor':
    reset2(); P = POSE['armor']
    Mb, Mw, Mh = P[0]['M'], P[1]['M'], P[2]['M']
    import bmesh as B
    def keep(o): o["keep"] = True; return o
    def onE(c, r, u, v, off=0.0, rx=0.0, piv=None):
        """A point on an ellipsoid's surface (u = angle from +z around y, v = elevation), optionally turned about x like its mesh."""
        p = Vector((c[0] + r[0] * math.cos(v) * math.sin(u) * (1 + off), c[1] + r[1] * math.sin(v) * (1 + off), c[2] + r[2] * math.cos(v) * math.cos(u) * (1 + off)))
        if rx:
            q = Vector(piv); p = Matrix.Rotation(rx, 3, 'X') @ (p - q) + q
        return tuple(p)
    def cut(o, y):
        bm = B.new(); bm.from_mesh(o.data); B.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < y], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
    plate = mat('plate', '#5f7688', rough=0.3); plateD = mat('plateD', '#3e5163', rough=0.35); plateL = mat('plateL', '#8aa2b2', rough=0.25)
    under = mat('under', '#262e3c'); flesh = mat('flesh', '#7a3448', rough=0.5); vein = mat('vein', '#ffb040', emit=1.1)
    # body space; the weak spot sits at (0, 0.62, -0.95) on the fleshy hump at the back
    smooth(displace(cut(ellipsoid('dome', (0, 0.0, 0.05), (0.9, 0.68, 1.1), plateD, seg=12, rings=7, bone='body'), -0.12), 0.05, 0.35, 11), 180)
    # overlapping back plates like a woodlouse: each one tilted, its back edge lifted over the next one
    for k in range(5):
        z = 0.62 - k * 0.36; w = 0.98 - 0.05 * abs(k - 1.6)
        pl = ellipsoid('tg%d' % k, (0, 0.06 + 0.015 * k, z), (w, 0.7 - 0.03 * k, 0.27), plate if k % 2 == 0 else plateD, seg=10, rings=5, bone='body')
        cut(pl, -0.06); xform(pl, rot=(-0.2, 0, 0), pivot=(0, 0, z + 0.2)); displace(pl, 0.035, 0.28, 20 + k); smooth(pl, 180)
        # a thorn on each side of every plate
        for sd in (-1, 1):
            smooth(tube('thn%d%d' % (k, sd), [(0.88 * sd, 0.08, z - 0.05), (1.12 * sd, 0.18, z - 0.34)], [0.07, 0.006], mat('horn', '#d8c8a0'), sides=4, sub=1, bone='body'), 180)
    # the fleshy hump that holds the weak spot, ringed by a swollen lip, with glowing veins down the plates
    smooth(displace(ellipsoid('hump', (0, 0.32, -0.92), (0.5, 0.32, 0.46), flesh, seg=10, rings=6, bone='body'), 0.05, 0.2, 7), 180)
    keep(smooth(displace(torus('lip', (0, 0.5, -0.94), 0.32, 0.08, flesh, seg=10, rseg=4, bone='body'), 0.04, 0.12, 8), 180))
    HC, HR = (0, 0.32, -0.92), (0.5, 0.32, 0.46)
    for k in range(5):
        u0 = math.pi * (0.25 + k / 4 * 1.5)
        smooth(tube('vn%d' % k, [onE(HC, HR, u0, 0.95, 0.02), onE(HC, HR, u0 + 0.12, 0.6, 0.03), onE(HC, HR, u0 + 0.05, 0.25, 0.03), onE(HC, HR, u0 - 0.1, -0.05, 0.02)], [0.03, 0.026, 0.02, 0.006], vein, sides=4, sub=1, bone='body'), 180)
    smooth(displace(ellipsoid('belly', (0, -0.14, 0.05), (0.8, 0.22, 1.02), under, seg=10, rings=5, bone='body'), 0.03, 0.3, 4), 180)
    # the front: a curved horned shield (no flat box), with glowing cracks across it
    SC, SR, SX = (0, 0.14, 0.84), (0.96, 0.6, 0.34), 0.3
    sh = ellipsoid('shield', SC, SR, plate, seg=12, rings=7, bone='body')
    cut(sh, -0.1); xform(sh, rot=(SX, 0, 0), pivot=SC); displace(sh, 0.05, 0.25, 3); smooth(sh, 180)
    S = lambda u, v, off=0.03: onE(SC, SR, u, v, off, SX, SC)
    smooth(tube('rim', [S(-1.35 + 2.7 * t / 6, -0.05, 0.05) for t in range(7)], 0.055, plateL, sides=4, sub=1, bone='body'), 180)
    for sd in (-1, 1):
        smooth(tube('crk%d' % sd, [S(0.04 * sd, 0.72), S(0.3 * sd, 0.5), S(0.5 * sd, 0.42), S(0.75 * sd, 0.2), S(0.95 * sd, 0.12)], [0.04, 0.036, 0.03, 0.02, 0.006], vein, sides=4, sub=1, bone='body'), 180)
        smooth(tube('crb%d' % sd, [S(0.3 * sd, 0.5), S(0.36 * sd, 0.28), S(0.3 * sd, 0.1)], [0.028, 0.02, 0.005], vein, sides=4, sub=1, bone='body'), 180)
        smooth(tube('horn%d' % sd, [(0.48 * sd, 0.5, 1.0), (0.72 * sd, 0.86, 1.12), (0.98 * sd, 1.08, 0.96), (1.12 * sd, 1.12, 0.7)], [0.13, 0.09, 0.05, 0.008], mat('horn', '#d8c8a0'), sides=5, sub=2, bone='body'), 180)
    smooth(tube('hornC', [(0, 0.66, 1.04), (0, 0.98, 1.24), (0, 1.12, 1.1)], [0.1, 0.055, 0.008], mat('horn', '#d8c8a0'), sides=4, sub=2, bone='body'), 180)
    for o in OBJS: place(o, Mb)
    n0 = len(OBJS)
    # head (same space as the swarmling head, drawn bigger): brow ridge, four eyes, curved mandibles and palps
    smooth(displace(ellipsoid('head', (0, 0, 0.0), (0.26, 0.2, 0.24), chitD, seg=10, rings=6, bone='head'), 0.02, 0.15, 9), 180)
    keep(smooth(ellipsoid('hbrow', (0, 0.1, 0.07), (0.24, 0.07, 0.16), chit, seg=7, rings=4, bone='head'), 180))
    for sd in (-1, 1):
        keep(smooth(ellipsoid('eye%d' % sd, (0.13 * sd, 0.05, 0.18), (0.065, 0.06, 0.05), eye, seg=6, rings=4, bone='head'), 180))
        keep(smooth(ellipsoid('eyeS%d' % sd, (0.07 * sd, 0.12, 0.2), (0.03, 0.03, 0.025), eye, seg=6, rings=3, bone='head'), 180))
        smooth(tube('mand%d' % sd, [(0.1 * sd, -0.08, 0.15), (0.18 * sd, -0.1, 0.3), (0.13 * sd, -0.12, 0.42), (0.02 * sd, -0.12, 0.46)], [0.045, 0.035, 0.022, 0.004], mat('horn', '#d8c8a0'), sides=4, sub=1, bone='head'), 180)
        smooth(tube('palp%d' % sd, [(0.06 * sd, -0.13, 0.16), (0.1 * sd, -0.22, 0.26), (0.08 * sd, -0.27, 0.34)], [0.02, 0.015, 0.008], chit, sides=4, sub=1, bone='head'), 180)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        n1 = len(OBJS); bn = 'leg%d' % i; knee = (0.36, 0.15, 0); foot = (0.74, -0.38, 0)
        smooth(tube('lf%d' % i, [(0, 0, 0), (0.18, 0.1, 0), knee], [0.065, 0.06, 0.045], under, sides=4, sub=1, bone=bn), 180)
        smooth(tube('lt%d' % i, [knee, (0.55, -0.02, 0), (0.67, -0.24, 0), foot], [0.045, 0.04, 0.028, 0.01], under, sides=4, sub=1, bone=bn), 180)
        keep(smooth(ellipsoid('lp%d' % i, (0.17, 0.12, 0), (0.15, 0.06, 0.075), plate, seg=6, rings=3, bone=bn), 180)); xform(OBJS[-1], rot=(0, 0, 0.4), pivot=(0.17, 0.12, 0))
        keep(smooth(ellipsoid('lk%d' % i, knee, (0.06, 0.06, 0.06), plateL, seg=5, rings=3, bone=bn), 180))
        smooth(cyl('ls%d' % i, (0.5, 0.06, 0), (0.56, 0.16, 0), 0.025, 0.0, mat('horn', '#d8c8a0'), seg=4, bone=bn), 0)
        for oo in OBJS[n1:]: place(oo, P[3 + i]['M'])
        legs.append(bn)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 1), (0, 0, -1))}, {"name": "head", "M": Mh, "seg": seg_of(Mh)}]
    bones += [{"name": n, "M": P[3 + i]['M'], "seg": seg_of(P[3 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    if 'closeup' in sys.argv:
        # the armoured one as the game shows it, with its weak spot on the back (a separate piece in the game)
        tag = sys.argv[sys.argv.index('closeup') + 1]
        apply_budget(BUDGET['armor'])
        wp = ellipsoid('weakP', (0, 0, 0), (0.36, 0.26, 0.36), mat('weakP', '#ffd040', emit=1.2), seg=14, rings=8); smooth(wp, 180); place(wp, Mw)
        preview(D + 'armor_%s.png' % tag, views=((0.6, 0.3), (1.57, 0.08), (2.6, 0.45), (-0.4, 0.2)), dist=7.5, target=(0, 0.8, 0), size=(640, 460))
        sys.exit()
    finish('armor', bones, ao=0.5, prev={'dist': 7.5, 'target': (0, 0.7, 0)})
    # the weak spot: a glowing blister, alone (it pulses)
    reset2()
    w = ellipsoid('weak', (0, 0.0, 0), (0.36, 0.26, 0.36), mat('weakC', '#ffd040', emit=1.2), seg=14, rings=8, bone='weak'); smooth(displace(w, 0.05, 0.15, 5), 180)
    for k in range(5):
        a = k / 5 * 2 * math.pi
        smooth(ellipsoid('pus%d' % k, (math.cos(a) * 0.2, 0.17, math.sin(a) * 0.2), (0.07, 0.06, 0.07), mat('weakL', '#fff0a0', emit=1.8), seg=8, rings=4, bone='weak'), 180)
    if not PREVIEW: export(D + "weak.json", {"bones": [{"name": "weak", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": 0.1, "target": 260})

# =====================================================================
if which == 'spit':
    reset2(); P = POSE['spit']
    Mb = P[0]['M']
    # body space: origin at the body joint, +z forward, the legs leave from y = -0.25
    sacG = mat('sacG', '#7ad048', emit=0.15, rough=0.2); sacD = mat('sacD', '#24502c', rough=0.4); shell = mat('shellG', '#2e4a30', rough=0.35)
    shellL = mat('shellL', '#4a6e3a', rough=0.35); vein = mat('vein', '#b8ff60', emit=0.9); acid = mat('acid', '#d8ff40', emit=1.8)
    # the acid sac: a swollen abdomen, shiny, behind and above the legs
    sac = ellipsoid('sac', (0, 0.12, -0.12), (0.56, 0.6, 0.6), sacG, seg=20, rings=14, bone='body'); smooth(displace(sac, 0.04, 0.3, 6), 180)
    # armoured ribs arching over it: the sac bulges between them
    for k in range(3):
        z = 0.12 - k * 0.24; rx = 0.58 - abs(k - 1) * 0.06; ry = 0.62 - abs(k - 1) * 0.06
        pts = [(math.cos(t) * rx, 0.12 + math.sin(t) * ry, z - 0.12 + math.sin(t) * 0.04) for t in [math.radians(a) for a in (-25, 5, 40, 90, 140, 175, 205)]]
        smooth(tube('rib%d' % k, pts, [0.025, 0.04, 0.05, 0.055, 0.05, 0.04, 0.025], shellL, sides=6, sub=3, bone='body'), 180)
    smooth(tube('spine', [(0, 0.78, 0.05), (0, 0.76, -0.25), (0, 0.6, -0.55), (0, 0.3, -0.72)], [0.06, 0.07, 0.06, 0.03], shellL, sides=6, sub=3, bone='body'), 180)
    # glowing glands seen between the ribs, and veins running down to them
    for s in (-1, 1):
        for k, (z, y) in enumerate(((-0.02, 0.2), (-0.22, 0.32), (-0.42, 0.14))):
            smooth(ellipsoid('gland%d%d' % (s, k), (s * 0.53, y, z - 0.12), (0.05, 0.09 - k * 0.01, 0.07), vein, seg=8, rings=5, bone='body'), 180)["keep"] = True
        smooth(tube('veinA%d' % s, [(s * 0.2, 0.7, -0.05), (s * 0.45, 0.5, -0.12), (s * 0.55, 0.2, -0.14), (s * 0.48, -0.15, -0.1)], 0.018, vein, sides=4, sub=3, bone='body'), 180)
        smooth(tube('veinB%d' % s, [(s * 0.15, 0.68, -0.35), (s * 0.4, 0.45, -0.5), (s * 0.48, 0.15, -0.45), (s * 0.4, -0.18, -0.35)], 0.015, vein, sides=4, sub=3, bone='body'), 180)
    # underside: a dark belly where the three legs meet
    smooth(ellipsoid('belly', (0, -0.24, -0.02), (0.44, 0.2, 0.46), sacD, seg=14, rings=7, bone='body'), 180)
    smooth(ellipsoid('hips', (0, -0.27, 0.0), (0.28, 0.12, 0.28), shell, seg=12, rings=6, bone='body'), 180)
    # the head, low in front, armoured, three eyes and mandibles
    nh = len(OBJS)
    hd = ellipsoid('head', (0, -0.08, 0.5), (0.32, 0.26, 0.28), shell, seg=14, rings=9, bone='body'); smooth(displace(hd, 0.02, 0.2, 4), 180)
    smooth(ellipsoid('brow', (0, 0.08, 0.5), (0.27, 0.1, 0.22), shellL, seg=12, rings=6, bone='body'), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.15 * s, -0.03, 0.75), (0.075, 0.075, 0.06), eye, seg=10, rings=6, bone='body'), 180)
        smooth(tube('mand%d' % s, [(0.12 * s, -0.22, 0.68), (0.17 * s, -0.28, 0.82), (0.06 * s, -0.32, 0.92)], [0.035, 0.025, 0.005], horn, sides=5, sub=3, bone='body'), 180)
        smooth(tube('palp%d' % s, [(0.2 * s, -0.12, 0.6), (0.28 * s, -0.24, 0.66), (0.26 * s, -0.38, 0.7)], [0.02, 0.016, 0.008], shellL, sides=4, sub=2, bone='body'), 180)
    smooth(ellipsoid('eyeC', (0, 0.07, 0.75), (0.06, 0.06, 0.05), eye, seg=8, rings=5, bone='body'), 180)
    for o in OBJS[nh:]: xform(o, loc=(0, -0.05, 0.16))   # well in front of the legs
    smooth(ellipsoid('neckH', (0, -0.14, 0.45), (0.22, 0.18, 0.2), shell, seg=12, rings=6, bone='body'), 180)
    # the spout: a ringed neck rising out of the sac and bending forward over the head
    neck = [(0, 0.55, -0.02), (0, 0.78, 0.06), (0, 0.9, 0.24), (0, 0.9, 0.46)]
    smooth(tube('spout', neck, [0.17, 0.15, 0.13, 0.12], sacD, sides=10, sub=4, bone='body'), 180)
    for k, (y, z, r) in enumerate(((0.74, 0.04, 0.155), (0.86, 0.15, 0.14), (0.91, 0.3, 0.13))):
        t = torus('ring%d' % k, (0, 0, 0), r, 0.028, shellL, seg=12, rseg=4, axis='Z', bone='body')
        ang = (0.35, 0.95, 1.4)[k]; xform(t, rot=(-ang + math.pi / 2, 0, 0)); xform(t, loc=(0, y, z)); smooth(t, 180)
    lip = torus('lip', (0, 0, 0), 0.12, 0.04, acid, seg=12, rseg=4, axis='Z', bone='body'); xform(lip, loc=(0, 0.9, 0.47)); smooth(lip, 180)
    smooth(ellipsoid('mouth', (0, 0.9, 0.45), (0.09, 0.09, 0.03), acid, seg=10, rings=5, bone='body'), 180)
    smooth(ellipsoid('drip', (0, 0.8, 0.5), (0.035, 0.07, 0.035), acid, seg=6, rings=4, bone='body'), 180)
    for o in OBJS: place(o, Mb)
    # legs: thigh up and out, a spiked knee, a thin shin and a claw (leg space: hip at the origin, out along +x)
    legs = []
    legC = mat('legG', '#24402a', rough=0.4); kneeG = mat('kneeG', '#4a6e3a')
    for i in range(3):
        n = 'leg%d' % i; M = P[1 + i]['M']; n0 = len(OBJS)
        smooth(tube(n, [(0, 0, 0), (0.18, 0.18, 0), (0.36, 0.27, 0), (0.55, 0.0, 0), (0.7, -0.32, 0), (0.75, -0.4, 0)], [0.06, 0.05, 0.04, 0.028, 0.016, 0.006], legC, sides=6, sub=3, bone=n), 180)
        smooth(ellipsoid(n + 'k', (0.36, 0.27, 0), (0.05, 0.05, 0.05), kneeG, seg=8, rings=5, bone=n), 180)
        smooth(cyl(n + 's', (0.36, 0.3, 0), (0.32, 0.42, 0), 0.025, 0.0, horn, seg=5, bone=n), 0)
        smooth(tube(n + 'c', [(0.66, -0.26, 0), (0.62, -0.36, 0.03), (0.6, -0.4, 0.06)], [0.014, 0.01, 0.003], horn, sides=4, sub=2, bone=n), 180)
        for o in OBJS[n0:]: place(o, M)
        legs.append(n)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, -0.4, 0), (0, 0.5, 0))}]
    bones += [{"name": n, "M": P[1 + i]['M'], "seg": seg_of(P[1 + i]['M'], (0, 0, 0), (0.7, -0.3, 0))} for i, n in enumerate(legs)]
    finish('spit', bones, ao=0.4, prev={'dist': 6.5, 'target': (0, 0.9, 0)})

# =====================================================================
if which == 'nest':
    reset2(); P = POSE['nest']
    Mb = P[0]['M']
    rockA = mat('nestA', '#4a2a48'); rockB = mat('nestB', '#2a1a30'); egg = mat('egg', '#ff7a30', emit=1.4); core = mat('core', '#ff5ad0', emit=1.2); vein = mat('nvein', '#8a3a7a')
    m = ellipsoid('mound', (0, 0.15, 0), (1.7, 1.25, 1.7), rockA, seg=22, rings=12, bone='nest')
    import bmesh as B
    bm = B.new(); bm.from_mesh(m.data); B.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.35], context='VERTS'); bm.to_mesh(m.data); bm.free()
    smooth(displace(m, 0.35, 0.45, 8), 40)
    smooth(torus('rim', (0, 1.05, 0), 0.62, 0.2, rockB, seg=12, rseg=4, bone='nest'), 180); displace(OBJS[-1], 0.08, 0.2, 9)
    smooth(ellipsoid('core', (0, 1.1, 0), (0.5, 0.42, 0.5), core, seg=14, rings=8, bone='nest'), 180)
    for i in range(7):
        a = i / 7 * 2 * math.pi + 0.2; rr = 1.32 + 0.1 * (i % 2)
        smooth(ellipsoid('egg%d' % i, (math.cos(a) * rr, 0.25 + (i % 3) * 0.28, math.sin(a) * rr), (0.26, 0.32, 0.26), egg, seg=10, rings=7, bone='nest'), 180)
        smooth(torus('cup%d' % i, (math.cos(a) * rr, 0.12 + (i % 3) * 0.28, math.sin(a) * rr), 0.22, 0.06, rockB, seg=8, rseg=3, bone='nest'), 180)
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.5
        p0 = (math.cos(a) * 1.0, 0.4, math.sin(a) * 1.0); p1 = (math.cos(a) * 1.9, 0.25, math.sin(a) * 1.9); p2 = (math.cos(a + 0.25) * 2.4, -0.25, math.sin(a + 0.25) * 2.4)
        smooth(skin('root%d' % i, [p0, p1, p2], [(0, 1), (1, 2)], [(0.2, 0.2), (0.13, 0.13), (0.03, 0.03)], vein, subsurf=1, bone='nest'), 180)
        sp = (math.cos(a + 0.5) * 1.1, 1.15, math.sin(a + 0.5) * 1.1)
        smooth(cyl('spike%d' % i, sp, (sp[0] * 1.35, 2.0 + (i % 2) * 0.3, sp[2] * 1.35), 0.12, 0.0, rockB, seg=5, bone='nest'), 0)
    for i in range(5):
        a = i / 5 * 2 * math.pi + 0.9; ry = 0.55 + (i % 2) * 0.25; rr = 1.42 - (i % 2) * 0.2
        c = (math.cos(a) * rr, ry, math.sin(a) * rr); n = (math.cos(a), 0.5, math.sin(a))
        p = torus('pore%d' % i, (0, 0, 0), 0.2, 0.07, rockB, seg=10, rseg=4, bone='nest')
        xform(p, rot=(0, -a, 0)); xform(p, rot=(0, 0, 0))
        q = Vector((0, 1, 0)).rotation_difference(Vector(n).normalized()).to_matrix().to_4x4()
        p.data.transform(q); p.data.transform(Matrix.Translation(Vector(c))); smooth(p, 180)
        g = ellipsoid('poreG%d' % i, (0, 0, 0), (0.15, 0.06, 0.15), core, seg=8, rings=4, bone='nest'); g.data.transform(q); g.data.transform(Matrix.Translation(Vector(c))); smooth(g, 180)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        pts = [(math.cos(a + 0.1 * t) * (0.5 + 1.15 * math.sin(t * 1.3)), 1.15 - 0.4 * t * t, math.sin(a + 0.1 * t) * (0.5 + 1.15 * math.sin(t * 1.3))) for t in (0, 0.35, 0.7, 1.05)]
        smooth(tube('nv%d' % i, pts, [0.06, 0.05, 0.04, 0.02], mat('nveinL', '#c04aa0', emit=0.4), sides=5, sub=3, bone='nest'), 180)
    for o in OBJS: place(o, Mb)
    finish('nest', [{"name": "nest", "M": Mb, "seg": seg_of(Mb)}], ao=0.8, prev={'dist': 10, 'target': (0, 0.6, 0)})

# =====================================================================
if which == 'fly':
    # a dragonfly-like hunter: a big-eyed head with hooked mandibles, a stocky plated thorax with tucked legs,
    # a long segmented abdomen with glowing stripes ending in a sting, two pairs of long veined wings
    reset2(); P = POSE['fly']
    Mb = P[0]['M']
    skinB = mat('flyB', '#2a5a7a', rough=0.3); skinD = mat('flyD', '#163246'); belly = mat('flyL', '#4a8aa8', rough=0.35)
    red = mat('flyE', '#ff4a6a', emit=2.2); glow = mat('flyG', '#5ae0ff', emit=1.1)
    wingC = mat('wing', '#5ad0ff', emit=0.45, rough=0.2); veinC = mat('wvein', '#2a6a8a', emit=0.2); spotC = mat('wspot', '#ff4a6a', emit=0.9)
    # head: two big compound eyes, a face plate, curved mandibles, short antennae
    smooth(ellipsoid('head', (0, 0.03, 0.5), (0.17, 0.15, 0.15), skinB, seg=12, rings=7, bone='body'), 180)
    smooth(ellipsoid('face', (0, -0.04, 0.62), (0.09, 0.08, 0.06), belly, seg=8, rings=5, bone='body'), 180)
    for s in (-1, 1):
        smooth(ellipsoid('eye%d' % s, (0.12 * s, 0.08, 0.54), (0.1, 0.11, 0.1), red, seg=8, rings=6, bone='body'), 0)   # faceted
        smooth(tube('mand%d' % s, [(0.06 * s, -0.08, 0.62), (0.1 * s, -0.12, 0.72), (0.04 * s, -0.15, 0.8)], [0.03, 0.022, 0.004], horn, sides=4, sub=2, bone='body'), 180)
        smooth(tube('ant%d' % s, [(0.05 * s, 0.14, 0.6), (0.12 * s, 0.3, 0.72), (0.2 * s, 0.36, 0.84)], [0.014, 0.01, 0.004], skinD, sides=4, sub=2, bone='body'), 180)
    # thorax: a stocky body with overlapping back plates and a pale belly
    smooth(ellipsoid('thorax', (0, 0.02, 0.12), (0.22, 0.21, 0.3), skinB, seg=12, rings=7, bone='body'), 180)
    smooth(ellipsoid('tbelly', (0, -0.1, 0.12), (0.17, 0.12, 0.25), belly, seg=10, rings=5, bone='body'), 180)
    for k in range(3):
        smooth(ellipsoid('plate%d' % k, (0, 0.18 - k * 0.01, 0.3 - k * 0.17), (0.17 - k * 0.01, 0.06, 0.12), skinD, seg=8, rings=4, bone='body'), 180)
    smooth(cyl('neck', (0, 0.02, 0.4), (0, 0.03, 0.34), 0.09, 0.12, skinD, seg=8, bone='body'), 180)
    # six thin legs tucked under the thorax, ready to grab
    for s in (-1, 1):
        for k in range(3):
            z = 0.28 - k * 0.15
            smooth(tube('fleg%d%d' % (s, k), [(0.1 * s, -0.12, z), (0.22 * s, -0.2, z + 0.05), (0.2 * s, -0.34, z + 0.14 - k * 0.04), (0.12 * s, -0.4, z + 0.22 - k * 0.04)],
                        [0.025, 0.02, 0.012, 0.003], skinD, sides=4, sub=2, bone='body'), 180)
    # abdomen: six overlapping segments that taper backwards, each with a glowing stripe underneath
    segs = [(-0.24, 0.15, 0.13, 0.17), (-0.46, 0.13, 0.115, 0.16), (-0.66, 0.11, 0.1, 0.15), (-0.85, 0.09, 0.085, 0.14), (-1.02, 0.07, 0.068, 0.12), (-1.17, 0.05, 0.05, 0.1)]
    for k, (z, rx, ry, rz) in enumerate(segs):
        y = 0.03 + k * 0.012
        smooth(ellipsoid('abd%d' % k, (0, y, z), (rx, ry, rz), skinB if k % 2 == 0 else skinD, seg=8, rings=5, bone='body'), 180)
        smooth(ellipsoid('stripe%d' % k, (0, y - ry * 0.75, z), (rx * 0.55, ry * 0.3, rz * 0.55), glow, seg=5, rings=3, bone='body'), 180)
    # the sting, curling down and forward
    smooth(tube('sting', [(0, 0.1, -1.26), (0, 0.06, -1.42), (0, -0.08, -1.52), (0, -0.24, -1.48)], [0.04, 0.03, 0.018, 0.003], red, sides=5, sub=2, bone='body'), 180)
    # a few spines along the back
    for k in range(4):
        z = 0.2 - k * 0.32
        smooth(cyl('ridge%d' % k, (0, 0.2 - k * 0.04, z), (0, 0.32 - k * 0.05, z - 0.1), 0.035, 0.0, horn, seg=4, bone='body'), 0)
    for o in OBJS: place(o, Mb)
    wings = []
    def membrane(name, out, c, bone, off=0.0):
        bm = __import__('bmesh').new()
        vs = [bm.verts.new((x, y + off, z)) for (x, y, z) in out]; cv = bm.verts.new((c[0], c[1] + off, c[2]))
        for j in range(len(vs)): bm.faces.new((cv, vs[j], vs[(j + 1) % len(vs)]))
        w = from_bm(name, bm, wingC, bone=bone); subsurf(w, 1); smooth(w, 180); return w
    for i, k in ((1, 'wingL'), (2, 'wingR')):
        n0 = len(OBJS)
        # wings in the wing's own space, reaching out along +x: a long fore wing and a broader hind wing,
        # each with a stiff leading edge, a few veins and a red spot near the tip
        fore = [(0.04, 0.0, 0.18), (0.45, 0.04, 0.26), (0.95, 0.05, 0.24), (1.4, 0.04, 0.14), (1.55, 0.03, 0.04), (1.45, 0.02, -0.06), (1.0, 0.01, -0.06), (0.5, 0.0, -0.02), (0.06, 0.0, 0.04)]
        hind = [(0.04, -0.02, -0.06), (0.5, -0.02, -0.12), (1.0, -0.02, -0.16), (1.35, -0.03, -0.26), (1.3, -0.03, -0.38), (0.9, -0.03, -0.42), (0.45, -0.02, -0.4), (0.12, -0.02, -0.24)]
        membrane('mem' + k, fore, (0.75, 0.025, 0.09), k)
        membrane('hind' + k, hind, (0.7, -0.025, -0.26), k)
        smooth(tube('edge' + k, [(0.04, 0.0, 0.18), (0.45, 0.045, 0.26), (0.95, 0.055, 0.24), (1.4, 0.045, 0.14), (1.55, 0.035, 0.04)], [0.032, 0.024, 0.018, 0.012, 0.006], veinC, sides=4, sub=2, bone=k), 180)
        smooth(tube('hedge' + k, [(0.04, -0.02, -0.06), (0.5, -0.02, -0.12), (1.0, -0.025, -0.16), (1.35, -0.03, -0.26)], [0.026, 0.02, 0.014, 0.006], veinC, sides=4, sub=2, bone=k), 180)
        for a0, a1 in (((0.1, 0.01, 0.1), (1.2, 0.03, 0.02)), ((0.5, 0.03, 0.2), (0.9, 0.02, -0.04)), ((0.1, -0.02, -0.12), (1.05, -0.03, -0.32)), ((0.55, -0.02, -0.14), (0.6, -0.03, -0.38))):
            smooth(cyl('vein%s%d' % (k, len(OBJS)), a0, a1, 0.012, 0.006, veinC, seg=4, bone=k), 180)
        smooth(ellipsoid('spot' + k, (1.32, 0.05, 0.17), (0.09, 0.012, 0.035), spotC, seg=6, rings=3, bone=k), 180)
        for o in OBJS[n0:]: place(o, P[i]['M'])
        wings.append(k)
    bones = [{"name": "body", "M": Mb, "seg": seg_of(Mb, (0, 0, 0.5), (0, 0, -1))}]
    bones += [{"name": n, "M": P[1 + i]['M'], "seg": seg_of(P[1 + i]['M'], (0, 0, 0), (1, 0, 0))} for i, n in enumerate(wings)]
    finish('fly', bones, ao=0.3, prev={'dist': 6, 'target': (0, 0, -0.2), 'views': ((0.6, 0.6), (2.4, 0.4), (0.0, 1.2))})

# =====================================================================
if which == 'boss':
    reset2(); P = POSE['boss']
    Mt, Ma, Mh = P[0]['M'], P[1]['M'], P[2]['M']
    bch = mat('bch', '#4a1e5e', rough=0.35); bchD = mat('bchD', '#22102e'); bchL = mat('bchL', '#6e3488', rough=0.3); bplate = mat('bplate', '#7a8ea0', rough=0.3)
    bcry = mat('bcry', '#ff5ad0', emit=0.9); beye = mat('beye', '#ffb040', emit=2.4); bhorn = mat('bhorn', '#e0d0b0'); bglow = mat('bglow', '#ff7a30', emit=1.0)
    bseam = mat('bseam', '#ff7a30', emit=1.3); bwing = mat('bwing', '#b070e0', emit=0.35, rough=0.2); bvein = mat('bvein', '#3a1450')
    def keep(o): o["keep"] = True; return o
    # ---- abdomen (its own space): five overlapping armoured segments, glowing spots, crystals, a sting ----
    segs = [(1.25, 1.45, 1.12, 0.62), (0.6, 1.6, 1.25, 0.66), (-0.05, 1.58, 1.24, 0.64), (-0.7, 1.42, 1.1, 0.6), (-1.32, 1.12, 0.88, 0.55)]
    for k, (z, rx, ry, rz) in enumerate(segs):
        keep(smooth(displace(ellipsoid('aseg%d' % k, (0, 0.03 * k, z), (rx, ry, rz), bch if k % 2 == 0 else bchL, seg=14, rings=8, bone='abd'), 0.05, 0.5, 40 + k), 180))
        b = torus('aband%d' % k, (0, 0.03 * k, z - rz * 0.62), rx * 0.93, 0.06, bchD, seg=14, rseg=3, axis='Z', bone='abd'); xform(b, scale=(1, ry / rx * 0.95, 1), pivot=(0, 0.03 * k, z)); smooth(b, 180)
        for sd in (-1, 1):   # glowing breathing spots along the flanks
            keep(smooth(ellipsoid('spot%d%d' % (sd, k), (rx * 0.9 * sd, -0.15, z), (0.07, 0.17, 0.2), bglow, seg=6, rings=3, bone='abd'), 180))
    for k in range(6):       # crystals along the back, bigger in the middle
        h = 0.55 + 0.45 * math.sin((k + 0.5) / 6 * math.pi)
        z = 1.25 - k * 0.52; y = 1.05 - abs(k - 2.5) * 0.06
        smooth(cyl('acry%d' % k, (0, y, z), (0, y + h, z - 0.25), 0.2, 0.0, bcry, seg=5, bone='abd'), 0)
        for sd in (-1, 1):
            smooth(cyl('acryS%d%d' % (sd, k), (0.25 * sd, y - 0.08, z + 0.05), (0.45 * sd, y + h * 0.55, z - 0.15), 0.11, 0.0, bcry, seg=4, bone='abd'), 0)
    smooth(cyl('sting', (0, -0.05, -1.75), (0, -0.55, -2.75), 0.38, 0.0, bchD, seg=8, bone='abd'), 40)
    smooth(torus('stingR', (0, -0.05, -1.78), 0.36, 0.05, bseam, seg=12, rseg=3, axis='Z', bone='abd'), 180)
    for o in OBJS: place(o, Ma)
    n0 = len(OBJS)
    # ---- thorax: an armoured carapace with glowing seams, and a ring of plates where the core opens ----
    keep(smooth(displace(ellipsoid('tho', (0, 0, 0), (1.2, 1.0, 1.1), bchL, seg=20, rings=11, bone='tho'), 0.05, 0.5, 22), 180))
    for k in range(1, 3):    # overlapping back plates
        z = 0.42 - k * 0.45
        pl = ellipsoid('tplate%d' % k, (0, 0.1, z), (1.02 - 0.05 * k, 0.9, 0.36), bch if k % 2 else bchL, seg=16, rings=8, bone='tho')
        bm = __import__('bmesh').new(); bm.from_mesh(pl.data)
        __import__('bmesh').ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.0], context='VERTS'); bm.to_mesh(pl.data); bm.free()
        keep(smooth(pl, 60))
        sm = torus('tseam%d' % k, (0, 0.1, z - 0.33), 0.92 - 0.05 * k, 0.035, bseam, seg=16, rseg=3, axis='Z', bone='tho')
        bm = __import__('bmesh').new(); bm.from_mesh(sm.data)
        __import__('bmesh').ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.25], context='VERTS'); bm.to_mesh(sm.data); bm.free()
        smooth(sm, 180)
    cz = (0, -0.4, 1.12)     # the core comes out here: a dark mouth ringed by armour petals
    keep(smooth(ellipsoid('cave', cz, (0.42, 0.42, 0.12), bchD, seg=12, rings=6, bone='tho'), 180))
    for k in range(6):
        a = k / 6 * 2 * math.pi
        pc = (cz[0] + math.cos(a) * 0.5, cz[1] + math.sin(a) * 0.5, cz[2] - 0.05)
        pt = ellipsoid('petal%d' % k, pc, (0.2, 0.3, 0.08), bch if k % 2 else bchL, seg=6, rings=4, bone='tho')
        xform(pt, rot=(0, 0, a - math.pi / 2), pivot=pc); xform(pt, rot=(0.35 * math.sin(a), -0.35 * math.cos(a), 0), pivot=pc); smooth(pt, 50)
    smooth(torus('caveR', cz, 0.44, 0.045, bseam, seg=14, rseg=3, axis='Z', bone='tho'), 180)
    for sd in (-1, 1):
        smooth(tube('tspine%d' % sd, [(0.7 * sd, 0.65, 0.2), (0.95 * sd, 1.25, 0.0), (1.05 * sd, 1.75, -0.35)], [0.18, 0.1, 0.012], bhorn, sides=7, sub=3, bone='tho'), 180)
        # tattered wings folded back over the abdomen: membrane and veins built together, then laid on the back
        for w, (ln, ang, wd) in enumerate(((3.0, 0.16, 0.6), (2.5, 0.3, 0.5))):
            bm = __import__('bmesh').new()
            pts = [(0, 0, 0), (wd * 0.75, 0, -ln * 0.3), (wd, 0, -ln * 0.62), (wd * 0.62, 0, -ln * 0.8), (wd * 0.75, 0, -ln * 0.93), (wd * 0.25, 0, -ln), (wd * 0.1, 0, -ln * 0.72), (wd * 0.22, 0, -ln * 0.5), (0, 0, -ln * 0.35)]
            vs = [bm.verts.new(p) for p in pts]; c = bm.verts.new((wd * 0.4, 0, -ln * 0.5))
            for j in range(len(vs) - 1): bm.faces.new((c, vs[j], vs[j + 1]))
            bm.faces.new((c, vs[-1], vs[0]))
            parts = [from_bm('wing%d%d' % (sd, w), bm, bwing, bone='tho')]
            subsurf(parts[0], 1); smooth(parts[0], 180)
            for v0, v1 in (((0, 0.01, 0), (wd * 0.9, 0.01, -ln * 0.6)), ((wd * 0.3, 0.01, -ln * 0.2), (wd * 0.3, 0.01, -ln * 0.95)), ((0, 0.01, 0), (wd * 0.05, 0.01, -ln * 0.4))):
                parts.append(smooth(tube('wvein%d%d%d' % (sd, w, len(parts)), [v0, ((v0[0] + v1[0]) / 2, 0.02, (v0[2] + v1[2]) / 2), v1], [0.04, 0.025, 0.01], bvein, sides=3, sub=2, bone='tho'), 180))
            for o in parts:
                bake(o)
                if sd < 0: o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()
                xform(o, rot=(0.18 + 0.08 * w, ang * sd, 0.25 * sd)); xform(o, loc=(0.25 * sd, 0.98 - 0.06 * w, -0.4))
    for o in OBJS[n0:]: place(o, Mt)
    n0 = len(OBJS)
    # ---- head: a crested skull, six eyes in sockets, serrated mandibles, antennae, a glowing maw ----
    keep(smooth(ellipsoid('head', (0, 0, 0), (0.8, 0.62, 0.82), bchD, seg=18, rings=10, bone='head'), 180))
    keep(smooth(ellipsoid('crown', (0, 0.32, -0.08), (0.74, 0.34, 0.66), bch, seg=16, rings=7, bone='head'), 180))
    for k in range(3):
        smooth(cyl('crest%d' % k, (0, 0.55, 0.1 - k * 0.3), (0, 0.95 - k * 0.1, -0.15 - k * 0.32), 0.14, 0.0, bchL, seg=5, bone='head'), 0)
    for i, (x, y, z, r) in enumerate(((-0.24, 0.2, 0.66, 0.15), (0.24, 0.2, 0.66, 0.15), (-0.5, 0.28, 0.5, 0.09), (0.5, 0.28, 0.5, 0.09), (-0.4, 0.04, 0.62, 0.07), (0.4, 0.04, 0.62, 0.07))):
        keep(smooth(ellipsoid('beye%d' % i, (x, y, z), (r, r, r * 0.8), beye, seg=8, rings=5, bone='head'), 180))
        so = torus('sock%d' % i, (x, y, z - r * 0.3), r * 1.05, r * 0.28, bchD, seg=8, rseg=3, axis='Z', bone='head'); smooth(so, 180)
        xform(so, rot=(0, math.atan2(x, 0.8), 0), pivot=(x, y, z))
    smooth(box('maw', (0, -0.33, 0.66), (0.42, 0.1, 0.12), mat('bmaw', '#ff5a30', emit=1.6), bevel=0.04, seg=1, bone='head'), 35)
    for sd in (-1, 1):
        mand = [(0.33 * sd, -0.3, 0.55), (0.6 * sd, -0.4, 1.0), (0.45 * sd, -0.48, 1.35), (0.12 * sd, -0.52, 1.5)]
        smooth(tube('bmand%d' % sd, mand, [0.15, 0.11, 0.07, 0.015], bhorn, sides=7, sub=3, bone='head'), 180)
        for j, (px, py, pz) in enumerate(((0.52, -0.38, 0.95), (0.43, -0.45, 1.2), (0.28, -0.5, 1.38))):
            smooth(cyl('serr%d%d' % (sd, j), (px * sd, py, pz), ((px - 0.16) * sd, py - 0.02, pz + 0.05), 0.045, 0.0, bhorn, seg=4, bone='head'), 0)
        smooth(tube('bhorn%d' % sd, [(0.3 * sd, 0.5, 0.0), (0.55 * sd, 1.05, -0.3), (0.75 * sd, 1.45, -0.85)], [0.13, 0.08, 0.01], bch, sides=7, sub=3, bone='head'), 180)
        smooth(tube('bant%d' % sd, [(0.18 * sd, 0.45, 0.55), (0.5 * sd, 1.1, 0.9), (0.95 * sd, 1.5, 0.6), (1.3 * sd, 1.55, 0.1)], [0.05, 0.035, 0.025, 0.01], bchD, sides=5, sub=3, bone='head'), 180)
    for o in OBJS[n0:]: place(o, Mh)
    legs = []
    for i in range(6):
        M = P[6 + i]['M']; n0 = len(OBJS)
        knee = (1.93, 1.05, 0); foot = (3.06, -1.3, 0)
        smooth(tube('bleg%d' % i, [(0, 0, 0), (0.95, 0.6, 0), knee], [0.24, 0.2, 0.15], bchD, sides=6, sub=2, bone='leg%d' % i), 180)
        smooth(tube('btib%d' % i, [knee, (2.55, -0.05, 0), (2.9, -0.85, 0), foot], [0.15, 0.12, 0.08, 0.02], bchD, sides=6, sub=2, bone='leg%d' % i), 180)
        keep(smooth(ellipsoid('bfem%d' % i, (0.95, 0.62, 0), (0.6, 0.2, 0.23), bchL, seg=8, rings=5, bone='leg%d' % i), 180))
        xform(OBJS[-1], rot=(0, 0, math.atan2(0.45, 1.0)), pivot=(0.95, 0.62, 0))
        keep(smooth(ellipsoid('bknee%d' % i, knee, (0.21, 0.21, 0.21), bchL, seg=8, rings=5, bone='leg%d' % i), 180))
        for j, t in enumerate((0.35, 0.6, 0.85)):
            px, py = 1.93 * t, 1.05 * t + 0.18
            smooth(cyl('bspur%d%d' % (i, j), (px, py, 0), (px + 0.12, py + 0.32, 0), 0.06, 0.0, bhorn, seg=5, bone='leg%d' % i), 0)
        smooth(cyl('bclaw%d' % i, (2.98, -1.1, 0), (3.2, -1.42, 0.0), 0.07, 0.0, bhorn, seg=5, bone='leg%d' % i), 0)
        for oo in OBJS[n0:]: place(oo, M)
        legs.append('leg%d' % i)
    bones = [{"name": "tho", "M": Mt, "seg": seg_of(Mt, (0, 0, -1), (0, 0, 1))}, {"name": "abd", "M": Ma, "seg": seg_of(Ma, (0, 0, 1.5), (0, 0, -2))}, {"name": "head", "M": Mh, "seg": seg_of(Mh)}]
    bones += [{"name": n, "M": P[6 + i]['M'], "seg": seg_of(P[6 + i]['M'], (0, 0, 0), (3, -1.3, 0))} for i, n in enumerate(legs)]
    if 'closeup' in sys.argv:
        # the whole Mother as the game shows her: with the three sacs and the core (separate pieces in the game)
        tag = sys.argv[sys.argv.index('closeup') + 1]
        apply_budget(BUDGET['boss'])
        for i in range(3):
            sc = ellipsoid('sacP%d' % i, (0, 0, 0), (0.6, 0.6, 0.6), mat('bsacP', '#ffb030', emit=0.6), seg=14, rings=9); smooth(sc, 180); place(sc, P[3 + i]['M'])
        cr = cyl('coreP', (0, 0, 0), (0, 1.2, 0), 0.45, 0.0, mat('bcoreP', '#ff4a6a', emit=1.4), seg=6); smooth(cr, 0); xform(cr, loc=(0, 3.3, 3.63), scale=(1.65, 1.65, 1.65), pivot=(0, 0, 0))
        preview(D + 'boss_%s_tutta.png' % tag, views=((0.6, 0.3), (1.57, 0.08), (2.6, 0.35), (-0.5, 0.75)), dist=30, target=(0, 2.6, -0.5), size=(640, 460))
        preview(D + 'boss_%s_testa.png' % tag, views=((0.35, 0.2), (1.2, 0.1)), dist=10, target=(0, 4.2, 3.0), size=(640, 460))
        sys.exit()
    finish('boss', bones, ao=1.5, prev={'dist': 26, 'target': (0, 3, 0), 'size': (560, 400)})
    # the glowing sacs (hit one by one) and the core: separate pieces
    reset2()
    s = ellipsoid('sac', (0, 0, 0), (0.6, 0.6, 0.6), mat('bsac', '#ffb030', emit=0.4), seg=14, rings=9, bone='sac'); smooth(displace(s, 0.07, 0.2, 31), 180)
    for k in range(5):
        a = k / 5 * 2 * math.pi
        smooth(skin('sv%d' % k, [(math.cos(a) * 0.3, 0.52, math.sin(a) * 0.3), (math.cos(a) * 0.6, 0.0, math.sin(a) * 0.6), (math.cos(a) * 0.35, -0.5, math.sin(a) * 0.35)], [(0, 1), (1, 2)], [(0.04, 0.04)] * 3, mat('bsacV', '#ff6a20', emit=0.6), subsurf=0, bone='sac'), 180)
    if not PREVIEW: export(D + "bsac.json", {"bones": [{"name": "sac", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": 0.1, "target": 320})
    reset2()
    cm = mat('bcore', '#ff4a6a', emit=1.4); cl = mat('bcoreL', '#ffc0d0', emit=2.2)
    h = ellipsoid('heart', (0, 0.15, 0), (0.42, 0.62, 0.42), cm, seg=7, rings=5, bone='core'); smooth(h, 0)
    smooth(ellipsoid('heartL', (0, 0.15, 0), (0.2, 0.32, 0.2), cl, seg=6, rings=4, bone='core'), 0)
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.4; up = 0.5 if k % 2 else 0.25
        smooth(cyl('shard%d' % k, (math.cos(a) * 0.25, 0, math.sin(a) * 0.25), (math.cos(a) * 0.7, up + 0.4, math.sin(a) * 0.7), 0.13, 0.0, cm, seg=5, bone='core'), 0)
        smooth(cyl('shardD%d' % k, (math.cos(a + 0.5) * 0.25, 0, math.sin(a + 0.5) * 0.25), (math.cos(a + 0.5) * 0.55, -0.6, math.sin(a + 0.5) * 0.55), 0.1, 0.0, cm, seg=5, bone='core'), 0)
    if not PREVIEW: export(D + 'bcore.json', {"bones": [{"name": "core", "M": ID, "seg": [(0, 0, 0), (0, 1, 0)]}], "ao": 0.1})
